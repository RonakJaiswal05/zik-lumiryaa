"""LUMIRYAA homepage world films: each of the four packs on the crimson set, one seamless
slow sway, in the two framings the website uses.

  blender -b --factory-startup -P film.py -- <kit_dir> <mode> [product] [framing] [quality]

  mode     still   frame 0 only, for checking the look
           test    frames 0 and 50 (the front, and the sway at its widest), with timings
           film    every frame; resumable: frames already on disk are skipped. The sway passes every
                   angle twice, so only 101 of the 200 frames are rendered; the rest are exact copies
           finish  the rendered frames laid on the approved plates (assets/plates), the mirrored half
                   filled in, encoded: out/site/lumiryaa_<product>_<framing>.mp4 (+ the frames)
           encode  (old, non-plate renders only) frames -> MP4
  product  night | cleanser | serum | spf | all (default all, in that order)
  framing  desk | phone | both (default both)
  quality  ultra (best: 2x supersampled, 512 samples) | high (2x, 256) | final (default, 1x, 192)
           | fast (about half of final) | draft (checks only)

THE STANDARD (one rule for all four products, desktop and phone):
  * every pack fits the same box on screen (tall packs fill its height, the jar its width), centred;
  * one camera angle (8.5 degrees down, 100 mm lens), one light set-up, one crimson set;
  * one motion: a slow sway of +/-30 degrees, 8 seconds, looping seamlessly.
"""
import math
import os
import shutil
import sys
import time

KIT = os.path.abspath(sys.argv[sys.argv.index('--') + 1])
sys.path.insert(0, KIT)
import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

import nc_kit as K  # noqa: E402
import packs as P  # noqa: E402

if sys.platform == 'win32':
    # keep a Windows PC awake while this Blender runs (the Mac script uses caffeinate)
    try:
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
    except Exception:
        pass

args = sys.argv[sys.argv.index('--') + 2:]
MODE = args[0] if args else 'still'
PRODUCT = args[1] if len(args) > 1 else 'all'
WHICH = args[2] if len(args) > 2 else 'both'
QUALITY = args[3] if len(args) > 3 else 'final'
OUT = os.path.join(KIT, 'out')
ASSETS = os.path.join(KIT, 'assets')
PRODUCTS = ['night', 'cleanser', 'serum', 'spf']

# ------------------------------------------------------------------ the standard
FPS = 25
SECONDS = 8
N = int(os.environ.get('FILM_N', FPS * SECONDS))   # 200 frames; frame N equals frame 0, so the loop is seamless
SWAY = math.radians(30)
FRAMING = {
    # Codex framing: every pack fits the same box (a share of the frame height and width), centred
    # at cy from the top. The tall packs fill the height, the wide jar fills the width, so all four
    # carry the same visual weight.
    'desk':  dict(w=1920, h=1080, box_h=0.76, box_w=0.32, cy=0.53),
    # phone: 9:16, as the Codex phone frames (the site covers taller phones; the pack stays centred)
    'phone': dict(w=1080, h=1920, box_h=0.35, box_w=0.55, cy=0.34),
}
# ss = supersampling: ultra and high render at twice the size (4K desk, 2160x3840 phone) and are scaled
# down when laid on the plate, so the small label print stays razor sharp and the denoiser never smears it.
QUAL = {'ultra': dict(spp=512, noise=0.006, ss=2), 'high': dict(spp=256, noise=0.01, ss=2),
        'final': dict(spp=192, noise=0.015, ss=1), 'fast': dict(spp=96, noise=0.03, ss=1),
        'draft': dict(spp=32, noise=0.05, ss=1)}
ELEV = math.radians(8.5)           # the camera looks down 8.5 degrees, for every product
PLATE = os.environ.get('FILM_PLATE', '1') == '1'   # render the pack + shadow on transparent (see build)
JAR_W = 0.062                      # the Night Cream jar is built at real size: 62 mm wide, 53 mm tall

