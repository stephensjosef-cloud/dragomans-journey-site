"""The bot check the forms share (T-103, SEC-1, Dec 25, 2026).

SCRIPT is one function, djHuman(send, body, by). It sends the form as before. Only when the intake Worker answers
"check" (Josef switched the bot check on in Cloudflare, RUNBOOK section 9f) does it load Cloudflare Turnstile, get a
token and send once more with it. So nothing loads from Cloudflare before a visitor presses a send button, and with
the check off the page does exactly what it did. Turnstile shows a box, above `by`, only when it wants a click.
When it can't pass (blocked, no answer, a bot) the first answer stands, and the form says what it says for any failed
send: the visitor's words are still there, with a link to send them by email.
enhance.py puts SCRIPT in call.html, start.html and briefing.html at MARK; studio.py puts it in work.html.
"""
MARK = "/* BOTCHECK: tools/botcheck.py */"

SCRIPT = """// T-103: the bot check, asked for by the intake Worker. Written by tools/botcheck.py.
function djHuman(send, body, by) {
  var API = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
  function load() {
    return djHuman.api || (djHuman.api = new Promise(function (go, stop) {
      var s = document.createElement('script');
      s.src = API;
      s.onload = function () { if (window.turnstile) go(); else s.onerror(); };
      s.onerror = function () { djHuman.api = null; s.remove(); stop(); };   // so the next press tries again
      document.head.appendChild(s);
    }));
  }
  function ask(sitekey) {
    return new Promise(function (go) {
      var box = document.createElement('div'), id, over = false, timer;
      function end(token) {
        if (over) return;
        over = true; clearTimeout(timer);
        try { if (id) window.turnstile.remove(id); } catch (e) {}
        box.remove();
        go(token || '');
      }
      function wait(ms) { clearTimeout(timer); timer = setTimeout(function () { end(); }, ms); }
      wait(20000);
      load().then(function () {
        if (over) return;
        box.style.cssText = 'position:absolute;flex:1 1 100%';   // takes no room until it has something to show
        by.parentNode.insertBefore(box, by);
        id = window.turnstile.render(box, {
          sitekey: sitekey, appearance: 'interaction-only', 'response-field': false, 'retry-interval': 2000,
          theme: 'light', size: by.parentNode.clientWidth < 300 ? 'compact' : 'normal',
          callback: end,
          'before-interactive-callback': function () { box.style.position = 'static'; box.scrollIntoView({ block: 'center' }); wait(120000); },
          'unsupported-callback': function () { end(); },
          'error-callback': function (code) { if (/^(110[125]|4000[27])/.test(code)) end(); return true; }   // a wrong sitekey or address, or a browser it can't use; Turnstile retries the rest
        });
      }).catch(function () { end(); });
    });
  }
  return send(body).then(function (res) {
    if (res.ok || res.error !== 'check' || !res.sitekey) return res;
    return ask(res.sitekey).then(function (token) {
      if (!token) return res;
      body.check = token;
      return send(body);
    });
  });
}"""
