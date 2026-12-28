#!/usr/bin/env python3
"""SCREAMLINE's second coat. Runs build_screamline.py as it stands (rides, routes, loot and every collider stay), prints it on new paper in four
inks (coat_screamline_print.py: violet night, vermilion, gold, cream; teal for the water rides) and adds:

  the sea      THE NIGHT MARE (coat_screamline_mare.py): the carousel horse that got away, far outside the fence, in front of the sunset
  the rides    an eye on the big wheel, a mouth for a gate, faces on the big top, the balloons and the blimp (coat_screamline_faces.py)
  the ground   a wave promenade; sunbursts round the rides, bunting along the boulevard, big arrows and targets, cut out of the terrain's own triangles, so the
               paint follows every bump and costs no texture; torn fairground pictures under the feet of whoever starts; pools that hold the sunset
  the walls    a picture on every stall back, container and gate pier

Nothing solid is added. coatkit.only_added proves the old map is all there.
  coat_screamline.py [--no-ao] [--install]"""
import json
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image

import coatkit as ck
import coat_screamline_art as art
import coat_screamline_faces as faces
import coat_screamline_mare as mare
import coat_screamline_print as prn
from coatkit import mf, rgb, unit
from coat_screamline_art import ARROW, AWNING, CORN, CREAM, DUCK, GALLERY, HORSE, INK, MOON, MUS, OX, PINK, PLUM, RED, RIDE, SEA, SIZE, SKY, SPILL, SPLAT, TEAL, TONGUE
from mapforge.raycast import BVH

SLUG = "screamline"; UP = np.array([0, 1.0, 0]); AO = "--no-ao" not in sys.argv
OUT = os.path.join(ck.HERE, "build", SLUG); BACKUP = os.path.join(ck.LANE, SLUG, "backup", "forge-screamline.20261222_2040")
SLIM = ("tx_sand_", "tx_rock_", "tx_painted_metal_", "tx_corrugated_", "tx_water_")
LOW, HIGH = 0.014, 0.026                                             # flat paint, pictures: both under the dark plate of the game's boost panels (0.035) and the old road lines (0.045)


# the same builder, other paint pots: (what stands there, what goes in its place)
REINK = [("BONE = (0.78, 0.72, 0.61)", "BONE = (1.0, 0.90, 0.71)"), ("OXBLOOD = (0.50, 0.11, 0.14)", "OXBLOOD = (0.86, 0.14, 0.10)"), ("SEAGREEN = (0.22, 0.44, 0.41)", "SEAGREEN = (0.05, 0.49, 0.47)"), ("REDLEAD = (0.64, 0.25, 0.16)", "REDLEAD = (0.94, 0.26, 0.10)"),
         ("MUSTARD = (0.70, 0.52, 0.17)", "MUSTARD = (1.0, 0.66, 0.12)"), ("INK = (0.16, 0.14, 0.18)", "INK = (0.135, 0.075, 0.26)"), ("HOTPINK = (0.92, 0.20, 0.52)", "HOTPINK = (1.0, 0.27, 0.46)"), ("\nTEAL = (0.17, 0.36, 0.43)", "\nTEAL = (0.05, 0.41, 0.47)"),
         ("RUST = (0.46, 0.27, 0.18)", "RUST = (0.80, 0.30, 0.12)"), ("SOOT = (0.24, 0.21, 0.23)", "SOOT = (0.17, 0.10, 0.25)"), ("def grime(mesh, amt=1.0):", "def grime(mesh, amt=0.45):"), ("np.array([1.0, 0.92, 0.82])", "np.array([0.90, 0.82, 1.0])"),
         ("SUN_AZ, SUN_EL = 263.0, 24.0", "SUN_AZ, SUN_EL = 263.0, 17.0"), ("FOG = (0.70, 0.50, 0.47)", "FOG = (0.64, 0.36, 0.48)"), ('color="#ffc27c", intensity=1.25', 'color="#ffb26a", intensity=1.95'),
         ('sky="#9a94b8", equator="#8c7786", ground="#4a3a40", intensity=1.18', 'sky="#a78fe4", equator="#c284ac", ground="#5c3458", intensity=1.20'), ("zenith=(0.10, 0.12, 0.30), horizon=FOG, nadir=(0.20, 0.17, 0.26)", "zenith=(0.12, 0.07, 0.28), horizon=FOG, nadir=(0.20, 0.10, 0.30)"),
         ("want, MUSTARD)", "want, (0.78, 0.13, 0.20))"), ("polys.append((pts, OXBLOOD if k % 2 == 0 else BONE))", "polys.append((pts, np.array(INK) * (2.5 if k % 2 == 0 else 1.25)))"), ("np.float32([1.30, 1.16, 1.14])", "np.float32([1.24, 1.14, 1.10])"), ("np.array([0.35, 0.62, 0.60])[None]", "np.array([0.05, 0.50, 0.48])[None]"),
         ("    return s.add(mesh, mat, collide=collide, **kw)", "    it = s.add(mesh, mat, collide=collide, **kw)\n    if it is not None:\n        ORIGIN[id(it)] = sys._getframe(1).f_code.co_name\n    return it"),
         ("mf.icosphere(2.5, 2)", "mf.icosphere(2.5, 1)"), ("mf.icosphere(0.2, 2)", "mf.icosphere(0.2, 0)"), ("mf.icosphere(0.34, 1)", "mf.icosphere(0.34, 0)"), ("mf.icosphere(0.36, 1)", "mf.icosphere(0.36, 0)"), ("mf.icosphere(0.9, 1)", "mf.icosphere(0.9, 0)"), ("mf.icosphere(1.2, 1)", "mf.icosphere(1.2, 0)"), ("mf.icosphere(0.7, 1)", "mf.icosphere(0.7, 0)")]
EVERY = [("(0.70, 0.17, 0.22)", "(0.88, 0.13, 0.09)", 3), ("np.array([0.70, 0.17, 0.22])", "np.array([0.88, 0.13, 0.09])", 1), ("mf.icosphere(0.5, 1)", "mf.icosphere(0.5, 0)", 2), ("mf.icosphere(0.8, 1)", "mf.icosphere(0.8, 0)", 2)]


def base():
    """build_screamline.py untouched, except that it tells where it put the stalls and the containers."""
    p = os.path.join(ck.HERE, "build_screamline.py"); src = open(p).read()

    def sub(old, new):
        nonlocal src
        if src.count(old) != 1:
            raise SystemExit("build_screamline.py changed: %d x %r" % (src.count(old), old[:70]))
        src = src.replace(old, new)
    sub("    if r3.random() < 0.6:                                        # sprayed back wall", "    STALLS.append((Mx, wrecked))\n    if r3.random() < 0.6:                                        # sprayed back wall")
    sub('    Mx = translate(x, y, z) @ rot_y(yaw)\n    for sg in (-1, 1):\n        if r6.random() < p:', '    Mx = translate(x, y, z) @ rot_y(yaw)\n    SIDES.append((Mx, half_w, length, hgt))\n    for sg in (-1, 1):\n        if r6.random() < p:')
    for old, new in REINK:
        sub(old, new)
    for old, new, n in EVERY:
        if src.count(old) != n:
            raise SystemExit("build_screamline.py changed: %d x %r" % (src.count(old), old))
        src = src.replace(old, new)
    g = {"__name__": "screamline_base", "__file__": p, "STALLS": [], "SIDES": [], "ORIGIN": {}}; exec(compile(src, p, "exec"), g); return g


