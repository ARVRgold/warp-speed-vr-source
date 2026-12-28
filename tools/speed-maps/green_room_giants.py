"""THE GREEN ROOM, one giant per room: the thing you remember the room by, off the wall and good to hide behind; ceilings that show something; small life at
eye height. Every giant is an art.thing(kind) drawn inside its box, with its own solid boxes (draw.solid), so one can run through a wig or under a table."""
import math

import numpy as np

import green_room_art as art
from green_room_art import HUES, ball, bulbframe, coil, drum, face, rng, thing, turned
from roomkit import mf, octa, rgb, rod, unit

INK, BONE = "#17111f", "#fff6e2"


def solid(*boxes):
    """Boxes (center, size) as shares of nothing: meters inside the thing's own box."""
    def f(fn):
        fn.solid = lambda _f, b=boxes: [((x, y, z), (w, h, d)) for (x, y, z), (w, h, d) in b]; return fn
    return f


# ------------------------------------------------------------------------------------------------ plywood with an inked edge
def ring(k, pts, z, s, w=0.07, color=INK):
    """An ink line along the inside of an outline, on the face that looks to s (+1 or -1 along z)."""
    p = np.asarray(pts, float); a = 0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])); p = p if a > 0 else p[::-1]; e = np.roll(p, -1, 0) - p; e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); n = np.stack([-e[:, 1], e[:, 0]], 1); m = n + np.roll(n, 1, 0)
    m /= np.maximum((m * n).sum(1, keepdims=True), 0.55); q = p + m * w; N = len(p); P = np.concatenate([np.c_[p, np.full(N, z)], np.c_[q, np.full(N, z)]]); i = np.arange(N); j = (i + 1) % N; I = np.concatenate([np.stack([i, j, N + j], 1), np.stack([i, N + j, N + i], 1)])
    k.P(mf.Mesh(P, I if s > 0 else I[:, ::-1], np.tile([0, 0, float(s)], (2 * N, 1))), color)


def ply(k, pts, depth, color, z=0.0, w=0.07, sides=(-1, 1), style="plain"):
    """A cutout of thick plywood: outline (x, y), painted, with a black line round its faces."""
    k.inked(mf.extrude_xy([tuple(p) for p in pts], depth).move(0, 0, z), rgb(color), style)
    if w:
        for s in sides:
            ring(k, pts, z + s * (depth / 2 + 0.012), s, w)


def loft(k, color, rows, seg=14, style="plain", x=0.0, z=0.0):
    """Rows (y, half width, half depth[, dx, dz]) skinned round the y axis: bottles, coats, tubes."""
    a = np.arange(seg) * 2 * math.pi / seg; P = np.array([[x + r[1] * math.cos(t) + (r[3] if len(r) > 3 else 0), r[0], z + r[2] * math.sin(t) + (r[4] if len(r) > 4 else 0)] for r in rows for t in a]); n = len(rows); I = []
    for i in range(n - 1):
        for j in range(seg):
            b = (j + 1) % seg; I += [(i * seg + j, (i + 1) * seg + j, (i + 1) * seg + b), (i * seg + j, (i + 1) * seg + b, i * seg + b)]
    for i, q in ((0, 1), (n - 1, -1)):
        c = len(P); P = np.concatenate([P, P[i * seg:(i + 1) * seg].mean(0, keepdims=True)]); I += [(c, i * seg + j, i * seg + (j + 1) % seg)[::q] for j in range(seg)]
    I = np.array(I); T = P[I]; f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N = np.zeros_like(P)
    for c in range(3):
        np.add.at(N, I[:, c], f)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); mid = P[: n * seg].mean(0)
    if ((P[: n * seg] - mid) * N[: n * seg]).sum() < 0:
        I, N = I[:, ::-1], -N
    k.inked(mf.Mesh(P, I, N), rgb(color), style)


def teeth(k, xs, y, z, size, up=False, color=BONE):
    for x in xs:
        m = mf.cone(size * 0.42, size, 4); k.P((m if up else m.rotate(x=180)).move(x, y, z), color)


def eyeball(k, x, y, z, r, s=1, iris="#4ad0ff", lid=None, look=(0.0, 0.0)):
    """An eye that bulges out of a thing's front (s = +1) or back (-1)."""
    ball(k, "#fffaf0", r, x, y, z, 1, 1, 0.7, 10, 5); c = z + s * r * 0.69; k.P(k._disc((x + look[0] * r, y + look[1] * r, c + s * 0.012), (0, 0, s), r * 0.64, 11), INK); k.P(k._disc((x + look[0] * r, y + look[1] * r, c + s * 0.024), (0, 0, s), r * 0.53, 11), iris); k.P(k._disc((x + look[0] * r, y + look[1] * r, c + s * 0.036), (0, 0, s), r * 0.28, 8), INK)
    if lid:
        ball(k, lid, r * 1.06, x, y + r * 0.16, z, 1, 0.92, 0.66, 10, 4)


# ================================================================================================ the pit
@thing("jack", "metal")
@solid(((0, 0.65, 0), (2.0, 1.3, 2.0)), ((0, 2.7, 0), (1.15, 2.8, 1.15)))
def _jack(k, f):
    """The first of forty trapdoors: a jack in the box as tall as the room, who has seen every opening night from below."""
    k.inked(mf.box(2.0, 1.25, 2.0), rgb("#3a6ae0")); [k.bx("mustard", 2.1, 0.14, 2.1, 0, y, 0) for y in (0, 1.16)]
    for i in range(4):
        with k.here(0, 0, i * 90):
            k.paint(("gr_star", "gr_face:2", "gr_star", "gr_face:3")[i], (0, 0.66, 1.0), (0, 0, 1), 0.92, off=0.04)
    k.inked(mf.box(2.0, 0.10, 2.0).move(0, 0, -1.0).rotate(x=-68).move(0, 1.28, -0.98), rgb("#e8402a")); k.P(rod((1.0, 0.7, 0), (1.45, 0.7, 0), 0.05), "#ffc83a"); k.P(rod((1.42, 0.7, 0), (1.42, 1.05, 0), 0.05), "#ffc83a"); ball(k, "#ff4a5a", 0.13, 1.42, 1.12, 0, seg=8, ring=5)
    coil(k, "#e8ecf4", 0.50, 1.75, 0, 0, 4, 0.13, 1.18); turned(k, "#ff5aa0", [(0.30, 2.62), (0.96, 2.78), (0.98, 2.86), (0.34, 2.98)], seg=14); ball(k, "#ffd8a8", 0.72, 0, 3.42, 0, 1, 1, 0.95, 14, 9)
    for s in (-1, 1):
        eyeball(k, -0.24, 3.58, s * 0.58, 0.21, s, "#3ad06a", look=(0.12, 0)); eyeball(k, 0.24, 3.58, s * 0.58, 0.21, s, "#3ad06a", look=(-0.12, 0)); ball(k, "#ff2f3a", 0.17, 0, 3.38, s * 0.72, seg=9, ring=6); k.paint("g_mouth", (0, 3.08, s * 0.60), (0, -0.25, s), 0.42, off=0.05)
        k.inked(mf.cone(0.34, 0.95, 8).rotate(z=-s * 62).move(s * 0.34, 3.86, 0), rgb(("#3a6ae0", "#e8402a")[s > 0])); ball(k, "#ffc83a", 0.14, s * 1.12, 4.24, 0, seg=8, ring=5)
    k.lamp((0, 3.4, 1.9), "#ffd8a0", 5.0, 6.0); k.lamp((0, 3.4, -1.9), "#ffd8a0", 5.0, 6.0)


@thing("cello", "wood")
@solid(((0, 1.25, 0), (2.3, 2.5, 0.8)), ((0, 3.3, 0), (0.5, 1.7, 0.4)))
def _cello(k, f):
    """The biggest one was buried standing up. It still hums."""
    r = [(0.0, -0.05), (0.98, -0.05), (1.18, 0.35), (1.12, 0.82), (0.80, 1.10), (0.62, 1.30), (0.66, 1.52), (0.92, 1.72), (0.98, 2.10), (0.78, 2.46), (0.36, 2.60), (0.0, 2.62)]; o = r + [(-x, y) for x, y in r[-2:0:-1]]; ply(k, o, 0.62, "#d8702a", w=0.09)
    k.inked(mf.box(0.30, 1.75, 0.22).move(0, 2.30, 0.10), rgb("#3a2430")); k.inked(mf.box(0.24, 1.3, 0.12).move(0, 2.5, -0.16), rgb("#a8481a")); k.inked(mf.cylinder(0.24, 0.30, 12).rotate(z=90).move(0.15, 4.02, 0.06), rgb("#a8481a")); [k.inked(mf.cylinder(0.05, 0.9, 6).rotate(z=90).move(0.45, y, 0.06), rgb("#ffc83a")) for y in (3.45, 3.72)]
    for s in (-1, 1):
        z = s * 0.33
        for q in (-1, 1):
            eyeball(k, q * 0.36, 1.90, z, 0.21, s, "#ffb02a", "#a8481a", (0, -0.25)); k.paint("c_oil", (q * 0.80, 0.62, s * 0.31), (0, 0, s), 0.34, q * 20, off=0.03)
        k.paint("g_mouth", (0, 0.86, s * 0.31), (0, 0, s), 0.72, off=0.05); k.inked(mf.box(0.62, 0.10, 0.16).move(0, 1.30, z + s * 0.05), rgb("#3a2430"))
        for i in range(4):
            x = (i - 1.5) * 0.09; k.P(rod((x, 0.34, z + s * 0.05), (x * 0.7, 3.9 if s > 0 else 2.6, z + s * (0.0 if s > 0 else 0.04)), 0.014), BONE)
    g = rng(f); [k.inked(mf.icosphere(float(g.uniform(0.16, 0.34)), 0).move(float(g.uniform(-1.35, 1.35)), 0.04, float(q * g.uniform(0.4, 0.62))), rgb(("#5a4a62", "#6a5a72")[i % 2])) for i in range(5) for q in (-1, 1)]
    k.lamp((0, 1.8, 1.7), "#ffb878", 6.0, 6.0); k.lamp((0, 1.8, -1.3), "#ffb878", 3.0, 5.0)


