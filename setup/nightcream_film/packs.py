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


# ------------------------------------------------------------------ the two squeeze tubes
# Measured on 23 Dec from the client's packshots (ps_<pack>_front / _q / _high, 1400 px), in packshot
# pixels: 'y' is the image row there, 'foot' the row of the floor under the pack's axis, so a height
# above the floor is foot - y. 'k' turns packshot pixels into the ink map's pixels (<pack>_profile.json).
#   a = half width (front view);  b = half depth (from how much narrower the pack gets when turned 32.5 degrees)
TUBES = {
    # Velvet Melt Cleanser: straight sides, a thick seal with upright ribs, a round glossy flip-top cap
    # (inside the seal the body stays thinner than the groove floors, thick - depth, or it shows through the ribs)
    'cleanser': dict(
        k=0.988, foot=1239.0, top=131.0,
        a=[(150, 227.0), (172, 225.9), (200, 223.7), (260, 219.0), (340, 212.7), (460, 203.7), (580, 194.3), (700, 185.1),
           (820, 176.0), (940, 166.9), (1048, 158.9)],
        b=[(150, 1.0), (170, 1.5), (172.3, 2.0), (174, 6.6), (175, 8.1), (176.5, 10.65), (178, 13.0), (186, 24.0), (200, 36.0), (225, 47.5), (260, 56.0), (300, 62.0), (400, 73.0),
           (500, 82.5), (600, 92.0), (700, 101.0), (800, 110.0), (900, 118.5), (1000, 125.5), (1048, 127.5)],
        body_fillet=4.5,
        crimp=dict(kind='upright', half=231.6, y1=173.5, ribs=51, crest=2.6, thick=6.4, depth=4.2, corner=3.5, round=1.6),
        cap=dict(kind='flip', r=150.2, top=189.0, seam=61.0, gap=2.6, top_fillet=7.0, seam_fillet=3.2, foot_fillet=15.0,
                 notch=dict(w_top=31.5, w_bot=40.0, depth=22.0, y_top=7.0, tab_h=10.5, tab_d=17.0))),
    # Radiance Veil SPF 50: waisted sides, a thin seal with level ribs, a rounded shoulder, a plain oval satin cap
    'spf': dict(
        k=0.9353, foot=1256.7, top=86.0,
        a=[(130, 231.6), (137, 231.4), (146, 227.0), (160, 223.6), (180, 221.0), (200, 218.3), (240, 213.4), (300, 207.0),
           (400, 198.0), (500, 190.6), (600, 185.4), (700, 181.2), (800, 178.0), (900, 175.7), (1000, 173.8), (1052, 172.4),
           (1076, 172.0)],
        b=[(130, 1.2), (136, 1.7), (138, 2.6), (143, 9.0), (152, 21.0), (165, 36.0), (180, 49.0), (200, 60.0), (240, 70.5), (300, 78.5),
           (400, 90.0), (500, 98.5), (600, 105.0), (700, 109.8), (800, 113.0), (900, 115.5), (1000, 118.2), (1076, 119.5)],
        body_fillet=17.0,
        crimp=dict(kind='level', half=231.9, y1=141.0, ribs=6, first=92.0, pitch=6.37, crest=2.0, thick=4.6, depth=1.7, corner=2.2, round=1.0),
        cap=dict(kind='oval', a=157.4, b=100.5, top=180.6, top_fillet=5.0, foot_fillet=10.0)),
}


def _pchip(pts):
    """A smooth curve through points that never overshoots (monotone cubic)."""
    xs, ys = [float(p[0]) for p in pts], [float(p[1]) for p in pts]
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    dl = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [dl[0]] + [0.0] * (n - 2) + [dl[-1]]
    for i in range(1, n - 1):
        if dl[i - 1] * dl[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i])

    def f(x):
        x = min(max(x, xs[0]), xs[-1])
        i = 0
        while i < n - 2 and x > xs[i + 1]:
            i += 1
        t = (x - xs[i]) / h[i]
        return ((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i]
                + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])
    return f


