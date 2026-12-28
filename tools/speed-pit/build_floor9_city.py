"""build_floor9_city - what floor 9 of THE PIT (BLOCK PARTY) needs beyond the kit: open rooms between houses (from floor 4), one kit room with walls,
and parts: groups of geometry that belong to a room and can be moved, swapped or hidden by the script (streets that race by, party rooms, a far gorilla).

Every part is a "far room" of its own: a thin plate under the room it belongs to, drawn with that room and with no other (PitFloor.Linked: no door, they touch).
Its id begins with s: s04 is the sky of room 04, s04a the first strip of streets behind its windows. Parts are never solid."""
import json
import math
import os

import numpy as np

import build_floor4_air as air
import pitkit as pk
import pitkit_nav
import pitkit_run as pr
import roomkit as rk
from mapforge.raycast import BVH
from pitkit import mf, rgb, unit  # noqa: F401

air.STAND = ("start", "foe", "item", "exit", "safe", "van", "gun", "land", "roof", "stair", "perch", "dock", "cover", "stage", "plug", "drum", "crowd", "party", "bench", "gate", "nail", "stand", "wash", "deck", "island", "top", "tank")

# =============================================================================================== light of a night in the city
MOON = unit((-0.42, 0.82, -0.38)); MOON_E = np.array([0.13, 0.25, 0.42])
UP, RIM, LOW = np.array([0.08, 0.15, 0.33]), np.array([0.34, 0.17, 0.36]), np.array([0.30, 0.14, 0.18])


def sky_light(d):
    u = np.clip(d[:, 1:2], -1, 1); a = np.abs(u) ** 0.7; return np.where(u > 0, RIM * (1 - a) + UP * a, RIM * (1 - a) + LOW * a)


class CityBake(rk.Bake):
    """The kit's bake, plus a moon and a sky that glows pink over the roofs."""
    def direct(self, P, N):
        E = super().direct(P, N); f = np.flatnonzero(N @ MOON > 0.02)
        if len(f):
            E[f] += MOON_E * ((N[f] @ MOON) * ~np.asarray(self.bvh.occluded(P[f] + N[f] * 0.06, np.broadcast_to(MOON, (len(f), 3)), 300.0)))[:, None]
        return E

    def gather(self, P, N, n, seed=0):
        t, b = rk._basis(N); O = P + N * 0.06; out = np.zeros((len(P), 3))
        for q in rk._dirs(n, seed):
            d = t * q[0] + b * q[1] + N * q[2]; _, tri, _, _ = self.bvh.intersect(O, d, 300.0); hit = np.asarray(tri) >= 0; out += np.where(hit[:, None], self.rad[np.maximum(tri, 0)], sky_light(d))
        return out / n


