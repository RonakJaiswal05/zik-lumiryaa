"""Clean background plates v2: Codex pack + shadow + all baked text removed, hole filled by a
biharmonic continuation of the set (keeps the halo's slope, so it domes behind the pack instead of
flattening), solved at 1/4 res, upsampled, pasted only inside the hole with an inward feather, then
grain matched to the surrounding frame. Outside the hole the plate is the Codex frame, byte for byte.

python plates2.py <codex_out_dir> <out_dir> [names...]
"""
import os
import sys
import time

import cv2
import numpy as np
from skimage.restoration import inpaint_biharmonic

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
NAMES = {'cleanser': '1_cleanse', 'serum': '2_treat', 'spf': '3_protect', 'night': '4_repair'}
ONLY = sys.argv[3:]
F = 4  # solve scale
BOX = {('cleanser', 'desk'): (.409, .18, .589, .91), ('serum', 'desk'): (.41, .125, .59, .922),
       ('spf', 'desk'): (.406, .133, .59, .911), ('night', 'desk'): (.330, .275, .668, .775),
       ('cleanser', 'phone'): (.361, .177, .631, .536), ('serum', 'phone'): (.378, .161, .617, .50),
       ('spf', 'phone'): (.364, .1375, .611, .508), ('night', 'phone'): (.28, .215, .74, .41)}


def lum(im):
    return im @ np.array([0.11, 0.59, 0.3], np.float32)


