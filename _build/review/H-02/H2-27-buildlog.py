"""BREAKS (the guard). An email-like address with no dot after the @ ("tester@gmail") passes board_guard.py: the
email pattern needs a dot and the handle pattern skips a word before the @. Runs in a scratch copy.
Exits 1 while the line reaches work.html."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import published
published("Bird League invites now come from tester@gmail for every player.", "an email-like address was published")
