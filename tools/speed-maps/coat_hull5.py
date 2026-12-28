#!/usr/bin/env python3
"""THE HULL outdoors, last coat: THE BEAST UNDER THE KEEL. Runs coat_hull4.py (the fish, the bosun, the heron, the night) and prints what was still bare (pages: coat_hull5_art.py):

  the dock floor   the bottom of a drained sea is a skin of scales; an octopus as long as the ship lies on it, its head at the west gate, four arms down the lanes
  the quays        a boardwalk; some of the knots look back
  the boxes        every container has a face, long sides and ends
  the sheds        sheets of iron that bite: teeth and eyes at every door
  the rest         harbor stone with barnacles, flat plates on deck and cranes
  the light        outdoors the ground, the stone, the boxes and the cranes get flat steps; the ship, the murals and everything under a roof keep the baked lamps

Only what is drawn changes; every collider stays (compare_play.py).
  coat_hull5.py [--dry] [--check]        put.py installs"""
import hashlib
import json
import math
import os
import sys

import numpy as np

import coat_hull3 as c3
import coat_hull4 as c4
import coat_hull5_art as art
import coat_print as cp
import coatbase_b as cb
from coatkit_b import mf, rgb

SLUG = "hull"; UP = np.array([0, 1.0, 0]); DRY = "--dry" in sys.argv; c3.DRY = False; TOTAL = 149600; DF = -18.0
BOXES, HUTS, RATIO = [], [], {}; COLD_ = {}
K, BONE, GOLD, RED, PINK, MAG, MINT = art.K, art.BONE, art.GOLD, art.RED, art.PINK, art.MAG, art.MINT


def unit(v):
    v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-12)


# ================================================================================================= pages
def pages(G):
    """New pictures for old materials, before the older coats measure them: what is painted by hand keeps its color, what is not keeps its brightness."""
    MAT, tg, s = G["MAT"], G["tg"], G["s"]; rev = hashlib.sha1(open(art.__file__, "rb").read()).hexdigest()[:10]; lum = lambda m: float(np.mean(m.mean_albedo()[:3]))                                           # noqa: E731
    for key, page, tile in (("slab", "scales", 12.0), ("ply", "planks", 1.0), ("roof", "roof", 5.0), ("conc", "conc", 8.0), ("deck", "deck", 6.0), ("iron", "iron", 3.0), ("dirt", "flags", 20.0)):
        fn, size = art.PAGES[page]; m = MAT[key]; old = lum(m); tg.GENERATORS["hull5_" + page] = art.generator(page); m.gen, m.params, m.size, m.tile, m.normal = "hull5_" + page, dict(rev=rev), max(size), tile, 0.0; m._mean = m._tex = None; RATIO[key] = old / lum(m)
        if key not in ("slab", "dirt"):
            for it in s.items:
                if it.visible and s.mats[it.mat] is m:
                    c = it.mesh.C[:, :3].copy(); bones = (np.abs(c - np.float32([0.96, 0.91, 0.76])).max(1) < 0.05) if key == "iron" else np.zeros(len(c), bool); it.mesh.C[:, :3] = np.float32(np.repeat(c.mean(1, keepdims=True), 3, 1) * RATIO[key] if key == "ply" else c * RATIO[key]); it.mesh.C[bones, :3] = c[bones]      # the fourth coat finds the old bones by their color
    for it in s.items:                                                        # boards half a meter wide on everything that is small
        if it.visible and s.mats[it.mat] is MAT["ply"]:
            it.mesh.UV = np.float32(it.mesh.UV * [1 / 6.0, 1 / 3.0])
    MAT["inner"].normal = 0.0; tg.GENERATORS["hull5_crew"] = art.generator("crew"); MAT["crew"] = mf.Material("crew_paint_metal", gen="hull5_crew", params=dict(rev=rev), tile=1.0, size=1024, normal=0.0, roughness=0.92, metallic=0.0); print("  new pages; brightness kept x", {k: round(v, 2) for k, v in RATIO.items()})


def retag(S, it, key):
    """The item is drawn with another material from now on."""
    if S.MAT[key] not in S.s.mats:
        S.s.mats.append(S.MAT[key])
    it.mat = S.s.mats.index(S.MAT[key])


