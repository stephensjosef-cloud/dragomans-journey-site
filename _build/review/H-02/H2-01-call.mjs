// BREAKS. All four forms (call, briefing, start, the work page's join box): a person who autofills and taps Send
// within 2.5 s of the page loading sees the "sent" screen, but the intake Worker answered {ok:true} and sent
// nothing (its bot check: ms < 2500). The request is lost and nobody knows.
// Exits 1 while any form shows success with no email sent.
import { load, wait, stub, FORMS, joinBox, fail, pass } from './intake.mjs';
const bad = [];
for (const f of FORMS) {
  const s = stub(); const h = await load(f.page, { fetch: s.fetch });
  f.fill(h); h.submit(f.form); await wait(150);
  if (!h.$(f.done).hidden && s.sent.length === 0) bad.push(f.page);
}
{
  const s = stub(); const h = await load('work.html', { fetch: s.fetch });
  const j = joinBox(h); h.type(j.querySelector('input[name=email]'), 'visitor@example.com'); h.submit(j); await wait(150);
  if (/on the list/i.test(j.textContent) && s.sent.length === 0) bad.push('work.html join box');
}
if (bad.length) fail('quick submit: page says sent, Worker sent 0 emails, on ' + bad.join(', '));
pass('a quick submit either sends or says it did not');
