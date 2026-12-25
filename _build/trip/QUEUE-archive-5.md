<!-- Moved word for word from _build/trip/QUEUE.md by QUEUE-SLIM-1 (T-56, from commit 7b6f74c). Nothing below this header was edited. -->
<!-- Open items live in QUEUE.md. Its Archive section says which part holds each moved item. -->

## T-65 · HEADER-360: the header stays on one row up to 374 px · DONE (build)

**Why:** at 360 to 374 px the header wraps to two rows on every page with a "Free call" button; T-64b's narrow rule stopped at 359.98 px.

**Done when:** every page's header is one row at 320, 360, 375 and 390 px with the real fonts, no sideways scroll, and nothing else on any page changed.

**Receipt:** Dec 7, 2026 (Pacific). DONE (build), on branch `trip/T-65`, not on main. No Worker or Cloudflare work. No browser in this workspace.

- **Branch and commits:** `trip/T-65` cut from origin/main `65915c8` (T-64b receipt). 0b to 0e passed: 65915c8 is main, no origin/trip/T-65, no tracked change, 0 untracked entries. `f5e2d07` "T-65: queue item (HEADER-360)". `73fd90b` "T-65: the narrow header rule covers up to 374.98 px (was 359.98), in chrome.py's NAV_CSS, its comment and README 6d". `6da5649` "T-65: built pages (the header's one number on sixteen pages)". Then "T-65 receipt" (this text). main untouched.
- **The change:** `_build/tools/chrome.py` `NAV_CSS`: `@media (max-width:359.98px){.dj-row...` is now `max-width:374.98px`, every value inside the rule the same (buttons still 48 px tall). The comment above `NAV_CSS` and README 6d say "under 375 px" (widened from 360 by T-65) and "375 px and up".
- **Files changed:** `_build/tools/chrome.py`, `_build/README.md`, `_build/trip/QUEUE.md`, and 16 built pages: 404, briefing, call, captions, checkup, comp3, index, local, mainframe, receipt, sample-blueprint, scaler, shotlist, start, voicecheck, work.
- **Build:** full build in a scratch copy (dump.js, build.py, the six tool scripts and studio.py, enhance, plain, intent, voice2, final, theme), `out-themed/` copied to the repo root. The build rewrote only `<lastmod>` dates in sitemap.xml, so the branch keeps origin/main's sitemap.xml. og.py not run.
- **4a PASS:** 19 files differ from origin/main; apart from chrome.py, README.md and QUEUE.md, all 16 are pages that are byte for byte origin/main's once 374.98 is put back to 359.98.
- **4b PASS:** 16 root pages carry `id="dj-nav"`; each has `max-width:374.98px){.dj-row` once and `359.98` nowhere.
- **4c PASS:** llms.txt, `_build/shipped.json`, `_build/work.json` and `_build/studio.json` byte for byte as on origin/main.
- **4d PASS:** test_board ALL AS STATED (R2 passed; no CRLF here), test_holidays ALL AS STATED, test_queue PASS, test_launch ALL AS STATED (23 ok).
- **4e:** left for Claude's grading (no browser in this workspace). The look is not done: no screenshots were taken.
- **Differed from this plan:** (1) The build ran on Dec 7 (Pacific), and `studio.py` dates the Work page by the day it runs, which would have added a "Dec 7: 0" week bar and new build stamps to work.html and failed 4a with no change of this job's. The scratch copy's `studio.la_today()` was pinned to 2026-12-06 (the day main's pages were built) for the build; the committed `studio.py` is untouched. The next nightly rebuild moves the dates as usual. (2) 4c names `shipped.json`; there is none at the root, so `_build/shipped.json` was checked. (3) Commit messages end with the line the prompt gives; the "T-65 receipt" commit is named as 5b says, without the colon 5a asks for. (4) Rule breaks: a few read-only checks (the 0b to 0d gates, the tool-script loop and the build passes) ran chained with `;` or `&&` in one command; no git write was chained. (5) The test runs left an untracked `_build/tools/__pycache__/` in the checkout; it was not staged.
- **Josef, by hand:** after Claude's grading, push trip/T-65 to main. It sits on main's 65915c8, so it fast-forwards.

---

## T-66 · FIX-H2: what the H-02 hunt found, and the free call for the unsure · DONE (build)

**Why:** H-02 found requests that vanish, wrong prices, an overstated claim, and unsure readers sent to the $1,500 step instead of the free call.

**Done when:** every H-02 repro named in check 3a exits 0, the words on the pages are exactly the ones Josef approved, and nothing else on any page changed.

**Receipt:** Dec 7, 2026 (Pacific). DONE (build), on branch `trip/T-66`, not on main. No Worker touched or called. No browser in this workspace.

- **Branch and commits:** `trip/T-66` cut from origin/main `3062391` (0b to 0d passed; 28 untracked entries left where they were). `d74b192` queue item. `d8db9e6` the forms. `e2a8259` the guard and board.py. `cdad943` the other build sources. `1dbdecf` built pages. Then "T-66 receipt" (this text, and T-60 moved to `QUEUE-archive-4.md`). main untouched.
- **Files changed (47):** sources `_build/` call.html, briefing.html, start.html, comp3.html, build.py, enhance.py, plain.py, intent.py, voice2.py, final.py, studio.json, work.json, test_new.py, README.md, canvas/Fork, Main and Mainframe .dc.html, tools/studio.py, chrome.py, receipt.py, samples.py, board_guard.py, board.py, test_holidays.py; built `_build/` receipt.html, sample-blueprint.html, work.html and assets/og/work.png; root 404, briefing, call, captions, checkup, comp3, index, local, mainframe, receipt, sample-blueprint, scaler, shotlist, start, voicecheck and work .html, llms.txt, og/work.png; this file.
- **Build:** full build in an LF scratch clone (dump.js, build.py, the six tools, samples.py, studio.py, enhance, plain, intent, voice2, final, theme), Work's day pinned to 2026-12-06 as T-65 did. A build of origin/main the same way matched main's root byte for byte but for sitemap lastmod dates, so sitemap.xml is main's. A clean build from the committed sources matched every committed page. og.py run; only `work.png` taken (its words changed).
- **3a PASS:** before, 37 of 38 exited 1; H2-22 exited 0 only because board.py crashed printing a zero-width space to the Windows console after writing work.html. After: H2-01 to H2-14, H2-17 to H2-30, H2-32 to H2-38 exit 0. Still 1, as allowed: H2-15, H2-16, H2-31.
- **3b PASS:** 27 of 27 (Local's "Not sure yet" words and /call.html, the other four answers as on main, Home's linked sentence, Work's free call first, the call done screen with a typed "<b>x</b>@example.com" shown as text and every field and chip kept after "Wrong email? Edit it.", the six prices).
- **3c PASS:** every added word is a STEP 2 string, a 2aa name ("Site", "Menu", "Note 1" to "Note 5", "Chore, <chore>" and the like) or "Free tools"; every removed one is its old string, H2-12's data or H2-14's line. Judgment calls, both for Josef: "Not sure yet"'s link reads "Free 15-minute call →" (it read "See the Blueprint →"), and Thanksgiving's note is dated Nov 27 (Nov 26 has a line).
- **3d PASS:** captions, checkup, comp3, scaler, shotlist and voicecheck differ from main only by the 2aa header; the other ten pages only by their STEP 2 items.
- **3e PASS:** no em dash added, no personal email address added outside `_build/worker/` (the only new mentions of that mail domain are the two guards that refuse it), no phone number but 707-394-8719, no CR in any committed file.
- **3f PASS:** test_board ALL AS STATED (66 ok, R2 passed), test_holidays ALL AS STATED (43 ok; its two Thanksgiving-date asserts updated to Nov 27), test_launch 23 ok, test_intake 34/34, test_checkup 157/157. test_queue PASS after the move below.
- **3g:** left for Claude's grading (no browser in this workspace). The look is not done: no screenshots were taken.
- **Differed from this plan:** (1) 2t as written (the note under its day's lines) leaves H2-20 failing, since the repro fails on any note sharing a date with a line; a note is now dated the first day of its stretch with no line when its holiday's day has one. (2) 2u's removal made 16 old word edits miss (6 plain.py, 3 intent.py, 7 voice2.py) that only ever hit that data; each is retired as a comment. (3) final.py's T-59 check expected one `<nav>`; it now expects the menu's and the "Site" nav. (4) 2n reads holidays.json's windows as off days, not only the holiday's own day. (5) 2a: an over-long answer put in by a script (start.html's hand-off) is not sent; the page shows its existing failure line with the email link. (6) The three quick questions still follow "Not sure yet" and lead to the Blueprint form, as for every answer. (7) 2l's exact words make the share line read "two apps and a birding game and a public COBOL check". (8) Untracked copies of old tests (`_build/test_new_win.py`, `test_t22win.py` to `test_t30win.py`) still hold the personal address; left in place by rule. (9) The repros ran from a scratch copy whose harness reads the repo path from H02_ROOT. (10) Rule break: the queue item's `git add` and `git commit` ran chained with `;`.
- **Josef, by hand:** after Claude's grading, push trip/T-66 to main (it sits on main's 3062391).

---

## T-67 · The AI Key page, its menu entry, and Home's plain-words fix · DONE (build)

**Why:** Josef, Dec 8: "my site offers even more things to confuse them about AI, where I should be adding an 'oasis' of some kind ... an 'AI key' that simplifies any terms they may keep seeing about AI ... Also something that keeps an up to date eye on common AI scams so it can help some people."

**Done when:** on branch trip/T-67 (pushed, main untouched): /ai-key.html exists with exactly the approved words, built from _build/aikey.json by _build/tools/aikey.py; the menu on every page has "AI Key" in its Free tools group; Home has the new hero sentence and the new link; the page is in the sitemap and has a share card; every check passed; the QUEUE.md receipt is filled in.

**Receipt:** Dec 8, 2026 (Pacific). DONE (build), on branch `trip/T-67`, not on main. No Worker touched. No browser in this workspace, and no direct web access (the proxy refused curl to the agency sites).

- **Branch and commits:** `trip/T-67` cut from origin/main `61319ec`. `9131082` queue item. `1b5545c` the words file and its page script. `0333746` the wiring (menu, sitemap, share card, page lists, README 4f). `361ef9a` Home. `ba0b398` the menu check in test_new.py. `c43b39d` built pages. `18764e7` sitemap dates. Then "T-67 receipt". main untouched.
- **Where each change is:** the words in `_build/aikey.json`; the page from `_build/tools/aikey.py` (generated `_build/ai-key.html`); the menu item in `tools/chrome.py` NAV_GROUPS (first in Free tools) and NAV_ACTION; page lists in `enhance.py` (add_pages, em-dash list, MENU_PAGES, TOOL_PAGES), `final.py` DARK_PAGES; sitemap in `build.py`; share card in `tools/og.py` PAGES; Home's sentence in `voice2.py` (T67-1); Home's link in `final.py` t46_index (T67-2); README 4f.
- **Build:** full build in an LF scratch clone, Work's day pinned to 2026-12-07 as T-65 and T-66 did. A build of origin/main the same way matched main's root but for Local's count (37 to 39 things shipped, from the log) and sitemap dates. og.py run; only `ai-key.png` taken (1200x630). Sitemap dates set as build.py writes them in the repo (each page's last commit, Dec 8).
- **5a PASS:** the page's main text is exactly the approved words, in order, nothing else; 1 h1, 2 h2, 6 h3, 11 terms; every Source link as given.
- **5b PASS:** Home's new sentence once, the old one nowhere, one link to /ai-key.html, right under the two route buttons.
- **5c PASS:** all 17 pages with the menu have "AI Key" once, first in Free tools. The five stubs have no menu.
- **5d PASS:** in the sitemap once, share card 1200x630, og:image and description right, one llms.txt line.
- **5e (links):** this workspace can't reach outside sites (the proxy refused curl), so every address is left for Claude's link check. WebFetch saw stored copies with no status codes: each page named its warning; the IC3 report gives $893,346,472 for AI-related losses. FTC address used for the "AI business" source: `https://consumer.ftc.gov/node/86367` (the operation-ai-comply page's title could not be read). reportfraud.ftc.gov's stored copy showed a shutdown notice of unknown date.
- **5f PASS:** every other page differs from the baseline build only by the menu item; Home only by T67-1 and T67-2; llms.txt and the sitemap only by the new line.
- **5g PASS:** test_board ALL AS STATED (66 ok), test_holidays ALL AS STATED (43 ok), test_launch 23 ok. test_queue PASS.
- **5h:** left for Claude's grading (no browser in this workspace). The look is not done.
- **House rules:** no em dash, no new name, no phone number but 707-394-8719, no CR in any committed file.
- **Older asserts updated:** `_build/test_new.py` NAV_WANT (line 2421) adds AI Key first in Free tools. The og-listing counts at about lines 3708, 3984, 4250, 4429 were already off on main and are left.
- **Added, not visible:** `aria-labelledby` on each scam card and the two sections, pointing at their own visible headings. No new visible words.
- **Differed from this plan:** (1) Home's link is written in final.py, where the route buttons are written, not voice2.py. (2) The page gets the header's Free call button, as Voice Checker does (NAV_ACTION). (3) FTC node address used, per the link rule's "Otherwise". (4) Links left for Claude's link check (no network). (5) Work's day pinned in scratch only. (6) Local's count reads 39 and sitemap dates moved, both from the build. (7) Some read-only commands ran chained with `&&`; no git write was chained. (8) Untracked `_build/tools/__pycache__/` left in place. (9) Rule 8: this receipt took QUEUE.md past 120,000 bytes, so T-61, the oldest finished item, moved word for word to the end of `QUEUE-archive-4.md` and its Archive line.
- **Josef, by hand:** after Claude's grading, push trip/T-67 to main (it sits on main's 61319ec).

