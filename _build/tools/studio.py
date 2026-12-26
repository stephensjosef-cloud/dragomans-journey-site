#!/usr/bin/env python3
"""The Work page, with the public build log on it (trip item T-08, Nov 11, 2026; T-64, Dec 7, 2026).

    cd _build/tools && python3 studio.py ..

Writes _build/work.html from _build/work.json (the Work page's own words: its headline,
filter buttons, cards and closing call), _build/studio.json (the products, the app
pictures, the shelf) and _build/shipped.json (the dated build log, newest first), with
the shared header and footer from chrome.py. Every word on the page comes from those
files, and the holiday notes' words from _build/holidays.json (T-61); this script adds
only numbers, dates and arrows. No later pass rewrites a word of it (plain.py, intent.py
and voice2.py have no edit on work.html).

T-64 (MERGE-1, Josef's ruling Dec 6, 2026): Studio and Work are one page, work.html, top to
bottom: Work's headline; the scoreboard (the count, the weeks, the newest line and its date,
"See the whole log" down to the log); Work's filter buttons and cards, Deepcuts right after
Bird League, each app's pictures on its own card (app_groups()), each card whose project has
a line showing carrying "Latest, <date>: <line>" under its sentence, and the free tools'
Latest line before the free tools; the full log, "Shipped lately", under id="shipped"; the
ChuckleFits shelf; Work's "Yours could be next". studio.html and the old studio-<id>.html
addresses are stubs that forward to work.html (tools/moved.py). tools/board.py rebuilds
work.html each night through this script.

Rules:
- A product with a non-null "gate" does not render, and neither do its log lines.
- A product whose "what" is null prints no description line on its card (T-30): its
  description lives on work.html, and the card keeps its name, pill, proof and links.
- Log lines older than 120 days (America/Los_Angeles) drop off at build time, by whole
  weeks since T-66: a line stays while its week's Monday is within the 120 days.
  The count over the log ("<n> things finished since <date>") counts the lines
  that are left, so it always agrees with the list under it.
- "Shipped lately" shows the 8 newest; "See all <N>" reveals the rest in place.
  With scripts off every line shows (T-42).
- Each log line carries a small label: its project's product name, a name from
  studio.json's "labels" (T-42), or the site's own address for project "site".
- The look (T-42, Nov 22, 2026): the log is a route, a dashed line with a dot per line
  in its project's color (MARKS), the newest the front; above it a strip of lines per
  week from the oldest line's week (strip_svg(), no script) and a filter button per project (filters(), SCRIPT).
  tools/board.py rebuilds these pages alone for a new line.
- Since T-64 studio.json's "hero" (kicker, h1, intro, ledes) shows nowhere: the page's head and
  headline are work.json's.
- A join list is a small form (T-10): an email field and the list's button.
  It posts {form: "list", fields: {email, list}} to the intake Worker the same
  way start.html does (honeypot, time since load), says "You're on the list"
  when the Worker answers ok, and otherwise opens the mailto it used before,
  subject "List: <product name>". That mailto is also the form's action, so
  the box still works with scripts off. Its count shows only at 10 or more.

Product pages (T-09) are gone (T-57, Dec 1, 2026), and since T-64 so is studio.html: Bird
League and Deepcuts are cards on work.html (#birdleague, #deepcuts), their join boxes kept;
the old addresses are stubs that forward there (tools/moved.py). product_pages() stays,
empty, so og.py, build.py (sitemap) and enhance.py, which take the page list from it, need
no change. Nothing here deletes a file.

Pictures (T-26): studio.json's "gallery" and the images in _build/assets/gallery/. Since
T-64 a work.json card's "gallery" names the gallery app whose pictures sit on that card.

Shelf (T-27): the ChuckleFits card's products, from that product's "shelf" in
studio.json and the photos in _build/assets/shelf/ (see shelf()).

Holiday notes (T-61, Dec 2, 2026):
- _build/holidays.json holds six holidays: each one's id, its note's words, how to find
  its day in any year, and the window of days around it. Its words are fixed; nothing
  here writes them, and the nightly build log job never touches the file.
- A note shows when its window ended before today, its day is on or after the oldest
  log line showing, and its window holds two or more days in a row with no log line
  showing (holiday_notes()). The note's date is the holiday's day.
- It sits in the log by date, newest first, above every line of its own date: an li with
  data-h and no data-p, the date, the words, no label (note_item()). NOTE_CSS gives it the
  line's type in the muted ink and no dot on the route. It is never the front.
- A note is never counted: not in the count, the filter buttons, the week strip, "See all",
  the 8 newest, or Local's "things shipped since" line. With scripts on it shows under All
  only, when the line just above it shows; with scripts off every note shows.
- holidays.json is in fingerprint(), so enhance.py asks for a rerun when it changes.
  tools/board.py draws the notes too, because it runs this script.

enhance.py copies work.html into the site, and refuses to if any of the four JSON
files changed since this script last ran.
"""
import datetime
import hashlib
import html
import json
import math
import pathlib
import sys
from urllib.parse import quote

import botcheck                      # T-103: the bot check the forms share
import zoom                          # T-44: the picture viewer, shared with enhance.py (work.html)

HERE = pathlib.Path(__file__).resolve().parent.parent      # _build/
STUDIO = HERE / "studio.json"
SHIPPED = HERE / "shipped.json"
HOLIDAYS = HERE / "holidays.json"        # T-61: the holiday notes' fixed words
WORK = HERE / "work.json"                # T-64: the Work page's own words
EMAIL = "hello@dragomansjourney.com"
KEEP_DAYS = 120
FIRST = 8
COUNT_FROM = 10
SITE_LABEL = "dragomansjourney.com"      # label for project "site": the site's own address
ENDPOINT = "https://dj-intake.stephens-josef.workers.dev/"   # the intake Worker, same as start.html (T-10)
JOINED = "You're on the list"            # a join box after the Worker says ok (T-10)
REFUSED = "That email didn't go through. Check it and try again."   # T-66 (H2-02): a join box whose email is refused

# T-63 (Dec 6, 2026, LAUNCH-BL-1): Bird League's launch switch. The one copy of the flag is
# "launched" on studio.json's birdleague product; voice2.py reads it through launched() too, for
# Local's REAL RESULTS row and the Work card, so the three pages can't disagree. false: every word
# and the join box exactly as before. true: the status pill says LAUNCH_STATUS and the join box
# becomes one link, LAUNCH_LINK, to "app_store" (same tab, the site's outbound link, a.go and the
# arrow). The build stops if the flag is missing or isn't true or false, or if it is true and
# "app_store" isn't an App Store address. Flipped on launch day only after the App Store page
# loads from outside; Android stays out until Google Play production is live (a later switch).
LAUNCH_ID = "birdleague"
LAUNCH_STATUS = "On the App Store for iPhone"
LAUNCH_LINK = "Get it on the App Store"
APP_STORE = "https://apps.apple.com/"


def la_today():
    """Today in America/Los_Angeles, with or without a time zone database."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("America/Los_Angeles")).date()
    except Exception:
        # US Pacific: UTC-7 from the second Sunday in March, 2 AM, to the first Sunday in November, 2 AM.
        now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
        y = now.year
        mar = datetime.datetime(y, 3, 8 + (6 - datetime.date(y, 3, 8).weekday()) % 7, 10)   # 2 AM PST in UTC
        nov = datetime.datetime(y, 11, 1 + (6 - datetime.date(y, 11, 1).weekday()) % 7, 9)  # 2 AM PDT in UTC
        return (now - datetime.timedelta(hours=7 if mar <= now < nov else 8)).date()


def load():
    return (json.loads(STUDIO.read_text(encoding="utf-8")),
            json.loads(SHIPPED.read_text(encoding="utf-8")))


def load_holidays():
    """T-61: the holidays from holidays.json, read the way load() reads the other two files."""
    hol = json.loads(HOLIDAYS.read_text(encoding="utf-8"))["holidays"]
    assert len({h["id"] for h in hol}) == len(hol), "holidays.json: two holidays share an id"
    for h in hol:
        assert "\u2014" not in h["note"], "em dash in holidays.json: " + h["note"]
    return hol


def fingerprint():
    # Line endings don't count, so a Windows checkout and a Linux one agree.
    data = "\0".join(f.read_text(encoding="utf-8").replace("\r\n", "\n") for f in (STUDIO, SHIPPED, HOLIDAYS, WORK))
    h = hashlib.sha256(data.encode("utf-8"))
    return h.hexdigest()[:16]


def labels(studio):
    """Each project's label: its product's name, a name from studio.json's "labels" (T-42: a
    project with no product card, like Birdsighted), or the site's own address for "site"."""
    out = {p["id"]: p["name"] for p in studio["products"] if p.get("gate") is None}
    out.update(studio.get("labels") or {})
    out["site"] = SITE_LABEL
    return out


def gated(studio):
    return {p["id"] for p in studio["products"] if p.get("gate") is not None}


def album_shown(studio):
    return any(p["id"] == "album" and p.get("gate") is None for p in studio["products"])


def hero_lede(studio):
    """The hero names the album only while the album card shows (approved Nov 11, 2026)."""
    hero = studio["hero"]
    return hero["lede"] if album_shown(studio) else hero["lede_album_gated"]


