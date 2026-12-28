#!/usr/bin/env python3
"""RELAY outdoors, third coat: THE ANTENNA CHART. Runs coat_relay4.py (the storm, the hermit, the printed rooms) and prints the land under it (pages: coat_relay5_art.py):

  the heath    every mast sends: rings of signal round each of them, one color a station, cut where two stations meet
  the roads    a ribbon cable with three signals in it; plazas and crossings are targets
  the cliffs   shell layers that end in waves
  the rest     the masts striped, the sheds and containers with faces, the backs of the dishes, the hall, the bunkers in flat print
  the light    outdoors the baked grays give way to flat steps; inside, the light of the rooms stays exactly as it was

Only what is drawn changes; every collider stays (compare_play.py).
  coat_relay5.py [--dry] [--check]        put.py installs"""
import math
import os
import sys

import numpy as np

import coat_print as cp
import coat_relay3 as r3
import coat_relay4 as r4
import coat_relay5_art as art
import coatbase_b as cb
from coatkit_b import decimate, mf, nz, rgb

SLUG = "relay"; UP = r3.UP; DRY = "--dry" in sys.argv; r4.DRY = r3.DRY = False
INK = np.array([0.075, 0.045, 0.13]); BUDGET = 149900


# ================================================================================================= the stations: where they stand, how far they reach (weight), what color they are
def stops(*c):
    return np.array([rgb(q) for q in c])


R_AT = np.array([0.0, 14.0, 34.0, 62.0, 100.0])
STATIONS = [dict(name="needle", at=(12.0, -8.0), w=0.0, col=stops("#fff0b0", "#ffd84a", "#ffb52e", "#ff9238", "#ff7440")),
            dict(name="saucer", at=(-118.0, 62.0), w=600.0, col=stops("#ffe2f0", "#ffa0cc", "#ff78b4", "#e65cc0", "#b050c8")),
            dict(name="dome", at=(128.0, 84.0), w=0.0, col=stops("#7cf0b0", "#50e4b0", "#36d0ac", "#2ab4ac", "#2a92b4")),
            dict(name="crook", at=(-92.0, -86.0), w=0.0, col=stops("#f8ff80", "#e6f452", "#cdec48", "#aadc4e", "#74c468")),
            dict(name="harp", at=(122.0, -92.0), w=0.0, col=stops("#5cc0ff", "#40a4ff", "#3a90ff", "#4a7cfa", "#6466ec")),
            dict(name="ears", at=(24.0, 128.0), w=300.0, col=stops("#ffe8d0", "#ffb890", "#ff8a78", "#f4647c", "#c8509c"))]
PITCH = 16.0; CUTS = (16.0, 32.0, 64.0, 128.0)                               # one page outward; where the number of repeats may change
KNOBS = [((12.0, 40.0), 11.0, "#ff5aa0", 3), ((0.0, 166.0), 12.0, "#7a6cff", 3), ((-10.0, -126.0), 9.0, "#ff5aa0", 2)]


# ================================================================================================= cutting
def cut_field(T, A, d, eps=0.02):
    """Cuts triangles T (m, 3, 3) with attributes A along d = 0 (d: a value at every corner). The value itself travels along as the last attribute."""
    d = np.where(np.abs(d) < eps, 0.0, d); go = (d.min(1) < 0) & (d.max(1) > 0)
    if not go.any():
        return T, A
    g = np.flatnonzero(go); D = d[g]; s = np.sign(D); two = (s == 0).any(1); lone = np.where(two, np.argmin(np.abs(s), 1), np.argmax(s * -np.sign(s.sum(1, keepdims=True)), 1)); r = np.stack([lone, (lone + 1) % 3, (lone + 2) % 3], 1); k = np.arange(len(g))[:, None]; P, B, D = T[g][k, r], A[g][k, r], D[k, r]

    def mix(i, j, q):
        t = (D[q, i] / (D[q, i] - D[q, j]))[:, None]; return P[q, i] + (P[q, j] - P[q, i]) * t, B[q, i] + (B[q, j] - B[q, i]) * t
    oT, oA = [T[~go]], [A[~go]]; q = np.flatnonzero(two)
    if len(q):
        p, b = mix(1, 2, q); oT += [np.stack([P[q, 0], P[q, 1], p], 1), np.stack([P[q, 0], p, P[q, 2]], 1)]; oA += [np.stack([B[q, 0], B[q, 1], b], 1), np.stack([B[q, 0], b, B[q, 2]], 1)]
    q = np.flatnonzero(~two)
    if len(q):
        p, b = mix(0, 1, q); w, e = mix(0, 2, q); oT += [np.stack([P[q, 0], p, w], 1), np.stack([p, P[q, 1], P[q, 2]], 1), np.stack([p, P[q, 2], w], 1)]; oA += [np.stack([B[q, 0], b, e], 1), np.stack([b, B[q, 1], B[q, 2]], 1), np.stack([b, B[q, 2], e], 1)]
    return np.concatenate(oT), np.concatenate(oA)


def part(T, A, sel, fn):
    """fn(T, A) on the chosen triangles only."""
    a, b = fn(T[sel], A[sel]); return np.concatenate([T[~sel], a]), np.concatenate([A[~sel], b])


def halve(T, A, limit):
    """Cuts the longest edge in the middle until no edge at the middle of a triangle is longer than limit(center)."""
    for _ in range(8):
        L = np.linalg.norm(T - np.roll(T, -1, 1), axis=2); k = np.argmax(L, 1); go = L.max(1) > limit(T.mean(1))
        if not go.any():
            break
        g = np.flatnonzero(go); r = np.stack([k[g], (k[g] + 1) % 3, (k[g] + 2) % 3], 1); i = np.arange(len(g))[:, None]; P, B = T[g][i, r], A[g][i, r]; p, b = (P[:, 0] + P[:, 1]) / 2, (B[:, 0] + B[:, 1]) / 2
        T = np.concatenate([T[~go], np.stack([P[:, 0], p, P[:, 2]], 1), np.stack([p, P[:, 1], P[:, 2]], 1)]); A = np.concatenate([A[~go], np.stack([B[:, 0], b, B[:, 2]], 1), np.stack([b, B[:, 1], B[:, 2]], 1)])
    return T, A


