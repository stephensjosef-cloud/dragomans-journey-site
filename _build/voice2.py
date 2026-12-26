#!/usr/bin/env python3
"""Voice pass, Nov 12 2026.

Josef: the site has to sound like him, warm, safe and compelling.
These are his own words, approved line by line. Use them character for
character: no improving, shortening or adding.
The record is in the vault: Claude outputs/dragomans-journey/voice-pass-2026-11-12.md

Runs after intent.py and before final.py, on the built output:
    python3 voice2.py out
Each edit carries its ID (V1, V2, ...) and must match exactly once, or
nothing is written and the build stops naming the edit that missed.
Later pages add their edits to this same file, under their own heading.
"""
import re
import sys
from pathlib import Path

OUT = Path(sys.argv[1])
pages = {p.name: p.read_text(encoding='utf-8') for p in sorted(OUT.glob('*.html'))}
problems = []


def text(page, old, new, ref):
    """Plain text replace in one page; must match exactly once."""
    k = pages[page].count(old)
    if k != 1:
        problems.append('%s %s: %d matches, expected 1  (%s)' % (ref, page, k, old[:80]))
        return
    pages[page] = pages[page].replace(old, new)


def item(page, old_bold, old_line, new_bold, new_line, ref):
    """One "How I work" item: the bold first line and the line under it, as a pair."""
    pat = r'(<strong[^>]*>)' + re.escape(old_bold) + r'(</strong><span[^>]*>)' + re.escape(old_line) + r'(</span>)'
    found = re.findall(pat, pages[page])
    if len(found) != 1:
        problems.append('%s %s: %d matches, expected 1  (%s / %s)' % (ref, page, len(found), old_bold, old_line[:60]))
        return
    pages[page] = re.sub(pat, lambda m: m.group(1) + new_bold + m.group(2) + new_line + m.group(3), pages[page])


# ---------------- Home (index.html), T-17 ----------------
text('index.html',
     "I'm Josef. I build AI tools that take real work off your plate, and I explain every one of them in plain English. Pick the one that sounds like you, and I'll take it from here.",
     "Hey, I'm Josef, your dragoman. That's the old word for the guide travelers trusted in a strange land. Out there, AI is loud and confusing. In here, I'll walk you through it one plain step at a time.",   # T-34 (Nov 20, 2026); T-45 (Nov 23, 2026)
     ref='V1')
text('index.html',
     "For small businesses and nonprofits in Sonoma County. Hand me the videos you never get to, the lessons in a binder or the chore that eats your week. I'll turn it into reels, an app with your name on it, or a chore that runs itself, and show you that it works.",
     "For shops and nonprofits around Sonoma County. Maybe it's a phone full of videos you'll never edit. Maybe it's a binder of lessons, or the one chore that eats every Thursday. Hand it over. You get back finished reels, an app with your name on it, or a chore that does itself, and you watch it work before you decide on the build.",
     ref='V2')
item('index.html',
     "A person checks everything first.",
     "Nothing reaches your customers or your live systems until a real person has looked at it.",
     "Nothing goes out until a person has looked at it.",
     "First me, then you.",
     ref='V3')
item('index.html',
     "You can check my work without me.",
     "The tests stay with you, so you can rerun them any time you like.",
     "You never have to take my word for it.",
     "The checks stay with you, and you can run them again any time.",
     ref='V4')
item('index.html',
     "The first step is small and the price is fixed.",
     "If the honest answer is that you don't need me, that's the answer you get.",
     "The first step is small and the price is fixed.",
     "And if you don't need me, I'll tell you. I sold insurance for years and learned to give the honest answer even when it cost me the sale.",
     ref='V5')
item('index.html',
     "What's yours stays yours.",
     "Your data stays in your own accounts, and the contract says so.",
     "What's yours stays yours.",
     "Your accounts, your data, and it's in the contract.",
     ref='V6')

# ---------------- Harness lines 01, T-19 (Nov 13, 2026) ----------------
# Each new line won a blind reader test against the line it replaces.
# Only lines that a pass before this one writes live here; lines that sit
# in a template or a tools/*.py file are changed there.
# W1 retired by T-55 (Nov 30, 2026): the Blueprint line is off the Home card; the price lives on local.html.
text('index.html',
     "you watch it work before you decide on the build",
     "you watch it work before you decide to go ahead",
     ref='W2')
text('local.html',
     "Two weeks · fixed price · the $1,500 comes off your build",
     "Two weeks · fixed price · the $1,500 comes off the price if you go ahead",
     ref='W3')
# W5 retired by T-22 K8: the cooking app card's headline is now in _build/work.html.
# W25 retired by T-22 K3: its section ("What I built") is off case-reels.
text('mainframe.html',
     "The code never divides by 100. The field definition allows two readings. Pick one:",
     "The code never divides by 100. The field definition allows two readings. See each one:",
     ref='W29')
text('mainframe.html',
     "Every record tells a different story. <span",   # T-34: a span, not <em>
     "The code, the layouts, the job setup and the data each tell a different story. <span",
     ref='W30')
text('mainframe.html',
     '>Send one program <span style="color: #A93F17">and see what I find</span>',   # T-34: a span, not <em>
     '>Tell me about one program <span style="color: #A93F17">and see what I\'d look at first</span>',
     ref='W31')
text('briefing.html',
     '<span class="label">Which programs</span>',
     '<span class="label">Which programs (a rough description is enough)</span>',
     ref='W33')

# ---------------- T-20 (Nov 15, 2026): walk fixes, three word changes ----------------
# F3: Exhibit B's "Caught by" agrees with the Limits note (the output comparison hasn't
# been done yet). The value is in the exhibit as first drawn and in the tabs' state data,
# so both change and every state of the tabs carries it.
text('mainframe.html',
     '>Caught by</span><strong style="text-align: right">Comparing the output, not reading the code</strong>',
     '>Caught by</span><strong style="text-align: right">Comparing the code, line by line</strong>',
     ref='F3')
text('mainframe.html',
     '"Caught by", "v": "Comparing the output, not reading the code"',
     '"Caught by", "v": "Comparing the code, line by line"',
     ref='F3')
# F4: the hero button. Where it points does not change.
text('mainframe.html',
     '>Send one program</a>',
     '>Tell me about one program</a>',
     ref='F4')

# ---------------- T-22 (Nov 16, 2026): Kids Kitchen, process and scale ----------------
# Josef's lines, word for word. local.html's words come from the canvas through plain.py
# and intent.py, so they change here, the same way T-19 and T-20 did it; the canvas file
# isn't touched. case-reels and work change in their templates, Studio in studio.json and
# shipped.json.
HERO_ROW = ('<div style="display: flex; justify-content: space-between; gap: 16px; align-items: baseline">'
            '<span style="color: #3E4640">%s</span><span style="flex: 1; border-bottom: 1px dotted #A6AAA2; '
            'transform: translateY(-4px)"></span><strong style="font-weight: 700; color: #16201C; white-space: nowrap">%s</strong></div>')
RC_ROW = ('<div style="display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 18px; padding: 12px 0; '
          'border-top: 1px solid #2B3D35; align-items: baseline"><span style="font-size: 14px; color: #B5C2BA; '
          'line-height: 1.45">%s</span><strong style="font-size: 18px; font-weight: 700; color: #F07A4E; text-align: right">%s</strong></div>')


def rc_json(rows):
    return '"rows": [' + ', '.join('{"k": "%s", "v": "%s"}' % r for r in rows) + ']'


# K4: the hero "Real result" card. Title and client line stay.
text('local.html',
     '>One cooking class, filmed on a phone, turned into a finished reel. August 2026.</p>',
     ">A 40-reel series for a children's nonprofit, cut by one engine.</p>",
     ref='K4')
K4_OLD = [('Clips in a typical class', '16 to 20'), ('Sorts the footage at', '29× real time'), ('Captioned steps', '9'),
          ('Feedback notes it now checks for itself', '3 of 3'), ('Computer time, start to finish', '~4 min')]
K4_NEW = [('Editing each reel, before', 'An evening'), ('Now', '~4 min'), ('Reels in the series', '40'),
          ('Posted without their yes', '0')]
text('local.html', ''.join(HERO_ROW % r for r in K4_OLD), ''.join(HERO_ROW % r for r in K4_NEW), ref='K4')

# K5: Results, Reels tab. Drawn once in the page and once in the tabs' state data, so both change.
# The date (AUG 2026) and the "Open the repo" link stay.
K5_OLD = [('Clips in a typical cooking-class shoot', '16 to 20'), ('Captioned steps in the finished reel', '9'),
          ('Machine time for the whole episode', '~4 min'), ('Mistakes the client caught in the first three rounds', '3 of 3 fixed'),
          ('Reels posted without the client approving them', '0')]
K5_NEW = [('Editing each reel, before', 'An evening'), ('Engine time each reel', '~4 min'), ('Reels in the series', '40'),
          ('Her notes it now checks on every reel', '3 of 3'), ('Posted without her yes', '0')]
K5_NOTE_OLD = ('Those three were uneven caption boxes, square corners and single words stranded on their own line. '
               'The tool now checks for all three on every reel, so nobody has to catch them twice.')
K5_NOTE = 'Every note she gives becomes a rule the engine checks on every reel after, so nobody catches the same thing twice.'
text('local.html', '>One shoot, one finished reel</h3>', '>Forty reels, one engine.</h3>', ref='K5')
# T-66 (H2-12): retired, it hit only the removed receipts tabs' data: text('local.html', '"title": "One shoot, one finished reel"', '"title": "Forty reels, one engine."', ref='K5')
text('local.html', ''.join(RC_ROW % r for r in K5_OLD), ''.join(RC_ROW % r for r in K5_NEW), ref='K5')
# T-66 (H2-12): retired, it hit only the removed receipts tabs' data: text('local.html', rc_json(K5_OLD), rc_json(K5_NEW), ref='K5')
text('local.html', '>' + K5_NOTE_OLD + '</p>', '>' + K5_NOTE + '</p>', ref='K5')
# T-66 (H2-12): retired, it hit only the removed receipts tabs' data: text('local.html', '"note": "' + K5_NOTE_OLD + '"', '"note": "' + K5_NOTE + '"', ref='K5')
# K5: a tap-to-see source per orange number, in row order. "3 of 3" and "0" keep theirs.
text('local.html',
     '''    reels: [
      "Each class gives 16 to 20 clips, from ten seconds to a couple of minutes each.",
      "One caption for each recipe step in the finished reel.",
      "Computer time from the log, from the first scan to the finished file. Time people spend reviewing comes on top of this.",
      "The client's three notes from the first rounds. The tool now checks for each one automatically.",
      "Every reel waits for the client's yes before it posts. None has gone out without it."
    ],''',
     '''    reels: [
      "Before the engine, she cut each class by hand. That took an evening.",
      "The engine's own log for the August 2026 shoot: about four minutes from clips in to finished reel.",
      "The full series the program has planned.",
      "The client's three notes from the first rounds. The tool now checks for each one automatically.",
      "Every reel waits for the client's yes before it posts. None has gone out without it."
    ],''',
     ref='K5')

