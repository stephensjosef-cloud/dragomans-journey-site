#!/usr/bin/env python3
"""Final pass, Nov 11 2026 (T-11): facts a machine can read.

Runs last, after intent.py, on the built output:  python3 final.py out

It reads the finished pages, so every word it puts in the structured data is
what the page says after the plain and intent passes. Nothing here is typed by
hand that a page states: names, prices, the description and the FAQ are all
read from the page. If a price can't be found, the build fails and says which.

Adds one <script type="application/ld+json"> just before </head> on:
  local.html      ProfessionalService (with its offers) and FAQPage
  mainframe.html  Service "The Mainframe Route" (with one offer per priced step)
index.html keeps its own block (WebSite and Person); T-39 adds the business to its @graph.

T-12 (Nov 11 2026), the visit counter: CF_BEACON_TOKEN below. While it is
empty, nothing is added anywhere. When it holds the token from Cloudflare's Web
Analytics snippet, two things happen:
  1. The local.html FAQ answer "What do you do with our data?" gets one more
     sentence, before the structured data is built, so the FAQPage carries it.
  2. Cloudflare's beacon, in the form its docs give, goes just before </body>
     on every .html page in the output, except comp3.html: that page keeps
     pasted bytes in its own address (its share link), so it gets no beacon.
Cloudflare's docs say the beacon sets no cookies and uses no storage
(developers.cloudflare.com/speed/observatory/rum-beacon/, "Data processing";
cloudflare.com/web-analytics/). They don't say whether the part of the address
after # is sent, so start.html clears its own # before the beacon runs.

This is not in enhance.py on purpose: intent.py needs each edit to match an
exact number of times, and a second copy of a page's words inside a script
tag would break that.
"""
import html
import json
import re
import sys
from pathlib import Path

# The site token from Cloudflare's Web Analytics snippet (the part inside
# data-cf-beacon='{"token": "..."}'). Public by design: it sits in every page.
CF_BEACON_TOKEN = ""

# T-42: tools/board.py imports this file for nobreak_page() and the beacon; the run itself
# (reading out/, the edits, writing) happens only as a script.
OUT = Path(sys.argv[1]) if __name__ == '__main__' else None
SITE = 'https://dragomansjourney.com/'
NAME = "Dragoman's Journey"
FOUNDER = {'@type': 'Person', 'name': 'Josef Stephens'}
EMAIL = 'hello@dragomansjourney.com'
PHONE = '+1-707-394-8719'   # the business line, Google Voice (T-39, Nov 21, 2026)
ADDRESS = {'@type': 'PostalAddress', 'addressLocality': 'Santa Rosa', 'addressRegion': 'CA', 'addressCountry': 'US'}
AREA = 'Sonoma County, California'   # a service-area business: no street address, no opening hours


def business(url):
    """The facts about the business that local.html and index.html both state."""
    return {'@type': 'ProfessionalService', 'name': NAME, 'url': url, 'email': EMAIL, 'telephone': PHONE,
            'founder': FOUNDER, 'address': ADDRESS, 'areaServed': AREA}


problems = []
pages = {f.name: f.read_text(encoding='utf-8') for f in sorted(OUT.glob('*.html'))} if OUT else {}
before = dict(pages)

# The Web Analytics snippet, in the form Cloudflare's docs give it
# (developers.cloudflare.com/web-analytics/faq/, with type="module" as they say).
BEACON = ('<script\n\ttype="module"\n\tsrc="https://static.cloudflareinsights.com/beacon.min.js"\n'
          '\tdata-cf-beacon=\'{"token": "%s"}\'\n></script>\n')
NO_BEACON = ('comp3.html',)  # keeps pasted bytes in its own address on purpose
DATA_Q = 'What do you do with our data?'
COUNTER_LINE = 'This site counts page visits with Cloudflare Web Analytics, which uses no cookies.'


def plain(fragment):
    """Visible words of an HTML fragment: tags out, entities decoded, spaces collapsed."""
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', fragment))).strip()


def one(page, pattern, what):
    m = re.findall(pattern, pages[page], flags=re.S)
    if len(m) != 1:
        problems.append('%s: found %d %s, expected 1' % (page, len(m), what))
        return ''
    return m[0]


def meta_description(page):
    return html.unescape(one(page, r'<meta name="description" content="([^"]*)">', 'meta description'))


AMOUNT = re.compile(r'\$([\d,]+(?:\.\d+)?)(/month| a month)?')   # T-70: "$50 a month" is monthly too


