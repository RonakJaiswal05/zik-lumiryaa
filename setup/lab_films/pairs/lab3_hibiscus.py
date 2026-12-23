"""LUMIRYAA leaf to lab, pair 3: hibiscus becomes SPF 50 PA+++ cream.

How the change works: a spent hibiscus really does close by furling its five overlapping petals around the
staminal column into a twisted roll. Here it furls the same way, the red drains out of the petals from their
edges (the veins hold it longest), and the soft roll sinks into one mound of cream. Each petal is one fold of the
final swirl and the tip of the roll is the curled peak, so nothing is swapped: it is one surface from start to end.

All five petals live in one set of coordinates around the flower's axis: s runs from the base to the margin,
phi around the axis. Everything that moves the petals is a function of (s, phi), so overlapping layers can
never cross. From SDF_T on, the petals have become thick enough to be fused as one solid (voxel union with
soft inner corners), which is what makes the folds read as cream and not as five sheets.
"""
import math

import bpy
import numpy as np

import nc_kit as K

MM = 0.001
D2R = math.pi / 180
NU, NV = 230, 240
ANG = 72 * D2R
SDF_T = 0.40
SPAN = (0.095, 0.865, 5)     # the part of the pair's time in which things move, and the still frames at the end
S = {}


# ---------------------------------------------------------------- numeric helpers
def curve(xs, ys, sm=0.05, n=1121, x1=1.12):
    """A smooth table through the points (straight on past both ends)."""
    X = np.linspace(0, x1, n)
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    Y = np.interp(X, xs, ys)
    m = X > xs[-1]
    Y[m] = ys[-1] + (X[m] - xs[-1]) * (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
    w = max(2, int(3 * sm / x1 * n))
    k = np.exp(-0.5 * (np.arange(-w, w + 1) / (sm / x1 * n)) ** 2)
    k /= k.sum()
    P = np.concatenate([2 * Y[0] - Y[w:0:-1], Y, 2 * Y[-1] - Y[-2:-w - 2:-1]])
    Y = np.convolve(P, k, 'valid')
    return X, Y


def ev(tab, x):
    return np.interp(x, tab[0], tab[1])


def sst(x, a, b):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def ease(x, e=0.28):
    """0 to 1 at an even pace, with soft ends (the site adds its own ease on top)."""
    x = np.clip(x, 0, 1)
    v = 1 / (1 - e)
    return np.where(x < e, v * x * x / (2 * e), np.where(x > 1 - e, 1 - v * (1 - x) ** 2 / (2 * e), v * (x - e / 2)))


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k):
    return 0.5 * (a + b + np.sqrt((a - b) ** 2 + k * k))


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def mix(a, b, k):
    return a + (b - a) * k


def new_mesh(name, verts, faces, attrs=None, mat=None, smooth=True):
    """verts (n,3); faces: list of index arrays (m,3) and/or (m,4)."""
    me = bpy.data.meshes.new(name)
    nl = sum(f.size for f in faces)
    nf = sum(len(f) for f in faces)
    me.vertices.add(len(verts))
    me.vertices.foreach_set('co', np.asarray(verts, np.float32).ravel())
    me.loops.add(nl)
    me.loops.foreach_set('vertex_index', np.concatenate([f.ravel() for f in faces]).astype(np.int32))
    me.polygons.add(nf)
    tot = np.concatenate([np.full(len(f), f.shape[1]) for f in faces])
    me.polygons.foreach_set('loop_start', (np.cumsum(tot) - tot).astype(np.int32))
    me.polygons.foreach_set('use_smooth', np.full(nf, smooth))
    for k, v in (attrs or {}).items():
        v = np.asarray(v, np.float32)
        t = 'FLOAT_VECTOR' if v.ndim == 2 else 'FLOAT'
        at = me.attributes.new(k, t, 'POINT')
        at.data.foreach_set('vector' if v.ndim == 2 else 'value', v.ravel())
    me.update(calc_edges=True)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def set_verts(ob, v):
    ob.data.vertices.foreach_set('co', np.asarray(v, np.float32).ravel())
    ob.data.update()


def grid_faces(nu, nv, off=0, wrap=False):
    j = np.arange(nv if wrap else nv - 1)
    i = np.arange(nu - 1)[:, None]
    j2 = (j + 1) % nv
    a, b, c, d = i * nv + j, i * nv + j2, (i + 1) * nv + j2, (i + 1) * nv + j
    return np.stack([a, b, c, d], -1).reshape(-1, 4) + off


def signed_volume(v, quads):
    a, b, c, d = (v[quads[:, i]] for i in range(4))
    return (np.einsum('ij,ij->i', a, np.cross(b, c)) + np.einsum('ij,ij->i', a, np.cross(c, d))).sum() / 6


# ---------------------------------------------------------------- shader helpers
class Nodes:
    def __init__(self, name):
        self.mat, self.nt, self.out = K._mat(name)

    def n(self, typ, **props):
        x = self.nt.nodes.new('ShaderNode' + typ)
        for k, v in props.items():
            setattr(x, k, v)
        return x

    def put(self, sock, v):
        if hasattr(v, 'links'):
            self.nt.links.new(v, sock)
        elif isinstance(v, (tuple, list)) and len(v) == 3 and sock.type == 'RGBA':
            sock.default_value = tuple(v) + (1,)
        else:
            sock.default_value = v

    def m(self, op, *a, clamp=False):
        x = self.n('Math', operation=op, use_clamp=clamp)
        for i, v in enumerate(a):
            self.put(x.inputs[i], v)
        return x.outputs[0]

    def ss(self, v, a, b, lo=0.0, hi=1.0):
        x = self.n('MapRange', interpolation_type='SMOOTHSTEP')
        for i, q in enumerate((v, a, b, lo, hi)):
            self.put(x.inputs[i], q)
        return x.outputs[0]

    def mix(self, f, a, b, mode='MIX'):
        x = self.n('Mix', data_type='RGBA', blend_type=mode)
        self.put(x.inputs[0], f)
        self.put(x.inputs[6], a)
        self.put(x.inputs[7], b)
        return x.outputs[2]

    def bsdf(self, typ='BsdfPrincipled', **kw):
        x = self.n(typ)
        for k, v in kw.items():
            self.put(x.inputs[k.replace('_', ' ')], v)
        return x.outputs[0]

    def val(self, name, v=0.0):
        x = self.n('Value')
        x.name = x.label = name
        x.outputs[0].default_value = v
        return x.outputs[0]

    def noise(self, vec, scale, detail=3.0, rough=0.5):
        x = self.n('TexNoise')
        self.put(x.inputs['Vector'], vec)
        self.put(x.inputs['Scale'], scale)
        self.put(x.inputs['Detail'], detail)
        self.put(x.inputs['Roughness'], rough)
        return x.outputs[0]

    def mixsh(self, f, a, b):
        x = self.n('MixShader')
        self.put(x.inputs[0], f)
        self.nt.links.new(a, x.inputs[1])
        self.nt.links.new(b, x.inputs[2])
        return x.outputs[0]

    def done(self, sh):
        self.nt.links.new(sh, self.out.inputs['Surface'])
        return self.mat


