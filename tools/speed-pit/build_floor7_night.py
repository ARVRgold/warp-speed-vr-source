"""build_floor7_night - what floor 7 of THE PIT (DEAD ON TOUR) needs beyond the kit: yards under the open sky beside closed rooms, one sun or moon per
room, things far away with haze, fronts of houses with holes, parts that the script can move or hide on their own, a mirror one looks into, and checks.

A yard is a room without walls and ceiling: its ground is real, unseen walls stop the players at its outline.
A part is a picture without a floor (a strip of road, a light tower, the shared sky): a "room" of its own that the game draws together with its owners
(PitFloor.Linked: no door between them, their boxes touch)."""
import json
import math
import os

import numpy as np

import pitkit as pk
import pitkit_nav
import pitkit_run as pr
import roomkit as rk
import build_floor4_air as air
import build_floor5_sea as sea
from mapforge import noise as nz
from mapforge.raycast import BVH
from pitkit import mf, rgb, smoothstep, unit, unit_rows  # noqa: F401

pk.Room.open, pk.Room.part, pk.Room.low = False, None, 0.0
STAND = ("start", "foe", "item", "exit", "grave", "van", "sign", "doug", "thumb", "climb", "stair", "bellhop", "horde", "barrel", "horn", "split", "boss", "cover", "stage", "guitar", "ring", "hole", "hold", "lift", "desk", "escalator",
         "scissors", "goal", "strike", "bench", "ticket", "turnstile", "bone", "tail", "pull", "cut", "guard", "queue", "deadhead", "land", "boards", "tap", "crowd", "drum", "pile")
OUT = ("outside", "far", "rival", "lane", "hood", "roof", "way", "strip", "tower", "wave", "mirrored", "crowd", "pane", "shop", "moon", "wiper", "wheel", "seat", "gun", "tail", "drum", "spit", "eye", "sun", "frame", "organ", "eat", "pedal", "side", "back", "valley", "mirror", "bulb", "fan", "door")


def dirs(az, el):
    a, e = np.radians(np.asarray(az, float)), np.radians(np.asarray(el, float)); return np.stack([np.sin(a) * np.cos(e), np.sin(e) * np.ones_like(a), np.cos(a) * np.cos(e)], -1)


def bumps(h, L, seed):
    def f(x, z):
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return h * nz.fbm3(x / L + seed * 3.1, np.zeros(x.shape) + seed, z / L - seed, 3, seed=seed)
    return f


def curve(f, lines=(), smooth=True):
    return pk.Surface(f, lines, smooth=smooth)