def fill_lowres(img, hole):
    """Biharmonic fill at 1/F res. img float32 BGR full res, hole bool full res -> full-res fill."""
    H, W = hole.shape
    h, w = H // F, W // F
    small = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    hs = cv2.resize(hole.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA) > 0
    hs = cv2.dilate(hs.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    sm = inpaint_biharmonic(small / 255.0, hs, channel_axis=-1).astype(np.float32) * 255.0
    return cv2.resize(sm, (W, H), interpolation=cv2.INTER_CUBIC)


def disk(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def nc(v, known, sigma, f=8):
    """normalized-convolution spread of v from known pixels (with a wide fallback deep in holes),
    computed at 1/f res (it is a smooth map)."""
    H, W = known.shape
    vs = cv2.resize(v * known, (W // f, H // f), interpolation=cv2.INTER_AREA)
    ks = cv2.resize(known.astype(np.float32), (W // f, H // f), interpolation=cv2.INTER_AREA)
    sg = sigma / f
    num, den = cv2.GaussianBlur(vs, (0, 0), sg), cv2.GaussianBlur(ks, (0, 0), sg)
    num2, den2 = cv2.GaussianBlur(vs, (0, 0), sg * 4), cv2.GaussianBlur(ks, (0, 0), sg * 4)
    r1 = num / np.maximum(den, 1e-6)
    r2 = num2 / np.maximum(den2, 1e-6)
    t = np.clip(den / 0.15, 0, 1)
    return cv2.resize(r1 * t + r2 * (1 - t), (W, H), interpolation=cv2.INTER_LINEAR)


def unit_hp(n):
    h = n - cv2.GaussianBlur(n, (0, 0), 2.0)
    return n / h.std()


def grain(hole, img, rng):
    """Grain whose strength and streak direction follow the frame locally (the floor is rougher
    and more horizontally streaked than the wall)."""
    H, W = hole.shape
    known = ~(cv2.dilate(hole.astype(np.uint8), disk(3)) > 0)
    hp = img - cv2.GaussianBlur(img, (0, 0), 2.0)
    hl = lum(hp)
    amp = np.sqrt(nc(hl * hl, known, 30))
    dx = cv2.Sobel(hl, cv2.CV_32F, 1, 0)
    dy = cv2.Sobel(hl, cv2.CV_32F, 0, 1)
    ex, ey = nc(dx * dx, known, 30), nc(dy * dy, known, 30)
    w = ey / np.maximum(ex + ey, 1e-6)
    wt = np.clip((w - 0.5) / 0.25, 0, 1)
    n1 = unit_hp(cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.6))
    n2 = unit_hp(cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=2.2, sigmaY=0.55))
    n = np.sqrt(1 - wt) * n1 + np.sqrt(wt) * n2
    ring = (cv2.dilate(hole.astype(np.uint8), disk(40)) > 0) & known
    ratio = hp[ring].std(0) / max(hl[ring].std(), 1e-3)  # per-channel strength vs luminance
    cn = unit_hp(cv2.GaussianBlur(rng.normal(0, 1, (H, W, 3)).astype(np.float32), (0, 0), 0.6))
    g = (0.85 * n[..., None] + 0.25 * cn) * amp[..., None] * ratio
    return g, hp[ring].std(0)


for prod, tag in NAMES.items():
    if ONLY and prod not in ONLY:
        continue
    for fm in ('desk', 'phone'):
        t0 = time.time()
        src = cv2.imread(os.path.join(SRC, '%s_%s.png' % (fm, tag)))
        bgr = src.astype(np.float32)
        H, W = bgr.shape[:2]
        L = lum(bgr)
        g = src[..., 1]
        # ---- 1. text / UI: cream marks (high green) over the red set
        gmed = cv2.medianBlur(g, 61).astype(np.float32)
        lmed = cv2.medianBlur(np.clip(L, 0, 255).astype(np.uint8), 61).astype(np.float32)
        txt = ((g.astype(np.float32) - gmed) > 7) | ((L - lmed) > 9)
        txt = cv2.morphologyEx(txt.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        # join letters into line blocks, close button outlines into solid pills
        txt = cv2.morphologyEx(txt, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (31, 15)))
        cs, _ = cv2.findContours(txt, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(txt, cs, -1, 1, -1)
        # ---- 2. the Codex pack: GrabCut at 1/F res inside the central box
        bx0, by0, bx1, by1 = BOX[(prod, fm)]  # pack box measured on the frame (fractions)
        sw, shh = W // F, H // F
        small = cv2.resize(src, (sw, shh), interpolation=cv2.INTER_AREA)
        mg = 0.025
        r = (int((bx0 - mg) * sw), int((by0 - mg * W / H * (0.6 if fm == 'desk' else 1)) * shh),
             int((bx1 - bx0 + 2 * mg) * sw), int((by1 - by0 + 2 * mg) * shh))
        m = np.zeros((shh, sw), np.uint8)
        cv2.grabCut(small, m, r, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_RECT)
        pk = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8)
        # never smaller than the measured box core, never wider than the box + margin
        core = np.zeros_like(pk)
        cv2.rectangle(core, (int((bx0 + 0.01) * sw), int((by0 + 0.01) * shh)), (int((bx1 - 0.01) * sw), int((by1 - 0.01) * shh)), 1, -1)
        lim = np.zeros_like(pk)
        cv2.rectangle(lim, (int((bx0 - 0.012) * sw), int((by0 - 0.012) * shh)), (int((bx1 + 0.012) * sw), int((by1 + 0.008) * shh)), 1, -1)
        pk = ((pk & lim) | core).astype(np.uint8)
        n, lab, stats, _ = cv2.connectedComponentsWithStats(pk)
        big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        ys, xs = np.nonzero(lab == big)
        hull = cv2.convexHull(np.stack([xs, ys], 1).astype(np.int32) * F + F // 2)
        pack = np.zeros((H, W), np.uint8)
        cv2.fillConvexPoly(pack, hull, 1)
        pys, pxs = np.nonzero(pack)
        x0, x1, y0, y1 = pxs.min(), pxs.max(), pys.min(), pys.max()
        pw, ph = x1 - x0, y1 - y0
        pack = cv2.dilate(pack, disk(10))
        # ---- 3. the shadow: find what is darker than the empty-set estimate around the foot
        search = np.zeros((H, W), np.uint8)
        cx = int((x0 + x1) / 2)
        cv2.ellipse(search, (int(x1 + 0.6 * pw), int(y1 - 0.01 * H)), (int(1.9 * pw), int(0.10 * H)), 0, 0, 360, 1, -1)
        cv2.ellipse(search, (cx, int(y1)), (int(0.95 * pw), int(0.06 * H)), 0, 0, 360, 1, -1)
        search = cv2.dilate(search | pack, disk(6))
        est = fill_lowres(bgr, (search | txt) > 0)
        dark = cv2.GaussianBlur(lum(est) - L, (0, 0), 3)
        sh = ((dark > 1.4) & (search > 0) & (pack == 0)).astype(np.uint8)
        # keep only shadow blobs that touch the pack
        n, lab, stats, _ = cv2.connectedComponentsWithStats(sh)
        touch = cv2.dilate(pack, disk(25)) > 0
        keep = np.zeros_like(sh)
        for i in range(1, n):
            if stats[i, cv2.CC_STAT_AREA] > 200 and (touch & (lab == i)).any():
                keep[lab == i] = 1
        # always cover the contact zone under the foot
        cv2.ellipse(keep, (cx, int(y1)), (int(0.70 * pw), int(0.03 * H)), 0, 0, 360, 1, -1)
        # the cast shadow fades out in a long thin tail: stretch the shadow mask sideways to cover it
        kw = int((0.07 if fm == 'desk' else 0.12) * W)
        keep = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * kw + 1, 9)))
        # ---- 4. the hole, with safe margins (pack 26 px, shadow 30 px, text 14 px)
        hole = (cv2.dilate(pack, disk(26 if fm == 'desk' else 48)) | cv2.dilate(keep, disk(36)) | cv2.dilate(txt, disk(14))) > 0
        hole = cv2.morphologyEx(hole.astype(np.uint8), cv2.MORPH_CLOSE, disk(15)) > 0
        fillv = fill_lowres(bgr, hole)
        # ---- 5. grain + inward feather; outside the hole: untouched
        rng = np.random.default_rng(sum(map(ord, prod + fm)))
        gn, tgt = grain(hole, bgr, rng)
        dist = cv2.distanceTransform(hole.astype(np.uint8), cv2.DIST_L2, 5)
        a = np.clip(dist / 12.0, 0, 1)
        a = (a * a * (3 - 2 * a))[..., None]
        out = bgr * (1 - a) + (fillv + gn) * a
        out = np.clip(np.round(out), 0, 255).astype(np.uint8)
        out[~hole] = src[~hole]
        cv2.imwrite(os.path.join(OUT, 'plate_%s_%s.png' % (prod, fm)), out)
        vis = bgr.copy()
        vis[hole] = vis[hole] * 0.4 + np.array([255, 255, 0], np.float32) * 0.6
        vis[keep > 0] = vis[keep > 0] * 0.5 + np.array([0, 255, 0], np.float32) * 0.5
        cv2.imwrite(os.path.join(OUT, 'mask_%s_%s.jpg' % (prod, fm)), cv2.resize(vis, (W // 3, H // 3)))
        print(prod, fm, 'pack', (round(x0 / W, 3), round(y0 / H, 3), round(x1 / W, 3), round(y1 / H, 3)),
              'grain', np.round(tgt, 2), '%.1fs' % (time.time() - t0), flush=True)
