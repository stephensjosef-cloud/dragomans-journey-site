#!/usr/bin/env python3
"""T-42's checks for the build log's filter and the voice checker's list rule (Nov 22, 2026).

    python3 tools/test_board.py          (from _build/; needs git and node)

1. tools/board_guard.py on the cases T-42 names: each of the 16 approved catch-up lines,
   read from T-42's own commit in their T-42 words, PASS (on its own date, against
   shipped.json as it was before T-42 added them), and every bad case FAIL. The deny file
   is written to a temp folder outside the repository; its one word is made up.
2. The rewordings (T-54): T-43 reworded 8 approved lines on Nov 23 (6 from before T-42,
   2 of T-42's 16), so today's shipped.json no longer holds T-42's words for them. They are
   found as the entries in today's shipped.json that aren't in T-42's: there must be 8, and
   each must PASS on its own date against today's shipped.json with only itself taken out.
   Since T-60b (Dec 1, 2026) rewordings are counted only among lines dated on or before the newest
   date in T-42's file; every later line is an addition (a nightly line) and must PASS the same way.
   T-61 (Dec 2, 2026): 2026-11-23 is a catch-up day with five approved lines; a line on it may fail
   the guard for that day's count and nothing else.
   T-62 (Dec 6, 2026): the guard refuses the project "site" (Josef, Dec 4: the build log leaves out
   the site's own updates). T-42's one "site" line now FAILs for that reason alone; a made-up
   "site" line FAILs with it, beside any other reason; the same line under kids PASSes. The
   catch-up day holds 4 lines, since its "site" line came out.
3. The voice checker's list rule, on its script in _build/voicecheck.html: two plain lists
   not marked, three clauses and three adjectives marked; the sample text marks as it did
   before T-42 except where the list rule changes it; and the headline words W1 to W3.
4. Taking a line down (T-53), in a scratch copy of the repository (never the working tree):
   R1 board.py remove of an entry that isn't there exits 1 and changes no file; R2 build,
   remove the newest entry, add it back: shipped.json and every Studio page are byte for byte
   the build's; R3 between the two, the line is gone from shipped.json and the root
   work.html (studio.html until T-64) and every other entry is still there (since T-60b the page is searched as a reader
   sees it: tags stripped, entities decoded, spaces collapsed, so a hyphenated word the build
   wraps in a no-wrap span still counts); R4 a failure forced inside build()
   during remove puts every file back. P1 to P5: board_guard.py --pulled, with a temp pulled
   file outside the repository holding made-up lines only, and nothing from it printed.
5. The moved addresses (T-57, Dec 1, 2026): S1 board.py build leaves each stub that
   tools/moved.py lists at the repo root byte for byte, and each still forwards (meta refresh
   0, canonical, noindex) to its new spot. T-64 (Dec 7, 2026): studio.html is the fifth stub, and the
   Studio page board.py writes is work.html.
6. Local's count line (T-78, Dec 15, 2026), in a fresh scratch copy: L1 after build, L2 after add,
   L3 after remove, Local's "<n> things shipped since <date>" equals the Work page's "<n> things
   finished since <date>", and local.html differs from before by that one line only; L4 a build
   with nothing to change leaves local.html unwritten; L5 a local.html with no count line, and
   L6 one with two, make add and build exit non-zero with "Local's count line not found" and every
   file put back.
Prints one line per case and exits 1 if any differs from what T-42 states.
"""
import html
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

TOOLS = pathlib.Path(__file__).resolve().parent
HERE = TOOLS.parent
BASE = "273fa0d76862a4685194b9d91e5446b6266eec42"      # origin/main when T-42 was cut
T42 = "2a274924ee7c4ef874c139609b1141f2ea8d755a"       # T-42's own commit: its 16 lines in their T-42 words
T43 = "32a3365a4a59ca0b292585f0001343851ee21d5a"       # T-43's commit: reworded 8 approved lines on Nov 23
bad = []


