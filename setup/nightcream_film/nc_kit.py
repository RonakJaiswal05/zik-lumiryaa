"""Night Cream film kit for Blender 5.x: the real jar, the red set, render settings.

Every shot script imports this so the jar is identical in every shot:

    import sys; sys.path.insert(0, KIT_DIR); import nc_kit as K
    K.reset()
    jar = K.build_jar(ASSETS)        # returns the empty that holds glass + cap + print
    K.build_red_set()                # red sweep, floor and the base light rig
    cam = K.camera((0, -0.48, 0.075), (0, 0, 0.026), lens=100)
    K.render_settings(1280, 720, samples=96)

Units are metres; the jar is real size (62 mm across, 53 mm tall).  The jar's
front (the product text side) faces -Y, i.e. towards a camera on the -Y side.
"""
import math

import bmesh
import bpy
from mathutils import Vector

MM = 0.001
BRAND_RED = (0.381, 0.021, 0.018)          # #A62825 in linear
GLASS_TOP, LID_FOOT, LID_TOP = 32.5, 33.45, 52.3      # mm above the table: glass shoulder, underside and top of the lid
IVORY = (0.72, 0.61, 0.41)                 # printed ink, warm ivory as on the real jar, sRGB ~ (220, 205, 172)


# ---------------------------------------------------------------- helpers
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _fillet(p0, corner, p1, r, n=6):
    """Points rounding the corner between segments p0->corner->corner->p1."""
    c = Vector(corner)
    a = (Vector(p0) - c).normalized()
    b = (Vector(p1) - c).normalized()
    ang = math.acos(max(-1, min(1, a.dot(b))))
    t = r / math.tan(ang / 2)
    s, e = c + a * t, c + b * t
    bis = (a + b).normalized()
    centre = c + bis * (r / math.sin(ang / 2))
    v0, v1 = s - centre, e - centre
    a0, a1 = math.atan2(v0.y, v0.x), math.atan2(v1.y, v1.x)
    d = a1 - a0
    while d > math.pi:
        d -= 2 * math.pi
    while d < -math.pi:
        d += 2 * math.pi
    return [(centre.x + r * math.cos(a0 + d * i / n), centre.y + r * math.sin(a0 + d * i / n)) for i in range(n + 1)]


def _profile(points):
    """points: list of (r, z) in mm, or ('f', radius) markers meaning 'round the previous corner'."""
    out = []
    pts = [p for p in points]
    i = 0
    res = []
    while i < len(pts):
        p = pts[i]
        if i + 1 < len(pts) and isinstance(pts[i + 1], tuple) and pts[i + 1][0] == 'f':
            r = pts[i + 1][1]
            prev = res[-1]
            nxt = pts[i + 2]
            res.extend(_fillet(prev, p, nxt, r))
            i += 2
            continue
        res.append(p)
        i += 1
    return res


