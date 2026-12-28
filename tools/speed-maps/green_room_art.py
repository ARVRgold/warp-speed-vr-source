"""Pictures, surfaces and colors of THE GREEN ROOM (build_green_room.py). Surfaces are white paper with black ink (speed-pit/pitkit_paint.py);
every room gives them its own two colors. No words, numbers or logos on anything."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "speed-pit"))
import pitkit_paint as paint  # noqa: E402
from pitkit_paint import BLACK, STUFF, g  # noqa: E402,F401
from roomkit import mf, rgb, unit, rod, octa, frame  # noqa: E402

# room -> light, wall (surface, color), floor, ceiling
LOOK = {
    "well": ("#8fb4ff", ("planks", "#7a4a8a"), ("planks", "#c98a4a"), ("tin", "#3a3068")),
    "orch": ("#ff5a3c", ("brick", "#a8384a"), ("planks", "#8a4a5a"), ("planks", "#5a2a4a")),
    "stage": ("#ffd27a", ("planks", "#7a4a8a"), ("planks", "#d8a05a"), ("tin", "#3a3068")),
    "dock": ("#ffd27a", ("planks", "#7a4a8a"), ("planks", "#f0c060"), ("planks", "#a8703a")),
    "rail": ("#c78aff", ("brick", "#7a5ac0"), ("planks", "#c98a4a"), ("planks", "#5a3a80")),
    "shaft": ("#7cff9e", ("tin", "#3f8f7a"), ("checker", "#8ab8a0"), ("tin", "#2f5a58")),
    "crawl": ("#ff9a4a", ("brick", "#a86a4a"), ("concrete", "#8a7a80"), ("tin", "#5a4a5a")),
    "traps": ("#ff7a2a", ("brick", "#b8603a"), ("planks", "#8a6a5a"), ("planks", "#6a3a40")),
    "boiler": ("#ff3f2a", ("brick", "#8a2f3a"), ("concrete", "#7a6070"), ("tin", "#5a2a3a")),
    "graves": ("#5ab8ff", ("brick", "#3f6a98"), ("concrete", "#6a88a0"), ("planks", "#2f4a78")),
    "prompt": ("#c8ff5a", ("tin", "#6a8a3a"), ("checker", "#a0b070"), ("tin", "#3f5a3a")),
    "mail": ("#ff8ac0", ("paper", "#f09abc"), ("planks", "#c08a90"), ("tin", "#a85a88")),
    "green": ("#a0ff4a", ("paper", "#6ac84a"), ("rug", "#7ab850"), ("tin", "#3a7a4a")),
    "hair": ("#ffe05a", ("paper", "#f4cc50"), ("checker", "#f0e0b0"), ("tin", "#b88a3a")),
    "food": ("#ff9e3a", ("tiles", "#f0a868"), ("checker", "#f0d0a0"), ("tin", "#a85a3a")),
    "rain": ("#4ad0ff", ("tin", "#3a88b8"), ("tiles", "#6ab0c8"), ("tin", "#2a4a88")),
    "walk": ("#4ad0ff", ("tin", "#3a88b8"), ("planks", "#5a90b0"), ("tin", "#2a4a88")),
    "robes": ("#ff5a5a", ("paper", "#e04a58"), ("planks", "#a85a4a"), ("tin", "#7a2a48")),
    "mirror": ("#fff0c8", ("paper", "#e870a8"), ("rug", "#d890b8"), ("tin", "#a83a78")),
    "faces": ("#ffb48a", ("tiles", "#e8a088"), ("planks", "#b07a70"), ("tin", "#8a4a5a")),
    "props": ("#8a7aff", ("planks", "#6a5ac0"), ("planks", "#8a7ab0"), ("tin", "#3a3080")),
    "diva": ("#ff4aa0", ("paper", "#ff8ac0"), ("tiles", "#f0a8c8"), ("tin", "#b84a90")),
    "quick": ("#ff4a2a", ("paper", "#e8584a"), ("checker", "#e8a090"), ("tin", "#7a2a50")),
    "under": ("#7aa0ff", ("paper", "#6a8ad8"), ("planks", "#7a88b0"), ("tin", "#3a4a98")),
    "paintshop": ("#ffffff", ("brick", "#d8d0c0"), ("concrete", "#c8c0b8"), ("tin", "#8a8898")),
    "thunder": ("#9a5aff", ("tin", "#7a4ac8"), ("planks", "#7a5a98"), ("tin", "#4a2a88")),
    "star": ("#ffd23a", ("paper", "#f0b838"), ("rug", "#c88a4a"), ("planks", "#a86a2a")),
    "pulleys": ("#3affc8", ("planks", "#3fa088"), ("planks", "#6a9a80"), ("planks", "#2a6a68")),
    "planets": ("#6a6aff", ("tin", "#4a48b0"), ("planks", "#6a60a0"), ("planks", "#302a78")),
    "pigeons": ("#ff8a5a", ("planks", "#d8785a"), ("planks", "#b0785a"), ("planks", "#8a3f4a")),
}


DRAW, SOUND = {}, {}                                                        # kind of thing -> how it is drawn inside its box; what it sounds like


def thing(name, sound="wood"):
    def f(fn):
        DRAW[name] = fn; SOUND[name] = sound; return fn
    return f


def ball(k, c, r, x, y, z, sx=1.0, sy=1.0, sz=1.0, seg=10, ring=6, style="plain"):
    seg, ring = max(5, round(seg * 0.86)), max(3, round(ring * 0.84)); m = mf.sphere(r, seg, ring); m.P *= np.float32([sx, sy, sz]); m.N = np.float32(m.N / np.array([sx, sy, sz])); m.N /= np.linalg.norm(m.N, axis=1, keepdims=True); k.inked(m.move(x, y, z), rgb(c), style)


def drum(k, c, r, h, x=0.0, y=0.0, z=0.0, seg=12, style="plain"):
    k.inked(mf.cylinder(r, h, max(6, round(seg * 0.86))).move(x, y, z), rgb(c), style)


def turned(k, c, rows, x=0.0, y=0.0, z=0.0, seg=10, tilt=(0, 0, 0), style="plain", caps=True):
    """A turned thing: rows (radius, height)."""
    k.inked(mf.lathe(rows, max(6, round(seg * 0.86)), cap_ends=caps).rotate(x=tilt[0], y=tilt[1], z=tilt[2]).move(x, y, z), rgb(c), style)


def coil(k, c, r, h, x, z, turns=4, w=0.06, y=0.0):
    a = np.linspace(0, turns * 2 * math.pi, turns * 6 + 1); p = np.stack([x + r * np.cos(a), y + w + (h - 2 * w) * a / a[-1], z + r * np.sin(a)], 1)
    for q, e in zip(p[:-1], p[1:]):
        k.P(rod(q, e, w * 0.62), c)


def face(k, q, x, y, z, h, n=(0, 0, 1), spin=0.0, off=0.03):
    k.paint("gr_face:%d" % q, (x, y, z), n, h, spin, off=off)


def rng(f):
    return np.random.default_rng(int(abs(f["x"]) * 100 + abs(f["z"]) * 7 + f["L"] * 1000))


HUES = ("#ff5a4a", "#ffb83a", "#3ab8a8", "#8a5ae0", "#ff6ab0", "#5a9aff", "#a8d83a", "#f0e0c0")


# ---------------------------------------------------------------------------------------------- the pit
@thing("springs", "metal")
def _springs(k, f):
    """Springs of old trapdoors, in a frame; a jack still sits on one."""
    w, h, d = f["w"], f["h"], f["d"]; n = max(1, int(round(max(w, d) / 0.75))); lng = w >= d; r = min(w, d) * 0.40
    k.bx("ply", w, 0.14, d, 0, 0, 0); k.bx("wood", w, 0.16, d, 0, h - 0.16, 0)
    for i in range(n):
        u = (i + 0.5) / n - 0.5; coil(k, HUES[(i * 3) % 7], r, h - 0.28, u * w if lng else 0, 0 if lng else u * d, 5, 0.085, 0.14)
    for s in (-1, 1):
        for q in (-1, 1):
            k.bx("iron", 0.09, h, 0.09, s * (w / 2 - 0.05), 0, q * (d / 2 - 0.05))
    face(k, 0, 0, h + 0.10, d / 2 + 0.01, 0.46)


@thing("crates")
def _crates(k, f):
    w, h, d = f["w"], f["h"], f["d"]; g = rng(f)
    if h > 1.6:
        k.crate(w, h * 0.55, d, solid=False); k.crate(w * 0.9, h * 0.45, d * 0.9, y=h * 0.55, ry=6, solid=False, tint=(0.8, 0.9, 1.1)); face(k, int(g.integers(0, 4)), 0, h * 0.78, d * 0.45 + 0.04, 0.42)
    else:
        k.crate(w, h, d, solid=False, tint=(1.0, 0.9, 0.85)); q = int(g.integers(0, 4))
        for i, (n, r) in enumerate((((0, 0, 1), d), ((1, 0, 0), w), ((0, 0, -1), d), ((-1, 0, 0), w))):        # who packed it left a mark on every side
            k.paint(("skull", "gr_star", "gr_kiss", "boots")[(q + i) % 4], (n[0] * (r / 2 + 0.02), min(h * 0.5, 0.62), n[2] * (r / 2 + 0.02)), n, 0.52, float(g.uniform(-14, 14)), off=0.05)


@thing("boiler", "metal")
def _boil(k, f):
    """The boiler sings bass: a round front with a furnace for a mouth, pipes like hair."""
    w, h, d = f["w"], f["h"], f["d"]; m = mf.cylinder(h * 0.46, d * 0.84, 18).move(0, -d * 0.42, 0).rotate(x=90); k.inked(m.move(0, h * 0.50, -0.08), rgb("#c8402a"))
    for z in (-0.3, 0.3):
        k.inked(mf.cylinder(h * 0.485, 0.14, 18).move(0, -0.07, 0).rotate(x=90).move(0, h * 0.50, z * d), rgb("#e8a02a"))
    k.quad("props", (0, h * 0.50, d / 2 - 0.14), (0, 0, 1), h * 0.92, h * 0.92, (0, 1, 0), k.cells_["gr_boiler"], (1.5, 1.4, 1.3), 0, 0.02); k.lamp((0, h * 0.40, d / 2 + 0.7), "#ff7a1a", 9.0, 9.0)
    for s in (-1, 1):
        drum(k, "#3f8f8a", 0.42, h * 0.72, s * (w / 2 - 0.45), 0, 0.2); turned(k, "#e8a02a", [(0.44, 0), (0.30, 0.22), (0.0, 0.30)], s * (w / 2 - 0.45), h * 0.72, 0.2); k.bx("iron", 0.5, 0.5, d * 0.8, s * w * 0.20, 0, 0)
        k.pipe([(s * (w / 2 - 0.45), h * 0.8, 0.2), (s * (w / 2 - 0.45), 4.3, 0.2), (s * 0.4, 4.3, 0.1)], 0.13, "#e8a02a", 2.0); k.card("grille", (s * (w / 2 - 0.45), h * 0.34, 0.2 + 0.44), (0, 0, 1), 0.5, 0.6)
    for i in range(5):
        x = (i - 2) * 0.42; k.pipe([(x, h * 0.86 - abs(i - 2) * 0.10, -0.1), (x * 1.5, 4.45, -0.2)], 0.10, HUES[i], 0)


@thing("coal", "stone")
def _coal(k, f):
    """Sacks of coal, piled as a wall; one of them has had enough."""
    w, h, d = f["w"], f["h"], f["d"]; g = rng(f); y = 0.0; i = 0
    while y < h - 0.15:
        v = min(0.44, h - y); lng = w >= d; n = max(1, int(round((w if lng else d) / 0.72)))
        for j in range(n):
            u = ((j + 0.5 + 0.18 * (i % 2)) / (n + 0.18) - 0.5); sx, sz = (w / n * 1.06, d) if lng else (w, d / n * 1.06); ball(k, ("#6a4a5a", "#4a4260", "#7a5a50")[(i + j) % 3], 0.5, u * w if lng else 0, y + v * 0.5, 0 if lng else u * d, sx, v * 1.25, sz, 7, 4, "soft")
        y += v; i += 1
    if h > 1.5:
        for s in (-1, 1):
            face(k, 2, s * (w / 2 + 0.05) if w < d else 0, h * 0.60, 0 if w < d else s * (d / 2 + 0.05), 0.5, (s, 0, 0) if w < d else (0, 0, s))


@thing("barrel", "metal")
def _barrel(k, f):
    w, h, d = f["w"], f["h"], f["d"]; g = rng(f); c = HUES[int(g.integers(0, 7))]; r = w * 0.44; drum(k, c, r, h - 0.05, 0, 0, 0, 14)
    for y in (0.12, h * 0.5, h - 0.2):
        drum(k, "#f0d080", r * 1.06, 0.09, 0, y, 0, 14)
    drum(k, "#3a2a4a", r * 0.86, 0.05, 0, h - 0.05, 0, 14); face(k, 1, 0, h * 0.62, r + 0.02, 0.42)


def tuba(k, x, z, s, tint, yaw=0.0, lean=0.0):
    """A tuba that grows out of the floor, bell up, with teeth in the bell."""
    with k.here(x, z, yaw, 0.0, lean, 0.0):
        turned(k, tint, [(0.20 * s, -0.1), (0.20 * s, 0.5 * s), (0.17 * s, 1.0 * s), (0.24 * s, 1.35 * s), (0.44 * s, 1.62 * s), (0.56 * s, 1.70 * s), (0.50 * s, 1.66 * s), (0.20 * s, 1.38 * s)], seg=10, caps=False); drum(k, "#1f1226", 0.24 * s, 0.03, 0, 1.40 * s, 0)
        for i in range(8):
            a = i * math.pi / 4; k.P(mf.cone(0.075 * s, 0.24 * s, 4).rotate(x=180).move(0.42 * s * math.cos(a), 1.82 * s, 0.42 * s * math.sin(a)), "#f4ead0")
        t = np.linspace(0, 1.5 * math.pi, 7); p = [(0.34 * s * math.cos(a) + 0.06, 0.62 * s + 0.40 * s * math.sin(a), 0.20 * s) for a in t]; k.pipe(p, 0.075 * s, tint, 0); [drum(k, "#f0e8d8", 0.05 * s, 0.24 * s, (0.22 + 0.13 * i) * s, 0.72 * s, 0.26 * s, 7) for i in range(3)]; face(k, 3, 0, 1.18 * s, 0.24 * s, 0.36 * s, off=0.05)


@thing("tubas", "metal")
def _tubas(k, f):
    w, h, d = f["w"], f["h"], f["d"]
    if h > 1.6:
        tuba(k, -w * 0.20, 0.0, h / 1.95, "#ffbf3a", 10); tuba(k, w * 0.30, -d * 0.18, h / 2.6, "#ff8a4a", -25, -6); ball(k, "#5a6a88", 0.6, 0, -0.25, 0, w * 0.9, 0.8, d * 0.9, 9, 5)
    else:
        tuba(k, 0, 0, h / 1.9, "#8ad0e0", 30); ball(k, "#5a6a88", 0.6, 0, -0.25, 0, w * 0.9, 0.8, d * 0.9, 9, 5)


@thing("ear", "wood")
def _earthing(k, f):
    """The prompter's ear, on wheels."""
    w, h, d = f["w"], f["h"], f["d"]; k.bx("ply", w * 0.5, h - 0.14, d, 0, 0.14, 0)
    for s in (-1, 1):
        k.card("gr_ear", (s * w * 0.25, h * 0.55, 0), (s, 0, 0), d, h * 0.86); k.P(rod((s * 0.10, h * 0.9, 0), (s * w * 0.48, 0.05, d * 0.36), 0.04), "#5f6376"); [k.P(mf.cylinder(0.13, 0.08, 9).rotate(z=90).move(s * w * 0.30, 0.13, q * d * 0.38), "#2b2734") for q in (-1, 1)]


