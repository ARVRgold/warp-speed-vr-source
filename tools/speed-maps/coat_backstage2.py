#!/usr/bin/env python3
"""BACKSTAGE's third coat: THE HOUSE IS HUNGRY. Runs coat_backstage.py (which runs the untouched build_backstage.py) and repaints the inside:

  the proscenium arch is a mouth with lips, teeth, a tongue and two eyes over it; the balconies are its jaws; every seat has a face and in some
  of them sits a paper guest; printed walls, bricks, boards and floors; every room its own light, and enough of it in the back rows.

Only materials, colors, lamps and flat paper: gameplay, boxes and collision stay (coatkit_c.only_added and compare_play.py prove it).
  coat_backstage2.py [--dry] [--look] [--shots=a,b]"""
import json
import math
import os
import sys

import numpy as np

import coat_backstage as cb
import coat_backstage2_art as art2

G = cb.G; s = cb.s; mf, MAT, rgb, unit = cb.mf, cb.MAT, cb.rgb, cb.unit; UP = cb.UP; INK, BONE = "#120a1c", "#fff0cc"
HZ1, FZ0, TZ1, B1, B2, ARCH, STAGE_Y = (G[k] for k in ("HZ1", "FZ0", "TZ1", "B1", "B2", "ARCH", "STAGE_Y")); cb.BUDGET = 149300
UP1 = 1.0                                         # the game turns a picture over before it scales it: a print that must sit at a certain height starts one meter higher
SHELLS = ("build_hall", "build_hall_roof", "build_proscenium", "build_tower", "build_strips", "build_foyer")
ROOMS = SHELLS + ("build_chandelier", "build_proscenium_art", "build_hall_art", "build_seats", "build_roof_timber", "build_tower_art", "build_stage_art", "build_trap_art", "build_west_strip", "build_east_strip", "build_foyer_art")
#          plaster             brick               lamp       (what a white or amber lamp of the first builder becomes there)
AREAS = dict(hall=((0.45, 0.36, 0.54), (0.56, 0.38, 0.48), None), upper=((0.45, 0.36, 0.54), (0.56, 0.38, 0.48), "#ffa0ac"), stage=((0.42, 0.62, 0.54), (0.34, 0.60, 0.50), "#4af0a4"), loft=((0.46, 0.40, 0.84), (0.42, 0.36, 0.84), "#8a68ff"),
             trap=((0.66, 0.36, 0.42), (0.68, 0.36, 0.42), "#ff6a4a"), west=((0.62, 0.70, 0.50), (0.50, 0.58, 0.46), "#bff056"), east=((0.86, 0.68, 0.46), (0.62, 0.44, 0.50), "#ffb868"), foyer=((0.42, 0.62, 0.70), (0.38, 0.50, 0.62), "#5ad0d8"))


def area(x, y, z):
    if abs(x) > 55.2 or z < FZ0 - 0.4 or z > TZ1 + 0.4:
        return None
    if y < 0.4 and z > -2.5:
        return "trap"
    if abs(x) > (30.2 if z < -50 else 35.9 if z < 14 else 25.9):
        return ("west" if x < 0 else "east") if y < 13.2 else None
    if z < -50:
        return "foyer" if y < 21.2 else None
    if z > HZ1:
        return "stage" if y < 30 else "loft"
    return "hall" if y < 11.6 else "upper"


def tint_of(P, col):
    """The color of the area each point lies in; teal climbs into ultraviolet between stage and loft."""
    out = np.ones((len(P), 3)); names = [area(*p) or "hall" for p in P]
    for i, n in enumerate(names):
        out[i] = AREAS[n][col]
        if n in ("stage", "loft"):
            k = float(np.clip((P[i, 1] - 20) / 20, 0, 1)); out[i] = np.array(AREAS["stage"][col]) * (1 - k) + np.array(AREAS["loft"][col]) * k
    return out


