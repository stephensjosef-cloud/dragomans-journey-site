// Plays the built Move the Bank page (T-97): the whole visit at 320, 390 and 1280, everything open at 390, a visitor who presses
// anything, the ways a reviewer caught it claiming too much, that nothing is sent anywhere, and axe on every screen of the visit when it's given.
// From _build/, after a build:  NODE_PATH=$(npm root -g) node tools/test_bank.mjs [axe.min.js]
// Safari's engine is its own run: node bank/tests/safari.js (needs apt-get install -y webkit2gtk-driver xvfb).
import {createRequire} from 'module';
import {spawn} from 'child_process';
import {fileURLToPath} from 'url';
import assert from 'assert';
import fs from 'fs';
import path from 'path';
const {chromium} = createRequire(import.meta.url)('playwright');
const here = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), page = here + '/out-themed/move-the-bank.html', axeFile = process.argv[2];
const run = (file, ...args) => new Promise((ok, no) => spawn(process.execPath, [here + '/bank/tests/' + file, ...args], {stdio: 'inherit'}).on('exit', (c) => (c ? no(new Error(file + ' ' + args.join(' ') + ' failed')) : ok())));

async function quiet(width) { // one visit, watching what leaves the page and running axe on each screen
  const b = await chromium.launch(), p = await (await b.newContext({viewport: {width, height: 844}, reducedMotion: 'reduce'})).newPage(), sent = [], bad = [];
  p.on('request', (r) => { if (!/^(data|blob):/.test(r.url()) && !/^https:\/\/fonts\.(googleapis|gstatic)\.com\//.test(r.url()) && r.url() !== 'file://' + page && !r.url().endsWith('favicon.svg')) sent.push(r.url()); });
  const axe = async (at) => { if (!axeFile) return; await p.evaluate(fs.readFileSync(axeFile, 'utf8')); for (const v of await p.evaluate(() => axe.run(document, {runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']}).then((r) => r.violations.map((x) => x.id + ' ' + x.nodes[0].target)))) bad.push(`${width}, ${at}: ${v}`); };
  const step = (t) => p.waitForFunction((t) => { const s = document.getElementById('step'); return s.offsetParent && !s.disabled && s.textContent === t; }, t, {timeout: 90000});
  const press = async (id) => { await p.waitForTimeout(700); await p.click(id); };
  await p.goto('file://' + page); await p.waitForFunction(() => !document.getElementById('first').disabled); await axe('the first screen');
  await press('#first'); await step('Now try to fool me'); await axe('the first night'); await press('#step'); await p.waitForTimeout(700); await p.click('#swaps input >> nth=0'); /* a press in the first 0.6 seconds is swallowed, so a double press can't tick a box */ await axe('breaking it');
  await press('#try'); await step('Fix it and run all of March'); await axe('caught'); await press('#offs button'); await axe('the account'); await press('#step2'); await step('Turn the old one off'); await axe('the month');
  await press('#step'); await p.waitForTimeout(1700); await axe('the old one off'); await press('#seen'); await press('#m-go'); await p.waitForSelector('#end:not([hidden])'); await axe('the end');
  await press('#open'); await p.click('#r-det summary'); await p.click('#all summary'); await axe('everything');
  assert.deepEqual(sent, [], 'the page asked for something outside itself'); assert.deepEqual(bad, []); await b.close(); console.log('quiet visit ok at', width, axeFile ? 'with axe on nine screens' : 'without axe');
}

const nights = await Promise.allSettled([quiet(390), run('guided.js', page, '390'), run('guided.js', page, '320'), run('guided.js', page, '1280')]);
const rest = await Promise.allSettled([quiet(1280), run('page.js', '', '390'), run('wander.js', '7', '4', '40'), run('claims.js', page)]);
const broke = [...nights, ...rest].filter((r) => r.status === 'rejected').map((r) => r.reason.message);
if (broke.length) { console.error(broke.join('\n')); process.exit(1); }
console.log('test_bank: all of it passed');