@thing("booth", "wood")
def _booth(k, f):
    """The prompt desk: a hatch, a lamp with an eye, a pile of scripts."""
    w, h, d = f["w"], f["h"], f["d"]; k.counter(w, h, d, ("planks", "#d8a83a"), ("planks", "#8a4a3a"), solid=False); face(k, 0, 0, h * 0.52, d / 2 + 0.03, 0.62)
    for i in range(4):
        k.inked(mf.box(0.42, 0.08, 0.32).rotate(y=12 * i).move(-w * 0.26, h + 0.08 * i, 0.05), rgb(("#fff6e2", "#ff8ab0", "#8ad0ff", "#fff6e2")[i]))
    k.P(rod((w * 0.30, h, 0), (w * 0.34, h + 0.42, -0.05), 0.03), "#37314a"); ball(k, "#a8e83a", 0.17, w * 0.32, h + 0.52, 0); k.lamp((w * 0.2, h + 0.85, 0.4), "#c8ff5a", 3.0, 5.0)


@thing("piano", "wood")
def _piano(k, f):
    """The pit's grand piano: the lid is shut because it bites. One climbs on it to reach the stage."""
    w, h, d = f["w"], f["h"], f["d"]; k.mass(-w / 2, 0.42, -d / 2, w / 2, h, d / 2, ("planks", "#4a2f7a"), ("planks", "#7a4ac0"), solid=False); [turned(k, "#e8b83a", [(0.10, 0), (0.06, 0.10), (0.13, 0.42)], s * (w / 2 - 0.22), 0, q * (d / 2 - 0.22), 7) for s in (-1, 1) for q in (-1, 1)]
    for s in (-1, 1):                                                        # keys that are teeth, on both long sides
        k.bx("black", w * 0.92, 0.10, 0.14, 0, h * 0.52, s * (d / 2 + 0.05)); [k.inked(mf.box(0.13, 0.20, 0.07).move(-w * 0.42 + w * 0.84 * i / 12, h * 0.60, s * (d / 2 + 0.08)), rgb("#fff6e2" if i % 3 else "#e8c85a")) for i in range(13)]; k.paint("g_eyes", (0, h * 0.86, s * (d / 2 + 0.02)), (0, 0, s), 0.34)


@thing("timpani", "metal")
def _timpani(k, f):
    w, h = f["w"], f["h"]; turned(k, "#ff8a3a", [(0.14, 0.18), (w * 0.36, 0.40), (w * 0.48, h * 0.72), (w * 0.49, h - 0.10)], seg=14); drum(k, "#4a2f7a", w * 0.51, 0.10, 0, h - 0.12, 0, 14); drum(k, "#fff0d0", w * 0.47, 0.03, 0, h - 0.02, 0, 14); face(k, 1, 0, h * 0.66, w * 0.47, 0.44)
    for i in range(3):
        a = 0.6 + i * 2.1; k.P(rod((0.12 * math.cos(a), 0.3, 0.12 * math.sin(a)), (w * 0.5 * math.cos(a), 0.0, w * 0.5 * math.sin(a)), 0.045), "#5f6376")


@thing("harp", "wood")
def _harp(k, f):
    """A harp that is somebody's rib cage."""
    w, h, d = f["w"], f["h"], f["d"]; p = [(0, 0.1, d * 0.42), (0, h * 0.95, d * 0.46), (0, h * 0.98, d * 0.1), (0, h * 0.80, -d * 0.25), (0, h * 0.72, -d * 0.46), (0, 0.15, -d * 0.1), (0, 0.1, d * 0.42)]; k.pipe(p, 0.11, "#ffc83a", 0); k.bx("wood", w, 0.14, d, 0, 0, 0)
    for i in range(8):
        u = (i + 1) / 9; z = d * 0.42 - d * 0.80 * u; k.P(rod((0, 0.16 + 0.1 * u, z * 0.8), (0, h * (0.94 - 0.20 * u), z), 0.016), "#fff6e2" if i % 2 else "#ff5a8a")
    ball(k, "#f4ead0", 0.20, 0, h * 0.98, d * 0.42, 0.9, 1.1, 1.0); k.paint("c_eyes", (0.20, h * 0.99, d * 0.42), (1, 0, 0), 0.26); k.paint("c_eyes", (-0.20, h * 0.99, d * 0.42), (-1, 0, 0), 0.26)


@thing("stands", "metal")
def _stands(k, f):
    """Music stands screwed together to a wall, sheets still on them."""
    w, h, d = f["w"], f["h"], f["d"]; k.bx("iron", 0.14, h * 0.96, d, 0, 0.04, 0); g = rng(f)
    for i in range(3):
        for j in range(2):
            y, z = 0.40 + i * h * 0.30, (j - 0.5) * d * 0.50
            for s in (-1, 1):
                k.inked(mf.box(0.05, 0.48, d * 0.44).rotate(z=-8 * s).move(s * 0.16, y - 0.05, z), rgb(("#fff6e2", "#ffd0e0", "#fff0b0")[(i + j) % 3])); k.paint(("g_note", "g_note", "g_note", "gr_kiss")[int(g.integers(0, 4))], (s * (0.16 + 0.24 * 0.139), y - 0.05 + 0.24 * 0.990, z), (s * 0.990, -0.139, 0), 0.32, float(g.uniform(-15, 15)), 0.55, off=0.045)
    for s in (-1, 1):
        k.bx("iron", w, 0.08, 0.10, 0, 0, s * d * 0.4)


# ---------------------------------------------------------------------------------------------- the stage
@thing("sun", "wood")
def _sun(k, f):
    """The other actor: a plywood sun on a stand. It has not spoken to the moon for years."""
    w, h, d = f["w"], f["h"], f["d"]; a = np.radians(np.arange(24) * 15); r = np.where(np.arange(24) % 2, d * 0.40, d * 0.52); y = h * 0.5
    for s in (-1, 1):
        P = np.concatenate([[(s * w * 0.3, y, 0)], np.stack([0 * a + s * w * 0.3, np.maximum(y + r * np.sin(a), 0.02), r * np.cos(a)], 1)]); I = np.array([(0, 1 + i, 1 + (i + 1) % 24) for i in range(24)]); m = mf.Mesh(P, I if s < 0 else I[:, ::-1], np.tile([float(s), 0, 0], (25, 1)))
        T = m.P[m.I]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[0]; m.I = m.I if n[0] * s > 0 else m.I[:, ::-1]; k.inked(m, rgb("#ff8a2a")); q = mf.cylinder(d * 0.36, 0.06, 20).rotate(z=90 * -s); k.inked(q.move(s * w * 0.32, y, 0), rgb("#ffd24a")); face(k, 2 if s > 0 else 1, s * (w * 0.32 + 0.07), y + 0.06, 0, d * 0.32, (s, 0, 0))
    b = np.concatenate([a, a[:1]]); c = np.concatenate([r, r[:1]]); [k.P(mf.beam((0, max(y + c[i] * math.sin(b[i]), 0.03), c[i] * math.cos(b[i])), (0, max(y + c[i + 1] * math.sin(b[i + 1]), 0.03), c[i + 1] * math.cos(b[i + 1])), w * 0.6, 0.05), "#8a5a34") for i in range(24)]; k.bx("wood", 0.9, 0.12, d * 0.5, 0, 0, 0)