def paint_materials(first=cb.paint_materials):
    first(); C = G["CUSTOM"]; cm = G["custom_mat"]; new = {}
    for n in ("wall", "plaster", "jaws", "brick", "boards", "wood", "velvet", "gilt", "marble", "lino", "seats"):
        new["bs3_" + n] = getattr(art2, n)
    C.update(new); G["tg"].GENERATORS.update(C); p = dict(rev=1)
    MAT["wall"] = cm("hall_wallpaper_plaster", "bs3_wall", 12.0, size=1024, normal=0.0, params=p); MAT["print"] = cm("circus_wall_plaster", "bs3_plaster", 8.0, size=1024, normal=0.0, params=p); MAT["bricks"] = cm("printed_brick", "bs3_brick", 4.5, size=512, normal=0.0, params=p)
    MAT["gilt0"] = MAT["gilt"]; MAT["jaws"] = cm("jaw_relief_plaster", "bs3_jaws", 4.2, size=512, normal=0.0, params=p); MAT["seats"] = cm("seat_faces_fabric", "bs3_seats", 4.0, size=1024, normal=0.0, cull="off", params=p)
    MAT["boards"] = cm("stage_boards_wood", "bs3_boards", 4.0, size=1024, normal=0.0, params=p); MAT["wood"] = cm("charred_wood", "bs3_wood", 2.6, size=512, normal=0.0, params=p); MAT["velvet"] = cm("velvet_fabric", "bs3_velvet", 3.0, size=512, normal=0.0, cull="off", params=p)
    MAT["gilt"] = cm("gilded_plaster_relief", "bs3_gilt", 2.4, size=512, normal=0.0, params=p); MAT["marble"] = cm("terrazzo_stone", "bs3_marble", 7.5, size=1024, normal=0.0, params=p); MAT["lino"] = cm("lino_tiles", "bs3_lino", 4.8, size=512, normal=0.0, params=p)


FLAT = ("wall", "print", "bricks", "jaws", "seats", "boards", "wood", "velvet", "gilt", "marble", "lino")


# ================================================================================================= what the old builder lays down inside
def lum(m):
    return float(m.C[:, :3].mean())


