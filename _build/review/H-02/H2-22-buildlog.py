"""BREAKS (the guard). A pulled line comes back with zero-width spaces (U+200B) inside three words: the overlap
check against pulled lines sees different words, so it passes, and the page looks identical to the line Josef
pulled. Runs in a scratch copy. Exits 1 while the line reaches work.html."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import published
published("Bird League players can now tr​ade birds with fri​ends near​by.",
          "a pulled line came back with zero-width spaces",
          pulled="2026-12-01|birdleague|Bird League players can now trade birds with friends nearby.\n")