def ground(S):
    """The dock floor keeps the scales, whatever lies at the height of the yards becomes boards, the gutters carry water, dark glass is flat paint."""
    G = S.G; n = 0; shells = G["SHELL"]
    for it in S.items("slab"):
        P = it.mesh.P.astype(float); shells.discard(id(it)); ramp = P[:, 0].min() > 49 and P[:, 0].max() < 111 and np.ptp(P[:, 1]) > 10
        if P[:, 1].min() > -0.5 or ramp:
            retag(S, it, "ply"); x, z = P[:, 0], P[:, 2]; it.mesh.UV = np.float32(np.stack([x / 12.0, z / 6.0], 1) if not (x.min() > 230) else np.stack([z / 12.0, x / 6.0], 1)); it.mesh.C[:, :3] = 1.0; n += it.mesh.nt
        else:                                                                 # scales open toward the east gate, where the light is
            it.mesh.UV = np.float32(np.stack([-P[:, 2], P[:, 0]], 1)); it.mesh.C[:, :3] = np.float32([1.0, 1.0, 1.0])
    for it in S.items("dirt"):
        shells.discard(id(it)); it.mesh.C[:, :3] = 1.0
    for it in S.items("conc", "roof"):
        shells.discard(id(it))
    for it in S.items("water"):
        P = it.mesh.P.astype(float); y = P[:, 1].max(); z0, z1 = P[:, 2].min(), P[:, 2].max(); x0, x1 = P[:, 0].min(), P[:, 0].max(); lo, hi = art.WATER[0] / 12 + .003, art.WATER[1] / 12 - .003; zm = (z0 + z1) / 2; V, U, I = [], [], []
        for a, b in ((z0, zm), (z1, zm)):
            i = len(V); V += [(x0, y, a), (x1, y, a), (x1, y, b), (x0, y, b)]; U += [(x0 / 24, lo), (x1 / 24, lo), (x1 / 24, hi), (x0 / 24, hi)]; I += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
        S.swap(it, c4.mesh(V, I, UP, U, (1.0, 1.0, 1.0))); retag(S, it, "crew")
    for it in S.items("glass"):
        it.mesh.C[:, :3] = np.float32(rgb("#1d3350")); retag(S, it, "paint")
    a = b = 0
    for it in S.items("slab", "dirt", "conc", "ply"):                         # flat light needs no corners in the middle of a floor
        P = it.mesh.P; big = it.mesh.nt > 30 and (np.ptp(P[:, 0]) > 90 or np.ptp(P[:, 2]) > 90) and not (P[:, 0].min() > 200 and P[:, 2].max() > 200)
        if big:
            a += it.mesh.nt; tags = it.mesh.tags; m = c3.slim(c3.weld(it.mesh), 26.0); m.tags = tags; S.swap(it, m); b += m.nt
    print("  boardwalk: %d triangles moved to the planks; big floors and walls %d -> %d" % (n, a, b))


# ================================================================================================= the octopus
class Arm(object):
    """A ribbon on the floor. pts: the way (x, z); curl: (length, how tight at the end in 1/m, left or right)."""
    def __init__(self, pts, w0, w1, curl, side=1):
        p = np.asarray(mf.catmull_rom([(a, 0.0, b) for a, b in pts], 10))[:, [0, 2]]; L, k1, sg = curl; h = unit(p[-1] - p[-2]); a = math.atan2(h[1], h[0]); q = [p[-1]]; n = int(L / 0.5)
        for i in range(n):
            a += sg * 0.5 * (0.02 + (k1 - 0.02) * ((i + 1) / n) ** 1.7); q.append(q[-1] + 0.5 * np.array([math.cos(a), math.sin(a)]))
        p = np.concatenate([p, q[1:]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; keep = np.r_[True, np.diff(s) > 1e-6]; p, s = p[keep], s[keep]; T = s[-1]; f = np.linspace(0, T, int(T / 0.5)); p = np.stack([np.interp(f, s, p[:, 0]), np.interp(f, s, p[:, 1])], 1)
        d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); ang = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); W = w1 + (w0 - w1) * (1 - f / T) ** 0.8; W[f > T - 3] *= np.clip((T - f[f > T - 3]) / 3, 0.05, 1) ** 0.6; at = [0]                                       # a new corner where the way has turned by 9 degrees or run 9 m
        for i in range(1, len(f)):
            if abs(ang[i] - ang[at[-1]]) > math.radians(10) or f[i] - f[at[-1]] > 9 or i == len(f) - 1:
                at.append(i)
        self.p, self.d, self.w, self.f = p[at], d[at], W[at], f[at]; self.side = side; h = art.ARM[1] - art.ARM[0]; u = np.r_[0, np.cumsum(np.diff(self.f) * h / ((self.w[1:] + self.w[:-1]) / 2) / 12.0)]; self.u = u

    def mesh(self, y):
        n = np.stack([-self.d[:, 1], self.d[:, 0]], 1) * self.side; k = len(self.p); A, B = self.p + n * self.w[:, None] / 2, self.p - n * self.w[:, None] / 2; V = np.concatenate([np.c_[A[:, 0], np.full(k, y), A[:, 1]], np.c_[B[:, 0], np.full(k, y), B[:, 1]]]); lo, hi = art.ARM[0] / 12 + .002, art.ARM[1] / 12 - .003
        U = np.concatenate([np.c_[self.u, np.full(k, lo)], np.c_[self.u, np.full(k, hi)]]); j = np.arange(k - 1); return c4.mesh(V, np.concatenate([np.stack([j, j + 1, j + k + 1], 1), np.stack([j, j + k + 1, j + k], 1)]), UP, U, (1.0, 1.0, 1.0))