@thing("box")
def _box(k, f):
    """Tour cases on wheels."""
    w, h, d = f["w"], f["h"], f["d"]; n = max(1, int(round(h / 1.05))); v = h / n
    for i in range(n):
        k.boxed(w, v - 0.10, d, "tourcase:0", 0, i * v + 0.08, 0, ry=(0, 5)[i % 2]); [k.P(mf.box(0.14, 0.09, 0.14).move(s * w * 0.36, i * v, q * d * 0.36), "#e8b83a") for s in (-1, 1) for q in (-1, 1)]


@thing("mail", "wood")
def _mail(k, f):
    """An avalanche of letters that came through the wall; it has swallowed a postman's boots."""
    w, h, d = f["w"], f["h"], f["d"]; g = rng(f); ball(k, "#ffe0ec", 0.5, 0, h * 0.10, 0, w * 1.0, h * 1.75, d * 1.0, 14, 8, "soft"); ball(k, "#fff0c8", 0.5, w * 0.22, h * 0.02, d * 0.12, w * 0.62, h * 1.2, d * 0.8, 12, 7, "soft")
    for i in range(46):
        a, u = g.uniform(0, 6.28), g.uniform(0.05, 1.0) ** 0.7; x, z = 0.49 * w * u * math.sin(a), 0.49 * d * u * math.cos(a); y = h * 0.10 + h * 0.875 * math.sqrt(max(1 - u * u, 0)); n = unit(np.array([x / w ** 2 * 4, (y - h * 0.1) / (h * 0.875) ** 2 + 0.25, z / d ** 2 * 4])); k.paint("gr_letter" if i % 5 else "gr_kiss", (x, max(y, 0.05), z), n, float(g.uniform(0.36, 0.60)), float(g.uniform(0, 360)), (1.0, float(g.uniform(0.85, 1.0)), float(g.uniform(0.8, 1.0))), off=0.05 + 0.002 * (i % 9))
    for s in (-1, 1):                                                        # the postman
        k.pipe([(0.10 * s + 0.5, h * 0.66, d * 0.30), (0.12 * s + 0.55, h * 0.88, d * 0.46), (0.14 * s + 0.6, h * 0.74, d * 0.60)], 0.085, "#3a5ab8", 0); k.inked(mf.box(0.17, 0.13, 0.34).move(0.14 * s + 0.6, h * 0.66, d * 0.66), rgb("#37314a"))


@thing("pigeonholes", "wood")
def _holes(k, f):
    w, h, d = f["w"], f["h"], f["d"]; k.bx("wood", w * 0.8, h, d, 0, 0, 0)
    for s in (-1, 1):
        k.card("gr_letters", (s * w * 0.4, h * 0.52, 0), (s, 0, 0), d * 0.94, h * 0.90, off=0.03)
    k.bx("ply", w, 0.10, d + 0.08, 0, h - 0.10, 0); k.bx("ply", w, 0.12, d + 0.08, 0, 0, 0)


@thing("mailbags", "cloth")
def _bags(k, f):
    w, h, d = f["w"], f["h"], f["d"]
    for i, (x, z, r) in enumerate(((-0.18, -0.30, 0.50), (0.16, 0.30, 0.48))):
        k.bag(x * w, 0, z * d, r, ("#ff9ac0", "#e8c890")[i], h / (1.42 * r) * (1.0, 0.86)[i], 40 * i)
    k.paint("gr_letter", (0.16 * w, h * 0.45, 0.30 * d + 0.47), (0, 0.1, 1), 0.42); k.paint("gr_kiss", (0.16 * w + 0.47, h * 0.45, 0.30 * d), (1, 0.1, 0), 0.36)


@thing("sofa", "cloth")
def _sofa(k, f):
    """The green room's sofa. Guests have been lost in it: the seat is a jaw."""
    w, h, d = f["w"], f["h"], f["d"]; c, e = "#6ad83a", "#3f9a34"; k.inked(mf.box(w * 0.86, 0.34, d * 0.92).move(0, 0.10, 0), rgb(e), "soft"); k.inked(mf.box(w * 0.84, 0.86, 0.46).rotate(x=8).move(0, 0.44, -d * 0.34), rgb(c), "soft")
    for i in range(3):
        k.inked(mf.box(w * 0.265, 0.24, d * 0.66).rotate(x=-5).move((i - 1) * w * 0.27, 0.56, d * 0.10), rgb(("#7ae84a", "#6ad83a", "#7ae84a")[i]), "soft")
    for s in (-1, 1):
        m = mf.cylinder(0.30, d * 0.92, 12).move(0, -d * 0.46, 0).rotate(x=90); k.inked(m.move(s * w * 0.445, 0.68, 0), rgb(c), "soft"); k.inked(mf.box(0.44, 0.66, d * 0.88).move(s * w * 0.445, 0.06, 0), rgb(e), "soft"); k.paint("gr_star", (s * w * 0.445, 0.68, d * 0.47), (0, 0, 1), 0.40)
        ball(k, "#fff6e2", 0.24, s * w * 0.17, h + 0.10, -d * 0.36); k.paint("c_oil", (s * w * 0.17 + 0.04, h + 0.08, -d * 0.36 + 0.24), (0, 0, 1), 0.20)
    n = 13
    for i in range(n):
        x = -w * 0.40 + w * 0.80 * i / (n - 1); k.P(mf.cone(0.115, 0.30, 4).move(x, 0.40, d * 0.45), "#fff6e2"); k.P(mf.cone(0.10, 0.24, 4).rotate(x=180).move(x + 0.12, 0.66, d * 0.45), "#fff6e2") if i < n - 1 else None
    k.inked(mf.box(0.62, 0.05, 1.1).rotate(x=20).move(w * 0.12, 0.28, d * 0.60), rgb("#ff5a8a"), "soft")


@thing("fridge", "metal")
def _fridge(k, f):
    w, h, d = f["w"], f["h"], f["d"]; k.bx("white", w, h, d * 0.92, 0, 0, 0, (0.85, 1.05, 0.95))
    for s in (-1, 1):
        k.card("gr_fridge", (0, h / 2, s * d * 0.46), (0, 0, s), w * 0.96, h * 0.97, off=0.03)
        for c, y, z, q, a in (("gr_letter", 0.76, -0.18, 0.30, 9), ("gr_kiss", 0.62, 0.20, 0.22, -14), ("gr_face:3", 0.44, -0.04, 0.42, 6), ("gr_star", 0.24, 0.20, 0.26, 20)):     # what people pin to it
            k.paint(c, (s * w / 2, h * y, z * d), (s, 0, 0), q, a * s, off=0.035)
    k.lamp((0, h * 0.7, d / 2 + 0.6), "#c8ffe0", 2.0, 4.5)


@thing("football", "wood")
def _foot(k, f):
    """Table football for the ones who wait."""
    w, h, d = f["w"], f["h"], f["d"]; k.bx("wood", w, 0.36, d, 0, h - 0.36, 0, (0.8, 0.55, 1.2)); k.bx("moss", w - 0.16, 0.03, d - 0.16, 0, h - 0.14, 0, (1.0, 1.5, 0.9)); [k.P(mf.beam((s * w * 0.40, 0, q * d * 0.36), (s * w * 0.36, h - 0.34, q * d * 0.30), 0.10, 0.10), "#e8b83a") for s in (-1, 1) for q in (-1, 1)]
    for i in range(5):
        x = -w * 0.36 + w * 0.18 * i; k.P(rod((x, h - 0.02, -d * 0.72), (x, h - 0.02, d * 0.72), 0.018), "#c8d0e0"); [k.inked(mf.box(0.07, 0.16, 0.06).move(x, h - 0.12, z), rgb(("#ff4a3a", "#4a8aff")[i % 2])) for z in (-0.22, 0.0, 0.22)]


@thing("vending", "metal")
def _vend(k, f):
    """A machine full of shoes for people with three feet."""
    w, h, d = f["w"], f["h"], f["d"]; k.bx("plum", w, h, d, 0, 0, 0, (1.2, 0.8, 1.3))
    for s in (-1, 1):
        k.card("shelfstuff:0", (s * w / 2, h * 0.66, 0), (s, 0, 0), d * 0.86, h * 0.52, tint=(1.35, 1.3, 1.3), off=0.03); face(k, 0, s * (w / 2), h * 0.18, 0, 0.50, (s, 0, 0)); k.lamp((s * (w / 2 + 0.6), h * 0.65, 0), "#ff9af0", 2.4, 5.0)
        k.card("grille", (0, h * 0.24, s * d / 2), (0, 0, s), w * 0.74, h * 0.26, off=0.03); k.paint("boots", (0, h * 0.70, s * d / 2), (0, 0, s), 0.62, 12 * s, off=0.035); k.paint("gr_star", (-0.22 * w, h * 0.50, s * d / 2), (0, 0, s), 0.26, -16, off=0.035); k.paint("c_cobweb", (0.26 * w, h * 0.90, s * d / 2), (0, 0, s), 0.36, 0, off=0.035)


@thing("wig", "cloth")
def _wig(k, f):
    """A wig as big as a car, in curlers; somebody small is at home."""
    w, h, d = f["w"], f["h"], f["d"]; c = "#ffcf3a"
    for x, y, z, r in ((0, 0.52, 0, 0.62), (-0.32, 0.30, 0.10, 0.46), (0.32, 0.30, -0.08, 0.46), (0.05, 0.26, 0.26, 0.44), (-0.10, 0.74, -0.06, 0.42)):
        ball(k, c, 0.5, x * w * 0.9, y * h, z * d, r * w * 0.98, r * h * 1.1, r * d * 1.25, 11, 7, "soft")
    for i, (x, y, z) in enumerate(((-0.24, 0.72, 0.30), (0.10, 0.62, 0.44), (0.32, 0.66, 0.16), (-0.02, 0.98, 0.06), (-0.38, 0.52, 0.12), (0.18, 0.92, -0.16))):
        k.inked(mf.cylinder(0.17, 0.62, 10).move(0, -0.31, 0).rotate(z=90, y=(i * 40) % 90 - 45).move(x * w, y * h, z * d), rgb(HUES[(i * 2 + 1) % 7]))
    k.paint("c_eyes", (-0.10 * w, 0.40 * h, d * 0.50), (0, 0, 1), 0.62, off=0.08); k.paint("c_eyes", (-w * 0.50, 0.42 * h, 0.1), (-1, 0, 0), 0.55, off=0.05)


@thing("dryers", "metal")
def _dryers(k, f):
    """Hair dryers that hold on to the head."""
    w, h, d = f["w"], f["h"], f["d"]
    for i in (-1, 1):
        z = i * d * 0.25; k.inked(mf.box(w * 0.9, 0.44, d * 0.40).move(0, 0.12, z), rgb("#ff6ab0"), "soft"); k.inked(mf.box(0.16, 0.8, d * 0.40).move(-w * 0.40, 0.4, z), rgb("#ff6ab0"), "soft"); k.P(rod((-w * 0.42, 0.3, z), (-w * 0.42, h * 0.9, z), 0.05), "#98a6b4"); turned(k, "#7ae0e0", [(d * 0.21, 0), (d * 0.22, 0.24), (d * 0.12, 0.42), (0.0, 0.47)], 0, h - 0.50, z, 12); k.P(rod((-w * 0.42, h * 0.9, z), (0, h * 0.92, z), 0.045), "#98a6b4")
        [k.P(mf.cone(0.05, 0.16, 4).rotate(x=180).move(d * 0.19 * math.cos(a), h - 0.48, z + d * 0.19 * math.sin(a)), "#fff6e2") for a in np.arange(7) * 0.9]; face(k, (0, 1)[i > 0], w * 0.0 + d * 0.205, h - 0.28, z, 0.26, (1, 0, 0), off=0.04)
    k.bx("wood", 0.10, h, d, -w * 0.47, 0, 0, (0.6, 1.0, 1.1)); k.card("gr_faces", (-w * 0.47 - 0.05, h * 0.66, 0), (-1, 0, 0), d * 0.86, h * 0.44, off=0.03)      # its back: the hairdresser's proudest work
    k.paint("gr_kiss", (-w * 0.47 - 0.05, h * 0.26, -d * 0.24), (-1, 0, 0), 0.34, -12, off=0.035); k.paint("c_eyes", (-w * 0.47 - 0.05, h * 0.26, d * 0.16), (-1, 0, 0), 0.44, 6, off=0.035)


