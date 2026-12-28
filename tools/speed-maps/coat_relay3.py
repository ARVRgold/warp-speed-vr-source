#!/usr/bin/env python3
"""RELAY's third coat: LONG WAVE. Runs the untouched build_relay.py with the STRUCK coat (coat_relay.py) and prints the storm over it (pictures: coat_relay3_art.py):

  the sea      wood-block waves that roll in on the island from all sides, a cut foam line at the rocks, rows of standing stage waves out to the horizon
  the sky      cut-paper cloud bands over the same gold break
  THE HERMIT   a hermit crab as big as a hill in a stolen radio, out in the water in front of the break; it holds a snapped mast up as its aerial
  on land      cut stones with ink edges, some with faces; dazzle paint on the concrete; the SAUCER's stem is a barber's pole; every dish has its own paint

Nothing here has a collider; gameplay, lightning, boxes and collision come out of the old builder unchanged (compare_play.py).
  coat_relay3.py [--dry] [--check] [--look[=a,b]]        put.py installs"""
import json
import math
import os
import sys

import numpy as np

import coat_relay as c1
import coat_relay3_art as art
import coatbase_b as cb
from coatkit_b import mf, nz, rgb
from coatkit_c import smooth, unit
from coatshapes_c import ball, spikes, turned

SLUG = "relay"; HERE = cb.HERE; LANE = os.path.join(cb.LANE, SLUG); OUT = os.path.join(HERE, "build", SLUG, "forge-" + SLUG); UP = np.array([0, 1.0, 0]); W3 = c1.WIND
INK, BONE, GOLD, VIOLET, RED, PLUM = art.INK, art.BONE, art.GOLD, art.VIOLET, art.RED, art.PLUM; NEAR_WATER_FIRST = False      # True: hoverbikes find water at the coast (today they do not; the first 96,000 cells go to far triangles)
CAUGHT = dict(stones=None, dishes=[], sofa=None); DRY = "--dry" in sys.argv


def cross(m):
    return np.cross(m.P[m.I[:, 1]].astype(float) - m.P[m.I[:, 0]], m.P[m.I[:, 2]].astype(float) - m.P[m.I[:, 0]])


def orient(m, N=None):
    """Turns every triangle to the side its normals (or N) point to."""
    n = m.N[m.I].astype(float).mean(1) if N is None else np.asarray(N, float); f = (cross(m) * n).sum(1) * W3 < 0; m.I[f] = m.I[f][:, ::-1]; return m


def mesh(P, I, N, uv=None, col=None):
    P, I = np.asarray(P, float), np.asarray(I); N = np.broadcast_to(np.asarray(N, float), P.shape).copy(); m = mf.Mesh(P, I, N, np.zeros((len(P), 2)) if uv is None else uv); m.C[:, :3] = np.float32(1.0 if col is None else col); return orient(m)


def early(G):
    """Before anything is built: listen in on the builder, change nothing."""
    B0, dish0, sofa0, wild0 = G["B"], G["dish"], G["sofa"], G["build_wild"]; inside = []

    def B(mat, m, tint=None, collide=None):
        if inside and mat == "rock" and CAUGHT["stones"] is None:
            CAUGHT["stones"] = m.copy()
        return B0(mat, m, tint, collide)

    def dish(M, R, depth=0.24, *a, **k):
        CAUGHT["dishes"].append((np.array(M, float), float(R), float(depth))); return dish0(M, R, depth, *a, **k)

    def sofa(x, y, z, yaw, tint):
        if tint[0] < 0.5 and tint[1] > 0.35:
            CAUGHT["sofa"] = (x, y, z)
        return sofa0(x, y, z, yaw, tint)

    def wild():
        inside.append(1); wild0(); inside.pop()
    G["B"], G["dish"], G["sofa"], G["build_wild"] = B, dish, sofa, wild


# ================================================================================================= small tools on the finished scene
class Scene(object):
    def __init__(self, G):
        self.G, self.s, self.MAT = G, G["s"], G["MAT"]; self.t = self.b = 0

    def items(self, *keys):
        mats = [self.MAT[k] for k in keys]; return [it for it in self.s.items if it.visible and self.s.mats[it.mat] in mats and it.mesh.nt]

    def take(self, it, k):
        """Lifts the triangles k out of what is drawn (what is solid stays) and returns them."""
        if it.collide and it.collider is None:
            it.collider = it.mesh.copy()
        m = it.mesh.select(k); it.mesh = it.mesh.select(~k); self.t -= m.nt; self.b -= 12 * m.nt; return m

    def put(self, m, key, **kw):
        t, b = cb.size_of([m]); self.t += t; self.b += b; self.s.add(m, self.MAT[key], collide=None, shadows=False, hung=True, **kw); return m


def flat_faces(m):
    """Every triangle gets corners of its own, so that it can have a color of its own."""
    r = mf.Mesh(m.P[m.I].reshape(-1, 3), np.arange(3 * m.nt).reshape(-1, 3), m.N[m.I].reshape(-1, 3), m.UV[m.I].reshape(-1, 2)); r.C[:] = m.C[m.I].reshape(-1, 4); return r


def weld(m):
    k = np.concatenate([np.round(m.P * 1000), np.round(m.N * 100), np.round(m.UV * 4000), np.round(m.C * 128)], 1).astype(np.int64); _, idx, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); r = mf.Mesh(m.P[idx], inv.reshape(-1)[m.I], m.N[idx], m.UV[idx]); r.C[:] = m.C[idx]; return r


def project(T, c, r, u, n, w, h, cell, lift, tint, least=0.12):
    """Lays a picture on loose triangles T (k, 3, 3), looking along -n at the point c; cut to the picture's edge."""
    fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * W3; L = np.linalg.norm(fn, axis=1); fn /= np.maximum(L, 1e-9)[:, None]; V, U, N, I = [], [], [], []
    for t, f in zip(T[(L > 1e-6) & (fn @ n > least)], fn[(L > 1e-6) & (fn @ n > least)]):
        poly = [np.concatenate([p, [(p - c) @ r / w * 2, (p - c) @ u / h * 2]]) for p in t]
        for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            out = []
            for i in range(len(poly)):
                p, q = poly[i], poly[(i + 1) % len(poly)]; dp, dq = 1 - (p[3] * a + p[4] * b), 1 - (q[3] * a + q[4] * b)
                if dp >= 0:
                    out.append(p)
                if (dp >= 0) != (dq >= 0):
                    out.append(p + (q - p) * (dp / (dp - dq)))
            poly = out
            if len(poly) < 3:
                break
        if len(poly) < 3:
            continue
        i0 = len(V); V += [p[:3] + f * lift for p in poly]; U += [p[3:] for p in poly]; N += [f] * len(poly); I += [(i0, i0 + i, i0 + i + 1) for i in range(1, len(poly) - 1)]
    if not I:
        return None
    U = np.array(U); return mesh(V, I, N, art.uv(cell, U[:, 0] / 2 + 0.5, U[:, 1] / 2 + 0.5), tint)