T-67b (Dec 8, 2026): Josef, after grading: "The AI explanation is too condescending, go one layer deeper with the explanation" and "when did COBOL get narrowed down to just banks? That makes it even more confusing. The COBOL needs to be much more general". Three lines changed, his approved words exactly: the AI Key's "AI" meaning and "COBOL" meaning (`_build/aikey.json`), and Home's hero sentence, now "...for organizations moving off COBOL, the decades-old code still running much of banking, insurance and government." (`voice2.py` T67-1; its find string unchanged). Commit `518b5a5`, on `00cb556`, main untouched. Full build in a scratch clone of `00cb556` (Work's day pinned as before), no og.py. 3a PASS: both meanings exact, neither old meaning in any built page. 3b PASS: the new sentence once on Home, "a lot of them still run on" nowhere. 3c PASS: only ai-key.html and index.html differ at the root (and `_build/ai-key.html`); the sitemap and share cards are unchanged. 3d PASS: the visible-text diff is exactly the three lines. 3e PASS: no em dash. The look is left for Claude's grading (no browser here). Differed: the untracked `_build/tools/__pycache__/`, this job's own leftover, was moved aside to the session's temp folder so 0d's clean-tree gate could pass.

---

## T-68 · Five touches from the 12-08 capture list (AIKEY-2) · DONE (build)

**Why:** a fresh reviewer read the new AI Key page as a worried, non-technical shop owner. Josef, Dec 8: "The COBOL needs to be much more general" (COBOL work is never described as banks only). He approved the five changes on Dec 8: "approved". The AI Key is a page that earns trust; when a call is close, favor the worried reader over the sale.

**Done when:** on branch trip/T-68 (pushed, main untouched): the five changes are in the build sources and the built site, Home's share card is redrawn, every check passed, and the T-68 receipt in _build/trip/QUEUE.md is filled in.

**Receipt:** Dec 8, 2026 (Pacific). DONE (build), on branch `trip/T-68`, not on main. No Worker touched. No browser in this workspace, and no direct web access (the proxy refused curl to ic3.gov).

- **Branch and commits:** `trip/T-68` cut from origin/main `d41edac`. `6df79bf` queue item. `db807ea` sources. `e2418be` built pages. Then "T-68 receipt". main untouched.
- **Where each change is:** (1) Home's description in `plain.py` (the index.html description edit, about line 364); the old sentence was in no other build source. (2) The FBI link: `aikey.json` `scams_intro` is now before, link and after (like `report`), and `tools/aikey.py` writes the link with `a()`, as the Source links are written. (3) The habit box: `tools/aikey.py` CSS, `.akhabit` and its own `.akhabit h3` rule. (4) `aikey.json` `words_h`. (5) `tools/chrome.py` NAV_ACTION, with the T-68 comment. Generated `_build/ai-key.html` from `aikey.py`.
- **Build:** full build (README steps 2 to 6c, with `aikey.py` and `studio.py` first) in scratch clones outside the repo, Work's day pinned to 2026-12-07 as T-67 did. A baseline of origin/main built the same way matched main's root byte for byte. Copied out-themed to the root (all but sitemap.xml, see below). og.py run, then rebuilt from step 2.
- **3a PASS:** the new sentence once in index.html's meta description and og:description (there is no twitter:description) and in llms.txt; "work for banks." in no file at the root.
- **3b PASS:** Home's card is 1200 by 630 and its subhead reads "Josef Stephens builds AI tools for Sonoma County small businesses." No card changed, Home's included (see differed 1).
- **3c PASS:** the visible text against main changes in exactly two places: the header's "Free call" is gone, and "The words" became "AI words, explained". "according to the FBI" is inside one link to the IC3 report. The habit block has the box styles (themed in the built page as the cards are) and its heading is still an h3. 1 h1, 2 h2, 6 h3, 11 dt.
- **3d PASS:** no element with class dj-act in ai-key.html (its bar is "Menu" alone, as on Home); its menu still links to /call.html, "Free 15-minute call". The 14 other pages with a dj-act link on main keep the same one.
- **3e PASS:** against the baseline, only ai-key.html, index.html (the two description lines in the head) and llms.txt (one line) differ. Share cards (`og/` and `_build/assets/og/`) and sitemap.xml unchanged.
- **3f PASS:** test_board ALL AS STATED (66 ok), test_holidays ALL AS STATED (43 ok), test_launch 23 ok, test_queue PASS. The IC3 report address is left for Claude's link check (the proxy refused it, 403).
- **3g PASS:** no em dash in any added line.
- **The look:** left for Claude's grading (no browser in this workspace).
- **Older asserts updated:** none. Searched `test_new.py` and the tools' tests for the changed strings ("work for banks", "The words", "according to the FBI", "akhabit", "ai-key", "Free call"): the action-button check (NAV_ACT, about line 2434) does not load ai-key.html, and NAV_WANT (line 2421) still holds, since the menu is unchanged.
- **Differed from this plan:** (1) og.py cuts Home's description at the last comma under 110 characters, so the card's subhead read "...small businesses." before and after; it never ended "for banks." The redraw came out byte for byte the same as main's `index.png`, so no card changed. (2) og.py also redrew 7 other cards differently in this workspace (briefing, call, mainframe, sample-blueprint, start, voicecheck, work); untouched origin/main redraws the same 7 the same way here, so they were not taken. (3) Rebuilding from step 4 on a finished out/ stops in enhance.py, so out/ was moved aside and the build rerun from step 2. (4) `.aksec`'s gap is 18px, so the habit box takes `margin-top:-2px` to sit 16px under the last card, the cards' gap. (5) The habit heading takes `.aksec h2`'s size and line height (.9, from `.big`), not its typeface, which the plan did not name. (6) The FBI link has no class, like the Source links, so it keeps the sentence's line height (the Source lines' 44px tap height is a `.aksrc a` rule). (7) The scratch build writes the pinned day as lastmod for the changed pages; in the repo, build.py writes main's sitemap exactly once the pages are committed (commits made in Pacific time, Dec 8), so sitemap.xml is unchanged. (8) The chrome.py comment ends without a period. (9) Rule breaks: the first read-only commands (the clone, fetch and gate checks) were chained with `&&` or `;`; no git write was chained. (10) Untracked `_build/tools/__pycache__/` from the test runs was moved aside, outside the repo. (11) Rule 8: this receipt took QUEUE.md past 120,000 bytes, so T-62, the oldest finished item, moved word for word to the end of `QUEUE-archive-4.md` and its Archive line.
- **Josef, by hand:** after Claude's grading, push trip/T-68 to main (it sits on main's d41edac).

---

## T-70 · The three plans on Local, and a Terms page (PLANS-1) · DONE (build)

**Why:** Josef ruled three plans on Dec 8 (On call $50/month, AI Consultant $750/month, Fix call $200) and approved these exact words on Dec 11; when a layout call is close, favor the owner skimming on a phone who wants to know what each plan costs and gets.

**Done when:** on branch trip/T-70 (pushed, main untouched): THE WORDS below are in the build sources and the built site, /terms.html exists with its share card, every page's footer links to it, every check below passed, and the T-70 receipt in _build/trip/QUEUE.md is filled in.

**Receipt:**
**Receipt:** Dec 11, 2026 (Pacific). DONE (build), on branch `trip/T-70`, not on main. No Worker touched.

