// Checks the visits Worker with no network and no Cloudflare: node test_visits.mjs  (T-73, Dec 12, 2026)
// Runs visits.js and visits.deployed.js side by side with a stand-in D1 binding that records every statement,
// and checks what each answers and would write: the site's origins only, the allow-list, the size caps, unknown
// fields dropped, bots dropped, never the IP address or the user agent, and the same answers to 500 requests.
// Prints "<passed>/<total> passed" and exits 1 on any failure.
import fs from 'fs';
import os from 'os';
import path from 'path';
import { pathToFileURL, fileURLToPath } from 'url';

const here = path.dirname(fileURLToPath(import.meta.url));
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'visits-'));
async function load(name) {
  const out = path.join(tmp, name.replace(/\.js$/, '.mjs'));
  fs.writeFileSync(out, fs.readFileSync(path.join(here, name), 'utf8'));
  return (await import(pathToFileURL(out).href)).default;
}
const COLS = ['ts', 'visitor', 'visit', 'visit_no', 'seq', 'page', 'type', 'name', 'value', 'ref', 'utm', 'landing',
  'returning', 'band', 'browser', 'os', 'country', 'region', 'extras'];
const IP = '203.0.113.77';
const CHROME = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
const NOW = 1797148800000;   // a fixed clock: Dec 12, 2026
Date.now = () => NOW;

function db() {
  const log = { batches: [], all: [] };
  return {
    log,
    prepare(sql) {
      const st = { sql, params: [], bind(...p) { st.params = p; return st; } };
      return st;
    },
    async batch(stmts) { log.batches.push(stmts.map((s) => ({ sql: s.sql, params: s.params }))); return []; },
  };
}
async function run(w, body, { origin = 'https://dragomansjourney.com', ua = CHROME, method = 'POST', cf = { country: 'US', regionCode: 'CA' }, raw = null } = {}) {
  const DB = db();
  const init = { method, headers: { Origin: origin, 'User-Agent': ua, 'CF-Connecting-IP': IP, 'X-Forwarded-For': IP, 'Content-Type': 'text/plain' } };
  if (method === 'POST') init.body = raw !== null ? raw : JSON.stringify(body);
  const req = new Request('https://dj-visits.example.workers.dev/', init);
  Object.defineProperty(req, 'cf', { value: cf });
  const r = await w.fetch(req, { DB });
  const rows = [];
  for (const b of DB.log.batches) for (const s of b) {
    if (!s.sql.startsWith('INSERT')) continue;
    for (let i = 0; i < s.params.length; i += COLS.length) rows.push(Object.fromEntries(COLS.map((c, j) => [c, s.params[i + j]])));
  }
  return { status: r.status, acao: r.headers.get('Access-Control-Allow-Origin'), rows, batches: DB.log.batches };
}

const ok = [], bad = [];
const check = (name, cond, detail = '') => (cond ? ok : bad).push(name + (cond ? '' : '  ' + detail));
const src = await load('visits.js'), dep = await load('visits.deployed.js');
const V = '0123456789abcdef', S = 'fedcba9876543210';
const B = (e, extra = {}) => ({ v: V, s: S, n: 2, e, ...extra });
const view = { t: 'view', p: 'local.html', q: 1, r: 'www.google.com', u: ['news', 'email', 'jan', '', ''], l: 'index.html', w: 1, b: 'phone' };