# ================================================================================================= the sea
REP = 9                                                                       # waves of the tile round the island


def coast(G):
    """How far the land reaches, by compass degree, smoothed."""
    az = np.arange(360.0); r = np.arange(60.0, 300.0, 2.0); A, R = np.meshgrid(np.radians(az), r, indexing="ij"); e = G["edge_dist"]((R * np.sin(A)).ravel(), (R * np.cos(A)).ravel()).reshape(A.shape); far = np.where(e > 0, R, 0).max(1); k = np.exp(-(np.minimum(az, 360 - az) / 14.0) ** 2); k /= k.sum(); return np.real(np.fft.ifft(np.fft.fft(far) * np.fft.fft(k)))


def swell_row(t):
    """Where on the tile a place lies that is t coast distances out. Rows grow a little faster than the distance, so that they still read far away."""
    return REP / math.pi * (1 - t ** -0.55) / 0.55


def gold(off, r):
    return np.exp(-(off / 40.0) ** 2) * (0.35 + 0.65 * smooth(180, 700, r))


def sea(S):
    G = S.G; it, = S.items("sea"); old = it.mesh; n = 72; rad = coast(G); a = np.arange(n + 1) * 360.0 / n; Rc = np.interp(a % 360, np.arange(361), np.append(rad, rad[0])); t = np.concatenate([[0.16, 0.34, 0.54, 0.74, 0.92], 1.06 * (3600 / 195 / 1.06) ** (np.linspace(0, 1, 16))]); T_, A = np.meshgrid(t, np.radians(a), indexing="ij"); Rr = np.broadcast_to(Rc, T_.shape); k = smooth(1.2, 5.0, T_); R = T_ * (Rr * (1 - k) + 195.0 * k)
    X, Z = R * np.sin(A), R * np.cos(A); P = np.stack([X, 0 * X, Z], -1).reshape(-1, 3); UV = np.stack([np.broadcast_to(a / 360 * REP, T_.shape), swell_row(T_)], -1).reshape(-1, 2); w = n + 1; I = np.array([q for i in range(len(t) - 1) for j in range(n) for b in [i * w + j] for q in ((b, b + 1, b + w + 1), (b, b + w + 1, b + w))])
    e, cv = G["edge_dist"](P[:, 0], P[:, 2]), G["cave_plan"](P[:, 0], P[:, 2]); I = I[~((e[I] > 24).all(1) & (cv[I] > 20).all(1))]; r = np.hypot(P[:, 0], P[:, 2]); off = art.off_band(np.degrees(np.arctan2(P[:, 0], P[:, 2])), G["BAND_AZ"])
    g = gold(off, r)[:, None]; c = np.ones((len(P), 3)) * (0.98 + 0.22 * nz.fbm2(P[:, 0] / 160, P[:, 2] / 160, 2, seed=5))[:, None]; c = c * (1 - g) + np.array([1.20, 0.80, 0.30]) * g; q = smooth(2, 14, e)[:, None]; c = c * (1 - q) + np.array([0.20, 0.95, 0.80]) * q
    o = np.argsort(r[I].mean(1)); I = I[o if NEAR_WATER_FIRST else o[::-1]]; u, inv = np.unique(I, return_inverse=True); m = mesh(P[u], inv.reshape(-1, 3), UP, UV[u], c[u]); assert old.P[:, 1].min() < 0.3; S.t += m.nt - old.nt; S.b += cb.size_of([m])[1] - cb.size_of([old])[1]; it.mesh = m
    # the soft surf goes, a cut foam line comes: ink under bone, claws toward the open sea
    gone = 0
    for b in S.items("beam"):
        q = b.mesh; k = (np.abs(q.C[:, :3] - np.array([0.74, 0.78, 0.90])).max(1) < 0.01) & ((np.abs(q.P[:, 1] - 0.42) < 0.004) | (np.abs(q.P[:, 1] - 0.36) < 0.004)); k = k[q.I].all(1)
        if k.any():
            gone += int(k.sum()); S.take(b, k)
    q = np.asarray(mf.catmull_rom([(x_, 0, z_) for x_, z_ in G["LAND"]], 6, closed=True))[:, [0, 2]]; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([q, q[:1]]), axis=0), axis=1))]); m_ = int(L[-1] / 7.5) // 2 * 2; at = np.linspace(0, L[-1], m_ + 1)[:-1]; qq = np.concatenate([q, q[:1]]); q = np.stack([np.interp(at, L, qq[:, 0]), np.interp(at, L, qq[:, 1])], 1)
    tt = np.roll(q, -2, 0) - np.roll(q, 2, 0); tt /= np.linalg.norm(tt, axis=1, keepdims=True); nn = np.stack([tt[:, 1], -tt[:, 0]], 1); nn *= np.sign(G["edge_dist"](q[:, 0], q[:, 1]) - G["edge_dist"](q[:, 0] + nn[:, 0] * 4, q[:, 1] + nn[:, 1] * 4))[:, None]; rr = np.random.default_rng(8); odd = np.arange(m_) % 2; reach = np.where(odd, rr.uniform(9, 19, m_), rr.uniform(4.5, 7.5, m_)); az = np.degrees(np.arctan2(q[:, 0], q[:, 1])); tint = lambda c, az_: rgb(c) * (1 - gold(art.off_band(az_, G["BAND_AZ"]), 420.0)[:, None]) + rgb(c) * np.array([1.0, 0.80, 0.42]) * gold(art.off_band(az_, G["BAND_AZ"]), 420.0)[:, None]; out = []  # noqa: E731
    for (o0, o1, y, col) in ((-9.0, reach + 1.7 + 0.8 * odd, 0.30, INK), (-9.0, reach, 0.55, BONE)):
        A_, B_ = q + nn * o0, q + nn * np.asarray(o1)[:, None] + tt * np.where(odd, 2.6, 0.0)[:, None]; j = np.arange(m_); jj = (j + 1) % m_; P = np.concatenate([A_, B_]); P = np.stack([P[:, 0], np.full(len(P), y), P[:, 1]], 1); out.append(mesh(P, np.concatenate([np.stack([j, jj, m_ + jj], 1), np.stack([j, m_ + jj, m_ + j], 1)]), UP, None, np.tile(tint(col, az), (2, 1))))
    for k in range(0, m_, 3):                                                 # and slivers that already broke farther out
        if rr.random() < 0.25:
            continue
        c, d, f = q[k] + nn[k] * rr.uniform(24, 46), tt[k], nn[k]; l, w = rr.uniform(7, 17), rr.uniform(1.1, 2.6)
        for (g_, y, col) in ((1.0, 0.30, INK), (0.0, 0.55, BONE)):
            p = [c - d * (l + g_), c - d * l * 0.3 + f * (w + 0.7 * g_), c + d * (l + g_) + f * 0.8, c + d * l * 0.35 - f * (w * 0.55 + 0.7 * g_)]; out.append(mesh([(a_, y, b_) for a_, b_ in p], [(0, 1, 2), (0, 2, 3)], UP, None, np.tile(tint(col, np.degrees(np.arctan2(c[:1], c[1:]))), (4, 1))))
    S.put(mf.concat(out), "glow")
    # rows of stage waves, each standing in front of the next
    rows = []
    for j, (R, h) in enumerate(((455.0, 7.6), (660.0, 11.5), (980.0, 17.0), (1480.0, 25.0), (2250.0, 37.0), (3300.0, 52.0))):
        n = int(round(2 * math.pi * R / (h * 6.4))); a = (np.arange(n + 1) + 0.37 * j) * 2 * math.pi / n; rr = np.random.default_rng(60 + j)
        for i in range(n):
            hh = h * rr.uniform(0.72, 1.15); rad_ = R * (1 + 0.012 * (i % 2)); p0, p1 = (np.array([rad_ * math.sin(q), 0, rad_ * math.cos(q)]) for q in (a[i], a[i + 1])); az = math.degrees((a[i] + a[i + 1]) / 2); g = float(gold(art.off_band(az, G["BAND_AZ"]), R)); c = np.ones(3) * (0.86 + 0.10 * (j % 2)) * (1 - g) + np.array([1.12, 0.78, 0.30]) * g; f = j % 2 == 1; d = -unit(p0 + p1)
            rows.append(mesh([p0 - UP * hh * 0.07, p1 - UP * hh * 0.07, p1 + UP * hh * 0.93, p0 + UP * hh * 0.93], [(0, 1, 2), (0, 2, 3)], d, art.uv(art.WAVE, np.array([1, 0, 0, 1.0]) if f else np.array([0, 1, 1, 0.0]), np.array([0, 0, 1, 1.0])), c))
    S.put(mf.concat(rows), "cut"); print("  sea: %d triangles (was %d), foam %d (the soft surf was %d), standing waves %d" % (it.mesh.nt, old.nt, sum(m.nt for m in out), gone, sum(m.nt for m in rows)))


