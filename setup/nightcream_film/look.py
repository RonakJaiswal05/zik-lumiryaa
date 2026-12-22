"""Hero look for the Night Cream jar: art-directed light on the red set.

The proof still (proof.py) only matched the studio photo. This is the designed shot:
the jar lights touch only the jar (light linking), so the floor no longer burns pink,
and the set gets its own light: a pool around the jar and a glow on the wall that
falls to dark maroon at the corners.

blender -b -P look.py -- <assets_dir> <out.png> [width height samples]
Tuning by environment variables: LK_EXPO, LK_KEY, LK_RIM, LK_FLOOR, LK_GLOW, LK_CAMZ
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nc_kit as K  # noqa: E402
import bpy  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
assets, out = argv[0], argv[1]
w, h, spp = (int(argv[2]), int(argv[3]), int(argv[4])) if len(argv) >= 5 else (1280, 720, 96)
env = lambda k, d: float(os.environ.get(k, d))  # noqa: E731
EXPO, KEY, RIM = env('LK_EXPO', -1.3), env('LK_KEY', 0.16), env('LK_RIM', 0.35)
FLOOR, GLOW, CAMZ = env('LK_FLOOR', 1.0), env('LK_GLOW', 1.0), env('LK_CAMZ', 0.105)

K.reset()
jar = K.build_jar(assets)
set_ob = K.build_red_set()
jar_parts = [jar] + list(jar.children_recursive)

# colour match to the real jar (studio photo p07): on the red set the red bounce light
# over-saturates the pack, so the cap and glass are set a little cooler and less saturated
CAP = tuple(float(v) for v in os.environ.get('LK_CAP', '0.50,0.05,0.085').split(','))
ABS = tuple(float(v) for v in os.environ.get('LK_ABS', '0.80,0.06,0.16').split(','))
for mat in bpy.data.materials:
    for n in mat.node_tree.nodes if mat.node_tree else []:
        if mat.name.startswith('NC anodised') and n.type == 'BSDF_PRINCIPLED':
            n.inputs['Base Color'].default_value = CAP + (1,)
        if mat.name.startswith('NC frosted') and n.type == 'VOLUME_ABSORPTION':
            n.inputs['Color'].default_value = ABS + (1,)
            n.inputs['Density'].default_value = env('LK_DENS', 230)
# the cream lights up behind the frosted glass, as it does in the real filled jar: the glass
# lets light through to the cream instead of casting a hard shadow on it (no slow caustics)
for o in jar_parts:
    if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('NC frosted'):
        o.visible_shadow = False


def only_lights(light_ob, objs, cname):
    """Light linking: this light reaches only these objects."""
    coll = bpy.data.collections.get(cname) or bpy.data.collections.new(cname)
    for o in objs:
        if o.name not in coll.objects:
            coll.objects.link(o)
    light_ob.light_linking.receiver_collection = coll


c = (0, 0, 0.026)
# jar lights: key front-left, a gentle fill, two thin rims, a soft top for the cap sheen
jl = [
    K.area_light('Key', (-0.30, -0.16, 0.19), (0, 0, 0.04), (0.30, 0.24), 12 * KEY, (1.0, 0.97, 0.94), spread=40),
    K.area_light('Fill', (0.32, -0.22, 0.08), c, (0.30, 0.30), 1.4 * KEY, (1.0, 0.97, 0.96), spread=50),
    K.area_light('Rim L', (-0.16, 0.14, 0.07), (0, 0, 0.03), (0.03, 0.18), 6 * RIM, (1.0, 0.95, 0.92), spread=35),
    K.area_light('Rim R', (0.16, 0.14, 0.07), (0, 0, 0.03), (0.03, 0.18), 6 * RIM, (1.0, 0.95, 0.92), spread=35),
    K.area_light('Top', (0.0, 0.03, 0.32), c, (0.26, 0.12), 6 * KEY, (1.0, 0.98, 0.96), spread=30),
]
for L in jl:
    only_lights(L, jar_parts, 'LL jar')
# set lights: a pool of light around the jar and a glow on the wall behind, upper left
sl = [
    K.area_light('Floor pool', (-0.04, -0.10, 0.42), (0.0, env('LK_POOLY', 0.0), 0.0), (0.40, 0.40), 7 * FLOOR, (1.0, 0.93, 0.90), spread=env('LK_SPREAD', 34)),
    K.spot_light('Wall glow', (-0.02, 0.06, 0.07), (-0.05, 0.42, 0.14), 10 * GLOW, 80, 1.0, 0.06, (1.0, 0.86, 0.80)),
]
for L in sl:
    only_lights(L, [set_ob], 'LL set')

K.camera((0.0, -0.50, CAMZ), (0.0, 0.0, 0.029), lens=100, fstop=3.2)
K.render_settings(w, h, samples=spp, device=os.environ.get('NC_DEVICE', 'CPU'), exposure=EXPO)

bpy.context.scene.render.filepath = out
t = time.time()
bpy.ops.render.render(write_still=True)
print('RENDER_SECONDS', round(time.time() - t, 1))
if os.environ.get('LK_SAVE'):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.splitext(out)[0] + '.blend')