class Tour(pk.Pit):
    """suns[key] = dict(az, el, e, up, rim, low): where the light of a room's sky comes from, its color; what the sky gives from above, from its rim, from below.
    haze[key] = dict(eye, sun, amb, color, near, far, most, low): how things far away are painted."""
    def __init__(self, *a):
        super().__init__(*a); self.suns, self.haze, self.zones, self.linked, self.nodoor, self.panes, self.owners, self.islands, self.mirrors = {}, {}, {}, [], set(), [], {}, {}, []

    # ------------------------------------------------------------------------------------------- rooms
    def yard(self, key, name, poly, h, **kw):
        r = self.room(key, name, poly, h, wall=("brick", "#808080"), ceil=None, **kw); r.open = True; return r

    def piece(self, key, name, *of, **kw):
        """A part: drawn with its owners, movable by the script (all its renderers hang on chunks of their own)."""
        a = self.rooms[of[0]]; n = sum(1 for q in self.rooms.values() if q.part); r = self.room(key, name, a.poly, 0.05, y=min(self.rooms[q].y + float(min(0.0, self.rooms[q].low)) for q in of) - 0.12 - 0.012 * (n % 9), **kw); r.part = of; r.boxes = [(*self.rooms[q].lo, *self.rooms[q].hi) for q in of]; self.linked += [(q, key) for q in of]; return r

    @property
    def real(self):
        return [q for q in self.order if not self.rooms[q].part]

    def _room_shell(self, r):
        if r.part:
            return
        if not r.open:
            return super()._room_shell(r)
        fr, lean = self._surface_mesh(r, r.ground, r.poly, [p["poly"] for p in r.pits], True); self._skin(fr, r.floor, r, solid=lean); up = np.array([0, 1.0, 0])
        for i in range(len(r.poly)):
            a, d, L, n = r.edge(i); O, D, N = np.array([a[0], 0, a[1]]), np.array([d[0], 0, d[1]]), np.array([n[0], 0, n[1]]); base = lambda u: r.y + float(r.ground(*(a + d * u + n * 1e-4)))                              # noqa: E731,B023
            ops = sorted([o for o in r.openings if o["edge"] == i], key=lambda o: o["u"])
            for o in ops:
                o["touch"] = True; self._opening(r, o, O, D, N, base, 0.0)
            self._behind(r, O + N * 0.08, D, N, L, ops, r.y - 3.0, r.y + r.h + 0.6)
        for p in r.pits:
            q = np.array(p["poly"]); y = r.y + r.ground(q[:, 0], q[:, 1]); P = np.stack([q[:, 0], y, q[:, 1]], 1); self._skin(self._strip(list(P), -up, p["depth"], True, P.mean(0)), p["look"], r); u, I = pk.tessellate(p["poly"]); self._skin(mf.Mesh(np.stack([u[:, 0], np.full(len(u), y.min() - p["depth"]), u[:, 1]], 1), I[:, ::-1], np.tile(up, (len(u), 1)), u), p["bottom"], r)
        self._slabs(r)

    def _slabs(self, r):
        """Floor and lid for players only."""
        if r.part:
            return
        lo, hi = r.lo, r.hi; c = (lo + hi) / 2; w = hi - lo; X, Z = np.meshgrid(np.linspace(lo[0], hi[0], 15), np.linspace(lo[1], hi[1], 25)); g = float(r.ground(X, Z).min()); t = max(float(r.roof(X, Z).max()), r.h) + max([0.0] + [p["depth"] for p in r.lids]); deep = max([0.0] + [p["depth"] for p in r.pits]); r.low = min(0.0, g)
        self.s.box_collider((c[0], r.y + g - deep - 0.36, c[1]), (w[0], 0.5, w[1]), name="slab", layer="player"); self.s.box_collider((c[0], r.y + t + 0.30, c[1]), (w[0] + 0.6, 0.5, w[1] + 0.6), name="slab", layer="player")

    def pane(self, a, x, z, yaw, w, h, sill, form="rect", look=("tin", "#4a5068"), block=True):
        """A hole in the wall of a closed room with something behind it; the glass is a Prop, players are stopped (block)."""
        r = self.rooms[a]; y = r.y + sill; i, u, dist = self._near_edge(r, x, z, yaw); r.openings.append(dict(edge=i, u=u, y=y, shape=pk.shape(form, w, h), depth=max(dist, 0.02), back=None, look=look, floor=False, door=False, w=w, h=h, form=form, pane=True)); self.panes.append(dict(a=a, b=None, at=(x, y, z), yaw=yaw, w=w, h=h, block=block, deep=dist))

    # ------------------------------------------------------------------------------------------- fronts, far things
    def skin(self, mesh, look, collide=None, solid=None):
        """A piece with a room surface in the coordinates of `into` and `here`."""
        if self.M is not None:
            mesh = mesh.transform(self.M); solid = solid.transform(self.M) if solid is not None else None
        self._skin(mesh, look, self.cur, collide, solid)

    def front(self, p0, p1, top, look, holes=(), y0=0.0, solid=True, step=2.0, uv=(0.0, 0.0)):
        """A house front from p0 to p1 (x, z); it looks to the left of that way. top: a height, or its outline from p0 to p1 [(u, v), ...]. holes: outlines in (u, v)."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = p1 - p0; L = float(np.linalg.norm(d)); d = d / L; O, D, N, up = np.array([p0[0], 0, p0[1]]), np.array([d[0], 0, d[1]]), np.array([-d[1], 0, d[0]]), np.array([0, 1.0, 0]); prof = [(0.0, top), (L, top)] if np.isscalar(top) else [tuple(q) for q in top]
        touch = sorted([h for h in holes if min(q[1] for q in h) <= y0 + 0.02], key=lambda h: min(q[0] for q in h)); free = [h for h in holes if min(q[1] for q in h) > y0 + 0.02]; out = [(0.0, y0)]
        for h in touch:
            out += [(q[0], max(q[1], y0)) for q in h]
        out += [(L, y0)] + prof[::-1]; out = [q for i, q in enumerate(out) if i == 0 or math.dist(q, out[i - 1]) > 1e-5]; hi = max(q[1] for q in prof); lines = [(1.0, 0.0, u) for u in np.arange(step, L - 0.2, step)] + [(0.0, 1.0, v) for v in np.arange(y0 + step, hi - 0.2, step)]
        for part, ls in ((0, lines), (1, ())):
            p, I = pk.tessellate(out, free, ls); P = O + np.outer(p[:, 0], D) + np.outer(p[:, 1], up); T = P[I]; I = I if np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0]) @ N > 0 else I[:, ::-1]; m = mf.Mesh(P, I, np.tile(N, (len(P), 1)), p + np.asarray(uv)); keep = m if part == 0 else keep
        self.skin(keep, look, "mesh" if solid else None, m if solid else None)

    def far(self, mesh, color, energy=1.0, tint=None):
        """Something nobody can walk to: painted with the light and the haze of this room's sky; no lamp reaches it, it shines by itself."""
        if mesh is None or mesh.nt == 0:
            return
        h = self.haze.get(self.cur.key) or self.haze[self.cur.part[0]]; mesh = self._in(mesh) if self.M is not None else mesh; T = mesh.P[mesh.I].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); L = dirs(*h["sun_at"]); P = T.reshape(-1, 3); N = np.repeat(n, 3, 0)
        E = np.asarray(h["amb"]) * (0.80 + 0.35 * N[:, 1:2]) + np.asarray(h["sun"]) * np.clip(N @ L * 0.92 + 0.08, 0, 1)[:, None]; c = np.repeat(rgb(color)[None], len(P), 0) if tint is None else np.asarray(tint, float)[mesh.I].reshape(-1, 3); c = c * E * energy; d = np.abs(P[:, 0] - h["eye"][0]) if h.get("side") else np.linalg.norm((P - np.asarray(h["eye"]))[:, [0, 2]], axis=1); f = np.clip((d - h["near"]) / (h["far"] - h["near"]), 0, 1) ** 0.8 * h["most"]; f = np.maximum(f, h.get("fog", 0.0) * np.clip(1 - (P[:, 1] - h.get("floor", 0.0)) / h.get("deep", 2.5), 0, 1) * np.clip(d / 25, 0.2, 1))[:, None]
        c = c * (1 - f) + rgb(h["color"]) * f; m = mf.Mesh(P, np.arange(len(P)).reshape(-1, 3), N, np.zeros((len(P), 2))); m.C[:, :3] = np.float32(np.clip(c, 0, 1)); self.bins.setdefault(("glow", None, self.group), []).append(m)

    def fog(self, x, z, rx, rz, y, color, a=0.30, n=14, seed=0, yaw=0.0):
        """A bank of mist that lies on the ground: one flat sheet, thick in its middle, gone at its rim."""
        g = np.random.default_rng(seed); t = np.arange(n) * 2 * math.pi / n; w = 1 + 0.16 * np.sin(2 * t + g.uniform(0, 6)) + 0.10 * np.sin(3 * t + g.uniform(0, 6)); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); ring = lambda q, h: np.stack([x + (np.sin(t) * rx * c + np.cos(t) * rz * s) * w * q, np.full(n, y + h), z + (np.cos(t) * rz * c - np.sin(t) * rx * s) * w * q], 1)                   # noqa: E731
        P = np.concatenate([[[x, y, z]], ring(0.5, 0.0), ring(1.0, -0.05)]); I = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [q for i in range(n) for q in ((1 + i, 1 + n + i, 1 + n + (i + 1) % n), (1 + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n))]; m = mf.Mesh(P, np.array(I), np.tile([0, 1.0, 0], (len(P), 1)), np.zeros((len(P), 2))); m.C[:, :3] = np.float32(rgb(color)); m.C[:, 3] = np.float32(np.r_[a, np.full(n, a * 0.72), np.zeros(n)]); self.beams.append(self._in(m))

    def B(self, mat, mesh, *a, **kw):
        """No normal of length nothing: the light bake chokes on them."""
        if mesh is not None and mesh.nt:
            bad = ~(np.linalg.norm(np.asarray(mesh.N, float), axis=1) > 1e-6); bad.any() and mesh.N.__setitem__(bad, (0, 1, 0))
        return super().B(mat, mesh, *a, **kw)

    def flush(self):
        for key, ms in list(self.bins.items()):
            if rk.sound_mesh(mf.concat(ms)).nt == 0:
                print("nothing left of", key); del self.bins[key]
        for ms in self.bins.values():
            for m in ms:
                bad = ~(np.linalg.norm(np.asarray(m.N, float), axis=1) > 1e-6); bad.any() and m.N.__setitem__(bad, (0, 1, 0))
        return super().flush()

    def lean_colliders(self):
        """After the light, before the files: the rooms behind the mirrors are the same rooms turned round, light and all."""
        super().lean_colliders()
        for key, z, keep in self.mirrors:
            r = self.rooms[key]
            for it in [q for q in self.s.items if q.visible and self.room_of[id(q)] == r.i]:
                m = it.mesh.copy(); far = m.P[m.I][:, :, 2].mean(1) < z - 0.01; m = m.select(far & keep(m.P[m.I].mean(1)))
                if m.nt:
                    m.P[:, 2] = np.float32(2 * z) - m.P[:, 2]; m.N[:, 2] *= -1; m.I = m.I[:, ::-1].copy(); q = self.s.add(m, self.s.mats[it.mat], collide=None, shadows=False, two_sided=self.s.mats[it.mat].name in {self.mat[t].name for t in self.two_sided}); q.float_ok = 1 + r.i; self.room_of[id(q)] = r.i

    # ------------------------------------------------------------------------------------------- marks
    def spot(self, name, x, z, yaw=0.0, y=0.0, **kw):
        """A mark on whatever lies under the height y (above the room's level)."""
        self.mark(name, x, z, yaw, up=y + 1.2, **kw)

    def spots(self, name, rows, y=0.0, mid=None, first=1):
        """Marks on the floor: (x, z[, yaw]); without a yaw they look at the middle of the room."""
        r = self.cur; c = (r.lo + r.hi) / 2 if mid is None else mid
        for i, q in enumerate(rows):
            self.spot("%s%d" % (name, i + first), q[0], q[1], q[2] if len(q) > 2 else math.degrees(math.atan2(c[0] - q[0], c[1] - q[1])) % 360, y)

    def airs(self, name, rows, mid=None, first=1):
        """Marks in the air: x, y (above the room's level), z[, yaw]."""
        r = self.cur; c = (r.lo + r.hi) / 2 if mid is None else mid
        for i, q in enumerate(rows):
            self.mark("%s%d" % (name, i + first), q[0], q[2], q[3] if len(q) > 3 else math.degrees(math.atan2(c[0] - q[0], c[1] - q[2])) % 360, y=q[1])

    def ring(self, name, n, c, rad, y=None, turn=0.0, rz=None, alt=0.0, out=False):
        """n marks round a middle, looking at it. y None: on the floor."""
        rz = rad if rz is None else rz
        for i in range(n):
            a = turn + 360.0 * i / n; x, z, yaw = c[0] + rad * math.sin(math.radians(a)), c[1] + rz * math.cos(math.radians(a)), (a + (0 if out else 180)) % 360
            self.spot("%s%d" % (name, i + 1), x, z, yaw) if y is None else self.mark("%s%d" % (name, i + 1), x, z, yaw, y=y + alt * (i % 2))