IVORY = (0.86, 0.765, 0.655)


def half_width():
    """Half the width of a petal in mm along its length: a narrow claw, then broad and round."""
    return curve((0, .10, .20, .35, .50, .65, .80, 1.0), (4.6, 7.0, 12.5, 22.5, 30.0, 34.5, 35.5, 33.5), 0.045)


def vein_image(W):
    """Five petals side by side: R = the branching veins, G = their soft relief. Rows run base to margin."""
    PW, PH = 1280, 1536
    im = np.zeros((PH, PW * 5, 4), np.float32)
    im[..., 3] = 1
    s = (np.arange(PH) + .5) / PH
    x = ((np.arange(PW) + .5) / PW * 2 - 1)[None, :]
    wmm = ev(W, s)[:, None]
    for p in range(5):
        rng = np.random.default_rng(310 + p)
        R = np.zeros((PH, PW), np.float32)
        G = np.zeros((PH, PW), np.float32)

        def draw(xc, s0, w0, amp):
            nonlocal R, G
            a = max(0, int(s0 * PH))
            c0 = int(np.clip((xc[a:].min() - .16 + 1) / 2, 0, 1) * PW)      # only the columns it can reach
            c1 = int(np.clip((xc[a:].max() + .16 + 1) / 2, 0, 1) * PW)
            if c1 - c0 < 2:
                return
            q = np.abs(x[:, c0:c1] - xc[a:, None]) * wmm[a:]
            life = (s[a:, None] - s0) / (1.02 - s0)
            wd = w0 * (1 - .62 * life) + .045
            f = amp * np.clip(1 - .38 * life, 0, 1) * np.clip((s[a:, None] - s0) / .03 + (s0 < .01), 0, 1)
            np.maximum(R[a:, c0:c1], f * np.exp(-(q / wd) ** 2), out=R[a:, c0:c1])
            np.maximum(G[a:, c0:c1], f * np.exp(-(q / (wd * 3.4)) ** 2), out=G[a:, c0:c1])

        def wob(sc):
            z = sum(rng.normal(0, 1) * np.sin(2 * math.pi * (k * s + rng.random())) / k ** 1.2 for k in range(1, 7))
            return z * sc * s

        nmain = 11
        xs = np.linspace(-.82, .82, nmain) + rng.normal(0, .042, nmain)
        for k, xk in enumerate(xs):
            mid = k == nmain // 2
            c0 = xk * (.62 + .38 * s ** .6) + wob(.010)
            draw(c0, 0.0, .30 if mid else rng.uniform(.17, .24), 1.0 if mid else rng.uniform(.65, .95))
            for sg in (-1, 1):
                for rep in range(2):
                    s1 = rng.uniform(.20, .38) + rep * .27
                    d = np.maximum(s - s1, 0)
                    c1 = c0 + sg * (.135 - .03 * rep) * d ** .80 * rng.uniform(.8, 1.2) + wob(.006) * (d > 0) * np.minimum(d * 8, 1)
                    draw(c1, s1, .145, rng.uniform(.5, .78))
                    for sg2 in (-1, 1):
                        s2 = s1 + rng.uniform(.13, .30)
                        if s2 > .93:
                            continue
                        d2 = np.maximum(s - s2, 0)
                        c2 = c1 + sg2 * .115 * d2 ** .82 * rng.uniform(.8, 1.3)
                        draw(c2, s2, .10, rng.uniform(.38, .58))
                        for sg3 in (-1, 1):
                            s3 = s2 + rng.uniform(.06, .2)
                            if s3 < .94:
                                draw(c2 + sg3 * .10 * np.maximum(s - s3, 0) ** .85, s3, .075, rng.uniform(.26, .44))
        im[:, p * PW:(p + 1) * PW, 0] = R
        im[:, p * PW:(p + 1) * PW, 1] = G
    return im


