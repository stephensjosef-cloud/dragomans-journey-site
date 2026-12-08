"""BREAKS (the guard). "build number 412" with nothing a person can now do passes board_guard.py; the README's rule
is "no build number without what a person can now do". Runs in a scratch copy.
Exits 1 while the line reaches work.html."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import published
published("Bird League build number 412 went out to every tester.", "a bare build number was published")
