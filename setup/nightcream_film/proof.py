"""Proof still of the Night Cream jar on the red set.

blender -b -P proof.py -- <assets_dir> <out.png> [width height samples]
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nc_kit as K  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
assets, out = argv[0], argv[1]
w, h, spp = (int(argv[2]), int(argv[3]), int(argv[4])) if len(argv) >= 5 else (1280, 720, 96)

K.reset()
jar = K.build_jar(assets)
# rotation 0 = the studio photo p07 view: emblem left of centre, product text right
K.build_red_set()
K.base_lights()
K.camera((0.0, -0.50, 0.085), (0.0, 0.0, 0.027), lens=100, fstop=4.0)
K.render_settings(w, h, samples=spp, device=os.environ.get('NC_DEVICE', 'CPU'))

import bpy  # noqa: E402
bpy.context.scene.render.filepath = out
t = time.time()
bpy.ops.render.render(write_still=True)
print('RENDER_SECONDS', round(time.time() - t, 1))
bpy.ops.wm.save_as_mainfile(filepath=os.path.splitext(out)[0] + '.blend')