# =============================================================================================== light of the night
class NightBake(rk.Bake):
    def __init__(self, kit, items):
        super().__init__(kit, items); self.keys = kit.real; Z = [kit.zones.get(q) or (kit.rooms[q].lo[0] - 8, kit.rooms[q].lo[1] - 0.3, kit.rooms[q].hi[0] + 8, kit.rooms[q].hi[1] + 0.3) for q in self.keys]; self.zone = np.array(Z, float); self.tight = np.array([(*kit.rooms[q].lo - 0.28, *kit.rooms[q].hi + 0.28) for q in self.keys]); z = np.zeros(3); S = [kit.suns.get(q) for q in self.keys]; self.up, self.rim, self.lowc = (np.array([z if s is None else np.asarray(s[n], float) for s in S]) for n in ("up", "rim", "low")); self.sun = S

    def who(self, P):
        """The room whose sky counts at a place: the one it lies in, else the one whose surroundings it belongs to."""
        o = np.full(len(P), -1)
        for Z in (self.tight, self.zone):
            for i, (a, b, c, d) in enumerate(Z):
                o[(o < 0) & (P[:, 0] >= a) & (P[:, 0] <= c) & (P[:, 2] >= b) & (P[:, 2] <= d)] = i
        q = np.flatnonzero(o < 0)
        if len(q):
            D = np.stack([np.hypot(np.maximum(np.maximum(a - P[q, 0], P[q, 0] - c), 0), np.maximum(np.maximum(b - P[q, 2], P[q, 2] - d), 0)) for a, b, c, d in self.tight], 1); o[q] = D.argmin(1)
        return o

    def direct(self, P, N):
        E = super().direct(P, N); own = self.who(P); O = P + N * 0.06
        for i, s in enumerate(self.sun):
            if s is None or not np.any(s["e"]):
                continue
            L = dirs(s["az"], s["el"]); f = np.flatnonzero((own == i) & (N @ L > 0.02))
            if len(f):
                t1, t2 = rk._basis(L[None]); lit = np.zeros(len(f))
                for a, b in ((0.012, 0.0), (-0.007, 0.010), (-0.007, -0.010)):
                    lit += ~np.asarray(self.bvh.occluded(O[f], np.broadcast_to(unit(L + a * t1[0] + b * t2[0]), (len(f), 3)), 260.0))
                E[f] += np.asarray(s["e"], float) * ((N[f] @ L) * lit / 3)[:, None]
        return E

    def gather(self, P, N, n, seed=0):
        t, b = rk._basis(N); D = rk._dirs(n, seed); O = P + N * 0.06; out = np.zeros((len(P), 3)); own = self.who(P); up, rim, low = self.up[own], self.rim[own], self.lowc[own]
        for q in D:
            d = t * q[0] + b * q[1] + N * q[2]; _, tri, _, _ = self.bvh.intersect(O, d, 260.0); hit = np.asarray(tri) >= 0; u = np.clip(d[:, 1:2], -1, 1); a = np.abs(u) ** 0.7; out += np.where(hit[:, None], self.rad[np.maximum(tri, 0)], np.where(u > 0, rim * (1 - a) + up * a, rim * (1 - a) + low * a))
        return out / n