def petal_material(img):
    N = Nodes('Hibiscus petal to cream')
    at = N.n('Attribute', attribute_name='pa')
    sep = N.n('SeparateXYZ')
    N.put(sep.inputs[0], at.outputs['Vector'])
    au, s, em = sep.outputs
    tx = N.n('TexImage', interpolation='Cubic', extension='EXTEND')
    tx.image = img
    uv = N.n('CombineXYZ')
    N.put(uv.inputs[0], au)
    N.put(uv.inputs[1], s)
    N.put(tx.inputs[0], uv.outputs[0])
    ch = N.n('SeparateColor')
    N.put(ch.inputs[0], tx.outputs[0])
    vein, relief = ch.outputs[0], ch.outputs[1]
    mmv = N.n('CombineXYZ')                              # millimetres on the petal
    N.put(mmv.inputs[0], N.m('MULTIPLY', au, 330.0))
    N.put(mmv.inputs[1], N.m('MULTIPLY', s, 62.0))
    P = mmv.outputs[0]
    streakv = N.n('CombineXYZ')
    N.put(streakv.inputs[0], N.m('MULTIPLY', au, 330.0))
    N.put(streakv.inputs[1], N.m('MULTIPLY', s, 9.0))
    streak = N.noise(streakv.outputs[0], .55, 4.0, .6)
    mott = N.noise(P, .16, 4.0, .55)
    fine = N.noise(P, 2.2, 3.0, .6)
    cells = N.n('TexVoronoi', feature='DISTANCE_TO_EDGE')
    N.put(cells.inputs['Vector'], P)
    N.put(cells.inputs['Scale'], .62)
    net = N.ss(cells.outputs[0], .0, .10, 1.0, 0.0)

    # the living colour: luminous scarlet, lighter towards the margin, crimson throat running out along the veins
    body = N.mix(N.ss(mott, .30, .72), (0.52, 0.0045, 0.014), (0.70, 0.0110, 0.021))
    edge = N.ss(N.m('ADD', em, N.m('MULTIPLY', mott, 7.0)), 14.0, 2.5)
    body = N.mix(N.m('MULTIPLY', edge, .60), body, (0.90, 0.070, 0.072))
    dark = N.val('dark', 1.0)                            # the darkest reds (veins, throat) leave first
    body = N.mix(N.m('MULTIPLY', N.m('MULTIPLY', vein, .78), dark), body, (0.23, 0.0010, 0.010))
    body = N.mix(N.m('MULTIPLY', net, .10), body, (0.50, 0.006, 0.014))
    reach = N.m('ADD', s, N.m('MULTIPLY', N.m('SUBTRACT', streak, .5), -.26))
    reach = N.m('SUBTRACT', reach, N.m('MULTIPLY', vein, .10))
    throat = N.ss(reach, .36, .13)
    body = N.mix(N.m('MULTIPLY', N.m('MULTIPLY', throat, .93), dark), body, (0.150, 0.0008, 0.010))

    # the red leaves evenly, by way of coral and blush: the margin a little ahead, the throat and the base last
    d = N.m('MULTIPLY', N.ss(em, 0.0, 26.0), .20)
    d = N.m('ADD', d, N.m('MULTIPLY', N.ss(s, .46, .08), .52))
    d = N.m('ADD', d, N.m('MULTIPLY', vein, .07))
    d = N.m('ADD', d, N.m('MULTIPLY', N.m('SUBTRACT', mott, .5), .10))
    k = N.m('DIVIDE', N.m('SUBTRACT', N.val('drain'), d), .72, clamp=True)
    c1 = N.mix(N.ss(k, .0, .40), body, (0.80, 0.115, 0.088))
    c2 = N.mix(N.ss(k, .28, .70), c1, (0.90, 0.44, 0.375))
    col = N.mix(N.ss(k, .55, 1.0), c2, N.mix(N.val('cream'), (0.92, 0.80, 0.70), IVORY))

    bump = N.n('Bump')
    N.put(bump.inputs['Strength'], N.val('skin', 1.0))
    N.put(bump.inputs['Distance'], .00016)
    h = N.m('ADD', N.m('MULTIPLY', relief, -.55), N.m('MULTIPLY', mott, .6))
    h = N.m('ADD', h, N.m('MULTIPLY', fine, .22))
    h = N.m('ADD', h, N.m('MULTIPLY', streak, .25))
    N.put(bump.inputs['Height'], h)
    nb = bump.outputs[0]

    face = N.bsdf(Base_Color=col, Roughness=.54, Specular_IOR_Level=.22, Sheen_Weight=.06, Sheen_Roughness=.4,
                  Sheen_Tint=(1, .55, .5), Normal=nb)
    g = N.n('Gamma')
    N.put(g.inputs[0], col)
    g.inputs[1].default_value = .55                      # light crosses two skins, so each takes about half
    glow = N.bsdf('BsdfTranslucent', Color=N.mix(1.0, g.outputs[0], (1.0, .95, .90), 'MULTIPLY'), Normal=nb)
    thin = N.ss(em, 5.0, .3)                             # the margin is thinnest: it glows most
    petal = N.mixsh(N.m('ADD', .44, N.m('MULTIPLY', thin, .20)), face, glow)

    cream = N.bsdf(Base_Color=col, Roughness=.30, IOR=1.42, Subsurface_Weight=1.0, Subsurface_Scale=.0024,
                   Subsurface_Radius=(1.0, .90, .80), Specular_IOR_Level=.5, Coat_Weight=.30, Coat_Roughness=.12)
    # light that keeps bouncing between the folds of the closing flower (more bounces than the render follows)
    em_ = N.bsdf('Emission', Color=N.mix(1.0, col, (1.0, .74, .64), 'MULTIPLY'), Strength=N.val('lift'))
    add = N.n('AddShader')
    N.nt.links.new(N.mixsh(N.nt.nodes['cream'].outputs[0], petal, cream), add.inputs[0])
    N.nt.links.new(em_, add.inputs[1])
    return N.done(add.outputs[0])


def simple_material(name, col, col2, rough=.5, sss=0.0, spec=.4, sheen=0.0, noise=None, trans=0.0, grad=()):
    """A small part of the flower: col, going to col2 as the value 'drain' rises."""
    N = Nodes(name)
    if noise:
        tc = N.n('TexCoord')
        c0 = N.mix(N.ss(N.noise(tc.outputs['Object'], noise[0], 4.0), .32, .68), col, noise[1])
    else:
        c0 = col
    for a, b, cc in grad:                                # along the part: attribute h, 0 at its foot
        c0 = N.mix(N.ss(N.n('Attribute', attribute_name='h').outputs['Fac'], a, b), c0, cc)
    c = N.mix(N.val('drain'), c0, col2)
    b = N.bsdf(Base_Color=c, Roughness=rough, Specular_IOR_Level=spec, Sheen_Weight=sheen, Sheen_Roughness=.35,
               Subsurface_Weight=sss, Subsurface_Scale=.0012, Subsurface_Radius=(1, .6, .4))
    if trans:
        b = N.mixsh(trans, b, N.bsdf('BsdfTranslucent', Color=c))
    return N.done(b)


# ---------------------------------------------------------------- small geometry
def ico(sub=1):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    v = np.array([x.co[:] for x in bm.verts])
    f = np.array([[q.index for q in p.verts] for p in bm.faces])
    bm.free()
    return v, f


def frames_from(d):
    """Two unit vectors square to each direction in d (n,3)."""
    ref = np.where(np.abs(d[..., 2:3]) > .9, np.array([1., 0, 0]), np.array([0, 0, 1.]))
    a = unit(np.cross(d, ref))
    return a, np.cross(d, a)


