#!/usr/bin/env python3
"""T-61's checks for the Studio build log's holiday notes (Dec 2, 2026).

    python3 tools/test_holidays.py          (from _build/; needs node for (f))

(a) holidays.json holds the six holidays and their words; each one's day and window in 2026 and 2027.
(b) With the real shipped.json and today 2026-12-02: exactly one note, Thanksgiving, dated Nov 26,
    after the Nov 30 line and before the Nov 26 line, in a fresh build and in the built work.html (studio.html until T-64)
    (the repo root's and _build/'s, when they were built on Dec 2, 2026).
(c) A copy of shipped.json with a line on each day Nov 27, 28 and 29: no note.
(d) Today 2026-11-29 (Thanksgiving's window not over): no note.
(e) The counts are the same with and without the notes: the count over the log, the All button and
    every filter button, "See all", the week strip and its list, the 8 newest and the front, and Local's
    line. The page with the notes, each note's li taken out, is the page without them, byte for byte.
(f) The filter script (studio.SCRIPT) in node with a stand-in page: under All a note shows when the
    real line just above it shows, and with the list open; under a project's filter it never shows;
    it is never counted in "See all <n>".
Prints one line per check and exits 1 if any is wrong.
"""
import datetime
import json
import pathlib
import re
import subprocess
import sys
import tempfile

TOOLS = pathlib.Path(__file__).resolve().parent
HERE = TOOLS.parent
ROOT = HERE.parent
sys.path.insert(0, str(TOOLS))
import studio  # noqa: E402

D = datetime.date
TODAY = D(2026, 12, 2)
bad = []


def line(ok, text):
    print(("ok    " if ok else "WRONG ") + text)
    if not ok:
        bad.append(text)


WORDS = {
    "thanksgiving": "Off for Thanksgiving!",
    "christmas": "Off for Christmas!",
    "newyear": "Off for New Year's!",
    "fourth": "Off for the Fourth of July!",
    "laborday": "Off for Labor Day!",
    "memorialday": "Off for Memorial Day!",
}
# (day, first day of the window, last day of the window), worked out from a calendar.
DAYS = {
    2026: {"thanksgiving": (D(2026, 11, 26), D(2026, 11, 26), D(2026, 11, 29)),
           "christmas": (D(2026, 12, 25), D(2026, 12, 24), D(2026, 12, 26)),
           "newyear": (D(2026, 1, 1), D(2025, 12, 31), D(2026, 1, 1)),
           "fourth": (D(2026, 7, 4), D(2026, 7, 3), D(2026, 7, 5)),
           "laborday": (D(2026, 9, 7), D(2026, 9, 5), D(2026, 9, 7)),
           "memorialday": (D(2026, 5, 25), D(2026, 5, 23), D(2026, 5, 25))},
    2027: {"thanksgiving": (D(2027, 11, 25), D(2027, 11, 25), D(2027, 11, 28)),
           "christmas": (D(2027, 12, 25), D(2027, 12, 24), D(2027, 12, 26)),
           "newyear": (D(2027, 1, 1), D(2026, 12, 31), D(2027, 1, 1)),
           "fourth": (D(2027, 7, 4), D(2027, 7, 3), D(2027, 7, 5)),
           "laborday": (D(2027, 9, 6), D(2027, 9, 4), D(2027, 9, 6)),
           "memorialday": (D(2027, 5, 31), D(2027, 5, 29), D(2027, 5, 31))},
}

LI = re.compile(r'<li data-(p|h)="([^"]+)"([^>]*)><time class="mono" datetime="([^"]+)">')


def route(page):
    """[(kind, id, rest of the tag, date)] for each li of the log, in page order."""
    m = re.search(r'<ol class="log" id="log">(.*?)</ol>', page, re.S)
    return LI.findall(m.group(1)) if m else []


def check_a(hol):
    by = {h["id"]: h for h in hol}
    line(sorted(by) == sorted(WORDS) and len(hol) == 6, f"(a) holidays.json holds the six holidays: {[h['id'] for h in hol]}")
    for k, w in WORDS.items():
        line(by.get(k, {}).get("note") == w, f'(a) {k}: "{by.get(k, {}).get("note")}"')
    for year, want in DAYS.items():
        for k, (day, first, last) in want.items():
            got = (studio.holiday_day(by[k], year), *studio.holiday_window(by[k], year))
            line(got == (day, first, last), f"(a) {year} {k}: day {got[0]}, window {got[1]} to {got[2]}")


def notes_for(shipped, today, hol):
    st, _ = studio.load()
    return studio.holiday_notes(studio.visible(st, shipped, today), today, hol)


