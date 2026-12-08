// BREAKS. A long answer (2,500 characters) in the free-text box of call, briefing or start: the page says sent,
// but the email holds only the first 2,000 characters (the Worker cuts every field at 2,000). No limit on the
// box, no counter, no warning.
// Exits 1 while any form says sent and the end of the answer is missing.
import { load, wait, stub, age, FORMS, fail, pass } from './intake.mjs';
const long = 'x'.repeat(2496) + 'END.';
const bad = [];
for (const f of FORMS) {
  const s = stub(); const h = await load(f.page, { fetch: s.fetch });
  age(h); f.fill(h); h.type(f.free, long); h.submit(f.form); await wait(150);
  if (!h.$(f.done).hidden && s.sent.length && !s.sent[0].body.includes('END.')) bad.push(f.page + ' ' + f.free);
}
if (bad.length) fail('"sent" shown but the answer was cut at 2,000 characters: ' + bad.join(', '));
pass('long answers arrive whole or the page says so');
