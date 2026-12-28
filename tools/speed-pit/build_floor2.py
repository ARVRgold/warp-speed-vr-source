#!/usr/bin/env python3
"""Floor 2 of THE PIT: DEATH BY CATERING. Thirteen rooms from the staff door to the pot.
    /home/you/ashfall/campaign/speed/pit/floors/bake.sh build_floor2.py [--plan | --fast | --only=04 | --install]
Marks come from floors/death-by-catering-plan.json (fights are balanced on it); pictures and surfaces from build_floor2_paint.py."""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitkit as pk  # noqa: E402
import build_floor2_paint as paint  # noqa: E402
from pitkit import Surface, across, along, bump, cone, cove, flat, frame, mf, ngon, octa, plus, rect, rgb, rod, slant, switch, unit, vault  # noqa: E402,F401

K = pk.Pit("death-by-catering", "DEATH BY CATERING", __file__)
K.cover = "09-a"; K.room_tris = 14250                                            # rooms 08 to 12 stand in one line of sight: shadow edges must share the budget
PLAN = json.load(open(os.path.join(pk.LANE, "death-by-catering-plan.json")))
LOW, UPPER = -0.8, -0.4                                                      # down the ramp of room 02; up on the stage of room 09 and on from there
C09 = (3.5, -20.0); C13 = (-61.0, 4.0)
HATCH = [(-1.5, 13.5, 90), (1.5, 16.5, 270), (-1.5, 19.5, 90), (1.5, 19.5, 270), (-1.5, 23.5, 90), (1.5, 23.5, 270)]
NICHES12 = [(-67.5, -26.5, 45), (-67.5, -13.5, 135), (-69.0, -22.7, 90), (-69.0, -17.3, 90), (-64.0, -28.0, 0), (-58.0, -28.0, 0), (-54.5, -26.5, 315), (-54.5, -13.5, 225)]
BURN = (-25.5, -28.5, -31.5, -39.0, -41.5, -44.0)


def cut(x0, z0, x1, z1, c, corners="abcd"):
    """A rectangle with cut corners: a = south west, b = south east, c = north east, d = north west."""
    q = c if isinstance(c, dict) else {n: c for n in corners}; a, b, e, d = (q.get(n, 0.0) for n in "abcd"); p = [(x0, z0 + a), (x0 + a, z0), (x1 - b, z0), (x1, z0 + b), (x1, z1 - e), (x1 - e, z1), (x0 + d, z1), (x0, z1 - d)]; return [v for i, v in enumerate(p) if v != p[i - 1]]


def ring(c, r, a):
    """The place r meters from c in direction a (degrees, clockwise from north)."""
    return c[0] + r * math.sin(math.radians(a)), c[1] + r * math.cos(math.radians(a))


# =============================================================================================== the plan
def plan(k):
    R = k.room
    R("01", "STAFF ENTRANCE", cut(-5, -5, 5, 5, dict(a=1.2, b=1.2, c=0.9)), 4.0, roof=cove(cut(-5, -5, 5, 5, dict(a=1.2, b=1.2, c=0.9)), 3.35, 4.0, 1.1), wall=[(1.25, "gloss", "#2f9a94"), (None, "gloss", "#d8e4d8")], floor=("hex", "#b0c4b8"), ceil=("steel", "#6a98a0"), light="#f0fff8", level=0.8, amb=("#3a6aa8", 0.40), hero="the coat check that keeps every instrument")
    drop = along("z", [(8.0, 0.0), (11.2, LOW)])
    R("02", "SERVING HATCHES", rect(-1.5, 5.5, 1.5, 27.5), 3.0, roof=plus(across("z", 0, [(-1.5, 2.45), (-0.85, 3.0), (0.85, 3.0), (1.5, 2.45)]), drop), ground=drop, wall=[(None, "steel", "#4a86a0")], floor=("hex", "#4a8c98"), ceil=("steel", "#3f6f90"), light="#c0fff4", level=0.8, amb=("#2a5aa0", 0.40), step=1.0, hero="six lit hatches with shadows of cooks behind them")
    o3 = cut(-6.5, 28, 6.5, 44, dict(a=0.9, b=0.9))
    R("03", "THE PASS", o3, 5.0, y=LOW, roof=cove(o3, 3.9, 5.0, 1.6), wall=[(1.1, "steel", "#8a98a8"), (None, "gloss", "#c86a5a")], floor=("hex", "#a08a90"), ceil=("hood", "#5a5a78"), light="#ffcc88", level=0.8, amb=("#3f4f98", 0.40), step=1.4, hero="the pass glows under a row of heat lamps")
    R("04", "MEAT LOCKER", rect(7, 38.25, 33, 41.75), 4.0, y=LOW, roof=across("x", 40, [(-1.75, 3.05), (-1.0, 4.0), (1.0, 4.0), (1.75, 3.05)]), wall=("frost", "#7fa8d8"), floor=("steel", "#7f98c0"), ceil=("steel", "#5f7fb8"), light="#98d8ff", level=0.45, amb=("#2f58b8", 0.40), step=1.0, hero="fog, rails and hanging meat; one hook hangs empty")
    k.rooms["04"].boxes = [(7, 38.25, 33, 41.75), (15, 41.75, 17, 43.0), (25, 41.75, 27, 43.0), (21, 37.0, 23, 38.25), (28, 37.0, 30, 38.25)]
    o5 = cut(33.5, 32.5, 48.5, 47.5, dict(a=1.2, b=1.2, c=5.3, d=1.0))
    R("05", "WALK-IN", o5, 5.0, y=LOW, roof=cove(o5, 3.5, 5.0, 2.6), wall=("frost", "#6a98d0"), floor=("frost", "#a8d8f0"), ceil=("frost", "#5a6ac8"), light="#b0f0ff", level=0.8, amb=("#5a48d0", 0.40), step=1.5, hero="an igloo of fridges round a block of ice in white light")
    R("06", "SUSHI LINE", rect(39, -12, 43, 32), 4.0, y=LOW, roof=across("z", 41, [(-2, 2.95), (0, 4.0), (2, 2.95)]), wall=[(1.05, "slatwood", "#6a3a3a"), (None, "slatwood", "#d8784a")], floor=("planks", "#74688e"), ceil=("slatwood", "#5a3a6a"), light="#ffb890", level=0.8, amb=("#4a3aa8", 0.46), step=1.0, hero="forty meters of belts, lanterns and cloth, a gong at the end")
    o7 = cut(33.5, -27.5, 48.5, -12.5, 2.2)
    R("07", "THE DOJO", o7, 6.0, y=LOW, roof=cone(41, -20, 1.0, 6.0, 7.5, 4.95, 8), wall=[(0.9, "slatwood", "#4a2f48"), (None, "shoji", "#a88aa0")], floor=("tatami", "#a89a78"), ceil=("slatwood", "#4a3460"), light="#ffe0a0", level=0.8, amb=("#3a34b0", 0.44), step=1.5, hero="a paper moon as big as a truck")
    R("08", "DISH PIT", rect(19, -29, 33, -11), 4.5, y=LOW, roof=vault("z", 26, 7.0, 2.9, 4.5, 8), wall=[(None, "gloss", "#4f98b0")], floor=("gloss", "#4a8898"), ceil=("caustic", "#4fa8c0"), light="#98ffb8", level=0.65, amb=("#2f4aa8", 0.42), step=1.5, hero="a drowned scullery, the light comes out of the drains")
    o9 = cut(-11.5, -32, 18.5, -8, dict(a=1.8, d=1.8))
    R("09", "DINING HALL", o9, 9.0, y=LOW, roof=vault("x", -20, 12.0, 5.6, 9.0, 10), ground=plus(bump(-13.0, -23.5, -8.6, -16.5, 0.2), bump(-13.0, -23.1, -9.0, -16.9, 0.2)), wall=[(1.2, "panel", "#8a4a38"), (None, "velvet", "#c03048")], floor=("marble", "#f0d8b0"), ceil=("panel", "#3a62a8"), light="#ffdc90", level=0.85, amb=("#5a34a0", 0.42), step=1.8, hero="gold, velvet, two walls of aquarium and a stage")
    R("10", "DUMBWAITER", rect(-20, -22, -12, -18), 4.0, y=UPPER, wall=[(None, "pad", "#c8803a")], floor=("steel", "#a09088"), ceil=("steel", "#7a6a70"), light="#ffc080", level=0.8, amb=("#4a4a88", 0.44), step=1.0, hero="a padded lift that somebody has bitten")
    R("11", "HOT LINE", rect(-52.5, -22.5, -20.5, -17.5), 4.0, y=UPPER, roof=across("x", -20, [(-2.5, 2.95), (-1.3, 4.0), (1.3, 4.0), (2.5, 2.95)]), wall=("hood", "#c86a3a"), floor=("hood", "#6a4a48"), ceil=("hood", "#8a4a48"), light="#ff8040", level=0.8, amb=("#4a3488", 0.42), step=1.0, hero="a street of ranges that breathes fire")
    o12 = cut(-69, -28, -53, -12, 3.0)
    R("12", "PREP LAB", o12, 6.0, y=UPPER, roof=cone(-61, -20, 3.2, 6.0, 8.0, 4.2, 8), wall=[(1.1, "gloss", "#ff8ac0"), (None, "gloss", "#c8e8e0")], floor=("hex", "#a8d0cc"), ceil=("steel", "#7ab0b8"), light="#e0fff0", level=0.8, amb=("#4a58c0", 0.42), step=1.6, hero="a white laboratory of taste, everything in jars")
    R("13", "THE POT", ngon(*C13, 15.0 / math.cos(math.pi / 16), 16, 11.25), 14.0, y=UPPER, roof=cone(*C13, 3.5, 14.0, 15.0, 8.6, 16, 0.0), wall=[(4.2, "brick", "#c0583a"), (None, "cake", "#f0c8a0")], floor=("hex", "#c89078"), ceil=("cake", "#a86a88"), light="#ff9a60", level=0.8, amb=("#4a34b0", 0.42), step=2.0, hero="a cathedral of cake and ovens round one pot")
    for d in PLAN["doors"]:                                                  # doors exactly as planned; the floor finds their height
        k.door(d["a"], d["b"], d["at"][0], d["at"][2], d["yaw"], w=d["w"], h=d["h"], kind=d["kind"], look=("steel", {"09": "#c89040", "13": "#c8703a"}.get(d["b"], "#8898a8")))
    # niches and windows
    k.recess("01", 0.0, -5.0, 0, 2.6, 2.8, 1.4, look=("steel", "#7a8a94"), back=("steel", "#5a6a74")); k.recess("01", -5.0, -1.0, 90, 2.6, 3.0, 1.6, look=("slatwood", "#7a4a58"), back=("slatwood", "#5a3448"), floor=("planks", "#6a4a50"))
    for x, z, yaw in HATCH:
        k.recess("02", x, z, yaw, 1.3, 1.1, 1.0, 0.95, look=("steel", "#e8683a"), back=("steel", "#c8502e"))
    k.rooms["02"].boxes = [(-1.5, 5.5, 1.5, 27.5)] + [(min(x, x * 5 / 3), z - 0.65, max(x, x * 5 / 3), z + 0.65) for x, z, _ in HATCH]
    k.nook("03", -6.5, 30.4, 90, "cleaver", look=("steel", "#c84a3a"), color="#fff0c8", w=2.2, h=2.6, depth=1.3)
    k.recess("05", 46.55, 44.15, 225, 1.5, 3.1, 1.2, look=("steel", "#a8c8d8"), back=("frost", "#6a98c8"), floor=("steel", "#a8c8d8"))
    k.window("08", "09", 18.75, -14.6, 270, 3.4, 1.3, 1.15, look=("steel", "#c89040"))
    for x, w in ((4.0, 3.0), (-2.6, 3.0), (10.6, 3.0)):                      # aquariums: glass in front, light behind
        for z, yaw in ((-8.0, 180), (-32.0, 0)):
            if not (x > 9 and z > -10):
                k.recess("09", x, z, yaw, w, 3.6, 0.9, 1.3, form="arch", rise=1.2, look=("steel", "#2f8a98"), back=("steel", "#1f5a78"))
    for z, yaw in ((-18.0, 180), (-22.0, 0)):
        k.recess("10", -14.0, z, yaw, 2.6, 0.3, 0.8, 1.5, look=("steel", "#3a3a48"), back=("steel", "#22222c"))
    for x0, x1 in ((-33.0, -23.6), (-45.6, -37.6)):
        for z, yaw in ((-17.5, 180), (-22.5, 0)):
            k.recess("11", (x0 + x1) / 2 if z < -20 or x0 < -40 else -26.1, z, yaw, x1 - x0 if z < -20 or x0 < -40 else 5.0, 2.3, 0.6, look=("steel", "#b87050"), back=("gloss", "#e8b8a0"))
    k.recess("11", -29.9, -17.5, 180, 0.7, 0.6, 0.45, 0.35, look=("brick", "#a04a38")); k.nook("11", -36.0, -22.5, 0, "hotsauce", look=("gloss", "#e8503a"), color="#fff0c8", w=2.4, h=2.6, depth=1.3)
    for x, z, yaw in NICHES12:
        k.recess("12", x, z, yaw, 1.5, 2.9, 0.9, 0.35, look=("steel", "#c8e8dc"), back=("steel", "#a8d8c8"))
    k.recess("13", C13[0], 19.0, 180, 3.6, 3.6, 2.2, form="arch", rise=1.5, look=("steel", "#d88a4a"), back=("steel", "#8a4a5a"))


# =============================================================================================== marks
LOOSE = {"01 clerk", "05 fridge", "05 block", "13 boss", "13 bass"}


def put(k, key, more=()):
    """Every mark of the plan at its place; heights count from the floor under it. more: marks the kit wants and the plan has not."""
    k.into(key)
    for n, (x, y, z, yaw) in PLAN["marks"][key].items():
        if n in k.cur.marks:
            continue
        if y > 0 and not (key == "09" and n in ("stage", "exit")):
            k.mark(n, x, z, yaw, y=y + (k.gy(x, z) if key != "13" else 0.0) if not n.startswith("high") else None, up=2.0 if n.startswith("high") else None)
        else:
            k.mark(n, x, z, yaw, loose="%s %s" % (key, n) in LOOSE)
    for n, x, z, yaw in more:
        k.mark(n, x, z, yaw)


# =============================================================================================== pieces this floor is made of
paint.pp.STUFF.update(copper=("#d8743a", "plain"), gold=("#e8a82e", "plain"), ice=("#a8e4ff", "plain"), snow=("#eaf8ff", "plain"), indigo=("#3a3f98", "plain"), tomato=("#e04a34", "plain"), mint=("#a8e8d0", "plain"), choc=("#6a3a34", "plain"), cream=("#fff0dc", "plain"))
cyl, tor, box, sph = mf.cylinder, mf.torus, mf.box, mf.sphere
WARM, TEAL, ORANGE, CYAN, VIOLET, LIME, GOLDEN = "#ffb050", "#6fe8e0", "#ff8a34", "#8fe8ff", "#7a5af0", "#a8ff7a", "#ffcf6a"


def lathe(profile, seg=12, cap_ends=False, both=False):
    """Turned things. Every step of the profile keeps its own edge, so sharp profiles stay whole. both: thin sheet, seen from inside too."""
    a = np.radians(np.linspace(0, 360, seg + 1)); S, C = np.sin(a), np.cos(a); P, N, UV, I = [], [], [], []; q = [(float(r), float(y)) for r, y in profile]; R = max(r for r, _ in q); run = 0.0; o = 1 if q[-1][1] >= q[0][1] else -1
    for (r0, y0), (r1, y1) in zip(q[:-1], q[1:]):
        L = math.hypot(r1 - r0, y1 - y0)
        if L < 1e-6:
            continue
        nr, ny = (y1 - y0) / L * o, -(r1 - r0) / L * o
        for s in ((1, -1) if both else (1,)):
            b = len(P); g = 0.0 if s > 0 else -0.006; P += [((r + g * nr) * sn, y + g * ny, (r + g * nr) * cs) for r, y in ((r0, y0), (r1, y1)) for sn, cs in zip(S, C)]; N += [(s * nr * sn, s * ny, s * nr * cs) for _ in (0, 1) for sn, cs in zip(S, C)]; UV += [(t * R, v) for v in (run, run + L) for t in a]
            for j in range(seg):
                for t, thin in (((b + j, b + j + 1, b + seg + 2 + j), r0 < 1e-6), ((b + j, b + seg + 2 + j, b + seg + 1 + j), r1 < 1e-6)):
                    if not thin:
                        I.append(t if s * o > 0 else t[::-1])
        run += L
    m = mf.Mesh(np.array(P), np.array(I), np.array(N), np.array(UV))
    for (r, y), up in ((q[0], -o), (q[-1], o)) if cap_ends else ():
        if r > 1e-6:
            e = mf.disc(r, seg); m.merge((e if up > 0 else e.flip() or e).move(0, y, 0))
    return m


def turned(m):
    """The same thing, seen from the other side."""
    return m.flip() or m


def drape(k, a, b, h, *rest, **kw):
    """Cloth with two good sides."""
    n = {q: len(v) for q, v in k.bins.items()}; k.curtain(a, b, h, *rest, **kw)
    for q in [q for q in k.bins if q[0] == "trim" and len(k.bins[q]) > n.get(q, 0)]:
        k.bins.setdefault(("cloth",) + q[1:], []).extend(k.bins[q][n.get(q, 0):]); del k.bins[q][n.get(q, 0):]


def skin(k, mesh, look, collide=None):
    """A free mesh with a room surface: light and shadow fall on it as on a wall."""
    k._skin(mesh if k.M is None else mesh.transform(k.M), look, k.cur, collide=collide)


def patch(a, b, c, d, away, step=1.2):
    """A gridded four-cornered sheet (a, b below, c, d above); its face looks away from the point `away`."""
    a, b, c, d = (np.asarray(q, float) for q in (a, b, c, d)); L, H = max(np.linalg.norm(b - a), np.linalg.norm(c - d)), max(np.linalg.norm(d - a), np.linalg.norm(c - b)); m, n = max(1, int(round(L / step))), max(1, int(round(H / step))); P, UV = [], []
    for i in range(m + 1):
        for j in range(n + 1):
            u, v = i / m, j / n; P.append((a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v); UV.append(((u - 0.5) * L, v * H))
    P = np.array(P); I = np.array([t for i in range(m) for j in range(n) for q in [i * (n + 1) + j] for t in ((q, q + n + 1, q + n + 2), (q, q + n + 2, q + 1))]); N = unit(np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]])); s = 1 if N @ (P.mean(0) - np.asarray(away, float)) > 0 else -1
    return mf.Mesh(P, I if s > 0 else I[:, ::-1], np.tile(N * s, (len(P), 1)), np.array(UV))


def hoodbox(k, lo, hi, y0, y1, band, look, lip, under, skip=()):
    """An extractor hood: a straight lip, four slanted sides, a filter below. lo, hi: (x0, z0, x1, z1) of its mouth and of its neck."""
    (a, b, c, d), (e, f, g, h), t = lo, hi, y0 + band; mid = ((a + c) / 2, y0, (b + d) / 2); k.mass(a, y0, b, c, t, d, lip, None, under, solid=False, skip=("+y",) + tuple(skip), under=True)
    for n, q in (("-z", ((a, t, b), (c, t, b), (g, y1, f), (e, y1, f))), ("+z", ((a, t, d), (c, t, d), (g, y1, h), (e, y1, h))), ("-x", ((a, t, b), (a, t, d), (e, y1, h), (e, y1, f))), ("+x", ((c, t, b), (c, t, d), (g, y1, h), (g, y1, f)))):
        if n not in skip:
            skin(k, patch(*q, mid), look)


def disk(k, c, r0, r1, look, y=0.012, n=32, a0=0.0, a1=360.0):
    """A flat ring laid into the floor: no step, nothing to stumble over."""
    m = max(1, int(round((r1 - r0) / 1.4))); A = np.radians(np.linspace(a0, a1, n + 1)); Rr = np.linspace(r0, r1, m + 1); P = np.array([(c[0] + r * math.sin(a), y, c[1] + r * math.cos(a)) for a in A for r in Rr]); I = np.array([t for i in range(n) for j in range(m) for q in [i * (m + 1) + j] for t in ((q, q + 1, q + m + 2), (q, q + m + 2, q + m + 1))])
    f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); I = I[np.linalg.norm(f, axis=1) > 1e-9]; f = np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]]); skin(k, mf.Mesh(P, I if f[1] > 0 else I[:, ::-1], np.tile([0, 1.0, 0], (len(P), 1)), P[:, [0, 2]]), look)


def carpet(k, x0, z0, x1, z1, look, y=0.012, step=1.2):
    """A flat piece of another floor."""
    k.mass(x0, y - 0.02, z0, x1, y, z1, look, look, solid=False, skip=("+x", "-x", "+z", "-z"), step=step)


def lit(k, c, n, w, h, color, e=1.0, up=(0, 1, 0)):
    """A flat thing that shines by itself."""
    k.quad("glow", c, n, w, h, up, tint=rgb(color) * e)


def portal(k, x, z, yaw, w, h, tint="#8898a8", sign=None, lamp=None, power=2.4, size=0.62):
    """The frame of a doorway on this room's side: two posts with bolts, a lintel, and over it a picture of what comes next. yaw looks into the room."""
    with k.here(x, z, yaw, k.gy(x, z)):
        for s in (-1, 1):
            k.P(box(0.20, h + 0.02, 0.13).move(s * (w / 2 + 0.12), 0, 0.065), tint); k.P(box(0.30, 0.26, 0.17).move(s * (w / 2 + 0.12), 0, 0.085), "#4a4560")
        k.P(box(w + 0.64, 0.22, 0.18).move(0, h + 0.02, 0.09), tint)
        if sign:
            k.poster(sign, (0, h + 0.30 + size / 2, 0.02), (0, 0, 1), size, size)
        if lamp:
            for s in (-1, 1):
                k.cage_lamp((s * (w / 2 + 0.12), h + 0.50, 0.0), (0, 0, 1), lamp, power / 2, 6.0, 0.72)


def pot(k, x, y, z, r, h, tint="#98a6b4", lid=None, turn=0.0, seg=10):
    """A cooking pot; lid: a cymbal lies on it, as is the custom here."""
    k.inked(lathe([(r, 0.0), (r, h)], seg, both=not lid).move(x, y, z), rgb(tint)); k.inked(tor(r, 0.022 + r * 0.03, seg, 3).move(x, y + h, z), rgb(tint) * 1.1)
    for s in (0, math.pi):
        a = turn + s; k.T("black", box(0.05, 0.035, r * 0.5).rotate(y=-math.degrees(a)).move(x + (r + 0.03) * math.cos(a), y + h * 0.72, z + (r + 0.03) * math.sin(a)))
    if lid:
        k.inked(lathe([(r * 1.25, 0.0), (r * 0.36, 0.05), (r * 0.30, 0.10), (0.0, 0.12)], seg).move(x, y + h + 0.02, z), rgb(lid)); k.T("black", octa((x, y + h + 0.17, z), 0.035))
    else:
        k.inked(mf.disc(r * 0.96, seg).move(x, y + h * 0.86, z), rgb("#5a3040"))


