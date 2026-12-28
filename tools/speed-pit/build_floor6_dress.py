"""build_floor6_dress - what stands, floats and shines in SPACE BAR, rooms 01 to 06: lamps, furniture, and the small stories. _dress2: rooms 07 to 11 and the city.
build_floor6.py makes the shells and the marks; _things is the furniture."""
import math

import numpy as np

import build_floor6_space as space
import build_floor6_things as t
from build_floor5_sky import dome, plane
from build_floor6_things import AMBER, BROWN, CHROME, CREAM, GRAB, ORANGE, PINK, PLUM, RUST, TEAL, WARM, curve3, hose, tinted
from pitkit import frame, mf, octa, rgb, rod, unit, unit_rows  # noqa: F401

SKY_A = (-3.0, 0.0, 60.0)                                                    # cockpit, hull and bar share one far shell: with their doors open there is still only one planet
WARMLIT, WHITE, VIOLET, MINT, RED = "#ffe8c8", "#fff8ec", "#b08aff", "#7af0d8", "#ff5a4a"
R = np.random.default_rng


def sky_a(k, r, stars=420):
    M = k.M; k.M = None; space.heaven(k, SKY_A, stars, R=r); k.M = M     # never two shells at the same distance


def table(k, x, z, r=0.5, y=0.0, h=0.72, tint=CREAM, n=2, solid=True):
    """A mushroom table with a few glasses."""
    t.lathe(k, [(r * 0.8, 0.0), (r * 0.7, 0.05), (0.07, 0.16), (0.07, h * 0.8), (r * 0.8, h * 0.93), (r, h * 0.95), (r, h), (0.0, h + 0.01)], (x, y, z), tint, 16); [t.drink(k, x + r * 0.5 * math.sin(a), y + h, z + r * 0.5 * math.cos(a), int(a * 3)) for a in np.arange(n) * 6.28 / max(n, 1) + x]; solid and k.block((x, y + h / 2, z), (r * 1.7, h, r * 1.7), "plastic table")


def ladder(k, p, d, n, m, step=0.4, w=0.5, tint=GRAB):
    """Yellow rungs on a wall."""
    p, d, n = (np.asarray(v, float) for v in (p, d, n)); s = np.cross(d, n)
    for i in range(m):
        c = p + d * i * step + n * 0.12; k.P(rod(c - s * w / 2, c + s * w / 2, 0.024), tint); [k.P(rod(c + s * e * w / 2, c + s * e * w / 2 - n * 0.12, 0.018), tint) for e in (-1, 1)]


# =============================================================================================== 01 the yard and the cockpit
def house(k, x, z, w, d, h, tint, roof, seed=0, face=None):
    """A house of the city around the yard: a box, windows toward the yard, a hat."""
    G = R(seed); c = rgb(tint); face = (76.0 - 32 - x, -28.0 - z) if face is None else face; yaw = 90 * round(math.degrees(math.atan2(*face)) / 90)
    with k.here(x, z, yaw):
        w, d = (w, d) if yaw % 180 == 0 else (d, w); m = mf.box(w, h, d); k.B("glow", _shade(m, c, (0.92, 0.70, 1.0))); n = max(1, int(round(w / 7))); q = max(1, int(round(h / 7)))
        for i in range(n):
            for j in range(q):
                k.card("windows6", ((i - (n - 1) / 2) * w / n, (j + 0.5) * h / q, d / 2), (0, 0, 1), w / n * 0.84, h / q * 0.84, tint=c * 0.55 + 0.45, off=0.10)
        e = int(G.integers(0, 4))
        if e == 0:
            k.glow(mf.lathe([(min(w, d) * 0.42, h), (min(w, d) * 0.34, h + min(w, d) * 0.24), (0.0, h + min(w, d) * 0.40)], 12, cap_ends=False), roof)
        elif e == 1:
            k.glow(mf.lathe([(min(w, d) * 0.50, h), (0.0, h + min(w, d) * 0.7)], 4, cap_ends=False).rotate(y=45), roof)
        elif e == 2:
            k.B("glow", _shade(mf.box(w * 0.5, h * 0.22, d * 0.5).move(0, h, 0), rgb(roof), (0.9, 0.7, 1.05))); k.glow(rod((0, h * 1.2, 0), (0, h * 1.2 + 4.5, 0), 0.09), "#7a3f3a"); k.glow(mf.sphere(0.35, 7, 5).move(0, h * 1.2 + 4.6, 0), "#ff5a3a", 1.2)
        else:                                                                # a water tank on legs
            [k.glow(rod((a, h, b), (a * 0.8, h + 2.2, b * 0.8), 0.10), "#7a3f3a") for a in (-1.2, 1.2) for b in (-1.2, 1.2)]; k.glow(mf.lathe([(1.7, h + 2.0), (1.7, h + 4.4), (0.0, h + 5.6)], 10, cap_ends=False), roof)


def _shade(m, c, k3):
    """A mesh with paper shadows: front, sides, top."""
    N = np.asarray(m.N, float); s = np.where(np.abs(N[:, 1]) > 0.7, k3[2], np.where(np.abs(N[:, 2]) > np.abs(N[:, 0]), k3[0], k3[1])); m.C[:, :3] = np.float32(np.clip(c * s[:, None], 0, 1)); return m


HOUSES = ("#f0b080", "#e08a60", "#f4d0a0", "#c8705a", "#e8a070", "#f8dcb8", "#d88a70")


def d01(k, key, f):
    with k.here(32.0, 0.0):
        yard(k, f)


