"""foekit_mesh: hard-surface pieces. Every maker returns a closed Mesh with shared vertices (no split normals: the game's ink hull would tear).

    lines: polylines where the painter draws edge ink.   st: per vertex (meters along, turns around) for stripes and threads.
Curved things bevel themselves: give boxes a bevel, lathes round profiles."""
import numpy as np
from foekit_sdf import rot, look, spline

A = lambda *v: np.array(v, float)                                                                                                  # noqa: E731


def fnormals(V, F): return np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])


def vnormals(V, F):
    """Area and angle weighted: flat faces stay flat, bevels carry the turn."""
    n = fnormals(V, F); N = np.zeros_like(V)
    for i in range(3):
        a, b = V[F[:, (i + 1) % 3]] - V[F[:, i]], V[F[:, (i + 2) % 3]] - V[F[:, i]]; w = np.arccos(np.clip((a * b).sum(1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-15), -1, 1)); np.add.at(N, F[:, i], n * w[:, None])
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20)


class Mesh:
    def __init__(self, V, F, st=None, lines=(), zone=None, N=None): self.V, self.F, self.lines = np.asarray(V, float), np.asarray(F, np.int64).reshape(-1, 3), [np.asarray(q, float) for q in lines]; self.st = np.zeros((len(self.V), 2)) if st is None else np.asarray(st, float); self.zone = zone; self.N = N; self.rep = 1

    def at(self, pos=(0, 0, 0), deg=None, R=None, scale=1.):
        """Copy: scaled, turned, moved."""
        M = rot(deg) if deg is not None else np.eye(3) if R is None else np.asarray(R, float); s = np.broadcast_to(np.asarray(scale, float), 3); f = lambda q: (q * s) @ M.T + np.asarray(pos, float); F = self.F if np.prod(s) > 0 else self.F[:, ::-1]                # noqa: E731
        m = Mesh(f(self.V), F, self.st, [f(q) for q in self.lines], self.zone); m.rep = self.rep; return m

    def flip(self): return self.at(scale=(-1, 1, 1))

    def warp(self, f): m = Mesh(f(self.V), self.F, self.st, [f(q) for q in self.lines], self.zone); m.rep = self.rep; return m                               # f(points) -> points

    def zoned(self, name): self.zone = [name] * len(self.F); return self                                                            # one piece in its own paint zone

    @property
    def tris(self): return len(self.F)


def merge(*ms):
    ms = [m for q in ms for m in (q if isinstance(q, (list, tuple)) else [q])]; o = np.cumsum([0] + [len(m.V) for m in ms]); z = None
    if any(m.zone is not None for m in ms): z = sum([list(m.zone) if m.zone is not None else [None] * len(m.F) for m in ms], [])
    return Mesh(np.concatenate([m.V for m in ms]), np.concatenate([m.F + k for m, k in zip(ms, o)]), np.concatenate([m.st for m in ms]), sum([m.lines for m in ms], []), z)


def same(ms):
    """Pieces of identical build (teeth, links, spokes) that share one painted piece: saves texels."""
    assert len({(len(m.V), len(m.F)) for m in ms}) == 1, 'pieces differ'; m = merge(ms); m.rep = len(ms); return m


def solid(m):
    """Turns the faces so that they look outward."""
    a, b, c = (m.V[m.F[:, i]] - m.V.mean(0) for i in range(3))
    if np.einsum('ij,ij->i', np.cross(a, b), c).sum() < 0: m.F = m.F[:, ::-1]
    return m


