// CONSISTENCY (code only, never shown). local.html still carries the data for an old "receipts" tab panel that no
// button opens any more. It says "Checked against the original, value by value: Yes" for the COBOL check, while
// mainframe.html says comparing the output "hasn't been done yet". It also lists the teaching app's platforms
// as "iPhone · iPad · Android", while the visible page says "iPhone, iPad, Android and web". Anyone reading the
// page source (an AI crawler included) gets the old claim.
// Exits 1 while the unused data still holds the "value by value" claim and Mainframe says it wasn't done.
import { load, fail, pass } from './harness.mjs';
import fs from 'fs';
import path from 'path';
import { ROOT } from './harness.mjs';
const src = fs.readFileSync(path.join(ROOT, 'local.html'), 'utf8');
const local = await load('local.html');
const opener = local.$$('[data-tab]').length;
const mf = (await load('mainframe.html')).doc.body.textContent.replace(/\s+/g, ' ');
if (/Checked against the original, value by value", "v": "Yes"/.test(src) && /comparing the output hasn't been done yet/.test(mf))
  fail(`local.html source: "Checked against the original, value by value: Yes" (${opener} buttons open it); mainframe.html: "comparing the output hasn't been done yet"`);
pass('no leftover claim in the page source');
