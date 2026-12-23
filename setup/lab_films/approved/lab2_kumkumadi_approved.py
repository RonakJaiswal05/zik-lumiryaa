"""LUMIRYAA "From leaf to lab", pair 2: 4% Kumkumadi -> 1% Cica exosomes.

t = 0   a heavy drop of kumkumadi oil in the dish, fine saffron threads suspended in it at different depths
change  the colour clears from the centre outward (a radial absorption volume), the threads thin and dissolve
        from their tips as the clearing reaches them, small vesicles come into being behind it
t = 1   the same drop, a crystal-clear serum holding a calm suspension of pearly, double-walled vesicles

The bead is one closed liquid volume (a Young-Laplace drop) that dips a hair into the dish floor, so that no
faces coincide. Everything else floats inside it. pose(L, t) depends on t only.
"""
import math

import bpy
import numpy as np
from mathutils import Vector, noise

MM = 0.001
SPAN = (0.265, 0.93, 5)      # the part of t in which things move, and the still frames at the end
R_MAX = 34.4                 # mm, widest radius of the bead
ASPECT = 25.2 / 34.4         # height / widest radius
CONTACT = 78.0               # contact angle, degrees
WET_R = 34.2                 # mm: inside this radius oil and glass touch, and nothing reflects between them
DIP = 0.06                   # mm the bead reaches into the glass, to avoid coincident faces
IOR_OIL = 1.465
ZK = 1.9                     # the drop is wide and low: heights count more in 'distance from the centre'
RIM = (16, 21, 45)            # vesicles that would show as flecks on the outline
S = {}                       # everything pose() needs


# the card behind the drop at t = 0, 0.5 and 1: level and colour of its wide part (the red room, upside down in the
# upper half of the drop) and of its hot spot, then the height and half-height of that spot and the wide part's top
WIDE = ((0.36, (1.0, 0.66, 0.50)), (0.40, (1.0, 0.36, 0.28)), (0.30, (1.0, 0.215, 0.165)))
SPOT = ((1.9, (1.0, 0.90, 0.80)), (1.7, (1.0, 0.86, 0.72)), (1.12, (1.0, 0.715, 0.555)))
FORM = ((0.070, 0.085, 0.34), (0.066, 0.080, 0.40), (0.036, 0.074, 0.85))


# ================================================================ numbers
def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def step(x, a, b):
    return smooth((x - a) / (b - a))


# the clearing: a front that travels from the bead's centre outward (in units of the bead's radius)
def front(t):
    return -0.30 + 1.65 * float(np.clip((t - 0.06) / 0.76, 0, 1))


def gain(t):
    """What is left of the colour outside the front: the oil also thins as a whole."""
    return 1.0 - 0.55 * float(step(t, 0.28, 0.85)) - 0.45 * float(step(t, 0.58, 0.92))


# ================================================================ the bead
def _drop_profile(bond, n=2400):
    """Young-Laplace sessile drop with apex radius 1, down to the contact angle: r, z (z down from the apex)."""
    r, z, phi = 1e-6, 0.0, 1e-6
    ds = 6.0 / n
    end = math.radians(CONTACT)
    out = [(0.0, 0.0)]
    while phi < end and len(out) < 40000:
        def f(r, z, p):
            return math.cos(p), math.sin(p), 2.0 + bond * z - (math.sin(p) / r if r > 1e-5 else 1.0)
        k1 = f(r, z, phi)
        k2 = f(r + ds / 2 * k1[0], z + ds / 2 * k1[1], phi + ds / 2 * k1[2])
        r, z, phi = r + ds * k2[0], z + ds * k2[1], phi + ds * k2[2]
        out.append((r, z))
    return np.array(out)


def _profile():
    lo, hi = 0.0, 6.0
    for _ in range(30):
        b = (lo + hi) / 2
        p = _drop_profile(b, 1200)
        if p[-1, 1] / p[:, 0].max() > ASPECT:
            lo = b
        else:
            hi = b
    p = _drop_profile(b)
    k = R_MAX / p[:, 0].max()
    r, z = p[:, 0] * k, (p[-1, 1] - p[:, 1]) * k       # z up from the dish floor
    return r, z