def rounded(size, bevel=.01, deg=None, at=(0, 0, 0), taper=1., lines=True):
    """Beveled box, full sizes; taper scales the top. 44 triangles."""
    h = np.broadcast_to(size, 3) / 2.; b = min(bevel, h.min() * .95); V = []; ids = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for ax in range(3): c = np.array([sx, sy, sz]) * (h - b * (np.arange(3) != ax)); ids[sx, sy, sz, ax] = len(V); V.append(c)
    F = []; q4 = lambda a, b, c, d: F.extend([(a, b, c), (a, c, d)]); g = lambda ax, u, v, s, su, sv: ids[tuple(np.eye(3, dtype=int)[ax] * s + np.eye(3, dtype=int)[u] * su + np.eye(3, dtype=int)[v] * sv)]     # noqa: E731
    del g
    for ax in range(3):
        u, v = [(1, 2), (2, 0), (0, 1)][ax]
        for s in (-1, 1):
            k = lambda su, sv, a=ax: ids[tuple(s if i == ax else su if i == u else sv for i in range(3)) + (a,)]                    # noqa: E731,B023
            c = [k(-1, -1), k(1, -1), k(1, 1), k(-1, 1)]; q4(*(c if s > 0 else c[::-1]))
        for su in (-1, 1):                                                                                                       # bevel strips along ax between faces u and v
            for sv in (-1, 1): m = lambda s, a: ids[tuple(s if i == ax else su if i == u else sv for i in range(3)) + (a,)]; c = [m(-1, u), m(1, u), m(1, v), m(-1, v)]; q4(*(c if su * sv < 0 else c[::-1]))     # noqa: E731,B023
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): c = [ids[sx, sy, sz, i] for i in range(3)]; F.append(c if sx * sy * sz > 0 else c[::-1])
    V = np.array(V); L = []
    if lines:
        e = h - b * .3
        for ax in range(3):
            for su in (-1, 1):
                for sv in (-1, 1): p = np.zeros((2, 3)); p[:, ax] = -e[ax], e[ax]; p[:, (ax + 1) % 3] = su * e[(ax + 1) % 3]; p[:, (ax + 2) % 3] = sv * e[(ax + 2) % 3]; L.append(p)
    m = Mesh(V, F, V[:, :2] * 1., L)
    if taper != 1: m = m.warp(lambda q: q * np.stack([1 + (taper - 1) * (q[:, 1] / (2 * h[1]) + .5), np.ones(len(q)), 1 + (taper - 1) * (q[:, 1] / (2 * h[1]) + .5)], 1))
    return m.at(at, deg)


def _frames(p, up, closed=False):
    t = np.gradient(p, axis=0) if not closed else np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-12); u = np.asarray(up, float); u = u - t[0] * (u @ t[0])
    if np.linalg.norm(u) < 1e-3: u = np.array([1., 0, 0]) if abs(t[0][0]) < .9 else np.array([0, 0, 1.]); u = u - t[0] * (u @ t[0])
    U = [u / np.linalg.norm(u)]
    for i in range(1, len(p)): u = U[-1] - t[i] * (U[-1] @ t[i]); U.append(u / np.linalg.norm(u))
    U = np.array(U)
    if closed:                                                                                                                   # take the leftover twist out
        u = U[-1] - t[0] * (U[-1] @ t[0]); u /= np.linalg.norm(u); a = np.arctan2(np.cross(U[0], u) @ t[0], U[0] @ u); k = -a * np.arange(len(p)) / len(p); W = np.cross(t, U); U = U * np.cos(k)[:, None] + W * np.sin(k)[:, None]
    return t, U, np.cross(t, U)


