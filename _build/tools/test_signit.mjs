// Plays would-you-sign-it.html (T-88) to every ending at 320, 375, 390 and 1440 and checks what a person would hit:
// script errors, sideways scroll, clipped words, the ending each choice leads to, the menu, and the count (T-89), whose
// Worker is stubbed here: no press reaches the real one. Exits 1 on a miss.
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
  r.writeHead(e ? 404 : 200, {'content-type': TYPES[path.extname(q.url.split('?')[0])] || 'text/plain'});
  r.end(b && q.url === '/would-you-sign-it.html' ? b.toString().replace("const COUNT_URL=''", "const COUNT_URL='https://dj-count.stephens-josef.workers.dev/'") : b);   // the count is tested on, even while it's off
})).listen(0);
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
  const sent = [], tally = {ok: true, total: 1204, signed: 731, fixed: 88, overruled: 214, held: 171};
  let answer = tally;
  await p.route(/workers\.dev/, r => { sent.push(r.request().method() + ' ' + r.request().postData()); return answer ? r.fulfill({json: answer, headers: {'access-control-allow-origin': '*'}}) : r.abort(); });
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
  // The count: nothing is sent before the press, one word on it, and only the first night goes in.
  const says = (what, words) => p.waitForFunction(w => document.getElementById('count').innerText.replace(/\s+/g, ' ').includes(w), words, {timeout: 2000}).catch(() => bad.push(`${at}: the count doesn't say ${what}`));
  if (sent.length) bad.push(`${at}: something was sent before the button was pressed`);
  if (name === 'signed') {   // leaving and coming back knowing the answer doesn't change how the first night ended
    await p.reload();
    for (const s of ['#c-file', '#b1', '#no', '[data-why=type]']) await p.click(s);
    await says('the first night after a reload', 'The first time you played, you signed it. Add that answer');
  }
  if (name === 'held') {     // the Worker says no: the word is sent again
    answer = {ok: false}; await p.click('#add'); await says('it failed', "didn't answer"); await look('4-count-failed');
    if (await p.textContent('#add') !== 'Add my answer') bad.push(`${at}: a refused night can't be added again`);
    answer = tally;
  }
  if (name === 'overruled') {   // no answer at all: it may have gone in, so trying again only looks
    answer = null; await p.click('#add'); await says('it failed', "didn't answer"); answer = tally; await p.click('#add'); await says('the count', 'Stopped it 171');
    if (sent.join() !== 'POST overruled,POST look' || (await p.innerText('#count')).includes('is in as')) bad.push(`${at}: a lost answer sent "${sent.join()}"`);
    return p.close();
  }
  if (name === 'fixed') answer = {...tally, total: 7};
  sent.length = 0;
  await p.dblclick('#add').catch(() => {});
  await says('the result', name === 'fixed' ? 'is in as "said no, and it went live anyway". That makes 7, and once I have 20' : 'Answers so far 1,204 Signed it 731 Said no, and it went live anyway 302 Stopped it 171');
  if (sent.join() !== 'POST ' + name) bad.push(`${at}: sent "${sent.join()}"`);
  if (await p.evaluate(() => document.activeElement.id) !== 'counted') bad.push(`${at}: focus was lost after the count`);
  await look('5-counted');
  if (name === 'signed') {
    await p.click('.dj-menubtn');
    if (!await p.isVisible('.dj-nav')) bad.push(`${at}: the menu didn't open`);
    await p.keyboard.press('Escape');
    await p.click('#again');
    if (!/^2:00\sAM$/.test(await p.textContent('#time')) || await p.textContent('h1') !== 'Would you sign it?') bad.push(`${at}: the night didn't start over`);
    await p.waitForTimeout(500);   // T-98: the page takes two presses of "no" inside half a second as one, and a fast machine got here sooner
    for (const s of ['#c-file', '#b1', '#no', '[data-why=type]']) await p.click(s);
    if (await p.$('#add') || sent.length !== 1) bad.push(`${at}: a second night could be added`);
    await p.reload();   // coming back another day: the count shows without adding to it
    for (const s of ['#c-file', '#b1', '#no', '[data-why=type]', '#add']) await p.click(s);
    await says('the result to somebody who came back', 'Stopped it 171 Your answer is in as "signed it".');
    if (sent.join() !== 'POST signed,POST look') bad.push(`${at}: coming back sent "${sent.join()}"`);
  }
  await p.close();
}
const FILE = ['#c-report', '#t0-2', '#c-file', '#b1', '#no'], REPORT = ['#c-log', '#c-report', '#t0-0', '#no'];
for (const [w, h] of [[320, 568], [375, 667], [390, 664], [1440, 900]]) {
  await Promise.all([play(w, h, 'signed', ['sign']), play(w, h, 'held', FILE), play(w, h, 'fixed', REPORT), play(w, h, 'overruled', ['#c-more', '#c-hand', '#no'])]);
}
// The page as it is built: with no address there is no count on the ending, and nothing is sent.
const off = await browser.newPage(), asked = [];
off.on('request', r => { if (r.url().includes('workers.dev')) asked.push(r.url()); });
await off.goto(url + '?as-built');
await off.focus('#pad');
await off.keyboard.press('Enter');
await off.click('#live');
const on = (await off.content()).includes("const COUNT_URL='https"), box = !!await off.$('#count');
if (box !== on || asked.length) bad.push(`as built, the count is ${on ? 'on' : 'off'} but its box is ${box ? 'there' : 'missing'} or it asked for something`);
console.log(`as built, the count is ${on ? 'on' : 'off'}`);
await browser.close();
server.close();
bad.forEach(b => console.log('FAIL ' + b));
console.log(bad.length ? `${bad.length} missed` : 'PASS: every ending at 320, 375, 390 and 1440');
process.exit(bad.length ? 1 : 0);