# K7: the app offer, "HOW YOU KNOW IT WORKS".
text('local.html',
     'The app refuses broken entries, like a recipe with no photo. It runs hundreds of automatic checks every time it changes, and your staff try it before any family does.',
     'Your staff try every update before any family sees it.',
     ref='K7')

# ---------------- T-23 (Nov 16, 2026): Kids Kitchen, the person back in ----------------
# Josef's lines, word for word. Each replaces the T-22 line just written above, so the
# T-22 edits still have to hit first. case-reels (K3b) and work (K8b) change in their
# templates, Studio (K8b) in studio.json.
# K5b: the note under the Reels tab's rows, drawn once in the page and once in the tabs'
# state data, so it reads the same after the tabs switch away and back. Rows and sources stay.
K5B_NOTE = ('She caught three things in the first rounds: uneven caption boxes, square corners and words left '
            'alone on a line. The engine now checks for all three on every reel.')
text('local.html', '>' + K5_NOTE + '</p>', '>' + K5B_NOTE + '</p>', ref='K5b')
# T-66 (H2-12): retired, it hit only the removed receipts tabs' data: text('local.html', '"note": "' + K5_NOTE + '"', '"note": "' + K5B_NOTE + '"', ref='K5b')
# K7b: the app offer, "HOW YOU KNOW IT WORKS".
text('local.html',
     '>Your staff try every update before any family sees it.<',
     ">It won't take a broken entry, like a recipe with no photo, and your staff try every update before any family sees it.<",
     ref='K7b')

# ---------------- T-24 (Nov 17, 2026): Exhibit A says what is stored ----------------
# Josef's lines, word for word. Every label names what the field stores, and the bank
# comes out (the public run is a synthetic example). The old words come from the canvas
# through plain.py and W29; the canvas file isn't touched. comp3 (A6, A7) changes in
# _build/comp3.html. Exhibit A's numbers and its starting state stay as they are.
# A1: the line above the two buttons, chained after W29 (which still has to hit).
text('mainframe.html',
     "The code never divides by 100. The field definition allows two readings. See each one:",
     "The code never divides by 100, and the field fits 3.5% stored either way. See each one:",
     ref='A1')
# A2, A3: the two buttons. Their data-reading values, styles and starting state stay.
text('mainframe.html', '>A fraction</button>', '>Stored as 0.035</button>', ref='A2')
text('mainframe.html', '>A percentage</button>', '>Stored as 3.5</button>', ref='A3')
# A4: the verdict for the fraction state. It is drawn only from the page's state data
# (D.readings.fraction.ex.verdict); the percent verdict stays as plain.py wrote it.
text('mainframe.html',
     '"verdict": "What the bank means: 3.5% a year, stored as a fraction."',
     '"verdict": "Same code, right answer: 3.5% a year."',
     ref='A4')
# A5: the "4 · THE REAL DATA" card, the caption under 00 03 50 0C (plain.py writes the old line).
text('mainframe.html',
     ">The only one that can't be wrong about what your business actually stored.</p>",
     ">Reads 0.035: a fraction. The only one that can't be wrong about what your business actually stored.</p>",
     ref='A5')

# ---------------- T-33 (Nov 20, 2026): the site says what I do ----------------
# Josef's lines, word for word ("yes all, dont change bird league line"). Only the lines
# this pass already writes change here (R2 after W2, R4's rows and line after K4), plus
# R9's new block; the others change where they are written (plain.py, the canvas, the
# templates, tools/chrome.py, studio.json). Each still has to hit exactly once.
# R2: the Local Route card on the home page, the whole paragraph (V2, then W2).
text('index.html',
     "For shops and nonprofits around Sonoma County. Maybe it's a phone full of videos you'll never edit. Maybe it's a binder of lessons, or the one chore that eats every Thursday. Hand it over. You get back finished reels, an app with your name on it, or a chore that does itself, and you watch it work before you decide to go ahead.",
     "For shops and nonprofits around Sonoma County. Whatever keeps sliding to the bottom of the list, hand it over. Videos nobody edits, follow-ups nobody sends, the spreadsheet everyone avoids, the app you keep meaning to make. I build the AI tool that does it, and you watch it work before you decide to go ahead.",
     ref='R2')
# R4: the proof card beside the Local headline. Its labels are plain.py's (REAL RESULTS,
# BUILT WITH AI). No line under them, four rows, no client line. The rows are the card's
# own dotted rows (HERO_ROW): on wide screens a label wraps beside its value, and at 420px
# and under enhance.py's phone rule (T-20 F8) puts the label on its own line with the
# leader and value under it, so no type shrinks and no word is cut. That rule finds the
# rows as the card's second block now (enhance.py, T-33), and above 420px keeps each dotted
# leader at least 24px wide, as these longer labels wrap beside their values there. The rows
# take the 14px the line under the labels used to leave.
R4_ROWS = [('A planned 40-reel series for a nonprofit', '~4 min a reel'),   # T-66 (H2-10): was 'A 40-reel series for a nonprofit'
           ('A teaching app, iPhone, iPad, Android and web', 'Over 700 tests'),   # T-43 (Nov 23, 2026): was '535 tests'
           ('A birding league app, with real players in testing', 'zero lines of code to start'),   # T-46 (Nov 23, 2026): was 'A birding league with real players'
           ('A banking COBOL program, checked in public', '2 AIs compared')]
R4_ROW = HERO_ROW
text('local.html',
     "\n          <p style=\"margin: 12px 0 14px; color: #3E4640\">A 40-reel series for a children's nonprofit, cut by one engine.</p>",
     '', ref='R4')
text('local.html',
     '<div style="display: flex; flex-direction: column; gap: 7px">\n            ' + ''.join(HERO_ROW % r for r in K4_NEW),
     '<div style="display: flex; flex-direction: column; gap: 7px; margin-top: 14px">\n            ' + ''.join(R4_ROW % r for r in R4_ROWS),
     ref='R4')
text('local.html',
     '\n          <div style="margin-top: 16px; padding-top: 12px; border-top: 1.5px dashed #9AA097; display: flex; justify-content: space-between; gap: 12px; color: #5C625C; font-size: 12px">'
     "\n            <span>Client: a Sonoma County children's nonprofit</span>\n          </div>",
     '', ref='R4')
# R9: a fourth block after "Busywork, automated", the same card, no rows and no data-card
# (it isn't a pick's match, and final.py lists only the three priced offers). The empty
# first row stands where the other three keep their hidden "YOUR MATCH", so the four
# headings sit level. The grid holds two columns at most, so four sit two by two from
# 700px and one under another below that.
text('local.html',
     '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(340px, 100%), 1fr)); gap: 20px; align-items: stretch">\n\n      <article class="card-lift" data-card="reels"',
     '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, max(340px, calc(50% - 11px))), 1fr)); gap: 20px; align-items: stretch">\n\n      <article class="card-lift" data-card="reels"',
     ref='R9')
text('local.html',
     '<strong>Build from $3,000</strong> · support from $750/month</p>\n      </article>\n',
     '<strong>Build from $3,000</strong> · support from $750/month</p>\n      </article>\n'
     '\n      <article class="card-lift" style="display: flex; flex-direction: column; gap: 18px; padding: 30px 28px; background: #FBF8F1; border-radius: 2px; border: 2px solid #16201C; box-shadow: 6px 6px 0 #16201C;">'
     '\n        <div style="display: flex; justify-content: space-between; align-items: baseline; gap: 12px"></div>'
     "\n        <h3 style=\"margin: 0; font-family: 'Big Shoulders Display', Impact, sans-serif; font-weight: 800; text-transform: uppercase; font-size: 40px; line-height: 0.95\">Something else</h3>"
     '\n        <p style="margin: 0; font-size: 19px; font-weight: 600; line-height: 1.35">Not on this list? Tell me anyway. The Blueprint works the same for any job: I watch how it gets done, build a sample from your material, and give you a fixed price before any building starts.</p>'
     "\n        <p style=\"margin: auto 0 0; padding-top: 16px; border-top: 1.5px solid #16201C; font-family: 'JetBrains Mono', monospace; font-size: 14px\"><strong>Priced in the Blueprint</strong></p>"
     '\n      </article>\n',
     ref='R9')

# ---------------- T-46 (Nov 23, 2026): the launch fixes, Josef's four calls ----------------
# Josef's words, exactly as approved (old, then new). Only lines a pass before this one writes
# (the canvas through plain.py and intent.py) change here; call.html, start.html, work.html and
# tools/receipt.py change in their own files, the local status line in build.py, and the R4 row
# above in R4_ROWS. Each still has to hit exactly once.
# 2a: the headline. The home card's title, then Local's h1 (the orange part stays the span).
text('index.html', '>AI that works the first day<', '>See it working in a week<', ref='T46-2a')
text('local.html',
     '>AI that works the first day <span style="color: #F07A4E">and keeps working</span></h1>',
     '>See it working in a week, <span style="color: #F07A4E">and keep it working.</span></h1>',
     ref='T46-2a')
# 2b: split payment, in the Blueprint block.
text('local.html', "If you don't, the plan is still yours.",
     "If you don't, the plan is still yours. Half is due up front and half after the Day 7 sample. Stop at Day 7 and you owe nothing more.",
     ref='T46-2b')
