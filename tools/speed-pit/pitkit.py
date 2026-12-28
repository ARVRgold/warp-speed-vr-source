#!/usr/bin/env python3
"""pitkit - the shared kit for the floors of THE PIT (guide: /home/you/ashfall/campaign/speed/pit/PITKIT.md).

roomkit builds letters on a grid; a crawl is a string of rooms of very different heights and sections. Here every room is an outline (x, z)
with its own floor surface and its own ceiling surface, and it owns everything you see from inside it: walls, half of each door reveal, props.
So one room = one set of chunks, and the game may switch rooms off. Lamps, bounce light, furniture and textures come from roomkit (imported,
never changed). Units: meters, +x east, +y up, +z north, yaw clockwise from north."""
import contextlib
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SPEED = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(SPEED, "tools", "speed-maps"))
import roomkit as rk  # noqa: E402
from roomkit import mf, tg, nz, rgb, unit, unit_rows, smoothstep, colored, rod, octa, frame, look_rotation, translate, rot_x, rot_y, rot_z, shot  # noqa: E402,F401
from mapforge import prims  # noqa: E402

PIT = os.path.join(SPEED, "Assets", "StreamingAssets", "PlayableR23", "Pit")
LANE = os.path.expanduser("~/ashfall/campaign/speed/pit/floors")
rk.JOBS = 2
CELL = 2.5                                                                   # of the light probes


# =============================================================================================== outlines and surfaces
def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def ngon(cx, cz, r, n, turn=0.0, rz=None):
    rz = r if rz is None else rz; return [(cx + r * math.sin(math.radians(turn) + 2 * math.pi * i / n), cz + rz * math.cos(math.radians(turn) + 2 * math.pi * i / n)) for i in range(n)]


def area2(p):
    p = np.asarray(p, float); q = np.roll(p, -1, 0); return float(np.sum(p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]))


def inside(poly, X, Z):
    """Which points lie in an outline."""
    X, Z = np.asarray(X, float), np.asarray(Z, float); c = np.zeros(np.broadcast(X, Z).shape, bool); p = np.asarray(poly, float)
    for (x0, z0), (x1, z1) in zip(p, np.roll(p, -1, 0)):
        if z0 != z1:
            c ^= ((z0 > Z) != (z1 > Z)) & (X < (x1 - x0) * (Z - z0) / (z1 - z0) + x0)
    return c


def edge_distance(poly, X, Z):
    p = np.asarray(poly, float); best = np.full(np.broadcast(X, Z).shape, 1e9)
    for a, b in zip(p, np.roll(p, -1, 0)):
        d = b - a; t = np.clip(((X - a[0]) * d[0] + (Z - a[1]) * d[1]) / max(d @ d, 1e-12), 0, 1); best = np.minimum(best, np.hypot(X - a[0] - t * d[0], Z - a[1] - t * d[1]))
    return best


class Surface(object):
    """Height of a floor or a ceiling: f(x, z) -> meters above the room's floor level, straight between its creases.
    lines: creases as (a, b, c) with a x + b z = c; the mesh gets an edge along each of them."""
    def __init__(self, f, lines=(), flat=False, smooth=False):
        self.f, self.lines, self.flat, self.smooth = f, list(lines), flat, smooth

    def __call__(self, x, z):
        return np.asarray(self.f(np.asarray(x, float), np.asarray(z, float)), float)


def flat(h):
    return Surface(lambda x, z: np.zeros(np.broadcast(x, z).shape) + h, flat=True)


def across(axis, c, pts, smooth=False):
    """A section that stays the same along `axis` ('x' or 'z'): pts = [(distance from the middle line, height), ...] left to right.
    Barrel, slanted ceiling, trough and gable are all this."""
    p = np.asarray(pts, float); k = 1 if axis == "x" else 0; n = (0.0, 1.0) if k else (1.0, 0.0)
    return Surface(lambda x, z: np.interp((z if k else x) - c, p[:, 0], p[:, 1]), [(*n, c + q) for q in p[:, 0]], smooth=smooth)


def vault(axis, c, half, spring, top, n=8):
    """Barrel vault: walls up to `spring`, crown at `top`."""
    a = np.linspace(math.pi, 0, n + 1); return across(axis, c, [(half * math.cos(t), spring + (top - spring) * math.sin(t)) for t in a], smooth=True)


def slant(axis, c, half, low, high):
    """Lean-to ceiling: `low` on the west or south side, `high` on the other."""
    return across(axis, c, [(-half, low), (half, high)])


def along(axis, pts):
    """A profile along `axis`: pts = [(position, height), ...]: ramps, dips, rising ceilings."""
    p = np.asarray(pts, float); n = (1.0, 0.0) if axis == "x" else (0.0, 1.0)
    return Surface(lambda x, z: np.interp(x if axis == "x" else z, p[:, 0], p[:, 1]), [(*n, q) for q in p[:, 0]])


def cone(cx, cz, r0, h0, r1, h1, n=12, turn=0.0):
    """Tent or hopper: height h0 within r0 of the middle, h1 at r1 and beyond (n flat sides)."""
    A = np.radians(turn) + (np.arange(n) + 0.5) * 2 * np.pi / n

    def f(x, z):
        d = np.max([(x - cx) * math.sin(a) + (z - cz) * math.cos(a) for a in A], axis=0); return np.interp(d, [r0, r1], [h0, h1])
    return Surface(f, [(math.sin(a), math.cos(a), math.sin(a) * cx + math.cos(a) * cz + r) for a in A for r in (r0, r1)] + [(math.cos(a), -math.sin(a), math.cos(a) * cx - math.sin(a) * cz) for a in A + np.pi / n])


def cove(poly, low, high, width):
    """A ceiling that comes down to `low` at the walls: a slanted rim all round the room, any outline."""
    p = np.asarray(poly, float); p = p if area2(p) > 0 else p[::-1]; out = []
    for i in range(len(p)):
        a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]; d0, d1 = unit(b - a), unit(c - b); n = np.array([-d1[1], d1[0]]); out.append((n[0], n[1], float(n @ b) + width)); m = d1 - d0
        if np.linalg.norm(m) > 1e-3:
            m = unit(m); out.append((m[1], -m[0], float(m[1] * b[0] - m[0] * b[1])))
    return Surface(lambda x, z: np.interp(edge_distance(p, x, z), [0, width], [low, high]), out)