# =============================================================================================== checks
def stem(n):
    return n.rstrip("0123456789")


def resolve_marks(k):
    bvh = k.bvh; bad = []; n = 0; must = ["%s%d" % (q, i + 1) for q, c in (("start", 4), ("item", 4), ("foe", 8), ("high", 8)) for i in range(c)] + ["exit"]
    for key in k.order:
        r = k.rooms[key]
        for nm, m in r.marks.items():
            n += 1; x, z = m["x"], m["z"]; free = m["loose"] or stem(nm) in OUT or r.part
            if m["y"] is None:
                y0 = r.y + (m["up"] if m["up"] is not None else float(r.ground(x, z)) + 1.0); t, tri = pr.cast(bvh, [(x, y0, z)], pr.DOWN, 14.0)
                if tri[0] < 0 and not free:
                    bad.append("%s %s: no floor at (%.1f, %.1f)" % (key, nm, x, z)); m["at"] = (x, r.y, z); continue
                m["at"] = (x, y0 - float(t[0]) if tri[0] >= 0 else r.y, z)
            else:
                m["at"] = (x, m["y"], z)
            if free:
                continue
            if not pr.rk_inside(r, x, z):
                bad.append("%s %s: outside its room (%.1f, %.1f)" % (key, nm, x, z)); continue
            up = (0.45, 1.0, 1.6) if m["y"] is None else (0.0,); need = 0.30; got = pr.ring_clear(bvh, np.array([m["at"]]), need + 0.05, up)[0]
            if got < need:
                bad.append("%s %s: only %.2f m free around (%.1f, %.1f, %.1f)" % (key, nm, got, *m["at"]))
            if m["y"] is None:
                t, _ = pr.cast(bvh, np.array([m["at"]]) + [0, 0.3, 0], pr.UP, 20)
                if t[0] + 0.3 < 1.9:
                    bad.append("%s %s: headroom %.2f m" % (key, nm, t[0] + 0.3))
        if not r.part:
            bad += ["%s: no mark %s" % (key, q) for q in must if q not in r.marks]
    for a, b in zip(k.order[:-1], k.order[1:]):                              # the kit wants a door from every room to the next one: parts have none, and three times the story carries you
        if k.rooms[b].part or (a, b) in k.nodoor:
            k.doors.append(dict(id="", a=a, b=b, w=9, h=9, at=(0, 999, 0), f=(0, 1), deep=0.1, yaw=0, kind=""))
    return n, bad


