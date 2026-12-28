"""build_floor4_air - what floor 4 of THE PIT needs beyond the kit: rooms without walls and ceilings, a sky for every room, and checks for islands.

Each room is a flight space (a box) with unseen walls for the player. What is far away (sky, city, clouds, the tower) lies in a second "room" of its own,
s01 .. s10: a thin plate under the room, which the game shows together with it (PitFloor.Linked: no door between them, and they touch) and with no other."""
import json
import math
import os

import numpy as np

import pitkit as pk
import pitkit_nav
import pitkit_run as pr
import roomkit as rk
from pitkit import mf, rgb, unit  # noqa: F401
from mapforge.raycast import BVH

STAND = ("start", "foe", "item", "exit", "climb", "top", "gap", "land", "gloves", "pack", "wings", "deck", "builder", "wall", "step", "speaker", "gate", "up", "goal", "perch", "plug", "mast", "socket", "dish", "stage", "kit", "crowd", "isle", "awning", "edge", "cover", "ramp", "patch", "button", "jump", "gun", "range", "axe", "crate", "back", "grid", "buttonstand", "poster", "tank")


# =============================================================================================== light of the open air: it changes with the height
def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def moods(y):
    """How much night, cloud and dawn there is at a height: three weights that add up to one."""
    c = smooth(24, 46, y); d = smooth(60, 72, y); return np.stack([1 - c, c - d, d], -1)


MOON, SUN = unit((-0.45, 0.80, -0.40)), unit((0.62, 0.42, -0.66))            # where the light comes from
MOON_E, HAZE_E, SUN_E = np.array([0.16, 0.24, 0.46]), np.array([0.34, 0.27, 0.46]), np.array([1.05, 0.62, 0.34])
UP = np.array([[0.10, 0.13, 0.32], [0.34, 0.27, 0.52], [0.42, 0.44, 0.66]])
RIM = np.array([[0.30, 0.17, 0.22], [0.62, 0.42, 0.52], [0.86, 0.42, 0.50]])
LOW = np.array([[0.26, 0.15, 0.10], [0.46, 0.38, 0.56], [0.78, 0.50, 0.56]])


def sky_light(d, y):
    m = moods(y); u = np.clip(d[:, 1:2], -1, 1); a = np.clip(np.abs(u), 0, 1) ** 0.7; far = m @ RIM; return np.where(u > 0, far * (1 - a) + (m @ UP) * a, far * (1 - a) + (m @ LOW) * a)


class AirBake(rk.Bake):
    def direct(self, P, N):
        E = super().direct(P, N); O = P + N * 0.06; m = moods(P[:, 1])
        for L, e, w in ((MOON, MOON_E, m[:, 0]), (MOON, HAZE_E, m[:, 1]), (SUN, SUN_E, m[:, 2])):
            f = np.flatnonzero((N @ L > 0.02) & (w > 0.02))
            if len(f):
                E[f] += e * ((N[f] @ L) * w[f] * ~np.asarray(self.bvh.occluded(O[f], np.broadcast_to(L, (len(f), 3)), 300.0)))[:, None]
        return E

    def gather(self, P, N, n, seed=0):
        t, b = rk._basis(N); D = rk._dirs(n, seed); O = P + N * 0.06; out = np.zeros((len(P), 3))
        for q in D:
            d = t * q[0] + b * q[1] + N * q[2]; _, tri, _, _ = self.bvh.intersect(O, d, 300.0); hit = np.asarray(tri) >= 0; out += np.where(hit[:, None], self.rad[np.maximum(tri, 0)], sky_light(d, P[:, 1]))
        return out / n


