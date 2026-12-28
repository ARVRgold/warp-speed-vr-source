#!/usr/bin/env python3
"""Floor 3 of THE PIT: DEAD AIR. The house of MISTER HUSH, an office tower buried upside down: fourteen rooms from the reception to the night sky.
    /home/you/ashfall/campaign/speed/pit/floors/bake.sh build_floor3.py [--plan | --fast | --only=04 | --install]
You walk on their ceiling: lamps and vents lie in the floor, desks and carpets hang overhead. Marks and solids come from floors/dead-air-plan.json;
MOVED says which rooms stand somewhere else than in that plan (their marks move along)."""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitkit as pk  # noqa: E402
import pitkit_run as pr  # noqa: E402
import build_floor3_paint as art  # noqa: E402
from pitkit import Surface, across, along, bump, cone, cove, flat, frame, mf, ngon, octa, plus, rect, rgb, rod, slant, switch, unit, vault  # noqa: E402,F401
from build_floor3_paint import ACID, BLACK, CYAN, HOT, PAPER, UV, WARM  # noqa: E402

DATA = json.load(open(os.path.join(pk.LANE, "dead-air-plan.json")))
MOVED = {"12": (4.0, 0.0), "13": (4.0, 0.0), "14": (80.0, 0.0)}              # nobody shall see from the mixing desk through three doors into the boss room; the sky needs room for its city
WHITE, ICE, GRAPE, INK, STEEL, BRASS, NIGHT = "#eef0ff", "#bfe0ff", "#5a3fd0", "#17122e", "#a9b0c8", "#e6b02e", "#241c44"
SKY = np.array([225.0, 0.0, 20.0])                                           # middle of the roof in room 14


def cut(x0, z0, x1, z1, c, corners="abcd"):
    """A rectangle with cut corners: a = south west, b = south east, c = north east, d = north west."""
    q = c if isinstance(c, dict) else {n: c for n in corners}; f = lambda n: q.get(n, 0.0); a, b, e, d = f("a"), f("b"), f("c"), f("d"); p = [(x0, z0 + a), (x0 + a, z0), (x1 - b, z0), (x1, z0 + b), (x1, z1 - e), (x1 - e, z1), (x0 + d, z1), (x0, z1 - d)]; return [v for i, v in enumerate(p) if v != p[i - 1]]             # noqa: E731


# =============================================================================================== a kit that knows a room without a door
class Sky(pk.Pit):
    """Room 14 is open air: the story opens the roof over you, so no door leads there, and its walls are a far away city."""
    def paint(self, cell, center, normal, h, spin=0.0, tint=1.0, aspect=None, off=0.02, up=None):
        super().paint(cell, center, normal, h, spin, tint, aspect, off, up or ((0, 0, 1) if abs(normal[1]) > 0.9 else (0, 1, 0)))

    def _room_shell(self, r):
        if r.key != "14":
            return super()._room_shell(r)
        (x0, z0), (x1, z1) = r.lo, r.hi; box = lambda c, s: self.s.box_collider(c, s, name="wall", layer="player"); cx, cz, w, d = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0                      # noqa: E731
        box((x0 - 0.5, 15, cz), (1.0, 66, d + 2)); box((x1 + 0.5, 15, cz), (1.0, 66, d + 2)); box((cx, 15, z0 - 0.5), (w + 2, 66, 1.0)); box((cx, 15, z1 + 0.5), (w + 2, 66, 1.0)); box((cx, 46.5, cz), (w + 2, 1.0, d + 2)); box((cx, -17.0, cz), (w + 2, 1.0, d + 2))


def sharp(look=pr.rk.Look):
    """The offline camera takes a picture sheet for a tile of one meter and blurs it. Here it looks as closely as the headset does."""
    old = look.sample; look.sample = lambda me, name, uv, lod: old(me, name, uv, np.minimum(lod * 0.12, 0.004) if "pit3_" in name else lod)


def teach(k):
    """The checks of the kit want one walk through all doors. The sky is walked by itself, from its own start."""
    walk, seal, plan_, resolve, files, pit_json = pr.walk, pr.check_sealed, pr.draw_plan, pr.resolve_marks, pr.files, pr.pit_json; ghost = dict(id="", a="13", b="14")

    def walk2(k, body=0.30, step=0.30):
        P, own, reach, head = walk(k, body, step); a, b = k.rooms[k.order[0]].marks, k.rooms["14"].marks; keep = a["start1"]; a["start1"] = b["start1"]; reach2 = walk(k, body, step)[2]; a["start1"] = keep; return P, own, reach | reach2, head

    def seal2(k, out, h=0.4):
        order = k.order; good = []; say = lambda ok, w, s="": good.append((ok, s))                                                                                                                          # noqa: E731
        k.order = [q for q in order if q != "14"]; seal(k, say, h); k.order = ["14"]; sky = k.rooms["14"]; doors, k.doors = k.doors, []; sky.pits = [dict(depth=17.0)]; seal(k, say, 1.6); sky.pits = []; k.doors = doors; k.order = order; ok = all(q[0] for q in good); out(ok, "nobody gets out of a room", "; ".join(q[1] for q in good if ok or not q[0])); return ok

    def resolve2(k):                                                         # the last thing before the kit asks for a door from 13 to 14
        k.doors.append(ghost); ghost.update(w=9, h=9); return resolve(k)

    def plan2(k, path):                                                      # and the first thing after it
        k.doors.remove(ghost); return plan_(k, path)

    def json2(k, out, chunks, bake):
        doc, stat = pit_json(k, out, chunks, bake)
        for r in doc["rooms"]:                                               # heights of the plan: what counts as this room for flyers and for the walking grid
            if r["id"] == "04":
                r["boxes"][0][4], r["boxes"][1][1], r["boxes"][1][4] = 6.0, -3.0, 6.5
            if r["id"] == "09":
                r["boxes"][0][4] = r["boxes"][1][4] = 5.0
            if r["id"] == "12":                                              # the ghostwriters wait inside the walls: their places belong to the room
                r["boxes"] += [[round(v, 2) for v in (m[0] - 0.4, 0.0, m[2] - 0.5, m[0] + 0.4, 2.4, m[2] + 0.5)] for n, m in doc["marks"]["12"].items() if n.startswith("ghost")]
            if r["id"] == "14":
                r["boxes"][0][1], r["boxes"][0][4] = -14.0, 46.0
        json.dump(doc, open(os.path.join(out, "pit.json"), "w"), separators=(",", ":")); return doc, stat
    pr.walk, pr.check_sealed, pr.draw_plan, pr.resolve_marks, pr.pit_json = walk2, seal2, plan2, resolve2, json2


K = Sky("dead-air", "DEAD AIR", __file__)
K.cover = "10-a"


# =============================================================================================== the plan
CASES_S, CASES_N = (13.6, 16.0, 18.5, 21.0, 23.6, 26.5, 29.0, 31.5, 34.2), (13.6, 16.0, 18.5, 21.0, 23.5, 26.2, 29.0, 31.6)
SHAFT = [(34.0, 36.0), (36.4, 33.5), (39, 33.5), (39, 28), (44, 28), (44, 33.5), (46.6, 33.5), (49, 36.0), (49, 50.5), (46.6, 53), (44, 53), (44, 58), (39, 58), (39, 53), (36.4, 53), (34, 50.5)]
HALL = [(31, 72), (50, 72), (50, 71.6), (52.2, 69.5), (58.8, 69.5), (61, 71.6), (61, 72), (63, 72), (63, 77), (61, 77), (61, 77.4), (58.8, 79.5), (52.2, 79.5), (50, 77.4), (50, 77), (31, 77)]
GATES = ((94.6, 64.0, 270), (94.6, 85.0, 270), (71.0, 62.4, 0), (71.0, 86.6, 180))


def plan(k):
    R = k.room
    R("01", "RECEPTION", [(-8, 3), (-5, 0), (5, 0), (8, 3), (8, 14), (-8, 14)], 6.0, wall=[(0.3, "panel", INK), (3.7, "panel", "#e2e0f6"), (None, "glass", "#8a7ae0")], floor=("ctile", "#e6ecf2"), ceil=("carpet", "#6a55d8"), light=WHITE, level=0.95, amb=("#7878c4", 0.50), hero="a reception that hangs over your head; only the desk has come down")
    R("02", "OPEN PLAN", cut(-10, 14.5, 10, 34.5, dict(b=1.8, d=1.2)), 4.8, wall=[(0.25, "panel", INK), (None, "panel", "#dfe8d8")], floor=("ctile", "#e4ecdc"), ceil=("carpet", "#4fae8a"), light="#e6ffd1", level=0.85, amb=("#5a78b8", 0.50), hero="an office twice: once for you, once upside down")
    R("03", "SHOWROOM", rect(10.5, 28, 38.5, 32), 4.0, roof=vault("x", 30, 2.0, 2.9, 4.0, 8), wall=[(0.3, "glass", "#6a5aa8"), (None, "panel", "#4a3f86")], floor=("glass", "#a08ae0"), ceil=("panel", "#5a4c9c"), light="#e6d9ff", level=0.6, amb=("#4a3fa8", 0.46), step=1.0, hero="an arcade of shop windows; the dummies hold their breath")
    R("04", "GLASS BRIDGE", SHAFT, 11.0, roof=plus(flat(5.6), bump(34.02, 33.52, 48.98, 52.98, 5.4)), wall=[(3.0, "panel", "#dfe8f4"), (None, "glass", "#6a86c8")], floor=("ctile", "#dfe8f4"), ceil=("carpet", "#4a5fc8"), light="#8cb8ff", level=0.7, amb=("#4a5ac8", 0.50), hero="a glass bridge over a record that never stops turning")
    k.rooms["04"].boxes = [(39, 28, 44, 58), (34, 33.5, 49, 53)]
    k.pit("04", [(34.4, 36.17), (36.57, 33.9), (46.43, 33.9), (48.6, 36.17), (48.6, 50.33), (46.43, 52.6), (36.57, 52.6), (34.4, 50.33)], 17.0, look=("panel", "#5a78c8"), bottom=("glass", "#5a4ad0"))
    R("05", "SERVER ROW", rect(8.5, 54, 38.5, 58), 3.5, roof=across("x", 56, [(-2, 2.75), (-0.9, 3.5), (0.5, 3.5), (2, 3.05)]), wall=("server", "#6a6e92"), floor=("glass", "#6a78a0"), ceil=("server", "#3e4262"), light=ACID, level=0.55, amb=("#2f5a78", 0.46), step=1.0, hero="a city of little lights, seen from a very low airplane")
    R("06", "TAPE VAULT", rect(-6, 48, 8, 64), 7.0, wall=("tapes", "#b0a0d8"), floor=("panel", "#8a80b0"), ceil=("carpet", "#6a4ad0"), light="#8a70ff", level=0.3, amb=("#4a3fb0", 0.40), hero="a vault full of taken voices, one light")
    R("07", "TANK FLOOR", cut(-10, 64.5, 12, 84.5, 1.8), 6.0, wall=[(0.6, "panel", "#1f6a7a"), (None, "panel", "#c8f4ea")], floor=("waves", "#35c8bc"), ceil=("carpet", "#2f8a94"), light="#9ffff0", level=0.6, amb=("#3a78b0", 0.50), hero="five islands of desks in a floor that has gone liquid")
    R("08", "STUDIO B", cut(12.5, 65.5, 30.5, 83.5, dict(a=3.0, d=3.0, b=2.0, c=2.0)), 7.0, roof=cone(21.5, 74.5, 4.6, 7.0, 9.0, 5.2, 8), wall=[(1.2, "panel", "#5a349a"), (None, "foam", "#d07af0")], floor=("glass", "#8a5ac0"), ceil=("foam", "#7a52c0"), light="#ff9af0", level=0.75, amb=("#6a48c0", 0.56), hero="a dance floor that glows, and the first cracks in the white")
    gable = across("x", 74.5, [(-2.5, 3.3), (-1.3, 4.8), (0, 5.7), (1.3, 4.8), (2.5, 3.3)])
    R("09", "CLOCKWORK", HALL, 6.9, roof=switch("x", 50.05, gable, switch("x", 60.95, cone(55.5, 74.5, 1.2, 7.4, 5.0, 4.6, 12, 15), gable)), wall=("gears", "#d8a040"), floor=("planks", "#a86a3a"), ceil=("gears", "#8a5a9a"), light="#ffd47a", level=0.65, amb=("#6a4a98", 0.58), step=1.0, hero="the inside of a clock")
    k.rooms["09"].boxes = [(31, 72, 63, 77), (50, 69.5, 61, 79.5)]
    R("10", "MIXING DESK", cut(63.5, 61.5, 95.5, 87.5, dict(a=4.0, d=4.0)), 10.0, roof=across("x", 74.5, [(-13, 6.4), (-9.4, 10.0), (9.4, 10.0), (13, 6.4)]), wall=[(0.4, "panel", INK), (3.9, "panel", "#3f3a78"), (None, "foam", "#544a94")], floor=("panel", "#c4c2dc"), ceil=("planks", "#c8804a"), light="#dfe6ff", level=0.85, amb=("#4a4ac0", 0.50), step=1.6, hero="you are a fly on a mixing desk")
    R("11", "LEGAL", cut(70.5, 43, 88.5, 61, 2.0), 6.0, roof=cove(cut(70.5, 43, 88.5, 61, 2.0), 4.9, 6.0, 1.4), wall=[(0.4, "planks", "#4a2a4a"), (None, "books", "#e8d0c8")], floor=("coffer", "#d8b8c8"), ceil=("planks", "#6a4a7a"), light="#e0e6ff", level=0.8, amb=("#5a4a90", 0.44), hero="a court of books, half of it blue, half of it red")
    pad = across("z", 83.5, [(-2, 2.9), (-1.75, 3.45), (-1.25, 3.85), (-0.6, 4.0), (0.6, 4.0), (1.25, 3.85), (1.75, 3.45), (2, 2.9)], smooth=True)
    R("12", "THE MUTE", rect(81.5, 12.5, 85.5, 42.5), 4.0, roof=pad, ground=across("z", 83.5, [(-2, 0.32), (-1.72, 0.0), (1.72, 0.0), (2, 0.32)]), wall=("pad", "#f4f2ff"), floor=("pad", "#c8c4e4"), ceil=("pad", "#e8e6fa"), light="#d8d6f0", level=0.4, amb=("#6a6aa8", 0.50), step=1.0, hero="a padded corridor that swallows every step")
    R("13", "ANECHOIC ROOM", ngon(83.5, -4, 16.14, 24, 7.5), 12.0, roof=cone(83.5, -4, 13.3, 12.0, 16.0, 9.6, 24, 7.5), wall=("foam", "#5a4aa8"), floor=("grid", "#9088d0"), ceil=("foam", "#4a3a98"), light="#cfc4ff", level=0.6, amb=("#4630b8", 0.34), step=2.0, hero="a perfect circle of teeth, and one light")
    R("14", "THE SKY", rect(185, -20, 265, 60), 46.0, roof=flat(24.0), wall=("concrete", "#8a80b8"), floor=("concrete", "#9a90c8"), light="#a898ff", level=0.75, amb=("#5a48c8", 0.50), hero="the roof is off: a city at night, a crater, six loudspeakers, and room to fly")
    D = lambda *a, **q: k.door(*a, kind="door_glass", look=("panel", "#cfd0ea"), **dict(dict(w=2.4, h=2.6), **q))                                                                                             # noqa: E731
    D("01", "02", 5.4, 14.25, 0); D("02", "03", 10.25, 30, 90); D("03", "04", 38.75, 30, 90); D("04", "05", 38.75, 56, 270); D("05", "06", 8.25, 56, 270); D("06", "07", 1, 64.25, 0); D("07", "08", 12.25, 74.5, 90); D("08", "09", 30.75, 74.5, 90); D("09", "10", 63.25, 74.5, 90, w=2.8, h=2.8); D("10", "11", 79.5, 61.25, 180); D("11", "12", 83.5, 42.75, 180); D("12", "13", 83.5, 12.25, 180)
    holes(k)


def holes(k):
    """Niches, windows onto the earth, shutters, hatches."""
    steel, dark = ("panel", "#8f94c0"), ("panel", INK)
    k.recess("01", 8, 8.6, 270, 1.9, 2.5, 0.45, look=steel, back=("panel", "#7a72b8")); k.recess("01", -8, 10.2, 90, 1.9, 2.5, 0.45, look=steel, back=("panel", "#7a72b8")); k.recess("01", 8, 4.4, 270, 1.3, 1.0, 0.45, 0.78, look=dark, back=("dark", None))
    for x, z, yaw in ((-10, 18.6, 90), (-10, 24.5, 90), (-10, 29.6, 90), (-3.6, 34.5, 180), (3.4, 34.5, 180)):
        k.recess("02", x, z, yaw, 2.6, 2.0, 0.42, 1.0, look=("panel", "#f0f2ff"), back=("panel", "#4a3040"))
    for xs, z, yaw in ((CASES_S, 28, 0), (CASES_N, 32, 180)):
        for x in xs:
            k.recess("03", x, z, yaw, 1.7, 2.5, 1.15, 0.12, look=("panel", "#8a80c8"), back=("panel", "#d8d0ff"), floor=("panel", "#f0ecff"))
    k.recess("05", 23.0, 58, 180, 2.6, 2.6, 2.6, look=("server", "#6a70a8"), back=("server", "#4a4f80"), floor=("glass", "#7a86c0")); k.recess("05", 23.0, 54, 0, 2.6, 2.6, 2.6, look=("server", "#6a70a8"), back=("server", "#4a4f80"), floor=("glass", "#7a86c0"))
    for x, z, yaw, w in ((-10, 78.5, 90, 4.6), (-10, 69.6, 90, 4.6), (12, 80.0, 270, 3.4), (5.4, 84.5, 180, 4.6), (-3.8, 84.5, 180, 4.6)):
        k.recess("07", x, z, yaw, w, 2.3, 0.42, 1.3, look=("panel", "#e8f4ff"), back=("panel", "#1a5ab0"))
    for x, z, yaw in GATES:
        k.recess("10", x, z, yaw, 3.2, 3.2, 0.42 if yaw == 0 else 0.95, look=("panel", "#8a80d0"), back=("slats", "#4a4468"), floor=("glass", "#6a60a8"))
    k.recess("10", 86.4, 61.5, 0, 4.4, 2.1, 0.40, 0.9, look=("panel", "#cfd0ea"), back=dark)
    for a in (90, 180, 270):
        x, z = 83.5 + 16 * math.sin(math.radians(a)), -4 + 16 * math.cos(math.radians(a)); k.recess("13", x, z, (a + 180) % 360, 2.6, 2.7, 1.2, form="octo", look=("panel", "#3a3270"), back=("slats", "#3a3468"))


# =============================================================================================== marks and things every room has
MORE = {"03": dict(foe3=(33, 0, 30, 270), foe4=(14.6, 0, 30, 90), item3=(22.2, 0, 30, 90)), "05": dict(foe3=(16, 0, 55.4, 90), foe4=(12, 0, 56, 90)), "06": dict(foe4=(5.6, 0, 50.2, 315)), "08": dict(foe3=(24.4, 0, 69.6, 270), foe4=(24.4, 0, 79.4, 270)), "09": dict(foe3=(36, 0, 74.5, 270), foe4=(57.6, 0, 74.5, 270)),
        "11": dict(foe4=(79.5, 0, 50, 0)), "12": dict(foe3=(79.5, 0, 25, 0), foe4=(79.5, 0, 15.6, 0)), "14": dict(foe1=(137, 0, 34, 180), foe2=(153, 0, 34, 180), foe3=(160, 0, 12, 270), foe4=(130, 0, 12, 90))}
LOOSE = {"lift", "scanner", "nook", "amp", "cover"}


def marks(k, key):
    """All marks of the plan, and enough foes and items for the kit's rules."""
    k.into(key); dx, dz = MOVED.get(key, (0.0, 0.0)); fix = {"11 exit": (4.0, 0.0)}
    for n, (x, y, z, yaw) in dict(DATA["marks"][key], **MORE.get(key, {})).items():
        ex, ez = fix.get(key + " " + n, (0.0, 0.0)); kind = n.rstrip("0123456789"); k.mark(n, x + dx + ex, z + dz + ez, yaw, y=float(y) if abs(y) > 1e-6 else None, loose=kind in LOOSE)


def at(k, key, n):
    x, y, z, yaw = DATA["marks"][key][n]; dx, dz = MOVED.get(key, (0.0, 0.0)); return x + dx, y, z + dz, yaw


def down(k, x, z, yaw=0.0, y=None, scale=1.0):
    """Their gravity: everything placed inside stands on the ceiling and grows toward you."""
    return k.here(x, z, yaw, k.cur.h if y is None else y, roll=180.0, scale=scale)


def troffer(k, x, z, w=1.2, l=0.6, color=WHITE, power=9.0, reach=11.0, y=0.0, lamp=1.3, yaw=0.0, frame_="white", energy=1.15):
    """A ceiling lamp, that is: a lamp in the floor. Flush, you walk over it."""
    with k.here(x, z, yaw, y):
        k.quad("glow", (0, 0.016, 0), (0, 1, 0), w, l, (0, 0, 1), None, rgb(color) * energy); s = 0.05
        for a in (-1, 1):
            k.T(frame_, mf.box(w + 2 * s, 0.022, s).move(0, 0, a * (l + s) / 2)); k.T(frame_, mf.box(s, 0.022, l).move(a * (w + s) / 2, 0, 0))
        if power:
            k.lamp((0, lamp, 0), color, power, reach); k.halo((0, 0.25, 0), max(w, l) * 0.9, color, 0.20, (0, 1, 0))


def floor_vent(k, x, z, s=0.8, yaw=0.0):
    k.card("grille", (x, 0.0, z), (0, 1, 0), s, s, (math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))), off=0.022)


def ring_glow(k, x, z, r, color, w=0.10, y=0.02, n=28, energy=1.1, a0=0.0, a1=360.0):
    """A line of light on the floor, round."""
    m = max(3, int(n * (a1 - a0) / 360.0)); t = np.radians(np.linspace(a0, a1, m + 1)); P = np.array([(x + q * math.sin(a), y, z + q * math.cos(a)) for a in t for q in (r - w / 2, r + w / 2)]); I = np.array([v for i in range(m) for b in [2 * i] for v in ((b, b + 2, b + 3), (b, b + 3, b + 1))]); face(k, "glow", P, I, (0, 1, 0), color, energy)


def face(k, mat, P, I, toward, color, energy=1.0, uv=None):
    """Triangles that all look toward one side."""
    P, I = np.asarray(P, float), np.asarray(I, int); n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); I = np.where((n @ np.asarray(toward, float) > 0)[:, None], I, I[:, ::-1]); m = mf.Mesh(P, I, np.tile(unit(np.asarray(toward, float)), (len(P), 1)), np.zeros((len(P), 2)) if uv is None else np.asarray(uv, float)); k.B(mat, m, rgb(color) * energy)