def pan_(k, r=0.24, tint="#4a4560", handle=0.42):
    """A frying pan lying at the origin, its handle along +z."""
    k.inked(lathe([(r * 0.78, 0.0), (r, 0.055)], 11, both=True), rgb(tint)); k.inked(mf.disc(r * 0.80, 11).move(0, 0.012, 0), rgb(tint) * 1.35); k.inked(turned(mf.disc(r * 0.80, 11)), rgb(tint)); k.T("wood", box(0.045, 0.03, handle).move(0, 0.035, r + handle / 2 - 0.02))


def fire(k, x, y, z, r, color="#5ab8ff", n=8, h=0.05, core=None):
    """A ring of small flames."""
    for i in range(n):
        a = i * 2 * math.pi / n; p = (x + r * math.cos(a), y + h * 0.5, z + r * math.sin(a)); k.glow(octa(p, h * 0.36, h), color if i % 2 or core is None else core, 1.2)


def cymbal(k, p, n, r=0.3, tint="#f2c23a"):
    """A cymbal on the wall."""
    M = frame(np.asarray(p, float), unit(np.asarray(n, float))); k.inked(lathe([(r, 0.0), (r * 0.30, 0.03), (r * 0.24, 0.07), (0.0, 0.09)], 13).rotate(x=90).transform(M), rgb(tint)); k.T("black", octa(np.asarray(p, float) + unit(np.asarray(n, float)) * 0.10, 0.03))


def tuba(k, s=1.0, tint="#f2b632"):
    """Stands on its bell's far end; the bell looks up."""
    c = rgb(tint); k.inked(lathe([(0.045 * s, 0.10 * s), (0.07 * s, 0.45 * s), (0.12 * s, 0.75 * s), (0.20 * s, 0.93 * s), (0.36 * s, 1.05 * s)], 12, both=True), c); k.inked(mf.disc(0.21 * s, 12).move(0, 0.95 * s, 0), rgb("#5a3412"))
    for r, y, z in ((0.20, 0.30, 0.03), (0.15, 0.32, 0.09)):
        k.inked(tor(r * s, 0.035 * s, 14, 5).rotate(x=90).move(-0.12 * s, y * s, z * s), c)
    [k.T("steel", cyl(0.028 * s, 0.24 * s, 6).move((-0.20 + 0.07 * i) * s, 0.26 * s, 0.14 * s)) for i in range(3)]


def trumpet(k, s=1.0, tint="#f2b632"):
    """Lies along +x at the origin, bell at the far end."""
    c = rgb(tint); k.inked(lathe([(0.018 * s, 0.0), (0.02 * s, 0.42 * s), (0.045 * s, 0.52 * s), (0.11 * s, 0.60 * s)], 9, both=True).rotate(z=-90), c); k.inked(tor(0.055 * s, 0.013 * s, 12, 4).rotate(x=90).move(0.25 * s, -0.05 * s, 0), c); [k.T("steel", cyl(0.013 * s, 0.13 * s, 5).move((0.20 + 0.05 * i) * s, -0.04 * s, 0)) for i in range(3)]


def flask(k, x, y, z, color, h=0.30):
    """A bottle with a pale label."""
    k.inked(lathe([(0.13 * h, 0.0), (0.13 * h, 0.58 * h), (0.045 * h, 0.78 * h), (0.045 * h, h)], 7, cap_ends=False).move(x, y, z), color); k.inked(lathe([(0.135 * h, 0.18 * h), (0.135 * h, 0.44 * h)], 7, cap_ends=False).move(x, y, z), rgb("#fff0dc"))


def axe(k, tint, body="round", s=1.0, bass=False):
    """A guitar, lying along +y with its face to +z, lower end at the origin. s: its length in units of 1.1 m."""
    pts = np.array(k._BODY if body == "round" else k._BOLT) * s; m = mf.prism([(float(a), float(b)) for a, b in pts], 0.075 * s).rotate(x=-90); lo, hi = m.bounds(); k.inked(m.move(0, 0.24 * s, -(lo[2] + hi[2]) / 2), rgb(tint)); L = 0.62 * s * (1.25 if bass else 1.0); y0 = 0.32 * s; f = 0.040 * s
    k.T("choc", box(0.066 * s, L, 0.034 * s).move(0, y0, 0.030 * s)); k.T("choc", box(0.13 * s, 0.17 * s, 0.03 * s).move(0.012 * s, y0 + L, 0.022 * s), tint); k.inked(k._disc(np.array([0, 0.27 * s, f + 0.004]), (0, 0, 1), 0.072 * s, 10), rgb("#37314a")); k.T("black", box(0.12 * s, 0.035 * s, 0.02 * s).move(0, 0.10 * s, f))
    [k.P(box(0.008 * s, y0 + L - 0.10 * s, 0.004).move(u * s, 0.11 * s, 0.054 * s), "#fff0dc") for u in (-0.016, 0.0, 0.016)]; [k.T("steel", octa((e * 0.078 * s, y0 + L + 0.045 * s + 0.05 * s * j, 0.022 * s), 0.016 * s)) for e in (-1, 1) for j in range(2)]


def guitar_(k, x, y, z, yaw, tint, roll=0.0, s=1.0, bass=False, tag=True, pitch=0.0):
    """A confiscated guitar, hung by its neck; a red tag says why."""
    with k.here(x, z, yaw, y, pitch, roll):
        axe(k, tint, "bolt" if tint in ("#4a8fe0", "#5a4af0", "#a8e84a", "#f2b632") else "round", s, bass)
        if tag:
            k.card("nomusic", (0.13 * s, 0.62 * s, 0.05), (0, 0, 1), 0.17, 0.17, spin=12)


def apron(k, spot="splat:0", tint="#fff6e8"):
    """Hangs from the origin on a hanger."""
    k.T("steel", rod((0, 0, 0), (0, -0.16, 0), 0.012)); k.T("steel", rod((-0.17, -0.17, 0), (0.17, -0.17, 0), 0.016)); [k.T("black", rod((s * 0.13, -0.18, 0), (s * 0.10, -0.42, 0), 0.010)) for s in (-1, 1)]
    with k.here(0, 0, 0, -1.22):
        drape(k, (-0.27, 0, 0), (0.27, 0, 0), 0.56, tint, 5.0, 0.022); k.T("tomato", rod((-0.28, 0.55, 0), (0.28, 0.55, 0), 0.022)); drape(k, (-0.14, 0.55, 0), (0.14, 0.55, 0), 0.30, tint, 7.0, 0.016)
    for s in (-1, 1):
        k.paint(spot, (0.06 * s, -0.86, 0.04 * s), (0, 0, s), 0.30, 40 * s)


def icicle(k, x, y, z, L, r=0.05, tint="#d8f4ff"):
    k.inked(lathe([(0.0, -L), (r, 0.0)], 5, cap_ends=False).move(x, y, z), rgb(tint))


def lantern(k, x, y, z, top, color="#ff9a4a", s=1.0, power=5.0, reach=8.0, mark=None):
    """A paper lantern: a glowing barrel with black hoops."""
    c = rgb(color); m = lathe([(0.15 * s, -0.36 * s), (0.27 * s, -0.20 * s), (0.31 * s, 0.0), (0.27 * s, 0.20 * s), (0.15 * s, 0.36 * s)], 10, cap_ends=False); t = np.abs(m.P[:, 1]) / (0.36 * s); m.C[:, :3] = (c * (1.18 - 0.42 * t)[:, None]); k.B("glow", m.move(x, y, z))
    for v, r in ((-0.36, 0.17), (0.36, 0.17)):
        k.T("black", cyl(r * s, 0.05 * s, 9).move(x, y + v * s - 0.025 * s, z))
    for v, r in ((-0.20, 0.275), (0.0, 0.315), (0.20, 0.275)):
        k.T("black", tor(r * s, 0.010 * s, 10, 3).move(x, y + v * s, z))
    k.T("black", rod((x, y + 0.36 * s, z), (x, top, z), 0.012)); k.T("tomato", rod((x, y - 0.38 * s, z), (x, y - 0.62 * s, z), 0.025 * s)); k.halo((x, y, z), 0.85 * s, color, 0.26)
    if power:
        k.lamp((x, y - 0.5 * s, z), color, power, reach)


def plates(k, x, z, h, r=0.17, y=0.0, lean=0.0, seed=0, tint="#fff6ea"):
    """A tower of plates; a record or two between them."""
    n = max(2, int(h / 0.20)); g = np.random.default_rng(seed); k.block((x, y + h / 2, z), (r * 1.7, h, r * 1.7), "glass plates") if h > 1.0 else None; dy = h / n
    for i in range(n):
        q = float(g.uniform(0.9, 1.08)) * r; c = "#2b2440" if g.random() < 0.16 else tint; k.inked(lathe([(q * 0.52, 0.0), (q, dy * 0.72), (q * 0.52, dy)] if i < n - 1 else [(q * 0.52, 0.0), (q, dy * 0.72), (0.0, dy * 0.78)], 8).move(x + lean * (i * dy / 0.2) ** 2 * 0.004 + float(g.uniform(-0.014, 0.014)), y + i * dy, z), rgb(c) * (1.0 if i % 3 else 0.88))


def shoji_win(k, x, y, z, yaw, w, h, color="#ffd48a", who=None, power=2.0):
    """A paper window: evening light, bamboo, and somebody at work behind it."""
    with k.here(x, z, yaw, y):
        lit(k, (0, h / 4, 0.012), (0, 0, 1), w, h / 2, color, 0.80); lit(k, (0, -h / 8, 0.012), (0, 0, 1), w, h / 4, color, 0.90); lit(k, (0, -3 * h / 8, 0.012), (0, 0, 1), w, h / 4, color, 1.0)
        k.paint("bamboo", (w * 0.36, 0, 0.0), (0, 0, 1), h, tint=0.9, off=0.036)
        if who:
            k.paint(who, (-w * 0.17, -0.04, 0.0), (0, 0, 1), h * 0.94, off=0.036)
        else:
            k.paint("bamboo", (-w * 0.33, 0, 0.0), (0, 0, 1), h, tint=0.9, off=0.036)
        for i in range(1, 4):
            k.T("black", box(0.035, h, 0.02).move(-w / 2 + w * i / 4, -h / 2, 0.05))
        [k.T("black", box(w, 0.03, 0.02).move(0, v * h - 0.015, 0.05)) for v in (-0.17, 0.17)]; k.T("wood", box(w + 0.14, 0.08, 0.07).move(0, h / 2, 0.03), "#5a2f2a"); k.T("wood", box(w + 0.14, 0.08, 0.07).move(0, -h / 2 - 0.08, 0.03), "#5a2f2a"); [k.T("wood", box(0.08, h, 0.07).move(s * (w / 2 + 0.03), -h / 2, 0.03), "#5a2f2a") for s in (-1, 1)]
        if power:
            k.lamp((0, 0, 0.8), color, power, 5.0)


def fridge(k, q=0, w=1.3, h=2.7, d=0.45, solid=True):
    """An honest fridge, its back at the origin, looking along +z."""
    k.bx("white", w - 0.03, h - 0.08, d, 0, 0.08, d / 2, (0.86, 1.0, 1.08) if q == 0 else (1.02, 0.94, 1.04)); k.card("fridge:%d" % q, (0, h / 2 + 0.04, d), (0, 0, 1), w - 0.10, h - 0.16, off=0.012); k.bx("black", w - 0.14, 0.08, d - 0.08, 0, 0, d / 2)
    if solid:
        k.block((0, h / 2, d / 2), (w, h, d), "metal fridge")


def tentacle(k, pts, r0, r1, tint="#e04a34", cups=0, side=(0, 1, 0), seg=7):
    """An arm of the chef along points."""
    P = np.asarray(paint.smooth(np.asarray(pts, float)[:, :3], 4, False)) if len(pts) > 3 else np.asarray(pts, float); n = len(P); R_ = np.linspace(r0, r1, n); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T, [0.31, 0.2, 0.93]); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(T, u); a = np.arange(seg) * 2 * math.pi / seg
    V = np.concatenate([P[i] + R_[i] * (np.cos(a)[:, None] * u[i] + np.sin(a)[:, None] * v[i]) for i in range(n)] + [P[-1:] + T[-1:] * R_[-1]]); N = np.concatenate([np.cos(a)[:, None] * u[i] + np.sin(a)[:, None] * v[i] for i in range(n)] + [T[-1:]]); I = [t for i in range(n - 1) for j in range(seg) for p, q in [(i * seg + j, i * seg + (j + 1) % seg)] for t in ((p, p + seg, q + seg), (p, q + seg, q))] + [((n - 1) * seg + j, n * seg, (n - 1) * seg + (j + 1) % seg) for j in range(seg)]
    I = np.array(I); f = np.cross(V[I[0, 1]] - V[I[0, 0]], V[I[0, 2]] - V[I[0, 0]]); I = I if f @ N[I[0, 0]] > 0 else I[:, ::-1]; k.inked(mf.Mesh(V, I, N, np.zeros((len(V), 2))), rgb(tint), "soft")
    for i in np.linspace(1, n - 2, cups).astype(int) if cups else ():
        s = unit(np.asarray(side, float) - T[i] * float(np.asarray(side, float) @ T[i])); k.inked(k._disc(P[i] + s * R_[i] * 1.03, s, R_[i] * 0.42, 7), rgb("#ffb09a"))


# =============================================================================================== rooms
def r01(k):
    k.into("01"); portal(k, 0, 5.0, 180, 2.2, 2.4, "#e8a84a", "ticket")
    # the stove line: four pans on blue fire, a hood, a rail where cymbals hang between the pans
    k.mass(4.0, 0, -2.4, 5.0, 0.88, 3.7, ("steel", "#c8d4d8"), name="metal stove"); k.mass(3.93, 0.88, -2.47, 5.0, 0.95, 3.77, ("steel", "#7a8898"), solid=False, under=True)
    for z in (-1.38, 0.65, 2.68):
        k.card("range", (4.0, 0.45, z), (-1, 0, 0), 1.98, 0.84)
    for i, z in enumerate((-1.6, -0.1, 1.4, 2.9)):
        fire(k, 4.45, 0.955, z, 0.15, "#4ab0ff", 8, 0.07, "#a8e0ff"); k.lamp((4.3, 1.25, z), "#5ab0ff", 1.1, 3.0)
        with k.here(4.45, z, 270 + (-12, 10, -6, 14)[i], 0.985):
            pan_(k, 0.25)
    hoodbox(k, (4.05, -2.6, 5.0, 3.9), (4.55, -1.8, 5.0, 3.1), 2.32, 3.28, 0.16, ("steel", "#a8bcc4"), ("steel", "#d8a45a"), ("steel", "#4a5464"), skip=("+x",)); k.lamp((4.0, 2.1, -1.0), WARM, 7.0, 6.0); k.lamp((4.0, 2.1, 2.2), WARM, 7.0, 6.0); lit(k, (4.45, 2.31, -0.9), (0, -1, 0), 0.16, 1.6, "#ffe0a8", 1.1, (0, 0, 1)); lit(k, (4.45, 2.31, 2.2), (0, -1, 0), 0.16, 1.6, "#ffe0a8", 1.1, (0, 0, 1))
    k.T("brass", rod((4.0, 2.26, -2.5), (4.0, 2.26, 3.8), 0.028))
    for i, z in enumerate(np.linspace(-2.2, 3.5, 11)):
        k.T("black", rod((4.0, 2.26, z), (4.0, 2.10, z), 0.010))
        if i % 3 == 1:
            cymbal(k, (4.0, 1.92, z), (-1, 0, 0.15), 0.19)
        elif i % 3 == 0:
            with k.here(4.0, z, 90 + (i * 13) % 25, 1.86, 90, 0):
                pan_(k, 0.17, ("#4a4560", "#b8623a")[i % 2], 0.26)
        else:
            k.T("steel", rod((4.0, 2.10, z), (4.0, 1.74, z), 0.014)); k.T("steel", sph(0.06, 7, 4).move(4.0, 1.70, z))
    # the coat check: a counter, a dark room full of other people's things
    k.mass(-5.25, 0, -2.3, -4.86, 1.03, 0.3, ("slatwood", "#c8784a"), name="wood counter"); k.mass(-5.30, 1.03, -2.42, -4.74, 1.10, 0.42, ("planks", "#e8a860"), solid=False, under=True); k.block((-5.1, 2.0, -1.0), (0.12, 1.9, 2.6), "metal window", "player")
    [k.T("brass", box(0.10, 3.06, 0.12).move(-4.95, 0, s)) for s in (-2.36, 0.36)]; k.T("brass", box(0.12, 0.14, 2.96).move(-4.94, 3.0, -1.0))
    with k.here(-6.32, -1.0, 90):
        k.clothes_rack(2.4, 1.95, 5)
    k.mass(-6.6, 2.12, -2.3, -6.1, 2.17, 0.3, ("planks", "#a86a4a"), solid=False, under=True); [k.hat(-6.32, 2.17, z, c) for z, c in ((-2.0, "#d8402e"), (-1.55, "#4a8fe0"), (0.05, "#e2a21c"))]
    with k.here(-6.30, -0.65, 80, 2.17):
        tuba(k, 0.72)
    guitar_(k, -5.55, 1.25, -2.27, 0, "#e8502e", -6); guitar_(k, -5.55, 1.25, 0.27, 180, "#4a8fe0", 8); guitar_(k, -6.0, 1.1, 0.27, 180, "#f2b632", -5, 0.9)
    k.lamp((-5.6, 2.7, -1.0), "#b070ff", 7.0, 6.0); k.cage_lamp((-5.5, 2.98, -1.0), (0, -1, 0), "#c890ff", 0.6, 3.0, 0.7)
    # a rail runs out of the window and round the room: aprons go to work on it, instruments go to jail
    loop = [(-4.95, -1.9), (-3.3, -1.9), (-3.3, -3.0), (3.0, -3.0), (3.0, 3.3), (-3.3, 3.3), (-3.3, -0.2), (-4.95, -0.2)]
    for a, b in zip(loop[:-1], loop[1:]):
        k.T("steel", mf.beam((a[0], 3.16, a[1]), (b[0], 3.16, b[1]), 0.07, 0.11), "#d8a45a")
    for x, z, yaw, what in ((-3.3, -2.5, 90, "a0"), (-2.3, -3.0, 0, "guitar"), (-1.45, -3.0, 0, "horn"), (1.5, -3.0, 0, "guitar2"), (2.5, -3.0, 0, "horn"), (3.0, -1.7, 270, "a1"), (3.0, 0.9, 270, "a0"), (3.0, 2.3, 270, "guitar2"), (1.95, 3.3, 180, "a1"), (-1.9, 3.3, 180, "a0"), (-3.3, 2.1, 90, "horn"), (-3.3, 0.9, 90, "a1")):
        with k.here(x, z, yaw, 3.12):
            if what[0] == "a":
                apron(k, "splat:%s" % what[1])
            elif what == "horn":
                k.T("steel", rod((0, 0, 0), (0, -0.30, 0), 0.012))
                with k.here(-0.02, 0, 0, -0.32, 0, -78):
                    trumpet(k, 1.15)
                k.card("nomusic", (0.12, -0.42, 0.03), (0, 0, 1), 0.17, 0.17, spin=-8)
            else:
                k.T("steel", rod((0, 0, 0), (0, -0.12, 0), 0.012)); guitar_(k, 0, -1.22, 0, 0, "#3fbfa8" if what == "guitar" else "#ff5d8f", 0, 0.95)
    # the hook with the pan
    k.poster("poster_pan", (-4.99, 1.6, 2.9), (1, 0, 0), 1.35, 1.35, frame_="brass"); k.bell_lamp(-4.05, 2.72, 2.9, 3.6, WARM, 13.0, 6.0, 0.30, 58, "copper", beam=2.5); disk(k, (-4.05, 2.9), 0.0, 0.62, ("gloss", "#f2b04a"), n=16)
    # clock, the boss on the wall, the law of the house
    k.poster("clock", (-2.15, 1.72, 5.0), (0, 0, -1), 0.72, 0.72); k.card("ticket", (-3.05, 1.66, 5.0), (0, 0, -1), 0.62, 0.62, off=0.03); k.poster("chef", (2.62, 1.92, 5.0), (0, 0, -1), 1.35, 1.35, frame_="gold"); k.poster("medal", (3.72, 1.55, 4.99), (0, 0, -1), 0.44, 0.44, 4); k.poster("nomusic", (-5.0, 2.0, -3.12), (1, 0, 0), 0.95, 0.95)
    # the freight lift you came with
    for i in range(7):
        x = -1.2 + 0.4 * i; k.T("iron", rod((x, 0, -5.03), (x, 2.74, -5.03), 0.024))
        if i < 6:
            for j in range(4):
                k.T("steel", rod((x, 0.12 + 0.66 * j, -5.0), (x + 0.4, 0.12 + 0.66 * (j + 1), -5.0), 0.014)); k.T("steel", rod((x + 0.4, 0.12 + 0.66 * j, -5.0), (x, 0.12 + 0.66 * (j + 1), -5.0), 0.014))
    [k.T("mustard", box(0.16, 2.9, 0.12).move(s * 1.40, 0, -4.95)) for s in (-1, 1)]; k.T("mustard", box(2.96, 0.18, 0.14).move(0, 2.8, -4.94)); k.block((0, 1.4, -5.1), (2.6, 2.8, 0.1), "metal grille"); k.lamp((0, 2.4, -5.7), ORANGE, 5.0, 5.0); lit(k, (0, 2.76, -5.7), (0, -1, 0), 1.4, 0.2, "#ffb870", 1.1, (0, 0, 1)); k.card("fan", (0, 1.6, -6.39), (0, 0, 1), 1.2, 1.2)
    # what walked through here before you
    for x, z, a in ((0.25, -3.6, 0), (-0.25, -2.4, 14), (0.3, -1.1, -12), (-0.2, 0.3, 10), (0.25, 1.7, -6), (-0.15, 2.9, 6)):
        k.paint("step", (x, 0, z), (0, 1, 0), 0.62, a, up=(0, 0, 1), off=0.024)
    k.paint("splat:1", (3.35, 0, 0.7), (0, 1, 0), 0.8, 30, up=(0, 0, 1), off=0.024); k.paint("mouse", (-1.45, 0.17, 4.995), (0, 0, -1), 0.30); k.paint("grease", (4.98, 1.55, 0.65), (-1, 0, 0), 0.5, tint=0.9)
    with k.here(3.72, -3.72, 315):
        k.cartons(1.1, 1.05, 0.62, 3)
    with k.here(-4.5, 1.25, 0):
        k.stand(5, 4, "#3fbfa8")
    k.pipe([(1.0, 3.72, 4.9), (1.0, 3.72, -4.9)], 0.13, "#d8743a", 2.4)
    for x in (-1.5, 2.2):
        k.tube_lamp((x, 3.93, -2.2), (x, 3.93, 2.2), "#d0fff4", 5.0, 8.0)
    put(k, "01", [("item3", -3.0, 0.9, 90)])


