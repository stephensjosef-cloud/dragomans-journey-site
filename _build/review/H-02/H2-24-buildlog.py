"""BREAKS (the guard). A phone number written with slashes passes board_guard.py (its pattern allows spaces,
brackets, dots and hyphens only). The number used is the site's own. Runs in a scratch copy.
Exits 1 while the line reaches work.html."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import published
published("Bird League's help line is open: call 707/394/8719 any day.", "a phone number was published")
