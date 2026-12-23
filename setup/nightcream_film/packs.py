"""The other three LUMIRYAA packs in 3D, built from the approved mock-ups (prep_packs.py):
Velvet Melt Cleanser (tube), Radiance Veil SPF 50 (tube), Velvet Radiance Serum (dropper bottle).

The outline comes from the mock-up row by row; the printed artwork is projected onto the
front of the pack from the mock-up itself, as ivory and gold ink over the pack's own red.
Every pack is scaled to the same height as the Night Cream jar (53 mm), so all four share
one light set-up and one camera and look the same on screen.
"""
import json
import math
import os

import bmesh
import bpy

import nc_kit as K

JAR_H = 0.053
# The crimson set bounces red onto the packs: measured on 22 Dec, a pack here receives about
# (1.5, 1.0, 0.92) times the light of the mock-up studio, per channel. The paint is the packshot
# colour divided by that, so on screen each pack reads the colour of the approved mock-up.
LIGHT_HERE = (1.25, 1.0, 0.95)
BRAND_RED = (0.381, 0.021, 0.019)          # #A62825 in linear light


def _load(assets, name):
    d = json.load(open(os.path.join(assets, '%s_profile.json' % name)))
    if d['kind'] == 'dropper':                # the serum: measured parts, see _serum
        return d, d['mm_per_px'] / 1000.0, None, None
    prof = d['profile']
    ys = [p[0] for p in prof]
    rs = [p[1] for p in prof]
    mpp = d['mm_per_px'] / 1000.0           # metres per pixel

    def r_at(y):                              # half width (m) at image row y
        if y <= ys[0]:
            return rs[0] * mpp
        if y >= ys[-1]:
            return rs[-1] * mpp
        for i in range(len(ys) - 1):
            if ys[i] <= y <= ys[i + 1]:
                t = (y - ys[i]) / max(1, ys[i + 1] - ys[i])
                return (rs[i] + t * (rs[i + 1] - rs[i])) * mpp
        return rs[-1] * mpp

    def z_at(y):                              # height above the foot (m)
        return (d['bot'] - y) * mpp
    return d, mpp, r_at, z_at


def _lathe_rows(name, r_at, z_at, y0, y1, step=4, segments=128):
    """A round part from image rows y0..y1 (top to bottom), closed on the axis at both ends."""
    pts = [(0.0, z_at(y0) * 1000)]
    for y in list(range(y0, y1, step)) + [y1]:
        pts.append((r_at(y) * 1000, z_at(y) * 1000))
    pts.append((0.0, z_at(y1) * 1000))
    return K._lathe(name, pts, segments=segments)


def _curve(pts, n=10):
    """A smooth line through measured outline points (centripetal Catmull-Rom), n steps between each pair."""
    P = [tuple(map(float, p)) for p in pts]
    P = [tuple(2 * a - b for a, b in zip(P[0], P[1]))] + P + [tuple(2 * a - b for a, b in zip(P[-1], P[-2]))]
    out = []
    for p0, p1, p2, p3 in zip(P, P[1:], P[2:], P[3:]):
        t = [0.0]
        for a, b in ((p0, p1), (p1, p2), (p2, p3)):
            t.append(t[-1] + max(1e-6, math.dist(a, b)) ** 0.5)
        for i in range(n):
            u = t[1] + (t[2] - t[1]) * i / n
            mix = lambda a, b, ta, tb: tuple((x * (tb - u) + y * (u - ta)) / (tb - ta) for x, y in zip(a, b))  # noqa: E731,B023
            a1, a2, a3 = mix(p0, p1, t[0], t[1]), mix(p1, p2, t[1], t[2]), mix(p2, p3, t[2], t[3])
            out.append(mix(mix(a1, a2, t[0], t[2]), mix(a2, a3, t[1], t[3]), t[1], t[2]))
    return out + [P[-2]]


def _serum(d, mpp, pack):
    """Bottle, collar and bulb from the outline measured on the client's packshot (radius, row)."""
    mm = mpp * 1000
    foot = d['foot_row']

    def pt(r, y):
        return (max(0.0, r) * mm, (foot - y) * mm)
    R, fr = d['bottle'][0][0], d['foot_r']
    arc = [pt(R - fr + fr * math.sin(a), foot - fr + fr * math.cos(a)) for a in [math.pi / 2 * i / 16 for i in range(17)]]
    side = [pt(*p) for p in d['bottle']]               # traced finely, already smooth
    bottle = K._lathe(pack + ' bottle', [(0.0, 0.0)] + arc + side[1:] + [pt(0, d['bottle'][-1][1])], segments=256)
    cr, c0, c1 = d['collar']
    collar = K._lathe(pack + ' collar', K._profile([
        pt(0, c1), pt(cr, c1), ('f', 0.45), pt(cr, c0), ('f', 0.70), pt(0, c0)]), segments=256)
    bulb = K._lathe(pack + ' bulb', [pt(0, d['bulb'][0][1] + 4)] + [pt(*p) for p in d['bulb']], segments=192)
    return bulb, collar, bottle


