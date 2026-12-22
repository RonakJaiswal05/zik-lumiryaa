"""Lay the rendered pack (+ its shadow, RGBA from film.py) onto the approved Codex background plate,
fill in the mirrored sway frames, and encode the site videos.

  python comp.py frame <render.png> <plate.png> <out.png>
  python comp.py film  <frames_dir> <plate.png> <out.mp4> [N=200] [crf=16]

The sway passes every angle twice: frame f equals frame mirror(f), so only 101 frames are rendered.
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image


def mirror_of(f, n):
    if f <= n // 4 or f >= 3 * n // 4:
        return f
    return (n // 2 - f) % n


def lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


_plates = {}


def composite(render_png, plate_png, seed=0):
    if plate_png not in _plates:
        _plates[plate_png] = lin(np.asarray(Image.open(plate_png).convert('RGB')).astype(np.float32) / 255)
    plate = _plates[plate_png]
    im = Image.open(render_png).convert('RGBA')
    if im.size != (plate.shape[1], plate.shape[0]):
        im = im.resize((plate.shape[1], plate.shape[0]), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    rgb, al = lin(a[..., :3]), a[..., 3:4]
    out = rgb * al + plate * (1 - al)                  # straight alpha over, in linear light
    out = srgb(out) * 255
    rng = np.random.default_rng(seed)                  # fine grain, so the gradients never band
    out = out + rng.normal(0, 1.6, out.shape)
    return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), 'RGB')


def ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return 'ffmpeg'


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'frame':
        composite(sys.argv[2], sys.argv[3]).save(sys.argv[4])
    elif mode == 'film':
        src, plate, out = sys.argv[2], sys.argv[3], sys.argv[4]
        n = int(sys.argv[5]) if len(sys.argv) > 5 else 200
        crf = sys.argv[6] if len(sys.argv) > 6 else '16'
        tmp = out + '_frames'
        os.makedirs(tmp, exist_ok=True)
        done = {}
        for f in range(n):
            m = mirror_of(f, n)
            if m not in done:
                p = os.path.join(src, 'f_%04d.png' % m)
                if not os.path.exists(p):
                    sys.exit('missing frame %s' % p)
                done[m] = composite(p, plate, seed=m)
            done[m].save(os.path.join(tmp, 'c_%04d.png' % f))
        subprocess.run([ffmpeg(), '-y', '-loglevel', 'error', '-framerate', '25', '-i', os.path.join(tmp, 'c_%04d.png'),
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                        out], check=True)
        print('ENCODED', out, os.path.getsize(out))
