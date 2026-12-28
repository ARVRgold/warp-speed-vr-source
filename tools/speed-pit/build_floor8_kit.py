"""build_floor8_kit - what floor 8 of THE PIT (HEAVY MEDIEVAL) needs beyond the kit: closed halls and rooms under the open sky on one floor.

Open room: a kit room whose walls are only drawn where build_floor8 says so; unseen walls hold the player. Its sky lies in a "room" of its own (sA, sB ..),
a thin plate under every room that sees it: the game draws it together with them (PitFloor.Linked: no door between them, and they touch).
Strip: sixty meters of tunnel or canyon that the ride moves past the player. It is built and lit at a home far to the side and belongs to a ride room.
Rock walls, panes, marks and most checks come from floor 5 (build_floor5_sea)."""
import json
import math
import os

import numpy as np

import build_floor5_sea as sea
import pitkit as pk
import pitkit_nav
import pitkit_run as pr
import roomkit as rk
from build_floor5_sea import curve, dunes, fbm  # noqa: F401
from mapforge.raycast import BVH
from pitkit import mf, rgb, smoothstep, unit, unit_rows  # noqa: F401

sea.WATER, sea.WEATHER, sea.PALE, sea.GLOOM = {}, {}, {}, {}
sea.OUTSIDE = {"01": ("ashley", "outside"), "02": ("outside",), "03": ("outside", "ashley"), "06": ("outside",), "09": ("outside", "eye"), "08": ("sun",), "11": ("sun",)}
sea.SMALL = ("chain", "hook", "ring", "shelf", "potion", "fuse", "mirror", "ladder", "brake", "points", "cart", "seat", "seat", "needle", "table", "torch", "fire", "bell", "rein", "rope", "draw", "straw", "bow", "booth", "register", "shield", "cauldron", "hive", "chest", "tail", "harp", "string", "axe", "nook", "poster", "window", "stool", "scale", "head", "amps", "gate", "catapult", "stone", "crack", "nose", "hole", "door", "ashley")
STAND = ("start", "foe", "item", "exit", "boss", "stage", "cover", "straw", "land", "deck", "step", "rest", "troll", "bow", "ashley", "crowd", "knight", "shield", "axe")


# =============================================================================================== light under the open sky
class Air(object):
    """Light of a region: box (x0, z0, x1, z1), where the sun stands (azimuth, elevation), its light, and the sky above, at the rim and below."""
    def __init__(self, box, az, el, sun, up, rim, low):
        a, e = math.radians(az), math.radians(el); self.box, self.L, self.sun = box, np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)]), np.array(sun); self.up, self.rim, self.low = np.array(up), np.array(rim), np.array(low)

    def has(self, P):
        x0, z0, x1, z1 = self.box; return (P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 2] > z0) & (P[:, 2] < z1)


class OpenBake(rk.Bake):
    def direct(self, P, N):
        E = super().direct(P, N); O = P + N * 0.06
        for a in self.kit.airs_:
            f = np.flatnonzero(a.has(P) & (N @ a.L > 0.02))
            if len(f):
                t1, t2 = rk._basis(a.L[None]); vis = np.zeros(len(f))
                for u, v in ((0.012, 0.0), (-0.007, 0.010), (-0.007, -0.010)):
                    vis += ~np.asarray(self.bvh.occluded(O[f], np.broadcast_to(unit(a.L + u * t1[0] + v * t2[0]), (len(f), 3)), 260.0))
                E[f] += a.sun * ((N[f] @ a.L) * vis / 3)[:, None]
        return E

    def gather(self, P, N, n, seed=0):
        t, b = rk._basis(N); D = rk._dirs(n, seed); O = P + N * 0.06; out = np.zeros((len(P), 3)); own = [(a, a.has(P)) for a in self.kit.airs_]
        for q in D:
            d = t * q[0] + b * q[1] + N * q[2]; _, tri, _, _ = self.bvh.intersect(O, d, 260.0); hit = np.asarray(tri) >= 0; s = np.zeros((len(P), 3))
            for a, m in own:
                w = np.clip(np.abs(d[m, 1:2]), 0, 1) ** 0.7; s[m] = np.where(d[m, 1:2] > 0, a.rim * (1 - w) + a.up * w, a.rim * (1 - w) + a.low * w)
            out += np.where(hit[:, None], self.rad[np.maximum(tri, 0)], s)
        return out / n