# ================================================================================================= the roads
class Roads(object):
    def __init__(self, G):
        self.P = [np.asarray(mf.catmull_rom([(a, 0.0, b) for a, b in p], 6))[:, [0, 2]] for p in G["PATHS"]]; a, b, k, s = [], [], [], []
        for i, q in enumerate(self.P):
            L = np.linalg.norm(np.diff(q, axis=0), axis=1); keep = L > 1e-6; a.append(q[:-1][keep]); b.append(q[1:][keep]); k.append(np.full(keep.sum(), i)); s.append((np.r_[0, np.cumsum(L)][:-1])[keep])
        self.a, self.b, self.k, self.s = (np.concatenate(q) for q in (a, b, k, s)); d = self.b - self.a; self.L = np.linalg.norm(d, axis=1); self.t = d / self.L[:, None]

    def width(self, x, z):
        return 2.65 + 0.35 * nz.fbm2(x / 15.0, z / 15.0, 2, seed=73)

    def _far(self, X):
        """(points, segments): distance, place along the road, signed offset."""
        D = X[:, None] - self.a[None]; al = np.clip((D * self.t).sum(2), 0, self.L); off = D - al[..., None] * self.t; return np.linalg.norm(off, axis=2), self.s + (D * self.t).sum(2), self.t[:, 0] * D[..., 1] - self.t[:, 1] * D[..., 0]

    def dist(self, X):
        return np.concatenate([self._far(q)[0].min(1) for q in np.array_split(X, max(1, len(X) // 4000))]) if len(X) else np.zeros(0)

    def follow(self, T):
        """For triangles (m, 3, 2): along and across, measured on the road under the triangle's middle."""
        S, O = np.zeros(T.shape[:2]), np.zeros(T.shape[:2])
        for g in np.array_split(np.arange(len(T)), max(1, len(T) // 2000)):
            d, s, _ = self._far(T[g].mean(1)); j = d.argmin(1); own, at = self.k[j], s[np.arange(len(g)), j]
            for c in range(3):
                d, s, o = self._far(T[g, c]); d = np.where((self.k[None] == own[:, None]) & (np.abs(s - at[:, None]) < 9), d, 1e9); j = d.argmin(1); i = np.arange(len(g)); S[g, c], O[g, c] = s[i, j], o[i, j]
        return S, O

    def crossings(self, taken):
        """Where one road runs into another, outside the plazas."""
        out = []
        for i, p in enumerate(self.P):
            for e in (p[0], p[-1]):
                q = self.k != i; D = e - self.a[q]; al = np.clip((D * self.t[q]).sum(1), 0, self.L[q]); w = np.linalg.norm(D - al[:, None] * self.t[q], axis=1); j = int(w.argmin()); d = float(w[j]); e = self.a[q][j] + al[j] * self.t[q][j]
                if d < 7 and all(np.hypot(*(e - c)) > r + 2 for c, r in taken + [(o, 4) for o in out]):
                    out.append(e)
        for i in range(len(self.a)):                                          # and where they cross in the middle
            for j in range(i):
                if self.k[i] != self.k[j]:
                    M = np.stack([self.t[i], -self.t[j]], 1)
                    if abs(np.linalg.det(M)) > 0.1:
                        u, v = np.linalg.solve(M, self.a[j] - self.a[i])
                        if 0 <= u <= self.L[i] and 0 <= v <= self.L[j]:
                            e = self.a[i] + u * self.t[i]
                            if all(np.hypot(*(e - c)) > r + 2 for c, r in taken + [(o, 5) for o in out]):
                                out.append(e)
        return out


# ================================================================================================= the land
def pages(G):
    import hashlib
    MAT, tg, s = G["MAT"], G["tg"], G["s"]; m, d = MAT["ply"], MAT["dial"]; old = np.array(m.mean_albedo()); m.gen, m.params, m.size, m.tile, m.normal = d.gen, dict(d.params, seed=9), d.size, d.tile, 0.0; m._mean = None; k = old / np.array(m.mean_albedo())     # the deck boards of the dome serve all boards; indoors they keep their tone
    for it in s.items:
        if it.visible and s.mats[it.mat] is m:
            it.mesh.C[:, :3] *= np.float32(k)
    coat.board = float(k.max()); print("  boards: old mean %s, times %s" % (np.round(old, 2), np.round(k, 2))); code = open(art.__file__).read()
    for key, page, tile in (("moor", "rings", 1.0), ("path", "road", 1.0), ("rock", "strata", 1.0), ("brick", "brick", 4.5), ("conc", "conc", 6.0), ("iron", "iron", 3.0), ("roof", "roof", 5.0)):
        fn, size = art.PAGES[page]; m = MAT[key]; tg.GENERATORS["rl5_" + page] = art.generator(page); m.gen, m.params, m.size, m.tile, m.normal = "rl5_" + page, dict(rev=hashlib.sha1(code.encode()).hexdigest()[:10]), max(size), tile, 0.0; m._mean = None
    return code


def smooth_ny(m):
    """How level the ground is at every corner, the same for all triangles that meet there."""
    fn = np.cross(m.P[m.I[:, 1]].astype(float) - m.P[m.I[:, 0]], m.P[m.I[:, 2]].astype(float) - m.P[m.I[:, 0]]) * r3.W3; _, inv = np.unique(np.round(m.P * 200).astype(np.int64), axis=0, return_inverse=True); inv = inv.reshape(-1); N = np.zeros((inv.max() + 1, 3))
    for c in range(3):
        np.add.at(N, inv[m.I[:, c]], fn)
    return (N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9))[inv]


def one_skin(items):
    """The pieces of the land as one mesh with one corner a place; which piece a triangle came from."""
    P = np.concatenate([it.mesh.P[it.mesh.I].reshape(-1, 3) for it in items]).astype(float); _, first, inv = np.unique(np.round(P * 200).astype(np.int64), axis=0, return_index=True, return_inverse=True); I = inv.reshape(-1, 3); ok = (I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2]); m = mf.Mesh(P[first], I[ok], np.zeros((len(first), 3)), np.zeros((len(first), 2))); m.N[:] = np.float32(smooth_ny(m)); return m


def slimmer(T, A, tol):
    """Loose triangles -> fewer of them; their outline stays."""
    P = T.reshape(-1, 3); _, first, inv = np.unique(np.round(P * 500).astype(np.int64), axis=0, return_index=True, return_inverse=True); I = inv.reshape(-1, 3); ok = (I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2]); m = decimate(mf.Mesh(P[first], I[ok], A.reshape(-1, 3)[first], np.zeros((len(first), 2))), tol); return m.P[m.I].astype(float), m.N[m.I].astype(float)


def ledges(T, top, least=160.0):
    """Level patches too small to print on: they stay part of the cliff."""
    g = np.flatnonzero(top); _, inv = np.unique(np.round(T[g].reshape(-1, 3) * 100).astype(np.int64), axis=0, return_inverse=True); I = inv.reshape(-1, 3); lab = np.arange(I.max() + 1)
    while True:
        new = lab.copy(); np.minimum.at(new, I.ravel(), np.repeat(lab[I].min(1), 3)); new = new[new]
        if (new == lab).all():
            break
        lab = new
    a = np.linalg.norm(np.cross(T[g, 1] - T[g, 0], T[g, 2] - T[g, 0]), axis=1) / 2; k = lab[I[:, 0]]; size = np.bincount(k, a, len(lab)); r = np.zeros(len(T), bool); r[g] = size[k] < least; return r


def land(S):
    G = S.G; MAT = S.MAT; by = {k: [it for it in S.items(k) if id(it) in G["SHELL"]][0] for k in ("moor", "path", "rock")}; n0 = sum(it.mesh.nt for it in by.values()); b0 = sum(cb.size_of([it.mesh])[1] for it in by.values())
    m = one_skin([by["moor"], by["path"], by["rock"]]); n1 = m.nt; m = decimate(m, 0.17); n2 = m.nt; T, A = m.P[m.I].astype(float), m.N[m.I].astype(float)                 # attributes: the normal
    level = lambda T, A: np.minimum(A[..., 1] / np.maximum(np.linalg.norm(A, axis=2), 1e-9) - 0.63, (T[..., 1] - 5.0) / 8.0)                                               # noqa: E731
    T, A = cut_field(T, A, level(T, A)); top = level(T, A).mean(1) > 0; top &= ~ledges(T, top); crag, cragN = slimmer(T[~top], A[~top], 0.5); T, A = T[top], A[top]; roads = Roads(G); xz = lambda T: T[:, :, [0, 2]]                    # noqa: E731
    say = lambda w, *n: print("    %-10s %s" % (w, " ".join("%d" % q for q in n)), flush=True); say("level", len(T), len(crag))                                        # noqa: E731
    # ------------------------------------------------ roads and plazas
    knobs = KNOBS + [((float(e[0]), float(e[1])), 4.4, "#ffd23c", 1) for e in roads.crossings([(np.array(c), r) for c, r, _, _ in KNOBS])]
    gap = lambda t: (roads.width(t[..., 0].ravel(), t[..., 2].ravel()) - roads.dist(t[..., [0, 2]].reshape(-1, 2))).reshape(t.shape[:2])                                   # noqa: E731
    for size in (16.0, 5.6):                                                  # a big flat triangle can reach into the road from far away
        L = np.linalg.norm(T - np.roll(T, -1, 1), axis=2).max(1); near = roads.dist(T.mean(1)[:, [0, 2]]) < 3.2 + 0.67 * L; T, A = part(T, A, near, lambda t, a: halve(t, a, lambda c: np.full(len(c), size)))
    mid = roads.dist(T.mean(1)[:, [0, 2]]); near = mid < 9; g = np.zeros((len(T), 4)); g[near, :3] = gap(T[near]); g[near, 3] = 2.5 - mid[near]; hit = near & ((np.sign(g).min(1) != np.sign(g).max(1)) | (np.abs(g).min(1) < 0.7)); T, A = part(T, A, hit, lambda t, a: halve(t, a, lambda c: np.full(len(c), 3.4)))      # only what the edge of the road runs through gets smaller
    near = roads.dist(T.mean(1)[:, [0, 2]]) < 7; T, A = part(T, A, near, lambda t, a: cut_field(t, a, gap(t), 0.16)); own = np.full(len(T), -1)
    for i, (c, r, _, _) in enumerate(knobs):
        c = np.array(c); f = lambda t, q: np.hypot(t[..., 0] - c[0], t[..., 2] - c[1]) - q                                                                                   # noqa: E731
        L = np.linalg.norm(T - np.roll(T, -1, 1), axis=2).max(1); g = f(T, r); hit = ((g.min(1) < 0) & (g.max(1) > -0.5)) | (np.abs(f(T.mean(1), r)) < 0.3 * L); T, A = part(T, A, hit, lambda t, a: halve(t, a, lambda q: np.full(len(q), max(2.0, r * 0.34))))
        for q in (r, r - 0.34):
            hit = np.abs(f(T.mean(1), q)) < 12; T, A = part(T, A, hit, lambda t, a: cut_field(t, a, f(t, q), 0.03))
    mid = T.mean(1)[:, [0, 2]]; own = np.full(len(T), -1); d = roads.dist(mid); near = d < 8; g = np.full(len(T), -1.0); g[near] = gap(T[near]).mean(1); road = near & ((g > 0) | (d < roads.width(mid[:, 0], mid[:, 1]) - 0.6))
    for i, (c, r, _, _) in enumerate(knobs):
        own[np.hypot(mid[:, 0] - c[0], mid[:, 1] - c[1]) < r] = i
    road &= own < 0; RT, RA = halve(T[road], A[road], lambda q: np.full(len(q), 4.2)); k = own >= 0; KT, KA, KO = T[k], A[k], own[k]; k = ~road & (own < 0); T, A = T[k], A[k]
    say("roads", len(RT), len(KT), len(T))
    # ------------------------------------------------ the stations and their borders
    C = np.array([q["at"] for q in STATIONS]); W = np.array([q["w"] for q in STATIONS]); reach = lambda X: ((X[..., None, :] - C) ** 2).sum(-1) - W                                              # noqa: E731
    q = np.sort(reach(T.mean(1)[:, [0, 2]]), 1); L = np.linalg.norm(T - np.roll(T, -1, 1), axis=2).max(1); T, A = part(T, A, (q[:, 2] - q[:, 0]) / 300.0 < 0.7 * L, lambda t, a: halve(t, a, lambda c: np.full(len(c), 5.0)))                     # where three stations meet
    for i in range(len(C)):
        for j in range(i):
            d = C[j] - C[i]; L = np.linalg.norm(d); n = d / L; c = ((C[j] @ C[j] - W[j]) - (C[i] @ C[i] - W[i])) / (2 * L)
            for w in (-0.24, 0.24):
                o = np.argsort(reach(T.mean(1)[:, [0, 2]]), 1)[:, :2]; sel = (np.sort(o, 1) == sorted((i, j))).all(1); T, A, _ = cp.cross_line(T, A, n, c + w, sel, 0.02)
    q = np.sort(reach(T.mean(1)[:, [0, 2]]), 1); o = np.argsort(reach(T.mean(1)[:, [0, 2]]), 1)[:, :2]; line = (q[:, 1] - q[:, 0]) / (2 * np.linalg.norm(C[o[:, 0]] - C[o[:, 1]], axis=1)) < 0.24; who = o[:, 0]
    say("borders", line.sum(), (~line).sum())
    P, N, U, K = [], [], [], []; ang = lambda t, c: np.arctan2(t[..., 0] - c[0], t[..., 2] - c[1])                                                                                      # noqa: E731

    def polar(t, c, count):
        a0 = ang(t.mean(1), c)[:, None]; a = a0 + (ang(t, c) - a0 + math.pi) % (2 * math.pi) - math.pi; v = a / (2 * math.pi) * count; return v - np.floor(v.min(1, keepdims=True))
    for z, st in enumerate(STATIONS):
        c = np.array(st["at"]); t, a = T[(who == z) & ~line], A[(who == z) & ~line]; rad = lambda t: np.hypot(t[..., 0] - c[0], t[..., 2] - c[1])                                          # noqa: E731
        c0 = len(t); t, a = halve(t, a, lambda q: np.maximum(1.9, np.sqrt(1.9 * np.hypot(q[:, 0] - c[0], q[:, 2] - c[1])))); c1 = len(t)
        for R in CUTS:
            t, a = cut_field(t, a, rad(t) - R, 0.03)
        say(st["name"], c0, c1, len(t)); r = rad(t); rm = r.mean(1); rung = np.digitize(rm, CUTS); count = np.array([3, 9, 18, 36, 72])[rung][:, None]; u = r / PITCH; u = u - np.floor(u.min(1, keepdims=True) + 1e-3); P.append(t); N.append(a); U.append(np.stack([u, polar(t, c, count)], 2)); K.append(np.stack([np.interp(r, R_AT, st["col"][:, e]) for e in range(3)], 2))
    t = T[line]; P.append(t); N.append(A[line]); U.append(np.full(t.shape[:2] + (2,), 0.5)); K.append(np.broadcast_to(INK, t.shape).copy())
    for i, (c, r, col, count) in enumerate(knobs):
        t, a = KT[KO == i], KA[KO == i]; c = np.array(c); d = np.hypot(t[..., 0] - c[0], t[..., 2] - c[1]); P.append(t); N.append(a); rim = d.mean(1) > r - 0.34; u = np.clip(d / r, 0, 1) * (1.0 if r > 6 else 0.28); U.append(np.stack([u, polar(t, c, count)], 2)); f = np.clip(d / r, 0, 1)[..., None]; k = rgb("#fff2c0") * (1 - f) + rgb(col) * f; k[rim] = INK; K.append(k)
    P, N, U, K = (np.concatenate(q) for q in (P, N, U, K)); steep = N[..., 1:2] / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); K *= np.interp(steep, [0.62, 0.86], [0.80, 1.0]); at = [len(P), len(RT), len(crag)]
    ss, oo = roads.follow(xz(RT)); hw = roads.width(RT[..., 0].ravel(), RT[..., 2].ravel()).reshape(oo.shape); ru = ss / art.ROAD[0]; RU = np.stack([ru - np.floor(ru.min(1, keepdims=True)), (3.0 + np.clip(oo / hw, -1.02, 1.02) * 2.5) / 6.0], 2)
    # ------------------------------------------------ the cliffs: layers by height, waves along the wall; where the wall turns the layers slip, as real ones do
    fn = np.cross(crag[:, 1] - crag[:, 0], crag[:, 2] - crag[:, 0]) * r3.W3; fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9); a = np.where((np.abs(fn[:, 0]) > np.abs(fn[:, 2]))[:, None], crag[..., 2], crag[..., 0]) / art.STRATA[0]; y = crag[..., 1]; CU = np.stack([a - np.floor(a.min(1, keepdims=True)), (y + 6.0 + 3.2 * nz.fbm2(crag[..., 0].ravel() / 48.0, crag[..., 2].ravel() / 48.0, 2, seed=31).reshape(y.shape)) / art.STRATA[1]], 2)
    g = np.interp(y, [0, 6, 20, 40, 52], [0.55, 0.72, 0.90, 1.08, 1.16])[..., None]; CC = np.array([1.0, 1.0, 1.06]) * g; sun = np.clip(fn @ G["moon_dir"](), 0, 1)[:, None, None]; CC = CC * (1 - 0.6 * sun) + np.array([1.45, 1.05, 0.75]) * g * 0.6 * sun; CN = np.repeat(fn[:, None], 3, 1)
    A3 = np.concatenate([np.concatenate([n, u, k], 2) for n, u, k in ((N, U, K), (RA, RU, np.ones(RT.shape)), (CN, CU, CC))]); allT = np.concatenate([P, RT, crag]); kind = np.repeat([0.0, 1.0, 2.0], at)[:, None, None] * np.ones((1, 3, 1)); n3 = len(allT); allT, A3 = cp.seal(allT, np.concatenate([A3, kind], 2)); kind = np.round(A3[:, 0, 8]).astype(int)
    for q, key in enumerate(("moor", "path", "rock")):
        k = kind == q; n = A3[k][..., :3]; n = n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); it = by[key]; it.mesh = r3.orient(soup(allT[k], n, A3[k][..., 3:5], A3[k][..., 5:8]))
    n4 = sum(it.mesh.nt for it in by.values()); S.t += n4 - n0; S.b += sum(cb.size_of([it.mesh])[1] for it in by.values()) - b0
    print("  land: %d triangles, one skin %d, slimmed %d, cut %d, sealed %d = rings %d, roads %d, cliffs %d; knobs %d" % (n0, n1, n2, n3, n4, *(by[k].mesh.nt for k in ("moor", "path", "rock")), len(knobs)))