def yard(k, f):
    dome(k, (44, 1, -28), 60.0, [(-4, "#ffcf80"), (5, "#ffb878"), (13, "#ff9a7a"), (24, "#e8809a"), (38, "#a870c0"), (56, "#6a58b8"), (90, "#4a48a0")], n=32); plane(k, (44, -28), 4.0, 59.8, -0.8, ["#a8684a", "#b87858", "#c88a68", "#d89a78", "#e8ae88"], n=32); G = R(12); k.glow(mf.disc(5.6, 28).transform(frame((-10.5, 9.5, -46.0), (1, -0.12, 0.33), (0, 1, 0))), "#fff0c0", 1.2); k.halo((-9.5, 9.5, -45.6), 12.0, "#ffd890", 0.35, (1, 0, 0.33))
    spots = []
    for i in range(400):                                                     # the city: lower near the fence, higher behind
        a, q = G.uniform(0, 2 * math.pi), G.uniform(21, 50); x, z = 44 + q * math.sin(a), -28 + q * math.cos(a); w, d = G.uniform(6, 10), G.uniform(6, 10)
        if len(spots) >= 34 or any(abs(x - u) < (w + e) / 2 + 1.0 and abs(z - v) < (d + g) / 2 + 1.0 for u, v, e, g in spots) or abs(x - 44) < 10 + w / 2 + 2 and abs(z + 28) < 12 + d / 2 + 2 or (x < 12 and abs(z + 42) < 9):
            continue
        spots.append((x, z, w, d)); house(k, x, z, w, d, G.uniform(0.22, 0.40) * q + 1.5, HOUSES[i % 7], ("#c8503a", "#8a4a6a", "#e07a3a", "#5a9a98")[i % 4], i)
    for i, (az, h) in enumerate(((20, 16), (70, 20), (125, 14), (200, 22), (310, 18), (345, 24))):
        p = np.array([44 + 57 * math.sin(math.radians(az)), h, -28 + 57 * math.cos(math.radians(az))]); k.card("cloud6:%d" % (i % 2), p, unit(np.array([44, h * 0.6, -28.0]) - p), 22, 5.5, tint=(1, 0.86, 0.86))
    # the fence: posts, bulbs from post to post, posters, the party's loudspeakers
    P = [(34 + 4 * i, -40) for i in range(6)] + [(54, -40 + 4 * i) for i in range(1, 7)] + [(54 - 4 * i, -16) for i in range(1, 6)] + [(34, -16 - 4 * i) for i in range(6)]
    for i, (x, z) in enumerate(P):
        x_, z_ = np.clip(x, 34.12, 53.88), np.clip(z, -39.88, -16.12); k.T("wood", mf.box(0.22, 5.9, 0.22).move(x_, 0, z_), BROWN); t.globe(k, (x_, 6.1, z_), 0.17, ("#ffd890", "#ff9a5a", "#8af0dc")[i % 3], 5.0 if i % 2 == 0 else 0, 9.0, cap=ORANGE)
        u, v = P[(i + 1) % len(P)]; u, v = np.clip(u, 34.12, 53.88), np.clip(v, -39.88, -16.12); k.bulbs((x_, 5.8, z_), (u, 5.8, v), 5, "#ffd890", 0.45, 0)
    for a, b in (((34.2, 5.9, -36), (42.4, 11.6, -18.2)), ((53.8, 5.9, -36), (45.6, 11.6, -18.2)), ((34.2, 5.9, -24), (42.4, 8.0, -18.2)), ((53.8, 5.9, -24), (45.6, 8.0, -18.2))):
        k.bulbs(a, b, 14, "#ffd890", 1.1, 1.6, 6.0, 5, hues=("#ffd890", "#ff8a5a", "#8af0dc", "#ff9ac0"))
    [k.poster("nova:%d" % (i % 4), p, n, 1.8, 1.8, s, None) for i, (p, n, s) in enumerate((((34.06, 2.9, -34.0), (1, 0, 0), 3), ((34.06, 2.8, -30.0), (1, 0, 0), -4), ((53.94, 2.9, -30.0), (-1, 0, 0), 4), ((53.94, 2.7, -26.0), (-1, 0, 0), -2), ((38.0, 2.9, -16.06), (0, 0, -1), 2), ((50.0, 2.9, -16.06), (0, 0, -1), -3)))]
    t.stripes(k, [(34.05, 1.7, -26.6), (34.05, 1.7, -22.0), (34.05, 4.6, -18.0), (34.05, 4.6, -16.2)], (1, 0, 0), w=0.26); t.stripes(k, [(53.95, 1.7, -22.6), (53.95, 1.7, -20.0), (53.95, 4.6, -18.0), (53.95, 4.6, -16.2)], (-1, 0, 0), w=0.26)
    # the gantry: two trusses with platforms and arms toward the rocket and its van
    for x in (42.6, 45.4):
        k.truss((x, 0, -17.3), (x, 15.0, -17.3), 0.7, tint=(1.0, 0.62, 0.42)); k.block((x, 7.5, -17.3), (0.75, 15, 0.75), "metal gantry")
    for y, d in ((4.0, 1.3), (8.0, 1.3), (12.4, 2.9)):
        k.mass(42.2, y, -17.0 - d, 45.8, y + 0.16, -16.9, ("tin", "#c8502e"), ("checker", "#e8b070"), ("tin", "#8a4030"), name="metal platform", step=1.2, under=True); [k.rail((x, y + 0.16, -17.0 - d), (x, y + 0.16, -17.0), 0.95, solid=False) for x in (42.25, 45.75)]
    k.T("white", mf.beam((44, 15.0, -17.3), (44, 15.0, -21.4), 0.5, 0.6), CREAM); [k.cable((44 + a, 14.8, -17.4), (44 + a * 0.6, 9.0, -20.6), 0.9, 0.05, c) for a, c in ((-0.8, "#ff7a2a"), (0.8, "#2fc0b0"), (0.2, "#3a2a40"))]
    for x, a in ((42.4, -1), (45.6, 1)):
        k.flood((x, 12.0, -18.6), (44 + a * 0.8, 0.6, -26), WHITE, 60.0, 24.0, 28.0, 0.9, 0.3); k.flood((44 + a * 8.6, 5.4, -38.4), (44 + a * 1.2, 5.0, -25), WARMLIT, 60.0, 24.0, 30.0, 0.55, 0.3)
    # the pad: a painted star, hazard ring; the party: amplifiers, cases, a table, two early guests, balloons
    k.glow(mf.lathe([(4.55, 0.0), (4.35, 0.0)], 40, cap_ends=False).move(44, 0.63, -24.5), "#ffcf3a", 0.95); [k.T("white", mf.box(0.36, 0.05, 1.1).move(0, 0, 4.0).rotate(y=a).move(44, 0.60, -24.5), ORANGE) for a in range(0, 360, 30)]
    for i, (x, z, yaw, h) in enumerate(((35.0, -23.8, 90, 2), (35.0, -22.6, 90, 3), (53.0, -29.0, 270, 3), (53.0, -27.8, 270, 2), (53.0, -26.6, 270, 1))):
        [t.amp(k, x, 1.1 * j, z, yaw + (j * 7) % 11 - 5, 1.0, i + j, solid=j == 0) for j in range(h)]
    k.tourcase(1.4, 0.8, 0.8, 0, 35.2, 0, -29.6, 80); k.tourcase(1.2, 0.7, 0.8, 1, 35.0, 0, -31.2, 95); k.tourcase(1.2, 0.6, 0.8, 0, 35.2, 0.8, -29.7, 70, False); k.tourcase(1.4, 0.8, 0.8, 0, 52.7, 0, -33.2, 100)
    k.mass(38.9, 0.74, -39.3, 42.0, 0.82, -38.5, ("planks", "#f0a050"), name="wood table", step=0.8, solid=False); [k.T("wood", mf.box(0.08, 0.74, 0.7).move(x, 0, -38.9), BROWN) for x in (39.2, 41.7)]; k.block((40.45, 0.41, -38.9), (3.1, 0.82, 0.8), "wood table"); [t.drink(k, 39.2 + 0.42 * i, 0.82, -38.9 + 0.16 * (-1) ** i, i, 1.1) for i in range(7)]
    t.regular(k, "radio", 37.0, -38.9, 20, 0.0); t.regular(k, "blob", 48.6, -38.9, -14, 0.0); t.lava(k, 34.9, 0, -39.1, 1.6, 0, 6.0); t.lava(k, 53.1, 0, -39.1, 1.6, 1, 6.0)
    for i, (x, z) in enumerate(((38.6, -39.4), (42.3, -39.3), (50.6, -39.3), (34.6, -27.6), (53.5, -24.4), (53.4, -35.6))):
        for j in range(4):
            a = np.array([x, 0.3, z]); b = a + [0.5 * math.sin(j * 1.7 + i), 2.7 + 0.42 * j, 0.45 * math.cos(j * 1.7 + i)]; b = np.clip(b, [34.4, 0, -39.6], [53.6, 9, -16.4]); k.P(rod(a, b, 0.008), CREAM); k.P(mf.sphere(0.27, 10, 7).scale(1, 1.18, 1).move(*b), (ORANGE, CREAM, TEAL, PINK, AMBER)[(i + j) % 5])
    [k.paint("arrow6", (44, 0.02, -34.4 + 1.6 * i), (0, 1, 0), 0.8, 90, up=(0, 0, 1)) for i in range(2)]; [k.paint("tag6:%d" % i, p, n, s) for i, (p, n, s) in enumerate((((34.04, 1.6, -37.6), (1, 0, 0), 1.6), ((53.96, 2.6, -37.0), (-1, 0, 0), 1.8), ((41.0, 3.0, -39.96), (0, 0, 1), 1.7), ((47.6, 2.8, -39.96), (0, 0, 1), 1.6)))]


def d01b(k, key, f):
    sky_a(k, 320.0, 260)
    n = unit(np.array([0.62, 0.78, 0])); up = np.array([-0.78, 0.62, 0])    # the dashboard: a slanted desk full of dials, its lip toward the seats
    for i in range(7):
        k.card("dials:%d" % (i % 3), (-3.02, 0.90, -6.25 + 0.835 * i), n, 0.80, 0.42, up)
    k.T("white", mf.box(0.10, 0.10, 5.7).move(-2.76, 0.74, -3.75), ORANGE); [k.round_card("gauge", (-2.745, 0.42, -6.0 + 0.75 * i), (1, 0, 0), 0.26, 16) for i in range(7)]; t.strip(k, (-2.72, 0.70, -6.5), (-2.72, 0.70, -1.0), AMBER, 0.02, 1.6, 4.0, (1, 0, 0))
    for i, z in enumerate((-6.05, -4.55, -3.05, -1.55)):                     # four seats that look at the window
        c = (RUST, ORANGE, RUST, ORANGE)[i]
        with k.here(-1.35, z, 270):
            t.lathe(k, [(0.34, 0.0), (0.30, 0.05), (0.09, 0.10), (0.09, 0.30), (0.30, 0.36)], tint=CHROME, style="steel"); k.bx("velvet", 0.78, 0.14, 0.70, 0, 0.34, 0.05, c); k.bx("white", 0.90, 0.10, 0.80, 0, 0.27, 0.0, CREAM); k.bx("velvet", 0.78, 0.78, 0.14, 0, 0.44, -0.36, c, rx=-8); k.bx("white", 0.86, 0.86, 0.08, 0, 0.40, -0.47, CREAM, rx=-8); k.bx("velvet", 0.46, 0.24, 0.14, 0, 1.24, -0.46, AMBER, rx=-8); [k.bx("white", 0.09, 0.22, 0.56, e * 0.44, 0.40, 0.0, CREAM) for e in (-1, 1)]; k.block((0, 0.7, -0.44), (0.86, 1.4, 0.16), "cloth seat")
    for z in (-5.30, -3.80, -2.30):                                          # sockets for the three levers
        t.lathe(k, [(0.20, 0.0), (0.16, 0.06), (0.09, 0.14), (0.09, 0.86), (0.17, 0.94), (0.17, 1.02), (0.0, 1.03)], (-2.2, 0, z), ORANGE, 12); k.P(mf.torus(0.13, 0.02, 12, 5).move(-2.2, 1.035, z), GRAB)
    [k.card("dials:%d" % (i % 3), (-2.9 + 0.0 * i, 3.185, -6.0 + 0.9 * i), (0, -1, 0), 0.86, 0.6, (1, 0, 0)) for i in range(6)]
    for i, z in enumerate((-5.5, -2.0)):
        t.disc_lamp(k, (0.9, 3.2, z), (0, -1, 0), 0.30, WARMLIT, 6.5, 7.0)
    t.stripes(k, [(3.95, 1.0, -6.9), (3.95, 1.0, -4.6), (3.95, 2.6, -3.0), (3.95, 2.6, -0.6)], (-1, 0, 0), w=0.18, r=0.8); t.stripes(k, [(-3.4, 2.35, -6.95), (0.4, 2.35, -6.95), (1.4, 1.2, -6.95), (3.9, 1.2, -6.95)], (0, 0, 1), w=0.18, r=0.7)
    k.poster("nova:0", (2.4, 2.2, -6.96), (0, 0, 1), 1.0, 1.0, -3, None); k.poster("nova:3", (3.94, 1.75, -5.7), (-1, 0, 0), 1.0, 1.0, 2, None)
    t.desk(k, 3.5, 0, -2.3, 270, 1.9, 1.05, 0.7, 1); k.round_card("reel", (3.94, 1.75, -1.75), (-1, 0, 0), 0.34, 18); k.round_card("reel", (3.94, 1.75, -2.6), (-1, 0, 0), 0.34, 18); t.lava(k, -3.55, 0.82, -0.98, 0.62, 0, 2.6, 4.5, False); t.lava(k, -3.55, 0.82, -6.52, 0.62, 1, 2.6, 4.5, False)
    for s, (z, c) in enumerate(((-3.95, "#ff5a8a"), (-3.80, "#ffd23a"))):    # fuzzy dice in the window
        k.P(rod((-3.7, 3.2, z), (-3.7, 2.44 - 0.16 * s, z), 0.008), "#fff0d0"); k.T("velvet", mf.box(0.16, 0.16, 0.16).move(0, -0.08, 0).rotate(x=20 + 30 * s, y=30, z=18).move(-3.7, 2.36 - 0.16 * s, z), c)
    k.T("leather", mf.box(1.3, 0.42, 0.62).move(2.9, 0, -6.5), RUST); k.block((2.9, 0.2, -6.5), (1.3, 0.42, 0.62), "leather bench"); [t.drink(k, -3.72, 0.82, z, i, 0.9) for i, z in enumerate((-4.95, -2.2))]


