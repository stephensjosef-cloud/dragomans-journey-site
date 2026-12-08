// POLISH (accessibility). local.html: the five "What would you hand me?" toggle buttons (aria-pressed) have no group or group name;
// start.html's same chips sit in role=group aria-labelledby.
import { load, fail, pass } from './harness.mjs';
const h = await load('local.html');
const b = h.$('[data-pick]');
const g = b.closest('[role=group],[role=radiogroup],fieldset');
const named = g && (g.getAttribute('aria-label') || g.getAttribute('aria-labelledby') || g.querySelector('legend'));
!named ? fail('local.html [data-pick] buttons have no named group') : pass();