# ================================================================================================ the stage
@thing("postbox", "metal")
@solid(((0, 1.6, 0), (1.75, 3.2, 1.55)), ((0, 0.45, -1.15), (1.0, 0.9, 1.0)))
def _postbox(k, f):
    """The letter box that eats the fan mail, and gives some of it back."""
    drum(k, "#e8303a", 0.92, 2.70, 0, 0.16, 0, 18); [drum(k, "#7a1a3a", 1.00, 0.20, 0, y, 0, 18) for y in (0.0, 2.72)]; turned(k, "#ff4a4a", [(1.06, 2.90), (1.02, 3.04), (0.62, 3.34), (0.0, 3.46)], seg=18); ball(k, "#ffc83a", 0.16, 0, 3.54, 0, seg=8, ring=5)
    for s in (-1, 1):
        for q in (-1, 1):
            eyeball(k, q * 0.34, 2.36, s * 0.76, 0.25, s, "#4a8aff", "#a81a3a", (q * -0.1, 0))
        k.inked(mf.box(1.36, 0.54, 0.30).move(0, 1.42, s * 0.76), rgb("#ff8a3a")); k.P(mf.box(1.14, 0.34, 0.06).move(0, 1.52, s * 0.92), INK); teeth(k, np.linspace(-0.48, 0.48, 7), 1.86, s * 0.94, 0.20); teeth(k, np.linspace(-0.40, 0.40, 6), 1.52, s * 0.94, 0.16, True); k.paint("gr_letter", (0.0, 0.86, s * 0.92), (0, 0, s), 0.56, -8 * s, off=0.05)
    g = rng(f)                                                              # its tongue: letters, down to the floor
    for i in range(16):
        t = i / 15; x = float(g.uniform(-0.38, 0.38)); y = 1.50 * (1 - t) ** 1.6 + 0.16; z = -0.95 - 0.95 * t; k.inked(mf.box(0.56, 0.05, 0.38).rotate(x=float(-52 * (1 - t) + g.uniform(-12, 12)), y=float(g.uniform(-30, 30))).move(x, y, z), rgb((BONE, "#ffd0dc", "#d8ecff")[i % 3]))
    [k.paint("gr_letter", (float(g.uniform(-0.3, 0.3)), 0.62 - 0.18 * i, -1.35 - 0.24 * i), (0, 0.85, -0.6), 0.40, float(g.uniform(-30, 30)), off=0.10) for i in range(3)]
    k.inked(mf.heap(1.0) if hasattr(mf, "heap") else mf.sphere(0.62, 10, 5).move(0, 0, 0), rgb("#ffd0dc")) if False else ball(k, "#f0d8e8", 0.62, 0, 0.12, -1.42, 0.95, 0.9, 0.85, 10, 6)
    k.lamp((0, 1.9, -2.0), "#ffd0e0", 5.0, 6.0)


@thing("bigsofa", "cloth")
@solid(((0, 0.55, -0.1), (5.0, 1.1, 2.3)), ((0, 1.45, 0.92), (4.9, 2.9, 0.62)), ((-2.35, 0.85, -0.1), (0.62, 1.7, 2.3)), ((2.35, 0.85, -0.1), (0.62, 1.7, 2.3)))
def _bigsofa(k, f):
    """The green room's sofa. Guests have been lost in it: the seat is a jaw, and it is hungry before every show."""
    c, e = "#6ad83a", "#2f8a34"; k.inked(mf.box(4.7, 0.46, 2.2).move(0, 0.10, -0.1), rgb(e), "soft"); back = [(-2.4, 0.3), (2.4, 0.3), (2.5, 2.3), (2.2, 2.75), (1.7, 2.92), (1.1, 2.78), (0.8, 2.62), (0.45, 2.88), (0.0, 3.0), (-0.45, 2.88), (-0.8, 2.62), (-1.1, 2.78), (-1.7, 2.92), (-2.2, 2.75), (-2.5, 2.3)]
    ply(k, back, 0.56, c, 0.92, 0.09); [k.inked(mf.box(1.36, 0.42, 1.55).rotate(x=4).move((i - 1) * 1.40, 0.72, -0.14), rgb(("#7ae84a", "#62cc38", "#7ae84a")[i]), "soft") for i in range(3)]
    for s in (-1, 1):
        k.inked(mf.box(0.52, 1.30, 2.1).move(s * 2.36, 0.10, -0.1), rgb(e), "soft"); m = mf.cylinder(0.38, 2.3, 14).move(0, -1.15, 0).rotate(x=90); k.inked(m.move(s * 2.36, 1.46, -0.1), rgb(c), "soft"); [k.paint("gr_star", (s * 2.36, 1.46, q * 1.16 - 0.1), (0, 0, q), 0.52, off=0.03) for q in (-1, 1)]
        eyeball(k, s * 0.74, 2.12, 0.62, 0.42, -1, "#ff5aa0", e, (-s * 0.18, -0.1)); eyeball(k, s * 0.80, 2.05, 1.18, 0.34, 1, "#ff5aa0", e, (s * 0.2, 0.1))
        k.inked(mf.cylinder(0.14, 0.2, 8).move(s * 2.1, -0.06, -0.95), rgb("#ffc83a"))
    teeth(k, np.linspace(-1.9, 1.9, 13), 0.86, -1.20, 0.42); teeth(k, np.linspace(-1.74, 1.74, 12), 0.06, -1.20, 0.34, True); k.inked(mf.box(1.0, 0.09, 1.5).rotate(x=-16).move(0.5, 0.10, -1.62), rgb("#ff5a8a"), "soft"); k.P(mf.box(3.9, 0.30, 0.04).move(0, 0.42, -1.19), INK)
    k.inked(mf.box(1.0, 0.8, 0.05).rotate(z=8).move(-1.5, 0.9, 1.22), rgb("#ffb83a"), "soft"); k.paint("gr_kiss", (0.0, 1.0, 1.21), (0, 0, 1), 0.7, 10, off=0.04); [coil(k, "#e8ecf4", 0.13, 0.6, 1.5 + 0.34 * i, 1.30, 3, 0.05, 0.62 + 0.3 * i) for i in range(2)]
    k.lamp((0, 2.2, -1.7), "#c8ff8a", 7.0, 7.0); k.lamp((0, 1.8, 2.3), "#ff8ad8", 5.0, 6.0)


@thing("bigwig", "cloth")
@solid(((-1.38, 1.2, 0), (1.2, 2.4, 2.3)), ((1.38, 1.2, 0), (1.2, 2.4, 2.3)), ((0, 3.1, 0), (3.8, 1.3, 2.3)))
def _bigwig(k, f):
    """A wig as big as a truck, in curlers, with a front door. Somebody small lives here and is late."""
    c, e = "#ffcf3a", "#f0a82a"
    for s in (-1, 1):
        ball(k, c, 0.80, s * 1.42, 0.62, 0.0, 0.94, 1.10, 1.52, 11, 6, "soft"); ball(k, e, 0.78, s * 1.50, 1.62, 0.1, 0.90, 1.05, 1.42, 11, 6, "soft"); ball(k, c, 0.80, s * 1.28, 2.62, -0.05, 1.05, 1.0, 1.50, 11, 6, "soft")
    ball(k, e, 1.02, 0.0, 3.22, 0.0, 1.35, 0.90, 1.24, 14, 8, "soft"); ball(k, c, 0.62, 0.34, 3.92, 0.1, 1.2, 0.72, 1.2, 12, 6, "soft")
    for i, (x, y, z) in enumerate(((-1.5, 2.2, 1.1), (1.62, 1.1, 1.02), (1.3, 3.0, 1.0), (-0.9, 3.4, 0.9), (-1.7, 1.05, -1.0), (1.5, 2.3, -1.12), (0.4, 3.75, -0.9), (-1.0, 3.2, -1.0))):
        m = mf.cylinder(0.24, 0.86, 8).move(0, -0.43, 0).rotate(z=90, y=(i * 40) % 80 - 40); k.inked(m.move(x, y, z), rgb(HUES[(i * 2 + 1) % 7]))
    arch = [(-0.98, 0.0), (-0.72, 0.0), (-0.72, 1.70), (-0.50, 2.10), (0.0, 2.26), (0.50, 2.10), (0.72, 1.70), (0.72, 0.0), (0.98, 0.0), (0.98, 1.80), (0.68, 2.32), (0.0, 2.54), (-0.68, 2.32), (-0.98, 1.80)]
    for s in (-1, 1):
        ply(k, arch, 0.22, "#ff5aa0", s * 1.16, 0.06); k.paint("gr_star", (0, 2.40, s * 1.29), (0, 0, s), 0.34, off=0.03); [eyeball(k, q * 0.42, 3.16, s * 1.12, 0.30, s, "#8a5aff", e, (0, -0.2)) for q in (-1, 1)]
    k.inked(mf.box(0.09, 1.98, 0.70).rotate(y=24).move(0.92, 0.05, -1.55), rgb("#4ac0c8")); ball(k, "#ffc83a", 0.08, 0.80, 1.0, -1.80, seg=8, ring=5); k.lamp((0, 1.9, 0), "#ffb0e0", 6.0, 6.0); k.glow(octa((0, 2.16, 0), 0.09, 0.09), "#ffe0f0", 1.5); k.lamp((0, 2.8, -2.0), "#ffe8b0", 5.0, 6.0)