# =============================================================================================== the kit in the open air
class Air(pk.Pit):
    def air(self, key, name, box, y, low, high, light="#ffffff", amb=("#4a58a0", 0.30), hero="", see=()):
        """One room: box (x0, z0, x1, z1); y: level where you come in; low, high: the flight space, measured from there."""
        r = self.room(key, name, pk.rect(*box), high, y=y, light=light, level=0.7, amb=amb, step=2.0, hero=hero); r.low = float(low); r.far = None; return r

    def skies(self):
        for key in [q for q in self.order]:
            r = self.rooms[key]; s = self.room("s" + key, "SKY", r.poly, 0.1, y=r.y + r.low - 0.16, amb=0.5); s.low = 0.0; s.far = key; r.sky = s.key; r.see = {s.key} | {q for q in (self.order[r.i - 1] if r.i else None, self.order[r.i + 1] if r.i + 1 < len(self.real) else None) if q}; s.see = set()

    @property
    def real(self):
        return [q for q in self.order if not q.startswith("s")]

    def _room_shell(self, r):
        if r.far:
            return
        lo, hi, y0, y1 = r.lo, r.hi, r.y + r.low - 14.0, r.y + r.h; my = [d for d in self.doors if r.key in (d["a"], d["b"])]; box = lambda a, b: self.s.box_collider(tuple((np.array(a) + b) / 2), tuple(np.array(b, float) - a), name="wall", layer="player")                                              # noqa: E731
        for ax in (0, 1):
            for side in (0, 1):
                w = (lo, hi)[side][ax] + (0.13 if side else -0.13); o = 1 - ax; u0, u1 = lo[o] - 0.2, hi[o] + 0.2; at = lambda u, v, t: (w + t, v, u) if ax == 0 else (u, v, w + t)                                                                              # noqa: E731,B023
                own = sorted([d for d in my if abs((d["at"][0], d["at"][2])[ax] - w) < 0.9 and abs(d["f"][ax]) > 0.5], key=lambda d: (d["at"][0], d["at"][2])[o]); u = u0
                for d in own:
                    c, h = (d["at"][0], d["at"][2])[o], d["w"] / 2; box(at(u, y0, -0.1), at(c - h, y1, 0.1)); box(at(c - h, y0, -0.1), at(c + h, d["at"][1] - 0.35, 0.1)); box(at(c - h, d["at"][1] + d["h"], -0.1), at(c + h, y1, 0.1)); u = c + h
                box(at(u, y0, -0.1), at(u1, y1, 0.1))
        box((lo[0] - 0.3, y1, lo[1] - 0.3), (hi[0] + 0.3, y1 + 0.5, hi[1] + 0.3))

    def far(self, key):
        """From here on: the picture behind a room (drawn with it, never solid)."""
        r = self.cur = self.rooms["s" + key]; self.group = r.i; self.floor_y = 0.0; self.clear = 99.0; self.M = np.eye(4); return self.rooms[key]

    trim_sky = True                                                          # not where a sky or a strip moves (levels 8 and 9): there it is seen from other sides too

    def tidy(self):
        if self.trim_sky:
            Air.unseen(self)
        super().tidy()

    def unseen(self, out=14.0):
        """A sky is only ever seen from inside its own room (and out meters around it): drop its one-sided triangles that turn their back to every corner of that room; the game never draws them."""
        two = {self.mat[q].name for q in self.two_sided if q in self.mat} | {"decal"}; n0 = n1 = 0
        for it in self.s.items:
            q = self.room_of.get(id(it)); r = None if q is None else self.rooms[self.order[q]]
            if r is None or not it.visible or it.collide or not r.far or not it.mesh.nt:
                continue
            n0 += it.mesh.nt
            if self.s.mats[it.mat].name not in two:
                v = self.rooms[r.far]; C = np.array([(x, y, z) for x in (v.lo[0] - out, v.hi[0] + out) for y in (v.y + v.low - out, v.y + v.h + out) for z in (v.lo[1] - out, v.hi[1] + out)]); T = it.mesh.P[it.mesh.I].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); see = ((n @ C.T) - (n * T[:, 0]).sum(1)[:, None]).max(1) > 0; it.mesh = it.mesh.select(see) if see.any() and not see.all() else it.mesh
            n1 += it.mesh.nt
        print("  skies: %d -> %d triangles the game draws" % (n0, n1))

    def spot(self, name, x, z, yaw=0.0, y=0.0, **kw):
        """A mark on whatever lies under the height y (above the room's level)."""
        self.mark(name, x, z, yaw, up=y + 1.2, **kw)

    def spots(self, name, rows, **kw):
        for i, (x, y, z, yaw) in enumerate(rows):
            self.spot("%s%d" % (name, i + 1), x, z, yaw, y, **kw)

    def airs(self, name, rows):
        """Marks in the air: x, y (above the room's level), z, yaw."""
        for i, (x, y, z, yaw) in enumerate(rows):
            self.mark("%s%d" % (name, i + 1), x, z, yaw, y=y)


