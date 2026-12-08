// POLISH. sample-blueprint.html (made-up bakery): Day 1 says "Last month two orders slipped through", and the
// first monthly report says "Missed orders 1 (2 the month before)", yet the same report claims "Brought in:
// orders that used to slip through 4". Four recovered out of two that slipped reads as a made-up number.
// Exits 1 while the report recovers more slipped orders than the page says slipped.
import { load, fail, pass } from './harness.mjs';
const h = await load('sample-blueprint.html');
const t = h.doc.body.textContent.replace(/\s+/g, ' ');
const before = /Missed orders\s*\(2 the month before\)/.test(t) && /two orders slipped through/.test(t);
const m = /orders that used to slip through\s*(\d+)/.exec(t);
if (before && m && Number(m[1]) > 2) fail(`sample Blueprint: 2 orders slipped the month before, but "orders that used to slip through ${m[1]}"`);
pass('the sample report\'s order numbers agree');
