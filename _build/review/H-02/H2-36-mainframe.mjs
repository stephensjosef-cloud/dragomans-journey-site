// POLISH (accessibility). mainframe.html: footnote reference links are named only "1".."5" (two are both "2").
import { load, fail, pass } from './harness.mjs';
import { accName } from './accname.mjs';
const h = await load('mainframe.html');
const bare = h.$$('a[href^="#note-"]').map(a => accName(h, a)).filter(n => /^\d+$/.test(n));
bare.length ? fail('footnote links named only by digits: ' + bare.join(',')) : pass();
