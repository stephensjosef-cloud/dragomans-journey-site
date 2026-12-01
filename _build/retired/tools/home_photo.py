#!/usr/bin/env python3
"""Josef's face on the home page's first screen (T-57, Dec 1, 2026).

    python3 tools/home_photo.py assets/josef-home.jpg

Run from _build/. A square crop of assets/josef.jpg (the same photo Local's About shows),
his face and cap, scaled to 240 by 240 so it stays small: the home page draws it at most
112 px wide, so 240 covers a 2x screen. No new photo, only a smaller copy of the one the
site already has. Needs Pillow. Move the old file aside before redrawing.
"""
import pathlib
import sys

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent.parent      # _build/
SRC = HERE / "assets" / "josef.jpg"                         # 960 by 1200
BOX = (385, 70, 765, 450)                                   # left, top, right, bottom: his face and cap, square
SIZE = 240


def main(out):
    out = pathlib.Path(out)
    if out.exists():
        raise SystemExit(f"{out} exists: move it aside first")
    img = Image.open(SRC).convert("RGB").crop(BOX).resize((SIZE, SIZE), Image.LANCZOS)
    img.save(out, "JPEG", quality=85, optimize=True, progressive=True)
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main(sys.argv[1])
