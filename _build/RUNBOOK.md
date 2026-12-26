# Runbook: running dragomansjourney.com without Claude

This file is for any helper that is not Claude: GitHub Copilot, Gemini, another AI, or a person. It says how to build, test and publish the site, how the job queue works, how to run and fix the form Worker (section 9) and the nightly build log job (section 10), how the site keeps its dates and counts fresh (section 11), and what only Josef can do. How paid work is fulfilled is in Josef's private notes, not here (section 7). Nothing here replaces `_build/README.md` (the full build record) or `_build/trip/QUEUE.md` (the jobs and their house rules). When this file and those two disagree, those two win, and this file should be fixed.

Short version: **every change goes through the build pipeline on its own branch, gets tested, and reaches the live site only when Josef says "push it".**

---

## 1. What lives where

| Thing | Where |
| --- | --- |
| The live site | The repository root on `main`. GitHub Pages serves it at dragomansjourney.com (the `CNAME` file). |
| Build sources | `_build/` (Jekyll skips folders that start with `_`, so nothing in it is served). |
| Full build record | `_build/README.md`. Steps 1 to 7, every pass, every setting. |
| Design record | `_build/DESIGN.md`. |
| The job queue | `_build/trip/QUEUE.md`, with its house rules at the top. Old finished jobs are in `_build/trip/QUEUE-archive-N.md`. |
| The prompt that runs one job | `_build/trip/RUN.md` (written for Claude Code; section 4 below has the same prompt for other helpers). |
| Form handler | `_build/worker/intake.js` and its paste-in twin `intake.deployed.js`. A Cloudflare Worker, `dj-intake`, that emails every form to Josef. How to run, redeploy and fix it: section 9. |
| Website Checkup tool's backend | `_build/worker/checkup.js`, Cloudflare Worker `dj-checkup`. |
| The count in "Would you sign it?" | `_build/worker/count.js`, Cloudflare Worker `dj-count`, with a D1 database: section 9e. |
| The build log on the Work page | `_build/shipped.json` (lines), `_build/studio.json` (products), `_build/work.json` (page words), `_build/holidays.json`. |
| The nightly build log job | Not in this repo. A scheduled task in Josef's Claude account, "DJ build log nightly", 9:47 PM Los Angeles time. How it works and how to run it without Claude: section 10. |
| Terms page words | `_build/terms.json`. |
| AI Key page words | `_build/aikey.json`. |
| Every date, count and time word on the pages, with its source and re-check date | `_build/freshness.json`, checked by `_build/tools/test_fresh.py`: section 11. |
| Things outside the repo | Josef's Gmail (form emails, list sign-ups), the Cloudflare dashboard, Josef's private notes vault (fulfillment steps, voice pass and intent audit records, the private word list for the build log). |

**The repository is public.** Write nothing personal into it: no client names, no people's names except Josef Stephens, no travel or schedule details. The nonprofit client is always "a Sonoma County children's nonprofit".

---

## 2. Set up a machine (once)

You need:

1. **git** and a **full clone** (not shallow). `tools/test_board.py` reads old commits and fails on a shallow clone. If you cloned with `--depth`, run `git fetch --unshallow origin`.
2. **Python 3** (3.11 or newer works; 3.13 was used to check this file) with **Pillow** (`pip install pillow`, for the share cards) and **Playwright** (`pip install playwright`, for the tests).
3. **Node.js** (22 works). No npm packages are needed for the build. `npx wrangler` is only for the optional Cloudflare preview.
4. **A Chromium for Playwright.** Run `python -m playwright install chromium` once. On a Linux box that already has browsers in `/opt/pw-browsers`, install the Python `playwright` version that matches them instead (check the folder name: `chromium-1243` matched Playwright 1.63.0), or the tests stop with "Executable doesn't exist".

Windows works too: every past job ran there. Use `python` instead of `python3`, and keep LF line endings when copying built files to the root (git stores LF).

---

## 3. Build, test, publish

