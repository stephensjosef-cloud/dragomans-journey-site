"""POLISH (the guard catches it first). board.py add takes a date in the future. On 2026-12-07, adding a line dated
2026-12-20 puts it on work.html as the newest line, dated Dec 20, and the count goes up by one while the week bars
(which stop at this week) don't, so the count and the bars disagree. board_guard.py refuses future dates, so the
nightly is safe; a hand-run board.py add is not. Runs in a scratch copy.
Exits 1 while board.py add accepts a future date."""
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import copy, board, work_text, fail, ok
f = copy()
line = "Bird League added a winter count for every league in the app."
rc, out = board(f, ["add", "--date", "2026-12-20", "--project", "birdleague", "--line", line], "2026-12-07")
if rc != 0:
    ok("board.py add refused the future date")
t = work_text(f)
m = re.search(r"(\d+) things finished since", t)
if line in t:
    fail("board.py add on Dec 7 published a line dated Dec 20 (count now %s)" % (m.group(1) if m else "?"))
ok("the future line did not reach the page")
