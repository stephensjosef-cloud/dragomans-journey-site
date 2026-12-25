// The made-up bank: its customers, and what they do each day. The same numbers every time, from one seed.
// Both systems are handed exactly these bytes. Nothing in here knows what a balance ought to be.
(function (root) {
'use strict';
const COUNT = 8412, MASTER = 101, TRAN = 50, SEED = 1987;
const PEOPLE = [['IRENE OKAFOR', 6140000], ['WALT DEMPSEY', 21850000], ['LUPE ARREDONDO', 384216], ['TOMASZ BIELAK', 1290550], ['JUNE HATHAWAY', 47118]];
const FIRST = 'ANN BEN CARLA DEV ELLEN FRANK GRETA HUGO IDA JOEL KIM LEO MARTA NED OLGA PETE ROSE SAM TESS VIC ADA BRUNO CELIA DORIS EMIL FAYE GUS HANA IVAN JUDE KARL LENA MILO NORA OTTO PAULA RAUL SELMA THEO URSULA VERA WANDA YUSUF ZELDA'.split(' ');
const LAST = 'ABBOTT BURKE COLE DIAZ EASTON FOSS GREER HOLT IVES JENSEN KERR LOWE MOSS NOLAN ORTIZ PIKE QUINN REED STONE TRAN VANCE WEBB ADAIR BOONE CASTRO DUNN ELLIS FROST GRANT HAYES IBARRA JOYCE KLINE LARK MERCER NASH OAKES PRICE RHODES SOTO TATE UPTON VEGA WILDE YANG ZIMMER'.split(' ');
const SHOPS = ['Groceries', 'Gas', 'Lunch', 'Pharmacy', 'Hardware store', 'Coffee', 'Bookstore', 'Dinner out', 'Pet food', 'Phone bill', 'Haircut', 'Bakery'];

function dice(seed) { // mulberry32
  let a = seed >>> 0;
  const next = () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  next.int = (lo, hi) => lo + Math.floor(next() * (hi - lo + 1));
  next.pick = (list) => list[Math.floor(next() * list.length)];
  next.bell = () => (next() + next() + next() + next() + next() + next() - 3) / 0.7071;
  return next;
}
const number = (i) => String(40010000 + i * 7).padStart(10, '0');

function text(out, at, s, len) { for (let i = 0; i < len; i++) out[at + i] = i < s.length ? s.charCodeAt(i) : 0x20; }
function packed(out, at, value, len) {
  const h = String(Math.abs(value)).padStart(len * 2 - 1, '0') + (value < 0 ? 'd' : 'c');
  if (h.length > len * 2) throw new Error(value + ' does not fit');
  for (let i = 0; i < len; i++) out[at + i] = parseInt(h.substr(i * 2, 2), 16);
}
function unpack(b, at, len) { let v = 0; for (let i = 0; i < len; i++) { const x = b[at + i]; v = v * 10 + (x >> 4); if (i < len - 1) v = v * 10 + (x & 15); else if ((x & 15) === 13) v = -v; } return v; }

function writeAccount(out, at, a) {
  out.fill(0x20, at, at + MASTER);
  text(out, at, a.number, 10); text(out, at + 10, a.name, 30); text(out, at + 40, a.type, 1); text(out, at + 41, a.status, 1);
  packed(out, at + 42, a.balance, 6); packed(out, at + 48, a.rate, 4);
  out[at + 52] = (a.days >> 8) & 255; out[at + 53] = a.days & 255;
  text(out, at + 54, a.last, 8); packed(out, at + 62, a.accrued, 8);
  if (a.type === 'D') { packed(out, at + 70, a.ytd, 5); packed(out, at + 75, a.fees, 5); packed(out, at + 80, a.limit, 4); }
  else { packed(out, at + 70, a.orig, 6); text(out, at + 76, a.term, 3); packed(out, at + 79, a.paid, 6); packed(out, at + 85, a.due, 5); }
}
function readAccount(b, at) {
  const s = (o, n) => String.fromCharCode(...b.subarray(at + o, at + o + n));
  const a = { number: s(0, 10), name: s(10, 30).trimEnd(), type: s(40, 1), status: s(41, 1), balance: unpack(b, at + 42, 6), rate: unpack(b, at + 48, 4), days: (b[at + 52] << 8 | b[at + 53]) << 16 >> 16, last: s(54, 8), accrued: unpack(b, at + 62, 8) };
  if (a.type === 'D') Object.assign(a, { ytd: unpack(b, at + 70, 5), fees: unpack(b, at + 75, 5), limit: unpack(b, at + 80, 4) });
  else Object.assign(a, { orig: unpack(b, at + 70, 6), term: s(76, 3), paid: unpack(b, at + 79, 6), due: unpack(b, at + 85, 5) });
  return a;
}
function writeTran(out, at, t) { text(out, at, t.account, 10); text(out, at + 10, String(t.seq).padStart(6, '0'), 6); text(out, at + 16, t.code, 2); packed(out, at + 18, t.amount, 6); text(out, at + 24, t.memo, 26); }

// What each customer is like. Some have a part to play on one night of the month.
function customers() {
  const r = dice(SEED), list = [], parts = new Map(), q = dice(SEED + 1);
  for (const [part, n] of [['empty', 31], ['busy', 62], ['closed', 14], ['frozen', 20]]) for (let k = 0; k < n;) { const i = q.int(40, COUNT - 1); if (!parts.has(i)) { parts.set(i, part); k++; } }
  for (let i = 0; i < COUNT; i++) {
    const a = { i, number: number(i), name: i < PEOPLE.length ? PEOPLE[i][0] : r.pick(FIRST) + ' ' + r.pick(LAST), status: 'A', rate: 0, days: 0, last: '20270226', accrued: 0 };
    const p = r(), part = parts.get(i) || '';
    if (i >= PEOPLE.length && p < 0.26 && !part) {
      a.type = 'L'; a.orig = Math.min(90000000, Math.max(200000, Math.round(Math.exp(14.6 + r.bell() * 0.9) / 100) * 100));
      a.balance = Math.round(a.orig * (0.15 + r() * 0.8)); a.rate = r.pick([5250, 6125, 6875, 7500]); a.term = r.pick(['060', '120', '180', '360']);
      a.due = Math.max(2500, Math.round(a.orig * (a.rate / 1200000 + 0.7 / +a.term))); a.due = Math.min(a.due, a.balance); a.paid = 0;
      a.payday = i % 27 + 1; a.pays = r() < 0.965;
    } else {
      a.type = 'D'; a.balance = i < PEOPLE.length ? PEOPLE[i][1] : Math.min(25000000, Math.round(Math.exp(12.6 + r.bell() * 1.4)));
      a.limit = r.pick([0, 0, 30000, 50000, 100000]); a.ytd = Math.round(a.balance * 0.004 * r()); a.fees = 0;
      a.pay = r() < 0.62 ? r.int(60000, 320000) : 0; a.payOn = r() < 0.6 ? [1, 15] : [12, 26]; a.spends = i < PEOPLE.length ? 0.6 : r() * 0.6; a.rent = r() < 0.2 ? r.int(60000, 190000) : 0;
      if (i >= PEOPLE.length && !part && r() < 0.012) { a.balance = -r.int(500, 25000); a.limit = 50000; a.days = r.int(1, 20); }
      if (part === 'empty') Object.assign(a, { balance: 0, limit: 0, ytd: 0 });
      if (part === 'busy') Object.assign(a, { balance: 2000 + i % 900, limit: 100000 });
      if (part === 'closed') Object.assign(a, { balance: 0, status: 'C', ytd: 0 });
      if (part === 'frozen') a.status = 'F';
      if (part) { a.pay = a.rent = a.spends = 0; }
      if (i < PEOPLE.length) { a.limit = 50000; a.rent = 0; }
      if (a.rent > a.balance / 2) a.rent = 0;
      if (!a.pay && a.balance < 60000) a.spends *= 0.1;
    }
    a.part = part; list.push(a);
  }
  let e = 0, b = 0, c = 0, f = 0;
  for (const a of list) a.night = a.part === 'empty' ? e++ % 31 + 1 : a.part === 'busy' ? b++ % 31 + 1 : a.part === 'closed' ? (c++ * 5) % 31 + 1 : a.part === 'frozen' ? (f++ * 3) % 31 + 1 : 0;
  return list;
}
function master(list) { const out = new Uint8Array(list.length * MASTER); list.forEach((a, i) => writeAccount(out, i * MASTER, a)); return out; }

const date = (day) => '202703' + String(day).padStart(2, '0'); // March 1, 2027 is a Monday
function day(list, d) { // what customers do on day d, in the order it happened
  const r = dice(SEED * 1000 + d), out = [], weekend = d % 7 === 6 || d % 7 === 0;
  const add = (when, a, code, amount, memo) => out.push({ when, account: typeof a === 'string' ? a : a.number, code, amount, memo });
  for (const a of list) {
    if (a.type === 'L') { if (a.pays && a.payday === d) add(r(), a, 'LP', a.due, 'Loan payment'); continue; }
    if (a.night === d) {
      const t = r() * 0.5;
      if (a.part === 'empty') { const x = r.int(1500, 9000); add(t, a, 'DP', x, 'Cash deposit'); add(t + 0.2, a, 'CP', x, r.pick(SHOPS)); }
      if (a.part === 'busy') for (let k = 0; k < 6; k++) add(t + k * 0.05, a, 'CP', r.int(600, 2400), SHOPS[(a.i + k) % SHOPS.length]);
      if (a.part === 'closed') add(t, a, 'DP', r.int(2000, 30000), 'Refund');
      if (a.part === 'frozen') { add(t, a, 'WD', r.int(2000, 40000), 'Cash'); add(t + 0.1, a, 'DP', r.int(2000, 40000), 'Transfer in'); }
    }
    if (a.part === 'busy' && a.night + 4 === d) add(r(), a, 'DP', 40000, 'Cash deposit');
    if (a.pay && a.payOn.includes(d)) add(r() * 0.2, a, 'DP', a.pay, 'Payroll');
    if (a.rent && d === 1 + a.i % 3) add(0.2 + r() * 0.8, a, 'CK', a.rent, 'Rent');
    if (r() < a.spends * (weekend ? 0.7 : 1)) for (let k = r.int(1, 2); k; k--) add(0.1 + r() * 0.9, a, r() < 0.12 ? 'WD' : 'CP', 0, '');
  }
  for (const t of out) if (!t.memo) { if (t.code === 'WD') { t.amount = r.int(1, 15) * 2000; t.memo = 'Cash'; } else { t.amount = Math.round(Math.exp(7.9 + r.bell() * 0.8)); t.memo = r.pick(SHOPS); } }
  if (r() < 0.6) add(r(), '0040' + String(r.int(100000, 199999) * 7 + 3).slice(-6), 'DP', r.int(1000, 90000), 'Deposit by mail');
  return out.sort((x, y) => x.when - y.when);
}
function trans(items) { const out = new Uint8Array(items.length * TRAN); items.forEach((t, i) => { t.seq = i + 1; writeTran(out, i * TRAN, t); }); return out; }

const RULES = { fee: 2500, feeMax: 3, late: 4000, tiers: [[0, 1500], [1000000, 3500], [5000000, 4250]] };
const pad = (n, w) => String(n).padStart(w, '0');
const card = (day, rules) => (date(day) + (day === 31 ? 'Y' : 'N') + pad(rules.fee, 5) + rules.feeMax + pad(rules.late, 5) + rules.tiers.map(([f, r]) => pad(f, 11) + pad(r, 6)).join('')).padEnd(80);

const api = { COUNT, MASTER, TRAN, PEOPLE, RULES, dice, number, customers, master, day, trans, card, date, readAccount, writeAccount, writeTran, unpack };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.World = api;
})(typeof self !== 'undefined' ? self : globalThis);
