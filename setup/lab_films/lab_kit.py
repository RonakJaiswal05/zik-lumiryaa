"""LUMIRYAA "From leaf to lab": the shared studio for the four Blender pairs (Blender 5.3, Cycles).

Same oxblood room, lens and light direction as the product films (setup/nightcream_film). Each pair is a
module pairs/<pair>.py with two functions:

    build(L)      create the objects once (L is this module)
    pose(L, t)    put everything where it belongs at time t, 0 = the plant, 1 = the clinical partner
                  (must depend on t only: frames are rendered in any order)

Run (use draft.ps1 for drafts):
    blender -b --factory-startup -P lab_kit.py -- <pair> <CPU|GPU> <frames|all> <width> <spp> <outdir>

Units are metres. The floor is z = 0, the dish stands at the origin, the camera looks along +Y.
"""
import importlib
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
NC = os.path.normpath(os.path.join(HERE, '..', 'nightcream_film'))
sys.path[:0] = [HERE, os.path.join(HERE, 'pairs'), NC]

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
import nc_kit as K  # noqa: E402

MM = 0.001
N = 78                      # frames per pair, as the site plays them; t = frame / (N - 1)
FRAME_W = 0.25              # metres across the frame at the dish
ELEV = 13.0                 # degrees the camera looks down
AIM_Z = 0.0336
EXPO = -1.0
SUN = 3.0
PLATE = os.path.join(NC, 'assets', 'plates_banner', 'plate_night_desk.png')
WARM = (1.0, 0.95, 0.90)


# ---------------------------------------------------------------- small helpers for the pairs
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ramp(t, a, b):
    """0 before a, 1 after b, smooth in between."""
    x = clamp((t - a) / (b - a))
    return x * x * x * (x * (6 * x - 15) + 10)


def lerp(a, b, k):
    return a + (b - a) * k


