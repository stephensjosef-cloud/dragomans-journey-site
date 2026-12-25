// What each wrong line does over the month, and when the check first sees it. Also times the check.
const W = require('../world.js'), P = require('../../proof/engine/proof.js'), fs = require('fs'), path = require('path');
const Java = require('../compiled/bank.js'), f = process.argv[2], n = 31;
const layout = P.parseLayout(fs.readFileSync(path.join(__dirname, '../cobol/BANKMAST.cpy'), 'utf8').replace(/:PFX:/g, 'ACCT'));
const area = layout.areas.find((a) => a.name === 'ACCT-DETAIL'); const views = { [area.id]: { on: 'ACCT-TYPE-CODE', map: { D: area.views.indexOf('ACCT-DEPOSIT-DETAIL'), L: area.views.indexOf('ACCT-LOAN-DETAIL') } } };
for (const s of ['', 'ROUND_DOWN', 'YEAR_360', 'ZERO_IS_OVERDRAWN', 'NO_FEE_LIMIT', 'OUT_BEFORE_IN', 'LOSE_THE_LEFTOVER']) {
  Java.open(new Int8Array(fs.readFileSync(f + '/master.dat'))); if (s) Java.swap(s, true); const line = []; let t = 0, res;
  for (let d = 1; d <= n; d++) {
    Java.night(fs.readFileSync(`${f}/card-${d}.dat`, 'utf8'), new Int8Array(fs.readFileSync(`${f}/tran-${d}.dat`)));
    const a = performance.now(); res = P.compare(P.openFixed(new Uint8Array(fs.readFileSync(`${f}/cobol-${d}.dat`)), layout, { encoding: 'ascii', views }), P.openTable(new TextEncoder().encode(Java.table()))); t += performance.now() - a;
    line.push(res.stats.find((x) => x.name === 'ACCT-CURR-BAL').changed + '/' + res.changed);
  }
  console.log((s || 'right').padEnd(18), line.join(' '), '|', (t / n).toFixed(0) + 'ms', res.verdict, res.key, res.leftOut.map((x) => x.name + ': ' + x.why).join('; '));
  if (!s) console.log(res.stats.map((x) => x.name + ' ' + x.totalOld).join('\n'));
}