def r02(k):
    k.into("02"); g = lambda z: k.gy(0, z); portal(k, 0, 5.5, 0, 2.2, 2.4, "#d8a45a"); portal(k, 0, 27.5, 180, 2.2, 2.5, "#e8603a")                            # noqa: E731
    for i, (x, z, yaw) in enumerate(HATCH):
        with k.here(x, z, yaw, g(z)):
            c = ("#ff9a3a", "#ffb04a", "#ff7a2e")[i % 3]; lit(k, (0, 1.5, -0.985), (0, 0, 1), 1.29, 1.09, c, 0.95); lit(k, (0, 1.12, -0.98), (0, 0, 1), 1.29, 0.33, "#ffd884", 1.0)
            k.paint(("cook:0", "cook:1", "cook:1", "cook:0", "boss", "cook:1")[i], (0, 1.52 if i == 4 else 1.45, -0.97), (0, 0, 1), 1.06 if i == 4 else 1.02, off=0.024); k.paint("steam", (0.40 if i % 2 else -0.42, 1.55, -0.90), (0, 0, 1), 0.8, tint=1.0)
            pot(k, -0.48, 0.95, -0.74, 0.12, 0.17, ("#d8743a", "#98a6b4", "#e04a34")[i % 3], "#f2c23a" if i % 2 else None, 0.0, 8); k.bx("steel", 1.50, 0.05, 0.20, 0, 0.915, 0.05, "#d8e4ea"); [k.bx("steel", 0.09, 1.16, 0.07, s * 0.69, 0.95, 0.03, "#b8c8d0") for s in (-1, 1)]; k.bx("steel", 1.62, 0.30, 0.24, 0, 2.06, 0.11, ("#e0603a", "#e8a23a")[i % 2])
            [k.bx("steel", 1.26, 0.05, 0.035, 0, 1.99 - 0.07 * j, 0.005 - 0.004 * j, "#c8d4dc") for j in range(3)]; k.glow(box(1.0, 0.035, 0.07).move(0, 1.955, -0.24), "#ffb868", 1.3); k.lamp((0, 1.82, -0.30), ORANGE, 2.2, 3.5); k.lamp((0, 1.45, 0.45), "#ff9a3a", 5.5, 5.0); k.halo((0, 1.5, 0.05), 0.95, ORANGE, 0.16, (0, 0, 1))
            carpet(k, -0.75, 0.02, 0.75, 0.95, ("hex", "#e8a060"))
    for z in (8.4, 11.6, 15.0, 18.0, 21.3, 25.3):                            # steel hoops carry the pipes
        y = g(z); q = [(-1.46, 0), (-1.46, 2.43), (-0.83, 2.95), (0.83, 2.95), (1.46, 2.43), (1.46, 0)]
        for a, b in zip(q[:-1], q[1:]):
            k.T("steel", mf.beam((a[0], y + a[1], z), (b[0], y + b[1], z), 0.16, 0.10), "#4f8f98")
    for s, c, r in ((-1, "#d8743a", 0.075), (1, "#e8f0f0", 0.06)):
        k.pipe([(s * 1.22, 2.50 + g(z), z) for z in (5.6, 8.0, 11.2, 27.4)], r, c, 2.6)
    for z0, z1, s in ((8.6, 14.8, 1), (15.2, 21.1, -1), (21.5, 27.3, 1)):    # a string of bulbs crosses from side to side
        k.bulbs((s * 0.95, 2.82 + g(z0), z0), (-s * 0.95, 2.82 + g(z1), z1), 7, "#ffb050", 0.22, 1.2, 4.0, 3)
    for i, (x, z, yaw) in enumerate(HATCH):
        k.paint("grease", (x - np.sign(x) * 0.0, 0.70 + g(z), z), (-np.sign(x), 0, 0), 0.36, tint=0.9, off=0.03); k.paint("steam", (x - np.sign(x) * 0.26, 2.42 + g(z), z + 0.45), (-np.sign(x), 0, 0), 0.55, off=0.03)
    for x, z, a in ((-1.5, 25.0, 0), (1.5, 25.0, 0), (1.5, 14.95, 0), (-1.5, 17.9, 0)):      # shelves no deeper than a hand
        with k.here(x, z, 90 if x < 0 else 270, g(z)):
            k.bx("steel", 0.95, 0.04, 0.19, 0, 1.95, 0.10, "#d8a45a"); [flask(k, u, 1.99, 0.10, rgb(c), 0.26) for u, c in ((-0.36, "#e04a34"), (-0.18, "#a8e84a"), (0.0, "#f2b632"), (0.18, "#5a9ae0"), (0.36, "#ff8ac0"))]
    for x, z in ((-1.5, 10.2), (1.5, 13.4), (-1.5, 16.5), (1.5, 21.55), (-1.5, 21.55), (1.5, 9.9)):
        k.card("ticket", (x, 1.72 + g(z), z), (-np.sign(x), 0, 0), 0.62, 0.62, off=0.02)
    for x, z, c, a in ((-1.5, 7.3, "dish:0", 3), (1.5, 7.3, "dish:1", -2), (-1.5, 8.95 + 0.35, "dish:2", 0), (1.5, 12.35, "medal", 5), (-1.5, 26.2, "nomusic", 0), (1.5, 26.2, "dish:3", -4)):
        k.poster(c, (x, 1.62 + g(z), z), (-np.sign(x), 0, 0), 0.60, 0.60, a, "gold")
    for x, z in ((-1.0, 7.3), (1.0, 7.3), (-1.0, 26.2), (1.0, 26.2)):        # a small lamp for every ancestor
        k.lamp((x, 2.25 + g(z), z), "#ffd890", 5.0, 2.8); k.cage_lamp((x * 1.44, 2.22 + g(z), z), (-np.sign(x), 0, 0), "#ffd890", 0.4, 1.5, 0.6)
    for x, z, c, h, a in ((0.5, 12.7, "splat:0", 0.8, 0), (-0.55, 17.4, "splat:1", 0.7, 80), (0.45, 22.5, "splat:0", 0.9, 160), (-0.3, 9.2, "step", 0.6, 10), (0.2, 14.4, "step", 0.6, -14)):
        k.paint(c, (x, g(z), z), (0, 1, 0), h, a, up=(0, 0, 1), off=0.024)
    k.paint("mouse", (1.495, 0.16 + g(18.0), 18.0), (-1, 0, 0), 0.30); k.paint("knife", (-1.495, 1.5 + g(12.1), 12.1), (1, 0, 0), 0.42, 62)
    for z in (6.9, 13.3, 19.7, 25.9):
        k.tube_lamp((0, 2.93 + g(z), z - 0.55), (0, 2.93 + g(z), z + 0.55), "#8ff4f0", 2.6, 6.0, lamps=1)
    put(k, "02", [("foe4", 0.0, 16.5, 180), ("item3", -0.8, 17.5, 180)])


def r03(k):
    k.into("03"); T = ("steel", "#a8b4c8"); portal(k, 0, 28.0, 0, 2.2, 2.5, "#4fb8c0"); portal(k, 6.5, 40.0, 270, 2.2, 2.6, "#5a8ad8", "icefish:0")
    tabs = ((-3.6, 34.6, -2.4, 40.6), (2.4, 34.6, 3.6, 38.8), (-1.5, 38.6, 1.5, 39.8))
    for x0, z0, x1, z1 in tabs:
        k.mass(x0 + 0.06, 0, z0 + 0.06, x1 - 0.06, 0.97, z1 - 0.06, ("steel", "#5a6480"), solid=False); k.mass(x0, 0.97, z0, x1, 1.05, z1, T, solid=False, under=True); k.block(((x0 + x1) / 2, 0.525, (z0 + z1) / 2), (x1 - x0, 1.05, z1 - z0), "metal table")
    for x, zs in ((-3.6, (35.6, 37.6, 39.6)), (2.4, (35.65, 37.75))):
        for i, z in enumerate(zs):
            k.card("shelfstuff:%d" % (i % 2), (x + 0.06, 0.46, z), (-1, 0, 0), 1.9, 0.88); k.card("shelfstuff:%d" % ((i + 1) % 2), (x + 1.14, 0.46, z), (1, 0, 0), 1.9, 0.88)
    k.card("shelfstuff:0", (0, 0.46, 38.66), (0, 0, -1), 2.8, 0.88); k.card("shelfstuff:1", (0, 0.46, 39.74), (0, 0, 1), 2.8, 0.88)
    pot(k, -3.0, 1.05, 40.1, 0.24, 0.30, "#d8743a", "#f2c23a"); pot(k, 3.05, 1.05, 35.1, 0.22, 0.26, "#e04a34", "#f2c23a"); pot(k, -2.85, 1.05, 35.15, 0.17, 0.20, "#98a6b4"); [k.inked(box(w, 0.035, d).rotate(y=a).move(x, 1.05, z), rgb("#d8a060")) for x, z, w, d, a in ((-3.0, 37.4, 0.7, 0.45, 82), (3.0, 37.4, 0.6, 0.42, 96), (0.3, 39.2, 0.7, 0.42, 6))]; [k.inked(sph(0.07, 7, 4).move(x, 1.14, z), rgb("#e8452e")) for x, z in ((-2.95, 37.2), (-3.1, 37.45), (0.35, 39.25))]
    # the pass: seven copper lamps in a row, plates, his portrait over it
    k.mass(-5.0, 0, 43.06, 5.0, 1.02, 44.0, ("gloss", "#e8e0c8"), name="metal table", solid=False); k.mass(-5.08, 1.02, 42.96, 5.08, 1.10, 44.0, ("steel", "#ffd8a0"), solid=False, under=True); k.block((0, 0.55, 43.5), (10, 1.1, 1.0), "metal table"); k.T("copper", rod((-5.0, 2.95, 43.35), (5.0, 2.95, 43.35), 0.045)); [k.T("copper", rod((x, 2.95, 43.35), (x, 3.9, 43.9), 0.03)) for x in (-5.0, 5.0)]
    for x in np.linspace(-4.35, 4.35, 7):
        k.bell_lamp(x, 2.12, 43.35, 2.95, "#ff9a34", 8.5, 8.0, 0.32, 70, "copper", beam=1.05, spill=0.34)
    for x in (-1.15, 1.15):
        k.card("shelfstuff:1", (x, 1.85, 44.0), (0, 0, -1), 2.2, 1.1, off=0.03); k.bx("steel", 2.3, 0.05, 0.22, x, 1.28, 43.9); k.bx("steel", 2.3, 0.05, 0.22, x, 2.40, 43.9)
    for x in (-3.4, 3.4):                                                    # chutes: plates come out, sometimes eggs
        with k.here(x, 43.62, 180, 1.95, 40):
            k.bx("steel", 0.86, 0.06, 1.5, 0, -0.30, 0, "#c8d4e0"); [k.bx("steel", 0.06, 0.34, 1.5, s * 0.43, -0.28, 0, "#8a98a8") for s in (-1, 1)]
        k.T("black", box(0.98, 0.62, 0.10).move(x, 2.18, 43.93)); k.card("grille", (x, 2.95, 43.98), (0, 0, -1), 0.8, 0.6)
    k.poster("chef", (0, 3.18, 43.98), (0, 0, -1), 1.25, 1.25, frame_="gold"); [k.poster("medal", (s * 1.25, 3.05, 43.98), (0, 0, -1), 0.60, 0.60, 5 * s, "gold") for s in (-1, 1)]; [k.poster("menu:%d" % (s > 0), (s * 5.75, 1.95, 43.98), (0, 0, -1), 0.80, 1.60) for s in (-1, 1)]; [plates(k, x, 43.65, 0.45, 0.14, 1.10, 0, i) for i, x in enumerate((-4.6, -2.35, 2.3, 4.55))]
    # the great hood over the tables
    hoodbox(k, (-4.1, 34.0, 4.1, 41.2), (-2.1, 35.9, 2.1, 39.4), 3.10, 4.98, 0.34, ("hood", "#9a5a6a"), ("hood", "#e8803a"), ("steel", "#3a3450")); [k.paint("grease", (x, 2.98, z), n, 0.55, off=0.03) for x, z, n in ((-2.0, 34.0, (0, 0, -1)), (1.6, 34.0, (0, 0, -1)), (-4.1, 37.6, (-1, 0, 0)), (4.1, 36.6, (1, 0, 0)))]
    for x in (-3.0, 3.0):
        k.tube_lamp((x, 3.10, 35.6), (x, 3.10, 39.4), "#ffb868", 9.0, 7.0)
    k.glow(box(8.0, 0.05, 0.05).move(0, 3.08, 34.06), "#ff8a30", 1.25); k.glow(box(0.05, 0.05, 7.0).move(-4.06, 3.08, 37.6), "#ff8a30", 1.25); k.glow(box(0.05, 0.05, 7.0).move(4.06, 3.08, 37.6), "#ff8a30", 1.25)
    for x in np.linspace(-3.3, 3.3, 5):                                      # red eyes under its rim
        k.bell_lamp(x, 2.62, 34.55, 3.1, "#ff7a2a", 5.0, 6.0, 0.28, 60, "copper", beam=1.9, spill=0.30); k.halo((x, 2.52, 34.35), 0.75, "#ff8a3a", 0.40, (0, 0, -1))
    # jail for instruments: every one has found work
    k.mass(-6.5, 1.25, 32.9, -6.38, 3.25, 41.2, ("slatwood", "#6a4a78"), solid=False, under=True)
    for i, (z, t) in enumerate(((33.6, "#e8502e"), (34.5, "#3fbfa8"), (35.4, "#f2b632"))):
        guitar_(k, -6.30, 1.62, z, 90, t, (-5, 4, -3)[i], 1.15)
        with k.here(-6.24, z, 90, 1.42):                                     # an egg, sliced by the strings
            [k.inked(sph(0.075, 8, 4).scale(1, 1.15, 0.22).move(0, 0.0, 0.03 + 0.045 * j), rgb("#fff6ea")) for j in range(4)]; k.inked(k._disc(np.array([0, 0.0, 0.20]), (0, 0, 1), 0.045, 8), rgb("#ffb52a"))
    with k.here(-6.02, 36.6, 90, 1.55):
        tuba(k, 0.95)
    k.inked(cyl(0.05, 0.4, 7, False).move(-6.02, 1.25, 36.6), rgb("#f2b632")); pot(k, -6.02, 0.0, 36.6, 0.30, 0.95, "#5a9ab0", None, 1.57); k.block((-6.1, 0.5, 36.6), (0.62, 1.0, 0.62), "metal pot")
    [cymbal(k, (-6.36, y, z), (1, 0, 0), r) for z, y, r in ((37.9, 2.55, 0.34), (38.6, 1.95, 0.27), (39.3, 2.62, 0.30), (39.95, 2.0, 0.36), (40.7, 2.6, 0.25))]; k.flood((-5.2, 4.1, 37.0), (-6.4, 2.0, 37.0), "#ff9ad0", 9.0, 8.0, 50.0, beam=0, size=0.16)
    # the cleaver's niche behind plastic strips, and what to throw it at
    for i in range(10):
        k.glass((-6.44 + 0.012 * (i % 2), 1.42, 29.42 + 0.218 * i), (1, 0, 0), 0.20, 2.34, "#c8f0ff", 0.13)
    k.T("steel", box(0.10, 0.14, 2.5).move(-6.42, 2.62, 30.4)); k.mass(6.36, 0.75, 29.55, 6.5, 2.55, 31.25, ("planks", "#7a4a3a"), solid=False, under=True); k.round_card("target", (6.34, 1.65, 30.4), (-1, 0, 0), 0.80, 18); k.flood((4.9, 3.7, 30.4), (6.4, 1.7, 30.4), "#fff0c8", 10.0, 7.0, 32.0, beam=0.8, size=0.17); [k.paint("knife", (6.355, y, z), (-1, 0, 0), 0.36, a) for y, z, a in ((2.32, 29.75, 30), (0.98, 31.05, -40))]
    # a shelf on the east wall: pots, and behind them something small
    k.mass(5.88, 1.29, 35.3, 6.5, 1.35, 38.3, ("steel", "#8a98b0"), solid=False, under=True); [k.T("iron", mf.beam((5.95, 1.29, z), (6.48, 0.85, z), 0.05, 0.05)) for z in (35.5, 38.1)]; k.block((6.2, 1.32, 36.8), (0.6, 0.06, 3.0), "metal shelf"); k.mass(5.95, 2.35, 35.3, 6.5, 2.40, 38.3, ("steel", "#8a98b0"), solid=False, under=True)
    pot(k, 6.16, 1.35, 36.05, 0.20, 0.34, "#d8743a", "#f2c23a"); pot(k, 6.14, 1.35, 37.2, 0.24, 0.42, "#98a6b4"); pot(k, 6.2, 1.35, 35.55, 0.15, 0.22, "#e04a34"); pot(k, 6.2, 1.35, 37.9, 0.18, 0.26, "#5a9ab0", "#f2c23a"); [plates(k, 6.22, z, 0.45, 0.16, 2.40, 0, i) for i, z in enumerate((35.7, 36.4, 37.3))]
    k.poster("nomusic", (2.9, 2.0, 28.01), (0, 0, 1), 1.0, 1.0); k.poster("dish:3", (-2.7, 1.95, 28.01), (0, 0, 1), 0.8, 0.8, 0, "gold"); k.poster("dish:0", (-3.8, 1.95, 28.01), (0, 0, 1), 0.8, 0.8, -4, "gold")
    for x, z, c, h, a in ((-1.2, 33.4, "splat:0", 1.0, 20), (4.8, 35.8, "splat:1", 0.8, 0), (-4.9, 38.8, "splat:0", 0.8, 100), (0.6, 37.3, "step", 0.7, 40)):
        k.paint(c, (x, 0, z), (0, 1, 0), h, a, up=(0, 0, 1), off=0.024)
    k.card("grille", (0, 0, 31.6), (0, 1, 0), 1.1, 1.1, up=(0, 0, 1), off=0.012); k.pipe([(-6.2, 4.0, 28.4), (-6.2, 4.0, 43.6)], 0.14, "#4a6ab0", 3.0)
    for x, z in ((-4.8, 31.5), (4.8, 32.5), (5.2, 39.5), (-5.0, 41.0)):
        k.lamp((x, 3.6, z), "#5a78ff", 5.0, 8.0)
    k.lamp((0, 2.6, 31.0), "#7fb8ff", 4.0, 7.0); k.lamp((0, 2.6, 41.5), "#ffb060", 8.0, 8.0); put(k, "03")


def meat(k, x, z, top, kind, yaw=0.0, seed=0):
    """Something honest on a hook."""
    g = np.random.default_rng(seed); k.T("steel", rod((x, top, z), (x, top - 0.34, z), 0.016)); y = top - 0.34
    with k.here(x, z, yaw, y):
        if kind == 0:                                                        # a ham
            k.inked(mf.lathe([(0.0, -0.98), (0.17, -0.88), (0.235, -0.66), (0.17, -0.36), (0.07, -0.14), (0.05, 0.0)], 9), rgb("#c8506a"), "soft"); k.inked(mf.lathe([(0.236, -0.68), (0.22, -0.54), (0.18, -0.38)], 9, cap_ends=False).scale(1.03, 1, 1.03), rgb("#ffd8c8"), "soft"); k.inked(sph(0.055, 6, 4).move(0, 0.03, 0), rgb("#fff6ea"))
        elif kind == 1:                                                      # a garland of sausages
            n = 7; w = 0.42; q = [np.array([w * math.cos(math.pi * i / n + math.pi), -1.05 * math.sin(math.pi * i / n), 0.0]) for i in range(n + 1)]; k.T("steel", rod((-w, 0, 0), (w, 0, 0), 0.016)); c = ("#e0683a", "#c84a4a")[seed % 2]
            for a, b in zip(q[:-1], q[1:]):
                L = float(np.linalg.norm(b - a)); M = np.eye(4); u = (b - a) / L; s = unit(np.cross(u, [0.1, 0.2, 0.9])); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = s, u, np.cross(s, u), a; k.inked(mf.lathe([(0.015, 0.0), (0.068, 0.12 * L), (0.075, 0.5 * L), (0.068, 0.88 * L), (0.015, L)], 6).transform(M), rgb(c), "soft")
        elif kind == 2:                                                      # a fish, tail up
            k.inked(mf.lathe([(0.0, -1.02), (0.09, -0.92), (0.16, -0.66), (0.13, -0.38), (0.035, -0.14), (0.03, -0.10)], 8).scale(0.62, 1, 1.1), rgb("#6ab0d8"), "soft"); [k.inked(box(0.02, 0.17, 0.15).rotate(x=s * 32).move(0, -0.14, s * 0.06), rgb("#4a80b0")) for s in (-1, 1)]; [k.inked(k._disc(np.array([s * 0.077, -0.83, 0.05]), (s, 0, 0), 0.032, 8), rgb("#fff6ea")) for s in (-1, 1)]; [k.inked(k._disc(np.array([s * 0.080, -0.83, 0.05]), (s, 0, 0), 0.014, 6), rgb("#1a1428")) for s in (-1, 1)]
        else:                                                                # a side of ribs: somebody plays it like a harp when he is alone
            k.inked(box(0.50, 1.0, 0.13).move(0, -1.05, 0), rgb("#b83a50"), "soft"); [k.inked(box(0.46, 0.045, 0.035).move(0, -0.98 + 0.145 * i, s * 0.07), rgb("#ffe8dc")) for i in range(6) for s in (-1, 1)]
    del g


