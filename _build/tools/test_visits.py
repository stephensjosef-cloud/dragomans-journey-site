"""T-73 (TRACK-1, Dec 12, 2026): checks the visits switch without a browser. Run from _build/:
python3 tools/test_visits.py  (needs Node for dump.js, as the build does; no network)

- visits.src.js: at most 8,000 bytes, no cookie, storage only in localStorage "dj-id" and "dj-skip" and
  sessionStorage "dj-v", never an input's value, the clipboard or the hash beyond the two switches;
- the switch as committed: VISITS_URL empty, and no page at the repo root (or in out/ and out-themed/, when built)
  loads the script or has a data-t; the root's visits.js is visits.src.js;
- the guards: VISITS_URL must be https, and can't be set with CF_BEACON_TOKEN;
- two scratch builds (README steps 2 to 6c) in a temporary copy, off and on: off has no script and no data-t; on has
  exactly one script just before </body> on every page but NO_VISITS, none on those, unique data-t ids, none inside
  a script, W2 once on Local's answer and once in its FAQPage data, and with the ids, the script and W2 taken out,
  each page is the off build's byte for byte; board.py build gives the same work.html as the full on build.
"""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent.parent      # _build/
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tools"))
import final  # noqa: E402

ok = bad = 0


def check(name, cond, detail=""):
    global ok, bad
    if cond:
        ok += 1
        print("ok  ", name)
    else:
        bad += 1
        print("FAIL", name, detail)


# ---------------- the script ----------------
src = (HERE / "visits.src.js").read_text(encoding="utf-8")
code = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
code = "\n".join(ln for ln in code.splitlines() if not ln.lstrip().startswith("//"))
check("visits.src.js is at most 8,000 bytes (%d)" % len(src.encode()), len(src.encode()) <= 8000)
check("visits.src.js never names a cookie", "cookie" not in src.lower())
keys = re.findall(r"""\b(ls|ss)\.(?:getItem|setItem|removeItem)\('([^']*)'""", code)
check("its storage keys are localStorage dj-id and dj-skip and sessionStorage dj-v only",
      set(keys) == {("ls", "dj-id"), ("ls", "dj-skip"), ("ss", "dj-v")}, keys)
check("it reaches storage only through ls (localStorage) and ss (sessionStorage)",
      re.findall(r"\b\w+Storage\b", code) == ["localStorage", "sessionStorage"]
      and not re.search(r"indexedDB|caches\.|openDatabase|\.cookie", code))
check("it never reads a value, text, the clipboard or the selection",
      not re.search(r"\.value\b|innerText|textContent|innerHTML|clipboard|getSelection|contenteditable", code))
check("it reads location.hash only to compare it with the two switches",
      re.findall(r"L\.hash[^;?]*", code) == ["L.hash==='#dj-skip-me'", "L.hash==='#dj-count-me'"]
      and "location.href" not in code and "L.href" in code and code.count("L.href") == 1
      and "new URL(href,L.href)" in code)
check("it sends only by sendBeacon or fetch to the address on its own script tag",
      code.count("sendBeacon(") == 1 and code.count("fetch(") == 1 and "XMLHttpRequest" not in code
      and "getAttribute('data-u')" in code)

# ---------------- the switch as committed ----------------
check("VISITS_URL is empty in final.py (off until Josef deploys)", final.VISITS_URL == "")
check("CF_BEACON_TOKEN is empty (T-12 retired)", final.CF_BEACON_TOKEN == "")
for folder in (ROOT, HERE / "out", HERE / "out-themed"):
    if not folder.exists():
        continue
    pages = sorted(folder.glob("*.html"))
    hits = [p.name for p in pages if 'src="/visits.js"' in p.read_text(encoding="utf-8")
            or " data-t=" in p.read_text(encoding="utf-8")]
    if pages:
        check("%s: no page loads the visits script or has a data-t (%d pages)" % (folder.name or "root", len(pages)),
              not hits, hits)
    if (folder / "visits.js").exists() or folder == ROOT:
        check("%s: visits.js is visits.src.js" % (folder.name if folder != ROOT else "root"),
              (folder / "visits.js").exists() and (folder / "visits.js").read_bytes() == (HERE / "visits.src.js").read_bytes())

