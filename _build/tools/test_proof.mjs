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
  // a record with 1,000 fields: the lists that say which fields go together stay short until someone opens one (T-95; 1,010,401 elements before)
  const big = (x) => '0001' + '1'.repeat(1000) + '0002' + '1'.repeat(999) + x;
  await pick(w('b1.txt', big(1)), w('b2.txt', big(3)), '01 R.\n05 ACCT-NO PIC 9(4).\n05 M OCCURS 100.\n10 D OCCURS 10 PIC 9.'); await go();
  assert.equal(await t('#head'), '1 of 2 accounts doesn’t match.', await t('#err')); assert(await p.evaluate(() => document.querySelectorAll('*').length) < 15000, 'too many elements');
  await p.click('#set summary'); await p.focus('#s-f1000'); assert.equal(await p.evaluate(() => document.querySelectorAll('#s-f1000 option').length), 1002); assert.equal(await p.inputValue('#s-f1000'), 'D(100,10)');
  await p.selectOption('#s-f1000', ''); await go('#again'); assert.equal(await t('#head'), 'Everything it checked matches. 1 field wasn’t checked.', await t('#err')); assert.equal(await p.inputValue('#s-f1000'), '');
  // fields paired by hand: the sign-off page says so, and a pick that can't stand leaves the page working, with its message in sight (T-95)
  await pick(w('h1.txt', '0001005001000000020070020000'), w('h.csv', 'acct_no,bal,hold_amt\n0001,100.00,5.01\n'), '01 R.\n05 ACCT-NO PIC 9(4).\n05 BAL PIC 9(3)V99.\n05 HOLD-AMT PIC 9(3)V99.'); await go(); assert(!/Paired by hand/.test(await t('.rep')));
  const map = async (i, v) => { if (!(await p.isVisible('#s-f1'))) await p.click('#set summary'); await p.focus('#s-f' + i); await p.selectOption('#s-f' + i, v); };
  await map(1, 'hold_amt'); await go('#again'); assert(/Paired by hand, so check that they go together: BAL with hold_amt\./.test(await t('.rep')) && /HOLD-AMT \(it’s in the old file, and nothing was paired with it\), bal \(it’s in the new file, and nothing was paired with it\)/.test(await t('.rep')), await t('#err'));
  await map(2, 'hold_amt'); await go('#again'); assert(/matched to two fields/.test(await t('#err'))); assert(await p.evaluate(() => { const r = document.getElementById('err').getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; }), 'its message is off the screen');
  await map(2, 'bal'); await go('#again'); assert(!/BLANK WHEN ZERO/.test(await t('.rep'))); assert(/Paired by hand, so check that they go together: BAL with hold_amt, HOLD-AMT with bal\./.test(await t('.rep')), await t('#err')); assert(await p.isVisible('#samples')); assert(await p.evaluate(() => document.getElementById('controls').getBoundingClientRect().bottom < document.getElementById('samples').getBoundingClientRect().top), 'the samples sit below your own result');
  await pick(w('z1.txt', '0001     '), w('z.csv', 'acct_no,bal\n0001,0.00\n'), '01 R.\n05 ACCT-NO PIC 9(4).\n05 BAL PIC 9(3)V99 BLANK WHEN ZERO.'); await go(); assert.equal(await t('#head'), 'Every account matches.'); assert(/Where the layout says BLANK WHEN ZERO, a blank counts as zero\./.test(await t('.rep')));
  assert(!(await p.isVisible('#nights')), 'sample nights next to your own result'); await p.click('#bank'); await p.waitForFunction(() => /8 accounts are different/.test(document.getElementById('head').textContent)); assert(!(await p.isVisible('#samples'))); assert(await p.isVisible('#nights'));
  assert.deepEqual(errs, []); assert.deepEqual(sent, []);
  await p.close();
}

