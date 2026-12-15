#!/usr/bin/env python3
"""The build log, one line at a time (T-42, Nov 22, 2026).

    python3 tools/board.py add --date YYYY-MM-DD --project <id> --line '<text>'
    python3 tools/board.py remove --date YYYY-MM-DD --project <id> --line '<text>'
    python3 tools/board.py build

Run from _build/. Python 3's standard library only: no Pillow, no Playwright, no Node,
no network. Made for the nightly build log job, which checks a line with
tools/board_guard.py first; a site session can use it too.

add    puts one entry into shipped.json in date order (at the top of its date, so the
       file stays newest first), refuses one whose date, project and line are already
       there, then runs build. If anything fails, every file it wrote is put back.
remove takes one entry out of shipped.json (T-53, "pull it"): the one whose date, project
       and line (stripped) all match exactly, then runs build. With no match it exits 1
       with "board.py: not in shipped.json" and writes no file. If anything fails, every
       file it wrote is put back, by the same keep-and-restore as add. A line taken down
       for good belongs in the nightly job's pulled file too, outside this repository
       (tools/board_guard.py --pulled), so it can't come back the next night.
build  rebuilds work.html and writes it into _build/ (what tools/studio.py writes)
       and the repo root, byte for byte what the full pipeline in _build/README.md
       would put there: the scoreboard, every card's latest line and the full log move
       together. It touches no other file but Local's count line. Since T-64 (Dec 7, 2026, MERGE-1) Studio is
       part of the Work page; studio.html and the old studio-<id>.html addresses are
       stubs that forward to work.html (tools/moved.py), and build leaves them where
       they are.
       T-78 (Dec 15, 2026): Local's "<n> things shipped since <Mon D>" line in the root local.html moves with every add, remove and build.

How: the full build runs dump.js (Node) and build.py for every page, then the passes.
A Studio page (work.html since T-64) doesn't need the first two: tools/studio.py writes it whole. So this runs
studio.py, then on each Studio page only, the same code the passes run, in their order:
  enhance.py  studio_steps(): the client name, the closing call box rule (back with T-64), the
              phone menu, the orange button contrast, the public email; its checks
  plain.py    apply(): every plain-words edit, in order
  intent.py, voice2.py   nothing (no edit names a Studio page; checked on every run)
  final.py    the visit counter, if CF_BEACON_TOKEN is set, t46_page() (T-46: the header's
              links, the skip link, the landmarks) and nobreak_checked()
  theme.py    theme_page()
It doesn't touch sitemap.xml: since T-46 each URL has a lastmod, which the next full build moves for a new line. A Studio page that
appears or goes (a product's gate or join list changed) needs the full build, its
sitemap line and its share card: build stops and says so.
"""
import argparse
import contextlib
import datetime
import json
import os
import pathlib
import re
import sys
import tempfile

TOOLS = pathlib.Path(__file__).resolve().parent
HERE = TOOLS.parent                 # _build/
ROOT = HERE.parent                  # the repo root, the public site
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(HERE))

import studio                       # noqa: E402

SHIPPED = HERE / "shipped.json"
LOCAL = ROOT / "local.html"         # T-78: Local's count line moves with the build log
# The line's shape, as voice2.py writes it from studio.log_count(): "46 things shipped since Oct 5, each with its date."
# (studio.short_date() adds ", 2025" when the Monday it counts from is in another year.)
COUNT_RE = re.compile(r"(\d+) things shipped since ([A-Z][a-z]{2} \d{1,2}(?:, \d{4})?), each with its date\.")


def write_shipped(data):
    """shipped.json in its own layout: one entry per line, newest first."""
    body = ('{\n  "_about": ' + json.dumps(data["_about"], ensure_ascii=False) + ',\n  "entries": [\n'
            + ",\n".join("    " + json.dumps(e, ensure_ascii=False) for e in data["entries"]) + "\n  ]\n}\n")
    SHIPPED.write_text(body, encoding="utf-8")


