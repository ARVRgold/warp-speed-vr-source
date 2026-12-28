#!/usr/bin/env python3
"""HOT WAX, second coat: the wax got out of the presses. It drips, it grew eyes, and every line in the factory is a groove.
Third coat: everything that stands in a room is a printed sticker (coat_sticker), and floors and ceilings step back behind the wall.

    ./coat_run.sh python3 coat_hot_wax.py --check --no-preview
Rooms, routes, starts and every solid face come from build_hot_wax.py (first coat, never changed). Every room is one wax in two colors with one
creature that lives there. The corridors belong to nobody: on the works floor they are pink, upstairs blue, in the cellar lime, and on their walls
and floors everything crawls to the press hall. The hall is orange and red: a floor that is one record, and a ceiling where all the wax comes from."""
import math

import numpy as np

import build_hot_wax as B
import coat_hot_wax_art as art
import coat_indoor as ci
import coat_sticker as st
import coat_sticker_art as pics
from coat_hot_wax_art import AQUA, BLUE, GRAPE, LIME, MILK, MINT, ORANGE, PINK, RED, YELLOW
from coat_ink import Sheet, Strips
from roomkit import mf, rgb

K = B.K
HOT, SKY, ROSE, LILAC, LEMON, PEACH, ICE, NIGHT = "#ff6a24", "#6cc0ff", "#ff9ab8", "#c79cff", "#fff05a", "#ffb070", "#a4ecff", "#5a3ad8"
HALL = (0.0, 0.0)


def way(color, dado, floor, ceil, to, **kw):
    """A corridor: worms on the wall, drops on the floor, both on the way to the hall."""
    return dict(up=("flow", color), dado=("candy", dado), lean=False, floor=("pools", floor), ceil=("rain", ceil), sign=color, to=to, power=1.2, **kw)


def runner(axis, c, a, b, mid, w=2.4, color=HOT):
    """A runner whose drops run from both ends to `mid`."""
    return [(axis, c, p, mid, w, "runner", color, 1 if mid > p else -1) for p in (a, b) if abs(p - mid) > 0.5]


