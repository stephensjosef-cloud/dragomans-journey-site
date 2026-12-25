// Draws assets/og/move-the-bank.png, the 1200 x 630 share card of move-the-bank.html (T-97), from the page's own headline
// and drawing. From _build/, after a build:  NODE_PATH=$(npm root -g) node tools/bank_card.mjs
import {createRequire} from 'module';
import {fileURLToPath} from 'url';
import path from 'path';
const {chromium} = createRequire(import.meta.url)('playwright');
const here = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const browser = await chromium.launch();
const p = await browser.newPage({viewport: {width: 1200, height: 630}});
await p.goto('file://' + here + '/out-themed/move-the-bank.html', {waitUntil: 'networkidle'});
await p.addStyleTag({content: `body>*:not(main),main>*:not(.top),.lead>*:not(h1){display:none!important}
  .top{max-width:none!important;height:630px;min-height:0!important;padding:0 64px!important;gap:40px!important;grid-template-columns:560px 1fr!important}
  .top h1{font-size:88px!important;line-height:1!important}.room text{font-size:22px}`});
await p.evaluate(() => document.fonts.ready);
await p.waitForTimeout(500);
await p.screenshot({path: here + '/assets/og/move-the-bank.png'});
await browser.close();
