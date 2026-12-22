"""Turn the approved pack mock-ups (transparent front cut-outs) into what Blender needs:
the pack's outline row by row, its parts, its colours, and its printed artwork as an ink map.

python prep_packs.py <img_dir> <assets_out_dir> [<mockup_dir>]
writes <pack>_profile.json and <pack>_ink.png for cleanser, serum, spf
<img_dir>: the website cut-outs (outline + artwork); <mockup_dir>: the client's 2000 px packshots
(Lumiryaa_By_Product), whose colours are the true pack colours (the cut-outs were boosted for the web)
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

IMG, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

# real heights (mm) of the packs, cap or dropper included; only proportions matter on screen
PACKS = {
    'cleanser': dict(file='cut_cleanser.webp', kind='tube', height=135.0, shot='02_Velvet_Melt_Cleanser'),
    'spf':      dict(file='cut_sunscreen.webp', kind='tube', height=135.0, shot='03_Radiance_Veil_Moisturiser_SPF50'),
    'serum':    dict(file='cut_serum.webp', kind='dropper', height=110.0, shot='01_Velvet_Radiance_Serum'),
}


def lin(c):
    c = np.asarray(c, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def red_body_colour(A, rows, al):
    """The lit body red: upper-mid luminance of the red pixels in these rows."""
    sub = A[rows[0]:rows[1]]
    m = al[rows[0]:rows[1]]
    R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
    red = m & (R > 60) & (G < 0.35 * R)
    px = sub[red][:, :3]
    lum = px @ [0.3, 0.6, 0.1]
    sel = px[(lum > np.percentile(lum, 60)) & (lum < np.percentile(lum, 85))]
    return [round(float(v), 4) for v in lin(np.median(sel, axis=0))]


for name, P in PACKS.items():
    im = Image.open(os.path.join(IMG, P['file'])).convert('RGBA')
    A = np.asarray(im).astype(float)
    H, W = A.shape[:2]
    al = A[..., 3] > 128
    rows = np.nonzero(al.any(1))[0]
    top, bot = rows.min(), rows.max()
    mm = P['height'] / (bot - top + 1)            # mm per pixel
    cx = W / 2
    prof = []
    for y in range(top, bot + 1):
        xs = np.nonzero(al[y])[0]
        if len(xs) == 0:
            continue
        prof.append([y, (xs.max() - xs.min() + 1) / 2])
    prof = np.array(prof)

    def width_at(y):
        return np.interp(y, prof[:, 0], prof[:, 1])

    # parts, found from the outline and colour (rows, from the top of the image)
    if P['kind'] == 'tube':
        # the cap starts where the outline steps in, in the lower fifth
        lo = int(top + 0.75 * (bot - top))
        w = np.array([width_at(y) for y in range(lo, bot - 45)])     # the foot bevel is left out
        d3 = w[3:] - w[:-3]
        step = lo + int(np.argmin(d3)) + 2
        parts = dict(crimp=[top, top + int(0.035 * (bot - top))], body=[top, step], cap=[step, bot])
        label_rows = [parts['crimp'][1], step]
        body_c = red_body_colour(A, label_rows, al)
        cap_c = red_body_colour(A, [step + 5, bot - 5], al)
        colours = dict(body=body_c, cap=cap_c)
    else:
        # white bulb, silver collar (dark/grey, low saturation), red neck + bottle
        R, G, B = A[..., 0], A[..., 1], A[..., 2]
        midc = np.array([A[y, int(cx) - 30:int(cx) + 30, :3].mean(0) for y in range(H)])
        sat = (midc.max(1) - midc.min(1)) / (midc.max(1) + 1)
        is_red = (midc[:, 0] > 50) & (midc[:, 1] < 0.4 * midc[:, 0])
        red_rows = np.nonzero(is_red & (np.arange(H) > top + 0.3 * (bot - top)))[0]
        neck = red_rows.min()
        light = np.nonzero((midc.mean(1) > 180) & (sat < 0.15) & (np.arange(H) < neck))[0]
        bulb_end = light[light < top + 0.3 * (bot - top)].max()
        # the collar: from the end of the bulb to the neck
        parts = dict(bulb=[top, bulb_end], collar=[bulb_end, neck], bottle=[neck, bot])
        label_rows = [neck + int(0.13 * (bot - neck)), bot - 10]
        colours = dict(body=red_body_colour(A, label_rows, al))
    # the printed artwork: ivory and gold ink on the red, inside the label area only
    R, G, B, a = A[..., 0], A[..., 1], A[..., 2], A[..., 3] / 255
    ratio = G / np.maximum(R, 1)
    ink = np.clip((ratio - 0.36) / 0.16, 0, 1) * np.clip((R - 110) / 40, 0, 1) * a
    band = np.zeros(H)
    band[label_rows[0]:label_rows[1]] = 1
    ink *= band[:, None]
    # leave out the shine lines along the pack's edges (they are light, not print)
    for y in range(H):
        xs = np.nonzero(al[y])[0]
        if len(xs):
            c, hw = (xs.max() + xs.min()) / 2, (xs.max() - xs.min()) / 2
            ink[y, np.abs(np.arange(W) - c) > 0.95 * hw] = 0
    gold = (B < 0.62 * G) & (ink > 0)
    out = np.zeros((H, W, 4), np.uint8)
    out[..., 0] = np.where(gold, 230, 246)     # gold or ivory, as printed
    out[..., 1] = np.where(gold, 178, 236)
    out[..., 2] = np.where(gold, 72, 218)
    out[..., 3] = (ink * 255).astype(np.uint8)
    ink_im = Image.fromarray(out, 'RGBA').resize((W * 2, H * 2), Image.LANCZOS)
    ink_im.save(os.path.join(OUT, '%s_ink.png' % name))
    data = dict(kind=P['kind'], height_mm=P['height'], mm_per_px=mm, img_w=W, img_h=H, top=int(top), bot=int(bot),
                cx=cx, profile=[[int(y), round(float(r), 2)] for y, r in prof[::3]] + [[int(prof[-1][0]), round(float(prof[-1][1]), 2)]],
                parts={k: [int(v[0]), int(v[1])] for k, v in parts.items()}, label_rows=[int(v) for v in label_rows],
                colours=colours)
    if len(sys.argv) > 3:
        # true colours from the client's packshot: lit body and cap, upper-mid luminance
        S = np.asarray(Image.open(os.path.join(sys.argv[3], P['shot'], '01_Packshot_Front.png')).convert('RGB')).astype(float)
        m = (S[..., 0] - S[..., 1] > 70) & (S[..., 1] < 0.4 * S[..., 0])
        ys = np.nonzero(m)[0]
        t, b = ys.min(), ys.max()

        def band(y0, y1):
            mm = m.copy()
            mm[:t + int(y0 * (b - t))] = 0
            mm[t + int(y1 * (b - t)):] = 0
            px = S[mm]
            lum = px @ [0.3, 0.6, 0.1]
            sel = px[(lum > np.percentile(lum, 60)) & (lum < np.percentile(lum, 85))]
            return [round(float(v), 4) for v in lin(np.median(sel, axis=0))]
        if P['kind'] == 'tube':
            data['colours'] = dict(body=band(0.1, 0.75), cap=band(0.86, 0.98))
        else:
            data['colours'] = dict(body=band(0.45, 0.95))
    json.dump(data, open(os.path.join(OUT, '%s_profile.json' % name), 'w'), indent=1)
    print(name, 'parts', data['parts'], 'colours', colours, 'ink px', int((ink > 0.5).sum()))