def offer(page, name, price_part, line):
    """An Offer from a price line. price_part holds the price ("From $800/month");
    line is the whole price line, and what's left of it once the price part is
    taken out goes in the description, word for word."""
    m = AMOUNT.search(price_part)
    if not m:
        problems.append('%s: no price found for "%s"' % (page, name))
        return None
    amount = float(m.group(1).replace(',', ''))
    amount = int(amount) if amount.is_integer() else amount
    o = {'@type': 'Offer', 'name': name, 'priceCurrency': 'USD'}
    if re.search(r'\bfrom\s*$', price_part[:m.start()], flags=re.I):
        spec = {'@type': 'PriceSpecification', 'minPrice': amount, 'priceCurrency': 'USD'}
        if m.group(2):
            # unitText belongs to UnitPriceSpecification, the PriceSpecification for a price per unit.
            spec['@type'] = 'UnitPriceSpecification'
            spec['unitText'] = 'month'
        o['priceSpecification'] = spec
    elif m.group(2):
        # T-70 (PLANS-1, Dec 11, 2026): a fixed monthly price ("$50 a month", the plans) is a UnitPriceSpecification
        # with its price and unitText "month". A fixed one-time price ("$200") stays a plain price.
        o['priceSpecification'] = {'@type': 'UnitPriceSpecification', 'price': amount, 'priceCurrency': 'USD',
                                   'unitText': 'month'}
    else:
        o['price'] = amount
    rest = line.replace(price_part, '', 1).strip(' ·')
    if rest:
        o['description'] = rest
    return o


def github():
    """The GitHub link index.html's own block uses."""
    block = one('index.html', r'<script type="application/ld\+json">(.*?)</script>', 'ld+json block')
    try:
        links = [u for node in json.loads(block)['@graph'] for u in node.get('sameAs', []) if 'github.com' in u]
    except (ValueError, KeyError, TypeError):
        links = []
    if len(links) != 1:
        problems.append('index.html: found %d GitHub links in its ld+json, expected 1' % len(links))
        return []
    return links


# ---------------- local.html ----------------
def local():
    page = 'local.html'
    s = pages[page]
    offers = []
    bp = one(page, r'<li id="blueprint".*?</li>', 'Blueprint step')
    h3 = plain(one(page, r'<li id="blueprint".*?<h3[^>]*>(.*?)</h3>', 'Blueprint heading')) if bp else ''
    if h3:
        name, _, price = h3.partition(' · ')
        offers.append(offer(page, name.strip(), price, price))
    cards = re.findall(r'<article[^>]* data-card="[^"]+".*?</article>', s, flags=re.S)
    if len(cards) != 3:
        problems.append('%s: found %d offer cards, expected 3' % (page, len(cards)))
    for card in cards:
        name = plain((re.search(r'<h3[^>]*>(.*?)</h3>', card, flags=re.S) or [None, ''])[1])
        line = re.findall(r'<p[^>]*>(.*?)</p>', card, flags=re.S)
        line = line[-1] if line else ''
        strong = re.search(r'<strong>(.*?)</strong>', line, flags=re.S)
        if not name or not strong:
            problems.append('%s: no price found for "%s"' % (page, name or 'a card with no heading'))
            continue
        offers.append(offer(page, name, plain(strong.group(1)), plain(line)))
    # T-70 (PLANS-1, Dec 11, 2026): the three plans for after a build, read from the plans section's h3s (the name
    # before " · ", the price after). They carry no data-card, so the check above still counts the three build cards.
    plans = one(page, r'<section id="plans".*?</section>', 'plans section')
    heads = re.findall(r'<h3[^>]*>(.*?)</h3>', plans, flags=re.S) if plans else []
    if len(heads) != 3:
        problems.append('%s: found %d plans, expected 3' % (page, len(heads)))
    for h in heads:
        name, _, price = plain(h).partition(' · ')
        if not price:
            problems.append('%s: no price found for the plan "%s"' % (page, name))
            continue
        offers.append(offer(page, name.strip(), price, price))

    qs = re.findall(r'<button[^>]*aria-controls="faq-a-(\d+)"[^>]*data-faq="\1"[^>]*>(.*?)</button>', s, flags=re.S)
    if len(qs) != len(re.findall(r'data-faq="', s)) or not qs:
        problems.append('%s: could not read every data-faq button' % page)
    faq = []
    for i, q in qs:
        a = re.search(r'<p id="faq-a-%s"[^>]*>(.*?)</p>' % i, s, flags=re.S)
        if not a:
            problems.append('%s: no answer faq-a-%s' % (page, i))
            continue
        q = re.match(r'\s*<span>(.*?)</span>', q, flags=re.S)  # the question; the next span is the + icon
        if not q:
            problems.append('%s: no question text on data-faq %s' % (page, i))
            continue
        faq.append({'@type': 'Question', 'name': plain(q.group(1)),
                    'acceptedAnswer': {'@type': 'Answer', 'text': plain(a.group(1))}})

    return {'@context': 'https://schema.org', '@graph': [
        dict(business(SITE + 'local.html'),
             description=meta_description(page), sameAs=github(),
             makesOffer=[o for o in offers if o]),
        {'@type': 'FAQPage', 'mainEntity': faq},
    ]}


