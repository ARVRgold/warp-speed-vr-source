"""build_floor5_dress - what stands, hangs and shines in DEEP CUTS: lamps, things made of music, and the small stories. build_floor5.py makes the shells and the marks."""
import math

import numpy as np

import pitkit as pk
import build_floor5_life as life
import build_floor5_sea as sea
import build_floor5_sky as sky
from build_floor5_life import BRASS, REEF, SILVER, anchor, boulder, brain, bubbles, cassette, chain, chandelier, clam, cones, curve3, drum, fan, flat_, hose, lamp, lantern, mics, onto, organ, oval_card, piano, pick, sax, smoothed, tape, tinted, tuba, vinyl  # noqa: F401
from pitkit import frame, mf, octa, rgb, rod, smoothstep, unit  # noqa: F401

GRAB, WEAK, WHITE, TURQ, PINK, LIME, GOLD = "#ffd21e", "#ff3a2a", "#fff6e4", "#2fe0d8", "#ff5fb0", "#b8f04a", "#ffc23a"


def on(k, f, *a, y=None, **kw):
    """Put a thing of life onto the bed: f(k, x, z, ...)."""
    x, z = a[:2]; f(k, *a, y=k.gy(x, z) + (y or 0.0), **kw)


def grow(k, rows):
    """Many things at once: (kind, x, z, size, seed or yaw)."""
    for kind, x, z, s, q in rows:
        y = k.gy(x, z)
        if kind == "cones":
            cones(k, x, z, s, q, y)
        elif kind == "mics":
            mics(k, x, z, s, q, y)
        elif kind == "brain":
            brain(k, x, z, s, q, y)
        elif kind == "fan":
            fan(k, x, z, s, q * 40.0, q, y)
        elif kind == "tuba":
            tuba(k, x, z, s, q, y, roll=((q * 7) % 24) - 12)
        elif kind == "sax":
            sax(k, x, z, s, q, y, roll=((q * 5) % 20) - 10)
        elif kind == "clam":
            clam(k, x, z, s, q, y, pearl=("#fff0c8", "#8ff0ff", "#ffb0e0")[int(x * 3 + z) % 3])
        elif kind == "rock":
            boulder(k, x, z, s, int(q), y)
        elif kind == "tape":
            tape(k, x, z, s, 4, int(q), y)
        elif kind == "organ":
            organ(k, x, z, s, int(q), y)


def shaft(k, x, z, top, low, r0, r1, color, a=0.28, dx=0.0, dz=0.0, lamp_=0.0):
    k.light_beam((x, top, z), (x + dx, low, z + dz), r0, r1, color, a, 0.03, 3); lamp_ and k.lamp((x + dx * 0.5, (top + low) / 2 + 2, z + dz * 0.5), color, lamp_, abs(top - low) + 4)


def rib(k, f, z, hole=5.0, mid=6.2, thick=1.5):
    """06: a wall of rock across the canyon with a hole in it (the plug is a Prop)."""
    c, w, y = float(f.mid6(z)), float(f.half6(z)) + 1.5, float(f.fall(z)); h = hole / 2; out = [(-w, y - 2.5), (w, y - 2.5), (w, y + 27), (-w, y + 27)]; cut = [(-h, y + mid - h), (h, y + mid - h), (h, y + mid + h), (-h, y + mid + h)]; lines = [(1.0, 0.0, u) for u in np.arange(-w + 2, w - 0.5, 2.6)] + [(0.0, 1.0, v) for v in np.arange(y - 0.4, y + 26.5, 2.6)]; P, I = pk.tessellate(out, [cut], lines); P = np.asarray(P, float); I = np.asarray(I)
    d = np.maximum(np.abs(P[:, 0]), np.abs(P[:, 1] - y - mid)) - h; keep = smoothstep(0.1, 3.0, d)
    for s in (-1, 1):
        q = np.c_[P[:, 0] + c, P[:, 1], np.full(len(P), z + s * thick)]; q[:, 2] += s * keep * 2.6 * np.clip(0.45 + 0.9 * sea.fbm(q, 6.0, 30 + s, 3), -0.1, 1.2); T = q[I]; J = I if np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0])[2] * s > 0 else I[:, ::-1]; m = mf.Mesh(q, J, None, np.c_[P[:, 0], P[:, 1]]); m = m.recompute_normals() or m; k.pk_skin(m, ("rock", "#4a88a8"), "mesh")
        Z_ = z + s * (thick + 0.16)
        for q in range(4):                                                   # a frame round the hole, striped, with lamps: here the way goes on
            A, B = (np.array([c + x_ * (h + 0.42), y + mid + y_ * (h + 0.42), Z_]) for x_, y_ in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))[q:q + 2]); L_ = B - A; [k.T("brass", mf.beam(A + L_ * r_ / 5, A + L_ * (r_ + 1) / 5, 0.84, 0.40), ("#ffb838", "#3a2a44")[(r_ + q) % 2]) for r_ in range(5)]
            [k.glow(mf.sphere(0.27, 6, 3).move(*(A + L_ * r_ / 4 + [0, 0, s * 0.28])), "#ffe08a", 1.25) for r_ in range(4)]
        k.halo((c, y + mid, Z_ + s * 0.3), 5.6, "#ffcf5a", 0.20, (0, 0, s))
    e = [np.array([c + u, v, z - thick - 0.02]) for u, v in cut]; k.pk_skin(k._strip(e, np.array([0, 0, 1.0]), 2 * thick + 0.04, True, np.array([c, y + mid, z])), ("tin", "#c88a4a"), "mesh"); k.lamp((c, y + mid, z - 5), "#ffcf5a", 90, 16); k.lamp((c, y + mid, z + 5), "#ffcf5a", 60, 14)


# =============================================================================================== 01 the pier
def van(k, x, z, yaw, y):
    """The tour van, brakes gone, lamps on."""
    with k.here(x, z, yaw, y):
        w, h, L = 2.0, 1.75, 4.8; side = [(-L / 2, 0.45), (L / 2 - 0.05, 0.45), (L / 2, 0.95), (L / 2 - 0.25, 1.15), (L / 2 - 0.95, 2.15), (-L / 2 + 0.1, 2.2)]
        for e in (-1, 1):
            k.card("bus", (e * w / 2, 1.32, -0.42), (e, 0, 0), 3.85, 1.72); k.P(flat_([(e * (w / 2 - 0.01), v, u) for u, v in side], (e, 0, 0), False), "#e8b02e")
        for (a, b), (c, d) in zip(side, side[1:] + side[:1]):
            n = np.array([0, c - a, -(d - b)]) * -1.0; n = n if n @ np.array([0, (b + d) / 2 - 1.3, (a + c) / 2]) > 0 else -n; k.P(flat_([(-w / 2, b, a), (w / 2, b, a), (w / 2, d, c), (-w / 2, d, c)], n, False), "#e8b02e" if b > 0.9 else "#d8402e")
        n = unit(np.array([0, 0.70, 1.0])); k.P(flat_([(-0.86, 1.22, L / 2 - 0.28), (0.86, 1.22, L / 2 - 0.28), (0.80, 2.05, L / 2 - 0.86), (-0.80, 2.05, L / 2 - 0.86)] + n * 0.02, n, False), "#2a5a78"); k.P(flat_([(-0.6, 1.22, L / 2 - 0.28), (-0.3, 1.22, L / 2 - 0.28), (0.1, 2.05, L / 2 - 0.86), (-0.2, 2.05, L / 2 - 0.86)] + n * 0.035, n, False), "#7ac0d8")
        [k.T("rubber", mf.cylinder(0.40, 0.26, 12).rotate(z=90).move(e * 0.98 + 0.13, 0.40, q)) for e in (-1, 1) for q in (-1.5, 1.45)]; [k.T("steel", mf.cylinder(0.20, 0.28, 8).rotate(z=90).move(e * 0.99 + 0.14, 0.40, q), SILVER) for e in (-1, 1) for q in (-1.5, 1.45)]; k.T("steel", mf.box(2.1, 0.18, 0.12).move(0, 0.42, L / 2 + 0.02), SILVER); k.T("steel", mf.box(2.1, 0.18, 0.12).move(0, 0.42, -L / 2 - 0.02), SILVER)
        for e in (-1, 1):
            p = (e * 0.68, 0.80, L / 2 + 0.02); k.glow(mf.cylinder(0.17, 0.06, 12).rotate(x=90).move(*p), "#fff2b8", 1.2); k.halo((p[0], p[1], p[2] + 0.12), 0.8, "#ffe69a", 0.55); k.light_beam(p, (e * 1.1, 0.35, L / 2 + 8.0), 0.14, 1.25, "#ffe69a", 0.34); k.glow(mf.box(0.24, 0.16, 0.05).move(e * 0.8, 0.85, -L / 2 - 0.02), WEAK, 1.0)
        k.lamp((0, 0.9, L / 2 + 1.0), "#ffe69a", 26, 13); drum(k, -0.35, -0.6, 0.42, 0.40, 20, 2.18, solid=False); k.boxed(1.0, 0.45, 0.6, "tourcase:0", 0.3, 2.2, 0.5); k.T("wood", rod((-0.7, 2.2, -1.4), (-0.7, 2.2, 1.2), 0.03)); k.T("wood", rod((0.7, 2.2, -1.4), (0.7, 2.2, 1.2), 0.03)); k.block((0, h * 0.62, 0), (w + 0.1, 2.2, L + 0.1), "metal van")


def d01(k, key, f):
    with k.here(y=8.0):
        sky.night(k)
    for a in ((11.0, -14.6, 12.8, 14.6), (-12.8, -14.6, -11.0, 14.6), (-11.0, 13.0, 11.0, 14.6), (-11.0, -14.6, 11.0, -13.0)):                      # the breakwater round the pier
        k.mass(a[0], 7.4, a[1], a[2], 8.72, a[3], ("quay", "#6fa8a0"), ("quay", "#a8c0b0"), None, True, "stone wall", 3.0)
    y = 10.2; van(k, -7.6, -9.0, 62, y); W = "#8a5a38"
    for x in (-9.6, -3.4, 3.4, 9.6):                                         # posts of the pier, dressed in shells
        for z in (-9.0, -4.6, 0.4):
            if abs(x) < 4 and z < -4:
                continue
            g0 = k.gy(x, z); k.T("wood", mf.cylinder(0.30, y - 0.25 - g0 + 0.3, 9, False).move(x, g0 - 0.3, z), W); k.T("iron", mf.cylinder(0.34, 0.22, 9, False).move(x, 7.2, z)); k.block((x, (y + g0) / 2, z), (0.5, y - g0, 0.5), "wood post"); [pick(k, (x + 0.31 * math.cos(a), h, z + 0.31 * math.sin(a)), (math.cos(a), 0, math.sin(a)), 0.30, REEF[int(h * 7) % 6], h) for a, h in ((x + z, 2.2 + abs(z) * 0.15), (x - z + 2, 4.4))]
    for z in (-10.5, -7.6, -1.2):                                            # beams under the deck
        k.T("wood", mf.box(21.6, 0.30, 0.26).move(0, y - 0.56, z), W)
    for a, b in (((-1.5, -6.0), (1.5, -6.0)), ((-1.5, -3.0), (1.5, -3.0)), ((-1.5, -6.0), (-1.5, -3.0)), ((1.5, -6.0), (1.5, -3.0))):                # the hole: yellow edge, light from below
        a, b = np.array(a), np.array(b); n = 6
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; k.T("wood", mf.beam((p[0], y + 0.03, p[1]), (q[0], y + 0.03, q[1]), 0.24, 0.07), GRAB if i % 2 else "#2a2438")
    shaft(k, 0, -4.5, 10.3, 1.5, 1.2, 2.6, "#9ff0e0", 0.30, 0.8, 2.2); k.lamp((0, 9.2, -4.5), "#8ff0e0", 14, 8)
    for x, z in ((-10.2, 0.4), (10.2, 0.4), (10.2, -11.8), (-3.4, -12.2), (3.6, -12.2), (3.4, 0.55), (-3.4, 0.55)):
        lantern(k, x, z, y, 3.0, "#ffb84a", 15, 10)
    [k.bulbs(a, b, 9, "#ffcf7a", 0.5, 0.0, 5.0, 99, ("#ffcf7a", "#ff8a6a", "#8ff0e0", "#ffcf7a", "#ff8ac0")) for a, b in (((-10.2, y + 3.0, 0.4), (-3.4, y + 3.0, 0.55)), ((-3.4, y + 3.0, 0.55), (3.4, y + 3.0, 0.55)), ((3.4, y + 3.0, 0.55), (10.2, y + 3.0, 0.4)), ((10.2, y + 3.0, 0.4), (10.2, y + 3.0, -11.8)), ((10.2, y + 3.0, -11.8), (3.6, y + 3.0, -12.2)))]
    with k.here(2.9, -8.6, 215, y):                                          # the fins lie on a fish box
        k.crate(1.0, 0.62, 0.7, tint="#c88a4a")
    with k.here(8.2, -9.6, 300, y):
        k.crate(1.2, 0.8, 0.9, tint="#5a9a90"); k.crate(0.9, 0.7, 0.8, 0.1, 0.8, 0.0, 14, tint="#c86a4a"); [k.P(hose([(u, 0.8 + 0.2 * v, 0.62), (u + 0.1, 0.9 + 0.2 * v, 0.95)], [0.07, 0.02], 5), c) for u, v, c in ((-0.3, 0, "#8fd0e0"), (0.05, 0.4, "#ffb0a0"), (0.3, 0.1, "#8fd0e0"))]
    k.T("rubber", mf.torus(0.42, 0.13, 14, 6).move(8.8, y + 0.13, -2.4)); k.T("rubber", mf.torus(0.42, 0.13, 14, 6).move(8.8, y + 0.38, -2.4)); k.block((8.8, y + 0.25, -2.4), (1.0, 0.5, 1.0), "rubber tire")
    # the bed of the harbor
    G = k.gy; k.lamp((0, 6.4, 5), "#8ff0e0", 60, 16); [shaft(k, x, z, 7.9, 0.4, 0.5, 1.5, "#b8fff0", 0.22, 1.2, 1.0) for x, z in ((-6, 4), (3.5, 8.5), (7.5, 5.5), (-1.5, 2.5))]
    with k.here(9.5, 3.2, 262, G(9.5, 3.2)):                                 # the jukebox still plays for the fish
        k.T("wood", mf.box(1.9, 1.95, 0.7).move(0, 0, -0.1), "#7a2a4a"); k.card("jukebox", (0, 1.0, 0.27), (0, 0, 1), 1.9, 1.95); k.block((0, 1.0, 0), (1.9, 2.0, 0.8), "wood jukebox"); k.lamp((0, 1.5, 1.2), "#ffb04a", 18, 9); k.halo((0, 1.3, 0.5), 1.6, "#ffb04a", 0.30); bubbles(k, 0.7, 0.5, 2.0, 7.0, 14, 3)
    for x, z, a, r in ((-8.8, 8.6, 40, 88), (4.6, -9.2, 200, 0), (-2.8, -10.4, 120, 100)):
        with k.here(x, z, a, G(x, z) - 0.06):
            k.cart(rz=r)
    anchor(k, 8.6, 9.2, 1.15, 30, G(8.6, 9.2) - 0.3, roll=22); chain(k, (8.3, 3.4, 9.0), (6.6, 8.6, 11.8), 0.20, 0.5)
    grow(k, [("tape", -9.6, 11.2, 5.5, 1), ("tape", -9.9, 3.2, 6.2, 2), ("tape", 9.6, -1.6, 5.8, 3), ("tape", 1.4, 12.0, 4.6, 4), ("cones", -8.6, -4.6, 1.0, 0), ("mics", 5.2, 11.4, 1.1, 1), ("brain", -9.4, 0.6, 0.9, 2), ("tuba", -9.6, 6.6, 1.0, 100), ("clam", 2.2, -10.6, 0.7, 20), ("brain", 9.8, 6.4, 0.8, 1), ("mics", -5.2, -11.6, 1.0, 3), ("cones", 9.6, -10.8, 1.2, 3)])
    cassette(k, 4.6, G(4.6, 4.0) - 0.15, 4.4, 30, 0, 14, 0.8, 1); drain(k, -4.0, 12.7, 0.0)