G = base(); prn.register(G); faces.register(G); s = G["s"]; MZ = G["MID_Z"]; GX = G["GATE_X"]


# ================================================================================================= four inks
ORIGIN = G["ORIGIN"]; KEPT = list(s.items)      # ORIGIN goes by id: nothing that has one may be freed
NIGHT, VIO, PLANK, GOLDEN, BRICK, WATER = "#3a2470", "#6242a4", "#8a62b8", "#ffb040", "#c43a24", "#138480"


def made(origin, mat):
    """What build_screamline.py's builder put there in this material, in its order."""
    return [it for it in s.items if it.visible and ORIGIN.get(id(it)) == origin and s.mats[it.mat] is mat]


def ink(it, color, was=0.80):
    it.mesh.C[:, :3] = np.float32(np.clip(it.mesh.C[:, :3] * rgb(color) / np.asarray(was, float), 0, 2))


def kerbs(it, path, sides, tops, deck, a, b, loop=None, tag=None):
    """A sky road has to be read against an orange sky, a violet sky and the dark ground: cream edges, blocks of color along the outside, ink below."""
    m = it.mesh; rows = len(path); col = m.I.min(1) // (2 * rows); seg = (m.I.min(1) % (2 * rows)) // 2; keep = ~np.isin(col, deck)
    I = m.I[keep]; col, seg = col[keep], seg[keep]; P, N, UV, C = (np.asarray(v)[I].reshape(-1, np.asarray(v).shape[1]) for v in (m.P, m.N, m.UV, m.C)); own = np.where((np.zeros(len(path)) if tag is None else tag)[np.minimum(seg, len(path) - 1)][:, None] > 0, rgb(loop or a), rgb(a)); K = np.where((seg // 2 % 2 == 0)[:, None], own, rgb(b)); K = np.where(np.isin(col, tops)[:, None], rgb(prn.CREAM), K); K = np.where((~np.isin(col, sides) & ~np.isin(col, tops))[:, None], rgb(NIGHT), K)
    K = np.repeat(K, 3, 0); _, first, back = np.unique(np.round(np.concatenate([P, N, UV, K, C[:, 3:4]], 1), 4), axis=0, return_index=True, return_inverse=True)      # corners that agree in everything are one corner
    it.mesh = mf.Mesh(P[first], back.reshape(-1, 3), N[first], UV[first]); it.mesh.C[:, :3] = np.float32(K[first]); it.mesh.C[:, 3] = C[first, 3]


def repaint():
    t, st = G["timber"], G["steel"]; TR = G["TR"]; path = np.vstack([TR["P"], TR["P"][:1]])
    # the two sky roads: vermilion blocks on the coaster, teal ones on the Whip, a lit plank way on both
    kerbs(made("build_track", st)[0], path, (3, 9), (4, 5, 7, 8), (6,), prn.VERM, prn.CREAM, prn.PINK, np.concatenate([TR["tag"], TR["tag"][:1]]))
    for it, w in zip(made("whip_piece", st)[::3], (G["WHIP_PW"], G["WHIP_PE"])):
        kerbs(it, w, (1, 7), (2, 3, 5, 6), (4,), "#17a39c", prn.CREAM)
    for o, was in (("build_track", 0.75), ("whip_piece", 0.92), ("rope_bridge", 0.80)):
        for it in made(o, t):
            ink(it, GOLDEN, was)
    # wood: night violet for what only carries, plum for what one walks on
    for o, inks in dict(add_terrain=((NIGHT, 0.40), (NIGHT, 0.36), (NIGHT, 0.36)), build_climb=((VIO, 0.88), (VIO, 0.86), None, (GOLDEN, 1.0), (PLANK, 0.90)), build_wheel=((PLANK, 0.92), (NIGHT, 0.62), (PLANK, 0.92)), build_tent=((GOLDEN, 0.86), (WATER, 0.80)),
                        build_maw=((GOLDEN, 0.95),), humpback=((PLANK, 0.70),) * 4, build_balloons=((GOLDEN, 0.95),) * 9, build_scatter=((NIGHT, 0.46),), build_stage=((PLANK, 0.92), (NIGHT, 0.66), (BRICK, 0.92)), build_wall_of_death=((BRICK, 0.66), (PLANK, 0.82), (NIGHT, 0.62), (GOLDEN, 1.0), (NIGHT, 0.80)), flush_towers=((PLANK, 0.80),)).items():
        got = made(o, t)
        if len(got) != len(inks):
            raise SystemExit("%s: %d pieces of wood, %d inks" % (o, len(got), len(inks)))
        for it, q in zip(got, inks):
            if q:
                ink(it, *q)
    for it in made("humpback", t):                                       # plum to walk on, red parapets
        side = it.mesh.N[:, 1] < 0.8; it.mesh.C[side, :3] *= np.float32(rgb(prn.VERM) / rgb(PLANK))
    r = np.random.default_rng(8); it = made("build_cover", t)[0]; n = len(it.mesh.P) // 24; pots = np.array([rgb(c) for c in ("#e39a2c", "#c8341f", "#138480", "#7a55b4")]); it.mesh.C[:, :3] *= np.float32(np.repeat(pots[r.integers(0, 4, n)], 24, 0) / 0.80)
    # iron: the coaster's legs step back, the wheel stands on red ones
    for it in made("build_track_supports", st):
        ink(it, VIO, G["BONE"])
    for k in (1, 4):
        ink(made("whip_piece", st)[k], VIO, np.array(G["RUST"]) * 1.25)
    for o, k in (("build_markings", 0.70), ("build_crossroads", 0.76)):      # old road lines: still the brightest thing on the ground, no longer the brightest thing in sight
        for it in made(o, st):
            it.mesh.C[:, :3] *= np.float32(k)
    L = np.array(s.env.sun_dir())
    for it in made("build_tent", G["canvas"]) + made("build_midway", G["canvas"]):      # what turns its back on the sun is printed in lilac, not in gray
        N = it.mesh.N.astype(float); k = np.clip(0.5 - 1.2 * (N @ L), 0, 1)[:, None]; it.mesh.C[:, :3] = np.float32(np.clip(it.mesh.C[:, :3] * (1 + k * np.array([0.34, 0.16, 0.52])), 0, 1.9))
    ink(made("build_wheel", st)[4], prn.VERM, G["BONE"]); ink(made("flush_towers", st)[0], VIO, np.array(G["BONE"]) * 0.92)
    for it in s.items:
        if it.visible and s.mats[it.mat] is G["checker"] and ORIGIN.get(id(it)) != "build_markings":
            it.mesh.C[:, :3] *= np.float32((0.84, 0.74, 0.86))
    s.items = [it for it in s.items if not (it.visible and s.mats[it.mat] is G["spray"])]      # the old spray marks; the faces use their material
    tone = lambda m, c, e=None: (setattr(m, "tint", tuple(rgb(c)) + (1.0,)) if e is None else (m.params.update(color=c), setattr(m, "emission", tuple(rgb(c)) + (1.0,)), setattr(m, "energy", e)))  # noqa: E731
    tone(G["dark_m"], "#1d1036"); tone(G["amber"], "#ffb23a", 1.55); tone(G["ghost"], "#2ff0ae", 1.15); G["sand_m"].params.update(color="#b56c80", dark="#7c4076"); G["water_m"].params.update(color="#54307e", deep="#2e1656"); G["scrap"].params.update(color="#f2e8d8", rust=0.22)


repaint()


# ================================================================================================= paint cut out of the ground
class Ground(object):
    """Every triangle one can stand on. cut() returns the part of it inside a convex outline, lifted a finger."""
    flat = 0.008

    def __init__(self):
        T, C, K = [], [], []
        for it in s.items:
            if it.visible and s.mats[it.mat] in (G["ground_m"], G["timber"], G["checker"], G["conc"]) and not it.two_sided:
                m = it.mesh; f = m.face_normals()[:, 1] > 0.80; T.append(m.P[m.I[f]].astype(float)); C.append(np.asarray(m.C[m.I[f]], float)); K.append(np.full(int(f.sum()), s.mats[it.mat] is G["ground_m"]))
        self.T, self.C, self.soil = np.concatenate(T), np.concatenate(C), np.concatenate(K); self.lo, self.hi = self.T.min(1), self.T.max(1)

    def cut(self, poly, y0, lift, reach=0.9, soil=None):
        """poly: convex, (k, 2) in x, z. Returns triangles, their vertex colors."""
        q = np.asarray(poly, float); area = 0.5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]); q = q if area > 0 else q[::-1]; a, z = q.min(0), q.max(0)
        hit = np.flatnonzero((self.hi[:, 0] > a[0]) & (self.lo[:, 0] < z[0]) & (self.hi[:, 2] > a[1]) & (self.lo[:, 2] < z[1]) & (self.hi[:, 1] > y0 - reach) & (self.lo[:, 1] < y0 + reach) & (True if soil is None else self.soil == soil)); out, col = [], []
        for t in hit:
            V = [np.concatenate([p, c]) for p, c in zip(self.T[t], self.C[t])]
            for i in range(len(q)):
                p, d = q[i], q[(i + 1) % len(q)] - q[i]; W = []; h = [d[0] * (v[2] - p[1]) - d[1] * (v[0] - p[0]) for v in V]
                for j in range(len(V)):
                    k = (j + 1) % len(V)
                    if h[j] >= 0:
                        W.append(V[j])
                    if (h[j] >= 0) != (h[k] >= 0):
                        W.append(V[j] + (V[k] - V[j]) * (h[j] / (h[j] - h[k])))
                V = W
                if len(V) < 3:
                    break
            for j in range(1, len(V) - 1):
                r = np.array([V[0], V[j], V[j + 1]]); n = np.cross(r[1, :3] - r[0, :3], r[2, :3] - r[0, :3])
                if np.linalg.norm(n) > 2e-3:
                    r = r if n[1] > 0 else r[::-1]; out.append(r[:, :3] + UP * lift); col.append(r[:, 3:6])
        out, col = np.array(out).reshape(-1, 3, 3), np.array(col).reshape(-1, 3, 3)
        if len(out) > len(q) - 2:                                        # flat within 8 mm and nothing missing: the plain outline does it
            P, K = out.reshape(-1, 3), col.reshape(-1, 3); A = np.stack([P[:, 0] - q[0, 0], P[:, 2] - q[0, 1], np.ones(len(P))], 1); f = np.linalg.lstsq(A, P[:, 1], rcond=None)[0]; full = np.linalg.norm(np.cross(out[:, 1] - out[:, 0], out[:, 2] - out[:, 0]), axis=1).sum() / 2
            if np.abs(A @ f - P[:, 1]).max() < self.flat and full > 0.985 * abs(area) and full < 1.03 * abs(area) * math.sqrt(1 + f[0] ** 2 + f[1] ** 2):
                B = np.stack([q[:, 0] - q[0, 0], q[:, 1] - q[0, 1], np.ones(len(q))], 1); V = np.stack([q[:, 0], B @ f, q[:, 1]], 1); W = np.clip(B @ np.linalg.lstsq(A, K, rcond=None)[0], K.min(0), K.max(0)); I = np.array([[0, j + 1, j] for j in range(1, len(q) - 1)]); r = V[I]; I = I if np.cross(r[0, 1] - r[0, 0], r[0, 2] - r[0, 0])[1] > 0 else I[:, ::-1]; out, col = V[I], W[I]
        return out, col


