# Nothing may be named before its reveal, page code included. Reads every kind of page of the unpublished pre-launch theme in both
# phases and lists what should not be there. Run from the project root: python setup/reveal_check.py [brand|night|pages]
# One page every two seconds: faster than that and Shopify answers 429 and asks for a check that only a person may pass. It then stops.
import os, re, sys, time, http.cookiejar, urllib.request
from concurrent.futures import ThreadPoolExecutor
B, T = 'https://bbvjit-ng.myshopify.com', '193258455318'
jar = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar)); op.addheaders = [('User-Agent', 'Mozilla/5.0')]
op.open(B + '/?preview_theme_id=' + T, timeout=40).read()
THREE = r'pdp_(cleanser|serum|spf)|w[rfp]_(cleanser|serum|spf)|wg[123]_|pp_(sunscreen|spin)|pl_sil_|velvet[ -]melt|velvet[ -]radiance|radiance[ -]veil|w_(cleanser|serum|spf)|[pt][psx]_(cleanser|serum|spf)|p_(cleanser|serum|spf)|ritual_set|ritual_wide|share_ritual|5% ?niacinamide|10% ?niacinamide'
NIGHT = r'w[rp]_night|wf4_|wg4_|\bsaffron\b|retinol|>\s*repair\b|repair (&amp;|&|and|\\u0026) reset|repair-reset|night cream|w_night|p[ps]_night|pdp_night|p_nightcream|0\.3% ?retinol'
OLD = ['ayurveda-in-your-ritual', 'doses-on-the-front', 'kumkumadi-meets-cica', 'niacinamide-explained', 'starting-retinol', 'sunscreen-every-morning', 'the-four-step-ritual']
VIEW = ['/', '/collections/all', '/blogs/journal', '/search?q=retinol', '/search?q=serum', '/cart'] + ['/blogs/journal/' + h for h in OLD]
PAGE = ['/pages/' + h for h in ('our-story', 'our-story?view=about', 'our-story?view=waitlist', 'our-story?view=ritual-guide', 'our-story?view=promise', 'our-story?view=reviews', 'founders', 'ingredients', 'help', 'contact', 'track-order', 'terms', 'disclaimer', 'privacy-policy', 'refund-policy', 'shipping-policy', 'cookie-policy')] + ['/not-a-page', '/llms.txt', '/llms-full.txt']
jobs = [(p, v) for v in ('brand', 'night') for p in VIEW] + [(p, 'brand') for p in PAGE]

part = sys.argv[1] if len(sys.argv) > 1 else ''
if part: jobs = [j for j in jobs if (j[0] in PAGE) == (part == 'pages') and (part == 'pages' or j[1] == part)]


def one(job):
    time.sleep(2)
    path, v = job; u = B + path
    if path in VIEW: u += ('&' if '?' in u else '?') + 'view=' + v
    for go in range(4):
        try: r = op.open(u, timeout=40); code, t = r.status, r.read().decode('utf-8', 'replace'); break
        except urllib.error.HTTPError as e:
            code, t = e.code, e.read().decode('utf-8', 'replace')
            if code == 429: print('429: too many requests. Stopped at ' + path + '. Leave the store alone for a quarter of an hour, then run it again.', flush=True); os._exit(2)
            break
        except Exception as e: code, t = str(e)[:60], ''
    ours = 'LUM_PL' in t or 'llms' in path
    t = t.split('id="web-pixels-manager-setup"')[0] if 'web-pixels' in t else t
    hits = [t[max(0, m.start() - 60):m.end() + 40].replace('\n', ' ') for m in re.finditer(THREE if v == 'night' else THREE + '|' + NIGHT, t, re.I)]
    liquid = re.findall(r'Liquid (?:syntax )?error[^<]{0,120}', t)
    return path, v, code, ours, hits, liquid


bad = 0
with ThreadPoolExecutor(1) as ex:
    for path, v, code, ours, hits, liquid in ex.map(one, jobs):
        flag = '' if ours else '  NOT THE PRE-LAUNCH THEME'; bad += bool(hits or liquid or not ours)
        print(f'{v:5} {code} {path}{flag}  {len(hits)} hits' if hits or liquid or not ours else f'{v:5} {code} {path}  clean')
        for h in hits[:3]: print('        ', h)
        for l in liquid[:2]: print('        ', l)
print(bad, 'pages to look at of', len(jobs))
