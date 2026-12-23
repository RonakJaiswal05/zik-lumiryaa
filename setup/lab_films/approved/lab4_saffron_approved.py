"""LUMIRYAA leaf-to-lab, pair 4: 2% saffron becomes 0.3% retinol.

A loose pinch of real saffron in the dish releases its colour into a golden oil that wells up around it;
the threads soften, sink and dissolve from their tips; the oil clears to pure gold and a plain glass pipette
comes down with one full drop on its tip.

Everything is computed here: the heap is a small rod simulation (threads fall, bend, touch and rub), the
sinking is the same simulation carried on while the threads soften and thin, the hanging drop is the real
Young-Laplace pendant-drop shape. The simulation takes four to eight minutes and is cached in
out/draft/lab4_saffron/sim_<version>.npz (keep it: without it the first render makes it again).

Lengths in this file are millimetres until they are written to a mesh.
"""
import math
import os

import bpy
import numpy as np

MM = 0.001
SIM_VERSION = 'd1'
SEED = 11
SPAN = (0.090, 0.922, 5)        # the part of the pair's time in which things move, and the still frames at the end
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, '..', 'out', 'draft', 'lab4_saffron')

FLOOR = 2.2
WALL = 40.2
NODES = 14                       # simulation nodes per stigma
STAT = 54                        # mesh stations along a stigma
LOOP = 14                        # mesh points around it
S = {}                           # everything build() makes and pose() needs


# ---------------------------------------------------------------- timing
def clamp01(x):
    return np.clip(x, 0.0, 1.0)


def sstep(x, a, b):
    x = clamp01((x - a) / (b - a))
    return x * x * (3 - 2 * x)


def even(t, a, b):
    """Mostly even pace with soft ends."""
    x = clamp01((t - a) / (b - a))
    return 0.45 * x + 0.55 * x * x * (3 - 2 * x)


def oil_depth(t):
    """Depth of the oil away from its edges, mm."""
    return 5.6 * even(t, 0.095, 0.42) + 0.7 * even(t, 0.36, 0.72)


def oil_reach(t):
    """Mean radius of the spreading pool, mm (beyond the wall once it fills the dish)."""
    return 3.0 + 50.0 * even(t, 0.085, 0.29)


# ---------------------------------------------------------------- the saffron: shapes at rest
def make_threads(rng):
    """Random dried stigmas as polylines. Many hang together in threes on a short piece of style."""
    n3, n1 = 162, 118
    lean = {2 * k + k % 2: a for k, a in enumerate((-2.75, -0.62, 0.35, 1.05, 2.05, 2.75, -1.95, 0.05))}   # these end up against the rim
    rest, length, branch, owner, joint = [], [], [], [], []

    def curve(L):
        n = 4 * (NODES - 1)
        bow = rng.normal(0, 0.55) / n
        yaw = np.cumsum(rng.normal(0, 0.075, n) + bow)
        pit = np.cumsum(rng.normal(0, 0.060, n)) * 0.8
        for _ in range(rng.integers(1, 4)):                    # kinks from drying
            k = rng.integers(3, n - 3)
            soft = 1 / (1 + np.exp(-(np.arange(n) - k) / 0.8))
            yaw += soft * rng.normal(0, 0.55)
            pit += soft * rng.normal(0, 0.40)
        yaw -= yaw[:6].mean()
        pit -= pit[:6].mean()
        d = np.stack([np.cos(yaw) * np.cos(pit), np.sin(yaw) * np.cos(pit), np.sin(pit)], 1) * (L / n)
        p = np.concatenate([np.zeros((1, 3)), np.cumsum(d, 0)])
        return p[::4]

    def rot(axis, a):
        axis = axis / np.linalg.norm(axis)
        K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
        return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K

    group = 0
    for g in range(n3 + n1):
        R = rot(np.array([0, 0, 1.0]), rng.uniform(0, math.tau)) @ rot(np.array([0, 1.0, 0]), rng.normal(0, 0.42)) \
            @ rot(np.array([1.0, 0, 0]), rng.uniform(0, math.tau))
        # poured from the fingers: a loose column, a few let go wide
        if rng.random() < 0.93:
            c = np.array([rng.normal(0, 7.0), rng.normal(0, 6.0), 0])
        else:
            a, r = rng.uniform(0, math.tau), rng.uniform(20, 31)
            c = np.array([r * math.cos(a), r * math.sin(a), 0])
        c[2] = 8 + 92 * ((g + rng.random()) / (n3 + n1))
        if g in lean:
            a = lean[g]
            up = rng.uniform(0.50, 0.62)
            R = rot(np.array([0, 0, 1.0]), a) @ rot(np.array([0, 1.0, 0]), -up)
            c = np.array([28.0 * math.cos(a), 28.0 * math.sin(a), 12.0])
        if g % 2 and g // 2 < n3 or g >= 2 * n3:
            style = rng.uniform(2.0, 4.6)
            LA = rng.uniform(20, 31)
            A = curve(LA + style)
            kb = max(1, int(round(style / (LA + style) * (NODES - 1))))
            mid = A.mean(0)
            base = len(rest)
            rest.append((A - mid) @ R.T + c)
            length.append(LA + style); branch.append(kb / (NODES - 1)); owner.append(group); joint.append((-1, 0))
            ph = rng.uniform(0, math.tau)
            for k in range(2):
                LB = LA * rng.uniform(0.82, 1.12)
                B = curve(LB)
                ax = np.array([0, math.cos(ph + k * 2.3), math.sin(ph + k * 2.3)])
                B = B @ rot(ax, rng.uniform(0.22, 0.65)).T + A[kb]
                rest.append((B - mid) @ R.T + c)
                length.append(LB); branch.append(0.0); owner.append(group); joint.append((base, kb))
        else:
            LA = rng.uniform(19, 34)
            A = curve(LA)
            rest.append((A - A.mean(0)) @ R.T + c)
            length.append(LA); branch.append(rng.uniform(-0.22, 0.06)); owner.append(group); joint.append((-1, 0))
        group += 1
    return (np.array(rest, np.float64), np.array(length), np.array(branch), np.array(owner), np.array(joint))


