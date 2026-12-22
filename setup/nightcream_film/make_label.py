"""Night Cream jar label, rebuilt flat from the real jar (photos 22 Dec 2026).

Draws the print that wraps the frosted glass base as one wide grey mask
(white = ivory ink).  Every size and position below was measured off the
straight-on studio photo (refs/p07.jpg) and the WhatsApp turn-around video:
  s  = distance along the jar's circumference from the front, in mm (+ = right)
  y  = distance down from the cap line (groove), in mm
The glass base is 62 mm across and 34 mm tall, so the strip is 194.8 x 34 mm.
The strip's left edge sits at s = -56.8 mm (-105 deg), in the blank back area,
so the wrap seam never crosses print.

Run:  python setup/nightcream_film/make_label.py <out_dir> <emblem_photo>
"""
import math
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = 'C:/Users/HP/OneDrive/Desktop/ZIK/lumiryaa/theme/assets/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
EMBLEM_SRC = sys.argv[2] if len(sys.argv) > 2 else None

D_MM, H_MM = 62.0, 34.0
CIRC = math.pi * D_MM
W = 8192
PX = W / CIRC                     # px per mm (42.06)
H = round(H_MM * PX)
SEAM_MM = 105 / 360 * CIRC        # strip starts 105 deg left of the front


def X(s_mm):
    return (s_mm + SEAM_MM) * PX


def Y(y_mm):
    return y_mm * PX


def font(name, cap_mm):
    """Font sized so its capital H is cap_mm tall."""
    probe = ImageFont.truetype(ROOT + name, 400)
    b = probe.getbbox('H')
    cap400 = b[3] - b[1]
    return ImageFont.truetype(ROOT + name, max(8, round(400 * cap_mm * PX / cap400)))


def text_layer(txt, ft, stroke=0, italic=0.0, squeeze=1.0):
    """Text on its own transparent layer, cropped so (0,0) is the cap-top left."""
    b = ft.getbbox(txt, stroke_width=stroke)
    pad = 40
    w, h = b[2] - b[0] + pad * 2, b[3] - b[1] + pad * 2
    lay = Image.new('L', (w, h), 0)
    ImageDraw.Draw(lay).text((pad - b[0], pad - b[1]), txt, font=ft, fill=255,
                             stroke_width=stroke, stroke_fill=255)
    if italic:
        k = math.tan(math.radians(italic))
        lay = lay.transform((w + int(h * k), h), Image.AFFINE,
                            (1, k, -h * k, 0, 1, 0), Image.BICUBIC)
    if squeeze != 1.0:
        lay = lay.resize((max(1, round(lay.width * squeeze)), lay.height), Image.LANCZOS)
    # cap top of 'H' in this font, relative to the layer
    hb = ft.getbbox('H')
    cap_top = pad - b[1] + hb[1]
    bb = lay.getbbox()
    return lay, bb, cap_top


def width_mm(txt, ft, stroke=0):
    b = ft.getbbox(txt, stroke_width=stroke)
    return (b[2] - b[0]) / PX


canvas = Image.new('L', (W, H), 0)


def put(lay, bb, cap_top, left_mm=None, center_mm=None, cap_top_mm=0.0):
    x0 = bb[0]
    ink_w = bb[2] - bb[0]
    if center_mm is not None:
        left_px = X(center_mm) - ink_w / 2
    else:
        left_px = X(left_mm)
    canvas.paste(255, (round(left_px - x0), round(Y(cap_top_mm) - cap_top)), lay)


INK = 0.012  # ink spread: stroke as a fraction of font size

def fit(name, txt, want_mm, stroke_k=INK):
    """Font sized so txt spans want_mm (as measured on the jar)."""
    ft = font(name, 1.4)
    for _ in range(3):
        w = width_mm(txt, ft, max(1, round(ft.size * stroke_k)))
        ft = ImageFont.truetype(ROOT + name, max(8, round(ft.size * want_mm / w)))
    return ft