# =============================================================================================== the kit in the city
class City(air.Air):
    trim_sky = False

    def __init__(self, *a):
        super().__init__(*a); self.alt, self.nodoor, self.ghosts, self.round, self.strip, self.hop = set(), set(), [], {}, {}, {}     # round: rooms whose corners nobody can reach, and their middles

    def B(self, mat, mesh, *a, **kw):
        """No normal of length nothing: poles of round things have them, and the light bake chokes on them."""
        if mesh is not None and mesh.nt:
            bad = ~(np.linalg.norm(np.asarray(mesh.N, float), axis=1) > 1e-6)
            if bad.any():
                mesh.N[bad] = (0, 1, 0)
        return super().B(mat, mesh, *a, **kw)

    def flush(self):
        for ms in self.bins.values():
            for m in ms:
                bad = ~(np.linalg.norm(np.asarray(m.N, float), axis=1) > 1e-6); bad.any() and m.N.__setitem__(bad, (0, 1, 0))
        return super().flush()

    def hall(self, key, name, poly, h, y, **kw):
        """A room with the kit's walls and ceiling."""
        r = self.room(key, name, poly, h, y=y, **kw); r.low, r.far, r.walls = 0.0, None, True; return r

    def part(self, key, of, alt=False):
        """A group of things that belongs to a room and moves by itself. alt: one of several that are never seen together."""
        r = self.rooms[of]; s = self.room(key, "PART OF " + of, r.poly, 0.1, y=r.y + r.low - (0.21 if hasattr(r, "walls") else 0.17), amb=r.amb); s.low, s.far = 0.0, of; r.see.add(key); alt and self.alt.add(key); return s

    def skies(self):
        real = list(self.order)
        for i, key in enumerate(real):
            self.rooms[key].see |= {q for q in (real[i - 1] if i else None, real[i + 1] if i + 1 < len(real) else None) if q and (key, q) not in self.nodoor and (q, key) not in self.nodoor}

    def _room_shell(self, r):
        if r.far:
            return
        if not hasattr(r, "walls"):
            return super()._room_shell(r)
        pk.Pit._room_shell(self, r)

    def far(self, key):
        """From here on: a part (drawn with its room, never solid), in the coordinates of the world. A room's number means its sky."""
        key = key if key in self.rooms and key[0] == "s" else "s" + key; r = self.cur = self.rooms[key]; self.group = r.i; self.floor_y = 0.0; self.clear = 99.0; self.M = np.eye(4); return self.rooms[r.far]

    def line(self, name, pts, n=None, yaw=None):
        """Numbered points along a way, looking along it. pts: (x, y above the room's level, z)."""
        P = np.asarray(pts, float)
        if n:
            s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; P = np.stack([np.interp(np.linspace(0, s[-1], n), s, P[:, i]) for i in range(3)], 1)
        for i, p in enumerate(P):
            d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; self.mark("%s%d" % (name, i + 1), p[0], p[2], math.degrees(math.atan2(d[0], d[2])) % 360 if yaw is None else yaw, y=float(p[1]), loose=True)

    def ring(self, name, n, c, rad, y, turn=0.0, rz=None, alt=0.0, out=False):
        """n marks round a middle, looking at it (out: away from it). alt: every second one that much higher."""
        rz = rad if rz is None else rz; self.airs(name, [(c[0] + rad * math.sin(math.radians(turn + 360 * i / n)), y + alt * (i % 2), c[1] + rz * math.cos(math.radians(turn + 360 * i / n)), (turn + 360 * i / n + (0 if out else 180)) % 360) for i in range(n)])


# =============================================================================================== checks
OUTSIDE = ("outside", "king", "seat", "hook", "front", "window", "light", "street", "rest", "top", "heli", "way", "lane", "eye", "finger", "palm", "climb", "strip", "stop", "hold", "wave", "strike", "tower")      # marks that lie beyond the unseen walls on purpose, or that something big uses


