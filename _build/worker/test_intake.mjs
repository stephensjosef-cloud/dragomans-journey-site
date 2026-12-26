// Checks the intake Worker with no network and no Cloudflare: node test_intake.mjs
// Runs intake.js and intake.deployed.js side by side with a stand-in email
// binding, and checks what each would answer and send (T-10, Nov 11, 2026).
// Prints "<passed>/<total> passed" and exits 1 on any failure.
import fs from 'fs';
import os from 'os';
import path from 'path';
import { DatabaseSync } from 'node:sqlite';   // Node 22.13 or later (T-103)
import { pathToFileURL, fileURLToPath } from 'url';

const here = path.dirname(fileURLToPath(import.meta.url));
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'intake-'));
async function load(name) {
  const src = fs.readFileSync(path.join(here, name), 'utf8')
    .replace(/import\s*\{\s*EmailMessage\s*\}\s*from\s*"cloudflare:email";/, 'class EmailMessage{constructor(f,t,r){this.raw=r}};');
  const out = path.join(tmp, name.replace(/\.js$/, '.mjs'));
  fs.writeFileSync(out, src);
  return (await import(pathToFileURL(out).href)).default;
}
function decode(raw) {
  const [head, body] = raw.split('\r\n\r\n');
  return {
    subject: Buffer.from(/Subject: =\?UTF-8\?B\?(.*)\?=/.exec(head)[1], 'base64').toString('utf8'),
    replyTo: /Reply-To: (.*)/.exec(head)[1].trim(),
    body: Buffer.from(body.replace(/\r\n/g, ''), 'base64').toString('utf8').replace(/, [^\n]* GMT\n/, ', <date>\n'),
  };
}
async function run(w, data, origin = 'https://dragomansjourney.com') {
  let sent = null;
  const env = { SEB: { send: async (m) => { sent = decode(m.raw); } } };
  const r = await w.fetch(new Request('https://dj-intake.example/', {
    method: 'POST', headers: { Origin: origin, 'Content-Type': 'application/json' }, body: JSON.stringify(data) }), env);
  return { status: r.status, json: await r.json(), sent };
}

const L = (fields, extra = {}) => ({ form: 'list', fields, ms: 3000, ...extra });
// [name, request, status, error or subject (null: nothing sent), origin]
const cases = [
  ['list deepcuts', L({ email: 'a@example.com', list: 'deepcuts' }), 200, 'List: deepcuts · a@example.com'],
  ['list birdleague', L({ email: 'b@example.com', list: 'birdleague' }), 200, 'List: birdleague · b@example.com'],
  ['list album', L({ email: 'c@example.com', list: 'album' }), 200, 'List: album · c@example.com'],
  ['list spots-feb, with a name', L({ email: 'd@example.com', list: 'spots-feb', name: 'Pat' }), 200, 'List: spots-feb · d@example.com'],
  ['list not one of the four', L({ email: 'a@example.com', list: 'other' }), 400, 'list'],
  ['list missing', L({ email: 'a@example.com' }), 400, 'missing list'],
  ['email missing', L({ list: 'deepcuts' }), 400, 'missing email'],
  ['email not an address', L({ email: 'a@b', list: 'deepcuts' }), 400, 'email'],
  ['honeypot filled: ok, nothing sent', L({ email: 'a@example.com', list: 'deepcuts' }, { website: 'x' }), 200, null],
  ['under 2.5 seconds: ok, nothing sent', L({ email: 'a@example.com', list: 'deepcuts' }, { ms: 1200 }), 200, null],
  ['another site', L({ email: 'a@example.com', list: 'deepcuts' }), 403, 'origin', 'https://elsewhere.example'],
  ['drop-in form as before', { form: 'dropin', fields: { email: 'e@example.com', org: 'Shop' }, ms: 3000 }, 200, 'Drop-in list: Shop'],
  ['blueprint form as before', { form: 'blueprint', fields: { name: 'Pat', email: 'p@example.com' }, ms: 3000 }, 200, 'Blueprint request: Pat'],
  ['briefing form as before', { form: 'briefing', fields: { name: 'Dana', email: 'd@bank.example', org: 'CU' }, ms: 3000 }, 200, 'Briefing request: CU'],
  ['call form as before', { form: 'call', fields: { name: 'Al', email: 'al@example.com' }, ms: 3000 }, 200, 'Call request: Al'],
];