# =============================================================================================== checks for islands
def in_box(k, P):
    """Which points lie inside a solid box (nobody stands there, although no ray finds a wall)."""
    from mapforge.mapdata import _box_tris  # noqa: F401
    hit = np.zeros(len(P), bool)
    for b in k.s.boxes:
        if b.get("sourceLayer", 1) != 1:
            continue
        x, y, z, w = b.get("rotation") or (0, 0, 0, 1); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); hit |= (np.abs((P - np.array(b["center"])) @ R) < np.array(b["size"]) / 2 + 0.18).all(1)
    return hit


def grounds(k, key, step=0.5):
    """Every place in a room where somebody can stand: points, and which of them hang together on foot."""
    r = k.rooms[key]; g = lambda a, b: np.arange(math.ceil((a + 0.1) / step), math.floor((b - 0.1) / step) + 1) * step                                # noqa: E731
    X, Z = (q.ravel() for q in np.meshgrid(g(r.lo[0], r.hi[0]), g(r.lo[1], r.hi[1]), indexing="ij")); y = np.full(len(X), r.y + r.h - 0.05); live = np.ones(len(X), bool); P = []
    for _ in range(8):
        j = np.flatnonzero(live)
        if not len(j):
            break
        t, tri = pr.cast(k.bvh, np.stack([X[j], y[j], Z[j]], 1), pr.DOWN, 90.0); ok = tri >= 0; live[j[~ok]] = False; j, t, tri = j[ok], t[ok], tri[ok]; T = k.solid[tri]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = np.abs(n[:, 1]) / np.maximum(np.linalg.norm(n, axis=1), 1e-9); yy = y[j] - t; q = n > 0.72; P.append(np.stack([X[j[q]], yy[q], Z[j[q]]], 1)); y[j] = yy - 0.05; live[j] = y[j] > r.y + r.low - 2
    P = np.concatenate(P); t, _ = pr.cast(k.bvh, P + [0, 0.12, 0], pr.UP, 20.0); P = P[t > 1.35]; P = P[pr.ring_clear(k.bvh, P, 0.26, (0.55, 1.0), 8) > 0.23]; P = P[~in_box(k, P + [0, 0.75, 0])]; ix = np.round(P[:, [0, 2]] / step).astype(int); cell = {}
    for i, q in enumerate(map(tuple, ix)):
        cell.setdefault(q, []).append(i)
    A, B = [], []
    for (a, b), v in cell.items():
        for q in ((a + 1, b), (a, b + 1)):
            for j in cell.get(q, ()):
                [(A.append(i), B.append(j)) for i in v if abs(P[i, 1] - P[j, 1]) <= 0.46]
    up = list(range(len(P)))

    def root(i):
        while up[i] != i:
            up[i] = up[up[i]]; i = up[i]
        return i
    for a, b in zip(A, B):
        a, b = root(a), root(b); up[a] = b
    return P, np.unique([root(i) for i in range(len(P))], return_inverse=True)[1]


