// Checks records that share a key (T-99): a copy anywhere in the new file is an extra, and never moves the blame to a record that didn't change.
// Usage: node repeats.js [how many random files] [seed]
const P = require('../engine/proof.js'), S = require('../engine/samples.js'), fs = require('fs'), zlib = require('zlib'), path = require('path'), assert = require('assert');
const rows = S.unpackNight(zlib.gunzipSync(Buffer.from(fs.readFileSync(path.join(__dirname, '../engine/night.b64'), 'utf8'), 'base64')).toString());
const old = S.oldFile(rows, P.table('037')), good = new TextDecoder().decode(S.newFile(rows, 'clean')).trimEnd().split('\n');
const night = (change) => { const l = good.slice(); change(l); return P.compare(P.openFixed(old, P.parseLayout(S.LAYOUT)), P.openTable(new TextEncoder().encode(l.join('\n') + '\n'))); };
const says = (r) => [r.changed, r.missing, r.extra, r.missingAgain, r.extraAgain];
let r = night((l) => { l[1] = l[1].replace('0040010000', '0040010007'); }); // one account takes the next one's number
assert.deepEqual(says(r), [0, 1, 1, 0, 1]); assert.equal(r.findings[0].o, 0); assert.equal(r.findings[1].n, 0);
r = night((l) => l.splice(5, 0, l[5].replace(/,(-?[\d.]+),(\d+),/, ',999.99,$2,'))); assert.deepEqual(says(r), [0, 0, 1, 0, 1]); assert.equal(r.findings[0].n, 4); // a changed copy above the real one
r = night((l) => l.splice(6, 0, l[5])); assert.deepEqual(says(r), [0, 0, 1, 0, 1]);
r = night((l) => l.push('0099999999,NOBODY,D,1.00,0,2026-08-31')); assert.deepEqual(says(r), [0, 0, 1, 0, 0]);
r = night((l) => { l.push(...good.slice(1)); }); assert.deepEqual(says(r), [0, 0, rows.length, 0, rows.length]);
r = night((l) => { l[5] = l[5].replace(/,(-?[\d.]+),(\d+),/, ',999.99,$2,'); l.splice(5, 0, l[5]); }); assert.deepEqual(says(r), [1, 0, 1, 0, 1]); // the real one is gone, so one of the two is still wrong

// Random files with few keys: as many records go together unchanged as the two files can hold, and the counts add up.
const N = +process.argv[2] || 3000; let x = +process.argv[3] || 1; const rnd = (n) => { x = (x * 1103515245 + 12345) & 0x7fffffff; return (x >> 8) % n; };
const lay = P.parseLayout('01 R.\n05 ACCT-NO PIC 9(2).\n05 NM PIC X(1).\n05 BAL PIC 9(1)V99.'), bytes = (s) => new TextEncoder().encode(s);
for (let t = 0; t < N; t++) {
  const one = () => [String(rnd(4)).padStart(2, '0'), 'AB'[rnd(2)], String(rnd(3)).padStart(3, '0')], a = Array.from({ length: 1 + rnd(9) }, one), b = Array.from({ length: 1 + rnd(9) }, () => (rnd(3) ? a[rnd(a.length)] : one()));
  let res; try { res = P.compare(P.openFixed(bytes(a.map((v) => v.join('')).join('')), lay), P.openTable(bytes('ACCT_NO,NM,BAL\n' + b.map((v) => v[0] + ',' + v[1] + ',' + v[2][0] + '.' + v[2].slice(1)).join('\n') + '\n')), { key: ['ACCT-NO'] }); }
  catch (e) { assert(/Not one record/.test(e.message) && !a.some((v) => b.some((w) => w[0] === v[0])), e.message); continue; }
  const count = (l, f) => l.reduce((m, v) => m.set(f(v), (m.get(f(v)) || 0) + 1), new Map()), both = (f) => { const p = count(a, f), q = count(b, f); let n = 0; for (const [k, v] of p) n += Math.min(v, q.get(k) || 0); return n; };
  const same = both((v) => v.join()), mates = both((v) => v[0]), keyA = new Set(a.map((v) => v[0])), keyB = new Set(b.map((v) => v[0]));
  const gone = a.filter((v) => !keyB.has(v[0])).length, only = b.filter((v) => !keyA.has(v[0])).length;
  assert.deepEqual([res.paired, res.changed, res.missing, res.extra, res.missingAgain, res.extraAgain], [mates, mates - same, a.length - mates, b.length - mates, a.length - mates - gone, b.length - mates - only], JSON.stringify([a, b]));
}
console.log('repeated keys: six changed nights and ' + N + ' random files came out right');
