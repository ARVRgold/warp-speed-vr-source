"""build_floor7_dress2 - DEAD ON TOUR: what stands in the rooms 05 to 07: salon, mall, pipe. (01 to 04: _dress; 08 to 11: _dress3.)"""
import math

import numpy as np

import pitkit as pk
from pitkit import mf, octa, rgb, rod, unit
import build_floor7_sky as sky
import build_floor7_things as t7
from build_floor7_sky import painted, round_
from build_floor7_things import GLOW, GRAB, coffin, crowd, flat3, pumpkin, tube_

TAU = 2 * math.pi


def sheet(k, pts, color, al):
    """A thin veil of light or a pane: corners and how much of it one sees at each."""
    P = np.array(pts, float); n = unit(np.cross(P[1] - P[0], P[2] - P[0])); m = mf.Mesh(P, np.array([(0, i, i + 1) for i in range(1, len(P) - 1)]), np.tile(n, (len(P), 1)), np.zeros((len(P), 2))); m.C[:, :3] = np.float32(rgb(color)); m.C[:, 3] = np.float32(al); k.beams.append(k._in(m) if k.M is not None else m)


def shine(k, x, y, z, w, h, color="#dff4ff", a=0.10):
    """What one sees of a sheet of glass: two slanted stripes (in front of a wall that looks along +z)."""
    for u, v in ((-0.36, 0.13), (-0.10, 0.05)):
        sheet(k, [(x + w * u, y, z), (x + w * (u + v), y, z), (x + w * (u + v + 0.26), y + h, z), (x + w * (u + 0.26), y + h, z)], color, [a, a, a, a])


def arc(c, r, a0, a1, n, plane="xy"):
    a = np.radians(np.linspace(a0, a1, n + 1)); q = np.zeros((n + 1, 3)); i, j = {"xy": (0, 1), "xz": (0, 2), "zy": (2, 1)}[plane]; q[:, i] = r * np.cos(a); q[:, j] = r * np.sin(a); return [np.asarray(c, float) + v for v in q]


def bones(k, x, z, yaw=0.0, y=0.0, pose="stand", tint="#f4ecd8", hat=None, arms=(20, 20), lean=0.0):
    """Somebody who has waited for a long time."""
    sit = pose == "sit"; hip = 0.50 if sit else 0.92; T = lambda m, c=tint: k.T("white", m, c)                       # noqa: E731
    with k.here(x, z, yaw, y, roll=lean):
        T(mf.box(0.30, 0.13, 0.16, 0.03).move(0, hip - 0.05, 0)); T(rod((0, hip, -0.02), (0, hip + 0.56, 0.0), 0.030)); [T(tube_(arc((0, hip + 0.22 + 0.105 * i, 0.02), (0.13, 0.16, 0.16)[i], 200, 520, 7, "xz"), 0.022, 0.022, 4)) for i in range(3)]; T(rod((-0.19, hip + 0.53, 0), (0.19, hip + 0.53, 0), 0.026))
        hy = hip + 0.80; T(mf.sphere(0.155, 9, 7).move(0, hy, 0.02)); T(mf.box(0.17, 0.08, 0.15, 0.02).move(0, hy - 0.20, 0.06)); [k.B("dark", mf.sphere(0.042, 6, 4).move(e * 0.062, hy + 0.01, 0.145)) for e in (-1, 1)]; k.B("dark", mf.box(0.12, 0.018, 0.01).move(0, hy - 0.125, 0.14))
        for e, a in zip((-1, 1), arms):
            s = np.array([e * 0.19, hip + 0.53, 0]); el = s + [e * 0.10, -0.24, 0.10]; a = math.radians(a); hd = el + 0.27 * np.array([-e * 0.25, math.sin(a), math.cos(a)]); T(rod(s, el, 0.021)); T(rod(el, hd, 0.018)); T(octa(hd, 0.045)); kn = np.array([e * 0.11, hip - 0.02, 0.42]) if sit else np.array([e * 0.11, 0.48, 0.04]); T(rod((e * 0.09, hip - 0.02, 0), kn, 0.025)); T(rod(kn, (e * 0.12, 0.06, 0.46 if sit else 0.0), 0.021)); T(mf.box(0.08, 0.06, 0.22, 0.02).move(e * 0.12, 0.0, 0.52 if sit else 0.05))
        if hat == "top":
            k.T("black", mf.cylinder(0.20, 0.03, 10).move(0, hy + 0.10, 0)); k.T("black", mf.cylinder(0.125, 0.22, 10).move(0, hy + 0.12, 0)); k.T("velvet", mf.cylinder(0.13, 0.05, 10).move(0, hy + 0.14, 0), "#c0305a")
        elif hat == "wig":
            wig(k, 0, hy + 0.03, 0.0, 1, "#ff8a2a", stand=False)
        elif hat == "cap":
            k.T("cloth", mf.sphere(0.165, 9, 5).move(0, hy + 0.05, 0.0), "#3a7ac0"); k.T("cloth", mf.box(0.20, 0.02, 0.18).move(0, hy + 0.08, 0.20), "#2a5a9a")
        return hy


