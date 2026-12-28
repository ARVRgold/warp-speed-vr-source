#!/usr/bin/env python3
"""NO VACANCY, third coat (the second coat is in the lane folder, backup/): the hotel is fully booked by bugs. A six-legged rock band checked in and never left.

    ./coat_run.sh python3 coat_no_vacancy.py --check --no-preview
Rooms, routes, starts and every solid face come from build_no_vacancy.py (first coat, never changed). Every floor has one ink: the club tomato, the
lobby mustard, the second floor turquoise, the top floor violet. On the corridor walls the porters carry luggage to the next stairs, on the carpets
the beetles crawl the same way. Every room is a crooked cheap print of its own color with one guest who lives there."""
import math

import numpy as np

import build_no_vacancy as B
import coat_indoor as ci
import coat_no_vacancy_art as art
import coat_sticker as st
import coat_sticker_art as pics
from coat_ink import Sheet, Strips
from coat_no_vacancy_art import CREAM, LEAF, MUSTARD, NAVY, PINK, TOMATO, TURQ  # noqa: F401

K = B.K
SKY, VIOLET, ORANGE, LIME, ROSY, BRICK = "#8fc4ff", "#b58aff", "#ff9446", "#bdf060", "#ffb4c8", "#8f86e0"
UP0, UP1, UP2 = (-6.25, -5.0), (6.25, 6.3), (-6.25, -5.0)                          # where the stairs up begin, floor by floor


def outside(**kw):
    return dict(up=("bricks", BRICK), dado=("crawl", MUSTARD), floor=("hexes", "#7f88d8"), ceil=("tin", "#6a62b8"), lamp=0.6, power=1.5, **kw)


