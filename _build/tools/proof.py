"""The Proof Machine (T-93, Dec 23, 2026): the page that compares an old system's output file with the new system's,
record by record, and writes a one-page report to sign or refuse. Everything is in ../proof/: page.html (words, look,
script), engine/proof.js (reads record layouts and files, matches and compares), engine/samples.js and night.b64 (the
made-up bank it opens on; the balances are the ones ../signit/bank.py printed). Like the game (signit.py) it doesn't go
through the word passes or theme.py. final.py puts the site's bar and menu in and writes it to out/. Its
Content-Security-Policy line blocks every connection from its script, so it never takes the visit counter either.
tools/test_proof.mjs drives the built page; ../proof/tests/ checks the engine. README step 4i."""
import pathlib

SLUG = "proof-machine.html"
SRC = pathlib.Path(__file__).resolve().parent.parent / "proof"
BAR = "<!-- the site's bar and menu: tools/proof.py -->\n"
PARTS = (("/*ENGINE*/", "engine/proof.js"), ("/*SAMPLES*/", "engine/samples.js"), ("/*NIGHT*/", "engine/night.b64"))


def page(bar, css):
    t = (SRC / "page.html").read_text(encoding="utf-8")
    assert t.count(BAR) == 1, SRC
    t = t.replace(BAR, bar).replace("</head>", css + "</head>", 1)   # the first one: the script writes another into the saved report
    for mark, name in PARTS:
        assert t.count(mark) == 1, mark
        t = t.replace(mark, (SRC / name).read_text(encoding="utf-8").replace("</script", "<\\/script"))
    assert "—" not in t, "em dash in " + SLUG
    return t
