#!/usr/bin/env python3
"""GRAVE SHIFT, second and third coat: a night hospital whose patient is the moon and whose staff are the night animals. Printed in black on loud paper.

    ./coat_run.sh python3 coat_grave_shift.py --check --no-preview
Rooms, routes, starts and every solid face come from build_grave_shift.py (first coat, never changed). The four wings have one ink each:
SURGERY teal, X-RAY violet, SERVICES coral, WARD yellow; their corridors are the inside of a ribcage and every rib and every bone on the floor
points to the chapel. Every room has its own color, its own pattern and one big painting; the shape round a door has the color of the next room.
Third coat (coat_sticker): every piece of furniture is a printed sticker with a black edge, the drawers of the night room have somebody inside, stairs
are jaws with a tongue underneath, lamps are sleeping moons."""
import math
import sys

import numpy as np

import build_grave_shift as B
import coat_grave_shift_art as art
import coat_indoor as ci
import coat_sticker as st
import coat_sticker_art as pics
from coat_ink import Sheet, Strips
from coat_grave_shift_art import BONE, CORAL, CREAM, DUSK, LILAC, MINT, PINK, TEAL, VIOLET, YELLOW  # noqa: F401
from roomkit import mf

K = B.K
NIGHT, LAWN = "#8f7bff", "#58dcb8"
LIME, ORANGE, SKY, RED, GREEN = "#b9ee3e", "#ff7a2a", "#a996ff", "#ff3d3d", "#3fdc98"


def hall(color, run, floor, ceil, **kw):
    return dict(up=("ribs_up", color), dado=("ribs_low", color), floor=("scales", floor, {}), ceil=("web", ceil), run=run, lean=True, lamp=0.75, sign=color, **kw)


