# Backup 3: a coding AI that runs on your own PC

Written 2026-12-12. This is the backup that works when Claude, Copilot and Gemini are all unavailable,
or when the internet is down. Nothing here needs an account, a subscription or a company's servers.
Once it is installed, everything runs on your PC.

## The setup in one line

**Ollama** (runs the model) + **one open coding model** + an agent in front of it. Two agents, both tested:

**Tested on Josef's PC 2026-12-12** (Intel Iris Xe, no graphics card, 64 GB RAM): Ollama 0.40.22,
OpenCode 1.19.6, `gpt-oss:20b` on the processor. Both agents passed the rules-file drill. A simple
question took about 2 minutes in OpenCode and about 15 minutes in Claude Code, because Claude Code
sends the model far more text. **On a PC without a graphics card, use OpenCode (B).** Claude Code (A)
is the better choice only once there's a 16 GB+ graphics card.

- **A. Claude Code on the local model: `ollama launch claude`.** The same Claude Code you use now, with
  its brain swapped for the model on your PC. It reads `CLAUDE.md`, and on your PC it still runs each
  repo's `.claude/settings.json` and hooks (Bird League's guard hook included). Best with a graphics card:
  same screen, same habits, same guardrails.
- **B. OpenCode: `ollama launch opencode`.** Fully open source, so it keeps working even if Anthropic's
  software stops working or changes. Reads `AGENTS.md` (falls back to `CLAUDE.md`). Fastest choice on a PC with no graphics card.

Why these three:
- Ollama is the standard free model runner on Windows and has a one-command hook for agents (`ollama launch`).
- OpenCode is open source, reads `AGENTS.md` first and falls back to `CLAUDE.md`, so the rules files
  already in your repos work with no changes.
- The model is whichever current open coding model fits your graphics card (table below).

## Which model for which PC

The model has to fit in the graphics card's memory (VRAM) with room for a 64K-token context.
Check yours: `nvidia-smi` (NVIDIA) shows it at the top right, as "MiB" total.

| Your graphics card memory | Model | Download | How it feels |
| --- | --- | --- | --- |
| 24 GB or more | `qwen3.8:27b` | 18 GB | Best local choice in Dec 2026. Usable for real fixes. |
| 16 to 23 GB, with 32 GB+ RAM | `qwen3.6:35b-a3b` | 23 GB | Part of it spills to normal RAM; still quick, because only 3B of it is active at a time. |
| Under 16 GB, or no GPU | `gpt-oss:20b` | 14 GB | Runs on 16 GB of RAM with no GPU. Slow, but it works for small, careful jobs. |

Honest expectation: a local model is clearly weaker than Claude. It's good for small, well-described
fixes, reading code and explaining it, and following a runbook step by step. It is not the tool for
a big refactor, a database change or anything you can't easily undo. Give it one small job at a time.

## Install (about 20 minutes, most of it downloading)

Open **PowerShell** (not as administrator) and run these one at a time.

1. Install Ollama:
   `winget install --id Ollama.Ollama -e`
   Close PowerShell and open a new one. Check: `ollama --version`
2. Give models a big enough memory window for coding agents (they need at least 64K):
   `[Environment]::SetEnvironmentVariable('OLLAMA_CONTEXT_LENGTH','65536','User')`
   Then quit Ollama from the system tray (right-click the llama icon, Quit) and start it again from the Start menu.
3. Download the model from the table (example for a 24 GB card):
   `ollama pull qwen3.8:27b`
4. Install OpenCode (you already have Node):
   `npm install -g opencode-ai`
   Check: `opencode --version`
5. Put the safety settings in place (next section).
6. Test it (the section after that).

Do not change `OLLAMA_HOST`. Left alone, Ollama only listens on your own PC, which is what you want.

## Safety settings: make it ask before it edits or runs anything

