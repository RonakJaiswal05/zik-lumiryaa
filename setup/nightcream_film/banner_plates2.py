"""Give the banner-toned product plates the banner wall's painted, mottled canvas texture.

  python banner_plates2.py <banner_frame.png> <plates_in_dir> <plates_out_dir> [--phone-scale 1.5] [--seed 7]

plates_in_dir: the banner-graded plates (plate_<product>_<desk|phone>.png from banner_tone.py) or the
scarlet studio plates (they are graded with banner_tone first when they look scarlet, i.e. bright).

How:
  * texture source = the banner wall without the model: the right 40% of the frame, cropped BEFORE any
    filtering so nothing of the model can leak in. Log-luminance (linear light) band-pass
    (blur 3.5 px minus blur 140 px; the low end is cut at 3.5 px because the banner frame carries
    8/16 px codec blocking that must not be copied) = the blotches, relative to brightness (multiplicative).
  * synthesis = random patches (400 px, random flips) laid on a jittered half-overlap grid with Hann
    windows, blended variance-preserving (sum w*p / sqrt(sum w^2)), so no seams and no repeats;
    rescaled to the source's measured std. Phone plates get the pattern scaled by --phone-scale
    (the banner is cover-cropped on a portrait screen, so its blotches look bigger there).
  * wall/floor line found per plate (strongest dark->light step of the side columns); the floor gets
    only 22% of the blotch amplitude, squashed 3x vertically (grazing angle), with a 120 px soft
    transition. Fine grain everywhere (measured from the banner).
  * phone plates: the egg-shaped glow is relaxed into a soft pool (mask-normalised wide blur of the
    wall's log-luminance, contrast restored to the original peak).
  * each plate keeps its light shape and its mean linear colour; written 8-bit with TPDF dither.
"""
import argparse
import os

import cv2
import numpy as np
from PIL import Image


def lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def load_lin(p):
    return lin(np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255).astype(np.float32)


def lum(a):
    return 0.6 * a[..., 0] + 0.3 * a[..., 1] + 0.1 * a[..., 2]


def gblur(x, s, sy=None):
    return cv2.GaussianBlur(x, (0, 0), sigmaX=s, sigmaY=sy or s, borderType=cv2.BORDER_REFLECT)


def banner_texture(banner_png):
    b = load_lin(banner_png)
    H, W = b.shape[:2]
    crop = b[int(.02 * H):int(.98 * H), int(.605 * W):int(.995 * W)]   # right ~40%: wall only
    lg = np.log(np.maximum(lum(crop), 1e-4)).astype(np.float32)
    band = gblur(lg, 3.5) - gblur(lg, 140)          # 3.5 px low end removes the banner's 8/16 px codec blocks
    grain = lg - gblur(lg, 1.5)
    m = 60                                                              # drop reflect-padded borders
    band = band[m:-m, m:-m]
    return band - band.mean(), float(band.std()), float(grain[m:-m, m:-m].std())


