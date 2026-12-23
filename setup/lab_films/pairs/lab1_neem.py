"""lab1_neem: 2% Neem becomes 5% Niacinamide.

A fresh neem sprig (Azadirachta indica, one pinnate leaf) stands in the glass dish. From the leaflet tips to
the stalk it dries, frosts over with small white crystals and crumbles; the crystals fall and pile up as a soft
mound of niacinamide powder.

Everything is computed with numpy in millimetres and written to a few meshes. build() bakes the fall and the
growth of the pile (a small sandpile with an angle of repose); pose(L, t) only evaluates it, so frames can be
rendered in any order.

    a = t - tf      the local "age" of a point of the leaf: tf is when the drying front reaches it
    a < -0.13       fresh      -0.13..0  dries, pales, frosts      0..0.08  crumbles, its crystals let go
"""
import math

import bpy
import numpy as np

MM = 0.001
SEED = 7
FLOOR = 2.2                                  # mm, set again from the kit in build()

# ------------------------------------------------------------------ the leaf
RACHIS = 75.0                                # mm, stalk and rachis together
BASE = (-25.5, 4.0)                          # where the cut end stands in the dish (x, y)
TH_FRESH = ((0, 73), (0.25, 69), (0.55, 58), (0.8, 41), (1, 18))      # climb of the rachis along its length, degrees
TH_WILT = ((0, 70), (0.25, 60), (0.55, 30), (0.8, -8), (1, -38))
YAW = ((0, -12), (0.5, -4), (1, 8))
N0 = (-0.30, -0.76, 0.58)                    # where the glossy top side looks
NS, NH = 168, 12                             # leaflet grid: along, and across each half
NV = 2 * NH + 1
NA = 72                                      # steps along a leaflet axis (petiolule + midrib)
PET = 2.4                                    # petiolule, mm

#         s on rachis, side, angle, length, half width, sickle, arch, roll, pitch, T0, young, twist
LEAFLETS = [
    (0.245, +1, 88, 33.0, 5.1, 24, 22, -6, 0, 0.468, 0.10, 18),
    (0.215, -1, 60, 28.5, 4.8, 20, 30, -20, 10, 0.484, 0.22, -26),
    (0.415, +1, 66, 38.0, 5.6, 22, 18, 10, 6, 0.410, 0.00, -12),
    (0.385, -1, 57, 35.0, 5.4, 30, 20, -6, 4, 0.426, 0.12, 20),
    (0.585, +1, 60, 40.0, 5.8, 34, 36, -4, -6, 0.350, 0.16, 26),
    (0.555, -1, 50, 38.0, 5.6, 18, 30, -24, 12, 0.366, 0.05, -14),
    (0.750, +1, 50, 38.0, 5.4, 20, 16, 16, 10, 0.298, 0.06, -24),
    (0.720, -1, 54, 36.5, 5.3, 34, 38, -10, 2, 0.314, 0.30, 24),
    (0.900, +1, 46, 32.5, 4.9, 28, 34, 0, -4, 0.252, 0.35, 14),
    (0.875, -1, 46, 30.0, 4.7, 16, 22, -22, 10, 0.266, 0.80, -18),
    (1.000, +1, 7, 32.5, 4.9, 20, 24, -8, 4, 0.230, 1.00, 12),
]
NL = len(LEAFLETS)
DF = 0.165                                   # time the front needs from a leaflet's tip to its base
BREAK = 0.042                                # time the blade needs to crumble once the front is there
RIB = 0.012                                  # the ribs outlast the blade by this much
STEM_T = ((0, 0.643), (0.10, 0.647), (0.20, 0.650), (0.26, 0.636), (0.40, 0.582), (0.57, 0.522), (0.735, 0.470), (0.89, 0.424), (1, 0.395))

# ------------------------------------------------------------------ the powder
N_FROST = 62000                              # crystals that grow on the leaf and fall
N_PILE = 420000                              # crystals inside the pile (only its top layer is ever shown)
V_PILE = 8400.0                             # mm3
REPOSE = 0.675                               # tan of the angle of repose
V_FALL = 760.0                               # mm per unit of t: terminal speed of a mid-size crystal
DRAW = 0.55                                  # how near to straight below the crumbling part the powder gathers
TAU = 0.026

S = {}                                       # what build() leaves for pose()


# ================================================================== numbers
def sm(x, a, b):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def nrm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def dot(a, b):
    return (a * b).sum(-1, keepdims=True)


def curve(pts, x):
    """A smooth curve through (x, y) pairs."""
    p = np.array(pts, float)
    h = 0.06
    return sum(w * np.interp(np.clip(x + d * h, 0, 1), p[:, 0], p[:, 1])
               for d, w in ((-1, .12), (-.5, .22), (0, .32), (.5, .22), (1, .12)))


def bspline(n_out, n_in):
    """Matrix that resamples n_in samples to n_out with a cubic B-spline (smooth, a little soft)."""
    x = np.linspace(0, n_in - 1, n_out)
    i = np.floor(x).astype(int)
    f = x - i
    w = np.stack([(1 - f) ** 3 / 6, (3 * f ** 3 - 6 * f ** 2 + 4) / 6,
                  (-3 * f ** 3 + 3 * f ** 2 + 3 * f + 1) / 6, f ** 3 / 6], 1)
    m = np.zeros((n_out, n_in), np.float32)
    for k in range(4):
        np.add.at(m, (np.arange(n_out), np.clip(i + k - 1, 0, n_in - 1)), w[:, k])
    return m


def noise2(rng, ny, nx, cy, cx, octaves=1):
    """Smooth noise about -1..1 with cy x cx cells."""
    out, amp, tot = np.zeros((ny, nx), np.float32), 1.0, 0.0
    for _ in range(octaves):
        g = rng.uniform(-1.6, 1.6, (max(4, int(cy) + 3), max(4, int(cx) + 3))).astype(np.float32)
        out += amp * (bspline(ny, g.shape[0]) @ g @ bspline(nx, g.shape[1]).T)
        tot += amp
        amp *= 0.5
        cy, cx = cy * 2, cx * 2
    return out / tot


# ================================================================== the leaf
def half_width(s, wmax, acro):
    """Half width of a leaflet, mm. acro: the side towards the leaf tip, broad and rounded at the base; the
    other side is narrower and starts later, wedge-shaped (the uneven base of neem)."""
    if acro:
        p, q, x = 0.50, 1.25, s
        c = 1.04
    else:
        p, q, x = 0.92, 1.30, np.clip((s - 0.045) / 0.955, 0, 1)
        c = 0.90
    pk = p / (p + q)
    return wmax * c * np.power(np.maximum(x, 0), p) * np.power(np.maximum(1 - x, 0), q) / (pk ** p * (1 - pk) ** q)


def teeth(s, n, ph, rng_amp):
    """Coarse, blunt, forward-pointing serration: 0..1 along the margin."""
    x = s * n + ph
    k = np.floor(x).astype(int)
    f = x - k
    saw = np.where(f < 0.70, sm(f, -0.10, 0.74), 1 - sm(f, 0.70, 1.0))
    return saw * rng_amp[np.clip(k, 0, len(rng_amp) - 1)]


