"""Grade the product plates to the colour of the wall behind the model in the homepage banner
(the end of the tear film), keeping each plate's own light: glow behind the pack, floor, vignette.

  python banner_tone.py <banner_end_frame.png> <plates_in_dir> <plates_out_dir>

Works in linear light: the plate's brightness is remapped (a power curve through two anchors: its
dark corners -> the banner's dark wall, its glow -> a touch above the banner's lit wall) and the
tint becomes the banner wall's.
"""
import os
import sys

import numpy as np
from PIL import Image


def lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def banner_tone(banner_png):
    b = lin(np.asarray(Image.open(banner_png).convert('RGB')).astype(np.float32) / 255)
    H, W = b.shape[:2]
    wall = np.concatenate([b[int(.05 * H):int(.85 * H), int(.62 * W):int(.96 * W)].reshape(-1, 3),
                           b[int(.05 * H):int(.85 * H), int(.02 * W):int(.12 * W)].reshape(-1, 3)])
    r = wall[:, 0]
    dark, lit = np.percentile(r, 3), np.percentile(r, 99)
    tint = np.median(wall[r > np.percentile(r, 50)] / wall[r > np.percentile(r, 50)][:, :1], 0)   # (1, g/r, b/r)
    return dark, lit, tint


def grade(plate_png, dark, lit, tint, glow=1.25):
    a = lin(np.asarray(Image.open(plate_png).convert('RGB')).astype(np.float32) / 255)
    r = np.maximum(a[..., 0], 1e-5)
    p_dark, p_lit = np.percentile(r, 2), np.percentile(r, 99.5)
    g = np.log(lit * glow / dark) / np.log(p_lit / p_dark)
    rn = dark * (r / p_dark) ** g
    out = rn[..., None] * tint[None, None, :]
    return Image.fromarray((srgb(out) * 255 + 0.5).astype(np.uint8), 'RGB')


if __name__ == '__main__':
    banner, src, dst = sys.argv[1:4]
    os.makedirs(dst, exist_ok=True)
    dark, lit, tint = banner_tone(banner)
    print('banner wall: dark %s lit %s tint %s (sRGB lit %s)' % (dark, lit, tint, (srgb(lit * tint) * 255).astype(int)))
    for f in sorted(os.listdir(src)):
        if f.startswith('plate_') and f.endswith('.png'):
            grade(os.path.join(src, f), dark, lit, tint).save(os.path.join(dst, f))
            print('graded', f)