@thing("counter")
def _counter(k, f):
    w, h, d = f["w"], f["h"], f["d"]; k.counter(w, h, d, ("planks", "#ffb83a"), ("planks", "#d84a6a"), solid=False)
    for i in range(4):
        turned(k, HUES[(i * 3) % 7], [(0.09, 0), (0.09, 0.22), (0.04, 0.30), (0.04, 0.38)], -w * 0.34 + i * w * 0.22, h, 0, 8)
    k.paint("gr_kiss", (0, h * 0.5, d / 2 + 0.02), (0, 0, 1), 0.4)


@thing("cake", "cloth")
def _cake(k, f):
    """A cake that looks back. Three floors, icing like drool, candles that are fingers."""
    w, h, d = f["w"], f["h"], f["d"]; R = w * 0.5
    for i, (r, y, v, c, e) in enumerate(((1.0, 0.0, 0.36, "#ffd0a0", "#ff5a8a"), (0.74, 0.36, 0.30, "#fff0d0", "#6ad0c0"), (0.48, 0.66, 0.22, "#ffb0c8", "#ffe08a"))):
        drum(k, c, R * r, h * v, 0, h * y, 0, 18); m = [(R * r * 1.05, h * (y + v) - 0.20), (R * r * 1.07, h * (y + v) - 0.06), (R * r * 0.98, h * (y + v) + 0.03), (0, h * (y + v) + 0.03)]; turned(k, e, m, seg=18)
        for j in range(0, 18, 2):
            a = j * math.pi / 9; ball(k, e, 0.13, R * r * 1.02 * math.cos(a), h * (y + v) - 0.24 - 0.10 * (j % 3), R * r * 1.02 * math.sin(a), 0.8, 1.7, 0.6, 6, 4)
    for i in range(5):
        a = i * 1.257; k.inked(mf.cylinder(0.055, 0.34, 7).move(R * 0.30 * math.cos(a), h * 0.88, R * 0.30 * math.sin(a)), rgb("#ffd0b0")); k.glow(octa((R * 0.30 * math.cos(a), h * 0.88 + 0.44, R * 0.30 * math.sin(a)), 0.06, 0.13), "#ffb23a", 1.4)
    for a, q in ((0, 0), (90, 2), (180, 3), (270, 2)):
        n = (math.sin(math.radians(a)), 0, math.cos(math.radians(a))); face(k, q, n[0] * R * 0.985, h * 0.19, n[2] * R * 0.985, 0.66, n, off=0.07); k.paint("c_eyes", (n[0] * R * 0.73, h * 0.52, n[2] * R * 0.73), n, 0.42, off=0.05)
    k.lamp((0, h + 0.9, 0), "#ffc87a", 6.0, 7.5)


@thing("buffet", "wood")
def _buffet(k, f):
    """The buffet: bowls, a jelly that shivers, a fish that listens."""
    w, h, d = f["w"], f["h"], f["d"]; k.inked(mf.box(w, h - 0.10, d * 0.94), rgb("#fff0e0"), "soft"); k.bx("ply", w + 0.08, 0.10, d + 0.06, 0, h - 0.10, 0, (1.0, 0.7, 0.5)); [k.paint("drips:0", (-w * 0.36 + w * 0.36 * i, h - 0.36, s * d * 0.48), (0, 0, s), 0.55, tint=((1.0, 0.5, 0.6), (0.6, 0.9, 0.8), (1.0, 0.8, 0.4))[i]) for i in range(3) for s in (-1, 1)]
    turned(k, "#ff4a6a", [(0.26, 0), (0.24, 0.14), (0.17, 0.30), (0.0, 0.36)], -w * 0.30, h, 0, 9); k.paint("c_eyes", (-w * 0.30, h + 0.14, 0.25), (0, 0, 1), 0.22); turned(k, "#5ab8ff", [(0.10, 0), (0.28, 0.16), (0.24, 0.16), (0.10, 0.05)], 0.02, h, 0.02, 10)
    [ball(k, HUES[(i * 2) % 7], 0.10, 0.02 + 0.11 * math.cos(i * 1.6), h + 0.20, 0.02 + 0.11 * math.sin(i * 1.6), seg=6, ring=4) for i in range(4)]; turned(k, "#c8d0e0", [(0.30, 0), (0.30, 0.02), (0.22, 0.18), (0.0, 0.26)], w * 0.32, h, 0, 11); k.P(octa((w * 0.32, h + 0.30, 0), 0.04), "#e8b83a")


@thing("urn", "metal")
def _urn(k, f):
    """The tea urn, taller than the tea lady."""
    w, h, d = f["w"], f["h"], f["d"]; r = min(w, d) * 0.46; k.bx("wood", w, 0.5, d, 0, 0, 0)
    for s in ((-1, 1) if w > 1.35 else (0,)):
        x = s * w * 0.25; q = r if s == 0 else w * 0.23; turned(k, "#ffb23a", [(q * 0.7, 0.5), (q, 0.75), (q, h * 0.72), (q * 0.72, h * 0.86), (q * 0.2, h * 0.94), (0.05, h)], x, 0, 0, 12); [k.P(rod((x, 0.82, z * q), (x, 0.80, z * (q + 0.16)), 0.05), "#37314a") for z in (-1, 1)]; [face(k, 1 if s <= 0 else 0, x, h * 0.56, z * q * 0.98, min(0.5, q * 1.0), (0, 0, z), off=0.05) for z in (-1, 1)]


@thing("tank", "metal")
def _tank(k, f):
    """The rain tank: hoops, a porthole, somebody lives in it."""
    w, h, d = f["w"], f["h"], f["d"]; R = w * 0.49; drum(k, "#3a9ad0", R, h - 0.1, 0, 0, 0, 20)
    for y in (0.10, h * 0.36, h * 0.66, h - 0.22):
        drum(k, "#e8a02a", R * 1.03, 0.12, 0, y, 0, 20)
    turned(k, "#2a6aa0", [(R, h - 0.12), (R * 0.5, h + 0.18), (0.0, h + 0.24)], seg=20)
    for a in (0, 120, 240):
        n = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); c = n * R * 0.96 + [0, h * 0.51, 0]; M = np.array(frame(c, n, (0, 1, 0))); k.inked(mf.cylinder(0.46, 0.14, 14).rotate(x=90).transform(M), rgb("#ffd05a")); k.glow(k._disc(c + n * 0.15, n, 0.36, 12), "#8af0ff", 0.85); k.paint("c_eyes", c + n * 0.16, n, 0.40)
    k.pipe([(0, h + 0.1, 0), (0, 8.4, 0)], 0.16, "#e8a02a", 2.0); k.lamp((0, h * 0.5, R + 1.0), "#5ad8ff", 7.0, 8.0)


@thing("pump", "metal")
def _pump(k, f):
    """A hand pump with two handles that go on without anybody."""
    w, h, d = f["w"], f["h"], f["d"]; k.bx("iron", w, 0.2, d, 0, 0, 0); drum(k, "#ff6a3a", min(w, d) * 0.34, h * 0.72, 0, 0.2, 0, 12); drum(k, "#ffd05a", min(w, d) * 0.38, 0.12, 0, h * 0.70, 0, 12); turned(k, "#ff6a3a", [(min(w, d) * 0.30, 0), (0.14, h * 0.12), (0.07, h * 0.2)], 0, h * 0.78, 0, 12); m = max(w, d) * 0.5
    a = (m, 0, 0) if w > d else (0, 0, m); k.P(rod(tuple(-np.array(a) + [0, h * 0.86, 0]), tuple(np.array(a) + [0, h * 0.98, 0]), 0.05), "#37314a")
    for n in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)):
        face(k, 2, n[0] * min(w, d) * 0.33, h * 0.46, n[2] * min(w, d) * 0.33, 0.34, n, off=0.05)


@thing("pipes", "metal")
def _pipes(k, f):
    """A bundle of pipes with a valve."""
    w, h, d = f["w"], f["h"], f["d"]; lng = d >= w; n = max(2, int(round(max(w, d) / 0.42))); r = 0.17
    for i in range(n):
        u = (i + 0.5) / n - 0.5; x, z = (0.10 * (-1) ** i, u * d) if lng else (u * w, 0.10 * (-1) ** i); k.pipe([(x, 0, z), (x, h - 0.1 * (i % 2), z)], r, ("#e8a02a", "#3ab8c8", "#e85a4a")[i % 3], 0.9)
    k.bx("iron", w, 0.14, d, 0, h * 0.40, 0); k.bx("iron", w, 0.14, d, 0, 0, 0)
    for s in (-1, 1):
        c = np.array([s * (w / 2 + 0.05), h * 0.62, 0]) if lng else np.array([0, h * 0.62, s * (d / 2 + 0.05)]); nn = np.array([s, 0, 0]) if lng else np.array([0, 0, s]); [k.P(rod(c + 0.24 * np.array([0, math.cos(a), 0]) + 0.24 * math.sin(a) * np.cross(nn, [0, 1, 0]), c + 0.24 * np.array([0, math.cos(b), 0]) + 0.24 * math.sin(b) * np.cross(nn, [0, 1, 0]), 0.035), "#ff3d6a") for a, b in zip(np.arange(8) * 0.785, np.arange(1, 9) * 0.785)] if h > 1.4 else None


# ---------------------------------------------------------------------------------------------- the second floor
@thing("coats", "cloth")
def _coats(k, f):
    """Coats that stand by themselves."""
    w, h, d = f["w"], f["h"], f["d"]; g = rng(f); lng = d >= w; L = max(w, d); n = int(round(L / 0.26)); k.P(rod((0, h - 0.06, -d / 2) if lng else (-w / 2, h - 0.06, 0), (0, h - 0.06, d / 2) if lng else (w / 2, h - 0.06, 0), 0.04), "#c8d0e0")
    for i in range(n):
        u = ((i + 0.5) / n - 0.5) * L; v = float(g.uniform(1.45, 1.85)) if i % 4 != 1 else h - 0.25; c = HUES[int(g.integers(0, 8))]; q = min(w, d); m = mf.lathe([(0.52, 0.0), (0.50, 0.12), (0.40, v * 0.62), (0.46, v * 0.84), (0.20, v), (0.0, v)], 6); m.P *= np.float32([0.20, 1, q * 0.95]) if not lng else np.float32([q * 0.95, 1, 0.20]); k.inked(m.move(0 if lng else u, h - 0.10 - v, u if lng else 0), rgb(c), "soft")
    for s in (-1, 1):
        [k.bx("iron", 0.08, h, 0.08, 0 if lng else e * (w / 2 - 0.04), 0, e * (d / 2 - 0.04) if lng else 0) for e in (-1, 1)]; p = (s * (w / 2 - 0.06), h * 0.70, 0.3) if lng else (0.3, h * 0.70, s * (d / 2 - 0.06)); k.paint("c_eyes", p, (s, 0, 0) if lng else (0, 0, s), 0.44, off=0.09)