# ================================================================================================= the giant
class Hermit(object):
    """Built in its own space: x to the right for whoever stands on the island, y up, z toward them."""
    def __init__(self, at, look, scale=1.0):
        f = np.asarray(look, float) - np.asarray(at, float); f[1] = 0; f = unit(f); self.o, self.k = np.asarray(at, float), scale; self.M = np.stack([np.cross(UP, -f), UP, f], 1); self.glow, self.cut = [], []; self.L = unit([-0.45, 0.75, 0.55])

    def world(self, m, hull=None):
        r = mf.Mesh(self.o + (m.P.astype(float) * self.k) @ self.M.T, m.I.copy(), m.N.astype(float) @ self.M.T, m.UV); r.C[:] = m.C; return orient(r)

    def solid(self, m, col=None, line=1.7, shade=True, dark=(0.62, 0.36, 0.80), mid=(0.86, 0.72, 0.94)):
        """A body in three flat tones with an ink line round it."""
        if line:
            h = mf.Mesh(m.P + m.N * line, m.I.copy(), m.N, art.uv(art.FACES[2], np.full(m.nv, 0.5), np.full(m.nv, 0.24))); h = self.world(h); h.I = h.I[:, ::-1].copy(); h.C[:, :3] = 1.0; self.cut.append(h)
        if col is not None:
            m.C[:, :3] = np.float32(rgb(col))
        if shade:
            m = flat_faces(m); n = np.cross(m.P[m.I[:, 1]] - m.P[m.I[:, 0]], m.P[m.I[:, 2]] - m.P[m.I[:, 0]]).astype(float); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); n *= np.sign((n * m.N[m.I].mean(1)).sum(1))[:, None]; k = n @ self.L; m.C[:, :3] *= np.float32(np.repeat(np.array([dark, mid, (1, 1, 1)])[(k > -0.10).astype(int) + (k > 0.42)], 3, 0))
        self.glow.append(self.world(m)); return m

    def sheet(self, P, col, z=None, F=None):
        """A loose flat polygon; F: a frame (origin, x axis, y axis, normal) it is drawn in."""
        P = np.asarray(P, float); n = np.array([0, 0, 1.0])
        if F is not None:
            P, n = F[0] + P[:, :1] * F[1] + P[:, 1:2] * F[2] + (P[:, 2:3] if P.shape[1] > 2 else 0.0) * F[3], F[3]
        c = P.mean(0); V = np.concatenate([[c], P]); k = len(P); m = mf.Mesh(V, np.array([(0, 1 + i, 1 + (i + 1) % k) for i in range(k)]), np.tile(n, (k + 1, 1)), np.zeros((k + 1, 2))); m.C[:, :3] = np.float32(rgb(col)); self.glow.append(self.world(m))

    def disc(self, F, x, y, z, r, col, n=20, ry=None, a0=0.0):
        t = a0 + np.arange(n) * 2 * math.pi / n; self.sheet(np.stack([x + r * np.cos(t), y + (ry or r) * np.sin(t), np.full(n, z)], 1), col, F=F)

    def limb(self, P, R, col, n=6, line=1.5, bands=None):  # noqa: C901
        """Joints P, thickness R at each. bands: a second color that goes round."""
        P = [np.array(p, float) for p in P]
        for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
            L = float(np.linalg.norm(b - a)); two = bands and i == len(P) - 2; q = [0.0, 0.34, 0.50, 1.0] if two else [0.0, 0.5, 1.0] if n > 5 else [0.0, 1.0]; bulge = 1 + 0.18 * np.sin(np.pi * np.array(q)); prof = [(L * t, float((R[i] * (1 - t) + R[i + 1] * t) * g)) for t, g in zip(q, bulge)]; self.solid(turned(a, b - a, prof, n, [col, bands, col] if two else [col]), line=line)

    def done(self, S):
        g, c = mf.concat(self.glow), mf.concat(self.cut); S.put(weld(g), "glow"); S.put(c, "cut"); return g.nt + c.nt


def rounded(w, h, r, k=3):
    t = np.concatenate([np.linspace(q, q + math.pi / 2, k + 1) for q in (0, math.pi / 2, math.pi, 1.5 * math.pi)]); c = np.repeat([(1, 1), (-1, 1), (-1, -1), (1, -1)], k + 1, 0); return np.stack([c[:, 0] * (w / 2 - r) + r * np.cos(t), c[:, 1] * (h / 2 - r) + r * np.sin(t)], 1)


