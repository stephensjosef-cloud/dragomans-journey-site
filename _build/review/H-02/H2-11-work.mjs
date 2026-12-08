// CONSISTENCY. work.html's meta description (and llms.txt, built from it) says "two birding apps"; its share card
// text says "two apps, a birding game", and the page itself shows Bird League (an app), Deepcuts (an app) and
// Birdsighted (a birding game). Search results and the share card describe the page two different ways.
// Exits 1 while the meta description and the share card disagree about what the apps are.
import { load, fail, pass } from './harness.mjs';
import fs from 'fs';
import path from 'path';
import { ROOT } from './harness.mjs';
const h = await load('work.html');
const meta = h.$('meta[name="description"]').getAttribute('content');
const og = h.$('meta[property="og:description"]').getAttribute('content');
const llms = fs.readFileSync(path.join(ROOT, 'llms.txt'), 'utf8');
if (/two birding apps/.test(meta) && /birding game/.test(og))
  fail(`meta: "...two birding apps..."${/two birding apps/.test(llms) ? ' (llms.txt too)' : ''}; share card: "...two apps, a birding game..."`);
pass('the page describes its apps the same way everywhere');
