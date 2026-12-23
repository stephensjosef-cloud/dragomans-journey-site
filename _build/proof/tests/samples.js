// Checks the three sample nights against the game's own numbers (night.json, printed by ../../signit/bank.py, which ran the COBOL and the AI's Java).
const P = require('../engine/proof.js'), S = require('../engine/samples.js'), fs = require('fs'), zlib = require('zlib'), path = require('path'), assert = require('assert');
const rows = S.unpackNight(zlib.gunzipSync(Buffer.from(fs.readFileSync(path.join(__dirname, '../engine/night.b64'), 'utf8'), 'base64')).toString());
const night = JSON.parse(fs.readFileSync(path.join(__dirname, 'night.json')));
const run = (w) => P.compare(P.openFixed(S.oldFile(rows, P.table('037')), P.parseLayout(S.LAYOUT)), P.openTable(S.newFile(rows, w)));
const bal = (r) => r.stats.find((s) => s.name === 'BALANCE');
const a = run('slipped'), b = run('unpaid'), c = run('clean');
for (const r of [a, b, c]) { assert.equal(r.countOld, night.accounts); assert.equal(r.countNew, night.accounts); assert.deepEqual(r.key, ['ACCT-NUMBER']); assert.equal(r.leftOut.length, 0); assert.deepEqual(r.money, ['BALANCE']); }
assert.equal(a.changed, 8); assert.equal(bal(a).totalOld, bal(a).totalNew); assert.equal(bal(a).high, bal(a).low); assert.equal(bal(a).low, 534725n); assert.equal(a.findings[0].o, 411);
for (const [i] of S.SLIPPED) assert(rows[i].type === 'D' && rows[i + 1].type === 'D' && rows[i].after > 0, 'pair ' + i);
assert.equal(b.changed, night.savers); assert.equal(P.fixedPoint(bal(b).low, 2), night.old_interest); assert.equal(bal(b).high, 0n);
night.people.forEach((p, i) => { assert.equal(rows[i].name, p.name); assert.equal(P.show(b, 3, i, 0).text.replace(/,/g, ''), p.old); assert.equal(P.show(b, 3, i, 1).text.replace(/,/g, ''), p.new); });
assert.equal(c.verdict, 'match');
console.log('sample nights agree with the game: ' + night.savers + ' savers, $' + night.old_interest);
if (process.argv[2]) { fs.writeFileSync(process.argv[2] + '/old.dat', S.oldFile(rows, P.table('037'))); for (const w of ['slipped', 'unpaid', 'clean']) fs.writeFileSync(process.argv[2] + '/' + w + '.csv', S.newFile(rows, w)); fs.writeFileSync(process.argv[2] + '/layout.cpy', S.LAYOUT); }