def strip(k, a, b, color, w=0.08, up=(0, 1, 0), energy=1.15, lift=0.018):
    """A flat line of light from a to b on a surface whose normal is `up`."""
    a, b, n = np.asarray(a, float), np.asarray(b, float), unit(np.asarray(up, float)); s = unit(np.cross(n, b - a)) * w / 2; q = n * lift; face(k, "glow", [a - s + q, a + s + q, b + s + q, b - s + q], [(0, 1, 2), (0, 2, 3)], n, color, energy)


def portal(k, x, z, yaw, w=2.4, h=2.6, color=ACID, style="white", y=0.0, power=2.0, line=True):
    """The frame of a door on this room's side; yaw looks into the room."""
    with k.here(x, z, yaw, y):
        for s in (-1, 1):
            k.T(style, mf.box(0.20, h + 0.20, 0.14).move(s * (w / 2 + 0.10), 0, 0.05))
        k.T(style, mf.box(w + 0.40, 0.24, 0.16).move(0, h, 0.05))
        if line:
            k.glow(mf.box(w * 0.72, 0.05, 0.03).move(0, h + 0.09, 0.135), color, 1.25); k.halo((0, h + 0.1, 0.25), w * 0.55, color, 0.22, (0, 0, 1))
        if power:
            k.lamp((0, h - 0.1, 0.9), color, power, 6.0)


def doors(k, key, color=ACID, style="white", power=1.6):
    """Frames round all doors of this room, on its own side."""
    r = k.rooms[key]
    for d in k.doors:
        if key in (d["a"], d["b"]) and d.get("f"):
            s = -1 if key == d["a"] else 1; portal(k, d["at"][0] + d["f"][0] * 0.25 * s, d["at"][2] + d["f"][1] * 0.25 * s, (d["yaw"] + (180 if key == d["a"] else 0)) % 360, d["w"], d["h"], color, style, d["at"][1] - r.y, power)


