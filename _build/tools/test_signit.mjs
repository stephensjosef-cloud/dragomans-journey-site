// Plays would-you-sign-it.html (T-88) to every ending at 320, 375, 390 and 1440 and checks what a person would hit:
// script errors, sideways scroll, clipped words, the ending each choice leads to, and the menu. Exits 1 on a miss.
// From _build/, after a build:  NODE_PATH=$(npm root -g) node tools/test_signit.mjs [folder for pictures] [axe.min.js]
import {createRequire} from 'module';
import {fileURLToPath} from 'url';
import fs from 'fs';
import http from 'http';
import path from 'path';
const {chromium} = createRequire(import.meta.url)('playwright');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../out-themed');
const [shots, axeFile] = process.argv.slice(2);
if (shots) fs.mkdirSync(shots, {recursive: true});
const TYPES = {'.html': 'text/html', '.jpg': 'image/jpeg', '.png': 'image/png', '.svg': 'image/svg+xml'};
const server = http.createServer((q, r) => fs.readFile(path.join(root, path.normalize(q.url.split('?')[0])), (e, b) => {
  r.writeHead(e ? 404 : 200, {'content-type': TYPES[path.extname(q.url)] || 'text/plain'}); r.end(b); })).listen(0);
const url = `http://localhost:${server.address().port}/would-you-sign-it.html`;
const bad = [];
const browser = await chromium.launch();
const NAMES = {
  signed: ['You signed it, and nobody got paid.', '$0.00'],
  held: ['You stopped it, and everybody got paid.', '$179,610.31'],
  fixed: ['The numbers came out clean, and nobody got paid.', '$0.00'],
  overruled: ['The project lead got somebody else to sign.', '$0.00']};

async function play(w, h, name, steps) {
  const at = `${w} ${name}`, p = await browser.newPage({viewport: {width: w, height: h}, reducedMotion: 'reduce'});
  p.on('pageerror', e => bad.push(`${at}: ${e.message}`));
  await p.goto(url);
  await p.evaluate(() => document.fonts.ready);
  const look = async (what) => {   // .next is left out: the hand-drawn ring around its button hangs outside it on purpose
    const seen = await p.evaluate(() => {
      const wide = document.documentElement.clientWidth, all = [...document.querySelectorAll('main *,.bar *,.foot *')].filter(e => !e.closest('svg'));
      return [...all.filter(e => e.getBoundingClientRect().right > wide + 1).map(e => 'past the edge: ' + e.textContent.slice(0, 40)),
        ...all.filter(e => e.matches('span:not(.next),dd,button,a,b') && getComputedStyle(e).display !== 'inline' && e.scrollWidth > e.clientWidth + 1).map(e => 'cut off: ' + e.textContent.slice(0, 40)),
        ...(document.documentElement.scrollWidth > wide ? ['scrolls sideways'] : [])];
    });
    seen.forEach(s => bad.push(`${at}, ${what}: ${s}`));
    if (axeFile) {
      await p.evaluate(fs.readFileSync(axeFile, 'utf8'));
      const v = await p.evaluate(() => axe.run(document, {runOnly: ['wcag2a', 'wcag2aa']}).then(r => r.violations.map(x => x.id + ' ' + x.nodes[0].target)));
      v.forEach(s => bad.push(`${at}, ${what}: axe ${s}`));
    }
    if (shots) {
      await p.evaluate(() => { document.getElementById('bar').style.position = 'static'; });   // one bar in a tall picture
      await p.screenshot({path: `${shots}/${w}-${name}-${what}.png`, fullPage: true});
    }
  };
  if (name === 'signed') await look('1-start');
  for (const s of steps) s === 'sign' ? (await p.focus('#pad'), await p.keyboard.press('Enter')) : await p.click(s);
  if (name === 'held') {   // an answer opens under what was tapped, whole and in view, wherever it was on the screen
    for (const id of ['#t0-1', '#t4-2', '#b0', '#b3', '#b1']) {
      await p.evaluate(([id, y]) => scrollBy(0, document.querySelector(id).getBoundingClientRect().top - y), [id, h - 60]);
      await p.click(id);
      const box = await p.evaluate(id => [document.querySelector(id), document.getElementById(document.querySelector(id).getAttribute('aria-describedby'))].map(e => e.getBoundingClientRect()), id);
      if (box[0].top < 56 || box[1].bottom > h) bad.push(`${at}: the answer to ${id} is out of view`);
    }
  }
  await look('2-night');
  await p.click({signed: '#live', held: '[data-why=type]', fixed: '[data-why=number]', overruled: '[data-why=ai]'}[name]);
  await p.waitForTimeout(shots ? 600 : 50);
  const [head, paid] = NAMES[name];
  if (await p.textContent('#head') !== head) bad.push(`${at}: the wrong ending`);
  if (!(await p.textContent('.end .sheet')).includes('Paid' + paid)) bad.push(`${at}: the wrong amount paid`);
  await look('3-ending');
  if (name === 'signed') {
    await p.click('.dj-menubtn');
    if (!await p.isVisible('.dj-nav')) bad.push(`${at}: the menu didn't open`);
    await p.keyboard.press('Escape');
    await p.click('#again');
    if (!/^2:00\sAM$/.test(await p.textContent('#time')) || await p.textContent('h1') !== 'Would you sign it?') bad.push(`${at}: the night didn't start over`);
  }
  await p.close();
}
const FILE = ['#c-report', '#t0-2', '#c-file', '#b1', '#no'], REPORT = ['#c-log', '#c-report', '#t0-0', '#no'];
for (const [w, h] of [[320, 568], [375, 667], [390, 664], [1440, 900]]) {
  await Promise.all([play(w, h, 'signed', ['sign']), play(w, h, 'held', FILE), play(w, h, 'fixed', REPORT), play(w, h, 'overruled', ['#c-more', '#c-hand', '#no'])]);
}
await browser.close();
server.close();
bad.forEach(b => console.log('FAIL ' + b));
console.log(bad.length ? `${bad.length} missed` : 'PASS: every ending at 320, 375, 390 and 1440');
process.exit(bad.length ? 1 : 0);