def check_walk(k, out):
    k.isles = {}; bad, say = [], []
    for key in k.real:
        P, own = grounds(k, key); k.isles[key] = (P, own); r = k.rooms[key]; size = np.bincount(own) * 0.25; home = None; feet = []
        for n, m in r.marks.items():
            if n.rstrip("0123456789") not in STAND or m["y"] is not None:
                continue
            d = np.linalg.norm(P - np.array(m["at"]), axis=1); i = int(np.argmin(d))
            if d[i] > 0.9:
                bad.append("%s %s: nowhere to stand (%.1f, %.1f, %.1f)" % (key, n, *m["at"])); continue
            if size[own[i]] < 1.4:
                bad.append("%s %s: only %.1f square meters" % (key, n, size[own[i]]))
            home = own[i] if n == "start1" else home; feet.append((n, own[i]))
        far = sorted({o for _, o in feet} - {home}); say.append("%s %.0f m2" % (key, len(P) * 0.25) + ("" if not far else " +%d islands (%s)" % (len(far), " ".join(next(n for n, o in feet if o == f) for f in far))) + ("" if dict(feet).get("exit") == home else " (exit only by hand or wing)"))
    out(not bad, "every place to stand is one, islands too", "; ".join(bad) or ", ".join(say)); return not bad


def check_sealed(k, out):
    """Unseen walls round every room: rays from its middle to all sides must end on them, but for the doors."""
    from mapforge.mapdata import _box_tris
    T = BVH(np.concatenate([_box_tris(b).astype(np.float32) for b in k.s.boxes if b.get("sourceLayer", 1) != 1])); g = np.random.default_rng(1); bad = []
    for key in k.real:
        r = k.rooms[key]; n = 4000; O = np.stack([g.uniform(r.lo[0] + 1, r.hi[0] - 1, n), g.uniform(r.y + r.low, r.y + r.h - 1, n), g.uniform(r.lo[1] + 1, r.hi[1] - 1, n)], 1); a = g.uniform(0, 2 * math.pi, n); D = np.stack([np.cos(a), np.zeros(n), np.sin(a)], 1); t, tri = pr.cast(T, O, D, 200.0); e = O + D * t[:, None]; miss = (e[:, 0] < r.lo[0] - 0.6) | (e[:, 0] > r.hi[0] + 0.6) | (e[:, 2] < r.lo[1] - 0.6) | (e[:, 2] > r.hi[1] + 0.6)
        for d in k.doors:
            if key in (d["a"], d["b"]):
                c = np.array(d["at"]); u = O + D * (((c - O) * [d["f"][0], 0, d["f"][1]]).sum(1) / np.where(abs(D @ [d["f"][0], 0, d["f"][1]]) < 1e-6, 1e-6, D @ [d["f"][0], 0, d["f"][1]]))[:, None]; miss &= ~((np.linalg.norm((u - c)[:, [0, 2]], axis=1) < d["w"] / 2 + 0.5) & (O[:, 1] > c[1] - 0.6) & (O[:, 1] < c[1] + d["h"] + 0.2))
        if miss.any():
            bad.append("%s %d of %d" % (key, miss.sum(), n))
    out(not bad, "nobody flies out of a room", ", ".join(bad) or "unseen walls on all sides"); return not bad


