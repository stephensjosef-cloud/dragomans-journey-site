// POLISH. work.html build log: "Nov 26 · Off for Thanksgiving!" sits right above "Nov 26 · Free tools · Fifty-four
// bugs ... were fixed in one round." The note is meant for a stretch with no work, but it is dated a day that
// has a shipped line, so the two read as a contradiction.
// Exits 1 while any holiday note shares its date with a shipped line.
import { load, fail, pass } from './harness.mjs';
const h = await load('work.html');
const shipped = new Set(h.$$('#shipped li[data-p] time, li[data-p] time').map((t) => t.getAttribute('datetime')));
const clash = h.$$('li[data-h]').map((li) => [li.dataset.h, li.querySelector('time').getAttribute('datetime')]).filter(([, d]) => shipped.has(d));
if (clash.length) fail('holiday note on a day with a shipped line: ' + clash.map(([k, d]) => `${k} ${d}`).join(', '));
pass('no holiday note shares a day with a shipped line');
