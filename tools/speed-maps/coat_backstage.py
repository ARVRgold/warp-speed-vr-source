#!/usr/bin/env python3
"""BACKSTAGE's second coat: SOLD OUT. Runs the untouched build_backstage.py and repaints only what lies outside the hall, then adds on top:

  black-and-white photocopied giants pasted over whole walls, each with one neon color, glass tubes along it, and that color lying in the
  wet street in front of it; roofs papered with trodden posters; a queue of ghosts in black hoods; the band's bus, which has teeth.

The hall, the stage and the rooms stay as they are. Only adds: coatkit_c.only_added proves that gameplay, boxes and collision are all still there.
  coat_backstage.py [--dry] [--look] [--shots=a,b]        --dry: no light bake, only counts and clearance"""
import json
import math
import os
import shutil
import sys
import time

import numpy as np

import coatkit_c as ck
import coat_backstage_art as art
from coat_backstage_art import ACID, CELL, COLS, NEON, ORANGE, PINK, RED, ROWS, SKY, TEAL, VIOLET, YELLOW
from mapforge.raycast import BVH

SLUG = "backstage"; DRY = "--dry" in sys.argv; BUDGET = 147000; UP = np.array([0, 1.0, 0]); INK, BONE = "#0d0c10", "#fff0d2"
BACKUP = os.path.join(ck.LANE, SLUG, "backup", "forge-backstage.20261222_2036")


# ================================================================================================= the first coat, with hooks
def base():
    src = open(os.path.join(ck.HERE, "build_backstage.py")).read()

    def sub(old, new):
        nonlocal src
        if src.count(old) != 1:
            raise SystemExit("build_backstage.py changed: %d x %r" % (src.count(old), old[:70]))
        src = src.replace(old, new)
    sub("E = 1.35 * D + 1.8 * G_ + FLOOR", "E = 1.35 * D + 1.8 * G_ + FLOOR + FILL(p, n)")
    sub("hue = np.array([[1.0, 0.95, 0.95], [1.12, 0.98, 0.84], [0.84, 0.94, 1.04], [1.08, 0.86, 0.82]][k % 4])", "hue = np.array([[0.66, 0.40, 1.15], [0.18, 0.72, 0.86], [1.15, 0.38, 0.56], [0.34, 0.46, 1.20]][k % 4])")
    sub("shut = (0.40, 0.46, 0.44) if (q + int(h)) % 3 else (0.50, 0.24, 0.22)", "shut = [(1.0, 0.16, 0.55), (0.10, 0.80, 0.74), (1.0, 0.46, 0.08), (0.56, 0.28, 1.0), (0.66, 0.95, 0.12)][(q * 2 + int(h)) % 5]")
    sub('float(r.uniform(1.4, 2.6)), 0, (0.42, 0.50, 0.46), "iron", False)', 'float(r.uniform(1.4, 2.6)), 0, [(1.0, 0.20, 0.55), (0.10, 0.78, 0.72), (1.0, 0.62, 0.10)][k % 3], "iron", False)')
    sub('UNLIT + ("decal", "velvet")', 'UNLIT + ("decal", "velvet", "giants")')
    g = {"__name__": "backstage_base", "__file__": os.path.join(ck.HERE, "build_backstage.py"), "FILL": lambda p, n: 0.0}; exec(compile(src, "build_backstage.py", "exec"), g)
    return g


ARGV, sys.argv = sys.argv, [sys.argv[0]]
G = base(); sys.argv = ARGV; mf, nz, s, MAT, B, rgb, unit, lamp, glow, rod = (G[k] for k in ("mf", "nz", "s", "MAT", "B", "rgb", "unit", "lamp", "glow", "rod")); SX, FZ0, TZ1, BX, BZ = (G[k] for k in ("SX", "FZ0", "TZ1", "BX", "BZ"))
PIERS = {sx: [z for z in np.arange(-70.0, 56.0, 9.7) if min(abs(z + 27) if sx < 0 else abs(z + 35), abs(z + 1) if sx < 0 else abs(z - 25)) > 6.0] for sx in (-1, 1)}


def panel(c, n, w, cell, lift=0.05, spill=7.0, h=None, relief=()):
    return dict(c=np.array(c, float), n=np.array(n, float), w=w, h=h or w * 1.25, cell=CELL[cell], lift=lift, spill=spill, relief=relief)


def side_wall(sx, z, cell, w=9.12):
    """On the long walls the paper goes over the brick piers and down into the bays."""
    return panel((sx * SX, 0.25 + w * 0.625, z), (sx, 0, 0), w, cell, relief=[(-sx * (p - z) - 0.68, -sx * (p - z) + 0.68, 0.50) for p in PIERS[sx]])


