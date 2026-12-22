// Checks the count Worker with no network and no Cloudflare: node test_count.mjs (Node 22.13 or later, for its SQLite).
// D1 is SQLite, so the Worker's own SQL runs here on an empty SQLite database behind a stand-in for the DB binding.
// Prints "<passed>/<total> passed" and exits 1 on any failure (T-89, Dec 22, 2026).
import fs from 'fs';
import os from 'os';
import path from 'path';
import { DatabaseSync } from 'node:sqlite';
import { pathToFileURL, fileURLToPath } from 'url';

const file = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'count-')), 'count.mjs');
fs.copyFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), 'count.js'), file);
const W = (await import(pathToFileURL(file).href)).default;

function d1() {
  const db = new DatabaseSync(':memory:');
  const prepare = (sql, args = []) => ({ sql, args, bind: (...a) => prepare(sql, a), run: async () => ({ results: db.prepare(sql).all(...args) }) });
  return { db, prepare, batch: async (all) => {   // D1 runs a batch as one transaction
    db.exec('BEGIN');
    try { const out = all.map(s => ({ results: db.prepare(s.sql).all(...s.args) })); db.exec('COMMIT'); return out; }
    catch (e) { db.exec('ROLLBACK'); throw e; }
  } };
}
const SITE = 'https://dragomansjourney.com';
let passed = 0, total = 0, ip = 0;
const ok = (name, yes) => { total++; if (yes) passed++; else console.log('FAIL ' + name); };
const send = async (env, body, { origin = SITE, from = 'a' + ip++, method = 'POST' } = {}) => {
  const r = await W.fetch(new Request('https://dj-count.example/', { method, headers: { ...(origin && { Origin: origin }), 'CF-Connecting-IP': from }, body: method === 'POST' ? body : undefined }), env);
  return { status: r.status, allow: r.headers.get('Access-Control-Allow-Origin'), json: await r.json() };
};
const look = async (env) => { const r = await W.fetch(new Request('https://dj-count.example/'), env); return { status: r.status, text: await r.text() }; };

const env = { DB: d1() };
let r = await send(env, 'signed');
ok('before its address is opened once there is no table, and a night is refused', r.status === 503);
r = await look(env);
ok('an empty database reads as 0 nights', r.status === 200 && r.text.startsWith('dj-count is running. Nights counted: 0\n'));
r = await send(env, 'signed');
ok('the first night counts and the page may read the answer', r.status === 200 && r.allow === SITE && r.json.ok && r.json.total === 1 && r.json.signed === 1 && r.json.held === 0);
for (const end of ['signed', 'held', 'fixed', 'overruled', 'signed']) r = await send(env, end);
ok('every ending adds up', JSON.stringify(r.json) === JSON.stringify({ ok: true, total: 6, signed: 3, fixed: 1, overruled: 1, held: 1 }));
r = await send(env, 'look');
ok('looking adds nothing', r.status === 200 && r.json.total === 6 && r.json.signed === 3);
for (const [name, body] of [['an unknown word', 'nope'], ['an empty body', ''], ['a built-in name', 'constructor'], ['a long body', 'signed'.repeat(500)], ['SQL', "held'); DROP TABLE nights;--"]]) {
  r = await send(env, body);
  ok(name + ' is refused', r.status === 400 && !r.json.ok);
}
for (const origin of ['', 'https://example.com', 'https://dragomansjourney.com.example.com', 'http://localhost:8765']) {
  r = await send(env, 'signed', { origin });
  ok(`an ask from "${origin}" is refused`, r.status === 403 && r.allow === null);
}
ok('PUT is refused', (await send(env, '', { method: 'PUT' })).status === 405);
const office = [];
for (let i = 0; i < 12; i++) office.push((await send(env, 'held', { from: 'office' })).status);
ok('ten a minute from one address, then it waits', office.filter(s => s === 200).length === 10 && office.slice(10).every(s => s === 429));
const real = Date.now, bored = { DB: d1() };
await look(bored);
for (let m = 0; m < 600; m++) { Date.now = () => real() + m * 20000; r = await send(bored, 'held', { from: 'bored' }); }
ok('30 a day from one address, however long it keeps going', r.status === 429 && (await look(bored)).text.startsWith('dj-count is running. Nights counted: 30\n'));
ok('and it can still look', (await send(bored, 'look', { from: 'bored' })).json.total === 30);
Date.now = () => real() + 25 * 3600000;
ok('the next day it can add again', (await send(bored, 'held', { from: 'bored' })).json.total === 31);
Date.now = real;
const saved = env.DB.db.prepare('SELECT * FROM nights').all();
ok('only a day, a word and a number are kept', saved.length === 4 && saved.every(x => Object.keys(x).join() === 'day,ending,n' && /^\d{4}-\d\d-\d\d$/.test(x.day)));
Date.now = () => Date.UTC(2027, 0, 15, 7, 30);   // 11:30 PM on January 14 in California
await send(env, 'signed');
Date.now = real;
r = await look(env);
ok('a day is a California day', r.text.includes('\n2027-01-14\n     1  signed it\n'));
ok('the board shows the totals', r.text.startsWith('dj-count is running. Nights counted: 17\n') && r.text.includes('\n    11  stopped it\n'));
r = await look({});
ok('no database yet: it says what to add', r.status === 503 && r.text.includes('Add a D1 binding named DB'));
ok('no database yet: a night is refused, not lost quietly', (await send({}, 'signed')).status === 503);
ok('over the daily limit: a night is refused', (await send({ DB: { prepare: env.DB.prepare, batch: async () => { throw new Error('limit'); } } }, 'signed')).status === 503);

console.log(`${passed}/${total} passed`);
process.exit(passed === total ? 0 : 1);