def hook(first=cb.hook):
    first(); names = [k for k in G if k.startswith("build_") and callable(G[k])]; o = {k: G[k] for k in names + ["add", "B", "lamp", "bulb"]}; where = [""]; seen = {}

    def named(k):
        def f(*a, **q):
            where.append(k); r = o[k](*a, **q); where.pop(); return r
        return f
    for k in names:
        G[k] = named(k)

    def paint(m, mat, k):
        """Material and color of one shell mesh that looks into a room."""
        P, N = m.P.astype(float), m.N.astype(float); w = where[-1]
        if mat == "plaster" and k > 0.7 and ((w == "build_hall" and np.abs(N[:, 1]).mean() < 0.3) or (w == "build_proscenium" and N[:, 2].mean() < -0.9)):
            m.C[:, :3] = 0.90; G["weather"](m, 0.25); return MAT["wall"]
        m.C[:, :3] = np.float32(tint_of(P + N * 0.6, 0 if mat == "plaster" else 1) * (0.62 + 0.38 * min(1.0, k / 0.75))); G["weather"](m, 0.30); return MAT["print" if mat == "plaster" else "bricks"]

    def add(mesh, mat, collide="mesh", **kw):
        w = where[-1]
        if mesh is None or mesh.nt == 0 or w not in SHELLS or not isinstance(mat, str):
            return o["add"](mesh, mat, collide, **kw)
        if mat in ("brick", "plaster"):                                       # a wall may look into a room below and at the street above
            T = mesh.P[mesh.I].astype(float); c = T.mean(1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); inn = np.array([area(*q) is not None for q in c + n * 0.7]); k = lum(mesh)
            if w == "build_foyer" and np.abs(n[:, 2]).max() < 0.9 and abs(c[:, 2] - FZ0 - 0.7).max() < 0.72:      # the thickness of the front wall belongs to the street
                inn[:] = False
            if not inn.any():
                return o["add"](mesh, mat, collide, **kw)
            if inn.all():
                return o["add"](mesh, paint(mesh, mat, k), collide, **kw)
            solid = (mesh.tags or {}).get("solid"); a, b = mesh.select(inn), mesh.select(~inn); a.tags = b.tags = None
            if collide == "mesh":
                kw.setdefault("collider", solid if solid is not None else mesh.copy())
            r = o["add"](b, mat, collide, **kw); o["add"](a, paint(a, mat, k), None); return r
        if mat == "concrete":                                                 # the trap room
            mesh.C[:, :3] = np.float32((0.74, 0.34, 0.34)); return o["add"](mesh, MAT["lino" if mesh.N[:, 1].mean() > 0.9 else "bricks"], collide, **kw)
        if mat == "lino":
            P = mesh.P.astype(float); mesh.C[:, :3] = np.where(P[:, :1] < 0, np.float32((0.62, 0.66, 0.56)), np.float32((0.80, 0.62, 0.52)))
        elif mat == "marble":
            mesh.C[:, :3] = np.float32((0.66, 0.76, 0.84))
        elif mat == "boards":
            mesh.C[:, :3] = np.float32((0.74, 0.58, 0.66))
        elif mat == "wood":
            mesh.C[:, :3] = np.float32((0.33, 0.24, 0.44))
        return o["add"](mesh, mat, collide, **kw)
    G["add"] = add

    def B_(mat, mesh, tint=None, collide=None):
        w = where[-1]
        if mat == "gilt" and mesh is not None and mesh.nt and (w not in ROOMS or mesh.P[:, 2].max() < FZ0 + 0.2):
            return o["B"]("gilt0", mesh, tint, collide)
        if mesh is None or mesh.nt == 0 or w not in ROOMS:
            if mat in ("boards", "wood") and tint is not None:                 # crates and beams in the street keep their brown
                tint = np.asarray(tint, float) * (0.80, 0.56, 0.40)
            return o["B"](mat, mesh, tint, collide)
        if w == "build_seats" and mat == "velvet":
            return seats(o["B"])
        if w == "build_hall_art":
            if mat == "gilt" and collide == "mesh":                           # the balconies: upper jaw above, lower jaw below
                v = mesh.UV[:, 1].copy(); mesh.UV[:, 1] = UP1 + (v if mesh.P[:, 1].mean() > (B1 + B2) / 2 else 2.42 - v); return o["B"]("jaws", mesh, (0.94, 0.92, 0.94), collide)
            if mat == "iron" and mesh.nt > 60:                                # columns like barber poles
                p = mesh.P.astype(float); c = (p.min(0) + p.max(0)) / 2; a = np.arctan2(p[:, 0] - c[0], p[:, 2] - c[2]) / (2 * math.pi) % 1; seam(mesh, a, p[:, 1], 4.0, 0.7); return o["B"]("print", mesh, (0.82, 0.42, 0.50), collide)
            if mat == "plaster":
                return o["B"]("print", mesh, (0.72, 0.46, 0.60), collide)
        if w == "build_proscenium_art":
            if mat == "gilt" and "lips" not in seen:
                seen["lips"] = 1; return o["B"]("jaws", lips(mesh), (0.96, 0.92, 0.94), collide)
            if mat == "iron" and mesh.nt > 50 and np.ptp(mesh.P[:, 1]) > 5:      # organ pipes, scaled like fish
                seen["pipe"] = seen.get("pipe", 0) + 1; p = mesh.P.astype(float); c = (p.min(0) + p.max(0)) / 2; seam(mesh, np.arctan2(p[:, 0] - c[0], p[:, 2] - c[2]) / (2 * math.pi) % 1, p[:, 1], 2.0, 0.0); return o["B"]("print", mesh, (0.88, 0.62, 0.40) if seen["pipe"] % 2 else (0.62, 0.32, 0.46), collide)
            if mat == "velvet" and np.ptp(mesh.P[:, 0]) > 30:                   # the valance: teeth hang there now
                return None
        if mat == "plaster":
            return o["B"]("print", mesh, tint, collide)
        if mat == "gilt" and tint is not None and w != "build_chandelier":
            tint = np.asarray(tint, float) * 0.84
        if mat == "wood" and tint is not None and max(tint) < 0.36:
            tint = (0.34, 0.25, 0.44)
        return o["B"](mat, mesh, tint, collide)
    G["B"] = B_

    def lamp(pos, color, power, *a, **q):
        if where[-1] in ROOMS and isinstance(color, str) and color in (G["AMBER"], G["HOT"]):
            n = area(*np.asarray(pos, float)); c = AREAS[n][2] if n else None
            if c:
                color, power = c, power * 1.30
        return o["lamp"](pos, color, power, *a, **q)
    G["lamp"] = lamp

    def bulb(p, lit=True, color=G["AMBER"], r=0.16, energy=1.0):
        if where[-1] in ROOMS and lit and color == G["AMBER"]:
            n = area(*np.asarray(p, float)); c = AREAS[n][2] if n else None
            if c:
                color = tuple(np.clip(rgb(c) * 0.72 + 0.34, 0, 1.1))
        return o["bulb"](p, lit, color, r, energy)
    G["bulb"] = bulb