// Change it yourself (T-99): the good night's new file in a box, compared while someone types, and the three files to keep.
async function mine() {
  const p = await b.newPage({ viewport: { width: 390, height: 844 } }), errs = []; p.on('pageerror', (e) => errs.push(e.message)); await p.goto(url); await p.waitForSelector('.rep');
  const t = (s) => p.textContent(s), open = async (k) => { await p.click(`[data-k=${k}]`); await p.waitForFunction((k) => document.querySelector(`[data-k=${k}]`).getAttribute('aria-pressed') === 'true', k); };
  await open('mine'); const good = await p.inputValue('#text'); assert.equal(good.split('\n').length, 8414); assert.equal(await t('#caught'), '');
  const change = async (f) => { await p.evaluate(([s, f]) => { const x = document.getElementById('text'), l = s.split('\n'); new Function('l', f)(l); x.value = l.join('\n'); x.dispatchEvent(new Event('input')); }, [good, f]); await p.waitForTimeout(700); return (await t('#head')) + ' / ' + (await t('#caught')); };
  const says = async (f, head, line) => { const s = await change(f); assert(s.startsWith(head + ' / ') && line.test(s.slice(head.length + 3)), f + ' said: ' + s); };
  await says("l[2] = l[2].replace('219273.86', '219272.86')", '1 of 8,412 accounts doesn’t match.', /^1 of 8,412 accounts doesn’t match\. 0040010007, Balance: it was \$219,273\.86 and now it’s \$219,272\.86\.$/);
  await says("l[4] = l[4].replace(',D,', ',S,')", 'The totals match to the penny. 1 account is different.', /^1 of 8,412 accounts doesn’t match\. 0040010021, Acct_Type: it was D and now it’s S\.$/);
  await says('l.splice(5, 1)', '1 account is missing from the new file.', /0040010028, missing\.$/);
  await says('l.splice(5, 0, l[5])', 'The new file has 1 extra record.', /0040010028, one too many\.$/);
  await says("l[1] = l[1].replace('0040010000', '0040010007')", '2 accounts don’t match.', /The first is 0040010000, missing\.$/); assert(/one too many|extra/.test(await t('#list')) && !/lower|higher/.test(await t('#list')), 'blamed an account nobody touched');
  await says("l[5] = l[5].replace(',D,', '\u200b,D,')", 'The totals match to the penny. 1 account is different.', /\[200b\]\.$/);
  await says("l[5] = l[5].replace(',D,', '  ,D,'); [l[7], l[9]] = [l[9], l[7]]", 'Every account matches.', /^You changed it, and every value is still the same\./);
  await says("l[0] = l[0].replace('Balance,', 'Money,')", 'Everything it checked matches. 2 fields weren’t checked.', /weren’t checked: BALANCE, Money\.$/);
  await says("l[4] = l[4] + ','", 'Nothing compared yet', /^Record 4 of the new file has 7 columns and the first line has 6\.$/); assert(!(await p.isVisible('.paper')));
  await says('l.length = 0', 'Nothing compared yet', /^This file is empty\.$/); await says('l.shift()', 'Nothing compared yet', /^None of the field names in the two files match\.$/);
  // a change is still there after a look at another night, a night tapped mid-word wins, and Put it back does
  await change("l[2] = l[2].replace('219273.86', '1.00')"); await open('unpaid'); assert(!(await p.isVisible('#mine'))); await open('mine'); assert(/^1 of 8,412/.test(await t('#head')));
  await p.evaluate(() => { document.getElementById('text').dispatchEvent(new Event('input')); }); await open('clean'); await p.waitForTimeout(700); assert(!(await p.isVisible('#mine')) && await t('#head') === 'Every account matches.');
  await open('mine'); await p.click('#putback'); await p.waitForFunction(() => document.getElementById('head').textContent === 'Every account matches.'); assert.equal(await p.inputValue('#text'), good);
  // the three files, saved, changed and brought back as your own
  const got = {}; for (const [k, n] of [['old', 'NIGHTBAL.DAT'], ['cpy', 'NIGHTBAL.cpy'], ['new', 'night_balances.csv']]) { const [d] = await Promise.all([p.waitForEvent('download'), p.click(`[data-take=${k}]`)]); assert.equal(d.suggestedFilename(), n); got[k] = D + '/' + n; await d.saveAs(got[k]); assert.equal(await t('#took'), n + ' is saved.'); }
  fs.writeFileSync(got.new, fs.readFileSync(got.new, 'utf8').replace('219273.86', '219273.87')); await p.setInputFiles('#fileold', got.old); await p.setInputFiles('#filenew', got.new); await p.fill('#layold', fs.readFileSync(got.cpy, 'utf8')); await p.click('#run');
  await p.waitForFunction(() => /^1 of 8,412/.test(document.getElementById('head').textContent)); assert(!(await p.isVisible('#mine')), 'the box stays beside your own result');
  assert.deepEqual(errs, []); await p.close();
}

