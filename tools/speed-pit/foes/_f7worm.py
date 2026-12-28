"""The body of THE EARWORM: a chain of rings that lies along any curve. Used by earworm (neck), earring (one loop) and the prop wormtail.
A pose is a list of points the middle of the body runs through; bones are set on that curve at the distances they have in the bind pose, so nothing stretches."""
from _f7 import *                                                                                                                 # noqa: F401,F403
from foekit_sdf import spline as _sp, look as aim
PINK, PINKS, PINKH = '#ff5cc4', '#8a1490', '#ffe0f6'
PLUM, PLUMS, PLUMH = '#8f36dc', '#33106c', '#e4c4ff'
PEACH = '#ffb48c'


def turn(a, b):
    """Smallest rotation that takes direction a to b."""
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); c = float(a @ b)
    if c < -.9999: return np.diag([1., -1., -1.])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)


class Curve:
    """Smooth line through points with its length; straight on beyond both ends."""
    def __init__(s, pts, n=160): s.q = _sp(np.asarray(pts, float), n); s.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.q, axis=0), axis=1))]; s.L = s.s[-1]; s.t0 = s.q[1] - s.q[0]; s.t0 /= np.linalg.norm(s.t0); s.t1 = s.q[-1] - s.q[-2]; s.t1 /= np.linalg.norm(s.t1)

    def at(s, x): return np.array([np.interp(x, s.s, s.q[:, i]) for i in range(3)]) + (s.t0 * min(0, x) + s.t1 * max(0, x - s.L))
    def tan(s, x, h=.12): d = s.at(x + h) - s.at(x - h); return d / np.linalg.norm(d)


class Chain7:
    """names = bones along the way (first to last), pts = the curve they stand on in the bind pose, d = where along it (meters). anchor = the bone that is nailed to a place on the curve."""
    def __init__(s, f, names, pts, d, parent='root', make=True, anchor=-1):
        s.f, s.names, s.d, s.C, s.anchor = f, list(names), np.asarray(d, float), Curve(pts), anchor; s.P = [s.C.at(x) for x in s.d]; s.T = [s.C.tan(x) for x in s.d]
        s.F = [turn(V3(0, 1, 0), s.T[0])]
        for a, b in zip(s.T[:-1], s.T[1:]): s.F.append(turn(a, b) @ s.F[-1])
        if make: [f.bone(n, parent if i == 0 else names[i - 1], s.P[i]) for i, n in enumerate(names)]

    def weights(s, extra=0.):
        """Soft weights by the way along the curve; for vertices anywhere near it."""
        g = np.linspace(s.d[0] - 1., s.d[-1] + 1., 400); G = np.array([s.C.at(x) for x in g])

        def w(V):
            k = np.argmin(((V[:, None] - G[None]) ** 2).sum(2), 1); u = np.interp(g[k], s.d, np.arange(len(s.d))) + .5; lo = np.clip(np.floor(u).astype(int), 0, len(s.d)); h = u - np.floor(u); h = 3 * h ** 2 - 2 * h ** 3; out = {}
            for i, n in enumerate(s.names): out[n] = np.where(np.clip(lo, 0, len(s.d) - 1) == i, h, 0) + np.where(np.clip(lo - 1, 0, len(s.d) - 1) == i, 1 - h, 0)
            return out
        return w

    def frame(s, x):
        """Bind pose at x meters: place, axes (columns: side, along, front)."""
        i = int(np.argmin(np.abs(s.d - x))); return s.C.at(x), turn(s.T[i], s.C.tan(x)) @ s.F[i]

    def pose(s, p, pts, end=None, shift=0.):
        """Lays the chain on a curve. The anchor bone goes to its end (anchor -1) or its middle (anchor = index: shift = meters off the middle). end = matrix for the last bone."""
        C = Curve(pts); x0 = (C.L if s.anchor == -1 else C.L / 2) + shift; k0 = len(s.d) - 1 if s.anchor == -1 else s.anchor; X = x0 + s.d - s.d[k0]; T = [C.tan(x) for x in X]; F = turn(V3(0, 1, 0), T[0]); sk = p.sk; A0, T0 = p.world(); i0 = sk.parent[sk.i(s.names[0])]; Ap, Tp, hp = A0[i0], T0[i0], sk.head[i0]
        for i, n in enumerate(s.names):
            if i: F = turn(T[i - 1], T[i]) @ F
            M = F @ s.F[i].T if end is None or i < len(s.names) - 1 else np.asarray(end, float); q = C.at(X[i]); j = sk.i(n); p.D[j] = np.linalg.inv(Ap) @ M; p.c[j, 3:6] = np.linalg.inv(Ap) @ (q - Tp) - (sk.head[j] - hp); Ap, Tp, hp = M, q, sk.head[j]
        p._w = None; return p


