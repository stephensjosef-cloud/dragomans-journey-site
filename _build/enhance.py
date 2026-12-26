#!/usr/bin/env python3
"""Second build stage, run after build.py on the same output folder.

Adds what the canvas mock doesn't carry: the packed-decimal decoder page,
tap-a-number sources on the receipts, the raw-to-reel timeline, the intake
quiz that writes the first email, drop-in hours, and stand-ins for missing
photos. Every edit must match exactly once.
"""
import re
import shutil
import sys
from pathlib import Path

# T-42: tools/board.py imports this file for studio_steps(); the run over out/ happens only as a script.
OUT = Path(sys.argv[1]) if __name__ == "__main__" else None
HERE = Path(__file__).resolve().parent

# Fill these in when Josef sets the first drop-in. Leave None until then.
DROPIN_DATE = None    # e.g. "Thursday, November 12 · 3 to 5 PM"
DROPIN_PLACE = None   # e.g. "Santa Rosa Central Library, 211 E Street"
EMAIL = "hello@dragomansjourney.com"
ENDPOINT = "https://dj-intake.stephens-josef.workers.dev/"
LINKEDIN = None
# Case-study client. Swap in the real name once the client says yes in writing.
CLIENT_LONG = "A Sonoma County children's nonprofit"
CLIENT_SHORT = "a Sonoma County children's nonprofit"
sys.path.insert(0, str(HERE / "tools"))
import studio as STUDIO   # the Studio page and its build log (T-08)
import chrome as CHROME   # the tools' shared page parts; the checkup switch (T-20 F2)
import botcheck as BOTCHECK   # T-103: the forms' bot check
import zoom as ZOOM       # the picture viewer (T-44), the same one the Studio pages use
# The pages tools/studio.py writes whole: since T-64 (Dec 7, 2026) work.html alone, the work and the build log on one
# page (studio.html is a stub that forwards to it, tools/moved.py); product_pages() is empty since T-57.
STUDIO_PAGES = ("work.html",) + tuple(slug for slug, _ in STUDIO.product_pages(STUDIO.load()[0]))
# T-64: Local shows the outdoors photo (Josef's upload of Dec 6, 2026, 960 by 1200, no EXIF); Home keeps josef.jpg.
PHOTO_OUTDOORS = HERE / "assets" / "josef-outdoors.jpg"
PHOTO = HERE / "assets" / "josef.jpg"   # drop Josef's photo here and rebuild      # Josef's profile URL; until then the footer link is left out


def rep(text, old, new, count=1):
    n = text.count(old)
    assert n == count, f"expected {count} of {old[:80]!r}, found {n}"
    return text.replace(old, new)


def rep_re(text, pattern, new, count=1):
    rx = re.compile(pattern, re.S)
    n = len(rx.findall(text))
    assert n == count, f"expected {count} of /{pattern[:60]}/, found {n}"
    return rx.sub(lambda m: new, text)


MONO = "font-family: 'JetBrains Mono', monospace"
BIG = "font-family: 'Big Shoulders Display', Impact, sans-serif; font-weight: 800; text-transform: uppercase"

# ------------------------------------------------------------------ local
LOCAL_CSS = """<style>
.src-btn{font:inherit;cursor:pointer;background:none;border:0;padding:0;text-decoration:underline dotted #F07A4E 1.5px;text-underline-offset:5px}
.src-btn:hover,.src-btn[aria-expanded="true"]{color:#FFFFFF!important}
.src-note{grid-column:1 / -1;font-family:'Instrument Sans',sans-serif;font-size:14px;line-height:1.5;color:#93A39A;padding:2px 0 4px;border-left:2px solid #F07A4E;padding-left:12px}
.iq{font:inherit;cursor:pointer;min-height:48px;padding:0 16px;border-radius:2px;border:1.5px solid #3A4D44;background:transparent;color:#E9EEE9;font-size:16px;font-weight:600;text-align:left}
.iq:hover{border-color:#F07A4E}
.iq[aria-pressed="true"]{background:#E8592B;border-color:#E8592B;color:#0E1B17}
#iq-send[disabled]{opacity:.45;cursor:not-allowed}
#rc-src-foot:empty{display:none}
</style>"""


def iq_group(gid, question, options):
    btns = "".join(f'<button type="button" class="iq" data-q="{gid}" aria-pressed="false">{o}</button>' for o in options)
    return (f'<div role="group" aria-labelledby="{gid}-l" style="display: flex; flex-direction: column; gap: 10px">'
            f'<span id="{gid}-l" style="{MONO}; font-size: 12px; letter-spacing: 0.1em; text-transform: uppercase; color: #93A39A">{question}</span>'
            f'<div style="display: flex; flex-wrap: wrap; gap: 8px">{btns}</div></div>')


INTAKE = f"""
    <div id="intake" hidden="" style="display: flex; flex-direction: column; gap: 20px; padding: clamp(18px, 2.4vw, 28px); border: 1px solid #3A4D44; background: #1A2822; border-radius: 2px">
      <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 8px">
        <h3 style="margin: 0; {BIG}; font-size: clamp(26px, 2.6vw, 32px); line-height: 1">Three taps and I'll write your first email</h3>
        <span style="{MONO}; font-size: 13px; color: #93A39A">You can change anything before it sends.</span>
      </div>
      {iq_group("q1", "What do you run?", ["A small business", "A nonprofit"])}
      {iq_group("q2", "Who says yes to spending money?", ["I do", "Me and one other person", "A board or committee"])}
      {iq_group("q3", "When would you want to start?", ["This month", "In the next few months", "Just looking for now"])}
      <label style="display: flex; flex-direction: column; gap: 10px; max-width: 520px">
        <span style="{MONO}; font-size: 12px; letter-spacing: 0.1em; text-transform: uppercase; color: #93A39A">Name of your business or program (optional)</span>
        <input id="iq-name" autocomplete="organization" style="min-height: 52px; padding: 10px 14px; border: 1.5px solid #3A4D44; border-radius: 2px; background: #0E1B17; color: #E9EEE9; font: 500 17px 'Instrument Sans', sans-serif">
      </label>
      <div style="display: flex; flex-wrap: wrap; align-items: center; gap: 16px">
        <button type="button" id="iq-send" disabled="" class="btn-blaze" style="min-height: 56px; padding: 0 26px; border: 0; border-radius: 2px; background: #E8592B; color: #0E1B17; font: 700 17px 'Instrument Sans', sans-serif; cursor: pointer">Continue to my Blueprint →</button>
        <span style="font-size: 15px; color: #93A39A">Your answers carry over.</span>
      </div>
    </div>"""

if DROPIN_DATE:
    drop_cta = "Save me a seat →"
    drop_next = (f"""<span style="{MONO}; font-size: 12px; letter-spacing: 0.1em; color: #6B716A">NEXT DROP-IN</span>
      <strong style="{BIG}; font-size: 34px; line-height: 1; color: #16201C">{DROPIN_DATE}</strong>
      <span style="font-size: 17px; color: #3B4540">{DROPIN_PLACE or "Santa Rosa"}</span>""")
else:
    # No date yet: one line (T-16, Nov 12, 2026), final wording, not rewritten by plain.py or intent.py.
    drop_cta = "Put me on the list →"
    drop_next = """<p style="margin: 0; font-size: 19px; font-weight: 600; line-height: 1.4; color: #16201C">No date set yet. Leave your email and you'll get it first.</p>"""

