#!/usr/bin/env python3
"""SPILLWAY's second coat. Runs the untouched build_spillway.py with new ink in its color constants, then adds on top:

  CRYBABY, the whole wall of the dam as one crying face with hair that stands 60 m over the crest; umbrellas with decks,
  a duck on the lake of ink, teeth in the flood, murals on what you look at from a start, two boost lines.

Only adds: coatkit.only_added proves that gameplay, boxes and collision of the old map are all still there.
  coat_spillway.py [--no-ao] [--keep-sky] [--install]"""
import json
import math
import os
import re
import sys

import numpy as np

import coatkit as ck
import coat_spillway_art as art
from coatkit import frame, mf, nz, rgb, spline, unit
from coat_spillway_art import APRICOT, BLUE, CORAL, CREAM, CYAN, INK, NAVY, PALE, RUSSET, TANG, ULTRA
from mapforge.raycast import BVH

SLUG = "spillway"; UP = np.array([0, 1.0, 0]); AO = "--no-ao" not in sys.argv
OUT = os.path.join(ck.HERE, "build", SLUG); BACKUP = os.path.join(ck.LANE, SLUG, "backup", "forge-spillway.20261222_1902")


# ================================================================================================= the base map in new ink
def base():
    """build_spillway.py as it stands, with other colors. Every random draw stays, so every box and triangle does too."""
    src = open(os.path.join(ck.HERE, "build_spillway.py")).read()

    def sub(old, new):
        nonlocal src
        if src.count(old) != 1:
            raise SystemExit("build_spillway.py changed: %d x %r" % (src.count(old), old[:70]))
        src = src.replace(old, new)
    sub("SUN_AZ, SUN_EL = 162.0, 21.0", "SUN_AZ, SUN_EL = %.1f, %.1f" % art.SUN)
    sub('SPRAY_COLS = ["#ff2e88", "#c8ff2e", "#efe6d2", "#151217", "#7dffd0", "#ffb03a"]', 'SPRAY_COLS = ["%s", "%s", "%s", "%s", "%s", "%s"]' % (CORAL, TANG, CREAM, INK, CYAN, APRICOT))
    sub("    DECALS.append(eye)\n", "")                                                          # the Eye is redrawn four times as large
    sub("PALE = (1.0, 0.98, 0.95)\n", "PALE = (1.0, 0.98, 0.95)\nMUSTARD, REDLEAD, HOTPINK, TEAL, OXBLOOD, SEAGREEN, RUST = (1.0, 0.50, 0.10), (1.0, 0.31, 0.22), (1.0, 0.33, 0.24), (0.16, 0.27, 0.86), (0.98, 0.32, 0.24), (0.20, 0.56, 0.98), (0.70, 0.28, 0.10)\nSOOT, INK, BONE = (0.13, 0.16, 0.42), (0.09, 0.11, 0.30), (0.98, 0.90, 0.76)\n")
    sub('mf.mat.flat("#131115", roughness=0.94', 'mf.mat.flat("#1d2fae", roughness=0.94'); sub('mf.mat.water(color="#56666e", deep="#3c4a54"', 'mf.mat.water(color="#2c55e6", deep="#1a2f9c"')
    sub('mf.mat.neon("#ff2e88", 1.5, name="neon_hot_pink")', 'mf.mat.neon("%s", 1.5, name="neon_coral")' % CORAL); sub('mf.mat.neon("#7dffd0", 1.3', 'mf.mat.neon("%s", 1.3' % CYAN); sub('dark_m = mf.mat.flat("#201d23"', 'dark_m = mf.mat.flat("#1a2160"')
    sub("np.array([0.30, 0.30, 0.34])", "np.array([0.22, 0.30, 0.86])"); sub("np.array([0.88, 0.66, 0.52])", "np.array([1.0, 0.62, 0.36])"); sub("(1 - 0.5 * damp) * (1 - damp * (1 - np.array([0.86, 1.0, 0.92])))", "(1 - 0.30 * damp) * (1 - damp * (1 - np.array([0.55, 0.72, 1.15])))")
    sub('paints = [np.array(BONE) * 1.05, np.array(BONE) * 0.9, np.array([0.72, 0.62, 0.54]), np.array([0.64, 0.68, 0.64]), np.array([0.78, 0.58, 0.50]),\n              np.array([0.60, 0.62, 0.70]), np.array([0.84, 0.78, 0.60])]', "paints = [np.array(BONE), np.array([1.0, 0.52, 0.20]), np.array([0.30, 0.55, 1.0]), np.array([1.0, 0.36, 0.28]), np.array([1.0, 0.74, 0.40]), np.array([0.22, 0.32, 0.90]), np.array([0.50, 0.86, 1.0])]")
    sub('mf.mat.wood_planks(color="#6c5a4e", dark="#33282a"', 'mf.mat.wood_planks(color="#c9a27c", dark="#2a2f7c"'); sub('"sp_spray", 1.0, size=1024', '"sp_spray", 1.0, size=512')
    src = re.sub(r'"#ff2e88", intensity', '"%s", intensity' % CORAL, src); src = re.sub(r'"#7dffd0", intensity', '"%s", intensity' % CYAN, src)
    g = {"__name__": "spillway_base", "__file__": os.path.join(ck.HERE, "build_spillway.py")}; exec(compile(src, "build_spillway.py", "exec"), g)
    return g


G = base(); s = G["s"]; arc_pt, face_r, CREST, ARC_Z = G["arc_pt"], G["face_r"], G["CREST"], G["ARC_C"][1]
art.register(mf, G)


def recolor():
    """The land: apricot dust with ultramarine shade, gorge walls that keep the printed waves clear, a warm shore."""
    for it in s.items:
        if not it.visible or s.mats[it.mat] not in (G["rim_m"], G["rock_m"], G["mud_m"], G["tar_m"], G["road_m"], G["water_m"]):
            continue
        m = it.mesh; X, Y, Z = m.P[:, 0].astype(float), m.P[:, 1].astype(float), m.P[:, 2].astype(float); mat = s.mats[it.mat]
        if mat in (G["tar_m"], G["water_m"]):
            far = ck.smooth(500, 3000, np.hypot(X, Z))[:, None]; m.C[:, :3] = np.float32(np.array([0.95, 0.97, 1.0]) * (1 - far) + np.array([1.25, 1.0, 1.1]) * far); continue
        if mat is G["road_m"]:
            m.C[:, :3] = np.float32((0.98 + 0.10 * nz.fbm2(X / 23, Z / 23, 2, seed=5))[:, None]); continue
        if m.nt < 400:                                                                         # boulders on the rims
            m.C[:, :3] = np.float32(m.C[:, :3] * [1.5, 1.35, 1.6]); continue
        old = np.maximum(G["terrain_tone"](X, Y, Z), 0.05); worn = np.clip((m.C[:, :3] / old).mean(1), 0.6, 1.3)[:, None]
        big = nz.fbm2(X / 80, Z / 80, 3, seed=22); shade = ck.smooth(0.02, 0.30, nz.fbm2(X / 88 + 4, Z / 88, 3, seed=28))[:, None]
        if mat is G["rock_m"]:
            c = (0.92 + 0.20 * big)[:, None] * (0.80 + 0.28 * ck.smooth(0, 90, Y))[:, None] * np.ones(3)
        elif mat is G["mud_m"]:
            c = (0.96 + 0.14 * big)[:, None] * np.array([1.0, 0.98, 0.96])
        else:
            c = (1.0 + 0.16 * big)[:, None] * ((1 - shade) * np.array([1.12, 1.02, 0.95]) + shade * np.array([0.92, 0.62, 0.66])); h = ck.smooth(215, 420, Y)[:, None]; c = c * (1 - h) + np.array([0.62, 0.66, 1.45]) * h
        m.C[:, :3] = np.float32(c * worn ** 0.7)
    for it in s.items:                                                                          # what runs down the face lies on top of the new paint
        if it.visible and not it.collide and s.mats[it.mat] in (G["soot_m"], G["mint"]):
            P = it.mesh.P; r = np.hypot(P[:, 0], P[:, 2] - ARC_Z); y = P[:, 1]; k = (r > face_r(y) - 0.6) & (r < face_r(y) + 0.1) & (y > 3) & (np.abs(P[:, 0]) < 215) & (P[:, 2] > -90)
            if k.any():
                f = np.where(k, (r - 0.62) / np.maximum(r, 1e-6), 1.0); P[:, 0] *= f; P[:, 2] = ARC_Z + (P[:, 2] - ARC_Z) * f
        if it.visible and s.mats[it.mat] is G["road_m"] and it.mesh.nt > 500:                      # the wave scales run along the crest
            it.mesh.UV[:, 1] -= 243.0