# 2d: ownership, the FAQ "Who owns what?" (final.py reads the FAQ data from here).
text('local.html', 'The tool underneath is mine, and you can keep using it for as long as you like.',
     'The tool underneath is mine, and you can keep using it for good, with or without a plan. A plan pays for fixes, and for me to watch it when something it depends on changes.',
     ref='T46-2d')   # T-70 W4 (PLANS-1, Dec 11, 2026)
# 4a, 4b, 4c, 4d: accuracy on local.html. 4b: the About section's "Hey, I'm Josef." heading goes,
# so it starts "I grew up in Alaska"; the hero keeps its "I'm Josef.".
text('local.html', 'until MS took that work from him', 'until multiple sclerosis took that work from him', ref='T46-4a')
text('local.html', '<section id="josef" aria-labelledby="josef-h" ', '<section id="josef" ', ref='T46-4b')
text('local.html',
     "\n      <h2 id=\"josef-h\" style=\"margin: 0; font-family: 'Big Shoulders Display', Impact, sans-serif; font-weight: 800; "
     "text-transform: uppercase; font-size: clamp(44px, 5.2vw, 72px); line-height: 0.9\">Hey, I'm Josef.</h2>",
     '', ref='T46-4b')
text('local.html', '>Most AI projects quietly break by month two<', ">Most AI tools I've seen quietly break by month two<", ref='T46-4c')
text('local.html', 'went from zero lines of code to real users and an App Store submission',
     'went from zero lines of code to real players in testing and an App Store submission', ref='T46-4d')
# 4f: mainframe.html. Exhibit D is drawn from the tabs' state data only.
# T-47 (Nov 24, 2026, PROOF-1): Local links to the two sample pages, from the Day 14 line and the monthly report.
text('local.html', "Or a straight answer that you don't need me.</span>",
     "Or a straight answer that you don't need me. <a href=\"sample-blueprint.html\" style=\"color: #A93F17; font-weight: 600; white-space: nowrap\">See a sample plan →</a></span>",
     ref='P1-a')
text('local.html', "anything that broke and how I fixed it.</p>",
     "anything that broke and how I fixed it. <a href=\"sample-report.html\" style=\"color: #A93F17; font-weight: 600; white-space: nowrap\">See a sample report →</a></p>",
     ref='P1-b')
# T-47 (Nov 24, 2026, Josef: "we call it \"your pile\" way too often, that is not a common phrase"): "pile" off Local's headings.
text('local.html', '>Start here. What do you have a pile of?</h2>', '>Start here. What would you hand me?</h2>', ref='P1-c')
text('local.html', '>Bring your pile</h2>', '>Bring the work</h2>', ref='P1-d')
text('local.html', '>Free tools for your pile</h2>', '>Free tools</h2>', ref='P1-e')
text('mainframe.html', '{"k": "Lines changed", "v": "1"}', '{"k": "Lines changed", "v": "2"}', ref='T46-4f')
text('mainframe.html', 'Fixing that one line took both from unusable to mostly correct.',
     "Fixing that line, along with a second change I didn't control for, took both from unusable to mostly correct.",
     ref='T46-4f')
text('mainframe.html', 'THE FILE SETUP (JCL)', 'THE FILE SETUP (PROGRAM)', ref='T46-4f')
text('mainframe.html', 'THE REAL DATA', 'THE STORED DATA', ref='T46-4f')
text('mainframe.html', '>Four steps, each with a fixed scope and a fixed price<',
     '>Four steps, each with a fixed scope and a price agreed before it starts<', ref='T46-4f')
# 3m: the Limits line reads at the page's body size and color, in the same place. No word changes.
text('mainframe.html', '<p style="margin: 0; font-size: 14px; color: #5D6576; max-width: 72ch">Limits, plainly:',
     '<p style="margin: 0; max-width: 72ch">Limits, plainly:', ref='T46-3m')

# ---------------- T-48 (Nov 24, 2026, FIX-R2): two sides, support optional, three lines, R-02 fixes ----------------
# Josef's words, exactly as approved (old, then new). Only lines a pass before this one writes (the canvas through
# plain.py and intent.py, and the edits above) change here; the descriptions change in plain.py (home) and build.py
# (Local), the tools in tools/*.py, start, work and case-reels in their templates. Each edit first checks that its new
# words aren't already on the page, then has to hit exactly once.
def t48(page, old, new, ref):
    if new in pages[page]:
        problems.append('%s %s: already applied  (%s)' % (ref, page, new[:80]))
        return
    text(page, old, new, ref)


# R2-1 (A1): the home intro, after the dragoman line.
t48('index.html', "Out there, AI is loud and confusing. In here, I'll walk you through it one plain step at a time.",
    "There's a lot of hype around AI. I'll show you, in plain words, what it can do for your business.", ref='R2-1')
# R2-2 (D1): the Local Route card on the home page (R2 above wrote it).
t48('index.html', '>For shops and nonprofits around Sonoma County. ', '>For small businesses around Sonoma County. ', ref='R2-2')
# R2-3 (A2) and R2-4 (A3): Local, after the month-two story. "one-page" keeps the no-break span final.py gives it.
t48('local.html', 'I build for month two from the start.',
    "So I build it and test it on your real work, the way you'll use it every day. Everything I build is intended to keep working long after the demo.",
    ref='R2-3')
t48('local.html', 'Every month you get a one-page report you can read in a minute.',
    'With support, every month you get a one-page report you can read in a minute.', ref='R2-4')
# R2-5 (A4): About, the last paragraph's last sentence.
t48('local.html', 'That system is why the work comes out right.',
    'It catches mistakes, including mine, before you see the work.', ref='R2-5')
# R2-6 (B1): the busywork card's price line (R9 above wrote it). final.py reads the offer's description from this line.
t48('local.html', '<strong>Build from $3,000</strong> · support from $750/month</p>',
    '<strong>Build from $3,000</strong> · then On call $50/month or AI Consultant $750/month</p>', ref='R2-6')   # T-70 W2 (PLANS-1, Dec 11, 2026)
# R2-7 (C1) and R2-8 (D4): "We're a good fit if".
t48('local.html', '<li>One person on your side can say yes.</li>',
    '<li>Someone on your side can say yes within two weeks.</li>', ref='R2-7')
t48('local.html', '<li>Small businesses and nonprofits in Sonoma County and the North Bay. Remote works too.</li>',
    '<li>Small businesses in Sonoma County and the North Bay. Remote works too.</li>', ref='R2-8')
# T-77 M4 (MERGE-2, Dec 14, 2026): the county page's towns fold into the fit list. Words approved by Josef Dec 14, 4:01 PM.
t48('local.html', '<li>Small businesses in Sonoma County and the North Bay. Remote works too.</li>',
    '<li>Small businesses in Sonoma County: Santa Rosa, Petaluma, Rohnert Park, Cotati, Sebastopol, Windsor, Healdsburg, '
    'Sonoma and Cloverdale. The rest of the North Bay, and remote, work too.</li>', ref='T77-M4')
# R2-9 (D5): the monthly report step. The sentence keeps its period; P1-b's sample link stays after the paragraph.
t48('local.html', 'One page you can read in a minute and send to your board. It shows',
    'One page you can read in a minute. It shows', ref='R2-9')
# R2-10 (D7): Nonprofits, a short section after the fit and not-a-fit cards, before About, inside the same band.
# Its heading is set like "We're a good fit if" (h3, same face, weight and size); the text is the page's own body text.
# No new colors. Not in the header or the Menu.
t48('local.html',
    '    </div>\n  </div>\n</section>\n\n<!-- ============ LETTER ============ -->',
    '    </div>\n'
    '\n    <div style="display: flex; flex-direction: column; gap: 12px; max-width: 64ch">'
    "\n      <h3 id=\"nonprofits\" style=\"margin: 0; font-family: 'Big Shoulders Display', Impact, sans-serif; font-weight: 800; text-transform: uppercase; font-size: 30px\">Nonprofits</h3>"
    '\n      <p style="margin: 0">I do the same work for nonprofits at a steep discount. I like building for people who do good work. Most of these jobs come by word of mouth, so if someone sent you, tell me on the call.</p>'
    '\n    </div>\n'
    '  </div>\n</section>\n\n<!-- ============ LETTER ============ -->',
    ref='R2-10')
# R2-11 (E2): each quiz pick's link goes to its own card in "Three ready to go", not the top of the section.
# The cards get ids; the picks' links (in the page's state data) point at them. "Not sure" keeps #blueprint.
for k, cta in (('reels', 'See reels'), ('app', 'See custom apps'), ('flow', 'See automation')):
    t48('local.html', '<article class="card-lift" data-card="%s"' % k,
        '<article id="engine-%s" class="card-lift" data-card="%s"' % (k, k), ref='R2-11')
    t48('local.html', '"href": "#engines", "cta": "%s"' % cta, '"href": "#engine-%s", "cta": "%s"' % (k, cta), ref='R2-11')
# R2-12 (E9): Day 1.
t48('local.html', 'I come to you, anywhere in Sonoma County, and watch',
    'I come to you, anywhere in Sonoma County, or we meet on a video call, and watch', ref='R2-12')

# ---------------- T-49 (Nov 24, 2026, FIX-R2b): "with support" and "planned" in the last three places on Local ----------------
# Josef ruled that support is optional and that the 40 reels are planned; T-48 missed these three lines.
# Words exactly as approved. Each edit checks first that its new words aren't already on the page (t48 above).
# R2b-1: the Results tab for reels, the row label, both in the rendered row and in the tab's embedded data,
# so the tab shows the same words after a tap.
t48('local.html', '>Reels in the series<', '>Reels planned in the series<', ref='R2b-1')
# T-66 (H2-12): retired, it hit only the removed receipts tabs' data: t48('local.html', '"k": "Reels in the series"', '"k": "Reels planned in the series"', ref='R2b-1')
# R2b-2: the busywork card, HOW YOU KNOW IT WORKS.
t48('local.html', 'Each month you get one page showing what it did and anything it held for a person to check.',
    'On AI Consultant, each month you get one page showing what it did and anything it held for a person to check.', ref='R2b-2')   # T-70 W1 (PLANS-1, Dec 11, 2026)