DROPIN = f"""<!-- ============ DROP-IN HOURS ============ -->
<section id="dropin" aria-labelledby="dropin-h" style="background: #E8E1D1">
  <div style="max-width: 1240px; margin: 0 auto; padding: clamp(64px, 8vw, 104px) clamp(16px, 4vw, 48px); display: grid; grid-template-columns: repeat(auto-fit, minmax(min(380px, 100%), 1fr)); gap: clamp(28px, 5vw, 72px); align-items: center">
    <div style="display: flex; flex-direction: column; gap: 16px">
      <span style="{MONO}; font-size: 13px; letter-spacing: 0.1em; color: #A93F17">ONCE A MONTH · SANTA ROSA · FREE</span>
      <h2 id="dropin-h" style="margin: 0; {BIG}; font-size: clamp(44px, 5.6vw, 80px); line-height: 0.9; color: #16201C">Bring your pile</h2>
      <p style="margin: 0; max-width: 54ch; font-size: 19px; color: #3B4540">Bring the binder, the phone full of clips or the spreadsheet you dread. We sit down for twenty minutes and look at it together, and you leave knowing one thing you could do about it that week, with or without me.</p>
    </div>
    <div style="display: flex; flex-direction: column; gap: 14px; padding: clamp(22px, 3vw, 32px); border: 2px solid #16201C; background: #F2EDE1">
      {drop_next}
      <form id="dl" novalidate style="display: flex; flex-direction: column; gap: 10px; margin-top: 6px">
        <div style="position: absolute; left: -9999px; width: 1px; height: 1px; overflow: hidden" aria-hidden="true"><input id="dl-website" tabindex="-1" autocomplete="off"></div>
        <label style="display: flex; flex-direction: column; gap: 6px"><span style="{MONO}; font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; color: #6B716A">Email</span>
          <input id="dl-email" type="email" autocomplete="email" required style="min-height: 52px; padding: 10px 14px; border: 1.5px solid #B9B09C; border-radius: 2px; background: #FBF8F1; color: #16201C; font: 500 17px 'Instrument Sans', sans-serif"></label>
        <label style="display: flex; flex-direction: column; gap: 6px"><span style="{MONO}; font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; color: #6B716A">Name (optional)</span>
          <input id="dl-name" autocomplete="name" style="min-height: 52px; padding: 10px 14px; border: 1.5px solid #B9B09C; border-radius: 2px; background: #FBF8F1; color: #16201C; font: 500 17px 'Instrument Sans', sans-serif"></label>
        <button type="submit" id="dl-send" style="align-self: flex-start; min-height: 52px; padding: 0 22px; border: 0; background: #16201C; color: #F2EDE1; font: 700 16px 'Instrument Sans', sans-serif; border-radius: 2px; cursor: pointer">{drop_cta}</button>
        <p id="dl-msg" role="status" style="margin: 0; font-size: 16px; color: #3B4540" hidden></p>
      </form>
    </div>
  </div>
</section>

"""

PHOTO_LOCAL = f"""<div role="img" aria-label="Josef Stephens, Santa Rosa" style="aspect-ratio: 4 / 5; width: 100%; max-width: 420px; background: #16201C; border: 2px solid #16201C; position: relative; overflow: hidden; display: flex; flex-direction: column; justify-content: space-between; padding: 24px; color: #E9EEE9">
        <svg aria-hidden="true" viewBox="0 0 420 525" preserveAspectRatio="none" style="position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0.5"><path d="M-10 120 C 90 90, 180 150, 280 110 S 400 90, 430 120" fill="none" stroke="rgba(147,163,154,0.4)"/><path d="M-10 190 C 90 150, 190 230, 290 180 S 400 160, 430 190" fill="none" stroke="rgba(147,163,154,0.4)"/><path d="M-10 260 C 90 210, 200 310, 300 250 S 400 230, 430 260" fill="none" stroke="rgba(240,122,78,0.6)"/><path d="M-10 330 C 90 290, 190 370, 290 320 S 400 300, 430 330" fill="none" stroke="rgba(147,163,154,0.4)"/><path d="M-10 400 C 90 370, 180 430, 280 390 S 400 370, 430 400" fill="none" stroke="rgba(147,163,154,0.4)"/></svg>
        <span style="position: relative; {MONO}; font-size: 12px; letter-spacing: 0.12em; color: #93A39A">38.44° N · 122.71° W</span>
        <span style="position: relative; {BIG}; font-weight: 900; font-size: clamp(96px, 12vw, 150px); line-height: 0.8">JS</span>
      </div>"""

PHOTO_MF = """<div role="img" aria-label="Josef Stephens" style="margin-top: 8px; aspect-ratio: 4 / 5; width: 100%; background: #12161F; border: 1px solid #12161F; display: flex; flex-direction: column; justify-content: space-between; padding: 20px; color: #E6E2D8">
        <span style="font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: 0.14em; color: #B7BDC9">SIGNATORY</span>
        <span style="display: flex; flex-direction: column; gap: 6px"><em style="font-family: 'Newsreader', Georgia, serif; font-weight: 300; font-size: clamp(52px, 5vw, 68px); line-height: 1">J. S.</em><span style="font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: 0.14em; color: #B7BDC9">SANTA ROSA, CALIFORNIA</span></span>
      </div>"""

# T-49 R2c (Nov 24, 2026): a client's footage, code and app are never shown to a prospect, so FOOT's
# Reels and Apps footnotes are empty (and take no space: #rc-src-foot:empty in LOCAL_CSS).
LOCAL_JS = r"""
<script>
(function () {
  // 1. Tap a number on a receipt to see where it comes from.
  var SRC = {
    reels: [
      "Each class gives 16 to 20 clips, from ten seconds to a couple of minutes each.",
      "One caption for each recipe step in the finished 1080×1920 reel.",
      "Machine time from the run log, scan through render. The people reviewing it come on top of this.",
      "The client reviewer's three notes from the first rounds. Each one is now an automatic check in the caption code.",
      "Every reel waits for the client's yes before it posts. None has gone out without it."
    ],
    app: [
      "The app's test suite on the latest release, Oct 7, 2026.",
      "The checks a release has to pass before it ships, all passing on that release.",
      "A rule in the database itself. A save without a photo is refused.",
      "Also a database rule. A step marked heat or knife won't save until it says what the grown-up does.",
      "Families never sign in, and no table stores anything about a child.",
      "One codebase, laid out for all three screen sizes."
    ],
    method: [
      "Two separate AI translations of the same program, both in the public repo with their prompts.",
      "Each translation checked against the original program in the findings file. A byte-level run over one shared input file hasn't been done yet.",
      "The findings file lists the misses beside what each translation got right.",
      "Code, prompts and findings are on GitHub for anyone to rerun."
    ]
  };
  var FOOT = {
    reels: "",
    app: "",
    method: "All of it is public. Open the repo and check it yourself."
  };
  var rowsEl = document.getElementById('rc-rows');
  var foot = document.getElementById('rc-src-foot');
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function current() {
    var on = document.querySelector('button[data-tab][aria-selected="true"]');
    return on ? on.getAttribute('data-tab') : 'reels';
  }
  var busy = false;
  function decorate() {
    if (busy) return;
    busy = true;
    var tab = current();
    Array.prototype.forEach.call(rowsEl.children, function (row, i) {
      var s = (SRC[tab] || [])[i];
      var strong = row.querySelector('strong');
      if (!s || !strong) return;
      var id = 'src-' + tab + '-' + i;
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'src-btn';
      btn.setAttribute('aria-expanded', 'false');
      btn.setAttribute('aria-controls', id);
      btn.setAttribute('aria-label', strong.textContent + ', show where this number comes from');
      btn.setAttribute('style', strong.getAttribute('style'));
      btn.textContent = strong.textContent;
      strong.parentNode.replaceChild(btn, strong);
      var note = document.createElement('span');
      note.id = id;
      note.className = 'src-note';
      note.hidden = true;
      // T-25 T1: a note is text this script writes, so it gets final.py's spans (djNb, from
      // the tabs' script): "grown-up" in the Apps tab's fourth note stays whole when shown.
      note.innerHTML = djNb(esc(s));
      row.appendChild(note);
      btn.addEventListener('click', function () {
        var open = btn.getAttribute('aria-expanded') === 'true';
        btn.setAttribute('aria-expanded', String(!open));
        note.hidden = open;
      });
    });
    foot.innerHTML = djNb(esc(FOOT[tab] || ''));
    busy = false;
  }
  new MutationObserver(function () { decorate(); }).observe(rowsEl, { childList: true });
  decorate();

  // 3. The picker opens three more questions, then writes the first email.
  var intake = document.getElementById('intake');
  var pile = '';
  document.querySelectorAll('button[data-pick]').forEach(function (b) {
    b.addEventListener('click', function () {
      // T-84 FIX-SITE-1 F13b: a choice sends the words on the button, the ones the visitor saw (T-33 R5 sent its data-value).
      pile = b.textContent.replace(/\s+/g, ' ').trim();
      // T-84 FIX-SITE-1 F13a: "Not sure yet" gets the free-call answer only; the Blueprint questions stay closed.
      intake.hidden = b.getAttribute('data-pick') === 'unsure';
    });
  });
  var answers = {};
  var send = document.getElementById('iq-send');
  document.querySelectorAll('button.iq').forEach(function (b) {
    b.addEventListener('click', function () {
      var q = b.getAttribute('data-q');
      document.querySelectorAll('button.iq[data-q="' + q + '"]').forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
      answers[q] = b.textContent;
      send.disabled = !(answers.q1 && answers.q2 && answers.q3);
    });
  });
  send.addEventListener('click', function () {
    if (send.disabled) return;
    var name = document.getElementById('iq-name').value.trim();
    var q = { pile: pile, run: answers.q1, yes: answers.q2, when: answers.q3, org: name };
    var url = 'start.html#' + Object.keys(q).filter(function (k) { return q[k]; })
      .map(function (k) { return k + '=' + encodeURIComponent(q[k]); }).join('&');
    send.setAttribute('data-href', url);
    window.location.href = url;
  });

  // 4. Drop-in list.
  var loaded = Date.now();
  var dl = document.getElementById('dl');
  dl.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var email = document.getElementById('dl-email').value.trim();
    var msg = document.getElementById('dl-msg');
    var btn = document.getElementById('dl-send');
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { msg.textContent = 'I need an email to send the date to.'; msg.hidden = false; return; }
    btn.disabled = true;
    fetch('ENDPOINT', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ form: 'dropin', fields: { email: email, name: document.getElementById('dl-name').value.trim() }, website: document.getElementById('dl-website').value, ms: Date.now() - loaded }) })
      .then(function (r) { return r.json().then(function (j) { return r.ok && j.ok; }); })
      .catch(function () { return false; })
      .then(function (ok) {
        btn.disabled = false;
        if (ok) { dl.querySelectorAll('label, button').forEach(function (n) { n.hidden = true; }); msg.textContent = "You're on the list. The next date comes to your inbox first."; }
        else { msg.innerHTML = 'That didn\'t go through. Try again, or write to <a href="mailto:EMAIL">EMAIL</a>.'; }
        msg.hidden = false;
      });
  });
})();
</script>
""".replace("ENDPOINT", ENDPOINT).replace("EMAIL", EMAIL)


