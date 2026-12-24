# The seven Night Cream pictures for the product page. Run from the project root: python setup/product_images/render.py [n3 n5 ...]
# Needs place_jar.py first. Writes setup/product_images/out/final/repair-reset-night-cream-<n>.jpg, 2000 x 2000.
import sys, os
import numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
D = 'setup/product_images/'; os.makedirs(D + 'out/final', exist_ok=True)


def pack(name, width, cy, W=2000):
    """the real jar on the site's paper, light from the upper left"""
    j = Image.open(D + 'src/jar_front.png'); j = j.crop(j.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox())
    h = round(width * j.height / j.width); j = j.resize((width, h), Image.LANCZOS); x, y = (W - width) // 2, round(cy - h / 2); fl = y + h
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32); base = np.ones((W, W, 3), np.float32) * np.array([239, 227, 212], np.float32)
    base += np.exp(-(((xx - 860) / 900) ** 2 + ((yy - 760) / 760) ** 2))[..., None] * np.array([10, 10, 11], np.float32)
    base -= (1 / (1 + np.exp(-(yy - fl + 150) / 26)))[..., None] * np.array([9, 12, 15], np.float32)
    def ell(cx, cy, rx, ry, b): return np.asarray(Image.fromarray(((((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(b)), np.float32) / 255
    r, c = width / 2, W / 2
    sh = 1 - (1 - .62 * ell(c, fl - r * .05, r * .93, r * .055, 9)) * (1 - .34 * ell(c + r * .12, fl - r * .02, r * 1.12, r * .12, 34)) * (1 - .20 * ell(c + r * .5, fl - r * .02, r * 1.5, r * .16, 70))
    base = base * (1 - sh[..., None]) + np.array([88, 40, 32], np.float32) * sh[..., None]
    base += np.random.default_rng(4).normal(0, .8, (W, W, 1)); im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA'); im.alpha_composite(j, (x, y)); im.convert('RGB').save(D + f'out/{name}.png')


pack('night_pack', 1120, 1010); pack('night_pack_c', 880, 1040)
want = sys.argv[1:] or [f'n{i}' for i in range(1, 8)]
with sync_playwright() as p:
    b = p.chromium.launch(channel='msedge', headless=True); g = b.new_page(viewport={'width': 2000, 'height': 2000})
    g.goto('file:///' + os.path.abspath(D + 'night.html').replace('\\', '/')); g.evaluate('document.fonts.ready'); g.wait_for_timeout(600)
    for n in want:
        g.locator('#' + n).screenshot(path=D + 'out/tmp.png'); Image.open(D + 'out/tmp.png').convert('RGB').save(D + f'out/final/repair-reset-night-cream-{n[1:]}.jpg', quality=92, subsampling=0)
    b.close()
os.remove(D + 'out/tmp.png')
f = [D + f'out/final/repair-reset-night-cream-{i}.jpg' for i in range(1, 8)]; f = [x for x in f if os.path.exists(x)]
s = Image.new('RGB', (4 * 660, 2 * 660), 'white')
for k, x in enumerate(f): s.paste(Image.open(x).resize((650, 650), Image.LANCZOS), (k % 4 * 660, k // 4 * 660))
s.save(D + 'out/sheet.jpg', quality=90)