def _lathe(name, prof_mm, segments=256):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = [bm.verts.new((r * MM, 0, z * MM)) for r, z in prof_mm]
    edges = [bm.edges.new((verts[i], verts[i + 1])) for i in range(len(verts) - 1)]
    bmesh.ops.spin(bm, geom=verts + edges, cent=(0, 0, 0), axis=(0, 0, 1),
                   angle=math.tau, steps=segments, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _mat(name):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    return m, nt, out


def _p(node, name, value):
    if name in node.inputs:
        node.inputs[name].default_value = value


# ---------------------------------------------------------------- the jar
def glass_material(label_path):
    m, nt, out = _mat('NC frosted red glass')
    L = nt.links
    glass = nt.nodes.new('ShaderNodeBsdfPrincipled')
    glass.name = 'glass'
    _p(glass, 'Base Color', (0.92, 0.30, 0.34, 1))
    _p(glass, 'Roughness', 0.52)
    _p(glass, 'IOR', 1.5)
    _p(glass, 'Transmission Weight', 1.0)
    vol = nt.nodes.new('ShaderNodeVolumeAbsorption')
    _p(vol, 'Color', (0.90, 0.05, 0.09, 1))
    _p(vol, 'Density', 230.0)
    L.new(vol.outputs[0], out.inputs['Volume'])

    ink = nt.nodes.new('ShaderNodeBsdfPrincipled')
    ink.name = 'ink'
    _p(ink, 'Base Color', IVORY + (1,))
    _p(ink, 'Roughness', 0.58)

    # wrap the label by angle around the jar axis (object space), so no UVs are needed
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sep.inputs[0])
    negy = nt.nodes.new('ShaderNodeMath'); negy.operation = 'MULTIPLY'; negy.inputs[1].default_value = -1
    L.new(sep.outputs['Y'], negy.inputs[0])
    ang = nt.nodes.new('ShaderNodeMath'); ang.operation = 'ARCTAN2'
    L.new(sep.outputs['X'], ang.inputs[0]); L.new(negy.outputs[0], ang.inputs[1])
    # u = frac((theta + 105deg) / 360deg)
    u1 = nt.nodes.new('ShaderNodeMath'); u1.operation = 'MULTIPLY_ADD'
    u1.inputs[1].default_value = 1 / math.tau; u1.inputs[2].default_value = 105 / 360
    L.new(ang.outputs[0], u1.inputs[0])
    u = nt.nodes.new('ShaderNodeMath'); u.operation = 'FRACT'
    L.new(u1.outputs[0], u.inputs[0])
    v = nt.nodes.new('ShaderNodeMath'); v.operation = 'DIVIDE'; v.inputs[1].default_value = 34 * MM
    L.new(sep.outputs['Z'], v.inputs[0])
    uv = nt.nodes.new('ShaderNodeCombineXYZ')
    L.new(u.outputs[0], uv.inputs[0]); L.new(v.outputs[0], uv.inputs[1])
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(label_path, check_existing=True)
    tex.image.colorspace_settings.name = 'Non-Color'
    tex.interpolation = 'Cubic'
    tex.extension = 'CLIP'
    L.new(uv.outputs[0], tex.inputs['Vector'])
    # only on the outside wall (radius > 30.5 mm)
    rad = nt.nodes.new('ShaderNodeVectorMath'); rad.operation = 'LENGTH'
    xy = nt.nodes.new('ShaderNodeCombineXYZ')
    L.new(sep.outputs['X'], xy.inputs[0]); L.new(sep.outputs['Y'], xy.inputs[1])
    L.new(xy.outputs[0], rad.inputs[0])
    outer = nt.nodes.new('ShaderNodeMath'); outer.operation = 'GREATER_THAN'; outer.inputs[1].default_value = 30.5 * MM
    L.new(rad.outputs['Value'], outer.inputs[0])
    mask = nt.nodes.new('ShaderNodeMath'); mask.operation = 'MULTIPLY'
    L.new(tex.outputs['Color'], mask.inputs[0]); L.new(outer.outputs[0], mask.inputs[1])
    mix = nt.nodes.new('ShaderNodeMixShader')
    L.new(mask.outputs[0], mix.inputs['Fac'])
    L.new(glass.outputs[0], mix.inputs[1]); L.new(ink.outputs[0], mix.inputs[2])
    # the ink stands a hair proud of the glass
    bump = nt.nodes.new('ShaderNodeBump'); _p(bump, 'Strength', 0.25); _p(bump, 'Distance', 0.00004)
    L.new(mask.outputs[0], bump.inputs['Height'])
    L.new(bump.outputs[0], ink.inputs['Normal'])
    L.new(mix.outputs[0], out.inputs['Surface'])
    return m


def cap_material():
    m, nt, out = _mat('NC anodised red cap')
    L = nt.links
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    _p(b, 'Base Color', (0.62, 0.026, 0.05, 1))
    _p(b, 'Metallic', 1.0)
    _p(b, 'Roughness', 0.50)
    _p(b, 'Coat Weight', 0.0)
    # bead-blasted finish: fine grain that sparkles a little in the highlight
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    _p(nz, 'Scale', 2600.0); _p(nz, 'Detail', 2.0)
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    bump = nt.nodes.new('ShaderNodeBump'); _p(bump, 'Strength', 0.06); _p(bump, 'Distance', 0.00002)
    L.new(nz.outputs['Fac'], bump.inputs['Height'])
    L.new(bump.outputs[0], b.inputs['Normal'])
    L.new(b.outputs[0], out.inputs['Surface'])
    return m