N_, E_, S_, W_ = [("z", 2.5, 12.5, 20.0, 2.4, "spine", TEAL, -1)], [("x", 0.0, 12.5, 20.0, 2.4, "spine", SKY, -1)], [("z", 0.0, -20.0, -10.0, 2.4, "spine", CORAL, 1)], [("x", 2.5, -17.5, -10.0, 2.4, "spine", YELLOW, 1)]
ROOMS = dict(
    # the ground floor
    theater=dict(power=1.35, up=("dusk", LILAC), high=("dusk", LILAC, 0.56), dado=("feathers", BONE), floor=("check", LILAC), ceil=("web", "#8a74e8"), sign=VIOLET, art=[("owl", "N", 0.0, 2.9), ("moonfloor", "floor", (-0.6, 25.6))]),
    scrub=dict(up=("pyjama", YELLOW), dado=("water", TEAL), floor=("scales", MINT), ceil=("web", CREAM), art=[("octopus", "N", -2.45)]),
    instruments=dict(up=("fade", CORAL), dado=("bite", BONE), floor=("check", CREAM), ceil=("web", "#1a9f88"), power=1.5, art=[("birds", "S", 8.75, 2.36)]),
    n0=hall(TEAL, N_, NIGHT, "#17957c", power=1.7), n1=hall(TEAL, N_, NIGHT, "#17957c"), e0=hall(SKY, E_, "#ffdca0", "#7564c8"), e1=hall(SKY, E_, "#ffdca0", "#7564c8"),
    s0=hall(CORAL, S_, "#ffe0b4", "#b83a34"), s1=hall(CORAL, S_, "#ffe0b4", "#b83a34"), w0=hall(YELLOW, W_, NIGHT, "#c89a24"), w1=hall(YELLOW, W_, NIGHT, "#c89a24"),
    xray=dict(up=("dusk", GREEN), dado=("bite", GREEN), floor=("check", "#c9b8ff"), ceil=("web", "#5a48b8"), art=[("xraycat", "E", 0.5)]),
    darkroom=dict(up=("fade", RED), dado=("fire", RED), floor=("boards", "#d04040"), ceil=("web", "#a02828"), art=[("bat", "E", -6.8, 1.15)], lamp=0.2),
    dentist=dict(up=("pyjama", PINK), dado=("bite", BONE), floor=("scales", CORAL), ceil=("web", "#ffe9d0"), art=[("croc", "W", 6.25)]),
    laundry=dict(up=("pyjama", MINT), dado=("water", TEAL), floor=("check", "#ffc4d6"), ceil=("web", YELLOW), sign=MINT, art=[("raccoon", "E", -23.75)]),
    kitchen=dict(up=("fade", YELLOW), dado=("fire", CORAL), floor=("check", CREAM), ceil=("web", CREAM), art=[("toad", "S", 9.95, 0.8)]),
    boiler=dict(up=("dusk", ORANGE), dado=("fire", ORANGE), floor=("scales", NIGHT), ceil=("web", "#5a48b8"), sign=ORANGE, art=[("salamander", "E", -17.2)], lamp=0.4),
    ward=dict(up=("fade", LILAC), dado=("feathers", CREAM), floor=("boards", "#cdbcff"), ceil=("web", "#ffe08a"), art=[("centibody", "W", -7.75), ("centibody", "W", -4.15), ("centibody", "W", -0.55), ("centihead", "W", 3.05)]),
    nurse=dict(up=("dusk", LIME), dado=("feathers", LIME), floor=("check", SKY), ceil=("web", "#7fae2c"), art=[("spider", "ceil", (-13.75, -5.0))]),
    dayroom=dict(up=("fade", "#ff9076"), dado=("feathers", YELLOW), floor=("boards", "#ffb47c"), ceil=("web", MINT), art=[("wolf", "E", 9.4)]),
    a0=dict(up=("fade", MINT), dado=("feathers", YELLOW), floor=("check", MINT), ceil=("web", LILAC), art=[("giraffe", "E", 15.0), ("dachshund", "W", 19.85, 1.25, dict(w=5.2, h=1.62))]),
    a1=dict(up=("fade", MINT), dado=("feathers", YELLOW), floor=("check", MINT), ceil=("web", LILAC), art=[("giraffe", "E", 15.0, 0.0, dict(level=1))]),
    c0=dict(up=("fade", LILAC), dado=("bite", BONE), floor=("check", LILAC), ceil=("web", YELLOW), art=[("stork", "W", -12.25)]),
    c1=dict(up=("fade", LILAC), dado=("bite", BONE), floor=("check", LILAC), ceil=("web", YELLOW), art=[("stork", "W", -12.25, 0.0, dict(level=1)), ("moth", "E", -16.55)]),
    b0=dict(up=("fade", CREAM), dado=("fire", CORAL), floor=("check", CREAM), ceil=("web", CREAM), art=[("mice", "N", -12.5, 1.25), ("mice", "W", 15.0, 1.25)]),
    b1=dict(up=("fade", MINT), dado=("bite", CORAL), floor=("check", MINT), ceil=("web", LILAC), art=[("beetles", "W", 15.0, 1.25), ("beetles", "N", -12.5, 1.25)]),
    d0=dict(up=("fade", CREAM), dado=("bite", TEAL), floor=("check", CREAM), ceil=("web", CREAM), art=[("mice", "E", -12.5, 1.25), ("mice", "S", 15.0, 1.25)]),
    d1=dict(up=("fade", MINT), dado=("feathers", CORAL), floor=("check", MINT), ceil=("web", LILAC), art=[("beetles", "E", -12.5, 1.25), ("beetles", "S", 15.0, 1.25)]),
    # the upper floor
    gallery=dict(up=("dusk", YELLOW), dado=("bite", YELLOW), floor=("boards", "#8d78f0"), ceil=("web", "#7a66d8"), sign="#ffe07a"),
    recovery=dict(up=("fade", MINT), dado=("water", BONE), floor=("scales", PINK), ceil=("web", MINT), art=[("cat9", "S", -7.5)]),
    lungs=dict(up=("pyjama", LILAC), dado=("water", VIOLET), floor=("scales", "#ffe08a"), ceil=("web", LILAC), art=[("puffer", "E", 15.4)]),
    limbs=dict(up=("fade", CORAL), dado=("bite", YELLOW), floor=("boards", "#ff9d80"), ceil=("web", "#7a66d8"), art=[("hands", "E", 9.4)]),
    records=dict(up=("fade", YELLOW), dado=("feathers", SKY), floor=("check", CREAM), ceil=("web", CREAM), art=[("worm", "E", -6.7)]),
    pharmacy=dict(up=("dusk", LIME), dado=("water", GREEN), floor=("scales", NIGHT), ceil=("web", "#2f9a70"), sign=LIME, art=[("bottles", "N", 5.0, 2.55), ("bottles", "N", 10.0, 2.55), ("bottles", "S", 5.0, 2.55), ("bottles", "S", 10.0, 2.55)]),
    linen=dict(up=("pyjama", "#ffb84a"), dado=("feathers", CREAM), floor=("boards", "#ffcf86"), ceil=("web", LILAC), art=[("sloth", "E", -12.62)]),
    children=dict(up=("dusk", SKY), dado=("feathers", YELLOW), floor=("scales", LAWN), ceil=("web", "#6c58d0"), art=[("sheepmoon", "W", 5.0)]),
    quiet=dict(up=("fade", "#fff6e6"), dado=("feathers", "#fff6e6"), floor=("scales", "#fff6e6"), ceil=("web", "#fff6e6"), art=[("shadow", "W", -5.0)]),
    bath=dict(up=("pyjama", PINK), dado=("water", CORAL), floor=("scales", LAWN), ceil=("web", PINK), art=[("hippo", "E", 7.45)]),
    # below
    morgue=dict(up=("dusk", MINT), dado=("bite", MINT), floor=("check", SKY), ceil=("web", "#3a6f9a"), art=[("beetles", "N", -2.4, 2.78), ("beetles", "N", 2.6, 2.78)]),
    crypt=dict(up=("dusk", LILAC), dado=("bite", BONE), floor=("scales", "#e0a848"), ceil=("web", "#6c58d0")),
    flowers=dict(up=("fade", CORAL), dado=("feathers", MINT), floor=("scales", LAWN), ceil=("web", NIGHT), art=[("flower", "E", 5.0)]),
    lift=dict(up=("pyjama", YELLOW), dado=("bite", BONE), floor=("check", CREAM), ceil=("web", CREAM)),
    # the heart
    chapel=dict(up=("dusk", SKY), dado=("feathers", YELLOW), floor=("check", "#8f7bff"), ceil=("web", "#6c58d0"), sign=DUSK, arch="arch_a", lamp=0.35, power=3.0, run=[("z", 2.5, 5.2, 12.5, 2.4, "spine", TEAL, -1), ("x", 0.0, 5.2, 12.5, 2.4, "spine", SKY, -1), ("z", 0.0, -10.0, -2.6, 2.4, "spine", CORAL, 1), ("x", 2.5, -10.0, -2.6, 2.4, "spine", YELLOW, 1)]),
    ring1=dict(up=("dusk", YELLOW), dado=("bite", SKY), floor=("check", "#8f7bff"), ceil=("web", "#6c58d0"), sign=DUSK, lamp=0.35, power=2.2), dome=dict(lamp=0.25, power=1.8))