# ---------------- the guards ----------------
saved = (final.VISITS_URL, final.CF_BEACON_TOKEN)
final.VISITS_URL, final.CF_BEACON_TOKEN = "https://dj-visits.example.workers.dev/", "abc123"
check("VISITS_URL with CF_BEACON_TOKEN stops the build", "both set" in (final.visits_problem() or ""))
for bad_url in ("http://dj-visits.example.workers.dev/", "dj-visits.example.workers.dev", "https://x.dev/\"><script>",
                "javascript:alert(1)", "https://"):
    final.VISITS_URL, final.CF_BEACON_TOKEN = bad_url, ""
    check("VISITS_URL %r stops the build" % bad_url, "https" in (final.visits_problem() or ""))
final.VISITS_URL = "https://dj-visits.example.workers.dev/"
check("an https workers.dev address is fine", final.visits_problem() is None)
try:
    final.visits_page("x.html", "<body></body>")
    check("visits_page runs on a page with one </body>", True)
except SystemExit:
    check("visits_page runs on a page with one </body>", False)
try:
    final.visits_page("x.html", "<p></p>")
    check("visits_page stops on a page with no </body>", False)
except SystemExit:
    check("visits_page stops on a page with no </body>", True)
t = final.visits_page("x.html", '<a href="call.html">A</a><a href="call.html#c">B</a><button>Go now</button>'
                      '<button id="Send">S</button><a href="tel:+1">T</a><a href="mailto:a@b">M</a>'
                      '<a href="https://www.github.com/x">G</a><a href="#top">Top</a><a href="/">H</a>'
                      '<button aria-label="Close"><svg></svg></button><br/><a href="x" />'
                      '<script>var s=\'<a href="call.html">\'</script><textarea><button>no</button></textarea>'
                      '<!-- <a href="call.html"> --></body>')
ids = re.findall(r'data-t="([^"]*)"', t)
check("ids: page, then id, link or words; -2 on repeats; nothing in a script, textarea or comment",
      ids == ["x:call", "x:call-2", "x:go-now", "x:send", "x:tel", "x:mail", "x:github-com", "x:top", "x:index",
              "x:close", "x:x"], ids)
check("the script goes just before </body>, once",
      t.endswith('<script defer src="/visits.js" data-u="https://dj-visits.example.workers.dev/"></script></body>'))
long = final.visits_page("sample-blueprint.html", "<button>" + "word " * 30 + "</button><button>" + "word " * 30 + "</button></body>")
check("an id stays within 64 characters, its repeat too",
      all(len(i) <= 64 for i in re.findall(r'data-t="([^"]*)"', long)) and len(set(re.findall(r'data-t="([^"]*)"', long))) == 2)
check("NO_VISITS pages are left alone", final.visits_page("studio.html", "<a href=x>y</a></body>") == "<a href=x>y</a></body>")
final.VISITS_URL, final.CF_BEACON_TOKEN = saved


# ---------------- two scratch builds ----------------
def build(folder, url):
    b = folder / "_build"
    if url:
        f = b / "final.py"
        s = f.read_text(encoding="utf-8")
        f.write_text(s.replace('\nVISITS_URL = ""\n', '\nVISITS_URL = "%s"\n' % url, 1), encoding="utf-8")
    run = lambda args, cwd: subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    for tool in ("shotlist", "captions", "receipt", "scaler", "voicecheck", "checkup", "aikey", "studio", "samples", "terms"):
        r = run([sys.executable, tool + ".py", ".."], b / "tools")
        if r.returncode:
            return "%s.py: %s" % (tool, r.stdout[-400:] + r.stderr[-400:])
    steps = [["node", "dump.js", "canvas", "vals.json"], [sys.executable, "build.py", "canvas", "out", "vals.json"]]
    steps += [[sys.executable, s + ".py", "out"] for s in ("enhance", "plain", "intent", "voice2", "final")]
    steps += [[sys.executable, "theme.py", "out", "out-themed"]]
    for st in steps:
        r = run(st, b)
        if r.returncode:
            return "%s: %s" % (" ".join(st), r.stdout[-600:] + r.stderr[-600:])
    return None