def resolve_marks(k):
    bvh = k.bvh; bad = []; n = 0; must = ["%s%d" % (q, i + 1) for q, c in (("start", 4), ("item", 4), ("foe", 8), ("high", 8)) for i in range(c)] + ["exit"]
    for key in k.real:
        r = k.rooms[key]
        for nm, m in r.marks.items():
            n += 1; x, z = m["x"], m["z"]; base = nm.rstrip("0123456789")
            if m["y"] is None:
                y0 = r.y + (m["up"] if m["up"] is not None else float(r.ground(x, z)) + 1.0); t, tri = pr.cast(bvh, [(x, y0, z)], pr.DOWN, 12.0)
                if tri[0] < 0:
                    bad.append("%s %s: no floor at (%.1f, %.1f)" % (key, nm, x, z)); m["at"] = (x, r.y, z); continue
                m["at"] = (x, y0 - float(t[0]), z)
            else:
                m["at"] = (x, m["y"], z)
            if base.startswith(OUTSIDE):
                continue
            if not (r.lo[0] - 0.01 <= x <= r.hi[0] + 0.01 and r.lo[1] - 0.01 <= z <= r.hi[1] + 0.01 and r.y + r.low - 0.3 <= m["at"][1] <= r.y + r.h + 0.3) and not m["loose"]:
                bad.append("%s %s: outside its room (%.1f, %.1f, %.1f)" % (key, nm, *m["at"])); continue
            if m["loose"] or m["y"] is not None:
                continue
            P = np.array([m["at"]]); need = 0.30 if not nm.startswith("boss") else 1.2; got = pr.ring_clear(bvh, P, need + 0.05, (0.45, 1.0, 1.6))[0]; t, _ = pr.cast(bvh, P + [0, 0.3, 0], pr.UP, 20); head = float(t[0]) + 0.3
            if got < need:
                bad.append("%s %s: only %.2f m free around (%.1f, %.1f)" % (key, nm, got, x, z))
            if head < 1.9:
                bad.append("%s %s: headroom %.2f m at (%.1f, %.1f)" % (key, nm, head, x, z))
        bad += ["%s: no mark %s" % (key, q) for q in must if q not in r.marks]
    for q in k.order:
        r = k.rooms[q]
        if r.far:                                                            # the loader wants four starts everywhere
            m = k.rooms[r.far].marks["start1"]; r.marks = {"start%d" % i: dict(at=(m["at"][0], r.y, m["at"][2]), yaw=0.0, x=m["x"], z=m["z"], y=r.y, up=None, loose=True) for i in range(1, 5)}
    for a, b in zip(k.order[:-1], k.order[1:]):                              # the kit wants a door from each room to the next one: none leads to a part, and some ways are the script's
        if b[0] == "s" or (a, b) in k.nodoor:
            k.ghosts.append(dict(id="", a=a, b=b, w=9, h=9)); k.doors.append(k.ghosts[-1])
    return n, bad


