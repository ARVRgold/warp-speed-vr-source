"""build_floor10_kit - what floor 10 of THE PIT needs beyond the kit: open rooms (from floors 4 and 9) that all lie in the same big place, a lamp
that is their sun, stand-ins for things another lane makes, water in one room, and pictures with it."""
import json
import math
import os
import sys

import numpy as np

import build_floor4_air as air
import build_floor5_sea as sea
import build_floor9_city as city
import pitkit as pk
import pitkit_run as pr
import roomkit as rk
from pitkit import mf, rgb, unit  # noqa: F401

STAND = ("start", "foe", "item", "exit", "stomp", "cover", "stage", "trigger", "fuse", "plug", "ally", "crowd", "drum", "bass", "guitar", "keys", "pedal", "land", "raft", "climb", "top", "gate", "deck", "panel", "bench", "cable", "mike", "seat")
OUTSIDE = ("outside", "way", "wing", "hook", "strip", "wave", "hand", "hole", "orbit", "high", "ride", "trophy", "walkie", "lamp", "surface", "bottom", "swim", "crumb", "greet", "band", "puppet", "string", "eye", "socket", "click", "switch", "ceiling", "boss", "crown", "wall")
WATER = {"04": ((0.03, 0.24, 0.30), 0.022, 5.4)}                             # room: deep color, haze, height of the surface in the world (floor 5's words)


# =============================================================================================== light: a bulb that is the sun, a blue window, a warm ceiling
class Light(object):
    """Of one room: sun = (direction to the bulb, color, power), moon = (direction to the window, color, power), sky = colors from above, from the side, from below."""
    def __init__(self, sun=None, moon=None, sky=("#000000", "#000000", "#000000"), power=(1.0, 1.0, 1.0)):
        self.sun = [(unit(d), rgb(c) * q) for d, c, q in (v for v in (sun, moon) if v)]
        self.sky = [rgb(c) * p for c, p in zip(sky, power)]


DARK = Light()


class HomeBake(rk.Bake):
    def __init__(self, kit, items):
        super().__init__(kit, items); self.keys = kit.real; self.lo = np.array([(kit.rooms[q].lo[0], kit.rooms[q].y + kit.rooms[q].low, kit.rooms[q].lo[1]) for q in self.keys]); self.hi = np.array([(kit.rooms[q].hi[0], kit.rooms[q].y + kit.rooms[q].h, kit.rooms[q].hi[1]) for q in self.keys]); self.of = [kit.sun_of.get(q, DARK) for q in self.keys]

    def whose(self, P):
        best, who = np.full(len(P), 1e9), np.zeros(len(P), int)
        for i, (a, b) in enumerate(zip(self.lo, self.hi)):
            d = np.maximum(np.maximum(a - P, P - b), 0) @ np.ones(3); q = d < best; best[q] = d[q]; who[q] = i
        return who

    def direct(self, P, N):
        E = super().direct(P, N); who = self.whose(P)
        for i in np.unique(who):
            for L, c in self.of[i].sun:
                f = np.flatnonzero((who == i) & (N @ L > 0.02))
                if len(f):
                    t1, t2 = rk._basis(L[None]); vis = np.zeros(len(f))
                    for a, b in ((0.03, 0.0), (-0.02, 0.03), (-0.02, -0.03)):      # a lamp has a size: soft edges
                        d = unit(L + a * t1[0] + b * t2[0]); vis += ~np.asarray(self.bvh.occluded(P[f] + N[f] * 0.06, np.broadcast_to(d, (len(f), 3)), 200.0))
                    E[f] += c * ((N[f] @ L) * vis / 3)[:, None]
        return E

    def gather(self, P, N, n, seed=0):
        t, b = rk._basis(N); O = P + N * 0.06; out = np.zeros((len(P), 3)); who = self.whose(P); up, rim, low = (np.array([q.sky[i] for q in self.of])[who] for i in range(3))
        for q in rk._dirs(n, seed):
            d = t * q[0] + b * q[1] + N * q[2]; _, tri, _, _ = self.bvh.intersect(O, d, 200.0); hit = np.asarray(tri) >= 0; u = np.clip(d[:, 1:2], -1, 1); a = np.abs(u) ** 0.7; s = np.where(u > 0, rim * (1 - a) + up * a, rim * (1 - a) + low * a); out += np.where(hit[:, None], self.rad[np.maximum(tri, 0)], s)
        return out / n


