# Gemini instructions: dragomansjourney.com

This repository is the Dragoman's Journey website. Read this file before you change anything (Google replaced Gemini CLI with Antigravity CLI in June 2026, so don't count on it loading by itself). It mirrors the rules the Claude sessions follow, so Gemini works the same way. All paths below are from the repository root.

## The rules (mirrored from the house rules in `_build/trip/QUEUE.md`)

Read `_build/RUNBOOK.md` before any change. It has the setup, the exact build commands, the tests and the publish steps. `_build/README.md` is the full build record; `_build/trip/QUEUE.md` holds the jobs and the house rules, and it wins if this file disagrees.

1. **Never push to `main`.** `main` is the live site (GitHub Pages serves the repo root). Each job commits to its own branch `trip/T-NN`, cut from the newest `trip/*` branch on origin (or `main` if there is none). Going live is Josef saying "push it". The one exception is the daily build log line (`board: build log YYYY-MM-DD`, see RUNBOOK section 4).
2. **Use the pipeline.** Edit the sources in `_build/` (templates, `enhance.py`, `build.py`, `voice2.py`, `final.py`, `theme.py`, `_build/tools/*.py`, the `.json` files). Never edit only the generated files at the root. Rebuild with RUNBOOK section 3, copy from `_build/out-themed/` to the root, and confirm with `cmp` that pages you did not mean to touch are byte for byte unchanged.
3. **Test.** Run the quick checks and `python3 _build/run_tests.py`. The suite does not pass 100% on `main` today, so run it on `main` first and on your branch second: your change must add no new failure (RUNBOOK section 3c). Never edit a test's expectations to make a failure pass, only to describe a change the job asked for. Add checks for anything new in a new section at the end of `_build/test_new.py`.
4. **Look.** Screenshot every changed page at 390 and 1440 px wide and look at them. No sideways scroll at 390.
5. **Words.** Josef approves every word a visitor sees. No em dashes. Plain words, short sentences. Every word is there for a specific reader. Never name the nonprofit client: say "a Sonoma County children's nonprofit".
6. **Nothing leaves the visitor's device** in any tool unless the visitor presses a button that says so.
7. **Stop instead of guessing.** If a job needs a guess about wording, money, people or what goes live, write the question in the job's Receipt, set its status to `BLOCKED (question)`, commit and push.
8. **Receipt.** When done, fill in the job's Receipt (branch, commits, test count, screenshots looked at, anything Josef must do by hand as numbered steps) and set its status.
9. **Queue size.** `_build/trip/QUEUE.md` stays under 120,000 bytes (`python3 _build/tools/test_queue.py`). Move the oldest finished items without an open gate, word for word, to the newest `QUEUE-archive-N.md`.
10. **Git.** Stage files by name. Never `git add -A` or `git add .`. Never force-push. Never use GitHub's Merge button: `main` only moves by fast-forward to a branch Josef approved. One job per commit series.
11. **Public repo.** Write nothing personal: no client names, no people's names except Josef Stephens, no travel or schedule details, no secrets, and no business process (how paid work is fulfilled lives in Josef's private notes). The build log's private word list never enters the repo or the output.
12. **Workers.** After any change to `_build/worker/intake.js`, make the same change in `intake.deployed.js` and run `node _build/worker/test_intake.mjs`. A Worker change is live only after Josef pastes it into Cloudflare.
13. **Do not add files at the repo root** without a job that says so. Every root file is published.

## Picking up a job

Fetch all branches, take the `trip/*` branch with the newest commit date (or `origin/main`), read `_build/trip/QUEUE.md` there, and do the first item whose status says `READY`. Skip `GATED`, `BLOCKED` and `DONE`. End with a summary of 5 lines or fewer: what changed, the test count, and the one thing Josef has to do, if any.