PANELS = [side_wall(-1, z, c) for z, c in ((-69.6, "bat"), (-60.2, "lips"), (-50.8, "croc"), (-41.4, "ghost"), (-14.0, "baby"), (10.6, "horns"), (20.0, "granny"), (29.4, "cone"), (38.8, "gorilla"), (48.2, "pigeon"))]
PANELS += [side_wall(1, z, c) for z, c in ((-69.6, "pigeon"), (-60.2, "cone"), (-50.8, "lips"), (-25.0, "granny"), (-15.6, "croc"), (-6.2, "horns"), (3.2, "ghost"), (12.6, "baby"), (35.4, "bat"), (44.8, "gorilla"))]
PANELS += [panel((-34.9, 6.0, FZ0), (0, 0, -1), 9.1, "croc"), panel((34.9, 6.0, FZ0), (0, 0, -1), 9.1, "gorilla"), panel((-51.0, 5.0, FZ0), (0, 0, -1), 7.2, "horns"), panel((51.0, 5.0, FZ0), (0, 0, -1), 7.2, "granny"),      # the street front
           panel((-32.2, 6.0, TZ1), (0, 0, 1), 9.1, "ghost"), panel((32.2, 6.0, TZ1), (0, 0, 1), 9.1, "cone"), panel((-52.0, 6.4, TZ1), (0, 0, 1), 5.6, "bat"), panel((52.0, 6.4, TZ1), (0, 0, 1), 5.6, "baby"),                          # the yard
           panel((0.0, 42.6, 57.0), (0, 0, 1), 19.0, "horns", lift=0.62, spill=0),                                                                                                                                                                  # 24 meters of it on the tower
           panel((13.0, 31.0, -50.6), (0, 0, -1), 10.4, "pigeon", spill=0), panel((26.4, 30.4, -50.6), (0, 0, -1), 9.6, "bat", spill=0), panel((-28.4, 30.3, -50.6), (0, 0, -1), 9.0, "cone", spill=0)]                                                                                               # over the foyer roof
PANELS += [panel((sx * 18.2, y, 57.0), (0, 0, 1), w, c, spill=6.0 if y < 10 else 0) for sx, y, w, c in ((-1, 7.0, 9.4, "granny"), (1, 7.0, 9.4, "croc"), (-1, 30.2, 7.9, "pigeon"), (1, 30.2, 7.9, "lips"), (-1, 50.2, 7.9, "bat"), (1, 50.2, 7.9, "ghost"))]      # in the blind arches of the tower
PANELS += [panel((sx * 36.0, 18.7, z), (sx, 0, 0), 8.4, c, spill=5.0) for sx, z, c in ((-1, -38.5, "granny"), (-1, -25.5, "cone"), (1, -38.5, "lips"), (1, -25.5, "gorilla"))]                                                    # over the terraces


def paint_materials():
    C = G["CUSTOM"]; tg = G["tg"]; C.update(bs2_giants=art.giants, bs2_bills=art.bills, bs2_street=art.street); tg.GENERATORS.update(C); cm = G["custom_mat"]
    MAT["giants"] = cm("wheat_paste_paper", "bs2_giants", 1.0, size=2048, normal=0.0, transparency="cutout", alpha_cutoff=0.45, params=dict(rev=2))
    MAT["bills"] = cm("roof_posters_concrete", "bs2_bills", 9.0, size=512, normal=0.0, params=dict(rev=2)); MAT["street"] = cm("asphalt_street_wet", "bs2_street", 12.0, size=512, normal=0.0, params=dict(rev=2))


def neon_floor(P, base_, reach, gain):
    """Ultraviolet ground that takes the color of the nearest giants."""
    c = np.ones((len(P), 1)) * np.array(base_); tot = np.zeros(len(P)); col = np.zeros((len(P), 3))
    for q in PANELS:
        if q["spill"]:
            o = q["c"] + q["n"] * 4.0; w = np.exp(-((P[:, 0] - o[0]) ** 2 + (P[:, 2] - o[2]) ** 2) / reach ** 2 - ((P[:, 1] - (q["c"][1] - q["h"] / 2)) / 3.0) ** 2); tot += w; col += w[:, None] * rgb(NEON[q["cell"]])
    k = np.clip(tot, 0, 1)[:, None] * 0.72; return c * (1 - k) + col / np.maximum(tot, 1e-6)[:, None] * gain * k