def seam(mesh, a, y, round_, shear):
    """Stripes that climb round a post: a = 0..1 around it. Triangles over the seam are pulled together."""
    u = a.copy(); I = mesh.I; t = u[I]; far = np.ptp(t, axis=1) > 0.5; P, N, C = mesh.P.copy(), mesh.N.copy(), mesh.C.copy(); add_i = []
    I = I.copy()
    for f in np.flatnonzero(far):
        for q in range(3):
            if u[I[f, q]] < 0.5:
                add_i.append(I[f, q]); I[f, q] = len(P) + len(add_i) - 1
    if add_i:
        k = np.array(add_i); mesh.P, mesh.N, mesh.C, u, y = np.concatenate([P, P[k]]), np.concatenate([N, N[k]]), np.concatenate([C, C[k]]), np.concatenate([u, u[k] + 1]), np.concatenate([y, y[k]])
    mesh.I = I; mesh.UV = np.float32(np.stack([u * round_ + y * shear, y], 1))


def around(x, y):
    """Distance outside the opening of the arch, and the way along it."""
    hw, sp, rise = ARCH; ax = np.abs(x); up = y > sp; a = np.arctan2(np.maximum(y - sp, 0) / rise, ax / hw); d = np.where(up, np.hypot(x, y - sp) - np.hypot(hw * np.cos(a), rise * np.sin(a)), ax - hw); L = 13.6 * (np.pi / 2 - a); s_ = np.where(up, np.sign(x) * L, np.sign(x) * (13.6 * np.pi / 2 + sp - y)); return d, s_


def lips(m):
    p = m.P.astype(float); d, s_ = around(p[:, 0], p[:, 1]); m.UV = np.float32(np.stack([s_, UP1 + 1.66 + np.clip((d + 0.1) / 2.4, 0, 1) * 2.40], 1)); return m