def cream_material():
    m, nt, out = _mat('NC cream')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    _p(b, 'Base Color', (0.93, 0.90, 0.84, 1))
    _p(b, 'Roughness', 0.45)
    nt.links.new(b.outputs[0], out.inputs['Surface'])
    return m


def build_jar(assets_dir, name='Jar'):
    """Glass base (with the label), anodised cap and the cream inside, parented to one empty."""
    label = assets_dir.rstrip('/\\') + '/label_mask.png'
    glass_prof = _profile([
        (0.0, 0.0), (31.0, 0.0), ('f', 3.0),              # heights and roundings measured on the jar photos
        (31.0, GLASS_TOP), ('f', 1.7),
        (27.2, GLASS_TOP), ('f', 0.4),
        (27.2, 40.0), ('f', 0.6),
        (24.2, 40.0), ('f', 0.6),
        (24.2, 9.0), ('f', 3.0),
        (0.0, 9.0),
    ])
    glass = _lathe(name + ' glass', glass_prof)
    glass.data.materials.append(glass_material(label))

    cap_prof = _profile([
        (0.0, LID_TOP - 1.8), (27.7, LID_TOP - 1.8), ('f', 0.5),
        (27.7, LID_FOOT), ('f', 0.3),
        (30.8, LID_FOOT), ('f', 0.25),
        (30.8, LID_TOP), ('f', 0.35),                      # a crisp edge that catches a thin line of light
        (0.0, LID_TOP),
    ])
    cap = _lathe(name + ' cap', cap_prof)
    cap.data.materials.append(cap_material())

    cream_prof = _profile([(0.0, 9.3), (23.9, 9.3), ('f', 2.5), (23.9, 36.0), ('f', 1.0), (0.0, 36.0)])
    cream = _lathe(name + ' cream', cream_prof, segments=96)
    cream.data.materials.append(cream_material())

    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    for ob in (glass, cap, cream):
        ob.parent = root
    root['glass'], root['cap'] = glass.name, cap.name
    return root


# ---------------------------------------------------------------- the red set
SET_RED = (0.235, 0.024, 0.024)   # a touch less saturated than #A62825: red bouncing off red walls saturates it back


def red_material(name='NC red set', value=1.0, rough=0.85):
    m, nt, out = _mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    _p(b, 'Base Color', tuple(c * value for c in SET_RED) + (1,))
    _p(b, 'Roughness', rough)
    _p(b, 'Specular IOR Level', 0.0)   # matte paper: any sheen turns into glare at the camera's grazing angle
    nt.links.new(b.outputs[0], out.inputs['Surface'])
    return m


