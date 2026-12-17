# Builds the static pages from the approved prototype:
#   theme/sections/page-story.liquid, theme/sections/page-founders.liquid  (markup as approved)
#   setup/pages.json   title, handle, template, lede, SEO description and body for every Shopify page,
#                      plus the Shopify policy bodies (privacy, terms, refund, shipping)
# Links to prototype files become Shopify URLs; img/ paths become theme assets.
import json, re, pathlib, html as H

ROOT = pathlib.Path(__file__).resolve().parent.parent
WS = ROOT / 'website_source'
DIMS = json.loads((ROOT / 'setup' / 'img_dims.json').read_text(encoding='utf-8'))
HANDLE = {'cleanser': 'velvet-melt-cleanser', 'serum': 'velvet-radiance-serum', 'spf': 'radiance-veil-spf-50', 'night': 'repair-reset-night-cream', 'ritual': 'the-ritual'}
PAGES = {'index.html': '/', 'shop.html': '/collections/all', 'story.html': '/pages/our-story', 'founders.html': '/pages/founders',
         'ingredients.html': '/pages/ingredients', 'journal.html': '/blogs/journal', 'help.html': '/pages/help', 'contact.html': '/pages/contact',
         'track-order.html': '/pages/track-order', 'privacy.html': '/pages/privacy-policy', 'terms.html': '/pages/terms',
         'refund-policy.html': '/pages/refund-policy', 'shipping-policy.html': '/pages/shipping-policy', 'cookie-policy.html': '/pages/cookie-policy',
         'disclaimer.html': '/pages/disclaimer', 'account.html': '/account', 'cart.html': '/cart', 'checkout.html': '/checkout', 'legal.html': '/pages/privacy-policy'}

def must(c, what):
    if not c: raise SystemExit('build_pages: expected ' + what)

def url(u):
    m = re.match(r'([a-z0-9-]+\.html)(\?p=([a-z]+))?(#.*)?$', u)
    if not m: return u
    f, _, p, frag = m.groups(); frag = frag or ''
    if f == 'product.html': return '/products/' + HANDLE.get(p or 'serum', 'velvet-radiance-serum') + frag
    if f.startswith('journal-'): return '/blogs/journal/' + f[len('journal-'):-5] + frag
    must(f in PAGES, 'a route for ' + f)
    return PAGES[f] + frag

def links(s):
    return re.sub(r'href="([^"]+)"', lambda m: 'href="%s"' % url(m.group(1)), s)

def liquid_imgs(s):
    def f(m):
        name = m.group(1); d = DIMS.get(name)
        return 'src="{{ \'%s\' | asset_url }}"' % name + (' width="%d" height="%d"' % tuple(d) if d else '')
    s = re.sub(r'src="img/([^"]+)"', f, s)
    return re.sub(r'url\(img/([^)]+)\)', lambda m: "url({{ '%s' | asset_url }})" % m.group(1), s)

def page(name):
    s = (WS / name).read_text(encoding='utf-8')
    main = re.search(r'<main([^>]*)>\n?(.*?)\n?</main>', s, re.S); must(main, '<main> in ' + name)
    style = re.search(r'<style>\n?(.*?)</style>', s, re.S)
    desc = re.search(r'<meta name="description" content="([^"]*)"', s)
    title = re.search(r'<title>([^<|]*)', s)
    return {'cls': re.search(r'class="([^"]*)"', main.group(1)).group(1) if 'class' in main.group(1) else '', 'main': main.group(2),
            'style': style.group(1) if style else '', 'desc': H.unescape(desc.group(1)) if desc else '', 'title': title.group(1).strip() if title else ''}

def section(file, p, name, note):
    body = liquid_imgs(links(p['main'])).replace('href="/"', 'href="{{ routes.root_url }}"')
    must('img/' not in body and '.html' not in body, 'no prototype paths left in ' + file)
    out = '{%- comment -%}\n  ' + note + '\n  Built by setup/build_pages.py from the approved prototype; rebuild rather than editing by hand.\n{%- endcomment -%}\n'
    if p['style']: out += '<style>\n' + liquid_imgs(p['style']).strip() + '\n</style>\n'
    if p['cls']: body = '<div class="%s">\n%s\n</div>' % (p['cls'], body)
    out += body + '\n\n{% schema %}\n' + json.dumps({'name': name, 'settings': [{'type': 'paragraph', 'content': 'The approved page design. Founders\' own words and photos replace the marked drafts when they arrive.'}]}, indent=2) + '\n{% endschema %}\n'
    (ROOT / 'theme' / 'sections' / file).write_text(out, encoding='utf-8', newline='\n')