def r04(k):
    k.into("04"); portal(k, 7.0, 40, 90, 2.2, 2.6, "#e8803a"); portal(k, 33.0, 40, 270, 2.2, 2.6, "#8fe8ff", None)
    for z, y in ((38.75, 3.40), (41.25, 3.40), (39.25, 3.78), (40.75, 3.78)):
        k.T("iron", mf.beam((7.05, y, z), (32.95, y, z), 0.09, 0.13), "#5a78b0")
    for x in np.arange(9.0, 33, 3.0):
        k.T("iron", mf.beam((x, 3.52, 38.45), (x, 3.52, 41.55), 0.12, 0.10), "#4a5f98"); [k.T("iron", mf.beam((x, 0, 40 + s * 1.70), (x, 3.1, 40 + s * 1.70), 0.14, 0.10), "#6a88c0") for s in (-1, 1)]
    ghosts = ((16, 41.75), (22, 38.25), (26, 41.75), (29, 38.25)); hang = [(14.5, 39.3), (17.5, 40.8), (20.5, 39.2), (24, 40.7), (27, 39.3), (29.5, 40.6)]; r = np.random.default_rng(4); i = 0
    for z in (38.75, 41.25):
        x = 8.3
        while x < 32.2:
            if not any(abs(x - gx) < 1.05 and abs(z - gz) < 1 for gx, gz in ghosts) and not (z < 40 and 10.7 < x < 13.4):
                meat(k, x, z, 3.36, int(r.integers(0, 4)) if i % 3 else 1, 90 if i % 4 == 2 else 0, i)
            i += 1; x += float(r.uniform(0.82, 1.12))
    for j, (x, z) in enumerate(hang):                                        # a free hook, dense company on both sides
        k.T("steel", rod((x, 3.74, z), (x, 3.12, z), 0.020)); [k.T("steel", rod((x + a[0], 3.12 + a[1], z), (x + b[0], 3.12 + b[1], z), 0.022)) for a, b in (((0, 0), (0.07, -0.09)), ((0.07, -0.09), (0.0, -0.16)), ((0.0, -0.16), (-0.07, -0.09)))]
        s = 1 if z > 40 else -1; [meat(k, x + e, z + s * 0.10, 3.72, (1, 0, 1, 2)[(j + (e > 0)) % 4], 0, 40 + 2 * j + (e > 0)) for e in (-0.85, 0.85)]
    for n, (x, z) in enumerate(ghosts):                                      # the places where something came through the wall
        s = 1 if z < 40 else -1; k.paint("ghost", (x, 1.35, z), (0, 0, s), 1.75, (-4, 5, 0, -6)[n], off=0.024); [k.paint("fern", (x + e, 0.55 + 0.1 * n, z), (0, 0, s), 0.95, 0 if e < 0 else 90, off=0.024) for e in (-1.05, 1.05)]; k.lamp((x, 1.6, z + s * 0.9), "#a8e8ff", 2.6, 3.6)
    # an empty hook, and in the frost the shape of what hung there
    k.paint("bassmark", (12.0, 1.62, 38.25), (0, 0, 1), 2.05, 0, off=0.022); k.T("steel", rod((12.0, 3.36, 38.75), (12.0, 2.86, 38.55), 0.02)); k.T("steel", rod((12.0, 2.86, 38.55), (12.0, 2.78, 38.42), 0.02)); k.cage_lamp((12.0, 3.02, 38.36), (0, -0.4, 1), "#ff4a3a", 7.0, 5.0, 0.8); k.poster("nomusic", (10.85, 1.75, 38.26), (0, 0, 1), 0.5, 0.5, 6); k.poster("medal", (13.1, 1.75, 38.26), (0, 0, 1), 0.5, 0.5, -5, "gold")
    for x in np.arange(7.8, 32.6, 0.62):
        [icicle(k, x + float(r.uniform(-0.2, 0.2)), 3.33, z, float(r.uniform(0.12, 0.42)), 0.035) for z in ((38.55, 41.45)[int(r.integers(0, 2))],)]
    for x, z, a in ((9.5, 38.27, 0), (19.0, 41.73, 0), (24.6, 38.27, 90), (31.6, 41.73, 0)):
        k.paint("fern", (x, 0.5, z), (0, 0, 1 if z < 40 else -1), 0.95, a, tint=0.72)
    for y, a in ((0.18, 0.24), (0.42, 0.19), (0.72, 0.13), (1.05, 0.08)):      # fog, in sheets
        k.glass((20, y, 40), (0, 1, 0), 25.9, 3.46, "#a8d8ff", a, (0, 0, 1))
    [k.paint("splat:0", (x, 0, z), (0, 1, 0), 0.6, 40 * x, up=(0, 0, 1), off=0.024, tint=0.75) for x, z in ((13.4, 40.6), (23.0, 39.5))]
    for i, x in enumerate(np.arange(12.6, 32.4, 1.55)):                      # wet steps: from the empty hook to the band in the ice
        k.paint("step", (x, 0, 39.4 + min(0.6, 0.12 * i) + 0.10 * math.sin(2.1 * i)), (0, 1, 0), 1.15, 90 + 9 * math.sin(1.7 * i), up=(0, 0, 1), off=0.024, tint=0.20)
    for x, p in ((9.4, 3.0), (17.8, 3.4), (24.6, 3.4)):
        k.tube_lamp((x - 0.6, 3.92, 40), (x + 0.6, 3.92, 40), "#7fc0ff", p * 1.6, 7.5, lamps=1)
    k.lamp((31.6, 2.4, 40), "#7ff4ff", 9.0, 8.0); k.lamp((7.8, 2.4, 40), "#ff9a50", 3.5, 5.0); put(k, "04", [("item3", 12.5, 39.3, 90)])


def r05(k):
    k.into("05"); portal(k, 33.5, 40, 90, 2.2, 2.6, "#5a8ad8"); portal(k, 41.0, 32.5, 0, 2.2, 2.6, "#e8803a", "dish:0")
    for x, z in ((37.9, 43.9), (44.1, 36.1)):                                # pillars of ice with somebody in them
        k.mass(x - 0.7, 0, z - 0.7, x + 0.7, 2.0, z + 0.7, ("frost", "#a8e8ff"), name="ice pillar")
        for j, n in enumerate(((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1))):
            [k.card("icefish:%d" % ((i + j + (x > 40)) % 2), (x + n[0] * 0.7, 0.52 + 0.96 * i, z + n[2] * 0.7), n, 1.16, 0.90, off=0.014) for i in (0, 1)]
        k.mass(x - 0.78, 2.0, z - 0.78, x + 0.78, 2.10, z + 0.78, ("frost", "#f0fcff"), solid=False, under=True); [icicle(k, x + a * 0.76, 2.0, z + b * 0.76, 0.2 + 0.12 * ((a * 3 + b * 5) % 3), 0.045) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (0, 1), (1, 0), (-1, 0.3), (0.3, -1))]
    for i, (x, z) in enumerate(((37.9, 36.1), (44.1, 43.9))):
        with k.here(x, z, 0):
            k.cartons(1.4, 1.02, 1.4, 11 + i, solid=False, cell="box"); k.block((0, 0.55, 0), (1.4, 1.1, 1.4), "wood cartons"); k.inked(box(1.5, 0.10, 1.5).move(0, 1.0, 0), rgb("#f0fcff"), "soft"); [icicle(k, a * 0.74, 1.01, b * 0.74, 0.18 + 0.1 * abs(a + b), 0.04) for a, b in ((-1, 0.4), (-0.4, -1), (1, -0.6), (0.5, 1), (1, 0.5), (-1, -0.7))]
    # a palisade of fridges; one of them is not honest and stands in the gap
    with k.here(46.55, 44.15, 225):
        for u, q in ((-1.5, 1), (1.5, 0), (2.85, 1)):
            with k.here(u, 0):
                fridge(k, q, 1.3, (2.7, 2.62)[q])
        k.bx("steel", 0.10, 3.12, 0.12, -0.80, 0, 0.03, "#c8e0ec"); k.bx("steel", 0.10, 3.12, 0.12, 0.80, 0, 0.03, "#c8e0ec")
    for z, q in ((34.6, 1), (35.95, 0), (37.3, 1), (38.65, 0), (41.35, 0)):
        with k.here(48.5, z, 270):
            fridge(k, q, 1.3, (2.7, 2.8, 2.6)[int(z) % 3])
    with k.here(48.5, 40.0, 270):                                            # one stands open: the only warm light of the room
        k.bx("white", 1.27, 2.62, 0.05, 0, 0.08, 0.02); lit(k, (0, 1.38, 0.05), (0, 0, 1), 1.12, 2.4, "#ffd890", 1.05); [k.bx("steel", 1.14, 0.04, 0.40, 0, y, 0.24) for y in (0.08, 0.62, 1.16, 1.70, 2.24)]; [k.bx("white", 0.07, 2.62, 0.46, s * 0.60, 0.08, 0.23) for s in (-1, 1)]; k.bx("white", 1.27, 0.07, 0.46, 0, 2.66, 0.23); k.block((0, 1.35, 0.23), (1.3, 2.7, 0.45), "metal fridge")
        for x, y, c in ((-0.3, 0.12, "#e04a34"), (0.25, 0.66, "#a8e84a"), (-0.2, 1.20, "#f2b632"), (0.3, 1.74, "#ff9ac8")):
            k.inked(lathe([(0.13, 0), (0.15, 0.2), (0.07, 0.30), (0.06, 0.36)], 8).move(x, y, 0.24), rgb(c))
        with k.here(0.62, 0.46, 100):
            k.bx("white", 1.2, 2.5, 0.08, 0.6, 0.12, 0); k.card("fridge:0", (0.6, 1.38, -0.04), (0, 0, -1), 1.12, 2.4)
        k.lamp((0, 1.6, 1.1), "#ffb050", 18.0, 9.0); k.halo((0, 1.4, 0.4), 1.9, "#ffc870", 0.30, (0, 0, 1))
    for i, x in enumerate((36.0, 37.35, 38.7, 40.05, 41.4, 42.75 - 0.15)):
        with k.here(x, 47.5, 180):
            fridge(k, i % 2, 1.3, (2.62, 2.78, 2.7)[i % 3])
    # the light over the block: a shaft in the ice, rings in the floor
    k.light_beam((41, 5.6, 40), (41, 0.1, 40), 1.1, 2.4, "#e8ffff", 0.34); k.light_beam((41, 5.4, 40), (41, 0.6, 40), 0.6, 1.2, "#ffffff", 0.22); k.halo((41, 1.6, 40), 2.6, "#c8f8ff", 0.16); disk(k, (41, 40), 0.0, 1.25, ("frost", "#ffffff"), n=20); disk(k, (41, 40), 1.75, 1.95, ("frost", "#5ab0f0"), n=28); disk(k, (41, 40), 2.6, 2.72, ("frost", "#5ab0f0"), n=32)
    for i in range(20):                                                      # icicles round the light and along the edge of the roof
        a = i * math.pi / 10; icicle(k, 41 + 1.42 * math.cos(a), 5.0, 40 + 1.42 * math.sin(a), 0.35 + 0.45 * ((i * 7) % 5) / 5, 0.07)
    o = k.cur.poly; n = len(o); m = np.mean(o, 0); r = np.random.default_rng(5)
    for a, b in zip(o, o[1:] + o[:1]):
        a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); d = (b - a) / L; q = np.array([-d[1], d[0]]); q = q if q @ (m - a) > 0 else -q
        for t in np.arange(0.3, L - 0.1, 0.55):
            p = a + d * t + q * 0.40; icicle(k, p[0], 3.62 + 0.2, p[1], float(r.uniform(0.25, 0.75)), 0.055)
    for x, z, yaw, w, who in ((33.5, 43.6, 90, 3.4, ("bassmark", "ghost", "bassmark")), (36.2, 32.5, 0, 3.0, ("ghost", "bassmark"))):     # the last band that played here, still on ice
        with k.here(x, z, yaw):
            lit(k, (0, 0.85, 0.02), (0, 0, 1), w, 1.3, "#3f8aff", 1.05); lit(k, (0, 1.95, 0.02), (0, 0, 1), w, 0.9, "#6ad0ff", 1.05)
            for i, q in enumerate(who):
                k.paint(q, (w * ((i + 0.5) / len(who) - 0.5), 1.28, 0.03), (0, 0, 1), (2.0, 2.05, 1.85)[i], (-7, 4, 9)[i], tint=0.22, off=0.03)
            k.glass((0, 1.32, 0.16), (0, 0, 1), w, 2.3, "#7ad8ff", 0.16); [k.glass((w * u, 1.32, 0.17), (0, 0, 1), 0.16, 2.3, "#ffffff", 0.20) for u in (-0.32, -0.25, 0.12)]; [k.inked(box(0.22, 2.5, 0.24).rotate(z=a).move(e * (w / 2 + 0.05), 0.06, 0.10), rgb("#d8f4ff"), "soft") for e, a in ((-1, 2), (1, -2))]; k.inked(box(w + 0.4, 0.26, 0.28).move(0, 2.45, 0.11), rgb("#eefaff"), "soft"); k.inked(box(w + 0.3, 0.20, 0.26).move(0, 0.0, 0.10), rgb("#d8f4ff"), "soft"); [icicle(k, w * (i / 9 - 0.5), 2.47, 0.20, 0.16 + 0.15 * (i * 5 % 4), 0.045) for i in range(10)]; k.poster("nomusic", (w / 2 + 0.55, 1.6, 0.0), (0, 0, 1), 0.62, 0.62, 6); k.lamp((0, 1.5, 1.0), "#6ab8ff", 7.0, 5.0)
    # the cook of this room
    with k.here(35.15, 34.15, 45):
        [k.inked(sph(q, 10, 6).move(0, y, 0), rgb("#f4fcff"), "soft") for q, y in ((0.46, 0.40), (0.34, 1.04), (0.25, 1.52))]; k.inked(mf.cone(0.05, 0.30, 6).rotate(x=90).move(0, 1.52, 0.22), rgb("#ff8a3a")); [k.T("black", octa((s * 0.09, 1.60, 0.225), 0.03)) for s in (-1, 1)]; k.inked(cyl(0.19, 0.18, 9).move(0, 1.70, 0), rgb("#fff6ea")); k.inked(sph(0.27, 9, 5).scale(1, 0.6, 1).move(0, 1.98, 0), rgb("#fff6ea")); k.T("wood", rod((0.30, 1.1, 0.1), (0.62, 1.5, 0.25), 0.025)); k.T("wood", rod((-0.30, 1.1, 0.1), (-0.58, 0.8, 0.3), 0.025)); k.T("steel", sph(0.08, 7, 4).move(0.64, 1.56, 0.26)); [k.T("black", octa((0, y, 0.33), 0.03)) for y in (0.95, 1.12)]; k.block((0, 0.8, 0), (0.7, 1.6, 0.7), "ice snowman")
    for x, z, a in ((36.2, 38.2, 20), (44.6, 41.4, 200), (39.0, 44.6, 110), (43.0, 34.4, 300)):
        k.paint("fern", (x, 0, z), (0, 1, 0), 1.5, a, up=(0, 0, 1), off=0.024)
    for y, a in ((0.16, 0.13), (0.36, 0.08)):
        [k.glass((x, y, z), (0, 1, 0), 6.4, 6.4, "#c0f4ff", a, (0, 0, 1)) for x in (37.6, 44.0) for z in (36.8, 43.2)]
    k.lamp((41, 4.7, 40), "#ffffff", 120.0, 9.5, (41, 0, 40), 50.0); k.lamp((41, 1.4, 40), "#c8f8ff", 9.0, 9.0); [k.lamp((x, 3.0, z), "#9a5aff", 9.0, 7.0) for x, z in ((35.6, 45.4), (46.2, 34.4), (35.6, 35.6))]; k.lamp((41.0, 2.0, 34.2), "#ff9a50", 7.0, 5.5); put(k, "05")


def r06(k):
    k.into("06"); portal(k, 41, 32.0, 180, 2.2, 2.6, "#8fd8f0"); portal(k, 41, -12.0, 0, 2.2, 2.6, "#d8402e")
    for s, x0, x1 in ((-1, 39.0, 39.7), (1, 42.3, 43.0)):                    # the belts: they come out of the wall and go back into it
        k.mass(x0, 0, -11.5, x1, 0.86, 26.0, ("slatwood", "#c8683a"), None, name="metal belt", solid=False); k.mass(x0, 0.86, -11.5, x1, 0.95, 26.0, ("steel", "#e8a040"), ("steel", "#3f3a5a"), solid=False); k.block(((x0 + x1) / 2, 0.475, 7.25), (0.7, 0.95, 37.5), "metal belt"); e = x1 if s < 0 else x0
        k.T("brass", mf.beam((e - s * 0.02, 0.99, -11.5), (e - s * 0.02, 0.99, 26.0), 0.05, 0.07)); k.glow(box(0.03, 0.05, 37.3).move(e - s * 0.025, 0.05, 7.25), "#7a5aff", 1.1); k.glow(box(0.02, 0.025, 37.3).move(e - s * 0.02, 0.83, 7.25), "#ffb060", 1.1)
        for z in (26.05, -11.55):                                            # the flaps
            y = 1; q = 0.40 if z > 0 else -0.30; xc = (x0 + x1) / 2; k.mass(x0, 0, min(z, z + q), x1, 1.75, max(z, z + q), ("slatwood", "#5a3040"), name="wood box"); [k.inked(box(0.14, 0.62, 0.025).move(xc - 0.24 + 0.16 * i, 0.98, z - (0.02 if z > 0 else -0.02)), rgb(("#d8402e", "#b8302a")[i % 2]), "soft") for i in range(4)]; del y
        for z in np.arange(-9.0, 26, 5.5):
            k.lamp((41 + s * 0.70, 0.55, z), "#4a6aff", 13.0, 5.5)
    for i, z in enumerate(np.arange(29.0, -12, -5.5)):                       # lanterns, left, right, left
        s = -1 if i % 2 else 1; lantern(k, 41 + s * 1.12, 2.86, z, 3.42, ("#ff8a3a", "#ffb84a", "#ff6a4a")[i % 3], 0.92, 6.5, 8.0); lantern(k, 41 - s * 1.42, 2.72, z - 2.75, 3.26, "#ffd890", 0.55, 0, 5.0)
    for z in np.arange(26.25, -11, -5.5):                                    # beams
        k.T("wood", mf.beam((39.02, 2.99, z), (42.98, 2.99, z), 0.16, 0.18), "#5a2f34"); k.T("wood", mf.beam((41, 3.05, z), (41, 3.94, z), 0.14, 0.14), "#5a2f34"); [k.T("wood", mf.beam((41 + s * 1.92, 0.95 if z < 26 else 0, z), (41 + s * 1.92, 2.95, z), 0.13, 0.16), "#5a2f34") for s in (-1, 1)]
    k.T("wood", mf.beam((41, 3.93, -11.9), (41, 3.93, 31.9), 0.16, 0.12), "#5a2f34")
    for j, z in enumerate((23.5, 18.0, 12.4, 6.9, 1.4, -4.1, -9.1)):         # between the posts: paper windows and a wave that never breaks
        for s in (-1, 1):
            if (j + (s > 0)) % 2:
                shoji_win(k, 41 + s * 1.985, 1.98, z, -90 * s, 2.6, 1.35, ("#ffd890", "#ffb860")[j % 2], (None, "cook:0", "boss", None, "cook:1", "cook:0", None)[j], 2.4)
            else:
                k.poster("wave", (41 + s * 1.985, 1.98, z), (-s, 0, 0), 4.3, 1.08, frame_="wood")
    for z, c, d, f in ((21.0, "#3a45b8", "tfish:0", 0), (13.0, "#c83a34", "splat:1", 1), (4.5, "#1f8a88", "tfish:1", 0), (-3.0, "#6a3590", "splat:0", 1)):      # cloth to step out of
        k.T("wood", rod((39.05, 2.32, z), (42.95, 2.32, z), 0.030), "#8a4a34")
        for s in (-1, 1):
            drape(k, (41 + s * 1.92, 0.0, z) if s < 0 else (41 + 0.46, 0.0, z), (41 - 0.46, 0.0, z) if s < 0 else (41 + 1.92, 0.0, z), 2.28, c, 2.4, 0.045, 1.02); [k.paint(d, (41 + s * 1.12, 1.66, z + 0.075 * e), (0, 0, e), 0.62, 0, off=0.024) for e in (-1, 1)]
        drape(k, (41 - 0.46, 0.0, z), (41 + 0.46, 0.0, z), 2.28, c, 2.4, 0.04, 2.04)
    # the sword's place
    carpet(k, 40.1, 25.3, 41.9, 28.7, ("planks", "#e8402e"), 0.014); [carpet(k, 40.0, z, 42.0, z + 0.1, ("planks", "#f2b63a"), 0.018) for z in (25.2, 28.7)]; k.poster("poster_katana", (42.99, 1.6, 27.6), (-1, 0, 0), 1.35, 1.35, frame_="tomato"); k.poster("menu:1", (39.01, 1.65, 28.2), (1, 0, 0), 0.72, 1.44); k.flood((41, 3.7, 29.6), (41, 0.9, 27.6), "#fff0d0", 10.0, 7.0, 24.0, beam=0.95, size=0.16); k.poster("medal", (39.01, 1.7, 30.4), (1, 0, 0), 0.6, 0.6, 0, "gold"); k.poster("dish:0", (42.99, 1.7, 30.4), (-1, 0, 0), 0.7, 0.7, 0, "gold")
    # the end: a red sun behind the gong
    k.glow(k._disc(np.array([41, 3.12, -11.96]), (0, 0, 1), 0.84, 22), "#ff5a34", 1.15); k.halo((41, 3.12, -11.7), 2.4, "#ff6a3a", 0.36); k.lamp((41, 2.9, -10.6), "#ff6a3a", 13.0, 8.0); [k.T("black", rod((41 + s * 0.60, 3.42, -11.75), (41 + s * 0.42, 3.28, -11.72), 0.02)) for s in (-1, 1)]
    for z, c, a in ((16.0, "splat:1", 0), (8.0, "splat:0", 70), (-0.5, "splat:1", 200)):
        k.paint(c, (41.4, 0, z), (0, 1, 0), 0.55, a, up=(0, 0, 1), off=0.024)
    k.lamp((41, 1.7, 31.0), "#5ab0ff", 26.0, 7.0); put(k, "06", [("item3", 41.0, 15.0, 0)]); k.cur.marks["nook"]["loose"] = True