def synth(src, h, w, rng, P=400):
    """Variance-preserving random-patch synthesis of a stationary zero-mean field."""
    sh, sw = src.shape
    P = min(P, sh, sw)
    win = np.outer(np.hanning(P), np.hanning(P)).astype(np.float32) + 1e-3
    acc = np.zeros((h + 5 * P, w + 5 * P), np.float32)
    wsq = np.zeros_like(acc)
    step = P // 2
    oy = rng.integers(0, step)
    ox = rng.integers(0, step)
    for y in range(-oy - step, h + step, step):
        for x in range(-ox - step, w + step, step):
            jy, jx = rng.integers(-step // 4, step // 4 + 1, 2)
            yy, xx = y + jy + 2 * P, x + jx + 2 * P
            sy, sx = rng.integers(0, sh - P + 1), rng.integers(0, sw - P + 1)
            p = src[sy:sy + P, sx:sx + P]
            if rng.random() < .5:
                p = p[:, ::-1]
            if rng.random() < .5:
                p = p[::-1, :]
            p = p - p.mean()
            acc[yy:yy + P, xx:xx + P] += win * p
            wsq[yy:yy + P, xx:xx + P] += win * win
    out = (acc / np.sqrt(np.maximum(wsq, 1e-6)))[2 * P:2 * P + h, 2 * P:2 * P + w]
    return out


def floor_line(L):
    H, W = L.shape
    lg = np.log(np.maximum(L, 1e-5))
    side = np.concatenate([lg[:, int(.04 * W):int(.3 * W)], lg[:, int(.7 * W):int(.96 * W)]], 1).mean(1)
    side = cv2.GaussianBlur(side.reshape(-1, 1).astype(np.float32), (0, 0), 12).ravel()
    d = np.gradient(side)
    lo, hi = int(.25 * H), int(.92 * H)
    return lo + int(np.argmax(d[lo:hi]))


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def soften_glow(a, y_line):
    """Relax an egg-shaped glow on the wall into a soft pool (phone plates)."""
    H, W = a.shape[:2]
    L = np.maximum(lum(a), 1e-5)
    lg = np.log(L).astype(np.float32)
    yy = np.arange(H, dtype=np.float32)[:, None] * np.ones((1, W), np.float32)
    M = (1 - smoothstep(y_line - 30, y_line + 30, yy)).astype(np.float32)      # wall
    sx, sy = 0.10 * W, 0.075 * H
    bl = gblur(lg * M, sx, sy) / np.maximum(gblur(M, sx, sy), 1e-4)
    wall = M > .5
    ref = np.median(lg[wall])
    k = (np.percentile(lg[wall], 99.7) - ref) / max(np.percentile(bl[wall], 99.7) - ref, 1e-4)
    k = float(np.clip(k, 1, 1.6))
    new = ref + (bl - ref) * k
    new = np.minimum(new, lg.max())
    Mt = (1 - smoothstep(y_line - 120, y_line - 10, yy)).astype(np.float32)     # leave the floor line alone
    out_lg = lg * (1 - Mt) + new * Mt
    return a * np.exp(out_lg - lg)[..., None]


def make_plate(a, band, band_std, grain_std, rng, scale=1.0, glow_fix=False):
    H, W = a.shape[:2]
    y_line = floor_line(lum(a))
    if glow_fix:
        a = soften_glow(a, y_line)
    hs, ws = int(np.ceil(H / scale)), int(np.ceil(W / scale))
    wall_t = synth(band, hs, ws, rng)
    floor_t = synth(band, int(np.ceil(hs / 3)) + 2, ws, rng)
    wall_t *= band_std / wall_t.std()
    floor_t *= band_std / floor_t.std()
    if scale != 1.0:
        wall_t = cv2.resize(wall_t, (W, H), interpolation=cv2.INTER_CUBIC)
    floor_t = cv2.resize(floor_t, (W, H), interpolation=cv2.INTER_CUBIC)       # 3x squash (grazing angle)
    wall_t, floor_t = wall_t[:H, :W], floor_t[:H, :W]
    yy = np.arange(H, dtype=np.float32)[:, None]
    wf = 1 - smoothstep(y_line - 40, y_line + 80, yy)                              # 1 = wall, 0 = floor
    tex = wf * wall_t + (1 - wf) * 0.22 * floor_t
    g = rng.normal(0, 1, (H, W)).astype(np.float32)
    g = gblur(g, 0.6)
    g *= grain_std / g.std()
    tex = tex + g
    out = a * np.exp(tex)[..., None]
    out *= (a.reshape(-1, 3).mean(0) / out.reshape(-1, 3).mean(0))[None, None, :]   # keep mean colour
    return out, y_line


def save8(a, path, rng):
    s = srgb(a) * 255
    s = s + rng.random(s.shape) - rng.random(s.shape)                                # TPDF dither
    Image.fromarray(np.clip(np.floor(s + 0.5), 0, 255).astype(np.uint8), 'RGB').save(path)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('banner')
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--phone-scale', type=float, default=1.5)
    ap.add_argument('--seed', type=int, default=7)
    args = ap.parse_args()
    os.makedirs(args.dst, exist_ok=True)
    band, bstd, gstd = banner_texture(args.banner)
    print('banner wall: blotch std %.4f (log), grain std %.4f (log)' % (bstd, gstd))
    tone = None
    for i, f in enumerate(sorted(os.listdir(args.src))):
        if not (f.startswith('plate_') and f.endswith('.png')):
            continue
        a = load_lin(os.path.join(args.src, f))
        if lum(a).mean() > 0.08:                                                     # scarlet studio plate: grade first
            import sys
            sys.path.insert(0, r'C:/Users/HP/OneDrive/Desktop/ZIK/lumiryaa/setup/nightcream_film')
            from banner_tone import banner_tone, grade
            tone = tone or banner_tone(args.banner)
            tmp = os.path.join(args.dst, '_graded_' + f)
            grade(os.path.join(args.src, f), *tone).save(tmp)
            a = load_lin(tmp)
            os.remove(tmp)
        phone = '_phone' in f
        rng = np.random.default_rng(args.seed + i)
        out, yl = make_plate(a, band, bstd, gstd, rng, scale=args.phone_scale if phone else 1.0, glow_fix=phone)
        save8(out, os.path.join(args.dst, f), rng)
        print('%-24s floor line y=%d' % (f, yl))
