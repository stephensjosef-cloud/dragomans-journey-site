"""Shared page chrome for the Dragoman's Journey free tools.
Each tool supplies: slug, title, description, kicker, h1 (may contain <br>), lede, css, body, script.
Output is a standalone page written into _build/ (the pipeline copies it to the site)."""
import pathlib, re, sys

# No word alone on a line (T-20 F5, Nov 15, 2026): headings, buttons, chips and form
# labels balance their lines; paragraphs and list items avoid a last word alone.
# One copy for every page: tools/chrome.py puts it in each page it writes, and
# enhance.py puts it in each pipeline page, once.
WRAP_CSS = ("p,li,dd,dt,td,th,span,strong,figcaption{text-wrap:pretty}"
            ":is(h1,h2,h3,h4,button,.btn,.chip,.iq,.filt,label,.label,.lab,.mono,span[style*=\"JetBrains Mono\"]),"
            ":is(h1,h2,h3,h4,button,.btn,.chip,.iq,.filt,label,.label,.lab) :is(span,strong){text-wrap:balance}")

# Line breaking only, no word changes (T-21, Nov 16, 2026).
# G1: a hyphenated pair a visitor reads ("15-minute", "three-month") never breaks at
# its hyphen. The body font has no non-breaking hyphen glyph, so the pair sits in a
# no-wrap span (T-20's pattern for the call link). Only letters or digits joined by
# one or two hyphens (T-23 L1: "year-to-date", "side-by-side"), at most 24 characters;
# longer runs break as before. djNw() below stays at one hyphen: no text a tool script
# writes holds a two-hyphen word.
# G2: in a list joined by " · ", a line never starts or ends with the dot: the dot is
# held to the words on both sides by no-break spaces, so lines break inside an item.
# final.py runs nobreak() last over every finished page; the tool scripts use it (and
# djNw() in the page script) where they write such text themselves.
NOWRAP = '<span style="white-space: nowrap">'
MAX_PAIR = 24
_OPEN = r'(?:[(\["\'“‘]|&(?:quot|#x27|#39|ldquo|lsquo);)*'
_CLOSE = r'(?:[)\]"\'”’.,;:!?…]|&(?:quot|#x27|#39|rdquo|rsquo|hellip);)*'
_POSS = r'(?:(?:[\'’]|&#x27;|&#39;|&rsquo;)s)?'
PAIR_TOKEN = re.compile(r'(?P<pre>' + _OPEN + r')(?P<core>[^\W_]+(?:-[^\W_]+){1,2})(?P<post>' + _POSS + _CLOSE + ')')
DOT_GAP = re.compile(r'[ \t\r\n]+·[ \t\r\n]+')


def keep_pairs(text):
    """Escaped visible text, no tags: each hyphen pair in a no-wrap span."""
    out = []
    for part in re.split(r'(\s+|&nbsp;|&#160;)', text):
        m = PAIR_TOKEN.fullmatch(part) if "-" in part else None
        if m and len(m["core"]) <= MAX_PAIR:
            part = m["pre"] + NOWRAP + m["core"] + "</span>" + m["post"]
        out.append(part)
    return "".join(out)


def keep_dots(text):
    """Escaped visible text, no tags: " · " held to its neighbours."""
    return DOT_GAP.sub("&nbsp;·&nbsp;", text)


def nobreak(text):
    return keep_dots(keep_pairs(text))


# The same rule for text a page script writes (innerHTML only, never the clipboard).
NW_JS = (r"""function djNw(s){return String(s).replace(/(^|[\s(“"'‘])([A-Za-z0-9]+-[A-Za-z0-9]+)(?=$|[\s).,;:!?…”"'’])/g,"""
         r"""function(m,a,b){return b.length>24?m:a+'<span style="white-space: nowrap">'+b+'</span>'})}""")

# T-25 T1: nobreak() itself, for the tabs on local.html and mainframe.html that redraw their
# text (build.py). Without it a tab round trip dropped final.py's spans and held dots, so
# "year-to-date", "DEP-INTEREST-YTD" and "RESULT · REELS" could split again after a switch.
# Same rule, piece for piece: escaped text, split at spaces, one or two hyphens, at most 24
# characters, then " · " held to both neighbours. The page's text is never changed.
NB_JS = (r"""function djNb(s){return String(s).split(/(\s+|&nbsp;|&#160;)/).map(function(p){"""
         r"""if(p.indexOf('-')<0)return p;"""
         r"""var m=p.match(/^((?:[(\["'“‘]|&(?:quot|#x27|#39|ldquo|lsquo);)*)([\p{L}\p{N}]+(?:-[\p{L}\p{N}]+){1,2})((?:(?:['’]|&#x27;|&#39;|&rsquo;)s)?(?:[)\]"'”’.,;:!?…]|&(?:quot|#x27|#39|rdquo|rsquo|hellip);)*)$/u);"""
         r"""return m&&m[2].length<=""" + str(MAX_PAIR) + r"""?m[1]+'<span style="white-space: nowrap">'+m[2]+'</span>'+m[3]:p;"""
         r"""}).join('').replace(/[ \t\r\n]+·[ \t\r\n]+/g,'&nbsp;·&nbsp;')}""")