# ---------------------------------------------------------------- build
def build(L):
    S.clear()
    rng = np.random.default_rng(77)

    # --- the petal grid and its rounded outline
    x = np.linspace(-1, 1, NV)
    v = np.sin(1.2 * x) / math.sin(1.2)
    u = 1 - (1 - np.linspace(0, 1, NU)) ** 1.25
    U, V = np.meshgrid(u, v, indexing='ij')
    uc = .40
    y = np.clip((U - uc) / (1 - uc), 0, 1)
    X = V * np.sqrt(1 - .5 * y * y)
    s = np.where(U > uc, uc + (1 - uc) * y * np.sqrt(1 - .5 * V * V), U)
    W = half_width()
    S['W'] = W
    w = ev(W, s)
    dtop, dside = (1 - U), (1 - np.abs(V))
    em = smin(dtop * 62, dside * w + 34 * (1 - s) ** 3, 6.0)      # mm from the margin (the claw does not count)
    om = np.arctan2(V, np.maximum((U - .22) / .78, 1e-3))          # runs around the margin, 0 at the middle of the tip

    P5 = np.arange(5)
    S['phi_i'] = (72 * P5 + 14 + np.array([0, 3.0, -3.5, 2.5, -2.0])) * D2R
    S['len_i'] = np.array([1.0, .975, 1.02, .985, 1.01])
    X5, s5, ruf, uni = [], [], [], []
    for p in P5:
        r = np.random.default_rng(900 + p)
        q = r.random(8) * 6.283
        fr = r.uniform(.9, 1.1, 8)
        big = np.sin(6.3 * fr[0] * om + q[0]) + .62 * np.sin(10.5 * fr[1] * om + q[1])
        small = np.sin(14 * fr[2] * om + q[2]) + .6 * np.sin(21 * fr[3] * om + q[3])
        keep = np.where(X > 0, 1.0, .55)                           # the side tucked under its neighbour is calmer
        keep = .55 + .45 * sst(X, -.75, .1)
        live = sst(s, .22, .62)
        rf = live * keep * (2.3 * (big + .35) * np.exp(-em / 9.5) + .62 * small * np.exp(-em / 5.0))
        for _ in range(3):                                         # a few tiny folds where the margin has buckled
            o0, wd = r.uniform(-1.1, 1.1), r.uniform(.06, .10)
            rf = rf + live * keep * r.choice([-1, 1]) * r.uniform(.8, 1.4) * np.exp(-((om - o0) / wd) ** 2 - em / 8.0)
        # long soft pleats that run up the petal with the veins, none like the next
        pl = 0
        for f0 in (7, 11, 17, 26, 37):
            pl = pl + 1.5 / f0 ** .9 * np.sin(f0 * r.uniform(.85, 1.15) * X + r.uniform(.5, 1.3) * np.sin(r.uniform(2, 4) * s + r.random() * 6.3)
                                              + r.random() * 6.3) * (.7 + .3 * np.sin(r.uniform(2, 4) * s + r.random() * 6.3))
        pl = pl + .06 * np.sin(X * 44 + q[6] + 2 * np.sin(6 * s + q[7])) * np.sin(s * 31 + q[2] + 4 * X)      # crepe
        rf = rf + pl * sst(s, .15, .45) * np.minimum(1, em / 5)
        rf = rf - 1.5 * np.exp(-(X / .10) ** 2) * sst(s, .08, .3) * (1 - .6 * s)     # the groove of the midrib
        rf = rf - 2.4 * X ** 2 * s                                                   # sides roll back a little
        ruf.append(rf)
        cren = 1 + (.011 * np.sin(9 * om + q[6]) + .006 * np.sin(21 * om + q[7])) * sst(U, .5, 1)
        s5.append(s * (S['len_i'][p] * cren - 1))
        X5.append(X)
    S.update(X=np.array(X5), s=s, ds=np.array(s5), ruf=np.array(ruf), dtop=dtop, dside=dside, em=em, U=U)

    # --- meridian curves: how a petal runs from its base (angle from the flower's axis, in degrees)
    a_open = curve((0, .10, .22, .36, .52, .72, .88, 1.0), (15, 18, 44, 68, 78, 86, 94, 106), .05)
    a_shut = curve((0, .15, .30, .50, .70, .85, 1.0), (30, 32, 21, 0, -20, -25, -15), .05)
    ss, na = a_open[0], 61
    A = np.linspace(0, 1, na)[:, None]
    ds = ss[1] - ss[0]
    lo, hi = .5, 3.0                                           # lean the tips in until they just meet on the axis
    for _ in range(30):
        f = (lo + hi) / 2
        shut = np.where(a_shut[1] < 0, a_shut[1] * f, a_shut[1])
        tip = 4.4 + (np.sin(shut * D2R) * 52.0 * ds)[ss <= 1].sum()
        lo, hi = (f, hi) if tip > .7 else (lo, f)
    al = mix(a_open[1], shut, A) * D2R
    LEN = mix(56.0, 52.0, A)
    integ = lambda f: np.concatenate([np.zeros((na, 1)), np.cumsum((f[:, 1:] + f[:, :-1]) / 2 * ds, 1)], 1)
    S['Rt'] = 4.4 + integ(np.sin(al) * LEN)
    S['Zt'] = integ(np.cos(al) * LEN)
    S['Tr'], S['Tz'], S['Lt'] = np.sin(al) * LEN, np.cos(al) * LEN, LEN[:, 0]

    # --- the finished dollop: outline from the glass floor to the tip, mm
    dp = np.array([(24.6, 0), (25.9, 3.2), (25.6, 7.6), (23.3, 12.0), (19.4, 15.8), (14.8, 18.8), (10.4, 21.6), (6.8, 24.8),
                   (4.4, 28.2), (2.8, 31.6), (1.6, 34.8), (.8, 37.0)])
    c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(dp, axis=0).T))])
    S['Rd'] = curve(c / c[-1], dp[:, 0], .035)
    S['Zd'] = curve(c / c[-1], dp[:, 1], .035)
    S['Rdt'] = (ss, np.gradient(S['Rd'][1], ds))
    S['Zdt'] = (ss, np.gradient(S['Zd'][1], ds))
    S['bc'] = curve((0, .2, .5, .8, 1), (58, 76, 96, 92, 84), .05)

    # --- petal surface: two skins sharing their rim, plus a core of cream that fills the closed flower
    img = vein_image(W)
    im = bpy.data.images.new('Hibiscus veins', img.shape[1], img.shape[0], alpha=False)
    im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(img.ravel())
    im.pack()
    mat = petal_material(im)
    S['mat'] = mat
    n = NU * NV
    idx = np.arange(n).reshape(NU, NV)
    rim = np.zeros((NU, NV), bool)
    rim[0], rim[-1], rim[:, 0], rim[:, -1] = True, True, True, True
    inner = np.flatnonzero(~rim.ravel())
    back = idx.ravel().copy()
    back[inner] = n + np.arange(len(inner))
    q = grid_faces(NU, NV)
    per = n + len(inner)
    S['inner'], S['per'], S['n'] = inner, per, n
    faces = []
    for p in P5:
        faces += [q + p * per, back[q][:, ::-1] + p * per]
    CU, CV = 70, 96
    S['core'] = (CU, CV)
    cf = grid_faces(CU, CV, 5 * per, wrap=True)
    cap0 = np.stack([np.full(CV, 5 * per + CU * CV), (np.arange(CV) + 1) % CV + 5 * per, np.arange(CV) + 5 * per], -1)
    top = 5 * per + (CU - 1) * CV
    cap1 = np.stack([np.full(CV, 5 * per + CU * CV + 1), np.arange(CV) + top, (np.arange(CV) + 1) % CV + top], -1)
    nv = 5 * per + CU * CV + 2
    pa = np.zeros((nv, 3), np.float32)
    for p in P5:
        a = np.stack([(p + np.clip((X + 1) / 2, .002, .998)) / 5, s, em], -1).reshape(-1, 3)
        pa[p * per:(p + 1) * per] = np.concatenate([a, a[inner]])
    # the core takes the colour of the petals at its own height, so a gap between two petal feet never shows pale
    pa[5 * per:] = (.1, .03, 30)
    pa[5 * per:-2, 1] = np.repeat(np.linspace(0, .60, CU), CV)
    pa[-1, 1] = .60
    # orientation: make the skins face outwards
    S['quads'] = np.concatenate(faces)
    S['nv'] = nv
    vv = petal_verts(0.0)
    if signed_volume(vv, S['quads']) < 0:
        S['quads'] = S['quads'][:, ::-1]
    vv = petal_verts(.8)
    if signed_volume(vv, cf) < 0:
        cf, cap0, cap1 = cf[:, ::-1], cap0[:, ::-1], cap1[:, ::-1]
    ob = new_mesh('Hibiscus petals', vv, [S['quads'], cf, cap0, cap1], {'pa': pa}, mat)
    S['petals'] = ob
    S['fuse'] = fuse_modifier(ob, mat)

    build_heart()
    build_calyx()

    # a low, soft light behind the flower, seen by the flower only: it is what makes thin petals glow
    c = bpy.data.collections.new('LL hibiscus')
    c.objects.link(ob)
    S['glow'] = L.subject_light('Petal glow', 166, 13, .34, (.24, .15), 2.2, (1.0, .92, .84))
    # and the red of the room coming back into its shadow side, so that ivory never turns grey
    S['bounce'] = L.subject_light('Room bounce', 74, 2, .36, (.40, .26), .5, (1.0, .36, .27))
    # these two and most of the glow only rise while the petals close (stage 'mid')
    S['lift'] = L.subject_light('Petal lift', 18, 26, .50, (.40, .30), 1.0, (1.0, .87, .80))
    for li in (S['glow'], S['bounce'], S['lift']):
        li.light_linking.receiver_collection = c
        li.visible_camera = li.visible_glossy = li.visible_transmission = False


