#!/usr/bin/env python3
"""Pages that moved, and the small page left at each old address (T-57, Dec 1, 2026).

R-03 (Josef ruled it Dec 1) merged four pages into others: the reel case study into Work's reel card (P1),
the two Studio product pages into Studio's own cards (P2), and the sample report into the sample Blueprint (P3).
The site is still served by GitHub Pages, which can't answer with a 301, so each old address keeps a stub
that the build writes from this one list: it forwards at once (meta refresh 0), names its new spot as
canonical, asks search engines not to index it, and shows one line with the link, for anyone whose browser
doesn't forward. publish.sh's 301 lines take over once the site is on Cloudflare.

final.py writes the stubs into out/ after its other work, so no menu, share card, sitemap line or llms.txt
line reaches them; board.py (Studio's rebuild) leaves them where they are. The old templates and share cards
are in _build/retired/, never deleted.
"""
import html

SITE = "https://dragomansjourney.com/"
NAME = "Dragoman's Journey"

# old address -> (new spot, the link's words on the stub)
MOVED = {
    "case-reels.html": ("work.html#reels", "The work"),
    "studio-birdleague.html": ("studio.html#birdleague", "Studio"),
    "studio-deepcuts.html": ("studio.html#deepcuts", "Studio"),
    "sample-report.html": ("sample-blueprint.html#report", "The sample Blueprint"),
}


def stub(old):
    new, words = MOVED[old]
    page = new.split("#")[0]
    return (
        "<!doctype html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{html.escape(NAME)}</title>\n"
        '<meta name="robots" content="noindex">\n'
        f'<link rel="canonical" href="{SITE}{page}">\n'
        f'<meta http-equiv="refresh" content="0; url={new}">\n'
        "</head>\n"
        "<body>\n"
        f'<p>This page moved: <a href="{new}">{html.escape(words)}</a></p>\n'
        "</body>\n"
        "</html>\n"
    )