def leaf_setup(rng):
    s = np.linspace(0, 1, NS)
    v = np.linspace(-1, 1, NV)
    av = np.abs(v)
    lat = np.zeros((NL, NS, NV))             # signed distance from the midrib along the blade, mm (+ = towards leaf tip)
    fwd = np.zeros((NL, NS, NV))
    tf = np.zeros((NL, NS, NV))
    wave = np.zeros((NL, NS, NV))
    crinkle = np.zeros((NL, NS, NV))
    fold = np.zeros((NL, NS))
    for i, (sr, side, ang, ln, wm, sick, arch, roll, pitch, t0, young, twist) in enumerate(LEAFLETS):
        for sgn in (-1, 1):
            w = half_width(s, wm, sgn > 0)
            nt = rng.uniform(9.5, 12)
            amp = rng.uniform(0.60, 1.15, 40)
            tooth = teeth(s, nt, rng.uniform(0, 1), amp) * sm(s, 0.10, 0.22) * (1 - sm(s, 0.86, 0.95))
            dep = 1.12 * np.sqrt(np.clip(w / wm, 0, 1))
            j = np.where(v * sgn >= 0)[0]
            a = av[j]
            lat[i][:, j] = sgn * (w[:, None] * a + (dep * (tooth - 0.42 * sm(s, .1, .22)))[:, None] * a ** 4)
            fwd[i][:, j] = (0.55 * dep * tooth)[:, None] * a ** 4 + (0.10 * w)[:, None] * a ** 2
            wave[i][:, j] = (0.62 * np.sin(math.tau * (rng.uniform(1.3, 2.3) * s + rng.uniform())) *
                             np.sqrt(np.clip(w / wm, 0, 1)))[:, None] * a ** 2
        n = noise2(rng, NS, NV, 6, 2, 2)
        tf[i] = t0 + DF * (1 - s[:, None]) ** 1.05 - 0.022 * av ** 2 + 0.022 * n
        crinkle[i] = noise2(rng, NS, NV, 11, 4, 2)
        fold[i] = math.radians(rng.uniform(15, 25)) * (0.6 + 0.4 * np.cos(s * 2.2))
    S.update(s=s, v=v, lat=lat, fwd=fwd, tf=tf, wave=wave, crinkle=crinkle, fold=fold,
             curl=rng.uniform(0.5, 1.15, NL), twist=np.radians([l[11] for l in LEAFLETS]),
             dcurl=rng.uniform(0.2, 1.0, NL), sag=rng.uniform(0.7, 1.4, NL))


def rachis(t):
    w = float(sm(t, 0.09, 0.50))
    n = 100
    x = np.linspace(0, 1, n)
    th = np.radians(curve(TH_FRESH, x) * (1 - w) + curve(TH_WILT, x) * w)
    ya = np.radians(curve(YAW, x))
    T = np.stack([np.cos(th) * np.cos(ya), np.cos(th) * np.sin(ya), np.sin(th)], -1)
    P = np.zeros((n, 3))
    P[1:] = np.cumsum((T[1:] + T[:-1]) / 2, 0) * RACHIS / (n - 1)
    P += np.array([BASE[0], BASE[1], FLOOR + 0.95])
    n0 = np.array(N0) / np.linalg.norm(N0)
    N = nrm(n0 - dot(np.broadcast_to(n0, T.shape), T) * T)
    return w, x, P, T, N


def leaf_shape(t):
    """Where the whole leaf is at time t: rachis, leaflet axes and blades (all mm)."""
    w, x, P, T, N = rachis(t)
    B0 = np.cross(T, N)
    par = np.array([l[:9] for l in LEAFLETS], float)
    sr, side, ang, ln, wm, sick, arch, roll, pitch = par.T
    at = lambda F: np.stack([np.interp(sr, x, F[:, c]) for c in range(3)], -1)
    p, tt, nn = at(P), nrm(at(T)), nrm(at(N))
    bb = np.cross(tt, nn)
    sd = side[:, None]
    # as it wilts, the leaflets fold back about the rachis
    psi = np.radians(6 + 30 * w * np.where(side < 0, 1.0, 0.45))[:, None]
    ss = np.cos(psi) * bb * sd - np.sin(psi) * nn
    ca, sa = np.cos(np.radians(ang))[:, None], np.sin(np.radians(ang))[:, None]
    A = nrm(ca * tt + sa * ss)
    B = nrm(sa * tt - ca * ss)
    r = np.radians(roll)[:, None] * sd
    Nn = sd * np.cross(A, B)
    B, Nn = np.cos(r) * B + np.sin(r) * Nn, None
    Nn = sd * np.cross(A, B)
    q = np.radians(pitch)[:, None]
    A = nrm(np.cos(q) * A + np.sin(q) * Nn)
    tl = ln + PET
    ds = 1.0 / (NA - 1)
    g = np.array([0, 0, -1.0])
    s_ax = np.linspace(0, 1, NA)
    tf0 = np.stack([np.interp(np.clip((s_ax * tl[i] - PET) / ln[i], 0, 1), S['s'], S['tf'][i][:, NH]) for i in range(NL)])
    dry = sm(t - tf0, -0.16, 0.0)
    C = np.zeros((NL, NA, 3))
    FA, FB, FN = np.zeros_like(C), np.zeros_like(C), np.zeros_like(C)
    c = p.copy()
    kap1, kap2 = np.radians(sick), np.radians(arch)
    sag = (0.22 + 0.62 * w) * S['sag']
    for k in range(NA):
        Nn = nrm(sd * np.cross(A, B))
        C[:, k], FA[:, k], FB[:, k], FN[:, k] = c, A, B, Nn
        d = dry[:, k]
        gg = g - dot(np.broadcast_to(g, A.shape), A) * A
        A2 = A + ds * (-kap1[:, None] * B * (0.4 + 1.2 * s_ax[k]) - (kap2 + 0.7 * d * S['dcurl'])[:, None] * Nn
                       + sag[:, None] * gg)
        A2 = nrm(A2)
        c = c + (A + A2) / 2 * (tl * ds)[:, None]
        tw = (S['twist'] * ds * (1 + 1.2 * d))[:, None]
        B = B - dot(B, A2) * A2
        B = nrm(np.cos(tw) * nrm(B) + np.sin(tw) * Nn)
        B = nrm(B - dot(B, A2) * A2)
        A = A2
    # blades
    pos = (PET + S['s'][None] * ln[:, None]) / tl[:, None] * (NA - 1)
    i0 = np.clip(pos.astype(int), 0, NA - 2)
    f = (pos - i0)[..., None]
    ii = np.arange(NL)[:, None]
    pick = lambda F: F[ii, i0] * (1 - f) + F[ii, i0 + 1] * f
    M, a_, b_, n_ = pick(C), nrm(pick(FA)), nrm(pick(FB)), nrm(pick(FN))
    age = t - S['tf']
    dv = sm(age, -0.15, 0.0)
    lat = S['lat']
    th = S['fold'][..., None] - 0.55 * np.abs(S['v']) * (1 - dv) + S['curl'][:, None, None] * dv * np.abs(S['v']) ** 1.5 * 1.3
    dl = np.diff(lat, axis=2)
    tm = (th[..., 1:] + th[..., :-1]) / 2
    xs, zs = np.zeros_like(lat), np.zeros_like(lat)
    cx, cz = dl * np.cos(tm), np.abs(dl) * np.sin(tm)
    xs[..., NH + 1:] = np.cumsum(cx[..., NH:], -1)
    zs[..., NH + 1:] = np.cumsum(cz[..., NH:], -1)
    xs[..., :NH] = -np.cumsum(cx[..., :NH][..., ::-1], -1)[..., ::-1]
    zs[..., :NH] = np.cumsum(cz[..., :NH][..., ::-1], -1)[..., ::-1]
    zs = zs + S['wave'] * (1 + 0.5 * dv) + S['crinkle'] * dv * 0.75 * np.abs(S['v']) ** 0.5
    V = (M[:, :, None] + a_[:, :, None] * S['fwd'][..., None] + b_[:, :, None] * xs[..., None] + n_[:, :, None] * zs[..., None])
    low = FLOOR + 0.12                       # nothing sinks into the glass
    V[..., 2] = np.where(V[..., 2] < low + 0.6, low + 0.6 * np.exp((V[..., 2] - low - 0.6) / 0.6), V[..., 2])
    return dict(w=w, x=x, P=P, T=T, N=N, C=C, FA=FA, FB=FB, FN=FN, V=V, pos=pos)


def grid_normals(V):
    du = np.gradient(V, axis=1)
    dv = np.gradient(V, axis=2)
    n = nrm(np.cross(du, dv))
    return n * np.array([l[1] for l in LEAFLETS], float)[:, None, None, None]


# ================================================================== texture of the blades, painted in numpy
TW, TH = 1280, 288
VPAD = 1.06