All commands run from `_build/` unless they say otherwise. The order matters. This exact sequence was run on Dec 11, 2026 and rebuilt every root file byte for byte (only `work.html`'s build date differed, which is expected: see "Dates" below).

### 3a. Build

```sh
cd _build

# Pages written by their own scripts (edit the .py or .json, never the page)
cd tools
for t in aikey studio samples terms shotlist captions receipt scaler voicecheck checkup; do
  python3 $t.py .. || break
done
cd ..

# The six pipeline steps (README steps 2 to 6c)
node dump.js canvas /tmp/vals.json
python3 build.py canvas out /tmp/vals.json
python3 enhance.py out
python3 plain.py out
python3 intent.py out
python3 voice2.py out
python3 final.py out
python3 theme.py out out-themed
```

Any step that fails stops the build and names what failed. Do not work around it: read the message, then the matching part of `_build/README.md`.

**Share cards.** If a page's `<h1>` or meta description changed, redraw the cards after the build: `python3 tools/og.py out`, then rebuild from `enhance.py` on. A new page needs a card at `assets/og/<page>.png` before `enhance.py` will copy it in.

### 3b. Copy to the root

**The root is copied from `out-themed/`, not `out/`.** Copy only the files your change meant to touch, then confirm that every other file is byte for byte the same:

```sh
cd out-themed
for f in *; do [ -f "../../$f" ] && { cmp -s "$f" "../../$f" || echo "DIFF $f"; }; done
```

Every `DIFF` line must be a page you meant to change. If something else differs, stop and find out why before copying.

**Dates.** `studio.py` stamps `work.html` with the day it runs (Los Angeles time). On a day with no new build log line, `work.html` differs only in that stamp and `data-built`. Leave the committed `work.html` alone unless the job is about the Work page.

### 3c. Test

Quick checks (seconds, no browser):

```sh
python3 tools/test_queue.py        # QUEUE.md under 120,000 bytes, archive is tidy
python3 tools/test_board.py        # build log guard (needs a full clone)
python3 tools/test_holidays.py     # holiday notes in the build log
node worker/test_intake.mjs        # the form Worker, both copies, no network
node worker/test_checkup.mjs       # the Checkup Worker, no network
python3 tools/test_sec.py          # the forms' bot check and the security headers, in a browser (after a build, 3 minutes)
python3 tools/test_fresh.py        # every date, count and time word is listed (after the copy to the root; section 11)
```

The browser suite (several minutes), from the **repo root**, after a build so `_build/out/` exists:

```sh
python3 _build/run_tests.py              # everything, in parallel
python3 _build/run_tests.py --only T-30  # one section
python3 _build/run_tests.py --list       # section ids
```

It ends with `<passed>/<total> passed` and lists every failure.

**Compare against `main`, not against zero.** The suite does not pass 100% on today's `main`. On Dec 11, 2026, in a fresh cloud machine, a build of `main` gave 2109 of 2718: most failures were in the older sections (T-17 to T-35) that compare pages with earlier builds the site has since moved past, and some came from hosts that machine could not reach (Google Fonts, cdnjs for the accessibility checker). Recent jobs (T-64 on) checked their own changes with the quick checks plus the steps their job named. So:

1. Build `main` in a scratch clone and run the suite. Save the failure list (it is also in `dj-test-results.json` in the system temp folder).
2. Build your branch and run it again.
3. Your change is fine only if it adds no new failure. Name both counts in the Receipt.

Rules:

- **Never edit a test's expectations to make a failure pass.** Only change a test to describe a change the job asked for.
- Add checks for anything new, in a new section at the end of `_build/test_new.py` (see "A new item's checks" in `_build/README.md`).

### 3d. Look

Screenshot every page you changed at **390 px** and **1440 px** wide and actually look at them. No sideways scroll at 390. Nothing cut off, floating or overlapping.

### 3e. Commit and publish

1. Work on a branch, never on `main`. Job branches are named `trip/T-NN`.
2. Stage files by name (`git add path/one path/two`). **Never `git add -A` or `git add .`**
3. Push the branch: `git push -u origin trip/T-NN`.
4. **Going live is Josef's call.** When Josef says "push it", fast-forward `main` to the job branch: `git push origin trip/T-NN:main`. If git refuses because it is not a fast-forward, stop and ask: never force-push `main`. **Never use GitHub's Merge button** on a pull request: it adds a merge commit to `main`, and `main` only ever moves by fast-forward.
5. GitHub Pages republishes within a few minutes. Open the changed pages on dragomansjourney.com to confirm.

`sh _build/publish.sh` builds `dist/` for the Cloudflare hosting that is built but not switched on yet (job T-15). GitHub Pages does not need it today.

---

## 4. The job queue (how changes get made)

Josef writes each change as a numbered job in `_build/trip/QUEUE.md`: a `## T-NN · Title · STATUS` heading, a **Why**, exact steps or **THE WORDS** he approved, a **Done when**, and an empty **Receipt**. A helper does one job per session.

**Statuses:** `READY` (do it), `DONE` (finished), `DONE (build), GATED (x)` (the code is done, it waits on Josef for x), `GATED` (waits on Josef, do not start), `BLOCKED (question)` (a helper stopped and wrote a question in the receipt).

**The house rules** are at the top of `QUEUE.md`. Read them every time. The ones that bite most often:

1. Never push to `main`.
2. Edit the `_build/` sources and rebuild. Never edit only the root files.
3. Run the tests; never weaken one.
4. Look at screenshots at 390 and 1440.
5. Words: no em dashes, plain words, short sentences, every word there for a specific reader. Josef approves every word a visitor sees. **If a job would need a guess about wording, money, people or what goes live, stop**, write the question in the Receipt, set the status to `BLOCKED (question)`, commit and push.
6. Nothing a visitor types leaves their device unless they press a button that says so.
7. Fill in the Receipt (branch, commits, test count, what you looked at, anything Josef must do by hand as numbered steps) and set the status.
8. Keep `QUEUE.md` under 120,000 bytes by moving the oldest finished items, word for word, to the newest archive file.

### The prompt for a non-Claude helper

Paste this into Copilot (coding agent or agent mode), Antigravity CLI, or any coding agent with access to the repo:

```
Read _build/RUNBOOK.md first, then the house rules at the top of _build/trip/QUEUE.md.

git fetch --all. List the branches on origin named trip/*. Take the one with the most recent commit date (not the highest number). If there is none, use origin/main. Check it out and read _build/trip/QUEUE.md there, top to bottom. That copy holds the latest statuses.

Do the first item, in file order, whose status says READY. Skip GATED, BLOCKED and DONE items. If an item says READY (build) followed by a GATED part, do the build part only, then set its status to DONE (build), GATED and name the gate.

Cut a branch named trip/<item id> from the branch you just read. Say which item you're doing and which branch you cut from.

Follow the item's steps exactly and every house rule: never push to main, edit the _build sources, rebuild with the pipeline in RUNBOOK.md section 3, run the tests, look at screenshots at 390 and 1440 wide.

This repository is public. Write nothing personal into it.

If anything would need a guess about wording, money, people or what goes live, stop and write the question in the item's Receipt. Set its status to BLOCKED (question), commit and push.

When done: fill in the Receipt, set the status to DONE, commit with explicit file paths (never git add -A), push the branch, and end with a plain summary of 5 lines or fewer: what changed, the test count, and the one thing Josef has to do, if any.
```

### Small recurring chores

- **Log a ship on the Work page** (the nightly build log job does this today; section 10 has the whole job). From `_build/`:
  1. `python3 tools/board_guard.py --deny <private word list> --date YYYY-MM-DD --project <id> --line '<one plain sentence>'` must print PASS. The word list lives outside the repo (section 7) and is never printed or committed.
  2. `python3 tools/board.py add --date YYYY-MM-DD --project <id> --line '<same sentence>'`
  3. Commit exactly `_build/shipped.json`, `_build/work.html` and `work.html`, with the message `board: build log YYYY-MM-DD`. This chore is the one change that goes straight to `main` today, as the nightly job does.
- **Count list sign-ups.** Count the `List:` emails in Josef's Gmail (both "List: <list> · <email>" and "List: <product name>"), each address once per list, write the numbers into each list's `count` in `studio.json`, and rebuild. Counts show on the page at 10 or more.
- **Refresh the AI Key's scam list** only in a job Josef approves. It edits `aikey.json` and its checked date and nothing else.

---

## 5. Things only Josef can do

These are dashboard or account steps no helper can do from the repo. Each one's exact numbered steps are in its job's Receipt in `QUEUE.md`.

| Job | What waits on Josef |
| --- | --- |
| T-12 | Paste the Cloudflare Web Analytics snippet so the visit counter can go on. |
| T-10 | Paste `worker/intake.deployed.js` into the `dj-intake` Worker in Cloudflare (Workers & Pages, dj-intake, Edit code, paste, Deploy). Until then join boxes fall back to email. |
| T-103 | Set up the forms' bot check and rate limit in Cloudflare: section 9f. |
| T-04 | Deploy the `dj-checkup` Worker changes the same way, if any are pending. |
| T-15 | Switch hosting from GitHub Pages to Cloudflare. The security headers (T-103) go live with it: GitHub Pages can't send them. After it, open a page and check that hello@dragomansjourney.com shows and opens an email. |
| T-03, T-05, T-06, T-07, T-13, T-14, T-28 | Decisions or content only Josef can give. |
| Any job | Say "push it" to put a finished branch on `main`. |

**After any change to `worker/intake.js`:** make the same change in `worker/intake.deployed.js` (the one-line file Josef pastes) and run `node worker/test_intake.mjs`. A Worker change is not live until Josef pastes and deploys it.

---

## 6. When something breaks on the live site

1. **A page looks wrong after a push.** Find the last good commit on `main` (`git log --oneline -10`). Make a branch, `git revert <bad commit>`, push the branch, and ask Josef to say "push it". Do not force-push `main`.
2. **Forms stop arriving.** Open the Cloudflare dashboard, Workers & Pages, `dj-intake`, and check its logs. The site's forms fall back to opening an email, so visitors can still reach Josef. Forms never send from a preview address, only from the real site's address. The full checklist is section 9d.
3. **Website Checkup stops answering.** Same, for the `dj-checkup` Worker. Its address is set once in `tools/chrome.py` (`checkup_url()`). If "Would you sign it?" says its count didn't answer, open the `dj-count` address (section 9e): it says what's wrong.
4. **The build stops with a color it doesn't know.** `theme.py` refuses unknown colors on purpose. Give the color a role in `theme.py` and note it in the Receipt.
5. **The build stops naming a voice or intent edit that missed.** A word on the page changed under an approved edit. Read the edit's ID in `voice2.py` or `intent.py` and fix the source, never delete the edit to get past it.

---

## 7. Fulfillment (paid work)

**This repository is public, so how paid work is fulfilled is not written here.** The steps (agreements, order forms, invoicing, payment, delivery for each offer, and the tools used) live in Josef's private notes vault. Any helper doing fulfillment work reads them there, or asks Josef. Never copy them into this repository.

What the repository itself does for paid work: a visitor fills in the call, briefing, start (Blueprint) or drop-in form, and the `dj-intake` Worker emails it to Josef with the subject "Call request", "Briefing request", "Blueprint request", "Drop-in list" or "List: ...", and Reply-To set to the visitor. If the Worker is down, the form opens the visitor's email app instead, so the same request still arrives. What the offers are and cost is on `local.html` and `terms.html`, from `terms.json` and the voice pass.

---

## 8. Instruction files for each helper

The same rules are mirrored for each AI so any of them starts with them loaded:

- **GitHub Copilot**: `.github/copilot-instructions.md` (Copilot Chat on github.com, in VS Code and Visual Studio, the Copilot coding agent and Copilot CLI read it on their own).
- **Google's helper**: `_build/GEMINI.md`. Google replaced Gemini CLI with Antigravity CLI in June 2026. Don't count on the file loading by itself: the prompt in section 4 names it, so paste that prompt first.
- **Claude Code**: `_build/trip/RUN.md` and the house rules in `QUEUE.md`, as before.

None of these files sit at the repository root on purpose: GitHub Pages publishes root `.md` files as pages, and `publish.sh` ships every root file.

When a house rule changes in `QUEUE.md`, change it in all three places in the same commit.

---

## 9. The form Worker, `dj-intake`

### 9a. What it is

- One Cloudflare Worker named `dj-intake`, on Josef's Cloudflare account, at `https://dj-intake.stephens-josef.workers.dev/`. It is not deployed from this repository: there is no Wrangler file for it. Josef pastes the code into the Cloudflare dashboard.
- The code is `_build/worker/intake.js` (readable) and `_build/worker/intake.deployed.js` (the one-line copy that gets pasted). Both behave the same: `node _build/worker/test_intake.mjs` runs them side by side and fails if they differ.
- The call, briefing, start (Blueprint) and drop-in forms and every join box on the Work page post JSON to it: `form` (which form), `fields`, `website` (a hidden box only bots fill) and `ms` (how long the form was open).
- It accepts posts only from the site's own addresses (the `ORIGINS` list at the top of `intake.js`), checks the fields, and emails them through a **Send email binding named `SEB`**. The email goes to Josef's inbox (the `TO` line), from `intake@dragomansjourney.com` (the `FROM` line), with Reply-To set to the visitor.
- Since T-103 it can ask for a bot check (Cloudflare Turnstile) and always limits how many forms get through. Both are set up in Cloudflare: section 9f.
- What it needs to work, all in the Cloudflare dashboard, none in this repository:
  1. **Email Routing turned on for dragomansjourney.com** (Cloudflare holds the domain).
  2. **Josef's inbox verified as an Email Routing destination address.** A Send email binding can only send to a verified destination.
  3. **The `SEB` binding on the Worker**, of type Send email, pointing at that destination address.
- It holds no secret and no API key. Nothing to rotate.
- Its address appears in `_build/enhance.py`, `_build/tools/studio.py` and `_build/test_new.py`, and from them in `call.html`, `briefing.html`, `start.html` and `work.html`. If the Worker ever gets a new address, change it in those three source files and rebuild (section 3).

### 9b. Check that it is running

1. Open `https://dj-intake.stephens-josef.workers.dev/` in a browser. It should say `dj-intake is running`, then whether the bot check and the rate limit are on (section 9f). That proves the Worker is deployed, not that email works.
2. To prove email works, use the live site, not a preview or the `workers.dev` address (those are refused on purpose): on `https://dragomansjourney.com/work.html`, type your own email in a join box and press its button. It should say "You're on the list", and Josef's inbox should get "List: <list> · <your email>" within a minute or two.

Every test send is a real email to Josef. Use the join box, so it reads as a test and not as a client.

### 9c. Change or redeploy it

**Change the code** (a helper can do this on a branch):

1. Edit `_build/worker/intake.js`.
2. Make the same change, by hand, in `_build/worker/intake.deployed.js`. It is one long line: find the same piece of text and change it the same way.
3. Run `node _build/worker/test_intake.mjs`. It must end with every check passed. Add a check for anything new.
4. Commit both files and the test on the job branch. The change is **not live** until step 5.

**Deploy it** (Josef only, in the Cloudflare dashboard):

5. Copy all of `_build/worker/intake.deployed.js`. Open Cloudflare, **Workers & Pages**, select **dj-intake**, **Edit code**, select all the code in the editor, delete it, paste, **Deploy**.
6. Do 9b.

If something goes wrong in step 5, paste `_build/worker/intake.js` instead: it is the same Worker in readable form and works the same.

**Rebuild it from nothing** (if the Worker was deleted, or the account changed):

1. Cloudflare, **Email Routing** for dragomansjourney.com: make sure it is on and Josef's inbox is listed and verified under destination addresses. If not, add it and click the link in the verification email.
2. **Workers & Pages**, create a Worker named exactly **dj-intake**, so the address stays `dj-intake.stephens-josef.workers.dev`. A different name means a different address (see the last bullet of 9a).
3. Edit code, paste `intake.deployed.js`, Deploy.
4. In the Worker's **Settings**, **Bindings**, add a **Send email** binding. Name it exactly `SEB`. Set its destination to Josef's verified inbox. Save and deploy.
5. Do 9b.

Cloudflare's own page for this binding: "Send emails from Workers" in the Email Routing docs at developers.cloudflare.com. Read it if the dashboard's labels have moved.

### 9d. When forms stop arriving

Visitors can still reach Josef while this is broken: when the Worker fails or does not answer in 20 seconds, the form opens the visitor's email app instead. So this is urgent but not an outage.

Look at what the Worker answers. In the browser, open the site's form page, press F12, Network tab, send the form, and click the request to `dj-intake`:

| Answer | Meaning | Fix |
| --- | --- | --- |
| No answer, or the address does not load | The Worker is gone or renamed. | 9c, "Rebuild it from nothing". |
| `403` `{"error":"origin"}` | The form was sent from an address not in `ORIGINS`: a preview, the `workers.dev` address, or a new domain. | Expected on previews. For a new real domain, add it to `ORIGINS` in both files (9c). |
| `403` `{"error":"check"}` once, then `200` | The bot check doing its job: the page asks Turnstile and sends again. | Nothing. |
| `403` `{"error":"check"}` and the form says it didn't go through | Turnstile couldn't pass: an ad blocker, a very old browser, a bot, or the site's address missing from the Turnstile widget. | If it happens to you on a normal browser, check the widget's hostname (section 9f, step 4). To switch the check off, 9f says how. |
| `429` `{"error":"wait"}` | Over the limit: 20 an hour or 40 a day from one address, 60 a day from one IPv6 network, 150 a day from everyone. | Wait, or raise `ONE_HOUR`, `ONE_DAY`, `NETWORK_DAY` or `ALL_DAY` in both files (9c). |
| `400` `{"error":"form"}`, `"json"`, `"missing <field>"`, `"email"` or `"list"` | The page sent something the Worker does not expect. Usually a page and the Worker are out of step after a change. | Compare the page's form with `FORMS` and `LISTS` in `intake.js`. A new join list must be added to `LISTS` and redeployed. |
| `502` `{"error":"send"}` | The Worker ran but the email could not go out. | Check, in this order: the `SEB` binding still exists with that exact name; Email Routing is still on for the domain; Josef's inbox is still verified as a destination. Then **Workers & Pages**, **dj-intake**, **Logs** (turn on the live log and send the form again) for Cloudflare's own error. |
| `200` `{"ok":true}` but no email | Either it was treated as a bot (the hidden box was filled, or the form was sent within 2.5 seconds of opening, which the Worker answers with ok on purpose and never sends), or the email was delivered and filtered. | Wait 3 seconds before sending a test. Check Gmail's Spam and All Mail for the subject. |

### 9e. The count Worker, `dj-count` (T-89)

It counts how first nights end in "Would you sign it?". It keeps a day, a word and a number. The code is `_build/worker/count.js`; `node _build/worker/test_count.mjs` checks it with no network. Its address, `https://dj-count.stephens-josef.workers.dev/`, is `COUNT_URL` in `_build/signit/page.html`.

**It's set up** (Dec 22, 2026). To make it again (Josef only, about 5 minutes):

1. Open https://dash.cloudflare.com/?to=/:account/workers/d1 and select **Create Database**. Name it `dj-count`. Select **Create**.
2. Open https://dash.cloudflare.com/?to=/:account/workers-and-pages and select **Create application**, **Start with Hello World!**, **Get started**. Name it exactly `dj-count`. Select **Deploy**.
3. On the new Worker, open the **Bindings** tab. Select **Add binding**, **D1 database**, **Add binding**. Type `DB` as the variable name, choose `dj-count`, and select **Add binding**.
4. Select **Edit code** (the **</>** icon). Select all the code there, delete it, and paste all of `count.js`. Select **Deploy**. If it only offers **Save**, select that, then **Deployments**, **Deploy version**, **Deploy**. Then in **Settings**, **Observability**, untick **Include Invocation logs** and select **Deploy**: those logs can hold visitors' addresses.
5. Open https://dj-count.stephens-josef.workers.dev/. It should say `dj-count is running. Nights counted: 0`. Opening it the first time makes the table, so don't skip this.

**Read it:** open the same address. It shows the totals, then each day. The count can be padded by somebody with time on their hands, so look for a day that jumps before publishing a number.

**Start over at zero:** Cloudflare, D1, `dj-count`, **Console**, run `DELETE FROM nights;`.

### 9f. The bot check and the rate limit (T-103)

**What a visitor sees:** nothing new, almost always. The first press of a send button asks Cloudflare Turnstile whether this is a person, and the form goes. Now and then Turnstile wants one click, and its box shows by the button. If it can't pass, the form says "That didn't go through, but your answers are still here. Try again, or send them by email", so nobody is locked out. Nothing loads from Cloudflare before that press.

**What Josef sees:** open https://dj-intake.stephens-josef.workers.dev/. It says if each one is on.

**Set it up** (Josef only, about 10 minutes, in this order; the forms keep working after every step, but do them all in one sitting, since a bot can use up the day's 150 until the check is on):

1. The pages with T-103 in them must be live first. An older page can't answer the check, so its form would only offer email.
2. Deploy `intake.deployed.js` the usual way (9c, step 5). The Worker's address should now show a **Bot check** line and a **Rate limit** line.
3. The rate limit's memory: open https://dash.cloudflare.com/?to=/:account/workers/d1, select **Create Database**, name it `dj-intake`, select **Create**. Then **Workers & Pages**, **dj-intake**, **Bindings**, **Add binding**, **D1 database**, **Add binding**. Type `DB` as the variable name, choose `dj-intake`, select **Add binding**. The address should say `Rate limit: on`.
4. The bot check's two keys: open https://dash.cloudflare.com/?to=/:account/turnstile and select **Add widget**. Name it `Site forms`, add the hostname `dragomansjourney.com`, choose **Managed**, leave pre-clearance off, select **Create**. Keep that page open: it shows a sitekey and a secret key.
5. **Workers & Pages**, **dj-intake**, **Settings**, **Variables and Secrets**, **Add**. Type **Text**, name `TURNSTILE_SITEKEY`, value the sitekey. Select **Add variable**: type **Secret**, name `TURNSTILE_SECRET`, value the secret key. Select **Deploy**. The secret goes nowhere else: not in this repository, not in a chat.
6. The address should say `Bot check: on`. Then send yourself one call request from https://dragomansjourney.com/call.html and look for "Call request" in the inbox.

**Switch the bot check off:** delete `TURNSTILE_SITEKEY` in the same place and select **Deploy**. The forms go back to working without it, and no page changes.

**What is kept:** counts by hour and day, under a scrambled code made from the sender's address. Once `TURNSTILE_SECRET` is set, nobody can turn the code back into an address. The first send after a day ends clears that day. If Cloudflare's check or the database is down, forms still go through; the email then says the check couldn't run.

---

## 10. The nightly build log job

### 10a. What it is and where it runs

- **It is not in this repository and not a GitHub Action.** It is a scheduled task in Josef's Claude account named **DJ build log nightly**. It runs every night at **9:47 PM Los Angeles time** in a Claude cloud session. Josef manages it in Claude's list of scheduled tasks. Its full prompt is kept there and copied in Josef's private vault.
- Each night it reads what shipped that day across Josef's products from Josef's **private vault** (his daily log, session logs, and the Deepcuts briefs and queue), drafts at most 3 plain one-sentence lines, filters them, adds the survivors to the Work page's build log, and pushes **straight to `main`** with the commit message `board: build log YYYY-MM-DD`. It is the one job allowed to skip the "push it" step.
- Since T-78 (Dec 15, 2026), `board.py` also refreshes Local's "<n> things shipped since <date>" line in the root `local.html` (that one line's number and date, nothing else), so the nightly commit may include `local.html`. If that line isn't on Local exactly once, `board.py` stops and puts every file back.
- Every night, whether or not a line went in, it also runs `python3 tools/test_fresh.py --due` from `_build/` and puts its `DUE` lines in its notification. It does not act on them: re-checking is the monthly job's (section 11).
- It then writes a run log in the private vault and sends Josef a short notification with the lines that went live and any `DUE` lines.
- On a day with nothing that passes, it commits nothing. A missing night costs nothing: the log just has no line that day.

### 10b. What it needs

1. A clone of this repository with push access to `main`, and a clone of Josef's private vault.
2. **Python 3, standard library only.** `tools/board_guard.py` and `tools/board.py` need no Pillow, Playwright, Node or network.
3. **The deny list** (private words and phrases that must never appear on the log) and **the pulled list** (lines taken down for good, so they never come back). Both live in Josef's private vault, never in this repository: `board_guard.py` refuses a deny file that sits inside the repo, and refuses to run with an empty or missing one.
4. A second reader for each line: in the job, a fresh AI reviewer that has seen nothing else. Without one, Josef reads each line himself.

### 10c. The rules the job follows

- Lines only about Josef's products: Bird League (`birdleague`), Deepcuts (`deepcuts`), Birdsighted (`birdsighted`), the nonprofit's cooking app (`kids`), the free tools (`tools`), ChuckleFits (`chucklefits`), the album (`album`). **Never a line about dragomansjourney.com itself** (its pages, menu, layout, or the build log).
- Only things that are live, or on testers' phones, that day. Not built-but-not-shipped, not plans.
- One plain sentence, 25 to 120 characters, ending in a period, saying what a person can now do or see. No names but Josef's, no client's name, no child, no tester, no money, no build or version numbers, no commit ids.
- At most 3 lines a day, counting lines already there for that day.
- **When in doubt, leave it out.** A missing line costs nothing; a wrong one is public.

### 10d. Run it by hand, or with another AI

Run each command on its own. From a full clone of this repository, on `main`:

```sh
git fetch origin main
git checkout -B main origin/main
cd _build
```

For each line (at most 3):

1. Check it: `python3 tools/board_guard.py --deny <deny list in the vault> --pulled <pulled list in the vault> --date YYYY-MM-DD --project <id> --line '<the line>'`. It must print `PASS`. If it prints reasons, rewrite the line or drop it. Never print or paste the deny list anywhere.
2. Have a second reader check it (Josef, or an AI that has seen nothing else), with this question: "This line will appear on a public website's build log with no human looking first. (1) Would a stranger understand what changed? (2) Does it name, hint at or let someone work out a person, a client, a child, a tester, money, a health or private matter, or an inside joke? (3) Is it true to where it came from, claiming nothing more? (4) Is it about one of the owner's products, not the website? Keep it only if 1 is yes, 2 is no, 3 is yes and 4 is yes."
3. Add it: `python3 tools/board.py add --date YYYY-MM-DD --project <id> --line '<the line>'`

Then:

4. `git status --porcelain` must list only `_build/shipped.json`, `_build/work.html`, `work.html` and, when Local's count moved, `local.html` (T-78). `git diff local.html` must show that one count line only. If anything else changed, put it back with `git checkout -- <path>` and stop. Move any `__pycache__` folder the tools made out of the repository.
5. `git add _build/shipped.json _build/work.html work.html`, and `git add local.html` when step 4 listed it
6. `git commit -m "board: build log YYYY-MM-DD"`
7. `git push origin main`. Fast-forward only. If it is rejected, stop: someone else pushed. Never force.
8. `git ls-remote origin refs/heads/main` must show your commit. GitHub Pages updates the Work page within a few minutes.
9. `python3 tools/test_fresh.py --due` (from `_build/`). Put every `DUE` line in the notification. Do not act on them.

Use the date in Los Angeles. A helper running this should be given the vault's daily log for that day as its only source of what shipped, and this section as its rules.

### 10e. When it goes wrong

| What you see | Meaning | Fix |
| --- | --- | --- |
| No `board: build log` commit for a night | Either nothing passed (normal), or the job did not run. | Check the run log in the vault and the task's run history in Claude. If Claude is down, run 10d by hand or skip the night. |
| The notification says it stopped at the guard | The deny file is missing or empty. The guard fails closed on purpose. | Restore the deny list in the vault. Never point the guard at an empty file to get past it. |
| `board.py` stops saying a Studio page appeared or went | A product's gate or join list changed since the last full build. | Run a full build on a branch (section 3), then Josef says "push it". Then the job works again. |
| The push was rejected | `main` moved during the run. | Run 10d again from the first step. Never force-push. |
| A line on the live site is wrong | Josef says "pull it" and gives the line. That is his OK to change `main` the same way the job does. | From `_build`: `python3 tools/board.py remove --date YYYY-MM-DD --project <id> --line '<exact line>'`, then steps 4 to 8 of 10d with the message `board: pull YYYY-MM-DD`. Add the line to the pulled list in the vault so the job never posts it again. |
| `test_board.py` fails after a change to the tools | The filter or the renderer changed. | Fix the tool. Never loosen a guard rule to let a line through. |
| `board.py: Local's count line not found` | Local's "<n> things shipped since <date>" line is gone or there twice (a job changed Local). | Nothing was written. Fix Local in a full build on a branch (section 3), then Josef says "push it". |

**To pause the job** (for example while the site is being reworked): turn off "DJ build log nightly" in Claude's scheduled tasks. Nothing else depends on it.

---

## 11. Keeping the site fresh

Josef, Dec 14, 2026, reading the live site on his phone: "The 44 things and December 8th, two things that got stale really fast. We need to find all the points that do this, and put in place things that will keep it all fresh." (T-78, FRESH-1.)

**The rule.** A number that can be worked out is worked out every time the thing it counts changes. A claim that can't be worked out is listed with its source and a re-check date. Nothing new that can go stale reaches a page without being listed. A wrong fact is worse than an old one: a re-check that can't confirm a fact asks Josef; it never guesses a new one.

**`_build/freshness.json`** lists every date, count, status and time word ("right now", "for now", "since", "latest", "in testing" and the like) on every public page. Each item has an `id`, its `page`, the line it covers (`text`, a stable part of the visible line, or `pattern`, a regular expression for a family of generated lines such as the build log's dated entries), its `kind`, its `source` and a one-line `why`. The four kinds:

- **live**: worked out by code every time it changes. `how` names the code (Local's count: `studio.log_count()`, written by the full build and `board.py`). No dates.
- **recheck**: a fact someone re-checks by hand. `checked` (YYYY-MM-DD), then `every_days` or `next_due`, and `how` (what to open, what to compare).
- **event**: changes only when something happens (`event`), and `how` the site follows it (Bird League's launch switch, which `tools/test_launch.py` covers; the Terms' updated date, which `test_fresh.py` ties to a hash of `terms.json`).
- **durable**: a dated fact about the past, a form option, a policy term or an example. `why` says which.

**The check.** `python3 tools/test_fresh.py` (from `_build/`, standard library only) reads the built pages at the repo root, or a folder you give it, skipping the moved stubs. It fails on a stale-prone line no item covers (it names the page and the line), on an item whose line is gone ("listed but gone"), and on a Terms change without a new date. `python3 tools/test_fresh.py --due` prints one `DUE` line per recheck item that is due today in Los Angeles (`--today YYYY-MM-DD` for another day) and always exits 0.

**To add an item** (a job that puts a new date, count or time word on a page): add it to `freshness.json` in the same job, with the kind that fits the rule above. Prefer `live`: if the number can be worked out, write the code that works it out.

**To re-check an item by hand:**

1. Run `python3 tools/test_fresh.py --due`.
2. For each `DUE` line, open the sources the item's `source` and `how` name and compare them with the page.
3. If the fact still holds, move the item's `checked` to today (or `next_due` to the next date the source publishes).
4. If it changed, the new words need Josef's yes: write them in the job's report, and change the page's source file only in a job he approves.
5. Rebuild (section 3), run `python3 tools/test_fresh.py`, fill the job's receipt, push the branch. Josef says "push it".

**The monthly re-check.** A scheduled task in Josef's Claude account named **DJ freshness check monthly** runs on the 1st of each month. It runs the steps above on a new `trip/` branch and hands Josef that branch and its report. It never pushes to `main`.
