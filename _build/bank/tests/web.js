// The two web builds against the two ordinary builds, on the page's month, plus how long each takes.
// node web.js FOLDER NIGHTS (after month.js, cobol.sh and bank.Main have written the folder)
const W = require('../world.js'), fs = require('fs'), assert = require('assert'), f = process.argv[2], n = +process.argv[3];
const Cobol = require('../compiled/cobol.js'), Java = require('../compiled/bank.js');
(async () => {
  const wasmBinary = fs.readFileSync(__dirname + '/../compiled/cobol.wasm'); let old = fs.readFileSync(f + '/master.dat'), tc = 0, tj = 0, ts = 0;
  Java.open(new Int8Array(old));
  for (let d = 1; d <= n; d++) {
    const tran = fs.readFileSync(`${f}/tran-${d}.dat`), card = fs.readFileSync(`${f}/card-${d}.dat`, 'utf8');
    let t = performance.now(); const m = await Cobol({ wasmBinary }); ts += performance.now() - t; t = performance.now();
    m.FS.writeFile('OLDMAST.DAT', old); m.FS.writeFile('TRANIN.DAT', tran); m.FS.writeFile('CARD.DAT', card);
    assert.equal(m.callMain([]), 0); old = m.FS.readFile('NEWMAST.DAT'); const rpt = m.FS.readFile('REPORT.DAT'); tc += performance.now() - t;
    t = performance.now(); Java.night(card, new Int8Array(tran)); tj += performance.now() - t;
    assert(Buffer.from(old).equals(fs.readFileSync(`${f}/cobol-${d}.dat`)), 'cobol master ' + d);
    assert(Buffer.from(rpt).equals(fs.readFileSync(`${f}/cobol-${d}.rpt`)), 'cobol report ' + d);
    assert.equal(Java.report(), Buffer.from(rpt).toString('latin1'), 'java report ' + d); assert.equal(Java.table(), fs.readFileSync(`${f}/java-${d}.csv`, 'latin1'), 'java table ' + d);
  }
  console.log(n, 'nights the same in the browser builds. ms a night: start', (ts / n).toFixed(1), 'COBOL', (tc / n).toFixed(1), 'Java', (tj / n).toFixed(1));
})();