ROOMS = dict(
    # the hall
    hall=dict(up=("drips", HOT), high=("drips", HOT, 0.0), dado=("wave", YELLOW), floor=("vinyl", "#ffe6c0"), ceil=("swirl", "#e03a48"), sign=HOT, lamp=0.6, power=1.25, stuff=("#18c4cc", "#ffd21a"), art=[("bigrecord", "floor", (0.0, -0.6)), ("mother", "ceil", (0.0, 2.6), None, dict(level=2, turn=2))]),
    ring1=dict(up=("records", YELLOW), dado=("lip", HOT), floor=("vinyl", YELLOW), ceil=("swirl", "#e03a48"), sign=YELLOW, lamp=0.6, power=1.25, stuff=("#18c4cc", "#8f4df2"), art=[("laugh", "E", 0.0)]),
    booth=dict(up=("riley", YELLOW), dado=("wave", HOT), floor=("check", LEMON), ceil=("rain", YELLOW)),
    # the works
    echo=dict(up=("wedge", MINT), dado=("candy", PINK), floor=("check", "#b0ffe0"), ceil=("rain", MINT), sign=MINT, art=[("echo", "N", -13.2)]),
    cutting=dict(up=("wedge", "#ffb43a"), dado=("puddle", GRAPE), floor=("vinyl", "#ffd890"), ceil=("swirl", LILAC), sign="#ffb43a", art=[("needle", "W", 20.5)]),
    plating=dict(up=("riley", LIME), dado=("lip", BLUE), floor=("pools", "#dcffa0"), ceil=("rain", "#6cc83a"), sign=LIME, art=[("jelly", "N", -8.75)], lamp=0.45),
    chem=dict(up=("riley", "#b468ff"), stuff=("#ff3f8e", "#ffd21a"), dado=("wave", LIME), floor=("check", "#dcb8ff"), ceil=("swirl", "#9a5af0"), sign="#b468ff", art=[("flask", "ceil", (6.9, 21.1), None, dict(turn=2))]),
    hoses=way(PINK, YELLOW, "#ffb0d4", "#ff6ab0", (3.75, 12.0), run=runner("x", 15.0, -2.4, 9.8, 3.75)),
    boiler=dict(up=("melt", ORANGE), dado=("puddle", YELLOW), floor=("vinyl", "#ffd9a0"), ceil=("swirl", "#ffc83a"), sign=ORANGE, art=[("fire", "N", 15.4)], lamp=0.45),
    steam=way(PINK, YELLOW, "#ffb0d4", "#ff6ab0", HALL, run=runner("z", 11.25, -12.2, 12.2, 0.0, 2.0)),
    wax=dict(up=("fans", AQUA), dado=("lip", ROSE), floor=("pools", "#9cf4f0"), ceil=("swirl", "#2ab0c4"), sign=AQUA, art=[("camel", "E", 4.7)]),
    grinder=dict(up=("melt", "#ff4a4a"), dado=("candy", MILK), floor=("check", "#ffd2b4"), ceil=("rain", "#a05af0"), sign="#ff4a4a", art=[("dog", "E", -6.25)], lamp=0.6),
    reject=dict(up=("fans", "#7c94ff"), dado=("wave", ROSE), floor=("vinyl", "#c0ccff"), ceil=("swirl", "#5468f0"), sign="#7c94ff", art=[("broken", "E", -18.75)]),
    label=dict(up=("records", "#ffd83a"), dado=("wave", BLUE), floor=("pools", "#fff2b4"), ceil=("rain", "#ffe680"), sign="#ffd83a", art=[("roller", "S", 8.3)]),
    ink=dict(up=("drips", "#ff5ab4"), dado=("puddle", MILK), floor=("pools", "#ffc0e0"), ceil=("rain", "#d83a98"), sign="#ff5ab4", art=[("splat", "S", -8.6)]),
    dock=way(PINK, YELLOW, "#ffb0d4", "#ff6ab0", HALL, run=runner("x", -15.0, -12.2, 12.2, 0.0)),
    sleeve=dict(up=("riley", SKY), dado=("candy", YELLOW), floor=("check", "#d8ecff"), ceil=("swirl", "#4a88f0"), sign=SKY, art=[("crane", "S", -18.75)]),
    loading=dict(up=("fans", "#fff4e8"), dado=("candy", ORANGE), floor=("vinyl", "#ffe0c4"), ceil=("swirl", PEACH), sign="#fff4e8", art=[("pigeon", "W", -7.5)]),
    clock=way(PINK, YELLOW, "#ffb0d4", "#ff6ab0", HALL, run=runner("x", 0.0, -19.8, -10.2, -10.2)),
    lift=dict(up=("riley", "#ffb81f"), high=("riley", "#ffb81f", 0.0), dado=("lip", PINK), floor=("vinyl", "#ffd070"), ceil=("rain", "#ff9a2a"), sign="#ffb81f", art=[("giraffe0", "W", 0.0, 0.0, dict(level=0)), ("giraffe1", "W", 0.0, 0.0, dict(level=1)), ("giraffe2", "W", 0.0, 0.0, dict(level=2))]),
    # upstairs
    listening=dict(up=("drips", "#ff4a68"), dado=("wave", YELLOW), floor=("vinyl", "#ffe0b8"), ceil=("swirl", "#9a5cf4"), sign="#ff4a68", art=[("ear", "ceil", (0.0, 19.2), None, dict(turn=2))]),
    archive=dict(up=("records", ICE), dado=("lip", ORANGE), floor=("check", "#c8f4ff"), ceil=("swirl", "#5ac8e8"), sign=ICE, art=[("mole", "S", -12.2)]),
    canteen=dict(up=("fans", LEMON), dado=("candy", RED), floor=("check", "#fffbd0"), ceil=("rain", "#e4f070"), sign=LEMON, art=[("noodles", "N", 11.2)]),
    hopper=dict(up=("riley", LILAC), dado=("puddle", "#ffb43a"), floor=("vinyl", "#e0c8ff"), ceil=("rain", "#a878f0"), sign=LILAC, art=[("elephant", "E", 5.2)]),
    lockers=dict(up=("riley", "#6cf4ac"), dado=("wave", ROSE), floor=("check", "#c4ffe0"), ceil=("swirl", "#3cc488"), sign="#6cf4ac", art=[("glove", "E", -6.25)]),
    inspection=dict(up=("riley", "#f0f4ff"), dado=("lip", BLUE), floor=("check", "#ffffff"), ceil=("rain", "#c8dcff"), sign="#f0f4ff", art=[("cyclops", "N", 17.6)]),
    loft=dict(up=("fans", ROSE), dado=("candy", YELLOW), floor=("pools", "#ffd0dc"), ceil=("swirl", "#ff7898"), sign=ROSE, art=[("flamingo", "W", -17.5)]),
    office=dict(up=("riley", "#a8ec50"), dado=("lip", "#ffb81f"), floor=("vinyl", "#d8ffa0"), ceil=("swirl", "#fff0a0"), sign="#a8ec50", art=[("walrus", "W", -7.4)]),
    landing=way(BLUE, PINK, "#a8c8ff", "#5a90ff", HALL, run=runner("x", 0.0, -19.8, -10.2, -10.2)),
    # the cellar
    pump=dict(up=("melt", "#4ae88a"), dado=("puddle", PINK), floor=("pools", "#9cffc4"), ceil=("rain", "#28a868"), sign="#4ae88a", art=[("snail", "E", 17.5)]),
    ash=dict(up=("melt", "#ff5a3a"), dado=("lip", YELLOW), floor=("pools", "#ffb090"), ceil=("swirl", "#a82a3a"), sign="#ff5a3a", art=[("candle", "N", 12.5)]),
    crypt=dict(up=("records", "#a884ff"), dado=("puddle", YELLOW), floor=("vinyl", "#d0bcff"), ceil=("swirl", "#7a4ae8"), sign="#a884ff", art=[("bat", "ceil", (0.0, 2.5), None, dict(turn=2))]),
    vault=dict(up=("wedge", "#ffcc2a"), dado=("candy", RED), floor=("vinyl", "#ffe68a"), ceil=("rain", "#ffb81f"), sign="#ffcc2a", art=[("reel", "ceil", (-13.4, 2.2))]),
    pipes=way("#c4f438", GRAPE, "#e4ffa4", "#90d028", (13.75, 7.5), art=[("pipeworm", "N", 3.2)], run=runner("x", 10.0, -17.2, 13.4, 13.4, 2.4, GRAPE)))