def grounds(k, key):
    """Where somebody can stand in a room: not on its roof, not in its wall."""
    P, own = air.grounds(k, key); r = k.rooms[key]; q = pk.inside(r.poly, P[:, 0], P[:, 2]) & (pk.edge_distance(r.poly, P[:, 0], P[:, 2]) > 0.2) & (r.open | (P[:, 1] < r.y + r.roof(P[:, 0], P[:, 2]) - 0.5)); return P[q], own[q]


def check_walk(k, out):
    """On foot from the first start of every room: which places can be reached."""
    k.isles = {}; bad, say = [], []
    for key in k.real:
        P, own = grounds(k, key); k.isles[key] = (P, own); r = k.rooms[key]; home = None; ok = k.islands.get(key, ())
        for n, m in r.marks.items():
            if stem(n) not in STAND or m["y"] is not None or m["loose"] or n in ok or stem(n) in ok:
                continue
            d = np.linalg.norm(P - np.array(m["at"]), axis=1); i = int(np.argmin(d))
            if d[i] > 0.95:
                bad.append("%s %s: nowhere to stand (%.1f, %.1f, %.1f)" % (key, n, *m["at"])); continue
            home = own[i] if n == "start1" else home
            if own[i] != home and not (np.linalg.norm(P[own == home] - np.array(m["at"]), axis=1).min() < 1.0):
                bad.append("%s %s: cannot be reached on foot (%.1f, %.1f, %.1f)" % (key, n, *m["at"]))
        say.append("%s %.0f m2" % (key, (own == home).sum() * 0.25))
    out(not bad, "every place to stand can be reached on foot", "; ".join(bad) or ", ".join(say)); return not bad