def drain(k, x, z, y, r=1.75, color="#8ff0c0"):
    """The mouth of a pipe round a gate (looks along -z), with the friendly fish beside it."""
    k.T("iron", mf.torus(r + 0.18, 0.24, 20, 6).rotate(x=90).move(x, y + 1.3, z), "#8a9a90"); [k.T("steel", octa((x + (r + 0.18) * math.cos(a), y + 1.3 + (r + 0.18) * math.sin(a), z - 0.24), 0.09), SILVER) for a in np.arange(10) * math.pi / 5 + 0.3]; k.lamp((x, y + 1.8, z - 1.6), color, 12, 7); k.decal((x - r - 1.5, y + 1.9, z + 0.18), (0, 0, -1), 1.0, "follow", aspect=2.0); k.halo((x, y + 1.3, z - 0.3), 2.2, color, 0.22)


# =============================================================================================== 02 the forest
def car(k, x, z, yaw, y):
    """Somebody drove a disco into the sea. It is still open."""
    with k.here(x, z, yaw, y, pitch=5, roll=-7):
        c = "#ff5fa8"; L, w = 5.2, 1.0; low = [(-L / 2, 0.35), (-L / 2 - 0.1, 0.80), (-L / 2 + 0.2, 1.02), (-0.95, 1.04), (1.15, 1.00), (L / 2 - 0.1, 0.86), (L / 2 + 0.05, 0.55), (L / 2 - 0.1, 0.35)]; cab = [(-1.35, 1.02), (-0.95, 1.52), (0.35, 1.52), (1.05, 1.00)]
        for e in (-1, 1):
            k.P(flat_([(e * w, v, u) for u, v in low], (e, 0, 0), False), c); k.P(flat_([(e * w * 1.01, v, u) for u, v in ((-L / 2, 0.62), (L / 2 - 0.1, 0.60), (L / 2 - 0.1, 0.68), (-L / 2, 0.72))], (e, 0, 0), False), SILVER); [k.T("steel", rod((e * w * 0.94, v0, u0), (e * w * 0.82, v1, u1), 0.045), SILVER) for (u0, v0), (u1, v1) in ((cab[0], cab[1]), (cab[1], cab[2]), (cab[2], cab[3]))]
            [k.T("rubber", mf.cylinder(0.38, 0.24, 12).rotate(z=90).move(e * 0.98 + 0.12, 0.36, q)) for q in (-1.6, 1.65)]; [k.T("white", mf.cylinder(0.22, 0.26, 10).rotate(z=90).move(e * 0.99 + 0.13, 0.36, q)) for q in (-1.6, 1.65)]; k.glow(mf.cylinder(0.16, 0.05, 10).rotate(x=90).move(e * 0.70, 0.72, L / 2 + 0.03), "#fff2b8", 1.2); k.light_beam((e * 0.7, 0.72, L / 2 + 0.05), (e * 1.3, 1.6, L / 2 + 8), 0.15, 1.5, "#ffe69a", 0.30); k.glow(mf.box(0.3, 0.12, 0.05).move(e * 0.7, 0.82, -L / 2 - 0.12), WEAK, 1.0)
        for (a, b), (c0, d) in zip(low, low[1:] + low[:1]):
            n = np.array([0, c0 - a, -(d - b)]); n = n if n @ np.array([0, (b + d) / 2 - 0.65, (a + c0) / 2]) > 0 else -n
            if b > 0.95 and d > 0.95 and -1.0 < a < 1.2:
                continue
            k.P(flat_([(-w, b, a), (w, b, a), (w, d, c0), (-w, d, c0)], n, False), c)
        k.P(flat_([(-0.82, 1.54, -0.95), (0.82, 1.54, -0.95), (0.82, 1.54, 0.35), (-0.82, 1.54, 0.35)], (0, 1, 0)), c)
        for i in range(4):                                                   # a dance floor inside
            for j in range(3):
                k.glow(mf.box(0.44, 0.03, 0.62).move(-0.69 + 0.46 * i, 0.72, -0.62 + 0.64 * j), (PINK, TURQ, GOLD, LIME)[(i + 2 * j) % 4], 0.95)
        k.T("steel", rod((0, 1.55, -0.3), (0, 1.9, -0.3), 0.03), SILVER); m = mf.sphere(0.46, 12, 8).move(0, 2.32, -0.3); m = m.flat() or m; k.P(m, "#e8f4ff"); g = np.random.default_rng(3); [k.glow(octa(np.array([0, 2.32, -0.3]) + 0.46 * v, 0.055), c_, 1.0) for v, c_ in zip(pk.unit_rows(g.normal(size=(16, 3))), (PINK, TURQ, GOLD, WHITE) * 4)]
        for a, c_ in ((0.6, PINK), (2.1, TURQ), (3.6, GOLD), (5.0, LIME)):
            k.light_beam((0, 2.35, -0.3), (5.5 * math.cos(a), 4.6, 5.5 * math.sin(a) - 0.3), 0.10, 0.9, c_, 0.30)
        k.block((0, 0.7, 0), (2.0, 1.2, L), "metal car"); k.lamp((0, 2.9, 0), PINK, 30, 11)


def d02(k, key, f):
    g = np.random.default_rng(12); G = k.gy; keep = [(m["x"], m["z"], 1.4) for n, m in k.cur.marks.items()] + [(-3.4, 47.4, 4.2), (4, 56, 3), (-4, 16, 3)] + [(x, z, 1.6) for x, z in ((-3.8, 22), (-3.0, 27), (-2.4, 33), (-2.2, 38), (0, 53))]; N = []
    for _ in range(900):
        x, z = g.uniform(-12.2, 8.4), g.uniform(18.5, 56)
        if len(N) < 30 and all(math.hypot(x - a, z - b) > r for a, b, r in keep) and all(math.hypot(x - a, z - b) > 2.7 for a, b in N):
            N.append((x, z))
    for i, (x, z) in enumerate(N):
        y = G(x, z); tape(k, x, z, 15.0 - y, 5 if i % 3 else 7, i, y, 0.55, lean=1.9, seg=12)
    [tape(k, x, z, 15.0 - G(x, z), 4, 60 + i, G(x, z), 0.6, seg=12, reel=False) for i, (x, z) in enumerate(((-7.6, 18.0), (0.8, 18.4), (7.4, 21.4), (-11.6, 22.0)))]
    for x, z, dx, dz, a in ((-2.2, 25, 2.0, 3.0, 0.24), (3.6, 31, 1.6, 2.4, 0.26), (-7.4, 36, 2.2, 1.0, 0.24), (-3.0, 45, 1.2, 1.5, 0.40), (5.0, 47, 1.0, 2.0, 0.24)):
        shaft(k, x, z, 15.4, G(x + dx, z + dz) + 0.2, 0.7, 2.2, "#f4ffb0", a, dx, dz, 24 if z < 28 else 46)
    car(k, -3.4, 47.8, 205, G(-3.4, 47.8) + 0.05); k.lamp((4, 4.5, 54), "#b8f0a0", 30, 12)
    cassette(k, -9.8, G(-9.8, 20.4) - 0.25, 20.4, 60, 0, 12, 1.9, 0); cassette(k, 7.0, G(7.0, 27.4) - 0.3, 27.4, 300, 6, -16, 2.0, 1); cassette(k, -10.6, G(-10.6, 41.0) - 0.2, 41.0, 95, -8, 8, 2.2, 2); cassette(k, 7.4, G(7.4, 44.4) - 0.2, 44.4, 280, 10, 20, 1.8, 0)
    grow(k, [("cones", -10.8, 28.4, 1.6, 1), ("mics", 6.8, 34.6, 1.4, 2), ("brain", -6.4, 25.6, 1.0, 3), ("fan", 6.6, 41.2, 1.6, 2), ("cones", 7.2, 50.4, 1.3, 1), ("mics", -10.8, 50.6, 1.4, 0), ("clam", -7.8, 43.0, 0.9, 130), ("brain", 3.0, 36.4, 0.8, 4), ("sax", 7.4, 23.6, 1.3, 210), ("tuba", -11.0, 34.0, 1.3, 80), ("rock", -11.6, 55.0, 1.9, 3), ("rock", 8.0, 54.8, 1.7, 5), ("clam", 1.4, 50.6, 0.8, 200)])
    k.T("brass", mf.torus(1.95, 0.24, 22, 6).rotate(x=90).move(4, 1.3, 56.5), BRASS); k.decal((1.0, 2.2, 56.2), (0, 0, -1), 0.9, "follow", aspect=2.0); k.halo((4, 1.3, 56.2), 2.4, "#8ff0e0", 0.25)


# =============================================================================================== 03 the ship on its side
def hoop(k, c, n, r, thick=0.12, tint=BRASS, bolts=8):
    """A ring of brass round a hole, flat on its wall."""
    M = frame(np.asarray(c, float), unit(n), (0, 1, 0) if abs(unit(n)[1]) < 0.9 else (0, 0, 1)); k.T("brass", mf.torus(r, thick, 18, 5).rotate(x=90).transform(M), tint); [k.T("brass", octa((M @ [(r + 0.02) * math.cos(a), (r + 0.02) * math.sin(a), thick, 1])[:3], 0.045), "#fff0b0") for a in np.arange(bolts) * 2 * math.pi / bolts]


