# The room behind the paper, one colour from the first peek to the last frame (23 Dec 2026).
# The two clips of the opening film were made with different walls: charcoal behind the torn hole, then maroon from the
# moment the paper flies off, a visible cut in the middle of the tear. This moves only the wall to the later maroon.
# She is protected by a cut-out of every frame (banner_brief/video/mattes/NNN.png, 960 x 540, made with the open
# isnet-general-use model); paper edges mix by how much wall shows through them.
import cv2
import numpy as np

TARGET = np.array([79., 34.5, 34.])     # RGB of the wall beside her once it has settled (tail frame 48)
CHARCOAL = np.array([38., 33., 27.])    # the same wall before the change, in the second clip
DARK = np.array([28., 24., 18.])        # and in the first clip, where the paper shades it
TARGET_1 = np.array([58., 25., 23.])    # what the shaded wall becomes
LUM = np.array([.299, .587, .114], np.float32)


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bare_wall(ys, sat, yw, ws, r):
    """Broad smooth patches of the wall's own tone that the cut-out took for her: seen through a small hole it often does.
    r is the smallest patch radius that counts, wide enough to leave her brows, eyes and the sheen on her hair alone."""
    like = ((ys > yw * .5) & (ys < yw * 1.45) & (sat < max(ws + .10, .46))).astype(np.uint8)
    h = cv2.resize(like, None, fx=.5, fy=.5, interpolation=cv2.INTER_NEAREST); k = max(2, r // 2)
    disc = lambda q: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * q + 1, 2 * q + 1))
    seed = cv2.morphologyEx(h, cv2.MORPH_OPEN, disc(k))
    for _ in range(k):                                               # grow back into the corners, inside the same tone only
        seed = cv2.dilate(seed, disc(1)) & h
    seed = cv2.morphologyEx(cv2.copyMakeBorder(seed, 9, 9, 9, 9, cv2.BORDER_REPLICATE), cv2.MORPH_CLOSE, disc(6))[9:-9, 9:-9]   # no specks left inside
    return cv2.GaussianBlur(cv2.resize(seed.astype(np.float32), (ys.shape[1], ys.shape[0])), (0, 0), 1.6)


def grade(bgr, wall, matte, r=12, target=TARGET, crown=None):
    """bgr: a full-HD frame; wall: its wall's RGB; matte: 0 to 1 cut-out of her (it may include bits of paper);
    r: see bare_wall (while she is behind the hole; 0 once the paper is off, when the cut-out is right by itself)."""
    f = bgr.astype(np.float32)[..., ::-1]
    y = f @ LUM; yw = float(wall @ LUM)
    s = cv2.GaussianBlur(f, (0, 0), 1.2); ys = s @ LUM; mx = s.max(-1); sat = (mx - s.min(-1)) / np.maximum(mx, 1)
    ws = (wall.max() - wall.min()) / wall.max()
    her = cv2.resize(matte.astype(np.float32), (f.shape[1], f.shape[0]), interpolation=cv2.INTER_CUBIC)
    her = smooth(cv2.GaussianBlur(her, (0, 0), 1.5), .25, .75)
    if r:
        bare = bare_wall(ys, sat, yw, ws, r)
        if crown:                                                    # the sheen on her crown is wall-coloured: only broad patches count there
            x0, y0, x1, y1 = crown
            bare[y0:y1, x0:x1] = 0
            bare = np.maximum(bare, bare_wall(ys, sat, yw, ws, 44))
        her = her * (1 - bare)
    skin = smooth(sat, max(ws + .10, .46), max(ws + .26, .60)) * smooth(mx, 34, 60)      # fingers the cut-out missed
    her = np.maximum(her, cv2.GaussianBlur(skin, (0, 0), 1.5))
    paper = np.clip((ys - yw * 1.5) / (205 - yw * 1.5), 0, 1)        # how much of the pixel is paper in front of the wall
    dim = np.clip(ys / yw, 0, 1.15)                                  # the dim side of the room stays dim
    k = ((1 - paper) ** 3.2 * dim * (1 - her))[..., None]
    return np.clip((f + (target - wall).astype(np.float32) * k)[..., ::-1] + .5, 0, 255).astype(np.uint8)


def wall_of(frame):
    """The wall's colour beside her in a frame of the second clip."""
    return np.median(frame[500:900, 1500:1860].reshape(-1, 3)[:, ::-1], 0).astype(float)


def regrade(base, tail, mattes, only=None):
    """Both clips with the maroon wall throughout. base: the first clip's frames up to the join; mattes: folder of NNN.png,
    numbered from the first of them. She is masked frame by frame; frame 40 of the second clip is held to its neighbours'
    outline, because its own mask takes a corner of the wall for her."""
    n = len(base); m = lambda i: cv2.imread(f'{mattes}/{i:03d}.png', 0).astype(np.float32) / 255
    out = []
    for i, f in enumerate(base):
        if only and i not in only:
            out.append(None); continue
        out.append(f if i < 8 else grade(f, DARK, m(i), 12, TARGET_1))
    for i, f in enumerate(tail):
        if only and n + i not in only:
            out.append(None); continue
        if i > 46:
            out.append(f); continue
        mk = m(n + i)
        if i == 40:
            near = np.maximum(m(n + 39), m(n + 41))
            mk = np.minimum(mk, cv2.dilate(near, np.ones((9, 9), np.uint8)))
        w = CHARCOAL if i < 40 else wall_of(f)
        out.append(grade(f, w, mk, 14 if i < 32 else 0, crown=(540, 0, 1020, 300) if 18 <= i < 32 else None))
    return out