RUN1 = [("z", 10.0, -7.5, 5.1, 2.4, "runner", TOMATO, 1), ("z", 10.0, 12.4, 7.5, 2.4, "runner", TOMATO, -1), ("x", 6.3, 6.4, 11.2, 2.4, "runner", TOMATO, -1), ("x", -7.5, -12.4, 8.8, 2.4, "runner", TOMATO, 1), ("x", 10.0, -12.4, 8.8, 2.4, "runner", TOMATO, 1), ("z", -10.0, -6.3, 8.8, 2.4, "runner", TOMATO, 1)]
RUN2 = [("x", -7.5, -12.4, -6.25, 2.4, "runner", MUSTARD, 1), ("x", -7.5, 12.4, -6.25, 2.4, "runner", MUSTARD, -1), ("z", -10.0, 12.4, -6.3, 2.4, "runner", MUSTARD, -1), ("z", 10.0, 12.4, -6.3, 2.4, "runner", MUSTARD, -1), ("x", 10.0, 8.8, -8.8, 2.4, "runner", MUSTARD, -1)]
RUN3 = [("x", -7.5, 12.4, -8.8, 2.4, "runner", PINK, -1), ("z", -10.0, -12.4, 6.2, 2.4, "runner", PINK, 1), ("z", -10.0, 12.4, 6.2, 2.4, "runner", PINK, -1), ("z", 10.0, -6.3, 8.8, 2.4, "runner", PINK, 1), ("x", 10.0, 12.4, -8.8, 2.4, "runner", PINK, -1)]
CLUB = dict(up=("parade", "#ff6a4d"), dado=("zigzag", MUSTARD), floor=("harlequin", "#ffc48a"), ceil=("tent", "#d8482f"), sign=TOMATO, to=UP0, power=1.3)
LOBBY = dict(up=("parade", MUSTARD), dado=("panel", TOMATO), floor=("harlequin", "#ffe6b4"), ceil=("tin", "#ffc04a"), sign=MUSTARD, to=UP1, run=RUN1, power=1.6, lamp=0.7)
SECOND = dict(up=("parade", "#2cd0c4"), dado=("zigzag", MUSTARD), floor=("carpet", "#58d8cc"), ceil=("moths", "#7ee6da"), sign=TURQ, to=UP2, run=RUN2, power=1.3)
TOP = dict(up=("parade", VIOLET), dado=("zigzag", PINK), floor=("carpet", "#b898ff"), ceil=("tent", "#9a7af0"), sign=VIOLET, to=(-6.25, 6.3), run=RUN3, power=1.3)
ROOMS = dict(
    # the basement club
    ring0={**CLUB, "art": [("band", "S", 7.5), ("dancefloor", "floor", (1.2, 1.4))]},
    bar=dict(up=("paper", MUSTARD), dado=("panel", TOMATO), floor=("harlequin", CREAM), ceil=("tent", "#ff9a3c"), sign=MUSTARD, art=[("mosquito", "E", 2.65)], lamp=0.75, power=1.25, stuff=(TURQ, "#8a5cf0")),
    toilets=dict(up=("tilewall", LIME), dado=("zigzag", LIME), floor=("hexes", "#eaffd0"), ceil=("moths", LEAF), sign=LIME, art=[("fly", "W", 7.5)]),
    stage=dict(up=("bricks", PINK), dado=("zigzag", TURQ), floor=("harlequin", "#ff9ec4"), ceil=("tent", "#4a4fb8"), sign=PINK, art=[("drummer", "ceil", (-1.25, 16.25))], lamp=0.45),
    kegs=dict(up=("bricks", "#46cfc4"), dado=("crawl", MUSTARD), floor=("harlequin", "#a8f0e6"), ceil=("moths", "#2c9a94"), sign=TURQ, art=[("ladybug", "N", 10.6)]),
    boiler=dict(up=("bricks", "#9a78ff"), dado=("zigzag", MUSTARD), floor=("harlequin", "#d2c0ff"), ceil=("tent", "#6a54d8"), sign="#9a78ff", art=[("firefly", "E", 6.35)], lamp=0.75, power=1.5, stuff=(ORANGE, TURQ)),
    laundry=dict(up=("tilewall", "#c4f4ee"), dado=("awning", TURQ), floor=("hexes", "#ffffff"), ceil=("tin", "#a8ece4"), sign="#8fe8de", art=[("laundryfly", "W", -2.55)]),
    wings=dict(up=("bricks", "#5aa0ff"), dado=("crawl", CREAM), floor=("harlequin", "#cfe2ff"), ceil=("moths", "#5a86e0"), sign="#5aa0ff", art=[("ants", "N", -10.0)], lamp=0.75, power=1.2, stuff=(TOMATO, MUSTARD)),
    alley=outside(),
    # the lobby
    ring1=LOBBY, lobby=LOBBY,
    reception=dict(up=("damask", "#ff8264"), dado=("panel", MUSTARD), floor=("carpet", "#ff6a4d"), ceil=("tin", CREAM), sign="#ff6a4d", art=[("stag", "N", -15.05)]),
    luggage=dict(up=("paper", "#cdea6c"), dado=("panel", TURQ), floor=("harlequin", "#f2ffc4"), ceil=("moths", "#e6ffa0"), sign=LEAF, art=[("suitcase", "S", -15.05)]),
    phones=dict(up=("paper", "#5fdccf"), dado=("panel", TOMATO), floor=("harlequin", "#ffe6b4"), ceil=("tin", TURQ), sign=TURQ, art=[("hopper", "N", -6.2)]),
    freezer=dict(up=("tilewall", "#c8f2fa"), dado=("awning", "#5cc8f0"), floor=("hexes", "#e4faff"), ceil=("tin", "#a8e4f8"), sign="#8fe0ff", art=[("frozenfly", "N", 1.4)]),
    kitchen=dict(up=("tilewall", CREAM), dado=("awning", TOMATO), floor=("harlequin", "#ffffff"), ceil=("tin", CREAM), sign=CREAM, art=[("cook", "N", 7.25)]),
    breakfast=dict(up=("damask", ORANGE), dado=("panel", MUSTARD), floor=("harlequin", "#ffd4a0"), ceil=("tent", "#ffd98a"), sign=ORANGE, art=[("foodfight", "E", 5.0)]),
    aquarium=dict(up=("damask", "#46d49a"), dado=("crawl", TURQ), floor=("carpet", "#3fc48c"), ceil=("tin", "#1f9a8a"), sign="#46d49a", art=[("skater", "ceil", (16.25, -4.9))], lamp=0.7, stuff=("#ff86a8", TOMATO)),
    terrace=outside(),
    # the second floor
    ring2=SECOND, arcade2=SECOND, stub=SECOND, hall=dict(up=("paper", ORANGE), high=("paper", ORANGE, 0.0), dado=("zigzag", MUSTARD), floor=("carpet", "#58d8cc"), ceil=("tin", CREAM), art=[("bigface", "E", 1.25, 0.0, dict(level=3))]),
    tub=dict(up=("damask", "#ffd466"), dado=("crawl", PINK), floor=("hexes", "#fff0cf"), ceil=("moths", "#ffe49a"), sign="#ffd466", art=[("tubbug", "W", -6.4)]),
    shower=dict(up=("tilewall", "#9cf0d8"), dado=("awning", LEAF), floor=("hexes", "#d8fff2"), ceil=("tin", "#8fe8cc"), sign="#7fe8c4", art=[("cicada", "W", 3.75)]),
    black=dict(up=("chalk", "#fff6e6"), dado=("zigzag", "#77778a"), floor=("harlequin", "#4a4a58"), ceil=("chalk_", "#3a3a46"), sign="#8a8a9a", art=[("dark", "W", 13.75)], lamp=0.6),
    upside=dict(up=("paper", MUSTARD), dado=("panel", CREAM), floor=("tin", "#ffe6a0"), ceil=("carpet", "#ffb81f"), sign=MUSTARD, art=[("hanger", "N", -7.5)]),
    fort=dict(up=("paper", ROSY), dado=("awning", PINK), floor=("carpet", "#ff9ab8"), ceil=("tent", "#ffd8e2"), sign=ROSY, art=[("bedbug", "N", 6.3)]),
    camp=dict(up=("damask", "#8fdc58"), dado=("crawl", MUSTARD), floor=("carpet", "#62b848"), ceil=("moths", "#4456b8"), sign=LEAF, art=[("campfire", "E", 16.3)]),
    pink=dict(up=("damask", PINK), dado=("panel", TOMATO), floor=("carpet", "#ff5a94"), ceil=("moths", "#ffb0cc"), sign=PINK, art=[("honeymoon", "W", 10.0)]),
    amps=dict(up=("paper", "#ff5a40"), dado=("awning", MUSTARD), floor=("harlequin", "#ffa088"), ceil=("tent", "#7a3a9a"), sign="#ff5a40", art=[("headbanger", "W", -6.3)]),
    balcony2=outside(),
    # the top floor
    ring3=TOP, paper=TOP,
    bath=dict(up=("tilewall", "#b4ccff"), dado=("crawl", MUSTARD), floor=("hexes", "#e6eeff"), ceil=("moths", "#a0bcff"), sign=SKY, art=[("silverfish", "E", -2.5)]),
    lost=dict(up=("damask", "#ffd880"), dado=("panel", "#7f9cff"), floor=("harlequin", "#c4d0ff"), ceil=("tin", "#8fa8ff"), sign="#7f9cff", art=[("stick", "E", 7.45)]),
    party=dict(up=("damask", "#b06cff"), dado=("awning", PINK), floor=("carpet", "#9a6bff"), ceil=("tent", "#6a48d0"), sign="#c07aff", art=[("flea", "W", 16.25)]),
    tank=dict(up=("bricks", "#4f8cff"), dado=("zigzag", TURQ), floor=("hexes", "#9cc0ff"), ceil=("moths", "#3a5ac8"), sign="#4f8cff", art=[("swimmer", "N", 5.9)], lamp=0.4),
    ghost=dict(up=("damask", CREAM), dado=("panel", "#c4b0ff"), floor=("carpet", "#ffe0a8"), ceil=("moths", "#fff4dc"), sign=CREAM, art=[("squashed", "S", 15.0)]),
    tv=dict(up=("paper", "#7a68f0"), dado=("crawl", MUSTARD), floor=("carpet", "#7f6cf0"), ceil=("tin", "#4f42b8"), sign="#7a68f0", art=[("television", "W", -6.35)]),
    balcony3=outside())