# R2b-3: How it works, THE 1ST OF EVERY MONTH, The monthly report. The next sentence and the sample link stay.
t48('local.html', '>One page you can read in a minute. It shows',
    '>On AI Consultant, one page you can read in a minute. It shows', ref='R2b-3')   # T-70 W3 (PLANS-1, Dec 11, 2026)

# ---------------- T-51 (Nov 30, 2026, WORDS-1): Josef's four word picks from Nov 29 ----------------
# Words exactly as approved. K5 above writes the Results reels card's title; these replace it, in the rendered
# card and in the tab's embedded data, so a tap shows the same words. Each edit checks first that its new words
# aren't already on the page (t48 above). The Exhibit D title and the Mainframe description change in plain.py
# (W1-1, W1-3), the Mainframe bio in canvas/Mainframe.dc.html (W1-2), the case study in its template.
t48('local.html', '>Forty reels, one engine.</h3>', '>One engine, built for forty reels.</h3>', ref='W1-4')
# T-66 (H2-12): retired, it hit only the removed receipts tabs' data: t48('local.html', '"title": "Forty reels, one engine."', '"title": "One engine, built for forty reels."', ref='W1-5')

# ---------------- T-51 (Nov 30, 2026, WORDS-1b): the "without her yes" row off the reels scorecard ----------------
# Josef, Nov 29: a scorecard shows results a reader cares about; the promise that she approves every reel stays
# in plain sentences ("nothing posts without your yes"). K5 above writes the row; this takes it out of the rendered
# card and the tab's embedded data, so a tap shows the same four rows. Each removal checks first that it hasn't run.
def t51_drop(page, old, ref):
    if pages[page].count(old) == 0:
        problems.append('%s %s: already applied  (%s)' % (ref, page, old[:80]))
        return
    text(page, old, '', ref)


t51_drop('local.html', RC_ROW % ('Posted without her yes', '0'), ref='W1b-1')
# T-66 (H2-12): retired, it hit only the removed receipts tabs' data: t51_drop('local.html', ', {"k": "Posted without her yes", "v": "0"}', ref='W1b-1')

# ---------------- T-57 (Dec 1, 2026, CONSOLIDATE-2): R-03's plan, as Josef ruled it ----------------
# The words are R-03's (origin/review/R-03, _build/review/R-03.md, section 3d), word for word, except H1, which is
# Josef's own wording (Dec 1). Each edit's id is R-03's. The honest pull lines are R-03 3f's moves 1, 2, 3 and 5.
# Each edit checks first that it hasn't run (t48 and t51_drop above), then has to hit exactly once. The menu (M1 to
# M4) and the home page's phone buttons (H2) are in final.py's T-46 step; the home photo in enhance.py; comp3 (C1)
# and briefing (B1) in their templates; Work, Studio and the samples in their templates and tools.
def t57_cut(page, start, end, ref):
    """Take out everything from start up to (not including) end; each must be on the page once."""
    t = pages[page]
    if t.count(start) != 1 or t.count(end) != 1 or t.index(start) > t.index(end):
        problems.append('%s %s: cut markers not found once, in order  (%s)' % (ref, page, start[:60]))
        return
    a = t.index(start)
    pages[page] = t[:a] + t[t.index(end):]


sys.path.insert(0, str(Path(__file__).resolve().parent / 'tools'))
import studio as t57_studio                 # move 1's number and date: the same count work.html shows today (T-64)

# Home. H1 (Josef's wording), H3, H4, H5.
t48('index.html',
    "Hey, I'm Josef, your dragoman. That's the old word for the guide travelers trusted in a strange land. There's a lot of hype around AI. I'll show you, in plain words, what it can do for your business.",
    "Hey, I'm Josef, your dragoman, the old word for a guide travelers trusted in a strange land. I build AI tools for small businesses around Sonoma County, and for banks moving off COBOL.",
    ref='H1')
t48('index.html', '>The first step is small and the price is fixed.<',
    '>The first step is small and the price is agreed before it starts.<', ref='H3')
# T-66 (G2, Dec 7, 2026): the first step is the free call, linked.
t48('index.html', '>The first step is small and the price is agreed before it starts.<',
    '>We can start with <a href="/call.html" style="color: #A93F17">a free 15-minute call</a>, and any price is agreed before work starts.<', ref='T66-2p')
t51_drop('index.html', ' Videos nobody edits, follow-ups nobody sends, the spreadsheet everyone avoids, the app you keep meaning to make.', ref='H4')
t57_cut('index.html', '\n      <div style="display: flex; flex-direction: column; gap: 10px; max-width: 620px">\n        <span style="font-family: \'Newsreader\', Georgia, serif; font-weight: 300; font-size: clamp(28px, 3vw, 40px); line-height: 1.15; color: #E6E2D8">Dragoman <span class="pen">(n.)</span></span>',
        '\n      <div style="display: flex; flex-direction: column; gap: 10px; font-size: 15px">', ref='H5')

# Local. L1: the strip loses the COBOL row; Bird League's figure is Studio's own words (it may wrap, so no nowrap).
t51_drop('local.html', '<div style="display: flex; justify-content: space-between; gap: 16px; align-items: baseline"><span style="color: #3E4640">A banking COBOL program, checked in public</span><span style="flex: 1; border-bottom: 1px dotted #A6AAA2; transform: translateY(-4px)"></span><strong style="font-weight: 700; color: #16201C; white-space: nowrap">2 AIs compared</strong></div>', ref='L1')
t48('local.html', '<strong style="font-weight: 700; color: #16201C; white-space: nowrap">zero lines of code to start</strong>',
    '<strong style="font-weight: 700; color: #16201C; text-align: right">In testing on iPhone and Android</strong>', ref='L1')
# L5: "See all the work" moves under the strip. The strip takes the id "proof", so the hero's "See real results first"
# and start.html's "see the receipts" still land on real results.
t48('local.html', '      <!-- receipt -->\n      <figure class="rise3" style="margin: 0; justify-self: center; width: min(420px, 100%); transform: rotate(-1.6deg)">',
    '      <!-- receipt -->\n      <div id="proof" class="rise3" style="justify-self: center; width: min(420px, 100%); display: flex; flex-direction: column; gap: 22px">\n'
    '      <figure style="margin: 0; transform: rotate(-1.6deg)">', ref='L5')
t48('local.html', '        </div>\n      </figure>\n    </div>\n  </div>\n</header>',
    '        </div>\n      </figure>\n'
    '      <p style="margin: 0; font-size: 19px; text-align: center"><a href="work.html" style="color: #F07A4E; white-space: nowrap">See all the work →</a></p>\n'
    '      </div>\n    </div>\n  </div>\n</header>', ref='L5')
# Move 1, right under the hero's price line: the number and date from studio.py's own count.
T57_N, T57_SINCE = t57_studio.log_count()
t48('local.html', '<p style="margin: 0; font-family: \'JetBrains Mono\', monospace; font-size: 13px; color: #93A39A">Two weeks · fixed price · the $1,500 comes off the price if you go ahead</p>',
    '<p style="margin: 0; font-family: \'JetBrains Mono\', monospace; font-size: 13px; color: #93A39A">Two weeks · fixed price · the $1,500 comes off the price if you go ahead</p>\n'
    '        <p style="margin: 0; font-size: 16px; color: #C9D2CB">%d things shipped since %s, each with its date. '
    '<a href="work.html" style="color: #F07A4E; white-space: nowrap">See the build log →</a></p>' % (T57_N, T57_SINCE), ref='pull-1')   # T-64: the log is on work.html
# L2.
t48('local.html',
    "It works great in the demo. A few weeks later it has stopped working, or it sounds like nobody you know, and nobody can say what it does anymore. So I build it and test it on your real work, the way you'll use it every day. Everything I build is intended to keep working long after the demo. With support, every month you get a one-page report you can read in a minute.",
    "A few weeks after the demo, it has stopped working, or what it writes no longer sounds like your business. So I build it and test it on your real work, the way you'll use it every day.",
    ref='L2')
# L3 and L4 (ruling 13: no Busywork project runs for a client today).
t48('local.html',
    "These three already run on real projects, so they're quick, and you don't pay me to start from scratch. If yours is something else, that starts with a Blueprint too.",
    "Reels and apps already run on real projects, so they're quick, and you don't pay me to start from scratch.", ref='L3 L4')
for line in ('Send your clips. Get a month of finished, captioned reels back.',
             'What you teach or sell, in an app with your name on it.',
             'The one task that eats your week, rebuilt to run on its own.'):
    t51_drop('local.html', '\n        <p style="margin: 0; font-size: 19px; font-weight: 600; line-height: 1.35">%s</p>' % line, ref='L3')
# Moves 2 and 3: under each card's HOW YOU KNOW IT WORKS.
T57_DATED = '\n        <p style="margin: 0; font-size: 16px; color: #3B4540">%s</p>'
t48('local.html', 'the calls and bookings the reels bring in.</dd></div>\n        </dl>',
    'the calls and bookings the reels bring in.</dd></div>\n        </dl>'
    + T57_DATED % 'Running since Aug 2026: an evening of editing per reel, now about 4 minutes.', ref='pull-2')
t48('local.html', 'before any family sees it.</dd></div>\n        </dl>',
    'before any family sees it.</dd></div>\n        </dl>'
    + T57_DATED % "In testing on the nonprofit's own phones since Nov 7, with over 700 tests.", ref='pull-3')
# T-90 item 2 (Dec 22, 2026): after pull-3, so the older edits still find their text.
t48('local.html', 'your staff try every update before any family sees it.', 'your staff try every update before a customer sees it.', ref='T90-W2')
# L5: the Results section, and the script that only it used (tap a number for its source).
t57_cut('local.html', '<!-- ============ RECEIPTS ============ -->\n', '<!-- ============ THE ROUTE ============ -->', ref='L5')
t57_cut('local.html', '  // 1. Tap a number on a receipt to see where it comes from.\n', '  // 3. The picker opens three more questions', ref='L5')
# P3: the sample report is the last section of the sample Blueprint now.
t48('local.html', '<a href="sample-report.html" style="color: #A93F17; font-weight: 600; white-space: nowrap">See a sample report →</a>',
    '<a href="sample-blueprint.html#report" style="color: #A93F17; font-weight: 600; white-space: nowrap">See a sample report →</a>', ref='P3')