def r07(k):
    k.into("07"); portal(k, 41, -12.5, 180, 2.2, 2.6, "#d8743a"); portal(k, 33.5, -20, 90, 2.2, 2.6, "#4ab890", "drain")
    c = np.array([41.0, 2.52, -27.44]); q = 1.25                             # the moon: paper on a hoop, light behind it, bamboo before it
    k.glow(k._disc(c, (0, 0, 1), 1.86 * q, 40), "#fff2c4", 1.06); [k.glow(k._disc(c + [x * q, y * q, 0.012], (0, 0, 1), r * q, 16), "#f6dc98", 1.0) for x, y, r in ((-0.75, 0.62, 0.36), (0.52, -0.55, 0.46), (0.82, 0.70, 0.22), (-0.42, -0.85, 0.24), (0.05, 0.25, 0.16))]; k.T("black", tor(1.90 * q, 0.085, 40, 5).rotate(x=90).move(*(c + [0, 0, 0.03]))); k.T("tomato", tor(2.02 * q, 0.06, 40, 4).rotate(x=90).move(*(c + [0, 0, 0.02])))
    [k.paint("bamboo", (41 + s * 1.98, 2.20, -27.38), (0, 0, 1), 4.3, 0 if s < 0 else 4, off=0.02 + 0.01 * (s > 0)) for s in (-1, 1)]; k.halo((41, 2.52, -27.0), 5.4, "#ffe8a8", 0.30); [k.light_beam((41 + x, 2.8, -27.2), (41 + x * 1.7, 0.2, -20.8), 1.1, 2.1, "#fff0b8", 0.10) for x in (-1.1, 1.1)]
    k.lamp((41, 2.7, -25.7), "#fff0b8", 60.0, 15.0); k.lamp((41, 2.0, -21.6), "#ffe8b0", 8.0, 9.5)
    for s in (-1, 1):                                                        # two fans as big as doors
        with k.here(41 + s * 6.36, -26.36, -s * 45, 1.0):
            for i in range(12):
                a0, a1 = math.pi * i / 12, math.pi * (i + 1) / 12; pts = [(0.30 * math.cos(a0), 0.30 * math.sin(a0), 0.05 + 0.05 * (i % 2)), (1.55 * math.cos(a0), 1.55 * math.sin(a0), 0.05 + 0.10 * (i % 2)), (1.55 * math.cos(a1), 1.55 * math.sin(a1), 0.05 + 0.10 * ((i + 1) % 2)), (0.30 * math.cos(a1), 0.30 * math.sin(a1), 0.05 + 0.05 * ((i + 1) % 2))]; n_ = unit(np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))); k.B("trim", _flat(k, mf.Mesh(np.array(pts), np.array([(0, 1, 2), (0, 2, 3)]), np.tile(n_, (4, 1)), np.zeros((4, 2))), ("#e04a34", "#fff0dc", "#3a45b8")[0 if i in (0, 1, 10, 11) else 1 if i % 2 else 2]))
                k.T("wood", mf.beam((0, 0, 0.07), (1.60 * math.cos(a0), 1.60 * math.sin(a0), 0.10 + 0.10 * (i % 2)), 0.03, 0.03), "#5a2a34")
            k.T("brass", sph(0.10, 8, 5).move(0, 0, 0.10))
    P = [np.array(q) for q in k.cur.poly]                                    # posts in the corners, beams up to the middle
    for i, p in enumerate(P):
        q = np.array([41.0, -20.0]); d = (q - p) / np.linalg.norm(q - p); a = p + d * 0.16; b = q - d * 1.0; ya, yb = float(k.cur.roof(*a)) - 0.12, 5.84; k.T("wood", box(0.24, ya, 0.24).rotate(y=22.5 + 45 * i).move(a[0], 0, a[1]), "#5a2a34"); k.T("wood", mf.beam((a[0], ya, a[1]), (b[0], yb, b[1]), 0.20, 0.20), "#5a2a34"); m = a + (b - a) * 0.52; ym = ya + (yb - ya) * 0.52; e = P[(i + 1) % 8]; de = (q - e) / np.linalg.norm(q - e); f = e + de * 0.16; m2 = f + (q - de * 1.0 - f) * 0.52; k.T("wood", mf.beam((m[0], ym, m[1]), (m2[0], ym, m2[1]), 0.12, 0.14), "#7a3a3a")
    lantern(k, 41, 5.05, -20, 5.9, "#ff7a3a", 1.25, 9.0, 9.0)
    for i, (x, z) in enumerate(((35.0, -14.0), (47.0, -14.0), (47.0, -26.0), (35.0, -26.0))):
        lantern(k, x, 2.75, z, 4.1, "#ff7a3a", 1.15, 6.5, 7.5); k.T("wood", mf.beam((x, 4.12, z), (x + (0.8 if x > 41 else -0.8), 4.12, z + (0.8 if z > -20 else -0.8)), 0.09, 0.10), "#5a2a34")
    disk(k, (41, -20), 4.35, 4.55, ("tatami", "#c83a34"), n=40); disk(k, (41, -20), 4.70, 4.78, ("tatami", "#4a3aa0"), n=40)
    for x, z, yaw, w in ((36.9, -27.3, 0, 1.7), (45.1, -27.3, 0, 1.7), (48.3, -17.2, 270, 1.9), (48.3, -22.8, 270, 1.9)):       # screens with the sea on them
        with k.here(x, z, yaw):
            for j in range(3):
                g_ = w / 3
                with k.here(-w / 2 + g_ * (j + 0.5), 0.10, 14 * (-1) ** j):
                    k.T("black", box(g_ + 0.02, 1.95, 0.05).move(0, 0.05, 0)); u0, v0, u1, v1 = k.cells_["wave"]; t = (0.10 + 0.13 * j + (0.38 if x > 44 else 0.0)); k.quad("props", (0, 1.02, 0.026), (0, 0, 1), g_ - 0.06, 1.75, uv=(u0 + (u1 - u0) * t, v0 + (v1 - v0) * 0.06, u0 + (u1 - u0) * (t + 0.085), v0 + (v1 - v0) * 0.94), off=0.006)
            k.block((0, 1.0, 0.1), (w, 2.0, 0.25), "wood screen")
    [k.poster("menu:%d" % q, (x, 1.72, z), n, 0.95, 1.9, frame_="wood") for q, x, z, n in ((1, 38.9, -12.51, (0, 0, -1)), (0, 43.1, -12.51, (0, 0, -1)), (0, 33.51, -17.9, (1, 0, 0)), (1, 33.51, -22.1, (1, 0, 0)))]
    with k.here(48.44, -20, 270):                                            # his trophies: a rack for swords he does not lend
        k.T("black", box(1.5, 0.10, 0.22).move(0, 1.0, 0.10)); [k.T("tomato", box(0.10, 1.5, 0.14).move(s * 0.62, 0.95, 0.08)) for s in (-1, 1)]
        for j in range(3):
            k.T("steel", box(1.55, 0.05, 0.03).move(0.08, 1.30 + 0.36 * j, 0.19), "#e8f2ff"); k.T("indigo", box(0.42, 0.065, 0.05).move(-0.90, 1.29 + 0.36 * j, 0.19)); k.T("brass", box(0.04, 0.16, 0.10).move(-0.68, 1.245 + 0.36 * j, 0.19))
        k.poster("chef", (0, 3.05, 0.02), (0, 0, 1), 0.95, 0.95, frame_="gold"); k.block((0, 1.5, 0.1), (1.6, 1.4, 0.3), "wood rack")
    for x in (38.7 - 0.55, 43.3 + 0.55):                                     # two drums that now hold rice
        with k.here(x, -26.95, 0):
            k.T("wood", lathe([(0.34, 0.0), (0.43, 0.30), (0.34, 0.60)], 12, cap_ends=False), "#b8402e"); [k.T("black", tor(0.355, 0.03, 12, 3).move(0, y, 0)) for y in (0.05, 0.56)]; k.inked(lathe([(0.33, 0.58), (0.22, 0.74), (0.0, 0.82)], 11), rgb("#fff8ea"), "soft"); k.T("wood", rod((0.05, 0.72, 0), (0.22, 1.08, 0.1), 0.02)); k.block((0, 0.35, 0), (0.7, 0.7, 0.7), "wood drum")
    with k.here(47.36, -13.64, 225):                                         # shoes off at the door: one pair of guests, and the chef, who needs eight
        k.T("wood", box(2.8, 0.12, 0.56).move(0, 0.06, 0.30), "#d8a860"); k.T("wood", box(2.7, 0.05, 0.10).move(0, 0.42, 0.06), "#7a3a3a")
        for i in range(8):
            x = -1.16 + 0.235 * i; k.inked(box(0.18, 0.055, 0.40).rotate(y=(3, -4, 2, 0, -3, 5, -2, 3)[i]).move(x, 0.15, 0.30), rgb("#fff6e8"), "soft"); k.inked(lathe([(0.115, 0.0), (0.105, 0.10), (0.0, 0.15)], 8).scale(0.86, 1, 1.1).move(x, 0.165, 0.39), rgb("#ff5a3a"), "soft")
        for s_ in (-1, 1):
            k.inked(box(0.10, 0.10, 0.27).rotate(y=8 * s_).move(1.02 + 0.075 * s_, 0.17, 0.26), rgb("#3fbfa8"), "soft"); k.inked(box(0.09, 0.09, 0.10).rotate(y=8 * s_).move(1.02 + 0.07 * s_, 0.26, 0.17), rgb("#3fbfa8"), "soft")
        k.poster("dish:1", (0.0, 1.62, 0.02), (0, 0, 1), 0.8, 0.8, 0, "gold"); k.lamp((0, 1.5, 1.1), "#ffc880", 13.0, 4.0)
    [k.lamp((x, 3.4, z), "#5a4aff", 5.0, 8.0) for x, z in ((36.0, -16.5), (46.0, -16.5), (41, -14.0))]; put(k, "07", [("foe3", 38.0, -17.5, 180), ("foe4", 44.0, -17.5, 180)])


def r08(k):
    k.into("08"); portal(k, 33.0, -20, 270, 2.2, 2.6, "#d8c060"); portal(k, 19.0, -22.4, 90, 2.6, 2.8, "#e8a82e", None); S = ("gloss", "#c8f0e0")
    with k.here(19.0, -22.4, 90):                                            # the light that never goes out
        k.P(box(0.9, 0.34, 0.14).move(0, 3.16, 0.07), "#2a4a44"); lit(k, (0, 3.33, 0.15), (0, 0, 1), 0.78, 0.24, "#6aff8a", 1.2); k.halo((0, 3.33, 0.25), 1.0, "#6aff8a", 0.35); k.lamp((0, 3.0, 0.8), "#6aff8a", 5.0, 6.0)
    # three sinks: tiled tubs, foam, water that shines from below
    for n, (x0, z0, x1, z1) in enumerate(((24.4, -12.4, 27.6, -11.0), (24.4, -29.0, 27.6, -27.6), (19.0, -21.2, 20.6, -18.8))):
        k.mass(x0, 0, z0, x1, 0.80, z1, S, None, name="metal sink", solid=False); k.block(((x0 + x1) / 2, 0.45, (z0 + z1) / 2), (x1 - x0, 0.9, z1 - z0), "metal sink"); w, d = x1 - x0, z1 - z0; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        for a, b, c, e in ((x0 - 0.05, z0 - 0.05, x1 + 0.05, z0 + 0.16), (x0 - 0.05, z1 - 0.16, x1 + 0.05, z1 + 0.05), (x0 - 0.05, z0 + 0.16, x0 + 0.16, z1 - 0.16), (x1 - 0.16, z0 + 0.16, x1 + 0.05, z1 - 0.16)):
            k.mass(a, 0.80, b, c, 0.90, e, ("steel", "#e0f0ec"), solid=False, under=True)
        lit(k, (cx, 0.83, cz), (0, 1, 0), w - 0.3, d - 0.3, "#58f0b0", 0.95, (0, 0, 1)); g = np.random.default_rng(n)
        for i in range(16):                                                  # foam along the rim, the middle stays free
            a = i / 16 * 2 * math.pi + float(g.uniform(-0.15, 0.15)); px, pz = cx + (w / 2 - 0.30) * np.clip(1.25 * math.cos(a), -1, 1), cz + (d / 2 - 0.28) * np.clip(1.25 * math.sin(a), -1, 1); k.inked(sph(float(g.uniform(0.09, 0.17)), 6, 3).move(px, 0.85, pz), rgb("#f4fffa"), "soft")
        k.lamp((cx, 1.35, cz), "#58ffb0", 6.0, 6.0); k.halo((cx, 1.1, cz), 1.5, "#7affc0", 0.18, (0, 1, 0))
        for s in (-1, 1):                                                    # taps bow in from both ends
            if n < 2:
                ex = cx + s * (w / 2 + 0.16); k.pipe([(ex, 0.0, cz), (ex, 1.35, cz), (ex - s * 0.34, 1.52, cz), (ex - s * 0.50, 1.30, cz)], 0.045, "#d8743a", 0, seg=6); k.T("tomato", tor(0.10, 0.025, 8, 3).rotate(x=90).move(ex, 1.02, cz + (0.09 if n else -0.09)))
            else:
                ez = cz + s * (d / 2 + 0.16); k.pipe([(cx, 0.0, ez), (cx, 1.35, ez), (cx, 1.52, ez - s * 0.34), (cx, 1.30, ez - s * 0.50)], 0.045, "#d8743a", 0, seg=6); k.T("tomato", tor(0.10, 0.025, 8, 3).rotate(z=90).move(cx + 0.09, 1.02, ez))
    # two racks of plates, records hide among them
    for z0, z1 in ((-18.2, -17.0), (-23.0, -21.8)):
        cz = (z0 + z1) / 2; k.block((25.8, 0.8, cz), (0.8, 1.6, 1.2), "metal rack")
        for y in (0.10, 0.82):
            [k.card("shelfstuff:1", (25.8 + s * 0.34, y + 0.35, cz), (s, 0, 0), 1.12, 0.68) for s in (-1, 1)]; [k.card("shelfstuff:0", (25.8, y + 0.35, cz + s * 0.54), (0, 0, s), 0.72, 0.68) for s in (-1, 1)]
        [k.T("steel", box(0.84, 0.05, 1.24).move(25.8, y, cz), "#d8e8e4") for y in (0.05, 0.78, 1.52)]; [k.T("steel", box(0.07, 1.62, 0.07).move(25.8 + a * 0.40, 0, cz + b * 0.60), "#d8e8e4") for a in (-1, 1) for b in (-1, 1)]; [k.inked(lathe([(0.10, 0.0), (0.19, 0.05), (0.0, 0.052)], 9).move(25.8 + 0.1 * a, 1.57 + 0.06 * a, cz - 0.1), rgb("#fff6ea")) for a in range(3)]
    # seven drains with something under them
    for n in range(1, 8):
        x, _, z, _ = PLAN["marks"]["08"]["drain%d" % n]; k.glow(mf.disc(0.36, 14).move(x, 0.012, z), "#c8ff7a", 1.0); k.round_card("drain", (x, 0.030, z), (0, 1, 0), 0.47, 14, up=(0, 0, 1)); k.T("steel", tor(0.47, 0.03, 14, 4).move(x, 0.03, z), "#8ab0a8")
        k.light_beam((x, 0.06, z), (x, 3.0, z), 0.34, 0.80, "#b8ff80", 0.30); k.halo((x, 0.2, z), 1.0, "#b8ff80", 0.24, (0, 1, 0)); k.lamp((x, 0.75, z), "#c0ff4a", 9.0, 6.0)
    carpet(k, 20.7, -27.5, 31.3, -12.5, ("caustic", "#3f9ac0"), 0.008, 1.3); [carpet(k, *q, ("steel", "#c8e8e0"), 0.014) for q in ((20.6, -27.6, 31.4, -27.4), (20.6, -12.6, 31.4, -12.4), (20.6, -27.4, 20.8, -12.6), (31.2, -27.4, 31.4, -12.6))]; g = np.random.default_rng(8)
    for i in range(26):                                                      # what floats: suds, a cork, a drumstick
        x, z = float(g.uniform(19.6, 32.4)), float(g.uniform(-28.4, -11.6)); k.inked(mf.disc(float(g.uniform(0.05, 0.16)), 7).move(x, 0.135, z), rgb("#e8fff4"))
    for x, z, a in ((29.8, -17.2, 30), (22.4, -23.0, 110)):
        k.T("wood", rod((x, 0.14, z), (x + 0.45 * math.cos(a), 0.14, z + 0.45 * math.sin(a)), 0.022))
    # towers of plates along the walls
    for i, (x, z, h, r) in enumerate(((19.5, -11.6, 2.4, 0.22), (20.0, -11.5, 1.6, 0.19), (19.45, -12.2, 1.9, 0.20), (22.6, -11.45, 2.0, 0.21), (23.1, -11.5, 1.2, 0.18), (28.9, -11.45, 1.8, 0.22), (29.5, -11.5, 2.6, 0.20), (19.5, -28.4, 2.2, 0.22), (20.1, -28.55, 1.7, 0.20), (22.3, -28.5, 2.4, 0.21), (22.9, -28.5, 1.4, 0.18), (28.9, -28.5, 2.1, 0.21), (29.5, -28.55, 1.5, 0.20), (32.5, -28.5, 2.4, 0.23), (32.45, -23.2, 1.5, 0.20), (32.5, -16.6, 2.2, 0.21), (32.45, -16.0, 1.4, 0.18), (19.4, -25.2, 1.3, 0.20))):
        plates(k, x, z, h, r, 0.0, (i % 3 - 1) * 1.1, i, ("#fff6ea", "#c8f0e8", "#ffe0d0")[i % 3])
    # the gun leans in its corner, the picture says how
    k.poster("poster_pump12", (32.98, 1.62, -26.6), (-1, 0, 0), 1.35, 1.35, frame_="brass"); k.bell_lamp(31.6, 2.75, -26.6, 3.7, "#ffd080", 12.0, 6.0, 0.30, 56, "copper", beam=2.4); disk(k, (31.6, -26.6), 0.0, 0.62, ("gloss", "#f2c04a"), y=0.02, n=16)
    # the draining board in the north east, and under it...
    k.mass(31.3, 0.82, -12.65, 33.0, 0.90, -11.0, ("steel", "#c8dcd8"), solid=False, under=True); k.block((32.15, 0.86, -11.82), (1.7, 0.08, 1.65), "metal board"); [k.T("steel", box(0.07, 0.82, 0.07).move(x, 0, z)) for x, z in ((31.36, -12.58), (32.92, -12.58), (31.36, -11.08))]; [plates(k, x, z, h, 0.17, 0.90, 0, 30 + i) for i, (x, z, h) in enumerate(((31.8, -11.5, 0.7), (32.3, -11.4, 1.1), (32.7, -11.9, 0.5)))]; k.curtain((31.3, 0, -12.62), (32.1, 0, -12.62), 0.82, "#d8402e", 3, 0.03, 0.16); k.lamp((32.4, 0.5, -11.7), "#ffb060", 1.2, 2.2)
    # the hall next door, through the bars
    for i in range(9):
        k.T("brass", rod((18.98, 1.15, -16.1 + 0.375 * i), (18.98, 2.45, -16.1 + 0.375 * i), 0.024))
    k.lamp((19.7, 1.9, -14.6), "#ffc050", 9.0, 7.0); k.light_beam((18.9, 2.0, -14.6), (22.4, 0.3, -14.6), 0.7, 1.4, "#ffd070", 0.20)
    for x, z in ((25.8, -13.6), (25.8, -26.4), (30.8, -17.0), (21.6, -18.0)):
        k.bell_lamp(x, 3.25, z, 4.4, "#8fd8ff", 5.0, 7.0, 0.30, 70, "sea", spill=0.22)
    k.pipe([(32.7, 2.7, -11.3), (32.7, 2.7, -28.7)], 0.13, "#d8743a", 2.6); k.pipe([(32.75, 2.35, -11.3), (32.75, 2.35, -28.7)], 0.08, "#e8d8a0", 2.6); k.pipe([(19.25, 2.95, -28.7), (19.25, 2.95, -24.4)], 0.12, "#d8743a", 2.0); k.poster("nomusic", (32.98, 1.7, -17.8), (-1, 0, 0), 0.7, 0.7); k.poster("dish:0", (22.0, 1.9, -28.98), (0, 0, 1), 0.8, 0.8, 5, "gold")
    tentacle(k, [(24.9, 0.86, -28.7), (24.4, 1.5, -28.75), (23.8, 1.7, -28.7), (23.45, 2.15, -28.72), (23.7, 2.55, -28.7)], 0.13, 0.03, "#8a5ad8", 6, (0, 0, 1)); put(k, "08", [("foe4", 29.0, -27.0, 0)])