def pipe(pts, r, n=8, rows=None, flat=1., up=(0, 1, 0), closed=False, cap='round', twist=0., smooth=True, shape=None):
    """Tube through pts. r: radius or list along it; flat: side radius / up radius (number or list); cap: 'round', 'flat', None is not allowed;
    shape(angle array) -> radius factor for ridges; rows: rings along the way."""
    p = np.asarray(pts, float); m = rows or max(2, (len(p) - 1) * 4 + 1); q = spline(p, m, closed) if smooth or closed else np.stack([np.interp(np.linspace(0, len(p) - 1, m), range(len(p)), p[:, i]) for i in range(3)], 1); u = np.linspace(0, 1, m)
    rr = np.interp(u, np.linspace(0, 1, np.size(r)), np.ravel(r)); ff = np.interp(u, np.linspace(0, 1, np.size(flat)), np.ravel(flat)); t, U, W = _frames(q, up, closed); a = np.arange(n) / n * 2 * np.pi; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    V, st, ring = [], [], []

    def add(c, rad, f, k, sv, tw):
        aa = a + tw; g = np.ones(n) if shape is None else np.asarray(shape(aa)); i = len(V) * n; V.append(c + (np.cos(aa) * g)[:, None] * U[k] * rad + (np.sin(aa) * g)[:, None] * W[k] * rad * f); st.append(np.stack([np.full(n, sv), a / (2 * np.pi)], 1)); ring.append(i)
    tw = np.radians(twist) * u; L = []
    if closed:
        for k in range(m): add(q[k], rr[k], ff[k], k, s[k], tw[k])
    else:
        c0, c1 = (.55, .55) if cap == 'round' else (0, 0)
        if cap == 'round': add(q[0] - t[0] * rr[0] * c0 * .8, rr[0] * .62, ff[0], 0, 0, 0)
        else: L.append(None)
        for k in range(m): add(q[k], rr[k], ff[k], k, s[k], tw[k])
        if cap == 'round': add(q[-1] + t[-1] * rr[-1] * c1 * .8, rr[-1] * .62, ff[-1], -1, s[-1], tw[-1])
    R = len(ring); V = np.concatenate(V); st = np.concatenate(st); F = []; j = np.arange(n); jn = (j + 1) % n
    for k in range(R if closed else R - 1): a0, b0 = ring[k], ring[(k + 1) % R]; F += [np.stack([a0 + j, a0 + jn, b0 + jn], 1), np.stack([a0 + j, b0 + jn, b0 + j], 1)]
    if not closed:
        e0 = q[0] - t[0] * (rr[0] * .75 if cap == 'round' else 0); e1 = q[-1] + t[-1] * (rr[-1] * .75 if cap == 'round' else 0); V = np.concatenate([V, [e0, e1]]); st = np.concatenate([st, [[0, 0], [s[-1], 0]]]); z = len(V)
        F += [np.stack([ring[0] + jn, ring[0] + j, np.full(n, z - 2)], 1), np.stack([ring[-1] + j, ring[-1] + jn, np.full(n, z - 1)], 1)]
        if cap != 'round': L = [np.r_[V[i:i + n], V[i:i + 1]] for i in (ring[0], ring[-1])]
    return solid(Mesh(V, np.concatenate(F), st, [x for x in L if x is not None]))


def wire(pts, r, n=5, rows=None, closed=False, smooth=True, cap='flat'): return pipe(pts, r, n, rows, closed=closed, smooth=smooth, cap=cap)
def ring(c, R, r, n=20, k=7, deg=(0, 0, 0), sq=1.): a = np.arange(n) / n * 2 * np.pi; return pipe(np.stack([np.cos(a) * R, 0 * a, np.sin(a) * R], 1), r, k, n, 1 / sq if sq != 1 else 1., (0, 1, 0), closed=True).at(c, deg)     # around local Y


