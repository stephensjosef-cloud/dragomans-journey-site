// Checks the site's visits script (/visits.js) in jsdom, with every send stubbed (T-73, Dec 12, 2026):
//   node test_visits_client.mjs [built pages folder, default ../out-themed]
// Needs jsdom 26 (npm install jsdom@26.1.0 in a folder outside the repo, then set VISITS_DEPS to that folder).
// The pages are the build's, with VISITS_URL set by final.visits_page() here (an off build has no script), and
// /visits.js is ../visits.src.js. No network: sendBeacon and fetch are stand-ins that record what would go out.
// Prints "<passed>/<total> passed" and exits 1 on any failure.
import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';
import { spawnSync } from 'child_process';
import { fileURLToPath } from 'url';
import { webcrypto } from 'crypto';

const here = path.dirname(fileURLToPath(import.meta.url));
const build = path.join(here, '..');
const deps = process.env.VISITS_DEPS || build;
const { JSDOM, ResourceLoader, VirtualConsole } = createRequire(path.join(deps, 'package.json'))('jsdom');
const folder = process.argv[2] || path.join(build, 'out-themed');
const URL0 = 'https://dj-visits.example.workers.dev/';
const INTAKE = 'dj-intake';
const MARK = 'zq7MARKERzq';
const SCRIPT = fs.readFileSync(path.join(build, 'visits.src.js'), 'utf8');
if (!fs.existsSync(folder)) { console.log('No built pages at ' + folder + ': build first (_build/README.md steps 2 to 6c).'); process.exit(1); }

// The pages as the on build has them: final.visits_page() on each.
const py = [
  'import sys, json, pathlib',
  'sys.path.insert(0, ' + JSON.stringify(build) + '); sys.path.insert(0, ' + JSON.stringify(path.join(build, 'tools')) + ')',
  'import final',
  'final.VISITS_URL = ' + JSON.stringify(URL0) + '; final.CF_BEACON_TOKEN = ""',
  'd = pathlib.Path(sys.argv[1])',
  'out = {}',
  'for p in sorted(d.glob("*.html")):',
  '    t = p.read_text(encoding="utf-8")',
  '    out[p.name] = t if "/visits.js" in t else final.visits_page(p.name, t)',
  'print(json.dumps(out))',
].join('\n');
const r = spawnSync(process.platform === 'win32' ? 'python' : 'python3', ['-c', py, folder], { encoding: 'utf8', maxBuffer: 1 << 28 });
if (r.status) { console.log(r.stderr); process.exit(1); }
const PAGES = JSON.parse(r.stdout);

class Loader extends ResourceLoader {
  fetch(url) {
    if (new URL(url).pathname === '/visits.js') return Promise.resolve(Buffer.from(SCRIPT));
    return Promise.resolve(Buffer.from(''));
  }
}
const storage = () => {
  const m = new Map();
  return { m, getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => { m.set(k, String(v)); }, removeItem: (k) => { m.delete(k); },
    clear: () => m.clear(), key: (i) => [...m.keys()][i] ?? null, get length() { return m.size; } };
};

