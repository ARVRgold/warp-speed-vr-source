#!/usr/bin/env python3
"""RELAY's second coat: STRUCK. Runs the untouched build_relay.py and paints its ground (coat_relay_art.py has the pictures):

  the moor     straw bleached to sulfur under the violet storm, burnt pines, slate tracks
  the burns    a lightning fern round the foot of every mast and ground rod, small ones wherever a bolt missed
  the animals  a stag with aerials for antlers, a hare, a crow and a hand, charred into the ground in front of the starts

The pictures lie on the land's own triangles, cut to size, five centimeters up. Nothing here has a collider; gameplay, the lightning list, boxes and
collision come out of the old builder unchanged (compare_play.py).
  coat_relay.py [--check] [--look[=a,b]] [--install]"""
import json
import math
import os
import sys

import numpy as np

import coat_relay_art as art
import coatbase_b as cb
import coatkit_b as ck
from coatkit_b import mf, nz, rgb, smooth

SLUG = "relay"; HERE = cb.HERE; LANE = os.path.join(cb.LANE, SLUG); OUT = os.path.join(HERE, "build", SLUG, "forge-" + SLUG); OLD = os.path.join(LANE, "backup", "forge-relay.20261222_2007")
UP = np.array([0, 1.0, 0]); MINE = []; FIRST = {3: "hare", 6: "hand", 10: "crow", 13: "stag", 16: "crow", 20: "stag"}     # the first starts by hand


class Land(object):
    """The visible ground as loose triangles, and what stands on it."""
    def __init__(self, G):
        s, MAT = G["s"], G["MAT"]; P, N = [], []
        for it in s.items:
            if it.visible and id(it) in G["SHELL"] and s.mats[it.mat] in (MAT["moor"], MAT["path"], MAT["rock"]):
                P.append(it.mesh.P[it.mesh.I]); N.append(it.mesh.N[it.mesh.I])
        P, N = np.concatenate(P).astype(float), np.concatenate(N).astype(float); fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fn *= np.sign((fn * N.sum(1)).sum(1))[:, None]; fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9); up = (fn[:, 1] > 0.35) & (P[:, :, 1].mean(1) > 14)
        self.P, self.N, self.F = P[up], N[up], fn[up]; self.c = self.P.mean(1); self.G = G; self.at = []

    def y(self, x, z):
        return np.atleast_1d(self.G["ground"](np.atleast_1d(x), np.atleast_1d(z)))

    def axes(self, yaw):
        a = math.radians(yaw); return np.array([math.cos(a), 0, -math.sin(a)]), np.array([math.sin(a), 0, math.cos(a)])

    def free(self, c, yaw, w, h, blocked=0.24, slope=4.6):
        """Open, level enough, not on another picture."""
        r, f = self.axes(yaw); a, b = (q.ravel() for q in np.meshgrid(np.linspace(-0.46, 0.46, max(5, int(w / 1.6))), np.linspace(-0.46, 0.46, max(5, int(h / 1.6))), indexing="ij")); Q = c + r * (a * w)[:, None] + f * (b * h)[:, None]
        for (c2, r2, f2, w2, h2) in self.at:
            D = Q - c2
            if ((np.abs(D @ r2) < w2 / 2) & (np.abs(D @ f2) < h2 / 2)).mean() > 0.04:
                return False
        y = self.y(Q[:, 0], Q[:, 2])
        if np.ptp(y) > slope or y.min() < 16:
            return False
        Q[:, 1] = y + 0.12; t, tri, _, _ = self.G["solid_bvh"].intersect(Q, np.tile(UP, (len(Q), 1)), 1.6); low = tri >= 0; Q[:, 1] = y + 2.2; t, tri, _, _ = self.G["solid_bvh"].intersect(Q, np.tile(-UP, (len(Q), 1)), 8.0); top = np.where(tri >= 0, t, 9.0) < 1.9
        return (low | top).mean() <= blocked

    def lay(self, pic, c, yaw, w, h, tint=1.0, sides=4, lift=0.05):
        """Cuts the land's own triangles to the picture's outline, so it never dips under and never floats."""
        r, f = self.axes(yaw); c = np.asarray(c, float); R = math.hypot(w, h) / 2 + 9; k = np.flatnonzero((np.hypot(self.c[:, 0] - c[0], self.c[:, 2] - c[2]) < R) & (np.abs(self.c[:, 1] - c[1]) < 14)); V, U, NN, I = [], [], [], []; b = math.cos(math.pi / sides) if sides > 4 else 1.0
        cutters = [(math.cos(2 * math.pi * i / sides), math.sin(2 * math.pi * i / sides)) for i in range(sides)]
        for j in k:
            poly = [np.concatenate([p, n, [((p - c) @ r) / w * 2, ((p - c) @ f) / h * 2]]) for p, n in zip(self.P[j], self.N[j])]
            for (ca, cb_) in cutters:
                out = []
                for i in range(len(poly)):
                    p, q = poly[i], poly[(i + 1) % len(poly)]; dp, dq = 1.0 - (p[6] * ca + p[7] * cb_), 1.0 - (q[6] * ca + q[7] * cb_)
                    if dp >= 0:
                        out.append(p)
                    if (dp >= 0) != (dq >= 0):
                        out.append(p + (q - p) * (dp / (dp - dq)))
                poly = out
                if len(poly) < 3:
                    break
            if len(poly) < 3:
                continue
            i0 = len(V); q = np.array(poly); V += list(q[:, :3] + self.F[j] * lift); NN += list(q[:, 3:6]); U += list(q[:, 6:8]); tris = [(i0, i0 + i, i0 + i + 1) for i in range(1, len(q) - 1)]; I += tris
        V, U, I = np.array(V), np.array(U), np.array(I); area = np.linalg.norm(np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]), axis=1); I = I[area > 1e-3]
        key = np.round(np.concatenate([V, np.array(NN) * 0.2], 1) * 50).astype(np.int64); _, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); m = mf.Mesh(V[ix], inv[I], np.array(NN)[ix], art.uv(pic, U[ix, 0] / 2 + 0.5, U[ix, 1] / 2 + 0.5))
        fl = ((np.cross(m.P[m.I[:, 1]] - m.P[m.I[:, 0]], m.P[m.I[:, 2]] - m.P[m.I[:, 0]])) @ UP) * WIND < 0; m.I[fl] = m.I[fl][:, ::-1]; m.C[:, :3] = np.float32(tint); MINE.append(m); self.at.append((c, r, f, w, h)); return m