def soup(T, N, uv, col):
    P = T.reshape(-1, 3); K = np.concatenate([np.round(P / 1e-3), np.round(N.reshape(-1, 3) * 50), np.round(uv.reshape(-1, 2) * 4096), np.round(col.reshape(-1, 3) * 255)], 1).astype(np.int64); _, first, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); I = inv.reshape(-1, 3); p = P[first]; I = I[np.linalg.norm(np.cross(p[I[:, 1]] - p[I[:, 0]], p[I[:, 2]] - p[I[:, 0]]), axis=1) > 2e-5]; m = mf.Mesh(P[first], I, N.reshape(-1, 3)[first], uv.reshape(-1, 2)[first]); m.C[:, :3] = np.float32(col.reshape(-1, 3)[first]); return m


def bolts(S):
    """The burned ferns of the bolts that missed go; the Needle, the rods and the animals keep theirs."""
    G = S.G; keep = [(G[k][0], G[k][2], 34.0) for k in ("MN",)] + [(x, z, 15.0) for x, z in G["RODS"]]; n = 0
    for it in S.items("struck"):
        m = it.mesh; c = m.P[m.I].astype(float).mean(1); u = m.UV[m.I].mean(1); gone = u[:, 0] < 0.5
        for (x, z, r) in keep:
            gone &= np.hypot(c[:, 0] - x, c[:, 2] - z) > r
        n += int(gone.sum()); S.take(it, gone)
    print("  bolts that missed: %d triangles out" % n)