def r09(k):
    k.into("09"); W, G = ("panel", "#b8683a"), ("panel", "#f0b040"); cx, cz = C09; roof = k.cur.roof
    # gold ribs under the vault, on pilasters
    for x in (-5.8, 0.7, 7.3, 13.9):
        for s in (-1, 1):
            z = cz + s * 12.0; k.mass(x - 0.36, 0 if not (x > 12 and s > 0) else 1.6, min(z, z - s * 0.34), x + 0.36, 5.6, max(z, z - s * 0.34), G, name="wood pilaster"); k.T("gold", box(0.96, 0.26, 0.56).move(x, 5.46, z - s * 0.26)); k.T("gold", box(0.90, 0.34, 0.50).move(x, 0 if not (x > 12 and s > 0) else 1.6, z - s * 0.22)); k.cage_lamp((x, 3.4, z - s * 0.34), (0, 0, -s), "#ffd080", 3.0, 6.5, 1.1)
        zs = np.linspace(-31.6, -8.4, 15); q = [(x, float(roof(x, z)) - 0.10, z) for z in zs]
        for a, b in zip(q[:-1], q[1:]):
            k.T("gold", mf.beam(a, b, 0.56, 0.26))
        for a in q[1:-1]:
            k.glow(octa((a[0], a[1] - 0.19, a[2]), 0.075, 0.09), "#ffe8b0", 1.25)
    k.T("gold", mf.beam((-11.4, 8.86, cz), (18.4, 8.86, cz), 0.44, 0.24)); [k.T("gold", mf.beam((-11.4, 5.66, cz + s * 11.86), (18.4, 5.66, cz + s * 11.86), 0.30, 0.22)) for s in (-1, 1)]
    # the aquariums: an orchestra he did not get
    for n, (x, s) in enumerate(((4.0, 1), (4.0, -1), (-2.6, 1), (-2.6, -1), (10.6, -1))):
        z = cz + s * 12.0
        with k.here(x, z, 180 if s > 0 else 0):
            lit(k, (0, 3.05, -0.88), (0, 0, 1), 2.96, 3.5, "#2fb8d8", 0.80); lit(k, (0, 3.6, -0.875), (0, 0, 1), 2.96, 1.2, "#58dcec", 0.85); lit(k, (0, 4.4, -0.87), (0, 0, 1), 2.96, 0.8, "#a0f4f4", 0.95)
            [k.paint("kelp", (u, 1.3 + h / 2, -0.84 + 0.03 * i), (0, 0, 1), h, 0, off=0.024) for i, (u, h) in enumerate(((-1.1, 2.3), (1.15, 2.6), (0.55 if n % 2 else -0.4, 1.5)))]; [k.paint("tfish:%d" % ((i + n) % 2), (u, y, -0.70 + 0.10 * i), (0, 0, 1), h, 0, off=0.024) for i, (u, y, h) in enumerate(((-0.55, 3.5, 0.75), (0.65, 2.7, 0.62), (-0.2 + 0.3 * (n % 2), 4.1, 0.5)))]
            k.inked(lathe([(1.35, 0.0), (0.9, 0.16), (0.0, 0.24)], 12).scale(1.05, 1, 0.26).move(0, 1.30, -0.45), rgb("#f0d8a0"), "soft")
            if n in (0, 1):
                with k.here(0.15, -0.42, 20, 1.42):
                    k.drum(0.24, 0.30, rgb("#e04a34") / rgb("#8a4a34"), 0, 0, 0, 0, 14, seg=10); cymbal(k, (-0.42, 0.55, 0), (0.2, 0.3, 1), 0.24); k.T("steel", rod((-0.42, 0, 0), (-0.42, 0.55, 0), 0.015))
            elif n in (2, 3):
                with k.here(-0.5, -0.40, 10, 1.65, 0, 28):
                    trumpet(k, 1.5)
            else:
                with k.here(0.2, -0.45, 0, 1.45, -14, 18):
                    axe(k, "#ffb52a", "round", 1.05)
            for i in range(9):
                k.glow(octa((-0.9 + 0.22 * (i % 3) + (1.2 if i > 4 else 0), 1.9 + 0.32 * i % 2.3, -0.35), 0.03 + 0.012 * (i % 3)), "#e8ffff", 1.1)
            k.glass((0, 3.0, 0.0), (0, 0, 1), 2.9, 3.3, "#6fe8f0", 0.12); arch = [(-1.56, 1.24), (-1.56, 3.72)] + [(-1.56 * math.cos(t), 3.72 + 1.26 * math.sin(t)) for t in np.linspace(0, math.pi, 9)[1:-1]] + [(1.56, 3.72), (1.56, 1.24)]; [k.T("gold", mf.beam((a[0], a[1], 0.08), (b[0], b[1], 0.08), 0.20, 0.17)) for a, b in zip(arch, arch[1:] + arch[:1])]; k.lamp((0, 3.0, 0.9), "#3ae0ff", 24.0, 8.5); k.lamp((0, 2.4, -0.3), "#6ff0ff", 5.0, 3.0)
    # the stage: curtains, a shell of gold, the master of the house over the door
    ST = -11.42
    for z0, z1 in ((-23.9, -21.35), (-18.65, -16.1)):
        k.curtain((ST + 0.16, 0.42, z1), (ST + 0.16, 0.42, z0), 5.6, "#c8203a", 1.9, 0.13); k.T("gold", mf.beam((ST + 0.30, 2.15, z0 + 0.1), (ST + 0.30, 2.15, z1 - 0.1), 0.09, 0.14))
    H = np.array([ST + 0.10, 3.42, cz])                                      # the shell
    for i in range(11):
        a0, a1 = math.pi * i / 11, math.pi * (i + 1) / 11; am = (a0 + a1) / 2; r = 3.35; pts = [H] + [H + [0.10, r * math.sin(a) * (1.0 + (0.05 if j == 1 else 0)), r * math.cos(a) * (1.0 + (0.05 if j == 1 else 0))] for j, a in enumerate((a0, am, a1))]; m = mf.Mesh(np.array(pts), np.array([(0, 1, 2), (0, 2, 3)]), None, np.array([(0, 0), (0.3, 1), (0.5, 1), (0.7, 1)])); m = m if m.N[0][0] > 0 else m.flip() or m; k.B("trim", _flat(k, m, ("#f2b63a", "#fff0c8")[i % 2])); k.T("gold", mf.beam(tuple(H + [0.14, 0, 0]), tuple(H + [0.22, r * math.sin(a0), r * math.cos(a0)]), 0.09, 0.09)); k.glow(octa(H + [0.24, (r + 0.22) * math.sin(am), (r + 0.22) * math.cos(am)], 0.09), "#fff0c0", 1.3); k.halo(H + [0.28, (r + 0.22) * math.sin(am), (r + 0.22) * math.cos(am)], 0.40, "#ffd070", 0.30, (1, 0, 0))
    k.T("gold", mf.beam(tuple(H + [0.18, 0.02, -3.6]), tuple(H + [0.18, 0.02, 3.6]), 0.24, 0.26)); k.poster("chef", (ST + 0.40, 4.92, cz), (1, 0, 0), 2.15, 2.15, frame_="gold"); [k.poster("medal", (ST + 0.36, 4.35, cz + s * 1.95), (1, 0, 0), 0.8, 0.8, -8 * s, "gold") for s in (-1, 1)]
    for i, z in enumerate(np.linspace(-23.2, -16.8, 9)):                     # footlights in shells
        if abs(z - cz) > 0.9:
            k.inked(lathe([(0.0, 0.0), (0.17, 0.05), (0.20, 0.17)], 8, cap_ends=False).rotate(z=-40).move(-8.72, 0.20, z), rgb("#f2b63a")); k.glow(octa((-8.80, 0.36, z), 0.07), "#ffb0a0", 1.2); k.halo((-8.85, 0.45, z), 0.45, "#ff8a70", 0.24, (1, 0, 0))
    for z in (-22.6, -17.4):
        k.lamp((-9.4, 0.9, z), "#ff5a6a", 9.0, 7.0)
    k.flood((-5.8, 7.0, -25.5), (-11.0, 3.8, -20.6), "#ffe0b0", 26.0, 13.0, 24.0, beam=0.7); k.flood((-5.8, 7.0, -14.5), (-11.0, 3.8, -19.4), "#ffe0b0", 26.0, 13.0, 24.0, beam=0.7)
    # two kitchen doors, left and right, that swing both ways
    for z in (-11.5, -28.5):
        with k.here(-11.5, z, 90):
            [k.bx("steel", 1.02, 2.5, 0.07, s * 0.53, 0.02, 0.05, "#c0ccd4") for s in (-1, 1)]; [k.glow(k._disc(np.array([s * 0.53, 1.72, 0.10]), (0, 0, 1), 0.24, 14), "#ffb850", 1.1) for s in (-1, 1)]; [k.T("brass", tor(0.26, 0.03, 14, 4).rotate(x=90).move(s * 0.53, 1.72, 0.10)) for s in (-1, 1)]; [k.bx("brass", 0.92, 0.42, 0.02, s * 0.53, 0.08, 0.09) for s in (-1, 1)]; k.paint("cook:0", (0.53, 1.70, 0.10), (0, 0, 1), 0.36, off=0.024); [k.bx("gold", 0.20, 2.66, 0.18, s * 1.18, 0, 0.06) for s in (-1, 1)]; k.bx("gold", 2.7, 0.24, 0.22, 0, 2.62, 0.07); k.poster("dish:%d" % (z > -20), (0, 3.45, 0.02), (0, 0, 1), 0.95, 0.95, 0, "gold"); k.lamp((0, 1.7, 0.7), "#ffb050", 5.0, 5.0)
    # the bar with its gallery
    k.mass(14.4, 0, -10.8, 18.5, 1.6, -8.0, W, ("panel", "#e8a860"), name="wood bar"); [k.mass(x, 0, -10.8, x + 0.5, h, -8.0, W, ("panel", "#e8a860"), name="wood stair") for x, h in ((13.9, 1.2), (13.4, 0.8), (12.9, 0.4))]
    k.T("brass", mf.beam((14.5, 0.26, -10.92), (18.4, 0.26, -10.92), 0.06, 0.06)); k.glow(box(3.9, 0.05, 0.03).move(16.45, 1.40, -10.83), "#ffb050", 1.2); k.T("gold", box(4.0, 0.10, 0.22).move(16.45, 1.52, -10.86)); [k.card("dish:%d" % i, (14.95 + 1.0 * i, 0.82, -10.81), (0, 0, -1), 0.78, 0.78) for i in range(4)]; k.rail((14.75, 1.6, -10.70), (18.4, 1.6, -10.70), 0.95, "gold", 0.62, kick=False); k.lamp((16.4, 1.1, -11.6), "#ffb050", 6.0, 5.0)
    for y in (2.75, 3.75):                                                   # bottles, jars, and nothing to dance to
        k.card("jars", (16.0, y, -8.02), (0, 0, -1), 1.9, 0.92, off=0.02); k.card("shelfstuff:0", (17.6, y, -8.02), (0, 0, -1), 1.2, 0.92, off=0.02); k.bx("gold", 3.3, 0.07, 0.30, 16.65, y - 0.52, -8.16)
    [flask(k, 15.2 + 0.24 * i, 4.24, -8.18, rgb(("#e04a34", "#3fbf8a", "#f2b63a", "#6a5af0")[i % 4]), 0.42) for i in range(12)]; k.bx("gold", 3.3, 0.07, 0.30, 16.65, 4.18, -8.16); k.lamp((16.6, 3.2, -9.0), "#ffd080", 6.0, 6.0); [k.T("leather", cyl(0.20, 0.09, 9).move(x, 0.80, -11.45), "#c8203a") or k.T("brass", rod((x, 0, -11.45), (x, 0.8, -11.45), 0.03)) for x in (15.2, 16.2, 17.2)]
    # the east wall: dishes hang like ancestors, a round window like a slice of lemon
    portal(k, 18.5, -22.4, 270, 2.6, 2.8, "#e8a82e"); [k.poster("dish:%d" % (i % 4), (18.46, 4.25 + 0.25 * (i % 2), z), (-1, 0, 0), 2.0, 2.0, (0, -2, 0, 3)[i], "gold") for i, z in enumerate((-27.0, -23.6, -16.4, -12.9))]
    c = np.array([18.44, 6.85, cz]); k.glow(k._disc(c, (-1, 0, 0), 1.25, 24), "#ffe07a", 1.05); k.T("gold", tor(1.30, 0.13, 24, 5).rotate(z=90).move(*c)); [k.T("gold", rod(c + [-0.05, 0.16 * math.sin(a), 0.16 * math.cos(a)], c + [-0.05, 1.25 * math.sin(a), 1.25 * math.cos(a)], 0.055)) for a in np.arange(8) * math.pi / 4 + 0.39]; k.T("gold", octa(c + [-0.06, 0, 0], 0.2)); k.halo(c + [-0.3, 0, 0], 2.6, "#ffe07a", 0.24, (-1, 0, 0)); k.lamp((16.8, 6.4, cz), "#ffe090", 14.0, 9.0)
    for i in range(9):
        k.T("brass", rod((18.52, 1.15, -16.1 + 0.375 * i), (18.52, 2.45, -16.1 + 0.375 * i), 0.024))
    k.poster("chef", (10.6, 3.45, -8.02), (0, 0, -1), 2.7, 2.7, frame_="gold"); [k.poster("medal", (10.6 + e * 2.15, 3.3, -8.02), (0, 0, -1), 0.95, 0.95, 5 * e, "gold") for e in (-1, 1)]; k.flood((10.6, 6.2, -11.4), (10.6, 3.4, -8.1), "#fff0c8", 12.0, 7.0, 28.0, beam=0.5, size=0.16)
    # carpets: the way to the stage, and the ring over which the chandelier hangs
    carpet(k, -8.4, -21.2, -0.35, -18.8, ("velvet", "#d0283c")); carpet(k, 7.35, -21.2, 14.6, -18.8, ("velvet", "#d0283c"), step=1.0); [carpet(k, x0, z, x1, z + 0.12, ("panel", "#f2b63a"), 0.016) for x0, x1 in ((-8.4, -0.35), (7.35, 14.6)) for z in (-21.2, -18.92)]; carpet(k, 14.6, -24.2, 18.4, -18.8, ("velvet", "#d0283c"))
    disk(k, C09, 3.30, 3.90, ("velvet", "#d0283c"), n=44); disk(k, C09, 3.12, 3.30, ("panel", "#f2b63a"), y=0.016, n=44); disk(k, C09, 3.90, 4.05, ("panel", "#f2b63a"), y=0.016, n=44)
    k.T("gold", tor(1.25, 0.13, 20, 5).move(cx, 8.72, cz)); [k.T("gold", mf.beam((cx + 0.2 * math.cos(a), 8.74, cz + 0.2 * math.sin(a)), (cx + 1.25 * math.cos(a), 8.74, cz + 1.25 * math.sin(a)), 0.14, 0.10)) for a in np.arange(8) * math.pi / 4 + 0.39]
    # chairs and ferns along the walls, a trolley with something under silver
    for x, z, yaw in ((0.0, -8.75, 180), (1.5, -8.75, 180), (6.6, -8.75, 180), (8.1, -8.75, 180), (0.0, -31.25, 0), (1.5, -31.25, 0), (6.6, -31.25, 0), (8.1, -31.25, 0), (17.9, -28.5, 270), (17.9, -27.2, 270), (17.9, -18.4, 270), (17.9, -12.4, 270)):
        with k.here(x, z, yaw):
            k.chair(rgb("#f2b63a") / rgb("#b87a42"), rgb("#d8243c") / rgb("#8a4a34"))
    for x, z, q in ((-6.8, -8.9, 1), (-6.8, -31.1, 2), (12.35, -31.2, 3), (17.7, -31.2, 4), (12.2, -8.8, 5), (17.8, -25.2, 6)):
        with k.here(x, z):
            k.palm(1.9, False, seed=q)
    with k.here(9.6, -30.9, 8):
        k.bx("white", 1.1, 0.80, 0.62, 0, 0.12, 0); k.bx("gold", 1.2, 0.05, 0.70, 0, 0.92, 0); k.inked(lathe([(0.34, 0.0), (0.33, 0.16), (0.20, 0.33), (0.0, 0.38)], 12).move(0, 0.97, 0), rgb("#d8e4f0")); k.T("steel", octa((0, 1.40, 0), 0.05)); [k.candle((s * 0.46, 0.97, 0.1), 0.22) for s in (-1, 1)]; k.block((0, 0.5, 0), (1.2, 1.0, 0.7), "wood trolley"); tentacle(k, [(0.30, 1.0, 0.1), (0.48, 1.02, 0.28), (0.55, 0.86, 0.40), (0.50, 0.62, 0.42)], 0.05, 0.015, "#e04a34", 4, (0, 0, 1))
    with k.here(14.7, -28.3, 128):
        piano(k)
    # light
    k.lamp((cx, 6.6, cz), "#ffd48a", 90.0, 18.0); k.lamp((11.5, 5.4, -20), "#ffd48a", 20.0, 12.0); [k.lamp((x, 4.6, z), "#c88aff", 9.0, 10.0) for x in (-8.5, 15.5) for z in (-28.5, -12.0)]
    k.flood((13.9, 7.6, -20.0), (12.4, 0.2, -20.0), "#fff4d8", 34.0, 12.0, 11.0, beam=0.97, a=0.24); disk(k, (12.5, -20), 0.0, 0.95, ("panel", "#ffd070"), y=0.02, n=20); put(k, "09")


def piano(k):
    """A concert grand. The chef found the only proper use for it: coals below, strings as the grate, fish on top."""
    q = [(-0.78, -1.0), (0.78, -1.0), (0.78, 0.05), (0.62, 0.45), (0.24, 0.72), (0.10, 1.10), (-0.10, 1.38), (-0.42, 1.46), (-0.78, 1.36)]; body = mf.prism([(float(a), float(b)) for a, b in q], 0.32); lo, _ = body.bounds(); k.inked(body.move(0, 0.60 - lo[1], 0), rgb("#4a3a78")); y = 0.92
    for (x0, z0), (x1, z1) in zip(q, q[1:] + q[:1]):
        k.T("indigo", mf.beam((x0 * 0.96, y + 0.05, z0 * 0.97), (x1 * 0.96, y + 0.05, z1 * 0.97), 0.09, 0.16), "#5a4a98")
    c = np.array([-0.12, y + 0.012, 0.10]); g = np.array([(x * 0.93, y + 0.012, z * 0.93) for x, z in q]); m = mf.Mesh(np.concatenate([[c], g]), np.array([(0, 1 + (i + 1) % len(g), 1 + i) for i in range(len(g))]), np.tile([0, 1.0, 0], (len(g) + 1, 1)), np.zeros((len(g) + 1, 2))); m.C[:, :3] = rgb("#ff7a2a"); m.C[0, :3] = rgb("#ffd870"); k.B("glow", m)
    for i in range(9):                                                       # strings
        x = -0.68 + 0.16 * i; z1 = float(np.interp(x, (-0.78, -0.42, -0.10, 0.10, 0.24, 0.62, 0.78), (1.30, 1.40, 1.32, 1.05, 0.68, 0.42, 0.02))); k.T("steel", rod((x, y + 0.12, -0.88), (x, y + 0.12, z1), 0.012))
    hinge = np.array([-0.80, y + 0.14, 0.0]); a = math.radians(48); lid = mf.prism([(float(u) + 0.78, float(v)) for u, v in q], 0.05); k.inked(lid.rotate(z=math.degrees(a)).move(*hinge), rgb("#5a4a98")); k.T("brass", rod((0.62, y + 0.12, 0.05), (0.12, y + 0.14 + 0.92 * math.tan(a), 0.05), 0.018))
    for x, z in ((-0.62, -0.75), (0.62, -0.75), (-0.40, 1.12)):
        k.inked(lathe([(0.05, 0.0), (0.07, 0.10), (0.10, 0.60)], 8).move(x, 0, z), rgb("#4a3a78")); k.T("brass", tor(0.07, 0.025, 8, 3).move(x, 0.04, z))
    k.T("indigo", box(1.56, 0.12, 0.36).move(0, 0.64, -1.15), "#5a4a98"); k.P(box(1.40, 0.05, 0.26).move(0, 0.76, -1.17), "#fff6ea"); [k.P(box(0.05, 0.05, 0.15).move(-0.62 + 0.115 * i, 0.80, -1.10), "#2b2440") for i in range(12) if i % 7 not in (2, 6)]
    for x, z, t, w in ((-0.25, 0.05, "#ff9a6a", 1.0), (0.22, -0.42, "#6ab8e0", 0.8)):       # dinner
        k.inked(mf.lathe([(0.0, -0.55), (0.12, -0.45), (0.21, -0.12), (0.17, 0.18), (0.05, 0.46), (0.04, 0.50)], 10).scale(w, w, 0.5 * w).rotate(z=90).rotate(x=-70).move(x, y + 0.24, z), rgb(t), "soft"); [k.inked(box(0.03, 0.22 * w, 0.05).rotate(z=90 + e * 34).rotate(x=-70).move(x - 0.58 * w, y + 0.22, z + 0.07 * e), rgb(t) * 0.8) for e in (-1, 1)]
    k.halo((0, y + 0.3, 0.1), 1.3, "#ff8a3a", 0.22, (0, 1, 0)); [k.paint("steam", (x, y + 0.75, z), (0, 0, -1), 0.8, off=0.03) for x, z in ((-0.30, 0.0), (0.25, -0.4))]; k.block((0, 0.55, 0.1), (1.6, 1.1, 2.6), "wood piano"); k.lamp((0.2, 1.6, -0.2), "#ff8a3a", 13.0, 5.5)


def _flat(k, m, color):
    """Plain trim color on a loose mesh."""
    m.UV = np.float32(k.frames.skin.uv(("flat",), np.full(m.nv, 0.5), np.full(m.nv, 0.5))); m.C[:, :3] = np.float32(rgb(color) * 1.16); return m


def r10(k):
    k.into("10"); portal(k, -12, -20, 270, 2.2, 2.6, "#e8a82e"); portal(k, -20, -20, 90, 2.2, 2.6, "#5a5a70"); D = ("steel", "#6a7090")
    for z0, z1, s in ((-18.05, -18.0, "+z"), (-22.0, -21.95, "-z")):         # the landing: bare plates, no room of its own
        k.mass(-20, 0, z0, -16.15, 4.0, z1, D, solid=False, skip=(s, "-x"))
    for z in (-21.93, -18.07):                                               # the rails of the shutter
        k.T("iron", box(0.34, 4.0, 0.16).move(-16.0, 0, z), "#4a4a60"); k.T("mustard", box(0.10, 4.0, 0.06).move(-15.86, 0, z + (0.09 if z < -20 else -0.09)))
    k.T("iron", box(0.60, 0.34, 3.9).move(-16.0, 3.64, -20)); [k.glow(octa((-15.68, 3.80, -20.75 + 0.5 * i), 0.07), ("#ffb040", "#5a3a30", "#5a3a30", "#5a3a30")[i], 1.2) for i in range(4)]; k.halo((-15.6, 3.80, -20.75), 0.4, "#ffb040", 0.35, (1, 0, 0)); carpet(k, -16.45, -21.9, -15.55, -18.1, ("steel", "#d8a03a"))
    for z, s in ((-18.0, -1), (-22.0, 1)):                                   # slits with the shaft behind
        k.T("brass", box(2.76, 0.09, 0.09).move(-14, 1.42, z + s * 0.04)); k.T("brass", box(2.76, 0.09, 0.09).move(-14, 1.79, z + s * 0.04)); [k.T("iron", rod((-15.0 + 0.55 * i, 1.5, z - s * 0.5), (-15.0 + 0.55 * i, 1.8, z - s * 0.5), 0.03)) for i in range(5)]; k.lamp((-14, 1.65, z - s * 0.45), "#6a9aff", 2.4, 3.5); lit(k, (-14, 1.65, z - s * 0.78), (0, 0, s), 2.5, 0.08, "#4a6ac8", 0.8)
        k.T("brass", mf.beam((-15.7, 0.98, z + s * 0.14), (-12.2, 0.98, z + s * 0.14), 0.08, 0.08)); [k.T("brass", rod((x, 0.98, z + s * 0.14), (x, 0.98, z), 0.025)) for x in (-15.3, -14, -12.6)]
    k.poster("awful", (-14.0, 2.62, -18.0), (0, 0, -1), 2.1, 1.05, -5, "gold"); k.poster("nomusic", (-14.9, 2.62, -22.0), (0, 0, 1), 0.85, 0.85); k.poster("menu:0", (-13.0, 2.78, -22.0), (0, 0, 1), 0.72, 1.44, 3); k.paint("scratch", (-15.1, 0.62, -18.0), (0, 0, -1), 0.75, 8); k.paint("bite", (-12.7, 0.62, -18.0), (0, 0, -1), 0.62); k.paint("bite", (-15.0, 0.60, -22.0), (0, 0, 1), 0.52, 40); k.paint("scratch", (-13.2, 0.58, -22.0), (0, 0, 1), 0.7, -70); k.paint("scratch", (-12.0, 1.2, -18.5), (-1, 0, 0), 0.6, 20)
    k.cage_lamp((-14, 3.98, -20), (0, -1, 0), "#ffc878", 13.0, 7.0, 1.7); k.card("fan", (-14, 3.99, -21.2), (0, -1, 0), 0.9, 0.9, up=(1, 0, 0)); carpet(k, -15.4, -21.4, -12.4, -18.6, ("velvet", "#a83a5a"))
    k.tube_lamp((-18.0, 3.95, -21.0), (-18.0, 3.95, -19.0), "#9ab8ff", 8.0, 7.0); k.pipe([(-19.9, 3.55, -18.3), (-16.3, 3.55, -18.3)], 0.10, "#5a5a78", 1.6); k.pipe([(-19.9, 3.55, -21.7), (-16.3, 3.55, -21.7)], 0.10, "#5a5a78", 1.6); k.card("grille", (-18.2, 2.2, -21.95), (0, 0, 1), 0.9, 0.9, off=0.03)
    k.paint("boss", (-18.0, 1.72, -18.05), (0, 0, -1), 2.7, 0, off=0.03); k.paint("splat:1", (-18.9, 0, -20.8), (0, 1, 0), 0.8, 50, up=(0, 0, 1), off=0.024); k.paint("scratch", (-17.0, 1.0, -21.95), (0, 0, 1), 0.9, 12, off=0.03); k.poster("medal", (-19.2, 2.25, -21.95), (0, 0, 1), 0.55, 0.55, 6, "gold")
    put(k, "10", [("foe1", -18.2, -19.0, 90), ("foe2", -18.2, -21.0, 90), ("foe3", -17.2, -19.4, 90), ("foe4", -17.2, -20.6, 90), ("item2", -18.6, -20.0, 90), ("item3", -17.4, -20.0, 90)])