# ---------------------------------------------------------------- the saffron: rods that fall, bend and touch
class Rods:
    def __init__(self, X, owner, joint, rad):
        self.X, self.owner, self.joint, self.rad = X, owner, joint, rad
        C, M = X.shape[:2]
        self.C, self.M = C, M
        self.rest = {k: np.linalg.norm(X[:, k:] - X[:, :-k], axis=2) for k in (1, 2, 3, 5)}
        self.jb = np.where(joint[:, 0] >= 0)[0]
        self.ja, self.jk = joint[self.jb, 0], joint[self.jb, 1]
        self.jrest = np.linalg.norm(X[self.jb, 3] - X[self.ja, np.minimum(self.jk + 3, M - 1)], axis=1)
        c, j = np.meshgrid(np.arange(C), np.arange(M - 1), indexing='ij')
        self.sc, self.sj = c.ravel(), j.ravel()
        self.n0 = self.sc * M + self.sj
        self.pairs = None

    def along(self, X, k, stiff):
        """Distance constraints between nodes k apart; stiff is per thread."""
        L = self.rest[k]
        M = self.M
        i = np.arange(M - k)
        for col in (i[(i % (2 * k)) < k], i[(i % (2 * k)) >= k]):
            if not len(col):
                continue
            d = X[:, col + k] - X[:, col]
            n = np.sqrt((d * d).sum(2)) + 1e-9
            c = (0.5 * stiff[:, None] * (n - L[:, col]) / n)[..., None] * d
            X[:, col] += c
            X[:, col + k] -= c

    def joints(self, X, splay):
        a, b = X[self.ja, self.jk], X[self.jb, 0]
        m = (a + b) / 2
        X[self.ja, self.jk] = m
        X[self.jb, 0] = m
        k3 = np.minimum(self.jk + 3, self.M - 1)
        d = X[self.jb, 3] - X[self.ja, k3]
        n = np.sqrt((d * d).sum(1)) + 1e-9
        c = (0.25 * splay * (n - self.jrest) / n)[:, None] * d
        np.add.at(X, (self.ja, k3), c)
        X[self.jb, 3] -= c

    def find(self, X, live, reach):
        """Segment pairs close enough to touch soon."""
        P = X.reshape(-1, 3)
        mid = ((P[self.n0] + P[self.n0 + 1]) / 2).astype(np.float32)
        half = np.sqrt(((P[self.n0 + 1] - P[self.n0]) ** 2).sum(1)).astype(np.float32) / 2
        ok = live.reshape(-1)[self.n0] | live.reshape(-1)[self.n0 + 1]
        idx = np.where(ok)[0]
        order = idx[np.argsort(mid[idx, 0])]
        m, h = mid[order], half[order]
        hm = float(h.max()) if len(h) else 1.0
        out = []
        hi = np.searchsorted(m[:, 0], m[:, 0] + 2 * hm + reach)
        B = 256
        for s in range(0, len(m), B):
            e = min(len(m), s + B)
            j1 = int(hi[e - 1])
            d = m[s:e, None] - m[None, s:j1]
            q = (d * d).sum(2) < (h[s:e, None] + h[None, s:j1] + reach) ** 2
            a, b = np.where(q)
            keep = b > a
            out.append(np.stack([order[a[keep] + s], order[b[keep] + s]], 1))
        pr = np.concatenate(out) if out else np.zeros((0, 2), int)
        a, b = pr[:, 0], pr[:, 1]
        same = self.sc[a] == self.sc[b]
        near = same & (np.abs(self.sj[a] - self.sj[b]) < 3)
        kin = (self.owner[self.sc[a]] == self.owner[self.sc[b]]) & ~same & (self.sj[a] < 5) & (self.sj[b] < 5)
        self.pairs = pr[~(near | kin)]

    def touch(self, X, P, mu, relax=1.25):
        a, b = self.pairs[:, 0], self.pairs[:, 1]
        Y, Q, R = X.reshape(-1, 3), P.reshape(-1, 3), self.rad.reshape(-1)
        a0, b0 = self.n0[a], self.n0[b]
        p1, q1, p2, q2 = Y[a0], Y[a0 + 1], Y[b0], Y[b0 + 1]
        d1, d2, r = q1 - p1, q2 - p2, p1 - p2
        A, E = (d1 * d1).sum(1) + 1e-12, (d2 * d2).sum(1) + 1e-12
        f, c, bb = (d2 * r).sum(1), (d1 * r).sum(1), (d1 * d2).sum(1)
        den = A * E - bb * bb
        s = np.where(den > 1e-9, clamp01((bb * f - c * E) / np.maximum(den, 1e-9)), 0.5)
        t = clamp01((bb * s + f) / E)
        s = clamp01((bb * t - c) / A)
        n = (p1 + d1 * s[:, None]) - (p2 + d2 * t[:, None])
        dist = np.sqrt((n * n).sum(1)) + 1e-9
        ra = R[a0] * (1 - s) + R[a0 + 1] * s
        rb = R[b0] * (1 - t) + R[b0 + 1] * t
        pen = ra + rb - dist
        hit = (pen > 0) & (ra > 0.02) & (rb > 0.02)
        if not hit.any():
            return
        a0, b0, s, t, pen = a0[hit], b0[hit], s[hit], t[hit], pen[hit]
        n = n[hit] / dist[hit][:, None]
        wa0, wa1, wb0, wb1 = 1 - s, s, 1 - t, t
        w = wa0 ** 2 + wa1 ** 2 + wb0 ** 2 + wb1 ** 2
        mv = (Y - Q)
        rel = mv[a0] * wa0[:, None] + mv[a0 + 1] * wa1[:, None] - mv[b0] * wb0[:, None] - mv[b0 + 1] * wb1[:, None]
        tan = rel - n * (rel * n).sum(1)[:, None]
        tl = np.sqrt((tan * tan).sum(1)) + 1e-9
        corr = n * pen[:, None] - tan * np.minimum(1.0, mu * pen / tl)[:, None]
        corr = corr / w[:, None]
        ids = np.concatenate([a0, a0 + 1, b0, b0 + 1])
        val = np.concatenate([corr * wa0[:, None], corr * wa1[:, None], -corr * wb0[:, None], -corr * wb1[:, None]])
        N = len(Y)
        cnt = np.bincount(ids, minlength=N)
        k = relax / np.maximum(cnt, 1.6)
        for ax in range(3):
            Y[:, ax] += np.bincount(ids, val[:, ax], N) * k

    def dish(self, X, P, mu):
        z0 = FLOOR + self.rad
        rr = np.sqrt(X[..., 0] ** 2 + X[..., 1] ** 2) + 1e-9
        z0 = z0 + 2.4 * sstep(rr, 36.6, 40.2) ** 2
        pen = z0 - X[..., 2]
        hit = pen > 0
        X[..., 2] = np.where(hit, z0, X[..., 2])
        d = X[..., :2] - P[..., :2]
        dl = np.sqrt((d * d).sum(2)) + 1e-9
        k = np.where(hit, np.minimum(1.0, mu * np.maximum(pen, 0) / dl), 0)
        X[..., :2] -= d * k[..., None]
        lim = WALL - 0.1 - self.rad
        over = rr > lim
        X[..., :2] *= np.where(over, lim / rr, 1.0)[..., None]


def simulate():
    rng = np.random.default_rng(SEED)
    X, length, branch, owner, joint = make_threads(rng)
    C, M = X.shape[:2]
    u = np.linspace(0, 1, M)
    rad = np.broadcast_to(0.30 + 0.09 * u + 0.18 * sstep(u, 0.82, 1.0), (C, M)).copy()
    rods = Rods(X, owner, joint, rad)
    X = rods.X
    ones = np.ones(C)
    live = np.ones((C, M), bool)

    def iterate(X, P, it, bend, mu):
        for _ in range(it):
            rods.along(X, 5, 0.35 * bend)
            rods.along(X, 3, 0.7 * bend)
            rods.along(X, 2, 0.9 * bend)
            rods.along(X, 1, ones)
            rods.joints(X, float(bend.mean()))
            rods.touch(X, P, mu)
            rods.dish(X, P, 0.6)

    # 1. the pinch falls and settles
    V = np.zeros_like(X)
    dt = 1 / 420
    steps = 740
    # the fingers hold the heap together while it falls: an uneven cone that opens before the pinch is let go
    core = np.hypot(X[:, :, 0].mean(1), X[:, :, 1].mean(1)) < 19
    for s in range(steps):
        hold = 1 - sstep(s, 470, 580)
        th = np.arctan2(X[..., 1], X[..., 0])
        lob = 1 + 0.12 * np.cos(2 * th + 0.9) + 0.09 * np.cos(3 * th - 1.1) + 0.05 * np.cos(5 * th)
        lim = np.maximum((24.0 + 3.5 * (1 - hold)) * lob - (0.85 - 0.15 * (1 - hold)) * np.maximum(X[..., 2] - 3, 0), 11.0)
        rr = np.hypot(X[..., 0], X[..., 1]) + 1e-9
        pull = np.where((rr > lim) & core[:, None], 1 + 0.30 * (lim / rr - 1), 1.0)
        X[..., :2] *= pull[..., None]
        V[..., 2] -= 9810 * dt * 0.28
        V *= 0.96 if s < 420 else 0.88
        sp = np.sqrt((V * V).sum(2, keepdims=True)) + 1e-9
        V *= np.minimum(1, 170 / sp)
        P = X.copy()
        X += V * dt
        if s % 5 == 0:
            rods.find(X, live, 1.9)
        iterate(X, P, 3, ones, 0.95)
        V = (X - P) / dt
        if s % 80 == 0:
            print('SIM fall %d top %.1f spread %.1f' % (s, X[..., 2].max(), np.sqrt((X[..., :2] ** 2).sum(2)).max()),
                  flush=True)
    for s in range(60):                                            # come to rest completely
        P = X.copy()
        X[..., 2] -= 0.004
        if s % 6 == 0:
            rods.find(X, live, 1.2)
        iterate(X, P, 4, ones, 0.9)

    # 2. the oil rises, they soften, sink and dissolve; one snapshot per film frame
    F = 78
    snap = np.zeros((F, C, M, 3), np.float32)
    diss = np.zeros((F, C), np.float32)
    wets = np.zeros((F, C, M), np.float32)
    W = np.zeros(C)
    soak = np.zeros((C, M))
    late = rng.uniform(0, 1, C)
    speed = rng.uniform(0.85, 1.2, C)
    sub = 6
    for f in range(F):
        t = f / (F - 1)
        if t > 0.09:
            lev = FLOOR + oil_depth(t)
            r = np.sqrt((X[..., :2] ** 2).sum(2))
            inside = sstep(oil_reach(t) - r, 0, 3)
            under = inside * sstep(lev - X[..., 2], -0.5, 0.8)
            soak = np.maximum(soak, under)
            soak = np.minimum(1, soak + 0.030 * inside * sstep(lev + 9 - X[..., 2], 0, 9) * (t > 0.16))
            W += (soak.mean(1) * 0.65 + under.mean(1) * 0.35) / (F - 1) * speed
            D = clamp01((W - 0.085) / 0.36)
            D = np.maximum(D, clamp01((t - 0.40 - 0.10 * late) / 0.31))
            D = np.where(t > 0.24 + 0.05 * late, D, np.minimum(D, 0.0))
            D = np.maximum(D, diss[f - 1])
            D = np.minimum(D, diss[f - 1] + 0.042)
            soft = sstep(soak.mean(1), 0.15, 0.9)
            bend = 1 - 0.93 * np.maximum(soft, sstep(D, 0, 0.5))
            a, b = eroded(D[:, None])
            inn = (u[None] >= a - 0.03) & (u[None] <= b + 0.03) & (D[:, None] < 0.985)
            rods.rad = rad * np.where(inn, 1 - 0.75 * D[:, None] ** 1.5, 0.0)
            live = inn
            drop = np.where(under > 0.5, 0.045, 0.075) * sstep(t, 0.10, 0.22)
            for s in range(sub):
                P = X.copy()
                X[..., 2] -= drop
                if s in (0, 4):
                    rods.find(X, live, 1.0)
                iterate(X, P, 3, bend, 0.65)
            diss[f] = D
        snap[f], wets[f] = X, soak
        if f % 8 == 0:
            print('SIM soak %d gone %.2f top %.1f' % (f, diss[f].mean(), X[..., 2].max()), flush=True)
    return dict(X=snap, D=diss, wet=wets, length=length, branch=branch, owner=owner)