def turned(prof, n=16, at=(0, 0, 0), deg=None, R=None, axis=None, edge=28, zones=None, shape=None, scale=1.):
    """Lathe: (radius, y) points from bottom to top (radius 0 closes the ends). edge: profile corners sharper than this get an ink ring.
    zones: a zone name per profile segment. shape(angles, y) -> radius factor (flutes, dents)."""
    p = np.asarray(prof, float); a = np.arange(n) / n * 2 * np.pi; V, st, ids, L = [], [], [], []; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; k = 0
    for i, (r, y) in enumerate(p):
        if r < 1e-6: V.append([[0, y, 0]]); st.append([[s[i], 0]]); ids.append(np.full(n, k)); k += 1; continue
        f = np.ones(n) if shape is None else np.asarray(shape(a, y)); q = np.stack([np.cos(a) * r * f, np.full(n, y), np.sin(a) * r * f], 1); V.append(q); st.append(np.stack([np.full(n, s[i]), a / 2 / np.pi], 1)); ids.append(np.arange(k, k + n)); k += n
        if 0 < i < len(p) - 1:
            d0, d1 = p[i] - p[i - 1], p[i + 1] - p[i]; c = d0 @ d1 / max(np.linalg.norm(d0) * np.linalg.norm(d1), 1e-12)
            if c < np.cos(np.radians(edge)): L.append(np.r_[q, q[:1]])
    F, Z = [], []; j = np.arange(n); jn = (j + 1) % n
    for i in range(len(p) - 1):
        a0, b0 = ids[i], ids[i + 1]; f = []
        if p[i, 0] >= 1e-6: f.append(np.stack([a0[j], a0[jn], b0[jn]], 1))
        if p[i + 1, 0] >= 1e-6: f.append(np.stack([a0[j], b0[jn], b0[j]], 1))
        for q in f: F.append(q); Z += [zones[i] if zones else None] * n
    m = Mesh(np.concatenate(V), np.concatenate(F), np.concatenate(st), L, Z if zones else None); m = solid(m); return m.at(at, deg, look(axis) if axis is not None else R, scale)


def ears(Q):
    """Triangles of a simple outline (counterclockwise or not)."""
    Q = np.asarray(Q, float)[:, :2]; n = len(Q); ar = .5 * np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1]); I = list(range(n)) if ar > 0 else list(range(n))[::-1]; T = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])        # noqa: E731
    while len(I) > 3:
        best = None
        for k in range(len(I)):
            i, j, l = I[k - 1], I[k], I[(k + 1) % len(I)]; a, b, c = Q[i], Q[j], Q[l]; w = cr(a, b, c)
            if w <= 1e-14: continue
            if any(cr(a, b, Q[m]) >= 0 and cr(b, c, Q[m]) >= 0 and cr(c, a, Q[m]) >= 0 for m in I if m not in (i, j, l)): continue
            e = w / (max(((a - b) ** 2).sum(), ((b - c) ** 2).sum(), ((a - c) ** 2).sum()) + 1e-18)
            if best is None or e > best[0]: best = e, k, (i, j, l)
        if best is None: break
        T.append(best[2]); I.pop(best[1])
    if len(I) == 3: T.append(tuple(I))
    return np.array(T)


