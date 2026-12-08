// H-02 helper: a short accessible-name reading (aria-labelledby, aria-label, label, text, alt, title), enough for the repros.
export function accName(h, el) {
  const d = h.doc;
  if (el.getAttribute('aria-labelledby')) return el.getAttribute('aria-labelledby').split(/\s+/).map(i => (d.getElementById(i) || {}).textContent || '').join(' ').trim();
  if (el.getAttribute('aria-label')) return el.getAttribute('aria-label').trim();
  if (el.id) { const l = d.querySelector(`label[for="${el.id}"]`); if (l) return l.textContent.trim(); }
  const pl = el.closest('label'); if (pl) return pl.textContent.trim();
  let t = '';
  const walk = n => { for (const c of n.childNodes) { if (c.nodeType === 3) t += c.textContent; else if (c.nodeType === 1) { if (c.getAttribute('aria-hidden') === 'true') continue; if (c.tagName === 'IMG') t += c.getAttribute('alt') || ''; else if (c.tagName.toLowerCase() === 'svg') { const ti = c.querySelector('title'); if (ti) t += ti.textContent; if (c.getAttribute('aria-label')) t += c.getAttribute('aria-label'); } else walk(c); } } };
  walk(el);
  if (!t.trim() && el.title) t = el.title;
  if (!t.trim() && el.tagName === 'INPUT' && ['submit', 'button', 'reset'].includes(el.type)) t = el.value;
  if (!t.trim() && el.placeholder) t = '[placeholder only] ' + el.placeholder;
  return t.replace(/\s+/g, ' ').trim();
}
const desc = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).join('.') : '');
