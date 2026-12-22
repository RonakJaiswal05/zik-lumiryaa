"""Encode 25 frames of a plate (+ fresh per-frame grain, as comp.py does) to 8-bit H.264 yuv420p crf 17,
decode, contrast-stretch, and put source vs decoded side by side."""
import os, subprocess, sys, numpy as np, imageio_ffmpeg
from PIL import Image, ImageDraw
FF = imageio_ffmpeg.get_ffmpeg_exe()
C = 'out/check/video/'
os.makedirs(C, exist_ok=True)
def run(name, plate, sigma, render=None):
    d = C + name + '/'; os.makedirs(d, exist_ok=True)
    if render:
        sys.path.insert(0, r'C:/Users/HP/OneDrive/Desktop/ZIK/lumiryaa/setup/nightcream_film')
        from comp import composite
    base = np.asarray(Image.open(plate).convert('RGB')).astype(np.float32)
    for f in range(25):
        if render:
            im = np.asarray(composite(render, plate, seed=f)).astype(np.float32) if sigma > 0 else None
        else:
            rng = np.random.default_rng(f)
            im = base + rng.normal(0, sigma, base.shape)
        Image.fromarray(np.clip(im + 0.5, 0, 255).astype(np.uint8)).save(d + 'c_%04d.png' % f)
    mp4 = C + name + '.mp4'
    subprocess.run([FF, '-y', '-loglevel', 'error', '-framerate', '25', '-i', d + 'c_%04d.png', '-c:v', 'libx264',
                    '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', mp4], check=True)
    subprocess.run([FF, '-y', '-loglevel', 'error', '-i', mp4, '-vf', 'select=eq(n\\,12)', '-vframes', '1', C + name + '_dec12.png'], check=True)
    src = np.asarray(Image.open(d + 'c_0012.png')).astype(np.float32)
    dec = np.asarray(Image.open(C + name + '_dec12.png').convert('RGB')).astype(np.float32)
    print('%-22s %8d bytes  mean|err| %.2f  dec R range %d..%d' % (name, os.path.getsize(mp4), np.abs(dec - src).mean(), dec[..., 0].min(), dec[..., 0].max()))
    return src, dec
def strip(a, gain_lo, gain_hi):   # strong stretch: show shadows 0..gain_hi codes of luma
    y = a @ np.array([.299, .587, .114], np.float32)
    return np.clip((y - gain_lo) / (gain_hi - gain_lo) * 255, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    old = 'kit/assets/plates_banner/'; new = 'out/plates_banner/'
    tests = [('new_serum_phone_s08', new + 'plate_serum_phone.png', .8), ('new_night_desk_s00', new + 'plate_night_desk.png', 0),
             ('old_serum_phone_s08', old + 'plate_serum_phone.png', .8)]
    rows = []
    for n, p, s in tests:
        src, dec = run(n, p, s)
        lo, hi = np.percentile(src @ np.array([.299, .587, .114]), [0.5, 99.5])
        rows.append((n, strip(src, lo, hi), strip(dec, lo, hi)))
    # sheet: per test, source | decoded at 1/2 scale, extreme stretch
    th = []
    for n, s, d in rows:
        a, b = Image.fromarray(s), Image.fromarray(d)
        k = 2 if a.width > a.height else 2
        a = a.resize((a.width // k, a.height // k), Image.NEAREST); b = b.resize(a.size, Image.NEAREST)
        th.append((n, a, b))
    W = max(a.width * 2 + 30 for _, a, _ in th); H = sum(a.height + 30 for _, a, _ in th)
    for grp, sel in [('desk', [t for t in th if 'desk' in t[0]]), ('phone', [t for t in th if 'phone' in t[0]])]:
        W = sum(a.width * 2 + 30 for _, a, _ in sel); H = max(a.height for _, a, _ in sel) + 30
        S = Image.new('L', (W, H), 255); dr = ImageDraw.Draw(S); x = 0
        for n, a, b in sel:
            dr.text((x + 4, 4), n + ' src | x264', fill=0); S.paste(a, (x, 24)); S.paste(b, (x + a.width + 4, 24)); x += a.width * 2 + 30
        S.save(C + 'sheet_video_%s.png' % grp)
    # 1:1 crops of decoded, darkest area near the floor line / corners, very strong stretch
    print('done')
