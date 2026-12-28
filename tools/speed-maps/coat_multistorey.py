#!/usr/bin/env python3
"""MULTISTOREY's second coat. Runs the untouched build_multistorey.py with new paint in its materials, tints and lamps, then adds on top:

  seven floors in seven colors, each with its gang on the pillars and its big picture on deck and ceiling; teeth round every hole;
  THE TUBE MAN, a seven-storey inflatable dancer who stands in the flood and waves over the roof; the drum ramp as a coiled snake;
  the paint of all floors running out over the street.

Only adds: coatkit_c.only_added proves that gameplay, boxes and collision of the old map are all still there.
  coat_multistorey.py [--plain] [--dry] [--look] [--shots=a,b]
  --plain: the old builder without any paint (must equal the installed map)   --dry: no light bake, only counts and clearance"""
import json
import math
import os
import shutil
import sys
import time

import numpy as np

import coatkit_c as ck
import coat_multistorey_art as art
from coat_multistorey_art import ACID, BONE, CELL, DEEP, GOLD, INK, MAIN, PALE
from mapforge.raycast import BVH

SLUG = "multistorey"; PLAIN, DRY = "--plain" in sys.argv, "--dry" in sys.argv; BUDGET = 146500
BACKUP = os.path.join(ck.LANE, SLUG, "backup", "forge-multistorey.20261222_2036"); UP = np.array([0, 1.0, 0])


# ================================================================================================= the first coat, with hooks
def base():
    src = open(os.path.join(ck.HERE, "build_multistorey.py")).read()

    def sub(old, new):
        nonlocal src
        if src.count(old) != 1:
            raise SystemExit("build_multistorey.py changed: %d x %r" % (src.count(old), old[:70]))
        src = src.replace(old, new)
    if not PLAIN:
        sub("E = 1.35 * D + 1.8 * G_ + FLOOR", "E = 1.35 * D + 1.8 * G_ + FLOOR + FILL(p, n)")
        sub('b = tg.brick(size, seed, color="#5a3d36", color2="#7a5648", mortar="#55504e"', 'b = tg.brick(size, seed, color="#b0a09a", color2="#cdbdb2", mortar="#857a78"')
        sub("hue = np.array([[1.0, 0.94, 0.92], [1.10, 0.98, 0.86], [0.86, 0.95, 1.05], [1.06, 0.84, 0.80], [0.95, 1.0, 0.94]][i % 5]) * t", "hue = np.array([[0.62, 0.34, 1.10], [0.16, 0.66, 0.80], [1.10, 0.36, 0.42], [1.06, 0.62, 0.20], [0.30, 0.42, 1.10]][i % 5]) * t")
        sub("HAZE = (0.150, 0.215, 0.315)", "HAZE = (0.300, 0.150, 0.420)")
        sub("AMB = dict(sky=(0.42, 0.50, 0.68), equator=(0.40, 0.45, 0.56), ground=(0.30, 0.30, 0.34))", "AMB = dict(sky=(0.56, 0.58, 0.80), equator=(0.54, 0.52, 0.66), ground=(0.44, 0.38, 0.46))")
    g = {"__name__": "multistorey_base", "__file__": os.path.join(ck.HERE, "build_multistorey.py"), "FILL": lambda p, n: 0.0}; exec(compile(src, "build_multistorey.py", "exec"), g)
    return g


ARGV, sys.argv = sys.argv, [sys.argv[0]] + [a for a in sys.argv[1:] if a in ("--fast",)]
G = base(); sys.argv = ARGV; mf, nz, s, MAT, B, at, on, rgb, unit, lamp, glow = (G[k] for k in ("mf", "nz", "s", "MAT", "B", "at", "on", "rgb", "unit", "lamp", "glow"))
SY, NY, CX0, CX1, DC, DR0, DR1, KC, KR0, KR1, SLAB, standing = (G[k] for k in ("SY", "NY", "CX0", "CX1", "DC", "DR0", "DR1", "KC", "KR0", "KR1", "SLAB", "standing"))
CEIL = ["#2f78d8", "#ffe07a", "#ffe6c0", "#cfe4ff", "#b06cff", "#ff9a4c"]                    # the ceiling over each floor
LAMP = ["#7ff2df", "#ffe59a", "#ffc894", "#a8d0ff", "#ff9ade", "#ff9c58", "#ffd0a0"]        # pale lamps, so that the paint keeps its color


def room(x, y, z):
    """The floor a point belongs to: 0 drowned .. 6 roof."""
    return int(np.clip(math.floor((y + (6 if z < 0 else 3)) / 6.0 + 0.02), 0, 6))


def paint_materials():
    """New pictures in the old atlases, one painted deck a floor."""
    C = G["CUSTOM"]; art.OLD_MURAL.append(C["ms_mural"](1024)["albedo"]); tg = G["tg"]
    C.update(ms2_deck=art.deck, ms2_column=art.columns, ms2_mural=art.murals, ms2_asphalt=art.asphalt); tg.GENERATORS.update(C); cm = G["custom_mat"]
    for k in range(7):
        MAT["deck%d" % k] = cm("deck_concrete_%s" % ["drowned", "toll", "market", "slalom", "gig", "burnt", "roof"][k], "ms2_deck", 12.0, size=512, normal=0.0, params=dict(k=k))
    MAT["column"] = cm("column_concrete", "ms2_column", 1.0, size=1024, normal=0.0, params=dict(rev=2)); MAT["mural"] = cm("mural_paint_concrete", "ms2_mural", 1.0, size=2048, normal=0.0, cull="off", params=dict(rev=2)); MAT["asphalt"] = cm("asphalt_wet", "ms2_asphalt", 13.0, size=512, bump=0.4, normal=0.4)
    G["FLATMATS"] = G["FLATMATS"] + tuple("deck%d" % k for k in range(7))
    G["LEVEL"][:] = MAIN[:6] + ["#d9dde4", "#d9dde4"]; G["THEME"][:] = LAMP
    G["PAINTS"][:] = ["#ff3b2e", "#18b8c8", "#ffc21a", "#f7ead0", "#3fd24a", "#6a4dff", "#ff7a1a", "#c9cbe8", "#ff3fa4"]