@thing("trunk")
def _trunk(k, f):
    w, h, d = f["w"], f["h"], f["d"]; k.boxed(w, h * 0.72, d, "suitcase:0", 0, 0, 0); m = mf.cylinder(d * 0.5, w, 12).move(0, -w / 2, 0).rotate(z=90); m.P *= np.float32([1, 0.62, 1]); k.inked(m.move(0, h * 0.72, 0), rgb("#c8482a")); [k.P(mf.cone(0.05, 0.13, 4).rotate(x=180).move(-w * 0.42 + w * 0.12 * i, h * 0.75, d * 0.52), "#fff6e2") for i in range(8)]; [k.bx("mustard", 0.10, h * 0.74, d + 0.04, s * w * 0.36, 0, 0) for s in (-1, 1)]


def bulbframe(k, x0, x1, y0, y1, z, n, color="#ffe0a0", s=1):
    """Bulbs round a mirror."""
    L = 2 * (x1 - x0 + y1 - y0); a = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]; at = np.r_[0, np.cumsum([math.dist(p, q) for p, q in zip(a[:-1], a[1:])])]
    for i in range(n):
        u = (i + 0.5) / n * L; k.glow(octa((np.interp(u, at, [p[0] for p in a]), np.interp(u, at, [p[1] for p in a]), z), 0.062, 0.062), color, 1.35)


@thing("mirrors", "glass")
def _mirrors(k, f):
    """A pair of dressing mirrors back to back, framed with bulbs."""
    w, h, d = f["w"], f["h"], f["d"]; lng = w >= d; W = max(w, d); t = min(w, d)
    with k.here(0, 0, 0 if lng else 90):
        k.bx("mustard", W, h, t * 0.6, 0, 0, 0, (1.0, 0.75, 0.9))
        for s in (-1, 1):
            with k.here(0, 0, 0 if s > 0 else 180):
                k.card("gr_mirror", (0, h * 0.56, t * 0.3), (0, 0, 1), W * 0.80, h * 0.74, tint=(1.15, 1.15, 1.15), off=0.03); bulbframe(k, -W * 0.45, W * 0.45, h * 0.13, h * 0.97, t * 0.3 + 0.06, 22); k.lamp((0, h * 0.6, t / 2 + 0.7), "#ffe8c0", 3.2, 5.5)


@thing("vanity")
def _vanity(k, f):
    """A dressing table: pots, a powder puff with an opinion, a mirror one can shoot over."""
    w, h, d = f["w"], f["h"], f["d"]; lng = w >= d; W = max(w, d); t = min(w, d)
    with k.here(0, 0, 0 if lng else 90):
        k.bx("pink", W, h - 0.08, t * 0.9, 0, 0, 0, (0.95, 1.2, 0.95)); k.bx("white", W + 0.08, 0.08, t, 0, h - 0.08, 0)
        for s in (-1, 1):
            [k.bx("white", W * 0.42, 0.30, 0.05, q * W * 0.24, 0.16 + 0.42 * j, s * t * 0.45 - 0.025) for q in (-1, 1) for j in range(2)]; k.paint("gr_kiss", (0, h * 0.72, s * t * 0.46), (0, 0, s), 0.30, off=0.06)
        for i in range(5):
            turned(k, HUES[(i * 3 + 1) % 7], [(0.08, 0), (0.09, 0.12), (0.05, 0.16), (0.05, 0.16 + 0.05 * (i % 3))], -W * 0.40 + W * 0.17 * i, h, 0.12 * (-1) ** i, 7)
        ball(k, "#ffd0e0", 0.17, W * 0.36, h + 0.14, 0, 1, 0.8, 1, 8, 5, "soft"); k.paint("c_eyes", (W * 0.36, h + 0.15, 0.17), (0, 0, 1), 0.18)


@thing("heads", "wood")
def _heads(k, f):
    """Spare faces on a wall of their own."""
    w, h, d = f["w"], f["h"], f["d"]; lng = w >= d; W = max(w, d); t = min(w, d)
    with k.here(0, 0, 0 if lng else 90):
        k.bx("rust", W, h, t * 0.7, 0, 0, 0, (0.9, 1.0, 1.1)); [k.card("gr_faces", (0, h * 0.60, s * t * 0.35), (0, 0, s), W * 0.94, h * 0.62, off=0.03) for s in (-1, 1)]; k.bx("wood", W + 0.06, 0.10, t, 0, h - 0.10, 0)
        for s in (-1, 1):
            for i in range(3):
                x = (i - 1) * W * 0.30; ball(k, ("#ffd0b0", "#8ad8b0", "#ffe08a")[(i + s) % 3], 0.17, x, 0.34, s * t * 0.36, 0.85, 1.15, 0.8, 8, 6); k.paint("c_eyes", (x, 0.38, s * (t * 0.36 + 0.13)), (0, 0, s), 0.20, off=0.03)


@thing("shark", "wood")
def _sharkthing(k, f):
    """The shark from the pirate show: on wheels, patched, half price."""
    w, h, d = f["w"], f["h"], f["d"]; y = 0.34; k.bx("ply", w * 0.7, 0.16, d * 0.7, 0, 0.16, 0); [k.P(mf.cylinder(0.17, 0.12, 9).rotate(x=90).move(s * w * 0.28, 0.17, q * d * 0.36), "#2b2734") for s in (-1, 1) for q in (-1, 1)]; hh = h * 0.60
    rows = ((-0.50, 0.18, 0.12), (-0.30, 0.62, 0.62), (0.0, 1.0, 1.0), (0.26, 0.86, 0.92), (0.50, 0.42, 0.40)); c0 = k.cells_["gr_shark"]
    for s in (-1, 1):                                                        # the painted flanks
        P, UV = [], []
        for x, v, e in rows:
            P += [(x * w, y + hh * 0.5 - hh * v * 0.5, s * d * 0.40 * e), (x * w, y + hh * 0.5 + hh * v * 0.5, s * d * 0.34 * e)]; q = x + 0.5; UV += [(c0[0] + (c0[2] - c0[0]) * q, c0[1] + (c0[3] - c0[1]) * (0.5 - v * 0.5)), (c0[0] + (c0[2] - c0[0]) * q, c0[1] + (c0[3] - c0[1]) * (0.5 + v * 0.5))]
        I = np.array([t for i in range(4) for q in [2 * i] for t in ((q, q + 2, q + 3), (q, q + 3, q + 1))]); m = mf.Mesh(np.array(P), I if s > 0 else I[:, ::-1], np.tile([0, 0, float(s)], (10, 1)), np.array(UV)); T = m.P[m.I]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).sum(0); m.I = m.I if n[2] * s > 0 else m.I[:, ::-1]; k.B("props", m, (1.1, 1.1, 1.1))
    for top in (0, 1):
        P = [(x * w, y + hh * 0.5 + (hh * v * 0.5 if top else -hh * v * 0.5), s * d * (0.34 if top else 0.40) * e) for x, v, e in rows for s in (-1, 1)]; I = np.array([t for i in range(4) for q in [2 * i] for t in ((q, q + 2, q + 3), (q, q + 3, q + 1))]); m = mf.Mesh(np.array(P), I, None); T = m.P[m.I]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m.I = m.I if n[:, 1].sum() * (1 if top else -1) > 0 else m.I[:, ::-1]; m.N = np.float32(np.tile([0, 1.0 if top else -1.0, 0], (10, 1))); k.inked(m, rgb("#4a78b8" if top else "#e8f0f0"))
    k.inked(mf.box(0.62, 0.62, 0.08).rotate(z=24).move(-0.05, y + hh - 0.10, 0), rgb("#4a78b8")); k.inked(mf.box(0.10, 0.95, 0.10).rotate(z=-20).move(-w * 0.49, y + hh * 0.16, 0), rgb("#4a78b8")); k.P(rod((w * 0.1, y + hh, 0.1), (w * 0.12, y + hh * 0.7, d * 0.40), 0.014), "#fff6e2"); k.paint("tag", (w * 0.12, y + hh * 0.52, d * 0.42), (0, 0, 1), 0.36, 12, off=0.05)


@thing("shelf", "wood")
def _shelf(k, f):
    w, h, d = f["w"], f["h"], f["d"]; lng = w >= d; W = max(w, d); t = min(w, d)
    with k.here(0, 0, 0 if lng else 90):
        n = 2; v = h / n; k.bx("plum", W * 0.98, h - 0.04, t * 0.55, 0, 0.02, 0, (0.7, 0.7, 0.9))
        for i in range(n):
            [k.card("shelfstuff:0", (0, v * (i + 0.5), s * t * 0.28), (0, 0, s), W - 0.14, v - 0.10, tint=(1.1, 1.1, 1.1), off=0.03) for s in (-1, 1)]
        for i in range(n + 1):
            k.bx("wood", W, 0.09, t, 0, min(v * i, h - 0.09), 0)
        [k.bx("wood", 0.10, h, t, s * (W / 2 - 0.05), 0, 0) for s in (-1, 1)]


# ---------------------------------------------------------------------------------------------- the third floor
@thing("tub", "metal")
def _tub(k, f):
    """The diva's bath: roses, one leg out, claws that walk at night."""
    w, h, d = f["w"], f["h"], f["d"]; m = mf.lathe([(0.30, 0.20), (0.44, 0.42), (0.50, h * 0.86), (0.53, h * 0.90), (0.47, h * 0.90), (0.44, h * 0.70)], 16, cap_ends=False); m.P *= np.float32([w * 0.95, 1, d * 0.95]); k.inked(m, rgb("#fff0f4")); e = mf.disc(0.46, 16); e.P *= np.float32([w * 0.95, 1, d * 0.95]); k.inked(e.move(0, h * 0.78, 0), rgb("#ff8ac0"), "soft"); g = rng(f)
    for i in range(22):
        a, u = g.uniform(0, 6.28), math.sqrt(g.uniform(0, 1)) * 0.40; ball(k, ("#ff2f5a", "#ff5a8a", "#ffd24a")[i % 3], 0.14, u * w * 0.95 * math.cos(a), h * 0.82, u * d * 0.95 * math.sin(a), 1, 0.7, 1, 6, 4, "soft")
    for s in (-1, 1):
        for q in (-1, 1):
            turned(k, "#ffc83a", [(0.05, 0.34), (0.10, 0.20), (0.06, 0.10), (0.15, 0.0)], s * w * 0.30, 0, q * d * 0.30, 7)
    k.pipe([(w * 0.10, h * 0.8, 0.1), (w * 0.24, h * 1.35, 0.15), (w * 0.44, h * 1.02, 0.18)], 0.11, "#8a5ae0", 0); k.inked(mf.box(0.34, 0.14, 0.18).rotate(z=20).move(w * 0.48, h * 0.94, 0.18), rgb("#8a5ae0")); face(k, 3, 0, h * 0.55, d * 0.47, 0.50, off=0.05)


@thing("screen", "wood")
def _screen(k, f):
    """A folding screen; eyes above it."""
    w, h, d = f["w"], f["h"], f["d"]; lng = w >= d; W = max(w, d); n = 3
    with k.here(0, 0, 0 if lng else 90):
        for i in range(n):
            x = (i - 1) * W / n; a = 14 * (-1) ** i; k.inked(mf.box(W / n * 1.0, h - 0.10, 0.09).move(0, 0.10, 0).rotate(y=a).move(x, 0, 0), rgb("#fff0d8")); nx, nz = math.sin(math.radians(a)), math.cos(math.radians(a)); [k.card("gr_bill:%d" % ((i * 1 + (0 if s > 0 else 2) + int(abs(f["x"]))) % 4), (x + s * nx * 0.045, h * 0.52, s * nz * 0.045), (s * nx, 0, s * nz), W / n * 0.86, h * 0.80, off=0.02) for s in (-1, 1)]
        k.paint("c_eyes", (W * 0.1, h + 0.12, 0.0), (0, 0, 1), 0.40, off=0.02); k.paint("c_eyes", (W * 0.1, h + 0.12, 0.0), (0, 0, -1), 0.40, off=0.02)


