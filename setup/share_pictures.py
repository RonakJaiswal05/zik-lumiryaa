# The picture a shared link shows (WhatsApp, Instagram, Google): 1200 x 630.
#   share_open.jpg    her behind the paper, before every product is out (names and shows no product)
#   share_ritual.jpg  the four packs, from 15 January
# Run from the project root: python setup/share_pictures.py
import io, json
from PIL import Image
d = json.load(open('website_source/seq/opening6.json')); buf = open('website_source/seq/opening6.frames.webp', 'rb').read()
k = d['order'].index(d['peek']); base = d['off'][0] - 0
raw = buf[d['off'][k] - base:d['off'][k + 1] - base]
im = Image.open(io.BytesIO(raw)).convert('RGB'); print(im.size)
h = round(im.width * 630 / 1200); im = im.crop((0, 60, im.width, 60 + h)).resize((1200, 630), Image.LANCZOS)
lg = Image.open('website_source/img/lockup-red.webp').convert('RGBA'); w = 330; lg = lg.resize((w, round(lg.height * w / lg.width)), Image.LANCZOS)
im.paste(lg, (1200 - w - 56, 430), lg); im.save('theme/assets/share_open.jpg', quality=88, optimize=True)
s = Image.open('theme/assets/ritual_set.webp').convert('RGB'); h = round(s.width * 630 / 1200)
s.crop((0, 100, s.width, 100 + h)).resize((1200, 630), Image.LANCZOS).save('theme/assets/share_ritual.jpg', quality=88, optimize=True)