def enhance_local():
    p = OUT / "local.html"
    t = p.read_text(encoding="utf-8")
    t = rep(t, "</head>", LOCAL_CSS + "\n</head>")

    # Stand-ins for things Josef hasn't sent yet.
    t = rep_re(t, r'<div role="img" aria-label="Photo of Josef goes here".*?\[PHOTO OF JOSEF, OUTSIDE\]</div>', PHOTO_LOCAL)
    t, n = re.subn(r'<a href="\[BOOKING LINK\]"([^>]*)>Or book 15 minutes first</a>',
                   lambda m: '<a href="#dropin"' + m.group(1) + '>Or come to drop-in hours</a>', t)
    assert n == 1, "booking link"


    # Receipts: hint, sources footer, timeline.
    # T-49 R2c (Nov 24, 2026): the hint names what's orange, words as well as numbers.
    t = rep(t, '>One shoot, one finished reel</h3>',
            '>One shoot, one finished reel</h3>\n      <span style="margin-top: -8px; font-size: 13px; color: #93A39A">Tap anything in orange to see where it comes from.</span>')
    t = rep(t, '<a id="rc-link"',
            '<p id="rc-src-foot" style="margin: 0; font-family: \'Instrument Sans\', sans-serif; font-size: 14px; color: #93A39A"></p>\n      <a id="rc-link"')

    # Intake quiz under the picker message.
    t, n = re.subn(r'<div id="pick-msg".*?</div>', lambda m: m.group(0) + INTAKE, t, flags=re.S)
    assert n == 1, "pick-msg"


    # T-66 (H2-18): both photos carry width and height (960 by 1200, the files' own size).
    # Receipts rule in one line, plus a way into the full Work page.
    t = rep(t, "Real numbers from real runs, every one tied to a log. Pick a tab, tap a number, and ask me to open the log on a call.",
            "Every number here comes from a run I can show you. If I can't show it, it isn't on this site. Pick a tab and tap a number to see where it came from. <a href=\"work.html\" style=\"color: #F07A4E; white-space: nowrap\">See all the work →</a>")
    t = rep(t, '<a href="#faq">Questions</a>', '<a href="#faq">Questions</a>\n        <a href="work.html">The work</a>')
    t = rep(t, 'href="#dropin" class="ghost"', 'href="call.html" class="ghost"')
    t = rep(t, '>Or come to drop-in hours</a>', '><span>Or grab a free <span style="white-space: nowrap">15-minute</span> call</span></a>')
    if PHOTO.exists():
        t = rep(t, PHOTO_LOCAL, '<img src="josef-outdoors.jpg" alt="Josef Stephens" width="960" height="1200" style="aspect-ratio: 4 / 5; width: 100%; max-width: 520px; height: auto; border: 2px solid #16201C; display: block">')

    # Every "start a Blueprint" button goes to the start page.
    for label in ("Start a Blueprint", "Start with a Blueprint"):
        t, k = re.subn(r'href="#blueprint"([^>]*>' + label + ')', lambda m: 'href="start.html"' + m.group(1), t)
        assert k == 1, label
    t = rep(t, 'href="mailto:hello@dragomansjourney.com?subject=Blueprint%20for%20%5Byour%20business%5D"', 'href="start.html"')

    # Drop-in hours before the contact band.
    t = rep(t, '<section id="contact"', DROPIN + '<section id="contact"')

    # "Recently finished" (the canvas's shipped log) is gone (T-16, Nov 12, 2026).
    t = rep_re(t, r'<!-- ============ SHIPPED LOG ============ -->\s*<section aria-labelledby="log-h".*?</section>\s*', '')

    t = rep(t, "</body>", LOCAL_JS + "</body>")
    # T-49 R2c: no offer to show a client's work, and the hint says what's orange, once.
    for gone in ("open any of them on a call", "share my screen", "orange number"):
        assert gone not in t, f"T-49 R2c: {gone!r} is still on local.html"
    assert t.count("Tap anything in orange to see where it comes from.") == 1, "T-49 R2c: the orange hint"
    assert t.count("#rc-src-foot:empty{display:none}") == 1, "T-49 R2c: the empty footnote rule"
    body = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    left = re.findall(r"\[[A-Z ,.]{6,}\]", body)
    assert not left, f"bracket placeholder left in local.html: {left}"
    p.write_text(t, encoding="utf-8")


def enhance_mainframe():
    p = OUT / "mainframe.html"
    t = p.read_text(encoding="utf-8")
    t = rep_re(t, r'<div role="img" aria-label="Portrait of Josef Stephens goes here".*?\[PORTRAIT, BLACK AND WHITE\]</div>',
               '<img src="josef-bw.jpg" alt="Josef Stephens" width="960" height="1200" style="margin-top: 8px; aspect-ratio: 4 / 5; width: 100%; height: auto; object-fit: cover; border: 1px solid #12161F; display: block">' if PHOTO.exists() else PHOTO_MF)
    t = rep_re(t, r'\s*<div style="[^"]*"><dt[^>]*>CREDENTIALS</dt><dd[^>]*>\[IBM Z XPLORE BADGE, ONCE EARNED\]</dd></div>', "")
    t = rep(t, "The job is finding that answer and proving the new system honors it.</p>",
            'The job is finding that answer and proving the new system honors it. <a href="comp3.html" style="color: #F07A4E; white-space: nowrap">Decode your own bytes →</a></p>')
    corr = ('<a href="https://github.com/stephensjosef-cloud/cobol-behavioral-equivalence" class="quiet"')
    i = t.index(corr)
    j = t.index("</a>", i) + 4
    t = t[:j] + ('\n      <a href="comp3.html" class="quiet" style="display: flex; justify-content: space-between; align-items: center; gap: 16px; min-height: 76px; padding: 0 4px; border-bottom: 1px solid #12161F; color: #12161F; text-decoration: none; transition: background 160ms ease, color 160ms ease">'
                 '<span style="font-family: \'Newsreader\', Georgia, serif; font-size: 26px">Decode a packed field</span>'
                 '<span aria-hidden="true" style="font-family: \'JetBrains Mono\', monospace">→</span></a>') + t[j:]
    t = rep(t, 'href="mailto:hello@dragomansjourney.com?subject=Briefing%20request%3A%20%5Binstitution%5D"', 'href="briefing.html#ask=briefing"')
    t = rep(t, 'href="mailto:hello@dragomansjourney.com?subject=Survey%3A%20one%20program%20family"', 'href="briefing.html#ask=survey"')
    # The lone section numbers over "What this does not prove." and the section about Josef
    # are gone (T-16, Nov 12, 2026). The first sat alone in its column, so the column goes too.
    t = rep_re(t, r'<div style="flex: 1 1 200px; max-width: 260px;[^"]*">\s*<span[^>]*>§5</span>\s*</div>\s*', '')
    t = rep_re(t, r'<span[^>]*>§6</span>\s*', '')
    # T-96: the photo's column is 260 px beside the words. Where the words drop below it (under 974 px), the photo
    # takes the page's width up to 480 px, as Home's does, so no empty strip is left beside it on a phone.
    col = 'style="flex: 1 1 200px; max-width: 260px; display: flex; flex-direction: column; gap: 14px">\n      <'
    photo = 'img src="josef-bw.jpg"' if PHOTO.exists() else 'div role="img" aria-label="Josef Stephens"'
    t = rep(t, "<div " + col + photo, '<div class="t96-photo" ' + col + photo)
    t = rep(t, "</head>", "<style>@media (max-width:973.98px){.t96-photo{max-width:480px!important}}</style>\n</head>")
    body = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    assert not re.search(r"\[[A-Z ,.]{6,}\]", body), "bracket placeholder left in mainframe.html"
    p.write_text(t, encoding="utf-8")