@thing("flowers", "stone")
def _flowers(k, f):
    w, h, d = f["w"], f["h"], f["d"]; turned(k, "#5a9aff", [(0.18, 0), (0.34, 0.24), (0.30, 0.52), (0.18, 0.60), (0.26, 0.66)], 0, 0, 0, 10); face(k, 2, 0, 0.36, 0.33, 0.34, off=0.05)
    for i in range(9):
        a = i * 0.70; r = 0.16 + 0.18 * (i % 3) / 2; p = np.array([r * math.cos(a) * 1.4, h - 0.10 - 0.12 * (i % 3), r * math.sin(a) * 1.4]); k.P(rod((0, 0.6, 0), tuple(p), 0.02), "#2a8a3a"); ball(k, ("#ff2f5a", "#ffd24a", "#ff8ac0")[i % 3], 0.14, *p, seg=6, ring=4, style="soft")


@thing("wardrobe", "wood")
def _wardrobe(k, f):
    """A wardrobe with doors ajar: a claw, and dark."""
    w, h, d = f["w"], f["h"], f["d"]; lng = w >= d; W = max(w, d); t = min(w, d); c = HUES[(int(abs(f["x"]) * 3) + f["L"]) % 7]
    with k.here(0, 0, 0 if lng else 90):
        k.inked(mf.box(W, h - 0.12, t * 0.92), rgb(c), "wood"); k.bx("mustard", W + 0.10, 0.14, t, 0, h - 0.14, 0)
        for s in (-1, 1):
            k.quad("dark", (0, h * 0.47, s * t * 0.46), (0, 0, s), 0.20, h * 0.76, (0, 1, 0), (0, 0, 1, 1), (1, 1, 1), 0, 0.02)
            for q in (-1, 1):
                k.inked(mf.box(W * 0.40, h * 0.76, 0.05).move(q * W * 0.27, h * 0.09, s * t * 0.47), rgb("#ffe8c0"), "wood"); k.P(octa((q * 0.16, h * 0.46, s * (t * 0.47 + 0.06)), 0.05), "#ffd24a")
            k.paint("g_eyes" if s > 0 else "c_eyes", (0, h * 0.66, s * t * 0.46), (0, 0, s), 0.26, off=0.06); k.paint("gr_star", (0, h * 0.90, s * t * 0.46), (0, 0, s), 0.24, off=0.05)


@thing("drum", "cloth")
def _quickdrum(k, f):
    """The quick change: a curtain on a ring. In as a king, out as a chicken."""
    w, h, d = f["w"], f["h"], f["d"]; r = w * 0.48; n = 10; P = [(r * math.cos(i * 2 * math.pi / n), 0.05, r * math.sin(i * 2 * math.pi / n)) for i in range(n + 1)]
    for i in range(n):
        k.curtain(P[i + 1], P[i], h - 0.15, ("#ff3a2a", "#ffd24a")[i % 2], folds=3.0, deep=0.05)
    drum(k, "#ffc83a", r * 1.06, 0.14, 0, h - 0.12, 0, 16); drum(k, "#7a2a50", r * 0.98, 0.04, 0, h - 0.02, 0, 16)
    for a in (180, 60, 300):
        n_ = (math.sin(math.radians(a)), 0, math.cos(math.radians(a))); face(k, 0, n_[0] * r, h * 0.66, n_[2] * r, 0.62, n_, off=0.12); k.inked(mf.box(0.20, 0.12, 0.40).rotate(y=a).move(n_[0] * (r + 0.05) + 0.16, 0, n_[2] * (r + 0.05)), rgb("#37314a")); k.inked(mf.box(0.20, 0.12, 0.40).rotate(y=a).move(n_[0] * (r + 0.05) - 0.16, 0, n_[2] * (r + 0.05)), rgb("#ff8a2a"))


@thing("bed", "cloth")
def _bed(k, f):
    """The understudy's bed: they know every part and never got one."""
    w, h, d = f["w"], f["h"], f["d"]; k.bx("wood", w, 0.40, d, 0, 0.12, 0, (0.7, 0.8, 1.2)); k.inked(mf.box(w * 0.96, 0.20, d * 0.94).move(0, 0.50, 0), rgb("#fff6e2"), "soft"); k.inked(mf.box(w * 1.0, 0.22, d * 0.62).move(0, 0.52, d * 0.17), rgb("#5a7ae0"), "soft"); ball(k, "#5a7ae0", 0.5, 0, 0.62, d * 0.12, w * 0.62, 0.62, d * 0.62, 9, 5, "soft"); k.inked(mf.box(w * 0.72, 0.18, 0.42).rotate(x=-10).move(0, 0.70, -d * 0.36), rgb("#ffd0e0"), "soft")
    k.bx("wood", w + 0.08, h + 0.35, 0.10, 0, 0, -d * 0.48, (0.7, 0.8, 1.2)); ball(k, "#ffd0b0", 0.20, 0, 0.98, -d * 0.32); k.paint("gr_face:1", (0, 1.02, -d * 0.32 + 0.19), (0, 0.25, 1), 0.26, off=0.04); [k.inked(mf.box(0.15, 0.30, 0.10).move(s * 0.18, 0.66, d * 0.50), rgb("#ffd0b0")) for s in (-1, 1)]


@thing("barrels", "metal")
def _barrels(k, f):
    """Paint: two below, one above that burst."""
    w, h, d = f["w"], f["h"], f["d"]; r = w * 0.24; v = h * 0.5
    for i, (x, y, z, c, e) in enumerate(((-w * 0.25, 0, -d * 0.1, "#ff4a3a", 0), (w * 0.25, 0, d * 0.1, "#4a8aff", 2), (0, v, 0, "#ffd24a", 3))):
        q = min(r * 1.15, d * 0.45); drum(k, c, q, v - 0.04, x, y, z, 12); [drum(k, "#c8d0e0", q * 1.05, 0.06, x, y + u, z, 12) for u in (0.06, v * 0.5, v - 0.12)]; [face(k, e, x, y + v * 0.62, z + s * q, 0.36, (0, 0, s), off=0.05) for s in (-1, 1)]
    k.paint("c_puddle", (w * 0.6, 0.01, d * 0.6), (0, 1, 0), 1.3, 20, (2.6, 1.4, 0.4), up=(0, 0, 1)); k.paint("drips:0", (0, v + 0.52, d * 0.40), (0, 0, 1), 0.7, tint=(1.0, 0.75, 0.15), off=0.09)


@thing("ladder", "wood")
def _ladder(k, f):
    """A painter's trestle with pots."""
    w, h, d = f["w"], f["h"], f["d"]; [k.P(mf.beam((s * w * 0.45, 0, q * d * 0.45), (s * w * 0.40, h, q * d * 0.12), 0.09, 0.07), "#e8a04a") for s in (-1, 1) for q in (-1, 1)]; [k.P(mf.beam((-w * 0.44, y, q * d * (0.45 - 0.30 * y / h)), (w * 0.44, y, q * d * (0.45 - 0.30 * y / h)), 0.08, 0.05), "#e8a04a") for y in (0.32, 0.64, 0.96) for q in (-1, 1)]; k.bx("ply", w, 0.08, d * 0.5, 0, h - 0.08, 0)
    [(drum(k, "#c8d0e0", 0.13, 0.22, (i - 1) * w * 0.28, h, 0, 9), drum(k, HUES[i * 2], 0.115, 0.03, (i - 1) * w * 0.28, h + 0.21, 0, 9)) for i in range(3)]; k.bx("wood", w * 0.7, h * 0.5, d * 0.36, 0, 0, 0, (0.8, 0.9, 1.1))


@thing("easel", "wood")
def _easel(k, f):
    """A backdrop on the table, not dry."""
    w, h, d = f["w"], f["h"], f["d"]; k.bx("wood", w, h * 0.42, d, 0, 0, 0, (0.9, 0.9, 1.0)); [k.card("gr_backdrop", (0, h * 0.71, s * d * 0.14), (0, 0, s), w, h * 0.56, off=0.06) for s in (-1, 1)]; k.bx("ply", w + 0.06, h * 0.58, d * 0.26, 0, h * 0.42, 0)


@thing("sheet", "metal")
def _sheet(k, f):
    """The thunder sheet: tin on chains. Kick it and it answers."""
    w, h, d = f["w"], f["h"], f["d"]; n = 6
    for i in range(n):
        z = (i + 0.5) / n * d - d / 2; k.inked(mf.box(0.05, h - 0.35, d / n + 0.03).rotate(y=12 * (-1) ** i).move(0.05 * (-1) ** i, 0.20, z), rgb(("#d0c8f0", "#b0a0e8")[i % 2]))
    [k.P(rod((0, h - 0.2, s * d * 0.36), (0, 4.45, s * d * 0.36), 0.035), "#ffc83a") for s in (-1, 1)]; k.bx("iron", 0.22, 0.12, d + 0.12, 0, h - 0.22, 0); [face(k, 2, s * 0.10, h * 0.52, 0, 0.95, (s, 0, 0), off=0.07) for s in (-1, 1)]; k.bx("wood", w * 1.2, 0.14, d, 0, 0, 0)


@thing("wind", "wood")
def _wind(k, f):
    """The wind machine: a slatted drum in canvas, with cheeks."""
    w, h, d = f["w"], f["h"], f["d"]; r = h * 0.42; [k.bx("wood", 0.14, h * 0.62, d * 0.8, s * (w / 2 - 0.10), 0, 0) for s in (-1, 1)]; k.inked(mf.cylinder(r, w * 0.80, 14).move(0, -w * 0.40, 0).rotate(z=90).move(0, h * 0.56, 0), rgb("#ffe8b0"), "soft")
    [k.inked(mf.box(w * 0.82, 0.07, 0.14).move(0, r, 0).rotate(x=a).move(0, h * 0.56, 0), rgb("#c8702a")) for a in range(0, 360, 36)]; k.P(rod((w * 0.45, h * 0.56, 0), (w * 0.52, h * 0.56, 0), 0.08), "#37314a"); k.P(rod((w * 0.52, h * 0.56, 0), (w * 0.52, h * 0.84, 0.18), 0.05), "#37314a"); face(k, 3, 0, h * 0.62, r + 0.05, 0.62, off=0.09)


@thing("drumset", "metal")
def _drumset(k, f):
    """The thunder's little brother: kettles on a table."""
    w, h, d = f["w"], f["h"], f["d"]; k.bx("wood", w, 0.46, d, 0, 0, 0, (0.8, 0.6, 1.2))
    for i, (x, z, r) in enumerate(((-0.28, 0, 0.42), (0.24, -0.16, 0.36), (0.30, 0.30, 0.26))):
        turned(k, HUES[(i * 2 + 1) % 7], [(r * 0.6, 0), (r, 0.28), (r, h - 0.52)], x * w, 0.46, z * d, 12); drum(k, "#fff0d0", r * 0.98, 0.05, x * w, h - 0.06, z * d, 12)
    face(k, 0, -0.28 * w, h * 0.70, 0.43, 0.38, off=0.05)