# ================================================================================================= faces, cut from paper
HULLS = ["#ff4f4a", "#3f8cff", "#ffc62e", "#22c9a0", "#ff6fb4", "#9a6cff"]; NIGHT, CREAM_, GOLD_, HOT_, SEA_ = "#1a1036", "#fff3d6", "#ffd23c", "#ff4a3d", "#2fe0c0"; BOXES = []; HUTS_ = []


def cut(center, facing, line=0.07, step=0.014, q=0.7):
    c = cp.Cut(center, facing); c.LINE, c.STEP, c.q = line, step, q; return c


def eye(c, x, y, r, iris=GOLD_, look=(0.0, 0.0), lid=None, tilt=0.0, open_=0.3):
    c.disc(x, y, r, CREAM_); c.disc(x + look[0] * r * 0.4, y + look[1] * r * 0.4, r * 0.56, iris, 0.0, up=0); z = c.z; c.z += c.STEP * 2; c.disc(x + look[0] * r * 0.5, y + look[1] * r * 0.5, r * 0.27, NIGHT, 0.0, up=0); c.z += c.STEP * 1.5
    if lid:
        c.lid(x, y, r, lid, open_, tilt)
    c.z = z + c.STEP * 4


def jaw(c, x, y, w, h, n, sharp=True, back="#7a1030"):
    """An open mouth with a row of teeth above and below."""
    k = 0.5 * h; c.shape([(x - w / 2, y + k * 0.7), (x - w / 2 + 0.12, y + k), (x + w / 2 - 0.12, y + k), (x + w / 2, y + k * 0.7), (x + w / 2 - 0.25, y - k * 0.7), (x + w / 2 - 0.6, y - k), (x - w / 2 + 0.6, y - k), (x - w / 2 + 0.25, y - k * 0.7)], back); z = c.z
    for s, m in ((1, n), (-1, n - 1)):
        a, b = x - w / 2 + (0.10 if s > 0 else 0.42), x + w / 2 - (0.10 if s > 0 else 0.42); d = (b - a) / m
        for i in range(m):
            u = a + d * (i + 0.5); H = h * (0.50 if s > 0 else 0.36) * (1.0, 0.84, 1.1)[i % 3]; v = y + s * k * 0.96; c.flat([(u - d * 0.46, v), (u + d * 0.46, v), (u, v - s * H)] if sharp else [(u - d * 0.44, v), (u + d * 0.44, v), (u + d * 0.40, v - s * H), (u - d * 0.40, v - s * H)], CREAM_, z)
    c.z = z + c.STEP