# ---------------- mainframe.html ----------------
def mainframe():
    page = 'mainframe.html'
    steps_ol = one(page, r'id="s3-h".*?(<ol.*?</ol>)', 'steps list')
    offers = []
    for li in re.findall(r'<li.*?</li>', steps_ol, flags=re.S):
        name = plain((re.search(r'<h3[^>]*>(.*?)</h3>', li, flags=re.S) or [None, ''])[1])
        ps = re.findall(r'<p[^>]*>(.*?)</p>', li, flags=re.S)
        line = plain(ps[-1]) if ps else ''
        m = re.search(r'(?:\bfrom\s+)?\$[\d,]+(?:\.\d+)?(?:/month)?', line, flags=re.I)
        if not m:
            continue  # a step that prints no price gets no offer
        offers.append(offer(page, name, m.group(0), line))
    if not offers:
        problems.append('%s: no priced steps found' % page)
    return {'@context': 'https://schema.org', '@type': 'Service', 'name': 'The Mainframe Route',
            'url': SITE + 'mainframe.html',
            'provider': {'@type': 'Organization', 'name': NAME, 'founder': FOUNDER},
            'description': meta_description(page),
            'offers': [o for o in offers if o]}


# ---------------- sonoma-county.html (T-75, FOUND-1, Dec 12, 2026) ----------------
# tools/sonoma.py writes the page with a marked place (<!--T75:...-->) for each price and proof line; they are Local's,
# read here from the built local.html the same way local() reads its offers, so the two pages can never disagree.
# If one is missing, the build stops and names it. Then the page's structured data: the business (the same facts as
# Local and Home, with this page's description and the county and its nine towns as the area served, from
# sonoma.json) and a FAQPage read from the visible questions and answers. No street address: ADDRESS is the town only.
SONOMA = json.loads((Path(__file__).resolve().parent / 'sonoma.json').read_text(encoding='utf-8'))


def sonoma():
    page, loc = 'sonoma-county.html', 'local.html'
    if page not in pages:
        problems.append('%s: not in the output (run cd tools && python3 sonoma.py .. first)' % page)
        return None
    s = pages[page]
    fill = {}
    h3 = plain(one(loc, r'<li id="blueprint".*?<h3[^>]*>(.*?)</h3>', 'Blueprint heading'))
    m = AMOUNT.search(h3.partition(' · ')[2])
    if m:
        fill['blueprint'] = m.group(0)
    else:
        problems.append('%s: no Blueprint price on %s' % (page, loc))
    cards = {}
    for card in re.findall(r'<article[^>]* data-card="[^"]+".*?</article>', pages[loc], flags=re.S):
        key = re.search(r'data-card="([^"]+)"', card).group(1)
        name = plain((re.search(r'<h3[^>]*>(.*?)</h3>', card, flags=re.S) or [None, ''])[1])
        ps = re.findall(r'<p[^>]*>(.*?)</p>', card, flags=re.S)
        strong = re.search(r'<strong>(.*?)</strong>', ps[-1], flags=re.S) if ps else None
        if name and strong:
            cards[key] = (name, plain(strong.group(1)), plain(ps[-1]))
    if 'flow' in cards and AMOUNT.search(cards['flow'][1]):
        fill['busywork'] = AMOUNT.search(cards['flow'][1]).group(0)
    else:
        problems.append('%s: no build price on the Busywork card of %s' % (page, loc))
    for i, p in enumerate(SONOMA['cost']['prices']):
        if p['card'] not in cards:
            problems.append('%s: no "%s" card with a price on %s' % (page, p['card'], loc))
            continue
        name, price, line = cards[p['card']]
        fill['price %d' % i] = '<strong>%s</strong> · %s' % (html.escape(name, quote=False),
                                                           html.escape(line if p['with_rest'] else price, quote=False))
    results = one(loc, r'REAL RESULTS.*?</figure>', 'results box')
    rows = re.findall(r'<div style="display: flex; justify-content: space-between[^"]*"><span[^>]*>(.*?)</span><span[^>]*></span>'
                      r'<strong[^>]*>(.*?)</strong></div>', results, flags=re.S)
    for i, p in enumerate(SONOMA['who']['proof']):
        hits = [(plain(a), plain(b)) for a, b in rows if p['row'] in plain(a)]
        if len(hits) != 1:
            problems.append('%s: found %d results rows on %s with "%s", expected 1' % (page, len(hits), loc, p['row']))
            continue
        label, value = hits[0]
        fill['proof %d' % i] = '<a href="%s">%s</a> · %s' % (html.escape(p['href']), html.escape(label, quote=False),
                                                           html.escape(value, quote=False))
    for key, value in fill.items():
        mark = '<!--T75:%s-->' % key
        if mark not in s:
            problems.append('%s: no place for %s' % (page, key))
        s = s.replace(mark, value)
    if '<!--T75:' in s:
        problems.append('%s: a price or proof line is still unfilled: %s' % (page, re.findall(r'<!--T75:[^>]*-->', s)))
    pages[page] = s
    faq = []
    for i in range(1, len(SONOMA['faq']['qa']) + 1):
        q = one(page, r'<h3 id="so-q%d">(.*?)</h3>' % i, 'question %d' % i)
        a = one(page, r'<p id="so-a%d">(.*?)</p>' % i, 'answer %d' % i)
        faq.append({'@type': 'Question', 'name': plain(q), 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}})
    county = {'@type': 'AdministrativeArea', 'name': SONOMA['where']['county']}
    area = [county] + [{'@type': 'City', 'name': t, 'containedInPlace': county} for t in SONOMA['where']['towns']]
    return {'@context': 'https://schema.org', '@graph': [
        dict(business(SITE + page), description=meta_description(page), areaServed=area),
        {'@type': 'FAQPage', 'mainEntity': faq},
    ]}