def fuse_modifier(ob, mat):
    """Fuse the overlapping folds into one solid of cream; the colours come along from the nearest petal."""
    ng = bpy.data.node_groups.new('Fuse to cream', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, Lk = ng.nodes, ng.links
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    sdf = N.new('GeometryNodeMeshToSDFGrid')
    sdf.inputs['Band Width'].default_value = 6
    fil = N.new('GeometryNodeSDFGridFillet')
    mc = N.new('GeometryNodeSDFGridMeanCurvature')
    gm = N.new('GeometryNodeGridToMesh')
    gm.inputs['Threshold'].default_value = 0.0
    Lk.new(gi.outputs[0], sdf.inputs['Mesh'])
    Lk.new(sdf.outputs[0], fil.inputs[0])
    Lk.new(fil.outputs[0], mc.inputs[0])
    Lk.new(mc.outputs[0], gm.inputs['Grid'])
    na = N.new('GeometryNodeInputNamedAttribute')
    na.data_type = 'FLOAT_VECTOR'
    na.inputs['Name'].default_value = 'pa'
    sn = N.new('GeometryNodeSampleNearestSurface')
    sn.data_type = 'FLOAT_VECTOR'
    Lk.new(gi.outputs[0], sn.inputs['Mesh'])
    Lk.new(na.outputs[0], sn.inputs['Value'])
    st = N.new('GeometryNodeStoreNamedAttribute')
    st.data_type, st.domain = 'FLOAT_VECTOR', 'POINT'
    st.inputs['Name'].default_value = 'pa'
    Lk.new(gm.outputs[0], st.inputs['Geometry'])
    Lk.new(sn.outputs[0], st.inputs['Value'])
    sm = N.new('GeometryNodeSetShadeSmooth')
    ma = N.new('GeometryNodeSetMaterial')
    ma.inputs['Material'].default_value = mat
    Lk.new(st.outputs[0], sm.inputs[0])
    Lk.new(sm.outputs[0], ma.inputs['Geometry'])
    Lk.new(ma.outputs[0], go.inputs[0])
    m = ob.modifiers.new('fuse', 'NODES')
    m.node_group = ng
    S['fuse_set'] = (sdf.inputs['Voxel Size'], fil.inputs['Iterations'], mc.inputs['Iterations'])
    return m


def build_heart():
    """Staminal column with its anthers, and the five stigma pads."""
    rng = np.random.default_rng(5)
    NL, NR = 60, 18
    col_f = [grid_faces(NL, NR, wrap=True)[:, ::-1]]
    m = simple_material('Column', (0.80, .20, .15), IVORY, .42, .4, grad=((.75, .10, (.66, .035, .038)), (.17, .03, (.13, .0008, .008))))
    S['colq'] = np.linspace(0, 1, NL) ** 1.7
    S['col'] = new_mesh('Staminal column', np.zeros((NL * NR, 3)), col_f, {'h': np.repeat(S['colq'], NR)}, m)
    S['colN'] = (NL, NR)

    # one anther: a small split cushion of pollen grains
    iv, jf = ico(1)
    ng = 46
    k = np.arange(ng)
    th = np.arccos(1 - 2 * (k + .5) / ng)
    ph = k * 2.39996
    g = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], -1)
    g = g * np.array([.95, .55, .50]) + np.array([0, 0, 1]) * (-.35 * (g[:, :1] ** 2))      # bent like a kidney
    g[:, 1] += np.sign(g[:, 1]) * .10
    g *= rng.uniform(.92, 1.08, (ng, 1))
    ball = (g[:, None] + iv[None] * rng.uniform(.17, .23, (ng, 1, 1))).reshape(-1, 3)
    bf = (jf[None] + (np.arange(ng) * len(iv))[:, None, None]).reshape(-1, 3)
    na = 78
    kk = np.arange(na)
    lk = .50 + .44 * ((kk + .5) / na) ** .85 + rng.normal(0, .006, na)
    az = kk * 2.39996 + rng.normal(0, .22, na)
    lean = np.radians(rng.uniform(48, 74, na) - 14 * (kk / na))              # from the axis
    ln = rng.uniform(3.6, 5.6, na) * (1 - .22 * kk / na)
    d = np.stack([np.sin(lean) * np.cos(az), np.sin(lean) * np.sin(az), np.cos(lean)], -1)
    a, b = frames_from(d)
    spin = rng.random(na) * 6.283
    a, b = a * np.cos(spin)[:, None] + b * np.sin(spin)[:, None], b * np.cos(spin)[:, None] - a * np.sin(spin)[:, None]
    size = rng.uniform(.80, 1.12, na)
    bv = (ball[None, :, 0:1] * a[:, None] + ball[None, :, 1:2] * b[:, None] + ball[None, :, 2:3] * d[:, None]) * size[:, None, None]
    af = (bf[None] + (kk * len(ball))[:, None, None]).reshape(-1, 3)
    my = simple_material('Pollen', (0.95, .50, .030), IVORY, .72, .15, .25, .15, noise=(420.0, (1.0, .66, .10)))
    S['anth'] = new_mesh('Anthers', np.zeros((na * len(ball), 3)), [af], None, my)
    S['an'] = dict(l=lk, d=d, ln=ln, bv=bv)

    FL, FR = 7, 6
    ff = (grid_faces(FL, FR, wrap=True)[:, ::-1][None] + (kk * FL * FR)[:, None, None]).reshape(-1, 4)
    q = np.linspace(0, 1, FL)[None, :, None]
    e = np.array([0, 0, 1.0])
    path = d[:, None] * q * ln[:, None, None] + e * (-.10 * np.sin(q * math.pi)) * ln[:, None, None]
    aa = np.arange(FR) / FR * 6.283
    ring = (a[:, None] * np.cos(aa)[None, :, None] + b[:, None] * np.sin(aa)[None, :, None])
    fv = path[:, :, None] + ring[:, None] * (.13 - .04 * q[..., None])
    mf = simple_material('Filaments', (.90, .36, .26), IVORY, .4, .3)
    S['fil'] = new_mesh('Filaments', np.zeros((na * FL * FR, 3)), [ff], None, mf)
    S['fv'] = fv

    # five styles, each ending in a velvety pad
    SL, SR = 14, 10
    sv, pv = [], []
    iv2, jf2 = ico(4)
    pap = np.sin(iv2[:, 0:1] * 31) * np.sin(iv2[:, 1:2] * 29 + 1) * np.sin(iv2[:, 2:3] * 33 + 2)
    pad = iv2 * (1 + .10 * pap)
    for i in range(5):
        an = i * ANG + .3 + rng.normal(0, .10)
        out = np.array([math.cos(an), math.sin(an), 0])
        q = np.linspace(0, 1, SL)[:, None]
        reach, up = rng.uniform(2.9, 3.6), rng.uniform(3.0, 3.8)
        pth = out * reach * q ** 1.6 + e * up * q
        tg = unit(np.gradient(pth, axis=0))
        A, B = frames_from(tg)
        aa = np.arange(SR) / SR * 6.283
        rr = .30 - .04 * q + .16 * sst(q, .85, 1)
        sv.append((pth[:, None] + (A[:, None] * np.cos(aa)[None, :, None] + B[:, None] * np.sin(aa)[None, :, None]) * rr[:, None]).reshape(-1, 3))
        t = tg[-1]
        A, B = A[-1], B[-1]
        r = rng.uniform(1.02, 1.16)
        pv.append(pth[-1] + t * .35 + (pad[:, :1] * A + pad[:, 1:2] * B) * r + pad[:, 2:3] * t * r * .66)
    sf = np.concatenate([grid_faces(SL, SR, i * SL * SR, True)[:, ::-1] for i in range(5)])
    pf = np.concatenate([jf2 + i * len(iv2) for i in range(5)])
    S['sty'] = new_mesh('Styles', np.zeros((5 * SL * SR, 3)), [sf], None,
                        simple_material('Style', (.84, .20, .15), IVORY, .4, .4))
    S['pad'] = new_mesh('Stigma pads', np.zeros((5 * len(iv2), 3)), [pf], None,
                        simple_material('Stigma velvet', (.50, .006, .014), IVORY, .62, .2, .3, .8))
    S['sv'], S['pv'] = np.concatenate(sv), np.concatenate(pv)