def r11(k):
    k.into("11"); portal(k, -20.5, -20, 270, 2.2, 2.6, "#d8743a"); portal(k, -52.5, -20, 90, 2.2, 2.6, "#a8f0d8", None); COOL = ("gloss", "#7ad8e0")
    for x0, x1 in ((-24.85, -20.5), (-27.85, -26.15), (-30.85, -29.15), (-38.35, -32.15), (-40.85, -39.65), (-43.35, -42.15), (-52.5, -44.65)):     # where you may stand: cool tiles; where not: burnt metal
        carpet(k, x0, -22.5, x1, -17.5, COOL)
        for x in (x0, x1):
            if -45 < x < -24:
                carpet(k, x - 0.05, -22.5, x + 0.05, -17.5, ("steel", "#ffb040"), 0.018)
    for b in BURN:
        for s in (-1, 1):
            k.glow(box(1.0, 0.05, 0.04).move(b, 0.03, -20 + s * 2.46), "#ff7a2a", 1.2)
        k.lamp((b, 0.55, -20), "#ff6a24", 4.6, 5.0); k.halo((b, 0.12, -20), 1.3, "#ff6a24", 0.12, (0, 1, 0))
    r = np.random.default_rng(11)
    for x0, x1, s in ((-33.0, -23.6, -1), (-28.6, -23.6, 1), (-45.6, -37.6, -1), (-45.6, -37.6, 1)):
        z = -20 + s * 2.5; L = x1 - x0; n = max(2, int(round(L / 1.95))); w = L / n; zf = z - s * 0.0; zb = z + s * 0.6
        for i in range(n):
            x = x0 + w * (i + 0.5); k.bx("steel", w - 0.02, 0.92, 0.50, x, 0, (zf + zb) / 2 + s * 0.05, "#7a8090"); k.card("range", (x, 0.46, zf + s * 0.055), (0, 0, -s), w - 0.04, 0.90, off=0.014); k.bx("black", w, 0.05, 0.60, x, 0.92, zf + s * 0.30)
            for j, u in enumerate((-w / 4, w / 4)):
                xx = x + u; q = int(r.integers(0, 5)); fire(k, xx, 0.97, zf + s * 0.28, 0.13, "#ff8a2a", 5, 0.09, "#ffd24a")
                if q < 3:
                    pot(k, xx, 1.02, zf + s * 0.28, (0.17, 0.20, 0.15)[q], (0.26, 0.34, 0.20)[q], ("#d8743a", "#a8b0c0", "#e04a34")[q], "#f2c23a" if q == 1 else None, 1.57, 9); k.paint("steam", (xx, 1.72, zf + s * 0.40), (0, 0, -s), 0.7) if q == 0 else None
                elif q == 3:
                    k.paint("flame", (xx, 1.36, zf + s * 0.30), (0, 0, -s), 0.75)
                else:
                    with k.here(xx, zf + s * 0.28, 0 if s < 0 else 180, 1.02):
                        pan_(k, 0.17, "#4a4560", 0.24)
            k.lamp((x, 1.7, z - s * 0.35), "#ff9a4a", 1.5, 3.2)
        k.mass(x0 - 0.10, 2.28, min(z, z - s * 0.52), x1 + 0.10, 2.50, max(z, z - s * 0.52), ("hood", "#e88040"), None, ("steel", "#5a3040"), solid=False, under=True, skip=("+z" if s > 0 else "-z",)); skin(k, patch((x0 - 0.10, 2.50, z - s * 0.52), (x1 + 0.10, 2.50, z - s * 0.52), (x1 - 0.25, 3.35, z - s * 0.06), (x0 + 0.25, 3.35, z - s * 0.06), (0.5 * (x0 + x1), 2.4, z + s * 1.0)), ("hood", "#d8743a")); k.T("brass", rod((x0 - 0.1, 2.26, z - s * 0.54), (x1 + 0.1, 2.26, z - s * 0.54), 0.03))
        for i in range(int(L / 0.9)):                                        # what hangs from the edge of a hood
            x = x0 + 0.45 + i * 0.9
            if i % 3 == 0:
                [k.card("ticket", (x, 2.05, z - s * 0.56), (0, 0, e), 0.42, 0.42, off=0.006) for e in (-1, 1)]
            elif i % 3 == 1:
                k.T("steel", rod((x, 2.26, z - s * 0.54), (x, 1.90, z - s * 0.54), 0.012)); k.T("steel", sph(0.05, 6, 4).move(x, 1.87, z - s * 0.54))
            else:
                cymbal(k, (x, 2.05, z - s * 0.56), (0, 0, -s), 0.16)
        k.paint("grease", ((x0 + x1) / 2, 2.32, z - s * 0.53), (0, 0, -s), 0.42, off=0.02)
    tentacle(k, [(-25.0, 1.25, -17.22), (-25.05, 1.65, -17.30), (-24.75, 1.95, -17.45), (-24.85, 2.15, -17.62), (-25.15, 2.10, -17.70)], 0.075, 0.02, "#e04a34", 5, (0, 0, -1))
    # the sluice in front of the last door: two stone posts with ovens in them
    for z0, z1, s in ((-22.5, -21.62, 1), (-18.38, -17.5, -1)):
        k.mass(-49.0, 0, z0, -46.0, 2.6, z1, ("brick", "#c0583a"), name="stone post"); f = z1 if s > 0 else z0; k.T("copper", box(3.16, 0.16, 0.96).move(-47.5, 2.6, (z0 + z1) / 2)); [k.card("oven", (x, 1.22, f), (0, 0, s), 1.36, 1.36, off=0.014) for x in (-48.25, -46.75)]; k.lamp((-47.5, 1.3, f + s * 0.6), "#ff9a3a", 4.0, 4.0); pot(k, -47.0, 2.76, (z0 + z1) / 2, 0.24, 0.26, "#d8743a", "#f2c23a"); pot(k, -48.1, 2.76, (z0 + z1) / 2, 0.20, 0.20, "#98a6b4")
    k.poster("nomusic", (-51.0, 1.75, -17.5), (0, 0, -1), 0.8, 0.8); k.poster("dish:3", (-51.0, 1.75, -22.5), (0, 0, 1), 0.8, 0.8, 4, "gold"); k.poster("medal", (-22.0, 1.75, -17.5), (0, 0, -1), 0.6, 0.6, 0, "gold"); k.poster("dish:2", (-22.0, 1.75, -22.5), (0, 0, 1), 0.75, 0.75, -4, "gold"); k.poster("menu:0", (-34.5, 1.62, -17.5), (0, 0, -1), 0.8, 1.6); k.poster("dish:1", (-32.7 + 0.2, 1.7, -17.5), (0, 0, -1), 0.7, 0.7, 3, "gold"); k.card("clock", (-35.8, 1.8, -17.5), (0, 0, -1), 0.7, 0.7, off=0.03)
    k.lamp((-29.9, 0.62, -17.3), "#b8ff7a", 0.7, 1.6); k.paint("mouse", (-31.0, 0.17, -17.505), (0, 0, -1), 0.30)
    k.pipe([(-20.7, 3.82, -20.9), (-52.3, 3.82, -20.9)], 0.13, "#d8743a", 3.0); k.pipe([(-20.7, 3.82, -19.1), (-52.3, 3.82, -19.1)], 0.10, "#5aa8b8", 3.0)
    for x in (-22.4, -28.9 + 0.4, -35.4, -41.5, -46.0, -50.7):
        k.tube_lamp((x - 0.5, 3.92, -20), (x + 0.5, 3.92, -20), "#7fe8ff", 5.0, 6.0, lamps=1)
    for x in (-24.6, -34.0, -46.0 + 0.0):
        q = [(x, 0 if x > -45 else 2.9, -22.44), (x, 2.93, -22.44), (x, 3.93, -21.28), (x, 3.93, -18.72), (x, 2.93, -17.56), (x, 0 if x > -45 else 2.9, -17.56)]
        [k.T("copper", mf.beam(a, b, 0.16, 0.10)) for a, b in zip(q[:-1], q[1:]) if math.dist(a, b) > 0.2]
    put(k, "11", [("item3", -23.4, -18.6, 180)])


def r12(k):
    k.into("12"); portal(k, -53.0, -20, 270, 2.2, 2.6, "#e8703a"); portal(k, -61, -12.0, 180, 3.0, 3.0, "#e8703a", "oven", None, 2.4, 0.8)
    with k.here(-65.2 + 0.9, -20.0):                                         # the island: a kitchen of small machines
        k.mass(-0.9, 0, -1.0, 0.9, 0.97, 1.0, ("gloss", "#ff9ac8"), solid=False); k.mass(-0.96, 0.97, -1.06, 0.96, 1.05, 1.06, ("steel", "#f0fff8"), solid=False, under=True); k.block((0, 0.525, 0), (1.8, 1.05, 2.0), "metal island"); k.inked(cyl(0.16, 0.05, 9).move(-0.45, 1.05, 0.55), rgb("#4a4560")); k.T("steel", rod((-0.58, 1.1, 0.55), (-0.45, 1.42, 0.55), 0.03)); k.inked(cyl(0.05, 0.30, 8).rotate(x=0, z=25).move(-0.42, 1.22, 0.55), rgb("#f0fff8")); k.inked(sph(0.09, 8, 5).scale(1, 1.2, 1).move(-0.42, 1.16, 0.60), rgb("#fff6ea"))
        for x, z, c, h in ((0.45, 0.6, "#a8e84a", 0.34), (0.55, 0.25, "#ff5d9f", 0.24), (0.30, -0.45, "#f2b632", 0.28)):
            k.inked(lathe([(0.10, 0.0), (0.10, h * 0.45), (0.035, h * 0.75), (0.035, h)], 8).move(x, 1.05, z), rgb(c)); k.glow(octa((x + 0.02, 1.05 + h + 0.10, z), 0.025), c, 1.1)
    for z in (-18.2, -23.0):                                                 # two towers of jars
        cx_, cz_ = -58.0, z + 0.6; k.block((cx_, 1.0, cz_), (1.2, 2.0, 1.2), "metal column"); k.T("steel", box(1.26, 0.07, 1.26).move(cx_, 1.95, cz_), "#e8fff4"); k.T("steel", box(1.26, 0.09, 1.26).move(cx_, 0, cz_), "#e8fff4")
        for j in range(3):
            [k.card("jars", (cx_ + n[0] * 0.58, 0.41 + 0.62 * j, cz_ + n[2] * 0.58), n, 1.16, 0.62) for n in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1))]
        with k.here(cx_, cz_, 30, 2.02):
            k.inked(lathe([(0.32, 0.0), (0.34, 0.12), (0.22, 0.34), (0.0, 0.42)], 9), rgb("#ff9ac8"), "soft"); k.T("tomato", sph(0.08, 7, 4).move(0, 0.46, 0))
    # specimens: every jar holds something that once was loud
    J = [("#7af0a8", "#38c078"), ("#ff8ac8", "#e0408a"), ("#ffd86a", "#e8a020"), ("#8ae0ff", "#38a0e0")]
    for n, (x, z, yaw) in enumerate(NICHES12):
        a, b = J[n % 4]
        with k.here(x, z, yaw, 0.35):
            lit(k, (0, 1.45, -0.88), (0, 0, 1), 1.46, 2.86, a, 0.95); k.T("steel", cyl(0.60, 0.16, 12).move(0, 0, -0.42), "#e0f0ec"); k.T("steel", cyl(0.60, 0.20, 12).move(0, 2.40, -0.42), "#e0f0ec"); k.T("black", tor(0.60, 0.04, 12, 3).move(0, 0.18, -0.42)); k.T("black", tor(0.60, 0.04, 12, 3).move(0, 2.38, -0.42)); m = cyl(0.56, 2.24, 14, False).move(0, 0.16, -0.42); m.C[:, :3] = rgb(a); m.C[:, 3] = 0.20; k.beams.append(k._in(m))
            if n in (0, 5):
                guitar_(k, 0.0, 0.52, -0.42, 0, ("#e04a34", "#5a4af0")[n > 0], 7, 1.45, tag=False)
            elif n in (1, 6):
                with k.here(0.10, -0.42, 0, 0.48):
                    tuba(k, 1.45)
            elif n in (2, 7):                                                # a carrot with a mustache
                k.inked(lathe([(0.0, 0.42), (0.10, 0.75), (0.22, 1.35), (0.24, 1.62), (0.10, 1.74), (0.0, 1.75)], 10).move(0, 0, -0.42), rgb("#ff8a2a"), "soft"); [k.inked(lathe([(0.0, 1.72), (0.05, 1.85), (0.02, 2.15), (0.0, 2.2)], 5).rotate(z=e * 9).move(e * 0.10, 0, -0.42), rgb("#4ac060")) for e in (-1, 0, 1)]; [k.inked(k._disc(np.array([s * 0.09, 1.46, -0.17]), (0, 0, 1), 0.05, 9), rgb("#fff6ea")) for s in (-1, 1)]; [k.T("black", octa((s * 0.09, 1.455, -0.155), 0.022)) for s in (-1, 1)]; [k.T("black", mf.beam((0, 1.30, -0.17), (s * 0.18, 1.24, -0.20), 0.07, 0.04)) for s in (-1, 1)]
            else:                                                            # an accordion, or a heap of cymbals
                [cymbal(k, (0.04 * (-1) ** i, 0.55 + 0.27 * i, -0.42), (0.10 * (-1) ** i, 1, 0.10), 0.42 - 0.02 * i) for i in range(6)]
            [k.glow(octa((0.40 * math.cos(i * 2.4), 0.5 + 0.30 * i, -0.42 + 0.40 * math.sin(i * 2.4)), 0.028), "#ffffff", 1.1) for i in range(6)]
            k.lamp((0, 1.4, 0.55), b, 5.0, 5.0); k.lamp((0, 1.3, -0.12), a, 2.0, 2.0); [k.P(box(0.14, 3.06, 0.14).move(s * 0.82, -0.05, 0.05), "#d8ece4") for s in (-1, 1)]; k.P(box(1.78, 0.18, 0.18).move(0, 2.92, 0.06), "#d8ece4"); k.P(box(1.78, 0.14, 0.24).move(0, -0.14, 0.09), "#d8ece4"); k.block((0, 1.4, -0.42), (1.2, 2.9, 0.9), "glass jar")
    for n, (x, z, yaw) in enumerate(NICHES12):                               # juice on its way to the lamp
        f = np.array([math.sin(math.radians(yaw)), math.cos(math.radians(yaw))]); a = np.array([x, z]) + f * 0.16; q = np.array([-61.0, -20.0]) - a; b = a + q * (1 - 1.55 / np.linalg.norm(q)); m = a + q * 0.30; h = float(k.cur.roof(m[0], m[1])) - 0.30; c = J[n % 4][1]; k.pipe([(a[0], 3.35, a[1]), (a[0], 3.95, a[1]), (m[0], h, m[1]), (b[0], 5.62, b[1])], 0.10, c, 0, seg=7); k.T("steel", cyl(0.16, 0.12, 9).move(a[0], 3.30, a[1])); k.T("steel", sph(0.15, 8, 5).move(m[0], h, m[1])); [k.glow(octa((a[0] + (m[0] - a[0]) * t + f[0] * 0.02, 3.95 + (h - 3.95) * t - 0.115, a[1] + (m[1] - a[1]) * t), 0.05), J[n % 4][0], 1.25) for t in (0.2, 0.5, 0.8)]
    k.T("steel", cyl(0.42, 0.40, 12).move(-61, 5.45, -20)); k.T("copper", tor(0.44, 0.05, 12, 4).move(-61, 5.50, -20)); k.glow(sph(0.30, 10, 5).move(-61, 5.42, -20), "#ffd0ea", 1.15)
    # the wall behind the island: his whole taste in one look
    for i in range(3):
        for j in range(3):
            q = (i * 2 + j * 3) % 4; k.poster("dish:%d" % q, (-69.0, 1.35 + 0.98 * j, -20.0 + 0.98 * (i - 1)), (1, 0, 0), 0.82, 0.82) if (i, j) != (1, 1) else k.poster("chef", (-69.0, 1.35 + 0.98, -20.0), (1, 0, 0), 0.90, 0.90, frame_="gold")
    for x in (-61.0,):
        k.card("jars", (x, 2.0, -28.0), (0, 0, 1), 3.2, 1.6, off=0.03); k.bx("steel", 3.4, 0.07, 0.24, x, 1.12, -27.9); k.bx("steel", 3.4, 0.07, 0.24, x, 2.82, -27.9)
    [k.poster("menu:%d" % (s > 0), (-61 + s * 2.75, 1.7, -12.0), (0, 0, -1), 0.85, 1.70) for s in (-1, 1)]; [k.poster("nomusic", (-53.0, 1.9, -20 + s * 2.1), (-1, 0, 0), 0.85, 0.85) for s in (1,)]; k.poster("medal", (-53.0, 1.9, -22.1), (-1, 0, 0), 0.8, 0.8, 0, "gold")
    # the lamp of an operating room; two lines on the floor between which the wind will blow
    for r_, c, p in ((2.30, "#e8fff4", 1.25), (1.35, "#ffb0dc", 1.15)):
        k.glow(tor(r_, 0.075, 26, 4).move(-61, 5.35 if r_ > 2 else 4.95, -20), c, p); k.T("steel", tor(r_, 0.12, 26, 3).move(-61, 5.50 if r_ > 2 else 5.10, -20), "#d8f0e8")
    [k.T("steel", rod((-61 + 1.35 * math.cos(a), 5.1, -20 + 1.35 * math.sin(a)), (-61 + 2.3 * math.cos(a), 5.5, -20 + 2.3 * math.sin(a)), 0.03)) for a in np.arange(6) * math.pi / 3]; [k.T("steel", rod((-61 + 2.3 * math.cos(a), 5.5, -20 + 2.3 * math.sin(a)), (-61 + 2.3 * math.cos(a), 5.98, -20 + 2.3 * math.sin(a)), 0.03)) for a in np.arange(3) * 2.0944]; k.halo((-61, 5.2, -20), 3.4, "#e8fff4", 0.20, (0, 1, 0))
    for x in (-62.6, -59.4):
        carpet(k, x - 0.07, -26.4, x + 0.07, -13.6, ("steel", "#ff5dae"), 0.016)
    [disk(k, (-61, z), 0.85, 1.05, ("steel", "#ff5dae"), 0.016, 24) for z in (-25.6, -14.4)]; [k.glow(tor(0.95, 0.025, 22, 3).move(-61, 0.03, z), "#ff8ac8", 1.1) for z in (-25.6, -14.4)]; [k.paint("splat:%d" % q, (x, 0, z), (0, 1, 0), 0.8, a, up=(0, 0, 1), off=0.02) for q, x, z, a in ((0, -57.0, -15.6, 0), (1, -64.8, -24.4, 90))]
    k.lamp((-61, 4.7, -20), "#e8fff4", 22.0, 11.0); [k.lamp((x, 2.6, z), "#ff6ab8", 5.0, 7.0) for x, z in ((-61, -25.8), (-61, -14.2))]; put(k, "12")


