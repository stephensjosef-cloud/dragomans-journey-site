"""BREAKS (the guard). A web address whose ending isn't on the guard's list (".ca", also ".page", ".fm", ".uk")
passes board_guard.py. Runs in a scratch copy. Exits 1 while the line reaches work.html."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import published
published("Bird League has a new home on the web at birdleague.ca now.", "a web address was published")