# =============================================================================================== the kit of a kingdom
class Realm(sea.Sea):
    def __init__(self, *a):
        super().__init__(*a); self.airs_, self.linked, self.strips, self.hollows = [], [], {}, []

    # ------------------------------------------------------------------------------------------- rooms
    def yard(self, key, name, poly, high, y=0.0, low=0.0, top=None, show=(), floor=None, ground=None, **kw):
        """An open room: high: how high one can fly above y; low: its ground, from y; show: numbers of the walls that are drawn, up to `top` (a height or a Surface)."""
        r = self.room(key, name, poly, high, y=y, roof=top if isinstance(top, pk.Surface) else pk.flat(high if top is None else top), ground=ground or pk.flat(low), floor=floor, ceil=None, **kw); r.open, r.show, r.low = True, set(show), float(low); self.tall[key] = high; return r

    def sky_room(self, key, viewers):
        """The far picture that `viewers` share. Drawn with each of them, never solid."""
        v = self.rooms[viewers[0]]; r = self.room(key, "SKY", v.poly, 0.1, y=v.y - 0.16, amb=("#8080a0", 0.45), step=4.0); r.far, r.open, r.low = list(viewers), True, 0.0; self.linked += [(q, key) for q in viewers]; return r

    def strip_room(self, key, parent, dx):
        """Sixty meters for the ride in `parent`, built dx meters to the east of it."""
        p = self.rooms[parent]; r = self.room(key, p.name + " STRIP", [(a + dx, b) for a, b in p.poly], p.h, y=p.y, light=p.light, amb=p.amb, step=p.step); r.far, r.open, r.low, r.strip, r.dx = [parent], False, 0.0, parent, float(dx); self.strips[key] = r; return r

    @property
    def real(self):
        return [q for q in self.order if not getattr(self.rooms[q], "far", None)]

    def far(self, key):
        """From here on: things of a sky, in the coordinates of the world."""
        r = self.cur = self.rooms[key]; self.group = r.i; self.floor_y = 0.0; self.clear = 99.0; self.M = np.eye(4); return r

    def ride(self, key):
        """From here on: things of a strip, in the coordinates of its ride room (x as if the strip lay in its place)."""
        r = self.cur = self.rooms[key]; self.group = r.i; self.floor_y = r.y; self.clear = r.h; self.M = pk.translate(r.dx, r.y, 0); return r

    # ------------------------------------------------------------------------------------------- the shell
    def _room_shell(self, r):
        if getattr(r, "far", None):
            return
        if not getattr(r, "open", False) and not getattr(r, "ghost", False):
            return super()._room_shell(r)
        had = [{q: len(v) for q, v in b.items()} for b in (self.sbins, self.cbins)]; pk.Pit._room_shell(self, r)
        show = getattr(r, "show", set())
        for b, h in zip((self.sbins, self.cbins), had):
            for q, v in b.items():
                keep = []
                for m in v[h.get(q, 0):]:
                    P = np.asarray(m.P, float); on = [i for i in range(len(r.poly)) for a, d, L, n in [r.edge(i)] if np.abs((P[:, 0] - a[0]) * n[0] + (P[:, 2] - a[1]) * n[1]).max() < 0.03 and np.ptp(P[:, 1]) > 0.05 and 0 < (P[:, 0].mean() - a[0]) * d[0] + (P[:, 2].mean() - a[1]) * d[1] < L]
                    if not on or on[0] in show:                              # everything but the unseen walls (floors, thresholds, reveals stay)
                        keep.append(m)
                v[h.get(q, 0):] = keep
        for b in (self.sbins, self.cbins):
            for q in [q for q, v in b.items() if not v]:
                del b[q]

    def side(self, key, x, z):
        """The number of a room's wall nearest to a place."""
        r = self.rooms[key]; best = [np.hypot(x - a[0] - d[0] * u, z - a[1] - d[1] * u) for a, d, L, n in map(r.edge, range(len(r.poly))) for u in [np.clip((x - a[0]) * d[0] + (z - a[1]) * d[1], 0, L)]]; return int(np.argmin(best))

    # ------------------------------------------------------------------------------------------- pieces with a surface
    def skin(self, P, I, look, toward=None, uv=None, N=None, smooth=False, C=None, collide=None):
        """Triangles with a room surface: P in the coordinates of here. toward: a point the faces look at. uv in meters (default: by the main direction). C: a factor per corner."""
        P, I = np.asarray(P, float), np.asarray(I, int); T = P[I]; f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(f, axis=1) > 1e-9; I, T, f = I[ok], T[ok], f[ok]
        if toward is not None:
            t = np.asarray(toward(T.mean(1)) if callable(toward) else np.asarray(toward, float) - T.mean(1)); back = (f * t).sum(1) < 0; I = np.where(back[:, None], I[:, ::-1], I); f = np.where(back[:, None], -f, f)
        if not smooth:
            n = unit_rows(f); Q = P[I].reshape(-1, 3); nn = np.repeat(n, 3, 0); U = None if uv is None else np.asarray(uv, float)[I].reshape(-1, 2); CC = None if C is None else np.asarray(C, float)[I].reshape(-1, 3 if np.ndim(C) == 2 else 1); J = np.arange(len(Q)).reshape(-1, 3)
        else:
            nn = np.zeros_like(P); [np.add.at(nn, I[:, v], f) for v in range(3)]; nn = unit_rows(nn); Q, J, U, CC = P, I, uv, None if C is None else np.asarray(C, float).reshape(len(P), -1)
        if U is None:
            a = np.abs(nn); ax = a.argmax(1); U = np.where((ax == 0)[:, None], Q[:, [2, 1]], np.where((ax == 1)[:, None], Q[:, [0, 2]], Q[:, [0, 1]]))
        m = mf.Mesh(Q, J, nn, U)
        if self.M is not None:
            m = m.transform(self.M)
        c = rgb(look[1]) * (look[2] if len(look) > 2 else 1.0); m.C[:, :3] = np.float32(np.clip(c * (1.0 if CC is None else CC), 0, 1.4)); self._skin(m, (look[0], None), self.cur, collide)

    def grid(self, f, us, vs, look, toward, uv=None, smooth=True, C=None, collide=None, closed=False):
        """A curved sheet f(U, V) -> (x, y, z) over two rows of numbers."""
        U, V = np.meshgrid(np.asarray(us, float), np.asarray(vs, float), indexing="ij"); X = np.stack(np.broadcast_arrays(*f(U, V)), -1).astype(float); nu, nv = U.shape; P = X.reshape(-1, 3); I = np.array([t for i in range(nu - 1) for j in range(nv - 1) for q in [i * nv + j] for t in ((q, q + nv, q + nv + 1), (q, q + nv + 1, q + 1))])
        if uv is None:
            du = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X[:, nv // 2], axis=0), axis=1))]; dv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X[nu // 2], axis=0), axis=1))]; uv = np.stack(np.meshgrid(du, dv, indexing="ij"), -1).reshape(-1, 2)
        else:
            uv = np.stack(np.broadcast_arrays(*uv(U, V)), -1).reshape(-1, 2)
        self.skin(P, I, look, toward, uv, smooth=smooth, C=None if C is None else np.asarray(C(P) if callable(C) else C), collide=collide)

    def fence(self, x0, z0, x1, z1, y=0.0, h=6.0, name="wall"):
        """An unseen wall for players only, along a line."""
        L = math.hypot(x1 - x0, z1 - z0); yaw = math.degrees(math.atan2(x1 - x0, z1 - z0))
        with self.here((x0 + x1) / 2, (z0 + z1) / 2, yaw, 0.0):
            self.block((0, y + h / 2, 0), (0.2, h, L), name, "player")

    def on(self, name, rows, first=1):
        """Marks on whatever lies under them: x, y (above the room's level), z, yaw."""
        for i, (x, y, z, yaw) in enumerate(rows):
            self.spot("%s%d" % (name, i + first), x, z, yaw, max(y, self.gy(x, z)) if not getattr(self.cur, "open", False) else y)

    def mark(self, name, x, z, yaw=0.0, y=None, up=None, loose=False):
        if y is None and up is None and (getattr(self.cur, "open", False) or self.cur.low < -0.5):
            up = max(0.0, self.gy(x, z)) + 1.2
        super().mark(name, x, z, yaw, y, up, loose)

    def hollow(self, lo, hi):
        """The inside of a thing without a collider (a crown of leaves, a beam): nobody looks from there. lo, hi in the coordinates of here."""
        P = np.array([[(lo, hi)[(i >> q) & 1][q] for q in range(3)] for i in range(8)], float); P = P if self.M is None else P @ self.M[:3, :3].T + self.M[:3, 3]; self.hollows.append((P.min(0), P.max(0)))

    def look_at(self, x, z, c):
        return math.degrees(math.atan2(c[0] - x, c[1] - z)) % 360


# =============================================================================================== checks
def grounds(k, key, step=0.5):
    """Every place in a room where somebody can stand, and which of them hang together on foot."""
    r = k.rooms[key]; g = lambda a, b: np.arange(math.ceil((a + 0.1) / step), math.floor((b - 0.1) / step) + 1) * step                                # noqa: E731
    X, Z = (q.ravel() for q in np.meshgrid(g(r.lo[0], r.hi[0]), g(r.lo[1], r.hi[1]), indexing="ij")); q = pk.inside(r.poly, X, Z); X, Z = X[q], Z[q]; low = r.y + float(np.min(r.ground(X, Z))); y = np.minimum(r.y + max(k.tall.get(key, 0), 0) - 0.05 if key in k.tall else 1e9, r.y + np.maximum(r.roof(X, Z), k.tall.get(key, 0)) - 0.05); live = np.ones(len(X), bool); P = []
    for _ in range(9):
        j = np.flatnonzero(live)
        if not len(j):
            break
        t, tri = pr.cast(k.bvh, np.stack([X[j], y[j], Z[j]], 1), pr.DOWN, 90.0); ok = tri >= 0; live[j[~ok]] = False; j, t, tri = j[ok], t[ok], tri[ok]; T = k.solid[tri]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = np.abs(n[:, 1]) / np.maximum(np.linalg.norm(n, axis=1), 1e-9); yy = y[j] - t; q = n > 0.72; P.append(np.stack([X[j[q]], yy[q], Z[j[q]]], 1)); y[j] = yy - 0.05; live[j] = y[j] > low - 2
    P = np.concatenate(P); t, _ = pr.cast(k.bvh, P + [0, 0.12, 0], pr.UP, 20.0); P = P[t > 1.35]; P = P[pr.ring_clear(k.bvh, P, 0.26, (0.55, 1.0), 8) > 0.23]; ix = np.round(P[:, [0, 2]] / step).astype(int); cell = {}
    for i, q in enumerate(map(tuple, ix)):
        cell.setdefault(q, []).append(i)
    up = list(range(len(P)))

    def root(i):
        while up[i] != i:
            up[i] = up[up[i]]; i = up[i]
        return i
    for (a, b), v in cell.items():
        for q in ((a + 1, b), (a, b + 1)):
            for j in cell.get(q, ()):
                for i in v:
                    if abs(P[i, 1] - P[j, 1]) <= 0.46:
                        a_, b_ = root(i), root(j); up[a_] = b_
    return P, np.unique([root(i) for i in range(len(P))], return_inverse=True)[1]


def in_box(k, P):
    """Which points lie inside a solid box (a thin ray slips through an edge now and then; nobody is ever in there)."""
    hit = np.zeros(len(P), bool)
    for b in k.s.boxes:
        if b.get("sourceLayer", 1) != 1:
            continue
        x, y, z, w = b.get("rotation") or (0, 0, 0, 1); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); hit |= (np.abs((P - np.array(b["center"])) @ R) < np.array(b["size"]) / 2 + 0.05).all(1)
    for lo, hi in k.hollows:
        hit |= ((P > lo - 0.03) & (P < hi + 0.03)).all(1)
    return hit