def r13(k):
    k.into("13"); c = C13; R0 = 15.0; portal(k, -61, -11.0, 0, 3.0, 3.0, "#d8743a")
    P = lambda r, a, y: np.array([c[0] + r * math.sin(math.radians(a)), y, c[1] + r * math.cos(math.radians(a))])                                  # noqa: E731
    # the pot: copper as high as a door, soup that lights the whole hall
    n = 48; prof = [(4.42, 0.30), (4.56, 0.55), (4.60, 1.30), (4.60, 2.05), (4.52, 2.28)]
    for (r0, y0), (r1, y1) in zip(prof[:-1], prof[1:]):
        for s in range(0, n, 1):
            a0, a1 = 360 * s / n, 360 * (s + 1) / n; m = patch(P(r0, a0, y0), P(r0, a1, y0), P(r1, a1, y1), P(r1, a0, y1), (c[0], (y0 + y1) / 2, c[1]), 9); m.UV[:, 0] += 2 * math.pi * 4.6 * (s + 0.5) / n; m.UV[:, 1] += y0; skin(k, m, ("hood", "#f08a48"))
    k.T("copper", tor(4.55, 0.17, 40, 6).move(c[0], 2.32, c[1])); k.T("copper", tor(4.64, 0.07, 40, 4).move(c[0], 1.55, c[1]), "#b8562a"); k.T("black", tor(4.36, 0.05, 32, 3).move(c[0], 1.72, c[1]))
    for i in range(24):                                                      # rivets
        q = P(4.62, i * 15 + 7.5, 1.80); k.T("brass", octa(q, 0.07))
    for s in (90, 270):                                                      # handles
        a, b = P(4.75, s - 9, 1.85), P(4.75, s + 9, 1.85); o = P(5.35, s, 1.95) - P(4.75, s, 1.85); k.T("copper", mf.beam(tuple(a), tuple(a + o), 0.20, 0.20)); k.T("copper", mf.beam(tuple(b), tuple(b + o), 0.20, 0.20)); k.T("copper", mf.beam(tuple(a + o), tuple(b + o), 0.24, 0.24))
    k.glow(mf.disc(4.36, 32).move(c[0], 1.60, c[1]), "#ff7a30", 0.95); g = np.random.default_rng(13)
    k.inked(turned(lathe([(4.36, 1.58), (4.44, 2.32)], 32)).move(c[0], 0, c[1]), rgb("#8a3a24"))
    for i in range(26):                                                      # bubbles, dumplings, half a trumpet
        r_, a = float(g.uniform(2.4, 4.1)), float(g.uniform(0, 360)); q = P(r_, a, 1.60); (k.glow(sph(float(g.uniform(0.10, 0.26)), 8, 4).move(*q), "#ffb050", 1.1) if i % 3 else k.inked(sph(float(g.uniform(0.18, 0.30)), 8, 5).scale(1, 0.6, 1).move(*q), rgb(("#fff0d8", "#a8d85a", "#ff8a3a")[i // 3 % 3]), "soft"))
    with k.here(*P(3.6, 200, 0)[[0, 2]], 200, 1.55, -50, 30):
        trumpet(k, 2.4)
    with k.here(*P(3.5, 130, 0)[[0, 2]], 130, 1.2, -20, 14):
        axe(k, "#5a4af0", "bolt", 1.7)
    for a in range(0, 360, 30):                                              # what stops you
        with k.here(*ring(c, 4.4, a), a):
            k.block((0, 1.2, 0), (2.42, 2.4, 0.4), "metal pot")
    # the hearth under it: a ring of grates, and eight dark doors for eight arms
    disk(k, c, 4.70, 5.75, ("steel", "#5a4a5a"), 0.012, 48)
    for i in range(48):
        a = 7.5 * i; near = min(abs((a - q + 180) % 360 - 180) for q in (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5))
        if near > 6:
            q = P(4.98, a, 0.10); k.glow(octa(q, 0.09, 0.22 + 0.08 * (i % 3)), ("#ff7a24", "#ffc040")[i % 2], 1.2)
        k.T("black", mf.beam(tuple(P(4.75, a + 3.75, 0.03)), tuple(P(5.70, a + 3.75, 0.03)), 0.07, 0.05))
    for a in np.arange(8) * 45 + 22.5:
        with k.here(*ring(c, 4.55, a), a):
            k.T("black", np_arch(1.30, 1.30, 0.16)); k.inked(k._disc(np.array([0, 0.62, 0.115]), (0, 0, 1), 0.52, 14), rgb("#241626")); k.T("brass", tor(0.60, 0.07, 14, 4).rotate(x=90).move(0, 0.62, 0.13)); [k.T("brass", box(0.10, 0.62, 0.05).move(s * 0.56, 0, 0.13)) for s in (-1, 1)]
        disk(k, c, 5.95, 11.4, ("hex", "#e8a070"), 0.010, 4, a - 5.5, a + 5.5)
    k.halo((c[0], 0.5, c[1]), 7.0, "#ff7a30", 0.16, (0, 1, 0)); k.halo((c[0], 3.0, c[1]), 6.0, "#ff9a50", 0.22, (0, 1, 0)); disk(k, c, 5.75, 5.95, ("steel", "#f2b63a"), 0.014, 48); disk(k, c, 11.4, 11.62, ("steel", "#f2b63a"), 0.014, 64)
    # over it the hood: a bell of copper as big as a house
    for (r0, y0), (r1, y1), lk in (((5.0, 8.3), (5.0, 8.8), "#ffb050"), ((5.0, 8.8), (3.4, 10.6), "#e07a40"), ((3.4, 10.6), (1.9, 11.9), "#e07a40"), ((1.9, 11.9), (1.6, 14.0), "#c86a3a")):
        for s in range(24):
            a0, a1 = 15 * s, 15 * (s + 1); m = patch(P(r0, a0, y0), P(r0, a1, y0), P(r1, a1, y1), P(r1, a0, y1), (c[0], (y0 + y1) / 2 - (0 if r0 == r1 else 0.5), c[1]), 2.2); m.UV[:, 0] += 2 * math.pi * r0 * (s + 0.5) / 24; skin(k, m, ("hood" if lk != "#ffb050" else "steel", lk))
    m = lathe([(4.96, 8.34), (3.3, 9.9), (1.0, 10.9), (0.0, 10.9)], 24); m = m if (m.N[:, 1].mean() < 0) else (m.flip() or m); k.inked(m.move(c[0], 0, c[1]), rgb("#5a2a34")); k.glow(tor(4.2, 0.07, 32, 4).move(c[0], 8.85, c[1]), "#ffd080", 1.2); k.T("brass", tor(5.03, 0.10, 32, 4).move(c[0], 8.32, c[1]))
    for a in range(0, 360, 45):
        k.T("iron", rod(P(4.9, a, 8.8), P(9.5, a, 11.55), 0.05))
    k.light_beam((c[0], 2.1, c[1]), (c[0], 8.3, c[1]), 4.0, 3.3, "#ffb070", 0.10); [k.halo((c[0], y, c[1]), r_, "#ffa050", 0.10, (0, 1, 0)) for y, r_ in ((2.2, 5.6), (4.4, 4.6))]
    # the walls: ovens below, cake above, forks for pillars, candles on every ledge
    for i in range(16):
        a = 22.5 * i; w = 5.92
        with k.here(*ring(c, R0, a), a + 180):
            door = i in (0, 8)
            if i % 2:                                               # an oven as big as a van, with a face
                H_ = 3.0; arc = [(-1.45, 0.45), (-1.45, 1.95)] + [(-1.45 * math.cos(t), 1.95 + 1.45 * math.sin(t)) for t in np.linspace(0, math.pi, 9)[1:-1]] + [(1.45, 1.95), (1.45, 0.45)]; [k.T("copper", mf.beam((p[0], p[1], 0.12), (q[0], q[1], 0.12), 0.26, 0.26)) for p, q in zip(arc, arc[1:] + arc[:1])]
                pts = np.array([(x, y, 0.03) for x, y in arc]); cc = pts.mean(0); m = mf.Mesh(np.concatenate([[cc], pts]), np.array([(0, 1 + j, 1 + (j + 1) % len(pts)) for j in range(len(pts))]), None, np.zeros((len(pts) + 1, 2))); f = np.cross(m.P[m.I[0, 1]] - m.P[m.I[0, 0]], m.P[m.I[0, 2]] - m.P[m.I[0, 0]]); m = m if f[2] > 0 else (m.flip() or m); m.C[:, :3] = rgb("#ff6a24"); m.C[0, :3] = rgb("#ffc858"); k.B("glow", m)
                [k.inked(mf.Mesh(np.array([(s * 0.26, 2.15, 0.06), (s * 0.95, 2.62, 0.06), (s * 0.86, 2.12, 0.06)]), np.array([(0, 1, 2)] if s < 0 else [(0, 2, 1)]), np.tile([0, 0, 1.0], (3, 1)), np.zeros((3, 2))), rgb("#4a1420")) for s in (-1, 1)]; [k.T("black", rod((x, 0.5, 0.10), (x, 1.55, 0.10), 0.045)) for x in np.linspace(-1.15, 1.15, 7)]; k.T("black", rod((-1.4, 1.55, 0.12), (1.4, 1.55, 0.12), 0.055)); k.T("brass", box(3.3, 0.16, 0.55).move(0, 0.30, 0.22)); k.lamp((0, 1.7, 1.3), "#ff7a34", 14.0, 8.0); k.halo((0, 1.7, 0.4), 2.3, "#ff7a34", 0.18)
                if i % 4 == 1:                                               # over them doughnuts, and records dipped in chocolate
                    k.inked(tor(0.82, 0.40, 16, 5).scale(1, 0.62, 1).rotate(x=90).move(0, 6.45, 0.12), rgb("#e8a45a"), "soft"); k.inked(tor(0.82, 0.37, 16, 6).scale(1, 0.62, 1).rotate(x=90).move(0, 6.45, 0.19), rgb(("#ff8ac0", "#8ae0c8")[i // 4 % 2]), "soft"); [k.T(("mustard", "tomato", "indigo", "cream")[j % 4], box(0.05, 0.17, 0.05).rotate(z=j * 67).move((0.82 + 0.12 * (-1) ** j) * math.cos(j * 0.45), 6.45 + (0.82 + 0.12 * (-1) ** j) * math.sin(j * 0.45), 0.40)) for j in range(14)]
                else:
                    k.inked(cyl(1.22, 0.12, 20).rotate(x=90).move(0, 6.45, 0.05), rgb("#4a3048")); [k.T("choc", tor(q, 0.022, 18, 3).rotate(x=90).move(0, 6.45, 0.18), "#7a5a6a") for q in (0.65, 0.92)]; k.inked(cyl(0.40, 0.05, 12).rotate(x=90).move(0, 6.45, 0.17), rgb("#ff9a3a")); k.T("black", octa((0, 6.45, 0.24), 0.07)); k.inked(tor(1.20, 0.13, 20, 4).rotate(x=90).move(0, 6.45, 0.12), rgb("#6a3a34"), "soft")
            elif i in (4, 12):                                               # east and west: the master himself, twice
                k.poster("chef", (0, 2.25, 0.03), (0, 0, 1), 2.7, 2.7, frame_="gold"); [k.poster("medal", (s * 2.05, 2.6, 0.03), (0, 0, 1), 0.85, 0.85, 6 * s, "gold") for s in (-1, 1)]
            elif not door:
                k.poster("nomusic", (0, 2.3, 0.03), (0, 0, 1), 1.9, 1.9, frame_="gold"); [k.poster("dish:%d" % ((i + (s > 0)) % 4), (s * 1.9, 2.3, 0.03), (0, 0, 1), 1.2, 1.2, 4 * s, "gold") for s in (-1, 1)]
            k.inked(lathe([(0.26, -w / 2), (0.26, w / 2)], 8, cap_ends=False).rotate(z=90).move(0, 4.25, 0.12), rgb("#fff4e8"), "soft"); [k.paint("icing", (s * w / 4, 3.72, 0.02), (0, 0, 1), 1.15, aspect=w / 2 / 1.15, off=0.03) for s in (-1, 1)]
            [k.inked(sph(0.26, 7, 4).move(u, 4.52, 0.18), rgb("#e8283c"), "soft") for u in (-1.45, 1.45)]; k.T("wood", rod((-1.45, 4.72, 0.18), (-1.30, 5.05, 0.18), 0.02)); k.T("wood", rod((1.45, 4.72, 0.18), (1.60, 5.05, 0.18), 0.02))
            k.inked(lathe([(0.24, -w / 2), (0.24, w / 2)], 8, cap_ends=False).rotate(z=90).move(0, 8.52, 0.12), rgb("#ff9ab8"), "soft")
            if not door and i % 2 == 0:                                      # tall windows of sugar glass
                k.glow(pane(1.0, 2.9, 5.0), ("#8a6aff", "#6a8aff")[i // 2 % 2], 0.95); [k.T("cream", mf.beam((p[0], p[1], 0.08), (q[0], q[1], 0.08), 0.16, 0.14)) for p, q in edges_(1.0, 2.9, 5.0)]; k.T("cream", rod((0, 5.0, 0.07), (0, 7.9, 0.07), 0.05)); k.T("cream", rod((-0.5, 6.3, 0.07), (0.5, 6.3, 0.07), 0.05)); k.lamp((0, 6.2, 1.4), "#5a4aff", 24.0, 9.5); k.lamp((0, 3.0, 3.2), "#6a5aff", 11.0, 6.0); k.light_beam((0, 6.4, 0.2), (0, 2.2, 5.0), 0.5, 1.2, "#8a7aff", 0.12)
        with k.here(*ring(c, 15.0 / math.cos(math.pi / 16) - 0.42, a + 11.25), a + 11.25 + 180):          # in every corner
            fork(k, i % 2 == 0)
    # the rose window: a pizza, of course
    q = np.array([c[0], 6.55, c[1] + R0 - 0.06])
    for i in range(8):
        a0, a1 = i * math.pi / 4 + 0.05, (i + 1) * math.pi / 4 - 0.05; pts = [q + [0.18 * math.cos((a0 + a1) / 2), 0.18 * math.sin((a0 + a1) / 2), 0]] + [q + [1.62 * math.cos(t), 1.62 * math.sin(t), 0] for t in np.linspace(a0, a1, 5)]; m = mf.Mesh(np.array(pts), np.array([(0, j, j + 1) for j in range(1, 5)]), None, np.zeros((6, 2))); f = np.cross(m.P[1] - m.P[0], m.P[2] - m.P[0]); m = m if f[2] < 0 else (m.flip() or m); m.C[:, :3] = rgb(("#ffd24a", "#ffc038")[i % 2]); k.B("glow", m); am = (a0 + a1) / 2; [k.glow(k._disc(q + [r_ * math.cos(am + e), r_ * math.sin(am + e), -0.02], (0, 0, -1), 0.17, 10), "#f0483a", 1.05) for r_, e in ((1.18, 0.16), (0.72, -0.12))]
    k.T("wood", tor(1.75, 0.17, 26, 6).rotate(x=90).move(*q), "#d8944a"); k.halo(q - [0, 0, 0.4], 3.4, "#ffd060", 0.30); k.lamp((c[0], 6.2, c[1] + 12.6), "#ffc858", 26.0, 11.0); k.light_beam(q - [0, 0, 0.2], (c[0], 0.5, c[1] + 7.5), 1.3, 2.4, "#ffd070", 0.14)
    # the lift out: a round cage behind the north arch
    with k.here(c[0], 19.0, 180):
        k.T("gold", mf.beam((-2.02, 0, 0.10), (-2.02, 2.1, 0.10), 0.34, 0.30)); k.T("gold", mf.beam((2.02, 0, 0.10), (2.02, 2.1, 0.10), 0.34, 0.30)); ar = [(-2.02 * math.cos(t), 2.1 + 1.68 * math.sin(t), 0.10) for t in np.linspace(0, math.pi, 10)]; [k.T("gold", mf.beam(p, q_, 0.34, 0.30)) for p, q_ in zip(ar[:-1], ar[1:])]; [k.T("brass", rod((x, 0, -0.75), (x, 3.2 - 0.32 * x * x, -0.75), 0.035)) for x in np.linspace(-1.5, 1.5, 9)]; k.T("brass", mf.beam((-1.7, 1.1, -0.75), (1.7, 1.1, -0.75), 0.08, 0.08)); lit(k, (0, 1.6, -2.14), (0, 0, 1), 2.6, 2.8, "#ffd890", 0.9); k.lamp((0, 2.4, -1.2), "#ffd890", 12.0, 8.0); k.poster("medal", (0, 1.95, -2.12), (0, 0, 1), 1.1, 1.1, 0, "gold"); [k.glow(octa((s * 2.02, 2.25, 0.32), 0.09), "#ffe0a0", 1.3) for s in (-1, 1)]
    # four butcher's blocks to jump on when the soup comes
    for i, a in enumerate((45, 135, 225, 315)):
        x, z = PLAN["marks"]["13"]["high%d" % (i + 1)][0::2][:2]
        for s, h, y in ((1.6, 0.4, 0.0), (1.1, 0.8, 0.4)):
            k.mass(x - s, y, z - s, x + s, h, z + s, ("slatwood", "#c86a40"), ("planks", "#ffc070"), solid=False); k.block((x, h / 2, z), (2 * s, h, 2 * s), "wood block"); [k.T("brass", box(2 * s + 0.04, 0.05, 0.05).move(x, h - 0.05, z + e * s)) for e in (-1, 1)]; [k.T("brass", box(0.05, 0.05, 2 * s + 0.04).move(x + e * s, h - 0.05, z)) for e in (-1, 1)]
        k.lamp((x, 3.6, z), "#ffe0a0", 7.0, 6.0); k.paint("splat:0", (x + 0.4, 0.8, z - 0.3), (0, 1, 0), 0.8, a, up=(0, 0, 1), off=0.024, tint=0.9)
    # salt and pepper, big as sentries, beside the door
    for s, t in ((-1, "#fff4e8"), (1, "#4a3a52")):
        x, z = ring(c, 14.42, 180 + s * 15.4); k.inked(lathe([(0.62, 0.0), (0.66, 0.2), (0.46, 1.25), (0.50, 1.45), (0.0, 1.50)], 12).move(x, 0, z), rgb(t)); k.inked(lathe([(0.52, 1.45), (0.56, 1.75), (0.34, 2.10), (0.0, 2.2)], 12).move(x, 0, z), rgb("#c8d4e0")); [k.T("black", octa((x + 0.16 * math.cos(q), 2.17, z + 0.16 * math.sin(q)), 0.04)) for q in (0, 2.1, 4.2)]; k.block((x, 1.1, z), (1.1, 2.2, 1.1), "metal shaker")
    k.lamp((c[0], 3.4, c[1]), "#ff7a34", 60.0, 11.0); k.lamp((c[0], 7.6, c[1]), "#ffb878", 60.0, 16.0); [k.lamp(P(9.5, a, 9.8), "#ff9ac8", 12.0, 10.0) for a in range(45, 405, 90)]; [k.lamp(P(12.6, a, 4.6), "#ffc890", 9.0, 9.0) for a in range(0, 360, 45)]; put(k, "13")


def np_arch(w, h, d):
    """A plate with a round top, standing at the origin, its face at +z."""
    q = [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, h - w / 2)] + [(w / 2 * math.cos(t), h - w / 2 + w / 2 * math.sin(t)) for t in np.linspace(0, math.pi, 9)[1:-1]] + [(-w / 2, h - w / 2)]; return mf.extrude_xy([tuple(map(float, p)) for p in q], d)


def edges_(w, h, y):
    q = [(-w / 2, y), (w / 2, y), (w / 2, y + h - 0.75), (0.0, y + h), (-w / 2, y + h - 0.75)]; return list(zip(q, q[1:] + q[:1]))


def pane(w, h, y):
    """A pointed window, flat, looking along +z."""
    q = np.array([(p[0], p[1], 0.035) for p, _ in edges_(w, h, y)]); m = mf.Mesh(q, np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4)]), np.tile([0, 0, 1.0], (5, 1)), np.zeros((5, 2))); return m


def fork(k, tall):
    """A pillar of this church: a fork as high as the wall, its tines run on into the roof; or a candle on a stand of spoons."""
    c = "gold" if tall else "steel"
    k.block((0, 1.5, 0), (0.6, 3.0, 0.6), "metal fork")
    if tall:
        k.T(c, box(0.52, 0.30, 0.44)); k.T(c, mf.beam((0, 0.3, 0), (0, 4.6, 0), 0.30, 0.22)); k.T(c, box(1.20, 0.34, 0.24).move(0, 6.0, 0)); k.T(c, mf.beam((0, 4.6, 0), (0, 6.1, 0), 0.46, 0.24))
        for x in (-0.48, -0.16, 0.16, 0.48):
            q = [(x, 6.3, 0.0), (x, 8.3, 0.05), (x * 0.95, 9.7, 1.05), (x * 0.85, 11.0, 2.9)]; [k.T(c, mf.beam(a, b, 0.17, 0.17)) for a, b in zip(q[:-1], q[1:])]
    else:
        k.T(c, box(0.46, 0.24, 0.40)); k.T(c, mf.beam((0, 0.24, 0), (0, 3.1, 0), 0.20, 0.16)); k.inked(lathe([(0.08, 3.05), (0.36, 3.22), (0.42, 3.40)], 9, cap_ends=False).move(0, 0, 0.10), rgb("#c8d4e0")); k.inked(lathe([(0.17, 3.2), (0.17, 4.35), (0.0, 4.36)], 8).move(0, 0, 0.10), rgb("#fff4e8"), "soft"); k.glow(octa((0, 4.60, 0.10), 0.09, 0.22), "#ffd070", 1.3); k.halo((0, 4.62, 0.18), 0.85, "#ffc060", 0.32)


ROOMS = [r01, r02, r03, r04, r05, r06, r07, r08, r09, r10, r11, r12, r13]


DIM = {"01": 0.60, "02": 0.60, "03": 0.60, "04": 0.50, "05": 0.60, "06": 0.60, "07": 0.55, "08": 0.50, "09": 0.50, "10": 0.70, "11": 0.65, "12": 0.60, "13": 0.45}      # how much of its lamps a room needs


def assemble(k):
    for f in ROOMS:
        n = len(k.lamps); f(k); k.lamps[n:] = [(p, c, w * DIM[f.__name__[1:]], *rest) for p, c, w, *rest in k.lamps[n:]]


def views(k):
    V = """01-a -0.4 1.65 -4.2 -0.4 1.5 4 95|01-b 3.0 1.65 3.8 -5 1.4 -2.2 95|02-a 0 1.65 6.0 0 0.6 18 90|02-b 0.5 0.85 25.5 -0.6 0.7 12 90|03-a 0 1.65 28.8 0 1.6 42 95|03-b 5.6 1.65 41.4 -4 1.5 31 95
    04-a 7.6 1.65 40 20 1.6 40 90|04-b 31.6 1.65 40.4 18 1.6 39.8 90|05-a 34.4 1.65 40 44 1.6 41 95|05-b 46.4 1.65 35.0 38 1.6 44 95|06-a 41 1.65 31.4 41 1.4 10 90|06-b 41 1.65 -10.6 41 1.5 10 90
    07-a 41 1.65 -13.2 41 2.0 -26 95|07-b 36 1.65 -25.6 46 1.8 -15 95|08-a 32.4 1.65 -20 22 1.2 -20 95|08-b 20.4 1.65 -27 30 1.2 -14 95|09-a 17.8 1.65 -22.4 0 2.8 -20 95|09-b -10.2 2.05 -18 10 2.4 -21 95|09-c 0 1.65 -30.6 8 2.8 -14 95
    10-a -12.6 1.65 -20.6 -20 1.5 -19.6 95|10-b -19.6 1.65 -19 -12 1.5 -20.6 95|11-a -21.0 1.65 -20 -36 1.3 -20 90|11-b -51.4 1.65 -20.5 -36 1.3 -19.6 90|12-a -53.8 1.65 -20 -66 1.9 -20.4 95|12-b -67.4 1.65 -24 -56 1.8 -16 95
    13-a -61 1.65 -10.4 -61 3.6 6 100|13-b -49 1.65 6 -66 3.0 2 100|13-c -61 1.65 17.6 -61 4.4 0 100"""
    for q in (V + os.environ.get("F2_EXTRA", "")).replace("\n", "|").split("|"):                 # F2_EXTRA="|05-z x y z tx ty tz fov": more looks, for the builder
        n, *v = q.split(); v = list(map(float, v)); k.view(n, n[:2], v[:3], v[3:6], v[6])


if __name__ == "__main__":
    paint.materials(K); pk.run(K, plan, assemble, views)