def wig(k, x, y, z, kind=0, c="#ff5fa8", stand=True):
    """Hair without anybody."""
    if stand:
        k.T("white", mf.lathe([(0.09, 0), (0.05, 0.05), (0.05, 0.14), (0.11, 0.20), (0.125, 0.30), (0.06, 0.40)], 8).move(x, y, z), "#fff0e2"); y = y + 0.32
    if kind == 0:                                                            # a tower
        [k.P(mf.lathe([(0.10, 0), (0.19 - 0.025 * i, 0.06), (0.17 - 0.025 * i, 0.13), (0.06, 0.16)], 9).move(x + 0.02 * (i % 2), y - 0.06 + 0.13 * i, z), rgb(c) * (1.0 if i % 2 else 0.82)) for i in range(4)]
    elif kind == 1:                                                          # a cloud of curls
        [k.P(octa((x + 0.15 * math.cos(a) * math.cos(b), y + 0.06 + 0.14 * math.sin(b), z - 0.02 + 0.15 * math.sin(a) * math.cos(b)), 0.095), rgb(c) * (1.0 if (i + j) % 2 else 0.80)) for j, b in enumerate((0.0, 0.8, 1.5)) for i, a in enumerate(np.arange((7, 5, 1)[j]) * TAU / (7, 5, 1)[j])]
    elif kind == 2:                                                          # spikes
        k.P(mf.sphere(0.145, 8, 5).move(x, y + 0.02, z), rgb(c) * 0.8); [k.P(mf.cone(0.05, 0.26, 5).rotate(z=-t).move(x + 0.10 * math.sin(math.radians(t)), y + 0.08 + 0.08 * math.cos(math.radians(t)), z), c) for t in (-75, -45, -15, 15, 45, 75)]
    else:                                                                    # long and sad
        k.P(mf.sphere(0.16, 9, 6).move(x, y + 0.02, z - 0.02), c); [k.P(tube_([(x + e * 0.12, y + 0.06, z), (x + e * 0.17, y - 0.12, z + 0.02), (x + e * 0.14, y - 0.34, z + 0.03)], 0.06, 0.02, 5), rgb(c) * 0.85) for e in (-1, 1)]