def check_hooks(k, out, tall=1.65):
    """THE GRAPPLE: every ring can be reached along the very arc the game flies (PitHook.Bend), nothing solid near it, and the feet end up on a flat place."""
    bad, say = [], []; H = (0.35, 0.95, 1.5)
    for key in k.real:
        M = k.rooms[key].marks; n = 0
        while "hook%d" % (n + 1) in M:
            n += 1; h = np.array(M["hook%d" % n]["at"]); m = M.get("land%d" % n); land = None if m is None else np.array(m["at"]); t = "%s hook%d" % (key, n)
            D = pr.cast(k.bvh, np.repeat(h[None], 14, 0), pk.unit_rows(np.array([(a, b, c) for a in (-1, 0, 1) for b in (-1, 1) for c in (-1, 0, 1) if (a, c) != (0, 0)] [:14], float)), 0.6)[0].min(); D < 0.55 and bad.append("%s only %.2f m free" % (t, D))
            if land is not None:
                a = np.arange(8) * math.pi / 4; R = land + np.stack([1.15 * np.sin(a), np.full(8, 0.5), 1.15 * np.cos(a)], 1); d = pr.cast(k.bvh, R, pr.DOWN, 3.0)[0]; np.abs(d - 0.5).max() > 0.25 and bad.append("%s: landing not flat (%.2f)" % (t, np.abs(d - 0.5).max())); c = float(pr.ring_clear(k.bvh, land[None], 1.4, H)[0]); c < 1.3 and bad.append("%s: landing only %.2f m clear" % (t, c)); u = float(pr.cast(k.bvh, land[None] + [0, 0.3, 0], pr.UP, 9.0)[0][0]); u < 2.2 and bad.append("%s: headroom %.2f" % (t, u))
            P = k.isles[key][0]; home = k.hop.get((key, n), "land%d" % (n - 1) if n > 1 else "start1")
            if home == "any":
                S = P
            elif home in M or home.startswith("hook"):
                p = np.array(M[home]["at"]); near = 9.0 if key in ("10", "11") else 1.2; S = np.array([p - [0, tall + 0.3, 0]]) if home.startswith("hook") else P[(np.hypot(P[:, 0] - p[0], P[:, 2] - p[2]) < near) & (np.abs(P[:, 1] - p[1]) < 0.4)]
            v = h - (S + [0, 1.4, 0]); r = np.linalg.norm(v, axis=1); S = S[(r > 5.0) & (r < 23.0) & (v[:, 1] < 14.0)]
            if not len(S):
                bad.append("%s: nobody at %s has it in reach (%s)" % (t, home, "%.1f m" % r.min() if len(r) else "no place")); continue
            S = S[np.random.default_rng(3).permutation(len(S))[:40]]; free = 0; spot = []
            for s in S:
                if land is None:
                    b = s - h; b[1] = 0; q = h + (b / np.linalg.norm(b) * 0.55 if np.linalg.norm(b) > 0.2 else 0) - [0, tall + 0.3, 0]
                else:
                    q = land + [0, 0.05, 0]
                d = q - s; f = math.hypot(d[0], d[2]); e = np.interp(min(1.0, max(0.0, d[1] / max(1.0, f))), [0, 1], [0.5, 0.22]) if d[1] > 0 else 0.5; o = s + [d[0] * e, max(0.0, d[1]) + (0.6 if land is None else 2.0) + 0.03 * f, d[2] * e]
                w = np.linspace(0, 1, 34)[:, None]; C = (1 - w) ** 2 * s + 2 * w * (1 - w) * o + w * w * q; L = np.diff(C, axis=0); G = np.linalg.norm(L, axis=1); Q = [pr.cast(k.bvh, C[:-1] + [0, v_, 0], L / G[:, None], 9.0)[0] - G for v_ in H]; near = pr.ring_clear(k.bvh, C[2:-2], 0.36, H); ok = min(float(q_.min()) for q_ in Q) > 0 and float(near.min()) > 0.33; free += ok
                if not ok:
                    i_ = min((int(np.argmax(q_ <= 0)) for q_ in Q if q_.min() <= 0), default=None); spot.append((C[i_] if i_ is not None else C[2 + int(np.argmin(near))], "hit" if i_ is not None else "near"))
            free < max(1, 0.25 * len(S)) and bad.append("%s: something stands in the arc from %s (%d of %d ways free; %s)" % (t, home, free, len(S), " ".join("%s(%.1f %.1f %.1f)" % (w_, *p_) for p_, w_ in spot[:5])))
        n and say.append("%s %d" % (key, n))
    out(not bad, "every hook flies free and lands well", "; ".join(bad) or ", ".join(say)); return not bad


def check_sealed(k, out):
    check_hooks(k, out)
    """Unseen walls round every room: rays from its middle to all sides must end on them, but for the doors."""
    from mapforge.mapdata import _box_tris
    T = BVH(np.concatenate([_box_tris(b).astype(np.float32) for b in k.s.boxes if b.get("sourceLayer", 1) != 1])); g = np.random.default_rng(1); bad = []
    for key in k.real:
        r = k.rooms[key]; n = 4000; O = np.stack([g.uniform(r.lo[0] + 0.5, r.hi[0] - 0.5, n), g.uniform(r.y + r.low, r.y + r.h - 0.5, n), g.uniform(r.lo[1] + 0.5, r.hi[1] - 0.5, n)], 1); a = g.uniform(0, 2 * math.pi, n); D = np.stack([np.cos(a), np.zeros(n), np.sin(a)], 1); t, tri = pr.cast(k.bvh if hasattr(r, "walls") else T, O, D, 200.0); e = O + D * t[:, None]; q = 2.4 if hasattr(r, "walls") else 0.6; miss = (e[:, 0] < r.lo[0] - q) | (e[:, 0] > r.hi[0] + q) | (e[:, 2] < r.lo[1] - q) | (e[:, 2] > r.hi[1] + q)
        for d in k.doors:
            if d["id"] and key in (d["a"], d["b"]):
                c = np.array(d["at"]); f = np.array([d["f"][0], 0, d["f"][1]]); v = D @ f; u = O + D * (((c - O) @ f) / np.where(abs(v) < 1e-6, 1e-6, v))[:, None]; miss &= ~((np.linalg.norm((u - c)[:, [0, 2]], axis=1) < d["w"] / 2 + 0.5) & (O[:, 1] > c[1] - 0.6) & (O[:, 1] < c[1] + d["h"] + 0.2))
        if miss.any():
            bad.append("%s %d of %d near (%.1f, %.1f, %.1f)" % (key, miss.sum(), n, *O[np.flatnonzero(miss)[0]]))
    out(not bad, "nobody flies out of a room", ", ".join(bad) or "unseen walls on all sides"); return not bad