# ------------------------------------------------------------------ the look
# Matched to the approved Codex concept frames: one big soft key from the front-left that also
# lights the floor (so the pack casts its soft shadow back and to the right), a side strip for the
# edge highlight, a faint rim on the right, a tight warm halo on the wall behind the pack, corners
# falling to deep maroon.
LOOK = dict(
    expo=-1.0,
    cap=(0.60, 0.040, 0.055), cap_rough=0.58,       # Night Cream: anodised scarlet cap, as in the real jar
    glass_abs=(0.85, 0.06, 0.10), glass_density=550.0,  # filled jar: the cream glows red through the glass
    set=(0.031, 0.0068, 0.0062),                     # the oxblood wall behind the model in the banner (its tint, at its brightness)
    world=(0.0077, 0.0017, 0.0015),
    key=0.55, key_az=-55.0, key_el=24.0, key_dist=0.34, key_size=(0.20, 0.26),
    strip=0.25, strip_az=-105.0, rim=0.35, rim_az=125.0, top=0.2, fill=0.06,
    floor=0.55,                                      # the key's light on the set (it casts the shadow)
    glow=3.0, glow_cone=34.0, glow_h=0.04,           # the halo on the wall behind the pack
    wash=1.2,                                        # a broad, dim light on the whole wall
    fstop=11.0,
)
if os.environ.get('FILM_LOOK'):           # look development only; the kit runs with the values above
    import json
    LOOK.update({k: tuple(v) if isinstance(v, list) else v for k, v in json.loads(os.environ['FILM_LOOK']).items()})


LOOK_BASE = dict(LOOK)


def product_look(product):
    """Per-product fine tuning, matched to that product's approved Codex frame: assets/look_<product>.json
    with a 'look' part (keys of LOOK above) and a 'pack' part (materials, see packs.build_pack)."""
    import json
    LOOK.clear()
    LOOK.update(LOOK_BASE)
    p = os.path.join(ASSETS, 'look_%s.json' % product)
    ov = json.load(open(p)) if os.path.exists(p) else {}
    LOOK.update({k: tuple(v) if isinstance(v, list) else v for k, v in ov.get('look', {}).items()})
    return ov.get('pack', {})


def box_size(fr):
    """The box every pack fits, in metres at the pack: the jar exactly fills its width."""
    wb = JAR_W
    hb = wb / ((fr['box_w'] / fr['box_h']) * (fr['w'] / fr['h']))
    return hb, wb


def bbox(parts):
    pts = outline(parts)
    xs = [p.x for p in pts]
    zs = [p.z for p in pts]
    return pts, max(xs) - min(xs), max(zs) - min(zs), min(zs)


