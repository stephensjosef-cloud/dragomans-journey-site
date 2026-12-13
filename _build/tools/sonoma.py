"""The Sonoma County page (T-75, FOUND-1, Dec 12, 2026): one honest county page, for an owner who asked a search engine
or ChatGPT who builds AI tools locally. One county page, never a page per town with the names swapped. Not a tool:
no script, not in TOOLS or FREE_TOOLS, no "More free tools" line; it is the second item of the menu's "For small
businesses" group. Every visible word comes from ../sonoma.json, which Josef approved on Dec 12; this file only lays
them out, the way tools/aikey.py lays out the AI Key.

The prices and the two proof lines are not typed here or in sonoma.json: they are Local's, so they can never disagree
with it. This file leaves a marked place for each (an HTML comment, <!--T75:...-->), and final.py (sonoma(), right
after it reads Local's offers) fills them from the built local.html and stops the build if one is missing. final.py
also adds the page's structured data from the business facts it already holds.
Run it as the other page scripts run: cd tools && python3 sonoma.py .."""
from chrome import write, HERO
import html
import json
import pathlib
import re
import sys

D = json.loads((pathlib.Path(__file__).resolve().parent.parent / "sonoma.json").read_text(encoding="utf-8"))


def e(s):
    return html.escape(s, quote=False)


def words(s):
    """A sentence from sonoma.json, with {blueprint} and {busywork} left as marked places for final.py to fill."""
    out = e(s)
    for key in re.findall(r"\{(\w+)\}", s):
        assert key in ("blueprint", "busywork"), "sonoma.json: unknown price {%s}" % key
        out = out.replace("{%s}" % key, "<!--T75:%s-->" % key)
    return out


# The sections read like the Terms page and the AI Key: a display heading, then the body text at 18px, one column.
CSS = r"""
.sosec{display:flex;flex-direction:column;gap:14px}
.sosec h2{font-size:clamp(30px,3.6vw,44px)}
.sosec p{margin:0;max-width:62ch;font-size:18px}
.solist{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:6px;max-width:62ch;font-size:18px}
.solist li{margin:0;padding:8px 0;border-bottom:1px solid #CFC6B2}
.solist li:first-child{border-top:1px solid #CFC6B2}
.solist a{display:inline-flex;min-height:44px;align-items:center}
.sofaq{margin:0;display:flex;flex-direction:column;gap:18px;max-width:62ch}
.sofaq h3{margin:0 0 4px;font-size:20px;line-height:1.3}
.sofaq p{margin:0;font-size:18px}
.soacts{display:flex;flex-wrap:wrap;gap:12px;margin-top:8px}
"""

hero = HERO.format(kick="", h1=e(D["h1"]), badge="", lede=e(D["lead"]))

w, who, cost, faq = D["where"], D["who"], D["cost"], D["faq"]
assert len(w["towns"]) == 9 and all(t in w["p"] for t in w["towns"]), "sonoma.json: the towns must be the nine the page names"

proof = "".join(f'      <li><!--T75:proof {i}--></li>\n' for i in range(len(who["proof"])))
prices = "".join(f'      <li><!--T75:price {i}--></li>\n' for i in range(len(cost["prices"])))
more_words, more_href = cost["more"]
qa = "".join(f"""      <div>
        <h3 id="so-q{i}">{e(q)}</h3>
        <p id="so-a{i}">{words(a)}</p>
      </div>
""" for i, (q, a) in enumerate(faq["qa"], 1))

# The two closing buttons, styled as Local's closing pair: the orange one, then the outlined one (on this light page,
# its outline and text in the light page's line and ink colors, which theme.py turns into Local's).
(b1, h1), (b2, h2) = D["buttons"]
acts = (f'<a href="{html.escape(h1)}" style="display: inline-flex; align-items: center; min-height: 60px; padding: 0 30px; '
        f'background: #E8592B; color: #0E1A17; text-decoration: none; font-weight: 700; font-size: 18px; border-radius: 2px">{e(b1)}</a>\n'
        f'    <a href="{html.escape(h2)}" style="display: inline-flex; align-items: center; min-height: 60px; padding: 0 24px; '
        f'border: 1.5px solid #B9B09C; color: #16201C; text-decoration: none; font-weight: 600; font-size: 18px; border-radius: 2px">{e(b2)}</a>')

BODY = f"""
  <section class="sosec" aria-labelledby="so-where">
    <h2 id="so-where" class="big">{e(w["h"])}</h2>
    <p>{e(w["p"])}</p>
  </section>

  <section class="sosec" aria-labelledby="so-who">
    <h2 id="so-who" class="big">{e(who["h"])}</h2>
    <p>{e(who["p"])}</p>
    <ul class="solist">
{proof}    </ul>
  </section>

  <section class="sosec" aria-labelledby="so-cost">
    <h2 id="so-cost" class="big">{e(cost["h"])}</h2>
    <p>{words(cost["p"])}</p>
    <ul class="solist">
{prices}    </ul>
    <p><a href="{html.escape(more_href)}">{e(more_words)}</a></p>
  </section>

  <section class="sosec" aria-labelledby="so-faq">
    <h2 id="so-faq" class="big">{e(faq["h"])}</h2>
    <div class="sofaq">
{qa}    </div>
  </section>

  <div class="soacts">
    {acts}
  </div>
"""

write(sys.argv[1], "sonoma-county.html",
      title=D["title"],
      description=D["description"],
      h1=D["h1"], lede=D["lead"], hero=hero,
      css=CSS, body=BODY)
