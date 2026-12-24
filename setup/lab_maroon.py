# "From leaf to lab" in the banner's maroon (23 Dec 2026): a stopgap until the Blender pairs (setup/lab_films) are packed.
# Reads the four frame bundles of the old section, moves their orange-red set to the banner's oxblood, and writes one short film
# per pair (played once, on scroll) and its first frame.      python setup/lab_maroon.py [sheet]
# Out: website_source/vid/lab1_f.mp4 ... lab4_f.mp4 (1920x1080), theme/assets/lab_p1.webp ... lab_p4.webp
import io, json, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FF = Path(sys.executable).parent / 'Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe'
IDX = json.loads((ROOT / 'website_source/seq/labs.json').read_text())


def frames(c):
    d = (ROOT / f'website_source/seq/lab{c}.hd.webp').read_bytes(); out, i = [], 0
    while d[i:i + 4] == b'RIFF':
        n = struct.unpack('<I', d[i + 4:i + 8])[0] + 8; n += n & 1
        out.append(d[i:i + n]); i += n
    order = IDX[f'lab{c}']['order']; by = dict(zip(order, out))
    return [by[k] for k in range(len(order))]


def lut():
    """17-point colour cube: only strongly orange-red colours move, to the banner wall's hue, saturation and depth."""
    n = 33; g = np.linspace(0, 1, n); r, gg, b = np.meshgrid(g, g, g, indexing='ij'); c = np.stack([r, gg, b], -1)
    mx, mn = c.max(-1), c.min(-1); ch = mx - mn; sat = ch / np.maximum(mx, 1e-6)
    hue = np.where(mx == r, ((gg - b) / np.maximum(ch, 1e-6)), 9.) * 60           # degrees; 9 = not a red
    red = np.clip((sat - .62) / .16, 0, 1) * np.clip((21 - hue) / 9, 0, 1) * np.clip((hue + 25) / 8, 0, 1)
    red = red * red * (3 - 2 * red)
    y = mx ** 1.0
    lum = np.interp(y, [0, .25, .5, .7, .85, 1], [0, .17, .35, .47, .60, .80])   # the set goes about half a stop down
    wall = np.stack([lum, lum * .375, lum * .345], -1)
    spec = np.clip((mn - .22) / .4, 0, 1)[..., None]                              # highlights keep some of their own light
    wall = wall * (1 - spec) + c * spec
    warm = np.clip((sat - .35) / .3, 0, 1) * np.clip((44 - hue) / 12, 0, 1) * np.clip(hue / 6, 0, 1)   # wood and window light: a little less orange
    m = c.mean(-1, keepdims=True); rest = c + (m - c) * (.18 * warm)[..., None]
    rest = rest * (1 - .10 * warm)[..., None]
    return rest * (1 - red[..., None]) + wall * red[..., None]


CUBE = lut()


def grade(a):
    x = a.astype(np.float32) / 255 * (CUBE.shape[0] - 1); i = np.minimum(x.astype(int), CUBE.shape[0] - 2); f = x - i
    out = 0
    for dr in (0, 1):
        for dg in (0, 1):
            for db in (0, 1):
                w = (f[..., 0] if dr else 1 - f[..., 0]) * (f[..., 1] if dg else 1 - f[..., 1]) * (f[..., 2] if db else 1 - f[..., 2])
                out = out + CUBE[i[..., 0] + dr, i[..., 1] + dg, i[..., 2] + db] * w[..., None]
    return np.clip(out * 255 + .5, 0, 255).astype(np.uint8)


def one(b, size=None):
    im = Image.open(io.BytesIO(b)).convert('RGB')
    if size:
        im = im.resize(size, Image.LANCZOS)
    return np.asarray(im)


if __name__ == '__main__':
    if sys.argv[1:2] == ['sheet']:
        sh = Image.new('RGB', (4 * 480, 4 * 270))
        for c in range(4):
            fr = frames(c + 1)
            for k, f in enumerate((0, 77)):
                a = one(fr[f], (480, 270)); sh.paste(Image.fromarray(a), (c * 480, k * 540)); sh.paste(Image.fromarray(grade(a)), (c * 480, k * 540 + 270))
        sh.save(sys.argv[2], quality=88); sys.exit()
    for c in map(int, sys.argv[1:] or '1234'):
        fr = frames(c); w, h = Image.open(io.BytesIO(fr[0])).size
        p = subprocess.Popen([str(FF), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '30', '-i', '-', '-vf',
                              'scale=1920:1080:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-threads', '3',
                              '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-an', str(ROOT / f'website_source/vid/lab{c}_f.mp4')], stdin=subprocess.PIPE)
        with ThreadPoolExecutor(3) as pool:
            for k, a in enumerate(pool.map(lambda b: grade(one(b)), fr)):
                if k == 0:
                    Image.fromarray(a).resize((1600, 900), Image.LANCZOS).save(ROOT / f'theme/assets/lab_p{c}.webp', quality=80, method=6)
                p.stdin.write(a.tobytes())
        p.stdin.close(); assert p.wait() == 0; print('lab', c, len(fr), (w, h))
