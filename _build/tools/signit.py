"""Would you sign it? (T-88, Dec 22, 2026): the playable page behind Exhibit C. A visitor is at a made-up bank at
2:00 AM with a perfect test report, checks what they like, then signs or doesn't; the ending shows who got paid.
The whole page is ../signit/page.html, words, drawing and script. It doesn't go through the word passes or theme.py,
because its colors change with the time of night. final.py puts the site's bar and menu in and writes it to out/.
Its numbers were printed by ../signit/bank.py, which runs the public repo's COBOL and AI Java on a made-up bank; its
share card is drawn by tools/signit_card.mjs. tools/test_signit.mjs plays every ending. README step 4h."""
import pathlib

SLUG = "would-you-sign-it.html"
SRC = pathlib.Path(__file__).resolve().parent.parent / "signit" / "page.html"
BAR = "<!-- the site's bar and menu: tools/signit.py -->\n"


def page(bar, css):
    t = SRC.read_text(encoding="utf-8")
    assert t.count(BAR) == 1 and t.count("</head>") == 1, SRC
    assert "—" not in t, "em dash in " + SLUG
    return t.replace(BAR, bar).replace("</head>", css + "</head>")