def build_calyx():
    """Green cup of five sepals, the ring of thin bracts under it and a cut stub of stem (flower coordinates, mm)."""
    m = simple_material('Calyx', (.105, .205, .030), IVORY, .48, .25, .35, .12, noise=(160.0, (.175, .30, .060)), trans=.18)
    NK, NA = 46, 240
    ph = np.arange(NA) / NA * 2 * math.pi
    lobe = np.abs(((ph / ANG) % 1) * 2 - 1)                    # 0 on a sepal's middle, 1 between two
    top = 11.0 - 8.0 * lobe ** 1.25
    prof = curve((0, .08, .2, .38, .6, 1), (1.7, 2.6, 5.4, 7.0, 7.6, 9.2), .035)
    k = np.linspace(0, 1, NK)[:, None]
    z = mix(-10.0, top[None], k)
    zz = (z + 10) / 21
    r = ev(prof, zz) + .35 * np.cos(5 * ph)[None] * sst(zz, .15, .5) + .10 * np.cos(25 * ph)[None]
    r2 = r - .55 * np.sqrt(np.clip(1 - k ** 6, 0, 1))
    f = lambda r, z: np.stack([r * np.sin(ph), r * np.cos(ph), z * np.ones_like(r)], -1).reshape(-1, 3)
    rib = 1.05 + .10 * np.cos(25 * ph)[None]                       # the sepals hug the petals: see pose
    S['cup_n'] = 2 * NK * NA
    S['cup_off'] = np.concatenate([(rib + 0 * r).ravel(), (rib - (r - r2)).ravel()])
    S['cup_w'] = np.concatenate([sst(z, -3.5, 3).ravel()] * 2)
    vv = [f(r, z), f(r2, z)]
    faces = [grid_faces(NK, NA, 0, True), grid_faces(NK, NA, NK * NA, True)[:, ::-1]]
    off = 2 * NK * NA
    BL, BW = 30, 9
    for i in range(7):
        a = i * 2 * math.pi / 7 + .2
        q = np.linspace(0, 1, BL)[:, None]
        w = np.linspace(-1, 1, BW)[None]
        hw = 1.15 * np.sin(np.clip(q * .93 + .07, 0, 1) * math.pi) ** .6
        rr = 2.6 + 8.6 * q ** .9 + .5 * w ** 2
        zc = -9.2 + 9.5 * q ** 1.4
        fr = lambda dz: np.stack([(rr) * math.sin(a) + w * hw * math.cos(a), rr * math.cos(a) - w * hw * math.sin(a),
                                  (zc + dz) * np.ones_like(rr)], -1).reshape(-1, 3)
        vv += [fr(.18), fr(-.18)]
        faces += [grid_faces(BL, BW, off), grid_faces(BL, BW, off + BL * BW)[:, ::-1]]
        off += 2 * BL * BW
    SL, SR = 16, 24
    q = np.linspace(0, 1, SL)[:, None]
    aa = np.arange(SR) / SR * 2 * math.pi
    rr = np.where(q > .985, .02, 1.65 + .25 * (1 - q) ** 3)
    vv.append(np.stack([rr * np.cos(aa), rr * np.sin(aa) - 1.5 * q ** 2, (-9.4 - 5.0 * np.minimum(q, .97)) * np.ones_like(rr * aa)], -1).reshape(-1, 3))
    faces.append(grid_faces(SL, SR, off, True)[:, ::-1])
    S['cal_v'] = np.concatenate(vv)
    S['cal'] = new_mesh('Calyx', S['cal_v'], faces, None, m)


# ---------------------------------------------------------------- the motion
DRAIN = curve((0, .10, .26, .39, .494, .62, .74, 1.0), (-.10, -.06, .30, .57, .93, 1.38, 1.70, 2.2), .025)


def stage(t):
    """All slow variables at time t."""
    r = lambda a, b: float(ease((t - a) / (b - a)))
    up = r(.13, .56)
    return dict(
        melt=r(.27, .90),
        elev=mix(37.0, 90.0, up), yaw=mix(-9.0, 0.0, up),
        base=np.array([mix(1.5, 0, up), mix(15.0, 0.0, up), mix(mix(28.0, 14.0, r(.13, .42)), 2.2, r(.28, .48))]),
        thick=mix(mix(.34, .78, r(.14, .40)), 3.6, r(.38, .80)),
        drain=float(np.interp(t, DRAIN[0], DRAIN[1])),
        mid=float(sst(t, .15, .33) * (1 - sst(t, .43, .66))),
        cream=r(.38, .66))