# ---------------------------------------------------------------- materials
def glass_mat(name='Lab glass', color=(1, 1, 1), ior=1.47, rough=0.0, shadow=0.88, density=0.0, absorb=None):
    """Clear glass or liquid. Light passes it for shadows (caustics are off), so it never throws a black
    shadow. density/absorb tint it by depth (Beer's law): use that for oils, never a coloured surface."""
    m, nt, out = K._mat(name)
    L = nt.links
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.name = 'glass'
    K._p(b, 'Base Color', tuple(color) + (1,))
    K._p(b, 'Roughness', rough)
    K._p(b, 'IOR', ior)
    K._p(b, 'Transmission Weight', 1.0)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    tr.name = 'shadow'
    tr.inputs[0].default_value = (shadow, shadow, shadow, 1)
    lp = nt.nodes.new('ShaderNodeLightPath')
    mx = nt.nodes.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Shadow Ray'], mx.inputs[0])
    L.new(b.outputs[0], mx.inputs[1])
    L.new(tr.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    if density:
        v = nt.nodes.new('ShaderNodeVolumeAbsorption')
        v.name = 'absorb'
        K._p(v, 'Color', tuple(absorb or (1, 1, 1)) + (1,))
        K._p(v, 'Density', density)
        L.new(v.outputs[0], out.inputs['Volume'])
    return m


def principled(name, **inputs):
    """A plain Principled material: principled('leaf', **{'Base Color': (.05,.2,.02), 'Roughness': .4})"""
    m, nt, out = K._mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    for k, v in inputs.items():
        K._p(b, k, tuple(v) + (1,) if isinstance(v, (tuple, list)) and len(v) == 3 and 'Color' in k else v)
    nt.links.new(b.outputs[0], out.inputs['Surface'])
    return m


# ---------------------------------------------------------------- the dish every pair shares
DISH_R = 40.2 * MM          # inside radius
DISH_FLOOR = 2.2 * MM       # top of the glass base: contents rest on this height
DISH_RIM = 13.2 * MM


def build_dish():
    prof = [(0, 0.2), (39.0, 0.2), (40.8, 0.6), (41.7, 1.6), (42.0, 3.0), (42.0, 12.4), (41.8, 13.0), (41.1, 13.2),
            (40.4, 13.0), (40.2, 12.4), (40.2, 4.6), (39.8, 3.2), (38.6, 2.4), (37.0, 2.2), (0, 2.2)]
    ob = K._lathe('Dish', prof, 192)
    m = ob.modifiers.new('sub', 'SUBSURF')
    m.levels = m.render_levels = 2
    ob.data.materials.append(glass_mat('Dish glass', shadow=0.90))
    return ob


# ---------------------------------------------------------------- the room
def _plate_albedo(gain):
    """The approved banner-tone backdrop as paint on the 3D set: undo the display curve, so that the set,
    lit evenly, photographs exactly as the plate does (and takes real shadows, bounce and refraction)."""
    im = bpy.data.images.load(PLATE)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    c = a[..., :3]
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m = c.min(-1, keepdims=True)                      # invert Khronos PBR Neutral's toe
    x = np.where(m < 0.04, np.sqrt(np.maximum(m, 0) / 6.25), m + 0.04)
    c = c + (x - m)
    a[..., :3] = c * gain
    a[..., 3] = 1
    out = bpy.data.images.new('Backdrop paint', w, h, alpha=False, float_buffer=True)
    out.colorspace_settings.name = 'Non-Color'
    out.pixels.foreach_set(a.ravel())
    out.pack()
    bpy.data.images.remove(im)
    return out


def _sun(name, to_sun, strength, angle):
    ld = bpy.data.lights.new(name, 'SUN')
    ld.energy = strength
    ld.angle = math.radians(angle)
    ld.color = (1, 1, 1)
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = (-Vector(to_sun)).to_track_quat('-Z', 'Y').to_euler()
    return ob


def build_room():
    set_ob = K.build_red_set(width=2.6)
    key, fill = Vector((-0.45, -0.55, 0.70)).normalized(), Vector((0.0, -0.8, 0.6))
    kf = 0.62                                          # the share of the fill: how open the shadow is
    e = (key.z + kf * fill.z + (-key.y) + kf * -fill.y) / 2
    m = set_ob.data.materials[0]
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = _plate_albedo(0.82 * 2 ** -EXPO * math.pi / (SUN * e))   # 0.82: the room also lights itself
    tx.extension = 'EXTEND'
    tx.interpolation = 'Cubic'
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(tc.outputs['Window'], tx.inputs['Vector'])
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    bg = bpy.context.scene.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.0077, 0.0017, 0.0015, 1)
    bg.inputs['Strength'].default_value = 0.6

    sc = bpy.data.collections.new('LL set')
    sc.objects.link(set_ob)
    a = _sun('Set key', key, SUN, 9.0)
    a.light_linking.receiver_collection = sc
    f = _sun('Set fill', fill, SUN * kf, 30.0)
    f.light_linking.receiver_collection = sc
    f.light_linking.blocker_collection = sc
    return set_ob


def _at(az, el, dist, z=0.04):
    a, e = math.radians(az), math.radians(el)          # azimuth 0 = the camera side, negative = camera left
    return (dist * math.cos(e) * math.sin(a), -dist * math.cos(e) * math.cos(a), z + dist * math.sin(e))


def feather(li, edge=0.42):
    """A softbox that fades out towards its edges, like a real one, at the same total light: its mirror image in
    thick glass is then a soft glow instead of a hard-edged block."""
    ld = li.data
    ld.use_nodes = True
    nt = ld.node_tree
    em = next(n for n in nt.nodes if n.type == 'EMISSION')
    geo, sep = nt.nodes.new('ShaderNodeNewGeometry'), nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Parametric'], sep.inputs[0])
    out = None
    for ax in 'XY':
        a = nt.nodes.new('ShaderNodeMath'); a.operation = 'PINGPONG'; a.inputs[1].default_value = 0.5   # 0 at both edges
        nt.links.new(sep.outputs[ax], a.inputs[0])
        r = nt.nodes.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHERSTEP'
        r.inputs['From Max'].default_value = edge
        nt.links.new(a.outputs[0], r.inputs['Value'])
        if out is None:
            out = r.outputs['Result']
        else:
            m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'
            nt.links.new(out, m.inputs[0]); nt.links.new(r.outputs['Result'], m.inputs[1])
            out = m.outputs[0]
    g = nt.nodes.new('ShaderNodeMath'); g.operation = 'MULTIPLY'
    g.inputs[1].default_value = 1 / (1 - edge) ** 2      # a smooth ramp over 'edge' on each side loses this much
    nt.links.new(out, g.inputs[0])
    nt.links.new(g.outputs[0], em.inputs['Strength'])


