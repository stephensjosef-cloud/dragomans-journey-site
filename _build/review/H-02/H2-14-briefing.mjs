// PROMISE (a ruling). briefing.html says "It comes straight to me. No mailing list." under its form. Josef's
// rulings: no privacy-reassurance lines.
// Exits 1 while the line is on the page.
import { load, fail, pass } from './harness.mjs';
const h = await load('briefing.html');
const t = h.doc.body.textContent.replace(/\s+/g, ' ');
if (/No mailing list\./.test(t)) fail('briefing.html: "It comes straight to me. No mailing list." is a privacy-reassurance line');
pass('no privacy-reassurance line on the briefing page');