class Bead:
    """The liquid's surface as a distance from an inner point C, in millimetres."""

    def __init__(self, floor):
        r, z = _profile()
        self.h = z[0]
        self.r, self.z = r, z
        self.c = np.array([0.0, 0.0, floor + self.h * 0.42])
        self.floor = floor
        self.psi = np.arctan2(r, z - self.h * 0.42)    # 0 at the apex, grows down to the contact line
        self.rho = np.hypot(r, z - self.h * 0.42)

    @staticmethod
    def wobble(th):
        """A real drop is never a perfect figure of revolution."""
        return 1 + 0.012 * np.cos(2 * th + 0.7) + 0.007 * np.cos(3 * th - 1.1) + 0.0035 * np.cos(5 * th + 2.0)

    def dist(self, p):
        """> 0 outside, < 0 inside (radially, mm). p: (..., 3) in mm."""
        d = np.asarray(p, float) - self.c
        rr = np.hypot(d[..., 0], d[..., 1])
        psi = np.arctan2(rr, d[..., 2])
        th = np.arctan2(d[..., 1], d[..., 0])
        k = 1 + (self.wobble(th) - 1) * np.clip(np.sin(psi), 0, 1) ** 2
        return np.sqrt((d ** 2).sum(-1)) - np.interp(psi, self.psi, self.rho) * k

    def surface(self, seg=1152, rings=480):   # fine: the oil is a lens, and coarser facets put teeth on the thread reflections
        s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(self.r), np.diff(self.z)))])
        u = np.concatenate([np.linspace(0, s[-1] - 4, rings + 1)[1:-1], s[-1] - 4 * np.linspace(1, 0, 44) ** 1.4])
        r, z = np.interp(u, s, self.r), np.interp(u, s, self.z)
        r = r + 1.5 * np.exp(-z / 0.75)                # the oil wets the glass: a fine meniscus at the contact line
        th = np.linspace(0, math.tau, seg, endpoint=False)
        w = self.wobble(th)[None, :]
        sp = np.clip(r / R_MAX, 0, 1)[:, None] ** 2
        k = 1 + (w - 1) * sp
        # the contact line itself wanders a little more than the body above it
        k = k + 0.007 * (np.sin(7 * th + 0.4) + 0.7 * np.sin(11 * th + 2.2))[None] * np.exp(-z / 1.6)[:, None]
        x = r[:, None] * k * np.cos(th)[None]
        y = r[:, None] * k * np.sin(th)[None]
        zz = np.repeat(z[:, None], seg, 1) + self.floor
        v = np.stack([x, y, zz], -1)
        low = v[-1:].copy()
        low[..., 2] = self.floor - DIP                 # the contact line carries on a hair into the glass
        v = np.concatenate([v, low], 0)
        n = v.shape[0]
        verts = np.concatenate([[[0, 0, self.floor + self.h]], v.reshape(-1, 3), [[0, 0, self.floor - DIP]]])
        faces = []
        idx = lambda i, j: 1 + i * seg + (j % seg)
        for j in range(seg):
            faces.append((0, idx(0, j), idx(0, j + 1)))
            faces.append((idx(n - 1, j + 1), idx(n - 1, j), len(verts) - 1))
        for i in range(n - 1):
            for j in range(seg):
                faces.append((idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)))
        return verts, faces, n, seg


