#!/usr/bin/env python3
"""The Voice Checker's bench (T-81, VOICE-BENCH-1, Dec 18, 2026).

Josef, Dec 17, 2026, after ChatGPT's stress test: "There is so much to learn here, let's learn all of it
correctly". The checker is scored on real human writing (Josef's own raw words) and real AI writing, and on
passages the rules were never tuned on (the held sets).

    python3 tools/test_voice_bench.py [PAGE] [--dev-only] [--live]     (from anywhere; needs git and node)

PAGE defaults to _build/voicecheck.html. It loads the page's script in node (the way tools/test_board.py does),
runs window.voiceCheck on every passage in tools/voice_bench.json and prints the score table, for this page and
for the baseline (the page as it was at BASELINE, before T-81).

An AI mark is a mark from any rule except the vague-word rule (guess) and the swap test (swap): those two are
clarity marks, which fire on human writing by design (real speech leans on "something" and "this thing"). They
are counted and shown, never scored as AI. Sentences are counted with the checker's own split.

The score (exit 1 if any line misses):
1. CLEAN: AI marks at most 1 per 10 sentences, dev and held each.
2. AI (ai_dev plus chatgpt 4 to 9; and ai_held on its own): at least 2 of every 3 passages carry an AI mark, and
   AI marks per sentence are at least 3 times CLEAN's rate (the same part) and at least 0.3.
3. Must catch: each named sentence (or one of a named pair or run) carries an AI mark.
4. Must not mark: no mark of any kind on the named words or sentence.
5. The page's sample: at least 6 of its 7 sentences carry an AI mark, and no fewer AI marks than at BASELINE.
Report only: chatgpt 1 to 3, and with --live every visible line of index.html, local.html, mainframe.html and
work.html that carries an AI mark now and didn't at BASELINE.
--dev-only leaves out the held sets (the rules are tuned with it; the held sets are read once, after tuning).
"""
import json
import pathlib
import subprocess
import sys
import tempfile

TOOLS = pathlib.Path(__file__).resolve().parent
HERE = TOOLS.parent
ROOT = HERE.parent
BASELINE = "872e0e84172fcdf6f8fcffce9ad9954bc255f579"    # origin/main when T-81 was cut
CLARITY = {"guess", "swap"}
LIVE = ("index.html", "local.html", "mainframe.html", "work.html")

HARNESS = r"""
const fs = require('fs');
const html = fs.readFileSync(process.argv[2], 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const src = scripts.find(s => s.includes('window.voiceCheck'));
const els = {};
const el = id => els[id] || (els[id] = {id, hidden: true, textContent: '', innerHTML: '', value: '', handlers: {},
  addEventListener(e, f) { this.handlers[e] = f; }, focus() {}, scrollIntoView() {}});
global.window = global;
global.document = {getElementById: el, querySelectorAll: () => [], addEventListener() {}};
global.djNw = s => s;
eval(src);
const cases = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const out = {};
for (const [k, text] of Object.entries(cases)) {
  const R = window.voiceCheck(text);
  out[k] = R.sentences.map(S => ({text: S.text, marks: S.marks.map(m => ({rule: m.rule, hit: m.hit, at: m.at}))}));
}
const sm = scripts.join('\n').match(/var SAMPLE = ("(?:[^"\\]|\\.)*");/);
out.__sample = sm ? JSON.parse(sm[1]) : null;
console.log(JSON.stringify(out));
"""