def slab(F, out, z0, z1, front, side):
    """A box with round corners in the frame F."""
    n = len(out); at = lambda q, z: F[0] + q[:, :1] * F[1] + q[:, 1:] * F[2] + z * F[3]; e = np.roll(out, -1, 0) - np.roll(out, 1, 0); e = np.stack([e[:, 1], -e[:, 0]], 1); e /= np.linalg.norm(e, axis=1, keepdims=True); e = e[:, :1] * F[1] + e[:, 1:] * F[2]; j = np.arange(n); jj = (j + 1) % n  # noqa: E731
    P = np.concatenate([at(out, z0), at(out, z1), at(out, z1), at(out, z0)]); N = np.concatenate([e, e, e * 0.6 + F[3], e * 0.6 - F[3]]); N /= np.linalg.norm(N, axis=1, keepdims=True); I = np.concatenate([np.stack([j, jj, n + jj], 1), np.stack([j, n + jj, n + j], 1), [(2 * n, 2 * n + i, 2 * n + i + 1) for i in range(1, n - 1)], [(3 * n, 3 * n + i, 3 * n + i + 1) for i in range(1, n - 1)]]); m = mf.Mesh(P, I, N, np.zeros((len(P), 2))); m.C[:, :3] = np.float32(np.concatenate([np.tile(rgb(side), (2 * n, 1)), np.tile(rgb(front), (n, 1)), np.tile(rgb(side), (n, 1))])); return m