def _tube_body(name, d, r_at, z_at, segments=96):
    """Squeeze tube standing on its cap, flattening to the crimp at the top.
    Depth measured from the side view of the client's 360 video: just above the cap the tube is
    0.79 as deep as it is wide, thinning to the crimp as depth = 0.033 + 0.756 * s^0.67 (s: 0 at the
    crimp, 1 at the shoulder), in units of the shoulder width."""
    top, shoulder = d['parts']['body']
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    a0 = r_at(shoulder)
    rows = list(range(top, shoulder, 6)) + [shoulder]
    rings = []
    for y in rows:
        a = r_at(y)
        s = (y - top) / float(shoulder - top)                # 0 at the crimp, 1 at the shoulder
        b = min(a0 * (0.033 + 0.756 * s ** 0.67), a)
        z = z_at(y)
        ring = []
        for i in range(segments):
            th = math.tau * i / segments
            # a soft superellipse: rounder than an ellipse, as a filled tube is
            c, s = math.cos(th), math.sin(th)  # noqa: E741
            x = a * math.copysign(abs(c) ** 0.92, c)
            yy = b * math.copysign(abs(s) ** 0.92, s)
            ring.append(bm.verts.new((x, yy, z)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(segments):
            j = (i + 1) % segments
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(rings[0])))     # the crimp edge
    bm.faces.new(rings[-1])                    # hidden inside the cap
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _printed_material(name, d, mpp, assets, pack, base, rough, coat=0.0, crimp_from_z=None, spec=0.22, ink_rough=0.55):
    """The pack's own colour, with the mock-up's artwork printed on the front half."""
    m, nt, out = K._mat(name)
    L = nt.links
    body = nt.nodes.new('ShaderNodeBsdfPrincipled')
    K._p(body, 'Base Color', tuple(base) + (1,))
    K._p(body, 'Roughness', rough)
    K._p(body, 'Coat Weight', coat)
    K._p(body, 'Coat Roughness', 0.25)
    K._p(body, 'Specular IOR Level', spec)     # soft-touch matte: little sheen
    ink = nt.nodes.new('ShaderNodeBsdfPrincipled')
    K._p(ink, 'Roughness', ink_rough)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sep.inputs[0])
    # u = (x / mpp + cx) / img_w ;  v = 1 - (bot - z / mpp) / img_h
    u1 = nt.nodes.new('ShaderNodeMath'); u1.operation = 'MULTIPLY_ADD'
    u1.inputs[1].default_value = 1.0 / (mpp * d['img_w']); u1.inputs[2].default_value = d['cx'] / d['img_w']
    L.new(sep.outputs['X'], u1.inputs[0])
    v1 = nt.nodes.new('ShaderNodeMath'); v1.operation = 'MULTIPLY_ADD'
    v1.inputs[1].default_value = 1.0 / (mpp * d['img_h']); v1.inputs[2].default_value = 1.0 - d['bot'] / d['img_h']
    L.new(sep.outputs['Z'], v1.inputs[0])
    uv = nt.nodes.new('ShaderNodeCombineXYZ')
    L.new(u1.outputs[0], uv.inputs[0]); L.new(v1.outputs[0], uv.inputs[1])
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(os.path.join(assets, '%s_ink.png' % pack), check_existing=True)
    tex.interpolation = 'Cubic'
    tex.extension = 'CLIP'
    L.new(uv.outputs[0], tex.inputs['Vector'])
    L.new(tex.outputs['Color'], ink.inputs['Base Color'])
    # printed on the front half only (the mock-up shows the front)
    front = nt.nodes.new('ShaderNodeMath'); front.operation = 'LESS_THAN'; front.inputs[1].default_value = 0.0
    L.new(sep.outputs['Y'], front.inputs[0])
    mask = nt.nodes.new('ShaderNodeMath'); mask.operation = 'MULTIPLY'
    L.new(tex.outputs['Alpha'], mask.inputs[0]); L.new(front.outputs[0], mask.inputs[1])
    mix = nt.nodes.new('ShaderNodeMixShader')
    L.new(mask.outputs[0], mix.inputs['Fac'])
    L.new(body.outputs[0], mix.inputs[1]); L.new(ink.outputs[0], mix.inputs[2])
    bump = nt.nodes.new('ShaderNodeBump'); K._p(bump, 'Strength', 0.2); K._p(bump, 'Distance', 0.00004)
    L.new(mask.outputs[0], bump.inputs['Height'])
    L.new(bump.outputs[0], ink.inputs['Normal'])
    if crimp_from_z is not None:
        # the ribbed crimp seal at the top of the tube
        wave = nt.nodes.new('ShaderNodeTexWave'); wave.wave_type = 'BANDS'; wave.bands_direction = 'X'
        K._p(wave, 'Scale', 1.0 / (0.0011 * 6.283)); K._p(wave, 'Distortion', 0.0)
        L.new(tc.outputs['Object'], wave.inputs['Vector'])
        above = nt.nodes.new('ShaderNodeMath'); above.operation = 'GREATER_THAN'; above.inputs[1].default_value = crimp_from_z
        L.new(sep.outputs['Z'], above.inputs[0])
        rib = nt.nodes.new('ShaderNodeMath'); rib.operation = 'MULTIPLY'
        L.new(wave.outputs['Fac'], rib.inputs[0]); L.new(above.outputs[0], rib.inputs[1])
        b2 = nt.nodes.new('ShaderNodeBump'); K._p(b2, 'Strength', 0.5); K._p(b2, 'Distance', 0.0003)
        L.new(rib.outputs[0], b2.inputs['Height'])
        L.new(b2.outputs[0], body.inputs['Normal'])
    L.new(mix.outputs[0], out.inputs['Surface'])
    return m