def fix_linkedin():
    for f in ("index.html", "local.html", "mainframe.html"):
        p = OUT / f
        t = p.read_text(encoding="utf-8")
        if LINKEDIN:
            t = rep(t, 'href="[LINKEDIN URL]"', f'href="{LINKEDIN}"')
        else:
            t, n = re.subn(r'\n\s*<a href="\[LINKEDIN URL\]"[^>]*>LinkedIn</a>', "", t)
            assert n == 1, f
        p.write_text(t, encoding="utf-8")


# T-23 L6 put work.html's closing call box at the end of studio.html too; T-57 (S1) took it off (Work has it).


# T-25 F5: the closing call box (work.html's, which add_closing_call() sets on studio.html,
# and case-reels.html's, the same box with its own words) read lopsided on wide screens:
# two equal columns, the buttons left in the right one, 120 to 140 px short of the edge.
# From 900 px the button row is exactly as wide as its buttons and ends on the box's
# right padding, so the space inside the box is the same on the left and the right.
# One rule, written here once into the three pages; phones keep their one column.
CALL_BOX_CSS = ('<style>@media (min-width:900px){section[aria-labelledby="next-h"],section[aria-labelledby="c7"]'
                '{grid-template-columns:minmax(0,1fr) auto!important}}</style>\n')
CALL_BOX_PAGES = {"work.html": "next-h"}   # T-57: the Studio's copy ("Yours could be next", S1) and case-reels (P1) are gone


def balance(f, t):
    h = CALL_BOX_PAGES[f]
    assert t.count(f'<section aria-labelledby="{h}"') == 1, f + ": expected one closing call box"
    assert CALL_BOX_CSS not in t
    return rep(t, "</head>", CALL_BOX_CSS + "</head>")


def balance_closing_call():
    for f in CALL_BOX_PAGES:
        p = OUT / f
        p.write_text(balance(f, p.read_text(encoding="utf-8")), encoding="utf-8")


def client(t):
    return t.replace("CLIENT_LONG", CLIENT_LONG).replace("CLIENT_SHORT", CLIENT_SHORT)


# T-64: add_zoom_work() is gone with Work's template; tools/studio.py writes work.html with the viewer in it.


def add_pages():
    for f in STUDIO_PAGES:
        src = HERE / f
        mark = re.search(r"<!-- studio\.py (\S+) (\S+) -->", src.read_text(encoding="utf-8")) if src.exists() else None
        assert mark and mark.group(2) == STUDIO.fingerprint(), \
            f"{f} is older than studio.json or shipped.json: run  cd tools && python3 studio.py ..  first"
    for f in ("comp3.html", "start.html", "briefing.html", "call.html", "shotlist.html", "captions.html", "receipt.html", "scaler.html", "checkup.html", "voicecheck.html", "ai-key.html", "sample-blueprint.html", "sample-blueprint-plumbing.html", "sample-blueprint-insurance.html", "sample-blueprint-bookkeeping.html", "sample-blueprint-winery.html", "sample-blueprint-rentals.html", "terms.html") + STUDIO_PAGES:   # T-47: the two samples   # T-67: the AI Key   # T-70: the Terms page   # T-75: the Sonoma County page   # T-77: it went (a stub now)
        text = client((HERE / f).read_text(encoding="utf-8"))
        if f in ("start.html", "briefing.html", "call.html"):
            text = rep(text, BOTCHECK.MARK, BOTCHECK.SCRIPT)   # T-103
        (OUT / f).write_text(text, encoding="utf-8")
    balance_closing_call()
    shutil.copy(PHOTO_OUTDOORS, OUT / "josef-outdoors.jpg")   # T-64: Local's photo
    if PHOTO.exists():
        shutil.copy(PHOTO, OUT / "josef.jpg")
        shutil.copy(PHOTO.with_name("josef-bw.jpg"), OUT / "josef-bw.jpg")
    shutil.copy(HERE / "assets" / "bird-league-then-now.jpg", OUT / "bird-league-then-now.jpg")
    # T-26: the Studio gallery's images, _build/assets/gallery/ to gallery/, byte for byte.
    (OUT / "gallery").mkdir(exist_ok=True)
    for jpg in sorted((HERE / "assets" / "gallery").glob("*.jpg")):
        shutil.copy(jpg, OUT / "gallery" / jpg.name)
    # T-88: the picture on Mainframe's "Would you sign it?" card (tools/signit_card.mjs)
    (OUT / "images").mkdir(exist_ok=True)
    shutil.copy(HERE / "assets" / "would-you-sign-it.jpg", OUT / "images" / "would-you-sign-it.jpg")
    # T-27: the ChuckleFits shelf's photos, _build/assets/shelf/ to images/shelf/, byte for byte.
    (OUT / "images" / "shelf").mkdir(parents=True, exist_ok=True)
    for jpg in sorted((HERE / "assets" / "shelf").glob("*.jpg")):
        shutil.copy(jpg, OUT / "images" / "shelf" / jpg.name)


def enhance_index():
    p = OUT / "index.html"
    t = p.read_text(encoding="utf-8")
    t = rep(t, '<span style="font-family: \'JetBrains Mono\', monospace; font-size: 12px; letter-spacing: 0.14em; text-transform: uppercase; color: #5D6576">Josef Stephens · Santa Rosa, California</span>',
            '<span style="display: flex; flex-wrap: wrap; align-items: center; gap: 10px 20px; font-size: 15px">'
            '<a href="work.html" style="color: #3A4252; text-decoration: none">The work</a>'
            '<a href="call.html" style="display: inline-flex; align-items: center; min-height: 44px; padding: 0 16px; border: 1px solid #12161F; color: #12161F; text-decoration: none; font-weight: 600">Free 15-min call</a></span>')
    # "How I work" on phones (T-18, Nov 13, 2026). The canvas gives each item the
    # padding and right-hand divider of a row of four. Under 700 px the items stack,
    # so they share one left edge and lose the divider. 700 px and up is the canvas,
    # untouched; the canvas file itself is not edited.
    t = rep(t, '<ol style="list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(260px, 100%), 1fr)); gap: 0; border-top: 1px solid #12161F">',
            '<ol class="rules" style="list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(260px, 100%), 1fr)); gap: 0; border-top: 1px solid #12161F">')
    t = rep(t, '.route:hover{transform:translateY(-4px)}\n',
            '.route:hover{transform:translateY(-4px)}\n'
            '@media (max-width:699px){.rules{grid-template-columns:1fr!important}.rules>li{padding:24px 0!important;border-right:0!important}}\n')
    # T-59 (NAV-1, Dec 1, 2026; Josef ruled it "Agreed"): no photo above the hero any more (T-57's small head crop,
    # assets/josef-home.jpg, is in retired/). The whole About photo, uncropped, sits in "How I work, on either side",
    # between its heading and the first promise, as wide as the text column up to 480px. It is josef.jpg, which the
    # pages already copy in (PHOTO above), 960 by 1200 and under 200 KB.
    # The heading's words come later (voice2.py); here it is the one h2 right before the list of promises.
    t = rep(t, '</h2>\n      <ol class="rules"',
            '</h2>\n'
            '      <img src="josef.jpg" alt="Josef Stephens" width="960" height="1200" loading="lazy" style="display: block; width: 100%; max-width: 480px; height: auto; border: 2px solid #12161F">\n'
            '      <ol class="rules"')
    p.write_text(t, encoding="utf-8")


