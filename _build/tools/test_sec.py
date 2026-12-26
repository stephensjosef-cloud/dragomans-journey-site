"""The forms' bot check and the security headers, in a browser (T-103, SEC-1, Dec 25, 2026).
    python3 _build/tools/test_sec.py        after a full build; needs Node and Playwright, no network
    python3 _build/tools/test_sec.py pages  one part: pages, call.html, start.html, briefing.html or work.html
Serves _build/out-themed/ with the headers tools/headers.mjs writes for it, the way Cloudflare will. Then:
  every page opens at both its addresses and has its buttons pressed, and the policy blocks nothing;
  a page is stopped when it tries what the policy forbids (so the first check can fail);
  each form, with stand-ins for the intake Worker and for Turnstile: check off, passed, a click asked for, failed,
  blocked, a wrong sitekey, a token refused once, and the Worker's rate limit.
Prints "<passed>/<total> passed" and exits 1 on any failure. worker/test_intake.mjs tests the Worker itself.
"""
import glob, http.server, json, os, shutil, subprocess, sys, tempfile, threading, fnmatch
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exe = (glob.glob('/opt/pw-browsers/chromium-*/chrome-linux/chrome') or [None])[0]
SITE = os.path.join(tempfile.mkdtemp(prefix='dj-sec-'), 'site')
shutil.copytree(os.path.join(HERE, 'out-themed'), SITE)
subprocess.run(['node', os.path.join(HERE, 'tools', 'headers.mjs'), SITE], check=True)

ONLY = sys.argv[1] if len(sys.argv) > 1 else ''
RULES = []
for line in open(os.path.join(SITE, '_headers'), encoding='utf-8').read().splitlines():
    if line.startswith('/'):
        RULES.append((line, []))
    else:
        RULES[-1][1].append(tuple(line.strip().split(': ', 1)))


class Site(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a):
        super().__init__(*a, directory=SITE)

    def end_headers(self):
        for at, lines in RULES:
            if fnmatch.fnmatchcase(self.asked, at):
                for k, v in lines:
                    self.send_header(k, v)
        super().end_headers()

    def do_GET(self):
        self.asked = self.path.split('?')[0]
        if self.asked != '/' and os.path.exists(SITE + self.asked + '.html'):
            self.path = self.asked + '.html'
        super().do_GET()

    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Site)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}'
passed, failed = 0, []


def check(name, cond, detail=''):
    global passed
    if cond:
        passed += 1
    else:
        failed.append(name)
        print('FAIL', name, str(detail)[:600])


WATCH = "window.__csp=[];addEventListener('securitypolicyviolation',function(e){__csp.push(e.effectiveDirective+' '+e.blockedURI+' '+(e.sample||''))});"
WORKER = '**/dj-intake.stephens-josef.workers.dev/**'
ALLOW = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'Content-Type'}
# A stand-in for Turnstile's script, one per way it can go. It keeps what the page asked for.
TS = """window.turnstile={render:function(el,o){__t.push(o.sitekey+' '+o.appearance);var mode='%s';__box=el;
 if(mode==='pass')setTimeout(function(){o.callback('tok'+__t.length)},50);
 if(mode==='click'){setTimeout(function(){o['before-interactive-callback']();var b=document.createElement('button');b.type='button';b.id='human';b.style.cssText=o.size==='compact'?'width:150px;height:140px':'width:300px;height:65px';b.textContent='stand-in';b.onclick=function(){o.callback('tok'+__t.length)};el.appendChild(b)},50)}
 if(+mode)setTimeout(function(){o['error-callback'](mode)},50);
 if(mode==='110600'||mode==='110620'||mode==='300030')setTimeout(function(){o.callback('tok'+__t.length)},900);
 if(mode==='old')setTimeout(function(){o['unsupported-callback']()},50);
 return 'w'+__t.length},remove:function(){__gone++}};"""
WATCH += 'window.__t=[];window.__gone=0;'
FAILED = "That didn't go through, but your answers are still here. Try again, or send them by email to hello@dragomansjourney.com."
FORMS = {   # page: (fill, button, the line that says it failed, what shows when it's sent)
    'call.html': ({'#name': 'Pat', '#email': 'pat@example.com'}, '#cl-send', '#cl-err', '#cl-done'),
    'start.html': ({'#name': 'Pat', '#email': 'pat@example.com'}, '#bp-send', '#bp-err', '#bp-done'),
    'briefing.html': ({'#name': 'Pat', '#email': 'pat@example.com'}, '#br-send', '#br-err', '#br-done'),
    'work.html': ({'form.jf >> nth=0 >> input[type=email]': 'pat@example.com'}, 'form.jf >> nth=0 >> button', '.jf-ok >> nth=0', None),
}