def insert(data, entry):
    """The entry at the top of its date; the entries stay newest first."""
    es = data["entries"]
    key = (entry["date"], entry["project"], entry["line"])
    if any((e["date"], e["project"], e["line"]) == key for e in es):
        raise SystemExit(f"board.py: already in shipped.json: {entry['date']} {entry['project']}: {entry['line']}")
    i = next((k for k, e in enumerate(es) if e["date"] <= entry["date"]), len(es))
    es.insert(i, entry)


def passes_leave_studio_alone():
    """intent.py and voice2.py name every page they edit; none may be a Studio page, or this
    tool would leave out an edit the full build makes."""
    for name in ("intent.py", "voice2.py"):
        src = (HERE / name).read_text(encoding="utf-8")
        code = "\n".join(ln for ln in src.splitlines() if not ln.lstrip().startswith("#"))
        if re.search(r"""\(\s*['"](?:studio|work\.html)""", code) or re.search(r"\bfor\s+\w+\s+in\s+pages\b", code):
            raise SystemExit(f"board.py: {name} edits a Studio page or every page now; add that step to "
                             "board.py, or run the full build (_build/README.md)")


def studio_files(folder):
    import moved                       # T-57: the old product pages' stubs are not Studio pages
    found = set(p.name for p in pathlib.Path(folder).glob("studio*.html"))
    if (pathlib.Path(folder) / "work.html").exists():   # T-64: Studio's page is work.html; studio.html is a stub
        found.add("work.html")
    return sorted(f for f in found if f not in moved.MOVED)


def kept_paths():
    """Every file add, remove and build may write: shipped.json, each Studio page in _build/ and the root,
    and (T-78) the root local.html, its count line only."""
    paths = [SHIPPED] + [HERE / f for f in studio_files(HERE)] + [ROOT / f for f in studio_files(ROOT)]
    return paths + ([LOCAL] if LOCAL.exists() else [])


def local_count_line():
    """T-78: the root local.html's bytes as text (newlines kept as they are) and its one count line's match.
    Zero matches or more than one stops the run."""
    if not LOCAL.exists():
        raise SystemExit("board.py: Local's count line not found")
    with open(LOCAL, encoding="utf-8", newline="") as fh:
        text = fh.read()
    hits = list(COUNT_RE.finditer(text))
    if len(hits) != 1:
        raise SystemExit("board.py: Local's count line not found")
    return text, hits[0]


def refresh_local():
    """T-78: put the build log's count and its date into Local's count line, the same studio.log_count() the
    full build (voice2.py) and the Work page use. Only the number and the date change; when both already
    match, the file isn't rewritten."""
    text, m = local_count_line()
    n, since = studio.log_count()
    if (m.group(1), m.group(2)) == (str(n), since):
        return
    new = text[:m.start(1)] + str(n) + text[m.end(1):m.start(2)] + since + text[m.end(2):]
    with open(LOCAL, "w", encoding="utf-8", newline="") as fh:
        fh.write(new)
    print(f"board.py: wrote local.html ({n} things shipped since {since})")


@contextlib.contextmanager
def put_back_on_failure():
    """Keep every file's bytes; if anything inside fails, put every one back and re-raise."""
    keep = {p: p.read_bytes() for p in kept_paths()}
    try:
        yield
    except BaseException:
        for p, b in keep.items():
            p.write_bytes(b)
        print("board.py: failed; shipped.json, the Studio pages and local.html are as they were", file=sys.stderr)
        raise


