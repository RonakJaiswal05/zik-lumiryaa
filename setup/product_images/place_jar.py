# Puts the real Night Cream jar (the approved 3D render with the real label) in the model's hand, in place of the blank stand-in the
# photograph was made with. The stand-in only gives position, light and shadow. Fingers stay in front of the jar.
# Run from the project root: python setup/product_images/place_jar.py   writes setup/product_images/out/night_{palm,face}.png, 2000 px
import cv2, numpy as np
D = 'setup/product_images/'
OUT = 2000
SCENES = {
    # stand-in box (left, top, right, bottom) in the photograph; the real jar's left edge, width and floor line; fingers in front
    'palm1': dict(out='night_palm', box=(321, 543, 662, 856), left=315, width=353, floor=857, fingers=[], soft=.9),
    'face1': dict(out='night_face', box=(303, 565, 478, 739), left=298, width=190, floor=741, soft=1.1, fingers=[
        [(260, 600), (284, 603), (292, 612), (300, 620), (308, 628), (314, 637), (315.5, 645), (313, 654), (307, 661), (298, 666), (288, 667), (260, 664)],
        [(260, 680), (281, 684), (290, 696), (298, 707), (305, 718), (309, 728), (309, 735), (303, 742), (294, 746), (280, 747), (260, 746)],
        [(260, 520), (328, 520), (336, 545), (335.5, 553), (330, 561), (319, 565.5), (307, 568.5), (304, 575), (300, 583), (285, 590), (260, 590)]]),
}
jar = cv2.imread(D + 'src/jar_front.png', cv2.IMREAD_UNCHANGED).astype(np.float32)
a = jar[..., 3] > 20; ys, xs = np.where(a); jar = jar[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
SPLIT = (0.353, 0.325)      # where the lid ends, as a share of the height: the real jar, the stand-in


def lum(x): return x @ np.array([.114, .587, .299], np.float32)


for name, s in SCENES.items():
    im = cv2.imread(D + f'src/{name}.png').astype(np.float32); k = OUT / im.shape[0]
    big = cv2.resize(im, (OUT, OUT), interpolation=cv2.INTER_LANCZOS4)
    w = round(s['width'] * k); h = round(w * jar.shape[0] / jar.shape[1]); j = cv2.resize(jar, (w, h), interpolation=cv2.INTER_AREA)
    x, y = round(s['left'] * k), round(s['floor'] * k) - h
    alpha = j[..., 3:] / 255
    # the light on the stand-in, stretched to the real jar's lid and body
    l, t, r, b = [v * k for v in s['box']]
    gy = np.arange(h) / h; sy = np.where(gy < SPLIT[0], gy / SPLIT[0] * SPLIT[1], SPLIT[1] + (gy - SPLIT[0]) / (1 - SPLIT[0]) * (1 - SPLIT[1]))
    mx = np.tile((l + (np.arange(w) + .5) / w * (r - l)).astype(np.float32), (h, 1)); my = np.tile((t + sy * (b - t)).astype(np.float32)[:, None], (1, w))
    ref = lum(cv2.remap(big, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)); src = lum(j[..., :3])
    cut = int(h * SPLIT[0]); gain = np.ones((h, w), np.float32)
    for p, q in ((0, cut), (cut, h)):
        c = lambda z: cv2.blur(np.median(z[p + (q - p) // 6:q - (q - p) // 6], axis=0)[None], (w // 14 | 1, 1), borderType=cv2.BORDER_REPLICATE)[0]   # the label is thin, so a median ignores it
        g = np.clip((c(ref) + 6) / (c(src) + 6), .35, 1.45) ** .72
        gain[p:q] = g[None]
    gain = cv2.GaussianBlur(gain, (0, 0), 2)
    # her palm or thumb darkens the foot of the jar
    foot = np.clip((np.arange(h) - h * .90) / (h * .10), 0, 1)[:, None] ** 1.5
    col = j[..., :3] * gain[..., None] * (1 - .52 * foot)[..., None]
    # nothing of the stand-in may show round the edge: fill from the picture round it
    full = np.zeros((OUT, OUT), np.float32); full[y:y + h, x:x + w] = alpha[..., 0]
    hole = np.zeros((OUT, OUT), np.uint8); m = round(3 * k); cv2.rectangle(hole, (round(l) - m, round(t) - m), (round(r) + m, round(b) + round(1 * k)), 255, -1)
    fin = np.zeros((OUT, OUT), np.uint8)
    for f in s['fingers']: cv2.fillPoly(fin, [np.round(np.array(f) * k * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    hole[(cv2.erode(full, np.ones((5, 5))) > .98) | (fin > 8)] = 0
    # only pixels that are the stand-in's own (red or burgundy), so her skin is never painted over
    hsv = cv2.cvtColor(np.clip(big, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV); redish = ((hsv[..., 0] > 168) | (hsv[..., 0] < 4)) & (hsv[..., 1] > 130)
    hole[~(cv2.dilate(redish.astype(np.uint8), np.ones((5, 5))) > 0)] = 0
    base = cv2.inpaint(np.clip(big, 0, 255).astype(np.uint8), hole, 5, cv2.INPAINT_TELEA).astype(np.float32)
    out = base.copy(); reg = out[y:y + h, x:x + w]; reg[:] = reg * (1 - alpha) + col * alpha
    f3 = cv2.GaussianBlur(fin, (0, 0), s['soft'])[..., None].astype(np.float32) / 255
    # the fingers' own soft shadow on the jar
    sh = cv2.GaussianBlur(np.roll(fin, (6, 9), (0, 1)), (0, 0), 9)[..., None].astype(np.float32) / 255 * full[..., None]
    out *= 1 - .55 * sh * (1 - f3); out = out * (1 - f3) + big * f3
    rng = np.random.default_rng(5); out += rng.normal(0, 1.1, (OUT, OUT, 1)).astype(np.float32)
    cv2.imwrite(D + f"out/{s['out']}.png", np.clip(out, 0, 255).astype(np.uint8)); print(name, w, h, 'jar width', s['width'])