def visible(studio, shipped, today):
    """Log lines that show: not from a gated product, not older than 120 days. Newest first.
    T-66 (H2-29, Dec 7, 2026): the cut falls on the Monday of the week 120 days back, the same Monday the count's
    "since" date and the week strip start from, so the count always matches the lines since its date."""
    cut = monday(today - datetime.timedelta(days=KEEP_DAYS))
    hide = gated(studio)
    names = labels(studio)
    rows = []
    for e in shipped["entries"]:
        d = datetime.date.fromisoformat(e["date"])
        if e["project"] in hide or d < cut:
            continue
        assert e["project"] in names, f'shipped.json: no product or label for project "{e["project"]}"'
        assert "—" not in e["line"], "em dash in shipped.json: " + e["line"]
        rows.append(dict(e, day=d, label=names[e["project"]]))
    rows.sort(key=lambda r: r["day"], reverse=True)          # stable: file order kept within a day
    return rows


def short_date(d, today):
    s = f"{d.strftime('%b')} {d.day}"
    return s if d.year == today.year else f"{s}, {d.year}"


def numbers(rows):
    return len(rows), min(r["day"] for r in rows)


def count_since(rows, today):
    """(n, "Oct 5"): the count over the build log and the day it counts from, the Monday of the
    oldest line's week (T-48 E8). The one place both are worked out: studio.html's count (build())
    and, T-57, Local's line "<n> things shipped since <date>" (log_count()), so the two can't drift."""
    n, oldest = numbers(rows)
    return n, short_date(monday(oldest), today)


def log_count(today=None):
    """count_since() for today's log, as studio.html shows it when built the same day."""
    today = today or la_today()
    studio, shipped = load()
    return count_since(visible(studio, shipped, today), today)


def t(s):
    return html.escape(s, quote=False)


def a(s):
    return html.escape(s, quote=False).replace('"', "&quot;")


def log_item(r, today, more=False, label=True, front=False):
    """One waypoint on the route (T-42): data-p names its project (its dot's color and the
    filters); the newest line is the front; data-more marks a line past the 8 newest."""
    cls = ' class="front"' if front else ''
    return (f'\n      <li data-p="{a(r["project"])}"{cls}{" data-more" if more else ""}>'
            f'<time class="mono" datetime="{r["date"]}">{short_date(r["day"], today)}</time>'
            + (f'<span class="proj">{t(r["label"])}</span>' if label else '')
            + f'<span class="line">{t(r["line"])}</span></li>')


# T-61 (Dec 2, 2026): holiday notes, from holidays.json. A holiday's "day" is a fixed date
# ({"month", "date"}) or the nth weekday of a month ({"month", "weekday", "nth"}, nth 1 to 4
# or "last"); its "window" runs days_before the day to days_after it, both included.
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def holiday_day(h, year):
    """The holiday's day in that year."""
    d = h["day"]
    if "date" in d:
        return datetime.date(year, d["month"], d["date"])
    wd = WEEKDAYS.index(d["weekday"])
    if d["nth"] == "last":
        nxt = datetime.date(year + 1, 1, 1) if d["month"] == 12 else datetime.date(year, d["month"] + 1, 1)
        last = nxt - datetime.timedelta(days=1)
        return last - datetime.timedelta(days=(last.weekday() - wd) % 7)
    first = datetime.date(year, d["month"], 1)
    return first + datetime.timedelta(days=(wd - first.weekday()) % 7 + 7 * (int(d["nth"]) - 1))


def holiday_window(h, year):
    """(first day, last day) of the holiday's window in that year, both included."""
    day = holiday_day(h, year)
    w = h["window"]
    return day - datetime.timedelta(days=w["days_before"]), day + datetime.timedelta(days=w["days_after"])


def holiday_notes(rows, today, holidays):
    """The notes that show for today's build, newest first: a holiday, in any year, whose window
    ended before today, whose day is on or after the oldest line showing, and whose window holds
    two or more days in a row with no line showing. A note's date is the holiday's day; since T-66 (H2-20,
    Dec 7, 2026), when that day has a line of its own, the first day of the first such stretch, so a note is
    never dated a day something shipped."""
    if not rows or not holidays:
        return []
    oldest = min(r["day"] for r in rows)
    logged = {r["day"] for r in rows}
    out = []
    for year in range(oldest.year, today.year + 1):
        for h in holidays:
            day = holiday_day(h, year)
            start, end = holiday_window(h, year)
            if end >= today or day < oldest:
                continue
            run = longest = 0
            first = None
            d = start
            while d <= end:
                run = 0 if d in logged else run + 1
                if run == 2 and first is None:
                    first = d - datetime.timedelta(days=1)
                longest = max(longest, run)
                d += datetime.timedelta(days=1)
            if longest >= 2:
                at = first if day in logged else day
                out.append({"id": h["id"], "note": h["note"], "day": at, "date": at.isoformat()})
    out.sort(key=lambda n: n["day"], reverse=True)
    return out


def note_item(n, today, more=False):
    """A holiday note on the route (T-61): data-h names the holiday, no data-p (no project, no
    dot, never in a filter's count), the date as a line has it, the words in the line's span.
    data-more when the line just above it is past the 8 newest, so it waits with that line."""
    return (f'\n      <li data-h="{a(n["id"])}"{" data-more" if more else ""}>'
            f'<time class="mono" datetime="{n["date"]}">{short_date(n["day"], today)}</time>'
            f'<span class="line">{t(n["note"])}</span></li>')


def log_items(rows, notes, today):
    """The route's items: every line, and each note above the lines of its own date (T-61); since T-66 (H2-20,
    Dec 7, 2026) below them, so a note never sits directly above a line from its own day."""
    out, k = [], 0
    for i, r in enumerate(rows):
        while k < len(notes) and notes[k]["day"] > r["day"]:
            out.append(note_item(notes[k], today, more=i > FIRST))   # the line above it is rows[i - 1]
            k += 1
        out.append(log_item(r, today, i >= FIRST, front=i == 0))
    for n in notes[k:]:                                                  # none: a note's day is never before the oldest line
        out.append(note_item(n, today, more=len(rows) > FIRST))
    return "".join(out)


# T-42 (Nov 22, 2026): each project's mark on the route, from DESIGN.md's palette, written in the
# old palette's names that theme.py turns into it (blue is kept as it is, theme.py's DATA_MARKS):
#   #16201C ink #17212B (13.41:1 on chart), #5A635D ink muted #4F5A63 (5.80:1),
#   #A93F17 orange text #A93F17 (5.07:1), #1C5FA8 blue (5.32:1).
# "ring" is a hollow dot, its 3px edge in the color, for the two projects with the fewest lines,
# so no two projects look alike. A project not listed gets DEFAULT_MARK. The label beside each
# line always names the project, so the color is never the only sign.
MARKS = {
    "birdleague": ("#1C5FA8", "dot"),
    "tools": ("#A93F17", "dot"),
    "deepcuts": ("#16201C", "dot"),
    "kids": ("#5A635D", "dot"),
    "site": ("#16201C", "ring"),
    "birdsighted": ("#1C5FA8", "ring"),
    "album": ("#A93F17", "ring"),
}
DEFAULT_MARK = ("#5A635D", "ring")


def marks_css(projects):
    """The dot (on the route and in the filter buttons) and the label color for each project."""
    out = []
    for pid in projects:
        color, kind = MARKS.get(pid, DEFAULT_MARK)
        sel = f'.log li[data-p="{pid}"]::after,.lf .dot[data-p="{pid}"]'
        out.append(sel + '{color:' + color + '}')
        if kind == "ring":
            out.append(sel + '{background:#F2EDE1;border:3px solid currentColor}')
        out.append(f'.log li[data-p="{pid}"] .proj{{color:{color}}}')
    return "\n".join(out) + "\n"


# T-61: a holiday note (note_item()): the line's type in the muted ink (#5A635D, which theme.py
# writes as #4F5A63), no dot (the dashed route runs on past it), and its words in the lines'
# column from 761 px (under that, a line's words already take the whole row). Only on a page with a note.
NOTE_CSS = ('.log li[data-h]::after{content:none}.log li[data-h] .line{color:#5A635D}'
            '@media (min-width:761px){.log li[data-h] .line{grid-column:3}}\n')


def monday(d):
    return d - datetime.timedelta(days=d.weekday())


def weeks(rows, today):
    """[(first day of the week, lines that week)], oldest first: from the week of the oldest line that shows (so at
    most the 120 days the log keeps; T-42 review: weeks from before the log began read as idle) to this week."""
    first, last = monday(min(r["day"] for r in rows)), monday(today)
    out, w = [], first
    while w <= last:
        out.append((w, sum(1 for r in rows if w <= r["day"] < w + datetime.timedelta(days=7))))
        w += datetime.timedelta(days=7)
    return out


SLOT, BAR, TOP, TALL, BASE = 16, 10, 16, 44, 62   # strip geometry, in the SVG's own units
SCALE = 1.5                                        # drawn at 1.5 px a unit, smaller only where it doesn't fit
NOW_Y, DATE_Y, HIGH = 88, 102, 106                 # T-43: "This week" under the mark, then the two dates, then the bottom
THIS_WEEK = "This week"                            # T-43, approved Nov 23, 2026
MONO_W = .6                                        # a JetBrains Mono character is .6 of its size wide


