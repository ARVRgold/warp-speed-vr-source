"""build_floor6_space - what floor 6 of THE PIT (SPACE BAR) needs beyond floor 5's kit (rooms one floats through): walls that are not there (open space, glass),
one white sun with crisp shadows for the rooms that see it, one far shell with stars and the big planet, and a city that can sink (a room of its own chunks)."""
import json
import math
import os

import numpy as np

import pitkit as pk
import pitkit_run as pr
import build_floor5_sea as sea
from build_floor5_sky import dirs, painted, star4
from pitkit import mf, rgb, smoothstep, unit, unit_rows  # noqa: F401

R_SHELL, FAR = 320.0, 480.0                                                  # the far shell; what the camera of the game has to see on this floor
PLANET = (300.0, -8.0, 34.0)                                                 # azimuth, elevation, radius in degrees: the same from every room
SUN = (228.0, 36.0); SUNNY = {}; OUT = {"03": 45.0, "08": 45.0}               # where the sun stands; room -> how much of it falls in; how far outside a room its things still get it
WEIGHTLESS = ("02", "03", "05", "06", "07", "10", "11")
sea.OUTSIDE.clear(); sea.OUTSIDE.update({"01": ("city", "rocket"), "04": ("outside",), "08": ("rock", "behind"), "11": ("home",)})
sea.SMALL = ("lever", "van", "seat", "window", "rail", "hatch", "bar", "stool", "slide", "jukebox", "turret", "mirror", "wind", "rover", "hold", "boss", "echo", "plant", "drum", "cockpit", "rocket", "orb", "moon", "up", "exit")
sea.STAND = ("start", "foe", "item", "bar", "stool", "rover", "yard", "cockpit"); sea.WATER.clear(); sea.WEATHER.clear(); sea.PALE.clear(); sea.GLOOM.clear()


class Space(sea.Sea):
    """void: rooms without any shell. air[key](C, N): which triangles of the shell are not there at all (open space). glass[key](C, N): which are glass: not drawn, but solid."""
    def __init__(self, *a):
        super().__init__(*a); self.void, self.air, self.glass = set(), {}, {}; self.sun_dir = dirs(*SUN); self.sun_e = np.zeros(3)

    def _skin(self, mesh, look, r, collide="mesh", solid=None):
        if self._shelling and mesh is not None and mesh.nt:
            if r.key in self.void or look is None or look[0] is None:
                return
            if r.key in self.air:
                q = [None if m is None else self._keep(m, self.air[r.key]) for m in (mesh, solid)]; mesh, solid = q
                if mesh.nt == 0:
                    return
            if r.key in self.glass:
                solid = solid if solid is not None else mesh.copy(); seen = self._keep(mesh, self.glass[r.key])
                if collide:
                    self.cbins.setdefault(look[0], []).append(solid.copy())
                collide = None; mesh = seen; solid = None
                if mesh.nt == 0:
                    return
        pk.Pit._skin(self, mesh, look, r, collide, solid)

    def _behind(self, r, O, D, N, L, ops, v0, v1, thick=0.5):
        if r.key == "03":                                                    # the invisible walls of open space reach from slab to slab
            v0, v1 = r.y - 0.4, r.y + r.h + 0.4
        super()._behind(r, O, D, N, L, ops, v0, v1, thick)

    @staticmethod
    def _keep(m, gone):
        T = np.asarray(m.P, float)[m.I]; return m.select(~gone(T.mean(1), unit_rows(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]))))

    def lit(self, P):
        """How much sun a place may get (0: its room has none)."""
        w = np.zeros(len(P))
        for key, v in SUNNY.items():
            if key in self.rooms:
                r = self.rooms[key]; q = OUT.get(key, 0.6); w = np.where((P[:, 0] > r.lo[0] - q) & (P[:, 0] < r.hi[0] + 0.6) & (P[:, 2] > r.lo[1] - 0.6) & (P[:, 2] < r.hi[1] + 0.6) & (P[:, 1] > r.y - 3 - (q > 1) * 20) & (P[:, 1] < r.y + r.h + 2 + (q > 1) * 20), v, w)
        return w


