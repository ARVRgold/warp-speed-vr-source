"""Printing on what is there: lifts drawn faces of a finished scene (their colliders stay), cuts them along a grid and gives every cell a picture from one
page. Used by the rooms of RELAY (coat_relay4.py) and STARWELL (coat_starwell_rooms.py)."""
import math
import os

import numpy as np

import coat_relay3 as r3
from coatkit_b import mf, rgb

UP = np.array([0, 1.0, 0]); W3 = r3.W3


def tint(c, k=1.0):
    return np.asarray(rgb(c), float) * k


# ================================================================================================= printing on what is there
class Print(object):
    def __init__(self, S, uv, shadows=False):
        """S: a coat_relay3.Scene; uv(name, u, v): the page; its material is MAT["mural"]."""
        self.S, self.uv, self.shadows, self.out, self.back = S, uv, shadows, [], {}

    def lift(self, key, test, least=0.0):
        """Lifts the drawn faces of one material that pass test(centers, normals); rows of 12: place, normal, picture, color. The colliders stay."""
        R = []
        for it in self.S.items(key):
            m = it.mesh; c = m.P[m.I].astype(float).mean(1); fn = r3.cross(m) * W3; fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9); k = test(c, fn) & (np.linalg.norm(r3.cross(m), axis=1) / 2 > least)
            if k.any():
                q = self.S.take(it, k); R.append(np.concatenate([q.P[q.I], q.N[q.I], q.UV[q.I], q.C[q.I]], 2).astype(float))
        return np.concatenate(R) if R else np.zeros((0, 3, 12))

    @staticmethod
    def cut(poly, a, b, c):
        """Keeps the part of a polygon where a u + b v <= c (u, v are the last two columns)."""
        out = []
        for i in range(len(poly)):
            p, q = poly[i], poly[(i + 1) % len(poly)]; dp, dq = c - (p[-2] * a + p[-1] * b), c - (q[-2] * a + q[-1] * b)
            if dp >= -1e-9:
                out.append(p)
            if (dp > 1e-9 and dq < -1e-9) or (dp < -1e-9 and dq > 1e-9):
                out.append(p + (q - p) * (dp / (dp - dq)))
        return out

    def cells(self, T, Q, us, vs, pick, own=False):
        """Cuts the triangles T (k, 3, 12) with coordinates Q (k, 3, 2), or the polygons T (n, 14 each) when Q is None, along the lines us and vs. pick(i, j) says what goes into a cell:
        (picture, [u at the left line, u at the right line], [v below, v above], tint[, turned]) or None. Returns what lies outside or got None."""
        us, vs = np.asarray(us, float), np.asarray(vs, float); rest = []; V, U, C, I = [], [], [], []
        W = join(T, Q, own)
        if os.environ.get("ROOMS_TALK"):
            print("      %4d pieces in from %4d, %3d x %3d lines" % (len(W), len(T), len(us), len(vs)), end="")
        for t in W:
            t = np.asarray(t); whole = list(t); lo, hi = t[:, 12:].min(0), t[:, 12:].max(0)
            for lim in ((us[0], 0, -1), (us[-1], 0, 1), (vs[0], 1, -1), (vs[-1], 1, 1)):                     # what sticks out
                x, ax, s = lim; a, b = (s, 0) if ax == 0 else (0, s)
                if whole and max(s * p[-2 + ax] for p in whole) > s * x + 1e-6:
                    r = self.cut(whole, -a, -b, -s * x); whole = self.cut(whole, a, b, s * x)
                    if len(r) > 2:
                        rest.append(r)
            if len(whole) < 3:
                continue
            i0, i1 = max(0, np.searchsorted(us, lo[0] + 1e-6, "right") - 1), min(len(us) - 1, np.searchsorted(us, hi[0] - 1e-6)); j0, j1 = max(0, np.searchsorted(vs, lo[1] + 1e-6, "right") - 1), min(len(vs) - 1, np.searchsorted(vs, hi[1] - 1e-6))
            for i in range(i0, i1):
                col = self.cut(self.cut(whole, 1, 0, us[i + 1]), -1, 0, -us[i])
                for j in range(j0, j1):
                    p = self.cut(self.cut(col, 0, 1, vs[j + 1]), 0, -1, -vs[j]) if len(col) > 2 else []
                    if len(p) < 3:
                        continue
                    w = pick(i, j)
                    if w is None:
                        rest.append(p); continue
                    p = np.array(p); a = (p[:, -2] - us[i]) / (us[i + 1] - us[i]); b = (p[:, -1] - vs[j]) / (vs[j + 1] - vs[j]); a, b = w[1][0] + a * (w[1][1] - w[1][0]), w[2][0] + b * (w[2][1] - w[2][0]); a, b = (b, a) if len(w) > 4 and w[4] else (a, b); k = len(V); V += list(p); U += list(w[0](a, b) if callable(w[0]) else self.uv(w[0], np.clip(a, 0, 1), np.clip(b, 0, 1))); C += [w[3]] * len(p); I += [(k, k + e, k + e + 1) for e in range(1, len(p) - 1)]
        if os.environ.get("ROOMS_TALK"):
            print("  -> %4d triangles, %3d pieces left" % (len(I), len(rest)))
        if I:
            V, I = np.array(V), np.array(I); area = np.linalg.norm(np.cross(V[I[:, 1], :3] - V[I[:, 0], :3], V[I[:, 2], :3] - V[I[:, 0], :3]), axis=1); self.add(r3.mesh(V[:, :3], I[area > 1e-4], V[:, 3:6], np.array(U), np.array(C)))
        return rest

    def add(self, m):
        self.out.append(r3.weld(m))

    def keep(self, key, rest):
        """Gives what was not printed back to its old material."""
        if not rest:
            return
        V, I = [], []
        for p in rest:
            k = len(V); V += list(p); I += [(k, k + e, k + e + 1) for e in range(1, len(p) - 1)]
        V, I = np.array(V), np.array(I); m = r3.mesh(V[:, :3], I, V[:, 3:6], V[:, 6:8], V[:, 8:11]); m.C[:, 3] = np.float32(V[:, 11]); self.back.setdefault(key, []).append(r3.weld(m))

    def quad(self, c, r, u, w, h, name, col, a=(0, 1), b=(0, 1), turned=False):
        """A flat piece in front of a wall: middle c, to the right r, up u."""
        c, r, u = (np.asarray(q, float) for q in (c, r, u)); P = np.array([c + r * sx * w / 2 + u * sy * h / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); x, y = np.array([a[0], a[1], a[1], a[0]]), np.array([b[0], b[0], b[1], b[1]]); x, y = (y, x) if turned else (x, y); self.add(r3.mesh(P, [(0, 1, 2), (0, 2, 3)], np.cross(r, u), self.uv(name, x, y), col))

    def eye(self, c, n, R, which, up=UP, k=14):
        """One of the dials of the gauge wall, cut out round and put somewhere else."""
        x, y, r = which; n = np.asarray(n, float) / np.linalg.norm(n); u = up - n * float(up @ n); u /= np.linalg.norm(u); rt = np.cross(u, n); a = np.arange(k) * 2 * math.pi / k; d = np.stack([np.cos(a), np.sin(a)], 1); P = np.concatenate([[c], c + (d[:, :1] * rt + d[:, 1:] * u) * R]); q = np.concatenate([[(x, y)], np.array([x, y]) + d * r * 1.36]); self.add(r3.mesh(P, [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)], n, self.uv("gauges", q[:, 0] / 10.053, q[:, 1] / 5.38), 1.05))

    def done(self, what):
        n = sum(m.nt for m in self.out) + sum(m.nt for q in self.back.values() for m in q)
        if self.out:
            self.S.put(mf.concat(self.out), "mural"); self.S.s.items[-1].shadows = self.shadows
        for key, q in self.back.items():
            self.S.put(mf.concat(q), key); self.S.s.items[-1].shadows = self.shadows
        self.out, self.back = [], {}; print("  %-14s %5d triangles drawn" % (what, n))