# =============================================================================================== 05
def d05(k):
    k.into("05"); PK, MT, GO = "#ff5fa8", "#5ae0c0", "#ffd890"
    for i, x in enumerate(sky.MIRRORS):                                      # the mirrors: a frame with bulbs, a shelf, a chair
        with k.here(x, 172.5, 180, 0):
            [k.T("brass", mf.box(0.12, 1.84, 0.10).move(e * 1.26, 0.93, 0.05), GO) for e in (-1, 1)]; [k.T("brass", mf.box(2.64, 0.12, 0.10).move(0, y, 0.05), GO) for y in (0.93, 2.65)]; k.T("brass", mf.extrude_xy([(0.6 * math.cos(a), 0.34 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], 0.09).move(0, 2.76, 0.05), GO)
            for e in (-1, 1):
                [k.glow(octa((e * 1.26, 1.15 + 0.29 * j, 0.14), 0.052), "#fff2c8", 1.3) for j in range(6)]; k.halo((e * 1.26, 1.85, 0.16), 0.62, "#ffe0a0", 0.26)
            k.T("white", mf.box(2.5, 0.07, 0.42).move(0, 0.90, 0.22), "#fff0f6"); k.T("wood", mf.box(2.3, 0.22, 0.34).move(0, 0.68, 0.19), "#e0508a"); k.block((0, 0.80, 0.22), (2.5, 0.32, 0.42), "wood shelf"); shine(k, 0, 1.05, 0.015, 2.4, 1.6, a=0.14)
            g = np.random.default_rng(i + 3)
            for j in range(7):                                               # creams, sprays, something in a jar
                a = -1.05 + 0.35 * j + g.uniform(-0.05, 0.05); h = g.uniform(0.12, 0.26)
                if abs(a - (0.55, -0.6, 0.6)[i]) > 0.24:
                    k.T("sea", mf.lathe([(0.055, 0), (0.055, h * 0.7), (0.022, h * 0.82), (0.022, h)], 7).move(a, 0.97, 0.18 + g.uniform(-0.05, 0.08)), (PK, MT, "#ffc04a", "#8a5ae0", "#ff7a4a")[int(g.integers(0, 5))])
            wig(k, (0.55, -0.6, 0.6)[i], 0.97, 0.20, (0, 2, 1)[i], ("#8a5ae0", "#5ae0c0", "#ff8a2a")[i])
        with k.here(x, 170.9, (8, -14, 20)[i], 0):                           # the chair
            k.T("steel", mf.cylinder(0.34, 0.05, 12)); k.T("steel", mf.cylinder(0.07, 0.42, 8)); k.T("velvet", mf.box(0.66, 0.16, 0.62, 0.05).move(0, 0.42, 0), "#e0407a"); k.T("velvet", mf.box(0.62, 0.72, 0.15, 0.05).rotate(x=-8).move(0, 0.56, -0.30), "#e0407a"); [k.T("steel", mf.box(0.07, 0.06, 0.50).move(e * 0.38, 0.78, 0.0)) for e in (-1, 1)]; [k.T("velvet", mf.box(0.10, 0.07, 0.40, 0.02).move(e * 0.38, 0.83, 0.0), "#8a2a5a") for e in (-1, 1)]; k.T("velvet", mf.box(0.30, 0.18, 0.12, 0.04).move(0, 1.30, -0.40), "#8a2a5a"); k.block((0, 0.5, -0.05), (0.8, 1.0, 0.75), "wood chair")
    k.mirrors.append(("05", 172.5, lambda c: c[:, 2] < 172.05))
    # south wall: the dryers are props; behind them pictures, between them small tables
    for i, (x, cell, w, h) in enumerate(((11.3, "hairdo", 0.0, 0.0), (13.3, "hairdo", 1.15, 1.15), (15.1, "poster:2", 0.80, 1.35), (16.9, "hairdo", 1.15, 1.15), (19.6, "poster:1", 0.90, 1.55))):
        if w:
            k.poster(cell, (x, 2.10, 163.56), (0, 0, 1), w, h, (-3, 2, 4, -2, 3)[i], "brass")
    for x in (13.3, 15.1, 16.9):
        with k.here(x, 163.95, 0, 0):
            k.T("white", mf.cylinder(0.24, 0.05, 10).move(0, 0.62, 0), "#fff0f6"); k.T("steel", mf.cylinder(0.04, 0.62, 6)); k.T("steel", mf.cylinder(0.16, 0.03, 9)); [k.P(mf.box(0.26, 0.02, 0.20).rotate(y=20 * j).move(0, 0.67 + 0.022 * j, 0), (PK, MT, "#ffc04a")[j]) for j in range(3)]
    # who has been waiting here
    with k.here(10.15, 164.05, 0, 0):
        k.T("velvet", mf.box(1.0, 0.44, 0.56, 0.06), "#3a9a8a"); k.T("velvet", mf.box(1.0, 0.98, 0.18, 0.06).move(0, 0.02, -0.28), "#3a9a8a"); k.block((0, 0.45, -0.05), (1.0, 0.9, 0.62), "wood bench")
    hy = bones(k, 10.15, 164.12, 12, 0, "sit", arms=(35, 35), hat="wig")
    with k.here(10.15, 164.12, 12, 0):                                       # a magazine, and a beard down to the floor
        [k.P(mf.box(0.24, 0.32, 0.012).rotate(x=-25, y=e * 24).move(e * 0.11, 0.86, 0.40), c) for e, c in ((-1, "#fff6e2"), (1, "#ffb0c8"))]; k.P(tube_([(0, hy - 0.16, 0.13), (0.02, hy - 0.42, 0.24), (0.03, 0.55, 0.50), (0.05, 0.28, 0.62), (0.18, 0.05, 0.72), (0.42, 0.04, 0.70)], 0.075, 0.025, 6), "#e8e4f4")
    k.paint("cobweb", (9.56, 2.75, 163.98), (1, 0, 0), 0.9)
    # the till, the shelf with everybody's hair
    with k.here(10.2, 171.4, 135, 0):
        k.counter(1.7, 1.05, 0.55, ("tiles", "#ff6fae"), ("tin", "#fff0f6")); k.boxed(0.42, 0.34, 0.34, "radio", -0.35, 1.05, 0, tint=(1.2, 0.8, 1.0)); k.T("brass", mf.lathe([(0.11, 0), (0.10, 0.04), (0.015, 0.09)], 9).move(0.42, 1.05, 0.06), GO); wig(k, 0.05, 1.05, -0.05, 3, "#c0305a")
    with k.here(23.5, 165.6, 270, 0):
        [k.T("white", mf.box(3.0, 0.05, 0.34).move(0, y, 0.18), "#fff0f6") for y in (1.10, 1.72, 2.34)]; [k.T("brass", mf.box(0.05, 1.40, 0.30).move(e * 1.45, 1.05, 0.17), GO) for e in (-1, 1)]; k.block((0, 1.75, 0.18), (3.0, 1.35, 0.34), "wood shelf"); [wig(k, -1.1 + 0.73 * i + 0.1 * (j % 2), (1.15, 1.77, 2.39)[j], 0.18, (i + 2 * j) % 4 if j < 2 else (1, 3)[i % 2], (PK, "#8a5ae0", "#ffc04a", MT, "#ff7a4a", "#4a7ae0")[(i * 2 + j) % 6], stand=True) for j in range(2) for i in range(4)]; k.card("bottles", (0, 0.55, 0.0), (0, 0, 1), 2.8, 1.0, off=0.03) if False else None
        k.lamp((0, 2.7, 0.9), "#ffe0c0", 4, 4)
    with k.here(23.5, 170.0, 270, 0):                                        # the way out: its frame shines
        [k.neon([(e * 1.36, 0.1, 0), (e * 1.36, 2.72, 0)], MT, 2.0, 5) for e in (-1, 1)]; k.neon([(-1.36, 2.72, 0), (1.36, 2.72, 0)], MT, 3.0, 5)
    with k.here(9.5, 169.6, 90, 0):                                          # over the till: scissors
        from build_floor7_dress import neon_shape
        neon_shape(k, "scissors", 0, 2.15, 0.62, PK, power=6)
    with k.here(9.5, 166.0, 90, 0):
        [k.T("wood", mf.box(0.16, 2.7, 0.12).move(e * 1.20, 0, 0.06), "#fff0f6") for e in (-1, 1)]; k.T("wood", mf.box(2.6, 0.18, 0.14).move(0, 2.66, 0.07), "#fff0f6")
    # lamps: pink globes on the left, mint on the right
    for x, z, c in ((12.6, 167.6, "#ff9ac8"), (16.4, 167.6, "#ffd0b0"), (20.2, 167.6, "#ffc0e0")):
        k.T("brass", rod((x, 3.38, z), (x, 2.86, z), 0.018), GO); k.glow(mf.sphere(0.19, 10, 7).move(x, 2.72, z), c, 1.15); k.halo((x, 2.72, z), 0.75, c, 0.32); k.lamp((x, 2.60, z), c, 13, 8)
    [k.lamp((x, 1.9, z), "#5affc4", 6, 4) for x, z in ((11.6, 164.6), (15.6, 164.6), (12.0, 171.4), (16.0, 171.4), (20.6, 164.8), (20.6, 171.4))]      # mint up the walls
    [k.T("tin", mf.box(0.14, 0.10, 9.0).move(x, 3.30, 168), "#ffd0e0") for x in (14.5, 18.3)]; k.B("dark", mf.cylinder(0.10, 0.012, 9).move(16.0, 0.0, 168.4)); [k.P(octa((13.0 + 1.35 * i + 0.3 * math.sin(i * 5), 0.03, 169.6 + 0.45 * math.sin(i * 3.1)), 0.10 + 0.03 * (i % 3), 0.03), (PK, "#8a5ae0", "#ff8a2a", MT)[i % 4]) for i in range(6)]          # cut hair


# =============================================================================================== 06
def palm(k, x, z, h=3.2, s=0):
    """Mall greenery; it died of the music."""
    with k.here(x, z, s * 50, 0):
        k.T("tiles" if False else "red", mf.lathe([(0.62, 0), (0.78, 0.62), (0.70, 0.66), (0.60, 0.55)], 8, smooth=False), "#ff8a4a"); k.B("dark", mf.disc(0.62, 8).move(0, 0.55, 0)); k.P(tube_([(0, 0.5, 0), (0.12, h * 0.5, 0.05), (0.05, h, -0.05)], 0.12, 0.08, 6), "#b88a5a"); g = np.random.default_rng(s)
        for i in range(7):
            a = i * TAU / 7 + g.uniform(-0.2, 0.2); d = np.array([math.cos(a), 0, math.sin(a)]); u = np.array([-d[2], 0, d[0]]); q = [np.array([0.05, h, -0.05]) + d * r + [0, y, 0] for r, y in ((0, 0), (0.55, 0.18), (1.05, -0.25), (1.25, -0.95))]; w = (0.05, 0.20, 0.16, 0.02)
            for j in range(3):
                n = unit(np.cross(q[j + 1] - q[j], u)); n = n if n[1] > 0 or j == 2 else -n; k.P(flat3([q[j] - u * w[j], q[j] + u * w[j], q[j + 1] + u * w[j + 1], q[j + 1] - u * w[j + 1]], n), ("#c8a050", "#a87a40")[i % 2]); k.P(flat3([q[j] - u * w[j], q[j] + u * w[j], q[j + 1] + u * w[j + 1], q[j + 1] - u * w[j + 1]], -n), "#8a6038")
        k.block((0, 0.5, 0), (1.4, 1.0, 1.4), "stone pot")


SHOPC = ("#ff9a4a", "#5ae0c8", "#ffb84a", "#b88aff", "#8ae89a", "#ff8ac0", "#7ab8ff", "#ff8a5a")


def d06(k):
    from build_floor7_dress import neon_shape
    k.into("06"); OR, IC, NV = "#ff6a3a", "#bff0ff", "#2f3f80"
    # the roof: flat lids left and right, glass between them on iron ribs
    for x0, x1 in ((24, 31), (57, 64)):
        k.skin(flat3([(x0, 12.5, 142), (x1, 12.5, 142), (x1, 12.5, 194), (x0, 12.5, 194)], (0, -1, 0)), ("tin", "#5a6ab8")); [k.T("tin", mf.box(0.22, 0.30, 52).move(x, 12.22, 168), "#8a9ae0") for x in (x0 + 2.3, x0 + 4.7)]
    for e in (-1, 1):                                                        # nobody and nothing leaves through the glass
        k.block((44 + e * 16.6, 12.72, 168), (7.6, 0.4, 53), "metal roof")
        with k.here(44 + e * 6.5, 168, 0, 15.42, roll=-e * math.degrees(math.atan2(5.5, 13))):
            k.block((0, 0, 0), (14.6, 0.36, 53), "glass roof")
    roof = lambda x: 18.0 - 5.5 * abs(x - 44) / 13                            # noqa: E731
    for i, z in enumerate(np.linspace(142.2, 193.8, 11)):
        for e in (-1, 1):
            k.T("iron", mf.beam((44 + e * 13, 12.5, z), (44, 18.0, z), 0.22, 0.30), "#6a78c0")
        if i % 2 == 0:
            k.T("iron", rod((31, 12.6, z), (57, 12.6, z), 0.07), "#6a78c0"); k.T("iron", rod((44, 12.6, z), (44, 18, z), 0.06), "#6a78c0"); [k.T("iron", rod((44 + e * 6.5, 12.6, z), (44, 18, z), 0.05), "#6a78c0") for e in (-1, 1)]
    [k.T("iron", mf.box(0.16, 0.18, 52).move(x, roof(x) - 0.1, 168), "#6a78c0") for x in (31, 35.3, 39.6, 44, 48.4, 52.7, 57)]
    e = np.array([44, 1.7, 168.0]); k.glow(round_(e + 90 * np.array(sky.dirs(20, 56)), e, 13), "#3a7a94"); t7.card_at(k, "moon", e, 20, 56, 88, 19, 19); t7.stars(k, e, 86, 60, 30, 9, (20, 56, 12)); [t7.cloud(k, e, a, b, 85, w, "#2f6f88", "#5aa8b8", i) for i, (a, b, w) in enumerate(((75, 48, 30), (310, 60, 26), (200, 52, 34)))]
    for i, (x, y) in enumerate(((37.0, 142.05), (51.0, 142.05), (37.0, 193.95), (51.0, 193.95))):          # light falls in long beams
        pass
    # ice: a ring, a middle, somebody's foot
    def ring(rx, rz, w, c, y=0.012, n=48, a0=0.0, a1=360.0, m=(44.0, 168.0)):
        a = np.radians(np.linspace(a0, a1, n + 1)); O = np.stack([m[0] + rx * np.sin(a), np.full(n + 1, y), m[1] + rz * np.cos(a)], 1); I_ = np.stack([m[0] + (rx - w) * np.sin(a), np.full(n + 1, y), m[1] + (rz - w) * np.cos(a)], 1); P = np.concatenate([O, I_]); T = [q for i in range(n) for q in ((i, i + n + 2, i + 1), (i, i + n + 1, i + n + 2))]; T = np.array(T); t = P[T[0]]; T = T if np.cross(t[1] - t[0], t[2] - t[0])[1] > 0 else T[:, ::-1]; k.glow(mf.Mesh(P, T, np.tile([0, 1.0, 0], (len(P), 1)), np.zeros((len(P), 2))), c, 0.86)
    ring(16.6, 21.6, 0.34, OR); ring(4.4, 4.4, 0.22, "#3a8ae0"); ring(16.0, 21.0, 0.10, "#ffb0a0"); [k.glow(mf.plane(32.4, 0.16).move(44, 0.013, z), "#3a8ae0", 0.86) for z in (160.4, 175.6)]; k.glow(mf.plane(33.0, 0.26).move(44, 0.013, 168), OR, 0.86)
    foot = [(-1.05, -2.2), (-0.55, -2.75), (0.35, -2.7), (0.85, -2.1), (0.70, -0.9), (0.85, 0.3), (1.35, 1.25), (1.15, 1.9), (0.2, 2.1), (-0.8, 1.8), (-1.2, 1.0), (-0.95, -0.2)]; q = lambda P_: flat3([(44 + a, 0.016, 168 + b) for a, b in P_], (0, 1, 0)); k.P(q(foot), "#ff9a7a")                                                               # noqa: E731
    for i, (a, b, r) in enumerate(((-0.95, 2.35, 0.46), (-0.05, 2.62, 0.36), (0.55, 2.52, 0.31), (1.05, 2.25, 0.27), (1.42, 1.86, 0.23))):
        k.P(q([(a + r * math.sin(t), b + r * math.cos(t)) for t in np.arange(10) * TAU / 10]), "#ffb090"); k.P(flat3([(44 + a + r * 0.55 * math.sin(t), 0.020, 168 + b + 0.1 + r * 0.45 * math.cos(t)) for t in np.arange(8) * TAU / 8], (0, 1, 0)), "#c0305a")
    [k.P(flat3([(44 + a + 0.16 * math.sin(t), 0.021, 168 + 0.5 + 0.26 * math.cos(t)) for t in np.arange(8) * TAU / 8], (0, 1, 0)), "#3a1f4a") for a in (-0.4, 0.45)]; k.P(flat3([(44 - 0.75, 0.021, 167.3), (44 - 0.3, 0.021, 166.85), (44.35, 0.021, 166.85), (44.8, 0.021, 167.3), (44.35, 0.021, 167.05), (44 - 0.3, 0.021, 167.05)], (0, 1, 0)), "#3a1f4a")
    g = np.random.default_rng(6)
    for i in range(16):                                                      # what skates leave behind
        a, r = g.uniform(0, 360), g.uniform(5, 15); m = (44 + r * math.sin(a), 168 + r * math.cos(a)); ring(2.6, 2.6, 0.05, "#e8fbff", 0.010, 7, a * 30 % 360, a * 30 % 360 + g.uniform(60, 130), m)
    # the boards round the rink: cover
    for i, (x, z) in enumerate(sky.COVER6):
        with k.here(x, z, 0 if i not in (2, 3) else 90, 0):
            w = 2.8; k.T("white", mf.box(w, 1.06, 0.30, 0.03), "#f8f4ff"); k.T("mustard", mf.box(w + 0.02, 0.20, 0.34).move(0, 0.06, 0), OR); k.T("wood", mf.box(w + 0.10, 0.12, 0.42, 0.03).move(0, 1.04, 0), "#3a5ac0"); [k.P(flat3([(e * (-0.9 + 0.62 * j) + a_, y_, e * 0.156) for a_, y_ in ((-0.16, 0.42), (0.10, 0.42), (0.26, 0.88), (0.0, 0.88))], (0, 0, e)), (OR, "#3a8ae0")[j % 2]) for j in range(4) for e in (-1, 1)]; k.block((0, 0.6, 0), (w, 1.2, 0.36), "wood boards")
    [k.lamp((x, 3.4, z), "#a8dcff", 14, 10) for x, z in ((28.0, 173.6), (28.0, 162.4))]                        # no black shadow behind the pillars at the way in
    # ten shops
    for i, (x, z, yaw) in enumerate(sky.SHOPS):
        c = SHOPC[i % 8]
        with k.here(x, z, yaw, 0):
            k.card("shop:%d" % (i % 8), (0, 0.35 + 1.65, -2.58), (0, 0, 1), 5.5, 3.3, off=0.02); [k.T("tin", mf.box(0.26, 3.75, 0.26).move(e_ * 2.95, 0, 0.06), "#fff0d8") for e_ in (-1, 1)]; k.T("tin", mf.box(6.2, 0.30, 0.34).move(0, 3.66, 0.08), "#fff0d8"); k.T("tin", mf.box(6.2, 0.36, 0.40).move(0, 0.0, 0.10), c); k.lamp((0, 3.0, -1.1), c, 16, 7.5); k.lamp((0, 2.6, 1.6), c, 13, 9); k.light_beam((0, 1.9, 0.2), (0, 0.06, 4.2), 2.3, 3.0, c, 0.13); t7.awning(k, 0, 4.55, 6.0, ((c, "#fff0d8") if i % 2 else ("#fff0d8", c)), 0.9, 0.5, 10); neon_shape(k, ("mug", "bone", "hat", "note", "eye", "scissors", "coffin", "worm", "foot", "bone")[i], 0.0, 6.9, 1.7, ("#ff5fa8", "#5affd8", "#ffb04a", "#7dff8a")[i % 4], power=16, z=0.16); shine(k, 0, 0.35, 0.10, 5.6, 3.3, a=0.09)
            k.block((0, 0.18, 0.10), (6.2, 0.36, 0.40), "metal sill")
        s, co = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); p = lambda a, d: (x + co * a + s * d, z - s * a + co * d)                       # noqa: E731,B023
        crowd(k, p(2.7, -1.95), p(-2.7, -1.95), 0.36, 1.75, 0, 0.13 * i); k.into("p%d" % (i + 1))
        with k.here(x, z, yaw, 0):                                           # faces flat against the pane
            [k.card("press:%d" % ((i + j) % 2), (e_ * 1.40, 0.35 + 1.05, -0.14 - 0.02 * j), (0, 0, 1), 2.75, 2.1, off=0.0) for j, e_ in enumerate((-1, 1))]
        k.into("06")
    # his box: size a hundred and something
    with k.here(44.0, 141.0, 0, 0):
        k.T("red", mf.box(5.4, 1.35, 1.7, 0.04).move(0, 0.05, -0.2), "#ff8a4a"); k.T("red", mf.box(5.7, 0.55, 0.12).rotate(x=-24).move(0, 1.36, -1.15), "#e0503a"); [k.P(mf.box(1.0, 0.26, 0.9).rotate(y=12 * j, x=6 * (j - 2)).move(-2.0 + j, 1.24 + 0.05 * (j % 2), -0.15), "#fff6f0") for j in range(5)]; k.card("bus" if False else "hairdo", (0, 0.75, 0.66), (0, 0, 1), 1.1, 1.1, off=0.02); [k.T("white", tube_([(e_ * 1.6, 1.3, 0.4), (e_ * 1.9, 0.9, 0.8), (e_ * 2.2, 0.35, 0.82), (e_ * 1.7, 0.05, 1.0)], 0.06, 0.05), "#fff0a0") for e_ in (-1, 1)]; k.block((0, 0.72, -0.2), (5.4, 1.4, 1.7), "wood box"); k.lamp((0, 3.0, 0.6), "#ffb070", 14, 7)
        k.T("tin", mf.box(7.6, 0.30, 0.34).move(0, 3.70, 1.08), "#fff0d8"); [k.T("tin", mf.box(0.28, 3.8, 0.28).move(e_ * 3.65, 0, 1.06), "#fff0d8") for e_ in (-1, 1)]
    for z, yaw in ((142.05, 0), (193.95, 180)):                              # two big signs under the gables
        with k.here(44, z, yaw, 0):
            neon_shape(k, "foot", 0, 10.6 if yaw else 9.6, 4.4, "#ff6a5a" if yaw else "#5affd8", power=42, z=0.3); k.halo((0, 10.0, 0.6), 6.0, "#ff6a5a" if yaw else "#5affd8", 0.22)
    for x, z in ((31, 150), (57, 150), (31, 186), (57, 186)):                # what carries the roof
        k.pillar(x, z, 12.4, 0.55, ("tin", "#fff0d8"), sides=10, cap=None, base=0.75); [k.glow(mf.torus(0.60, 0.05, 12, 5).move(x, y, z), c, 1.15) for y, c in ((3.2, OR), (5.4, "#5affd8"), (7.6, OR), (9.8, "#5affd8"))]; k.lamp((x, 3.4, z + (1.5 if z < 168 else -1.5)), "#ff9a5a", 14, 9)
    for x, z, yaw in ((64, 157, 270), (64, 179, 270), (64, 168, 270), (44, 194, 180), (39.6, 142, 0), (48.4, 142, 0), (24, 160.6, 90), (24, 176, 90), (28, 193.9, 180), (60, 193.9, 180), (28, 142.1, 0), (60, 142.1, 0)):    # warm light runs up the walls between the shops
        with k.here(x, z, yaw, 0):
            y = 5.0 if (x, z) == (44, 194) else 4.0; k.T("brass", mf.lathe([(0.10, -0.26), (0.34, 0.16), (0.30, 0.16), (0.0, -0.1)], 8).move(0, y, 0.34), GRAB if False else "#ffd890"); k.glow(mf.disc(0.29, 8).move(0, y + 0.13, 0.34), "#ffe0a0", 1.3); k.lamp((0, y + 0.5, 1.1), "#ff8a4a", 26, 9); k.light_beam((0, y + 0.15, 0.36), (0, y + 4.2, 0.5), 0.26, 1.5, "#ffa05a", 0.24)
    # and above it all, on four ropes: his other skate
    with k.here(44, 168, 32, 9.2):
        o = [(-2.3, 0.0), (2.5, 0.0), (2.75, 0.55), (2.3, 1.15), (0.9, 1.55), (0.35, 2.3), (0.45, 3.7), (-1.9, 3.9), (-2.1, 2.2), (-2.45, 1.0)]; k.T("red", mf.extrude_xy(o, 1.35).move(0, 0.55, 0), "#ff6a8a"); k.T("white", mf.box(5.3, 0.36, 1.55, 0.05).move(0.1, 0.30, 0), "#fff6f0"); k.T("white", mf.box(2.6, 0.40, 1.55, 0.08).move(-0.75, 4.15, 0), "#fff6f0")
        [k.T("white", rod((0.55 - 0.12 * j, 2.2 + 0.42 * j, e_ * 0.74), (0.55 - 0.12 * j - 0.9, 2.35 + 0.42 * j, e_ * 0.74), 0.07), "#ffe06a") for j in range(4) for e_ in (-1, 1)]; [k.T("steel", mf.cylinder(0.52, 0.34, 12).rotate(x=90).move(a, -0.24, e_ * 0.62), "#5ac8ff") for a in (-1.55, 1.75) for e_ in (-1, 1)]; [k.glow(mf.cylinder(0.24, 0.38, 10).rotate(x=90).move(a, -0.24, e_ * 0.62), "#c8f8ff", 1.2) for a in (-1.55, 1.75) for e_ in (-1, 1)]; [k.cable((a, 4.4, b), (a * 1.7, 8.0 - 0.36 * abs(a), b * 3), 0, 0.035) for a in (-1.8, 0.3) for b in (-0.6, 0.6)]; k.halo((0, 1.8, 0), 4.0, "#ff9ab0", 0.16)
    k.lamp((44, 6.6, 168), "#ffc0c8", 40, 9, (44, 14, 168), 70)
    # skates to rent, green that is brown, somebody who took a rest
    with k.here(24.9, 163.0, 90, 0):
        k.counter(3.0, 1.12, 0.75, ("tiles", "#ffb060"), ("tin", "#fff0d8")); [(k.T("leather", mf.box(0.16, 0.24, 0.30, 0.03).move(-1.1 + 0.44 * j, 1.20, 0.05), (OR, "#fff6f0", "#3a8ae0")[j % 3]), k.T("leather", mf.box(0.15, 0.13, 0.16, 0.03).move(-1.1 + 0.44 * j, 1.20, 0.24), (OR, "#fff6f0", "#3a8ae0")[j % 3]), [k.T("steel", mf.cylinder(0.045, 0.14, 6).rotate(z=90).move(-1.03 + 0.44 * j, 1.16, w_)) for w_ in (-0.05, 0.24)]) for j in range(6)]
    [palm(k, x, z, 3.0 + 0.3 * (i % 3), i) for i, (x, z) in enumerate(((27.6, 147.6), (60.4, 147.6), (60.4, 188.4), (27.6, 188.4), (25.6, 159.0), (62.2, 168.0 - 1.9)))]; bones(k, 26.6, 158.6, 70, 0, "sit", hat="cap") if False else None
    for x, z, yaw in ((61.6, 171.2, 270), (38.4, 191.8, 180)):
        t7.bench(k, x, z, yaw, 2.0, "#e08a5a")
    bones(k, 61.45, 171.6, 262, 0, "sit", hat="cap", arms=(10, 60)); k.paint("cobweb", (24.06, 4.9, 171.4), (1, 0, 0), 1.3)
    # THE CHAIN GUITAR's stand (the guitar is a prop)
    with k.here(44.0, 187.4, 180, 0):
        k.T("black", mf.cylinder(0.95, 0.34, 12), "#c0305a"); k.T("brass", mf.torus(0.95, 0.05, 14, 5).move(0, 0.34, 0), GRAB); k.T("steel", mf.cylinder(0.05, 0.62, 6).move(0, 0.34, -0.12)); [k.T("steel", rod((e_ * 0.05, 0.92, -0.12), (e_ * 0.26, 1.06, 0.10), 0.03)) for e_ in (-1, 1)]; k.block((0, 0.18, 0), (1.7, 0.36, 1.7), "wood stand"); [k.boxed(0.95, 0.80, 0.5, "grille", e_ * 1.75, 0.0, -0.5, ry=-e_ * 18) for e_ in (-1, 1)]; [k.block((e_ * 1.75, 0.4, -0.5), (0.95, 0.8, 0.5), "wood amp") for e_ in (-1, 1)]; k.light_beam((0, 9.0, 0.6), (0, 0.34, 0), 0.25, 1.15, "#ffe08a", 0.26); k.lamp((0, 6.5, 0.6), "#ffe08a", 60, 9, (0, 0, 0), 22); k.halo((0, 1.2, 0.2), 1.5, "#ffd86a", 0.22)
    with k.here(44.0, 194.0, 180, 0):                                        # the way down
        [k.T("tin", mf.box(0.30, 3.3, 0.30).move(e_ * 1.5, 0, 0.10), "#7dff6a") for e_ in (-1, 1)]; k.T("tin", mf.box(3.4, 0.40, 0.34).move(0, 3.05, 0.12), "#7dff6a"); k.lamp((0, 2.4, 1.6), "#a8ff6a", 14, 7); [k.glow(octa((-1.3 + 0.52 * j, 3.25, 0.33), 0.07), "#e8ffb0", 1.3) for j in range(6)]
    # lamps like icicles, high up
    for x in (35.5, 52.5):
        for z in (152.0, 168.0, 184.0):
            k.cable((x, roof(x) - 0.2, z), (x, 10.3, z), 0, 0.025); k.T("tin", mf.cylinder(0.55, 0.16, 10).move(x, 10.2, z), "#8a9ae0"); [k.glow(mf.cone(0.10, h_, 6).rotate(x=180).move(x + 0.36 * math.sin(t), 10.2, z + 0.36 * math.cos(t)), "#c8f4ff", 1.15) for t, h_ in zip(np.arange(6) * TAU / 6, (0.9, 0.6, 1.1, 0.7, 1.0, 0.55))]; k.halo((x, 9.8, z), 1.7, "#a8ecff", 0.34); k.lamp((x, 9.3, z), "#b0ecff", 105, 20)
    [k.fog(44 + a, 168 + b, 7, 9, 0.35, "#d8f8ff", 0.20, 14, i) for i, (a, b) in enumerate(((-9, -10), (9, 8), (-8, 13), (9, -13)))]