def line(ok, text):
    print(("ok    " if ok else "WRONG ") + text)
    if not ok:
        bad.append(text)


def guard(tmp, date, project, text, today, shipped=None, pulled=None, tools=TOOLS):
    args = [sys.executable, str(tools / "board_guard.py"), "--deny", str(tmp / "deny.txt"),
            "--date", date, "--project", project, "--line", text, "--today", today]
    if shipped:
        args += ["--shipped", str(shipped)]
    if pulled:
        args += ["--pulled", str(pulled)]
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8")
    return r.returncode, (r.stdout + r.stderr).strip().replace("\n", " ")


def guard_cases():
    with tempfile.TemporaryDirectory() as t:
        tmp = pathlib.Path(t)
        (tmp / "deny.txt").write_text("Marguerite\n", encoding="utf-8")       # a made-up name
        before = tmp / "shipped-before.json"
        before.write_bytes(subprocess.run(["git", "show", f"{BASE}:_build/shipped.json"], cwd=HERE,
                                          capture_output=True, check=True).stdout)
        now = json.loads(subprocess.run(["git", "show", f"{T42}:_build/shipped.json"], cwd=HERE,
                                        capture_output=True, check=True).stdout.decode("utf-8"))["entries"]
        old = {(e["date"], e["project"], e["line"]) for e in json.loads(before.read_text(encoding="utf-8"))["entries"]}
        approved = [e for e in now if (e["date"], e["project"], e["line"]) not in old]
        line(len(approved) == 16, f"guard: 16 approved lines found in shipped.json ({len(approved)})")
        # T-62 (Dec 6, 2026): the guard now refuses the project "site" (Josef, Dec 4). T-42's one "site" line is refused
        # for that one reason; every other approved line still passes.
        site_only = "FAIL - the build log leaves out the site's own updates (Josef, Dec 4)"
        for e in reversed(approved):
            code, out = guard(tmp, e["date"], e["project"], e["line"], e["date"], before)
            if e["project"] == "site":
                line(code == 1 and out == site_only, f'guard FAIL expected, the site reason only (T-62): {e["date"]} {e["project"]}: {e["line"]}  ->  {out}')
            else:
                line(code == 0 and out == "PASS", f'guard PASS expected: {e["date"]} {e["project"]}: {e["line"]}  ->  {out}')
        today = "2026-11-22"
        cases = [
            ("2026-11-22", "birdleague", "Shipped OTA 9b412add to testers."),
            ("2026-11-22", "birdleague", "Bird League build 53 is out."),
            ("2026-11-22", "kids", "Marguerite loved the new fridge finder."),
            ("2026-11-22", "tools", "The checkup now costs $5."),
            ("2026-11-22", "birdleague", "See birdleague.app for more."),
            ("2026-11-22", "tools", "Game-changing new features shipped."),
            ("2026-11-22", "kids", "Every recipe now shows what matters most."),
            ("2026-11-21", "deepcuts", "Deepcuts players can now save a game to play later."),   # 2026-11-21 has three
            ("2026-11-23", "deepcuts", "Deepcuts players can now save a game to play later."),   # tomorrow
        ]
        for date, project, text in cases:
            code, out = guard(tmp, date, project, text, today)
            line(code == 1 and out.startswith("FAIL"), f"guard FAIL expected: {date} {project}: {text}  ->  {out}")
        code, out = guard(tmp, "2026-11-22", "deepcuts", "Deepcuts players can now save a game to play later.", today)
        line(code == 0, f"guard PASS expected (the same line on today's date, control): {out}")
        r = subprocess.run([sys.executable, str(TOOLS / "board_guard.py"), "--deny", str(HERE / "shipped.json"), "--date", today,
                            "--project", "kids", "--line", "The cooking app now prints a week of lunches.", "--today", today],
                           capture_output=True, text=True, encoding="utf-8")
        line(r.returncode == 1 and "inside this repository" in r.stdout, "guard FAIL expected: a --deny file inside the repository")
        # T-62 (Dec 6, 2026): the project "site" is refused with its own reason, beside any other; another project with
        # the same harmless line is not refused for it.
        harmless = "The cooking app now prints a week of lunches."
        code, out = guard(tmp, today, "site", harmless, today)
        line(code == 1 and out == site_only, f"guard FAIL expected, the site reason only: {today} site: {harmless}  ->  {out}")
        code, out = guard(tmp, "2026-11-23", "site", harmless, today)
        line(code == 1 and "the site's own updates" in out and "in the future" in out,
             f"guard FAIL expected, the site reason beside the future date: 2026-11-23 site: {harmless}  ->  {out}")
        code, out = guard(tmp, today, "kids", harmless, today)
        line(code == 0 and out == "PASS", f"guard PASS expected (the same line under kids, control): {out}")