def _mesh(name, verts, faces, mat, smooth_faces=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata((np.asarray(verts) * MM).tolist(), [], faces)
    if smooth_faces:
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    me.materials.append(mat)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _nodes(L, name):
    return L.K._mat(name)


def _math(nt, op, a=None, b=None, c=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _value(nt, name, v=0.0):
    n = nt.nodes.new('ShaderNodeValue')
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def _maprange(nt, x, a, b, c=0.0, d=1.0, kind='SMOOTHSTEP'):
    n = nt.nodes.new('ShaderNodeMapRange')
    n.interpolation_type = kind
    for i, v in enumerate((x, a, b, c, d)):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


# absorption per metre: 50 mm of oil lets through nearly all the red, about 30 % of the green, 2 % of the blue
OIL_ABS = (0.2, 31.0, 95.0)
PALE_ABS = (0.0, 28.0, 43.0)  # the same colour thinned out: champagne, never green-yellow
OIL_SCAT = (1.5, 0.9, 0.3)
GEL_ABS = (0.0, 0.3, 0.45)
GEL_SCAT = (0.22, 0.20, 0.19)


def liquid_material(L, bead):
    m = L.glass_mat('Kumkumadi to serum', ior=IOR_OIL, shadow=0.97)
    nt = m.node_tree
    K = nt.links
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sub = nt.nodes.new('ShaderNodeVectorMath')
    sub.operation = 'SUBTRACT'
    K.new(geo.outputs['Position'], sub.inputs[0])
    sub.inputs[1].default_value = tuple(bead.c * MM)
    sc = nt.nodes.new('ShaderNodeVectorMath')
    sc.operation = 'MULTIPLY'
    K.new(sub.outputs[0], sc.inputs[0])
    kr = 1 / (R_MAX * MM)
    sc.inputs[1].default_value = (kr, kr, kr * ZK)
    ln = nt.nodes.new('ShaderNodeVectorMath')
    ln.operation = 'LENGTH'
    K.new(sc.outputs[0], ln.inputs[0])
    nz = nt.nodes.new('ShaderNodeTexNoise')            # slow convection keeps the front from being a perfect ball
    nz.inputs['Scale'].default_value = 1.7
    nz.inputs['Detail'].default_value = 2.0
    nz.inputs['Distortion'].default_value = 0.6
    K.new(sc.outputs[0], nz.inputs['Vector'])
    w = _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', nz.outputs[0], 0.5), 0.55)
    d = _math(nt, 'ADD', ln.outputs['Value'], w)
    F, G = _value(nt, 'front', -0.3), _value(nt, 'gain', 1.0)
    MK = _value(nt, 'milk', 0.0)
    amber = _math(nt, 'MULTIPLY', _maprange(nt, d, _math(nt, 'SUBTRACT', F, 0.18), _math(nt, 'ADD', F, 0.18)), G)

    def vec(v):
        n = nt.nodes.new('ShaderNodeCombineXYZ')
        for i in range(3):
            n.inputs[i].default_value = v[i]
        return n.outputs[0]

    def scale(v, k):
        n = nt.nodes.new('ShaderNodeVectorMath')
        n.operation = 'SCALE'
        K.new(v, n.inputs[0])
        K.new(k, n.inputs['Scale'])
        return n.outputs[0]

    def add(a, b):
        n = nt.nodes.new('ShaderNodeVectorMath')
        n.operation = 'ADD'
        K.new(a, n.inputs[0])
        K.new(b, n.inputs[1])
        return n.outputs[0]

    # the hue drifts from amber to honey as the oil thins
    tint = add(scale(vec(OIL_ABS), G), scale(vec(PALE_ABS), _math(nt, 'SUBTRACT', 1.0, G)))
    v = nt.nodes.new('ShaderNodeVolumeCoefficients')
    K.new(add(scale(tint, amber), scale(vec(GEL_ABS), MK)), v.inputs['Absorption Coefficients'])
    K.new(add(scale(vec(OIL_SCAT), amber), scale(vec(GEL_SCAT), MK)), v.inputs['Scatter Coefficients'])
    v.inputs['Anisotropy'].default_value = 0.25
    K.new(v.outputs[0], out.inputs['Volume'])
    # where the oil wets the glass there is no air, so no reflection and no bend: light goes straight on
    _wetted(nt, out, L.DISH_FLOOR - 0.5 * DIP * MM, None)
    m.cycles.volume_step_rate = 0.35
    return m


def _wetted(nt, out, below, above):
    """Make a surface vanish inside the contact disc (and within the given heights)."""
    K = nt.links
    was = out.inputs['Surface'].links[0].from_socket
    g = nt.nodes.new('ShaderNodeNewGeometry')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    K.new(g.outputs['Position'], sp.inputs[0])
    rr = _math(nt, 'SQRT', _math(nt, 'ADD', _math(nt, 'MULTIPLY', sp.outputs[0], sp.outputs[0]),
                                 _math(nt, 'MULTIPLY', sp.outputs[1], sp.outputs[1])))
    k = _math(nt, 'MULTIPLY', _math(nt, 'LESS_THAN', rr, WET_R * MM), _math(nt, 'LESS_THAN', sp.outputs[2], below))
    if above is not None:
        k = _math(nt, 'MULTIPLY', k, _math(nt, 'GREATER_THAN', sp.outputs[2], above))
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    K.new(k, mx.inputs[0])
    K.new(was, mx.inputs[1])
    K.new(tr.outputs[0], mx.inputs[2])
    K.new(mx.outputs[0], out.inputs['Surface'])


def _round_dish(L):
    """The shared dish, same outline, but exactly round. The kit's dish is subdivided from slices that meet in the
    middle of the floor, which leaves a ripple of a few microns, 192 times round. The oil magnifies the floor's
    mirror image, so here the ripple put teeth on the reflected threads."""
    ob = bpy.data.objects['Dish']
    me = ob.data
    y0 = [v.co for v in me.vertices if abs(v.co.y) < 1e-7 and v.co.x >= -1e-9]
    prof = [(0, 0.2), (39.0, 0.2), (40.8, 0.6), (41.7, 1.6), (42.0, 3.0), (42.0, 12.4), (41.8, 13.0), (41.1, 13.2),
            (40.4, 13.0), (40.2, 12.4), (40.2, 4.6), (39.8, 3.2), (38.6, 2.4), (37.0, 2.2), (0, 2.2)]   # lab_kit.build_dish
    have = {(round(c.x / MM, 3), round(c.z / MM, 3)) for c in y0}
    assert all((round(float(r), 3), round(float(z), 3)) in have for r, z in prof), 'the kit has another dish now'
    p = np.array([(-prof[1][0], prof[1][1])] + prof + [(-prof[-2][0], prof[-2][1])], float)
    out = []
    for i in range(1, len(p) - 2):                     # the uniform cubic B-spline that subdivision converges to
        n = 48 if i in (1, len(p) - 3) else 14
        for u in np.arange(n) / n:
            w = np.array([(1 - u) ** 3, 3 * u ** 3 - 6 * u ** 2 + 4, -3 * u ** 3 + 3 * u ** 2 + 3 * u + 1, u ** 3]) / 6
            out.append(w @ p[i - 1:i + 3])
    out.append((p[-3] + 4 * p[-2] + p[-1]) / 6)
    out = np.array(out)
    out[[0, -1], 0] = 0.0
    out[:, 0] *= (4 + 2 * math.cos(math.tau / 192)) / 6
    seg = 1536
    th = np.arange(seg) / seg * math.tau
    ring = out[1:-1]
    v = np.stack([ring[:, 0, None] * np.cos(th), ring[:, 0, None] * np.sin(th), np.repeat(ring[:, 1, None], seg, 1)], -1)
    k = np.arange(len(ring) * seg).reshape(len(ring), seg)
    q = np.stack([k[:-1], np.roll(k[:-1], -1, 1), np.roll(k[1:], -1, 1), k[1:]], -1).reshape(-1, 4)
    a, b = len(ring) * seg, len(ring) * seg + 1
    tris = [(a, int(k[0, (j + 1) % seg]), int(k[0, j])) for j in range(seg)] + [(b, int(k[-1, j]), int(k[-1, (j + 1) % seg])) for j in range(seg)]
    new = bpy.data.meshes.new('Dish round')
    new.from_pydata((np.concatenate([v.reshape(-1, 3), [[0, 0, out[0, 1]], [0, 0, out[-1, 1]]]]) * MM).tolist(), [], q.tolist() + tris)
    new.polygons.foreach_set('use_smooth', np.ones(len(new.polygons), bool))
    new.materials.append(me.materials[0])
    new.update()
    ob.modifiers.clear()
    ob.data = new


# ================================================================ saffron
def _bezier(p, n):
    p = np.asarray(p, float)
    u = np.linspace(0, 1, n)[:, None]
    return ((1 - u) ** 3 * p[0] + 3 * (1 - u) ** 2 * u * p[1] + 3 * (1 - u) * u * u * p[2] + u ** 3 * p[3])


def _frames(c):
    """Rotation-minimising frames along a centre line."""
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    a = np.array([0, 0, 1.0]) if abs(t[0][2]) < 0.9 else np.array([1.0, 0, 0])
    n = np.cross(t[0], a)
    n /= np.linalg.norm(n)
    ns = [n]
    for i in range(1, len(c)):
        v = ns[-1] - t[i] * np.dot(ns[-1], t[i])
        ns.append(v / np.linalg.norm(v))
    ns = np.array(ns)
    return t, ns, np.cross(t, ns)


def _noise1(seed, x):
    return np.array([noise.noise(Vector((float(a), seed * 7.31, seed * 1.7))) for a in np.atleast_1d(x)])


def thread(name, ctrl, seed, mat, w=0.62, tip=2.0, twist=1.2, nv=150, nu=40):
    """One saffron stigma: a thin, folded, slightly twisted filament that widens into a slit trumpet with a
    ragged rim. Orange-yellow at the tail, deep crimson at the tip. Lengths in mm; ctrl = Bezier, tail first."""
    rng = np.random.default_rng(seed)
    c = _bezier(ctrl, nv)
    u = np.linspace(0, 1, nv)
    # the drying curls: small, slow sideways wander
    _, n0, b0 = _frames(c)
    env = np.sin(np.pi * np.clip(u, 0, 1)) ** 0.5
    c = c + (n0 * _noise1(seed, u * 5.5)[:, None] * 0.85 + b0 * _noise1(seed + 9, u * 4.6)[:, None] * 0.85) * env[:, None]
    T, Nn, B = _frames(c)
    th = np.linspace(0, math.tau, nu, endpoint=False)
    # half-width along the length: hair-thin tail, slow swelling, flared trumpet
    wd = w * (0.42 + 0.58 * step(u, 0.0, 0.55)) + (tip - w) * np.clip((u - 0.66) / 0.34, 0, 1) ** 2.3
    flat = 0.50 + 0.30 * np.clip((u - 0.7) / 0.3, 0, 1)
    outer = np.zeros((nv, nu, 3))
    tw = twist * math.tau * u * 0.5
    ridge = rng.uniform(0, math.tau, 3)
    for i in range(nv):
        k = np.clip((u[i] - 0.70) / 0.30, 0, 1)
        r = 1 + 0.10 * np.sin(3 * th + ridge[0] + u[i] * 4) + 0.07 * np.sin(7 * th + ridge[1] - u[i] * 6) \
            + 0.04 * np.sin(11 * th + ridge[2])
        slit = np.exp(-(((th - math.pi + math.pi) % math.tau - 0.0) / 0.42) ** 2) + \
            np.exp(-(((th % math.tau) - math.tau) / 0.42) ** 2)
        r = r * (1 - (0.38 + 0.25 * k) * slit)         # the fold that runs the whole length, opening at the tip
        x, y = wd[i] * r * np.cos(th), wd[i] * r * np.sin(th) * flat[i]
        ct, st = math.cos(tw[i]), math.sin(tw[i])
        outer[i] = c[i] + (x * ct - y * st)[:, None] * Nn[i] + (x * st + y * ct)[:, None] * B[i]
    bump = np.array([[noise.noise(Vector((u[i] * 26, math.cos(a) * 1.3 + seed, math.sin(a) * 1.3))) for a in th]
                     for i in range(nv)])
    outer += (outer - c[:, None]) * (0.13 * bump)[..., None]
    # the ragged rim
    rag = np.array([noise.noise(Vector((math.cos(a) * 3.2 + seed * 3, math.sin(a) * 3.2, 1.0))) for a in th])
    rag2 = np.array([noise.noise(Vector((math.cos(a) * 9 + seed, math.sin(a) * 9, 4.0))) for a in th])
    lip = (0.55 * rag + 0.30 * rag2) * tip * 0.55
    for i in range(nv):
        k = np.clip((u[i] - 0.86) / 0.14, 0, 1) ** 1.6
        outer[i] += (lip * k)[:, None] * T[i]
    # inside of the trumpet: back down the bell
    inner, back = [], np.linspace(0, 1, 16)[1:]
    for s in back:
        i = int(round((nv - 1) - s * nv * 0.20))
        sh = 0.90 - 0.55 * s ** 1.5
        inner.append(c[i] + (outer[i] - c[i]) * sh)
    rings = np.concatenate([outer, np.array(inner)], 0)
    cen = np.concatenate([c, np.array([c[int(round((nv - 1) - s * nv * 0.20))] for s in back])], 0)
    uu = np.concatenate([u, np.array([u[int(round((nv - 1) - s * nv * 0.20))] for s in back])])
    nr = len(rings)
    verts = np.concatenate([rings.reshape(-1, 3), [c[0] - T[0] * 0.2], [cen[-1]]])
    centre = np.concatenate([np.repeat(cen, nu, 0), [c[0]], [cen[-1]]])
    along = np.concatenate([np.repeat(uu, nu), [0.0], [uu[-1]]])
    faces = []
    for i in range(nr - 1):
        for j in range(nu):
            faces.append((i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j))
    a, z = nr * nu, nr * nu + 1
    for j in range(nu):
        faces.append((a, (j + 1) % nu, j))
        faces.append((z, (nr - 1) * nu + j, (nr - 1) * nu + (j + 1) % nu))
    ob = _mesh(name, verts, faces, mat)
    me = ob.data
    for an in ('along', 'fade'):
        me.attributes.new(an, 'FLOAT', 'POINT')
    me.attributes['along'].data.foreach_set('value', along.astype(np.float32))
    return dict(ob=ob, v=verts, c=centre, u=along, line=c, seed=seed)


def saffron_material(L):
    m, nt, out = _nodes(L, 'Saffron')
    K = nt.links

    def attr(n):
        a = nt.nodes.new('ShaderNodeAttribute')
        a.attribute_name = n
        return a.outputs['Fac']
    al, fd = attr('along'), attr('fade')
    cr = nt.nodes.new('ShaderNodeValToRGB')
    e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.80, 0.36, 0.045, 1)
    e[1].position, e[1].color = 1.0, (0.40, 0.0100, 0.0090, 1)
    for p, c in ((0.14, (0.72, 0.19, 0.018)), (0.30, (0.55, 0.050, 0.011)), (0.55, (0.44, 0.017, 0.009))):
        x = e.new(p)
        x.color = c + (1,)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 420
    nz.inputs['Detail'].default_value = 4
    K.new(tc.outputs['Object'], nz.inputs['Vector'])
    K.new(_math(nt, 'ADD', al, _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', nz.outputs[0], 0.5), 0.16)), cr.inputs[0])
    # colour leaches out first: crimson, orange, straw
    pale = nt.nodes.new('ShaderNodeMix')
    pale.data_type = 'RGBA'
    K.new(_maprange(nt, fd, 0.10, 0.95), pale.inputs['Factor'])
    K.new(cr.outputs[0], pale.inputs[6])
    pale.inputs[7].default_value = (0.84, 0.36, 0.10, 1)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = 0.42
    b.inputs['Specular IOR Level'].default_value = 0.35
    K.new(pale.outputs[2], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.35
    bp.inputs['Distance'].default_value = 0.00012
    K.new(nz.outputs[0], bp.inputs['Height'])
    K.new(bp.outputs[0], b.inputs['Normal'])
    tl = nt.nodes.new('ShaderNodeBsdfTranslucent')     # thin petal tissue lets the back light through
    K.new(pale.outputs[2], tl.inputs['Color'])
    body = nt.nodes.new('ShaderNodeMixShader')
    body.inputs[0].default_value = 0.42
    K.new(b.outputs[0], body.inputs[1])
    K.new(tl.outputs[0], body.inputs[2])
    # then the tissue itself goes, in fine fibres, not all at once
    n2 = nt.nodes.new('ShaderNodeTexNoise')
    n2.inputs['Scale'].default_value = 900
    n2.inputs['Detail'].default_value = 3
    K.new(tc.outputs['Object'], n2.inputs['Vector'])
    k = _math(nt, 'ADD', fd, _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', n2.outputs[0], 0.5), 0.5))
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    fin = nt.nodes.new('ShaderNodeMixShader')
    K.new(_maprange(nt, k, 0.62, 0.98), fin.inputs[0])
    K.new(body.outputs[0], fin.inputs[1])
    K.new(tr.outputs[0], fin.inputs[2])
    K.new(fin.outputs[0], out.inputs['Surface'])
    return m


# ================================================================ vesicles
def vesicle_material(L):
    """A soft, pearly, double-walled sphere in a gel of nearly the same index: the wall catches light where it is
    seen edge-on, the middle stays clear. 'soft' (per vesicle) turns a crisp wall into a blurred one."""
    m, nt, out = _nodes(L, 'Vesicle')
    K = nt.links

    def attr(n):
        a = nt.nodes.new('ShaderNodeAttribute')
        a.attribute_type = 'INSTANCER'
        a.attribute_name = n
        return a.outputs['Fac']
    soft, rnd, born = attr('soft'), attr('rnd'), attr('born')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    dt = nt.nodes.new('ShaderNodeVectorMath')
    dt.operation = 'DOT_PRODUCT'
    K.new(geo.outputs['Normal'], dt.inputs[0])
    K.new(geo.outputs['Incoming'], dt.inputs[1])
    cosv = _math(nt, 'ABSOLUTE', dt.outputs['Value'])
    x = _math(nt, 'SQRT', _math(nt, 'SUBTRACT', 1.0, _math(nt, 'MULTIPLY', cosv, cosv), clamp=True))   # 0 centre, 1 rim

    def ring(at, width, height):
        a = _math(nt, 'DIVIDE', _math(nt, 'SUBTRACT', x, at), width)
        return _math(nt, 'MULTIPLY', _math(nt, 'EXPONENT', _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', a, a), -1.0)), height)
    # near wall: a milky body that thickens towards the edge, and the inner wall as a faint second line
    body = _math(nt, 'ADD', 0.12, _math(nt, 'MULTIPLY', _math(nt, 'POWER', x, 4.0), 0.42))
    crisp = _math(nt, 'ADD', _math(nt, 'ADD', body, ring(0.955, 0.045, 0.44)), ring(0.80, 0.04, 0.10))
    crisp = _math(nt, 'MULTIPLY', crisp, _maprange(nt, x, 1.0, 0.95))
    blur = _math(nt, 'MULTIPLY', _maprange(nt, x, 1.0, 0.15), 0.42)
    a = _math(nt, 'ADD', _math(nt, 'MULTIPLY', crisp, _math(nt, 'SUBTRACT', 1.0, soft)), _math(nt, 'MULTIPLY', blur, soft))
    a = _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', a, _maprange(nt, rnd, 0, 1, 0.8, 1.2, 'LINEAR')), born)
    # the far wall only adds a whisper
    a = _math(nt, 'MULTIPLY', a, _math(nt, 'SUBTRACT', 1.0, _math(nt, 'MULTIPLY', geo.outputs['Backfacing'], 0.80)))
    # nacre: rose on the side of the key, champagne on the other, drifting a little towards the rim
    sn = nt.nodes.new('ShaderNodeSeparateXYZ')
    K.new(geo.outputs['Normal'], sn.inputs[0])
    col = nt.nodes.new('ShaderNodeValToRGB')
    e = col.color_ramp.elements
    e[0].position, e[0].color = 0.12, (1.0, 0.66, 0.60, 1)
    e[1].position, e[1].color = 0.90, (1.0, 0.86, 0.62, 1)
    e.new(0.50).color = (1.0, 0.88, 0.80, 1)
    f = _math(nt, 'ADD', _math(nt, 'MULTIPLY', sn.outputs[0], 0.5), 0.5)
    f = _math(nt, 'ADD', f, _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', rnd, 0.5), 0.30))
    K.new(f, col.inputs[0])
    df = nt.nodes.new('ShaderNodeBsdfDiffuse')
    tl = nt.nodes.new('ShaderNodeBsdfTranslucent')
    K.new(col.outputs[0], df.inputs['Color'])
    K.new(col.outputs[0], tl.inputs['Color'])
    pearl = nt.nodes.new('ShaderNodeMixShader')
    pearl.inputs[0].default_value = 0.30
    K.new(df.outputs[0], pearl.inputs[1])
    K.new(tl.outputs[0], pearl.inputs[2])
    gl = nt.nodes.new('ShaderNodeBsdfGlossy')
    gl.inputs['Roughness'].default_value = 0.22
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    rf = nt.nodes.new('ShaderNodeBsdfRefraction')      # a trace denser than the gel: the room bends a little in it
    rf.inputs['IOR'].default_value = 1.05
    rf.inputs['Roughness'].default_value = 0.0
    see = nt.nodes.new('ShaderNodeMixShader')
    clear = _math(nt, 'SUBTRACT', 1.0, _maprange(nt, soft, 0.25, 0.6))
    K.new(_math(nt, 'SUBTRACT', 1.0, _math(nt, 'MULTIPLY', clear, born)), see.inputs[0])      # unborn: nothing to see
    K.new(rf.outputs[0], see.inputs[1])
    K.new(tr.outputs[0], see.inputs[2])
    fin = nt.nodes.new('ShaderNodeMixShader')
    K.new(a, fin.inputs[0])
    K.new(see.outputs[0], fin.inputs[1])
    K.new(pearl.outputs[0], fin.inputs[2])
    # a soft window-like sheen on the near wall
    gl.inputs['Roughness'].default_value = 0.13
    sh = _math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', 1.0, geo.outputs['Backfacing']), born),
               _math(nt, 'MULTIPLY', _maprange(nt, soft, 0, 1, 1.0, 0.25, 'LINEAR'), 0.16))
    cc = nt.nodes.new('ShaderNodeCombineColor')
    for i, w in enumerate((1.0, 0.90, 0.80)):
        K.new(_math(nt, 'MULTIPLY', sh, w), cc.inputs[i])
    K.new(cc.outputs[0], gl.inputs['Color'])
    ad = nt.nodes.new('ShaderNodeAddShader')
    K.new(fin.outputs[0], ad.inputs[0])
    K.new(gl.outputs[0], ad.inputs[1])
    K.new(ad.outputs[0], out.inputs['Surface'])
    return m


def _pack(bead, rng):
    """Vesicle positions and radii in mm: about sixty, mixed sizes, evenly spread through the depth."""
    radii = np.concatenate([rng.uniform(1.95, 2.25, 5), rng.uniform(1.15, 1.6, 15), rng.uniform(0.8, 1.15, 20),
                            rng.uniform(0.5, 0.8, 20)])
    P, Rr = np.zeros((0, 3)), np.zeros(0)
    for r in radii:
        q = rng.uniform((-R_MAX, -R_MAX, bead.floor), (R_MAX, R_MAX, bead.floor + bead.h), (9000, 3))
        q = q[(bead.dist(q) < -(r + 2.4)) & (q[:, 2] - r > bead.floor + 2.0)]
        q = q[np.hypot(q[:, 0], q[:, 1]) < 27.5][:600]
        if len(P):                                     # the freest of many places: even, but not a grid
            gap = (np.linalg.norm(q[:, None] - P[None], axis=2) - Rr[None] - r).min(1)
            q = q[[int(np.argmax(gap - 0.10 * np.hypot(q[:, 0], q[:, 1])))]]
        P, Rr = np.vstack([P, q[:1]]), np.append(Rr, r)
    return P, Rr


def _instancer(name, P, src):
    """Points that carry their own radius, softness and birth, instanced by geometry nodes."""
    me = bpy.data.meshes.new(name)
    me.from_pydata((P * MM).tolist(), [], [])
    for a in ('rad', 'soft', 'rnd', 'born'):
        me.attributes.new(a, 'FLOAT', 'POINT')
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    i, o = ng.nodes.new('NodeGroupInput'), ng.nodes.new('NodeGroupOutput')
    oi = ng.nodes.new('GeometryNodeObjectInfo')
    oi.inputs['Object'].default_value = src
    rd = ng.nodes.new('GeometryNodeInputNamedAttribute')
    rd.data_type = 'FLOAT'
    rd.inputs['Name'].default_value = 'rad'
    sel = ng.nodes.new('FunctionNodeCompare')
    sel.data_type = 'FLOAT'
    sel.operation = 'GREATER_THAN'
    fout = next(s for s in rd.outputs if s.enabled and s.name == 'Attribute')
    ng.links.new(fout, sel.inputs[0])
    sel.inputs[1].default_value = 2e-6
    ip = ng.nodes.new('GeometryNodeInstanceOnPoints')
    ng.links.new(i.outputs[0], ip.inputs['Points'])
    ng.links.new(sel.outputs[0], ip.inputs['Selection'])
    ng.links.new(oi.outputs['Geometry'], ip.inputs['Instance'])
    ng.links.new(fout, ip.inputs['Scale'])
    ng.links.new(ip.outputs[0], o.inputs[0])
    ob.modifiers.new('inst', 'NODES').node_group = ng
    return ob


# ================================================================ build
def build(L):
    sc = bpy.context.scene
    sc.cycles.volume_biased = True                     # ray-marched absorption: no grain from the colour change
    sc.cycles.transparent_max_bounces = 64             # many vesicles in a row must never end in black
    sc.cycles.transmission_bounces = 20
    sc.cycles.max_bounces = 28
    _round_dish(L)
    fl = L.DISH_FLOOR / MM
    bead = S['bead'] = Bead(fl)
    S['liquid'] = liquid_material(L, bead)
    v, f, n, seg = bead.surface()
    S['drop'] = _mesh('Oil bead', v, f, S['liquid'])
    S['drop_v'] = v
    dm = bpy.data.objects['Dish'].data.materials[0].node_tree      # this scene's copy; outside the drop's foot it is unchanged
    _wetted(dm, next(n for n in dm.nodes if n.type == 'OUTPUT_MATERIAL'), L.DISH_FLOOR + 0.05 * MM, L.DISH_FLOOR - 0.05 * MM)

    sm = saffron_material(L)
    cz = bead.c[2]
    paths = [                                          # Bezier control points, tail first, around the drop's centre
        ((-24, -6, -5), (-14, -13, -1), (-4, -17, -4), (7, -15, 1)),
        ((15, 0, -1), (7, -5, 5), (-4, -8, 2), (-14, -8, 3.5)),
        ((-4, 6, -6), (5, 2, -2), (13, -5, -6), (23, -9, -2)),
        ((3, 11, 4), (9, 6, 5.5), (14, 0, 1.5), (20, -5, 0)),
        ((-21, 7, -4), (-14, 4, 1), (-7, 0, 3.5), (0, -3, 5.5)),
        ((11, 14, -4), (1, 14, 0), (-9, 11, -3), (-19, 6, -5)),
    ]
    S['threads'] = []
    for i, c in enumerate(paths):
        q = np.array(c, float) + (0, 0, cz)
        while bead.dist(_bezier(q, 60)).max() > -5.0:  # keep the whole thread well inside the liquid
            q = bead.c + (q - bead.c) * 0.97
        S['threads'].append(thread('Saffron %d' % (i + 1), q, i + 1, sm, 0.42 + 0.03 * (i % 3), 1.85 + 0.15 * (i * 2 % 3),
                                   (1.2, -1.0, 1.6, 0.8, -1.4, 1.0)[i]))
    for th in S['threads']:
        dm = float(np.median(np.linalg.norm((th['c'] - bead.c) * np.array([1, 1, ZK]) / R_MAX, axis=1)))
        th['t0'] = float(np.clip(_t_front(dm) - 0.12, 0.14, 0.34))
        print('THREAD', th['ob'].name, 'closest to the surface %.1f mm' % -bead.dist(th['v']).max(), 't0 %.2f' % th['t0'])

    rng = np.random.default_rng(20)
    P, Rr = _pack(bead, rng)
    print('VESICLES', len(P))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0)
    src = bpy.context.active_object
    src.name = 'Vesicle'
    src.data.polygons.foreach_set('use_smooth', np.ones(len(src.data.polygons), bool))
    src.data.materials.append(vesicle_material(L))
    src.location = (0, 0, -5)
    src.hide_render = True
    ob = S['ves'] = _instancer('Exosomes', P, src)
    ob.visible_shadow = False
    vc = bpy.data.collections.new('LL vesicles')       # a small warm key of their own, from the same side as the studio's
    vc.objects.link(ob)
    vc.objects.link(src)
    pl = L.subject_light('Pearl', -52, 44, 0.40, (0.12, 0.12), 3.2, color=(1.0, 0.90, 0.80), target=(0, 0, 0.014))
    pl.light_linking.receiver_collection = vc
    L.feather(pl)
    Rr[list(RIM)] = 0.0                                # (left out: refraction squeezes them into the drop's outline)
    S['P'], S['R'] = P, Rr
    dn = np.linalg.norm((P - bead.c) * np.array([1, 1, ZK]) / R_MAX, axis=1)
    order = np.array([_t_front(x) for x in np.clip(dn, 0.02, 1.05)])
    S['t0'] = np.clip(order - 0.05 + rng.uniform(0, 0.12, len(P)), 0.20, 0.68)
    S['dur'] = rng.uniform(0.24, 0.32, len(P))
    S['t0'] = np.minimum(S['t0'], SPAN[1] - 0.005 - S['dur'])
    S['ph'] = rng.uniform(0, math.tau, (len(P), 3))
    # nearest to the lens: crisp; far side and a random few: soft, as a macro lens would see them
    depth = np.clip((P[:, 1] + 1) / 24, 0, 1)
    S['soft'] = np.clip(depth * 0.9 + rng.normal(0, 0.05, len(P)), 0.0, 1.0)
    at = ob.data.attributes
    at['soft'].data.foreach_set('value', S['soft'].astype(np.float32))
    at['rnd'].data.foreach_set('value', rng.uniform(0, 1, len(P)).astype(np.float32))

    bc = bpy.data.collections.new('LL bead')           # the cards below are for the liquid only
    bc.objects.link(S['drop'])
    S['card'] = _back_card(L)
    w = L.K.area_light('Crown', (0, 0.163, 0.090), (0, 0, 0.018), (0.22, 0.10), 0.20, (1.0, 0.95, 0.90))
    w.light_linking.receiver_collection = bpy.data.collections['LL bead']
    w.visible_camera = w.visible_diffuse = w.visible_transmission = w.visible_volume_scatter = False
    L.feather(w, 0.49)                                     # the bright line along the crown: reflection only

    # the light the bead gathers and drops on the table behind it, opposite the key
    aim = Vector((0.050, 0.026, 0.0))
    p = S['pool'] = L.K.spot_light('Pool', aim + Vector((-0.45, -0.55, 0.70)).normalized() * 0.6, aim, 10.0, 5.0, 1.0, 0.012)
    ls = bpy.data.collections['LL set']
    p.light_linking.receiver_collection = ls
    p.light_linking.blocker_collection = ls


def _back_card(L):
    """A card standing behind the drop, as in a drinks photograph, seen by the liquid only. Every line of sight that
    enters the drop leaves it again at the back, 4 to 56 degrees upwards, so the card reaches from the table up: a wide
    glow, strongest low down, and a warm hot spot."""
    w, h, y = 0.62, 0.36, 0.19
    c = L.K.area_light('Back card', (0, y, 0.004 + h / 2), (0, 0, 0.004 + h / 2), (w, h), math.pi * w * h, (1, 1, 1))
    c.light_linking.receiver_collection = bpy.data.collections['LL bead']
    c.visible_camera = c.visible_diffuse = c.visible_glossy = c.visible_volume_scatter = False
    ld = c.data
    ld.use_nodes = True
    nt = ld.node_tree
    K = nt.links
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_LIGHT')
    g = nt.nodes.new('ShaderNodeNewGeometry')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    K.new(g.outputs['Position'], sp.inputs[0])
    x, z = sp.outputs[0], sp.outputs[2]

    def oval(cz, rx, rz, soft):
        a = _math(nt, 'DIVIDE', x, rx)
        b = _math(nt, 'DIVIDE', _math(nt, 'SUBTRACT', z, _value(nt, 'spot z', cz)), _value(nt, 'spot rz', rz))
        d = _math(nt, 'SQRT', _math(nt, 'ADD', _math(nt, 'MULTIPLY', a, a), _math(nt, 'MULTIPLY', b, b)))
        return _maprange(nt, d, 1.0, soft)

    def layer(name, shape):
        e = nt.nodes.new('ShaderNodeEmission')
        e.name = name
        K.new(_math(nt, 'MULTIPLY', shape, _value(nt, name + ' level', 1.0)), e.inputs['Strength'])
        return e.outputs[0]
    low = _maprange(nt, z, 0.30, 0.03, _value(nt, 'wide top', 0.34), 1.0)
    wide = _math(nt, 'MULTIPLY', low, _maprange(nt, _math(nt, 'ABSOLUTE', x), 0.31, 0.04, 0.22, 1.0))
    ad = nt.nodes.new('ShaderNodeAddShader')
    K.new(layer('wide', wide), ad.inputs[0])
    # lit from the key's side: the drop turns the picture round, so its glow gathers low on the right
    spot = _math(nt, 'MULTIPLY', oval(0.070, 0.135, 0.085, 0.05), _maprange(nt, x, -0.09, 0.11, 1.35, 0.40))
    K.new(layer('spot', spot), ad.inputs[1])
    K.new(ad.outputs[0], out.inputs[0])
    return c


def _t_front(d):
    ts = np.linspace(0, 1, 201)
    f = np.array([front(x) for x in ts])
    return float(np.interp(d, f, ts))


# ================================================================ pose
def pose(L, t):
    bead = S['bead']
    nd = S['liquid'].node_tree.nodes
    nd['front'].outputs[0].default_value = front(t)
    nd['gain'].outputs[0].default_value = gain(t)
    nd['milk'].outputs[0].default_value = float(step(t, 0.25, 0.92))

    k = float(step(t, 0.2, 0.85))
    S['pool'].data.color = tuple(L.lerp(a, b, k) for a, b in zip((1.0, 0.50, 0.12), (1.0, 0.90, 0.84)))
    i, k = (0, float(step(t, 0.12, 0.50))) if t < 0.5 else (1, float(step(t, 0.50, 0.90)))
    cn = S['card'].data.node_tree.nodes
    for n, v in (('wide', WIDE), ('spot', SPOT)):
        a, b = v[i], v[i + 1]
        cn[n + ' level'].outputs[0].default_value = L.lerp(a[0], b[0], k)
        cn[n].inputs['Color'].default_value = tuple(L.lerp(x, y, k) for x, y in zip(a[1], b[1])) + (1,)
    for n, a, b in zip(('spot z', 'spot rz', 'wide top'), FORM[i], FORM[i + 1]):
        cn[n].outputs[0].default_value = L.lerp(a, b, k)

    for th in S['threads']:
        v, c, u = th['v'], th['c'], th['u']
        k = float(step(t, 0.05, 0.75))
        cc = c + np.array([0.6 * math.sin(th['seed'] * 2.1), 0.4, -0.7]) * k
        # and a slow drift that is there from the very first frame: the oil has begun to move
        cc = cc + np.array([1.7 * math.sin(th['seed'] * 2.1 + 0.9), 0.4, -1.0]) * min(1.5, (t - SPAN[0]) / 0.30)
        # the trumpet goes first, then the dissolving runs down the thread to its tail
        x = (t - th['t0']) / 0.40
        fade = step(1.75 * x - 1.15 * (1 - u), 0.0, 0.60)
        w = cc + (v - c) * (1 - 0.86 * fade)[:, None]
        me = th['ob'].data
        me.vertices.foreach_set('co', (w * MM).astype(np.float32).ravel())
        me.attributes['fade'].data.foreach_set('value', fade.astype(np.float32))
        me.update()
        th['ob'].hide_render = bool(fade.min() > 0.99)

    g = step((t - S['t0']) / S['dur'], 0.0, 1.0)       # they condense: from small and wholly clear to full pearls
    P = S['P'] + 0.55 * np.sin(S['ph'] + 1.7 * (1 - t) * math.pi) * (1 - float(step(t, 0.4, 1.0)))
    P[:, 2] -= 0.8 * (1 - g)
    me = S['ves'].data
    me.vertices.foreach_set('co', (P * MM).astype(np.float32).ravel())
    me.attributes['rad'].data.foreach_set('value', (S['R'] * MM * np.where(g > 0, 0.35 + 0.65 * g, 0)).astype(np.float32))
    me.attributes['born'].data.foreach_set('value', g.astype(np.float32))
    me.update()