AIRY = ("high", "orbit", "outside", "chain", "catapult", "land", "ashley", "fly", "seat", "perch", "mirror", "head", "bell", "sun", "hook", "tail", "eye", "window", "points", "rein", "crack", "hive", "ladder", "nose", "bite", "behind", "table", "boss", "arm", "needle", "cauldron", "shelf", "potion", "harp", "fuse", "path", "nest", "deck", "foe", "item", "exit")


def check_sealed(k, out):
    """Closed for a body, doors shut; and what a player must touch can be reached (exits, foes and things on islands are told by the walk check)."""
    bad, lost, say = [], [], []; k.free = {}
    for key in k.order:
        P, on, h, r = sea.flood(k, key); rim = np.ones(on.shape, bool); rim[1:-1, 1:-1, 1:-1] = False; say.append("%s %.0f m3" % (key, on.sum() * h ** 3))
        if (on & rim).any():
            q = P[on]; away = pk.edge_distance(r.poly, q[:, 0], q[:, 2]); e = q[~pk.inside(r.poly, q[:, 0], q[:, 2]) & (away > 0.2) & (away < 1.6)]; e = e if len(e) else P[on & rim]; s = np.array(r.marks["start1"]["at"]); e = e[np.argsort(np.linalg.norm(e - s, axis=1))]; bad.append("%s near (%.1f, %.1f, %.1f)" % (key, *e[0]))
        F = P[on]; F = F[~in_box(k, F)]; G = float(r.y + r.low); F = F[F[:, 1] > np.maximum(G, r.y + r.ground(F[:, 0], F[:, 2]))] if len(F) else F; F = F[pk.edge_distance(r.poly, F[:, 0], F[:, 2]) > 4.6] if key == "11" else F[(F[:, 1] < r.y + 3.2) & (np.abs(F[:, 0] - 12) < 2.6)] if key == "05" else F; k.free[key] = F       # 11 has no lid: behind its torn wall nobody flies
        for n, m in r.marks.items():
            if n.rstrip("0123456789") in AIRY or n.startswith(sea.OUTSIDE.get(key, ("-",))):
                continue
            d = np.linalg.norm(F - np.array(m["at"]) - [0, 0.0 if m["y"] is not None else 0.7, 0], axis=1).min()
            if d > 1.6 * max(1, h / 0.6):
                lost.append("%s %s (%.1f, %.1f, %.1f) %.1f m" % (key, n, *m["at"], d))
    out(not bad, "nobody gets out of a room", ", ".join(bad) or "sealed, doors shut: " + ", ".join(say)); out(not lost, "what a player touches can be reached", ", ".join(lost) or "from the start, doors shut"); return not bad and not lost