def rings(f, ch, x0, x1, pitch, R, n=20, zones=('pinkz', 'plumz'), name='ring', off=0, line=1., taper=None, rows=5):
    """Fat rings one behind the other from x0 to x1, pink and plum by turns."""
    m = int(round((x1 - x0) / pitch)); W = ch.weights(); out = []
    for i in range(m):
        a, b = x0 + (x1 - x0) * i / m, x0 + (x1 - x0) * (i + 1) / m; e = (b - a) * .06; xs = np.linspace(a - e, b + e, rows); P = [ch.C.at(x) for x in xs]; r = np.array([.80, .965, 1., .965, .80]) if rows == 5 else np.interp(np.linspace(-1, 1, rows), [-1, -.5, 0, .5, 1], [.80, .965, 1., .965, .80]); r = r * (R if taper is None else np.array([taper(x) for x in xs])); nm = '%s%d' % (name, i); f.add(nm, pipe(P, list(r), n, rows, up=ch.frame((a + b) / 2)[1][:, 2], cap='flat', smooth=False), zones[(i + off) % 2], W, line=line, contact=.5); out.append((nm, a, b))
    return out


def legs(f, ch, at, R, side=1.02, size=1., down=-1., bone='leg', shoe='shoe'):
    """Pairs of short legs in striped socks: bones leg<i>L leg<i>R. down = how far they hang against the way of the body (-1 = toward its start)."""
    done = []
    for i, x in enumerate(at):
        c, F = ch.frame(x); par = ch.names[int(np.argmin(np.abs(ch.d - x)))]
        for q, s in (('L', -1), ('R', 1)):
            A = lambda u, v, w: c + F @ V3(s * u, v * -down, w); a, b, e = A(R * .86, 0, .10), A(R * side + .30 * size, -.10 * size, .26 * size), A(R * side + .34 * size, -.52 * size, .34 * size); bn = '%s%d%s' % (bone, i, q); f.bone(bn, par, a)      # noqa: E731
            f.add(bn, pipe([a, b, (b + e) / 2 + F @ V3(s * .02, 0, 0), e], [.135 * size, .125 * size, .105 * size, .10 * size], 7, 7), 'sock', bn, line=.8, contact=.4); f.add(bn + 's', globe(e + F @ V3(s * .02, down * .05 * size, .10 * size), (.13 * size, .11 * size, .21 * size), 8, 5, R=F), shoe, bn, line=.8, contact=.4); done.append((bn, a, e, F))
    return done


def coats(f):
    N0 = dict(grime=0, scuff=0); f.coat('pinkz', PINK, shade=PINKS, hi=PINKH, dots=.85, solid=.45, grime=.08, scuff=0, shine=.10); f.coat('plumz', PLUM, shade=PLUMS, hi=PLUMH, dots=.85, solid=.40, grime=.08, scuff=0, shine=.10); f.coat('sock', '#fff2e2', shade='#a88ad0', hi='#ffffff', dots=.7, **N0); f.coat('shoe', '#12b8c4', shade='#0a3a88', hi='#c0fff8', shine=.4, **N0)


def socks(t, L, R=1.):
    """Stripes on every sock."""
    for bn, a, e, F in L: q = (t.P - a) @ F; t.fill(t.at(bn) * t.bands(-q[:, 1] * .9 + q[:, 0] * np.sign((e - a) @ F[:, 0]) * .75, .115 * R, .5), '#ff7a1e')


def ear(f, c, n, k=1., bone='ear', zone='pinkz', res=.045, tris=520, up=(0, 1, 0), name=None, mir=True):
    """A big ear at c looking along n, with a green plug in it (bone plug...). Returns the axis matrix (columns: side, along n, up)."""
    n = V3(*n) / np.linalg.norm(n); u = V3(*up) - (V3(*up) @ n) * n; u /= np.linalg.norm(u); r = np.cross(u, n); M = np.stack([r, u, n], 1); at = lambda x, y, z: c + M @ (V3(x, y, z) * k); name = name or bone                                       # noqa: E731
    E = lambda x, y, z, a, b, d, deg=0: ell((0, 0, 0), (a * k, b * k, d * k)).at(at(x, y, z), R=M @ rot((0, 0, deg)))                    # noqa: E731
    S = Sculpt(res=res * k, zone=zone, bone=bone); S.add(E(.05, .16, 0, .60, .66, .19)).add(E(-.10, -.42, 0, .36, .46, .18), .14).add(E(-.16, -.72, .02, .25, .25, .17), .10).cut(E(.02, .12, .20, .42, .50, .20), .05, 'earin').cut(E(-.06, -.20, .19, .24, .36, .17), .06, 'earin').add(E(-.26, .10, .06, .11, .30, .11, 14), .05, 'earin2').add(E(-.42, -.22, .08, .13, .19, .12), .06); f.sculpt(name, S, tris=tris, weights=Soft(.02), dens=1.15, contact=.5)
    return M, at