def eroded(D):
    """What is left of a thread (from, to) at dissolution D: both ends go, the thin flared tip fastest."""
    e = D ** 1.15
    return 0.20 * e, 1 - 0.46 * e


def cached_sim():
    p = os.path.join(CACHE, 'sim_%s.npz' % SIM_VERSION)
    if os.path.exists(p):
        z = np.load(p)
        r = {k: z[k] for k in z.files}
    else:
        r = simulate()
        os.makedirs(CACHE, exist_ok=True)
        np.savez(p, **r)
    # contacts make the threads tremble by a tenth of a millimetre from frame to frame: average that away over time
    w = np.exp(-0.5 * (np.arange(-5, 6) / 2.0) ** 2)
    w /= w.sum()
    n = len(r['X'])
    for k in ('X', 'D', 'wet'):
        r[k] = sum(a * r[k][np.clip(np.arange(n) + i, 0, n - 1)] for a, i in zip(w, range(-5, 6))).astype(np.float32)
    return r


# ---------------------------------------------------------------- the saffron: skin
def catmull(P, u):
    """P (C, M, k) nodes, u (C, S) in 0..1 -> (C, S, k)."""
    M = P.shape[1]
    x = u * (M - 1)
    i = np.clip(np.floor(x).astype(int), 0, M - 2)
    f = (x - i)[..., None]
    c = np.arange(P.shape[0])[:, None]
    p0, p1, p2, p3 = (P[c, np.clip(i + k, 0, M - 1)] for k in (-1, 0, 1, 2))
    return 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2
                  + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)


def unit(v):
    return v / (np.sqrt((v * v).sum(-1, keepdims=True)) + 1e-9)


def carry(n, t):
    return unit(n - t * (n * t).sum(-1, keepdims=True))