def check_backs(k, out, n=500):
    """From every place to stand: is the back of a one sided face seen? (of parts that are never seen together only the first)"""
    keep = {key: set(k.rooms[key].see) for key in k.real}
    for key in k.real:
        k.rooms[key].see = {q for q in keep[key] if q not in k.alt}
    isles = dict(k.isles)
    for key, c in k.round.items():
        P, own = k.isles[key]; q = np.hypot(P[:, 0] - c[0], P[:, 2] - c[1]) < 49.0; k.isles[key] = (P[q], own[q])
    for key in k.real:                                                       # the wind stands on roofs 20 m up, nobody else does: look from where a mark is, and 2.5 m above the highest
        top = max(m["at"][1] for q, m in k.rooms[key].marks.items() if q.rstrip("0123456789") in air.STAND and m["y"] is None) + 2.5; P, own = k.isles[key]; q = P[:, 1] < top; k.isles[key] = (P[q], own[q]); len(q) - q.sum() and print("  note: %s backs are looked for below y %.1f (%d of %d places)" % (key, top, q.sum(), len(q)))
    ok = air.check_backs(k, out, n); k.isles = isles
    for key in k.real:
        k.rooms[key].see = keep[key]
    return ok


def table(k, lines, chunks=None, out=None, stat=None, f=pr.table):
    """The kit's table; of the parts that are never seen together only the heaviest counts."""
    keep = {key: set(k.rooms[key].see) for key in k.order}; tri = {}
    for it in k.s.items:
        if it.visible:
            tri[k.room_of[id(it)]] = tri.get(k.room_of[id(it)], 0) + it.mesh.nt
    for key in k.real:
        a = [q for q in keep[key] if q in k.alt]; k.rooms[key].see = keep[key] - set(a) | ({max(a, key=lambda q: tri.get(k.rooms[q].i, 0))} if a else set())
    f(k, lines, chunks, out, stat)
    for key in k.order:
        k.rooms[key].see = keep[key]


class RoomLook(air.RoomLook):
    """The room you are in, its parts (without the alternatives), its neighbors. A shot may say parts=[...] (only these) or near=False."""
    def show(self, key, parts, near):
        now = (key, tuple(sorted(parts)), near)
        if self.now == now:
            return
        self.now = now; on = np.isin(self.own, [c for q in [key, *parts, *([q for q in self.sees[key] if q[0] != "s"] if near else [])] for c in self.of[q]]); md = self.md; a, b = on & ~self.see_thru, on & self.see_thru; self.I0, self.I1, self.m0 = md.I[a], md.I[b], md.tri_mat[a]; self.b0 = BVH(md.P[self.I0]); self.b1 = BVH(md.P[self.I1]) if b.any() else None

    def sample(self, name, uv, lod):
        return rk.Look.sample(self, name, uv, np.minimum(lod * 0.12, 0.004) if "pit9_" in name else lod)