def build(framing, product):
    fr = FRAMING[framing]
    pack_ov = product_look(product)
    K.reset()
    if product == 'night':
        root = K.build_jar(ASSETS)
    else:
        root = P.build_pack(ASSETS, product, pack_ov)
    set_ob = K.build_red_set()
    parts = [root] + list(root.children_recursive)
    # fit the box: the tall packs are scaled to the box height (or width), the jar stays real size
    hb, wb = box_size(fr)
    _, w, h, _ = bbox(parts)
    if product != 'night':
        s = min(hb / h, wb / w)
        root.scale = tuple(v * s for v in root.scale)
        bpy.context.view_layer.update()
    pts, w, h, z0 = bbox(parts)
    zc = z0 + h / 2

    for n in set_ob.data.materials[0].node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            n.inputs['Base Color'].default_value = tuple(LOOK['set']) + (1,)
    wbg = bpy.context.scene.world.node_tree.nodes.get('Background') if bpy.context.scene.world else None
    if wbg is not None:
        wbg.inputs['Color'].default_value = tuple(LOOK['world']) + (1,)    # the room's faint ambient, same tint
    for mat in bpy.data.materials:
        if not mat.node_tree:
            continue
        for n in mat.node_tree.nodes:
            if mat.name.startswith('NC anodised') and n.type == 'BSDF_PRINCIPLED':
                n.inputs['Base Color'].default_value = LOOK['cap'] + (1,)
                n.inputs['Roughness'].default_value = LOOK['cap_rough']
                if 'cap_edge' in LOOK:              # the dye still tints the light that skims the metal
                    n.inputs['Specular Tint'].default_value = tuple(LOOK['cap_edge']) + (1,)
                if 'cap_coat' in LOOK:              # the clear anodised layer: whiter in the light and at the edges
                    n.inputs['Coat Weight'].default_value = LOOK['cap_coat']
                    n.inputs['Coat Roughness'].default_value = LOOK.get('cap_coat_rough', LOOK['cap_rough'])
            if mat.name.startswith('NC anodised') and n.type == 'TEX_NOISE' and 'cap_grain_scale' in LOOK:
                n.inputs['Scale'].default_value = LOOK['cap_grain_scale']   # finer = a satin, not a leather, finish
            if mat.name.startswith('NC anodised') and n.type == 'BUMP' and 'cap_grain' in LOOK:
                n.inputs['Strength'].default_value = LOOK['cap_grain']      # the bead-blasted metal's grain
            if mat.name.startswith('NC frosted') and n.type == 'BSDF_PRINCIPLED' and n.name == 'ink':
                # the printed ivory ink (Night Cream only): its colour, finish and a faint self-glow
                if 'ink' in LOOK:
                    n.inputs['Base Color'].default_value = tuple(LOOK['ink']) + (1,)
                if 'ink_rough' in LOOK:
                    n.inputs['Roughness'].default_value = LOOK['ink_rough']
                if LOOK.get('ink_glow'):
                    n.inputs['Emission Color'].default_value = tuple(LOOK.get('ink', K.IVORY)) + (1,)
                    n.inputs['Emission Strength'].default_value = LOOK['ink_glow']
                continue
            if mat.name.startswith('NC frosted') and n.type == 'BSDF_PRINCIPLED':
                if 'glass_spec' in LOOK:
                    n.inputs['Specular IOR Level'].default_value = LOOK['glass_spec']
                if 'glass_base' in LOOK:
                    n.inputs['Base Color'].default_value = tuple(LOOK['glass_base']) + (1,)
                if 'glass_rough' in LOOK:
                    n.inputs['Roughness'].default_value = LOOK['glass_rough']
                if 'glass_trans' in LOOK:              # how much light the frosted glass lets through (1 = all)
                    n.inputs['Transmission Weight'].default_value = LOOK['glass_trans']
                if 'glass_foot' in LOOK:               # the thick clear foot glows red, as on the real jar
                    nt = mat.node_tree
                    tc, sp = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ')
                    mr, mx = nt.nodes.new('ShaderNodeMapRange'), nt.nodes.new('ShaderNodeMix')
                    mr.interpolation_type = 'SMOOTHSTEP'
                    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = LOOK.get('foot_z', (0.0012, 0.0052))
                    mx.data_type = 'RGBA'
                    mx.inputs[6].default_value = tuple(LOOK['glass_foot']) + (1,)
                    mx.inputs[7].default_value = tuple(LOOK.get('glass_base', (0.1, 0.01, 0.02))) + (1,)
                    nt.links.new(tc.outputs['Object'], sp.inputs[0])
                    nt.links.new(sp.outputs['Z'], mr.inputs['Value'])
                    nt.links.new(mr.outputs['Result'], mx.inputs[0])
                    nt.links.new(mx.outputs[2], n.inputs['Base Color'])
            if mat.name.startswith('NC frosted') and n.type == 'VOLUME_ABSORPTION':
                n.inputs['Color'].default_value = LOOK['glass_abs'] + (1,)
                n.inputs['Density'].default_value = LOOK['glass_density']
    for o in parts:   # light reaches the cream through the frosted glass
        if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('NC frosted'):
            o.visible_shadow = False

    def only(light, objs, cname):
        coll = bpy.data.collections.get(cname) or bpy.data.collections.new(cname)
        for o in objs:
            if o.name not in coll.objects:
                coll.objects.link(o)
        light.light_linking.receiver_collection = coll

    def at(az, el, dist, z=zc):
        a, e = math.radians(az), math.radians(el)
        # azimuth 0 = the camera side (-Y), negative = camera left
        return (dist * math.cos(e) * math.sin(a), -dist * math.cos(e) * math.cos(a), z + dist * math.sin(e))

    L = LOOK
    tgt = (0, 0, zc)
    key_loc = at(L['key_az'], L['key_el'], L['key_dist'])
    warm = tuple(L.get('light_rgb', (1.0, 0.95, 0.90)))
    for li in (
        K.area_light('Key', key_loc, tgt, L['key_size'], 1.5 * L['key'], warm, spread=60),
        K.area_light('Strip L', at(L['strip_az'], 8, 0.22), tgt, (0.025, 0.26), 1.5 * L['strip'], warm, spread=40),
        K.area_light('Rim R', at(L['rim_az'], 14, 0.24), tgt, (0.025, 0.22), 1.5 * L['rim'], warm, spread=40),
        K.area_light('Top', (0.0, 0.02, zc + 0.30), tgt, (0.18, 0.10), 1.5 * L['top'], warm, spread=40),
        K.area_light('Fill', at(55, 10, 0.34), tgt, (0.30, 0.30), 1.5 * L['fill'], warm, spread=80),
    ):
        only(li, [o for o in parts if not any(o.name.endswith(' ' + x) for x in L.get('own', ()))], 'LL pack')
    if L.get('collar_card', 0) > 0:
        # polished collar (serum): soft cards only the collar sees, so it reads bright silver with a dark
        # band like the Codex frame (on the dark set a mirror otherwise reflects only red and black)
        col = [o for o in parts if o.name.endswith(' collar')]
        if col:
            cz = max(v.z for v in outline(col))
            li = K.area_light('Collar card', at(L.get('card_az', -55.0), L.get('card_el', 10.0), L.get('card_dist', 0.22), z=cz),
                              (0, 0, cz), tuple(L.get('card_size', (0.30, 0.40))), L['collar_card'], (1.0, 1.0, 1.0), spread=180)
            only(li, col, 'LL collar')
            if L.get('collar_card2', 0) > 0:     # a dimmer card back-right: the collar's right edge
                li = K.area_light('Collar card 2', at(L.get('card2_az', 110.0), L.get('card_el', 10.0), L.get('card_dist', 0.22), z=cz),
                                  (0, 0, cz), tuple(L.get('card_size', (0.30, 0.40))), L['collar_card2'], (1.0, 1.0, 1.0), spread=180)
                only(li, col, 'LL collar')
            if L.get('collar_card3', 0) > 0:     # a low card behind: the collar's top rim reads silver, not black
                li = K.area_light('Collar card 3', at(180.0, L.get('card3_el', 14.0), 0.24, z=cz), (0, 0, cz), (0.34, 0.12),
                                  L['collar_card3'], (1.0, 1.0, 1.0), spread=180)
                li.visible_camera = False
                only(li, col, 'LL collar')
    for i, b in enumerate(L.get('lights', ())):
        # extra lights for one part of the pack only (part = 'bottle', 'bulb', 'collar'): az, el, dist, size, power, colour
        objs = [o for o in parts if o.name.endswith(' ' + b['part'])]
        if objs:
            oz = [v.z for v in outline(objs)]
            pz = (max(oz) + min(oz)) / 2 + b.get('dz', 0)
            li = K.area_light('%s light %d' % (b['part'], i), at(b['az'], b['el'], b.get('dist', 0.34), z=pz), (0, 0, pz),
                              tuple(b['size']), b['power'] * b.get(framing, 1.0) * (1.0 if b.get('sheen') else L.get('gain', {}).get(framing, {}).get(b['part'], 1.0)),
                              tuple(b.get('rgb', warm)), spread=b.get('spread', 180))
            li.visible_diffuse = not b.get('sheen')        # a sheen light only shows as a soft gloss
            if b['part'] in L.get('direct', ()):       # sampled directly: with multiple importance a light's strength hangs on
                li.data.cycles.use_multiple_importance_sampling = False     # its neighbours, and their edges show as seams
            only(li, objs, 'LL ' + b['part'])
    if L.get('collar_wrap'):
        col = [o for o in parts if o.name.endswith(' collar')]
        if col:
            only(collar_wrap(L['collar_wrap'], sum(v.z for v in outline(col)) / len(outline(col)), L.get('wrap_h', 0.16),
                             L.get('wrap_tint', (1.0, 0.9, 0.88))), col, 'LL collar')
    if L.get('cap_wrap'):                       # the jar's satin metal lid: its soft vertical bands of light
        lid = [o for o in parts if o.name.endswith(' cap')]
        lz = [v.z for v in outline(lid)]
        only(collar_wrap(L['cap_wrap'], (max(lz) + min(lz)) / 2 + L.get('cap_wrap_dz', 0.0), L.get('cap_wrap_h', 0.16),
                         L.get('cap_wrap_tint', (1.0, 1.0, 1.0))), lid, 'LL lid')
    if L.get('cards'):                          # the tubes: tall studio cards (packs.tube_lights)
        P.tube_lights(L, parts, h, at, only, framing)
    # the light that casts the pack's shadow on the floor: at the key unless the product's look moves it
    # (higher = a shorter shadow, bigger = softer), as each Codex frame shows
    floor_loc = at(L.get('floor_az', L['key_az']), L.get('floor_el', L['key_el']), L.get('floor_dist', L['key_dist']))
    fsize = tuple(L.get('floor_size', L['key_size']))
    set_lights = [K.area_light('Key on set', floor_loc, (0.02, -0.03, 0), fsize, 9 * L['floor'], warm, spread=45)]
    if L.get('shadow_fill', 0) > 0:
        # the same light, which the pack never blocks: sets how dense the shadow is (fill / (key + fill))
        set_lights.append(K.area_light('Shadow fill', floor_loc, (0.02, -0.03, 0), fsize, 9 * L['floor'] * L['shadow_fill'],
                                       warm, spread=45))
    if L.get('floor_fill', 0) > 0:
        # a big soft light over the floor, which the pack never blocks: lifts the shadow far from the pack
        set_lights.append(K.area_light('Shadow fill top', (0.0, -0.20, zc + 0.45), (0.04, 0.02, 0), (0.9, 0.9),
                                       9 * L['floor_fill'], warm, spread=90))
    for li in (
        *set_lights,
        K.spot_light('Wall glow', (0.0, 0.03, 0.02), (0.0, 0.42, zc + L['glow_h']), 3 * L['glow'], L['glow_cone'],
                     1.0, 0.04, (1.0, 0.86, 0.80)),
        K.spot_light('Wall wash', (0.0, -0.05, zc + 0.06), (0.0, 0.42, zc + 0.08), 3 * L['wash'], 85.0,
                     1.0, 0.05, (1.0, 0.88, 0.84)),
    ):
        only(li, [set_ob], 'LL set')
        if li.name.startswith('Wall') or li.name.startswith('Shadow fill'):
            # the wall lights never throw the pack's shadow onto the wall
            li.light_linking.blocker_collection = bpy.data.collections['LL set']
    if PLATE:
        # the pack and its shadow only: the set catches the shadow and still bounces its red light
        # onto the pack, and the background comes from the approved Codex plate at composite time
        set_ob.is_shadow_catcher = True

    q = QUAL[QUALITY]
    K.render_settings(fr['w'] * q['ss'], fr['h'] * q['ss'], samples=q['spp'], noise=q['noise'],
                      device=os.environ.get('NC_DEVICE', 'GPU'), exposure=LOOK['expo'])
    sc = bpy.context.scene
    if q['ss'] > 1:
        for k, v in (('denoising_quality', 'HIGH'), ('denoising_prefilter', 'ACCURATE'), ('denoising_use_gpu', True)):
            try:
                setattr(sc.cycles, k, v)
            except Exception:
                pass
    sc.render.fps = FPS
    sc.render.resolution_percentage = int(os.environ.get('NC_SCALE', 100))   # for quick checks only
    if PLATE:
        sc.render.film_transparent = True
        sc.render.image_settings.file_format = 'PNG'
        sc.render.image_settings.color_mode = 'RGBA'
    # a product may carry its own share of the frame, measured on its Codex frame ('frame' in its look)
    cam = place_camera(sc, dict(fr, **LOOK.get('frame', {}).get(framing, {})), pts, hb, zc)
    box = LOOK.get('crop', {}).get(framing)
    if PLATE and box:
        # trace only the part of the frame that holds the pack and its shadow (left, right, top, bottom as
        # fractions): the rest is transparent anyway. The picture stays full size and pixel for pixel the same.
        rd = sc.render
        rd.use_border, rd.use_crop_to_border = True, False
        rd.border_min_x, rd.border_max_x = box[0], box[1]
        rd.border_min_y, rd.border_max_y = 1 - box[3], 1 - box[2]
    return sc, root, cam