# =============================================================================================== 02 the air lock
def d02(k, key, f):
    for z in (2.0, 5.0, 8.0, 11.0):                                          # a hoop of plastic every three meters, a lamp in its ceiling and one in its floor
        t.ribbon(k, [(-2.98, 0.02, z), (-2.98, 2.5, z), (-2.98, 4.98, z)], (1, 0, 0), 0.34, ORANGE); t.ribbon(k, [(2.98, 0.02, z), (2.98, 2.5, z), (2.98, 4.98, z)], (-1, 0, 0), 0.34, ORANGE); t.ribbon(k, [(-2.98, 0.02, z), (0, 0.02, z), (2.98, 0.02, z)], (0, 1, 0), 0.34, ORANGE)
    for i, z in enumerate((3.4, 6.8, 10.2)):
        t.disc_lamp(k, (0, 5.0, z), (0, -1, 0), 0.42, WARMLIT, 9.0, 9.0)
    [t.disc_lamp(k, (x, 0.0, z), (0, 1, 0), 0.16, MINT, 1.8, 4.0, CREAM) for x, z in ((-2.5, 3.4), (2.5, 6.8), (-2.5, 10.2), (2.5, 12.8))]
    t.stripes(k, [(2.97, 0.7, 0.2), (2.97, 0.7, 2.8), (2.97, 3.9, 5.6), (2.97, 3.9, 13.8)], (-1, 0, 0), w=0.20); t.stripes(k, [(-2.97, 3.9, 0.2), (-2.97, 3.9, 13.8)], (1, 0, 0), w=0.20)
    [t.suit(k, (-2.98, 0.55, z), (1, 0, 0), c) for z, c in ((2.35, ORANGE), (5.95, CREAM), (9.9, TEAL))]; t.suit(k, (2.98, 0.55, 8.05), (-1, 0, 0), ORANGE); k.block((-2.7, 1.4, 2.35), (0.7, 1.9, 0.9), "cloth suit")
    with k.here(2.98, 3.3, 270):                                             # a wall of dials, a pressure clock, and a wheel nobody turned back
        k.T("white", mf.box(1.5, 1.2, 0.14).move(0, 1.0, 0.07), RUST); [k.card("dials:%d" % i, (0, 1.32 + 0.56 * i, 0.15), (0, 0, 1), 1.08, 0.5) for i in range(2)]
    k.round_card("gauge", (2.965, 1.5, 11.4), (-1, 0, 0), 0.42, 20); k.T("steel", mf.torus(0.46, 0.05, 20, 6).rotate(x=90).move(1.9, 2.9, 13.86), "#e8503a"); [k.T("steel", rod((1.9 - 0.42 * math.cos(a), 2.9 - 0.42 * math.sin(a), 13.86), (1.9 + 0.42 * math.cos(a), 2.9 + 0.42 * math.sin(a), 13.86), 0.03), "#e8503a") for a in (0.4, 1.45, 2.5)]
    for y, c in ((4.72, ORANGE), (4.50, CREAM)):
        k.pipe([(-2.8, y, 0.2), (-2.8, y, 13.8)], 0.07, c, 3.4); k.pipe([(2.8, y, 0.2), (2.8, y, 13.8)], 0.07, c, 3.4)
    [k.T("wood", mf.box(0.42, 0.40, 1.7).move(2.74, 0, z), BROWN) or k.T("velvet", mf.box(0.46, 0.10, 1.76).move(2.74, 0.40, z), RUST) or k.block((2.74, 0.25, z), (0.46, 0.5, 1.76), "wood bench") for z in (1.6, 10.9)]
    [k.T("leather", mf.box(0.12, 0.10, 0.30).rotate(y=a).move(x, 0.5, z), c) for x, z, a, c in ((2.7, 1.2, 80, BROWN), (2.74, 1.45, 60, BROWN), (2.72, 10.6, 95, PINK))]
    t.globe(k, (-2.4, 3.2, 13.7), 0.15, "#ff5a3a", 3.0, 6.0, (-2.4, 3.2, 13.98), GRAB); t.globe(k, (0.55, 3.2, 13.7), 0.15, "#7af0a0", 3.0, 6.0, (0.55, 3.2, 13.98), GRAB); k.paint("arrow6", (1.6, 0.03, 9.0), (0, 1, 0), 0.55, 90, up=(0, 0, 1)); k.paint("tag6:2", (-2.96, 2.75, 3.9), (1, 0, 0), 0.8)
    k.poster("nova:2", (-1.6, 1.8, 0.04), (0, 0, 1), 1.1, 1.1, -3, None)


# =============================================================================================== 03 the hull
def skin3(k, f, a0, a1, z0, z1, color, out=0.03, step=1.75):
    """A band of paint on the round body of the ship, from angle a0 to a1 and along z."""
    A, Z = np.linspace(a0, a1, max(2, int(abs(a1 - a0) / 8) + 2)), np.linspace(z0, z1, max(2, int(abs(z1 - z0) / step) + 1)); P, N = zip(*[f.side(a, z, out) for a in A for z in Z]); P, N = np.array(P), np.array(N); m = len(Z); I = np.array([v for i in range(len(A) - 1) for j in range(m - 1) for q in [i * m + j] for v in ((q, q + 1, q + m + 1), (q, q + m + 1, q + m))]); T = P[I[0]]; I = I if np.cross(T[1] - T[0], T[2] - T[0]) @ N[0] > 0 else I[:, ::-1]; tinted(k, mf.Mesh(P, I, N, np.zeros((len(P), 2))), rgb(color))


def fin(k, f, ang, z0, z1, out, back, tint=ORANGE, rim=CREAM):
    """A swept fin on the body."""
    p0, n = f.side(ang, z0, -0.2); p1, _ = f.side(ang, z1, -0.2); s = np.cross(n, [0, 0, 1.0]); tip = f.side(ang, z1 + back, out)[0]; low = f.side(ang, z1 + back * 0.35, out)[0]; Q = [p0, p1, tip, low]; w = 0.28
    for e in (-1, 1):
        A = [q + s * e * w * (1.0 if j < 2 else 0.35) for j, q in enumerate(Q)]; m = t.flat_(A, s * e, False); tinted(k, m, rgb(tint))
    for a, b in ((p0, low), (low, tip), (tip, p1)):
        k.T("white", mf.beam(tuple(a), tuple(b), 0.5, 0.34), rim)


def d03(k, key, f):
    sky_a(k, 300.0, 340); G = R(6)
    for i, (a, w, c) in enumerate(((29, 5, RUST), (35, 5, ORANGE), (41, 5, AMBER), (-26, 6, ORANGE), (-33, 4, RUST))):    # racing stripes along the ship
        skin3(k, f, a, a + w, 14.6, 84.4, c)
    for z in (22.0, 38.0, 54.0, 70.0):                                       # a plastic hoop round the body every sixteen meters
        skin3(k, f, -75, 88, z - 0.45, z + 0.45, CREAM, 0.05, 0.9)
        for a in range(-60, 85, 12):
            p, n = f.side(a, z, 0.07); k.T("steel", octa(p, 0.09), CHROME)
    for i, z in enumerate(np.arange(18.5, 84, 6.6)):                         # portholes: warm light, somebody's evening behind it
        for a, r in ((22 if i % 2 else 19, 0.85), (-17 if i % 2 else -20, 0.70)):
            if a < 0 and i % 3 == 2:
                continue
            p, n = f.side(a, z, 0.0); t.port(k, p, n, r, (ORANGE, CREAM)[i % 2], 8, 0.14, CHROME); k.glow(k._disc(p + n * 0.05, n, r * 0.99, 20), "#ffcf80", 1.05); k.halo(p + n * 0.3, r * 2.2, "#ffc070", 0.22, n); up = unit(np.cross(n, [0, 0, 1.0])); up = up if up[1] > 0 else -up; q = i % 4; sil = "#7a3a2a"
            side = np.array([0, 0, 1.0]); at = lambda u, v: p + n * 0.07 + side * u * r + up * v * r                                                                     # noqa: E731
            if q == 0:
                k.glow(t.flat_([at(0.42 * math.cos(b), 0.05 + 0.42 * math.sin(b)) for b in np.arange(12) * math.pi / 6], n, False), sil); k.glow(t.flat_([at(-0.6, -0.76), at(0.6, -0.76), at(0.4, -0.3), at(-0.4, -0.3)], n, False), sil)
            elif q == 1:
                k.glow(t.flat_([at(-0.5, 0.5), at(0.5, 0.5), at(0.06, -0.05), at(-0.06, -0.05)], n, False), sil); k.glow(t.flat_([at(-0.05, 0.0), at(0.05, 0.0), at(0.05, -0.6), at(-0.05, -0.6)], n, False), sil); k.glow(t.flat_([at(-0.35, -0.72), at(0.35, -0.72), at(0.3, -0.58), at(-0.3, -0.58)], n, False), sil)
            elif q == 2:
                [k.glow(t.flat_([at(u - 0.05, -0.7), at(u + 0.05, -0.7), at(u + 0.05, h), at(u - 0.05, h)], n, False), sil) for u, h in ((-0.4, 0.1), (0.0, 0.5), (0.35, -0.1))]; [k.glow(t.flat_([at(u + 0.16 * math.cos(b), h + 0.16 * math.sin(b)) for b in np.arange(8) * math.pi / 4], n, False), sil) for u, h in ((-0.4, 0.15), (0.0, 0.55), (0.35, -0.05))]
            z % 13 < 6.7 and k.lamp(p + n * 1.2, "#ffc070", 5.0, 7.0)
    fin(k, f, 58, 24, 34, 7.5, 5.0); fin(k, f, 58, 60, 70, 7.5, 5.0); fin(k, f, -52, 40, 49, 6.0, 4.5, RUST)
    for ang, z, s in ((50, 47.0, 1.7), (-42, 28.0, 1.2), (47, 77.5, 1.3)):   # dishes that listen for the echo
        p, n = f.side(ang, z); d = unit(n + np.array([-0.2, 0.25, -0.5])); q = p + n * 1.3 * s; k.T("steel", rod(p, q, 0.10 * s), CHROME); M = t.turn(q, d); k.T("white", mf.lathe([(0.15 * s, 0.0), (0.8 * s, 0.22 * s), (1.25 * s, 0.62 * s)], 18, cap_ends=False).transform(M), CREAM); k.T("white", mf.lathe([(0.14 * s, 0.03), (0.8 * s, 0.25 * s), (1.25 * s, 0.63 * s)], 18, cap_ends=False).transform(M).flip(), ORANGE); k.T("steel", rod(q, q + d * 1.1 * s, 0.03 * s), CHROME); k.glow(mf.sphere(0.12 * s, 8, 6).move(*(q + d * 1.1 * s)), "#ff5a3a", 1.2); k.halo(q + d * 1.1 * s, 0.6 * s, "#ff5a3a", 0.3)
    for ang, z, h in ((66, 40, 4.0), (62, 41.2, 2.6), (64, 74, 3.4), (-60, 60, 3.2)):
        p, n = f.side(ang, z); k.T("steel", rod(p, p + n * h, 0.035), CHROME); k.glow(mf.sphere(0.10, 7, 5).move(*(p + n * h)), "#ff6a3a", 1.3); k.halo(p + n * h, 0.5, "#ff6a3a", 0.3)
    for ang, z in ((-3, 23.0), (12, 47.5), (-1, 67.5)):                      # hatches with wheels
        p, n = f.side(ang, z); M = t.turn(p, n); k.T("white", mf.lathe([(1.0, 0.0), (0.95, 0.14), (0.70, 0.20), (0.0, 0.22)], 20, cap_ends=False).transform(M), RUST); k.T("steel", mf.torus(0.34, 0.045, 16, 5).move(0, 0.34, 0).transform(M), CHROME); [k.T("steel", rod(*[(M @ np.array([e * 0.32 * math.cos(b), 0.34, e * 0.32 * math.sin(b), 1]))[:3] for e in (-1, 1)], 0.028), CHROME) for b in (0.3, 1.87)]
    for i, z in enumerate((26.0, 34.0, 44.0, 58.0, 74.0)):                   # little yellow lamps that lead along the rails
        p, n = f.side(-1, z); t.globe(k, p + n * 0.35, 0.13, "#ffd84a", 3.0, 6.0, p, CREAM, 0.4)
    for y, z0, z1, r in ((-24, 14.8, 60.0, 0.16), (-24.8, 30.0, 84.0, 0.11)):  # a pipe along the belly
        a = np.array([f.side(y, z, 0.18)[0] for z in np.linspace(z0, z1, 12)]); k.P(hose(a, [r], 7), CREAM)
    front3(k, f); far3(k, f)


