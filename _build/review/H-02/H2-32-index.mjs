// POLISH (accessibility). Every page: the only <nav> sits inside #dj-menu, which CSS (.dj-js .dj-menu{display:none}) hides until the menu opens,
// and the always-visible desktop links (.dj-inline) are a plain <div>. So there is no navigation landmark while the menu is closed.
import { load, fail, pass } from './harness.mjs';
const bad = [];
for (const p of ['index.html', 'work.html', 'local.html', 'mainframe.html', 'call.html', 'start.html']) {
  const h = await load(p);
  const m = h.$('#dj-menu');
  const outside = h.$$('nav,[role=navigation]').filter(n => !m.contains(n));
  if (h.doc.documentElement.classList.contains('dj-js') && !m.classList.contains('open') && outside.length === 0) bad.push(p);
}
bad.length ? fail('no navigation landmark outside the closed (display:none) menu on ' + bad.join(', ') + '; .dj-inline is a <div>') : pass();
