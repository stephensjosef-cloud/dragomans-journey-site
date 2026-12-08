// WRONG (minor). local.html's status line under the clock says "I'm in a work block, so you'll likely hear back
// today." on Christmas Day and New Year's Day, the same as any weekday. holidays.json already knows both days.
// The repro loads the page at each hour of both days (Los Angeles) and stops at the first hour that says it.
// Exits 1 while the work-block line shows on either holiday.
import { load, fail, pass } from './harness.mjs';
const hit = [];
for (const day of ['2026-12-25', '2027-01-01']) {
  for (let hr = 0; hr < 24; hr++) {
    const iso = `${day}T${String(hr).padStart(2, '0')}:30:00-08:00`;
    const h = await load('local.html', { now: iso });
    const s = h.text('#sr-status') || '';
    h.close();
    if (/work block/.test(s)) { hit.push(day); break; }
  }
}
if (hit.length) fail('local.html says "I\'m in a work block ... hear back today" on ' + hit.join(' and '));
pass('the status line knows the holidays');
process.exit(0);