# ================================================================================================= shapes
def quad_grid(P, close=False):
    Q = np.roll(P, -1, 1) if close else P[:, 1:]; A = P if close else P[:, :-1]
    return np.stack([A[:-1], A[1:], Q[1:], Q[:-1]], 2)


def cells_mesh(Q, N, col, uv=None):
    n = len(Q); V = Q.reshape(-1, 3); I = (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); NN = N.reshape(-1, 3); I = np.where(((f * NN[I[:, 0]]).sum(1) < 0)[:, None], I[:, ::-1], I)
    m = mf.Mesh(V, I, NN, V[:, [0, 1]] / 3.0 if uv is None else uv); m.C[:, :3] = np.float32(np.repeat(col, 4, 0)); return m


class Rain(ck.Coat):
    """Boost hoops here are tears."""
    def hoop(self, c, t, R, color, seg=20, r=0.16, rim=None):
        M = frame(c, t); a = np.linspace(0, 2 * math.pi, seg + 1)[:-1]; peak = np.maximum(np.sin(a), 0) ** 7; rad = R * (1 + 0.62 * peak)
        for k, (w, key, tint) in enumerate(((r, "glow", color), (r * 0.9, "paint", NAVY))):
            e = np.stack([np.cos(a) * (rad + k * r * 1.8) * (1 - 0.45 * peak), np.sin(a) * (rad + k * r * 1.8), 0 * a], 1); ring = e @ M[:3, :3].T + M[:3, 3]; out = (ring - M[:3, 3]) / np.linalg.norm(ring - M[:3, 3], axis=1, keepdims=True); z = M[:3, 2]
            V = np.concatenate([ring + w * out, ring + w * (-0.5 * out + 0.87 * z), ring + w * (-0.5 * out - 0.87 * z)]); N = np.concatenate([out, -0.5 * out + 0.87 * z, -0.5 * out - 0.87 * z])
            I = np.array([x for j in range(3) for q in range(seg) for g in [(j * seg + q, j * seg + (q + 1) % seg, ((j + 1) % 3) * seg + (q + 1) % seg, ((j + 1) % 3) * seg + q)] for x in ((g[0], g[1], g[2]), (g[0], g[2], g[3]))])
            f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); I = np.where(((f * N[I].mean(1)).sum(1) < 0)[:, None], I[:, ::-1], I); self.B(key, mf.Mesh(V, I, N, V[:, :2]), rgb(tint))


# ================================================================================================= CRYBABY: paint on the wall
CONC = rgb("#e2d3b8") * 0.97


def F(u, y, off):
    """u metres east of the middle of the dam, at height y, off metres in front of the concrete."""
    r = np.asarray(face_r(np.asarray(y, float))) - off; a = np.asarray(u, float) / r
    return np.stack([r * np.sin(a), np.broadcast_to(np.asarray(y, float), np.shape(a)), ARC_Z + r * np.cos(a)], -1)


class Wall(object):
    """Flat shapes on the downstream face. They carry the concrete's own texture, so they read as paint on it."""
    def __init__(self):
        self.m = []

    def grid(self, U, Y, off, col):
        """U, Y: (n, m) lattice. col: one color or (n, m, 3)."""
        P = F(U, Y, off); n, k = U.shape; c = np.broadcast_to(rgb(col) if np.ndim(col) < 3 else col, (n, k, 3)); i, j = np.meshgrid(np.arange(n - 1), np.arange(k - 1), indexing="ij"); a = (i * k + j).reshape(-1); I = np.concatenate([np.stack([a, a + 1, a + k + 1], -1), np.stack([a, a + k + 1, a + k], -1)])
        V = P.reshape(-1, 3); N = np.stack([-V[:, 0], np.full(len(V), 45.0), ARC_Z - V[:, 2]], -1); N /= np.linalg.norm(N, axis=1, keepdims=True); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); ok = np.linalg.norm(f, axis=1) > 1e-3; I, f = I[ok], f[ok]; I = np.where(((f * N[I[:, 0]]).sum(1) < 0)[:, None], I[:, ::-1], I)
        m = mf.Mesh(V, I, N, np.stack([U.reshape(-1), Y.reshape(-1) * 1.02], -1)); m.C[:, :3] = np.float32(np.clip(c.reshape(-1, 3) / CONC, 0, 1.7)); self.m.append(m)

    def blob(self, u, y, rx, up, down, off, col, low=None, p=0.5, n=None):
        """An eye shape: two arcs over the same width. low: another color at the bottom."""
        n = n or max(5, int(rx * 2 / 8) | 1); a = np.linspace(-math.pi / 2, math.pi / 2, n + 2); x = np.sin(a); h = np.maximum(1 - x * x, 0) ** p; U = np.repeat((u + rx * x)[:, None], 3, 1); Y = np.stack([y - down * h, np.full(n + 2, y + (up - down) / 2 * 0), y + up * h], 1); c = np.broadcast_to(np.stack([rgb(low or col), (rgb(low or col) + rgb(col)) / 2, rgb(col)]), (n + 2, 3, 3)); self.grid(U, Y, off, c)

    def stroke(self, pts, w, off, col, step=8.0):
        """A band along a path; w is a width or one per point."""
        p = np.array(pts, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(L[-1] / step) + 2); t = np.union1d(np.linspace(0, L[-1], n), L); q = np.stack([np.interp(t, L, p[:, k]) for k in (0, 1)], 1); W = np.interp(t, L, np.broadcast_to(w, len(p))) / 2; d = np.gradient(q, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); nn = np.stack([-d[:, 1], d[:, 0]], 1)
        a, b = q + nn * W[:, None], q - nn * W[:, None]; self.grid(np.stack([a[:, 0], b[:, 0]], 1), np.stack([a[:, 1], b[:, 1]], 1), off, col)

    def tri(self, a, b, c, off, col):
        m = [(np.array(a) + np.array(c)) / 2, (np.array(b) + np.array(c)) / 2]; self.grid(np.array([[a[0], b[0]], [m[0][0], m[1][0]], [c[0], c[0]]], float), np.array([[a[1], b[1]], [m[0][1], m[1][1]], [c[1], c[1]]], float), off, col)