# =============================================================================================== 07
def d07(k):
    k.into("07"); LM, VI = "#b8ff3a", "#a05aff"; g = np.random.default_rng(7); Z = np.arange(194.6, 234.5, 1.33)
    # what flows here, a hand wide above the floor: slow, green, proud
    U = np.array([-1, -0.72, -0.3, 0.12, 0.5, 0.8, 1.0]); V = np.arange(194.55, 234.5, 0.665); m = len(U); P = np.array([(44 + u * (0.76 + 0.07 * math.sin(v * 1.3 + u)), 0.024, v) for v in V for u in U]); I = np.array([q for i in range(len(V) - 1) for j in range(m - 1) for a in [i * m + j] for q in ((a, a + m, a + m + 1), (a, a + m + 1, a + 1))]); t = P[I[0]]; I = I if np.cross(t[1] - t[0], t[2] - t[0])[1] > 0 else I[:, ::-1]
    w = np.clip(0.5 + 0.30 * np.sin(P[:, 2] * 1.9 + 3.0 * np.sin((P[:, 0] - 44) * 2.4)) + 0.25 * np.sin(P[:, 2] * 0.83 - (P[:, 0] - 44) * 4.0 + 1.0), 0, 1)[:, None]; e_ = (np.abs(np.tile(U, len(V))) > 0.9)[:, None]; k.B("glow", painted(P, I, np.where(e_, rgb("#2f6a1a"), rgb("#5fae1c") * (1 - w ** 2) + rgb("#dcff6a") * w ** 2), np.tile([0, 1.0, 0], (len(P), 1))))
    for e in (-1, 1):
        k.T("iron", mf.box(0.14, 0.09, 40).move(44 + e * 0.92, 0, 214.5), "#8a72c0")
    [k.glow(mf.sphere(r, 8, 5).scale(1, 0.6, 1).move(44 + a, 0.02, z), rgb("#d8ff7a") * 0.95) for a, z, r in ((-0.4, 203.2, 0.13), (0.3, 207.6, 0.16), (0.1, 212.4, 0.10), (-0.35, 216.6, 0.17), (0.4, 221.0, 0.12), (-0.1, 225.6, 0.15), (0.25, 230.4, 0.12))]
    for z in np.arange(199.5, 233.0, 5.05):                                  # ribs
        R = [(x, y) for x, y in [(-2.42, 0.0), (-2.42, 2.25)] + [(-2.42 * math.cos(a), 2.25 + 1.66 * math.sin(a)) for a in np.linspace(0, math.pi, 10)[1:-1]] + [(2.42, 2.25), (2.42, 0.0)]]; [k.T("rust", mf.beam((44 + p[0], p[1], z), (44 + q[0], q[1], z), 0.24, 0.14), "#c88ad8") for p, q in zip(R[:-1], R[1:])]
    for i, z in enumerate(sky.PIPES):                                        # side pipes: a collar, somebody home
        with k.here(41.5 if i % 2 == 0 else 46.5, z, 90 if i % 2 == 0 else 270, 0):
            O = [(-0.92, 0.0), (-0.92, 1.35)] + [(-0.92 * math.cos(a), 1.35 + 0.86 * math.sin(a)) for a in np.linspace(0, math.pi, 8)[1:-1]] + [(0.92, 1.35), (0.92, 0.0)]; [k.T("rust", mf.beam((*p, 0.10), (*q, 0.10), 0.20, 0.22), "#ffa05a") for p, q in zip(O[:-1], O[1:])]; [k.T("brass", octa((p[0] * 1.02, p[1], 0.24), 0.06), "#ffe0a0") for p in O[1:-1:2]]; k.lamp((0, 1.0, -0.8), VI if i % 2 else "#ff8a4a", 7, 5); k.lamp((0, 1.4, 0.7), VI if i % 2 else "#ff9a5a", 6, 5); k.glow(flat3([(-0.42, 0.03, 0.05), (0.42, 0.03, 0.05), (0.26, 0.03, 1.5), (-0.26, 0.03, 1.5)], (0, 1, 0)), rgb(LM) * 0.6); [k.card("press:%d" % (i // 2 % 2), (0, 0.95, -1.45), (0, 0, 1), 1.5, 1.6, off=0.02, tint=(0.75, 0.7, 0.95))]
    for i, z in enumerate((197.4, 202.4, 211.4, 216.0, 220.6, 229.4)):       # tubes; every other one gave up
        x = 44 + (1.25 if i % 2 else -1.25); (k.tube_lamp((x, 3.32, z - 0.7), (x, 3.32, z + 0.7), ("#d8ff8a", "#c08aff", "#ff9ae0")[i // 2], 9.0, 8.0) if i % 2 == 0 else k.T("iron", mf.box(0.10, 0.08, 1.4).move(x, 3.30, z), "#8a72c0"))
    [k.lamp((44, 0.6, z), LM, 4.5, 5.5) for z in (200, 207, 214, 221, 228)]; [k.cable((41.75, 2.55 + 0.12 * j, 194.6), (41.75, 2.45 + 0.12 * j, 234.4), 0.15, 0.03, ("#ff8a4a", "#5ae0c8", "#8a5ae0")[j], 16) for j in range(3)]
    for x, y, z, n, c in ((46.42, 1.45, 202.2, -1, "#ff5a4a"), (41.58, 1.5, 219.8, 1, "#3ac0ff")):         # valves; one wears headphones
        k.T("rust", mf.torus(0.30, 0.045, 14, 6).rotate(z=90).move(x + n * 0.22, y, z), c); [k.T("rust", rod((x + n * 0.22, y - 0.28 * math.cos(a), z - 0.28 * math.sin(a)), (x + n * 0.22, y + 0.28 * math.cos(a), z + 0.28 * math.sin(a)), 0.025), c) for a in (0.3, 1.87)]; k.T("rust", rod((x, y, z), (x + n * 0.24, y, z), 0.05)); k.T("rust", mf.cylinder(0.12, 2.2, 8).move(x + n * 0.02, 0, z), "#8a62b8")
    with k.here(41.80, 219.8, 90, 1.5):
        k.T("black", tube_(arc((0, 0.02, 0.10), 0.40, 200, -20, 8), 0.035, 0.035, 5), "#ff5fa8"); [k.T("black", mf.cylinder(0.13, 0.12, 9).rotate(z=90).move(e * 0.42 + 0.06, -0.14, 0.10), "#ff5fa8") for e in (-1, 1)]
    with k.here(45.75, 199.2, 4, 0):                                         # a boat nobody rows any more
        coffin(k, 2.3, 0.80, 0.42, "#c0506a", lid=False, trim="#ffe0a0"); k.block((0, 0.3, 0), (0.8, 0.6, 2.2), "wood boat"); k.T("wood", rod((-0.2, 0.42, 0.9), (0.35, 0.95, -0.9), 0.03), "#d8a867"); k.T("wood", mf.box(0.20, 0.03, 0.42).move(0.36, 0.95, -1.05), "#d8a867"); k.P(mf.sphere(0.16, 8, 5).move(0, 0.52, 0.45), "#ff7ab8"); k.P(mf.sphere(0.10, 8, 5).move(0, 0.70, 0.53), "#ff7ab8"); k.P(mf.cone(0.045, 0.10, 5).rotate(x=90).move(0, 0.69, 0.61), "#ff8a2a"); [k.B("dark", octa((e * 0.05, 0.73, 0.60), 0.018)) for e in (-1, 1)]                           # a duck, pink: not for grabbing
    [k.P(tube_([(x, 3.95 - 0.35 * abs(x - 44), z), (x + 0.04, 3.55 - 0.35 * abs(x - 44), z), (x, 3.1 - 0.35 * abs(x - 44), z + 0.03)], 0.09, 0.02, 5), "#9ae04a") for x, z in ((43.2, 201.0), (45.0, 206.4), (44.4, 210.2), (42.9, 215.0), (45.2, 219.0), (43.6, 224.6), (44.9, 228.4))]                     # slime that hangs
    k.paint("worm", (46.44, 1.55, 211.6), (-1, 0, 0), 1.2); k.paint("handmark", (41.55, 1.5, 201.6), (1, 0, 0), 0.5); k.paint("rot", (46.44, 1.5, 224.6), (-1, 0, 0), 1.0)
    # the end: a ladder, and the moon through a manhole
    [k.T("steel", rod((44 + e * 0.30, 0.0, 234.24), (44 + e * 0.30, 3.9, 234.24), 0.035), GRAB) for e in (-1, 1)]; [k.T("steel", rod((43.7, y, 234.24), (44.3, y, 234.24), 0.028), GRAB) for y in np.arange(0.35, 3.8, 0.36)]; k.block((44, 2.0, 234.3), (0.8, 4.0, 0.2), "metal ladder"); k.glow(mf.disc(0.62, 14).flip().move(44, 3.965, 232.0), "#e8f4ff", 1.25); k.T("iron", mf.torus(0.66, 0.07, 16, 5).move(44, 3.93, 232.0), "#8a72c0"); k.light_beam((44, 3.95, 232.0), (44, 0.05, 232.3), 0.55, 1.25, "#d8ecff", 0.36); k.lamp((44, 3.7, 232.1), "#d0e4ff", 42, 9, (44, 0, 232.2), 48); k.lamp((44, 2.0, 231.4), "#b8d0ff", 7, 6); k.halo((44, 3.8, 232.0), 1.3, "#e0f0ff", 0.4)
    [k.fog(44, z, 2.2, 3.6, 0.40, "#c8ff9a", 0.24, 12, i) for i, z in enumerate((198, 205, 212, 219, 226))]


def build(k):
    d05(k); d06(k); d07(k)