# L6.
t51_drop('local.html', ' Bird League, a competitive birding app, went from zero lines of code to real players in testing and an App Store submission.', ref='L6')
t51_drop('local.html', " On my own time I've built a birding league, an indie game matchmaker and a detective game for birders.", ref='L6')
# L7: "Bring the work", and its list form's script.
t57_cut('local.html', '<!-- ============ DROP-IN HOURS ============ -->\n', '<!-- ============ FREE TOOLS ============ -->', ref='L7')
t57_cut('local.html', '\n\n  // 4. Drop-in list.\n', '\n})();\n</script>\n</body>', ref='L7')
# L8: the Free tools section becomes one link.
t57_cut('local.html', '<section id="tools" aria-labelledby="tools-h"', '<section id="contact" aria-labelledby="contact-h"', ref='L8')
t48('local.html', '<!-- ============ FREE TOOLS ============ -->\n',
    '<!-- ============ FREE TOOLS ============ -->\n'
    '<div id="tools" style="background: #F2EDE1">\n'
    '  <p style="max-width: 1240px; margin: 0 auto; padding: 0 clamp(16px, 4vw, 48px) clamp(56px, 7vw, 88px); font-size: 19px">'
    '<a href="work.html#free" style="color: #A93F17; font-weight: 600; white-space: nowrap">Try a free tool first →</a></p>\n'
    '</div>\n\n', ref='L8')

# Mainframe. F1 to F8, and move 5.
t48('mainframe.html', '<a href="#correspondence" class="seal"', '<a href="briefing.html#ask=briefing" class="seal"', ref='F1')
t48('mainframe.html', '>ACCTPROC · public run · Aug 2026<', '>ACCTPROC · made-up test program · Aug 2026<', ref='F2')
t48('mainframe.html', '>Translating COBOL is nearly free now. Getting it wrong still costs what it always did.</h2>',
    '>What AI changed about COBOL migrations</h2>', ref='F3')
t48('mainframe.html',
    '<p style="margin: 0">On February 23, 2026, an AI lab described Claude Code reading and translating COBOL, and IBM had its worst trading day since 2000.<sup style="font-size: 11px; color: #A93F17">1</sup> By then AWS was already offering its own mainframe transformation agent at no charge.',
    '<p style="margin: 0">By February 2026, AI tools could read and translate COBOL, and AWS was offering its own mainframe transformation agent at no charge.',
    ref='F3')
# Note 1 goes; the list starts at 2, so the notes still match their numbers in the text (2 to 6).
t51_drop('mainframe.html', '\n      <li>Market reaction to Anthropic\'s COBOL post, Feb 23, 2026. <a href="https://futurumgroup.com/insights/ibm-vs-anthropic-a-tale-of-the-cobol-modernization-tape/">Futurum Group</a>.</li>', ref='F3')
t48('mainframe.html', '<ol style="flex: 999 1 640px;', '<ol start="2" style="flex: 999 1 640px;', ref='F3')
t51_drop('mainframe.html', 'On a real mainframe, the records disagree. The code says one thing, the field layouts suggest another, the job setup a third, and the real data shows something else. ', ref='F4')
t48('mainframe.html', 'Both got the hard technical parts right on the first try. The mistakes left over were the kind that look correct.',
    'The mistakes they made were the kind that look correct.', ref='F5')
t51_drop('mainframe.html', '\n      <p style="margin: 0; font-family: \'Newsreader\', Georgia, serif; font-style: italic; font-size: 20px; color: #12161F">Anyone who promises "100% equivalence" without this list is promising something no one can check.</p>', ref='F6')
t48('mainframe.html', "I'm the one who checks what the veterans and the AIs both assume, and I do it in public, with my misses published next to my results.",
    "I check what the veterans and the AIs both assume, in public, with my misses published next to my results.", ref='F7')
T57_ROW = ('\n      <a href="%s" class="quiet" style="display: flex; justify-content: space-between; align-items: center; gap: 16px; min-height: 76px; '
           'padding: 0 4px; border-bottom: 1px solid #12161F; color: #12161F; text-decoration: none; transition: background 160ms ease, color 160ms ease">'
           '<span style="font-family: \'Newsreader\', Georgia, serif; font-size: 26px">%s</span><span aria-hidden="true" style="font-family: \'JetBrains Mono\', monospace">→</span></a>')
t51_drop('mainframe.html', T57_ROW % ('briefing.html#ask=survey', 'Start a Survey'), ref='F8')
t51_drop('mainframe.html', T57_ROW % ('comp3.html', 'Try the field decoder'), ref='F8')
t48('mainframe.html', (T57_ROW % ('briefing.html#ask=briefing', 'Request a briefing'))[1:],
    (T57_ROW % ('briefing.html#ask=briefing', 'Request a briefing'))[1:]
    + '\n      <p style="margin: 0; padding: 14px 4px; font-size: 16px; color: #3A4252">The code and every miss, public since Aug 2026.</p>', ref='pull-5')

# ---------------- T-58 (Dec 1, 2026, POLISH-1): Mainframe's notes start at 1 again ----------------
# T-57 (F3) took note 1 out and started the list at 2, so a reader saw notes 2 to 6 and a missing 1. The list starts
# at 1 now, and every note marker in the text moves down one to match (2 becomes 1, and so on). Each marker links
# to its own note (#note-N on the note's <li>). Numbering and links only: no words change. It checks first that it
# hasn't run, then each piece has to hit exactly as counted.
def t58_notes(page, ref):
    t = pages[page]
    if 'id="note-1"' in t:
        problems.append('%s %s: already applied  (note ids)' % (ref, page))
        return
    ol = '<ol start="2" style="flex: 999 1 640px;'
    if t.count(ol) != 1:
        problems.append('%s %s: %d matches, expected 1  (%s)' % (ref, page, t.count(ol), ol))
        return
    a = t.index(ol)
    b = t.index('</ol>', a)
    lis = t[a:b].count('\n      <li>')
    body = t[a:b].replace('<ol start="2" style=', '<ol style=', 1)
    n = [0]

    def li(m):
        n[0] += 1
        return '\n      <li id="note-%d">' % n[0]
    body = re.sub(r'\n      <li>', li, body)
    sup = re.compile(r'(<sup style="[^"]*">)([2-9])(</sup>)')
    head = t[:a]
    found = sup.findall(head)
    if lis != 5 or len(found) != 6 or sorted({int(x[1]) for x in found}) != [2, 3, 4, 5, 6]:
        problems.append('%s %s: expected 5 notes and 6 markers (2 to 6), found %d notes and %s'
                        % (ref, page, lis, [x[1] for x in found]))
        return
    head = sup.sub(lambda m: '%s<a href="#note-%d" style="color: inherit">%d</a>%s'
                   % (m.group(1), int(m.group(2)) - 1, int(m.group(2)) - 1, m.group(3)), head)
    pages[page] = head + body + t[b:]


t58_notes('mainframe.html', ref='N1')


# ---------------- T-66 (Dec 7, 2026, H2-36): each note marker's link says which note it opens ----------------
# A screen reader heard only "1" to "5". Each marker link gets the name "Note N"; the visible number stays.
def t66_note_names(page, ref):
    t = pages[page]
    rx = re.compile(r'<a href="#note-(\d)" style="color: inherit">(\d)</a>')
    found = rx.findall(t)
    if len(found) != 6 or any(a != b for a, b in found):
        problems.append('%s %s: expected 6 note links, found %d' % (ref, page, len(found)))
        return
    # T-98: 10px of room around each small number (24px or more to tap); padding on inline text moves no line
    pages[page] = rx.sub(lambda m: '<a href="#note-%s" aria-label="Note %s" style="color: inherit; padding: 8px 10px; margin: 0 -10px">%s</a>'
                         % (m.group(1), m.group(1), m.group(2)), t)


t66_note_names('mainframe.html', ref='T66-2aa')

# ---------------- T-59 (Dec 1, 2026, NAV-1): Josef's fixes on Local (he ruled them "Agreed", 1:41 PM) ----------------
# B2: the hero no longer opens on his name (Home's "Hey, I'm Josef" and Mainframe's "I'm Josef Stephens." stay).
# B4: "Try a free tool first →" moves from above the closing heading to under the reply line, a quiet third choice
# under the two buttons; the band it sat in goes, so the section above runs straight into the closing one.
# B5: the story section ends closer to the questions: the same gap as between "why" and the picker (the first
# section's bottom, clamp(64px, 8vw, 112px), plus the picker's top, clamp(48px, 6vw, 80px): 112px on a phone,
# 192px at 1440), where it was the story's 72 to 120px plus the questions' 72 to 120px. Each edit checks first
# that it hasn't run, then has to hit exactly once.
t48('local.html', "color: #C9D2CB\">I'm Josef. Hand me the work you never get to.",
    "color: #C9D2CB\">Hand me the work you never get to.", ref='B2')
if 'Try a free tool first →</a></p>\n  </div>\n</section>' in pages['local.html']:
    problems.append('B4 local.html: already applied  (the free tool line under the reply line)')
else:
    t57_cut('local.html', '<!-- ============ FREE TOOLS ============ -->\n<div id="tools"',
            '<section id="contact" aria-labelledby="contact-h"', ref='B4')
    text('local.html', '<span><span id="sr-clock" hidden>afternoon</span><span id="sr-status"></span></span>\n    </p>\n',
         '<span><span id="sr-clock" hidden>afternoon</span><span id="sr-status"></span></span>\n    </p>\n'
         '    <p style="margin: 0; font-size: 18px"><a href="work.html#free" style="display: inline-flex; align-items: center; '
         'min-height: 44px; color: #F07A4E; font-weight: 600; white-space: nowrap">Try a free tool first →</a></p>\n', ref='B4')
