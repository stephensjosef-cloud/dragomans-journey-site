// Drives the built Proof Machine page (T-93): your own files the way a tester tried to fool it, then the look at four widths.
// From _build/, after a build:  NODE_PATH=$(npm root -g) node tools/test_proof.mjs [folder for pictures] [axe.min.js]
import {createRequire} from 'module';
import {fileURLToPath} from 'url';
import assert from 'assert';
import fs from 'fs';
import os from 'os';
import path from 'path';
const { chromium } = createRequire(import.meta.url)('playwright');
const [shots, axeFile] = process.argv.slice(2);
const url = 'file://' + path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../out-themed/proof-machine.html');
const D = fs.mkdtempSync(path.join(os.tmpdir(), 'pm-')), w = (n, s) => (fs.writeFileSync(D + '/' + n, s, 'latin1'), D + '/' + n);
const b = await chromium.launch(), bad = [];

async function tricks() {
  const p = await b.newPage({ viewport: { width: 390, height: 844 } }), errs = [], sent = [];
  p.on('pageerror', (e) => errs.push(e.message)); p.on('request', (r) => { if (!/^(data|blob):|fonts\.g/.test(r.url()) && r.url() !== url && !r.url().endsWith('favicon.svg')) sent.push(r.url()); });
  await p.goto(url); await p.waitForSelector('.rep');
  const t = (s) => p.textContent(s), go = async (id = '#run') => { await p.click(id); await p.waitForFunction(() => document.getElementById('run').textContent === 'Compare the two files'); await p.waitForTimeout(150); };
  const pick = async (o, n, lay) => { await p.setInputFiles('#fileold', o); await p.setInputFiles('#filenew', n); await p.fill('#layold', lay); };
  const lay = '01 R.\n 05 ACCT-NO PIC 9(4).\n 05 NM PIC X(5).\n 05 BAL PIC S9(3)V99.\n';
  const o = w('o.txt', '0001ANN  001000002BEN  00200'), n = w('n.txt', '0001ANN  001000002BEN  00200');
  await pick(o, n, lay); await go(); assert.equal(await t('#head'), 'Every account matches.');
  w('n.txt', '0001ANN  001000002BEN  00999'); await go(); // the file changes on disk under the page
  assert(/Pick both files again/.test(await t('#err')) || /is different|match\.$/.test(await t('#head')) && !/Every/.test(await t('#head')), 'stale file: ' + await t('#head'));
  await pick(o, w('n2.txt', '0001ANN  001000002BEN  00200'), lay); await go(); assert.equal(await t('#head'), 'Every account matches.');
  await p.setInputFiles('#filenew', w('n3.txt', 'x')); assert.equal(await t('#head'), 'Nothing compared yet'); assert(!(await p.isVisible('#save')));
  // a total line at the end of a CSV
  await pick(o, w('n.csv', 'ACCT_NO,NM,BAL\n0001,ANN,1.00\n0002,BEN,2.00\nTOTAL,3.00\n'), lay); await go(); assert(/Record 3 of the new file has 2 columns/.test(await t('#err'))); assert(await p.isVisible('#set'));
  await p.fill('#s-newLast', '1'); await go('#again'); assert.equal(await t('#head'), 'Every account matches.'); assert(/records you skipped: 1 at the end of the new file/.test(await t('.rep')));
  // a repeating account number: asks, keeps the money totals
  await pick(w('d.txt', '0001ANN  001000001BEN  00200'), w('d2.txt', '0001ANN  001000001BEN  00300'), lay); await go(); assert(/ACCT-NO isn’t different/.test(await t('#err')));
  await p.selectOption('#s-key', 'ACCT-NO'); await go('#again'); assert(/Total BAL/.test(await t('.rep')) && /\$1\.00/.test(await t('.rep')), 'money kept');
  assert(/0001/.test(await t('#one')) && /0001/.test(await t('.rep')), 'an account number keeps its zeros');
  // a leading space can be seen
  await pick(o, w('s.txt', '0001 ANN 001000002BEN  00200'), lay); await go(); assert(/␣ANN/.test(await t('.rep')));
  // both Save buttons hand over a file
  for (const [id, name] of [['#save', 'proof-report.html'], ['#savecsv', 'proof-differences.csv']]) {
    const [d] = await Promise.all([p.waitForEvent('download'), p.click(id)]); assert.equal(d.suggestedFilename(), name);
    const s = fs.readFileSync(await d.path(), 'utf8'); assert(/BEN|NM/.test(s) && (name.endsWith('csv') || /^<!DOCTYPE html>.*<title>/.test(s)), name);
  }
  assert.deepEqual(errs, []); assert.deepEqual(sent, []);
  await p.close();
}

async function look(width) {
  const p = await b.newPage({ viewport: { width, height: width > 1000 ? 900 : 844 } });
  p.on('pageerror', (e) => bad.push(`${width}: ${e.message}`));
  await p.goto(url); await p.waitForSelector('.rep'); await p.evaluate(() => document.fonts.ready);
  for (const night of ['slipped', 'unpaid', 'clean']) {
    await p.click(`[data-k=${night}]`); await p.waitForFunction((k) => document.querySelector(`[data-k=${k}]`).getAttribute('aria-pressed') === 'true', night);
    const at = `${width} ${night}`;
    (await p.evaluate(() => {
      const wide = document.documentElement.clientWidth;
      return [...[...document.querySelectorAll('main *,.dj-bar *,.foot *')].filter((e) => !e.closest('svg') && e.getBoundingClientRect().right > wide + 1).map((e) => 'past the edge: ' + e.textContent.slice(0, 40)),
        ...(document.documentElement.scrollWidth > wide ? ['scrolls sideways'] : [])];
    })).forEach((s) => bad.push(`${at}: ${s}`));
    if (axeFile) {
      await p.evaluate(fs.readFileSync(axeFile, 'utf8'));
      (await p.evaluate(() => axe.run(document, { runOnly: ['wcag2a', 'wcag2aa'] }).then((r) => r.violations.map((x) => x.id + ' ' + x.nodes[0].target)))).forEach((s) => bad.push(`${at}: axe ${s}`));
    }
    if (shots) await p.screenshot({ path: `${shots}/${width}-${night}.png`, fullPage: true });
  }
  await p.close();
}
await Promise.all([tricks().catch((e) => bad.push('own files: ' + e.message)), ...[320, 375, 390, 1440].map(look)]);
await b.close();
bad.forEach((s) => console.log('FAIL ' + s));
console.log(bad.length ? `${bad.length} wrong` : 'PASS test_proof: own files, both Save buttons, three nights at 320, 375, 390 and 1440' + (axeFile ? ', axe clean' : ''));
process.exit(bad.length ? 1 : 0);