def copy(to):
    skip = shutil.ignore_patterns("out", "out-themed", "review", "node_modules", "__pycache__", "vals.json")
    shutil.copytree(HERE, to / "_build", ignore=skip)
    for p in ROOT.glob("*.html"):
        shutil.copy2(p, to / p.name)


URL = "https://dj-visits.example.workers.dev/"
with tempfile.TemporaryDirectory() as tmp:
    off, on = pathlib.Path(tmp) / "off", pathlib.Path(tmp) / "on"
    copy(off)
    copy(on)
    e1, e2 = build(off, ""), build(on, URL)
    check("the off build runs", e1 is None, e1)
    check("the on build runs", e2 is None, e2)
    if e1 is None and e2 is None:
        A, B = off / "_build" / "out-themed", on / "_build" / "out-themed"
        names = sorted(p.name for p in A.glob("*.html"))
        check("both builds have the same pages", names == sorted(p.name for p in B.glob("*.html")))
        check("both builds ship visits.js", (A / "visits.js").exists() and (B / "visits.js").exists())
        off_hits = [n for n in names if " data-t=" in (A / n).read_text(encoding="utf-8")
                    or "visits.js" in (A / n).read_text(encoding="utf-8")]
        check("off: no page has a visits script or a data-t", not off_hits, off_hits)
        tag = final.VISITS_TAG % URL
        for n in names:
            a, b = (A / n).read_text(encoding="utf-8"), (B / n).read_text(encoding="utf-8")
            if n in final.NO_VISITS:
                check("on, %s: left alone (a forwarding stub)" % n, a == b)
                continue
            check("on, %s: one visits script, just before </body>" % n, b.count('src="/visits.js"') == 1 and tag + "</body>" in b)
            ids = re.findall(r' data-t="([^"]*)"', b)
            check("on, %s: %d data-t ids, each unique, [a-z0-9-] after the page, at most 64" % (n, len(ids)),
                  ids and len(ids) == len(set(ids)) and all(re.fullmatch(n[:-5] + r":[a-z0-9-]+", i) and len(i) <= 64 for i in ids))
            raw = "".join(m.group(0) for m in re.finditer(r"<(script|style|textarea|template)\b.*?</\1\s*>", b, re.S | re.I))
            check("on, %s: no data-t inside a script, style, textarea or template" % n, "data-t=" not in raw)
            back = re.sub(r' data-t="[^"]*"', "", b).replace(tag, "")
            if n == "local.html":
                check("on, local.html: W2 once in the answer, once in the FAQPage data",
                      final.visible(b).count(final.VISITS_LINE) == 1 and b.count(final.VISITS_LINE) == 2)
                data = [json.loads(m) for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', b, re.S)]
                faq = json.dumps(data)
                check("on, local.html: the FAQPage answer carries W2", faq.count(final.VISITS_LINE) == 1)
                back = back.replace(" " + final.VISITS_LINE, "")
            else:
                check("on, %s: no W2" % n, final.VISITS_LINE not in b)
            check("on, %s: with the ids, the script and W2 out, the off page byte for byte" % n, back == a)
        # board.py's Work page, in the on copy, against the full on build's.
        r = subprocess.run([sys.executable, "tools/board.py", "build"], cwd=on / "_build", capture_output=True, text=True)
        check("on: board.py build runs", r.returncode == 0, r.stdout[-400:] + r.stderr[-400:])
        check("on: board.py build gives the full build's work.html",
              (on / "work.html").read_bytes() == (B / "work.html").read_bytes())

print("%d/%d passed" % (ok, ok + bad))
sys.exit(1 if bad else 0)