- **Branch and commits:** `trip/T-70` cut from origin/main `afb3c25`. `7083bc8` queue item. `19c7ab7` sources and the Terms card. `d39ca1e` built pages. `7b10752` sitemap. Then "T-70 receipt". main untouched.
- **Where each W landed:** W1, W2, W3, W4 in `voice2.py`, the second strings of R2b-2 (line 412), R2-6 (372), R2b-3 (415) and T46-2d (307); final.py reads W4 into the FAQ data and W2 into the busywork offer's description. W5 in `tools/samples.py` (line 69), regenerating `_build/sample-blueprint.html`. W6 in `final.py` `terms_footer()`, run inside `t46_page()` so board.py's nightly Work rebuild carries it: beside the GitHub link in its style on Home, Local and Mainframe; the light footer's last item, in its email link's style (44px), on the other 13 footer pages and terms.html. W7 in `voice2.py` (T70-W7, line 768), a section `id="plans"` between How it works and the fit cards: voice2.py holds every word change on Local since the voice pass and already added a section the same way (R2-10, Nonprofits); plain.py and intent.py run before it, so they never see the words, and nothing after it changes words. 1c in `final.py` `local()` (the three plan h3s) and `offer()` ("$50 a month" is a UnitPriceSpecification). W8: `_build/terms.json`, `tools/terms.py`, `_build/terms.html`; terms.html joins build.py's sitemap list, og.py's pages, enhance.py's four page lists and final.py's DARK_PAGES; chrome.py's NAV_PAGES knows it (the bar needs that) but NAV_GROUPS does not.
- **Build:** full build (README steps 2 to 6c, with `aikey.py`, `studio.py`, `samples.py` and `terms.py` first) in scratch clones outside the repo, Work's day pinned to 2026-12-09 (work.html's last build). A baseline of origin/main built the same way matched main's root except two lines the build drives: Local's "39 things shipped since Oct 5" became 41 (the Dec 9 board lines) and work.html's sitemap date. og.py, then a fresh rebuild; the sitemap from a rebuild after the pages were committed.
- **3a PASS:** the five Removed strings are in no .html file; each Added string is once in its page's visible text; the plans section's text is exactly the W7 lines in order; terms.html's main is exactly the W8 lines, each its own element, one h1, seven h2; title and description as given.
- **3b PASS:** Local's ld+json parses; offers: The Blueprint, the three build cards, AI Consultant (750, month), On call (50, month), Fix call (200); the busywork description is "then On call $50/month or AI Consultant $750/month"; the FAQ answer carries W4. The "expected 3 offer cards" check still counts the build cards.
- **3c PASS:** 17 footers link /terms.html "Terms": main's 16 footer pages plus terms.html. Home, Local and Mainframe have it right after GitHub in GitHub's style. The 5 stubs are unchanged.
- **3d PASS:** terms.html in sitemap.xml and llms.txt; `og/terms.png` 1200 by 630, reads "Terms" and the description; no other card changed.
- **3e PASS:** against the baseline, only these differ: local.html, sample-blueprint.html, the one footer line on 14 other pages, terms.html and its card (new), sitemap.xml (terms.html, and every page's lastmod is Dec 11 because every page with a footer changed today), llms.txt (one line).
- **3f PASS:** test_board ALL AS STATED (66 ok), test_holidays ALL AS STATED (43 ok), test_queue PASS.
- **3g PASS:** Playwright's Chromium was already installed here, with the real Google fonts. Local's plans, busywork card, "Who owns what?" answer and footer, all of terms.html at 390 and 320, sample-blueprint's price table at 390: no sideways scroll, nothing outside the viewport. axe 4 on local, terms and sample-blueprint at 390: no violations, as on main. Screenshots in `_build/look-t70/` (not committed).
- **3h PASS:** no U+2014 or U+2013 in any added line.
- **The look:** plans at 390 and 320 read as one tall orange-bordered AI Consultant card, then On call, then Fix call; at 1440 the featured card on the left and the other two on the right. The AI Consultant heading breaks after the dot at 320. Terms reads as a plain one-column page. In the light footers "Terms" sits on its own row at 320 and at the right at 390. Nothing floating, cut off or overlapping.
- **Older asserts updated:** none. `test_new.py` line 6185 names "support from $750/month", the T-33 wording, read through the undo helpers; nothing else names a changed string.
- **Differed from this plan:** (1) W6: "every page's footer" has two kinds. Only Home, Local and Mainframe have a GitHub link; on the other footers the link is the last item in the email link's style. It is added in final.py's header step, not in each footer's template, so one place covers every footer and board.py. (2) The plans' h3s are clamp(30px, 3.4vw, 40px), not the build cards' 40px, and the AI Consultant price may wrap after the dot (final.py HELD), so nothing runs out at 320. (3) The featured card takes the matched card's border and shadow, not its 4px lift. (4) The small headings are h4s. (5) enhance.py's MENU_PAGES (the old phone menu, which final.py swaps for the one bar) lists terms.html because the header step needs it; it is not the menu. (6) Python writes CRLF on Windows; files were copied to the root with LF, which is what git stores. (7) Sitemap: every page's lastmod moved to Dec 11, as build.py writes it after a commit that changed every footer page. (8) Fresh reviewer: no step named one, so none ran. (9) Rule break: the first three commands (`cd`, fetch, merge-base) were chained with `&&`; no git write was chained. (10) Rule 8: this receipt took QUEUE.md past 120,000 bytes, so T-63, the oldest finished item, moved word for word to the end of `QUEUE-archive-4.md` and its Archive line.
- **Josef, by hand:** after Claude's grading, say "push it" to put trip/T-70 on main (it sits on main's afb3c25).

---

## T-69 · Local's "month two" line, reworded (MONTH2-1) · DONE (build)

**Why:** Josef, Dec 9: "Sounds like nobody you know makes no sense, why would AI EVER sound like people you know". The line meant that what a tool writes for a business drifts into generic AI writing; the new words say that plainly. Approved Dec 9 ("approve").

**Done when:** on branch trip/T-69 (pushed, main untouched): the new sentence is in _build/voice2.py (L2) and local.html, the old one is gone from local.html, sitemap.xml's local.html date is the commit day, and this receipt is filled in.

**Receipt:** Dec 9, 2026 (Pacific). DONE (build), on branch `trip/T-69`, not on main. No Worker touched.

- **Branch and commits:** `trip/T-69` cut from origin/main `f094430`. `fc9b2b0` queue item. `263d71b` the edit (voice2 L2, local.html, sitemap). Then "T-69 receipt". main untouched.
- **2a PASS:** `git grep -c "nobody you know" -- local.html` printed nothing.
- **2b PASS:** the new sentence printed exactly `_build/voice2.py:1` and `local.html:1`.
- **2c PASS:** `_build/voice2.py:1` ("nobody you know" is only in L2's first string, kept as the build's search text).
- **2d PASS:** the diff against origin/main lists exactly `_build/trip/QUEUE.md`, `_build/voice2.py`, `local.html` and `sitemap.xml`.
- **2e PASS:** one removed and one added line in each of local.html, sitemap.xml (local.html's lastmod 2026-12-08 to 2026-12-09) and voice2.py (the second string of L2 only). No em dash in any added line.
- **2f PASS:** QUEUE.md is under 120000 bytes after this receipt, so nothing moved to an archive.
- **No build, by plan (see the prompt's WHY NO BUILD).** local.html was edited by hand, the one generated page this job touches.
- **The look:** left for Claude's grading.
- **Differed from this plan:** (1) Gate 0a was first run with the old wording and stopped on untracked leftovers; this run used `--untracked-files=no` and those leftovers were left in place and never staged. (2) `echo $LASTEXITCODE` run as its own call printed nothing (each call is a new shell), so the merge-base check and the echo ran as two lines in one call; exit 0. (3) The queue item and the three edits were written by short PowerShell scripts that keep each file's line endings (QUEUE.md is CRLF), not by the edit tool. (4) The queue item commit left out the blank line between its `---` and the T-68 heading; this receipt commit adds it.
- **Josef, by hand:** after Claude's grading, say "push it".

---

## T-71 · Local's photo uncropped, and the About words (PHOTO-1) · DONE (build)

**Why:** Local's About photo renders as a 420 by 1200 strip (the img's height="1200" attribute beats aspect-ratio, so object-fit crops the sides), and Josef approved new About words on Dec 11 that show his standard through what he does every time and a record anyone can check.

**Done when:** on branch trip/T-71 (pushed, main untouched): the photo shows whole at 4:5, THE WORDS are on local.html, every check passed, and the T-71 receipt in _build/trip/QUEUE.md is filled in.

**Receipt:** Dec 11, 2026 (Pacific). DONE (build), on branch `trip/T-71`, not on main. No Worker touched.

- **Branch and commits:** `trip/T-71` cut from origin/main `fa0fba9`. `113cb88` queue item. `4c6addb` sources. `a286ab7` built local.html. Then "T-71 receipt". main untouched.
- **Where it landed:** P1 in `enhance.py` line 309. W1 to W3 in `voice2.py` as T71-W1, T71-W2 and T71-W3 (lines 771 to 782), after T70-W7, so after plain.py's line 172, R2-5 and L6, which write the two paragraphs today. W3's paragraph has W2's style; its link has the "See the build log" link's color (`#F07A4E` in the source, `#A93F17` after theme.py), no nowrap.
- **Build:** README steps 2 to 6c (aikey.py, studio.py, samples.py, terms.py first) in two scratch clones outside the repo, origin/main and this branch. No og.py run. Only local.html was copied to the root: every other built file matched the root byte for byte except work.html's studio.py stamp and `data-built` (Dec 9 to Dec 11, a date the build drives), so work.html stays as committed.
- **3a PASS:** W1, W2, W3 each once in local.html's visible text, in order; the text between paragraph 2 and "Josef" is exactly W1 W2 W3. Neither Removed string is in any root .html file. "build log" is `<a href="work.html#log">`; work.html has `id="log"` (the log list).
- **3b PASS:** in out/ the img's style is P1 exactly; at the root theme.py writes #16201C as #17212B, as on every page. No object-fit; width 960 and height 1200 kept. Rendered: 520 by 650 at 1440, 358 by 447.5 at 390, 288 by 360 at 320 (h/w 1.2500 each). main renders 420 by 1200, 358 by 1200, 288 by 1200.
- **3c PASS:** against the origin/main baseline only local.html differs (the img, W1, W2, W3's new paragraph). sitemap.xml unchanged: local.html's lastmod was already 2026-12-11 (T-70) and this commit is Dec 11 too. The baseline matched main's root except work.html's build date.
- **3d PASS:** test_board ALL AS STATED, test_holidays ALL AS STATED, test_queue PASS. test_new.py names neither Removed string nor the old img style; nothing updated.
- **3e PASS:** Playwright's headless Chromium was already here, with the real web fonts (Barlow, Barlow Semi Condensed, JetBrains Mono loaded). The About section at 1440, 390 and 320: no sideways scroll. axe 4.10.3 (the suite's pinned copy) on local.html at all three widths: no violations, as on main.
- **3f PASS:** no U+2014 or U+2013 in any added line.
- **The look:** at 390 and 320 the photo reads as Josef standing whole, cap to shoes, mountains and a glacier behind him, the column's full width, then the five paragraphs and "Josef". At 1440 the photo is 520 wide on the left, the words on the right. Nothing floating, cut off or overlapping; "build log" is underlined orange on its own two words (an inline link, 23 px tall, like Local's other inline links). Screenshots in `_build/look-t71/` (not committed).
- **Intent rule:** only THE WORDS. Added in Local's About section, for an owner deciding whether to trust Josef: W1 (his standard), W2 (what the checks do every time), W3 (where to check his record). Removed from the same two paragraphs: the two old sentences, replaced by Josef's Dec 11 words.
- **Differed from this plan:** (1) 3b's "P1 style exactly" holds in out/; at the root theme.py's ink #17212B stands for #16201C. (2) Only local.html was copied to the root (see Build). (3) sitemap.xml did not change (see 3c). (4) The build steps ran from one small driver script that runs each step on its own and stops at the first failure. Rule break: gate 0b ran as `merge-base ...; echo` to print its exit code (read-only; no git write was chained). (5) The first baseline clone took local `main` (98eef4f), not origin/main; it was put on fa0fba9 before building. (6) Fresh reviewer: no step named one, so none ran. (7) test_new.py line 6027 (T33_R14_KEEP) starts "I taught myself to build software with AI." but holds the T-33 sentence, gone since L6; it names neither Removed string, so it was left.
- **Josef, by hand:** after Claude's grading, say "push it" to put trip/T-71 on main (it sits on main's fa0fba9).