# Free tools, findable from every page (T-02, Nov 10, 2026). The tool pages
# get their nav link and "More free tools" line from tools/chrome.py.
FREE_TOOLS = ("shotlist.html", "captions.html", "receipt.html", "scaler.html", "checkup.html", "voicecheck.html")   # T-35: the voice checker
# The tools other pages link to (T-20 F2): the checkup only once CHECKUP_URL is set in
# tools/checkup.py, read through chrome.py. checkup.html itself is always built.
LINKED_TOOLS = tuple(href for href, _ in CHROME.linked_tools())


def nav_pair(t, link_rx, ft):
    """Group a header's last link with a "Free tools" link placed before it."""
    rx = re.compile(link_rx, re.S)
    found = rx.findall(t)
    assert len(found) == 1, f"expected 1 of /{link_rx[:60]}/, found {len(found)}"
    return rx.sub(lambda m: '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:4px 22px">' + ft + m.group(0) + '</div>', t)


def reel_group(label, line, cards):
    """T-33 R20 (Nov 20, 2026): the reel engine's tools under the work page's label and line (read
    from there by tool_cards()). It sits beside the receipt on wide screens and under it on phones."""
    return f"""
      <div role="group" aria-labelledby="tools-reel" style="flex: 2 1 416px; min-width: 0; display: flex; flex-direction: column; gap: 12px">
        <p id="tools-reel" style="margin: 0; font-family: 'JetBrains Mono', monospace; font-size: 13px; letter-spacing: 0.04em; color: #3B4540">{label}</p>
        <p style="margin: -6px 0 0; font-size: 16px; color: #3B4540">{line}</p>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(200px, 100%), 1fr)); gap: 16px">{"".join(cards)}
        </div>
      </div>"""


def tool_cards():
    """The tool cards: each tool's name and link, read from the work page so the words always
    match it. T-30 (Nov 18, 2026): the description stays on the work page only; each card
    here names the tool and links to it."""
    work = (OUT / "work.html").read_text(encoding="utf-8")
    articles = re.findall(r'<article class="card" data-k="free[^"]*">.*?</article>', work, re.S)
    # T-33 R20 (Nov 20, 2026): the work page groups the reel engine's two tools under a small
    # label and a line; this section groups the same tools under the same words, read from there.
    grp = re.findall(r'<div class="cardgroup" role="group" aria-labelledby="reel-tools">\s*'
                     r'<p class="glabel" id="reel-tools">([^<]*)</p>\s*<p class="gline">([^<]*)</p>(.*?)\n    </div>\n', work, re.S)
    assert len(grp) == 1, "work page: the reel engine group"
    glabel, gline, ginner = grp[0]
    in_group = set(re.findall(r'<a class="go" href="([^"]+)">', ginner))
    cards, group = [], []
    for href in LINKED_TOOLS:
        m = [re.search(r'<h2>([^<]*)</h2>\s*<p>[^<]*</p>\s*<a class="go" href="' + re.escape(href) + r'">([^<]*)</a>', a)
             for a in articles]
        m = [x for x in m if x]
        assert len(m) == 1, "work page card for " + href
        h, go = m[0].groups()
        card = f"""
      <article style="display: flex; flex-direction: column; gap: 10px; padding: clamp(18px, 2vw, 24px); background: #FBF8F1; border: 1.5px solid #CFC6B2; border-radius: 2px">
        <h3 style="margin: 0; font-size: 20px; line-height: 1.25; font-weight: 700; color: #16201C">{h}</h3>
        <a href="{href}" style="margin-top: auto; display: inline-flex; align-items: center; min-height: 44px; font-weight: 700; color: #16201C; text-decoration: none">{go}</a>
      </article>"""
        if href in in_group:
            if not group:
                cards.append(None)   # the group stands where its first tool comes in the order
            group.append(card.replace("\n      ", "\n          "))
        else:
            cards.append(card)
    assert len(group) == len(in_group), "local tools: every tool in the work page's group is linked"
    # The receipt on the left and the reel engine's pair, under its label, on the right; one under
    # another on phones. A card outside the group stands at the bottom of a column as tall as the
    # group, so its top lines up with the group's and the three cards sit level.
    col = ('\n      <div style="flex: 1 1 200px; min-width: 0; display: flex; flex-direction: column; justify-content: flex-end">'
           '{}\n      </div>')
    return "".join(reel_group(glabel, gline, group) if c is None else col.format(c.replace("\n      ", "\n        "))
                   for c in cards)


def add_free_tools():
    light = "display:inline-flex;align-items:center;min-height:44px;color:#C9D2CB;text-decoration:none;font-size:15px"

    p = OUT / "index.html"
    t = p.read_text(encoding="utf-8")
    t = rep(t, '>The work</a><a href="call.html"',
            '>The work</a>'
            '<a href="work.html#free" style="color: #3A4252; text-decoration: none">Free tools</a><a href="call.html"')   # T-64: no Studio link
    p.write_text(t, encoding="utf-8")

    # T-64: work.html comes whole from tools/studio.py, which leaves a tool's card off while the tool isn't
    # linked (the checkup, T-20 F2), so off the local.html tools section too; its old header is gone.

    p = OUT / "local.html"
    t = p.read_text(encoding="utf-8")
    t = rep(t, '<a href="work.html">The work</a>', '<a href="work.html">The work</a>\n        <a href="work.html#free">Free tools</a>')   # T-64: no Studio link
    t = rep(t, '<section id="contact"', f"""<!-- ============ FREE TOOLS ============ -->
<section id="tools" aria-labelledby="tools-h" style="background: #F2EDE1">
  <div style="max-width: 1240px; margin: 0 auto; padding: clamp(56px, 7vw, 88px) clamp(16px, 4vw, 48px); display: flex; flex-direction: column; gap: clamp(22px, 3vw, 32px)">
    <h2 id="tools-h" style="margin: 0; {BIG}; font-size: clamp(40px, 4.8vw, 64px); line-height: 0.9; text-wrap: balance; color: #16201C">Free tools for your pile</h2>
    <div style="display: flex; flex-wrap: wrap; gap: 16px">{tool_cards()}
    </div>
  </div>
</section>

<section id="contact\"""")
    p.write_text(t, encoding="utf-8")

    # The three Mainframe pages (mainframe, briefing, comp3) keep their headers
    # without Studio and Free tools (T-16, Nov 12, 2026).
    for f, last, style in (("call.html", "See the work", light), ("start.html", "← Back to the Local Route", light)):
        p = OUT / f
        t = p.read_text(encoding="utf-8")
        t = nav_pair(t, r'<a href="[a-z]+\.html" style="' + re.escape(style) + r'">' + re.escape(last) + '</a>',
                      f'<a href="work.html#free" style="{style}">Free tools</a>')   # T-64: no Studio link
        p.write_text(t, encoding="utf-8")


# The phone header (T-18, Nov 13, 2026). Under 700 px, a header that shows links
# becomes one row: the site name and a "Menu" button that opens the same links and
# call button, in the same order, under it. 700 px and up is exactly as before.
# The script right after the header turns it on, so with scripts off the header
# stays as it always was. The Local Route and the three Mainframe pages keep theirs.
MENU_CSS = """<style>
.djm-btn{display:none}
@media (max-width:699px){
.djm{flex-wrap:wrap!important;row-gap:0!important;column-gap:0!important}
.djm .djm-btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 12px;margin-left:auto;font:inherit;font-size:16px;font-weight:600;cursor:pointer;background:transparent;color:inherit;border:1.5px solid currentColor;border-radius:2px}
.djm .djm-links{display:none!important}
.djm.open .djm-links{display:flex!important;flex-direction:column!important;align-items:stretch!important;gap:0!important;flex-basis:100%;padding:12px 0 4px}
.djm.open .djm-links>a{display:flex!important;align-items:center!important;min-height:48px!important;font-size:16px!important}
.djm.open .djm-links>a[href="call.html"]{justify-content:center!important;margin-top:8px}
}
</style>
"""
MENU_BTN = '<button type="button" class="djm-btn" aria-expanded="false" aria-controls="djm-links">Menu</button>'
MENU_JS = ("<script>(function(n){n.classList.add('djm');var b=n.querySelector('.djm-btn');"
           "function set(o){n.classList.toggle('open',o);b.setAttribute('aria-expanded',String(o))}"
           "b.addEventListener('click',function(){set(!n.classList.contains('open'))});"
           "n.addEventListener('keydown',function(e){if(e.key==='Escape'&&n.classList.contains('open')){set(false);b.focus()}})"
           "})(document.currentScript.previousElementSibling)</script>")
