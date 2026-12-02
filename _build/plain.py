#!/usr/bin/env python3
"""Plain-language pass, Oct 26 2026.

Josef: "it still reads unnecessary flowery AI language, and also a little
hard to understand cause it is using jargon. What I want is to be the AI
guide who makes it FEEL EASY for them."

Runs last, on the built output:  python3 plain.py out
Every edit must hit at least once. Each one is applied as written and in its
JSON-escaped form, so the interactive states baked into the pages change too.
"""
import json
import sys
from pathlib import Path

# T-42: tools/board.py imports this file for apply(); the run over out/ happens only as a script.
OUT = Path(sys.argv[1]) if __name__ == '__main__' else None

EDITS = [
    # ---------------- front door (index.html) ----------------
    ('>Choose your route<', '>Where are you coming from?<'),
    ('Two routes, <em style="color: #A93F17">one guide</em></h1>', 'AI, made <span class="pen" style="white-space: nowrap">easy.</span></h1>'),   # T-34: no italic, the pen underline
    ("A kids' cooking class and a bank's core systems need the same thing from AI: a guide who knows the ground and won't let anything reach your customers until a person has checked the proof. Pick your route. I'll take it from here.",
     "I'm Josef. I build AI tools that take real work off your plate, and I explain every one of them in plain English. Pick the one that sounds like you, and I'll take it from here."),
    ('STREET LEVEL · SONOMA COUNTY', 'SMALL BUSINESSES · SONOMA COUNTY'),
    ('CORE SYSTEMS · BANKS, INSURERS, AGENCIES', 'COBOL · BANKS, INSURERS, AGENCIES'),
    ("For small businesses and nonprofits in Sonoma County. Bring the phone videos, the binder of lessons or the chore that eats your Tuesdays. I'll turn it into reels, apps and workflows that run, with the logs to prove it.",
     "For small businesses and nonprofits in Sonoma County. Hand me the videos you never get to, the lessons in a binder or the chore that eats your week. I'll turn it into something that runs on its own, and show you that it works."),
    # T-55 (Nov 30, 2026): the Local card's "Begins with" line is off the canvas, so its edit is gone.
    ('Proof the new system', 'Proof your new system'),
    ('behaves like the old one.', 'does what the old one did.'),
    ("For banks, insurers and agencies moving COBOL with AI. A harness that runs the old and new systems over your own files and compares what they write, plus a dossier your auditors can rerun before anything touches production.",
     "For banks, insurers and agencies moving off COBOL with AI. I build a tool that runs your old system and your new one on the same real data and flags every difference, plus a report your auditors can check for themselves, all before anything goes live."),
    # T-55: the Mainframe card's "Begins with" line is off the canvas too.
    ('Same guide,', 'Side by'),
    ('>different terrain<', '>side<'),
    ('>THE PIECE<', '>&nbsp;<'),
    ('An equivalence harness, then the migration', 'A tool that checks old against new, then the move'),
    ('Receipts from real runs', 'Numbers from real work'),
    ('Exhibits, down to the bytes', 'Real examples, down to the data'),
    ('>The gate<', '>Who signs off<'),
    ('A named person signs before production', 'A named person signs before it goes live'),
    ('A one-page Proof Page', 'A one-page report'),
    ('The Equivalence Dossier, updated', 'The audit report, kept up to date'),
    ('The rules I travel by', 'How I work, on either side'),
    ('A person stands at every gate.', 'A person checks everything first.'),
    ("Nothing reaches a customer or a production system on a machine's say-so.",
     'Nothing reaches your customers or your live systems until a real person has looked at it.'),
    ('The proof reruns without me.', 'You can check my work without me.'),
    ("The tests and the harness stay with you, so you can check my work when I'm not in the room.",
     'The tests stay with you, so you can rerun them any time you like.'),
    ('The first step is small, fixed and fully credited.', 'The first step is small and the price is fixed.'),
    ('For centuries, travelers crossing unfamiliar country hired a dragoman, an interpreter and guide who knew the language and the safe roads. AI is unfamiliar country for most businesses. My job is getting you across with your meaning intact.',
     "A dragoman was the guide and interpreter travelers hired in places where they didn't speak the language. For most businesses, AI is that place right now. I speak it, so you don't have to."),

    # ---------------- Local page (local.html) ----------------
    ('>Receipts<', '>Results<'),
    ('>How it goes<', '>How it works<'),
    ('AI productions for small businesses and nonprofits', 'AI help for small businesses and nonprofits'),
    ('>and proves it every month<', '>and keeps working<'),
    ("I'm Josef, and this is the part where you hand it over. The phone videos nobody has time to edit, the lessons living in a binder: I'll take it from here. You get reels, apps and workflows that run without babysitting, each with a way to check it, and nothing reaches your customers until a person has signed off.",
     # T-33 R3 (Nov 20, 2026), Josef's words:
     "I'm Josef. Hand me the work you never get to. If someone on your team does it by hand every week, I can usually build an AI tool that does it instead, and I'll walk you through it in plain English. Nothing reaches your customers until a person has checked it."),
    ('See the receipts first', 'See real results first'),
    ('Two weeks · fixed price · credited in full toward your build', 'Two weeks · fixed price · the $1,500 comes off your build'),
    ('>RUN RECEIPT<', '>REAL RESULTS<'),     # T-33 R4
    ('>REELS ENGINE<', '>BUILT WITH AI<'),   # T-33 R4
    ('One cooking-class shoot, one finished reel. A real run from August 2026.',
     'One cooking class, filmed on a phone, turned into a finished reel. August 2026.'),
    ('>Scan speed<', '>Sorts the footage at<'),
    ('29× realtime', '29× real time'),
    ('Reviewer notes turned into rules', 'Feedback notes it now checks for itself'),
    ('Machine time, start to finish', 'Computer time, start to finish'),
    ('>1080×1920<', '>Vertical, ready to post<'),
    ('>PERSON APPROVED<', '>APPROVED BY A PERSON<'),
    ('Month two is where most AI projects get lost', 'Most AI projects quietly break by month two'),
    ('The demo dazzles. A few weeks later it has quietly broken, or it sounds like nobody you know, and nobody can say what it does anymore. I plan for month two on day one: everything I build comes with a one-page check each month that you can read in a minute.',
     "It works great in the demo. A few weeks later it has stopped working, or it sounds like nobody you know, and nobody can say what it does anymore. I build for month two from the start. Every month you get a one-page report you can read in a minute."),
    ("Tap one and I'll show you the way in.", "Tap one and I'll show you where to start."),
    ("That's the Reels Engine: your footage in, a month of reels out.", "That's reels. Send me your clips and you get a month of finished reels back."),
    ("That's a Program App: your content, as an app you own.", "That's a custom app: your lessons or recipes, in an app with your name on it."),
    ("That's a Built-to-Prove Workflow: one task, rebuilt to run on its own.", "That's busywork, automated: one task, set up to run on its own."),
    ("Then we start with the Blueprint. Two weeks from now, you'll have a map.", "Then start with the Blueprint. In two weeks you'll know exactly what's worth building."),
    ('See Engine A', 'See reels'),
    ('See Engine B', 'See custom apps'),
    ('See Engine C', 'See automation'),
    ("Three taps and I'll write your first email", 'Three quick questions to get you started'),
    ('You can change anything before it sends.', 'You can change any answer on the next page.'),
    ('Three engines, already road-tested', 'Three ready to go'),   # T-33 R6
    ("Each one is built, tested and running on real work. You get finished pieces you can put in front of a customer, and you don't pay me to invent the machine first.",
     # T-33 R6
     "These three already run on real projects, so they're quick, and you don't pay me to start from scratch. If yours is something else, that starts with a Blueprint too."),
    ('>ENGINE A<', '>NO. 1<'),
    ('>ENGINE B<', '>NO. 2<'),
    ('>ENGINE C<', '>NO. 3<'),
    ('>The Reels Engine<', '>Your videos, finished every month<'),   # T-33 R7
    ('Your phone footage in. A month of finished reels out.', 'Send your clips. Get a month of finished, captioned reels back.'),
    ('>YOU HAND OVER<', '>YOU SEND<'),
    ('8 or 12 captioned vertical reels a month in your approved style, delivered as one batch by the 5th.',
     '8 or 12 captioned reels a month in the style you picked, all delivered by the 5th.'),
    ('>PROOF BUILT IN<', '>HOW YOU KNOW IT WORKS<'),
    ('A person checks every reel against a style sheet you signed, and nothing posts without your yes. The monthly page counts inquiries and bookings. Views are at the bottom.',
     'I check every reel against the style you approved, and nothing posts without your yes. Your monthly report counts the calls and bookings the reels bring in.'),
    ('>Program Apps<', '>Your know-how, in an app<'),   # T-33 R8
    ('Your curriculum or recipes, as an app your program owns instead of rents.', 'What you teach or sell, in an app with your name on it.'),   # T-33 R8
    ('An iPhone, iPad and Android app on a tested engine, published under your own store accounts.',
     'An app for iPhone, iPad and Android, published under your own name in the app stores.'),
    ('The database itself refuses bad entries, like a recipe with no photo. The current build runs 324 automated tests, and your staff use it before any family does.',
     'The app refuses broken entries, like a recipe with no photo. It runs hundreds of automatic checks every time it changes, and your staff try it before any family does.'),
    ('then a yearly license and care plan', 'then a yearly fee for updates and support'),
    ('>Built-to-Prove Workflows<', '>Busywork, automated<'),
    ('The routine, and an hour with whoever does it now.', 'An hour with whoever does the task now.'),
    ('That process running, with a person approving anything that touches a customer or a donor.',
     'That task running on its own, with a person approving anything that goes to a customer or donor.'),
    ('The logic is tested before launch. Each month you get one page showing what ran and anything the gate held back.',
     'I test it before it goes live. Each month you get one page showing what it did and anything it held for a person to check.'),
    ('care plan from $750/month', 'support from $750/month'),
    ("Don't take my word for it. Take the logs.", 'Real results, not promises'),
    ("Every number here comes from a run I can show you. If I can't show it, it isn't on this site. Pick a tab and tap a number to see where it came from.",
     "Every number here comes from real work I can show you. If I can't show it, it isn't here."),
    ('>Program apps<', '>Apps<'),
    ('>Proof method<', '>COBOL checking<'),
    ('RECEIPT · REELS ENGINE', 'RESULT · REELS'),
    ('RECEIPT · PROGRAM APPS', 'RESULT · APPS'),
    ('RECEIPT · PROOF METHOD', 'RESULT · COBOL CHECKING'),
    ('Defects the client reviewer caught in the first three rounds', 'Mistakes the client caught in the first three rounds'),
    ('Those three catches were ragged caption boxes, square corners and orphaned words. Each one is now a rule the machine checks on every reel, so nobody has to catch it twice.',
     'Those three were uneven caption boxes, square corners and single words stranded on their own line. The tool now checks for all three on every reel, so nobody has to catch them twice.'),
    ('A cooking-program app, in build', "A kids' cooking app, in progress"),
    ('Automated tests on the latest release', 'Automatic checks on the latest version'),
    ('Build gates passed', 'Release checks passed'),
    ('The database enforces those "never" rows itself. A careless edit at midnight gets refused instead of published.',
     'The app itself enforces those "never" rows. A rushed edit at midnight gets refused instead of published.'),
    ("One caption for each recipe step in the finished 1080×1920 reel.", "One caption for each recipe step in the finished reel."),
    ("Machine time from the run log, scan through render. The people reviewing it come on top of this.",
     "Computer time from the log, from the first scan to the finished file. Time people spend reviewing comes on top of this."),
    ("The client reviewer's three notes from the first rounds. Each one is now an automatic check in the caption code.",
     "The client's three notes from the first rounds. The tool now checks for each one automatically."),
    ("The app's test suite on the latest release, Oct 7, 2026.", "The app's automatic checks on the latest version, Oct 7, 2026."),
    ("The checks a release has to pass before it ships, all passing on that release.", "The checks a new version has to pass before it goes out. All of them passed."),
    ("Also a database rule. A step marked heat or knife won't save until it says what the grown-up does.",
     "Also built into the app. A step with heat or a knife won't save until it says what the grown-up does."),
    ("One codebase, laid out for all three screen sizes.", "One app, laid out for all three screen sizes."),
    ("Each translation checked against the original program in the findings file. A byte-level run over one shared input file hasn't been done yet.",
     "Each translation checked against the original in the findings file. Running all of them on the same data file and comparing the output hasn't been done yet."),
    # T-49 R2c (Nov 24, 2026): the Apps tab's footnote is gone from enhance.py, so its plain-language edit is too.
    ('The route, start to finish', 'How it works'),
    ('Three stops, agreed before we set out, so you always know where we are and what comes next.',
     "Three steps, with dates we agree on up front, so you always know what's next."),
    ("Fixed price. Credited in full toward the build if you go ahead, and yours to keep if you don't.",
     "Fixed price. If you go ahead with the build, the $1,500 comes off its price. If you don't, the plan is still yours."),
    ('I come to you and watch the real work happen, anywhere in Sonoma County.',
     'I come to you, anywhere in Sonoma County, and watch how the work gets done today.'),
    ("The build spec, a fixed price and a live date. Or a straight answer that you don't need me.",
     "A written plan, a fixed price and a launch date. Or a straight answer that you don't need me."),
    ('ON THE DATE IN THE SPEC', 'ON THE DATE IN THE PLAN'),
    ('A fixed fee, agreed before any work starts. It ships with its tests, the style sheet you signed and a hand-over page in plain English.',
     'A fixed price, agreed before any work starts. You get the finished tool, the style you approved and a one-page guide in plain English.'),
    ('>The Proof Page<', '>The monthly report<'),
    ('One page you can read in a minute and forward to your board: what ran, what it brought in, and anything that broke along with what I did about it.',
     'One page you can read in a minute and send to your board. It shows what the tool did, what it brought in, and anything that broke and how I fixed it.'),
    ('PROOF PAGE · [MONTH]', 'MONTHLY REPORT · [MONTH]'),
    ('Held back at the gate', 'Held for a person to check'),
    ('Broke · fixed · how', 'Problems found · fixed'),
    ('The other roads, and where they wash out', 'How this compares'),
    ('A person, every time, by rule', 'A person, every time'),
    ('A proof page on the 1st of every month', 'A one-page report on the 1st of every month'),
    ('>This route is for you if<', ">We're a good fit if<"),
    ('>Pick another guide if<', ">I'm not the right fit if<"),
    # T-33 R14 (Nov 20, 2026): from the comma on, Josef's new words.
    ('became my first client, and the tools I built for them are the engines on this page.',
     "became my first client. On my own time I've built a birding league, an indie game matchmaker and a detective game for birders."),
    ("All of it runs on a setup I built for myself: written rules the AI can't argue with, and tests that have to pass before anything ships. It's the least glamorous thing I've made, and it's why the reels come out right.",
     'Behind all of it is a simple system I built for myself: written rules the AI has to follow, and checks that have to pass before anything goes out. That system is why the work comes out right.'),
    ('Fair questions, straight answers', 'Questions people ask'),
    ("The care plan is set up to catch it before you do, and the next proof page says what broke and what I did about it. You shouldn't hear about it from a customer.",
     "Your support plan is set up so I catch problems before you do, and your next monthly report says what broke and how I fixed it. You shouldn't hear about it from a customer."),
    ('You approve a style sheet up front', 'You approve the style up front'),
    ('The engine underneath is mine and licensed to you for good, which is why a build costs less than starting from zero.',
     "The tool underneath is mine, and you can keep using it for as long as you like. That's why a build costs less than starting from scratch."),
    (" Forensic hours on a stranger's setup are a bad deal for both of us.", ''),
    ('The engines do the repetitive parts, which is how one person can deliver this without cutting corners. The tradeoff is capacity. I only run a few projects at once.',
     'My tools handle the repetitive parts, and I take on only a few projects at a time, so each one gets my full attention.'),
    ('The same rules, carried up to a', 'I also help'),
    ("bank's core systems", 'banks move off COBOL'),
    ("The rule that stops a kids' recipe from publishing until it names the grown-up's job also stops a migrated interest routine from shipping with an open question. For banks, insurers and agencies moving COBOL with AI, it takes the form of a harness that checks the new system against the old one.",
     'For banks, insurers and agencies moving old COBOL systems with AI, I build a tool that proves the new system does what the old one did. Same rule as here: a person checks before anything goes live.'),

    # ---------------- Mainframe page (mainframe.html) ----------------
    ('>§1 The risk<', '>The risk<'),
    ('>§2 Exhibits<', '>Exhibits<'),
    ('>§3 Engagement<', '>How it works<'),
    ('>§4 Dossier<', '>The report<'),
    ('>§5 Limits<', '>Limits<'),
    ('>§6 Practitioner<', '>About me<'),
    ('>§1<', '>01<'), ('>§2<', '>02<'), ('>§3<', '>03<'),
    ('>§4<', '>04<'),
    ('AI-assisted COBOL migration · with proof of behavioral equivalence', 'Moving off COBOL with AI · with proof nothing changed'),
    ('The translation was faithful. <span', 'The code was translated correctly. <span'),   # T-34: a span, not <em>
    ('>The interest was off by a factor of one hundred.</span>', '>The interest came out 100 times too high.</span>'),   # T-34: a span, not <em>
    ("AI can translate COBOL in an afternoon now. It still can't tell you what a field means when the meaning was never written down. I build the harness that runs the original and the migrated system over the same files and compares every byte they write. Your auditors get the evidence before anything touches production.",
     "AI can translate COBOL in an afternoon now. What it can't do is tell you what a number means when nobody ever wrote it down. I build a tool that runs your old system and your new one on the same real data and flags every difference. You and your auditors see the proof before anything goes live."),
    ('Begin with the Survey · fixed fee', 'Start with the Survey · fixed fee'),
    ('No divide by 100 anywhere. The picture clause accepts two readings. Choose one:',
     'The code never divides by 100. The field definition allows two readings. Pick one:'),
    ('Faithful to the code, line for line. Wrong by a factor of one hundred.', 'Correct to the code, line for line. 100 times too much interest.'),
    ('Both readings compile, and both pass a test written from the source.', 'Both readings run, and both pass a test written from the code.'),
    ('The bytes your business loads into that field are the only thing that settles it.',
     'Only the real data your business stores can tell you which one is right.'),
    ("Static analysis can't close that gap, and neither can a tool that checks its translation against the same ambiguous source it translated. The answer sits in production data and in the head of whoever loads that field. The job is finding that answer and proving the new system honors it.",
     "Reading the code more closely won't settle it, and neither will an AI checking its own work against the same unclear code. The answer lives in your real data and with whoever fills in that field. My job is to find it and prove the new system gets it right."),
    ('Decode your own bytes →', 'Check your own field →'),
    ('Translation is close to free in 2026, and a wrong migration costs what it always did',
     'Translating COBOL is nearly free now. Getting it wrong still costs what it always did.'),
    ("What changed is how migrations fail. A hand migration usually broke where everyone could see it, in code that wouldn't compile. An AI migration compiles, passes the tests the AI wrote for itself, and can still drop a rule the business depends on. It can also add one nobody asked for, which is harder to spot (Exhibit B).",
     "What changed is how it goes wrong. When people translated by hand, mistakes usually showed up right away because the code wouldn't run. AI-translated code runs fine and passes the tests the AI wrote for itself, and it can still drop a rule your business depends on. It can also add a rule nobody asked for, which is even harder to spot (Exhibit B)."),
    ('of failed COBOL attempts where the AI agent believed it had succeeded', 'of failed COBOL tasks where the AI thought it had succeeded'),
    ('the best score any agent posted on the same COBOL benchmark', 'the best score any AI got on the same COBOL test'),
    ('of 2026 mainframe exits forecast to miss their goals by overestimating gen AI',
     'of 2026 mainframe moves expected to miss their goals by counting on AI too much'),
    ('Every source has an opinion.', 'Every record tells a different story.'),
    ('The stored bytes settle it.', 'The real data settles it.'),
    ('In a real mainframe estate the sources disagree. The source says one thing, the copybook suggests another, the JCL a third, and the production files show something else again, and the engineer who knew why retired a decade ago. A tool that quietly picks one version to believe hides the problem, so every disagreement goes into the ledger as a finding.',
     'On a real mainframe, the records disagree. The code says one thing, the field layouts suggest another, the job setup a third, and the real data shows something else. The engineer who knew why retired years ago. A tool that quietly picks one version hides the problem, so I write down every disagreement as a finding.'),
    ('VOICE 1 · SOURCE', '1 · THE CODE'),
    ('VOICE 2 · COPYBOOK', '2 · THE FIELD LAYOUT (COPYBOOK)'),
    ('Wide enough for 0.03500 and for 3.50000. Silent on which.', "Fits 0.03500 and 3.50000 equally well. Doesn't say which."),
    ('VOICE 3 · DECLARATIONS AND JCL', '3 · THE FILE SETUP (JCL)'),
    ('One wrong line here sent two AIs to read packed bytes as text. See Exhibit D.', 'One wrong line here made two AIs read numbers as text. See Exhibit D.'),
    ('VOICE 4 · PRODUCTION BYTES', '4 · THE REAL DATA'),
    ("The only voice that can't be mistaken about what the business stored.", "The only one that can't be wrong about what your business actually stored."),
    ('>From the public record<', '>Public examples<'),
    ('What two AIs got wrong in a banking program, and why a reviewer would have signed it',
     'What two AIs got wrong in a banking program, and why it looked right'),
    ('Two different AIs translated the same banking program with a one-line prompt and no hints. Both handled packed decimal, half-up rounding and the copybook layout correctly on the first pass. What remained were the failures that read as correct. All of it is published, with the code and prompts, so anyone can rerun it.',
     'I asked two different AIs to translate the same banking program, with a one-line request and no hints. Both got the hard technical parts right on the first try. The mistakes left over were the kind that look correct. Everything is public, code and prompts included, so anyone can rerun it.'),
    ('Exhibit B · The added rule', 'Exhibit B · The extra rule'),
    ('Exhibit C · The quiet corruption', 'Exhibit C · The silent damage'),
    ('Exhibit D · The wrong declaration', 'Exhibit D · The wrong file setting'),
    ('Asked to translate a monthly interest program, one AI added an accumulation into a year-to-date field that the original program never reads and never writes.',
     'Asked to translate a monthly interest program, one AI started adding to a year-to-date total that the original program never touches.'),
    ('A dropped rule shows up when output goes missing. An added rule reads as correct, and is probably true somewhere else in the system, just not in this program.',
     'A missing rule gets noticed when output goes missing. An extra rule looks correct, and it is probably true somewhere else in the system, just not in this program.'),
    ('Output bytes, not code review', 'Comparing the output, not reading the code'),
    ('An error that never raises one.', 'Damage with no error message.'),
    ('One translation decoded text as US-ASCII. Any byte above 0x7F in names and account numbers became a replacement character, and nothing complained. The other translation named the encoding as an open decision instead of guessing.',
     'One translation read the text with the wrong character set. Special characters in names and account numbers turned into junk, and nothing complained. The other translation flagged the character set as a question instead of guessing.'),
    ('The packed and binary fields were untouched, so the damage landed in exactly the fields nobody checks with arithmetic.',
     'The number fields were fine, so the damage landed in exactly the fields nobody checks with math.'),
    # T-51 W1-1 (Nov 29, 2026, Josef's pick): the Exhibit D title, as its tab label says it.
    ('One line in the ENVIRONMENT DIVISION.', 'The wrong file setting.'),
    ('An early version of the fixture declared the input file LINE SEQUENTIAL. Both AIs honored the declaration, read packed bytes as text, and every field after the account type landed at the wrong offset. Correcting that one line moved both from unusable to substantially correct.',
     'An early version of my test program described the input file the wrong way. Both AIs believed it, read numbers as text, and every field after the account type landed in the wrong place. Fixing that one line took both from unusable to mostly correct.'),
    ('Both tools believed a declaration that was wrong. How accurate a migration comes out depends on the artifacts you hand the tool, which is why the Survey starts there.',
     'Both tools believed a line that was wrong. A translation is only as good as what you hand the tool, so the Survey starts there.'),
    ('Wrong offsets', 'Fields in the wrong place'),
    ('Substantially correct', 'Mostly correct'),
    ('Limits, stated plainly: a synthetic single-program fixture, no CICS, DB2 or call graph, one reviewer. The comparison so far is at the code level. A byte-level comparison of all three programs over one shared input file has not been run yet.',
     "Limits, plainly: this is one made-up test program, not a full bank system, and I'm the only reviewer. So far I've compared the code. Running all three versions on the same data file and comparing the output hasn't been done yet."),
    ('Four stages to the other side, each with a fixed scope and a fixed fee', 'Four steps, each with a fixed scope and a fixed price'),
    ("I don't review translations by the hour. I build the instrument that checks them, and you keep it. Start with one program family and decide after you've watched it work.",
     "I don't charge by the hour to review translations. I build the tool that checks them, and you keep it. Start with one group of related programs and decide after you've seen it work."),
    ('THREE WEEKS · ONE PROGRAM FAMILY', 'THREE WEEKS · ONE GROUP OF PROGRAMS'),
    ('I read the source, copybooks, JCL and a sample of real records. You get the source-of-truth ledger, an ambiguity register naming every field whose meaning isn\'t in the code, and a fixed quote for the harness.',
     "I read the code, the field layouts, the job setup and a sample of real records. You get a written record of where they agree and disagree, a list of every field whose meaning isn't clear from the code, and a fixed quote for the next step."),
    ('credited in full toward stage II', 'counts toward step II'),
    ('>The Harness<', '>The Checker<'),
    ('BUILT FOR YOUR ESTATE', 'BUILT FOR YOUR SYSTEMS'),
    ('An equivalence harness that runs the original and the migrated code over the same input files and compares every output byte. Each divergence comes back as a replayable case: the input, the two outputs and the cause.',
     'A tool that runs your old code and your new code on the same input files and compares every bit of the output. Each difference comes back as a case you can rerun, showing the input, both outputs and the cause.'),
    ('>The Crossing<', '>The Move<'),
    ('TRANSLATION WITH A GATE', 'TRANSLATION WITH A CHECKPOINT'),
    ('The migration itself, by your team, your integrator or me, with the tool your security office already approved. Nothing crosses to production until it clears the harness and a named person signs.',
     'The translation itself, done by your team, your vendor or me, with tools your security team already approved. Nothing goes live until it passes the checker and a named person signs off.'),
    ('Sprint gate from $5,000/month', 'Ongoing checks from $5,000/month'),
    ('>The Dossier<', '>The Audit Report<'),
    ('AT EVERY CROSSING', 'AT EVERY RELEASE'),
    ('Behavioral equivalence written up finding by finding, in a document your model-risk team, internal audit and examiners can read, question and reproduce without me in the room.',
     'Proof that the new system matches the old one, written up finding by finding, so your risk team, auditors and examiners can check it without me.'),
    ("Already working with an integrator, or running a parallel run of your own? Good. The harness doesn't compete with either. It explains every difference a parallel run finds, and it gates your integrator's output the same way it would gate mine.",
     "Already working with a vendor, or running old and new side by side? That works. The checker explains every difference your side-by-side run finds, and it checks your vendor's work the same way it checks mine."),
    ('The Equivalence Dossier, the document you hand the examiner', 'The audit report you hand the examiner'),
    ("Every claim in it points to bytes you can produce again on demand. It's built to answer the questions examiners and model-risk teams already ask about software a machine helped write.",
     'Every claim in it points to data you can reproduce on demand. It answers the questions examiners and risk teams already ask about software an AI helped write.'),
    ('A note on guidance.', 'A note on the rules.'),
    ('U.S. model-risk guidance was rewritten in April 2026 and, for now, leaves generative AI out of scope.',
     "U.S. banking guidance on model risk was rewritten in April 2026 and, for now, doesn't cover generative AI."),
    ("Until that's settled, the dossier follows what examiners already check for: testing, outcomes analysis, reproducibility and a named person at the gate.",
     "Until that's settled, the report covers what examiners already look for: testing, results anyone can reproduce and a named person who signs off."),
    ('Scope and frozen baseline', "What's covered, and the starting point"),
    ('Exactly which programs, copybooks, JCL and data are in scope, captured at a fixed point so every later claim refers to the same starting estate.',
     'Exactly which programs, files and data are included, saved at a fixed point so every later claim refers to the same starting version.'),
    ('Source-of-truth ledger', 'Where the records agree'),
    ('Where source, copybook, declarations and production bytes agree, and every place they don’t, with the bytes that settled it.',
     'Where the code, field layouts, file setup and real data agree, every place they don’t, and the data that settled it.'),
    ('Ambiguity register', 'Unclear fields'),
    ('Every field whose meaning isn’t in the code, the reading chosen, the evidence for it, and the business owner who confirmed it by name.',
     'Every field whose meaning isn’t clear from the code, the reading we chose, the evidence for it, and the person at your business who confirmed it.'),
    ('Harness and test corpus', 'The checker and its test data'),
    ('The harness source and the input files it runs, including edge cases for packed decimal, rounding, sign handling, encoding and sort order.',
     "The checker's code and the files it runs, including tricky cases for packed numbers, rounding, negative values, character sets and sort order."),
    ('Divergence log', 'Differences found'),
    ('Each difference between original and migrated output: the replayable input, both outputs, the cause, the fix and who approved it.',
     'Each difference between old and new output: the input to rerun it, both outputs, the cause, the fix and who approved it.'),
    ('Reproduction kit', 'How to rerun everything'),
    ('Model versions, prompts, configuration and rerun instructions, so your team can produce every result again without me.',
     'AI versions, prompts, settings and instructions, so your team can rerun every result without me.'),
    ('Coverage limits and out-of-scope behavior, stated beside the claims rather than buried after them.', "What wasn't tested, stated right next to what was."),
    ('Named people, dated signatures, and the exact build each signature covers.', 'Named people, dated signatures and the exact version each one covers.'),
    ('What a harness does not prove.', 'What this does not prove.'),
    ('Behavior on inputs that never appear in the test corpus. Coverage is reported, never implied.',
     'How the system handles data that never showed up in testing. I report what was covered and never imply more.'),
    ('What the business intended, where nobody alive can say. Those fields go in the ambiguity register with a named owner, not a guess.',
     'What the business meant, where nobody can say anymore. Those fields go on the unclear-fields list with a named owner, not a guess.'),
    ('Performance, capacity or batch-window timing. Those need their own tests, and the dossier says so.',
     'Speed, capacity or overnight batch timing. Those need their own tests, and the report says so.'),
    ('Anything about systems outside the agreed scope.', 'Anything outside the systems we agreed on.'),
    ('One accountable name on the sign-off page.', 'One person you can hold accountable.'),
    ("I'm Josef Stephens, an independent practitioner in Santa Rosa, California.", "I'm Josef Stephens. I work on my own, from Santa Rosa, California."),
    ("The harness I build for you reruns without me, because a verifier that's tied to the translator isn't worth much to an auditor.",
     'The checker I build is yours, and it runs without me.'),
    ('The same method, at street level.', 'I also help small businesses.'),
    ('The method that guards a bank\'s interest routine also runs a small studio for businesses and nonprofits in Sonoma County: reels, program apps and workflows, each shipped with its run logs. The small jobs keep it honest. Every week real people use what it makes, and they notice when something is off.',
     'For small businesses and nonprofits in Sonoma County, I make reels, apps and tools that take over the busywork, with the same rule: a person checks before anything goes out. Real people use that work every week, and they tell me when something is off.'),
    ('>and let it make the case<', '>and see what I find<'),
    ("Write with the program family you're least sure about, roughly how large the estate is and where the migration stands. I'll reply personally with what I'd look at first, and if it isn't a fit, I'll tell you who is.",
     "Tell me which programs you're least sure about, roughly how big your system is and where the move stands. I'll reply myself with what I'd look at first. If I'm not the right fit, I'll tell you who is."),
    ('>Begin a Survey<', '>Start a Survey<'),
    ('>Decode a packed field<', '>Try the field decoder<'),

    # ---------------- Work page ----------------
    ('Built, shipped<br>and counted', "Things<br>I've built"),
    ("Every number on this page comes from a run I can show you. If I can't show it, it isn't here.",
     "Every number here comes from real work I can show you. Tap a card to see the details."),
    ('<span class="tag">Reels Engine</span>', '<span class="tag">Reels</span>'),
    ('<span class="tag">Program app</span>', '<span class="tag">App</span>'),
    ('<span class="tag">In build</span>', '<span class="tag">In progress</span>'),
    ('See Program Apps →', 'About custom apps →'),
    ('>Packed-decimal decoder</h2>', '>COBOL Field Decoder</h2>'),   # T-60 (Dec 1, 2026): tool names are proper names in Title Case
    # The COBOL field decoder card's line ("A free tool for COBOL teams. Paste a packed number and see what it really says.") is now written in work.html itself (T-38), so there is nothing here to replace.
    ('Two weeks, $1,500, credited in full toward the build. Or start with a free 15-minute call.',
     'Two weeks, $1,500, and it comes off the build price. Or start with a free 15-minute call.'),

    # ---------------- Case study ----------------
    # 'CASE STUDY · REELS ENGINE · NONPROFIT': retired by T-57 P1 (case-reels.html moved into work.html's reel card).
    # 'Kept by the motion scan': retired by T-22 K2 (the stat is off case-reels).
    # "The Reels Engine. The clips go in...": retired by T-22 K3 ("What I built" is off case-reels).
    # 'becomes a rule the engine checks on every reel after.': retired by T-22 K3 ("The house rules" is off case-reels).
    # 'are going through the engine now.': retired by T-22 K3 ("What's next" is off case-reels).

    # ---------------- Start page ----------------
    ('Let\'s map<br>your pile', "Let's get<br>started"),
    ("Five minutes of questions, and I'll take it from here. I read every answer myself, then send you a one-page agreement and the date for our first stop. You don't pay anything today.",
     "A few quick questions, and I'll take it from here. I read every answer myself, then send you a one-page agreement and a date for my first visit. You don't pay anything today."),
    ('>THE ROUTE<', '>HOW IT WORKS<'),
    ("$1,500, fixed. Credited in full toward the build if you go ahead, and yours to keep if you don't.",
     "$1,500, fixed. It comes off the build price if you go ahead, and the plan is yours to keep if you don't."),
    ("You're on the map", 'Got it, thank you'),
    ('While you wait, see the receipts →', 'While you wait, see the work →'),

    # ---------------- Briefing page ----------------
    ('>The estate<', '>Your system<'),
    ("The program family you're least sure about", "The programs you're least sure about"),
    ('>What keeps you up<', '>What worries you<'),
    ('It comes straight to me. No newsletter, no sequence.', 'It comes straight to me. No mailing list.'),
    ("I'll read this myself and reply with what I'd look at first in your estate.", "I'll read this myself and reply with what I'd look at first in your system."),
    ('Parallel run underway', 'Running old and new side by side'),
    ('Try the packed-decimal decoder →', 'Try the COBOL Field Decoder →'),   # T-60: the tool's one name

    # ---------------- search and link-preview descriptions ----------------
    ('Two routes, one guide: AI productions for Sonoma County small businesses and nonprofits, and proof of behavioral equivalence for COBOL migrations.',
     # T-48 D2 (Nov 24, 2026): small businesses only; nonprofits have their own short section on Local.
     'AI, made easy. Josef Stephens builds AI tools for Sonoma County small businesses, and proves COBOL migrations work for banks.'),
    ('An equivalence harness that runs the original and the migrated COBOL system over the same files and compares every byte they write, with evidence your auditors can rerun.',
     # T-51 W1-3 (Nov 29, 2026, Josef's pick): 160 characters or fewer, so search shows all of it.
     'Moving off COBOL with AI? I build a tool that runs your old and new systems on the same real data and flags every difference, with proof auditors can check.'),

    # ---------------- Decoder page ----------------
    # The decoder's intro was rewritten here until T-18 (Nov 13, 2026), which put
    # Josef's new intro in comp3.html itself.
    ('Both readings of that field compile and both pass a test written from the source. Only the bytes the business actually stored can settle it, which is where every Survey starts.',
     'Both readings run and both pass a test written from the code. Only the data the business actually stored can settle it, so that is where every Survey starts.'),
]


