"""Clean background plates from the approved Codex concept frames: the Codex pack, its shadow and the
baked-in text are removed and the hole is filled smoothly from the surrounding wall and floor, so
the real 3D pack can be laid onto exactly the approved background.

python plates.py <codex_out_dir> <plates_dir>   -> plate_<product>_<framing>.png (+ _mask.png to check)
"""
import os
import sys

import cv2
import numpy as np

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
NAMES = {'cleanser': '1_cleanse', 'serum': '2_treat', 'spf': '3_protect', 'night': '4_repair'}


def fill(img, hole, sigma):
    """Normalized convolution: fill the hole from the known pixels around it, smoothly."""
    known = (~hole).astype(np.float32)
    out = img.copy()
    num = cv2.GaussianBlur(img * known[..., None], (0, 0), sigma)
    den = cv2.GaussianBlur(known, (0, 0), sigma)[..., None]
    sm = num / np.maximum(den, 1e-4)
    out[hole] = sm[hole]
    return out


for prod, tag in NAMES.items():
    for fm in ('desk', 'phone'):
        bgr = cv2.imread(os.path.join(SRC, '%s_%s.png' % (fm, tag))).astype(np.float32)
        H, W = bgr.shape[:2]
        lum = bgr @ np.array([0.11, 0.59, 0.3], np.float32)
        # 1. text and thin bright marks: much brighter than their surroundings
        local = cv2.medianBlur(np.clip(lum, 0, 255).astype(np.uint8), 41).astype(np.float32)
        text = (lum - local) > 18
        # 2. the Codex pack: GrabCut inside the central box where Codex put it
        if fm == 'desk':
            rect = (int(0.28 * W), int(0.06 * H), int(0.44 * W), int(0.90 * H))
        else:
            rect = (int(0.18 * W), int(0.04 * H), int(0.64 * W), int(0.54 * H))
        mask = np.zeros((H, W), np.uint8)
        bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
        cv2.grabCut(bgr.astype(np.uint8), mask, rect, bgd, fgd, 6, cv2.GC_INIT_WITH_RECT)
        pack = (mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)
        n, lab, stats, _ = cv2.connectedComponentsWithStats(pack.astype(np.uint8))
        if n > 1:
            big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
            pack = lab == big
        ys, xs = np.nonzero(pack)
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        # fill holes in the pack mask (its label etc.) with its convex hull
        hull = cv2.convexHull(np.stack([xs, ys], 1).astype(np.int32))
        pm = np.zeros((H, W), np.uint8)
        cv2.fillConvexPoly(pm, hull, 1)
        # 3. its shadow: the floor band from the pack's foot out to the right (the key is front-left)
        pw = x1 - x0
        sh = np.zeros((H, W), np.uint8)
        cv2.ellipse(sh, (int(x1 + 0.35 * pw), int(y1 - 0.02 * H)), (int(1.1 * pw), int(0.07 * H)), 0, 0, 360, 1, -1)
        cv2.ellipse(sh, (int((x0 + x1) / 2), int(y1)), (int(0.75 * pw), int(0.035 * H)), 0, 0, 360, 1, -1)
        hole = (pm > 0) | (sh > 0)
        hole = cv2.dilate(hole.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
        text = cv2.dilate(text.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
        allhole = hole | text
        out = fill(bgr, allhole, sigma=0.06 * max(H, W))
        out = fill(out, allhole, sigma=0.03 * max(H, W)) * 0.5 + out * 0.5 if False else out
        # a touch of grain, as in the Codex frames, so the gradient never bands
        rng = np.random.default_rng(7)
        out = out + rng.normal(0, 1.2, out.shape).astype(np.float32) * allhole[..., None]
        cv2.imwrite(os.path.join(OUT, 'plate_%s_%s.png' % (prod, fm)), np.clip(out, 0, 255).astype(np.uint8))
        vis = bgr.copy()
        vis[allhole] = vis[allhole] * 0.3 + np.array([255, 255, 0], np.float32) * 0.7
        cv2.imwrite(os.path.join(OUT, 'check_%s_%s.jpg' % (prod, fm)), cv2.resize(vis, (W // 3, H // 3)))
        print(prod, fm, 'pack box', (x0 / W, y0 / H, x1 / W, y1 / H))
