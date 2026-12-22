// Draws the two pictures of would-you-sign-it.html (T-88) from the page's own night street:
//   assets/og/would-you-sign-it.png  the 1200 x 630 share card (the other pages' cards come from og.py)
//   assets/would-you-sign-it.jpg     the picture on Mainframe's card, 1000 x 560
// From _build/, after a build:  NODE_PATH=$(npm root -g) node tools/signit_card.mjs
import {createRequire} from 'module';
import {fileURLToPath} from 'url';
import path from 'path';
const {chromium} = createRequire(import.meta.url)('playwright');
const here = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const browser = await chromium.launch();
const shot = async (file, w, h, view, words) => {
  const p = await browser.newPage({viewport: {width: w, height: h}});
  await p.goto('file://' + here + '/signit/page.html', {waitUntil: 'networkidle'});
  await p.evaluate(([w, h, view, words]) => {
    const svg = document.querySelector('#scene svg');
    if (words) svg.querySelectorAll('circle[r="1.3"]').forEach(c => +c.getAttribute('cx') < 130 && c.remove());   // no stars behind the words
    const sky = svg.querySelector('rect');
    sky.setAttribute('y', -90);
    sky.setAttribute('height', 360);
    svg.setAttribute('viewBox', view);
    svg.setAttribute('preserveAspectRatio', 'xMidYMid slice');
    document.body.innerHTML = words;
    document.body.prepend(svg);
    document.body.style.cssText = `margin:0;width:${w}px;height:${h}px;overflow:hidden;position:relative`;
    svg.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;display:block;--a:0;--b:0;--g:0';
  }, [w, h, view, words]);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(400);
  await p.screenshot({path: here + '/assets/' + file, ...(file.endsWith('.jpg') && {type: 'jpeg', quality: 90})});
  await p.close();
};
await shot('would-you-sign-it.jpg', 1000, 560, '-32 8 464 260', '');
await shot('og/would-you-sign-it.png', 1200, 630, '-230 -90 686 360', `
  <div style="position:absolute;left:64px;top:44px;width:640px;font:400 32px/1.3 Barlow,sans-serif;color:#f7f9f3">
    <div style="font:700 96px/.95 'Barlow Semi Condensed',sans-serif;margin-bottom:16px">Would you<br>sign it?</div>It's 2:00 AM, and AI's new bank program<br>passed every test.
  </div>`);
await browser.close();