def rewording_cases():
    # T-43 (T43 above) reworded 8 approved lines on Nov 23: 6 from before T-42 and 2 of T-42's 16.
    # They are the entries in today's shipped.json that aren't in T-42's. Each one is checked on its
    # own date against today's shipped.json with only that entry taken out.
    with tempfile.TemporaryDirectory() as t:
        tmp = pathlib.Path(t)
        (tmp / "deny.txt").write_text("Marguerite\n", encoding="utf-8")       # a made-up name
        at42 = json.loads(subprocess.run(["git", "show", f"{T42}:_build/shipped.json"], cwd=HERE,
                                         capture_output=True, check=True).stdout.decode("utf-8"))["entries"]
        was = {(e["date"], e["project"], e["line"]) for e in at42}
        today = json.loads((HERE / "shipped.json").read_text(encoding="utf-8"))
        # T-60b (Dec 1, 2026): a line dated after the newest date T-42's shipped.json had (CUTOFF) is an addition
        # (the nightly build log job's, or a site session's), not a rewording. Rewordings are counted only among
        # lines dated on or before CUTOFF; every later line is still run through the guard below, as an addition.
        cutoff = max(e["date"] for e in at42)
        reworded = [e for e in today["entries"]
                    if e["date"] <= cutoff and (e["date"], e["project"], e["line"]) not in was]
        added = [e for e in today["entries"] if e["date"] > cutoff]
        # T-60 (Dec 1, 2026): three Free tools lines took the tools' Title Case names (Voice Checker, Website Checkup,
        # Recipe Scaler and Reel Shot List), so 11 lines differ from T-42 now. Each still passes the guard below.
        # T-102 (Dec 25, 2026): the Nov 16 Bird League line no longer says the app runs on Android now, so 12 differ.
        line(len(reworded) == 12, f"guard: 12 lines reworded since T-42 found in shipped.json (8 by T-43, 3 by T-60, 1 by T-102), "
                                  f"among lines dated on or before {cutoff} ({len(reworded)})")

        def passes(e):
            rest = dict(today, entries=[x for x in today["entries"] if x is not e])
            shipped = tmp / "shipped-without-one.json"
            shipped.write_text(json.dumps(rest, ensure_ascii=False, indent=2), encoding="utf-8")
            return guard(tmp, e["date"], e["project"], e["line"], e["date"], shipped)

        for e in reworded:
            code, out = passes(e)
            line(code == 0 and out == "PASS", f'guard PASS expected (reworded): {e["date"]} {e["project"]}: {e["line"]}  ->  {out}')
        outs = [(e, *passes(e)) for e in added]
        # T-61 (Dec 2, 2026): Josef approved five lines for 2026-11-23 at once (Dec 2, 10:17 AM), the catch-up for
        # the days before the nightly job, past the guard's three a day. A line on a CATCHUP date passes here when the
        # guard's one and only reason is that day's count; every other rule still applies to it, as to every addition.
        # T-62 (Dec 6, 2026): Josef took the day's "site" line out of the log (Dec 4), so the day holds 4 of the 5.
        catchup = {"2026-11-23": 4}
        def ok(e, code, out):
            if code == 0 and out == "PASS":
                return True
            return e["date"] in catchup and code == 1 and out == f'FAIL - {e["date"]} already has 3 lines'
        failed = [f'{e["date"]} {e["project"]}: {e["line"]}  ->  {out}' for e, code, out in outs if not ok(e, code, out)]
        line(not failed, f"guard PASS expected (additions): {len(added)} lines dated after {cutoff} checked, "
                         f"{sum(1 for e, c, o in outs if c == 0 and o == 'PASS')} PASS, "
                         f"{sum(1 for e, c, o in outs if c != 0 and ok(e, c, o))} refused only for the count on a catch-up day"
                         + ("".join("\n      " + f for f in failed)))
        for day, n in catchup.items():
            got = sum(1 for e in today["entries"] if e["date"] == day)
            line(got == n, f"guard: the catch-up day {day} holds the {n} lines Josef approved ({got})")