def crybaby():
    w = Wall(); r = np.random.default_rng(4); half = lambda y: float(G["wall_half"](y))  # noqa: E731
    # the fringe: roots of the hair combed down over the forehead
    x = -186.0
    while x < 186:
        d = r.uniform(5.5, 9.5)
        if abs(x + d / 2) > 21:
            y0 = 168.4; drop = r.uniform(11, 20) * (1.0 if abs(x) < 120 else 0.62); w.tri((x - 0.8, y0), (x + d + 0.8, y0), (x + d * r.uniform(0.3, 0.7), y0 - drop - 2.2), 0.12, INK); w.tri((x, y0), (x + d, y0), (x + d * 0.5, y0 - drop), 0.20, (ULTRA, BLUE, NAVY, CYAN)[r.integers(4)])
        x += d * 0.86
    # shaved sides
    for _ in range(120):
        y = r.uniform(108, 160); u = r.uniform(112, half(y) - 6) * r.choice([-1, 1]) if half(y) > 122 else None
        if u:
            w.stroke([(u, y), (u + r.uniform(-0.6, 0.6), y - r.uniform(2.0, 4.0))], [1.1, 0.4], 0.12, ULTRA)
    # brows: up in the middle, down at the ends, the way a baby does it
    for e in (-1, 1):
        w.stroke([(e * 20, 152), (e * 38, 151), (e * 62, 144.5), (e * 90, 130)], [9, 13.5, 11, 3], 0.28, INK); w.stroke([(e * 22, 152.3), (e * 38, 151.6), (e * 62, 145.3), (e * 86, 132.5)], [4.5, 8, 6, 1], 0.36, ULTRA)
        for k in range(5):
            u = e * (28 + 12 * k); y = 158.5 - 0.10 * k * k * 6; w.tri((u - 3, y - 4), (u + 3, y - 4), (u + e * 4.5, y + 5 - k * 0.4), 0.28, INK)
    # smeared shadow, the eye, the lid, the ink
    w.blob(0, 103, 92, 43, 37, 0.12, ULTRA, NAVY, 0.62); w.blob(0, 103, 80, 38, 32, 0.20, INK, None, 0.62); w.blob(0, 103, 72, 33, 27, 0.28, "#fff6e6", "#ffd9b8", 0.62)
    for e in (-1, 1):                                                                         # a vein or six
        for k, (y0, y1, y2) in enumerate(((103, 106, 103), (108, 112, 116), (97, 95, 90))):
            w.stroke([(e * 66, 103 + (y0 - 103) * 0.6), (e * 54, y1), (e * 41, y2)], [1.7, 1.2, 0.4], 0.34, CORAL)
            w.stroke([(e * 54, y1), (e * 46, y1 + (5 if k % 2 else -4))], [1.1, 0.4], 0.34, CORAL)
    for rad, col, off in ((29, INK, 0.36), (26, TANG, 0.43), (19, APRICOT, 0.50)):
        w.blob(0, 103, rad, min(rad, 31), rad if rad < 27 else 26, off, col, RUSSET if col == TANG else None, n=9)
    for k in range(18):
        a = 2 * math.pi * (k + 0.5) / 18; c, q = math.cos(a), math.sin(a); w.stroke([(c * 13, 103 + q * 13), (c * 24, 103 + q * 24)], [1.0, 2.0], 0.55, RUSSET)
    w.blob(0, 103, 11.5, 21, 21, 0.60, INK, n=5); w.blob(-15, 116, 7.5, 6.5, 6.5, 0.66, "#ffffff", n=5); w.blob(12, 92, 3.6, 3.4, 3.4, 0.66, "#ffffff", n=3)
    a = np.linspace(-1, 1, 21); lid = 103 + 33 * (1 - a * a) ** 0.62; U = np.repeat((a * 74)[:, None], 2, 1); w.grid(U, np.stack([lid - 1.0 - 9.0 * (1 - a * a), lid + 7.0 * (1 - np.abs(a) ** 3) + 0.6], 1), 0.72, INK); w.grid(U * 0.96, np.stack([lid + 0.4, lid + 4.6 * (1 - np.abs(a) ** 3) + 0.4], 1), 0.80, CORAL)
    for k, a_ in enumerate(np.linspace(-0.92, 0.92, 9)):                                        # lashes like spikes
        u = 74 * a_; y = 103 + 33 * (1 - a_ * a_) ** 0.62 + 4; L = 14 - 4 * abs(a_); w.tri((u - 4.2, y), (u + 4.2, y), (u + 15 * a_, y + L), 0.64, INK)
    for k, a_ in enumerate((-0.80, -0.62, 0.62, 0.80)):
        u = 74 * a_; y = 103 - 27 * (1 - a_ * a_) ** 0.62 - 3; w.tri((u - 3, y), (u + 3, y), (u + 9 * a_, y - 10), 0.30, INK)
    w.grid(np.repeat((np.linspace(-64, 64, 17))[:, None], 2, 1), np.stack([103 - 27.5 * (1 - (np.linspace(-64, 64, 17) / 72) ** 2) ** 0.62, 103 - 27 * (1 - (np.linspace(-64, 64, 17) / 72) ** 2) ** 0.62 + 6.5 * (1 - (np.linspace(-1, 1, 17)) ** 2)], 1), 0.72, CYAN)      # the brim is full
    # the tears that drowned the town
    for e in (-1, 1):
        for u0, wd, y0, y1, ph in ((36, 13.5, 82, 27, 0.0), (57, 6.0, 92, 30, 2.0)):
            y = np.arange(y0, y1 - 0.1, -4.5); c = u0 * e + 1.7 * np.sin(y / 8.5 + ph) + e * (y0 - y) * 0.02; hw = wd / 2 * (0.80 + 0.22 * np.sin(y / 5.5 + ph) + 0.35 * ck.smooth(y1 + 14, y1, y))
            for ex, off, col in ((1.5, 0.80, INK), (0.0, 0.88, CYAN)):
                w.grid(np.stack([c - hw - ex, c + hw + ex], 1), np.repeat(y[:, None], 2, 1), off, col)
            w.grid(np.stack([c - hw * 0.62, c - hw * 0.28], 1), np.repeat(y[:, None], 2, 1), 0.95, "#ffffff"); w.grid(np.stack([c + hw * 0.35, c + hw * 0.80], 1), np.repeat(y[:, None], 2, 1), 0.95, BLUE)
        # blush, scar, freckles of rust
        w.blob(e * 88, 82, 15, 11, 11, 0.12, CORAL, TANG, n=5)
        for k in range(3):
            w.stroke([(e * 88 - 7 + 6 * k, 77), (e * 88 - 3 + 6 * k, 87)], 1.6, 0.20, INK)
    w.stroke([(92, 116.5), (118, 95)], 2.6, 0.20, INK)
    for k in range(5):
        c, y = 95 + 5.2 * k, 114 - 4.3 * k; w.stroke([(c - 3.2, y - 3.8), (c + 3.2, y + 3.8)], 1.7, 0.28, INK)
    # nose
    for e in (-1, 1):
        w.blob(e * 8.5, 67, 5.6, 3.8, 3.6, 0.20, INK, n=3); w.stroke([(e * 16.5, 74), (e * 19.5, 67.5), (e * 14, 62)], [1.2, 2.6, 1.0], 0.20, INK)
    # the wail
    a = np.linspace(-1, 1, 15); up, lo = 45 + 12 * (1 - np.abs(a) ** 3.0), 45 - 27 * (1 - np.abs(a) ** 2.6); U = np.repeat((a * 30)[:, None], 2, 1); w.grid(U * 1.12, np.stack([45 - 31 * (1 - np.abs(a) ** 2.6), 45 + 15.5 * (1 - np.abs(a) ** 3.0)], 1), 0.12, INK); w.grid(U, np.stack([lo, up], 1), 0.20, "#7a1626"); w.grid(U * 0.72, np.stack([lo * 0 + 17.5, 17.5 + 15 * (1 - a * a) ** 0.6], 1), 0.30, CORAL)
    for k in range(6):
        c = -20 + 8 * k; y = 45 + 12 * (1 - abs(c / 30) ** 3); h = (8, 9.5, 11, 11, 9.5, 8)[k]
        if k != 4:
            w.grid(np.array([[c - 3.5, c + 3.5], [c - 2.7, c + 2.7]]), np.array([[y - 0.2, y - 0.2], [y - h, y - h]]), 0.40, "#fff6e6" if k != 1 else TANG)
    s.add(mf.concat(w.m), G["conc"], collide=None, shadows=False, hung=True); print("  CRYBABY's face: %d triangles" % sum(m.nt for m in w.m))


