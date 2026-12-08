"""BREAKS (the guard). A denied word with a soft hyphen (U+00AD) inside it passes board_guard.py and is published.
A browser shows no soft hyphen, so the page reads the denied word in full. The deny word here is a placeholder,
"Acme". Run from the repo root: python3 _build/review/H-02/H2-21-buildlog.py (works in a scratch copy).
Exits 1 while the line reaches work.html."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import published
published("Bird League now syncs bird lists with the Ac­me field app.", "a denied word with a soft hyphen was published")