DEFAULT = dict(up=("riley", YELLOW), dado=("wave", PINK), floor=("vinyl", MILK), ceil=("swirl", PEACH), lining="#171019", rim="#c22a5a", lamp=0.55, door="door_a", arch="arch_a")

SHEET = Sheet([("murals", 2048, 2048), ("murals_low", 2048, 512), ("murals_more", 2048, 256)], art.WALLS, ppm=55.0)
H = ci.House(K, __file__, ROOMS, SHEET, Strips(1024, 2048, art.STRIPS), None, art.WRAPS, DEFAULT, hub=HALL, arts=(art,))
H.lids = ("lid", "#fff0d8", [(0.8 + 0.76 * math.cos(a), 0.8 + 0.76 * math.sin(a)) for a in np.arange(12) / 12 * 2 * math.pi]); H.mouth = ("lip", PINK); H.riser = "lip"; H.thin = True; H.tear = ("melt", HOT)
H.drop = {"crack:0", "crack:1", "damp", "lath:0", "lath:1", "soot", "drips:0"}
H.after += [lambda h: h.bare(), lambda h: h.frames()]
H.keep = {"pellets", "heap"}; H.swap = {"wet": ("swirl", "#36dc9a")}

# ================================================================================================= third coat: the print shop
TEAL_, SUN_, PLUM = "#18c4cc", "#ffd21a", "#8f4df2"
PRESS = st.Press(H, ["#ff3f8e", SUN_, "#2f7bff", TEAL_, "#96dc1e", PLUM, "#ff7a1a", "#f0363c"], layout=dict(pics.HW_PROPS), screens=dict(pics.HW_SCREEN), decals=dict(pics.HW_DECAL))
H.after += [lambda h: edges(h), lambda h: st.jaws(h), lambda h: st.seams(h, "lip", PINK), lambda h: PRESS.cull()]
PRESS.same, PRESS.lumps = 0.09, ("brick", "plaster", "concrete"); LOOSE = {"foam": "leather", "roof": "white", "plate": "white", "concrete": "white"}