def plate3(k, c, r, door, z, s, tint="#f4dcc0"):
    """A round end wall of the ship around a square door. s: the way it looks along z."""
    n = 64; a = np.arange(n) * 2 * math.pi / n + 0.049; d = np.stack([np.cos(a), np.sin(a)], 1); q = np.array(door, float); inner = q + d * (1.33 / np.abs(d).max(1))[:, None]; o = q - np.array(c, float); b = (d * o).sum(1); L = -b + np.sqrt(np.maximum(b * b - (o @ o - r * r), 0)); outer = q + d * L[:, None]; T = np.linspace(0, 1, 9) ** 1.3; P = np.concatenate([inner + (outer - inner) * t_ for t_ in T]); Q = np.concatenate([P, np.full((len(P), 1), z)], 1); I = np.array([v for i in range(len(T) - 1) for j in range(n) for e, g in [(i * n + j, i * n + (j + 1) % n)] for v in ((e, g, g + n), (e, g + n, e + n))]); w = Q[I[0]]; I = I if np.cross(w[1] - w[0], w[2] - w[0])[2] * s > 0 else I[:, ::-1]
    k.pk_skin(mf.Mesh(Q, I, np.tile([0, 0, float(s)], (len(Q), 1)), Q[:, :2]), ("hull", tint), None); X = np.eye(4); X[:3, 3] = (c[0], c[1], z); k.T("white", mf.torus(r, 0.42, 56, 6).rotate(x=90).transform(X), ORANGE); k.T("white", mf.torus(r - 1.1, 0.10, 56, 4).rotate(x=90).transform(X), CREAM)


def front3(k, f):
    """The bar seen from outside: a neon glass as high as a house over the door."""
    plate3(k, (-5.0, 12.0), 15.2, (-7.0, 13.3), 84.34, -1); plate3(k, (2.0, 12.0), 13.4, (-1.0, 13.3), 14.66, 1)
    A = np.radians(np.linspace(35, 295, 37)); L = k.sun_dir                  # the round body of the bar behind its front, only its outside, with its own light (no lamp of the bake reaches it)
    for (r0, z0), (r1, z1), c in (((15.2, 84.34), (17.2, 85.3), RUST), ((17.2, 85.3), (18.5, 87.0), CREAM), ((18.5, 87.0), (19.0, 89.2), CREAM), ((19.0, 89.2), (19.0, 91.2), ORANGE), ((19.0, 91.2), (19.0, 103.0), CREAM), ((19.0, 103.0), (19.0, 105.0), AMBER), ((19.0, 105.0), (19.0, 116.0), CREAM), ((19.0, 116.0), (15.0, 121.0), RUST)):
        q = math.hypot(r1 - r0, z1 - z0); P = np.array([(-5.0 + r * math.cos(a), 12.0 + r * math.sin(a), z) for r, z in ((r0, z0), (r1, z1)) for a in A]); N = np.array([(math.cos(a) * (z1 - z0) / q, math.sin(a) * (z1 - z0) / q, -(r1 - r0) / q) for _ in (0, 1) for a in A]); I = np.array([v for j in range(36) for v in ((j, j + 1, j + 38), (j, j + 38, j + 37))]); w = P[I[0]]; I = I if np.cross(w[1] - w[0], w[2] - w[0]) @ N[I[0][0]] > 0 else I[:, ::-1]
        m = mf.Mesh(P, I, N, P[:, :2]); m.C[:, :3] = np.float32(np.clip(rgb(c) * (0.26 + 0.86 * np.clip(N @ L, 0, 1))[:, None] + [0.03, 0.03, 0.08], 0, 1)); k.B("glow", m)
    X = np.eye(4); X[:3, 3] = (-14.0, 15.6, 84.24); k.T("black", mf.cylinder(5.0, 0.10, 40).rotate(x=90).transform(X), "#2c1a3c"); k.T("white", mf.torus(5.0, 0.20, 36, 5).rotate(x=90).transform(X), AMBER)
    for a in np.arange(30) * math.pi / 15:
        p = np.array([-14.0 + 4.72 * math.cos(a), 15.6 + 4.72 * math.sin(a), 84.10]); k.glow(mf.sphere(0.11, 6, 4).move(*p), "#ffe0a0", 1.3)
    z = 84.12; n = np.array([0, 0, -1.0]); X = lambda x, y: np.array([x, y, z])                                                                                 # noqa: E731
    c = (-14.5, 15.0); glass = [(-3.0, 3.4), (3.0, 3.4), (0.16, 0.2), (0.16, -3.2), (1.7, -3.8), (-1.7, -3.8), (-0.16, -3.2), (-0.16, 0.2)]; P = [X(c[0] + u, c[1] + v) for u, v in glass]
    for a, b in zip(P, P[1:] + P[:1]):
        k.glow(rod(a + n * 0.14, b + n * 0.14, 0.085), "#ff7ab0", 1.3); k.halo((a + b) / 2 + n * 0.2, np.linalg.norm(b - a) * 0.62, "#ff5a9a", 0.14, n)
    for v, w, col in ((2.5, 2.05, "#ffb03a"), (1.8, 1.45, "#ff8a3a"), (1.1, 0.85, "#ff5a3a")):
        k.glow(rod(X(c[0] - w, c[1] + v) + n * 0.14, X(c[0] + w, c[1] + v) + n * 0.14, 0.07), col, 1.3)
    o = X(c[0] + 1.3, c[1] + 4.2); A = np.arange(13) * math.pi / 6; [k.glow(rod(o + n * 0.14 + 0.62 * np.array([math.cos(a), math.sin(a), 0]), o + n * 0.14 + 0.62 * np.array([math.cos(b), math.sin(b), 0]), 0.06), "#8af06a", 1.3) for a, b in zip(A[:-1], A[1:])]; k.glow(rod(X(c[0] - 0.6, c[1] + 0.6) + n * 0.16, X(c[0] + 2.4, c[1] + 6.0) + n * 0.16, 0.05), "#fff0c0", 1.3); k.glow(mf.disc(0.22, 12).transform(frame(o + n * 0.12, n, (0, 1, 0))), "#ff4a3a", 1.2)
    k.halo(X(*c) + n * 0.6, 7.5, "#ff6a9a", 0.26, n); k.lamp(X(*c) + n * 2.2, "#ff7ab0", 26.0, 16.0)
    for q, col in ((2.05, ORANGE), (2.4, AMBER), (2.75, CREAM)):             # rings of bulbs round the door, a carpet of light in front of it
        t.ribbon(k, [(-7 + q * math.sin(a), 13.3 + q * math.cos(a), z + 0.12) for a in np.linspace(0, 2 * math.pi, 41)], n, 0.30, col, 0.05)
    for a in np.arange(24) * math.pi / 12:
        p = np.array([-7 + 2.4 * math.sin(a), 13.3 + 2.4 * math.cos(a), z]); k.glow(mf.sphere(0.10, 7, 5).move(*(p + n * 0.12)), "#ffe0a0", 1.3); k.halo(p + n * 0.2, 0.34, "#ffd080", 0.3, n)
    k.lamp((-7, 13.3, 82.4), WARMLIT, 26.0, 14.0); [k.lamp((x, 13.0, 16.6), WARMLIT, 14.0, 10.0) for x in (-1.0,)]; t.globe(k, (-2.9, 15.0, 15.4), 0.24, WARMLIT, 14.0, 12.0, (-2.9, 15.0, 14.6), ORANGE); t.globe(k, (0.9, 15.0, 15.4), 0.24, WARMLIT, 0, 12.0, (0.9, 15.0, 14.6), ORANGE)