def switch(axis, at, first, then, soft=0.04):
    """One surface before `at`, another one after it, with an upright step between."""
    n = (1.0, 0.0) if axis == "x" else (0.0, 1.0)

    def f(x, z):
        t = np.clip(((x if axis == "x" else z) - at) / soft + 0.5, 0, 1); return first(x, z) * (1 - t) + then(x, z) * t
    return Surface(f, first.lines + then.lines + [(*n, at - soft / 2), (*n, at + soft / 2)], smooth=first.smooth or then.smooth)


def bump(x0, z0, x1, z1, h, base=0.0):
    """A flat-topped step in a floor (a stage): add it with plus()."""
    e = 0.02; return Surface(lambda x, z: base + h * np.clip(np.minimum(np.minimum(x - x0, x1 - x), np.minimum(z - z0, z1 - z)) / e + 0.5, 0, 1), [(1.0, 0.0, v + q) for v in (x0, x1) for q in (-e / 2, e / 2)] + [(0.0, 1.0, v + q) for v in (z0, z1) for q in (-e / 2, e / 2)])


def plus(a, b):
    return Surface(lambda x, z: a(x, z) + b(x, z), a.lines + b.lines, a.flat and b.flat, a.smooth or b.smooth)


# =============================================================================================== flat pieces with holes, cut along lines
def _split(T, line, eps=1e-6):
    a, b, c = line; T = np.asarray(T, float); d = T[:, :, 0] * a + T[:, :, 1] * b - c; d[np.abs(d) < eps] = 0; cut = (d.min(1) < 0) & (d.max(1) > 0)
    if not cut.any():
        return T
    out = [T[~cut]]; new = []
    for t, e in zip(T[cut], d[cut]):
        for sg in (1, -1):
            q = []
            for i in range(3):
                j = (i + 1) % 3
                if e[i] * sg >= 0:
                    q.append(t[i])
                if e[i] * e[j] < 0:
                    lo, hi = (i, j) if tuple(t[i]) < tuple(t[j]) else (j, i); w = e[lo] / (e[lo] - e[hi]); q.append(t[lo] + (t[hi] - t[lo]) * w)
            new += [(q[0], q[k], q[k + 1]) for k in range(1, len(q) - 1)]
    return np.concatenate(out + [np.array(new)])


def _loops(tri):
    """Outlines of a patch of triangles (vertex numbers)."""
    nxt = {}; have = {(a, b) for t in tri for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}
    for a, b in have:
        if (b, a) not in have:
            nxt.setdefault(a, []).append(b)
    out = []
    while nxt:
        s = next(iter(nxt)); loop = [s]; cur = nxt[s].pop()
        if not nxt[s]:
            del nxt[s]
        while cur != s:
            loop.append(cur)
            if cur not in nxt:
                return None
            n = nxt[cur].pop()
            if not nxt[cur]:
                del nxt[cur]
            cur = n
        out.append(loop)
    return out


def _strips(outer, holes):
    """Cuts any outline with holes into upright strips whose corners meet: more triangles than needed, but never a wrong one."""
    E = [(a, b) for lp in [outer] + holes for a, b in zip(lp, lp[1:] + lp[:1])]; us = sorted({round(p[0], 6) for lp in [outer] + holes for p in lp}); bands = []
    for u0, u1 in zip(us, us[1:]):
        if u1 - u0 < 1e-5:
            continue
        cr = []
        for a, b in E:
            (x0, y0), (x1, y1) = (a, b) if a[0] < b[0] else (b, a)
            if x0 <= u0 + 2e-6 and x1 >= u1 - 2e-6:
                f = lambda u: y0 + (y1 - y0) * min(max((u - x0) / (x1 - x0), 0.0), 1.0); cr.append((f((u0 + u1) / 2), f(u0), f(u1)))             # noqa: E731,B023
        cr.sort(); bands += [(u0, u1, lo[1], hi[1], lo[2], hi[2]) for lo, hi in zip(cr[::2], cr[1::2])]
    at = {}
    for u0, u1, a0, a1, b0, b1 in bands:
        at.setdefault(u0, set()).update((round(a0, 6), round(a1, 6))); at.setdefault(u1, set()).update((round(b0, 6), round(b1, 6)))
    for lp in [outer] + holes:
        for p in lp:
            at.setdefault(round(p[0], 6), set()).add(round(p[1], 6))
    tris = []
    for u0, u1, a0, a1, b0, b1 in bands:                                     # climb both sides like a ladder
        L, R = [[(u, v) for v in sorted(at[u]) if lo - 2e-6 <= v <= hi + 2e-6] for u, lo, hi in ((u0, a0, a1), (u1, b0, b1))]; i = j = 0
        while i < len(L) - 1 or j < len(R) - 1:
            if j == len(R) - 1 or (i < len(L) - 1 and L[i + 1][1] <= R[j + 1][1]):
                tris.append((L[i], R[j], L[i + 1])); i += 1
            else:
                tris.append((L[i], R[j], R[j + 1])); j += 1
    P, I = np.unique(np.array(tris).reshape(-1, 2), axis=0, return_inverse=True); return P, I.reshape(-1, 3)


def _cut(outer, holes):
    """prims.triangulate, checked: the triangles must cover the outline without its holes exactly once, else it is done in strips."""
    want = (abs(area2(np.array(outer))) - sum(abs(area2(np.array(h))) for h in holes)) / 2
    for way in (prims.triangulate, _strips):
        try:
            P, I = way(outer, holes)
        except (IndexError, ValueError):
            continue
        T = np.asarray(P, float)[I]; a = np.abs((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])).sum() / 2
        if abs(a - want) < 1e-3 + 1e-5 * want:
            return P, I
    raise SystemExit("an outline near %s with %d holes cannot be cut into triangles: move an opening a little" % (np.round(outer[0], 2), len(holes)))