def edges(h):
    """A painting ends at a black line where its ground is not the pattern of the wall beside it."""
    k = h.k; P, I = [], []
    for side, pos, u0, u1, y0, y1 in h.hung:
        L = int(np.searchsorted(np.array(k.levels), y0 + 0.5, "right") - 1); i, r = (0 if side in "EW" else 2), np.array(ci.RIGHT[side]); out = 1.0 if side in "WS" else -1.0; ax = 2 - i
        for u in (u0, u1):
            p = np.zeros(3); p[i] = pos + out * 0.012; p[ax] = u * r[ax]; q = p.copy(); q[i] += out * 0.5; key = k.who(L, float(q[0]), float(q[2]))
            if key is None or h.room(key)["up"][0] == "riley":
                continue
            b = len(P); P += [p + r * e * 0.045 + [0, y, 0] for e, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))]; f = np.cross(P[b + 1] - P[b], P[b + 2] - P[b])[i] * out > 0; I += [(b, b + 1, b + 2), (b, b + 2, b + 3)] if f else [(b, b + 2, b + 1), (b, b + 3, b + 2)]
    if P:
        m = mf.Mesh(np.array(P), np.array(I), None, np.tile(PRESS.skin.uv(("flat",), 0.5, 0.5), (len(P), 1))); m.C[:, :3] = 0.02; it = k.s.add(m, k.mat["trim"], collide=None, shadows=False); it.float_ok = 1; k.shell.add(id(it))
    print("  edges of paintings: %d" % (len(P) // 4))


def swap(name, f):
    """Our own version of a room of the first coat; `f(k, old)`."""
    old = getattr(B, name); new = lambda k, *a, **kw: f(k, old, *a, **kw); setattr(B, name, new)      # noqa: E731
    if old in B.ROOMS:
        B.ROOMS[B.ROOMS.index(old)] = new


class but(object):
    """with but(k, B=f): the kit does one thing differently for a while."""
    def __init__(self, k, **kw):
        self.k, self.kw = k, kw

    def __enter__(self):
        self.had = {n: self.k.__dict__.get(n, but) for n in self.kw}; [setattr(self.k, n, f) for n, f in self.kw.items()]

    def __exit__(self, *_):
        [delattr(self.k, n) if f is but else setattr(self.k, n, f) for n, f in self.had.items()]


def stars(decal):
    """The splashes are stars with a color of their own now."""
    def f(p, n, size, cell, *a, **kw):
        if cell.startswith("splat"):
            kw.pop("tint", None); a = a[:2]
        return decal(p, n, size, cell, *a, **kw)
    return f


def inked(k, table):
    """Parts of one old paint get the ink we want: table (strip, tint) -> ink."""
    def f(strip, c):
        for (s_, t), q in table:
            if s_ == strip and np.abs(c - np.asarray(t)).max() < 0.004:
                return q
    return f


# ---- the presses: turquoise, yellow, violet, so that they stand out of the orange hall. The heads that move take the same ink (SpeedPlant.cs)
PAINT = {(0.88, 0.30, 0.20): PLUM, (0.20, 0.52, 0.50): TEAL_, (0.86, 0.62, 0.20): SUN_}; RUN = 1.246
PRESS_INK = {tuple(float(v) for v in rgb(q) * RUN): q for q in PAINT.values()}
B.PRESSES[:] = [q[:2] + (tuple(float(v) for v in rgb(PAINT[q[2]]) * RUN),) + q[3:] for q in B.PRESSES]


def press(k, old, x, z, paint, *a):
    PRESS.force = inked(k, [(("white", paint), PRESS_INK[paint])]); old(k, x, z, paint, *a); PRESS.force = None
    with k.here(x, z, yaw=90 if x < 0 else 270):                               # its flanks
        for e in (-1, 1):
            k.round_card("reel" if paint[0] > 1 else "cone", (e * 1.186, 3.26, 0.0), (e, 0, 0), 0.38, 12); k.card("bolt" if e * x > 0 else "gauges", (e * 1.086, 0.57, 0.0), (e, 0, 0), 0.56, 0.56, off=0.004)


def hall(k, old):
    with but(k, light_beam=lambda *a, **kw: None):                             # no fog between the presses
        old(k)


_plant = B.plant_motion


def plant_motion(k, bake=None):
    """The moving heads read two rows of the old trim sheet; the skin keeps a clean white row at its lower edge for them."""
    out = _plant(k, bake); out["steel"] = out["paint"] = [4 / 1024, 12 / 1024, 4.0]; return out


B.plant_motion = plant_motion


# ---- echo: the two curved screens listen and shout; cutting: the padded screens ask for silence
def bent(k, mesh, cell):
    """One picture over a bent sheet, upright and never mirrored."""
    P, N = mesh.P.astype(float), mesh.N.astype(float); c = P[:, [0, 2]] - [0.0, -0.75]; a = np.arctan2(c[:, 0], c[:, 1]); a = (a - a[0] + math.pi) % (2 * math.pi) - math.pi; n = N.mean(0) * [1, 0, 1]; r = np.cross([0, 1.0, 0], n); u = (a - a.min()) / np.ptp(a); v = (P[:, 1] - P[:, 1].min()) / np.ptp(P[:, 1])
    u = u if np.corrcoef(P @ r, u)[0, 1] > 0 else 1 - u; u0, v0, u1, v1 = k.cells_[cell]; mesh.UV = np.float32(np.stack([u0 + u * (u1 - u0), v0 + v * (v1 - v0)], 1)); PRESS.B0("props", mesh, (1.02, 1.02, 1.02))


def loose(k, more=None):
    """Loose things in the material of a wall become stickers."""
    put = k.B

    def f(mat, mesh, tint=None, collide=None, strip=None):
        if more is not None and more(mat, mesh):
            return
        return put("trim", mesh, (1.0, 0.98, 0.95) if tint is None else tint, collide, LOOSE[mat]) if mat in LOOSE and not collide else put(mat, mesh, tint, collide, strip)
    return f


def echo(k, old):
    seen = []

    def more(mat, mesh):
        if mat == "roof":
            seen.append(1); bent(k, mesh, ("cover5", "handposter", "eyeposter", "cover1")[(len(seen) - 1) % 4]); return True
    with but(k, B=loose(k, more)):
        old(k)


def cutting(k, old):
    n = []

    def more(mat, mesh):
        if mat == "foam":
            n.append(1); [k.card(("handposter", "cat")[(len(n) + (e > 0)) % 2], (0, 1.22, e * 0.10), (0, 0, e), 1.55, 1.75, off=0.008) for e in (-1, 1)]
    with but(k, B=loose(k, more)):
        old(k)


# ---- chem: the carboy is a bottle out of a cartoon: green brew, a warning on its belly, a pale neck
def chem(k, old):
    here = lambda: k.M is not None and abs(k.M[0, 3] - 6.25) < 0.01 and abs(k.M[2, 3] - 21.25) < 0.01                                   # noqa: E731
    halo, n0 = k.halo, len(k.beams)
    with but(k, B=loose(k, lambda mat, mesh: mat == "glow" and here()), halo=lambda *a, **kw: None if here() else halo(*a, **kw)):
        old(k)
    k.beams[n0:] = [m for m in k.beams[n0:] if not (m.nv > 60 and np.abs(m.P[:, [0, 2]].mean(0) - [6.25, 21.25]).max() < 0.2)]
    k.on(B.WORKS)
    with k.here(6.25, 21.25, yaw=215):
        pr = np.array([(0.45, 0.0), (0.74, 0.22), (0.78, 0.85), (0.62, 1.25), (0.23, 1.55)]) + [0, 0.44]; u0, v0, u1, v1 = k.screens["bath"]; P, U, I = [], [], []; hs = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]) / 1.85; at = lambda r, y, t: (r * math.sin(t), y, r * math.cos(t))      # noqa: E731
        for q in range(3):                                                   # the brew goes round in thirds
            for i in range(5):
                a, c = [2 * math.pi * (q + (i + e) / 5) / 3 for e in (0, 1)]
                for j in range(4):
                    b = len(P); P += [at(*pr[j], a), at(*pr[j], c), at(*pr[j + 1], c), at(*pr[j + 1], a)]; U += [(u0 + (i + e) / 5 * (u1 - u0), v0 + hs[j + f] * (v1 - v0)) for e, f in ((0, 0), (1, 0), (1, 1), (0, 1))]; I += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        P = np.array(P); I = np.array(I); c = P[I[0]]; I = I if np.cross(c[1] - c[0], c[2] - c[0]) @ (c.mean(0) * [1, 0, 1]) > 0 else I[:, ::-1]; k.B("screen", mf.Mesh(P, I, P * [1, 0, 1] / np.linalg.norm(P * [1, 0, 1], axis=1, keepdims=True), np.array(U)), (0.86, 0.86, 0.86))
        for y in (0.0, 1.9, 4.0):                                            # three labels, one for every side
            t = np.linspace(-0.60, 0.60, 6) + y; r0, r1 = 0.775, 0.800; P = np.array([at(r, h, a) for a in t for r, h in ((r0 - 0.005, 0.70), (r1, 1.42))]); f = np.array([(e / 5, v) for e in range(6) for v in (0, 1)]); I = np.concatenate([[(2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1)] for i in range(5)]); u0, v0, u1, v1 = k.cells_["barrelmark"]
            c = P[I[0]]; I = I if np.cross(c[1] - c[0], c[2] - c[0]) @ (c.mean(0) * [1, 0, 1]) > 0 else I[:, ::-1]; PRESS.B0("props", mf.Mesh(P, I, P * [1, 0, 1] / np.linalg.norm(P * [1, 0, 1], axis=1, keepdims=True), np.stack([u0 + f[:, 0] * (u1 - u0), v0 + f[:, 1] * (v1 - v0)], 1)), (1.05, 1.05, 1.05))
        k.T("white", mf.lathe([(0.24, 1.53), (0.20, 1.60), (0.20, 1.85), (0.27, 1.92)], 12, cap_ends=False).move(0, 0.44, 0), (0.9, 0.9, 0.9)); [k.P(mf.torus(r, 0.03, 15, 3).move(0, y, 0), (0.01, 0.01, 0.02)) for r, y in ((0.27, 1.98), (0.46, 0.45))]