def build():
    import enhance, plain, final, theme      # imported here: enhance.py reads studio.json at import
    passes_leave_studio_alone()
    pages = list(enhance.STUDIO_PAGES)        # from studio.json, as the full build counts them
    if sorted(pages) != studio_files(HERE) or sorted(pages) != studio_files(ROOT):
        raise SystemExit("board.py: the Studio pages changed (now " + ", ".join(pages) + "); a new or closed "
                         "product page needs the full build, its sitemap line and share card (_build/README.md)")
    local_count_line()                        # T-78: stop before writing anything if Local's count line isn't there once
    studio.main(str(HERE))                    # writes _build/work.html (T-64)
    token = final.CF_BEACON_TOKEN
    if token and not re.fullmatch(r"[A-Za-z0-9]+", token):
        raise SystemExit("board.py: CF_BEACON_TOKEN in final.py must be the token only")
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        for f in pages:
            t = (HERE / f).read_text(encoding="utf-8")       # as enhance.py's add_pages() reads it
            t = enhance.studio_steps(f, t)
            t = plain.apply(t)
            if token and f not in final.NO_BEACON:
                if "cloudflareinsights.com" in t or t.count("</body>") != 1:
                    raise SystemExit(f"board.py: {f}: the visit counter has no single place to go")
                t = t.replace("</body>", final.BEACON % token + "</body>")
            try:
                t = final.t46_page(f, t)              # T-46: the header's links, the skip link, the landmarks
            except ValueError as e:
                raise SystemExit("board.py: " + str(e))
            t, problem = final.nobreak_checked(f, t)
            if problem:
                raise SystemExit("board.py: " + problem)
            # The page as the passes leave it in out/, then read back the way theme.py reads it.
            p = pathlib.Path(tmp) / f
            p.write_text(t, encoding="utf-8")
            with open(p, encoding="utf-8", newline="") as fh:
                t = fh.read()
            try:
                out[f] = theme.theme_page(t, f)
            except theme.Unknown as e:
                raise SystemExit(f"board.py: theme.py doesn't know a color: {e}")
    for f, t in out.items():
        with open(ROOT / f, "w", encoding="utf-8", newline="") as fh:   # as theme.py writes out-themed/
            fh.write(t)
        print("board.py: wrote", f)
    refresh_local()                           # T-78


def add(date, project, line):
    try:
        day = datetime.date.fromisoformat(date)
    except ValueError:
        raise SystemExit(f"board.py: --date must be YYYY-MM-DD, not {date!r}")
    if day.isoformat() != date:
        raise SystemExit(f"board.py: --date must be YYYY-MM-DD, not {date!r}")
    today = studio.la_today()
    if day > today:   # T-66 (H2-30, Dec 7, 2026): the guard's rule, for a hand run too
        raise SystemExit(f"board.py: the date {date} is in the future (today is {today.isoformat()} in Los Angeles)")
    st, data = studio.load()
    if project not in studio.labels(st):
        raise SystemExit(f'board.py: no label for project "{project}" (a product in studio.json, or its "labels")')
    line = line.strip()
    if not line or "—" in line:
        raise SystemExit("board.py: the line is empty or has an em dash")
    insert(data, {"date": date, "project": project, "line": line})
    with put_back_on_failure():
        write_shipped(data)
        build()
    print(f"board.py: added {date} {project}: {line}")


def remove(date, project, line):
    st, data = studio.load()
    line = line.strip()
    hits = [k for k, e in enumerate(data["entries"])
            if e["date"] == date and e["project"] == project and e["line"].strip() == line]
    if not hits:
        raise SystemExit("board.py: not in shipped.json")
    if len(hits) > 1:
        raise SystemExit("board.py: more than one entry in shipped.json matches; nothing changed")
    gone = data["entries"].pop(hits[0])
    with put_back_on_failure():
        write_shipped(data)
        build()
    print(f"board.py: removed {gone['date']} {gone['project']}: {gone['line']}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Add a line to the build log, or take one down, and rebuild the Studio pages.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("add", "remove"):
        a = sub.add_parser(name)
        a.add_argument("--date", required=True)
        a.add_argument("--project", required=True)
        a.add_argument("--line", required=True)
    sub.add_parser("build")
    args = ap.parse_args(argv)
    if args.cmd == "add":
        add(args.date, args.project, args.line)
    elif args.cmd == "remove":
        remove(args.date, args.project, args.line)
    else:
        with put_back_on_failure():           # T-78: a failed build puts back every file it wrote, as add and remove do
            build()


if __name__ == "__main__":
    main()