def _deck(self, p, yaw):
    """A burn on boards or concrete: only where the floor is level and clear under the whole picture."""
    if math.hypot(p[0] - self.G["MD"][0], p[2] - self.G["MD"][2]) < 15.5 and p[1] > 85:                    # the dome's decks are painted all over
        return True
    r, f = self.axes(yaw); p = np.asarray(p, float); hit = lambda O, d, far: self.G["solid_bvh"].intersect(O, np.tile(d, (len(O), 1)), far)  # noqa: E731
    for w in (7.0, 5.6, 4.6, 3.6, 2.8):
        for d in (w / 2 + 0.7, w / 2 + 0.1, w / 2 - 0.8, 0.0):
            for o in (0.0, 0.9, -0.9, 1.8, -1.8):
                a, b = (q.ravel() for q in np.meshgrid(np.linspace(-0.48, 0.48, 9), np.linspace(-0.48, 0.48, 9), indexing="ij")); k = np.hypot(a, b) < 0.53; Q = p + f * d + r * o + r * (a[k] * w)[:, None] + f * (b[k] * w)[:, None] + UP
                t, tri, _, _ = hit(Q, -UP, 3.0); y = np.where(tri >= 0, Q[:, 1] - t, -99.0)
                if np.ptp(y) > 0.03 or y.min() < 0:
                    continue
                Q[:, 1] = y + 0.05; t, tri, _, _ = hit(Q, UP, 1.8)
                if (tri >= 0).any():
                    continue
                n = 6; g = np.linspace(-1, 1, n + 1); U = np.array([(u, v) for u in g for v in g]); U = U * np.minimum(1.0, 1.30 / np.maximum(np.abs(U).sum(1), 1e-6))[:, None]; V = p * [1, 0, 1] + f * d + r * o + r * (U[:, :1] * w / 2) + f * (U[:, 1:] * w / 2) + UP * (y.max() + 0.02)
                I = np.array([q for i in range(n) for j in range(n) for q in ((i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1), (i * (n + 1) + j, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j))]); m = mf.Mesh(V, I, np.tile(UP, (len(V), 1)), art.uv("fern", U[:, 0] / 2 + 0.5, U[:, 1] / 2 + 0.5))
                fl = (np.cross(m.P[m.I[:, 1]] - m.P[m.I[:, 0]], m.P[m.I[:, 2]] - m.P[m.I[:, 0]]) @ UP) * WIND < 0; m.I[fl] = m.I[fl][:, ::-1]; MINE.append(m); return True
    return False