def subject_light(name, az, el, dist, size, energy, color=WARM, spread=180, target=(0, 0, 0.03)):
    """An area light only the pair's objects receive (the room is lit on its own)."""
    li = K.area_light(name, _at(az, el, dist), target, size, energy, color, spread=spread)
    li.light_linking.receiver_collection = bpy.data.collections['LL subject']
    return li


def build_lights():
    bpy.data.collections.new('LL subject')
    subject_light('Key', -58, 38, 0.46, (0.26, 0.32), 5.0)            # the big soft key from the front left
    subject_light('Strip L', -112, 14, 0.34, (0.035, 0.30), 0.9)      # edge light on glass and wet surfaces
    subject_light('Rim R', 128, 20, 0.36, (0.035, 0.26), 0.8)
    subject_light('Top', 180, 78, 0.44, (0.26, 0.16), 1.3)
    subject_light('Fill', 52, 14, 0.55, (0.36, 0.36), 0.35)
    if os.environ.get('LAB_SOFT', '1') == '1':
        for n in ('Key', 'Top', 'Fill', 'Strip L', 'Rim R'):
            feather(bpy.data.objects[n])


def camera():
    d = FRAME_W * 100 / 36
    e = math.radians(ELEV)
    cam = K.camera((0, -d * math.cos(e), AIM_Z + d * math.sin(e)), (0, 0, AIM_Z), lens=100, fstop=11.0,
                   focus=d - 0.012)
    return cam


def project(p):
    """Where a world point lands in the frame: (x, y) from the top left, 0..1."""
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(p))
    return v.x, 1 - v.y


def pair_time(mod, f):
    """The pair's own time (0..1) at frame f. A pair may name the part of its time in which things move:
    SPAN = (from, to, frames held at the end), so the change fills the whole scroll instead of a part of it."""
    span = getattr(mod, 'SPAN', None)
    if not span:
        return f / (N - 1)
    a, b, hold = span
    return a + (b - a) * min(1.0, f / (N - 1 - hold))


def main():
    a = sys.argv[sys.argv.index('--') + 1:]
    pair, dev, frames, width, spp, outdir = a[0], a[1], a[2], int(a[3]), int(a[4]), a[5]
    me = sys.modules[__name__]
    K.reset()
    room = build_room()
    camera()
    build_lights()
    K.render_settings(width, round(width * 9 / 16), samples=spp, device=dev,
                      noise=0.006 if spp >= 256 else 0.03, exposure=EXPO)
    sc = bpy.context.scene
    sc.cycles.transparent_max_bounces = 24
    sc.cycles.glossy_bounces = 8
    if dev != 'CPU':
        for k, v in (('denoising_quality', 'HIGH'), ('denoising_prefilter', 'ACCURATE'), ('denoising_use_gpu', True)):
            try:
                setattr(sc.cycles, k, v)
            except Exception:
                pass
    build_dish()
    mod = None
    if pair != 'empty':
        mod = importlib.import_module(pair)
        mod.build(me)
    sub = bpy.data.collections['LL subject']
    for o in list(sc.objects):
        if o is not room and o.type not in ('LIGHT', 'CAMERA', 'EMPTY') and o.name not in sub.objects:
            sub.objects.link(o)
    os.makedirs(outdir, exist_ok=True)
    todo = list(range(N)) if frames == 'all' else [int(x) for x in frames.split(',')]
    for f in todo:
        p = os.path.join(outdir, 'f_%04d.png' % f)
        if frames == 'all' and os.path.exists(p) and os.path.getsize(p) > 0:
            continue                                   # a stopped run carries on where it was
        if mod:
            mod.pose(me, pair_time(mod, f))
        bpy.context.view_layer.update()
        sc.render.filepath = p
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print('LABFRAME %s %04d %.1fs' % (pair, f, time.time() - t), flush=True)
    print('LAB_DONE', pair, flush=True)


if __name__ == '__main__':
    main()