def strip_svg(rows, today):
    """The strip (T-42): one bar per week, its height the lines finished that week, the number
    over it; this week's bar in the accent with a mark under it. Drawn here, no script. The
    picture is hidden from screen readers; the list after it gives every week's count.
    T-43 (Nov 23, 2026): under the mark, "This week" in the accent's ink, right-aligned to the
    strip's end so it never clips; under it, one row in the quiet gray: the first week's date
    at the left edge, the last week's at the right, so the strip reads as a timeline."""
    wk = weeks(rows, today)
    top = max(n for _, n in wk)
    w = SLOT * len(wk)
    parts = [f'<svg class="wk-bars" viewBox="0 0 {w} {HIGH}" width="{w * SCALE:g}" height="{HIGH * SCALE:g}" aria-hidden="true" focusable="false">',
             f'<line x1="0" y1="{BASE + .75}" x2="{w}" y2="{BASE + .75}" stroke="#CFC6B2" stroke-width="1.5"/>',
             # a tick between weeks, so the empty ones read as weeks
             '<path d="' + "".join(f"M{i * SLOT}.5 {BASE + 1.5}v4" for i in range(len(wk) + 1)) + '" stroke="#CFC6B2" stroke-width="1"/>']
    for i, (d, n) in enumerate(wk):
        now = i == len(wk) - 1
        x = i * SLOT + (SLOT - BAR) / 2
        cx = i * SLOT + SLOT / 2
        fill = "#A93F17" if now else "#5A635D"
        if n:
            h = max(4, round(TALL * n / top))
            parts.append(f'<rect x="{x:g}" y="{BASE - h}" width="{BAR}" height="{h}" fill="{fill}"/>')
            bold = ' font-weight="700"' if now else ''
            ink = "#A93F17" if now else "#3B4540"
            parts.append(f'<text x="{cx:g}" y="{BASE - h - 4}" text-anchor="middle" fill="{ink}"{bold}>{n}</text>')
        else:                                   # T-42 second review: an empty week says 0, so it doesn't read as missing
            parts.append(f'<text x="{cx:g}" y="{BASE - 4}" text-anchor="middle" fill="#3B4540">0</text>')
        if now:
            parts.append(f'<path d="M{cx - 5:g} 75 L{cx:g} 67 L{cx + 5:g} 75 Z" fill="#A93F17"/>')
    # T-43: "This week", its right edge at the end of this week's slot (centring it would clip).
    parts.append(f'<text class="now" x="{w:g}" y="{NOW_Y}" text-anchor="end" fill="#A93F17">{THIS_WEEK}</text>')
    first, last = short_date(wk[0][0], today), short_date(wk[-1][0], today)
    # The first date shows when the two fit side by side with a gap of a slot (a log under a
    # few weeks old); the list for screen readers always has every week.
    if len(wk) > 1 and (len(first) + len(last)) * 10 * MONO_W + SLOT <= w:
        parts.append(f'<text class="d" x="0" y="{DATE_Y}" fill="#5A635D">{first}</text>')
    parts.append(f'<text class="d" x="{w:g}" y="{DATE_Y}" text-anchor="end" fill="#5A635D">{last}</text>')
    parts.append('</svg>')
    # T-99: the page is only drawn when the log moves, so once that week is over the label comes off.
    over = wk[-1][0] + datetime.timedelta(days=7)
    parts.append("<script>if(Date.now()>=new Date(%d,%d,%d))document.querySelector('.wk-bars .now').remove()</script>"
                 % (over.year, over.month - 1, over.day))
    sr = "".join(f'<li>{short_date(d, today)}: {n}</li>' for d, n in wk)
    return ('\n    <figure class="wk">'
            '\n      <figcaption>Finished each week</figcaption>'
            f'\n      {"".join(parts)}'
            f'\n      <ol class="sr">{sr}</ol>'
            '\n    </figure>')


def filters(rows):
    """One button per project with lines showing (its label and its count), and All first.
    Shown only with scripts on (the section's js class); STRIP_SCRIPT runs them."""
    count, label, order = {}, {}, []
    for r in rows:
        if r["project"] not in count:
            order.append(r["project"])
            count[r["project"]], label[r["project"]] = 0, r["label"]
        count[r["project"]] += 1
    order.sort(key=lambda p: -count[p])                       # stable: newest first among equals
    btns = [f'<button type="button" class="chip" data-f="all" aria-pressed="true" aria-controls="log">All <span class="n">{len(rows)}</span></button>']
    btns += [f'<button type="button" class="chip" data-f="{a(p)}" aria-pressed="false" aria-controls="log">'
             f'<span class="dot" data-p="{a(p)}" aria-hidden="true"></span>{t(label[p])} <span class="n">{count[p]}</span></button>'
             for p in order]
    return ('\n    <div class="lf" id="log-f" role="group" aria-labelledby="log-h">\n      '
            + "\n      ".join(btns) + '\n    </div>'), order


def product_pages(studio):
    """T-57: no product has a page of its own any more (see the top of this file)."""
    return []


def join_button(p):
    """The join box (T-10): email field and the list's button, posted by JOIN_SCRIPT."""
    lst = p["list"]
    subject = quote(f'List: {p["name"]}', safe="")
    out = [f'<form class="jf" data-list="{a(lst["id"])}" action="mailto:{EMAIL}?subject={subject}" method="post" enctype="text/plain">'
           '<div class="hp" aria-hidden="true"><label>Website <input name="website" tabindex="-1" autocomplete="off"></label></div>'
           '<label class="jf-e"><span>Email</span><input name="email" type="email" autocomplete="email" required></label>'
           f'<button type="submit" class="btn hot">{t(lst["button"])}</button>'
           '<div class="jf-ok" role="status"></div></form>']
    if lst.get("count", 0) >= COUNT_FROM:
        out.append(f'<span class="count">{lst["count"]} people on the list</span>')
    return out


def launched(p):
    """T-63: the launch switch on one product, checked. Only Bird League has one; any other
    product is never launched here."""
    if p["id"] != LAUNCH_ID:
        return False
    if "launched" not in p or not isinstance(p["launched"], bool):
        got = json.dumps(p["launched"]) if "launched" in p else "missing"
        raise SystemExit(f'studio.json: Bird League\'s "launched" must be true or false (the launch switch, T-63); it is {got}. '
                         'Set it to false until launch day.')
    if p["launched"] and not (isinstance(p.get("app_store"), str) and p["app_store"].startswith(APP_STORE)):
        raise SystemExit(f'studio.json: Bird League is "launched" but its "app_store" is {json.dumps(p.get("app_store"))}, '
                         f'not an App Store address ({APP_STORE}...). Put the App Store link in "app_store", or set "launched" back to false.')
    return p["launched"]


def launch(studio):
    """T-63: Bird League's launch switch, from studio.json as load() read it. voice2.py calls this."""
    found = [p for p in studio["products"] if p["id"] == LAUNCH_ID]
    if len(found) != 1:
        raise SystemExit(f'studio.json: {len(found)} products with the id "{LAUNCH_ID}", expected 1 (the launch switch, T-63)')
    return launched(found[0])


def status(p):
    """T-63: a product's status pill words, the launch words once it's launched."""
    return LAUNCH_STATUS if launched(p) else p["status"]


def store_link(p):
    """T-63: what takes the join box's place once Bird League is launched: one link, same tab."""
    return f'<a class="go" href="{a(p["app_store"])}">{t(LAUNCH_LINK)} ↗</a>'


def product_card(p, wide=False):
    feature = bool(p.get("image"))
    parts = [f'<h2>{t(p["name"])}</h2>',
             f'<div class="meta"><span class="pill">{t(status(p))}</span></div>']
    # T-30: a product whose "what" is null prints no line here; its description lives on work.html.
    if p.get("what"):
        parts.append(f'<p>{t(p["what"])}</p>')
    if p.get("proof"):
        parts.append(f'<p class="proof"><strong>{t(p["proof"])}</strong></p>')
    if p.get("shelf"):
        parts.append(shelf(p))
    acts = []
    if p.get("link"):
        href = p["link"]["href"]
        if p.get("link_tag"):                          # T-27: the shop link carries the tag
            href = href.rstrip("/") + "/?" + p["link_tag"]
        arrow = "↗" if href.startswith("http") else "→"
        acts.append(f'<a class="go" href="{a(href)}">{t(p["link"]["label"])} {arrow}</a>')
    if launched(p):                                   # T-63: the store link in the join box's place
        acts.append(store_link(p))
    elif p.get("list"):
        acts += join_button(p)
    if acts:
        parts.append('<div class="acts">' + "".join(acts) + '</div>')
    body = "\n        ".join(parts)
    if not feature:
        cls = "prod wide" if wide else "prod"
        return f'\n    <article class="{cls}" data-id="{a(p["id"])}">\n        {body}\n    </article>'
    img = zoom.link(f'<img src="{a(p["image"])}" width="1200" height="1331" loading="lazy" alt="{a(p["image_alt"] or "")}">',
                    a(p["image"]))                          # T-44: tap to see it big
    return (f'\n    <article class="prod feature" data-id="{a(p["id"])}">\n      <div class="fb">\n        {body}\n      </div>\n      {img}\n    </article>')


