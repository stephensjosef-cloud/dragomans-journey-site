// POLISH (accessibility). work/local/mainframe: the header link for the current page is marked only by class "here" (an underline), with no aria-current.
import { load, fail, pass } from './harness.mjs';
const bad = [];
for (const p of ['work.html', 'local.html', 'mainframe.html']) {
  const h = await load(p);
  for (const a of h.$$('.dj-inline a.here')) if (a.getAttribute('aria-current') !== 'page') bad.push(p + ' ' + a.getAttribute('href'));
}
bad.length ? fail('.dj-inline a.here without aria-current="page": ' + bad.join(', ')) : pass();