def draw_part(k, q):
    from PIL import Image
    todo = json.load(open(os.path.join(k.stage, "shots.json"))); lk = RoomLook(k); mine = sorted(todo["shots"], key=lambda s: (s["room"], s["name"]))[q::todo["jobs"]]
    for sh in mine:
        see = [s for s in lk.sees[sh["room"]] if s[0] == "s"]; parts = sh.get("parts") or [s for s in see if s not in k.alt]; lk.show(sh["room"], parts, sh.get("near", False)); Image.fromarray((lk.render(sh, int(sh["width"] * todo["scale"]), int(sh["height"] * todo["scale"])) * 255 + 0.5).astype(np.uint8)).save(os.path.join(k.previews, sh["name"] + ".png"))


# =============================================================================================== taught to the kit
def teach(k):
    tidy, settle = rk.Kit.tidy, rk.Kit.settle

    def alone(f, parts):
        """Parts may overlap each other in the world but the kit's tidying must look at each one alone."""
        def g(self, *a, **kw):
            of = {id(it): self.room_of.get(id(it), 0) for it in self.s.items if it.visible}; keep = [it for it in self.s.items if it.visible]; n = len(self.real); out = None; soft = {self.mat[q].name for q in self.unlit | {"decal"} | self.two_sided if q in self.mat}
            for q in [None] + (list(range(n, len(self.order))) if parts else []):
                for it in keep:
                    it.visible = of[id(it)] < n if q is None else of[id(it)] == q
                if q is not None:                                            # tidy wants at least one solid thing to look at
                    min((it for it in keep if of[id(it)] < n and self.s.mats[it.mat].name not in soft), key=lambda it: it.mesh.nt).visible = True
                out = f(self, *a, **kw) if any(it.visible for it in keep) else out
            for it in keep:
                it.visible = True
            return out
        return g
    rk.Kit.tidy, rk.Kit.settle = alone(tidy, True), alone(settle, False); plan_, json_ = pr.draw_plan, pr.pit_json

    def plan2(k, path):
        [k.doors.remove(g) for g in k.ghosts]; k.ghosts.clear(); keep = k.rooms; k.rooms = {q: r for q, r in keep.items() if not r.far}; plan_(k, path); k.rooms = keep

    def json2(k, out, chunks, bake):
        doc, stat = json_(k, out, chunks, bake); inair = {}
        for r in doc["rooms"]:
            q = k.rooms[r["id"]]
            if not q.far:
                r["boxes"][0][1], r["boxes"][0][4] = round(q.y + q.low, 2), round(q.y + q.h, 2); inair[r["id"]] = [n for n, m in q.marks.items() if m["y"] is not None]
            else:
                r["see"] = [q.far]; r["part"] = q.far
        doc["inair"] = inair; doc["strip"] = dict(k.strip); far = {}
        for q in k.real:                                                     # how far a camera in this room must see
            r = k.rooms[q]; O = np.array([(x, y, z) for x in (r.lo[0], r.hi[0]) for y in (r.y + 1.0, r.y + 14.0) for z in (r.lo[1], r.hi[1])]); own = {r.i} | {k.rooms[p].i for p in r.see}; far[q] = max(float(np.linalg.norm(it.mesh.P[:, None] - O[None], axis=2).max()) for it in k.s.items if it.visible and k.room_of.get(id(it)) in own and it.mesh.nt)
        doc["far"] = int(math.ceil(max(far.values()) / 10.0) * 10); print("  note: the camera must see %d m (%s)" % (doc["far"], ", ".join("%s %.0f" % v for v in far.items()))); json.dump(doc, open(os.path.join(out, "pit.json"), "w"), separators=(",", ":")); return doc, stat
    pr.resolve_marks, pr.draw_plan, pr.pit_json, pr.check_walk, pr.check_sealed, pr.check_slits, pr.find_see, pr.probes, pr.draw_part, pr.table, pitkit_nav.check, rk.Bake = resolve_marks, plan2, json2, air.check_walk, check_sealed, check_backs, lambda k: None, air.probes, draw_part, table, air.nav_check, CityBake