# ---- product block (front-right) --------------------------------------------
LEFT = 5.16
f_head = fit('Aspekta-600.woff2', 'REPAIR & RESET', 25.6, INK * 1.6)
st_head = max(1, round(f_head.size * INK * 1.6))
for txt, top in (('REPAIR & RESET', 8.25), ('NIGHT CREAM', 12.3)):
    lay, bb, ct = text_layer(txt, f_head, st_head)
    put(lay, bb, ct, left_mm=LEFT, cap_top_mm=top)
print('heading cap mm', round((f_head.getbbox('H')[3] - f_head.getbbox('H')[1]) / PX, 2), '(photo 2.2)')
print('heading width mm', round(width_mm('REPAIR & RESET', f_head, st_head), 1), '(photo 25.6)')

f_sub = fit('Aspekta-600.woff2', '0.3% Retinol + 2% Saffron', 21.6)
st_sub = max(1, round(f_sub.size * INK))
lay, bb, ct = text_layer('0.3% Retinol + 2% Saffron', f_sub, st_sub)
put(lay, bb, ct, left_mm=LEFT, cap_top_mm=16.95)
sub_w = width_mm('0.3% Retinol + 2% Saffron', f_sub, st_sub)
print('sub width mm', round(sub_w, 1), '(photo 21.6)')

f_suit = fit('Aspekta-400.woff2', 'Suitable for most skin types', 20.2)
lay, bb, ct = text_layer('Suitable for most skin types', f_suit, max(1, round(f_suit.size * INK)), italic=11)
put(lay, bb, ct, left_mm=LEFT, cap_top_mm=20.35)

f_net = fit('Aspekta-600.woff2', 'Net Qt: 50 g / 1.76 oz', 13.9)
lay, bb, ct = text_layer('Net Qt: 50 g / 1.76 oz', f_net, max(1, round(f_net.size * INK)))
put(lay, bb, ct, left_mm=LEFT, cap_top_mm=23.0)

rule_w = max(width_mm('NIGHT CREAM', f_head, st_head), sub_w) + 0.2
dr = ImageDraw.Draw(canvas)
for y in (15.85, 19.75):
    dr.rectangle((X(LEFT), Y(y) - 0.075 * PX, X(LEFT + rule_w), Y(y) + 0.075 * PX), fill=255)

# ---- logo block (front-left) --------------------------------------------------
f_wm = font('marcellus.woff2', 4.55)
st_wm = 0   # the printed wordmark is light, like the font itself
WM_W = 25.2   # measured on the jar: the printed wordmark is narrower than the font
lay, bb, ct = text_layer('LUMIRYAA', f_wm, st_wm)
lay, bb, ct = text_layer('LUMIRYAA', f_wm, st_wm, squeeze=WM_W * PX / (bb[2] - bb[0]))
WM_LEFT = -29.3
put(lay, bb, ct, left_mm=WM_LEFT, cap_top_mm=19.85)
wm_w = (bb[2] - bb[0]) / PX
print('wordmark width mm', round(wm_w, 1), '(photo 25.2)')
f_tm = font('Aspekta-400.woff2', 1.4)
lay, bb, ct = text_layer('TM', f_tm, max(1, round(f_tm.size * INK)))
put(lay, bb, ct, left_mm=WM_LEFT + wm_w + 0.55, cap_top_mm=19.85 - 0.1)

EMB_C, EMB_Y, EMB_D = WM_LEFT + wm_w / 2, 13.3, 10.1
cx, cy, r_out = X(EMB_C), Y(EMB_Y), EMB_D / 2 * PX
ring = 0.30 * PX
dr.ellipse((cx - r_out, cy - r_out, cx + r_out, cy + r_out), fill=255)
dr.ellipse((cx - r_out + ring, cy - r_out + ring, cx + r_out - ring, cy + r_out - ring), fill=0)