def build_red_set(width=2.0, wall_y=0.42, cove=0.22, height=1.2):
    """Seamless red sweep: floor running into a curved wall behind the jar."""
    prof = [(y, 0.0) for y in (-1.5, wall_y - cove)]
    for i in range(1, 17):
        a = i / 16 * math.pi / 2
        prof.append((wall_y - cove + cove * math.sin(a), cove - cove * math.cos(a)))
    prof.append((wall_y, height))
    me = bpy.data.meshes.new('Sweep')
    bm = bmesh.new()
    rows = []
    for x in (-width / 2, width / 2):
        rows.append([bm.verts.new((x, y, z)) for y, z in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    for f in bm.faces:
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('Sweep', me)
    bpy.context.scene.collection.objects.link(ob)
    # normals must face the jar (up / towards -Y)
    me.calc_loop_triangles()
    if me.polygons[0].normal.z < 0:
        for p in me.polygons:
            p.flip()
    ob.data.materials.append(red_material())

    world = bpy.data.worlds.new('NC world')
    bpy.context.scene.world = world
    try:
        world.use_nodes = True
    except Exception:
        pass
    bg = world.node_tree.nodes.get('Background') or world.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs['Color'].default_value = (0.05, 0.004, 0.004, 1)
    bg.inputs['Strength'].default_value = 0.15
    out = world.node_tree.nodes.get('World Output') or world.node_tree.nodes.new('ShaderNodeOutputWorld')
    world.node_tree.links.new(bg.outputs[0], out.inputs['Surface'])
    return ob


def area_light(name, loc, target, size=(0.2, 0.2), energy=10.0, color=(1, 0.96, 0.92), spread=180):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.shape = 'RECTANGLE'
    ld.size, ld.size_y = size
    ld.energy = energy
    ld.color = color
    ld.spread = math.radians(spread)
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    look_at(ob, target)
    return ob


def spot_light(name, loc, target, energy=5.0, size_deg=30, blend=0.8, radius=0.02, color=(1, 0.95, 0.9)):
    ld = bpy.data.lights.new(name, 'SPOT')
    ld.energy = energy
    ld.spot_size = math.radians(size_deg)
    ld.spot_blend = blend
    ld.shadow_soft_size = radius
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    look_at(ob, target)
    return ob


def look_at(ob, target):
    d = Vector(target) - Vector(ob.location)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def base_lights(key=0.22, rim=0.4, glow=0.9):
    """The look of the proof still: soft key front-left, two rims behind, warm glow on the wall."""
    c = (0, 0, 0.026)
    L = {}
    L['key'] = area_light('Key', (-0.30, -0.13, 0.17), (0, 0, 0.05), (0.26, 0.20), 12 * key, (1.0, 0.98, 0.96), spread=30)
    L['fill'] = area_light('Fill', (0.30, -0.20, 0.07), c, (0.24, 0.24), 1.2 * key, (1.0, 0.98, 0.98), spread=45)
    L['rimL'] = area_light('Rim L', (-0.15, 0.13, 0.06), (0, 0, 0.03), (0.03, 0.16), 6 * rim, (1.0, 0.97, 0.95), spread=30)
    L['rimR'] = area_light('Rim R', (0.15, 0.13, 0.06), (0, 0, 0.03), (0.03, 0.16), 6 * rim, (1.0, 0.97, 0.95), spread=30)
    L['top'] = area_light('Top', (0.0, 0.02, 0.30), c, (0.20, 0.08), 5 * key, (1.0, 0.99, 0.98), spread=25)
    L['glow'] = spot_light('Wall glow', (0.0, 0.10, 0.06), (0.0, 0.42, 0.10), 9 * glow, 55, 1.0, 0.05, (1.0, 0.84, 0.78))
    return L


def camera(loc, target, lens=100, fstop=4.0, focus=None, name='Camera'):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cd.dof.focus_distance = focus if focus else (Vector(target) - Vector(loc)).length - 0.025
    cd.clip_start = 0.01
    ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    look_at(ob, target)
    bpy.context.scene.camera = ob
    return ob


# ---------------------------------------------------------------- render
def render_settings(w=1920, h=1080, samples=128, device='AUTO', noise=0.02, exposure=-1.0):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    cy = sc.cycles
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = noise
    cy.use_denoising = True
    try:
        cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    cy.max_bounces = 16
    cy.diffuse_bounces = 2
    cy.glossy_bounces = 6
    cy.transmission_bounces = 16
    cy.volume_bounces = 2
    cy.transparent_max_bounces = 8
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.blur_glossy = 0.6
    cy.sample_clamp_indirect = 8.0
    try:
        # Khronos PBR Neutral keeps product and brand colours true (AgX bleaches saturated red to salmon)
        sc.view_settings.view_transform = 'Khronos PBR Neutral'
        sc.render.film_transparent = False
    except Exception:
        sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_depth = '8'
    kind = use_gpu() if device != 'CPU' else 'CPU'
    print('CYCLES_DEVICE', kind)


def use_gpu():
    """Metal on a Mac (M-series), CUDA/OptiX elsewhere; falls back to CPU."""
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
    except KeyError:
        return 'CPU'
    for kind in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == kind]
            if devs:
                for d in prefs.devices:
                    d.use = d.type == kind
                bpy.context.scene.cycles.device = 'GPU'
                return kind
        except Exception:
            continue
    bpy.context.scene.cycles.device = 'CPU'
    return 'CPU'
