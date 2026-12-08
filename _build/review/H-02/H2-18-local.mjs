// POLISH. Josef's photo on local.html (josef-outdoors.jpg) and mainframe.html (josef-bw.jpg) has no width and
// height attributes. An aspect-ratio style holds the box, so the shift is small, but the browser can't reserve
// the space before the CSS is read, and the site's other images all carry both.
// Exits 1 while either photo lacks width and height.
import { load, fail, pass } from './harness.mjs';
const bad = [];
for (const [p, f] of [['local.html', 'josef-outdoors.jpg'], ['mainframe.html', 'josef-bw.jpg']]) {
  const h = await load(p);
  const img = h.$(`img[src$="${f}"]`);
  if (img && !(img.getAttribute('width') && img.getAttribute('height'))) bad.push(`${p} ${f}`);
}
if (bad.length) fail('photo with no width/height: ' + bad.join(', '));
pass('every photo has width and height');
process.exit(0);