ground = Ground(); PARTS = {"soil": [], "poster": [], "pool": [], "ink": [], "face": []}


def lay(key, T, C, tint, uv=None):
    if not len(T):
        return 0
    n = len(T); P = T.reshape(-1, 3); N = np.repeat([unit(v) for v in np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])], 3, 0); m = mf.Mesh(P, np.arange(3 * n).reshape(-1, 3), N, P[:, [0, 2]] if uv is None else uv); m.C[:, :3] = np.float32(np.clip(C.reshape(-1, 3) * np.asarray(tint, float), 0, 4)); PARTS[key].append(m); return n


# street paint: darker and calmer than anybody who stands on it
OXD, REDD, MUSD, TEALD, CREAMD, PLUMD = "#651522", "#8c1f1e", "#a35a1c", "#0d4a52", "#9a7270", "#1f0f3c"


def paint(poly, ink, k=1.0, y0=None, lift=LOW, soil=True):
    """Old street paint."""
    q = np.asarray(poly, float); y0 = G["ground_y"](*q.mean(0)) if y0 is None else y0; T, C = ground.cut(q, y0, lift, soil=soil); C = C.mean(-1, keepdims=True); C = 0.45 + 0.55 * C / max(float(C.max()), 0.05) if len(C) else C; return lay("soil", T, np.repeat(C, 3, -1), rgb(ink) * k)


def turn(c, yaw, pts):
    a = math.radians(yaw); r, f = np.array([math.cos(a), -math.sin(a)]), np.array([math.sin(a), math.cos(a)]); return [np.asarray(c, float) + r * u + f * v for u, v in pts]


def ring(c, r0, r1, n, inks, y0=None, turn_=0.0, skip=None):
    """Rays or a ring of n fields."""
    for k in range(n):
        ink = inks[k % len(inks)]; a, z = 2 * math.pi * (k + turn_) / n, 2 * math.pi * (k + 1 + turn_) / n; m = (a + z) / 2; e = np.array([math.sin(m), math.cos(m)])
        if ink is not None and not (skip and skip(np.asarray(c, float) + e * (r0 + r1) / 2)):
            paint([(c[0] + r * math.sin(t), c[1] + r * math.cos(t)) for r, t in ((r0, a), (r1, a), (r1, z), (r0, z))], ink, y0=y0)