HEAD = (-213.0, 0.0)
ARMS = [  # the way, width at the head, width at the end, curl, which side the suckers are on
    ([(-206, -6), (-199, -22), (-182, -37), (-152, -43), (-118, -35), (-84, -30), (-52, -38), (-24, -43)], 8.5, 1.1, (66, 0.36, 1), 1),
    ([(-206, 6), (-198, 24), (-181, 39), (-152, 44), (-118, 37), (-88, 30), (-58, 35), (-34, 43)], 8.5, 1.1, (66, 0.36, -1), -1),
    ([(8, -16), (14, -29), (34, -41), (66, -43), (98, -35), (130, -30), (158, -38), (176, -44)], 7.0, 1.0, (60, 0.38, 1), 1),
    ([(38, 14), (44, 28), (62, 40), (94, 44), (126, 36), (156, 30), (184, 36), (196, 42)], 7.0, 1.0, (60, 0.38, -1), -1),
    ([(-220, -12), (-228, -24), (-227, -38)], 6.5, 0.9, (36, 0.42, 1), 1),
    ([(-220, 12), (-228, 24), (-227, 38)], 6.5, 0.9, (36, 0.42, -1), -1)]
CREAM_UV = (9.0 / 12, 4.12 / 12); CREAM = rgb(BONE)


def flat(P, col, y, c=None):
    """A flat shape on the floor in one color. P: outline (x, z)."""
    P = np.asarray(P, float); c = P.mean(0) if c is None else np.asarray(c, float); n = len(P); V = np.concatenate([[[c[0], y, c[1]]], np.c_[P[:, 0], np.full(n, y), P[:, 1]]]); return c4.mesh(V, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], UP, np.tile(CREAM_UV, (n + 1, 1)), rgb(col) / CREAM)


def disc(x, z, rx, rz, n=20, turn=0.0):
    a = np.arange(n) * 2 * math.pi / n; c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); return np.stack([x + rx * np.cos(a) * c - rz * np.sin(a) * s, z + rx * np.cos(a) * s + rz * np.sin(a) * c], 1)