const ok = [], bad = [];
const check = (name, cond, detail = '') => (cond ? ok : bad).push(name + (cond ? '' : '  ' + detail));
const src = await load('intake.js'), dep = await load('intake.deployed.js');
for (const [name, data, status, want, origin] of cases) {
  const a = await run(src, data, origin), b = await run(dep, data, origin);
  check(`${name}: intake.js and intake.deployed.js agree`, JSON.stringify(a) === JSON.stringify(b), JSON.stringify([a, b]));
  const sends = status === 200 && want !== null;
  const got = sends ? (a.sent && a.sent.subject) : a.json.error === undefined ? null : a.json.error;
  check(`${name}: ${status}, ${sends ? 'subject' : 'answer'} ${JSON.stringify(want)}`,
    a.status === status && a.json.ok === (status === 200) && got === want && (sends ? a.sent !== null : a.sent === null), JSON.stringify(a));
  if (sends && data.form === 'list') {
    check(`${name}: reply goes to the visitor, body lists the fields`, a.sent !== null && a.sent.replyTo === data.fields.email
      && a.sent.body.startsWith('List:\n' + data.fields.list + '\n\nEmail:\n' + data.fields.email + '\n')
      && (data.fields.name ? a.sent.body.includes('\nName:\n' + data.fields.name + '\n') : !a.sent.body.includes('Name:')), JSON.stringify(a.sent && a.sent.body));
  }
}
// T-103 (SEC-1, Dec 25, 2026): the bot check and the rate limit, on both files. Cloudflare's siteverify is a stand-in
// fetch, and D1 is SQLite, so the Worker's own SQL runs. Date.now is moved by hand.
function d1() {
  const db = new DatabaseSync(':memory:');
  const prepare = (sql, args = []) => ({ sql, args, bind: (...a) => prepare(sql, a), run: async () => ({ results: db.prepare(sql).all(...args) }) });
  return { db, prepare, batch: async (all) => all.map((x) => ({ results: db.prepare(x.sql).all(...x.args) })) };
}
const realFetch = globalThis.fetch, realNow = Date.now;
let asked = [], answer = null, now = Date.UTC(2027, 0, 5, 18, 10);
globalThis.fetch = async (url, init) => {
  asked.push({ url, ...JSON.parse(init.body) });
  const a = typeof answer === 'function' ? answer(asked.length) : answer;
  if (a instanceof Error) throw a;
  return new Response(JSON.stringify(a), { status: 200 });
};
Date.now = () => now;
const GOOD = { success: true, hostname: 'dragomansjourney.com', 'error-codes': [] };
const no = (...codes) => ({ success: false, 'error-codes': codes });
const KEYS = { TURNSTILE_SITEKEY: 'site-key', TURNSTILE_SECRET: 'sec-ret' };
for (const [file, w] of [['intake.js', await load('intake.js')], ['intake.deployed.js', await load('intake.deployed.js')]]) {
  const say = (name, cond, detail) => check(`T-103 ${file}: ${name}`, cond, detail === undefined ? '' : JSON.stringify(detail));
  const env = (more = {}) => { const e = { sent: [], ...more }; e.SEB = { send: async (m) => { e.sent.push(decode(m.raw)); } }; return e; };
  const post = async (e, extra = {}, ip = '203.0.113.7', fields = { name: 'Al', email: 'al@example.com' }) => {
    asked = [];
    const r = await w.fetch(new Request('https://dj-intake.example/', { method: 'POST', headers: { Origin: 'https://dragomansjourney.com', 'CF-Connecting-IP': ip },
      body: typeof extra === 'string' ? extra : JSON.stringify({ form: 'call', fields, ms: 3000, ...extra }) }), e);
    return { status: r.status, allow: r.headers.get('Access-Control-Allow-Origin'), ...(await r.json()) };
  };
  const open = async (e) => (await w.fetch(new Request('https://dj-intake.example/'), e)).text();
  let e = env(KEYS), r;

  // The bot check
  answer = GOOD; r = await post(e);
  say('no token: "check" with the sitekey the page needs, readable by the page, nothing sent, Cloudflare not asked',
    r.status === 403 && r.error === 'check' && r.sitekey === 'site-key' && r.allow === 'https://dragomansjourney.com' && !e.sent.length && !asked.length, r);
  say('the secret is never in an answer', !JSON.stringify(r).includes('sec-ret'));
  r = await post(e, { check: 'tok.en-1_' });
  say('a token Cloudflare passes: sent, asked once with the secret, no note', r.status === 200 && r.ok && e.sent.length === 1 && asked.length === 1
    && asked[0].secret === 'sec-ret' && asked[0].response === 'tok.en-1_' && !e.sent[0].body.includes('bot check'), [r, asked]);
  answer = { ...GOOD, hostname: 'www.dragomansjourney.com' }; r = await post(e, { check: 'x' });
  say('a pass earned at www counts', r.status === 200 && e.sent.pop() && e.sent.length === 1, r);
  answer = { ...GOOD, hostname: 'elsewhere.example' }; r = await post(e, { check: 'x' });
  say('a pass earned on another site is refused', r.status === 403 && r.error === 'check' && e.sent.length === 1, r);
  for (const code of ['invalid-input-response', 'timeout-or-duplicate', 'bad-request']) {
    answer = no(code); r = await post(e, { check: 'x' });
    say(`${code}: refused, nothing sent`, r.status === 403 && r.error === 'check' && e.sent.length === 1, r);
  }
  answer = GOOD;
  for (const [what, check_] of [['a list', ['x']], ['an object', { a: 1 }], ['too long', 'x'.repeat(2049)], ['odd letters', 'a b\n'], ['empty', '']]) {
    r = await post(e, { check: check_ });
    say(`a token that is ${what}: refused without asking Cloudflare`, r.status === 403 && !asked.length && e.sent.length === 1, r);
  }
  answer = (n) => (n === 1 ? new Error('network') : GOOD); r = await post(e, { check: 'x' });
  say('one network slip is tried again', r.status === 200 && asked.length === 2 && e.sent.length === 2 && !e.sent[1].body.includes('bot check'), r);
  const used = new Set();   // as Cloudflare does it: a used token is refused, unless the retry carries the same key
  answer = (n) => { const { response, idempotency_key } = asked[n - 1]; if (n === 1) { used.add(response + idempotency_key); return new Error('lost on the way back'); } return used.has(response + idempotency_key) ? GOOD : no('timeout-or-duplicate'); };
  { const f = env(KEYS); r = await post(f, { check: 'x' }); say('an answer lost on the way back is asked for again, and the person gets through', r.status === 200 && f.sent.length === 1 && asked[0].idempotency_key, r); }
  for (const [what, a] of [['Cloudflare is down', new Error('network')], ['Cloudflare has a fault', no('internal-error')], ['the secret is wrong', no('invalid-input-secret')]]) {
    const f = env(KEYS); answer = a; r = await post(f, { check: 'x' });
    say(`${what}: a person still gets through, and the email says the check couldn't run`, r.status === 200 && f.sent.length === 1 && f.sent[0].body.includes("The bot check couldn't run on this one."), r);
  }
  for (const half of [{ TURNSTILE_SITEKEY: 'k' }, { TURNSTILE_SECRET: 's' }]) {
    const f = env(half); r = await post(f);
    say(`only ${Object.keys(half)[0]}: the check stays off, so no form breaks`, r.status === 200 && f.sent.length === 1 && !asked.length, r);
  }
  answer = GOOD; e = env(KEYS);
  r = await post(e, { check: 'x' }, undefined, { name: 'Al', email: 'nope' });
  say('a bad email is told so before a token is used up', r.status === 400 && r.error === 'email' && !asked.length, r);
  r = await post(e, { website: 'x' });
  say('the hidden box still answers ok and sends nothing', r.status === 200 && !e.sent.length && !asked.length, r);

  // The rate limit
  e = env({ DB: d1() });
  let codes = [];
  for (let i = 0; i < 22; i++) codes.push((await post(e)).status);
  say('one address: 20 in an hour, then 429', codes.join() === [...Array(20).fill(200), 429, 429].join() && e.sent.length === 20, codes);
  r = await post(e);
  say('429 says "wait" and the page can read it', r.error === 'wait' && r.allow === 'https://dragomansjourney.com', r);
  r = await post(e, {}, '198.51.100.9');
  say('somebody else still gets through', r.status === 200, r);
  const table = JSON.stringify(e.DB.db.prepare('SELECT * FROM sends').all());
  say('the table holds no address', !table.includes('203.0.113') && !table.includes('198.51.100') && !table.includes('example.com'), table);
  now += 3600000; codes = [];
  for (let i = 0; i < 20; i++) codes.push((await post(e)).status);
  say('the next hour opens again, up to 40 in a day', codes.filter((c) => c === 200).length === 17 && codes.slice(17).every((c) => c === 429), codes);
  now += 24 * 3600000; r = await post(e);
  say("the next day opens again, and yesterday's rows are gone", r.status === 200 && e.DB.db.prepare('SELECT COUNT(*) AS n FROM sends').get().n === 3, e.DB.db.prepare('SELECT * FROM sends').all());
  e = env({ DB: d1() }); codes = [];
  for (let i = 0; i < 20; i++) codes.push((await post(e, {}, `2001:db8:1:2::${i + 1}`)).status);
  r = await post(e, {}, '2001:0DB8:1:2:aaaa:bbbb:cccc:dddd');
  const r2 = await post(e, {}, '2001:db8:1:3::1');
  say('one IPv6 home counts as one sender however it writes its address, and the next home is another', codes.every((c) => c === 200) && r.status === 429 && r2.status === 200, [codes, r, r2]);
  e = env({ DB: d1() }); codes = [];
  for (let i = 0; i < 152; i++) codes.push((await post(e, {}, '10.0.0.' + i)).status);
  say('the whole site: 150 emails in a day, then 429', codes.filter((c) => c === 200).length === 150 && codes.slice(150).every((c) => c === 429) && e.sent.length === 150, codes.length);
  e = env({ DB: d1() });
  for (let i = 0; i < 90; i++) await post(e, {}, '192.0.2.60');
  say("a sender who is stopped doesn't count toward everyone's 150", e.DB.db.prepare("SELECT n FROM sends WHERE who = 'everyone'").get().n === 20);
  e = env({ DB: d1() }); codes = [];
  for (let i = 0; i < 160; i++) codes.push((await post(e, {}, `2001:db8:5:${i.toString(16)}::1`)).status);
  r = await post(e, {}, '2001:db8:6:1::1');
  say("one IPv6 network stops at 60, so it can't use up everyone's day", codes.filter((c) => c === 200).length === 60 && r.status === 200, [codes.length, r]);
  e = env(); codes = []; now = (Math.floor(now / 86400000) + 1) * 86400000 + 600000;   // ten past midnight, so three hours fit in the day
  for (let h = 0; h < 3; h++) { for (let i = 0; i < 15; i++) codes.push((await post(e, {}, '192.0.2.70')).status); now += 3600000; }
  say('with no database, 40 in a day still holds in memory', codes.filter((c) => c === 200).length === 40, codes.length);
  e = env({ DB: { prepare: () => { throw new Error('down'); }, batch: async () => { throw new Error('down'); } } }); codes = [];
  for (let i = 0; i < 21; i++) codes.push((await post(e, {}, '192.0.2.44')).status);
  say('the database is down: forms still send, counted in memory', codes.slice(0, 20).every((c) => c === 200) && codes[20] === 429, codes);
  e = env({ ...KEYS, DB: d1() }); answer = no('invalid-input-response');
  for (let i = 0; i < 30; i++) await post(e, { check: 'x' }, '192.0.2.50');
  answer = GOOD; r = await post(e, { check: 'x' }, '192.0.2.50');
  say('refused checks use up nobody\'s limit', r.status === 200, r);

  // Requests made to break it
  for (const [what, extra, status] of [['a form that is an object', { form: { toString: 1, valueOf: 1 } }, 400], ['a form that is a list', { form: ['list'], fields: { email: 'a@example.com', list: 'x' } }, 400],
    ['an odd ms', { ms: { toString: 1, valueOf: 1 } }, 200], ['a name that is an object', { fields: { name: { toString: 1 }, email: 'a@example.com' } }, 400], ['fields that are a word', { fields: 'x' }, 400]]) {
    r = await post(env(), extra, '192.0.2.80');
    say(`${what}: ${status}, no crash`, r.status === status, r);
  }
  for (const [what, body, status] of [['null', 'null', 400], ['a number', '7', 400], ['not JSON', '{', 400], ['a form named constructor', '{"form":"constructor","ms":3000}', 400],
    ['a form named __proto__', '{"form":"__proto__","ms":3000}', 400], ['a huge one', JSON.stringify({ form: 'call', x: 'x'.repeat(200001) }), 413]]) {
    const f = env(); r = await post(f, body);
    say(`${what}: ${status}, nothing sent`, r.status === status && r.ok === false && !f.sent.length, r);
  }

  // Its own address, for Josef
  answer = no('invalid-input-response');
  let t = await open(env());
  say('the address: still opens with "dj-intake is running", both off', t.startsWith('dj-intake is running\nBot check: off\n') && t.includes('Rate limit: on, but only in memory'), t);
  t = await open(env({ ...KEYS, DB: d1() }));
  say('the address: both on', t === 'dj-intake is running\nBot check: on\nRate limit: on\n', t);
  answer = new Error('down'); t = await open(env({ ...KEYS, DB: { prepare: () => { throw new Error('down'); } } }));
  say('the address: opens and says so when Cloudflare and the database are down', t.includes("check didn't answer just now") && t.includes("the database didn't answer"), t);
  answer = no('invalid-input-secret'); t = await open(env({ ...KEYS, DB: d1() }));
  say('the address: a wrong secret is named', t.includes('Bot check: NOT WORKING') && !t.includes('sec-ret'), t);
  t = await open(env({ TURNSTILE_SECRET: 's' }));
  say('the address: half set up is named', t.includes('Bot check: off: it needs both'), t);
}
globalThis.fetch = realFetch; Date.now = realNow;
fs.rmSync(tmp, { recursive: true, force: true });
console.log(`${ok.length}/${ok.length + bad.length} passed`);
for (const x of bad) console.log('FAIL', x);
process.exit(bad.length ? 1 : 0);