class Skin:
    """Turns the simulated centre lines into flattened, folded, frayed stigmas."""

    def __init__(self, sim, rng):
        self.sim = sim
        X = sim['X'].astype(np.float64)
        F, C, M = X.shape[:3]
        self.C = C
        # a steady "up" for every thread, carried through time and along the thread
        T = unit(np.gradient(X, axis=2))
        n0 = carry(rng.normal(size=(C, 3)), T[0, :, 0])
        N = np.zeros_like(X, dtype=np.float32)
        for f in range(F):
            n0 = carry(n0, T[f, :, 0])
            n = n0
            N[f, :, 0] = n
            for j in range(1, M):
                n = carry(n, T[f, :, j])
                N[f, :, j] = n
        self.N = N
        self.len = sim['length']
        g = lambda lo, hi, *s: rng.uniform(lo, hi, s or (C,))  # noqa: E731
        self.fine = 128
        k = np.linspace(0, 1, self.fine)

        def noise(amp, cells):
            a = rng.normal(0, 1, (C, cells + 3))
            x = k * cells
            i = np.floor(x).astype(int)
            h = x - i
            h = h * h * (3 - 2 * h)
            return amp * (a[:, i] * (1 - h) + a[:, i + 1] * h)

        br = np.clip(sim['branch'], -0.1, 0.5)[:, None]
        self.cc = (k[None] - br) / (1 - br)                              # 0 = where the red begins, <0 = the style
        c = self.cc
        size = g(0.86, 1.16)[:, None]
        flare = g(0.80, 1.45)[:, None]
        v = 0.19 + 0.10 * sstep(c, 0.0, 0.35) + 0.10 * sstep(c, 0.35, 0.85) + flare * 0.66 * sstep(c, 0.78, 1.02) ** 1.5
        self.vis = size * v * (1 + np.clip(noise(0.16, 9), -0.35, 0.4))  # half the visible width
        self.edge = np.stack([noise(0.13, 20), noise(0.13, 20)], -1)     # the two margins are not parallel
        self.beta = np.clip(2.5 - 0.9 * sstep(c, 0.05, 0.6) - g(0.2, 0.9)[:, None] * sstep(c, 0.7, 1.0)
                            + noise(0.30, 7), 0.65, 2.7)                 # how far the blade is rolled up
        self.thick = size * (0.25 - 0.09 * sstep(c, 0.1, 0.6) - 0.06 * sstep(c, 0.8, 1.0)) * (1 + noise(0.15, 14))
        self.twist = g(0, math.tau)[:, None] + rng.normal(0, 2.6, C)[:, None] * k[None] + noise(0.45, 6)
        self.teeth = rng.uniform(-0.9, 0.55, (C, LOOP // 2 + 1)) * flare
        self.rnd = rng.uniform(0, 1, C)

        half = LOOP // 2 + 1                                             # 8 across the outer side, 6 back inside
        q = np.linspace(-1, 1, half)
        self.q = np.concatenate([q, q[1:-1][::-1]])
        self.qi = np.concatenate([np.arange(half), np.arange(1, half - 1)[::-1]])
        self.side = np.concatenate([np.ones(half), -np.ones(half - 2)])
        self.side[[0, half - 1]] = 0

        # faces: strips around plus the two flat end caps
        vid = np.arange(C * STAT * LOOP).reshape(C, STAT, LOOP)
        nx = np.roll(vid, -1, 2)
        q4 = np.stack([vid[:, :-1], nx[:, :-1], nx[:, 1:], vid[:, 1:]], -1).reshape(-1, 4)
        caps = []
        for st, flip in ((0, True), (STAT - 1, False)):
            for i in range(half - 1):
                lo0, lo1 = (LOOP - i) % LOOP, LOOP - i - 1
                f = [vid[:, st, i], vid[:, st, i + 1], vid[:, st, lo1], vid[:, st, lo0]]
                f = np.stack(f[::-1] if flip else f, -1)
                caps.append(f)
        self.faces = np.concatenate([q4] + caps)

    def at(self, t):
        """Vertices (V, 3) in mm and the two shading vectors."""
        F = self.sim['X'].shape[0]
        x = t * (F - 1)
        f0 = min(int(x), F - 2)
        k = x - f0
        mix = lambda a: a[f0].astype(np.float64) * (1 - k) + a[f0 + 1].astype(np.float64) * k  # noqa: E731
        X, N, D, wet = mix(self.sim['X']), mix(self.N), mix(self.sim['D']), mix(self.sim['wet'])
        C = self.C
        a, b = eroded(D[:, None])
        w = np.linspace(0, 1, STAT)
        w = 0.5 * w + 0.5 * (0.5 - 0.5 * np.cos(math.pi * w))            # closer together at the ends
        u = a + (b - a) * w[None]
        P = catmull(X, u)
        T = unit(np.gradient(P, axis=1) + 1e-9)
        Nn = carry(catmull(N, u), T)
        B = np.cross(T, Nn)
        fx = u * (self.fine - 1)
        i = np.minimum(fx.astype(int), self.fine - 2)
        h = fx - i
        c = np.arange(C)[:, None]
        take = lambda A: A[c, i] * (1 - h) + A[c, i + 1] * h  # noqa: E731
        tw = take(self.twist)
        n = Nn * np.cos(tw)[..., None] + B * np.sin(tw)[..., None]
        e = np.cross(T, n)
        gone = D[:, None]
        thin = (1 - 0.80 * gone ** 1.2) * (1 - sstep(gone, 0.90, 0.985))
        # a dissolving end is rounded off, a dry one is cut and frayed
        endb = np.sqrt(clamp01((b - u) * self.len[:, None] / 1.6))
        enda = np.sqrt(clamp01((u - a) * self.len[:, None] / 1.0))
        rk = sstep(gone, 0.0, 0.10)
        rnd = (1 - rk) + rk * endb * enda + 1e-4
        enda0 = np.sqrt(clamp01(w[None] * self.len[:, None] / 0.45 + 0.15))
        vis = take(self.vis) * thin * rnd * enda0
        beta = take(self.beta)
        th = take(self.thick) * (0.55 + 0.45 * thin) * rnd * enda0 * (thin > 0.001) + 1e-5
        edge = np.stack([take(self.edge[..., 0]), take(self.edge[..., 1])], -1)
        q = self.q[None, None]
        qe = q * (1 + np.where(q < 0, edge[..., :1], edge[..., 1:]) * np.abs(q))
        ang = qe * beta[..., None]
        rho = vis / np.where(beta < math.pi / 2, np.sin(np.minimum(beta, math.pi / 2)), 1.0)
        off = self.side[None, None] * th[..., None] * 0.5 * (1.05 - 0.55 * np.abs(q) ** 3)
        rr = rho[..., None] + off
        sx = rr * np.sin(ang)
        sy = rho[..., None] * 0.62 - rr * np.cos(ang) * 1.0
        ln = (1 - rk) * sstep(u, 0.955, 1.0)
        tz = self.teeth[:, self.qi][:, None] * ln[..., None]
        V = (P[:, :, None] + e[:, :, None] * sx[..., None] + n[:, :, None] * sy[..., None]
             + T[:, :, None] * tz[..., None])
        V[..., 2] = np.maximum(V[..., 2], FLOOR + 0.03)
        cc = take(self.cc)
        L = self.len[:, None]
        fade = np.maximum(rk * np.exp(-np.minimum(b - u, u - a) * L / 3.0), sstep(gone, 0.25, 1.0) * 0.9)
        wt = catmull(wet[..., None], u)[..., 0]
        sa = np.stack(np.broadcast_arrays(cc[..., None], self.q[None, None], self.rnd[:, None, None]), -1)
        sb = np.stack(np.broadcast_arrays(fade[..., None], wt[..., None], (u * L)[..., None]), -1)
        sb = np.broadcast_to(sb, sa.shape)
        self.now = (X, D, a, b)
        return V.reshape(-1, 3), sa.reshape(-1, 3), sb.reshape(-1, 3)


# ---------------------------------------------------------------- meshes
def mesh_object(name, nverts, faces, mat, attrs=()):
    me = bpy.data.meshes.new(name)
    me.vertices.add(nverts)
    faces = np.asarray(faces, np.int32)
    k = faces.shape[1]
    me.loops.add(faces.size)
    me.loops.foreach_set('vertex_index', faces.ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set('loop_start', np.arange(0, faces.size, k, dtype=np.int32))
    try:
        me.polygons.foreach_set('loop_total', np.full(len(faces), k, np.int32))
    except Exception:
        pass
    me.update(calc_edges=True)
    me.shade_smooth()
    for n, kind in attrs:
        me.attributes.new(n, kind, 'POINT')
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def put(ob, co_mm, **attrs):
    me = ob.data
    me.vertices.foreach_set('co', (np.asarray(co_mm) * MM).astype(np.float32).ravel())
    for n, v in attrs.items():
        at = me.attributes[n]
        at.data.foreach_set('vector' if at.data_type == 'FLOAT_VECTOR' else 'value', np.asarray(v, np.float32).ravel())
    me.update()


# ---------------------------------------------------------------- materials
def node(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k.startswith('i_'):
            n.inputs[k[2:].replace('_', ' ')].default_value = v
        elif k.startswith('n_'):
            n.inputs[int(k[2:])].default_value = v
        else:
            setattr(n, k, v)
    return n


def math_node(nt, op, a, b=None, c=None, clamp=False):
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


def saffron_mat(L):
    m, nt, out = L.K._mat('Saffron')
    ln = nt.links.new
    at = node(nt, 'ShaderNodeAttribute', attribute_name='sa')
    bt = node(nt, 'ShaderNodeAttribute', attribute_name='sb')
    a = node(nt, 'ShaderNodeSeparateXYZ'); ln(at.outputs['Vector'], a.inputs[0])
    b = node(nt, 'ShaderNodeSeparateXYZ'); ln(bt.outputs['Vector'], b.inputs[0])
    # veins and wrinkles that run along the blade
    v = node(nt, 'ShaderNodeCombineXYZ')
    ln(math_node(nt, 'MULTIPLY', a.outputs[1], 3.4), v.inputs[0])
    ln(math_node(nt, 'MULTIPLY', b.outputs[2], 0.42), v.inputs[1])
    ln(math_node(nt, 'MULTIPLY', a.outputs[2], 97.0), v.inputs[2])
    vein = node(nt, 'ShaderNodeTexNoise', i_Scale=1.0, i_Detail=3.0, i_Roughness=0.6)
    ln(v.outputs[0], vein.inputs['Vector'])
    # where along the thread: yellow style, orange neck, crimson blade
    wob = math_node(nt, 'MULTIPLY_ADD', math_node(nt, 'SUBTRACT', vein.outputs[0], 0.5), 0.16, a.outputs[0])
    pos = math_node(nt, 'MULTIPLY_ADD', wob, 0.8, 0.2, True)
    cr = node(nt, 'ShaderNodeValToRGB')
    el = cr.color_ramp.elements
    stops = [(0.00, (0.80, 0.36, 0.030)), (0.13, (0.78, 0.26, 0.020)), (0.22, (0.66, 0.080, 0.010)),
             (0.33, (0.52, 0.018, 0.009)), (0.70, (0.44, 0.009, 0.008)), (1.00, (0.38, 0.007, 0.009))]
    el[0].position, el[0].color = stops[0][0], stops[0][1] + (1,)
    el[1].position, el[1].color = stops[-1][0], stops[-1][1] + (1,)
    for p, c in stops[1:-1]:
        e = el.new(p)
        e.color = c + (1,)
    ln(pos, cr.inputs[0])
    # every thread its own depth of red
    hsv = node(nt, 'ShaderNodeHueSaturation')
    ln(cr.outputs[0], hsv.inputs['Color'])
    ln(math_node(nt, 'MULTIPLY_ADD', a.outputs[2], 0.014, 0.499), hsv.inputs['Hue'])
    val = math_node(nt, 'MULTIPLY_ADD', math_node(nt, 'FRACT', math_node(nt, 'MULTIPLY', a.outputs[2], 13.7)), 0.55, 0.62)
    val = math_node(nt, 'MULTIPLY', val, math_node(nt, 'MULTIPLY_ADD', vein.outputs[0], 0.9, 0.55))
    ln(val, hsv.inputs['Value'])
    pale = node(nt, 'ShaderNodeMix', data_type='RGBA')
    ln(b.outputs[0], pale.inputs['Factor'])
    ln(hsv.outputs[0], pale.inputs[6])
    pale.inputs[7].default_value = (0.90, 0.26, 0.02, 1)
    col = pale.outputs[2]
    bump = node(nt, 'ShaderNodeBump', i_Strength=0.75, i_Distance=0.00012)
    ln(vein.outputs[0], bump.inputs['Height'])
    pb = node(nt, 'ShaderNodeBsdfPrincipled')
    ln(col, pb.inputs['Base Color'])
    rough = math_node(nt, 'MULTIPLY_ADD', b.outputs[1], -0.20, 0.50)
    ln(rough, pb.inputs['Roughness'])
    pb.inputs['IOR'].default_value = 1.46
    pb.inputs['Specular IOR Level'].default_value = 0.36
    ln(bump.outputs[0], pb.inputs['Normal'])
    tl = node(nt, 'ShaderNodeBsdfTranslucent')
    ln(col, tl.inputs['Color'])
    mx = node(nt, 'ShaderNodeMixShader')
    mx.inputs[0].default_value = 0.26
    ln(pb.outputs[0], mx.inputs[1])
    ln(tl.outputs[0], mx.inputs[2])
    # as it dissolves it also turns glassy, so the last of it melts into the oil instead of shrinking away
    tr = node(nt, 'ShaderNodeBsdfTransparent', n_0=(1.0, 0.62, 0.25, 1))
    m2 = node(nt, 'ShaderNodeMixShader')
    ln(math_node(nt, 'MULTIPLY', math_node(nt, 'POWER', b.outputs[0], 2.0), 0.7), m2.inputs[0])
    ln(mx.outputs[0], m2.inputs[1])
    ln(tr.outputs[0], m2.inputs[2])
    ln(m2.outputs[0], out.inputs['Surface'])
    return m


AMBER = (4.0, 85.0, 600.0)      # absorption per metre (red, green, blue): saffron's infusion
GOLD = (0.3, 13.0, 56.0)         # the clear retinol oil
DROP = (0.6, 58.0, 240.0)        # the same gold over the drop's few millimetres


def tint(node_, sigma):
    """Beer's law from three absorption coefficients."""
    d = max(sigma) * 1.001
    node_.inputs['Density'].default_value = d
    node_.inputs['Color'].default_value = tuple(1 - x / d for x in sigma) + (1,)


def oil_mat(L, name, body=False, pigment=None, haze=0.0):
    """Clear oil. The colour comes only from the depth of oil the light has crossed."""
    m = L.glass_mat(name, ior=1.468, shadow=0.97, density=1.0, absorb=(0, 0, 0))
    nt = m.node_tree
    ln = nt.links.new
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    vol = nt.nodes['absorb'].outputs[0]
    tint(nt.nodes['absorb'], GOLD)

    def also(sock):
        nonlocal vol
        ad = node(nt, 'ShaderNodeAddShader')
        ln(vol, ad.inputs[0])
        ln(sock, ad.inputs[1])
        vol = ad.outputs[0]

    if haze:                                       # the trace of body every real oil has: it catches the key light
        sc = node(nt, 'ShaderNodeVolumeScatter', n_0=(1.0, 0.90, 0.60, 1))
        sc.name = 'haze'
        sc.inputs['Density'].default_value = haze
        sc.inputs['Anisotropy'].default_value = 0.2
        also(sc.outputs[0])
    if body:
        # light that has gone down through the oil and comes back from the dish floor under it (k), and the light
        # the full dish focuses there like a lens (e); caustics are off in the render, so they are worked out here
        k = node(nt, 'ShaderNodeAttribute', attribute_name='k')
        e = node(nt, 'ShaderNodeAttribute', attribute_name='e')
        df = node(nt, 'ShaderNodeBsdfDiffuse')
        df.name = 'floor'
        mx = node(nt, 'ShaderNodeMixShader')
        old = out.inputs['Surface'].links[0].from_socket
        lp = next(n for n in nt.nodes if n.type == 'LIGHT_PATH')
        # seen directly, or through the front wall (level: the thick front band, or down through the surface), but not
        # piped around inside the glass, so the dish itself stays neutral. The numbers are the slopes of those two
        # views where they meet the underside of the oil
        gi = node(nt, 'ShaderNodeSeparateXYZ')
        ln(node(nt, 'ShaderNodeNewGeometry').outputs['Incoming'], gi.inputs[0])
        lev = math_node(nt, 'COMPARE', gi.outputs[2], 0.745, 0.055)
        dwn = math_node(nt, 'COMPARE', gi.outputs[2], 0.893, 0.020)
        four = math_node(nt, 'MULTIPLY', math_node(nt, 'LESS_THAN', lp.outputs['Ray Depth'], 4.5), math_node(nt, 'MAXIMUM', lev, dwn))
        near = math_node(nt, 'MAXIMUM', math_node(nt, 'LESS_THAN', lp.outputs['Ray Depth'], 3.5), four)
        near = math_node(nt, 'MULTIPLY_ADD', near, 0.97, 0.03)
        ln(math_node(nt, 'MULTIPLY', k.outputs['Fac'], near), mx.inputs[0])
        ln(old, mx.inputs[1])
        ln(df.outputs[0], mx.inputs[2])
        em = node(nt, 'ShaderNodeEmission')
        em.name = 'lens'
        ln(math_node(nt, 'MULTIPLY', math_node(nt, 'MULTIPLY', e.outputs['Fac'], near), math_node(nt, 'SUBTRACT', 1.0, lp.outputs['Is Diffuse Ray'])),
           em.inputs['Strength'])
        ad = node(nt, 'ShaderNodeAddShader')
        ln(mx.outputs[0], ad.inputs[0])
        ln(em.outputs[0], ad.inputs[1])
        ln(ad.outputs[0], out.inputs['Surface'])
        try:
            m.cycles.emission_sampling = 'NONE'
        except Exception:
            pass
    if pigment is not None:
        # the saffron's own orange: soft trails that leave the threads, computed in Pigment
        tc = node(nt, 'ShaderNodeTexCoord')
        mp = node(nt, 'ShaderNodeMapping')
        ln(tc.outputs['Object'], mp.inputs['Vector'])
        mp.inputs['Scale'].default_value = (1 / (2 * Pigment.HALF * MM), 1 / (2 * Pigment.HALF * MM), 1)
        mp.inputs['Location'].default_value = (0.5, 0.5, 0)
        im = node(nt, 'ShaderNodeTexImage', image=pigment, interpolation='Linear', extension='CLIP')
        ln(mp.outputs[0], im.inputs['Vector'])
        sp = node(nt, 'ShaderNodeSeparateXYZ')
        ln(tc.outputs['Object'], sp.inputs[0])
        dp = math_node(nt, 'EXPONENT', math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', sp.outputs[2], FLOOR * MM), -1 / (4.5 * MM)))
        am = node(nt, 'ShaderNodeValue'); am.name = 'amount'
        g = math_node(nt, 'MULTIPLY', math_node(nt, 'MULTIPLY', im.outputs['Color'], dp), am.outputs[0])
        v2 = node(nt, 'ShaderNodeVolumeAbsorption', n_0=(0.978, 0.75, 0.0, 1))
        ln(g, v2.inputs['Density'])
        also(v2.outputs[0])
    ln(vol, out.inputs['Volume'])
    return m


class Pigment:
    """Colour leaving the threads: released where they are wet, carried by a slow drift, spreading as it goes."""
    G, HALF = 176, 42.0

    def __init__(self, sim, rng):
        G, H = self.G, self.HALF
        X, D, wet = sim['X'], sim['D'], sim['wet']
        F, C, M = X.shape[:3]
        ax = (np.arange(G) + 0.5) / G * 2 * H - H
        gx, gy = np.meshgrid(ax, ax)
        # a slow divergence-free drift with a little outward spread
        kx = np.fft.fftfreq(G, 2 * H / G)
        K2 = kx[None] ** 2 + kx[:, None] ** 2

        def field(cell):
            a = np.fft.ifft2(np.fft.fft2(rng.normal(size=(G, G))) * np.exp(-K2 * cell ** 2 * 4)).real
            return a / np.abs(a).max()
        psi = field(5.5) + 0.35 * field(2.6)
        vy, vx = -np.gradient(psi, axis=1), np.gradient(psi, axis=0)
        sp = np.sqrt(vx ** 2 + vy ** 2)
        k = 0.30 / np.percentile(sp, 90)
        rr = np.hypot(gx, gy)
        vx = vx * k + 0.20 * gx / 20
        vy = vy * k + 0.20 * gy / 20
        edge = sstep(40.5 - rr, 0, 5)
        vx, vy = vx * edge, vy * edge
        cell = 2 * H / G
        jx, jy = np.meshgrid(np.arange(G), np.arange(G))
        blur = np.exp(-K2 * (2 * math.pi * 0.30) ** 2 / 2)
        un = np.linspace(0, 1, M)[None]
        c = np.zeros((G, G))
        self.maps = np.zeros((F, G, G), np.float32)
        for f in range(1, F):
            a, b = eroded(D[f][:, None])
            on = (un >= a - 0.05) & (un <= b + 0.05)
            rate = (0.35 * wet[f] * (1 - D[f][:, None]) + 14 * (D[f] - D[f - 1])[:, None]) * on
            # finer than the nodes: four points between each pair
            for w in (0.0, 0.25, 0.5, 0.75):
                P = X[f][:, :-1, :2] * (1 - w) + X[f][:, 1:, :2] * w
                q = (rate[:, :-1] * (1 - w) + rate[:, 1:] * w).ravel()
                i = np.clip(((P + H) / cell).astype(int), 0, G - 1).reshape(-1, 2)
                c += np.bincount(i[:, 1] * G + i[:, 0], q, G * G).reshape(G, G) * 0.25
            x, y = np.clip(jx - vx / cell, 0, G - 1.001), np.clip(jy - vy / cell, 0, G - 1.001)
            i0, j0 = x.astype(int), y.astype(int)
            fx, fy = x - i0, y - j0
            c = ((c[j0, i0] * (1 - fx) + c[j0, i0 + 1] * fx) * (1 - fy) + (c[j0 + 1, i0] * (1 - fx) + c[j0 + 1, i0 + 1] * fx) * fy)
            c = np.maximum(np.fft.ifft2(np.fft.fft2(c) * blur).real, 0) * 0.965
            self.maps[f] = c
        top = np.percentile(self.maps.reshape(F, -1), 99, axis=1).max()
        self.maps /= top
        self.im = bpy.data.images.new('Pigment', G, G, alpha=False, float_buffer=True)
        self.im.colorspace_settings.name = 'Non-Color'

    def pose(self, t):
        x = t * (len(self.maps) - 1)
        i = min(int(x), len(self.maps) - 2)
        a = self.maps[i] * (1 - (x - i)) + self.maps[i + 1] * (x - i)
        px = np.repeat(a[..., None], 4, 2).astype(np.float32)
        px[..., 3] = 1
        self.im.pixels.foreach_set(px.ravel())
        self.im.update()
        return float(a.max())


def soft_card(L, name, az, el, dist, size, energy, target, only, edge=2.0):
    """A photographer's card behind the set that only the liquid sees; its light fades out towards the edges."""
    li = L.subject_light(name, az, el, dist, size, energy, target=target)
    co = bpy.data.collections.get('LL ' + name) or bpy.data.collections.new('LL ' + name)
    for ob in only:
        co.objects.link(ob)
    li.light_linking.receiver_collection = co
    li.visible_camera = False
    ld = li.data
    try:
        ld.use_nodes = True
    except Exception:
        pass
    nt = ld.node_tree
    em = next(n for n in nt.nodes if n.type == 'EMISSION')
    g = node(nt, 'ShaderNodeNewGeometry')
    sp = node(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(g.outputs['Parametric'], sp.inputs[0])
    f = None
    for i in (0, 1):
        x = sp.outputs[i]
        q = math_node(nt, 'MULTIPLY', math_node(nt, 'MULTIPLY', x, math_node(nt, 'SUBTRACT', 1.0, x)), 4.0, None, True)
        q = math_node(nt, 'MULTIPLY', q, edge, None, True)
        f = q if f is None else math_node(nt, 'MULTIPLY', f, q)
    nt.links.new(f, em.inputs['Strength'])
    return li


# ---------------------------------------------------------------- the light the filled dish throws on its floor
class Caustic:
    """Where the key light lands under the oil: rays through the surface, its meniscus and the round wall, followed
    with Snell's law onto the dish floor. Caustics are off in the render, so this is what puts them back."""
    G, HALF, N = 220, 42.0, 900000
    DEPTHS = np.array([0.6, 1.6, 2.8, 4.2, 6.3])

    def __init__(self, rng):
        self.maps = np.stack([self.trace(h, rng) for h in self.DEPTHS])

    def trace(self, h, rng):
        G, H, N = self.G, self.HALF, self.N
        out = np.zeros((G, G))
        for az, el, share, blur in ((-58, 38, 1.0, 0.030), (128, 24, 0.35, 0.030)):
            a, e = math.radians(az), math.radians(el)
            d0 = -np.array([math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)])
            lev = FLOOR + h
            m = 1.35 * min(1.0, 0.35 + h / 3)
            # through the surface
            n = N
            i = np.arange(n) + rng.random()                                 # evenly spread samples: no grain
            rr, th = 40.2 * np.sqrt((i * 0.7548776662466927) % 1), (i * 0.5698402909980532) % 1 * math.tau
            d = unit(d0 + rng.normal(0, blur, (n, 3)))
            p = np.stack([rr * np.cos(th), rr * np.sin(th), np.full(n, lev)], 1)
            for _ in range(4):
                r = np.hypot(p[:, 0], p[:, 1])
                dz = m * np.exp(np.minimum(r - WALL, 0) / 1.25)
                p = p + d * ((lev + dz - p[:, 2]) / d[:, 2])[:, None]
            r = np.hypot(p[:, 0], p[:, 1]) + 1e-9
            sl = m / 1.25 * np.exp(np.minimum(r - WALL, 0) / 1.25)
            nn = unit(np.stack([-sl * p[:, 0] / r, -sl * p[:, 1] / r, np.ones(n)], 1))
            w = np.where(r < WALL, 1.0, 0.0)
            out += share * self.land(p, self.bend(d, nn), w * (math.pi * 40.2 ** 2 / n))
            # through the outside wall below the surface
            n = N // 2
            i = np.arange(n) + rng.random()
            th, z = (i * 0.7548776662466927) % 1 * math.tau, 1.0 + (lev - 1.0) * ((i * 0.5698402909980532) % 1)
            d = unit(d0 + rng.normal(0, blur, (n, 3)))
            nn = np.stack([np.cos(th), np.sin(th), np.zeros(n)], 1)
            c = -(d * nn).sum(1)
            p = np.concatenate([nn[:, :2] * 41.9, z[:, None]], 1)
            w = np.maximum(c, 0) / abs(d0[2]) * (math.tau * 42 * (lev - 1.0) / n)
            out += share * self.land(p, self.bend(d, nn), w * (c > 0.05))
        cell = 2 * H / G
        out /= cell ** 2
        k = np.fft.fftfreq(G, cell)
        blur = np.exp(-(k[None] ** 2 + k[:, None] ** 2) * (2 * math.pi * 0.60) ** 2 / 2)
        return np.maximum(np.fft.ifft2(np.fft.fft2(out) * blur).real, 0)

    @staticmethod
    def bend(d, n, eta=1 / 1.47):
        c = -(d * n).sum(1, keepdims=True)
        k = np.maximum(1 - eta ** 2 * (1 - c ** 2), 0)
        return unit(eta * d + (eta * c - np.sqrt(k)) * n)

    def land(self, p, d, w):
        p, d, w = p.copy(), d.copy(), w * np.ones(len(p))
        for _ in range(4):
            sf = (FLOOR - p[:, 2]) / np.minimum(d[:, 2], -1e-4)           # to the floor
            A = (d[:, :2] ** 2).sum(1) + 1e-12
            B = (p[:, :2] * d[:, :2]).sum(1)
            C = (p[:, :2] ** 2).sum(1) - 42.0 ** 2
            sw = (-B + np.sqrt(np.maximum(B * B - A * C, 0))) / A          # to the outer wall
            hit = sw < sf
            q = p + d * np.minimum(sw, sf)[:, None]
            n = np.concatenate([q[:, :2] / 42.0, np.zeros((len(q), 1))], 1)
            c = (d * n).sum(1)
            tir = 1 - c ** 2 > 1 / 1.47 ** 2
            w = np.where(hit & ~tir, w * 0.06, w)
            d = np.where(hit[:, None], d - 2 * c[:, None] * n, d)
            p = np.where(hit[:, None], q - n * 1e-3, np.where((sf <= sw)[:, None], q, p))
            d[:, 2] = np.where(hit, d[:, 2], -1e-9)
            if not hit.any():
                break
        on = np.abs(p[:, 2] - FLOOR) < 1e-3
        i = ((p[on, :2] + self.HALF) / (2 * self.HALF) * self.G).astype(int)
        ok = ((i >= 0) & (i < self.G)).all(1)
        return np.bincount(i[ok, 1] * self.G + i[ok, 0], w[on][ok], self.G ** 2).reshape(self.G, self.G)

    def at(self, x, y, h):
        k = np.clip(np.interp(h, self.DEPTHS, np.arange(len(self.DEPTHS))), 0, len(self.DEPTHS) - 1.001)
        i = int(k)
        M = self.maps[i] * (1 - (k - i)) + self.maps[i + 1] * (k - i)
        u = np.clip((x + self.HALF) / (2 * self.HALF) * self.G - 0.5, 0, self.G - 1.01)
        v = np.clip((y + self.HALF) / (2 * self.HALF) * self.G - 0.5, 0, self.G - 1.01)
        a, b = u.astype(int), v.astype(int)
        fx, fy = u - a, v - b
        return ((M[b, a] * (1 - fx) + M[b, a + 1] * fx) * (1 - fy) + (M[b + 1, a] * (1 - fx) + M[b + 1, a + 1] * fx) * fy)


# ---------------------------------------------------------------- the oil in the dish
class Oil:
    NT, NR = 288, 124

    def __init__(self, mats, rng):
        # the true inner outline of the shared dish, pushed a hair into the glass so no two faces coincide
        ob = bpy.data.objects['Dish']
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = ev.to_mesh()
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get('co', co)
        ev.to_mesh_clear()
        co = co.reshape(-1, 3) / MM
        r, th = np.hypot(co[:, 0], co[:, 1]), np.arctan2(co[:, 1], co[:, 0])
        s = (np.abs(th) < 1e-3) & (r > 1) & (r < 40.6) & (co[:, 2] > 2.0) & (co[:, 2] < 12.6)
        pr = np.stack([r[s], co[s, 2]], 1)
        pr = pr[np.lexsort((pr[:, 1], np.minimum(pr[:, 0], 40.0).round(2)))]
        flo, wal = pr[pr[:, 1] < 4.6], pr[pr[:, 1] >= 4.6]
        pr = np.concatenate([[[0, flo[0, 1]]], flo[np.argsort(flo[:, 0] + flo[:, 1])], wal[np.argsort(wal[:, 1])]])
        d = np.gradient(pr, axis=0)
        nrm = np.stack([d[:, 1], -d[:, 0]], 1)
        nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
        pr = pr + nrm * 0.10
        pr[0, 0] = 0
        sl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))])
        self.cs = np.linspace(0, sl[-1], 1400)
        self.cr, self.cz = np.interp(self.cs, sl, pr[:, 0]), np.interp(self.cs, sl, pr[:, 1])
        print('OIL outline', pr[-1], pr[1], len(pr), flush=True)

        self.th = np.arange(self.NT) / self.NT * math.tau
        x = np.linspace(0, 1, self.NR)
        self.u = 1 - (1 - x) ** 1.75
        self.lobes = sum(rng.normal(0, 1) / k * np.cos(k * self.th + rng.uniform(0, math.tau)) for k in range(2, 9))
        self.lobes /= np.abs(self.lobes).max()
        nt, nr = self.NT, self.NR
        v = np.arange(nt * nr).reshape(nr, nt)
        n = np.roll(v, -1, 1)
        top = np.stack([v[:-1], v[1:], n[1:], n[:-1]], -1).reshape(-1, 4)
        low = top[:, ::-1] + nt * nr
        self.ob = mesh_object('Oil', 2 * nt * nr, np.concatenate([top, low]), mats[0],
                              [('k', 'FLOAT'), ('e', 'FLOAT')])
        self.mats = mats
        self.caustic = Caustic(rng)
        self.gain = 1.32

    def height(self, r, t):
        """Top surface, mm, at radii r (.., NT)."""
        h = oil_depth(t)
        rho = oil_reach(t) * (1 + 0.085 * self.lobes)
        w = 1.2 + 2.0 * min(1.0, h / 1.3)
        s = clamp01((rho - r) / w)
        z = FLOOR - 0.1 + (h + 0.1) * np.sqrt(1 - (1 - s) ** 2)
        m = 1.35 * sstep(rho, WALL - 0.4, WALL + 5.0) * min(1.0, 0.35 + h / 3)
        return z + m * np.exp(np.minimum(r - WALL, 0.2) / 1.25)

    def pose(self, t, threads):
        h = oil_depth(t)
        self.ob.hide_render = bool(h < 0.02)
        if h < 0.02:
            return
        nt, nr = self.NT, self.NR
        zt = self.height(np.broadcast_to(self.cr[:, None], (len(self.cs), nt)), t)
        above = self.cz[:, None] >= zt
        above[:40] = False
        above[-1] = True
        e = np.argmax(above, 0)
        i = np.arange(nt)
        d0, d1 = (zt[e - 1, i] - self.cz[e - 1]), (zt[e, i] - self.cz[e])
        f = clamp01(d0 / np.where(np.abs(d0 - d1) < 1e-9, 1, d0 - d1))
        se = self.cs[e - 1] + (self.cs[e] - self.cs[e - 1]) * f
        re, ze = np.interp(se, self.cs, self.cr), np.interp(se, self.cs, self.cz)
        r = self.u[:, None] * re[None]
        z = self.height(r, t)
        z[-1] = ze
        co, si = np.cos(self.th)[None], np.sin(self.th)[None]
        x, y = r * co, r * si
        # the oil creeps a little way up every thread that breaks the surface
        X, D, a, b = threads
        un = np.linspace(0, 1, X.shape[1])[None]
        on = (un >= a) & (un <= b) & (D[:, None] < 0.9)
        lev = FLOOR + h
        z0, z1 = X[:, :-1, 2], X[:, 1:, 2]
        hit = ((z0 - lev) * (z1 - lev) < 0) & on[:, :-1] & on[:, 1:]
        if hit.any():
            k = ((lev - z0) / np.where(np.abs(z1 - z0) < 1e-6, 1, z1 - z0))[hit][:, None]
            p = X[:, :-1, :2][hit] * (1 - k) + X[:, 1:, :2][hit] * k
            wgt = np.broadcast_to(1 - D[:, None], hit.shape)[hit] * sstep(h, 0.3, 1.3)
            bump = np.zeros_like(z)
            for px, w in zip(p, wgt):
                q = np.hypot(x - px[0], y - px[1])
                bump = np.maximum(bump, w * 0.42 * np.exp(-q / 0.75))
            z[:-6] += bump[:-6]
        top = np.stack([x, y, z], -1)
        s = self.u[:, None] * se[None]
        br, bz = np.interp(s, self.cs, self.cr), np.interp(s, self.cs, self.cz)
        low = np.stack([br * co, br * si, bz], -1)
        k, e = np.zeros((2, nr, nt)), np.zeros((2, nr, nt))
        k[1], e[1] = self.body(br * co, br * si, bz, t)
        put(self.ob, np.concatenate([top.reshape(-1, 3), low.reshape(-1, 3)]), k=k, e=e)

    def body(self, x, y, z, t):
        """Light on the dish floor under the oil. k: what the floor simply scatters back. e: the key light focused
        by the oil (Caustic), stronger on the side away from the key."""
        a = np.arctan2(y, x) - math.radians(35)
        r = np.hypot(x, y) / WALL
        h = oil_depth(t)
        full = sstep(oil_reach(t), WALL - 1, WALL + 8)
        c = self.caustic.at(x, y, max(h, 0.6))
        c = 1.0 * (1 - full) + full * np.minimum((c / 1.25) ** 1.25, 2.6)
        # the bright crescent a round, full dish gathers opposite the light
        b = np.arctan2(y, x) - math.radians(18)
        c = c + full * 1.5 * sstep(h, 1.5, 5.5) * np.exp(-((np.cos(b) - 1) / 0.16) ** 2) * sstep(r, 0.60, 0.86) * (1 - sstep(r, 0.88, 0.925))
        side = 0.86 + 0.28 * np.cos(a) * np.minimum(r * 1.1, 1)
        # towards the far wall the light falls away, so the red room shows through the clear oil there
        side = side * (1 - 0.62 * sstep(np.sin(np.arctan2(y, x)) * r, 0.35, 0.95))
        deep = 0.72 * sstep(h, 0.02, 1.1) + 0.28 * sstep(h, 0.8, 5.2)
        floor = 1 - sstep(z, FLOOR + 0.5, FLOOR + 2.0)
        gain = 0.75 + (self.gain - 0.75) * sstep(t, 0.50, 0.88)
        return 0.045 * deep * floor, gain * c * side * deep * floor


# ---------------------------------------------------------------- the pipette and its drop
def pendant(a, cap, npts=72):
    """Young-Laplace pendant drops hanging from a rim of radius a (mm), capillary length cap: profiles by volume."""
    fam = []

    def trace(b):
        ds = 0.004 * a
        r, z, p, v = 0.0, 0.0, 0.0, 0.0
        pts, cross = [(0.0, 0.0)], []
        for _ in range(9000):
            k = 1 / b if r < 1e-6 else math.sin(p) / r
            dp = 2 / b - z / cap ** 2 - k
            pm = p + dp * ds / 2
            r2, z2 = r + math.cos(pm) * ds, z + math.sin(pm) * ds
            v += math.pi * ((r + r2) / 2) ** 2 * (z2 - z)
            if (r - a) * (r2 - a) < 0:
                cross.append((v, len(pts)))
            r, z = r2, z2
            p += dp * ds
            pts.append((r, z))
            if len(cross) == 2 or p < 0 or r <= 0:
                break
        return np.array(pts), cross

    for b in np.linspace(9 * a, 1.02 * a, 26):
        pts, cr = trace(b)
        if cr:
            fam.append((cr[0][0], pts[:cr[0][1] + 1]))
    top = 0
    for b in np.linspace(1.0 * a, 3.2 * a, 90):
        pts, cr = trace(b)
        if len(cr) == 2:
            if cr[1][0] > top:
                top = cr[1][0]
                fam.append((cr[1][0], pts[:cr[1][1] + 1]))
    fam.sort(key=lambda f: f[0])
    vol = np.array([f[0] for f in fam])
    prof = []
    for _, p in fam:
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        q = np.linspace(0, s[-1], npts)
        p = np.stack([np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])], 1)
        p[:, 1] -= p[-1, 1]                                              # hang it from z = 0
        p[-1, 0] = a
        prof.append(p)
    return vol, np.array(prof)