def check_walk(k, out):
    """Every mark that somebody stands on has a place, and it says which of them are islands."""
    k.isles = {}; bad, say = [], []
    for key in k.real:
        P, own = grounds(k, key); k.isles[key] = (P, own); size = np.bincount(own) * 0.25; home = None; feet = []
        for n, m in k.rooms[key].marks.items():
            if n.rstrip("0123456789") not in STAND or m["y"] is not None or n.startswith(sea.OUTSIDE.get(key, ("-",))):
                continue
            d = np.linalg.norm(P - np.array(m["at"]), axis=1); i = int(np.argmin(d))
            if d[i] > 0.9:
                bad.append("%s %s: nowhere to stand (%.1f, %.1f, %.1f)" % (key, n, *m["at"])); continue
            if size[own[i]] < 1.4:
                bad.append("%s %s: only %.1f square meters" % (key, n, size[own[i]]))
            home = own[i] if n == "start1" else home; feet.append((n, own[i]))
        far = sorted({o for _, o in feet} - {home}); say.append("%s %.0f m2" % (key, len(P) * 0.25) + ("" if not far else " +%d islands (%s)" % (len(far), " ".join(next(n for n, o in feet if o == f) for f in far))) + ("" if dict(feet).get("exit") == home else " (exit not on foot)"))
    out(not bad, "every place to stand is one, islands too", "; ".join(bad) or ", ".join(say)); return not bad