Land.deck = _deck
EYE = 1.6; LOOK = dict(stag=1.10, hare=1.35, hand=1.10)                                               # how wide each picture is for its height, seen from the start


def _stare(self, pic, p, yaw):
    """Laid out like the word SLOW on a road: stretched away from the start, so that it stands upright and in proportion for whoever begins there.
    A point of the ground gets the spot of the picture that covers it from the eye. Returns False when there is no open ground for it."""
    r, f = self.axes(yaw); eye = np.asarray(p, float) + UP * EYE; bvh = self.G["solid_bvh"]
    for (s0, s1) in ((0.085, 0.80), (0.12, 0.80), (0.12, 0.70), (0.17, 0.80), (0.17, 0.68)):              # far and near edge: drop per meter ahead
        w = LOOK[pic] * (s1 - s0)
        for mid in (0.0, 0.08, -0.08, 0.17, -0.17, 0.27, -0.27, 0.40, -0.40):
            a, b = (q.ravel() for q in np.meshgrid(np.linspace(-0.47, 0.47, 9), np.linspace(0.03, 0.97, 9), indexing="ij")); d = f + r * (mid + a * w)[:, None] - UP * (s0 + (s1 - s0) * b)[:, None]; n = np.linalg.norm(d, axis=1); t, tri, _, _ = bvh.intersect(np.tile(eye, (len(d), 1)), d / n[:, None], 60.0)
            Q = eye + d / n[:, None] * np.where(tri >= 0, t, 60.0)[:, None]; bad = (tri < 0) | (np.abs(Q[:, 1] - self.y(Q[:, 0], Q[:, 2])) > 0.30) | (t / n > 27.0)
            for (c2, r2, f2, w2, h2) in self.at:
                D = Q - c2; bad |= (np.abs(D @ r2) < w2 / 2) & (np.abs(D @ f2) < h2 / 2)
            if bad.mean() <= 0.07:
                return self.project(pic, eye, r, f, mid - w / 2, mid + w / 2, s0, s1, Q)
    return False