def scratch_repo(dest):
    """A copy of the working tree (no .git) to run board.py in; the working tree is never written."""
    shutil.copytree(HERE.parent, dest, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    return dest / "_build"


def snapshot(build_dir):
    """shipped.json, work.html (T-64: the Studio page) and every studio*.html in _build/ and the repo root, by bytes."""
    root = build_dir.parent
    files = ([build_dir / "shipped.json", build_dir / "work.html", root / "work.html"]
             + sorted(build_dir.glob("studio*.html")) + sorted(root.glob("studio*.html")))
    # T-61: as_posix(), so the keys read "_build/shipped.json" on Windows too (str() gave backslashes there).
    return {f.relative_to(root).as_posix(): f.read_bytes() for f in files}


def board(build_dir, *args):
    r = subprocess.run([sys.executable, str(build_dir / "tools" / "board.py"), *args], cwd=build_dir,
                       capture_output=True, text=True, encoding="utf-8",
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, (r.stdout + r.stderr).strip()


def plain_text(s):
    """What a reader sees (T-60b): every tag stripped, HTML entities decoded, runs of whitespace
    (no-break spaces too) collapsed to one space. Pages are searched for a line's text this way."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", "", s))).strip()


def differs(a, b):
    return sorted(set(a) ^ set(b)) + sorted(k for k in set(a) & set(b) if a[k] != b[k])


def remove_cases(b):
    # R1: an entry that isn't there.
    was = snapshot(b)
    code, out = board(b, "remove", "--date", "2026-11-22", "--project", "tools", "--line", "This line was never in the build log.")
    d = differs(was, snapshot(b))
    line(code == 1 and "board.py: not in shipped.json" in out and not d,
         f"R1 remove an entry that isn't there: exit {code}, files changed {d or 'none'}  ->  {out.splitlines()[-1] if out else ''}")
    # R2 and R3: build (the same-day baseline), remove the newest entry, add it back.
    code, out = board(b, "build")
    if code:
        line(False, f"R2 baseline build failed: {out}")
        return
    base = snapshot(b)
    newest = json.loads((b / "shipped.json").read_text(encoding="utf-8"))["entries"][0]
    page = lambda: (b.parent / "work.html").read_text(encoding="utf-8")   # T-64: the log is on work.html
    # T-60b: the page is searched as a reader sees it (plain_text()), so a hyphenated word the build wraps
    # in a no-wrap span, or a no-break space, doesn't hide the line.
    shown = lambda s: plain_text(s).count(plain_text(newest["line"]))
    on_page = shown(page())
    three = ["--date", newest["date"], "--project", newest["project"], "--line", newest["line"]]
    code, out = board(b, "remove", *three)
    after = json.loads((b / "shipped.json").read_text(encoding="utf-8"))["entries"]
    others = json.loads(base["_build/shipped.json"].decode("utf-8"))["entries"][1:]
    in_json = sum(1 for e in after if e["line"] == newest["line"])
    r3 = (code == 0 and "board.py: removed" in out and on_page >= 1 and in_json == 0 and shown(page()) == 0
          and after == others,
          f'R3 after remove: "{newest["line"]}" in shipped.json {in_json} times, in work.html {shown(page())} '
          f"(was {on_page}); other entries kept {after == others} ({len(after)} of {len(others)})  ->  exit {code}")
    code2, out2 = board(b, "add", *three)
    d = differs(base, snapshot(b))
    line(code == 0 and code2 == 0 and not d,
         f"R2 build, remove the newest entry, add it back: {len(base)} files byte for byte the baseline, differ {d or 'none'}")
    line(*r3)                   # measured between the remove and the add back, printed in order
    # R4: a failure forced inside build(), after it has written the _build/ Studio pages.
    src = (b / "tools" / "board.py").read_text(encoding="utf-8")
    anchor = "    studio.main(str(HERE))"
    if src.count(anchor) != 1:
        line(False, "R4 can't find where to force the failure in board.py's build()")
        return
    (b / "tools" / "board.py").write_text(src.replace(anchor, anchor + "\n    raise RuntimeError('T-53 forced failure')"), encoding="utf-8")
    was = snapshot(b)
    code, out = board(b, "remove", *three)
    d = differs(was, snapshot(b))
    line(code != 0 and "forced failure" in out and not d,
         f"R4 a forced failure inside build() during remove: exit {code}, files changed {d or 'none'}")
    (b / "tools" / "board.py").write_text(src, encoding="utf-8")


def pulled_cases(scratch_build):
    with tempfile.TemporaryDirectory() as t:
        tmp = pathlib.Path(t)
        (tmp / "deny.txt").write_text("glorbish\n", encoding="utf-8")         # a made-up word
        pulled = tmp / "pulled.txt"
        gone = "The cooking app now prints a shopping list for each recipe."   # made up
        pulled.write_text("# lines taken down\n\n2026-11-22|kids|" + gone + "\n", encoding="utf-8")
        today = "2026-11-22"
        code, out = guard(tmp, today, "kids", "The cooking app now sorts recipes by how long they take.", today, pulled=pulled)
        line(code == 1 and "matches a line that was pulled" in out and gone not in out,
             f"P1 same date and project as a pulled entry: FAIL expected  ->  {out}")
        code, out = guard(tmp, "2026-11-19", "tools", "The cooking app now prints a shopping list for every recipe.", today, pulled=pulled)
        line(code == 1 and "matches a line that was pulled" in out and gone not in out,
             f"P2 80% or more of a pulled line's words, another date: FAIL expected  ->  {out}")
        code, out = guard(tmp, "2026-11-19", "tools", "The shot list maker now numbers every scene for you.", today, pulled=pulled)
        line(code == 0 and out == "PASS", f"P3 a line unrelated to the pulled one: PASS expected  ->  {out}")
        secret = "2026-11-22|kids|The zorvaplinth line came down from the build log."   # made up
        inside = scratch_build / "pulled-inside.txt"          # inside the scratch copy's repository
        inside.write_text(secret + "\n", encoding="utf-8")
        code, out = guard(tmp, "2026-11-19", "tools", "The shot list maker now numbers every scene for you.", today,
                          pulled=inside, tools=scratch_build / "tools")
        line(code == 1 and "inside this repository" in out and "zorvaplinth" not in out and secret not in out,
             f"P4 a pulled file inside the repository: FAIL expected, nothing from it printed  ->  {out}")
        bad_line = "zorvaplinth with no date and no bars"     # made up
        pulled.write_text("2026-11-22|kids|" + gone + "\n" + bad_line + "\n", encoding="utf-8")
        code, out = guard(tmp, "2026-11-19", "tools", "The shot list maker now numbers every scene for you.", today, pulled=pulled)
        line(code == 1 and "the --pulled file has a line it can't read" in out and "zorvaplinth" not in out and gone not in out,
             f"P5 a malformed pulled line: FAIL expected, nothing from it printed  ->  {out}")


def stub_cases(b):
    sys.path.insert(0, str(b / "tools"))
    import moved
    stubs = {f: (b.parent / f).read_bytes() if (b.parent / f).exists() else None for f in moved.MOVED}
    code, out = board(b, "build")
    kept = [f for f in stubs if stubs[f] is not None and (b.parent / f).read_bytes() == stubs[f]]
    fwd = [f for f in kept if all(x in stubs[f].decode("utf-8") for x in (
        f'<meta http-equiv="refresh" content="0; url={moved.MOVED[f][0]}">', '<link rel="canonical" ',
        '<meta name="robots" content="noindex">'))]
    line(code == 0 and len(kept) == len(stubs) == len(fwd) == 6,   # T-64: studio.html is the fifth   # T-77: sonoma-county.html is the sixth
         f"S1 board.py build leaves the moved stubs: {len(kept)} of {len(stubs)} byte for byte, {len(fwd)} forward  ->  exit {code}")


LOCAL_RE = re.compile(r"(\d+) things shipped since ([A-Z][a-z]{2} \d{1,2}(?:, \d{4})?), each with its date\.")
WORK_RE = re.compile(r"(\d+) things? finished since ([A-Z][a-z]{2} \d{1,2}(?:, \d{4})?)")


def counts(b):
    """(Local's count and date, Work's count and date), each as a reader sees it, or None if not found once."""
    local = LOCAL_RE.findall(plain_text((b.parent / "local.html").read_text(encoding="utf-8")))
    work = WORK_RE.findall(plain_text((b.parent / "work.html").read_text(encoding="utf-8")))
    return (local[0] if len(local) == 1 else None), (work[0] if len(work) == 1 else None)


def changed_lines(before, after):
    """The lines of after that differ from before, when both have the same number of lines; None otherwise."""
    a, c = before.split(b"\n"), after.split(b"\n")
    if len(a) != len(c):
        return None
    return [y.decode("utf-8") for x, y in zip(a, c) if x != y]


def local_snapshot(b):
    snap = snapshot(b)
    snap["local.html"] = (b.parent / "local.html").read_bytes()
    return snap


def local_cases():
    with tempfile.TemporaryDirectory() as t:
        b = scratch_repo(pathlib.Path(t) / "repo")
        loc = b.parent / "local.html"
        # L1: a stale count (made up here) is brought up to Work's by build.
        src = loc.read_bytes()
        m = LOCAL_RE.search(src.decode("utf-8"))
        if not m:
            line(False, "L1 the scratch copy's local.html has no count line")
            return
        stale = src.decode("utf-8").replace(m.group(0), "1 things shipped since Jan 1, each with its date.", 1).encode("utf-8")
        loc.write_bytes(stale)
        code, out = board(b, "build")
        lc, wc = counts(b)
        ch = changed_lines(stale, loc.read_bytes())
        line(code == 0 and lc is not None and lc == wc and ch is not None and len(ch) == 1 and LOCAL_RE.search(ch[0]),
             f"L1 after build: Local {lc}, Work {wc}, local.html lines changed {len(ch) if ch is not None else 'many'}  ->  exit {code}")
        built = loc.read_bytes()
        # L4: nothing to change, so local.html isn't rewritten.
        mt = loc.stat().st_mtime_ns
        code, out = board(b, "build")
        line(code == 0 and loc.stat().st_mtime_ns == mt and loc.read_bytes() == built and "wrote local.html" not in out,
             f"L4 a build with nothing to change leaves local.html unwritten  ->  exit {code}")
        # L2 and L3: add a made-up line for today, then remove it.
        sys.path.insert(0, str(b / "tools"))
        import studio
        three = ["--date", studio.la_today().isoformat(), "--project", "tools", "--line", "A scratch line to test the count."]
        code, out = board(b, "add", *three)
        lc2, wc2 = counts(b)
        ch = changed_lines(built, loc.read_bytes())
        up = lc2 is not None and lc is not None and int(lc2[0]) == int(lc[0]) + 1
        line(code == 0 and lc2 is not None and lc2 == wc2 and up and ch is not None and len(ch) == 1 and LOCAL_RE.search(ch[0]),
             f"L2 after add: Local {lc2}, Work {wc2} (was {lc}), local.html lines changed {len(ch) if ch is not None else 'many'}  ->  exit {code}")
        code, out = board(b, "remove", *three)
        lc3, wc3 = counts(b)
        line(code == 0 and lc3 == wc3 == lc and loc.read_bytes() == built,
             f"L3 after remove: Local {lc3}, Work {wc3}, local.html byte for byte as after L1  ->  exit {code}")
        # L5 and L6: no count line, or two, stops add and build with every file put back.
        text = built.decode("utf-8")
        hit = LOCAL_RE.search(text).group(0)
        for case, broken in (("L5 no count line", text.replace(hit, "Things get shipped, each with its date.", 1)),
                             ("L6 two count lines", text.replace(hit, hit + " " + hit, 1))):
            loc.write_bytes(broken.encode("utf-8"))
            for cmd in (["add", *three], ["build"]):
                was = local_snapshot(b)
                code, out = board(b, *cmd)
                d = differs(was, local_snapshot(b))
                line(code != 0 and "board.py: Local's count line not found" in out and not d,
                     f"{case}: board.py {cmd[0]} exits {code}, files changed {d or 'none'}")
        loc.write_bytes(built)


def take_down_cases():
    with tempfile.TemporaryDirectory() as t:
        b = scratch_repo(pathlib.Path(t) / "repo")
        stub_cases(b)
        remove_cases(b)
        pulled_cases(b)


HARNESS = r"""
const fs = require('fs');
const html = fs.readFileSync(process.argv[2], 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const src = scripts.find(s => s.includes('window.voiceCheck'));
const els = {};
const el = id => els[id] || (els[id] = {id, hidden: true, textContent: '', innerHTML: '', value: '', handlers: {},
  addEventListener(e, f) { this.handlers[e] = f; }, focus() {}, scrollIntoView() {}});
global.window = global;
global.document = {getElementById: el, querySelectorAll: () => [], addEventListener() {}};
global.djNw = s => s;
eval(src);
const out = {};
const cases = JSON.parse(process.argv[3]);
for (const [k, text] of Object.entries(cases)) {
  const R = window.voiceCheck(text);
  el('words').value = text;
  el('check').handlers.click();
  out[k] = {marks: R.sentences.map(S => S.marks.map(m => m.rule + ':' + (m.hit || ''))), rhythm: R.rhythm,
            head: el('res-h').textContent, cards: (el('cards').innerHTML.match(/class="vcard"/g) || []).length,
            vend: el('vend').hidden, sample: undefined};
}
const sm = scripts.join('\n').match(/var SAMPLE = ("(?:[^"\\]|\\.)*");/);
out.__sample = sm ? JSON.parse(sm[1]) : null;
console.log(JSON.stringify(out));
"""


def voice(page, cases):
    with tempfile.TemporaryDirectory() as t:
        h = pathlib.Path(t) / "h.js"
        h.write_text(HARNESS, encoding="utf-8")
        r = subprocess.run(["node", str(h), str(page), json.dumps(cases)], capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            raise SystemExit(r.stderr)
        return json.loads(r.stdout)


def list_rule():
    page = HERE / "voicecheck.html"
    plain = {"bread": "Bread, coffee and the odd pie.",
             "apps": "Plus two apps, a birding game and a public COBOL check.",
             "clauses": "We listen, we build, we deliver.",
             "adjectives": "We offer fast, friendly and reliable service.",
             "adjectives2": "fast, friendly and reliable service"}
    R = voice(page, plain)
    f = lambda k: [m for s in R[k]["marks"] for m in s if m.startswith("f:")]
    line(not f("bread"), f'list rule: "{plain["bread"]}" not marked  ->  {f("bread")}')
    line(not f("apps"), f'list rule: "two apps, a birding game and a public COBOL check" not marked  ->  {f("apps")}')
    line(bool(f("clauses")), f'list rule: "{plain["clauses"]}" marked  ->  {f("clauses")}')
    line(bool(f("adjectives2")), f'list rule: "{plain["adjectives2"]}" marked  ->  {f("adjectives2")}')
    line(bool(f("adjectives")), f'list rule: "{plain["adjectives"]}" marked  ->  {f("adjectives")}')
    # The approved sample, old checker (origin/main when T-42 was cut) against new.
    with tempfile.TemporaryDirectory() as t:
        oldp = pathlib.Path(t) / "voicecheck.html"
        oldp.write_bytes(subprocess.run(["git", "show", f"{BASE}:_build/voicecheck.html"], cwd=HERE, capture_output=True, check=True).stdout)
        sample = R["__sample"]
        old = voice(oldp, {"s": sample})["s"]["marks"]
    new = voice(page, {"s": sample})["s"]["marks"]
    same = [o for o in old] == [n for n in new]
    nof = lambda ms: [[m for m in s if not m.startswith("f:")] for s in ms]
    # T-81 VOICE-BENCH-1 (Dec 18, 2026): the new AI rules (letters i onward) add marks to the sample; every mark it had
    # before is still there, in the same order, and nothing else is added.
    t81 = lambda ms: [[m for m in s if m.split(":")[0] not in ("i", "j", "k", "l", "m", "n")] for s in ms]
    line(nof(old) == t81(nof(new)), f"list rule: the sample's marks other than three-in-a-row are the same as before, plus T-81's ({sum(map(len, nof(new)))} marks)")
    print(f"      sample three-in-a-row marks before: {[m for s in old for m in s if m.startswith('f:')]}, after: {[m for s in new for m in s if m.startswith('f:')]}"
          f"{' (identical)' if same else ''}")
    # W1 to W3, the headline.
    w = voice(page, {
        "one": "Our team leverages cutting-edge tools to elevate your brand.",
        "two": "We leverage tools. We bake bread at six. Our seamless service is robust.",
        "none": "We bake 60 loaves before 6 every morning, and the rye sells out by noon.",
        "flat": " ".join(["We bake fresh bread here for every person in this town."] * 9),   # T-98: not a plain fact (an hour, a price), which may run even
        "es": "Hacemos pan cada mañana y el centeno se agota al mediodía. Abrimos de martes a domingo, y los sábados hay pan dulce para todos.",
    })
    line(w["one"]["head"] == "1 of 1 sentence has a mark", f'W1: one sentence  ->  "{w["one"]["head"]}"')
    line(w["two"]["head"] == "2 of 3 sentences have marks", f'W1: more  ->  "{w["two"]["head"]}"')
    line(w["none"]["head"].startswith("Nothing jumped out."), f'W3 not shown without the rhythm note  ->  "{w["none"]["head"]}"')
    line(w["flat"]["head"] == "No sentence has a mark, but the rhythm reads flat." and w["flat"]["rhythm"],
         f'W3: no mark, flat rhythm  ->  "{w["flat"]["head"]}"')
    line(w["es"]["head"] == "This reads English only, so I can't check these words." and w["es"]["cards"] == 0 and w["es"]["vend"],
         f'W2: Spanish  ->  "{w["es"]["head"]}", {w["es"]["cards"]} cards, end line hidden {w["es"]["vend"]}')


if __name__ == "__main__":
    os.chdir(HERE)
    guard_cases()
    rewording_cases()
    list_rule()
    take_down_cases()
    local_cases()
    print(f"{'ALL AS STATED' if not bad else str(len(bad)) + ' DIFFER'}")
    sys.exit(1 if bad else 0)