def box_face(c, kind, body, w=5.92, h=2.40):
    """The long side of a container."""
    dark = tuple(np.clip(rgb(body) * [0.74, 0.60, 0.80], 0, 1)); c.shape([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], body, 0.0)
    for k in range(6):
        x = -w / 2 + w * (k + 0.5) / 6; c.flat([(x - 0.17, -h / 2), (x + 0.17, -h / 2), (x + 0.17, h / 2), (x - 0.17, h / 2)], dark, c.z)
    c.z += c.STEP
    if kind == 0:                                                             # grins
        jaw(c, 0.25, -0.46, 4.2, 1.15, 8); eye(c, -1.35, 0.55, 0.58, SEA_, (0.5, -0.4), body, -14, 0.35); eye(c, 1.45, 0.62, 0.42, GOLD_, (-0.4, -0.5))
    elif kind == 1:                                                           # listens
        eye(c, -1.55, 0.02, 0.98, HOT_, (0.45, 0.1), body, 10, 0.55); p = [(0.0, 0.0), (0.42, 0.0), (0.62, 0.62), (0.92, -0.80), (1.22, 0.86), (1.50, -0.46), (1.72, 0.0), (2.6, 0.0)]; c.stroke(p, 0.30, NIGHT); c.z += c.STEP; c.stroke(p, 0.13, GOLD_); c.z += c.STEP
    elif kind == 2:                                                           # sleeps
        for x, r in ((-1.75, 0.62), (0.05, 0.62)):
            c.disc(x, 0.18, r, dark); c.stroke([(x - r * math.cos(a), 0.18 - r * 0.55 * math.sin(a)) for a in np.linspace(0, math.pi, 7)], 0.13, NIGHT); c.z += c.STEP
        c.disc(-0.85, -0.72, 0.26, NIGHT, 0.0); [c.stroke([(1.2 + 0.42 * k + (0.18 + 0.06 * k) * math.cos(a), 0.15 * k + (0.42 + 0.16 * k) * math.sin(a)) for a in np.linspace(-1.0, 1.0, 6)], 0.12, CREAM_) for k in range(3)]; c.z += c.STEP
    else:                                                                     # two loudspeakers and a keyboard
        for x, k in ((-1.95, SEA_), (1.95, HOT_)):
            c.disc(x, 0.12, 0.90, NIGHT, 0.0); c.disc(x, 0.12, 0.76, k, 0.0); c.disc(x, 0.12, 0.40, CREAM_, 0.06); c.disc(x + 0.08, 0.06, 0.17, NIGHT, 0.0)
        jaw(c, 0.0, -0.30, 1.9, 0.95, 5, False)
    [c.flat(q, NIGHT, c.z) for q in ([(-w / 2, h / 2 - 0.10), (w / 2, h / 2 - 0.10), (w / 2, h / 2), (-w / 2, h / 2)], [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h / 2 + 0.10), (-w / 2, -h / 2 + 0.10)], [(-w / 2, -h / 2), (-w / 2 + 0.10, -h / 2), (-w / 2 + 0.10, h / 2), (-w / 2, h / 2)], [(w / 2 - 0.10, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (w / 2 - 0.10, h / 2)])]


