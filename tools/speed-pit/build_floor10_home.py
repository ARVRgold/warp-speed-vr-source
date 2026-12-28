"""build_floor10_home - what stands in the garage, once, at its true size (meters, origin in the middle of the floor, x east, y up, z north; walls at 4.5,
ceiling at 3.4). The same things are drawn twice: at normal size in the first and the last room, and 56 times as big round all the others."""
import math
from contextlib import contextmanager

import numpy as np

from coat_ink import smooth
from pitkit import frame, mf, rgb, rod, translate, unit

FIVE = ("#ff5a4a", "#ffb42a", "#3ae08a", "#4aa8ff", "#c86aff")
AMP, TABLE, KIT, BULB = (-0.357, 0.143, 4.036), (1.107, 3.68), (-1.554, 3.93), (0.643, 2.286, 0.857)


class Pen(object):
    """Draws things in a frame that can be moved and turned. fine: 1 = seen from one meter, .6 = the size of a hill, far away."""
    fine, lift = 1.0, 0

    def n(self, q):
        return q if self.fine == 1.0 else max(3 if q < 5 else 4 if q < 8 else 6, int(round(q * self.fine)))

    def tor(self, R, r, seg, side, arc=360.0):
        return mf.torus(R, r, self.n(seg), self.n(side) if self.fine == 1.0 else 4, arc)

    def __init__(self):
        self.M, self.name = np.eye(4), ""

    @contextmanager
    def at(self, x=0.0, y=0.0, z=0.0, yaw=0.0, pitch=0.0, roll=0.0, s=1.0):
        old = self.M; self.M = old @ translate(x, y, z) @ mf.rot_euler(pitch, yaw, roll) @ np.diag([s, s, s, 1.0])
        try:
            yield self
        finally:
            self.M = old

    def P(self, mesh, color, style="plain"):
        self.ink(mesh.transform(self.M), color, style)

    def glow(self, mesh, color, e=1.0):
        self.shine(mesh.transform(self.M), color, e)

    def pic(self, cell, c, n, w, h, up=(0, 1, 0), spin=0.0, tint=1.0):
        R = self.M[:3, :3]; k = float(np.linalg.norm(R[:, 0])); self.card(cell, R @ np.asarray(c, float) + self.M[:3, 3], unit(R @ np.asarray(n, float)), w * k, h * k, R @ np.asarray(up, float), spin, tint)

    # ---- short words
    def box(self, w, h, d, x=0.0, y=0.0, z=0.0, color="#ffffff", bevel=0.0, yaw=0.0, pitch=0.0, roll=0.0, style="plain"):
        m = mf.box(w, h, d, bevel); m = m.rotate(x=pitch, y=yaw, z=roll) if yaw or pitch or roll else m; self.P(m.move(x, y, z), color, style)

    def rod(self, a, b, r, color, n=6):
        self.P(mf.tube(np.array([a, b], float), r, self.n(n)), color)

    def wire(self, pts, r, color, n=5, samples=4):
        self.P(mf.tube(mf.catmull_rom(np.asarray(pts, float), samples if self.fine == 1.0 else max(2, samples // 2)), r, self.n(n)), color)

    def turn(self, rows, seg, color, x=0.0, y=0.0, z=0.0, pitch=0.0, yaw=0.0, roll=0.0, glow=0.0):
        m = mf.lathe(rows, self.n(seg)); m = m.rotate(x=pitch, y=yaw, z=roll) if pitch or yaw or roll else m; m = m.move(x, y, z); self.glow(m, color, glow) if glow else self.P(m, color)

    def cyl(self, r, h, seg, color, x=0.0, y=0.0, z=0.0, pitch=0.0, yaw=0.0, roll=0.0):
        m = mf.cylinder(r, h, self.n(seg)); m = m.rotate(x=pitch, y=yaw, z=roll) if pitch or yaw or roll else m; self.P(m.move(x, y, z), color)

    def leaf(self, pts, widths, color, up=(0, 1, 0)):
        """A bent strip, seen from both sides."""
        P = np.asarray(pts, float); d = np.gradient(P, axis=0); s = np.cross(d, up); s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9); w = np.asarray(widths, float)[:, None] / 2; Q = np.stack([P - s * w, P + s * w], 1).reshape(-1, 3); n = len(P)
        I = np.array([t for i in range(n - 1) for b in [2 * i] for t in ((b, b + 1, b + 3), (b, b + 3, b + 2))]); m = mf.Mesh(Q, np.concatenate([I, I[:, ::-1] + len(Q)]) if False else I); self.glow(mf.concat([m, m.copy().flip()]), color, 0.0)


class Near(Pen):
    """Into the room itself: ink, light and shadow of the kit."""
    def __init__(self, k):
        super().__init__(); self.k = k

    def ink(self, m, color, style):
        self.k.inked(m, rgb(color), style)

    def shine(self, m, color, e):
        self.k.B("glow", m) if color is None else self.k.glow(m, color, e) if e >= 0.5 else self.k.inked(m, rgb(color), "plain")

    def card(self, cell, c, n, w, h, up, spin, tint):
        self.k.quad(self.k.sheet_of[cell], c, n, w, h, up, self.k.cells_[cell], np.ones(3) * tint * 0.92, spin)


# =============================================================================================== instruments
_B = [(0.0, -0.23), (0.13, -0.21), (0.172, -0.10), (0.128, 0.01), (0.122, 0.08), (0.158, 0.17), (0.122, 0.222), (0.078, 0.165), (0.036, 0.13), (-0.036, 0.13), (-0.072, 0.18), (-0.104, 0.25), (-0.152, 0.205), (-0.135, 0.09), (-0.125, 0.0), (-0.168, -0.10), (-0.13, -0.21)]


def guitar(p, body, plate="#fff0dc", neck="#d88a4a", L=0.62, strings=6, wide=1.0):
    """Lies along +y, its face looks to +z; the origin is the middle of the body."""
    O = [(float(a) * wide, float(b)) for a, b in smooth(_B, 2 if p.fine == 1.0 else 1)]; p.P(mf.extrude_xy(O, 0.045), body); p.glow(mf.extrude_xy([(a * 0.93, b * 0.94) for a, b in O], 0.004).move(0, 0, 0.0235), tuple(np.minimum(rgb(body) * 1.25 + 0.03, 1.0)), 0.0)
    p.P(mf.extrude_xy([(0.03, 0.11), (0.085, 0.13), (0.105, 0.05), (0.075, -0.05), (0.095, -0.13), (0.02, -0.10), (-0.05, -0.02), (-0.045, 0.10)], 0.006).move(0, 0, 0.028), plate); [p.box(0.085, 0.024, 0.014, 0, y, 0.034, "#2a1a3a") for y in (0.055, -0.02)]; p.box(0.10, 0.022, 0.020, 0, -0.10, 0.036, "#d8e0ff"); [p.cyl(0.013, 0.014, 8, "#ffd21e", x, y, 0.026, pitch=90) for x, y in ((0.085, -0.08), (0.105, -0.125))]
    p.box(0.052, L, 0.024, 0, 0.09, 0.030, neck, style="wood"); [p.box(0.052, 0.005, 0.004, 0, 0.13 + (L - 0.06) * (1 - 0.86 ** i) / (1 - 0.86 ** 9), 0.044, "#fff0dc") for i in range(1, 9 if p.fine == 1.0 else 2)]
    p.P(mf.extrude_xy([(-0.026, 0), (0.026, 0), (0.052, 0.05), (0.036, 0.16), (-0.012, 0.185), (-0.050, 0.13), (-0.044, 0.05)], 0.020).move(0, 0.09 + L, 0.024), body); [p.cyl(0.009, 0.03, 6, "#fff0b0", s * 0.05, 0.13 + L + 0.035 * i, 0.024, roll=-90 * s) for s in (-1, 1) for i in range(3)]
    for i in range(strings if strings < 5 else 3):
        x = -0.017 + 0.034 * i / max(1, (strings if strings < 5 else 3) - 1); p.rod((x, -0.10, 0.050), (x, 0.10 + L, 0.046), 0.0016, "#fff6d8", 3)


def on_stand(p, x, z, yaw, color, s=1.0, **kw):
    with p.at(x, 0, z, yaw):
        [p.rod((e * 0.16, 0, 0.16), (0, 0.34, -0.10), 0.012, "#4a3a6a") for e in (-1, 1)]; p.rod((0, 0, -0.26), (0, 0.62, -0.10), 0.012, "#4a3a6a"); [p.rod((e * 0.10, 0.14, 0.02), (e * 0.10, 0.17, 0.16), 0.012, "#ffd21e") for e in (-1, 1)]
        with p.at(0, 0.39, 0.03, 0, -13, 0, s):
            guitar(p, color, **kw)


def cymbal(p, x, y, z, r, tilt=(8, 0, 6), foot=0.0, color="#ffc23a"):
    with p.at(x, y, z, 0, tilt[0], tilt[2]):
        p.turn([(r, 0.0), (r * 0.62, 0.012), (r * 0.24, 0.022), (r * 0.18, 0.045), (0.0, 0.055)], 16, color); p.turn([(0.0, 0.02), (r * 0.6, 0.008), (r, -0.004)], 16, "#f0a030", glow=0.3); p.turn([(0.012, 0.05), (0.012, 0.085), (0.0, 0.09)], 6, "#e8f0ff")
    p.rod((x, foot, z), (x, y, z), 0.010, "#c8d0f0", 5); [p.rod((x, foot + 0.22, z), (x + 0.17 * math.sin(a), foot, z + 0.17 * math.cos(a)), 0.008, "#c8d0f0", 4) for a in (0.4, 2.5, 4.6)] if y - foot > 0.3 else None


def tub(p, r, h, shell, x, y, z, pitch=0.0, roll=0.0, head="#fff4e4", hoop="#ffd21e", seg=16):
    """A drum: shell, skin, two hoops."""
    with p.at(x, y, z, 0, pitch, roll):
        p.turn([(r, 0), (r, h)], seg, shell); p.P(mf.disc(r * 0.99, p.n(seg)).move(0, h, 0), head); [p.turn([(r, v), (r * 1.05, v), (r * 1.05, v + 0.030), (r, v + 0.030)], seg, hoop) for v in (0.0, h - 0.025)]; [p.box(0.022, h * 0.4, 0.016, math.sin(a) * (r + 0.008), h * 0.3, math.cos(a) * (r + 0.008), "#e8f0ff", yaw=math.degrees(a)) for a in np.arange(6) * math.pi / 3 + 0.3]


def drumkit(p, x, z):
    """The kit on its riser, 1.1 m square, 0.286 high; the mountains of the eighth room."""
    kx, kz = x, z; p.box(1.107, 0.27, 1.107, kx, 0, kz, "#4a5ae0"); p.box(1.12, 0.03, 1.12, kx, 0.258, kz, "#6a7af8"); [p.box(1.03, 0.02, 0.012, kx, v, kz - 0.558, "#ffd21e") for v in (0.06, 0.20)]
    with p.at(kx, 0.286, kz):
        tub(p, 0.232, 0.30, "#ff4a62", 0.03, 0.245, -0.02, pitch=90); p.pic("kick10", (0.03, 0.245, -0.023 + 0.0), (0, 0, -1), 0.44, 0.44)
        with p.at(0.03, 0.245, -0.02, 180):
            pass
        tub(p, 0.15, 0.22, "#ff4a62", -0.33, 0.03, 0.12); tub(p, 0.125, 0.085, "#ffd8b0", 0.32, 0.17, -0.14, hoop="#d8e0ff"); p.rod((0.32, 0, -0.14), (0.32, 0.17, -0.14), 0.012, "#c8d0f0"); [p.rod((0.32, 0.06, -0.14), (0.32 + 0.10 * math.sin(a), 0, -0.14 + 0.10 * math.cos(a)), 0.007, "#c8d0f0", 4) for a in (0.4, 2.5, 4.6)]
        tub(p, 0.105, 0.12, "#ff4a62", -0.10, 0.52, 0.02, pitch=-16); tub(p, 0.095, 0.11, "#ff4a62", 0.15, 0.53, 0.02, pitch=-16)
        cymbal(p, -0.43, 0.66, -0.24, 0.18); cymbal(p, 0.44, 0.70, 0.10, 0.20, (10, 0, -8)); cymbal(p, -0.04, 0.80, 0.36, 0.15, (4, 0, 3)); cymbal(p, 0.46, 0.40, -0.36, 0.13, (0, 0, 0)); cymbal(p, 0.46, 0.43, -0.36, 0.13, (180, 0, 0))
        p.cyl(0.13, 0.05, 12, "#a070ff", 0.02, 0.33, 0.40); p.rod((0.02, 0, 0.40), (0.02, 0.33, 0.40), 0.014, "#c8d0f0"); [p.rod((0.02, 0.12, 0.40), (0.02 + 0.13 * math.sin(a), 0, 0.40 + 0.13 * math.cos(a)), 0.009, "#c8d0f0", 4) for a in (0.9, 3.0, 5.1)]


def amplifier(p, top=True):
    """The amplifier on its case, a smile of light behind the cloth. The ninth room is its top."""
    x, y, z = AMP; p.box(1.464, 0.12, 0.964, x, 0.02, z, "#d8405f", 0.02); [p.cyl(0.03, 0.04, 8, "#2a1a3a", x + a * 0.6, 0.0, z + b * 0.38) for a in (-1, 1) for b in (-1, 1)]; [p.box(0.10, 0.125, 0.10, x + a * 0.69, 0.018, z + b * 0.44, "#ffd070") for a in (-1, 1) for b in (-1, 1)]
    with p.at(x, y, z):
        p.box(1.286, 0.607, 0.93, 0, 0, 0, "#8a52d0"); f = -0.468; p.box(1.22, 0.42, 0.012, 0, 0.035, f, "#2a1240"); p.pic("amp10", (0, 0.245, f - 0.008), (0, 0, -1), 1.16, 0.38, tint=1.0); p.box(1.20, 0.105, 0.016, 0, 0.475, f, "#ffe0a8"); [p.box(1.286, 0.014, 0.02, 0, v, f, "#ffd21e") for v in (0.462, 0.590)]
        for i in range(8):
            p.cyl(0.027, 0.030, 10, "#3a1a4a", -0.44 + 0.105 * i, 0.528, f - 0.006, pitch=-90); p.box(0.006, 0.022, 0.006, -0.44 + 0.105 * i, 0.528, f - 0.037, "#fff0dc", roll=(-40 + 30 * i) % 180)
        p.glow(mf.icosphere(0.022, 1).move(0.50, 0.528, f - 0.02), "#ff5a4a", 1.6); p.cyl(0.03, 0.012, 10, "#d8e0ff", 0.50, 0.528, f - 0.004, pitch=-90); [p.box(0.09, 0.09, 0.09, a * 0.60, b, c * 0.422, "#ffd070", 0.02) for a in (-1, 1) for b in (-0.004, 0.525) for c in (-1, 1)]; [p.pic(q, (s * 0.647, 0.30, 0.02), (s, 0, 0), 0.40, 0.40, spin=e) for s, q, e in ((-1, "st10:0", 8), (1, "st10:1", -6))]
        if top:
            p.wire([(-0.20, 0.607, 0.0), (-0.19, 0.70, 0.0), (0.0, 0.72, 0.0), (0.19, 0.70, 0.0), (0.20, 0.607, 0.0)], 0.022, "#2a1a3a", 6); mug(p, 0.44, 0.607, 0.2)


def mug(p, x, y, z, c="#3ad0c0"):
    p.turn([(0.034, 0), (0.040, 0.004), (0.040, 0.09), (0.034, 0.092), (0.033, 0.02), (0, 0.02)], 14, c, x, y, z); p.P(p.tor(0.026, 0.006, 10, 5, 200).rotate(x=90, z=-100).move(x + 0.044, y + 0.046, z), c); p.P(mf.disc(0.033, 12).move(x, y + 0.075, z), "#6a3a2a")


def keys(p, x, z):
    """A keyboard on crossed legs under the window."""
    with p.at(x, 0, z, 270):
        p.box(1.18, 0.085, 0.32, 0, 0.78, 0, "#f0589a", 0.012); p.pic("keys10", (0, 0.868, 0.065), (0, 1, 0), 1.12, 0.17, up=(0, 0, -1)); [p.cyl(0.013, 0.02, 8, FIVE[i % 5], -0.5 + 0.09 * i, 0.866, -0.10) for i in range(6)]; p.glow(mf.box(0.24, 0.004, 0.07).move(0.34, 0.866, -0.10), "#7dffd0", 1.0)
        for s in (-1, 1):
            p.rod((-0.42, 0.0, s * 0.12), (0.42, 0.78, s * 0.12), 0.018, "#8a80c8"); p.rod((0.42, 0.0, s * 0.12), (-0.42, 0.78, s * 0.12), 0.018, "#8a80c8")


def microphone(p, x, z):
    p.turn([(0.21, 0), (0.21, 0.025), (0.03, 0.04)], 16, "#4a3a6a", x, 0, z); p.rod((x, 0.03, z), (x, 1.46, z), 0.013, "#a8a0e0"); p.cyl(0.022, 0.09, 8, "#ffd21e", x, 0.86, z)
    with p.at(x, 1.47, z, 180, 55):
        p.turn([(0, 0), (0.017, 0.0), (0.024, 0.15), (0.046, 0.165), (0.050, 0.20), (0.040, 0.238), (0, 0.252)], 12, "#e8e0ff"); p.turn([(0.048, 0.160), (0.054, 0.165), (0.054, 0.180), (0.048, 0.185)], 12, "#ff5fae")
    p.wire([(x, 1.44, z - 0.02), (x + 0.05, 1.2, z - 0.05), (x + 0.03, 0.5, z - 0.03), (x + 0.10, 0.02, z - 0.25), (x - 0.4, 0.012, z - 0.4), (x - 0.6, 0.012, z + 0.8), (x - 0.62, 0.2, z + 1.42)], 0.007, "#ff5fae", 4)


def pedal(p, x, z, yaw, c, y=0.0, wah=False):
    with p.at(x, y, z, yaw):
        p.box(0.145, 0.045, 0.20, 0, 0, 0, c, 0.006); p.box(0.135, 0.022, 0.09, 0, 0.040, 0.045, c, 0.004); p.turn([(0.017, 0), (0.017, 0.018), (0, 0.022)], 8, "#f4ecff", 0, 0.044, -0.055); p.glow(mf.icosphere(0.010, 1).move(0, 0.066, 0.078), "#ff5a4a", 1.5); [p.cyl(0.012, 0.018, 7, "#2a1a4a", q, 0.060, 0.042) for q in (-0.042, 0, 0.042)]


# =============================================================================================== furniture
def sofa(p):
    with p.at(-3.96, 0, 0.464, 90):                                          # its back at the wall, looks into the room
        A, B, C = "#ff7038", "#ff9250", "#e05028"
        p.box(2.10, 0.26, 0.92, 0, 0.10, 0.02, C, 0.03); p.box(2.16, 0.80, 0.24, 0, 0.12, -0.38, A, 0.07); [p.box(1.02, 0.17, 0.72, s * 0.52, 0.34, 0.11, B, 0.05) for s in (-1, 1)]; [p.box(0.98, 0.42, 0.18, s * 0.52, 0.50, -0.22, B, 0.06, pitch=-9) for s in (-1, 1)]
        for s in (-1, 1):
            p.box(0.24, 0.42, 0.94, s * 1.16, 0.10, 0.02, A, 0.04); p.cyl(0.135, 0.95, 12, A, s * 1.16, 0.54, -0.455, pitch=90); [p.cyl(0.03, 0.10, 6, "#7a3a2a", s * 1.12, 0, q) for q in (-0.36, 0.40)]
        p.box(0.38, 0.38, 0.13, -0.80, 0.50, 0.02, "#3ad0b8", 0.05, yaw=14, pitch=-24, roll=8); p.box(0.36, 0.36, 0.12, 0.72, 0.50, 0.04, "#ffd21e", 0.05, yaw=-20, pitch=-26, roll=-10)
        p.box(0.62, 0.02, 0.56, 0.36, 0.515, 0.16, "#8a5ae8"); p.box(0.62, 0.26, 0.02, 0.36, 0.27, 0.475, "#8a5ae8"); [p.box(0.035, 0.07, 0.012, 0.09 + 0.09 * i, 0.20, 0.478, "#ffb0e0") for i in range(7)]      # a blanket somebody left


def shelf(p):
    p.box(0.25, 0.045, 3.39, -4.375, 1.064, 0.107, "#ffb85a", style="wood"); [p.P(mf.extrude_xy([(0, 0), (0.20, 0), (0, -0.20)], 0.03).move(-4.5, 1.064, 0.107 + q), "#ffd21e") for q in (-1.5, 0, 1.5)]


def trophies(p):
    for i, z in enumerate(np.linspace(-1.286, 1.536, 9)):
        with p.at(-4.375, 1.109, z, 90):
            p.box(0.16, 0.035, 0.16, 0, 0, 0, ("#7a58c8", "#c84a78")[i % 2], 0.008); p.box(0.11, 0.025, 0.11, 0, 0.034, 0, "#ffd070"); trophy(p, i)


def trophy(p, i):
    """One for each floor, small and simple; the fifth room has the real ones."""
    y = 0.058
    if i == 0:                                                               # an umbrella
        p.rod((0, y, 0), (0, y + 0.20, 0), 0.007, "#fff0dc"); p.turn([(0.095, 0.0), (0.075, 0.035), (0.04, 0.060), (0, 0.072)], 8, "#ff5fae", 0, y + 0.13, 0)
    elif i == 1:                                                             # an axe that is a guitar
        with p.at(0, y + 0.20, 0, 0, 0, 180, 0.42):
            guitar(p, "#ff8a3a")
    elif i == 2:
        p.rod((0, y, 0), (0, y + 0.13, 0), 0.010, "#ffd21e"); p.P(p.tor(0.055, 0.014, 14, 6).rotate(x=90).move(0, y + 0.15, 0), "#7dffd0"); p.turn([(0, 0), (0.03, 0.0), (0, 0.05)], 6, "#ff5fae", 0, y + 0.20, 0)
    elif i == 3:
        p.turn([(0.02, 0), (0.05, 0.05), (0.045, 0.09), (0.075, 0.17), (0.068, 0.17), (0, 0.10)], 12, "#ffc23a", 0, y, 0)
    elif i == 4:                                                             # a hook
        p.wire([(0.0, y, 0), (0.0, y + 0.16, 0), (0.05, y + 0.20, 0), (0.09, y + 0.15, 0), (0.07, y + 0.10, 0)], 0.012, "#c8d8ff", 6); p.turn([(0.028, 0), (0.028, 0.05), (0, 0.06)], 8, "#5ac8ff", 0, y, 0)
    elif i == 5:                                                             # a bow
        p.wire([(0.0, y, 0), (0.07, y + 0.06, 0), (0.085, y + 0.12, 0), (0.07, y + 0.18, 0), (0.0, y + 0.24, 0)], 0.010, "#ff8a5a", 6); p.rod((0, y, 0), (0, y + 0.24, 0), 0.003, "#fff0dc", 3); p.rod((-0.06, y + 0.12, 0), (0.12, y + 0.12, 0), 0.006, "#ffd21e", 4)
    elif i == 6:                                                             # a trumpet
        with p.at(0, y + 0.10, 0, 0, 0, -20):
            p.rod((-0.10, 0, 0), (0.06, 0, 0), 0.009, "#ffd21e"); p.turn([(0.010, 0), (0.016, 0.04), (0.055, 0.08)], 10, "#ffd21e", 0.05, 0, 0, roll=-90); [p.rod((q, 0, 0), (q, 0.05, 0), 0.007, "#fff0dc", 5) for q in (-0.05, -0.02, 0.01)]; p.P(p.tor(0.03, 0.008, 12, 5).rotate(x=90).move(-0.01, -0.03, 0), "#ffd21e")
    elif i == 7:                                                             # a record
        p.cyl(0.085, 0.010, 18, "#3a2a6a", 0, y + 0.10, -0.005, pitch=78); p.cyl(0.030, 0.012, 12, "#ff5a6a", 0, y + 0.10, -0.004, pitch=78)
    else:                                                                    # a star
        p.P(mf.extrude_xy([(0.095 * (1 if j % 2 == 0 else 0.45) * math.sin(j * math.pi / 5), 0.095 * (1 if j % 2 == 0 else 0.45) * math.cos(j * math.pi / 5)) for j in range(10)], 0.03).move(0, y + 0.10, 0), "#ffe14a")


def tank(p, water=True):
    """The fish tank on its cupboard; the fourth room is inside."""
    x, z = -4.036, -2.0; p.box(0.786, 0.62, 1.18, x, 0.06, z, "#a058c0", 0.015, style="wood"); [p.box(0.72, 0.06, 1.10, x, 0, z, "#4a2a6a")]; [p.box(0.016, 0.50, 0.53, x + 0.397, 0.12, z + s * 0.285, "#c070d8") for s in (-1, 1)]; [p.cyl(0.018, 0.03, 8, "#ffd21e", x + 0.40, 0.40, z + s * 0.06, roll=-90) for s in (-1, 1)]
    if water:
        w, h, d = 0.571, 0.43, 0.786; g_ = lambda o, u, v: mf.quad(*(np.asarray(o, float) + a * np.asarray(u, float) + b * np.asarray(v, float) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))))                        # noqa: E731
        for o, u, v, n in (((w / 2, 0, -d / 2), (0, 0, d), (0, h, 0), (1, 0, 0)), ((-w / 2, 0, d / 2), (w, 0, 0), (0, h, 0), (0, 0, 1)), ((-w / 2, 0, -d / 2), (w, 0, 0), (0, h, 0), (0, 0, -1))):
            m = g_(o, u, v); m = m if (m.N.mean(0) @ np.asarray(n, float)) > 0 else m.flip(); t = m.P[:, 1:2] / h; m.C[:, :3] = np.float32(np.array([[0.08, 0.34, 0.62]]) * (1 - t) + np.array([[0.32, 0.95, 0.96]]) * t); p.glow(m.move(x, 0.68, z), None, 1.0)
        p.pic("fish10", (x + w / 2 + 0.004, 0.68 + h * 0.46, z), (1, 0, 0), d * 0.96, h * 0.84)
    p.box(0.60, 0.05, 0.82, x, 0.665, z, "#ff8ac0", 0.01); p.box(0.61, 0.06, 0.83, x, 1.10, z, "#3a4aa8", 0.012); [p.box(0.02, 0.42, 0.02, x + a * 0.285, 0.69, z + b * 0.392, "#c8f0ff") for a in (-1, 1) for b in (-1, 1)]; p.cyl(0.03, 0.16, 8, "#ff8ac0", x - 0.1, 1.15, z + 0.2)


def switch(p):
    x, y, z = TABLE[0], 0.911, 4.5; p.box(0.112, 0.112, 0.030, x, y, z - 0.016, "#f8f4ff", 0.008); p.pic("switch10", (x, y + 0.056, z - 0.032), (0, 0, -1), 0.104, 0.104); p.glow(mf.icosphere(0.012, 1).move(x, y + 0.125, z - 0.03), "#6affa0", 1.8)


def table(p):
    x, z = TABLE; p.box(1.643, 0.045, 1.643, x, 0.705, z, "#12968c"); [p.glow(mf.box(a, 0.006, b).move(x + u, 0.750, z + v), "#e8fff4", 0.35) for a, b, u, v in ((0.018, 1.62, 0, 0), (0.026, 1.643, -0.808, 0), (0.026, 1.643, 0.808, 0), (1.643, 0.026, 0, -0.808))]
    [p.rod((x + s * 0.70, 0, z + q), (x + s * 0.70, 0.705, z + q), 0.026, "#a0a6e8") for s in (-1, 1) for q in (-0.64, 0.5)]; [p.rod((x + s * 0.70, 0.20, z - 0.64), (x + s * 0.70, 0.20, z + 0.5), 0.016, "#a0a6e8") for s in (-1, 1)]


def bat(p, x, y, z, yaw, c, pitch=0.0):
    """A bat for the ball."""
    with p.at(x, y, z, yaw, pitch):
        p.cyl(0.078, 0.012, 18, c, 0, 0, 0); p.cyl(0.076, 0.004, 18, "#d8a060", 0, -0.004, 0); p.box(0.026, 0.024, 0.10, 0, -0.006, -0.115, "#e8b070", 0.004)


def window(p, day=False):
    """Frame, curtains, and what stands on the sill."""
    x = 4.5; z0, z1, y0, y1 = -2.0, 0.714, 0.93, 2.46; m = (z0 + z1) / 2; W = "#f0e8ff"
    [p.box(0.10, y1 - y0 + 0.16, 0.10 if z != m else 0.06, x, y0 - 0.08, z, W) for z in (z0, m, z1)]; [p.box(0.13 if h > 0.07 else 0.09, h, z1 - z0 + 0.22, x, y, m, W) for y, h in ((y0 - 0.09, 0.09), (1.68, 0.055), (y1, 0.09))]; p.box(0.24, 0.035, z1 - z0 + 0.36, x - 0.08, y0 - 0.10, m, "#ffd8b8", style="wood")
    p.rod((x - 0.16, 2.66, z0 - 0.55), (x - 0.16, 2.66, z1 + 0.55), 0.018, "#ffd21e"); [p.P(mf.icosphere(0.045, 1).move(x - 0.16, 2.66, q), "#ffd21e") for q in (z0 - 0.57, z1 + 0.57)]
    for a, s in ((z0 - 0.46, 1), (z1 + 0.46, -1)):                           # curtains, in folds
        for i in range(6):
            c = ("#ff4a72", "#d83a68")[i % 2]; p.box(0.085, 1.98, 0.094, x - 0.13 - 0.035 * (i % 2), 0.66, a + s * i * 0.088, c)
        p.box(0.14, 0.05, 0.50, x - 0.15, 1.36, a + s * 0.22, "#ffd21e")
    cactus(p, x - 0.10, 0.865, -1.72); p.box(0.10, 0.13, 0.24, x - 0.09, 0.865, 0.30, "#3ab8e0", 0.015); p.turn([(0.036, 0), (0.036, 0.012), (0, 0.014)], 10, "#fff0dc", x - 0.14, 0.93, 0.25, roll=90); p.rod((x - 0.06, 0.99, 0.38), (x - 0.02, 1.24, 0.46), 0.004, "#e8f0ff", 4); mug(p, x - 0.09, 0.865, -0.30, "#ffb42a")
    [p.box(0.10, 0.56, 0.085, x - 0.09, 0.10, -1.30 + 0.115 * i, "#b8b0f8", 0.02) for i in range(12)]; p.rod((x - 0.09, 0.14, -1.42), (x - 0.09, 0.14, 0.10), 0.02, "#b8b0f8")      # the radiator


def cactus(p, x, y, z, s=1.0):
    with p.at(x, y, z, 0, 0, 0, s):
        p.turn([(0.045, 0), (0.062, 0.08), (0.066, 0.08), (0.066, 0.095), (0, 0.092)], 12, "#ff8a4a"); p.turn([(0.034, 0), (0.042, 0.05), (0.040, 0.16), (0.02, 0.20), (0, 0.205)], 9, "#3ac880", 0, 0.09, 0); p.wire([(0.03, 0.17, 0), (0.075, 0.17, 0), (0.085, 0.22, 0)], 0.017, "#3ac880", 6); p.turn([(0.0, 0), (0.026, 0.012), (0, 0.03)], 6, "#ff5fae", 0, 0.288, 0)


def lamp(p):
    x, y, z = BULB; p.P(mf.tube(np.array([(x, y + 0.24, z), (x, 3.38, z)]), 0.012, 5), "#2a1a3a"); p.turn([(0.40, 0.0), (0.385, 0.05), (0.27, 0.19), (0.085, 0.29), (0.06, 0.36), (0.0, 0.37)], 20, "#20c0a8", x, y, z); p.turn([(0.40, 0.0), (0.415, -0.008), (0.415, 0.016), (0.40, 0.02)], 20, "#ffd21e", x, y, z)
    p.glow(mf.lathe([(0.0, 0.282), (0.08, 0.275), (0.262, 0.178), (0.39, 0.002)], 20).move(x, y, z), "#ffe4a8", 1.0); p.glow(mf.lathe([(0, -0.075), (0.05, -0.062), (0.078, -0.018), (0.072, 0.03), (0.036, 0.09), (0.034, 0.15)], 12).move(x, y, z), "#fff8dc", 1.7)


def ceiling(p):
    [p.box(9.0, 0.24, 0.16, 0, 3.14, q, "#b8705f", style="wood") for q in (-3, -1.5, 0, 1.5, 3)]


def door(p, up=False):
    """Five leaves of tin with a row of panes, its rails, a yellow handle."""
    [p.box(0.14, 2.76, 0.12, s * 3.47, 0, -4.46, "#e8d8ff") for s in (-1, 1)]; p.box(7.08, 0.14, 0.12, 0, 2.68, -4.46, "#e8d8ff")
    if not up:
        for i in range(5):
            m = mf.box(6.78, 0.515, 0.05).move(0, i * 0.536 + 0.012, -4.46); c = ("#5a7af0", "#4a68dc")[i % 2]; p.P(m, c) if p.fine == 1.0 else p.glow(m, c, 0.0) or p.box(6.78, 0.03, 0.06, 0, i * 0.536 - 0.006, -4.455, "#28306a") or [p.glow(mf.box(1.36, 0.30, 0.03).move(q * 1.62, i * 0.536 + 0.12, -4.42), ("#6a8af8", "#587af0")[i % 2], 0.0) for q in (-1.5, -0.5, 0.5, 1.5) if i != 3]; i != 3 and p.fine == 1.0 and [p.box(1.36, 0.30, 0.02, q * 1.62, i * 0.536 + 0.12, -4.428, ("#6a8af8", "#587af0")[i % 2]) for q in (-1.5, -0.5, 0.5, 1.5)]
        p.lift = 1
        for q in range(-4, 5):
            p.box(0.56, 0.31, 0.03, q * 0.715, 3 * 0.536 + 0.115, -4.432, "#dfe4ff"); p.glow(mf.box(0.47, 0.22, 0.012).move(q * 0.715, 3 * 0.536 + 0.16, -4.412), "#4a88ff", 0.9); p.glow(mf.box(0.47, 0.055, 0.006).move(q * 0.715, 3 * 0.536 + 0.16, -4.405), "#a8d0ff", 0.9)
        p.lift = 0
        p.box(0.52, 0.09, 0.05, 0, 0.60, -4.40, "#ffd21e", 0.01)


def cases(p):
    """South side: tour cases with stickers, cartons, a skateboard, shoes, a ladder, a bicycle."""
    with p.at(3.78, 0, -3.45, 8):
        p.box(1.08, 0.70, 0.92, 0, 0.05, 0, "#ff9a3a"); [p.box(0.05, 0.72, 0.05, a * 0.53, 0.04, b * 0.45, "#e8f0ff") for a in (-1, 1) for b in (-1, 1)]; [p.box(1.10, 0.045, 0.94, 0, v, 0, "#e8f0ff") for v in (0.03, 0.42, 0.735)]; p.pic("st10:2", (-0.545, 0.58, 0), (-1, 0, 0), 0.56, 0.28); p.pic("st10:0", (0.1, 0.22, 0.464), (0, 0, 1), 0.30, 0.30, spin=12); p.pic("st10:1", (-0.30, 0.58, 0.464), (0, 0, 1), 0.26, 0.26, spin=-9)
    with p.at(3.70, 0.785, -3.45, -10):
        p.box(0.80, 0.50, 0.70, 0, 0, 0, "#30c0a8"); [p.box(0.82, 0.04, 0.72, 0, v, 0, "#e8f0ff") for v in (0.0, 0.30, 0.47)]; p.pic("st10:1", (-0.415, 0.15, 0.0), (-1, 0, 0), 0.24, 0.24, spin=14); p.box(0.12, 0.04, 0.03, 0, 0.36, 0.37, "#ffd21e")
    with p.at(-3.86, 0, -3.50, 4):
        p.box(0.79, 1.0, 1.07, 0, 0, 0, "#b070f0"); [p.box(0.81, 0.04, 1.09, 0, v, 0, "#e8f0ff") for v in (0.0, 0.50, 0.97)]; p.pic("st10:2", (0.40, 0.74, 0), (1, 0, 0), 0.72, 0.36); p.pic("st10:0", (0.40, 0.26, 0.25), (1, 0, 0), 0.34, 0.34, spin=-8); p.box(0.5, 0.36, 0.5, 0.02, 1.01, 0.1, "#ffb42a", yaw=18); p.pic("st10:1", (0.28, 1.19, 0.18), (math.cos(math.radians(18)), 0, -math.sin(math.radians(18))), 0.24, 0.24)
    ladder(p)


def carton(p):
    with p.at(2.68, 0, -3.80, 20):                                           # a carton with its lid open, drumsticks and a horn look out
        c = "#e8a860"; [p.box(*q, c, style="wood") for q in ((0.72, 0.46, 0.02, 0, 0, -0.27), (0.72, 0.46, 0.02, 0, 0, 0.27), (0.02, 0.46, 0.54, -0.36, 0, 0), (0.02, 0.46, 0.54, 0.36, 0, 0))]; p.box(0.70, 0.02, 0.52, 0, 0.30, 0, "#8a5a3a"); p.box(0.72, 0.015, 0.26, 0, 0.45, 0.40, "#f0b870", pitch=24); p.box(0.72, 0.015, 0.26, 0, 0.45, -0.40, "#f0b870", pitch=-32); [p.rod((q, 0.2, 0.05), (q * 1.6, 0.78, 0.10 + q), 0.012, "#ffd8a0", 5) for q in (-0.2, -0.12)]; p.turn([(0.03, 0), (0.05, 0.14), (0.16, 0.26), (0.15, 0.26), (0, 0.12)], 12, "#ffc23a", 0.16, 0.36, 0, pitch=-20)


def ladder(p):
    with p.at(4.16, 0, -2.30, 90, 10):
        [p.box(0.05, 2.6, 0.03, s * 0.21, 0, 0, "#ffd21e") for s in (-1, 1)]; [p.box(0.40, 0.035, 0.03, 0, 0.26 + 0.29 * i, 0, "#ffb42a") for i in range(8)]


def bicycle(p, x, z, yaw):
    with p.at(x, 0, z, yaw, 0, -7):
        for q in (-0.5, 0.5):
            p.P(p.tor(0.33, 0.022, 20, 5).rotate(z=90).move(0, 0.345, q), "#2a1f4a"); [p.rod((0, 0.345 - 0.31 * math.sin(a), q - 0.31 * math.cos(a)), (0, 0.345 + 0.31 * math.sin(a), q + 0.31 * math.cos(a)), 0.003, "#c8d0ff", 3) for a in (0.2, 1.25, 2.3)]
        F = "#ff5a6a"; [p.rod(a, b, 0.018, F) for a, b in (((0, 0.345, -0.5), (0, 0.33, -0.06)), ((0, 0.33, -0.06), (0, 0.80, -0.18)), ((0, 0.345, -0.5), (0, 0.74, -0.165)), ((0, 0.33, -0.06), (0, 0.76, 0.34)), ((0, 0.74, -0.165), (0, 0.80, 0.33)), ((0, 0.345, 0.5), (0, 0.92, 0.30)))]; p.box(0.13, 0.05, 0.25, 0, 0.80, -0.20, "#3a2a5a", 0.02); p.rod((-0.24, 0.95, 0.26), (0.24, 0.95, 0.26), 0.014, "#e8f0ff"); [p.rod((s * 0.24, 0.95, 0.26), (s * 0.20, 0.95, 0.14), 0.02, "#ffd21e") for s in (-1, 1)]; p.cyl(0.08, 0.012, 12, "#ffd21e", 0.03, 0.33, -0.06, roll=90)


def board(p, x, z, yaw):
    with p.at(x, 0, z, yaw):
        O = mf.rounded_rect(0.78, 0.20, 0.099, 4); p.P(mf.prism(O, 0.016).move(0, 0.075, 0), "#3ae0a0"); [p.cyl(0.030, 0.034, 9, "#ff8a3a", a * 0.25, 0.030, b * 0.085 - 0.017, pitch=90) for a in (-1, 1) for b in (-1, 1)]; [p.box(0.05, 0.035, 0.13, a * 0.25, 0.042, 0, "#d8e0ff") for a in (-1, 1)]


def shoe(p, x, y, z, yaw, c, d, roll=0.0):
    """A high shoe, 0.30 long, toe to +z."""
    S = [(-0.145, 0.0), (0.150, 0.0), (0.158, 0.022), (-0.150, 0.026)]; U = smooth([(-0.140, 0.026), (0.148, 0.022), (0.150, 0.055), (0.105, 0.078), (0.045, 0.085), (0.000, 0.125), (-0.012, 0.185), (-0.130, 0.190), (-0.138, 0.10)], 3)
    with p.at(x, y, z, yaw - 90, 0, roll):
        p.P(mf.extrude_xy(S, 0.112), "#fff4e4"); p.P(mf.extrude_xy([(float(a), float(b)) for a, b in U], 0.094), c); p.P(mf.extrude_xy([(0.085, 0.024), (0.157, 0.022), (0.153, 0.056), (0.115, 0.074), (0.088, 0.06)], 0.104), "#fff4e4"); [p.box(0.012, 0.010, 0.100, 0.052 - 0.020 * i, 0.088 + 0.026 * i, 0, "#fff4e4", roll=-40) for i in range(4)]; [p.cyl(0.026, 0.004, 10, d, -0.075, 0.140, s * 0.050, pitch=90 * s) for s in (-1, 1)]


def shoes(p):
    shoe(p, 1.55, 0, -3.95, 160, "#ff4a5a", "#ffd21e"); shoe(p, 1.78, 0.052, -3.88, 205, "#ff4a5a", "#ffd21e", 90)


def carpet(p):
    """The rug with the pedal board and its cables."""
    p.B("frug", mf.quad((-1.18, 0.012, -0.607), (-1.18, 0.012, 1.143), (1.18, 0.012, 1.143), (1.18, 0.012, -0.607)), "#e8409a", 9.33); [p.box(0.035, 0.008, 0.09, -1.14 + 0.076 * i, 0.002, q, "#ffb0d8") for i in range(0, 31, 1 if p.fine == 1.0 else 2) for q in (-0.65, 1.185)]


def pedals(p):
    for px, pz, c, e in ((-0.464, 0.357, "#ff8a2a", 6), (-0.143, 0.607, "#4ad06a", -8), (0.214, 0.321, "#4a8aff", 4), (0.500, 0.643, "#a060ff", -5), (-0.179, 0.071, "#ffd21e", 12), (0.607, 0.143, "#ff5a8a", -14)):
        pedal(p, px, pz, e, c, 0.012)


CABLES = (((-0.464, 0.03, 0.48), (-0.72, 0.012, 1.25), (-1.25, 0.012, 1.61), (-0.72, 0.012, 2.68), (-0.143, 0.025, 3.39), (-0.143, 0.55, 3.52)), ((0.607, 0.03, 0.03), (1.25, 0.012, -0.54), (2.14, 0.012, -0.18), (2.68, 0.012, 0.71), (3.0, 0.36, 1.63)), ((-0.179, 0.03, -0.05), (-0.54, 0.012, -1.07), (-0.18, 0.012, -1.96), (1.07, 0.012, -2.14), (1.96, 0.012, -2.86)))


def cables(p):
    [p.wire(q, 0.0135, c, 6, 6) for q, c in zip(CABLES, ("#ff4a6a", "#3ae0d0", "#ffd21e"))]; [p.wire([q[1], (q[1][0] + 0.02, 0.012, q[1][2]), (q[1][0] + 0.12, 0.02, q[1][2] + 0.1), (q[1][0], 0.02, q[1][2] + 0.2), (q[1][0] - 0.1, 0.02, q[1][2] + 0.1), q[1]], 0.0135, c, 5) for q, c in zip(CABLES[:1], ("#ff4a6a",))]


def pizza(p, full=True):
    with p.at(-2.286, 0, -1.036, 14):
        p.box(1.0, 0.045, 1.0, 0, 0, 0, "#f0b878", style="wood"); p.pic("pizza10", (0, 0.052, 0), (0, 1, 0), 0.94, 0.94, up=(0, 0, 1)); [p.box(*q, "#e8a860") for q in ((1.0, 0.075, 0.018, 0, 0, 0.491), (0.018, 0.075, 1.0, 0.491, 0, 0), (0.018, 0.075, 1.0, -0.491, 0, 0))]
        with p.at(0, 0.05, 0.50, 0, -62):
            p.box(1.0, 0.016, 1.0, 0, 0, 0.5, "#ffc890"); p.pic("st10:3", (0, -0.006, 0.5), (0, -1, 0), 0.86, 0.86, up=(0, 0, 1)); p.pic("st10:0", (0, 0.024, 0.5), (0, 1, 0), 0.5, 0.5, up=(0, 0, 1))


def small_things(p):
    """What lies on the floor of any band's garage."""
    mug(p, -3.0, 0, 1.95, "#ff5fae"); [p.rod(a, b, 0.010, "#ffd8a0", 6) for a, b in (((-0.95, 0.01, 2.9), (-0.62, 0.01, 3.12)), ((-0.92, 0.012, 3.10), (-0.58, 0.012, 2.96)))]; p.cyl(0.035, 0.12, 12, "#7dffd0", 2.35, 0, 2.2); p.cyl(0.036, 0.05, 12, "#ff5fae", 2.35, 0.035, 2.2); p.turn([(0.032, 0), (0.027, 0.010), (0, 0.008)], 12, "#e8f0ff", 2.35, 0.12, 2.2)
    for x, z, e, c in ((0.30, -2.55, 20, "#ffb42a"), (0.41, -2.41, -34, "#5ac8ff")):      # cassettes
        with p.at(x, 0, z, e):
            p.box(0.105, 0.016, 0.066, 0, 0, 0, c); p.box(0.07, 0.003, 0.03, 0, 0.0155, 0.004, "#fff0dc"); [p.cyl(0.009, 0.004, 8, "#2a1a3a", s * 0.020, 0.017, 0.004) for s in (-1, 1)]
    with p.at(-1.6, 0, -2.2, 40):                                            # a sock, not the only one
        p.wire([(0, 0.022, 0), (0.10, 0.024, 0.0), (0.17, 0.022, 0.03), (0.20, 0.020, 0.10)], 0.030, "#ff5fae", 7); p.wire([(-0.02, 0.022, 0), (0.0, 0.022, 0)], 0.034, "#fff0dc", 7)
    p.turn([(0.17, 0), (0.17, 0.03), (0.035, 0.36), (0, 0.365)], 14, "#ff7a2a", -3.0, 0, -3.95); p.turn([(0.108, 0.13), (0.112, 0.13), (0.078, 0.23), (0.074, 0.23)], 14, "#fff4e4", -3.0, 0.03, -3.95)


def palm(p, x, z):
    """A plant that lives on music."""
    p.turn([(0.15, 0), (0.20, 0.30), (0.215, 0.30), (0.215, 0.34), (0.0, 0.32)], 14, "#ff5fae", x, 0, z)
    for i in range(9):
        a = i * 2.4; L = 0.55 + 0.12 * (i % 3); t = np.linspace(0, 1, 6); P = np.stack([x + np.sin(a) * L * t ** 1.3 * 0.9, 0.32 + (0.95 + 0.16 * (i % 3)) * (t * 1.35 - 0.75 * t ** 2.2), z + np.cos(a) * L * t ** 1.3 * 0.9], 1); p.leaf(P, (0.03, 0.10, 0.17, 0.17, 0.10, 0.01), ("#2ab070", "#48d088", "#1f9a78")[i % 3])


def walls(p):
    """Skirting boards, a clock that is nearly at ten, hooks with cables, flags, a string of lamps, posters."""
    [p.box(*q, "#7a4a9a") for q in ((9.0, 0.14, 0.03, 0, 0, 4.485), (0.03, 0.14, 9.0, -4.485, 0, 0), (0.03, 0.14, 9.0, 4.485, 0, 0))]
    p.cyl(0.29, 0.05, 24, "#ff5a6a", -4.5, 2.35, -2.05, roll=-90); p.pic("clock10", (-4.445, 2.35, -2.05), (1, 0, 0), 0.50, 0.50)
    for i, (z, c) in enumerate(((2.35, FIVE[0]), (2.72, FIVE[2]), (3.09, FIVE[3]))):      # coils of cable on hooks
        p.cyl(0.018, 0.10, 6, "#ffd21e", -4.5, 1.92, z, roll=-90); [p.P(p.tor(0.15 - 0.012 * j, 0.016, 16, 5).rotate(z=90).scale(1, 1.35, 1).move(-4.46 + 0.02 * j, 1.72 - 0.012 * j, z), c) for j in range(3 if p.fine == 1.0 else 1)]
    [p.pic("post10:%d" % i, (x, y, 4.488), (0, 0, -1), w, w * 4 / 3, spin=e) for i, (x, y, w, e) in enumerate(POSTERS)]
    for i in range(17):                                                      # flags from wall to wall
        x = -4.2 + 0.525 * i; y = 2.86 - 0.16 * math.sin(math.pi * ((i % 8.5) / 8.5)); p.glow((mf.extrude_xy([(-0.15, 0), (0.15, 0), (0, -0.30)], 0.008) if p.fine == 1.0 else mf.Mesh(np.array([(-0.15, 0, 0), (0.15, 0, 0), (0, -0.30, 0)]), np.array([[0, 1, 2]]), np.tile([0, 0, -1.0], (3, 1)), np.zeros((3, 2)))).move(x, y, 4.42), FIVE[i % 5], 0.12)
    p.wire([(-4.4, 2.88, 4.42), (-2.1, 2.70, 4.42), (0.03, 2.88, 4.42), (2.3, 2.70, 4.42), (4.45, 2.88, 4.42)], 0.006, "#fff0dc", 3)
    W = [(4.42, 3.02, 4.3), (4.36, 2.86, 2.9), (4.42, 2.98, 1.5)], [(-4.42, 2.9, 4.3), (-4.36, 2.66, 2.6), (-4.42, 2.9, 0.8), (-4.36, 2.68, -0.8), (-4.42, 2.92, -2.6), (-4.36, 2.70, -3.6), (-4.42, 2.9, -4.4)]
    for q in W:
        L = mf.catmull_rom(np.asarray(q, float), 5); p.P(mf.tube(L, 0.006, 3), "#3a2a6a"); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
        for i, v in enumerate(np.arange(0.14, s[-1], 0.29)):
            c = [np.interp(v, s, L[:, j]) for j in range(3)]; p.glow((mf.lathe([(0, -0.075), (0.030, -0.035), (0.018, 0.0)], 5) if p.fine == 1.0 else mf.lathe([(0, -0.085), (0.036, -0.03), (0, 0.01)], 4)).move(*c), FIVE[i % 5], 1.5)


POSTERS = ((-3.82, 2.24, 0.72, 4), (-2.86, 2.36, 0.64, -3), (-1.79, 2.24, 0.74, 2), (-0.79, 2.26, 0.62, -5), (0.10, 2.40, 0.54, 3), (2.25, 2.24, 0.80, -2), (3.39, 2.34, 0.70, 4))


def ball(p, x=2.55, y=2.55, z=2.75, r=0.24):
    """A ball of mirrors."""
    g = np.random.default_rng(11); n, m = 14, 8; p.rod((x, y + r, z), (x, 3.38, z), 0.008, "#e8f0ff", 4); p.cyl(0.05, 0.05, 8, "#ffd21e", x, y + r - 0.02, z); V = lambda i, j: (r * math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n), -r * math.cos(math.pi * j / m), r * math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n))      # noqa: E731
    B = {}
    for j in range(m):
        for i in range(n):
            q = [V(i, j), V(i + 1, j), V(i + 1, j + 1), V(i, j + 1)]; q = [a for t, a in enumerate(q) if t == 0 or math.dist(a, q[t - 1]) > 1e-6]; B.setdefault(int(g.integers(0, 6)), []).append(np.array(q[:3] if len({tuple(np.round(a, 5)) for a in q}) < 4 else q))
    for c, Q in B.items():
        M = []
        for q in Q:
            I = [(0, 1, 2)] + ([(0, 2, 3)] if len(q) == 4 else []); N = unit(q.mean(0)); t = mf.Mesh(q, np.array(I), np.tile(N, (len(q), 1)), np.zeros((len(q), 2))); f = np.cross(q[1] - q[0], q[2] - q[0]); M.append(t if f @ N > 0 else mf.Mesh(q, np.array(I)[:, ::-1], np.tile(N, (len(q), 1)), np.zeros((len(q), 2))))
        p.glow(mf.concat(M).move(x, y, z), ("#4a58b0", "#8a9af0", "#f4faff", "#6a4ac0", "#ffb0e0", "#34408a")[c], 1.0)


