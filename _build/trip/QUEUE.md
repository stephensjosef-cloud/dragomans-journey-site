# Build queue: dragomansjourney.com

Josef fires one item at a time and checks the result later. Every item below is complete: no question should need asking. If one does, stop and write the question in the item's receipt instead of guessing.

## How to run an item (the same every time)

Start a Claude Code session on the web on repo `stephensjosef-cloud/dragomans-journey-site`, branch `main`, and paste the block in `_build/trip/RUN.md`. That's it. Claude Code picks the next READY item.

## House rules for every item

1. **Never push to `main`.** `main` is the live site (GitHub Pages). Each item commits to its own branch `trip/T-0N`, cut from the `trip/` branch on origin with the most recent commit date (or `main` if there is none), so the branches stack in a line and the newest one holds everything. Going live is Josef saying "push it" to Claude in chat.
2. **Use the pipeline.** Edit `_build/` sources (templates, `enhance.py`, `build.py`, `_build/tools/*.py`), never only the root files. Rebuild with the 6 steps in `_build/README.md`, copy `out/*` to the repo root, and confirm with `cmp` that pages you didn't mean to touch are byte-for-byte unchanged.
3. **Test.** Serve `out/` on port 8765 and run `python3 _build/test_new.py http://localhost:8765/ /tmp/shots`. If Chromium isn't at `/opt/pw-browsers`, run a copy with `exe = None` and `p.chromium.launch()`; never edit the test's expectations to make a failure pass, only to describe a change the item asked for. Add checks for anything new.
4. **Look.** Screenshot every page you changed at 390 and 1440 wide and open the screenshots. No sideways scroll at 390.
5. **Words.** No em dashes. Plain words, short sentences. Every word on a page is there for a specific reader (the intent rule, `Claude outputs/2026-10-28-intent-audit-dragomans-journey.md` in the vault). The nonprofit client is never named: say "a Sonoma County children's nonprofit".
6. **Nothing leaves the visitor's device** in any tool unless the visitor presses a button that says so.
7. **Receipt.** When done, fill in the item's Receipt section in this file (commit, branch, test count, screenshots looked at, anything Josef must do by hand, in numbered exact steps), change its status to DONE, and commit that too.
8. **Size.** This file stays under 120,000 bytes (`_build/tools/test_queue.py` checks). When a job's receipt would take it over, the job moves the oldest finished items that have no open gate, word for word, to the end of the newest `QUEUE-archive-N.md` (a new part past 150,000 bytes, with the same two-line header) and adds them to the Archive section. Never move an item with GATED in its heading.
9. **Freshness (T-78).** A new date, count, status or time word goes on a page only with an item in `_build/freshness.json`; `_build/tools/test_fresh.py` stops the build otherwise.

## Archive

- `QUEUE-archive-1.md`: T-01, T-02, T-11, T-08, T-09, T-16, T-17, T-18, T-19, T-20, T-21
- `QUEUE-archive-2.md`: T-22, T-23, T-24, T-25, T-26, T-27, T-29, T-30, T-31, T-32, T-33, T-34
- `QUEUE-archive-3.md`: T-35, T-36, T-37, T-38, T-39, T-40, T-41, T-42, T-43, T-44, T-45, T-52, T-51
- `QUEUE-archive-4.md`: T-50, T-49, T-48, T-47, T-46, T-53, T-54, T-55, T-56, T-57, T-58, T-59, T-60, T-61, T-62, T-63, T-64
- `QUEUE-archive-5.md`: T-65, T-66, T-67, T-68, T-70, T-69, T-71, T-72, T-76, T-75, T-77, T-78

---

## T-12 · Count visits · DONE (build), GATED (token)

**Why:** the site has no visit counter. Nobody can tell whether a post or a text sent anyone to it, or which free tool gets used.

**Build:**
1. Read Cloudflare's current docs first, not memory: start at `https://developers.cloudflare.com/web-analytics/get-started/`, its "Data origin and collection" page, `https://developers.cloudflare.com/speed/observatory/rum-beacon/` and `https://www.cloudflare.com/web-analytics/` (the last two are where cookies are covered). In the receipt, write what the beacon sends and whether it sets cookies, with the page each fact came from.
2. In `_build/final.py` add `CF_BEACON_TOKEN = ""` at the top. While it is empty, nothing is added anywhere. When it is set, add Cloudflare's Web Analytics snippet, in the exact form the docs give, just before `</body>` on every `.html` page in the output folder except `comp3.html` (see step 3). The visit counter sends nothing a visitor types, so it is allowed under house rule 6.
3. Keep the tools' promise true. The tool pages say "Nothing you type here leaves this page." Cloudflare's docs don't say whether the beacon sends the part of an address after the `#`, so treat it as sent. Three pages carry visitor text there. `receipt.html` hands text to `start.html` (`never=`), and the quiz on `local.html` hands the typed business name to `start.html` (`org=`): make `start.html` read its hash and then clear it from the address bar with `history.replaceState`, before the beacon script runs. Update the existing check in `test_new.py` that expects `start.html#` in the address, and add a test that the hash is gone after load and the form is still prefilled. `comp3.html` keeps pasted bytes in its own hash on purpose (that is its share link), so it gets no beacon at all.
4. Words, only when the token is set and only if the docs confirm no cookies: at the end of the `local.html` FAQ answer to "What do you do with our data?", add exactly: "This site counts page visits with Cloudflare Web Analytics, which uses no cookies." Make that edit in `final.py` before the T-11 block is built, so the `FAQPage` data carries the same sentence. If the docs don't confirm it, add no sentence and write the question in the receipt.
5. Tests: with the token empty, no page has the beacon or the new sentence. In a temp copy with a made-up token, every page except `comp3.html` has exactly one beacon, `comp3.html` has none, and `local.html` has the sentence once.