# ================================================================================================ the second floor
@thing("tentcoat", "cloth")
@solid(((-1.22, 1.25, 0), (1.0, 2.5, 1.4)), ((1.22, 1.25, 0), (1.0, 2.5, 1.4)), ((0, 3.05, 0), (3.0, 1.1, 1.4)))
def _tentcoat(k, f):
    """A coat that waits for its giant. The front hangs open; behind it is a short cut."""
    o = [(-1.78, 0.02), (-0.78, 0.02), (-0.72, 1.55), (-0.42, 2.20), (0.0, 2.52), (0.42, 2.20), (0.72, 1.55), (0.78, 0.02), (1.78, 0.02), (1.60, 1.70), (1.42, 3.05), (0.92, 3.46), (-0.92, 3.46), (-1.42, 3.05), (-1.60, 1.70)]
    ply(k, o, 1.20, "#e0a03a", 0.0, 0.09, style="soft"); lapel = [(-0.86, 3.44), (-0.10, 2.58), (-0.62, 2.02), (-1.16, 2.56), (-0.96, 2.76), (-1.20, 3.00)]
    for s in (-1, 1):
        for q in (-1, 1):
            ply(k, [(-q * x, y) for x, y in lapel], 0.10, "#a83a5a", s * 0.66, 0.06, (s,)); [k.inked(mf.cylinder(0.12, 0.08, 10).rotate(x=90 * s).move(q * 0.98, y, s * 0.60), rgb("#5a2a4a")) for y in (0.55, 1.05, 1.55)]; k.inked(mf.box(0.56, 0.16, 0.10).rotate(z=q * 8).move(q * 1.30, 0.98, s * 0.62), rgb("#a86a1a"))
        k.paint("c_eyes", (0, 3.74, s * 0.40), (0, 0, s), 0.44, off=0.06)
    for q in (-1, 1):
        k.pipe([(q * 1.36, 3.10, 0.0), (q * 1.92, 2.2, 0.05), (q * 1.98, 1.30, 0.25)], 0.25, "#e0a03a", 0, seg=9); k.inked(mf.cylinder(0.31, 0.24, 10).move(q * 1.98, 1.10, 0.27), rgb("#a83a5a")); ball(k, BONE, 0.24, q * 1.98, 0.92, 0.30, 0.8, 1.1, 1.0, 9, 6)
    k.pipe([(-0.70, 3.42, 0), (0.70, 3.42, 0)], 0.34, "#a83a5a", 0, seg=9); ball(k, "#241a30", 0.40, 0, 3.74, 0, 1.1, 0.9, 0.95, 10, 7); turned(k, "#5a3a8a", [(0.92, 3.96), (0.94, 4.02), (0.44, 4.06), (0.42, 4.34), (0.30, 4.42), (0.0, 4.42)], seg=14); k.lamp((0, 2.0, 0), "#ff8a9a", 4.0, 5.0); k.lamp((0, 2.6, -2.0), "#ffd8a0", 5.0, 6.0)


@thing("gianttable", "wood")
@solid(((0, 2.46, 0), (4.2, 0.30, 1.9)), ((0, 3.40, 0.0), (2.4, 1.6, 0.30)), *[((x, 1.15, z), (0.36, 2.3, 0.36)) for x in (-1.85, 1.85) for z in (-0.74, 0.74)])
def _gianttable(k, f):
    """A make up table for a giant. Everybody else walks under it; whoever climbs it stands in the lights."""
    k.inked(mf.box(4.3, 0.16, 2.0).move(0, 2.48, 0), rgb("#ff9ad0")); k.inked(mf.box(4.0, 0.20, 1.74).move(0, 2.29, 0), rgb("#d83a8a"))
    for x in (-1.85, 1.85):
        for z in (-0.74, 0.74):
            turned(k, "#e8a02a", [(0.13, 0), (0.17, 0.10), (0.10, 0.30), (0.20, 0.80), (0.12, 1.30), (0.20, 1.90), (0.14, 2.10), (0.20, 2.30)], x, 0, z, 9)
    k.inked(mf.box(2.44, 1.66, 0.22).move(0, 2.62, 0), rgb("#ffb83a")); [(k.card("gr_mirror", (0, 3.45, s * 0.11), (0, 0, s), 2.10, 1.36, tint=(1.15, 1.15, 1.15), off=0.03), bulbframe(k, -1.14, 1.14, 2.70, 4.20, s * 0.17, 16)) for s in (-1, 1)]
    for s in (-1, 1):
        k.inked(mf.cylinder(0.18, 0.05, 10).rotate(x=90 * s).move(0, 2.39, s * 0.88), rgb("#ffc83a")); [k.paint(c, (x, 2.39, s * 0.87), (0, 0, s), 0.20, off=0.03) for x, c in ((-1.1, "gr_star"), (1.1, "gr_star"))]; k.lamp((0, 3.4, s * 1.4), "#ffe8c0", 5.0, 6.5)
    turned(k, "#8a5ae0", [(0.26, 2.64), (0.34, 2.72), (0.34, 3.0), (0.16, 3.1), (0.16, 3.2)], -1.65, 0, 0.45, 10); ball(k, "#ff8ac0", 0.26, -1.65, 3.36, 0.45, seg=9, ring=6); turned(k, "#4ac8c0", [(0.24, 2.64), (0.24, 3.1), (0.10, 3.26), (0.10, 3.5)], 1.62, 0, -0.42, 10); ball(k, "#ffe0ec", 0.36, 1.55, 2.86, 0.44, 1, 0.7, 1, 10, 6, "soft")
    k.lamp((0, 1.6, 0), "#ff8ad0", 4.0, 5.0); [k.paint("gr_kiss", (x, 2.27, z), (0, -1, 0), 0.4, 30 * x, off=0.03, up=(0, 0, 1)) for x, z in ((-0.9, 0.2), (0.7, -0.3))]


@thing("lipstick", "metal")
@solid(((0, 1.35, 0), (0.8, 2.7, 0.8)))
def _lipstick(k, f):
    """Shade: Opening Night."""
    drum(k, "#3a2450", 0.44, 1.05, 0, 0, 0, 14); drum(k, "#ffc83a", 0.38, 0.55, 0, 1.05, 0, 14); drum(k, "#ffc83a", 0.47, 0.10, 0, 0.98, 0, 14)
    m = mf.cylinder(0.31, 1.15, 14); top = m.P[:, 1] > 1.0; m.P[top, 1] += np.float32(m.P[top, 0] * 1.0); k.inked(m.move(0, 1.58, 0), rgb("#ff2f5a")); [face(k, q, 0, 0.52, s * 0.44, 0.52, (0, 0, s), off=0.05) for s, q in ((1, 1), (-1, 3))]; k.lamp((0, 2.2, -1.2), "#ff9ab0", 2.0, 4.0)