def _project(self, pic, eye, r, f, x0, x1, s0, s1, Q):
    D = self.P - eye; F, R, H = D @ f, D @ r, -D[:, :, 1]; k = np.flatnonzero((F.max(1) > 0.8) & (F.min(1) < 30) & (np.abs(self.c - eye).max(1) < 45) & (np.einsum("ij,ij->i", self.F, eye - self.c) > 0)); planes = (lambda q: q[1] - x0 * q[0], lambda q: x1 * q[0] - q[1], lambda q: q[2] - s0 * q[0], lambda q: s1 * q[0] - q[2], lambda q: q[0] - 0.8)
    V, NN, I = [], [], []
    for j in k:
        poly = [np.concatenate([[a, b, c], p, n]) for a, b, c, p, n in zip(F[j], R[j], H[j], self.P[j], self.N[j])]
        for g in planes:
            out = []
            for i in range(len(poly)):
                p, q = poly[i], poly[(i + 1) % len(poly)]; dp, dq = g(p), g(q)
                if dp >= 0:
                    out.append(p)
                if (dp >= 0) != (dq >= 0):
                    out.append(p + (q - p) * (dp / (dp - dq)))
            poly = out
            if len(poly) < 3:
                break
        if len(poly) < 3:
            continue
        todo = [(poly[0], poly[i], poly[i + 1]) for i in range(1, len(poly) - 1)]
        while todo:                                                                                    # smaller toward the eye, where the picture turns fastest
            q = todo.pop(); L = [np.linalg.norm(q[i][3:6] - q[(i + 1) % 3][3:6]) / max(1.0, 0.5 * (q[i][0] + q[(i + 1) % 3][0])) for i in range(3)]; i = int(np.argmax(L))
            if L[i] > 0.42:
                m = (q[i] + q[(i + 1) % 3]) / 2; todo += [(q[i], m, q[(i + 2) % 3]), (m, q[(i + 1) % 3], q[(i + 2) % 3])]; continue
            i0 = len(V); V += [np.concatenate([v[:3], v[3:6] + self.F[j] * 0.05]) for v in q]; NN += [v[6:9] for v in q]; I.append((i0, i0 + 1, i0 + 2))
    if not I:
        return False
    V, NN, I = np.array(V), np.array(NN), np.array(I); area = np.linalg.norm(np.cross(V[I[:, 1], 3:] - V[I[:, 0], 3:], V[I[:, 2], 3:] - V[I[:, 0], 3:]), axis=1); I = I[area > 1e-3]; see = V[I][:, :, 3:].mean(1) - eye; n = np.linalg.norm(see, axis=1); t, tri, _, _ = self.G["solid_bvh"].intersect(np.tile(eye, (len(see), 1)), see / n[:, None], 60.0); I = I[(tri < 0) | (t > n - 0.9)]
    key = np.round(np.concatenate([V[:, 3:], NN * 0.2], 1) * 50).astype(np.int64); _, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); W = V[ix]; u, v = (W[:, 1] / W[:, 0] - x0) / (x1 - x0), (s1 - W[:, 2] / W[:, 0]) / (s1 - s0); m = mf.Mesh(W[:, 3:], inv[I], NN[ix], art.uv(pic, np.clip(u, 0, 1), np.clip(v, 0, 1)))
    m = m.select((m.I[:, 0] != m.I[:, 1]) & (m.I[:, 1] != m.I[:, 2]) & (m.I[:, 0] != m.I[:, 2])); fl = (np.cross(m.P[m.I[:, 1]] - m.P[m.I[:, 0]], m.P[m.I[:, 2]] - m.P[m.I[:, 0]]) @ UP) * WIND < 0; m.I[fl] = m.I[fl][:, ::-1]; MINE.append(m)
    a, b = (Q - eye) @ r, (Q - eye) @ f; c = eye + r * (a.min() + a.max()) / 2 + f * (b.min() + b.max()) / 2; self.at.append((c, r, f, float(np.ptp(a)), float(np.ptp(b)))); return m


Land.stare, Land.project = _stare, _project


def _wind():
    b = mf.box(1, 1, 1); t = b.I[int(np.argmax(b.N[b.I].mean(1)[:, 1]))]; return float(np.sign(np.cross(b.P[t[1]] - b.P[t[0]], b.P[t[2]] - b.P[t[0]])[1]))


WIND = _wind()


# ================================================================================================= colors of the land
def recolor(G, burns):
    s, MAT = G["s"], G["MAT"]; edge, pd = G["edge_dist"], G["path_dist"]
    for it in s.items:
        if not it.visible:
            continue
        m = it.mesh; mat = s.mats[it.mat]; x, y, z = m.P[:, 0].astype(float), m.P[:, 1].astype(float), m.P[:, 2].astype(float)
        if mat in (MAT["moor"], MAT["path"]):
            n1, n2, n3 = (nz.fbm2(x / q + 7 * k, z / q, 3, seed=180 + k) for k, q in enumerate((58.0, 30.0, 10.0))); burnt = np.zeros(len(x))
            for (cx, cz, R) in burns:
                burnt = np.maximum(burnt, smooth(R * 0.66, R * 0.22, np.hypot(x - cx, z - cz) + 0.12 * R * n3))
            if mat is MAT["moor"]:
                c = np.ones((len(x), 3)) * [0.92, 0.90, 0.86] * (1.0 + 0.42 * n1 + 0.18 * n3)[:, None]; k = (smooth(0.10, 0.36, n2) * 0.75)[:, None]; c = c * (1 - k) + c * [0.60, 0.44, 1.35] * k      # heather, gone over
                k = (smooth(11, 1.5, edge(x, z)) * 0.7)[:, None]; c = c * (1 - k) + np.array([1.06, 1.18, 1.9]) * k                                                                         # salt bleaches the rim to bone
                k = smooth(3.4, 0.2, pd(x, z) - 2.5)[:, None] * 0.55; c = c * (1 - k) + c * [0.62, 0.50, 0.62] * k
            else:
                c = np.array([0.74, 0.62, 0.98]) * (0.92 + 0.45 * n3)[:, None]
            c = c * (1 - 0.84 * burnt)[:, None]; m.C[:, :3] = np.float32(np.clip(c, 0.16, 1.9))
        elif mat is MAT["rock"] and id(it) in G["SHELL"]:
            old = m.C[:, :3].astype(float); up = (smooth(24, 38, y) * smooth(0.45, 0.80, m.N[:, 1]))[:, None]; c = old * [1.12, 1.06, 1.24]; m.C[:, :3] = np.float32(np.clip(c * (1 - up) + np.array([1.30, 1.10, 0.52]) * old.mean(1, keepdims=True) / 0.72 * up, 0.14, 1.7))
        elif mat is MAT["leaf"]:
            low = (y - G["ground"](x, z)) < 1.25; k = np.random.default_rng(5).uniform(0.8, 1.15, len(x))[:, None]; m.C[:, :3] = np.float32(np.where(low[:, None], np.array([0.98, 0.80, 0.26]) * k, np.array([0.17, 0.12, 0.24]) * k))


