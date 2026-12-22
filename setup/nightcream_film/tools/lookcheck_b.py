"""Render one product still with the kit in --kit, lay it on its Codex plate, and build a side-by-side
sheet against the approved Codex frame (full frame + 2x crop of the pack), plus pack colour numbers.

python lookcheck.py --kit DIR --product night|cleanser|serum|spf --framing desk|phone [--scale 40]
                    [--quality draft] [--tag t1] [--plates DIR] [--frame 0|50]
Writes DIR/../checks/<product>_<framing>_<tag>.jpg and prints its path. Blender runs on the CPU.
"""
import argparse, os, subprocess, sys, time
import numpy as np
from PIL import Image
ap = argparse.ArgumentParser()
ap.add_argument('--kit', required=True); ap.add_argument('--product', required=True)
ap.add_argument('--framing', default='desk'); ap.add_argument('--scale', default='40')
ap.add_argument('--quality', default='draft'); ap.add_argument('--tag', default='t')
ap.add_argument('--plates', default=None)
ap.add_argument('--frame', default='0')
a = ap.parse_args()
kit = os.path.abspath(a.kit)
if a.plates is None:
    a.plates = os.path.join(kit, 'assets', 'plates_banner')
B = r'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
env = dict(os.environ, NC_DEVICE='CPU', NC_SCALE=a.scale)
mode = 'still' if a.frame == '0' else 'test'
t = time.time()
r = subprocess.run([B, '-b', '--factory-startup', '-P', os.path.join(kit, 'film.py'), '--', kit, mode, a.product, a.framing, a.quality],
                   env=env, capture_output=True, text=True)
log = [l for l in (r.stdout + r.stderr).splitlines() if any(k in l for k in ('FRAMING', 'FRAME ', 'Error', 'Traceback', 'line '))]
print('\n'.join(log)); print('render+build %.0fs' % (time.time() - t))
fr = 'f_0000.png' if a.frame == '0' else 'f_0050.png'
src = os.path.join(kit, 'out', 'check', a.product, a.framing, fr)
if not os.path.exists(src):
    sys.exit('no render: ' + src)
sys.path.insert(0, kit)
from comp import composite
comp = composite(src, os.path.join(a.plates, 'plate_%s_%s.png' % (a.product, a.framing)))
cx = {'cleanser': '1_cleanse', 'serum': '2_treat', 'spf': '3_protect', 'night': '4_repair'}[a.product]
codex = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'refs', 'codex', '%s_%s.png' % (a.framing, cx))).convert('RGB')
W, H = codex.size
os.makedirs(os.path.join(os.path.dirname(kit), 'checks'), exist_ok=True)
outp = os.path.join(os.path.dirname(kit), 'checks', '%s_%s_%s.jpg' % (a.product, a.framing, a.tag))
comp.save(outp.replace('.jpg', '_comp.png'))
# full frames side by side (each 960 wide for desk, 540 for phone) + 2x crops of the pack box
fw = 960 if a.framing == 'desk' else 540
f1 = comp.resize((fw, int(fw * H / W)), Image.LANCZOS); f2 = codex.resize((fw, int(fw * H / W)), Image.LANCZOS)
if a.framing == 'desk':
    box = (int(0.30 * W), int(0.08 * H), int(0.70 * W), int(0.98 * H))
else:
    box = (int(0.15 * W), int(0.10 * H), int(0.85 * W), int(0.58 * H))
c1 = comp.crop(box); c2 = codex.crop(box)
ch = f1.height
c1 = c1.resize((int(ch * c1.width / c1.height), ch), Image.LANCZOS); c2 = c2.resize(c1.size, Image.LANCZOS)
ban = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'banner_bypos_f178.png')).convert('RGB')
if a.framing == 'phone':
    bw = int(ban.height * 9 / 16); ban = ban.crop(((ban.width - bw) // 2, 0, (ban.width + bw) // 2, ban.height))
f2 = ban.resize(f1.size, Image.LANCZOS)   # bottom-left: the banner's last frame (the room to match)
sheet = Image.new('RGB', (f1.width + c1.width + 8, 2 * ch + 8), (25, 25, 25))
sheet.paste(f1, (0, 0)); sheet.paste(c1, (f1.width + 8, 0)); sheet.paste(f2, (0, ch + 8)); sheet.paste(c2, (f1.width + 8, ch + 8))
sheet.save(outp, quality=90)
print('SHEET top: ours on the banner-tone plate (full, pack crop); bottom: the banner last frame (full), Codex pack crop', outp)