@thing("maskgate", "wood")
@solid(((-1.28, 1.2, 0), (1.05, 2.4, 0.9)), ((1.28, 1.2, 0), (1.05, 2.4, 0.9)), ((0, 3.2, 0), (3.2, 1.5, 0.9)))
def _maskgate(k, f):
    """The one face nobody wants to wear: its mouth is a door."""
    c = "#1fb8a8"; o = [(-1.62, 0.02), (-0.76, 0.02), (-0.80, 1.45), (-0.60, 2.02), (0.0, 2.24), (0.60, 2.02), (0.80, 1.45), (0.76, 0.02), (1.62, 0.02), (1.88, 1.1), (1.86, 2.5), (1.5, 3.5), (0.8, 4.05), (0.0, 4.2), (-0.8, 4.05), (-1.5, 3.5), (-1.86, 2.5), (-1.88, 1.1)]
    ply(k, o, 0.72, c, 0.0, 0.10); lip = [(-1.02, 0.02), (-0.76, 0.02), (-0.80, 1.45), (-0.60, 2.02), (0.0, 2.24), (0.60, 2.02), (0.80, 1.45), (0.76, 0.02), (1.02, 0.02), (1.08, 1.52), (0.78, 2.26), (0.0, 2.54), (-0.78, 2.26), (-1.08, 1.52)]
    for s in (-1, 1):
        ply(k, lip, 0.14, "#ff3a5a", s * 0.40, 0.05, (s,)); teeth(k, (-0.46, -0.16, 0.16, 0.46), 2.16, s * 0.40, 0.44); teeth(k, (-0.70, 0.70), 0.02, s * 0.46, 0.5, True)
        for q in (-1, 1):
            eyeball(k, q * 0.72, 3.14, s * 0.36, 0.42, s, ("#ffb02a", "#ff5aa0")[q > 0], None, (-q * 0.15, -0.1)); k.inked(mf.box(0.98, 0.20, 0.16).rotate(z=q * s * 0 + q * 20).move(q * 0.76, 3.62, s * 0.52), rgb("#2a1a3a")); k.round_card("gr_star", (q * 1.36, 2.28, s * 0.37), (0, 0, s), 0.01) if False else k.inked(mf.cylinder(0.27, 0.06, 12).rotate(x=90 * s).move(q * 1.38, 2.18, s * 0.36), rgb("#ff8a5a"))
        ball(k, "#ffcf3a", 0.27, 0, 2.86, s * 0.46, 1, 0.8, 1, 10, 6)
    for i in range(9):
        a = math.radians(30 + 15 * i); k.inked(mf.cone(0.17, 0.62, 6).rotate(z=math.degrees(a) - 90).move(1.62 * math.cos(a), min(2.5 + 1.62 * math.sin(a), 3.9), 0), rgb(HUES[i % 7]))
    k.lamp((0, 1.6, 0), "#ff6a7a", 5.0, 5.0); [k.lamp((0, 3.0, s * 1.8), "#d8fff0", 4.5, 6.0) for s in (-1, 1)]


# ================================================================================================ the third floor
@thing("shoe", "cloth")
@solid(((1.85, 0.60, 0), (1.60, 1.2, 1.35)), ((0.62, 0.86, 0), (0.95, 1.2, 1.35)), ((-0.32, 1.42, 0), (0.95, 1.0, 1.35)), ((-1.24, 1.98, 0), (0.95, 0.75, 1.35)), ((-2.12, 2.36, 0), (0.95, 0.44, 1.35)), ((-2.52, 3.10, 0), (0.20, 1.4, 1.35)),
       ((-1.85, 2.95, 0.62), (1.45, 0.95, 0.14)), ((-1.85, 2.95, -0.62), (1.45, 0.95, 0.14)), ((-2.34, 1.1, 0), (0.42, 2.2, 0.46)))
def _shoe(k, f):
    """The Diva's other shoe. The seat in its heel is the best box in the house."""
    side = [(2.60, 0.03), (2.68, 0.34), (2.40, 0.82), (1.80, 1.18), (0.95, 1.36), (0.35, 1.62), (-0.40, 2.16), (-1.10, 2.84), (-1.80, 3.36), (-2.30, 3.74), (-2.62, 3.82), (-2.70, 3.20), (-2.60, 2.50), (-2.52, 2.08), (-1.90, 2.12), (-1.25, 1.72), (-0.55, 0.98), (0.20, 0.32), (0.85, 0.03)]
    c = "#ff2f8a"; [ply(k, side, 0.13, c, s * 0.62, 0.08, (s,)) for s in (-1, 1)]; lin = "#ffd84a"
    top = [(2.62, 0.34), (2.40, 0.82), (1.80, 1.18), (0.95, 1.36)]; sole = [(0.95, 0.98), (0.35, 1.18), (-0.40, 1.70), (-1.25, 2.30), (-1.80, 2.54), (-2.58, 2.58)]; under = [(2.60, 0.03), (0.85, 0.03), (0.20, 0.32), (-0.55, 0.98), (-1.25, 1.72), (-1.90, 2.12), (-2.52, 2.08)]
    for rows, col, up in ((top, c, 1), (sole, lin, 1), (under, "#3a1a3a", -1)):
        for p, q in zip(rows[:-1], rows[1:]):
            d = np.array([q[0] - p[0], q[1] - p[1]]); L = float(np.hypot(*d)); n = np.array([d[1], -d[0]]) / L; n = n if n[1] * up > 0 else -n; k.inked(mf.box(L + 0.03, 0.08, 1.20).move(0, -0.04, 0).rotate(z=math.degrees(math.atan2(d[1], d[0]))).move((p[0] + q[0]) / 2 - n[0] * 0.04, (p[1] + q[1]) / 2 - n[1] * 0.04, 0), rgb(col), "soft")
    k.inked(mf.box(0.12, 1.30, 1.24).rotate(z=4).move(-2.62, 2.50, 0), rgb(c), "soft"); k.inked(mf.cylinder(0.13, 2.12, 10, True, 0.30).move(-2.30, 0, 0), rgb("#ffc83a")); drum(k, "#3a1a3a", 0.16, 0.08, -2.30, 0, 0, 10); k.inked(mf.box(0.05, 0.52, 1.18).rotate(z=-22).move(0.98, 1.0, 0), rgb("#c81a6a"), "soft")
    for s in (-1, 1):
        eyeball(k, 1.98, 1.22, s * 0.34, 0.25, 1 if s > 0 else -1, "#4ad0ff", "#a81a5a", (0.15, 0)); teeth(k, (1.5, 1.72, 1.94, 2.16, 2.38), 0.50, s * 0.70, 0.22); k.paint("gr_star", (-1.70, 2.86, s * 0.69), (0, 0, s), 0.62, 12 * s, off=0.05); k.paint("gr_rose", (0.05, 1.28, s * 0.69), (0, 0, s), 0.60, off=0.05); [k.glow(octa((x, y - 0.12, s * 0.71), 0.05, 0.05), "#fff0b0", 1.3) for x, y in side[5:10]]
    ball(k, "#ffd84a", 0.30, 1.15, 1.52, 0, 1.0, 0.9, 1.5, 10, 6); [ply(k, [(0, 0), (0.62, 0.30), (0.62, -0.30)], 0.10, "#ffd84a", 0, 0) if False else k.inked(mf.cone(0.34, 0.62, 8).rotate(x=90 * s).move(1.15, 1.52, s * 0.80), rgb("#ffd84a"), "soft") for s in (-1, 1)]
    k.lamp((-1.2, 3.6, 0), "#ffe0f0", 5.0, 6.0); k.lamp((0.6, 1.8, -1.9), "#ffb0e0", 5.0, 6.0); k.lamp((-1.3, 0.9, 0), "#5ae0ff", 4.0, 4.5)


@thing("booth3", "cloth")
@solid(((-1.24, 1.35, 0), (0.18, 2.7, 1.5)), ((1.24, 1.35, 0), (0.18, 2.7, 1.5)), ((-0.96, 1.35, 0.88), (0.42, 2.7, 0.30)), ((0.96, 1.35, 0.88), (0.42, 2.7, 0.30)), ((-0.96, 1.35, -0.88), (0.42, 2.7, 0.30)), ((0.96, 1.35, -0.88), (0.42, 2.7, 0.30)), ((0, 3.2, 0), (2.3, 0.9, 2.3)))
def _booth3(k, f):
    """The quick change: in as a king, out as a chicken. Run through it and see what you are."""
    R = 1.32; P = lambda a: (R * math.sin(math.radians(a)), 0.05, R * math.cos(math.radians(a)))                     # noqa: E731
    for m in (90, 270):
        for i in range(4):
            a, b = m - 58 + 29 * i, m - 58 + 29 * (i + 1); [k.curtain(P(u), P(v), 2.70, ("#ff3a2a", "#ffd24a")[i % 2], folds=3.0, deep=0.05) for u, v in ((a, b), (b, a))]
        for a in (m - 58, m + 58):
            p = P(a); k.inked(mf.cylinder(0.08, 2.75, 8).move(p[0], 0, p[2]), rgb("#ffc83a"))
    drum(k, "#7a2a50", 1.45, 0.05, 0, 0.0, 0, 18); drum(k, "#ffc83a", 1.44, 0.20, 0, 2.70, 0, 18); n = 12
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = lambda r, y, t: (r * math.sin(t), y, r * math.cos(t)); v = np.array([q(1.52, 2.88, a), q(1.52, 2.88, b), q(0.10, 3.86, b), q(0.10, 3.86, a)]); nn = unit(np.cross(v[1] - v[0], v[3] - v[0])); nn = nn if nn[1] > 0 else -nn; I = np.array([[0, 1, 2], [0, 2, 3]]); T = v[I[0]]; I = I if np.cross(T[1] - T[0], T[2] - T[0]) @ nn > 0 else I[:, ::-1]; k.inked(mf.Mesh(v, I, np.tile(nn, (4, 1))), rgb(("#ff3a2a", "#ffe8b0")[i % 2]))
        k.glow(octa(q(1.50, 2.80, a), 0.06, 0.06), "#ffe0a0", 1.35)
    ball(k, "#ffc83a", 0.18, 0, 3.98, 0, seg=9, ring=6)
    for s in (-1, 1):
        k.inked(mf.box(1.36, 0.62, 0.08).move(0, 2.52, s * 1.40), rgb("#2a1a4a")); k.paint(("gr_star", "gr_feather")[s > 0], (0, 2.84, s * 1.45), (0, 0, s), 0.52, off=0.03); k.paint(("gr_kiss", "gr_star")[s > 0], (0.42, 2.84, s * 1.45), (0, 0, s), 0.34, off=0.03); k.paint("g_hand", (-0.42, 2.84, s * 1.45), (0, 0, s), 0.36, off=0.03)
    k.lamp((0, 2.2, 0), "#ffe08a", 5.0, 5.0); k.lamp((0, 2.4, -2.3), "#ffd0a0", 4.0, 5.5)


