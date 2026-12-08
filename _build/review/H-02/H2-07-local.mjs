// WRONG on Jan 5. local.html says "This year a Sonoma County children's nonprofit became my first client." The
// work happened in 2026. Read on the open-for-business day, Jan 5, 2027, "this year" means 2027.
// Exits 1 while the sentence still says "This year" and the open-for-business day is in a later year than 2026.
import { load, fail, pass } from './harness.mjs';
const OPEN_DAY = new Date('2027-01-05T09:00:00-08:00');
const h = await load('local.html');
const t = h.doc.body.textContent.replace(/\s+/g, ' ');
if (/This year a Sonoma County children's nonprofit became my first client/.test(t) && OPEN_DAY.getFullYear() > 2026)
  fail('local.html: "This year ... my first client" reads as 2027 on Jan 5; the work was 2026');
pass('the first-client line names its year or still reads true on Jan 5');