def d03(k, key, f):
    sky.aquarium(k, 9.32, 83.5, 99.0, 9.0, -1.0, 7.5, ["#1a6a7a", "#2a8a98", "#48b0b0", "#7ad4cc"], n=14, rise=0.8); k.card("weed:0", (15.6, 1.9, 91.3), (-1, 0, 0), 11, 3.4); k.card("shoal", (14.4, 4.4, 93.6), (-1, 0, 0), 4.6, 1.15); tape(k, 12.4, 89.6, 6.0, 3, 91, -0.8, 0.4, seg=8, reel=False); tape(k, 13.0, 95.4, 5.0, 3, 92, -0.8, 0.4, seg=8, reel=False); cones(k, 12.2, 93.6, 0.9, 1, -0.7, solid=False); k.lamp((13, 5.5, 92), "#9ff0e8", 60, 14)
    for i, (side, u, v) in enumerate(f.HOLES):
        c, n = {"L": ((1.5, v, u), (1, 0, 0)), "R": ((6.5, v, u), (-1, 0, 0)), "F": ((v, 0, u), (0, 1, 0)), "C": ((v, 5, u), (0, -1, 0))}[side]; hoop(k, c, n, 0.60, 0.10)
    H = [(u, v) for s, u, v in f.HOLES if s == "R"]                          # the red carpet runs along the right wall: that was the floor once
    P, I = pk.tessellate([(59.5, 0.9), (87.3, 0.9), (87.3, 3.9), (59.5, 3.9)], [[(u + 0.66 * math.cos(a), v + 0.66 * math.sin(a)) for a in np.arange(12) * math.pi / 6] for u, v in H], [(1.0, 0.0, u) for u in np.arange(61, 87, 2.0)]); P = np.asarray(P, float); I = np.asarray(I); Q = np.c_[np.full(len(P), 6.47), P[:, 1], P[:, 0]]; T = Q[I]; I = I if np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0])[0] < 0 else I[:, ::-1]; k.pk_skin(mf.Mesh(Q, I, np.tile([-1.0, 0, 0], (len(Q), 1)), P), ("carpet", "#e83a4a")); [k.T("brass", mf.box(0.05, 0.07, 27.8).move(6.46, v, 73.4), BRASS) for v in (0.86, 3.87)]
    for i, z in enumerate((62.0, 71.0, 81.0)):                               # portraits lie on the floor and hang on the ceiling, all sideways
        k.card("client:%d" % (i % 4), (2.6 if i % 2 else 3.0, 4.97, z + (1.6 if i == 1 else 0)), (0, -1, 0), 1.7, 1.7, up=(1, 0, 0)); k.card("client:%d" % ((i + 2) % 4), (3.0 if i != 1 else 2.6, 0.03, z + (3.2 if i == 0 else 0.6 if i == 2 else -4.2 + 6.0)), (0, 1, 0), 1.7, 1.7, up=(1, 0, 0))
    for z in (60.2, 64.0, 68.3, 73.7, 77.2, 82.6, 86.8):                     # frames of the ship
        for a, b in (((1.56, 0.0), (1.56, 5.0)), ((6.44, 0.0), (6.44, 5.0)), ((1.5, 0.06), (6.5, 0.06)), ((1.5, 4.94), (6.5, 4.94))):
            k.T("brass", mf.beam((a[0], a[1], z), (b[0], b[1], z), 0.22, 0.12), "#c8903a")
    for i, z in enumerate((61.2, 69.6, 76.0, 84.4)):                         # the lamps of the ceiling, which is the left wall now
        c = "#ff4a3a" if i % 2 else "#ffb45a"; p = (1.62, 3.9 if i != 1 else 1.2, z); k.T("brass", mf.torus(0.26, 0.05, 12, 4).rotate(z=90).move(*p), BRASS); k.glow(mf.sphere(0.20, 8, 5).scale(0.6, 1, 1).move(*p), c, 1.1); k.halo((p[0] + 0.15, p[1], z), 1.1, c, 0.45); k.lamp((p[0] + 0.7, p[1], z), c, 11 if i % 2 else 13, 9)
    k.T("brass", hose([(2.0, 4.72, 59.8), (2.0, 4.72, 87.0)], [0.045], 6), BRASS); [k.T("brass", rod((2.0, 4.98, z), (2.0, 4.72, z), 0.03), BRASS) for z in range(61, 87, 4)]
    # the stateroom: bed and table hang on the wall that was the floor (west), the lamp stands out of the east side
    hoop(k, (9.0, 2.5, 92.4), (-1, 0, 0), 2.35, 0.17, BRASS, 14); k.lamp((7.6, 2.8, 92.4), "#7ae0e0", 16, 9); k.light_beam((9.0, 2.5, 92.4), (1.5, 1.4, 91.4), 1.7, 2.6, "#9ff0f0", 0.22, 0.02, 3); k.lamp((1.5, 4.0, 89.0), "#ffb45a", 13, 8)
    # the mirror, with a frame of pearls
    P_ = np.array([(-0.96, 2.4 + 1.5 * math.sin(a), 92.4 + 1.1 * math.cos(a)) for a in np.arange(20) * math.pi / 10]); k.glow(flat_(P_, (1, 0, 0), False), "#3a7a88", 0.9); k.glow(flat_([(-0.945, 1.5, 91.9), (-0.945, 1.8, 91.7), (-0.945, 3.5, 92.6), (-0.945, 3.3, 92.9)], (1, 0, 0), False), "#8fd8dc", 0.9); [k.T("brass", mf.sphere(0.13, 6, 4).move(-0.94, 2.4 + 1.62 * math.sin(a), 92.4 + 1.2 * math.cos(a)), BRASS) for a in np.arange(18) * math.pi / 9]
    with k.here(-1.0, 95.6, 90, 1.0, roll=0):                                # the bed stands out of the wall
        k.T("wood", mf.box(1.5, 0.30, 2.0).rotate(x=-90).move(0, 1.0, 0.15), "#8a5a34"); k.T("cloth", mf.box(1.4, 0.28, 1.9).rotate(x=-90).move(0, 1.0, 0.42), "#e8dcc8"); k.T("cloth", mf.box(1.42, 0.10, 1.2).rotate(x=-90).move(0, 0.62, 0.60), "#c83a4a"); k.block((0, 1.0, 0.35), (1.5, 2.0, 0.7), "cloth bed")
    chandelier(k, 5.0, 95.8, 0.42, 5.0, -1, 6, "#ffd070", 14, False, 1); clam(k, 7.8, 88.6, 0.6, 220, 0.0, "#8ff0ff"); k.card("client:3", (4.2, 2.6, 97.36), (0, 0, -1), 2.2, 2.2); hoop(k, (0.6, 1.3, 97.3), (0, 0, -1), 1.75, 0.16)
    [k.decal((4.0 + dx, y_, z), n, s_, "barnacles") for dx, y_, z, n, s_ in ((-2.48, 0.6, 63.2, (1, 0, 0), 1.0), (-2.48, 4.3, 79.0, (1, 0, 0), 1.2), (2.44, 4.4, 70.0, (-1, 0, 0), 0.9))]


# =============================================================================================== 04 the boilers
def boiler(k, x, z, yaw, y=0.0, r=1.9, L=4.2, fire="#ff8a2a", power=50, solid=True):
    """A boiler that lies on its back: a fire door like a mouth, gauges for eyes."""
    with k.here(x, z, yaw, y):
        k.T("rust", mf.cylinder(r, L, 18, False).rotate(x=90).move(0, r + 0.2, -L), "#a8603a"); [k.T("iron", mf.torus(r * 1.01, 0.10, 18, 4).rotate(x=90).move(0, r + 0.2, -q)) for q in (0.05, L * 0.5, L - 0.1)]; k.T("rust", mf.disc(r, 18).rotate(x=90).move(0, r + 0.2, 0.0), "#8a4a30"); k.card("gauge", (-0.75, r + 0.95, 0.02), (0, 0, 1), 0.85, 0.85); k.card("gauge", (0.75, r + 0.95, 0.02), (0, 0, 1), 0.85, 0.85)
        k.T("iron", mf.box(2.3, 1.15, 0.20).move(0, 0.55, 0.05), "#4a3f4a"); k.glow(flat_([(-0.95, 0.72, 0.17), (0.95, 0.72, 0.17), (0.80, 1.48, 0.17), (-0.80, 1.48, 0.17)], (0, 0, 1), False), fire, 1.1); k.glow(flat_([(-0.6, 0.74, 0.18), (0.6, 0.74, 0.18), (0.35, 1.12, 0.18), (0.1, 0.98, 0.18), (-0.15, 1.25, 0.18), (-0.4, 1.0, 0.18)], (0, 0, 1), False), "#ffe07a", 1.15); [k.T("iron", mf.box(0.09, 0.80, 0.10).move(u, 0.70, 0.22)) for u in np.linspace(-0.8, 0.8, 6)]
        k.halo((0, 1.1, 0.5), 1.7, fire, 0.42); k.lamp((0, 1.2, 1.3), fire, power, 10); [k.T("iron", mf.box(0.4, 0.7, 0.5).move(e * r * 0.6, 0, -q)) for e in (-1, 1) for q in (0.8, L - 0.8)]; solid and k.block((0, r + 0.1, -L / 2), (2 * r, 2 * r + 0.2, L), "metal boiler")


def d04(k, key, f):
    A, B = f.A4, f.B4; boiler(k, 6.9, 111.0, 270, 0, 1.9, 3.8); boiler(k, 6.9, 116.4, 270, 0, 1.9, 3.8); boiler(k, -4.9, 107.4, 90, 0, 1.75, 3.8); boiler(k, -4.9, 114.6, 90, 0, 1.75, 3.8)
    T = "#c87a3a"; [k.pipe(p, 0.26, c, solid=False) for p, c in (([(9.6, 4.2, 111), (9.6, 9.8, 111), (9.6, 9.8, 105.2), (9.6, 17.8, 105.2)], T), ([(10.2, 4.2, 116.4), (10.2, 10.6, 116.4)], "#d8b04a"), ([(-8.4, 4.0, 107.4), (-8.4, 17.8, 107.4)], T), ([(-8.4, 4.0, 114.6), (-8.4, 13.0, 114.6), (-8.4, 13.0, 121.8), (-3.6, 13.0, 122.9)], "#d8b04a"), ([(9.9, 16.6, 104), (9.9, 16.6, 122.6), (5.6, 16.6, 122.8)], "#8ab0a0"), ([(-5.2, 17.2, 99.9), (8.0, 17.2, 99.9)], "#8ab0a0"))]
    for lvl, rows in ((A, (((-4.6, 103.6), (-4.6, 123.4)), ((-4.6, 103.6), (4.2, 103.6)), ((4.2, 99.4), (4.2, 103.6)))), (B, (((6.6, 103.8), (6.6, 119.2)), ((-4.4, 119.2), (6.6, 119.2)), ((-4.4, 119.2), (-4.4, 123.4)), ((6.6, 103.8), (11, 103.8))))):    # no rails: you hop up here out of the water; a striped edge instead
        for a, b in rows:
            a, b = np.array(a), np.array(b); n = int(np.linalg.norm(b - a) / 0.8)
            for i in range(n):
                p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; k.T("iron", mf.beam((p[0], lvl - 0.13, p[1]), (q[0], lvl - 0.13, q[1]), 0.16, 0.30), GRAB if i % 2 else "#2a2438")
    for (x, y, z), n in (((1.0, 1.2, 118.92), (0, 0, -1)), ((-8.98, A + 1.2, 112.0), (1, 0, 0)), ((10.98, B + 1.2, 113.0), (-1, 0, 0))):                   # where the wheels sit
        n = np.array(n, float); c = np.array([x, y, z]) - n * 0.10; s = np.array([n[2], 0, -n[0]]); k.T("iron", mf.cylinder(0.75, 0.10, 14).rotate(x=90).transform(frame(c - n * 0.02, n)), "#5a4a5a"); [k.glow(octa(c + n * 0.10 + 0.66 * (s * math.cos(a) + np.array([0, 1, 0]) * math.sin(a)), 0.05), GRAB, 1.1) for a in np.arange(8) * math.pi / 4]; k.lamp(tuple(np.array([x, y + 0.9, z]) + n * 1.2), "#ffd86a", 8, 6); k.halo((x, y, z), 1.2, GRAB, 0.22)
        if z > 118 and x < 5:                                                # the first one stands on its own post
            k.T("iron", mf.cylinder(0.26, 1.3, 9).move(x, 0, z + 0.45), "#6a5a5a"); k.T("iron", mf.box(0.9, 0.9, 0.30).move(x, 0.9, z + 0.30), "#6a5a5a"); k.block((x, 0.9, z + 0.42), (0.9, 1.8, 0.5), "iron valve")
    for i, z in enumerate((102.6, 106.6, 110.6, 114.6, 118.6)):              # the row of windows near the top: outside it is already day for the fish
        for x, n, q in ((-8.97, 1, 0), (10.97, -1, 0)):
            c = "porthole:%d" % (1 if (i == 3 and n == 1) else 0); k.round_card(c, (x, 14.6, z), (n, 0, 0), 1.05, 20); k.T("brass", mf.torus(1.08, 0.10, 20, 5).rotate(z=90).move(x, 14.6, z), BRASS); i % 2 == 0 and k.light_beam((x + n * 0.1, 14.6, z), (x + n * 6.5, 10.6, z + 0.6), 0.8, 1.5, "#8fe8e0", 0.24)
    k.lamp((1, 15.4, 107), "#a0f0e4", 80, 17); k.lamp((1, 15.4, 116), "#a0f0e4", 80, 17); k.lamp((-6.6, 8.6, 104), "#ffc070", 30, 12); k.lamp((8.6, 14.0, 108), "#ffc070", 30, 12); k.lamp((-6.8, 8.6, 119), "#ffc070", 30, 12); k.lamp((1, 8, 109), "#ffb060", 60, 16); k.lamp((1, 3.6, 104.6), "#ffb060", 24, 12)
    [lamp(k, *p, "#ffb45a", 0) for p in ((-6.6, 10.2, 104), (-6.8, 10.2, 119), (8.6, 15.6, 108))]; [k.T("iron", rod((x, y + 0.4, z), (x, t, z), 0.02)) for x, y, z, t in ((-6.6, 10.2, 104, 18), (-6.8, 10.2, 119, 18), (8.6, 15.6, 108, 18))]
    [chain(k, (x, 18.0, z), (x, y1, z), 0.17, 0.0) for x, z, y1 in ((-2.4, 105.6, 12.4), (4.4, 105.2, 13.6))]; k.T("brass", mf.torus(1.95, 0.26, 22, 6).rotate(x=90).move(3, 14.5, 123.3), BRASS); [k.T("brass", mf.torus(2.4 + 0.5 * i, 0.10, 22, 5).rotate(x=90).move(3, 14.5, 123.32), "#c88a3a") for i in range(2)]; k.halo((3, 14.5, 122.8), 2.6, "#8fb0ff", 0.30); k.lamp((3, 15.4, 121.4), "#8fb0ff", 18, 9); k.decal((-0.9, 14.4, 123.36), (0, 0, -1), 1.0, "follow", aspect=2.0)
    drum(k, -7.6, 101.4, 0.8, 0.6, 60, A, solid=True); k.card("client:1", (-8.97, A + 2.6, 117.6), (1, 0, 0), 1.7, 1.7)

# =============================================================================================== 05 the ballroom on its head
def table(k, x, z, y, s=1.0, cloth="#f4ead8", yaw=0.0, seats=3):
    """A table with its chairs; it hangs from the floor that is the ceiling now."""
    with k.here(x, z, yaw, y, roll=180):
        k.T("wood", mf.cylinder(0.10 * s, 0.95 * s, 7).move(0, 0, 0), "#8a5a34"); k.T("cloth", mf.lathe([(1.12 * s, 0.42 * s), (1.0 * s, 0.98 * s), (0.0, 1.0 * s)], 14, cap_ends=False), cloth); k.T("cloth", mf.lathe([(0.6 * s, 1.005 * s), (0.0, 1.01 * s)], 12, cap_ends=False), "#d83a4a")
        for i in range(seats):
            with k.here(1.65 * s * math.sin(6.283 * i / seats), 1.65 * s * math.cos(6.283 * i / seats), 360 * i / seats + 180, 0):
                k.T("wood", mf.box(0.52 * s, 0.09 * s, 0.50 * s).move(0, 0.48 * s, 0), GOLD); k.T("wood", mf.box(0.52 * s, 0.72 * s, 0.08 * s).move(0, 0.52 * s, -0.24 * s), GOLD); [k.T("wood", mf.box(0.06 * s, 0.48 * s, 0.44 * s).move(a * 0.21 * s, 0, 0), GOLD) for a in (-1, 1)]