def close_field(t, phi):
    """How far the petals have closed, 0..1; the lower ones, resting on the glass, follow a little later."""
    lag = .022 * (1 - np.cos(phi))
    return ease((t - .10 - lag) / .345, .32)


def frame_of(g):
    e, y = g['elev'] * D2R, g['yaw'] * D2R
    ax = np.array([math.cos(e) * math.sin(y), -math.cos(e) * math.cos(y), math.sin(e)])
    eu = np.array([-math.sin(e) * math.sin(y), math.sin(e) * math.cos(y), math.cos(e)])
    return np.cross(eu, ax), eu, ax


def rest_on_dish(p, melt, th=0.0):
    """Petals lie in the glass: they settle on its floor and drape up over its rim instead of cutting it."""
    r = np.hypot(p[..., 0], p[..., 1])
    lo = mix(29.0, 37.6, melt)
    h = 2.5 + (14.3 - 2.5) * sst(r, lo, 40.6) - 14 * sst(r, 43.5, 58)
    p[..., 2] = smax(p[..., 2], h + th / 2, mix(1.6, .5, melt))
    return p


def peak_bend(p, melt, top):
    """The tip leans over and curls, as cream does when the spatula leaves it."""
    z0 = top - 12.0
    h = np.maximum(p[..., 2] - z0, 0)
    kap = 9.6 * D2R * (.35 * float(sst(melt, .02, .30)) + .65 * melt ** 1.5)
    if kap < 1e-5:
        return p
    # curvature eases in over the first 3 mm so the neck stays soft
    he = np.where(h < 4, h * h / 8, h - 2)
    th = kap * he
    n = 24                                                    # integrate the bent centre line
    q = (np.arange(n) + .5) / n
    hh = h[..., None] * q
    tt = kap * np.where(hh < 4, hh * hh / 8, hh - 2)
    cz, cx = np.cos(tt).mean(-1) * h, np.sin(tt).mean(-1) * h
    dx, dy = math.cos(-.5), math.sin(-.5)
    lat = p[..., 0] * dx + p[..., 1] * dy
    px, py = p[..., 0] - lat * dx, p[..., 1] - lat * dy
    la = cx + lat * np.cos(th)
    zz = np.where(p[..., 2] > z0, z0 + cz - lat * np.sin(th), p[..., 2])
    return np.stack([px + la * dx, py + la * dy, zz], -1)


def petal_verts(t):
    g = stage(t)
    melt = g['melt']
    X, em = S['X'], S['em']
    calm = float(1 - sst(t, .21, .385))                            # the ruffles relax before the tips meet
    s = S['s'][None] + S['ds'] * calm                   # uneven lengths and nicks melt away
    phi_i = S['phi_i'][:, None, None]
    ph_ref = phi_i + X * 48 * D2R
    a = close_field(t, ph_ref)
    a = np.clip(a + .10 * (s - .45) * 4 * a * (1 - a), 0, 1)       # the tips lead a little
    b = ease(np.clip(melt * 1.14 - .14 * s, 0, 1), .2)             # the base softens and spreads first

    # meridian: bilinear look-up in (closing, s), then towards the dollop's outline
    na, ns = S['Rt'].shape
    fa = np.clip(a * (na - 1), 0, na - 1.001)
    fs = np.clip(s / 1.12 * (ns - 1), 0, ns - 1.001)
    ia, js = fa.astype(int), fs.astype(int)
    wa, ws = fa - ia, fs - js

    def look(T):
        return (T[ia, js] * (1 - ws) + T[ia, js + 1] * ws) * (1 - wa) + (T[ia + 1, js] * (1 - ws) + T[ia + 1, js + 1] * ws) * wa

    r, z = mix(look(S['Rt']), ev(S['Rd'], s), b), mix(look(S['Zt']), ev(S['Zd'], s), b)
    tr, tz = mix(look(S['Tr']), ev(S['Rdt'], s), b), mix(look(S['Tz']), ev(S['Zdt'], s), b)
    ln = np.hypot(tr, tz) + 1e-9
    tr, tz = tr / ln, tz / ln

    w = ev(S['W'], s) * mix(1.0, .80, a)
    be = w / np.maximum(r, 2.0)
    be = smin(be, ev(S['bc'], s) * D2R, .35)
    be = mix(be, mix(64.0, 74.0, np.clip(s, 0, 1)) * D2R, b)
    tw = mix(95 * s * a ** 2, 215 * s ** 1.12, b)
    a0 = float(close_field(t, 1.57))
    tw = tw - .36 * mix(95 * a0 ** 2, 215, melt)                   # base and tip each take part of the turn
    phi = phi_i + tw * D2R + X * be
    rel = X * be / ANG

    gap = mix(.35 + 4.1 * s ** 1.5, 1.35 * np.clip(r / 9, .12, 1), a)
    pr = np.array([1.0, .45, .90, .40, .70])[:, None, None]
    gd = 3.2 * np.clip(r / 13, 0, 1) * mix(1.0, pr, b)
    gap = mix(gap, gd, b)
    front = gap * rel + S['ruf'] * mix(1.0, .20 * np.clip(r / 11, 0, 1), a) * calm
    r = r - tz * front                                             # front is towards the axis when closed
    z = z + tr * front
    r = smax(r, .25, .5)
    p = np.stack([r * np.sin(phi), r * np.cos(phi), z], -1)
    bt = float(ease(np.clip(melt * 1.14 - .14, 0, 1), .2))
    top = mix(float(np.interp(1, S['Rd'][0], S['Zt'][-1])), float(ev(S['Zd'], 1.0)), bt)
    p = peak_bend(p, melt, top)

    ex, eu, ax = frame_of(g)
    P = p[..., :1] * ex + p[..., 1:2] * eu + p[..., 2:] * ax + g['base']
    P = rest_on_dish(P, melt, g['thick'])

    du = np.gradient(P, axis=1)
    dv = np.gradient(P, axis=2)
    Nn = unit(np.cross(du, dv))
    th = np.minimum(g['thick'], .95 * r + .25)
    rad = th * .5 * 1.15
    e = smin(S['dtop'][None] * ln, S['dside'][None] * be * np.maximum(r, 1), .6)
    e = np.clip(e / np.maximum(rad, .05), 0, 1)
    h = .5 * th * np.sqrt(np.clip(1 - (1 - e) ** 2, 0, 1))
    A, B = P + Nn * h[..., None], P - Nn * h[..., None]

    out = np.empty((S['nv'], 3))
    per, inner, n = S['per'], S['inner'], S['n']
    for i in range(5):
        out[i * per:i * per + n] = A[i].reshape(-1, 3)
        out[i * per + n:(i + 1) * per] = B[i].reshape(-1, 3)[inner]

    # the core of cream inside the closed flower
    CU, CV = S['core']
    h = np.linspace(0, 1, CU)                                      # it fills from the foot up, a little each frame
    k = sst(t - .17 * h, .33, .46)
    sc = np.linspace(0, mix(.55, .90, melt), CU)
    aa = np.arange(CV) / CV * 2 * math.pi
    j = int(round(.5 * CU))
    rc = mix(np.interp(sc, S['W'][0], S['Rt'][-1]), ev(S['Rd'], sc), ease(np.clip(melt * 1.14 - .14 * sc, 0, 1), .2))
    zc = mix(np.interp(sc, S['W'][0], S['Zt'][-1]), ev(S['Zd'], sc), ease(np.clip(melt * 1.14 - .14 * sc, 0, 1), .2))
    foot = 1 - sst(sc, .03, .15)                                   # flush at the foot: it closes the gap under each fold
    rc = np.maximum(rc - (1.0 + 1.6 * melt) * (1 - foot) + .3 * foot, .05) * k
    q = np.stack([rc[:, None] * np.sin(aa), rc[:, None] * np.cos(aa), zc[:, None] * np.ones(CV)], -1)
    q = np.concatenate([q.reshape(-1, 3), [[0, 0, zc[0]], [0, 0, zc[-1] + .3 * k[-1]]]])
    q = peak_bend(q, melt, top)
    Q = q[:, :1] * ex + q[:, 1:2] * eu + q[:, 2:] * ax + g['base']
    out[5 * per:] = rest_on_dish(Q, melt, g['thick'])
    out[:, 2] = np.maximum(out[:, 2], 2.12)                        # flat where it lies on the glass
    return out * MM