@thing("bunks", "wood")
@solid(((0, 1.75, 0), (3.0, 3.5, 1.35)))
def _bunks(k, f):
    """The understudies of the understudy, in the order in which they would go on."""
    W, D = 3.0, 1.35
    for x in (-1, 1):
        for z in (-1, 1):
            k.inked(mf.box(0.16, 4.05, 0.16).move(x * (W / 2 - 0.08), 0, z * (D / 2 - 0.08)), rgb("#c86a3a")); ball(k, "#ffc83a", 0.13, x * (W / 2 - 0.08), 4.12, z * (D / 2 - 0.08), seg=8, ring=5)
    for i, (y, c, q) in enumerate(((0.28, "#ff6a5a", 0), (1.46, "#4ab8ff", 1), (2.64, "#8ae04a", 3))):
        k.inked(mf.box(W, 0.16, D).move(0, y, 0), rgb("#a84a2a")); k.inked(mf.box(W - 0.3, 0.22, D - 0.2).move(0, y + 0.16, 0), rgb("#f4ecff"), "soft"); s = -1 if i % 2 else 1
        k.inked(mf.box(W * 0.60, 0.34, D + 0.06).move(-s * W * 0.14, y + 0.26, 0), rgb(c), "soft"); [k.inked(mf.box(W * 0.60, 0.62, 0.05).move(-s * W * 0.14, y - 0.10, z * (D / 2 + 0.03)), rgb(c), "soft") for z in (-1, 1)]; ball(k, BONE, 0.30, s * (W / 2 - 0.42), y + 0.46, 0, 1.0, 0.45, 1.7, 9, 5, "soft")
        ball(k, ("#ffd0a8", "#8ad8c0", "#ffb0d0")[i], 0.27, s * (W / 2 - 0.46), y + 0.74, 0, seg=11, ring=7); [k.paint("gr_face:%d" % q, (s * (W / 2 - 0.46), y + 0.74, z * 0.26), (0, 0, z), 0.44, off=0.05) for z in (-1, 1)]; turned(k, HUES[i * 2 % 7], [(0.27, 0), (0.18, 0.20), (0.0, 0.42)], s * (W / 2 - 0.46), y + 0.90, 0, 9)
        [(ball(k, "#ffd0a8", 0.12, -s * (W / 2 + 0.06), y + 0.44, z * 0.18, 0.7, 1.3, 1.0, 8, 5)) for z in (-1, 1)]; [k.paint(p, (-s * W * 0.14 + u, y + 0.20, z * (D / 2 + 0.06)), (0, 0, z), 0.34, 9 * u, off=0.03) for z in (-1, 1) for u, p in ((-0.5, "gr_star"), (0.35, "gr_star"))]
    for x in (-0.24, 0.24):
        k.inked(mf.box(0.08, 3.4, 0.08).rotate(x=7).move(x + 0.9, 0, -D / 2 - 0.44), rgb("#ffc83a"))
    [k.P(rod((0.66, 0.35 + 0.42 * i, -D / 2 - 0.44 + 0.052 * i), (1.14, 0.35 + 0.42 * i, -D / 2 - 0.44 + 0.052 * i), 0.035), "#ffc83a") for i in range(8)]; k.lamp((0, 2.4, -1.9), "#ffe0b0", 6.0, 6.5); k.lamp((0, 2.4, 1.8), "#a0c0ff", 5.0, 6.0)


@thing("tube", "metal")
@solid(((0, 2.0, 0), (1.9, 4.0, 1.0)))
def _tube(k, f):
    """The tube that painted the sky. Somebody squeezed it in the middle; it has not forgiven them."""
    drum(k, "#3a2a5a", 0.50, 0.55, 0, 0.0, 0, 14); [k.inked(mf.box(0.07, 0.46, 0.05).move(0.50 * math.cos(a), 0.05, 0.50 * math.sin(a)), rgb("#5a4a8a")) for a in np.arange(10) * 0.628]; loft(k, "#aab4d8", [(0.52, 0.30, 0.30), (0.72, 0.36, 0.36), (0.92, 0.84, 0.70), (1.45, 0.90, 0.66), (2.0, 0.72, 0.42), (2.5, 0.92, 0.46), (3.72, 1.12, 0.06)], 13)
    k.inked(mf.box(2.36, 0.30, 0.20).move(0, 3.66, 0), rgb("#c0c8e0")); k.inked(mf.box(2.30, 0.18, 0.14).rotate(x=20).move(0, 3.92, 0.04), rgb("#a0a8c8"))
    for s in (-1, 1):
        [eyeball(k, q * 0.36, 2.72, s * 0.38, 0.25, s, "#ff5ac8", "#a0a8c8", (0, 0.1)) for q in (-1, 1)]; k.paint("g_mouth", (0, 1.98, s * 0.44), (0, 0, s), 0.60, off=0.05); k.paint("splat:0" if s > 0 else "splat:3", (0, 1.24, s * 0.70), (0, 0, s), 0.80, off=0.04)
    for i, (x, z, r, c) in enumerate(((0.1, -0.62, 0.55, "#ff4ab0"), (-0.72, -0.20, 0.40, "#ff4ab0"), (0.82, 0.24, 0.36, "#3ac8ff"), (0.2, 0.70, 0.46, "#ffd23a"), (-0.60, 0.62, 0.26, "#3ac8ff"))):
        ball(k, c, r, x, 0.02, z, 1.25, 0.36, 1.0, 10, 4)
    k.lamp((0, 2.6, 2.0), "#fff0e0", 2.6, 6.0); k.lamp((0, 2.4, -1.9), "#ffa0e0", 2.6, 5.0)


@thing("stormcage", "metal")
@solid(((0, 1.55, 1.22), (3.2, 3.1, 0.24)), ((0, 1.55, -1.22), (3.2, 3.1, 0.24)), ((0, 3.55, 0), (3.4, 0.45, 2.7)))
def _stormcage(k, f):
    """Where the thunder lives when it is not on. Run through it: the tin answers."""
    W, D, H = 3.4, 2.7, 3.35
    for x in (-1, 1):
        for z in (-1, 1):
            k.inked(mf.box(0.20, H, 0.20).move(x * (W / 2 - 0.10), 0, z * (D / 2 - 0.10)), rgb("#ffc83a"))
        k.inked(mf.box(0.20, 0.24, D).move(x * (W / 2 - 0.10), H, 0), rgb("#ffc83a"))
    [k.inked(mf.box(W, 0.24, 0.20).move(0, H, z * (D / 2 - 0.10)), rgb("#ffc83a")) for z in (-1, 1)]; [k.inked(mf.box(0.09, 0.09, D - 0.2).move(x, H + 0.10, 0), rgb("#5a4a8a")) for x in np.linspace(-1.2, 1.2, 6)]
    for z in (-1, 1):
        for i in range(5):
            x = (i - 2) * 0.60; k.inked(mf.box(0.62, 2.92, 0.05).rotate(y=11 * (-1) ** i).move(x, 0.30, z * 1.22), rgb(("#d0c8f0", "#a898e0")[i % 2])); k.P(rod((x, 3.2, z * 1.22), (x, H + 0.1, z * 1.22), 0.025), INK)
        for s in (-1, 1):
            face(k, (2, 1)[z > 0], -0.62, 2.02, z * 1.22 + s * 0.10, 0.96, (0, 0, s), -8, 0.06); face(k, (0, 2)[z > 0], 0.72, 1.32, z * 1.22 + s * 0.10, 0.80, (0, 0, s), 10, 0.06)
    bolt = [(-0.30, 0.95), (0.42, 0.95), (0.12, 0.42), (0.52, 0.42), (-0.30, -0.62), (-0.02, 0.10), (-0.42, 0.10)]
    for x in (-1, 1):
        with k.here(x * (W / 2 + 0.02), 0, 90 * x, 3.42):
            k.glow(mf.extrude_xy([(u * 0.9, v * 0.55) for u, v in bolt], 0.12), "#fff03a", 1.25); ring(k, [(u * 0.9, v * 0.55) for u, v in bolt], 0.075, 1, 0.05); ring(k, [(u * 0.9, v * 0.55) for u, v in bolt], -0.075, -1, 0.05)
        k.lamp((x * 2.6, 3.0, 0), "#fff06a", 5.0, 6.0)
    k.neon([(-1.4, 3.2, 0.2), (-0.8, 3.0, -0.3), (-0.3, 3.25, 0.25), (0.3, 3.0, -0.25), (0.8, 3.25, 0.3), (1.4, 3.05, -0.1)], "#b8a0ff", 5.0, 6.0, (0, -1, 0), r=0.035, wall=0.0)