def tessellate(outer, holes=(), lines=()):
    """Cuts an outline with holes along straight lines. Returns points (n, 2) and triangles; neighbors share their corners, so light and
    seams stay clean. Cells of the grid that nothing disturbs are two triangles."""
    outer = [tuple(p) for p in outer]
    P, I = _cut(outer, [list(map(tuple, h)) for h in holes]); T = P[I]; a = np.abs(np.cross(np.c_[T[:, 1] - T[:, 0], np.zeros(len(T))], np.c_[T[:, 2] - T[:, 0], np.zeros(len(T))])[:, 2]); T = T[a > 1e-9]
    if not len(lines):
        k, inv = np.unique(np.round(T.reshape(-1, 2), 6), axis=0, return_inverse=True); return k, inv.reshape(-1, 3)
    for l in lines:
        T = _split(T, l)
    a = np.abs((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])); T = T[a > 1e-8]
    key, inv = np.unique(np.round(T.reshape(-1, 2), 5), axis=0, return_inverse=True); I = inv.reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    pos = np.zeros((len(key), 2)); pos[inv.reshape(-1)] = T.reshape(-1, 2); L = np.array(lines, float); on = np.abs(pos @ L[:, :2].T - L[:, 2]) < 2e-5; ang = np.round(np.degrees(np.arctan2(L[:, 1], L[:, 0])) % 180, 2) % 180; node = np.zeros(len(pos), int)
    for g in np.unique(ang):
        node += on[:, ang == g].any(1)
    e = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); rim = np.zeros(len(pos), bool); rim[u[c == 1].ravel()] = True; keep = rim | (node >= 2)
    mid = pos[I].mean(1); sig = (mid @ L[:, :2].T > L[:, 2]); _, cell = np.unique(np.packbits(sig, axis=1), axis=0, return_inverse=True); cell = cell.reshape(-1); order = np.argsort(cell, kind="stable"); out = []
    for g in np.split(order, np.flatnonzero(np.diff(cell[order])) + 1):
        t = I[g]; loops = _loops([tuple(q) for q in t.tolist()])
        if loops is None:
            out += t.tolist(); continue
        lean = []
        for lp in loops:
            q = []
            for i, v in enumerate(lp):
                a, b = pos[lp[i - 1]], pos[lp[(i + 1) % len(lp)]]; d = pos[v]; cr = (d[0] - a[0]) * (b[1] - a[1]) - (d[1] - a[1]) * (b[0] - a[0])
                if keep[v] or abs(cr) > 1e-6:
                    q.append(v)
            if len(q) >= 3:
                lean.append(q)
        ar = [area2(pos[q]) for q in lean]
        if len(lean) == 1 and len(lean[0]) == 3:
            out.append(lean[0]); continue
        if len(lean) == 1 and len(lean[0]) == 4 and all(_turn(pos, lean[0], i) > 1e-7 for i in range(4)):
            a, b, c, d = lean[0]; s = int(round((pos[a].sum() + pos[c].sum()) * 0.8)) % 2; out += [(a, b, c), (a, c, d)] if s else [(a, b, d), (b, c, d)]; continue
        try:
            pos_l = [q for q, w in zip(lean, ar) if w > 0]; neg = [q for q, w in zip(lean, ar) if w < 0]; new = []
            for q in pos_l:
                hs = [h for h in neg if inside(pos[q], *pos[h].mean(0))]; pp, tt = prims.triangulate(pos[q].tolist(), [pos[h].tolist() for h in hs]); ids = {tuple(np.round(pos[v], 5)): v for v in sum([q] + hs, [])}; new += [[ids[tuple(np.round(pp[v], 5))] for v in r] for r in tt]
            A = lambda ts: sum(abs((pos[b][0] - pos[a][0]) * (pos[c][1] - pos[a][1]) - (pos[b][1] - pos[a][1]) * (pos[c][0] - pos[a][0])) for a, b, c in ts)                      # noqa: E731
            out += new if abs(A(new) - A(t.tolist())) < 1e-4 else t.tolist()
        except (KeyError, IndexError):
            out += t.tolist()
    out = np.array(out, int); T = pos[out]; a = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0]); out = out[np.abs(a) > 1e-8]; a = a[np.abs(a) > 1e-8]; out[a < 0] = out[a < 0][:, ::-1]
    k, inv = np.unique(out, return_inverse=True); return pos[k], inv.reshape(-1, 3)


def _turn(pos, q, i):
    a, b, c = pos[q[i - 1]], pos[q[i]], pos[q[(i + 1) % len(q)]]; return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])


# =============================================================================================== openings
def shape(kind, w, h, seed=1, rise=None, n=10):
    """Outline of an opening: across from -w/2 to w/2, up from 0 to h, starting at the lower left, over the top, to the lower right.
    rect, arch, round, hex (corners cut), ragged (kicked in), slot."""
    if kind == "arch":
        r = min(w / 2, h * 0.7) if rise is None else rise; return [(-w / 2, 0)] + [(-w / 2 * math.cos(t), h - r + r * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)] + [(w / 2, 0)]
    if kind == "round":
        n = max(n, 14); return [(-w / 2 * math.sin(t), h / 2 - h / 2 * math.cos(t)) for t in np.linspace(0.0, 2 * math.pi, n + 1)[:-1]]
    if kind == "hex":
        c = min(w, h) * 0.22; return [(-w / 2, 0), (-w / 2, h - c), (-w / 2 + c, h), (w / 2 - c, h), (w / 2, h - c), (w / 2, 0)]
    if kind == "octo":
        c = min(w, h) * 0.28; return [(-w / 2 + c, 0), (-w / 2, c), (-w / 2, h - c), (-w / 2 + c, h), (w / 2 - c, h), (w / 2, h - c), (w / 2, c), (w / 2 - c, 0)]
    if kind == "ragged":
        g = np.random.default_rng(seed); q = [(-w / 2, 0)]
        for t in np.linspace(0.06, math.pi - 0.06, 15):
            c, s = -math.cos(t), math.sin(t); m = max(abs(c), abs(s)) ** 0.55; k = g.uniform(0.90, 1.07) / m; q.append((c * k * w / 2, min(s * k, 1.12) * h * 0.96))
        return q + [(w / 2, 0)]
    return [(-w / 2, 0), (-w / 2, h), (w / 2, h), (w / 2, 0)]


