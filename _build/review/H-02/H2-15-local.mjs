// PROMISE (a rule check). local.html's "about me" paragraph names a second person by first name, next to a family
// member: "learned to work next to my granny and <first name>, two hardcore Alaskans". Josef's rule for words a
// visitor reads: no names but Josef's. The repro reads the name from the page and never prints it.
// Exits 1 while a capitalized first name sits in that sentence.
import { load, fail, pass } from './harness.mjs';
const h = await load('local.html');
const t = h.doc.body.textContent.replace(/\s+/g, ' ');
const m = /work next to my granny and ([A-Z][a-z]+), two/.exec(t);
if (m) fail(`local.html Alaska paragraph names a person (${m[1].length}-letter first name) besides Josef`);
pass('no second person named in the Alaska paragraph');
