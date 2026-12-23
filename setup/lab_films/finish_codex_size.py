"""The finished ultra frames of one framing, laid on the plates at another size and place, without rendering again.
Made for the Night Cream on the phone: the site standard shows the jar at 0.55 of the width (readable label),
the Codex concept at 0.37. This writes the second version next to the first.
  blender -b --factory-startup -P finish_codex_size.py -- <kit> night phone 0.665 0.3105
  the last two: the scale, and the height of the pack's middle in the picture (0 = top)."""
import os
import sys

a = sys.argv[sys.argv.index('--') + 1:]
kit, product, framing, scale, cy = a[0], a[1], a[2], float(a[3]), float(a[4])
only = [int(x) for x in a[5].split(',')] if len(a) > 5 else None
sys.argv = ['blender', '--', kit, 'finish', product, framing]
sys.path.insert(0, kit)
src = open(os.path.join(kit, 'film.py'), encoding='utf-8').read().replace('\r\n', '\n')
g = {'__file__': os.path.join(kit, 'film.py'), '__name__': 'film'}
exec(compile(src[:src.index("\nproducts = PRODUCTS if PRODUCT == 'all'")], 'film.py', 'exec'), g)
import numpy as np  # noqa: E402

load, lin = g['_load'], g['_lin']


def area_x(im, n, x0, step):
    """Columns of 'im' averaged over n windows of 'step' source columns, the first starting at x0 (outside = empty)."""
    c = np.concatenate([np.zeros_like(im[:, :1]), np.cumsum(im, axis=1, dtype=np.float64)], axis=1)
    W = im.shape[1]
    e = np.clip(x0 + np.arange(n + 1) * step, 0, W)
    i = np.minimum(e.astype(int), W - 1)
    v = c[:, i] + (c[:, i + 1] - c[:, i]) * (e - i)[None, :, None]
    return ((v[:, 1:] - v[:, :-1]) / step).astype(np.float32)


def composite(png, prod, frm, seed=0, plates=g['PLATES']):
    plate = lin(load(os.path.join(plates, 'plate_%s_%s.png' % (prod, frm)))[..., :3])
    im = load(png)
    al = g['trim_crop'](im[..., 3:4].copy(), prod, frm)
    # the rendered shadow runs to the picture's edge, which is now inside the picture: it fades out before that,
    # as the shadow in the Codex frame does (the pack itself ends at 0.775 of the width)
    x = np.linspace(0, 1, im.shape[1], dtype=np.float32)
    k = np.clip((1 - x) / 0.215, 0, 1)
    al *= (k * k * (3 - 2 * k))[None, :, None]
    pm = np.concatenate([lin(im[..., :3]) * al, al], axis=2)
    H, W = plate.shape[:2]
    h, w = pm.shape[:2]
    sx = w / W / scale                                 # source pixels per picture pixel
    pm = area_x(pm, W, w / 2 - W / 2 * sx, sx)         # the pack stays in the middle
    old = g['FRAMING'][frm]['cy']
    pm = area_x(pm.transpose(1, 0, 2), H, old * h - cy * H * sx, sx).transpose(1, 0, 2)
    out = g['_srgb'](pm[..., :3] + plate * (1 - pm[..., 3:4]))
    rng = np.random.default_rng(seed)
    return np.clip(out + rng.normal(0, 1.6 / 255, out.shape).astype(np.float32), 0, 1)


g['composite'] = composite
g['PLATE_SETS'] = [('_codexsize' + s, p) for s, p in g['PLATE_SETS']]
if only:
    d = os.path.join(kit, 'out', 'site')
    os.makedirs(d, exist_ok=True)
    folder = os.environ.get('SRC_FRAMES') or g['folder_for'](product, framing)
    for f in only:
        for s, p in g['PLATE_SETS']:
            g['_save'](composite(os.path.join(folder, 'f_%04d.png' % f), product, framing, f, p),
                       os.path.join(d, 'test_%s_%s%s_%04d.png' % (product, framing, s, f)))
            print('SAVED', s, f)
else:
    g['finish'](product, framing)