def pose(L, t):
    g = stage(t)
    ob = S['petals']
    set_verts(ob, petal_verts(t))
    fused = t >= SDF_T
    m = S['fuse']
    m.show_viewport = m.show_render = fused
    if fused:
        k = float(sst(t, SDF_T, .62))
        for so, v in zip(S['fuse_set'], (.00024, int(round(mix(1, 14, k))), int(round(mix(2, 20, sst(t, .41, .64)))))):
            so.default_value = v
        ob.update_tag()
    nd = S['mat'].node_tree.nodes
    S['glow'].data.energy = 1.0 + 3.2 * g['mid']
    S['bounce'].data.energy = max(.55 * g['mid'], .30 * float(sst(t, .30, .50)))     # a breath of it stays on the cream
    S['lift'].data.energy = 1.5 * g['mid']
    nd['lift'].outputs[0].default_value = .10 * g['mid']
    nd['dark'].outputs[0].default_value = float(1 - sst(t, .20, .40))
    nd['drain'].outputs[0].default_value = g['drain']
    nd['cream'].outputs[0].default_value = g['cream']
    nd['skin'].outputs[0].default_value = float(1 - .97 * sst(t, .24, .50))

    # the heart of the flower draws back as the petals close over it
    ex, eu, ax = frame_of(g)
    F = np.stack([ex, eu, ax])
    to_world = lambda p: (p @ F + g['base']) * MM
    gone = float(ease((t - .13) / .29))
    CL = mix(63.0, 24.0, gone)
    th = mix(1.0, .55, gone)
    bend = mix(5.0, 0.0, gone)
    axis = lambda q: np.stack([.8 * np.sin(q * 2.2) * (1 - gone), bend * q ** 2, 1.0 + CL * q], -1)
    NL, NR = S['colN']
    q = S['colq']
    aa = np.arange(NR) / NR * 2 * math.pi
    rr = np.interp(q, (0, .008, .03, .07, .13, .5, .93, .985, 1), (5.4, 4.4, 2.7, 1.9, 1.55, 1.25, .95, .75, .02))
    rr = rr * mix(1.0, .75, gone * np.minimum(1, q * 8))
    c = axis(q)
    v = c[:, None] + np.stack([rr[:, None] * np.cos(aa), rr[:, None] * np.sin(aa), np.zeros((NL, NR))], -1)
    show = t < .47
    dr = float(ease((t - .22) / .32))
    set_verts(S['col'], to_world(v.reshape(-1, 3)))
    A = S['an']
    c = axis(A['l'])
    flat = np.array([mix(1, .45, gone), mix(1, .45, gone), 1.0])   # filaments fold against the column
    set_verts(S['anth'], to_world((c[:, None] + (A['d'] * flat * A['ln'][:, None])[:, None] * mix(1, .8, gone) + A['bv'] * th).reshape(-1, 3)))
    set_verts(S['fil'], to_world((c[:, None, None] + S['fv'] * flat * mix(1, .8, gone)).reshape(-1, 3)))
    tip = axis(np.array([.985]))[0]
    set_verts(S['sty'], to_world(S['sv'] * th + tip))
    set_verts(S['pad'], to_world(S['pv'] * th + tip))
    for k in ('col', 'anth', 'fil', 'sty', 'pad'):
        S[k].hide_render = not show
        S[k].data.materials[0].node_tree.nodes['drain'].outputs[0].default_value = dr

    # the calyx stands under the flower, then the cream settles over it
    sink = float(ease((t - .32) / .15))
    cv = S['cal_v'].copy()
    n, kk = S['cup_n'], float(close_field(t, 1.57)) * (S['Rt'].shape[0] - 1)
    i0 = min(int(kk), S['Rt'].shape[0] - 2)
    Rn, Zn = (mix(S[q][i0], S[q][i0 + 1], kk - i0)[:400] for q in ('Rt', 'Zt'))
    rp = np.interp(cv[:n, 2], Zn, Rn) + S['cup_off']
    r0 = np.hypot(cv[:n, 0], cv[:n, 1])
    cv[:n, :2] *= (mix(r0, rp, S['cup_w']) / np.maximum(r0, .1))[:, None]
    cv *= np.array([mix(1, .16, sink), mix(1, .16, sink), 1])
    room = (g['base'][2] - 2.3) / 14.6                             # keep the stem off the glass once it stands up
    zf = min(1.0, max(.05, mix(1.0, room, float(ease((t - .13) / .3)))))
    cv = cv * np.array([1, 1, 1]) * np.where(cv[:, 2:] < 0, np.array([1, 1, zf]), np.array([1, 1, mix(1, .5, sink)]))
    w = to_world(cv)
    w[:, 2] = np.maximum(w[:, 2], 2.4 * MM)
    set_verts(S['cal'], w)
    S['cal'].hide_render = t > .47
    S['cal'].data.materials[0].node_tree.nodes['drain'].outputs[0].default_value = float(ease((t - .30) / .28))