# ================================================================================================= burns and animals
def struck(G):
    L = Land(G); masts = [(G["MN"], 64.0), (G["MS"], 48.0), (G["MD"], 48.0), (G["MC"], 40.0), (G["MA"], 34.0), (G["MB"], 34.0)]; burns = []
    for n, (p, d) in enumerate(masts):
        L.lay("fern", (p[0], float(L.y(p[0], p[2])[0]), p[2]), 47.0 * n, d, d, sides=8); L.at.pop(); burns.append((p[0], p[2], d / 2)); L.at.append((np.array([p[0], 0, p[2]]), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), d * 0.42, d * 0.42))
    for n, (x, z) in enumerate(G["RODS"]):
        L.lay("fern", (x, float(L.y(x, z)[0]), z), 31.0 * n + 12, 28.0, 28.0, sides=8, lift=0.04); burns.append((x, z, 14.0))
    play = json.load(open(os.path.join(OLD, "gameplay.json"))); sp = play["spawns"]; starts = [(p["position"], p["yaw"]) for p in sp["ffa"]] + [(p["position"], p["yaw"]) for t in sp["teams"] for p in t["points"]]; KIND = ("stag", "hare", "crow", "hand"); got = {}; seen = []; jobs = []
    for n, (p, yaw) in enumerate(starts):
        p = np.array(p, float)
        r, f = L.axes(yaw); done = False
        if abs(p[1] - L.y(p[0], p[2])[0]) > 1.2:                                                    # up on a mast, in the hall, on a roof
            k = "deck" if L.deck(p, yaw) else "bare deck"; got[k] = got.get(k, 0) + 1; continue
        far = {k: min([math.hypot(p[0] - q[0], p[2] - q[1]) for q in seen if q[2] == k] + [500 - KIND.index(k)]) for k in KIND}; kind = FIRST.get(n) or max(KIND, key=far.get)     # not the neighbor's animal
        turn = 180.0 if kind in ("crow", "hand") else 0.0                                           # the hand reaches for you, the crow flies at you
        for (o, (w, h), d) in [(o, q, d) for os_ in ((0.0, 1.2, -1.2, 2.2, -2.2), (4.5, -4.5)) for q in ((14.0, 19.0), (12.0, 16.0), (10.0, 13.0), (8.0, 11.0), (6.0, 8.0)) for d in (2.0, 1.0, 3.2, 5.0) for o in os_]:
            c = p + f * (h / 2 + d) + r * o
            if L.free(c, yaw, w, h):
                c[1] = L.y(c[0], c[2])[0]
                if kind in LOOK:
                    jobs.append((kind, p, yaw, c, w, h, len(L.at))); L.at.append((c, r, f, w, h))
                else:
                    L.lay(kind, c, yaw + turn, w, h)
                got[kind] = got.get(kind, 0) + 1; seen.append((c[0], c[2], kind)); done = True; break
        if not done and L.deck(p, yaw):
            got["floor"] = got.get("floor", 0) + 1; done = True
        if not done:
            got.setdefault("none at", []).append([round(float(v)) for v in p])
    flat = 0
    for (kind, p, yaw, c, w, h, i) in jobs:                                                         # stag, hare and hand, upright from the start
        own = L.at[i]; L.at[i] = (own[0], own[1], own[2], 0.0, 0.0); ok = L.stare(kind, p, yaw); L.at[i] = own
        if not ok:
            L.lay(kind, c, yaw, w, h); L.at.pop(); flat += 1
    print("  upright from the start: %d of %d" % (len(jobs) - flat, len(jobs))); r = np.random.default_rng(4); n = 0
    for _ in range(2500):                                                                           # where a bolt missed
        x, z = r.uniform(-180, 186), r.uniform(-140, 180); d = float(r.choice([13, 17, 22]))
        if n < 26 and G["edge_dist"](np.array([x]), np.array([z]))[0] > d * 0.42 and L.free(np.array([x, 0.0, z]), 0.0, d, d, 0.12, 5.0):
            L.lay("fern", (x, float(L.y(x, z)[0]), z), r.uniform(0, 360), d, d, sides=8, lift=0.045); burns.append((x, z, d * 0.4)); n += 1
    print("  burns: %d, animals: %s of %d starts, %d triangles" % (len(burns), got, len(starts), sum(m.nt for m in MINE))); return burns


