"""foekit_sdf: signed distance shapes, compiled. A Sculpt is a list of shapes that are joined, cut, dented and grooved in order.

    s = Sculpt(res=.008)
    s.add(ell((0, .3, 0), (.1, .12, .1)), k=.03, zone='wool', bone='head')      smooth union, k = blend width in meters
    s.cut(box((0, .3, .1), (.1, .02, .1)), k=.01, zone='mouth')                 smooth subtraction
    s.groove(plane, depth=.004, width=.004)                                     a seam where the shape's surface meets the body
    s.disp(lambda P: .003 * np.sin(P[:, 1] * 90))                               fine folds, meters outward

Angles are degrees (pitch, yaw, roll) as in Unity. Everything is meters, x right, y up, z forward."""
import os
os.environ.setdefault('NUMBA_NUM_THREADS', '4')
import numpy as np
from numba import njit, prange

ELL, BOX, CONE, TORUS, TUBE, CYL, LATHE, EXTR, PLANE = range(9)
ADD, CUT, AND, GROOVE, WELT = range(5)


def rot(deg):
    """3x3 matrix of Unity Euler angles (pitch x, yaw y, roll z), applied z, then x, then y."""
    x, y, z = np.radians(np.asarray(deg, float)); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Y @ X @ Z


def about(axis, deg):
    """3x3 matrix: turn by deg round any axis."""
    a = np.asarray(axis, float); a = a / np.linalg.norm(a); t = np.radians(deg); X = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(t) * X + (1 - np.cos(t)) * X @ X


def look(axis, up=(0, 0, 1)):
    """Matrix whose local +Y points along axis (the way tubes, cones and lathes stand)."""
    y = np.asarray(axis, float); y = y / np.linalg.norm(y); u = np.asarray(up, float); u = u if abs(u @ y) < .97 * np.linalg.norm(u) else np.array([1., 0, 0]) if abs(y[0]) < .9 else np.array([0, 1., 0])
    x = np.cross(y, u); x /= np.linalg.norm(x); return np.stack([x, y, np.cross(x, y)], 1)


def spline(pts, n=24, closed=False):
    """Catmull-Rom through points of any dimension, n samples in total, evenly spaced along the way."""
    p = np.asarray(pts, float)
    if len(p) == 2 and not closed: return p[0] + np.linspace(0, 1, n)[:, None] * (p[1] - p[0])
    q = np.concatenate([p[-1:], p, p[:2]]) if closed else np.concatenate([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]]); m = len(q) - 3; t = np.linspace(0, 1, 16, endpoint=False)[:, None]; out = []
    for i in range(m):
        a, b, c, d = q[i:i + 4]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.concatenate(out + [q[-2:-1]]); k = min(3, out.shape[1]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out[:, :k], axis=0), axis=1))]; w = np.linspace(0, s[-1], n + 1)[:-1] if closed else np.linspace(0, s[-1], n)
    return np.stack([np.interp(w, s, out[:, j]) for j in range(out.shape[1])], 1)


# ------------------------------------------------------------------------------------------------ shapes: (type, params, pool points, R, t)
class Shape:
    def __init__(self, kind, par, pool=None, R=None, t=(0, 0, 0)): self.kind, self.par, self.pool, self.R, self.t = kind, np.asarray(par, float), pool, np.eye(3) if R is None else np.asarray(R, float), np.asarray(t, float)

    def at(self, pos=(0, 0, 0), deg=None, R=None):
        """The same shape turned by deg (or R) and moved by pos."""
        M = rot(deg) if deg is not None else np.eye(3) if R is None else np.asarray(R, float); return Shape(self.kind, self.par, self.pool, M @ self.R, M @ self.t + np.asarray(pos, float))

    def flip(self):
        """Mirrored at x = 0."""
        S = np.diag([-1., 1, 1]); pool = None if self.pool is None else self.pool.copy(); par = self.par.copy()
        if self.kind in (CONE, TUBE):
            if self.kind == CONE: par[0] *= -1; par[3] *= -1
            else: pool[:, 0] *= -1
        if self.kind == EXTR: pool[:, 0] *= -1; pool = pool[::-1].copy()
        if self.kind == PLANE: par[0] *= -1
        return Shape(self.kind, par, pool, S @ self.R @ S, S @ self.t)