def _smooth(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def _smin(a, b, r):
    """The smaller of two values with the corner between them rounded over r."""
    h = max(r - abs(a - b), 0.0) / r
    return min(a, b) - h * h * r * 0.25


def _smax(a, b, r):
    return -_smin(-a, -b, r)


def _skin(name, rows, unit, cap_first=True, cap_last=True):
    """Rows of points (closed rings, all the same length, in packshot pixels) skinned to a smooth mesh."""
    me = bpy.data.meshes.new(name)
    n = len(rows[0])
    verts = [(x * unit, y * unit, z * unit) for r in rows for x, y, z in r]
    faces = []
    for j in range(len(rows) - 1):
        for i in range(n):
            i2 = (i + 1) % n
            faces.append((j * n + i, j * n + i2, (j + 1) * n + i2, (j + 1) * n + i))
    for on, j in ((cap_first, 0), (cap_last, len(rows) - 1)):
        if on:
            c = [sum(p[k] for p in rows[j]) / n * unit for k in range(3)]
            verts.append(tuple(c))
            faces += [(j * n + i, j * n + (i + 1) % n, len(verts) - 1) for i in range(n)]
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _oval(a, b, z, n, p=0.5):
    """A ring: an ellipse (p = 0.5) or, for larger p, a flatter lens with sharper sides."""
    out = []
    for i in range(n):
        t = math.tau * i / n
        s = math.sin(t)
        out.append((a * math.cos(t), math.copysign(b * abs(s) ** (2 * p), s), z))
    return out


def _arc(r, n):
    """(inset, height) along a quarter round of radius r, from the wall (0, r) to the end face (r, 0)."""
    return [(r - r * math.cos(math.pi / 2 * i / n), r - r * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]


def _tube_skin(name, T, unit, n=224):
    """The sleeve: a flat, lens-shaped mouth inside the seal, swelling quickly to the filled oval at the cap."""
    fa, fb = _pchip(T['a']), _pchip(T['b'])
    y0, y1 = T['a'][0][0], T['a'][-1][0]
    r = T['body_fillet']
    ys, y = [], y0
    while y < y1 - r:
        ys.append(y)
        y += 1.5 if y < y0 + 45 else (3.0 if y < y0 + 90 else 8.0)
    rows = []
    for y in ys + [y1 - r]:
        s = (y - y0) / (y1 - y0)
        rows.append(_oval(fa(y), fb(y), T['foot'] - y, n, 0.5 + 0.10 * (1 - _smooth(0.0, 0.45, s))))
    for ins, h in _arc(r, 10)[1:]:                              # the rounded shoulder above the cap
        y = y1 - h
        rows.append(_oval(fa(y) - ins, fb(y) - ins, T['foot'] - y, n))
    return _skin(name, rows, unit)


def _seal(name, T, unit):
    """The welded seal: one slab, ribbed on both faces, its edges and corners rounded."""
    C = T['crimp']
    W, H0, H1 = C['half'], T['foot'] - C['y1'], T['foot'] - T['top']
    rnd, cor = C['round'], C['corner']
    ends = [0.0, 0.08, 0.3, 0.65, 1.0]
    if C['kind'] == 'upright':
        nx, per = C['ribs'] * 20, 2 * W / C['ribs']
        xs = [-W + rnd * e for e in ends] + [-W + 2 * W * i / nx for i in range(4, nx - 3)] + [W - rnd * e for e in reversed(ends)]
        zs = [H0 + rnd * e for e in ends] + [H0 + 3 + (H1 - H0 - 6) * i / 24 for i in range(25)] + [H1 - rnd * e for e in reversed(ends)]

        def rib(x, z):
            if W - abs(x) < 0.75 * per:                         # the plain border at both ends
                return 1.0
            u = abs(2 * ((x + W) / per % 1.0) - 1)              # 0 on the crest, 1 in the groove
            return 1 - u ** C['crest']                          # broad, softly rounded crests; grooves without a floor that could catch light
    else:
        per, zt = C['pitch'], T['foot'] - C['first']            # the first rib's height; the rest follow below it
        z_last = zt - (C['ribs'] - 0.5) * per
        nz = int(C['ribs'] * 20)
        zs = [H0 + rnd * e for e in ends] + [H0 + 1.5 + (z_last - H0 - 1.5) * i / 8 for i in range(8)]
        zs += [z_last + (H1 - rnd - z_last) * i / nz for i in range(nz)] + [H1 - rnd * e for e in reversed(ends)]
        xs = [-W + rnd * e for e in ends] + [-W + 2.0, -W + 3.2, -W + 4.4]
        xs += [-W + 6 + (2 * W - 12) * i / 24 for i in range(25)] + [W - 4.4, W - 3.2, W - 2.0] + [W - rnd * e for e in reversed(ends)]

        def rib(x, z):
            if z > z_last:
                r = 1 - abs(2 * (((zt - z) / per + 0.5) % 1.0) - 1) ** C['crest']       # as above: soft crests, grooves without a floor
            else:                                               # the plain band under the ribs lies back and runs into the tube
                r = 0.22 * _smooth(0.0, 1.8, z_last - z) * (1 - 0.8 * (z_last - z) / (z_last - H0))
            return 1 - (1 - r) * _smooth(0.0, 3.0, W - abs(x) - 1.2)      # the grooves stop just short of the ends
    side = _pchip(T['a']) if C['kind'] == 'level' else (lambda y: W)
    front, back = [], []
    for z in zs:
        ez = min(z - H0, H1 - z)
        cut = cor - math.sqrt(max(cor * cor - max(cor - (H1 - z), 0.0) ** 2, 0.0)) if H1 - z < cor else 0.0
        rf, rb = [], []
        for x in xs:
            ex = W - abs(x)
            e = min(ex, ez)
            q = 1.0 if e >= rnd else math.sqrt(max(1 - (1 - e / rnd) ** 2, 0.0))
            t = max((C['thick'] - C['depth'] * (1 - rib(x, z))) * q, 0.0)
            xx = x * (min(W, side(T['foot'] - z)) - cut) / W        # the lower corners follow the tube's outline
            rf.append((xx, -t, z)); rb.append((xx, t, z))
        front.append(rf); back.append(rb)
    # one closed ring per row: along the front, back along the rear
    rows = [f + list(reversed(bk)) for f, bk in zip(front, back)]
    return _skin(name, rows, unit, False, False)


def _oval_cap(name, C, unit, n=256):
    rows = [_oval(C['a'] - i - 4, C['b'] - i - 4, C['top'], n) for i in (60, 20)]
    for ins, h in reversed(_arc(C['top_fillet'], 8)):
        rows.append(_oval(C['a'] - ins, C['b'] - ins, C['top'] - h, n))
    z0, z1 = C['foot_fillet'], C['top'] - C['top_fillet']
    rows += [_oval(C['a'], C['b'], z1 + (z0 - z1) * i / 6, n) for i in range(1, 6)]
    for ins, h in _arc(C['foot_fillet'], 12):
        rows.append(_oval(C['a'] - ins, C['b'] - ins, h, n))
    rows.append(_oval(C['a'] - 40, C['b'] - 40, 0.0, n))
    return [_skin(name, rows, unit)]


def _flip_cap(name, C, unit):
    """The flip-top: a lid with the thumb recess, a hairline seam, the base with its little catch, a dark core in the seam."""
    R, N = C['r'], C['notch']
    ang = math.radians(27)
    off = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.6, 4.3, 5.2, 6.1, 7.0, 7.8, 8.6, 9.6, 11.0]
    lean = N['depth'] / (N['w_bot'] - N['w_top'])          # the recess's side walls lean out: a straight wedge on each side

    def ring(ro, z, notch):
        """One level of a part: a circle of radius ro, with the recess cut in the front (-Y) when asked."""
        edge = ro * math.sin(ang)
        if notch:
            t = (z - (C['seam'])) / (C['top'] - C['seam'])      # 0 at the seam, 1 at the top
            w = N['w_bot'] + (N['w_top'] - N['w_bot']) * t
            zt = C['top'] - N['y_top']
            D = N['depth'] * max((zt - z) / (zt - C['seam']), 0.0) if z < zt else -30.0
        else:
            w, D = N['w_bot'], -30.0
        xs = sorted({round(w + s * o, 4) for o in off for s in (1, -1)} | {w * i / 8.0 for i in range(7)}
                    | {w + 11.0 + (edge - w - 11.0) * i / 5.0 for i in range(1, 6)})
        xs = [-x for x in reversed(xs) if x > 0] + [x for x in xs]
        out = []
        for x in xs:
            tc = ro - math.sqrt(max(ro * ro - x * x, 0.0))          # how far the round wall falls back here
            wall = ro - math.sqrt(max(ro * ro - w * w, 0.0)) + (w - abs(x)) * lean
            y = -(ro - _smax(tc, _smin(D, wall, 1.6), 1.6))
            out.append((x, y, z))
        m = 150
        for i in range(1, m):
            th = ang + (math.tau - 2 * ang) * i / m              # on round the back
            out.append((ro * math.sin(th), -ro * math.cos(th), z))
        return out

    def inner(row, k):                                            # a smaller copy of a row, for the flat ends
        return [(x * k, y * k, z) for x, y, z in row]

    lid_z0 = C['seam'] + C['gap'] / 2
    tf, sf = C['top_fillet'], C['seam_fillet']
    rows = [ring(R - tf - 3, C['top'], False)]
    rows.insert(0, inner(rows[0], 0.6))
    for ins, h in reversed(_arc(tf, 9)):
        rows.append(ring(R - ins, C['top'] - h, True))
    z1, z0 = C['top'] - tf, lid_z0 + sf
    rows += [ring(R, z1 + (z0 - z1) * i / 40.0, True) for i in range(1, 40)]
    for ins, h in _arc(sf, 7):
        rows.append(ring(R - ins, lid_z0 + h, True))
    rows.append(ring(R - 12, lid_z0, True))
    lid = _skin(name + ' lid', rows, unit)

    bz = C['seam'] - C['gap'] / 2
    rows = [ring(R - sf - 4, bz, False)]
    rows.insert(0, inner(rows[0], 0.6))
    for ins, h in reversed(_arc(sf, 7)):
        rows.append(ring(R - ins, bz - h, False))
    ff = C['foot_fillet']
    rows += [ring(R, bz - sf + (ff - bz + sf) * i / 6.0, False) for i in range(1, 6)]
    for ins, h in _arc(ff, 14):
        rows.append(ring(R - ins, h, False))
    rows.append(inner(rows[-1], 0.6))
    base = _skin(name + ' base', rows, unit)

    core = _skin(name + ' core', [_oval(R - 7, R - 7, z, 96) for z in (bz - 1, lid_z0 + 1)], unit, False, False)

    # the catch in the recess: a small ramp rising from the base's edge, its corners rounded
    hw, top = N['w_bot'] - 3.0, N['tab_h']
    us = [0.0, 0.12, 0.25, 0.4, 0.55, 0.7, 0.8, 0.86, 0.91, 0.95, 0.98, 1.0, 1.04, 1.1, 1.3, 1.6]
    xs = [-hw + 2 * hw * i / 60.0 for i in range(61)]
    grid = []
    for x in xs:
        side = _smooth(0.0, 9.0, hw - abs(x))
        yc = math.sqrt((R - sf - 0.5) ** 2 - x * x)
        col = []
        for u in us:
            prof = u if u < 0.8 else 1.0 - 0.2 * max(1 - (u - 0.8) / 0.3, 0.0) ** 2      # ramp, then rounded over
            col.append((x, -(yc - N['tab_d'] * u), bz - 0.6 + (top + 0.6) * prof * side))
        grid.append(col)
    verts = [(x * unit, y * unit, z * unit) for c in grid for x, y, z in c]
    m = len(us)
    faces = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(len(xs) - 1) for j in range(m - 1)]
    me = bpy.data.meshes.new(name + ' catch')
    me.from_pydata(verts, [], faces)
    for f in me.polygons:
        f.use_smooth = True
    me.update()
    catch = bpy.data.objects.new(name + ' catch', me)
    bpy.context.scene.collection.objects.link(catch)
    return [lid, base, core, catch]