def octopus(S):
    y = DF + 0.03; M = [Arm(*a).mesh(y + 0.012 * k) for k, a in enumerate(ARMS)]; n0 = sum(m.nt for m in M); y += 0.012 * len(ARMS); x0, z0 = HEAD; a = np.linspace(0, 2 * math.pi, 41)[:-1]; r = 1 + 0.07 * np.cos(3 * a) + 0.03 * np.sin(5 * a); O = np.stack([x0 - 4.5 + 17.0 * r * np.cos(a) * np.where(np.cos(a) < 0, 1.0, 0.82), z0 + 15.5 * r * np.sin(a)], 1)
    c = O.mean(0); Q = c + (O - c) * 0.80; k = len(O); per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.concatenate([O, O[:1]]), axis=0), axis=1))]; u = per / per[-1] * round(per[-1] / 24.0); hi, lo = art.ARM[1] / 12 - .003, (art.ARM[0] + 0.68 * (art.ARM[1] - art.ARM[0])) / 12; i = np.r_[np.arange(k), 0]                # the bag: the spotted back of an arm runs round it
    V = np.concatenate([np.c_[O[i, 0], np.full(k + 1, y), O[i, 1]], np.c_[Q[i, 0], np.full(k + 1, y), Q[i, 1]]]); U = np.concatenate([np.c_[u, np.full(k + 1, hi)], np.c_[u, np.full(k + 1, lo)]]); j = np.arange(k); M.append(c4.mesh(V, np.concatenate([np.stack([j, j + 1, j + k + 2], 1), np.stack([j, j + k + 2, j + k + 1], 1)]), UP, U, (1.0, 1.0, 1.0))); M.append(flat(Q, PINK, y, c))
    for q in (-1, 1):                                                         # it looks east, at whoever flies in under the bow
        ex, ez = x0 + 3.4, z0 + 6.4 * q; e = y
        for rx, rz, col, dx, n in ((5.2, 5.2, K, 0, 24), (4.5, 4.5, BONE, 0, 24), (2.9, 2.9, "#58e0b0", .9, 18), (0.8, 2.3, K, .9, 12), (0.6, 0.6, "#ffffff", 2.1, 8)):
            e += 0.012; M.append(flat(disc(ex + dx, ez - (0.9 if col == "#ffffff" else 0) * 1.0, rx, rz, n), col, e))
        e += 0.012; M.append(flat([(ex - 5.6, ez - 5.0 * q), (ex - 3.2, ez - 5.2 * q), (ex + 0.4, ez + 5.4 * q), (ex - 5.4, ez + 5.6 * q)], K, e))      # a lid, half down: it was asleep
    for t in range(5):
        M.append(flat(disc(x0 - 12.5 + 1.5 * (t % 2), z0 - 7 + 3.5 * t, 1.1 + .3 * (t % 3), .9 + .3 * (t % 2), 10), art.WINE, y + .012))
    m = mf.concat(M); c4.put(S, m, "crew"); print("  octopus: arms %d, all %d triangles" % (n0, m.nt))


# ================================================================================================= boxes and sheds
def panel(c, f, w, h, cell, crop=None):
    """A face from the crew sheet on a wall. c: middle, f: where it looks. crop: (from, to) across the face, the ink frame then comes from two extra strips."""
    f = unit(f); r = np.cross(f, UP); x0, y0 = 6.0 * (cell % 2), art.CELL[1] * (cell // 2); V, U, I = [], [], []; e = .012

    def quad(a, b, ua, ub):
        i = len(V); V.extend([c + r * a - UP * h / 2, c + r * b - UP * h / 2, c + r * b + UP * h / 2, c + r * a + UP * h / 2]); U.extend([(ua / 12, (y0 + e) / 12), (ub / 12, (y0 + e) / 12), (ub / 12, (y0 + art.CELL[1] - e) / 12), (ua / 12, (y0 + art.CELL[1] - e) / 12)]); I.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])
    if crop is None:
        quad(-w / 2, w / 2, x0 + e, x0 + 6 - e)
    else:
        g = .10; quad(-w / 2 + g, w / 2 - g, x0 + crop[0], x0 + crop[1]); quad(-w / 2, -w / 2 + g, x0 + .03, x0 + .06); quad(w / 2 - g, w / 2, x0 + .03, x0 + .06)
    return c4.mesh(V, I, f, U, (1.0, 1.0, 1.0))


ENDS = ((1.9, 4.1), (1.9, 4.1), (1.5, 3.6), (1.95, 4.05), (3.5, 5.5), (1.45, 3.65))


def boxes(S):
    G = S.G; at = G["at"]; out = []; gone = 0; n = 0
    for (x, y, z, yaw, L) in BOXES:
        if y > 10:                                                            # the three on deck have theirs
            continue
        M = at(x, y, z, yaw); k0 = (n * 5 + 1) % 6; n += 1
        for it in S.items("iron"):
            P = (it.mesh.P.astype(float) - M[:3, 3]) @ M[:3, :3]; ok = (np.abs(P[:, 0]) < 1.36) & (P[:, 1] > -0.02) & (P[:, 1] < 2.62) & (np.abs(P[:, 2]) < L / 2 + 0.02); k = ok[it.mesh.I].all(1)
            if not k.any():
                continue
            c = P[it.mesh.I].mean(1); side = k & ((np.abs(c[:, 0]) > 1.215) | (np.abs(c[:, 2]) > L / 2 - 0.01)); top = np.zeros(it.mesh.nv, bool); top[it.mesh.I[k & ~side].ravel()] = True; it.mesh.C[top, :3] = np.float32(rgb(art.COATS[k0]) * RATIO["iron"]); gone += int(side.sum()); S.swap(it, it.mesh.select(~side))
        m = 2 if L > 9 else 1
        for q in (-1, 1):
            f = M[:3, :3] @ np.array([q, 0, 0.0]); r = np.cross(f, UP); o = M[:3, 3] + M[:3, :3] @ np.array([q * 1.24, 1.3, 0.0])
            for i in range(m):
                out.append(panel(o + r * (L / m) * (i - (m - 1) / 2), f, L / m, 2.6, (k0 + 3 * i + (q > 0)) % 6 if m > 1 else (k0 if q < 0 else (k0 + 2) % 6)))
            f = M[:3, :3] @ np.array([0, 0, 1.0 * q]); e = (k0 + (3 if q > 0 else 1)) % 6; out.append(panel(M[:3, 3] + M[:3, :3] @ np.array([0, 1.3, q * (L / 2 + 0.012)]), f, 2.48, 2.6, e, ENDS[e]))
    m = mf.concat(out); c4.put(S, m, "crew"); print("  containers: %d, %d old triangles out, %d new" % (n, gone, m.nt))