def add(page, data):
    if 'application/ld+json' in pages[page]:
        problems.append('%s: already has an ld+json block' % page)
        return
    if pages[page].count('</head>') != 1:
        problems.append('%s: expected one </head>' % page)
        return
    body = json.dumps(data, indent=1, ensure_ascii=False).replace('</', '<\\/')
    pages[page] = pages[page].replace('</head>', '<script type="application/ld+json">\n%s\n</script>\n</head>' % body)


def index_business():
    """T-39: index.html keeps its own block (build.py writes it); this adds one node to its
    @graph, the business, built from the same facts local.html states. The block is written
    back the way build.py wrote it, so the WebSite and Person nodes come out as they were."""
    page = 'index.html'
    pat = r'(<script type="application/ld\+json">\n)(.*?)(\n</script>)'
    if len(re.findall(pat, pages[page], flags=re.S)) != 1:
        problems.append('%s: expected one ld+json block' % page)
        return
    m = re.search(pat, pages[page], flags=re.S)
    try:
        data = json.loads(m.group(2))
        graph = data['@graph']
    except (ValueError, KeyError, TypeError):
        problems.append('%s: could not read the @graph in its ld+json' % page)
        return
    if [n.get('@type') for n in graph] != ['WebSite', 'Person']:
        problems.append('%s: expected a WebSite and a Person in its @graph, found %s' % (page, [n.get('@type') for n in graph]))
        return
    graph.append(business(SITE))
    body = json.dumps(data, indent=1, ensure_ascii=False).replace('</', '<\\/')
    pages[page] = pages[page][:m.start(2)] + body + pages[page][m.end(2):]


def counter_line():
    """T-12 step 4: one sentence at the end of the local.html data answer."""
    page = 'local.html'
    s = pages[page]
    i = one(page, r'aria-controls="faq-a-(\d+)"[^>]*><span>' + re.escape(DATA_Q) + '</span>', 'FAQ "%s"' % DATA_Q)
    if not i:
        return
    pat = r'(<p id="faq-a-%s"[^>]*>)(.*?)(</p>)' % i
    m = re.findall(pat, s, flags=re.S)
    if len(m) != 1:
        problems.append('%s: found %d answers faq-a-%s, expected 1' % (page, len(m), i))
        return
    if COUNTER_LINE in s:
        problems.append('%s: already says "%s"' % (page, COUNTER_LINE))
        return
    pages[page] = re.sub(pat, lambda m: m.group(1) + m.group(2).rstrip() + ' ' + COUNTER_LINE + m.group(3), s, flags=re.S)


def beacon(token):
    """T-12 step 2: the visit counter, just before </body>, on every page but comp3.html."""
    if not re.fullmatch(r'[A-Za-z0-9]+', token):
        problems.append('CF_BEACON_TOKEN must be the token only (letters and digits), not the whole snippet')
        return
    for name in pages:
        if name in NO_BEACON:
            continue
        if 'cloudflareinsights.com' in pages[name]:
            problems.append('%s: already has a beacon' % name)
        elif pages[name].count('</body>') != 1:
            problems.append('%s: expected one </body>' % name)
        else:
            pages[name] = pages[name].replace('</body>', BEACON % token + '</body>')


if __name__ == '__main__':
    if CF_BEACON_TOKEN:
        counter_line()
    add('local.html', local())
    add('sonoma-county.html', sonoma())   # T-75
    add('mainframe.html', mainframe())
    index_business()
    if CF_BEACON_TOKEN:
        beacon(CF_BEACON_TOKEN)


# ---------------- line breaking (T-21, Nov 16, 2026) ----------------
# The last thing done to every page, after the structured data above (which reads the
# FAQ's <span> markup) and after every exact-match pass (plain, intent, voice2), so no
# exact match can miss. Visible text only: nothing inside script, style, code, pre,
# title, textarea, svg or an element that is already no-wrap, and never an attribute.
# The rules (a hyphen pair in a no-wrap span; " · " held to both neighbours) live in
# tools/chrome.py as nobreak(), which the tool scripts use too. No word changes: the
# visible text before and after must match, with a no-break space read as a space.
sys.path.insert(0, str(Path(__file__).resolve().parent / 'tools'))
import chrome  # noqa: E402

RAW = ('script', 'style', 'textarea', 'title')                 # contents are not markup
SKIP = RAW + ('code', 'pre', 'svg', 'head', 'option', 'select', 'template', 'noscript')
VOID = ('area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr')
TAG = re.compile(r"""<!--.*?-->|<![^>]*>|</?[A-Za-z][^\s/>]*(?:[^"'>]|"[^"]*"|'[^']*')*>""", re.S)
NOWRAP_STYLE = re.compile(r"""\bstyle\s*=\s*(["'])[^"']*white-space:\s*nowrap""", re.I)