# The closing call band under each tool (G6): on wide screens the words and the button
# sit as one group, the button on the right, the words filling the rest.
BAND_CSS = ("@media (min-width:800px){section[aria-labelledby=\"more-h\"]{grid-template-columns:minmax(0,1fr) auto!important;column-gap:clamp(48px,6vw,96px)!important}"
            "section[aria-labelledby=\"more-h\"]>div:first-child{max-width:62ch}}")

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Dragoman's Journey</title>
<meta name="description" content="{description}">
<link rel="canonical" href="https://dragomansjourney.com/{slug}">
<meta property="og:title" content="{title} · Dragoman's Journey">
<meta property="og:description" content="{og_description}">
<meta property="og:site_name" content="Dragoman's Journey">
<meta property="og:type" content="website">
<meta property="og:url" content="https://dragomansjourney.com/{slug}">
<meta property="og:image" content="https://dragomansjourney.com/og/{og}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800;900&amp;family=Instrument+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400&amp;family=JetBrains+Mono:wght@400;500;700&amp;display=swap">
<style>
body{{margin:0;background:#F2EDE1}}
*{{box-sizing:border-box}}
[hidden]{{display:none!important}}
a{{color:#A93F17}}a:hover{{color:#16201C}}
::selection{{background:#E8592B;color:#0E1B17}}
.dj{{font-family:'Instrument Sans','Helvetica Neue',system-ui,sans-serif;color:#16201C;font-size:17px;line-height:1.6;-webkit-font-smoothing:antialiased}}
.dj a:focus-visible,.dj button:focus-visible,.dj input:focus-visible,.dj textarea:focus-visible,.dj select:focus-visible{{outline:3px solid #E8592B;outline-offset:3px}}
.wrap{{max-width:1240px;margin:0 auto;padding-left:clamp(16px,4vw,48px);padding-right:clamp(16px,4vw,48px)}}
.big{{font-family:'Big Shoulders Display',Impact,sans-serif;font-weight:800;text-transform:uppercase;line-height:.9;margin:0}}
.mono{{font-family:'JetBrains Mono',ui-monospace,monospace}}
.kick{{font-family:'JetBrains Mono',monospace;font-size:13px;letter-spacing:.1em;color:#F07A4E;text-transform:uppercase}}
.panel{{background:#FBF8F1;border:1.5px solid #CFC6B2;border-radius:2px;padding:clamp(18px,2.4vw,28px)}}
.label{{font-family:'JetBrains Mono',monospace;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#6B716A;margin:0 0 10px}}
.chips{{display:flex;flex-wrap:wrap;gap:8px}}
.chip{{font:inherit;cursor:pointer;min-height:44px;padding:0 16px;border-radius:999px;border:1.5px solid #B9B09C;background:transparent;color:#16201C;font-size:15px;font-weight:600}}
.chip:hover{{border-color:#16201C}}
.chip[aria-pressed="true"]{{background:#16201C;border-color:#16201C;color:#F2EDE1}}
.btn{{font:inherit;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:48px;padding:0 20px;border-radius:2px;border:1.5px solid #16201C;background:#16201C;color:#F2EDE1;font-weight:700;font-size:16px;text-decoration:none}}
.btn:hover{{background:#0E1B17;color:#F2EDE1}}
.btn.hot{{background:#E8592B;border-color:#E8592B;color:#0E1B17}}
.btn.ghost{{background:transparent;color:#16201C}}
.btn.ghost:hover{{background:#EAE3D3;color:#16201C}}
input,textarea,select{{font:inherit;color:#16201C;background:#fff;border:1.5px solid #B9B09C;border-radius:2px;padding:10px 12px;min-height:46px;width:100%}}
textarea{{min-height:140px;resize:vertical;line-height:1.5}}
.private{{font-size:14px;color:#5A635D;margin:0}}
.toast{{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:#16201C;color:#F2EDE1;padding:10px 18px;border-radius:2px;font-weight:700;opacity:0;transition:opacity .2s;pointer-events:none;z-index:20}}
.toast.on{{opacity:1}}
@media (prefers-reduced-motion:reduce){{*{{transition:none!important;animation:none!important}}}}
{wrap_css}
{band_css}
{fold_css}{css}
</style>
</head>
<body>
<div class="dj">

<header style="background:#0E1B17;color:#E9EEE9" class="noprint">
  <div class="wrap">
    <nav aria-label="Main" style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px;padding:26px 0">
      <a href="index.html" style="display:inline-flex;align-items:center;gap:10px;min-height:44px;color:#E9EEE9;text-decoration:none">
        <svg width="28" height="28" viewBox="0 0 34 34" aria-hidden="true"><path d="M4 28 L13 10 L19 20 L23 14 L30 28 Z" fill="none" stroke="#E9EEE9" stroke-width="1.8" stroke-linejoin="round"/><circle cx="23" cy="7" r="2.4" fill="#E8592B"/></svg>
        <span style="font-weight:700;font-size:18px">Dragoman's Journey</span>
      </a>
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:18px;font-size:15px">
        <a href="work.html" style="color:#C9D2CB;text-decoration:none">The work</a>
        <a href="local.html" style="color:#C9D2CB;text-decoration:none">Local Route</a>
        <a href="work.html#free" style="color:#C9D2CB;text-decoration:none">Free tools</a>
        <a href="call.html" style="display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border:1.5px solid #4C5F56;color:#E9EEE9;text-decoration:none;font-weight:600;border-radius:2px">Free 15-min call</a>
      </div>
    </nav>
{hero}  </div>
</header>

<main class="wrap" style="{main_style}">
{body}
{tail}</main>

<footer class="wrap noprint" style="padding-top:28px;padding-bottom:40px;border-top:1px solid #C9C1AE;display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;font-size:14px;color:#5A635D">
  <span>Dragoman's Journey · Santa Rosa, California</span>
  <span style="white-space:nowrap"><a href="mailto:hello@dragomansjourney.com" style="color:#3B4540;display:inline-flex;align-items:center;min-height:44px">hello@dragomansjourney.com</a> · <a href="tel:+17073948719" style="color:#3B4540;display:inline-flex;align-items:center;min-height:44px;white-space:nowrap">707-394-8719</a></span>
</footer>
</div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script>
function djToast(t){{var e=document.getElementById('toast');e.textContent=t;e.classList.add('on');clearTimeout(djToast.t);djToast.t=setTimeout(function(){{e.classList.remove('on')}},1600)}}
function djCopy(text,label){{
  var done=function(){{djToast((label||'Text')+' copied')}};
  if(navigator.clipboard&&navigator.clipboard.writeText){{navigator.clipboard.writeText(text).then(done,fallback)}}else fallback();
  function fallback(){{var ta=document.createElement('textarea');ta.value=text;document.body.appendChild(ta);ta.select();try{{document.execCommand('copy');done()}}catch(e){{djToast('Select it and copy by hand')}}ta.remove()}}
}}
{nw_js}
{fold_js}{script}
</script>
</body>
</html>
"""

# The hero band under the old header, and the main column's spacing: every page chrome.page() writes, unless it
# passes its own hero= and main_style= (T-64: work.html, in Work's own spacing).
HERO = """    <div style="padding:clamp(24px,4vw,52px) 0 clamp(36px,5vw,64px);display:flex;flex-direction:column;gap:16px;max-width:880px">
      {kick}<h1 class="big" style="font-size:clamp(52px,7.4vw,104px)">{h1}</h1>{badge}
      <p style="margin:0;max-width:56ch;font-size:clamp(18px,1.6vw,21px);color:#C9D2CB">{lede}</p>
    </div>
"""
MAIN_STYLE = "padding-top:clamp(32px,4.5vw,56px);padding-bottom:clamp(64px,8vw,112px);display:flex;flex-direction:column;gap:24px"

# The tools, by the names the work page gives them (T-02). Each tool page links the others.
# Website checkup added Nov 12, 2026 (T-04).
# T-33 R20, R21 (Nov 20, 2026): the Busywork receipt first, then the reel engine's two tools;
# the recipe scaler is off the lists (it lives in the kids' app story on the work page, and
# scaler.html stays as it is). This order is the "More free tools" row on every tool page and
# the order of the tools on local.html, which groups the reel engine's pair as work.html does.
# T-35 (Nov 21, 2026, R17): the voice checker joins, linked from day one. The order is R16's:
# the website checkup (still hidden while CHECKUP_URL is empty), the voice checker, the
# Busywork receipt, then the reel engine's pair.
# T-60 (Dec 1, 2026, POLISH-2): each tool has one name, a proper name in Title Case, the same in the menu, on work.html,
# on its own page and in these lists: Busywork Receipt, Caption Fitter, Recipe Scaler, Reel Shot List, Website Checkup,
# Voice Checker, COBOL Field Decoder.
TOOLS = (("checkup.html", "Website Checkup"), ("voicecheck.html", "Voice Checker"),
         ("receipt.html", "Busywork Receipt"), ("shotlist.html", "Reel Shot List"),
         ("captions.html", "Caption Fitter"))


# The website checkup is linked only once it is live (T-20 F2, Nov 15, 2026). The one
# switch is CHECKUP_URL at the top of checkup.py's script: while it is empty, no page
# links to checkup.html or lists it, and the sitemap leaves it out. Every build script
# reads it from there through checkup_url(); nothing else holds a copy.
def checkup_url():
    src = (pathlib.Path(__file__).resolve().parent / "checkup.py").read_text(encoding="utf-8")
    found = re.findall(r"""^var CHECKUP_URL = (['"])(.*?)\1;""", src, re.M)
    assert len(found) == 1, "checkup.py: expected one CHECKUP_URL line, found " + str(len(found))
    return found[0][1].strip()


def checkup_live():
    return bool(checkup_url())


def linked_tools():
    return tuple(t for t in TOOLS if t[0] != "checkup.html" or checkup_live())


# T-23 L4: each tool's name holds one line (G1's no-wrap span), so the line can break only
# between names, and G2 still holds: no line starts or ends with " · ". Each name after the
# first carries its separator in front of it, in a box MT_SEP wide; the list sits MT_SEP
# left of the text column (its first line indented back), inside a box that clips there, so
# the separator in front of a name that starts a new row is outside the box and never shows.
# The label stays with the first name. Same words, same dots, same no-break spaces.
MT_SEP = 20     # px: wider than "&nbsp;·&nbsp;" at 15 px
MT_PAD = 6      # px of room left of the column for a link's focus ring (3 px + 3 px offset)


# T-57 T1 (R-03, Josef ruled it Dec 1, 2026): the "More free tools" line names every other tool page, the recipe
# scaler included, last. TOOLS (the order local.html and work.html read) stays as it is.
MORE_TOOLS_TOO = (("scaler.html", "Recipe Scaler"),)


def more_tools(slug):
    names = [f'<a href="{href}">{NOWRAP}{name}</span></a>' for href, name in linked_tools() + MORE_TOOLS_TOO
             if href != slug]
    sep = (f'<span style="display:inline-block;width:{MT_SEP}px;text-align:center;text-indent:0">'
           '&nbsp;·&nbsp;</span>')
    return (f'<span style="display:block;margin-left:-{MT_SEP}px;text-indent:{MT_SEP}px">'
            f'{NOWRAP}More free tools: {names[0]}</span>'
            + "".join(f'<wbr>{NOWRAP}{sep}{n}</span>' for n in names[1:]) + '</span>')


# Under the tool: the line to the other tools and the dark panel. A page without
# cta_h (the Studio page, T-08) gets neither. A page with more_line and no cta_h (the voice
# checker, T-35, which ends on its own closing line) gets the line only.
MORE_LINE = """  <p class="noprint" style="margin:4px 0 -4px -{mt_pad}px;padding:4px 0 4px {mt_pad}px;overflow:hidden;font-size:15px;line-height:2;color:#5A635D">{more}</p>
"""
TAIL = MORE_LINE + """  <section aria-labelledby="more-h" class="noprint" style="margin-top:16px;background:#16201C;color:#E9EEE9;padding:clamp(26px,4vw,44px);display:grid;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr));gap:20px 48px;align-items:center;border-radius:2px">
    <div style="display:flex;flex-direction:column;gap:10px">
      <h2 id="more-h" class="big" style="font-size:clamp(34px,4.4vw,56px)">{cta_h}</h2>
      <p style="margin:0;font-size:18px;color:#C9D2CB">{cta_p}</p>
    </div>
    <div style="display:flex;flex-wrap:wrap;gap:12px">
      <a href="{cta_href}" style="display:inline-flex;align-items:center;min-height:56px;padding:0 24px;background:#E8592B;color:#0E1B17;text-decoration:none;font-weight:700;border-radius:2px">{cta_btn}</a>{cta2}
    </div>
  </section>
"""


# A folded section (T-18, Nov 13, 2026): a real button with aria-expanded that
# opens and closes the block it controls, closed on load, 48 px tall. A block
# with class "printopen" holds part of the answer, so it prints open.
FOLD_CSS = """.fold{font:inherit;cursor:pointer;display:inline-flex;align-items:center;gap:12px;min-height:48px;padding:0;margin:0;background:none;border:0;color:#A93F17;font-size:16px;font-weight:700;text-align:left;text-decoration:underline;text-decoration-thickness:1.5px;text-underline-offset:5px}
.fold:hover{color:#16201C}
.fold::after{content:'';flex:none;width:8px;height:8px;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:translateY(-3px) rotate(45deg)}
.fold[aria-expanded="true"]::after{transform:translateY(2px) rotate(-135deg)}
@media print{.fold{display:none!important}.printopen[hidden]{display:block!important}}
"""
FOLD_JS = """document.addEventListener('click',function(e){var b=e.target.closest('.fold[aria-controls]');if(!b)return;var o=b.getAttribute('aria-expanded')!=='true';b.setAttribute('aria-expanded',String(o));document.getElementById(b.getAttribute('aria-controls')).hidden=!o});
"""


def page(**k):
    for key in ("css", "script", "badge"):          # badge: right under the h1 (a Studio product's status, T-09)
        k.setdefault(key, "")
    folds = k.pop("folds", False)
    k["fold_css"] = FOLD_CSS if folds else ""
    k["fold_js"] = FOLD_JS if folds else ""
    k["wrap_css"] = WRAP_CSS
    k["band_css"] = BAND_CSS if k.get("cta_h") else ""
    k["nw_js"] = NW_JS
    for key in ("cta_h", "cta_p", "cta_btn"):   # T-21 G1, G2
        if k.get(key):
            k[key] = nobreak(k[key])
    if "<span" in k.get("cta_btn", ""):
        k["cta_btn"] = "<span>" + k["cta_btn"] + "</span>"   # the button is a flex box: one item
    # T-83 (Dec 18, 2026): an optional second link after the first, in the same row (cta_href2, cta_btn2).
    # A page that doesn't pass it builds exactly as before. line-height 1.25: at 320 px its words take two lines
    # inside the 56 px box.
    k["cta2"] = ""
    if k.get("cta_btn2"):
        b2 = nobreak(k["cta_btn2"])
        if "<span" in b2:
            b2 = "<span>" + b2 + "</span>"
        k["cta2"] = ('\n      <a href="' + k["cta_href2"] + '" style="display:inline-flex;align-items:center;min-height:56px;padding:0 24px;'
                     'background:transparent;border:1.5px solid #E9EEE9;color:#E9EEE9;text-decoration:none;font-weight:700;line-height:1.25;border-radius:2px">'
                     + b2 + '</a>')
    if k.get("more"):
        k["more"] = keep_dots(k["more"])
    k["mt_pad"] = MT_PAD
    k["tail"] = (TAIL.format(**k) if k.get("cta_h")
                 else MORE_LINE.format(**k) if k.pop("more_line", False) else "")
    # T-64 (Dec 7, 2026): the hero band, the main column's spacing and the share card's line can be the page's own
    # (work.html keeps Work's); every other page gets exactly what it always had.
    k.setdefault("og_description", k.get("description", ""))
    k.setdefault("main_style", MAIN_STYLE)
    k.setdefault("hero", None)
    # The small line over the title; a page without one (the Studio, T-16) gets no empty span.
    k["kick"] = f'<span class="kick">{k["kicker"]}</span>\n      ' if k.get("kicker") else ""
    if k["hero"] is None:
        k["hero"] = HERO.format(**k)
    return HEAD.format(**k)

def write(out_dir, slug, **k):
    k.setdefault("more", more_tools(slug))
    html = page(slug=slug, og=slug[:-len(".html")], **k)   # share card from tools/og.py
    assert "—" not in html, "em dash in " + slug
    p = pathlib.Path(out_dir) / slug
    p.write_text(html, encoding="utf-8")
    print("wrote", p, len(html))


# ---------------- NAV-1 (T-59, Dec 1, 2026): the one menu ----------------
# Every live page carries the same top bar and the same menu, from this one list and nav_bar() below. final.py's
# header step (t46_page(), which tools/board.py runs on the Studio page too) puts it in place of each page's own
# old header links. Every place a visitor could reach from a menu before still has its line here (Josef, Dec 1:
# "i dont want to lose any features"). The links are root-relative, so the menu is the same bytes on every page,
# 404.html included; only the current page's item carries aria-current="page". No price in the menu.
# The bar: the wordmark (to the home page), the page's one action button (ACTION), the Menu button; at 1024px and
# wider, also the four INLINE links. T-64b F12 (Dec 6, 2026): under 375 px (widened from 360 by T-65, Dec 7, 2026) the wordmark, the action button and "Menu"
# stay on one row (smaller mark, wordmark and button padding, tighter gaps; the 48 px button height kept); 375 px
# and up are as they were. Under the bar, on the four pages that belong to a route, one back line (BACK).
# The open menu: full screen on phones, a panel under the bar from 760px; closes on its Close button, Escape, a
# link inside it or a tap outside; holds keyboard focus while open and gives it back to the Menu button; stops
# the page behind it from scrolling. T-66 (Dec 7, 2026, H2-32 to H2-34): with scripts on it is a modal dialog named
# "Menu" (role, aria-modal) and everything outside it is inert while it is open; the inline links sit in a nav named
# "Site", the current page's with aria-current="page". Without scripts the menu is a plain list under the bar. Colors are
# DESIGN.md's, written here as they ship: theme.py leaves the <style id="dj-nav"> block as it is, so the mark
# stays #A93F17 on the Mainframe pages too.
NAV_ROOT = "/"
NAV_GROUPS = (
    ("For small businesses", (
        ("local.html", "The Local route", "AI tools for Sonoma County businesses"),
        # T-77: the county page folded into Local
        ("sample-blueprint.html", "A sample Blueprint", "See one for a business like yours"),   # T-82 (SAMPLES-2, Dec 18, 2026): all six samples
        ("start.html", "Start a Blueprint", "Two weeks, fixed price"),
        ("call.html", "Free 15-minute call", ""))),
    ("For COBOL migrations", (
        ("mainframe.html", "The Mainframe route", "Proof your new system matches the old"),
        ("comp3.html", "COBOL Field Decoder", "Reads packed-decimal (COMP-3) fields"),   # T-60: one name per tool
        ("briefing.html", "Request a briefing", ""))),
    ("The work", (
        ("work.html", "Things I've built", "Apps, reels, tools and the live log"),)),   # T-64: Studio is on this page now
    ("Free tools", (
        ("ai-key.html", "AI Key", ""),   # T-67: the AI Key, first in the group (not a tool)
        ("receipt.html", "Busywork Receipt", ""),
        ("captions.html", "Caption Fitter", ""),
        ("scaler.html", "Recipe Scaler", ""),
        ("shotlist.html", "Reel Shot List", ""),
        ("checkup.html", "Website Checkup", ""),
        ("voicecheck.html", "Voice Checker", ""))),
)
NAV_CONTACT = (("mailto:hello@dragomansjourney.com", "hello@dragomansjourney.com"), ("tel:+17073948719", "707-394-8719"))
NAV_INLINE = (("local.html", "Local"), ("mainframe.html", "Mainframe"), ("work.html", "The work"))   # T-64: Studio merged into Work
_CALL, _BRIEF = ("call.html", "Free call"), ("briefing.html", "Briefing")
NAV_ACTION = {p: _CALL for p in ("local.html", "sample-blueprint.html", "sample-blueprint-plumbing.html", "sample-blueprint-insurance.html", "sample-blueprint-bookkeeping.html", "sample-blueprint-winery.html", "sample-blueprint-rentals.html", "start.html", "work.html",
                                 "receipt.html", "captions.html", "scaler.html", "shotlist.html", "checkup.html",
                                 "voicecheck.html", "404.html")}   # T-68: not on the AI Key, a page about pushy calls (Josef, Dec 8)
NAV_ACTION.update({"mainframe.html": _BRIEF, "comp3.html": _BRIEF, "proof-machine.html": _BRIEF, "move-the-bank.html": _BRIEF})   # none on index.html, call.html, briefing.html
_LOCAL_BACK, _MF_BACK = ("local.html", "← The Local route"), ("mainframe.html", "← The Mainframe route")
NAV_BACK = {"start.html": _LOCAL_BACK, "sample-blueprint.html": _LOCAL_BACK, "call.html": _LOCAL_BACK,
            **{p: _LOCAL_BACK for p in ("sample-blueprint-plumbing.html", "sample-blueprint-insurance.html", "sample-blueprint-bookkeeping.html", "sample-blueprint-winery.html", "sample-blueprint-rentals.html")},   # T-79: the five new samples, back to Local like the bakery
            "briefing.html": _MF_BACK, "comp3.html": _MF_BACK, "proof-machine.html": _MF_BACK, "move-the-bank.html": _MF_BACK}
NAV_PAGES = ("404.html", "index.html") + tuple(h for _, items in NAV_GROUPS for h, _, _ in items) + ("terms.html",) + ("sample-blueprint-plumbing.html", "sample-blueprint-insurance.html", "sample-blueprint-bookkeeping.html", "sample-blueprint-winery.html", "sample-blueprint-rentals.html", "would-you-sign-it.html", "proof-machine.html", "move-the-bank.html",)   # T-88: the playable page has the bar, no menu item and no action button   # T-79: the five new samples have the bar, no menu item   # T-70: the Terms page has the bar, no menu item and no action button
NAV_MARK = ('<svg class="dj-logo" aria-hidden="true" focusable="false" width="32" height="32" viewBox="0 0 34 34">'
            '<path d="M4 28 L13 10 L19 20 L23 14 L30 28 Z"></path><circle cx="23" cy="7" r="2.4"></circle></svg>')

NAV_CSS = """<style id="dj-nav">
.dj-bar{position:relative;z-index:900;width:100%;align-self:stretch;box-sizing:border-box;background:#E4ECD8;color:#17212B;border-bottom:1px solid #9BAA90;font-family:'Barlow',system-ui,sans-serif;font-size:16px;line-height:1.3;text-align:left}
.dj-bar *{box-sizing:border-box}
.dj-row{max-width:1240px;margin:0 auto;padding:12px clamp(16px,4vw,48px);display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px}
.dj-mark{display:inline-flex;align-items:center;gap:10px;min-height:44px;margin-right:auto;color:#17212B;text-decoration:none}
.dj-logo{flex:none;display:block}.dj-logo path{fill:none;stroke:#A93F17;stroke-width:2.2;stroke-linejoin:round}.dj-logo circle{fill:#A93F17}
.dj-word{font-family:'Barlow Semi Condensed','Barlow',system-ui,sans-serif;font-weight:800;font-size:22px;letter-spacing:.06em;line-height:1}
@media (max-width:559.98px){.dj-word{width:min-content}}
.dj-inline{display:none}
.dj-acts{display:flex;align-items:center;gap:8px;margin-left:auto}
.dj-act,.dj-menubtn,.dj-close{display:inline-flex;align-items:center;justify-content:center;min-height:48px;min-width:48px;padding:0 12px;border:1.5px solid #17212B;border-radius:0;font-family:'Barlow',system-ui,sans-serif;font-size:16px;font-weight:600;line-height:1;text-decoration:none;cursor:pointer;white-space:nowrap}
.dj-act{background:#17212B;color:#F7F9F3}.dj-act:hover{background:#2E3A47;color:#F7F9F3}
.dj-menubtn,.dj-close{background:transparent;color:#17212B}.dj-menubtn:hover,.dj-close:hover{color:#A93F17;border-color:#A93F17}
.dj-menubtn,.dj-close{display:none}
@media (max-width:374.98px){.dj-row{column-gap:8px}.dj-mark{gap:6px}.dj-logo{width:26px;height:26px}.dj-word{font-size:20px;letter-spacing:.04em}.dj-acts{gap:6px}.dj-act,.dj-menubtn{padding:0 9px;font-size:15px}}
.dj-back{max-width:1240px;margin:0 auto;padding:0 clamp(16px,4vw,48px) 4px}
.dj-back a{display:inline-flex;align-items:center;min-height:44px;color:#17212B;font-weight:600;text-decoration:none}.dj-back a:hover{color:#A93F17}
.dj-menu{background:#F7F9F3;border-top:1px solid #9BAA90}
.dj-in{max-width:1240px;margin:0 auto;padding:16px clamp(16px,4vw,48px) 28px}
.dj-top{display:flex;justify-content:flex-end}
.dj-nav{display:grid;gap:24px 40px}
.dj-g{margin:0 0 4px;font-family:'Barlow Semi Condensed','Barlow',system-ui,sans-serif;font-size:18px;font-weight:600;color:#A93F17}
.dj-nav ul{list-style:none;margin:0;padding:0}
.dj-nav li a{display:flex;flex-direction:column;justify-content:center;gap:2px;min-height:48px;padding:8px 10px 8px 12px;border-left:4px solid transparent;color:#17212B;text-decoration:none}
.dj-t{font-size:18px;font-weight:600}.dj-d{font-size:15px;color:#4F5A63}
.dj-nav li a:hover .dj-t{color:#A93F17}
.dj-nav li a[aria-current="page"]{border-left-color:#E8592B;background:#EDF2E6}.dj-nav li a[aria-current="page"] .dj-t{font-weight:800}
.dj-tools ul{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));column-gap:8px}
.dj-contact{grid-column:1/-1;margin:0;padding-top:12px;border-top:1px solid #9BAA90;display:flex;flex-wrap:wrap;align-items:center;gap:0 12px}
.dj-contact a{display:inline-flex;align-items:center;min-height:44px;color:#17212B;font-weight:600;text-decoration:none}.dj-contact a:hover{color:#A93F17}
.dj-bar :focus-visible{outline:3px solid #A93F17;outline-offset:2px}
.dj-js .dj-menubtn,.dj-js .dj-close{display:inline-flex}
.dj-js .dj-menu{display:none}.dj-js .dj-menu.open{display:block}
html.dj-lock,html.dj-lock body{overflow:hidden}
@media (max-width:759.98px){.dj-js .dj-menu{position:fixed;inset:0;z-index:1000;overflow-y:auto;overscroll-behavior:contain;border-top:0}}
@media (min-width:760px){.dj-nav{grid-template-columns:repeat(2,minmax(0,1fr))}.dj-js .dj-menu{position:absolute;left:0;right:0;top:100%;max-height:calc(100vh - 80px);overflow-y:auto;overscroll-behavior:contain;border-bottom:2px solid #17212B}}
@media (min-width:1024px){.dj-nav{grid-template-columns:repeat(4,minmax(0,1fr))}.dj-tools ul{display:block}
.dj-inline{display:flex;align-items:center;gap:0 22px}.dj-inline a{display:inline-flex;align-items:center;min-height:44px;color:#2E3A47;font-weight:600;text-decoration:none}
.dj-inline a:hover{color:#A93F17}.dj-inline a.here{color:#17212B;text-decoration:underline;text-decoration-color:#E8592B;text-decoration-thickness:3px;text-underline-offset:8px}}
@media print{.dj-acts,.dj-inline,.dj-menu,.dj-back{display:none!important}}
</style>
"""

NAV_JS = ("<script>(function(){var d=document,h=d.documentElement,m=d.getElementById('dj-menu'),"
          "b=d.querySelector('.dj-menubtn');if(!m||!b)return;h.classList.add('dj-js');var c=m.querySelector('.dj-close');"
          "function on(){return m.classList.contains('open')}"
          "m.setAttribute('role','dialog');m.setAttribute('aria-modal','true');m.setAttribute('aria-label','Menu');var held=[];"
          "function hold(o){if(!o){held.forEach(function(s){s.removeAttribute('inert')});held=[];return}"
          "for(var n=m;n&&n!==d.body&&n.parentNode;n=n.parentNode){for(var s=n.parentNode.firstElementChild;s;s=s.nextElementSibling){"
          "if(s!==n&&!s.hasAttribute('inert')&&!/^(SCRIPT|STYLE)$/.test(s.tagName)){s.setAttribute('inert','');held.push(s)}}}}"
          "function set(o,back){m.classList.toggle('open',o);b.setAttribute('aria-expanded',String(o));"
          "h.classList.toggle('dj-lock',o);hold(o);if(o)c.focus();else if(back)b.focus()}"
          "b.addEventListener('click',function(){set(!on(),true)});"
          "c.addEventListener('click',function(){set(false,true)});"
          "m.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('a'))set(false,false)});"
          "d.addEventListener('keydown',function(e){if(!on())return;if(e.key==='Escape'){e.preventDefault();set(false,true)}"
          "else if(e.key==='Tab'){var f=m.querySelectorAll('a[href],button'),a=f[0],z=f[f.length-1];"
          "if(!m.contains(d.activeElement)){e.preventDefault();a.focus()}"
          "else if(e.shiftKey&&d.activeElement===a){e.preventDefault();z.focus()}"
          "else if(!e.shiftKey&&d.activeElement===z){e.preventDefault();a.focus()}}});"
          "d.addEventListener('click',function(e){if(on()&&!m.contains(e.target)&&!b.contains(e.target))set(false,true)})"
          "})()</script>")


def nav_current(name):
    """The menu item a page marks: its own, none for a page in no group."""
    return name if name in NAV_PAGES[2:] else ""


def nav_panel(name):
    """The open menu, the same bytes on every page but for the current item's aria-current."""
    cur = nav_current(name)
    groups = []
    for i, (label, items) in enumerate(NAV_GROUPS, 1):
        lis = []
        for href, title, desc in items:
            here = ' aria-current="page"' if href == cur else ""
            d = f'<span class="dj-d">{desc}</span>' if desc else ""
            lis.append(f'<li><a href="{NAV_ROOT}{href}"{here}><span class="dj-t">{title}</span>{d}</a></li>')
        cls = "dj-grp dj-tools" if label == "Free tools" else "dj-grp"
        groups.append(f'      <div class="{cls}"><p class="dj-g" id="dj-g{i}">{label}</p>'
                      f'<ul aria-labelledby="dj-g{i}">{"".join(lis)}</ul></div>\n')
    (m, mt), (t, tt) = NAV_CONTACT
    contact = (f'      <p class="dj-contact"><a href="{m}">{mt}</a><span aria-hidden="true">·</span>'
               f'<a href="{t}">{tt}</a></p>\n')
    return ('  <div class="dj-menu" id="dj-menu">\n    <div class="dj-in">\n'
            '      <div class="dj-top"><button type="button" class="dj-close">Close</button></div>\n'
            '      <nav class="dj-nav" aria-label="Main">\n' + "".join(groups) + contact
            + '      </nav>\n    </div>\n  </div>\n')


def nav_bar(name):
    """The whole top of a page: the bar, its back line if any, the menu, and the script that opens it."""
    if name not in NAV_PAGES:
        raise ValueError(f"{name}: the menu does not know this page (tools/chrome.py NAV_GROUPS)")
    cur = nav_current(name)
    # T-66 (H2-33): the current page's inline link says so to a screen reader too.
    inline = "".join(f'<a href="{NAV_ROOT}{h}"{" class=" + chr(34) + "here" + chr(34) + " aria-current=" + chr(34) + "page" + chr(34) if h == cur else ""}>{w}</a>'
                     for h, w in NAV_INLINE)
    act = NAV_ACTION.get(name)
    act = f'<a class="dj-act" href="{NAV_ROOT}{act[0]}">{act[1]}</a>' if act else ""
    back = NAV_BACK.get(name)
    back = f'  <p class="dj-back"><a href="{NAV_ROOT}{back[0]}">{back[1]}</a></p>\n' if back else ""
    return ('<header class="dj-bar">\n  <div class="dj-row">\n'
            f'    <a class="dj-mark" href="{NAV_ROOT}">{NAV_MARK}<span class="dj-word">Dragoman\'s Journey</span></a>\n'
            f'    <nav class="dj-inline" aria-label="Site">{inline}</nav>\n'
            f'    <div class="dj-acts">{act}<button type="button" class="dj-menubtn" aria-expanded="false" '
            'aria-controls="dj-menu">Menu</button></div>\n  </div>\n'
            + back + nav_panel(name) + '</header>\n' + NAV_JS + '\n')