def eye(c, x, y, r, iris, look=(0.0, 0.0), lid=None, tilt=0.0, open_=0.3):
    c.disc(x, y, r, BONE); c.disc(x + look[0] * r * 0.4, y + look[1] * r * 0.4, r * 0.56, iris, 0.0, up=0); z = c.z; c.z += c.STEP * 2; c.disc(x + look[0] * r * 0.5, y + look[1] * r * 0.5, r * 0.27, K, 0.0, up=0); c.z += c.STEP * 1.5
    if lid:
        c.lid(x, y, r, lid, open_, tilt)
    c.z = z + c.STEP * 4


def cut(center, facing, line, step, q=0.7):
    c = cp.Cut(center, facing); c.INK, c.LINE, c.STEP, c.q = K, line, step, q; return c


def mouth(c, w, h, lip, col, n, tooth):
    """A door that is a mouth: lips round it, teeth from above. The way through stays free."""
    a, b = w / 2, h; c.stroke([(-a - lip * .5, 0.02), (-a - lip * .5, b + lip * .5), (a + lip * .5, b + lip * .5), (a + lip * .5, 0.02)], lip * 1.45, K); c.z += c.STEP; c.stroke([(-a - lip * .5, 0.02), (-a - lip * .5, b + lip * .5), (a + lip * .5, b + lip * .5), (a + lip * .5, 0.02)], lip, col); c.z += c.STEP
    for i in range(n):
        x0, x1 = -a + w * i / n, -a + w * (i + 1) / n; H = tooth * (1.0, .72, .88)[i % 3]; m = (x0 + x1) / 2; g = (x1 - x0) * .05; c.flat([(x0 - g, b + .02), (x1 + g, b + .02), (m, b - H - g * 3.2)], K, c.z); c.flat([(x0 + g, b + .02), (x1 - g, b + .02), (m, b - H + g)], BONE, c.z + c.STEP)
    c.z += c.STEP * 2


HUES = ("#ff8f3a", "#35c9a2", "#ff5d5d", "#4c9dff"); VIOLET, DEEP = "#8350e6", "#6a3cc8"