def far3(k, f):
    """Out there: a chain of buoys, a taxi, a bath, two moons. Known sizes, so that the big thing behind them is big."""
    L = k.sun_dir; G = R(3)
    for i, (x, y, z) in enumerate(((-26, 16, 24), (-27, 10, 38), (-27, 17, 52), (-26, 9, 66), (-26, 16, 80))):
        k.T("white", mf.lathe([(0.0, -0.9), (0.55, -0.35), (0.62, 0.0), (0.55, 0.35), (0.0, 0.9)], 12, cap_ends=False).move(x, y, z), (ORANGE, CREAM)[i % 2]); k.glow(mf.sphere(0.2, 8, 6).move(x, y + 1.05, z), GRAB, 1.3); k.halo((x, y + 1.05, z), 1.1, GRAB, 0.3, (1, 0, 0)); [k.T("steel", rod((x, y, z), (x + 1.2 * math.cos(a), y - 0.5, z + 1.2 * math.sin(a)), 0.04), CHROME) for a in (0.3, 2.4, 4.5)]
    with k.here(-38.0, 44.0, 200, 5.0, roll=-14.0, pitch=8.0):               # the van's cousin: a taxi that took the wrong exit
        k.T("white", mf.box(2.3, 0.9, 5.0).move(0, 0.5, 0), GRAB); k.T("white", mf.box(2.0, 0.85, 2.6).move(0, 1.4, -0.2), CREAM); [k.T("black", mf.box(2.04, 0.55, 1.05).move(0, 1.55, z), "#3a2a4a") for z in (-0.85, 0.42)]; [k.T("black", mf.cylinder(0.42, 0.3, 12).rotate(z=90).move(e * 1.25, 0.45, z), "#2a2030") for e in (-1, 1) for z in (-1.6, 1.6)]; [k.glow(mf.sphere(0.2, 8, 5).move(e * 0.8, 0.95, 2.5), "#fff0b0", 1.3) for e in (-1, 1)]; k.halo((0, 0.95, 3.0), 2.2, "#ffe0a0", 0.3); k.T("white", mf.box(0.7, 0.3, 0.4).move(0, 2.25, -0.2), ORANGE)
    with k.here(-33.0, 63.0, 30, 19.0, roll=24.0, pitch=-20.0):              # a bath with somebody's duck
        k.T("white", mf.lathe([(0.5, 0.0), (0.85, 0.35), (0.95, 0.9), (1.02, 0.92)], 16, cap_ends=False).scale(1.0, 1, 1.75), CREAM); k.T("white", mf.lathe([(0.0, 0.62), (0.88, 0.62)], 16, cap_ends=False).scale(1.0, 1, 1.75).flip(), TEAL); k.P(mf.sphere(0.22, 9, 6).move(0, 0.85, 0.4), GRAB); k.P(mf.sphere(0.13, 8, 5).move(0, 1.1, 0.52), GRAB); k.P(octa((0, 1.1, 0.68), 0.05), "#ff6a2a")
    t.moon(k, (-120, 62, 170), 14.0, seed=4, lit=L); t.moon(k, (-95, -60, 120), 6.0, "#ff9a6a", "#c85a4a", 9, 16, L)
    for i in range(16):
        a = i / 16; t.rock(k, (-70 - 40 * math.sin(a * 5 + 1), -34 + 18 * math.sin(a * 9), 10 + 150 * a), G.uniform(0.8, 2.6), i, ("#c8a890", "#a88a90", "#d8b890")[i % 3], L, sub=1)