def hermit(S, at=(-205.0, 0.0, -545.0), look=(20.0, 0, 30.0)):
    H = Hermit(at, look, 1.35); ct, st = math.cos(math.radians(9)), math.sin(math.radians(9)); X, Y, Z = np.array([ct, -st, 0]), np.array([st, ct, 0]), np.array([0, 0.0, 1.0]); tip = math.radians(-6); Y2, Z2 = Y * math.cos(tip) - Z * math.sin(tip), Z * math.cos(tip) + Y * math.sin(tip); F = (np.array([4.0, 86.0, -14.0]), X, Y2, Z2); w, h, d = 184.0, 98.0, 30.0; CASE, SIDE = "#2b8f8a", "#1c5f68"
    p = lambda x, y, z=0.0: F[0] + F[1] * x + F[2] * y + F[3] * z                                                                                    # noqa: E731
    # the radio: case, chrome lip, front, two speakers, dial
    H.solid(slab(F, rounded(w, h, 13.0), -d, d, CASE, CASE), line=2.2); H.sheet(np.c_[rounded(w - 9, h - 9, 10.0, 2), np.full(12, d + 0.8)], INK, F=F); H.sheet(np.c_[rounded(w - 13, h - 13, 9.0), np.full(16, d + 1.6)], BONE, F=F); H.sheet(np.c_[rounded(w - 20, h - 20, 7.0), np.full(16, d + 2.4)], "#231447", F=F)
    for q in (-1, 1):
        x, y = q * 53.0, -4.0
        for (r, c, z) in ((34.0, INK, 3.2), (32.0, GOLD, 4.0), (28.6, INK, 4.8), (27.2, "#d8351f", 5.6), (20.5, "#ff6a3a", 6.4), (14.6, "#d8351f", 7.2), (10.8, INK, 8.0)):
            H.disc(F, x, y, d + z, r, c, 18)
        H.solid(ball(p(x, y, d + 6), (9.6, 9.6, 7.0), 10, 3, BONE, d=F[3], v1=math.pi / 2, up=F[2]), BONE, line=0)
        for k in range(8):
            t = 2 * math.pi * (k + 0.5) / 8; H.disc(F, x + 30.3 * math.cos(t), y + 30.3 * math.sin(t), d + 5.0, 1.6, INK, 4)
    H.sheet(np.c_[rounded(33, 27, 4, 1) + [0, 19], np.full(8, d + 3.4)], INK, F=F); H.sheet(np.c_[rounded(29, 23, 3, 1) + [0, 19], np.full(8, d + 4.2)], "#ffd84a", F=F); H.sheet(np.c_[rounded(29, 9, 3, 1) + [0, 12], np.full(8, d + 4.6)], "#ff9a26", F=F)      # the dial, lit
    for k in range(9):
        t = math.radians(150 - 15 * k); a, b = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)]) * 0.55; c0 = np.array([0, 11.0]); q0, q1 = 13.0 if k % 2 else 10.5, 16.0; H.sheet(np.c_[np.array([c0 + a * q0 - b, c0 + a * q1 - b, c0 + a * q1 + b, c0 + a * q0 + b]), np.full(4, d + 5.2)], INK, F=F)
    H.sheet(np.array([(-1.2, 9.5, d + 6.0), (1.2, 9.5, d + 6.0), (8.4, 28.2, d + 6.0)]), RED, F=F)
    for q in (-1, 1):
        H.disc(F, q * 8.5, -4.5, d + 3.4, 6.6, INK, 12); H.disc(F, q * 8.5, -4.5, d + 4.4, 5.0, BONE, 12); H.sheet(np.array([(q * 8.5 - 0.9, -5, d + 5.2), (q * 8.5 + 0.9, -5, d + 5.2), (q * 8.5 + q * 2.6, 0.2, d + 5.2)]), INK, F=F)
    for k in range(5):                                                       # keys along the top
        x = -36 + 18 * k; H.solid(slab(F, rounded(13, 9, 1.5, 1) + [x, h / 2 + 3.0], -9, 9, (GOLD, BONE, RED, BONE, BONE)[k], BONE), line=0)
    H.limb([p(-74, h / 2 - 2), p(-60, h / 2 + 25), p(60, h / 2 + 25), p(74, h / 2 - 2)], [4.0, 4.4, 4.4, 4.0], BONE, 5, 1.5)
    r = np.random.default_rng(5); q = np.array([p(-w / 2 + r.uniform(2, 34), h / 2 - 1.0, r.uniform(-14, 26)) for _ in range(6)] + [p(w / 2 - 1, r.uniform(-30, 20), r.uniform(-10, 24)) for _ in range(3)]); D = np.array([F[2] + r.normal(0, 0.18, 3) for _ in range(6)] + [F[1] + r.normal(0, 0.18, 3) for _ in range(3)])
    for a, b in zip(q, D):                                                   # barnacles
        s = r.uniform(3.2, 6.0); H.solid(turned(a, b, [(0, s), (s * 1.3, s * 0.55), (s * 1.0, s * 0.30)], 5, ["#e8dcc0", INK]), line=0)
    for (x, l) in ((-80, 30), (-66, 46), (76, 38), (88, 22)):                # weed
        H.sheet(np.array([(x - 4, -h / 2 + 6, d + 3.0), (x + 4, -h / 2 + 6, d + 3.0), (x + 5.5, -h / 2 - l * 0.4, d + 4.0), (x + 1.5, -h / 2 - l, d + 4.0), (x - 2.5, -h / 2 - l * 0.45, d + 4.0)]), "#1f6d58", F=F)
    # the tenant
    C, C2, BEL = "#f0492c", "#ffb52a", "#ff8a4a"; H.solid(ball((-2, 40, 44), (35, 21, 32), 12, 6, C, d=(0, 1, 0), up=(0, 0, 1)), C, line=1.9); H.solid(ball((-2, 33, 66), (22, 14, 13), 10, 5, BEL, d=(0, 1, 0), up=(0, 0, 1)), BEL, line=1.3)
    H.solid(spikes([(-2 + 5.2 * k, 41 - abs(k) * 0.8, 77 - abs(k) * 1.2) for k in range(-3, 4)], [(0.1 * k, -1, 0.35) for k in range(-3, 4)], [13 - 1.6 * abs(k) for k in range(-3, 4)], 2.6, BONE, BONE, 4), line=0.9, shade=False)            # beard of feelers
    for q, top in ((-1, (-21, 83, 70)), (1, (20, 90, 74))):
        H.limb([(q * 11, 50, 64), (q * 13, 68, 66), top], [3.6, 3.0, 3.4], C, 5, 1.3); e = np.array(top, float); H.solid(ball(e, 10.5, 11, 6, BONE), BONE, line=1.6); g = unit([0.10 - 0.05 * q, 0.12, 1.0]); gx = unit(np.cross(UP, g)); gy = np.cross(g, gx); E_ = (e, gx, gy, g)
        H.disc(E_, 0, 0, 10.9, 6.6, INK, 14); H.disc(E_, 0, 0, 11.6, 5.4, GOLD, 14); H.disc(E_, 0, 0, 12.3, 2.5, INK, 10, ry=4.6); H.solid(ball(e, 11.8, 11, 2, C, d=unit([0.30 * q, 0.95, 0.12]), v1=math.radians(64 if q < 0 else 48)), C, line=1.0)
        H.limb([(q * 6, 50, 70), (q * 26, 72, 96), (q * 62, 80, 108), (q * 92, 62, 110)], [1.8, 1.5, 1.1, 0.5], C2, 3, 0.8)                        # feelers
    for q in (-1, 1):
        for k, (kx, ky, fx) in enumerate(((58, 58, 84), (82, 50, 116), (100, 38, 138))):
            H.limb([(q * 24, 32, 46 - 12 * k), (q * kx, ky, 58 - 16 * k), (q * fx, -8, 62 - 18 * k)], [8.0, 6.6, 1.6], C, 5, 1.5, C2)

    def claw(a, d, up, size, open_):
        """A fist with a thumb: palm, a long hooked finger, a short one, teeth."""
        a, d = np.array(a, float), unit(d); s = unit(np.cross(d, up)); u = np.cross(s, d); at = lambda x, y, z=0.0: a + (d * x + u * y + s * z) * size; H.solid(ball(at(0.75, 0), (0.62 * size, 0.92 * size, 1.15 * size), 9, 5, C, d=d, up=u), C, line=1.8)  # noqa: E731
        for (P, R) in ((((1.35, 0.42), (2.15, 0.85 + open_), (2.95, 0.72 + open_), (3.50, 0.10 + open_)), (0.62, 0.52, 0.34, 0.03)), (((1.40, -0.42), (2.10, -0.62 - 0.5 * open_), (2.75, -0.18 - 0.5 * open_)), (0.44, 0.34, 0.03))):
            H.limb([at(*q) for q in P], [q * size for q in R], C, 5, 1.6)
        T = [(1.75 + 0.40 * k, (0.34, 0.36, 0.34, 0.26)[k] + open_) for k in range(4)]; H.solid(spikes([at(*q) for q in T], [-u + d * 0.15] * 4, 0.40 * size, 0.17 * size, BONE, BONE, 4), line=0.7, shade=False)
    # the big claw holds the aerial, the small one is at the dial
    a, b = np.array([113.0, 6.0, 92.0]), np.array([150.0, 226.0, 84.0]); m = unit(b - a); H.limb([(30, 36, 62), (76, 34, 90), (90, 80, 96)], [9.0, 9.5, 9.0], C, 6, 1.7, C2); claw((90, 84, 96), (0.93, 0.36, -0.10), (0.05, 0.15, 1.0), 17.0, 0.10)
    H.limb([(-28, 36, 64), (-66, 34, 92), (-84, 62, 88)], [7.5, 7.5, 6.0], C, 6, 1.6, C2); claw((-86, 66, 88), (-0.30, 0.95, 0.05), (-0.95, -0.30, 0.0), 11.5, 0.22)
    s1, s2 = unit(np.cross(m, [0, 0, 1.0])), np.array([0, 0, 1.0]); q = 5.2; L = float(np.linalg.norm(b - a)); step = 2 * q * 512 / 88; n = int(round(L / step))

    def mast(a, m, L, n, first=0):
        s1 = unit(np.cross(m, [0, 0, 1.0])); s2 = unit(np.cross(s1, m)); c = a + m * L / 2
        for (e, f) in ((s1, s2), (s2, -s1), (-s1, -s2), (-s2, s1)):                                             # the far side only needs its inside, the near one its outside
            for i in range(n):
                p0, p1 = a + m * L * i / n + f * q, a + m * L * (i + 1) / n + f * q; V = np.array([p0 - e * q, p1 - e * q, p1 + e * q, p0 + e * q])
                for w_ in (1, -1):
                    r_ = mf.Mesh(V, np.array([(0, 1, 2), (0, 2, 3)]), np.tile(f * w_, (4, 1)), art.uv(art.LATTICE, np.array([0, 1, 1, 0.0]), np.array([0, 0, 1, 1.0]))); r_.C[:, :3] = np.float32([1.0, 0.95, 0.95] if f[2] > 0.5 else [0.62, 0.46, 0.66]); H.cut.append(H.world(r_))
        return c
    mast(a, m, L, n); top = b + m * 1.0; bend = unit([0.80, -0.50, 0.30]); mast(top, bend, step * 0.5, 1); red = top + bend * step * 0.5; H.solid(ball(red, 6.5, 8, 4, "#ff3a2a"), "#ff5a3a", line=1.2)
    H.solid(ball(top, 5.6, 7, 4, RED), RED, line=1.2)
    for (k, l) in ((0, 88.0), (1, 58.0)):                                    # torn guys
        x = top - m * (6 + 60 * k); H.limb([x, x + [16 - 40 * k, -l * 0.35, 4], x + [10 - 36 * k, -l * 0.8, 6], x + [18 - 44 * k, -l, 6]], [0.8, 0.8, 0.7, 0.5], INK, 3, 0)
    for (x, z, w_, k) in ((-105, 62, 118, 0), (104, 58, 124, 1), (4, 100, 150, 0), (-52, 118, 96, 1), (74, 122, 104, 0)):                                     # the water round its feet
        h_ = w_ / 6.4; V = np.array([(x - w_ / 2, -h_ * 0.08, z), (x + w_ / 2, -h_ * 0.08, z), (x + w_ / 2, h_ * 0.92, z), (x - w_ / 2, h_ * 0.92, z)]); u_ = np.array([0, 1, 1, 0.0]); r_ = mf.Mesh(V, np.array([(0, 1, 2), (0, 2, 3)]), np.tile([0, 0, 1.0], (4, 1)), art.uv(art.WAVE, 1 - u_ if k else u_, np.array([0, 0, 1, 1.0]))); r_.C[:, :3] = np.float32([1.05, 0.86, 0.62]); H.cut.append(H.world(r_))
    print("  THE HERMIT: %d triangles" % H.done(S))