t48('local.html', '<section id="josef" style="background: #F2EDE1">\n  <div style="max-width: 1240px; margin: 0 auto; '
    'padding: clamp(72px, 9vw, 120px) clamp(16px, 4vw, 48px); display: grid;',
    '<section id="josef" style="background: #F2EDE1">\n  <div style="max-width: 1240px; margin: 0 auto; '
    'padding: clamp(72px, 9vw, 120px) clamp(16px, 4vw, 48px) clamp(64px, 8vw, 112px); display: grid;', ref='B5')
t48('local.html', '<section id="faq" aria-labelledby="faq-h" style="background: #F2EDE1">\n  <div style="max-width: 1240px; '
    'margin: 0 auto; padding: clamp(72px, 9vw, 120px) clamp(16px, 4vw, 48px);',
    '<section id="faq" aria-labelledby="faq-h" style="background: #F2EDE1">\n  <div style="max-width: 1240px; '
    'margin: 0 auto; padding: clamp(48px, 6vw, 80px) clamp(16px, 4vw, 48px) clamp(72px, 9vw, 120px);', ref='B5')

# ---------------- T-60 (Dec 1, 2026, POLISH-2): the guide line, fewer repeats ----------------
# G1: Home's hero line, Josef's words exactly as he ruled them (Dec 1): the guide is tied to AI.
# G3: Home, "How I work, on either side": the insurance sentence goes; the bios on Local and Mainframe tell that story.
# G4: Local, "Questions people ask", the robot answer: "nothing goes out until a person..." stays in the hero and on each
# offer card, and goes here. final.py reads the FAQ data from the page, so it follows. Each edit checks first that it
# hasn't run, then has to hit exactly once. The tool names (G2) are in tools/chrome.py, the tool scripts, work.html,
# comp3.html, plain.py and shipped.json; Mainframe's contour lines (G5) in theme.py.
t48('index.html',
    "Hey, I'm Josef, your dragoman, the old word for a guide travelers trusted in a strange land. I build AI tools",
    "Hey, I'm Josef, your dragoman, the old word for a guide travelers trusted in a strange land. "
    "AI is the strange land now, and I'll help guide you through it. I build AI tools", ref='G1')
t51_drop('index.html', " I sold insurance for years and learned to give the honest answer even when it cost me the sale.", ref='G3')
t48('local.html', "Not if it goes through me. You approve the style up front, and nothing goes out until a person has read it and you've said yes.",
    "Not if it goes through me. You approve the style up front, and every piece is checked against it.", ref='G4')

# ---------------- T-62 (Dec 6, 2026, REAL-1): Local's results button goes to Studio, Deepcuts on the results card ----------------
# Josef ruled Dec 4: "When you press see real work first it should take you to Studio, not just reroute you to somewhere
# on the page youre already on" and "deepcuts isnt in the first showing of my projects, thats wrong".
# T62-1: the hero's "See real results first" (plain.py words it) goes to the Studio page, root-relative like the menu's
# links. Its words stay. The strip keeps id="proof", so start.html's "see the receipts" still lands on it.
# T62-2: a fourth row on the REAL RESULTS card, after the birding league row and built from its markup (its value is not
# nowrap, so it may wrap). Deepcuts' line is Studio's own ("In testing on iPhone"). Each edit checks first that it
# hasn't run, then has to hit exactly once.
t48('local.html', '<a href="#proof" class="ghost"', '<a href="/work.html" class="ghost"', ref='T62-1')   # T-64: Studio is part of the Work page
T62_ROW = ('<div style="display: flex; justify-content: space-between; gap: 16px; align-items: baseline"><span style="color: #3E4640">%s</span>'
           '<span style="flex: 1; border-bottom: 1px dotted #A6AAA2; transform: translateY(-4px)"></span>'
           '<strong style="font-weight: 700; color: #16201C; text-align: right">%s</strong></div>')
T62_BIRD = T62_ROW % ('A birding league app, with real players in testing', 'In testing on iPhone and Android')
t48('local.html', T62_BIRD,
    T62_BIRD + T62_ROW % ('An app that matches indie games to how you play', 'In testing on iPhone'), ref='T62-2')

# ---------------- T-63 (Dec 6, 2026, LAUNCH-BL-1): the Bird League launch switch ----------------
# The flag is studio.json's "launched" on the birdleague product, read through tools/studio.py's launch(), the same
# check Studio's own card uses (one copy of the flag; a missing or non-boolean value, or a launched app whose
# "app_store" isn't an App Store address, stops the build there). Off: nothing here runs, every page exactly as before.
# On: T63-1, Local's REAL RESULTS birding row says Studio's launch words, and its label drops "in testing", which
# would contradict them (LAUNCH-BL-1b); T63-2, the Work card's sentence says the app is out. Android stays out until
# Google Play production is live (a later switch). Each edit checks first that it hasn't run, then has to hit
# exactly once.
if t57_studio.launch(t57_studio.load()[0]):
    t48('local.html', T62_BIRD,
        T62_ROW % ('A birding league app, with real players', t57_studio.LAUNCH_STATUS), ref='T63-1')
# T63-2 (the Work card's sentence) retired by T-64 (Dec 7, 2026): tools/studio.py writes work.html and swaps
# "has real players in testing" for "is out on the App Store" itself, from the same switch (work.json's "launch").

# ---------------- T-67 (Dec 8, 2026, AIKEY-1): Home says what COBOL is ----------------
# Josef, Dec 8: a friend reading Home tripped on "COBOL" in its second sentence. T67-1: the hero sentence says what it
# is, Josef's approved words exactly. T67-2, the "New to AI? Start with the AI Key" link under the two route buttons,
# is in final.py's T-46 step, which is where those buttons are written. Checks first that it hasn't run, then has to
# hit exactly once.
# Dec 8, T-67b: Josef made it general ("The COBOL needs to be much more general").
t48('index.html',
    "I build AI tools for small businesses around Sonoma County, and for banks moving off COBOL.",
    "I build AI tools for small businesses around Sonoma County, and for organizations moving off COBOL, "
    "the decades-old code still running much of banking, insurance and government.", ref='T67-1')

# ---------------- T-70 (Dec 11, 2026, PLANS-1): the three plans on Local ----------------
# Josef ruled three plans on Dec 8 (On call $50/month, AI Consultant $750/month, Fix call $200) and approved these
# exact words on Dec 11. W1 to W4 are the second strings of R2b-2, R2-6, R2b-3 and T46-2d above. W7, the plans, is a
# section of its own after How it works and before "We're a good fit if". It is added here, not in the canvas, because
# every word change on Local since the voice pass lives in this file (R2-10 added the Nonprofits section the same way),
# and plain.py and intent.py, which run before this pass, never see these words. The cards stack on phones in this
# order (AI Consultant, On call, Fix call); from 940 px of content the featured card takes the left column and the
# other two stack on the right. The featured card is marked the way the picker marks a matched card (3px orange
# border, the deeper shadow); the promise box is the AI Key's habit box (orange top border). final.py reads the three
# h3s for Local's offers (name before " · ", price after) and keeps the AI Consultant price free to wrap (HELD).
PLAN_CARD = 'display: flex; flex-direction: column; gap: 18px; padding: 30px 28px; background: #FBF8F1; border-radius: 2px; '
PLAN_H3 = ("margin: 0; font-family: 'Big Shoulders Display', Impact, sans-serif; font-weight: 800; text-transform: uppercase; "
           "font-size: clamp(30px, 3.4vw, 40px); line-height: 0.95")
PLAN_H4 = "margin: 0; font-family: 'Big Shoulders Display', Impact, sans-serif; font-weight: 800; font-size: 22px; line-height: 1"
PLAN_UL = 'margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 8px; font-size: 16px'
PLAN_LIST = ('        <div style="display: flex; flex-direction: column; gap: 10px">\n'
             '          <h4 style="' + PLAN_H4 + '">%s</h4>\n'
             '          <ul style="' + PLAN_UL + '">\n%s'
             '          </ul>\n'
             '        </div>\n')


def plan_items(*lines):
    return ''.join('            <li>%s</li>\n' % x for x in lines)


PLANS = (
    '\n<!-- ============ PLANS ============ -->\n'
    '<section id="plans" aria-labelledby="plans-h" style="background: #F2EDE1">\n'
    '  <div style="max-width: 1240px; margin: 0 auto; padding: clamp(72px, 9vw, 120px) clamp(16px, 4vw, 48px); display: flex; flex-direction: column; gap: 48px">\n'
    '    <div style="display: flex; flex-direction: column; gap: 14px; max-width: 760px">\n'
    "      <h2 id=\"plans-h\" style=\"margin: 0; font-family: 'Big Shoulders Display', Impact, sans-serif; font-weight: 800; text-transform: uppercase; font-size: clamp(44px, 5.6vw, 80px); line-height: 0.9\">After it's built</h2>\n"
    '      <p style="margin: 0; font-size: 19px; color: #3B4540">Pick a plan, or none. Without one, nobody watches the tool day to day, and a Fix call gets it going again when it stops.</p>\n'
    '    </div>\n'
    '\n'
    '    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 460px), 1fr)); grid-template-rows: auto 1fr; gap: 20px; align-items: start">\n'
    '\n'
    '      <article id="plan-consultant" style="' + PLAN_CARD + 'border: 3px solid #E8592B; box-shadow: 10px 10px 0 #16201C; grid-row: span 2">\n'
    '        <h3 style="' + PLAN_H3 + '">AI Consultant · $750 a month</h3>\n'
    '        <p style="margin: 0">Your own AI person, for less than a part-time hire. Three months to start, then month to month.</p>\n'
    + PLAN_LIST % ('Every month:', plan_items(
        'A new tool, automation or fix, up to about a day of building.',
        'An hour with me, in person in Sonoma County or on video, on what worked and what to build next.',
        'One page on the 1st: hours saved, money brought in, what broke and how I fixed it.',
        'A scam bulletin for your staff, and a short training every quarter.',
        "A check of whether ChatGPT and Google's AI answers mention you when locals ask, plus one fix."))
    + PLAN_LIST % ('Anytime:', plan_items(
        'AI that writes like you, and a checker your staff can run on any draft.',
        'My yes or no on any AI tool before you pay for it, and a yearly look at what you spend on software.',
        'Replies the same business day, about anything AI in your business.'))
    + '        <div style="display: flex; flex-direction: column; gap: 10px; background: #FBF8F1; border: 1.5px solid #CFC6B2; border-top: 6px solid #C2461B; border-radius: 2px; padding: clamp(16px, 2.4vw, 24px)">\n'
    "          <p style=\"margin: 0; font-weight: 700\">If your report doesn't show the plan paying for itself by month three, month four is free.</p>\n"
    '          <p style="margin: 0">Paying for itself means the hours saved, at the rate you set on day one, plus the money brought in, reach $750 a month.</p>\n'
    '        </div>\n'
    '        <p style="margin: 0; font-size: 15px; color: #3B4540">I take five Consultant clients at a time.</p>\n'
    '      </article>\n'
    '\n'
    '      <article id="plan-oncall" style="' + PLAN_CARD + 'border: 2px solid #16201C; box-shadow: 6px 6px 0 #16201C">\n'
    '        <h3 style="' + PLAN_H3 + '">On call · $50 a month</h3>\n'
    '        <p style="margin: 0">I keep an eye on what I built for you and fix it when it breaks. Message me anytime and I reply within two business days. New work gets its own quote.</p>\n'
    '      </article>\n'
    '\n'
    '      <article id="plan-fix" style="' + PLAN_CARD + 'border: 2px solid #16201C; box-shadow: 6px 6px 0 #16201C">\n'
    '        <h3 style="' + PLAN_H3 + '">Fix call · $200, no plan needed</h3>\n'
    "        <p style=\"margin: 0\">Fixes are free for 30 days after you sign off on a tool. After that, this is for any tool I built when you're not on a plan. The $200 is paid up front and covers finding the problem and up to an hour of fixing. Past that, $150 an hour or a quote before I go on. I reply within five business days. Four months of On call costs the same as one Fix call.</p>\n"
    '      </article>\n'
    '\n'
    '    </div>\n'
    '  </div>\n'
    '</section>\n')