// One page load. opts: ls (shared localStorage), ss (this tab's sessionStorage), nav (navigator values), tz,
// offset (ms added to the clock), referrer, hash, query, throwing (the Worker throws), intake (its answer).
async function open(name, opts = {}) {
  const sends = [], intake = [], errors = [];
  const vc = new VirtualConsole();
  vc.on('jsdomError', (e) => errors.push(String(e && (e.stack || e.message)) + ' ' + String(e && e.detail && (e.detail.stack || e.detail))));
  const ls = opts.ls || storage(), ss = opts.ss || storage();
  const clock = { offset: opts.offset || 0 };
  const dom = new JSDOM(PAGES[name], {
    url: 'https://dragomansjourney.com/' + name + (opts.query || '') + (opts.hash || ''),
    referrer: opts.referrer, runScripts: 'dangerously', resources: new Loader(), pretendToBeVisual: true, virtualConsole: vc,
    beforeParse(w) {
      Object.defineProperty(w, 'localStorage', { value: ls, configurable: true });
      Object.defineProperty(w, 'sessionStorage', { value: ss, configurable: true });
      if (!w.crypto || !w.crypto.getRandomValues) Object.defineProperty(w, 'crypto', { value: webcrypto, configurable: true });
      const realNow = w.Date.now.bind(w.Date);
      w.Date.now = () => realNow() + clock.offset;
      if (opts.tz) w.Intl = { DateTimeFormat: () => ({ resolvedOptions: () => ({ timeZone: opts.tz }) }) };
      for (const [k, v] of Object.entries(opts.nav || {})) Object.defineProperty(w.navigator, k, { get: () => v, configurable: true });
      const RealBlob = w.Blob;
      w.Blob = class extends RealBlob { constructor(parts, o) { super(parts, o); this._parts = parts; } };
      Object.defineProperty(w.navigator, 'sendBeacon', { configurable: true, value: (url, blob) => {
        if (opts.throwing) throw new Error('worker down');
        sends.push({ how: 'beacon', url, body: blob._parts.join('') });
        return !opts.beaconFalse;
      } });
      w.fetch = (url, init = {}) => {
        url = String(url);
        if (url.startsWith(URL0)) {
          if (opts.throwing) throw new TypeError('Failed to fetch');
          sends.push({ how: 'fetch', url, body: String(init.body), init });
          return Promise.resolve({ ok: true, status: 204 });
        }
        if (url.includes(INTAKE)) intake.push({ url, body: String(init.body) });
        const ans = url.includes(INTAKE) ? (opts.intake || { ok: true }) : { ok: false, error: 'failed' };
        return Promise.resolve({ ok: ans.ok, status: ans.ok ? 200 : 400, json: () => Promise.resolve(ans) });
      };
      w.print = () => {};
      w.scrollTo = () => {};
      w.HTMLElement.prototype.scrollIntoView = function () {};
      w.HTMLCanvasElement.prototype.getContext = function () { return null; };
    },
  });
  const w = dom.window;
  await new Promise((go) => (w.document.readyState === 'complete' ? go() : w.addEventListener('load', () => go())));
  await tick(30);
  return { dom, w, d: w.document, sends, intake, errors, ls, ss, clock,
    events: () => sends.flatMap((s) => { try { const b = JSON.parse(s.body); return b.e.map((e) => ({ ...e, _v: b.v, _s: b.s, _n: b.n })); } catch (e) { return []; } }),
    leave: async () => { w.dispatchEvent(new w.Event('pagehide')); await tick(20); },
    close: () => { try { w.close(); } catch (e) {} } };
}
const tick = (ms) => new Promise((go) => setTimeout(go, ms));

const ok = [], bad = [];
const check = (name, cond, detail = '') => (cond ? ok : bad).push(name + (cond ? '' : '  ' + String(detail).slice(0, 600)));