# =============================================================================================== 04 the bar
def d04(k, key, f):
    sky_a(k, 280.0, 150); x, z0, z1 = f.BAR
    for z in f.BAR_WINDOWS:
        t.port(k, (-19.98, 4.7, z), (1, 0, 0), 2.82, ORANGE, 20, 0.22, CHROME); k.lamp((-18.6, 5.2, z), "#a8b4ff", 16.0, 11.0)
    for i, z in enumerate((90.0, 98.0, 106.0, 114.0)):                       # bottles between the windows, on glowing shelves, up to the ceiling
        w = 1.9; k.T("wood", mf.box(0.30, 6.0, w + 0.24).move(-19.86, 1.35, z), BROWN)
        for j in range(3):
            k.card("shelf6:%d" % ((i + j) % 2), (-19.70, 2.40 + 1.95 * j, z), (1, 0, 0), w, w); t.strip(k, (-19.62, 1.46 + 1.95 * j, z - w / 2), (-19.62, 1.46 + 1.95 * j, z + w / 2), "#ffb050", 0.02)
        k.lamp((-18.8, 3.4, z), "#ffb050", 9.0, 7.0)
    k.mass(-19.7, 0, 87.6, -18.95, 1.05, 116.4, ("panel", "#8a4a30"), ("panel", "#f0b070"), name="wood shelf", step=1.6); G = R(4)
    for i in range(34):                                                      # real ones on the back bar
        z = 88.0 + i * 0.82 + G.uniform(-0.15, 0.15); h = G.uniform(0.34, 0.60); c = (RUST, "#2fa89a", AMBER, "#8a5ad0", "#e84a5a", CREAM)[i % 6]; r = G.uniform(0.07, 0.11); k.T("white", mf.lathe([(r, 0.0), (r, h * 0.55), (r * 0.35, h * 0.74), (r * 0.35, h), (0.0, h)], 8, cap_ends=False).move(-19.32 + G.uniform(-0.12, 0.12), 1.05, z), c)
    # the counter: padded front, a chrome rail for the feet, a line of light under its lip, a round nose at each end
    for i in range(16):
        z = z0 + 0.75 + 1.5 * i; k.T("velvet", mf.box(0.14, 0.62, 1.34).move(x + 0.60, 0.26, z), (RUST, ORANGE, AMBER, ORANGE)[i % 4])
    k.T("white", mf.box(1.42, 0.10, z1 - z0 + 0.1).move(x + 0.02, 0.98, (z0 + z1) / 2), CREAM); t.strip(k, (x + 0.68, 0.94, z0 + 0.1), (x + 0.68, 0.94, z1 - 0.1), "#ffc070", 0.022); [k.lamp((x + 1.1, 0.80, z), "#ffb050", 4.0, 4.5) for z in np.arange(z0 + 2, z1, 4.0)]
    k.T("steel", rod((x + 0.95, 0.22, z0 + 0.2), (x + 0.95, 0.22, z1 - 0.2), 0.035), CHROME); [k.T("steel", rod((x + 0.95, 0.22, z), (x + 0.62, 0.22, z), 0.025), CHROME) for z in np.arange(z0 + 1.5, z1, 3.0)]
    for z in (z0, z1):
        t.lathe(k, [(0.71, 0.0), (0.71, 0.98), (0.76, 0.98), (0.76, 1.08), (0.0, 1.085)], (x + 0.02, 0, z), ORANGE, 20); k.block((x, 0.54, z), (1.1, 1.08, 1.1), "wood counter")
    for i, z in enumerate((96.4, 104.6, 109.6)):                             # taps on the barkeeper's side
        k.T("steel", mf.lathe([(0.13, 0.0), (0.09, 0.05), (0.07, 0.42), (0.0, 0.44)], 12, cap_ends=False).move(x - 0.44, 1.08, z), CHROME); [k.T("steel", rod((x - 0.44, 1.42, z + e), (x - 0.14, 1.36, z + e), 0.03), CHROME) or k.P(mf.sphere(0.055, 8, 6).move(x - 0.44, 1.62, z + e), c) or k.P(rod((x - 0.44, 1.45, z + e), (x - 0.44, 1.6, z + e), 0.015), CREAM) for e, c in ((-0.13, ORANGE), (0.13, TEAL))]
    for i in range(7):                                                       # globes low over the counter, like a row of moons
        z = z0 + 1.7 + i * 3.42; t.globe(k, (x + 0.15, 3.45, z), 0.34, WARMLIT, 15.0, 9.0, (x + 0.15, 9.0, z), (ORANGE, CREAM)[i % 2], 0.34)
    for i, m in enumerate(k.cur.marks[n] for n in ("stool%d" % (j + 1) for j in range(8))):
        t.tulip(k, m["x"], m["z"], tint=(ORANGE, RUST, AMBER, RUST)[i % 4])
    [t.regular(k, kind, k.cur.marks["stool%d" % s]["x"], k.cur.marks["stool%d" % s]["z"], yaw, 0.70, solid=False) for kind, s, yaw in (("blob", 2, 250), ("radio", 5, 300), ("cactus", 7, 262))]
    # the ceiling: a pit of plastic rings with an exploding chandelier, over a dance floor that glows
    c = np.array([-3.0, 9.0, 103.0])
    for r0, r1, h, col in ((6.4, 5.6, 0.10, RUST), (5.6, 4.7, 0.34, ORANGE), (4.7, 3.7, 0.55, AMBER), (3.7, 2.6, 0.38, CREAM)):
        k.T("white", mf.lathe([(r1, 0.0), (r1, -h), (r0, -h), (r0, 0.0)], 32, cap_ends=False).move(*c), col)
    k.glow(mf.lathe([(2.6, -0.02), (0.0, -0.02)], 24, cap_ends=False).move(*c), "#ffc880", 0.95); t.sputnik(k, (c[0], 6.3, c[2]), 1.75, 24, "#ffeccc", 80.0, 18.0, (c[0], 9.0, c[2]))
    q = 0
    for i in range(-4, 5):                                                   # the dance floor: tiles of light
        for j in range(-4, 5):
            if i * i + j * j > 17:
                continue
            q += 1; col = ("#ffb84a", "#ff7a4a", "#fff0c8", "#48d0c0", "#ff6a9a")[(i * 2 + j * 3) % 5]; e = 0.86 if (i * 7 + j * 5) % 4 else 1.12; k.glow(mf.box(0.90, 0.03, 0.90).select(np.arange(12) >= 0).move(c[0] + i * 1.0, 0.0, c[2] + j * 1.0), col, e * 0.92)
    k.T("steel", mf.lathe([(4.75, 0.0), (4.70, 0.05), (4.55, 0.05), (4.5, 0.0)], 40, cap_ends=False).move(c[0], 0, c[2]), CHROME); [k.lamp((c[0] + u, 0.7, c[2] + v), "#ffc8a0", 4.0, 6.0) for u, v in ((-2, -2), (2, 2), (2, -2), (-2, 2))]
    # the east side: a sunset over a planet, three round sofas in lit coves, a jukebox, lava lamps as tall as people
    k.card("sunburst", (5.98, 5.6, 104.6), (-1, 0, 0), 11.0, 5.5, off=0.03); [k.T("white", mf.beam(a, b, 0.24, 0.20), ORANGE) for a, b in (((5.93, 2.8, 99.0), (5.93, 2.8, 110.2)), ((5.93, 8.4, 99.0), (5.93, 8.4, 110.2)), ((5.93, 2.7, 99.0), (5.93, 8.5, 99.0)), ((5.93, 2.7, 110.2), (5.93, 8.5, 110.2)))]
    for i, (z, y0) in enumerate(((92.2, 0), (101.0, 0), (113.2, 0))):
        t.booth(k, 3.75, z, 270, 1.05, tint=(RUST, "#c8602e", "#8a3a5a")[i]); [t.drink(k, 3.75 + 0.3 * math.sin(a), 0.76, z + 0.3 * math.cos(a), i + int(a)) for a in (0.5, 3.1)]; t.globe(k, (3.75, 2.9, z), 0.24, ("#ffd8a0", "#ffc8b8", "#d8c0ff")[i], 11.0, 7.0, (3.75, 9.0, z), CREAM)
    t.regular(k, "lamp", 5.1, 92.0, 270, 0.44, False); t.regular(k, "arm", 5.1, 113.6, 262, 0.40, False)
    [t.lava(k, x_, 0, z_, h, s, 7.0, 7.0) for x_, z_, h, s in ((5.3, 86.0, 2.1, 0), (5.3, 98.4, 1.7, 1), (5.3, 109.8, 2.1, 2), (-19.0, 86.4, 1.9, 1), (-19.0, 117.8, 1.9, 0))]
    with k.here(5.3, 96.0, 270):                                             # the jukebox
        P = [(-0.75, 0.0), (0.75, 0.0), (0.75, 1.15)] + [(0.75 * math.cos(a), 1.15 + 0.75 * math.sin(a)) for a in np.linspace(0, math.pi, 9)[1:]]; F, B = (t.flat_([(u, v, d) for u, v in P], (0, 0, s), False) for d, s in ((0.35, 1), (-0.35, -1))); k.T("white", F, ORANGE); [k.T("white", mf.beam((a[0], a[1], 0), (b[0], b[1], 0), 0.72, 0.10, up=(a[0] + b[0], (a[1] + b[1]) - 1.6, 0)), CREAM) for a, b in zip(P[2:-1], P[3:])]; [k.T("white", mf.box(0.10, 1.15, 0.72).move(e * 0.75, 0, 0), CREAM) for e in (-1, 1)]; k.card("jukebox6", (0, 0.97, 0.37), (0, 0, 1), 1.46, 1.90); k.halo((0, 1.2, 0.6), 1.6, "#ff9ac0", 0.30); k.lamp((0, 1.3, 1.0), "#ff8ab0", 9.0, 6.0); k.block((0, 0.97, 0), (1.6, 1.94, 0.8), "plastic jukebox")
    # walls: big soft stripes from the south door round to the north one; suits at the door; loudspeakers
    t.stripes(k, [(-19.9, 7.9, 85.03), (-12.0, 7.9, 85.03), (-10.6, 5.2, 85.03), (-3.2, 5.2, 85.03), (-1.6, 7.9, 85.03), (5.9, 7.9, 85.03)], (0, 0, 1), w=0.42, r=1.6); t.stripes(k, [(5.9, 7.9, 118.97), (4.6, 7.9, 118.97), (4.6, 4.2, 118.97), (-0.8, 4.2, 118.97), (-2.4, 7.4, 118.97), (-19.8, 7.4, 118.97)], (0, 0, -1), w=0.42, r=1.6)
    t.port(k, (-7.0, 1.3, 85.0), (0, 0, 1), 1.86, ORANGE, 0, 0.14); t.port(k, (2.0, 1.2, 119.0), (0, 0, -1), 1.72, ORANGE, 0, 0.14); [t.suit(k, (x_, 0.35, 85.03), (0, 0, 1), c_) for x_, c_ in ((-11.2, ORANGE), (-12.3, CREAM), (-3.2, TEAL))]
    [t.cone(k, p, n, 0.62, "#ffb070", BROWN, "#ffd890") for p, n in (((-1.2, 2.3, 85.02), (0, 0, 1)), ((0.4, 2.3, 85.02), (0, 0, 1)), ((-5.6, 2.2, 118.98), (0, 0, -1)), ((-7.2, 2.2, 118.98), (0, 0, -1)))]; k.poster("nova:0", (-13.4, 3.0, 118.95), (0, 0, -1), 2.6, 2.6, 0, None); k.poster("nova:3", (-10.2, 3.0, 118.95), (0, 0, -1), 2.6, 2.6, 0, None); k.poster("nova:1", (-16.0, 3.4, 85.05), (0, 0, 1), 2.4, 2.4, 0, None)
    t.disc_lamp(k, (-11.8, 5.0, 118.98), (0, 0, -1), 0.3, WARMLIT, 9.0, 8.0); t.disc_lamp(k, (-14.6, 5.2, 85.02), (0, 0, 1), 0.3, WARMLIT, 9.0, 8.0)
    for xx, zz in ((-9.6, 89.6), (-9.6, 112.6), (3.0, 88.2), (-7.6, 116.8)):  # recessed lamps in the shag
        t.disc_lamp(k, (xx, 9.0, zz), (0, -1, 0), 0.5, "#ffe8cc", 26.0, 13.0)
    for i, (xx, zz) in enumerate(((-9.0, 95.0), (1.2, 95.6), (-9.0, 110.6), (1.2, 110.6))):    # mushroom pillars: the roof grows out of the floor
        k.T("white", mf.lathe([(0.66, 0.0), (0.60, 0.10), (0.40, 0.45), (0.34, 1.2), (0.34, 5.4), (0.50, 6.8), (1.05, 8.1), (2.10, 8.98)], 20, cap_ends=False).move(xx, 0, zz), CREAM); [k.T("white", mf.lathe([(q0 + 0.03, h0), (q1 + 0.03, h1)], 20, cap_ends=False).move(xx, 0, zz), col) for q0, h0, q1, h1, col in ((0.34, 2.2, 0.34, 2.6, RUST), (0.34, 2.6, 0.34, 3.0, ORANGE), (0.34, 3.0, 0.34, 3.4, AMBER))]; k.P(mf.lathe([(0.355, 1.42), (0.40, 1.44), (0.40, 1.50), (0.355, 1.52)], 20, cap_ends=False).move(xx, 0, zz), CHROME); k.block((xx, 3.5, zz), (0.62, 7.0, 0.62), "plastic pillar"); k.block((xx, 8.2, zz), (2.2, 1.6, 2.2), "plastic pillar")
    for i, (xx, zz, r_, h_) in enumerate(((3.4, 104.4, 0.62, 5.2), (4.3, 105.8, 0.40, 6.4), (2.9, 106.4, 0.34, 4.2), (-7.2, 91.2, 0.46, 6.2), (-5.9, 90.4, 0.32, 5.3))):    # small planets on strings
        k.P(rod((xx, 9.0, zz), (xx, h_, zz), 0.012), CREAM); k.T("white", mf.sphere(r_, 16, 10).move(xx, h_, zz), (ORANGE, TEAL, AMBER, PLUM, CREAM)[i]); i in (0, 3) and k.T("white", mf.lathe([(r_ * 1.35, -0.015), (r_ * 1.9, -0.015), (r_ * 1.9, 0.015), (r_ * 1.35, 0.015)], 28, cap_ends=False).rotate(x=18, z=14).move(xx, h_, zz), AMBER)
    t.stripes(k, [(-7.0, 0, 85.6), (-7.0, 0, 90.6), (-1.4, 0, 94.6), (4.0, 0, 97.2), (4.0, 0, 107.0), (2.0, 0, 111.0), (2.0, 0, 118.4)], (0, 1, 0), (RUST, ORANGE, AMBER, CREAM), 0.34, 2.6, 0.012)
    for i, (xx, zz) in enumerate(((-8.8, 92.8), (-6.6, 112.6), (-1.6, 90.4), (0.4, 115.6))):
        table(k, xx, zz, 0.42, h=1.04, tint=(CREAM, ORANGE)[i % 2]); [t.tulip(k, xx + 0.9 * math.sin(a), zz + 0.9 * math.cos(a), tint=(AMBER, RUST)[j]) for j, a in enumerate((i + 0.4, i + 3.0))]


# =============================================================================================== 05 ups and downs
def living(k, up):
    """A sitting room; seen from the lever it stands on the floor and hangs from the ceiling (where it is somebody else's floor)."""
    c = (RUST, TEAL)[up]; k.T("velvet", mf.lathe([(2.6, 0.0), (2.6, 0.04), (0.0, 0.045)], 28, cap_ends=False).move(-3.6, 0, 6.4), c); k.T("velvet", mf.lathe([(1.8, 0.045), (1.8, 0.05), (0.0, 0.055)], 24, cap_ends=False).move(-3.6, 0, 6.4), AMBER)