def picture(c, yaw, w, h, cell, y0, tint=1.0, flip=False, lift=HIGH, crop=(0, 0, 1, 1)):
    """A picture on whatever lies there; its top points along yaw."""
    a = math.radians(yaw); r, f = np.array([math.cos(a), -math.sin(a)]), np.array([math.sin(a), math.cos(a)]); T, C = ground.cut(turn(c, yaw, ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))), y0, lift)
    if not len(T):
        return 0
    d = T.reshape(-1, 3)[:, [0, 2]] - np.asarray(c, float); return lay("poster", T, 0.55 + 0.45 * C / max(float(C.mean()), 0.05), tint, atlas_uv(cell, d @ r / w + 0.5, d @ f / h + 0.5, flip, crop))


def atlas_uv(cell, u, v, flip=False, crop=(0, 0, 1, 1), inset=0.004):
    _, x, y, w, h = art.CELLS[cell]; u = 1 - np.asarray(u) if flip else np.asarray(u, float); u, v = crop[0] + u * (crop[2] - crop[0]), crop[1] + np.asarray(v, float) * (crop[3] - crop[1]); u, v = inset + np.clip(u, 0, 1) * (1 - 2 * inset), inset + np.clip(v, 0, 1) * (1 - 2 * inset); return np.stack([(x + u * w) / SIZE, 1 - (y + (1 - v) * h) / SIZE], -1)


def poster(c, n, w, h, cell, tint=1.0, flip=False, crop=(0, 0, 1, 1), up=UP):
    """A picture on a wall."""
    M = ck.frame(c, n, up); u, v = np.array([0, 1, 1, 0.0]), np.array([0, 0, 1, 1.0]); V = M[:3, 3] - ((u - 0.5) * w)[:, None] * M[:3, 0] + ((v - 0.5) * h)[:, None] * M[:3, 1]; I = np.array([[0, 1, 2], [0, 2, 3]]); I = I if np.cross(V[1] - V[0], V[2] - V[0]) @ M[:3, 2] > 0 else I[:, ::-1]; m = mf.Mesh(V, I, np.tile(M[:3, 2], (4, 1)), atlas_uv(cell, u, v, flip, crop)); m.C[:, :3] = tint; PARTS["poster"].append(m)


# ================================================================================================= the ground
def road(p, r=0.0):
    """On the old marked routes: the boulevard's chevrons, the start line, the bone dashes of the Tent Run, the ring under the crossroads."""
    x, z = p; return (abs(z - MZ) < 8.4 + r and -112 < x < 232) or (abs(x + 9.0) < 1.6 + r and (-118 < z < -15 or 134 < z < 176)) or (abs(x - GX) < 3.4 + r and abs(z - MZ) < 14) or 17.9 - r < math.hypot(x + 10.0, z - MZ) < 21.7 + r


def fields():
    T0 = lambda: sum(m.nt for m in PARTS["soil"]); log = []  # noqa: E731
    # the forecourt: whoever comes in stands in a sunburst that starts at the gate
    N = 28
    for k in range(N):
        a, z = math.radians(180.0 * k / N), math.radians(180.0 * (k + 1) / N); ink = (REDD, None, MUSD, None)[k % 4]
        if ink:
            for r0, r1 in ((2.2, 30.0),):
                q = np.array([(GX + 3.4 + r * math.sin(t), MZ + r * math.cos(t)) for r, t in ((r0, a), (r1, a), (r1, z), (r0, z))]); q[:, 0] = np.clip(q[:, 0], GX + 3.4, 233.0); q[:, 1] = np.clip(q[:, 1], -32.0, 52.0); paint(q, ink, y0=0.0)
    log.append(("forecourt", T0()))
    for e in (-1, 1):                                                    # bunting painted along both sides of the boulevard
        for k, x in enumerate(np.arange(-108.0, 198.0, 5.1)):
            if not 88 < x < 124:
                paint([(x - 2.35, MZ + e * 14.6), (x + 2.35, MZ + e * 14.6), (x, MZ + e * 9.6)], (REDD, CREAMD, TEALD, MUSD)[k % 4], y0=0.0)
    log.append(("bunting", T0()))
    ring((24.0, -34.0), 9.9, 17.0, 24, (CREAMD, OXD), y0=0.0, skip=road); ring((62.0, 56.0), 5.4, 15.5, 20, (TEALD, CREAMD), y0=0.0, skip=road); ring((-105.0, 160.0), 7.6, 15.0, 18, (MUSD, None, REDD, None), skip=road)
    ring((G["TENT_C"][0], G["TENT_C"][1]), 45.4, 50.5, 44, (REDD, CREAMD), y0=0.0, skip=lambda p: road(p, 1.0)); w = G["WOD_C"]; ring((w[0], w[1]), 17.6, 22.0, 30, (PLUMD, MUSD), skip=road)
    ring((-10.0, MZ), 22.0, 28.4, 44, (MUSD, None, REDD, None), y0=0.0, skip=lambda p: abs(p[1] - MZ) < 17 or road(p, 1.0))      # sparks round the crossroads ring
    log.append(("rides", T0())); return log


FULL = ((24, -34, 17.6), (62, 56, 16.2), (-105, 160, 15.6), (-10, 88, 51.2), (92, -152, 22.6), (-10, 10, 28.6))      # painted already


def painted(p):
    return any(math.hypot(p[0] - x, p[1] - z) < r for x, z, r in FULL) or (abs(p[1] - MZ) < 15.4 and -112 < p[0] < 200)


def spots():
    out = [(np.asarray(p["position"], float), float(p["yaw"])) for p in s.ffa] + [(np.array([228.0, 0.06, MZ]), 270.0)]
    return out


def clear(c, w, h, yaw, blocks, extra=0.4):
    a = math.radians(yaw); r, f = np.array([math.cos(a), -math.sin(a)]), np.array([math.sin(a), math.cos(a)]); q = blocks[:, [0, 2]] - np.asarray(c); return not ((np.abs(q @ r) < w / 2 + extra) & (np.abs(q @ f) < h / 2 + extra)).any()


def fits(c, w, h, yaw, y0, step=0.55):
    """Calm, unbroken floor under the whole picture."""
    pts = np.array(turn(c, yaw, [(u * w / 2, v * h / 2) for u in np.linspace(-0.98, 0.98, 7) for v in np.linspace(-0.98, 0.98, 5)])); o = np.stack([pts[:, 0], np.full(len(pts), y0 + 1.0), pts[:, 1]], 1); t, tri, _, _ = SEEN.intersect(o, np.tile([0, -1.0, 0], (len(o), 1)), 8.0)
    if (tri < 0).any() or (np.abs(SEEN.fn[tri][:, 1]) < 0.86).any():
        return False
    y = y0 + 1.0 - t; return np.ptp(y) < 1.1 and np.abs(y - y0).max() < 0.9


