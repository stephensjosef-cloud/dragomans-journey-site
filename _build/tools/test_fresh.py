#!/usr/bin/env python3
"""The freshness check (T-78, FRESH-1, Dec 15, 2026).

Josef, Dec 14, 2026, 10:09 PM, reading the live site on his phone: "The 44 things and December 8th,
two things that got stale really fast. We need to find all the points that do this, and put in
place things that will keep it all fresh."

    python3 tools/test_fresh.py [FOLDER]                     (from _build/; FOLDER defaults to the repo root)
    python3 tools/test_fresh.py [FOLDER] --due [--today YYYY-MM-DD]

Python 3's standard library only (the nightly job runs it with no Pillow, Playwright, Node or network).
It reads the built pages, skipping the stubs tools/moved.py lists, and _build/freshness.json.

1. The tripwire. Each page's visible text (no script, style or head), line by line, is searched for every
   claim that can go stale: dates (a month name with a day, YYYY-MM-DD, a year 2024 or later), counts and
   amounts ("<number> things", "over <n>", "about <n>", "~<n>", "<n>%", "$<n> million" and the like) and
   time words ("right now", "currently", "for now", "this week", "today", "latest", "since", "updated",
   "in testing" and the rest of TIME_WORDS). Every hit must be covered by an item for that page whose
   "text" is in the line or whose "pattern" matches it. An uncovered hit fails with the page and the line.
2. Every item's text or pattern must still be found on its page: one that is gone fails ("listed but gone").
3. Terms: the item terms-updated keeps a sha256 of terms.json without its "updated" field, and its text is
   that "updated" line. If the words change and the date does not, it fails; when both change, move the
   item's text and sha256 to the new ones.
4. Each item is well formed for its kind (live, recheck, event, durable; see freshness.json's "_about").

Without --due it prints one line per failure and exits 1 if there is any, 0 with one PASS line.
With --due it prints one line per recheck item that is due as of --today (Los Angeles today by default)
and exits 0 whatever is due.
"""
import argparse
import datetime
import hashlib
import html.parser
import json
import os
import pathlib
import re
import sys

TOOLS = pathlib.Path(__file__).resolve().parent
HERE = TOOLS.parent                  # _build/
ROOT = HERE.parent                   # the repo root, the public site
FRESH = HERE / "freshness.json"
TERMS = HERE / "terms.json"
sys.path.insert(0, str(TOOLS))

KINDS = ("live", "recheck", "event", "durable")

MONTHS = (r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|"
          r"Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)")
NUM = r"\d[\d,]*(?:\.\d+)?"
UNITS = (r"(?:things?|tests?|days?|weeks?|months?|years?|hours?|hrs?|minutes?|mins?|seconds?|secs?|"
         r"lines?|people|users?|visitors?|customers?|clients?|businesses|owners?|reels?|videos?|posts?|"
         r"apps?|tools?|pages?|sites?|screens?|testers?|players?|birders?|games?|recipes?|scams?|"
         r"projects?|products?|ships?|items?|times?|calls?|emails?|messages?|reviews?|stars?|"
         r"steps?|questions?|sessions?|students?|kids|children|families|million|billion|thousand|percent)")
TIME_WORDS = ("right now", "currently", "for now", "this week", "this month", "this year", "today",
              "tonight", "latest", "newest", "soon", "so far", "to date", "as of", "since",
              "last checked", "checked", "updated", "in testing", "coming", "recently", "new this",
              "just launched", "yet")
HITS = [
    ("date", re.compile(r"\b" + MONTHS + r"\.? \d{1,2}(?:st|nd|rd|th)?\b")),
    ("date", re.compile(r"\b\d{4}-\d{2}-\d{2}\b")),
    ("date", re.compile(r"(?<![\d$.,])\b20(?:2[4-9]|[3-9]\d)\b(?![\d,])")),
    ("count", re.compile(r"(?i)(?<![\w-])\$?" + NUM + r"\+?\s(?:\w+\s)?" + UNITS + r"\b")),
    ("count", re.compile(r"(?i)\b(?:over|about|around|nearly|almost|more than|fewer than|less than|under|"
                         r"up to|at least|roughly)\s\$?" + NUM)),
    ("count", re.compile(r"~\s?\$?" + NUM)),
    ("count", re.compile(NUM + r"\s?%")),
    ("time", re.compile(r"(?i)\b(?:" + "|".join(re.escape(w) for w in TIME_WORDS) + r")\b")),
]

BLOCK = {"p", "div", "li", "ul", "ol", "dl", "dt", "dd", "h1", "h2", "h3", "h4", "h5", "h6", "br", "tr",
         "td", "th", "table", "section", "article", "header", "footer", "main", "nav", "aside", "figure",
         "figcaption", "blockquote", "pre", "form", "fieldset", "legend", "label", "button", "option",
         "select", "textarea", "summary", "details", "hr", "title", "caption", "address"}
SKIP = {"script", "style", "head", "template", "noscript"}
VOID = {"br", "hr", "img", "input", "meta", "link", "source", "wbr", "area", "base", "col", "embed",
        "param", "track"}