def hook():
    """Repaints what the old builder lays down outside; every random draw, box and collision triangle stays."""
    names = [k for k in G if k.startswith("build_") and callable(G[k])]; o = {k: G[k] for k in names + ["add", "decal", "B", "puddle"]}; where = [""]

    def named(k):
        def f(*a, **q):
            where.append(k); r = o[k](*a, **q); where.pop(); return r
        return f
    for k in names:
        G[k] = named(k)

    def add(mesh, mat, collide="mesh", **kw):
        w = where[-1]
        if mesh is not None and mesh.nt and isinstance(mat, str):
            P = mesh.P.astype(float)
            if mat == "asphalt" and w == "build_street":
                mesh.C[:, :3] = np.float32(neon_floor(P, (0.74, 0.60, 1.16), 7.0, 1.35)); G["weather"](mesh, 0.35); return o["add"](mesh, MAT["street"], collide, **kw)
            if mat == "roofing":
                if w == "build_street":
                    mesh.C[:, :3] = np.float32((0.70, 0.56, 1.30))
                else:
                    mesh.C[:, :3] = np.float32((1.06, 1.0, 1.12)); G["weather"](mesh, 0.5); return o["add"](mesh, MAT["bills"], collide, **kw)
            if mat == "brick" and w == "build_strips":                      # the outer walls only, never the rooms
                out = (np.abs(P[:, 0]) > SX - 0.02) | (P[:, 2] < FZ0 + 0.02) | (P[:, 2] > TZ1 - 0.02); mesh.C[out, :3] *= np.float32((0.92, 0.66, 1.12))
            if mat == "brick" and w in ("build_hall", "build_tower", "build_foyer", "build_proscenium"):          # what the street sees of hall and tower: outward faces only
                N = mesh.N.astype(float); lim = 25.9 if w == "build_tower" else 35.9; z0 = P[:, 2]; out = ((np.abs(P[:, 0]) > lim) & (P[:, 0] * N[:, 0] > 0) & (P[:, 1] > 12.9)) | ((z0 < -50.4) & (N[:, 2] < 0) & (P[:, 1] > 20.9)) | ((z0 > 55.9) & (N[:, 2] > 0)); mesh.C[out, :3] *= np.float32((0.98, 0.60, 1.10))
            if mat == "concrete" and w == "build_street":
                mesh.C[:, :3] = np.float32((1.10, 0.40, 0.80) if P[:, 2].mean() < 0 else (0.34, 0.86, 0.98))
        return o["add"](mesh, mat, collide, **kw)
    G["add"] = add

    def decal(center, normal, size, cell, *a, **q):
        c = np.asarray(center, float); w = where[-1]
        if (w == "build_street_art" and abs(abs(c[0]) - SX - 0.72) < 0.01) or (w == "build_facades" and cell == "sun") or (w == "build_yard" and abs(c[2] - TZ1 - 1.02) < 0.01):              # the giants hang there now
            return
        return o["decal"](center, normal, size, cell, *a, **q)
    G["decal"] = decal

    def B_(mat, mesh, tint=None, collide=None):
        if mat == "brick" and where[-1] == "build_facades" and tint is not None:
            t0 = np.asarray(tint, float); G["colored"](mesh, t0); P, N = mesh.P.astype(float), mesh.N.astype(float); inn = ((np.abs(P[:, 0]) < 37.5) & (P[:, 0] * N[:, 0] < -1e-3)) | ((P[:, 2] > 50) & (np.abs(P[:, 2] - 57.2) < 0.7) & (N[:, 2] < -0.5)) | ((np.abs(P[:, 0]) < 27.5) & (P[:, 2] < 14.0) & (N[:, 2] < -0.5)); mesh.C[~inn, :3] *= np.float32((0.98, 0.60, 1.10)); tint = None          # the back of a pilaster looks into the hall
        return o["B"](mat, mesh, tint, collide)
    G["B"] = B_

    def puddle(x, y, z, rx, rz, seed=0):                                      # in the street a puddle holds the color of the nearest giant instead of a gray mirror
        if where[-1] != "build_street_art":
            return o["puddle"](x, y, z, rx, rz, seed)
        n0 = len(G["BIN"].get(("water", None), [])); o["puddle"](x, y, z, rx, rz, seed); m = G["BIN"][("water", None)].pop(n0); q = min((q for q in PANELS if q["spill"] and q["c"][1] < 9), key=lambda q: np.hypot(*(q["c"] + q["n"] * 4 - (x, 0, z))[[0, 2]]))
        if not G["BIN"][("water", None)]:
            del G["BIN"][("water", None)]
        c = rgb(NEON[q["cell"]]); m.C[:, :3] = np.float32(rgb("#20145a") * 0.8 + c * 0.10); m.C[0, :3] = np.float32(c * 0.85 + 0.12); o["B"]("glow", m)
    G["puddle"] = puddle; G["FILL"] = fill; G["TRI_BUDGET"] = BUDGET


def fill(p, n):
    out = ((np.abs(p[:, 0]) > SX + 0.01) | (p[:, 2] < FZ0 - 0.01) | (p[:, 2] > TZ1 + 0.01)) & (np.abs(p[:, 0]) < 73) & (np.abs(p[:, 2]) < 95); roof = (n[:, 1] > 0.9) & (p[:, 1] > 12.8) & (p[:, 1] < 22) & ((np.abs(p[:, 0]) > 36.2) | (p[:, 2] < -50.7))
    return np.where((out | roof)[:, None], np.array([0.095, 0.070, 0.150]), 0.0)