def d05(k, key, f):
    H = 14.0; c = (1.0, 129.5)
    for up in (0, 1):                                                        # the same party twice: once on the floor, once on the ceiling
        with k.here(c[0], c[1], 0, H if up else 0.0, roll=180.0 if up else 0.0):
            for r, col in ((2.9, ORANGE), (2.35, AMBER), (1.8, CREAM), (1.25, RUST)):    # rings on the floor round the lever, as a target
                t.ribbon(k, [(r * math.sin(a), 0.0, r * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 41)], (0, 1, 0), 0.34, col, 0.012)
            t.booth(k, -5.3, -7.0, 45, 1.0, tint=(RUST, "#2f9a90")[up]); t.ball_chair(k, 6.3, -4.6, 250, tint=(CREAM, ORANGE)[up], inside=(ORANGE, CREAM)[up]); t.ball_chair(k, 6.5, 6.9, 215, tint=(ORANGE, CREAM)[up], inside=(CREAM, TEAL)[up])
            for x, z, q in ((-6.9, 1.6, 0), (7.0, 1.2, 2)):
                t.lava(k, x, 0, z, 1.7, q + up, 7.0, 7.0)
            t.desk(k, 7.2, 0, -8.2, 270, 1.9, 1.0, 0.8, up); t.amp(k, -7.0, 0, 6.6, 90, 1.1, up); t.amp(k, -7.0, 1.21, 6.6, 84, 0.8, 1 + up, False); table(k, 4.6, -7.9, 0.42, h=0.5, tint=AMBER)
            [t.lily(k, x, z, 1.5, q + up, lean=(l, 0.1), pot=True) for x, z, q, l in ((-7.2, 8.9, 0, 0.4), (7.4, 9.0, 2, -0.4))]
    for i, z in enumerate((123.0, 129.5, 136.0)):                            # lamps on both walls halfway: nobody can tell which way is up
        t.disc_lamp(k, (-7.0, 7.0, z), (1, 0, 0), 0.55, WARMLIT, 26.0, 14.0); t.disc_lamp(k, (9.0, 7.0, z), (-1, 0, 0), 0.55, "#c8a8ff" if i == 1 else WARMLIT, 26.0, 14.0)
    t.sputnik(k, (1, 10.4, 129.5), 1.0, 16, "#ffe0a0", 30.0, 14.0, (1, 14.0, 129.5)); k.lamp((1, 3.2, 129.5), WARMLIT, 16.0, 11.0)
    t.stripes(k, [(-6.97, 0.3, 119.7), (-6.97, 0.3, 121.0), (-6.97, 4.6, 124.6), (-6.97, 4.6, 134.0), (-6.97, 13.4, 138.0), (-6.97, 13.4, 139.4)], (1, 0, 0), w=0.36, r=1.8); t.stripes(k, [(8.97, 13.4, 119.7), (8.97, 13.4, 121.0), (8.97, 9.6, 124.6), (8.97, 9.6, 134.0), (8.97, 0.6, 138.0), (8.97, 0.6, 139.4)], (-1, 0, 0), w=0.36, r=1.8)
    for i, (p, n, s) in enumerate((((-6.96, 3.0, 128.4), (1, 0, 0), 0), ((-6.96, 11.0, 127.6), (1, 0, 0), 180), ((8.96, 3.0, 130.6), (-1, 0, 0), 0), ((8.96, 11.6, 130.0), (-1, 0, 0), 180), ((5.4, 3.4, 139.46), (0, 0, -1), 0), ((3.6, 11.2, 139.46), (0, 0, -1), 180), ((-4.6, 3.0, 119.54), (0, 0, 1), 0), ((5.6, 10.6, 119.54), (0, 0, 1), 180))):
        k.poster("nova:%d" % (i % 4), p, n, 1.6, 1.6, s, None)
    for x, y, z, d, n in ((-7, 2.6, 132.4, "z", 1), (-7, 6.0, 137.6, "y", 1), (9, 3.4, 126.6, "y", -1), (9, 6.2, 135.6, "z", -1), (-7, 9.6, 131.0, "z", 1), (9, 9.4, 121.6, "z", -1), (-7, 6.6, 121.2, "y", 1), (9, 2.4, 133.4, "z", -1)):
        f.handle(k, (x, y, z), (0, 0, 1) if d == "z" else (0, 1, 0), (n, 0, 0), 1.6)
    [f.handle(k, (x, y, 139.5), (0, 1, 0), (0, 0, -1), 1.4) for x, y in ((-5.2, 7.9), (-0.8, 7.9), (-0.8, 4.2), (-5.2, 3.6))]
    # 0.5.1: yellow means hold, and here one may be anywhere: four poles from the floor to the ceiling, bars between them, pipes along the walls, a ring round the chandelier, handles and stools on both floors
    for z in (125.3, 133.7):
        [f.bar(k, (x, 0, z), (x, H, z), 0.04) for x in (-2.6, 4.6)]; f.bar(k, (-2.6, 7.0, z), (4.6, 7.0, z), 0.035, ends=False)
    [f.bar(k, (x, 13.4, 121.4), (x, 13.4, 137.6), 0.035, ends=False) for x in (-2.6, 4.6)]
    for x, y, a, b in ((-6.8, 5.1, 121.6, 138.4), (-6.8, 9.0, 124.4, 138.4), (8.8, 5.0, 121.0, 138.4), (8.8, 8.9, 123.2, 138.4)):
        f.bar(k, (x, y, a), (x, y, b), 0.06, "#ffb81e", ends=False); [k.P(rod((x, y, z), (x + (0.22 if x > 0 else -0.22), y, z), 0.05), "#e07a2a") for z in (a + 0.3, (a + b) / 2, b - 0.3)]
    A = [2 * math.pi * i / 8 for i in range(9)]; Q = [(1 + 1.3 * math.sin(a), 10.4, 129.5 + 1.3 * math.cos(a)) for a in A]; [f.bar(k, p, q, 0.035, ends=False, seg=6) for p, q in zip(Q[:-1], Q[1:])]; [k.P(rod((1, 10.4, 129.5), Q[i], 0.02), "#e07a2a") for i in (0, 2, 4, 6)]; f.bar(k, (1, 10.7, 129.5), (1, H, 129.5), 0.04); k.block((1, 10.4, 129.5), (0.5, 0.5, 0.5), "metal lamp")
    for up, P in ((0, ((-5.2, 129.6, 2), (6.9, 128.4, 2), (4.2, 138.6, 0), (-1.4, 138.7, 0))), (1, ((-4.8, 126.4, 2), (-4.8, 132.6, 2), (6.8, 127.2, 2), (6.8, 133.0, 2), (1.0, 135.6, 0)))):
        [f.handle(k, (x, H * up, z), (0, 0, 1) if q else (1, 0, 0), (0, 1 - 2 * up, 0), 1.6) for x, z, q in P]
    with k.here(c[0], c[1], 0, H, roll=180.0):                               # a round of stools on the ceiling
        [t.tulip(k, 3.0 * math.sin(a), 3.0 * math.cos(a), tint=(ORANGE, TEAL)[i % 2]) for i, a in enumerate((0.7, 1.9, 4.38, 5.58))]
    for x, y, z, u in ((1.0, 0.0, 137.0, 1), (1.0, H, 122.8, -1)):           # the second lever by the far wall, the third one upside down
        [t.ribbon(k, [(x + r * math.sin(a), y, z + r * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 25)], (0, u, 0), 0.22, col, 0.012) for r, col in ((1.25, ORANGE), (0.95, CREAM), (0.65, RUST))]
    t.port(k, (2.0, 1.2, 119.5), (0, 0, 1), 1.72, ORANGE, 0, 0.14); t.port(k, (-3.0, 7.8, 139.5), (0, 0, -1), 1.72, GRAB, 0, 0.14); [t.strip(k, (-3 + a, 0.02, 139.42), (-3 + a, 5.8, 139.42), "#ffb84a", 0.03) for a in (-0.5, 0.5)]; k.lamp((-3, 8.0, 137.8), WARMLIT, 16.0, 9.0); k.paint("arrow6", (-3.0, 4.4, 139.46), (0, 0, -1), 0.9, 90)
    for i, (p, n) in enumerate((((-6.98, 8.8, 123.2), (1, 0, 0)), ((8.98, 6.0, 127.8), (-1, 0, 0)), ((8.98, 7.6, 127.0), (-1, 0, 0)), ((-6.98, 7.4, 126.6), (1, 0, 0)))):
        t.cone(k, p, n, 0.62, "#ffb070", (BROWN, CREAM)[i % 2], "#ffd890")


