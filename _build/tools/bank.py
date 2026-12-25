"""Move the bank (T-97, Dec 24, 2026): a made-up bank's nights run on two computers in the visitor's browser, old COBOL and new
Java, and the Proof Machine's engine compares every account after each night. Everything is in ../bank/: page.html (words, look,
script), world.js (makes the customers and each day's business), worker.js (runs a night), cobol/ and java/bank/ (the two
systems) and compiled/ (what build.sh makes of them). The engine is the Proof Machine's own, ../proof/engine/proof.js.
Like the game (signit.py) and the Proof Machine (proof.py) it doesn't go through the word passes or theme.py. final.py puts the
site's bar and menu in and writes it, and the licenses of the libraries inside it, to out/. Its Content-Security-Policy line
blocks every connection from its script, so it never takes the visit counter. tools/test_bank.mjs plays the built page.
README step 4j."""
import base64
import json
import pathlib

SLUG = "move-the-bank.html"
LICENSES = "move-the-bank-licenses.txt"
SRC = pathlib.Path(__file__).resolve().parent.parent / "bank"
BAR = "<!-- the site's bar and menu: tools/bank.py -->\n"
COBOL = ("NB010.cbl", "NB020.cbl", "NB030.cbl", "NB040.cbl", "BANKMAST.cpy", "BANKTRAN.cpy", "BANKCARD.cpy", "BANKTOTL.cpy")
JAVA = ("Bank", "BrokenBank", "Account", "Money", "Rules", "Transaction", "Swap", "MainframeFile", "Paper")   # in the order "Read all the code" lists them


def read(name):
    return (SRC / name).read_text(encoding="utf-8")


def data(x):
    return json.dumps(x, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\!--")


def page(bar, css):
    # Each engine gets its own function in the worker, so none can see another's names. bank.js is a UMD module; cobol.js sets CobolNight.
    java = "(function(){var exports={},module={exports:exports},define;" + read("compiled/bank.js") + "\nself.BankJava=module.exports;})();"
    worker = "\n".join([read("world.js"), read("../proof/engine/proof.js"), read("compiled/cobol.js"), java, read("worker.js")])
    sources = {n: read("cobol/" + n) for n in COBOL} | {n + ".java": read("java/bank/" + n + ".java") for n in JAVA}
    t = read("page.html")
    for mark, text in ((BAR, bar), ("/*WORLD*/", read("world.js")), ("/*SOURCES*/", data(sources)), ("/*WORKER*/", data(worker)),
                       ("/*WASM*/", base64.b64encode((SRC / "compiled/cobol.wasm").read_bytes()).decode())):
        assert t.count(mark) == 1, mark
        t = t.replace(mark, text)
    assert t.count("</head>") == 1, SRC
    t = t.replace("</head>", css + "</head>")
    assert "\u2014" not in t, "em dash in " + SLUG
    return t


def licenses():
    return read("licenses.txt")