class Shut(object):
    """Everything that stops a body, doors and panes shut; its looks reach two centimeters further on both ends, so that no grid point next to a slanted face slips through."""
    def __init__(self, k):
        T = [k.solid] + [sea._box_tris(b).astype(np.float32) for b in k.s.boxes if sea.lay(k, b) != 1]
        for d in [d for d in k.doors if d["id"]] + [dict(at=w["at"], f=(math.sin(math.radians(w["yaw"])), math.cos(math.radians(w["yaw"]))), w=w["w"], h=w["h"]) for w in k.panes]:
            f = np.array([d["f"][0], 0, d["f"][1]]); s = np.array([f[2], 0, -f[0]]) * (d["w"] / 2 + 0.3); c = np.array(d["at"]) - [0, 0.3, 0]; u = np.array([0, d["h"] + 0.6, 0]); q = [c - s, c + s, c + s + u, c - s + u]; T.append(np.float32([[q[0], q[1], q[2]], [q[0], q[2], q[3]]]))
        self.bvh = BVH(np.concatenate(T).astype(np.float32))

    def occluded(self, O, D, h):
        return self.bvh.occluded(O - D * 0.02, D, h + 0.04)


def check_sealed(k, out):
    bad, say = [], []; k.free = {}; k.shut = Shut(k)
    for key in k.real:
        P, on, h, r = sea.flood(k, key); rim = np.ones(on.shape, bool); rim[1:-1, 1:-1, 1:-1] = False; say.append("%s %.0f m3" % (key, on.sum() * h ** 3)); k.free[key] = P[on]
        if (on & rim).any():
            q = P[on]; away = pk.edge_distance(r.poly, q[:, 0], q[:, 2]); e = q[~pk.inside(r.poly, q[:, 0], q[:, 2]) & (away > 0.2) & (away < 1.6)]; e = e if len(e) else P[on & rim]; s = np.array(r.marks["start1"]["at"]); e = e[np.argsort(np.linalg.norm(e - s, axis=1))]; bad.append("%s near (%.1f, %.1f, %.1f)" % (key, *e[0]))
    out(not bad, "nobody gets out of a room", ", ".join(bad) or "sealed, doors shut: " + ", ".join(say)); return not bad


def check_slits(k, out, n=420):
    """From many places where a head can be: each look must end on the front of something that is drawn there, within the 200 m of the camera."""
    g = np.random.default_rng(1); D = unit_rows(g.normal(size=(n, 3))); sky, back_, deep, looks = [], [], [], 0; two = {k.mat[q].name for q in k.two_sided if q in k.mat} | {k.mat["glow"].name}; skip = {k.mat[q].name for q in ("beam", "decal", "cloth")}
    for key in k.real:
        r = k.rooms[key]; own = {r.i} | {k.rooms[b].i for a, b in k.linked if a == key}; vis = [it for it in k.s.items if it.visible and k.room_of[id(it)] in own and k.s.mats[it.mat].name not in skip]; T = np.concatenate([it.mesh.P[it.mesh.I] for it in vis]).astype(np.float32); eye = BVH(T); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).astype(float); name = np.concatenate([np.full(it.mesh.nt, j) for j, it in enumerate(vis)]); soft = np.array([k.s.mats[it.mat].name in two for it in vis])[name]
        P, own_ = k.isles[key]; P = P[pr.cast(k.bvh, P + [0, 0.12, 0], pr.UP, 20.0)[0] > 1.8]; S = P[g.choice(len(P), min(60, len(P)), False)] + [0, 1.45, 0]; O = np.repeat(S, n, 0); d = np.tile(D, (len(S), 1)); t, tri = pr.cast(eye, O, d, 400.0); q = np.maximum(tri, 0); miss = tri < 0
        for e in [e for e in k.doors if e["id"] and key in (e["a"], e["b"])]:
            f = np.array([e["f"][0], 0, e["f"][1]]); c = np.array(e["at"], float); v = ((c - O) @ f) / np.where(abs(d @ f) < 1e-6, 1e-6, d @ f); hit = O + d * v[:, None] - c; miss &= ~((v > 0) & (np.linalg.norm(hit[:, [0, 2]], axis=1) < e["w"] / 2 + 0.05) & (hit[:, 1] > -0.05) & (hit[:, 1] < e["h"] + 0.05))
        back = (tri >= 0) & ((N[q] * d).sum(1) > 0) & (np.linalg.norm(N[q], axis=1) > 1e-6) & ~soft[q]; looks += len(O); far = (tri >= 0) & (t > 199.0)
        for w, bad, few in ((np.flatnonzero(miss), sky, 0.0003 * len(O)), (np.flatnonzero(back), back_, 0.004 * len(O)), (np.flatnonzero(far), deep, 0)):
            if len(w) > few:
                c = O[w] + d[w] * np.minimum(t[w], 30 if bad is not deep else 400)[:, None]; _, j, cnt = np.unique(np.round(c / 0.6).astype(int), axis=0, return_index=True, return_counts=True); b = int(np.argmax(cnt)); i = w[j[b]]; bad.append("%s %s seen %d times, most at (%.1f, %.1f, %.1f) from (%.1f, %.1f, %.1f)" % (key, "nothing" if miss[i] else k.s.mats[vis[name[tri[i]]].mat].name, len(w), *c[j[b]], *O[i]))
    out(not sky, "no slits into nothing", "; ".join(sky) or "%d looks" % looks); out(not back_, "no backs of walls and things", "; ".join(back_) or "under 4 in 1000 looks everywhere"); out(not deep, "nothing beyond the 200 m of the camera", "; ".join(deep)); return not (sky or back_ or deep)