CSS = r"""
.stats{border-top:2px solid #16201C;border-bottom:1px solid #CFC6B2}
.stats p{margin:0;padding:18px 0;font-size:17px;color:#3B4540}
.stats strong{display:block;font-family:'Big Shoulders Display',Impact,sans-serif;font-weight:800;font-size:clamp(48px,5.4vw,68px);line-height:.9;color:#C2461B}
@media (max-width:760px){.stats p{padding:14px 0}}
.sec{display:flex;flex-direction:column;gap:18px;margin-top:24px}
.sec h2.big{font-size:clamp(38px,4.6vw,60px)}
.log{list-style:none;margin:0;padding:0}
.log li{position:relative;display:grid;grid-template-columns:5.5em 11em minmax(0,1fr);gap:2px 18px;align-items:baseline;padding:11px 0 11px 46px}
.log li::before{content:"";position:absolute;left:15px;top:25px;bottom:-25px;width:3px;background:repeating-linear-gradient(to bottom,#E8592B 0 10px,transparent 10px 18px)}
.log li::after{content:"";position:absolute;left:8px;top:16.5px;width:17px;height:17px;box-sizing:border-box;border-radius:50%;background:currentColor;color:#5A635D}
.log li.front::after{left:7px;top:15.5px;width:19px;height:19px;outline:2.5px solid currentColor;outline-offset:3px}
@media (prefers-reduced-motion:no-preference){.log li.front::after{animation:djpulse 1.6s ease-out .6s 1}}
@keyframes djpulse{from{box-shadow:0 0 0 0 currentColor}to{box-shadow:0 0 0 18px transparent}}
.log time{font-size:14px;color:#5A635D;white-space:nowrap}
.log .proj{justify-self:start;font-family:'Big Shoulders Display',Impact,sans-serif;font-weight:700;font-size:16px;color:#3B4540}
.log .line{font-size:17px}
.log li.front .line{font-size:20px;line-height:1.35;font-weight:500}
@media (max-width:760px){.log li{grid-template-columns:auto minmax(0,1fr);gap:0 14px;padding-left:40px}.log .line{grid-column:1/-1}
.log li::before{left:12px;top:24px;bottom:-24px}.log li::after{left:5px;top:15.5px}.log li.front::after{left:4px;top:14.5px}#log-all{margin-left:40px}}
#log-all{align-self:flex-start;margin-left:46px}
.log li:last-child::before,.log li.end::before{bottom:0}
.wk{margin:0;flex:0 1 auto;min-width:0;max-width:100%;display:flex;flex-direction:column;gap:4px}
.wk figcaption{font-family:'Big Shoulders Display',Impact,sans-serif;font-weight:600;font-size:17px;line-height:1.2;color:#3B4540}
.wk-bars{display:block;max-width:100%;height:auto;overflow:visible}
.wk-bars text{font-family:'JetBrains Mono',monospace;font-size:12px}
.wk-bars .d{font-size:10px}
.wk-bars .now{font-family:inherit;font-size:11px;font-weight:700}
.sr{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap;border:0}
.lf{display:none;flex-wrap:wrap;gap:8px}
.logsec.js .lf{display:flex}
.lf .chip{display:inline-flex;align-items:center;gap:8px;padding:0 14px;border-radius:2px}
@media (max-width:760px){.logsec.js .lf{flex-wrap:nowrap;overflow-x:auto;overscroll-behavior-x:contain;scrollbar-width:thin;padding:6px clamp(16px,4vw,48px) 8px 6px;margin:-6px calc(-1*clamp(16px,4vw,48px)) -8px -6px;-webkit-mask-image:linear-gradient(to right,#000 calc(100% - 36px),transparent);mask-image:linear-gradient(to right,#000 calc(100% - 36px),transparent)}
.lf .chip{flex:none;white-space:nowrap}}
.lf .n{font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:400}
.lf .dot{flex:none;width:12px;height:12px;box-sizing:border-box;border-radius:50%;background:currentColor}
.logsec.js:not(.ready) #log>li[data-more]{display:none}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.jf{flex:1 1 100%;display:flex;flex-wrap:wrap;align-items:flex-end;gap:10px 12px}
.jf-e{flex:1 1 220px;max-width:340px;display:flex;flex-direction:column;gap:6px}
.jf-e span{font-family:'JetBrains Mono',monospace;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#6B716A}
.jf-e input{min-height:48px}
.jf-ok{flex:1 1 100%;font-weight:700;color:#16201C}
.jf-ok:empty{display:none}
.jf.done .jf-e,.jf.done button{display:none}
.prods{display:grid;grid-template-columns:minmax(0,1fr);gap:18px}
@media (min-width:800px){.prods{grid-template-columns:repeat(2,minmax(0,1fr))}}
.prod{display:flex;flex-direction:column;gap:12px;padding:clamp(22px,2.6vw,30px);background:#FBF8F1;border:1.5px solid #CFC6B2;border-radius:2px}
.prod h2{margin:0;font-family:'Big Shoulders Display',Impact,sans-serif;font-weight:800;text-transform:uppercase;font-size:clamp(34px,3.4vw,44px);line-height:.95}
.prod p{margin:0;font-size:16px;color:#3B4540}
.prod .proof strong{color:#16201C}
.meta{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px}
.pill{display:inline-flex;align-items:center;min-height:28px;padding:0 12px;border-radius:999px;background:#16201C;color:#F2EDE1;font-size:13px;font-weight:600}
.acts{margin-top:auto;padding-top:8px;display:flex;flex-wrap:wrap;align-items:center;gap:10px 20px}
.prod a.go{display:inline-flex;align-items:center;min-height:44px;font-weight:700;text-decoration:none;color:#16201C}
.prod a.go:hover{color:#A93F17}
.count{font-size:14px;color:#5A635D}
.prod.wide{grid-column:1/-1}
.prod.feature{grid-column:1/-1;display:grid;grid-template-columns:minmax(0,1fr);gap:20px 36px;align-items:center}
.prod.feature .fb{display:flex;flex-direction:column;gap:12px}
.prod.feature .acts{margin-top:8px}
.prod.feature img{width:100%;height:auto;display:block;border:1.5px solid #CFC6B2;border-radius:2px;background:#F4EFE6}
@media (min-width:800px){.prod.feature{grid-template-columns:minmax(0,1.15fr) minmax(0,1fr)}}
"""

# The join boxes (T-10): post to the intake Worker the way start.html does, with
# its honeypot and its time since load; on any failure, open the box's mailto.
# T-66: a quick press waits out the Worker's 2.5 s check before sending (H2-01), a send with no
# answer in 20 s counts as failed (H2-03), spaces and one pair of < > come off the email (H2-05),
# and a refused email (by the page's check or the Worker's) stays in the box with REFUSED under
# it, no mailto (H2-02). T-84 (FIX-SITE-1 F12): any other failure no longer opens the mailto on its own; the box's
# line shows call.html's failure sentence with the email link. T-103: the send goes through djHuman() (botcheck.py).
JOIN_SCRIPT = "\n" + botcheck.SCRIPT + "\n" + r"""(function(){
var ENDPOINT='%s';
var loaded=Date.now();
var GAP=2500,LIMIT=20000;
function ready(){var left=GAP-(Date.now()-loaded);return left>0?new Promise(function(go){setTimeout(go,left);}).then(ready):Promise.resolve();}
document.querySelectorAll('form.jf').forEach(function(f){
  f.addEventListener('submit',function(ev){
    ev.preventDefault();
    var em=f.querySelector('input[name="email"]');
    var ok=f.querySelector('.jf-ok');
    var e=em.value.trim();
    if(/^<[^<>]*>$/.test(e))e=e.slice(1,-1).trim();
    em.value=e;
    ok.textContent='';
    if(!f.reportValidity()){if(e)ok.textContent=%s;return;}
    var btn=f.querySelector('button');
    var label=btn.textContent;
    btn.disabled=true;
    btn.textContent='Sending…';
    function post(body){return ready().then(function(){
      var ctl=window.AbortController?new AbortController():null,timer;
      body.ms=Date.now()-loaded;
      var late=new Promise(function(go){timer=setTimeout(function(){if(ctl)ctl.abort();go({ok:false});},LIMIT);});
      var answer=fetch(ENDPOINT,{
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify(body),
        signal:ctl?ctl.signal:undefined
      }).then(function(r){return r.json().then(function(j){return{ok:r.ok&&j.ok,error:j.error,sitekey:j.sitekey};});})
        .catch(function(){return{ok:false};});
      return Promise.race([answer,late]).then(function(res){clearTimeout(timer);return res;});
    });}
    djHuman(post,{form:'list',fields:{email:e,list:f.getAttribute('data-list')},website:f.querySelector('input[name="website"]').value},ok).then(function(res){
        btn.disabled=false;
        btn.textContent=label;
        if(res.ok){f.classList.add('done');ok.textContent=%s;return;}
        if(res.error==='email'){ok.textContent=%s;em.focus();return;}
        /* T-84 FIX-SITE-1 F12: any other failure says so in the box's own line, with call.html's sentence and an
           email link that carries the typed email and the list, and opens no mail app on its own. */
        var body='email: '+e+'\nlist: '+f.getAttribute('data-list');
        var esc=function(x){return String(x).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});};
        ok.innerHTML='That didn\'t go through, but your answers are still here. Try again, or <a href="'+esc(f.getAttribute('action')+'&body='+encodeURIComponent(body))+'">send them by email</a> to %s.';
      });
  });
});
})();
""" % (ENDPOINT, json.dumps(REFUSED), json.dumps(JOINED), json.dumps(REFUSED), EMAIL)