class Lathe:
    def __init__(self, name, npts, mat, seg=96):
        self.seg, self.n = seg, npts
        v = np.arange(npts * seg).reshape(npts, seg)
        n = np.roll(v, -1, 1)
        f = np.stack([v[:-1], n[:-1], n[1:], v[1:]], -1).reshape(-1, 4)
        self.ob = mesh_object(name, npts * seg, f, mat)
        a = np.arange(seg) / seg * math.tau
        self.c, self.s = np.cos(a), np.sin(a)

    def set(self, prof):
        prof = np.asarray(prof, float)
        r = np.maximum(prof[:, :1], 1e-4)
        put(self.ob, np.stack([r * self.c, r * self.s, np.broadcast_to(prof[:, 1:], (self.n, self.seg))], -1))


TIP_R, BORE = 1.90, 1.08


def pipette_outer():
    """Outer and inner outline of a plain glass dropper, tip at z = 0, going up: a straight 7 mm tube with an even
    wall, drawn out to a fine tip."""
    q = np.concatenate([np.linspace(0, 60, 500), np.linspace(60, 150, 40)[1:]])

    def outline(tip, neck, tube):
        k = np.interp(q, [0, 7, 30, 150], [tip, neck, tube, tube])
        step = 60 / 499
        n = q <= 60
        g = np.exp(-0.5 * (np.arange(-60, 61) * step / 1.9) ** 2)
        g /= g.sum()
        pad = np.concatenate([np.interp(np.arange(-60, 0) * step, [-7, 0], [2 * tip - neck, tip]), k[n], np.full(60, tube)])
        k[n] = np.convolve(pad, g, 'valid')
        return k
    return q, outline(TIP_R, 2.12, 3.5), outline(BORE, 1.22, 2.18)