def placed(items, where):
    """The note sits after the Nov 30 line and before the Nov 26 line, with nothing else between.
    T-66 (H2-20, Dec 7, 2026): Nov 26 has a line of its own, so the note is dated Nov 27, the first day of the stretch
    with no line (it was Nov 26, the holiday's day)."""
    dates = [(k, d) for k, _, _, d in items]
    if ("h", "2026-11-27") not in dates:
        line(False, f"(b) {where}: no Thanksgiving note dated 2026-11-27")
        return
    i = dates.index(("h", "2026-11-27"))
    ok = 0 < i < len(dates) - 1 and dates[i - 1] == ("p", "2026-11-30") and dates[i + 1] == ("p", "2026-11-26")
    line(ok, f"(b) {where}: the note sits after the Nov 30 line and before the Nov 26 line "
             f"({dates[i - 1] if i else None} / {dates[i + 1] if i + 1 < len(dates) else None})")


def check_b(hol):
    st, sh = studio.load()
    notes = notes_for(sh, TODAY, hol)
    line([(n["id"], n["date"]) for n in notes] == [("thanksgiving", "2026-11-27")],   # T-66: was 2026-11-26
         f"(b) today 2026-12-02, the real shipped.json: notes {[(n['id'], n['date']) for n in notes]}")
    fresh = route(studio.build(st, sh, TODAY, hol))
    line(sum(1 for k, *_ in fresh if k == "h") == 1, "(b) a fresh build for 2026-12-02 draws one note")
    placed(fresh, "fresh build for 2026-12-02")
    for f in (ROOT / "work.html", HERE / "work.html"):   # T-64: the log is on work.html
        page = f.read_text(encoding="utf-8")
        built = re.search(r"<!-- studio\.py (\S+) ", page)
        if not built or built.group(1) != TODAY.isoformat():
            print(f"skip  (b) {f.relative_to(ROOT)} was built on {built.group(1) if built else '?'}, not 2026-12-02")
            continue
        items = route(page)
        line(sum(1 for k, *_ in items if k == "h") == 1, f"(b) {f.relative_to(ROOT)}: one note")
        placed(items, str(f.relative_to(ROOT)))


def check_c(hol):
    _, sh = studio.load()
    extra = [{"date": d, "project": "site", "line": f"A made-up line for {d}."} for d in ("2026-11-29", "2026-11-28", "2026-11-27")]
    copy = json.loads(json.dumps(sh))
    i = next(k for k, e in enumerate(copy["entries"]) if e["date"] < "2026-11-27")
    copy["entries"][i:i] = extra
    with tempfile.TemporaryDirectory() as t:                  # a copy on disk, read back the way load() reads
        p = pathlib.Path(t) / "shipped.json"
        p.write_text(json.dumps(copy, ensure_ascii=False, indent=2), encoding="utf-8")
        copy = json.loads(p.read_text(encoding="utf-8"))
    notes = notes_for(copy, TODAY, hol)
    line(notes == [], f"(c) a line on each day Nov 27, 28 and 29: notes {[(n['id'], n['date']) for n in notes]}")
    st, _ = studio.load()
    line(not any(k == "h" for k, *_ in route(studio.build(st, copy, TODAY, hol))), "(c) and the page draws none")


def check_d(hol):
    st, sh = studio.load()
    day = D(2026, 11, 29)
    notes = notes_for(sh, day, hol)
    line(notes == [], f"(d) today 2026-11-29, the window not over: notes {[(n['id'], n['date']) for n in notes]}")
    line(not any(k == "h" for k, *_ in route(studio.build(st, sh, day, hol))), "(d) and the page draws none")


def counts(page):
    """Every number a reader is given about the log, as the page has it."""
    out = {}
    m = re.search(r"<strong>(\d+)</strong> things? finished since ([A-Z][a-z]{2} \d+(?:, \d{4})?)</p>", page)
    out["finished since"] = m.groups() if m else None
    out["buttons"] = re.findall(r'data-f="([^"]+)"[^>]*>.*?<span class="n">(\d+)</span></button>', page)
    m = re.search(r">See all (\d+)</button>", page)
    out["see all"] = m.group(1) if m else None
    m = re.search(r'<figure class="wk">.*?</figure>', page, re.S)
    out["week strip"] = m.group(0) if m else None
    items = route(page)
    out["lines"] = sum(1 for k, *_ in items if k == "p")
    out["8 newest"] = [d for k, _, rest, d in items if k == "p" and "data-more" not in rest]
    out["front"] = [d for k, _, rest, d in items if 'class="front"' in rest]
    return out


def check_e(hol):
    st, sh = studio.load()
    with_notes = studio.build(st, sh, TODAY, hol)
    without = studio.build(st, sh, TODAY, ())
    a, b = counts(with_notes), counts(without)
    for k in a:
        shown = a[k] if k != "week strip" else f"{len(a[k] or '')} characters"
        line(a[k] == b[k] and a[k] not in (None, [], ""), f"(e) {k}: the same with and without the notes ({shown})")
    line(a["finished since"][0] == a["see all"] == dict(a["buttons"])["all"] == str(a["lines"]),
         f'(e) the count, "See all" and the All button all count the {a["lines"]} lines, not the notes')
    n, since = studio.log_count(TODAY)
    line((str(n), since) == a["finished since"], f"(e) Local's line counts the same: {n} things shipped since {since}")
    notes_li = re.findall(r'\n      <li data-h="[^"]+"[^>]*>.*?</li>', with_notes)
    line(len(notes_li) == 1 and with_notes.replace(notes_li[0], "") == without,
         f"(e) the page with the notes, each note's li taken out, is the page without them ({len(notes_li)} taken out)")