def run(page, cases):
    with tempfile.TemporaryDirectory() as t:
        h, c = pathlib.Path(t) / "h.js", pathlib.Path(t) / "cases.json"
        h.write_text(HARNESS, encoding="utf-8")
        c.write_text(json.dumps(cases), encoding="utf-8")
        r = subprocess.run(["node", str(h), str(page), str(c)], capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            raise SystemExit(r.stderr)
        return json.loads(r.stdout)


def baseline_page(tmp):
    p = pathlib.Path(tmp) / "voicecheck-baseline.html"
    p.write_bytes(subprocess.run(["git", "show", f"{BASELINE}:_build/voicecheck.html"], cwd=HERE,
                                 capture_output=True, check=True).stdout)
    return p


def plain(s):
    return s.replace("\u2018", "'").replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')


def ai(S):
    return [m for m in S["marks"] if m["rule"] not in CLARITY]


def clar(S):
    return [m for m in S["marks"] if m["rule"] in CLARITY]


def sets(bench, dev_only):
    """name -> list of (id, text). The scored groups and the report-only one."""
    g = {"clean dev": [(p["id"], p["text"]) for p in bench["clean_dev"] + bench.get("play_clean_dev", [])],
         "ai dev": [(f'ai_dev-{i + 1} {p["kind"]}', p["text"]) for i, p in enumerate(bench["ai_dev"])]
                   + [(p["id"], p["text"]) for p in bench["chatgpt"] if p["scored"]]
                   + [(p["id"], p["text"]) for p in bench.get("play_ai_dev", [])],
         "chatgpt 1-3 (report)": [(p["id"], p["text"]) for p in bench["chatgpt"] if not p["scored"]]}
    if not dev_only:
        g["clean held"] = [(p["id"], p["text"]) for p in bench["clean_held"]]
        g["ai held"] = [(f'ai_held-{i + 1} {p["kind"]}', p["text"]) for i, p in enumerate(bench["ai_held"])]
    return g


def stats(R, items):
    sents = [S for k, _ in items for S in R[k]]
    n_ai = sum(len(ai(S)) for S in sents)
    return {"passages": len(items), "flagged": sum(1 for k, _ in items if any(ai(S) for S in R[k])),
            "sentences": len(sents), "ai": n_ai, "clarity": sum(len(clar(S)) for S in sents),
            "rate": n_ai / len(sents) if sents else 0.0}


def find(R, pid, needle):
    """Index of the sentence in passage pid that holds needle (quotes made straight)."""
    hits = [i for i, S in enumerate(R[pid]) if plain(needle) in plain(S["text"])]
    if len(hits) != 1:
        raise SystemExit(f"bench: {pid}: {needle!r} found in {len(hits)} sentences")
    return hits[0]


MUST_CATCH = [   # (passage, sentences named; any one of them carrying an AI mark counts)
    ("chatgpt-9", ["We are committed to delivering exceptional outcomes through a collaborative, client-centered approach."]),
    ("chatgpt-2", ["Either way, the objective isn't to introduce more complexity.", "It's to make Monday morning a little less chaotic than Friday afternoon."]),
    ("chatgpt-4", ["the biggest problem wasn't the work itself.", "It was that nobody knew which version of the spreadsheet was the right one."]),
    ("chatgpt-7", ["We don't need another dashboard.", "We need fewer things falling through the cracks."]),
    ("chatgpt-7", ["three priorities: accessibility, accountability, and actually getting the work done"]),
    ("chatgpt-9", ["Here's what that actually means:"]),
    ("chatgpt-9", ["we pick up the phone.", "If we don't know the answer, we'll tell you.", "If we make a mistake, we'll fix it."]),
    ("fix-a1", ["It's not about the money.", "It's about doing the job right."]),   # T-84 FIX-SITE-1 F2a
    ("fix-a2", ["We've got you covered."]),   # T-84 FIX-SITE-1 F2b
]


def must_not(R):
    """(label, ok, detail) for each must-not-mark line."""
    out = []
    i = find(R, "chatgpt-5", "null value")
    S = R["chatgpt-5"][i]
    a = plain(S["text"]).index("null value")
    over = [m for m in S["marks"] if m["hit"] and m["at"] < a + len("null value") and a < m["at"] + len(m["hit"])]
    out.append(('chatgpt-5: no mark on "null value"', not over, over))
    i = find(R, "chatgpt-6", "That's the stuff I care about fixing.")
    out.append(('chatgpt-6: no mark on "That\'s the stuff I care about fixing."', not R["chatgpt-6"][i]["marks"], R["chatgpt-6"][i]["marks"]))
    i = find(R, "chatgpt-4", "We spent three weeks trying to automate something")
    sw = [m for m in R["chatgpt-4"][i]["marks"] if m["rule"] == "swap"]
    out.append(('chatgpt-4: no swap test on "We spent three weeks ... eleven minutes ..."', not sw, sw))
    for pid, lab in (("fix-h1", "the FAQ pair"), ("fix-h2", '"Open Monday \u2013 Friday, 7 \u2013 3."')):   # T-84 FIX-SITE-1 F2c, F1
        got = [m for S in R[pid] for m in S["marks"]]
        out.append((f"{pid}: no mark on {lab}", not got, got))
    return out


def must_catch(R):
    out = []
    for pid, names in MUST_CATCH:
        idx = [find(R, pid, n) for n in names]
        got = {R[pid][i]["text"][:40]: [m["rule"] for m in ai(R[pid][i])] for i in idx}
        out.append((f"{pid}: {names[0][:60]}{' ...' if len(names) > 1 else ''}", any(ai(R[pid][i]) for i in idx), got))
    return out


def sample_score(R):
    S = R["__sample_marks"]
    return sum(1 for s in S if ai(s)), len(S), sum(len(ai(s)) for s in S)


def table(label, groups, R):
    print(f"\n{label}")
    print(f"  {'set':<22}{'passages':>9}{'with AI mark':>14}{'sentences':>11}{'AI marks':>10}{'AI/sent':>9}{'clarity':>9}")
    st = {}
    for name, items in groups.items():
        s = st[name] = stats(R, items)
        print(f"  {name:<22}{s['passages']:>9}{s['flagged']:>14}{s['sentences']:>11}{s['ai']:>10}{s['rate']:>9.3f}{s['clarity']:>9}")
    return st


def evaluate(R, groups, st):
    lines = []
    for part in ("dev", "held"):
        if f"clean {part}" not in st:
            continue
        c, a = st[f"clean {part}"], st[f"ai {part}"]
        lines.append((f"1. CLEAN {part}: AI marks per sentence {c['rate']:.3f} <= 0.100", c["rate"] <= 0.1, ""))
        lines.append((f"2. AI {part}: {a['flagged']} of {a['passages']} passages with an AI mark >= 2/3", a["flagged"] * 3 >= a["passages"] * 2, ""))
        lines.append((f"2. AI {part}: AI marks per sentence {a['rate']:.3f} >= 3 x CLEAN {part} ({3 * c['rate']:.3f}) and >= 0.3",
                      a["rate"] >= 3 * c["rate"] and a["rate"] >= 0.3, ""))
    for lab, ok, got in must_catch(R):
        lines.append(("3. must catch " + lab, ok, got))
    for lab, ok, got in must_not(R):
        lines.append(("4. must not mark " + lab, ok, got))
    return lines


def live_lines():
    sys.path.insert(0, str(TOOLS))
    import test_fresh
    out = {}
    for name in LIVE:
        for j, ln in enumerate(test_fresh.page_lines(ROOT / name)):
            out[f"{name}#{j}"] = ln
    return out


def main(argv):
    dev_only, live = "--dev-only" in argv, "--live" in argv
    args = [a for a in argv if not a.startswith("--")]
    page = pathlib.Path(args[0]).resolve() if args else HERE / "voicecheck.html"
    bench = json.loads((TOOLS / "voice_bench.json").read_text(encoding="utf-8"))
    groups = sets(bench, dev_only)
    cases = {k: t for items in groups.values() for k, t in items}
    if live:
        cases.update(live_lines())
    with tempfile.TemporaryDirectory() as t:
        base_page = baseline_page(t)
        B = run(base_page, cases)
        R = run(page, cases)
        B["__sample_marks"] = run(base_page, {"s": B["__sample"]})["s"]
        R["__sample_marks"] = run(page, {"s": R["__sample"]})["s"]
    table(f"BASELINE ({BASELINE[:7]}, before T-81)", groups, B)
    st = table(f"THIS PAGE ({page.name})", groups, R)

    bad = []
    print()
    bst = {n: stats(B, items) for n, items in groups.items()}
    for (lab, ok, got), (_, bok, _) in zip(evaluate(R, groups, st), evaluate(B, groups, bst)):
        print(f"{'ok    ' if ok else 'MISS  '}{lab}   (baseline: {'ok' if bok else 'miss'}){'' if ok else '  -> ' + json.dumps(got)}")
        if not ok:
            bad.append(lab)
    nb, mb, ab = sample_score(B)
    n, m, a = sample_score(R)
    ok = n >= 6 and m == 7 and a >= ab
    print(f"{'ok    ' if ok else 'MISS  '}5. sample: {n} of {m} sentences with an AI mark (>= 6), {a} AI marks (baseline {nb} of {mb}, {ab} marks)")
    if not ok:
        bad.append("5. sample")

    print("\nReport only: chatgpt 1 to 3 (polished AI with no ground truth)")
    for k, _ in groups["chatgpt 1-3 (report)"]:
        for S in R[k]:
            if S["marks"]:
                print(f"  {k}: {[m['rule'] + (':' + m['hit'] if m['hit'] else '') for m in S['marks']]}  {S['text'][:90]}")
    if live:
        print("\nReport only: live lines that carry an AI mark now and didn't at the baseline")
        gained = 0
        for k in cases:
            if "#" in k and k.split("#")[0] in LIVE:
                now = [m for S in R[k] for m in ai(S)]
                was = [m for S in B[k] for m in ai(S)]
                if now and not was:
                    gained += 1
                    print(f"  {k.split('#')[0]}: {[m['rule'] + (':' + m['hit'] if m['hit'] else '') for m in now]}  {cases[k][:120]}")
        print(f"  {gained} line(s)")
    print(f"\n{'BENCH PASSES' if not bad else str(len(bad)) + ' MISSED'}{' (dev only)' if dev_only else ''}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