def check_backs(k, out, n=500):
    """From every place to stand: is the back of a one sided face seen?"""
    g = np.random.default_rng(1); D = rk.unit_rows(g.normal(size=(n, 3))); back_, looks = [], 0; two = {k.mat[q].name for q in k.two_sided if q in k.mat} | {k.mat["glow"].name}
    for key in k.real:
        r = k.rooms[key]; own = {r.i} | {k.rooms[q].i for q in r.see}; vis = [it for it in k.s.items if it.visible and k.room_of[id(it)] in own and k.s.mats[it.mat].name not in {k.mat[q].name for q in ("beam", "decal")}]
        if not vis:
            continue
        T = np.concatenate([it.mesh.P[it.mesh.I] for it in vis]).astype(np.float32); eye = BVH(T); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).astype(float); name = np.concatenate([np.full(it.mesh.nt, j) for j, it in enumerate(vis)]); soft = np.array([k.s.mats[it.mat].name in two for it in vis])[name]
        P, _ = k.isles[key]; P = P[np.min([pr.cast(k.bvh, P + [a, 0.12, b], pr.UP, 20.0)[0] for a in (-0.2, 0.2) for b in (-0.2, 0.2)], 0) > 1.75]; S = P[g.choice(len(P), min(40, len(P)), False)]; O = np.repeat(S + [0, 1.6, 0], n, 0); d = np.tile(D, (len(S), 1)); t, tri = pr.cast(eye, O, d, 190.0); q = np.maximum(tri, 0); back = (tri >= 0) & ((N[q] * d).sum(1) > 0) & (np.linalg.norm(N[q], axis=1) > 1e-6) & ~soft[q]; looks += len(O); w = np.flatnonzero(back)
        if len(w) > 0.002 * len(O):
            c = O[w] + d[w] * t[w][:, None]; _, j, cnt = np.unique(np.round(c / 0.6).astype(int), axis=0, return_index=True, return_counts=True); b = int(np.argmax(cnt)); i = w[j[b]]; back_.append("%s back of %s seen %d times, most at (%.1f, %.1f, %.1f)" % (key, k.s.mats[vis[name[tri[i]]].mat].name, len(w), *c[j[b]]))
        k.see_check = True
    out(not back_, "no backs of things", "; ".join(back_) or "%d looks" % looks); return not back_


