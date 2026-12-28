"""THE NIGHT MARE: a carousel horse as big as a hill. Every night after closing time it tore a little harder; tonight it is loose and
rears out of the sea, the twisted brass pole still through its back. The head and one flank are bones already.

Local axes: f forward (nose), u up, r toward its right flank. Everything is a swept tube with an ink shell round it."""
import math

import numpy as np

from coatkit import mf, rgb, smooth, unit
from coat_screamline_print import CREAM, GOLD, INK, ORANGE, SEA, TEAL, VERM

HIDE, SHEEN, GLOW, BONE_, HOLLOW = "#4a2a94", "#a04ac0", "#ff8a4a", "#fff0cf", "#12081f"


def OCTA(r):
    """Eight triangles are a bulb at four hundred metres."""
    V = np.array([(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)], float); I = np.array([(a, b, c) if ((np.cross(V[b] - V[a], V[c] - V[a])) @ (V[a] + V[b] + V[c])) > 0 else (a, c, b) for a in (0, 1) for b in (2, 3) for c in (4, 5)]); m = mf.Mesh(V, I, None, V[:, :2]); m.N = np.float32(V / r); return m


class Mare(object):
    def __init__(self, center, yaw, scale=1.0):
        a = math.radians(yaw); self.F, self.R, self.U = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)]), np.array([0, 1.0, 0]); self.c = np.asarray(center, float); self.k = scale; self.M = np.stack([self.F, self.U, self.R], 1); self.paint, self.bulb = [], []

    def at(self, p):
        return self.c + self.k * (np.asarray(p, float) @ self.M.T)

    # ---- tubes
    def sweep(self, path, h, w, sides=10, tip=False, side=(0, 0, 1.0), turn=0.0):
        """Rings along a path: h = half size in the plane of the animal, w = half size across it. Returns V, I, (ring, angle)."""
        p = np.asarray(path, float); n = len(p); h, w = (np.broadcast_to(np.asarray(v, float), n) for v in (h, w)); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); a = np.arange(sides) / sides * 2 * math.pi; V = []
        for k in range(n):
            x = unit(np.cross(np.asarray(side, float), t[k])); z = np.cross(t[k], x); b = a + turn * k; V.append(p[k] + np.outer(np.cos(b) * h[k], x) + np.outer(np.sin(b) * w[k], z))
        V = np.concatenate(V); I = [q for k in range(n - 1) for j in range(sides) for q in ((k * sides + j, k * sides + (j + 1) % sides, (k + 1) * sides + (j + 1) % sides), (k * sides + j, (k + 1) * sides + (j + 1) % sides, (k + 1) * sides + j))]
        if tip:
            V = np.concatenate([V, [p[-1] + t[-1] * (h[-1] + w[-1]) * 0.35, p[0] - t[0] * (h[0] + w[0]) * 0.35]]); e = (n - 1) * sides; I += [(e + j, e + (j + 1) % sides, n * sides) for j in range(sides)] + [((j + 1) % sides, j, n * sides + 1) for j in range(sides)]
        I = np.array(I); T = V[I[:2 * sides * (n - 1)]]; mid = np.repeat((p[:-1] + p[1:]) / 2, 2 * sides, 0); nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); I = I if (nn * (T.mean(1) - mid)).sum() > 0 else I[:, ::-1]; return V, I

    def mesh(self, V, I, col, smooth_=True):
        W = self.at(V); T = W[I]; loc = np.asarray(V, float)[I]; flip = (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * ((np.cross(loc[:, 1] - loc[:, 0], loc[:, 2] - loc[:, 0])) @ self.M.T)).sum() < 0; I = I[:, ::-1] if flip else I; m = mf.Mesh(W, I, None, W[:, [2, 1]] / 11.0)
        if smooth_:
            m.recompute_normals(smooth=True)
        m.C[:, :3] = np.float32(col(np.asarray(V, float), m.N.astype(float)) if callable(col) else rgb(col)); self.paint.append(m); return m

    def limb(self, path, h, w, col, sides=10, tip=False, line=0.0, side=(0, 0, 1.0)):
        V, I = self.sweep(path, h, w, sides, tip, side); self.mesh(V, I, col)
        if line:
            V, I = self.sweep(path, np.asarray(h, float) + line, np.asarray(w, float) + line, max(4 if sides < 6 else 5, sides - 4), tip, side); self.mesh(V, I[:, ::-1], INK)

    def lamp(self, p, r=0.95):
        self.bulb.append(OCTA(r * self.k).move(*self.at(p)))

    def tri(self, pts, col):
        """A flat paper triangle seen from both sides."""
        V = np.asarray(pts, float); self.mesh(np.concatenate([V, V]), np.array([[0, 1, 2], [3, 5, 4]]), col, False)