def dial(G):
    """The two round decks of the dome: every board painted, a ring of lightning run round the edge."""
    s, MAT = G["s"], G["MAT"]; x, _, z = G["MD"]; out = []; YEL, CHAR, VIO, HOT, OCH = (rgb(q) for q in ("#f0cf4a", "#1b1326", "#7a4fd8", "#fff6dc", "#b98a2c")); n = 48; a = np.arange(n) * 2 * math.pi / n; k = math.cos(math.pi / 16) / np.cos(a % (math.pi / 8) - math.pi / 16)
    for y, r0, r1 in ((G["DD"][0], 2.4, 13.5), (G["DD"][1], 2.0, 15.5)):
        cut = 0
        for it in s.items:
            if it.visible and s.mats[it.mat] is MAT["ply"]:
                m = it.mesh; T = m.P[m.I]; off = (np.abs(T[:, :, 1] - y).max(1) < 0.02) & (np.hypot(T[:, :, 0] - x, T[:, :, 2] - z).max(1) < r1 + 0.1)
                if off.any():
                    if it.collide and it.collider is None:
                        it.collider = m.copy()
                    it.mesh = m.select(~off); cut += int(off.sum())
        odd = np.arange(n) % 2; big = np.where(np.arange(n) % 4 == 0, 1.0, np.where(np.arange(n) % 4 == 2, 0.72, 0.0)); ring = lambda q: np.full(n, float(q)); zig = lambda q: ring(q) - 1.5 * big + 0.35 * odd  # noqa: E731
        B = [(ring(r1), YEL), (r1 - 0.30 - 0.95 * odd, CHAR), (ring(r1 - 1.55), VIO), (zig(r1 - 1.95), CHAR), (zig(r1 - 2.13), HOT), (zig(r1 - 2.62), CHAR), (zig(r1 - 2.80), VIO), (ring(r1 - 5.0), CHAR), (ring(r1 - 5.35), None), (ring(r0), None)]
        for (R, c), (q, _) in zip(B[:-1], B[1:]):
            R, q = R * k, q * (k if q.min() > r0 + 0.1 else 1.0); V, C = [], []
            for i in range(n):
                j = (i + 1) % n; col = c if c is not None else (YEL if (i // 2) % 2 else OCH); V += [(R[i] * math.sin(a[i]), R[i] * math.cos(a[i])), (R[j] * math.sin(a[j]), R[j] * math.cos(a[j])), (q[j] * math.sin(a[j]), q[j] * math.cos(a[j])), (q[i] * math.sin(a[i]), q[i] * math.cos(a[i]))]; C += [col] * 4
            V = np.array(V); P = np.stack([x + V[:, 0], np.full(len(V), y), z + V[:, 1]], 1); I = np.array([w for i in range(n) for w in ((4 * i, 4 * i + 1, 4 * i + 2), (4 * i, 4 * i + 2, 4 * i + 3))]); m = mf.Mesh(P, I, np.tile(UP, (len(P), 1)), P[:, [0, 2]])
            fl = (np.cross(m.P[m.I[:, 1]] - m.P[m.I[:, 0]], m.P[m.I[:, 2]] - m.P[m.I[:, 0]]) @ UP) * WIND < 0; m.I[fl] = m.I[fl][:, ::-1]; m.C[:, :3] = np.float32(np.array(C)); out.append(m)
        print("  dome deck at %.0f m: %d plain faces out" % (y, cut)); assert cut == 32
    return mf.concat(out)


def coat(G):
    s, MAT, tg = G["s"], G["MAT"], G["tg"]; tg.GENERATORS.update(rl2_sheet=art.sheet, rl2_straw=art.straw); rev = cb.hashlib.sha1(open(art.__file__, "rb").read()).hexdigest()[:10]; m = MAT["moor"]; m.gen, m.params = "rl2_straw", dict(rev=rev)
    MAT["struck"] = mf.Material("struck_burn_decal", gen="rl2_sheet", params=dict(rev=rev), tile=1.0, size=2048, roughness=0.9, metallic=0.0, normal=0.0, transparency="cutout", alpha_cutoff=0.5)
    burns = struck(G); recolor(G, burns); m = mf.concat(MINE); t, b = cb.size_of([m]); G["GEO_LIMIT"] += b; G["TRI_BUDGET"] += t; s.add(m, MAT["struck"], collide=None, shadows=False, hung=True); tg.GENERATORS.update(rl2_boards=art.boards); MAT["dial"] = mf.Material("painted_deck_wood", gen="rl2_boards", params=dict(rev=rev), tile=4.0, size=512, roughness=0.8, metallic=0.0, normal=0.0); d = dial(G); q = cb.size_of([d]); G["GEO_LIMIT"] += q[1]; G["TRI_BUDGET"] += q[0]; s.add(d, MAT["dial"], collide=None, shadows=False, hung=True); t += q[0]; b += q[1]; print("  coat: %d triangles, %.0f KiB" % (t, b / 1024))


def trim(G, out):
    mp = os.path.join(out, "map.json"); man = json.load(open(mp)); drop = set()
    for r in man["materials"]:
        if r["name"] == "struck_burn_decal":
            for k in ("roughnessMap", "metallicMap", "occlusionMap", "normal"):
                drop.add(r.get(k) or ""); r[k] = ""
            r["roughness"] = 0.90; r["metallic"] = 0.0
    json.dump(man, open(mp, "w"), separators=(",", ":")); used = {r.get(k) for r in man["materials"] for k in ("color", "normal", "roughnessMap", "metallicMap", "occlusionMap", "emissionMap")}
    for f in drop - used - {""}:
        os.remove(os.path.join(out, f))
    files = sorted(os.listdir(out)); cb.shrink(out, [f for f in files if f.endswith("_m.png")], 128); cb.shrink(out, [f for f in files if f.endswith("_n.png")], 256); cb.shrink(out, [r["color"] for r in man["materials"] if r["name"] == "storm_sea_water"], 512); cb.shrink(out, [r["color"] for r in man["materials"] if r["name"] in ("sheet_roof_metal", "painted_iron_metal")], 256); print("  textures in memory: %.1f MB, %d materials" % (cb.textures_mb(out), len(man["materials"])))


if __name__ == "__main__":
    args = list(sys.argv[1:]); draw = any(a.startswith("--draw=") for a in args); sys.argv = [sys.argv[0]] + (args if draw else ["--no-preview"] + [a for a in args if a == "--check"]); G = cb.run(SLUG, __file__, coat, trim)
    look = [a for a in args if a.startswith("--look")]
    if look:
        shots = json.load(open(os.path.join(cb.LANE, "ranking", "shots", SLUG + ".json")))["shots"] + json.load(open(os.path.join(LANE, "coat-shots.json")))["shots"]; only = look[0].partition("=")[2]; shots = [dict(q, width=960, height=540) for q in shots if not only or any(q["name"].startswith(o) for o in only.split(","))]; G["draw"](shots, 1.0)
    if "--install" in args:
        if G["errors"]:
            sys.exit("not installed: %s" % G["errors"])
        ck.install(OUT, SLUG)
