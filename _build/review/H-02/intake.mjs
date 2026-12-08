// H-02 helper for the form repros: the intake Worker (_build/worker/intake.js) run offline in Node, the way
// worker/test_intake.mjs runs it. The page's fetch goes to this copy, never to the live Worker. Read only: the
// copy with the "cloudflare:email" import replaced is written to the system temp folder, not the repo.
import fs from 'fs';
import os from 'os';
import path from 'path';
import { pathToFileURL } from 'url';
import { ROOT } from './harness.mjs';
export { load, wait, fail, pass } from './harness.mjs';

const src = fs.readFileSync(path.join(ROOT, '_build', 'worker', 'intake.js'), 'utf8')
  .replace(/import\s*\{\s*EmailMessage\s*\}\s*from\s*"cloudflare:email";/, 'class EmailMessage{constructor(f,t,r){this.raw=r}};');
const copy = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'h02-intake-')), 'intake.mjs');
fs.writeFileSync(copy, src);
export const worker = (await import(pathToFileURL(copy).href)).default;

// The email the Worker would send, decoded: { subject, body }.
export function decode(raw) {
  const [head, body] = raw.split('\r\n\r\n');
  return {
    subject: Buffer.from(/Subject: =\?UTF-8\?B\?(.*)\?=/.exec(head)[1], 'base64').toString('utf8'),
    body: Buffer.from(body.replace(/\r\n/g, ''), 'base64').toString('utf8'),
  };
}

// stub({ hang }) -> { fetch, sent, answers }: hand it to load(page, { fetch }). sent holds each email the
// Worker sent; answers holds each { status, json } it gave. With hang the request never gets an answer.
export function stub(o = {}) {
  const sent = [], answers = [];
  const env = { SEB: { send: async (m) => { sent.push(decode(m.raw)); } } };
  const fetch = async (url, opts) => {
    if (o.hang) return new Promise((_, rej) => { if (opts && opts.signal) opts.signal.addEventListener('abort', () => rej(new Error('aborted'))); });
    const r = await worker.fetch(new Request('https://intake.invalid/', {
      method: opts.method, headers: { ...opts.headers, Origin: 'https://dragomansjourney.com' }, body: opts.body }), env);
    const text = await r.text();
    answers.push({ status: r.status, json: JSON.parse(text) });
    return new Response(text, { status: r.status, headers: { 'Content-Type': 'application/json' } });
  };
  return { fetch, sent, answers };
}

// After load: the person took a minute to fill the form in (the page's clock moves past the Worker's 2.5 s check).
export function age(h, ms = 60000) { const real = h.win.Date.now.bind(h.win.Date); h.win.Date.now = () => real() + ms; }

// beforeScripts: any page timer of a second or more runs 1000 times faster (a 30 s timeout fires in 30 ms).
export function fastTimers(win) {
  const st = win.setTimeout.bind(win);
  win.setTimeout = (fn, ms, ...a) => st(fn, ms >= 1000 ? ms / 1000 : ms, ...a);
  if (win.AbortSignal && win.AbortController) win.AbortSignal.timeout = (ms) => { const c = new win.AbortController(); win.setTimeout(() => c.abort(), ms); return c.signal; };
}

// The four forms, each with what a person fills in and where the page shows its result.
export const nameEmail = (h, email = 'visitor@example.com') => { h.type('#name', 'Test Visitor'); h.type('#email', email); };
export const pickPile = (h) => h.click(h.$$('.chips[data-key="pile"] .chip')[0]);
export const joinBox = (h) => h.$$('form.jf')[0];
export const FORMS = [
  { page: 'call.html', form: '#cl', fill: (h, e) => nameEmail(h, e), done: '#cl-done', err: '#cl-err', btn: '#cl-send', free: '#note' },
  { page: 'briefing.html', form: '#br', fill: (h, e) => nameEmail(h, e), done: '#br-done', err: '#br-err', btn: '#br-send', free: '#unsure' },
  { page: 'start.html', form: '#bp', fill: (h, e) => { pickPile(h); nameEmail(h, e); }, done: '#bp-done', err: '#bp-err', btn: '#bp-send', free: '#never' },
];