def sheds(S):
    G = S.G; at = G["at"]; x0, x1, z0, z1, e, rg = G["SHED"]; zc = (z0 + z1) / 2; out = []
    for it in S.items("roof"):                                                # what color the sheets are
        P = it.mesh.P.astype(float); C = it.mesh.C[:, :3]; k = (P[:, 0] > x0 - 1.5) & (P[:, 0] < x1 + 1.5) & (P[:, 2] > z0 - 1.5) & (P[:, 2] < z1 + 1.5); roof = k & (P[:, 1] > e - 0.6) & (np.abs(it.mesh.N[:, 1]) > 0.5); C[k] = np.float32(rgb(VIOLET)); C[roof] = np.float32(rgb(DEEP))
        for i, (hx, hz, yaw, w, d, h) in enumerate(HUTS):
            k = np.hypot(P[:, 0] - hx, P[:, 2] - hz) < 0.62 * math.hypot(w, d) + 0.5; up = k & (P[:, 1] > h - 0.05) & (np.abs(it.mesh.N[:, 1]) > 0.5); C[k] = np.float32(rgb(HUES[i % 4])); C[up] = np.float32(np.array(rgb(HUES[i % 4])) * [.72, .50, .78])
        it.mesh.C[:, :3] = C
    DOORS = [("z", z1, 1, 54.0, 64.0, 7.0), ("z", z1, 1, 92.0, 104.0, 7.0), ("z", z0, -1, 60.0, 70.0, 6.0), ("z", z0, -1, 98.0, 108.0, 6.0), ("x", x0, -1, -110.0, -98.0, 9.0), ("x", x1, 1, -113.0, -95.0, 13.6)]
    for i, (ax, a, sg, u0, u1, h) in enumerate(DOORS):
        m = (u0 + u1) / 2; p, f = (((m, 0.0, a + sg * 0.46), (0, 0, sg)) if ax == "z" else ((a + sg * 0.46, 0.0, m), (sg, 0, 0))); c = cut(p, f, 0.16, 0.03, 0.55); mouth(c, u1 - u0, h, 0.62, PINK, 8 if u1 - u0 < 15 else 11, 1.25); c.o = np.array(p, float) - unit(f) * 0.40; c.z = 0.03
        if h < 12:
            for q in (-1, 1):
                eye(c, q * 2.7, h + 3.75, 1.75, (GOLD, MINT, "#ff8a2a")[i % 3], (-.35 * q, -.6), RED if i % 2 else PINK, -13 * q, .30)
        else:
            for q in (-1, 1):
                eye(c, q * 2.6, h + 3.3, 1.45, GOLD, (-.3 * q, -.6), PINK, -13 * q, .30)
        out.append(c.mesh())
    n1 = sum(m.nt for m in out)
    for i, (hx, hz, yaw, w, d, h) in enumerate(HUTS):
        M = at(hx, 0, hz, yaw)
        for q in (-1, 1):
            f = M[:3, :3] @ np.array([0, 0, 1.0 * q]); c = cut(M[:3, 3] + M[:3, :3] @ np.array([0, 0, q * (d / 2 + 0.265)]), f, 0.06, 0.014, 0.42); mouth(c, 3.6, 3.0, 0.26, (PINK, GOLD, MINT, "#ff8a2a")[i % 4], 5, 0.55); c.z = 0.0
            for s in (-1, 1):
                eye(c, s * 1.55, 3.98, 0.52, (MINT, "#ff5aa2", GOLD, "#ff8a2a")[i % 4], (-.4 * s, -.5), HUES[(i + 2) % 4], -12 * s, .35)
            out.append(c.mesh())
    m = mf.concat(out); c4.put(S, m, "glow"); print("  shed doors: %d, huts: %d triangles" % (n1, m.nt - n1))


# ================================================================================================= the light outdoors
KEEP = ("hull", "deck", "inner", "tide", "mural", "decal", "grate", "leaf")


def before(S):
    G = S.G; skip = {S.MAT[k].name for k in tuple(G["UNLIT"]) + KEEP if k in S.MAT}; S.raw = {id(it): it.mesh.C[:, :3].copy() for it in S.s.items if it.visible and S.s.mats[it.mat].name not in skip and it.mesh.nt}


def ink_steps(v):
    """Gray iron: ink, indigo, lavender, cream."""
    return np.stack([np.interp(v, [0.16, 0.30, 0.36, 0.52, 0.80, 1.0], q) for q in ((0.12, 0.26, 0.38, 0.70, 0.96, 1.0), (0.08, 0.20, 0.30, 0.64, 0.88, 0.95), (0.21, 0.52, 0.74, 0.94, 0.86, 0.78))], 1)


def printed(S, key, C, P, N):
    """What the old weathered color of a thing becomes outdoors."""
    if key not in ("iron", "paint", "cloth", "conc", "ply", "scrap"):
        return C
    C = C / RATIO.get(key, 1.0); v = C.max(1); lo = C.min(1); sat = (v - lo) / np.maximum(v, 1e-6)
    if key == "ply":
        return np.where((np.abs(P[:, 1]) < 0.02)[:, None] | (C.min(1) * RATIO["ply"] > 0.999)[:, None], 1.0, np.clip(v * 1.15, 0, 1.0)[:, None] * [1.0, 0.86, 0.92])
    if key == "scrap":
        return C * 1.25
    if key == "conc":
        r = np.where((sat < 0.22)[:, None], np.stack([np.interp(v, [0.2, 0.55, 0.8, 1.05], q) for q in ((.24, .62, .98, 1.05), (.20, .52, .88, 1.0), (.42, .80, .80, .84))], 1), np.clip(C * 1.18, 0, 1.15)); g = (C[:, 1] > C[:, 0] * 1.15) & (sat > 0.2); r[g] = np.stack([v[g] * .35, v[g] * 1.25, v[g] * 1.15], 1)
        x, y, z = P.T; slip = (x > 49.9) & (x < 122.1) & (z < -59.5) & (z > -78.1); r[slip] = rgb("#33b3a6"); wall = (x < -249.5) & (y < 9.2); r[wall] = rgb("#8a5be0"); r[wall & (N[:, 1] > .8)] = rgb("#ffd27a"); return r
    want = np.where(sat > 0.72, sat, np.minimum(sat * 1.5, 0.76)); top = np.clip(v * 1.28 + 0.06, 0, 1.0); hue = (v[:, None] - C) / np.maximum(v - lo, 1e-6)[:, None]; rich = top[:, None] * (1 - hue * want[:, None]); w = np.clip((sat - 0.24) / 0.12, 0, 1)[:, None]; return np.where((v > 1.12)[:, None], C, ink_steps(v) * (1 - w) + rich * w)


