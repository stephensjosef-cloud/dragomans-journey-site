// Step 0e proof: every root page loads in jsdom with no uncaught error. Prints one line a page.
// H02_DEPS=/tmp/h02deps TZ=America/Los_Angeles node _build/review/H-02/proof.mjs
import fs from 'fs';
import { load, ROOT } from './harness.mjs';
const must = ['index.html', 'local.html', 'mainframe.html', 'work.html', 'call.html', 'briefing.html', 'start.html', 'sample-blueprint.html', 'checkup.html', '404.html'];
const all = fs.readdirSync(ROOT).filter((f) => f.endsWith('.html')).sort();
let bad = 0;
for (const p of [...must, ...all.filter((f) => !must.includes(f))]) {
  const h = await load(p);
  const h1 = h.$$('h1').length, words = (h.doc.body ? h.doc.body.textContent : '').split(/\s+/).filter(Boolean).length;
  const ok = h.errors.length === 0;
  if (!ok && must.includes(p)) bad++;
  console.log((ok ? 'ok   ' : 'ERR  ') + p + ' h1=' + h1 + ' words=' + words + ' fetches=' + h.fetches.length + ' navs=' + h.navs.length + (ok ? '' : ' :: ' + h.errors.map((e) => e.split('\n')[0]).join(' | ').slice(0, 300)));
  h.close();
}
process.exit(bad ? 1 : 0);