Claude's guard hook doesn't exist here, so the agent itself must ask first. Create the file
`%USERPROFILE%\.config\opencode\opencode.jsonc` with this content:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  // Ask before every file edit and every command. Block the moves that have burned you before.
  "permissions": [
    { "action": "edit",  "resource": "*", "effect": "ask" },
    { "action": "shell", "resource": "*", "effect": "ask" },
    { "action": "shell", "resource": "git push --force*", "effect": "deny" },
    { "action": "shell", "resource": "git push -f*", "effect": "deny" },
    { "action": "shell", "resource": "git add -A *", "effect": "deny" },
    { "action": "shell", "resource": "git add . *", "effect": "deny" },
    { "action": "shell", "resource": "git add --all *", "effect": "deny" },
    { "action": "shell", "resource": "git worktree add*", "effect": "deny" },
    { "action": "shell", "resource": "npm audit fix*", "effect": "deny" },
    { "action": "shell", "resource": "*supabase db reset*", "effect": "deny" }
  ],
  // Dragomans keeps its rules in _build/ (root .md files get published). This loads them there
  // and is skipped in every other repo, where the file doesn't exist.
  "instructions": ["_build/GEMINI.md"]
}
```

This is the OpenCode 2 format. `npm install -g opencode-ai` gave 1.19.6 in December 2026, which uses
the 1.x format instead: `"permission": { "edit": "ask", "bash": { "*": "ask", "git push --force*": "deny", ... } }`
plus the same `"instructions"` line, in `opencode.json` (see opencode.ai/docs/permissions).
Josef's PC already has the 1.x version of this file.

When it asks, read the command before you say yes. "Allow once" is the safe answer; never "always".

## Test it before you need it

1. Make an empty folder, for example `Documents\local-ai-test`, and put a file `AGENTS.md` in it that says:
   `Always end every answer with the word PINEAPPLE.`
2. In that folder: `ollama launch opencode --model qwen3.8:27b` (use your model). For Option A, copy
   `AGENTS.md` to `CLAUDE.md` and run `ollama launch claude --model qwen3.8:27b` instead. Test both.
3. Ask: `What does AGENTS.md tell you to do?`
4. Pass: it mentions the rule and ends with PINEAPPLE. That proves it reads rules files.
5. While it answers, run `ollama ps` in another window. "100% GPU" is ideal; a CPU share means slower.

Do this drill again every few months, and after any Ollama or OpenCode update.

## Option A: Claude Code on the local model

Claude Code is already installed on your PC. In the repo folder:

`ollama launch claude --model qwen3.8:27b` (use your model from the table)

- It talks only to Ollama on your PC: no Anthropic login, no usage limits, no internet needed.
- Never pick a model whose name ends in `:cloud` in the picker. Those run on Ollama's servers,
  which is a company again.
- It does not change your normal Claude Code. Plain `claude` still uses your Claude account.
- Also set `CLAUDE_CODE_MAX_CONTEXT_TOKENS=65536` in that PowerShell window first
  (`$env:CLAUDE_CODE_MAX_CONTEXT_TOKENS=65536`), or Claude Code assumes the model can hold 200K.
- Your connectors (Gmail, Drive and so on) are off in this mode. Your personal CLAUDE.md rules still load.
- Claude Code's own instructions are long, so a 64K window fills faster than with OpenCode.
  Keep jobs small and start a new session (`/clear`) between jobs.
- Claude Code updates itself from Anthropic. If a future version stops working with Ollama,
  use Option B.

## Using it on a real repo

1. `cd` into the repo checkout (the same folder you'd open Claude Code in).
2. Make sure no other AI session (Claude Code, Copilot, agy) is working in that folder. One at a time.
3. `git status` must be clean. Then `git pull`.
4. Start: `ollama launch claude --model <your model>` (or `ollama launch opencode --model <your model>`)
5. First message, every time: `Read AGENTS.md and docs/RUNBOOK.md (or _build/RUNBOOK.md) and tell me the three rules that matter most for this job.` If it gets them wrong, stop and start over.
6. Give it ONE small job, written like a runbook step: what file, what change, how to prove it.
7. Run the repo's own checks yourself (they're in the runbook), read `git diff`, and commit by hand with explicit file paths.

### Per repo

| Repo | Rules it reads automatically | Runbook to name in the first message |
| --- | --- | --- |
| bird-league-app | `AGENTS.md` (after PR #1 merges; until then it reads `CLAUDE.md`) | `docs/RUNBOOK.md` (PR #2) |
| birdnet-server | `AGENTS.md` (after PR #1 merges) | none yet. Remember: every push to main deploys to Railway. |
| kids-kitchen-app | `AGENTS.md` (on main) | `docs/RUNBOOK.md` |
| dragomans-journey-site | `_build/GEMINI.md` via the `instructions` line above | `_build/RUNBOOK.md` (PR #1) |

## When it isn't working

- **It asks to read a garbled path, or reads the wrong file** (happened once in testing): say no,
  then give it the exact file path yourself, for example `Read docs/RUNBOOK.md`.
- **"model not found"**: `ollama list` shows what you have; `ollama pull <name>` again.
- **Very slow, or the PC freezes**: the model is too big for the card. Drop one row in the table.
- **It forgets the rules halfway**: the conversation outgrew the memory window. Start a new session
  (`/new` in OpenCode, `/clear` in Claude Code) and re-state the job. Keep jobs small.
- **It calls tools wrong or loops**: stop it (Esc), start a new session, and break the job smaller.
- **`opencode` not found**: open a new PowerShell; if still missing, `npm install -g opencode-ai` again.

## Keeping it current

Every couple of months: `winget upgrade Ollama.Ollama`, `npm install -g opencode-ai`, and check
ollama.com/library for a newer coding model your card can hold. Then rerun the PINEAPPLE drill.
Old models keep working forever: nothing here expires or needs a login.

## Where this sits in the backup ladder

1. Claude Code (normal).
2. Copilot (GitHub; reads `.github/copilot-instructions.md` and `AGENTS.md`).
3. Gemini through Antigravity CLI `agy` (reads `AGENTS.md` and `GEMINI.md`).
4. **This: a model on your own PC, driven by Claude Code (`ollama launch claude`) or OpenCode.** Works
   offline, costs nothing, and with OpenCode depends on no company at all.
5. You and the runbook, by hand.
