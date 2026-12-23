"""Finished ultra frames as transparent PNGs for the page and posters: the same frames, with the denoiser's faint
line around the render box cleared, as the films do. Straight alpha, soft shadow included.
  blender -b --factory-startup -P make_stills.py -- <kit> night desk <folder> 0,50,150"""
import os
import sys

a = sys.argv[sys.argv.index('--') + 1:]
kit, product, framing, out = a[:4]
sys.argv = ['blender', '--', kit, 'finish', product, framing]
sys.path.insert(0, kit)
src = open(os.path.join(kit, 'film.py'), encoding='utf-8').read().replace('\r\n', '\n')
g = {'__file__': os.path.join(kit, 'film.py'), '__name__': 'film'}
exec(compile(src[:src.index("\nproducts = PRODUCTS if PRODUCT == 'all'")], 'film.py', 'exec'), g)
import bpy  # noqa: E402
import numpy as np  # noqa: E402

for f in [int(x) for x in a[4].split(',')]:
    im = g['_load'](os.path.join(g['folder_for'](product, framing), 'f_%04d.png' % f)).copy()
    raw = im[..., 3:4].copy()
    al = g['trim_crop'](raw.copy(), product, framing)
    e = 4                                          # the picture's own edge: carry on the pixels just inside it
    al[:, -e:] = np.minimum(al[:, -e:], al[:, -e - 1:-e])
    al[al < 3.5 / 255] = 0                         # denoiser dust far from the pack, too faint to see
    im[..., 3:4] = al
    im[..., :3] *= al > 0
    h, w = im.shape[:2]
    b = bpy.data.images.new('s%d' % f, w, h, alpha=True, float_buffer=False)
    b.alpha_mode = 'STRAIGHT'
    b.pixels.foreach_set(im[::-1].astype(np.float32).ravel())
    p = os.path.join(out, '%s_%s_%04d.png' % (product, framing, f))
    b.filepath_raw, b.file_format = p, 'PNG'
    b.save()
    d = np.abs(raw - al)
    print('STILL', p, 'largest alpha change on the pack: %.4f' % float(d[raw > 0.9].max()), 'anywhere: %.3f' % float(d.max()), flush=True)