class Lines(html.parser.HTMLParser):
    """A page's visible text, one line per block, whitespace collapsed (no-break spaces too)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines, self.buf, self.skip = [], [], 0

    def flush(self):
        t = re.sub(r"\s+", " ", "".join(self.buf)).strip()
        if t:
            self.lines.append(t)
        self.buf = []

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
        elif tag in BLOCK:
            self.flush()
        else:
            self.buf.append(" ")         # an inline tag's edge reads as a space, so side-by-side words don't run together

    def handle_startendtag(self, tag, attrs):
        if tag in BLOCK:
            self.flush()

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
        elif tag in BLOCK:
            self.flush()
        else:
            self.buf.append(" ")

    def handle_data(self, data):
        if not self.skip:
            self.buf.append(data)

    def close(self):
        super().close()
        self.flush()


def page_lines(path):
    p = Lines()
    p.feed(path.read_text(encoding="utf-8"))
    p.close()
    return p.lines


def pages(folder):
    import moved
    found = sorted(f.name for f in folder.glob("*.html") if f.name not in moved.MOVED)
    return found


def hits(line):
    out = []
    for kind, rx in HITS:
        out += [(kind, m.group(0)) for m in rx.finditer(line)]
    return out


def covers(item, line):
    if "pattern" in item:
        return re.search(item["pattern"], line) is not None
    return item["text"] in line


def la_today():
    import studio
    return studio.la_today()


def well_formed(item, fails):
    iid = item.get("id", "?")
    need = ["id", "page", "kind", "source", "why"]  # every item
    for k in need:
        if not item.get(k):
            fails.append(f"item {iid}: no {k}")
    if ("text" in item) == ("pattern" in item):
        fails.append(f"item {iid}: needs a text or a pattern, not both")
    kind = item.get("kind")
    if kind not in KINDS:
        fails.append(f"item {iid}: kind must be one of {', '.join(KINDS)}")
    if kind in ("live", "recheck", "event") and not item.get("how"):
        fails.append(f"item {iid}: a {kind} item needs a how")
    if kind == "live" and ("checked" in item or "next_due" in item or "every_days" in item):
        fails.append(f"item {iid}: a live item has no dates")
    if kind == "event" and not item.get("event"):
        fails.append(f"item {iid}: an event item needs its event")
    if kind == "recheck":
        try:
            datetime.date.fromisoformat(item.get("checked", ""))
        except ValueError:
            fails.append(f"item {iid}: a recheck item needs checked as YYYY-MM-DD")
        if ("every_days" in item) == ("next_due" in item):
            fails.append(f"item {iid}: a recheck item needs every_days or next_due, not both")
        elif "next_due" in item:
            try:
                datetime.date.fromisoformat(item["next_due"])
            except ValueError:
                fails.append(f"item {iid}: next_due must be YYYY-MM-DD")
        elif not (isinstance(item["every_days"], int) and item["every_days"] > 0):
            fails.append(f"item {iid}: every_days must be a whole number of days")


def terms_hash():
    """(sha256 of terms.json without its "updated" field, that field)."""
    data = json.loads(TERMS.read_text(encoding="utf-8"))
    updated = data.pop("updated", None)
    words = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(words.encode("utf-8")).hexdigest(), updated


def check(folder, fresh):
    fails = []
    items = fresh["items"]
    ids = [i.get("id") for i in items]
    for d in sorted(set(x for x in ids if ids.count(x) > 1)):
        fails.append(f"item {d}: id used twice")
    for item in items:
        well_formed(item, fails)
    names = pages(folder)
    for item in items:
        if item.get("page") not in names:
            fails.append(f"item {item.get('id')}: no page {item.get('page')}")
    for name in names:
        lines = page_lines(folder / name)
        mine = [i for i in items if i.get("page") == name and ("text" in i or "pattern" in i)]
        for ln in lines:
            for kind, word in hits(ln):
                if not any(covers(i, ln) for i in mine):
                    fails.append(f"not listed: {name}: {kind} \"{word}\" in: {ln}")
                    break
        for i in mine:
            if not any(covers(i, ln) for ln in lines):
                fails.append(f"listed but gone: {i['id']}")
    t = next((i for i in items if i.get("id") == "terms-updated"), None)
    if not t or not t.get("sha256"):
        fails.append("freshness.json has no terms-updated item with its sha256")
    else:
        h, updated = terms_hash()
        if h != t["sha256"] and updated == t.get("text"):
            fails.append("terms: terms.json's words changed but its updated date did not")
        elif h != t["sha256"]:
            fails.append("terms: terms.json's words and date changed; move terms-updated's text and sha256 "
                         "to the new ones once the page is right")
    return fails


def due(fresh, today):
    out = []
    for i in fresh["items"]:
        if i.get("kind") != "recheck":
            continue
        checked = datetime.date.fromisoformat(i["checked"])
        what = i.get("text") or i.get("pattern", "")
        if "every_days" in i:
            when = checked + datetime.timedelta(days=i["every_days"])
            tail = f"(checked {i['checked']}, every {i['every_days']} days)"
        else:
            when = datetime.date.fromisoformat(i["next_due"])
            tail = f"(checked {i['checked']}, next due {i['next_due']})"
        if when <= today:
            out.append(f"DUE {i['id']}: {i['page']}, '{what[:60]}' {tail}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Every date, count, status and time word on the site is listed in freshness.json.")
    ap.add_argument("folder", nargs="?", default=str(ROOT))
    ap.add_argument("--due", action="store_true")
    ap.add_argument("--today")
    args = ap.parse_args(argv)
    fresh = json.loads(FRESH.read_text(encoding="utf-8"))
    if args.due:
        today = datetime.date.fromisoformat(args.today) if args.today else la_today()
        for d in due(fresh, today):
            print(d)
        return 0
    folder = pathlib.Path(args.folder).resolve()
    fails = check(folder, fresh)
    for f in fails:
        print("FAIL " + f)
    n = len(pages(folder))
    if fails:
        print(f"test_fresh: {len(fails)} failures on {n} pages")
        return 1
    kinds = {k: sum(1 for i in fresh["items"] if i["kind"] == k) for k in KINDS}
    print(f"PASS test_fresh: {n} pages, {len(fresh['items'])} items ("
          + ", ".join(f"{v} {k}" for k, v in kinds.items()) + "), every stale-prone line listed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