def ell(c, r, deg=(0, 0, 0)): return Shape(ELL, np.broadcast_to(r, 3), None, rot(deg), c)
def box(c, half, r=.0, deg=(0, 0, 0)): return Shape(BOX, [*np.broadcast_to(half, 3), r], None, rot(deg), c)                     # half sizes, corner radius
def cone(a, b, ra, rb): return Shape(CONE, [*a, *b, ra, rb])                                                                       # tapered capsule from a to b
def ball(c, r): return ell(c, (r, r, r))
def torus(c, R, r, deg=(0, 0, 0), sq=1.): return Shape(TORUS, [R, r, sq], None, rot(deg), c)                                       # ring around local Y; sq > 1 flattens it


def tube(pts, r, n=20, closed=False):
    """A bent tube through pts; r = radius or radii along it."""
    p = np.asarray(pts, float); rr = np.broadcast_to(np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, np.size(r)), np.ravel(r)), len(p)); q = spline(np.c_[p, rr], n, closed); return Shape(TUBE, [0], np.r_[q, q[:1]] if closed else q)


def cyl(c, r, h, round_=.0, deg=(0, 0, 0), r2=None): return Shape(CYL, [r, r if r2 is None else r2, h / 2, round_], None, rot(deg), c)  # standing on its middle, r at the bottom, r2 on top, height h
def lathe(c, prof, round_=.0, deg=(0, 0, 0)): return Shape(LATHE, [round_], np.asarray(prof, float), rot(deg), c)                  # closed outline of (radius, y) points turned around Y
def extrude(c, outline, half, round_=.0, deg=(0, 0, 0)): return Shape(EXTR, [half, round_], np.asarray(outline, float), rot(deg), c)  # (x, y) outline, thickness 2 half along Z
def plane(n, d): n = np.asarray(n, float); n = n / np.linalg.norm(n); return Shape(PLANE, [*n, d])                               # everything with n.p < d


@njit(cache=True, fastmath=True)
def _poly(px, py, Q, i0, i1):
    d = 1e18; s = 1.; j = i1 - 1
    for i in range(i0, i1):
        ex, ey = Q[j, 0] - Q[i, 0], Q[j, 1] - Q[i, 1]; wx, wy = px - Q[i, 0], py - Q[i, 1]; h = min(1., max(0., (wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-18))); bx, by = wx - ex * h, wy - ey * h; d = min(d, bx * bx + by * by)
        c1 = py >= Q[i, 1]; c2 = py < Q[j, 1]; c3 = ex * wy > ey * wx
        if (c1 and c2 and c3) or (not c1 and not c2 and not c3): s = -s
        j = i
    return s * np.sqrt(d)