def variants(old, new):
    yield old, new
    jo, jn = json.dumps(old)[1:-1], json.dumps(new)[1:-1]
    if jo != old:
        yield jo, jn
    ja, jna = json.dumps(old, ensure_ascii=False)[1:-1], json.dumps(new, ensure_ascii=False)[1:-1]
    if ja not in (old, jo):
        yield ja, jna


def apply(text):
    """Every edit on one page, in order, as the run below does it page by page (T-42: tools/board.py)."""
    for old, new in EDITS:
        for o, n in variants(old, new):
            text = text.replace(o, n)
    return text


if __name__ == '__main__':
    files = {p: p.read_text(encoding='utf-8') for p in sorted(OUT.glob('*.html'))}
    missed = []
    for old, new in EDITS:
        assert '—' not in new, new
        hit = 0
        for p in files:
            for o, n in variants(old, new):
                c = files[p].count(o)
                if c:
                    files[p] = files[p].replace(o, n)
                    hit += c
        if not hit:
            missed.append(old)

    for p, t in files.items():
        p.write_text(t, encoding='utf-8')

    if missed:
        print('MISSED %d:' % len(missed))
        for m in missed:
            print('  ' + m[:110])
        sys.exit(1)
    print('plain: %d edits applied' % len(EDITS))