def sun_in_bake():
    old = pk.rk.Bake.direct

    def direct(self, P, N):
        E = old(self, P, N); k = self.kit
        if not hasattr(k, "lit"):
            return E
        w = k.lit(np.asarray(P, float)); L = k.sun_dir; up = N @ L; f = np.flatnonzero((up > 0.01) & (w > 0))
        if len(f):
            O = P[f] + N[f] * 0.06; t1, t2 = pk.rk._basis(L[None]); vis = np.zeros(len(f))
            for a, b in ((0.005, 0.0), (-0.003, 0.0045), (-0.003, -0.0045)):
                d = unit(L + a * t1[0] + b * t2[0]); vis += ~np.asarray(self.bvh.occluded(O, np.broadcast_to(d, (len(f), 3)), 110.0))
            E[f] += np.array([1.0, 0.965, 0.90]) * (up[f] * vis / 3 * w[f])[:, None]
        return E
    pk.rk.Bake.direct = direct


# =============================================================================================== the sky of this floor
def basis(az, el):
    n = dirs(az, el); r = unit(np.cross([0, 1.0, 0], n)); return n, r, np.cross(n, r)                    # toward it, its right as seen from inside, its up


def at_angle(n, r, u, R, x, y):
    """A point of the sphere: x to the right and y up, in degrees from the direction n."""
    x, y = np.asarray(x, float), np.asarray(y, float); a = np.radians(np.hypot(x, y)); q = np.arctan2(y, x); return R * (np.cos(a)[..., None] * n + np.sin(a)[..., None] * (np.cos(q)[..., None] * r + np.sin(q)[..., None] * u))


def star2(p, c, r):
    """A small star: one square on its corner."""
    f = unit(c - p); u = unit(np.cross([0, 1.0, 0.001], f)); v = np.cross(f, u); return mf.Mesh(np.array([p + u * r, p + v * r, p - u * r, p - v * r]), np.array([(0, 1, 2), (0, 2, 3)]), np.tile(f, (4, 1)), np.zeros((4, 2)))


RINGS = ((1.30, 1.36, "#c86a3a"), (1.375, 1.46, "#f0b060"), (1.47, 1.55, "#d88848"), (1.56, 1.60, "#8a4a3a"), (1.66, 1.78, "#f4cc88"), (1.79, 1.86, "#e09a58"), (1.875, 1.96, "#f8dca0"), (2.02, 2.05, "#a85a48"), (2.08, 2.16, "#d08a60"))


