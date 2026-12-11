"""The Terms page (T-70, PLANS-1, Dec 11, 2026): how paid work, the plans and the free tools work, in plain English,
for an owner deciding whether to sign. Not a tool and not in the menu: no script, not in TOOLS or FREE_TOOLS, no "More
free tools" line; every page's footer links it (final.py, terms_footer()). Every visible word comes from ../terms.json,
which Josef approved on Dec 11; this file only lays them out, the way tools/aikey.py lays out the AI Key.
Run it as the other page scripts run: cd tools && python3 terms.py .."""
from chrome import write, HERO
import html
import json
import pathlib
import sys

D = json.loads((pathlib.Path(__file__).resolve().parent.parent / "terms.json").read_text(encoding="utf-8"))


def e(s):
    return html.escape(s, quote=False)


def para(p):
    """A paragraph: a string, or a list of parts where a part is text or [words, link]."""
    if isinstance(p, str):
        return e(p)
    return "".join(e(x) if isinstance(x, str) else f'<a href="{html.escape(x[1])}">{e(x[0])}</a>' for x in p)


# The sections read like the AI Key's: a display heading, then the page's body text at 18px, one column.
CSS = r"""
.tmsec{display:flex;flex-direction:column;gap:12px}
.tmsec h2{font-size:clamp(30px,3.6vw,44px)}
.tmsec p{margin:0;max-width:62ch;font-size:18px}
"""

# Under the h1, the date the words last changed, set as the AI Key sets its checked date; then the line saying who.
updated = f'\n      <p style="margin:0;font-size:15px;color:#C9D2CB">{e(D["updated"])}</p>'
hero = HERO.format(kick="", h1=e(D["h1"]), badge=updated, lede=e(D["who"]))

sections = []
for i, s in enumerate(D["sections"], 1):
    ps = "".join("    <p>" + para(p) + "</p>\n" for p in s["p"])
    sections.append(f"""
  <section class="tmsec" aria-labelledby="tm-{i}">
    <h2 id="tm-{i}" class="big">{e(s["h"])}</h2>
{ps}  </section>
""")
BODY = "".join(sections)

write(sys.argv[1], "terms.html",
      title=D["title"],
      description=D["description"],
      h1=D["h1"], lede=D["who"], hero=hero,
      css=CSS, body=BODY)
