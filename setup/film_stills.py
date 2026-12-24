# The still pictures that go with the product films, taken from the films themselves so nothing jumps when a film starts.
# Run from the project root: python setup/film_stills.py <folder with the web films wg1_d.mp4 ...> <the transparent still night_desk_0000.png>
# 1 cleanser, 2 serum, 3 sunscreen, 4 night cream. Writes wr_<k>.webp (wide), wr_<k>_m.webp (square, shop), wp_<k>.webp (tall, phone homepage),
# and the Night Cream's cut-out pp_night.webp with the pictures that show it large.
import cv2, numpy as np, sys
from PIL import Image
W, STILL = sys.argv[1].rstrip('/\\') + '/', sys.argv[2]
A = 'theme/assets/'
def first(f):
    ok, i = cv2.VideoCapture(W + f).read(); assert ok, f
    return Image.fromarray(i[..., ::-1])
def save(i, n, q=86): i.save(A + n, quality=q, method=6); print(n, i.size)
for n, k in ((1, 'cleanser'), (2, 'serum'), (3, 'spf'), (4, 'night')):
    d, m, s = first(f'wg{n}_d.mp4'), first(f'wg{n}_m.mp4'), first(f'wg{n}_s.mp4')
    save(d, f'wr_{k}.webp'); save(s.resize((1080, 1080), Image.LANCZOS), f'wr_{k}_m.webp'); save(m, f'wp_{k}.webp')
    if k == 'night':
        save(d, 'w_night2.webp'); save(m, 'w_night2_m.webp'); save(d.crop((560, 170, 1360, 970)), 'tx_night.webp')
# the cut-out: the jar alone, without its shadow, on the same 626 x 572 canvas as before, standing on the bottom edge
i = cv2.imread(STILL, cv2.IMREAD_UNCHANGED); a = i[..., 3].astype(np.float32) / 255
n, lb, st, _ = cv2.connectedComponentsWithStats((a > .97).astype(np.uint8)); b = 1 + int(np.argmax(st[1:, 4])); jar = (lb == b).astype(np.uint8)
lit = i[..., :3].max(2) > 14                                            # the shadow is black, the jar never is
jar &= cv2.morphologyEx(lit.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9)))
edge = cv2.GaussianBlur(cv2.dilate(jar, np.ones((3, 3))).astype(np.float32), (0, 0), .8); a = np.minimum(a, edge)
ys, xs = np.where(a > .05); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
c = np.dstack([i[y0:y1, x0:x1, 2::-1], (a[y0:y1, x0:x1] * 255).astype(np.uint8)]); c = Image.fromarray(c, 'RGBA')
h = round(626 * c.height / c.width); print('cut-out', c.size, '->', 626, h); c = c.resize((626, min(h, 572)), Image.LANCZOS)
o = Image.new('RGBA', (626, 572), (0, 0, 0, 0)); o.paste(c, (0, 572 - c.height)); save(o, 'pp_night.webp', 90)