# ---- the sleeve store: blocks of card in clean inks, one of them wears a sticker
def reams(k, old, x, z, w, d, h, seed, tones=None, top="cover2"):
    g = np.random.default_rng(seed); y = 0.12; key = PRESS.room_at(k._pt((x, 0.5, z))); a, b = PRESS.stuff(key); row = [a, rgb("#fff4e2"), b, rgb("#fff4e2")]; i = int(g.integers(4)); k.bx("ply", w + 0.1, 0.12, d + 0.1, x, 0, z, (0.8, 0.7, 0.6))
    while y < h - 0.05:
        q = min(g.uniform(0.34, 0.58), h - y); q = h - y if h - y - q < 0.16 else q; e = g.uniform(-0.02, 0.02, 2); PRESS.force = lambda s_, c, i=i: row[i % 4]; k.T("steel", mf.box(w * 0.97, q - 0.006, d * 0.97).rotate(y=g.uniform(-1.2, 1.2)).move(x + e[0], y, z + e[1]), (1, 1, 1)); PRESS.force = None; y += q; i += 1
    k.quad("props", (x, y + 0.012, z), (0, 1, 0), min(w, d) * 0.8, min(w, d) * 0.8, (0.2, 0, 1), k.cells_[top])
    if h > 1.2:
        s_ = 0.92
        for n, c, o in (((1, 0, 0), "carton", w), ((-1, 0, 0), "cover%d" % (seed % 8), w), ((0, 0, 1), "cover%d" % ((seed + 3) % 8), d), ((0, 0, -1), "carton", d)):
            n = np.array(n, float); k.card(c, tuple(np.array([x, 1.18, z]) + n * o / 2), tuple(n), s_, s_, off=0.03, spin=g.uniform(-7, 7))
    k.block((x, h / 2, z), (w, h, d), "wood paper")