def plate(outline, thick, bevel=.004, at=(0, 0, 0), deg=None, R=None, dome=0., rings=1):
    """A flat outline (x, y) with thickness along Z and beveled rims; dome lifts the middle of the front (+Z)."""
    Q = np.asarray(outline, float); ar = np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1]); Q = Q if ar > 0 else Q[::-1]; n = len(Q); d = np.roll(Q, -1, 0) - np.roll(Q, 1, 0); nr = np.stack([d[:, 1], -d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-12); I = Q - nr * bevel; h = thick / 2; b = min(bevel, h * .9); T = ears(I); c = I.mean(0)
    lay = [np.c_[I, np.full(n, -h)], np.c_[Q, np.full(n, -h + b)], np.c_[Q, np.full(n, h - b)], np.c_[I, np.full(n, h)]]
    if dome:                                                                                                                     # inner rings toward the middle, lifted
        for k in range(1, rings + 2): f = 1 - k / (rings + 1.8); lay.append(np.c_[c + (I - c) * f, np.full(n, h + dome * (1 - f * f))])
    V = np.concatenate(lay); F = [T[:, ::-1], T + (len(lay) - 1) * n]; j = np.arange(n); jn = (j + 1) % n
    for k in range(len(lay) - 1): F += [np.stack([k * n + j, k * n + jn, (k + 1) * n + jn], 1), np.stack([k * n + j, (k + 1) * n + jn, (k + 1) * n + j], 1)]
    C = lambda q: np.r_[q, q[:1]]; return solid(Mesh(V, np.concatenate(F), V[:, :2], [C((lay[2] + lay[3]) / 2), C((lay[0] + lay[1]) / 2)])).at(at, deg, R)                                              # noqa: E731


def sheet(f, nu, nv, thick=.01, close_u=False, lines=True, zones=None):
    """A cloth or tin sheet f(u, v) -> points (u, v in 0..1 arrays) with real thickness: a closed shell. zones = (front, back) paint zones;
    the front is where cross(along u, along v) points; swap the names if the wrong side shows."""
    u, v = np.meshgrid(np.linspace(0, 1, nu + 1)[:nu + (0 if close_u else 1)], np.linspace(0, 1, nv + 1), indexing='ij'); P = np.asarray(f(u.ravel(), v.ravel()), float); m, k = u.shape; g = np.arange(m * k).reshape(m, k); F = []; mm = m if close_u else m - 1
    i, j = np.meshgrid(np.arange(mm), np.arange(k - 1), indexing='ij'); a, b, c, d = g[i, j].ravel(), g[(i + 1) % m, j].ravel(), g[(i + 1) % m, j + 1].ravel(), g[i, j + 1].ravel(); T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); N = vnormals(P, T); n = len(P); V = np.concatenate([P + N * thick / 2, P - N * thick / 2]); F = [T, T[:, ::-1] + n]
    def rim(e): F.append(np.concatenate([np.stack([e[1:], e[:-1], e[:-1] + n], 1), np.stack([e[1:], e[:-1] + n, e[1:] + n], 1)]))                                                                     # noqa: E306,E704
    L = []; w = lambda e: np.r_[e, e[:1]] if close_u else e                                                                      # noqa: E731
    e0, e1 = w(g[:, 0]), w(g[:, -1]); rim(e0); rim(e1[::-1]); L += [P[e0], P[e1]]
    if not close_u: rim(g[0][::-1]); rim(g[-1]); L += [P[g[0]], P[g[-1]]]
    F = np.concatenate(F); ln = np.linalg.norm(np.diff(P.reshape(m, k, 3), axis=1), axis=2).mean(); st = np.stack([v.ravel() * ln * (k - 1), u.ravel()], 1); z = [zones[0]] * len(T) + [zones[1]] * len(T) + [zones[0]] * (len(F) - 2 * len(T)) if zones else None; return Mesh(V, F, np.r_[st, st], L if lines else [], z)


def horn(base, tip, r, bend=(0, 0, 0), n=6, rows=4, flat=1., power=.8, up=(0, 1, 0)):
    """Tooth, claw, spike or horn: a tapering bent cone, bend = offset of its middle."""
    a, b = np.asarray(base, float), np.asarray(tip, float); t = np.linspace(0, 1, rows); q = a + (b - a) * t[:, None] + np.asarray(bend, float) * (4 * t * (1 - t))[:, None]; tt, U, W = _frames(q, up); rr = r * (1 - t) ** power; an = np.arange(n) / n * 2 * np.pi; V = [q[0:1]]; F = []
    for i in range(rows - 1): V.append(q[i] + (np.cos(an)[:, None] * U[i] + np.sin(an)[:, None] * W[i] * flat) * rr[i])
    V = np.concatenate(V + [q[-1:]]); j = np.arange(n); jn = (j + 1) % n; F = [np.stack([1 + jn, 1 + j, 0 * j], 1)]
    for i in range(rows - 2): a0, b0 = 1 + i * n, 1 + (i + 1) * n; F += [np.stack([a0 + j, a0 + jn, b0 + jn], 1), np.stack([a0 + j, b0 + jn, b0 + j], 1)]
    a0 = 1 + (rows - 2) * n; F.append(np.stack([a0 + j, a0 + jn, np.full(n, len(V) - 1)], 1)); return solid(Mesh(V, np.concatenate(F), np.zeros((len(V), 2))))