---

## T-72 · "Leland" becomes "grandpa" in Local's About (GRANDPA-1) · DONE (build)

**Why:** Josef ruled on Dec 11 that his About paragraph names his grandpa by relation, the way it names his granny; the smallest change that does it is the right one.

**Done when:** on branch trip/T-72 (pushed, main untouched): local.html reads "my granny and grandpa," where it read "my granny and Leland,", no page anywhere shows "Leland", every check passed, and the T-72 receipt in _build/trip/QUEUE.md is filled in.

**Receipt:** Dec 11, 2026 (Pacific). DONE (build), on branch `trip/T-72`, not on main. No Worker touched. No browser here, and none installed.

- **Branch and commits:** `trip/T-72` cut from origin/main `949deda` (the T-71 receipt). `79a4053` queue item. `67dae1e` source (T72-W1 in `voice2.py`). `dd0e650` built local.html. Then "T-72 receipt". main untouched.
- **Where it landed:** `_build/voice2.py`, a new edit `T72-W1` after T71-W3, written with `t48()` like the T-71 edits (it fails if the new words are already there, and `text()` fails unless the old words match exactly once). The canvas (`_build/canvas/Main.dc.html`) still says "Leland", as the prompt ordered; voice2.py rewrites it in every build.
- **Build:** README steps 2 to 6c (the ten tool scripts first, then dump.js, build.py, enhance, plain, intent, voice2, final, theme) in two scratch clones outside the repo, origin/main `949deda` and `67dae1e`. No og.py run. Only local.html was copied to the root; every other built file matched the baseline byte for byte.
- **3a PASS:** local.html's visible text has "my granny and grandpa, two hardcore Alaskans" once and "Leland" 0 times. "Leland" is in none of the 26 tracked root .html, .txt or .xml files, nor in any other tracked file outside `_build/`.
- **3b PASS:** out-themed/ of the branch against out-themed/ of the baseline: only local.html differs, on one line (paragraph 1 of Local's About, "Leland" to "grandpa"). The baseline matched main's local.html byte for byte, and the branch's local.html is that file with the one word changed (`git diff` on the root: 1 line). sitemap.xml unchanged: local.html's lastmod was already 2026-12-11.
- **3c PASS:** test_board ALL AS STATED, test_holidays ALL AS STATED, test_queue PASS. test_new.py does not contain "Leland"; no assert updated.
- **3d PASS:** no U+2014 or U+2013 in any line this job added.
- **The look:** none needed (one word, no layout change), as the prompt said.
- **Intent rule:** only W1. Removed from Local's About, paragraph 1: "Leland". Added: "grandpa", for a stranger reading who raised Josef: his grandpa named by relation, the way his granny is.
- **Differed from this plan:** (1) Windows Python writes the built pages with CRLF; the baseline matched main's blob once line endings were made LF, so the root local.html was written with LF, as the commit holds it. (2) Rule 8: QUEUE.md was 119,690 bytes, so T-64 (with T-64b), the oldest finished item with no gate, moved word for word to the end of `QUEUE-archive-4.md` and its Archive line, before the queue item went in. (3) The build ran from one small driver script that runs each step as its own process and stops at the first failure. (4) "Leland" still stands in files that are not pages: the untracked stale `_build/out/` and `_build/out-themed/` (old local builds, not committed, not served), `_build/canvas/Main.dc.html` (the canvas, left alone as ordered), and `_build/t46_undo.json` (old test data). (5) Fresh reviewer: no step named one, so none ran. (6) Rule break: one test command ran as `cd _build && python -I tools/test_board.py`; no git write was chained.
- **Josef, by hand:** after Claude's grading, say "push it" to put trip/T-72 on main (it sits on main's 949deda).

---

## T-76 · Sharper words on the Sonoma County page, and a new menu line for it (SHARP-1) · DONE (build)

**Why:** Josef, Dec 13, 2026: "Day 1 at your place sounds really weird, on the menu. I think the writing on that page needs to be sharper, better." Nine lines approved 2:09 PM.

**Done when:** the Sonoma County page and the menu read S1 to S9 exactly; nothing else on any page changed.

**Receipt:** Dec 13, 2026 (Pacific). DONE (build), on branch `trip/T-76`, cut from origin/main `770e7b9`, not on main. No Worker touched or called.