# ================================================================================================= seats and guests
def seats(B):
    r = np.random.default_rng(31); w2 = 0.49; L = [(0.30, 0.0), (0.30, 0.46), (-0.24, 0.42), (-0.36, 1.22), (-0.52, 1.20), (-0.44, 0.0)]; V = (0.02, 0.24, 0.62, 0.95, 0.985); P, UV, I = [], [], []
    for (z, y), v in zip(L[:5], V):                                          # lip, cushion, back, top: one strip; the sides hang on it
        P += [(-w2, y, z), (w2, y, z)]; UV += [(0.97, 1 + v), (0.03, 1 + v)]
    P += [(-w2, 0.0, -0.44), (w2, 0.0, -0.44)]; UV += [(0.97, 1.64), (0.03, 1.64)]
    P += [(-w2, 0.0, -0.44), (w2, 0.0, -0.44), (w2, 1.20, -0.52), (-w2, 1.20, -0.52)]; UV += [(0.02, 0.0), (0.98, 0.0), (0.98, 0.99), (0.02, 0.99)]
    for k in range(4):
        a = 2 * k; I += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
    I += [(12, 13, 14), (12, 14, 15), (4, 6, 10), (6, 8, 10), (5, 7, 11), (7, 9, 11)]; P, UV, I = np.array(P, float), np.array(UV), np.array(I)
    want = np.array([(0, 0, 1)] * 2 + [(0, 1, 0)] * 2 + [(0, 0.1, 1)] * 2 + [(0, 1, 0)] * 2 + [(0, 0, -1)] * 2 + [(-1, 0, 0)] * 2 + [(1, 0, 0)] * 2, float); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); bad = (f * want).sum(1) < 0; I[bad] = I[bad][:, ::-1]
    ms = []; guests = 0
    for i, (M, t) in enumerate(G["SEATS"]):
        burnt = float(np.max(t)) < 0.2; k = int(r.integers(0, 8)); q = int(r.integers(0, 4)); uv = UV.copy(); uv[:12, 0] += q; uv[12:, 0] += k % 4; uv[12:, 1] += 3 - k // 4; uv[:, 1] += UP1; m = mf.Mesh(P, I, None, uv); m.recompute_normals(True); m.tags = None; m = m.transform(M)
        m.C[:, :3] = np.float32(np.array((0.62, 0.55, 0.68)) * r.uniform(0.80, 1.0) if burnt else np.ones(3) * r.uniform(0.86, 1.0)); ms.append(m); x, _, z = M[:3, 3]
        if M[1, 1] > 0.95 and r.random() < 0.085 and math.hypot(x, z + 39) > 4.5:
            j = int(r.integers(0, 4)); g = np.array(art2.GUEST[j]); c = g.mean(0); e = np.concatenate([[c], g]); n = len(g); lean = math.radians(float(r.uniform(-9, 9))); h = np.array([(a - 0.5) * 0.96 for a, _ in e]), np.array([b * 1.04 for _, b in e]); X = h[0] * math.cos(lean) - h[1] * math.sin(lean); Y = h[0] * math.sin(lean) + h[1] * math.cos(lean)
            gm = mf.Mesh(np.stack([X, 0.44 + Y, np.full(n + 1, -0.10) - 0.10 * Y], 1), np.array([(0, 1 + q_, 1 + (q_ + 1) % n) for q_ in range(n)]), np.tile([0, 0.3, 0.95], (n + 1, 1)), np.stack([e[:, 0] + j, UP1 + e[:, 1]], 1)); gm.tags = None; gm = gm.transform(M); gm.C[:, :3] = 0.98; ms.append(gm); guests += 1
    print("  %d seats with faces, %d paper guests" % (len(G["SEATS"]), guests)); B("seats", mf.concat(ms))


# ================================================================================================= the face round the stage
def shape(q, color, off, e=1.0, n=(0, 0, -1), z=HZ1):
    q = np.asarray(q, float); cb.fan(np.stack([q[:, 0], q[:, 1], np.full(len(q), z - off)], 1), np.array(n, float), color, e)


def clip(q, p, n):
    """The part of a convex outline on the side of p that n points to."""
    out = []; d = (np.asarray(q) - p) @ np.asarray(n, float)
    for i in range(len(q)):
        j = (i + 1) % len(q)
        if d[i] >= 0:
            out.append(q[i])
        if d[i] * d[j] < 0:
            out.append(q[i] + (q[j] - q[i]) * d[i] / (d[i] - d[j]))
    return np.array(out)


def oval(cx, cy, rx, ry, n=16, turn=0.0):
    a = np.arange(n) * 2 * math.pi / n; x, y = rx * np.cos(a), ry * np.sin(a); return np.stack([cx + x * math.cos(turn) - y * math.sin(turn), cy + x * math.sin(turn) + y * math.cos(turn)], 1)