// The page's part of T-94: asking for a missing copybook, asking what each code means, DB2, VSAM, floating point, two-byte text.
async function harder() {
  const p = await b.newPage({ viewport: { width: 320, height: 844 } }), errs = []; p.on('pageerror', (e) => errs.push(e.message)); await p.goto(url); await p.waitForSelector('.rep');
  const t = (s) => p.textContent(s), go = async (id = '#run') => { await p.click(id); await p.waitForFunction(() => document.getElementById('run').textContent === 'Compare the two files'); await p.waitForTimeout(150); };
  const pick = async (o, n, lay) => { await p.setInputFiles('#fileold', o); await p.setInputFiles('#filenew', n); await p.fill('#layold', lay); };
  const hx = (h) => Buffer.from(h.replace(/ /g, ''), 'hex').toString('latin1'), fits = async (at) => { const x = await p.evaluate(() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]); if (x[0] > x[1]) bad.push('own files, ' + at + ': scrolls sideways'); };
  const axe = async (at) => { if (!axeFile) return; await p.evaluate(fs.readFileSync(axeFile, 'utf8')); (await p.evaluate(() => axe.run(document, { runOnly: ['wcag2a', 'wcag2aa'] }).then((r) => r.violations.map((x) => x.id + ' ' + x.nodes[0].target)))).forEach((s) => bad.push(`own files, ${at}: axe ${s}`)); };
  const snap = async (n) => { if (shots) await (await p.$('#own')).screenshot({ path: `${shots}/own-${n}.png` }); };
  // a copybook inside a copybook, and a table that changes length
  await pick(w('a.dat', '0001200100002000002100300'), w('a.csv', 'ACCT_NO,N,AMT(1),AMT(2)\n1,2,1.00,2.00\n2,1,3.00,\n'), '01 R.\n   COPY ACCT.\n'); await go();
  assert(/pulls in ACCT/.test(await t('#err'))); await p.fill('[data-book=ACCT]', 'not a copybook.'); await go(); assert(/level number/.test(await t('#err')) && await p.isVisible('[data-book=ACCT]'), 'a bad copybook can be fixed'); await p.fill('[data-book=ACCT]', '05 ACCT-NO PIC 9(4).\nCOPY AMTS.'); await go(); assert(/pulls in AMTS/.test(await t('#err')), await t('#err'));
  await fits('copybooks'); await axe('copybooks'); await snap('copybooks');
  await p.fill('[data-book=AMTS]', '05 N PIC 9.\n05 AMT PIC 9(3)V99 OCCURS 1 TO 3 DEPENDING ON N.'); await go(); assert.equal(await t('#head'), 'Everything it checked matches. 1 field wasn’t checked.', await t('#err') + await t('#head')); assert(/10 to 15 bytes a record/.test(await t('.rep')), await t('.rep')); assert(/own counts/.test(await t('.rep')) && /A blank in the new file/.test(await t('.rep')));
  // three kinds of record, told apart by a field
  const kinds = '01 HEAD-REC.\n05 KIND PIC X.\n05 RUN-NO PIC 9(4).\n01 DETAIL-REC.\n05 FILLER PIC X.\n05 ACCT-NO PIC 9(3).\n05 AMT PIC S9(5)V99 COMP-3.\n01 TRAILER-REC.\n05 FILLER PIC X.\n05 HOW-MANY PIC 9(2).';
  const rec = (h) => hx((h.replace(/ /g, '').length / 2 + 4).toString(16).padStart(4, '0') + '0000' + h), three = (amt) => rec('C8F1F2F3F4') + rec('C4F0F0F1' + amt) + rec('C4F0F0F20000100D') + rec('E3F0F2');
  await pick(w('k1.dat', three('0012345C')), w('k2.dat', three('0012346C')), kinds); await go(); assert(/3 kinds of record/.test(await t('#err')), await t('#err'));
  await p.selectOption('#ask select', 'by KIND'); assert.deepEqual(await p.$$eval('[data-code]', (x) => x.map((e) => e.dataset.code + e.value)), ['D1', 'H0', 'T2']); await fits('kinds'); await axe('kinds'); await snap('kinds');
  await go(); if (await t('#err')) { assert(/isn’t different|isn’t in every|Pick what/.test(await t('#err')), await t('#err')); await p.selectOption('#s-key', 'position'); await go('#again'); }
  assert.equal(await t('#head'), '1 of 4 records doesn’t match.'); assert(/KIND decided what each record means: "H" is HEAD-REC \(1\), "D" is DETAIL-REC \(2\)/.test(await t('.rep')), await t('.rep')); assert(/\$123\.45/.test(await t('.rep')));
  await p.selectOption('#s-key', 'KIND'); assert(!(await p.isVisible('.rep')), 'a changed setting takes the old report away');
  // a REDEFINES has to be answered before anything is compared
  await pick(w('r1.dat', hx('F1F1 E2 D7C1C9C4 F1F2 D5 0012345C')), w('r2.dat', hx('F1F1 E2 D7C1C9C4 F1F2 D5 0012355C')), '01 R.\n05 ACCT-NO PIC 99.\n05 KIND PIC X.\n05 NOTE PIC X(4).\n05 AMT REDEFINES NOTE PIC S9(5)V99 COMP-3.'); await go();
  assert(/NOTE has more than one meaning/.test(await t('#err')), await t('#err')); assert(!(await p.isVisible('.rep'))); await p.selectOption('#ask select', 'by KIND'); await p.selectOption('#ask select', 'by ACCT-NO'); await p.selectOption('#ask select', 'by KIND'); assert.deepEqual(await p.$$eval('[data-code]', (x) => x.map((e) => e.dataset.code + e.value)), ['N1', 'S0']);
  await go(); assert.equal(await t('#err') + await t('#head'), '1 of 2 accounts doesn’t match.');
  // a DB2 unload with a null, against a CSV
  await pick(w('u.dat', hx('F0F0F1 00 12345C F0F0F2 6F 00000C')), w('u.csv', 'ID,BAL\n001,123.45\n002,0\n'), "LOAD DATA LOG NO INDDN SYSREC00 INTO TABLE P.ACCT ( ID POSITION(1:3) CHAR(3), BAL POSITION(5:7) DECIMAL(5,2) NULLIF(4)='?' )"); await go();
  assert.equal(await t('#err') + await t('#head'), 'The totals match to the penny. 1 record is different.'); assert(/\(not there\)/.test(await t('.rep')) && /Only the new file has it/.test(await t('#one')), await t('#one'));
  // a VSAM file printed by IDCAMS, floating point, and Japanese text
  const list = 'LISTING OF DATA SET -A.B\nKEY OF RECORD - F0F0F1\n000000  F0F0F142 7B733345 57457540                                                   *001.........*\nIDC0005I NUMBER OF RECORDS PROCESSED WAS 1\n';
  await pick(w('v.txt', list), w('v.csv', Buffer.from('ID,RATE,CITY\n001,123.45,東京\n').toString('latin1')), '01 R.\n05 ID PIC X(3).\n05 RATE COMP-1.\n05 CITY PIC G(2) USAGE DISPLAY-1.\n05 FILLER PIC X.'); await go();
  assert(/don’t know the language/.test(await t('.rep')), await t('#err')); await p.selectOption('#s-enc0', '939'); await go('#again');
  const seen = await t('.rep'); assert(/IBM’s own floating point/.test(seen) && /IDCAMS listing/.test(seen), seen + await t('#err')); assert(/^Everything it checked matches/.test(await t('#head')) && /Fields compared: ID, RATE, CITY/.test(seen), seen);
  await fits('settings'); await axe('settings'); await snap('settings');
  // T-100. Debits and credits swapped: two layouts with the groups the other way round, and the same bytes
  const groups = (x, y) => '01 R.\n05 ACCT-NO PIC 9(4).\n' + [x, y].map((g) => '05 ' + g + '.\n10 AMT PIC 9(3)V99.').join('\n'), day = '00010500000700' + '00020010009900';
  await pick(w('g1.txt', day), w('g2.txt', day), groups('DEBIT', 'CREDIT')); await p.check('#k3'); await p.fill('#laynew', groups('CREDIT', 'DEBIT')); await go();
  assert(/^2 /.test(await t('#head')) && /don’t match/.test(await t('#head')), await t('#err') + await t('#head')); assert(/AMT of DEBIT/.test(await t('.rep')) && /AMT of CREDIT/.test(await t('.rep')), await t('.rep')); await snap('swapped'); await fits('swapped');
  // two names only their order tells apart are listed, and a person can pair them
  await p.fill('#layold', '01 R.\n05 ACCT-NO PIC 9(4).\n05 FILLER.\n10 AMT PIC 9(3)V99.\n05 AMT PIC 9(3)V99.'); await p.fill('#laynew', '01 R.\n05 ACCT-NO PIC 9(4).\n05 AMT PIC 9(3)V99.\n05 FILLER.\n10 AMT PIC 9(3)V99.'); await go();
  assert(/2 fields weren’t|4 fields weren’t/.test(await t('#head')) && /Pair them on the web page, under “Which fields go together”/.test(await t('.rep')), await t('#head') + await t('.rep')); const names = await p.$$eval('[data-map]', (x) => x.map((e) => e.id)); await p.click('#set summary');
  const line = async (i, k) => { await p.focus('#' + names[i]); const o = await p.$$eval('#' + names[i] + ' option', (x) => x.map((e) => e.value)); await p.selectOption('#' + names[i], o.filter((v) => /^AMT/.test(v))[k]); }; await line(1, 0); await line(2, 1); await go('#again'); assert(/^Every account matches\.$/.test(await t('#head')), await t('#err') + await t('#head') + await t('.rep'));
  // a file whose letters could be read two ways asks, right above the button, and the answer can be changed
  const nm = '01 R.\n05 ID PIC 9(3).\n05 NM PIC X(6).'; await pick(w('l1.txt', '001Jos\u00c3\u00a9 002Ren\u00e9  '), w('l1.csv', Buffer.from('ID,NM\n1,JosÃ©\n2,René\n').toString('latin1')), nm); await go();
  assert(/Old file: Some of the accented letters .* Above, pick UTF-8, or ASCII/.test(await t('#err')) && await p.isVisible('#e-0'), await t('#err') + await t('#head')); await fits('letters'); await axe('letters'); await snap('letters');
  await p.selectOption('#e-0', '930'); await go(); assert(await t('#err') && await p.isVisible('#e-0'), 'a wrong pick can be changed'); await p.selectOption('#e-0', 'ascii'); assert.equal(await t('#err'), ''); await go(); assert.equal(await t('#head'), 'Every record matches.', await t('#err') + await t('.rep'));
  // the same question, met while saying what a shared space means
  const RD = '01 R.\n05 ID PIC 9(3).\n05 NM PIC X(6).\n05 T PIC X.\n05 A PIC X(4).\n05 B REDEFINES A PIC S9(7) COMP-3.', two = (x) => '001Jos\u00c3\u00a9 TABCD002Ren\u00e9  N' + hx('0000123C') + x; await pick(w('m1.dat', two('')), w('m2.dat', two('').replace('ABCD', 'ABCE')), RD); await p.check('#k2'); await go();
  assert(/A has more than one meaning/.test(await t('#err')), await t('#err')); await p.selectOption('#r-0', 'by T'); assert(/Above, pick UTF-8, or ASCII/.test(await t('#err')) && await p.isVisible('#e-0'), await t('#err')); await p.selectOption('#e-0', 'ascii'); await p.selectOption('#r-0', 'by T');
  if (await t('#err')) { assert(await p.isVisible('#e-1'), await t('#err')); await p.selectOption('#e-1', 'ascii'); await p.selectOption('#r-0', 'by T'); } assert.equal(await t('#err'), ''); await go(); assert(/1 of 2|1 record is different/.test(await t('#head')), await t('#err') + await t('#head'));
  // two copies of one file never have to answer it
  await pick(w('t1.dat', '001Jos\u00c3\u00a9 002Ren\u00e9  '), w('t2.dat', '001Jos\u00c3\u00a9 002Ren\u00e9  '), nm); await p.check('#k2'); await go(); assert.equal(await t('#head'), 'Every record matches.', await t('#err')); await p.check('#k1');
  // two floating point numbers that look the same show the digit that differs
  await pick(w('d1.dat', '001' + hx('3FD3333333333334')), w('d2.dat', '001' + hx('3FD3333333333333')), '01 R.\n05 ID PIC 9(3).\n05 BAL COMP-2.'); await p.check('#k2'); await go(); assert(/doesn’t match/.test(await t('#head')) && /0\.30000000000000004/.test(await t('.rep')), await t('#err') + await t('.rep')); await p.check('#k1');
  // COMP-5 is stored low byte first on a PC. It works out which, says so, and a wrong guess can be put right
  await pick(w('e1.dat', '001' + hx('0003')), w('e1.csv', 'ID,N\n1,768\n'), '01 R.\n05 ID PIC 9(3).\n05 N PIC S9(4) COMP-5.'); await go(); assert(/doesn’t match/.test(await t('#head')), await t('#err') + await t('#head')); await p.selectOption('#s-ends0', 'low'); await go('#again'); assert.equal(await t('#head'), 'Every record matches.', await t('#err')); assert(/COMP-5 numbers in the old file were read low byte first/.test(await t('.rep')));
  // what the report says about floating point
  await pick(w('f1.dat', hx('F0F0F1 4775BCCB')), w('f1.csv', 'ID,BAL\n001,1.234567E8\n'), '01 R.\n05 ID PIC X(3).\n05 BAL COMP-1.'); await go(); assert(/^1 of 1 records? doesn’t match\./.test(await t('#head')), await t('#err') + await t('#head')); assert(/never more than half a cent apart/.test(await t('.rep')) && !/6 digits/.test(await t('.rep')), await t('.rep'));
  assert.deepEqual(errs, []); await p.close();
}

async function look(width) {
  const p = await b.newPage({ viewport: { width, height: width > 1000 ? 900 : 844 } });
  p.on('pageerror', (e) => bad.push(`${width}: ${e.message}`));
  await p.goto(url); await p.waitForSelector('.rep'); await p.evaluate(() => document.fonts.ready);
  for (const night of ['slipped', 'unpaid', 'clean', 'mine']) {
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
await Promise.all([harder().catch((e) => bad.push('harder files: ' + e.message)), tricks().catch((e) => bad.push('own files: ' + e.message)), mine().catch((e) => bad.push('change it yourself: ' + e.message)), ...[320, 375, 390, 1440].map(look)]);
await b.close();
bad.forEach((s) => console.log('FAIL ' + s));
console.log(bad.length ? `${bad.length} wrong` : 'PASS test_proof: own files, both Save buttons, change it yourself, four nights at 320, 375, 390 and 1440' + (axeFile ? ', axe clean' : ''));
process.exit(bad.length ? 1 : 0);