for (const [label, w] of [['visits.js', src], ['visits.deployed.js', dep]]) {
  const T = (name, cond, d) => check(label + ': ' + name, cond, d);
  // Origins and methods
  for (const o of ['https://dragomansjourney.com', 'http://dragomansjourney.com', 'https://www.dragomansjourney.com', 'http://www.dragomansjourney.com']) {
    const r = await run(w, B([view]), { origin: o });
    T(`origin ${o}: 204, one row, CORS answer for it`, r.status === 204 && r.rows.length === 1 && r.acao === o, JSON.stringify(r));
  }
  for (const o of ['https://elsewhere.example', '', 'https://dragomansjourney.com.evil.example', 'https://stephensjosef-cloud.github.io', 'null']) {
    const r = await run(w, B([view]), { origin: o });
    T(`origin ${JSON.stringify(o)}: 403, nothing written`, r.status === 403 && r.batches.length === 0 && !r.acao, JSON.stringify(r));
  }
  for (const m of ['GET', 'PUT', 'OPTIONS', 'DELETE']) {
    const r = await run(w, null, { method: m });
    T(`${m}: 405, nothing written`, r.status === 405 && r.batches.length === 0);
  }
  // The row a view makes
  let r = await run(w, B([view]));
  const row = r.rows[0] || {};
  T('a view: every column as sent, the clock, Cloudflare\'s country and region, browser and system words',
    JSON.stringify(row) === JSON.stringify({ ts: NOW, visitor: V, visit: S, visit_no: 2, seq: 1, page: 'local.html', type: 'view', name: null, value: null,
      ref: 'www.google.com', utm: 'news|email|jan||', landing: 'index.html', returning: 1, band: 'phone', browser: 'chrome', os: 'windows', country: 'US', region: 'CA', extras: null }), JSON.stringify(row));
  T('the 13-month delete runs with each write, by time only', r.batches[0].some((s) => s.sql === 'DELETE FROM events WHERE ts < ?' && s.params.length === 1 && s.params[0] < NOW - 390 * 864e5));
  // Allow-list
  const types = ['view', 'scroll', 'section', 'leave', 'click', 'tool_start', 'tool_result', 'tool_action', 'tool_error', 'form_start', 'form_field', 'form_send', 'js_error', 'goal'];
  r = await run(w, B(types.map((t, i) => ({ t, p: 'work.html', q: i + 1, k: 'x', x: 'y' }))));
  T('all 14 event types are kept', r.rows.length === 14 && r.rows.map((x) => x.type).join() === types.join());
  r = await run(w, B([{ t: 'typed', p: 'local.html' }, { t: 'view', p: 'Local.html' }, { t: 'view', p: '../x.html' }, { t: 'view', p: 'local' },
    { t: 'view', p: 'local.html?x=1' }, { t: 'view' }, { p: 'local.html' }, null, 'view', 7, { t: 'click', p: 'call.html', k: 'call:send' }]));
  T('unknown types, bad or missing pages and non-objects are dropped', r.rows.length === 1 && r.rows[0].page === 'call.html', JSON.stringify(r.rows));
  r = await run(w, B([{ t: 'click', p: 'call.html', k: 'Hello there', x: 'a'.repeat(65) }, { t: 'click', p: 'call.html', k: 'a'.repeat(64), x: 42 },
    { t: 'click', p: 'call.html', k: 'zq7MARKERzq', x: 'x<y' }, { t: 'click', p: 'call.html', k: { a: 1 }, x: ['b'] }]));
  T('name and value: at most 64 of [a-z0-9:._-] or a number, anything else empty',
    JSON.stringify(r.rows.map((x) => [x.name, x.value])) === JSON.stringify([[null, null], ['a'.repeat(64), '42'], [null, null], [null, null]]), JSON.stringify(r.rows.map((x) => [x.name, x.value])));
  r = await run(w, B([{ ...view, r: 'Evil Site', u: ['a', 'b'], l: 'x', w: 5, b: 'watch' }]));
  T('view fields outside their rules are empty', JSON.stringify([r.rows[0].ref, r.rows[0].utm, r.rows[0].landing, r.rows[0].returning, r.rows[0].band]) === '[null,null,null,null,null]');
  r = await run(w, B([{ t: 'click', p: 'call.html', k: 'a', r: 'x.com', u: ['a', '', '', '', ''], l: 'call.html', w: 1, b: 'phone', f: { r: 'x' } }]));
  T('touch, band and extras are kept on view and goal only', ['ref', 'utm', 'landing', 'returning', 'band', 'extras'].every((c) => r.rows[0][c] === null));
  r = await run(w, B([{ t: 'goal', p: 'call.html', k: 'call', x: '3', r: '', u: ['', '', '', '', ''], l: 'local.html',
    f: { r: 'www.bing.com', u: ['news', '', '', '', ''], l: 'index.html', d: '2026-12-09', email: 'a@b.com', secret: 'zq7MARKERzq' } }]));
  T('a goal: last touch in the columns, first touch alone in extras, unknown fields dropped',
    r.rows[0].extras === JSON.stringify({ r: 'www.bing.com', u: 'news||||', l: 'index.html', d: '2026-12-09' }) && r.rows[0].landing === 'local.html' && r.rows[0].value === '3', JSON.stringify(r.rows[0]));
  r = await run(w, B([{ ...view, email: 'a@b.com', text: 'zq7MARKERzq', ip: IP, ua: CHROME }], { ip: IP, extra: 'zq7MARKERzq', tz: 'Europe/Paris' }));
  T('unknown fields at either level are dropped', !JSON.stringify(r.batches).includes('zq7MARKERzq') && !JSON.stringify(r.batches).includes('a@b.com') && !JSON.stringify(r.batches).includes('Europe'));
  // Ids and the body
  for (const [name, body] of [['bad visitor id', B([view], { v: 'ABC' })], ['bad visit id', B([view], { s: 'x'.repeat(16) })], ['no events', { v: V, s: S, n: 1 }], ['not JSON', null]]) {
    const r2 = await run(w, body, body ? {} : { raw: '{not json' });
    T(`${name}: 400, nothing written`, r2.status === 400 && r2.batches.length === 0);
  }
  r = await run(w, B(Array.from({ length: 60 }, (_, i) => ({ t: 'scroll', p: 'local.html', q: i, k: '25' }))));
  T('at most 50 events a request, in statements of at most 100 bound values', r.rows.length === 50 && r.batches[0].every((s) => s.params.length <= 100) && r.batches[0].length <= 50);
  const big = JSON.stringify(B([view])).replace('"n":2', '"n":2,"pad":"' + 'a'.repeat(8192) + '"');
  r = await run(w, null, { raw: big });
  T('a body over 8 KB: 413, nothing written', r.status === 413 && r.batches.length === 0);
  r = await run(w, B([]));
  T('an empty event list: 204, nothing written', r.status === 204 && r.batches.length === 0);
  // Bots
  for (const ua of ['Googlebot/2.1', 'Mozilla/5.0 (compatible; bingbot/2.0)', 'facebookexternalhit/1.1 crawler', 'Baiduspider', 'HeadlessChrome/120', 'Slackbot-LinkExpanding 1.0', 'Mozilla/5.0 Yahoo! Slurp', 'Chrome-Lighthouse', 'WhatsApp preview']) {
    const r2 = await run(w, B([view]), { ua });
    T(`bot "${ua}": 204, nothing written`, r2.status === 204 && r2.batches.length === 0);
  }
  // Browser and system words
  const UAS = [
    ['Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1', 'safari', 'ios'],
    ['Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/25.0 Chrome/121.0.0.0 Mobile Safari/537.36', 'samsung', 'android'],
    ['Mozilla/5.0 (Macintosh; Intel Mac OS X 14_6) Gecko/20100101 Firefox/133.0', 'firefox', 'mac'],
    ['Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0', 'edge', 'windows'],
    ['Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36', 'chrome', 'linux'],
    ['Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/131.0 Mobile/15E148 Safari/604.1', 'chrome', 'ios'],
    ['curl/8.4', 'other', 'other'],
  ];
  for (const [ua, b, o] of UAS) {
    const r2 = await run(w, B([view]), { ua });
    T(`user agent "${ua.slice(0, 40)}...": ${b}, ${o}`, r2.rows[0] && r2.rows[0].browser === b && r2.rows[0].os === o, JSON.stringify(r2.rows[0]));
  }
  r = await run(w, B([view]), { cf: { country: 'us<', regionCode: 'California' } });
  T('country and region outside their shapes are empty', r.rows[0].country === null && r.rows[0].region === null);
  // Never the IP address, the user agent or any header
  let leaked = false;
  for (const [ua] of UAS) {
    const r2 = await run(w, B(types.map((t) => ({ ...view, t }))), { ua });
    const all = JSON.stringify(r2.batches);
    if (all.includes(IP) || all.includes(ua) || all.includes('203.0.113') || /Mozilla|AppleWebKit|text\/plain|dj-visits/.test(all)) leaked = true;
  }
  T('no statement holds the IP address, the user agent or another header', !leaked);
}

