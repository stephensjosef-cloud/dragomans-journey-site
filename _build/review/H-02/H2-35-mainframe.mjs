// POLISH (accessibility). mainframe.html: the Exhibits tablist (role=tab buttons) ignores arrow keys; all three tabs stay in the Tab order.
import { load, fail, pass } from './harness.mjs';
const h = await load('mainframe.html');
const tabs = h.$$('[role=tablist] [role=tab]');
tabs[0].focus();
tabs[0].dispatchEvent(new h.win.KeyboardEvent('keydown', { key: 'ArrowRight', bubbles: true, cancelable: true }));
await h.wait(10);
const moved = h.doc.activeElement === tabs[1] || tabs[1].getAttribute('aria-selected') === 'true';
const roving = tabs.slice(1).every(t => t.getAttribute('tabindex') === '-1');
(!moved || !roving) ? fail('Exhibits tabs: ArrowRight moved=' + moved + ', tab tabindex=' + tabs.map(t => t.getAttribute('tabindex'))) : pass();
