// POLISH (accessibility). Every page: the open menu is a full-screen overlay under 760px (position:fixed; inset:0) but is not a dialog
// (no role="dialog"/aria-modal) and the page behind it is not inert, so screen-reader swipe/browse leaves the menu.
import { load, fail, pass } from './harness.mjs';
const h = await load('index.html');
const m = h.$('#dj-menu');
h.click(h.$('.dj-menubtn')); await h.wait(5);
const main = h.$('#main');
const modal = m.getAttribute('role') === 'dialog' && m.getAttribute('aria-modal') === 'true';
const behindHidden = !!main.closest('[inert],[aria-hidden=true]');
(!modal && !behindHidden) ? fail('open #dj-menu: role=' + m.getAttribute('role') + ' aria-modal=' + m.getAttribute('aria-modal') + ', #main not inert/aria-hidden') : pass();
