"""BREAKS (the guard). Two sentences joined by a newline pass board_guard.py's one-sentence rule, which looks only
for . ! or ? before a space. Runs in a scratch copy. Exits 1 while the line reaches work.html."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import published
published("Bird League got a new map for every player\nIt loads twice as fast.", "two sentences were published as one line")