# The build log with scripts on (T-42): the filter buttons show one project's lines or All;
# "See all <N>" shows the rest of whatever the filter shows, N counted from it; the 8 newest
# show until then. With scripts off the section never gets its js class: every line shows
# and the buttons and "See all" stay hidden. The js class goes on the section from a line at
# its top, so nothing past the 8 newest shows for a moment before this runs.
# T-43 (Nov 23, 2026): once open, the same button reads "Show fewer" and closes the list back
# to the 8 newest of whatever the filter shows (aria-expanded follows; focus stays on it, and
# if closing moved it off screen it is scrolled back into view). A filter keeps the list open
# or closed as it was.
# T-61 (Dec 2, 2026): a holiday note (li with data-h) is never counted in n. It shows under All
# only, when the real line just above it shows (up), so also whenever the list is open.
SHOW_FEWER = "Show fewer"
SCRIPT = r"""
(function(){
var ol=document.getElementById('log');
if(!ol)return;
var sec=ol.closest('section'),lis=[].slice.call(ol.children),b=document.getElementById('log-all');
var cs=[].slice.call(document.querySelectorAll('#log-f .chip')),f='all',open=false;
function draw(){
  var n=0;
  var end=null;
  var up=true;
  lis.forEach(function(li){
    li.classList.remove('end');
    if(li.hasAttribute('data-h')){li.hidden=!(f==='all'&&up);if(!li.hidden)end=li;return;}
    var m=f==='all'||li.getAttribute('data-p')===f;if(m)n++;li.hidden=!(m&&(open||n<=%d));up=!li.hidden;if(!li.hidden)end=li;
  });
  if(end)end.classList.add('end');
  if(b){b.hidden=n<=%d;b.textContent=open?%s:'See all '+n;b.setAttribute('aria-expanded',String(open));}
  cs.forEach(function(c){c.setAttribute('aria-pressed',String(c.getAttribute('data-f')===f));});
}
cs.forEach(function(c){c.addEventListener('click',function(){f=c.getAttribute('data-f');draw();});});
if(b)b.addEventListener('click',function(){open=!open;draw();if(!open){var r=b.getBoundingClientRect();if(r.top<0||r.bottom>innerHeight)b.scrollIntoView({block:'center'});}});
draw();
sec.classList.add('js','ready');
})();
""" % (FIRST, FIRST, json.dumps(SHOW_FEWER)) + JOIN_SCRIPT
JS_ON = "<script>document.currentScript.parentNode.classList.add('js')</script>"


def latest_rows(rows):
    """{project: its newest line showing}, from visible()'s rows (newest first, so the first one met)."""
    out = {}
    for r in rows:
        out.setdefault(r["project"], r)
    return out


def latest_line(work, r, today, cls="latest"):
    """T-64: "Latest, <date>: <line>", the newest log line of a card's project, dated as the log dates it."""
    return (f'<p class="{cls}"><strong>{t(work["latest"])}, <time datetime="{r["date"]}">{short_date(r["day"], today)}</time>:</strong> '
            f'{t(r["line"])}</p>')


def held(s, phrases):
    """The figure's words with each phrase in "num_hold" kept on one line (chrome.py's no-wrap span)."""
    out = t(s)
    for ph in phrases:
        assert out.count(t(ph)) == 1, f'work.json: "{ph}" is not once in "{s}"'
        out = out.replace(t(ph), f'<span style="white-space: nowrap">{t(ph)}</span>')
    return out


def card_text(c, studio):
    """A card's sentence; once Bird League is launched, its "launch" words swapped in (T-64: was voice2.py T63-2)."""
    s = c["text"]
    if c.get("launch"):
        old, new = c["launch"]
        p = by_id(studio)[c["product"]]
        assert s.count(old) == 1, f'work.json: the launch words "{old}" are not once in {c.get("id")}\'s text'
        if launched(p):
            s = s.replace(old, new)
    return s


def by_id(studio):
    return {p["id"]: p for p in studio["products"]}


def plain_card(c, studio, latest, work, today, ind="    "):
    """A card as Work wrote it (tags, figure, heading, sentence, links), with its Latest line under the sentence."""
    i = ind + "  "
    attrs = f' data-k="{a(c["k"])}"' + (f' data-also="{a(c["also"])}"' if c.get("also") else "") \
        + (f' id="{a(c["id"])}"' if c.get("id") else "")
    parts = [f'{ind}<article class="card"{attrs}>']
    if c.get("tags"):
        parts.append(i + '<div class="tags">' + "".join(f'<span class="tag">{t(x)}</span>' for x in c["tags"]) + '</div>')
    if c.get("num"):
        parts.append(f'{i}<p class="num">{held(c["num"], c.get("num_hold", ()))}</p>')
    parts.append(f'{i}<h2>{t(c["h2"])}</h2>')
    parts.append(f'{i}<p>{t(card_text(c, studio))}</p>')
    r = latest.get(c.get("project"))
    if r:
        parts.append(i + latest_line(work, r, today))
    for n, (href, words) in enumerate(c.get("links", ())):
        parts.append(f'{i}<a class="go" href="{a(href)}"{"" if n == 0 else chr(32) + "style=" + chr(34) + "margin-top:0" + chr(34)}>{t(words)}</a>')
    parts.append(f'{ind}</article>')
    return "\n".join(parts)


def app_card(c, studio, latest, work, today):
    """T-64: an app's card across the whole row: Work's words (or, for an app Work had no card for, its studio.json
    product's name and "what"), the product's status pill, the Latest line, then the app's pictures from studio.json's
    gallery, the viewer stepping through them together, and last the join box (or the App Store link once launched)."""
    p = by_id(studio).get(c.get("product"))
    if p is not None:
        assert p.get("gate") is None, f'work.json: {c.get("id")} shows the gated product {p["id"]}'
    attrs = f' data-k="{a(c["k"])}"' + (f' id="{a(c["id"])}"' if c.get("id") else "")
    text = ['        <div class="tags">' + "".join(f'<span class="tag">{t(x)}</span>' for x in c["tags"]) + '</div>'] if c.get("tags") else []
    text.append(f'        <h2>{t(c.get("h2") or p["name"])}</h2>')
    if p is not None:
        text.append(f'        <div class="meta"><span class="pill">{t(status(p))}</span></div>')
    text.append(f'        <p>{t(card_text(c, studio) if c.get("text") else p["what"])}</p>')
    r = latest.get(c.get("project"))
    if r:
        text.append("        " + latest_line(work, r, today))
    join = ""
    if p is not None and launched(p):
        join = '\n      <div class="cjoin">' + store_link(p) + '</div>'
    elif p is not None and p.get("list"):
        join = '\n      <div class="cjoin">' + "".join(join_button(p)) + '</div>'
    # T-64b F4 (Dec 6, 2026): the join box (or the App Store link) comes last, under the pictures: a buyer reads
    # the work first; the sign-ups are for the app's fans.
    out = (f'    <article class="card wide"{attrs}>\n      <div class="ctop">\n      <div class="ctext">\n'
           + "\n".join(text) + '\n      </div>\n      </div>')
    if c.get("gallery"):
        out += app_groups(gallery_app(studio, c["gallery"]))
    return out + join + '\n    </article>'


def gallery_app(studio, gid):
    found = [x for x in (studio.get("gallery") or {}).get("apps", []) if x.get("id") == gid]
    assert len(found) == 1, f'work.json: no one gallery app "{gid}" in studio.json'
    return found[0]


def work_cards(work, studio, latest, today):
    """The cards in work.json's order. A free tool's card shows only while its tool is linked (chrome.linked_tools():
    the Website Checkup waits for CHECKUP_URL, T-20 F2), as enhance.py's add_free_tools() did."""
    from chrome import TOOLS, linked_tools
    waiting = {h for h, _ in TOOLS} - {h for h, _ in linked_tools()}

    def shown(c):
        hrefs = [h for h, _ in c.get("links", ())]
        return not (hrefs and hrefs[0] in waiting)

    out = []
    for c in work["cards"]:
        if "latest" in c:
            # T-66 (H2-09, H2-06, Dec 7, 2026): the free tools open with their own group heading, which carries the id
            # Local's "Try a free tool first" lands on; it comes and goes with the free tools' filter (data-k).
            if c.get("heading"):
                out.append(f'    <h2 class="glabel" id="{a(c["id"])}" data-k="{a(c["k"])}">{t(c["heading"])}</h2>')
            r = latest.get(c["latest"])
            if r:
                out.append(f'    {latest_line(work, r, today, cls="latest lrow").replace("<p ", "<p data-k=" + chr(34) + a(c["k"]) + chr(34) + " ", 1)}')
        elif "group" in c:
            g = c["group"]
            cards = [plain_card(x, studio, latest, work, today, ind="        ") for x in g["cards"] if shown(x)]
            out.append(f'    <div class="cardgroup" role="group" aria-labelledby="{a(g["id"])}">'
                       f'\n      <p class="glabel" id="{a(g["id"])}">{t(g["label"])}</p>'
                       f'\n      <p class="gline">{t(g["line"])}</p>'
                       '\n      <div class="grid">\n' + "\n".join(cards) + '\n      </div>\n    </div>')
        elif c.get("gallery") or c.get("product"):
            out.append(app_card(c, studio, latest, work, today))
        elif shown(c):
            out.append(plain_card(c, studio, latest, work, today))
    return "\n\n".join(out)