# ---- the lockers: violet doors with sleepy eyes in a green room
def lockers(k, old):
    q0, c0 = k.quad, k.card; clean = lambda uv: uv is not None and np.allclose(uv, k.cells_["locker"])                                      # noqa: E731
    PRESS.force = inked(k, [(("steel", (0.66, 0.92, 0.80)), "#7a5cf0"), (("steel", (0.5, 0.7, 0.6)), SUN_)])
    with but(k, B=loose(k), card=lambda cell, *a, **kw: c0(cell, *a, **{**kw, **(dict(tint=(1.05, 1.05, 1.05)) if cell == "locker" else {})}), quad=lambda *a, **kw: q0(*a, **{**kw, **(dict(tint=(1.05, 1.05, 1.05)) if clean(kw.get("uv")) else {})})):
        old(k)
    PRESS.force = None


# ---- the office: every drawer has a record label for a knob
def office(k, old):
    with but(k, B=loose(k)):
        old(k)
    u0, v0, u1, v1 = k.cells_["labels"]
    for i in range(16):
        x, y = (0.25 + 0.5 * (i % 4)) / 2, (0.25 + 0.5 * (i // 4)) / 2; q = 0.112; k.cells_["label:%d" % i] = (u0 + (x - q) * (u1 - u0), v0 + (y - q) * (v1 - v0), u0 + (x + q) * (u1 - u0), v0 + (y + q) * (v1 - v0))
    k.on(B.DECK)
    with k.here(-19.55, -7.0, yaw=90):
        [k.round_card("label:%d" % ((i * 7 + j * 5) % 16), (x, 0.27 + j * 0.47, 0.692 if (i, j) in ((1, 2), (2, 0)) else 0.347), (0, 0, 1), 0.115, 10) for i, x in enumerate((-1.62, -0.97, -0.32, 0.33, 0.98, 1.63)) for j in range(3)]


def heaps():
    """The two materials with a sound of their own, drawn in ink."""
    from roomkit import tg
    import hashlib
    import inspect
    for n, f, tile, size in (("pellets", art.pellets, 1.25, 128), ("heap", art.scrap, 2.5, 256)):
        one = lambda a: dict(albedo=a, height=np.full(a.shape[:2], 0.5), rough=np.full(a.shape[:2], 0.6), metal=np.zeros(a.shape[:2]), ao=np.ones(a.shape[:2]), alpha=np.ones(a.shape[:2]))      # noqa: E731
        tg.GENERATORS["st_" + n] = lambda size=size, seed=0, f=f, one=one, **_: one(f(size)); K.material(n, "st_" + n, tile, size, dict(rev=hashlib.sha1(inspect.getsource(f).encode()).hexdigest()[:10]))


def plain(k, old):
    with but(k, B=loose(k)):
        old(k)


for _n, _f in (("press", press), ("build_hall", hall), ("echo", echo), ("cutting", cutting), ("chem", chem), ("reams", reams), ("lockers", lockers), ("hopper", plain), ("wax", plain), ("grinder", plain), ("label", plain), ("ash", plain), ("office", office)):
    swap(_n, _f)

if __name__ == "__main__":
    B.materials(K); PRESS.materials(); heaps(); B.environment(K); K.decal = stars(K.decal); K.contrast = 0.40; K.tri_budget = 133000; B.rk.run(K, B.plan, B.assemble, B.gameplay, B.shots, B.set_sky, extra=B.MOTION)
