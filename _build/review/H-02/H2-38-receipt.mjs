// POLISH (accessibility). receipt.html: each chore's edit fields are all named "Chore", "Minutes", "How often" (no chore in the name),
// while the same row's remove button says "Remove <chore>".
import { load, fail, pass } from './harness.mjs';
import { accName } from './accname.mjs';
const h = await load('receipt.html');
const names = h.$$('.ed [data-f]').map(f => accName(h, f));
const dup = names.filter((n, i) => names.indexOf(n) !== i);
dup.length ? fail('duplicate field names in receipt rows: ' + [...new Set(dup)].join(', ')) : pass();