def build(studio, shipped, today, holidays=(), work=None):
    """T-64 (Dec 7, 2026): the body of work.html, the one page for the work and the build log. In order: the
    scoreboard (the count, the weeks, the newest line, a link down to the log), Work's filter buttons and cards
    (each app's pictures on its own card, a Latest line on each card whose project has one), the full log ("Shipped
    lately"), the ChuckleFits shelf, and Work's closing call. holidays (T-61): load_holidays()'s list; main()
    passes it, and with none the log has no notes. Nothing counted here reads it."""
    launch(studio)                                   # T-63: a bad switch stops the build, whatever shows
    work = work if work is not None else load_work()
    rows = visible(studio, shipped, today)
    assert rows, "shipped.json: nothing to show in the last 120 days"
    n, since = count_since(rows, today)
    latest = latest_rows(rows)
    # T-64b F1 (Dec 6, 2026): the scoreboard's newest line is the newest line of a project this page shows as work
    # (a card's "project", or the free tools' {"latest": id} line), never a shirt or an album line: the first news a
    # business owner reads is work. The full log below is unchanged. None showing: no newest line.
    work_projects = {c.get("project") for c in work["cards"]} | {c.get("latest") for c in work["cards"]}
    work_projects.discard(None)
    front = next((r for r in rows if r["project"] in work_projects), None)
    newest = (f'\n    <p class="newest"><time class="mono" datetime="{front["date"]}">{short_date(front["day"], today)}</time> '
              f'<span>{t(front["line"])}</span></p>') if front else ""
    board = ('\n  <div class="board">'
             f'\n    <div class="stats" id="stats" data-built="{today.isoformat()}">'
             # T-48 E8 (Nov 24, 2026): "since" names the strip's first date, the Monday of the oldest line's week,
             # so the count and the chart's axis start on the same day.
             f'\n      <p><strong>{n}</strong> {"thing" if n == 1 else "things"} finished since {since}</p>'
             '\n    </div>'
             f'{strip_svg(rows, today)}'
             f'{newest}'
             f'\n    <p class="tolog"><a class="go" href="#shipped">{t(work["scoreboard_link"])}</a></p>'
             '\n  </div>')
    btns = "\n".join(f'    <button type="button" class="filt" aria-pressed="{"true" if i == 0 else "false"}" data-f="{a(k)}">{t(w)}</button>'
                     for i, (k, w) in enumerate(work["filters"]))
    cards = (f'\n\n  <div role="group" aria-label="{a(work["filter_label"])}" style="display:flex;flex-wrap:wrap;gap:8px;align-items:center">'
             f'\n{btns}\n  </div>'
             f'\n\n  <div class="grid" id="cards">\n{work_cards(work, studio, latest, today)}\n  </div>')
    # T-42: every line is in the page and shows with scripts off; with scripts on, SCRIPT shows
    # the 8 newest (data-more marks the rest) and "See all" (hidden until then).
    # T-61: each holiday note sits above the lines of its own date; it is not one of the rows.
    items = log_items(rows, holiday_notes(rows, today, holidays), today)
    toggle = (f'\n    <button type="button" id="log-all" class="btn ghost" aria-controls="log" aria-expanded="false" hidden>See all {n}</button>'
              if n > FIRST else "")
    buttons, projects = filters(rows)
    log = (f'\n\n  <section class="sec logsec" id="shipped" aria-labelledby="log-h">{JS_ON}'
           '\n    <h2 id="log-h" class="big">Shipped lately</h2>'
           f'{buttons}'
           f'\n    <ol class="log" id="log">{items}\n    </ol>{toggle}'
           '\n  </section>')
    # The products no card carries (ChuckleFits and its shelf), as Studio showed them. Two columns from 800 px
    # (T-21 G4): a card alone on its row spans the whole row; a card with a shelf always spans it.
    carried = {c.get("product") for c in work["cards"]}
    shown = [p for p in studio["products"] if p.get("gate") is None and p["id"] not in carried]
    wide, run = set(), []
    for p in shown + [None]:
        if p is None or p.get("image") or p.get("shelf"):
            if len(run) % 2:
                wide.add(run[-1]["id"])
            run = []
            if p is not None and p.get("shelf"):
                wide.add(p["id"])
        else:
            run.append(p)
    prods = ""
    if shown:
        prods = ('\n\n  <div class="sec prods" id="products">' + "".join(product_card(p, p["id"] in wide) for p in shown)
                 + '\n  </div>')
    nx = work["next"]
    (h1, w1), (h2, w2) = nx["buttons"]
    closing = (f'\n\n  <section aria-labelledby="next-h" style="margin-top:20px;background:#16201C;color:#E9EEE9;padding:clamp(26px,4vw,48px);display:grid;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr));gap:20px 48px;align-items:center;border-radius:2px">'
               '\n    <div style="display:flex;flex-direction:column;gap:12px">'
               f'\n      <h2 id="next-h" class="big" style="font-size:clamp(36px,4.6vw,60px)">{t(nx["h2"])}</h2>'
               f'\n      <p style="margin:0;font-size:18px;color:#C9D2CB">{t(nx["text"])}</p>'
               '\n    </div>'
               '\n    <div style="display:flex;flex-wrap:wrap;gap:12px">'
               f'\n      <a href="{a(h1)}" style="display:inline-flex;align-items:center;min-height:56px;padding:0 24px;background:#E8592B;color:#0E1B17;text-decoration:none;font-weight:700;border-radius:2px">{t(w1)}</a>'
               # T-66 (G3, Dec 7, 2026): the free call is the button (work.json lists it first), the Blueprint a plain link beside it.
               f'\n      <a href="{a(h2)}" style="display:inline-flex;align-items:center;min-height:56px;padding:0 4px;color:#E9EEE9;font-weight:600">{t(w2)}</a>'
               '\n    </div>'
               '\n  </section>')
    return board + cards + log + prods + closing + "\n"


# T-26 (Nov 18, 2026): the app pictures, from studio.json's "gallery" and _build/assets/gallery/; since T-64
# each app's pictures sit on its own card on work.html (app_groups()).
GALLERY_DIR = HERE / "assets" / "gallery"
SOF = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_size(path):
    """(width, height) from a JPEG's frame header, no image library needed."""
    b = path.read_bytes()
    assert b[:2] == b"\xff\xd8", f"{path.name}: not a JPEG"
    i = 2
    while i + 4 <= len(b):
        assert b[i] == 0xFF, f"{path.name}: bad JPEG marker at {i}"
        m = b[i + 1]
        if m == 0xFF:                       # fill byte
            i += 1
            continue
        i += 2
        if m == 0x01 or 0xD0 <= m <= 0xD7:   # markers with no length
            continue
        if m in SOF:
            return int.from_bytes(b[i + 5:i + 7], "big"), int.from_bytes(b[i + 3:i + 5], "big")
        i += int.from_bytes(b[i:i + 2], "big")
    raise AssertionError(f"{path.name}: no JPEG frame header")


def zgroup(app):
    """T-44: the viewer's group for one app's pictures, from its id or its name."""
    return "".join(ch if ch.isalnum() else "-" for ch in (app.get("id") or app["name"]).lower()).strip("-")


def app_groups(app):
    """T-64: one app's pictures from studio.json's "gallery" (T-26), at the foot of its card: each group's label
    (Then, Now, or a case's own words) and caption, then its pictures in a row. Every word is in studio.json; this
    adds only the step numbers of a group marked "numbered" ("1. ", "2. ", ...). The images are
    _build/assets/gallery/ (enhance.py copies them to gallery/), each <img> with its width and height read from
    the file. On phones each group is one row that scrolls sideways (a focusable region named "<app>, <group>");
    from 800 px it wraps into rows. Each picture opens big, and one app's pictures step through together (T-44)."""
    out = []
    for grp in app["groups"]:
        cap = f'<p class="gcap">{t(grp["caption"])}</p>' if grp.get("caption") else ""
        # T-34: Now in the accent; any other label but Then ("One case, start to finish") is "case", smaller
        lab = "label now" if grp["label"] == "Now" else "label" if grp["label"] == "Then" else "label case"
        name = f'{app["name"]}, {grp["label"].lower()}'
        # T-64b F7: --r, the widest picture's width over its height, so on phones the row's height leaves at least
        # 40 px of the next picture showing (GALLERY_CSS)
        r = max(w / h for w, h in (jpeg_size(GALLERY_DIR / it["file"]) for it in grp["items"]))
        out.append(f'\n      <div class="ggroup">'
                   f'\n        <div class="ghead"><p class="{lab}">{t(grp["label"])}</p>{cap}</div>'
                   f'\n        <div class="grow" role="region" tabindex="0" aria-label="{a(name)}" style="--r:{math.ceil(r * 10000) / 10000}">')
        for n, it in enumerate(grp["items"], 1):
            f = GALLERY_DIR / it["file"]
            assert f.is_file(), f"studio.json gallery: {it['file']} is not in assets/gallery"
            w, h = jpeg_size(f)
            for s in (it["alt"], it.get("caption") or ""):
                assert "—" not in s, "em dash in studio.json gallery: " + s
            fc = ""
            if it.get("caption"):
                fc = f'<figcaption>{f"{n}. " if grp.get("numbered") else ""}{t(it["caption"])}</figcaption>'
            pic = (f'<img src="gallery/{a(it["file"])}" width="{w}" height="{h}" '
                   f'loading="lazy" decoding="async" alt="{a(it["alt"])}">')
            out.append(f'\n          <figure>{zoom.link(pic, "gallery/" + a(it["file"]), zgroup(app))}{fc}</figure>')
        out.append('\n        </div>\n      </div>')
    return "".join(out)