@njit(cache=True, fastmath=True)
def _prim(kind, A, Q, i0, i1, x, y, z):
    if kind == ELL:
        a, b, c = x / A[0], y / A[1], z / A[2]; k0 = np.sqrt(a * a + b * b + c * c); a /= A[0]; b /= A[1]; c /= A[2]; k1 = np.sqrt(a * a + b * b + c * c)
        return k0 * (k0 - 1.) / k1 if k1 > 1e-9 else -min(A[0], min(A[1], A[2]))
    if kind == BOX:
        r = A[3]; a, b, c = abs(x) - A[0] + r, abs(y) - A[1] + r, abs(z) - A[2] + r; m = max(a, max(b, c)); a, b, c = max(a, 0.), max(b, 0.), max(c, 0.); return np.sqrt(a * a + b * b + c * c) + min(m, 0.) - r
    if kind == CONE:
        bx, by, bz = A[3] - A[0], A[4] - A[1], A[5] - A[2]; px, py, pz = x - A[0], y - A[1], z - A[2]; l2 = bx * bx + by * by + bz * bz + 1e-18; r1, r2 = A[6], A[7]
        # the nearest inner ball sits a little toward the thick end, so that the side is a true cone tangent to both balls
        il = 1. / np.sqrt(l2); ds = min(.94, max(-.94, (r1 - r2) * il)); g = (px * bx + py * by + pz * bz) / l2; qx, qy, qz = px - bx * g, py - by * g, pz - bz * g; h = min(1., max(0., g - np.sqrt(qx * qx + qy * qy + qz * qz) * ds / np.sqrt(1 - ds * ds) * il))
        qx, qy, qz = px - bx * h, py - by * h, pz - bz * h; return np.sqrt(qx * qx + qy * qy + qz * qz) - (r1 + (r2 - r1) * h)
    if kind == TORUS:
        q = np.sqrt(x * x + z * z) - A[0]; yy = y * A[2]; return (np.sqrt(q * q + yy * yy) - A[1]) / max(1., A[2])
    if kind == TUBE:
        best = 1e18
        for i in range(i0, i1 - 1):
            bx, by, bz = Q[i + 1, 0] - Q[i, 0], Q[i + 1, 1] - Q[i, 1], Q[i + 1, 2] - Q[i, 2]; px, py, pz = x - Q[i, 0], y - Q[i, 1], z - Q[i, 2]; h = min(1., max(0., (px * bx + py * by + pz * bz) / (bx * bx + by * by + bz * bz + 1e-18)))
            px -= bx * h; py -= by * h; pz -= bz * h; best = min(best, np.sqrt(px * px + py * py + pz * pz) - (Q[i, 3] + (Q[i + 1, 3] - Q[i, 3]) * h))
        return best
    if kind == CYL:
        q = np.sqrt(x * x + z * z); r = A[3]; hh = A[2]; t = min(1., max(0., (y + hh) / (2 * hh))); a = (q - (A[0] + (A[1] - A[0]) * t)); sl = (A[1] - A[0]) / (2 * hh); a = a / np.sqrt(1 + sl * sl) + r; b = abs(y) - hh + r; m = max(a, b); a, b = max(a, 0.), max(b, 0.); return np.sqrt(a * a + b * b) + min(m, 0.) - r
    if kind == LATHE: return _poly(np.sqrt(x * x + z * z), y, Q, i0, i1) - A[0]
    if kind == EXTR:
        r = A[1]; a = _poly(x, y, Q, i0, i1) + r; b = abs(z) - A[0] + r; m = max(a, b); a, b = max(a, 0.), max(b, 0.); return np.sqrt(a * a + b * b) + min(m, 0.) - r
    return x * A[0] + y * A[1] + z * A[2] - A[3]


@njit(cache=True, fastmath=True)
def _smin(a, b, k):
    if k <= 0: return min(a, b)
    h = max(k - abs(a - b), 0.) / k; return min(a, b) - h * h * k * .25


@njit(parallel=True, cache=True, fastmath=True)
def _eval(P, kind, op, K, A, R, T, I, Q, out, lab):
    n = len(kind)
    for i in prange(len(P)):
        d = 1e9; l = 0
        for j in range(n):
            x, y, z = P[i, 0] - T[j, 0], P[i, 1] - T[j, 1], P[i, 2] - T[j, 2]; M = R[j]
            e = _prim(kind[j], A[j], Q, I[j, 0], I[j, 1], M[0, 0] * x + M[1, 0] * y + M[2, 0] * z, M[0, 1] * x + M[1, 1] * y + M[2, 1] * z, M[0, 2] * x + M[1, 2] * y + M[2, 2] * z); o = op[j]; k = K[j, 0]
            if o == ADD:
                if e < d: l = j
                d = _smin(d, e, k)
            elif o == CUT:
                if -e > d: l = j
                d = -_smin(-d, e, k)
            elif o == AND:
                if e > d: l = j
                d = -_smin(-d, -e, k)
            elif o == GROOVE:                                                # K = (rounding, depth, half width): a round-bottomed channel
                w = K[j, 2]; a = abs(e) / w
                if a < 1.: d += K[j, 1] * (1 - a * a) ** 2 * max(0., 1 - abs(d) / (4 * K[j, 1] + 1e-9))
            else:
                w = K[j, 2]; a = abs(e) / w
                if a < 1.: d -= K[j, 1] * (1 - a * a) ** 2 * max(0., 1 - abs(d) / (4 * K[j, 1] + 1e-9))
        out[i] = d; lab[i] = l


@njit(parallel=True, cache=True, fastmath=True)
def _eval_each(P, kind, A, R, T, I, Q, out):
    for i in prange(len(P)):
        for j in range(len(kind)):
            x, y, z = P[i, 0] - T[j, 0], P[i, 1] - T[j, 1], P[i, 2] - T[j, 2]; M = R[j]
            out[i, j] = _prim(kind[j], A[j], Q, I[j, 0], I[j, 1], M[0, 0] * x + M[1, 0] * y + M[2, 0] * z, M[0, 1] * x + M[1, 1] * y + M[2, 1] * z, M[0, 2] * x + M[1, 2] * y + M[2, 2] * z)