def _plain(name, base, rough, metallic=0.0, coat=0.0, sss=0.0):
    m, nt, out = K._mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    K._p(b, 'Base Color', tuple(base) + (1,))
    K._p(b, 'Roughness', rough)
    K._p(b, 'Metallic', metallic)
    K._p(b, 'Coat Weight', coat)
    if sss:
        K._p(b, 'Subsurface Weight', sss)
    nt.links.new(b.outputs[0], out.inputs['Surface'])
    return m


def build_pack(assets, pack, ov=None):
    """ov: per-product look overrides (assets/look_<pack>.json, 'pack' part)."""
    ov = ov or {}
    d, mpp, r_at, z_at = _load(assets, pack)
    # every pack is printed in the brand red, #A62825; the caps are the same red, moulded glossy
    col = dict(body=ov.get('body', BRAND_RED), cap=ov.get('cap', [c * 0.9 for c in BRAND_RED]))
    root = bpy.data.objects.new(pack, None)
    bpy.context.scene.collection.objects.link(root)
    parts = []
    if d['kind'] == 'tube':
        body = _tube_body(pack + ' tube', d, r_at, z_at)
        crimp_z = z_at(d['parts']['crimp'][1])
        body.data.materials.append(_printed_material(pack + ' tube', d, mpp, assets, pack, col['body'],
                                                     ov.get('body_rough', 0.62), coat=ov.get('body_coat', 0.0),
                                                     crimp_from_z=crimp_z, spec=ov.get('body_spec', 0.22),
                                                     ink_rough=ov.get('ink_rough', 0.55)))
        c0, c1 = d['parts']['cap']
        cap = _lathe_rows(pack + ' cap', r_at, z_at, c0, c1)
        cap.data.materials.append(_plain(pack + ' cap', col['cap'], ov.get('cap_rough', 0.14), coat=ov.get('cap_coat', 0.6)))
        parts = [body, cap]
    else:
        bulb, collar, bottle = _serum(d, mpp, pack)
        bulb.data.materials.append(_plain(pack + ' bulb', ov.get('bulb', (0.86, 0.85, 0.83)), ov.get('bulb_rough', 0.6)))
        # satin silver: on the dark red set a mirror finish would only reflect red and read black
        collar.data.materials.append(_plain(pack + ' collar', ov.get('collar', (0.95, 0.95, 0.96)), ov.get('collar_rough', 0.24),
                                            metallic=1.0))
        bottle.data.materials.append(_printed_material(pack + ' bottle', d, mpp, assets, pack, col['body'],
                                                       ov.get('body_rough', 0.62), coat=ov.get('body_coat', 0.0),
                                                       spec=ov.get('body_spec', 0.22), ink_rough=ov.get('ink_rough', 0.55)))
        parts = [bulb, collar, bottle]
    for ob in parts:
        ob.parent = root
    s = JAR_H / (d['height_mm'] / 1000.0)
    root.scale = (s, s, s)
    return root
