# Lumiryaa counter scene: the real serum pack (profile and print taken from the approved packshot) on a
# wooden counter against a lime-plaster wall, lit by a sun through a jaali screen.
# blender -b --factory-startup -P scene.py -- <mood> <shot> <W> <H> <spp> <out.png> <label.png> <jaali.png>
import bpy, bmesh, math, sys, time
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
MOOD, SHOT, W, H, SPP, OUT, LABEL, JAALI = a[0], a[1], int(a[2]), int(a[3]), int(a[4]), a[5], a[6], a[7]
S = 0.09 / 1813                     # metres per pixel of the 2000 px packshot
YB = 1880                           # packshot row of the bottle's base
def P(r, y): return (r * S, (YB - y) * S)
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + .055) / 1.055) ** 2.4 if v > .04045 else v / 12.92 for v in c) + (1,)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------- helpers ----------
def mat(name, **k):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    for key, v in k.items(): b.inputs[key].default_value = v
    return m

def lathe(name, prof, mat_, loc=(0, 0, 0), steps=128, sub=2, rot=None):
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=steps, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    ob.location = loc
    if rot: ob.rotation_euler = rot
    if sub: ob.modifiers.new('sub', 'SUBSURF').levels = sub; ob.modifiers['sub'].render_levels = sub
    ob.data.materials.append(mat_)
    return ob

def box(name, size, loc, mat_, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); ob = bpy.context.object; ob.name = name
    ob.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel: m = ob.modifiers.new('bev', 'BEVEL'); m.width = bevel; m.segments = 4
    ob.data.materials.append(mat_)
    return ob

