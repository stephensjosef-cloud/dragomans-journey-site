// BREAKS (rare). call, briefing, start and the join box: if the Worker never answers (a stalled request on a bad
// connection), the button says "Sending…" forever. The page's timers run 1000 times faster here, so 300 ms is
// five minutes of page time: no timeout, no error, no email link.
// Exits 1 while any form is still stuck after five minutes.
import { load, wait, stub, age, fastTimers, FORMS, joinBox, fail, pass } from './intake.mjs';
const bad = [];
for (const f of FORMS) {
  const s = stub({ hang: true }); const h = await load(f.page, { fetch: s.fetch, beforeScripts: fastTimers });
  age(h); f.fill(h); h.submit(f.form); await wait(300);
  const b = h.$(f.btn);
  if (b.disabled && /Sending/.test(b.textContent) && h.$(f.err).hidden) bad.push(f.page);
}
{
  const s = stub({ hang: true }); const h = await load('work.html', { fetch: s.fetch, beforeScripts: fastTimers });
  age(h); const j = joinBox(h); h.type(j.querySelector('input[name=email]'), 'visitor@example.com'); h.submit(j); await wait(300);
  if (j.querySelector('button').disabled) bad.push('work.html join box');
}
if (bad.length) fail('stuck on "Sending…" after 5 min with no error or way out, on ' + bad.join(', '));
pass('a request with no answer times out with a way forward');