- **Commits:** `5295d0f` queue item. `c29846d` sources (`_build/sonoma.json` S2 to S9, checked 2026-12-13 and the `_note` line; `_build/tools/chrome.py` S1). `13c059b` rebuilt pages and the share card. Then "T-76 receipt".
- **Build:** README steps 2 to 6c (the ten tool scripts and sonoma.py, then dump.js, build.py, enhance, plain, intent, voice2, final, theme). Baseline: the same build of origin/main in a scratch worktree outside the repo. og.py redrew sonoma-county.png; it also redraws eight unrelated cards slightly differently in this machine, the same eight on a clean origin/main, so those were put back and only sonoma-county.png was taken. Then a fresh rebuild from step 2.
- **4a PASS:** against the baseline, only: the S1 menu line on the 18 other pages with the menu (nothing else in them); sonoma-county.html (S1 to S9, og:title and og:description, the ld+json business description, which the build reads from the meta description, and the FAQPage first answer); og/sonoma-county.png; llms.txt (the Sonoma County line only); sitemap.xml lastmod dates (Dec 13 on the 18 changed pages in it); work.html's build stamp against main (the baseline, built today, has the same stamp).
- **4b PASS:** S2, S3, S4, S5, S7 visible word for word; S6 with $1,500 in both places; one h1; title and meta description exact; FAQPage first answer equals visible S7. No "Day 1" as its own words; the only match for the characters is "Day 14" in an unchanged FAQ answer. Every other line, prices and proof lines included, is byte for byte the baseline's, and local.html differs from its baseline by the menu line alone. There are no twitter title or description tags on the page (only twitter:card), so none changed.
- **4c PASS:** none of the four old phrases in any built page or `_build` source (QUEUE.md and archives excepted). local.html's Day 1 timeline is byte for byte the baseline's.
- **4d PASS:** no U+2014, U+2013 or banned word in any added word. Two technical matches, not words: "!" in the HTML comment marks (`<!--T75:blueprint-->`, the studio.py stamp), and "only" in the existing `_note` sentence that moved because the line was edited.
- **4e PASS:** test_board ALL AS STATED, test_queue PASS, test_launch ALL AS STATED (23 ok). test_holidays has one WRONG, "(f) real, All", and it fails the same way on a clean origin/main `770e7b9`.
- **4f PASS:** all 23 internal links on sonoma-county.html resolve to a built file and, where they carry a #, to an id.
- **The look:** no browser here, so no screenshots. Claude's browser pass: sonoma-county.html at 390 and 320; the menu open at 390. The share card was looked at: it reads the new headline and the first sentence of S9.
- **Older asserts updated:** none (no test held the old menu line or the old Sonoma words; NAV_WANT checks the label, which did not change).
- **Intent rule:** added only S1 to S9, each in the place of the line it replaces, for the same reader. Removed only the old lines S1 to S9 replaced.
- **Josef, by hand:**
  1. On your iPhone, open https://dragomansjourney.com/sonoma-county.html and read the top of the page and "Who I build for".
  2. Tap Menu and read the line under Sonoma County.
  3. Still owed from T-75: Bing Webmaster Tools, then Google Search Console (add and verify dragomansjourney.com, submit https://dragomansjourney.com/sitemap.xml), then Bing Places, Google Business Profile and Apple Business Connect as a service-area business with the home address hidden.

---

## T-75 · Sonoma County page and new titles for Home and Local (FOUND-1) · DONE (build)

**Why:** on Dec 12, 2026 Josef asked ChatGPT for a local AI builder in Sonoma County and it named six businesses, not Dragoman's Journey. All six have "AI" and a Sonoma County town in their page titles, and several have a page about the county. This job changes two page titles and descriptions and adds one honest Sonoma County page (one county page, never a page per town). The map listings and Bing Webmaster Tools are Josef's to set up by hand.

**Done when:** on branch trip/T-75 (pushed, main untouched): Home and Local carry the new titles and descriptions, /sonoma-county.html exists with its share card, menu item and structured data, Local's Day 1 line links to it, every check passed, and the T-75 receipt in _build/trip/QUEUE.md is filled in.

**Receipt:** Dec 12, 2026 (Pacific). DONE (build), on branch `trip/T-75`, not on main. No Worker touched or called. No browser here, and none installed.

- **Gates:** 0a origin/main is `6b7d35c` (6b7d35c is its own ancestor). trip/T-73 (`6e5a8bb`, the visit tracker) is NOT in main, so this branch has no visit tracker and test_visits.py does not exist here. 0b no trip/T-75 on origin. 0c clean. 0e every fact STEP 1 names was on main's built local.html.
- **Branch and commits:** `trip/T-75` cut from origin/main `6b7d35c`. `78613a4` queue item. `c17edb9` sources. `8d9c324` built pages. `37af140` sitemap (dates from a rebuild of a fresh clone after the pages were committed). Then "T-75 receipt". main untouched.
- **Where it landed:** W1 and W2 titles in `build.py`; W1 description in `plain.py` (its Home description edit, which runs after build.py and wrote the old one); W2 description in `build.py`. W3: `_build/sonoma.json` (every word), `tools/sonoma.py` (writes `_build/sonoma-county.html`), `final.py` `sonoma()` (fills the Blueprint price, the three price lines and the two proof lines from the built local.html, so they can never drift; the build stops if one is missing; adds the business (ProfessionalService, no street address) with areaServed county plus nine towns, and FAQPage matching the visible questions). W4 menu item in `tools/chrome.py` NAV_GROUPS, second in "For small businesses". W5 link in `voice2.py` (T75-W5, after T-72's edits). The page joins build.py's sitemap list (after Local), og.py, enhance.py's four page lists and final.py's DARK_PAGES. `work.json`'s teaching app card gets `"id": "teaching-app"` so the proof link has a place to land.
- **Build:** README steps 2 to 6c (the ten tool scripts, then sonoma.py, dump.js, build.py, enhance, plain, intent, voice2, final, theme) in scratch clones outside the repo: a pinned-date baseline of origin/main and a pinned build of the branch for 3a, then a real-date build for the root. og.py redrew index, local and the new sonoma-county card; only those three were taken.
- **3a PASS:** against the pinned baseline, only: the one menu line on 15 pages; index.html's title, description and their og copies; local.html's title, description, og copies, ld+json description and the W5 link; work.html's `id="teaching-app"` (plus Work's build stamp, a date the build drives); sitemap.xml (one new line, and lastmod Dec 12 on the 18 pages that changed); llms.txt (Home and Local lines, one new Sonoma line); og index, local, sonoma-county.
- **3b PASS:** sonoma-county.html: one h1; title and description exact; every W3 line in order, word for word; $1,500 three times, from Local's Blueprint; the three price lines equal Local's cards; $3,000 equals Local's busywork build; both proof lines equal Local's REAL RESULTS rows and link to /work.html#reels and #teaching-app; FAQPage equals the visible questions and answers; areaServed is Sonoma County, California and nine cities inside it; no street address; no client name; no price on Home; one aria-current link.
- **3c PASS:** og/sonoma-county.png is 1200 by 630 and reads the page's title. **3d PASS:** sitemap.xml and llms.txt list the page once. **3f PASS:** every link on the new page resolves to a file and, where it has one, an id.
- **3e PASS:** test_board ALL AS STATED, test_launch ALL AS STATED, test_queue PASS. test_holidays has one WRONG, "(f) real, All", and it fails the same way on a clean origin/main `6b7d35c` (and abe743e), so it is not from this job.
- **3g:** a fresh reviewer read the built pages. No layout, link or data fixes needed. Wording points for Josef are in the report (the page leaves out Local's ongoing plans and yearly fee; "~4 min a reel" reads like video length here; the first FAQ answer reads as written for search).
- **The look:** no browser here, so no screenshots. Claude's browser pass: sonoma-county.html at 320, 390 and 1440; the menu open at 390 and 1440 with the new item; Local's Day 1 link at 390 and 1440.
- **Older asserts updated:** `test_new.py` NAV_WANT gains `['/sonoma-county.html', 'Sonoma County']` after Local.
- **Intent rule:** added only THE WORDS (W1 to W5): titles and descriptions for searchers and AI answer tools; the Sonoma County page for an owner, nonprofit or school nearby checking whether Josef works where they are and what it costs; the menu item and the Local link to reach it. Removed: Home's old title and description, Local's old title and description.
- **Differed from this plan:** (1) Home's description lives in plain.py, which overwrote build.py's. (2) Prices and proof are copied from the built local.html, not typed twice. (3) work.json got `"id": "teaching-app"`, so work.html changes. (4) The page sits after Local in the sitemap and llms.txt. (5) The new page has no "Free call" button in the header bar (NAV_ACTION); its own two buttons close the page, after the questions. (6) README had no list of menu items to update; step 4g was added for the page. (7) og.py redraws unrelated cards slightly differently here; only three were taken. (8) Local's "41 things shipped since Oct 5" reads 43 in every build of main today too (Dec 9 to 12 board lines); built, not chosen. (9) Rule breaks: some early scratch commands were chained with && (clones, cd, builds; no git write chained), and several checks ran as one multi-line script.
- **Josef, by hand (each page read Dec 12, 2026):**
  1. **Bing Webmaster Tools:** sign in at bing.com/webmasters, Add a Site, enter https://dragomansjourney.com/, verify (fastest: Import from Google Search Console once step 2 is done; or the DNS TXT record, meta tag or XML file), then Sitemaps: submit https://dragomansjourney.com/sitemap.xml. (Bing's help pages need a browser; this is from Bing's own Jun 17, 2025 post.)
  2. **Google Search Console:** search.google.com/search-console, Add property, Domain (verify with a DNS TXT record) or URL prefix https://dragomansjourney.com/, Verify, then Sitemaps: submit sitemap.xml.
  3. **Google Business Profile:** create the profile as "Dragoman's Journey", with the site's phone and web address. Edit profile, Location, Business location, Edit: turn off "Show business address to customers", Save. Then Service area, Edit: add Sonoma County (up to 20 areas). **Bing Places:** claim the listing; the new Bing Places can import it from Google Business Profile, so do it after Google. Check the address is hidden there too; Bing's help names no hide setting. **Apple Business Connect** is now called **Apple Business:** add a single location (Brands, Locations). Its steps ask for an address and a map pin, and name no service-area or hidden-address option, so read its screen before saving and skip Apple if it would show the home address.
  4. Once those exist, tell Claude their public addresses, so a later job adds them to the schema's sameAs.
  5. After Claude's grading, say "push it" to put trip/T-75 on main (it sits on main's 6b7d35c).
- FIX-T75b (Dec 12, 2026): proof links on sonoma-county.html were display:inline-flex, which dropped the spaces around the 40-reel span; now inline-block with 10px padding. Commits: b0e3d27 698bb9d.

---

## T-77 · The Sonoma County page folds back into Local, and the sample Blueprint speaks to the reader (MERGE-2) · DONE (build)

**Why:** Josef, Dec 14, 2026, 3:56 PM: "adding the Sonoma county page deconsolidated it, and now it's spread out again", and the sample Blueprint "starts referring to "she" very definitively like it's a real person". Ruled 3:58 PM, words approved 4:01 PM.

**Done when:** one Local page in the menu with the county page's place, towns and question folded in; /sonoma-county.html forwards to Local; the sample Blueprint reads to "you" with SAMPLE on every card.

**Receipt:** Dec 14, 2026 (Pacific). DONE (build), on branch `trip/T-77`, cut from origin/main `f4c4f9b`, not on main. No Worker touched or called.

- **Commits:** `b1986cf` T-65 and T-66 moved word for word to the new `QUEUE-archive-5.md` (house rule 8; adding T-77 would have passed 120,000 bytes). `0e861c6` queue item. `0fea593` sources (M1 `tools/chrome.py`; M3, M4, M6 `voice2.py`; M5 `canvas/Main.dc.html`, with `intent.py`'s FAQ count guard 8 to 9; M7 `tools/moved.py`, `publish.sh`'s 301 line, `build.py`, `enhance.py`, `final.py` (TOWNS, Local's areaServed, sonoma() to `retired/final_sonoma.py`), `tools/og.py`, README 4g; `sonoma.json`, `tools/sonoma.py`, the template and `assets/og/sonoma-county.png` moved to `_build/retired/`). `6da78c8` sample words B1 to B15. `1ed031a` older asserts and one comment (the root `og/sonoma-county.png` move to `_build/retired/og/` landed here, staged earlier). `bdf9550` rebuilt pages. `e5cb3bb` sitemap dates (build.py dates pages by their commit day, which is UTC here). Then "T-77 receipt".
- **Build:** README steps 2 to 6c with the ten tool scripts (sonoma.py no longer runs); og.py not run. Baseline: the same build of origin/main in a scratch clone outside the repo, with sonoma.py. A fresh rebuild after the commits matches every root file byte for byte.
- **4a PASS:** against the baseline, only: the Sonoma County menu item, gone and nothing else, on the 17 other pages with the menu and work.html; local.html (M3, M4, M5, M6, areaServed, the new FAQ entry, the other questions renumbered with the first one open as before); sample-blueprint.html (B1 to B15); sonoma-county.html (the stub); llms.txt and sitemap.xml (its line gone; sitemap dates moved to Dec 15 on the 17 changed pages); og/sonoma-county.png moved. local.html's "44 things shipped" line is in the baseline too (the Dec 13 board line), as is work.html's build stamp.
- **4b PASS:** "Santa Rosa · Sonoma County" once, right above the h1; M4, M5's question and answer exact; "anywhere in Sonoma County" not in a link; one h1; FAQPage's first Question is M5's, its answer equals the visible one (7 questions, 7 buttons); areaServed is the county ("Sonoma County, California", as sonoma() built it) and the nine towns in M4's order, each containedInPlace the county.
- **4c PASS:** B1, B4 to B11, B13, B15 (and B14's line) exact; the four SAMPLE labels and the four headings there; no "she" or "her" in the visible text; id="report" once.
- **4d PASS:** the stub forwards (refresh 0 to local.html), canonical https://dragomansjourney.com/local.html, robots noindex. No other built page, llms.txt or sitemap.xml has "sonoma-county".
- **4e PASS:** no U+2014, U+2013 or banned word in any added word. Technical matches only: "!" in `!=` and the studio.py stamp comment, and "only" in an unchanged FAQ answer whose line moved with the renumbering.
- **4f PASS:** test_board ALL AS STATED, test_queue PASS, test_launch ALL AS STATED (23 ok). test_holidays has one WRONG, "(f) real, All", the same on a clean origin/main `f4c4f9b`.
- **4g PASS:** all 57 internal links on local.html and sample-blueprint.html (the menu included) resolve to a built file and id; "See a sample report" lands on sample-blueprint.html#report.
- **The look:** no browser here, so no screenshots. Claude's browser pass: local.html top at 390 and 320; its fit list and first two questions at 390; sample-blueprint.html top and report heading at 390 and 320; the menu open at 390.
- **Older asserts updated:** `test_new.py` 1372 (Local's areaServed: the county and nine towns), 2421 (NAV_WANT: no Sonoma County item); `tools/test_board.py` 300 (six moved stubs, was five).
- **Josef, by hand:**
  1. On your iPhone, open https://dragomansjourney.com/local.html and read the top of the page, "We're a good fit if" and the first question.
  2. Tap Menu and check Sonoma County is gone.
  3. Open https://dragomansjourney.com/sample-blueprint.html and read it top to bottom.
  4. Open https://dragomansjourney.com/sonoma-county.html and check it lands on Local.
  5. Still owed: Bing Webmaster Tools, then Google Search Console (add and verify dragomansjourney.com, submit https://dragomansjourney.com/sitemap.xml), then Bing Places, Google Business Profile and Apple Business Connect as a service-area business with the home address hidden, each with its website link set to https://dragomansjourney.com/local.html.

---

## T-78 · The site keeps its own dates and counts fresh (FRESH-1) · DONE (build)

**Why:** Josef, Dec 14, 2026, 10:09 PM: "The 44 things and December 8th, two things that got stale really fast. We need to find all the points that do this, and put in place things that will keep it all fresh." Ruled "Yes" 10:13 PM.

**Done when:** Local's count moves with every build-log line; every date, count, status and time word on the site is listed in _build/freshness.json with its source and re-check date; tools/test_fresh.py stops a build on an unlisted one and prints what is due.

**Receipt:** Dec 15, 2026 (Pacific). DONE (build), on branch `trip/T-78`, cut from origin/main `d2daab1`, not on main. No Worker touched or called.

- **Commits:** `417ca6f` T-67 moved word for word to the end of `QUEUE-archive-5.md` (house rule 8; adding T-78 would have passed 120,000 bytes). `0e77b6a` queue item and house rule 9. `5965e28` board.py refreshes Local's count line on every add, remove and build, inside the keep-and-restore guard; test_board cases L1 to L6. `a5e12df` the AI Key's checked line (W1, `_build/aikey.json`). `dc71869` `_build/freshness.json` (73 items), `tools/test_fresh.py`, README and RUNBOOK (section 11, nightly steps). `6822cee` rebuilt pages. Then "T-78 receipt".
- **Build:** RUNBOOK 3a full build (the ten tool scripts, dump.js, build.py, enhance, plain, intent, voice2, final, theme); og.py, test_site.py, run_tests.py and full test_new.py not run. Baseline: the same build of origin/main `d2daab1` in a scratch clone outside the repo. A fresh rebuild after the commits matches every root file byte for byte.
- **Local's count:** 44 on the live page before (stuck since Dec 8's build); 46 after, "46 things shipped since Oct 5", the same as Work's "46 things finished since Oct 5".
- **5a PASS:** against the baseline build, only ai-key.html (W1) and sitemap.xml (work.html's date). Against origin/main's root files: ai-key.html (W1), local.html (the count line, 44 to 46), work.html (its build stamp and data-built date only).
- **5b PASS:** "PASS test_fresh: 18 pages, 73 items (6 live, 16 recheck, 6 event, 45 durable), every stale-prone line listed". `--due` on Dec 15 prints nothing due; the first due items are aikey-checked and aikey-right-now on Jan 7, 2027.
- **5c PASS:** in a scratch copy, `board.py add` moved Local and Work from 46 to 47 together, local.html changed in its count line only, test_fresh passed; `board.py remove` put every file back.
- **5d PASS:** a scratch "right now" line on terms.html failed with `FAIL not listed: terms.html: time "right now" in: ...`; taking "So far I" out of mainframe.html failed with `FAIL listed but gone: mainframe-so-far`; changing terms.json's words without its date failed the terms check.
- **5e PASS:** test_board ALL AS STATED (74 ok), test_queue PASS (under 120,000 bytes), test_launch ALL AS STATED (23 ok). test_holidays has one WRONG, "(f) real, All", the same on a clean origin/main `d2daab1`.
- **5f PASS:** no U+2014, U+2013 or "!" in any added word; the only "!" is the studio.py stamp comment `<!--`. ai-key.html's visible text holds "Checked December 2026 against FTC and FBI warnings." once and no "December 8".
- **The look:** no browser here, so no screenshots. Claude's browser pass: ai-key.html top at 390 and 320; local.html's count line at 390.
- **Older asserts updated:** none (no test held "Last checked December 8" or "44 things").
- **Intent rule:** visible words changed: W1 only, replacing "Last checked December 8, 2026, against FTC and FBI warnings."; Local's count number 44 to 46. Nothing else added or removed.
- **Josef, by hand:**
  1. On your iPhone, open https://dragomansjourney.com/local.html and check the build-log line shows the same number as https://dragomansjourney.com/work.html.
  2. Open https://dragomansjourney.com/ai-key.html and read the checked line under the title.
  3. Nothing else: the nightly job now keeps Local's count fresh and reports what is due; the monthly re-check runs on the 1st.

---

## T-79 · Six sample Blueprints, one per target business, with a picker (SAMPLES-1) · DONE (build)

**Why:** Josef, Dec 15, 2026: a sample Blueprint for each target business ("anyone ... could plop in their category and it would give them something that would somehow ADRESS THEIR REAL PROBLEMS"), built on his MOAT-1 research (2:38 PM "GO"), words approved 3:56 PM.

**Done when:** six sample pages (bakery, plumbing, insurance agency, bookkeeping and tax, winery, vacation rentals) with the approved words and a picker on each; "What it did" rows even at every width; every new claim on freshness.json.

**Receipt:** Dec 15, 2026 (Pacific). DONE (build), on branch `trip/T-79`, cut from origin/main `569d719`, not on main. No Worker touched or called. SAMPLES-1 stopped before its push (its fresh reviewer flagged report lines that didn't say who acted); FINISH-T79 changed those ten lines (words rev 2, approved 4:19 PM) and finished the run.

- **Commits:** `49fcaaa` T-68 moved word for word to `QUEUE-archive-5.md` (house rule 8). `112778f` queue item. `92c3610` six sample Blueprints and the picker (`tools/samples.py`, chrome, enhance, build, final, og lists, freshness.json, five share cards, test_new.py page lists). `b283b63` rebuilt pages. `ff6e5d4` FINISH-T79: ten sample lines name who acted. `dd42f84` FINISH-T79: rebuilt pages. Then "T-79 receipt".
- **Build:** RUNBOOK 3a full build both times; og.py run once in SAMPLES-1 for the five new cards only, not in FINISH-T79. test_site.py, run_tests.py and full test_new.py not run. A fresh rebuild after each pair of commits matches every root file byte for byte.
- **SAMPLES-1 checks (as reported):** 4a PASS (against the baseline build, only the six pages, five share cards, sitemap.xml and llms.txt). 4b PASS (every line of the words file once on its page, 170 checks). 4c PASS (ledes say made up, every card label starts "SAMPLE ·", no she/her, no U+2014/U+2013, no "!"). 4d PASS (picker: seven links in order, aria-current on its own page, every internal link resolves, #report and Local's "See a sample report →" included). 4e PASS (test_fresh, 102 items; `--due` prints nothing). 4f PASS (test_board ALL AS STATED, test_queue PASS, test_launch 23 ok, test_holidays only "(f) real, All", the same on origin/main). 4g PASS from the CSS (picker links at least 48 by 48; no row runs off the side at 320 or 390).
- **FINISH-T79 checks:** 3a PASS (against b283b63's built pages, each page differs only in its own lines: bakery 3, plumbing 1, insurance 2, bookkeeping 1, winery 1, rentals 2; other changed files: samples.py, freshness.json (one item's text), the six pages, their `_build` source copies, QUEUE.md). 3b PASS (rev 2 file, every line once, 170 checks). 3c PASS (no she/her, no U+2014/U+2013, no "!", every card label starts "SAMPLE ·"; bookkeeping's "Caught" number sits on its label's row at 320 and 390; at 320 it is about 5 px wider than its column by the CSS, so it may break after "about" inside the right column). 3d PASS (test_fresh, test_board, test_queue, test_launch; test_holidays only "(f) real, All", as on origin/main).
- **Fresh reviewer:** SAMPLES-1: questions 1, 3 and 4 clean; question 2 quoted lines on all six pages (fixed by the ten lines). FINISH-T79: CLEAN on all six pages for questions 1 to 4. Notes it raised without flagging: each Day 1 "last year" story reads like a real case if seen out of context; the bakery h1 alone leaves out the business; plumbing's "Nothing is filed or sent for you" next to "waits for your yes"; bookkeeping's "every client gets a short list" could read as sent to clients; winery's $4,500 price and quarterly club with a monthly report.
- **The look:** no browser here, so no screenshots. Claude's browser pass: each page's top with the picker and its "What it did" rows and "Next month" line at 390 and 320.
- **Intent rule:** visible words: the approved words file (rev 2) on each page, the picker's heading and seven choices, five titles and descriptions. Removed: the bakery's old v1 lines.
- **Josef, by hand:**
  1. On your iPhone, open https://dragomansjourney.com/sample-blueprint.html and tap through all six choices in "Pick a business like yours".
  2. Read the one closest to the business you'd most like to land first.
- REPLAY-T79 (Dec 16, 2026): the Dec 15 build log commit `397a124` moved main, so the seven T-79 commits were replayed onto it with no conflicts (they touch none of its four files: `_build/shipped.json`, `_build/work.html`, `work.html`, `local.html`). New hashes, in the order above: `caa7015`, `d9cc762`, `704fc8f`, `44f1c1e`, `398658a`, `4f49d25`, `0f2ba77`; the old tip `186247d` is kept as local branch `keep-T79-186247d`. A rebuild matches every root file except two build-date stamps (sitemap lastmod and work.html's built date read Dec 16, not Dec 15); the committed Dec 15 files were kept. Rechecked: words rev 2 (170 checks), 4c/4d (73), the ten lines as built, test_fresh, test_board, test_queue, test_launch; test_holidays only "(f) real, All", as on main.

---

## T-80 · What the AI learns belongs to the client (OWN-1) · DONE (build)

**Why:** Josef, Dec 17, 2026, picked option 1 of the "An AI you own" draft: the tool underneath stays Josef's, and the client owns the memory file and the playbooks it works from. Home and Local's FAQ say so. No "no training" claim, and the security page is not touched.

**THE WORDS (approved Dec 17):**
- Home, "What's yours stays yours.": the line under it gains "including what the AI learns about your business."
- Local FAQ, "Who owns what?": after "The tool underneath is mine, and you can keep using it for good, with or without a plan." add "The playbooks and the memory file it works from are yours too: plain files in your account that any builder can pick up."

**Done when:** both lines show once on their pages, the FAQPage data on Local carries the new sentence, and no other root file changes.

**Receipt:** Dec 17, 2026 (Pacific). DONE (build), on branch `trip/T-80`, cut from `trip/T-79` `64a6dc9` (the newest trip branch), not on main.

- **Sources:** `_build/voice2.py` T80-W1 (Home) and T80-W2 (Local), added at the end as new edits; V6 and T46-2d stay as written. `_build/test_new.py` T-17's V6 line now expects the T-80 words (the change this item asked for).
- **Home wording:** to fit the added phrase, the line reads "Your accounts and your data, including what the AI learns about your business. It's in the contract." (was "Your accounts, your data, and it's in the contract.").
- **Build:** RUNBOOK 3a, full. Compared `_build/out-themed/` against the root: only `index.html`, `local.html`, `sitemap.xml` (lastmod dates only) and `work.html` (build date stamp only) differ. Copied `index.html` and `local.html` only. `og.py` not run (no h1 or description changed).
- **Checks:** script checks only (copy that doesn't move layout): each new sentence once in the visible page, the Local sentence once more in the FAQPage data, no em dash in either. test_fresh and test_queue pass. No look check, browser suite or full test run.
- **Josef by hand:** read the two lines, then say "push it". main moves by fast-forward only; never the Merge button. This branch carries T-79 under it, so "push it" here sends T-79 too.

---

## T-81 · The Voice Checker, measured (VOICE-BENCH-1) · DONE (build)

**Why:** Josef, Dec 17, 2026, after ChatGPT's stress test: "There is so much to learn here, let's learn all of it correctly". The checker is tuned against a bench of real human writing and AI writing, scored on passages it was never tuned on.

**Done when:** test_voice_bench.py passes the score on dev and held-out; the page shows AI marks and clarity marks apart; nothing else on the site changed except what the inventory names.

**Receipt:** Dec 18, 2026 (Pacific). DONE (build), on branch `trip/T-81`, cut from `origin/main` `872e0e8` (the same commit as `trip/T-80`, the newest trip branch), not on main. Held-out passed on its one read.

- **Score** (`python3 tools/test_voice_bench.py`; AI marks per sentence; clarity marks counted, never scored):

  | Set | Baseline (872e0e8) | After tuning, held-out's one read | Final (after the play pass) |
  |---|---|---|---|
  | CLEAN dev (Josef's words; 15 passages, then 36 with the play pass) | 1 of 45 = 0.022 | 1 of 45 = 0.022 | 1 of 86 = 0.012 |
  | CLEAN held (5) | 1 of 10 = 0.100 | 1 of 10 = 0.100 | 1 of 10 = 0.100 |
  | AI dev (ai_dev 20 + chatgpt 4 to 9; 35 with the play pass) | 11 of 26 passages, 19 of 155 = 0.123 | 24 of 26, 117 of 155 = 0.755 | 32 of 35, 131 of 168 = 0.780 |
  | AI held (8) | 5 of 8, 8 of 48 = 0.167 | 8 of 8, 26 of 48 = 0.542 | 8 of 8, 27 of 48 = 0.562 |

  The one CLEAN held mark is the three-in-a-row rule on "each stage of song making, clearly and concisely where people" (there at the baseline too); it sits exactly on the 1-in-10 line. Must catch, all 7 now marked (none at the baseline): chatgpt-9's "committed to ... exceptional ... collaborative, client-centered approach" (i), chatgpt-2's and chatgpt-4's "isn't X. It's Y" pairs (j), chatgpt-7's "don't need X. We need Y" (j), "three priorities: accessibility, accountability, and ..." (f), "Here's what that actually means:" (e), the three "If ..." sentences (m). Must not mark, all 3 now clear (all 3 failed at the baseline): "null value", "That's the stuff I care about fixing.", the swap test on "three weeks ... eleven minutes". Sample: 6 of 7 sentences with an AI mark, 10 AI marks (was 5 of 7, 8). Report only: chatgpt-1 has no AI mark, chatgpt-2 gets j on "Either way, the objective isn't ...", chatgpt-3 gets h on "Better communication. Clearer expectations. Fewer unnecessary meetings."
- **Rules** (all in `_build/tools/voicecheck.py`, each with a "T-81 VOICE-BENCH-1:" comment):
  - e widened: also "Here's what that (actually) means:" and the like (chatgpt-9).
  - i, new: stock brochure phrasing, each narrowed to the use AI reaches for ("committed/dedicated/devoted to" plus what's promised, "exceptional" before a business noun, "outstanding results", a sales adjective before "approach" or "process", "client-centered", "peace of mind", "every step of the way", "passionate about" with a business subject, the email and LinkedIn openers, and the rest in the list). The ai_dev passages that had no mark at all.
  - j, new: "It's not X, it's Y" across two sentences: a "wasn't/isn't" sentence followed by "It's / It was / That's", or "We don't need X." then "We need Y." with the same person and verb (chatgpt-2, -4, -7).
  - k, new: warm-up openers d doesn't read: "Whatever the ...", "No matter the ...", "From X to Y,", "Welcome to X, where", "Discover the", "Experience the".
  - m, new: three statements in a row that open with the same word, counting the start after a colon (chatgpt-9). Questions and plain openers (I, we, the) don't count, so Josef's "What is mindless? What is repetitive?" stays clear.
  - n, new: the frame "There's a difference between X and Y" (chatgpt-8).
  - f (three in a row) aims at nouns too: three items right after a colon that names a count or a set, or two of three items that are one abstract noun each (chatgpt-7, ai_dev-3). "Bread, coffee and the odd pie." stays a plain list.
  - h (three short sentences) skips a run that holds a number, a day or a measure: opening hours and "Most repairs take under an hour." are plain information (play pass).
  - guess skips technical compounds ("null value", "market value", "air quality") and, after the first sentence, a word that points back ("That's the stuff", "this thing") (chatgpt-5, -6).
  - swap counts a number in words or a measure as specific ("three weeks", "eleven minutes", "twice") (chatgpt-4).
  - The new rules sit in their own list (L5), so `board_guard.py` reads rules a to e and the guess line exactly as before.
- **Page words** (in Josef's voice, for his approval; nothing removed):
  - Added, under the results: a second, quieter list headed "4 sentences make the reader guess" (or "1 sentence makes the reader guess"). Reader: someone whose text leans on vague words. Job: shows the clarity marks apart from the AI marks, since they aren't AI.
  - Added heading "Nothing reads as AI." Reader: someone whose text has only clarity marks. Job: says the AI check came back clear before the clarity list.
  - Added card lines: i '"{hit}" is stock brochure wording AI reaches for.' / "Say what you actually do, the way you'd say it to a customer."; j '"It's not this, it's that" is the most copied shape in AI writing, even split across two sentences.' / "Say the second half on its own."; m "Three sentences in a row that start the same way read like a speech." / "Say it once, in one sentence."; n '"{hit}" frames a point instead of making it.' / "Say which side you stand on." k reuses d's two lines. Reader: the visitor reading that card. Job: why the mark, and what to do.
  - Changed, same words: the results heading ("6 of 7 sentences have marks") now counts sentences with an AI mark only; an AI card highlights its AI marks only.
- **Files:** `_build/tools/voicecheck.py`, `_build/voicecheck.html`, `voicecheck.html` (copied from `_build/out-themed/`), new `_build/tools/voice_bench.json` and `_build/tools/test_voice_bench.py`, `_build/tools/test_board.py` (the sample check now allows T-81's added marks: every old mark is still there, in order), `_build/test_new.py` (T-35's sample marks for sentences 1 and 5; the card order, stale since T-48, now the text's order; card 1's highlights and lines; new checks for the clarity list and the page's new words), `_build/README.md` (one sentence on the bench), this file.
- **Checks:** test_voice_bench PASSES (dev and held-out). test_board ALL AS STATED (74). test_fresh PASS. test_queue PASS. Board guard: rules a to e and guess over all 48 `shipped.json` lines, 0 newly marked. Build: RUNBOOK 3a full; `_build/out-themed/` against the root: only `voicecheck.html` and `sitemap.xml` (lastmod dates only) differ; copied `voicecheck.html` only; `og.py` not run (h1 and description unchanged). A baseline build from `872e0e8` against this one: only `voicecheck.html` differs. Browser pass with the real web fonts at 390 and 320 (fresh context each): chatgpt-9 shows 2 AI cards and 2 clarity cards, C141 shows "Nothing jumped out.", no sideways scroll, every control 48 px or taller, axe 0 violations. test_new's T-35 section stops early at the baseline (its un35 checks are stale), so its updated voice checker asserts were run from a standalone Playwright script: all pass.
- **Looked at** (390 and 320): chatgpt-9 reads as two red-edged AI cards, then a grey-edged "2 sentences make the reader guess" list, then the closing line; nothing floats, overlaps or is cut off; each highlight sits on the words its line names. C141 reads as the plain "Nothing jumped out." result. A clarity-only text reads "Nothing reads as AI." then one grey card. Screenshots: project files `voice-bench-1/shots/final-voicecheck-{chatgpt-9,C141,sample,claritonly}-{390,320}.png`.
- **Play pass** (a fresh reviewer): beat it with 8 brochure rewords and falsely marked 4 plain passages. Fixed where the bench agreed: "devoted to", "outstanding/remarkable/first-rate results", "cooperative, customer-oriented process", "hand in hand", "your success is our success", "true partners", "never an afterthought", "the people we serve"; "Exceptional weather" and "I'm passionate about old Volvos" no longer marked; hours and a phone repair list no longer read as a slogan. Its 21 plain and 9 AI passages joined the dev sets (names swapped for plain words). Still beats it: "Great results come from working together, and that is how we do business.", and misspellings ("commited", "excepshional"). Still confusing to a skimmer: two all-clear lines, whether a "guess" counts as a mark, a run card counting as one sentence, a sentence shown in both lists.
- **Live pages, report only:** two lines gain an AI mark: index.html's hero line (three in a row on "banking, insurance and government", a false mark) and work.html's shirt name "I'm Delightful".
- **Completion table:**

  | Row | Answer | File or reason |
  |---|---|---|
  | 1 voicecheck.py | TOUCH | `_build/tools/voicecheck.py` |
  | 2 voicecheck.html x2 | TOUCH | `_build/voicecheck.html`, `voicecheck.html` (rebuilt) |
  | 3 board_guard.py | NOT APPLICABLE | unchanged; it still parses a to e and guess; 0 newly marked lines |
  | 4 test_board.py | TOUCH | the sample check updated; passes |
  | 5 test_new.py | TOUCH | T-35's voice checker asserts updated and listed above |
  | 6 README voice checker paragraph | TOUCH | `_build/README.md`, one sentence on the bench |
  | 7 page lead and meta description | NOT APPLICABLE | still true: it marks the sentences that give it away and says what to put there |
  | 8 work.json card, llms.txt | NOT APPLICABLE | still true |
  | 9 work.html Nov 21 line | NOT APPLICABLE | a dated history line |
  | 10 the sample | NOT APPLICABLE | kept as is; scored in the bench (6 of 7) |
  | 11 og/voicecheck.png | NOT APPLICABLE | h1 and description unchanged |
  | 12 private tells.py | LATER | Claude syncs the private harness tells.py |
  | 13 new: voice_bench.json, test_voice_bench.py | TOUCH | `_build/tools/` |
  | 14 new: menu and "More free tools" links (chrome.py, every page) | NOT APPLICABLE | name and address unchanged |
  | 15 new: enhance.py, build.py, final.py, og.py, RUNBOOK lists | NOT APPLICABLE | the page's name and place unchanged |
  | 16 new: review/H-01 voicecheck scripts | NOT APPLICABLE | dated review record |
  | 17 new: t35_undo.json, t46_undo.json | NOT APPLICABLE | past jobs' undo data |
  | 18 new: shipped.json lines | NOT APPLICABLE | dated history; guard shows 0 newly marked |
  | 19 new: sitemap.xml | NOT APPLICABLE | lastmod dates only, not copied |
- **LATER:** Claude syncs the private harness tells.py.
- **Josef by hand:** read the page words above, then say "push it". main moves by fast-forward only.
- **Rule 8:** this receipt took QUEUE.md past 120,000 bytes, so T-69 and T-70, the oldest finished items with no open gate, moved word for word to the end of `QUEUE-archive-5.md` and its Archive line.

---

## T-82 · Five more problems on each sample Blueprint, and the bakery and menu lines (SAMPLES-2) · DONE (build)

**Why:** Josef, Dec 17, 2026, 1:49 PM: five more problems per sample business ("reinforce the idea that ALL issues that can be solved by me will be"), and the Feature Complete Rule ("the menu still says bakery"). Words checked by BUGHUNT-SAMPLES-1 and approved 10:31 PM.

**Done when:** each of the six sample pages shows "What else goes on the list" with its five lines between the plan and the example report; the menu says "See one for a business like yours" on every page; the bakery's h1, title, share tags, llms.txt line and share card name the bakery; every new claim is on freshness.json.

**Receipt:** Dec 17, 2026, 10:46 to 11:00 PM (Pacific). DONE (build), on branch `trip/T-82`, cut from origin/main `048980e` (the Dec 17 build log on top of T-81), not on main. No Worker touched or called. The run ended after 9:00 PM Pacific: if main moves before "push it", the branch needs a replay.

- **Commits:** `5435551` T-71 and T-72 moved word for word to `QUEUE-archive-5.md` (house rule 8). `2f6ee78` queue item. `47d0986` sources (`tools/samples.py`: `LEAD`, `more()`, `.more` CSS, five lines per sample, bakery title and h1; `tools/chrome.py` NAV_GROUPS line; `freshness.json` 8 durable items). `99c5662` rebuilt pages (17 menu pages, the six samples and their `_build` copies, llms.txt, sitemap.xml, the bakery's share card in `og/` and `_build/assets/og/`). Then "T-82 receipt".
- **Words:** from the vault's `samples-more-words-v2-2026-12-18.md` (Status: APPROVED, Dec 17, 10:31 PM), every line exactly, straight apostrophes. Nothing else from the vault came in.
- **Build:** RUNBOOK 3a full build; `og.py out` once, then every card but `sample-blueprint.png` put back to origin/main's bytes (briefing, call, mainframe, start, terms, voicecheck, work), then a full rebuild. test_site.py, run_tests.py and full test_new.py not run. A fresh rebuild after the commits matches every root file byte for byte except sitemap.xml's lastmod (Dec 18, not Dec 17: build.py reads the commit dates in UTC; the committed Pacific date was kept, as in REPLAY-T79).
- **4a PASS:** against a baseline build of origin/main, 26 of 86 files differ: the six sample pages; 17 menu pages (404, ai-key, briefing, call, captions, checkup, comp3, index, local, mainframe, receipt, scaler, shotlist, start, terms, voicecheck, work), each with one menu spot and no other difference (the old spot is "made-up" inside a no-wrap span); llms.txt (the bakery's line only); og/sample-blueprint.png; sitemap.xml (lastmod only). No menu: the six old-address stubs (case-reels, sample-report, sonoma-county, studio, studio-birdleague, studio-deepcuts), unchanged. work.html's stamp did not move. freshness.json is not in the build output; it changed in the source commit.
- **4b PASS:** on each of the six pages the section's visible text is the heading, the lead and that business's five lines, in order, each once on the page (102 checks with 4c and 4d). Bakery: one h1 "A sample Blueprint for a bakery"; title "Sample Blueprint: bakery · Dragoman's Journey"; og:title matches; the page has no twitter:title; llms.txt line starts "- [Sample Blueprint: bakery · Dragoman's Journey]". "made-up bakery" is left only on the bakery page (kicker, meta description, og:description) and in llms.txt (its description).
- **4c PASS:** on all six, the new section comes right after "The plan" (Day 14) and right before `#report`. The bakery's `#report` is there; Local's "See a sample report →" links `sample-blueprint.html#report`.
- **4d PASS:** no U+2014 or U+2013, no "!", no she or her; each page has four card labels, all start "SAMPLE ·"; the new section has none.
- **4e PASS:** test_fresh, 23 pages, 110 items; `--due` prints nothing.
- **4f PASS:** test_board ALL AS STATED; test_queue PASS (109,737 bytes); test_launch 23 ok; test_holidays only "(f) real, All", the same on origin/main.
- **4g PASS:** axe-core 4.14.1 (WCAG 2 A/AA and best practice) at 390 on sample-blueprint.html and sample-blueprint-insurance.html: no violations, baseline and new.
- **Looked at** (Playwright Chromium, outside fonts blocked so fallback faces): the new section on the insurance and bakery pages, the bakery's top and the open menu's sample item, each at 390 and 320. Lines in full width, a rule between each, nothing cut off or overlapping; the menu item reads "A sample Blueprint / See one for a business like yours" on one tap target. At 320 these pages scroll 3 px sideways on the baseline too (an element outside the new section), not from this change.
- **Intent rule:** added on each sample page, for an owner reading what else Josef would take on: the heading, the lead and five lines (the approved file). Changed: the menu's second line, the bakery's h1 and title. Removed: "See one for a made-up bakery", the old h1 "A sample Blueprint" and title "Sample Blueprint".
- **Josef, by hand:**
  1. On your iPhone, open any page's Menu and read the "A sample Blueprint" line.
  2. Open https://dragomansjourney.com/sample-blueprint.html and check the headline names the bakery.
  3. Tap the sample closest to the business you'd most like to land first and read "What else goes on the list".

---

## T-83 · The Recipe Scaler, Busywork Receipt and Reel Shot List speak to the six target businesses (RETARGET-1) · DONE (build)

**Why:** Josef, Dec 16, 2026, 10:10 AM: the free tools must be "obviously not pointed at kids"; they speak to the six target businesses, and the program they came from appears only on Work. Words approved Dec 16 (10:13 AM) and Dec 18 (10:23 AM).

**Done when:** the Scaler, the Receipt and the Shot List carry exactly the approved words; the Shot List has ten types; the Scaler's description and llms.txt line are new; every feature still works.

**Receipt:** Dec 18, 2026, 10:30 to 10:45 AM (Pacific). DONE (build), on branch `trip/T-83`, cut from origin/main `047ea72` (T-82), not on main. No Worker touched or called. Run in a Claude Code cloud session standing in for Duet.

- **Commits:** `d834ade` T-75 and T-76 moved word for word to `QUEUE-archive-5.md` (house rule 8). `b121743` queue item. `1492a78` sources (`tools/scaler.py`, `tools/receipt.py`, `tools/shotlist.py`, `tools/chrome.py` optional `cta_href2`/`cta_btn2`, `test_new.py` older asserts). `44a06c7` rebuilt pages (scaler, receipt, shotlist at the root and in `_build`, llms.txt, sitemap.xml). `d079c39` the second closing link gets line-height 1.25 so its words sit inside the 56 px box at 320 (found in the look). Then "T-83 receipt".
- **Words:** from the vault's `retarget-words-2026-12-16.md` (Approved Dec 16, 10:13 AM) and `shotlist-types-words-2026-12-18.md` (APPROVED Dec 18, 10:23 AM, its "Also in RETARGET-1" section included), every line exactly, straight apostrophes. Nothing else from the vault came in.
- **Build:** RUNBOOK 3a full build into clean `out/` and `out-themed/` (a second build over a used `out/` stops in final.py on the stub pages; the old folders were moved aside). og.py not run. sitemap.xml: the three tools' lastmod set to 2026-12-18 by hand, the rest kept at 2026-12-17 (build.py reads commit dates in UTC; as in T-82).
- **4a PASS:** against a baseline build of origin/main, out/ and out-themed/ differ only in scaler.html, receipt.html, shotlist.html and llms.txt (the Scaler line only). Every other built file is byte for byte the same, so pages without `cta_href2` are unchanged. work.html's stamp did not move. freshness.json unchanged (test_fresh found no new item).
- **4b PASS:** every New cell of the Scaler table once on scaler.html and no Now cell; the new description in name="description" and og:description (no page on the site has twitter:description; twitter:card reads og); the Receipt's fifteen presets in the planned order; the Shot List source carries the thirty clips, twelve spots and three labels word for word and the nonprofit's two edits. Word hits left: "kids" only as the Scaler's input id in markup and script (not visible); "Volunteer or participant hands" and "Staff or volunteers" in the nonprofit type, kept.
- **4c PASS** (node, no browser): the built formula gives serves 8, full 2, half 20 = 12 portions, ×1.5, same on origin/main's formula; the three new presets carry 60/week connect, 45/week draft, 45/week draft (50, 38, 38 hr a year); winery, rental and office each have ten clips, every spot letter one of its four, captions read "This is the wine/stay/work." Also seen in a browser: ×1.5, flour 2 cups to 3 cups.
- **4d PASS:** no U+2014, U+2013, "!" or emoji added on the three pages (counts equal to the baseline).
- **4e PASS:** test_fresh, 23 pages, 110 items; `--due` prints nothing.
- **4f PASS:** test_board ALL AS STATED; test_queue PASS; test_launch 23 ok; test_holidays only "(f) real, All", the same on origin/main.
- **4g PASS:** axe-core 4.14.1 (WCAG 2.1 A/AA and best practice) at 390 on the three pages: no violations, baseline and new.
- **4h:** fresh reviewer (new subagent, new browser context) ran at 390. No finding the approved words could fix; its findings are in the report for Josef.
- **Looked at** (Playwright Chromium, real web fonts loaded: Barlow, Barlow Semi Condensed, JetBrains Mono), 390 and 320: the Scaler's input panel (three labels side by side, each two lines over its box), its closing band (orange call button, then the outlined bakery link under it), the Receipt's fifteen chips, the Shot List's ten type chips and Vacation rental home's four stops and ten clips. No sideways scroll, nothing cut off or overlapping after the line-height fix.
- **Older asserts updated:** `test_new.py` 1214 (keep-human chip `data-p` 11 to 14), 1225 to 1228 (default ×1.5, flour 3 cups, baking powder 1 1/2 tbsp, kids 60 for batches), 1990 and 1991 (N15). Not run.
- **Josef, by hand:**
  1. On your iPhone, open https://dragomansjourney.com/scaler.html and read it as a baker would.
  2. Open https://dragomansjourney.com/shotlist.html, tap "Vacation rental home" and read the ten shots.
  3. Open https://dragomansjourney.com/receipt.html and check the three new chores are there.

---