def face():
    hw, sp, rise = ARCH; top = lambda x: sp + rise * math.sqrt(max(0.0, 1 - (x / hw) ** 2))                                                         # noqa: E731
    # the upper lip swells over the frame, with a dip under the nose
    a = np.linspace(0.02, math.pi - 0.02, 41); t = 0.30 + 2.0 * np.sin(a) ** 2 - 1.25 * np.exp(-((a - math.pi / 2) / 0.15) ** 2)
    for extra, color, off in ((0.22, INK, 0.05), (0.0, "#7c1430", 0.09)):
        inn = np.stack([-(hw + 1.9) * np.cos(a), sp + (rise + 1.9) * np.sin(a)], 1); out = np.stack([-(hw + 2.15 + t + extra) * np.cos(a), sp + (rise + 2.15 + t + extra) * np.sin(a)], 1)
        for i in range(len(a) - 1):
            shape([inn[i], inn[i + 1], out[i + 1], out[i]], color, off)
    for i in list(range(8, 17)) + list(range(23, 32)):                       # light on it
        k = lambda j, d: (-(hw + 2.15 + t[j] * d) * math.cos(a[j]), sp + (rise + 2.15 + t[j] * d) * math.sin(a[j])); shape([k(i, 0.58), k(i + 1, 0.58), k(i + 1, 0.80), k(i, 0.80)], "#c03a58", 0.12)
    # teeth under the lip, two of them fangs, one of them gold; above twenty meters, where the valance hung
    w = 2.36
    for i in range(12):
        cx = (i - 5.5) * w; L = 4.7 if i in (3, 8) else 3.1 if i % 2 else 2.7; yb = max(20.45, top(cx) - L); yt = max(top(cx - w / 2), top(cx + w / 2)) + 0.5; bone = "#d9a032" if i == 9 else BONE; dark = "#a8701c" if i == 9 else "#d9b98c"; h = w * 0.46; pt = i in (3, 8)
        q = np.array([(-h, yt), (-h, yb + (1.9 if pt else 0.8)), (-h * 0.62, yb + (0.8 if pt else 0.16)), (0, yb), (h * 0.62, yb + (0.8 if pt else 0.16)), (h, yb + (1.9 if pt else 0.8)), (h, yt)]) + (cx, 0); c = q.mean(0); big = c + (q - c) * (1.10, 1.045); big[:, 1] = np.maximum(big[:, 1], 20.3)
        shape(big, INK, -1.70)
        for n, s_ in (((0, 0, -1), 1), ((0, 0, 1), -1)):
            shape(q, bone, -1.70 + 0.07 * s_, 0.96, n); shape(clip(q, np.array([cx + h * 0.42, (yt + yb) / 2]), (1, 0.12)), dark, -1.70 + 0.11 * s_, 0.96, n); shape(np.concatenate([[(cx - w / 2, yt)], [(cx + w * 0.5 * math.cos(b), max(yt - 0.75 - 0.95 * math.sin(b), 20.5)) for b in np.linspace(math.pi, 0, 7)], [(cx + w / 2, yt)]]), "#a8325a", -1.70 + 0.15 * s_, 0.9, n)
    # eyes that look down at whoever stands in the aisle
    for s_ in (-1, 1):
        cx, cy = s_ * 11.9, 31.0; Z = 1.22; u = np.linspace(-1, 1, 11); ball = np.concatenate([np.stack([cx + 3.7 * Z * u, cy + 2.05 * Z * (1 - u ** 2) ** 0.75], 1), np.stack([cx + 3.7 * Z * u[::-1][1:-1], cy - 1.65 * Z * (1 - u[::-1][1:-1] ** 2) ** 0.75], 1)]); rim = np.array([cx, cy]) + (ball - (cx, cy)) * (1.13, 1.20)
        for q in range(6):                                                   # lashes
            b = math.radians(28 + 25 * q); d = np.array([math.cos(b), math.sin(b)]); e = np.array([-d[1], d[0]]); o = np.array([cx + 3.5 * Z * d[0], cy + 1.9 * Z * d[1]]); shape([o - e * 0.42, o + e * 0.42, o + d * (1.2 if q % 2 else 1.5) + e * 0.12], INK, 0.05)
        shape(rim, INK, 0.07); shape(ball, "#eadbb2", 0.10); g = np.array([cx - s_ * 0.75, cy - 0.35]); inside = lambda q: [q := clip(q, ball[i], np.array([-(ball[(i + 1) % len(ball)] - ball[i])[1], (ball[(i + 1) % len(ball)] - ball[i])[0]]) * -1) for i in range(len(ball))][-1]             # noqa: E731
        for rad, color, off in ((1.62 * Z, INK, 0.13), (1.46 * Z, "#c8641a", 0.16), (1.02 * Z, "#e8a030", 0.19)):
            shape(inside(oval(*g, rad, rad, 14)), color, off)
        shape(oval(*g, 0.36 * Z, 1.14 * Z, 8), INK, 0.22); shape(oval(g[0] + 0.52, g[1] + 0.55, 0.24, 0.24, 6), "#fff6e0", 0.24)
        lid = clip(rim, np.array([cx, cy + 0.72 * Z]), (s_ * -0.30, 1.0)); shape(lid, INK, 0.26); shape(np.array([cx, cy]) + (clip(rim, np.array([cx, cy + 0.95 * Z]), (s_ * -0.30, 1.0)) - (cx, cy)) * 0.95, "#5c2a50", 0.29)
    # the tongue lies on the boards, from the edge to the lift
    y = STAGE_Y + 0.03; z = np.array([12.35, 15.0, 18.0, 21.0, 23.2, 24.8, 25.6]); half = np.array([4.6, 5.0, 5.2, 4.9, 4.0, 2.5, 0.9])
    for grow, color, dy in ((0.28, INK, 0.0), (0.0, "#8c2c4e", 0.02)):
        for i in range(len(z) - 1):
            cb.fan([(-half[i] - grow, y + dy, z[i]), (half[i] + grow, y + dy, z[i]), (half[i + 1] + grow, y + dy, z[i + 1] + (grow if i == len(z) - 2 else 0)), (-half[i + 1] - grow, y + dy, z[i + 1] + (grow if i == len(z) - 2 else 0))], UP, color)
    cb.fan([(-0.24, y + 0.035, 12.4), (0.24, y + 0.035, 12.4), (0.05, y + 0.035, 23.4), (-0.05, y + 0.035, 23.4)], UP, "#521430")
    r = np.random.default_rng(3)
    for _ in range(26):
        zz = float(r.uniform(13, 23.6)); x = float(r.uniform(0.7, 0.88 * np.interp(zz, z, half))) * (1 if r.random() < 0.5 else -1); q = oval(x, zz, 0.24, 0.24, 5); cb.fan(np.stack([q[:, 0], np.full(5, y + 0.035), q[:, 1]], 1), UP, "#b4506e")