PAIRS = (RIDE, (MOON, HORSE), TONGUE, (CORN, DUCK), ARROW, (DUCK, MOON), TONGUE)      # every third start is a view of the ranking: seven sorts, so that they all differ
RAYS = ((TEALD, PLUMD), (REDD, PLUMD), (MUSD, OXD), (TEALD, MUSD), (PLUMD, REDD), (OXD, PLUMD), (MUSD, TEALD))


def on_road(c, yaw, w, h):
    return any(road(q) for q in turn(c, yaw, [(u * w / 2, v * h / 2) for u in np.linspace(-1, 1, 9) for v in np.linspace(-1, 1, 7)]))


def rays(c, i, y0, r0=2.4):
    """A burst of old paint round a picture, long and short."""
    n = 14; a_, b_ = RAYS[i % 7]
    for k in range(0, n, 2):
        r1 = (13.5, 9.6, 11.8)[k // 2 % 3]; a, z = 2 * math.pi * (k + 0.12) / n, 2 * math.pi * (k + 0.88) / n; q = [(c[0] + r * math.sin(t_) * 1.12, c[1] + r * math.cos(t_)) for r, t_ in ((r0, a), (r1, a), (r1, z), (r0, z))]
        if not any(road(e, 0.5) or painted(e) for u in (0.3, 0.5, 0.7, 0.85, 1.0) for e in (np.asarray(q[0]) * (1 - u) + np.asarray(q[1]) * u, np.asarray(q[3]) * (1 - u) + np.asarray(q[2]) * u)):
            paint(q, a_ if k % 4 else b_, y0=y0)


def starts():
    """Under the feet of everybody who starts: the biggest picture that fits, a step to the side if a road line or a pad is in the way."""
    marks = np.concatenate([np.asarray(p["position"], float) + np.array([(x, 0, z) for x in np.linspace(-2.2, 2.2, 5) for z in np.linspace(-2.2, 2.2, 5)]) for p in s.pads + s.stations]); taken = []; n = 0; left = []
    for c, yaw, cell in (((209.4, -6.2), 270.0, RIDE), ((209.4, 26.4), 270.0, TONGUE)):      # two mats before the gate piers
        n += picture(np.array(c), yaw, 9.8, 4.9, cell, 0.0); taken.append(np.array(c))
    c = np.array([103.0, MZ]); n += picture(c, 270.0, 12.0, 6.0, TONGUE, 2.65); taken.append(c)        # the arched bridge
    teams = [(np.array([x, 14.56, 187.2]), 180.0) for x in (-27.0, -11.0, 5.0)] + [(np.array([0.0, 8.06, -145.0]), 0.0)]
    for i, (p, yaw) in enumerate(spots() + teams):
        f = np.array([math.sin(math.radians(yaw)), math.cos(math.radians(yaw))]); r = np.array([f[1], -f[0]]); y0 = p[1] - 0.06; done = any(np.hypot(*(p[[0, 2]] + f * 5.5 - q)) < 6.5 for q in taken); own = PAIRS[i % 7]; duo = isinstance(own, tuple); alone = own[0] if duo else (MOON, HORSE, CORN, DUCK)[i % 4]
        for w, h, sort, dist in ((12.4, 6.2, own, (5.4, 6.4)), (9.6, 4.8, own, (4.8, 5.8)), (9.6, 4.8, own, (9.4, 10.0)), (6.4, 6.4, alone, (5.2, 6.4)), (4.8, 4.8, alone, (4.2, 5.4)), (6.8, 3.4, RIDE if not duo else TONGUE, (3.4, 2.6)), (3.4, 3.4, alone, (3.4, 2.7))):
            for side in (0.0, -2.2, 2.2, -4.4, 4.4, -6.6, 6.6):
                for d in dist:
                    c = p[[0, 2]] + f * d + r * side
                    if done or any(np.hypot(*(c - q)) < 0.55 * w + 4.6 for q in taken) or not clear(c, w, h, yaw, marks) or on_road(c, yaw, w, h) or not fits(c, w, h, yaw, y0):
                        continue
                    if p[1] < 2.5 and p[0] < 205:
                        rays(c, i, y0)
                    for e, cell in (((0.0, sort),) if not isinstance(sort, tuple) else ((-0.255, sort[0]), (0.255, sort[1]))):
                        n += picture(c + r * e * w, yaw, w if e == 0 else w * 0.49, h, cell, y0, flip=i % 7 == 6)
                    taken.append(c); done = True
        if not done:
            left.append(np.round(p).astype(int).tolist())
    print("  painted starts: %d, %d triangles; nothing fits at %s" % (len(taken), n, left)); return taken, marks


def litter(taken, marks):
    """What people dropped: popcorn, tickets, paint pots, posters trodden flat, on the ways between the rides; targets and arrows where it is empty."""
    r = np.random.default_rng(17); n = 0; got = list(taken); kinds = {}; pads = [ck.arc(p) for p in s.pads]
    plan = [(8.4, 8.4, SPLAT, 1.0), (7.0, 7.0, SPILL, 1.0), (11.5, 11.5, DUCK, 1.0), (13.0, 6.5, ARROW, 1.0), (7.0, 7.0, CORN, 1.0), (8.4, 8.4, SPLAT, 1.0), (11.0, 5.5, RIDE, 1.0), (7.0, 7.0, SPILL, 1.0), (7.2, 7.2, MOON, 1.0), (10.0, 5.0, TONGUE, 1.0), (7.0, 7.0, HORSE, 1.0)]; j = 0; eyes = [(p[[0, 2]], np.array([math.sin(math.radians(y)), math.cos(math.radians(y))])) for p, y in spots() if p[1] < 5]
    for _ in range(5200):
        if len(got) - len(taken) >= 24:
            break
        if r.random() < 0.55:                                            # in view of a start
            e, f = eyes[int(r.integers(len(eyes)))]; a = math.atan2(f[0], f[1]) + r.uniform(-0.75, 0.75); c = e + np.array([math.sin(a), math.cos(a)]) * r.uniform(11, 32)
        else:
            c = r.uniform((-160, -210), (196, 200))
        w, h, cell, tint = plan[j % len(plan)]
        if not G["in_park"](c[0], c[1]) or any(np.hypot(*(c - q)) < 18.0 for q in got):
            continue
        near = min(eyes, key=lambda q: np.hypot(*(q[0] - c)) + (60 if (c - q[0]) @ q[1] < 0 else 0)); yaw = math.degrees(math.atan2(*near[1])) + (r.uniform(-30, 30) if cell in (SPLAT, SPILL, DUCK) else r.uniform(-14, 14)); y0 = G["ground_y"](*c)
        if abs(y0) > 2.5 or not clear(c, w, h, yaw, marks) or on_road(c, yaw, w, h) or not fits(c, w, h, yaw, y0):
            continue
        n += picture(c, yaw, w, h, cell, y0, tint); got.append(c); kinds[cell] = kinds.get(cell, 0) + 1; j += 1
    print("  dropped and trodden: %d places, %d triangles" % (len(got) - len(taken), n)); return got


def pools(got, marks):
    """Tide pools and puddles. They lie low and flat, so from eye level they are pieces of the sunset."""
    r = np.random.default_rng(29); n = 0; put = []; eyes = [(p[[0, 2]], y) for p, y in spots() if p[1] < 5]
    for _ in range(6000):
        if len(put) >= 21:
            break
        e, y = eyes[len(put) % len(eyes)] if r.random() < 0.8 else (r.uniform((-160, -200), (190, 190)), 0.0); a = math.radians(y) + r.uniform(-0.8, 0.8); c = e + np.array([math.sin(a), math.cos(a)]) * r.uniform(8.5, 24); R = r.uniform(1.6, 3.4)
        if not G["in_park"](*c) or any(np.hypot(*(c - q)) < 5.2 + R for q in got) or any(np.hypot(*(c - q)) < 9 for q in put) or road(c, R * 0.6) or painted(c) or not clear(c, 2 * R, 2 * R, 0, marks):
            continue
        k = 18; t = 2 * math.pi * np.arange(k) / k; b1, b2, b3 = r.uniform(0, 6.28, 3); q = c + np.stack([np.cos(t) * 1.35, np.sin(t) * 0.85], 1) * R * (1 + 0.13 * np.sin(2 * t + b1) + 0.10 * np.sin(3 * t + b2) + 0.05 * np.sin(5 * t + b3))[:, None] @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); y = np.array([G["ground_y"](*v) for v in np.concatenate([q, [c]])])
        if np.ptp(y) > 0.10 or abs(y.mean()) > 2.5 or not fits(c, 2.4 * R, 2.0 * R, math.degrees(a), float(y.mean())):
            continue
        top = float(y.max()) + 0.012 if np.ptp(y) < 0.03 else float(np.median(y)) + 0.020; V = np.concatenate([[[c[0], top, c[1]]], np.stack([q[:, 0], np.full(k, top), q[:, 1]], 1)]); I = np.array([[0, 1 + (i + 1) % k, 1 + i] for i in range(k)]); I = I if np.cross(V[I[0][1]] - V[0], V[I[0][2]] - V[0])[1] > 0 else I[:, ::-1]; m = mf.Mesh(V, I, np.tile(UP, (k + 1, 1)), V[:, [0, 2]]); m.C[:, :3] = np.float32(0.92); PARTS["pool"].append(m); put.append(c); n += k
    print("  pools: %d" % len(put))