class Room(object):
    def __init__(self, i, key, name, poly, y, h, roof, ground, wall, floor, ceil, light, level, amb, step, hero):
        self.i, self.key, self.name, self.y, self.h, self.light, self.level, self.amb, self.step, self.hero = i, key, name, float(y), float(h), light, level, amb, step, hero
        p = [tuple(map(float, q)) for q in poly]; self.poly = p if area2(p) > 0 else p[::-1]; self.roof = roof or flat(h); self.ground = ground or flat(0.0); self.wall, self.floor, self.ceil = wall, floor, ceil
        q = np.array(self.poly); self.lo, self.hi = q.min(0), q.max(0); self.openings, self.pits, self.lids, self.marks, self.see, self.boxes = [], [], [], {}, set(), None
        self.reveal = None

    def edge(self, i):
        a, b = np.array(self.poly[i]), np.array(self.poly[(i + 1) % len(self.poly)]); d = b - a; L = float(np.linalg.norm(d)); d = d / L; return a, d, L, np.array([-d[1], d[0]])      # the last one points into the room

    def grid(self, surf):
        s = self.step; return [(1.0, 0.0, v) for v in rk.lines(self.lo[0], self.hi[0], s)[1:-1]] + [(0.0, 1.0, v) for v in rk.lines(self.lo[1], self.hi[1], s)[1:-1]] + surf.lines


# =============================================================================================== the kit
from pitkit_props import Things  # noqa: E402
import pitkit_paint as paint  # noqa: E402