def paint_atlas(rng):
    """R veins, G height, B when a cell crumbles (0 first, 1 last), A tone; one strip per leaflet."""
    at = np.zeros((NL * TH, TW, 4), np.float32)
    s = (np.arange(TW) + 0.5) / TW
    v = ((np.arange(TH) + 0.5) / TH * 2 - 1) * VPAD
    for i, l in enumerate(LEAFLETS):
        ln, wm = l[3], l[4]
        x = np.broadcast_to((s * ln)[None], (TH, TW)).astype(np.float32)
        wa = np.where(v[:, None] >= 0, half_width(s, wm, True)[None], half_width(s, wm, False)[None])
        y = (v[:, None] * wa).astype(np.float32)
        ay = np.abs(y)
        warp = noise2(rng, TH, TW, 3, 10, 2)
        # midrib and side veins: leave at about 55 degrees, bow towards the tip, fork near the margin
        rib = np.exp(-(ay / (0.30 * (1 - 0.75 * s) + 0.05)) ** 2)
        nv = rng.uniform(12, 15)
        off = np.where(v[:, None] >= 0, rng.uniform(), rng.uniform())
        q = (x - 0.62 * ay - 0.055 * ay ** 2) / (ln / nv) + off + 0.16 * warp
        d = np.abs(q - np.round(q)) * (ln / nv) * 0.80
        wv = 0.23 - 0.12 * np.clip(ay / wm, 0, 1)
        side_v = np.exp(-(d / wv) ** 2) * (1 - 0.55 * np.clip(ay / wm, 0, 1) ** 2)
        side_soft = np.exp(-(d / 0.42) ** 2)
        # the fine net: a jittered cell pattern, about half a millimetre
        cs = 0.46
        gx, gy = x / cs + 0.25 * warp, y / cs + 60
        ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
        jit = rng.uniform(0.08, 0.92, (150, 150, 2)).astype(np.float32)
        rnd = rng.uniform(0, 1, (150, 150)).astype(np.float32)
        f1 = np.full(x.shape, 9.0, np.float32); f2 = f1.copy(); cid = np.zeros_like(f1)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                cx, cy = (ix + dx) % 150, (iy + dy) % 150
                dd = np.hypot(ix + dx + jit[cy, cx, 0] - gx, iy + dy + jit[cy, cx, 1] - gy)
                near = dd < f1
                f2 = np.where(near, f1, np.minimum(f2, dd))
                cid = np.where(near, rnd[cy, cx], cid)
                f1 = np.where(near, dd, f1)
        edge = f2 - f1
        net = np.exp(-(edge / 0.10) ** 2)
        veins = np.maximum(np.maximum(rib, 0.80 * side_v), 0.20 * net)
        height = (-0.9 * side_soft - 0.13 * net + 0.10 * np.clip(edge, 0, .6)
                  - 1.0 * np.exp(-(ay / 0.45) ** 2) + 0.25 * noise2(rng, TH, TW, 5, 22, 2))
        lo = noise2(rng, TH, TW, 7, 26, 2)
        when = 0.50 * cid + 0.30 * (lo + 1) / 2 + 0.14 * np.clip(edge / 0.6, 0, 1) + 0.07 * side_soft + 0.10 * rib
        tone = 0.5 + 0.35 * noise2(rng, TH, TW, 3, 9, 3) + 0.10 * (cid - 0.5)
        a = at[i * TH:(i + 1) * TH]
        a[..., 0] = veins
        a[..., 1] = height * 0.4 + 0.6
        a[..., 2] = np.clip(when / 0.98, 0.02, 0.98)
        a[..., 3] = np.clip(tone, 0, 1)
    im = bpy.data.images.new('Neem blades', TW, NL * TH, alpha=True, float_buffer=True)
    im.colorspace_settings.name = 'Non-Color'
    im.alpha_mode = 'CHANNEL_PACKED'
    im.pixels.foreach_set(at.ravel())
    im.pack()
    S['when'] = at[..., 2].copy()
    return im


def when_at(i, s, v):
    r = np.clip(((v / VPAD + 1) / 2 * TH).astype(int), 0, TH - 1) + i * TH
    return S['when'][r, np.clip((s * TW).astype(int), 0, TW - 1)]