story, founders = page('story.html'), page('founders.html')
section('page-story.liquid', story, 'Our story', 'Our story: three generations, the law ledger, the dermatologist\'s desk and the formulation notebook.')
section('page-founders.liquid', founders, 'Founders', 'Founders: Abhinn and Vedant. The founders\' own note and photos are marked drafts until they send theirs.')

# ---------- Shopify pages ----------
def pol(name):
    p = page(name)
    m = re.search(r'<p class="pol-lede">(.*?)</p>', p['main'], re.S)
    art = re.search(r'<article class="pol-art">(.*)</article>', p['main'], re.S); must(art, 'pol-art in ' + name)
    h1 = re.search(r'<h1>(.*?)</h1>', p['main'])
    return {'title': H.unescape(h1.group(1)), 'lede': H.unescape(re.sub('<[^>]+>', '', m.group(1))) if m else '', 'desc': p['desc'], 'body': links(art.group(1)).strip()}

out = []
for f, handle, tpl in [('privacy.html', 'privacy-policy', 'policy'), ('terms.html', 'terms', 'policy'), ('refund-policy.html', 'refund-policy', 'policy'),
                       ('shipping-policy.html', 'shipping-policy', 'policy'), ('cookie-policy.html', 'cookie-policy', 'policy'), ('disclaimer.html', 'disclaimer', 'policy')]:
    d = pol(f); d.update(handle=handle, template=tpl); out.append(d)
for f, handle, tpl, title in [('story.html', 'our-story', 'story', 'Our story'), ('founders.html', 'founders', 'founders', 'Founders'),
                              ('ingredients.html', 'ingredients', 'ingredients', 'Ingredients'), ('help.html', 'help', 'faq', 'Help and FAQ'),
                              ('contact.html', 'contact', 'contact', 'Contact us'), ('track-order.html', 'track-order', 'track-order', 'Track your order')]:
    p = page(f)
    lede = re.search(r'<p class="pol-lede">(.*?)</p>', p['main'])
    out.append({'title': title, 'handle': handle, 'template': tpl, 'desc': p['desc'], 'lede': H.unescape(lede.group(1)) if lede else '', 'body': ''})
for d in out:
    if not d['desc']: d['desc'] = d['lede']
(ROOT / 'setup' / 'pages.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print('sections: page-story, page-founders; pages.json:', ', '.join(d['handle'] for d in out))
for d in out: print(' ', d['handle'], '|', d['title'], '|', (d['desc'] or '')[:70], '| body', len(d['body']))

# ---------- Journal articles ----------
arts = []
for f in sorted(WS.glob('journal-*.html')):
    s = f.read_text(encoding='utf-8')
    hdr = re.search(r'<header class="art-h">(.*?)</header>', s, re.S); must(hdr, 'art-h in ' + f.name)
    meta = re.search(r'<p class="jmeta"><span class="k">([^<]*)</span><span>([^<]*)</span><span>(\d+) min read</span>', hdr.group(1)); must(meta, 'jmeta in ' + f.name)
    fig = re.search(r'<figure class="art-fig"><img src="img/([^"]+)"', s); must(fig, 'art-fig in ' + f.name)
    body = re.search(r'<article class="art">\n?(.*?)\s*</article>', s, re.S); must(body, 'article.art in ' + f.name)
    prod = re.search(r'<aside class="art-prod".*?href="product\.html\?p=([a-z]+)"', s, re.S)
    b = links(body.group(1)).strip()
    must('img/' not in b and '.html' not in b, 'no prototype paths left in ' + f.name)
    arts.append({'handle': f.stem[len('journal-'):], 'title': H.unescape(re.search(r'<h1>(.*?)</h1>', hdr.group(1)).group(1)),
                 'dek': H.unescape(re.search(r'<p class="dek">(.*?)</p>', hdr.group(1)).group(1)), 'tag': H.unescape(meta.group(1)),
                 'date': meta.group(2), 'read': int(meta.group(3)), 'image': fig.group(1), 'product': prod.group(1) if prod else None,
                 'desc': page(f.name)['desc'], 'body': b})
(ROOT / 'setup' / 'articles.json').write_text(json.dumps(arts, ensure_ascii=False, indent=1), encoding='utf-8')
print('articles.json:', ', '.join('%s (%s, %s)' % (a['handle'], a['tag'], a['date']) for a in arts))
