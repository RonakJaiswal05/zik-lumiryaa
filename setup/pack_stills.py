# The product scenes on the homepage (23 Dec 2026).
#   python setup/pack_stills.py
# Until a product's own film arrives from the home PC, its scene is a still: the real pack (theme/assets/pp_*.webp) standing in the
# painted maroon room (setup/nightcream_film/assets/plates_banner). The page adds the light and the zoom, as it does over a film.
# Out: theme/assets/wr_<key>.webp (1920 x 1080) and wr_<key>_m.webp (the middle 1080 x 1080, what a phone shows).
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
import imageio_ffmpeg
ROOT = Path(__file__).resolve().parent.parent
A = ROOT / 'theme' / 'assets'; PL = ROOT / 'setup' / 'nightcream_film' / 'assets' / 'plates_banner'
FLOOR, CX = 905, 960

def save(im, k):
    im.save(A / f'wr_{k}.webp', quality=84, method=6)
    im.crop((420, 0, 1500, 1080)).save(A / f'wr_{k}_m.webp', quality=82, method=6)

def scene(k, pack, H):
    bg = Image.open(PL / f'plate_{k}_desk.png').convert('RGB')
    p = Image.open(A / f'{pack}.webp').convert('RGBA'); p = p.crop(p.getbbox())
    p = p.resize((round(p.width * H / p.height), H), Image.LANCZOS)
    a = np.asarray(p).astype(np.float32); x = np.linspace(0, 1, p.width)[None, :]
    # the light of the room: from the left, falling off to the right, and towards the crimson of the jar's lid
    fall = 1.10 - 0.42 * np.clip((x - 0.30) / 0.70, 0, 1) ** 1.5 - 0.20 * np.clip((0.14 - x) / 0.14, 0, 1)
    y = np.linspace(0, 1, p.height)[:, None]; fall = fall * (1.03 - 0.13 * y)
    rgb = a[..., :3] * fall[..., None]
    sat = (a[..., 0] - a[..., 1:3].max(-1)) > 60
    rgb[..., 1] = np.where(sat, rgb[..., 1] * 0.72, rgb[..., 1]); rgb[..., 2] = np.where(sat, rgb[..., 2] * 0.98 + 6, rgb[..., 2])
    p = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a[..., 3]]).astype(np.uint8), 'RGBA')
    L, T = CX - p.width // 2, FLOOR - H
    # its shadow: a tight dark line where it stands, then a soft pool thrown to the right
    sh = np.zeros((1080, 1920), np.float32); yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); w = p.width / 2
    for cx, cy, rx, ry, k2 in ((CX, FLOOR - 2, w * 0.98, 7, .95), (CX + w * .25, FLOOR + 4, w * 1.35, 20, .62), (CX + w * 1.1, FLOOR + 4, w * 2.3, 34, .42)):
        sh = np.maximum(sh, k2 * np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) * 1.6))
    b = np.asarray(bg).astype(np.float32) * (1 - sh[..., None])
    # light on the wall behind it
    glow = np.exp(-(((xx - CX) / 520) ** 2 + ((yy - 470) / 400) ** 2)); b += glow[..., None] * np.array([34, 13, 12], np.float32)
    im = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)); im.paste(p, (L, T), p)
    return im

save(scene('cleanser', 'pp_cleanser', 700), 'cleanser')
save(scene('serum', 'pp_serum', 700), 'serum')
save(scene('spf', 'pp_sunscreen', 700), 'spf')
# the night cream has its film: its first frame is the still
film = ROOT / 'setup' / 'nightcream_film' / 'out' / 'site' / 'lumiryaa_night_desk_banner.mp4'
tmp = ROOT / 'setup' / 'banner_out' / 'night0.png'
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', '-i', str(film), '-frames:v', '1', '-vf', 'scale=in_color_matrix=bt709', str(tmp)], check=True)
save(Image.open(tmp).convert('RGB'), 'night')
# Skin, up close: the room's colour is baked in where the picture is black, so the browser no longer blends it while it moves
for n in (1, 2, 3):
    a = np.asarray(Image.open(A / f'skin_{n}.webp').convert('RGB'))
    Image.fromarray(np.maximum(a, np.array([58, 20, 17], np.uint8))).save(A / f'skin_{n}r.webp', quality=84, method=6)
print({p.name: p.stat().st_size // 1024 for p in sorted(A.glob('wr_*')) + sorted(A.glob('skin_*r.webp'))})