def globe(c, r, n=12, m=8, deg=(0, 0, 0), R=None):
    """Ellipsoid ball, poles on local Z (so an iris in front is evenly divided)."""
    t = np.linspace(0, np.pi, m + 1); p = np.stack([np.sin(t), -np.cos(t)], 1); p[[0, -1], 0] = 0; return turned(p, n, edge=99).at((0, 0, 0), (90, 0, 0)).at((0, 0, 0), scale=np.broadcast_to(r, 3)).at(c, deg if R is None else None, R)


def cupola(r, a0=0., a1=100., n=12, m=5, thick=.01):
    """Part of a hollow ball around +Z from angle a0 to a1 (degrees from the pole): eyelids, helmets, domes."""
    a0, a1 = np.radians(a0), np.radians(a1); o = np.linspace(a0, a1, m + 1); p = [(np.sin(a) * r, np.cos(a) * r) for a in o] + [(np.sin(a) * (r - thick), np.cos(a) * (r - thick)) for a in np.linspace(a1, a0, max(2, m // 2) + 1)]
    if a0 > 1e-6: p = p + p[:1]
    p = np.array(p)[::-1]; return turned(p, n, edge=60).at(deg=(90, 0, 0))


def spring(a, b, R, r, turns=5, n=5, rows=None):
    """Coil from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float); M = look(b - a); L = np.linalg.norm(b - a); t = np.linspace(0, 1, rows or int(turns * 10) + 1); w = t * turns * 2 * np.pi; q = np.stack([np.cos(w) * R, t * L, np.sin(w) * R], 1) @ M.T + a; return pipe(q, r, n, len(q), smooth=False)


def links(pts, size, r, n=5, k=8):
    """Chain along pts: ring links standing crosswise. size = link length."""
    q = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; m = max(1, int(round(s[-1] / (size * .72)))); out = []
    for i in range(m):
        w = lambda t: np.array([np.interp(t, s, q[:, j]) for j in range(3)]); a, b = w(s[-1] * i / m), w(s[-1] * (i + 1) / m); M = look(b - a) @ rot((0, 90 * (i % 2), 0)); t = np.arange(k) / k * 2 * np.pi; out.append(pipe(np.stack([np.cos(t) * size * .30, np.sin(t) * size * .5, 0 * t], 1), r, n, k, closed=True).at((a + b) / 2, R=M))                    # noqa: E731
    return same(out)


def teeth(path, n, size, out=(0, -1, 0), r=None, seed=0, jitter=.25, sharp=True, k=5, flat=.6, gap=.06, skip=(), shrink=.35, lean=(0, 0, 0)):
    """A row of teeth along a line. size = length (or list along it), out = direction they point (one vector or one per path point)."""
    q = spline(path, 60); rng = np.random.default_rng(seed); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; o = np.asarray(out, float); o = np.broadcast_to(o, (len(path), 3)) if o.ndim == 1 else o; o = np.stack([np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(o)), o[:, i]) for i in range(3)], 1); ms = []
    for i in range(n):
        if i in skip: continue
        t = (i + .5) / n; f = lambda A_, t=t: np.array([np.interp(t * s[-1], s, A_[:, j]) for j in range(3)]); c, d = f(q), f(o); d = d / np.linalg.norm(d) + np.asarray(lean, float); L = np.interp(t, np.linspace(0, 1, np.size(size)), np.ravel(size)) * (1 + jitter * rng.uniform(-1, 1)) * (1 - shrink * abs(2 * t - 1) ** 2); w = (r or s[-1] / n / 2 * (1 - gap)); al = f(np.gradient(q, axis=0))   # noqa: E731
        if sharp: ms.append(horn(c - d * w * .4, c + d * L, w, al / np.linalg.norm(al) * w * rng.uniform(-.25, .25), k + 1, 4, flat, .75, up=al))
        else: ms.append(pipe([c - d * w * .5, c + d * L], [w * .95, w * .8], k, 2, flat, up=al, cap='flat'))
    return same(ms)