def look(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()

# ---------- materials ----------
RED = lin('#A62825')
m_glass_red = mat('coated red glass', **{'Base Color': RED, 'Roughness': .4, 'Coat Weight': .25, 'Coat Roughness': .3})
nt = m_glass_red.node_tree; N = nt.nodes; L = nt.links
bsdf = N['Principled BSDF']
pr = N.new('ShaderNodeBsdfPrincipled'); pr.inputs['Roughness'].default_value = .3
img = N.new('ShaderNodeTexImage'); img.image = bpy.data.images.load(LABEL); img.extension = 'CLIP'
tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
R0 = 364 * S; Z0, Z1 = (YB - 1780) * S, (YB - 860) * S
u = N.new('ShaderNodeMapRange'); u.inputs[1].default_value = -R0; u.inputs[2].default_value = R0; L.new(sep.outputs[0], u.inputs[0])
v = N.new('ShaderNodeMapRange'); v.inputs[1].default_value = Z0; v.inputs[2].default_value = Z1; L.new(sep.outputs[2], v.inputs[0])
cmb = N.new('ShaderNodeCombineXYZ'); L.new(u.outputs[0], cmb.inputs[0]); L.new(v.outputs[0], cmb.inputs[1]); L.new(cmb.outputs[0], img.inputs[0])
L.new(img.outputs['Color'], pr.inputs['Base Color'])
nrm = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Normal'], nrm.inputs[0])
front = N.new('ShaderNodeMapRange'); front.inputs[1].default_value = -.15; front.inputs[2].default_value = -.45; L.new(nrm.outputs[1], front.inputs[0])
fac = N.new('ShaderNodeMath'); fac.operation = 'MULTIPLY'; L.new(img.outputs['Alpha'], fac.inputs[0]); L.new(front.outputs[0], fac.inputs[1])
mix = N.new('ShaderNodeMixShader'); L.new(fac.outputs[0], mix.inputs[0]); L.new(bsdf.outputs[0], mix.inputs[1]); L.new(pr.outputs[0], mix.inputs[2])
L.new(mix.outputs[0], N['Material Output'].inputs[0])

m_chrome = mat('chrome', **{'Base Color': (.92, .92, .94, 1), 'Metallic': 1.0, 'Roughness': .1})
m_rubber = mat('white rubber', **{'Base Color': (.86, .85, .83, 1), 'Roughness': .5, 'Subsurface Weight': .15})
m_glass = mat('glass', **{'Base Color': (1, 1, 1, 1), 'Transmission Weight': 1.0, 'Roughness': .02, 'IOR': 1.47})
m_amber = mat('amber serum', **{'Base Color': (1.0, .3, .025, 1), 'Transmission Weight': 1.0, 'Roughness': .0, 'IOR': 1.45})
m_brass = mat('brass', **{'Base Color': (.86, .56, .26, 1), 'Metallic': 1.0, 'Roughness': .28})
m_powder = mat('kumkum powder', **{'Base Color': lin('#9b1a14'), 'Roughness': .95})

def wood():
    m = mat('counter wood', **{'Roughness': .3, 'Coat Weight': .35, 'Coat Roughness': .12})
    n = m.node_tree.nodes; l = m.node_tree.links
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 45, 1)
    wv = n.new('ShaderNodeTexWave'); wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = 6; wv.inputs['Distortion'].default_value = 12; wv.inputs['Detail'].default_value = 6
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 40
    rp = n.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = lin('#2e1309'); rp.color_ramp.elements[1].color = lin('#8f552d')
    l.new(tc.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], wv.inputs[0]); l.new(wv.outputs['Fac'], rp.inputs[0])
    l.new(rp.outputs[0], n['Principled BSDF'].inputs['Base Color'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .08; l.new(wv.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs[0], n['Principled BSDF'].inputs['Normal'])
    return m

def plaster():
    m = mat('lime plaster', **{'Roughness': .88})
    n = m.node_tree.nodes; l = m.node_tree.links
    tc = n.new('ShaderNodeTexCoord')
    n1 = n.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 9; n1.inputs['Detail'].default_value = 8
    rp = n.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = lin('#7d1f18'); rp.color_ramp.elements[1].color = lin('#b43a26')
    n2 = n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 140; n2.inputs['Detail'].default_value = 10; n2.inputs['Roughness'].default_value = .7
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .002
    l.new(tc.outputs['Object'], n1.inputs[0]); l.new(tc.outputs['Object'], n2.inputs[0]); l.new(n1.outputs['Fac'], rp.inputs[0])
    l.new(rp.outputs[0], n['Principled BSDF'].inputs['Base Color']); l.new(n2.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs[0], n['Principled BSDF'].inputs['Normal'])
    return m

def jaali_mat():
    m = bpy.data.materials.new('jaali'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    for x in list(n): n.remove(x)
    out = n.new('ShaderNodeOutputMaterial'); tr = n.new('ShaderNodeBsdfTransparent'); df = n.new('ShaderNodeBsdfDiffuse')
    df.inputs['Color'].default_value = (0.02, 0.02, 0.02, 1)
    im = n.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(JAALI); im.image.colorspace_settings.name = 'Non-Color'
    uv = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 1)
    l.new(uv.outputs['UV'], mp.inputs[0]); l.new(mp.outputs[0], im.inputs[0])
    mx = n.new('ShaderNodeMixShader'); l.new(im.outputs['Color'], mx.inputs[0]); l.new(df.outputs[0], mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs[0])
    return m

# ---------- set ----------
box('counter', (1.4, .6, .05), (0, .05, -.025), wood(), bevel=.004)
box('wall', (1.6, .02, .9), (0, .23, .3), plaster())

# ---------- the serum ----------
bottle = [P(0, 1880), P(250, 1879), P(310, 1873), P(340, 1862), P(356, 1846), P(362, 1826), P(363.5, 1800), P(363.5, 880),
          P(363, 868), P(354, 843), P(328, 818), P(272, 793), P(214, 776), P(190, 766), P(178, 750), P(176, 700), P(182, 695),
          P(182, 681), P(170, 673), P(140, 673), P(138, 760), P(0, 760)]
lathe('bottle', bottle, m_glass_red)

collar = [P(0, 731), P(205, 731), P(211, 727), P(213, 700), P(214, 470), P(211, 464), P(150, 462), P(0, 462)]
bulb = [P(0, 462), P(139, 462), P(140, 455), P(137, 440), P(129, 418), P(120, 395), P(113, 370), P(110, 345), P(109, 330), P(109, 192),
        P(106, 167), P(100, 142), P(91, 128), P(80, 117), P(66, 104), P(48, 91), P(28, 74), P(0, 67)]
tip_len = 1150
pip_out = [P(0, 731 + tip_len), P(22, 731 + tip_len), P(26, 731 + tip_len - 20), P(62, 731 + tip_len - 170), P(62, 731), P(0, 731)]
liq = [P(0, 731 + tip_len - 8), P(18, 731 + tip_len - 22), P(50, 731 + tip_len - 175), P(50, 731 + 520), P(0, 731 + 520)]

parts = []
parts.append(lathe('collar', collar, m_chrome, sub=1))
parts.append(lathe('bulb', bulb, m_rubber))
if SHOT == 'B':
    parts.append(lathe('pipette', pip_out, m_glass, sub=1))
    parts.append(lathe('pipette serum', liq, m_amber, sub=1))
    zt = (YB - (731 + tip_len)) * S
    drop = [(0, 0), (22 * S, 0), (17 * S, -16 * S), (30 * S, -42 * S), (56 * S, -74 * S), (70 * S, -106 * S), (72 * S, -132 * S),
            (64 * S, -164 * S), (42 * S, -188 * S), (0, -197 * S)]
    parts.append(lathe('drop', [(r, zt + z) for r, z in drop], m_amber))
    lift = .078; tilt = math.radians(7)
    piv = bpy.data.objects.new('dropper', None); sc.collection.objects.link(piv)
    for o in parts: o.parent = piv
    piv.location = (.002, -.004, lift); piv.rotation_euler = (0, tilt, 0)

# ---------- props (soft, behind) ----------
bowl = [(0, 0), (.03, 0), (.04, .006), (.046, .02), (.047, .026), (.043, .026), (.039, .012), (.028, .006), (0, .006)]
lathe('brass bowl', bowl, m_brass, loc=(-.135, .11, 0))
bpy.ops.mesh.primitive_uv_sphere_add(radius=.038, location=(-.135, .11, .016)); pw = bpy.context.object; pw.scale = (1, 1, .32)
pw.data.materials.append(m_powder); bpy.ops.object.shade_smooth()
flask = [(0, .001), (.04, .001), (.042, .006), (.03, .07), (.013, .1), (.013, .135), (.016, .138), (.016, .142), (.011, .142), (.011, .1),
         (.028, .07), (.039, .007), (0, .004)]
fk = lathe('flask', flask, m_glass, loc=(.158, .15, 0), sub=1); fk.scale = (.75, .75, .75)
fo2 = lathe('flask oil', [(0, .005), (.038, .005), (.034, .03), (0, .03)], m_amber, loc=(.158, .15, 0), sub=1); fo2.scale = (.75, .75, .75)

# ---------- light ----------
moods = {
    'morning': dict(d=(-.85, -.45, .28), k=5600, s=3.2, ang=2.5, wc=(.55, .62, .78), ws=.32, fill=.5),
    'warm':    dict(d=(-.55, -.65, .5), k=3900, s=6.0, ang=.8, wc=(.8, .62, .48), ws=.22, fill=.45),
    'noon':    dict(d=(-.25, -.5, .83), k=6000, s=7.5, ang=.6, wc=(.75, .78, .85), ws=.25, fill=.3),
    'night':   dict(d=(-.5, -.6, .6), k=9000, s=.35, ang=1.0, wc=(.05, .07, .16), ws=.6, fill=0),
}
M = moods[MOOD]
sd = Vector(M['d']).normalized()
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = M['s']; sun.angle = math.radians(M['ang'])
sun.use_nodes = False
def kelvin(k):
    t = k / 100
    r = 255 if t <= 66 else 329.7 * (t - 60) ** -.1332
    g = 99.47 * math.log(t) - 161.1 if t <= 66 else 288.1 * (t - 60) ** -.0755
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5 * math.log(t - 10) - 305)
    return tuple(min(1, max(0, c / 255)) for c in (r, g, b))
sun.color = kelvin(M['k'])
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
so.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()

bpy.ops.mesh.primitive_plane_add(size=1, location=(0, .2, .215), rotation=(math.radians(90), 0, 0))
jp = bpy.context.object; jp.name = 'jaali screen'; jp.scale = (.6, .45, 1)
jp.data.materials.append(jaali_mat())
jp.visible_camera = False; jp.visible_glossy = False; jp.visible_transmission = False

wd = bpy.data.worlds.new('world'); sc.world = wd; wd.use_nodes = True
bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = M['wc'] + (1,); bg.inputs[1].default_value = M['ws']

if M['fill']:
    fl = bpy.data.lights.new('fill', 'AREA'); fl.energy = M['fill']; fl.size = .35; fl.color = (1, .93, .86)
    fo = bpy.data.objects.new('fill', fl); sc.collection.objects.link(fo); fo.location = (.3, -.42, .2); look(fo, (0, 0, .05))
rim = bpy.data.lights.new('rim', 'AREA'); rim.energy = .35 if MOOD != 'night' else .15; rim.size = .12; rim.color = (1, .8, .6)
ro = bpy.data.objects.new('rim', rim); sc.collection.objects.link(ro); ro.location = (.2, .22, .16); look(ro, (0, 0, .05))
if MOOD == 'night':
    lp = bpy.data.lights.new('lamp', 'SPOT'); lp.energy = 3.2; lp.spot_size = math.radians(70); lp.spot_blend = .9
    lp.shadow_soft_size = .03; lp.color = kelvin(2600)
    lo = bpy.data.objects.new('lamp', lp); sc.collection.objects.link(lo); lo.location = (.16, -.12, .26); look(lo, (-.01, .02, .03))

# ---------- camera ----------
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.sensor_width = 36; cd.dof.use_dof = True
if SHOT == 'A':
    cam.location = (0, -.52, .058); look(cam, (0, 0, .047)); cd.lens = 80; cd.dof.focus_distance = .52; cd.dof.aperture_fstop = 11
else:
    cam.location = (.0, -.30, .09); look(cam, (.003, 0, .074)); cd.lens = 100; cd.dof.focus_distance = .293; cd.dof.aperture_fstop = 8

# ---------- render ----------
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = W; r.resolution_y = H; r.resolution_percentage = 100
r.filepath = OUT; r.image_settings.file_format = 'PNG'
cy = sc.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
cy.max_bounces = 10; cy.transmission_bounces = 10; cy.glossy_bounces = 4; cy.diffuse_bounces = 3
cy.caustics_reflective = False; cy.caustics_refractive = False; cy.blur_glossy = 1.0
vs = sc.view_settings
vs.view_transform = 'AgX'
for lk in ('AgX - Medium High Contrast', 'Medium High Contrast'):
    try: vs.look = lk; break
    except Exception: pass
vs.exposure = {'morning': .1, 'warm': 0, 'noon': -.2, 'night': .4}[MOOD]
t0 = time.time()
bpy.ops.render.render(write_still=True)
print('RENDER_SECONDS', round(time.time() - t0, 1), MOOD, SHOT, W, H, SPP)