# ================================================================================================= on land
def stones(S):
    """The boulders of the moor: every facet cut and edged with ink, a few with faces that look at the nearest track."""
    G = S.G; m = CAUGHT["stones"]; T = m.P[m.I].astype(float); assert len(T) % 80 == 0; key = set(map(tuple, np.round(T.mean(1) * 200).astype(int).tolist())); gone = 0
    for it in S.items("rock"):
        if id(it) in G["SHELL"]:
            continue
        c = np.round(it.mesh.P[it.mesh.I].astype(float).mean(1) * 200).astype(int); k = np.array([any((a + i, b + j, d + l) in key for i in (-1, 0, 1) for j in (-1, 0, 1) for l in (-1, 0, 1)) for a, b, d in c.tolist()])
        if k.any():
            gone += int(k.sum()); S.take(it, k)
    fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9); mid = T.reshape(-1, 80, 3, 3).mean((1, 2)); fn *= np.sign((fn * (T.mean(1) - np.repeat(mid, 80, 0))).sum(1))[:, None]; gy = G["ground"](T.mean(1)[:, 0], T.mean(1)[:, 2]); seen = T[:, :, 1].max(1) > gy - 0.05; band = np.array([math.sin(math.radians(G["BAND_AZ"])), 0.25, math.cos(math.radians(G["BAND_AZ"]))]); r = np.random.default_rng(12); V, U, N, C = [], [], [], []; COR = np.array([(0.5, 0.94), (0.05, 0.06), (0.95, 0.06)])
    for b in range(len(mid)):                                                # facets of the block run together into eight or nine big cuts, with ink where two cuts meet
        t, f = T[80 * b:80 * b + 80], fn[80 * b:80 * b + 80]; D = r.normal(size=(40, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); pick = [np.array([0.12, 0.99, 0.05])]
        for q in D:
            if len(pick) < 10 and max(q @ w for w in pick) < 0.62:
                pick.append(q)
        pick = np.array(pick); own = np.argmax(f @ pick.T, 1); tone = r.uniform(0.90, 1.10, len(pick)); edges = {}; ky = [[tuple(np.round(v * 100).astype(int)) for v in q] for q in t]
        for k in range(80):
            for e in range(3):
                edges.setdefault(frozenset((ky[k][e], ky[k][(e + 1) % 3])), []).append(k)
        for k in range(80):
            if not seen[80 * b + k]:
                continue
            ink = [len({own[w] for w in edges[frozenset((ky[k][e], ky[k][(e + 1) % 3]))]}) > 1 for e in range(3)]; s = sum(ink); o = (0, 1, 2) if s in (0, 3) else (lambda e: ((e + 2) % 3, e, (e + 1) % 3))(ink.index(True)) if s == 1 else (lambda e: ((e + 2) % 3, (e + 1) % 3, e) if ink[(e + 1) % 3] else ((e + 2) % 3, e, (e + 1) % 3))(next(e for e in range(3) if ink[e] and (ink[(e + 1) % 3] or ink[(e + 2) % 3])))
            q = pick[own[k]]; g = float(np.clip(q @ band, 0, 1)); lit = (0.55, 0.86, 1.22)[int(q[1] > -0.10) + int(q[1] > 0.50)] * tone[own[k]]; c = np.array([0.98, 0.93, 1.12]) * lit; c = c * (1 - g * 0.8) + np.array([1.60, 1.04, 0.44]) * g * 0.8; V += list(t[k][list(o)]); N += [f[k]] * 3; C += [c] * 3; U += list(art.uv(art.FACETS[s], COR[:, 0], COR[:, 1]))
    I = np.arange(len(V)).reshape(-1, 3); a = mesh(V, I, N, np.array(U), np.array(C)); S.put(a, "cut"); faces = []; n = 0; path = np.concatenate([G["spline"]([(x, 0.0, z) for x, z in q], ds=2.0)[:, [0, 2]] for q in G["PATHS"]])
    for j, c in enumerate(mid):
        t = T[80 * j:80 * j + 80]; hi = float(t[:, :, 1].max() - gy[80 * j:80 * j + 80].mean())
        if hi < 1.35 or j % 3 == 2:
            continue
        q = path[int(np.argmin(np.linalg.norm(path - c[[0, 2]], axis=1)))]; f = unit([q[0] - c[0], 0.0, q[1] - c[2]]); f = unit(f + UP * 0.18); rt = unit(np.cross(UP, -f)); u = np.cross(f, -rt); u = u if u[1] > 0 else -u; ext = np.ptp((t.reshape(-1, 3) - c) @ rt); s = min(ext * 0.74, hi * 0.98); yc = gy[80 * j:80 * j + 80].mean() + hi * 0.52; m2 = project(t, np.array([c[0], yc, c[2]]), rt, u, f, s, s, art.FACES[(n * 2) % 3], 0.035, 1.0)
        if m2 is not None:
            faces.append(m2); n += 1
    S.put(mf.concat(faces), "cut"); print("  stones: %d (%d old faces out), %d with a face, %d triangles" % (len(mid), gone, n, a.nt + sum(m.nt for m in faces)))


def dazzle(S):
    """Dazzle paint on the bunkers, the battery, the gate, the feet of the masts and the lightning rods. Only outsides."""
    G = S.G; out = []; MN = G["MN"]
    for it in S.items("conc"):
        m = it.mesh; T = m.P[m.I].astype(float); c = T.mean(1); fn = cross(m) * W3; fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9); k = np.zeros(len(c), bool); X, Y = np.zeros((len(c), 3)), np.zeros((len(c), 3)); X[:], Y[:] = [1, 0, 0], [0, 0, 1]

        def region(q, ax, az):
            k[q] = True; X[q], Y[q] = ax, az
        for (M, w, d, h) in G["BUNKERS"]:
            p = (c - M[:3, 3]) @ M[:3, :3]; n = fn @ M[:3, :3]; q = (np.abs(p[:, 0]) < w / 2 + 1.3) & (np.abs(p[:, 2]) < d / 2 + 1.3) & (p[:, 1] > -1.2) & (p[:, 1] < h + 0.9); inner = (np.abs(p[:, 0]) < w / 2 - 0.05) & (np.abs(p[:, 2]) < d / 2 - 0.05) & (p[:, 1] < h + 0.1) & (p[:, 1] > -0.1); region(q & ~inner, M[:3, 0], M[:3, 2])
        region((np.abs(np.abs(c[:, 0]) - 8.4) < 1.7) & (np.abs(c[:, 2] - 181) < 2.0) & (c[:, 1] > 34), [1, 0, 0], [0, 0, 1]); region((np.hypot(c[:, 0] - MN[0], c[:, 2] - MN[2]) < 5.6) & (np.abs(c[:, 1] - 43) < 3), [1, 0, 0], [0, 0, 1])
        for (x, z) in G["RODS"]:
            region((np.abs(c[:, 0] - x) < 2.0) & (np.abs(c[:, 2] - z) < 2.0), [1, 0, 0], [0, 0, 1])
        if not k.any():
            continue
        q = flat_faces(S.take(it, k)); X, Y, fn = np.repeat(X[k], 3, 0), np.repeat(Y[k], 3, 0), np.repeat(fn[k], 3, 0); p = q.P.astype(float); a, b, y = (p * X).sum(1), (p * Y).sum(1), p[:, 1]; nx, nz_ = np.abs((fn * X).sum(1)), np.abs((fn * Y).sum(1)); top = np.abs(fn[:, 1]) > 0.7; q.UV[:] = np.float32(np.where(top[:, None], np.stack([a, b], 1), np.where((nx > nz_)[:, None], np.stack([b, y], 1), np.stack([a, y], 1))) / 10.0); q.C[:, :3] = 1.12; out.append(weld(q))
    S.put(mf.concat(out), "dazzle"); print("  dazzle paint: %d triangles" % sum(m.nt for m in out))