# ================================================================================================ the top floor
@thing("bigwheel", "wood")
@solid(((0, 0.25, 0), (1.3, 0.5, 2.2)), ((0, 2.15, 0), (0.56, 3.5, 2.5)), ((0, 2.15, 0), (0.56, 2.3, 3.5)))
def _bigwheel(k, f):
    """The wheel all ropes run over. Oil it, or it screams."""
    R, y = 1.66, 2.22; T = lambda m: m.rotate(z=90).move(0, y, 0)                                                      # noqa: E731
    k.inked(T(mf.torus(R, 0.20, 22, 6)), rgb("#e8843a")); [k.inked(T(mf.torus(R - 0.02, 0.10, 22, 4).move(0, s * 0.22, 0)), rgb("#ffc83a")) for s in (-1, 1)]; k.inked(T(mf.cylinder(0.62, 0.56, 16).move(0, -0.28, 0)), rgb("#3aa890"))
    for i in range(6):
        a = math.radians(60 * i + 15); k.inked(mf.beam((0, y + 0.50 * math.sin(a), 0.50 * math.cos(a)), (0, y + 1.55 * math.sin(a), 1.55 * math.cos(a)), 0.24, 0.20), rgb("#c8642a"))
    for s in (-1, 1):
        face(k, (1, 2)[s > 0], s * 0.28, y, 0, 1.02, (s, 0, 0), 14 * s, 0.05); [k.inked(mf.beam((s * 0.46, 0.05, q * 1.15), (s * 0.42, y + 0.1, 0), 0.22, 0.16), rgb("#5a3a8a")) for q in (-1, 1)]; k.inked(mf.cylinder(0.20, 0.10, 10).rotate(z=90).move(s * 0.50 + 0.05, y, 0), rgb("#ffc83a")); k.lamp((s * 1.8, 2.4, 0), "#ffe0b0", 4.5, 6.0)
    k.inked(mf.box(1.3, 0.16, 2.6), rgb("#5a3a8a")); [k.P(rod((0, y + 0.2, q * R), (0.1 * q, 4.45, q * (R + 0.1)), 0.05), "#ffe8b8") for q in (-1, 1)]; [k.P(rod((0, y + R * math.sin(a) * 1.06, R * math.cos(a) * 1.06), (0, y + R * math.sin(b) * 1.06, R * math.cos(b) * 1.06), 0.05), "#ffe8b8") for a, b in zip(np.linspace(math.pi, 2 * math.pi, 11)[:-1], np.linspace(math.pi, 2 * math.pi, 11)[1:])]


@thing("boss", "cloth")
@solid(((0, 0.25, 0), (2.4, 0.5, 2.3)), ((0, 1.55, 0), (1.9, 2.2, 1.9)), ((0, 3.2, 0.15), (1.1, 1.3, 1.1)))
def _boss(k, f):
    """The pigeon that runs the place. All bets go through him."""
    b, c = "#6a78c8", "#a8b4f0"; g = rng(f)
    for i in range(16):
        a = i * 0.3927; r = 1.10 + 0.10 * (i % 3); p = np.array([r * math.cos(a), 0.18 + 0.12 * (i % 3), r * math.sin(a)]); d = np.array([-math.sin(a), 0.16 * (-1) ** i, math.cos(a)]) * 0.62; k.P(rod(p - d, p + d, 0.055), ("#c88a3a", "#a86a2a", "#e0a84a")[i % 3])
    ball(k, b, 1.05, 0, 1.52, 0, 0.95, 1.12, 1.02, 15, 10, "soft"); ball(k, c, 0.86, 0, 1.46, 0.36, 0.88, 1.10, 0.90, 13, 8, "soft"); ball(k, "#3ac0a0", 0.60, 0, 2.52, 0.16, 0.95, 0.80, 0.95, 13, 7, "soft"); ball(k, b, 0.58, 0, 3.10, 0.22, 1, 0.98, 1, 13, 9)
    for s in (-1, 1):
        ball(k, "#4a58a8", 0.86, s * 0.92, 1.50, -0.12, 0.30, 0.95, 1.05, 11, 7, "soft"); [k.inked(mf.cone(0.16, 0.66, 5).rotate(x=112 + 10 * i).move(s * 1.04, 1.30 - 0.26 * i, -0.62), rgb("#3a4688")) for i in range(3)]
        ball(k, "#fffaf0", 0.23, s * 0.34, 3.22, 0.62, seg=11, ring=7); ball(k, "#ff8a2a", 0.15, s * 0.36, 3.21, 0.74, seg=9, ring=6); ball(k, INK, 0.08, s * 0.35, 3.20, 0.86, seg=7, ring=5); k.inked(mf.box(0.48, 0.12, 0.14).rotate(z=s * 20).move(s * 0.34, 3.40, 0.74), rgb("#2a2a58")); k.inked(mf.box(0.34, 0.12, 0.62).move(s * 0.42, 0.52, 0.95), rgb("#ff8a5a"))
        k.inked(mf.cone(0.27, 0.46, 6).rotate(z=s * 90).move(s * 0.02, 2.50, 0.86), rgb("#e8303a"))
    k.inked(mf.cone(0.17, 0.52, 7).rotate(x=104).move(0, 3.04, 0.76), rgb("#ffc83a")); ball(k, "#fffaf0", 0.13, 0, 3.12, 0.84, 1.2, 0.7, 1, 8, 5); turned(k, "#2a2440", [(0.66, 3.50), (0.70, 3.56), (0.44, 3.60), (0.44, 3.92), (0.30, 4.06), (0.0, 4.08)], 0, 0, 0.14, 14, (0, 0, 0)); turned(k, "#e8303a", [(0.46, 3.60), (0.46, 3.72)], 0, 0, 0.14, 14, caps=False)
    [k.inked(mf.box(0.34, 0.08, 1.0).rotate(x=-24, y=16 * i).move(0.22 * i, 1.10, -1.18), rgb(("#3a4688", "#4a58a8")[i % 2])) for i in (-1, 0, 1)]; k.paint("gr_star", (0.36, 1.86, 1.08), (0.3, 0.25, 1), 0.46, off=0.09); k.lamp((0, 2.9, 2.2), "#ffe0c0", 7.0, 6.5); k.lamp((0, 2.6, -1.7), "#5ab8ff", 4.0, 5.0)


@thing("beast", "wood")
def _beast(k, f):
    """Freight nobody signed for. It is awake."""
    w, h, d = f["w"], f["h"], f["d"]; k.P(mf.box(w - 0.16, h - 0.16, d - 0.16).move(0, 0.08, 0), "#120c1a"); q = 6
    for a in range(4):
        W = (w, d)[a % 2]; D = (d, w)[a % 2]
        with k.here(0, 0, a * 90):
            for i in range(q):
                y = 0.10 + (h - 0.2) * i / q; gap = i == 3; k.inked(mf.box(W * (0.98 if not gap else 0.20), (h - 0.2) / q - 0.05, 0.09).rotate(z=(0.6, -1.0, 0.8, 0, -0.6, 1.0)[i]).move(-W * 0.38 if gap else 0, y, D / 2 - 0.05), rgb(("#c8863a", "#b87430")[i % 2]), "wood")
            [k.inked(mf.box(0.20, h, 0.14).move(s * (W / 2 - 0.10), 0, D / 2 - 0.01), rgb("#e0a048"), "wood") for s in (-1, 1)]; y = 0.10 + (h - 0.2) * 3.5 / q; k.paint("c_eyes", (W * 0.10, y, D / 2 - 0.09), (0, 0, 1), 0.36, off=0.02); [k.P(mf.cone(0.055, 0.24, 5).rotate(x=200).move(-W * 0.12 + 0.13 * i, y - (h - 0.2) / q * 0.42, D / 2 + 0.05), BONE) for i in range(4)]
            k.paint(("skull", "g_hand", "gr_star", "gr_kiss")[a], (W * 0.05, h * 0.24, D / 2 - 0.02), (0, 0, 1), 0.52, 8, off=0.06)
    k.bx("mustard", w + 0.08, 0.14, d + 0.08, 0, h - 0.08, 0); [k.P(rod((s * w * 0.42, h, z * d * 0.42), (0, min(h + 0.9, 4.4), 0), 0.03), "#ffe8b8") for s in (-1, 1) for z in (-1, 1)]; k.P(rod((0, min(h + 0.9, 4.4), 0), (0, 4.45, 0), 0.05), "#ffe8b8")


def _tiers(f):
    R, h = f["w"] / 2, f["h"]; return [((0, h * (y + v / 2), 0), (2 * R * r * q, h * v, 2 * R * r * e)) for r, y, v in ((1.0, 0.0, 0.36), (0.74, 0.36, 0.30), (0.48, 0.66, 0.24)) for q, e in ((0.92, 0.40), (0.72, 0.72), (0.40, 0.92))]