ALLY = {"ally1": ("baggageclaim", 1.4, 0), "ally2": ("colonelkernel", 1.0, 0), "ally3": ("subwoofer", 1.05, 0), "ally4": ("headliner", 0.125, 0), "ally5": ("angler", 0.16, 1.1), "ally6": ("supernova", 0.32, 1.06), "ally7": ("earworm", 0.20, 0), "ally8": ("hoardrock", 0.12, 0.30), "ally9": ("kingconga", 0.05, 0.08)}      # sizes from lane F10


# =============================================================================================== the kit at home
class Home(city.City):
    """sun_of[room] = Light. stand(): a colored box where another lane's piece goes (drawn only while that piece is missing)."""
    def __init__(self, *a):
        super().__init__(*a); q = os.environ.get("L10_STANDINS", "0"); self.sun_of, self.standins, self.show_standins, self.pieces = {}, {}, q != "0", q == "real"      # 1: colored boxes; real: the pieces themselves, for pictures only
        assert not (self.pieces and "--install" in sys.argv), "real pieces are for pictures only"

    def unseen(self, x0, y0, z0, x1, y1, z1):
        """A wall nobody sees, for players only. Heights from the room's level."""
        y = self.cur.y; self.s.box_collider(((x0 + x1) / 2, y + (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), name="wall", layer="player")

    def fence(self, a, b, y0=-1.0, y1=14.0, t=0.2):
        """An unseen wall from a to b (x, z), along x or along z."""
        x0, x1 = sorted((a[0], b[0])); z0, z1 = sorted((a[1], b[1])); self.unseen(x0 - t / 2, y0, z0 - t / 2, x1 + t / 2, y1, z1 + t / 2)

    def piece(self, what):
        """The installed piece itself, colored from its skin, standing in the first pictures of its idle. For pictures only."""
        what, scale, up = ALLY.get(what, (what, 0.85 if what == "trophystand" else 1.0, 0.0)); q = "/tmp/l10_pieces/%s.npz" % what      # written by floor10/build/tools/pieces.py
        if not os.path.exists(q):
            print("no piece", what); return
        f = np.load(q); m = mf.Mesh(f["P"].astype(float) * scale + [0, up, 0], f["F"], f["N"].astype(float), np.zeros((len(f["P"]), 2))); m.C[:, :3] = np.float32(f["C"] * (0.62 + 0.38 * np.clip(f["N"][:, 1:2] * 0.7 + 0.5, 0, 1))); self.B("far", m)

    def show(self, what, x, y, z, yaw):
        """Only in pictures with real pieces: who fights here."""
        if self.pieces:
            key, M = self.cur.key, self.M.copy(); keep = (self.cur, self.group, self.floor_y, self.clear); self.far("s%sx" % key); self.M = M
            with self.here(x, z, yaw, y):
                self.piece(what)
            self.cur, self.group, self.floor_y, self.clear = keep; self.M = M

    def stand(self, what, x, y, z, yaw, w, h, d, color="#e8e0ff", mid=False, solid=True, step=None):
        """A place for the prop `what` (w x h x d m, origin on the ground or in its middle): noted in pit.json; solid: its collider stays here for ever."""
        r = self.cur; at = self._pt((x, y, z)); y0 = y - (h / 2 if mid else 0); self.standins.setdefault(r.key if not r.far else r.far, []).append(dict(prop=what, at=[round(float(q), 3) for q in at], yaw=round((yaw + math.degrees(math.atan2(self.M[0, 2], self.M[2, 2]))) % 360, 1), size=[w, h, d], solid=bool(solid)))
        if solid and not r.far:
            with self.here(x, z, yaw, y0):
                self.block((0, h / 2, 0), (w, h, d), "wood " + what)
        if self.show_standins:
            key, M = r.key, self.M.copy(); part = "s%sx" % (r.key if not r.far else r.far); keep = (self.cur, self.group, self.floor_y, self.clear); self.far(part); self.M = M
            with self.here(x, z, yaw, y0):
                if self.pieces:
                    self.piece(what)
                else:
                    self.P(mf.box(w, h, d), color); self.glow(mf.box(w * 0.3, 0.02, d * 0.3).move(0, h + 0.005, d * 0.25), "#ffffff", 1.0)      # white: its front
            self.cur, self.group, self.floor_y, self.clear = keep; self.M = M; del key


# =============================================================================================== pictures: the room, its parts, its water
class RoomLook(city.RoomLook):
    water = None

    def sample(self, name, uv, lod):
        return rk.Look.sample(self, name, uv, np.minimum(lod * 0.12, 0.004) if "pit10_" in name else lod)

    def shade(self, o, d, px, depth=0):
        col = super().shade(o, d, px, depth)
        if self.water is not None:                                           # the same water as in the game's rooms of floor 5: haze and deep color between the eye and what it sees
            t0, tri, _, _ = self.b0.intersect(o, d, 900.0); far = np.where(np.asarray(tri) >= 0, t0, 200.0); col = np.clip(sea.wet(np.clip(col, 0, 1), o + d * far[:, None], o[0], None, self.water), 0, 1)
        return col


def draw_part(k, q):
    from PIL import Image
    todo = json.load(open(os.path.join(k.stage, "shots.json"))); lk = RoomLook(k); mine = sorted(todo["shots"], key=lambda s: (s["room"], s["name"]))[q::todo["jobs"]]
    for sh in mine:
        see = [s for s in lk.sees[sh["room"]] if s[0] == "s"]; parts = sh.get("parts") or [s for s in see if (s[3:4] != "g" or s in sh.get("alt", ("s10g1", "s11g1"))) and s not in sh.get("without", ())]; W = WATER.get(sh["room"]); lk.water = (W[0], W[1], W[2]) if W else None; lk.show(sh["room"], parts, sh.get("near", False))
        Image.fromarray((lk.render(sh, int(sh["width"] * todo["scale"]), int(sh["height"] * todo["scale"])) * 255 + 0.5).astype(np.uint8)).save(os.path.join(k.previews, sh["name"] + ".png"))


def check_sealed(k, out):
    """Unseen walls round every room, as on floor 9, but a round room is asked only from places that lie in it."""
    from mapforge.mapdata import _box_tris
    from mapforge.raycast import BVH
    city.check_hooks(k, out); T = BVH(np.concatenate([_box_tris(b).astype(np.float32) for b in k.s.boxes if b.get("sourceLayer", 1) != 1])); g = np.random.default_rng(1); bad = []
    for key in k.real:
        r = k.rooms[key]; n = 6000; wall = hasattr(r, "walls"); O = np.stack([g.uniform(r.lo[0] + 0.5, r.hi[0] - 0.5, n), g.uniform(r.y + r.low, r.y + r.h - 0.5, n), g.uniform(r.lo[1] + 0.5, r.hi[1] - 0.5, n)], 1); O = O[pk.inside(r.poly, O[:, 0], O[:, 2]) & (pk.edge_distance(r.poly, O[:, 0], O[:, 2]) > 0.4)]; a = g.uniform(0, 2 * math.pi, len(O)); D = np.stack([np.cos(a), np.zeros(len(O)), np.sin(a)], 1)
        t = pr.cast(k.bvh if wall else T, O, D, 200.0)[0]; e = O + D * t[:, None]; miss = ~pk.inside(r.poly, e[:, 0], e[:, 2]) & (pk.edge_distance(r.poly, e[:, 0], e[:, 2]) > (2.4 if wall else 0.6))
        for d in k.doors:
            if d["id"] and key in (d["a"], d["b"]):
                c = np.array(d["at"]); f = np.array([d["f"][0], 0, d["f"][1]]); v = D @ f; u = O + D * (((c - O) @ f) / np.where(abs(v) < 1e-6, 1e-6, v))[:, None]; miss &= ~((np.linalg.norm((u - c)[:, [0, 2]], axis=1) < d["w"] / 2 + 0.5) & (O[:, 1] > c[1] - 0.6) & (O[:, 1] < c[1] + d["h"] + 0.2))
        miss.any() and bad.append("%s %d of %d near (%.1f, %.1f, %.1f)" % (key, miss.sum(), len(O), *O[np.flatnonzero(miss)[0]]))
    out(not bad, "nobody flies out of a room", ", ".join(bad) or "unseen walls on all sides"); return not bad


def teach(k):
    air.STAND, city.OUTSIDE = STAND, OUTSIDE; city.teach(k); json_ = pr.pit_json

    def json2(k, out, chunks, bake):
        doc, stat = json_(k, out, chunks, bake); doc["water"] = {q: dict(deep=list(w[0]), haze=w[1], top=w[2]) for q, w in WATER.items()}; doc["standins"] = k.standins if k.show_standins else {}; doc["things"] = k.standins; json.dump(doc, open(os.path.join(out, "pit.json"), "w"), separators=(",", ":")); return doc, stat
    pr.pit_json, pr.draw_part, pr.check_sealed, rk.Bake = json2, draw_part, check_sealed, HomeBake