def heaven(k, c, stars=420, planet=True, seed=5, low=-90.0, shade=1.0, R=R_SHELL):
    """Black, stars, the planet with its rings: never nearer than 200 m. c: the middle of the room that sees it."""
    c = np.asarray(c, float); m = mf.sphere(R, 28, 14).move(*c); T = m.P[m.I]; m = m if ((T.mean(1) - c) * np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])).sum(1).mean() < 0 else m.flip(); M = k.M; k.M = None; k.glow(m, "#07060f"); g = np.random.default_rng(seed)
    for i in range(stars):
        d = unit(g.normal(size=3)); az, el = math.degrees(math.atan2(d[0], d[2])), math.degrees(math.asin(d[1]))
        if el < low or planet and math.degrees(math.acos(np.clip(d @ dirs(*PLANET[:2]), -1, 1))) < PLANET[2] + 1:
            continue
        big = g.random() < 0.10; k.glow((star4 if big else star2)(c + d * (R - 4), c, float(g.uniform(2.4, 4.2) if big else g.uniform(0.55, 1.35))), ("#fff6e0", "#ffffff", "#ffd8b0", "#d0e4ff")[int(g.integers(0, 4))], (1.0 if big else float(g.uniform(0.55, 1.0))) * shade)
    if not planet:
        k.M = M; return
    n, r, u = basis(*PLANET[:2]); rad = PLANET[2]; tilt = math.radians(-24.0); squash = 0.27

    def ring(front):                                                         # an ellipse round the planet; its front half passes before the planet, the other behind
        for a0, a1, col in RINGS:
            t = np.linspace(math.pi, 2 * math.pi, 41) if front else np.linspace(0, math.pi, 41); P, C = [], []
            for q in (a0, a1):
                x, y = q * rad * np.cos(t), q * rad * squash * np.sin(t); X, Y = x * math.cos(tilt) - y * math.sin(tilt), x * math.sin(tilt) + y * math.cos(tilt); P.append(c + at_angle(n, r, u, R - (14 if front else 8), X, Y)); s = 0.62 + 0.38 * smoothstep(1.2, -0.7, np.cos(t)); s = s * (1 if front else 0.35 + 0.65 * smoothstep(0.35, 0.72, np.abs(np.cos(t) + 0.10))); C.append(rgb(col) * s[:, None] * shade)
            I = [v for j in range(40) for v in ((j, j + 1, 42 + j), (j, 42 + j, 41 + j))]; k.B("glow", painted(np.concatenate(P), I, np.concatenate(C), unit_rows(c - np.concatenate(P))))
    ring(False); w = 80; q = np.array([0.24, 0.46, 0.66, 0.84, 1.0]); th = np.arange(w) * 2 * math.pi / w; X, Y = np.r_[0.0, np.outer(q, np.cos(th)).ravel()], np.r_[0.0, np.outer(q, np.sin(th)).ravel()]; P = c + at_angle(n, r, u, R - 11, X * rad, Y * rad); I = np.array([(0, 1 + j, 1 + (j + 1) % w) for j in range(w)] + [v for i in range(4) for j in range(w) for a, b in [(1 + i * w + j, 1 + i * w + (j + 1) % w)] for v in ((a, a + w, b + w), (a, b + w, b))])
    if "sky" in k.mat:
        u0, v0, u1, v1 = k.cells_["planet"]; UV = np.stack([u0 + (u1 - u0) * (X * 0.983 + 1) / 2, v0 + (v1 - v0) * (Y * 0.983 + 1) / 2], 1); q = mf.Mesh(P, I, unit_rows(c - P), UV); T = P[I]; q.I = I if ((c - T.mean(1)) * np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])).sum(1).mean() > 0 else I[:, ::-1]; k.B("sky", q, (shade,) * 3)
    ring(True); k.M = M


# =============================================================================================== marks and checks
def resolve_marks(k):
    bvh = k.bvh; bad = []; n = 0; must = ["%s%d" % (q, i + 1) for q, c in (("start", 4), ("item", 4), ("foe", 8), ("high", 8)) for i in range(c)] + ["exit"]
    for key in k.order:
        r = k.rooms[key]
        for nm, m in r.marks.items():
            n += 1; x, z = m["x"], m["z"]
            if m["y"] is None:
                y0 = r.y + (m["up"] if m["up"] is not None else float(r.ground(x, z)) + 1.0); t, tri = pr.cast(bvh, [(x, y0, z)], pr.DOWN, 14.0)
                if tri[0] < 0:
                    bad.append("%s %s: no floor at (%.1f, %.1f)" % (key, nm, x, z)); m["at"] = (x, r.y, z); continue
                m["at"] = (x, y0 - float(t[0]), z)
            else:
                m["at"] = (x, m["y"], z)
            if nm.startswith(sea.OUTSIDE.get(key, ("-",))) or key == "ride":
                continue
            if not pr.rk_inside(r, x, z) and not m["loose"]:
                bad.append("%s %s: outside its room (%.1f, %.1f)" % (key, nm, x, z)); continue
            if m["loose"] or nm.startswith(sea.SMALL):
                continue
            up = (0.45, 1.0, 1.6) if m["y"] is None else (0.0,); need = 0.32; got = pr.ring_clear(bvh, np.array([m["at"]]), need + 0.05, up)[0]; bad += ["%s %s: only %.2f m free around (%.1f, %.1f, %.1f)" % (key, nm, got, *m["at"])] if got < need else []
            if m["y"] is None:
                t, _ = pr.cast(bvh, np.array([m["at"]]) + [0, 0.3, 0], pr.UP, 20); bad += ["%s %s: headroom %.2f m" % (key, nm, t[0] + 0.3)] if t[0] + 0.3 < 1.9 else []
        if key not in ("ride", "01b"):
            bad += ["%s: no mark %s" % (key, q) for q in must if q not in r.marks]
    for a, b in zip(k.order[:-1], k.order[1:]):
        if (a, b) in k.nodoor:
            k.doors.append(dict(id="", a=a, b=b, w=9, h=9, at=(0, 999, 0), f=(0, 1), deep=0.1, yaw=0, kind=""))
    return n, bad