# ================================================================================================= paper, glass and rain
def paste(q, tubes=True):
    """One giant. The sheet follows the piers of the wall; glass tubes run along its neon parts; the color lies in the rain in front of it."""
    n = q["n"]; r_ = np.cross(UP, n); w, h, c = q["w"], q["h"], q["c"]; us = [(-w / 2, 0.0), (w / 2, 0.0)]
    for (a, b, d) in q["relief"]:
        a, b = max(a, -w / 2), min(b, w / 2)
        if b - a > 0.05:
            us = [u for u in us if not (u[1] == 0 and (abs(u[0] - a) < 1e-6 or abs(u[0] - b) < 1e-6) and abs(abs(u[0]) - w / 2) < 1e-6)]
            us += ([(a, 0.0)] if a > -w / 2 + 1e-6 else []) + [(a, d), (b, d)] + ([(b, 0.0)] if b < w / 2 - 1e-6 else [])
    us.sort(key=lambda u: u[0]); fix = []                                    # at a pier's near edge the bay comes first, at its far edge the pier
    for i, u in enumerate(us):
        fix.append(u)
    for i in range(len(fix) - 1):
        if abs(fix[i][0] - fix[i + 1][0]) < 1e-6:
            left = fix[i - 1][1] if i else 0.0
            if abs(fix[i][1] - left) > 1e-6:
                fix[i], fix[i + 1] = fix[i + 1], fix[i]
    row, col = divmod(q["cell"], COLS); vs = (0.0, 0.5, 1.0); e = 0.004; P, UV, I = [], [], []
    for (u, d) in fix:
        for v in vs:
            P.append(c + r_ * u + UP * (v - 0.5) * h + n * (q["lift"] + d)); UV.append(((col + e + (1 - 2 * e) * (u / w + 0.5)) / COLS, 1 - (row + 1) / ROWS + (e + (1 - 2 * e) * v) / ROWS))
    for i in range(len(fix) - 1):
        for j in range(2):
            a = 3 * i + j; I += [(a, a + 3, a + 4), (a, a + 4, a + 1)]
    m = mf.Mesh(np.array(P), np.array(I), np.tile(n, (len(P), 1)), np.array(UV)); fn = np.cross(m.P[m.I[:, 1]] - m.P[m.I[:, 0]], m.P[m.I[:, 2]] - m.P[m.I[:, 0]])
    if (fn @ n).sum() < 0:
        m.I = m.I[:, ::-1].copy()
    B("giants", m, np.ones(3))
    if not tubes:
        return
    N = NEON[q["cell"]]; hot = np.clip(rgb(N) * 0.80 + 0.26, 0, 1.15); top = q["lift"] + max([d for *_, d in q["relief"]] + [0.0]) + 0.12; rad = 0.062 * (w / 9.1) ** 0.8
    at = lambda x, y: c + r_ * (x - 0.5) * w + UP * (0.5 - y / 1.25) * h + n * top                                                                                       # noqa: E731
    for line in art.tubes()[q["cell"]]:
        for a, b in zip(line[:-1], line[1:]):
            a, b = at(*a), at(*b); d = unit(b - a); e_ = np.cross(n, d) * rad * 1.15; a, b = a - d * rad, b + d * rad
            if c[1] > 12 or w > 9.5:                                        # high up or across the street: a flat strip is enough
                fan([a - e_, b - e_, b + e_, a + e_], n, hot)
            else:                                                           # a ridge of two faces: nobody sees the back of a tube
                for g in (-1, 1):
                    fan([a + e_ * g, b + e_ * g, b + n * rad * 1.5, a + n * rad * 1.5], unit(n + e_ * g / rad), hot * (1.0 if g > 0 else 0.86))
    y0 = c[1] - h / 2; lamp(c + n * 4.2 - UP * (h * 0.12), N, 26.0 * (w / 9.1) ** 1.5, 9.0 + 0.6 * w)
    if q["spill"]:
        spill(np.array([c[0], y0 - 0.25 if y0 < 3 else (0.0 if q.get("street") else 13.0), c[2]]) + n * (top - 0.05 if y0 < 3 else 0.6), n, r_, w * 0.86, q["spill"], N, int(abs(c[2]) * 10 + abs(c[0])))


def spill(o, n, r_, w, L, color, seed, a0=0.62):
    """Neon lying on wet ground: streaks that run away from the wall and break up."""
    r = np.random.default_rng(seed); k = 7; P, C, I = [], [], []; al = r.uniform(0.25, 1.0, k + 1) * a0; al[[0, -1]] = 0; ln = r.uniform(0.6, 1.0, k + 1) * L; col = rgb(color) * 1.1
    for i in range(k + 1):
        for f, a in ((0.0, 0.75), (0.35, 1.0), (1.0, 0.0)):
            P.append(o + r_ * (i / k - 0.5) * w * (1 + 0.25 * f) + n * ln[i] * f + UP * 0.034); C.append((*col, al[i] * a))
    for i in range(k):
        for j in range(2):
            a = 3 * i + j; I += [(a, a + 3, a + 4), (a, a + 4, a + 1)]
    m = mf.Mesh(np.array(P), np.array(I), np.tile(UP, (len(P), 1)), np.zeros((len(P), 2))); m.C[:] = np.float32(np.array(C)); B("beam", m)