# ================================================================== materials
class Nodes:
    """Short hand for shader graphs."""

    def __init__(self, K, name):
        self.mat, self.nt, self.out = K._mat(name)

    def new(self, kind, **props):
        n = self.nt.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def put(self, sock, v):
        if hasattr(v, 'is_output'):
            self.nt.links.new(v, sock)
        elif isinstance(v, (tuple, list)) and len(v) == 3 and len(sock.default_value) == 4:
            sock.default_value = tuple(v) + (1,)
        else:
            sock.default_value = v

    def math(self, op, a, b=0.0, c=None, clamp=False):
        n = self.new('ShaderNodeMath', operation=op, use_clamp=clamp)
        self.put(n.inputs[0], a)
        self.put(n.inputs[1], b)
        if c is not None:
            self.put(n.inputs[2], c)
        return n.outputs[0]

    def step(self, x, a, b, lo=0.0, hi=1.0):
        n = self.new('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        for k, val in zip((0, 1, 2, 3, 4), (x, a, b, lo, hi)):
            self.put(n.inputs[k], val)
        return n.outputs[0]

    def mix(self, f, a, b):
        n = self.new('ShaderNodeMix', data_type='RGBA')
        self.put(n.inputs['Factor'], f)
        socks = [s for s in n.inputs if s.type == 'RGBA']
        self.put(socks[0], a)
        self.put(socks[1], b)
        return next(o for o in n.outputs if o.type == 'RGBA')

    def attr(self, name):
        return self.new('ShaderNodeAttribute', attribute_name=name).outputs['Fac']

    def shader(self, kind, **inp):
        n = self.new(kind)
        for k, v in inp.items():
            k = k.replace('_', ' ')
            if k in n.inputs:
                self.put(n.inputs[k], v)
        return n

    def blend(self, f, a, b):
        n = self.new('ShaderNodeMixShader')
        self.put(n.inputs[0], f)
        self.nt.links.new(a.outputs[0], n.inputs[1])
        self.nt.links.new(b.outputs[0], n.inputs[2])
        return n

    def done(self, sh):
        self.nt.links.new(sh.outputs[0], self.out.inputs['Surface'])
        return self.mat


def leaf_material(K, im):
    g = Nodes(K, 'Neem blade')
    T = g.new('ShaderNodeValue'); T.name = 'T'
    age = g.math('SUBTRACT', T.outputs[0], g.attr('tf'))
    tx = g.new('ShaderNodeTexImage', image=im, interpolation='Cubic')
    uv = g.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    g.put(tx.inputs[0], uv.outputs[0])
    sep = g.new('ShaderNodeSeparateColor')
    g.put(sep.inputs[0], tx.outputs['Color'])
    vein, height, when, tone = sep.outputs[0], sep.outputs[1], sep.outputs[2], tx.outputs['Alpha']
    leaf_tone = g.attr('tone')
    back = g.new('ShaderNodeNewGeometry').outputs['Backfacing']
    # fresh: deep green and glossy above, lighter and matt below, pale ribs
    top = g.mix(tone, (0.019, 0.064, 0.009), (0.045, 0.122, 0.016))
    top = g.mix(leaf_tone, top, (0.125, 0.245, 0.030))
    top = g.mix(g.math('MULTIPLY', vein, 0.80), top, (0.23, 0.33, 0.10))
    und = g.mix(tone, (0.085, 0.175, 0.035), (0.115, 0.215, 0.050))
    und = g.mix(g.math('MULTIPLY', vein, 0.75), und, (0.24, 0.33, 0.11))
    fresh = g.mix(back, top, und)
    k_dry = g.step(age, g.math('MULTIPLY_ADD', tone, 0.035, -0.140), -0.045)
    k_pale = g.step(age, -0.062, -0.012)
    dry = g.mix(vein, g.mix(tone, (0.46, 0.40, 0.120), (0.60, 0.53, 0.22)), (0.70, 0.63, 0.35))
    white = g.mix(vein, (0.88, 0.84, 0.74), (0.93, 0.90, 0.83))
    col = g.mix(k_pale, g.mix(k_dry, fresh, dry), white)
    thr = g.mix(k_pale, g.mix(k_dry, g.mix(vein, (0.24, 0.47, 0.035), (0.12, 0.22, 0.03)), (0.74, 0.60, 0.20)), (0.92, 0.86, 0.74))
    bump = g.new('ShaderNodeBump')
    g.put(bump.inputs['Strength'], 0.75)
    g.put(bump.inputs['Distance'], 0.16 * MM)
    g.put(bump.inputs['Height'], height)
    rough = g.math('ADD', g.mix(back, (0.31,) * 3, (0.58,) * 3), g.math('MULTIPLY', k_dry, 0.32))
    p = g.shader('ShaderNodeBsdfPrincipled', Base_Color=col, Roughness=rough, IOR=1.45, Normal=bump.outputs[0])
    g.put(p.inputs['Coat Weight'], g.math('MULTIPLY', g.math('SUBTRACT', 1.0, k_dry), g.math('SUBTRACT', 0.35, g.math('MULTIPLY', back, 0.35))))
    g.put(p.inputs['Coat Roughness'], 0.22)
    tl = g.shader('ShaderNodeBsdfTranslucent', Color=thr, Normal=bump.outputs[0])
    body = g.blend(0.40, p, tl)
    gone = g.math('GREATER_THAN', g.math('DIVIDE', age, BREAK), when)
    return g.done(g.blend(gone, body, g.shader('ShaderNodeBsdfTransparent')))


def stem_material(K):
    g = Nodes(K, 'Neem stalk')
    T = g.new('ShaderNodeValue'); T.name = 'T'
    age = g.math('SUBTRACT', T.outputs[0], g.attr('tf'))
    red, rib = g.attr('red'), g.attr('rib')
    tc = g.new('ShaderNodeTexCoord')
    nz = g.new('ShaderNodeTexNoise')
    g.put(nz.inputs['Vector'], tc.outputs['Object']); g.put(nz.inputs['Scale'], 900.0); g.put(nz.inputs['Detail'], 3.0)
    n = nz.outputs[0]
    green = g.mix(n, (0.085, 0.155, 0.030), (0.135, 0.215, 0.050))
    ruddy = g.mix(n, (0.150, 0.050, 0.022), (0.230, 0.085, 0.040))
    fresh = g.mix(rib, g.mix(red, green, ruddy), (0.20, 0.30, 0.085))
    k_dry = g.step(age, -0.15, -0.045)
    k_pale = g.step(age, -0.065, -0.005)
    col = g.mix(k_pale, g.mix(k_dry, fresh, g.mix(n, (0.44, 0.33, 0.15), (0.58, 0.47, 0.24))), (0.92, 0.89, 0.81))
    bump = g.new('ShaderNodeBump')
    g.put(bump.inputs['Strength'], 0.5); g.put(bump.inputs['Distance'], 0.10 * MM); g.put(bump.inputs['Height'], n)
    p = g.shader('ShaderNodeBsdfPrincipled', Base_Color=col, Roughness=g.math('MULTIPLY_ADD', k_dry, 0.30, 0.42),
                 Normal=bump.outputs[0], Subsurface_Weight=0.25, Subsurface_Scale=0.6 * MM)
    return g.done(p)


def crystal_material(K):
    g = Nodes(K, 'Niacinamide crystals')
    tone = g.attr('tone')
    col = g.mix(tone, (0.68, 0.665, 0.64), (0.96, 0.95, 0.925))
    p = g.shader('ShaderNodeBsdfPrincipled', Base_Color=col, Roughness=0.30, IOR=1.55)
    tl = g.shader('ShaderNodeBsdfTranslucent', Color=(0.95, 0.93, 0.90))
    return g.done(g.blend(0.36, p, tl))


def powder_material(K):
    g = Nodes(K, 'Niacinamide powder')
    tc = g.new('ShaderNodeTexCoord')
    nz = g.new('ShaderNodeTexNoise')
    g.put(nz.inputs['Vector'], tc.outputs['Object']); g.put(nz.inputs['Scale'], 2600.0); g.put(nz.inputs['Detail'], 3.0)
    bump = g.new('ShaderNodeBump')
    g.put(bump.inputs['Strength'], 0.9); g.put(bump.inputs['Distance'], 0.16 * MM); g.put(bump.inputs['Height'], nz.outputs[0])
    col = g.mix(nz.outputs[0], (0.80, 0.785, 0.76), (0.94, 0.93, 0.905))
    p = g.shader('ShaderNodeBsdfPrincipled', Base_Color=col, Roughness=0.7, Normal=bump.outputs[0],
                 Subsurface_Weight=0.7, Subsurface_Scale=1.4 * MM)
    p.inputs['Subsurface Radius'].default_value = (1.0, 0.93, 0.86)
    return g.done(p)


# ================================================================== meshes
def mesh_object(name, mat):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def fill(me, co, quads, smooth):
    """(Re)build a quad mesh from arrays: co in mm."""
    mats = [m for m in me.materials]
    me.clear_geometry()
    n, k = len(co), len(quads)
    me.vertices.add(n)
    me.vertices.foreach_set('co', (co * MM).astype(np.float32).ravel())
    me.loops.add(k * 4)
    me.polygons.add(k)
    me.polygons.foreach_set('loop_start', np.arange(0, k * 4, 4, dtype=np.int32))
    me.loops.foreach_set('vertex_index', quads.astype(np.int32).ravel())
    me.update(calc_edges=True)
    (me.shade_smooth if smooth else me.shade_flat)()
    if not len(me.materials):
        for m in mats:
            me.materials.append(m)


def put_attr(me, name, data):
    a = me.attributes.get(name) or me.attributes.new(name, 'FLOAT', 'POINT')
    a.data.foreach_set('value', np.asarray(data, np.float32).ravel())


def grid_quads(nu, nv, flip=False, wrap=False):
    a = np.arange(nu * nv).reshape(nu, nv)
    if wrap:
        a = np.concatenate([a, a[:, :1]], 1)
    q = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
    return q[:, ::-1] if flip else q


def build_leaf_mesh(L, im):
    ob = mesh_object('Neem blades', leaf_material(L.K, im))
    me = ob.data
    n1 = NS * NV
    quads = np.concatenate([grid_quads(NS, NV, flip=l[1] < 0) + i * n1 for i, l in enumerate(LEAFLETS)])
    fill(me, leaf_shape(0)['V'].reshape(-1, 3), quads, True)
    put_attr(me, 'tf', S['tf'])
    rng = np.random.default_rng(SEED + 3)
    put_attr(me, 'tone', np.repeat(np.array([l[10] for l in LEAFLETS]), n1))
    uv = np.zeros((NL, NS, NV, 2), np.float32)
    uv[..., 0] = S['s'][None, :, None]
    uv[..., 1] = (np.arange(NL)[:, None, None] + (S['v'][None, None] / VPAD + 1) / 2) / NL
    lay = me.uv_layers.new(name='UVMap')
    lay.data.foreach_set('uv', uv.reshape(-1, 2)[quads.ravel()].ravel())
    S['leaf'] = ob


R_M, R_N = 16, 260                           # rachis tube
M_M, M_N = 8, NA                             # leaflet axis tubes


def stem_radius(x):
    """Stalk radius, mm: a swollen foot, slim, tapering."""
    return 0.62 + 0.42 * np.exp(-(x / 0.045) ** 2) - 0.24 * x + 0.10 * np.exp(-((x - 0.09) / 0.05) ** 2)


def tubes(t, sh):
    """Vertices of the rachis tube, then of the eleven petiolule + midrib tubes."""
    x = sh['x']
    r = stem_radius(x) + 0.10 * sum(np.exp(-((x - l[0]) / 0.012) ** 2) for l in LEAFLETS)
    r = np.interp(np.linspace(0, 1, R_N), x, r) * S['stem_bump'] * (1 - sm(t - S['stem_tf'], 0.0, 0.055))
    dry = sm(t - S['stem_tf'], -0.13, -0.01)
    cen, tan, nor = ((np.stack([np.interp(np.linspace(0, 1, R_N), x, sh[k][:, c]) for c in range(3)], -1)) for k in 'PTN')
    a = np.linspace(0, math.tau, R_M, endpoint=False)
    B = np.cross(tan, nor)
    flat = 1 - 0.18 * np.maximum(0, np.sin(a))                     # rachis: slightly flattened on top
    rr = r[:, None] * (1 + dry[:, None] * S['stem_rough'])          # shrivels and roughens as it dries
    V1 = cen[:, None] + (rr * np.cos(a))[..., None] * B[:, None] + (rr * np.sin(a) * flat)[..., None] * nor[:, None]
    a = np.linspace(0, math.tau, M_M, endpoint=False)
    rm = S['rib_r'] * (1 - sm(t - S['rib_tf'], 0.0, 0.030))
    C = sh['C'] - sh['FN'] * (S['rib_r'] * 0.55 * S['rib_in'])[..., None]
    V2 = (C[:, :, None] + (rm[..., None] * np.cos(a))[..., None] * sh['FB'][:, :, None]
          + (rm[..., None] * np.sin(a))[..., None] * sh['FN'][:, :, None])
    return np.concatenate([V1.reshape(-1, 3), V2.reshape(-1, 3)])


def build_stem_mesh(L):
    rng = np.random.default_rng(SEED + 5)
    x = np.linspace(0, 1, R_N)
    S['stem_bump'] = 1 + 0.05 * noise2(rng, 4, R_N, 1, 26, 2)[1]
    S['stem_rough'] = 0.55 * noise2(rng, R_N, R_M, 90, 6, 2) - 0.10
    S['stem_rough'][:, -1] = (S['stem_rough'][:, 0] + S['stem_rough'][:, -2]) / 2
    S['stem_tf'] = curve(STEM_T, x) + 0.009 * noise2(rng, 4, R_N, 1, 26, 2)[1]
    tl = np.array([l[3] + PET for l in LEAFLETS])
    d = np.linspace(0, 1, NA)[None] * tl[:, None]                   # mm along each leaflet axis
    ls = np.clip((d - PET) / (tl[:, None] - PET), 0, 1)
    S['rib_in'] = sm(d, PET * 0.6, PET * 1.6)
    S['rib_r'] = (0.34 - 0.27 * ls ** 0.8) * (1 + 0.30 * np.exp(-(d / 0.9) ** 2))
    tf = np.stack([np.interp(ls[i], S['s'], S['tf'][i][:, NH]) for i in range(NL)]) + RIB
    tf += 0.006 * noise2(rng, NL, NA, 12, 16, 2)
    S['rib_tf'] = tf
    ob = mesh_object('Neem stalk', stem_material(L.K))
    q = [grid_quads(R_N, R_M, wrap=True)]
    n0 = R_N * R_M
    for i in range(NL):
        q.append(grid_quads(NA, M_M, wrap=True) + n0 + i * NA * M_M)
    # close the cut end of the stalk
    c = np.arange(R_M)
    cap = np.array([[c[0], c[k], c[k + 1], c[k + 2]] for k in range(1, R_M - 2, 2)])
    q.append(cap[:, ::-1])
    fill(ob.data, tubes(0, leaf_shape(0)), np.concatenate(q), True)
    rep = lambda a, m: np.repeat(np.asarray(a).ravel(), m)
    red = 0.95 - 0.55 * sm(x, 0.05, 0.75) + 0.10 * noise2(rng, 4, R_N, 1, 14, 2)[1]
    put_attr(ob.data, 'tf', np.concatenate([rep(S['stem_tf'], R_M), rep(tf, M_M)]))
    put_attr(ob.data, 'red', np.concatenate([rep(red, R_M), rep(0.35 * (1 - ls), M_M)]))
    put_attr(ob.data, 'rib', np.concatenate([np.zeros(n0), rep(sm(d, PET * 0.3, PET * 2), M_M)]))
    S['stem'] = ob


# ================================================================== crystals
def templates():
    """Four habits of niacinamide with one topology (a six-sided prism, 12 points): needle, plate, stout prism, chip."""
    a = np.arange(6) / 6 * math.tau
    hexa = np.stack([np.cos(a), np.sin(a)], -1) * 0.5
    out = []
    # needle: long, narrow, ends cut at a slant
    y = hexa * (1.0, 0.72)
    lo = np.column_stack([-0.5 + 0.10 * y[:, 1] / 0.5 + 0.05 * (np.arange(6) % 2), y * 0.20])
    hi = np.column_stack([0.5 - 0.12 * y[:, 0] / 0.5, y * 0.15])
    out.append((lo, hi))
    # plate: thin, uneven outline
    k = np.array([1.0, 0.82, 1.05, 0.95, 0.78, 1.02])[:, None]
    p = hexa * k * (1.0, 0.72)
    out.append((np.column_stack([p, np.full(6, -0.06)]), np.column_stack([p * 0.93, np.full(6, 0.06)])))
    # stout prism
    p = hexa * (0.55, 0.50)
    lo = np.column_stack([-0.42 + 0.10 * hexa[:, 0], p]); hi = np.column_stack([0.42 - 0.16 * hexa[:, 1], p * 0.86])
    out.append((lo, hi))
    # chip: a broken corner
    k = np.array([1.0, 0.6, 1.1, 0.9, 0.55, 1.0])[:, None]
    p = hexa * k * (0.75, 0.62)
    out.append((np.column_stack([p, np.array([-.2, -.24, -.16, -.2, -.25, -.18])]),
                np.column_stack([p[::1] * 0.6 + 0.06, np.array([.18, .12, .24, .20, .10, .16])])))
    T = np.array([np.concatenate(x) for x in out], np.float32)
    q = [[i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6] for i in range(6)] + [[0, 3, 2, 1], [0, 5, 4, 3], [6, 7, 8, 9], [6, 9, 10, 11]]
    return T, np.array(q, np.int32)


def rotations(ax, an):
    """Rotation matrices from axes (n,3) and angles (n,)."""
    c, s = np.cos(an).astype(np.float32), np.sin(an).astype(np.float32)
    x, y, z = ax.T.astype(np.float32)
    C = 1 - c
    return np.stack([np.stack([c + x * x * C, x * y * C - z * s, x * z * C + y * s], -1),
                     np.stack([y * x * C + z * s, c + y * y * C, y * z * C - x * s], -1),
                     np.stack([z * x * C - y * s, z * y * C + x * s, c + z * z * C], -1)], -2)


def random_axes(rng, n):
    return nrm(rng.normal(size=(n, 3)))


def crystal_sizes(rng, n, mean=0.42, big=0.03, habit=(0.36, 0.20, 0.22, 0.22), top=0.95):
    """Habit and length (mm) of n crystals: mostly fine, a few long needles and clear plates."""
    kind = rng.choice(4, n, p=habit)
    size = np.clip(rng.lognormal(math.log(mean), 0.34, n), 0.13, top)
    size = np.where(kind == 0, size * 1.5, np.where(kind == 1, size * 1.15, size * 0.85))
    b = rng.uniform(size=n) < big
    kind = np.where(b, rng.choice((0, 0, 1), n), kind)
    size = np.where(b, np.where(kind == 0, rng.uniform(1.1, 2.0, n), rng.uniform(0.8, 1.25, n)), size)
    return kind, size.astype(np.float32)


# ---- the pile as a height field
HN = 85                                      # coarse grid, 1 mm
FN = 385                                     # fine grid for the mesh
HX = 42.0
KT = 120


def relax(h, n):
    """Let slopes steeper than the angle of repose slide, the same in every direction; round the crest a little."""
    for _ in range(n):
        gy, gx = np.gradient(h)
        m = np.hypot(gx, gy)
        f = np.maximum(1 - REPOSE / np.maximum(m, 1e-6), np.where(h > 0.45, 0.042, 0.0))
        f = np.maximum(f, 0)
        qx = np.maximum(f[:, 1:], f[:, :-1]) * (h[:, 1:] - h[:, :-1]) * 0.24
        qy = np.maximum(f[1:], f[:-1]) * (h[1:] - h[:-1]) * 0.24
        h[:, :-1] += qx; h[:, 1:] -= qx
        h[:-1] += qy; h[1:] -= qy
    return h


def heights(t, fine=True):
    k = np.clip(t, 0, 1) * (KT - 1)
    i = min(int(k), KT - 2)
    h = S['H'][i] * (1 - (k - i)) + S['H'][i + 1] * (k - i)
    if not fine:
        return h
    h = S['UP'] @ h @ S['UP'].T
    return np.maximum(0, h + S['Hn'] * sm(h, 0.3, 3.0))


def sample(h, x, y):
    n = h.shape[0]
    u = np.clip((x + HX) / (2 * HX) * (n - 1), 0, n - 1.001)
    v = np.clip((y + HX) / (2 * HX) * (n - 1), 0, n - 1.001)
    i, j = u.astype(int), v.astype(int)
    fu, fv = u - i, v - j
    return ((h[j, i] * (1 - fu) + h[j, i + 1] * fu) * (1 - fv) + (h[j + 1, i] * (1 - fu) + h[j + 1, i + 1] * fu) * fv)


def on_leaf(sh, g):
    """Where crystals g (index array) sit on the leaf of shape sh."""
    out = np.zeros((len(g), 3))
    lf = S['f_leaf'][g]
    b = lf >= 0
    if b.any():
        i, u, v = lf[b], S['f_u'][g][b] * (NS - 1), (S['f_v'][g][b] + 1) / 2 * (NV - 1)
        iu, iv = np.clip(u.astype(int), 0, NS - 2), np.clip(v.astype(int), 0, NV - 2)
        fu, fv = (u - iu)[:, None], (v - iv)[:, None]
        q = lambda F: ((F[i, iu, iv] * (1 - fu) + F[i, iu + 1, iv] * fu) * (1 - fv)
                       + (F[i, iu, iv + 1] * (1 - fu) + F[i, iu + 1, iv + 1] * fu) * fv)
        if 'VN' not in sh:
            sh['VN'] = grid_normals(sh['V'])
        out[b] = q(sh['V']) + nrm(q(sh['VN'])) * S['f_off'][g][b][:, None]
    b = ~b
    if b.any():
        nr = len(sh['P'])
        k = S['f_u'][g][b] * (nr - 1)
        i = np.clip(k.astype(int), 0, nr - 2)
        f = (k - i)[:, None]
        q = lambda F: F[i] * (1 - f) + F[i + 1] * f
        a = S['f_v'][g][b][:, None]
        T, N = nrm(q(sh['T'])), nrm(q(sh['N']))
        r = (stem_radius(S['f_u'][g][b]) + 0.02)[:, None]
        out[b] = q(sh['P']) + r * (np.cos(a) * np.cross(T, N) + np.sin(a) * N)
    return out


def bake(rng):
    """Grow the crystals on the leaf, let them fall, pile them up."""
    n = N_FROST
    n_st = 5600
    ar = np.array([l[3] * l[4] for l in LEAFLETS])
    lf = np.concatenate([np.full(n_st, -1), rng.choice(NL, n - n_st, p=ar / ar.sum())])
    u, v = np.zeros(n), np.zeros(n)
    u[:n_st] = np.clip(rng.uniform(0.005, 1.0, n_st), 0, 1)
    v[:n_st] = rng.uniform(0, math.tau, n_st)
    for i in range(NL):                      # even by area: draw along the blade by its width
        m = np.where(lf == i)[0]
        s = np.linspace(0, 1, 200)
        wa, wb = half_width(s, 1, True), half_width(s, 1, False)
        c = np.cumsum(wa + wb + 0.05); c /= c[-1]
        u[m] = np.interp(rng.uniform(size=len(m)), c, s)
        pa = np.interp(u[m], s, (wa + 1e-3) / (wa + wb + 2e-3))
        v[m] = np.where(rng.uniform(size=len(m)) < pa, 1, -1) * rng.uniform(0, 0.99, len(m))
    S.update(f_leaf=lf, f_u=u, f_v=v)
    kind, size = crystal_sizes(rng, n, 0.25, 0.0, (0.05, 0.20, 0.38, 0.37), 0.42)
    S['f_off'] = np.where(rng.uniform(size=n) < 0.55, 1, -1) * (0.04 + 0.18 * size)
    # when each one is due: with the cell of the blade it sits on
    tf, wh = np.zeros(n), np.zeros(n)
    b = lf >= 0
    iu = np.clip((u[b] * (NS - 1)).round().astype(int), 0, NS - 1)
    iv = np.clip(((v[b] + 1) / 2 * (NV - 1)).round().astype(int), 0, NV - 1)
    tf[b] = S['tf'][lf[b], iu, iv]
    wh[b] = when_at(lf[b], u[b], v[b]) * BREAK
    rib = b & (np.abs(v) < 0.07)
    wh[rib] = RIB + 0.030 * rng.uniform(0.1, 0.9, rib.sum())
    tf[~b] = np.interp(u[~b], np.linspace(0, 1, R_N), S['stem_tf'])
    wh[~b] = 0.050 * rng.uniform(0.1, 1.0, (~b).sum())
    rel = tf + wh + rng.uniform(0.0, 0.006, n)
    S.update(f_tf=tf, f_rel=rel, f_kind=kind, f_size=size, f_grow=rng.uniform(-0.055, -0.005, n))
    # where they are when they let go
    p0 = np.zeros((n, 3))
    steps = 220
    k = np.clip((rel * steps).round().astype(int), 0, steps)
    for i in np.unique(k):
        g = np.where(k == i)[0]
        p0[g] = on_leaf(leaf_shape(i / steps), g)
    # where they land: nearly straight below, drawn a little together, so that the heap starts small under the
    # part that crumbles and ends in the middle of the dish
    ts = np.linspace(0, 1, 41)
    mean = np.zeros((41, 2))
    for a, q in enumerate(ts):
        w = np.exp(-((rel - q) / 0.035) ** 2) + 1e-9
        mean[a] = (p0[:, :2] * w[:, None]).sum(0) / w.sum()
    under = lambda q: np.stack([np.interp(np.clip(q, 0.24, 0.70), ts, mean[:, a]) for a in (0, 1)], -1)
    d = p0[:, :2] - under(rel)
    r = np.linalg.norm(d, axis=1, keepdims=True)
    wide = (0.42 + 0.58 * sm(rel, 0.42, 0.68))[:, None]
    land = DRAW * under(rel) * (1 - 0.75 * sm(rel, 0.44, 0.62))[:, None] + d / np.maximum(r, 1e-6) * 13 * wide * np.tanh(r / 22) + rng.normal(0, 1.4, (n, 2))
    r = np.linalg.norm(land, axis=1, keepdims=True)
    land *= np.minimum(1, 36.5 / np.maximum(r, 1e-6))
    v_t = V_FALL * np.clip((size / 0.45) ** 0.4, 0.65, 1.35) * rng.uniform(0.85, 1.15, n)
    hl = np.zeros(n)
    X = np.linspace(-HX, HX, HN)
    gk = np.exp(-(np.arange(-7, 8) / 2.2) ** 2 / 2); gk /= gk.sum()
    loose = None
    for turn in range(3):
        if turn == 1:                        # the foot thins out into single crystals lying on the glass
            m = 2600
            fi = rng.uniform(-math.pi, math.pi, m)
            rr = np.linspace(38, 5, 100)
            hh = sample(S['H'][-1], rr[:, None] * np.cos(fi), rr[:, None] * np.sin(fi))
            foot = rr[np.argmax(hh > 0.45, 0)] + 1.2 * np.sin(3 * fi + 1) + 0.8 * np.sin(7 * fi)
            foot = np.minimum(foot - 1.5 + rng.exponential(2.1, m), rng.uniform(32, 36, m))
            goal = np.stack([foot * np.cos(fi), foot * np.sin(fi)], -1)
            # they come down with the others and roll on down the flank: take ones that land on that side
            src = rng.permutation(np.where((lf >= 0) & (rel > 0.57) & (np.hypot(*land.T) > 2.5))[0])[:9000]
            off = np.abs((np.arctan2(land[src, 1], land[src, 0])[None] - fi[:, None] + math.pi) % math.tau - math.pi)
            off = np.where(off < 0.22, rng.uniform(0, 0.22, off.shape), off)
            pick = np.zeros(m, int)
            for a in range(m):
                pick[a] = np.argmin(off[a])
                off[:, pick[a]] = 9
            loose = src[pick]
            # while the heap is still small its edge is loose as well (those crystals are covered later)
            early = rng.permutation(np.where((lf >= 0) & (rel > 0.36) & (rel < 0.57))[0])[:1300]
            spot = np.zeros((len(early), 2))
            rr = np.linspace(26, 0, 53)
            for a, e in enumerate(early):
                h = heights(rel[e] + 0.09, False)
                o = np.array([(h * X[None]).sum(), (h * X[:, None]).sum()]) / max(h.sum(), 1e-6)
                f = math.atan2(*(land[e] - o)[::-1]) + rng.normal(0, 0.5)
                u = np.array([math.cos(f), math.sin(f)])
                q = sample(h, o[0] + rr * u[0], o[1] + rr * u[1])
                spot[a] = o + u * (rr[np.argmax(q > 0.22)] - 0.8 + rng.exponential(1.7))
            loose, goal = np.concatenate([loose, early]), np.concatenate([goal, spot])
            goal *= np.minimum(1, 36 / np.maximum(np.linalg.norm(goal, axis=1, keepdims=True), 1e-6))
            size[loose] = np.clip(rng.lognormal(math.log(0.33), 0.30, len(loose)), 0.18, 0.55)
            kind[loose] = rng.choice((1, 2, 3), len(loose), p=(0.2, 0.4, 0.4))
        drop = np.maximum(p0[:, 2] - FLOOR - hl - 0.12, 0.05)
        tt = drop / v_t + TAU                                       # drop = v (T - tau (1 - e^(-T/tau)))
        for _ in range(12):
            tt -= (v_t * (tt - TAU * (1 - np.exp(-tt / TAU))) - drop) / np.maximum(v_t * (1 - np.exp(-tt / TAU)), v_t * 0.05)
            tt = np.maximum(tt, 1e-4)
        tl = np.minimum(rel + tt, 0.86)
        H = np.zeros((KT, HN, HN))
        h = np.zeros((HN, HN))
        # every grain stands for a share of the powder, so that the heap grows steadily to the end
        den, ed = np.histogram(tl, 60, (0, 0.9))
        den = np.convolve(den, np.ones(7) / 7, 'same') + n / 400
        z = np.clip((tl - 0.24) / 0.50, 0, 1)
        wt = z ** 3.6 / den[np.clip(np.digitize(tl, ed) - 1, 0, 59)] * np.where(b, 1.0, 0.30)
        wt *= V_PILE / wt.sum()
        kk = np.clip(np.ceil(tl * (KT - 1)).astype(int), 0, KT - 1)
        for q in range(KT):
            g = kk == q
            if g.any():
                e, _, _ = np.histogram2d(land[g, 1], land[g, 0], bins=HN, range=[[-HX - .5, HX + .5]] * 2, weights=wt[g])
                e = np.apply_along_axis(lambda z: np.convolve(z, gk, 'same'), 0, e)
                e = np.apply_along_axis(lambda z: np.convolve(z, gk, 'same'), 1, e)
                o = DRAW * under(q / (KT - 1)) * (1 - sm(q / (KT - 1), 0.40, 0.58))
                mid = np.exp(-((X[None] - o[0]) ** 2 + (X[:, None] - o[1]) ** 2) / (2 * 7.8 ** 2))
                mid /= mid.sum()
                k = 0.30 + 0.70 * (1 - sm(q / (KT - 1), 0.30, 0.52))      # later grains roll down the flanks: one round heap
                h = relax(h + e * k + mid * e.sum() * (1 - k), 170)
            H[q] = h
        for q in range(1, KT):
            H[q] = np.maximum(H[q], H[q - 1])
        S['H'] = H.astype(np.float32)
        for q in range(KT):
            g = kk == q
            if g.any():
                hl[g] = sample(H[q], land[g, 0], land[g, 1])
    S.update(f_p0=p0, f_land=land, f_T=tl - rel, f_tl=tl, f_v=v)
    S['f_vt'] = v_t
    S['f_ax'], S['f_an'], S['f_om'] = random_axes(rng, n), rng.uniform(0, math.tau, n), rng.uniform(20, 90, n) * rng.choice((-1, 1), n)
    # fine relief of the pile, then the exact landing height
    S['UP'] = bspline(FN, HN)
    S['Hn'] = (0.42 * noise2(rng, FN, FN, 15, 15, 1) + 0.24 * noise2(rng, FN, FN, 42, 42, 1)
               + 0.20 * noise2(rng, FN, FN, 120, 120, 1)).astype(np.float32)
    for q in range(KT):
        g = kk == q
        if g.any():
            hl[g] = sample(heights(q / (KT - 1)), land[g, 0], land[g, 1])
    S['f_zl'] = FLOOR + hl + 0.10 + 0.10 * size
    S['f_roll'] = np.zeros(n)                                       # how long they roll, and to where
    S['f_roll'][loose] = rng.uniform(0.06, 0.12, len(loose))
    S['f_goal'] = land.copy()
    S['f_goal'][loose] = goal
    S['f_zg'] = S['f_zl'].copy()
    for i, (x, y) in zip(loose, goal):
        S['f_zg'][i] = FLOOR + 0.10 * size[i] + float(sample(heights(tl[i] + S['f_roll'][i], False), np.array([x]), np.array([y]))[0])
    S['f_ax'] = nrm(S['f_ax'] * np.array([0.45, 0.45, 1.0]))
    S['f_ax'][loose] = nrm(rng.normal(size=(len(loose), 3)) * 0.07 + np.array([0, 0, 1.0]))      # they come to lie flat
    top = heights(1.0, False)
    ridge = sum((top[1:-1, 1:-1] > np.roll(np.roll(top, a, 0), b, 1)[1:-1, 1:-1]).astype(int)
                for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)
    pk = np.argwhere((ridge == 8) & (top[1:-1, 1:-1] > 4))
    print('LAB1 summits', [(int(i + 1 - HX), int(j + 1 - HX), round(float(top[j + 1, i + 1]), 1)) for j, i in pk], 'loose', len(loose),
          'section x', np.round(top[42, 10:75:4], 1), 'section y', np.round(top[10:75:4, 42], 1), flush=True)
    # crystals inside the pile
    hf = heights(1.0)
    m = N_PILE
    rr = 38 * np.sqrt(rng.uniform(size=m * 3)); aa = rng.uniform(0, math.tau, m * 3)
    x, y = rr * np.cos(aa), rr * np.sin(aa)
    hh = sample(hf, x, y)
    keep = rng.uniform(size=m * 3) < hh / hf.max()
    x, y, hh = x[keep][:m], y[keep][:m], hh[keep][:m]
    m = len(x)
    S['p_xy'] = np.stack([x, y], -1).astype(np.float32)
    S['p_h'] = (rng.uniform(0, 1, m) * hh).astype(np.float32)
    S['p_kind'], S['p_size'] = crystal_sizes(rng, m, 0.40, 0.035)
    # crystals lie down: flat and stubby where the powder is thin (the foot), at gentle angles further up
    low = S['p_h'] < 1.1
    stub = low & (S['p_kind'] == 0) & (rng.uniform(size=m) < 0.92)
    S['p_kind'] = np.where(stub, rng.choice((2, 3), m), S['p_kind'])
    S['p_size'] = np.where(low, np.clip(S['p_size'], 0.16, 0.50), S['p_size']).astype(np.float32)
    long = S['p_size'] > 0.75
    tilt = rng.normal(size=m) * np.where(low, 0.10, np.where(long, 0.30, 0.65))
    a = rng.uniform(0, math.tau, m)
    S['p_R'] = np.einsum('nij,njk->nik', rotations(np.stack([np.cos(a), np.sin(a), 0 * a], -1), tilt),
                         rotations(np.tile([0, 0, 1.0], (m, 1)), rng.uniform(0, math.tau, m)))
    S['p_tone'] = rng.uniform(0, 0.92, m).astype(np.float32)
    S['f_tone'] = rng.uniform(0.55, 1, n).astype(np.float32)
    print('LAB1 pile peak %.1f mm, last landing t=%.3f, land r max %.1f, volume %.0f, pile crystals %d' % (
        hf.max(), tl.max(), np.linalg.norm(land, axis=1).max(), H[-1].sum(), m), flush=True)


def fallen(t, g, hf):
    """Positions of crystals g that have let go."""
    ta = np.clip(t - S['f_rel'][g], 0, None)
    T = np.maximum(S['f_T'][g], 1e-5)
    k = np.minimum(ta, T)
    v = S['f_vt'][g]
    drop = v * (k - TAU * (1 - np.exp(-k / TAU)))
    full = v * (T - TAU * (1 - np.exp(-T / TAU)))
    p0 = S['f_p0'][g]
    q = np.clip(k / T, 0, 1)
    e = np.clip(q / 0.85, 0, 1)
    e = e * e * (3 - 2 * e)
    out = np.empty((len(g), 3))
    out[:, :2] = p0[:, :2] + (S['f_land'][g] - p0[:, :2]) * e[:, None]
    out[:, 2] = p0[:, 2] - (p0[:, 2] - S['f_zl'][g]) * drop / np.maximum(full, 1e-6)
    m = np.where((S['f_roll'][g] > 0) & (ta > T))[0]
    if len(m):                               # down the flank and out onto the glass
        i = g[m]
        q = np.clip((ta[m] - T[m]) / S['f_roll'][i], 0, 1)
        e = (1 - (1 - q) ** 2)[:, None]
        xy = S['f_land'][i] * (1 - e) + S['f_goal'][i] * e
        out[m, :2] = xy
        out[m, 2] = np.where(q >= 1, S['f_zg'][i], FLOOR + sample(hf, xy[:, 0], xy[:, 1]) + 0.12 * S['f_size'][i] + 0.05)
        k[m] += 0.5 * S['f_roll'][i] * e[:, 0]
    return out, k


def crystals(t, sh, hf):
    pos, rot, size, kind, tone = [], [], [], [], []
    # on the leaf and in the air
    age = t - S['f_tf']
    grow = sm(age, S['f_grow'] - 0.03, S['f_grow'] + 0.03)
    on = np.where((grow > 0.02) & (t < S['f_rel']))[0]
    if len(on):
        pos.append(on_leaf(sh, on))
        rot.append(rotations(S['f_ax'][on], S['f_an'][on]))
        size.append(S['f_size'][on] * grow[on]); kind.append(S['f_kind'][on]); tone.append(S['f_tone'][on])
    off = np.where(t >= S['f_rel'])[0]
    if len(off):
        p, k = fallen(t, off, hf)
        top = sample(hf, p[:, 0], p[:, 1]) + FLOOR
        see = (t < S['f_tl'][off] + S['f_roll'][off]) | (p[:, 2] > top - 0.5)
        p, k, off = p[see], k[see], off[see]
        pos.append(p)
        rot.append(rotations(S['f_ax'][off], S['f_an'][off] + S['f_om'][off] * k))
        size.append(S['f_size'][off]); kind.append(S['f_kind'][off]); tone.append(S['f_tone'][off])
    # the top layer of the pile
    h = sample(hf, S['p_xy'][:, 0], S['p_xy'][:, 1])
    dz = h - S['p_h']
    g = np.where((dz > 0.0) & (dz < 1.0) & (h > 0.05))[0]
    if len(g):
        pos.append(np.column_stack([S['p_xy'][g], FLOOR + S['p_h'][g] + 0.10]))
        rot.append(S['p_R'][g])
        size.append(S['p_size'][g] * sm(dz[g], 0.0, 0.18)); kind.append(S['p_kind'][g]); tone.append(S['p_tone'][g])
    me = S['grains'].data
    if not pos:
        fill(me, np.zeros((4, 3)) - 50, np.array([[0, 1, 2, 3]]), False)
        put_attr(me, 'tone', np.zeros(4))
        return 0
    pos, rot, size, kind, tone = (np.concatenate(a) for a in (pos, rot, size, kind, tone))
    T, Q = S['tpl']
    co = np.einsum('nij,nkj->nki', rot, T[kind] * size[:, None, None].astype(np.float32)) + pos[:, None].astype(np.float32)
    n = len(pos)
    low = np.maximum(FLOOR + 0.02 - co[..., 2].min(1), 0)           # rest on the glass, not in it
    co[..., 2] += low[:, None]
    fill(me, co.reshape(-1, 3), (Q[None] + 12 * np.arange(n, dtype=np.int32)[:, None, None]).reshape(-1, 4), False)
    put_attr(me, 'tone', np.repeat(tone, 12))
    return n


def powder(hf):
    me = S['powder'].data
    z = hf - 0.50
    keep = z > 0
    a = np.arange(FN * FN).reshape(FN, FN)
    any_ = keep[:-1, :-1] | keep[1:, :-1] | keep[:-1, 1:] | keep[1:, 1:]
    j, i = np.where(any_)
    if not len(j):
        fill(me, np.zeros((4, 3)) - 50, np.array([[0, 1, 2, 3]]), True)
        return
    q = np.stack([a[j, i], a[j, i + 1], a[j + 1, i + 1], a[j + 1, i]], -1)
    used, inv = np.unique(q, return_inverse=True)
    ax = np.linspace(-HX, HX, FN)
    co = np.stack([ax[used % FN], ax[used // FN], FLOOR + 0.02 + np.maximum(z.ravel()[used], 0)], -1)
    fill(me, co, inv.reshape(-1, 4), True)


# ================================================================== the two calls of the kit
def build(L):
    global FLOOR
    FLOOR = L.DISH_FLOOR / MM
    leaf_setup(np.random.default_rng(SEED))
    im = paint_atlas(np.random.default_rng(SEED + 1))
    build_leaf_mesh(L, im)
    build_stem_mesh(L)
    S['tpl'] = templates()
    S['grains'] = mesh_object('Niacinamide crystals', crystal_material(L.K))
    S['powder'] = mesh_object('Niacinamide powder', powder_material(L.K))
    bake(np.random.default_rng(SEED + 2))
    # a soft warm light from the camera side on the leaf and the powder only (the dish keeps the kit's lighting)
    own = bpy.data.collections.new('LL neem')
    for k in ('leaf', 'stem', 'grains', 'powder'):
        own.objects.link(S[k])
    L.subject_light('Neem front', -14, 22, 0.52, (0.30, 0.22), 3.3, color=(1.0, 0.945, 0.875)).light_linking.receiver_collection = own
    check(L)


def check(L):
    """Stay in the box, and out of the glass."""
    bpy.context.view_layer.update()
    for i, l in enumerate(LEAFLETS):
        q = leaf_shape(0)['C'][i, -1]
        print('LAB1 tip %d (%.0f, %.0f, %.0f)' % (i, *q), end='; ')
    print()
    foot = lambda q: math.sqrt((heights(q, False) > 0.3).sum() / math.pi)
    print('LAB1 heap radius', ' '.join('%.2f:%.0f%%' % (q, 100 * foot(q) / foot(1.0)) for q in (.4, .5, .58, .65, .7, .75, .88)), 'final %.1f mm' % foot(1.0))
    print('LAB1 volume share by t', ' '.join('%.2f:%.0f%%' % (q, 100 * heights(q, False).sum() / S['H'][-1].sum()) for q in (.3, .4, .5, .6, .7, .8, .88)))
    for t in (0, 0.2, 0.35, 0.5, 0.65):
        V = leaf_shape(t)['V']
        live = (t - S['tf']) < BREAK
        p = V[live]
        r = np.hypot(p[:, 0], p[:, 1])
        glass = (p[:, 2] < 13.3) & (r > 40.0) & (r < 42.2)
        who = sorted(set(np.where(live & (V[..., 2] < 13.3) & (np.hypot(V[..., 0], V[..., 1]) > 40.0) & (np.hypot(V[..., 0], V[..., 1]) < 42.2))[0]))
        c = [L.project(q * MM) for q in p[::97]]
        print('LAB1 t=%.2f x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f | frame x %.3f..%.3f y %.3f..%.3f | in glass %d %s' % (
            t, *(f(p[:, k]) for k in range(3) for f in (np.min, np.max)), min(a[0] for a in c), max(a[0] for a in c),
            min(a[1] for a in c), max(a[1] for a in c), glass.sum(), who), flush=True)


def pose(L, t):
    t = float(t)
    for ob in ('leaf', 'stem'):
        S[ob].data.materials[0].node_tree.nodes['T'].outputs[0].default_value = t
    sh = leaf_shape(t)
    gone = t > 0.716
    for ob in ('leaf', 'stem'):
        S[ob].hide_render = gone
    if not gone:
        me = S['leaf'].data
        me.vertices.foreach_set('co', (sh['V'] * MM).astype(np.float32).ravel())
        me.update()
        me = S['stem'].data
        me.vertices.foreach_set('co', (tubes(t, sh) * MM).astype(np.float32).ravel())
        me.update()
    hf = heights(t)
    powder(hf)
    n = crystals(t, sh, hf)
    print('LAB1 t=%.3f crystals %d, triangles about %.2f M' % (
        t, n, (n * 20 + 2 * len(S['powder'].data.polygons) + 2 * len(S['leaf'].data.polygons)) / 1e6), flush=True)

# the leaf starts to change at t 0.09 and the last grain lies still at 0.80 (see lab_kit.pair_time)
SPAN = (0.085, 0.80, 5)
