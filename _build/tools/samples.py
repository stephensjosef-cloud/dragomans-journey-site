#!/usr/bin/env python3
"""The sample page (T-47, PROOF-1, Nov 24, 2026; one page since T-57, Dec 1, 2026).

    cd _build/tools && python3 samples.py ..

Writes _build/sample-blueprint.html with the shared header and footer from chrome.py.
One made-up bakery carried through the real Blueprint (Day 1, Day 7, Day 14) and, as
its last section (id "report"), its first monthly report. The page says it is a
sample and that the bakery and its numbers are made up. Linked from Local's "How it
works" (voice2.py, P1-a and P1-b). Not a free tool: no "More free tools" line, not in
chrome.TOOLS.

T-57 (R-03 P3, Josef ruled it Dec 1): the sample report was its own page,
sample-report.html, with the same bakery and the same closing block word for word.
Its sections moved here under "Its first monthly report"; its h1, intro, the two
links between the pages and its copy of the closing block went. The old address
forwards here (tools/moved.py); the old page is in _build/retired/.

T-77 (MERGE-2, Dec 14, 2026): written to the reader ("Say you run a bakery"), SAMPLE on every card label; Josef ruled it Dec 14.
"""
import html
import pathlib
import sys

from chrome import page

CSS = """.smp{display:grid;gap:20px}
.smp h2{font-family:'Big Shoulders Display',Impact,sans-serif;font-weight:800;text-transform:uppercase;line-height:.95;margin:0 0 12px;font-size:clamp(28px,3.4vw,40px)}
.smp h3{margin:18px 0 6px;font-size:18px;line-height:1.3}
.smp p{margin:0 0 10px;max-width:64ch}
.smp p:last-child{margin-bottom:0}
.day{font-family:'JetBrains Mono',monospace;font-size:13px;letter-spacing:.08em;color:#A93F17;margin:0 0 6px}
.rows{list-style:none;margin:6px 0 0;padding:0;max-width:640px}
.rows li{display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 24px;padding:10px 0;border-top:1px solid #CFC6B2}
.rows li:last-child{border-bottom:1px solid #CFC6B2}
.rows b{font-family:'JetBrains Mono',monospace;font-weight:700;white-space:nowrap}
.next{font-weight:700}
"""

def esc(s):
    return html.escape(s, quote=False).replace("'", "&#x27;")

def p(*lines):
    return "".join(f"<p>{esc(x)}</p>" for x in lines)

def rows(pairs):
    return '<ul class="rows">' + "".join(f"<li><span>{esc(k)}</span><b>{esc(v)}</b></li>" for k, v in pairs) + "</ul>"

def panel(day, h, inner):
    d = f'<p class="day">{esc(day)}</p>' if day else ""
    return f'<section class="panel">{d}<h2>{esc(h)}</h2>{inner}</section>'

CTA = dict(cta_h="Want a plan like this of your own?",
           cta_p="Two weeks, $1,500. Half after the Day 7 sample, and it comes off the price if you go ahead.",
           cta_href="start.html", cta_btn="Start a Blueprint →")

BLUEPRINT = "".join([
    panel("SAMPLE · DAY 1", "What I'd see", p(
        "You take wholesale orders from 11 cafes. They come in by text, email and voicemail.",
        "Every Sunday night you type them all into a spreadsheet, then copy the totals onto a bake sheet for the morning crew. That's about four hours.",
        "Last month two orders slipped through, and one cafe opened without its croissants.")),
    panel("SAMPLE · DAY 7", "The sample", p(
        "I build a working sample from four weeks of your real orders. It reads each order, adds it to the week and writes the bake sheet.",
        "You check it against your own sheets. Any order it can't read, like a photo of a handwritten note, it sets aside for you.")),
    panel("SAMPLE · DAY 14", "The plan",
        "<h3>What I'll build</h3>" + p(
            "One place for every order. By 6 PM each Sunday, the week's order list and Monday's bake sheet are ready.",
            "Anything it can't read comes to you first. Invoices are drafted for you, and none go out until you say yes.")
        + "<h3>What stays the same</h3>" + p("The cafes order the way they always have, by text, email or voicemail.")
        + "<h3>The price</h3>" + rows([("The Build, fixed", "$3,600"), ("Less the Blueprint", "−$1,500"),
                                       ("Left to pay for the build", "$2,100"), ("Optional: AI Consultant, with the monthly report", "$750 a month")])   # T-70 W5 (PLANS-1, Dec 11, 2026)
        + "<h3>Launch date</h3>" + p("The second Monday after you say go.")
        + "<h3>What it should save</h3>" + p("Most of your four hours on Sunday nights. The monthly report will show the real number.")
        + "<h3>If the answer is no</h3>" + p("With five cafes or fewer, I'd tell you a free shared order form would do the job.")),
])

# T-57 P3: the report is the page's last section, one panel under its own h2, its five parts as h3s.
REPORT = '<section class="panel" id="report"><p class="day">SAMPLE · EXAMPLE NUMBERS</p><h2>What your first monthly report would look like</h2>' + "".join([
    p("One page on the 1st of every month. Here's how the first one could read."),
    "<h3>What it did</h3>", rows([
        ("Orders read", "212"), ("Sundays the bake sheet was ready by 6 PM", "4 of 4"),
        ("Invoices drafted", "44"),   # T-51 WORDS-1b: "Invoices sent without her yes" off the scorecard
        ("Missed orders (2 the month before)", "1"),
        ("Brought in: orders that used to slip through", "2, about $310"),   # T-66 (H2-19): 2, as Day 1 says
    ]),
    "<h3>Held for you</h3>", p(
        "9 orders. Six were photos of handwritten notes, two asked for an item that isn't on the list yet, and one cafe wanted to change its standing order.",
        "Most took you a minute or two."),
    "<h3>What it saved</h3>", p("Sunday nights went from about four hours of typing to about 25 minutes of checking."),
    "<h3>What broke, and how I fixed it</h3>", p(
        "If something breaks, it's written here with what I did about it. Say a cafe starts ordering from a new email address: I add the address the same day."),
    "<h3>Next month</h3>", p("Two new cafes start on the 1st. They're set up already."),
]) + "</section>"

PAGES = {
    "sample-blueprint.html": dict(
        title="Sample Blueprint",
        description="A sample of the plan you get on Day 14 of a Blueprint, for a made-up bakery.",
        kicker="Sample · a made-up bakery",
        h1="A sample Blueprint",
        lede="Say you run a bakery. Here's the Blueprint you'd hold on Day 14. The bakery and its numbers are made up. The days and the steps are the real ones.",
        body=BLUEPRINT + REPORT),
}

def build(out_dir):
    for slug, k in PAGES.items():
        k = dict(k, body='<div class="smp">' + k["body"] + "</div>", css=CSS, more="", **CTA)
        t = page(slug=slug, og=slug[:-len(".html")], **k)
        empty = t[t.index('  <p class="noprint" style="margin:4px 0 -4px'):]
        empty = empty[:empty.index("</p>\n") + 5]
        assert ">" + "</p>" in empty and empty.count("<p") == 1, "the empty more line"
        t = t.replace(empty, "", 1)
        assert "—" not in t, "em dash in " + slug
        out = pathlib.Path(out_dir) / slug
        out.write_text(t, encoding="utf-8")
        print("wrote", out, len(t))

if __name__ == "__main__":
    build(sys.argv[1])
