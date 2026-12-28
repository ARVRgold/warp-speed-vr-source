"""build_floor7_dress3 - DEAD ON TOUR: the rooms 08 to 11: the drive, the gate, the stadium, the ear."""
import math

import numpy as np

import pitkit as pk
from pitkit import mf, octa, rgb, unit
import build_floor7_sky as sky
import build_floor7_things as t7
from build_floor7_night import dirs
from build_floor7_sky import C10_, ROAD8, painted, round_
from build_floor7_things import GLOW, GRAB, coffin, crowd, flat3, pumpkin, tube_
from build_floor7_dress2 import arc, bones, sheet, wig

rod = lambda a, b, r, n=None: pk.rod(a, b, r) if n is None else tube_([a, b], r, r, n)                    # noqa: E731
TAU = 2 * math.pi; UP = np.array([0, 1.0, 0]); V8 = (-62.0, 260.0)


def grid(k, X, Z, f, tint, energy=1.0):
    """Land painted from far away: heights f(x, z), one color to a field (tint(i, j))."""
    n = len(Z); G = np.array([(x, f(x, z), z) for x in X for z in Z]); P, C, c = [], [], 0
    for i in range(len(X) - 1):
        for j in range(n - 1):
            a, b, d, e = G[i * n + j], G[i * n + j + 1], G[(i + 1) * n + j + 1], G[(i + 1) * n + j]; P += [a, b, d, a, d, e]; C += [rgb(tint(i, j))] * 6
    k.far(mf.Mesh(np.array(P), np.arange(len(P)).reshape(-1, 3), np.tile(UP, (len(P), 1)), np.zeros((len(P), 2))), "#ffffff", energy, np.array(C))


def neon2(k, kind, x, y, z, s, color, yaw=180):
    from build_floor7_dress import neon_shape
    with k.here(x, z, yaw, y):
        neon_shape(k, kind, 0, 0, s, color, power=0)


# =============================================================================================== 08
def cabin(k):
    """The tour van from inside. Origin = mark `van`: middle of the cabin floor."""
    x, z = V8; OR, PU, CR, TL = "#ff7a3a", "#6a3a9a", "#ffe8c0", "#2a9a94"
    with k.here(x, z, 0, 0):
        Q = lambda a, c, n: k.T("cloth" if False else "tin", flat3(a, n), c)                                                             # noqa: E731
        for e in (-1, 1):
            X = e * 1.36; door = e > 0
            for a, b in (((-3.16, 1.16),) if not door else ((-3.16, -1.95), (-0.25, 1.16))):
                k.T("tin", mf.box(0.08, 1.02, b - a).move(X, 0, (a + b) / 2), OR); k.T("velvet", mf.box(0.05, 0.62, (b - a) * 0.86, 0.02).move(X - e * 0.05, 0.22, (a + b) / 2), PU); k.T("wood", mf.box(0.16, 0.06, b - a).move(X - e * 0.02, 1.02, (a + b) / 2), "#d89a5a")
            for q in (-3.10, -1.95, -0.25) + ((-1.10,) if not door else ()):
                k.T("tin", mf.box(0.10, 1.02, 0.10).move(X, 1.02, q), OR)
            k.T("tin", mf.box(0.12, 0.20, 4.32).move(X, 1.96, -1.0), OR); k.T("tin", mf.beam((X, 1.02, 1.62), (X, 2.10, 1.10), 0.10, 0.10), OR); k.T("tin", mf.box(0.08, 0.80, 0.66).move(X, 0.22, 1.44), OR)
            k.T("tin", mf.box(0.34, 0.30, 0.13, 0.04).move(e * 1.62, 1.12, 1.35), CR); k.glow(flat3([(e * 1.62 + a, 1.12 + b, 1.27) for a, b in ((-0.135, 0.04), (0.135, 0.04), (0.135, 0.26), (-0.135, 0.26))], (0, 0, -1)), "#6a5ad0", 0.9)
            k.glow(flat3([(e * 1.62 + a, 1.12 + b, 1.266) for a, b in ((-0.135, 0.04), (0.135, 0.04), (0.03, 0.15), (-0.03, 0.15))], (0, 0, -1)), "#3a2f88", 0.9); [k.glow(octa((e * 1.62 + a, 1.265, 1.262), 0.016), "#fff0a0", 1.3) for a in (-0.03, 0.03)]       # somebody drives behind them     # wing mirrors
        # roof: buttons on velvet
        k.T("velvet", flat3([(-1.36, 2.12, -3.16), (1.36, 2.12, -3.16), (1.36, 2.12, 1.12), (-1.36, 2.12, 1.12)], (0, -1, 0)), "#7a3a8a"); [k.T("brass", octa((-1.0 + 0.5 * i, 2.11, -2.8 + 0.62 * j), 0.028), "#ffd890") for i in range(5) for j in range(7)]; k.T("tin", mf.box(2.76, 0.10, 0.14).move(0, 2.06, 1.12), OR)
        # dash
        k.T("leather", mf.box(2.66, 0.34, 0.72, 0.06).move(0, 0.66, 1.36), "#5a2a7a"); k.T("wood", mf.box(2.62, 0.22, 0.05).move(0, 0.70, 0.985), "#c8803a"); k.T("tin", mf.box(2.66, 0.70, 0.10).move(0, 0, 1.12), PU); k.T("leather", mf.box(2.66, 0.07, 0.85, 0.03).move(0, 0.98, 1.36), "#8a4ab0")
        for a, r, c in ((-0.72, 0.085, "#ffb84a"), (-0.50, 0.105, "#fff0b0"), (-0.28, 0.085, "#7affc8")):
            k.glow(mf.cylinder(r, 0.02, 12).rotate(x=-90).move(a, 0.82, 0.955), c, 1.0); k.T("black", rod((a, 0.82, 0.93), (a + 0.06, 0.87, 0.93), 0.008)); k.T("brass", mf.torus(r + 0.01, 0.014, 12, 4).rotate(x=90).move(a, 0.82, 0.95), "#ffd890")
        k.T("steel", rod((-0.5, 0.98, 1.05), (-0.5, 1.08, 0.70), 0.045)); k.T("black", mf.box(0.64, 0.17, 0.05, 0.01).move(0.42, 0.72, 0.96)); [k.glow(mf.box(0.06, 0.06 + 0.04 * (i % 3), 0.01).move(0.18 + 0.09 * i, 0.75, 0.93), ("#7dff8a", "#ffd21e", "#ff5fa8")[i % 3], 1.1) for i in range(6)]          # the radio still knows the hour
        with k.here(0.06, 1.42, 180, 1.05):                                  # who nods on the dash
            k.T("wood", mf.cylinder(0.11, 0.04, 10), "#c8803a"); k.T("white", rod((0, 0.03, 0), (0, 0.17, 0), 0.02)); [k.T("white", mf.torus(0.045 - 0.008 * i, 0.010, 8, 4).move(0, 0.10 + 0.035 * i, 0)) for i in range(2)]; k.T("white", mf.sphere(0.075, 8, 6).move(0, 0.24, 0)); [k.B("dark", octa((e * 0.030, 0.25, 0.066), 0.020)) for e in (-1, 1)]; k.T("black", tube_(arc((0, 0.24, 0), 0.085, 175, 5, 6), 0.012, 0.012, 4), "#ff5fa8")
        pumpkin(k, 1.02, 1.44, 190, 0.15, 1.05)
        k.cable((0.0, 2.06, 1.08), (0.0, 1.86, 1.05), 0, 0.008); [k.cable((0.0, 1.88, 1.05), (e * 0.05, 1.66 - 0.05 * e, 1.03), 0, 0.006) for e in (-1, 1)]; [(k.T("white", mf.sphere(0.052, 8, 5).move(e * 0.05, 1.60 - 0.05 * e, 1.03), c), [k.B("dark", octa((e * 0.05 + q * 0.02, 1.61 - 0.05 * e, 0.985), 0.013)) for q in (-1, 1)]) for e, c in ((-1, "#ff9ac8"), (1, "#8affdc"))]        # two fuzzy skulls
        # nose: hood, lamps
        k.T("tin", flat3([(-1.22, 1.00, 1.72), (1.22, 1.00, 1.72), (1.12, 0.86, 2.95), (-1.12, 0.86, 2.95)], (0, 1, 0.1)), OR); k.T("tin", mf.box(0.16, 0.05, 1.2).rotate(x=6.5).move(0, 0.945, 2.33), CR); k.T("tin", mf.box(2.3, 1.0, 0.10).move(0, -0.15, 2.98), OR); [k.T("tin", flat3([(e * 1.22, 1.0, 1.72), (e * 1.12, 0.86, 2.95), (e * 1.12, 0.0, 2.95), (e * 1.22, 0.0, 1.72)], (e, 0, 0)), OR) for e in (-1, 1)]; k.T("brass", mf.lathe([(0.07, 0), (0.03, 0.05), (0.09, 0.14), (0.0, 0.24)], 8).move(0, 0.86, 2.86), GRAB)
        [(k.T("steel", mf.cylinder(0.17, 0.12, 12).rotate(x=90).move(e * 0.78, 0.94, 2.86)), k.light_beam((e * 0.78, 0.94, 3.0), (e * 1.9, -0.2, 15.0), 0.18, 2.3, "#fff0c0", 0.20)) for e in (-1, 1)]
        # seats, the bar in the open door with its cushion, boxes at the back
        for a, c in ((-0.52, 0), (0.62, 0)):
            k.T("velvet", mf.box(0.52, 0.10, 0.46, 0.04).move(a, 0.40, -0.52), "#e0407a"); k.T("steel", mf.cylinder(0.05, 0.40, 7).move(a, 0, -0.52)); k.T("velvet", mf.box(0.50, 0.42, 0.10, 0.04).move(a, 0.55, -0.80), "#e0407a")
        k.T("steel", rod((1.34, 0.86, -1.92), (1.34, 0.86, -0.28), 0.045), GRAB); k.T("velvet", mf.box(0.16, 0.13, 0.62, 0.04).move(1.34, 0.87, -1.10), "#ffa04a"); k.T("steel", rod((1.34, 0.45, -1.92), (1.34, 0.45, -0.28), 0.03)); k.T("tin", mf.box(0.34, 0.06, 1.6).move(1.55, -0.18, -1.10), "#ffd86a"); k.neon([(1.31, 0.12, -1.86), (1.31, 1.94, -1.86)], "#5affd8", 1.6, 4, (-1, 0, 0)); k.neon([(1.31, 0.12, -0.34), (1.31, 1.94, -0.34)], "#5affd8", 0, 4, (-1, 0, 0))
        for w, h, d, cell, a, y, b, r in ((0.80, 0.52, 0.50, "tourcase:0", -0.90, 0, -2.72, 3), (0.72, 0.42, 0.46, "grille", -0.88, 0.52, -2.74, -4), (0.86, 0.60, 0.50, "grille", 0.02, 0, -2.80, 0), (0.60, 0.34, 0.42, "radio", 0.05, 0.60, -2.82, 6), (0.84, 0.56, 0.52, "tourcase:1", 0.90, 0, -2.70, -3), (0.70, 0.38, 0.44, "suitcase:0", 0.90, 0.56, -2.74, 5)):
            k.boxed(w, h, d, cell, a, y, b, ry=r)
        k.T("tin", mf.box(2.76, 1.02, 0.08).move(0, 0, -3.16), OR); [k.T("tin", mf.box(0.34, 1.05, 0.08).move(e * 1.20, 1.02, -3.16), OR) for e in (-1, 1)]; k.T("tin", mf.box(2.76, 0.24, 0.10).move(0, 1.90, -3.16), OR); k.T("wood", mf.box(2.2, 0.06, 0.14).move(0, 1.02, -3.12), "#d89a5a")
        k.poster("poster:3", (-1.30, 1.55, -2.55), (1, 0, 0), 0.46, 0.62, -3, None) if False else None; k.bulbs((-1.28, 2.02, -3.0), (-1.28, 2.02, 0.9), 9, "#ffcf7a", 0.12, 0.5, 3); k.bulbs((1.28, 2.02, -3.0), (1.28, 2.02, 0.9), 9, "#ff9ac8", 0.12, 0.5, 3); k.lamp((0, 1.9, -1.6), "#ffc080", 5.5, 5); k.lamp((0, 1.5, 0.4), "#ffb070", 2.2, 3); k.lamp((0, 0.5, 4.6), "#fff0c0", 9, 7); k.lamp((0, 1.4, 4.0), "#ff9ac8", 5, 6)


def house8(k, x, z, yaw, w, h, d, c, roof, lit="#ffc85a", s=0):
    with k.here(x, z, yaw, ROAD8 + (0.0 if abs(x - V8[0]) < 20 else 0.6)):
        k.far(mf.box(w, h + 1, d).move(0, -1, 0), c); k.far(flat3([(-w / 2 - 0.5, h, d / 2 + 0.5), (w / 2 + 0.5, h, d / 2 + 0.5), (w * 0.24, h * 1.75, 0), (-w * 0.28, h * 1.8, 0)], (0, 0.6, 1)), roof); k.far(flat3([(-w / 2 - 0.5, h, -d / 2 - 0.5), (w / 2 + 0.5, h, -d / 2 - 0.5), (w * 0.24, h * 1.75, 0), (-w * 0.28, h * 1.8, 0)], (0, 0.6, -1)), roof)
        for e in (-1, 1):
            k.far(flat3([(e * (w / 2 + 0.5), h, d / 2 + 0.5), (e * (w / 2 + 0.5), h, -d / 2 - 0.5), (w * 0.24 if e > 0 else -w * 0.28, h * 1.77, 0)], (e, 0.4, 0)), roof)
        k.far(mf.box(0.9, h * 0.6, 0.9).move(w * 0.12, h * 1.5, -0.3), "#8a4a7a"); n = max(2, int(w / 2.4))
        for i in range(n):
            for j in range(max(1, int(h / 3.2))):
                if (i * 3 + j + s) % 4:
                    k.card("win:%d" % ((i + 2 * j + s) % 8), (-w / 2 + w * (i + 0.5) / n, 1.9 + 3.0 * j, d / 2), (0, 0, 1), 1.25, 1.8, off=0.06)
        k.far(flat3([(-0.6, 0, d / 2 + 0.05), (0.6, 0, d / 2 + 0.05), (0.6, 2.2, d / 2 + 0.05), (-0.6, 2.2, d / 2 + 0.05)], (0, 0, 1)), "#5a2a4a")


