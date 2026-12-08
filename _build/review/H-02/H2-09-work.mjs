// CONSISTENCY. work.html: the free tools' "Latest, Nov 26: ... free tools were fixed ..." line sits straight
// after the COBOL card ("A banking program, checked in public"), before the first free tool card, with no
// heading of its own. Read top to bottom it looks like the COBOL card's latest news.
// Exits 1 while the free tools' latest line follows a card from another project with no heading between.
import { load, fail, pass } from './harness.mjs';
const h = await load('work.html');
const line = h.$('p.latest[data-k="free"]');
if (!line) pass('no free tools latest line');
let prev = line.previousElementSibling;
const heading = prev && /^H[1-6]$/.test(prev.tagName);
if (prev && prev.tagName === 'ARTICLE' && prev.dataset.k !== 'free' && !heading)
  fail(`the free tools' "${line.textContent.replace(/\s+/g, ' ').trim().slice(0, 60)}…" sits under the ${prev.dataset.k} card ("${prev.querySelector('h2').textContent.trim()}") with no heading`);
pass('the free tools latest line sits under its own heading or card');
