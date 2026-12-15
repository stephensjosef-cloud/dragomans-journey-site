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

T-64 (Dec 7, 2026, MERGE-1): Studio folded into Work, so studio.html is a stub that forwards to work.html, and the
two old product pages forward to the same ids there. A meta refresh drops the part after "#", so studio.html's stub
also carries it over with one line of script (studio.html#deepcuts lands on work.html#deepcuts); without script, the
refresh still lands on the page.

T-77 (Dec 14, 2026, MERGE-2): the Sonoma County page folded back into Local, so sonoma-county.html is a stub that
forwards to local.html.
"""
import html

SITE = "https://dragomansjourney.com/"
NAME = "Dragoman's Journey"

# old address -> (new spot, the link's words on the stub)
MOVED = {
    "case-reels.html": ("work.html#reels", "The work"),
    "studio-birdleague.html": ("work.html#birdleague", "The work"),
    "studio-deepcuts.html": ("work.html#deepcuts", "The work"),
    "studio.html": ("work.html", "The work"),
    "sample-report.html": ("sample-blueprint.html#report", "The sample Blueprint"),
    "sonoma-county.html": ("local.html", "The Local route"),   # T-77
}

# Old addresses whose links came with an id after "#" (studio.html#birdleague and the like): the stub keeps it.
KEEP_HASH = ("studio.html",)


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
        + (f'<script>location.replace("{new}"+location.hash)</script>\n' if old in KEEP_HASH else "")
        + f'<meta http-equiv="refresh" content="0; url={new}">\n'
        "</head>\n"
        "<body>\n"
        f'<p>This page moved: <a href="{new}">{html.escape(words)}</a></p>\n'
        "</body>\n"
        "</html>\n"
    )