class Sculpt:
    """An ordered list of shapes. zone = paint name of the surface a shape makes, bone = what it hangs on."""
    def __init__(self, res=.01, zone='skin', bone='root'): self.ops, self.res, self.zone, self.bone, self.disps, self._c = [], res, zone, bone, [], None

    def _op(self, op, sh, k, zone, bone, a=0., b=0.):
        for s in (sh if isinstance(sh, (list, tuple)) else [sh]): self.ops.append((op, s, (k, a, b), zone or self.zone, bone or self.bone))
        self._c = None; return self

    def add(self, sh, k=0., zone=None, bone=None): return self._op(ADD, sh, k, zone, bone)
    def cut(self, sh, k=0., zone=None, bone=None): return self._op(CUT, sh, k, zone, bone)
    def keep(self, sh, k=0., zone=None, bone=None): return self._op(AND, sh, k, zone, bone)                                        # intersection
    def groove(self, sh, depth=.005, width=.006): return self._op(GROOVE, sh, 0, '-', '-', depth, width)                              # width = half width
    def welt(self, sh, height=.005, width=.006): return self._op(WELT, sh, 0, '-', '-', height, width)                                # a raised seam
    def disp(self, f): self.disps.append(f); return self                                                                               # f(P) -> meters outward

    def pair(self, sh, k=0., zone=None, bone=None, op=ADD):
        """The shape and its mirror; bone 'armL' becomes 'armR' on the other side. Build the left side (x < 0)."""
        self._op(op, sh, k, zone, bone); self._op(op, sh.flip(), k, zone, bone[:-1] + 'R' if bone and bone.endswith('L') else bone); return self

    def _comp(self):
        if self._c is None:
            n = len(self.ops); A = np.zeros((n, 8)); K = np.zeros((n, 3)); R = np.zeros((n, 3, 3)); T = np.zeros((n, 3)); I = np.zeros((n, 2), np.int64); pool = [np.zeros((1, 4))]; m = 1; kind = np.zeros(n, np.int64); op = np.zeros(n, np.int64)
            for i, (o, s, k, z, b) in enumerate(self.ops):
                kind[i], op[i], K[i], R[i], T[i] = s.kind, o, k, s.R, s.t; A[i, :len(s.par)] = s.par
                if s.pool is not None: q = np.zeros((len(s.pool), 4)); q[:, :s.pool.shape[1]] = s.pool; pool.append(q); I[i] = m, m + len(q); m += len(q)
            self._c = kind, op, K, A, R, T, I, np.concatenate(pool)
        return self._c

    def __call__(self, P, labels=False):
        P = np.ascontiguousarray(P, np.float64); d = np.empty(len(P)); l = np.empty(len(P), np.int64); _eval(P, *self._comp(), d, l)
        for f in self.disps: d = d - f(P)
        return (d, l) if labels else d

    def each(self, P):
        """Distance to every shape alone (points x shapes)."""
        kind, op, K, A, R, T, I, Q = self._comp(); out = np.empty((len(P), len(kind))); _eval_each(np.ascontiguousarray(P, np.float64), kind, A, R, T, I, Q, out); return out

    def grad(self, P, h=None):
        h = h or self.res * .35; e = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], float); g = sum(k * self(P + h * k)[:, None] for k in e) / (4 * h); return g

    def snap(self, P, steps=2, limit=None):
        """Points moved onto the surface."""
        P = np.array(P, float); lim = limit or self.res * 1.5; Q = P.copy()
        for _ in range(steps):
            g = self.grad(Q); d = self(Q); Q -= g * (d / np.maximum((g * g).sum(1), .05))[:, None]
        m = Q - P; l = np.linalg.norm(m, axis=1, keepdims=True); return P + m * np.minimum(1, lim / np.maximum(l, 1e-12))

    def ray(self, start, direction, deep=0.):
        """Where a line from outside meets the surface: (point, normal). deep = meters to sink in. For placing eyes, teeth, buttons."""
        d = np.asarray(direction, float); d = d / np.linalg.norm(d); p = np.asarray(start, float).copy()
        for _ in range(200):
            e = float(self(p[None])[0]); p = p + d * e * .7
            if e < 1e-4: break
        n = self.grad(p[None], self.res)[0]; n /= np.linalg.norm(n); return p - n * deep, n

    def zones(self, P):
        """Zone name index of the surface at P: (index array, names)."""
        names = sorted({o[3] for o in self.ops if o[3] != '-'}); t = np.array([names.index(o[3]) if o[3] != '-' else 0 for o in self.ops]); return t[self(P, True)[1]], names

    def bounds(self):
        lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for o, s, *_ in self.ops:
            if o != ADD: continue
            A = s.par
            if s.kind == ELL: c, r = np.zeros(3), A[:3]
            elif s.kind == BOX: c, r = np.zeros(3), A[:3]
            elif s.kind == CONE: q = np.stack([A[:3] - A[6], A[:3] + A[6], A[3:6] - A[7], A[3:6] + A[7]]); c, r = (q.min(0) + q.max(0)) / 2, np.ptp(q, axis=0) / 2
            elif s.kind == TORUS: c, r = np.zeros(3), np.array([A[0] + A[1], A[1], A[0] + A[1]])
            elif s.kind == TUBE: q = np.concatenate([s.pool[:, :3] - s.pool[:, 3:], s.pool[:, :3] + s.pool[:, 3:]]); c, r = (q.min(0) + q.max(0)) / 2, np.ptp(q, axis=0) / 2
            elif s.kind == CYL: m = max(A[0], A[1]); c, r = np.zeros(3), np.array([m, A[2], m])
            elif s.kind == LATHE: m = s.pool[:, 0].max() + A[0]; y0, y1 = s.pool[:, 1].min() - A[0], s.pool[:, 1].max() + A[0]; c, r = np.array([0, (y0 + y1) / 2, 0]), np.array([m, (y1 - y0) / 2, m])
            elif s.kind == EXTR: a, b = s.pool[:, :2].min(0), s.pool[:, :2].max(0); c, r = np.r_[(a + b) / 2, 0], np.r_[(b - a) / 2, A[0]]
            else: continue
            q = np.array([[i, j, k] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]) * r + c; q = q @ s.R.T + s.t; lo, hi = np.minimum(lo, q.min(0)), np.maximum(hi, q.max(0))
        return lo, hi

    def mesh(self, res=None):
        """Dense closed mesh (vertices, faces with numerically outward normals)."""
        from skimage.measure import marching_cubes
        h = res or self.res; lo, hi = self.bounds(); pad = 4 * h + max([o[2][0] for o in self.ops] + [0]) * .3 + sum(.01 for _ in self.disps); lo, hi = lo - pad, hi + pad; B = 8; nb = np.ceil((hi - lo) / (h * B)).astype(int); n = nb * B + 1
        if np.prod(n.astype(float)) > 6e7: raise ValueError('sculpt grid %s too fine: raise res (%.4f)' % (n, h))
        c = np.stack(np.meshgrid(*[lo[i] + (np.arange(nb[i]) + .5) * h * B for i in range(3)], indexing='ij'), -1).reshape(-1, 3); dc = self(c); near = np.abs(dc) < h * B * 1.35 + .012 * bool(self.disps)
        F = np.repeat(np.repeat(np.repeat(dc.reshape(nb), B, 0), B, 1), B, 2).astype(np.float32); F = np.pad(F, ((0, 1),) * 3, mode='edge'); F = np.where(np.abs(F) < h, np.sign(F) * h, F); ib = np.argwhere(near.reshape(nb))
        g = np.stack(np.meshgrid(*[np.arange(B + 1)] * 3, indexing='ij'), -1).reshape(-1, 3)
        for s in range(0, len(ib), 4000):
            ii = (ib[s:s + 4000, None] * B + g[None]).reshape(-1, 3); F[ii[:, 0], ii[:, 1], ii[:, 2]] = self(lo + ii * h)
        F[0] = F[-1] = np.maximum(F[0], h); F[:, 0] = np.maximum(F[:, 0], h); F[:, -1] = np.maximum(F[:, -1], h); F[:, :, 0] = np.maximum(F[:, :, 0], h); F[:, :, -1] = np.maximum(F[:, :, -1], h); F[0] = np.maximum(F[0], h); F[-1] = np.maximum(F[-1], h)
        V, T, _, _ = marching_cubes(F, 0.); V = V * h + lo; a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
        if (np.einsum('ij,ij->i', np.cross(b - a, c - a), a)).sum() < 0: T = T[:, ::-1]
        return V, T.astype(np.int64)