art.DRAW["cake"].solid = _tiers                                             # one can climb it
art.DRAW["fallen"].solid = lambda f: [((0, 0.6, 0), (f["w"] * 0.92, 1.2, 1.0)), ((0, 1.9, 0), (f["w"] * 0.62, 2.6, 1.0))]


# ================================================================================================ ceilings that show something
def garment(k, x, y, z, c, L=1.15, yaw=0.0, wide=1.0):
    """A dress or a coat on a hanger, hanging from y."""
    with k.here(x, z, yaw):
        k.P(rod((0, y, 0), (0, y - 0.14, 0), 0.016), INK); loft(k, c, [(y - 0.14, 0.05, 0.04), (y - 0.20, 0.27 * wide, 0.08), (y - 0.14 - L * 0.42, 0.15 * wide, 0.09), (y - 0.14 - L, 0.36 * wide, 0.17)], 5, "soft")


def pulley(k, x, y, z, r=0.22, c="#ffc83a", yaw=0.0, load=None):
    with k.here(x, z, yaw):
        k.inked(mf.cylinder(r, 0.10, 10).move(0, -0.05, 0).rotate(z=90).move(0, y, 0), rgb(c)); k.P(rod((0, y, 0), (0, 4.42, 0), 0.025), INK)
        if load:
            k.P(rod((0, y - 0.05, r), (0, load + 0.35, r), 0.022), "#ffe8b8"); loft(k, ("#e0b070", "#c89058")[int(abs(x * 3)) % 2], [(load - 0.32, 0.12, 0.10), (load - 0.12, 0.25, 0.20), (load + 0.16, 0.18, 0.14), (load + 0.36, 0.05, 0.05)], 8, "soft", 0, r); [k.paint("gr_face:%d" % (int(abs(z * 5 + x)) % 4), (0, load, r + s * 0.20), (0, 0, s), 0.28, off=0.05) for s in (-1, 1)]


def bird(k, x, y, z, yaw, c="#8a98d8"):
    with k.here(x, z, yaw):
        ball(k, c, 0.15, 0, y + 0.14, 0, 0.9, 0.95, 1.25, 6, 4); ball(k, "#3ac0a0", 0.09, 0, y + 0.31, 0.12, seg=6, ring=3); k.P(mf.cone(0.03, 0.09, 4).rotate(x=95).move(0, y + 0.31, 0.19), "#ffc83a"); [k.P(octa((s * 0.075, y + 0.335, 0.16), 0.022, 0.022), "#ff8a2a") for s in (-1, 1)]