def visible(page):
    """The page's text as a reader gets it: tags out, entities decoded, spaces collapsed."""
    t = re.sub(r'<(script|style|title|textarea)\b.*?</\1\s*>', ' ', page, flags=re.S | re.I)
    return re.sub(r'[\s ]+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))).strip()


FLEX_STYLE = re.compile(r"""\bstyle\s*=\s*(["'])[^"']*display:\s*(?:inline-)?(?:flex|grid)""", re.I)


def nobreak_text(text, parent):
    """One run of text. In a flex or grid box (the call buttons) each piece of text
    becomes its own flex item and the spaces around a new span vanish, so there the
    whole run goes in one plain <span>, as T-20 did for the call link."""
    done = chrome.nobreak(text)
    if done != text and '<span' in done and parent and FLEX_STYLE.search(parent):
        core = done.strip()
        lead, trail = done[:len(done) - len(done.lstrip())], done[len(done.rstrip()):]
        done = lead + '<span>' + core + '</span>' + trail
    return done


def nobreak_page(page):
    out, pos, skip = [], 0, None        # skip: [tag name, nesting depth] while inside
    prev = ''                           # the tag just before this run of text
    for m in TAG.finditer(page):
        if m.start() < pos:
            continue
        text = page[pos:m.start()]
        out.append(text if skip else nobreak_text(text, prev if not prev.startswith('</') else ''))
        tag = m.group(0)
        prev = tag
        out.append(tag)
        pos = m.end()
        tm = re.match(r'<(/?)([A-Za-z][^\s/>]*)', tag)
        if not tm:
            continue
        closing, name = tm.group(1) == '/', tm.group(2).lower()
        if name in RAW and not closing:          # copy a raw element whole, up to its end tag
            end = re.compile(r'</%s\s*>' % name, re.I).search(page, pos)
            stop = end.end() if end else len(page)
            out.append(page[pos:stop])
            pos = stop
            continue
        if name in VOID or tag.endswith('/>'):
            continue
        if skip:
            if name == skip[0]:
                skip[1] += -1 if closing else 1
                if skip[1] == 0:
                    skip = None
        elif not closing and (name in SKIP or NOWRAP_STYLE.search(tag)):
            skip = [name, 1]
    out.append(page[pos:] if skip else chrome.nobreak(page[pos:]))
    return ''.join(out)



def nobreak_checked(name, page):
    """One page through the line-breaking pass, or (page, the problem) if it fails a check."""
    done = nobreak_page(page)
    if visible(done) != visible(page):
        return page, '%s: the line-breaking pass changed the visible text' % name
    if nobreak_page(done) != done:
        return page, '%s: the line-breaking pass is not stable on a second run' % name
    return done, None


# T-46 3g (Nov 23, 2026): two lines held by the " · " rule get a normal space after the dot, so on a narrow
# phone the part after it can wrap: Local's Blueprint heading ("$1,500" to its own line) and the home
# footer's email and phone line (at 320). The dot still stays with the words before it.
HELD = {
    'local.html': [('>The Blueprint&nbsp;·&nbsp;$1,500</h3>', '>The Blueprint&nbsp;· $1,500</h3>'),
                   ('>AI Consultant&nbsp;·&nbsp;$750 a month</h3>', '>AI Consultant&nbsp;· $750 a month</h3>')],   # T-70: the plan's price may wrap at 320
    'index.html': [('dragomansjourney.com</a>&nbsp;·&nbsp;<a href="tel:', 'dragomansjourney.com</a>&nbsp;· <a href="tel:')],
}


def held_wraps(name, page):
    for old, new in HELD.get(name, []):
        n = page.count(old)
        if n != 1:
            problems.append('%s: T-46 3g expected %r once, found %d' % (name, old[:50], n))
            continue
        page = page.replace(old, new)
    return page


# ---------------- T-46 (Nov 23, 2026): one menu on every page, a skip link, the landmarks ----------------
# After every exact-match pass (intent.py writes Local's and Mainframe's header links), before the line
# breaking. tools/board.py runs t46_page() on the Studio pages in the same place.
#  - The header: since T-59 (NAV-1, Dec 1, 2026) every live page's top is tools/chrome.py's nav_bar(): the same
#    bar (wordmark, the page's one action button, Menu; four inline links from 1024px), the same menu panel and,
#    on the five pages inside a route, one back line. Each page family's own old header links (the canvas pages',
#    the templates', chrome.HEAD's, enhance.py's phone menu) are taken out whole here and never reach a page.
#  - 3e: "Skip to content", first in the tab order, shown on focus, to <main id="main">. The links sit in a
#    <nav> outside <main>; every h1 is inside <main>. Where the h1 sat in the same band as the old nav (the
#    dark-nav pages and Local), that band now holds only the h1, inside <main>.
#  - 3c, 3d: the home page's phone buttons under the intro, and its route cards (a heading each, one link).
T46_CSS = ('<style>.t46-skip{position:absolute;left:12px;top:-200px;z-index:1000;display:inline-flex;align-items:center;'
           'min-height:48px;padding:0 18px;background:#17212B;color:#F7F9F3;font-weight:700;font-size:16px;text-decoration:none}'
           '.t46-skip:focus{top:12px}'
           '</style>\n')
# T-58 (POLISH-1, Dec 1, 2026): when the two route cards stack (one column), a card is as tall as its words, so each
# button follows its pitch by the card's own 20px gap, as the Mainframe card's always did (T-57 left about 125px empty
# under the Local card's pitch at phone widths). The grid makes two columns exactly when the section's content box is
# 900px or wider (2 x 440 + 20), so a container query on that box switches at the same width, scrollbar or not.
# Side by side, the cards keep their 520px floor and stretch to one height, so both buttons' tops stay level (T-55).
T58_INDEX_CSS = ('section[aria-label="Routes"]{container-type:inline-size}'
                 '@container (max-width:899.98px){.route{min-height:0!important}}')
T46_INDEX_CSS = ('<style>.t46-cta{display:none}@media (max-width:759px){.t46-cta{display:flex}}'
                 '.route{position:relative}.t46-go::after{content:"";position:absolute;inset:0}'
                 '.route .t46-go{text-align:center;justify-content:center}' + T58_INDEX_CSS + '</style>\n')
T46_SKIP = '<a class="t46-skip" href="#main">Skip to content</a>\n'
DARK_PAGES = ('call.html', 'captions.html', 'checkup.html', 'receipt.html', 'scaler.html',
              'shotlist.html', 'start.html', 'voicecheck.html', 'ai-key.html', 'work.html',   # T-67: the AI Key
              'sample-blueprint.html', 'terms.html', 'sonoma-county.html')   # T-75: the Sonoma County page   # T-70: the Terms page   # T-57: case-reels and sample-report are stubs now   # T-47   # and every Studio page


def t46_chrome():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.path.insert(0, str(Path(__file__).resolve().parent / 'tools'))
    import enhance, chrome                  # enhance: the old phone menu's CSS, to take out; chrome: the one menu (T-59)
    return enhance.MENU_CSS, chrome


def t46_one(name, page, old, new):
    n = page.count(old)
    if n != 1:
        raise ValueError('%s: T-46 expected %r once, found %d' % (name, old[:70], n))
    return page.replace(old, new)


def t46_dark(name, t, bar):
    """A dark-nav page (the templates, the tools, the Studio): the old nav out, the one bar in, the hero in <main>."""
    a = t.index('<header style="background:#0E1B17;color:#E9EEE9')
    oe = t.index('>\n', a) + 2
    hopen = t[a:oe]
    end = t.index('\n</header>\n', a)
    inner = t[oe:end]
    svg = ''
    if inner.startswith('  <svg'):
        k = inner.index('</svg>\n') + len('</svg>\n')
        svg, inner = inner[:k], inner[k:]
    k = inner.index('>\n') + 2
    wrap = inner[:k]
    s = inner.index('</script>\n', inner.index('</nav><script>', k)) + len('</script>\n')
    hero = inner[s:]
    if not wrap.startswith('  <div class="wrap"') or not hero.endswith('  </div>') or '<h1' not in hero:
        raise ValueError('%s: T-46 the header band is not nav, then the hero' % name)
    rest = t[end + len('\n</header>\n'):]
    m = re.match(r'\n<main( class="wrap" style="[^"]*")>', rest)
    if not m or rest.count('</main>') != 1:
        raise ValueError('%s: T-46 no single <main class="wrap"> after the header' % name)
    rest = '\n<div' + m.group(1) + '>' + rest[m.end():]
    rest = rest.replace('</main>', '</div>\n</main>')
    return (t[:a] + bar + '\n<main id="main">\n'
            + '<div' + hopen[len('<header'):] + svg + wrap + hero + '\n</div>\n' + rest)


def t46_light(name, t, bar):
    """A light letterhead (comp3, briefing, 404): the whole old header gives way to the one bar."""
    m = re.search(r'(<header [^>]*>\n)(.*?)(</header>\n)', t, flags=re.S)
    if not m or m.group(2).count('<a ') > 2:
        raise ValueError('%s: T-46 expected the letterhead: the logo and at most one link' % name)
    return t.replace(m.group(0), bar, 1)


def t46_mainframe(t, bar):
    name = 'mainframe.html'
    found = re.findall(r'<!-- ======= LETTERHEAD NAV ======= -->\n<div style="border-bottom: 1px solid #CFC8B8">\n  <nav aria-label="Main" '
                       r'.*?\n  </nav>\n</div>\n', t, flags=re.S)
    if len(found) != 1 or 'href="#correspondence"' not in found[0]:
        raise ValueError('mainframe.html: T-46 expected the letterhead nav and its briefing button once')
    return t46_one(name, t, found[0], '<!-- ======= LETTERHEAD NAV ======= -->\n' + bar)


def t46_local(t, bar):
    name = 'local.html'
    nav_at = t.index('    <nav aria-label="Main" style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px; padding: 26px 0">')
    nav_end = t.index('</nav>\n', nav_at) + len('</nav>\n')
    if 'href="start.html" class="btn-blaze"' not in t[nav_at:nav_end]:
        raise ValueError('local.html: T-46 expected the header links and its Start a Blueprint')
    t = t[:nav_at] + t[nav_end:].lstrip('\n')
    return t46_one(name, t, '<main>\n<!-- ============ HERO (night) ============ -->',
                   bar + '\n<main id="main">\n<!-- ============ HERO (night) ============ -->')


def t46_index(t, bar):
    name = 'index.html'
    m = re.findall(r'  <!-- letterhead -->\n  <header class="djm-bar" .*?</header>\n\n  <script>\(function\(n\)\{.*?</script>\n', t, flags=re.S)
    if len(m) != 1:
        raise ValueError('index.html: T-46 expected the letterhead and its menu script once')
    t = t46_one(name, t, m[0], '  <!-- letterhead -->\n' + bar)
    # 3c: under the intro, below 760 px, a button for each route (T-57 H2: what happens next is picking your
    # route; the call stays in the menu and on every route page).
    p = re.findall(r'(\n    <p style="margin: 0; max-width: 46ch;[^"]*">[^<]*</p>)\n  </header>', t)
    if len(p) != 1:
        raise ValueError('index.html: T-46 expected the intro paragraph once')
    go = ('<a href="%s" style="display: inline-flex; flex: 1 1 240px; align-items: center; justify-content: center; '
          'min-height: 52px; padding: 0 22px; background: #12161F; color: #F4F1EA; text-decoration: none; font-weight: 600">%s</a>')
    t = t46_one(name, t, p[0], p[0] + '\n    <div class="t46-cta" style="flex-wrap: wrap; justify-content: center; align-items: center; '
                'gap: 12px; width: 100%; max-width: 520px">' + go % ('local.html', 'I run a small business →')
                + go % ('mainframe.html', "I'm moving off COBOL →") + '</div>')
    # T67-2 (T-67, Dec 8, 2026, AIKEY-1): on its own line directly under the two route buttons, the way in for a reader
    # new to AI, styled as the site's small text links (voice2.py's "See a sample plan →"), 44 px tall to tap. It shows
    # at every width (the buttons show under 760 px). Josef's approved words.
    t = t46_one(name, t, "I'm moving off COBOL →</a></div>",
                "I'm moving off COBOL →</a></div>\n    <p style=\"margin: 0\"><a href=\"/ai-key.html\" style=\"display: inline-flex; "
                "align-items: center; min-height: 44px; color: #A93F17; font-weight: 600\">New to AI? Start with the AI Key →</a></p>")
    # 3d: each route card's title is a heading; only its button is a link, stretched over the card.
    for href in ('local.html', 'mainframe.html'):
        cards = re.findall(r'<a href="%s" class="route" style="[^"]*">.*?\n    </a>' % re.escape(href), t, flags=re.S)
        if len(cards) != 1:
            raise ValueError('index.html: T-46 expected the %s card once' % href)
        lines = cards[0].split('\n')
        title, go = lines[2], lines[-2]
        if not (title.startswith('      <span style="') and title.endswith('</span>') and go.startswith('      <span style="')
                and go.endswith(' →</span>')):
            raise ValueError('index.html: T-46 the %s card is not title second, button last' % href)
        lines[0] = lines[0].replace('<a href="%s" class="route"' % href, '<article class="route"', 1)
        lines[2] = '      <h2 style="margin: 0; ' + title[len('      <span style="'):-len('</span>')] + '</h2>'
        lines[-2] = ('      <a href="%s" class="t46-go" style="' % href + go[len('      <span style="'):-len('</span>')]
                     .replace('">', '; text-decoration: none">', 1) + '</a>')
        lines[-1] = '    </article>'
        t = t46_one(name, t, cards[0], '\n'.join(lines))
    # 3g: the footer's email and phone may wrap (the dot's right side is a normal space, after the line breaking).
    t = t46_one(name, t, '<span style="white-space: nowrap"><a href="mailto:hello@dragomansjourney.com"',
                '<span><a href="mailto:hello@dragomansjourney.com"')
    return t46_one(name, t, '</head>', T46_INDEX_CSS + '</head>')


# T-70 (PLANS-1, Dec 11, 2026), W6: every page's footer links the Terms page. On the three canvas footers (Home,
# Local, Mainframe) the link sits right after the GitHub link, in its style; on the light footers (tools/chrome.py's
# and the templates') it is the footer's last item, in the style of the footer's email link (44px to tap). It runs in
# t46_page() so tools/board.py's Studio rebuild carries it. A page with no footer (404, the forwarding stubs) gets none.
TERMS_LINK = ('/terms.html', 'Terms')


def terms_footer(name, t):
    if '<footer' not in t:
        return t
    found = re.findall(r'<footer\b.*?</footer>', t, flags=re.S)
    if len(found) != 1:
        raise ValueError('%s: T-70 expected one footer, found %d' % (name, len(found)))
    f = found[0]
    if 'href="%s"' % TERMS_LINK[0] in f:
        raise ValueError('%s: T-70 the footer already links the Terms page' % name)
    gh = re.findall(r'(\n *)(<a href="https://github\.com/[^"]*" style="([^"]*)">GitHub</a>)', f)
    if len(gh) > 1:
        raise ValueError('%s: T-70 expected at most one GitHub link in the footer' % name)
    if gh:
        indent, link, style = gh[0]
        new = f.replace(link, link + indent + '<a href="%s" style="%s">%s</a>' % (TERMS_LINK[0], style, TERMS_LINK[1]), 1)
    else:
        email = re.findall(r'<a href="mailto:[^"]*" style="([^"]*)">', f)
        if len(email) != 1 or not f.endswith('\n</footer>'):
            raise ValueError('%s: T-70 the footer is not the light footer with one email link' % name)
        new = f[:-len('</footer>')] + '  <a href="%s" style="%s">%s</a>\n</footer>' % (TERMS_LINK[0], email[0], TERMS_LINK[1])
    return t.replace(f, new, 1)


def t46_page(name, t):
    """One page through T-46's header step (see above). Raises ValueError, naming the page, if a pattern misses."""
    old_css, chrome = t46_chrome()
    if 'class="t46-skip"' in t or 'class="dj-bar"' in t:
        raise ValueError('%s: T-46 already ran' % name)
    try:
        bar = chrome.nav_bar(name)
    except ValueError as e:
        raise ValueError('%s: T-59 %s' % (name, e))
    if name in DARK_PAGES or name.startswith('studio'):
        t = t46_dark(name, t, bar)
    elif name in ('comp3.html', 'briefing.html', '404.html'):
        t = t46_light(name, t, bar)
    elif name == 'mainframe.html':
        t = t46_mainframe(t, bar)
    elif name == 'local.html':
        t = t46_local(t, bar)
    elif name == 'index.html':
        t = t46_index(t, bar)
    else:
        raise ValueError('%s: T-46 does not know this page' % name)
    if t.count(old_css) > 1:
        raise ValueError('%s: T-59 the old phone menu CSS is in the page more than once' % name)
    t = t.replace(old_css, '')
    if '<main id="main"' not in t:
        t = t46_one(name, t, '<main', '<main id="main"') if t.count('<main') == 1 else t
    if t.count('<main id="main"') != 1:
        raise ValueError('%s: T-46 expected one <main id="main">' % name)
    # T-66 (H2-32, Dec 7, 2026): the bar has two navs now, the menu's ("Main") and the inline links' ("Site").
    if t.count('class="dj-bar"') != 1 or t.count('<nav ') != 2 or t.count('<nav class="dj-inline" aria-label="Site">') != 1 or 'djm-' in t:
        raise ValueError('%s: T-59 expected the one bar, its two <nav>s and nothing left of the old menu' % name)
    b = t.index('<body>\n') + len('<body>\n')
    w = t.index('>\n', b) + 2                      # the page's wrapper, the first element in <body>
    if not t[b:w].startswith('<div class="'):
        raise ValueError('%s: T-46 the first thing in <body> is not the page wrapper' % name)
    t = t[:w] + T46_SKIP + t[w:]
    t = terms_footer(name, t)   # T-70 W6
    return t46_one(name, t, '</head>', T46_CSS + chrome.NAV_CSS + '</head>')


def t46_all():
    for name in pages:
        try:
            pages[name] = t46_page(name, pages[name])
        except ValueError as e:
            problems.append(str(e))


# T-46 3n: /llms.txt, made only of words the site already has: the site name as its heading, then each
# public page (the sitemap's list, in its order) as its <title>, its address and its meta description.
def llms_txt():
    urls = re.findall(r'<loc>([^<]+)</loc>', (OUT / 'sitemap.xml').read_text(encoding='utf-8'))
    lines = ['# ' + NAME, '']
    for u in urls:
        f = u[len(SITE):] or 'index.html'
        title = html.unescape(one(f, r'<title>(.*?)</title>', 'title'))
        desc = meta_description(f)
        lines.append('- [%s](%s): %s' % (title, u, desc))
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    t46_all()
    for name in pages:
        pages[name], problem = nobreak_checked(name, pages[name])
        if problem:
            problems.append(problem)
    for name in HELD:
        pages[name] = held_wraps(name, pages[name])
    llms = llms_txt()

    # ---------------- write ----------------
    if problems:
        print('FINAL: %d problem(s), nothing written:' % len(problems))
        for p in problems:
            print('  ' + p)
        sys.exit(1)
    for name in pages:
        if pages[name] != before[name]:
            (OUT / name).write_text(pages[name], encoding='utf-8')
    (OUT / 'llms.txt').write_text(llms, encoding='utf-8')
    # T-57: the four moved addresses (tools/moved.py), written last so no menu, sitemap or llms.txt line reaches them.
    import moved
    for old in moved.MOVED:
        if old in pages:
            print('FINAL: %s is a page again; take it out of tools/moved.py first' % old)
            sys.exit(1)
        (OUT / old).write_text(moved.stub(old), encoding='utf-8')
    print('final: structured data on local.html, sonoma-county.html and mainframe.html')
    if CF_BEACON_TOKEN:
        print('final: visit counter on %d pages (not %s)' % (len(pages) - len(NO_BEACON), ', '.join(NO_BEACON)))
    else:
        print('final: no visit counter (CF_BEACON_TOKEN is empty)')
