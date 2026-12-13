# Runbook: running dragomansjourney.com without Claude

This file is for any helper that is not Claude: GitHub Copilot, Gemini, another AI, or a person. It says how to build, test and publish the site, how the job queue works, and what only Josef can do. How paid work is fulfilled is in Josef's private notes, not here (section 7). Nothing here replaces `_build/README.md` (the full build record) or `_build/trip/QUEUE.md` (the jobs and their house rules). When this file and those two disagree, those two win, and this file should be fixed.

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
| Form handler | `_build/worker/intake.js` and its paste-in twin `intake.deployed.js`. A Cloudflare Worker, `dj-intake`, that emails every form to Josef. |
| Website Checkup tool's backend | `_build/worker/checkup.js`, Cloudflare Worker `dj-checkup`. |
| The build log on the Work page | `_build/shipped.json` (lines), `_build/studio.json` (products), `_build/work.json` (page words), `_build/holidays.json`. |
| Terms page words | `_build/terms.json`. |
| AI Key page words | `_build/aikey.json`. |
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

Paste this into Copilot (coding agent or agent mode), Gemini CLI, or any coding agent with access to the repo:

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

- **Log a ship on the Work page** (the nightly build log job does this today). From `_build/`:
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
| T-12 | Retired by T-73, do not paste. (It was: paste the Cloudflare Web Analytics snippet so the visit counter can go on.) The build stops if `CF_BEACON_TOKEN` and `VISITS_URL` are both set. |
| T-73 | Create the `dj_visits` D1 database, run `worker/visits.schema.sql` in its console, create the `dj-visits` Worker, paste `worker/visits.deployed.js`, bind the database as `DB`, deploy, then paste its workers.dev address to Claude in chat (exact steps in T-73's Receipt in `QUEUE.md`). Until then `VISITS_URL` stays empty and the site records nothing. |
| T-10 | Paste `worker/intake.deployed.js` into the `dj-intake` Worker in Cloudflare (Workers & Pages, dj-intake, Edit code, paste, Deploy). Until then join boxes fall back to email. |
| T-04 | Deploy the `dj-checkup` Worker changes the same way, if any are pending. |
| T-15 | Switch hosting from GitHub Pages to Cloudflare. |
| T-03, T-05, T-06, T-07, T-13, T-14, T-28 | Decisions or content only Josef can give. |
| Any job | Say "push it" to put a finished branch on `main`. |

**After any change to `worker/intake.js`:** make the same change in `worker/intake.deployed.js` (the one-line file Josef pastes) and run `node worker/test_intake.mjs`. A Worker change is not live until Josef pastes and deploys it.

**After any change to `worker/visits.js`:** make the same change in `worker/visits.deployed.js` (the same code on one line, comments out) and run `node worker/test_visits.mjs`, which checks both give the same answers.

---

## 6. When something breaks on the live site

1. **A page looks wrong after a push.** Find the last good commit on `main` (`git log --oneline -10`). Make a branch, `git revert <bad commit>`, push the branch, and ask Josef to say "push it". Do not force-push `main`.
2. **Forms stop arriving.** Open the Cloudflare dashboard, Workers & Pages, `dj-intake`, and check its logs. The site's forms fall back to opening an email, so visitors can still reach Josef. Forms never send from a preview address, only from the real site's address.
3. **Website Checkup stops answering.** Same, for the `dj-checkup` Worker. Its address is set once in `tools/chrome.py` (`checkup_url()`).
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
- **Gemini CLI and Gemini Code Assist**: `_build/GEMINI.md`. Gemini loads it as soon as it reads anything in `_build/`, and the prompt in section 4 names it too. If you start Gemini CLI from the repo root and want it loaded up front, start it from `_build/` instead, or run `/memory reload` after the first file read.
- **Claude Code**: `_build/trip/RUN.md` and the house rules in `QUEUE.md`, as before.

None of these files sit at the repository root on purpose: GitHub Pages publishes root `.md` files as pages, and `publish.sh` ships every root file.

When a house rule changes in `QUEUE.md`, change it in all three places in the same commit.