def strip(k, q, z0):
    """60 m of road and valley; every end fits every beginning."""
    x0 = V8[0]; k.into(q); s = int(q[1]); g = np.random.default_rng(80 + s); H = lambda x, z: ROAD8 - 0.05 + np.clip((abs(x) - 9) / 6, 0, 1) * (0.35 + 0.0016 * (abs(x) - 9) ** 2 + min(1.6, 0.03 * abs(x)) * 0.5 * math.sin(TAU * z / 60 + x * 0.08) + 0.3 * math.sin(2 * TAU * z / 60 + x * 0.3))                     # noqa: E731
    P8 = ("#4a8a7a", "#6a5aa8", "#5a9a6a", "#7a4a9a", "#3f7a8a", "#8a6a9a", "#5a7ab0"); Z = np.linspace(0, 60, 9)
    for e in (-1, 1):
        X = np.array([7.3, 10, 14, 20, 28, 38, 52, 70, 92]) * e; X = X if e > 0 else X[::-1]; g2 = np.random.default_rng(s * 2 + (e > 0)); T = g2.integers(0, 7, (9, 5)); grid(k, X + x0, Z + z0, lambda x, z: H(x - x0, z - z0), lambda i, j: "#5a6a98" if (i == (0 if e > 0 else 7)) else P8[T[i, j // 2]], 1.0)                                    # noqa: B023
    grid(k, x0 + np.array([-7.3, -4.9, 0, 4.9, 7.3]), z0 + np.linspace(0, 60, 7), lambda x, z: ROAD8, lambda i, j: ("#5a4e96" if i in (0, 3) else "#483f82"))
    for e in (-1, 1):
        k.glow(mf.plane(0.16, 60).move(x0 + e * 4.75, ROAD8 + 0.025, z0 + 30), "#e8d8c0", 0.75); [k.glow(mf.plane(0.14, 2.8).move(x0 + e * 1.55, ROAD8 + 0.025, z0 + 1.6 + 6 * i), "#fff0c8", 0.9) for i in range(10)]
    for i in range(2):                                                       # poles left, lanterns right
        z = z0 + 15 + 30 * i; X = x0 - 9.6; k.far(mf.box(0.24, 6.6, 0.24).move(X, ROAD8 - 0.3, z), "#8a5a7a"); k.far(mf.box(2.0, 0.18, 0.18).move(X, 5.4, z), "#8a5a7a"); [k.far(rod((X + e * 0.8, 5.55 - 0.9 * 4 * t * (1 - t), z - 30 + 30 * t), (X + e * 0.8, 5.55 - 0.9 * 4 * (t + 0.2) * (0.8 - t), z - 24 + 30 * t), 0.03), "#6a5a9a") for e in (-1, 1) for t in (0.0, 0.2, 0.4, 0.6, 0.8)]
        X = x0 + 9.4; z = z0 + 30 * i + 2; k.far(tube_([(X, ROAD8, z), (X + 0.1, 3.4, z), (X - 0.6, 4.3, z), (X - 1.4, 4.0, z)], 0.10, 0.06, 5), "#7a6ac0"); k.glow(mf.lathe([(0.10, -0.2), (0.28, 0.16), (0.05, 0.34)], 6, smooth=False).move(X - 1.4, 3.62, z), "#ffc05a", 1.25); k.halo((X - 1.4, 3.75, z), 1.5, "#ffa84a", 0.42); k.light_beam((X - 1.4, 3.6, z), (X - 1.6, ROAD8 + 0.05, z), 0.3, 2.0, "#ffb85a", 0.16)
    tomb = lambda x, z, h, c="#b8b0e0": k.far(mf.extrude_xy(pk.shape("arch", h * 0.75, h, n=4), 0.25).rotate(y=180 + float(g.uniform(-20, 20)), z=float(g.uniform(-9, 9))).move(x0 + x, H(x, z) - 0.1, z0 + z), c)       # noqa: E731
    def bare(x, z, h):
        y = H(x, z); b = np.array([x0 + x, y - 0.2, z0 + z]); m = b + [g.uniform(-0.5, 0.5), h * 0.55, 0]; k.far(tube_([b, b + [0.2, h * 0.28, 0], m], h * 0.06, h * 0.03), "#5a3f8a")
        for a in np.arange(5) * 1.26 + s:
            v = m + np.array([math.cos(a) * h * 0.24, h * 0.18, math.sin(a) * h * 0.24]); k.far(tube_([m - [0, h * 0.08, 0], v, v + [math.cos(a + 0.6) * h * 0.14, h * 0.18, math.sin(a + 0.6) * h * 0.14]], h * 0.025, h * 0.006, 4), "#5a3f8a")
    if s == 1:                                                               # a farm that grows what one expects
        house8(k, x0 - 25, z0 + 22, 90, 9, 6.2, 7, "#b8607a", "#4a3f9a", s=1); bare(15.5, 12, 8); bare(-14.5, 48, 7)
        for i in range(5):
            for j in range(6):
                x, z = 13 + 2.6 * i + g.uniform(-0.4, 0.4), 24 + 5.2 * j + g.uniform(-0.6, 0.6); r = g.uniform(0.35, 0.7); y = H(x, z); k.far(mf.sphere(r, 7, 4).scale(1, 0.75, 1).move(x0 + x, y + r * 0.5, z0 + z), "#ff9a3a", 1.25); (i + j) % 3 or (k.glow(octa((x0 + x - r * 0.75, y + r * 0.62, z0 + z - r * 0.55), r * 0.32), "#ffe06a", 1.2), k.halo((x0 + x - r, y + r * 0.7, z0 + z - r), r * 2, "#ffa83a", 0.25))
        X, z = x0 - 13.4, z0 + 36; y = H(-13.4, 36); k.far(mf.box(0.16, 3.0, 0.16).move(X, y - 0.3, z), "#a8704a"); k.far(mf.box(0.14, 0.14, 2.6).move(X, y + 1.9, z), "#a8704a"); k.far(mf.cone(0.65, 1.5, 7).move(X, y + 0.75, z), "#e0508a"); k.far(mf.sphere(0.42, 8, 6).move(X, y + 2.6, z), "#ffb04a", 1.2); k.far(mf.cone(0.55, 0.7, 7).move(X, y + 2.9, z), "#5a3fa0"); [k.glow(octa((X + 0.36, y + 2.66, z + e * 0.15), 0.07), "#fff6b0", 1.2) for e in (-1, 1)]
    elif s == 2:                                                             # who walks to the stadium, too
        crowd(k, (x0 - 11.0, z0 + 10), (x0 - 11.6, z0 + 26), H(-11.2, 18), 1.8, 0, 0.1); crowd(k, (x0 + 11.4, z0 + 50), (x0 + 10.8, z0 + 34), H(11, 42), 1.8, 0, 0.6); [tomb(sg * g.uniform(14, 34), g.uniform(3, 57), g.uniform(1.0, 2.0)) for i in range(30) for sg in ((-1) ** i,)]; bare(-17, 38, 9); bare(18, 20, 10); bare(26, 52, 9)
        k.far(mf.box(0.3, 1.6, 22).move(x0 + 12.6, ROAD8, z0 + 18), "#4a4488") if False else [k.far(mf.box(0.08, 1.5, 0.08).move(x0 + 12.8, H(12.8, 6 + i) - 0.1, z0 + 6 + i), "#6a62b0") for i in range(0, 24, 1)]; k.far(mf.box(0.08, 0.08, 23).move(x0 + 12.8, H(12.8, 16) + 1.0, z0 + 17.5), "#6a62b0")
    elif s == 3:                                                             # a gas station for hearses
        X, z = x0 + 17.5, z0 + 30; y = H(17.5, 30); k.far(mf.box(11, 0.5, 13).move(X, 4.6, z), "#ff8ab8"); k.glow(mf.box(11.1, 0.16, 13.1).move(X, 4.72, z), "#5affd8", 0.95); k.glow(mf.box(8, 0.05, 10).move(X, 4.54, z), "#fff2d0", 1.0); [k.far(mf.box(0.4, 5, 0.4).move(X + a, y - 0.6, z + b), "#fff0e0") for a in (-4.6, 4.6) for b in (-5.4, 5.4)]; [(k.far(mf.box(0.8, 1.9, 1.0).move(X - 2.4, y, z + b), "#e0405a"), k.glow(mf.box(0.05, 0.5, 0.7).move(X - 2.83, y + 1.2, z + b), "#fff0b0", 1.1), k.far(mf.sphere(0.4, 8, 5).move(X - 2.4, y + 2.2, z + b), "#fff6e0", 1.3)) for b in (-2.5, 2.5)]; k.light_beam((X, 4.5, z), (X, y + 0.05, z), 4.6, 5.6, "#ffe8b0", 0.14)
        house8(k, X + 11, z + 1, 270, 10, 4.2, 6, "#6a8ac0", "#5a3a8a", s=3); k.far(mf.box(0.3, 9, 0.3).move(x0 + 11.6, ROAD8 - 0.2, z0 + 17), "#8a7ac0"); neon2(k, "bone", x0 + 11.6, 8.2, z0 + 16.8, 2.0, "#ff5fa8"); bare(-16, 14, 9); bare(-27, 44, 11); [tomb(-g.uniform(13, 30), g.uniform(3, 57), g.uniform(0.9, 1.6)) for _ in range(10)]
        with k.here(x0 - 12.8, z0 + 34, 160, H(-12.8, 34)):                  # a billboard: his face, what else
            [k.far(mf.box(0.22, 3.2, 0.22).move(e * 2.6, -0.4, -0.1), "#8a5a7a") for e in (-1, 1)]; k.far(mf.box(7.2, 3.6, 0.2).move(0, 2.4, -0.1), "#5a2a6a"); k.glow(flat3([(-3.4, 2.6, 0.02), (3.4, 2.6, 0.02), (3.4, 5.8, 0.02), (-3.4, 5.8, 0.02)], (0, 0, 1)), "#e8508a", 0.8); k.glow(tube_([(-2.8 + 0.62 * i, 4.0 + 0.7 * math.sin(i * 1.25), 0.2) for i in range(8)], 0.42, 0.42, 6), "#ffb0b8", 0.95); k.glow(mf.sphere(0.72, 9, 6).move(1.9, 4.45, 0.3), "#ffb0b8", 1.0); [k.glow(mf.cylinder(0.12, 0.05, 8).rotate(x=90).move(1.9 + e * 0.26, 4.6, 1.0), "#2a1238") for e in (-1, 1)]; k.glow(tube_(arc((1.9, 4.5, 0.3), 0.92, 170, 10, 7), 0.12, 0.12, 5), "#ffd21e", 1.0)
            [k.halo((e * 2.2, 6.3, 0.5), 0.9, "#fff0b0", 0.4) for e in (-1, 1)]
    else:                                                                    # under the ribs of something that was here first
        for i in range(4):
            z = z0 + 18 + 7.0 * i; r = (9.6, 10.6, 10.6, 9.8)[i]; h = (18.0, 19.4, 19.5, 18.2)[i]
            for e in (-1, 1):
                k.far(tube_([(x0 + e * r * math.cos(a) * (1 + 0.10 * math.sin(2 * a)), ROAD8 - 0.8 + h * math.sin(a), z) for a in np.linspace(0, math.pi * 0.49, 8)], 0.60, 0.30, 6), "#fff0d8", 1.15)
            k.far(octa((x0, ROAD8 - 0.8 + h, z), 0.9, 0.7), "#fff0d8", 1.15); k.glow(octa((x0, ROAD8 - 2.2 + h, z), 0.24), "#ffd070", 1.3); k.halo((x0, ROAD8 - 2.2 + h, z), 1.4, "#ffb050", 0.4)
        k.far(tube_([(x0, 18.0, z0 + 14), (x0, 19.4, z0 + 25), (x0, 19.4, z0 + 32), (x0, 17.6, z0 + 43)], 0.5, 0.4, 6), "#fff0d8", 1.15); house8(k, x0 + 26, z0 + 14, 280, 8, 7.0, 7, "#8a6ac0", "#3f4a9a", s=5); house8(k, x0 - 22, z0 + 50, 80, 7, 5.0, 6, "#5a9a90", "#5a3a8a", s=6); bare(-15, 10, 8); bare(16, 52, 8); [tomb(sg * g.uniform(12, 24), g.uniform(3, 57), g.uniform(0.9, 1.6)) for i in range(12) for sg in ((-1) ** i,)]
    [k.fog(x0 + sg * 16, z0 + z, 5, 11, H(sg * 16, z) + 0.5, "#c8a8ff", 0.26, 10, i + 7 * s) for i, (sg, z) in enumerate(((-1, 16), (1, 40)))]


def d08(k):
    k.into("08"); cabin(k); x, z = V8; e = np.array([x, 1.2, z]); t7.hill(k, V8, 172, (9, 20), "#4a3490", seed=4, n=56, y=-3); t7.hill(k, V8, 152, (4, 12), "#3a2c80", seed=9, n=56, y=-3); t7.card_at(k, "moon", e, 335, 13.5, 176, 26, 26); k.glow(round_(e + 178 * np.array(sky.dirs(335, 13.5)), e, 20), "#6a4ab0"); t7.stars(k, (x, 0, z), 180, 90, 12, 8, (335, 13.5, 9)); [t7.cloud(k, e, a, b, 170, w, "#5a3a9a", "#c060b8", i) for i, (a, b, w) in enumerate(((15, 11, 70), (352, 17, 60), (50, 13, 80), (300, 12, 70), (90, 15, 80), (180, 14, 90)))]
    for dz, hi, c in ((112, 17, "#c050a8"), (-58, 9, "#5a3aa0")):            # mist hides where the world begins and ends
        X = np.linspace(-105, 105, 8); [sheet(k, [(x + a, -1.5, z + dz), (x + b, -1.5, z + dz), (x + b, hi * 0.28, z + dz), (x + a, hi * 0.28, z + dz)], c, [0.96] * 4) for a, b in zip(X[:-1], X[1:])]; [sheet(k, [(x + a, hi * 0.28, z + dz), (x + b, hi * 0.28, z + dz), (x + b, hi, z + dz), (x + a, hi, z + dz)], c, [0.96, 0.96, 0, 0]) for a, b in zip(X[:-1], X[1:])]
    [k.light_beam((x + a, 6, z + 168), (x + b, 92, z + 150), 2.0, 13.0, c, 0.20) for a, b, c in ((-22, -70, "#ff9ad8"), (22, 60, "#8ad8ff"), (0, -8, "#fff0b0"))]
    for i in range(4):
        strip(k, "w%d" % (i + 1), 200.0 + 60 * i)
    k.into("wz"); g = np.random.default_rng(3); W, H, n = 42.0, 25.0, 14; c = lambda u: (x + W * math.sin(u), z + 178 + 9.5 * (1 - math.cos(u)))              # noqa: E731
    for i in range(n):                                                       # the stadium, seen from the road
        a, b = (-1.5 + 3.0 * i / n), (-1.5 + 3.0 * (i + 1) / n); (x0, z0), (x1, z1) = c(a), c(b); nn = unit(np.array([z1 - z0, 0, -(x1 - x0)])); nn = nn if nn[2] < 0 else -nn; q = lambda y0, y1, o=0.0: [np.array(p) + nn * o for p in ((x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0))]                       # noqa: E731,B023
        k.far(flat3(q(-1.5, H), nn), "#6a50b0" if i % 2 else "#5a46a4"); k.far(flat3(q(H - 2.2, H + 0.6, 0.6), nn), "#d04a80"); k.far(flat3(q(8.6, 9.6, 0.4), nn), "#d04a80"); m = lambda u, y: np.array([x0 + (x1 - x0) * u, y, z0 + (z1 - z0) * u]) + nn * 0.5                                                                        # noqa: E731,B023
        if i not in (6, 7):
            for y0, y1 in ((1.4, 7.0), (12.0, 20.5)):
                k.glow(flat3([m(0.22, y0), m(0.78, y0), m(0.78, y1 - 1.4), m(0.65, y1 - 0.3), m(0.5, y1), m(0.35, y1 - 0.3), m(0.22, y1 - 1.4)], nn), ("#ffb85a", "#ff8a6a", "#ffd07a")[(i + int(y0)) % 3], 0.85)
        crowd(k, (x0, z0), (x1, z1), H + 0.5, 3.0, 0, 0.13 * i)
    k.glow(flat3([(x - 3.4, -1, z + 177), (x + 3.4, -1, z + 177), (x + 3.4, 5.5, z + 177), (x + 1.8, 7.6, z + 177), (x - 1.8, 7.6, z + 177), (x - 3.4, 5.5, z + 177)], (0, 0, -1)), "#fff0a8", 1.1); k.halo((x, 4, z + 175), 13, "#ffb870", 0.5); k.halo((x, 26, z + 176), 34, "#ff9ad0", 0.22)
    for a in (-34, -17, 17, 34):
        X, Z = x + a, z + 181; [k.far(rod((X + q, 18, Z), (X + q * 0.5, 40, Z), 0.35, 5), "#8a7ad0") for q in (-1.2, 1.2)]; [k.far(rod((X - 1.1, 20 + 4 * j, Z), (X + 1.1, 23 + 4 * j, Z), 0.2, 4), "#8a7ad0") for j in range(5)]; k.far(mf.box(8, 5, 0.8).move(X, 40, Z), "#7a6ac0"); [k.glow(mf.cylinder(0.72, 0.1, 8).rotate(x=90).move(X - 2.7 + 1.8 * i, 41.4 + 2.0 * j, Z - 0.6), "#fff6d0", 1.3) for i in range(4) for j in range(2)]; k.halo((X, 42.5, Z - 1), 9, "#fff0c0", 0.45)


# =============================================================================================== 09
def stall(k, x, z, yaw, w, cols, h=2.5, y=1.12, d=1.0, back=None):
    """Something is sold here: a counter one can duck behind."""
    with k.here(x, z, yaw, 0):
        k.T("wood", mf.box(w, y - 0.08, d).move(0, 0, 0), cols[0]); k.T("wood", mf.box(w + 0.14, 0.10, d + 0.14, 0.03).move(0, y - 0.08, 0), "#ffe0b0"); [k.T("wood", mf.box(0.10, h - y, 0.10).move(e * (w / 2 - 0.08), y, -d / 2 + 0.08), "#ffe0b0") for e in (-1, 1)]; n = max(4, int(w / 0.4))
        for i in range(n):
            a, b = -w / 2 - 0.15 + (w + 0.3) * i / n, -w / 2 - 0.15 + (w + 0.3) * (i + 1) / n; k.P(flat3([(a, h, -d / 2), (b, h, -d / 2), (b, h - 0.42, d / 2 + 0.25), (a, h - 0.42, d / 2 + 0.25)], (0, 1, 0.35)), cols[i % 2]); k.P(flat3([(a, h - 0.02, -d / 2), (b, h - 0.02, -d / 2), (b, h - 0.44, d / 2 + 0.25), (a, h - 0.44, d / 2 + 0.25)], (0, -1, -0.35)), rgb(cols[i % 2]) * 0.55); k.P(flat3([(a, h - 0.42, d / 2 + 0.25), (b, h - 0.42, d / 2 + 0.25), ((a + b) / 2, h - 0.66, d / 2 + 0.25)], (0, 0, 1)), cols[i % 2])
        k.block((0, y / 2, 0), (w + 0.1, y, d + 0.1), "wood stall"); k.lamp((0, h - 0.5, 0.7), "#ffc070", 7, 5); [k.glow(octa((-w / 2 + 0.2 + (w - 0.4) * i / 4, h - 0.52, d / 2 + 0.1), 0.05), "#fff0b0", 1.3) for i in range(5)]


def rope(k, x, zs, c="#e0305a"):
    for z in zs:
        k.T("brass", mf.lathe([(0.20, 0), (0.18, 0.05), (0.035, 0.10), (0.035, 0.92), (0.075, 0.96), (0.0, 1.06)], 8).move(x, 0, z), "#ffd890")
    [k.cable((x, 0.92, a), (x, 0.92, b), 0.26, 0.038, c, 6) for a, b in zip(zs[:-1], zs[1:])]


def organ(k, w=5.0, h=4.4, d=1.3, pipes=13, gold="#ffcf5a", col="#c0305a"):
    """A fairground organ: it smiles, it has a drum, two gentlemen who conduct."""
    k.mass(-w / 2, 0, -d / 2, w / 2, 1.0, d / 2, ("panel", col), ("planks", "#ffe0b0"), name="wood organ"); k.T("wood", mf.box(w + 0.2, 0.14, d + 0.2, 0.04).move(0, 1.0, 0), gold); k.T("wood", mf.box(w, h - 1.6, 0.30).move(0, 1.1, -d / 2 + 0.15), "#4a2a7a"); k.block((0, h / 2, -d / 2 + 0.2), (w, h, 0.4), "wood organ")
    O = [(-w / 2 - 0.2, 0), (-w / 2 - 0.2, 0.5), (-w * 0.32, 0.62), (-w * 0.2, 1.15), (0, 1.5), (w * 0.2, 1.15), (w * 0.32, 0.62), (w / 2 + 0.2, 0.5), (w / 2 + 0.2, 0)]; k.T("wood", mf.extrude_xy(O, 0.34).move(0, h - 0.6, -d / 2 + 0.25), col); k.T("wood", mf.extrude_xy([(a * 0.86, b * 0.84) for a, b in O], 0.36).move(0, h - 0.58, -d / 2 + 0.27), gold); k.T("wood", mf.extrude_xy([(a * 0.78, b * 0.74) for a, b in O], 0.38).move(0, h - 0.56, -d / 2 + 0.28), "#5affd8" if False else "#2a9a94")
    for i in range(pipes):
        u = (i - (pipes - 1) / 2) / ((pipes - 1) / 2); H = 1.1 + 1.25 * (0.35 + 0.65 * abs(u)) * (h - 2.2) / 2.2; r = 0.10 + 0.05 * abs(u); X = u * (w / 2 - 0.32); k.T("brass", mf.lathe([(r * 0.4, 0), (r, 0.22), (r, H), (r * 0.8, H)], 9).move(X, 1.14, -d / 2 + 0.52 + 0.10 * (1 - abs(u))), gold if i % 2 else "#ffe8c0"); k.B("dark", mf.box(r * 1.1, 0.10, 0.02).move(X, 1.42, -d / 2 + 0.52 + 0.10 * (1 - abs(u)) + r))
    k.T("white", mf.sphere(0.34, 12, 8).move(0, h + 0.18, -d / 2 + 0.62), "#fff0d8"); [k.B("dark", mf.sphere(0.085, 7, 5).move(e * 0.13, h + 0.22, -d / 2 + 0.92)) for e in (-1, 1)]; [k.T("white", mf.box(0.07, 0.12, 0.05).move(-0.14 + 0.095 * i, h - 0.10, -d / 2 + 0.90)) for i in range(4)]; k.T("velvet", tube_(arc((0, h + 0.18, -d / 2 + 0.62), 0.44, 175, 5, 8), 0.05, 0.05, 5), GRAB if False else "#e0305a")
    with k.here(w / 2 - 0.55, 0.22, 0, 1.14):
        k.T("red", mf.cylinder(0.34, 0.36, 12).rotate(x=90).move(0, 0.36, 0.1), "#e0503a"); k.T("white", mf.cylinder(0.31, 0.38, 12).rotate(x=90).move(0, 0.36, 0.12), "#fff6e2")
    for e in (-1, 1):
        bones(k, e * w * 0.27, d / 2 - 0.36, 0, 1.12, "stand", hat="top" if e > 0 else "wig", arms=(65, -10) if e > 0 else (-10, 65)) if False else None
        with k.here(e * w * 0.25, d / 2 - 0.30, 0, 1.12, scale=0.62):
            bones(k, 0, 0, 0, 0, "stand", hat="top" if e > 0 else "wig", arms=(65, -10) if e > 0 else (-10, 65))
    [k.glow(octa((-w / 2 + w * i / 10, 1.07, d / 2 + 0.12), 0.055), ("#fff0b0", "#ff9ac8", "#8affdc")[i % 3], 1.3) for i in range(11)]; [k.glow(octa((a, h - 0.6 + b * 1.0, -d / 2 + 0.50), 0.06), "#fff0b0", 1.3) for a, b in O[1:-1]]


def d09(k):
    k.into("09"); CR, IN = "#d0305a", "#5a50b0"
    # the wall of the stadium: 86 m wide, 26 m high
    W = 86.0; hole = [[(43.0 + a, b) for a, b in pk.shape("rect", 3.6, 4.0)]]; k.front((87.0, 334.02), (1.0, 334.02), 24.0, ("plaster", "#7a6ad8"), hole, step=3.0)
    with k.here(44.0, 334.0, 180, 0):
        for i in range(-5, 6):                                               # buttresses and tall lit windows
            x = i * 8.0 + (4.0 if i >= 0 else 4.0); (abs(x) < 43) and (k.T("tin", mf.box(1.3, 23.0, 0.8).move(x, 0, 0.3), "#d0406a"), k.T("tin", mf.box(1.7, 0.8, 1.1).move(x, 0, 0.35), "#ffd8b0"), k.T("tin", mf.box(1.7, 0.6, 1.1).move(x, 22.6, 0.35), "#ffd8b0"))
            x = i * 8.0
            if i and abs(x) < 42:
                for y, h in ((2.0, 5.4), (11.4, 8.4)):
                    o = pk.shape("arch", 3.4, h, rise=1.5, n=8); k.T("tin", mf.extrude_xy([(a * 1.18, b * 1.05 - 0.15) for a, b in o], 0.2).move(x, y, 0.08), "#ffd8b0"); k.glow(mf.extrude_xy(o, 0.02).move(x, y, 0.20), ("#ffb050", "#ff8a5a")[i % 2], 0.92); [k.T("iron", mf.box(0.12, h, 0.08).move(x + q, y, 0.24), "#4a2f7a") for q in (-0.85, 0, 0.85)]; [k.T("iron", mf.box(3.4, 0.12, 0.08).move(x, y + h * q, 0.24), "#4a2f7a") for q in (0.33, 0.66)]
                if abs(x) < 26:                                              # somebody dances behind the glass
                    crowd(k, (x - 1.55, 0.26), (x + 1.55, 0.26), 11.5, 2.4, 0, 0.21 * i) if False else None; k.lamp((x, 5.0, 2.6), "#ffa050", 16, 9)
        [k.T("tin", mf.box(86, 0.5, 0.7).move(0, y, 0.25), "#ffd8b0") for y in (9.2, 21.2)]; k.T("tin", mf.box(86, 1.5, 1.0).move(0, 23.6, 0.1), "#d0406a"); [k.glow(octa((-42 + 3.0 * i, 24.3, 0.68), 0.16), "#fff0b0", 1.3) for i in range(29)]
        # the gate: a mouth with a moustache of light
        k.T("tin", mf.extrude_xy([(-4.6, 4.4), (4.6, 4.4), (5.4, 6.2), (3.4, 8.4), (0, 9.2), (-3.4, 8.4), (-5.4, 6.2)], 0.7).move(0, 0, 0.42), "#4a2a8a"); k.T("tin", mf.extrude_xy([(-4.2, 4.6), (4.2, 4.6), (4.9, 6.2), (3.1, 8.0), (0, 8.8), (-3.1, 8.0), (-4.9, 6.2)], 0.74).move(0, 0, 0.44), "#e0305a"); t7_worm(k, 0, 6.2, 0.9, 3.1); [k.glow(octa((5.15 * math.cos(a), 4.5 + 4.6 * math.sin(a), 0.85), 0.12), "#fff0b0", 1.3) for a in np.linspace(0.12, math.pi - 0.12, 17)]; [k.T("tin", mf.box(0.7, 4.4, 0.9).move(e * 2.3, 0, 0.4), "#ffd8b0") for e in (-1, 1)]; k.T("tin", mf.box(5.3, 0.6, 1.0).move(0, 4.05, 0.42), "#ffd8b0"); [k.T("white", mf.cone(0.26, 0.62, 5).rotate(x=180).move(-1.5 + 0.6 * i, 4.05, 0.75), "#fff6e2") for i in range(6)]; k.lamp((0, 5.2, 3.2), "#ff9ab8", 60, 14); k.lamp((0, 2.6, 2.2), "#ffd090", 22, 9)
    crowd(k, (3.0, 334.6), (85.0, 334.6), 25.0, 2.6, 0, 0.0)                 # they already do the wave on top
    # floodlights on the rim, moon
    for x in (12.0, 30.0, 58.0, 76.0):
        [k.far(rod((x + q, 24, 336.0), (x + q * 0.5, 36, 336.0), 0.22, 5), "#8a7ad0") for q in (-1, 1)]; k.far(mf.box(6.4, 3.8, 0.7).move(x, 36, 336.0), "#7a6ac0"); [k.glow(mf.cylinder(0.62, 0.1, 9).rotate(x=90).move(x - 2.2 + 1.47 * i, 37.1 + 1.6 * j, 335.5), "#fff6d8", 1.3) for i in range(4) for j in range(2)]; k.halo((x, 38, 335), 7.0, "#d8e4ff", 0.42); k.light_beam((x, 37.5, 335.2), (44 + (x - 44) * 0.55, 0.2, 316), 1.6, 6.5, "#d0dcff", 0.085); k.lamp((x, 33, 331), "#c8d8ff", 420, 46, (44 + (x - 44) * 0.6, 0, 316), 34)
    e = np.array([44, 1.7, 315.0]); k.glow(round_(e + 92 * np.array(sky.dirs(6, 53)), e, 17), "#5a4aa8"); t7.card_at(k, "moon", e, 6, 53, 90, 25, 25); t7.stars(k, e, 82, 70, 20, 12, (6, 53, 15)); [t7.cloud(k, e, a, b, 84, w, "#5a4098", "#a05ab8", i) for i, (a, b, w) in enumerate(((350, 40, 30), (60, 30, 34), (300, 30, 34), (180, 22, 50), (230, 34, 40), (120, 26, 40)))]; t7.hill(k, (44, 300), 84, (5, 12), "#3a2f78", 95, 265, 24, seed=5)
    # the queue: a thousand and four
    for e in (-1, 1):
        rope(k, 44 + e * 8.5, np.arange(302.0, 328.6, 2.9) if e < 0 else np.r_[np.arange(302.0, 309.0, 2.3), 309.0]); e > 0 and rope(k, 52.5, np.arange(315.4, 327.5, 2.9))
        for j, (a, y, h) in enumerate(((13.8, 0.0, 1.75), (16.2, 0.35, 1.75), (18.8, 0.8, 1.75), (22.0, 1.4, 1.8), (26.0, 2.2, 1.85), (31.0, 3.2, 1.9))):
            X = 44 + e * a; crowd(k, (X, 333.4 if e < 0 else 296.0), (X, 296.0 if e < 0 else 333.4), y, h, 0, 0.27 * j + 0.4 * (e > 0), tint=(1 - 0.05 * j, 1 - 0.07 * j, 1.0)); k.far(mf.box(2.6 + 0.5 * j, 0.6 + y, 40).move(X + e * (1.0 + 0.2 * j), -0.62, 314), ("#5a4a90", "#4f4488")[j % 2])
    for j, (z, y) in enumerate(((296.4, 0.0), (293.2, 0.3), (289.6, 0.8), (285.0, 1.5))):
        [crowd(k, (44 + e * 31, z) if e < 0 else (44 + 3.4, z), (44 - 3.4, z) if e < 0 else (44 + 31, z), y, 1.8, 0, 0.3 * j + 0.5 * (e > 0), tint=(1 - 0.05 * j, 1 - 0.07 * j, 1.0)) for e in (-1, 1)]; k.far(mf.box(62, 0.6 + y, 3.4).move(44, -0.62, z - 1.4), ("#5a4a90", "#4f4488")[j % 2])
    t7.van(k, 44.0, 296.2, 0, 0.0, solid=False)                              # ours; it made it
    for i, (x, z, yaw) in enumerate(((33.4, 303.0, 95), (54.4, 322.0, 262))):
        bones(k, x, z, yaw, 0, "stand", hat=("cap", "top")[i], arms=(-20, 70), lean=(4, -3)[i]); k.paint("cobweb", (x + 0.3, 1.2, z + 0.1), (0, 0, -1), 0.5) if False else None
    # way in: fence, turnstile place, booth
    [t7.fence(k, (44 + e * 13, 329.6), (44 + e * 1.1, 329.6), 2.3, "#6a5ab8", solid=True, y=0.0, gap=0.4) for e in (-1, 1)]
    for e in (-1, 1):
        k.pillar(44 + e * 1.15, 329.6, 2.7, 0.26, ("tin", "#ffd8b0"), sides=4, cap=None); k.glow(mf.sphere(0.24, 9, 6).move(44 + e * 1.15, 2.95, 329.6), "#fff0b0", 1.2); k.halo((44 + e * 1.15, 2.95, 329.6), 0.9, "#ffd080", 0.4)
    k.lamp((44, 3.2, 328.4), "#ffd890", 18, 8)
    with k.here(36.4, 328.3, 180, 0):
        k.mass(-1.7, 0, -0.9, 1.7, 1.07, 0.55, ("panel", CR), ("planks", "#ffe0b0"), name="wood booth"); k.T("wood", mf.box(3.6, 0.08, 1.7).move(0, 1.07, -0.15), "#ffe0b0"); [k.T("wood", mf.box(0.16, 1.6, 0.16).move(a, 1.1, b), "#ffe0b0") for a in (-1.6, 1.6) for b in (-0.8, 0.45)]; k.card("ticketwall", (0, 1.95, -0.85), (0, 0, 1), 3.1, 1.55, off=0.03); k.block((0, 1.9, -0.88), (3.3, 1.7, 0.1), "wood wall"); hh = 2.70
        for a in range(4):                                                   # a pointed roof in stripes
            p = [(-1.95, -1.15), (1.95, -1.15), (1.95, 0.85), (-1.95, 0.85)]; q0, q1 = np.array(p[a]), np.array(p[(a + 1) % 4]); m_ = (q0 + q1) / 2 - [0, -0.15]; n_ = (m_[0], 1.4, m_[1])
            for s in range(6):
                u, v = q0 + (q1 - q0) * s / 6, q0 + (q1 - q0) * (s + 1) / 6; k.P(flat3([(u[0], hh, u[1]), (v[0], hh, v[1]), (0, hh + 1.5, -0.15)], n_), (CR, "#fff0d8")[s % 2])
        k.T("tin", mf.box(3.9, 0.14, 2.0).move(0, hh - 0.12, -0.15), "#ffe0b0"); pumpkin(k, 0, -0.15, 0, 0.26, hh + 1.42); k.lamp((0, 2.4, 0.1), "#ffc070", 9, 5); bones(k, 0.95, -0.42, 8, 0.10, "stand", hat="cap", arms=(20, 45)); k.T("brass", mf.lathe([(0.13, 0), (0.12, 0.05), (0.02, 0.11)], 9).move(-0.95, 1.15, 0.25), "#ffd890")
    # THE HOOK's new home
    with k.here(56.0, 312.0, 270, 0):
        organ(k); k.T("velvet", mf.cylinder(0.32, 0.10, 12).move(0, 1.14, 0.35), "#4a2a8a"); k.T("brass", rod((0, 1.24, 0.35), (0, 1.70, 0.35), 0.03), "#ffd890"); k.halo((0, 2.0, 0.6), 1.3, GRAB, 0.34); k.lamp((0, 3.2, 1.6), "#ffd070", 26, 8); k.lamp((-1.8, 2.0, 1.6), "#ff7ab0", 9, 6); k.lamp((1.8, 2.0, 1.6), "#7affd8", 9, 6)
    # the bell hangs from a crooked post
    with k.here(53.2, 328.4, 200, 0):
        k.T("wood", mf.box(0.30, 4.9, 0.30).move(-1.25, 0, 0), "#a05a6a"); k.T("wood", mf.box(1.9, 0.26, 0.26).move(-0.45, 4.7, 0), "#a05a6a"); k.T("wood", mf.beam((-1.2, 3.7, 0), (-0.45, 4.72, 0), 0.18, 0.18), "#a05a6a"); k.T("iron", rod((0, 4.7, 0), (0, 4.45, 0), 0.03)); k.block((-1.25, 2.4, 0), (0.34, 4.8, 0.34), "wood post"); k.lamp((0.4, 4.2, 1.2), "#ffd890", 9, 6); k.T("tin", mf.cylinder(0.55, 0.16, 8).move(-1.25, 0, 0), "#ffd8b0")
    # things to buy, things to duck behind
    for x, z, yaw, w, c in ((40.2, 309.3, 180, 2.4, (CR, "#fff0d8")), (47.8, 308.7, 180, 2.4, ("#2a9a94", "#fff0d8")), (48.6, 319.7, 180, 2.4, ("#ff8a3a", "#fff0d8"))):
        stall(k, x, z, yaw, w, c)
    with k.here(40.2, 309.3, 180, 1.12):                                     # foam hands
        [(k.P(mf.extrude_xy([(-0.10, 0), (0.10, 0), (0.12, 0.26), (0.05, 0.28), (0.05, 0.56), (-0.05, 0.56), (-0.05, 0.28), (-0.12, 0.26)], 0.07).rotate(z=(-8, 5, 12, -4)[i]).move(-0.84 + 0.56 * i, 0.02, 0.05), ("#ff7ab8", "#8affdc", "#ffb04a", "#c08aff")[i])) for i in range(4)]
    with k.here(47.8, 308.7, 180, 1.12):                                     # heads of hair for fans without
        [wig(k, -0.8 + 0.53 * i, 0.0, 0.0, (1, 0, 2, 1)[i], ("#ff8a2a", "#5ae0c0", "#8a5ae0", "#ff5fa8")[i]) for i in range(4)]
    with k.here(48.6, 319.7, 180, 1.12):                                     # spare parts
        [(k.T("white", mf.cylinder(0.13, 0.22, 9).move(-0.75 + 0.5 * i, 0, 0), "#8ab8e8"), k.P(tube_([(-0.75 + 0.5 * i, 0.1, 0), (-0.75 + 0.5 * i, 0.42, 0.02), (-0.70 + 0.5 * i, 0.60, 0.10)], 0.05, 0.035, 5), ("#9ad88a", "#ffb090", "#b8a0f0", "#8ac8d8")[i])) for i in range(4)]
    for x, z, r in ((43.6, 314.7, 6), (39.8, 325.1, -5), (45.4, 325.1, 4)):
        k.boxed(1.3, 0.72, 0.8, "tourcase:0", x - 0.62, 0, z, ry=r); k.boxed(1.2, 0.72, 0.8, "tourcase:1", x + 0.64, 0, z, ry=-r); k.boxed(1.2, 0.50, 0.7, "suitcase:1", x + 0.1, 0.72, z, ry=r * 2); k.block((x, 0.6, z), (2.6, 1.22, 0.85), "wood case")
    [t7.lantern(k, x, z, yaw, 4.6, "#ff9a5a", 26, 12, 1.2, y=0.0, tint="#5a3f8a") for x, z, yaw in ((36.6, 312.4, 90), (51.4, 304.0, 270), (51.6, 324.8, 270), (36.4, 301.4, 90))]; [k.bulbs((36.6, 4.4, a), (51.6, 4.4, b), 13, "#ffcf7a", 1.0, 2.0, 6, 4, ("#ffcf7a", "#ff7ab0", "#8affdc")) for a, b in ((304.0, 306.0), (313.0, 316.0), (325.0, 323.0))]
    k.P(mf.plane(3.0, 26.0).move(44, 0.02, 314.6), "#c0305a") if False else [k.skin(flat3([(42.6, 0.025, a), (45.4, 0.025, a), (45.4, 0.025, a + 2.0), (42.6, 0.025, a + 2.0)], (0, 1, 0)), ("carpet", "#e0406a")) for a in np.arange(302.0, 328.0, 2.0)]                 # the red carpet
    [k.fog(x, z, rx, rz, 0.36, "#c8c0ff", 0.28, 14, i) for i, (x, z, rx, rz) in enumerate(((38, 308, 5, 6), (49, 314, 4, 6), (39, 320, 5, 6), (48, 326, 5, 4), (31, 316, 4, 16), (57, 320, 4, 12)))]


def t7_worm(k, x, y, z, w, c="#ffb0b8"):
    """Him, in lights."""
    P = [(x - w + 2 * w * u, y + 0.62 * math.sin(7.2 * u), z) for u in np.linspace(0, 0.86, 13)]; k.glow(tube_(P, 0.30, 0.34, 7), c, 0.95); h = P[-1]; k.glow(mf.sphere(0.60, 11, 8).move(h[0] + 0.2, h[1] + 0.12, z + 0.1), c, 1.05); [k.glow(mf.cylinder(0.13, 0.06, 9).rotate(x=90).move(h[0] + 0.2 + e * 0.22, h[1] + 0.22, z + 0.68), "#2a1238") for e in (-1, 1)]; k.glow(tube_(arc((h[0] + 0.2, h[1] + 0.12, z + 0.1), 0.74, 172, 8, 8), 0.09, 0.09, 5), "#ffd21e", 1.1); [k.glow(mf.cylinder(0.24, 0.20, 9).rotate(z=90).move(h[0] + 0.2 + e * 0.72, h[1] + 0.10, z + 0.1), "#7dff3a", 1.1) for e in (-1, 1)]; k.halo((x, y, z + 0.4), w * 1.2, "#ff9ab8", 0.22)


# =============================================================================================== a bowl full of fans
ROWS, R0, DR, Y0, DY = 7, 41.0, 2.42, 2.3, 1.62


def tiers(k, c, az0, az1, y=0.0, lim=lambda a: 99.0, cols=("#6a4aa8", "#5a429c"), riser="#b03a70", n=None, energy=1.0):
    n = n or max(1, int(round((az1 - az0) / 7.5))); A = np.linspace(az0, az1, n + 1)
    for a, b in zip(A[:-1], A[1:]):
        p = lambda r, w, h: (c[0] + min(r, lim(w)) * math.sin(math.radians(w)), y + h, c[1] + min(r, lim(w)) * math.cos(math.radians(w)))                                      # noqa: E731
        m = math.radians((a + b) / 2); n_ = np.array([-math.sin(m), 0, -math.cos(m)])
        for j in range(ROWS):
            r = R0 + DR * j; h = Y0 + DY * j
            if r >= max(lim(a), lim(b)) - 0.05:
                break
            k.far(flat3([p(r, a, h - (DY if j else Y0)), p(r, b, h - (DY if j else Y0)), p(r, b, h), p(r, a, h)], n_), riser if j else "#7a3aa0", energy) if r < min(lim(a), lim(b)) else None
            q = [p(r, a, h), p(r, b, h), p(r + DR, b, h), p(r + DR, a, h)]; (math.dist(q[0], q[3]) + math.dist(q[1], q[2]) > 0.2) and k.far(mf.Mesh(np.array(q), np.array([(0, 1, 2), (0, 2, 3)]), np.tile(UP, (4, 1)), np.zeros((4, 2))), cols[(int(round(a / 7.5)) + j) % 2], energy)


def stand_crowd(k, c, az0, az1, y=0.0, lim=lambda a: 99.0, q=0, h=1.85, skip=lambda a, j: False, seed=0, dim=(1.0, 0.94, 1.0), rows=range(ROWS)):
    """Everybody of these rows, as strips of the picture."""
    s = seed * 0.37; step = 7.5; n = int(round((az1 - az0) / step))
    for j in rows:
        r = R0 + DR * j + 1.35
        for i in range(n):
            a, b = az0 + i * step, az0 + (i + 1) * step; s += 0.31 if i == 0 else 0
            if r > min(lim(a), lim(b)) - 0.2 or skip((a + b) / 2, j):
                continue
            p, w = [(c[0] + r * math.sin(math.radians(v)), c[1] + r * math.cos(math.radians(v))) for v in (b, a)], 2 * r * math.sin(math.radians(step / 2)) / (h * 8 * 0.92); crowd(k, p[0], p[1], y + Y0 + DY * j, h, q, s % 1.0, w, tint=np.array(dim) * (1.0 - 0.035 * j)); s -= w


LIM10 = lambda a: 40.75 / max(1e-6, -math.cos(math.radians(a))) if math.cos(math.radians(a)) < 0 else 99.0                                 # noqa: E731


def mast(k, x, z, yaw, h=31.0, y=0.0, color="#fff4d0", sick=0):
    """A light tower: legs, braces, a tray full of lamps that looks at the pitch."""
    with k.here(x, z, yaw, y):
        L = [(a, b) for a in (-1.0, 1.0) for b in (-1.0, 1.0)]; [k.far(rod((a * 1.3, 0, b * 1.3 - 1.5), (a * 0.7, h, b * 0.7 - 1.5), 0.20, 5), "#9a8ae0") for a, b in L]
        for j in range(7):
            y0, y1 = h * j / 7, h * (j + 1) / 7; w0, w1 = 1.3 - 0.6 * j / 7, 1.3 - 0.6 * (j + 1) / 7; [k.far(rod(p, q, 0.10, 4), "#8a7ad0") for p, q in (((-w0, y0, w0 - 1.5), (w1, y1, w1 - 1.5)), ((w0, y0, -w0 - 1.5), (w1, y1, w1 - 1.5)), ((-w0, y0, -w0 - 1.5), (-w1, y1, w1 - 1.5)))]
    with k.here(x, z, yaw, y + h, pitch=24):
        k.far(mf.box(9.0, 6.2, 0.9).move(0, 0, -0.9), "#7a6ac0"); k.far(mf.box(9.4, 0.4, 1.4).move(0, 6.2, -0.7), "#e05a8a")
        for i in range(5):
            for j in range(3):
                on = (i * 3 + j * 5 + sick) % 7; k.glow(mf.cylinder(0.74, 0.12, 10).rotate(x=90).move(-3.5 + 1.75 * i, 1.1 + 1.95 * j, -0.38), color if on else "#6a5a9a", 1.3 if on else 0.7)
        k.halo((0, 3.0, 0.4), 9.5, color, 0.42)


def d10(k):
    k.into("10"); c = C10_; cx, cz = c; NB = 13.0
    P = lambda a, r, y=0.0: np.array([cx + r * math.sin(math.radians(a)), y, cz + r * math.cos(math.radians(a))])                      # noqa: E731
    for a0, a1 in ((NB, 180.0), (-180.0, -NB)):
        n = int(round((a1 - a0) / 7.6)); tiers(k, c, a0, a1, lim=LIM10, n=n)
    top = Y0 + DY * ROWS
    for i in range(48):                                                      # the rim: a wall, a red band, bulbs, flags
        a, b = -180 + 7.5 * i, -172.5 + 7.5 * i; m = (a + b) / 2; r0, r1 = min(58, LIM10(a)), min(58, LIM10(b)); n_ = -P(m, 1) + P(m, 0); n_[1] = 0
        if min(r0, r1) < 57.9:
            continue
        p, q = P(a, 58), P(b, 58); k.far(flat3([p + UP * (top - DY), q + UP * (top - DY), q + UP * (top + 3.4), p + UP * (top + 3.4)], n_), "#4a3a94" if i % 2 else "#54409e"); w = unit(n_) * 0.4; k.far(flat3([p + w + UP * (top + 3.0), q + w + UP * (top + 3.0), q + w + UP * (top + 4.6), p + w + UP * (top + 4.6)], n_), "#e0407a"); k.glow(octa(P(m, 57.4, top + 3.8), 0.22), "#fff0b0", 1.3)
        if i % 2 == 0:
            f = P(m, 58, top + 4.4); u = unit(np.cross(UP, n_)); k.far(rod(f, f + UP * 4.0, 0.08, 4), "#c8b8f0"); k.far(flat3([f + UP * 3.9, f + UP * 2.6, f + UP * 3.3 + u * 2.4], n_), ("#ffb04a", "#5ae0c0", "#ff6aa8", "#a88aff")[i // 2 % 4], 1.2)
    # boards round the pitch, one color after the other
    for i in range(32):
        a = (i + 0.5) * 11.25
        if abs((a - 180 + 180) % 360 - 180) < 6 or abs((a + 180) % 360 - 180) < NB - 1:
            continue
        with k.here(*P(a, 40 * math.cos(math.radians(5.625)) + 0.05)[[0, 2]], (a + 180) % 360, 0):
            col = ("#ff8a3a", "#7a3ab0", "#2a9a94", "#e0407a")[i % 4]; k.T("tin", mf.box(7.5, 1.12, 0.14).move(0, 0, 0.02), col); k.T("tin", mf.box(7.7, 0.12, 0.24).move(0, 1.12, 0.02), "#ffe8c8"); [k.P(flat3([(q + 0.42 * math.sin(t), 0.58 + 0.42 * math.cos(t), 0.10) for t in np.arange((3, 10, 4)[(i + j) % 3]) * TAU / (3, 10, 4)[(i + j) % 3]], (0, 0, 1)), ("#fff0d8", "#ffd86a", "#8affdc")[j % 3]) for j, q in enumerate((-2.4, 0.0, 2.4))]
    # south: a straight wall with boxes for very important fans
    k.front((1.0, 334.74), (87.0, 334.74), 20.0, ("plaster", "#6a56c0"), [[(43.0 + a, b) for a, b in pk.shape("rect", 3.6, 4.0)]], step=3.0, solid=False)
    with k.here(44, 334.74, 0, 0):
        for j, (y, w) in enumerate(((5.4, 15.0), (9.0, 21.0), (12.6, 26.0))):
            k.far(mf.box(w * 2, 0.36, 1.5).move(0, y - 0.36, 0.75), "#ffd8b0"); k.far(mf.box(w * 2, 0.95, 0.12).move(0, y - 0.1, 1.46), ("#e0407a", "#ff8a3a", "#2a9a94")[j]); [k.glow(octa((-w + 1 + (2 * w - 2) * i / 12, y + 0.40, 1.56), 0.10), "#fff0b0", 1.3) for i in range(13)]; [k.glow(flat3([(q - 1.2, y + 0.2, 0.05), (q + 1.2, y + 0.2, 0.05), (q + 1.2, y + 2.5, 0.05), (q - 1.2, y + 2.5, 0.05)], (0, 0, 1)), "#ffb060", 0.75) for q in np.linspace(-w + 2.5, w - 2.5, int(w / 2.2))]
        [k.T("tin", mf.box(0.6, 4.4, 0.7).move(e * 2.2, 0, 0.3), "#ffd8b0") for e in (-1, 1)]; k.T("tin", mf.box(5.0, 0.6, 0.8).move(0, 4.05, 0.3), "#ffd8b0")
    for j, (y, w) in enumerate(((5.4, 15.0), (9.0, 21.0), (12.6, 26.0))):
        crowd(k, (44 + w - 0.4, 335.7), (44 - w + 0.4, 335.7), y + 0.25, 1.85, 0, 0.2 * j)
    # rows: eight blocks, each a part of its own
    for i in range(8):
        a = -180.0 + 45 * i; k.into("c%d" % (i + 1)); stand_crowd(k, c, a, a + 45, lim=LIM10, skip=lambda v, j: abs(v) < NB + 2.6, seed=i)
        g = np.random.default_rng(i)
        for _ in range(16):                                                  # lighters
            v = a + g.uniform(2, 43); j = int(g.integers(0, ROWS)); r = R0 + DR * j + 1.2
            if r < LIM10(v) - 1 and abs(v) > NB + 3:
                k.glow(octa(P(v, r, Y0 + DY * j + 1.75 + g.uniform(0, 0.35)), 0.10, 0.17), "#ffe08a", 1.3)
    # north, behind the stage: a dark place, and what holds it
    k.into("10"); [k.far(flat3([P(e * NB, 41, 0), P(e * NB, 58, 0), P(e * NB, 58, top + 3.4), P(e * NB, 41, Y0)], (-e, 0, 0)), "#4a2f80") for e in (-1, 1)]
    for a, b in zip(np.linspace(-NB, NB, 5)[:-1], np.linspace(-NB, NB, 5)[1:]):
        p, q = P(a, 57.6), P(b, 57.6); k.far(flat3([p, q, q + UP * (top + 3.4), p + UP * (top + 3.4)], (0, 0, -1)), "#3a2a78"); p, q = P(a, 41), P(b, 41); k.far(mf.Mesh(np.array([p, q, P(b, 57.6), P(a, 57.6)]), np.array([(0, 1, 2), (0, 2, 3)]), np.tile(UP, (4, 1)), np.zeros((4, 2))), "#4a3a80")
    # four towers, each its own part; their light belongs to the pitch
    for i, (x, z, yaw) in enumerate(sky.TOWERS):
        k.into("t%d" % (i + 1)); mast(k, x, z, yaw, 30.0, 2.0, sick=i); d = unit(np.array([cx - x, 0, cz - z])); p = np.array([x, 34.0, z]) + d * 1.0; k.light_beam(p, np.array([x, 0.3, z]) + d * (36 + 4 * i), 3.4, 11.0, "#e8f0d8", 0.075); k.into("10"); k.lamp(np.array([x, 27.0, z]) + d * 4, "#fff0d0", 1500, 78, np.array([x, 0, z]) + d * 38, 48)
    [k.lamp((cx + 24 * math.sin(a), 9.0, cz + 24 * math.cos(a)), "#a08aff", 60, 26) for a in np.arange(4) * TAU / 4]; [k.lamp((cx + q, 17.0, 341.0), "#ffe8c8", 420, 40, (cx + q * 1.2, 0, 352.0), 62) for q in (-14, 14)]
    # the pitch
    ln = lambda a, b, w=0.22: k.glow(flat3([(a[0] - w * (b[1] - a[1]) / math.dist(a, b) / 2, 0.14, a[1] + w * (b[0] - a[0]) / math.dist(a, b) / 2), (a[0] + w * (b[1] - a[1]) / math.dist(a, b) / 2, 0.14, a[1] - w * (b[0] - a[0]) / math.dist(a, b) / 2), (b[0] + w * (b[1] - a[1]) / math.dist(a, b) / 2, 0.14, b[1] - w * (b[0] - a[0]) / math.dist(a, b) / 2), (b[0] - w * (b[1] - a[1]) / math.dist(a, b) / 2, 0.14, b[1] + w * (b[0] - a[0]) / math.dist(a, b) / 2)], (0, 1, 0)), "#e8ffe0", 0.72)                          # noqa: E731
    for r in (8.0, 0.4, 37.6):
        [ln(P(a, r)[[0, 2]], P(a + 360 / (12 if r < 1 else 36), r)[[0, 2]]) for a in np.arange(0, 360, 360 / (12 if r < 1 else 36))]
    ln((cx - 37.5, cz), (cx + 37.5, cz))
    [ln((cx - e * 12, 408.0), (cx - e * 12, 398.0)) for e in (-1, 1)]; ln((cx - 12, 398.0), (cx + 12, 398.0))
    with k.here(cx, 411.6, 180, 0):                                          # a goal of bones
        [(k.T("white", tube_([(e * 3.7, 0, 0), (e * 3.66, 1.3, 0.02), (e * 3.7, 2.5, 0)], 0.13, 0.11, 7), "#fff0d8"), k.T("white", mf.sphere(0.21, 8, 5).move(e * 3.7, 2.55, 0.10), "#fff0d8"), k.T("white", mf.sphere(0.21, 8, 5).move(e * 3.7, 2.55, -0.12), "#fff0d8"), k.block((e * 3.7, 1.25, 0), (0.3, 2.5, 0.3), "wood goal")) for e in (-1, 1)]; k.T("white", tube_([(-3.7, 2.55, 0), (0, 2.62, 0), (3.7, 2.55, 0)], 0.12, 0.12, 7), "#fff0d8")
    for i, (x, z) in enumerate(sky.COVER10):                                 # cover: benches for players who were buried here
        with k.here(x, z, math.degrees(math.atan2(cx - x, cz - z)), 0):
            k.boxed(1.55, 0.78, 0.95, "tourcase:%d" % (i % 2), -0.78, 0.0, 0.0, ry=3); k.boxed(1.45, 0.78, 0.95, "grille", 0.80, 0.0, 0.0, ry=-4); k.boxed(1.3, 0.52, 0.8, "tourcase:%d" % ((i + 1) % 2), 0.1, 0.78, 0.0, ry=8); k.block((0, 0.65, 0), (3.1, 1.3, 1.0), "wood case"); k.lamp((0, 1.9, 0.9), ("#ff8a4a", "#5ae0c0", "#ff6aa8")[i % 3], 7, 6)
    # the stadium organ
    with k.here(68.6, 407.6, 218, 0):
        G = "#ffcf5a"; k.mass(-2.6, 0, -0.9, 2.6, 1.25, 0.5, ("panel", "#c0305a"), ("planks", "#ffe0b0"), name="wood organ"); [k.T("white", mf.box(4.2, 0.10, 0.34).move(0, 1.32 + 0.22 * j, 0.42 - 0.30 * j), "#fff6e2") for j in range(3)]; [k.B("dark", mf.box(0.07, 0.04, 0.22).move(-2.0 + 0.2 * i, 1.42 + 0.22 * j, 0.42 - 0.30 * j)) for j in range(3) for i in range(21) if i % 7 not in (2, 6)]; k.T("wood", mf.box(5.2, 1.9, 0.5).move(0, 1.2, -0.75), "#8a2a5a"); k.block((0, 1.9, -0.75), (5.2, 2.4, 0.5), "wood organ"); k.T("velvet", mf.box(2.0, 0.16, 0.5, 0.05).move(0, 0.58, 1.35), "#4a2a8a"); [k.T("wood", mf.box(0.14, 0.58, 0.4).move(e * 0.8, 0, 1.35), "#8a4a5a") for e in (-1, 1)]
        for i in range(17):
            u = (i - 8) / 8; H = 15.5 - 8.0 * abs(u) ** 0.9 + (0.6 if i % 2 else 0); r = 0.46 - 0.12 * abs(u); b = -1.6 - 0.55 * (i % 2); k.T("brass", mf.lathe([(r * 0.4, 1.0), (r, 2.6), (r, H), (r * 1.15, H), (r * 1.15, H + 0.22), (r * 0.7, H + 0.22)], 9).move(u * 6.2, 0, b - 1.4 * (1 - abs(u))), G if i % 2 else "#ffe8c0"); k.glow(mf.box(r * 1.1, 0.34, 0.05).move(u * 6.2, 3.3, b - 1.4 * (1 - abs(u)) + r), "#7dff3a", 1.0)
        [k.T("wood", mf.box(13.4, 0.5, 0.5).move(0, y, -1.2), "#c0305a") for y in (3.9, 7.0)]; k.T("white", mf.sphere(1.15, 12, 8).move(0, 9.4, -1.0), "#fff0d8"); [k.B("dark", mf.sphere(0.30, 7, 5).move(e * 0.44, 9.55, 0.02)) for e in (-1, 1)]; k.B("dark", mf.box(1.0, 0.09, 0.1).move(0, 8.75, 0.02)); k.halo((0, 9.4, 0.6), 4.5, "#ffd060", 0.26); k.lamp((0, 4.4, 4.0), "#ffc060", 70, 16); k.lamp((0, 9.0, 4.0), "#ffc060", 60, 15)
    giant(k); storm(k)
    [k.fog(P(a, r)[0], P(a, r)[2], w, w * 0.8, 0.42, "#c0ffd0", 0.24, 14, i) for i, (a, r, w) in enumerate(((20, 14, 8), (90, 22, 9), (150, 20, 8), (215, 24, 9), (280, 20, 9), (330, 26, 8), (0, 33, 8)))]
    # the stage, a part of its own
    k.into("st")
    with k.here(44.0, 419.0, 180, 0):
        k.far(mf.box(16, 1.4, 5.6), "#7a3aa8"); k.far(mf.box(16.4, 0.16, 6.0).move(0, 1.4, 0), "#ffc89a"); [k.glow(octa((-7.6 + 1.27 * i, 1.0, 2.95), 0.14), ("#fff0b0", "#ff9ac8", "#8affdc")[i % 3], 1.3) for i in range(13)]; k.far(mf.box(14.6, 8.4, 0.3).move(0, 1.5, -2.4), "#5a2a90"); k.far(mf.extrude_xy([(-6.8, 0), (6.8, 0), (6.8, 6.4), (3.4, 7.8), (-3.4, 7.8), (-6.8, 6.4)], 0.2).move(0, 1.9, -2.2), "#e04a80")
        P_ = [(-5.0 + 10.0 * u, 5.4 + 1.5 * math.sin(7.0 * u), -1.7) for u in np.linspace(0, 0.84, 14)]; k.glow(tube_(P_, 0.70, 0.78, 8), "#ffb0b8", 0.95); h = P_[-1]; k.glow(mf.sphere(1.35, 12, 9).move(h[0] + 0.4, h[1] + 0.3, -1.5), "#ffb0b8", 1.05); [k.glow(mf.cylinder(0.28, 0.1, 9).rotate(x=90).move(h[0] + 0.4 + e * 0.5, h[1] + 0.5, -0.18), "#2a1238") for e in (-1, 1)]; k.glow(tube_(arc((h[0] + 0.4, h[1] + 0.3, -1.5), 1.66, 172, 8, 9), 0.2, 0.2, 6), "#ffd21e", 1.1); [k.glow(mf.cylinder(0.52, 0.45, 10).rotate(z=90).move(h[0] + 0.4 + e * 1.62, h[1] + 0.25, -1.5), "#7dff3a", 1.1) for e in (-1, 1)]
        for e in (-1, 1):                                                    # walls of loudspeakers
            for i in range(4):
                k.far(mf.box(2.6, 1.9, 2.0).move(e * 9.2, 0.0 + 1.95 * i, 0.2), "#4a3f90" if i % 2 else "#54489a"); [(k.far(mf.cylinder(r, 0.14, 12).rotate(x=90).move(e * 9.2 + a, 0.98 + 1.95 * i, 1.22), "#2f2766"), k.glow(mf.cylinder(r * 0.42, 0.18, 9).rotate(x=90).move(e * 9.2 + a, 0.98 + 1.95 * i, 1.24), "#ff7ab8" if i % 2 else "#5ae0c0", 0.95)) for a, r in ((-0.55, 0.55), (0.65, 0.42))]
            k.far(rod((e * 7.8, 1.4, 1.8), (e * 7.8, 10.6, 1.8), 0.16, 5), "#c8b8f0")
        k.far(mf.box(16.2, 0.5, 0.5).move(0, 10.4, 1.8), "#c8b8f0"); [(k.glow(mf.cylinder(0.34, 0.3, 9).move(-6.6 + 2.2 * i, 10.0, 1.8), c_, 1.3), k.light_beam((-6.6 + 2.2 * i, 9.9, 1.8), (-5.2 + 1.7 * i, 1.6, 0.6), 0.3, 1.4, c_, 0.20)) for i, c_ in enumerate(("#ff7ab8", "#ffd070", "#5affd8", "#c08aff", "#ffd070", "#ff7ab8", "#5affd8"))]
        [k.light_beam((e * 6.5, 10.8, 0), (e * 26, 60, 8), 0.4, 5.0, c_, 0.16) for e, c_ in ((-1, "#ff8ad0"), (1, "#7ad8ff"))]


def giant(k):
    """The biggest fan of all looks over the rim. All felt and buttons; the song came out of this ear."""
    keep = k.haze["10"]; k.haze["10"] = dict(keep, most=0.20, sun=(0.55, 0.60, 0.72), amb=(0.86, 0.84, 0.92), sun_at=(200, 40)); c = np.array([40.0, 36.0, 456.0]); R = np.array([28.5, 25.0, 21.0]); g = np.random.default_rng(17)
    A, E = np.radians(np.linspace(-112, 112, 17)), np.radians(np.linspace(-62, 88, 12)); S = lambda a, e, o=0.0: c + (R + o) * np.array([math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)])               # noqa: E731
    P, C = [], []; pal = ("#8fd86a", "#84cc64", "#9ae078", "#7cc26a", "#a4e080"); patch = {(11, 7): "#c08af0", (12, 7): "#c08af0", (11, 8): "#c08af0", (4, 3): "#ffb070", (5, 3): "#ffb070", (8, 10): "#ff9ab8", (13, 4): "#6ac8c0", (2, 7): "#6ac8c0"}
    for i in range(16):
        for j in range(11):
            col = rgb(patch.get((i, j), pal[(i // 2 * 3 + j // 2 * 2) % 5])); q = [S(A[i], E[j]), S(A[i + 1], E[j]), S(A[i + 1], E[j + 1]), S(A[i], E[j + 1])]; P += [q[0], q[1], q[2], q[0], q[2], q[3]]; C += [col] * 6
    P = np.array(P); I = np.arange(len(P)).reshape(-1, 3); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); f_ = ((P[I[:, 0]] - c) * f).sum(1); C = np.array(C); far = np.linalg.norm(f, axis=1) > 1e-6; I = np.where((f_ < 0)[:, None], I[:, ::-1], I)[far]; k.far(mf.Mesh(P, I, np.tile(UP, (len(P), 1)), np.zeros((len(P), 2))), "#ffffff", 1.12, C)
    def on(a, e, pts, col, off, energy=1.0, unlit=False):
        a, e = math.radians(a), math.radians(e); o = S(a, e, off); n = unit((o - c) / R ** 2); u = unit(np.cross(UP, n)); v = np.cross(n, u); m = flat3([o - u * x + v * y for x, y in pts], n); (k.glow(m, col, energy) if unlit else k.far(m, col, energy))
    disc = lambda r, n=18, ry=None, x=0.0, y=0.0: [(x + r * math.cos(t), y + (ry or r) * math.sin(t)) for t in np.arange(n) * TAU / n]     # noqa: E731
    for a, e, r, col, hole in ((-22, 13, 6.4, "#fff0d8", "#4a2f6a"), (20, 10, 7.6, "#e0405a", "#4a1238")):         # two buttons, sewn on in a hurry
        on(a, e, disc(r * 1.08), "#4a7a4a", 0.5); on(a, e, disc(r), col, 1.1, 1.25); on(a, e, disc(r * 0.80), rgb(col) * 0.82, 1.3, 1.2); [on(a, e, disc(r * 0.13, 9, x=x * r * 0.26, y=y * r * 0.26), hole, 1.7) for x in (-1, 1) for y in (-1, 1)]; [on(a, e, [(s * -0.30 * r - 0.05 * r, -0.26 * r), (s * -0.30 * r + 0.07 * r, -0.30 * r), (s * 0.30 * r + 0.05 * r, 0.26 * r), (s * 0.30 * r - 0.07 * r, 0.30 * r)], "#ffd21e", 2.0, 1.2) for s in (-1, 1)]
        on(a, e, [(-r * 1.15, r * 0.30), (r * 1.15, r * 0.30), (r * 0.95, r * 0.86), (r * 0.4, r * 1.2), (-r * 0.4, r * 1.2), (-r * 0.95, r * 0.86)], "#6ab85a", 2.3)            # heavy lids
    Z_ = lambda q: [(1.32 * a_, 1.32 * b_) for a_, b_ in q]; M = Z_([(-9.5, 1.5), (-7.2, -1.4), (-3.4, -3.1), (0.8, -3.3), (5.0, -2.2), (8.6, 0.6), (9.6, 2.4), (6.4, 0.6), (2.4, -0.5), (-2.0, -0.4), (-6.0, 0.7)]); on(0, -13.5, M, "#7a2a50", 0.7); on(0, -13.5, Z_([(-2.6, -2.9), (0.8, -3.2), (3.6, -2.6), (2.9, -1.3), (0.6, -0.9), (-1.8, -1.4)]), "#ff8aa8", 0.95, 1.2); [on(0, -13.5, Z_([(x, -0.35 + 0.02 * x * x), (x + 1.5, -0.35 + 0.02 * x * x), (x + 1.35, -1.7 + 0.02 * x * x), (x + 0.15, -1.7 + 0.02 * x * x)]), "#fff6e2", 1.0, 1.25) for x in (-4.2, 1.6)]
    for a0, e0, a1, e1, n in ((4, 30, 34, 52, 8), (-66, -8, -50, 26, 8), (50, -30, 38, -14, 5)):       # seams with thread
        for t in np.linspace(0, 1, n):
            a, e = a0 + (a1 - a0) * t, e0 + (e1 - e0) * t; on(a, e, [(-1.1, -0.16), (1.1, -0.16), (1.1, 0.16), (-1.1, 0.16)] if a1 - a0 < 20 else [(-0.16, -1.1), (0.16, -1.1), (0.16, 1.1), (-0.16, 1.1)], "#4a2f6a", 0.5)
    on(-3, 0, disc(2.0, 12, 1.5), "#6ab85a", 1.4); [on(-3, 0, disc(0.42, 8, x=s * 0.8, y=-0.5), "#3a5a3a", 1.7) for s in (-1, 1)]                                       # nose
    for i in range(15):                                                      # what is left of his hair
        a = math.radians(-70 + 10 * i); b = S(a * 0.85, math.radians(64 + 10 * math.cos(a)), -0.6); d = unit((b - c) + np.array([4 * math.sin(i * 2.3), 6, 0])); k.far(tube_([b, b + d * 4.2, b + d * 7.4 + np.array([1.6 * math.sin(i * 1.7), -0.4, 0])], 1.8, 0.25, 5), "#a05ae0" if i % 2 else "#8a48cc", 1.1)
    e = np.array(sky.EAR3); n = unit(np.array([44.0, 6, 375]) - e); u = unit(np.cross(UP, n)); v = np.cross(n, u); on3 = lambda pts, col, off, en=1.0, glow=False: (k.glow if glow else k.far)(flat3([e + u * -x + v * y + n * off for x, y in pts], n), col, en)                                                          # noqa: E731
    on3(disc(10.6, 22, 12.4), "#7cc26a", 0.0, 1.05); on3(disc(8.8, 20, 10.6), "#a8e68a", 0.5, 1.1); on3(disc(6.4, 18, 8.0, -0.9, 0.3), "#ff9aa8", 0.9, 1.05); on3(disc(3.7, 16, 4.4, -1.5, -0.8), "#8a2a58", 1.2); on3(disc(2.2, 12, 2.7, -1.5, -0.8), "#2a1038", 1.4); k.halo(e + n * 2.0 + u * 1.5 - v * 0.8, 9.0, GLOW, 0.36); k.far(tube_([e - n * 2 + u * 3, e - n * 5 + u * 8], 8.0, 6.5, 8), "#7cc26a"); [on3([(x - 0.18, y - 1.0), (x + 0.18, y - 1.0), (x + 0.18, y + 1.0), (x - 0.18, y + 1.0)], "#4a2f6a", 1.3) for x, y in ((8.8, 5.5), (9.6, 1.8), (9.5, -2.0))]
    b = S(math.radians(-104), math.radians(8), 1.5); k.far(mf.sphere(6.6, 10, 7).scale(0.5, 1.15, 1).move(*b), "#7cc26a")
    for s in (-1, 1):                                                        # and his hands hold on to the wall
        for i in range(4):
            a = s * (31 + 5.7 * i); p = lambda r, y: np.array([C10_[0] + r * math.sin(math.radians(a)), y, C10_[1] + r * math.cos(math.radians(a))])               # noqa: E731,B023
            y0 = Y0 + DY * ROWS + 4.6; f = (0.95, 1.12, 1.06, 0.86)[i]; k.far(tube_([p(66, y0 - 6), p(63.4, y0 + 1.6 * f), p(59.6, y0 + 3.4 * f), p(55.8, y0 + 1.6), p(54.0, y0 - 2.2 * f), p(53.8, y0 - 6.4 * f)], 2.9, 2.35, 9), ("#8fd86a", "#84cc64", "#c08af0" if s < 0 else "#ffb070", "#9ae078")[i], 1.05); k.far(mf.sphere(2.38, 9, 6).move(*p(53.8, y0 - 6.4 * f)), ("#8fd86a", "#84cc64", "#c08af0" if s < 0 else "#ffb070", "#9ae078")[i], 1.05)
            q = p(51.35, y0 - 6.0 * f); n_ = unit(np.array([C10_[0] - q[0], 4.0, C10_[1] - q[2]])); u_ = unit(np.cross(UP, n_)); v_ = np.cross(n_, u_); k.far(flat3([q + u_ * x + v_ * y for x, y in disc(1.35, 10, 1.75)], n_), "#fff0d8", 1.15); [k.far(flat3([p(57.6, y0 + 3.3 * f)] * 0 + [p(56.6, y0 + 2.9 * f + 0.0) + u_ * x_ + UP * y_ for x_, y_ in ((-0.9, 0.1), (0.9, 0.1), (0.9, 0.4), (-0.9, 0.4))], n_), "#4a2f6a", 1.0)]
    k.haze["10"] = keep


def storm(k):
    """Weather with an opinion."""
    e = np.array([44, 1.7, 372.0])
    for i, (a, b, w, c, r) in enumerate(((345, 60, 60, "#4a3a8c", "#8a6ae0"), (40, 48, 46, "#3f3480", "#7a5ad0"), (80, 40, 50, "#4a3a8c", "#a05ad0"), (120, 52, 46, "#3a3078", "#7a5ad0"), (300, 44, 46, "#3f3480", "#8a6ae0"), (260, 38, 50, "#4a3a8c", "#a05ad0"), (220, 54, 44, "#3a3078", "#7a5ad0"), (170, 40, 40, "#3f3480", "#8a6ae0"), (20, 78, 44, "#54409a", "#a07af0"))):
        t7.cloud(k, e, a, b, 86 - i * 0.7 if 90 < a < 270 else 108 - i, w, c, r, i)
    def bolt(a, e0, e1, seed, R=100 - 6):
        g = np.random.default_rng(seed); n = 8; q = [e + (R if not 90 < a < 270 else 80) * np.array(dirs(a + (g.uniform(-3.2, 3.2) if 0 < i < n else 0), e0 + (e1 - e0) * i / n)) for i in range(n + 1)]; k.glow(tube_(q, 0.75, 0.2, 4), "#fff6c8", 1.3); [k.halo(p, 9, "#c8b0ff", 0.16) for p in q[1::3]]; m = q[4]; k.glow(tube_([m, m + (q[5] - m) * 1.2 + [3, -2, 0], m + (q[6] - m) + [8, -5, 0]], 0.36, 0.1, 4), "#fff6c8", 1.3)
    bolt(296, 42, 15, 3); bolt(66, 42, 16, 5); bolt(208, 50, 22, 8)


# =============================================================================================== 11
def d11(k):
    k.into("11"); PK, BN, WX = "#ff8a90", "#fff0d8", "#ffb43a"; shell11 = sky.shell11
    H = lambda x, z: (9.53 - 1.6 * math.exp(-((z - 319) / 5.0) ** 2)) * math.sqrt(max(0.0, 1.06 - ((x - 137) / (float(shell11(z)) + 0.4)) ** 2)) ** 0.8      # noqa: E731
    for i, z in enumerate((303.0, 307.6, 312.2, 316.8, 321.4, 326.0, 330.6, 335.2)):                     # folds
        w = float(shell11(z)); q = [(137 + s_ * (w - 0.10), y, z) for s_, y in ((-1, 0.0), (-1, 1.3))]; q += [(137 + x, max(2.0, H(137 + x, z) - 0.05), z + 0.25 * math.sin(3 * x)) for x in np.linspace(-w * 0.97, w * 0.97, 13)]; q += [(137 + w - 0.10, 1.3, z), (137 + w - 0.10, 0.0, z)]; k.T("cloth" if False else "velvet", tube_(q, 0.34, 0.34, 6), ("#ffb8d0", "#ffc8c0")[i % 2])
    # the drum, tight as a drum
    with k.here(137.0, 300.12, 0, 3.7):
        k.skin(mf.extrude_xy([(3.1 * math.cos(a), 3.1 * math.sin(a)) for a in np.arange(26) * TAU / 26], 0.12).move(0, 0, 0.12), ("panel" if False else "plaster", "#fff0d8")); k.T("velvet", tube_([(3.25 * math.cos(a), 3.25 * math.sin(a), 0.2) for a in np.linspace(0, TAU, 27)], 0.24, 0.24, 6), "#e0607a"); [k.T("wood", rod((3.05 * math.cos(a), 3.05 * math.sin(a), 0.26), (3.55 * math.cos(a), 3.55 * math.sin(a), 0.16), 0.05), "#8a3a5a") for a in np.arange(20) * TAU / 20]; [k.P(flat3([(r * math.cos(a), r * math.sin(a), 0.250) for a in np.arange(24) * TAU / 24] , (0, 0, 1)), col) for r, col in ()]; k.halo((0, 0, 0.6), 4.2, "#ffd0a0", 0.20); k.lamp((0, 0.6, 2.4), "#d8b0ff", 22, 9)
        [k.glow(tube_([(r * math.cos(a), r * math.sin(a), 0.27) for a in np.linspace(0, TAU, 25)], 0.05, 0.05, 4), "#ff9a7a", 0.9) for r in (1.0, 1.9)]
    # wax, with wicks: somebody made it cozy
    for i, (x, z, s) in enumerate(((131.6, 304.0, 1.0), (142.6, 306.4, 1.15), (132.0, 311.0, 0.85), (141.9, 313.2, 1.0), (132.7, 321.4, 0.9), (141.3, 322.6, 1.1), (131.8, 329.6, 1.1), (142.3, 331.0, 0.95))):
        y = 0.0 if z < 314 else 1.8 if z > 320.4 else 0.9; h = 1.0 * s; k.T("trim" if False else "mustard", mf.lathe([(0.62 * s, 0), (0.56 * s, h * 0.35), (0.40 * s, h * 0.55), (0.38 * s, h * 0.95), (0.30 * s, h), (0.05, h * 0.92)], 9).move(x, y - 0.05, z), WX); [k.P(octa((x + 0.42 * s * math.cos(a), y + h * (0.35 + 0.1 * (j % 3)), z + 0.42 * s * math.sin(a)), 0.13 * s, 0.24 * s), "#ffc85a") for j, a in enumerate(np.arange(6) * TAU / 6)]; k.T("black", rod((x, y + h * 0.9, z), (x + 0.02, y + h + 0.12, z), 0.02)); k.glow(octa((x, y + h + 0.28, z), 0.085, 0.19), "#fff0a0", 1.35); k.halo((x, y + h + 0.26, z), 0.85, "#ffc050", 0.40); k.lamp((x, y + h + 0.5, z), "#ffc878", 9, 7); k.block((x, y + h / 2, z), (0.9 * s, h, 0.9 * s), "wax")
    # he lived here: a rug, a chair, a lamp, records, a picture of better days
    k.skin(flat3([(131.9, 0.02, 306.8), (134.6, 0.02, 306.8), (134.6, 0.02, 309.6), (131.9, 0.02, 309.6)], (0, 1, 0)), ("carpet", "#5a8ae0")); t7.sofa(k, 132.2, 308.2, 90, 1.9, "#3a9a8a")
    with k.here(132.2, 306.4, 60, 0):
        k.T("brass", mf.cylinder(0.20, 0.05, 10)); k.T("brass", mf.cylinder(0.03, 1.7, 6)); k.T("cloth", mf.lathe([(0.36, 1.55), (0.20, 1.98)], 10, cap_ends=False), "#ffb0c8"); k.glow(mf.sphere(0.11, 8, 5).move(0, 1.68, 0), "#fff0b0", 1.3); k.lamp((0, 1.5, 0.3), "#ffd090", 7, 5); k.halo((0, 1.72, 0), 0.7, "#ffd080", 0.35)
    with k.here(142.0, 309.6, 270, 0):                                       # his record player plays one record
        k.T("wood", mf.box(1.0, 0.72, 0.6, 0.04), "#8a4ab0"); k.block((0, 0.4, 0), (1.0, 0.8, 0.6), "wood cabinet"); k.T("black", mf.cylinder(0.26, 0.03, 16).move(-0.1, 0.74, 0)); k.T("red", mf.cylinder(0.09, 0.035, 10).move(-0.1, 0.74, 0), GLOW); k.T("brass", mf.lathe([(0.03, 0), (0.05, 0.25), (0.14, 0.48), (0.38, 0.70), (0.34, 0.70), (0.05, 0.40)], 10).rotate(x=35).move(0.30, 0.78, -0.1), "#ffcf5a"); [k.T("black", mf.box(0.04, 0.32, 0.32).rotate(z=8 * (j % 3)).move(-0.36 + 0.09 * j, 0.10, 0.34), ("#ff7ab0", "#5ae0c0", "#ffc04a")[j % 3]) for j in range(6)]
    with k.here(130.75, 308.4, 90, 2.35, pitch=-8):
        k.T("brass", mf.box(1.5, 1.1, 0.08).move(0, -0.55, 0.32), "#ffd890"); k.glow(flat3([(-0.66, -0.46, 0.37), (0.66, -0.46, 0.37), (0.66, 0.46, 0.37), (-0.66, 0.46, 0.37)], (0, 0, 1)), "#5a4ab0", 0.9); [(k.glow(tube_([(e * 0.28 + 0.16 * math.sin(5 * u), -0.46 + 0.62 * u, 0.40) for u in np.linspace(0, 1, 6)], 0.07, 0.09, 6), col, 0.95), k.glow(mf.sphere(0.13, 8, 6).move(e * 0.28 + 0.16 * math.sin(5), 0.20, 0.42), col, 1.0), [k.glow(octa((e * 0.28 + 0.16 * math.sin(5) + q * 0.05, 0.23, 0.55), 0.022), "#2a1238") for q in (-1, 1)]) for e, col in ((-1, "#ffb0b8"), (1, "#ffd0a0"))]; k.glow(flat3([(0, 0.02, 0.41), (0.09, 0.14, 0.41), (0.05, 0.20, 0.41), (0, 0.15, 0.41), (-0.05, 0.20, 0.41), (-0.09, 0.14, 0.41)], (0, 0, 1)), "#ff4a6a")
    # where he is stuck: the hole his tail comes out of
    with k.here(137.0, 314.0, 180, 0):
        k.T("velvet", mf.lathe([(1.95, 0.0), (1.90, 0.9), (1.55, 1.8), (0.9, 2.35), (0.0, 2.5)], 12).scale(1, 1, 0.72).move(0, 0, -1.25), "#ff8a96"); [k.T("velvet", tube_([(r * math.cos(a), 1.1 + r * math.sin(a), 0.12 + o) for a in np.linspace(0, TAU, 15)], t, t, 6), col) for r, o, t, col in ((0.86, 0.02, 0.24, "#e0506a"), (1.12, -0.10, 0.20, "#ff9aa0"))]; k.B("dark", mf.cylinder(0.80, 0.05, 14).rotate(x=90).move(0, 1.1, 0.12)); k.block((0, 1.1, -1.15), (3.2, 2.2, 2.0), "flesh plug"); k.halo((0, 1.1, 0.5), 1.8, GLOW, 0.30); k.lamp((0, 1.3, 1.3), "#a8ff5a", 9, 5)
    # stairs of bone left and right of it
    for i in range(7):
        t = (i + 0.5) / 7; z = 314.2 + 6.2 * t; y = 1.8 * float(pk.smoothstep(0, 1, t)) if False else 1.8 * (z - 314) / 6.4
        for e in (-1, 1):
            a = 137 + e * 1.95; b = 137 + e * (float(shell11(z)) - 0.45); k.T("white", mf.box(abs(b - a), 0.13, 0.62, 0.05).rotate(y=e * 3 * (i % 2)).move((a + b) / 2, y - 0.03, z), BN); [k.T("white", mf.sphere(0.17, 7, 5).move(b - e * 0.02, y + 0.06, z + q), BN) for q in (-0.18, 0.18)]
    # hammer, anvil, stirrup: as big as a tree, overhead
    k.T("white", tube_([(133.2, 7.2, 323.6), (135.0, 7.4, 324.0), (136.9, 7.0, 324.6), (138.2, 6.7, 325.2)], 0.62, 0.30, 8), BN); k.T("white", mf.sphere(0.95, 10, 7).move(133.0, 7.1, 323.5), BN); k.T("white", tube_([(133.4, 7.8, 323.6), (133.9, 9.0, 323.8)], 0.30, 0.22, 7), BN); k.T("white", mf.sphere(0.82, 10, 7).move(138.6, 6.6, 325.4), BN); k.T("white", tube_([(138.7, 6.9, 325.5), (140.3, 7.9, 326.3), (141.2, 8.4, 326.6)], 0.42, 0.24, 7), BN)
    k.T("white", tube_([(139.0, 6.3, 325.6), (139.6, 5.4, 327.0), (140.6, 5.1, 328.6)], 0.22, 0.16, 6), BN); k.T("white", tube_([(138.5, 6.2, 325.8), (138.3, 5.3, 327.4), (139.2, 5.0, 329.4)], 0.22, 0.16, 6), BN); k.T("white", mf.box(2.0, 0.24, 0.8, 0.08).rotate(y=-30).move(139.9, 4.85, 329.1), BN); [k.cable(p, q, 0, 0.05, "#ffb0a8") for p, q in (((133.0, 7.9, 323.5), (132.4, 8.8, 323.0)), ((141.0, 8.2, 326.6), (141.4, 7.6, 328.6)))]
    k.lamp((137, 5.0, 323.0), "#ffd8c8", 16, 10); k.lamp((137, 4.6, 331.5), "#ffd8a0", 16, 9)
    # hair at the door; everybody over forty knows it
    g = np.random.default_rng(4)
    for i in range(30):
        a = g.uniform(-0.5, math.pi + 0.5); p = np.array([137 + 4.75 * math.cos(a), 5.06 + 3.2 * math.sin(a), 339.7]); d = unit(np.array([-math.cos(a), -math.sin(a) * 0.8, g.uniform(-1.0, 0.2)])); L = g.uniform(0.5, 1.15); k.T("black", tube_([p, p + d * L * 0.5 + [0, 0.06, 0], p + d * L + [g.uniform(-0.2, 0.2), -0.12, g.uniform(-0.2, 0.1)]], 0.045, 0.012, 4), "#8a5ad0")
    k.T("velvet", tube_([(137 + 5.04 * math.cos(a), 5.06 + 3.54 * math.sin(a), 339.75) for a in np.linspace(0, TAU, 27)], 0.36, 0.36, 7), "#ffa89a")
    morning(k)


def morning(k):
    """What one sees from his ear: the stadium 26 m below, in the first sun."""
    k.into("11"); c, y = (137.0, 409.0), sky.DEEP11; e = np.array([137, 3.4, 334.0]); G = lambda m, col, en=1.0: k.far(m, col, en)                       # noqa: E731
    k.glow(round_(e + 150 * np.array(sky.dirs(4, 7.5)), e, 10), "#fffbe0", 1.2); [k.glow(round_(e + (151 + i) * np.array(sky.dirs(4, 7.5)), e, r), col) for i, (r, col) in enumerate(((15, "#fff0b0"), (23, "#ffe094"), (34, "#ffd488")))]
    [t7.cloud(k, (137, 3.4, 336), a, b, 146 - i, w, col, rim, i) for i, (a, b, w, col, rim) in enumerate(((336, 15, 60, "#ff9aa0", "#ffe0a0"), (28, 18, 56, "#f08ab0", "#ffd8a0"), (12, 30, 60, "#c88ac8", "#ffc0b0"), (346, 38, 50, "#b088d0", "#f0b0c0")))]
    H = t7.hill(k, (137, 336), 142, (-6, 10), "#c87a94", -70, 70, 44, seed=6, y=-40); t7.hill(k, (137, 336), 128, (-16, -2), "#a8708e", -80, 80, 44, seed=13, y=-40)
    grid(k, 137 + np.array([-78, -60, -45, -30, 30, 45, 60, 78.0]), np.array([344.0, 356, 370, 384, 399, 414, 429, 444, 458]), lambda x, z: y - 0.4 + 0.02 * abs(x - 137), lambda i, j: ("#9ab060", "#b8a068", "#8aa868", "#c0a878")[(i * 2 + j) % 4])
    g = np.random.default_rng(2)
    for i in range(26):                                                      # the town, asleep under its roofs
        a = g.uniform(-62, 62); r = g.uniform(98, 122); x, z = 137 + r * math.sin(math.radians(a)), 336 + r * math.cos(math.radians(a))
        if math.dist((x, z), c) < 62:
            continue
        w, h = g.uniform(3.5, 6), g.uniform(3, 6); b = y + 0.4; G(mf.box(w, h, w).rotate(y=a).move(x, b, z), ("#c88aa0", "#8aa0c8", "#d0a878", "#a890c8")[i % 4]); G(mf.cone(w * 0.85, h * 0.7, 4).rotate(y=45 + a).move(x, b + h, z), ("#8a4a7a", "#5a5a9a")[i % 2])
    tiers(k, c, -180, 180, y, cols=("#b888c0", "#a87ab8"), riser="#d8708a", n=40)
    for i in range(40):
        a, b = 9.0 * i, 9.0 * (i + 1); p, q = [np.array([c[0] + 58 * math.sin(math.radians(v)), y, c[1] + 58 * math.cos(math.radians(v))]) for v in (a, b)]; t = Y0 + DY * ROWS
        for n_ in (1, -1):
            nn = np.array([c[0] - p[0], 0, c[1] - p[2]]) * n_; k.far(flat3([p + UP * 0, q + UP * 0, q + UP * (t + 2.4), p + UP * (t + 2.4)], nn), "#c08aa8" if i % 2 else "#b47ca4")
        (i % 2) or (k.far(rod(p + UP * (t + 2.2), p + UP * (t + 6.0), 0.1, 4), "#fff0e0"), k.far(flat3([p + UP * (t + 5.9), p + UP * (t + 4.5), p + UP * (t + 5.2) + [2.6, 0, 0]], (0, 0, -1)), ("#ffb04a", "#5ae0c0", "#ff6aa8", "#a88aff")[i // 2 % 4], 1.2))
    n = 40; A = np.arange(n) * TAU / n
    for j in range(10):                                                      # the pitch in stripes
        a, b = -40 + 8 * j, -32 + 8 * j; X = lambda t: math.sqrt(max(0.0, 40.2 ** 2 - t * t)); m = np.linspace(a, b, 4); pts = [(c[0] - X(t), y + 0.1, c[1] + t) for t in m] + [(c[0] + X(t), y + 0.1, c[1] + t) for t in m[::-1]]; pts = [q for i, q in enumerate(pts) if i == 0 or math.dist(q, pts[i - 1]) > 1e-3]; (math.dist(pts[0], pts[-1]) < 1e-3) and pts.pop(); k.far(flat3(pts, (0, 1, 0)), "#8ad05a" if j % 2 else "#7ac050")
    k.glow(mf.lathe([(8.0, 0), (8.4, 0)], 30).move(c[0], y + 0.2, c[1]), "#f8ffe0", 0.95); k.glow(mf.box(79, 0.04, 0.4).move(c[0], y + 0.16, c[1]), "#f8ffe0", 0.95)
    for a in (-52, 52, -128, 128):
        x, z = c[0] + 60 * math.sin(math.radians(a)), c[1] + 60 * math.cos(math.radians(a)); (z < 470) and mast(k, x, z, (a + 180) % 360, 26.0, y, "#ffe8c0")
    # the last hole, DOUG's lantern (he himself comes from the show)
    x, z = 148.0, 404.0; k.far(mf.plane(2.4, 3.6).move(x, y + 0.24, z), "#4a2f4a"); [k.far(octa((x + 2.2 * math.cos(a), y + 0.3, z + 2.6 * math.sin(a)), 0.6, 0.4), ("#8a5a6a", "#9a6a74")[i % 2]) for i, a in enumerate(np.arange(10) * TAU / 10)]; k.far(mf.cone(1.7, 1.5, 8).move(x + 3.6, y + 0.1, z + 1.0), "#8a5a6a"); k.glow(octa((x - 2.2, y + 1.2, z - 1.2), 0.3, 0.42), "#ffd070", 1.3); k.halo((x - 2.2, y + 1.2, z - 1.2), 2.2, "#ffc060", 0.4)
    # asleep / awake: two parts in the same places, the show shows one of them
    for key, q in (("cs", 0), ("ca", 1)):
        k.into(key); stand_crowd(k, c, -180, 180, y, q=q, seed=q + 3, dim=(1.0, 0.95, 0.92), rows=range(0, ROWS, 1) if q else range(ROWS))


def build(k):
    d08(k); d09(k); d10(k); d11(k)