ROOMS["black"]["ceil"] = ("harlequin", "#34343e")
DEFAULT = dict(up=("paper", MUSTARD), dado=("panel", TOMATO), floor=("harlequin", CREAM), ceil=("tin", CREAM), lining="#1a1420", rim="#c8321f", lamp=0.55, door="door_a", arch="arch_a")

SHEET = Sheet([("murals", 2048, 2048), ("murals_low", 2048, 512)], art.WALLS, ppm=70.0)
for _n, _q, _at in art.EXTRA:                                                # the third coat's painting lies in the gap of the sheet
    SHEET.todo[_n] = _q; SHEET.at[_n] = _at
H = ci.House(K, __file__, ROOMS, SHEET, Strips(1024, 2048, art.STRIPS), None, art.WRAPS, DEFAULT, hub=(0.0, 1.25), arts=(art,))
H.lids = ("lid", CREAM, [(0.8 + 0.75 * math.cos(a), 0.8 + 0.75 * math.sin(a)) for a in np.arange(12) / 12 * 2 * math.pi]); H.mouth = ("zigzag", MUSTARD); H.riser = "zigzag"; H.thin = True; H.tear = ("bricks", TOMATO)
H.drop = {"crack:0", "crack:1", "damp", "lath:0", "lath:1", "soot"}
H.after += [lambda h: h.bare(), lambda h: h.frames()]
PRESS = st.Press(H, [TOMATO, MUSTARD, "#1fb8b0", "#ff86a8", "#8a5cf0", ORANGE, "#8fd83a", "#4f9bff"], layout=dict(pics.NV_PROPS), screens=dict(pics.NV_SCREEN), decals=dict(pics.NV_DECAL))
H.after += [lambda h: st.jaws(h, tongue="tongue"), lambda h: st.seams(h, "zigzag", MUSTARD), lambda h: PRESS.cull()]
_bx = K.bx