def tube_parts(pack, mpp):
    """-> sleeve, seal, [cap parts] of a tube, at real size, standing on its cap, the front to -Y."""
    T = TUBES[pack]
    unit = T['k'] * mpp                                           # metres per packshot pixel
    body = _tube_skin(pack + ' tube', T, unit)
    seal = _seal(pack + ' seal', T, unit)
    C = T['cap']
    caps = _flip_cap(pack + ' cap', C, unit) if C['kind'] == 'flip' else _oval_cap(pack + ' cap', C, unit)
    return body, seal, caps


def _soft_card(ld, su, sv, tilt=0.0):
    """Feathered edges, like a real soft box: su, sv = the share of the width and height each edge takes to fade in;
    tilt (-1..1) makes one side of the card brighter than the other."""
    ld.use_nodes = True
    nt = ld.node_tree
    em = next(n for n in nt.nodes if n.type == 'EMISSION')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Parametric'], sep.inputs[0])

    def math_node(op, a, b=None):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    def fade(sock, soft):
        e = math_node('SUBTRACT', 0.5, math_node('ABSOLUTE', math_node('SUBTRACT', sock, 0.5)))    # 0 at the edge, 0.5 mid
        m = nt.nodes.new('ShaderNodeMapRange'); m.interpolation_type = 'SMOOTHERSTEP'
        m.inputs['From Min'].default_value, m.inputs['From Max'].default_value = 0.0, max(soft, 0.001)
        nt.links.new(e, m.inputs['Value'])
        return m.outputs['Result']
    k = math_node('MULTIPLY', fade(sep.outputs['X'], su), fade(sep.outputs['Y'], sv))
    if tilt:
        k = math_node('MULTIPLY', k, math_node('ADD', 1.0 - tilt, math_node('MULTIPLY', sep.outputs['X'], 2.0 * tilt)))
    nt.links.new(k, em.inputs['Strength'])


