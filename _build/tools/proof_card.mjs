// Draws assets/og/proof-machine.png, the 1200 x 630 share card of proof-machine.html (T-93), from the page's own
// headline and squares. From _build/, after a build:  NODE_PATH=$(npm root -g) node tools/proof_card.mjs
import {createRequire} from 'module';
import {fileURLToPath} from 'url';
import path from 'path';
const {chromium} = createRequire(import.meta.url)('playwright');
const here = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const browser = await chromium.launch();
const p = await browser.newPage({viewport: {width: 1200, height: 630}});
await p.goto('file://' + here + '/out-themed/proof-machine.html', {waitUntil: 'networkidle'});
await p.waitForSelector('.rep');
await p.addStyleTag({content: `body>*:not(main),main>*:not(#result),#look,#mapkey,.top>div>*:not(h1),#controls{display:none!important}
  .wrap{max-width:none!important;padding:0 64px!important}.top{display:block!important;padding:58px 0 44px!important}.top h1{font-size:92px!important}`});
await p.evaluate(() => document.fonts.ready);
await p.waitForTimeout(500);
await p.screenshot({path: here + '/assets/og/proof-machine.png'});
await browser.close();