def bx(strip, w, h, d, *a, **kw):
    """Mattresses standing or lying get a printed front: stripes, buttons and the one who lives in it."""
    out = _bx(strip, w, h, d, *a, **kw)
    if strip == "cloth" and w > 1.7 and h > 0.9 and 0.2 < d < 0.32 and not kw and len(a) <= 4:
        x, y, z = a[:3]; [K.card("mattress", (x, y + h / 2, z + e * d / 2), (0, 0, e), w, h, tint=(1.05, 1.05, 1.05), off=0.004) for e in (-1, 1)]
    return out


K.bx, PRESS.same, PRESS.sock = bx, 0.09, True
_quad = K.quad


def quad(mat, center, normal, w, h, up=(0, 1, 0), uv=None, tint=None, spin=0.0, off=0.0, collide=None):
    """The houses across the street are in the print shop's sheet of glowing pictures now."""
    if mat == "street":
        return _quad("screen", center, normal, w, h, up, K.screens["house:%d" % (int(abs(center[0] + center[1])) % 2)], (0.62, 0.62, 0.72), spin, off, collide)
    return _quad(mat, center, normal, w, h, up, uv, tint, spin, off, collide)


K.quad = quad


def fort(k):
    """The buttons are printed now."""
    T = k.T; k.T = lambda n, m, tint=(1, 1, 1), *a, **kw: None if n == "leather" and m.nt == 8 else T(n, m, tint, *a, **kw); _fort(k); k.T = T


def boiler(k):
    """The boiler wears a tattoo where you stand next to it; the middle hoop makes room for it."""
    T = k.T; k.T = lambda n, m, tint=(1, 1, 1), *a, **kw: None if n == "brass" and m.nt > 60 and abs(m.P[:, 2].mean()) < 0.02 and np.ptp(m.P[:, 0]) > 2.7 else T(n, m, tint, *a, **kw); _boiler(k); k.T = T
    with k.here(18.0, 6.3, yaw=270):
        n = 10; a = np.linspace(-0.98, 1.29, n + 1) + 0.0; r = 1.362; P = np.concatenate([[(-r * math.cos(t), 1.62 + r * math.sin(t), z) for z in (-0.84, 0.89)] for t in a]); N = np.concatenate([[(-math.cos(t), math.sin(t), 0)] * 2 for t in a])
        I = np.concatenate([[(2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2)] for i in range(n)]); f = np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]]) @ N[0]; I = I if f > 0 else I[:, ::-1]; u = np.tile([1.0, 0.0], n + 1); v = np.repeat(np.linspace(0, 1, n + 1), 2)
        HUNG.append(k._in(B.mf.Mesh(P, I, N, SHEET.uv("tattoo", u, v))))


def hang(h):
    """Paintings on round things go up last."""
    for m in HUNG:
        m.C[:, :3] = 1.16; it = K.s.add(m, K.mat[SHEET.at["tattoo"][0]], collide=None, shadows=False); it.float_ok = 1


HUNG, _fort, _boiler = [], B.fort, B.boiler
B.ROOMS[B.ROOMS.index(_fort)], B.ROOMS[B.ROOMS.index(_boiler)] = fort, boiler; H.after.append(hang)

if __name__ == "__main__":
    B.materials(K); PRESS.materials(); B.environment(K); K.contrast = 0.45; K.tri_budget = 127500; B.rk.run(K, B.plan, B.assemble, B.gameplay, B.shots, B.set_sky)
