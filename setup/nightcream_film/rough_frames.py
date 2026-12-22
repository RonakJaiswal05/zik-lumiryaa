"""Rough look of the four product worlds on the red set, desktop (16:9) and phone (9:16).

Night Cream is the real 3D jar.  Cleanser, serum and SPF have no real photos yet, so here
they are shadow-only stand-ins of the right size; the pack art is laid over afterwards
(rough_compose.py) and replaced by real 3D builds once their photos arrive.

blender -b -P rough_frames.py -- <assets_dir> <out_dir> <samples>
"""
import json
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nc_kit as K  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
assets, out, spp = argv[0], argv[1], int(argv[2])
os.makedirs(out, exist_ok=True)

# (id, width mm, depth mm, height mm, shape)
PRODUCTS = [
    ('cleanser', 52, 24, 150, 'tube'),
    ('serum', 36, 36, 112, 'bottle'),
    ('spf', 52, 24, 150, 'tube'),
    ('night', 62, 62, 53, 'jar'),
]
FRAMES = {'desk': (960, 540), 'phone': (540, 960)}
boxes = {}

for pid, w_mm, d_mm, h_mm, shape in PRODUCTS:
    for fname, (W, H) in FRAMES.items():
        K.reset()
        h = h_mm / 1000
        if shape == 'jar':
            K.build_jar(assets)
            proxy = None
        else:
            bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.5, depth=1, location=(0, 0, 0.5))
            proxy = bpy.context.active_object
            proxy.scale = (w_mm / 1000, d_mm / 1000, h)
            proxy.location.z = h / 2
            proxy.visible_camera = False          # casts its shadow and bounce only
            proxy.data.materials.append(K.red_material('stand-in', 0.9, 0.6))
        K.build_red_set()
        K.base_lights()
        # frame so the product fills a similar share of the picture in both shapes
        if fname == 'desk':
            fill, aim = 0.50, 0.46
        else:
            fill, aim = 0.36, 0.56      # phone: product in the upper part, red floor below for the words
        dist = (h / fill) / (20.25 / 100) if fname == "desk" else (h / fill) / (36 / 100)   # 100 mm lens: 20.25 mm sensor height in 16:9, 36 mm in portrait
        dist = max(dist, 0.30)
        target_z = h * aim
        cam = K.camera((0.0, -dist, h * 0.62 + 0.02), (0.0, 0.0, target_z), lens=100, fstop=4.0)
        cam.data.sensor_fit = 'AUTO'
        K.render_settings(W, H, samples=spp, device=os.environ.get('NC_DEVICE', 'CPU'))
        sc = bpy.context.scene
        if proxy:
            bpy.context.view_layer.update()
            pts = [proxy.matrix_world @ Vector(c) for c in proxy.bound_box]
            uv = [world_to_camera_view(sc, cam, p) for p in pts]
            xs = [p.x * W for p in uv]
            ys = [(1 - p.y) * H for p in uv]
            # the stand-in's front face: use the box at the front (y = -depth/2)
            boxes[f'{pid}_{fname}'] = [min(xs), min(ys), max(xs), max(ys)]
        sc.render.filepath = os.path.join(out, f'{pid}_{fname}.png')
        bpy.ops.render.render(write_still=True)

with open(os.path.join(out, 'boxes.json'), 'w') as f:
    json.dump(boxes, f, indent=1)
print('ROUGH_DONE', boxes)