def giants():
    for q in PANELS:
        paste(q)


def houses():
    """Every other house across the street wears one over its windows."""
    k = 0
    for x in np.arange(-21.0, 34.0, 2.35):                                   # a row of small ones along the foot of the hall's wall, over the foyer roof
        i = int(round((x + 40) * 3)); small = panel((float(x), 22.45 + 0.12 * math.sin(i), -50.6), (0, 0, -1), 1.95, art.CELLS[i % 10], spill=0); paste(small, False)
    for i, (x, z, w, d, h) in enumerate(G["NEIGHBORS"]):
        side = abs(x) > BX; lo, hi = (max(z - d / 2, -BZ + 1), min(z + d / 2, BZ - 1)) if side else (x - w / 2, x + w / 2); L = hi - lo; hp = min(h - 6.6, 20.0, (L - 1.5) * 1.25)
        if h < 14 or i % 2 or hp < 7:
            continue
        f = np.array([-np.sign(x), 0, 0]) if side else np.array([0, 0, -np.sign(z)]); m = (lo + hi) / 2; c = (np.sign(x) * BX, 5.1 + hp / 2, m) if side else (m, 5.1 + hp / 2, np.sign(z) * BZ); q = panel(c, f, hp * 0.8, art.CELLS[(k * 3 + 1) % 10], lift=0.08, spill=0); paste(q); k += 1
        spill(np.array([c[0], 0.0, c[2]]) + f * 0.5, f, np.cross(UP, f), q["w"], 6.5, NEON[q["cell"]], i, 0.45)
    print("  %d houses with giants" % k)


# ================================================================================================= the queue and the bus
def cel(m, light, c):
    c = rgb(c); hot, dark = np.clip(c * 1.10 + 0.10, 0, 1.1), c * np.array([0.50, 0.42, 0.66]) + np.array([0.02, 0.0, 0.05]); k = m.N @ unit(light); m.C[:, :3] = np.float32(np.where((k > 0.45)[:, None], hot, np.where((k > -0.25)[:, None], c, dark))); return m


def disc(c, nn, R, color, up=(0, 1, 0), n=8, ry=None, off=0.0, energy=1.0):
    nn = unit(nn); u_ = unit(np.asarray(up, float) - nn * float(np.asarray(up, float) @ nn)); r_ = np.cross(u_, nn); c = np.asarray(c, float) + nn * off; t = np.arange(n) * 2 * math.pi / n + math.pi / n; q = c + np.outer(R * np.cos(t), r_) + np.outer((ry or R) * np.sin(t), u_)
    fan([*q], nn, color, energy)


def fan(q, nn, color, energy=1.0):
    q = np.asarray(q, float); m = mf.Mesh(q, np.array([(0, i, i + 1) for i in range(1, len(q) - 1)]), np.tile(nn, (len(q), 1)), np.zeros((len(q), 2))); f = np.cross(q[1] - q[0], q[2] - q[0]) @ np.asarray(nn, float)
    if f < 0:
        m.I = m.I[:, ::-1].copy()
    B("glow", m, rgb(color) * energy)