def tool(k, key, cell, color=WARM, power=7.0, size=1.35):
    """The quiet place of a new tool: its picture on the wall, a ring on the floor under the pedestal, light on both."""
    x, y, z, yaw = at(k, key, "poster"); f = np.array([math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); s = np.array([f[2], 0, -f[0]]); c = np.array([x, y + 0.08, z]) - f * 0.10; e, dist = 0.0, 0.0
    r = k.rooms[key]; from_ = pk.edge_distance(r.poly, np.array([x]), np.array([z]))[0]; c = c + f * 0.10 - f * (from_ - 0.015); k.poster(cell, tuple(c), tuple(f), size, size, frame_="white")
    for g in (-1, 1):
        q = c + s * g * (size / 2 + 0.24) + f * 0.10; k.glow(mf.box(0.06, size * 0.8, 0.05).transform(frame(q - np.array([0, size * 0.4, 0]), f)), color, 1.25); k.halo(q, 0.7, color, 0.22, f)
    k.lamp(c + f * 1.0 + np.array([0, 0.9, 0]), color, power * 0.55, 5.0); nx, _, nz, _ = at(k, key, "nook"); ring_glow(k, nx, nz, 0.75, color, 0.09); ring_glow(k, nx, nz, 0.98, ACID, 0.04); k.lamp((nx, 2.6, nz), color, power, 6.0, (nx, 0, nz), 60); k.light_beam((nx, 0.04, nz), (nx, 2.9, nz), 0.55, 0.30, color, 0.22)


def pane(k, p0, p1, h, color="#aee4ff", a=0.16, y=0.0, style="steel", solid=True, posts=1.6, name="glass wall"):
    """Glass in a thin steel frame between two floor points. It stops everything."""
    p0, p1 = np.array([p0[0], y, p0[1]], float), np.array([p1[0], y, p1[1]], float); L = float(np.linalg.norm(p1 - p0)); d = (p1 - p0) / L; nrm = np.array([d[2], 0, -d[0]]); up = np.array([0, 1.0, 0]); n = max(1, int(round(L / posts)))
    k.T(style, mf.beam(tuple(p0 + up * h), tuple(p1 + up * h), 0.07, 0.05)); k.T(style, mf.beam(tuple(p0 + up * 0.05), tuple(p1 + up * 0.05), 0.07, 0.10))
    for i in range(n + 1):
        q = p0 + d * L * i / n; k.T(style, mf.box(0.055, h, 0.055).move(*q))
    for i in range(n):
        k.glass(p0 + d * L * (i + 0.5) / n + up * h / 2, nrm, L / n - 0.05, h - 0.1, rgb(color), a)
    if solid:
        c = (p0 + p1) / 2 + up * h / 2; old = k.M; M = np.eye(4); M[:3, 0], M[:3, 2], M[:3, 3] = d, np.cross(d, up), c; k.M = old @ M; k.block((0, 0, 0), (L, h, 0.12), name); k.M = old


def sheet(k, cell, p, n, w, h, up=(0, 1, 0), spin=0.0, off=0.02, tint=(1, 1, 1)):
    k.card(cell, p, n, w, h, up, tint, off, spin)


# =============================================================================================== rooms
def plain(k, key):
    """Bare light for a room nobody has dressed yet."""
    r = k.rooms[key]; k.into(key)
    for x in np.arange(r.lo[0] + 2, r.hi[0], 6.0):
        for z in np.arange(r.lo[1] + 2, r.hi[1], 6.0):
            if pk.inside(r.poly, x, z) and pk.edge_distance(r.poly, np.array([x]), np.array([z]))[0] > 0.8:
                k.lamp((x, min(r.h - 1.2, 3.0), z), r.light, 12.0, 12.0)


def solids(k, key, look=("panel", "#cfd0ea"), top=("panel", "#eef0ff"), skip=()):
    """The boxes of the plan as they are."""
    dx, dz = MOVED.get(key, (0.0, 0.0))
    for q in DATA["solids"]:
        if q["room"] == key and not any(s in q["what"] for s in skip):
            x0, y0, z0, x1, y1, z1 = q["box"]; k.mass(x0 + dx, y0, z0 + dz, x1 + dx, y1, z1 + dz, look, top, name="stone block")


def deck(k):
    """The bridge: steel ribs with glass between, over nothing."""
    k.block((41.5, -0.15, 43.25), (5.0, 0.30, 19.1), "glass deck"); z = 33.7
    for x in (39.1, 41.5, 43.9):
        k.T("steel", mf.box(0.16, 0.26, 19.1).move(x, -0.262, 43.25))
    while z < 52.9:
        k.T("steel", mf.box(4.9, 0.20, 0.12).move(41.5, -0.203, z)); z += 1.9
    for i in range(10):
        for x in (40.3, 42.7):
            k.glass((x, -0.012, 34.7 + 1.9 * i), (0, 1, 0), 2.3, 1.8, rgb("#aee4ff"), 0.22, (0, 0, 1))
    for x in (39.06, 43.94):
        pane(k, (x, 33.4), (x, 53.1), 1.0, posts=1.9)


def roof14(k):
    """The roof: a round slab with a hole somebody tore into it."""
    cx, _, cz = SKY; g = np.random.default_rng(14); r = k.cur; rim = [(cx + 24 * math.sin(a), cz + 24 * math.cos(a)) for a in np.arange(48) * math.pi / 24]; t = np.arange(40) * math.pi / 20; torn = [(cx + q * math.sin(a), cz + q * math.cos(a)) for a, q in zip(t, 12.0 + np.where(np.arange(40) % 2, 0.55, -0.35) * g.uniform(0.6, 1.3, 40))]
    p, I = pk.tessellate(rim[::-1], [torn], [(1.0, 0.0, v) for v in np.arange(cx - 24, cx + 25, 2.5)] + [(0.0, 1.0, v) for v in np.arange(cz - 24, cz + 25, 2.5)]); top = mf.Mesh(np.stack([p[:, 0], np.zeros(len(p)), p[:, 1]], 1), I[:, ::-1], np.tile([0, 1.0, 0], (len(p), 1)), p); k._skin(top, r.floor, r)
    P = lambda q, y: [np.array([a, y, b]) for a, b in q]; mid = np.array([cx, 0, cz])                                                                                                                                # noqa: E731
    k._skin(outward(k._strip(P(rim, 0.0), np.array([0, -1.0, 0]), 1.2, True, mid), mid), r.wall, r); k._skin(k._strip(P(torn, 0.0), np.array([0, -1.0, 0]), 1.6, True, mid), r.wall, r)
    k.block((cx, -0.2, -1.0 - 0.6), (22.0, 0.4, 8.8), "metal stage")
    return rim, torn


def outward(m, c):
    """Turns a ring of faces so that it looks away from c."""
    n = m.N.astype(float); q = m.P.astype(float) - c; q[:, 1] = 0; w = (n * q).sum(1) < 0
    if w.mean() > 0.5:
        m.flip()
    return m


BANDS = ((-0.98, "#2a1a5a"), (-0.45, "#4a2a90"), (-0.22, "#8a3ac0"), (-0.06, "#e0509a"), (0.05, "#a83fc0"), (0.16, "#6a35c0"), (0.30, "#45299c"), (0.48, "#2c1c78"), (0.72, "#1c1258"), (1.0, "#120b40"))


def dome(k, R=112.0, n=40):
    """The night: bands of color, closed at the bottom by the light of the streets."""
    c = SKY + [0, 8, 0]; lat = [-math.pi / 2] + [math.asin(b[0]) for b in BANDS[1:-1]] + [math.pi / 2]; ring = lambda a: np.array([c + R * np.array([math.cos(a) * math.sin(t), math.sin(a), math.cos(a) * math.cos(t)]) for t in np.arange(n) * 2 * math.pi / n])                       # noqa: E731
    for i, (a, b) in enumerate(zip(lat[:-1], lat[1:])):
        for j in range(3 if i > 3 else 1):
            m_ = 3 if i > 3 else 1; A, B = ring(a + (b - a) * j / m_), ring(a + (b - a) * (j + 1) / m_); P = np.concatenate([A, B]); I = np.array([t for q in range(n) for w in [(q + 1) % n] for t in ((q, w, n + w), (q, n + w, n + q))]); T = P[I]; f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(f, axis=1) > 1e-6; I, T, f = I[ok], T[ok], f[ok]; I = np.where(((f * (c - T.mean(1))).sum(1) > 0)[:, None], I, I[:, ::-1]); N = -(P - c) / R; m = mf.Mesh(P, I, N, np.zeros((len(P), 2))); k.B("glow", m, rgb(BANDS[i + (1 if i else 0)][1] if i else BANDS[0][1]))


# ----------------------------------------------------------------------------------------------- things of the house (they stand; hang them with `down`)
def flatuv(k, m):
    m.UV = np.float32(k.frames.skin.uv(("flat",), np.full(m.nv, 0.5), np.full(m.nv, 0.5))); return m


def fuv(k):
    """The spot of the skin that has no ink, for single cards."""
    q = np.asarray(k.frames.skin.uv(("flat",), np.array([0.5]), np.array([0.5])), float).reshape(-1); return (q[0], q[1], q[0], q[1])


def limb(k, a, b, r0, r1, tint, seg=6, mat=None):
    """A round piece from a to b that gets thinner or thicker."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); u = (b - a) / L; s = unit(np.cross(u, [0.31, 0.2, 0.93])); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = s, u, np.cross(s, u), a; m = mf.cylinder(r0, L, seg, True, r1).transform(M); k.glow(m, tint) if mat == "glow" else k.inked(m, rgb(tint))


def desk(k, x, z, yaw=0.0, q=0, tint=(1, 1, 1), mon=True, seat=None):
    """A desk 1.5 x 0.7 x 0.75 m; whoever works here sits at +z."""
    with k.here(x, z, yaw):
        k.T("white", mf.box(1.50, 0.05, 0.70).move(0, 0.70, 0), tint); [k.T("white", mf.box(0.05, 0.70, 0.62).move(s * 0.70, 0, 0), tint) for s in (-1, 1)]; k.T("black", mf.box(0.36, 0.52, 0.55).move(0.46, 0.17, 0))
        if mon:
            k.T("black", mf.box(0.62, 0.42, 0.05).move(-0.18, 0.87, -0.14)); k.card("mon:%d" % (q % 4), (-0.18, 1.08, -0.114), (0, 0, 1), 0.56, 0.36, off=0.004); k.T("black", mf.box(0.16, 0.12, 0.10).move(-0.18, 0.75, -0.16)); k.T("steel", mf.box(0.42, 0.025, 0.15).move(-0.18, 0.75, 0.14))
        if q % 3 == 0:
            k.T("pink" if q % 2 else "sea", mf.cylinder(0.05, 0.11, 7).move(0.52, 0.75, 0.12))
        if q % 3 == 1:
            [k.T("card" if j % 2 else "white", mf.box(0.30, 0.045, 0.22).rotate(y=7 * j - 9).move(0.48, 0.75 + 0.045 * j, 0.0)) for j in range(3)]
        if seat:
            ochair(k, 0.05, 0.62, 180 + (q * 37) % 50 - 25, seat)


def ochair(k, x, z, yaw=0.0, tint="#7a4dff"):
    """An office chair; it looks toward +z."""
    with k.here(x, z, yaw):
        k.inked(mf.box(0.50, 0.09, 0.48).move(0, 0.44, 0), rgb(tint), "soft"); k.inked(mf.box(0.46, 0.52, 0.08).rotate(x=-8).move(0, 0.60, -0.23), rgb(tint), "soft"); k.T("black", rod((0, 0.06, 0), (0, 0.45, 0), 0.03)); [k.T("black", rod((0, 0.09, 0), (0.27 * math.cos(a), 0.03, 0.27 * math.sin(a)), 0.028)) for a in (0.3, 2.4, 4.5)]


def cooler(k, x, z, yaw=0.0, s=1.0):
    """A water cooler. The water obeys them, not you."""
    with k.here(x, z, yaw, scale=s):
        k.T("white", mf.box(0.36, 0.98, 0.36)); k.T("black", mf.box(0.24, 0.24, 0.02).move(0, 0.58, 0.18)); [k.P(mf.box(0.04, 0.05, 0.05).move(e, 0.74, 0.20), c) for e, c in ((-0.05, "#3fb0ff"), (0.05, "#ff4f5f"))]; k.inked(mf.lathe([(0.06, 0.98), (0.17, 1.10), (0.17, 1.38), (0.13, 1.46), (0.0, 1.46)], 9), rgb("#7ad8ff")); k.glow(mf.cylinder(0.174, 0.03, 9, False).move(0, 1.18, 0), "#dff6ff", 0.9)


def plant(k, x, z, h=1.5, seed=0, tint="#3fae5a", pot="#eef0ff", n=9):
    """A potted plant with big leaves."""
    g = np.random.default_rng(seed)
    with k.here(x, z, float(g.uniform(0, 360))):
        k.inked(mf.lathe([(0.16, 0.0), (0.23, 0.34), (0.25, 0.36), (0.25, 0.42), (0.20, 0.42), (0.20, 0.36), (0.0, 0.36)], 8), rgb(pot)); k.T("wood", rod((0, 0.36, 0), (0.03, h * 0.72, 0), 0.03))
        for i in range(n):
            a = i * 2.4 + g.uniform(-0.2, 0.2); y0 = h * (0.45 + 0.32 * i / n); L = h * g.uniform(0.36, 0.52); d = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-d[2], 0, d[0]]) * L * 0.20; q = np.array([0.02, y0, 0]); p1 = q + d * L * 0.5 + [0, L * 0.45, 0]; p2 = q + d * L + [0, L * 0.18, 0]; P = np.array([q, p1 + s, p1 - s, p2, p1 + [0, 0.05 * L, 0]]); m = flatuv(k, mf.Mesh(P, np.array([(0, 1, 4), (0, 4, 2), (1, 3, 4), (4, 3, 2)]), None, np.zeros((5, 2)))); m.C[:, :3] = np.float32(rgb(tint) * g.uniform(0.8, 1.35)); k.B("cloth", m)


def floorlamp(k, x, z, h=1.6, color=WARM, power=4.0, reach=6.0, tint="#ffd9a0"):
    """A lamp with a shade."""
    with k.here(x, z):
        k.T("black", mf.cylinder(0.17, 0.04, 9)); k.T("black", rod((0, 0.03, 0), (0, h, 0), 0.022)); k.glow(mf.lathe([(0.27, h - 0.05), (0.16, h + 0.30)], 9, cap_ends=False), tint, 1.0); k.glow(mf.disc(0.16, 9).move(0, h + 0.30, 0), tint, 1.25); k.halo((0, h + 0.15, 0), 0.75, color, 0.26)
        if power:
            k.lamp((0, h + 0.45, 0), color, power, reach)


def stack(k, x, z, w=0.4, n=5, seed=0):
    g = np.random.default_rng(seed); y = 0.0
    for i in range(n):
        t = float(g.uniform(0.03, 0.09)); k.inked(mf.box(w * g.uniform(0.8, 1.0), t, w * 0.72).rotate(y=float(g.uniform(-12, 12))).move(x, y, z), rgb(("#eef0ff", "#c9c4dc", ACID, "#ffcf7a", HOT)[int(g.integers(0, 5))])); y += t


def cubicle(k, tint="#8ad0a8", seed=0, solid=True):
    """Four desks round a cross of cloth walls (4.2 x 3.8 m), as in the plan."""
    look = ("carpet", tint); k.mass(-2.1, 0, -0.1, 2.1, 1.4, 0.1, look, ("panel", "#eef0ff"), solid=solid, name="cloth partition"); k.mass(-0.1, 0, -1.9, 0.1, 1.4, 1.9, look, ("panel", "#eef0ff"), solid=solid, name="cloth partition")
    for i, (x, z, yaw) in enumerate(((-0.95, -0.55, 180), (-0.95, 0.55, 0), (0.95, -0.55, 180), (0.95, 0.55, 0))):
        desk(k, x, z, yaw, seed + i, seat=("#7a4dff", "#2c2742", "#b8f03a", "#ff3d94")[(seed + i) % 4])
        if solid:
            k.block((x, 0.375, z), (1.5, 0.75, 0.7), "wood desk")
        e = 1 if yaw == 0 else -1; k.card(("scores", "c_paper")[0], (x + 0.25, 1.12, 0.1 * e), (0, 0, e), 0.52, 0.26) if i % 2 == seed % 2 else k.paint("c_paper", (x - 0.3, 1.14, 0.1 * e), (0, 0, e), 0.30, spin=8)


def mannequin(k, x, z, yaw=0.0, pose=0, coat="#2c2742", extra=ACID, skin="#f2f0fa", y=0.0):
    """A dummy without a face. pose 0 finger to where a mouth would be, 1 hands over the ears, 2 arms crossed behind, 3 shows the door, 4 a tray."""
    with k.here(x, z, yaw, y):
        for s in (-1, 1):
            limb(k, (s * 0.10, 0.04, 0), (s * 0.09, 0.88, 0), 0.055, 0.085, coat); k.inked(mf.box(0.11, 0.07, 0.26).move(s * 0.10, 0, 0.05), rgb(BLACK))
        k.inked(mf.lathe([(0.15, 0.82), (0.17, 0.95), (0.13, 1.14), (0.20, 1.38), (0.17, 1.46), (0.055, 1.50), (0.05, 1.58)], 8).scale(1, 1, 0.68), rgb(coat)); k.inked(mf.sphere(0.115, 8, 5).scale(0.95, 1.28, 1.0).move(0, 1.70, 0.01), rgb(skin)); k.inked(mf.box(0.07, 0.40, 0.02).move(0, 1.05, 0.135), rgb(extra))
        A = {0: (((0.20, 1.40, 0), (0.30, 1.14, 0.10), (0.05, 1.62, 0.20)), ((-0.20, 1.40, 0), (-0.27, 1.12, -0.04), (-0.22, 0.86, 0.06))), 1: (((0.20, 1.40, 0), (0.42, 1.55, 0.04), (0.14, 1.72, 0.04)), ((-0.20, 1.40, 0), (-0.42, 1.55, 0.04), (-0.14, 1.72, 0.04))), 2: (((0.20, 1.40, 0), (0.32, 1.12, -0.08), (0.05, 0.98, -0.20)), ((-0.20, 1.40, 0), (-0.32, 1.12, -0.08), (-0.05, 0.98, -0.20))),
             3: (((0.20, 1.40, 0), (0.48, 1.42, 0.06), (0.76, 1.46, 0.10)), ((-0.20, 1.40, 0), (-0.32, 1.14, 0.05), (-0.16, 0.98, 0.14))), 4: (((0.20, 1.40, 0), (0.30, 1.12, 0.06), (0.26, 1.16, 0.34)), ((-0.20, 1.40, 0), (-0.30, 1.12, 0.06), (-0.26, 1.16, 0.34)))}[pose % 5]
        for a, b, c in A:
            limb(k, a, b, 0.055, 0.045, coat, 5); limb(k, b, c, 0.045, 0.035, coat, 5); k.inked(octa(c, 0.055, 0.07), rgb(skin))
        if pose % 5 == 0:
            k.P(rod((0.05, 1.62, 0.19), (0.02, 1.74, 0.16), 0.02), skin)
        if pose % 5 == 4:
            k.T("steel", mf.cylinder(0.34, 0.03, 10).move(0, 1.18, 0.38)); k.inked(octa((0, 1.32, 0.38), 0.09, 0.11), rgb(extra))


def cogwheel(k, p, n, r, teeth=14, thick=0.16, tint=BRASS, turn=0.0, hub="#fff0c0", spokes=5):
    """A real gear wheel: p its middle, n the way it looks."""
    a = []
    for i in range(teeth):
        t = 2 * math.pi * (i + turn) / teeth; w = 2 * math.pi / teeth; a += [(q * math.cos(t + u * w), q * math.sin(t + u * w)) for u, q in ((-0.31, r * 0.86), (-0.19, r), (0.19, r), (0.31, r * 0.86))]
    holes = [[(r * 0.52 * math.cos(c) + r * 0.17 * math.cos(-b), r * 0.52 * math.sin(c) + r * 0.17 * math.sin(-b)) for b in np.arange(6) * math.pi / 3] for c in 2 * math.pi * np.arange(spokes) / spokes] if r > 0.55 else []; P, I = pk._cut(a, holes); M = frame(p, n, (0, 1, 0) if abs(n[1]) < 0.9 else (0, 0, 1)); front = flatuv(k, mf.Mesh(np.c_[P, np.full(len(P), thick)], I, np.tile([0, 0, 1.0], (len(P), 1)), P)); f = np.cross(front.P[I[0, 1]] - front.P[I[0, 0]], front.P[I[0, 2]] - front.P[I[0, 0]])
    if f[2] < 0:
        front.I = front.I[:, ::-1].copy()
    front.C[:, :3] = np.float32(rgb(tint) * 1.16); k.B("trim", front.transform(M)); E = np.array(a); Q = np.concatenate([np.c_[E, np.zeros(len(E))], np.c_[E, np.full(len(E), thick)]]); m = len(E); J = np.array([v for i in range(m) for j in [(i + 1) % m] for v in ((i, j, m + j), (i, m + j, m + i))]); side = flatuv(k, mf.Mesh(Q, J, np.c_[np.r_[E, E] / r, np.zeros(2 * m)], np.zeros((2 * m, 2)))); side.C[:, :3] = np.float32(rgb(tint) * 0.42); k.B("trim", side.transform(M))
    k.inked(mf.cylinder(r * 0.24, thick + 0.07, 9).rotate(x=90).transform(M), rgb(hub)); k.inked(mf.cylinder(r * 0.09, thick + 0.12, 7).rotate(x=90).transform(M), rgb(BLACK))


# =============================================================================================== rooms
def r01(k, key):
    """RECEPTION."""
    doors(k, key, ACID)
    for x, z in ((-4.6, 2.9), (4.6, 2.9), (-5.2, 7.6), (0, 7.4), (4.6, 8.8), (-4.4, 11.9), (3.4, 12.6)):
        troffer(k, x, z, 1.8, 0.7, WHITE, 7.5, 10.0, lamp=1.0)
    for x, z in ((-2.7, 5.9), (2.7, 6.6), (-6.4, 12.2), (6.6, 10.6), (0, 2.6)):
        floor_vent(k, x, z, 0.7)
    # the lift you came with
    with k.here(0, 0, 0):
        k.card("liftdoor", (0, 1.32, 0.03), (0, 0, 1), 2.1, 2.55); portal(k, 0, 0.02, 0, 2.1, 2.6, WARM, "steel", power=2.5)
    # the gate is a prop; glass left, the belt that eats your guns right
    pane(k, (-8.0, 4.4), (-1.75, 4.4), 1.1, "#c8f4a0", 0.22, posts=1.56); [k.T("black", mf.box(0.16, 1.3, 0.5).move(s * 1.78, 0, 4.4)) for s in (-1, 1)]; [k.glow(mf.box(0.05, 1.0, 0.03).move(s * 1.78, 0.15, 4.4 - 0.262), ACID, 1.25) for s in (-1, 1)]
    k.mass(1.86, 0, 4.0, 7.98, 0.74, 4.8, ("panel", "#e8e6f8"), ("panel", INK), name="metal belt"); k.belt([(1.9, 0.98, 4.4), (8.3, 0.98, 4.4)], 0.72, "black", legs=0, thick=0.24); k.block((4.9, 0.55, 4.4), (6.2, 1.1, 0.4), "metal belt"); strip(k, (1.9, 0.60, 3.995), (7.9, 0.60, 3.995), ACID, 0.07, (0, 0, -1)); strip(k, (1.9, 0.60, 4.805), (7.9, 0.60, 4.805), ACID, 0.07, (0, 0, 1))
    for i, c in enumerate((HOT, "#4a4468", WARM)):                           # trays with things of people who never came back
        k.inked(mf.box(0.52, 0.10, 0.46).move(4.0 + 1.25 * i, 0.985, 4.4), rgb("#8f94c0")); k.inked(octa((3.95 + 1.25 * i, 1.16, 4.4), 0.13, 0.10), rgb(c))
    k.T("black", mf.box(0.16, 0.90, 1.24).move(7.92, 0.98, 4.4)) if False else None; k.halo((7.75, 1.3, 4.4), 0.9, HOT, 0.30, (-1, 0, 0)); k.lamp((7.2, 1.7, 4.4), HOT, 1.6, 3.5)
    # the desk: the one thing that came down
    k.mass(-2.5, 0, 10.4, 2.5, 1.02, 11.2, ("panel", "#f4f2ff"), None, name="wood desk"); k.mass(-2.58, 1.02, 10.32, 2.58, 1.10, 11.28, ("panel", INK), ("glass", "#b8a8ff"), solid=False, under=True); strip(k, (-2.4, 0.16, 10.395), (2.4, 0.16, 10.395), ACID, 0.10, (0, 0, -1)); k.halo((0, 0.2, 10.1), 1.5, ACID, 0.14, (0, 0, -1)); k.card("logo", (0, 0.60, 10.39), (0, 0, -1), 0.72, 0.72, spin=180)
    k.inked(mf.lathe([(0.10, 0.0), (0.09, 0.05), (0.03, 0.09), (0.0, 0.10)], 9).move(-0.9, 1.10, 10.6), rgb(BRASS)); k.T("black", mf.box(0.55, 0.36, 0.05).move(1.2, 1.16, 10.75)); k.T("black", mf.box(0.2, 0.08, 0.16).move(1.2, 1.09, 10.75)); stack(k, 1.95, 10.8, 0.36, 5, 3)
    with k.here(1.95, 10.8, 0, 1.10):
        stack(k, 0, 0, 0.36, 5, 3)
    # the sign of the house, right way up for them
    with k.here(0, 13.96, 180, 4.1):
        k.round_card("logo", (0, 0, 0.09), (0, 0, 1), 1.32, 28, up=(0, -1, 0)); k.neon([(1.50 * math.sin(a), 1.50 * math.cos(a), 0) for a in np.arange(20) * math.pi / 10], ACID, 7.0, 8.0, closed=True, r=0.04)
        for s in (-1, 1):
            k.neon([(s * 1.9, -0.9, 0), (s * 1.9, 0.9, 0)], UV, 2.0, 5.0, r=0.03); k.neon([(s * 2.15, -0.5, 0), (s * 2.15, 0.5, 0)], UV, 0, r=0.03)
    # pictures hang the way they hang for them
    k.poster("hush", (-5.7, 2.15, 13.985), (0, 0, -1), 1.9, 1.9, 180, "brass"); k.lamp((-5.7, 3.4, 13.1), WARM, 3.0, 4.0)
    for i, z in enumerate((6.0, 11.0, 12.6)):
        k.poster("trophy:%d" % (i % 2), (7.985, 2.35, z), (-1, 0, 0), 1.0, 1.0, 180, "brass")
    for x, z, yaw in ((7.6, 8.6, 270), (-7.6, 10.2, 90)):                    # two doors that are none
        with k.here(x + (0.4 if yaw == 270 else -0.4), z, yaw):
            k.card("liftdoor", (0, 1.22, 0.01), (0, 0, 1), 1.8, 2.4); k.glow(mf.box(1.2, 0.05, 0.03).move(0, 2.42, 0.10), HOT, 1.2)
        portal(k, 8 - 0.0 if yaw == 270 else -8, z, yaw, 1.9, 2.5, HOT, "white", power=1.2)
    tool(k, key, "poster_records", WARM, 9.0)
    # overhead: their floor
    with down(k, 0, 9.0):
        k.quad("carpet", (0, 0.012, 0), (0, 1, 0), 7.4, 5.0, (0, 0, 1), None, rgb("#ff8a5a")); k.quad("carpet", (0, 0.02, 0), (0, 1, 0), 6.4, 4.0, (0, 0, 1), None, rgb("#ffd08a"))
        with k.here(0, -1.5, 0):
            k.sofa(2.6, (0.80, 0.16, 0.42), solid=False)
        with k.here(-2.4, 0.2, 90):
            k.sofa(1.7, (0.30, 0.18, 0.78), solid=False)
        with k.here(2.4, 0.2, 270):
            k.sofa(1.7, (0.30, 0.18, 0.78), solid=False)
        k.T("white", mf.cylinder(0.62, 0.05, 14).move(0, 0.40, 0.3)); k.T("black", mf.cylinder(0.10, 0.40, 7).move(0, 0, 0.3)); k.inked(mf.box(0.34, 0.03, 0.26).rotate(y=20).move(0.2, 0.45, 0.35), rgb(HOT)); k.inked(mf.box(0.34, 0.03, 0.26).rotate(y=-30).move(-0.22, 0.45, 0.2), rgb(ACID)); floorlamp(k, 1.75, -1.5, 1.35, WARM, 7.0, 7.0); floorlamp(k, -2.6, -1.4, 1.35, WARM, 5.0, 7.0)
    with down(k, 0, 0):
        plant(k, -6.6, 5.4, 1.9, 1); plant(k, 6.7, 12.6, 1.9, 2); plant(k, -4.4, 12.9, 1.5, 3); plant(k, 4.4, 1.9, 1.5, 4); cooler(k, 7.3, 7.6, 270); cooler(k, 6.8, 7.6, 270); ochair(k, -5.4, 2.6, 40, "#b8f03a"); ochair(k, -4.2, 2.3, -20, "#b8f03a")
    # their staircase comes down out of the ceiling and stops in mid air
    for i in range(12):
        y = 6.0 - 0.27 * (i + 1); z = 5.4 + 0.42 * i; k.T("white", mf.box(1.5, 0.10, 0.46).move(-6.85, y, z)); k.T("plum", mf.box(1.3, 0.03, 0.40).move(-6.85, y - 0.035, z))
    for s in (-0.78, 0.78):
        k.T("black", mf.beam((-6.85 + s, 5.95, 5.2), (-6.85 + s, 2.80, 10.15), 0.07, 0.32)); k.T("brass", rod((-6.85 + s, 4.95, 5.2), (-6.85 + s, 1.95, 10.0), 0.03)); [k.T("brass", rod((-6.85 + s, 5.6 - 0.636 * q * 1.2, 5.6 + 1.2 * q), (-6.85 + s, 4.72 - 0.636 * q * 1.2, 5.6 + 1.2 * q), 0.018)) for q in range(4)]
    k.paint("c_scuff", (1.6, 0, 6.2), (0, 1, 0), 0.7, 20); k.paint("c_paper", (-1.0, 0, 9.4), (0, 1, 0), 0.34, 30)


def r02(k, key):
    """OPEN PLAN: an office, and the same office."""
    doors(k, key, ACID)
    for i, (x, z) in enumerate(((-5.75, 20.0), (-5.75, 29.0), (5.75, 20.0), (4.6, 29.0))):
        with k.here(x, z):
            cubicle(k, "#8ad8a8", i)
    for x, z, w, l in ((-1.7, 17.2, 0.7, 2.2), (1.9, 21.0, 0.7, 2.2), (-1.9, 28.6, 0.7, 2.2), (1.4, 32.4, 2.2, 0.7), (9.0, 21.4, 0.7, 2.2), (-8.9, 21.5, 0.7, 2.2), (-6.0, 24.5, 2.2, 0.7), (6.2, 24.6, 2.2, 0.7), (8.2, 27.4, 0.7, 2.2), (-6.2, 32.9, 2.2, 0.7), (-6.6, 16.2, 2.2, 0.7)):
        troffer(k, x, z, w, l, "#f2ffe6", 6.2, 9.0, lamp=1.2)
    [floor_vent(k, x, z, 0.8) for x, z in ((0.0, 19.6), (-3.0, 25.6), (3.6, 25.8), (8.4, 32.0), (-8.6, 26.6))]
    for s in (-1.5, 1.5):                                                    # the open square of the copier
        strip(k, (s, 0, 23.0), (s, 0, 26.0), ACID, 0.08); strip(k, (-1.5, 0, 24.5 + s), (1.5, 0, 24.5 + s), ACID, 0.08)
    ring_glow(k, 0, 24.5, 2.6, UV, 0.05); k.lamp((0, 3.0, 24.5), ACID, 6.0, 6.0, (0, 0, 24.5), 60)
    # windows of a buried house
    for i, (x, z, yaw) in enumerate(((-10, 18.6, 90), (-10, 24.5, 90), (-10, 29.6, 90), (-3.6, 34.5, 180), (3.4, 34.5, 180))):
        f = np.array([math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))])
        with k.here(x, z, yaw):
            k.card("soil:%d" % ((1, 0, 2, 1, 2)[i]), (0, 2.0, -0.40), (0, 0, 1), 2.56, 1.96); k.glass((0, 2.0, -0.06), (0, 0, 1), 2.6, 2.0, rgb("#ffe0b0"), 0.07); [k.T("white", mf.box(0.09, 2.12, 0.12).move(e, 0.94, -0.01)) for e in (-1.32, 0, 1.32)]; k.T("white", mf.box(2.76, 0.10, 0.16).move(0, 0.92, 0.0)); k.T("white", mf.box(2.76, 0.10, 0.12).move(0, 2.98, 0.0)); k.lamp((0, 2.7, -0.18), WARM, 2.2, 3.5); k.lamp((0, 2.2, 0.9), WARM, 1.5, 4.0)
    # overhead: the same people, the other way up
    for i, (x, z, t) in enumerate(((-5.4, 20.0, "#ffb86a"), (-5.4, 29.0, "#ff8ac0"), (5.4, 20.0, "#ff8ac0"), (4.6, 29.0, "#ffb86a"))):
        with down(k, x, z):
            cubicle(k, t, i + 2, solid=False); floorlamp(k, -1.9, 2.2, 1.0, WARM, 3.2, 5.0)
    with down(k, 0, 24.5):
        k.quad("carpet", (0, 0.012, 0), (0, 1, 0), 3.8, 5.4, (0, 0, 1), None, rgb("#c9a0ff")); k.T("white", mf.box(1.5, 0.06, 3.4).move(0, 0.72, 0)); [k.T("black", mf.box(0.10, 0.72, 0.9).move(0, 0, e)) for e in (-1.1, 1.1)]; [ochair(k, s * 1.15, z, -90 * s, ("#7a4dff", "#b8f03a", "#ff3d94")[i % 3]) for s in (-1, 1) for i, z in enumerate((-1.15, 0, 1.15))]; stack(k, 0.3, 0.4, 0.34, 1, 1)
        cooler(k, 4.6, -7.6, 0); cooler(k, 5.1, -7.6, 0); plant(k, -0.4, 6.6, 1.3, 5); plant(k, 8.4, -8.0, 1.3, 6); plant(k, -8.2, 1.0, 1.3, 7); plant(k, 8.8, 4.4, 1.3, 8)
    for i, (x, z, s) in enumerate(((1.0, 18.6, 20), (-1.6, 22.0, 80), (2.8, 27.6, -30), (-3.2, 31.2, 45), (7.2, 25.8, 10), (-7.6, 25.8, 120), (0.6, 30.0, 200))):
        k.paint("c_paper", (x, 0, z), (0, 1, 0), 0.36, s)                    # what fell off their desks, that is: up
    k.poster("scores", (9.985, 2.0, 19.4), (-1, 0, 0), 2.4, 1.2, 180, "black"); k.poster("scores", (9.985, 2.0, 25.2), (-1, 0, 0), 2.4, 1.2, 180, "black"); k.poster("hush", (0.0, 1.95, 34.485), (0, 0, -1), 1.3, 1.3, 180, "brass"); k.poster("hush", (-6.0, 1.95, 14.515), (0, 0, 1), 1.5, 1.5, 180, "brass"); k.paint("g_ear", (9.98, 1.1, 22.4), (-1, 0, 0), 0.5)


def r03(k, key):
    """SHOWROOM: an arcade; light comes from below, out of the plinths."""
    doors(k, key, UV); dolls = [at(k, key, "doll%d" % (i + 1)) for i in range(8)]
    for i, (x, _, z, yaw) in enumerate(dolls):
        k.inked(mf.cylinder(0.62, 0.05, 18).move(x, 0, z), rgb(PAPER)); ring_glow(k, x, z, 0.70, (WARM, "#ff9ad8", "#9fd0ff", "#ffe0b0")[i % 4], 0.10, 0.03, 20); k.lamp((x, 3.1, 30 + (z - 30) * 0.3), "#fff0dc", 6.5, 5.5, (x, 0.6, z), 34); k.light_beam((x, 3.7, 30 + (z - 30) * 0.45), (x, 0.05, z), 0.10, 0.62, "#fff0dc", 0.20)
        k.T("black", mf.lathe([(0.15, 0.0), (0.12, 0.24), (0.05, 0.30)], 8, cap_ends=False).move(x, 3.60, 30 + (z - 30) * 0.45)); k.glow(mf.disc(0.13, 8).flip().move(x, 3.62, 30 + (z - 30) * 0.45), "#fff4e0", 1.3)
    n = 0
    for xs, z, yaw, s in ((CASES_S, 28.0, 0, -1), (CASES_N, 32.0, 180, 1)):
        for i, x in enumerate(xs):
            hue = ("#ff6ab8", "#8a6aff", "#5ad0ff", "#ffb04a", "#b8f03a")[(i * 2 + (s > 0)) % 5]; k.block((x, 1.35, z + s * 0.55), (1.72, 2.6, 1.0), "glass case")
            with k.here(x, z, yaw, 0.12):
                k.glass((0, 1.25, -0.03), (0, 0, 1), 1.7, 2.5, rgb("#e8e0ff"), 0.10); [k.T("brass", mf.box(0.07, 2.62, 0.10).move(e * 0.88, -0.06, 0.02)) for e in (-1, 1)]; k.T("brass", mf.box(1.84, 0.12, 0.14).move(0, 2.50, 0.02)); k.T("black", mf.box(1.84, 0.16, 0.12).move(0, -0.14, 0.01)); k.lamp((0, 2.3, -0.25), "#fff2dc", 7.5, 3.4, (0, 0.9, -0.7), 42); k.lamp((0, 1.2, -0.75), hue, 3.2, 2.6); k.halo((0, 1.2, -1.02), 1.0, hue, 0.38); k.glow(mf.box(1.2, 0.04, 0.05).move(0, 2.42, -0.95), hue, 1.2); k.glow(mf.box(1.5, 0.03, 0.04).move(0, 0.0, -1.0), hue, 1.0)
                if n % 5 == 4:                                               # a case with only one lonely thing in it
                    k.T("white", mf.cylinder(0.24, 0.9, 9).move(0, 0, -0.55)); k.round_card("trophy:0", (0, 1.35, -0.55), (0, 0, 1), 0.40, 14); k.T("brass", mf.torus(0.42, 0.03, 14, 4).rotate(x=90).move(0, 1.35, -0.57))
                else:
                    mannequin(k, (-0.12, 0.10, 0.0)[n % 3], -0.58, (12, -14, 0, 8)[n % 4], n, ("#3a3468", "#ff4f9c", "#7a4dff", "#ffb03a")[n % 4], (ACID, CYAN, WARM, PAPER)[n % 4])
            n += 1
    for x in np.arange(12.3, 38.4, 5.2):                                     # brass hoops hold the vault
        P = [(x, 0.0, 30 + 1.96 * e) for e in (1,)] + [(x, 2.9 + 1.06 * math.sin(t), 30 + 1.96 * math.cos(t)) for t in np.linspace(0, math.pi, 9)] + [(x, 0.0, 28.04)]; [k.T("brass", mf.beam(a, b, 0.10, 0.07)) for a, b in zip(P[:-1], P[1:])]
    for z in (29.9, 30.1):
        strip(k, (12.0, 0, z), (37.0, 0, z), UV, 0.03)
    troffer(k, 37.0, 30.0, 0.8, 2.2, WARM, 9.0, 7.0, lamp=1.4); k.lamp((36.6, 2.8, 30), WARM, 5.0, 6.0); k.lamp((12.2, 2.6, 30), "#c8b0ff", 5.0, 6.0); k.poster("hush", (36.9, 1.75, 28.015), (0, 0, 1), 1.5, 1.5, 180, "brass"); k.lamp((36.9, 2.7, 28.9), WARM, 3.0, 3.5)


def r04(k, key):
    """GLASS BRIDGE."""
    deck(k); doors(k, key, CYAN); tool(k, key, "poster_gun:0", CYAN, 7.0, 1.3)
    for i in range(7):                                                       # ribs of a tube without a lid
        z = 34.6 + 2.95 * i
        for s in (-1, 1):
            P = [(41.5 + s * u, v, z) for u, v in ((2.44, 0.95), (2.80, 1.7), (2.92, 2.5), (2.74, 3.3), (2.25, 4.0), (1.50, 4.45))]; [k.T("steel", mf.beam(a, b, 0.11, 0.13)) for a, b in zip(P[:-1], P[1:])]; k.glow(octa(P[-1], 0.09), CYAN, 1.3); k.halo(P[-1], 0.55, CYAN, 0.26)
    for x, z in ((40.05, 42.85), (42.95, 46.85)):                            # ventilators
        with k.here(x, z):
            k.T("steel", mf.lathe([(0.40, 0.0), (0.40, 0.72), (0.46, 0.78), (0.46, 1.02), (0.30, 1.10), (0.0, 1.10)], 12)); k.glow(mf.cylinder(0.405, 0.07, 12, False).move(0, 0.60, 0), CYAN, 1.1); [k.T("black", mf.box(0.03, 0.34, 0.03).move(0.40 * math.cos(a), 0.12, 0.40 * math.sin(a))) for a in np.arange(8) * math.pi / 4]; k.block((0, 0.55, 0), (0.9, 1.1, 0.9), "metal ventilator")
    for z, c in ((29.9, WHITE), (56.0, WHITE)):
        troffer(k, 41.5, z, 2.4, 0.8, c, 8.0, 9.0, lamp=1.2)
    for s in (-1, 1):                                                        # light in the edges of the bridge
        strip(k, (41.5 + s * 2.30, 0, 33.8), (41.5 + s * 2.30, 0, 52.7), CYAN, 0.07)
    # far below: a record as big as a house, and the arm that reads it
    c = np.array([41.5, -16.4, 43.2]); k.inked(mf.lathe([(5.6, 0.0), (5.6, 0.35), (5.3, 0.45), (0.0, 0.45)], 36).move(*c), rgb("#3a2f6a")); k.glow(mf.lathe([(5.62, 0.10), (5.62, 0.22)], 36, cap_ends=False).move(*c), HOT, 1.2)
    for r, col, e in ((5.0, HOT, 0.9), (4.3, UV, 1.0), (3.6, CYAN, 0.9), (2.9, UV, 1.0)):
        ring_glow(k, c[0], c[2], r, col, 0.10, c[1] + 0.47, 40, e)
    k.round_card("bigshow:0", (c[0], c[1] + 0.48, c[2]), (0, 1, 0), 2.1, 24); k.T("steel", mf.cylinder(0.22, 1.4, 9).move(c[0], c[1] + 0.4, c[2])); k.glow(octa((c[0], c[1] + 2.0, c[2]), 0.30, 0.45), "#ffffff", 1.3); k.halo((c[0], c[1] + 1.8, c[2]), 3.4, HOT, 0.42, (0, 1, 0))
    k.T("steel", mf.beam((47.2, -14.6, 48.8), (43.9, -15.5, 45.4), 0.34, 0.40)); k.T("black", mf.box(1.0, 0.7, 1.5).rotate(y=45).move(43.8, -16.0, 45.3)); k.T("steel", mf.cylinder(0.8, 2.8, 10).move(47.2, -17.0, 48.8)); k.glow(octa((43.5, -15.9, 45.0), 0.16), ACID, 1.3)
    for a in np.arange(3) * 2.094:                                           # dust that turns with it
        k.light_beam(tuple(c + [4.6 * math.cos(a), 0.6, 4.6 * math.sin(a)]), tuple(c + [2.0 * math.cos(a + 0.5), 14.5, 2.0 * math.sin(a + 0.5)]), 0.7, 2.2, HOT, 0.12)
    k.lamp(c + [0, 2.6, 0], HOT, 90.0, 22.0); k.lamp(c + [-5, 6, 5], UV, 60.0, 20.0); k.lamp(c + [5, 9, -6], CYAN, 40.0, 18.0)
    # storeys of the shaft: rings with lit windows, one of them broken
    for y, col in ((-3.6, CYAN), (-7.4, UV), (-11.2, HOT)):
        q = [(34.4, 36.17), (36.57, 33.9), (46.43, 33.9), (48.6, 36.17), (48.6, 50.33), (46.43, 52.6), (36.57, 52.6), (34.4, 50.33)]
        for a, b in zip(q, q[1:] + q[:1]):
            k.T("steel", mf.beam((a[0], y, a[1]), (b[0], y, b[1]), 0.55, 0.30)); m = (np.array(a) + b) / 2 - [41.5, 43.25]; m = -m / np.linalg.norm(m); n = np.array([b[1] - a[1], a[0] - b[0]]); n = n / np.linalg.norm(n); n = n if n @ m > 0 else -n; d = (np.array(b) - a); L = np.linalg.norm(d); d = d / L
            for j in range(int(L // 2.2)):
                u = (j + 0.5) * L / int(L // 2.2); w = np.array(a) + d * u + n * 0.03; k.quad("glow", (w[0], y + 1.7, w[1]), (n[0], 0, n[1]), 1.1, 1.5, (0, 1, 0), None, rgb(("#ffd38a", "#2a2f6a", "#8fd8ff", "#3a2a7a")[(j * 3 + int(abs(y))) % 4]) * 0.95)
    # overhead: the board meets in the air
    with down(k, 41.5, 43.2, 0, 11.0):
        k.quad("carpet", (0, 0.012, 0), (0, 1, 0), 6.0, 11.0, (0, 0, 1), None, rgb("#ff8a6a")); k.T("wood", mf.box(1.9, 0.10, 8.0).move(0, 0.72, 0)); [k.T("black", mf.box(0.9, 0.72, 0.2).move(0, 0, e)) for e in (-2.8, 0, 2.8)]
        for i, z in enumerate((-3.2, -1.6, 0, 1.6, 3.2)):
            [ochair(k, s * 1.45, z, -90 * s, ("#ff3d94", "#7a4dff")[(i + (s > 0)) % 2]) for s in (-1, 1)]; k.T("white", mf.box(0.30, 0.02, 0.22).move(0.55, 0.82, z)); k.T("black", mf.box(0.34, 0.24, 0.03).rotate(x=-14).move(-0.5, 0.83, z))
        ochair(k, 0, -4.8, 0, "#b8f03a"); [floorlamp(k, x, z, 1.5, WARM, 14.0, 11.0) for x, z in ((-2.6, -4.6), (2.6, 4.6), (2.6, -4.6), (-2.6, 4.6))]; plant(k, -4.8, -6.5, 1.9, 11); plant(k, 4.8, 6.5, 1.9, 12); plant(k, 5.0, -5.0, 1.6, 13)
    k.poster("scores", (34.03, 3.2, 43.2), (1, 0, 0), 5.0, 2.5, 180, "black"); k.poster("hush", (48.97, 3.2, 43.2), (-1, 0, 0), 3.4, 3.4, 180, "brass"); k.lamp((36.6, 4.4, 43.2), WARM, 12.0, 8.0); k.lamp((46.4, 4.4, 43.2), WARM, 12.0, 8.0)
    k.lamp((37.2, 6.5, 37.5), ICE, 22.0, 15.0); k.lamp((45.8, 6.5, 49.0), ICE, 22.0, 15.0); k.paint("c_scuff", (41.6, 0, 31.2), (0, 1, 0), 0.6, 80); k.poster("trophy:1", (43.985, 2.2, 54.6), (-1, 0, 0), 1.3, 1.3, 180, "brass"); k.poster("trophy:0", (43.985, 2.2, 56.6), (-1, 0, 0), 1.3, 1.3, 180, "brass"); k.lamp((43.2, 3.3, 55.6), WARM, 6.0, 5.0)


def r05(k, key):
    """SERVER ROW: small lights like a town at night."""
    doors(k, key, ACID); g = np.random.default_rng(5); hues = ("#ffd36a", "#ffd36a", "#ffb04a", ACID, ACID, CYAN, "#ff5fa8", "#e8f4ff"); F = {}

    def led(x, y, z, n, w, h, c, e=1.2):
        F.setdefault((c, e), []).append((x, y, z, n, w, h))
    for s, z in ((1, 54.0), (-1, 58.0)):                                     # each wall is a skyline: houses of lights, high ones and low ones
        x = 8.8; top = 2.6 if s > 0 else 2.9
        while x < 38.0:
            w = float(g.choice([0.5, 0.75, 1.0, 1.25])); H = float(g.uniform(0.7, top)) if g.random() < 0.8 else 0.4
            if not (21.5 < x + w and x < 24.5):
                for u in np.arange(x + 0.08, x + w - 0.04, 0.125):
                    for v in np.arange(0.16, H, 0.150):
                        if g.random() < 0.52:
                            led(u, v, z + s * 0.012, s, 0.050, 0.070, hues[int(g.integers(0, 8))])
                if g.random() < 0.35:
                    led(x + w / 2, H + 0.12, z + s * 0.012, s, 0.07, 0.07, "#ff3a4a", 1.4)
            x += w + 0.06
    for (c, e), v in F.items():
        P = np.array([[(x - w / 2, y - h / 2, z), (x + w / 2, y - h / 2, z), (x + w / 2, y + h / 2, z), (x - w / 2, y + h / 2, z)] for x, y, z, n, w, h in v]).reshape(-1, 3); q = np.arange(len(v)) * 4; I = np.concatenate([np.stack([q, q + 1, q + 2], 1), np.stack([q, q + 2, q + 3], 1)]); f = np.array([n for *_, n, w, h in v] * 2); flip = f > 0; I = np.where(flip[:, None], I, I[:, ::-1]); N = np.repeat([[0, 0, float(n)] for *_, n, w, h in v], 4, 0); m = mf.Mesh(P, I, N, np.zeros((len(P), 2))); T = m.P[m.I]; ok = (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2] * f) > 0; m.I = np.where(ok[:, None], m.I, m.I[:, ::-1]); k.B("glow", m, rgb(c) * e)
    for x in np.arange(9.6, 38.0, 1.1):                                      # their reflection in the floor
        if not 21.5 < x < 24.5:
            for z, d in ((54.02, 1), (57.98, -1)):
                c = hues[int(g.integers(0, 8))]; a = float(g.uniform(0.10, 0.26)); w = float(g.uniform(0.10, 0.3)); L = float(g.uniform(0.5, 1.2)); m = mf.Mesh(np.array([(x - w, 0.012, z), (x + w, 0.012, z), (x + w * 0.7, 0.012, z + d * L), (x - w * 0.7, 0.012, z + d * L)]), np.array([(0, 2, 1), (0, 3, 2)] if d > 0 else [(0, 1, 2), (0, 2, 3)]), np.tile([0, 1.0, 0], (4, 1)), np.zeros((4, 2))); m.C[:, :3] = rgb(c); m.C[:, 3] = [a, a, 0, 0]; k.beams.append(m)
    for x in np.arange(10.0, 38.5, 2.6):                                     # their cable floor is our ceiling
        k.T("steel", mf.beam((x, 3.44, 54.95), (x, 3.44, 56.6), 0.08, 0.06))
    for z, r, c in ((55.35, 0.07, "#7a4dff"), (55.55, 0.05, "#ff3d94"), (55.72, 0.05, "#3fe0f0"), (56.2, 0.09, "#4a4f80")):
        k.pipe([(8.6, 3.32, z), (38.4, 3.32, z)], r, c, flange=0, seg=5)
    for z, s in ((58.0, 1), (54.0, -1)):                                     # side streets: the town goes on
        for i in range(3):
            y = z + s * (0.7 + 0.8 * i)
            for e in (-1, 1):
                k.T("black", mf.box(0.34, 2.5, 0.62).move(23.0 + e * (1.10 - 0.10 * i), 0, y)); [k.quad("glow", (23.0 + e * (1.10 - 0.10 * i) - e * 0.18, v, y + u), (-e, 0, 0), 0.07, 0.07, (0, 1, 0), None, rgb(hues[int(g.integers(0, 8))]) * 1.2) for v in np.arange(0.2, 2.4, 0.22) for u in (-0.2, 0.0, 0.2) if g.random() < 0.6]
        k.round_card("moon", (23.0, 1.75, z + s * 2.52), (0, 0, -s), 0.62, 20); k.halo((23.0, 1.75, z + s * 2.3), 1.3, "#ffd9a0", 0.30, (0, 0, -s)); k.lamp((23.0, 1.9, z + s * 1.7), "#ffc890", 5.0, 5.0); k.block((23.0, 1.3, z + s * 1.45), (2.7, 2.7, 2.6), "metal rack")
    for i, x in enumerate(np.arange(11.5, 38.0, 5.2)):
        k.lamp((x, 1.9, 56.0), (ACID, UV, "#8fd8ff")[i % 3], 7.5, 7.5); strip(k, (x - 0.9, 0, 56.0), (x + 0.9, 0, 56.0), (ACID, UV, CYAN)[i % 3], 0.05)
    k.lamp((36.8, 2.2, 56), WHITE, 5.0, 6.0); k.paint("c_paper", (32.0, 0, 56.8), (0, 1, 0), 0.34, 30)


def r06(k, key):
    """TAPE VAULT."""
    doors(k, key, UV); tool(k, key, "poster_theremin", "#fff0c8", 16.0, 1.6); nx, _, nz, _ = at(k, key, "nook"); k.light_beam((nx, 6.9, nz), (nx, 0.05, nz), 0.35, 1.25, "#fff0c8", 0.34); k.lamp((nx, 6.4, nz), "#ffe2a8", 260.0, 11.0, (nx, 0, nz), 30); k.lamp((nx, 1.6, nz), "#ffd890", 22.0, 7.5); k.halo((nx, 0.3, nz), 1.7, "#fff0c8", 0.22, (0, 1, 0))
    for i, z in enumerate((53.9, 58.1)):                                     # two shelves in the room
        with k.here(-3.1, z):
            k.mass(-1.5, 0.12, -0.46, 1.5, 2.14, 0.46, ("tapes", "#c0b0ff"), ("panel", "#5a4a98"), solid=False); k.T("steel", mf.box(3.10, 0.12, 1.02)); k.T("steel", mf.box(3.10, 0.07, 1.02).move(0, 2.13, 0)); [k.T("steel", mf.box(0.09, 2.2, 1.02).move(e, 0, 0)) for e in (-1.5, 0, 1.5)]; k.block((0, 1.1, 0), (3.0, 2.2, 1.0), "metal shelf")
            [k.inked(mf.cylinder(0.26, 0.09, 12).move(e, 2.2, 0.1), rgb(c)) for e, c in ((-0.9, HOT), (0.2, "#8f94c0"), (0.95, ACID))]
    k.crate(0.8, 0.4, 1.0, 7.6, 0, 61.7, 0, style="plum"); k.crate(0.8, 0.8, 0.9, 7.6, 0, 62.65, 0, style="plum"); k.crate(0.8, 0.8, 0.9, 7.6, 0, 63.55, 0, style="plum")
    k.T("steel", mf.box(0.62, 0.08, 1.9).move(7.66, 2.22, 62.9)); [k.T("steel", mf.beam((7.95, 1.9, z), (7.45, 2.22, z), 0.05, 0.05)) for z in (62.1, 63.7)]; [k.inked(mf.box(0.30, 0.22, 0.18).move(7.7, 2.30, z), rgb(c)) for z, c in ((62.2, "#7a4dff"), (63.5, HOT))]
    # the round door of the vault, open against the wall
    with k.here(7.62, 59.35, 270, 1.78):
        k.T("steel", mf.cylinder(1.62, 0.30, 26).rotate(x=90)); k.T("iron", mf.torus(1.34, 0.09, 26, 5).rotate(x=90).move(0, 0, 0.31)); k.T("steel", mf.cylinder(0.92, 0.12, 20).rotate(x=90).move(0, 0, 0.29)); k.T("brass", mf.torus(0.56, 0.06, 18, 5).rotate(x=90).move(0, 0, 0.56)); k.T("brass", mf.cylinder(0.16, 0.36, 9).rotate(x=90).move(0, 0, 0.30))
        for a in np.arange(5) * 1.2566:
            k.T("brass", rod((0, 0, 0.56), (0.56 * math.cos(a), 0.56 * math.sin(a), 0.56), 0.045))
        for a in np.arange(10) * 0.6283:
            k.T("steel", mf.cylinder(0.10, 0.26, 7).rotate(z=90).move(0.13, 0, 0).rotate(z=0).move(1.52, 0, 0.10).rotate(z=math.degrees(a)))
        k.glow(mf.torus(1.12, 0.03, 26, 4).rotate(x=90).move(0, 0, 0.31), UV, 1.2); k.block((0, -0.1, 0.15), (2.9, 3.2, 0.3), "metal door")
    # reels as big as cart wheels on the walls, tape runs from one to the next
    R = ((-5.93, 3.6, 51.2, 1.15, "#e0d8ff"), (-5.93, 5.0, 54.6, 0.85, HOT), (-5.93, 3.3, 57.4, 1.05, "#e0d8ff"), (-5.93, 4.9, 60.9, 1.2, ACID))
    for x, y, z, r, c in R:
        with k.here(x, z, 90, y):
            k.inked(mf.cylinder(r, 0.10, 20).rotate(x=90), rgb(c)); [k.inked(mf.cylinder(r * 0.27, 0.03, 9).rotate(x=90).move(r * 0.55 * math.cos(a), r * 0.55 * math.sin(a), 0.09), rgb(BLACK)) for a in np.arange(3) * 2.094 + r]; k.T("steel", mf.cylinder(r * 0.2, 0.24, 9).rotate(x=90))
    for a, b in zip(R[:-1], R[1:]):
        k.P(rod((-5.86, a[1] + a[3] * 0.98, a[2]), (-5.86, b[1] + b[3] * 0.98, b[2]), 0.035), "#241c44")
    for x, z, w in ((-3.6, 50.2, 1.6), (-3.6, 61.8, 1.6), (3.4, 50.4, 1.6), (4.2, 61.6, 1.6)):
        troffer(k, x, z, w, 0.5, "#8a6aff", 5.0, 6.0, lamp=0.9, energy=0.9)
    k.lamp((-3, 5.0, 56), "#8a6aff", 5.0, 8.0); k.lamp((6.4, 3.4, 59.3), CYAN, 5.0, 5.0)
    for z in (49.6, 62.4):                                                   # ladders on rails
        with k.here(-5.55, z, 90):
            [k.T("brass", rod((e, 0, 0.35), (e, 5.6, -0.30), 0.035)) for e in (-0.28, 0.28)]; [k.T("brass", rod((-0.28, y, 0.35 - y * 0.116), (0.28, y, 0.35 - y * 0.116), 0.025)) for y in np.arange(0.4, 5.6, 0.45)]
    for i, (x, z, c) in enumerate(((-1.0, 49.6, "cassette:0"), (2.4, 62.2, "cassette:1"))):
        k.quad("screen", (x, 3.6, 48.02 if i == 0 else 63.98), (0, 0, 1 if i == 0 else -1), 2.4, 1.2, (0, -1, 0), k.cells_[c]) if i == 0 else None
    k.poster("trophy:1", (5.6, 2.2, 48.015), (0, 0, 1), 1.0, 1.0, 180, "brass"); k.paint("g_ear", (-2.6, 1.7, 63.98), (0, 0, -1), 0.7)


def r07(k, key):
    """TANK FLOOR."""
    doors(k, key, CYAN)
    for i in range(1, 6):                                                    # islands: four desks pushed together, with a step on both long sides
        x, y, z, _ = at(k, key, "isle%d" % i); c = ("#ff9a5a", "#ffd36a", HOT, ACID, "#ff9a5a")[i - 1]
        with k.here(x, z):
            k.mass(-1.4, 0, -1.1, 1.4, 0.74, 1.1, ("panel", "#f0f4ff"), None, name="wood desk"); k.mass(-1.44, 0.74, -1.14, 1.44, 0.80, 1.14, ("panel", c), ("planks", c), solid=False)
            for s in (-1, 1):
                k.mass(-1.4, 0, 1.1 if s > 0 else -1.7, 1.4, 0.40, 1.7 if s > 0 else -1.1, ("panel", "#c8d8ff"), ("planks", "#e8d8ff"), name="wood step"); strip(k, (-1.36, 0.30, s * 1.705), (1.36, 0.30, s * 1.705), CYAN, 0.06, (0, 0, s))
                [k.T("black", mf.box(0.02, 0.5, 0.5).move(s * 1.41, 0.12, e)) for e in (-0.55, 0.55)]
            ring = [(-1.75, -2.05), (1.75, -2.05), (1.75, 2.05), (-1.75, 2.05)]; [strip(k, (*[a[0], 0][:1], 0, a[1]), (b[0], 0, b[1]), "#dff6ff", 0.05, energy=0.9) for a, b in zip(ring, ring[1:] + ring[:1])]
    for i, (x, z, yaw, w) in enumerate(((-10, 78.5, 90, 4.6), (-10, 69.6, 90, 4.6), (12, 80.0, 270, 3.4), (5.4, 84.5, 180, 4.6), (-3.8, 84.5, 180, 4.6))):
        with k.here(x, z, yaw, 1.3):
            k.card("fish", (0, 1.15, -0.40), (0, 0, 1), w - 0.04, 2.26, (0, -1, 0)); k.glass((0, 1.15, -0.04), (0, 0, 1), w, 2.3, rgb("#8fe8ff"), 0.12); [k.T("white", mf.box(0.14, 2.5, 0.14).move(e * (w / 2 + 0.06), -0.10, 0)) for e in (-1, 1)]; [k.T("white", mf.box(w + 0.26, 0.14, 0.16).move(0, v, 0)) for v in (-0.13, 2.28)]; k.lamp((0, 0.4, -0.18), "#8fe8ff", 4.0, 4.0); k.lamp((0, 1.4, 1.2), "#5ad0ff", 9.0, 7.5)
    for x, z in ((-7.6, 65.9), (6.0, 66.0), (-8.6, 74.6), (0.4, 75.8), (8.8, 69.6), (0.6, 82.8), (9.6, 77.4)):
        troffer(k, x, z, 1.4, 0.5, "#c8f0ff", 5.5, 8.0, lamp=0.9)
    # their office: what floats there cannot fall
    with down(k, 1, 75):
        k.quad("carpet", (0, 0.012, 0), (0, 1, 0), 9.0, 7.0, (0, 0, 1), None, rgb("#ff8ac0"))
        with k.here(0, 0, 0, scale=1.75):
            cooler(k, 0, 0, 0)
        k.halo((0, 2.3, 0), 1.3, CYAN, 0.35, (0, 1, 0)); k.lamp((0, 4.3, 0), CYAN, 12.0, 9.0)
        for i, (x, z, yaw) in enumerate(((-3.0, -2.2, 30), (3.0, -2.0, -30), (-3.1, 2.0, 150), (3.0, 2.2, 210), (-7.4, 0, 90), (7.6, 1.0, 270), (0, -6.4, 0), (-6.4, 6.4, 45), (6.6, -6.4, 315))):
            desk(k, x, z, yaw, i, seat=("#7a4dff", HOT, "#ffcf7a")[i % 3])
        floorlamp(k, -5.2, -3.4, 1.5, WARM, 9.0, 8.0); floorlamp(k, 5.4, 4.2, 1.5, WARM, 9.0, 8.0); floorlamp(k, 5.0, -4.4, 1.5, WARM, 9.0, 8.0); floorlamp(k, -5.0, 4.4, 1.5, WARM, 9.0, 8.0); plant(k, -9.0, 7.4, 1.9, 21); plant(k, 9.4, 7.0, 1.9, 22); plant(k, 9.0, -8.0, 1.9, 23); plant(k, -8.6, -8.2, 1.9, 24)
    for x, z, s in ((-2.2, 67.4, 15), (4.8, 76.6, 70), (-6.4, 76.6, -20), (8.8, 82.4, 40)):
        k.paint("c_paper", (x, 0, z), (0, 1, 0), 0.4, s)
    # the first music: the light of the studio falls through the door
    for i, c in enumerate((HOT, "#ffb04a", ACID, CYAN, UV)):
        m = mf.Mesh(np.array([(11.95, 0.02, 73.5 + 0.42 * i), (11.95, 0.02, 73.86 + 0.42 * i), (8.9, 0.02, 72.2 + 1.05 * i), (8.9, 0.02, 71.6 + 1.05 * i)]), np.array([(0, 1, 2), (0, 2, 3)]), np.tile([0, 1.0, 0], (4, 1)), np.zeros((4, 2))); T = m.P[m.I]; m.I = m.I if np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0])[1] > 0 else m.I[:, ::-1].copy(); m.C[:, :3] = rgb(c); m.C[:, 3] = [0.75, 0.75, 0.0, 0.0]; k.beams.append(m)
    k.lamp((10.6, 1.4, 74.5), HOT, 6.0, 6.0); k.paint("g_wave", (11.98, 2.0, 70.4), (-1, 0, 0), 1.0); k.poster("hush", (-5.6, 2.4, 64.515), (0, 0, 1), 1.7, 1.7, 180, "brass"); k.poster("scores", (7.2, 2.4, 64.515), (0, 0, 1), 2.6, 1.3, 180, "black")


def torn(k, p, n, s=1.4, q=0, foam_="#ffcf7a", light=HOT):
    """Where the clean skin of the house has burst: a ragged hole, foam in its edge, flaps that bend outward, light from inside."""
    p, n = np.asarray(p, float), unit(np.asarray(n, float)); k.paint("c_crack:%d" % (q % 2), p, n, s * 1.7, q * 50, off=0.02); g = np.random.default_rng(q); u = unit(np.cross(n, [0.1, 1.0, 0.2])); v = np.cross(n, u); m = 11; A = np.arange(m) * 2 * math.pi / m + g.uniform(-0.16, 0.16, m); r = g.uniform(0.75, 1.15, m)
    at_ = lambda a, d, h: p + (u * math.cos(a) * 1.25 + v * math.sin(a) * 0.85) * d * s + n * h                                                                                # noqa: E731
    for d, h, c, e in ((0.40, 0.030, BLACK, 1.0), (0.355, 0.036, foam_, 0.80), (0.285, 0.042, BLACK, 1.0), (0.255, 0.048, light, 1.15), (0.17, 0.054, "#fff4dc", 1.15)):
        P = [p + n * h] + [at_(A[i // 2] if i % 2 == 0 else (A[i // 2] + (A[(i // 2 + 1) % m] + (2 * math.pi if i // 2 == m - 1 else 0))) / 2, d * r[i // 2] * (1.0 if i % 2 == 0 else 0.80), h) for i in range(2 * m)]; face(k, "glow", P, [(0, 1 + i, 1 + (i + 1) % (2 * m)) for i in range(2 * m)], n, c, e)
    for i in range(0, m, 2):                                                 # flaps
        a, b_ = A[i] - 0.20, A[i] + 0.20; t = at_(A[i], 0.62 * r[i], s * 0.20); P = np.array([at_(a, 0.36 * r[i], 0.05), at_(b_, 0.36 * r[i], 0.05), t]); w = flatuv(k, mf.Mesh(P, np.array([(0, 1, 2)]), None, np.zeros((3, 2)))); w.C[:, :3] = np.float32(rgb("#f4f0ff") * g.uniform(0.8, 1.0)); k.B("cloth", w)
    k.halo(p + n * 0.25, s * 0.75, light, 0.42, n)


def r08(k, key):
    """STUDIO B: the dance floor."""
    doors(k, key, HOT); tool(k, key, "poster_gun:1", WARM, 6.0, 1.35); g = np.random.default_rng(8); hue = ("#ff3d94", "#ffb03a", "#b8f03a", "#3fd8f0", "#7a4dff", "#ff6a4a"); T = 1.5
    for i in range(7):                                                       # glowing tiles, a little sunk into black
        for j in range(9):
            x, z = 17.0 + T * (i + 0.5), 67.75 + T * (j + 0.5)
            if abs(i - 3) + abs(j - 4) > 6:
                continue
            c = rgb(hue[(i + 2 * j) % 6]); e = 0.95 if (i + j) % 2 == 0 else 0.42; k.quad("glow", (x, 0.02, z), (0, 1, 0), T - 0.14, T - 0.14, (0, 0, 1), None, c * e + 0.03); k.quad("glow", (x - 0.22, 0.024, z + 0.24), (0, 1, 0), 0.62, 0.10, (0.7, 0, 0.7), None, np.minimum(c * e * 1.6 + 0.12, 1.2))
            if (i + j) % 4 == 0:
                k.lamp((x, 0.9, z), hue[(i + 2 * j) % 6], 6.5, 9.0)
    ring_glow(k, 21.5, 74.5, 6.6, "#ffffff", 0.05, 0.03, 40) if False else None
    # light wall behind the band
    k.mass(28.32, 0, 70.6, 28.58, 3.9, 78.4, ("panel", "#2a1f5a"), ("panel", "#4a3a8a"), name="metal wall", under=False); k.T("steel", mf.box(0.36, 0.14, 7.9).move(28.45, 3.88, 74.5))
    for i in range(13):
        for j in range(6):
            y, z = 0.55 + 0.58 * j, 70.9 + 0.6 * i; d = abs(i - 6) * 0.5 + abs(j - 2.5); c = hue[int(d) % 6]; k.glow(mf.disc(0.17, 8).rotate(z=90).move(28.30, y, z), c, 1.25 if (i + j) % 2 == 0 else 0.55)
    for z in (71.8, 74.5, 77.2):
        k.halo((28.15, 2.0, z), 2.2, HOT, 0.16, (-1, 0, 0)); k.lamp((27.4, 2.3, z), "#ff8ad8", 9.0, 9.0)
    for z in (68.4, 80.6):                                                   # speakers: cover, and a stack beside the wall
        with k.here(18.9, z, 90):
            k.T("black", mf.box(1.6, 1.1, 1.0)); k.block((0, 0.55, 0), (1.6, 1.1, 1.0), "wood speaker"); [k.T("iron", mf.cylinder(0.36, 0.05, 14).rotate(x=90).move(e, 0.55, 0.49)) for e in (-0.40, 0.40)]; [k.inked(mf.cylinder(0.24, 0.05, 12).rotate(x=90).move(e, 0.55, 0.52), rgb(HOT)) for e in (-0.40, 0.40)]; [k.inked(octa((e, 0.55, 0.58), 0.10), rgb(BLACK)) for e in (-0.40, 0.40)]
    for z, s in ((69.9, -1), (79.1, 1)):
        for j in range(3):
            k.T("black", mf.box(0.7, 1.2, 1.0).move(28.5, 1.22 * j, z)); k.T("iron", mf.cylinder(0.40, 0.05, 14).rotate(z=90).move(28.15, 0.6 + 1.22 * j, z)); k.inked(mf.cylinder(0.27, 0.05, 12).rotate(z=90).move(28.12, 0.6 + 1.22 * j, z), rgb((HOT, ACID, CYAN)[j]))
        k.block((28.5, 1.83, z), (0.7, 3.66, 1.0), "wood speaker"); k.paint(("g_note", "g_eyes")[s > 0], (28.86, 2.0, z), (1, 0, 0), 0.9 if s < 0 else 0.5); k.cable((28.7, 0.4, z), (29.6, 0.03, z + s * 1.6), 0.25, 0.035, (HOT, ACID)[s > 0], 7)
    # trusses and lamps under the roof
    A = [(21.5 + 5.6 * math.sin(a), 6.05, 74.5 + 5.6 * math.cos(a)) for a in np.arange(8) * math.pi / 4 + math.pi / 8]
    for a, b in zip(A, A[1:] + A[:1]):
        k.truss(a, b, 0.30)
    for i, a in enumerate(A):
        if i % 2 == 0:
            k.flood((a[0], a[1] - 0.35, a[2]), (21.5 + (a[0] - 21.5) * 0.2, 0, 74.5 + (a[2] - 74.5) * 0.2), (HOT, CYAN, "#ffd36a", UV)[i // 2], 26.0, 14.0, 28.0, 0.75, 0.24, 0.13)
        else:
            k.T("steel", rod((a[0], 7.2, a[2]), a, 0.03))
    # the first cracks: somebody was here
    torn(k, (12.52, 2.9, 78.9), (1, 0, 0), 1.6, 1); torn(k, (20.0, 3.2, 83.48), (0, 0, -1), 1.9, 2, light=CYAN); torn(k, (24.6, 2.6, 65.52), (0, 0, 1), 1.7, 3, light=ACID); k.paint("g_shout", (21.6, 2.35, 65.52), (0, 0, 1), 2.5); k.paint("g_guitar", (24.0, 2.0, 83.48), (0, 0, -1), 2.4); k.paint("g_wave", (16.9, 2.4, 83.48), (0, 0, -1), 1.3, 6); k.paint("g_bolt", (30.48, 2.6, 80.2), (-1, 0, 0), 1.6); k.paint("g_note", (30.48, 2.7, 68.6), (-1, 0, 0), 1.3); k.paint("splat:0", (18.6, 0, 82.4), (0, 1, 0), 1.0); k.paint("c_scuff", (16.0, 0, 73.0), (0, 1, 0), 0.9, 40)
    k.lamp((14.4, 2.4, 74.5), "#ffd0f0", 6.0, 6.5); k.lamp((17.5, 3.0, 67.6), ACID, 5.0, 6.0); k.lamp((17.5, 3.0, 81.4), CYAN, 5.0, 6.0); k.lamp((30.0, 2.4, 74.5), WARM, 4.0, 5.0)


def r09(k, key):
    """CLOCKWORK."""
    doors(k, key, WARM, "brass"); tool(k, key, "poster_katana", WARM, 7.0, 1.25)
    for i in (1, 2, 3):                                                      # where a blade swings: a line on the floor, a slot and a bearing above
        x = at(k, key, "pend%d" % i)[0]; k.T("brass", mf.box(0.34, 0.014, 4.9).move(x, 0, 74.5)); strip(k, (x, 0.008, 72.1), (x, 0.008, 76.9), "#ff5a3a", 0.09); k.T("iron", mf.box(0.5, 0.26, 1.0).move(x, 4.92, 74.5)); [cogwheel(k, (x + s * 0.34, 4.85, 74.5), (s, 0, 0), 0.62, 12, 0.10, BRASS, 0.2 * i) for s in (-1, 1)]; k.lamp((x, 3.4, 74.5), "#ff9a5a", 4.0, 5.0)
        for s in (-1, 1):
            k.T("brass", mf.box(0.30, 3.2, 0.10).move(x, 0, 74.5 + s * 2.44)); k.glow(octa((x, 3.35, 74.5 + s * 2.36), 0.09, 0.13), "#ff7a3a", 1.3); k.halo((x, 3.35, 74.5 + s * 2.3), 0.5, "#ff7a3a", 0.3)
    G = ((33.2, 2.7, 72.02, 1, 0.95, 16, BRASS), (36.2, 3.0, 72.02, 1, 0.55, 11, "#ff9a5a"), (40.0, 1.9, 72.02, 1, 0.80, 14, BRASS), (43.4, 2.7, 72.02, 1, 0.60, 12, "#c9b0ff"), (47.4, 1.9, 72.02, 1, 1.05, 18, BRASS), (48.9, 3.1, 72.02, 1, 0.42, 9, "#ff9a5a"), (36.9, 2.0, 76.98, -1, 0.70, 13, "#c9b0ff"), (39.9, 2.8, 76.98, -1, 0.62, 12, BRASS), (43.3, 1.9, 76.98, -1, 0.95, 16, "#ff9a5a"), (46.9, 2.6, 76.98, -1, 0.85, 14, BRASS), (48.8, 1.6, 76.98, -1, 0.45, 9, "#c9b0ff"))
    for x, y, z, s, r, n, c in G:
        cogwheel(k, (x, y, z), (0, 0, s), r, n, 0.16, c, 0.3 * x)
    # the hall: a dial you walk on, and a sky of wheels
    c = np.array([55.5, 0.0, 74.5]); k.round_card("dial", (c[0], 0.012, c[2]), (0, 1, 0), 4.75, 48); k.T("brass", mf.torus(4.85, 0.05, 48, 4).scale(1, 0.5, 1).move(c[0], 0.0, c[2]))
    for L, w, a, col in ((3.0, 0.20, 62, "#241c44"), (4.0, 0.13, 178, "#241c44"), (4.3, 0.05, 300, HOT)):
        with k.here(c[0], c[2], a, 0.0):
            P = [(-w, 0.030, -0.7), (w, 0.030, -0.7), (w * 1.5, 0.030, L * 0.72), (0, 0.030, L), (-w * 1.5, 0.030, L * 0.72)]; face(k, "glow", P, [(0, 1, 2), (0, 2, 4), (4, 2, 3)], (0, 1, 0), col, 1.0)
    k.T("brass", mf.cylinder(0.34, 0.035, 16).move(c[0], 0.0, c[2]))
    cogwheel(k, (c[0], 7.05, c[2]), (0, -1, 0), 1.9, 22, 0.20, BRASS); cogwheel(k, (c[0] - 2.9, 6.05, c[2] + 0.6), (0.35, -1, 0), 1.25, 16, 0.18, "#ff9a5a"); cogwheel(k, (c[0] + 2.9, 6.05, c[2] - 0.6), (-0.35, -1, 0), 1.25, 16, 0.18, "#c9b0ff"); cogwheel(k, (c[0] + 0.4, 6.0, c[2] - 3.0), (0, -1, 0.35), 1.05, 14, 0.18, BRASS); cogwheel(k, (c[0] - 0.4, 6.0, c[2] + 3.0), (0, -1, -0.35), 1.05, 14, 0.18, BRASS)
    for x, y, z, n, r, col in ((55.5, 2.35, 69.52, (0, 0, 1), 1.75, BRASS), (55.5, 2.35, 79.48, (0, 0, -1), 1.75, BRASS), (58.35, 3.2, 69.52, (0, 0, 1), 0.7, "#ff9a5a"), (52.6, 3.2, 69.52, (0, 0, 1), 0.7, "#c9b0ff"), (58.35, 3.2, 79.48, (0, 0, -1), 0.7, "#c9b0ff"), (52.6, 3.2, 79.48, (0, 0, -1), 0.7, "#ff9a5a")):
        cogwheel(k, (x, y, z), n, r, 20 if r > 1 else 12, 0.20, col)
    k.lamp((c[0], 5.2, c[2]), "#ffe0a0", 26.0, 11.0); k.halo((c[0], 6.7, c[2]), 1.8, "#ffe0a0", 0.35, (0, 1, 0)); k.glow(octa((c[0], 6.7, c[2]), 0.30, 0.42), "#fff0c0", 1.3); k.lamp((c[0] - 3.4, 2.2, c[2] - 3.2), UV, 6.0, 7.0); k.lamp((c[0] + 3.4, 2.2, c[2] + 3.2), UV, 6.0, 7.0)
    for x in (32.6, 48.4, 62.2):
        k.lamp((x, 3.2, 74.5), WARM if x < 60 else ICE, 6.0, 7.0)
    for x in (32.0, 49.8, 61.2):                                             # ribs of the gable
        P = [(x, 0, 72.05), (x, 3.3, 72.05), (x, 4.8, 73.2), (x, 5.62, 74.5), (x, 4.8, 75.8), (x, 3.3, 76.95), (x, 0, 76.95)]; [k.T("brass", mf.beam(a, b, 0.20, 0.10)) for a, b in zip(P[:-1], P[1:])]
    k.paint("g_eyes", (62.0, 2.3, 72.02), (0, 0, 1), 0.8); k.paint("g_arrow", (62.0, 2.3, 76.98), (0, 0, -1), 0.7); k.paint("c_scuff", (34.0, 0, 73.4), (0, 1, 0), 0.7, 10)


def fader(k, p, n, h, c, at_=0.5, w=1.5):
    """A fader as big as a door: slot, scale, cap. p: middle of its lower end on the wall."""
    M = frame(np.asarray(p, float), n); old = k.M; k.M = M if old is None else old @ M
    k.T("black", mf.box(0.30, h, 0.05)); [k.T("white", mf.box(0.50 if i % 4 == 0 else 0.28, 0.06, 0.03).move(0.55 if i % 4 == 0 else 0.44, h * i / 12.0, 0)) for i in range(13)]; y = h * at_; k.inked(mf.box(w, 0.86, 0.60).move(0, y - 0.43, 0.05), rgb(PAPER)); k.inked(mf.box(w * 0.98, 0.16, 0.05).move(0, y - 0.08, 0.63), rgb(c)); [k.inked(mf.box(w * 0.9, 0.05, 0.03).move(0, y + e, 0.64), rgb("#a9a2c2")) for e in (-0.30, 0.25)]; k.glow(mf.box(0.12, y * 0.92, 0.02).move(0, 0.05, 0.055), c, 1.15); k.M = old


def knob(k, p, n, r, c, a=40.0):
    """A knob as big as a table, with a ring of light."""
    M = frame(np.asarray(p, float), n); old = k.M; k.M = M if old is None else old @ M
    k.inked(mf.cylinder(r, 0.34, 20).rotate(x=90), rgb("#3a3260")); k.inked(mf.cylinder(r * 0.80, 0.62, 18).rotate(x=90), rgb(PAPER)); b = math.radians(a); u = np.array([math.sin(b), math.cos(b), 0]); k.inked(mf.box(r * 0.16, r * 0.62, 0.06).move(0, r * 0.10, 0.62).rotate(z=-a), rgb(c)); t = np.radians(np.arange(-130, 131, 26)); [k.glow(mf.box(0.09, 0.22, 0.03).move(0, r * 1.14, 0.02).rotate(z=-math.degrees(q)), c if math.degrees(q) <= a else "#4a4080", 1.2) for q in t]; k.M = old; del u


LANES = ((66.6, HOT), (70.5, "#ffb03a"), (74.5, ACID), (78.5, CYAN), (82.4, "#a06aff"))


def r10(k, key):
    """MIXING DESK: everything here is made for a hand, and you are as big as its fingernail."""
    doors(k, key, ACID); tool(k, key, "poster_micdrop", WARM, 7.0, 1.4)
    for (z, c) in LANES:                                                     # five channels run toward you; THE LEVELS rise from their lids
        face(k, "glow", [(66.4, 0.010, z - 0.30), (81.6, 0.010, z - 0.30), (81.6, 0.010, z + 0.30), (66.4, 0.010, z + 0.30)], [(0, 1, 2), (0, 2, 3)], (0, 1, 0), "#0d0a1c"); [strip(k, (66.4, 0, z + s * 0.36), (81.6, 0, z + s * 0.36), c, 0.05) for s in (-1, 1)]
        for i in range(16):
            x = 66.9 + 0.95 * i; L = 0.75 if i % 4 == 0 else 0.38
            if abs(x - 77.5) > 0.8:
                [strip(k, (x, 0, z + s * 0.52), (x, 0, z + s * (0.52 + L)), "#e8e4ff", 0.05, energy=0.8) for s in (-1, 1)]
        k.quad("trim", (77.5, 0.0, z), (0, 1, 0), 1.3, 1.3, (0, 0, 1), fuv(k), rgb(PAPER), off=0.022); [strip(k, a, b, c, 0.10, lift=0.030) for a, b in (((76.85, 0, z - 0.65), (78.15, 0, z - 0.65)), ((78.15, 0, z - 0.65), (78.15, 0, z + 0.65)), ((78.15, 0, z + 0.65), (76.85, 0, z + 0.65)), ((76.85, 0, z + 0.65), (76.85, 0, z - 0.65)))]; strip(k, (77.5, 0, z - 0.6), (77.5, 0, z + 0.6), c, 0.16, lift=0.028)
        k.lamp((71.0, 1.6, z), c, 3.4, 6.5)
    # the raised desk
    k.mass(82.5, 0, 70.5, 87.5, 1.2, 78.5, ("panel", "#6a5ab8"), ("panel", "#b8b0e8"), name="metal platform"); k.slope((85, 0.0, 67.9), (85, 1.2, 70.5), 3.2, ("slats", "#a098e0"), ("panel", "#6a5ab8")); k.slope((85, 0.0, 81.1), (85, 1.2, 78.5), 3.2, ("slats", "#a098e0"), ("panel", "#6a5ab8"))
    for s, z in ((-1, 70.5), (1, 78.5)):
        [k.rail((x0, 1.2, z), (x1, 1.2, z), 1.0, "steel") for x0, x1 in ((86.7, 87.45),)]; strip(k, (83.4, 1.2, z - s * 0.10), (86.6, 1.2, z - s * 0.10), ACID, 0.08)
    # the console: a wall of sliders toward you, buttons toward the one who stands there
    P = [(82.42, 0.0), (82.42, 2.02), (82.62, 2.30), (83.38, 2.02), (83.38, 1.2)]
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
        a, b = np.array([x0, y0, 70.5]), np.array([x1, y1, 70.5]); d = b - a; n = unit(np.array([-d[1], d[0], 0])); n = n if n @ (np.array([(x0 + x1) / 2 - 82.95, (y0 + y1) / 2 - 1.3, 0])) > 0 else -n; m = 8
        for j in range(m):
            q0, q1 = a + [0, 0, j], a + [0, 0, j + 1]; L = float(np.linalg.norm(d)); k.quad("trim", (q0 + q1 + 2 * (d / 2)) / 2, n, 1.0, L, tuple(d / L), fuv(k), rgb("#4a3f86" if j % 2 else "#54489a"))
    for j in range(4):
        k.card("strip", (82.42, 1.02, 71.5 + 2 * j), (-1, 0, 0), 1.96, 1.90, off=0.02); [k.T("steel", mf.box(0.18, 2.3, 0.10).move(82.42, 0, 70.5 + 2 * i)) for i in range(5)] if j == 0 else None
        k.card("vu:%d" % (j % 3), (82.99, 2.17, 71.5 + 2 * j), (0.34, 0.94, 0), 1.2, 0.55, (-1, 0.3, 0), off=0.03)
    for i in range(12):
        z = 70.9 + 0.66 * i; k.inked(mf.box(0.16, 0.20, 0.26).move(83.30, 1.88 + 0.07 * (i % 3), z), rgb((HOT, ACID, CYAN, WARM)[i % 4]))
    k.block((82.92, 1.15, 74.5), (1.0, 2.3, 8.0), "metal console"); [k.mass(82.42, 1.2, z - 0.05, 83.40, 2.02, z + 0.05, ("panel", "#8a80d0"), solid=False) for z in (70.52, 78.48)]
    # flight cases
    for q in DATA["solids"]:
        if q["room"] == "10" and "flight" in q["what"]:
            x0, _, z0, x1, h, z1 = q["box"]; k.tourcase(2.0, 1.02, 1.0, int(x0 + z0) % 2, (x0 + x1) / 2, 0, (z0 + z1) / 2, 90)
    # shutters
    for i, (x, z, yaw) in enumerate(GATES):
        wx, wz = {270: (95.5, z), 0: (x, 61.5), 180: (x, 87.5)}[yaw]
        with k.here(wx, wz, yaw):
            [k.T("white", mf.box(0.30, 3.5, 0.24).move(s * 1.75, 0, 0.08)) for s in (-1, 1)]; k.T("white", mf.box(3.8, 0.34, 0.26).move(0, 3.2, 0.08)); [k.glow(mf.box(0.10, 2.8, 0.04).move(s * 1.75, 0.2, 0.21), HOT, 1.2) for s in (-1, 1)]; k.halo((0, 3.4, 0.4), 1.9, HOT, 0.26); k.lamp((0, 3.0, 1.2), HOT, 6.0, 7.0); [k.glow(octa((s * 1.2, 3.38, 0.26), 0.12), "#ff5a4a", 1.4) for s in (-1, 1)]
    # the wall at the end: columns of light and two needles that are afraid of the red
    for i in range(17):
        z = 67.3 + 0.9 * i; top = int(round(3 + 5.5 * abs(math.sin(i * 1.35)) + 1.5 * math.cos(i * 0.7)))
        for j in range(10):
            on = j < top; c = ACID if j < 5 else "#ffd03a" if j < 8 else "#ff4a4a"; k.quad("glow", (95.47, 0.45 + 0.34 * j, z), (-1, 0, 0), 0.70, 0.25, (0, 1, 0), None, rgb(c) * (1.15 if on else 0.16) + (0 if on else 0.05))
    for z in (69.35, 79.65):
        with k.here(95.38, z, 270, 6.75):
            k.T("white", mf.box(7.7, 4.2, 0.16).move(0, -2.1, -0.10)); k.card("vu:%d" % (1 if z > 74 else 0), (0, 0, 0.08), (0, 0, 1), 7.2, 3.7); k.glass((0, 0, 0.14), (0, 0, 1), 7.2, 3.7, rgb("#fff0c0"), 0.08); [k.inked(mf.cylinder(0.16, 0.10, 9).rotate(x=90).move(e * 3.70, f, 0.03), rgb(BLACK)) for e in (-1, 1) for f in (-1.92, 1.92)]
        k.lamp((92.6, 6.2, z), "#ffc870", 60.0, 16.0); k.halo((94.9, 6.8, z), 4.4, "#ffc870", 0.24, (-1, 0, 0))
    with k.here(95.42, 74.5, 270, 6.9):
        k.round_card("logo", (0, 0, 0.05), (0, 0, 1), 1.10, 28, up=(0, -1, 0)); k.neon([(1.25 * math.sin(a), 1.25 * math.cos(a), 0) for a in np.arange(20) * math.pi / 10], ACID, 8.0, 9.0, closed=True, r=0.05)
    # cables as thick as a leg, plugged in behind the faders; a cup stood here
    for s, w in ((1, 87.44), (-1, 61.56)):
        for i, (x0, x1, c, y) in enumerate(((68.4, 73.6, HOT, 5.2), (69.8, 72.2, ACID, 4.6)) + (((92.0, 94.4, CYAN, 4.7),) if s > 0 else ())):
            z = w - s * 0.42; k.cable((x0, y, z), (x1, y, z), 1.5 - 0.5 * i, 0.13, c, 9)
            for x in (x0, x1):
                k.T("steel", mf.cylinder(0.42, 0.10, 12).rotate(x=90).move(x, y, w - (0.10 if s > 0 else 0.0))); k.inked(mf.cylinder(0.24, 0.44, 10).rotate(x=90).move(x, y, w - (0.52 if s > 0 else -0.08)), rgb(BLACK)); k.inked(mf.cylinder(0.26, 0.10, 10).rotate(x=90).move(x, y, w - (0.30 if s > 0 else -0.20)), rgb(c))
    for x, z, r in ((90.6, 81.8, 2.3), (70.9, 66.0, 1.9)):
        ring_glow(k, x, z, r, "#8a5a4a", 0.20, 0.014, 36, 0.62, 20, 330); ring_glow(k, x + 0.12, z - 0.08, r - 0.22, "#a87868", 0.05, 0.014, 30, 0.7, 60, 290)
    # the pick lies on a fader behind the desk
    k.inked(mf.box(0.46, 1.10, 0.60).move(94.88, 0, 74.5), rgb("#8f88a8")); k.inked(mf.box(0.52, 0.16, 0.66).move(94.88, 1.08, 74.5), rgb(PAPER)); k.inked(mf.box(0.54, 0.05, 0.14).move(94.88, 1.21, 74.5), rgb(HOT)); k.block((94.88, 0.62, 74.5), (0.52, 1.24, 0.66), "metal fader")
    # side walls: sliders and knobs as big as doors
    for i, (x, a) in enumerate(((75.8, 0.62), (78.4, 0.30), (81.0, 0.78), (88.0, 0.45), (90.6, 0.70))):
        c = (HOT, "#ffb03a", ACID, CYAN, "#a06aff")[i]; fader(k, (x, 0.5, 87.46), (0, 0, -1), 5.2, c, a, 1.6)
        if i in (3, 4):
            continue
    for i, (x, y, r, a) in enumerate(((84.4, 4.4, 1.15, 40), (84.4, 1.5, 0.75, -70), (75.6, 5.0, 0.95, -30), (82.6, 5.0, 0.95, 80), (92.6, 5.0, 0.75, 20), (90.4, 5.0, 0.75, -60))):
        c = (ACID, HOT, CYAN, "#ffb03a", HOT, "#a06aff")[i]; knob(k, (x, y, 87.46 if i < 2 else 61.54), (0, 0, -1 if i < 2 else 1), r, c, a)
    with k.here(86.4, 61.5, 0, 0.9):                                         # a window into the next court
        k.card("twins", (0, 1.05, -0.37), (0, 0, 1), 4.36, 2.06); k.glass((0, 1.05, -0.04), (0, 0, 1), 4.4, 2.1, rgb("#d8e8ff"), 0.10); [k.T("white", mf.box(0.16, 2.4, 0.18).move(e * 2.26, -0.15, 0.02)) for e in (-1, 1)]; [k.T("white", mf.box(4.7, 0.16, 0.20).move(0, v, 0.02)) for v in (-0.16, 2.10)]; k.lamp((-1.1, 1.0, 1.1), "#4a7aff", 7.0, 6.0); k.lamp((1.1, 1.0, 1.1), "#ff4a5a", 7.0, 6.0); k.halo((-1.1, 1.0, 0.3), 1.6, "#4a7aff", 0.20); k.halo((1.1, 1.0, 0.3), 1.6, "#ff4a5a", 0.20)
    # overhead: the control room, the right size, the wrong way up
    with down(k, 73.6, 74.5, 0, 10.0):
        k.quad("carpet", (0, 0.012, 0), (0, 1, 0), 9.6, 11.0, (0, 0, 1), None, rgb("#ff7aa8")); k.quad("carpet", (0, 0.02, 0), (0, 1, 0), 8.6, 10.0, (0, 0, 1), None, rgb("#ffc27a"))
        for i in range(-2, 3):
            with k.here(-1.6, i * 1.5, 90):
                k.T("white", mf.box(1.46, 0.10, 1.0).move(0, 0.80, 0)); k.T("black", mf.box(1.36, 0.80, 0.8)); k.card("strip", (0, 0.905, 0), (0, 1, 0), 1.4, 0.94, (0, 0, -1)); k.T("black", mf.box(1.2, 0.72, 0.08).move(0, 1.0, -0.42)); k.card("mon:%d" % ((i + 2) % 4), (0, 1.36, -0.37), (0, 0, 1), 1.1, 0.64)
        [ochair(k, -0.2, z, 270, c) for z, c in ((-1.6, "#7a4dff"), (0, HOT), (1.6, "#7a4dff"))]
        with k.here(2.8, 0, 270):
            k.sofa(3.6, (0.28, 0.20, 0.72), solid=False)
        for z in (-4.0, 4.0):
            k.T("black", mf.box(1.0, 1.9, 1.0).move(-1.9, 0, z)); [k.inked(mf.cylinder(r, 0.05, 14).rotate(z=90).move(-1.36, y, z), rgb(c)) for r, y, c in ((0.36, 0.55, HOT), (0.24, 1.35, ACID))]
        [floorlamp(k, x, z, 1.7, WARM, 16.0, 11.0) for x, z in ((3.6, -4.2), (3.6, 4.2), (1.2, -3.6), (1.2, 3.6))]; plant(k, -4.0, -4.6, 2.0, 31); plant(k, -4.0, 4.6, 2.0, 32); cooler(k, 4.2, 2.9, 270)
    with down(k, 86, 74.5, 0, 10.0):
        [desk(k, x, z, yaw, i, seat=("#7a4dff", "#ffcf7a", HOT)[i % 3]) for i, (x, z, yaw) in enumerate(((-3.0, -4.4, 0), (0.4, -5.0, 0), (3.6, -4.2, 30), (-2.4, 4.8, 180), (1.4, 5.0, 180), (4.4, 3.4, 220)))]; plant(k, 6.0, 0, 2.2, 33); floorlamp(k, 2.4, 0.4, 1.7, WARM, 16.0, 11.0); floorlamp(k, -1.8, -1.0, 1.7, WARM, 16.0, 11.0)
    for x, z in ((67.6, 71.6), (67.6, 80.4), (74.2, 64.2), (74.2, 85.0), (80.2, 72.5), (80.2, 76.5), (89.6, 72.0), (89.6, 77.0), (92.8, 66.6), (92.8, 82.4)):
        troffer(k, x, z, 1.8, 0.6, "#e8ecff", 11.0, 13.0, lamp=1.2)
    k.lamp((70, 6.5, 66), ICE, 26.0, 17.0); k.lamp((70, 6.5, 83), ICE, 26.0, 17.0); k.lamp((85.5, 6.5, 74.5), WHITE, 26.0, 16.0)
    torn(k, (65.5, 3.1, 63.55), (0.707, 0, 0.707), 1.8, 4, light=HOT); torn(k, (80.6, 7.69, 86.2), (0, -0.7071, -0.7071), 1.8, 5, light=ACID); k.paint("g_crown", (65.55, 2.5, 85.5), (0.707, 0, -0.707), 2.4); k.paint("g_wave", (79.5, 3.6, 61.52), (0, 0, 1), 1.0); k.paint("c_scuff", (70, 0, 72.4), (0, 1, 0), 1.0, 12); k.paint("splat:3", (90.4, 0, 84.0), (0, 1, 0), 1.0)


def r11(k, key):
    """LEGAL: blue says stop, red says no more."""
    doors(k, key, WHITE); C = 79.5
    for s, c, d in ((-1, "#3a6aff", "#8ab0ff"), (1, "#ff3a4a", "#ff9a8a")):
        for z in (47.0, 51.6, 56.4):
            troffer(k, C + s * 5.4, z, 1.2, 1.2, d, 0, frame_="brass"); k.lamp((C + s * 5.4, 1.6, z), c, 12.0, 9.5)
        k.lamp((C + s * 3.0, 4.2, 52), c, 16.0, 11.0); mark_ = at(k, key, "cease" if s < 0 else "desist"); f = np.array([math.sin(math.radians(mark_[3])), math.cos(math.radians(mark_[3]))]); px, pz = mark_[0] - f[0] * 1.35, mark_[2] - f[1] * 1.35
        with k.here(px, pz, mark_[3]):                                       # their plinths stand behind them
            k.inked(mf.box(1.3, 0.16, 1.3), rgb("#d8d0f0")); k.inked(mf.box(1.0, 0.50, 1.0).move(0, 0.16, 0), rgb("#b8b0e0")); k.glow(mf.box(0.8, 0.05, 0.03).move(0, 0.40, 0.51), c, 1.3); k.block((0, 0.33, 0), (1.3, 0.66, 1.3), "stone plinth"); k.light_beam((0, 5.4, 0), (0, 0.7, 0), 0.2, 0.8, d, 0.25)
        with k.here(C + s * 4.9, 55.6):                                      # a pillar of law books
            y = 0.0; g = np.random.default_rng(3 + s); i = 0
            while y < 5.96:
                t = min(float(g.uniform(0.16, 0.34)), 5.98 - y); w = float(g.uniform(0.94, 1.10)); a = float(g.uniform(-7, 7)); k.inked(mf.box(w, t - 0.012, w).rotate(y=a).move(0, y, 0), rgb(("#2a3f9a", "#5a7af0", PAPER, "#1c2458", "#8ab0ff") [i % 5] if s < 0 else ("#9a1c34", "#f05a5a", PAPER, "#581c30", "#ffb09a")[i % 5])); k.inked(mf.box(w * 0.96, (t - 0.012) * 0.62, 0.02).rotate(y=a).move(0, y + t * 0.18, w / 2 + 0.0), rgb(PAPER)) if False else None; y += t; i += 1
            k.block((0, 3.0, 0), (1.1, 6.0, 1.1), "wood books")
    strip(k, (C, 0, 44.6), (C, 0, 60.6), "#ffffff", 0.10)                    # the line between them
    # what weighs here: scales that hang the wrong way up
    with down(k, C, 51.6):
        k.T("brass", mf.lathe([(0.7, 0.0), (0.6, 0.14), (0.12, 0.30), (0.09, 2.3), (0.0, 2.5)], 12)); k.T("brass", mf.beam((-2.7, 2.42, 0), (2.7, 2.10, 0), 0.14, 0.12)); k.glow(octa((0, 2.6, 0), 0.16), "#fff0c0", 1.3)
        for s, c in ((-1, "#ff5a5a"), (1, "#5a8aff")):
            q = np.array([s * 2.7, 2.26 - s * 0.16, 0]); [k.T("brass", rod(q, q + [0.62 * math.cos(a), -1.15, 0.62 * math.sin(a)], 0.018)) for a in np.arange(3) * 2.094]; k.T("brass", mf.lathe([(0.0, -0.12), (0.45, -0.07), (0.72, 0.05), (0.70, 0.08), (0.42, 0.0), (0.0, -0.04)], 14).move(*(q + [0, -1.15, 0]))); k.inked(mf.box(0.62, 0.3, 0.44).move(q[0], q[1] - 1.15, 0), rgb(c))
        k.quad("carpet", (0, 0.012, 0), (0, 1, 0), 4.0, 12.0, (0, 0, 1), None, rgb("#b87aff"))
        for s in (-1, 1):                                                    # benches of the jury
            for z in (-4.4, -2.2, 2.2, 4.4):
                with k.here(s * 4.3, z, -90 * s):
                    k.T("wood", mf.box(1.9, 0.08, 0.5).move(0, 0.42, 0)); k.T("wood", mf.box(1.9, 0.62, 0.07).move(0, 0.46, -0.24)); [k.T("wood", mf.box(0.08, 0.42, 0.46).move(e, 0, 0)) for e in (-0.85, 0.85)]
        k.T("wood", mf.box(3.4, 1.15, 0.9).move(0, 0, 6.2)); k.T("wood", mf.box(3.7, 0.10, 1.1).move(0, 1.15, 6.2)); k.inked(mf.cylinder(0.12, 0.34, 8).rotate(z=90).move(0.7, 1.40, 6.1), rgb("#c98a4a")); k.T("wood", rod((0.52, 1.4, 6.1), (0.2, 1.28, 5.7), 0.03)); floorlamp(k, -2.3, 6.4, 1.6, WARM, 7.0, 7.0); floorlamp(k, 2.3, -6.0, 1.6, WARM, 7.0, 7.0)
    for (x, z, n) in ((72.5, 60.98, (0, 0, -1)), (86.5, 60.98, (0, 0, -1))):
        pass
    for x in (73.4, 76.4, 82.6, 85.6):                                       # half columns between the shelves
        k.T("wood", mf.box(0.34, 4.9, 0.20).move(x, 0, 60.90)); k.T("brass", mf.box(0.46, 0.20, 0.30).move(x, 4.6, 60.86))
    for z in (46.0, 49.2, 52.4, 55.6, 58.6):
        [k.T("wood", mf.box(0.20, 4.9, 0.34).move(C + s * 8.9, 0, z)) for s in (-1, 1)]; [k.T("brass", mf.box(0.30, 0.20, 0.46).move(C + s * 8.86, 4.6, z)) for s in (-1, 1)]
    for x in (74.0, 77.6, 80.9):
        k.T("wood", mf.box(0.34, 4.9, 0.20).move(x, 0, 43.10))
    k.poster("hush", (79.3, 2.6, 43.015), (0, 0, 1), 2.0, 2.0, 180, "brass"); k.lamp((79.3, 3.6, 44.4), WARM, 5.0, 5.0); k.lamp((C, 2.4, 59.6), WHITE, 6.0, 7.0); k.lamp((83.5, 2.2, 44.6), WHITE, 5.0, 6.0); torn(k, (76.4, 3.4, 60.80), (0, 0, -1), 1.2, 6, light=ACID) if False else None
    k.paint("g_hand", (70.52, 2.0, 57.1), (1, 0, 0), 1.3); k.paint("g_shout", (88.48, 2.2, 47.6), (-1, 0, 0), 1.7); [k.paint("c_paper", (x, 0, z), (0, 1, 0), 0.4, a) for x, z, a in ((77.0, 53.5, 20), (82.6, 50.0, 100), (78.2, 48.4, 200), (85.8, 57.6, 45), (74.0, 51.0, 300))]


def r12(k, key):
    """THE MUTE."""
    doors(k, key, "#c8c0ff"); X = 83.5
    for i in range(1, 8):                                                    # lamp places; the story lights them one by one
        x, y, z, _ = at(k, key, "lamp%d" % i); k.T("steel", mf.torus(0.42, 0.06, 16, 5).move(x, 3.90, z)); k.glow(mf.disc(0.36, 14).flip().move(x, 3.88, z), "#d8d0ff", 0.55); k.lamp((x, 3.4, z), "#d0c8ff", 5.0, 5.5); ring_glow(k, x, z, 0.62, "#8a80d8", 0.05, 0.02, 20, 0.7)
    for z in np.arange(14.5, 42.0, 4.0):                                     # straps
        P = [(X - 1.97, 0.35, z), (X - 1.97, 2.86, z), (X - 1.70, 3.44, z), (X - 1.2, 3.83, z), (X - 0.6, 3.97, z), (X + 0.6, 3.97, z), (X + 1.2, 3.83, z), (X + 1.70, 3.44, z), (X + 1.97, 2.86, z), (X + 1.97, 0.35, z)]; [k.T("leather", mf.beam(a, b, 0.16, 0.035), (0.75, 0.7, 1.3)) for a, b in zip(P[:-1], P[1:])]; [k.T("brass", mf.box(0.05, 0.24, 0.22).move(X + s * 1.94, 1.35, z)) for s in (-1, 1)]
    for i in range(1, 6):                                                    # where a ghostwriter waits the padding has a seam
        x, _, z, yaw = at(k, key, "ghost%d" % i); s = -1 if x < X else 1; w = X + s * 1.985; P = [(w, 0.34, z - 0.50), (w, 1.7, z - 0.52)] + [(w, 1.7 + 0.86 * math.sin(t), z - 0.52 * math.cos(t)) for t in np.linspace(0.3, math.pi - 0.3, 7)] + [(w, 1.7, z + 0.52), (w, 0.34, z + 0.50)]; [k.P(mf.beam(a, b, 0.05, 0.03), "#5a4aa8") for a, b in zip(P[:-1], P[1:])]; [k.P(mf.box(0.03, 0.03, 0.16).move(w, y, z + e * 0.51), "#8a7ad8") for y in np.arange(0.5, 1.75, 0.2) for e in (-1, 1)]; [k.paint("c_paper", (w - s * 0.0, y, z + e), (-s, 0, 0), 0.30, a) for y, e, a in ((1.1, -0.9, 12), (1.6, 0.95, -20))]
    torn(k, (X - 1.98, 1.7, 36.2), (1, 0, 0), 1.1, 1, "#fff0c0", ACID); torn(k, (X + 1.98, 1.5, 31.4), (-1, 0, 0), 1.3, 2, "#fff0c0", HOT); torn(k, (X - 1.98, 2.0, 26.0), (1, 0, 0), 1.2, 3, "#fff0c0", CYAN); torn(k, (X + 1.98, 1.4, 23.6), (-1, 0, 0), 1.1, 4, "#fff0c0", ACID); torn(k, (X - 1.98, 1.6, 20.0), (1, 0, 0), 1.4, 5, "#fff0c0", HOT)
    k.paint("g_ear", (X - 1.98, 1.7, 39.2), (1, 0, 0), 0.9); k.paint("g_shout", (X + 1.98, 1.75, 38.0), (-1, 0, 0), 1.5); k.paint("g_note", (X + 1.98, 1.8, 25.8), (-1, 0, 0), 0.8); k.paint("g_wave", (X - 1.98, 1.6, 29.6), (1, 0, 0), 0.7); k.paint("g_arrow", (X + 1.98, 1.6, 16.6), (-1, 0, 0), 0.6); k.paint("g_eyes", (X - 1.98, 1.8, 14.8), (1, 0, 0), 0.5); k.lamp((X, 2.0, 40.8), WARM, 4.0, 5.5); k.lamp((X, 2.0, 13.8), HOT, 3.0, 5.0)


def r13(k, key):
    """ANECHOIC ROOM: teeth of foam all round, a perfect circle, one light."""
    doors(k, key, "#e8e0ff"); C = np.array([83.5, 0.0, -4.0]); r = k.rooms[key]; Q, col, cap, ccol = [], [], [], []
    for e in range(len(r.poly)):
        a, d, L, n = r.edge(e); m = 3; w = L / m; ops = [(o["u"] - o["w"] / 2 - 0.12, o["u"] + o["w"] / 2 + 0.12, o["h"] + 0.25) for o in r.openings if o["edge"] == e]; rows = 7; h = 9.55 / rows
        for i in range(m):
            for j in range(rows):
                u0, u1, y0, y1 = i * w + 0.02, (i + 1) * w - 0.02, 0.04 + j * h, 0.04 + (j + 1) * h - 0.03
                if any(u1 > lo and u0 < hi and y0 < top for lo, hi, top in ops):
                    continue
                D = 0.66; P = lambda u, y, t: (a[0] + d[0] * u + n[0] * t, y, a[1] + d[1] * u + n[1] * t); k_ = (0.86, 1.0, 0.92, 1.08)[(i * 2 + j * 3 + e) % 4]; base = rgb("#8f84ac") * k_                                                              # noqa: E731,B023
                if (i + j + e) % 2:                                          # ridge upright
                    c = (u0 + u1) / 2; Q += [[P(u0, y0, 0), P(c, y0, D), P(c, y1, D), P(u0, y1, 0)], [P(c, y0, D), P(u1, y0, 0), P(u1, y1, 0), P(c, y1, D)]]; cap += [[P(u0, y0, 0), P(u1, y0, 0), P(c, y0, D)], [P(u0, y1, 0), P(c, y1, D), P(u1, y1, 0)]]
                else:
                    c = (y0 + y1) / 2; Q += [[P(u0, y0, 0), P(u1, y0, 0), P(u1, c, D), P(u0, c, D)], [P(u0, c, D), P(u1, c, D), P(u1, y1, 0), P(u0, y1, 0)]]; cap += [[P(u0, y0, 0), P(u0, c, D), P(u0, y1, 0)], [P(u1, y0, 0), P(u1, y1, 0), P(u1, c, D)]]
                col += [base, base]; ccol += [base * 0.8] * 2
        yaw = math.degrees(math.atan2(n[0], n[1])); free = [(0.0, L)]
        for lo, hi, top in ops:
            free = [q for f0, f1 in free for q in ((f0, min(f1, lo)), (max(f0, hi), f1)) if q[1] - q[0] > 0.05]
        for f0, f1 in free:                                                  # you cannot walk into the teeth
            c = a + d * (f0 + f1) / 2 + n * 0.29
            with k.here(c[0], c[1], yaw):
                k.block((0, 1.5, 0), (f1 - f0, 3.0, 0.58), "cloth foam")
    wedge(k, np.array(Q), np.array(col), np.array(cap), np.array(ccol), C)
    # one light, exactly in the middle
    k.T("steel", mf.torus(2.1, 0.16, 32, 6).move(C[0], 11.78, C[2])); k.glow(mf.disc(2.0, 30).flip().move(C[0], 11.80, C[2]), "#fff8e8", 1.3); k.light_beam((C[0], 11.7, C[2]), (C[0], 0.1, C[2]), 1.9, 5.2, "#fff0d8", 0.30); k.light_beam((C[0], 11.7, C[2]), (C[0], 0.1, C[2]), 1.0, 2.6, "#fff0d8", 0.18); k.lamp((C[0], 11.0, C[2]), "#ffe6c0", 320.0, 26.0, tuple(C), 40); [k.lamp(tuple(C + [7.4 * math.sin(a), 11.0, 7.4 * math.cos(a)]), "#ffcf96", 44.0, 20.0, tuple(C + [15.6 * math.sin(a), 4.0, 15.6 * math.cos(a)]), 46) for a in np.arange(12) * math.pi / 6 + 0.13]; k.halo((C[0], 11.4, C[2]), 4.4, "#fff0d8", 0.40, (0, 1, 0))
    for i in range(12):                                                      # the roof is a flower of twelve leaves: seams, hinges
        a = math.radians(30 * i + 15); u = np.array([math.sin(a), 0, math.cos(a)]); k.T("steel", mf.beam(tuple(C + u * 2.2 + [0, 11.86, 0]), tuple(C + u * 13.2 + [0, 11.86, 0]), 0.24, 0.16)); q = C + u * 13.3 + [0, 11.62, 0]; k.T("brass", mf.box(0.9, 0.4, 0.5).rotate(y=math.degrees(a)).move(*q)); s = np.array([u[2], 0, -u[0]]) * 0.20
        for e in (-1, 1):
            strip(k, tuple(C + u * 2.4 + s * e + [0, 11.93, 0]), tuple(C + u * 13.0 + s * e + [0, 11.93, 0]), UV, 0.07, (0, -1, 0))
    # the circle
    k.T("white", mf.lathe([(4.96, 0.010), (4.2, 0.012), (3.4, 0.012), (2.6, 0.012), (1.8, 0.012), (0.9, 0.012), (0.0, 0.012)], 48, cap_ends=False).move(C[0], 0.0, C[2])); ring_glow(k, C[0], C[2], 3.4, "#c8bfe8", 0.04, 0.016, 56, 0.9); ring_glow(k, C[0], C[2], 1.8, "#c8bfe8", 0.04, 0.016, 40, 0.9)
    for q, c, w in ((5.0, "#ffffff", 0.14), (5.35, UV, 0.05), (11.0, ACID, 0.10), (14.9, UV, 0.10)):
        ring_glow(k, C[0], C[2], q, c, w, 0.02, 64)
    for i in range(24):
        a = math.radians(15 * i); u = np.array([math.sin(a), 0, math.cos(a)]); strip(k, tuple(C + u * (10.4 if i % 2 else 9.6)), tuple(C + u * 10.9), ACID, 0.07)
    for i in range(1, 5):
        x, _, z, yaw = at(k, key, "cover%d" % i)
        with k.here(x, z, 0 if abs(x - C[0]) < 1 else 90):                   # foam blocks
            k.mass(-0.8, 0, -0.4, 0.8, 1.2, 0.4, ("foam", "#ff8ac8"), ("foam", "#ffb0d8"), name="cloth foam"); k.lamp((0, 2.4, 0), "#ff9ad0", 3.0, 4.5)
        x, _, z, yaw = at(k, key, "amp%d" % i); ring_glow(k, x, z, 1.35, (HOT, "#ffb03a", CYAN, ACID)[i - 1], 0.12, 0.025, 24); f = unit(np.array([C[0] - x, 0, C[2] - z])); k.lamp((x + f[0] * 0.8, 3.4, z + f[2] * 0.8), (HOT, "#ffb03a", CYAN, ACID)[i - 1], 9.0, 7.0); p = np.array([x, 0, z]) + f * 1.3; strip(k, tuple(p), tuple(C + (p - C) * 0.55), (HOT, "#ffb03a", CYAN, ACID)[i - 1], 0.08)
    for a in (90, 180, 270):                                                 # hatches
        t = math.radians(a); p = C + 16.0 * np.array([math.sin(t), 0, math.cos(t)])
        with k.here(p[0], p[2], (a + 180) % 360):
            k.glow(mf.box(1.2, 0.06, 0.05).move(0, 2.86, 0.62), HOT, 1.3); k.halo((0, 2.2, 0.5), 1.5, HOT, 0.25); k.lamp((0, 2.2, 1.6), HOT, 7.0, 6.0); [k.T("steel", mf.box(0.16, 2.9, 0.62).move(e * 1.42, 0, 0.30)) for e in (-1, 1)]; k.T("steel", mf.box(3.0, 0.16, 0.62).move(0, 2.86, 0.30))
    torn(k, (C[0] + 0.0 + 15.0 * math.sin(2.2), 3.4, C[2] + 15.0 * math.cos(2.2)), (-math.sin(2.2), 0, -math.cos(2.2)), 1.7, 7, light=HOT) if False else None; k.lamp((C[0], 2.0, C[2] + 13.6), WHITE, 6.0, 7.0)


def wedge(k, Q, col, cap, ccol, C):
    """All foam teeth of the round room in one piece; every slope gets its frame of ink."""
    P = Q.reshape(-1, 3); q = np.arange(len(Q)) * 4; I = np.stack([q, q + 1, q + 2, q, q + 2, q + 3], 1).reshape(-1, 3); n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True); away = (n * (C + [0, 5, 0] - Q.mean(1)))[:, [0, 2]].sum(1) < 0; n[away] *= -1; I = I.reshape(-1, 6); I[away] = I[away][:, [0, 2, 1, 3, 5, 4]]; I = I.reshape(-1, 3); m = mf.Mesh(P, I, np.repeat(n, 4, 0), np.zeros((len(P), 2)))
    m = k.frames.skinned(m, "plain", np.eye(3), 1.0); m.C[:, :3] = np.float32(np.repeat(col, 4, 0) * 1.16); k.B("trim", m); P = cap.reshape(-1, 3); I = np.arange(len(P)).reshape(-1, 3); n = np.cross(cap[:, 1] - cap[:, 0], cap[:, 2] - cap[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True); mid = np.repeat((Q[0::2].mean(1) + Q[1::2].mean(1)) / 2, 2, 0); away = (n * (cap.mean(1) - mid)).sum(1) < 0; n[away] *= -1; I[away] = I[away][:, ::-1]
    c = k.frames.skinned(mf.Mesh(P, I, np.repeat(n, 3, 0), np.zeros((len(P), 2))), "plain", np.eye(3), 1.0); c.C[:, :3] = np.float32(np.repeat(ccol, 3, 0) * 1.0); k.B("trim", c)


def r14(k, key):
    """THE SKY: the roof is off. A stage, a crater, six loudspeakers, six places to land, a city that never heard of quiet."""
    cx, _, cz = SKY; rim, hole = roof14(k); up = np.array([0, 1.0, 0]); g = np.random.default_rng(41)
    # ---- the crater: concrete, then storeys of foam, then light
    C = np.array([cx, 0.0, cz]); ring_ = lambda r, y, n=40, j=0.0: [np.array([cx + r * (1 + j * (1 if i % 2 else -1)) * math.sin(2 * math.pi * i / n), y, cz + r * (1 + j * (1 if i % 2 else -1)) * math.cos(2 * math.pi * i / n)]) for i in range(n)]                                      # noqa: E731
    for r0, y0, r1, y1, look in ((13.0, -1.55, 13.0, -6.0, ("foam", "#8a6af0")), (12.4, -6.3, 12.4, -10.5, ("foam", "#d05ac8")), (11.8, -10.8, 11.8, -15.0, ("foam", "#ff6a9a"))):
        a, b = ring_(r0, y0), ring_(r1, y1); k._skin(k._strip(a, np.array([0, -1.0, 0]), y0 - y1, True, C - [0, 5, 0], b), look, k.cur, collide=None)
    for y, r, c in ((-6.0, 12.4, "#b8a8ff"), (-10.5, 11.8, "#ff9ac8")):      # floors torn through
        t = np.arange(40) * math.pi / 20; q = r - 1.2 - g.uniform(0, 1.4, 40); P = np.concatenate([[C + [(r + 0.8) * math.sin(a), y, (r + 0.8) * math.cos(a)] for a in t], [C + [v * math.sin(a), y, v * math.cos(a)] for a, v in zip(t, q)]]); I = np.array([v for i in range(40) for j in [(i + 1) % 40] for v in ((i, j, 40 + j), (i, 40 + j, 40 + i))]); face(k, "carpet", P, I, up, c, 1.0, P[:, [0, 2]]); k._skin(k._strip(list(P[40:]), np.array([0, -1.0, 0]), 0.35, True, C + [0, y, 0]), ("concrete", "#c8b8f0"), k.cur, collide=None)
    k.glow(mf.disc(12.6, 40).move(cx, -15.6, cz), "#ff5fa0", 0.9); k.glow(mf.disc(8.6, 32).move(cx, -15.5, cz), "#ffb06a", 1.0); k.glow(mf.disc(4.6, 24).move(cx, -15.4, cz), "#fff0c0", 1.2); k.light_beam((cx, -15.0, cz), (cx, 30.0, cz), 9.5, 17.0, "#c07aff", 0.22, n=3); k.halo((cx, -4, cz), 13.0, HOT, 0.20, (0, 1, 0))
    for i in range(16):                                                      # rods and beams stick out of the edge
        a = i * 0.3927 + g.uniform(-0.1, 0.1); u = np.array([math.sin(a), 0, math.cos(a)]); p = C + u * 12.2 + [0, -0.55, 0]
        if i % 4 == 0:
            k.T("rust", mf.beam(tuple(p + u), tuple(p - u * g.uniform(2.0, 3.6) + [0, g.uniform(-1.6, -0.6), 0]), 0.34, 0.42))
        else:
            k.T("iron", rod(p, p - u * g.uniform(0.8, 1.7) + [g.uniform(-0.4, 0.4), g.uniform(-0.5, 0.7), 0], 0.05))
    for i in range(15):                                                      # slabs of the roof that broke off, round the hole
        a = i * 0.4189 + 0.15 + g.uniform(-0.08, 0.08); r = 13.5 + g.uniform(-0.3, 0.7)
        with k.here(cx + r * math.sin(a), cz + r * math.cos(a), math.degrees(a) + g.uniform(-25, 25), 0.0, g.uniform(-16, 16), g.uniform(-14, 14)):
            w, d, h = g.uniform(0.5, 1.15), g.uniform(0.35, 0.8), g.uniform(0.16, 0.34); k.mass(-w / 2, -0.12, -d / 2, w / 2, h, d / 2, ("concrete", "#c0b4f0"), ("concrete", "#d8ccff"), solid=False); k.mass(w * 0.3, -0.12, d * 0.4, w * 0.3 + 0.35, h * 0.6, d * 0.4 + 0.3, ("concrete", "#a898e0"), ("concrete", "#c8bcff"), solid=False) if i % 2 else None
    for i in range(11):                                                      # fissures run out from the hole
        a = i * 0.571 + 0.35; m = 6; L = float(g.uniform(3.0, 6.5)); Q = []
        for j in range(m):
            b = a + (g.uniform(-0.05, 0.05) if 0 < j else 0); r = 12.9 + L * j / (m - 1); w = 0.26 * (1 - j / (m - 1)) + 0.01; e = np.array([math.cos(b), 0, -math.sin(b)]) * w; q = C + [r * math.sin(b), 0.022, r * math.cos(b)]; Q += [q - e, q + e]
        face(k, "glow", Q, [t for j in range(m - 1) for t in ((2 * j, 2 * j + 1, 2 * j + 3), (2 * j, 2 * j + 3, 2 * j + 2))], up, "#1a1238", 1.0)
    ring_glow(k, cx, cz, 23.4, ACID, 0.16, 0.03, 96); ring_glow(k, cx, cz, 23.0, UV, 0.06, 0.03, 96)
    for i in range(24):                                                      # a low edge with little lamps
        a = math.radians(15 * i + 7.5); p = C + [23.85 * math.sin(a), 0, 23.85 * math.cos(a)]
        if p[2] > -1.0:
            k.T("steel", mf.box(0.30, 0.34, 0.30).move(*p)); k.glow(octa(p + [0, 0.46, 0], 0.13), (HOT, CYAN, WARM)[i % 3], 1.4); k.halo(p + [0, 0.5, 0], 0.8, (HOT, CYAN, WARM)[i % 3], 0.32)
    # ---- six loudspeakers that point up
    for i in range(1, 7):
        x, _, z, _ = at(k, key, "up%d" % i); c = (HOT, UV)[i % 2]; k.inked(mf.lathe([(2.25, 0.0), (2.20, 0.10), (1.95, 0.12), (1.90, 0.05), (1.45, 0.02), (0.72, 0.03), (0.68, 0.10), (0.35, 0.14), (0.0, 0.15)], 28).move(x, 0.0, z), rgb("#5a4a8a")); ring_glow(k, x, z, 2.08, c, 0.14, 0.135, 32, 1.2); ring_glow(k, x, z, 1.60, "#ffffff", 0.07, 0.06, 28, 0.9); ring_glow(k, x, z, 1.05, c, 0.12, 0.05, 24, 1.0); k.light_beam((x, 0.2, z), (x, 7.5, z), 1.6, 2.3, c, 0.20); k.lamp((x, 2.2, z), c, 14.0, 8.0)
    for a, r, c, h, q in ((52, 18.6, "g_shout", 6.6, 232), (118, 18.8, "g_crown", 5.6, 298), (242, 18.8, "g_guitar", 7.0, 62), (308, 18.6, "g_eyes", 4.0, 128)):      # somebody painted the roof, to be read from the air
        t = math.radians(a); k.paint(c, (cx + r * math.sin(t), 0, cz + r * math.cos(t)), (0, 1, 0), h, q, off=0.035)
    k.paint("splat:0", (cx - 15.5, 0, cz - 9.0), (0, 1, 0), 3.0, 20, off=0.035); k.paint("splat:3", (cx + 17.0, 0, cz - 6.5), (0, 1, 0), 2.4, 80, off=0.035)
    # ---- the stage
    stage14(k, C)
    # ---- six places to land
    perches(k, key)
    # ---- pieces of the tower that forgot to fall
    for i, (x, y, z, s, a) in enumerate(((-31, 3.0, 9, 5.0, 20), (31, 4.5, 14, 5.5, -15), (15, 12.0, 32, 4.2, 40), (-17, 14.5, 33, 4.6, 10), (-33, 15.5, -9, 3.8, 60), (33, 15.0, -12, 4.0, -35), (0, 19.0, 36, 3.4, 5))):
        chunk(k, cx + x, y, cz + z, s, a, i)
    # ---- the tower under your feet, and the town
    body = k._strip([np.array([cx + 23.3 * math.sin(t), -1.2, cz + 23.3 * math.cos(t)]) for t in np.arange(40) * math.pi / 20], np.array([0, -1.0, 0]), 62.0, True, C); body = outward(body, C); body.C[:, :3] = np.float32(rgb("#d8c8ff")); k.B("city", body); [k.T("steel", mf.torus(23.6, 0.35, 40, 4).move(cx, y, cz)) for y in (-1.6, -14.0, -28.0)]
    town(k, C); dome(k); lights14(k, C)


def lights14(k, C):
    for x, y, z, c, p, r in ((-16, 17, -4, "#c8b8ff", 210.0, 46.0), (16, 17, -4, "#c8b8ff", 210.0, 46.0), (0, 20, 26, "#ff9ad8", 190.0, 46.0), (-24, 14, 20, "#7aa0ff", 150.0, 40.0), (24, 14, 20, "#ffb07a", 150.0, 40.0)):
        k.lamp(C + [x, y, z], c, p, r)
    [k.lamp((C[0] + x, 1.1, 1.2), WARM, 20.0, 7.5) for x in (-8.4, -2.8, 2.8, 8.4)]; k.lamp(C + [-20, 5.0, 2], CYAN, 60.0, 17.0); k.lamp(C + [20, 5.0, 2], "#ff9a4a", 60.0, 17.0); k.lamp(C + [0, 3.0, 0], HOT, 60.0, 22.0); k.lamp(C + [0, -7.0, 0], "#ff8a9a", 120.0, 22.0)


def stage14(k, C):
    """The show: boards, a truss, three screens, towers of loudspeakers, lamps in every color."""
    cx, _, cz = C; z0, z1 = -5.6, 3.0; k.mass(cx - 11, -0.55, z0, cx + 11, 0.03, z1, ("panel", "#2a1f5a"), ("planks", "#c88a6a"), solid=False, under=True); k.block((cx, -0.235, (z0 + z1) / 2), (22, 0.53, z1 - z0), "wood stage")
    for a, b in (((-10.9, 2.96), (10.9, 2.96)), ((-10.96, 2.9), (-10.96, -2.4)), ((10.96, 2.9), (10.96, -2.4))):
        strip(k, (cx + a[0], 0.03, a[1]), (cx + b[0], 0.03, b[1]), "#fff0c0", 0.12, energy=1.25)
    for i in range(12):
        x = cx - 10.4 + 20.8 * i / 11; k.T("black", mf.box(0.34, 0.14, 0.22).move(x, 0.03, 2.62)); k.glow(mf.box(0.26, 0.08, 0.02).move(x, 0.06, 2.50), "#fff0c0", 1.3); k.halo((x, 0.2, 2.4), 0.6, WARM, 0.22, (0, 0, -1))
    for s in (-1, 1):                                                        # truss towers and the stacks beside them
        for dz in (-0.5, 0.5):
            k.truss((cx + s * 9.4, 0, -3.8 + dz), (cx + s * 9.4, 11.4, -3.8 + dz), 0.42)
        for j in range(5):
            y = 1.25 * j; k.T("black", mf.box(1.7, 1.2, 1.3).move(cx + s * 7.6, 0.03 + y, -4.2)); k.T("iron", mf.cylinder(0.50, 0.05, 16).rotate(x=90).move(cx + s * 7.6, 0.62 + y, -3.56)); k.inked(mf.cylinder(0.34, 0.06, 14).rotate(x=90).move(cx + s * 7.6, 0.62 + y, -3.54), rgb((HOT, "#ffb03a", ACID, CYAN, "#a06aff")[j])); k.inked(octa((cx + s * 7.6, 0.62 + y, -3.44), 0.12), rgb(BLACK))
        k.block((cx + s * 7.6, 3.2, -4.2), (1.7, 6.3, 1.3), "wood speaker"); k.block((cx + s * 9.4, 5.7, -3.8), (0.7, 11.4, 1.5), "metal truss")
        for j in range(6):                                                   # line arrays hang like bananas
            a = -4 - 5 * j; k.T("black", mf.box(1.5, 0.46, 0.8).rotate(x=-a * 0.8).move(cx + s * 11.0, 9.9 - 0.50 * j, -3.5 + 0.03 * j * j)); k.T("steel", mf.box(1.3, 0.30, 0.04).rotate(x=-a * 0.8).move(cx + s * 11.0, 9.98 - 0.50 * j, -3.07 + 0.03 * j * j))
    k.truss((cx - 12.2, 11.4, -3.8), (cx + 12.2, 11.4, -3.8), 0.60); k.truss((cx - 9.4, 8.6, -4.6), (cx + 9.4, 8.6, -4.6), 0.42)
    k.T("black", mf.box(17.2, 8.2, 0.24).move(cx, 0.0, -5.2)); [k.P(mf.box(1.05, 1.42, 0.10).move(cx - 5.4 + 1.2 * i, 0.03, -5.06), "#241a52" if i % 2 else "#3a2a80") for i in range(10)]; k.card("bigshow:0", (cx - 4.35, 4.8, -5.06), (0, 0, 1), 4.1, 6.1); k.card("bigshow:1", (cx + 4.35, 4.8, -5.06), (0, 0, 1), 4.1, 6.1); k.block((cx, 4.1, -5.3), (17.2, 8.2, 0.4), "metal screen"); k.paint("g_shout", (cx, 4.6, -5.32), (0, 0, -1), 6.0, off=0.05); k.paint("g_bolt", (cx - 6.0, 4.4, -5.32), (0, 0, -1), 4.4, 10, off=0.05); k.paint("g_guitar", (cx + 6.0, 4.4, -5.32), (0, 0, -1), 4.6, -8, off=0.05); k.lamp((cx - 4, 7.0, -10.5), HOT, 40.0, 13.0); k.lamp((cx + 4, 7.0, -10.5), CYAN, 40.0, 13.0)
    with k.here(cx, -5.05, 0, 4.8):                                          # the sign of the house, crossed out by somebody
        k.round_card("logo", (0, 0, 0.02), (0, 0, 1), 1.95, 28, up=(0, -1, 0)); [k.glow(mf.box(0.42, 4.6, 0.05).move(0, -2.3, 0).rotate(z=45 * s).move(0, 0, 0.10 + 0.03 * s), HOT, 1.3) for s in (-1, 1)]; k.halo((0, 0, 0.4), 3.2, HOT, 0.22)
    hue = (HOT, CYAN, "#ffd36a", UV, ACID, "#ff7a4a")
    for i, x in enumerate(np.linspace(-8.4, 8.4, 7)):
        k.flood((cx + x, 11.0, -3.7), (cx + x * 0.75, 0.0, 6.0 + 3.0 * (i % 2)), hue[i % 6], 60.0, 24.0, 20.0, 0.85, 0.30, 0.17)
    for i, x in enumerate((-11.6, -9.9, 9.9, 11.6)):                         # beams into the night
        k.light_beam((cx + x, 11.8, -3.8), (cx + x * 3.2, 52.0, 6.0 + 8 * (i % 2)), 0.25, 2.6, hue[i], 0.34)
    with k.here(cx - 4.6, -2.7, 14):                                         # the band's things
        k.inked(mf.cylinder(0.62, 0.50, 18).rotate(x=90).move(0, 0.65, 0), rgb(HOT)); k.inked(mf.disc(0.56, 18).rotate(x=90).move(0, 0.65, 0.52), rgb(PAPER)); [k.inked(mf.cylinder(0.28, 0.32, 12).move(x, h, -0.1), rgb(ACID)) for x, h in ((-0.42, 1.10), (0.42, 1.10))]; [k.T("brass", mf.lathe([(0.0, 0.05), (0.42, 0.0), (0.0, 0.03)], 12).rotate(z=9 * s).move(s * 1.05, 1.45, 0.1)) for s in (-1, 1)]; [k.T("steel", rod((s * 1.05, 0, 0.1), (s * 1.05, 1.45, 0.1), 0.02)) for s in (-1, 1)]; k.block((0, 0.6, 0), (2.0, 1.2, 1.2), "wood drums")
    with k.here(cx + 4.8, -2.8, -12):
        k.T("black", mf.box(1.5, 0.95, 0.7)); k.T("black", mf.box(1.4, 0.55, 0.55).move(0, 0.95, -0.05)); k.T("brass", mf.box(1.3, 0.62, 0.03).move(0, 0.16, 0.36)); k.block((0, 0.75, 0), (1.5, 1.5, 0.7), "wood amplifier"); k.paint("g_bolt", (0.45, 1.22, 0.23), (0, 0, 1), 0.42)
    k.paint("g_shout", (cx - 2.2, 0.03, -2.6), (0, 1, 0), 1.7, 170) if False else None
    for i in range(3):                                                       # scaffold under the boards
        x = cx - 8 + 8 * i; k.T("steel", mf.beam((x, -0.6, -5.2), (x * 0.6 + cx * 0.4, -9.0, 0.8), 0.24, 0.24))


def perches(k, key):
    """Six tops of 4 x 4 m at nine meters: a water tower, a billboard, a crane, a chunk of the house, an airship, an amplifier."""
    top = lambda look, y=9.0: (k.mass(-2, y - 0.5, -2, 2, y, 2, ("panel", look), ("checker", "#d8d0ff"), solid=False, under=True), k.block((0, y - 0.5, 0), (4, 1.0, 4), "metal perch"), [strip(k, (a, y, b), (c, y, d), ACID, 0.14, energy=1.3) for a, b, c, d in ((-1.9, -1.9, 1.9, -1.9), (1.9, -1.9, 1.9, 1.9), (1.9, 1.9, -1.9, 1.9), (-1.9, 1.9, -1.9, -1.9))], k.lamp((0, y + 3.0, 0), WHITE, 16.0, 9.0))             # noqa: E731
    P = [at(k, key, "perch%d" % i) for i in range(1, 7)]
    with k.here(P[0][0], P[0][2], P[0][3]):                                  # 1 water tower
        top("#c05a3a"); k.inked(mf.lathe([(2.5, 4.3), (2.7, 4.7), (2.7, 7.9), (2.4, 8.5)], 16, cap_ends=False), rgb("#d8703a")); k.inked(mf.lathe([(0.0, 3.0), (2.5, 4.3)], 16), rgb("#a84a30")); [k.T("black", mf.torus(2.73, 0.07, 16, 4).move(0, y, 0)) for y in (5.2, 6.4, 7.5)]; [k.T("iron", mf.beam((s * 1.9, 4.4, t * 1.9), (s * 2.9, -9.0, t * 2.9), 0.24, 0.24)) for s in (-1, 1) for t in (-1, 1)]; [k.T("iron", rod((s * 2.3, 0.0, -2.3), (-s * 2.6, -5.0, -2.6), 0.07)) for s in (-1, 1)]; [k.T("iron", rod((s * 2.3, 0.0, 2.3), (-s * 2.6, -5.0, 2.6), 0.07)) for s in (-1, 1)]; k.block((0, 6.0, 0), (4.6, 4.8, 4.6), "metal tank"); k.paint("g_shout", (0, 6.2, 2.74), (0, 0, 1), 2.6, off=0.06); rubble(k, 0, -9.6, 0, 4.4, 3)
    with k.here(P[1][0], P[1][2], P[1][3]):                                  # 2 billboard
        top("#4a3f86"); k.T("black", mf.box(9.4, 5.2, 0.4).move(0, 3.0, 2.2)); k.card("cassette:1", (0, 5.6, 2.42), (0, 0, 1), 9.0, 4.7); k.T("steel", mf.box(9.8, 0.3, 0.7).move(0, 2.8, 2.2)); k.block((0, 5.6, 2.2), (9.4, 5.2, 0.4), "metal billboard"); [k.T("iron", mf.beam((x, 8.4, 0), (x * 1.6, -8.0, 0.0), 0.36, 0.36)) for x in (-1.7, 1.7)]; [k.T("iron", rod((-1.7 - 0.12 * i, 6.0 - 3.4 * i, 0), (1.9 + 0.12 * i, 3.4 - 3.4 * i, 0), 0.09)) for i in range(4)]; [k.flood((x, 2.2, 3.8), (x * 0.8, 5.8, 2.4), WARM, 10.0, 8.0, 40.0, 0.0, 0.2) for x in (-3, 0, 3)]; rubble(k, 0, -8.6, 0, 4.0, 5)
    with k.here(P[2][0], P[2][2], P[2][3]):                                  # 3 crane with a container on its hook
        k.mass(-2, 6.4, -2, 2, 9, 2, ("slats", "#3fc8e0"), ("checker", "#d8d0ff"), solid=False, under=True); k.block((0, 7.7, 0), (4, 2.6, 4), "metal container"); [strip(k, (a, 9, b), (c, 9, d), ACID, 0.14, energy=1.3) for a, b, c, d in ((-1.9, -1.9, 1.9, -1.9), (1.9, -1.9, 1.9, 1.9), (1.9, 1.9, -1.9, 1.9), (-1.9, 1.9, -1.9, -1.9))]; k.lamp((0, 12, 0), WHITE, 16.0, 9.0)
        [k.T("black", rod((s * 1.95, 9, t * 1.95), (0, 16.5, 0), 0.05)) for s in (-1, 1) for t in (-1, 1)]; k.T("mustard", mf.box(0.7, 0.8, 0.5).move(0, 16.4, 0)); k.T("black", rod((0, 17.2, 0), (0, 21.8, 0), 0.07)); k.truss((-3.0, 22.4, 0), (3.5, 22.4, -9.0), 1.0, "mustard"); k.truss((3.5, 22.4, -9.0), (3.5, -12.0, -9.0), 1.3, "mustard"); k.T("mustard", mf.box(1.9, 2.0, 1.9).move(3.5, 19.6, -9.0)); k.glow(mf.box(1.2, 1.0, 0.05).move(3.5, 20.2, -8.02), "#fff0b0", 1.2); k.glow(octa((-3.0, 23.3, 0), 0.22), "#ff3a3a", 1.5); k.halo((-3.0, 23.3, 0), 1.4, "#ff3a3a", 0.4); k.block((3.5, 5, -9.0), (1.4, 34, 1.4), "metal crane"); k.paint("g_crown", (0, 7.7, 2.02), (0, 0, 1), 2.2); k.paint("g_wave", (-2.02, 7.7, 0), (-1, 0, 0), 1.6)
    with k.here(P[3][0], P[3][2], P[3][3]):                                  # 4 a storey of the house, still furnished, the right way down for them
        top("#e2e0f6"); k.mass(-2.6, 5.0, -2.6, 2.6, 5.4, 2.6, ("concrete", "#b8b0e0"), ("ctile", "#f0f4ff"), solid=False, under=True); [k.T("white", mf.box(0.3, 3.2, 0.3).move(s * 1.8, 5.3, t * 1.8)) for s in (-1, 1) for t in (-1, 1)]; k.block((0, 5.2, 0), (5.2, 0.4, 5.2), "stone floor")
        with k.here(0, 0, 0, 8.5, roll=180):
            desk(k, 0, 0.3, 0, 1, seat=HOT); plant(k, 1.4, -1.2, 1.3, 41); floorlamp(k, -1.4, -1.2, 1.2, WARM, 9.0, 7.0)
        rubble(k, 0, 4.6, 0, 3.0, 7)
    with k.here(P[4][0], P[4][2], P[4][3]):                                  # 5 airship
        top("#5a4ab0"); m = mf.sphere(1.0, 18, 10); m.P *= np.float32([3.4, 2.6, 8.0]); k.inked(m.move(0, 6.2, 0), rgb("#ff7ab8")); [k.inked(mf.torus(1.0, 0.03, 18, 4).rotate(x=90).scale(3.4 * q, 2.6 * q, 3.0).move(0, 6.2, z), rgb("#7a2f8a")) for z, q in ((-4.6, 0.825), (-1.6, 0.985), (1.6, 0.985), (4.6, 0.825))]; k.T("white", mf.box(1.7, 1.2, 4.0).move(0, 2.5, 0.6)); [k.glow(mf.box(0.03, 0.55, 0.7).move(s * 0.87, 2.9, z), "#fff0b0", 1.25) for s in (-1, 1) for z in (-0.5, 0.6, 1.7)]
        for a in (0, 90, 180, 270):                                          # fins
            k.inked(mf.box(0.22, 2.6, 2.4).move(0, 1.4, 0).rotate(z=a).move(0, 6.2, -6.9), rgb(ACID))
        k.block((0, 6.0, 0), (5.2, 4.4, 11.0), "cloth airship"); [k.card("cassette:0", (s * 3.02, 6.7, 0), (s, 0.22, 0), 4.6, 2.3, off=0.42) for s in (-1, 1)]; [k.T("black", mf.cylinder(0.5, 0.3, 10).rotate(z=90).move(s * 1.5, 2.9, -1.2)) for s in (-1, 1)]
    with k.here(P[5][0], P[5][2], P[5][3]):                                  # 6 an amplifier as big as a house
        k.mass(-2, 3.4, -2, 2, 9, 2, ("panel", "#3a2f6a"), ("checker", "#d8d0ff"), solid=False, under=True); k.block((0, 6.2, 0), (4, 5.6, 4), "wood amplifier"); [strip(k, (a, 9, b), (c, 9, d), ACID, 0.14, energy=1.3) for a, b, c, d in ((-1.9, -1.9, 1.9, -1.9), (1.9, -1.9, 1.9, 1.9), (1.9, 1.9, -1.9, 1.9), (-1.9, 1.9, -1.9, -1.9))]; k.lamp((0, 12, 0), WHITE, 16.0, 9.0)
        for s in (-1, 1):
            k.T("iron", mf.cylinder(1.45, 0.12, 22).rotate(x=90).move(0, 5.2, s * 2.0 - (0.12 if s < 0 else 0))); k.inked(mf.cylinder(1.05, 0.10, 20).rotate(x=90).move(0, 5.2, s * 2.13 - (0.10 if s < 0 else 0)), rgb(HOT)); k.inked(octa((0, 5.2, s * 2.25), 0.34, 0.34), rgb(BLACK)); k.T("brass", mf.box(3.7, 1.3, 0.08).move(0, 7.3, s * 2.04 - 0.04)); [k.inked(mf.cylinder(0.24, 0.24, 10).rotate(x=90).move(-1.35 + 0.67 * i, 7.95, s * 2.2 - 0.12), rgb((PAPER, HOT, PAPER, ACID, PAPER)[i])) for i in range(5)]
        k.cable((0, 3.4, 0), (-3, -9, 2), 1.4, 0.10, "#2b2734", 9)


def rubble(k, x, y, z, s, seed):
    """A lump of earth and concrete that hangs in the air; its upper side is flat."""
    g = np.random.default_rng(seed); n = 11; a = np.arange(n) * 2 * math.pi / n; R0, R1, R2 = s * g.uniform(0.85, 1.1, n), s * g.uniform(0.6, 0.9, n), s * g.uniform(0.2, 0.45, n); row = lambda R, h: np.stack([x + R * np.cos(a), np.full(n, y + h), z + R * np.sin(a)], 1)                      # noqa: E731
    P = np.concatenate([row(R0, 0), row(R1, -s * 0.55), row(R2, -s * 1.15), [[x, y, z]], [[x, y - s * 1.5, z]]]); I = [(3 * n, (i + 1) % n, i) for i in range(n)] + [t for j in range(2) for i in range(n) for w in [(i + 1) % n] for t in ((j * n + i, j * n + w, j * n + n + w), (j * n + i, j * n + n + w, j * n + n + i))] + [(3 * n + 1, 2 * n + i, 2 * n + (i + 1) % n) for i in range(n)]; I = np.array(I); T = P[I]; f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); c = np.array([x, y - s * 0.4, z]); I = np.where(((f * (T.mean(1) - c)).sum(1) > 0)[:, None], I, I[:, ::-1]); m = mf.Mesh(P[I].reshape(-1, 3), np.arange(len(I) * 3).reshape(-1, 3), None, np.zeros((len(I) * 3, 2))); m.UV = np.float32(m.P[:, [0, 2]] + m.P[:, [1, 1]] * 0.5); k.B("concrete", m, rgb("#8a78c8"))


def chunk(k, x, y, z, s, yaw, i):
    """A corner of the office tower in the air: a floor, two walls with windows, something that belonged to somebody."""
    with k.here(x, z, yaw, y, (-6, 5, -4)[i % 3], (4, -7, 6)[i % 3]):
        h = s * 0.5; k.mass(-h, -0.5, -h, h, 0, h, ("concrete", "#a89ae0"), ("carpet", (HOT, "#ffb87a", "#8ad8a8", "#a08aff")[i % 4]), under=True, name="stone chunk"); rubble(k, 0, -0.5, 0, h * 1.05, 20 + i)
        for (a, b, c) in ((-h, 0, 0.16), (0, -h, 0)):
            w = s if b else 0.16; d = 0.16 if b else s; q = s * 0.62; k.T("white", mf.box(w, q * 0.30, d).move(a, 0, b)); k.T("white", mf.box(w, q * 0.18, d).move(a, q * 0.82, b)); [k.T("white", mf.box(w if not b else 0.2, q, d if b else 0.2).move(a + (e * h * 0.95 if b else 0), 0, b + (0 if b else e * h * 0.95))) for e in (-1, 0, 1)]
        [desk(k, 0.3, 0.2, 200, i, seat=ACID), plant(k, h * 0.4, -h * 0.4, 1.7, 50 + i), floorlamp(k, -h * 0.3, h * 0.4, 1.5, WARM, 9.0, 7.0), cooler(k, 0.2, 0.3, 30)][i % 4]
        if i % 4 != 2:
            floorlamp(k, h * 0.5, h * 0.5, 1.5, WARM, 7.0, 6.0)


def tower(k, x, z, w, d, y1, C, tint, y0=-62.0, cap=None, edge=None):
    """A house of the town: only the sides that look at you, and its roof."""
    c = np.array([x, z]); q = np.array([C[0], C[2]]); a = math.atan2(q[0] - x, q[1] - z) + math.radians(((x * 7 + z * 3) % 50) - 25); f, s = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)]); H = y1 - y0; P, I, UV, N = [], [], [], []; o = 2.0 * (int(abs(x * 3 + z * 5)) % 12)
    for n, t, hw, hd in ((f, s, w / 2, d / 2), (s, f, d / 2, w / 2), (-s, f, d / 2, w / 2)):
        m = c + n * hd; b = len(P); P += [(m[0] - t[0] * hw, y0, m[1] - t[1] * hw), (m[0] + t[0] * hw, y0, m[1] + t[1] * hw), (m[0] + t[0] * hw, y1, m[1] + t[1] * hw), (m[0] - t[0] * hw, y1, m[1] - t[1] * hw)]; L = round(2 * hw / 2) * 2; h = round(H / 2) * 2; UV += [(o, 0), (o + L, 0), (o + L, h), (o, h)]; N += [(n[0], 0, n[1])] * 4; e1, e2 = np.array(P[b + 1]) - P[b], np.array(P[b + 2]) - P[b]; I += [(b, b + 1, b + 2), (b, b + 2, b + 3)] if np.cross(e1, e2) @ np.array([n[0], 0, n[1]]) > 0 else [(b, b + 2, b + 1), (b, b + 3, b + 2)]
    k.B("city", mf.Mesh(np.array(P), np.array(I), np.array(N), np.array(UV)), tint); R = [(*(c + s * u * w / 2 + f * v * d / 2),) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; face(k, "glow", [(p[0], y1, p[1]) for p in R], [(0, 1, 2), (0, 2, 3)], (0, 1, 0), rgb("#2a1f5a") * np.asarray(tint)); M = np.eye(4); M[:3, 0], M[:3, 2], M[:3, 3] = (s[0], 0, s[1]), (f[0], 0, f[1]), (x, y1, z)
    if edge:
        E = [np.array([p[0], y1 + 0.1, p[1]]) for p in R]; [k.glow(rod(E[i], E[(i + 1) % 4], 0.16), edge, 1.2) for i in (1, 2, 3)]; [k.glow(rod(E[i], E[i] - [0, 26, 0], 0.13), edge, 1.0) for i in (2, 3)]
    return M


def town(k, C):
    """Three rings of houses, each paler than the one before, and streets like glowing wires."""
    g = np.random.default_rng(77); cx, cz = C[0], C[2]; k.glow(mf.disc(110, 40).move(cx, -62.0, cz), "#3a1f6a", 1.0)
    for i in range(18):
        a = i * math.pi / 9; u = np.array([math.sin(a), 0, math.cos(a)]); strip(k, tuple(C + u * 25 + [0, -61.8, 0]), tuple(C + u * 108 + [0, -61.8, 0]), ("#ffb04a", "#ff6a8a")[i % 2], 2.2, energy=1.0)
    for r, c in ((34, "#ffd08a"), (55, "#ff8a6a"), (80, "#ffb04a")):
        ring_glow(k, cx, cz, r, c, 2.4, -61.7, 48)
    caps = 0
    for ring, (r, n, lo, hi, w, tint) in enumerate(((58, 15, -34, -4, 13, (1.0, 0.95, 1.0)), (76, 19, -14, 24, 15, (0.85, 0.72, 1.05)), (95, 24, 2, 46, 18, (0.72, 0.50, 0.95)))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * ring + g.uniform(-0.18, 0.18)) / n; q = r + g.uniform(-4, 4); x, z = cx + q * math.sin(a), cz + q * math.cos(a); h = float(g.uniform(lo, hi)); W, D = float(g.uniform(0.7, 1.05)) * w, float(g.uniform(0.6, 0.9)) * w; edge = None if g.random() < 0.62 else (HOT, CYAN, ACID, "#ffb04a", UV)[int(g.integers(0, 5))]; M = tower(k, x, z, W, D, h, C, tint, edge=edge); old = k.M; k.M = old @ M; T = int(g.integers(0, 6)); s = W / 13.0
            if T == 0:                                                       # an antenna with a red eye
                L = 11 * s; k.P(rod((0, 0, 0), (0, L, 0), 0.28), "#1c1440"); k.glow(octa((0, L, 0), 0.55), "#ff3a4a", 1.4); k.halo((0, L, 0), 3.0, "#ff3a4a", 0.40)
            elif T == 1:                                                     # a water tank
                k.glow(mf.lathe([(2.0 * s, 2.2), (2.0 * s, 5.4), (0.0, 7.2)], 8), "#1c1440", 1.0); [k.P(rod((e * 1.5 * s, 0, 0), (e * 1.5 * s, 2.4, 0), 0.2), "#1c1440") for e in (-1, 1)]
            elif T == 2:                                                     # a step up
                k.glow(mf.box(W * 0.6, 5.0, D * 0.6), rgb("#241a52") * np.asarray(tint), 1.0); k.glow(mf.box(W * 0.5, 1.0, 0.1).move(0, 2.0, D * 0.3 + 0.06), "#ffd36a", 1.0)
            elif T == 3 and ring > 0:                                        # a dome
                k.glow(mf.dome(W * 0.32, 12, 4), rgb("#3a2a80") * np.asarray(tint), 1.0); k.glow(mf.torus(W * 0.33, 0.25, 14, 4), CYAN, 1.0)
            k.M = old
            if ring < 2 and i % 3 == 1 and caps < 9:                         # pictures on the houses
                f = unit(np.array([M[0, 2], 0, M[2, 2]])); p = np.array([x, h - W * 0.42, z]) + f * (D / 2 + 0.15); c = ("bigshow:1", "cassette:0", "vu:1", "bigshow:0", "cassette:1", "mon:3", "logo", "vu:2", "twins")[caps]; wide = c[:2] in ("ca", "vu", "tw"); k.card(c, tuple(p), tuple(f), W * 0.86, W * (0.43 if wide else 0.72), off=0.1); caps += 1
    for i, (a, r, c) in enumerate(((0.5, 70, CYAN), (1.9, 74, HOT), (3.6, 72, "#ffd36a"), (4.7, 70, UV), (5.6, 76, ACID))):         # searchlights
        p = C + [r * math.sin(a), -8 + 5 * i, r * math.cos(a)]; k.light_beam(tuple(p), tuple(p + [26 * math.sin(a * 3), 70, 26 * math.cos(a * 2)]), 0.6, 6.5, c, 0.26)
    u = unit(np.array([-0.42, 0.46, 0.78])); k.round_card("moon", tuple(C + u * 104), tuple(-u), 20.0, 48); k.halo(C + u * 102, 34.0, "#ffd0a0", 0.28, -u)
    S = np.random.default_rng(5)
    for i in range(150):                                                     # stars
        v = S.normal(size=3); v[1] = abs(v[1]) * 0.9 + 0.42; v = unit(v)
        if v @ u < 0.97:
            r = float(S.uniform(0.16, 0.42)); k.glow(octa(C + [0, 8, 0] + v * 109, r, r * 1.5), ("#ffffff", "#ffe0b0", "#c8d8ff")[i % 3], 1.1)


DRESS = {"01": r01, "02": r02, "03": r03, "04": r04, "05": r05, "06": r06, "07": r07, "08": r08, "09": r09, "10": r10, "11": r11, "12": r12, "13": r13, "14": r14}


def views(k):
    V = """01-a 0 1.65 1.3 0.2 2.9 12 100|01-b -6.6 1.65 12.6 2 2.6 3 100|01-c 3.4 1.65 9.4 -7 2.4 8 100|02-a 5.4 1.65 15.4 2.5 2.0 28 100|02-b -8.6 1.65 32.6 2 2.1 20 100|02-c 0.4 1.65 21.0 -6 3.2 30 100|03-a 11.4 1.65 30 26 1.55 30 90|03-b 24.6 1.65 30.6 21 1.5 28 95
    04-a 41.5 1.65 28.7 41.5 1.5 46 100|04-b 40.0 1.65 40.4 45 -5 47 105|04-c 42.8 1.65 54.6 41 4.6 42 105|05-a 37.6 1.65 56 24 1.45 56 95|05-b 19.0 1.65 55.2 24 1.4 57.6 95|06-a 7.2 1.65 56 -3 2.6 56 100|06-b -5.0 1.65 49.4 6 2.8 61 105|07-a 1 1.65 65.2 0 2.3 78 105|07-b -8.4 1.65 82.6 6 2.0 72 105|07-c 5.0 2.45 80.2 3 5 70 105
    08-a 13.4 1.65 74.5 25 1.9 74.5 105|08-b 25.4 1.65 80.8 17 1.9 67 105|08-c 27.0 1.65 74.4 16 1.7 76 100|09-a 31.8 1.65 74.5 45 1.9 74.6 95|09-b 49.4 1.65 74.5 57 1.7 74.6 110|09-c 59.8 1.65 77.4 53 2.7 72 110|10-a 64.6 1.75 74.5 82 3.3 74.5 105|10-b 85.4 2.85 76.5 66 2.8 72 105|10-c 91.8 1.65 84.0 78 2.6 68 105|10-d 79.8 1.65 68.4 94 3.2 77 105
    11-a 79.5 1.65 60.2 79.5 2.2 48 105|11-b 73.0 1.65 45.4 84 2.4 57 105|12-a 83.5 1.65 41.8 83.5 1.55 28 95|12-b 83.9 1.65 24.6 82.4 1.6 16 95|13-a 83.5 1.65 11.0 83.5 3.6 -6 110|13-b 72.6 1.65 -13 88 3.2 2 110|13-c 83.5 1.65 -4.6 84.5 9 2 110
    14-a 225 1.65 -1.0 225 7.0 40 105|14-b 225 1.65 9.0 225 4.5 -6 105|14-c 196.4 11.4 36.5 226 3 14 105|14-d 253.6 11.2 36.6 222 6 -6 105|14-e 225 33 58 225 0 10 100|14-f 246.5 1.65 20 262 7 32 105"""
    for q in V.replace("\\n" if False else "\n", "|").split("|"):
        n, *v = q.split(); v = list(map(float, v)); k.view(n, n[:2], v[:3], v[3:6], v[6])


def assemble_plain(k, key):
    plain(k, key); solids(k, key, skip=("place of an amplifier",))



GAIN = {"01": .20, "02": .37, "03": .75, "04": .30, "05": .42, "06": .42, "07": .30, "08": 1.0, "09": .42, "10": .38, "11": .42, "12": .24, "13": 1.0, "14": .85}      # all lamps of a room louder or quieter


def assemble(k):
    for key in k.order:
        n = len(k.lamps); marks(k, key); DRESS.get(key, assemble_plain)(k, key); k.into(key); k.lamps[n:] = [(p, c, w * GAIN[key], *q) for p, c, w, *q in k.lamps[n:]]


if __name__ == "__main__":
    art.materials(K, ["panel", "ctile", "carpet", "foam", "server", "glass", "gears", "books", "pad", "tapes", "waves", "grid", "coffer", "city", "concrete", "planks", "checker", "slats"]); sharp(); teach(K); pk.run(K, plan, assemble, views)