class Pipette:
    REST = 34.0                                                          # height of the tip, mm

    def __init__(self, L):
        q, ro, ri = pipette_outer()
        self.q, self.ri, self.r0, self.b0 = q, ri, ro[0], ri[0]
        a = np.linspace(0, math.pi / 2, 9)
        lip, li2 = 0.27, 0.16
        # fire-polished tip: rounded at the outer edge and at the bore
        out = [(ro[0] - lip + lip * math.sin(x), lip - lip * math.cos(x)) for x in a]
        inn = [(ri[0] + li2 - li2 * math.sin(x), li2 - li2 * math.cos(x)) for x in a]
        k = q > lip + 0.05
        prof = inn[::-1] + out + list(zip(ro[k], q[k])) + [(3.1, 150.4)] + list(zip(ri[k][::-1], q[k][::-1]))
        self.glass = L.K._lathe('Pipette glass', prof + [prof[0]], 256)
        self.glass.data.materials.append(L.glass_mat('Pipette glass', shadow=0.95))
        self.vol, self.prof = pendant(self.r0 - 0.02, 4.55)
        print('DROP volume %.0f mm3, width %.2f, height %.2f' % (
            self.vol[-1], 2 * self.prof[-1][:, 0].max(), -self.prof[-1][:, 1].min()), flush=True)
        self.ncol, self.nmen = 110, 16
        n = self.prof.shape[1] + 5 + self.ncol + self.nmen
        self.liq = Lathe('Pipette oil', n, oil_mat(L, 'Drop oil', haze=16.0), 128)
        tint(self.liq.ob.data.materials[0].node_tree.nodes['absorb'], DROP)

    def pose(self, t):
        tip = self.REST + 76 * (1 - even(t, 0.44, 0.83))
        grow = even(t, 0.68, 0.92)
        v = self.vol[0] + (0.975 * self.vol[-1] - self.vol[0]) * grow
        i = int(np.clip(np.searchsorted(self.vol, v) - 1, 0, len(self.vol) - 2))
        f = (v - self.vol[i]) / (self.vol[i + 1] - self.vol[i])
        d = self.prof[i] * (1 - f) + self.prof[i + 1] * f
        d = d + np.array([0, 0.24])                                      # it wets the rounded edge of the tip
        g, h = self.r0, self.b0
        emb = [(g - 0.06, 0.30), (g - 0.14, 0.32), (h + 0.22, 0.32), (h + 0.09, 0.38), (h + 0.05, 0.50)]
        top = 36.0 - (v - self.vol[0]) / 14.9
        zc = np.linspace(0.7, top, self.ncol)
        rc = np.interp(zc, self.q, self.ri) + 0.04
        R = rc[-1]
        x = np.linspace(0, 1, self.nmen + 1)[1:]
        rm = R * (1 - x)
        zm = top - R * 0.62 * (1 - np.sqrt(np.maximum(0, 1 - (1 - x) ** 2 * 0.0 - (1 - (1 - x) ** 2) * 0.86)))
        p = np.concatenate([d, emb, np.stack([rc, zc], 1), np.stack([rm, zm], 1)])
        self.liq.set(p)
        for ob in (self.glass, self.liq.ob):
            ob.location = (0, 0, tip * MM)
            ob.hide_render = bool(tip > 109)