# Phone shots are 660 by 1349: 200 px wide on phones and 220 px from 800 px, their 1.5 px
# border included (so five fit across at 1440 with a 10 px gap). Every
# image in a row gets that same height and keeps its own shape (the spreadsheet and the
# Figma photo come out wider). Border and radius as the Bird League card's image. The
# row's focus ring is the page's standard one (chrome.py), since it's a tab stop too.
# T-64b F7 (Dec 6, 2026): under 800 px a row stays inside the card's padding on both sides and
# snaps one picture at a time; its height is held down (--r, the row's widest picture, and the
# row's own width, 100cqw) so at least 40 px of the next picture always shows at its right
# edge, and STRIP_SCRIPT's arrow ("Next picture") shows while there is more to the right.
# 8 px of padding on the right keeps the last picture's zoom tap area (zoom.py) in the row.
GALLERY_CSS = r"""
.ggroup{position:relative;display:flex;flex-direction:column;gap:10px;min-width:0}
.ghead{display:flex;flex-wrap:wrap;align-items:center;gap:6px 14px;margin:6px 0 10px}
.ghead .label{font-family:'Big Shoulders Display',Impact,sans-serif;font-weight:900;font-size:clamp(34px,3.6vw,48px);line-height:1;letter-spacing:-0.01em;color:#16201C;margin:0}
.ghead .label.now{color:#A93F17}
.ghead .label.case{font-size:clamp(24px,2.4vw,30px)}
.ghead .gcap{margin:0;font-family:'JetBrains Mono',monospace;font-size:13px;letter-spacing:.06em;color:#5A635D}
.grow{--h:calc(197px * 1349 / 660 + 3px);display:flex;align-items:flex-start;gap:12px;overflow-x:auto;overscroll-behavior-x:contain;scroll-snap-type:x mandatory;padding-bottom:8px;scrollbar-width:thin}
.grow figure{flex:none;margin:0;display:flex;flex-direction:column;gap:8px;scroll-snap-align:start;scroll-snap-stop:always}
.grow img{display:block;height:var(--h);width:auto;max-width:none;border:1.5px solid #CFC6B2;border-radius:2px;background:#F4EFE6}
.grow figcaption{contain:inline-size;font-size:14px;line-height:1.4;color:#3B4540}
.dj .grow:focus-visible{outline:3px solid #E8592B;outline-offset:3px}
@media (max-width:799px){.ggroup{container-type:inline-size}.grow{padding-right:8px}
.grow img{height:min(var(--h),calc((100cqw - 55px) / var(--r) + 3px))}}
@media (min-width:800px){.grow{--h:calc(217px * 1349 / 660 + 3px);flex-wrap:wrap;overflow:visible;gap:18px 10px;padding-bottom:0}}
"""

# T-64 (Dec 7, 2026): Work's own card rules, as work.html's template had them (the filter buttons, the grid that
# stretches the last row, the cards, the tags, the big figure, the reel engine's group), and the merged page's new
# pieces: an app card across the whole row (.card.wide), its words (.ctop), its pictures, then its join box last
# (.cjoin, T-64b F4), the Latest line, and the full-row Latest line among the free tools (.lrow). T-64b F7: the
# pictures stay inside the card's padding (GALLERY_CSS).
WORK_CSS = r"""
.filt{font:inherit;cursor:pointer;min-height:44px;padding:0 16px;border-radius:999px;border:1.5px solid #B9B09C;background:transparent;color:#16201C;font-size:15px;font-weight:600}
.filt:hover{border-color:#16201C}
.filt[aria-pressed="true"]{background:#16201C;border-color:#16201C;color:#F2EDE1}
.grid{display:flex;flex-wrap:wrap;gap:18px}
.grid>.card{flex:1 1 min(360px,100%);min-width:0}
.card{display:flex;flex-direction:column;gap:12px;padding:clamp(22px,2.6vw,30px);background:#FBF8F1;border:1.5px solid #CFC6B2;border-radius:2px;transition:transform 200ms ease,border-color 200ms ease}
.card:hover{transform:translateY(-3px);border-color:#16201C}
.tags{display:flex;flex-wrap:wrap;gap:6px}
.tag{font-family:'JetBrains Mono',monospace;font-size:12px;letter-spacing:.04em;padding:4px 10px;background:#EAE3D3;color:#3B4540;border-radius:2px}
.card .num{font-family:'Big Shoulders Display',Impact,sans-serif;font-weight:800;font-size:clamp(44px,5vw,60px);line-height:.95;color:#C2461B;margin:4px 0 0}
.card[data-k="mainframe"] .num{text-wrap:balance}
.card h2{margin:0;font-size:22px;line-height:1.25;font-weight:700}
.card p{margin:0;font-size:16px;color:#3B4540}
.card a.go{margin-top:auto;padding-top:8px;font-weight:700;text-decoration:none;color:#16201C}
.card a.go:hover{color:#A93F17}
.cardgroup{flex:1 1 100%;min-width:0;display:flex;flex-direction:column;gap:12px}
.cardgroup .glabel{margin:0;font-family:'JetBrains Mono',monospace;font-size:13px;letter-spacing:.04em;color:#3B4540}
.grid>.glabel{flex:1 1 100%;margin:0;font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:400;line-height:1.6;letter-spacing:.04em;text-transform:none;color:#3B4540;scroll-margin-top:16px}
.cardgroup .gline{margin:-6px 0 0;font-size:16px;color:#3B4540}
.grid>.card.wide{flex-basis:100%}
.card.wide{gap:20px}
.ctop{display:flex;flex-direction:column;gap:20px}
.ctext{display:flex;flex-direction:column;gap:12px;max-width:34em}
.cjoin a.go{display:inline-flex;align-items:center;min-height:44px}
.latest strong{font-weight:700;color:#16201C}
.grid>.lrow{flex:1 1 100%;margin:0;font-size:16px;color:#3B4540}
.board{display:flex;flex-direction:column;align-items:flex-start;gap:14px}
.board .stats{border:0}.board .stats p{padding:0}
.board .stats strong{display:inline;font-size:clamp(38px,4.6vw,60px);margin-right:.18em}
.board .newest{margin:0;display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 14px;font-size:17px}
.board .newest time{font-size:14px;color:#5A635D;white-space:nowrap}
.board .tolog{margin:0}
.board a.go{display:inline-flex;align-items:center;min-height:44px;font-weight:700;color:#16201C}
.board a.go:hover{color:#A93F17}
@media (prefers-reduced-motion:reduce){.card{transition:none}.card:hover{transform:none}}
"""

# T-64: Work's filter buttons (work.html's own script, T-33, T-46 3h), now over every [data-k] in #cards, so the
# free tools' Latest line comes and goes with the free tools.
WORK_SCRIPT = r"""
(function () {
  var btns = document.querySelectorAll('.filt');
  var cards = document.querySelectorAll('#cards [data-k]');
  btns.forEach(function (b) {
    // T-66 (H2-06): an address like work.html#free turns the filter on, then shows its heading (the filter moves it up).
    if (location.hash === '#' + b.getAttribute('data-f')) setTimeout(function () { b.click(); var to = document.getElementById(b.getAttribute('data-f')); if (to) to.scrollIntoView(); }, 0);
    b.addEventListener('click', function () {
      var f = b.getAttribute('data-f');
      btns.forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
      cards.forEach(function (c) { c.hidden = f !== 'all' && (' ' + c.getAttribute('data-k') + ' ' + (c.getAttribute('data-also') || '') + ' ').indexOf(' ' + f + ' ') < 0; });
      document.querySelectorAll('#cards .cardgroup').forEach(function (g) { g.hidden = !g.querySelector('.card:not([hidden])'); });
    });
  });
  window.addEventListener('hashchange', function () {
    btns.forEach(function (b) { if (location.hash === '#' + b.getAttribute('data-f')) b.click(); });
  });
})();
"""

# Work's hero band (work.html's template, its kicker and line gone since T-38/T-46): the headline alone.
# T-64b F11 (Dec 6, 2026): no padding under the headline and 26 px over the scoreboard, the column's own gap, so the
# space from the headline to the scoreboard is never larger than the space from the scoreboard to the filter buttons.
WORK_HERO = """    <div style="padding:clamp(28px,5vw,64px) 0 0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(420px,100%),1fr));gap:24px 64px;align-items:end">
      <div style="display:flex;flex-direction:column;gap:16px">
        <h1 class="big" style="font-size:clamp(56px,8vw,112px)">{h1}</h1>
      </div>
    </div>
"""
WORK_MAIN = "padding-top:26px;padding-bottom:clamp(64px,8vw,112px);display:flex;flex-direction:column;gap:26px"

# T-30 (Nov 18, 2026): a card that spans its whole row (.prod.wide; today Free tools and
# ChuckleFits from 800 px) keeps its description line at most 34em wide, the measure of the
# app blocks above it (.gtext), so it doesn't run as one long line across the page.
# studio.html only (the product pages use CSS, not this); half-width cards, the proof line
# and the ChuckleFits shelf are untouched.
WIDE_CSS = r"""
.prod.wide>p:not(.proof){max-width:34em}
"""