// Type the marker into every field (shotlist has chips only, no field), change every select and box, press every button, link and chip.
async function workout(p) {
  const { w, d } = p;
  for (const el of d.querySelectorAll('input, textarea, select, [contenteditable]')) {
    try {
      el.focus();
      el.dispatchEvent(new w.FocusEvent('focusin', { bubbles: true }));
      if (el.tagName === 'SELECT') { if (el.options.length) el.selectedIndex = el.options.length - 1; }
      else if (el.type === 'checkbox' || el.type === 'radio') el.click();
      else if (el.type === 'file') continue;
      else if (el.isContentEditable || el.hasAttribute('contenteditable')) el.textContent = MARK;
      else if (el.type === 'number' || el.type === 'range') el.value = '7';
      else el.value = (el.type === 'email' ? MARK + '@example.com' : MARK + ' ' + MARK);
      el.dispatchEvent(new w.Event('input', { bubbles: true }));
      el.dispatchEvent(new w.Event('change', { bubbles: true }));
    } catch (e) {}
  }
  await tick(150);
  p.clock.offset += 3000;      // the forms wait 2.5 s after load before they send
  for (const el of d.querySelectorAll('button, [role="button"], .chip, summary, a[href]')) {
    try {
      const href = el.getAttribute('href') || '';
      if (el.tagName === 'A' && !/^(tel:|mailto:|#)/.test(href)) {
        el.addEventListener('click', (e) => e.preventDefault(), { once: true });   // no navigation in jsdom
      }
      el.click();
    } catch (e) {}
  }
  await tick(300);
  for (const f of d.querySelectorAll('form')) {
    try { f.dispatchEvent(new w.Event('submit', { bubbles: true, cancelable: true })); } catch (e) {}
  }
  await tick(400);
  await p.leave();
}

// ---------------- typed words never leave ----------------
const INPUT_PAGES = ['call.html', 'start.html', 'briefing.html', 'work.html', 'local.html',
  'checkup.html', 'voicecheck.html', 'receipt.html', 'captions.html', 'scaler.html', 'shotlist.html', 'comp3.html'];
for (const name of INPUT_PAGES) {
  const p = await open(name);
  const fields = p.d.querySelectorAll('input, textarea').length;
  await workout(p);
  const all = p.sends.map((s) => s.url + ' ' + s.body).join('\n');
  check(`${name}: ${fields} fields typed in, every button pressed; ${p.sends.length} sends, none holds the marker`,
    (fields > 0 || name === 'shotlist.html') && p.sends.length > 0 && !all.includes(MARK) && !all.toLowerCase().includes(MARK.toLowerCase()), all.slice(0, 400));
  check(`${name}: every send is a beacon to the Worker, text/plain JSON of at most 50 events`,
    p.sends.every((s) => s.url === URL0 && s.how === 'beacon' && JSON.parse(s.body).e.length <= 50 && s.body.length <= 8192));
  const ev = p.events();
  check(`${name}: a view, then clicks by data-t, and a leave`,
    ev[0] && ev[0].t === 'view' && ev.some((e) => e.t === 'click' && /^[a-z0-9-]+:[a-z0-9-]+$/.test(e.k)) && ev.some((e) => e.t === 'leave'), JSON.stringify(ev.slice(0, 3)));
  const keys = new Set(ev.flatMap((e) => Object.keys(e)));
  check(`${name}: events hold only the listed fields`, [...keys].every((k) => ['t', 'p', 'q', 'k', 'x', 'r', 'u', 'l', 'w', 'b', 'f', '_v', '_s', '_n'].includes(k)), [...keys]);
  if (['call.html', 'start.html', 'briefing.html'].includes(name)) {
    const form = { 'call.html': 'call', 'start.html': 'blueprint', 'briefing.html': 'briefing' }[name];
    check(`${name}: form_start, form_field by name only, form_send`,
      ev.some((e) => e.t === 'form_start' && e.k === form) && ev.some((e) => e.t === 'form_field' && e.k === form && /^[a-z0-9_-]+$/.test(e.x))
      && ev.some((e) => e.t === 'form_send' && e.k === form), JSON.stringify(ev.filter((e) => /^form/.test(e.t))));
  }
  if (name === 'work.html') check('work.html: a join box reports its send', ev.some((e) => e.t === 'form_send' && /^join-/.test(e.k)), JSON.stringify(ev.filter((e) => /^form/.test(e.t))));
  const tool = { 'checkup.html': 'checkup', 'voicecheck.html': 'voicecheck', 'receipt.html': 'receipt', 'captions.html': 'captions',
    'scaler.html': 'scaler', 'shotlist.html': 'shotlist', 'comp3.html': 'comp3' }[name];
  if (tool) check(`${name}: tool events name the tool`, ev.some((e) => /^tool_/.test(e.t) && e.k === tool), JSON.stringify(ev.filter((e) => /^tool/.test(e.t))));
  check(`${name}: nothing from visits.js went uncaught`, !p.errors.some((e) => e.includes('visits.js')), p.errors.join('\n'));
  p.close();
}

// ---------------- the switches that stop it ----------------
for (const [label, nav] of [['Global Privacy Control', { globalPrivacyControl: true }], ['Do Not Track', { doNotTrack: '1' }], ['an automated browser', { webdriver: true }]]) {
  const p = await open('call.html', { nav });
  await workout(p);
  check(`${label}: zero sends`, p.sends.length === 0 && p.ls.m.size === 0, JSON.stringify(p.sends).slice(0, 200));
  check(`${label}: no djv, so the hooks do nothing`, typeof p.w.djv === 'undefined');
  p.close();
}

// ---------------- the address after # ----------------
for (const [name, hash] of [['start.html', '#pile=' + MARK + '&never=' + encodeURIComponent('From my Busywork Receipt: ' + MARK)], ['comp3.html', '#m=dec&v=' + MARK + '&p=S9(3)']]) {
  const p = await open(name, { hash });
  await workout(p);
  const all = p.sends.map((s) => s.url + s.body).join('\n');
  check(`${name} opened with ${hash.slice(0, 18)}...: never sent (${p.sends.length} sends)`, p.sends.length > 0 && !all.includes(MARK) && !all.includes('pile') && !all.includes('m=dec') && !all.includes('#'), all.slice(0, 300));
  p.close();
}

// ---------------- the Worker throws ----------------
{
  const p = await open('call.html', { throwing: true });
  await workout(p);
  check('the Worker throwing: nothing from visits.js goes uncaught', !p.errors.some((e) => e.includes('visits.js')), p.errors.join('\n'));
  check('the Worker throwing: the call form still sends to intake', p.intake.length > 0);
  p.close();
}
{
  const p = await open('local.html', { beaconFalse: true });
  await p.leave();
  check('sendBeacon refused: the same body goes by fetch, keepalive, no credentials',
    p.sends.some((s) => s.how === 'fetch' && s.init.keepalive === true && s.init.method === 'POST' && s.init.credentials === 'omit'));
  p.close();
}

// ---------------- #dj-skip-me and #dj-count-me ----------------
{
  const ls = storage();
  let p = await open('local.html', { ls, hash: '#dj-skip-me' });
  const cleared = p.w.location.hash === '';
  await workout(p);
  check('#dj-skip-me: zero sends, dj-skip set, the hash cleared', p.sends.length === 0 && ls.getItem('dj-skip') === '1' && cleared, p.w.location.href);
  p.close();
  p = await open('local.html', { ls });
  await workout(p);
  check('#dj-skip-me, then a reload: zero sends', p.sends.length === 0);
  p.close();
  p = await open('local.html', { ls, hash: '#dj-count-me' });
  await p.leave();
  check('#dj-count-me: counting again, dj-skip gone, the hash cleared', p.sends.length > 0 && ls.getItem('dj-skip') === null && p.w.location.hash === '');
  p.close();
}

// ---------------- the visitor id's life ----------------
{
  const ls = storage(), ss = storage();
  const first = async (name, o) => { const p = await open(name, { ls, ...o }); await p.leave(); const e = p.events()[0]; p.close(); return e; };
  const a = await first('index.html', { ss });
  const b = await first('local.html', { ss });
  const c = await first('work.html', { ss: storage() });
  check('the visitor id and the visit stay the same across a reload and a new tab', a && b && c && a._v === b._v && b._v === c._v && a._s === b._s && b._s === c._s && a._n === 1 && c._n === 1, JSON.stringify([a, b, c]));
  check('the visitor id is 16 hex characters; only dj-id is kept', /^[0-9a-f]{16}$/.test(a._v) && [...ls.m.keys()].join() === 'dj-id' && ss.m.size === 0);
  const d = await first('local.html', { ss, offset: 31 * 60000 });
  check('31 minutes on: visit 2, a new visit id, the same visitor', d._n === 2 && d._s !== a._s && d._v === a._v && d.w === 1, JSON.stringify(d));
  const e = await first('local.html', { ss, offset: 32 * 60000 });
  check('a minute later: still visit 2', e._n === 2 && e._s === d._s);
  const f = await first('local.html', { ss, offset: 400 * 864e5 });
  check('13 months on: a new visitor id, visit 1, new', f._v !== a._v && f._n === 1 && f.w === 0, JSON.stringify(f));
  const rec = JSON.parse(ls.getItem('dj-id'));
  check('the record holds only the id, its day, the first touch, the count, the last event and the visit', Object.keys(rec).sort().join() === 'a,f,id,m,n,s,vt', Object.keys(rec));
}
{
  const ls = storage(), ss = storage();
  const p = await open('local.html', { ls, ss, tz: 'Europe/Paris' });
  await workout(p);
  const ev = p.events();
  check('Europe/Paris: nothing in localStorage, one tab id in sessionStorage dj-v, sent as visitor and visit',
    ls.m.size === 0 && [...ss.m.keys()].join() === 'dj-v' && ev.length > 0 && ev.every((e) => e._v === ss.getItem('dj-v') && e._s === e._v), JSON.stringify([...ls.m, ...ss.m]));
  check('Europe/Paris: the time zone is never sent', !p.sends.some((s) => /europe|paris/i.test(s.body)));
  p.close();
}
{
  const p = await open('local.html', { tz: 'America/Los_Angeles' });
  await p.leave();
  check('the time zone is never sent', p.sends.length > 0 && !p.sends.some((s) => /america|los_angeles/i.test(s.body)));
  p.close();
}

// ---------------- a call sent: one goal with first and last touch ----------------
{
  const ls = storage(), ss = storage();
  let p = await open('index.html', { ls, ss, referrer: 'https://www.google.com/search?q=' + MARK, query: '?utm_source=News&utm_medium=email&utm_campaign=jan-2027&utm_term=' + MARK + '<x>&fbclid=abc' });
  await p.leave();
  const v1 = p.events()[0];
  check('a view: the referring site only, the five utm tags cleaned and cut, nothing else from the address',
    v1.r === 'www.google.com' && JSON.stringify(v1.u) === JSON.stringify(['news', 'email', 'jan-2027', MARK.toLowerCase() + 'x', '']) && v1.l === 'index.html' && v1.b && !p.sends.some((s) => /fbclid|abc|search/.test(s.body)), JSON.stringify(v1));
  p.close();
  p = await open('call.html', { ls, ss: storage(), referrer: 'https://www.bing.com/', offset: 40 * 60000 });
  const v2 = p.events();
  p.d.getElementById('name').value = 'Pat ' + MARK;
  p.d.getElementById('email').value = 'pat@example.com';
  p.d.getElementById('note').value = MARK;
  p.clock.offset += 3000;
  p.d.getElementById('cl-send').click();
  await tick(400);
  await p.leave();
  const ev = p.events(), goals = ev.filter((e) => e.t === 'goal');
  const g = goals[0] || {};
  check('call.html sent ok: one goal "call"', goals.length === 1 && g.k === 'call', JSON.stringify(goals));
  check('the goal carries the last touch (this visit: Bing, call.html) and the first touch (Google, news, index.html)',
    g.r === 'www.bing.com' && g.l === 'call.html' && g.f && g.f.r === 'www.google.com' && g.f.u[0] === 'news' && g.f.l === 'index.html' && /^\d{4}-\d{2}-\d{2}$/.test(g.f.d), JSON.stringify(g));
  check('the goal carries the visit number and whole days since the first visit', g._n === 2 && g.x === '0', JSON.stringify(g));
  check('a form_send ok comes before it', ev.some((e) => e.t === 'form_send' && e.k === 'call' && e.x === 'ok'));
  const body = p.intake.map((i) => i.body).join('\n');
  check('the request to the stubbed dj-intake holds no visitor or visit id', p.intake.length === 1 && !body.includes(g._v) && !body.includes(g._s) && !/dj-id|"v":|visitor/.test(body), body);
  check('the visit and the visitor are the same ones the record holds', JSON.parse(ls.getItem('dj-id')).id === g._v);
  void v2;
  p.close();
}
{
  const p = await open('local.html');
  const tel = p.d.querySelector('a[href^="tel:"]');
  tel.click();
  await tick(30);
  const ev = p.events();
  check('a phone link pressed: a click (tel) and a goal "tel", sent at once', ev.some((e) => e.t === 'click' && e.x === 'tel') && ev.some((e) => e.t === 'goal' && e.k === 'tel'), JSON.stringify(ev));
  p.close();
}

// ---------------- djv takes only the hooks' own names and words ----------------
{
  const p = await open('checkup.html');
  p.w.djv('tool_result', 'checkup', 'johnsmith');
  p.w.djv('tool_result', 'voicecheck', MARK);
  p.w.djv('tool_action', MARK, 'copy');
  p.w.djv('tool_result', 'receipt', 4);
  p.w.djv('form_send', 'call', MARK);
  await p.leave();
  const ev = p.events().filter((e) => /^(tool|form)_/.test(e.t));
  const all = p.sends.map((s) => s.body).join('\n');
  check('djv: a word outside the hooks\' list goes as an empty value, an unknown tool not at all, a count as a count',
    !/johnsmith/.test(all) && !all.includes(MARK) && !all.toLowerCase().includes(MARK.toLowerCase())
    && ev.some((e) => e.t === 'tool_result' && e.k === 'receipt' && e.x === '4') && ev.some((e) => e.t === 'tool_result' && e.k === 'checkup' && e.x === ''), JSON.stringify(ev));
  p.close();
}
for (const tz of ['Atlantic/Canary', 'Asia/Nicosia', 'Atlantic/Madeira']) {
  const ls = storage();
  const p = await open('local.html', { ls, tz });
  await p.leave();
  check(`${tz}: nothing kept in localStorage, a tab id only`, ls.m.size === 0 && p.sends.length > 0);
  p.close();
}

console.log(`${ok.length}/${ok.length + bad.length} passed`);
for (const x of bad) console.log('FAIL', x);
process.exit(bad.length ? 1 : 0);