# ---------------------------------------------------------------- the two calls the kit makes
def build(L):
    S.clear()
    rng = np.random.default_rng(SEED + 1)
    sim = cached_sim()
    S['skin'] = sk = Skin(sim, rng)
    S['saf'] = mesh_object('Saffron', sk.C * STAT * LOOP, sk.faces, saffron_mat(L),
                           [('sa', 'FLOAT_VECTOR'), ('sb', 'FLOAT_VECTOR')])
    S['pig'] = Pigment(sim, rng)
    S['oil'] = Oil([oil_mat(L, 'Oil saffron', body=True, pigment=S['pig'].im), oil_mat(L, 'Oil gold', body=True)], rng)
    S['pip'] = pp = Pipette(L)
    soft_card(L, 'Card pool', 182.5, 8.75, 0.36, (0.036, 0.0085), 0.0027, (0, 0, 0.0085), [S['oil'].ob], 4.5)
    # three pale cards that only the pipette sees: one high behind it for the belly of the drop, two low at the sides
    # for the oil in the glass, with the dark room left between them
    liquid = [pp.glass, pp.liq.ob]
    soft_card(L, 'Card drop', 176, 34, 0.30, (0.22, 0.14), 0.50, (0, 0, 0.032), liquid)
    S['behind'] = behind = soft_card(L, 'Card behind', 180, 0, 0.12, (0.075, 0.085), 0.0195, (0, 0, 0.0165), liquid, 5.0)
    behind.data.color = (1.0, 0.86, 0.66)
    # only light that has crossed the filled part sees it (six faces, not the four of the empty tube or the two of the
    # drop), so the empty tube stays clear and the drop keeps the room upside down in it
    nt = behind.data.node_tree
    em = next(n for n in nt.nodes if n.type == 'EMISSION')
    rd = node(nt, 'ShaderNodeLightPath').outputs['Ray Depth']
    see = math_node(nt, 'GREATER_THAN', rd, 5.5)
    nt.links.new(math_node(nt, 'MULTIPLY', em.inputs['Strength'].links[0].from_socket, see), em.inputs['Strength'])
    behind.location = (-0.016, 0.12, 0.0145)
    behind.rotation_euler = (math.radians(-90), 0, 0)
    soft_card(L, 'Card left', -146, -5, 0.22, (0.10, 0.11), 0.050, (0, 0, 0.045), liquid)
    soft_card(L, 'Card right', 146, -5, 0.22, (0.08, 0.11), 0.026, (0, 0, 0.045), liquid)
    print('TRIS about %d k' % ((len(sk.faces) * 2 + Oil.NT * Oil.NR * 4) / 1000), flush=True)


