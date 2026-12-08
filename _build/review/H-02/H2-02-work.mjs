// BREAKS. work.html join box, email "visitor@example" (no .com): the browser's email check lets it through, the
// Worker answers 400 "email", and the page shows no message. The button comes back and a blank mailto opens.
// Exits 1 while a refused join shows nothing on the page.
import { load, wait, stub, age, joinBox, fail, pass } from './intake.mjs';
const s = stub(); const h = await load('work.html', { fetch: s.fetch });
age(h);
const j = joinBox(h);
h.type(j.querySelector('input[name=email]'), 'visitor@example'); h.submit(j); await wait(150);
const said = (j.querySelector('.jf-ok') ? j.querySelector('.jf-ok').textContent.trim() : '') +
  h.$$('[role=alert]').map((e) => (e.hidden ? '' : e.textContent.trim())).join('');
const a = s.answers[0];
if (s.sent.length === 0 && a && a.status === 400 && !said) fail(`join refused (Worker ${a.status} ${JSON.stringify(a.json)}), page shows no message, ${h.navs.length} page change(s) to a mailto`);
pass('a refused join is explained on the page');