def collar_wrap(stops, cz, height, tint, r=0.16, n=360):
    """A curved, softly graded card all around the polished collar, which only the collar sees: its brightness
    follows 'stops' [[azimuth, brightness], ...] (0 = camera, negative = left), so the metal shows clean
    gradients from edge to edge instead of the hard ends of flat cards."""
    import bisect
    az = [a for a, _ in stops]

    def level(a):
        i = min(max(bisect.bisect_right(az, a) - 1, 0), len(az) - 2)
        t = min(max((a - az[i]) / (az[i + 1] - az[i]), 0.0), 1.0)
        t = t * t * (3 - 2 * t)
        return stops[i][1] * (1 - t) + stops[i + 1][1] * t
    me = bpy.data.meshes.new('Collar wrap')
    vs, cols = [], []
    for i in range(n):
        a = -180.0 + 360.0 * i / n
        ra = math.radians(a)
        v = level(a)
        g = min(1.0, v)                                    # dim parts carry the set's warmth, bright parts are white
        c = [v * (tint[k] * (1 - g) + g) for k in range(3)]
        for z in (cz - height / 2, cz + height / 2):
            vs.append((r * math.sin(ra), -r * math.cos(ra), z))
            cols += c + [1.0]
    me.from_pydata(vs, [], [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1) for i in range(n)])
    me.color_attributes.new('glow', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', cols)
    m = bpy.data.materials.new('Collar wrap')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    at_, em, o = (nt.nodes.new(t) for t in ('ShaderNodeVertexColor', 'ShaderNodeEmission', 'ShaderNodeOutputMaterial'))
    at_.layer_name = 'glow'
    nt.links.new(at_.outputs['Color'], em.inputs['Color'])
    em.inputs['Strength'].default_value = 2.0 ** -LOOK['expo']      # so the stops read as brightness in the picture
    nt.links.new(em.outputs[0], o.inputs['Surface'])        # solid: the collar mirrors the card, never the floor behind it
    ob = bpy.data.objects.new('Collar wrap', me)
    me.materials.append(m)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_camera = ob.visible_shadow = ob.visible_diffuse = ob.visible_transmission = ob.visible_volume_scatter = False
    return ob


def outline(parts):
    """Points on the pack's surface, in world space, for framing."""
    bpy.context.view_layer.update()
    pts = []
    for o in parts:
        if o.type != 'MESH':
            continue
        vs = o.data.vertices
        stepv = max(1, len(vs) // 3000)
        mw = o.matrix_world
        pts += [mw @ vs[i].co for i in range(0, len(vs), stepv)]
    return pts


def place_camera(sc, fr, pts, hb, zc):
    """One camera distance per framing (the box height hb spans box_h of the frame), then a lens
    shift that centres this pack's outline at cy."""
    ref = [Vector((0, 0, zc - hb / 2)), Vector((0, 0, zc + hb / 2))]
    d = 0.5
    cam = K.camera((0, -d, zc), (0, 0, zc), lens=100, fstop=LOOK['fstop'])
    cd = cam.data
    cd.sensor_fit = 'AUTO'

    def measure(points):
        el = math.radians(LOOK['elev']) if 'elev' in LOOK else ELEV   # the jar is seen lower, as in its Codex frame
        cam.location = (0, -d * math.cos(el), zc + d * math.sin(el))
        K.look_at(cam, (0, 0, zc))
        bpy.context.view_layer.update()
        ys = [world_to_camera_view(sc, cam, p).y for p in points]
        return max(ys) - min(ys), 1 - (max(ys) + min(ys)) / 2

    for _ in range(8):
        h, _c = measure(ref)
        d *= h / fr['box_h']
    for _ in range(8):
        h, c = measure(pts)
        err = c - fr['cy']                              # >0: pack sits too low
        span = 1.0 if fr['h'] >= fr['w'] else fr['h'] / fr['w']   # shift is measured on the larger side
        cd.shift_y -= err * span
    h, c = measure(pts)
    xs = [world_to_camera_view(sc, cam, p).x for p in pts]
    front_y = min(p.y for p in pts)
    cd.dof.focus_distance = d + 0.6 * front_y         # focus just inside the front, the whole pack sharp
    print('FRAMING', fr['w'], fr['h'], 'pack h=%.3f w=%.3f centre=%.3f dist=%.3f shift=%.3f' %
          (h, max(xs) - min(xs), c, d, cd.shift_y))
    return cam


def folder_for(product, framing):
    if MODE in ('film', 'encode', 'finish'):
        return os.path.join(OUT, product, framing)
    return os.path.join(OUT, 'check', product, framing)   # checks never count as frames of the film


def mirror_of(f):
    """The sway angle at frame f equals the angle at frame N/2 - f: render one, copy the other."""
    if f <= N // 4 or f >= 3 * N // 4:
        return f
    return (N // 2 - f) % N


def render_frames(product, framing, frames):
    sc, root, cam = build(framing, product)
    folder = folder_for(product, framing)
    os.makedirs(folder, exist_ok=True)
    if MODE != 'film':
        for f in frames:
            p = os.path.join(folder, 'f_%04d.png' % f)
            if os.path.exists(p):
                os.remove(p)
    unique = sorted({mirror_of(f) for f in frames}) if MODE == 'film' else frames
    todo = [f for f in unique if not os.path.exists(os.path.join(folder, 'f_%04d.png' % f))]
    print('FRAMES', product, framing, 'to render:', len(todo), 'of', len(frames))
    t0 = time.time()
    for i, f in enumerate(todo):
        root.rotation_euler.z = SWAY * math.sin(math.tau * f / N)   # slow sway, seamless loop
        sc.render.filepath = os.path.join(folder, 'f_%04d.png' % f)
        t = time.time()
        bpy.ops.render.render(write_still=True)
        dt = time.time() - t
        left = (time.time() - t0) / (i + 1) * (len(todo) - i - 1)
        print('FRAME %s %s %04d  %.1fs  done %d/%d  about %.0f min left for this one' %
              (product, framing, f, dt, i + 1, len(todo), left / 60), flush=True)
        if MODE != 'film':
            for sfx, plates in PLATE_SETS:
                if os.path.exists(os.path.join(plates, 'plate_%s_%s.png' % (product, framing))):
                    _save(composite(sc.render.filepath, product, framing, seed=f, plates=plates),
                          os.path.join(folder, 'comp%s_%04d.png' % (sfx, f)))
    if MODE == 'film' and not PLATE:
        for f in frames:
            dst = os.path.join(folder, 'f_%04d.png' % f)
            if not os.path.exists(dst):
                src = os.path.join(folder, 'f_%04d.png' % mirror_of(f))
                try:
                    os.link(src, dst)          # the same picture: a hard link takes no extra disk space
                except OSError:
                    shutil.copyfile(src, dst)
        print('FRAMES', product, framing, 'complete:', len([f for f in frames if os.path.exists(
            os.path.join(folder, 'f_%04d.png' % f))]), 'of', len(frames), flush=True)


# ------------------------------------------------------------------ lay on the plate, encode
PLATES = os.path.join(ASSETS, 'plates')
# every film is finished on each background set present: the approved Codex crimson (plates/) and
# the same sets graded to the wall behind the model in the homepage banner (plates_banner/)
PLATE_SETS = [(sfx, d) for sfx, d in (('', PLATES), ('_banner', os.path.join(ASSETS, 'plates_banner'))) if os.path.isdir(d)]


def _load(path):
    import numpy as np
    im = bpy.data.images.load(path, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1]          # Blender stores rows bottom-up


def _save(arr, path):
    import numpy as np
    h, w = arr.shape[:2]
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :3] = arr
    im = bpy.data.images.new('c', w, h, alpha=False, float_buffer=False)
    im.pixels.foreach_set(rgba[::-1].ravel())
    im.filepath_raw = path
    im.file_format = 'PNG'
    im.save()
    bpy.data.images.remove(im)


def _lin(x):
    import numpy as np
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def _srgb(x):
    import numpy as np
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


_plate_cache = {}


def trim_crop(al, product, framing):
    """The denoiser leaves a dark hairline along the rim of the traced box (look key 'crop'): clear it.
    The box is empty there, so only the hairline goes; sides that lie on the picture's own edge are left."""
    import json
    p = os.path.join(ASSETS, 'look_%s.json' % product)
    box = json.load(open(p, encoding='utf-8')).get('look', {}).get('crop', {}).get(framing) if os.path.exists(p) else None
    if not box:
        return al
    h, w = al.shape[:2]
    k = max(2, round(6 * h / (2 * FRAMING[framing]['h'])))
    x0, x1, y0, y1 = round(box[0] * w), round(box[1] * w), round(box[2] * h), round(box[3] * h)
    if box[0] > 0:
        al[:, :x0 + k] = 0
    if box[1] < 1:
        al[:, x1 - k:] = 0
    if box[2] > 0:
        al[:y0 + k] = 0
    if box[3] < 1:
        al[y1 - k:] = 0
    return al


def composite(render_png, product, framing, seed=0, plates=PLATES):
    """The rendered pack + shadow (straight alpha) over the approved plate, in linear light. A render
    at twice the size is averaged down 2x2 (premultiplied), so edges and print stay clean."""
    import numpy as np
    key = (plates, product, framing)
    if key not in _plate_cache:
        _plate_cache[key] = _lin(_load(os.path.join(plates, 'plate_%s_%s.png' % (product, framing)))[..., :3])
    plate = _plate_cache[key]
    a = _load(render_png)
    al = trim_crop(a[..., 3:4].copy(), product, framing)
    pm = _lin(a[..., :3]) * al                # premultiplied, linear
    H, W = plate.shape[:2]
    h, w = a.shape[:2]
    if (h, w) == (2 * H, 2 * W):
        pm = pm.reshape(H, 2, W, 2, 3).mean((1, 3))
        al = al.reshape(H, 2, W, 2, 1).mean((1, 3))
    elif (h, w) != (H, W):                     # quick checks at a reduced size: shrink the plate instead
        ys = (np.arange(h) * H / h).astype(int)
        xs = (np.arange(w) * W / w).astype(int)
        plate = plate[ys][:, xs]
    out = _srgb(pm + plate * (1 - al))
    rng = np.random.default_rng(seed)          # fine grain, so the gradients never band
    return np.clip(out + rng.normal(0, 1.6 / 255, out.shape).astype(np.float32), 0, 1)


def finish(product, framing):
    """101 rendered frames -> 200 frames on each background set -> out/site/lumiryaa_<product>_<framing>[_banner].mp4"""
    src = folder_for(product, framing)
    missing = [f for f in range(N) if mirror_of(f) == f and not os.path.exists(os.path.join(src, 'f_%04d.png' % f))]
    if missing:
        print('FINISH', product, framing, 'skipped:', len(missing), 'frames still to render')
        return
    for sfx, plates in PLATE_SETS:
        finish_on(product, framing, src, sfx, plates)


def finish_on(product, framing, src, sfx, plates):
    dst = os.path.join(OUT, 'site', '%s_%s%s' % (product, framing, sfx))
    os.makedirs(dst, exist_ok=True)
    t = time.time()
    for f in sorted({mirror_of(f) for f in range(N)}):
        c = os.path.join(dst, 'c_%04d.png' % f)
        if not os.path.exists(c) or os.path.getmtime(c) < os.path.getmtime(os.path.join(src, 'f_%04d.png' % f)):
            _save(composite(os.path.join(src, 'f_%04d.png' % f), product, framing, seed=f, plates=plates), c)
    print('FINISH', product, framing + sfx, 'frames on the plate in %.0fs' % (time.time() - t), flush=True)
    fr = FRAMING[framing]
    sc = bpy.data.scenes.new('finish_%s_%s%s' % (product, framing, sfx))
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = fr['w'], fr['h'], 100
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, N
    sc.sequence_editor_create()
    strips = sc.sequence_editor.strips if hasattr(sc.sequence_editor, 'strips') else sc.sequence_editor.sequences
    st = strips.new_image('frames', os.path.join(dst, 'c_0000.png'), 1, 1)
    for f in range(1, N):
        st.elements.append('c_%04d.png' % mirror_of(f))
    st.frame_final_duration = N
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    im = sc.render.image_settings
    if hasattr(im, 'media_type'):
        im.media_type = 'VIDEO'
    im.file_format = 'FFMPEG'
    ff = sc.render.ffmpeg
    ff.format, ff.codec = 'MPEG4', 'H264'
    ff.constant_rate_factor = 'PERC_LOSSLESS'
    ff.ffmpeg_preset = 'BEST'
    ff.gopsize = FPS
    stem = 'lumiryaa_%s_%s%s_' % (product, framing, sfx)
    site = os.path.join(OUT, 'site')
    for x in os.listdir(site):
        if x.startswith(stem) and x.endswith('.mp4'):
            os.remove(os.path.join(site, x))
    sc.render.filepath = os.path.join(site, stem)
    bpy.ops.render.render(animation=True, scene=sc.name)
    made = [x for x in os.listdir(site) if x.startswith(stem) and x.endswith('.mp4')]
    for x in made:                              # lumiryaa_night_desk_0001-0200.mp4 -> lumiryaa_night_desk.mp4
        os.replace(os.path.join(site, x), os.path.join(site, stem[:-1] + '.mp4'))
    print('FINISH', product, framing + sfx, '->', os.path.join(site, stem[:-1] + '.mp4'), flush=True)


def encode(product, framing):
    """Frames -> MP4 master (H.264, near lossless) with Blender's built-in encoder."""
    folder = folder_for(product, framing)
    files = sorted(x for x in os.listdir(folder) if x.startswith('f_') and x.endswith('.png')) if os.path.isdir(folder) else []
    if len(files) < N:
        print('ENCODE', product, framing, 'skipped: only', len(files), 'of', N, 'frames')
        return
    fr = FRAMING[framing]
    sc = bpy.data.scenes.new('encode_%s_%s' % (product, framing))
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = fr['w'], fr['h'], 100
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, N
    sc.sequence_editor_create()
    strips = sc.sequence_editor.strips if hasattr(sc.sequence_editor, 'strips') else sc.sequence_editor.sequences
    st = strips.new_image('frames', os.path.join(folder, files[0]), 1, 1)
    for x in files[1:N]:
        st.elements.append(x)
    st.frame_final_duration = N
    sc.view_settings.view_transform = 'Standard'
    im = sc.render.image_settings
    if hasattr(im, 'media_type'):
        im.media_type = 'VIDEO'
    im.file_format = 'FFMPEG'
    ff = sc.render.ffmpeg
    ff.format, ff.codec = 'MPEG4', 'H264'
    ff.constant_rate_factor = 'PERC_LOSSLESS'
    ff.ffmpeg_preset = 'GOOD'
    ff.gopsize = FPS
    stem = 'lumiryaa_%s_%s_' % (product, framing)
    sc.render.filepath = os.path.join(OUT, stem)
    bpy.ops.render.render(animation=True, scene=sc.name)
    made = [x for x in os.listdir(OUT) if x.startswith(stem) and x.endswith('.mp4')]
    print('ENCODE', product, framing, '->', made)


products = PRODUCTS if PRODUCT == 'all' else [PRODUCT]
which = ['desk', 'phone'] if WHICH == 'both' else [WHICH]
print('BLENDER', bpy.app.version_string, 'MODE', MODE, 'PRODUCTS', products, 'QUALITY', QUALITY)
for pr in products:
    for fm in which:
        if MODE == 'still':
            render_frames(pr, fm, [0])
        elif MODE == 'test':
            render_frames(pr, fm, [0, N // 4])
        elif MODE == 'film':
            render_frames(pr, fm, list(range(N)))
        elif MODE == 'encode':
            encode(pr, fm)
        elif MODE == 'finish':
            finish(pr, fm)
print('ALL_DONE', MODE)