DARK_NAV = '<nav aria-label="Main" style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px;padding:26px 0">'
MENU_PAGES = ("index.html", "call.html", "start.html") + FREE_TOOLS + STUDIO_PAGES + ("sample-blueprint.html", "sample-blueprint-plumbing.html", "sample-blueprint-insurance.html", "sample-blueprint-bookkeeping.html", "sample-blueprint-winery.html", "sample-blueprint-rentals.html", "ai-key.html", "terms.html")   # T-77: the Sonoma County page went   # T-75: the Sonoma County page   # T-70: the Terms page (this is the old phone menu, which final.py swaps for the one bar; it is not in NAV_GROUPS)   # T-47; T-64: work.html is a STUDIO_PAGE; T-67: the AI Key (not a tool)


def add_phone_menu():
    for f in MENU_PAGES:
        p = OUT / f
        t = p.read_text(encoding="utf-8")
        t = rep(t, "</head>", MENU_CSS + "</head>")
        if f == "index.html":
            a = t.index("<!-- letterhead -->")
            head, rest = t[:a], t[a:]
            rest = rep(rest, '<div style="max-width: 1240px; margin: 0 auto; padding: 24px clamp(16px, 4vw, 48px); display: flex;',
                       '<div class="djm-bar" style="max-width: 1240px; margin: 0 auto; padding: 24px clamp(16px, 4vw, 48px); display: flex;')
            i = rest.index('<span style="display: flex; flex-wrap: wrap; align-items: center; gap: 10px 20px; font-size: 15px"><a href="work.html"')
            rest = rest[:i] + MENU_BTN + "\n    " + rest[i:].replace('<span style="display: flex; flex-wrap: wrap;', '<span class="djm-links" id="djm-links" style="display: flex; flex-wrap: wrap;', 1)
            j = rest.index("\n  <!-- hero -->")
            assert rest[:j].rstrip().endswith("</div>"), "index letterhead end"
            rest = rest[:j] + "\n  " + MENU_JS + rest[j:]
            t = head + rest
        else:
            t = phone_menu(f, t)
        p.write_text(t, encoding="utf-8")


def phone_menu(f, t):
    """The menu on a page with the dark nav (every menu page but index.html), after MENU_CSS."""
    assert t.count(DARK_NAV) == 1, "header nav in " + f
    a = t.index(DARK_NAV)
    end = t.index("</nav>", a)
    nav = t[a:end]
    logo_end = nav.index("</a>") + len("</a>")
    links = nav.index("<div ", logo_end)
    nav = (nav[:logo_end] + "\n      " + MENU_BTN + nav[logo_end:links]
           + '<div class="djm-links" id="djm-links" ' + nav[links + len("<div "):])
    return t[:a] + nav + "</nav>" + MENU_JS + t[end + len("</nav>"):]


# No word alone on a line (T-20 F5): the same rules tools/chrome.py gives the pages it
# writes, once on each pipeline page, 404 included.
WRAP_PAGES = ("index.html", "local.html", "mainframe.html", "comp3.html", "start.html", "briefing.html",
              "call.html", "404.html")   # T-64: work.html gets the rules from tools/chrome.py


def add_wrap():
    for f in WRAP_PAGES:
        p = OUT / f
        t = p.read_text(encoding="utf-8")
        assert CHROME.WRAP_CSS not in t, "wrap rules already in " + f
        t = rep(t, "</head>", "<style>" + CHROME.WRAP_CSS + "</style>\n</head>")
        p.write_text(t, encoding="utf-8")
    for f in WRAP_PAGES + TOOL_PAGES:
        assert (OUT / f).read_text(encoding="utf-8").count(CHROME.WRAP_CSS) == 1, "wrap rules in " + f


# Mainframe layout (T-20 F6, Nov 15, 2026). Layout only; the canvas file is untouched.
MF_CSS = """<style>
.t20-exa{white-space:nowrap}
.t20-code{white-space:pre-wrap!important;overflow-wrap:break-word;overflow-x:visible!important}
.t20-voices{align-items:start!important}
#s5>div{padding-top:0!important}
.t20-steps>li>p:last-child{line-height:1.6}
@media (min-width:641px){.t20-steps>li>p:last-child{min-height:calc(3.2em + 15px)}}
@media (max-width:640px){
.t20-stats,.t20-steps{grid-template-columns:minmax(0,1fr)!important}
.t20-stats>div{padding:24px 0!important;border-right:0!important}
.t20-stats>div+div{border-top:1px solid #CFC8B8}
.t20-steps>li{padding:28px 0 30px!important;border-right:0!important}
.t20-steps>li+li{border-top:1px solid #2A3140}
}
@media (max-width:399px){.t20-read{grid-template-columns:1fr!important}}
</style>
"""


def layout_mainframe():
    p = OUT / "mainframe.html"
    t = p.read_text(encoding="utf-8")
    t = rep(t, "</head>", MF_CSS + "</head>")
    # Phones: the stats and the four steps share one left edge, with whole dividers.
    t = rep(t, '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr)); gap: 0; border-top: 1px solid #12161F; border-bottom: 1px solid #12161F">',
            '<div class="t20-stats" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr)); gap: 0; border-top: 1px solid #12161F; border-bottom: 1px solid #12161F">')
    # Wide: every step's divider and price line sit level (each price line holds two lines).
    t = rep(t, '<ol style="list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(270px, 100%), 1fr)); gap: 0; border-top: 1px solid #3A4252">',
            '<ol class="t20-steps" style="list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(270px, 100%), 1fr)); gap: 0; border-top: 1px solid #3A4252">')
    # Exhibit A: long code lines wrap inside the box; the label stays on one line;
    # under 400 px the two reading buttons stack, so each label fits on one line.
    t = rep(t, 'overflow-x: auto; white-space: pre">', 'overflow-x: auto; white-space: pre" class="t20-code">')
    t = rep(t, '<strong style="font-weight: 700">EXHIBIT A</strong>', '<strong class="t20-exa" style="font-weight: 700">EXHIBIT A</strong>')
    t = rep(t, '<div role="group" aria-label="Reading of APR-RATE" style="', '<div role="group" aria-label="Reading of APR-RATE" class="t20-read" style="')
    # The text beside the heading in the third section sits at the top, not the bottom.
    t = rep(t, 'minmax(min(440px, 100%), 1fr)); gap: 24px 64px; align-items: end">',
            'minmax(min(440px, 100%), 1fr)); gap: 24px 64px; align-items: end" class="t20-voices">')
    # One <main> around the page's content (T-20 F9): from the hero to the footer.
    t = rep(t, "<!-- ======= HERO ======= -->", "<main>\n<!-- ======= HERO ======= -->")
    t = rep(t, '<footer style="background: #12161F; color: #9AA3B5">', '</main>\n\n<footer style="background: #12161F; color: #9AA3B5">')
    p.write_text(t, encoding="utf-8")


# T-33 R4 (Nov 20, 2026): the hero card lost the line above its rows (voice2.py), so its rows
# are the card's second block: the two .tear rules below find them there. Its labels are longer
# now and wrap beside the value on wider screens, so there the dotted leader keeps at least 24px
# instead of shrinking to nothing (on phones the label takes its own line, as before).
# T-46 3g (Nov 23, 2026): the Blueprint heading is no longer held on one line at 420 px and under, so "$1,500" can
# wrap after "The Blueprint ·" (final.py leaves a normal space after the dot there); its size rule stays.
# Local Route and Home layout (T-20 F8, Nov 15, 2026). Layout only. On wide screens the
# Results and FAQ headings sit above their content, so no tall empty column is left beside it.
LOCAL_T20_CSS = """<style>
@media (max-width:420px){
.tear>div:first-child{flex-direction:column;align-items:flex-start!important;gap:2px!important}
.tear>div:nth-child(2)>div{flex-wrap:wrap;row-gap:0!important}
.tear>div:nth-child(2)>div>span:first-child{flex:1 0 100%}
#rc-rows>div{grid-template-columns:minmax(0,1fr)!important;gap:4px!important}
#rc-rows>div>strong{text-align:left!important}
[aria-label="Receipts"]>button{flex:1 1 auto}
#blueprint{padding-right:0!important}
#blueprint h3{font-size:min(38px,10.6vw)!important}
}
@media (min-width:421px){.tear>div:nth-child(2)>div>span:nth-child(2){min-width:24px}}
@media (min-width:900px){
#proof>div,#faq>div{grid-template-columns:minmax(0,1fr)!important;gap:clamp(28px,3vw,40px)!important}
#proof>div>:last-child,#faq>div>:last-child{width:100%;max-width:860px}
}
</style>
"""
# T-59 (NAV-1, Dec 1, 2026): the two rules for the old letterhead's phone menu (.djm-bar) went with it; the one
# menu's CSS is in tools/chrome.py.
INDEX_T20_CSS = """<style>
.route span[style*="min-height: 52px"]{text-align:center;justify-content:center}
</style>
"""