def lanterns():
    """Warm paper lamps under the lower balcony, so that nobody sits in the back rows unseen."""
    M_, HX, BD = G["U_MID"], G["HX"], G["BD"]
    for d in (11.5, 23.0, 35.0, 47.0):
        for s_ in (-1, 1):
            p, n = G["on_u"](np.array([M_ + s_ * d]), HX - 4.4, 9.7); x, y, z = p[0]
            if abs(z + 7) < 6:
                continue
            for a in range(6):                                               # a pumpkin of six cut leaves
                b0, b1 = a * math.pi / 3, (a + 1) * math.pi / 3; e = lambda b, R, h: (x + R * math.cos(b), y + h, z + R * math.sin(b)); nn = unit(np.array([math.cos((b0 + b1) / 2), 0, math.sin((b0 + b1) / 2)])); cb.fan([e(b0, 0.16, 0.34), e(b0, 0.36, 0.0), e(b1, 0.36, 0.0), e(b1, 0.16, 0.34)], nn, "#ffb45a", 1.0 if a % 2 else 0.86); cb.fan([e(b0, 0.36, 0.0), e(b0, 0.20, -0.30), e(b1, 0.20, -0.30), e(b1, 0.36, 0.0)], nn, "#ff8a3c", 1.0 if a % 2 else 0.86)
            f = n[0]; side = np.cross(UP, f)
            for q in (-1, 1):
                cb.disc(np.array([x, y + 0.05, z]) + side * 0.13 * q, f, 0.065, INK, n=5, off=0.37)
            c = np.array([x, y - 0.13, z]) + f * 0.37; cb.fan([c - side * 0.17, c + side * 0.17, c - UP * 0.10], f, INK); cb.B("iron", G["rod"]((x, y + 0.34, z), (x, B1 - 0.75, z), 0.03), (0.13, 0.12, 0.14)); cb.lamp((x, y - 0.6, z), "#ffb070", 30.0, 17.0)


def fill(p, n, first=cb.fill):
    hall = (np.abs(p[:, 0]) < 34.4) & (p[:, 2] > -48.6) & (p[:, 2] < HZ1 + 0.4) & (p[:, 1] > -0.7) & (p[:, 1] < 36.5); low = p[:, 1] < 11.4; back = np.clip((-16 - p[:, 2]) / 20, 0, 1); sides = np.clip((np.abs(p[:, 0]) - 18) / 10, 0, 1); k = np.where(low, np.maximum(back, 0.6 * sides), 0.55)
    tower = (np.abs(p[:, 0]) < 25.2) & (p[:, 2] > HZ1 + 0.4) & (p[:, 2] < TZ1 + 0.2) & (p[:, 1] < 71)
    return first(p, n) + np.where(hall[:, None], np.array([0.105, 0.085, 0.125]) + k[:, None] * np.array([0.150, 0.115, 0.110]), 0.0) + np.where(tower[:, None], np.array([0.045, 0.060, 0.080]), 0.0)