# T-27 (Nov 18, 2026): the ChuckleFits shelf, inside that product's card, between its "what"
# line and its link row. Every word is in studio.json's "shelf" (name, kind, alt); this adds
# only the price as "From $<price>" (no cents when they're .00). Each product is one link to
# its shop page, the tag from "link_tag" on the address, opening in the same tab like the
# card's own shop link. Photos: _build/assets/shelf/<handle>.jpg (480 px wide; enhance.py
# copies them to images/shelf/), width and height read from the file. A product whose tags
# contain "unhinged" stops the build, named, so it can never reach the page.
SHELF_DIR = HERE / "assets" / "shelf"
SHOP = "https://chucklefits.com"


def shelf_price(s):
    whole, _, cents = s.partition(".")
    assert whole.isdigit() and (cents == "" or (cents.isdigit() and len(cents) == 2)), f"shelf price {s!r}"
    return f'From ${whole}' if cents in ("", "00") else f'From ${whole}.{cents}'


def shelf(p):
    tag = p.get("link_tag")
    assert tag, f'studio.json: {p["id"]} has a shelf but no link_tag'
    items = []
    for it in p["shelf"]:
        for tg in it.get("tags", []):
            if "unhinged" in tg.lower():
                raise SystemExit(f'studio.json shelf: "{it["handle"]}" ({it["name"]}) has the tag '
                                 f'"{tg}"; a product tagged unhinged can\'t be on the site. Take it off the shelf.')
        for s in (it["name"], it["kind"], it["alt"]):
            assert "—" not in s, "em dash in studio.json shelf: " + s
        assert it["image"] == f'images/shelf/{it["handle"]}.jpg', f'shelf image path for {it["handle"]}'
        f = SHELF_DIR / f'{it["handle"]}.jpg'
        assert f.is_file(), f'studio.json shelf: {f.name} is not in assets/shelf'
        w, h = jpeg_size(f)
        href = f'{SHOP}/products/{quote(it["handle"], safe="-")}?{tag}'
        items.append(f'\n            <li><a href="{a(href)}"><img src="{a(it["image"])}" width="{w}" height="{h}" '
                     f'loading="lazy" decoding="async" alt="{a(it["alt"])}">'
                     f'<span class="sn">{t(it["name"])}</span><span class="sk">{t(it["kind"])}</span>'
                     f'<span class="sp">{shelf_price(it["price"])}</span></a></li>')
    return (f'<div class="shelf" role="region" aria-label="{a(p["name"])} shirts" tabindex="0">'
            f'\n          <ul>{"".join(items)}\n          </ul>\n        </div>')


# Phones (under 800 px): one row that scrolls sideways inside the card's padding on both sides
# (T-64b F7), snapping one product at a time, with STRIP_SCRIPT's arrow ("Next shirt") while
# there is more to the right. Each product is
# sized from the screen width so about 1.6 show under 480 px and 2.6 from 480 px: the next one
# is always cut partway, never hidden and never almost whole. 6 px of room
# round the list keeps the links' focus rings in view. From 800 px three across, from 1200 px
# six. Photo border and radius as the card images; name in the page's sans at 700, kind and
# price smaller in #5A635D. The row is a tab stop with the page's standard focus ring.
SHELF_CSS = r"""
.shelf{margin:-6px 0 0;overflow-x:auto;overscroll-behavior-x:contain;scroll-snap-type:x mandatory;scroll-padding-left:6px;scrollbar-width:thin}
.shelf ul{list-style:none;margin:0;display:flex;gap:12px;width:max-content;padding:6px 6px 10px}
.shelf li{flex:none;width:calc((100vw - 2 * clamp(16px,4vw,48px) - 37px) / 1.6);margin:0;scroll-snap-align:start;scroll-snap-stop:always}
@media (min-width:480px){.shelf li{width:calc((100vw - 2 * clamp(16px,4vw,48px) - 49px) / 2.6)}}
.shelf a{display:flex;flex-direction:column;gap:2px;text-decoration:none;color:#16201C}
.shelf img{display:block;width:100%;height:auto;margin-bottom:8px;border:1.5px solid #CFC6B2;border-radius:2px;background:#F4EFE6}
.shelf .sn{font-family:'Instrument Sans','Helvetica Neue',system-ui,sans-serif;font-weight:700;font-size:16px;line-height:1.25;overflow-wrap:break-word}
.shelf .sk,.shelf .sp{font-size:14px;line-height:1.35;color:#5A635D}
.shelf a:hover .sn{color:#A93F17}
.dj .shelf:focus-visible{outline:3px solid #E8592B;outline-offset:3px}
@media (min-width:800px){.shelf{margin:-6px -6px 0;overflow:visible}
.shelf ul{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px 18px;width:auto;padding:6px}
.shelf li{width:auto}}
@media (min-width:1200px){.shelf ul{grid-template-columns:repeat(6,minmax(0,1fr))}}
"""

# T-64b F7 (Dec 6, 2026): a swipe strip shows that it scrolls without words. While a row of pictures (.grow) or the
# shelf (.shelf) has more to its right, a small arrow sits on its right edge over the next item's visible part: a
# 44 px button, labelled "Next picture" or "Next shirt", that scrolls one item on. It is made by the script, so with
# scripts off there is no arrow and the row scrolls as before. Colors as the zoom mark's (zoom.py).
STRIP_CSS = r"""
.snh{position:relative}
.snx{position:absolute;z-index:2;display:flex;align-items:center;justify-content:center;width:44px;height:44px;margin:0;padding:0;border:0;background:transparent;color:#16201C;cursor:pointer}
.snx span{display:flex;align-items:center;justify-content:center;width:32px;height:32px;border-radius:50%;background:#FBF8F1;border:1px solid #CFC6B2}
.snx svg{display:block}
.snx:hover span{border-color:#16201C}
"""
STRIP_SCRIPT = r"""
(function(){
var D=document,RM=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
function arm(strip,label,sel){
  var host=strip.parentNode,b=D.createElement('button');
  host.classList.add('snh');
  b.type='button';b.className='snx';b.hidden=true;b.setAttribute('aria-label',label);
  b.innerHTML='<span aria-hidden="true"><svg viewBox="0 0 24 24" width="16" height="16" focusable="false"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg></span>';
  host.appendChild(b);
  function items(){return strip.querySelectorAll(sel)}
  function place(){var f=items()[0],i=f&&f.querySelector('img');if(!i)return;var h=host.getBoundingClientRect(),s=strip.getBoundingClientRect(),r=i.getBoundingClientRect();
    b.style.top=Math.round(r.top-h.top+r.height/2-22)+'px';b.style.right=Math.round(h.right-s.right)+'px'}
  function upd(){var more=strip.scrollWidth-strip.clientWidth-strip.scrollLeft>4;
    if(!more&&D.activeElement===b)strip.focus();b.hidden=!more;if(more)place()}
  b.addEventListener('click',function(){var s=strip.getBoundingClientRect(),pad=parseFloat(getComputedStyle(strip).scrollPaddingLeft)||0,k=items();
    for(var j=0;j<k.length;j++){var d=k[j].getBoundingClientRect().left-s.left-pad;if(d>4){strip.scrollBy({left:d,behavior:RM?'auto':'smooth'});return}}});
  strip.addEventListener('scroll',upd,{passive:true});
  window.addEventListener('resize',upd);
  window.addEventListener('load',upd);
  upd();
}
D.querySelectorAll('.grow').forEach(function(s){arm(s,'Next picture',':scope > figure')});
D.querySelectorAll('.shelf').forEach(function(s){arm(s,'Next shirt','li')});
})();
"""


def load_work():
    """T-64: work.json, Work's own words."""
    w = json.loads(WORK.read_text(encoding="utf-8"))
    for c in w["cards"]:
        for s in json.dumps(c, ensure_ascii=False).split('"'):
            assert "—" not in s, "em dash in work.json: " + s
    ids = [c["id"] for c in w["cards"] if c.get("id")]
    assert len(ids) == len(set(ids)), "work.json: two cards share an id"
    return w


def main(out_dir):
    """Writes work.html (T-64; studio.html before it). Every word on it is from work.json, studio.json,
    shipped.json and holidays.json."""
    studio, shipped = load()
    work = load_work()
    today = la_today()
    holidays = load_holidays()                       # T-61
    body = build(studio, shipped, today, holidays, work)
    stamp = f'<!-- studio.py {today.isoformat()} {fingerprint()} -->'
    rows = visible(studio, shipped, today)
    shown = list(dict.fromkeys(r["project"] for r in rows))   # the projects with lines showing, newest first
    note_css = NOTE_CSS if holiday_notes(rows, today, holidays) else ""
    from chrome import write
    write(out_dir, "work.html",
          title=t(work["title"]),
          description=a(work["description"]), og_description=a(work["og_description"]),
          kicker="", h1=work["h1"], lede="",
          hero=WORK_HERO.format(h1=work["h1"]), main_style=WORK_MAIN,
          css=CSS + WORK_CSS + marks_css(shown) + note_css + GALLERY_CSS + WIDE_CSS + SHELF_CSS + STRIP_CSS + zoom.CSS,
          body=stamp + body,
          script=WORK_SCRIPT + SCRIPT + STRIP_SCRIPT + zoom.SCRIPT, more="")


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    main(sys.argv[1] if len(sys.argv) > 1 else HERE)