def pose(L, t):
    sk = S['skin']
    co, sa, sb = sk.at(t)
    put(S['saf'], co, sa=sa, sb=sb)
    S['saf'].hide_render = bool(sk.now[1].min() > 0.985)
    S['oil'].pose(t, sk.now)
    clear = sstep(t, 0.46, 0.86)
    some = S['pig'].pose(t)
    amount = 1000 * (1 - sstep(t, 0.58, 0.87)) if some > 1e-3 else 0.0
    mats = S['oil'].mats
    me = S['oil'].ob.data
    want = mats[0] if amount > 0.5 else mats[1]
    if me.materials[0] is not want:
        me.materials[0] = want
    nt = want.node_tree
    tint(nt.nodes['absorb'], [L.lerp(a, b, clear) for a, b in zip(AMBER, GOLD)])
    # light that crosses the infusion comes back orange, later gold
    nt.nodes['floor'].inputs[0].default_value = tuple(L.lerp(a, b, clear) for a, b in zip((0.95, 0.42, 0.09), (0.95, 0.60, 0.22))) + (1,)
    nt.nodes['lens'].inputs[0].default_value = tuple(L.lerp(a, b, clear) for a, b in zip((1.0, 0.37, 0.045), (1.0, 0.685, 0.28))) + (1,)
    if 'amount' in nt.nodes:
        nt.nodes['amount'].outputs[0].default_value = float(amount)
    S['pip'].pose(t)
    S['behind'].location.z = 0.0225 + S['pip'].glass.location.z - Pipette.REST * MM     # it goes with the pipette
