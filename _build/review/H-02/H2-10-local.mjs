// CONSISTENCY. local.html lists "A 40-reel series for a nonprofit" under REAL RESULTS, as if done; work.html says
// the same engine is "for a planned 40-reel series".
// Exits 1 while Local states it as a result and Work calls it planned.
import { load, fail, pass } from './harness.mjs';
const lt = (await load('local.html')).doc.body.textContent.replace(/\s+/g, ' ');
const wt = (await load('work.html')).doc.body.textContent.replace(/\s+/g, ' ');
if (/A 40-reel series for a nonprofit/.test(lt) && /planned 40-reel series/.test(wt))
  fail('Local: "A 40-reel series for a nonprofit" (REAL RESULTS); Work: "a planned 40-reel series"');
pass('the reel series reads the same on both pages');
process.exit(0);