def _front_only(ld, root, a, b):
    """The light's strength follows the turn of the pack (root, about z): full below a degrees, none from b degrees on."""
    e, a, b = ld.energy, math.radians(a), math.radians(b)
    d = ld.driver_add('energy').driver
    v = d.variables.new(); v.name = 'r'; v.type = 'SINGLE_PROP'
    v.targets[0].id = root; v.targets[0].data_path = 'rotation_euler[2]'
    d.expression = '%.9g * (1 - smoothstep(%.9g, %.9g, abs(r)))' % (e, a, b)
    if not d.is_simple_expression:            # anything Blender cannot work out by itself would need scripts to be allowed
        raise RuntimeError('front light: ' + d.expression)


def tube_lights(L, parts, h, at, only, framing=None):
    """The studio cards of a tube's look (assets/look_<pack>.json, look.cards), as in the packshot studio: tall soft
    boxes placed by angle around the pack (az, 0 = camera, negative = left), seen as clean upright reflections.
      on: cap (= lid + catch) | body (= tube + seal) | pack;  w: width in degrees;  z: [low, high] in pack heights (below 0 is fine: the floor
      does not block them), or el, h, zt: a raised card at el degrees, h degrees tall, aimed at zt pack heights;
      rad: brightness of the card (its size does not change it);  rgb, dist (m), spread (degrees);
      see: both | diffuse (lights the colour, never seen as a reflection) | glossy (a reflection only);
      soft: [u, v, tilt], see _soft_card;
      front: [a, b]: a light for the front view only: full while the pack is turned less than a degrees either way,
      faded out by b degrees. It follows the angle, not the frame number, so mirrored frames stay the same picture."""
    out = []
    groups = {'pack': [o for o in parts if o.type == 'MESH']}
    for g in ('cap', 'tube', 'seal'):
        groups[g] = [o for o in groups['pack'] if (' ' + g) in o.name]
    groups['body'] = groups['tube'] + groups['seal']
    groups['catch'] = [o for o in groups['cap'] if o.name.endswith(' catch')]
    groups['lid'] = [o for o in groups['cap'] if o not in groups['catch']]

    def mirror(objs):
        nodes = [n for o in objs for m in o.data.materials if m and m.use_nodes for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
        return bool(nodes) and max(n.inputs['Roughness'].default_value for n in nodes) < 0.1

    for i, c in enumerate(L.get('cards', [])):
        if not c.get('rad'):
            continue
        dist = c.get('dist', 0.20)
        w = 2 * dist * math.tan(math.radians(c['w'] / 2))
        if 'el' in c:                                             # a raised card, tilted down at the pack
            zm = c.get('zt', 0.5) * h
            z0, z1 = zm, zm + 2 * dist * math.tan(math.radians(c['h'] / 2))
            loc = at(c['az'], c['el'], dist, z=zm)
        else:
            z0, z1 = c['z'][0] * h, c['z'][1] * h
            zm = (z0 + z1) / 2
            loc = at(c['az'], 0, dist, z=zm)
        li = K.area_light('Card %d %s' % (i, c['on']), loc, (0, 0, zm), (w, z1 - z0), c['rad'] * c.get(framing, 1.0) * math.pi * w * (z1 - z0),
                          tuple(c.get('rgb', (1.0, 0.96, 0.92))), spread=c.get('spread', 180))
        li.visible_camera = False
        see = c.get('see', 'both')                                # a card may light the paint only, or be a reflection only
        li.visible_diffuse, li.visible_glossy = see != 'glossy', see != 'diffuse'
        if see == 'diffuse' or not mirror(groups[c['on']]):
            # sampled one way only: otherwise a card's strength leans on its neighbours and their edges show as
            # faint seams. A near-mirror part needs the other way too, or it would lose its reflections.
            li.data.cycles.use_multiple_importance_sampling = False
        if c.get('soft'):
            _soft_card(li.data, *c['soft'])
        if c.get('front'):
            _front_only(li.data, parts[0], *c['front'])
        only(li, groups[c['on']], 'LL ' + c['on'])
        # the pack shades itself, the floor never blocks a card; 'block': cap lets a card shine past the sleeve
        g = c.get('block', 'pack')
        blk = bpy.data.collections.get('LL block ' + g)
        if blk is None:
            blk = bpy.data.collections.new('LL block ' + g)
            for o in groups[g]:
                blk.objects.link(o)
        li.light_linking.blocker_collection = blk
        out.append(li)
    return out


def _printed_material(name, d, mpp, assets, pack, base, rough, coat=0.0, crimp_from_z=None, spec=0.22, ink_rough=0.55,
                      ink_spec=None, ink_mul=None, coat_rough=0.25, sheen=None, grain=None):
    """The pack's own colour, with the mock-up's artwork printed on the front half."""
    m, nt, out = K._mat(name)
    L = nt.links
    body = nt.nodes.new('ShaderNodeBsdfPrincipled')
    K._p(body, 'Base Color', tuple(base) + (1,))
    K._p(body, 'Roughness', rough)
    K._p(body, 'Coat Weight', coat)
    K._p(body, 'Coat Roughness', coat_rough)
    K._p(body, 'Specular IOR Level', spec)     # soft-touch matte: little sheen
    ink = nt.nodes.new('ShaderNodeBsdfPrincipled')
    K._p(ink, 'Roughness', ink_rough)
    if ink_spec is not None:
        K._p(ink, 'Specular IOR Level', ink_spec)
    if sheen:                                  # soft-touch lacquer: a velvet glow at grazing angles
        K._p(body, 'Sheen Weight', sheen[0]); K._p(body, 'Sheen Roughness', sheen[1])
        K._p(body, 'Sheen Tint', tuple(sheen[2]) + (1,))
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
    if ink_mul is not None:
        mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = tuple(ink_mul)
        L.new(tex.outputs['Color'], mul.inputs[0]); L.new(mul.outputs[0], ink.inputs['Base Color'])
    else:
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
    if grain:                                  # the fine tooth of a soft-touch lacquer: size (m) and height (m)
        nz = nt.nodes.new('ShaderNodeTexNoise'); K._p(nz, 'Scale', 1.0 / grain[0]); K._p(nz, 'Detail', 1.0)
        L.new(tc.outputs['Object'], nz.inputs['Vector'])
        gb = nt.nodes.new('ShaderNodeBump'); K._p(gb, 'Strength', 1.0); K._p(gb, 'Distance', grain[1])
        L.new(nz.outputs['Fac'], gb.inputs['Height'])
        L.new(gb.outputs[0], body.inputs['Normal'])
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


def _plain(name, base, rough, metallic=0.0, coat=0.0, sss=0.0, spec=None, coat_rough=None):
    m, nt, out = K._mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    K._p(b, 'Base Color', tuple(base) + (1,))
    K._p(b, 'Roughness', rough)
    K._p(b, 'Metallic', metallic)
    K._p(b, 'Coat Weight', coat)
    if spec is not None:
        K._p(b, 'Specular IOR Level', spec)
    if coat_rough is not None:
        K._p(b, 'Coat Roughness', coat_rough)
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
        # shapes measured from the client's packshots (see TUBES); the ink map keeps its own frame in <pack>_profile.json
        body, crimp, caps = tube_parts(pack, mpp)
        body.data.materials.append(_printed_material(pack + ' tube', d, mpp, assets, pack, col['body'],
                                                     ov.get('body_rough', 0.62), coat=ov.get('body_coat', 0.0),
                                                     spec=ov.get('body_spec', 0.22), ink_rough=ov.get('ink_rough', 0.55),
                                                     ink_spec=ov.get('ink_spec'), ink_mul=ov.get('ink_mul'),
                                                     coat_rough=ov.get('body_coat_rough', 0.25), sheen=ov.get('body_sheen'), grain=ov.get('body_grain')))
        crimp.data.materials.append(_plain(pack + ' crimp', ov.get('crimp', col['body']), ov.get('crimp_rough', 0.45),
                                           spec=ov.get('crimp_spec', 0.4)))
        capm = _plain(pack + ' cap', col['cap'], ov.get('cap_rough', 0.14), coat=ov.get('cap_coat', 0.6),
                      spec=ov.get('cap_spec'), coat_rough=ov.get('cap_coat_rough'))
        for c in caps:
            c.data.materials.append(capm)
        parts = [body, crimp] + caps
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
