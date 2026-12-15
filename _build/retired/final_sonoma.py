"""final.py's sonoma() for sonoma-county.html, retired by T-77 (MERGE-2, Dec 14, 2026).

The Sonoma County page folded back into Local; /sonoma-county.html is a stub that forwards there
(tools/moved.py). This is the block as it stood in _build/final.py at origin/main f4c4f9b, kept as it was.
It is not run: it reads final.py's globals (pages, problems, one, plain, AMOUNT, business, meta_description)
and ../sonoma.json, which is in _build/retired/ now too.
"""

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