def visit(b, page, worker, mode='pass', width=390, clock=False):
    """One visitor fills a form and presses send. Returns the page, what the Worker got and what was fetched from Turnstile."""
    pg = b.new_page(viewport={'width': width, 'height': 844}, reduced_motion='reduce')
    got, api = [], []

    def intake(route):
        if route.request.method == 'OPTIONS':
            return route.fulfill(status=204, headers=ALLOW)
        got.append(json.loads(route.request.post_data))
        status, body = worker(got)
        route.fulfill(status=status, content_type='application/json', body=json.dumps(body), headers=ALLOW)

    def turnstile(route):
        api.append(route.request.url)
        if mode == 'blocked':
            return route.abort()
        route.fulfill(status=200, content_type='application/javascript', body='' if mode == 'empty' else TS % mode)
    pg.route('**/fonts.g*/**', lambda r: r.abort())
    pg.route(WORKER, intake)
    pg.route('https://challenges.cloudflare.com/**', turnstile)
    pg.add_init_script(WATCH)
    if clock:
        pg.clock.install()
    pg.goto(f'{BASE}/{page}')
    fill, btn, err, done = FORMS[page]
    if page == 'start.html':
        pg.click('.chips[data-key="pile"] .chip >> nth=0')
    for sel, words in fill.items():
        pg.fill(sel, words)
    pg.evaluate('window.__wide=document.documentElement.scrollWidth')
    early = list(api)
    pg.click(btn)
    return pg, got, api, early


def sent(pg, page):
    _f, btn, err, done = FORMS[page]
    try:
        if done:
            pg.wait_for_selector(done, state='visible', timeout=9000)
        else:
            pg.locator(err).filter(has_text="You're on the list").wait_for(timeout=9000)
        return True
    except Exception:
        return False


def told(pg, page):
    _f, btn, err, done = FORMS[page]
    try:
        pg.locator(err).filter(has_text="didn't go through").wait_for(timeout=9000)
        return pg.locator(err).inner_text() == FAILED and pg.locator(btn).is_enabled() and pg.locator(err + ' >> a').get_attribute('href').startswith('mailto:')
    except Exception:
        return False