def nav_check(d, out):
    """What the game's walking grid makes of it (pitkit_nav measures like PitNav.cs)."""
    v = pitkit_nav.Nav(d); p = v.pit; bad, say = [], []; R = np.zeros(v.h.shape, bool)
    for r in p["rooms"]:
        if r["id"][0] in "st":
            continue
        M = p["marks"][r["id"]]; on = set(); q0 = v.node(M["start1"]); joined = v.flood(q0) if q0 else set(); isles = 0
        for n, m in M.items():
            if n.rstrip("0123456789") not in STAND or n in p.get("inair", {}).get(r["id"], ()) or n.startswith(sea.OUTSIDE.get(r["id"], ("-",))):
                continue
            q = v.node(m, 0.9)
            if q is None:
                x, z = (int((m[a] - v.o[a]) // pitkit_nav.CELL) for a in (0, 2)); near = [(i, j, l) for i in range(x - 1, x + 2) for j in range(z - 1, z + 2) for l in (0, 1) if 0 <= i < v.wide and 0 <= j < v.deep and abs(v.h[i, j, l] - m[1]) < 0.9]; q = near[0] if near else None
            if q is None:
                bad.append("%s %s (%.1f, %.1f, %.1f)" % (r["id"], n, *m[:3])); continue
            if q not in joined and q not in on:
                on |= v.flood(q); isles += 1
        on |= joined; have = int((~np.isnan(v.h[v.room == p["rooms"].index(r)])).sum()); say.append("%s %d%s" % (r["id"], have, " +%d" % isles if isles else ""))
        if on:
            R[tuple(np.array(list(on)).T)] = True
    out(not bad, "the game's walking grid knows every place (PitNav)", ("not on the grid: " + ", ".join(bad)) if bad else "%d places to stand; per room, + islands: %s" % (v.nodes, ", ".join(say))); v.on = R; return not bad


class RoomLook(sea.RoomLook):
    """Pictures of what the game draws: a room and its sky; name ending in s: with the strips of the ride behind each other."""
    def sample(self, name, uv, lod):
        return super().sample(name, uv, np.minimum(lod * 0.12, 0.004) if "pit8_" in name else lod)


def draw_part(k, q):
    from PIL import Image
    todo = json.load(open(os.path.join(k.stage, "shots.json"))); doc = json.load(open(os.path.join(k.out, "pit.json"))); k.linked = [(v, r["id"]) for r in doc["rooms"] if r["name"] == "SKY" for v in r["see"]]; k.linked += [(q, sky_) for q, t in doc["strips"].items() for v, sky_ in list(k.linked) if v == t["ride"]]; lk = RoomLook(k)      # what the game draws together
    for sh in sorted(todo["shots"], key=lambda s: s["room"])[q::todo["jobs"]]:
        lk.room(sh["room"], tuple(sh.get("open", ()))); Image.fromarray((lk.render(sh, int(sh["width"] * todo["scale"]), int(sh["height"] * todo["scale"])) * 255 + 0.5).astype(np.uint8)).save(os.path.join(k.previews, sh["name"] + ".png"))


# =============================================================================================== taught to the kit
def teach(k, nodoor=()):
    """nodoor: neighbors in the story without a door between them."""
    json_, plan_ = pr.pit_json, pr.draw_plan; k.nodoor = set(nodoor); tidy, settle, resolve = rk.Kit.tidy, rk.Kit.settle, sea.resolve_marks

    def only_real(f):
        def g(k_, *a, **kw):
            order = k_.order; k_.order = k_.real
            try:
                return f(k_, *a, **kw)
            finally:
                k_.order = order
        return g

    def alone(f, all_):
        """Skies and strips lie inside each other in the world but are never drawn together: look at each one alone."""
        def g(self, *a, **kw):
            of = {id(it): self.room_of.get(id(it), 0) for it in self.s.items if it.visible}; keep = [it for it in self.s.items if it.visible]; n = len(self.real); soft = {self.mat[q].name for q in self.unlit | {"decal"} | self.two_sided if q in self.mat}
            for q in [None] + (list(range(n, len(self.order))) if all_ else []):
                for it in keep:
                    it.visible = of[id(it)] < n if q is None else of[id(it)] == q
                if q is not None and not any(it.visible for it in keep):
                    continue
                if q is not None and not any(it.visible and self.s.mats[it.mat].name not in soft for it in keep):      # tidy wants at least one solid thing to look at
                    lit = [it for it in keep if of[id(it)] < n and self.s.mats[it.mat].name not in soft]; min(lit, key=lambda it: it.mesh.nt).visible = True
                f(self, *a, **kw)
            for it in keep:
                it.visible = True
        return g
    rk.Kit.tidy, rk.Kit.settle = alone(tidy, True), alone(settle, False); ghosts = []

    def resolve2(k):
        order = k.order; k.order = k.real; n, bad = resolve(k); k.order = order; k.doors[:] = [d for d in k.doors if d["id"]]
        for a, b in zip(order[:-1], order[1:]):                              # the kit wants a door from each room to the next one: none leads to a sky
            if not any((d["a"], d["b"]) == (a, b) for d in k.doors) and ((a, b) in k.nodoor or getattr(k.rooms[b], "far", None)):
                ghosts.append(dict(id="", a=a, b=b, w=9, h=9, at=(0, 999, 0), f=(0, 1), deep=0.1, yaw=0, kind="")); k.doors.append(ghosts[-1])
        for q in order:
            r = k.rooms[q]
            if getattr(r, "far", None) and "start1" not in r.marks:
                m = k.rooms[r.far[0]].marks["start1"]; y = k.rooms[r.far[0]].y + k.rooms[r.far[0]].low - 0.16; r.marks.update({"start%d" % i: dict(at=(m["at"][0], y, m["at"][2]), yaw=0.0, x=m["x"], z=m["z"], y=y, up=None, loose=True) for i in range(1, 5)})
                for m in r.marks.values():
                    m.setdefault("at", (m["x"], m["y"] if m["y"] is not None else r.y, m["z"]))
        return n, bad

    def plan2(k, path):
        [k.doors.remove(g) for g in ghosts if g in k.doors]; ghosts.clear(); keep = k.rooms; k.rooms = {q: r for q, r in keep.items() if not getattr(r, "far", None)}; plan_(k, path); k.rooms = keep

    def see2(k):
        for r in k.rooms.values():
            r.see = set()
        for d in k.doors:
            if d["id"]:
                k.rooms[d["a"]].see.add(d["b"]); k.rooms[d["b"]].see.add(d["a"])
        for a, b in k.linked:
            k.rooms[a].see.add(b)

    def probes2(k, bake, cell=2.5):
        order = k.order; k.order = k.real; res = sea.probes(k, bake, cell); k.order = order
        for q in order:
            res[3].setdefault(q, (np.ones(3), 0.8, 0.5, 1.0, np.zeros(3)))
        return res

    def json2(k, out, chunks, bake):
        doc, stat = json_(k, out, chunks, bake); at = {r["id"]: r for r in doc["rooms"]}; R = lambda v: [round(float(q), 2) for q in v]                          # noqa: E731
        for r in doc["rooms"]:
            q = k.rooms[r["id"]]
            if getattr(q, "far", None):                                      # a plate under every room that sees it
                r["boxes"] = [R((v.lo[0], v.y + v.low - 0.16, v.lo[1], v.hi[0], v.y + v.low - 0.06, v.hi[1])) for v in (k.rooms[n] for n in q.far)]; r["see"] = list(q.far) if q.name == "SKY" else [q.far[0]]
            else:
                r["boxes"][0][1], r["boxes"][0][4] = round(q.y + q.low, 2), round(q.y + q.h, 2)
        for w in k.panes:
            if w["b"]:
                c, dp = w["at"], w["deep"] + 0.06; at[w["a"]]["boxes"].append(R((c[0] - w["w"] / 2, c[1], c[2] - dp, c[0] + w["w"] / 2, c[1] + w["h"], c[2] + dp)))
        [d.update(yaw=180.0) for d in doc["doors"] if d["kind"] == "door_draw"]             # its leaf falls to its own +z: outward, over the moat
        doc["inair"] = {q: [n for n, m in k.rooms[q].marks.items() if m["y"] is not None] for q in k.order}; doc["strips"] = {q: dict(ride=r.strip, home=[r.dx, 0, 0], length=60.0, hide=[]) for q, r in k.strips.items()}; json.dump(doc, open(os.path.join(out, "pit.json"), "w"), separators=(",", ":")); return doc, stat

    table_ = pr.table

    def table(k, lines, chunks=None, out=None, stat=None):
        table_(k, lines, chunks, out, stat); tri = {q: 0 for q in k.order}
        for it in k.s.items:
            if it.visible:
                tri[k.order[k.room_of[id(it)]]] += it.mesh.nt
        for p in sorted({r.strip for r in k.strips.values()}):               # the ride draws its room, its sky and up to four strips
            own = [q for q in k.strips if k.strips[q].strip == p]; big = sorted((tri[q] for q in own + [p]), reverse=True)[:4]; n = sum(big) + sum(tri[b] for a, b in k.linked if a == p); lines.append("%s  ride %s: the four heaviest strips and the sky together %d triangles" % ("PASS" if n <= 90000 else "FAIL", p, n)); print("  " + lines[-1])

    class Look2(object):
        pass
    pr.resolve_marks, pr.draw_plan, pr.pit_json, pr.check_walk, pr.check_sealed, pr.check_slits, pr.find_see, pr.probes, pr.draw_part, pr.table, pitkit_nav.check, rk.Bake = resolve2, plan2, json2, check_walk, only_real(check_sealed), only_real(sea.check_slits), see2, probes2, draw_part, table, nav_check, OpenBake