def faces(S):
    G = S.G; out = []; t0 = S.t; gone = 0; solid = G["solid_bvh"]; at = G["at"]
    for n, (x, y, z, yaw, L) in enumerate(BOXES):                             # ------------ containers: the ribs give way to a face
        M = at(x, y, z, yaw); hull = HULLS[(n * 5 + n // 6) % 6]; S.hulls.append((M, L, rgb(hull)))
        for it in S.items("iron"):
            c = (it.mesh.P[it.mesh.I].astype(float).mean(1) - M[:3, 3]) @ M[:3, :3]; k = (np.abs(np.abs(c[:, 0]) - 1.24) < 0.045) & (np.abs(c[:, 2]) < L / 2) & (c[:, 1] > 0.1) & (c[:, 1] < 2.5) & (np.abs(c[:, 0]) > 1.2205)
            if k.any():
                gone += int(k.sum()); S.take(it, k)
        for q in (-1, 1):
            f = M[:3, :3] @ np.array([q, 0, 0.0]); o = M[:3, 3] + M[:3, :3] @ np.array([q * 1.232, 1.3, 0.0]); t, tri, _, _ = solid.intersect(np.array([o + f * 0.15]), np.array([f]), 1.2)
            if tri[0] >= 0:
                continue
            if any((((((it.mesh.P[it.mesh.I].astype(float).mean(1) - o) @ f) ** 2 < 0.02) & (np.linalg.norm(it.mesh.P[it.mesh.I].astype(float).mean(1) - o, axis=1) < 2.6)).any()) for it in S.items("mural")):
                continue                                                      # a poster hangs there already
            c = cut(o, f); box_face(c, (n + (q > 0) * 2 + n // 4) % 4, hull, L - 0.18); out.append(c.mesh())
    n1 = sum(m.nt for m in out); MD, LA = G["MD"], G["LAMP_AT"]; mid = np.array([12.0, 0.0, 10.0])
    for k, (x, z, yaw) in enumerate(G["HUTS"]):                               # ------------ the huts are whales: teeth round the way in, eyes above it
        M = at(x, G["HUT_Y"][k], z, yaw); R, L = 3.4, 10.0; lip = ("#ff7a4a", "#5fb4ff", "#ffd23c", "#4fdc8c")[k]
        for q in (-1, 1):
            f = M[:3, :3] @ np.array([0, 0, 1.0 * q]); c = cut(M[:3, 3] + M[:3, :3] @ np.array([0, 0.1, q * (L / 2 + 0.23)]), f); a = np.linspace(0, math.pi, 12); e = lambda r: [(r * math.cos(v), r * math.sin(v)) for v in a]                                   # noqa: E731
            c.stroke(e(R + 0.02), 0.78, NIGHT); c.z += c.STEP; c.stroke(e(R + 0.04), 0.56, lip); c.z += c.STEP
            for i in range(11):
                v = math.pi * (i + 0.5) / 11; d, h = np.array([math.cos(v), math.sin(v)]), np.array([-math.sin(v), math.cos(v)]) * 0.36; H = (0.95, 0.70)[i % 2]; b = d * (R - 0.16); c.flat([tuple(b - h * 1.22), tuple(b + h * 1.22), tuple(d * (R - 0.32 - H))], NIGHT, c.z); c.flat([tuple(b - h), tuple(b + h), tuple(d * (R - 0.18 - H))], CREAM_, c.z + c.STEP)
            c.z += c.STEP * 3; eye(c, -1.45, R + 0.75, 0.62, HOT_, (0.4, -0.4), lip, 12, 0.35); eye(c, 1.45, R + 0.75, 0.62, HOT_, (-0.4, -0.4), lip, -12, 0.35); out.append(c.mesh())
    n2 = sum(m.nt for m in out)
    d = r3.unit((mid - np.array(MD)) * [1, 0, 1])                             # ------------ the dome is a jellyfish: it looks at the Needle
    for a, r in ((-23, 3.3), (23, 3.3)):
        w = math.radians(a); h = np.array([d[0] * math.cos(w) - d[2] * math.sin(w), 0, d[0] * math.sin(w) + d[2] * math.cos(w)]); c = cut(np.array([MD[0], 121.6, MD[2]]) + h * 13.55, h + UP * 0.30, 0.34, 0.06, 0.9); eye(c, 0, 0, r, HOT_, (-0.25 * np.sign(a), -0.35), "#1fb89a", -10 * np.sign(a), 0.30); out.append(c.mesh())
    c = cut(np.array([MD[0], 118.4, MD[2]]) + d * 14.0, d, 0.25, 0.06, 0.9); jaw(c, 0, 0, 7.4, 2.3, 9); out.append(c.mesh())
    for d in (r3.unit((mid - LA) * [1, 0, 1]), r3.unit((np.array([-205.0, 0, -545.0]) - LA) * [1, 0, 1])):                                                                            # ------------ the lighthouse has one eye for the island and one for the hermit
        c = cut(np.array([LA[0], LA[1] + 9.6, LA[2]]) + d * 4.0, d, 0.16, 0.04, 0.9); eye(c, 0, 0, 2.05, SEA_, (0.0, -0.2), HOT_, 0, 0.35); c.o = np.array([LA[0], LA[1] + 4.2, LA[2]]) + d * 4.3; c.z = 0.0; jaw(c, 0, 0, 3.6, 1.5, 6); out.append(c.mesh())
    x, z, y = 135.0, -4.0, 41.0                                               # ------------ the chimney of the hall has swallowed something
    for d in (r3.unit((mid - [x, 0, z]) * [1, 0, 1]), r3.unit((np.array(G["MB"]) - [x, 0, z]) * [1, 0, 1])):
        p0 = np.array([x, y + 21.0, z]); t, tri, _, _ = solid.intersect(np.array([p0 + d * 12]), np.array([-d]), 12.0); R = 12 - float(t[0]) if tri[0] >= 0 else 2.4; c = cut(p0 + d * (R + 0.12), d, 0.14, 0.04, 0.9); eye(c, -0.95, 1.5, 0.92, GOLD_, (0.3, 0.3)); eye(c, 1.0, 1.7, 0.70, GOLD_, (-0.3, 0.4)); jaw(c, 0, -1.0, 3.1, 2.1, 5, False); out.append(c.mesh())
    m = mf.concat(out); S.put(m, "glow"); print("  faces: %d containers %d, %d huts %d, the big ones %d triangles; %d ribs out" % (len(BOXES), n1, len(G["HUTS"]), n2 - n1, m.nt - n2, gone))


def crab_shells(S0, put0):
    """The boulders in the colors of crab shells, one color a stone."""
    m = r3.CAUGHT["stones"]; mids = m.P[m.I].astype(float).reshape(-1, 240, 3).mean(1); cols = np.array([rgb(q) for q in ("#ff7a52", "#2fc4b4", "#ffc83c", "#ff7eb6", "#8f7cff")])

    def put(mesh, key, **kw):
        if key == "cut" and len(mesh.P) == 3 * mesh.nt and not getattr(S0, "shelled", False):
            S0.shelled = True; c = mesh.P.astype(float); j = np.concatenate([((q[:, None] - mids[None]) ** 2).sum(2).argmin(1) for q in np.array_split(c, 40)]); C = mesh.C[:, :3].astype(float); v = C.mean(1, keepdims=True); v = np.where(v > 1.02, 1.55, np.where(v > 0.70, 1.22, 0.84)); mesh.C[:, :3] = np.float32(cols[j % 5] * v)
        return put0(mesh, key, **kw)
    return put


# ================================================================================================= the light outdoors
def before(S):
    G = S.G; dark = {G["MAT"][k].name for k in G["UNLIT"] if k in G["MAT"]}; S.raw = {id(it): it.mesh.C[:, :3].copy() for it in S.s.items if it.visible and S.s.mats[it.mat].name not in dark and it.mesh.nt}


ROOMS = ("mural",)


def ink_steps(v):
    """Gray iron: ink, indigo, lavender, cream."""
    return np.stack([np.interp(v, [0.16, 0.30, 0.36, 0.52, 0.80, 1.0], q) for q in ((0.12, 0.30, 0.40, 0.74, 0.96, 1.0), (0.08, 0.20, 0.29, 0.62, 0.86, 0.95), (0.21, 0.58, 0.82, 1.0, 0.92, 0.84))], 1)


def printed(S, key, C, P, N):
    """What the old weathered color of a thing becomes outdoors."""
    G = S.G; v = C.max(1); lo = C.min(1); sat = (v - lo) / np.maximum(v, 1e-6); near = lambda q, r: np.hypot(P[:, 0] - q[0], P[:, 2] - q[2]) < r                                             # noqa: E731
    if key in ("iron", "paint", "roof", "cloth"):
        want = np.where(sat > 0.72, sat, np.minimum(sat * 1.5, 0.74)); top = np.clip(v * 1.28 + 0.06, 0, 1.0); hue = (v[:, None] - C) / np.maximum(v - lo, 1e-6)[:, None]; rich = top[:, None] * (1 - hue * want[:, None]); w = np.clip((sat - 0.24) / 0.12, 0, 1)[:, None]; r = ink_steps(v) * (1 - w) + rich * w; r = np.where((v > 1.12)[:, None], C, r)
        if key == "iron":
            for M, L, col in S.hulls:
                q = (P - M[:3, 3]) @ M[:3, :3]; k = (np.abs(q[:, 0]) < 1.225) & (np.abs(q[:, 2]) < L / 2 + 0.01) & (q[:, 1] > -0.02) & (q[:, 1] < 2.62) & (np.maximum(np.abs(np.abs(q[:, 0]) - 1.22), 0) < 0.01); r[k] = col
            k = near(G["MD"], 23.5) & (P[:, 1] < 119) & (sat < 0.30) & (v > 0.30) & (v < 0.62); a = np.degrees(np.arctan2(P[:, 2] - G["MD"][2], P[:, 0] - G["MD"][0])); leg = np.floor(((a - 0.0) % 360) / 45).astype(int) % 2; r[k] = np.where(leg[k, None], rgb("#ff62a8"), rgb("#36dcb4"))
            k = near(G["MC"], 26) & (v > 0.24) & (v < 1.0) & (P[:, 1] > 47); r[k] = np.where((v[k] > 0.42)[:, None], rgb("#ff4f98"), rgb("#6a3cf0"))
        return r
    if key == "ply":
        return np.clip(v * 1.12 / S.board, 0, 1.05)[:, None] * [1.0, 0.80, 0.40]
    if key == "conc":
        r = np.clip(C * 1.22, 0, 1.12); k = near(G["LAMP_AT"], 9) & (v < 0.42); r[k] = [1.12, 0.32, 0.30]; k = near(G["MD"], 5.2) & (P[:, 1] > 41.8); r[k] = [1.05, 0.66, 0.90]; return r
    if key == "leaf":
        u = N[:, 1]; low = v > 0.55; r = np.where((u > 0.45)[:, None], rgb("#35cfae"), np.where((u > -0.2)[:, None], rgb("#1d8f96"), rgb("#33217a"))); return np.where(low[:, None], np.clip(C * 1.05, 0, 1.1), r)
    return C


def after(G):
    """What sees the sky gets the printers' light: one step for each way a face can look. What stands under a roof keeps the baked one."""
    S = r3.coat.S; s = S.s; MAT = S.MAT; rooms = {MAT[k].name for k in ROOMS}; jobs = [it for it in s.items if id(it) in S.raw and s.mats[it.mat].name not in rooms and len(it.mesh.C) == len(S.raw[id(it)])]; P = np.concatenate([it.mesh.P for it in jobs]).astype(float); N = np.concatenate([it.mesh.N for it in jobs]).astype(float); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    from mapforge.raycast import BVH
    solid = [it for it in s.items if it.visible and s.mats[it.mat].name not in {MAT[k].name for k in ("glow", "beam", "sea", "glass", "cut", "struck", "decal", "grate", "leaf", "cloth") if k in MAT}]; bvh = BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in solid]).astype(np.float32)); key = np.concatenate([np.round(P * 6), np.round(N * 2)], 1).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); p, n = P[idx], N[idx]; sky = np.zeros(len(p)); D = [(0, 1.0, 0)] + [(0.75 * math.sin(a), 0.66, 0.75 * math.cos(a)) for a in np.arange(6) * math.pi / 3 + 0.3]
    for d in D:
        d = r3.unit(np.array(d)); go = n @ d > -0.35; o = p + n * 0.05 + d * 0.03; t, tri, _, _ = bvh.intersect(o[go], np.tile(d, (int(go.sum()), 1)), 60.0); q = np.zeros(len(p)); q[go] = tri < 0; sky += q / len(D)
    free = np.clip(sky * 3.2, 0, 1)[inv][:, None]; band = np.array([math.sin(math.radians(G["BAND_AZ"])), 0.0, math.cos(math.radians(G["BAND_AZ"]))]); up, side = N[:, 1], N @ band
    E = np.where(up > 0.55, 1.0, np.where(side > 0.45, 1.06, np.where(side > -0.35, 0.90, 0.76))); E = np.where(up < -0.45, 0.62, E)[:, None] * np.where((side > 0.45) & (up < 0.55), 1.0, 0.0)[:, None] * np.array([0.06, 0.0, -0.10]) + np.where(up < -0.45, 0.62, E)[:, None] * np.ones(3); env = G["env_light"](N); at = 0; tot = 0; names = {MAT[k].name: k for k in ("iron", "paint", "roof", "cloth", "ply", "conc", "leaf")}
    for it in jobs:
        k = it.mesh.nv; raw = S.raw[id(it)].astype(float); raw = printed(S, names.get(s.mats[it.mat].name, ""), raw, P[at:at + k], N[at:at + k]); lit = it.mesh.C[:, :3].astype(float); f = free[at:at + k]; it.mesh.C[:, :3] = np.float32(np.clip(lit * (1 - f) + raw * E[at:at + k] / env[at:at + k] * f, 0, 2.6)); at += k; tot += float(f.sum())
    print("  printed light: %d of %d corners see the sky" % (tot, len(P)))


