# Opens the main pages of an unpublished theme and reports script errors, sideways overflow, pictures without alt, controls without a
# name, small tap targets and links that go nowhere. python setup/site_check.py <themeId> desk|phone [view]
import sys, re
from playwright.sync_api import sync_playwright
T, kind = sys.argv[1:3]; view = sys.argv[3] if len(sys.argv) > 3 else ''
B = 'https://bbvjit-ng.myshopify.com'; K = 'edb01443cefcdc237344e5671a52d67b'
v = '&view=' + view if view else ''
P = ['/?a=1' + v, '/collections/all?a=1' + v, f'/products_preview?preview_key={K}' + v, '/blogs/journal?a=1' + v, '/cart?a=1' + v, '/search?q=saffron' + v, '/pages/our-story', '/pages/our-story?view=about', '/pages/our-story?view=waitlist', '/pages/our-story?view=ritual-guide', '/pages/our-story?view=promise', '/pages/our-story?view=reviews', '/pages/founders', '/pages/help', '/pages/contact', '/pages/track-order', '/pages/terms']
JS = '''()=>{const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!='hidden'&&!e.closest('[inert],[aria-hidden=true],[hidden]')};
const nm=e=>(e.getAttribute('aria-label')||e.textContent||'').trim()||[...e.querySelectorAll('img')].map(i=>i.alt).join('')||e.title||(e.labels&&[...e.labels].map(l=>l.textContent).join(''))||e.getAttribute('aria-labelledby')||'';
const q=s=>[...document.querySelectorAll(s)].filter(e=>!e.closest('#preview-bar-iframe,#shopify-pc__banner,[id^=shopify-pc]'));
return {w:document.documentElement.scrollWidth-innerWidth,h1:q('h1').filter(vis).length,alt:q('img:not([alt])').length,name:q('button,a[href],input:not([type=hidden]),select,textarea').filter(e=>vis(e)&&!nm(e)).map(e=>e.outerHTML.slice(0,90)).slice(0,3),
small:q('button,a.btn,summary,input:not([type=hidden]):not([type=checkbox])').filter(e=>vis(e)&&e.getBoundingClientRect().height<40).map(e=>nm(e).slice(0,24)+' '+Math.round(e.getBoundingClientRect().height)).slice(0,4),
links:[...new Set(q('a[href]').map(a=>a.href.split('#')[0]).filter(h=>h.startsWith(location.origin)))]}}'''
links = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge', headless=True)
    c = b.new_context(viewport={'width': 1440, 'height': 900}) if kind == 'desk' else b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    g = c.new_page(); errs = []; g.on('pageerror', lambda e: errs.append(str(e)[:120]))
    g.goto(B + '/?preview_theme_id=' + T, wait_until='domcontentloaded')
    for path in P:
        g.wait_for_timeout(1500); errs.clear(); r = g.goto(B + path, wait_until='load', timeout=45000)
        if r.status == 429: sys.exit('429: too many requests, stopped at ' + path + '. Leave the store alone for a quarter of an hour.')
        g.wait_for_timeout(500); d = g.evaluate(JS)
        for h in d['links']: links.setdefault(h, path)
        note = [f'{k}: {d[k]}' for k in ('alt', 'name', 'small') if d[k]] + ([f'overflow {d["w"]}'] if d['w'] > 0 else []) + ([f'h1 x{d["h1"]}'] if d['h1'] != 1 else []) + (['ERR ' + '; '.join(errs)] if errs else [])
        print(r.status, path, '|', ' | '.join(note) or 'ok')
    if kind == 'desk':
        for h, at in links.items():
            if re.search(r'/(account|customer|cart/)', h) or '/authentication' in h: continue
            g.wait_for_timeout(1200); s = c.request.get(h, max_redirects=5).status
            if s == 429: sys.exit('429: too many requests, stopped at ' + h.replace(B, ''))
            if s != 200: print('  LINK', s, h.replace(B, ''), 'on', at)
        print(len(links), 'links')
    b.close()
