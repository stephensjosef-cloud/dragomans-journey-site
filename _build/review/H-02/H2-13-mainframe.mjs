// PROMISE (wording). mainframe.html, Exhibits, tab C "The silent damage": the finding card shows "Errors raised 0"
// for the second translation. It comes from reading the code (the translation has no check that would raise
// one), but it is laid out like a measured count, and the line right under it says: "Running all three versions
// on the same data file and comparing the output hasn't been done yet." A careful buyer reads 0 as a run result.
// Exits 1 while tab C shows "Errors raised 0" and the page says nothing was run.
import { load, wait, fail, pass } from './harness.mjs';
const h = await load('mainframe.html');
const tabs = h.$$('[role=tablist] [role=tab]');
const c = tabs.find((t) => /silent damage/i.test(t.textContent)) || tabs[2];
h.click(c); await wait(20);
const vis = h.doc.body.cloneNode(true);
vis.querySelectorAll('script,style,[hidden]').forEach((e) => e.remove());
const panel = vis.textContent.replace(/\s+/g, ' ');
const shown = /Errors raised\s*0/.test(panel);
const notRun = /comparing the output hasn't been done yet/.test(panel);
if (shown && notRun) fail('Exhibit C shows "Errors raised 0"; the page says the output comparison hasn\'t been run');
pass('Exhibit C shows no run result the page says was never run');
