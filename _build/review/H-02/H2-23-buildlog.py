"""BREAKS (the guard). A price with no currency sign and no listed word ("4.99 monthly") passes board_guard.py.
Runs in a scratch copy. Exits 1 while the line reaches work.html."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import published
published("Bird League Pro opened to players at 4.99 monthly.", "a price was published")
