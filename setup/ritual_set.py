# The set picture: the four packs with the current jar, at their true heights next to each other, on the site's paper colour.
# Run from the project root: python setup/ritual_set.py   writes theme/assets/ritual_set.webp (2000 x 1250)
# Heights in mm are the ones the 3D models use (tubes 135, serum 92, jar 53); correct them here if the client sends others.
from PIL import Image, ImageFilter, ImageChops
import numpy as np
W, H, PAPER, PX = 2000, 1250, (239, 227, 212), 6.35
FLOOR = 1052
ORDER = [('pp_cleanser', 135), ('pp_serum', 92), ('pp_sunscreen', 135), ('pp_night', 56)]   # the jar's cut-out includes the lid's far rim
GAP = 74
packs = []
for n, mm in ORDER:
    i = Image.open(f'theme/assets/{n}.webp').convert('RGBA'); i = i.crop(i.getchannel('A').point(lambda v: 255 if v > 12 else 0).getbbox())
    h = round(mm * PX); packs.append((n, i.resize((round(i.width * h / i.height), h), Image.LANCZOS)))
total = sum(i.width for _, i in packs) + GAP * 3
x = (W - total) // 2
# the room: paper, a breath lighter behind the packs, a breath darker where the surface starts
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
base = np.ones((H, W, 3), np.float32) * np.array(PAPER, np.float32)
glow = np.exp(-(((xx - W / 2) / 760) ** 2 + ((yy - 560) / 420) ** 2))
base += glow[..., None] * np.array([9, 9, 10], np.float32)
surf = 1 / (1 + np.exp(-(yy - (FLOOR - 66)) / 16)) * np.exp(-((xx - W / 2) / 800) ** 4) * np.exp(-np.maximum(0, yy - FLOOR) / 120)
base -= surf[..., None] * np.array([9, 12, 15], np.float32)
sh = np.zeros((H, W), np.float32)
def blur(a, r): return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
pos = []
for n, i in packs:
    pos.append((x, FLOOR - i.height)); w = i.width
    foot = np.asarray(i.getchannel('A'), np.float32)[-max(8, i.height // 40):].max(0) > 60
    fx = np.where(foot)[0]; l, r = x + fx.min(), x + fx.max()
    def ell(cx, cy, rx, ry): return (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1).astype(np.float32)
    c, rw = (l + r) / 2, (r - l) / 2
    sh = np.maximum(sh, blur(ell(c, FLOOR - 7, rw * 1.0, 8), 4) * .66)              # where it touches
    sh = 1 - (1 - sh) * (1 - blur(ell(c + rw * .22, FLOOR - 1, rw * 1.16, 18), 15) * .34)   # the soft pool round it
    sh = 1 - (1 - sh) * (1 - blur(ell(c + rw * .9, FLOOR - 6, rw * 1.7, 24), 34) * .22)     # light from the left
    x += w + GAP
base = base * (1 - sh[..., None]) + np.array([92, 44, 34], np.float32) * sh[..., None]
rng = np.random.default_rng(3); base += rng.normal(0, .7, (H, W, 1))
im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
for (n, i), p in zip(packs, pos): im.alpha_composite(i, p)
im = im.convert('RGB'); im.save('theme/assets/ritual_set.webp', quality=90, method=6)
print(im.size, [im.getpixel((5, y)) for y in (5, 600, 1240)], pos)
