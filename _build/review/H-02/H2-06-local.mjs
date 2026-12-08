// BREAKS. local.html "Try a free tool first →" links to work.html#free, but work.html has no element with
// id "free", so the reader lands at the top of the Work page instead of the free tools.
// Exits 1 while a link on any root page points at a work.html anchor that doesn't exist.
import { load, fail, pass } from './harness.mjs';
import fs from 'fs';
import path from 'path';
import { ROOT } from './harness.mjs';
const work = await load('work.html');
const ids = new Set(work.$$('[id]').map((e) => e.id));
const bad = [];
for (const p of fs.readdirSync(ROOT).filter((f) => f.endsWith('.html'))) {
  const html = fs.readFileSync(path.join(ROOT, p), 'utf8');
  for (const m of html.matchAll(/href="\/?work\.html#([^"]+)"/g)) if (!ids.has(m[1])) bad.push(`${p} -> work.html#${m[1]}`);
}
if (bad.length) fail('link to a missing anchor: ' + [...new Set(bad)].join(', '));
pass('every work.html anchor link lands on its target');
