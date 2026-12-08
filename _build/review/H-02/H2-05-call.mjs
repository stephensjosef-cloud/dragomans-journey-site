// POLISH. call, briefing and start take an email the Worker always refuses: "<visitor@example.com>" (pasted with
// its brackets). The page says it didn't go through and to try again; every try fails the same way, and nothing
// says the email address is the problem. (Its "send them by email" link still works as a way out.)
// Exits 1 while three tries in a row fail the same way with no word about the email.
import { load, wait, stub, age, FORMS, fail, pass } from './intake.mjs';
const bad = [];
for (const f of FORMS) {
  const s = stub(); const h = await load(f.page, { fetch: s.fetch });
  age(h); f.fill(h, '<visitor@example.com>');
  for (let i = 0; i < 3; i++) { h.submit(f.form); await wait(120); }
  const e = h.$(f.err).textContent;
  const named = /(that|your|this) email( address)? (isn|is not|look|was|has|needs|can)/i.test(e);
  if (s.sent.length === 0 && s.answers.length === 3 && s.answers.every((a) => a.json.error === 'email') && /try again/i.test(e) && !named) bad.push(f.page);
}
if (bad.length) fail('3 tries, 3 refusals for the email, page only says try again: ' + bad.join(', '));
pass('a refused email is named on the page');