# =============================================================================================== 06 the circus
def d06(k, key, f):
    M = k.M; c, r = f.C6, f.R6; space.heaven(k, (c[0], 6, c[1]), 260); A = np.radians(np.arange(24) * 15.0 + 0.0)
    t.ribs(k, c, r, 14.0, 26.0, 0, np.radians(np.arange(12) * 30.0 + 15.0), (0.36, 0.68), 0.40, "#c8503a", CREAM, steps=8)
    for a in np.radians(np.arange(187.5, 353.0, 15.0)):                  # posts between the panes of the west
        p = np.array([c[0] + 21.7 * math.sin(a), 0, c[1] + 21.7 * math.cos(a)]); p[0] < -6.6 and k.T("white", mf.beam((p[0], 2.3, p[2]), (p[0], 14.0, p[2]), 0.36, 0.36), "#d8402e")
    for y, col in ((2.45, AMBER), (8.0, CREAM), (14.0, AMBER)):
        a = np.radians(np.linspace(188, 352, 23)); P = np.stack([c[0] + 21.6 * np.sin(a), np.full(23, y), c[1] + 21.6 * np.cos(a)], 1); [k.T("white", mf.beam(tuple(p), tuple(q), 0.26, 0.30), col) for p, q in zip(P[:-1], P[1:])]
    # the seats of the east, three steps high, somebody still in them; bulbs along every step
    for i, (rr, h) in enumerate(((17.0, 0.0), (18.5, 0.55), (20.0, 1.10))):
        a0, a1, n = 24.0, 156.0, 11
        for j in range(n):
            if j == 5:
                continue
            a = math.radians(a0 + (a1 - a0) * (j + 0.5) / n); w = rr * math.radians((a1 - a0) / n) * 1.04
            with k.here(c[0] + (rr + 0.75) * math.sin(a), c[1] + (rr + 0.75) * math.cos(a), math.degrees(a) + 180):
                h and k.mass(-w / 2, 0, -0.75, w / 2, h, 0.75, ("panel", ("#d8583a", "#f4c878")[(i + j) % 2]), ("planks", "#e0b888"), name="wood step", step=1.5, solid=False); k.block((0, max(h, 0.1) / 2, 0), (w, max(h, 0.1), 1.5), "wood step")
                [k.glow(octa((u * w / 4, h + 0.02, 0.76), 0.06), "#ffe0a0", 1.3) for u in (-1, 1)]
        t.theater(k, c, rr + 0.95, h, a0, a1, 33, ("#7a4ab0", "#d8582e", "#2f9a90")[i], skip=(15, 16, 17))
    for i in range(6):                                                       # the wall of the tent: broad stripes, and four banners of the star of the evening
        a0 = math.radians(15.0 * (2 * i + 1) - 7.5); a1 = a0 + math.radians(15.0); p, q = (np.array([c[0] + 21.55 * math.sin(a), 0, c[1] + 21.55 * math.cos(a)]) for a in (a0, a1)); m_ = (p + q) / 2; nn = unit(np.array([c[0], 0, c[1]]) - m_); w_ = np.linalg.norm(q - p) * 0.98; t.ribbon(k, [m_ + [0, y, 0] for y in np.linspace(2.5, 13.9, 8)], nn, w_, ("#d8482e", "#e8a838", "#2f9a90")[i % 3], 0.05)
    t.crown(k, c, r, 14.0, 26.0, 24, AMBER, 0.26, only=lambda a: 8 < math.degrees(a) < 172, bulbs="#ffe0a0")
    for i, a in enumerate((52.5, 82.5, 112.5, 142.5)):
        n_ = -np.array([math.sin(math.radians(a - 7.5)), 0, math.cos(math.radians(a - 7.5))]); p = np.array([c[0], 0, c[1]]) - n_ * 21.15; k.poster("nova:%d" % i, p + [0, 8.4, 0], n_, 4.4, 4.4, 0, None); k.T("white", mf.box(4.9, 0.22, 0.22).transform(frame(p + n_ * 0.12 + [0, 10.7, 0], n_, (0, 1, 0))), AMBER); k.T("white", mf.box(4.9, 0.22, 0.22).transform(frame(p + n_ * 0.12 + [0, 6.0, 0], n_, (0, 1, 0))), AMBER)
    for i in range(11):                                                      # little flags from the masts to the middle of the roof
        a = math.radians(10 + 32.7 * i); A_, B_ = np.array([c[0] + 19.4 * math.sin(a), 14.0, c[1] + 19.4 * math.cos(a)]), np.array([c[0] + 2.0 * math.sin(a), 24.6, c[1] + 2.0 * math.cos(a)]); k.cable(A_, B_, 1.6, 0.014, CREAM, 8)
        for j in range(9):
            u = (j + 0.5) / 9; p = A_ + (B_ - A_) * u - [0, 1.6 * 4 * u * (1 - u), 0]; d_ = unit(B_ - A_) * 0.30; k.P(t.flat_([p - d_, p + d_, p - [0, 0.75, 0]], np.cross(d_, [0, 1.0, 0])), (ORANGE, CREAM, TEAL, AMBER, "#d8482e")[(i + j) % 5])
    [t.regular(k, kind, c[0] + rr * math.sin(math.radians(a)), c[1] + rr * math.cos(math.radians(a)), a + 180, h, False) for kind, rr, a, h in (("arm", 17.8, 60, 0.42), ("cactus", 19.3, 118, 0.95), ("lamp", 20.8, 76, 1.5), ("blob", 17.8, 136, 0.42))]
    # the ring: a curb with stars, sand of light, a pedestal in the middle
    k.T("white", mf.lathe([(9.2, 0.0), (9.2, 0.42), (8.8, 0.48), (8.6, 0.42), (8.6, 0.0)], 48, cap_ends=False).move(c[0], 0, c[1]), "#d8402e"); [k.glow(t.flat_([(c[0] + 9.22 * math.sin(a) + 0.16 * math.cos(b) * math.cos(a) * s, 0.22 + 0.16 * math.sin(b) * s, c[1] + 9.22 * math.cos(a) - 0.16 * math.cos(b) * math.sin(a) * s) for b, s in zip(np.arange(10) * math.pi / 5 + math.pi / 2, [1, 0.45] * 5)], (math.sin(a), 0, math.cos(a)), False), "#ffe08a", 1.15) for a in np.arange(24) * math.pi / 12]
    for r0, r1, col in ((8.6, 7.6, CREAM), (7.6, 6.6, "#2fa090"), (6.6, 4.6, "#f0c070"), (4.6, 3.6, "#d8582e"), (3.6, 2.2, CREAM)):
        P = [(c[0] + (r0 + r1) / 2 * math.sin(a), 0.0, c[1] + (r0 + r1) / 2 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 33)]; t.ribbon(k, P, (0, 1, 0), r0 - r1, col, 0.015)
    k.pk_disc(c, 1.7, 0.5, ("dance", "#ffd070"), ("panel", "#d8402e"), 24); k.mark("echo", c[0], c[1], 180)
    for i in range(8):                                                       # striped masts to hold on to; yellow bars at three heights
        a = math.radians(22.5 + 45 * i); p = np.array([c[0] + 19.4 * math.sin(a), 0, c[1] + 19.4 * math.cos(a)]); n = -np.array([math.sin(a), 0, math.cos(a)]); [k.T("white", mf.cylinder(0.17, 1.8, 10, False).move(p[0], 1.75 * j, p[2]), (CREAM, "#e8502e")[j % 2]) for j in range(8)]; k.block((p[0], 7, p[2]), (0.34, 14.0, 0.34), "metal mast"); t.globe(k, (p[0], 14.3, p[2]), 0.34, WARMLIT, 26.0, 15.0, (p[0], 13.9, p[2]), AMBER) if i in (0, 1, 2, 3) else t.globe(k, (p[0], 14.3, p[2]), 0.30, "#ffb0a0", 0, 15.0, (p[0], 13.9, p[2]), AMBER)
        [f.handle(k, p + n * 0.10 + [0, y, 0], np.cross(n, [0, 1.0, 0]), n, 1.4) for y in (3.0, 5.6, 9.4)]
    # hoops with bulbs, trapezes, lights on their yokes: a show about to start
    for i, (a, rr, y, q, tilt) in enumerate(((300, 9.0, 9.0, 1.7, 20), (250, 12.0, 14.0, 1.9, -30), (40, 9.0, 13.0, 1.7, 40), (110, 10.0, 8.5, 1.6, 0), (180, 8.0, 15.0, 1.9, 60), (340, 13.5, 6.0, 1.5, 15))):
        p = np.array([c[0] + rr * math.sin(math.radians(a)), y, c[1] + rr * math.cos(math.radians(a))]); X = np.eye(4); m = mf.torus(q, 0.10, 26, 6).rotate(x=90 + tilt, y=a).move(*p); k.T("white", m, (AMBER, "#e8502e", TEAL, CREAM)[i % 4]); U = mf.torus(q, 0.01, 12, 3).rotate(x=90 + tilt, y=a).move(*p).P[::3][:12]; [k.glow(octa(v, 0.10), "#ffe8b0", 1.3) for v in U]; k.halo(p, q * 1.25, "#ffc070", 0.10, unit(np.array([math.sin(math.radians(a)), 0.3, math.cos(math.radians(a))])))
    for x, z, y in ((4.0, 156.0, 12.0), (-9.0, 169.0, 11.0), (5.0, 170.0, 15.0)):
        [k.P(rod((x + e * 0.7, y, z), (x + e * 0.5, 24.0, z), 0.02), CREAM) for e in (-1, 1)]; k.P(rod((x - 0.9, y, z), (x + 0.9, y, z), 0.05), GRAB); k.block((x, y, z), (1.8, 0.1, 0.1), "metal rail")
    for a, col in ((60, WHITE), (100, "#ffd8a8"), (140, WHITE), (20, "#ffd8a8")):
        p = (c[0] + 19.6 * math.sin(math.radians(a)), 15.4, c[1] + 19.6 * math.cos(math.radians(a))); k.flood(p, (c[0], 1.0, c[1]), col, 200.0, 34.0, 20.0, 0.85, 0.42, 0.13)
    k.lamp((c[0] + 6, 19.0, c[1]), "#ffeccc", 110.0, 30.0); k.lamp((c[0] - 14, 8.0, c[1]), "#a0a8ff", 40.0, 24.0); k.lamp((c[0] + 12, 4.0, c[1] - 9), "#ffc8b0", 26.0, 16.0); k.lamp((c[0] + 12, 4.0, c[1] + 9), "#ffc8b0", 26.0, 16.0)
    for z, s in ((139.9, 1), (183.75, -1)):                                  # the two doors: stars of bulbs
        y = 11.8 if s > 0 else 9.2; t.port(k, (-3.0, y, z + s * 0.12), (0, 0, s), 1.72, GRAB, 0, 0.16); k.lamp((-3.0, y, z + s * 1.8), WARMLIT, 14.0, 9.0); [f.handle(k, (-3 + e * 2.9, y, z + s * 0.25), (0, 1, 0), (0, 0, s), 1.5) for e in (-1, 1)]; [k.glow(mf.sphere(0.11, 7, 5).move(-3 + 2.6 * math.sin(a), y + 2.6 * math.cos(a), z + s * 0.4), "#ffe0a0", 1.3) for a in np.arange(14) * math.pi / 7]
    L = k.sun_dir; t.moon(k, (-120, 40, 150), 11.0, seed=2, lit=L); t.moon(k, (-90, -20, 215), 4.0, "#8ad0c8", "#4a9a98", 3, 14, L); k.M = M
