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