# ================================================================================================= all of it
def early(G):
    r3.early(G); box0, stones0 = G["container"], r3.stones

    def container(x, y, z, yaw, tint, L=6.1, door=False):
        BOXES.append((float(x), float(y), float(z), float(yaw), float(L))); return box0(x, y, z, yaw, tint, L, door)

    def stones(S):
        put0 = S.put; S.put = crab_shells(S, put0); stones0(S); S.put = put0
    G["container"] = container; r3.stones = stones


def coat(G):
    r4.coat(G); S = r3.coat.S; t, b = S.t, S.b; S.hulls = []; pages(G); S.board = coat.board; bolts(S); land(S); faces(S); before(S); G["GEO_LIMIT"] += max(0, S.b - b) + 400000; G["TRI_BUDGET"] = 0; s = G["s"]; vis = {}
    for it in s.items:
        if it.visible:
            vis[s.mats[it.mat].name] = vis.get(s.mats[it.mat].name, 0) + it.mesh.nt
    print("  chart: %+d triangles, %+.0f KiB; %d in view: %s" % (S.t - t, (S.b - b) / 1024, sum(vis.values()), ", ".join("%s %d" % q for q in sorted(vis.items(), key=lambda q: -q[1]))))
    if DRY:
        raise SystemExit("dry run ends here")


