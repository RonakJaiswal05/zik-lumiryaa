# Builds the homepage opening film "opening6" (23 Dec 2026): opening5 with her room in one colour throughout, because the
# charcoal wall behind the hole turned maroon in the middle of the tear (setup/tear_wall.py). Otherwise as opening5 (22 Dec 2026): the 18 Dec banner film up to her held look through the
# torn hole, then the re-rendered tail where she tears the paper away, it shreds into pieces that fall out of frame,
# and she walks back into the room and stands (keyframe B).
#   python setup/build_opening6.py
# In:  banner_brief/video/banner_1080p.mp4 (8 s, 24 fps; frames 36-117 are used)
#      banner_brief/video/shred_1080p.mp4 (4 s, 24 fps; Seedance 2.5 job 47a5f520, started from frame 118 of the above)
# Out: website_source/seq/opening6.frames.webp + .m.frames.webp (1920 and 1280 wide), website_source/seq/opening6.json,
#      setup/media_wrapped/opening6.frames.lfr + opening6.m.frames.lfr (the same bytes behind the 16-byte LUMIRYAA header).
# The tail's first frame is a little softer and pinker than frame 118, so the last 12 frames before the join dissolve
# into it while she holds still; a straight cut showed as a pop.
import io, json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
VID = ROOT / 'banner_brief' / 'video'
SEQ = ROOT / 'website_source' / 'seq'
WRAP = ROOT / 'setup' / 'media_wrapped'
from tear_wall import regrade
HDR = b'LUMIRYAA-FRAMES1'
FIRST, JOIN, DISSOLVE = 36, 118, 12


def frames(p):
    c = cv2.VideoCapture(str(p)); out = []
    while True:
        ok, f = c.read()
        if not ok:
            break
        out.append(f)
    return out


def compose():
    """The finished frames and the index of the peek (setup/build_banner_video.py uses this too)."""
    base, tail = frames(VID / 'banner_1080p.mp4'), frames(VID / 'shred_1080p.mp4')
    assert len(base) >= JOIN and len(tail) >= 90, (len(base), len(tail))
    assert base[0].shape[:2] == (1080, 1920) and tail[0].shape[:2] == (1080, 1920)
    hold = [float(np.abs(base[i].astype(np.int16) - base[i - 1].astype(np.int16)).mean()) for i in range(JOIN - DISSOLVE, JOIN)]
    assert max(hold) < 1.5, f'frames before the join are not a still hold: {hold}'

    graded = regrade(base[FIRST:JOIN], tail, str(VID / 'mattes'))
    film, tail = graded[:JOIN - FIRST], graded[JOIN - FIRST:]
    t0 = tail[0].astype(np.float32)
    for j in range(DISSOLVE):
        x = (j + 1) / (DISSOLVE + 1); a = x * x * (3 - 2 * x)
        k = len(film) - DISSOLVE + j
        film[k] = np.clip(film[k].astype(np.float32) * (1 - a) + t0 * a + 0.5, 0, 255).astype(np.uint8)
    peek = len(film)
    film += tail
    return film, peek


def main():
    film, peek = compose()
    n = len(film); start, end = 2, n - 1

    order = [0, start, peek, end]
    for step in (16, 8, 4, 2, 1):
        for i in range(0, n, step):
            if i not in order:
                order.append(i)
    assert sorted(order) == list(range(n))

    def bundle(width, quality, method):
        def one(f):
            im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
            if width != 1920:
                im = im.resize((width, width * 9 // 16), Image.LANCZOS)
            b = io.BytesIO(); im.save(b, 'WEBP', quality=quality, method=method); return b.getvalue()
        with ThreadPoolExecutor(4) as pool:
            enc = list(pool.map(one, film))
        blob = bytearray(); off = []
        for i in order:
            off.append(len(blob) + 16); blob += enc[i]
        off.append(len(blob) + 16)
        return bytes(blob), off

    desk, off = bundle(1920, 80, 4)
    mob, moff = bundle(1280, 78, 6)
    for name, blob in (('opening6.frames', desk), ('opening6.m.frames', mob)):
        (SEQ / (name + '.webp')).write_bytes(blob)
        (WRAP / (name + '.lfr')).write_bytes(HDR + blob)
    idx = {'n': n, 'order': order, 'off': off, 'peek': peek, 'start': start, 'poster': 'img/poster_open4.webp', 'moff': moff}
    (SEQ / 'opening6.json').write_text(json.dumps(idx, separators=(',', ':')), encoding='utf-8')

    # check every slice of both bundles decodes at its size and sits where the index says
    for name, offs, size in (('opening6.frames', off, (1920, 1080)), ('opening6.m.frames', moff, (1280, 720))):
        lfr = (WRAP / (name + '.lfr')).read_bytes(); assert lfr[:16] == HDR
        for k in range(n):
            sl = lfr[offs[k]:offs[k + 1]]
            assert sl[:4] == b'RIFF' and Image.open(io.BytesIO(sl)).size == size, (name, k)
    print(f'frames {n} (peek {peek}, end {end}); desktop {len(desk) / 1e6:.2f} MB, phone {len(mob) / 1e6:.2f} MB; all slices decode')


if __name__ == '__main__':
    main()