def rep(name, col, turned=False, flip=False):
    return lambda i, j: (name, (0, 1), (1, 0) if flip else (0, 1), col, turned)


def grid(lo, hi, step, off=0.0):
    return np.arange(math.floor((lo - off) / step), math.ceil((hi - off) / step) + 1) * step + off


def far(T, Q=None):
    q = np.concatenate([np.asarray(t)[:, 12:] for t in T]) if Q is None else Q.reshape(-1, 2); return (float(q[:, 0].min()), float(q[:, 0].max())), (float(q[:, 1].min()), float(q[:, 1].max()))


def tiles(p, key, T, Q, step, pick, off=(0.0, 0.0)):
    if len(T):
        (a, b), (c, d) = far(T, Q); us, vs = grid(a, b, step, off[0]), grid(c, d, step, off[1]); p.keep(key, p.cells(T, Q, us, vs, pick))


def join(T, Q=None, own=False):
    """Triangles with their coordinates as polygons; two that share an edge in one plane become one, so that cutting does not splinter them."""
    if Q is None:
        return T
    A = np.concatenate([T, Q], 2); key = np.round(A[:, :, [0, 1, 2, 3, 4, 5, 12, 13]] * 500).astype(np.int64); edges, out, gone = {}, [], set()
    for k in range(len(A)):
        for e in range(3):
            edges.setdefault(frozenset((tuple(key[k][e]), tuple(key[k][(e + 1) % 3]))), []).append((k, e))
    size = lambda k, e: float(np.linalg.norm(A[k][e][:3] - A[k][(e + 1) % 3][:3]))                      # noqa: E731
    for ed in sorted((v for v in edges.values() if len(v) == 2), key=lambda v: -size(*v[0])):
        (k, e), (j, f) = ed
        if k in gone or j in gone or k == j:
            continue
        q = np.array([A[k][(e + 1) % 3], A[k][(e + 2) % 3], A[k][e], A[j][(f + 2) % 3]]); d = np.roll(q[:, :3], -1, 0) - q[:, :3]; n = np.cross(d, np.roll(d, -1, 0)); m = np.linalg.norm(n, axis=1); flat = np.linalg.det(q[1:, :3] - q[0, :3]) if m.max() > 0 else 1
        if m.min() < 1e-7 or ((n / m[:, None]) @ (n[0] / m[0])).min() < 0.9999 or abs(flat) > 1e-3 or not _linear(q, own):
            continue
        gone.update((k, j)); out.append(q)
    return out + [A[k] for k in range(len(A)) if k not in gone]


def _linear(q, own):
    """Do the coordinates of the fourth corner follow from the other three?"""
    e1, e2, e3 = q[1, :3] - q[0, :3], q[2, :3] - q[0, :3], q[3, :3] - q[0, :3]; k, *_ = np.linalg.lstsq(np.stack([e1, e2], 1), e3, rcond=None); return float(np.abs(q[0] + (q[1] - q[0]) * k[0] + (q[2] - q[0]) * k[1] - q[3])[[12, 13] if own else [6, 7, 12, 13]].max()) < 2e-3


def wall(p, key, T, Q, rows):
    """Bands from bottom to top: (picture, below, above, meters a tile, where a tile starts, tint, turned, upside down[, meters a tile up])."""
    for (name, v0, v1, per, off, col, turned, flip, *vper) in rows:
        if not len(T):
            return
        (a, b), _ = far(T, Q); vs = [v0, v1] if not vper else [v for v in np.arange(v0, v1 + vper[0] - 1e-6, vper[0])]; T, Q = p.cells(T, Q, grid(a, b, per, off), vs, rep(name, col, turned, flip)), None
    p.keep(key, T if Q is None else join(T, Q))