def second_coat(first=cb.second_coat):
    first(); n0 = cb.tris(); face(); lanterns(); print("the house: %d triangles of paper" % (cb.tris() - n0))


def same_solids(first=G["lean_colliders"], old_names={"circus_wall_plaster": "plaster_soot", "jaw_relief_plaster": "gilded_plaster_relief"}):
    """Other materials change which of two shared planes the first builder sinks by a centimeter; the solid world keeps the triangles it had."""
    from mapforge.mapdata import MapData
    first()
    for b in s.boxes:
        b["name"] = old_names.get(b.get("name"), b.get("name"))
    key = lambda T: [tuple(sorted(map(tuple, q))) for q in np.round(T * 1000).astype(np.int64).tolist()]                                                  # noqa: E731
    old = np.asarray(MapData(cb.BACKUP2).collision_bvh().tris, float).reshape(-1, 3, 3); new = cb.collision().astype(float); a, b = key(old), key(new); A, B = set(a), set(b); lost = np.array([i for i, q in enumerate(a) if q not in B], int); odd = [i for i, q in enumerate(b) if q not in A]; at = 0; moved = 0; far = 0.0; free = np.ones(len(lost), bool)
    for it in [it for it in s.items if it.collide]:
        m = it.collider or it.mesh; mine = [i - at for i in odd if at <= i < at + m.nt]; at += m.nt
        if not mine:
            continue
        m = m.copy(); P, I, N, UV = m.P.copy(), m.I.copy(), m.N, m.UV; add = []
        for f in mine:
            t = P[I[f]].astype(float); best = None
            for r in ((0, 1, 2), (1, 2, 0), (2, 0, 1), (0, 2, 1), (2, 1, 0), (1, 0, 2)):
                d = np.linalg.norm(old[lost][:, r] - t, axis=2).max(1) + np.where(free, 0, 1e9); j = int(np.argmin(d))
                if best is None or d[j] < best[0]:
                    best = (float(d[j]), j, r)
            free[best[1]] = False; far = max(far, best[0]); I[f] = np.arange(3) + len(P) + 3 * len(add); add.append(old[lost[best[1]]][list(best[2])]); moved += 1
        q = mf.Mesh(np.concatenate([P, np.concatenate(add).astype(np.float32)]), I, np.concatenate([N, np.tile([0, 1.0, 0], (3 * len(add), 1))]), np.concatenate([UV, np.zeros((3 * len(add), 2))])); q.tags = None; it.collider = q
    print("  collision: %d triangles put back to where they were, the farthest by %.1f mm" % (moved, far * 1000))


def shrink(out, first=cb.shrink):
    mp = os.path.join(out, "map.json"); man = json.load(open(mp)); flat = [MAT[q].name for q in FLAT]; drop = set()
    for r in man["materials"]:
        if r["name"] in flat:
            for k in ("roughnessMap", "metallicMap", "occlusionMap"):
                drop.add(r.get(k) or ""); r[k] = ""
            r["roughness"] = 0.86; r["metallic"] = 0.0
    keep = {v for r in man["materials"] for v in r.values() if isinstance(v, str)}; json.dump(man, open(mp, "w"), separators=(",", ":"))
    for f in drop - {""} - keep:
        os.remove(os.path.join(out, f))
    return first(out)


G["lean_colliders"] = same_solids; cb.BACKUP2 = os.path.join(cb.ck.LANE, cb.SLUG, "backup", "forge-backstage.20261222_2333")
cb.paint_materials, cb.hook, cb.fill, cb.second_coat, cb.shrink = paint_materials, hook, fill, second_coat, shrink

if __name__ == "__main__":
    cb.ARGV = sys.argv; cb.DRY = "--dry" in sys.argv; cb.main()