def hook():
    """Repaints what the old builder lays down; every random draw, box and collision triangle stays."""
    o = {k: G[k] for k in ("add", "add_sheet", "build_carpark", "build_tower", "build_drum", "build_corkscrew", "build_station", "build_roofs", "build_stairs", "build_neighbors", "build_fascia", "build_litter", "build_roof", "pool_light", "streak", "mural", "decal", "car", "B", "rail_wall", "container")}; where = [""]

    def container(x, y, z, yaw, tint, L=6.1, door=False):
        tint = rgb(["#ff34a4", "#18b8c8", "#ff7c14"][len(CONT) % 3]) * 1.15; CONT.append((x, y, z, yaw, L)); return o["container"](x, y, z, yaw, tint, L, door)
    G["container"] = container

    def inside(name):
        def f(*a, **k):
            where.append(name); r = o[name](*a, **k); where.pop(); return r
        return f
    for n in ("build_carpark", "build_tower", "build_drum", "build_corkscrew", "build_station", "build_stairs", "build_neighbors", "build_fascia", "build_litter", "build_roof"):
        G[n] = inside(n)

    def add(mesh, mat, collide="mesh", **kw):
        if mesh is None or mesh.nt == 0:
            return None
        P = mesh.P; c = P.mean(0)
        if mat == "deck":
            w = where[-1]; k = 6 if w == "build_drum" else 4 if w == "build_corkscrew" else 0 if (c[0] < CX0 or c[1] < -2.5) else room(c[0], c[1] + 0.3, -1 if c[2] < 6 else 1); mesh.C[:, :3] = np.float32([0.96, 0.95, 0.97]); G["weather"](mesh, 0.40); return o["add"](mesh, MAT["deck%d" % k], collide, **kw)
        if mat == "conc" and where[-1] == "build_carpark" and P[:, 1].max() < 0.2:
            mesh.C[:, :3] = np.float32(rgb(MAIN[0]) * 1.15 + 0.12)                                  # the walls of the drowned floor
        if mat == "asphalt":
            tar(mesh, where[-1] == "build_neighbors")
        return o["add"](mesh, mat, collide, **kw)
    G["add"] = add

    def add_sheet(parts, mats, tints=(None, None, None), collide=True):
        f, b, r = parts; w = where[-1]; c = f.P.mean(0)
        if w == "build_carpark":
            k = room(c[0], c[1] + 0.3, -1 if c[2] < 6 else 1); tints = (None, rgb(CEIL[max(k - 1, 0)]) * 1.45, rgb(MAIN[k]) * 1.7); mats = ("deck",) + tuple(mats[1:])
        elif w == "build_tower":
            k = int(round(c[1] / 6.0 + 1)) % 7; f.tags["deck"] = k; tints = (None, rgb(CEIL[(k - 1) % 6]) * 1.45, rgb(MAIN[k]) * 1.7); solid = f.tags["solid"]; f.C[:, :3] = 0.96; G["weather"](f, 0.40); f.tags = dict(solid=solid); f.UV[:] = f.P[:, [0, 2]]
            o["add"](f, MAT["deck%d" % k], "mesh"); return o["add_sheet"]((mf.Mesh(), b, r), mats, tints, collide)
        elif w == "build_drum":
            tints = (None, rgb("#ff4fae") * 1.3, rgb(ACID) * 1.5)
        elif w == "build_corkscrew":
            tints = (None, rgb("#ff5ab8") * 1.4, rgb("#ffd01a") * 1.6)
        return o["add_sheet"](parts, mats, tints, collide)
    G["add_sheet"] = add_sheet

    def B2(mat, mesh, tint=None, collide=None):
        w = where[-1]
        if mat == "lake":                                                                              # painted waves on the flood
            mesh.UV = np.float32(mesh.P[:, [0, 2]] * 0.5); c = mesh.C[:, :3]; mesh.C[:, :3] = np.float32(np.clip(0.50 + 0.16 * c, 0.5, 1.5)); mat = "deck0"
        elif mat == "conc" and tint is not None:
            if w == "build_drum":
                tint = rgb("#6a3dff") * 1.5
            elif w == "build_tower":
                tint = rgb("#5a35e8") * 1.5
            elif w == "build_stairs":
                tint = rgb("#4a30c8") * 1.5 if np.allclose(rgb(tint), G["CREAM"]) else rgb("#ffd01a") * 1.3
            elif w == "build_station":
                tint = rgb("#ffd01a") * 1.4
            elif w == "build_fascia":                                                                # every slab edge wears the color of its floor
                c = mesh.P.mean(0); k = room(c[0], c[1] + 0.9, c[2]); tint = rgb(MAIN[k]) * (1.25 + 0.35 * ((abs(c[0] * 3 + c[2]) // 6) % 2)) if k != 5 else rgb("#ff7c14") * 1.5
            elif w == "build_litter" and mesh.P[:, 1].max() < 0.3 and np.ptp(mesh.P[:, 0]) + np.ptp(mesh.P[:, 2]) > 12:                       # pavements
                tint = rgb("#19c4c0") * 1.5
        elif mat == "conc" and w == "build_corkscrew":
            mesh.C[:, :3] = np.where((np.abs(mesh.C[:, :3] - np.float32(G["CREAM"])) < 0.02).all(1)[:, None], np.float32(rgb("#8a4dff") * 1.5), mesh.C[:, :3])
        elif mat == "ply" and w == "build_roof" and np.ptp(mesh.P[:, 1]) > 5:
            tint = rgb("#ff34a4") * 1.7
        elif mat == "iron" and w == "build_station":
            tint = rgb("#ff34a4") * 1.7 if mesh.P[:, 1].max() > 8 else rgb("#efe2c6")
        return o["B"](mat, mesh, tint, collide)
    G["B"] = B2

    def rail_wall(C, r, us, yf, h, w, mat="conc", tint=None, skip=None, collide="mesh"):
        drum = C is DC or tuple(C) == tuple(DC); o["rail_wall"](C, r, us, yf, h, w, mat, rgb("#123a16") * 1.4 if drum else rgb("#fff0d2") * 1.5, skip, collide)
        STRIPES.append((C, r, us, yf, h, w, skip))
    G["rail_wall"] = rail_wall
    G["pool_light"] = lambda x, y, z, *a, **k: o["pool_light"](x, y + 0.022, z, *a, **k); G["streak"] = lambda x, y, z, *a, **k: o["streak"](x, y + 0.024, z, *a, **k)
    G["mural"] = lambda cell, center, normal, w, h, n=4, tint=1.0, spin=0.0: picture([CELL["mask"], CELL["cat"], CELL["devil"], CELL["singer"]][cell], center, normal, w, h, n, tint)

    def decal(center, normal, size, cell, *a, **k):
        c = np.asarray(center, float)
        if abs(normal[1]) < 0.3 and any(math.hypot(c[0] - x, c[2] - z) < 6.4 and size > 2 for (x, z, *_r) in G["STAIRS"]):
            return None                                                                             # the stair towers get whole pictures instead
        return o["decal"](center, normal, size, cell, *a, **k)
    G["decal"] = decal

    def car(x, y, z, yaw=0.0, kind="hatch", paint=0, burnt=False, lit=0, pitch=0.0, roll=0.0, wheels=True, solid=True):
        o["car"](x, y, z, yaw, kind, paint, burnt, lit, pitch, roll, wheels, solid)
        if not burnt:
            canvas(at(x, y, z, yaw, pitch, roll), kind, int(abs(x * 7 + z * 13 + y * 3)))
    G["car"] = car

    tubes = G["build_tubes"]

    def build_tubes():                                                                                  # the painted floors need no soft pools under every tube: 3 k triangles and a lot of overdraw saved
        keep = G["halo"], G["pool_light"]; G["halo"] = G["pool_light"] = lambda *a, **k: None; tubes(); G["halo"], G["pool_light"] = keep
    G["build_tubes"] = build_tubes
    G["FILL"] = fill; G["TRI_BUDGET"] = BUDGET


STRIPES = []


def tar(mesh, roofs):
    """The street takes the light of the floors: ultraviolet tar, with the neon of the building lying on it."""
    P = mesh.P.astype(float); x, z = P[:, 0], P[:, 2]; c = np.ones((len(P), 1)) * np.array([0.62, 0.46, 1.25])
    if not roofs:
        n1, n2, n3 = (nz.fbm2(x / 26 + a, z / 19 - a, 3, seed=q) for a, q in ((0, 3), (7, 5), (3, 8)))
        for n, col, k in ((n1, "#ff34a4", 1.5), (n2, "#12d0b4", 1.4), (n3, "#3f7bff", 1.4)):
            w = np.clip((n - 0.02) / 0.30, 0, 1)[:, None] ** 1.3 * 0.75; c = c * (1 - w) + rgb(col) * k * w
    mesh.C[:, :3] = np.float32(c)


FILLC = np.array([rgb(c) for c in MAIN])


def fill(p, n):
    """Light that the paint throws about: enough that nobody disappears between the pillars."""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]; k = np.clip(np.floor((y + np.where(z < 0, 6, 3)) / 6.0 + np.where(n[:, 1] < -0.5, -0.02, 0.02)), 0, 6).astype(int); car = (x > CX0 - 0.6) & (x < CX1 + 0.6) & (z > -48.7) & (z < 48.7) & (y < 30.2); tow = (x > 89) & (x < 115) & (z > -25) & (z < 7) & (y > 0.5)
    c = 0.11 + 0.13 * FILLC[k] + 0.05 * (k == 5)[:, None]; out = np.ones((len(p), 1)) * np.array([0.10, 0.085, 0.15]); out = np.where(car[:, None], c * 1.15, out); return np.where((tow & ~car)[:, None], c * 1.05, out)


# ================================================================================================= flat paint
def picture(cell, center, normal, w, h, n=4, tint=1.0, crop=(0.0, 1.0, 0.0, 1.0), up=None):
    """A cell of the 4 x 2 atlas as an upright (or lying) panel. crop: u0, u1, v0, v1 inside the cell, v from the bottom."""
    nn = unit(normal); u_ = np.array([0, 1.0, 0]) if up is None else np.asarray(up, float); u_ = unit(u_ - nn * float(u_ @ nn)); r_ = np.cross(u_, nn); c = np.asarray(center, float); row, col = divmod(cell, 4); e = 0.003
    nu, nv = (n, n) if np.ndim(n) == 0 else n; u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij"); P = c + r_ * ((u - 0.5) * w)[..., None] + u_ * ((v - 0.5) * h)[..., None]; cu, cv = crop[0] + (crop[1] - crop[0]) * u, crop[2] + (crop[3] - crop[2]) * v
    UV = np.stack([(col + e + (1 - 2 * e) * cu) / 4, 1 - (row + 1) / 2 + (e + (1 - 2 * e) * cv) / 2], -1); I = [k for i in range(nu) for j in range(nv) for b in [i * (nv + 1) + j] for k in ((b, b + nv + 1, b + nv + 2), (b, b + nv + 2, b + 1))]
    m = mf.Mesh(P.reshape(-1, 3), np.array(I), None, UV.reshape(-1, 2))
    if (m.N @ nn).mean() < 0:
        m.flip()
    G["B"]("mural", m, np.ones(3) * tint)


def blot(R, seed, n=18):
    """The outline of a thrown bucket of paint."""
    r = np.random.default_rng(seed); t = np.arange(n) * 2 * math.pi / n; k = 1 + 0.05 * np.sin(3 * t + r.uniform(0, 6)) + 0.035 * np.sin(4 * t + r.uniform(0, 6)); return np.stack([R * k * np.cos(t), R * k * np.sin(t)], 1)


def splat(cell, center, normal, R, up=(0, 0, 1), seed=0, tint=1.12, edge=BONE, off=0.026, n=18):
    """A big picture inside a blot, with a bone-white rim: flat on a deck, a ceiling or a wall."""
    nn = unit(normal); u_ = unit(np.asarray(up, float) - nn * float(np.asarray(up, float) @ nn)); r_ = np.cross(u_, nn); c = np.asarray(center, float) + nn * off; q = blot(R, seed, n); row, col = divmod(cell, 4); P, UV, I = [c], [(0.5, 0.5)], []
    for f in (0.55, 1.0):
        for (a, b) in q * f:
            P.append(c + r_ * a + u_ * b); UV.append((0.5 + 0.47 * a / R, 0.5 + 0.47 * b / R))
    for i in range(n):
        j = (i + 1) % n; I += [(0, 1 + i, 1 + j), (1 + i, 1 + n + i, 1 + n + j), (1 + i, 1 + n + j, 1 + j)]
    UV = np.array(UV); UV = np.stack([(col + np.clip(UV[:, 0], 0.004, 0.996)) / 4, 1 - (row + 1) / 2 + np.clip(UV[:, 1], 0.004, 0.996) / 2], 1); m = mf.Mesh(np.array(P), np.array(I), None, UV)
    if (m.N @ nn).mean() < 0:
        m.flip()
    G["B"]("mural", m, np.ones(3) * tint); o = q * (1 + 0.045 * (1 + 0.35 * np.sin(np.arange(n) * 2 * math.pi * 3 / n)))[:, None]; a, b = [np.array([c + r_ * v[0] + u_ * v[1] for v in w]) for w in (q, o)]; flat_strip(a, b, nn, edge)


def flat_strip(a, b, nn, color, mat="paint", closed=True, energy=1.0):
    n = len(a); I = [t for i in range(n if closed else n - 1) for j in [(i + 1) % n] for t in ((i, n + i, n + j), (i, n + j, j))]; m = mf.Mesh(np.concatenate([a, b]), np.array(I), np.tile(nn, (2 * n, 1)), np.zeros((2 * n, 2))); f = m.face_normals() @ nn < 0; m.I[f] = m.I[f][:, ::-1]; G["B"](mat, m, rgb(color) * energy)


def tri(P, nn, color, mat="paint", energy=1.0):
    P = np.asarray(P, float).reshape(-1, 3); n = len(P); m = mf.Mesh(P, np.arange(n).reshape(-1, 3), np.tile(nn, (n, 1)), np.zeros((n, 2))); f = m.face_normals() @ np.asarray(nn, float) < 0; m.I[f] = m.I[f][:, ::-1]; G["B"](mat, m, rgb(color) * energy)


def disc(center, nn, R, color, up=(0, 0, 1), n=12, ry=None, mat="paint", energy=1.0, off=0.0):
    nn = unit(nn); u_ = unit(np.asarray(up, float) - nn * float(np.asarray(up, float) @ nn)); r_ = np.cross(u_, nn); c = np.asarray(center, float) + nn * off; t = np.arange(n) * 2 * math.pi / n; q = c + np.outer(R * np.cos(t), r_) + np.outer((ry or R) * np.sin(t), u_)
    m = mf.Mesh(np.concatenate([[c], q]), np.array([(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]), np.tile(nn, (n + 1, 1)), np.zeros((n + 1, 2))); f = m.face_normals() @ nn < 0; m.I[f] = m.I[f][:, ::-1]; G["B"](mat, m, rgb(color) * energy)


def canvas(M, kind, seed):
    """Every parked car is somebody's canvas: a picture on the roof, one on each door."""
    r = np.random.default_rng(seed); (b0, b1, r0, r1, rh) = G["CARS"][kind][1]; side = {"hatch": 0.83, "sedan": 0.89, "van": 0.965, "pickup": 0.95}[kind]; d = G["decal"]; cells = ["cassette", "fist", "bolt", "eye", "rat", "sun", "wheel", "speaker"]; sprays = ["crown", "face", "blob"]
    d(on(M, (0, rh + 0.055, (r0 + r1) / 2)), M[:3, 1], min(1.25, r0 - r1 - 0.1), cells[int(r.integers(0, 8))], up=-M[:3, 2], off=0.02); c = sprays[int(r.integers(0, 3))]
    for q in (-1, 1):
        if kind == "van":
            d(on(M, (q * (side + 0.005), 1.30, -1.1)), M[:3, 0] * q, 1.5, c, off=0.03)
        else:
            d(on(M, (q * side, 0.56, 0.1)), M[:3, 0] * q, 0.62, c, off=0.02, aspect=2.4)


# ================================================================================================= the mouths
def mouths():
    """Round every hole the floor has gums and teeth, on the deck and on the ceiling below: count the colors, know your floor."""
    for half in "sn":
        for k in range(1, 7):
            y = (SY if half == "s" else NY)[k]; big = k == 6; step = 3.4 if big else 2.7; pts = [p for p in G["rim"](y, half, step) if p[4] == 0 and y in G["HOLES"]]; L = (3.3, 4.5) if big else (2.0, 2.8)
            for i, (a, b) in enumerate(zip(pts, pts[1:] + pts[:1])):
                pa, pb = np.array([a[0], a[1]]), np.array([b[0], b[1]]); gap = np.linalg.norm(pb - pa)
                if gap > 1.9 * step or gap < 0.3:
                    continue
                m = unit(np.array([a[2] + b[2], a[3] + b[3]])); mid = (pa + pb) / 2; g0a, g0b, g1a, g1b = pa - np.array(a[2:4]) * L[0], pb - np.array(b[2:4]) * L[0], pa - np.array(a[2:4]) * L[1], pb - np.array(b[2:4]) * L[1]; tip = mid - m * (0.35 + 0.25 * (i % 2))
                if not all(standing(q[0], q[1], y, 0.1) and G["CX0"] < q[0] < G["CX1"] for q in (g1a, g1b, g0a, g0b, tip)):
                    continue
                for (yy, sg, gum, tooth) in ((y + 0.024, 1, INK if k in (0, 2, 4, 6) else DEEP[k], BONE), (y - SLAB - 0.024, -1, DEEP[k - 1], PALE[k - 1])):
                    if sg < 0 and i % 2 and big:
                        pass
                    P = lambda q: np.array([q[0], yy, q[1]]); nn = np.array([0, sg, 0.0]); tri([P(g0a), P(g0b), P(tip)], nn, tooth, "glow", 0.86)                             # noqa: E731
                    tri([P(g0a), P(g0b), P(g1b), P(g0a), P(g1b), P(g1a)], nn, gum, "paint", 1.0)


def roof_face():
    """From the air the roof is a face and the hole is its mouth: two eyes on the north half, a nose, a lashing of brows."""
    y = NY[6] + 0.03; n = UP
    for (x, sg) in ((-13.0, -1), (23.0, 1)):
        z = 29.5; disc((x, y, z), n, 8.2, INK, n=22, ry=7.0); disc((x, y + 0.012, z), n, 7.4, BONE, n=22, ry=6.2); disc((x - sg * 1.6, y + 0.024, z - 1.6), n, 3.3, "#ff34a4", n=16); disc((x - sg * 1.6, y + 0.036, z - 1.6), n, 1.6, INK, n=12); disc((x - sg * 2.6, y + 0.048, z - 0.7), n, 0.6, "#ffffff", n=8)
        tri([(x - sg * 9.5, y + 0.05, z + 4.6), (x + sg * 8.5, y + 0.05, z + 11.0), (x + sg * 9.5, y + 0.05, z + 7.8)], n, INK)
    for x in (2.0, 8.6):
        disc((x, y, 20.6), n, 1.3, INK, n=10, ry=1.7)


# ================================================================================================= THE TUBE MAN
SPINE = [(9.0, -6.4, 2.0), (9.0, 1.0, 2.0), (8.8, 7.0, 2.4), (8.0, 10.0, 4.0), (7.2, 13.0, 5.6), (7.0, 17.0, 6.0), (7.0, 23.0, 6.0), (7.0, 29.0, 6.0), (6.4, 34.0, 5.2), (4.4, 39.0, 3.4), (3.4, 43.0, 1.8), (4.6, 47.0, 0.6)]


def cel(m, light, hot, tint, dark):
    """Unlit, three steps of shade: he glows from the inside, so he reads from every floor."""
    k = m.N @ unit(light); c = np.where((k > 0.45)[:, None], rgb(hot), np.where((k > -0.25)[:, None], rgb(tint), rgb(dark))); m.C[:, :3] = np.float32(c); return m


def shade(c):
    c = rgb(c); return np.clip(c * 1.08 + 0.10, 0, 1), c, np.clip(c * np.array([0.52, 0.42, 0.70]) + np.array([0.03, 0.0, 0.08]), 0, 1)


def hose(path, radii, color, seg=12, solid=True, caps=False, light=(-0.4, 0.5, -0.8)):
    """A stretch of inflated cloth: smooth rings round a path."""
    p = np.asarray(path, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); ref = np.array([0, 0, 1.0]) if abs(t[0][2]) < 0.8 else UP; P, N, I = [], [], []; a = np.arange(seg) * 2 * math.pi / seg
    for q, d, r in zip(p, t, radii):
        u = unit(np.cross(d, ref)); v = np.cross(d, u); n = np.outer(np.cos(a), u) + np.outer(np.sin(a), v); P.append(q + n * r); N.append(n)
    P, N = np.concatenate(P), np.concatenate(N)
    for i in range(len(p) - 1):
        for j in range(seg):
            b, c = i * seg + j, i * seg + (j + 1) % seg; I += [(b, c, c + seg), (b, c + seg, b + seg)]
    m = mf.Mesh(P, np.array(I), N, np.zeros((len(P), 2))); f = (m.face_normals() * N[m.I].mean(1)).sum(1) < 0; m.I[f] = m.I[f][:, ::-1]; cel(m, light, *shade(color)); G["B"]("glow", m, None, "mesh" if solid else None)


def ribbon(p, d, L, w, color, wave=0.6, n=5, seed=0, droop=0.0):
    """A streamer that snaps in the wind of the fan."""
    r = np.random.default_rng(seed); d = unit(d); s_ = unit(np.cross(d, [0.2, 0.3, 1.0])); u = np.cross(s_, d); f = r.uniform(0, 6.28); t = np.linspace(0, 1, n + 1); c = np.asarray(p, float) + np.outer(t * L, d) + np.outer(wave * t * np.sin(5.5 * t + f), u) + np.outer(-droop * t ** 2, UP); k = w * (1 - 0.75 * t ** 2)
    P = np.concatenate([c - np.outer(k / 2, s_), c + np.outer(k / 2, s_)]); I = [q for i in range(n) for q in ((i, i + 1, n + 2 + i), (i, n + 2 + i, n + 1 + i))]; m = mf.Mesh(P, np.array(I), None, np.zeros((len(P), 2))); lo, mid, dk = shade(color); m.C[:, :3] = np.float32(np.where((np.arange(2 * n + 2) % (n + 1) % 2 == 0)[:, None], lo, dk * 0.5 + mid * 0.5)); G["B"]("glow", m)


def tube_man():
    p = mf.catmull_rom(SPINE, 12); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); ys = p[:, 1]; at_y = lambda y: np.array([np.interp(y, ys, p[:, q]) for q in range(3)])                                    # noqa: E731
    seams = [-6.0, -2.4, 1.25, 4.25, 7.25, 10.25, 13.25, 16.25, 19.25, 22.25, 25.25, 28.25, 31.25, 35.0, 39.0, 43.0, 46.6]; R0 = lambda y: np.interp(y, [-6, 0, 8, 28, 36, 42, 47], [2.25, 2.1, 1.95, 1.95, 2.3, 2.7, 1.9])                      # noqa: E731
    for i, (a, b) in enumerate(zip(seams[:-1], seams[1:])):
        k = int(np.clip(math.floor(((a + b) / 2 - 1.25) / 6.0) + 1, 0, 6)); col = MAIN[k] if i % 2 == 0 or k == 6 else rgb(MAIN[k]) * 0.80 + rgb(PALE[k]) * 0.20; col = BONE if i in (13, 15) else col
        y = np.linspace(a, b, 4); hose([at_y(q) for q in y], [R0(q) * f for q, f in zip(y, (0.84, 1.03, 1.03, 0.84))], col)
    for k in range(0, 7):                                                                               # he is lit from the inside, floor by floor
        q = at_y(-2.5 if k == 0 else 6.0 * k - 1.75); lamp(q, np.asarray(rgb(MAIN[k])) * 0.6 + 0.4, 62, 25)
    lamp(at_y(41.0), "#e8ff9a", 90, 34)
    f0 = at_y(-6.0); G["B"]("iron", G["turn"]([(2.7, 0.0), (2.7, 0.9), (2.35, 1.15), (2.1, 1.15)], 14).move(f0[0], -6.0, f0[2]), rgb("#ff7c14"), "mesh")                         # the blower he stands on
    # head: a fat pillow with two faces
    c = np.array([5.4, 53.6, 0.0]); r = np.array([5.0, 6.3, 4.3]); n, m = 16, 9; u, v = np.meshgrid(np.linspace(0, 2 * math.pi, n + 1), np.linspace(0, math.pi, m + 1), indexing="ij"); q = np.stack([np.cos(u) * np.sin(v), np.cos(v), np.sin(u) * np.sin(v)], -1).reshape(-1, 3)
    I = [t for i in range(n) for j in range(m) for b in [i * (m + 1) + j] for t in ([(b, b + 1, b + m + 2)] if j < m - 1 else []) + ([(b, b + m + 2, b + m + 1)] if j > 0 else [])]; h = mf.Mesh(c + q * r, np.array(I), q / r / np.linalg.norm(q / r, axis=1, keepdims=True), np.zeros((len(q), 2))); w = (h.face_normals() * h.N[h.I].mean(1)).sum(1) < 0; h.I[w] = h.I[w][:, ::-1]; cel(h, (-0.4, 0.5, -0.8), *shade(MAIN[6])); G["B"]("glow", h, None, "mesh")

    def skin(a, b, off, sg):                                                                            # a point on the front (sg -1, south) or back of the head
        x, y = a / r[0], b / r[1]; z = math.sqrt(max(0.02, 1 - x * x - y * y)); return c + np.array([a * (1 + off / 5), b * (1 + off / 6), sg * (z * r[2] + off)])

    def patch(poly, off, sg, color):
        poly = np.asarray(poly, float); m_ = poly.mean(0); P = [skin(*m_, off, sg)] + [skin(*(m_ + (t - m_) * 0.55), off, sg) for t in poly] + [skin(*t, off, sg) for t in poly]; k = len(poly); I = [t for i in range(k) for j in [(i + 1) % k] for t in ((0, 1 + i, 1 + j), (1 + i, 1 + k + i, 1 + k + j), (1 + i, 1 + k + j, 1 + j))]
        g = mf.Mesh(np.array(P), np.array(I), None, np.zeros((len(P), 2))); G["B"]("glow", g, rgb(color))
    ov = lambda x, y, a, b, k=12: [(x + a * math.cos(t), y + b * math.sin(t)) for t in np.arange(k) * 2 * math.pi / k]                                                       # noqa: E731
    for sg in (-1, 1):
        patch([(-3.6, -0.6), (-2.0, -1.3), (0, -1.55), (2.0, -1.3), (3.6, -0.6), (3.0, -3.0), (1.6, -4.4), (0, -4.8), (-1.6, -4.4), (-3.0, -3.0)], 0.10, sg, INK)
        for i in range(6):                                                                              # upper and lower teeth
            x = -2.75 + 1.1 * i; yt = -1.45 + 0.065 * x * x; tri([skin(x - 0.5, yt + 0.12, 0.22, sg), skin(x + 0.5, yt + 0.12, 0.22, sg), skin(x, yt - 1.15 + 0.3 * (i % 2), 0.22, sg)], (0, 0, sg), BONE, "glow")
            if 0 < i < 5:
                tri([skin(x - 0.42, -4.35 + 0.17 * x * x, 0.22, sg), skin(x + 0.42, -4.35 + 0.17 * x * x, 0.22, sg), skin(x, -3.35 + 0.17 * x * x, 0.22, sg)], (0, 0, sg), BONE, "glow")
        for e in (-1, 1):
            if sg < 0:
                patch(ov(e * 1.75, 1.75, 1.55, 1.75), 0.12, sg, INK); patch(ov(e * 1.75, 1.75, 1.30, 1.50), 0.20, sg, "#fffdf2"); patch(ov(e * 1.75 + 0.35, 1.35, 0.50, 0.55, 8), 0.30, sg, INK)
            else:                                                                                       # behind his back he is dead tired
                for a in (-1, 1):
                    patch([(e * 1.8 - 1.1, 1.8 - a * 1.1 - 0.25), (e * 1.8 - 1.1, 1.8 - a * 1.1 + 0.25), (e * 1.8 + 1.1, 1.8 + a * 1.1 + 0.25), (e * 1.8 + 1.1, 1.8 + a * 1.1 - 0.25)], 0.14, sg, INK)
            patch([(e * 0.5, 3.55), (e * 0.5, 4.05), (e * 3.2, 4.55), (e * 3.3, 3.95)], 0.16, sg, INK)
    for i in range(11):                                                                                 # hair out of the top of the tube
        a = 2 * math.pi * i / 11; d = np.array([0.75 * math.cos(a) + 0.15, 1.5, 0.75 * math.sin(a)]); ribbon(c + np.array([1.9 * math.cos(a), 5.5, 1.7 * math.sin(a)]), d, 8.0 + 2.2 * (i % 3), 1.5, ["#ff34a4", "#ffd01a", "#12d0b4", "#ff7c14", "#2673ff"][i % 5], 1.1, 5, i)
    # collar with spikes
    nk = at_y(46.8); hose([nk - [0, 0.6, 0], nk + [0, 0.6, 0]], [2.25, 2.25], "#2a1838", 14)
    for i in range(12):
        a = 2 * math.pi * i / 12; d = np.array([math.cos(a), 0, math.sin(a)]); g = mf.lathe([(0.34, 0.0), (0.0, 1.25)], 4); M = np.eye(4); M[:3, 1] = d; M[:3, 0] = np.array([-d[2], 0, d[0]]); M[:3, 2] = np.cross(M[:3, 0], M[:3, 1]); M[:3, 3] = nk + d * 2.1; G["B"]("glow", g.transform(M), rgb("#e8e2ff"))
    # arms: one up, one folded over
    sh = at_y(42.0); arms = ([(-1.6, 0, 0), (-6.0, 1.6, -0.8), (-10.0, 5.2, -1.4), (-13.0, 10.4, -1.2), (-14.4, 15.6, -0.6)], [(1.6, 0, 0), (6.0, 1.5, -0.6), (9.2, 5.6, -1.2), (10.6, 11.0, -1.0), (14.2, 13.4, -1.6)])
    for q, arm in enumerate(arms):
        path = mf.catmull_rom([tuple(sh + np.array(v)) for v in arm], 4); rr = np.linspace(1.35, 0.95, len(path)); cut = len(path) // 2; hose(path[:cut + 1], rr[:cut + 1], MAIN[6], 9); hose(path[cut:], rr[cut:], "#ff34a4", 9); d = unit(path[-1] - path[-2])
        for i in range(5):
            a = math.radians(-52 + 26 * i); sd = unit(np.cross(d, [0, 0, 1.0])); ribbon(path[-1] - d * 0.3, d * math.cos(a) + sd * math.sin(a), 5.2 - 0.5 * abs(i - 2), 0.95, ["#ffd01a", "#ff34a4", ACID, "#12d0b4", "#ff7c14"][i], 0.7, 4, 40 + 5 * q + i, 1.2 if q else 0.2)


# ================================================================================================= the ramps
def snake():
    """The drum ramp is a snake that has eaten the queue: coral bands round the parapet, its head laid on the crown."""
    cols = [ACID, ACID, "#ff34a4", INK, "#ffd01a", INK, "#ff34a4"]; pink = ["#ff34a4", BONE]
    for (C, r, us, yf, h, w, skip) in STRIPES:
        drum = tuple(C) == tuple(DC); outer = (r > DR0 + 4) if drum else True
        if not outer:
            continue
        R = r + w / 2 + 0.03; lo = -0.46; P, N, C_, I = [], [], [], []
        for i, (a, b) in enumerate(zip(us[:-1], us[1:])):
            if (skip is not None and (skip(a) or skip(b))) or b - a < 1.0:
                continue
            j = len(P); ya, yb = float(yf(np.array(a))), float(yf(np.array(b))); k = int(math.floor(a / (13.0 if drum else 20.0))); c = rgb(cols[k % len(cols)] if drum else pink[k % 2]); lean = 0.0 if drum else 6.0
            for (an, yy) in ((a - lean, ya + lo), (b - lean, yb + lo), (b + lean, yb + h), (a + lean, ya + h)):
                P.append(G["on_circle"](C, R, np.array(an), yy)); t = math.radians(an); N.append((math.sin(t), 0, math.cos(t))); C_.append(c * 1.05)
            I += [(j, j + 1, j + 2), (j, j + 2, j + 3)]
        m = mf.Mesh(np.array(P), np.array(I), np.array(N), np.zeros((len(P), 2))); f = (m.face_normals() * m.N[m.I].mean(1)).sum(1) < 0; m.I[f] = m.I[f][:, ::-1]; m.C[:, :3] = np.float32(np.array(C_)); G["B"]("paint", m)
    # the head: comes up out of the drum, hangs over the crown and looks down at the south street
    az = 212.0; f = np.array([math.sin(math.radians(az)), 0, math.cos(math.radians(az))]); sd = np.array([f[2], 0, -f[0]]); O = np.array([DC[0], 0, DC[1]]); pt = lambda l, y, q=0.0: O + f * l + UP * y + sd * q                                  # noqa: E731
    path = mf.catmull_rom([tuple(pt(*v)) for v in ((12.6, 37.9, 9.0), (14.5, 38.6, 5.2), (17.0, 41.0, 1.6), (20.0, 43.4, 0.0), (23.0, 43.6, 0.0), (25.2, 42.0, 0.0))], 3); rr = np.interp(np.linspace(0, 1, len(path)), [0, 0.3, 0.8, 1], [0.5, 1.5, 1.75, 1.6])
    for i in range(0, len(path) - 1, 3):
        hose(path[i:i + 4], rr[i:i + 4], [ACID, "#ff34a4", ACID, "#ffd01a", ACID][(i // 3) % 5], 10, light=(-0.3, 0.8, -0.5))
    d = unit(f * 0.62 - UP * 0.78); up = unit(f * 0.78 + UP * 0.62); c = pt(26.6, 39.6); n, m = 14, 8; u, v = np.meshgrid(np.linspace(0, 2 * math.pi, n + 1), np.linspace(0, math.pi, m + 1), indexing="ij"); q = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)], -1).reshape(-1, 3); wide = 1 + 0.28 * np.clip(-q[:, 2], 0, 1)
    R = np.stack([sd, up, d]); P = c + (q * np.stack([3.1 * wide, 1.9 * wide, np.full(len(q), 5.0)], 1)) @ R; N = (q / [3.1, 1.9, 5.0]) @ R; N /= np.linalg.norm(N, axis=1, keepdims=True); I = [t for i in range(n) for j in range(m) for b in [i * (m + 1) + j] for t in ([(b, b + 1, b + m + 2)] if j < m - 1 else []) + ([(b, b + m + 2, b + m + 1)] if j > 0 else [])]
    h = mf.Mesh(P, np.array(I), N, np.zeros((len(P), 2))); w = (h.face_normals() * h.N[h.I].mean(1)).sum(1) < 0; h.I[w] = h.I[w][:, ::-1]; cel(h, unit(up + UP * 0.3 - sd * 0.3), *shade(ACID)); low = N @ up < -0.30; h.C[low, :3] = np.float32(rgb("#ffe89a")); G["B"]("glow", h, None, "mesh")
    for q in (-1, 1):
        e = c + sd * q * 1.75 + up * 1.62 - d * 0.6; nn = unit(up * 0.75 + d * 0.55 + sd * q * 0.30); G["B"]("glow", mf.icosphere(1.05, 1).move(*e), rgb("#ffd01a"), "mesh"); disc(e + nn * 1.02, nn, 0.24, INK, d, 8, 0.86, "glow"); nose = c + sd * q * 0.62 + up * 0.92 + d * 4.15; disc(nose, unit(up * 0.6 + d), 0.24, INK, up, 6, 0.36, "glow")
        fang = c + d * 3.6 + sd * q * 1.35 - up * 1.0; G["B"]("glow", mf.lathe([(0.36, 0.0), (0.0, 2.1)], 5).transform(G["frame"](fang, up, -d) @ G["rot_x"](90) if False else np.block([[np.stack([sd, unit(d * 0.35 - up), np.cross(sd, unit(d * 0.35 - up))], 1), fang[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]])), rgb(BONE))
    t0 = c + d * 4.7 - up * 0.2; flick = [t0, t0 + d * 2.4 + up * 0.5, t0 + d * 4.4 + up * 0.1]; hose(flick, [0.34, 0.30, 0.26], "#ff34a4", 5, False)
    for q in (-1, 1):
        hose([flick[-1], flick[-1] + d * 1.5 + sd * q * 0.9 + up * 0.6], [0.26, 0.02], "#ff34a4", 5, False)
    lamp(c + f * 7 + UP * 3, "#f4ffb0", 60, 26)


def totems():
    """Stair towers and tower posts wear the gangs of the floors they lead to, each at its own height."""
    for (x, z, yaw, top, base_) in G["STAIRS"]:
        M = at(x, 0, z, yaw)
        for k in range(int(top // 6)):
            cell = [1, 2, 3, 4, 5, 6][k] if k < 6 else 6
            for q in (-1, 1):
                nn = M[:3, 0] * q; c = on(M, (q * 4.5, 6.0 * k + 3.0, 0.0)) + nn * 0.03
                if abs(c[0] - CX0) < 0.4 and base_ == 3 and False:
                    continue
                picture(cell, c, nn, 5.7, 5.7, 2, 1.1)
            if k:
                nn = -M[:3, 2]; picture(cell, on(M, (0, 6.0 * k + 2.2, -3.03 if x != -16.5 else -2.99)), nn, 8.2, 4.25, (3, 2), 1.1, (0.0, 1.0, 0.22, 0.74))
    # tower: every post is wrapped in two small figures a floor
    posts = [(x, z) for x in (90.6, 102.0, 113.4) for z in (-23.4, 5.4)] + [(x, z) for x in (90.6, 113.4) for z in (-6.0,)] + [(96.0, -18.0), (108.0, -18.0), (96.0, -6.0), (108.0, -6.0)]
    for (x, z) in posts:
        for f in range(0, 6):
            y0 = 6.0 * f + 0.02; k = (f + 1) % 7; fld = G["tower_field"](6.0 * (f + 1))
            if fld is not None and float(fld(np.array(x), np.array(z))) < 0.6:
                continue
            for q in range(4):
                a = math.radians(90 * q); nn = np.array([math.sin(a), 0, math.cos(a)]); r_ = np.cross(UP, nn); c = np.array([x, y0, z]) + nn * 0.425; cu, cv = k % 4, k // 4; u0 = (cu + 0.006 + 0.5 * (q % 2)) / 4; u1 = u0 + 0.488 / 4; v0, v1 = 1 - (cv + 1 - 0.004) / 2, 1 - (cv + 0.004) / 2
                for (ya, yb) in ((0.0, 2.75), (2.75, 5.5)):
                    m = mf.Mesh(np.array([c - r_ * 0.4 + UP * ya, c + r_ * 0.4 + UP * ya, c + r_ * 0.4 + UP * yb, c - r_ * 0.4 + UP * yb]), np.array([(0, 1, 2), (0, 2, 3)]), np.tile(nn, (4, 1)), np.array([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])); w = m.face_normals() @ nn < 0; m.I[w] = m.I[w][:, ::-1]; G["B"]("column", m, G["PALE"])


# ================================================================================================= the street
def river(pts, color, w=1.5, seed=0, y=0.028):
    """Paint that ran out of the building: a band with a wandering edge, a blob at its end, and a wet highlight."""
    p = G["spline"]([(a, 0, b) for a, b in pts], False, 5.0); p[:, 1] = y; t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); sd = np.stack([t[:, 2], 0 * t[:, 0], -t[:, 0]], 1); r = np.random.default_rng(seed); q = np.arange(len(p)); k = w * (1 + 0.16 * np.sin(q * 0.9 + seed) + 0.10 * np.sin(q * 2.3 + 2 * seed)); k[-1] *= 0.6
    flat_strip(p - sd * k[:, None] / 2, p + sd * k[:, None] / 2, UP, color, "paint", False, 1.05); disc(p[-1] + UP * 0.004, UP, w * 1.25, color, n=14, energy=1.05)
    for i in range(1, len(p) - 4, 6):
        g = slice(i, i + 3); flat_strip(p[g] + sd[g] * k[g, None] * 0.18 + UP * 0.012, p[g] + sd[g] * k[g, None] * 0.30 + UP * 0.012, UP, np.clip(rgb(color) * 0.5 + 0.55, 0, 1), "paint", False, 1.05)
    for _ in range(3):
        i = int(r.integers(2, len(p) - 2)); disc(p[i] + sd[i] * (w * 0.9 + r.uniform(0.3, 1.0)) * r.choice([-1, 1]) + UP * 0.004, UP, r.uniform(0.25, 0.6), color, n=8)


def street():
    for i, c in enumerate((MAIN[1], MAIN[2], MAIN[3], MAIN[4], MAIN[5], MAIN[6])):                       # out of the entrance, across the south street, and away in both directions
        o = 1.75 * i
        if i % 2 == 0:
            river([(23.0 + 0.9 * i, -49.5), (23.0 + 0.9 * i, -54.5), (20.0 - o, -58.0 - 0.5 * o), (0.0, -59.0 - 0.9 * o), (-40.0, -59.5 - 0.9 * o), (-80.0, -60.5 - 0.9 * o), (-103.0, -64.0 - 0.8 * o), (-112.0 - 0.7 * o, -74.0 - 0.4 * o)], c, 1.5, i, 0.022 + 0.003 * i)
        else:
            river([(23.0 + 0.9 * i, -49.5), (23.0 + 0.9 * i, -54.5), (33.0 + 0.6 * o, -58.5 - 0.6 * o), (52.0, -62.0 - 0.9 * o), (72.0, -62.0 - 0.9 * o), (92.0 + 0.4 * o, -56.0 - 0.7 * o), (100.0 + 0.9 * o, -42.0), (102.0 + 0.9 * o, -30.0)], c, 1.5, i, 0.022 + 0.003 * i)
    for i, c in enumerate((MAIN[4], MAIN[1], MAIN[0])):                                                  # the north-east corner
        river([(56.0, 47.0 + 1.8 * i), (72.0, 45.0 + 1.6 * i), (88.0, 42.0 + 1.7 * i), (100.0 + 1.4 * i, 34.0 + 1.6 * i), (104.0 + 1.7 * i, 20.0 + 2 * i)], c, 1.4, 20 + i, 0.022 + 0.003 * i)
    D = CELL["devil"]
    for (x, z, R, up, cell) in ((15.0, -84.6, 2.9, (0, 0, 1), D), (52.0, -72.5, 4.6, (-0.5, 0, 0.87), CELL["cat"]), (-116.0, -70.0, 4.6, (0.71, 0, 0.71), CELL["hound"]), (107.0, 45.5, 3.6, (-0.8, 0, -0.55), CELL["singer"]), (-104.0, 14.0, 4.2, (1, 0, 0), CELL["angler"]), (74.0, -14.0, 4.6, (-1, 0, 0), CELL["match"]), (-30.0, -78.0, 4.4, (0, 0, 1), CELL["troll"])):
        splat(cell, (x, 0.0, z), UP, R, up, int(abs(x)))
    # whole walls round the block
    for (c, nn, w, cell, lx) in (((-131.9, 6.4, -30.0), (1, 0, 0), 11.6, CELL["troll"], 1), ((-131.9, 7.4, -72.0), (1, 0, 0), 11.0, CELL["match"], 1), ((131.9, 9.0, -44.0), (-1, 0, 0), 15.0, CELL["angler"], 1), ((131.9, 9.0, 22.0), (-1, 0, 0), 15.0, CELL["singer"], 1), ((-100.0, 9.4, 59.86), (0, 0, -1), 15.0, CELL["hound"], 1), ((104.0, 9.4, 59.86), (0, 0, -1), 15.0, CELL["match"], 1),
                               ((-62.0, 5.2, -95.9), (0, 0, 1), 8.4, CELL["cat"], 0), ((62.0, 5.4, -95.9), (0, 0, 1), 8.4, CELL["hound"], 0)):
        h = G["roof_of"](c[0] + (4 if c[0] > 130 else -4 if c[0] < -130 else 0), c[2] + (4 if c[2] > 59 else -4 if c[2] < -95 else 0)); w = min(w, h - 1.0); c = (c[0], w / 2 + 0.7, c[2]); nn = np.array(nn, float); picture(cell, np.array(c) + nn * 0.05, nn, w, w, 4, 1.15); lamp(np.array(c) + nn * 8 + UP * w * 0.4, "#fff0d8", 95, 28, c, 62)


CONT = []


def containers():
    """The steel boxes in the street have a face on each long side."""
    for i, (x, y, z, yaw, L) in enumerate(CONT):
        M = at(x, y, z, yaw)
        for q in (-1, 1):
            c = on(M, (q * 1.27, 1.3, 0)); picture((CELL["cat"], CELL["match"], CELL["troll"], CELL["angler"])[(i * 2 + (q > 0)) % 4], c, M[:3, 0] * q, L - 0.3, 2.35, 1, 1.15, (0.02, 0.98, 0.26, 0.72))


def station():
    """The canopy is a jaw: teeth all round its edge, the oil devil on its roof of light, and every pump has a face."""
    x0, x1, z0, z1, y = G["STATION"]; h = 1.25
    for (o, u, nn, L) in (((x0, z0), (1, 0), (0, 0, -1), x1 - x0), ((x0, z1), (1, 0), (0, 0, 1), x1 - x0), ((x0, z0), (0, 1), (-1, 0, 0), z1 - z0), ((x1, z0), (0, 1), (1, 0, 0), z1 - z0)):
        n = int(L // 1.25); nn = np.array(nn, float); P = []
        for i in range(n):
            a, b = (np.array([o[0] + u[0] * t, 0, o[1] + u[1] * t]) + nn * 0.025 for t in (L * i / n + 0.06, L * (i + 1) / n - 0.06)); P += [a + UP * (y + 0.98), b + UP * (y + 0.98), (a + b) / 2 + UP * (y + 0.06)]
        tri(P, nn, BONE, "paint", 1.05)
    splat(CELL["devil"], (15.0, y, -77.0), (0, -1, 0), 5.4, (0, 0, 1), 3)
    for x in (3.4, 26.6):
        disc((x, y, -77.0), (0, -1, 0), 1.9, BONE, n=14, off=0.026); disc((x, y, -77.0), (0, -1, 0), 0.8, INK, n=10, off=0.040)
    for x in (6.0, 24.0):
        for q in range(4):
            a = math.radians(90 * q); nn = np.array([math.sin(a), 0, math.cos(a)]); r_ = np.cross(UP, nn); c = np.array([x, 0.0, -77.0]) + nn * 0.375; u0 = (3 + 0.006 + 0.5 * (q % 2)) / 4; u1 = u0 + 0.488 / 4; v0, v1 = 0.004, 0.496
            for (ya, yb) in ((0.2, 2.65), (2.65, 5.1), (5.1, 7.55)):
                m = mf.Mesh(np.array([c - r_ * 0.35 + UP * ya, c + r_ * 0.35 + UP * ya, c + r_ * 0.35 + UP * yb, c - r_ * 0.35 + UP * yb]), np.array([(0, 1, 2), (0, 2, 3)]), np.tile(nn, (4, 1)), np.array([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])); w = m.face_normals() @ nn < 0; m.I[w] = m.I[w][:, ::-1]; G["B"]("column", m, G["PALE"])
    for x in (10.0, 15.0, 20.0):
        for q in (-0.9, 0.9):
            for sg in (-1, 1):
                f = np.array([x, 0.18, -77.0 + q + sg * 0.285]); nn = np.array([0, 0, float(sg)])
                for e in (-0.2, 0.2):
                    disc(f + [e, 1.02 - 0.17, sg * 0.0], nn, 0.15, BONE, UP, 8); disc(f + [e * 0.9, 1.0 - 0.17, sg * 0.012], nn, 0.06, INK, UP, 6)
                tri([f + [-0.38, 0.60, 0.0], f + [0.38, 0.60, 0.0], f + [0.26, 0.24, 0.0], f + [-0.38, 0.60, 0.0], f + [0.26, 0.24, 0.0], f + [-0.26, 0.24, 0.0]], nn, INK); tri([v for t in range(4) for v in (f + [-0.36 + 0.18 * t, 0.59, sg * 0.012], f + [-0.18 + 0.18 * t, 0.59, sg * 0.012], f + [-0.27 + 0.18 * t, 0.42, sg * 0.012])], nn, BONE)


# ================================================================================================= the big pictures of the floors
DECKS = [(1, "s", -50, -27, 8.0), (1, "n", 34, 27, 8.0), (2, "s", 35.5, -33, 6.6), (2, "s", -46, -28, 8.0), (2, "n", -56, 27, 8.0), (2, "n", 37, 27, 7.4), (3, "s", -57.5, -20.5, 6.4), (3, "s", 37, -27, 8.0), (3, "n", -46, 27, 8.0), (3, "n", 40, 27, 8.0),
         (4, "s", 34, -24, 7.4), (4, "s", -58, -27, 8.0), (4, "n", -44, 27, 8.0), (4, "n", 42, 27, 7.6), (5, "s", -52, -24, 8.0), (5, "s", 42, -24, 8.0), (5, "n", -52, 27, 8.0), (5, "n", 42, 26, 8.0), (0, "n", -20, 30, 8.0), (0, "n", 30, 30, 7.6), (0, "s", -22.5, -29.0, 6.0)]


def floors():
    for i, (k, half, x, z, R) in enumerate(DECKS):
        y = (SY if half == "s" else NY)[k]; q = blot(R * 1.08, i); up = unit(np.array([-(x - 4), 0, -z * 0.7]))
        ok = lambda yy: all(standing(x + a, z + b, yy, 0.2) for a, b in q)                              # noqa: E731,B023
        if ok(y):
            splat(k, (x, y, z), UP, R, up, i)
        else:
            print("   deck picture has no floor at", k, half, x, z)
        yc = (SY if half == "s" else NY)[k + 1]
        if ok(yc):
            splat(k, (x, yc - SLAB, z), -UP, R, -up, i + 50, 1.25)
        else:
            print("   ceiling picture has no ceiling at", k, half, x, z)
    r = np.random.default_rng(5)                                                                        # things that look at you out of the flood
    for (x, z, yaw) in ((-20.0, -27.0, 230), (-6.0, -31.0, 260), (8.0, -22.0, 250), (18.0, -38.0, 270), (-46.0, -20.0, 160), (-58.0, -30.0, 100), (0.0, -14.0, 230), (-34.0, -20.0, 180)):
        for e in (-0.55, 0.55):
            M = at(x, G["FLOOD_Y"] - 0.05, z, yaw + float(r.uniform(-10, 10))); c = on(M, (e, 0.1, 0)); G["B"]("glow", mf.icosphere(0.44, 0).move(*c), rgb("#fff27a")); disc(c + M[:3, 2] * 0.43, M[:3, 2], 0.10, INK, UP, 6, 0.30, "glow")


def second_coat():
    n0 = tris(); parts = []
    for f in (mouths, roof_face, tube_man, snake, totems, street, station, containers, floors):
        f(); n1 = tris(); parts.append("%s %d" % (f.__name__, n1 - n0)); n0 = n1
    print("second coat:", ", ".join(parts))


def tris():
    return sum(m.nt for ms in G["BIN"].values() for m in ms if hasattr(m, "nt"))


# ================================================================================================= build
def collision():
    from mapforge.mapdata import _box_tris
    return np.concatenate([np.asarray((it.collider or it.mesh).P[(it.collider or it.mesh).I], np.float32) for it in s.items if it.collide] + [_box_tris(b).astype(np.float32) for b in s.boxes])


def clear_of(old):
    """New solids stay 6 m from pads, starts and flight arcs, and out of every flight line."""
    new = np.concatenate([np.asarray((it.collider or it.mesh).P[(it.collider or it.mesh).I], float) for it in s.items[old:] if it.collide] + [np.zeros((0, 3, 3))])
    if not len(new):
        print("no new solids"); return
    P = np.concatenate([new.mean(1), new.reshape(-1, 3)]).astype(np.float32); near = lambda Q: min((float(np.sqrt(((P[i:i + 3000, None] - np.asarray(Q, np.float32)[None]) ** 2).sum(-1).min())), i) for i in range(0, len(P), 3000))[0]          # noqa: E731
    S = os.environ.get("S", ""); print("new collision triangles: %d" % len(new)); L = np.concatenate([p for (p, *_r) in G["flight_lines"]().values()]); print("  nearest flight line %.1f m, nearest start %.1f m, nearest pad %.1f m, nearest loot %.1f m" % (near(L), near([p["position"] for p in s.ffa] + [p["position"] for ps in s.teams.values() for p in ps]), near([m["pos"] for m in G["PADS"]]), near([p["position"] for p in s.caches])))
    arcs = []
    for m in G["PADS"]:
        p, v = np.array(m["pos"], float) + UP, np.array(m["vel"], float)
        for _ in range(400):
            v = v + np.array([0, -9.8, 0]) / 60 - (9.8 / 4900 * np.linalg.norm(v) * v / 60 if v[1] < 0 else 0); p = p + v / 60; arcs.append(p.copy())
            if p[1] < m["pos"][1] - 3:
                break
    print("  nearest pad arc %.1f m" % near(arcs)); c = new.mean(1)
    for name, Q, lim in (("start", [p["position"] for p in s.ffa] + [p["position"] for ps in s.teams.values() for p in ps], 6), ("pad", [m["pos"] for m in G["PADS"]], 6), ("arc", arcs, 6), ("line", L, 5)):
        Q = np.asarray(Q, float); d = np.concatenate([np.sqrt(((c[i:i + 2000, None] - Q[None]) ** 2).sum(-1)).min(1) for i in range(0, len(c), 2000)]); bad = c[d < lim]
        if len(bad):
            print("   near a %s: %d triangles" % (name, len(bad)), sorted({tuple((np.round(v / 6) * 6).astype(int).tolist()) for v in bad})[:12])


def shrink(out):
    """Texture memory: small roughness maps, small normal maps, half the height of the house fronts."""
    from PIL import Image
    man = json.load(open(os.path.join(out, "map.json"))); mb = 0
    for r in man["materials"]:
        for k, size in (("roughnessMap", 128), ("metallicMap", 64), ("occlusionMap", 64), ("normalMap", 256), ("color", 256 if r["name"] in (MAT["ply"].name, MAT["brick"].name) else 4096)):
            f = r.get(k)
            if f:
                p = os.path.join(out, f); im = Image.open(p)
                if im.size[0] > size:
                    im.resize((size, size), Image.LANCZOS).save(p, **({"quality": 92} if p.endswith("jpg") else {}))
        if r["name"] == MAT["facade"].name:
            for k, size in (("color", (1024, 512)), ("emissionMap", (512, 512))):
                p = os.path.join(out, r[k]); im = Image.open(p); im.resize(size, Image.LANCZOS).save(p, **({"quality": 92} if p.endswith("jpg") else {}))
    for f in os.listdir(out):
        if f.endswith((".png", ".jpg")) and f != "preview.jpg":
            mb += float(np.prod(Image.open(os.path.join(out, f)).size)) * 4 * 1.333 / 1048576
    print("  textures %.1f MB" % mb); return mb


def main():
    t0 = time.time(); os.makedirs(G["STAGE"], exist_ok=True)
    if not PLAIN:
        paint_materials(); hook()
    G["set_environment"](); G["assemble"]()
    if not PLAIN:
        n0 = len(s.items); second_coat(); G["flush"]()                                                                     # after settle(), so that no old wall moves for new paint
    T = collision(); print("assembled: %d render triangles, %d boxes, %.1f s" % (sum(it.mesh.nt for it in s.items if it.visible), len(s.boxes), time.time() - t0)); bvh = BVH(T); ok, rep = G["check_lines"](bvh); G["check_markers"](bvh)
    if not PLAIN:
        clear_of(n0)
    if DRY:
        G["tidy"](); return
    G["tidy"](); G["bake_light"](); G["lean_colliders"](); sky = os.path.join(G["STAGE"], G["SKY_FILE"]); G["paint_sky"](sky)
    if not PLAIN:
        art.sky(sky, sky)
    keep = s.validate; s.validate = lambda: ([], []); out = s.build(G["OUT"], cell=-1); s.validate = keep; shutil.copyfile(sky, os.path.join(out, G["SKY_FILE"])); G["grid_bounds"](out); G["trim_textures"](out)
    gp = os.path.join(out, "gameplay.json"); play = json.load(open(gp)); play["boostDensity"] = G["BOOST_DENSITY"]; json.dump(play, open(gp, "w"), indent=1)
    import forge_install
    if not PLAIN:
        shrink(out)
    errors, warns = forge_install.validate(out); [print("  validate:", w) for w in errors + [w for w in warns if "exceeds boundsMin" not in w]]; st = s.stats; print("  %d triangles, %d chunks, %d materials, geometry %.1f MB; %.1f s" % (st["renderTriangles"], st["renderChunks"], st["materials"], os.path.getsize(os.path.join(out, "geometry.bytes")) / 1048576, time.time() - t0))
    print("only added:", ck.only_added(BACKUP, out))
    if "--look" in ARGV:
        shots = json.load(open(os.path.join(ck.LANE, SLUG, "look.json"))); only = [a[8:].split(",") for a in ARGV if a.startswith("--shots=")]; shots = [q for q in shots if not only or q["name"] in only[0]]; G["PREVIEWS"] = os.path.join(ck.LANE, SLUG, "proof", "look"); draw(shots)
    print("done %.1f s" % (time.time() - t0))


def draw(shots):
    """Pictures with the builder's own renderer, one process after the other to stay under the memory cap."""
    import subprocess
    os.makedirs(G["PREVIEWS"], exist_ok=True); json.dump(dict(shots=shots, scale=0.5), open(os.path.join(G["STAGE"], "shots.json"), "w")); env = dict(os.environ, OMP_NUM_THREADS="6"); subprocess.call([sys.executable, os.path.abspath(__file__), "--draw"], env=env)


if __name__ == "__main__":
    if "--draw" in ARGV:
        from PIL import Image
        todo = json.load(open(os.path.join(G["STAGE"], "shots.json"))); lk = G["Look"](G["OUT"]); d = os.path.join(ck.LANE, SLUG, "proof", "look"); os.makedirs(d, exist_ok=True)
        for sh in todo["shots"]:
            Image.fromarray((lk.render(sh, 960, 540, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(d, sh["name"] + ".png"))
    else:
        main()