def ghost(x, z, yaw, size, color, y=0.0):
    """A black hood down to the ground, and something bright inside."""
    m = mf.lathe([(0.52, 0.0), (0.37, 0.85), (0.35, 1.45), (0.21, 1.90), (0.0, 2.14)], 6).rotate(y=yaw + 30).scale(size) if hasattr(mf.Mesh, "scale") else None
    if m is None:
        m = mf.lathe([(a * size, b * size) for a, b in ((0.52, 0.0), (0.37, 0.85), (0.35, 1.45), (0.21, 1.90), (0.0, 2.14))], 6).rotate(y=yaw + 30)
    m.move(x, y, z); f = np.array([math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); cel(m, unit(f * 0.5 + UP * 0.7 + np.array([0.5, 0, 0.2])), "#1d1436"); B("glow", m, None, "bbox")
    nn = unit(f + UP * 0.10); r_ = np.cross(UP, nn); c = np.array([x, y + 1.50 * size, z]) + f * 0.345 * size; disc(c, nn, 0.215 * size, color, n=6, ry=0.29 * size)
    for q in (-1, 1):
        disc(c + r_ * q * 0.085 * size + UP * 0.05 * size, nn, 0.050 * size, INK, n=4, ry=0.085 * size, off=0.012)
    disc(c - UP * 0.13 * size, nn, 0.045 * size, INK, n=4, ry=0.07 * size, off=0.012)


def queue():
    r = np.random.default_rng(13); cols = (PINK, TEAL, YELLOW, SKY, ACID, ORANGE, VIOLET); n = 0
    for z in np.arange(-34.6, -56.0, -1.42):                                 # along the west wall toward the doors
        ghost(-57.3 + float(r.uniform(-0.2, 0.2)), float(z), float(r.choice([180, 200, 235, 268, 290, 215])), float(r.uniform(0.86, 1.18)), cols[n % 7]); n += 1
    for z in np.arange(-69.6, -76.0, -1.5):                                  # round the corner
        ghost(-57.4 + float(r.uniform(-0.2, 0.2)), float(z), float(r.choice([180, 210, 240, 150])), float(r.uniform(0.86, 1.18)), cols[n % 7]); n += 1
    for x in list(np.arange(-56.6, -55.0, 1.4)) + list(np.arange(-47.5, -29.0, 1.45)):
        ghost(float(x), -77.4 + float(r.uniform(-0.2, 0.2)), float(r.choice([90, 110, 140, 170, 195])), float(r.uniform(0.86, 1.18)), cols[n % 7]); n += 1
    for (x, z, yaw) in ((67.3, 5.0, 205), (67.3, 6.5, 100), (67.2, 7.9, 60), (67.4, 9.5, 120), (67.2, 13.8, 250)):      # those who know the driver
        ghost(x, z, yaw, float(r.uniform(0.9, 1.2)), cols[n % 7]); n += 1
    print("  %d ghosts in the queue" % n)


def bus(x=69.95, z=10.0, yaw=180.0):
    """The band's bus: a yellow one, long past school, with eyes, teeth, horns and a mohawk."""
    M = G["translate"](x, 0, z) @ G["rot_y"](yaw); on = lambda a, b, c: (M @ np.array([a, b, c, 1.0]))[:3]; d = lambda a, b, c: M[:3, :3] @ np.array([a, b, c], float); F, S_ = d(0, 0, 1), d(1, 0, 0); light = unit(F * 0.5 + UP * 0.8 - S_ * 0.35); body = "#ffc414"                      # noqa: E731
    m = mf.box(2.62, 2.95, 11.4, 0.16).move(0, 0.55, 0).transform(M); B("glow", cel(m, light, body), None, "bbox"); Z = 5.72
    quad = lambda q, nn, c, e=1.0: fan([on(*p) for p in q], nn, c, e)                                                                                                # noqa: E731
    # the face
    mouth = [(-1.18, 1.72), (-0.70, 1.52), (0.70, 1.52), (1.18, 1.72), (1.02, 0.98), (0.55, 0.70), (-0.55, 0.70), (-1.02, 0.98)]; quad([(a, b, Z) for a, b in mouth], F, "#1a0716"); quad([(-0.45, 0.72, Z + 0.012), (0.45, 0.72, Z + 0.012), (0.28, 1.04, Z + 0.012), (-0.28, 1.04, Z + 0.012)], F, PINK)
    top = lambda a: np.interp(a, [-1.18, -0.70, 0.70, 1.18], [1.72, 1.52, 1.52, 1.72]); low = lambda a: np.interp(a, [-1.02, -0.55, 0.55, 1.02], [0.98, 0.70, 0.70, 0.98])                                                                                            # noqa: E731
    for q in range(7):
        a = -1.08 + 0.309 * q; quad([(a, float(top(a)), Z + 0.02), (a + 0.29, float(top(a + 0.29)), Z + 0.02), (a + 0.145, float(top(a + 0.145)) - (0.50 if q in (1, 5) else 0.36), Z + 0.10)], F, BONE)
    for q in range(6):
        a = -0.92 + 0.309 * q; quad([(a, float(low(a)), Z + 0.02), (a + 0.29, float(low(a + 0.29)), Z + 0.02), (a + 0.145, float(low(a + 0.145)) + 0.30, Z + 0.10)], F, BONE)
    for q in (-1, 1):
        c = on(q * 0.64, 2.52, Z); disc(c, F, 0.60, INK, n=12, off=0.005); disc(c, F, 0.53, "#fffbe6", n=12, off=0.02, energy=1.05); disc(c - S_ * q * 0.14 - UP * 0.12, F, 0.21, INK, n=8, off=0.035); disc(c - S_ * q * 0.07 - UP * 0.03, F, 0.06, "#ffffff", n=5, off=0.045)
        quad([(q * 0.06, 2.72, Z + 0.05), (q * 0.10, 2.94, Z + 0.05), (q * 1.28, 3.42, Z + 0.05), (q * 1.28, 3.12, Z + 0.05)], F, INK); disc(on(q * 1.02, 0.80, Z), F, 0.17, "#fff6c8", n=8, off=0.03, energy=1.1); lamp(on(q * 1.0, 0.9, Z + 0.5), "#ffe9a0", 46.0, 24.0, on(q * 1.6, 0.0, Z + 13), 30.0)
        m = mf.lathe([(0.26, 0.0), (0.17, 0.42), (0.0, 0.95)], 6).rotate(z=-q * 24).move(q * 0.95, 3.44, 4.7).transform(M); B("glow", cel(m, light, "#efe2c0"))
        # a long side: windows with passengers, a row of black teeth, posters
        nn = S_ * q; X = q * 1.325; quad([(X, 2.20, -5.2), (X, 2.20, 5.1), (X, 3.12, 5.1), (X, 3.12, -5.2)], nn, "#160f30")
        for j in range(6):
            zz = -4.3 + 1.72 * j; a = j * 2 + (q > 0); c = on(X, 2.58, zz); disc(c, nn, 0.24, (PINK, TEAL, ACID, SKY, ORANGE, VIOLET, YELLOW)[a % 7], n=6, ry=0.34, off=0.02)
            for e in (-0.09, 0.09):
                disc(c + F * e + UP * 0.06, nn, 0.05, INK, n=4, ry=0.09, off=0.035)
            if j:
                quad([(X + q * 0.03, 2.16, zz - 0.95), (X + q * 0.03, 2.16, zz - 0.77), (X + q * 0.03, 3.16, zz - 0.77), (X + q * 0.03, 3.16, zz - 0.95)], nn, body, 0.92)
        for j in range(12):
            zz = -5.5 + 0.917 * j; quad([(X, 0.62, zz), (X, 0.62, zz + 0.917), (X, 1.08, zz + 0.46)], nn, INK)
        for zz in (-3.5, 3.4):
            m = mf.cylinder(0.50, 0.34, 10).rotate(z=90).move(q * 1.16 + 0.17, 0.50, zz).transform(M); B("glow", cel(m, light, "#2a2136")); disc(on(q * 1.345, 0.50, zz), nn, 0.22, PINK, n=6, off=0.01)
    for j in range(9):
        m = mf.lathe([(0.17, 0.0), (0.0, 0.92 - 0.045 * abs(j - 3))], 4).rotate(y=45).move(0, 3.48, 4.3 - 0.92 * j).transform(M); B("glow", cel(m, light, PINK if j % 2 else "#ff7ac0"))
    paste(panel(on(0, 2.05, -5.70), -F, 2.2, "lips", lift=0.03, spill=0), False)


def second_coat():
    parts = []; n0 = tris()
    for f in (giants, houses, queue, bus):
        f(); n1 = tris(); parts.append("%s %d" % (f.__name__, n1 - n0)); n0 = n1
    print("second coat:", ", ".join(parts))


def tris():
    return sum(m.nt for ms in G["BIN"].values() for m in ms if hasattr(m, "nt"))


# ================================================================================================= build
def collision(first=0, box0=0):
    from mapforge.mapdata import _box_tris
    return np.concatenate([np.asarray((it.collider or it.mesh).P[(it.collider or it.mesh).I], np.float32) for it in s.items[first:] if it.collide] + [_box_tris(b).astype(np.float32) for b in s.boxes[box0:]] + [np.zeros((0, 3, 3), np.float32)])


def clear_of(old, box0):
    """New solids stay 6 m from pads, starts and flight arcs, and out of every flight line."""
    T = collision(old, box0).astype(float); P = np.concatenate([T.mean(1), T.reshape(-1, 3)]); starts = [p["position"] for p in s.ffa] + [p["position"] for ps in s.teams.values() for p in ps] + [s.warmup_pt["position"]]; arcs = []
    for m in G["PADS"]:
        p, v = np.array(m["pos"], float) + UP, np.array(m["vel"], float)
        for _ in range(500):
            v = v + np.array([0, -9.8, 0]) / 60 - (9.8 / 4900 * np.linalg.norm(v) * v / 60 if v[1] < 0 else 0); p = p + v / 60; arcs.append(p.copy())
            if p[1] < m["pos"][1] - 3:
                break
    print("new solids: %d triangles, %d boxes" % (len(T), len(s.boxes) - box0))
    for name, Q, lim in (("start", starts, 6), ("pad", [m["pos"] for m in G["PADS"]], 6), ("arc", arcs, 6), ("line", np.concatenate([p for (p, *_r) in G["flight_lines"]().values()]), 5), ("loot", [c["position"] for c in s.caches] + [c["position"] for c in s.stations], 2.5)):
        Q = np.asarray(Q, float); d = np.concatenate([np.sqrt(((P[i:i + 2000, None] - Q[None]) ** 2).sum(-1)).min(1) for i in range(0, len(P), 2000)]); bad = P[d < lim]; print("  nearest %-5s %.1f m%s" % (name, d.min(), "   TOO NEAR: " + str(sorted({tuple(np.round(v).astype(int).tolist()) for v in bad})[:8]) if len(bad) else ""))


def bright(lo=0.74, hi=1.02):
    """Paper under neon is never dark: the giants keep at least three quarters of their print."""
    for it in s.items:
        if it.visible and s.mats[it.mat].name == MAT["giants"].name:
            e = G["env_light"](it.mesh.N.astype(float)); v = it.mesh.C[:, :3] * e; l = v.mean(1, keepdims=True); v = v / np.maximum(l, 1e-6) * 0.45 + 0.55; it.mesh.C[:, :3] = np.float32(v * np.clip(l, lo, hi) / e)


def shrink(out):
    """The first builder's trimming, then smaller roughness everywhere and smaller relief on what is not in the hall."""
    from PIL import Image
    mp = os.path.join(out, "map.json"); man = json.load(open(mp)); drop = set(); mb = 0; flat = [MAT[q].name for q in ("backdrop", "decal", "facade", "carpet", "velvet", "wood", "brick", "slate", "giants", "bills", "street")]
    for r in man["materials"]:
        if r["name"] in flat:
            for k in ("roughnessMap", "metallicMap", "occlusionMap"):
                drop.add(r.get(k) or ""); r[k] = ""
            r["roughness"] = 0.62 if r["name"] == MAT["street"].name else 0.88; r["metallic"] = 0.0
    keep = {v for r in man["materials"] for v in r.values() if isinstance(v, str)}; json.dump(man, open(mp, "w"), separators=(",", ":"))
    for f in drop - {""} - keep:
        os.remove(os.path.join(out, f))
    for r in man["materials"]:
        for k, size in (("roughnessMap", 128), ("metallicMap", 128), ("occlusionMap", 128), ("normalMap" if "normalMap" in r else "normal", 256 if r["name"] in [MAT[q].name for q in ("concrete", "iron", "asphalt", "slate", "wood")] else 512)):
            f = r.get(k)
            if isinstance(f, str) and f:
                im = Image.open(os.path.join(out, f))
                if im.size[0] > size:
                    im.resize((size, size), Image.LANCZOS).save(os.path.join(out, f), **({"quality": 92} if f.endswith("jpg") else {}))
    for f in os.listdir(out):
        if f.endswith((".png", ".jpg")) and f != "preview.jpg":
            mb += float(np.prod(Image.open(os.path.join(out, f)).size)) * 4 * 1.333 / 1048576
    print("  textures %.1f MB" % mb); return mb


def main():
    t0 = time.time(); os.makedirs(G["STAGE"], exist_ok=True); paint_materials(); hook(); G["set_environment"](); G["assemble"](); n0, b0 = len(s.items), len(s.boxes); [G["SHELL"].discard(id(it)) for it in s.items if s.mats[it.mat].name == MAT["facade"].name]; second_coat(); G["flush"]()                                    # after settle(), so that no old wall moves for new paint
    print("assembled: %d render triangles, %d boxes, %.1f s" % (sum(it.mesh.nt for it in s.items if it.visible), len(s.boxes), time.time() - t0)); bvh = BVH(collision()); G["check_lines"](bvh); G["check_markers"](bvh); clear_of(n0, b0)
    G["tidy"]()
    if DRY:
        return
    G["bake_light"](); bright(); G["lean_colliders"](); sky = os.path.join(G["STAGE"], G["SKY_FILE"]); G["paint_sky"](sky); art.sky(sky, sky)
    keep = s.validate; s.validate = lambda: ([], []); out = s.build(G["OUT"], cell=-1); s.validate = keep; shutil.copyfile(sky, os.path.join(out, G["SKY_FILE"])); shrink(out)
    gp = os.path.join(out, "gameplay.json"); play = json.load(open(gp)); play["boostDensity"] = G["BOOST_DENSITY"]; play["closeQuarters"] = dict(cell=2.5, origin=[0, 0, 0], heat=1.15, speedKill=22, warp=0.6, boosts=True); json.dump(play, open(gp, "w"), indent=1)
    import forge_install
    errors, warns = forge_install.validate(out); [print("  validate:", w) for w in errors + [w for w in warns if "exceeds boundsM" not in w]]; st = s.stats; print("  %d triangles, %d chunks, %d materials, geometry %.1f MB; %.1f s" % (st["renderTriangles"], st["renderChunks"], st["materials"], os.path.getsize(os.path.join(out, "geometry.bytes")) / 1048576, time.time() - t0))
    print("only added:", ck.only_added(BACKUP, out))
    if "--look" in ARGV:
        shots = json.load(open(os.path.join(ck.LANE, SLUG, "look.json"))); only = [a[8:].split(",") for a in ARGV if a.startswith("--shots=")]; draw([q for q in shots if not only or q["name"] in only[0]])
    print("done %.1f s" % (time.time() - t0))


def draw(shots):
    """Pictures with the builder's own renderer, in one more process to stay under the memory cap."""
    import subprocess
    json.dump(dict(shots=shots), open(os.path.join(G["STAGE"], "shots.json"), "w")); subprocess.call([sys.executable, os.path.abspath(__file__), "--draw"], env=dict(os.environ, OMP_NUM_THREADS="6"))


if __name__ == "__main__":
    if "--draw" in ARGV:
        from PIL import Image
        paint_materials(); todo = json.load(open(os.path.join(G["STAGE"], "shots.json"))); lk = G["Look"](G["OUT"]); d = os.path.join(ck.LANE, SLUG, "proof", "look"); os.makedirs(d, exist_ok=True)
        for sh in todo["shots"]:
            Image.fromarray((lk.render(sh, 960, 540, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(d, sh["name"] + ".png"))
    else:
        main()