# ================================================================================================= the hair
def spike(c, pts, r0, seed, stripe=CORAL):
    """One lock: eight facets, zigzag dye, a dull tip."""
    r = np.random.default_rng(seed); p = spline(pts, 0.5); n = 10; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, 1, n + 1) ** 0.92; C = np.stack([np.interp(t * L[-1], L, p[:, k]) for k in range(3)], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.array([0, 0, 1.0]); B = np.cross(T, S); B /= np.linalg.norm(B, axis=1, keepdims=True)
    R = r0 * np.interp(t, [0, 0.16, 0.45, 0.8, 1], [0.86, 1.0, 0.74, 0.34, 0.05]); a = np.arange(8) / 8 * 2 * math.pi; k = np.where(np.arange(8) % 2, 0.74, 1.0); N = np.cos(a)[None, :, None] * B[:, None] + np.sin(a)[None, :, None] * S[None, None]; P = C[:, None] + N * (R[:, None] * k)[..., None]; Q = quad_grid(P, True).reshape(-1, 4, 3); f = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); mid = np.repeat((C[:-1] + C[1:]) / 2, 8, 0); f = np.where((((Q.mean(1) - mid) * f).sum(1) < 0)[:, None], -f, f); f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9)
    col = []
    for i in range(n):
        for j in range(8):
            v = (i + (j % 2) * 0.9) / n; q = NAVY if v < 0.16 else ULTRA if v < 0.42 else stripe if v < 0.50 else BLUE if v < 0.72 else CYAN if v < 0.92 else CREAM; col.append(rgb(q) * (1.04 if j % 2 else 0.86) * r.uniform(0.95, 1.05))
    m = cells_mesh(Q, np.repeat(f[:, None], 4, 1), np.array(col)); c.B("paint", m); s.add(m.copy(), c.mat["paint"], collide="mesh", visible=False, hung=True)
    return C, R


PIVOT = np.array([0, 182.0, 55.0]); FAN = (12, 27, 41, 55, 69); TALL, FAT = 1.5, 1.25                      # tall enough to name it from the Arch, 350 m away


def hair(c):
    tips = []; curves = []
    for e in (-1, 1):
        for k, a in enumerate(FAN):
            v = math.radians(a) * e; x0 = e * (23.0 + 2.7 * k); z0 = 55.5 + (1.6 if k % 2 else -1.2); L = (81, 85, 83, 79, 73)[k] * TALL - 19; d = np.array([math.sin(v), math.cos(v), 0]); p1 = np.array([x0 + e * 0.6, 170 + 2.4 * (4 - k), z0]); base_ = PIVOT + np.array([e * (22.5 + 1.8 * k), 2.0 * (2 - k) * 0.6, z0 - 55]); tip = PIVOT + d * (L + 19) + [0, -0.7 * k, 0]
            C, _ = spike(c, [(x0, 146.5, z0), p1, base_ + d * 9, base_ * 0.42 + tip * 0.58, tip], (5.6 - 0.18 * k) * FAT, 40 + k + (7 if e > 0 else 0), CORAL if (k + (e > 0)) % 2 else TANG); tips.append(tip); curves.append(C)
    # a comb somebody lost in there, and a pin through two locks
    lean = unit((-math.sin(math.radians(34)), math.cos(math.radians(34)), 0)); M = frame(PIVOT + lean * 112 + [0, 0, 0.5], (0, 0, -1), lean); q = lambda x, y, z=0.0: (M @ np.array([x * 1.45, y * 1.45, z, 1.0]))[:3]  # noqa: E731
    c.rod(q(-11, 13), q(11, 13), 2.9, TANG, 6, "box"); c.rod(q(-11, 15.4), q(11, 15.4), 1.0, CREAM, 4)
    for k in range(9):
        c.rod(q(-10 + 2.5 * k, 12), q(-10 + 2.5 * k, -9 + (3 if k in (3, 4) else 0)), 0.9, TANG if k % 2 else APRICOT, 4, "box", r1=0.35)
    big = lambda x, y, z: (x * 1.5, 182 + (y - 182) * 1.75, 55 + (z - 55) * 1.3); pin = [big(*v) for v in ((18, 224, 48), (30, 216, 47), (44, 206, 47), (47, 200, 47), (43, 196.5, 47), (38, 199, 47), (26, 208, 48), (12, 219, 49))]; c.tube(spline(pin, 3.0), 1.05, "#dfe9ff", 6); c.bead(pin[-1], 3.8, CORAL, 3.8); s.add(mf.tube([tuple(v) for v in spline(pin, 6)], 1.1, 4), c.mat["paint"], collide="mesh", visible=False, hung=True)
    return tips, curves