# ================================================================================================= the walls
def walls():
    P = G["P"]; n = 0; face = lambda M, v: unit((M @ np.array([*v, 0.0]))[:3])  # noqa: E731
    big, small = (RIDE, TONGUE, RIDE, TONGUE), (MOON, HORSE, CORN, DUCK)
    for k, (M, wrecked) in enumerate(G["STALLS"]):
        up = face(M, (0, 1, 0)); z = face(M, (0, 0, 1)); x = face(M, (1, 0, 0))
        if k % 3 == 2:                                                   # two squares side by side
            for e in (-1, 1):
                poster(P(M, (e * 1.95, 1.75, 2.215)), z, 3.4, 3.3, small[(k + (e > 0) * 2 + k // 3) % 4], up=up)
        else:
            poster(P(M, (0, 1.75, 2.215)), z, 6.9, 3.4, big[k % 3 + (k // 3) % 2], flip=bool(k // 3 % 2), up=up)
        for e in (-1, 1):
            poster(P(M, (e * 4.065, 1.75, 0.0)), x * e, 3.3, 3.3, small[(k + (e > 0) + k // 4) % 4], up=up)
        poster(P(M, (0, 0.55, -2.17)), -z, 7.9, 1.04, GALLERY if k % 2 else AWNING, crop=(0.07 * (k % 7), 0, 0.07 * (k % 7) + 0.5, 1), up=up)
        n += 5 if k % 3 == 2 else 4
    for k, (M, hw, L, H) in enumerate(G["SIDES"]):                       # containers and the bus: a trim along the whole side, pictures in it
        up = face(M, (0, 1, 0))
        for e in (-1, 1):
            f = face(M, (e, 0, 0)); q = (k * 2 + (e > 0)) % 4
            if q in (0, 2):
                poster(P(M, (e * (hw + 0.062), H * 0.5, 0)), f, L * 0.97, H * 0.92, (GALLERY, None, AWNING)[q], crop=(0.05 * (k % 5), 0, 0.05 * (k % 5) + 0.62, 1), up=up); n += 1
            else:
                cells = (RIDE, MOON, HORSE) if q == 1 else (CORN, TONGUE, DUCK); w = [H * 1.84 if c in (RIDE, TONGUE) else H * 0.92 for c in cells]; at = -sum(w) / 2 - 0.12
                for c, ww in zip(cells, w):
                    poster(P(M, (e * (hw + 0.062), H * 0.5, (at + ww / 2) * (-e))), f, ww, H * 0.92, c, up=up); at += ww + 0.12; n += 1
    return n


def gate():
    """The four faces of the two gate piers: the first wall anybody sees."""
    from mapforge.mesh import rot_y, translate
    M = translate(GX, 0, MZ) @ rot_y(90); n = 0
    for sx, e, cell, crop in ((1, 1, HORSE, (0, 0.16, 1, 0.88)), (-1, 1, MOON, (0, 0.10, 1, 0.82)), (1, -1, TONGUE, (0, 0, 0.64, 1)), (-1, -1, RIDE, (0.18, 0, 0.82, 1))):
        poster(G["P"](M, (sx * 17.45, 3.28, e * 2.59)), unit((M @ np.array([0, 0, float(e), 0]))[:3]), 8.7, 6.3, cell, crop=crop); n += 1
    return n


# ================================================================================================= faces
def face_uv(cell, u, v, inset=0.003):
    x, y, w, h = faces.CELLS[cell]; u, v = (inset + np.clip(q, 0, 1) * (1 - 2 * inset) for q in (np.asarray(u, float), np.asarray(v, float))); return np.stack([(x + u * w) / faces.SIZE, 1 - (y + (1 - v) * h) / faces.SIZE], -1)


def project(items, c, f, w, h, cell, off=0.10, tint=1.0, up=UP, steep=0.10):
    """Paint a face on whatever stands there, bent or not: thrown on it along f like a slide, cut out of its own triangles, a hand in front of them."""
    f = unit(np.asarray(f, float)); rt = unit(np.cross(up, -f)); u_ = np.cross(-f, rt); u_ = u_ if u_ @ np.asarray(up, float) > 0 else -u_; n = 0
    for it in items:
        m = it.mesh if hasattr(it, "mesh") else it; T = m.P[m.I].astype(float); FN = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); FN /= np.maximum(np.linalg.norm(FN, axis=1, keepdims=True), 1e-9); N = m.N[m.I].astype(float); d = T - np.asarray(c, float); U, W = d @ rt / w + 0.5, d @ u_ / h + 0.5
        hit = np.flatnonzero((FN @ f > steep) & (U.max(1) > 0) & (U.min(1) < 1) & (W.max(1) > 0) & (W.min(1) < 1)); P, Q, V = [], [], []
        for t in hit:
            poly = [np.concatenate([T[t, i], N[t, i], [U[t, i], W[t, i]]]) for i in range(3)]
            for ax, sg, lim in ((6, 1, 0.0), (6, -1, 1.0), (7, 1, 0.0), (7, -1, 1.0)):
                out = []; g = [sg * (q[ax] - lim) for q in poly]
                for j in range(len(poly)):
                    k = (j + 1) % len(poly)
                    if g[j] >= 0:
                        out.append(poly[j])
                    if (g[j] >= 0) != (g[k] >= 0):
                        out.append(poly[j] + (poly[k] - poly[j]) * (g[j] / (g[j] - g[k])))
                poly = out
                if len(poly) < 3:
                    break
            for j in range(1, len(poly) - 1):
                r = np.array([poly[0], poly[j], poly[j + 1]])
                if np.linalg.norm(np.cross(r[1, :3] - r[0, :3], r[2, :3] - r[0, :3])) > 4e-3:
                    P.append(r[:, :3] + FN[t] * off); Q.append(r[:, 3:6]); V.append(r[:, 6:8])
        if P:
            P, Q, V = np.concatenate(P), np.concatenate(Q), np.concatenate(V); q = mf.Mesh(P, np.arange(len(P)).reshape(-1, 3), Q, face_uv(cell, V[:, 0], V[:, 1])); q.C[:, :3] = np.float32(tint); PARTS["face"].append(q); n += q.nt
    return n


def stick(c, n, w, h, cell, tint=1.0, up=UP):
    """A face on a flat board."""
    M = ck.frame(c, n, up); u, v = np.array([0, 1, 1, 0.0]), np.array([0, 0, 1, 1.0]); V = M[:3, 3] - ((u - 0.5) * w)[:, None] * M[:3, 0] + ((v - 0.5) * h)[:, None] * M[:3, 1]; I = np.array([[0, 1, 2], [0, 2, 3]]); I = I if np.cross(V[1] - V[0], V[2] - V[0]) @ M[:3, 2] > 0 else I[:, ::-1]; m = mf.Mesh(V, I, np.tile(M[:3, 2], (4, 1)), face_uv(cell, u, v)); m.C[:, :3] = tint; PARTS["face"].append(m)


def plate(M, polys, z, sg):
    """Flat paint on the gate: convex outlines in its own x, y."""
    V, I, C = [], [], []
    for pts, c in polys:
        b = len(V); V += [(x, y, sg * z) for x, y in pts]; C += [rgb(c)] * len(pts); I += [(b, b + j, b + j + 1) for j in range(1, len(pts) - 1)]
    V = np.array(V, float); I = np.array(I); T = V[I]; back = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2] * sg < 0; I[back] = I[back][:, ::-1]; m = mf.Mesh(V, I, np.tile((0, 0, float(sg)), (len(V), 1)), V[:, :2]); m.C[:, :3] = np.float32(C); PARTS["ink"].append(m.transform(M))


def mouth():
    """The gate: everybody who comes to the fair walks in between its teeth."""
    from mapforge.mesh import rot_y, translate
    M = translate(GX, 0, MZ) @ rot_y(90); at = lambda r, a: (r * math.sin(a), 6.5 + r * math.cos(a)); H = math.pi / 2  # noqa: E731
    for sg in (-1, 1):
        A = np.linspace(-H, H, 25); band = lambda r0, r1, c, A=A: [([at(r0, a), at(r1, a), at(r1, b), at(r0, b)], c) for a, b in zip(A[:-1], A[1:])]; plate(M, band(13.0, 16.4, prn.INK) + band(16.4, 18.0, prn.VERM), 2.5 + 0.06, sg); teeth = []; n = 15  # noqa: E731
        for k in range(n):
            a, b = -H + math.pi * (k + 0.05) / n, -H + math.pi * (k + 0.95) / n; m = (a + b) / 2; L = 13.35 if k % 2 else 13.75
            if k == (3 if sg > 0 else 10):                               # one was sold
                continue
            c = prn.GOLD if k == (9 if sg > 0 else 4) else prn.CREAM; w = (b - a) / 2; teeth.append(([at(16.25, a), at(16.25, b), at(14.4, m + w * 0.86), at(L, m + w * 0.42), at(L, m - w * 0.42), at(14.4, m - w * 0.86)], c))
        B = np.linspace(-1.2, 1.2, 9); plate(M, teeth + [([at(17.25, a), at(17.65, a + 0.02), at(17.65, b - 0.02), at(17.25, b)], "#ff8a5c") for a, b in zip(B[:-1:2], B[1::2])], 2.5 + 0.10, sg)
        for e in (-1, 1):
            stick((M @ np.array([e * 16.4, 21.7, sg * 2.66, 1]))[:3], (M @ np.array([0, 0, float(sg), 0]))[:3], 9.4, 9.4, "eye")


def look():
    """Who is still here: the wheel, the big top, the balloons, the blimp."""
    s.items = [it for it in s.items if not (ORIGIN.get(id(it)) == "build_wheel" and it.visible and (s.mats[it.mat] is G["dark_m"] or (s.mats[it.mat] is G["amber"] and it.mesh.nt == 48)))]      # the small iris makes way
    c = G["WHEEL_C"] + np.array([8.8, -26.2, 0.0]); disc = mf.cylinder(7.5, 1.2, 18).transform(G["translate"](c[0] - 0.6, c[1], c[2]) @ G["rot_z"](-90)); disc.C[:, :3] = rgb(prn.VERM); s.add(disc, G["steel"], collide="mesh", hung=True); n = {}      # hangs from the crossbeam between the red legs, clear of the jump up to the axle
    for e in (-1, 1):
        stick(c + np.array([e * 0.74, 0.35, 0]), (float(e), 0, 0), 19.4, 19.4, "eye")
    d = lambda yaw, pitch=0.0: (math.sin(math.radians(yaw)) * math.cos(math.radians(pitch)), math.sin(math.radians(pitch)), math.cos(math.radians(yaw)) * math.cos(math.radians(pitch)))  # noqa: E731
    cloth = made("build_tent", G["canvas"]); tx, tz = G["TENT_C"]; side = lambda yaw, u: (tx + u * math.cos(math.radians(yaw)), 0, tz - u * math.sin(math.radians(yaw)))  # noqa: E731
    k = 0
    for yaw, up_, wide, size in ((180.0, 26.5, 11.5, 15.0), (0.0, 26.5, 11.5, 15.0), (84.0, 30.5, 9.0, 13.0)):
        for e in (-1, 1):
            q = np.array(side(yaw, e * wide)); q[1] = up_; k += project(cloth, q, d(yaw), size, size, "eye")
    q = np.array(side(84.0, 0.0)); q[1] = 17.6; k += project(cloth, q, d(84.0), 30.0, 15.0, "grin"); n["tent"] = k; k = 0
    for i, (x, y, z, ci) in enumerate(G["BALLOONS"]):
        b = [it for it in made("build_balloons", G["steel"]) if np.hypot(*(it.mesh.P[:, [0, 2]].mean(0) - (x, z))) < 3 and it.mesh.nt == 192]; yaw = math.degrees(math.atan2(-10.0 - x, 10.0 - z)); k += project(b, (x, y + 6.0 + 13.6, z), d(yaw, -14.0), 14.6, 14.6, "sad" if i % 4 != 3 else "eye", off=0.07)
    n["balloons"] = k; M = G["BLIMP_M"]; hull = [it for it in made("build_balloons", G["steel"]) if it.mesh.nt == 356]; f = M[:3, :3] @ np.array([-1.0, -0.25, 0]); P = lambda v: (M @ np.array([*v, 1.0]))[:3]; n["blimp"] = project(hull, P((0, -1.6, 14.0)), f, 27.0, 11.5, "grin", up=M[:3, 1]) + project(hull, P((0, 4.4, 21.0)), f, 9.0, 9.0, "eye", up=M[:3, 1]); print("  faces:", n)  # noqa: E731


def pier():
    """The boardwalk under the wheel: a fish eye forty metres long, painted across the planks."""
    c = np.array([-154.0, MZ])

    def hoop(r0, r1, m, inks, sx=1.0, sz=1.0):
        t = np.linspace(0, 2 * math.pi, m + 1)
        for k in range(m):
            q = inks[k % len(inks)]
            if q:
                paint([(c[0] + r * sx * math.cos(a), c[1] + r * sz * math.sin(a)) for r, a in ((r0, t[k]), (r1, t[k]), (r1, t[k + 1]), (r0, t[k + 1]))], q, y0=1.2, soil=False)
    hoop(15.5, 24.5, 28, (TEALD, None), 1.0, 1.72); hoop(11.0, 13.6, 24, (MUSD,)); hoop(7.2, 11.0, 24, (REDD, PLUMD))


def sea():
    a, b = mare.build(); s.add(a, G["steel"], collide=None, shadows=False, hung=True); s.add(b, G["amber"], collide=None, shadows=False, hung=True); print("  the Night Mare: %d + %d triangles" % (a.nt, b.nt))


def slim(out):
    """Pictures that carry no detail at their size are kept at half: only where the half size, blown up again, differs by about
    one step in 255 at most (measured each time). Roughness maps of one flat value become 16 x 16."""
    total = 0
    for f in sorted(os.listdir(out)):
        if not f.endswith((".png", ".jpg")) or f == "preview.jpg":
            continue
        p = os.path.join(out, f); im = Image.open(p); w = im.size[0]
        if f.startswith("tx_") and f.endswith("_m.png") and w > 16 and all(lo == hi for lo, hi in im.convert("RGB").getextrema()):
            im.convert("RGB").resize((16, 16)).save(p)
        elif f.startswith(SLIM) and w > (256 if f.endswith("_a.jpg") else 128) and not f.endswith("_m.png"):
            rgb = im.convert("RGB"); half = rgb.resize((w // 2, w // 2), Image.LANCZOS); d = np.asarray(rgb, float) - np.asarray(half.resize((w, w), Image.BICUBIC), float); r = float(np.sqrt((d ** 2).mean()))
            if r < 1.2:
                half.save(p, **({"quality": 95} if f.endswith(".jpg") else {})); print("  %s at %d (differs %.2f of 255)" % (f, w // 2, r))
        im = Image.open(p); total += im.size[0] * im.size[1] * 16 / 3
    print("  textures after slimming %.1f MB" % (total / 1048576))


def sky():
    """Painted once per version of the painter."""
    code = ck.source_hash(prn.paint_sky, prn.band, prn.edge); p = os.path.join(ck.HERE, "build", "sky-screamline-%s.jpg" % code)
    if not os.path.exists(p):
        prn.paint_sky(p)
    return p


def second_coat():
    global SEEN
    if AO:
        s.bake_ao(rays=12, radius=4.0, strength=0.7)                     # as build_screamline.py does it, before anything is added
    SEEN = BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in s.items if it.visible]).astype(np.float32)); global ground; ground = Ground()
    log = fields(); pier(); mouth(); look(); print("  flat paint, triangles so far:", log); taken, marks = starts(); got = litter(taken, marks); pools(got, marks); print("  wall pictures:", walls(), "| gate:", gate())
    mats = {"soil": G["steel"], "face": G["spray"], "poster": art.material(G), "pool": mf.Material("tide_pool_glass", tint="#ffffff", roughness=0.05, metallic=1.0), "ink": G["steel"]}; new = {}
    for k, rows in PARTS.items():
        if rows:
            m = mf.concat(rows); m.tags = None; s.add(m, mats[k], collide=None, shadows=False); new[k] = m.nt
    print("  new triangles:", new, sum(new.values()))
    sea()
    for it in s.items:                                                   # rocks out at sea and the poles along the causeway: their shadows fall where nobody is
        if it.visible and it.shadows and (np.abs(it.mesh.P[:, [0, 2]]).max(1) > 252).mean() > 0.55:
            it.shadows = False
    out, errors = ck.finish(s, SLUG, sky(), split=True); slim(out); gp = lambda d: json.load(open(os.path.join(d, "gameplay.json"))); a, b = gp(out), gp(BACKUP)  # noqa: E731
    if a != b:
        diff = [k for k in set(a) | set(b) if a.get(k) != b.get(k)]; print("gameplay.json differs in", diff); shutil.copyfile(os.path.join(BACKUP, "gameplay.json"), os.path.join(out, "gameplay.json"))
    print("gameplay.json: same as the installed map" if gp(out) == b else "gameplay.json: DIFFERENT")
    e0, e1 = (json.load(open(os.path.join(d, "environment.json"))) for d in (BACKUP, out)); odd = [k for k in set(e0) | set(e1) if e0.get(k) != e1.get(k)]; print("environment.json: new", odd); odd = [k for k in odd if k not in ("sky", "sun", "ambient", "fog")]
    a, b = (json.load(open(os.path.join(f, "map.json"))) for f in (BACKUP, out)); keys = [k for k in ("boundsMin", "boundsMax", "cameraFarDistance", "waterMaterials") if a.get(k) != b.get(k)]; print("map.json bounds, far distance, water:", "same" if not keys else "DIFFERENT %s" % [(k, a.get(k), b.get(k)) for k in keys])
    same = ck.only_added(BACKUP, out) and not keys and not odd; cast = sum(it.mesh.nt for it in s.items if it.visible and it.shadows); allt = sum(it.mesh.nt for it in s.items if it.visible); print("  shadow casters %d of %d triangles" % (cast, allt))
    if "--install" in sys.argv:
        if errors or not same:
            sys.exit("not installed: the checks above failed")
        ck.install(out, SLUG)


if __name__ == "__main__":
    second_coat()