NEEDS = (403, {'ok': False, 'error': 'check', 'sitekey': 'site-key'})
OK = (200, {'ok': True})
strict = lambda got: OK if got[-1].get('check') else NEEDS

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()

    # ---- every page, under its policy
    addresses = [at for at, _l in RULES if at != '/*'] + ['/no-such-page']
    for at in addresses if ONLY in ('', 'pages') else []:
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        errs, out = [], []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if 'Content Security Policy' in m.text else None)
        pg.route(lambda u: not u.startswith((BASE, 'blob:', 'data:')), lambda r: (out.append(r.request.url), r.abort()))
        pg.on('dialog', lambda d: d.dismiss())
        pg.add_init_script(WATCH + 'window.open=function(){};window.print=function(){};')
        res = pg.goto(BASE + at)
        pg.wait_for_timeout(250)
        if not at.endswith('.html') or at == '/404.html':   # press what can be pressed, once per page
            try:
                pg.evaluate("""async()=>{document.addEventListener('click',e=>{if(e.target.closest&&e.target.closest('a'))e.preventDefault()},true);
                  for(const x of [...document.querySelectorAll('button')].slice(0,60)){try{x.click()}catch(e){}await new Promise(r=>setTimeout(r,15))}}""")
            except Exception:
                pass                                        # a button that goes to another page; the console still tells
            pg.wait_for_timeout(300)
        h = res.headers
        check(f'{at}: the headers are there', at == '/no-such-page' or all(k in h for k in ('content-security-policy', 'strict-transport-security', 'x-content-type-options', 'x-frame-options', 'referrer-policy', 'permissions-policy')), h)
        csp = [x for x in pg.evaluate('window.__csp')]
        check(f'{at}: it has a policy of its own', at == '/no-such-page' or "default-src 'none'" in h.get('content-security-policy', ''))
        check(f'{at}: the policy blocks nothing the page does', not csp and not errs, csp + errs)
        pg.close()

    # ---- and does stop what it should
    pg = b.new_page()
    pg.add_init_script(WATCH)
    pg.goto(BASE + '/receipt.html')
    r = pg.evaluate("""async()=>{const s=document.createElement('script');s.textContent='window.__ran=1';document.body.appendChild(s);
      let sent=true;try{await fetch('https://example.com/?words=secret',{mode:'no-cors'})}catch(e){sent=false}
      const f=document.createElement('iframe');f.src='https://example.com/';document.body.appendChild(f);await new Promise(r=>setTimeout(r,200));
      return [window.__ran===undefined,!sent,window.__csp.some(x=>/^frame-src/.test(x))]}""")
    check('a slipped-in script does not run, a tool page cannot send words away, a slipped-in frame does not load', r == [True, True, True], r)
    pg.close()
    pg = b.new_page()
    pg.route('http://other.example/', lambda r: r.fulfill(content_type='text/html', body=f'<iframe src="{BASE}/call.html"></iframe>'))
    pg.goto('http://other.example/')
    pg.wait_for_timeout(400)
    check('another site cannot show the form inside its own page', len(pg.frames) == 2 and not pg.frames[1].url.startswith('http'), [f.url for f in pg.frames])
    pg.close()

    # ---- the forms
    for page in [f for f in FORMS if ONLY in ('', f)]:
        pg, got, api, early = visit(b, page, lambda g: OK)
        check(f'{page}: check off: sent once, no "check" in it, nothing from Cloudflare', sent(pg, page) and len(got) == 1 and 'check' not in got[0] and not api, [got, api])
        pg.close()

        pg, got, api, early = visit(b, page, strict)
        ok = sent(pg, page)
        first = {k: v for k, v in got[0].items() if k != 'ms'}
        check(f'{page}: check on: passes on its own and the same words arrive', ok and len(got) == 2 and got[1]['check'] == 'tok1' and {k: v for k, v in got[1].items() if k not in ('ms', 'check')} == first, got)
        check(f'{page}: Turnstile loads only after the press, once, hidden unless needed, with the Worker\'s sitekey', not early and len(api) == 1 and pg.evaluate('__t') == ['site-key interaction-only'] and pg.evaluate('__gone') == 1, [early, api])
        check(f'{page}: the policy lets the check through', not pg.evaluate('__csp'), pg.evaluate('__csp'))
        pg.close()

        for width in (320, 390, 1440):
            pg, got, api, early = visit(b, page, strict, 'click', width)
            pg.wait_for_selector('#human', state='visible', timeout=9000)
            box = pg.locator('#human').bounding_box()
            fits = pg.evaluate('document.documentElement.scrollWidth<=__wide') and 0 <= box['y'] <= 844 and box['x'] >= 0 and box['x'] + box['width'] <= width
            if os.environ.get('SHOTS'):
                pg.screenshot(path=f"{os.environ['SHOTS']}/{page[:-5]}-{width}.png")
            waits = len(got) == 1
            pg.click('#human')
            check(f'{page} at {width}: a click asked for: the box is on screen and fits, and the form goes after it', fits and waits and sent(pg, page) and len(got) == 2 and pg.locator('#human').count() == 0, [box, got])
            pg.close()

        for mode, what in (('blocked', 'an ad blocker stops Turnstile'), ('110200', 'the address is not on the widget'), ('400020', 'the sitekey is wrong'), ('old', 'the browser is too old')):
            pg, got, api, early = visit(b, page, strict, mode)
            check(f'{page}: {what}: the form says so, keeps the words and offers email', told(pg, page) and len(got) == 1, got)
            kept = pg.input_value(list(FORMS[page][0])[-1]) == 'pat@example.com'
            check(f'{page}: {what}: the words are still in the boxes', kept)
            pg.close()

        for mode in ('110600', '110620', '300030'):
            pg, got, api, early = visit(b, page, strict, mode)
            check(f'{page}: Turnstile error {mode}, which it tries again by itself: the form still goes', sent(pg, page) and len(got) == 2, got)
            pg.close()

        pg, got, api, early = visit(b, page, strict, 'empty')
        first = told(pg, page)
        pg.unroute('https://challenges.cloudflare.com/**')
        pg.route('https://challenges.cloudflare.com/**', lambda r: r.fulfill(status=200, content_type='application/javascript', body=TS % 'pass'))
        pg.click(FORMS[page][1])
        check(f"{page}: Turnstile's script comes back empty: the form says so, and the next press loads it again", first and sent(pg, page), got)
        pg.close()

        for mode, secs, what in (('silent', 21, 'no answer in 20 seconds'), ('click', 121, 'nobody clicks for two minutes')):
            pg, got, api, early = visit(b, page, strict, mode, clock=True)
            pg.clock.run_for(3000)
            pg.wait_for_timeout(300)
            pg.clock.run_for(16000)
            pg.wait_for_timeout(200)
            still = pg.locator(FORMS[page][1]).first.is_disabled()
            if mode == 'click':
                pg.clock.run_for(60000)
                still = still and pg.locator('#human').is_visible()
            pg.clock.run_for(secs * 1000)
            check(f'{page}: {what}: it waits that long, then the form says so', still and told(pg, page), got)
            pg.close()

        pg, got, api, early = visit(b, page, lambda g: NEEDS)
        check(f'{page}: a token the Worker refuses: tried once, then the form says so', told(pg, page) and len(got) == 2, got)
        pg.unroute(WORKER)
        pg.route(WORKER, lambda r: r.fulfill(status=OK[0], content_type='application/json', body=json.dumps(OK[1]), headers=ALLOW))
        pg.click(FORMS[page][1])
        check(f'{page}: and the next press goes through', sent(pg, page))
        pg.close()

        pg, got, api, early = visit(b, page, lambda g: (429, {'ok': False, 'error': 'wait'}))
        check(f'{page}: over the limit: the form says so and offers email', told(pg, page) and len(got) == 1, got)
        pg.close()
    b.close()

shutil.rmtree(os.path.dirname(SITE), ignore_errors=True)
print(f'{passed}/{passed + len(failed)} passed')
sys.exit(1 if failed else 0)