def layout_local_index():
    p = OUT / "local.html"
    t = p.read_text(encoding="utf-8")
    t = rep(t, "</head>", LOCAL_T20_CSS + "</head>")
    t = rep(t, "<!-- ============ HERO (night) ============ -->", "<main>\n<!-- ============ HERO (night) ============ -->")
    t = rep(t, '<footer style="background: #0A1411; color: #93A39A">', '</main>\n\n<footer style="background: #0A1411; color: #93A39A">')
    p.write_text(t, encoding="utf-8")
    p = OUT / "index.html"
    t = p.read_text(encoding="utf-8")
    t = rep(t, "</head>", INDEX_T20_CSS + "</head>")
    p.write_text(t, encoding="utf-8")


# Walk fixes 02 (T-21, Nov 16, 2026). Layout and line breaking only: no word changes.
# G3, Mainframe:
#  - Exhibit A's code breaks only at spaces. Each token (WS-MONTHLY-RATE, S9(2)V9(5),
#    COMP-3.) is one no-wrap piece; an operator stays with its operand ("ROUNDED =",
#    "/ 12", "* WS-MONTHLY-RATE"), so neither a name nor an "=" is ever split or alone.
#    Each line is its own block, so a wrapped line continues 2 characters in from where
#    that line starts (a cascade, never level with the next real line). The text, spaces and newlines are exactly as before.
#  - Exhibits B to D under 420 px: label above value, so no label breaks with one word
#    alone ("Translations affected" at 390) and no field name splits; labels balance.
#  - The four steps at 641 px and up share their rows (subgrid), so the body text starts
#    at the same height in all four, eyebrow line or not.
#  - The band about both readings: the right-hand paragraph sits at the top, level with
#    the big line (like T-20's fix in section 3).
MF_T21_CSS = """<style>
.t21-ln{display:block}
.t21-tk{white-space:nowrap}
@media (max-width:419px){
#xb-rows>div{grid-template-columns:minmax(0,1fr)!important;gap:2px!important}
#xb-rows>div>strong{text-align:left!important}
}
#xb-rows>div>span{text-wrap:balance}
@media (min-width:641px){
.t20-steps>li{display:grid!important;grid-row:span 5;grid-template-rows:subgrid;row-gap:12px;align-content:start}
.t20-steps>li>p:nth-last-child(2){grid-row:4}
.t20-steps>li>p:last-child{grid-row:5}
}
.t21-thesis{align-items:start!important}
</style>
"""
OPERATORS = ("=", "/", "*", "+", "-")


def code_lines(code):
    """Exhibit A's code, each line a block of no-wrap tokens; same characters exactly."""
    out = []
    for line in code.split("\n"):
        lead = len(line) - len(line.lstrip(" "))
        parts = re.split(r"( +)", line[lead:])           # tokens and the runs of spaces between
        words, gaps = parts[0::2], parts[1::2]
        groups, i = [], 0                                  # [text, the spaces after it]
        while i < len(words):
            w = words[i]
            if not w:
                i += 1
            elif w in OPERATORS and i == len(words) - 1 and groups:   # "ROUNDED =" at a line end
                groups[-1] = [groups[-1][0] + groups[-1][1] + w, ""]
                i += 1
            elif w in OPERATORS and i + 1 < len(words):                # "/ 12", "* WS-MONTHLY-RATE"
                groups.append([w + gaps[i] + words[i + 1], gaps[i + 1] if i + 1 < len(gaps) else ""])
                i += 2
            else:
                groups.append([w, gaps[i] if i < len(gaps) else ""])
                i += 1
        body = "".join(f'<span class="t21-tk">{g}</span>{gap}' for g, gap in groups)
        pad = lead + 2
        out.append(f'<span class="t21-ln" style="padding-left:{pad}ch;text-indent:-{pad}ch">{" " * lead}{body}\n</span>')
    out[-1] = out[-1][:-len("\n</span>")] + "</span>"     # the last line had no newline
    return "".join(out)


def layout_mainframe_t21():
    p = OUT / "mainframe.html"
    t = p.read_text(encoding="utf-8")
    t = rep(t, "</head>", MF_T21_CSS + "</head>")
    m = re.findall(r'(<pre [^>]*class="t20-code">)(.*?)(</pre>)', t, re.S)
    assert len(m) == 1, "Exhibit A code block"
    head, code, tail = m[0]
    new = code_lines(code)
    assert re.sub(r"<[^>]+>", "", new) == code, "Exhibit A's code text changed"
    t = rep(t, head + code + tail, head + new + tail)
    t = rep(t, 'grid-template-columns: repeat(auto-fit, minmax(min(420px, 100%), 1fr)); gap: 24px 64px; align-items: center">\n    <p style="margin: 0; font-family: \'Newsreader\'',
            'grid-template-columns: repeat(auto-fit, minmax(min(420px, 100%), 1fr)); gap: 24px 64px; align-items: center" class="t21-thesis">\n    <p style="margin: 0; font-family: \'Newsreader\'')
    p.write_text(t, encoding="utf-8")


# G5 and G6, Local Route:
#  - 900 px and up: the Results card fills the section's width (T-20 held it to 860 px);
#    its note keeps a 72ch measure (by padding, so its dashed rule still spans the card).
#  - 1200 px and up: the FAQ lays its questions out in two columns, so the section fills
#    its width; each answer keeps its 62ch measure. Narrower, one column as before.
#  - 700 px and up: the reply-status dot hangs left of the text, so the line shares the
#    left edge of the buttons above it.
#    Narrower, the dot stays beside its text instead of sitting alone on a line above it.
#    T-23 L3: narrower than 700 px the phone gutter (16 px) has no room for the dot to hang,
#    and beside the text it pushed the words 19 px in from the buttons (an empty slot half
#    the time, as it blinks). So there the dot is not shown and the words share the
#    buttons' left edge at every width. The words still say which state it is.
#  - Up to 699 px: "How it works" reads as one line through all three steps: a vertical
#    rule from the first dot to the last, each dot on it, every step the same.
#  - Up to 529 px: the "Start here" tiles size to their words (no 104 px floor); the grid
#    still gives tiles in one row the same height.
#  - Up to 699 px the three step headings share the size that keeps "THE BLUEPRINT · $1,500"
#    on one line beside the rule; the cards' price lines step down from 14 to 13 px
#    (12.5 px under 360), so a line joined by " · " breaks in fewer, fuller lines. (T-33 R9: every
#    offer in #engines, so "Something else", which has no data-card, has the same price line.)
#  - Under 360 px the drop-in line "ONCE A MONTH · SANTA ROSA · FREE" sets its letters a touch
#    closer, so it holds on one line instead of splitting the place name.
#  - The free tools cards (G4): the last row's cards stretch to fill it, four tools or five,
#    as on the work page (the 200 px columns left a gap at 768 and 1024 px).
LOCAL_T21_CSS = """<style>
@media (min-width:900px){#proof>div>:last-child{max-width:none}#rc-note,#rc-src-foot{padding-right:max(0px,calc(100% - 72ch))}}
@media (min-width:1200px){
#faq>div>:last-child{max-width:none;display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:clamp(40px,4vw,64px);align-items:stretch}
}
#contact p:has(>#sr-dot){flex-wrap:nowrap!important}
#sr-dot{flex:none}
@media (min-width:700px){
#contact p:has(>#sr-dot){position:relative}
#sr-dot{position:absolute;left:-19px;top:50%;margin-top:-4.5px}
}
@media (max-width:699px){#sr-dot{display:none}}
@media (max-width:699px){
#route ol{grid-template-columns:minmax(0,1fr)!important;border-top:0!important}
#route ol>li{padding:0 0 34px 34px!important}
#route ol>li:last-child{padding-bottom:0!important}
#route ol>li>span[aria-hidden="true"]:first-child{top:-2px!important;left:0!important}
#route ol>li:not(:last-child)::before{content:"";position:absolute;left:9.5px;top:9px;bottom:-9px;width:3px;background:#16201C}
#route ol>li h3{font-size:min(38px,calc(10.6vw - 3.4px))!important}
}
@media (max-width:529px){[data-pick]{min-height:0!important}}
#engines article>p:last-child{font-size:13px!important}
@media (max-width:359px){#engines article>p:last-child{font-size:12.5px!important}}
@media (max-width:359px){#dropin span[style*="letter-spacing: 0.1em"]{letter-spacing:.06em!important}}
#tools>div>div{display:flex!important;flex-wrap:wrap}
#tools>div>div>article{flex:1 1 min(200px,100%);min-width:0}
</style>
"""