DEFAULT = dict(up=("fade", CREAM), dado=("bite", BONE), floor=("check", CREAM), ceil=("web", CREAM), lining="#17121f", rim="#c23a32", lamp=0.55)


def chapel(h, it, m, name):
    """The round wall of the anchor (it has no home in the kit), its drum and the ceiling round the opening."""
    k = h.k
    if id(it) in k.home:
        return False
    c = m.P.mean(0)
    if name == "chapel":
        if c[1] > 9.4:                                                       # the drum under the glass
            h.put("strips", m, h.strips.uv("bite", m.UV[:, 0], np.clip((m.P[:, 1] - 9.5) / 0.8, 0, 1)), YELLOW); return True
        L = 1 if c[1] < 4.9 else 2; n = m.N.mean(0); side = ("W" if n[0] > 0 else "E") if abs(n[0]) > abs(n[2]) else ("S" if n[2] > 0 else "N"); half = B.wall_uv(k)[0]; e = m.UV[:, 0] * 2 * half / 10.0
        m.UV = np.float32(np.stack([e * (1.0 if side in "NW" else -1.0), m.P[:, 1] - k.levels[L]], 1)); h.bend = B.arc_of; h.wall(m, "chapel" if L == 1 else "ring1", L, side, None); h.bend = None; return True
    if name == "plaster" and abs(c[1] - 9.5) < 0.05:
        h.put("web", m, m.P[:, [0, 2]] / 5.0, "#5a48b8"); return True
    return False