coat.early, coat.lod, coat.shown, coat.after = early, r4.coat.lod, r4.coat.shown, after


def trim(G, out):
    r4.trim(G, out); import json
    mp = os.path.join(out, "map.json"); man = json.load(open(mp)); drop = set(); flat = {G["MAT"][k].name for k in ("moor", "path", "rock", "brick", "conc", "iron", "roof")}
    for r in man["materials"]:
        if r["name"] in flat:
            for k in ("roughnessMap", "metallicMap", "occlusionMap", "normal"):
                drop.add(r.get(k) or ""); r[k] = ""
            r["roughness"], r["metallic"] = 0.92, 0.0
    json.dump(man, open(mp, "w"), separators=(",", ":")); used = {r.get(k) for r in man["materials"] for k in ("color", "normal", "roughnessMap", "metallicMap", "occlusionMap", "emissionMap")}
    for f in drop - used - {""}:
        os.remove(os.path.join(out, f))
    from PIL import Image
    a, b = (next(r for r in man["materials"] if r["name"] == G["MAT"][k].name) for k in ("ply", "dial"))
    if a["color"] != b["color"] and open(os.path.join(out, a["color"]), "rb").read() == open(os.path.join(out, b["color"]), "rb").read():
        os.remove(os.path.join(out, a["color"])); a["color"] = b["color"]; json.dump(man, open(mp, "w"), separators=(",", ":"))      # the same page: one file
    for r in man["materials"]:                                                # the burned animals: three quarters of the size, edges kept clean
        if r["name"] == "struck_burn_decal":
            f = os.path.join(out, r["color"]); a = np.asarray(Image.open(f).convert("RGBA"), float) / 255; w = a[..., 3:]; q = [np.asarray(Image.fromarray(np.float32(c)).resize((1536, 768), Image.LANCZOS)) for c in np.moveaxis(np.concatenate([a[..., :3] * np.maximum(w, 1 / 255), w], 2), 2, 0)]; al = np.clip(q[3], 0, 1); c = np.stack(q[:3], 2) / np.maximum(al, 1 / 255)[..., None]; Image.fromarray(np.uint8(np.clip(np.concatenate([c, al[..., None]], 2), 0, 1) * 255 + 0.5), "RGBA").save(f)
    print("  chart: textures %.1f MB with the sky, %d materials" % (cb.textures_mb(out), len(man["materials"])))


SUBS = [("set_environment(); assemble()", "COAT.early(globals()); set_environment(); assemble()"), ("lod = np.minimum(dist[g] * px * sc / cosv ** 0.5, 0.5)", "lod = np.minimum(dist[g] * px * sc * COAT.lod(r, P[g]) / cosv ** 0.5, 0.5)"), ('keep[g] = a[:, 3] * vc[g, 3] > r["alphaCutoff"]', 'keep[g] = (a[:, 3] * vc[g, 3] > r["alphaCutoff"]) & COAT.shown(r, md, I[g], d[q[g]])'),
        ("        bake_light()                                                         # also", "        bake_light(); COAT.after(globals())  # also")]
if __name__ == "__main__":
    args = list(sys.argv[1:]); sys.argv = [sys.argv[0], "--no-preview"] + [a for a in args if a == "--check"]; G = cb.run(SLUG, __file__, coat, trim, subs=SUBS)