def merge(doc):
    doc["marks"]["01b"] = {n: m for n, m in doc["marks"]["01b"].items() if not n.startswith("start")}
    return merge_(doc)


def merge_(doc):
    """Yard and cockpit are one room of the story; the city that sinks is a room of its own that only 01 sees (its chunks can be moved)."""
    R = {r["id"]: r for r in doc["rooms"]}; a, b, c = R["01"], R["01b"], R["ride"]; a["boxes"] += b["boxes"]; a["chunks"] += b["chunks"]; c["id"], c["name"] = "city", "THE CITY"; swap = {"01b": "01", "ride": "city"}
    for r in doc["rooms"]:
        r["see"] = sorted({swap.get(q, q) for q in r["see"]} - {r["id"]})
    a["see"] = sorted({swap.get(q, q) for q in a["see"] + b["see"]} - {"01"}); doc["rooms"] = [r for r in doc["rooms"] if r["id"] != "01b"]; doc["marks"]["01"].update(doc["marks"].pop("01b")); doc["marks"]["city"] = doc["marks"].pop("ride")
    for d in doc["doors"]:
        d["a"], d["b"] = swap.get(d["a"], d["a"]), swap.get(d["b"], d["b"])
    return doc


def teach(k, linked, nodoor):
    sun_in_bake(); sea.teach(k, linked, nodoor); json5, slits5, cast5 = pr.pit_json, pr.check_slits, pr.cast

    def json6(k, out, chunks, bake):
        doc, stat = json5(k, out, chunks, bake); doc.pop("water", None); doc = merge(doc); doc["inair"] = {("city" if q == "ride" else q): v for q, v in doc["inair"].items() if q != "01b"}; doc["inair"]["01"] += [n for n, m in k.rooms["01b"].marks.items() if m["y"] is not None]; doc["weightless"] = list(WEIGHTLESS); doc["far"] = FAR; doc["sun"] = [round(float(v), 3) for v in k.sun_dir]; json.dump(doc, open(os.path.join(out, "pit.json"), "w"), separators=(",", ":")); return doc, stat

    def slits6(k, out, n=420):                                               # the shell stands far away: look farther than the kit does
        pr.cast = lambda b, O, D, far: cast5(b, O, D, 2 * FAR if far > 200 else far)
        try:
            return slits5(k, out, n)
        finally:
            pr.cast = cast5
    files5 = pr.files

    def files6(k, gameplay=None):
        far = k.s.camera_far; k.s.camera_far = lambda v: far(FAR)
        return files5(k, gameplay)

    pr.resolve_marks, pr.pit_json, pr.check_slits, pr.files, pr.draw_part = resolve_marks, json6, slits6, files6, draw_part


class Look(sea.RoomLook):
    """As floor 5's, but the camera of this floor sees FAR meters."""
    def __init__(self, kit):
        super().__init__(kit); kit.linked = [("01", "city")]

    def room(self, key, open_=()):
        super().room({"01b": "01"}.get(key, key), open_)


def draw_part(k, q):
    from PIL import Image
    import re, inspect                                                       # noqa: E401
    src = inspect.getsource(sea.RoomLook.shade); src = re.sub(r"\(far > 200\.0\)", "(far > %.1f)" % FAR, src).replace("far[gone] = 200.0", "far[gone] = %.1f" % FAR).replace('np.minimum(lod * 0.12, 0.004) if "pit5_" in r["color"]', 'np.minimum(lod * 0.12, 0.0006 if "sky" in r["color"] else 0.004) if "pit6_" in r["color"]'); ns = dict(vars(sea)); exec("class _S:\n" + src, ns); Look.shade = ns["_S"].shade
    todo = json.load(open(os.path.join(k.stage, "shots.json"))); lk = Look(k)
    for sh in sorted(todo["shots"], key=lambda s: s["room"])[q::todo["jobs"]]:
        lk.water = None; lk.room(sh["room"], tuple(sh.get("open", ()))); Image.fromarray((lk.render(sh, int(sh["width"] * todo["scale"]), int(sh["height"] * todo["scale"])) * 255 + 0.5).astype(np.uint8)).save(os.path.join(k.previews, sh["name"] + ".png"))