t48('local.html', '\n<!-- ============ COMPARE + FIT ============ -->', PLANS + '\n<!-- ============ COMPARE + FIT ============ -->', ref='T70-W7')


# ---------------- T-71 (PHOTO-1, Dec 11, 2026): Local's About words, approved by Josef Dec 11 ----------------
# After plain.py (lines 171 to 173), R2-5 and L6, which write these two paragraphs today.
t48('local.html', "I taught myself to build software with AI. In 2026 a Sonoma County children's nonprofit became my first client.",
    "I taught myself to build software with AI, and I hold every job to what Alaska taught me: it isn't done until it works. In 2026 a Sonoma County children's nonprofit became my first client.",
    ref='T71-W1')
t48('local.html', 'Behind all of it is a simple system I built for myself: written rules the AI has to follow, and checks that have to pass before anything goes out. It catches mistakes, including mine, before you see the work.</p>',
    'Behind all of it is a system I built for myself: written rules the AI has to follow, and checks that have to pass before anything goes out. If a check fails, the work waits until it passes, every time. It catches mistakes, including mine, before you ever see them.</p>',
    ref='T71-W2')
t48('local.html', 'It catches mistakes, including mine, before you ever see them.</p>\n',
    'It catches mistakes, including mine, before you ever see them.</p>\n'
    '      <p style="margin: 0; font-size: 19px">Everything I finish goes on a public <a href="work.html#log" style="color: #F07A4E">build log</a> with its date, so you can check my record before we ever talk.</p>\n',
    ref='T71-W3')


# ---------------- T-72 (GRANDPA-1, Dec 11, 2026): Local's About names his grandpa by relation, ruled by Josef Dec 11 ----------------
t48('local.html', 'learned to work next to my granny and Leland, two hardcore Alaskans',
    'learned to work next to my granny and grandpa, two hardcore Alaskans', ref='T72-W1')


# ---------------- T-75 (FOUND-1, Dec 12, 2026): Local's Day 1 line links the Sonoma County page ----------------
# T-77: the Day 1 link went with the county page
# (it was T75-W5: 'anywhere in Sonoma County' linked /sonoma-county.html; the words stay, with no link).


# ---------------- T-77 (MERGE-2, Dec 14, 2026): the county page folds into Local, words approved by Josef Dec 14, 4:01 PM ----------------
# M3: a small label above Local's h1, so a Sonoma County reader sees home in the first second. Styled like the kicker
# on the chrome.py pages (mono, 13px, letter-spaced, the accent on this dark hero); the negative margin keeps it close
# to the h1 inside the column's 28px gap, so the headline and the two buttons move down about 30px at 390.
t48('local.html', '        <h1 class="rise2" style="margin: 0; font-family: \'Big Shoulders Display\'',
    '        <p class="kick rise2" style="margin: 0 0 -16px; font-family: \'JetBrains Mono\', monospace; font-size: 13px; '
    'letter-spacing: 0.1em; color: #F07A4E">Santa Rosa · Sonoma County</p>\n'
    '        <h1 class="rise2" style="margin: 0; font-family: \'Big Shoulders Display\'', ref='T77-M3')

# ---------------- T-80 (OWN-1, Dec 17, 2026): the client owns what the AI learns, ruled by Josef Dec 17 ----------------
# Option 1 of the "AI you own" draft: the tool stays Josef's; the memory file and playbooks are the client's.
t48('index.html', "Your accounts, your data, and it's in the contract.",
    "Your accounts and your data, including what the AI learns about your business. It's in the contract.",
    ref='T80-W1')
# W2: Local's FAQ "Who owns what?" (final.py reads the FAQ data from the visible answer).
t48('local.html', 'The tool underneath is mine, and you can keep using it for good, with or without a plan.',
    'The tool underneath is mine, and you can keep using it for good, with or without a plan. '
    'The playbooks and the memory file it works from are yours too: plain files in your account that any builder can pick up.',
    ref='T80-W2')

# ---------------- T-86 (EXHIBIT-1, Dec 21, 2026): Exhibits C and D and the Limits line match the public checker's run ----------------
t48('mainframe.html', 'The silent damage</button>',
    'The letter that stopped it</button>', ref='T86-W1')
t48('mainframe.html', '"title": "Damage with no error message."',
    '"title": "One accented letter stopped the run."', ref='T86-W2')
t48('mainframe.html', 'One translation read the text with the wrong character set. Special characters in names and account numbers turned into junk, and nothing complained.',
    'One translation expected plain English letters only. An accented letter in an account number stopped it with an error, and the accounts after it were never reported.', ref='T86-W3')
t48('mainframe.html', 'The number fields were fine, so the damage landed in exactly the fields nobody checks with math.',
    'It got the amount right on all 10,000 ordinary test accounts. It took one odd record to find this.', ref='T86-W4')
t48('mainframe.html', '"v": "US-ASCII, silently"',
    '"v": "Assumed US-ASCII"', ref='T86-W5')
t48('mainframe.html', '{"k": "Fields affected", "v": "Text only"}',
    '{"k": "Fields affected", "v": "Account number"}', ref='T86-W6')
t48('mainframe.html', '{"k": "Raises an error", "v": "No"}',
    '{"k": "Raises an error", "v": "Yes, partway through"}', ref='T86-W7')
t48('mainframe.html', 'An early version of my test program described the input file the wrong way. Both AIs believed it, read numbers as text, and every field after the account type landed in the wrong place.',
    "An early version of my test program said the input file was lines of text. It isn't. Both AIs believed it. The one I published reports the first account, loses the rest and shows no error.", ref='T86-W8')
t48('mainframe.html', '"v": "Fields in the wrong place"',
    '"v": "1 of 3 accounts reported"', ref='T86-W9')
t48('mainframe.html', "So far I've compared the code. Running all three versions on the same data file and comparing the output hasn't been done yet.",
    'All three versions have now run on the same data. The COBOL ran on a free compiler, not a mainframe.', ref='T86-W10')
t48('mainframe.html', 'The mistakes they made were the kind that look correct.',
    'Most of the mistakes looked correct.', ref='T86-W11')

# ---------------- T-87 (EXHIBIT-2, Dec 21, 2026): Exhibit C and the Limits line say what the mainframe-format test found ----------------
t48('mainframe.html', 'The other translation flagged the character set as a question instead of guessing.',
    'The other translation flagged the character set as a question. I followed its note and gave it the same accounts in mainframe format. It paid no interest to anyone and showed no error.', ref='T87-W1')
t48('mainframe.html', 'It got the amount right on all 10,000 ordinary test accounts. It took one odd record to find this.',
    'Both got every amount right on 10,000 ordinary test accounts. Neither handled the same accounts in mainframe format.', ref='T87-W2')
t48('mainframe.html', '{"k": "Fields affected", "v": "Account number"}',
    '{"k": "Fields affected", "v": "Account number, account type"}', ref='T87-W3')
t48('mainframe.html', '{"k": "Raises an error", "v": "Yes, partway through"}',
    '{"k": "Raises an error", "v": "Only Translation 2"}', ref='T87-W4')
t48('mainframe.html', 'The COBOL ran on a free compiler, not a mainframe.',
    'The COBOL ran on a free compiler, not a mainframe, and I made the mainframe-format file on a PC.', ref='T87-W5')

# ---------------- T-88 (SIGN-IT-1, Dec 22, 2026): the playable page's card, above the exhibits ----------------
SIGN_IT = '''      <a href="would-you-sign-it.html" class="signit" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr)); max-width: 820px; background: #FBF9F4; border: 1px solid #12161F; color: #12161F; text-decoration: none">
        <img src="images/would-you-sign-it.jpg" width="1000" height="560" alt="A bank with one lit window on a dark street" style="display: block; width: 100%; height: auto; align-self: stretch; object-fit: cover">
        <span style="display: flex; flex-direction: column; align-items: flex-start; justify-content: center; gap: 12px; padding: 24px">
          <strong style="font-family: 'Newsreader', Georgia, serif; font-weight: 300; font-size: 32px; line-height: 1.05">Would you sign it?</strong>
          <span style="font-size: 18px">This is a short game I made. It's 2:00 AM at a made-up bank, AI translated the bank's program and it passed every test, and now it needs your signature before it goes live.</span>
          <span style="display: inline-flex; align-items: center; min-height: 52px; padding: 0 24px; background: #12161F; color: #F4F1EA; font-weight: 600">Play the night →</span>
        </span>
      </a>

'''
t48('mainframe.html', '      <div role="tablist" aria-label="Exhibits"', SIGN_IT + '      <div role="tablist" aria-label="Exhibits"', ref='T88-W1')

