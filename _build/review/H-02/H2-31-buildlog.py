"""CONSISTENCY. After the nightly adds a line (board.py add, which rebuilds work.html only), work.html's count goes
up but local.html still says the old number ("37 things shipped since Oct 5"), until the next full build. Local
and Work disagree by one for every nightly line. Runs in a scratch copy.
Exits 1 while a board.py add leaves Local's count behind Work's."""
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import copy, board, work_text, fail, ok
f = copy()
rc, out = board(f, ["add", "--date", "2026-12-07", "--project", "birdleague",
                    "--line", "Bird League added a winter count for every league in the app."], "2026-12-08")
if rc != 0:
    fail("board.py add failed: " + out.strip()[-200:])
w = re.search(r"(\d+) things finished since", work_text(f))
lt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", (f / "local.html").read_text(encoding="utf-8")))
l = re.search(r"(\d+) things shipped since", lt)
if w and l and w.group(1) != l.group(1):
    fail("after one nightly line: work.html says %s things finished, local.html still says %s things shipped" % (w.group(1), l.group(1)))
ok("Local's count moves with Work's")