HARNESS = r"""
const cases = JSON.parse(process.argv[2]);
const src = process.argv[3];
const out = {};
for (const [name, c] of Object.entries(cases)) {
  const lis = c.items.map(([k, id]) => {
    const at = k === 'p' ? {'data-p': id} : {'data-h': id};
    return {hidden: false, getAttribute: a => (a in at ? at[a] : null), hasAttribute: a => a in at,
            classList: {remove() {}, add() {}}};
  });
  const sec = {classList: {add() {}}};
  const ol = {children: lis, closest: () => sec};
  const b = {hidden: false, textContent: '', setAttribute() {}, addEventListener(e, f) { this.click = f; },
             getBoundingClientRect: () => ({top: 1, bottom: 2}), scrollIntoView() {}};
  const chips = ['all', ...new Set(c.items.filter(([k]) => k === 'p').map(([, id]) => id))].map(f => ({
    getAttribute: a => (a === 'data-f' ? f : null), setAttribute() {}, addEventListener(e, fn) { this.click = fn; }, f}));
  global.innerHeight = 800;
  global.document = {getElementById: id => (id === 'log' ? ol : id === 'log-all' ? b : null),
                     querySelectorAll: s => (s === '#log-f .chip' ? chips : [])};
  eval(src);
  const look = () => ({shown: lis.map((li, i) => li.hidden ? null : i).filter(i => i !== null), button: b.hidden ? null : b.textContent});
  const r = {all: look()};
  for (const ch of chips.slice(1)) { ch.click(); r[ch.f] = look(); }
  chips[0].click(); b.click(); r.open = look();
  out[name] = r;
}
console.log(JSON.stringify(out));
"""


def check_f(hol):
    st, sh = studio.load()
    real = [(k, i) for k, i, _, _ in route(studio.build(st, sh, TODAY, hol))]
    # A made-up route: a note under the 9th line (past the 8 newest), and one at the top with no line above it.
    deep = [("h", "christmas")] + [("p", "site")] * 9 + [("h", "thanksgiving")] + [("p", "tools")] * 2
    cases = {"real": {"items": real}, "deep": {"items": deep}}
    with tempfile.TemporaryDirectory() as t:
        h = pathlib.Path(t) / "h.js"
        h.write_text(HARNESS, encoding="utf-8")
        r = subprocess.run(["node", str(h), json.dumps(cases), studio.SCRIPT], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        line(False, "(f) the filter script ran in node: " + r.stderr.strip()[-300:])
        return
    res = json.loads(r.stdout)
    note = next(i for i, (k, _) in enumerate(real) if k == "h")
    lines = sum(1 for k, _ in real if k == "p")
    R = {k: v["shown"] for k, v in res["real"].items()}
    RB = {k: v["button"] for k, v in res["real"].items()}
    # T-98: the nightly log pushes the note's line past the 8 newest, and the note goes with it, so what shows is worked out here.
    newest = [i for i, (k, _) in enumerate(real) if k == "p"][:8]
    due = newest + ([note] if note - 1 in newest else [])
    line(real[note - 1][0] == "p" and R["all"] == sorted(due),
         f"(f) real, All: the 8 newest lines show{', and the note under its line' if note in due else '; the note is folded away with its line'} ({len(R['all'])} items)")
    line(RB["all"] == f"See all {lines}", f'(f) real, All: the button says "See all {lines}" ({RB["all"]})')
    others = [k for k in R if k not in ("all", "open")]
    line(bool(others) and all(note not in R[k] for k in others), f"(f) real: under each project's filter the note is hidden ({', '.join(others)})")
    line(len(R["open"]) == len(real) and RB["open"] == "Show fewer",
         f"(f) real, All, open: every line and the note show ({len(R['open'])} of {len(real)}), the button says {RB['open']}")
    S = {k: v["shown"] for k, v in res["deep"].items()}
    SB = {k: v["button"] for k, v in res["deep"].items()}
    line(0 in S["all"] and 10 not in S["all"] and SB["all"] == "See all 11",
         f"(f) made up, All: the top note shows; the note under the 9th line waits with it; \"See all 11\" ({S['all']}, {SB['all']})")
    line(10 in S["open"] and len(S["open"]) == len(deep), f"(f) made up, All, open: both notes show ({len(S['open'])} of {len(deep)})")
    line(S["site"] == list(range(1, 9)) and S["tools"] == [11, 12],
         f"(f) made up, a filter: no note; site shows its 8 newest, tools its 2 ({S['site']}, {S['tools']})")


if __name__ == "__main__":
    hol = studio.load_holidays()
    check_a(hol)
    check_b(hol)
    check_c(hol)
    check_d(hol)
    check_e(hol)
    check_f(hol)
    print(f"{'ALL AS STATED' if not bad else str(len(bad)) + ' WRONG'}")
    sys.exit(1 if bad else 0)
