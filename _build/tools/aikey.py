"""The AI Key (T-67, Dec 8, 2026, AIKEY-1): the AI scams going around right now and the AI words people keep hearing,
in plain English, for a stranger on a phone who is new to AI and a little worried. Not a tool: no script, no form.
Every visible word comes from ../aikey.json, which Josef approved line by line; this file only lays them out. The
monthly refresh edits aikey.json, never this code, and only in a job Josef approves (README step 4f).
Run it as the other page scripts run: cd tools && python3 aikey.py .."""
from chrome import write, HERO
import html
import json
import pathlib
import sys

D = json.loads((pathlib.Path(__file__).resolve().parent.parent / "aikey.json").read_text(encoding="utf-8"))


def e(s):
    return html.escape(s, quote=False)


def a(url, words, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<a href="{html.escape(url)}"{c}>{e(words)}</a>'


# T-68 (AIKEY-2, Dec 8, 2026): the habit is a boxed callout like the scam cards, its top border in place of a left one,
# its heading the size of the section heading; margin-top -2px keeps its gap from the last card at the cards' 16px.
CSS = r"""
.aksec{display:flex;flex-direction:column;gap:18px}
.aksec h2{font-size:clamp(34px,4.4vw,56px)}
.aksec>p{margin:0;max-width:62ch;font-size:18px}
.akcards{display:flex;flex-direction:column;gap:16px}
.akcard{background:#FBF8F1;border:1.5px solid #CFC6B2;border-left:4px solid #C2461B;border-radius:2px;padding:clamp(16px,2.4vw,24px)}
.akcard h3{margin:0 0 10px;font-size:22px;line-height:1.25}
.akhabit h3{margin:0 0 10px;font-size:clamp(34px,4.4vw,56px);line-height:.9}
.akparts{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:8px;max-width:66ch}
.akparts li{margin:0}
.aksrc{margin:6px 0 0;font-size:15px;color:#5A635D}
.aksrc a{display:inline-flex;align-items:center;min-height:44px}
.akhabit{display:flex;flex-direction:column;gap:10px;margin-top:-2px;background:#FBF8F1;border:1.5px solid #CFC6B2;border-top:6px solid #C2461B;border-radius:2px;padding:clamp(16px,2.4vw,24px)}
.akhabit p{margin:0;max-width:62ch;font-size:18px}
.akwords{margin:0;display:grid;grid-template-columns:minmax(0,1fr);gap:0;max-width:72ch;border-top:1px solid #CFC6B2}
.akwords>div{padding:14px 0;border-bottom:1px solid #CFC6B2}
.akwords dt{font-weight:700;margin:0 0 2px}
.akwords dd{margin:0}
@media (min-width:760px){.akwords>div{display:grid;grid-template-columns:minmax(0,15em) minmax(0,1fr);gap:24px}.akwords dt{margin:0}}
"""

checked = f'<p style="margin:0;font-size:15px;color:#C9D2CB">{e(D["checked"])}</p>\n'
hero = HERO.format(kick="", h1=e(D["h1"]), badge="", lede=e(D["intro"]))
assert hero.endswith("    </div>\n")
hero = hero[:-len("    </div>\n")] + "      " + checked + "    </div>\n"

how, give, todo = (e(x) for x in D["labels"])
cards = []
for i, s in enumerate(D["scams"], 1):
    cards.append(f"""    <article class="akcard" aria-labelledby="ak-s{i}">
      <h3 id="ak-s{i}">{e(s["title"])}</h3>
      <ul class="akparts">
        <li><strong>{how}</strong> {e(s["how"])}</li>
        <li><strong>{give}</strong> {e(s["giveaway"])}</li>
        <li><strong>{todo}</strong> {e(s["todo"])}</li>
      </ul>
      <p class="aksrc">{e(D["source_label"])} {a(s["url"], s["source"])}</p>
    </article>
""")
r = D["report"]
report = e(r["before"]) + e(r["between"]).join(a(u, w) for w, u in r["links"]) + e(r["after"])
si = D["scams_intro"]
scams_intro = e(si["before"]) + a(si["link"][1], si["link"][0]) + e(si["after"])   # T-68: the FBI figure links to its report, as the Source links do
words = "".join(f'    <div><dt>{e(t)}</dt><dd>{e(m)}</dd></div>\n' for t, m in D["words"])

BODY = f"""
  <section class="aksec" aria-labelledby="ak-scams">
    <h2 id="ak-scams" class="big">{e(D["scams_h"])}</h2>
    <p>{scams_intro}</p>
    <div class="akcards">
{"".join(cards)}    </div>
    <div class="akhabit">
      <h3>{e(D["habit_h"])}</h3>
      <p>{e(D["habit"])}</p>
      <p>{report}</p>
    </div>
  </section>

  <section class="aksec" aria-labelledby="ak-words">
    <h2 id="ak-words" class="big">{e(D["words_h"])}</h2>
    <dl class="akwords">
{words}    </dl>
  </section>
"""

write(sys.argv[1], "ai-key.html",
      title=D["title"],
      description=D["intro"],
      h1=D["h1"], lede=D["intro"], hero=hero,
      css=CSS, body=BODY)