# ---------------------------------------------------------------------------------------------- the top floor
@thing("fallen", "wood")
def _fallen(k, f):
    """A star that fell through the roof and is still furious about it."""
    w, h, d = f["w"], f["h"], f["d"]; a = np.radians(90 + 14 + 36 * np.arange(10)); r = np.where(np.arange(10) % 2, h * 0.30, h * 0.66); y = h * 0.46; t = 0.34
    for s in (-1, 1):
        P = np.concatenate([[(0, y, s * (t + 0.22))], np.stack([r * np.cos(a), np.maximum(y + r * np.sin(a), -0.05), 0 * a + s * t * 0.4], 1)]); I = np.array([(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)]); I = I if s > 0 else I[:, ::-1]; T = P[I]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True); k.inked(mf.Mesh(T.reshape(-1, 3), np.arange(30).reshape(-1, 3), np.repeat(n, 3, 0)), rgb("#ffcf2a")); face(k, 2, 0, y + 0.10, s * (t + 0.26), h * 0.34, (0, 0, s), off=0.02)
    b = np.r_[a, a[:1]]; c = np.r_[r, r[:1]]; [k.P(mf.beam((c[i] * math.cos(b[i]), max(y + c[i] * math.sin(b[i]), -0.05), 0), (c[i + 1] * math.cos(b[i + 1]), max(y + c[i + 1] * math.sin(b[i + 1]), -0.05), 0), t * 0.8, 0.04), "#e8842a") for i in range(10)]
    g = rng(f); [k.inked(mf.box(float(g.uniform(0.3, 0.7)), 0.09, 0.22).rotate(y=float(g.uniform(0, 180)), z=float(g.uniform(-14, 14))).move(float(g.uniform(-0.5, 0.5)) * w, 0.04, float(g.uniform(-0.5, 0.5)) * d), rgb("#a86a3a"), "wood") for _ in range(9)]; k.lamp((0, y, d * 0.5 + 0.8), "#ffd23a", 7.0, 8.0); k.lamp((0, h + 0.7, -0.5), "#ffd23a", 4.0, 7.0)


@thing("sandbags", "cloth")
def _sand(k, f):
    """Sandbags with faces: the counterweights, resting."""
    w, h, d = f["w"], f["h"], f["d"]; lng = d >= w; L = max(w, d); t = min(w, d); n = max(2, int(round(L / 0.62)))
    if h > 1.6:
        for i in range(n):
            u = ((i + 0.5) / n - 0.5) * L; x, z = (0, u) if lng else (u, 0); v = h * (0.92, 0.80)[i % 2]; turned(k, ("#e8b878", "#c8d0a0", "#e89a7a")[i % 3], [(0.10, h - v), (L / n * 0.52, h - v + 0.10), (L / n * 0.55, h - 0.62), (0.12, h - 0.30), (0.17, h - 0.18)], x, 0, z, 10, style="soft"); k.P(rod((x, h - 0.3, z), (x, 4.45, z), 0.03), "#8a5a34"); [face(k, (i + (s > 0)) % 4, x + (s * L / n * 0.52 if lng else 0), h * 0.50, z + (0 if lng else s * L / n * 0.52), 0.40, (s, 0, 0) if lng else (0, 0, s), off=0.05) for s in (-1, 1)]
        k.bx("wood", w * 0.9, 0.24, d, 0, 0, 0, (0.8, 1.1, 1.0))
    else:
        for j in range(3):
            for i in range(n - j % 2):
                u = ((i + 0.5 + 0.5 * (j % 2)) / n - 0.5) * L; ball(k, ("#e8b878", "#c8d0a0", "#e89a7a")[(i + j) % 3], 0.5, 0 if lng else u, h * (j + 0.5) / 3, u if lng else 0, t if lng else L / n * 1.05, h / 3 * 1.2, L / n * 1.05 if lng else t, 8, 5, "soft")
        [face(k, 1, 0 if not lng else s * t * 0.5, h * 0.5, s * t * 0.5 if not lng else 0, 0.40, (0, 0, s) if not lng else (s, 0, 0), off=0.05) for s in (-1, 1)]


@thing("winch", "metal")
def _winch(k, f):
    """The winch that lifts the moon."""
    w, h, d = f["w"], f["h"], f["d"]; r = min(h * 0.42, d * 0.46); [k.bx("moss", 0.14, h * 0.9, d * 0.8, s * (w / 2 - 0.08), 0, 0, (1.0, 1.4, 1.4)) for s in (-1, 1)]; k.inked(mf.cylinder(r * 0.8, w * 0.7, 12).move(0, -w * 0.35, 0).rotate(z=90).move(0, h * 0.52, 0), rgb("#e8a04a")); [k.inked(mf.cylinder(r, 0.10, 14).move(0, -0.05, 0).rotate(z=90).move(s * w * 0.34, h * 0.52, 0), rgb("#ff5a3a")) for s in (-1, 1)]
    [k.inked(mf.cylinder(r * 0.86, 0.07, 12).move(0, -0.035, 0).rotate(z=90).move(-w * 0.26 + 0.14 * i, h * 0.52, 0), rgb("#f0d0a0")) for i in range(int(w * 0.52 / 0.14) + 1)]; k.bx("iron", w, 0.14, d, 0, 0, 0); k.P(rod((0, h * 0.8, 0), (0, 4.45, 0), 0.03), "#8a5a34"); face(k, 1, 0, h * 0.24, d * 0.42, 0.34); [k.paint(c, (s * (w / 2 - 0.01), h * y, z * d), (s, 0, 0), q, a, off=0.04) for s in (-1, 1) for c, y, z, q, a in (("gr_face:2", 0.56, 0, min(0.78, d * 0.62), 10 * s), ("gr_star", 0.24, 0.16, 0.26, -14))]


@thing("saturn", "wood")
def _saturn(k, f):
    """Saturn, half price, wearing its ring as a hat."""
    w, h, d = f["w"], f["h"], f["d"]; r = min(d * 0.52, h * 0.46); y = h * 0.52; ball(k, "#ff9a5a", r, 0, y, 0, 1, 1, 1, 14, 9); [turned(k, c, [(r * 1.18, 0), (r * 1.62, 0.03), (r * 1.62, 0.06), (r * 1.18, 0.09)], 0, y + 0.18, 0, 20, (14, 0, 10), caps=False) for c in ("#8af0e0",)]; k.bx("wood", w * 0.6, 0.30, d * 0.8, 0, 0, 0); [face(k, q, 0, y - 0.18, s * r * 0.97, 0.62, (0, 0, s), off=0.07) for s, q in ((1, 3), (-1, 0))]; k.paint("tag", (r * 0.8, y - 0.55, r * 0.70), (0.4, 0, 1), 0.40, 14, off=0.06)


@thing("globes", "wood")
def _globes(k, f):
    w, h, d = f["w"], f["h"], f["d"]; n = 1 if h < 1.6 else 2; q = h / n
    for i in range(n):
        r = min(w, d, q * 1.05) * 0.46; ball(k, ("#5ad0a0", "#ff6ab0", "#6a8aff")[(i + int(abs(f["x"]))) % 3], r, 0, i * q + q * 0.54, 0, 1, 1, 1, 12, 8); [face(k, (i + int(abs(f["z"]))) % 4, s * r * 0.96 if n > 1 else 0, i * q + q * 0.55, 0 if n > 1 else s * r * 0.96, r * 0.8, (s, 0, 0) if n > 1 else (0, 0, s), off=0.07) for s in (-1, 1)]; turned(k, "#e8a04a", [(r * 0.8, 0), (r * 0.5, 0.14)], 0, i * q, 0, 10)
    k.bx("iron", 0.08, h, 0.08, 0, 0, -min(w, d) * 0.49); k.bx("wood", w, 0.10, d, 0, 0, 0)


@thing("coop", "wood")
def _coop(k, f):
    """The pigeons' block of flats; the one in the penthouse runs the place."""
    w, h, d = f["w"], f["h"], f["d"]; lng = w >= d; W = max(w, d); t = min(w, d); nx, ny = max(2, int(round(W / 0.72))), max(1, int(round((h - 0.1) / 0.72))); g = rng(f)
    with k.here(0, 0, 0 if lng else 90):
        k.inked(mf.box(W, h - 0.10, t * 0.9), rgb("#d86a4a"), "wood"); k.bx("mustard", W + 0.14, 0.12, t + 0.10, 0, h - 0.12, 0)
        for s in (-1, 1):
            for i in range(nx):
                for j in range(ny):
                    k.card("gr_pigeon:%d" % (1 if j == ny - 1 and i == nx // 2 else 0), (W * ((i + 0.5) / nx - 0.5), 0.06 + (h - 0.22) * (j + 0.5) / ny, s * t * 0.45), (0, 0, s), W / nx * 0.86, (h - 0.22) / ny * 0.88, off=0.03)


# =============================================================================================== the moon, drawn round the middle of its deck
def crescent(m, n=26):
    """Outer and inner edge of the crescent as rows of points (x, y), left horn to right horn."""
    h, b, a = m["half"], m["below"], m["above"]; t = np.linspace(-1, 1, n); out = np.stack([h * np.sin(t * math.radians(112)) / math.sin(math.radians(90)), -b + (a + b) * (1 - np.cos(t * math.radians(112))) / (1 - math.cos(math.radians(112)))], 1); q = np.abs(t); x = t * h * 0.80; e = 0.80 * h
    inn = np.stack([np.where(q < 0.86, t / 0.86 * h * 0.79, np.sign(t) * (h * 0.79 + (q - 0.86) / 0.14 * h * 0.12)), np.where(q < 0.86, 0.0, (q - 0.86) / 0.14 * a)], 1); inn[0], inn[-1] = out[0], out[-1]; return out, inn


def moon(k, m):
    """One crescent of plywood, 4.3 m deep: painted faces on both sides, planks on deck, bulbs round the rim, chains up to a trolley."""
    out, inn = crescent(m); n = len(out); t = m["thick"]; u0, v0, u1, v1 = k.cells_["gr_moon"]; h = m["half"]; lo, hi = -m["below"], m["above"]; uv = lambda p, s: np.stack([u0 + (u1 - u0) * (0.5 + s * p[:, 0] / (2 * h) * 0.985), v0 + (v1 - v0) * np.clip((p[:, 1] - lo) / (hi - lo) * 1.62, 0.01, 0.99)], 1)     # noqa: E731
    for s in (-1, 1):
        P = np.concatenate([out, inn]); Q = np.concatenate([P, np.full((len(P), 1), s * t)], 1); I = [q for i in range(n - 1) for q in ((i, i + 1, n + i + 1), (i, n + i + 1, n + i))]; I = np.array(I); T = Q[I]; I = I if np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2].sum() * s > 0 else I[:, ::-1]; k.B("props", mf.Mesh(Q, I, np.tile([0, 0, float(s)], (len(Q), 1)), uv(P, s)), (2.7, 2.6, 2.35))
        rim = np.concatenate([out, inn[::-1]]); rim = np.concatenate([rim, rim[:1]])
        for p, q in zip(rim[:-1], rim[1:]):
            if math.dist(p, q) > 0.02:
                k.inked(mf.beam((p[0], p[1], s * (t - 0.02)), (q[0], q[1], s * (t - 0.02)), 0.13, 0.13), rgb("#8a4a2a"))
    for row, c, sg in ((out, "#d8882a", -1), (inn, "#e8a83a", 1)):           # the hull and the horns' insides: planks across
        for i in range(n - 1):
            p, q = row[i], row[i + 1]; d = q - p; L = float(np.linalg.norm(d))
            if L < 0.02 or (sg > 0 and abs(p[1]) + abs(q[1]) < 0.01):
                continue
            nn = np.array([-d[1], d[0]]) / L * sg; f = 0.8 + 0.25 * (i % 2); m_ = np.eye(4); m_[:3, 0], m_[:3, 1], m_[:3, 2], m_[:3, 3] = (d[0] / L, d[1] / L, 0), (nn[0], nn[1], 0), (0, 0, 1), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0)
            if np.linalg.det(m_[:3, :3]) < 0:
                m_[:3, 2] *= -1
            k.inked(mf.box(L, 0.05, 2 * t).move(0, -0.05, 0).transform(m_), rgb(c) * f, "wood")
    w = h * 0.79; nb = 9
    for i in range(nb):
        x = -w + 2 * w * (i + 0.5) / nb; k.inked(mf.box(2 * w / nb - 0.015, 0.06, 2 * t).move(x, -0.06, 0), rgb(("#ffd86a", "#f0b84a", "#ffca5a")[i % 3]), "wood")
    k.paint("c_puddle", (0.9, 0.0, 0.6), (0, 1, 0), 0.9, 40, up=(0, 0, 1)); k.paint("boots", (-1.0, 0.0, -0.3), (0, 1, 0), 0.8, 100, up=(0, 0, 1)); k.paint("gr_star", (0.2, 0.0, -0.9), (0, 1, 0), 1.0, 20, up=(0, 0, 1))
    for s in (-1, 1):                                                        # what holds it
        for q in (-1, 1):
            k.inked(mf.box(0.24, 0.20, 0.24).move(s * h * 0.90, m["above"] - 0.55, q * (t - 0.35)), rgb("#5f6376"))
        k.paint("gr_face:1", (s * (h * 0.79 - 0.05), 0.85, 0), (-s, 0, 0), 0.75, off=0.06)