// 500 requests, the same to both copies
let seed = 7;
const rnd = (n) => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed % n; };
const pick = (a) => a[rnd(a.length)];
const words = ['local.html', 'call.html', 'x', '', 'zq7MARKERzq', 'a:b', 'A', 42, -1, 1.5, null, {}, [], 'a'.repeat(70), 'view', 'goal', 'click'];
let same = 0;
for (let i = 0; i < 500; i++) {
  const e = Array.from({ length: rnd(8) }, () => {
    const x = { t: pick(['view', 'goal', 'click', 'scroll', 'leave', 'bogus', 'form_field', 'js_error']), p: pick(['local.html', 'work.html', 'Bad.html', undefined, 'a-b.html']), q: pick([1, 2, -3, 1e9, 'x']),
      k: pick(words), x: pick(words) };
    if (rnd(2)) Object.assign(x, { r: pick(['', 'www.google.com', 'Bad Host', 5]), u: pick([['', '', '', '', ''], ['a', 'b'], 'x', ['news', 'a_b', 'c-d', 'e', 'f']]), l: pick(words), w: pick([0, 1, 2]), b: pick(['phone', 'tv']) });
    if (rnd(3) === 0) x.f = pick([{ r: '', u: ['', '', '', '', ''], l: 'index.html', d: '2026-12-01' }, { r: 'x', d: 'today' }, 'f', null]);
    return x;
  });
  const opts = { origin: pick(['https://dragomansjourney.com', 'https://www.dragomansjourney.com', 'https://elsewhere.example']), ua: pick([CHROME, 'Googlebot', 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) Safari/604.1']),
    cf: pick([{ country: 'US', regionCode: 'CA' }, {}, { country: 'DE' }]) };
  const body = pick([B(e), B(e, { v: 'nope' }), { ...B(e), n: pick([1, 'x', -2]) }]);
  const a = await run(src, body, opts), b = await run(dep, body, opts);
  if (JSON.stringify(a) === JSON.stringify(b)) same++;
  else if (bad.length < 40) bad.push('request ' + i + ': copies differ ' + JSON.stringify([a, b]).slice(0, 400));
}
check(`visits.js and visits.deployed.js give the same answers to 500 requests (${same} same)`, same === 500);

fs.rmSync(tmp, { recursive: true, force: true });
console.log(`${ok.length}/${ok.length + bad.length} passed`);
for (const x of bad) console.log('FAIL', x);
process.exit(bad.length ? 1 : 0);