def nursery(h):
    """The first coat's flat moon in the children's room makes way for the new one."""
    s = h.k.s
    for it in s.items:
        if it.visible and s.mats[it.mat].name in ("plain", "glow", "beam"):
            c = it.mesh.P[it.mesh.I].mean(1); bad = (c[:, 0] < -27.0) & (c[:, 1] > 5.8) & (c[:, 1] < 9.6) & (c[:, 2] > 0.8) & (c[:, 2] < 9.2)
            if bad.any():
                it.mesh = it.mesh.select(~bad)


SHEET = Sheet([("murals", 2048, 2048), ("murals_low", 2048, 512)], art.WALLS, ppm=85.0)
for _n, _q, _at in art.EXTRA:                                                # the third coat's paintings live in the gaps of the sheet
    SHEET.todo[_n] = _q; SHEET.at[_n] = _at
H = ci.House(K, __file__, ROOMS, SHEET, Strips(1024, 2048, art.STRIPS), None, art.WRAPS, DEFAULT, hub=(B.CX, B.CZ), arts=(art,))
H.extra.append(chapel); EYE = [(0.02, 0.62), (0.30, 0.90), (0.66, 1.12), (1.10, 1.22), (1.54, 1.12), (1.90, 0.90), (2.18, 0.62), (1.90, 0.32), (1.54, 0.10), (1.10, 0.02), (0.66, 0.10), (0.30, 0.32)]      # the outline of the painted eye
H.thin = True; H.lids = ("lid", "#fff0b0", EYE); H.mouth = ("bite", BONE); H.drop = {"crack:0", "crack:1", "damp", "lath:0", "lath:1", "soot"}
H.after += [nursery, lambda h: h.bare(), lambda h: h.frames()]
H.shrink = {"glass": (512, dict(edge=0.3, color=1.15))}


# ================================================================================================= the third coat
PRESS = st.Press(H, [VIOLET, YELLOW, CORAL, TEAL, PINK, ORANGE, "#4f9bff"], layout=dict(pics.GS_PROPS), screens=dict(pics.GS_SCREEN), decals=dict(pics.GS_DECAL))
H.after += [lambda h: st.jaws(h, tongue="tongue"), lambda h: st.seams(h), lambda h: PRESS.cull()]
_quad = K.quad


def quad(mat, center, normal, w, h, up=(0, 1, 0), uv=None, tint=None, spin=0.0, off=0.0, collide=None):
    """The wall of steel doors: one picture for every door, never two alike side by side."""
    if mat != "drawers":
        return _quad(mat, center, normal, w, h, up, uv, tint, spin, off, collide)
    n, m = max(1, int(round(w / 0.8333))), max(1, int(round(h / 0.8333))); c = np.asarray(center, float); e = np.asarray(normal, float); r = np.cross([0, 1.0, 0], e); a = int(abs(K._pt(c)[0]) * 3)
    for i in range(n):
        for j in range(m):
            _quad("props", c + r * ((i + 0.5) / n - 0.5) * w + np.array([0, ((j + 0.5) / m - 0.5) * h, 0]), normal, w / n, h / m, up, K.cells_["drawer:%d" % ((a + i * 2 + j * 3 + (i * j) % 2) % 6)], (1.06, 1.06, 1.06))


def globe(k, p, color, power=7.0, reach=9.0, r=0.17, top=4.5):
    """The lamps of the ward are sleeping moons."""
    p = np.asarray(p, float); R = r * 1.35; m = mf.sphere(R, 10, 6); uv = m.UV.astype(float); uv = (uv - uv.min(0)) / np.ptp(uv, axis=0); a, b, c, d = k.screens["moonlamp"]; m.UV = np.float32(np.stack([a + (c - a) * uv[:, 0], b + (d - b) * uv[:, 1]], 1)); k.B("screen", m.move(*p), np.minimum(B.rgb(color) * 0.25 + 0.80, 1.08))
    k.T("brass", B.rod((p[0], top, p[2]), p + [0, R, 0], 0.022)); k.T("brass", mf.cylinder(R * 0.55, 0.07, 10).move(p[0], p[1] + R * 0.86, p[2])); k.halo(p, 0.95, color, 0.24); k.lamp(p - [0, 0.1, 0], color, power, reach)


K.quad, B.globe = quad, globe

if __name__ == "__main__":
    B.materials(K); PRESS.materials(); B.environment(K); K.contrast = 0.45; K.tri_budget = 138500; B.rk.run(K, B.plan, B.assemble, B.gameplay, B.shots, B.set_sky)