def bulbs_of_moon(m):
    out, _ = crescent(m, 23); return [(p[0], p[1], s * (m["thick"] + 0.09)) for p in out[1:-1] for s in (-1, 1)]


def moon_parts(k, m, reach=24.0):
    """The moon as the game draws it (SpeedMoon.cs): one packed mesh per surface, its light painted on, for it moves and the baked light does not."""
    import base64
    keep, beams, lamps, group = k.bins, k.beams, k.lamps, k.group; k.bins, k.beams, k.lamps = {}, [], []; k.on(None)
    with k.here(0, 0, 0, 0.0):
        moon(k, m); h = m["half"]
        for s in (-1, 1):                                                    # four chains to the trolley; above the roof nobody sees them
            for q in (-1, 1):
                k.P(rod((s * h * 0.90, m["above"] - 0.4, q * (m["thick"] - 0.35)), (s * h * 0.90, 19.4, q * (m["thick"] - 0.35)), 0.035), "#6a5a78"); [k.P(mf.box(0.13, 0.16, 0.13).move(s * h * 0.90, y, q * (m["thick"] - 0.35)), "#ffc83a") for y in (3.2, 5.6, 8.0)]
        solid, k.bins = k.bins, {}
        for p in bulbs_of_moon(m):
            k.glow(octa(p, 0.075, 0.075), "#ffe6a0", 1.4)
        lit = k.bins
    k.bins, k.beams, k.lamps, k.group = keep, beams, lamps, group; parts = []
    amb = np.array([0.74, 0.62, 0.86]); suns = [((0, 3.4, 0), "#ffe0a0", 0.75, 7.5), ((0, -1.0, 6.0), "#ffd27a", 0.75, 8.0), ((0, -1.0, -6.0), "#ffd27a", 0.75, 8.0), ((-4.5, -5.0, 1.0), "#ff8a5a", 0.65, 8.0), ((4.5, -5.0, -1.0), "#6a9aff", 0.55, 8.0), ((-6, 5, 5), "#ff9ac0", 0.3, 12.0), ((6, 5, -5), "#8aa8ff", 0.3, 12.0)]
    for name, bins in (("body", solid), ("bulbs", lit)):
        by = {}
        for (mat, _c, _g), ms in bins.items():
            by.setdefault(mat, []).extend(ms)
        for mat, ms in by.items():
            o = 0; I = []
            for q in ms:
                I.append(q.I + o); o += q.nv
            P, N, U, C, I = (np.concatenate([q.P for q in ms]).astype(float), np.concatenate([q.N for q in ms]).astype(float), np.concatenate([q.UV for q in ms]).astype(float), np.concatenate([q.C for q in ms]).astype(float), np.concatenate(I))
            if mat not in k.unlit:
                E = np.tile(amb, (len(P), 1)) * (0.80 + 0.20 * N[:, 1:2])
                for at, c, w, far in suns:
                    d = np.array(at, float) - P; L = np.linalg.norm(d, axis=1, keepdims=True); E += rgb(c) * w * np.maximum(0, (d / np.maximum(L, 1e-6) * N).sum(1, keepdims=True) * 0.75 + 0.25) * np.maximum(0, 1 - L / far) ** 0.8
                C[:, :3] *= E
            key = np.concatenate([np.round(P * 1000), np.round(N * 50), np.round(U * 4000), np.round(C * 128)], 1).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); I = inv.reshape(-1)[I]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; P, N, U, C = P[idx], N[idx], U[idx], C[idx]
            assert len(P) < 65536 and abs(P).max() < reach; lo, hi = U.min(0), np.maximum(U.max(0), U.min(0) + 1e-6); bright = float(max(1.0, C[:, :3].max())); raw = np.zeros((len(P), 18), np.uint8)
            raw[:, 0:6] = np.round(P / reach * 32767).astype("<i2").view(np.uint8).reshape(-1, 6); raw[:, 6:9] = np.round(np.clip(N, -1, 1) * 127).astype(np.int8).view(np.uint8); raw[:, 10:14] = np.round((U - lo) / (hi - lo) * 65535).astype("<u2").view(np.uint8).reshape(-1, 4); raw[:, 14:17] = np.round(np.clip(C[:, :3] / bright, 0, 1) * 255).astype(np.uint8); raw[:, 17] = np.round(np.clip(C[:, 3], 0, 1) * 255).astype(np.uint8)
            parts.append(dict(name=name, material=k.mat[mat].name, data=base64.b64encode(raw.tobytes() + I.astype("<u2").tobytes()).decode(), corners=len(P), triangles=len(I), bright=round(bright, 4), uvLow=[float(v) for v in lo], uvHigh=[float(v) for v in hi]))
    print("  moon: %d triangles, %d corners in %d parts: %s" % (sum(p["triangles"] for p in parts), sum(p["corners"] for p in parts), len(parts), ", ".join("%s %d" % (p["material"], p["triangles"]) for p in parts))); return parts


# =============================================================================================== surfaces
def fascia(px):
    """The edge of a floor: a row of bulbs between two boards (the bulbs are painted; real ones hang in front of them here and there)."""
    b = paint.Tile(2.5, px, (0.93, 0.93, 0.93), 5)
    for y in (0.0, 0.5, 1.0, 1.5, 2.0):
        b.fill(paint.quad(-0.1, y + 0.03, 2.6, y + 0.10, b.R, 0.004), (0.62, 0.62, 0.62), 0.02); b.fill(paint.quad(-0.1, y + 0.40, 2.6, y + 0.47, b.R, 0.004), (0.62, 0.62, 0.62), 0.02)
        for i in range(5):
            b.disc(0.25 + 0.5 * i, y + 0.25, 0.10, (1, 1, 1), 0.026); b.disc(0.22 + 0.5 * i, y + 0.28, 0.03, (1, 1, 1), 0.0)
    return b


def paper(px):
    """Dressing room wallpaper, 1.25 m: broad stripes, on the light ones a star that grins, on the dark ones a moon with a nightcap."""
    b = paint.Tile(1.25, px, g(0.96), 41); s = 1.25 / 4; r = np.random.default_rng(41); f = b.wave(8, 2)
    for i in (1, 3):
        b.fill(paint.quad(i * s, -0.1, (i + 1) * s, 1.35, r, 0.003), g(0.60), 0.012)
        for u in (0.035, s - 0.035):
            b.stroke([(i * s + u, -0.1), (i * s + u, 1.35)], 0.007, g(0.93), 0.1)
    b.dotted(lambda x, y: np.clip(f(x, y) * 1.3 - 0.80, 0, 0.5), g(0.48), 34)
    for x, y in ((0.5 * s, 0.31), (2.5 * s, 0.94)):
        q = [(x + math.sin(a * math.pi / 5) * (0.118 if a % 2 == 0 else 0.055), y + math.cos(a * math.pi / 5) * (0.118 if a % 2 == 0 else 0.055)) for a in range(10)]; b.fill(q, g(0.74), 0.016); [b.disc(x + e, y + 0.020, 0.011, BLACK, 0, ry=0.018) for e in (-0.024, 0.024)]; b.stroke([(x - 0.036, y - 0.012), (x - 0.014, y - 0.034), (x + 0.014, y - 0.034), (x + 0.036, y - 0.012)], 0.012, BLACK, 0.1)
        [b.disc(x, y + e, 0.012, g(0.74), 0.006) for e in (-0.23, 0.23)]
    for x, y in ((1.5 * s, 0.94), (3.5 * s, 0.31)):
        a = np.linspace(0.6, 5.68, 18); b.fill([(x + 0.092 * math.cos(v), y + 0.092 * math.sin(v)) for v in a] + [(x + 0.032 + 0.078 * math.cos(v), y + 0.070 * math.sin(v)) for v in a[::-1][3:-3]], g(0.95), 0.012); b.disc(x - 0.045, y + 0.018, 0.009, BLACK, 0); b.stroke([(x - 0.060, y - 0.034), (x - 0.040, y - 0.046), (x - 0.020, y - 0.040)], 0.009, BLACK, 0.1)
    return b


def rug(px):
    """Harlequin cloth, 2.5 m: tall diamonds, buttons on the crossings, a grin on every sixth."""
    b = paint.Tile(2.5, px, g(0.50), 43); r = np.random.default_rng(43); w, h = 2.5 / 8, 2.5 / 6; f = b.wave(5, 2)
    for i in range(4):
        for j in range(3):
            for o in (0, 1):
                x, y = (2 * i + o + 0.5) * w, (2 * j + o + 0.5) * h; e = r.uniform(-0.008, 0.008, 8); b.fill([(x + e[0], y - h + 0.02 + e[1]), (x + w - 0.015 + e[2], y + e[3]), (x + e[4], y + h - 0.02 + e[5]), (x - w + 0.015 + e[6], y + e[7])], g((0.96, 0.88)[(i + j) % 2]), 0.020)
                if (i + 2 * j + 3 * o) % 6 == 0:
                    [b.disc(x + u, y + 0.07, 0.022, BLACK, 0, ry=0.036) for u in (-0.055, 0.055)]; m = [(x + 0.11 * math.cos(v), y - 0.02 + 0.10 * math.sin(v)) for v in np.linspace(math.pi, 2 * math.pi, 12)]; b.fill(m, BLACK, 0.010); [b.fill(paint.quad(x - 0.078 + 0.040 * q, y - 0.056, x - 0.044 + 0.040 * q, y - 0.026, r, 0.002), g(1.0), 0) for q in range(4)]
    b.dotted(lambda x, y: np.clip(f(x, y) * 1.4 - 0.86, 0, 0.5), g(0.52), 44)
    for i in range(8):
        for j in range(6):
            if (i + j) % 2:
                b.disc((i + 0.5) * w, (j + 0.5) * h, 0.030, g(0.80), 0.012)
    return b


def materials(k):
    import green_room_paint as gp
    k.tri_budget = 141000; k.detail_range = 14.0; k.cover = "00-well-from-stage"
    paint.materials(k, surfaces=["brick", "tin", "concrete", "checker", "planks", "tiles", "fascia", "paper", "rug"], props=gp.PROPS, decals=gp.DECALS, extra={"fascia": (fascia, 2.5, 512), "paper": (paper, 1.25, 512), "rug": (rug, 2.5, 512)})
