// Writes dist/_headers, the security headers Cloudflare sends with the site (T-103, SEC-1, Dec 25, 2026).
//   node _build/tools/headers.mjs dist        publish.sh runs it last, after dist/_redirects
// GitHub Pages can't send headers, so this does nothing until the hosting move (T-15). It is made from the finished
// pages at publish time, so nobody keeps it up to date by hand: each page may run exactly the scripts it holds (by
// their SHA-256) and may talk only to the outside addresses its own source names. A page that names none can't
// send anything in the background, which is what the free tools promise.
// Cloudflare's limits: 100 rules, 2,000 characters a line. This stops the build past either.
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

const dist = process.argv[2];
const die = (why) => { console.error('headers.mjs: ' + why); process.exit(1); };
if (!dist || !fs.existsSync(path.join(dist, 'index.html'))) die('give it the folder publish.sh made');

const TURNSTILE = 'https://challenges.cloudflare.com';   // the forms' bot check, tools/botcheck.py
const WORKERS = /https:\/\/dj-[a-z]+\.stephens-josef\.workers\.dev/g;
const COUNTER = 'https://static.cloudflareinsights.com';  // the visit counter (T-12), when it is on

// Every address gets these, the 404 page at a wrong address included. A page's own line below adds to this policy.
const EVERY = [
  "Content-Security-Policy: object-src 'none'; base-uri 'none'; form-action 'self' mailto:; frame-ancestors 'none'",
  'Strict-Transport-Security: max-age=15768000',
  'X-Content-Type-Options: nosniff',
  'X-Frame-Options: DENY',
  'Referrer-Policy: strict-origin-when-cross-origin',
  'Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()',
  'Cross-Origin-Opener-Policy: same-origin',
];

// 'self' is there for Cloudflare: its Email Address Obfuscation, on by default, hides the addresses on a page and puts
// them back with a script from this same site (/cdn-cgi/). Blocked, every email link on the site would be dead.
function policy(name, html) {
  const scripts = [], hosts = new Set();
  for (const [, attrs, code] of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)) {
    const src = /\bsrc\s*=\s*["']?([^"'\s>]+)/i.exec(attrs), type = (/\btype\s*=\s*["']?([^"'\s>]+)/i.exec(attrs) || [])[1];
    if (src) { if (/^https?:/.test(src[1])) hosts.add(new URL(src[1]).origin); continue; }
    if (type && !/^(module|text\/javascript|application\/javascript)$/i.test(type)) continue;   // data, never run
    scripts.push("'sha256-" + createHash('sha256').update(code.replace(/\r\n?/g, '\n'), 'utf8').digest('base64') + "'");
  }
  const body = html.replace(/<(script|style)\b[\s\S]*?<\/\1>/gi, '');
  if (/<[a-z][^>]*\son[a-z]+\s*=/i.test(body)) die(name + ' has an on...="" attribute, which this policy blocks: use addEventListener');
  const asks = html.includes(TURNSTILE);
  if (asks) hosts.add(TURNSTILE);
  if (html.includes('WebAssembly')) hosts.add("'wasm-unsafe-eval'");
  const to = new Set(html.match(WORKERS) || []);
  if (hosts.has(COUNTER)) to.add('https://cloudflareinsights.com');
  const none = (list) => [...list].join(' ') || "'none'";
  return "Content-Security-Policy: default-src 'none'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com"
    + "; font-src 'self' https://fonts.gstatic.com data:; img-src 'self' data: blob:; script-src " + ["'self'", ...new Set(scripts), ...hosts].join(' ')
    + '; connect-src ' + none(to) + '; frame-src ' + (asks ? TURNSTILE : "'none'")
    + '; worker-src ' + (/new Worker\(/.test(html) ? 'blob:' : "'none'");
}

const rules = [['/*', EVERY]];
for (const f of fs.readdirSync(dist).filter((f) => f.endsWith('.html')).sort()) {
  const html = fs.readFileSync(path.join(dist, f), 'utf8');
  if (/<meta http-equiv="refresh"/i.test(html)) continue;   // a stub: publish.sh sends its address on with a 301
  const line = [policy(f, html)];
  rules.push(['/' + f, line]);
  if (f !== '404.html') rules.push([f === 'index.html' ? '/' : '/' + f.slice(0, -5), line]);
}
const out = rules.map(([at, lines]) => at + '\n' + lines.map((l) => '  ' + l).join('\n')).join('\n') + '\n';
if (rules.length > 100) die(rules.length + ' rules; Cloudflare reads 100');
const long = out.split('\n').find((l) => l.length > 2000);
if (long) die('a line of ' + long.length + ' characters; Cloudflare reads 2,000: ' + long.slice(0, 120));
fs.writeFileSync(path.join(dist, '_headers'), out);
console.log('headers.mjs: ' + rules.length + ' rules in dist/_headers, longest line ' + Math.max(...out.split('\n').map((l) => l.length)));