GUITARS = ((3.0, 1.714, 200, "#ff4a5a", 1.0, {}), (2.286, 2.286, 172, "#3a8aff", 1.14, dict(L=0.74, strings=4, plate="#ffd21e")), (3.643, 0.95, 250, "#ffb42a", 0.95, dict(plate="#7a3a2a", wide=1.08)))


def room(p, name, day=False, instruments=True):
    """Everything that is not a wall, piece by piece: name() is told what comes now."""
    def do(n, f, *a, **kw):
        if name(n):
            f(p, *a, **kw)
    do("top", ceiling); do("walls", walls); do("south", door, day); do("window", window, day); do("bulb", lamp); do("amp", amplifier); do("table", table); do("switch", switch); do("shelf", shelf); do("trophies", trophies); do("sofa", sofa); do("tank", tank); do("cases", cases); do("carton", carton); do("bike", bicycle, -2.55, -4.01, 90); do("board", board, -1.07, -2.68, 28); do("shoes", shoes); do("rug", carpet); do("pedals", pedals); do("cables", cables); do("pizza", pizza); do("things", small_things); do("palm", palm, 4.0, 3.35); do("ball", ball)
    if instruments:
        do("kit", drumkit, *KIT); do("mike", microphone, 0.143, 2.107); do("keys", keys, 3.5, -0.18)
        for i, (x, z, yaw, c, s, kw) in enumerate(GUITARS):
            do("guitars", on_stand, x, z, yaw, c, s, **kw)
