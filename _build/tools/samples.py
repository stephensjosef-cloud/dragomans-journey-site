#!/usr/bin/env python3
"""The sample page (T-47, PROOF-1, Nov 24, 2026; one page since T-57, Dec 1, 2026).

    cd _build/tools && python3 samples.py ..

Writes _build/sample-blueprint*.html (six pages since T-79) with the shared header and footer from chrome.py.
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

T-79 (SAMPLES-1, Dec 15, 2026): six samples, one per target business (bakery, plumbing, insurance agency,
bookkeeping and tax, winery, vacation rentals), each built on that business's best idea from Josef's MOAT-1
research, in his approved words. The bakery keeps the address; the other five are sample-blueprint-<type>.html.
Each page has the same picker under the lede ("Pick a business like yours"), plain links between the six and
one to start.html. The rows of "What it did" and "The price" keep the number on the label's line at every width.

T-82 (SAMPLES-2, Dec 18, 2026): each page has "What else goes on the list" (more()) between the Day 14 plan and the report, five more problems in Josef's approved words; the bakery's title and h1 name it.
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
.rows li{display:grid;grid-template-columns:minmax(0,1fr) fit-content(68%);align-items:baseline;column-gap:16px;padding:10px 0;border-top:1px solid #CFC6B2}
.rows li:last-child{border-bottom:1px solid #CFC6B2}
.rows b{font-family:'JetBrains Mono',monospace;font-weight:700;text-align:right}
.pick h2{font-family:'JetBrains Mono',monospace;font-size:13px;font-weight:400;letter-spacing:.08em;text-transform:none;line-height:1.4;color:#A93F17;margin:0 0 10px}
.pick ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.pick a{display:inline-flex;align-items:center;min-height:48px;min-width:48px;padding:8px 16px;border:1.5px solid #B9B09C;border-radius:2px;background:#FBF8F1;color:#16201C;font-size:16px;font-weight:600;line-height:1.25;text-decoration:none}
.pick a:hover{border-color:#16201C;color:#A93F17}
.pick a[aria-current="page"]{background:#16201C;border-color:#16201C;color:#F2EDE1;box-shadow:inset 0 -4px 0 #E8592B}
.next{font-weight:700}
.more{list-style:none;margin:6px 0 0;padding:0;max-width:64ch}
.more li{padding:10px 0;border-top:1px solid #CFC6B2}
.more li:last-child{border-bottom:1px solid #CFC6B2}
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
           cta_p="Two weeks, $1,500. Half up front, half after the Day 7 sample, and all of it comes off the price if you go ahead.",
           cta_href="start.html", cta_btn="Start a Blueprint →")

PRICE = [("The Build, fixed", "$5,000"), ("Less the Blueprint", "−$1,500"),
         ("Left to pay for the build, half to start and half when you sign off", "$3,500"), ("Optional: On call, I fix it when it breaks", "$50 a month"), ("Or AI Consultant, with the monthly report", "$750 a month")]   # T-70 W5 (PLANS-1, Dec 11, 2026)

# T-79 (SAMPLES-1, Dec 15, 2026): the picker, the same on all six pages, under the lede and above the first card.
# Plain links between the pages, the current one marked aria-current="page"; the last asks for theirs.
PICK = (("sample-blueprint.html", "Bakery"), ("sample-blueprint-plumbing.html", "Plumbing"),
        ("sample-blueprint-insurance.html", "Insurance agency"), ("sample-blueprint-bookkeeping.html", "Bookkeeping and tax"),
        ("sample-blueprint-winery.html", "Winery"), ("sample-blueprint-rentals.html", "Vacation rentals"),
        ("start.html", "Something else? Tell me yours →"))

def picker(slug):
    lis = "".join(f'<li><a href="{h}"{" aria-current=" + chr(34) + "page" + chr(34) if h == slug else ""}>{esc(w)}</a></li>'
                  for h, w in PICK)
    return ('<nav class="pick" aria-labelledby="pick-h"><h2 id="pick-h">Pick a business like yours</h2>'
            f'<ul>{lis}</ul></nav>')

def blueprint(day1, day7, build, same, price, launch, save, no):
    return "".join([
        panel("SAMPLE · DAY 1", "What I'd see", p(*day1)),
        panel("SAMPLE · DAY 7", "The sample", p(*day7)),
        panel("SAMPLE · DAY 14", "The plan",
            "<h3>What I'll build</h3>" + p(*build)
            + "<h3>What stays the same</h3>" + p(same)
            + "<h3>The price</h3>" + rows(price)
            + "<h3>Launch date</h3>" + p(launch)
            + "<h3>What it should save</h3>" + p(save)
            + "<h3>If the answer is no</h3>" + p(no)),
    ])

# T-57 P3: the report is the page's last section, one panel under its own h2, its five parts as h3s.
def report(did, held, saved, broke, nxt):
    return '<section class="panel" id="report"><p class="day">SAMPLE · EXAMPLE NUMBERS</p><h2>What your first monthly report would look like</h2>' + "".join([
        p("One page on the 1st of every month. Here's how the first one could read."),
        "<h3>What it did</h3>", rows(did),
        "<h3>Held for you</h3>", p(*held),
        "<h3>What it saved</h3>", p(saved),
        "<h3>What broke, and how I fixed it</h3>", p(broke),
        "<h3>Next month</h3>", p(nxt),
    ]) + "</section>"

# T-82 (SAMPLES-2, Dec 18, 2026): five more problems per sample, in Josef's words (vault:
# samples-more-words-v2-2026-12-18.md, approved Dec 17, 10:31 PM). One panel with no day label, between the plan and the report.
LEAD = "Here's what else I'd write down on Day 1 for a business like this one. Each gets its own price before any work starts, and you pick the order."

def more(*lines):
    assert len(lines) == 5, "five lines per sample"
    return panel("", "What else goes on the list",
                 p(LEAD) + '<ul class="more">' + "".join(f"<li>{esc(x)}</li>" for x in lines) + "</ul>")

LAUNCH = "The second Monday after you say go."
BROKE = "If something breaks, it's written here with what I did about it. "

# The words are Josef's, approved Dec 15, 2026, 3:56 PM (vault: samples-words-v2-2026-12-15.md), each sample
# built on its business's best idea from his MOAT-1 research. The businesses and their numbers are made up.
SAMPLES = {
    # 1. Bakery: wholesale delivery, credit and payment check (the live address, rewritten)
    "sample-blueprint.html": (
        dict(title="Sample Blueprint: bakery",   # T-82: names the bakery
             description="A sample of the plan you get on Day 14 of a Blueprint, for a made-up bakery.",
             kicker="Sample · a made-up bakery",
             h1="A sample Blueprint for a bakery",   # T-82
             lede="Say you run a bakery. Here's the Blueprint you'd hold on Day 14. The bakery and its numbers are made up. The days and the steps are the real ones."),
        blueprint(
            ("You deliver to 11 cafes six days a week, and you bill them every week.",
             "Prices went up in the fall, credits for unsold bread get agreed by text, and some cafes pay short. Nobody matches it all.",
             "Last month two cafes were still billed at the old price, and one credit was given twice."),
            ("I match four weeks of your real deliveries, invoices, credits and payments, and start a replay of your last six months.",
             "You see every mismatch beside the record that shows it, and you decide which ones are real."),
            ("Every week, each delivery is matched to its invoice, the agreed price, any credit and the payment. You get a short list of what doesn't match.",
             "It never changes an invoice or a price, and nothing goes to a cafe until you say yes."),
            "The cafes order and pay the way they always have.",
            PRICE, LAUNCH,
            "The deliveries that went unbilled, the old prices and the short payments. The six-month replay will show the real number.",
            "With five cafes or fewer, I'd tell you checking each invoice by hand would do the job."),
        report(
            [("Deliveries matched", "264"), ("Billed at an old price", "7"), ("Credits with no return on record", "3"),
             ("Short payments you followed up", "4"), ("Brought in: deliveries you billed after the fact, with the cafes' OK", "11, about $680")],
            ("6 deliveries. Three had no signed ticket, two were credits agreed by phone, and one cafe changed its standing order.",
             "Most took you a minute or two."),
            "Checking invoices went from about four hours a month to about 30 minutes.",
            BROKE + "Say a cafe starts ordering from a new email address: I add the address the same day.",
            "Your new prices start on the 1st. I've added them to the check for every cafe."),
        more(
            "A supplier swaps a brand. The new item's ingredients and allergens are flagged against every recipe and label that uses it, for you to check.",
            "Catering bills you send checked against the signed order: hours, rentals and the final guest count.",
            "What each recipe costs today, from your latest invoices, so you know which prices need to move.",
            "Wholesale order changes buried in email, pulled into one list for the day's bake.",
            "What gets thrown out by item and day, beside what sold, so each day's bake sheet fits.")),
    # 2. Plumbing: permit and rebate closeout check
    "sample-blueprint-plumbing.html": (
        dict(title="Sample Blueprint: plumbing company",
             description="A sample of the plan you get on Day 14 of a Blueprint, for a made-up plumbing company.",
             kicker="Sample · a made-up plumbing company",
             h1="A sample Blueprint for a plumbing company",
             lede="Say you run a plumbing company. Here's the Blueprint you'd hold on Day 14. The company and its numbers are made up. The days and the steps are the real ones."),
        blueprint(
            ("You and three techs run about 30 jobs a week across the county, and each town runs its own permits.",
             "Permits and rebate paperwork live in a spreadsheet that gets updated when there's time.",
             "Last year a permit expired before its final inspection and had to be pulled again, and two heat pump rebates missed their deadline."),
            ("I run the check on your last 12 months of jobs first. Every job that needed a permit is matched to its permit, and every heat pump job to its rebate.",
             "You check each flag against what really happened, so we know how often it's right before you trust it."),
            ("On the 1st of every month, one page lists the jobs where money is slipping: permits never pulled, permits open with no final, rebate deadlines coming up, and rebates filed but not paid.",
             "Nothing is filed or sent for you. Every permit, rebate packet and customer message waits for your yes."),
            "Your techs use the same field app, and the office pulls permits the way it does now.",
            PRICE, LAUNCH,
            "The rebates and re-pulled permits that slip through, and the hours spent chasing them. The first run on your last 12 months will show the real number.",
            "If you rarely install heat pumps and your permits always close, I'd tell you a shared calendar of permit dates would do the job."),
        report(
            [("Jobs checked", "128"), ("Permits open with no final", "6"), ("Rebate deadlines in the next 30 days", "4"),
             ("Rebates filed, not paid after 60 days", "2"), ("Brought in: rebates you filed before their deadline", "3, about $4,500")],
            ("11 jobs. Seven needed a call to the customer for a final inspection, three were in a town it couldn't look up, and one was a job it couldn't tell needed a permit.",
             "Most took you a few minutes."),
            "Chasing paperwork went from about four hours a month to about 30 minutes with one page.",
            BROKE + "Say a rebate program changes its rules: I update the check the week it changes.",
            "Two permits reach their deadline. They're at the top of the list."),
        more(
            "Paychecks that don't match the time punches. Before each payroll, hours in your field app are checked against payroll, daily overtime included, and any that differ come to you.",
            "Warranty parts you paid for and never got credited, listed with each maker's claim deadline.",
            "Parts used on a job that never made it onto the invoice, found from your supply house bills.",
            "Callbacks, each with its job, tech and part, so the pattern behind them shows.",
            "Supply house bills checked against your agreed prices, with each overcharge listed for a credit request.")),
    # 3. Insurance agency: commission statement check
    "sample-blueprint-insurance.html": (
        dict(title="Sample Blueprint: insurance agency",
             description="A sample of the plan you get on Day 14 of a Blueprint, for a made-up independent insurance agency.",
             kicker="Sample · a made-up insurance agency",
             h1="A sample Blueprint for an insurance agency",
             lede="Say you run an independent insurance agency. Here's the Blueprint you'd hold on Day 14. The agency and its numbers are made up. The days and the steps are the real ones."),
        blueprint(
            ("Your agency works with 14 carriers, and each one sends its commission statement in its own layout.",
             "Your bookkeeper ties them to your agency system by hand each month. That's about two days, and the small misses don't get chased.",
             "Last year a renewal paid at the old rate for eight months, and a cancelled policy was charged back twice."),
            ("I run the check on six months your bookkeeper already reconciled. Every statement line is matched to your policies and your contract rates.",
             "We compare its list with what your bookkeeper found, so you see how often it agrees before you trust it."),
            ("Each month, every statement is read and matched, and one page lists underpaid rates, renewals that never paid and double chargebacks, each with its dollar amount.",
             "Your bookkeeper decides each item. Requests to a carrier are drafted for your yes, and it never changes producer pay or your books."),
            "Carriers send statements the way they do now, and your agency system stays the record.",
            PRICE, LAUNCH,
            "Most of those two days, and the commission you were owed and never saw. The first run on six past months will show the real number.",
            "With fewer than five carriers, I'd tell you a careful spreadsheet each month would do the job."),
        report(
            [("Statement lines matched", "2,140"), ("Underpaid rates found", "9"), ("Renewals with no commission after the usual wait", "4"),
             ("Double chargebacks", "1"), ("Brought in: commission your bookkeeper recovered from carriers", "6, about $2,300")],
            ("12 lines. Eight were timing a carrier usually catches up on, three named a policy it couldn't find, and one carrier changed its layout.",
             "Most took you a few minutes."),
            "Statement work went from about two days a month to about three hours of checking.",
            BROKE + "Say a carrier changes its statement layout: I update the reader the same day.",
            "Two carriers change their rates on the 1st. I've added the new rates to the check."),
        more(
            "Umbrella clients whose policies underneath no longer meet what the umbrella needs. A monthly list.",
            "Renewals with a big price jump, listed as soon as the new price comes in, so you call before the client shops.",
            "Open claims with no update in 30 days, listed so you can check in before the client calls.",
            "Clients with one policy here and signs of more elsewhere, like a home with no car on file, ranked for a call.",
            "Premiums you bill matched to client payments and the trust account, with anything that doesn't tie listed.")),
    # 4. Bookkeeping and tax: close check against each client's own books
    "sample-blueprint-bookkeeping.html": (
        dict(title="Sample Blueprint: bookkeeping and tax office",
             description="A sample of the plan you get on Day 14 of a Blueprint, for a made-up bookkeeping and tax office.",
             kicker="Sample · a made-up bookkeeping and tax office",
             h1="A sample Blueprint for a bookkeeping and tax office",
             lede="Say you run a bookkeeping and tax office. Here's the Blueprint you'd hold on Day 14. The office and its numbers are made up. The days and the steps are the real ones."),
        blueprint(
            ("You and two staff close the books for 30 small businesses every month.",
             "Review means scrolling each client's month looking for what's off. Bank rules get most of it right, and the misses are hard to spot.",
             "Last year a client's rent landed in the wrong account for five months before anyone noticed."),
            ("I run the check on your last three closed months for two clients, using only what was in their books at the time, and compare its flags with the corrections you actually made.",
             "You see how many of your real fixes it would have caught, and how many false alarms it raised."),
            ("Before each close, every client gets a short list of postings that break that client's own last two years, ranked by dollars.",
             "Your staff mark each one real or fine. It never posts to a client's books without your yes, and it never answers a tax question."),
            "Your clients' books stay where they are, and your team closes the month the way it does now.",
            PRICE, LAUNCH,
            "Part of every review, and the errors that sit for months. The first run on three closed months will show the real number.",
            "With fewer than ten monthly clients, I'd tell you a short close checklist would do the job."),
        report(
            [("Clients checked", "30 of 30"), ("Postings flagged", "74"), ("Flags that were real", "51"),
             ("False alarms", "23"), ("Caught: errors your team fixed before close", "51, about $18,400")],
            ("9 clients. Five had a new vendor it hadn't seen, three had a month unlike any before, and one changed banks.",
             "Most took you a few minutes."),
            "Monthly review went from about 45 minutes a client to about 20.",
            BROKE + "Say a client changes banks: I add the new account the same day.",
            "Year-end close. Each client's list is ready the day their December statements land."),
        more(
            "Clients who have outgrown their fee: the hours your time tracker shows for each against what they pay.",
            "Work delivered and never billed. Every return, extension and 1099 tied to an invoice line and a payment.",
            "Changes a client made to a month you already closed, listed before anything is filed from it.",
            "Tax notices, each logged with its client and its reply deadline the day you get a copy.",
            "Bank feeds that stopped, across every client, caught before half a month goes missing.")),
    # 5. Winery: club run proof
    "sample-blueprint-winery.html": (
        dict(title="Sample Blueprint: winery",
             description="A sample of the plan you get on Day 14 of a Blueprint, for a made-up winery and its wine club.",
             kicker="Sample · a made-up winery",
             h1="A sample Blueprint for a winery",
             lede="Say you run a winery. Here's the Blueprint you'd hold on Day 14. The winery and its numbers are made up. The days and the steps are the real ones."),
        blueprint(
            ("Your wine club has 800 members and ships four times a year, through your club system and a fulfillment house.",
             "After each run, your team spot-checks a few orders and fixes what members call about. Nobody checks every member, and this year you're moving to a new club system.",
             "Last run, 40 members got the wrong wines, and you heard it from them first."),
            ("I replay your last four club runs from your own exports and check every member: charged right, shipped right, and every declined card, returned box and old pickup followed up.",
             "Your team marks which flags were real, so you see what it would have caught before you trust it."),
            ("After every run, one list of loose ends in plain words, each with its dollar value. When you move systems, it checks every member's record against the old one.",
             "It changes nothing in your club system. Your team decides every refund, reship and call, and it never touches a card number."),
            "Your club system and fulfillment house work the way they do now.",
            [("The Build, fixed", "$4,500"), ("Less the Blueprint", "−$1,500"),
             ("Left to pay for the build, half to start and half when you sign off", "$3,000"), ("Optional: On call, I fix it when it breaks", "$50 a month"), ("Or AI Consultant, with the monthly report", "$750 a month")],
            LAUNCH,
            "The refunds, reships and lost members from runs that went wrong quietly. The replay of your last four runs will show the real number.",
            "With fewer than 200 members, I'd tell you a checklist after each run would do the job."),
        report(
            [("Members checked", "800 of 800"), ("Charged but not shipped", "3"), ("Wrong wines sent", "5"),
             ("Declined cards with no follow-up (22 the run before)", "2"), ("Brought in: declined cards your team reran, now paid", "31, about $5,600")],
            ("14 members. Eight changed their address after the run started, four had a pickup past your hold limit, and two were waiting on a shipping-rule check.",
             "Most took you a minute or two."),
            "Checking a run went from about two days of spot checks to about three hours with one list.",
            BROKE + "Say your fulfillment house changes its report: I update the reader the same day.",
            "The spring run starts on the 15th. Members who changed their address are listed already."),
        more(
            "Which tastings, days and staff bring members who stay a year, so you see where your best members come from.",
            "Shipping bills checked line by line against each order and your rate card.",
            "What each event really earned, from tickets and the wine bought that day.",
            "Members about to leave: the ones who skipped a shipment or asked to pause, so someone calls first.",
            "Restaurants and shops you sell to directly, flagged when one is past its usual reorder.")),
    # 6. Vacation rentals: owner statement checker
    "sample-blueprint-rentals.html": (
        dict(title="Sample Blueprint: vacation rental company",
             description="A sample of the plan you get on Day 14 of a Blueprint, for a made-up vacation rental company.",
             kicker="Sample · a made-up vacation rental company",
             h1="A sample Blueprint for a vacation rental company",
             lede="Say you run a vacation rental company. Here's the Blueprint you'd hold on Day 14. The company and its numbers are made up. The days and the steps are the real ones."),
        blueprint(
            ("You manage 40 homes for their owners, and each owner gets a statement on the 5th of the month.",
             "Your bookkeeper checks them by hand, about ten minutes an owner, against bookings, payouts and receipts.",
             "Last spring an owner found a cleaning charged twice before you did, and moved their home to another company."),
            ("I rebuild four weeks of your real statements from the raw records (bookings, payouts, the bank, receipts and each owner's contract), then compare every line with what your system printed.",
             "You see every mismatch with its record beside it, like \"40 owners, 1,180 lines, 9 flagged.\""),
            ("Before statements go out, every line is checked, and your bookkeeper gets a short list of lines that don't add up.",
             "Nothing goes to an owner until your bookkeeper clears every flag."),
            "Your booking system still prints the statements, and owners get them on the same day.",
            PRICE, LAUNCH,
            "Most of the hours spent checking, and the owners who leave over a statement they don't trust. The replay of four weeks will show the real number.",
            "With ten homes or fewer, I'd tell you checking by hand is still the right call."),
        report(
            [("Owners checked", "40 of 40"), ("Lines checked", "1,180"), ("Lines flagged", "9"),
             ("Statements your bookkeeper fixed before release", "6"), ("Brought in: charges your bookkeeper moved to the right owner", "4, about $620")],
            ("9 lines. Four were receipts that hadn't come in yet, three were repairs over an owner's limit with no approval on file, and two were refunds in the wrong month.",
             "Most took you a few minutes."),
            "Statement checks went from about seven hours a month to about two.",
            BROKE + "Say a booking site changes its payout report: I update the reader the same day.",
            "Three new homes join on the 1st. Their owners' contract terms are in already."),
        more(
            "Occupancy tax traced from each booking to each home's quarterly return, with what the platforms already paid, before you file.",
            "Guest reviews that mention something broken or missing, turned into a fix list for each home.",
            "Guest damage you can still claim, listed with its deadline, the photos and the receipt.",
            "Cleaning and laundry bills checked against the turnovers that really happened.",
            "Owner questions answered from the bookings and statements, drafted for your yes.")),
}

# T-82 (SAMPLES-2, Dec 18, 2026): the new section sits between the plan and the report.
PAGES = {slug: dict(head, body=picker(slug) + bp + mo + rep) for slug, (head, bp, rep, mo) in SAMPLES.items()}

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