def find_see(k):
    for r in k.rooms.values():
        r.see = set()
    for d in k.doors:
        if d["id"]:
            k.rooms[d["a"]].see.add(d["b"]); k.rooms[d["b"]].see.add(d["a"])
    for a, b in k.linked:
        k.rooms[a].see.add(b)


def nav_check(d, out):
    """The game's walking grid: every mark that somebody stands on has a place on it, and one can walk there from the first start."""
    v = pitkit_nav.Nav(d); p = v.pit; bad, say = [], []; R = np.zeros(v.h.shape, bool)
    for r in p["rooms"]:
        M = p["marks"][r["id"]]; none = p["inair"].get(r["id"], ())
        if r["id"] in p["parts"] or "start1" not in M:
            continue
        on, isles = set(), 0
        for n, m in M.items():
            if stem(n) not in STAND or n in none:
                continue
            q = v.node(m, 0.9)
            if q is None:
                x, z = (int((m[a] - v.o[a]) // pitkit_nav.CELL) for a in (0, 2)); near = [(i, j, l) for i in range(x - 2, x + 3) for j in range(z - 2, z + 3) for l in (0, 1) if 0 <= i < v.wide and 0 <= j < v.deep and abs(v.h[i, j, l] - m[1]) < 0.9]; q = near[0] if near else None
            if q is None:
                bad.append("%s %s (%.1f, %.1f, %.1f)" % (r["id"], n, *m[:3])); continue
            if q not in on:
                on |= v.flood(q); isles += 1
        have = int((~np.isnan(v.h[v.room == p["rooms"].index(r)])).sum()); say.append("%s %d in %d" % (r["id"], have, isles))
        if on:
            R[tuple(np.array(list(on)).T)] = True
    out(not bad, "the game's walking grid knows every place (PitNav)", ("not on the grid: " + ", ".join(bad)) if bad else "%d places to stand; per room, in how many pieces: %s" % (v.nodes, ", ".join(say))); v.on = R; return not bad


# =============================================================================================== light in the air, files
def probes(k, bake, cell=2.5):
    real = [k.rooms[q] for q in k.real]; low, high = {}, {}
    for r in real:
        X, Z = np.meshgrid(np.linspace(r.lo[0], r.hi[0], 15), np.linspace(r.lo[1], r.hi[1], 25)); low[r.key] = r.y + float(r.ground(X, Z).min()); high[r.key] = r.y + r.h
    lo = np.array([min(r.lo[0] for r in real), min(low.values()), min(r.lo[1] for r in real)]) - 0.01; hi = np.array([max(r.hi[0] for r in real), max(high.values()), max(r.hi[1] for r in real)]); size = np.ceil((hi - lo) / cell).astype(int); out = np.zeros((int(np.prod(size)), 3)); D6 = np.concatenate([np.eye(3), -np.eye(3)]); stat = {}

    def light(P, r):
        E = np.stack([k.grade(k.gain[0] * bake.direct(P, np.tile(d, (len(P), 1))) + k.gain[1] * bake.gather(P, np.tile(d, (len(P), 1)), 12, 2) + r.amb) for d in D6], 1); o = np.argsort(-(E @ pr.LUM), 1)[:, :3]; return np.take_along_axis(E, o[..., None], 1).mean(1)
    G = np.stack(np.meshgrid(*[np.arange(n) for n in size], indexing="ij"), -1).reshape(-1, 3); C = lo + (G + 0.5) * cell
    for r in real:
        q = np.flatnonzero((C[:, 0] > r.lo[0] - cell) & (C[:, 0] < r.hi[0] + cell) & (C[:, 2] > r.lo[1] - cell) & (C[:, 2] < r.hi[1] + cell)); X, Z = np.clip(C[q, 0], r.lo[0] + 0.05, r.hi[0] - 0.05), np.clip(C[q, 2], r.lo[1] + 0.05, r.hi[1] - 0.05); q = q[(C[q, 1] > r.y + r.ground(X, Z) - cell * 0.7) & (C[q, 1] < r.y + np.maximum(r.roof(X, Z), r.h if r.open else 0) + cell * 0.7)]; q = q[out[q].sum(1) == 0]
        if len(q) > 3000:                                                    # huge rooms: every second cell, the others between them
            e = q[(G[q] % 2 == 0).all(1)]; out[e] = light(C[e], r); rest = np.setdiff1d(q, e); g = G[rest] // 2 * 2; out[rest] = out[np.ravel_multi_index(g.T, size)]; lost = rest[out[rest].sum(1) == 0]; out[lost] = light(C[lost], r) if len(lost) else 0
        elif len(q):
            out[q] = light(C[q], r)
        F = k.isles[r.key][0]; S = F[np.random.default_rng(2).choice(len(F), min(220, len(F)), False)] + [0, 1.2, 0]; E = light(S, r); m = E.max(1); stat[r.key] = (E.mean(0), float(m.mean()), float(np.quantile(m, 0.03)), float(m.max()), S[np.argmin(m)] - [0, 1.2, 0]); r.shine = stat[r.key]
    for q in k.order:
        stat.setdefault(q, (np.ones(3), 0.8, 0.5, 1.0, np.zeros(3)))
    G = out.reshape(*size, 3); H = G.sum(-1) > 0
    for _ in range(3):
        s, n = np.zeros_like(G), np.zeros(H.shape)
        for ax in range(3):
            for d in (1, -1):
                q = np.roll(H, d, ax).copy(); e = [slice(None)] * 3; e[ax] = 0 if d == 1 else -1; q[tuple(e)] = False; s += np.roll(G, d, ax) * q[..., None]; n += q
        new = ~H & (n > 0); G[new] = s[new] / n[new][:, None]; H |= new
    return (np.clip(G, 0, 1) * 255 + 0.5).astype(np.uint8), lo, size, stat


class RoomLook(sea.RoomLook):
    """Draws what the game draws: the room you are in with its parts, and what an open door shows; 200 m far, not more."""
    def __init__(self, k):
        k.linked = [(a, q) for q, of in json.load(open(os.path.join(k.out, "pit.json")))["parts"].items() for a in of]; super().__init__(k)      # this process has not made the plan

    def sample(self, name, uv, lod):
        return rk.Look.sample(self, name, uv, np.minimum(lod * 0.12, 0.004) if "pit7_" in name else lod)


def draw_part(k, q):
    from PIL import Image
    todo = json.load(open(os.path.join(k.stage, "shots.json"))); lk = RoomLook(k); lk.water = None
    for sh in sorted(todo["shots"], key=lambda s: s["room"])[q::todo["jobs"]]:
        lk.room(sh["room"], tuple(sh.get("open", ()))); Image.fromarray((lk.render(sh, int(sh["width"] * todo["scale"]), int(sh["height"] * todo["scale"])) * 255 + 0.5).astype(np.uint8)).save(os.path.join(k.previews, sh["name"] + ".png"))


def teach(k):
    json_, plan_ = pr.pit_json, pr.draw_plan

    def plan2(k, path):
        [k.doors.remove(d) for d in [d for d in k.doors if not d["id"]]]; keep = k.rooms; k.rooms = {q: r for q, r in keep.items() if not r.part}; plan_(k, path); k.rooms = keep

    def json2(k, out, chunks, bake):
        doc, stat = json_(k, out, chunks, bake); doc["inair"] = {q: [n for n, m in k.rooms[q].marks.items() if m["y"] is not None] for q in k.order}; doc["parts"] = {q: list(k.rooms[q].part) for q in k.order if k.rooms[q].part}
        for r in doc["rooms"]:
            if k.rooms[r["id"]].part:
                r["see"] = [k.rooms[r["id"]].part[0]]; own = doc["marks"][r["see"][0]]; doc["marks"][r["id"]].update({n: own[n] for n in ("start1", "start2", "start3", "start4")})      # whoever falls through the ground still sees the room he falls from
        json.dump(doc, open(os.path.join(out, "pit.json"), "w"), separators=(",", ":")); return doc, stat
    pr.resolve_marks, pr.draw_plan, pr.pit_json, pr.check_walk, pr.check_sealed, pr.check_slits, pr.find_see, pr.probes, pr.draw_part, pitkit_nav.check, rk.Bake = resolve_marks, plan2, json2, check_walk, check_sealed, check_slits, find_see, probes, draw_part, nav_check, NightBake