def saucer(S):
    """The gray stem becomes a barber's pole, the bowl a parasol."""
    G = S.G; x, y0, z = G["MS"]; n = 20; ys = np.array([y0 + 3.0, y0 + 24, 116.5]); rs = np.array([5.0, 4.1, 3.4]); gone = 0
    for it in S.items("conc"):
        m = it.mesh; c = m.P[m.I].astype(float).mean(1); d = np.hypot(c[:, 0] - x, c[:, 2] - z); fn = cross(m) * W3; fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9); k = (d < 5.4) & (c[:, 1] > y0 + 3.0) & (c[:, 1] < 116.4)
        if k.any():
            gone += int(k.sum()); S.take(it, k)
        m = it.mesh; c = m.P[m.I].astype(float).mean(1); d = np.hypot(c[:, 0] - x, c[:, 2] - z); fn = cross(m) * W3; fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9); k = (d < 21) & (c[:, 1] > 118) & (c[:, 1] < 125.4) & (fn[:, 1] < -0.2)
        if k.any():
            q = flat_faces(S.take(it, k)); a = np.degrees(np.arctan2(c[k][:, 0] - x, c[k][:, 2] - z)) % 360; odd = np.floor(a / 18).astype(int) % 2; q.C[:, :3] = np.float32(np.repeat(np.where(odd[:, None], rgb(GOLD) * 1.05, rgb(VIOLET) * 1.05), 3, 0)); S.put(weld(q), "paint")
    R = lambda y: np.interp(y, ys, rs) + 0.03; STR = [(9.0, BONE), (0.7, INK), (6.0, VIOLET), (0.7, INK), (3.0, GOLD), (0.7, INK)]; rise = sum(q[0] for q in STR) * 1.0; P, N, C, I = [], [], [], []  # noqa: E731
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; b0, b1 = rise * i / n, rise * (i + 1) / n; y = ys[0] - 2 * rise; j = 0
        while y < ys[-1]:
            t, col = STR[j % len(STR)]; q = np.array([(a0, y + b0), (a1, y + b1), (a1, y + b1 + t), (a0, y + b0 + t)]); y += t; j += 1; q[:, 1] = np.clip(q[:, 1], ys[0], ys[-1])
            if np.ptp(q[:, 1]) < 0.02 or (abs(q[3, 1] - q[0, 1]) < 0.01 and abs(q[2, 1] - q[1, 1]) < 0.01):
                continue
            k = len(P); P += [(x + R(h) * math.sin(a), h, z + R(h) * math.cos(a)) for a, h in q]; N += [(math.sin(a), 0.02, math.cos(a)) for a, _ in q]; C += [rgb(col) * (1.0 if col != INK else 1.4)] * 4; I += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    m = weld(mesh(P, I, N, None, np.array(C))); S.put(m, "paint"); print("  the SAUCER's stem: %d triangles (%d gray ones out)" % (m.nt, gone))


