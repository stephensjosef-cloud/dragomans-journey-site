// CONSISTENCY. work.html's weekly bars are drawn when the page is built, and the last bar is labeled "This week".
// The nightly job only rebuilds when it adds a line, so on any day after that week ends, "This week" points at
// an old week (today it marks the week of Nov 30; on Jan 5 it would be five weeks old unless a line lands).
// Exits 1 while the "This week" bar's week ended before today (Los Angeles). Set H02_TODAY=YYYY-MM-DD to judge
// another day, such as 2027-01-05.
import { load, fail, pass } from './harness.mjs';
const h = await load('work.html');
const svg = h.$('svg.wk-bars');
const labels = svg ? [...svg.querySelectorAll('text.d')].map((t) => t.textContent.trim()) : [];
const last = labels[labels.length - 1];
const now = svg && [...svg.querySelectorAll('text.now')].some((t) => /This week/.test(t.textContent));
const built = h.$('#stats').getAttribute('data-built');
const year = Number(built.slice(0, 4));
const lastMonday = new Date(`${last} ${year} 12:00 UTC`);
if (lastMonday > new Date(built + 'T12:00:00Z')) lastMonday.setUTCFullYear(year - 1);
const today = process.env.H02_TODAY || new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Los_Angeles' }).format(new Date());
const days = Math.floor((new Date(today + 'T12:00:00Z') - lastMonday) / 864e5);
if (now && days >= 7) fail(`"This week" marks the week of ${last} (built ${built}); on ${today} that week ended ${days - 6} day(s) ago`);
pass(`"This week" is the current week on ${today}`);