def d05(k, key, f):
    sky.aquarium(k, 15.35, 121.0, 180.5, 17.5, -1.0, 24.5, ["#1a62b0", "#2484cc", "#36a6e0", "#5cc6ec", "#94e2f2", "#ccf6f8"], n=26)
    for i, (x, z, w, h, c) in enumerate(((30.6, 150, 46, 9.5, "weed:0"), (27.0, 137, 30, 6.5, "weed:1"), (27.0, 166, 30, 6.0, "weed:1"))):
        k.card(c, (x, h / 2 + 2.2 - 0.8 * (i > 0), z), (-1, 0, 0), w, h)
    k.card("shoal", (28.5, 15.5, 142), (-1, 0, 0), 12, 3.0); k.card("shoal", (25.0, 11.0, 163), (-1, 0, 0), 9, 2.2); k.card("manta", (29.5, 18.6, 158), (-1, 0, 0), 7, 3.5)
    [tape(k, x, z, h, 4, 80 + i, 0.4, 0.5, seg=9, reel=False) for i, (x, z, h) in enumerate(((19.5, 128.5, 10), (22.0, 134, 13), (20.0, 144.5, 9), (22.5, 154.0, 14), (19.6, 160.0, 8), (21.8, 168.5, 12), (19.2, 174.5, 10)))]; [cones(k, x, z, s, i, 0.3, solid=False) for i, (x, z, s) in enumerate(((18.6, 133.0, 2.0), (19.6, 149.6, 2.4), (18.4, 164.4, 1.9)))]; tuba(k, 19.6, 139.6, 2.2, 250, 0.2, 8, solid=False); [k.lamp((22, 14, z), "#a8e4ec", 130, 24) for z in (132, 150, 168)]
    for i in range(7):                                                       # the windows: gold round the arch at the bottom, curtains that float, light that falls in
        z = 129.6 + 7 * i; a = np.linspace(math.pi, 2 * math.pi, 13); r = 2.2; p = [(14.94, 18.4, z - r)] + [(14.94, 3.4 + r + r * math.sin(t), z + r * math.cos(t)) for t in a] + [(14.94, 18.4, z + r)]; k.T("brass", hose(p, [0.20], 6), BRASS); k.T("brass", mf.box(0.30, 0.34, 5.2).move(14.9, 18.35, z), BRASS); [k.T("brass", mf.box(0.10, 14.6, 0.10).move(15.1, 3.6, z + e), BRASS) for e in (-0.72, 0.72)]; [k.T("brass", mf.box(0.10, 0.10, 4.4).move(15.1, v, z), BRASS) for v in (7.2, 11.0, 14.8)]
        i % 2 == 0 and k.light_beam((14.8, 12.5, z), (1.5, 1.5, z + 2.5), 2.0, 3.4, "#a8ecff", 0.24, 0.02, 3); k.lamp((12.4, 8, z), "#9adcf4", 34, 12)
        if i < 6:
            zz = z + 3.5; k.T("brass", mf.box(0.34, 22.6, 0.9).move(14.86, 0.9, zz), BRASS); [k.T("brass", mf.box(0.6, 0.6, 1.4).move(14.8, v, zz), BRASS) for v in (0.6, 22.6)]; k.T("velvet", mf.lathe([(0.35, 0.0), (0.62, 2.0), (0.30, 5.0), (0.75, 9.0)], 8, cap_ends=False).scale(0.5, 1, 1).move(14.7, 9.4, zz), "#c82a48")
    for z in np.arange(129.0, 175.5, 7.75):                                  # gold pilasters on the long west wall, clients between them, all on their heads
        k.T("brass", mf.box(0.36, 22.6, 1.0).move(-26.84, 0.9, z), BRASS); [k.T("brass", mf.box(0.7, 0.7, 1.6).move(-26.74, v, z), BRASS) for v in (0.6, 22.6)]
    for i, z in enumerate(np.arange(132.9, 172, 7.75)):
        k.card("client:%d" % (i % 4), (-26.95, 11.4, z), (1, 0, 0), 4.6, 4.6, up=(0, -1, 0)); k.lamp((-23.4, 9.0, z), "#ffd890", 30, 12); [lamp(k, -26.4, v, z + e, "#ffd070", 0, s=1.3) for e in (-2.8, 2.8) for v in (5.6,)]
    for x in np.arange(-23.6, 13, 7.1):                                      # the short walls: pilasters, and mirrors between them
        [(k.T("brass", mf.box(1.0, 22.6, 0.36).move(x, 0.9, z + e * 0.16), BRASS), [k.T("brass", mf.box(1.6, 0.7, 0.7).move(x, v, z + e * 0.26), BRASS) for v in (0.6, 22.6)]) for z, e in ((125.6, 1), (175.6, -1)) if not (e == 1 and 0 < x < 6)]
    for x, z, e in ((-20.0, 125.7, 1), (-12.9, 125.7, 1), (-5.8, 125.7, 1), (12.0, 125.7, 1), (-20.0, 175.5, -1), (8.2, 175.5, -1)):
        k.glow(flat_([(x + 2.4 * math.cos(t), 13.0 + 5.2 * math.sin(t), z) for t in np.arange(20) * math.pi / 10], (0, 0, e), False), "#4a8ae0", 0.9); [k.glow(flat_([(x + a, 9.4 + b, z + e * 0.03), (x + a + 0.5, 9.4 + b, z + e * 0.03), (x + a + 2.0, 15.4 + b, z + e * 0.03), (x + a + 1.5, 15.4 + b, z + e * 0.03)], (0, 0, e), False), "#a8d8ff", 0.9) for a, b in ((-1.6, 0.4), (-0.6, -0.6))]; k.T("brass", hose([(x + 2.55 * math.cos(t), 13.0 + 5.35 * math.sin(t), z + e * 0.1) for t in np.linspace(0, 2 * math.pi, 21)], [0.24], 6, False), BRASS); k.lamp((x, 9, z + e * 4), "#ffd890", 44, 14)
    for x in (-11.6, -9.2, -2.8, -0.4):                                      # somebody lives in the stage
        hoop(k, (x, 0.72, 160.98), (0, 0, -1), 0.56, 0.09, BRASS, 8); k.T("black", mf.disc(0.52, 14).rotate(x=90).transform(frame((x, 0.72, 160.985), (0, 0, -1))), "#160a18")
    chandelier(k, -17.6, 143.0, 2.0, 0.0, 1, 12, "#ffd070", 90); chandelier(k, 6.6, 157.4, 1.7, 0.0, 1, 10, "#ffd070", 80); chandelier(k, 5.6, 140.6, 1.35, 0.0, 1, 8, "#ffd070", 60); chandelier(k, -18.6, 159.6, 1.35, 0.0, 1, 8, "#ffd070", 60)
    g = np.random.default_rng(5); [table(k, x, z, 24.0, 1.35, ("#f4ead8", "#ffd0c0", "#d0e8f0")[i % 3], g.uniform(0, 90)) for i, (x, z) in enumerate(((-21, 133), (-12.5, 131.6), (-3.8, 134.4), (8, 133.8), (-21.6, 147), (10, 146), (-20.4, 166.6), (9.6, 167), (-13, 142.4), (1.4, 143.0)))]; piano(k, -6, 153.6, 200, 24.0, roll=180, s=2.0, solid=False); k.lamp((-6, 19.5, 150), "#ffd890", 160, 28); k.lamp((-16, 18, 134), "#ffd890", 90, 22); k.lamp((6, 15, 168), "#ffd890", 60, 18)
    # the stage of the diva: a shell of gold behind it, footlights, curtains that hang upward
    a = np.linspace(0.12, math.pi - 0.12, 12); c = np.array([-6.0, 1.4, 174.6])
    for i in range(11):
        p, q = [c + 9.2 * np.array([math.cos(t) * 0.95, math.sin(t) * 1.0, 0]) for t in (a[i], a[i + 1])]; m_ = c + 10.1 * np.array([math.cos((a[i] + a[i + 1]) / 2) * 0.95, math.sin((a[i] + a[i + 1]) / 2), 0]); k.P(flat_([c, p, m_, q], (0, 0, -1), False), ("#ffb8a8", "#ff8a98")[i % 2]); k.T("brass", hose([c, p + [0, 0, -0.1]], [0.05, 0.14], 5, False), BRASS); k.glow(mf.sphere(0.24, 8, 5).move(*(m_ + [0, 0, -0.2])), "#ffe6a0", 1.1); i % 3 == 1 and k.halo(m_ + [0, 0, -0.3], 1.4, "#ffe6a0", 0.4)
    for x in np.linspace(-12.2, 0.2, 9):
        abs(x + 6) > 2.3 and (k.T("brass", mf.lathe([(0.20, 0.0), (0.26, 0.24), (0.12, 0.26)], 8, cap_ends=False).move(x, 1.4, 161.3), BRASS), k.glow(mf.disc(0.20, 8).move(x, 1.67, 161.3), "#ffe6a0", 1.1))
    k.lamp((-6, 5.5, 164), "#ffd0a0", 90, 18); [k.light_beam((x, 20, 158), (-6, 1.6, 166.5), 0.3, 2.0, "#ffe6a0", 0.26, 0.05, 3) for x in (-16, 4)]
    clam(k, -20.0, 166.8, 1.2, 140, 0.0, "#8ff0ff", solid=True); k.lamp((-20, 2.2, 165.4), "#8ff0ff", 16, 8); drum(k, 2.8, 169.4, 1.2, 0.8, 200, 1.4); sax(k, -14.6, 164.6, 1.5, 160, 0.0); tuba(k, 3.0, 163.0, 1.35, 210, 0.0)
    hoop(k, (-16, 1.3, 175.5), (0, 0, -1), 1.95, 0.2, BRASS, 12); k.lamp((-16, 2.6, 173.6), "#8ff0e0", 16, 9); k.decal((-19.6, 2.0, 175.56), (0, 0, -1), 1.1, "follow", aspect=2.0); hoop(k, (3.0, 18.5, 125.7), (0, 0, 1), 1.95, 0.2, BRASS, 12); [mics(k, x, z, 1.3, i, 0) for i, (x, z) in enumerate(((-24.6, 137.4), (11.8, 172.0), (-24.4, 172.8)))]; [brain(k, x, z, 1.1, i, 0) for i, (x, z) in enumerate(((12.4, 129.4), (-24.6, 127.6)))]


# =============================================================================================== 06 the drop
def d06(k, key, f):
    G = k.gy; M = f.mid6; H = f.half6; [rib(k, f, z) for z in f.GATES]; k.lamp((-16, 56, 184), "#c8fff0", 60, 18); k.lamp((-11, 60, 190), "#c8fff0", 60, 18)
    for i, z in enumerate(np.arange(198, 326, 11.5)):
        m, y = float(M(z)), float(f.fall(z)); deep = 1 - y / 50; c = np.array(rgb("#c8fff0")) * (1 - deep) + np.array(rgb("#5ab0ff")) * deep; col = "#%02x%02x%02x" % tuple(int(v * 255) for v in c); k.lamp((m + (-6 if i % 2 else 6), y + 17, z), col, 170, 26); i % 2 == 0 and shaft(k, m + 3, z, y + 25, y + 3, 0.8, 3.0, col, 0.26, -4, 3)
    side = lambda z, s, u: (float(M(z)) + s * float(H(z)) * u, float(z))     # noqa: E731
    P = [("organ", 206.5, -1, 0.74, 2.6, 1), ("organ", 241, 1, 0.74, 3.0, 2), ("organ", 272, -1, 0.76, 2.8, 4), ("organ", 305, 1, 0.74, 2.8, 5), ("tuba", 199, 1, 0.72, 6.4, 200), ("sax", 229, -1, 0.72, 5.2, 60), ("tuba", 266, 1, 0.74, 6.8, 230), ("sax", 309.5, -1, 0.72, 5.0, 100), ("cones", 190, 1, 0.70, 2.4, 1), ("cones", 249, -1, 0.68, 2.8, 2), ("cones", 282, 1, 0.68, 2.6, 5), ("mics", 187, -1, 0.68, 2.0, 2), ("mics", 221.5, 1, 0.66, 2.4, 1), ("mics", 316, 1, 0.70, 2.2, 5), ("brain", 196, -1, 0.60, 2.2, 1), ("brain", 261, -1, 0.66, 2.6, 0), ("brain", 319, -1, 0.62, 2.0, 3), ("fan", 235, 1, 0.66, 3.2, 1), ("fan", 285, -1, 0.68, 3.4, 2), ("rock", 211, 1, 0.62, 2.8, 7), ("rock", 280, -1, 0.62, 2.8, 9), ("clam", 322, 1, 0.45, 1.3, 230)]
    grow(k, [(kind, *side(z, s, u), size, q) for kind, z, s, u, size, q in P])
    for z, n in ((203, 4), (244, 4), (274, 4), (303, 4)):                    # kelp along the rims, black against the light
        [tape(k, float(M(z + 2.6 * j)) + (0.86 if j % 2 else -0.86) * float(H(z)), z + 2.6 * j, 11, 2, int(z) + j, G(float(M(z + 2.6 * j)) + (0.86 if j % 2 else -0.86) * float(H(z)), z + 2.6 * j), 0.8, seg=7, reel=False) for j in range(n)]
    for z, s in ((198.5, 1), (278.5, 1)):                                    # the neck of a bass guitar as long as a bus lies across the canyon: swim under it
        y = float(f.fall(z)) + 14.5; m = float(M(z)); a, b = np.array([m - 17, y + 4.5, z - 2]), np.array([m + 17, y - 1.5, z + 3]); d = (b - a) / np.linalg.norm(b - a); up = unit(np.cross(np.cross(d, [0, 1, 0]), d)); si = np.cross(d, up)
        k.T("wood", mf.beam(a, b, 2.5, 0.8), "#b0683a", "box"); k.T("wood", mf.beam(a - up * 0.46, b - up * 0.46, 2.1, 0.16), "#4a2434"); frets = 34 * (1 - 0.5 ** (np.arange(1, 13) / 7.0)) * 1.15      # it lies on its face: frets and strings are below, where one looks
        [k.T("brass", mf.beam(a + d * t - up * 0.60 - si * 1.05, a + d * t - up * 0.60 + si * 1.05, 0.20, 0.12), BRASS) for t in frets]; [k.T("steel", rod(a - up * 0.78 + si * e, b - up * 0.78 + si * e, 0.05 + 0.018 * i), SILVER) for i, e in enumerate((-0.72, -0.24, 0.24, 0.72))]
        [k.glow(mf.sphere(0.30, 7, 4).scale(1, 0.4, 1).move(*(a + d * (frets[q - 1] + frets[q]) / 2 - up * 0.56)), "#8ff0ff", 1.15) for q in (2, 4, 6, 8, 10)]; k.lamp((m, y - 3.0, z), "#8ff0ff", 50, 14)
    with k.here(-13.6, 187.0, 180, G(-13.6, 187.0)):                         # the stand of the scooter: a cymbal on a stone
        k.T("brass", mf.lathe([(1.5, 0.0), (1.3, 0.10), (0.3, 0.22), (0.0, 0.24)], 20, cap_ends=False), BRASS); k.halo((0, 0.9, 0), 1.7, GRAB, 0.30); k.lamp((0, 2.4, 0), "#ffe08a", 16, 8)
    hoop(k, (-16, 51.3, 177.9), (0, 0, 1), 1.95, 0.2, BRASS, 12); drain(k, -16.0, 327.4, G(-16, 326.5), color="#c0a0ff"); k.lamp((-14, 9, 319), "#b0a0ff", 60, 18); anchor(k, -22.0, 317.5, 2.2, 60, G(-22, 317.5) - 0.6, roll=18)