def dishes(S):
    """Every dish gets a paint of its own: parasol, target, eye, whirl; backs in violet. Same triangles, same colliders."""
    G = S.G; n = 0; EAR = G["EAR"]; D = [(M, R, d, k) for k, (M, R, d) in enumerate(CAUGHT["dishes"])]; cols = [(RED, BONE), (GOLD, INK), (VIOLET, BONE), (RED, GOLD)]; br = 1.25
    for it in S.items("iron"):
        m = it.mesh; c = m.P[m.I].astype(float).mean(1); fn = cross(m) * W3; col = np.full((len(c), 3), np.nan)
        for (M, R, dep, j) in D:
            near = np.flatnonzero(np.linalg.norm(c - M[:3, 3], axis=1) < R * 1.2)
            if not len(near):
                continue
            p = (c[near] - M[:3, 3]) @ M[:3, :3]; f = fn[near] @ M[:3, :3]; t = np.hypot(p[:, 0], p[:, 2]) / R; y = dep * R * t ** 2; ok = (t < 0.99) & (np.abs(p[:, 1] - y) < 0.05 * R + 0.12) & (np.abs(p[:, 1] - y) < 0.45); face = ok & (f[:, 1] > 0) & (p[:, 1] > y - 0.10 * R * 0.3 - 0.03); back = ok & ~face & (f[:, 1] < 0); rings, seg = (4, 18) if R > 10 else (3, 15) if R > 4 else (2, 14 if R > 3 else 12); ri = np.minimum((t * rings).astype(int), rings - 1); si = np.floor((np.degrees(np.arctan2(p[:, 0], p[:, 2])) % 360) / 360 * seg).astype(int); a, b = cols[(j // 4 + j) % 4]; kind = j % 4; g = seg // 3 if seg % 2 else seg // 2
            if kind == 0:
                q = np.where(((si * (6 if seg % 3 == 0 else seg // 2) // seg) % 2)[:, None], rgb(a), rgb(b))
            elif kind == 1:
                q = np.array([rgb(v) for v in (a, b, INK, GOLD)])[(rings - 1 - ri) % 4]
            elif kind == 2:                                                  # an eye
                q = np.array([rgb(v) for v in (INK, GOLD, BONE, VIOLET)])[ri]
            else:
                q = np.where((((si + ri * 2) * 6 // seg) % 2)[:, None], rgb(a), rgb(b))
            col[near[face]] = q[face] * br; col[near[back]] = np.where(((si // max(1, seg // 6)) % 2)[:, None], [0.74, 0.50, 1.50], [0.30, 0.20, 0.62])[back]
        # the concrete ear is done below, with the same rings
        k = ~np.isnan(col[:, 0])
        if k.any():
            q = flat_faces(S.take(it, k)); q.C[:, :3] = np.float32(np.repeat(col[k], 3, 0)); q.UV[:] *= 0.5; S.put(weld(q), "iron"); n += int(k.sum())
    x, z = EAR; g = float(G["ground"](x, z)); d = np.array([math.sin(math.radians(G["BAND_AZ"])), 0.10, math.cos(math.radians(G["BAND_AZ"]))]); d = unit(d); o = np.array([x, g + 7.0, z]); e = 0
    for it in S.items("conc"):
        m = it.mesh; c = m.P[m.I].astype(float).mean(1) - o; a = c @ d; r = np.linalg.norm(c - a[:, None] * d, axis=1); fn = cross(m) * W3; k = (r < 7.4) & (np.abs(a + 1.2) < 2.4); k &= np.linalg.norm(c, axis=1) < 7.8; box = (np.abs(c @ np.cross(UP, d)) > 3.5) & (c[:, 1] < -1.5) & (a < -0.8) & (np.abs(fn).max(1) > 0.97 * np.linalg.norm(fn, axis=1)); k &= ~box
        if k.any():
            q = flat_faces(S.take(it, k)); f = (fn[k] @ d) > 0; col = np.array([rgb(v) for v in (INK, RED, BONE, GOLD)])[np.digitize(r[k], (2.4, 4.6, 6.2))] * 1.1; col[~f] = rgb(VIOLET) * 1.1; q.C[:, :3] = np.float32(np.repeat(col, 3, 0)); S.put(weld(q), "paint"); e += int(k.sum())
    print("  dishes: %d, %d faces painted, the ear %d" % (len(D), n, e)); so = CAUGHT["sofa"]
    for it in S.items("cloth"):                                              # the olive sofa
        q = np.hypot(it.mesh.P[:, 0] - so[0], it.mesh.P[:, 2] - so[2]) < 1.7; q &= np.abs(it.mesh.P[:, 1] - so[1] - 0.6) < 1.2; c = it.mesh.C[q, :3]; it.mesh.C[q, :3] = np.float32(np.array([1.0, 0.72, 0.10]) * (c.mean(1, keepdims=True) / 0.35)); print("  sofa: %d corners from olive to gold" % q.sum())


def coat(G):
    c1.coat(G); s, MAT, tg = G["s"], G["MAT"], G["tg"]; rev = cb.hashlib.sha1(open(art.__file__, "rb").read()).hexdigest()[:10]; tg.GENERATORS.update(rl3_sea=art.sea, rl3_slate=art.slate, rl3_dazzle=art.dazzle, rl3_sheet=art.sheet); G["paint_sky"] = lambda path, W=2048, H=1024: art.sky(path, G["BAND_AZ"], W, H)
    m = MAT["sea"]; m.gen, m.params, m.unshaded, m.normal, m.tile = "rl3_sea", dict(rev=rev), True, 0.0, 1.0; m = MAT["rock"]; print("  old slate: mean %s, tile %s, size %s" % (np.round(m.mean_albedo(), 3), m.tile, m.size)); m.gen, m.params, m.size, m.normal, m.tile = "rl3_slate", dict(rev=rev), 512, 0.0, 16.0; m._mean = None
    MAT["cut"] = mf.Material("cut_out_waves_decal", gen="rl3_sheet", params=dict(rev=rev), tile=1.0, size=1024, normal=0.0, unshaded=True, transparency="cutout", alpha_cutoff=0.5); MAT["dazzle"] = mf.Material("dazzle_paint_concrete", gen="rl3_dazzle", params=dict(rev=rev), tile=1.0, size=512, normal=0.0, roughness=0.85); G["UNLIT"] = tuple(G["UNLIT"]) + ("cut",)
    S = Scene(G); sea(S); hermit(S); stones(S); dazzle(S); saucer(S); dishes(S); G["GEO_LIMIT"] += max(0, S.b); G["TRI_BUDGET"] = 147000; print("  third coat: %+d triangles, %+.0f KiB" % (S.t, S.b / 1024)); coat.S = S
    if DRY:
        vis = {}
        for it in s.items:
            if it.visible:
                vis[s.mats[it.mat].name] = vis.get(s.mats[it.mat].name, 0) + it.mesh.nt
        print("  dry: %d triangles in view, %s" % (sum(vis.values()), vis)); raise SystemExit("dry run ends here")


coat.early = early


def lod(r, P):
    """How much of the tile one meter is, for the builder's own picture maker."""
    d = np.hypot(P[:, 0], P[:, 2]); return REP / (2 * math.pi * np.maximum(d, 100.0)) if r["name"] == "storm_sea_water" else np.where(d < 240, 0.06, 0.012) if r["name"] == "cut_out_waves_decal" else 0.10 if r["name"] == "dazzle_paint_concrete" else 1.0


def shown(r, md, I, d):
    p = md.P[I].astype(float); return (np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) * d).sum(1) * W3 < 0 if r["name"] == "cut_out_waves_decal" else True


coat.lod, coat.shown = lod, shown


def trim(G, out):
    keep, small = [], cb.shrink; keep += [r["color"] for r in json.load(open(os.path.join(out, "map.json")))["materials"] if r["name"] == "storm_sea_water"]; cb.shrink = lambda o, files, size: small(o, [f for f in files if f not in keep], size); c1.trim(G, out); cb.shrink = small; small(out, [r["color"] for r in json.load(open(os.path.join(out, "map.json")))["materials"] if r["name"] == "brick_soot"], 256); mp = os.path.join(out, "map.json"); man = json.load(open(mp)); drop = set(); FLAT = {"storm_sea_water": 0.9, "cliff_slate_stone": 0.92, "cut_out_waves_decal": 0.9, "dazzle_paint_concrete": 0.85}
    for r in man["materials"]:
        if r["name"] in FLAT:
            for k in ("roughnessMap", "metallicMap", "occlusionMap", "normal"):
                drop.add(r.get(k) or ""); r[k] = ""
            r["roughness"], r["metallic"] = FLAT[r["name"]], 0.0
    json.dump(man, open(mp, "w"), separators=(",", ":")); used = {r.get(k) for r in man["materials"] for k in ("color", "normal", "roughnessMap", "metallicMap", "occlusionMap", "emissionMap")}
    for f in drop - used - {""}:
        os.remove(os.path.join(out, f))
    print("  third coat: textures %.1f MB, %d materials" % (cb.textures_mb(out), len(man["materials"])))


if __name__ == "__main__":
    args = list(sys.argv[1:]); draw = any(a.startswith("--draw=") for a in args); sys.argv = [sys.argv[0]] + (args if draw else ["--no-preview"] + [a for a in args if a == "--check"]); G = cb.run(SLUG, __file__, coat, trim, subs=[("set_environment(); assemble()", "COAT.early(globals()); set_environment(); assemble()"), ("lod = np.minimum(dist[g] * px * sc / cosv ** 0.5, 0.5)", "lod = np.minimum(dist[g] * px * sc * COAT.lod(r, P[g]) / cosv ** 0.5, 0.5)"), ('keep[g] = a[:, 3] * vc[g, 3] > r["alphaCutoff"]', 'keep[g] = (a[:, 3] * vc[g, 3] > r["alphaCutoff"]) & COAT.shown(r, md, I[g], d[q[g]])')]); look = [a for a in args if a.startswith("--look")]
    if look:
        only = look[0].partition("=")[2]; shots = [dict(q, width=960, height=540) for q in json.load(open(os.path.join(LANE, "shots.json")))["shots"] if not only or any(q["name"].startswith(o) for o in only.split(","))]; G["draw"](shots, 1.0)