# ================================================================================================= things that float
def umbrella(c, p, yaw, R, cols, cell):
    """A canopy you can hide under, a deck on its handle. The canopy stops bullets and you."""
    p = np.asarray(p, float); n = 10; H = 10.5; a = np.arange(2 * n) / (2 * n) * 2 * math.pi + math.radians(yaw); rows = []
    for h, w in ((0.0, 1.0), (0.52, 0.80), (0.86, 0.45), (1.0, 0.03)):
        sc = np.where(np.arange(2 * n) % 2, 1.0 - 0.10 * w, 1.0); dip = np.where(np.arange(2 * n) % 2, 0.9 * w ** 3, 0.0); rows.append(np.stack([p[0] + np.sin(a) * R * w * sc, np.full(2 * n, p[1] + H - 1.5 + h * R * 0.52) + dip, p[2] + np.cos(a) * R * w * sc], 1))
    G_ = np.array(rows); Q = quad_grid(G_, True).reshape(-1, 4, 3); f = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); f = np.where(f[:, 1:2] < 0, -f, f); f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9); col = np.array([rgb(cols[(j // 2) % len(cols)]) * (1.0 if j % 2 else 0.94) for _ in range(3) for j in range(2 * n)]); m = cells_mesh(Q, np.repeat(f[:, None], 4, 1), col); c.B("cloth", m); s.add(m.copy(), c.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True)
    top = p + UP * (H - 1.5 + R * 0.52); c.rod(p - UP * 0.2, top + UP * 1.6, 0.22, CREAM, 6, "box"); c.bead(top + UP * 1.8, 0.5, CORAL)
    for k in range(0, 2 * n, 4):
        c.rod(p + UP * (H - 4.0), G_[1, k], 0.06, INK, 3)
    t = np.linspace(0, math.pi, 7); y = math.radians(yaw); d = np.array([math.sin(y), 0, math.cos(y)]); c.tube([p - UP * 0.2, p - UP * 3.2] + [p - UP * (3.2 + 1.7 * math.sin(v)) + d * (1.7 - 1.7 * math.cos(v)) for v in t[1:]], 0.34, cols[0], 5)
    g = np.array([math.sin(y), 0, math.cos(y)]); r_ = np.array([math.cos(y), 0, -math.sin(y)]); q = lambda x, h, z: p + r_ * x + UP * h + g * z  # noqa: E731
    c.slab(p, (8.4, 0.35, 6.4), APRICOT, yaw=yaw, under=cols[0]); c.slab(q(0, 0.80, 3.05), (8.4, 1.25, 0.28), cols[0], yaw=yaw); c.slab(q(-2.2, 0.80, -3.05), (3.9, 1.25, 0.28), cols[0], yaw=yaw); c.panel(q(0, 0.80, 3.21), g, 8.3, 1.2, cell); c.panel(q(-2.2, 0.80, -3.21), -g, 3.8, 1.2, 7)
    for x, z in ((-4, -3), (4, -3), (4, 3), (-4, 3)):
        c.rod(q(x, 0.1, z), p + UP * (H - 4.0), 0.06, INK, 3)


def ball(c, center, R, col, n=12, m=8, solid=True, bend=None, low=None):
    """A smooth body from a stretched sphere. bend(P) moves the points in body units before stretching."""
    b = mf.sphere(1.0, n, m); P = b.P.astype(float); shade = P[:, 1].copy(); P = bend(P) if bend else P; R = np.asarray(R, float); b.P = np.float32(P @ np.diag(np.linalg.norm(R, axis=0)) @ (R / np.linalg.norm(R, axis=0)).T + center); b.recompute_normals(smooth=True); k = ck.smooth(-0.75, -0.10, shade)[:, None]; b.C[:, :3] = np.float32(rgb(col) * k + rgb(low or col) * (1 - k)); c.B("paint", b)
    if solid:
        s.add(b.copy(), c.mat["paint"], collide="mesh", visible=False, hung=True)


def duck(c, p, yaw, k, col="#ffc22e", low="#f08a1e", hair_=(ULTRA, CYAN)):
    """A bath duck gone wrong. k: scale, 1 = 10 m of duck."""
    y = math.radians(yaw); f = np.array([math.sin(y), 0, math.cos(y)]); r = np.array([math.cos(y), 0, -math.sin(y)]); E = np.stack([r, UP, f], 1); q = lambda x, h, z: np.asarray(p, float) + E @ (np.array([x, h, z]) * k)  # noqa: E731

    def tail(P):
        z = P[:, 2]; P = P.copy(); P[:, 1] += 0.95 * np.clip(-z - 0.25, 0, 1) ** 1.7; P[:, 0] *= 1 - 0.55 * np.clip(-z - 0.2, 0, 1); return P
    ball(c, q(0, 1.7, -0.4), E * np.array([3.0, 2.5, 5.0]) * k, col, 14, 8, bend=tail, low=low); ball(c, q(0, 6.0, 2.2), E * np.array([2.35, 2.3, 2.35]) * k, col, 12, 8)
    for h, L, w, cc in ((5.75, 2.3, 1.35, CORAL), (5.05, 1.7, 1.1, RUSSET)):                        # beak
        b = mf.box(1, 1, 1); V = np.array([q(-w, h, 3.9), q(w, h, 3.9), q(w * 0.55, h - 0.10, 4.1 + L), q(-w * 0.55, h - 0.10, 4.1 + L), q(-w * 0.7, h + 0.75, 3.9), q(w * 0.7, h + 0.75, 3.9), q(w * 0.40, h + 0.22, 4.1 + L), q(-w * 0.40, h + 0.22, 4.1 + L)]); Q = V[np.array([[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])]; n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0]); mid = V.mean(0); n = np.where((((Q.mean(1) - mid) * n).sum(1) < 0)[:, None], -n, n); n /= np.linalg.norm(n, axis=1, keepdims=True); m = cells_mesh(Q, np.repeat(n[:, None], 4, 1), np.tile(rgb(cc), (6, 1))); c.B("paint", m); s.add(m.copy(), c.mat["paint"], collide="mesh", visible=False, hung=True)
    for e in (-1, 1):
        d = unit(np.array([e * 0.80, 0.28, 0.70])); o = q(0, 6.0, 2.2) + E @ d * 2.32 * k; nn = E @ d; M = frame(o, nn)
        for j, (rad, cc, dx) in enumerate(((0.86, INK, 0), (0.70, "#ffffff", 0), (0.34, INK, 0.16 * -e))):
            b = np.arange(12) / 12 * 2 * math.pi; ctr = o + nn * (0.05 + 0.05 * j) * k + M[:3, 0] * dx * k; V = np.concatenate([[ctr + nn * 0.08 * k], ctr + (np.outer(np.cos(b), M[:3, 0]) + np.outer(np.sin(b), M[:3, 1])) * rad * k]); I = np.array([[0, 1 + v, 1 + (v + 1) % 12] for v in range(12)]); I = I if np.cross(V[1] - V[0], V[2] - V[0]) @ nn > 0 else I[:, ::-1]; c.B("paint", mf.Mesh(V, I, np.tile(nn, (13, 1)), V[:, :2]), cc)
        c.rod(o + (M[:3, 1] * 0.95 + nn * 0.15 + E @ np.array([e * 0.55, 0.30, 0])) * k, o + (M[:3, 1] * 0.62 + nn * 0.35 - E @ np.array([e * 0.75, 0.05, -0.2])) * k, 0.17 * k, INK, 4)
        w = [q(e * 2.75, 2.7, 1.4), q(e * 3.35, 2.5, -0.6), q(e * 2.75, 3.4, -3.3), q(e * 2.9, 1.5, -1.8), q(e * 3.05, 1.3, 0.6)]; V = np.array([np.mean(w, 0) + r * e * 0.45 * k] + w); I = np.array([[0, 1 + v, 1 + (v + 1) % 5] for v in range(5)]); m = mf.Mesh(V, I, None, V[:, :2]); m = m if (m.face_normals() @ (r * e)).mean() > 0 else m.flip(); c.B("paint", m, APRICOT if col == "#ffc22e" else CREAM)
    for j in range(6):
        a = -0.95 + 0.42 * j; d = E @ np.array([0, math.cos(a), math.sin(-a) * 1.0]); o = q(0, 6.0, 2.2) + d * 2.0 * k; c.rod(o, o + d * (2.3 + 0.7 * math.sin(j * 0.63 + 0.3)) * k, 0.62 * k, hair_[j % 2], 5, "box", r1=0.03 * k)


def fin(c, x, z, yaw, h):
    """Something is in the water with you."""
    y = math.radians(yaw); f = np.array([math.sin(y), 0, math.cos(y)]); r = np.array([f[2], 0, -f[0]]); p = np.array([x, 0, z]); o = [p - f * h * 0.75 - UP * 0.3, p + f * h * 0.75 - UP * 0.3, p - f * h * 0.55 + UP * h, p - f * h * 0.05 + UP * h * 0.62]; V = np.array(o + [p + r * h * 0.16 - UP * 0.3, p - r * h * 0.16 - UP * 0.3]); I = np.array([[4, 1, 3], [4, 3, 2], [4, 2, 0], [5, 1, 3], [5, 3, 2], [5, 2, 0]]); m = mf.Mesh(V, I, None, V[:, :2]); n = m.face_normals(); side = np.array([1, 1, 1, -1, -1, -1]); bad = (n @ r) * side < 0; I[bad] = I[bad][:, ::-1]; m = mf.Mesh(V[I].reshape(-1, 3), np.arange(18).reshape(-1, 3), None, V[I].reshape(-1, 3)[:, :2]); c.B("paint", m, NAVY); s.add(m.copy(), c.mat["paint"], collide="mesh", visible=False, hung=True)


def yards(c, old):
    """The two gate yards get a dance floor: worn squares, a tooth border. Only where the slab is bare."""
    n = 0; r = np.random.default_rng(21); L = 2.5
    for sg in (-1, 1):
        for i in range(-20, 20):
            for j in range(-9, 9):
                x, z = sg * 232 + (i + 0.5) * L, -41 + (j + 0.5) * L; o = np.array([[x + a * L * 0.5, G["YARD_Y"] + 1.0, z + b * L * 0.5] for a in (-1, 0, 1) for b in (-1, 0, 1)]); h = old.intersect(o, np.tile([0, -1.0, 0], (9, 1)), 3.0)[0]
                if (h > 1.03).any() or (h < 0.90).any():                                             # the arrow's own paint hangs 7 cm up
                    continue
                q = np.array([[x - L / 2, z - L / 2], [x + L / 2, z - L / 2], [x + L / 2, z + L / 2], [x - L / 2, z + L / 2]]); k = (i + j) % 2; col = rgb((CREAM, ULTRA)[k]) * r.uniform(0.86, 1.04) if r.random() > 0.06 else rgb((TANG, CORAL)[k])
                c.B("paint", mf.Mesh(np.stack([q[:, 0], np.full(4, G["YARD_Y"] + 0.012), q[:, 1]], 1), [[0, 2, 1], [0, 3, 2]], np.tile(UP, (4, 1)), q / 3.0), col); n += 1
    print("  yard squares: %d" % n)


def runners(c):
    """Eyes that look up at you from the planks, one every five metres, upright for whoever comes from a start."""
    Y = G["CAUSEWAY_Y"]; n = 0
    for a, b, back in (((-47.0, Y, -190.0), (-4.5, Y, -190.0), 0), ((46.0, Y, -190.0), (4.5, Y, -190.0), 0), ((0.6, Y, -240.0), (-0.7, Y - 0.15, -214.0), 0), ((-0.7, Y - 0.15, -214.0), (0.0, Y, -194.0), 0), ((0.0, Y, -186.0), (0.5, Y, -176.0), 0), ((0.5, Y, -176.0), (-0.9, Y + 0.25, -150.0), 0), ((-0.9, Y + 0.25, -150.0), (1.2, Y, -124.0), 0), ((1.2, Y, -124.0), (0.0, Y, -97.0), 0)):
        a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); d = (b - a) / L; r = unit(np.cross(UP, d))
        for k in range(int((L - 1.0) // 4.6)):
            m = a + d * (2.6 + 4.6 * k) + UP * 0.03; u0, u1 = ((0.03, 0.31), (0.38, 0.62), (0.67, 0.97))[(k + n) % 3]; w, h = 1.25, 1.75; P = np.array([m - r * w - d * h, m + r * w - d * h, m + r * w + d * h, m - r * w + d * h]); I = np.array([[0, 1, 2], [0, 2, 3]]); I = I if np.cross(P[1] - P[0], P[2] - P[0])[1] > 0 else I[:, ::-1]
            q = mf.Mesh(P, I, np.tile(UP, (4, 1)), np.asarray(c.uv(4, np.array([u0, u1, u1, u0]), np.array([0.30, 0.30, 0.98, 0.98]))).reshape(-1, 2)); q.C[:, :3] = 1.05; c.parts.setdefault("mural", []).append(q); n += 1
    print("  eyes on the planks: %d" % n)


def towers(c, old):
    """The two intake wells in the lake get a picture all the way round, laid on whatever shape the concrete has."""
    n = 0
    for k, (wx, wz) in enumerate(G["WELLS"]):
        A = np.radians(np.linspace(0, 360, 33)); Yv = np.linspace(151.0, 169.0, 5); P = np.full((33, 5, 3), np.nan)
        for j, y in enumerate(Yv):
            d = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); o = np.array([wx, y, wz]) + d * 26.0; h, t, _, _ = old.intersect(o, -d, 26.0); ok = (t >= 0) & (h > 1.0); P[ok, j] = (o - d * (h[:, None] - 0.07))[ok]
        rad = np.hypot(P[..., 0] - wx, P[..., 2] - wz); med = np.nanmedian(rad, 0); good = np.abs(rad - med) < 0.9; print("  tower %d radius by height:" % k, np.round(med, 1).tolist())
        for i in range(32):
            for j in range(4):
                if good[i:i + 2, j:j + 2].all():
                    Q = np.array([P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]]); f = np.cross(Q[1] - Q[0], Q[3] - Q[0]); out = Q.mean(0) - [wx, Q[:, 1].mean(), wz]; I = np.array([[0, 1, 2], [0, 2, 3]]); I = I if f @ out > 0 else I[:, ::-1]; u = (np.array([i, i + 1, i + 1, i]) - (i // 16) * 16) / 16.0; v = np.array([j, j, j + 1, j + 1]) / 4.0; m = mf.Mesh(Q, I, np.tile(unit(out * [1, 0, 1]), (4, 1)), np.asarray(c.uv(((4, 0), (3, 4))[k][i // 16], 1 - u, v)).reshape(-1, 2)); m.C[:, :3] = 1.05; c.parts.setdefault("mural", []).append(m); n += 1
    print("  tower pictures: %d cells" % n)


def fold(c):
    """Small flat and glowing materials of the base map become vertex colors on the coat's own two: fewer draws, same picture."""
    glow, paint, cloth = (s.material(c.mat[k]) for k in ("glow", "paint", "cloth")); to = {}
    for m, k in ((G["pink"], CORAL), (G["amber"], APRICOT), (G["mint"], CYAN)):
        to[s.material(m)] = (glow, rgb(k) * 1.1)
    to[s.material(G["soot_m"])] = (paint, rgb("#1d2fae")); to[s.material(G["dark_m"])] = (paint, rgb("#1a2160")); to[s.material(G["cloth"])] = (cloth, rgb("#f6ecd8"))
    for k, m in enumerate(s.mats):
        if m.name.startswith("scoreboard_trim"):
            to[k] = (glow, rgb(CORAL) * 1.1)
        elif m.name == "scoreboard_frame":
            to[k] = (paint, rgb(NAVY))
    for it in s.items:
        if it.mat in to:
            j, col = to[it.mat]
            if it.visible:
                it.mesh.C[:, :3] *= np.float32(col)
            it.mat = j
    print("  paint triangles without UVs, now on clean paint: %d" % sum(ck.clean_uv(it.mesh) for it in s.items if it.visible and it.mat == paint))


# ================================================================================================= the coat
def second_coat():
    recolor()
    for it in s.items:                                                                          # the light comes up the gorge now: its walls shade nothing anyone sees
        if it.visible and s.mats[it.mat] in (G["rock_m"], G["timber"], G["cloth"], G["road_m"], G["rim_m"], G["plaster"]):
            it.shadows = False
    e = s.env; e.sun(azimuth=art.SUN[0], elevation=art.SUN[1], color="#ffdca8", intensity=1.18, shadows=True, shadowStrength=0.62); e.ambient(sky="#9db4ff", equator="#e6b09a", ground="#8a6a8c", intensity=0.98); e.fog(density=0.0, color="#ffd596"); e.data["sky"].update(zenith=[0.05, 0.07, 0.2], horizon=[1.0, 0.83, 0.58], nadir=[0.1, 0.13, 0.5])
    vis = [it for it in s.items if it.visible]; old = BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in vis]).astype(np.float32)); c = Rain(s, mural=art.mural_material(mf), mural_cells=(2, 4))
    shots = json.load(open(os.path.join(ck.LANE, "ranking", "shots", SLUG + ".json"))); view = [(np.asarray(q["position"], float), q["yaw"]) for q in shots["shots"]]; eyes = view + ck.eyes_of(s)
    walk = [(np.array(p, float), y) for p, y in (((0, 4.9, -120), 0), ((0, 4.9, -236), 0), ((0, 4.9, -200), 180), ((0, 3.7, -74), 0), ((-30, 4.9, -190), 90), ((30, 4.9, -190), 270), ((0, 40, -160), 0), ((-90, 173.7, -300), 0), ((170, 173.7, -300), 0))]
    marks = ck.floor_marks(s, G["spray"]); rugs = []; ck.pavement(c, old, [view[3], view[5]], (3, 0), 18.0, 9.0, dist=(9.5, 11, 13, 15, 17, 19, 21, 23), nx=10, ny=5, tint=1.0, avoid=marks, taken=rugs); ck.pavement(c, old, eyes, (1, 4, 0, 2, 3, 6), 8.4, 4.2, tint=1.0, avoid=marks, taken=rugs, apart=14.0)
    ck.wall_murals(c, eyes + walk, {G["conc"]: "stone", G["plaster"]: "stone", G["scrap"]: "sheet"}, stone=(0, 1, 2, 3, 4, 5), sheet=(7, 6, 5), least=12, reach=90, tint=1.05, most=140, exact=True, long=7, bands=((7, 0.27, 0.73), (4, 0.62, 1.0), (7, 0.27, 0.73), (0, 0.0, 0.42)))
    yards(c, old); runners(c); towers(c, old)
    # the back of the wall, seen from the lake: eight pictures as tall as the dam stands out of the ink
    n = 0; Yv = np.array([151.2, 157.2, 163.2, 169.2]); W_ = 36.4
    for k in range(12):
        A = (np.linspace(0, 1, 9) - 0.5 + k - 5.5) * W_ / 257.0; D = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); P = np.full((9, 4, 3), np.nan)
        for j, y in enumerate(Yv):
            o = np.array([0, y, ARC_Z]) + D * 266.0; h, t_, _, _ = old.intersect(o, -D, 12.0); ok = (t_ >= 0) & (h > 5.0); P[ok, j] = (o - D * (h[:, None] - 0.08))[ok]
        for i in range(8):
            for j in range(3):
                Q = P[[i, i + 1, i + 1, i], [j, j, j + 1, j + 1]]; rr = np.hypot(Q[:, 0], Q[:, 2] - ARC_Z)
                if np.isnan(Q).any() or np.ptp(rr) > 0.6:
                    continue
                x = 1 - np.array([i, i + 1, i + 1, i]) / 8.0; m = cells_mesh(Q[None], np.tile(D[i], (1, 4, 1)), np.full((1, 3), 1.05), np.asarray(c.uv((4, 0, 3, 5, 1, 2, 0, 4, 5, 1, 3, 2)[k], x, np.array([j, j, j + 1, j + 1]) / 3.0)).reshape(-1, 2)); c.parts.setdefault("mural", []).append(m); n += m.nt
    print("  back of the wall: %d triangles" % n)
    tips, locks = hair(c)
    for k, (p, yaw, cols) in enumerate((((-22, 178, -236), 0, (CORAL, CREAM)), ((-104, 182, -214), 40, (ULTRA, CREAM)), ((112, 184, -222), 320, (TANG, NAVY)), ((-78, 187, -62), 20, (CORAL, CREAM)), ((86, 188, -78), 340, (CYAN, NAVY)), ((-8, 176, 176), 180, (TANG, CREAM)), ((112, 178, 168), 200, (ULTRA, CORAL)))):
        umbrella(c, p, yaw, 9.0, cols, (0, 1, 3, 4, 0, 2, 1)[k])
    duck(c, (-44, 148.9, 118), 150, 1.75); duck(c, (-29.5, -0.8, -216), 60, 0.62, CORAL, RUSSET, (TANG, CREAM))
    for x, z, yaw, h in ((6.0, -104, 20, 1.9), (-5.2, -133, 200, 1.6), (5.5, -170, 160, 2.2), (-6.0, -205, 340, 1.8), (5.0, -252, 30, 2.4), (-20, -300, 60, 2.6), (24, -318, 250, 2.2)):
        if old.intersect(np.array([[x, 30.0, z]]), np.array([[0, -1.0, 0]]), 60.0)[0][0] > 29.6:
            fin(c, x, z, yaw, h)
    # waves cut in the flood
    r = np.random.default_rng(8); V, I, C = [], [], []; k = 0
    for _ in range(900):
        x, z = r.uniform(-62, 75), r.uniform(-370, -90); w_ = r.uniform(1.6, 3.6); h = old.intersect(np.array([[x + a * w_ * 1.1, 40.0, z + b] for a in (-1, 0, 1) for b in (-1.2, 1.2)]), np.tile([0, -1.0, 0], (6, 1)), 80.0)[0]
        if (np.abs(h - 40.0) > 0.05).any() or k >= 110 or (V and np.min(np.linalg.norm(np.array(V)[:, [0, 2]] - [x, z], axis=1)) < 4.2):
            continue
        for j in range(2):
            a = np.linspace(-1, 1, 6); u0 = x + a * w_ * (1 - 0.35 * j); v0 = z - 0.9 * j + (1 - a * a) * w_ * 0.42; th = 0.30 * (1 - a * a) + 0.03; b = len(V); V += [(p, 0.05, q) for p, q in zip(u0, v0 - th)] + [(p, 0.05, q) for p, q in zip(u0, v0 + th)]; I += [t for i in range(5) for t in ((b + i, b + i + 6, b + i + 7), (b + i, b + i + 7, b + i + 1))]; C += [rgb((CREAM, CYAN)[j])] * 12
        k += 1
    m = mf.Mesh(np.array(V), np.array(I), np.tile(UP, (len(V), 1)), np.zeros((len(V), 2))); m.C[:, :3] = np.float32(np.array(C)); m = m if m.face_normals()[:, 1].mean() > 0 else m.flip(); s.add(m, c.mat["paint"], collide=None, shadows=False, hung=True); print("  waves: %d" % k)
    # bunting along the Arch and over the street
    for k in range(8):
        a, b = -208 + 52 * k, -156 + 52 * k; za, zb = (-300 + (1 if q % 2 else -1) * 5.1 for q in (k, k + 1))
        if a < 92 and b > 58:
            continue
        L = ck.sagging((a, 179.8, za), (b, 179.8, zb), 1.7, 16); c.cable(L[0], L[-1], 1.7, 0.03, 8, rgb(INK))
        for j in range(1, 15):
            c.B("cloth", mf.Mesh([L[j], L[j] + (L[j + 1] - L[j]) * 0.8, (L[j] + L[j + 1]) / 2 - UP * 2.0], [[0, 1, 2]], None, None), (CORAL, CREAM, ULTRA, TANG, CYAN)[(j + k) % 5])
    # lines
    c.line("WATERWORKS", [(6, 188, 168), (2, 183, 120), (0, 180, 78), (0, 178.5, 44), (0, 166, 14), (-1, 132, -22), (-2, 86, -52), (-2, 44, -88), (0, 20, -124), (0, 15.5, -160), (0, 15.5, -230), (0, 24, -270), (0, 48, -312), (-6, 92, -352)], CYAN, 4.4, 34.0, 7, first=10, r=0.24)
    v = np.radians(np.linspace(-84, 84, 337)); E = np.stack([104 * np.sin(v), 187 + 37 * np.cos(v)], 1); at = []          # where each lock crosses the arc of the line
    for C in locks:
        f = spline(C, 0.5)[:, :2]; at.append(float(v[np.argmin(np.linalg.norm(E[:, None] - f[None], axis=2).min(1))]))
    at = sorted(at); print("  locks cross the line at", np.degrees(at).round().tolist()); weave = [(a, z) for a, z in zip(at, (13, -13, -13, -13, -13, 13, 13, 13, 13, -13))]      # through the three gaps wide enough for a glider
    c.line("SPLIT ENDS", [(-226, 187, -14), (-178, 189, 24), (-128, 197, 60)] + [(104 * math.sin(a), 187 + 37 * math.cos(a), 55 + z) for a, z in weave] + [(128, 197, 40), (178, 189, 20), (226, 187, -14)], TANG, 4.2, 31.0, 7, first=12, r=0.24)
    for t in tips[::2]:
        c.lamp(t - UP * 6, CYAN, 8.0, 26.0)
    parts = c.flush(("paint", "cloth", "mural", "mirror"))
    for it in parts:
        if s.mats[it.mat] in (c.mat["mural"], c.mat["cloth"]):                       # umbrellas and flags throw no shadow: that pays for the coat
            it.shadows = False
    if AO:
        s.bake_ao(rays=16, radius=3.2, strength=0.45, floor=0.62)
    crybaby(); c.flush(("glow", "air")); fold(c)
    route = {"chute": [(232, 166.8, -62), (187.9, 154.7, -102.7), (143.8, 106.9, -143.5), (110.8, 72, -174), (99.3, 70.4, -184.6)], "rings": [(221, 170.2, -72), (176.9, 146.6, -112.9), (132.8, 98.8, -153.6), (88, 74, -195), (46.5, 10, -190), (63.9, 62.8, -174.9), (74.7, 110.4, -150), (-26.6, 153.9, -150), (-162.5, 179.6, -141.2), (-252, 178, -165)], "stands": [(229, 166.8, -64.8), (187.9, 154.7, -102.7), (143.8, 106.9, -143.5), (113, 73.6, -172), (52, 4.2, -186), (92.8, 74.7, -150), (29.2, 114.7, -150), (-82, 149.7, -150), (-207.3, 166.7, -136)]}
    dense = lambda P: np.concatenate([np.array(a) + (np.array(b) - np.array(a)) * np.linspace(0, 1, 20)[:, None] for a, b in zip(P[:-1], P[1:])])  # noqa: E731
    bad = ck.clearance(c, extra=[("GRAVITY RUN " + k, dense(v), 10.0) for k, v in route.items()]); print("clearance:", "PASS" if not bad else "\n  ".join(["FAIL"] + bad))
    sky = os.path.join(OUT, "panorama.jpg")
    if "--keep-sky" not in sys.argv or not os.path.exists(sky):
        art.paint_sky(sky)
    out, errors = ck.finish(s, SLUG, sky, split=True); G["patch_gameplay"](out); import forge_install; errors = [x for x in forge_install.validate(out)[0] if "hostPreset rule: stamina" not in x]
    if errors:
        print("  VALIDATE ERROR after the patch:", errors)
    cast = sum(it.mesh.nt for it in s.items if it.visible and it.shadows); allt = sum(it.mesh.nt for it in s.items if it.visible); print("  shadow casters %d of %d triangles (before the coat 54495 of 108917); worst view about %d k drawn" % (cast, allt, (2 * allt + 4.5 * cast) / 1000))
    from mapforge.mapdata import MapData
    for row in ck.line_check(c, MapData(out).collision_bvh()):
        print(" ", row)
    same = ck.only_added(BACKUP, out); a, b = (json.load(open(os.path.join(f, "map.json"))) for f in (BACKUP, out)); keys = [k for k in ("boundsMin", "boundsMax", "cameraFarDistance", "waterMaterials") if a.get(k) != b.get(k)]; print("map.json bounds and far distance:", "same" if not keys else "DIFFERENT %s" % [(k, a.get(k), b.get(k)) for k in keys]); same = same and not keys
    more = [dict(name="b0-face", position=[14, 62, -205], yaw=356, pitch=-14, fov=90), dict(name="b1-street", position=[0, 4.9, -236], yaw=0, pitch=-14, fov=90), dict(name="b2-crest", position=[-88, 178, 4], yaw=62, pitch=-16, fov=90), dict(name="b3-high", position=[-170, 236, -330], yaw=30, pitch=14, fov=80)]
    json.dump(dict(shots, shots=shots["shots"] + [dict(q, kind="view") for q in more]), open(os.path.join(ck.LANE, SLUG, "shots.json"), "w"))
    if "--install" in sys.argv:
        if errors or bad or not same:
            sys.exit("not installed: the checks above failed")
        ck.install(out, SLUG)


if __name__ == "__main__":
    second_coat()