class Pit(Things, rk.Kit):
    def __init__(self, slug, title, script):
        super().__init__("track-pit-" + slug, title, script, creator="WARP SPEED", evidence=os.path.join(LANE, slug), grid=(0.0, 0.0, 1, 1))
        self.floor_slug = slug; self.stage = os.path.join(self.evidence, "build"); self.out = os.path.join(self.stage, "forge-" + slug); self.sky_file = "sky_pit.jpg"
        self.rooms, self.doors, self.order, self.cur, self.windows = {}, [], [], None, []
        self.plain_v = True; self.room_of, self._beams = {}, {}; self.gap = 0.25; self.tri_budget = 400000; self.chroma, self.contrast, self.shoulder = 0.86, 0.45, (0.80, 0.45); self.gain = (1.35, 1.7)
        self.frames = paint.Frames(); self.notes = []; self.R = np.random.default_rng(6); self.shots_ = []; self.levels = [0.0]; self.sheet_of, self.sbins, self.cbins = {}, {}, {}; self.room_tris = 24000; self.reports = []

    # ------------------------------------------------------------------------------------------- the plan
    def room(self, key, name, poly, h, y=0.0, roof=None, ground=None, wall=("brick", "#c9a45a"), floor=("concrete", "#a89a80"), ceil=("tin", "#7d7460"), light="#ffffff", level=0.6, amb=0.10, step=1.25, hero=""):
        """One room. poly: outline (x, z); h: height; roof, ground: Surface or None (flat). wall: (material, color) or bands from the floor up
        [(top, material, color), ...] with None as the last top. light: its color; amb: how much light its darkest corner keeps."""
        r = Room(len(self.order), key, name, poly, y, h, roof, ground, wall, floor, ceil, light, level, amb, step, hero); self.rooms[key] = r; self.order.append(key); return r

    def _near_edge(self, r, x, z, yaw, reach=1.2):
        """The wall of a room that an opening at (x, z), looking along yaw, goes through: (edge number, place along it)."""
        f = np.array([math.sin(math.radians(yaw)), math.cos(math.radians(yaw))]); best = None
        for i in range(len(r.poly)):
            a, d, L, n = r.edge(i); q = np.array([x, z]) - a; u = float(q @ d); dist = float(q @ n)
            if abs(abs(n @ f) - 1) < 1e-3 and -0.05 < u < L + 0.05 and abs(dist) < reach and (best is None or abs(dist) < best[2]):
                best = (i, u, abs(dist))
        if best is None:
            raise SystemExit("room %s has no wall near (%.2f, %.2f) that faces %.0f degrees" % (r.key, x, z, yaw))
        return best

    def door(self, a, b, x, z, yaw, w=2.2, h=2.6, kind="door_tin", y=None, form="rect", look=("tin", "#6a5a48"), **kw):
        """A way from room a into room b. (x, z): middle of the wall between them; yaw: from a into b. Only the opening is built: the leaf is a Prop."""
        ra, rb = self.rooms[a], self.rooms[b]; y = ra.y + float(ra.ground(x, z)) if y is None else y; f = (math.sin(math.radians(yaw)), math.cos(math.radians(yaw)))
        deep = 0.0
        for r, sg in ((ra, 1), (rb, -1)):
            i, u, dist = self._near_edge(r, x, z, yaw); deep = max(deep, dist); sh = shape(form, w, h, **kw); r.openings.append(dict(edge=i, u=u, y=y, shape=sh, depth=dist, back=None, look=look, floor=True, door=True, w=w, h=h, form=form))
        self.doors.append(dict(id="d%02d" % (len(self.doors) + 1), a=a, b=b, at=(x, y, z), yaw=float(yaw) % 360, w=w, h=h, kind=kind, f=f, deep=float(deep))); return self.doors[-1]

    def window(self, a, b, x, z, yaw, w, h, sill, form="rect", look=("tin", "#6a5a48"), bars=0, tint="#2a2420", **kw):
        """A hole to look through into another room (no way for a body: it gets bars, or put your own grille and collider in it)."""
        ra, rb = self.rooms[a], self.rooms[b]; y = ra.y + float(ra.ground(x, z)) + sill
        for r in (ra, rb):
            i, u, dist = self._near_edge(r, x, z, yaw); r.openings.append(dict(edge=i, u=u, y=y, shape=shape(form, w, h, **kw), depth=dist, back=None, look=look, floor=False, door=False, w=w, h=h, form=form))
        self.windows.append(dict(a=a, b=b, at=(x, y, z), yaw=yaw, w=w, h=h, bars=bars, tint=tint))

    def recess(self, key, x, z, yaw, w, h, depth, sill=0.0, form="rect", look=("tin", "#6a5a48"), back=None, floor=None, solid=True, **kw):
        """A niche, a drum, an alcove, a vent: an opening with a bottom. yaw looks out of the niche into the room. back, floor: (material, color)."""
        r = self.rooms[key]; i, u, dist = self._near_edge(r, x, z, yaw); a, d, L, n = r.edge(i); q = a + d * u; y = r.y + float(r.ground(*(q + n * 0.02))) + sill
        o = dict(edge=i, u=u, y=y, shape=shape(form, w, h, **kw), depth=float(depth), back=back or look, look=look, floor=floor or look, door=False, w=w, h=h, form=form, solid=solid); r.openings.append(o)
        return (float(q[0]), y, float(q[1])), (float(q[0] - n[0] * depth), y, float(q[1] - n[1] * depth))

    def pit(self, key, poly, depth, look=("tin", "#4a4038"), bottom=("concrete", "#3a342c")):
        """A hole in a room's floor with walls and a bottom."""
        r = self.rooms[key]; p = [tuple(map(float, q)) for q in poly]; r.pits.append(dict(poly=p if area2(p) > 0 else p[::-1], depth=float(depth), look=look, bottom=bottom))

    def skylight(self, key, poly, depth, look=("tin", "#4a4038"), top=("glow", "#ffffff"), energy=1.0):
        """A shaft in the ceiling, closed at its top by a lit pane (or by ("dark", None))."""
        r = self.rooms[key]; p = [tuple(map(float, q)) for q in poly]; r.lids.append(dict(poly=p if area2(p) > 0 else p[::-1], depth=float(depth), look=look, top=top, energy=energy))

    # ------------------------------------------------------------------------------------------- the shell
    def _skin(self, mesh, look, r, collide="mesh", solid=None):
        """A piece with a room surface: look = (material, color[, energy]). It gets fine shadows. solid: a leaner mesh to stand on."""
        if mesh is None or mesh.nt == 0 or look is None:
            return
        if collide:
            self.cbins.setdefault(look[0], []).append((solid if solid is not None else mesh).copy())
        if look[1] is not None:
            colored(mesh, rgb(look[1]) * (look[2] if len(look) > 2 else 1.0))
        self.sbins.setdefault((look[0], r.i), []).append(mesh)

    def _wall_bands(self, r):
        if isinstance(r.wall, tuple):
            return [(None, *r.wall)]
        return r.wall

    def _strip(self, pts, d3, L, closed, toward, far=None):
        """A band from a row of points into the depth d3 * L (or to the row `far`); its faces look toward the point `toward`."""
        far = far or [p + d3 * L for p in pts]
        P, I, UV, N = [], [], [], []; at = 0.0; n = len(pts); m = max(1, int(round(L / 1.0)))
        for k in range(n if closed else n - 1):
            a, b, a1, b1 = pts[k], pts[(k + 1) % n], far[k], far[(k + 1) % n]; e = b - a; w = float(np.linalg.norm(e))
            if w < 1e-5:
                continue
            nn = unit(np.cross(e, d3)); nn = nn if nn @ (toward - (a + b) / 2) > 0 else -nn
            for j in range(m):
                q0, q1 = j / m, (j + 1) / m; c = len(P); P += [a + (a1 - a) * q0, b + (b1 - b) * q0, b + (b1 - b) * q1, a + (a1 - a) * q1]; UV += [(at, L * j / m), (at + w, L * j / m), (at + w, L * (j + 1) / m), (at, L * (j + 1) / m)]; N += [nn] * 4
                I += [(c, c + 1, c + 2), (c, c + 2, c + 3)] if np.cross(e, d3) @ nn > 0 else [(c, c + 2, c + 1), (c, c + 3, c + 2)]
            at += w
        return mf.Mesh(np.array(P), np.array(I), np.array(N), np.array(UV)) if P else None

    def build_shell(self):
        for key in self.order:
            self._room_shell(self.rooms[key])
        for w in self.windows:
            self.into(w["a"]); r = self.cur; x, y, z = w["at"]
            with self.here(x, z, w["yaw"], y - r.y):
                self.block((0, w["h"] / 2, 0), (w["w"] + 0.1, w["h"] + 0.1, 0.12), "metal bars", "player")
                if w["bars"]:
                    self.bars((-w["w"] / 2, 0, 0), (w["w"] / 2, 0, 0), w["h"], w["w"] / (w["bars"] + 1), "iron")

    def snap(self, key, x, z, yaw, step=0.5, phase=0.5):
        """Moves a place along its wall so that an opening there sits exactly on the pattern of the wall (locker doors are `step` wide)."""
        r = self.rooms[key]; i, u, _ = self._near_edge(r, x, z, yaw); run = sum(r.edge(j)[2] for j in range(i)); a, d, L, n = r.edge(i); q = a + d * ((round((run + u) / step - phase) + phase) * step - run); return float(q[0]), float(q[1])

    def _surface_mesh(self, r, surf, outer, holes, up):
        """Floor (up) or ceiling of a room as a mesh, and a lean version of it to stand on."""
        out = []
        for lines in (r.grid(surf), surf.lines if surf.flat or not surf.smooth else r.grid(surf)):
            p, I = tessellate(outer, holes, lines); y = r.y + surf(p[:, 0], p[:, 1]); P = np.stack([p[:, 0], y, p[:, 1]], 1); I = I[:, ::-1] if up else I
            T = P[I]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); assert (fn[:, 1] * (1 if up else -1) > -1e-6).all(), "turned face in the %s of %s" % ("floor" if up else "ceiling", r.key)
            if surf.flat:
                m = mf.Mesh(P, I, np.tile([0, 1.0 if up else -1.0, 0], (len(P), 1)), p)
            else:                                                            # creases stay sharp unless the surface is smooth; steep parts measure along the slope
                Q = T.reshape(-1, 3); fn = unit_rows(fn); N = np.repeat(fn, 3, 0)
                if surf.smooth:                                              # round, but not over a sharp edge
                    big = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); at = {}
                    for t, tri in enumerate(I):
                        for v in tri:
                            at.setdefault(int(v), []).append(t)
                    N = np.array([unit(sum(big[q] for q in at[int(v)] if fn[q] @ fn[t] > 0.72)) for t, tri in enumerate(I) for v in tri])
                f = np.repeat(fn, 3, 0); ax = np.abs(f); u, v = Q[:, 0].copy(), Q[:, 2].copy(); sx, sz = ax[:, 0] > ax[:, 1], ax[:, 2] > ax[:, 1]; u[sx] = Q[sx, 1]; v[sz] = Q[sz, 1]
                m = mf.Mesh(Q, np.arange(len(Q)).reshape(-1, 3), N, np.stack([u, v], 1))
                k, idx, inv = np.unique(np.round(np.concatenate([m.P, m.N * 0.2, m.UV], 1) * 500).astype(np.int64), axis=0, return_index=True, return_inverse=True); m = mf.Mesh(m.P[idx], inv.reshape(-1, 3), m.N[idx], m.UV[idx])
            out.append(m)
        return out

    def _room_shell(self, r):
        up3 = np.array([0, 1.0, 0]); to3 = lambda q: np.array([q[0], 0.0, q[1]])                                              # noqa: E731
        fr, lean = self._surface_mesh(r, r.ground, r.poly, [p["poly"] for p in r.pits], True); self._skin(fr, r.floor, r, solid=lean)
        ce, lean = self._surface_mesh(r, r.roof, r.poly, [p["poly"] for p in r.lids], False); self._skin(ce, r.ceil, r, solid=lean); run = 0.0; bands = self._wall_bands(r)
        for i in range(len(r.poly)):
            a, d, L, n = r.edge(i); us = []
            for (p, q, c) in r.grid(r.ground) + r.grid(r.roof):
                k = p * d[0] + q * d[1]
                if abs(k) > 1e-6:
                    u = (c - p * a[0] - q * a[1]) / k
                    if 0.02 < u < L - 0.02:
                        us.append(round(float(u), 5))
            us = sorted(set(us)); at = lambda u: a + d * u; ops = sorted([o for o in r.openings if o["edge"] == i], key=lambda o: o["u"])       # noqa: E731
            lo = [(u, r.y + float(r.ground(*(at(u) + n * 1e-4)))) for u in [0.0] + us + [L]]; hi = [(u, r.y + float(r.roof(*(at(u) + n * 1e-4)))) for u in [0.0] + us + [L]]
            if max(h[1] - l[1] for h, l in zip(hi, lo)) < 0.02:              # a ceiling that comes down to the floor: no wall here
                run += L; continue
            base = lambda u: float(np.interp(u, [q[0] for q in lo], [q[1] for q in lo])); path = []; holes = []                               # noqa: E731
            rest = list(lo)
            for o in ops:
                sh = [(o["u"] + p, o["y"] + v) for p, v in o["shape"]]; u0, u1 = min(p[0] for p in sh), max(p[0] for p in sh); top = max(p[1] for p in sh)
                if u0 < 0.03 or u1 > L - 0.03:
                    raise SystemExit("room %s: an opening at (%.2f, %.2f) is wider than its wall" % (r.key, *at(o["u"])))
                if top > float(np.interp(o["u"], [q[0] for q in hi], [q[1] for q in hi])) - 0.02:
                    raise SystemExit("room %s: an opening at (%.2f, %.2f) is higher than its wall" % (r.key, *at(o["u"])))
                o["touch"] = min(p[1] for p in sh) <= base(o["u"]) + 0.02 and o["form"] not in ("round", "octo")
                if o["touch"]:
                    path += [q for q in rest if q[0] < sh[0][0] - 1e-4]; rest = [q for q in rest if q[0] > sh[-1][0] + 1e-4]; path += [(sh[0][0], base(sh[0][0]))] + sh[1:-1] + [(sh[-1][0], base(sh[-1][0]))]
                else:
                    holes.append(sh)
            out = path + rest + hi[::-1]; v0, v1 = min(q[1] for q in lo), max(q[1] for q in hi); vs = {round(r.y + float(v), 4) for v in np.arange(r.step, r.h + 4, r.step)} | {round(r.y + float(b[0]), 4) for b in bands if b[0] is not None}
            clean = [q for k, q in enumerate(out) if k == 0 or math.dist(q, out[k - 1]) > 1e-5]; lines = [(1.0, 0.0, u) for u in us] + [(0.0, 1.0, v) for v in sorted(vs) if v0 + 0.02 < v < v1 - 0.02]
            N = to3(n); O = to3(a); D = to3(d)
            for part, ls in ((0, lines), (1, ())):
                p, I = tessellate(clean, holes, ls); P = O + np.outer(p[:, 0], D) + np.outer(p[:, 1], up3); T = P[I]
                if np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0]) @ N < 0:
                    I = I[:, ::-1]
                if part == 0:
                    m = mf.Mesh(P, I, np.tile(N, (len(P), 1)), np.stack([run + p[:, 0], p[:, 1] - r.y], 1))
                else:
                    solid = mf.Mesh(P, I, np.tile(N, (len(P), 1)), p)
            mid = m.P[m.I][:, :, 1].mean(1) - r.y; b0 = -99.0
            for q, b in enumerate(bands):
                b1 = 99.0 if b[0] is None else b[0]; self._skin(m.select((mid > b0) & (mid <= b1)), b[1:], r, solid=solid if q == 0 else None, collide="mesh" if q == 0 else None); b0 = b1
            for o in ops:
                self._opening(r, o, O, D, N, base, run, [q[0] for q in lo[1:-1]])
            self._behind(r, O, D, N, L, ops, v0, v1); run += L
        for p in r.pits:
            q = np.array(p["poly"]); y = r.y + r.ground(q[:, 0], q[:, 1]); P = np.stack([q[:, 0], y, q[:, 1]], 1); c = P.mean(0); self._skin(self._strip(list(P), -up3, p["depth"], True, c), p["look"], r)
            u, I = tessellate(p["poly"], (), [(1.0, 0.0, v) for v in np.arange(math.floor(q[:, 0].min()), q[:, 0].max(), r.step)] + [(0.0, 1.0, v) for v in np.arange(math.floor(q[:, 1].min()), q[:, 1].max(), r.step)]); self._skin(mf.Mesh(np.stack([u[:, 0], np.full(len(u), y.min() - p["depth"]), u[:, 1]], 1), I[:, ::-1], np.tile(up3, (len(u), 1)), u), p["bottom"], r)
        for p in r.lids:
            q = np.array(p["poly"]); y = r.y + r.roof(q[:, 0], q[:, 1]); P = np.stack([q[:, 0], y, q[:, 1]], 1); c = P.mean(0); self._skin(self._strip(list(P), up3, p["depth"], True, c), p["look"], r); u, I = tessellate(p["poly"]); m = mf.Mesh(np.stack([u[:, 0], np.full(len(u), y.max() + p["depth"]), u[:, 1]], 1), I, np.tile(-up3, (len(u), 1)), u); self._skin(m, (p["top"][0], rgb(p["top"][1] or "#050408") * p["energy"]) if p["top"][0] == "glow" else p["top"], r)
        self._slabs(r)

    def _opening(self, r, o, O, D, N, base, run, creases=()):
        up3 = np.array([0, 1.0, 0]); sh = [(o["u"] + p, o["y"] + v) for p, v in o["shape"]]; at = lambda q: O + D * q[0] + up3 * q[1]                # noqa: E731
        sh = [(sh[0][0], base(sh[0][0]))] + sh[1:-1] + [(sh[-1][0], base(sh[-1][0]))] if o.get("touch") else sh; pts = [at(q) for q in sh]; dep = -N; L = o["depth"]; mid = np.mean(pts, 0) + dep * L / 2; far = None
        if o.get("touch"):                                                   # the threshold follows the floor; in a doorway it runs out level with the other side
            u0, u1 = sorted((sh[0][0], sh[-1][0])); low = [(u, base(u)) for u in creases if u0 + 1e-3 < u < u1 - 1e-3]; low = [sh[0]] + (low if sh[0][0] < sh[-1][0] else low[::-1]) + [sh[-1]]; out = [at((u, o["y"] if o["door"] else v)) + dep * L for u, v in low]; far = [out[0]] + [p + dep * L for p in pts[1:-1]] + [out[-1]]
            look = o["floor"] if isinstance(o["floor"], tuple) else r.floor; self._skin(self._strip([at(q) for q in low], dep, L, False, mid + up3 * 9, out), look, r); sh = sh + low[-2:0:-1]
        self._skin(self._strip(pts, dep, L, not o.get("touch"), mid, far), o["look"], r)
        if o["back"] is not None:
            u, I = tessellate(sh, (), [(0.0, 1.0, o["y"] + v) for v in np.arange(0.8, o["h"], 0.8)] if o["h"] > 1.2 else ()); P = O + np.outer(u[:, 0], D) + np.outer(u[:, 1], up3) + dep * L; T = P[I]; I = I if np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0]) @ N > 0 else I[:, ::-1]; self._skin(mf.Mesh(P, I, np.tile(N, (len(P), 1)), np.stack([run + u[:, 0], u[:, 1] - r.y], 1)), o["back"], r)

    def _behind(self, r, O, D, N, L, ops, v0, v1, thick=0.5):
        """Boxes behind a wall (players only): a face is one triangle thick, a body pushed into a corner must not come out behind it."""
        R = look_rotation(tuple(N), (0, 1, 0)); D2 = R[:3, 0] if hasattr(R, "shape") else D; del D2
        def put(u0, u1, a, b, t):
            if u1 - u0 > 0.05 and b - a > 0.05:
                c = O + D * (u0 + u1) / 2 - N * (t / 2 + 0.03); self.s.box_collider((c[0], (a + b) / 2, c[2]), (u1 - u0, b - a, t), rotation=R, name="wall", layer="player")
        u = 0.0
        for o in ops:
            a, b = o["u"] + min(p[0] for p in o["shape"]), o["u"] + max(p[0] for p in o["shape"]); t = min(p[1] for p in o["shape"]) + o["y"]; top = max(p[1] for p in o["shape"]) + o["y"]; dd = min(thick, max(0.12, o["depth"] - 0.05)) if o["door"] else 0.2
            put(u, a, v0, v1, dd); put(a, b, top, v1, dd); put(a, b, v0, t, dd); u = b
        put(u, L, v0, v1, thick if not ops else 0.2)

    def _slabs(self, r):
        lo, hi = r.lo, r.hi; c = (lo + hi) / 2; w = hi - lo; deep = min([0.0] + [-p["depth"] for p in r.pits]); q = np.array(r.poly); gx, gz = np.meshgrid(np.linspace(lo[0], hi[0], 25), np.linspace(lo[1], hi[1], 25)); g = float(min(r.ground(q[:, 0], q[:, 1]).min(), r.ground(gx, gz).min(), 0.0)); y = r.y + g + deep  # also a dip in the middle (TOY GRAVE: people floated over it)
        if not any(o is not r and o.y + 0.05 < y and o.lo[0] < hi[0] and o.hi[0] > lo[0] and o.lo[1] < hi[1] and o.hi[1] > lo[1] for o in self.rooms.values()):
            self.s.box_collider((c[0], y - 0.33, c[1]), (w[0], 0.55, w[1]), name="slab", layer="player")
        X, Z = np.meshgrid(np.linspace(lo[0], hi[0], 9), np.linspace(lo[1], hi[1], 9)); t = r.y + float(r.roof(X, Z).max()) + max([0.0] + [p["depth"] for p in r.lids]); self.s.box_collider((c[0], t + 0.30, c[1]), (w[0], 0.5, w[1]), name="slab", layer="player")

    # ------------------------------------------------------------------------------------------- placing things
    def into(self, key):
        """Everything placed from here on belongs to this room and is measured from its floor."""
        r = self.cur = self.rooms[key]; self.group = r.i; self.floor_y = r.y; self.clear = r.h; self.M = translate(0, r.y, 0); return r

    def gy(self, x, z):
        """Height of the room's floor surface at a place, above the room's own level."""
        return float(self.cur.ground(x, z))

    @property
    def beams(self):
        return self._beams.setdefault(self.group, [])

    @beams.setter
    def beams(self, v):
        self._beams = {}

    def flush(self):
        for (mat, col, grp), ms in self.bins.items():
            m = self.mat[mat]
            if col == "bbox":
                for q in ms:
                    self.s._mesh_box(q, m, 1, m.name, fit=True)
                col = None
            it = self.s.add(rk.sound_mesh(mf.concat(ms)), m, collide=col, shadows=False, two_sided=mat in self.two_sided); it.float_ok = 1 + grp; self.room_of[id(it)] = grp
        self.bins.clear()
        for (mat, grp), ms in self.sbins.items():
            it = self.s.add(mf.concat(ms), self.mat[mat], collide=None, shadows=False); it.float_ok = 1 + grp; self.room_of[id(it)] = grp; self.shell.add(id(it))
        for mat, ms in self.cbins.items():
            self.s.add(mf.concat(ms), self.mat[mat], collide="mesh", shadows=False, visible=False)
        self.sbins, self.cbins = {}, {}
        for grp, ms in self._beams.items():
            if ms:
                it = self.s.add(mf.concat(ms), self.mat["beam"], collide=None, shadows=False); it.float_ok = 1 + grp; self.room_of[id(it)] = grp
        self._beams = {}

    def T(self, name, mesh, tint=(1, 1, 1), collide=None, scale=1.0):
        """A part in a frame of black ink. name: its stuff (paint.STUFF); tint multiplies that color, a '#hex' replaces it."""
        c = rgb(tint) if isinstance(tint, str) else rgb(paint.STUFF[name][0]) * np.asarray(tint, float)
        self.inked(mesh, c, paint.STUFF[name][1], collide)

    def P(self, mesh, tint, collide=None, mat="trim"):
        self.inked(mesh, rgb(tint), "plain", collide) if mat == "trim" or mat == "plain" else self.B(mat, mesh, tint, collide)

    def inked(self, mesh, color, style="plain", collide=None):
        if mesh is None or mesh.nt == 0:
            return
        R, k = np.eye(3), 1.0
        if self.M is not None:
            k = float(np.linalg.norm(self.M[:3, 0])); R = self.M[:3, :3] / k
        if mesh.nt == 12 and mesh.nv == 24 and len((mesh.tags or {}).get("obbs") or ()) == 1:
            h = np.sort(np.asarray(mesh.tags["obbs"][0][2], float) * 2 * k)
            if h[1] < 0.085:
                mesh = rk.slim(mesh, 0.19); mesh.UV = np.float32(self.frames.skin.uv(("flat",), np.full(mesh.nv, 0.5), np.full(mesh.nv, 0.5)))
            else:
                mesh = self.frames.skinned(mesh, style, R, k)
        else:
            mesh = self.frames.skinned(mesh, style, R, k)
        mesh.C[:, :3] = np.float32(np.asarray(color) * 1.16); self.bins.setdefault(("trim", collide, self.group), []).append(self._in(mesh))

    # ------------------------------------------------------------------------------------------- marks
    def mark(self, name, x, z, yaw=0.0, y=None, up=None, loose=False):
        """A named place in the current room. Without y it stands on the floor below; up: that much above the room's level, look for the floor from
        there (balconies); y: exactly this height above the room's level (perches, ceilings). loose: may stand close to things (hidden places)."""
        p = self._pt((x, 0, z)); self.cur.marks[name] = dict(x=float(p[0]), z=float(p[2]), yaw=(float(yaw) + math.degrees(math.atan2(self.M[0, 2], self.M[2, 2]))) % 360, y=None if y is None else float(self._pt((x, y, z))[1]), up=up, loose=loose)

    def marks(self, name, rows, **kw):
        """name1, name2, ... from rows of (x, z, yaw)."""
        for i, q in enumerate(rows):
            self.mark("%s%d" % (name, i + 1), *q, **kw)

    def nook(self, key, x, z, yaw, tool, look=("tin", "#6a5a48"), color="#fff0c8", w=2.4, h=2.7, depth=1.5):
        """A quiet niche for a new tool: a framed poster, a lit place for the pedestal, marks `nook` and `poster`."""
        self.into(key); r = self.cur; p, b = self.recess(key, x, z, yaw, w, h, depth, look=look); y = p[1] - r.y; f = np.array([math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); s = np.array([f[2], 0, -f[0]])
        c = np.array([b[0], y, b[2]]); pw, ph = 1.30, 1.30; m = c + f * 0.06 + np.array([0, 1.62, 0])
        self.T("black", mf.box(pw + 0.20, ph + 0.20, 0.08).move(0, -ph / 2 - 0.10, 0).transform(frame(m, f)), "#8a7a9a"); self.quad("props", m, f, pw, ph, uv=self.cells_["poster_" + tool], off=0.055)
        for e in (-1, 1):                                                    # a lamp on each side of the poster, and one over the pedestal
            q = c + f * 0.25 + s * e * (w / 2 - 0.22) + np.array([0, 2.25, 0]); self.glow(octa(q, 0.07, 0.10), color, 1.1); self.halo(q, 0.42, color, 0.30, f)
        self.lamp(c + f * 0.75 + np.array([0, h - 0.12, 0]), color, 5.0, 6.5); self.light_beam(c + f * 0.72 + np.array([0, h - 0.06, 0]), c + f * 0.72, 0.16, 0.55, color, 0.16)
        q = c + f * 0.72; self.mark("nook", q[0], q[2], yaw, loose=True); self.mark("poster", m[0], m[2], yaw, y=float(m[1]))

    def pick(self, x, y, z, yaw):
        """A hidden guitar pick: a place, nothing else (the pick is a Prop)."""
        self.mark("pick", x, z, yaw, y=y)

    def view(self, name, room, pos, look, fov=90):
        """A picture from (x, height above the room's level, z) toward another such point."""
        r = self.rooms[room]; q = shot(name, (pos[0], pos[1] + r.y, pos[2]), (look[0], look[1] + r.y, look[2]), fov); q["room"] = room; self.shots_.append(q)


from pitkit_run import run  # noqa: E402,F401
