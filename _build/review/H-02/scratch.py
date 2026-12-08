"""H-02 helper for the build log repros: every one runs in a scratch copy of the repo, never in it.

    copy()                      -> a temp folder holding the repo's files (no .git); the repo is never written
    board(folder, args, today)  -> runs tools/board.py there with Los Angeles "today" pinned; (exit code, output)
    guard(folder, args, today)  -> runs tools/board_guard.py there the same way
    work_text(folder)           -> the root work.html's visible words, tags stripped
    fail(msg) / ok(msg)         -> print one line and exit 1 (bug there) or 0 (fixed)
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[3]


def copy():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="h02-scratch-"))
    dst = tmp / "repo"
    shutil.copytree(REPO, dst, ignore=shutil.ignore_patterns(".git", "__pycache__", "node_modules"))
    return dst


RUN = r'''
import datetime, sys, runpy
sys.path.insert(0, "tools"); sys.path.insert(0, ".")
import studio
day = datetime.date.fromisoformat(sys.argv[1])
studio.la_today = lambda: day
tool = sys.argv[2]
sys.argv = [tool] + sys.argv[3:]
mod = runpy.run_path(tool, run_name="h02")
rc = mod["main"]()
sys.exit(rc or 0)
'''


def _run(folder, tool, args, today):
    p = subprocess.run([sys.executable, "-c", RUN, today, tool] + list(args), cwd=folder / "_build",
                       capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return p.returncode, (p.stdout + p.stderr)


def board(folder, args, today):
    return _run(folder, "tools/board.py", args, today)


def guard(folder, args, today):
    return _run(folder, "tools/board_guard.py", args, today)


def deny_file(words):
    d = pathlib.Path(tempfile.mkdtemp(prefix="h02-deny-")) / "deny.txt"
    d.write_text("\n".join(words) + "\n", encoding="utf-8")
    return str(d)


def work_text(folder):
    t = (folder / "work.html").read_text(encoding="utf-8")
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))


def fail(msg):
    print("FAIL " + msg)
    sys.exit(1)


def ok(msg="bug not present"):
    print("ok   " + msg)
    sys.exit(0)


TODAY, DATE = "2026-12-08", "2026-12-07"


def published(line, msg, project="birdleague", deny_words=("Acme",), pulled=None):
    """Run a line through the nightly's steps in a scratch copy: board_guard.py first, then, if it says PASS,
    board.py add. Exit 1 (bug there) if the line reached work.html; exit 0 if the guard refused it."""
    f = copy()
    args = ["--deny", deny_file(deny_words), "--date", DATE, "--project", project, "--line", line]
    if pulled is not None:
        p = pathlib.Path(tempfile.mkdtemp(prefix="h02-pulled-")) / "pulled.txt"
        p.write_text(pulled, encoding="utf-8")
        args += ["--pulled", str(p)]
    rc, out = guard(f, args, TODAY)
    if rc != 0:
        ok("the guard refused it: " + out.strip().replace("\n", " | ")[:160])
    rc, out = board(f, ["add", "--date", DATE, "--project", project, "--line", line], TODAY)
    page = (f / "work.html").read_text(encoding="utf-8")
    if rc == 0 and (line.strip() in page or line.strip() in work_text(f)):
        fail(msg + " (guard PASS, then on work.html)")
    ok("not published (board.py add exit %d)" % rc)