# =============================================================================================== 07 the disco of the jellies
def d07(k, key, f):
    G = k.gy; g = np.random.default_rng(7)
    for i, (x, z, c, p) in enumerate(((-23, 336, PINK, 20), (-5, 338, TURQ, 20), (-24, 347, LIME, 18), (-3.6, 349, PINK, 18), (-22, 358.5, TURQ, 20), (-14, 341.5, "#9a7af0", 22), (-14, 353, "#9a7af0", 22), (-6, 359, LIME, 14))):
        k.lamp((x, 3.2 if i not in (5, 6) else 8.5, z), c, p * 1.45, 14)
    for i in range(9):                                                       # the dance floor: tiles in the sand, half of them still burn
        for j in range(9):
            x, z = -14 + (i - 4) * 1.5, 347.5 + (j - 4) * 1.5; r = math.hypot(i - 4, j - 4)
            if r > 4.7:
                continue
            y = max(G(x, z), 0.0) + 0.05; lit = g.random() < 0.42; c = (PINK, TURQ, LIME, "#9a7af0", GOLD)[(i * 2 + j * 3) % 5]; k.T("black", mf.box(1.40, 0.14, 1.40).move(x, y - 0.08, z), "#3a2f5a"); (k.glow(mf.box(1.18, 0.02, 1.18).move(x, y + 0.055, z), c, 0.85), k.halo((x, y + 0.35, z), 0.9, c, 0.16)) if lit else k.P(mf.box(1.18, 0.02, 1.18).move(x, y + 0.055, z), rgb(c) * 0.35)
    for x, z, r in ((-22.6, 341.2, 0.9), (-5.2, 344.6, 1.0), (-21.0, 355.8, 1.0), (-7.0, 356.6, 0.9)):                                             # pillars of records
        y0, y1 = G(x, z), 11.4; n = 13; [k.T("black", mf.cylinder(r * (0.85 + 0.35 * math.sin(q * 1.3 + x)) * (1.25 if q in (0, n - 1) else 1), (y1 - y0) / n - 0.10, 11).move(x + 0.12 * math.sin(q * 2.1), y0 + (y1 - y0) * q / n, z + 0.12 * math.cos(q * 1.7)), ("#3a2f5a", "#4a3a6a")[q % 2]) for q in range(n)]; [k.glow(mf.torus(r * (0.85 + 0.35 * math.sin(q * 1.3 + x)) + 0.02, 0.05, 11, 3).move(x + 0.12 * math.sin(q * 2.1), y0 + (y1 - y0) * (q + 0.45) / n, z + 0.12 * math.cos(q * 1.7)), (PINK, TURQ, LIME)[(q // 3) % 3], 0.9) for q in range(1, n, 3)]; k.block((x, (y0 + y1) / 2, z), (1.7 * r, y1 - y0, 1.7 * r), "rock pillar")
    for i in range(26):                                                      # lamps of the deep on the walls: picks that shine
        a = g.uniform(0, 6.28); d = np.array([math.cos(a), math.sin(a)]); q = np.array([-14, 347.2]) + d * [13.0, 16.0] / max(abs(d[0]), abs(d[1])) * 0.93; c = (PINK, TURQ, LIME, GOLD)[i % 4]; p = (q[0], g.uniform(1.5, 10.5), q[1]); k.glow(octa(p, 0.13), c, 1.0); k.halo(p, 0.75, c, 0.42, (-d[0], 0, -d[1]))
    for i in range(11):                                                      # records and mirror balls hang from the roof
        x, z = g.uniform(-24, -4), g.uniform(334, 361); L = g.uniform(1.5, 4.5); k.T("black", rod((x, 13.5, z), (x, 12.6 - L, z), 0.02)); vinyl(k, (x, 12.2 - L, z), (math.cos(i), 0.1, math.sin(i)), 0.55, REEF[i % 6])
    m = mf.sphere(1.25, 14, 9).move(-14, 10.9, 347.5); m = m.flat() or m; k.P(m, "#e8e0ff"); k.T("steel", rod((-14, 12, 347.5), (-14, 13.6, 347.5), 0.05)); v = pk.unit_rows(g.normal(size=(40, 3))); [k.glow(octa(np.array([-14, 10.9, 347.5]) + 1.25 * u, 0.09), (PINK, TURQ, LIME, WHITE)[i % 4], 1.0) for i, u in enumerate(v)]; k.halo((-14, 10.9, 347.5), 3.0, "#d8c0ff", 0.30)
    [k.light_beam((-14, 10.6, 347.5), (-14 + 9 * math.cos(a), 0.6, 347.5 + 9 * math.sin(a)), 0.2, 1.3, c, 0.22) for a, c in ((0.3, PINK), (1.6, TURQ), (2.8, LIME), (4.0, "#9a7af0"), (5.2, GOLD))]
    grow(k, [("mics", -25.4, 339.4, 1.9, 1), ("mics", -2.8, 353.4, 1.9, 2), ("cones", -25.0, 333.4, 1.6, 2), ("cones", -2.8, 334.0, 1.7, 3), ("cones", -25.2, 354.8, 1.8, 4), ("brain", -8.6, 335.2, 1.3, 1), ("brain", -20.6, 361.6, 1.4, 2), ("fan", -3.4, 343.2, 1.9, 1), ("fan", -24.8, 344.6, 2.0, 2), ("clam", -20.6, 337.6, 0.9, 120), ("clam", -4.0, 360.6, 1.0, 220), ("tuba", -11.8, 361.8, 1.5, 180), ("sax", -2.8, 338.8, 1.6, 260)]); hoop(k, (-7.5, 4.3, 364.1), (0, 0, -1), 1.95, 0.2, BRASS, 12); k.lamp((-7.5, 5.2, 362), "#8fd0ff", 20, 9); k.halo((-7.5, 4.3, 363.8), 2.4, "#8fd0ff", 0.28); k.decal((-11.4, 4.6, 363.6), (0, 0, -1), 1.1, "follow", aspect=2.0, off=0.4)
    with k.here(-16.0, 330.4, 0, 2.0):
        hoop(k, (0, 1.3, 0), (0, 0, 1), 1.95, 0.2, "#8a9a90", 12)


# =============================================================================================== 08 the agency
def desk_(k, x, z, yaw, w=4.6):
    with k.here(x, z, yaw, 0):
        k.T("black", mf.box(w, 1.06, 0.95), "#2a2a44"); k.T("steel", mf.box(w + 0.2, 0.08, 1.15).move(0, 1.06, 0), SILVER); k.glow(mf.box(w - 0.3, 0.05, 0.03).move(0, 0.18, 0.49), "#dff0ff", 1.1); k.glow(mf.box(w - 0.3, 0.05, 0.03).move(0, 0.92, 0.49), "#dff0ff", 1.1); k.card("client:3", (0, 0.55, 0.49), (0, 0, 1), 0.72, 0.62); k.block((0, 0.56, 0), (w + 0.1, 1.14, 1.05), "tile desk")


def frame_wall(k, cell, p, n, w, h, color="#dff0ff"):
    """A picture with chrome and a white tube round it."""
    n = np.array(n, float); s = np.array([n[2], 0, -n[0]]); p = np.array(p, float); k.card(cell, p + n * 0.05, n, w, h); [k.T("steel", mf.beam(p + s * a * w / 2 + [0, -h / 2 - 0.08, 0], p + s * a * w / 2 + [0, h / 2 + 0.08, 0], 0.16, 0.16), SILVER) for a in (-1, 1)]; [k.T("steel", mf.beam(p - s * (w / 2) + [0, b * h / 2, 0], p + s * (w / 2) + [0, b * h / 2, 0], 0.16, 0.16), SILVER) for b in (-1, 1)]; [k.glow(mf.beam(p - s * (w / 2 + 0.2) + n * 0.06 + [0, b * (h / 2 + 0.24), 0], p + s * (w / 2 + 0.2) + n * 0.06 + [0, b * (h / 2 + 0.24), 0], 0.05, 0.05), color, 1.1) for b in (-1, 1)]


def d08(k, key, f):
    N = "#e8f4ff"
    for x in (-24.4, -17.4, -10.6, -3.6):                                    # tubes along the ceiling
        k.T("steel", mf.box(0.34, 0.16, 32.6).move(x, 8.78, 384.2), "#5a5f80"); k.glow(mf.box(0.16, 0.05, 32.2).move(x, 8.72, 384.2), N, 1.1)
    [k.lamp((x, 7.4, z), "#f4f8ff", 30, 14) for x in (-21, -7) for z in (371, 379, 387, 395)]; k.pk_skin(mf.Mesh([(-9.6 + 0, 0.012, 370.2), (-5.4, 0.012, 370.2), (-5.4, 0.012, 374.4), (-9.6, 0.012, 374.4)], np.array([[0, 2, 1], [0, 3, 2]]), np.tile([0, 1.0, 0], (4, 1)), np.array([(0, 0), (4.2, 0), (4.2, 4.2), (0, 4.2)], float)), ("carpet", "#e02a40")); k.pk_skin(mf.Mesh([(-15.8, 0.014, 372.4), (-5.4, 0.014, 372.4), (-5.4, 0.014, 375.8), (-15.8, 0.014, 375.8)], np.array([[0, 2, 1], [0, 3, 2]]), np.tile([0, 1.0, 0], (4, 1)), np.array([(0, 0), (10.4, 0), (10.4, 3.4), (0, 3.4)], float)), ("carpet", "#e02a40")); k.pk_skin(mf.Mesh([(-15.8, 0.016, 375.8), (-12.2, 0.016, 375.8), (-12.2, 0.016, 390.2), (-15.8, 0.016, 390.2)], np.array([[0, 2, 1], [0, 3, 2]]), np.tile([0, 1.0, 0], (4, 1)), np.array([(0, 0), (3.6, 0), (3.6, 14.4), (0, 14.4)], float)), ("carpet", "#e02a40"))
    k.T("steel", mf.beam((-9.12, 0.05, 366.5), (-9.12, 0.05, 369.5), 0.24, 0.10), SILVER); k.T("steel", mf.beam((-5.88, 0.05, 366.5), (-5.88, 0.05, 369.5), 0.24, 0.10), SILVER); k.T("steel", mf.beam((-9.2, 0.05, 369.52), (-5.8, 0.05, 369.52), 0.24, 0.10), SILVER); [k.glow(mf.beam(a, b, 0.05, 0.05), TURQ, 1.1) for a, b in (((-8.96, -0.10, 366.5), (-8.96, -0.10, 369.36)), ((-6.04, -0.10, 366.5), (-6.04, -0.10, 369.36)), ((-8.96, -0.10, 369.36), (-6.04, -0.10, 369.36)))]; k.lamp((-7.5, -0.9, 368), "#4ae0e8", 22, 7); k.lamp((-7.5, 2.4, 368.6), "#8ff0f0", 10, 7)
    for e in (-8.7, -8.1):                                                   # a ladder one can overlook
        k.T("steel", hose([(e, -2.6, 369.2), (e, 0.9, 369.2), (e, 1.0, 369.5), (e, 0.05, 369.9)], [0.035], 5), SILVER)
    [k.T("steel", rod((-8.7, v, 369.2), (-8.1, v, 369.2), 0.03), SILVER) for v in (-2.0, -1.4, -0.8, -0.2)]
    # the windows into the sea of Walter: chrome, bolts, a sill to lean on
    for x in (-23.0, -14.0, -5.0):
        for a, b in (((x - 3.15, 0.45), (x - 3.15, 4.25)), ((x + 3.15, 0.45), (x + 3.15, 4.25)), ((x - 3.3, 0.45), (x + 3.3, 0.45)), ((x - 3.3, 4.25), (x + 3.3, 4.25))):
            k.T("steel", mf.beam((a[0], a[1], 402.34), (b[0], b[1], 402.34), 0.30, 0.22), SILVER)
        [k.T("steel", octa((x + u, v, 402.2), 0.07), "#fff0b0") for u in (-3.15, 0, 3.15) for v in (0.45, 4.25)]; k.lamp((x, 2.4, 401.0), "#5a9aff", 14, 8); k.light_beam((x, 2.5, 402.2), (x + 1.0, 0.1, 396.8), 2.0, 2.6, "#7ab8ff", 0.20, 0.0, 3)
    for x in (-18.5, -9.5):                                                  # pillars between the windows
        k.mass(x - 0.6, 0, 401.0, x + 0.6, 9, 402.4, ("tiles", "#3a3a5c"), step=3.0, name="tile pillar"); k.glow(mf.box(0.06, 8.4, 0.05).move(x, 0.3, 400.96), N, 1.1); k.card("tv", (x, 5.6, 400.95), (0, 0, -1), 1.15, 0.62)
    # the back of the hall: the contract, carved for everybody to see
    frame_wall(k, "mural", (-19.6, 4.6, 366.46), (0, 0, 1), 12.0, 6.0); k.flood((-19.6, 8.2, 372), (-19.6, 4.5, 366.5), N, 26, 12, 34, 0.0, 0.2, 0.10)
    for i, z in enumerate((371.0, 380.0, 389.0)):                            # clients of the house, west; screens, east
        frame_wall(k, "client:%d" % i, (-27.94, 4.6, z - 0.5), (1, 0, 0), 3.4, 3.4)
    frame_wall(k, "scope", (-0.06, 4.8, 386.6), (-1, 0, 0), 7.0, 3.5, "#8affb0"); frame_wall(k, "tv", (-0.06, 4.9, 374.6), (-1, 0, 0), 4.4, 2.2); k.lamp((-2.6, 4.6, 386.6), "#6affa0", 14, 8)
    desk_(k, -14.0, 391.6, 180, 5.2); [k.round_card("reel", (x, 1.30 + 0.25, 391.4), (0, 0, -1), 0.42, 12) for x in (-15.8, -12.2)]; k.T("steel", mf.torus(0.5, 0.05, 14, 4).rotate(x=90).move(-14, 1.7, 391.7), SILVER)
    with k.here(-3.4, 389.6, 270, 0):                                        # the mixing desk in front of the big wave
        k.T("black", mf.box(5.0, 0.86, 1.1), "#2a2a44"); k.card("mixer", (-1.25, 1.02, 0.02), (0, 0.94, 0.34), 2.4, 1.05); k.card("mixer", (1.25, 1.02, 0.02), (0, 0.94, 0.34), 2.4, 1.05); k.T("black", mf.box(5.0, 0.30, 0.5).move(0, 0.80, -0.30), "#2a2a44"); k.block((0, 0.5, 0), (5.0, 1.05, 1.1), "metal desk")
    for x, z, a in ((-21.6, 377.0, 90), (-9.6, 380.6, 270), (-19.6, 389.4, 60)):                                                                    # sofas, low enough to shoot over
        with k.here(x, z, a, 0):
            k.T("velvet", mf.box(3.0, 0.48, 1.1), "#e8ecff"); k.T("velvet", mf.box(3.0, 0.62, 0.30).move(0, 0.44, -0.45), "#e8ecff"); [k.T("velvet", mf.box(0.28, 0.72, 1.1).move(e * 1.5, 0, 0), "#e8ecff") for e in (-1, 1)]; [k.T("steel", mf.box(0.12, 0.10, 0.12).move(e * 1.3, -0.02, 0.4), SILVER) for e in (-1, 1)]; k.block((0, 0.5, -0.1), (3.2, 1.0, 1.1), "leather sofa")
    g = np.random.default_rng(8)
    for x, z in ((-25.6, 384.6), (-25.6, 374.6), (-2.4, 398.0), (-16.4, 372.6)):                                                                    # voices of the artists, kept in glasses
        k.mass(x - 0.55, 0, z - 0.55, x + 0.55, 1.0, z + 0.55, ("tiles", "#33335a"), ("tin", "#c8d4e8"), step=1.0, name="tile stand"); k.T("steel", mf.cylinder(0.52, 0.10, 14).move(x, 1.0, z), SILVER); k.T("steel", mf.cylinder(0.52, 0.10, 14).move(x, 2.5, z), SILVER); [k.T("steel", rod((x + 0.48 * math.cos(a), 1.1, z + 0.48 * math.sin(a)), (x + 0.48 * math.cos(a), 2.5, z + 0.48 * math.sin(a)), 0.02), SILVER) for a in np.arange(6) * math.pi / 3]; c = (PINK, TURQ, GOLD, LIME)[int(g.integers(0, 4))]; k.glow(octa((x, 1.8, z), 0.17, 0.26), c, 1.1); k.halo((x, 1.8, z), 0.9, c, 0.42); [k.glow(mf.torus(0.26 + 0.09 * j, 0.012, 14, 3).move(x, 1.8 + 0.12 * (j - 1), z), c, 0.9) for j in range(3)]; k.block((x, 1.8, z), (0.95, 1.6, 0.95), "glass jar"); k.lamp((x, 1.8, z), c, 6, 5)
    for p, n in (((-27.93, 2.2, 376.0), (1, 0, 0)), ((-0.07, 2.2, 380.0), (-1, 0, 0)), ((-27.93, 2.2, 392.0), (1, 0, 0)), ((-0.07, 2.2, 394.0), (-1, 0, 0))):          # pipes in the wall: something lives in them
        hoop(k, p, n, 0.72, 0.13, SILVER, 8); k.T("black", mf.disc(0.66, 14).rotate(x=90).transform(frame(np.array(p) + np.array(n) * 0.02, n)), "#0a0a18")
    [(k.T("iron", mf.box(0.4, 0.4, 0.16).move(x, 7.2, z)), k.glow(mf.sphere(0.20, 8, 5).move(x, 7.4, z - e * 0.2), WEAK, 1.1), k.halo((x, 7.4, z - e * 0.3), 1.1, WEAK, 0.40)) for x, z, e in ((-23, 402.2, 1), (-5, 402.2, 1), (-1.2, 366.6, -1))]; hoop(k, (-7.5, -2.7, 366.5), (0, 0, 1), 1.5, 0.10, SILVER, 8)


# =============================================================================================== 09 the big one
def amp(k, x, z, yaw, y, w=7.0, h=9.0, n=(2, 2), tint="#2c3a68", cut=True, solid=True):
    """A loudspeaker as big as a house: Walter's own. Somebody has cut the cable."""
    with k.here(x, z, yaw, y):
        d = 3.0; k.T("black", mf.box(w, h, d).move(0, -0.4, 0), tint); s = min(w / n[0], (h - 1.6) / n[1]) * 0.94
        for i in range(n[0]):
            for j in range(n[1]):
                c = np.array([(i - (n[0] - 1) / 2) * w / n[0], 0.4 + (j + 0.5) * (h - 1.6) / n[1] - 0.3, d / 2]); k.round_card("cone", c + [0, 0, 0.03], (0, 0, 1), s / 2, 20, tint=(0.75, 0.88, 1.1)); k.T("steel", mf.torus(s / 2, 0.12, 20, 4).rotate(x=90).move(*(c + [0, 0, 0.06])), SILVER)
        k.card("mixer", (0, h - 0.95, d / 2 + 0.03), (0, 0, 1), w * 0.8, 0.95); [k.T("steel", mf.box(0.35, 0.35, d + 0.2).move(e * (w / 2), v, 0), SILVER) for e in (-1, 1) for v in (-0.2, h - 0.7)]; k.glow(mf.sphere(0.16, 7, 4).move(w * 0.44, h - 0.95, d / 2 + 0.08), WEAK, 1.1); solid and k.block((0, h / 2 - 0.4, 0), (w, h, d), "metal loudspeaker")


def disc(k, p, r, color, a, n=20):
    """One soft disc of light that looks west (halo() crosses two, and the second one is a line in the middle for whoever stands right in front)."""
    t = np.arange(n) * 2 * math.pi / n; R = [(0.0, 1.0), (0.45, 0.62), (0.78, 0.2), (1.0, 0.0)]; P = [np.array([p])] + [np.stack([np.full(n, p[0]), p[1] + r * q * np.sin(t) * 0.8, p[2] + r * q * np.cos(t)], 1) for q, _ in R[1:]]; A = np.concatenate([[a]] + [np.full(n, a * e) for _, e in R[1:]]); w = (np.arange(n) + 1) % n; i = np.arange(n)
    I = [np.stack([np.zeros(n, int), 1 + i, 1 + w], 1)] + [q for j in range(2) for q in (np.stack([1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + w], 1), np.stack([1 + j * n + i, 1 + (j + 1) * n + w, 1 + j * n + w], 1))]; P = np.concatenate(P); m = mf.Mesh(P, np.concatenate(I), np.tile([-1.0, 0, 0], (len(P), 1)), np.zeros((len(P), 2))); m.C[:] = np.float32(np.c_[np.tile(rgb(color), (len(P), 1)), A]); k.beams.append(k._in(m))


def curtain(k, x0, x1, z, y0, y1, color, a, lean=0.0, seed=1, nx=26, ny=6):
    """Moonlight that falls as one wide soft sheet, in folds, clear at its sides and at its foot."""
    g = np.random.default_rng(seed); u = np.linspace(-1, 1, nx + 1); v = np.linspace(0, 1, ny + 1); U, V = np.meshgrid(u, v); fold = 0.72 + 0.28 * np.sin(U * 11 + g.uniform(0, 6)) * np.sin(U * 5.3 + g.uniform(0, 6)); A = a * np.clip(1 - np.abs(U) ** 2.4, 0, 1) * fold * (0.25 + 0.75 * V) * smoothstep(0.0, 0.22, V) * smoothstep(1.0, 0.94, V)
    P = np.stack([(x0 + x1) / 2 + U * (x1 - x0) / 2 * (0.72 + 0.28 * (1 - V)), y0 + V * (y1 - y0), z + lean * (1 - V) + 0.5 * np.sin(U * 9)], 2).reshape(-1, 3); i = np.arange(nx)[None] + np.arange(ny)[:, None] * (nx + 1); i = i.reshape(-1); I = np.concatenate([np.stack([i, i + 1, i + nx + 2], 1), np.stack([i, i + nx + 2, i + nx + 1], 1)])
    m = mf.Mesh(P, I, None, np.zeros((len(P), 2))); m.C[:] = np.float32(np.c_[np.tile(rgb(color), (len(P), 1)), A.reshape(-1)]); k.beams.append(k._in(m))


def d09(k, key, f):
    G = k.gy; X, Y_, Z = f.WHALE; shaft(k, X - 2, Z - 6, 39.0, 1.0, 5.0, 11.0, "#fff2d0", 0.30, 2, 5); shaft(k, X + 14, Z + 8, 39.0, 2.0, 2.0, 5.0, "#fff2d0", 0.22, 3, 2); shaft(k, X - 20, Z + 4, 39.0, 2.0, 2.0, 4.5, "#c8ecff", 0.22, 2, -3); k.lamp((X, 34, Z), "#fff0d4", 430, 60);
    curtain(k, X - 36, X + 34, Z + 19, 1.0, 39.0, "#fff3d0", 0.58, 3.0, 5); curtain(k, X - 27, X + 25, Z + 23.5, 3.0, 39.0, "#ffe8b8", 0.52, 1.5, 6); [k.lamp((X + a, y_, Z + 18), "#ffe8bc", p_, 34) for a, y_, p_ in ((-20, 14, 480), (0, 11, 420), (0, 26, 480), (20, 14, 480))]      # the moon behind Walter: his outline has to stand out at 40 m
    k.lamp((X, 26, Z - 20), "#a0d0ff", 220, 40); [k.lamp((X + a, 12, Z + b), "#7ab0ff", 200, 32) for a, b in ((-24, -18), (24, -18))]
    [k.halo((X - 2, 37.8 - 0.25 * i, Z - 6), r_, c_, a_, (0, 1, 0.01)) for i, (r_, c_, a_) in enumerate(((19, "#6ab0ff", 0.42), (11, "#a8dcff", 0.55), (6, "#f0fcff", 0.75)))]; [k.lamp((X + a, 18, Z + b), c_, 170, 26) for a, b, c_ in ((-26, 0, "#5ae0e8"), (26, 4, "#9a8aff"))]      # the light from above: soft, no disc
    L = [(k.cur.marks["lock%d" % i]["x"], k.cur.marks["lock%d" % i]["z"]) for i in range(1, 5)]
    for i, (x, z) in enumerate(L):                                           # four weights hold him; the lock hangs above each of them
        g0 = G(x, z); k.T("iron", mf.cylinder(2.0, 1.1, 10, True, 1.6).move(x, g0 - 0.5, z), "#6a7088"); k.T("iron", mf.torus(0.62, 0.16, 12, 5).rotate(x=90, y=40 * i).move(x, g0 + 0.95, z), "#8a90a8"); k.block((x, g0 + 0.1, z), (3.2, 1.0, 3.2), "iron weight"); k.lamp((x, g0 + 4.4, z), "#ff5a4a", 26, 10); [k.T("iron", hose([(x + 1.4 * math.cos(a), g0 + 0.3, z + 1.4 * math.sin(a)), (x + 2.6 * math.cos(a), g0 - 0.3, z + 2.6 * math.sin(a))], [0.22, 0.10], 6), "#6a7088") for a in np.arange(4) * math.pi / 2 + 0.4]
    amp(k, -41.0, 424.0, 70, G(-41, 424), 8, 10.5); amp(k, -40.0, 433.6, 100, G(-40, 433.6), 6, 7.5, (1, 1)); amp(k, 13.6, 446.0, 262, G(13.6, 446), 8, 10.5); amp(k, 12.8, 455.6, 240, G(12.8, 455.6), 6, 7.5, (1, 1)); k.P(hose(curve3([(-38, 0.8, 428), (-33, 0.35, 431), (-30, 0.3, 427), (-27.5, 0.5, 429.5)], 5), [0.20], 7), "#e8703a"); k.P(hose(curve3([(10.6, 0.8, 450), (6, 0.4, 452), (3.4, 0.35, 449)], 5), [0.20], 7), "#e8703a"); [k.glow(octa((-27.3 + 0.2 * i, 0.55 + 0.1 * i, 429.6), 0.07), "#ffe08a", 1.2) for i in range(3)]
    # the front of the station on the south wall: windows with light, tubes, a row of lamps
    k.T("black", mf.box(34, 1.2, 1.4).move(-14, 13.0, 403.9), "#3a3f5c"); k.T("black", mf.box(34, 1.0, 1.4).move(-14, 19.0, 403.9), "#3a3f5c"); [k.T("steel", mf.box(1.1, 7.2, 1.2).move(x, 12.8, 403.8), "#5a6080") for x in (-30.4, -18.5, -9.5, 2.4)]; k.glow(mf.box(33.6, 0.16, 0.10).move(-14, 19.5, 404.66), "#e8f4ff", 1.1); k.glow(mf.box(33.6, 0.16, 0.10).move(-14, 13.55, 404.66), "#e8f4ff", 1.1); [k.halo((x, 19.5, 404.8), 2.4, "#cfe6ff", 0.26) for x in np.arange(-28, 3, 7)]; [k.lamp((x, 16, 407), "#cfe6ff", 60, 15) for x in (-24, -4)]; k.card("client:3", (-14, 23.2, 404.9), (0, 0, 1), 6.4, 6.4); k.T("steel", mf.box(7.0, 0.3, 1.2).move(-14, 19.9, 404.3), SILVER); k.T("steel", mf.box(7.0, 0.3, 1.2).move(-14, 26.4, 404.3), SILVER); k.flood((-14, 28.6, 412), (-14, 23, 404.9), "#ffe8b0", 60, 16, 30, 0.0, 0.3, 0.10)
    [k.T("steel", mf.cylinder(0.7, 13.6, 10, False).move(x, -0.3, 405.0), "#4a5070") for x in (-28.6, -19.4, -8.6, 0.6)]; [k.T("steel", mf.beam((a, 0.5, 405), (b, 12.6, 405), 0.24, 0.24), "#4a5070") for a, b in ((-28.6, -19.4), (-19.4, -28.6), (-8.6, 0.6), (0.6, -8.6))]; [k.block((x, 6.2, 405.0), (1.3, 13.0, 1.3), "steel leg") for x in (-28.6, -19.4, -8.6, 0.6)]
    grow(k, [("cones", -30, 412, 2.6, 0), ("cones", 11.6, 424, 3.0, 1), ("cones", -26, 462, 2.8, 2), ("mics", -36, 446, 2.4, 1), ("mics", 9.6, 414, 2.4, 3), ("mics", 1.6, 462, 2.2, 5), ("brain", -24.4, 414.6, 2.0, 1), ("brain", 13, 434, 2.4, 2), ("brain", -39, 455, 2.6, 3), ("brain", -7.4, 462.6, 1.6, 0), ("fan", -21.4, 460.6, 2.8, 1), ("fan", 12.4, 462, 2.6, 2), ("fan", -41, 414, 2.8, 3), ("tuba", -31.4, 451.6, 2.8, 140), ("tuba", 3.6, 409.6, 2.6, 320), ("sax", -35.4, 408.8, 3.0, 40), ("clam", -20.6, 420.4, 1.5, 200), ("clam", -4.6, 455.6, 1.6, 20), ("clam", -30.6, 443.6, 1.3, 90), ("rock", -42.6, 443, 3.4, 1), ("rock", 15, 409, 3.4, 2), ("rock", -33, 464, 3.2, 3), ("rock", 14.4, 465, 3.0, 4)])
    [tape(k, x, z, h, 5, 40 + i, G(x, z), 0.75, seg=11) for i, (x, z, h) in enumerate(((-43, 419, 19), (-43, 449, 22), (-37, 461, 18), (15.4, 423, 20), (15.6, 440, 11), (6.8, 464.6, 19), (15.0, 416, 17), (-43.4, 460, 21), (-34.4, 465.2, 16)))]; drain(k, -14.0, 467.0, 0.0, color="#8fb0ff"); k.lamp((-14, 4, 462), "#8fb0ff", 40, 14)
    # behind the east wall lies the open sea: nobody sees it before Walter goes out there
    sky.aquarium(k, 20.66, Z - 42, Z + 40, 36.0, 9.5, 41.0, ["#2c86c8", "#58bcec", "#a4eafc", "#e8fdff", "#ffffff", "#ffffff"], look=("sand", "#f4e8c0"), ground=1.6, seed=31, n=30, rise=7.0)
    k.block((20.3, 22.2, Z), (0.5, 17.0, 23.0), "open water", "player"); [k.lamp((x_, y_, z_), "#d8f6ff", p_, 46) for x_, y_, z_, p_ in ((34, 34, Z - 8, 620), (46, 30, Z + 16, 520), (40, 28, Z - 24, 420))]
    [k.card(c_, (x_, y_, z_), (-1, 0, 0), w_, h_) for c_, x_, y_, z_, w_, h_ in (("weed:0", 38, 15.5, Z - 13, 22, 6.8), ("weed:1", 46, 17.0, Z + 13, 26, 8.0), ("shoal", 33, 27.0, Z - 6.5, 8, 2.1), ("shoal", 44, 24.0, Z + 9, 11, 2.9), ("manta", 52, 31.0, Z - 14, 8, 4.0))]
    had = len(k.beams); [k.light_beam((36 + 1.5 * i, 40.5, Z - 9 + 5.5 * i), (13.0 - 2.5 * (i % 2), 12.0 + 1.5 * (i % 3), Z - 5.0 + 2.6 * i), 1.6 + 0.5 * (i % 3), 2.6 + 0.8 * (i % 2), "#e4fbff", 0.34, 0.03, 3) for i in range(5)]; [k.light_beam((21.0, 25.0 + 1.5 * (i % 2), Z - 7.0 + 3.5 * i), (-9.0 - 3.0 * (i % 3), 1.5 + 2.0 * (i % 2), Z - 13.0 + 6.5 * i), 1.5, 3.4, "#e8fcff", 0.62, 0.02, 3) for i in range(5)]
    [disc(k, (x_, 22.2, Z), r_, c_, a_) for x_, r_, c_, a_ in ((50.0, 17.0, "#ffffff", 0.90), (30.0, 13.0, "#f4ffff", 0.45), (19.6, 11.5, "#dcf8ff", 0.42), (14.0, 17.0, "#9adcff", 0.30))]; new = k.beams[had:]; del k.beams[had:]; k.loose.append(dict(kind="light", mesh=mf.concat(new), room=k.cur.i, b=k.breaches[0]))      # light that falls in through the hole: a chunk of its own, off until then


# =============================================================================================== 10 the trench
def bones(k, x, z, yaw, y, s=1.0, n=7, tint="#c8d0d8"):
    """What is left of somebody large."""
    with k.here(x, z, yaw, y):
        smoothed(k, [(0, 0.7 * s, -0.8 * s), (0, 1.0 * s, n * 0.6 * s), (0, 0.3 * s, n * 1.25 * s)], [0.30 * s, 0.34 * s, 0.10 * s], tint, 7)
        for i in range(n):
            R = s * (2.4 - 0.10 * (i - 2.5) ** 2) * 0.9; [smoothed(k, [(e * R * math.sin(t) * 0.9, 1.0 * s + R * (1 - math.cos(t)) * 0.62 - 0.1, i * 1.05 * s) for t in np.linspace(0.05, 2.5, 7)], [0.16 * s, 0.13 * s, 0.05 * s], tint, 5) for e in (-1, 1)]


def d10(k, key, f):
    G = k.gy; cx, cz = f.C10; g = np.random.default_rng(10); P = lambda a, r: (cx + r * math.sin(math.radians(a)), cz + r * math.cos(math.radians(a)))                                          # noqa: E731
    for i, (a, r, s) in enumerate(((22, 33, 2.4), (68, 31, 2.0), (112, 34, 2.6), (152, 32, 2.0), (204, 33, 2.2), (246, 32, 2.6), (292, 34, 2.1), (334, 31, 2.4))):
        x, z = P(a, r); organ(k, x, z, s, i, G(x, z), ("#ff6a2a", "#ff8a3a", "#ff4a5a")[i % 3], power=110); k.lamp((x, G(x, z) + 9, z), ("#ff8a5a", "#ff7a4a", "#ff6a7a")[i % 3], 170, 24)
    for i in range(16):                                                      # up the walls: colonies that shine by themselves, so the size of the hole can be seen
        a = i * 22.5 + g.uniform(-6, 6); c = (TURQ, "#5a8aff", PINK, LIME)[i % 4]
        for j in range(7):
            b, h = a + g.normal() * 5, 12 + 28 * ((i * 0.382) % 1) + g.normal() * 2.6; x, z = P(b, 39.2 + g.uniform(-1.6, 0.6)); q = g.uniform(0.25, 0.70); k.glow(mf.sphere(q, 7, 5).move(x, h, z), c, 1.0); j % 3 == 0 and k.halo((x, h, z), 4.2, c, 0.45, (cx - x, 0, cz - z))
        x, z = P(a, 34); k.lamp((x, 12 + 28 * ((i * 0.382) % 1), z), c, 190, 23)
    [k.lamp((*(lambda p: (p[0], 33, p[1]))(P(a, 24)),), "#6a8af0", 260, 36) for a in range(30, 390, 60)]; k.lamp((cx, 7, cz), "#7a8af0", 130, 30)
    bones(k, *P(135, 22), 250, G(*P(135, 22)) - 0.2, 1.7); bones(k, *P(300, 21), 30, G(*P(300, 21)) - 0.2, 1.4, 6); anchor(k, *P(180, 23), 3.0, 200, G(*P(180, 23)) - 0.8, roll=24); anchor(k, *P(52, 24), 2.4, 70, G(*P(52, 24)) - 0.6, roll=-30); chain(k, (*(lambda p: (p[0], G(*p) + 8.6, p[1]))(P(180, 23)),), (*(lambda p: (p[0], 22.0, p[1]))(P(180, 38)),), 0.55, 3.0)
    grow(k, [(kind, *P(a, r), s, q) for kind, a, r, s, q in (("rock", 8, 27, 3.0, 1), ("rock", 90, 30, 3.6, 2), ("rock", 170, 30, 3.2, 3), ("rock", 225, 28, 3.4, 4), ("rock", 270, 30, 3.0, 5), ("rock", 318, 29, 3.4, 6), ("mics", 40, 30, 2.6, 1), ("mics", 128, 29, 2.4, 2), ("mics", 262, 29, 2.6, 3), ("brain", 80, 26, 2.2, 1), ("brain", 214, 25, 2.4, 2), ("brain", 350, 25, 2.0, 3), ("fan", 60, 33, 3.0, 1), ("fan", 160, 33, 3.0, 2), ("fan", 282, 32, 3.2, 3), ("cones", 100, 27, 2.6, 0), ("cones", 235, 32, 2.8, 3), ("cones", 345, 32, 2.6, 5), ("tuba", 192, 27, 3.0, 20), ("clam", 20, 22, 1.8, 200), ("clam", 252, 22, 1.6, 70))])
    for i, a in enumerate((95, 275)):                                        # ships that came too late: masts with lamps out
        x, z = P(a, 30); y = G(x, z); k.T("wood", hose([(x, y - 0.5, z), (x + 1.5, y + 15, z + 2)], [0.42, 0.22], 8), "#5a4a5a"); [k.T("wood", hose([(x + 1.5 * v / 15 - 4 + v * 0.1, y + v, z + 2 * v / 15), (x + 1.5 * v / 15 + 4 - v * 0.1, y + v + 0.8, z + 2 * v / 15)], [0.18], 6), "#5a4a5a") for v in (7.5, 11.5)]; k.P(flat_([(x - 2.4, y + 7.6, z + 1.0), (x + 3.4, y + 8.1, z + 1.0), (x + 2.6, y + 11.2, z + 1.5), (x + 0.2, y + 9.6, z + 1.3), (x - 1.4, y + 10.9, z + 1.5)], (0, 0.1, 1)), "#6a6078")
    hoop(k, (cx, 31.3, 469.75), (0, 0, 1), 2.05, 0.30, "#8a9ac0", 12); k.lamp((cx, 32.5, 473), "#8fb0ff", 60, 14); k.halo((cx, 31.3, 470.2), 3.2, "#8fb0ff", 0.30)


# =============================================================================================== 11 inside
def d11(k, key, f):
    cx, cz = f.C11; G = k.gy; BONE, D = "#f4e0c8", math.radians; roof = lambda x, z: float(k.cur.roof(np.array(x), np.array(z)))                                             # noqa: E731
    smoothed(k, [(cx, 15.0, cz - 17.0), (cx, 15.2, cz), (cx, 15.0, cz + 17.0)], [0.34, 0.5, 0.34], BONE); [k.P(mf.sphere(0.78, 8, 5).scale(1, 0.6, 0.7).move(cx, 15.0, z), BONE) for z in np.arange(cz - 15, cz + 16, 3.0)]
    for i, z in enumerate(np.arange(cz - 13.5, cz + 14, 4.5)):               # a cathedral of ribs
        w = 16.6 * math.sqrt(max(0.05, 1 - ((z - cz) / 19) ** 2)); [smoothed(k, [(cx + e * w * math.sin(t) * 0.97, 15.0 * math.cos(t * 0.92) ** 0.75 if t < 1.6 else 0.2, z) for t in np.linspace(0.0, 1.62, 13)], [0.42, 0.52, 0.44, 0.38], BONE, 8, "mesh") for e in (-1, 1)]
        for e in (-1, 1):
            k.block((cx + e * w * 0.965, 2.0, z), (0.9, 4.0, 0.9), "bone rib")
    for x, z, a, b in f.POOL:                                                # the green soup
        t = np.arange(26) * 2 * math.pi / 26; q = 1 + 0.05 * np.sin(3 * t + x); [k.glow(flat_([(x + a * w * v * math.cos(s), y_, z + b * w * v * math.sin(s)) for s, v in zip(t, q)], (0, 1, 0), False), c_, 0.95) for w, y_, c_ in ((0.955, -0.145, "#3f9a34"), (0.87, -0.138, "#66c838"), (0.68, -0.130, "#8ee046"), (0.40, -0.122, "#b4f25e"))]; g = np.random.default_rng(int(x)); [k.glow(mf.torus(r_, r_ * 0.14, 12, 3).move(x + a * 0.75 * u, -0.10, z + b * 0.75 * v), "#e0ffa0", 1.0) for u, v, r_ in zip(g.uniform(-0.7, 0.7, 9), g.uniform(-0.7, 0.7, 9), g.uniform(0.10, 0.36, 9))]; k.lamp((x, 0.9, z), "#a0f04a", 14 + 3.0 * a, 7 + a)
    # two places where the skin is thin
    for e, z in ((-1, cz + 2.2), (1, cz - 2.4)):
        x = cx + e * 16.4; n = unit(np.array([-e, 0.10, 0.0])); oval_card(k, "stain", (x - e * 1.1, 6.0, z), n, 4.95, 9.9); smoothed(k, [(x - e * 1.05, 6.0 + 4.75 * math.sin(t), z + 2.35 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 23)], [0.36], "#e88a9a", 7); k.light_beam((x - e * 1.2, 6.0, z), (cx + e * 4.0, 0.2, z + 1.0), 1.9, 3.2, "#9ae8f0", 0.32, 0.04, 3); k.lamp((x - e * 3.4, 5.0, z), "#8ae0f0", 50, 13)
    # the heart hangs here; pipes like arteries run to it
    hx, hz = cx, cz + 14.6
    for a in (0.5, 1.2, 1.95, 2.65, 3.6, 5.8):
        d = np.array([math.cos(a), math.sin(a)]); p = curve3([(hx + d[0] * 1.2, 5.6 + d[1] * 1.2, hz + 0.6), (hx + d[0] * 3.2, 5.6 + d[1] * 2.8, hz + 1.3), (hx + d[0] * 5.6, max(0.4, 5.6 + d[1] * 5.4), hz + 4.4)], 4); smoothed(k, p, [0.34, 0.46, 0.80], ("#ff5a72", "#c070ff")[int(a * 3) % 2], 9, "mesh", caps=True)
    k.lamp((hx, 6, hz - 3), "#ff4a4a", 70, 14); k.halo((hx, 5.6, hz + 0.8), 4.4, "#ff4a5a", 0.40)
    for e in (-1, 1):                                                        # loudspeakers of the club beside it
        with k.here(hx + e * 6.6, hz - 2.2, 180 + e * 28, G(hx + e * 6.6, hz - 2.2)):
            k.T("black", mf.box(2.0, 3.6, 1.2), "#4a2a5a"); [k.round_card("cone", (0, 0.95 + 1.75 * j, 0.62), (0, 0, 1), 0.82, 16) for j in range(2)]; k.block((0, 1.8, 0), (2.0, 3.6, 1.2), "wood loudspeaker")
    # the club of the swallowed: a bar from half a boat, bottles, a sign, somebody who still mixes
    with k.here(cx + 12.6, cz + 3.0, 270, G(cx + 12.0, cz + 3.0)):
        k.P(hose([(-3.0, 0.55, 0.2), (-1.5, 0.5, 0.55), (0, 0.5, 0.65), (1.5, 0.5, 0.55), (3.0, 0.55, 0.2)], [0.55], 8), "#b85a3a"); k.T("wood", mf.box(6.2, 0.12, 0.95).move(0, 1.05, 0.35), "#e8b070"); k.block((0, 0.56, 0.35), (6.2, 1.12, 1.1), "wood bar"); g = np.random.default_rng(2)
        for i in range(13):
            u = -2.7 + 0.45 * i; c = (TURQ, PINK, GOLD, LIME, "#ff7a4a")[i % 5]; h = g.uniform(0.28, 0.46); k.glow(mf.lathe([(0.075, 0.0), (0.075, h * 0.6), (0.028, h * 0.78), (0.028, h)], 6, cap_ends=False).move(u, 1.95 + 0.62 * (i % 2), -0.62), c, 0.95)
        [k.T("wood", mf.box(6.0, 0.08, 0.36).move(0, 1.87 + 0.62 * j, -0.65), "#8a5a34") for j in (0, 1)]; k.card("martini", (0, 4.6, -1.0), (0, 0.08, 1), 2.6, 2.6); k.halo((0, 4.5, -0.6), 2.4, TURQ, 0.36); k.lamp((0, 3.4, 1.0), "#ff7ac0", 30, 10)
        with k.here(0.9, -0.2, 0, 0.0):                                      # the barkeeper
            k.P(hose([(0, 0.7, 0), (0, 1.5, 0)], [0.07, 0.06], 6), BONE); [k.P(mf.torus(0.20 - 0.02 * j, 0.03, 10, 4).scale(1, 1, 0.65).move(0, 1.10 + 0.12 * j, 0), BONE) for j in range(4)]; k.P(mf.sphere(0.20, 9, 6).scale(0.9, 1, 0.95).move(0, 1.78, 0.02), BONE); [k.P(mf.sphere(0.052, 6, 4).move(e * 0.075, 1.80, 0.18), "#2a1a2a") for e in (-1, 1)]; k.P(mf.box(0.16, 0.05, 0.06).move(0, 1.62, 0.15), "#fff6e0"); [k.P(hose([(e * 0.18, 1.45, 0), (e * 0.42, 1.25, 0.2), (e * 0.30, 1.22, 0.52)], [0.04, 0.03], 5), BONE) for e in (-1, 1)]; k.P(flat_([(-0.16, 1.50, 0.13), (0, 1.46, 0.16), (-0.16, 1.40, 0.13)], (0, 0, 1)), WEAK); k.P(flat_([(0.16, 1.50, 0.13), (0, 1.46, 0.16), (0.16, 1.40, 0.13)], (0, 0, 1)), WEAK); k.T("steel", mf.cylinder(0.07, 0.26, 8, True, 0.05).move(0.30, 1.24, 0.55), SILVER); k.P(mf.cylinder(0.20, 0.10, 10).move(0, 1.94, 0), "#c82a4a")
        [(k.T("steel", mf.cylinder(0.04, 0.70, 6).move(u, 0, 1.65), SILVER), k.T("velvet", mf.cylinder(0.24, 0.12, 10).move(u, 0.68, 1.65), "#e83a5a"), k.block((u, 0.4, 1.65), (0.4, 0.8, 0.4), "steel stool")) for u in (-2.2, -0.8, 0.8, 2.2)]
    # half a bus
    with k.here(cx - 11.6, cz - 6.2, 62, G(cx - 11.6, cz - 6.2) - 0.35, roll=-9):
        w, h, L = 2.4, 2.7, 6.4; [k.card("bus", (e * w / 2, 0.5 + h / 2, 0), (e, 0, 0), L, h) for e in (-1, 1)]; [k.card("bus", (e * (w / 2 - 0.06), 0.5 + h / 2, 0), (-e, 0, 0), L, h) for e in (-1, 1)]; k.T("rust", mf.box(w, 0.10, L).move(0, 0.45, 0), "#6a4a3a"); k.T("mustard", mf.box(w, 0.10, L).move(0, 0.5 + h, 0), "#e8b02e"); k.T("mustard", mf.box(w, 0.9, 0.12).move(0, 0.5, L / 2), "#d8402e"); [k.glow(mf.cylinder(0.17, 0.06, 10).rotate(x=90).move(e * 0.8, 1.0, L / 2 + 0.08), "#fff2b8", 1.1) for e in (-1, 1)]; [k.light_beam((e * 0.8, 1.0, L / 2 + 0.1), (e * 1.4, 0.9, L / 2 + 6), 0.14, 1.1, "#ffe69a", 0.28) for e in (-1, 1)]; [k.T("rubber", mf.cylinder(0.48, 0.26, 12).rotate(z=90).move(e * 1.12 + 0.13, 0.46, q)) for e in (-1, 1) for q in (-2.0, 2.0)]; [k.T("velvet", mf.box(0.9, 0.9, 0.5).move(e * 0.65, 0.55, q), "#25a8a0") for e in (-1, 1) for q in (-1.6, 0.0, 1.6)]; k.block((0, 1.8, 0), (w, 2.7, L), "metal bus")
    piano(k, cx - 9.4, cz + 10.6, 130, G(cx - 9.4, cz + 10.6) - 0.05, roll=4, s=1.25); k.lamp((cx - 8.6, 3.6, cz + 9.4), "#b07aff", 26, 10); chandelier(k, cx, cz + 0.5, 0.95, 14.6, -1, 8, "#ff9ad8", 60, False, 2)
    with k.here(cx + 10.4, cz - 9.6, 300, G(cx + 10.4, cz - 9.6)):           # a fridge that still works
        k.T("white", mf.box(1.1, 2.1, 0.9), "#dff0f0"); k.glow(flat_([(-0.45, 0.25, 0.46), (0.45, 0.25, 0.46), (0.45, 1.95, 0.46), (-0.45, 1.95, 0.46)], (0, 0, 1), False), "#e8ffff", 1.0); [k.T("steel", mf.box(0.9, 0.04, 0.1).move(0, v, 0.45), SILVER) for v in (0.7, 1.15, 1.6)]; [k.P(mf.box(0.16, 0.24, 0.10).move(u, v, 0.47), c) for u, v, c in ((-0.25, 0.74, WEAK), (0.1, 0.74, LIME), (0.2, 1.19, GOLD), (-0.15, 1.19, PINK))]; k.T("white", mf.box(0.08, 2.0, 0.95).rotate(y=-38).move(-0.86, 0.05, 0.72), "#dff0f0"); k.block((0, 1.05, 0), (1.2, 2.1, 1.0), "metal fridge"); k.light_beam((0, 1.1, 0.5), (0, 0.6, 3.4), 0.5, 1.2, "#e8ffff", 0.26); k.lamp((0, 1.4, 1.4), "#d8ffff", 14, 7)
    for i in range(11):                                                      # the way in: teeth above and below, a tongue
        a = math.pi * (0.5 + (i - 5) * 0.075); X, Z_ = cx + 17 * 0.93 * math.cos(a), cz - 19 * 0.93 * math.sin(a); low = 1.5 + 0.7 * (i % 2); [k.P(mf.cone(0.52, h, 7).rotate(x=r).move(X, y, Z_), "#fff0d0") for h, r, y in ((low, 0, 0.0), (1.9 + 0.8 * ((i + 1) % 2), 180, 7.6))] if abs(i - 5) > 1 else k.P(mf.cone(0.52, 2.4, 7).rotate(x=180).move(X, 7.6, Z_), "#fff0d0")
    m = mf.sphere(1.0, 16, 8).scale(3.1, 0.34, 4.0).move(cx, -0.05, cz - 14.0); m.UV = np.float32(m.P[:, [0, 2]]); k.pk_skin(m, ("flesh", "#ff7a90")); k.lamp((cx, 5, cz - 13), "#ffb0c0", 40, 12); smoothed(k, curve3([(cx, 15.2, cz - 14.4), (cx + 0.2, 12.2, cz - 14.3), (cx - 0.1, 9.6, cz - 14.5)], 4), [0.42, 0.34, 0.7], "#e85a78", 8)
    for x, z, a, q in f.SAFE:                                                # cases of the road crew
        with k.here(x, z, a, G(x, z)):
            k.boxed(2.4, 1.05, 1.5, "tourcase:0", tint=((1, 1, 1), (1.3, 0.9, 0.8), (0.8, 1.2, 1.1))[q]); k.block((0, 0.525, 0), (2.4, 1.05, 1.5), "metal case"); [k.T("steel", mf.box(0.20, 0.20, 0.20).move(u * 1.12, v, w * 0.68), SILVER) for u in (-1, 1) for v in (-0.02, 0.88) for w in (-1, 1)]; k.glow(mf.box(2.2, 0.03, 0.06).move(0, 1.055, 0.68), GRAB, 1.0); k.glow(mf.box(2.2, 0.03, 0.06).move(0, 1.055, -0.68), GRAB, 1.0)
    [tableau(k, x, z, i) for i, (x, z) in enumerate(((cx - 9.6, cz + 5.6), (cx + 6.6, cz - 12.6), (cx - 5.4, cz - 12.8), (cx + 7.6, cz + 8.4)))]


def tableau(k, x, z, q):
    """A round table with a lamp of the club."""
    y = k.gy(x, z); c = (PINK, TURQ, GOLD, LIME)[q % 4]; k.T("steel", mf.cylinder(0.07, 0.92, 7).move(x, y, z), SILVER); k.T("black", mf.cylinder(0.72, 0.07, 14).move(x, y + 0.92, z), "#5a2a5a"); k.glow(mf.sphere(0.16, 8, 5).move(x, y + 1.16, z), c, 1.1); k.halo((x, y + 1.16, z), 0.8, c, 0.42); k.lamp((x, y + 1.5, z), c, 9, 6); k.block((x, y + 0.5, z), (1.1, 1.0, 1.1), "steel table")


# =============================================================================================== the ride home
def dride(k, key, f):
    sky.morning(k); y = 2.2; W = "#a06a40"                                   # the pier, all the people came
    k.T("wood", mf.box(44, 0.30, 7).move(60, y - 0.30, 341), W); [k.T("wood", mf.cylinder(0.32, 3.2, 8).move(x, -1.0, 338.0), "#6a4430") for x in np.arange(40, 82, 5.0)]; [k.card("crowd", (x, y + 0.90 + 0.35 * r, 338.6 + 1.5 * r), (0, 0, -1), 7.6, 1.9 + 0.2 * r) for r in range(3) for x in np.arange(42.5 + 1.6 * r, 80, 7.4)]; k.T("wood", mf.box(44, 0.12, 0.14).move(60, y + 0.95, 337.7), W)
    for x in np.arange(40, 82, 6.6):
        k.T("wood", mf.cylinder(0.10, 4.4, 6).move(x, y - 0.2, 337.7), "#6a4430"); k.glow(mf.sphere(0.26, 8, 5).move(x, y + 4.4, 337.7), "#ffe08a", 1.1); k.halo((x, y + 4.4, 337.5), 1.3, "#ffd07a", 0.4)
    [k.bulbs((x, y + 4.4, 337.7), (x + 6.6, y + 4.4, 337.7), 8, "#ffcf7a", 0.7, 0.0, 5.0, 99, ("#ff8a6a", "#ffe08a", "#8ff0e0", "#ff8ac0")) for x in np.arange(40, 78, 6.6)]
    for x, z, c in ((44, 214, WEAK), (78, 232, LIME), (42, 262, GOLD), (80, 284, WEAK), (46, 306, LIME), (75, 206, GOLD)):            # buoys and small boats
        k.T("red", mf.lathe([(0.9, -0.4), (1.0, 0.3), (0.35, 1.9), (0.12, 2.1)], 10, cap_ends=False).move(x, 0, z), c); k.T("white", mf.lathe([(0.80, 0.75), (0.62, 1.15)], 10, cap_ends=False).scale(1.03, 1, 1.03).move(x, 0, z)); k.glow(mf.sphere(0.20, 7, 4).move(x, 2.25, z), "#fff0b0", 1.1); k.halo((x, 2.25, z), 0.9, "#fff0b0", 0.4)
    for x, z, a, c in ((40.5, 238, 20, "#d84a3a"), (81, 258, 200, "#2a8a90"), (43, 288, 60, "#e8b02e")):
        with k.here(x, z, a, 0.0):
            k.P(hose([(0, 0.25, -2.4), (0, 0.15, 0), (0, 0.45, 2.6)], [0.55, 0.85, 0.12], 8), c); k.T("wood", rod((0, 0.4, 0.2), (0, 4.2, 0.2), 0.05)); k.P(flat_([(0.08, 1.2, 0.2), (0.08, 4.1, 0.2), (0.08, 1.2, -2.0)], (1, 0, 0)), "#fff0d8")