def nav_check(d, out):
    """What the game's walking grid makes of it (pitkit_nav measures like PitNav.cs): every mark that somebody stands on must have a place on it, islands as well."""
    v = pitkit_nav.Nav(d); p = v.pit; bad, say = [], []; R = np.zeros(v.h.shape, bool)
    for r in p["rooms"]:
        if r["id"].startswith("s"):
            continue
        M = p["marks"][r["id"]]; on = set(); joined = v.flood(v.node(M["start1"])) if v.node(M["start1"]) else set(); isles = 0
        for n, m in M.items():
            if n.rstrip("0123456789") not in STAND or n in p.get("inair", {}).get(r["id"], ()):
                continue
            q = v.node(m, 0.9)
            if q is None:
                x, z = (int((m[a] - v.o[a]) // pitkit_nav.CELL) for a in (0, 2)); near = [(i, j, l) for i in range(x - 1, x + 2) for j in range(z - 1, z + 2) for l in (0, 1) if 0 <= i < v.wide and 0 <= j < v.deep and abs(v.h[i, j, l] - m[1]) < 0.9]; q = near[0] if near else None
            if q is None:
                bad.append("%s %s (%.1f, %.1f, %.1f)" % (r["id"], n, *m[:3])); continue
            if q not in joined and q not in on:
                on |= v.flood(q); isles += 1
        on |= joined; have = int((~np.isnan(v.h[v.room == p["rooms"].index(r)])).sum()); say.append("%s %d%s" % (r["id"], have, " +%d" % isles if isles else "")); R[tuple(np.array(list(on)).T)] = True if on else R[tuple(np.array(list(on)).T)]
    out(not bad, "the game's walking grid knows every place (PitNav)", ("not on the grid: " + ", ".join(bad)) if bad else "%d places to stand; per room, + islands: %s" % (v.nodes, ", ".join(say))); v.on = R; return not bad


# =============================================================================================== light in the air, pictures
def probes(k, bake, cell=2.5):
    real = [k.rooms[q] for q in k.real]; lo = np.array([min(r.lo[0] for r in real), min(r.y + r.low for r in real), min(r.lo[1] for r in real)]) - 0.01; hi = np.array([max(r.hi[0] for r in real), max(r.y + r.h for r in real), max(r.hi[1] for r in real)]); size = np.ceil((hi - lo) / cell).astype(int); out = np.zeros((int(np.prod(size)), 3)); D6 = np.concatenate([np.eye(3), -np.eye(3)]); stat = {}

    def light(P, r):
        E = np.stack([k.grade(k.gain[0] * bake.direct(P, np.tile(d, (len(P), 1))) + k.gain[1] * bake.gather(P, np.tile(d, (len(P), 1)), 12, 2) + r.amb) for d in D6], 1); o = np.argsort(-(E @ pr.LUM), 1)[:, :3]; return np.take_along_axis(E, o[..., None], 1).mean(1)
    G = np.stack(np.meshgrid(*[np.arange(n) for n in size], indexing="ij"), -1).reshape(-1, 3); C = lo + (G + 0.5) * cell
    for r in real:
        q = np.flatnonzero((C[:, 0] > r.lo[0] - cell) & (C[:, 0] < r.hi[0] + cell) & (C[:, 1] > r.y + r.low - cell) & (C[:, 1] < r.y + r.h + cell) & (C[:, 2] > r.lo[1] - cell) & (C[:, 2] < r.hi[1] + cell)); q = q[out[q].sum(1) == 0]; coarse = r.h - r.low > 34
        if coarse:                                                           # huge rooms: every second cell, the others between them
            e = q[(G[q] % 2 == 0).all(1)]; out[e] = light(C[e], r); rest = np.setdiff1d(q, e); g = G[rest] // 2 * 2; out[rest] = out[np.ravel_multi_index(g.T, size)]; lost = rest[out[rest].sum(1) == 0]; out[lost] = light(C[lost], r) if len(lost) else 0
        else:
            out[q] = light(C[q], r)
        P, own = k.isles[r.key]; S = P[np.random.default_rng(2).choice(len(P), min(220, len(P)), False)] + [0, 1.2, 0]; E = light(S, r); m = E.max(1); stat[r.key] = (E.mean(0), float(m.mean()), float(np.quantile(m, 0.03)), float(m.max()), S[np.argmin(m)] - [0, 1.2, 0]); r.shine = stat[r.key]
    for q in k.order:
        if q not in stat:
            stat[q] = (np.ones(3), 0.8, 0.5, 1.0, np.zeros(3))
    G = out.reshape(*size, 3); H = G.sum(-1) > 0
    for _ in range(3):                                                       # a little way into the empty air between the rooms
        s, n = np.zeros_like(G), np.zeros(H.shape)
        for ax in range(3):
            for d in (1, -1):
                q = np.roll(H, d, ax).copy(); e = [slice(None)] * 3; e[ax] = 0 if d == 1 else -1; q[tuple(e)] = False; s += np.roll(G, d, ax) * q[..., None]; n += q
        new = ~H & (n > 0); G[new] = s[new] / n[new][:, None]; H |= new
    return (np.clip(G, 0, 1) * 255 + 0.5).astype(np.uint8), lo, size, stat


class RoomLook(rk.Look):
    """Draws what the game draws: the room you are in, its sky, and the rooms next door (not for pictures whose name ends with x: all doors shut)."""
    def __init__(self, kit):
        super().__init__(kit); p = json.load(open(os.path.join(kit.out, "pit.json"))); self.of = {r["id"]: r["chunks"] for r in p["rooms"]}; self.sees = {r["id"]: r["see"] for r in p["rooms"]}; md = self.md; at = 0; own = []
        for i, c in enumerate(md.chunk_info):
            if c["visible"]:
                own.append(np.full(c["nt"], i))
        self.own = np.concatenate(own); self.see_thru = np.array([r["transparency"] == 1 for r in self.rows])[md.tri_mat]; self.now = None; del at

    def room(self, key, near=True):
        if self.now == (key, near):
            return
        self.now = (key, near); on = np.isin(self.own, [c for q in [key] + (self.sees[key] if near else [q for q in self.sees[key] if q[0] == "s"]) for c in self.of[q]]); md = self.md; a, b = on & ~self.see_thru, on & self.see_thru; self.I0, self.I1, self.m0 = md.I[a], md.I[b], md.tri_mat[a]; self.b0 = BVH(md.P[self.I0]); self.b1 = BVH(md.P[self.I1]) if b.any() else None

    def sample(self, name, uv, lod):
        return super().sample(name, uv, np.minimum(lod * 0.12, 0.004) if "pit4_" in name else lod)


def draw_part(k, q):
    from PIL import Image
    todo = json.load(open(os.path.join(k.stage, "shots.json"))); lk = RoomLook(k); mine = sorted(todo["shots"], key=lambda s: s["room"])[q::todo["jobs"]]
    for sh in mine:
        lk.room(sh["room"], not sh["name"].endswith("x")); Image.fromarray((lk.render(sh, int(sh["width"] * todo["scale"]), int(sh["height"] * todo["scale"])) * 255 + 0.5).astype(np.uint8)).save(os.path.join(k.previews, sh["name"] + ".png"))


# =============================================================================================== taught to the kit
def teach(k):
    tidy, settle = rk.Kit.tidy, rk.Kit.settle

    def per_sky(f, skies):
        """The skies overlap each other in the world (all show the same town) but are never drawn together: look at each one alone."""
        def g(self, *a, **kw):
            of = {id(it): self.room_of.get(id(it), 0) for it in self.s.items if it.visible}; keep = [it for it in self.s.items if it.visible]; n = len(self.real); out = None; soft = {self.mat[q].name for q in self.unlit | {"decal"} | self.two_sided if q in self.mat}
            for q in [None] + (list(range(n, len(self.order))) if skies else []):
                for it in keep:
                    it.visible = of[id(it)] < n if q is None else of[id(it)] == q
                if q is not None:                                            # tidy wants at least one solid thing to look at
                    min((it for it in keep if of[id(it)] < n and self.s.mats[it.mat].name not in soft), key=lambda it: it.mesh.nt).visible = True
                out = f(self, *a, **kw) if any(it.visible for it in keep) else out
            for it in keep:
                it.visible = True
            return out
        return g
    rk.Kit.tidy, rk.Kit.settle = per_sky(tidy, True), per_sky(settle, False); resolve, plan_, json_, ghosts = pr.resolve_marks, pr.draw_plan, pr.pit_json, []

    def resolve2(k):
        order = k.order; k.order = k.real; n, bad = resolve(k); k.order = order; bad = [b for b in bad if "headroom" not in b or True]
        for q in order:
            r = k.rooms[q]
            if r.far:
                m = k.rooms[r.far].marks["start1"]; r.marks = {"start%d" % i: dict(at=(m["at"][0], r.y, m["at"][2]), yaw=0.0, x=m["x"], z=m["z"], y=r.y, up=None, loose=True) for i in range(1, 5)}
        for a, b in zip(order[:-1], order[1:]):                              # the kit wants a door from each room to the next one: none leads to a sky
            if b[0] == "s":
                ghosts.append(dict(id="", a=a, b=b, w=9, h=9)); k.doors.append(ghosts[-1])
        return n, bad

    def plan2(k, path):
        [k.doors.remove(g) for g in ghosts]; ghosts.clear(); keep = k.rooms; k.rooms = {q: r for q, r in keep.items() if not r.far}; plan_(k, path); k.rooms = keep

    def json2(k, out, chunks, bake):
        doc, stat = json_(k, out, chunks, bake); air = {}
        for r in doc["rooms"]:
            q = k.rooms[r["id"]]
            if not q.far:
                r["boxes"][0][1], r["boxes"][0][4] = round(q.y + q.low, 2), round(q.y + q.h, 2); air[r["id"]] = [n for n, m in q.marks.items() if m["y"] is not None]
            else:
                r["see"] = [q.far]                                           # whoever falls through the plate of the sky still sees the room he falls from
        doc["inair"] = air; json.dump(doc, open(os.path.join(out, "pit.json"), "w"), separators=(",", ":")); return doc, stat
    pr.resolve_marks, pr.draw_plan, pr.pit_json, pr.check_walk, pr.check_sealed, pr.check_slits, pr.find_see, pr.probes, pr.draw_part, pitkit_nav.check, rk.Bake = resolve2, plan2, json2, check_walk, check_sealed, check_backs, lambda k: None, probes, draw_part, nav_check, AirBake