def truss(k, p0, p1, w=0.32, step=1.25):
    """A lighting truss with three chords and two zigzag sides: a third of the kit's triangles, and nobody counts chords from below."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = float(np.linalg.norm(p1 - p0)); d = (p1 - p0) / L; b = np.cross(d, [0, 1.0, 0]); C = [b * w / 2 + [0, w / 2, 0], -b * w / 2 + [0, w / 2, 0], np.array([0, -w / 2, 0])]; n = int(L / step)
    for c in C:
        k.T("steel", rod(p0 + c, p1 + c, 0.04))
    for i in range(n):
        for a in C[:2]:
            q, e = p0 + d * L * i / n, p0 + d * L * (i + 1) / n; k.T("steel", rod(q + (a if i % 2 else C[2]), e + (C[2] if i % 2 else a), 0.024))


def ceilings(k):
    g = np.random.default_rng(11); lev = lambda key: k.on(k.spaces[key].level)                                         # noqa: E731
    # the pit: the underside of the stage, with what falls through its cracks
    for key, x0, x1, z0, z1 in (("traps", -17.2, -0.3, 5.3, 12.2), ("graves", -17.2, 2.2, -9.7, -5.3)):
        lev(key)
        with k.here(0, 0):
            n = int((x1 - x0) / 1.55)
            for i in range(n + 1):
                x = x0 + 0.3 + (x1 - x0 - 0.6) * i / n; k.inked(mf.box(0.16, 0.28, z1 - z0).move(x, 4.21, (z0 + z1) / 2), rgb(("#a8683a", "#8f5630")[i % 2]), "wood")
            for i in range(6):
                x, z = float(g.uniform(x0 + 0.8, x1 - 0.8)), float(g.uniform(z0 + 0.7, z1 - 0.7)); k.P(rod((x, 4.4, z), (x, 3.72, z), 0.012), INK); [k.paint(("boots", "gr_rose", "cards", "gr_kiss", "g_hand", "gr_feather")[i], (x, 3.50, z), (0, 0, s), 0.46, off=0.006) for s in (-1, 1)]
    # costumes on ropes
    lev("robes")
    with k.here(0, 0):
        for z in (6.4, 7.9, 11.3):
            k.P(rod((-17.2, 4.18, z), (-7.8, 4.18, z), 0.035), "#ffc83a"); n = 8
            for i in range(n):
                garment(k, -16.6 + 8.2 * (i + 0.5) / n + float(g.uniform(-0.2, 0.2)), 4.18, z, HUES[(i * 3 + int(z)) % 8], float(g.uniform(0.75, 1.05)), float(g.uniform(60, 120)), float(g.uniform(0.9, 1.25)))
    lev("quick")
    with k.here(0, 0):
        for z in (6.2, 9.0):
            k.P(rod((-4.8, 4.18, z), (4.8, 4.18, z), 0.035), "#ffc83a"); [garment(k, -4.2 + 1.4 * i, 4.18, z, HUES[(i * 2 + int(z)) % 8], 0.85, 90 + 12 * (-1) ** i, 1.1) for i in range(7) if abs(-4.2 + 1.4 * i) > 1.3 or z < 8]
    # rigging: trusses, wheels, sandbags with faces
    for key, rows, loads in (("pulleys", ((-2.2, 17.2, 6.3), (-2.2, 17.2, 11.5)), ((0.0, 6.3, 3.0), (3.6, 11.5, 2.9), (7.4, 11.5, 3.3), (8.2, 6.3, 3.1), (12.4, 6.3, 3.0), (11.0, 11.5, 2.8), (15.0, 11.5, 3.2))), ("thunder", ((-2.2, 17.2, -6.2), (-2.2, 17.2, -11.6)), ((0.4, -11.6, 3.0), (3.4, -6.2, 3.2), (10.6, -11.6, 2.9), (12.4, -6.2, 3.1), (15.4, -11.6, 3.0)))):
        lev(key)
        with k.here(0, 0):
            for x0, x1, z in rows:
                truss(k, (x0, 4.14, z), (x1, 4.14, z), 0.32)
            for x, z, y in loads:
                pulley(k, x, 3.90, z, 0.22, HUES[int(abs(x)) % 7], 90 * (int(abs(x)) % 2), y)
            for i in range(4):
                a, b = float(g.uniform(rows[0][0] + 1, rows[0][1] - 1)), float(g.uniform(rows[0][0] + 1, rows[0][1] - 1)); k.cable((a, 4.1, rows[0][2]), (b, 4.1, rows[1][2]), 0.35, 0.028, "#ffe8b8", 6)
    # planets on wires
    lev("planets")
    with k.here(0, 0):
        for i, (x, z, r) in enumerate(((-16.0, -6.6, 0.42), (-13.6, -9.1, 0.26), (-12.4, -6.2, 0.20), (-6.2, -9.2, 0.38), (-4.4, -6.4, 0.24), (-2.4, -9.0, 0.30), (-0.4, -6.6, 0.46), (1.4, -8.8, 0.22))):
            y = 3.45 + 0.35 * math.sin(i * 2.1); k.P(rod((x, y, z), (x, 4.42, z), 0.012), INK); ball(k, ("#ff8a4a", "#5ad0a0", "#ffd23a", "#ff6ab0", "#6ac8ff", "#c88aff", "#e84a4a", "#fff0c8")[i], r, x, y, z, seg=9, ring=6); r > 0.36 and turned(k, "#8af0e0", [(r * 1.25, 0), (r * 1.65, 0.02), (r * 1.25, 0.04)], x, y, z, 14, (18, 0, 12), caps=False); r > 0.24 and [face(k, i % 4, x, y, z + s * r * 0.96, r * 1.1, (0, 0, s), off=0.04) for s in (-1, 1)]
    # the rafters and who sits on them
    lev("pigeons")
    with k.here(0, 0):
        for z in (-6.1, -9.0):
            k.inked(mf.box(14.4, 0.20, 0.20).move(10.0, 3.86, z), rgb("#c8683a"), "wood"); [bird(k, 3.4 + 1.55 * i + float(g.uniform(-0.3, 0.3)), 4.06, z, float(g.uniform(-60, 60)) + (0 if z < -7 else 180), ("#8a98d8", "#b8a8c8", "#e8e0f0")[i % 3]) for i in range(9) if g.uniform() < 0.72]
        [k.inked(mf.beam((x, 4.4, -5.4), (x, 3.86, -9.6), 0.16, 0.16), rgb("#a8502a")) for x in (4.6, 7.4, 12.4, 15.6)]
    # sausages over the buffet
    lev("food")
    with k.here(0, 0):
        for a, b in (((-16.8, -6.2), (-11.6, -7.6)), ((-7.6, -11.6), (-1.4, -9.8))):
            for i in range(9):
                t = (i + 0.5) / 9; y = 4.05 - 0.55 * 4 * t * (1 - t); d = (b[0] - a[0], b[1] - a[1]); ball(k, ("#d8503a", "#e87a4a")[i % 2], 0.30, a[0] + d[0] * t, y, a[1] + d[1] * t, 1.15, 0.42, 0.42, 6, 4)
    # pneumatic post
    lev("mail")
    with k.here(0, 0):
        k.pipe([(-17.2, 4.08, 11.4), (-13.2, 4.08, 11.4), (-13.2, 4.08, 6.2), (-7.8, 4.08, 6.2)], 0.17, "#ffc83a", 1.3); k.pipe([(-17.2, 3.72, 6.6), (-10.2, 3.72, 6.6), (-10.2, 3.72, 12.2)], 0.14, "#4ac0c8", 1.3)
    # where the star came through
    lev("star")
    with k.here(0, 0):
        a = np.arange(14) * 2 * math.pi / 14; r = np.where(np.arange(14) % 2, 1.0, 1.75) * g.uniform(0.85, 1.12, 14); P = np.stack([-13.2 + r * np.cos(a) * 1.2, np.full(14, 4.40), 9.2 + r * np.sin(a)], 1); P = np.concatenate([[(-13.2, 4.40, 9.2)], P]); I = np.array([(0, 1 + i, 1 + (i + 1) % 14) for i in range(14)]); T = P[I[0]]; I = I if np.cross(T[1] - T[0], T[2] - T[0])[1] < 0 else I[:, ::-1]; k.P(mf.Mesh(P, I, np.tile([0, -1.0, 0], (15, 1))), "#1a1648")
        for i in range(14):
            p, q = P[1 + i], P[1 + (i + 1) % 14]; k.inked(mf.beam(tuple(p + [0, -0.03, 0]), tuple(q + [0, -0.03, 0]), 0.16, 0.10), rgb("#ffb84a"), "wood")
        [k.glow(octa((-13.2 + x, 4.33, 9.2 + z), q, q * 0.4), "#fff4c0", 1.4) for x, z, q in ((0.3, 0.2, 0.09), (-0.6, -0.3, 0.06), (0.8, -0.4, 0.05), (-0.2, 0.7, 0.05), (-0.9, 0.35, 0.05), (0.2, -0.8, 0.06))]


# ================================================================================================ small life at eye height
LIFE = {                                                                      # room -> what people pin, hang and forget there
    "mail": ("gr_letter", "gr_kiss", "gr_letter", "gr_rose"), "green": ("gr_kiss", "cards", "gr_star", "g_hand"), "hair": ("g_mouth", "gr_face:1", "gr_kiss", "gr_face:3"), "food": ("skull", "g_mouth", "gr_kiss", "g_hand"),
    "rain": ("gr_cloud", "gr_star", "gr_cloud", "boots"), "robes": ("boots", "gr_kiss", "gr_star", "g_hand"), "mirror": ("gr_kiss", "gr_star", "gr_kiss", "gr_rose"), "faces": ("gr_face:0", "gr_face:2", "gr_face:1", "gr_face:3"),
    "props": ("tag", "skull", "cards", "gr_star"), "walk": ("gr_cloud", "gr_star"), "diva": ("gr_rose", "gr_kiss", "gr_star", "gr_letter"), "quick": ("gr_star", "boots", "gr_kiss", "g_hand"), "under": ("gr_star", "gr_letter", "gr_face:1", "gr_star"),
    "paintshop": ("splat:0", "splat:3", "g_hand", "gr_star"), "thunder": ("gr_cloud", "gr_star", "skull", "gr_cloud"), "star": ("gr_star", "gr_star", "gr_kiss", "gr_star"), "pulleys": ("g_hand", "skull", "gr_star", "boots"), "planets": ("gr_star", "gr_face:1", "gr_star", "gr_face:3"),
    "pigeons": ("gr_feather", "gr_letter", "gr_feather", "gr_star"), "traps": ("boots", "skull", "g_hand", "gr_star"), "boiler": ("skull", "gr_face:2", "g_hand", "gr_star"), "graves": ("g_note", "skull", "g_note", "gr_rose"), "prompt": ("g_mouth", "g_note", "gr_kiss", "g_mouth"), "crawl": ("skull", "gr_star", "g_hand", "boots")}


def life(k, rooms):
    """Shelves with bottles and heads, hats on hooks, notes: every two meters of free wall. rooms: green_room_rooms (its walls and pictures)."""
    done = [0, 0]
    for key, cells in LIFE.items():
        L = k.spaces[key].level; k.on(L); g = np.random.default_rng(len(key) * 31 + L); busy = []
        for cell, wall, u, y, w, h, *_ in rooms.PICTURES.get(key, ()):
            (x, z), n = rooms.wall_at(k, key, wall, u); busy.append((x, z, w / 2))
        with k.here(0, 0):
            for ax, pos, a, b, s, d in rooms.walls(k, L, key):
                m = int((b - a) / 2.05)
                for i in range(m):
                    u = a + (b - a) * (i + 0.5) / m + float(g.uniform(-0.25, 0.25)); q = pos + s * d; x, z = (u, q) if ax == "z" else (q, u); n = (0, 0, s) if ax == "z" else (s, 0, 0)
                    if min(u - a, b - u) < 0.6 or any(abs(bx - x) < 0.5 and abs(bz - z) < bw + 0.62 or abs(bz - z) < 0.5 and abs(bx - x) < bw + 0.62 for bx, bz, bw in busy) or not rooms.clear_of_doors(k, L, x, z, n, 1.2, 1.6, 1.0):
                        continue
                    with k.here(x, z, math.degrees(math.atan2(n[0], n[2]))):
                        t = (i + len(key)) % 3
                        if t == 0:                                          # a shelf
                            k.inked(mf.box(1.0, 0.06, 0.24).move(0, 1.42, 0.13), rgb("#e8b04a")); done[1] += 1
                            [k.P(mf.cylinder(0.08, v, 4, False, 0.05).move(X, 1.48, 0.13), HUES[int(g.integers(0, 8))]) for X, v in ((-0.36, 0.30), (0.02, 0.20), (0.38, 0.34))]; k.paint(("gr_face:%d" % (i % 4), "skull", "gr_face:1")[int(g.integers(0, 3))], (-0.17, 1.62, 0.10), (0, 0, 1), 0.27, off=0.02)
                        elif t == 1:                                        # a hat on a hook, a note beside it
                            k.P(rod((-0.2, 1.72, 0), (-0.2, 1.80, 0.16), 0.02), INK); turned(k, HUES[int(g.integers(0, 8))], [(0.24, 0), (0.13, 0.04), (0.10, 0.22)], -0.2, 1.66, 0.13, 7, (62, 0, 0)); k.paint(cells[i % len(cells)], (0.32, 1.62, 0), (0, 0, 1), 0.40, float(g.uniform(-14, 14)), off=0.03); done[1] += 1
                        else:                                               # notes and kisses
                            [k.paint(cells[(i + j) % len(cells)], (-0.28 + 0.52 * j, 1.62 + 0.26 * (-1) ** j, 0), (0, 0, 1), float(g.uniform(0.32, 0.46)), float(g.uniform(-16, 16)), off=0.03) for j in range(2)]
                        done[0] += 1
    print("  life at eye height: %d places, %d of them with things" % tuple(done))


def arms(k, Y):
    """The costume stairs' handrail is one endless arm: at every floor its glove shows the way up."""
    k.on(None); W = -17.02
    for i in range(4):
        y0, y1 = Y[i] + 1.25, Y[i + 1] + 1.25; n = 12; P = [np.array([W + 0.05 * math.sin(j * 1.3), y0 + (y1 - y0) * j / n + 0.06 * math.sin(j * 0.9), -4.1 + 7.9 * j / n]) for j in range(n + 1)]
        for j in range(n):
            a, b = P[j], P[j + 1]; m = mf.cylinder(0.17, float(np.linalg.norm(b - a)) + 0.02, 7, False); D = unit(b - a); k.inked(m.rotate(x=math.degrees(math.atan2(D[2], D[1]))).move(*a), rgb(("#ff4a8a", "#fff0d8")[j % 2]))
        p = P[-1]; k.inked(mf.cylinder(0.24, 0.20, 10).rotate(x=57).move(*p), rgb("#ffc83a")); c = p + [0, 0.24, 0.34]; ball(k, BONE, 0.27, *c, 0.7, 1.0, 1.0, 8, 5)
        for j, (dy, dz) in enumerate(((0.62, 0.10), (0.16, 0.36), (0.02, 0.36), (-0.12, 0.32))):
            q = c + [0.02, 0.10 if j == 0 else 0.08 - 0.10 * j, 0.12 if j else 0.02]; e = q + [0, dy * (1 if j == 0 else 0.4), dz * 0.7]; k.inked(mf.beam(tuple(q), tuple(e + (e - q) * 0.25), 0.13, 0.13), rgb(BONE), "soft")
        k.inked(mf.cylinder(0.22, 0.12, 9).rotate(x=57).move(*(P[0] - [0, 0.05, 0.07])), rgb("#ffc83a"))