def after(G):
    """What sees the sky gets the printers' light: one step for each way a face can look. What stands under a roof keeps the baked one."""
    S = coat.S; s = S.s; MAT = S.MAT; jobs = [it for it in s.items if id(it) in S.raw and len(it.mesh.C) == len(S.raw[id(it)])]; P = np.concatenate([it.mesh.P for it in jobs]).astype(float); N = np.concatenate([it.mesh.N for it in jobs]).astype(float); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    from mapforge.raycast import BVH
    air = {MAT[k].name for k in ("glow", "beam", "sea", "moon", "ink", "tide", "decal", "grate", "cloth", "crew") if k in MAT}; solid = [it for it in s.items if it.visible and s.mats[it.mat].name not in air]; bvh = BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in solid]).astype(np.float32)); key = np.concatenate([np.round(P * 6), np.round(N * 2)], 1).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); p, n = P[idx], N[idx]; sky = np.zeros(len(p)); D = [(0, 1.0, 0)] + [(0.75 * math.sin(a), 0.66, 0.75 * math.cos(a)) for a in np.arange(6) * math.pi / 3 + 0.3]
    for d in D:
        d = unit(np.array(d)); go = n @ d > -0.35; o = p + n * 0.05 + d * 0.03; t, tri, _, _ = bvh.intersect(o[go], np.tile(d, (int(go.sum()), 1)), 70.0); q = np.zeros(len(p)); q[go] = tri < 0; sky += q / len(D)
    free = np.clip(sky * 3.2, 0, 1)[inv][:, None]; moon = np.array([math.sin(math.radians(G["MOON_AZ"])), 0.0, math.cos(math.radians(G["MOON_AZ"]))]); up, side = N[:, 1], N @ moon; E = np.where(up > 0.55, 1.0, np.where(side > 0.45, 1.06, np.where(side > -0.35, 0.90, 0.76))); E = np.where(up < -0.45, 0.62, E)[:, None] * np.ones(3); env = G["env_light"](N); at = 0; tot = 0; names = {MAT[k].name: k for k in ("iron", "paint", "cloth", "ply", "conc", "scrap")}
    for it in jobs:
        k = it.mesh.nv; raw = printed(S, names.get(s.mats[it.mat].name, ""), S.raw[id(it)].astype(float), P[at:at + k], N[at:at + k]); lit = it.mesh.C[:, :3].astype(float); f = free[at:at + k]; it.mesh.C[:, :3] = np.float32(np.clip(lit * (1 - f) + raw * E[at:at + k] / env[at:at + k] * f, 0, 2.6)); at += k; tot += float(f.sum())
    print("  printed light: %d of %d corners see the sky" % (tot, len(P)))


# ================================================================================================= all of it
def early(G):
    box0, hut0 = G["container"], G["hut"]

    def container(x, y, z, yaw, tint, L=6.1, door=False):
        BOXES.append((float(x), float(y), float(z), float(yaw), float(L))); return box0(x, y, z, yaw, tint, L, door)

    def hut(x, z, yaw, w, d, h, *a, **kw):
        HUTS.append((float(x), float(z), float(yaw), float(w), float(d), float(h))); return hut0(x, z, yaw, w, d, h, *a, **kw)
    G["container"], G["hut"] = container, hut