**Gate for the token:** Josef gets it from the Cloudflare dashboard (Web Analytics, add the site `dragomansjourney.com`, then copy the JS snippet) and pastes the snippet to Claude in chat. Write the exact numbered steps in the receipt from the docs as they read today. The token is public by design (it sits in every page's source), so it can live in this repository. Then Claude sets `CF_BEACON_TOKEN`, rebuilds, and Josef says "push it".

**Receipt:**
- **Branch:** `trip/T-12`, cut from `origin/trip/T-11` (the `trip/` branch with the newest commit). Work and receipt in one commit. Nothing pushed to `main`. Build part only; the token is still gated.
- **What the docs say (read Nov 11, 2026):**
  - *What the beacon sends:* `pageloadId`, `referrer`, `startTime`, `memory`, `timings`, `timingV2`, `firstPaint`, `firstContentfulPaint`, `FCP`, `LCP`, `CLS`, `TTFB`, `INP` and `landingPath` (the landing page URL). It's performance data from the browser's own timing APIs. The IP address arrives with the request; Cloudflare says it discards it at the nearest data center and does not store it in its databases or logs. Source: `developers.cloudflare.com/speed/observatory/rum-beacon/` (field table and "Data processing").
  - *Where it goes:* `cloudflareinsights.com/cdn-cgi/rum` for a manual snippet, or the site's own `/cdn-cgi/rum` when Cloudflare injects it. It sends only timing metrics and doesn't track people across sites. Source: `developers.cloudflare.com/web-analytics/data-metrics/data-origin-and-collection/` and `developers.cloudflare.com/web-analytics/faq/`.
  - *Query strings:* "do not log query strings". Source: the FAQ page. *The part after `#`:* none of the four pages mentions it, and `landingPath` is a full URL, so it's treated as sent (step 3).
  - *Cookies:* none. The beacon "does not store any data in the browser or access any storage data, such as cookies, localStorage, sessionStorage" (`developers.cloudflare.com/speed/observatory/rum-beacon/`), and Web Analytics "does not use any client-side state, such as cookies or localStorage" (`www.cloudflare.com/web-analytics/`). That confirms it, so step 4's sentence is built (it shows only once the token is set).
  - *Snippet form:* the FAQ page gives `<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{"token": "$SITE_TOKEN"}'></script>`, and says a manual embed must add `type="module"` itself. `final.py` uses exactly that, with the docs' line breaks.
- **What's built:**
  - `final.py`: `CF_BEACON_TOKEN = ""` at the top. Empty means nothing is added: a rebuild matches the old build byte for byte except `start.html`. When it's set, the FAQ sentence goes in first, then the T-11 block is built (so the `FAQPage` data carries the sentence too), then the beacon goes just before `</body>` on every `.html` in the output (`404.html` included) except `comp3.html`. If the token isn't plain letters and digits (for example the whole snippet pasted in), if a page already has a beacon, or if the FAQ answer can't be found, the build stops and says why.
  - `start.html`: after the form reads its `#`, it clears the `#` with `history.replaceState`. The address bar then shows only `start.html`, and the form stays filled. The beacon is a module script, so it runs after this. This covers the quiz on `local.html` (`org=`) and the receipt (`never=`).
  - `_build/README.md`: step 6b and the settings line describe the token.
- **Pipeline:** the unchanged pipeline rebuilt every root file byte for byte first. After the change, `cmp` shows only `start.html` differs (3 added lines in its script). The other 33 files, `og/` included, are unchanged. A temp copy built with a made-up token adds exactly one beacon to each of 13 pages, none to `comp3.html`, and the sentence once in the `local.html` FAQ.
- **Tests:** `test_new.py` **341/341 passed** (64 new: no beacon and no sentence on any of the 14 pages while the token is empty; a full rebuild in a temp copy with a made-up token gives every page except `comp3.html` exactly one beacon, in the docs' form, just before `</body>`; `comp3.html` gets none; the sentence appears once on the page, ends the data answer, and is also in the `FAQPage` data; no other page has it; the quiz and the receipt hand-offs land on `start.html` with no `#`, and the form keeps the business name, the receipt text and the pick). The existing check that expected `start.html#` in the address now expects no `#`. Against the old build, the two hand-off checks fail as they should (339/341). Run on Windows as a copy with `exe = None` and `p.chromium.launch()`, with Playwright 1.65 in a scratch virtual environment, per house rule 3.
- **Looked at:** `start.html` arriving from the receipt link, at 390 and 1440: address cleared, receipt text and pick still in the form, no sideways scroll. The `local.html` FAQ answer with the sentence, from the made-up-token build, at 390 and 1440: it reads as the answer's last sentence and fits.
- **Josef, by hand (the token gate):**
  1. Open the Cloudflare dashboard and go to **Web Analytics**.
  2. Select **Add a site**.
  3. If a box says **Set up hostname**, type `dragomansjourney.com`, select the message box that appears to choose it, and select **Done**. If you get a drop-down of hostnames instead (Cloudflare proxies the site), pick `dragomansjourney.com` and select **Done**. Then open **Manage site** and choose **Enable with JS Snippet installation**, so Cloudflare doesn't add a second beacon of its own.
  4. In **Manage site**, copy the JS snippet.
  5. Paste the snippet to Claude in chat. Claude puts the token into `CF_BEACON_TOKEN` in `_build/final.py`, rebuilds, tests, and commits.
  6. Say "push it" to Claude in chat. That merges this into `main` and the site goes live with the counter.
  7. A day later, open **Web Analytics** in Cloudflare and check that visits show up for `dragomansjourney.com`.
- **Worth knowing:** until the token is set, the only live change is that `start.html` tidies its own address. It's safe to push on its own.

---

## T-14 · One new line on the Mainframe page · GATED (skipped by Josef, Nov 11)

**Why:** in October 2026 OpenAI reported a model passing 97.9% of its own COBOL migration test, and did not publish the test cases. That is this page's argument with a fresh number: translating is no longer the hard part, and a score nobody can inspect is not proof about your programs.

**Build:**
1. Check the source before writing a word. Open OpenAI's own post, "Advancing coding in low-resource programming languages" (`https://openai.com/index/low-resource-programming-languages/`). Confirm three things there: the 97.9% figure and what it measures; that the COBOL test cases are not published; and OpenAI's own statement that production use still needs expert review and testing. A news article is not good enough. If the post can't be opened from this session, set this item's status to BLOCKED (question) and write in the receipt: "Josef: paste the text of OpenAI's post to Claude in chat." If any of the three reads differently, do the same and write what you found.
2. In the first section of `mainframe.html`, right after the sentence "Turning COBOL into Java stopped being the hard part.", add: "In October 2026, OpenAI reported one of its models passing 97.9% of its own COBOL migration test.<sup style="font-size: 11px; color: #A93F17">3</sup> The test cases aren't public, and OpenAI says real use still needs expert review." Change the wording only as far as the source requires, and say in the receipt what you changed and why.
3. Make the edit in `_build/final.py`, after `intent.py` has run. Do not touch `intent.py`: it renumbers the page's notes with exact matches, and a note added earlier in the pipeline breaks it. The finished page has six notes (sup numbers 1, 2, 3, 3, 4, 5, 6 in reading order) and a six-item Notes list. The new note is number 3. Renumber the existing sups in this order so nothing collides: 6 to 7, 5 to 6, 4 to 5, then both 3s to 4. Add the new source as the third item in the Notes list, in the same format as the others, linking OpenAI's post with its date. If T-11 is not built yet, create `final.py` as T-11 step 1 describes.
4. The stats band keeps its three numbers.
5. Tests: the sentence appears once; the sup numbers in reading order are 1, 2, 3, 4, 4, 5, 6, 7; the Notes list has seven items and the third links to `openai.com`; no long dash. Look at the section and the Notes list at 390 and 1440.

**Receipt:**
- Skipped on Josef's word, Nov 11. Nothing was built.

---

## T-10 · Real join lists · DONE (build), GATED (deploy)

**Why:** the lists have to work without Josef touching them.

**Build:**
1. Add a `list` form to `_build/worker/intake.js` (keep everything else byte-for-byte): fields `email` (required), `name` (optional), `list` (required, one of `birdleague`, `deepcuts`, `album`, `spots-feb`). Subject `List: <list> · <email>`. Same honeypot and 2.5-second minimum as the other forms. Write the deployable single file next to it as `intake.deployed.js` (same format as now).
2. The join boxes from T-08 and T-09 post to the Worker the same way `start.html` does (copy its fetch, honeypot and timing code), show "You're on the list" on success, and fall back to the mailto if the send fails.
3. Counting needs no database: Claude in chat counts the `List:` emails in Josef's Gmail when it next updates the site, writes the numbers into `studio.json`, and rebuilds. Note that in the receipt.
4. Tests: the form posts the right fields (intercept the request in Playwright, don't send); success and failure states both render.

**Gate for deploy:** Josef pastes the new `intake.deployed.js` over the old one in the Cloudflare dashboard (Workers and Pages, `dj-intake`, Edit code, paste, Deploy). Exact numbered steps go in the receipt. Until then the mailto fallback works, so nothing is broken in the meantime.

**Receipt:**
- **Branch:** `trip/T-10`, cut from `origin/trip/T-09` (the `trip/` branch with the newest commit). First commit `79f9d59` is the two word fixes approved Nov 11 (noted in T-09's receipt); the T-10 work and this receipt are in the commit after it. Nothing pushed to `main`. Build part only; the Worker deploy is still gated.
- **The Worker (step 1):** `worker/intake.js` gets a `list` form: `email` and `list` required, `name` optional, `list` must be one of `birdleague`, `deepcuts`, `album`, `spots-feb` (anything else gets a 400). Subject `List: <list> · <email>`, for example "List: deepcuts · fan@example.com". Same origins, honeypot and 2.5-second minimum as the other forms; the email body lists List, Email and Name, and Reply-To is the visitor. The rest of the file is unchanged except the subject line, which now picks the list subject for this one form. `worker/intake.deployed.js` has the same three changes in its one-line format; everything else in it is byte for byte the same.
- **Worker check:** new `worker/test_intake.mjs` (`node test_intake.mjs`, no network, no Cloudflare) runs both files side by side with a stand-in email binding: 34/34 pass. Both files give the same answer and the same email for every case, the four old forms (blueprint, briefing, call, drop-in) send exactly what they sent before, and against the old Worker the list cases fail as they should (20/34).
- **The join boxes (step 2):** every join button on `studio.html` (Bird League and Deepcuts cards) and on both product pages is now a small form, written by `tools/studio.py`: an "Email" field (the word `start.html` uses), the list's own button, and the same off-screen "Website" honeypot as `start.html`. Pressing the button posts `{form: "list", fields: {email, list}, website, ms}` to the same Worker address as `start.html`, with its fetch and timing code. When the Worker says ok, the field and button give way to "You're on the list". When it says no or can't be reached, the box opens the same mailto as before (`List: <product name>`) and stays ready to try again. That mailto is also the form's own action, so it works with scripts off. An empty or broken email is stopped by the browser's own check, so no new words. Today the live Worker doesn't know the `list` form, so every press ends in the mailto, as before, until the deploy below.
- **Choices the item left open (no new words):** the boxes ask for email only, no name, as T-09 step 2 describes the box ("email field + the list's button"); the Worker still takes a name if a later form sends one. The button shows "Sending…" while it waits, as on `start.html`.
- **Counting (step 3):** no database. When Claude next updates the site, it counts the `List:` emails in Josef's Gmail and writes the numbers into each list's `count` in `studio.json`, then rebuilds (counts show at 10 or more). Count both kinds of subject: "List: <list> · <email>" from the Worker, and "List: <product name>" from the mailto (before the deploy, or when a send fails). Count each email address once per list.
- **Pipeline:** the pipeline rebuilt every root file byte for byte first (after the word fixes). After the change, `cmp` shows only `studio.html`, `studio-birdleague.html` and `studio-deepcuts.html` differ: the join box markup, its CSS and the join script. Every other root file, `og/` included, is unchanged. No headline or description changed, so no share card was redrawn.
- **Tests:** `test_new.py` **568/568 passed** (57 new, plus the T-08 and T-09 join checks rewritten to describe the form instead of the old link). New: `node test_intake.mjs` passes from inside the run; the Worker's four lists are the item's four and every Studio list is one of them; the join boxes post to the same Worker address as `start.html`; on the Studio cards and both product pages, with the Worker intercepted in Playwright (nothing sent): the field is required, type email, labeled; the honeypot is off screen; an empty email sends nothing; a real one posts `form=list` with the trimmed email, the right list, an empty honeypot and at least 2.5 seconds; success says "You're on the list" in a status line, hides the field and button and opens no mailto; an error answer and a dropped connection each open the box's mailto once and leave the box ready; no sideways scroll at 390 and 1440. Against the pages from before this item, the run stops at the first join box (there's no form to press), as it should. Run on Windows as a copy with `exe = None` and `p.chromium.launch()`, Playwright 1.65, per house rule 3. `test_site.py` not run.
- **Looked at:** both product pages at 390 and 1440, the Studio cards at 390 and 1440, the success state at both widths, and the failure state at 390. Nothing overflows.
- **Josef, by hand (the deploy gate):**
  1. On this branch, open `_build/worker/intake.deployed.js` and copy all of it (it's one line).
  2. Open the Cloudflare dashboard and go to **Workers & Pages**.
  3. Select the Worker **dj-intake**.
  4. Select **Edit code**.
  5. Select all the code in the editor, delete it, and paste the copied file in its place.
  6. Select **Deploy**, and confirm if it asks.
  7. Say "push it" to Claude in chat. That merges this into `main` and the site goes live with the new join boxes. (The order doesn't matter: before the deploy the boxes fall back to the mailto, as today.)
  8. Once both are done, open https://dragomansjourney.com/studio-deepcuts.html on your phone, type your own email, and press **Join the beta**. It should say "You're on the list", and Gmail should get "List: deepcuts · <your email>". If it opened your mail app instead, the deploy didn't take: tell Claude.

---

## T-03 · Five Santa Rosa spots counter · GATED

**Gate:** Josef has said in chat that Monday's emails went out (the contact rule). Claude marks this READY when he does. Do not start it while it says GATED.

**Why:** the push ruled Nov 3: five Blueprint spots for Santa Rosa businesses and nonprofits, Nov 9 to Jan 31. The count is real and each filled spot is a post.

**Build:**
1. `_build/spots.json`: `{"total": 5, "taken": 0, "ends": "2026-01-31", "city": "Santa Rosa"}`. This is the only thing Josef ever edits to change the count.
2. `enhance.py` reads it and adds a slim band under the header on `index.html`, `local.html`, `work.html` and `start.html`: "5 Blueprint spots for Santa Rosa, through January. 5 open." with "Start a Blueprint →" (on start.html, no link). Five small squares, filled for taken. When `taken` equals `total`: "All 5 Santa Rosa spots are taken. Join the list for February." linking to `call.html`.
3. After Jan 31 the band doesn't render (build-time date check, America/Los_Angeles).
4. Tests: band present on the 4 pages with the right numbers; set taken to 5 in a temp copy and check the full message; set the date past and check it's gone.
5. Receipt includes exact steps for changing the count later (edit one number, ask Claude to rebuild and push).

**Receipt:**

---

## T-04 · Website checkup tool · DONE (build), GATED (deploy)

**Why:** the "broken button" idea from the Nov 2 push, as a free tool. An owner pastes their site's address and gets a plain report of what's broken. A browser page can't fetch another site, so this needs a small Cloudflare Worker.

**Build:**
1. New Worker `_build/worker/checkup.js` (separate from `intake.js`; do not touch intake). `GET /?url=<https://...>`, CORS for the same origins as intake.
2. Safety first: only `http` and `https`; only ports 80 and 443; refuse IP-address hosts, `localhost`, `.local`, `.internal` and any private range; follow at most 3 redirects, re-checking each hop; 8-second timeout per request; read at most 1.5 MB of the page; check at most 25 links; one check per IP every 20 seconds (Cache API key). Never send cookies. User-Agent: `dragomansjourney-checkup/1.0 (+https://dragomansjourney.com/checkup.html)`.
3. It fetches the page and reports: HTTPS yes or no; does it redirect from http to https; the mobile viewport tag; title and description present; page size; a clickable phone number (`tel:`); an email or contact form; and every link or button whose text or URL looks like booking, ordering, contact, donate, menu, schedule, appointment or reserve. Each of those gets a HEAD (falling back to GET) and is reported working, broken (4xx/5xx, timeout) or goes-nowhere (`#`, empty, `javascript:`).
4. New page `checkup.html` via `_build/tools/checkup.py` and `chrome.py`: one address box, a "Check it" button, then a report card. The worst finding first, in plain words ("Your Book Now button leads to an error page"). Each finding says what it costs ("people who tap it can't book") and how hard it is to fix ("a five-minute fix in your site builder"). End with "Want me to fix it?" linking to `call.html`. A line under the box: "This checks your public page the way a visitor's phone would. Nothing is stored."
5. Add `checkup.html` everywhere the other four tools are listed: `enhance.py` (both page lists), `build.py` (sitemap), the work page (a fifth tool card, `data-k="free"`, num "25 links", h2 "Website checkup"), and the T-02 tool links if T-02 is DONE.
6. Until the Worker is live, the page must say "Coming this week" and not show the box. Make that one constant at the top of the script: `CHECKUP_URL = ''`.
7. Tests: unit-test the safety checks and the link classifier with Node (no network). The page test checks the "coming this week" state.

**Added Nov 9: the checkup also answers "Can AI find you?"** Build this as part of T-04, in the same Worker and the same page.

8. The Worker also fetches `/robots.txt` on the same host, under the same safety rules, and adds to its report:
   a. Whether the site turns AI readers away. Take the current crawler names from OpenAI's, Anthropic's, Perplexity's and Google's own docs, not from memory, and list in the receipt the names you used and where each came from. Those companies run two kinds: crawlers that collect training data, and crawlers that fetch pages to answer a question or a search. Report the two kinds separately, and say a site "turns AI readers away" only when it blocks the answer or search kind. Blocking only the training kind is a choice, not a fault: say so in one plain line. Also report a `User-agent: *` with `Disallow: /`, a `noindex` meta tag, and an `X-Robots-Tag` header whose value contains `noindex` or `none`.
   b. Structured data: whether the page has a JSON-LD block that describes a business or organization, its `@type`, and which of name, address, telephone, opening hours and url it carries.
   c. Facts in the raw page text, with scripts and styles stripped and JavaScript not run: a phone number, opening hours (day names near times), and a street address (an `<address>` tag, a structured-data address, or a US street pattern). Say "found" or "I couldn't find", never "missing", because a pattern can miss.
   d. How much readable text the raw page holds. Under 600 characters, on a page that answered 200 and was not cut off at the 1.5 MB limit, say: "Your page holds almost no text a machine can read without running scripts or reading images."
   e. If the phone number in the structured data and the one in the page text differ (compare digits only), say so.
9. On `checkup.html`, a second report card under the first, headed "Can AI find you?". Its first line, exactly: "This doesn't tell you what ChatGPT says about you. It checks whether a machine can read the facts it would need." Findings use the same shape as the first card: the worst first, what it costs, how hard it is to fix. It ends with a small card, "The facts a machine reads off your page", listing the name, phone, address and hours as found, and the line: "Check these against your Google Business Profile, letter for letter. I can't see your listing from here."
10. A number, only if you can prove it: if you can open BrightLocal's own 2026 Local Consumer Review Survey page and it states the share of people who use AI tools to find local businesses, add one line above the second card with that number, its year, and a tap-to-see-source link, in the source's own meaning. If you can't open it or the meaning is unclear, add no number.
11. Unit tests with small made-up HTML and robots.txt strings for each of 8a to 8e (no network).
12. If T-11 is DONE on the branch you cut from, also run `local.html` from `out/` through the 8b check in a test: it must find the business block.

**Gate for deploy:** Josef deploys it himself. Write exact steps in the receipt: Cloudflare dashboard, Workers and Pages, Create, name `dj-checkup`, paste the file, Deploy, copy the workers.dev address, paste it to Claude in chat. Then Claude sets `CHECKUP_URL`, rebuilds, and he says "push it".

**Receipt:**
- **Branch:** `trip/T-04`, cut from `origin/trip/T-10` (the `trip/` branch with the newest commit). Work and receipt in one commit. Nothing pushed to `main`. Build part only; the Worker deploy is still gated.
- **The Worker (steps 1 to 3, 8):** new `worker/checkup.js`, separate from `intake.js` (which is untouched). `GET /?url=<address>` answers JSON facts; the page turns them into words. CORS for the same origins as intake, and it refuses any other origin (403), so other sites can't use it as a free fetcher. Safety: `http` and `https` only, ports 80 and 443 only, no name or password in the address; refuses IP-address hosts (any form, IPv4 or IPv6), `localhost`, `.local`, `.internal` (also `.localhost`, `.home.arpa`, `.lan` and one-word names). A Worker can't see DNS, so it asks Cloudflare's own resolver (`cloudflare-dns.com`) where a name points and refuses it if any address is in a private range; this runs again on every redirect hop, at most 3 hops. 8 seconds per request, covering the answer and reading it; at most 1.5 MB of the page; at most 25 links checked, each address once; one check per IP every 20 seconds (Cache API, with a per-instance backup). Never sends cookies; User-Agent exactly as the item gives it. It reports HTTPS, whether `http://` sends people on to `https://`, the phone viewport tag, title, description, page size, a `tel:` link, an email or contact form, and every link or button whose words or address look like booking, ordering, contact, donate, menu, schedule, appointment or reserve: `#`, empty and `javascript:` are "goes nowhere"; the rest get a HEAD, then a GET if the server won't answer HEAD, and are "working" or "broken" (4xx/5xx, timeout).
- **AI crawler names (step 8a), read Nov 12, 2026:**
  - OpenAI (`developers.openai.com/api/docs/bots`): `OAI-SearchBot` (ChatGPT search) and `ChatGPT-User` (a person asked ChatGPT to look) are the answer kind; `GPTBot` (training) is the training kind. `OAI-AdsBot` only checks ad landing pages, so it's left out.
  - Anthropic (`support.claude.com`, "Does Anthropic crawl data from the web..."): `Claude-SearchBot` and `Claude-User` answer; `ClaudeBot` trains.
  - Perplexity (`docs.perplexity.ai/guides/bots`): `PerplexityBot` and `Perplexity-User` answer. Perplexity says neither collects training data, so it has no training crawler.
  - Google (`developers.google.com/search/docs/crawling-indexing/google-common-crawlers` and `.../appearance/ai-features`): `Googlebot` is the answer kind, because Google says robots.txt rules for Googlebot are the control for AI Overviews and AI Mode. `Google-Extended` is the training kind: Google says it controls training of Gemini models and doesn't affect Search. Google also says it covers grounding in Gemini apps, so blocking it isn't only about training; the report still calls it a choice, as the item says.
  - `ChatGPT-User` and `Perplexity-User` may not obey robots.txt (their docs say so), so the report says what robots.txt *asks*, not what they do.
- **The rest of step 8:** `User-agent: *` with `Disallow: /`, a `noindex` or `none` meta tag, and an `X-Robots-Tag` header with either, are reported separately. 8b finds a business or organization block (in `@graph` too), its `@type`, and which of name, address, telephone, opening hours and url it carries. 8c reads phone, hours (day names near times) and street address (`<address>`, structured data, or a US street pattern) from the raw text with scripts and styles stripped, and the page says "found" or "I couldn't find", never "missing" (a test checks the word never appears). 8d uses the item's sentence exactly, only on a 200 page not cut at 1.5 MB. 8e compares digits only.
- **The number (step 10):** BrightLocal's own page `brightlocal.com/research/local-consumer-review-survey/` opened: "Local Consumer Review Survey 2026", published Feb 11, 2026, 1,002 US adults. It says use of ChatGPT and other generative AI tools for local recommendations rose from 6% last year to 45%. The line above the second card: "45% of people now use ChatGPT and other AI tools for local recommendations, up from 6% a year before (BrightLocal, 2026). See the source" (link to that page). It shows only after a check.
- **The page (steps 4, 6, 9):** `tools/checkup.py` writes `checkup.html` with `chrome.py`. `var CHECKUP_URL = '';` is the first line of its own script. While it's empty the page says "Coming this week" and shows no box, and sends nothing. When set: one address box, "Check it", the item's line under it, then the first card (worst finding first, each with what it costs and how hard it is to fix, then a short list of what works, ending with "Want me to fix it? →" to `call.html`), the BrightLocal line, and "Can AI find you?" with the item's first line, its findings worst first, and "The facts a machine reads off your page" (name, phone, address, hours as found) with the item's closing line. A refused address gets one plain sentence and no report.
- **Listed everywhere (step 5):** `enhance.py` (both page lists, and `FREE_TOOLS`, so the `local.html` "Free tools for your pile" section has five cards; its grid now fits five across at 1440), `build.py` (sitemap), `tools/og.py` (share card "WEBSITE CHECKUP / A free check for small businesses and nonprofits."; the other cards are unchanged), the work page's fifth tool card (`data-k="free"`, num "25 links", h2 "Website checkup"), and `chrome.py`'s tool list, so every tool's "More free tools" line now names the other four. `_build/README.md` step 4e.
- **Words I wrote (the item gave the shape, not the text; read them before "push it"):** the page title "Website Checkup", kicker "Free tool · checks your public page", h1 "Website checkup", lede, meta description, the dark panel ("Rather hand it off?" / "Start with a free 15-minute call.", both already used on the shot list page), the work card's tag "Websites", line "Paste your site's address and get a plain report of what's broken, worst first, and whether a machine can read the facts AI tools need." and link "Check your site →", and every finding and error sentence in `tools/checkup.py` (`siteCard`, `aiCard`, `ERR`). All plain, no long dashes. None of the findings show until the Worker is live.
- **Pipeline:** the unchanged pipeline rebuilt every root file byte for byte first (0 of 40 differed). After the change, `cmp` shows only `work.html` (the card), `local.html` (the fifth card and the grid width), the four tool pages (the "More free tools" line), `sitemap.xml` (one line), plus the new `checkup.html` and `og/checkup.png`. Every other root file, the other 18 share cards included, is unchanged.
- **Tests:** `test_new.py` **630/630 passed** (62 new, plus the T-02 checks and work-page counts updated to describe the fifth tool: 10 cards, 6 free, five local cards in one row at 1440). New: `node worker/test_checkup.mjs` passes from inside the run, **147/147**, with no network: every safety rule (schemes, ports, IP forms, private names, private DNS answers, each redirect hop re-checked, the 4th hop refused, the 1.5 MB cap, our User-Agent and no cookies, the 25-link cap, the 50-request budget), the link classifier, the Worker's door (other origins refused, CORS, the 20-second limit), 8a to 8e on made-up HTML and robots.txt, and `local.html` from the build through 8b (finds its ProfessionalService block, step 12). With two safety rules loosened in a temp copy, those tests fail as they should (142/147). In the browser: "Coming this week", no box and nothing sent while `CHECKUP_URL` is empty; with an address set in the browser only and the Worker's own answer for a made-up bakery: one GET only after the button, worst finding first and levels in order, the item's exact lines, the BrightLocal line with its source between the cards, the facts card, never "missing", the 8d sentence on a thin page and not on a cut one, a refused address, no sideways scroll at 390 and 1440. `node worker/test_intake.mjs` still 34/34. Run on Windows as a copy with `exe = None` and `p.chromium.launch()`, Playwright 1.65, per house rule 3. `test_site.py` not run.
- **Looked at:** `checkup.html` coming soon at 390 and 1440, the full report at 390 and 1440, the refused-address state at 390, the `local.html` tools section at 390 and 1440, the work page cards, the four tool pages' "More free tools" line, and the share card. One fix after looking: the two phone numbers in the 8e finding sat inside brackets twice ("((707) 555-0199)"); they now read with commas.
- **Worth knowing:**
  1. A link that answers 4xx or 5xx is called broken, as the item says. Some sites refuse automated checks with a 403, so now and then a working button may show as "leads to an error page".
  2. Cloudflare's docs promise working Cache API calls on custom domains and don't say so for `workers.dev`, and the cache is per data center. On the `workers.dev` address the 20-second limit may only hold per running instance (the backup).
  3. On the Workers Free plan a Worker gets 50 outside requests and 10 ms of CPU per request (`developers.cloudflare.com/workers/platform/limits/`). The check stays under 50 (links past that are marked "couldn't test"), but a very large page may hit the CPU limit and fail on the Free plan.
- **Josef, by hand (the deploy gate):**
  1. On this branch, open `_build/worker/checkup.js` and copy all of it.
  2. Open the Cloudflare dashboard and go to **Workers & Pages**.
  3. Select **Create application**, and start from the Hello World template.
  4. Name it `dj-checkup` and select **Deploy**.
  5. Select **Edit code**, select all the code in the editor, delete it, and paste the copied file in its place. Select **Deploy**. It needs no bindings or settings.
  6. Copy the Worker's `workers.dev` address from its page (it looks like `https://dj-checkup.<your-subdomain>.workers.dev`). Open it in a browser: it should say "dj-checkup is running".
  7. Paste the address to Claude in chat. Claude sets `CHECKUP_URL` in `tools/checkup.py`, rebuilds, tests, and commits.
  8. Say "push it" to Claude in chat. That merges this into `main` and the tool goes live. (Pushing before step 7 is safe: the page says "Coming this week".)
  9. Once live, open https://dragomansjourney.com/checkup.html on your phone, check `dragomansjourney.com`, and read both cards.

---

## T-15 · Host on Cloudflare, with a preview link per branch · DONE (build), GATED (switch)

**Why:** GitHub Pages only serves this repository while it is public, and on Nov 9 it left a publish stuck in its queue for five hours. Cloudflare already holds the domain and the intake Worker. Hosting there lets the repository go private, and gives every `trip/` branch its own preview address that Josef can open on his phone before he says "push it".

**Build (this changes nothing live; GitHub Pages keeps serving the site until the switch):**
1. Read Cloudflare's current docs first, not memory. Settings and commands changed during 2026. Start at `https://developers.cloudflare.com/workers/static-assets/` (and its HTML handling and custom 404 pages), `https://developers.cloudflare.com/workers/ci-cd/builds/` (and its configuration and build branches pages), and the Workers previews docs. List in the receipt each page you relied on.
2. `_build/publish.sh` (plain `sh`): makes a folder `dist/` that holds exactly the public site, which is every git-tracked file outside `_build/` except `CNAME`, `wrangler.jsonc`, and any file or folder whose name starts with a dot or an underscore. It also writes one extra file, `dist/_redirects`, holding the single line `/ /index.html 200` (step 3 says why). It fails loudly if `dist/` would be empty or if anything from `_build/` lands in it.
3. `wrangler.jsonc` at the repository root: a Worker that serves static files only (no script), named `dragomans-journey`, serving `./dist`, with `html_handling` set to `none`, `not_found_handling` set to `404-page`, and the `previews` setting the docs describe. Every address that works today must keep working unchanged: `/local.html` must answer 200 at that exact address and must not redirect to `/local` (the default setting redirects it). With `none`, `/` stops finding `index.html`, which is what the `_redirects` line in step 2 fixes. If the docs or the local test in step 5 disagree with any of this, stop and write the options in the receipt.
4. Create `.gitignore` (there isn't one) with `dist/`, `.wrangler/` and `node_modules/`.
5. Prove it locally. Run `publish.sh` and compare the file list in `dist/` with the rule in step 2. Serve `dist/` with wrangler's local server and check: `/` and `/local.html` answer 200 with no redirect; `/og/index.png` is a PNG; `/nope` answers 404 with the body of `404.html`; `/_build/README.md`, `/wrangler.jsonc`, `/CNAME` and `/_redirects` answer 404. Then run `test_new.py` against that server.
6. GitHub Pages must not notice: every existing root file stays byte for byte the same. `wrangler.jsonc` will be reachable on the old host until the switch, so it must hold no secret (it won't: a name and a folder).
7. Add a short "Hosting" section to `_build/README.md`.

**Gate for the switch:** Josef does it at his desk, with Claude in chat, in one sitting. In the receipt, write exact numbered steps, taken from the docs as they read today, for each of these:
   a. Creating the Worker from this GitHub repository: the Worker's name must equal the `name` in `wrangler.jsonc`, the production branch is `main`, the build command is `sh _build/publish.sh`.
   b. Turning on preview builds for other branches, where a branch's preview address shows up, and what the address looks like for a branch named like `trip/T-11`. Say whether preview addresses are public, and whether connecting a private GitHub repository works (if the docs don't say, write that down as a thing to confirm at the desk before step f).
   c. Checking the Worker's own address on a phone before touching the domain.
   d. The switch. First write down every current web record for `dragomansjourney.com` and `www` (that list is the way back). Remove only those web records. Never touch the MX and TXT records: the site's email addresses run on them. Then add both names to the Worker as custom domains, with `www` sending visitors on to `dragomansjourney.com` as it does today (write how).
   e. Checking the live site, the forms, and one share card. Also say whether the Worker's own `workers.dev` address can be switched off after the move without losing branch previews, so a second copy of the site isn't left open to search engines.
   f. On GitHub: unpublish Pages, then make the repository private.
   g. Web Analytics after the move: make sure each page carries one beacon, not two (Cloudflare can add its own on proxied sites).
   h. The way back if anything looks wrong: remove the custom domains and put the written-down records back.
   Also say plainly in the receipt: forms on a preview address or on the Worker's own `workers.dev` address will not send, because the intake Worker only accepts the real site's address. That is expected. Do not add preview addresses or wildcards to the intake Worker.

**Receipt:**
- **Status: DONE (build), GATED (switch), Nov 12, 2026.** Branch `trip/T-15`, cut from `origin/trip/T-04` (the `trip/` branch with the newest commit). Nothing pushed to `main`. Both questions are answered. Work commit `72d51da`; the second answer is recorded in the commit after it. Steps 1 to 7 are done; the switch steps a to h are written below, with step d as the docs describe it (the answer to the second question). The switch is Josef's, at the desk.
- **The question, for Josef:** today GitHub Pages answers an address without `.html` too: `https://dragomansjourney.com/local` and `/work` both answer 200 (checked Nov 12), and `www` sends people on to the same address without www (301). With the settings the item gives (`html_handling: "none"` and the one `/ /index.html 200` line), `/local.html` stays exactly as it is, but `/local`, `/work` and the like answer 404 after the switch. No page, link or sitemap line on the site uses those short addresses; someone could still have typed or shared one. Which do you want?
  1. **Keep the short addresses working (my pick).** `publish.sh` writes one more line per page into `dist/_redirects` (`/local /local.html 200`, 16 pages, made from the file list, nothing typed by hand). Tested on wrangler's local server: `/local` and `/local.html` both answer 200 with the same page and no redirect, `/local/` stays 404 as it is today. 17 of the 18 pages already name their `.html` address as canonical, so search engines keep the `.html` one.
  2. **Let them answer 404**, exactly as the item is written. Simplest; anyone with a short address gets the site's 404 page.
  3. **Cloudflare's default** (`auto-trailing-slash`): `/local` works, but `/local.html` answers with a redirect to `/local`, which the item rules out.
  Answer in chat with 1, 2 or 3. Then set this item back to READY (build), GATED (switch).
  Answer (Josef, Nov 12, 2026): 1. Keep the short addresses working.
- **Built and proven in the first run (before the answer):**
  - `_build/publish.sh` (plain `sh`) makes `dist/`: every git-tracked file outside `_build/` except `CNAME`, `wrangler.jsonc` and dot or underscore names, plus `dist/_redirects` with `/ /index.html 200`. Today that's 41 files plus `_redirects`; compared with the rule worked out separately from `git ls-files`, the lists match, and every file is byte for byte its root file. It fails loudly (exit 1, a message) when `dist/` would be empty, and when anything from `_build/` lands in it (both tried).
  - `wrangler.jsonc`: `name` "dragomans-journey", `assets.directory` "./dist", `html_handling` "none", `not_found_handling` "404-page", `"previews": {}` (the Previews docs say the block is required and can be empty), `compatibility_date` 2026-11-12. No script, no secret.
  - `.gitignore`: `dist/`, `.wrangler/`, `node_modules/`.
  - Step 5 on wrangler 4.161.0's local server (`wrangler dev`, port 8765): `/` and `/local.html` answer 200 with no redirect; `/og/index.png` is a PNG; `/nope` answers 404 with the body of `404.html`; `/_build/README.md`, `/wrangler.jsonc`, `/CNAME` and `/_redirects` answer 404. `test_new.py` against that server: **630/630 passed** (run as a copy with `exe = None` and `p.chromium.launch()`, per house rule 3).
  - Step 6: every existing root file is unchanged; this item adds only `wrangler.jsonc` and `.gitignore` at the root.
- **Docs read so far (Nov 12, 2026), for the switch steps:** `developers.cloudflare.com/workers/static-assets/routing/advanced/html-handling/` (the default redirects `/file.html` to `/file`; `none` turns that off), `.../static-assets/redirects/` (`_redirects` is supported, a 200 line is a supported proxy for addresses on the same site, the file itself is never served), `.../static-assets/routing/static-site-generation/` (`404-page` serves the nearest `404.html` with status 404), `.../ci-cd/builds/` (Create application, GitHub, pick the repo, Save and Deploy; the Worker's name must match `name` in the config or the build fails), `.../ci-cd/builds/configuration/` (Build command, Deploy command `npx wrangler deploy`, Preview command `npx wrangler preview`, production branch), `.../ci-cd/builds/build-branches/` ("Enable Preview Builds" under Settings, Build, Branch control; pull request comments for other branches), `.../workers/previews/` and its configuration, get-started and custom-domains pages (Preview address `<preview-name>-dragomans-journey.<subdomain>.workers.dev`, public by default unless Cloudflare Access is added, can also live on a custom domain so `workers.dev` isn't required), `.../configuration/routing/custom-domains/` (the zone must be on Cloudflare; an existing CNAME on the name must be deleted first; `www` to the bare domain is a Redirect Rule). Not in the docs, to confirm at the desk: how a branch name with a slash and capitals (`trip/T-11`) becomes the preview name, and whether a private GitHub repository works.
- **Second run, Nov 12, 2026: the answer applied.** Same branch, `trip/T-15`, checked out from `origin/trip/T-15` at `2631137`; this run's work and receipt are in the commit after it. Nothing pushed to `main`.
  - **`publish.sh` (option 1):** after `/ /index.html 200`, it writes one line per page into `dist/_redirects`, like `/local /local.html 200`. The lines come from `git ls-files` (the `.html` files at the root that land in `dist/`), nothing typed by hand, so a page added later gets its line on its own. `index.html` and `404.html` get none. Today that's 16 lines, 17 with `/`. It still fails loudly when `dist/` would be empty and when anything from `_build/` lands in it (both tried again in throwaway clones: exit 1 and the message each time). `dist/` is still 41 files plus `_redirects`, the list matches the step 2 rule worked out separately from `git ls-files`, and every file is byte for byte its root file.
  - **Step 5, rerun in full on wrangler 4.161.0's local server** (`wrangler dev`, port 8765). These checks were only ever run by hand, from a small script in a scratch folder; no file in the repository keeps them. **41/41 passed:**
    1. `/` answers 200, no redirect, with the body of `index.html`.
    2. `/local.html` answers 200, no redirect.
    3. `/og/index.png` is a PNG (`image/png`, PNG signature).
    4. `/nope` answers 404 with the body of `404.html`.
    5. to 8. `/_build/README.md`, `/wrangler.jsonc`, `/CNAME` and `/_redirects` each answer 404.
    9. to 40. For each of the 16 pages with a line (briefing, call, captions, case-reels, checkup, comp3, local, mainframe, receipt, scaler, shotlist, start, studio-birdleague, studio-deepcuts, studio, work): the short address (like `/local`) and the `.html` address (like `/local.html`) both answer 200, no redirect, with the same body, which is the file in `dist/` (16 passed); and the short address with a slash (like `/local/`) answers 404 with the body of `404.html` (16 passed).
    41. `/404` answers 404.
    For the record, not a check: `/404.html` answers 200 (it's a file, as on GitHub Pages today) and `/index` answers 404 (no line, as the answer asked).
  - **`test_new.py` against that server: 630/630 passed** (house rule 3: run as a copy with `exe = None`, `p.chromium.launch()` and real Google Fonts, Playwright 1.65, on Windows). No test changed.
  - **Step 7:** a short "Hosting" section at the end of `_build/README.md`: what `publish.sh` makes, the `_redirects` lines and why the short-address lines are there, what `wrangler.jsonc` sets, how to check it locally, and that forms don't send from preview or `workers.dev` addresses.
  - **Step 6:** every existing root file is byte for byte the same as the branch as I found it: `cmp` of each of the 44 git-tracked files outside `_build/` (the 41 public files plus `CNAME`, `wrangler.jsonc` and `.gitignore`), as stored in this run's commit, against the same file in `2631137`, 0 differ. This run changed only `_build/publish.sh`, `_build/README.md` and this file. Nothing a visitor sees changed.
- **Second question, for Josef (Nov 12, 2026): how `www` reaches the site after the switch.** The gate's step d says to add both names to the Worker as custom domains, with `www` sending visitors on. Cloudflare's docs show a different way. A custom domain only matches its exact name, and for `www` they say to add a proxied placeholder record (`A`, `www`, `192.0.2.0`) plus a redirect rule, not a second custom domain. The docs never say whether a redirect rule runs before a Worker, so "`www` as a custom domain plus a rule" isn't shown to work; if the Worker answered first, `www` would show a second copy of the site instead of sending people on. Visitors end up in the same place either way. Which do you want?
  1. **The docs' way (my pick).** Only `dragomansjourney.com` is a custom domain on the Worker. `www` gets the placeholder record and the redirect rule. The switch steps below are written this way.
  2. **The item's way.** `www` is a second custom domain on the Worker, plus the same redirect rule. At the desk, open `https://www.dragomansjourney.com/local.html`: if it lands on `https://dragomansjourney.com/local.html`, keep it; if it shows the page at `www`, remove the `www` custom domain and do option 1.
  Answer in chat with 1 or 2. The next run records the answer here, changes step d if it's 2, and sets this item to DONE (build), GATED (switch).
  Answer (Josef, Nov 12, 2026): 1. The docs' way. Step d below already follows it, so nothing else changed.
- **What a visitor's address does today** (checked Nov 12 from here, for the checks in step e): `https://dragomansjourney.com/local` answers 200; `/local/` answers 404; `http://dragomansjourney.com/local.html`, `http://www...` and `https://www.dragomansjourney.com/local.html` each send people to `https://dragomansjourney.com/local.html` in one step (301). Public DNS shows `dragomansjourney.com` as four GitHub Pages A records and `www` as a CNAME to the GitHub Pages host. That isn't the full record list; step d1 writes that down from the dashboard.
- **Forms, said plainly:** forms on a preview address or on the Worker's own `workers.dev` address will not send, because the intake Worker only accepts the real site's address. That is expected. Do not add preview addresses or wildcards to the intake Worker.
- **Still to confirm at the desk** (the docs read today don't answer these):
  1. How a branch name like `trip/T-11` (a slash and a capital letter) becomes a preview name. The docs say only that the name "defaults to the current git branch". Read the real address off the Worker's Previews section after the first `trip/` branch builds (step b3).
  2. Whether a private GitHub repository works with Workers Builds. The docs say only that you see the repositories you can access on GitHub. Checked at step f3, with a way back.
  3. Which Wrangler version Workers Builds uses. The repository has no `package.json`, and the docs say only that Builds uses the version in `package.json`. Previews need Wrangler 4.135.0 or later. Read it in the first build log (step a8).
- **Switch steps for Josef** (at the desk, with Claude in chat, in one sitting; taken from the docs listed at the end, read Nov 12, 2026; step d follows the answer to the second question, the docs' way):
  - **Before you start:** the Worker builds from `main`, so `wrangler.jsonc` and `_build/publish.sh` must be on `main` first. They get there when you say "push it" for this branch. The `trip/` branches stack, so that also puts every earlier `trip/` item that isn't live yet on the live site. GitHub Pages keeps serving the site the whole time until step d; `wrangler.jsonc` is a name and a folder, no secret. If `main` doesn't have them, the first build in step a fails; that's harmless, but wait until they're there.
  - **a. Create the Worker from GitHub**
    1. Open the Cloudflare dashboard and go to **Workers & Pages**.
    2. Select **Create application**.
    3. Select **GitHub**.
    4. If asked, sign in to GitHub and install the Cloudflare Workers and Pages app. Under repository access, pick **Only select repositories** and choose `dragomans-journey-site`.
    5. Pick the repository `stephensjosef-cloud/dragomans-journey-site` from the list.
    6. Set the project up: name `dragomans-journey` (it must equal the `name` in `wrangler.jsonc`, or the build fails); **Build command** `sh _build/publish.sh`; **Deploy command** left as `npx wrangler deploy`; **Root directory** left empty (the repository root); **Git branch** (the production branch) `main`.
    7. Select **Save and Deploy**.
    8. Open the build log. It should print `publish.sh: 41 files in dist/, plus dist/_redirects (16 short addresses)` (the numbers grow as pages are added), then a successful deploy. Find the Wrangler version in the log and read it to Claude: it must be 4.135.0 or later for previews.
  - **b. Preview builds for other branches**
    1. In **Workers & Pages**, select **dragomans-journey**, then **Settings** > **Build** > **Branch control**, and tick **Enable Preview Builds**. Leave the **Preview command** as `npx wrangler preview` (the build command runs first).
    2. Ask Claude to push any `trip/` branch, as it does for every item.
    3. The preview address shows in the Worker's **Previews** section. When the branch has an open pull request on GitHub, Cloudflare also posts the address as a comment on it, and later pushes to the same branch update the same address. It looks like `<preview-name>-dragomans-journey.<your-subdomain>.workers.dev`. The preview name comes from the branch name; how `trip/T-11` turns into one isn't in the docs, so read the real address here and tell Claude, who writes it into `_build/README.md`.
    4. Preview addresses are public by default: anyone with the address can open one. Cloudflare Access can put a sign-in in front of them; that isn't part of this item.
    5. Forms on a preview address won't send (see above). That's expected.
  - **c. Check the Worker's own address on your phone, before touching the domain**
    1. On the Worker's page, copy its address, `https://dragomans-journey.<your-subdomain>.workers.dev`.
    2. On your phone, open it and check: the home page shows; `/local.html` shows the local page and the address stays `/local.html`; `/local` shows the same page; `/nope` shows the site's 404 page; `/og/local.png` opens as a picture.
    3. Don't try the forms here; they won't send.
  - **d. The switch**
    1. Open the Cloudflare dashboard, select the zone `dragomansjourney.com`, and go to **DNS** > **Records**. Write down every A, AAAA and CNAME record named `dragomansjourney.com` (shown as `@` or the bare name) or `www`: type, name, content, proxy status and TTL. Paste the list to Claude in chat and take a screenshot. This list is the way back.
    2. Never touch the MX and TXT records. The site's email addresses run on them.
    3. Delete only the records you wrote down in step 1, nothing else.
    4. Go to **Workers & Pages**, select **dragomans-journey**, then **Settings** > **Domains & Routes** > **Add** > **Custom Domain**. Type `dragomansjourney.com` and select **Add Custom Domain**. Cloudflare makes the DNS record for it.
    5. For `www`: go back to **DNS** > **Records** and add a record: type **A**, name `www`, IPv4 address `192.0.2.0`, proxy status **Proxied**. Save. (A placeholder: because it's proxied, no visitor ever reaches that address; Cloudflare answers with the redirect below.)
    6. Go to **Rules** > **Overview**, select **Create rule** > **Redirect Rule**. Rule name: `www to the bare name`. Under **When incoming requests match**, choose **Wildcard pattern** and set **Request URL** to `https://www.*`. Set **Target URL** to `https://${1}`, **Status code** to **301**, and turn on **Preserve query string**. Select **Deploy**.
    7. Go to **SSL/TLS** > **Overview** and check the encryption mode isn't **Off**. Then go to **SSL/TLS** > **Edge Certificates** and turn on **Always Use HTTPS**, so `http://` addresses still go to `https://` as they do today. (An `http://www` address may now take two steps instead of one; it still lands on the same page.)
  - **e. Check the live site**
    1. On your phone: `https://dragomansjourney.com/` shows the home page; `/local.html` shows and stays `/local.html`; `/local` shows the same page; `/nope` shows the 404 page.
    2. `https://www.dragomansjourney.com/local.html` and `http://dragomansjourney.com/local.html` both land on `https://dragomansjourney.com/local.html`.
    3. One form: on `https://dragomansjourney.com/start.html`, send a request with your own email. The page should confirm it was sent, and Gmail should get the email.
    4. One share card: open https://www.linkedin.com/post-inspector/, paste `https://dragomansjourney.com/local.html`, press **Inspect**, and check the card shows.
    5. Claude checks the same addresses from its side in chat and reads you the status codes.
    6. The Worker's own `workers.dev` address can be switched off now without losing branch previews: the docs say turning it off "does not disable Version URLs, Preview URLs, or Deployment URLs". In **Workers & Pages** > **dragomans-journey** > **Settings** > **Domains & Routes**, select **Disable** on `workers.dev` and confirm. Leave the **Preview** toggle under **Worker URL** on; that's the one previews use. Then Claude adds `"workers_dev": false` to `wrangler.jsonc` on a branch and you say "push it"; without it, the next deploy turns the address back on. Check that `https://dragomans-journey.<your-subdomain>.workers.dev` no longer shows the site and that a preview address still does.
  - **f. On GitHub** (only after step e looks right, and after `www` and the bare name no longer point at GitHub, which step d did; GitHub's docs say to change the domain's records first so nobody else can claim it)
    1. In the repository on GitHub, open **Settings** > **Pages**. Next to "Your site is live at", open the **...** menu and select **Unpublish site**.
    2. In **Settings**, in the **Danger Zone**, next to "Change repository visibility", select **Change visibility**, then **Private**. Confirm the repository name, select **I have read and understand these effects**, then **Make this repository private**. GitHub's docs say stars and watchers are erased and any public forks stay public, detached.
    3. Ask Claude to push a small branch. Check that a new build starts in Cloudflare and a preview address appears (step b3). If no build starts within a few minutes, the private repository isn't reaching Cloudflare: go back to **Change visibility**, choose **Public**, and tell Claude. The live site isn't affected either way; it's already served by the Worker.
  - **g. Web Analytics after the move**
    1. If `dragomansjourney.com` is already in **Web Analytics** (from T-12), open it, select **Manage site**, and choose **Enable with JS Snippet installation**. That stops Cloudflare adding a beacon of its own now that the site runs through Cloudflare (the docs say the automatic setup is on by default for such sites); the site carries its own from T-12. If it isn't there yet, nothing to do now: T-12's steps add it this way.
    2. Claude fetches every page of the live site in chat and counts the beacon: one per page and none on `comp3.html` once the T-12 token is set, none anywhere before that. Never two.
  - **h. The way back, if anything looks wrong**
    1. In **Workers & Pages** > **dragomans-journey** > **Settings** > **Domains & Routes**, remove the custom domain `dragomansjourney.com`.
    2. In **DNS** > **Records**, delete the `www` placeholder record from step d5, and in **Rules** > **Overview**, delete or turn off the `www` redirect rule.
    3. Add back every record from the list in step d1, exactly as written (type, name, content, proxy status, TTL).
    4. If step f was done: make the repository public again and publish Pages again from `main` with the custom domain `dragomansjourney.com`; Claude walks through it in chat.
    5. Optional tidy-up: the docs say the certificate made for the custom domain isn't deleted with it; it can be removed in **SSL/TLS** > **Edge Certificates**.
- **Cloudflare and GitHub docs read for this run (Nov 12, 2026):**
  - `developers.cloudflare.com/workers/ci-cd/builds/` (Create application, GitHub, pick the repository, Save and Deploy; the name must match `name` in the config; preview builds create or update a Preview, shown in the **Previews** section)
  - `.../workers/ci-cd/builds/configuration/` (Build command, Deploy command `npx wrangler deploy`, Preview command `npx wrangler preview`, Root directory, Git branch defaulting to `main`; Builds uses the Wrangler version in `package.json`)
  - `.../workers/ci-cd/builds/build-branches/` (**Settings** > **Build** > **Branch control** > **Enable Preview Builds**)
  - `.../workers/ci-cd/builds/build-image/` (Ubuntu 24.04 with git; Node 24 by default)
  - `.../workers/ci-cd/builds/git-integration/github-integration/` (repository access, pull request comments with the Preview URL; private repositories not mentioned)
  - `.../workers/previews/`, `.../previews/get-started/`, `.../previews/configuration/`, `.../previews/custom-domains/`, `.../previews/resources/`, `.../previews/test-and-debug/`, `.../previews/examples/` (address shape, public by default, Access, `"previews": {}` is valid, Wrangler 4.135.0 or later, name defaults to the git branch with no stated rules)
  - `.../workers/wrangler/commands/workers/` (`wrangler preview --name` "Defaults to the current git branch")
  - `.../workers/configuration/routing/workers-dev/` (turning off `workers.dev`, and `"workers_dev": false` or it comes back on the next deploy; Preview URLs keep working)
  - `.../workers/configuration/routing/custom-domains/` (adding a custom domain, removing CNAME records first, `www` by a proxied `192.0.2.0` record and a redirect rule, the certificate left behind)
  - `.../rules/url-forwarding/examples/redirect-www-to-root/`, `.../rules/url-forwarding/single-redirects/create-dashboard/`, `.../rules/url-forwarding/` and `.../ruleset-engine/reference/phases-list/` (the `www` rule; neither order list mentions Workers)
  - `.../ssl/edge-certificates/additional-options/always-use-https/`
  - `.../workers/static-assets/routing/advanced/html-handling/`, `.../workers/static-assets/redirects/` (200 lines serve a page on the same site, the file is never served, 2,000 static lines allowed), `.../workers/static-assets/routing/static-site-generation/` (`404-page`)
  - `.../web-analytics/get-started/` (automatic setup on by default for proxied sites; **Manage site** > **Enable with JS Snippet installation**)
  - `docs.github.com`: "Unpublishing a GitHub Pages site" and "Setting repository visibility"

---

## T-28 · ChuckleFits card on the Work page · GATED

**Gate:** Josef gives one line, in his own words, on why he built the shop. Claude writes no ChuckleFits jokes or brand voice.

**Build:** a card in work.html's "My own builds", `data-k="own"`, tags "My own build", "Shop", "Live", h2 "ChuckleFits", then Josef's line, then three plain facts: a shirt finder with three sliders; product details that AI shopping assistants can read; every shirt printed when it's ordered. No sales numbers, no discount or offer, a link to the shop with `?utm_source=dragomansjourney&utm_medium=work`. Never on the Mainframe pages. Rebuild, test (card counts change: update the tests to match), look at 320, 390 and 1440.

**Receipt:**

---

## T-92 · Three bird shirts replace the archived ones on the shelf (SHELF-1) · DONE (build)

**Why:** Josef, Dec 22, 2026: That's Coo, I Hold A Grudge and Bird Watchin Buddies left the shop, so their shelf links now land on a collection page. The three replacements are Claude's pick, for Josef to confirm.

**Done when:** the shelf shows only products on sale, each link opens its own shop page, and nothing else on the site changed.

**Receipt:** Dec 22, 2026 (Pacific). DONE (build), on branch `trip/T-92`, cut from origin/main `6464598`, main merged in at `303f3b7` (T-92), not on main. No Worker touched.

- **Changed:** `studio.json`'s first three shelf products are Owl Obsessed, Northern Shovelers and Ornithology ("Heavyweight tee", "From $34"). Their photos are the shop's own, 480 px with a small white margin. The three old photos moved to `_build/retired/shelf/`.
- **PASS:** all six shelf links answer 200 on their own page, every size in stock, prices match the shop. No other page names the archived shirts.
- **PASS:** against a build of origin/main, only `work.html` and the shelf photos differ. Root `sitemap.xml` left as it is (work.html already says Dec 22).
- **PASS:** Chromium with the real fonts at 320, 390 and 1440: no sideways scroll, all six photos load; axe 0 at 390 and 1440. Card screenshots looked at.
- **PASS:** test_queue, test_fresh. test_new.py's T-27 list describes the Nov 18 shelf and was already out of date (prices); not changed, not run.
- **Josef, by hand:** look at the shelf, then say "push it".

---

## T-91 · Exhibit D says what the third test found (EXHIBIT-3) · DONE (build)

**Why:** the public COBOL repo now has the third test. Exhibit D still said a second change wasn't controlled for.

**Done when:** Exhibit D says what `third-test/RESULTS.md` in that repo shows, and no other page changes. Josef hasn't approved the words yet.

**Receipt:** Dec 22, 2026 (Pacific). DONE (build), on branch `trip/T-91`, cut from origin/main `6464598`, main merged in at `303f3b7` (T-92), not on main. No Worker touched.

- **Sources:** `voice2.py`, one edit (T91-W1). Rebuilt `mainframe.html`; its `sitemap.xml` date was already 2026-12-22.
- **Checks PASS:** full build, only `mainframe.html` differs from a build of origin/main. test_fresh, test_board, test_queue. axe at 390 and 320 on Exhibits B, C and D: no violations, no sideways scroll. Looked at Exhibit D at 390 and 320.
- **Josef, by hand:** once it's live, tap Exhibit D at https://dragomansjourney.com/mainframe.html on your iPhone and read it.

---

## T-90 · The pages agree with each other, and three tools stop overclaiming (WORDS-R2) · DONE (build)

**Why:** Josef, Dec 22, 2026, 3:06 PM: "go ahead", on the WORDS-R2 and R3 list. The bug hunt of Dec 18 found prices, terms and tool messages that disagree with each other or with the code.

**Done when:** every approved line is on its page and its old line is gone; the decoder names a field it can't read instead of decoding it as COMP-3; every feature still works.

**Receipt:** Dec 22, 2026, 3:23 to 3:30 PM (Pacific). DONE (build), on branch `trip/T-90`, cut from origin/main `9197a8d` (T-88), not on main. No Worker touched or called. Run in Claude Duet.

- **Commits:** `b57db7c` queue item (with T-78 moved word for word to `QUEUE-archive-5.md`, house rule 8). `1243b7c` sources (`plain.py`, `voice2.py`, `enhance.py`, `start.html`, `terms.json`, `tools/samples.py`, `work.json`, `shipped.json`, `comp3.html`, `tools/checkup.py`, `freshness.json`, `test_new.py` older asserts). `5948fe2` rebuilt pages. Then "T-90 receipt".
- **Decoder:** `usageOf()` reads the usage as whole words; `SAY` holds the four messages; `parsePic()` returns `{say}` and `decode()` and `encode()` show it alone. **Checkup:** `KINDS` names only the kinds found. **Freshness:** new `local-fix-30-days`; `terms-aikey-date` and `terms-updated` (text and sha256) moved.
- **Build:** RUNBOOK 3a full build, twice (the second after the root copy, from a fresh out/). og.py not run. sitemap.xml at the root: the 13 changed pages' lastmod set to 2026-12-22, the rest kept.
- **4a PASS:** against a baseline build of origin/main, out/ and out-themed/ differ only in the 13 pages and sitemap.xml (their dates); the other 75 files byte for byte the same.
- **4b PASS:** each new line once on its page, each old line gone from every root page; Home's link still goes to /call.html; no dash, visible "!" or emoji added; no root page still says "any family", "school or youth" or "the date each one was checked".
- **4c PASS:** all 34 cases, and 24 page checks in jsdom (default field, four examples, four messages in both directions, shared links with a bare picture).
- **4d PASS:** five made-up link lists; "donate" only with a donate link, "donating" never.
- **4e PASS:** test_fresh, 24 pages, 112 items.
- **4f PASS:** test_board ALL AS STATED; test_queue PASS; test_launch 23 ok; test_holidays 1 WRONG, "(f) real, All", the same on origin/main.
- **4g, 4h:** no browser here. Screenshots: no browser here. The Look Rule spots and the fresh reviewer are for Claude's browser pass.
- **Older asserts updated** (`test_new.py`, not run): line 69 (Local's app line) and line 1821 (the Checkup's line under the box).
- **Follow-up, 4:10 PM (Pacific):** Josef ruled "Match Terms", so Local's Fix call card now reads "Fixes are free for 30 days after you sign off on a tool." (it said "after I hand a tool over"); the rest of item 3 stays, and Terms is unchanged. `b81fb05` source (`voice2.py`), `df514cc` local.html, then this line. Full build again: only local.html moved. 4a, 4b, 4e and 4f rerun, the same results as above. No browser here.
- **Josef, by hand:**
  1. On your iPhone, open https://dragomansjourney.com/local.html#plan-fix and read the Fix call card.
  2. Open https://dragomansjourney.com/comp3.html, type PIC S9(7)V99 in "Picture clause" and check it says the line doesn't say COMP-3.

---

## T-88 · Would you sign it? A playable page behind Exhibit C (SIGN-IT-1) · DONE (build)

**Why:** Exhibit C tells people that an AI translation passed every test and still paid nobody. Josef asked for something creative and ambitious with that finding (Dec 21), found the game compelling and had it tuned against his rules (Dec 22), then said "approved" at 12:10 PM, Dec 22, 2026.

**Done when:** `would-you-sign-it.html` plays to every ending with the site's bar on it, Mainframe and Work link to it, and no other page changes.

**Receipt:** Dec 22, 2026 (Pacific). DONE (build), on branch `trip/T-88`, cut from origin/main `fc54e8f`, not on main. No Worker touched. Run in a Claude Code cloud session.

- **Sources:** new `signit/page.html`, `signit/bank.py`, `tools/signit.py`, `tools/signit_card.mjs`, `tools/test_signit.mjs`, two pictures; `voice2.py` T88-W1 (Mainframe's card), `work.json` (one link), and one line each in `final.py`, `theme.py`, `build.py`, `enhance.py`, `tools/chrome.py`; README 4h; one `freshness.json` item. T-77 moved to archive 5 (house rule 8).
- **Build:** RUNBOOK 3a full build. Against the build of origin/main, only `mainframe.html`, `work.html` (the link, and its build date and week strip), `would-you-sign-it.html`, `llms.txt`, `sitemap.xml` (three dates set by hand) and the two pictures differ.
- **Checks PASS:** test_signit (every ending, no clipping, no sideways scroll, axe clean, at 320, 375, 390 and 1440), test_fresh, test_queue, test_board.
- **Looked at** (Playwright Chromium, real web fonts): every screen at 320, 375 and 390 by two fresh reviewers, then the fixes by a third. Fixed: an answer opened out of view after a tap; refusing without tapping the clue gave no hint; a swipe over the signature line signed it. After the last fix, 252 taps at the three sizes left every answer in view.
- **Not checked:** a real phone, Safari, a screen reader.
- **Josef, by hand:** once it's live, open https://dragomansjourney.com/would-you-sign-it.html on your iPhone and play it once.

---

## T-89 · The count: does everybody sign it? (SIGN-IT-2) · DONE (build), GATED (Worker)

**Why:** "Would you sign it?" is more interesting when you can see what everybody else did, and the count is how Josef learns whether the page gets played. Asked for Dec 22, 2026, 1:01 PM ("move everything else forward").

**Added the same day:** the game's words go through the voice harness (Josef, 1:36 PM: "we need to make sure we are running any client facing writing through Josefs voice").

**Done when:** the ending has a button that adds the visitor's first night to a count and shows it, nothing is sent before the press (house rule 6), and no other page changes.

**Gate:** the count is built and switched off. Josef sets up the `dj-count` Worker (RUNBOOK 9e, five steps). When its address says `dj-count is running`, put the address in `COUNT_URL` in `signit/page.html`, rebuild, run `tools/test_signit.mjs` and push. He said "push it" for the words and the count together, 5:18 PM, Dec 22; the address had nothing on it yet, so the words went first.

**Receipt:** Dec 22, 2026 (Pacific). DONE (build), on branch `trip/T-89`, cut from origin/main `9197a8d`, not on main. Main (T-90, `beb95e6`) merged in before the push. No Worker deployed; its answers are stubbed in the tests. Run in a Claude Code cloud session.

- **Sources:** `signit/page.html` (the box), new `worker/count.js` and `worker/test_count.mjs`, `tools/test_signit.mjs`; README 4h, RUNBOOK 9e. On the site only `would-you-sign-it.html` and the game's card on `mainframe.html` differ.
- **How it counts:** one word per browser, for the first night only (kept in the browser, so a replay or a reload can't change it or add it twice). Under 20 nights it shows only how many are in. From one address, 10 asks a minute and 30 nights a day.
- **Words:** six live lines in the game, the card on Mainframe (`voice2.py` T88-W1) and the count's own lines, rewritten and pair-tested against the old ones with three fresh readers a round. In its last round each new line was picked as clearer, and as more like Josef, by at least two of the three. One `freshness.json` text follows.
- **Checks PASS:** test_count (25), test_signit (every ending, the count's answers, a refused and a lost answer, coming back; axe clean at 320, 375, 390 and 1440), test_fresh, test_queue.
- **Looked at** (Playwright Chromium, real web fonts): the box before, after, under 20 and failed, at 320, 390 and 1440. A fresh reviewer tried to cheat it and skimmed it; all five findings fixed (a reload could swap the first night, no daily limit, a lost answer could count twice, unclear words before and after). Not checked: an iPhone, Safari, a real Worker.

---

## T-87 · Exhibit C says what the mainframe-format test found (EXHIBIT-2) · DONE (build)

**Why:** Exhibit C credited Translation 1 with flagging the character set. The public checker now feeds it the same accounts in mainframe format, and following its own note still pays no interest to anyone. Josef saw the full removed-and-added list and said "push" for the COBOL repo and a build of these words, Dec 21, 2026, 10:07 PM.

**Done when:** Exhibit C and the Limits line say what `checker/REPORT.md` in the COBOL repo shows, and no other page changes.

**Receipt:** Dec 21, 2026 (Pacific). DONE (build), on branch `trip/T-87`, cut from origin/main `1382e6e`, not on main. No Worker touched. Run in a Claude Code cloud session.

- **Sources:** `voice2.py`, five edits (T87-W1 to W5). Rebuilt `mainframe.html`; its `sitemap.xml` date was already 2026-12-21.
- **Build:** RUNBOOK 3a full build. Against the build of origin/main, out/ and out-themed/ differ only in `mainframe.html`. og.py not run: the headline and description didn't change.
- **Checks PASS:** test_fresh, test_board, test_queue. axe at 390 and 320 on Exhibits B, C and D: no violations. No sideways scroll, no script errors.
- **Looked at** (Playwright Chromium, real web fonts): Exhibit C and the Limits line at 390 and 320.
- **Josef, by hand:** once it's live, open https://dragomansjourney.com/mainframe.html on your iPhone, tap Exhibit C and read it.

---

## T-86 · Exhibits C and D match the public checker's run (EXHIBIT-1) · DONE (build)

**Why:** the public COBOL repo now runs all three programs on the same files. The run showed that Exhibits C and D, and the Limits line, said things that aren't true. Josef saw the main changes and the full list and said "push it" for the repo and a build of these words, Dec 21, 2026, 9:29 PM.

**Done when:** mainframe.html says what `checker/REPORT.md` in that repo shows, and no other page changes.

**Receipt:** Dec 21, 2026 (Pacific). DONE (build), on branch `trip/T-86`, cut from origin/main `67a3571`, not on main. No Worker touched. Run in a Claude Code cloud session.

- **Sources:** `voice2.py`, eleven edits (T86-W1 to W11; W11, the line above the exhibits, added on Josef's 9:32 PM "push it"); `freshness.json`, the "So far I've compared the code" item replaced by the finished run. Rebuilt `mainframe.html`; its `sitemap.xml` date set by hand to 2026-12-21.
- **Build:** RUNBOOK 3a full build. Against a baseline build of origin/main, out/ and out-themed/ differ only in `mainframe.html`. og.py not run: the headline and description didn't change.
- **Checks PASS:** test_fresh, test_board, test_queue. axe at 390 and 320 on Exhibits B, C and D: no violations. No sideways scroll, no script errors.
- **Looked at** (Playwright Chromium, real web fonts): Exhibits C and D and the Limits line at 390 and 320.
- **Josef, by hand:** on your iPhone, open https://dragomansjourney.com/mainframe.html, tap Exhibit C, then Exhibit D, and read both.

---

## T-85 · The free tools finish the retarget (WORDS-R1) · DONE (build)

**Why:** Josef, Dec 19, 2026, 1:32 PM: "approved", on the WORDS-R1 list. The free tools speak to the target businesses (ruled Dec 16); the bug hunt of Dec 18 found what RETARGET-1 left.

**Done when:** the four tools carry exactly the approved words and behaviour; every feature still works.

**Receipt:** Dec 19, 2026, 1:38 to 1:50 PM (Pacific). DONE (build), on branch `trip/T-85`, cut from origin/main `669d159` (T-84 plus the Dec 18 build log), not on main. No Worker touched or called. Run in a Claude Code cloud session standing in for Duet.

- **Commits:** `7ee0817` queue item. `872422a` sources (`tools/shotlist.py`, `tools/scaler.py`, `tools/receipt.py`, `tools/voicecheck.py`, `test_new.py` older asserts). `d3448b2` rebuilt pages (shotlist, scaler, receipt, voicecheck at the root and in `_build`; sitemap.xml). Then "T-85 receipt".
- **Shot List:** intro (item 1); default type `cafe`; "Ask for support" rendered only while Nonprofit program is picked; leaving Nonprofit with give gives back the earlier goal, or door; a `caps` field per type holds items 2 to 6, `captions()` uses it first, else the goal's line as before.
- **Scaler:** item 8 in the batch warning; Full portions 16, Half portions 16 (24 portions, x3). **Receipt:** payback line only when 1 to 52 weeks. **Voice Checker:** item 11 in SAMPLE.
- **Build:** RUNBOOK 3a full build, twice (the second after the root copy, from a fresh out/). og.py not run. sitemap.xml: the four pages' lastmod set to 2026-12-19 by hand, the rest kept. `_build/work.html` left as committed (only the build's date stamp moved).
- **4a PASS:** against a baseline build of origin/main, out/ and out-themed/ differ only in the four pages and sitemap.xml (their four dates); every other file byte for byte the same. freshness.json unchanged.
- **4b PASS:** items 1, 8 and 11 once each, removed lines gone; 30 type x goal caption rows (driven in jsdom) match the list or the old goal line, every other caption unchanged; Nonprofit x give "Give on Giving Tuesday, Dec 1". No dash, "!" (outside code) or emoji added.
- **4c PASS:** 21 jsdom checks (Cafe or bakery and three goals on load; Nonprofit four, give picked; Nonprofit then Winery gives back the earlier goal; copy text and countdown follow the shown goal; Scaler x3, 24 portions; Receipt payback at 52 shows, 53 and 0 hide).
- **4d PASS:** test_voice_bench passes, the same as at 0h (21 ok; sample 6 of 7, 10 AI marks).
- **4e PASS:** test_fresh, 23 pages, 110 items. **4f PASS:** test_board ALL AS STATED; test_queue PASS; test_launch 23 ok; test_holidays only "(f) real, All", the same on origin/main.
- **4g PASS:** axe-core 4.10 (WCAG 2.1 A/AA and best practice) at 390 on the four pages: no violations, baseline and new.
- **4h:** fresh reviewer (Playwright, new context) at 390 with the quoted brief. No caption from this list read as wrong; it named older words outside this list for a later round (in the report in Josef's project files, not here).
- **Looked at** (Playwright Chromium, real web fonts), 390 and 320: the Shot List on load, Nonprofit picked, Vacation rental home's clips; the Scaler's result on load. No sideways scroll, nothing cut off or overlapping, chips 44 px tall. Shots in the project files (t85-shots), not in the repo.
- **Older asserts updated** (`test_new.py`, not run): scaler defaults (x3, 6 cups, 3 tbsp), the Shot List intro, T35_SAMPLE.
- **Josef, by hand:**
  1. On your iPhone, open https://dragomansjourney.com/shotlist.html, tap "Vacation rental home" and read the last caption.
  2. Tap "Nonprofit program" and check "Ask for support" appears, then tap "Winery or tasting room" and check it's gone.

---

## T-84 · The 13 code fixes from the site bug hunt (FIX-SITE-1) · DONE (build)

**Why:** the 2026-12-18 full site bug hunt found 13 fixes that change behaviour only; a visitor gets a right answer and keeps what they typed.

**Done when:** F1 to F13 are fixed or listed with why, with no new visible words; test_voice_bench.py still passes.

**Receipt:** Dec 18, 2026, 11:15 to 11:45 AM (Pacific). DONE (build), on branch `trip/T-84`, cut from origin/main `224b334` (T-83), not on main. No Worker touched or called (answers stubbed). Run in a Claude Code cloud session standing in for Duet.

- **Commits:** `928ebad` queue item. `f6f8a46` sources (`tools/voicecheck.py`, `voice_bench.json`, `test_voice_bench.py`, `tools/scaler.py`, `tools/receipt.py`, `tools/shotlist.py`, `tools/captions.py`, `tools/checkup.py`, `tools/studio.py`, `enhance.py`, `start.html`, `call.html`, `README.md` join-list note, `test_new.py` older asserts). `71e59a6` rebuilt pages (call, captions, checkup, local, receipt, scaler, shotlist, start, voicecheck, work at the root; the six tool templates and work.html in `_build`; sitemap.xml). Then "T-84 receipt".
- **F1 to F13 all DONE:** F1 rule a skips a range dash (`RANGE_L`/`RANGE_R` in the L1 loop). F2a `NEG_BE` reads "it's not", "that's not". F2b seven phrases on rule i. F2c `FAQ` in rule g. F2d `run()` drops a swap-only clarity card already shown as an AI card. F3 pageshow and load re-render on the Scaler, the Receipt (reads its fields back first) and the Caption Fitter; the Shot List has no fields, the Checkup and the Voice Checker draw only on a press, the Decoder's fields are autocomplete="off" and come back from its address. F4 `EGG1`, no unit. F5 `agree()`/`form()`, `COUNTW`, `NOS`. F6 blank or zero shows nothing; a range's weight note has both ends. F7 `updateBring()` sends only the chores not kept human. F8 `focusLine()` on the Receipt; the live regions wait 1 s after typing (Receipt `#p-foot`, Scaler's results). F9 under 14 days. F10 `refocus()` and typed line breaks start a new part. F11 shape check and try, deadline to the timeout message, finalUrl falls back to the address typed, headline counts the site card's findings, focus to `#rep1-h`. F12 `JOIN_SCRIPT` in `studio.py`. F13a, b in `enhance.py` and `start.html` (old links still pick their chip); c in `call.html`.
- **Build:** RUNBOOK 3a full build. og.py not run. sitemap.xml: the ten changed pages' lastmod set to 2026-12-18 by hand, the rest kept. work.html's stamp moved to Dec 18 with its rebuild (the job changes work.html).
- **4a PASS:** against a baseline build of origin/main, out/ and out-themed/ differ only in the ten pages; every other built file byte for byte the same. freshness.json unchanged.
- **4b PASS:** visible text on load the same as the baseline on all ten pages; no U+2014, U+2013, "!" or emoji added.
- **4c PASS:** test_voice_bench passes with the four new dev cases; Josef's own passages alone: dev 1 AI mark in 45 sentences, held 1 in 10, both the same as at 0f.
- **4d PASS:** 71 checks in jsdom (F1, F2a to d, F4, F5's six-row table, F6, F7, F8 focus, F9 at 6, 8, 13 and 14 days, F11's stubbed answers, F12, F13a, b, c).
- **4e PASS:** test_fresh, 23 pages, 110 items; `--due` prints nothing.
- **4f PASS:** test_board ALL AS STATED; test_queue PASS; test_launch 23 ok; test_holidays only "(f) real, All", the same on origin/main.
- **4g:** older asserts updated in `test_new.py` (T-10 and T-29 join-box failure, T-33 R5 sent words); not run.
- **4h PASS:** axe-core 4.10 (WCAG 2.1 A/AA and best practice) at 390 on the ten pages: no violations, baseline and new.
- **Looked at** (Playwright Chromium, real web fonts), 390 and 320: the Bird League join box after a failed send, the Scaler with 0 portions, the Checkup's result with nothing on the site card. No sideways scroll, nothing cut off. Shots in the project files (t84-shots), not in the repo. Back and Forward, keyboard focus on the Caption Fitter and the call page's resend are for Claude's browser pass.
- **Josef, by hand:**
  1. On your iPhone, open https://dragomansjourney.com/scaler.html, type 3 into Full portions, open another page, press Back, and check the table matches the boxes.
  2. Open https://dragomansjourney.com/voicecheck.html, paste "Open Monday – Friday, 7 – 3." and check nothing is marked.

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

## T-13 · The first drop-in date · GATED

**Gate:** Josef gives Claude the date, the hours and the place.

**Build:**
1. With no date set, the drop-in card shows one line, "No date set yet. Leave your email and you'll get it first.", written as its final wording in the no-date branch of `enhance.py` (T-16 put it there; `plain.py` and `intent.py` no longer touch the drop-in card, so setting a date can't fail the build on a missing match). Keep that branch as it is, so the no-date page comes out word for word as it is today. Prove that first: with no date set, every rebuilt root file is byte for byte unchanged.
2. Set `DROPIN_DATE` and `DROPIN_PLACE` at the top of `enhance.py` in the format its comments show. Keep the button as "Put me on the list →" in both states: nothing on the site holds a seat, and the message after signing up talks about the list.
3. Add `DROPIN_ENDS` (an ISO date, the day after the drop-in). A build on or after that day, in America/Los_Angeles, uses the no-date wording. A static page can't change itself, so the receipt must tell Josef: "The day after the drop-in, ask Claude to rebuild and push."
4. Rerun `tools/og.py` only if a headline or description changed. Tests: the dated state, and the fallback with the date moved into the past in a temp copy. Look at the drop-in section at 390 and 1440.

**Receipt:**

---

## T-05 · Deepcuts card · GATED

**Gate:** Josef gives one number he can show (testers, games matched, quizzes taken) and the link people should open.

**Build:** a card on `work.html`, `data-k="own"`, tags "My own build", "App", "In testing", the number as `num`, h2 "Deepcuts", one or two sentences: indie games matched by how they actually play, not by what's trending. Rebuild, test (card counts change: update the test to match), look.

**Receipt:**

---

## T-06 · Name the nonprofit client on the site · GATED

**Gate:** the client's written yes to being named as a case study, with the wording they approved. Josef passes it to Claude in chat.

**Build:** set `CLIENT_LONG` and `CLIENT_SHORT` in `enhance.py` to the approved wording, rebuild, check every page that says "a Sonoma County children's nonprofit" now reads right, and update the Kids Kitchen card on `work.html` with what Josef says is public. Test, look.

**Receipt:**

---

## T-07 · Fix what Josef finds using the tools · GATED

**Gate:** Josef sends his list after trying the four tools on his phone (the recipe scaler at dinner counts).

**Build:** each item on his list, smallest change that fixes it, in the tool's `.py` source. Retest and look at both widths.

**Receipt:**