def curve(pts, n):
    p = np.asarray(pts, float); q = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]); t = np.linspace(0, len(p) - 1 - 1e-6, n); i = t.astype(int); u = (t - i)[:, None]; a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
    return 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)


def hide(lo=0.0, hi=1.0):
    """Printed light: violet, a magenta sheen where it looks up, a hot edge toward the sun behind it, ink toward the water."""
    def f(V, N):
        up = smooth(0.15, 0.95, N[:, 1])[:, None]; back = smooth(0.25, 0.95, -N[:, 0])[:, None]; sea = smooth(26.0, 0.0, V[:, 1])[:, None]; q = rgb(HIDE) * (1 - up) + rgb(SHEEN) * up; q = q * (1 - 0.75 * back) + rgb(GLOW) * 0.75 * back; return (q * (1 - 0.70 * sea) + rgb("#1d1040") * 0.70 * sea) * 1.15
    return f


def bone(V, N):
    up = smooth(-0.9, 0.2, N[:, 1])[:, None]; return (rgb("#e0c0b4") * (1 - up) + rgb(BONE_) * up) * np.array([1.42, 1.50, 1.34])


def build(center=(-300.0, -0.7, -118.0), yaw=8.0, scale=1.0):
    m = Mare(center, yaw, scale); skin = hide()
    # body: rump low, chest high
    B = curve([(-36, 25, 0), (-27, 33, 0), (-13, 42, 0), (2, 51, 0), (15, 58, 0), (22, 62, 0)], 12); s = np.linspace(0, 1, 12); bh = np.interp(s, [0, .10, .28, .52, .78, 1], [7, 13.5, 15.5, 13.8, 16.0, 11]); bw = np.interp(s, [0, .10, .28, .52, .78, 1], [6, 11.5, 13.5, 12.6, 13.0, 8])

    def flank(V, N):                                                     # the right side is open: dark inside, ribs over it
        q = skin(V, N); t = np.array([np.linalg.norm(B - v, axis=1).argmin() for v in V]) / 11.0; k = smooth(0.24, 0.30, t) * smooth(0.72, 0.64, t) * smooth(3.0, 6.5, V[:, 2]); return q * (1 - k[:, None]) + rgb(HOLLOW) * k[:, None]
    m.limb(B, bh, bw, flank, 16, True, 0.9)
    T = np.gradient(B, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); on = lambda t, a, off: (lambda i, u: (lambda p, tt, h, w: p + math.cos(a) * (h + off) * unit(np.cross((0, 0, 1.0), tt)) + math.sin(a) * (w + off) * np.array([0, 0, 1.0]))(B[i] * (1 - u) + B[i + 1] * u, unit(T[i] * (1 - u) + T[i + 1] * u), np.interp(t, s, bh), np.interp(t, s, bw)))(min(int(t * 11), 10), t * 11 - min(int(t * 11), 10))  # noqa: E731
    top = 0.0 if on(0.5, 0.0, 0)[1] > on(0.5, math.pi, 0)[1] else math.pi; sg = 1 if top == 0 else -1; A = lambda deg: top + sg * math.radians(deg)  # noqa: E731  0 = back, 90 = right flank, 180 = belly
    right = 1 if on(0.5, A(90), 0)[2] > 0 else -1
    for k, t in enumerate(np.linspace(0.30, 0.66, 6)):                   # ribs
        p = np.array([on(t + 0.012 * math.sin(math.radians(d)), A(right * d), 0.7) for d in (22, 48, 76, 104, 130, 150)]); m.limb(p, [1.3, 1.6, 1.6, 1.5, 1.2, 0.8], 0.9, bone, 6, True, side=(1.0, -0.6, 0))
    # neck and mane
    N_ = curve([(14, 60, 0), (18.5, 74, 0), (18.5, 87, 0), (24, 98, 0), (32, 103, 0)], 9); nh = np.interp(np.linspace(0, 1, 9), [0, .35, .7, 1], [15, 11, 8.0, 7.0]); nw = np.interp(np.linspace(0, 1, 9), [0, .35, .7, 1], [9.5, 6.6, 5.0, 4.6]); m.limb(N_, nh, nw, skin, 12, False, 0.9)
    r = np.random.default_rng(4); crest = N_ + np.stack([-np.interp(np.arange(9), [0, 3, 6, 8], [9.5, 9.0, 6.0, 2.0]), np.interp(np.arange(9), [0, 3, 6, 8], [6.0, 3.0, 5.0, 7.0]), np.zeros(9)], 1)
    for k in range(9):                                                   # kelp, blown back by the leap
        p = crest[min(k, 8)] + np.array([0, 0, r.uniform(-1.5, 1.5)]); L = 30 - 9 * abs(k - 4) / 4 + r.uniform(-3, 3); w = r.uniform(-1, 1); q = curve([p + (3.0, 0, 0), p + (-0.30 * L, 0.22 * L + 2 * w, w), p + (-0.66 * L, 0.18 * L - 3 * w, 3 * w), p + (-1.0 * L, 0.34 * L + 3 * w, 2 * w)], 6); c1, c2 = (SEA, TEAL) if k % 2 else (TEAL, "#0b4f5c")
        m.limb(q, [3.6, 4.6, 4.2, 3.0, 1.7, 0.4], [1.5, 1.6, 1.4, 1.0, 0.7, 0.3], lambda V, N, c1=c1, c2=c2, p=p, L=L: (lambda u: (rgb(c2) * (1 - u) + rgb(c1) * u) * 1.25)(np.clip((p[0] - V[:, 0]) / L, 0, 1)[:, None]), 5, False, 0.55)
    for k, (dy, c1) in enumerate(((0, TEAL), (6, SEA), (-7, "#0b4f5c"), (12, TEAL))):      # tail
        p = np.array([-40.0, 30.0 + 0.35 * dy, (k - 1.5) * 2.2]); q = curve([p + (6, 0, 0), p + (-10, 9 + dy * 0.5, 0), p + (-25, 8 + dy, 2 * k - 3), p + (-36, -6 + dy, 0), p + (-50 - 3 * k, -4 + 1.6 * dy, 2)], 8); m.limb(q, [2.5, 4.4, 5.0, 4.6, 3.8, 2.8, 1.6, 0.4], [1.8, 2.0, 1.9, 1.6, 1.3, 1.0, 0.7, 0.3], lambda V, N, c1=c1: rgb(c1) * (1.0 + 0.35 * smooth(-0.4, 0.8, N[:, 1])[:, None]), 5, False, 0.55)
    # head: a skull on a living neck
    ax = unit([27.0, -15.0, 0]); up = np.array([-ax[1], ax[0], 0]); H = lambda x, y, z=0.0: np.array([30.0, 104.0, 0]) + ax * x + up * y + np.array([0, 0, 1.0]) * z  # noqa: E731
    sk = [(-7, -0.5, 4.8, 4.2), (-2, 0.8, 8.2, 6.6), (5, 0.8, 8.6, 7.0), (12, -0.6, 6.8, 5.6), (20, -1.2, 4.9, 4.0), (27, -1.4, 4.4, 4.2), (32, -2.0, 3.4, 3.4)]; m.limb([H(x, y) for x, y, _, _ in sk], [q[2] for q in sk], [q[3] for q in sk], bone, 12, True, 0.8)
    jw = [(1, -9.5, 4.2, 4.4), (8, -14.5, 3.6, 4.0), (16, -17.6, 2.6, 3.3), (24, -20.0, 2.4, 3.2), (29, -21.2, 1.8, 2.6)]; m.limb([H(x, y) for x, y, _, _ in jw], [q[2] for q in jw], [q[3] for q in jw], bone, 8, True, 0.7)
    m.limb([H(6, -5.5), H(14, -9.8), H(23, -12.0)], [3.4, 3.6, 1.0], [3.6, 3.0, 1.0], "#5c0f24", 6, True)                            # the throat behind the teeth
    for e in (-1, 1):
        for k in range(7):
            x = 12.5 + 2.95 * k; y = -5.4 - 0.12 * k + 0.55 * (k > 4); z = e * np.interp(x, [12, 20, 27, 32], [4.6, 3.5, 3.6, 2.6]); L = 4.2 if k in (0, 5) else 3.2; m.tri([H(x, y + 1.2, z), H(x + 2.7, y + 1.2, z), H(x + 1.35, y - L, z * 0.96)], "#fff9e6")
        for k in range(6):
            x = 9.5 + 3.1 * k; y = np.interp(x, [8, 16, 24, 29], [-11.4, -15.2, -17.8, -19.4]); z = e * np.interp(x, [8, 16, 24, 29], [3.6, 3.0, 2.9, 2.2]); m.tri([H(x, y - 0.8, z), H(x + 2.7, y - 1.6, z), H(x + 1.2, y + 3.0, z * 0.96)], "#fff9e6")
        c = H(3.6, 2.6, e * 6.2); q = np.array([c + ax * 3.9 * math.cos(a) + up * 3.3 * math.sin(a) + np.array([0, 0, e * (0.9 - 0.35 * abs(math.cos(a)))]) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]); I = np.array([[12, i, (i + 1) % 12] for i in range(12)]); V = np.concatenate([q, [c + (0, 0, e * 1.1)]]); T3 = V[I[0]]; I = I if np.cross(T3[1] - T3[0], T3[2] - T3[0])[2] * e > 0 else I[:, ::-1]; m.mesh(V, I, HOLLOW, False); m.lamp(c + (0, 0, e * 1.2), 1.9)
        c = H(29.6, 0.2, e * 3.5); q = np.array([c + ax * 1.5 * math.cos(a) + up * 0.9 * math.sin(a) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]) + (0, 0, e * 0.35); I = np.array([[0, i, i + 1] for i in range(1, 7)]); T3 = q[I[0]]; I = I if np.cross(T3[1] - T3[0], T3[2] - T3[0])[2] * e > 0 else I[:, ::-1]; m.mesh(q, I, HOLLOW, False)
        m.limb([H(-4.5, 6.4, e * 4.2), H(-7.0, 12.0, e * 5.4), H(-8.0, 17.5, e * 5.0)], [2.6, 2.4, 0.4], [1.6, 1.5, 0.3], skin, 6, True, 0.5)
    # bridle, breast strap, saddle: vermilion with bulbs
    def strap(pts, h=0.9, col=VERM, n=0, r_=0.8):
        p = np.asarray(pts, float); q = np.concatenate([p, p[:1]]); V, I = m.sweep(q, h, 0.7, 4, False, side=(0.3, 0.9, 0.31)); m.mesh(V, I, col)
        for i in range(n):
            m.lamp(q[int(i * len(p) / n)] + unit(q[int(i * len(p) / n)] - p.mean(0)) * 1.1, r_)
    ring = lambda x, y, h, w, n=10: [H(x + 0.0 * a, y + h * math.cos(a), w * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]  # noqa: E731
    strap(ring(24.0, -1.3, 5.3, 4.8), n=6); strap(ring(9.5, 0.0, 8.4, 6.9), n=8)
    for e in (-1, 1):
        m.limb([H(9.5, -1.0, e * 7.0), H(17, -1.8, e * 5.4), H(24, -1.6, e * 4.8)], 0.9, 0.6, VERM, 5); m.limb([H(24, -4.5, e * 4.4), H(6, -16, e * 8.0), np.array([22.0, 78.0, e * 8.2]), np.array([8.0, 71.0, e * 9.5])], 0.8, 0.6, VERM, 5)
    P = lambda t, off=1.0, n=16, d0=0.0: [on(t, A(d0 + 360.0 * i / n), off) for i in range(n)]  # noqa: E731
    strap(P(0.86, n=12), 1.5, GOLD, 12, 1.0)
    for lo, hi, off, col, half in ((0.40, 0.66, 1.5, GOLD, 58), (0.42, 0.64, 2.2, VERM, 52), (0.46, 0.60, 3.0, ORANGE, 34)):      # saddle, three sheets of leather
        d = np.linspace(-half, half, 9); g = np.linspace(lo, hi, 5); V = np.array([on(t, A(right * x), off + 3.2 * (abs(2 * (t - lo) / (hi - lo) - 1) ** 3) * math.cos(math.radians(x))) for t in g for x in d]); I = np.array([w for i in range(4) for j in range(8) for w in ((i * 9 + j, i * 9 + j + 1, i * 9 + j + 10), (i * 9 + j, i * 9 + j + 10, i * 9 + j + 9))]); T3 = V[I]; nn = np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0]); I = I if nn[:, 1].sum() > 0 else I[:, ::-1]; m.mesh(V, I, col)
        if col == GOLD:
            for t in g:
                for x in (-half, half):
                    m.lamp(on(t, A(right * x), off + 0.8), 1.0)
    # legs: two in the water, two in the air
    hoof = lambda a, b, r0: m.limb([a, (np.asarray(a) + b) / 2, b], [r0, r0 * 1.35, r0 * 1.6], [r0, r0 * 1.35, r0 * 1.6], lambda V, N: rgb(GOLD) * (0.75 + 0.4 * smooth(-0.5, 0.6, N[:, 1])[:, None]), 8, True, 0.6)  # noqa: E731
    for pts, h, w in (([(13, 55, 9), (26, 57, 11.5), (37, 62, 12), (42, 52, 12), (43, 42, 12)], [9, 7.4, 4.8, 3.3, 3.1], [6.5, 5.6, 4.4, 3.2, 3.0]), ([(15, 57, -9), (31, 65, -11), (43, 76, -11), (54, 71, -11), (62, 63, -11)], [9, 7.4, 4.8, 3.3, 3.1], [6.5, 5.6, 4.4, 3.2, 3.0]),
                      ([(-28, 30, 8), (-17, 20, 11), (-21, 10, 11.5), (-31, 4, 11.5), (-29, -8, 11.5)], [13, 9.0, 5.6, 4.0, 3.6], [8, 7.0, 4.8, 3.8, 3.4]), ([(-31, 28, -8), (-26, 17, -11), (-33, 8, -11.5), (-43, 3, -11.5), (-42, -8, -11.5)], [13, 9.0, 5.6, 4.0, 3.6], [8, 7.0, 4.8, 3.8, 3.4])):
        m.limb(curve(pts, 8), np.interp(np.linspace(0, 4, 8), range(5), h), np.interp(np.linspace(0, 4, 8), range(5), w), skin, 8, True, 0.8)
    hoof(np.array([43.2, 41, 12]), np.array([41.5, 33.5, 12]), 3.0); hoof(np.array([62.6, 62.4, -11]), np.array([67.5, 56.0, -11]), 3.0)
    # the pole: barley sugar in brass, bent where it broke off the ceiling
    n = 25; y = np.linspace(-6, 146, n); x = 1.0 + 7.0 * smooth(118, 146, y); V, I = m.sweep(np.stack([x, y, 0 * y], 1), 2.35, 2.35, 8, False, turn=0.785); k = np.repeat(np.arange(n), 8); a = np.tile(np.arange(8), n); m.mesh(V, I, lambda V_, N: np.where((a % 4 < 2)[:, None], rgb(GOLD), rgb("#c4501e")) * (1.0 + 0.0 * k[:, None]) * 1.2); m.mesh(*(lambda q: (q[0], q[1][:, ::-1]))(m.sweep(np.stack([x, y, 0 * y], 1)[::4], 3.0, 3.0, 5)), INK)
    m.limb([(8.0, 145, 0), (8.6, 148, 0), (9.2, 151.5, 0), (9.6, 154.0, 0)], [3.2, 5.0, 4.4, 1.0], [3.2, 5.0, 4.4, 1.0], GOLD, 8, True, 0.7)
    # rings on the water
    for f, z in ((-29, 11.5), (-42, -11.5), (1, 0)):
        for r0, r1 in ((5.6, 7.0), (9.4, 10.2)):
            t = np.linspace(0, 2 * math.pi, 10, endpoint=False); q = np.concatenate([np.stack([f + rr * np.cos(t), np.full(10, 0.14), z + rr * 0.8 * np.sin(t)], 1) for rr in (r0, r1)]); I = np.array([w for j in range(10) for w in ((j, (j + 1) % 10, 10 + (j + 1) % 10), (j, 10 + (j + 1) % 10, 10 + j))]); T3 = q[I]; I = I if np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0])[:, 1].sum() > 0 else I[:, ::-1]; m.mesh(q, I, "#ffd9a0", False)
    return mf.concat(m.paint), mf.concat(m.bulb)


if __name__ == "__main__":
    a, b = build(); print("mare: %d + %d triangles" % (a.nt, b.nt), np.round(a.P.min(0), 1), np.round(a.P.max(0), 1))