def bows(S):
    """The two halves of the bow stand open like cheeks: the inside is flesh."""
    n = 0
    for it in S.items("inner"):
        P = it.mesh.P; k = (P[:, 0] < -150.3)[it.mesh.I].all(1)
        if k.any():
            v = np.unique(it.mesh.I[k]); c = it.mesh.C[v, :3].astype(float); it.mesh.C[v, :3] = np.float32(np.clip(c.mean(1, keepdims=True), .6, 1.1) * np.array(rgb("#ff6f7d")) * 1.1); n += int(k.sum())
    print("  bow doors: %d triangles in the color of a cheek" % n)


def visible(G):
    s = G["s"]; vis = {}
    for it in s.items:
        if it.visible:
            vis[s.mats[it.mat].name] = vis.get(s.mats[it.mat].name, 0) + it.mesh.nt
    return vis


def coat(G):
    real = c3.coat; inner = c3.c1.coat

    def first(G_):
        inner(G_)                                                             # second coat, then the pages of the fourth, then mine: the third coat measures them after that

    def third(G_):
        mine = c3.c1.coat                                                     # what the fourth coat has put there by now

        def swapped(G__):
            mine(G__); pages(G__)
        c3.c1.coat = swapped; real(G_); third.S = c3.coat.S
    del first; c3.coat = third; c4.coat(G); S = coat.S = c3.coat.S; b = S.b; bows(S); ground(S); octopus(S); boxes(S); sheds(S); before(S); vis = visible(G); n = sum(vis.values()); G["GEO_LIMIT"] += max(0, S.b - b) + 300000; G["TRI_BUDGET"] = TOTAL
    print("  beast: %d in view, room for %d: %s" % (n, TOTAL - n, ", ".join("%s %d" % q for q in sorted(vis.items(), key=lambda q: -q[1]))))
    if DRY:
        raise SystemExit("dry run ends here")


coat.early, coat.lod, coat.shown, coat.after = early, c4.coat.lod, c4.coat.shown, after


def trim(G, out):
    c4.trim(G, out); mp = os.path.join(out, "map.json"); man = json.load(open(mp)); drop = set(); MAT = G["MAT"]; plain = {MAT[k].name for k in ("slab", "dirt", "ply", "roof", "conc", "deck", "iron", "crew", "inner")}
    for r in man["materials"]:
        if r["name"] in plain:
            for k in ("roughnessMap", "metallicMap", "occlusionMap", "normal"):
                drop.add(r.get(k) or ""); r[k] = ""
            r["roughness"], r["metallic"] = 0.92, 0.0
    json.dump(man, open(mp, "w"), separators=(",", ":")); used = {r.get(k) for r in man["materials"] for k in ("color", "normal", "roughnessMap", "metallicMap", "occlusionMap", "emissionMap")}
    for f in drop - used - {""}:
        os.remove(os.path.join(out, f))
    from PIL import Image
    for r in man["materials"]:                                                # the posters hang three meters up and higher: half the size, edges kept clean
        if r["name"] == MAT["decal"].name:
            f = os.path.join(out, r["color"]); im = Image.open(f).convert("RGBA")
            if im.width > 512:
                a = np.asarray(im, float) / 255; w = a[..., 3:]; q = [np.asarray(Image.fromarray(np.float32(c)).resize((512, 512), Image.LANCZOS)) for c in np.moveaxis(np.concatenate([a[..., :3] * np.maximum(w, 1 / 255), w], 2), 2, 0)]; al = np.clip(q[3], 0, 1); c = np.stack(q[:3], 2) / np.maximum(al, 1 / 255)[..., None]; Image.fromarray(np.uint8(np.clip(np.concatenate([c, al[..., None]], 2), 0, 1) * 255 + 0.5), "RGBA").save(f)
    print("  beast: textures %.1f MB with the sky, %d materials" % (cb.textures_mb(out), len(man["materials"])))


SUBS = [("set_environment(); assemble()\n", "COAT.early(globals()); set_environment(); assemble()\n"), ("lod = np.minimum(dist[g] * px * sc / cosv ** 0.5, 0.5)", "lod = np.minimum(dist[g] * px * sc * COAT.lod(r, P[g]) / cosv ** 0.5, 0.5)"), ('a[:, :3] *= vc[g, :3]', 'a[:, :3] *= vc[g, :3]; keep[g] &= COAT.shown(r, md, I[g], d[q[g]])'),
        ("        bake_light()                                                         # also", "        bake_light(); COAT.after(globals())  # also")]
if __name__ == "__main__":
    args = list(sys.argv[1:]); sys.argv = [sys.argv[0], "--no-preview"] + [a for a in args if a == "--check"]; G = cb.run(SLUG, __file__, coat, trim, subs=SUBS)
