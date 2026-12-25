// Made-up nights built to be awkward: huge and tiny balances, exact half cents, odd rules, bad transactions.
// The browser COBOL and the browser Java each run them, night after night, and every account and every report line has to agree.
// node wild.js BANKS SEED
const W = require('../world.js'), fs = require('fs'), assert = require('assert');
const Cobol = require('../compiled/cobol.js'), Java = require('../compiled/bank.js'), wasmBinary = fs.readFileSync(__dirname + '/../compiled/cobol.wasm');
const banks = +process.argv[2], r = W.dice(+process.argv[3] || 1), D9 = 99999999999;
const some = (list) => r.pick(list), money = (hi) => some([0, 1, 50, 99, 100, hi, hi - 1, r.int(0, 100), r.int(0, 100000), r.int(0, 10000000), Math.floor(r() * hi)]);
const signed = (hi) => (r() < 0.3 ? -1 : 1) * money(hi);
function account(i) {
  const a = { number: String(i * 3 + 5).padStart(10, '0'), name: 'TEST ' + i, type: r() < 0.6 ? 'D' : 'L', status: some(['A', 'A', 'A', 'A', 'C', 'F']), balance: some([signed(D9), signed(200000), 0, r.int(-60000, 60000)]), rate: some([0, 1, 5250, 6875, 9999999, r.int(0, 30000)]), days: some([0, 1, 9998, 9999, r.int(0, 60)]), last: '20270226', accrued: signed(some([999999999999999, 5000, 15000, 100000000])) };
  if (a.type === 'D') Object.assign(a, { ytd: signed(999999999), fees: money(999999999), limit: some([0, 30000, 9999999, r.int(0, 60000)]) });
  else Object.assign(a, { orig: money(D9), term: '360', paid: money(D9), due: money(999999999) });
  return a;
}
const pad = (n, w) => String(n).padStart(w, '0');
(async () => {
  let nights = 0, checked = 0, moved = 0; const reasons = {};
  for (let b = 0; b < banks; b++) {
    const list = Array.from({ length: 120 }, (_, i) => account(i)); let old = W.master(list); Java.open(new Int8Array(old));
    for (let n = 0; n < 6; n++) {
      const items = [];
      for (let k = r.int(0, 400); k; k--) { const near = W.readAccount(old, r.int(0, 119) * W.MASTER); items.push({ account: r() < 0.02 ? some(['0000000000', '0000000006', '9999999999']) : near.number, code: r() < 0.03 ? some(['XX', '  ']) : near.type === 'L' ? some(['LP', 'LP', 'LP', 'DP']) : some(['DP', 'WD', 'CP', 'CK', 'CP', 'LP']), amount: some([Math.abs(near.balance), Math.min(D9, Math.abs(near.balance) + 1), r.int(1, 30000), signed(D9), r.int(1, 3000)]), memo: 'x' }); }
      if (r() < 0.3) { const x = W.readAccount(old, r.int(0, 119) * W.MASTER).number; for (let k = 0; k < 14; k++) items.push({ account: x, code: 'CP', amount: r.int(1, 900), memo: 'x' }); }
      const tiers = r() < 0.5 ? W.RULES.tiers : [0, 1, 2].map(() => [money(D9), some([0, 1500, 20000, 999999, r.int(0, 20000)])]);
      const card = ('202703' + pad(n + 1, 2) + some(['Y', 'N']) + pad(some([0, 1, 2500, 3500, 99999]), 5) + r.int(0, 9) + pad(some([0, 1, 4000, 99999]), 5) + tiers.map(([f, t]) => pad(f, 11) + pad(t, 6)).join('')).padEnd(80);
      const tran = W.trans(items), m = await Cobol({ wasmBinary });
      m.FS.writeFile('OLDMAST.DAT', old); m.FS.writeFile('TRANIN.DAT', tran); m.FS.writeFile('CARD.DAT', card); assert.equal(m.callMain([]), 0);
      const before = old; old = m.FS.readFile('NEWMAST.DAT'); const rpt = Buffer.from(m.FS.readFile('REPORT.DAT')).toString('latin1');
      Java.night(card, new Int8Array(tran));
      const rows = Java.table().trimEnd().split('\n').slice(1).map((x) => x.split(','));
      const f = (v, d) => (v < 0 ? '-' : '') + String(Math.abs(v)).padStart(d + 1, '0').replace(new RegExp('(\\d{' + d + '})$'), '.$1');
      for (let i = 0; i < 120; i++) {
        const a = W.readAccount(old, i * W.MASTER), want = [a.number, a.name, a.type, a.status, f(a.balance, 2), f(a.rate, 5), String(a.days), a.last, f(a.accrued, 6), ...(a.type === 'D' ? [f(a.ytd, 2), f(a.fees, 2), f(a.limit, 2), '', '', '', ''] : ['', '', '', f(a.orig, 2), a.term, f(a.paid, 2), f(a.due, 2)])];
        const same = rows[i].join() === want.join(); assert(same, 'JAVA ' + rows[i] + '\nCOBOL ' + want + `\nbank ${b} night ${n} ${a.number} was ${JSON.stringify(W.readAccount(before, i * W.MASTER))} card ${card}`);
        const last = Java.why(a.number).trimEnd().split('\n').pop(); if (last) { assert.equal(+last.split('\t')[3], a.balance); moved++; } checked++;
      }
      assert.equal(Java.report(), rpt, `report bank ${b} night ${n} card ${card}`); nights++;
      for (const l of rpt.split('TURNED AWAY\n')[1]?.split('\n') || []) if (l) reasons[l.slice(38)] = (reasons[l.slice(38)] || 0) + 1;
    }
  }
  console.log(nights, 'nights,', checked, 'accounts checked,', moved, 'moved. Turned away:', JSON.stringify(reasons));
})().catch((e) => { console.error(e.message.slice(0, 3000)); process.exit(1); });