def layout_local_t21():
    p = OUT / "local.html"
    t = p.read_text(encoding="utf-8")
    t = rep(t, "</head>", LOCAL_T21_CSS + "</head>")
    p.write_text(t, encoding="utf-8")

# Landmarks on Home and 404 (T-20 F9): the letterhead is the page's header, and Home
# gets one <main> around its content, so no visible text sits outside a landmark.
def add_landmarks():
    p = OUT / "index.html"
    t = p.read_text(encoding="utf-8")
    a = t.index('<div class="djm-bar"')
    b = t.index("<script>(function(n){n.classList.add('djm')", a)
    bar = t[a:b]
    k = bar.rindex("</div>")
    t = t[:a] + "<header" + bar[len("<div"):k] + "</header>" + bar[k + len("</div>"):] + t[b:]
    t = rep(t, "\n  <!-- hero -->", "\n  <main>\n  <!-- hero -->")
    t = rep(t, "\n  <footer ", "\n  </main>\n  <footer ")
    p.write_text(t, encoding="utf-8")
    p = OUT / "404.html"
    t = p.read_text(encoding="utf-8")
    t = rep(t, '<div style="width: 100%; max-width: 1240px; margin: 0 auto; padding: 24px', '<header style="width: 100%; max-width: 1240px; margin: 0 auto; padding: 24px')
    t = rep(t, "  </div>\n  <main ", "  </header>\n  <main ")
    p.write_text(t, encoding="utf-8")
    for f in ("index.html", "local.html", "mainframe.html", "404.html"):
        assert (OUT / f).read_text(encoding="utf-8").count("<main") == 1, "one <main> in " + f



# Contrast (T-20 F9, Nov 15, 2026). Each pair axe flagged gets the smallest darkening of
# its text that reaches 4.5:1; no background changes.
#  - Dark text on the orange (#E8592B) buttons, chips and selection: #0E1B17 becomes
#    #0E1A17, on every page and in every rule where the orange carries that text.
#  - The grey on the cream panels of local.html: #6B716A becomes #676D66.
ORANGE_TEXT = re.compile(r'(background: ?#E8592B;(?:[^"{}]*?[;\s])?color: ?)#0E1B17')


def contrast(t):
    return ORANGE_TEXT.subn(lambda m: m.group(1) + "#0E1A17", t)


def fix_contrast():
    hit = []
    for p in sorted(OUT.glob("*.html")):
        t = p.read_text(encoding="utf-8")
        t2, n = contrast(t)
        if n:
            hit.append(f"{p.name} ({n})")
            p.write_text(t2, encoding="utf-8")
        assert not ORANGE_TEXT.search(t2), "orange pair left in " + p.name
    p = OUT / "local.html"
    t = p.read_text(encoding="utf-8")
    assert t.count("#6B716A") > 0, "local.html grey"
    p.write_text(t.replace("#6B716A", "#676D66"), encoding="utf-8")
    print("contrast: orange buttons on " + ", ".join(hit))


def hello(t):
    # The site's public address is hello@, which forwards to Josef's Gmail.
    # T-66 (Dec 7, 2026): the sources carry hello@ now; this keeps any personal address off the pages.
    assert "@gmail" not in t, "a personal email address in a page"
    return t


def use_hello():
    for p in OUT.glob("*.html"):
        p.write_text(hello(p.read_text(encoding="utf-8")), encoding="utf-8")


# Share cards (T-01, Nov 9, 2026). tools/og.py draws them into assets/og/;
# the tool pages get their tags from tools/chrome.py.
OG_PAGES = ("index.html", "local.html", "mainframe.html", "comp3.html", "start.html", "briefing.html",
            "call.html")   # T-64: work.html gets its tags from tools/chrome.py
TOOL_PAGES = ("shotlist.html", "captions.html", "receipt.html", "scaler.html", "checkup.html", "voicecheck.html", "ai-key.html", "sample-blueprint.html", "sample-blueprint-plumbing.html", "sample-blueprint-insurance.html", "sample-blueprint-bookkeeping.html", "sample-blueprint-winery.html", "sample-blueprint-rentals.html", "terms.html") + STUDIO_PAGES   # T-77: the Sonoma County page went   # T-75   # T-70: the Terms page   # T-67: the AI Key is not a tool, but its tags come from chrome.py too   # T-47: the samples get their tags from chrome.py too   # tags from tools/chrome.py


def add_og():
    og_dir = OUT / "og"
    og_dir.mkdir(exist_ok=True)
    for png in (HERE / "assets" / "og").glob("*.png"):
        shutil.copy(png, og_dir / png.name)
    for f in OG_PAGES:
        p = OUT / f
        t = p.read_text(encoding="utf-8")
        name = f[:-len(".html")]
        assert (og_dir / f"{name}.png").exists(), "no share card for " + f + ": run tools/og.py"
        tags = (f'\n<meta property="og:image" content="https://dragomansjourney.com/og/{name}.png">'
                '\n<meta property="og:image:width" content="1200">'
                '\n<meta property="og:image:height" content="630">'
                '\n<meta name="twitter:card" content="summary_large_image">')
        m = re.findall(r'<meta property="og:url" content="[^"]*">', t)
        assert len(m) == 1, "og:url in " + f
        t = t.replace(m[0], m[0] + tags)
        p.write_text(t, encoding="utf-8")
    for f in OG_PAGES + TOOL_PAGES:
        t = (OUT / f).read_text(encoding="utf-8")
        assert t.count('property="og:image"') == 1, "og:image count in " + f
        assert (og_dir / (f[:-len(".html")] + ".png")).exists(), "no share card for " + f


def studio_steps(f, t):
    """T-42 (Nov 22, 2026), for tools/board.py: what the run below does to one Studio page (f is
    "studio.html" or a "studio-<id>.html"), in the same order, from the page tools/studio.py
    wrote to the page this script leaves in out/. No other step touches these pages; a new step
    that does must be added here too (README step 4d says so)."""
    assert f in STUDIO_PAGES, f
    t = client(t)                                                 # add_pages()
    if f in CALL_BOX_PAGES:                                       # add_pages(): balance_closing_call() (T-64: work.html)
        t = balance(f, t)
    t = phone_menu(f, rep(t, "</head>", MENU_CSS + "</head>"))     # add_phone_menu()
    assert t.count(CHROME.WRAP_CSS) == 1, "wrap rules in " + f    # add_wrap()
    t = contrast(t)[0]                                            # fix_contrast()
    assert not ORANGE_TEXT.search(t), "orange pair left in " + f
    t = hello(t)                                                  # use_hello()
    assert t.count('property="og:image"') == 1, "og:image count in " + f   # add_og()
    assert (HERE / "assets" / "og" / (f[:-len(".html")] + ".png")).exists(), "no share card for " + f
    assert "—" not in t, "em dash in " + f
    return t


if __name__ == "__main__":
    fix_linkedin()
    enhance_local()
    enhance_mainframe()
    add_pages()
    enhance_index()
    add_free_tools()
    add_phone_menu()
    layout_mainframe()
    layout_local_index()
    layout_mainframe_t21()
    layout_local_t21()
    add_landmarks()
    add_wrap()
    fix_contrast()
    use_hello()
    add_og()
    for f in ("index.html", "local.html", "mainframe.html", "comp3.html", "start.html", "briefing.html", "work.html", "call.html", "shotlist.html", "captions.html", "receipt.html", "scaler.html", "checkup.html", "voicecheck.html", "ai-key.html", "sample-blueprint.html", "sample-blueprint-plumbing.html", "sample-blueprint-insurance.html", "sample-blueprint-bookkeeping.html", "sample-blueprint-winery.html", "sample-blueprint-rentals.html", "terms.html") + STUDIO_PAGES:   # T-67   # T-70   # T-75   # T-77: the Sonoma County page went
        assert "—" not in (OUT / f).read_text(encoding="utf-8"), "em dash in " + f
    print("enhanced")