# ---------------- T-91 (EXHIBIT-3, Dec 22, 2026): Exhibit D says what the third test found ----------------
t48('mainframe.html', "Fixing that line, along with a second change I didn't control for, took both from unusable to mostly correct.",
    'I fixed that line and added some comments, and both came out mostly correct. Then I wanted to know which change did it, so I had Claude translate each version ten times. With the wrong line, none of the ten got the 10,000 test accounts right. With only that line fixed, all ten did.', ref='T91-W1')

# ---------------- T-93 (PROOF-1, Dec 23, 2026): the Proof Machine, linked where a side-by-side run comes up ----------------
t48('mainframe.html', "and it checks your vendor's work the same way it checks mine.</p>",
    """and it checks your vendor's work the same way it checks mine. If you have both files from one night, my free <a href="proof-machine.html" style="color: #F07A4E; white-space: nowrap">Proof Machine</a> will compare them and show you what doesn't match.</p>""", ref='T93-W1')

# T-93: Josef owns the Checker and the client uses it for good (Josef, Dec 23, 2026, picked on the card "Who owns the Mainframe Checker after a client pays for it?")
t48('mainframe.html', 'yours to keep and rerun', 'use it forever', ref='T93-W3')   # first: t48 skips an edit whose new words are already on the page
t48('mainframe.html', 'I build the tool that checks them, and you keep it.', 'I build the tool that checks them, and you can use it forever.', ref='T93-W2')
t48('mainframe.html', 'The checker I build is yours, and it runs without me.', 'The checker I build stays mine, but you can use it forever, with or without me.', ref='T93-W4')

# ---------------- T-97 (BANK-1, Dec 24, 2026): Move the Bank, linked where the four steps say you can see it work first ----------------
t48('mainframe.html', "Start with one group of related programs and decide after you've seen it work.</p>",
    """Start with one group of related programs and decide after you've seen it work.</p>
          <p style="margin: 0; max-width: 62ch; font-size: 18px; color: #B7BDC9">I built a small demo you can play with. It's a made-up bank with old COBOL and new Java running side by side. You break the new one, and I try to catch it: <a href="move-the-bank.html" style="color: #F07A4E; white-space: nowrap">Move the Bank</a>.</p>""", ref='T97-W1')

# ---------------- T-99 (COLD-FIX-1, Dec 25, 2026): lines a cold read of the whole site (R-04) showed were wrong or half said ----------------
t48('index.html', 'you watch it work before you decide to go ahead.', 'you watch it work before you pay the rest.', ref='T99-W1')
t48('local.html', 'You see real work before you decide anything.', 'You see real work before you pay the rest.', ref='T99-W2')
t48('local.html', 'then On call $50/month or AI Consultant $750/month</p>', 'then On call $50/month, AI Consultant $750/month or no plan</p>', ref='T99-W3')   # final.py reads the offer's description from this line
t48('index.html', 'First me, then you.', "And nothing reaches your customers without your yes.", ref='T99-W4')
t48('local.html', 'It catches mistakes, including mine, before you ever see them.', 'It catches mistakes, including mine, and any that get past it become a new rule.', ref='T99-W5')
t48('local.html', 'Everything I finish goes on a public', 'What I build goes on a public', ref='T99-W6')
t48('mainframe.html', 'Everything is public, code and prompts included, so anyone can rerun it.', 'The code and the prompts are public, so anyone can rerun it.', ref='T99-W7')
t48('mainframe.html', 'the best score any AI got on the same COBOL test', 'the best score any AI got on the COBOL tasks', ref='T99-W8')
t48('comp3.html', 'so that is where every Survey starts.', 'so the Survey reads a sample of your real records.', ref='T99-W9')

# ---------------- T-101 (COLD-FIX-2, Dec 25, 2026): the rest of the cold read (R-04) that needed no ruling; finding numbers in the refs ----------------
t48('mainframe.html', '>The code was translated correctly. <', '>Every test passed. <', ref='T101-6a')   # the accepted headline swap: a tool that compares old with new passes the old headline's mistake
t48('mainframe.html', '>The interest came out 100 times too high.</span>', '>The interest was still wrong.</span>', ref='T101-6b')
t48('mainframe.html', "AI can translate COBOL in an afternoon now. What it can't do is tell you what a number means when nobody ever wrote it down. I build a tool that runs your old system and your new one on the same real data and flags every difference.",
    'AI can translate a COBOL program in an afternoon now. One translation got all 10,000 of my test accounts right. Then I gave it the same accounts the way a mainframe stores them, and it paid no interest to anyone and showed no error. So I read a sample of your real records first. Then I build a tool that runs your old system and your new one on the same data and flags every difference.', ref='T101-6c')   # Exhibit C
t48('mainframe.html', '>The code and every miss, public since Aug 2026.<', '>The code and the findings, public since Aug 2026.<', ref='T101-7')
t48('mainframe.html', '>PLATFORMS<', '>TESTED ON<', ref='T101-8a')
t48('mainframe.html', '>z/OS and distributed COBOL<', '>A free COBOL compiler, not a mainframe<', ref='T101-8b')
t48('mainframe.html', "When people translated by hand, mistakes usually showed up right away because the code wouldn't run.", "Code that won't run gets caught right away.", ref='T101-19')
t48('mainframe.html', 'and compares every bit of the output.', 'and compares every record and every field of the output. Anything it leaves out needs a written reason, and the report prints it.', ref='T101-26')   # what the built Checker does
t48('mainframe.html', "in regulator fines for one bank's 2018 migration, before £330M in other costs", "in regulator fines after one bank's 2018 move. The data moved fine, but the new system failed. Other costs came to £330M.", ref='T101-30')   # fca.org.uk, note 3
t48('mainframe.html', 'The code, the layouts, the job setup and the data each tell a different story.', "The code, the layouts, the job setup and the data don't always agree.", ref='T101-38a')
t48('local.html', '>Three ready to go<', '>Three things I can build for you<', ref='T101-22')
t48('local.html', 'plus the money brought in, reach $750 a month.</p>', 'plus the money brought in, reach $750 a month. The hours are on your report, so you can check them. The free month is a credit, so you get it by staying for month four.</p>', ref='T101-18')   # Terms: "is a credit"
WHO_OWNS = ('Your content, your accounts and your data stay in your name, in writing. So do the playbooks and the memory file the tool works from: plain files in your account that any builder can pick up. '
            'The tool itself is mine, and you can keep using it for as long as you like, with or without a plan. If something it depends on changes and it stops working, a plan or a Fix call covers the repair.')
t48('local.html', 'Your content, your accounts and your data stay in your name, in writing. The tool underneath is mine, and you can keep using it for good, with or without a plan. The playbooks and the memory file it works from are yours too: plain files in your account that any builder can pick up. A plan pays for fixes, and for me to watch it when something it depends on changes.', WHO_OWNS, ref='T101-36')
t48('local.html', 'and I take on only a few projects at a time, so each one gets my full attention.', 'and I take on only a few projects at a time.', ref='T101-38b')
t48('start.html', 'then send you a one-page agreement and a date for my first visit.', 'then send you an agreement and an order form to sign, and a date for my first visit.', ref='T101-23a')   # Terms: "a written agreement and an order form we both sign"
t48('start.html', 'You get a one-page agreement and an invoice for the first half, $750.', 'You get an agreement and an order form to sign, and an invoice for the first half, $750.', ref='T101-23b')

# T-101, Josef, Dec 26, 2026: "all recomendations accepted", on R-04's questions
t48('local.html', '<strong>From $800/month</strong>', '<strong>From $800/month</strong> for 8 reels', ref='T101-17')
t48('local.html', 'A fixed price, agreed before any work starts. You get', 'A fixed price, agreed before any work starts: half to start and half when you sign off. You get', ref='T101-4a')
t48('local.html', 'on one page, before you pay for the build.', 'on one page, before you make the last payment.', ref='T101-4b')
t48('local.html', 'at a steep discount. I like building', 'at a steep discount, the Blueprint included. I like building', ref='T101-5a')   # no number on the site: his Nov 24 ruling
t48('local.html', 'Most of these jobs come by word of mouth, so if someone sent you, tell me on the call.', 'If someone sent you, tell me on the call.', ref='T101-10')
t48('start.html', "and the plan is yours to keep if you don't.", "and the plan is yours to keep if you don't. Nonprofits pay less, and you'll see your price before you sign anything.", ref='T101-5b')
t48('mainframe.html', "I'm not a thirty-year mainframe veteran. I check", "I'm not a thirty-year mainframe veteran, and nothing here has run on a real mainframe yet. I made up every program and file on this page. I check", ref='T101-9')
t48('mainframe.html', '>Ongoing checks from $5,000/month<', '>Translation by quote, if I do it · ongoing checks from $5,000/month<', ref='T101-20')
t48('mainframe.html', "I'll reply myself with what I'd look at first.", "It's free, and I'll reply myself by the next weekday afternoon with what I'd look at first.", ref='T101-13a')
t48('briefing.html', "I'll reply personally with what I'd look at first, and if", "It's free, and I'll reply myself by the next weekday afternoon with what I'd look at first. If", ref='T101-13b')
t48('briefing.html', "I'll read this myself and reply with what I'd look at first in your system.", "I'll read this myself and reply by the next weekday afternoon with what I'd look at first in your system.", ref='T101-13c')

# ---------------- write ----------------
if problems:
    print('VOICE: %d edit(s) missed, nothing written:' % len(problems))
    for p in problems:
        print('  ' + p)
    sys.exit(1)
for name, s in pages.items():
    (OUT / name).write_text(s, encoding='utf-8')
print('voice2: applied to %d pages' % len(pages))