if EMBLEM_SRC:
    # the flower, lifted from the large print on the carton's side and cleaned
    src = Image.open(EMBLEM_SRC).convert('RGB')
    ccx, ccy, R = 1393, 573, 99          # ring centre and outer radius on the carton photo
    crop = src.crop((ccx - R, ccy - R, ccx + R, ccy + R))
    r_, g_, b_ = crop.split()
    # ink is light and neutral, carton is red: key on green (red board is low in green)
    key = g_.point(lambda v: max(0, min(255, (v - 60) * 255 // 50)))
    # keep only the flower (inside the inner ring)
    m = Image.new('L', crop.size, 0)
    ImageDraw.Draw(m).ellipse((R - 0.74 * R, R - 0.74 * R, R + 0.74 * R, R + 0.74 * R), fill=255)
    key = ImageChops.multiply(key, m)
    up = 10
    big = key.resize((crop.width * up, crop.height * up), Image.BICUBIC).filter(ImageFilter.GaussianBlur(up * 0.5))
    big = big.point(lambda v: 0 if v < 110 else 255 if v > 146 else (v - 110) * 255 // 36)
    bb = big.getbbox()
    flower = big.crop(bb)
    target_h = 0.62 * EMB_D * PX
    k = target_h / flower.height
    flower = flower.resize((max(1, round(flower.width * k)), round(target_h)), Image.LANCZOS)
    # the flower's box centre sits a touch below the ring centre on the real print
    canvas.paste(255, (round(cx - flower.width / 2), round(cy - flower.height / 2 + 0.02 * EMB_D * PX)), flower)

# ---- tagline (back) -------------------------------------------------------------
f_tag = font('Aspekta-400.woff2', 2.0)
f_dev = ImageFont.truetype(ROOT + 'deva.woff2', round(f_tag.size * 1.02))
st_tag = max(1, round(f_tag.size * INK))
dev_lay, dev_bb, _ = text_layer('केसर', f_dev, st_tag)
rest = ' whispered the secret of overnight radiance.'
rest_lay, rest_bb, rest_ct = text_layer(rest, f_tag, st_tag)
line1_w = (dev_bb[2] - dev_bb[0]) + f_tag.getlength(' ') + (rest_bb[2] - rest_bb[0])
TAG_C = 73.0
l1_left = TAG_C - line1_w / PX / 2
# Devanagari sits on the Latin baseline: align bottoms of the base glyphs (headline-free part)
lat_h = f_tag.getbbox('x')
y1 = 10.7
put(rest_lay, rest_bb, rest_ct, left_mm=l1_left + ((dev_bb[2] - dev_bb[0]) + f_tag.getlength(' ')) / PX, cap_top_mm=y1)
base_px = Y(y1) + (f_tag.getbbox('H')[3] - f_tag.getbbox('H')[1])
dv_ink = dev_lay.crop(dev_bb)
canvas.paste(255, (round(X(l1_left)), round(base_px - dv_ink.height + 0.02 * dv_ink.height)), dv_ink)
l2_lay, l2_bb, l2_ct = text_layer('Science turned up the volume.', f_tag, st_tag)
put(l2_lay, l2_bb, l2_ct, center_mm=TAG_C, cap_top_mm=y1 + 4.6)
print('tagline line 1 width mm', round(line1_w / PX, 1), '(video ~68-72)')

canvas.save(OUT + '/label_mask.png', optimize=True)
prev = Image.new('RGB', (W, H), (110, 20, 32))
prev.paste((236, 226, 200), (0, 0), canvas)
prev.resize((W // 4, H // 4), Image.LANCZOS).save(OUT + '/label_preview.png')
# front-facing crop at full res for checking against the photo
x0, x1 = X(-32), X(33)
prev.crop((round(x0), 0, round(x1), H)).save(OUT + '/label_front_full.png')
print('label', W, 'x', H, 'px,', round(PX, 2), 'px/mm')
