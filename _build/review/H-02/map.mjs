// Step 1 helper: for every root page, prints its title, description, h1, every link and button with its target,
// every form and where it posts, and every number its visible text states. Also writes the rendered text of each
// page (reading order, scripts and styles left out) to OUT/<page>.txt for the hunters.
// H02_DEPS=/tmp/h02deps node _build/review/H-02/map.mjs [OUT]
import fs from 'fs';
import path from 'path';
import { load, ROOT } from './harness.mjs';
const OUT = process.argv[2];
if (OUT) fs.mkdirSync(OUT, { recursive: true });
const pages = fs.readdirSync(ROOT).filter((f) => f.endsWith('.html')).sort();
const map = {};
function visibleText(doc, el) {
  const out = [];
  const walk = (n) => {
    if (n.nodeType === 3) { out.push(n.nodeValue); return; }
    if (n.nodeType !== 1) return;
    const t = n.tagName;
    if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'SVG'].includes(t)) return;
    if (n.hidden || n.getAttribute('aria-hidden') === 'true') return;
    const block = /^(P|DIV|LI|H[1-6]|SECTION|ARTICLE|HEADER|FOOTER|NAV|TR|BR|DT|DD|FIGCAPTION|BLOCKQUOTE|SUMMARY|DETAILS|BUTTON|LABEL|TD|TH|OPTION)$/.test(t);
    if (block) out.push('\n');
    if (/^H[1-6]$/.test(t)) out.push('#'.repeat(+t[1]) + ' ');
    for (const c of n.childNodes) walk(c);
    if (block) out.push('\n');
  };
  walk(el);
  return out.join('').replace(/[ \t]+/g, ' ').replace(/ *\n */g, '\n').replace(/\n{2,}/g, '\n').trim();
}
for (const p of pages) {
  const h = await load(p);
  const d = h.doc;
  const clean = (s) => (s || '').replace(/\s+/g, ' ').trim();
  const meta = (sel) => { const m = d.querySelector(sel); return m ? m.getAttribute('content') : null; };
  const text = visibleText(d, d.body);
  if (OUT) fs.writeFileSync(path.join(OUT, p.replace('.html', '.txt')), text + '\n');
  const nums = [...new Set((text.match(/\$\s?[\d,]+(?:\.\d+)?(?:\s?(?:a|per)\s\w+)?|\b\d[\d,]*(?:\.\d+)?\s?(?:%|minutes?|min|hours?|hr|days?|weeks?|months?|years?|things|apps?|tools?|calls?|clients?|lines?|seconds?|s\b)|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.? \d{1,2}(?:, \d{4})?|\b20\d\d\b/g) || []).map((s) => s.trim()))];
  map[p] = {
    title: clean(d.title),
    description: meta('meta[name="description"]'),
    og: { title: meta('meta[property="og:title"]'), image: meta('meta[property="og:image"]'), description: meta('meta[property="og:description"]') },
    h1: h.$$('h1').map((e) => clean(e.textContent)),
    links: h.$$('a[href]').map((a) => clean(a.textContent || a.getAttribute('aria-label')) + ' -> ' + a.getAttribute('href')),
    buttons: h.$$('button, input[type=submit], input[type=button]').map((b) => clean(b.textContent || b.value || b.getAttribute('aria-label')) + ' [' + (b.getAttribute('type') || 'submit') + (b.id ? ' #' + b.id : '') + ']'),
    forms: h.$$('form').map((f) => ({ id: f.id, action: f.getAttribute('action'), method: f.getAttribute('method'), fields: [...f.elements].filter((e) => e.name || e.id).map((e) => (e.tagName.toLowerCase() + ':' + (e.type || '') + ':' + (e.name || e.id) + (e.required ? '*' : '') + (e.maxLength > 0 ? ' max' + e.maxLength : ''))) })),
    numbers: nums,
    words: text.split(/\s+/).length
  };
  h.close();
}
console.log(JSON.stringify(map, null, 1));
