"""GHOST TRAIN: a dead seaside pier at night, still running for nobody. RECORD 1, track 3 (surf punk, 150 BPM).
With --midnight the same line and geometry become the B-side GHOST TRAIN MIDNIGHT: lights out, green paint, lanterns, thick mist.
    ./run.sh build_ghost_train.py [--midnight] [--fast] [--fly] [--install]
    --look: pictures of the last build, no bake and no lock (with --shots, --fly, --mirrors)
    --line: only the line and its plan      --rules: the check without a bake (needs no lock)
    --shots 330,790,1797: single pictures from the pilot's eye at these s

World: x east, z north (out to sea). Sea y = 0, pier deck y = 26, the pier runs along x = 0. Moon a little west of north.
Pictures and textures are painted in ghost_train_art.py."""
import json
import math
import os
import sys

import numpy as np

import giants
import trackkit as tk
from trackkit import mf, moved
from mapforge import prims

import ghost_train_art as art
import tunnel_art
from ghost_train_art import BONE, GOLD, GREEN, INK, RED, TEAL, VIOLET, WARM

MID = "--midnight" in sys.argv
t = tk.Track("ghost-train-midnight" if MID else "ghost-train", "GHOST TRAIN MIDNIGHT" if MID else "GHOST TRAIN",
             song="ghost_train_midnight" if MID else "ghost_train", bpm=150,
             tagline="the pier woke up" if MID else "a dead pier, still running for nobody", far=1100)
DECK, LINE = 26.0, 42.5
RUST, IRON, DIM = "#7a4630", "#4a5254", "#6a3d18"
rng = np.random.default_rng(1957)

# =============================================================================================== the line
pen = t.pen(0, LINE, 0, heading=0)
pen.straight(262, 0).mark("mouth").straight(56, -1.5).arc(80, 70, 0).arc(75, -130, 0).arc(90, 60, 0).mark("skull")
pen.straight(70, -7).mark("moon").arc(115, 60, -10).mark("climb").arc(115, 120, 43).mark("top")
pen.straight(80, 4).mark("hall").arc(60, -60, 2).arc(60, 120, 4).arc(60, -60, 2).mark("hall_end")
pen.straight(120, 6).mark("chairs").arc(50, 180, 16).mark("run_in").straight(74, 6).mark("wheel1").straight(54, 0).arc(50, -180, -4).straight(54, -6).mark("wheel2")
pen.straight(36, -4).mark("dive").straight(130, -76).mark("low").go(0, 11.8, 14, heading=180, r=70).mark("under").straight(314, 0).mark("tower")
pen.arc(55, -90, 6); TOWER = (pen.x, pen.z - 55.0); pen.arc(55, 270, 40).mark("swoop")
pen.straight(110, -14).straight(-(pen.z) - 190).mark("final").straight(190, LINE - pen.y)
pen.pts.pop()
t.line(pen)
S, L = t.s, t.length
W1, W2 = S("wheel1"), S("wheel2")
t.gates = [0, 85, 168, 244, 384, 520, 652, 735, 836, 935, 1025, S("hall") - 4, S("hall_end") + 4, 1548, S("run_in") + 10, W1 + 48, W1 + 132, W2 - 42, W2 + 46, S("low") - 52, 2292, 2408, 2545, 2690, 2820, 2985, L - 372, L - 252, L - 118]
t.radius(290, S("skull") + 4, 10.5); t.radius(2275, 2800, 10.5)
if "--line" in sys.argv:
    t.plan(); sys.exit()

# =============================================================================================== air, sky, moon
MOON = 347
if MID:
    zen, hor, nad, glo = "#03100c", "#16413a", "#0a2620", "#3f8f6a"; t.fog(hor, 0.0042); t.sun(MOON, 24, "#8fe0b0", 0.34, glow=0.2)
else:
    zen, hor, nad, glo = "#04111a", "#1d5152", "#0b2a2e", "#5fa090"; t.fog(hor, 0.00165); t.sun(MOON, 22, "#a8e8dc", 0.62, glow=0.2)
os.makedirs(tk.os.path.join(tk.STAGE, t.slug), exist_ok=True); PANO = os.path.join(tk.STAGE, t.slug, "night-%s%s.png" % (art.rev(), "-m" if MID else ""))
if not os.path.exists(PANO):
    art.night(PANO, MOON, 14.5, zen, hor, nad, glo, radius=11.5, moon="#c9f2b0" if MID else "#f6eecb")
t.sky(zen, hor, nad, light=0.85, floor=(0.030, 0.050, 0.055), panorama=PANO)
t.racers_light("#4a7a80", "#3a5a5c", "#1a2a2c", 0.75); t.ground_y = 0.0; t.cell = 330.0; t.par = 43.0 if MID else 38.0      # the rivals' pace the game expects of record 3 and record 1

# =============================================================================================== materials (few on purpose)
R = art.rev()
vortex = t.mat("vortex", tunnel_art.vortex, tile=100.0, size=1024, relief=0.0, rev=tunnel_art.rev(tunnel_art.vortex)); skull_paint = t.mat("bone", tunnel_art.bone, tile=100.0, size=512, relief=0.0, rev=tunnel_art.rev(tunnel_art.bone))
peel = t.mat("peel", art.peel_boards, tile=6.0, relief=0.7, rev=R); deck = t.mat("deck", art.deck_print, tile=9.0, size=1024, relief=0.4, rev=R)
iron = t.mat("iron", "rusted_metal", tile=5.0, color="#8a8a84", rust="#7a3b1c", rust_amount=0.5); crust = t.mat("crust", art.barnacles, tile=3.5, relief=0.8, rev=R); flat = t.mat("flat", art.flat_paint, tile=9.0, size=256, relief=0.0, rev=R)
pics = t.mat("pics", art.painted, tile=art.PM, size=2048, relief=0.0, rev=R); scenes = t.mat("scenes", art.ride_scenes, tile=art.PM, size=1024, relief=0.0, rev=R); glass = t.mat("glass", art.mirror_glass, tile=7.0, relief=0.0, rev=R)
sea = t.mat("sea", art.night_sea, kind="gloss", tile=42.0, size=1024, relief=0.3, rev=R); lace = t.mat("lace", art.holes, kind="cut", tile=8.0, relief=0.0, rev=R); glow = t.mat("glow", kind="glow", emit=1.3); haze = t.mat("haze", kind="beam")
BULB = GREEN if MID else WARM
for q in t.mats.values():                                                     # unshaded materials never read roughness or occlusion: leave those maps out (half the memory)
    if q.m.unshaded and q.m.gen:
        q.m.textures = lambda f=q.m.textures: {k: v for k, v in f().items() if k != "orm"}


# =============================================================================================== props
def octa(points, r, squash=1.0):
    """Many bulbs as one mesh: eight triangles each."""
    P = np.asarray(points, float).reshape(-1, 3); q = np.array([(1, 0, 0), (-1, 0, 0), (0, squash, 0), (0, -squash, 0), (0, 0, 1), (0, 0, -1)], float); f = np.array([(0, 2, 4), (4, 2, 1), (1, 2, 5), (5, 2, 0), (4, 3, 0), (1, 3, 4), (5, 3, 1), (0, 3, 5)])
    V = (P[:, None] + q[None] * (np.asarray(r, float).reshape(-1, 1, 1))).reshape(-1, 3); m = mf.Mesh(V, (f[None] + 6 * np.arange(len(P))[:, None, None]).reshape(-1, 3), np.tile(q / np.linalg.norm(q, axis=1)[:, None], (len(P), 1)), np.zeros((len(V), 2)))
    g = m.P[m.I]; n = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); bad = (n * (g.mean(1) - np.repeat(P, 8, 0))).sum(1) < 0; m.I[bad] = m.I[bad][:, ::-1]
    return m


def plate(poly, z=0.0, holes=(), pic=None, box=None, front=-1, depth=0.0):
    """A flat cut-out in the xy plane that faces the pilot (-z). pic = atlas picture stretched over box (x0, y0, x1, y1). depth gives it an edge."""
    pts, tri = prims.triangulate([tuple(map(float, q)) for q in poly], [[tuple(map(float, q)) for q in h] for h in holes]); pts = np.asarray(pts, float); P = np.c_[pts, np.full(len(pts), z)]; UV = pts.copy()
    if pic is not None:
        c = art.cell(pic) if isinstance(pic, str) else pic; b = box or (pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max()); UV = np.stack([c[0] + (pts[:, 0] - b[0]) / (b[2] - b[0]) * (c[2] - c[0]), c[1] + (pts[:, 1] - b[1]) / (b[3] - b[1]) * (c[3] - c[1])], 1)
    m = mf.Mesh(P, tri, np.tile([0, 0, float(front)], (len(P), 1)), UV); g = m.P[m.I]; n = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0])[:, 2]; bad = n * front < 0; m.I[bad] = m.I[bad][:, ::-1]
    if depth <= 0:
        return m
    return mf.concat([m, prims.extrude_xy(poly, depth, holes, z0=z + 0.01, caps=False)])


def facing(m, d):
    """Turns every triangle toward direction d (flat shapes whose winding is a nuisance)."""
    g_ = m.P[m.I]; n = np.cross(g_[:, 1] - g_[:, 0], g_[:, 2] - g_[:, 0]); bad = n @ np.asarray(d, float) < 0; m.I[bad] = m.I[bad][:, ::-1]; m.recompute_normals(); return m


def both(m):
    """The same sheet seen from both sides."""
    b_ = m.copy(); b_.P = np.float32(b_.P - b_.N * 0.07); return mf.concat([m, b_.flip()])


def bar(mat, s0, s1, lat, vert, w, h, tint, step=6):
    """A beam that follows the line, with closed ends."""
    t.add(mat, t.loft(s0, s1, sq(lat, vert, w, h), step=step), tint=tint, refine=False); q = sq(0, 0, w, h); t.add(mat, [t.put(plate(q, 0), s0, lat, vert), t.put(plate(q, 0, front=1), s1, lat, vert)], tint=tint, refine=False)


def oval(x, y, rx, ry, n=20, turn=0.0):
    a = np.arange(n) * 2 * math.pi / n; c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); u, v = np.cos(a) * rx, np.sin(a) * ry
    return [(x + p * c - q * s, y + p * s + q * c) for p, q in zip(u, v)]


def picture(name, w, h, both=False):
    """An upright board with an atlas picture, facing -z."""
    m = plate([(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], 0, pic=name)
    return m if not both else mf.concat([m, moved(m, ry=180, z=0.3)])


def spook(h=5.0, seg=12, arms=True):
    """A bed-sheet ghost of height h with its top at y = 0.5 h: (cloth, holes). The cloth is dipped in shadow toward the hem and the folds are drawn with ink."""
    r = h * 0.32; prof = [(r * 1.25, -0.5 * h), (r * 1.02, -0.2 * h), (r * 0.92, 0.12 * h), (r * 0.72, 0.34 * h), (r * 0.36, 0.46 * h), (0.001, 0.5 * h)]; ys, rs = [q[1] for q in prof], [q[0] for q in prof]

    def cloth(a, y, wide=1.0):                                                # a point of the sheet: angle, height before it billows
        k = np.clip((-0.15 * h - y) / (0.35 * h), 0, 1); q = np.interp(y, ys, rs) * (1 + 0.16 * k * np.sin(a * 5)) * wide; return np.stack([q * np.cos(a), y + 0.07 * h * np.sin(a * 5 + 1) * k, q * np.sin(a)], -1)
    m = mf.lathe(prof, seg); m.P = np.float32(cloth(np.arctan2(m.P[:, 2], m.P[:, 0]), m.P[:, 1].astype(float), np.hypot(m.P[:, 0], m.P[:, 2]) / np.maximum(np.interp(m.P[:, 1], ys, rs), 1e-6)))
    rim = np.unique(np.round(np.arctan2(m.P[:, 2], m.P[:, 0])[np.hypot(m.P[:, 0], m.P[:, 2]) > 0.2 * h], 4)); parts = [m]
    if arms:
        for sx in (-1, 1):
            parts.append(moved(mf.cylinder(0.055 * h, 0.34 * h, 6, r_top=0.075 * h), sx * r * 0.7, 0.08 * h, -r * 0.25, rz=-sx * 62, rx=-22))

    def on(poly, lift):                                                       # a cut-out laid on the front of the sheet
        q = plate(poly, 0); R_ = np.interp(q.P[:, 1], ys, rs); q.P[:, 2] = -np.sqrt(np.maximum(R_ ** 2 - q.P[:, 0] ** 2, (0.3 * R_) ** 2)) - lift * h; return q
    dark = [on(oval(-r * 0.36, 0.2 * h, r * 0.20, r * 0.31, 10, -14), 0.02), on(oval(r * 0.36, 0.2 * h, r * 0.20, r * 0.31, 10, 14), 0.02), on(oval(0, 0.03 * h, r * 0.20, r * 0.32, 10), 0.02)]; parts += [on(oval(sx * r * 0.36 + r * 0.06, 0.235 * h, r * 0.055, r * 0.075, 6), 0.027) for sx in (-1, 1)]      # a glint in each eye
    for n_, a in enumerate(map(float, rim)):               # a fold wherever the hem turns in
        if math.sin(5 * a) < -0.3:
            w = np.array([0.034, 0.020]) * h; e = np.array([-math.sin(a), 0, math.cos(a)]); lo, up = cloth(a, np.array([-0.5, -0.2]) * h, 1.02), cloth(a, np.array([-0.2, 0.12]) * h, 1.02); top = lo[1] + (up[1] - lo[1]) * (0.35, 0.8, 0.55)[n_ % 3]
            dark.append(facing(mf.Mesh([lo[0] - e * w[0], lo[0] + e * w[0], lo[1] - e * w[1], lo[1] + e * w[1], top], [(0, 1, 2), (1, 3, 2), (2, 3, 4)]), (math.cos(a), 0, math.sin(a))))
    hem = m.copy(); hem.I = hem.I[hem.P[hem.I].mean(1)[:, 1] < -0.22 * h]; hem.P = np.float32(hem.P * [0.95, 1, 0.95] + [0, 0.02, 0]); dark += [hem.flip(), facing(plate(oval(0, 0, r * 1.05, r * 1.05, seg), 0).rotate(90, 0, 0).move(0, -0.3 * h, 0), (0, -1, 0))]      # the dark inside of the sheet
    a_ = mf.concat(parts); k = np.clip((0.16 * h - a_.P[:, 1]) / (0.62 * h), 0, 1)[:, None]; a_.C[:, :3] *= np.float32(1 - k * [[0.52, 0.40, 0.16]]); return a_, mf.concat(dark)


def inked(rows, w):
    """The rows of a moving part, its bone-white cloth turned into a glow in the dark and set off by an ink line. The line glows too (in black): so it neither catches nor blocks a lamp."""
    line = [m.copy() for mat, m, tint in rows if mat is flat and tint == BONE]
    for m in line:                                                            # corners that share a place move together, so the line has no gaps
        _, k = np.unique(np.round(m.P * 200).astype(np.int64), axis=0, return_inverse=True); k = k.reshape(-1); n = np.stack([np.bincount(k, m.N[:, q]) for q in range(3)], 1); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]; m.P = np.float32(m.P + n[k] * w)
    return [(glow, m, "#cfe0cc" if not MID else "#a9e69a") if mat is flat and tint == BONE else (mat, m, tint) for mat, m, tint in rows] + [(glow, mf.concat([m.flip() for m in line]), INK)]


def bone(a, b, r, seg=6):
    """A bone: shaft and two knobs."""
    a, b = np.asarray(a, float), np.asarray(b, float); return mf.concat([mf.tube([a, b], r, seg, False), octa([a, b], r * 1.9)])


def skull_head(r=2.4):
    """Small skull facing -z: (bone, dark)."""
    m = mf.sphere(r, 12, 8); m.P[:, 1] *= 0.95; jaw = mf.box(r * 1.05, r * 0.8, r * 1.0, 0.2 * r).move(0, -r * 1.35, -r * 0.35); z = -r * 0.93
    dark = [plate(oval(sx * r * 0.4, r * 0.02, r * 0.28, r * 0.32, 10), z - 0.06 * r) for sx in (-1, 1)] + [plate([(-r * 0.12, -r * 0.5), (r * 0.12, -r * 0.5), (0, -r * 0.22)], z - 0.1 * r)] + [plate([(r * (x - 0.03), -r * 1.25), (r * (x + 0.03), -r * 1.25), (r * (x + 0.03), -r * 0.75), (r * (x - 0.03), -r * 0.75)], -r * 0.86) for x in (-0.3, -0.1, 0.1, 0.3)]
    return mf.concat([m, jaw]), mf.concat(dark)


def frames(P, closed=False):
    """Tangent, up and right along a path of points (up stays as near to the sky as it can)."""
    P = np.asarray(P, float); T = tk.unit(np.roll(P, -1, 0) - np.roll(P, 1, 0))
    if not closed:
        T[0], T[-1] = tk.unit(P[1] - P[0]), tk.unit(P[-1] - P[-2])
    U = tk.unit(np.array([0, 1.0, 0]) - T * T[:, 1:2]); return T, U, tk.unit(np.cross(U, T))


def along(P, prof, closed=False, ends=False):
    """Sweeps a cross-section (right, up) along any path of points."""
    T, U, Rr = frames(P, closed); q = np.asarray(prof, float); G = P[:, None] + Rr[:, None] * q[None, :, 0:1] + U[:, None] * q[None, :, 1:2]; d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    if closed:
        G = np.concatenate([G, G[:1]]); d = np.append(d, d[-1] + np.linalg.norm(P[0] - P[-1]))
    return t._skin(G, d, True, False, 40.0, 1.0)


def sq(x, y, w, h=None):
    h = w if h is None else h; return [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]


def clear_of_line(p, need):
    """True when a point stands at least `need` metres from every bit of the line."""
    return np.min(np.linalg.norm(t.P - np.asarray(p, float), axis=1)) >= need


bulbs = [[], []]                                                             # the two halves of every chase
dead = np.random.default_rng(66)


def string(P, r=0.32, dead_share=0.22):
    """Bulbs at these points: a third are dead, the rest take turns on the beat."""
    for k, p in enumerate(np.asarray(P, float)):
        if dead.random() > dead_share:
            bulbs[k % 2].append((*p, r))


# =============================================================================================== the sea
g = np.concatenate([-np.geomspace(1500, 60, 9), [0], np.geomspace(60, 1500, 9)]); X, Z = np.meshgrid(g + 60, g + 150, indexing="ij"); P = np.stack([X, 0 * X, Z], -1).reshape(-1, 3); m = mf.Mesh(P, prims._grid_indices(len(g) - 1, len(g) - 1), np.tile([0, 1.0, 0], (len(P), 1)), P[:, [0, 2]]); m = prims._orient(m); m.UV = np.float32(m.UV * 0.5)      # out at sea the fans are twice as wide: you look down on them from high up
w_ = np.sin(m.P[:, 0] * 0.0061 + 1.3) * np.sin(m.P[:, 2] * 0.0083 + 0.4) + 0.5 * np.sin(m.P[:, 0] * 0.017 - m.P[:, 2] * 0.013); m.C[:, :3] = np.float32(np.clip(np.stack([2.35 + 0.45 * w_, 2.35 - 0.15 * w_, 2.45 + 0.30 * np.sin(m.P[:, 2] * 0.011)], 1), 1.4, 3.2)); t.add(sea, m, refine=False)
road = []; a = math.radians(MOON); f = np.array([math.sin(a), 0, math.cos(a)]); r_ = np.array([math.cos(a), 0, -math.sin(a)])                                           # the road of light on the water
for k in range(420):
    d = 60 + 900 * rng.random() ** 1.3; w = (14 + 0.10 * d) * rng.normal() * 0.62; c = np.array([18, 0, 640]) + f * d + r_ * w; lw = rng.uniform(2.5, 8) * (1 + d / 330); ln = rng.uniform(0.35, 0.9) * (1 + d / 260)
    if clear_of_line(c, 6):
        road.append(prims.quad(c - r_ * lw - f * ln + [0, .06, 0], c - r_ * lw * 0.7 + f * ln + [0, .06, 0], c + r_ * lw + f * ln + [0, .06, 0], c + r_ * lw * 0.75 - f * ln + [0, .06, 0]))
t.add(glow, prims._orient(mf.concat(road), ref=None) if False else mf.concat(road), tint="#5fb08c" if MID else "#b9e6cf")

q_ = prims.plane(62, 440, 1); xs, zs = np.linspace(-66, 66, 23), np.linspace(-360, 140, 80); X, Z = np.meshgrid(xs, zs, indexing="ij"); P = np.stack([X, 0 * X + 0.08, Z], -1).reshape(-1, 3); sm = prims._orient(mf.Mesh(P, prims._grid_indices(22, 79), np.tile([0, 1.0, 0], (len(P), 1)), P[:, [0, 2]])); sm.C[:, :3] *= np.float32(1.5 + 1.3 * tk.smoothstep(64, 30, np.abs(sm.P[:, 0])) * tk.smoothstep(255, 215, np.abs(sm.P[:, 2] + 110)))[:, None]; t.add(sea, sm)


def shine(x, z, col, n=9, w=1.6, step=2.3, ax=0.0):
    """The light of a lamp lying on the water: a ladder of dashes toward where the pilots come from (ax: degrees from north)."""
    f, g_ = np.array([math.sin(math.radians(ax)), 0, math.cos(math.radians(ax))]), np.array([math.cos(math.radians(ax)), 0, -math.sin(math.radians(ax))]); m = []
    for k in range(n):
        c = np.array([x, 0.16, z]) + f * step * k + g_ * rng.uniform(-0.5, 0.5) * w; a, b = w * rng.uniform(0.5, 1.15) * (1 - 0.6 * k / n), rng.uniform(0.18, 0.42); m.append(facing(prims.quad(c - g_ * a - f * b * 0.3, c - f * b, c + g_ * a + f * b * 0.2, c + f * b), (0, 1, 0)))
    t.add(glow, mf.concat(m), tint=col, refine=False, soft=True)


# =============================================================================================== the pier
Z0, Z1 = -640.0, 246.0
t.add(deck, moved(mf.box(56, 1.4, Z1 - Z0), 0, DECK - 1.4, (Z0 + Z1) / 2), refine=True, tint=1.25); t.add(iron, [moved(mf.box(1.0, 2.6, Z1 - Z0), x, DECK - 2.4, (Z0 + Z1) / 2) for x in (-28.2, 28.2)], tint="#6d7a76")
piles, crusts, braces, legs = [], [], [], []


def stocking(top, foot, k):
    """A leg of the pier: a striped stocking and a pointed shoe, toe toward whoever flies in under the boards."""
    a, b = ((RED, BONE), (GREEN, "#2a2048"), (WARM, "#7a2a5a"), (TEAL, BONE))[k % 4]; top, foot = np.asarray(top, float), np.asarray(foot, float); q = np.linspace(0, 1, 8); at = lambda u: foot + (top - foot) * u  # noqa: E731
    for c in (0, 1):
        legs.append((mf.concat([mf.tube([tuple(at(q[i])), tuple(at(q[i + 1]))], 0.98, 8, False) for i in range(c, 7, 2)]), (a, b)[c]))
    legs.append((mf.concat([giants.out(giants.ball(foot + [0, 0.5, 1.5], (1.5, 1.25, 3.3), 8, 4)), giants.out(giants.ball(foot + [0, 1.5, 4.7], (0.8, 0.8, 0.8), 6, 3)), mf.tube([tuple(foot + [0, 0.9, 0]), tuple(foot + [0, 2.4, 0])], 1.45, 8, False)]), (INK, BONE, RED, INK)[k % 4] if k % 4 else "#3a1a2a"))


for z in np.arange(Z0 + 14, Z1, 18.0):
    for x in (-26.5, -14.7, 14.7, 26.5):
        lean = rng.uniform(-0.5, 0.5); foot = np.array([x + lean, 0, z])
        if min(np.min(np.linalg.norm(t.P - np.array([x, y, z]), axis=1)) for y in (6, 11.5, 17)) < 12.6:
            continue
        if abs(x) < 20 and -400 < z < 110:                                    # the ones you fly between
            stocking((x, DECK - 1.3, z), (x + lean, 0.4, z), int(z // 18) + (x > 0)); continue
        piles.append(mf.tube([(x + lean, 1.0, z), (x, DECK - 1.3, z)], 0.95, 8, False)); crusts.append(mf.tube([(x + lean, -1.5, z), (x + lean * 0.8, 5.6 + rng.uniform(-1.2, 1.8), z)], 1.35, 9, True))
        if rng.random() < 0.75 and abs(x) > 20 and clear_of_line((x, 14, z + 9), 14):
            y0, y1 = (6.5, 22.5) if rng.random() < 0.5 else (22.5, 6.5); braces.append(mf.beam((x, y0, z), (x, y1, z + 18), 0.55))
    braces.append(moved(mf.box(55, 1.3, 1.1), 0, DECK - 2.7, z))
for p in legs:
    t.add(flat, p[0], tint=p[1], refine=False)
t.add(peel, piles, tint="#8d8672"); t.add(crust, crusts); t.add(deck, braces, tint="#a09a88")
for z in np.arange(-330, 90, 6.0):                                             # moonlight and bulbs leak through the boards
    if rng.random() < 0.7:
        x = rng.uniform(-24, 24); t.add(glow, moved(mf.box(0.16, 0.06, rng.uniform(3, 5.5)), x, DECK - 1.5, z), tint="#c98a3e" if rng.random() < 0.6 else "#5fa89a", refine=False)
t.add(lace, [prims.quad((x, DECK, z0), (x, DECK, z0 + 48), (x, DECK + 2.6, z0 + 48), (x, DECK + 2.6, z0), uv=[(0, 4.16), (48, 4.16), (48, 7.84), (0, 7.84)]) for x in (-27.6, 27.6) for z0 in np.arange(Z0, Z1 - 40, 48)], refine=False)

# bulb arches over the straight: the nearest things to the line, and most of its light
ARCH = [z for z in np.arange(-388, 246, 33.0) if abs(z) > 14]
arch_pts = [(-20.5, DECK), (-20.5, 44.0)] + [(20.5 * math.cos(q), 44.0 + 20.5 * math.sin(q)) for q in np.linspace(math.pi, 0, 15)] + [(20.5, DECK)]
for k, z in enumerate(ARCH):
    P = np.array([(x, y, z) for x, y in arch_pts]); up = np.array([(x * 1.045, 44 + (y - 44) * 1.045 if y > 44 else y, z) for x, y in arch_pts]); col = (RED, "#8f8a72", TEAL)[k % 3]
    G = np.stack([np.stack([P[:, 0] * 1.0, P[:, 1], P[:, 2] - 0.6], 1), np.stack([P[:, 0], P[:, 1], P[:, 2] + 0.6], 1), np.stack([up[:, 0], up[:, 1], up[:, 2] + 0.6], 1), np.stack([up[:, 0], up[:, 1], up[:, 2] - 0.6], 1)], 1); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); t.add(peel, t._skin(G, d, True, False, 40.0, 1.0), tint=col)
    u = np.linspace(0, d[-1], 34)[2:-2]; c = np.stack([np.interp(u, d, P[:, j]) for j in range(3)], 1); c[:, 0] *= 1.022; string(c - [0, 0, 0.75], 0.36, 0.55 if k in (3, 9) else 0.18)
    if k not in (3, 9):
        t.lamp((0, 60, z), BULB, level=1.6, at=17, reach=66); t.lamp((-13, 37, z), BULB, level=1.0, at=9, reach=32); t.lamp((13, 37, z), BULB, level=1.0, at=9, reach=32)
    for sx in (-1, 1):
        t.add(iron, moved(mf.box(1.8, 1.6, 1.8, 0.2), sx * 20.9, DECK, z), refine=False)
for z0, z1 in zip(ARCH[:-1], ARCH[1:]):                                       # bunting between the arches
    if z1 - z0 < 40:
        for x, y in ((-14.5, 58.6), (14.5, 58.6)):
            u = np.linspace(0, 1, 6); q = np.stack([np.full(6, x), y - 2.6 * 4 * u * (1 - u), z0 + (z1 - z0) * u], 1); n = len(q); m = mf.Mesh(np.concatenate([q, q - [0, 2.0, 0]]), [(i, i + 1, i + n) for i in range(n - 1)] + [(i + 1, i + n + 1, i + n) for i in range(n - 1)], [(np.sign(-x), 0, 0)] * (2 * n), np.concatenate([np.stack([u * 16, 0 * u + 3.84], 1), np.stack([u * 16, 0 * u + 0.16], 1)])); t.add(lace, m, soft=True, refine=False, vis=260)

# stalls down both sides, some lit, some shut for good; behind them the painters' big peeling faces
stripe = lambda k: (RED, BONE) if k % 3 else (TEAL, BONE)  # noqa: E731
for side in (-1, 1):
    for k, z in enumerate(np.arange(-372, 236, 19.0)):
        if abs(z) < 16 or rng.random() < 0.10 or -324 < z < -297 or -193 < z < -170:
            continue
        lit = rng.random() < 0.55; w, h, dp = 13.0, 7.4, 4.4; x = side * 25.0; ry = 90 * side; B = lambda m, px=0.0, py=0.0, pz=0.0, **q: moved(moved(m, px, py, pz, **q), x, DECK, z, ry=ry)  # noqa: E731,B023
        t.add(peel, [B(mf.box(w, h, 0.3), 0, 0, dp / 2), B(mf.box(0.35, h, dp), -w / 2), B(mf.box(0.35, h, dp), w / 2), B(mf.box(w + 0.6, 2.3, 0.7), 0, 0, -dp / 2)], tint=("#8c4a3c", "#50766f", "#74649a", "#8a7a4c")[k % 4], refine=False, vis=520)
        t.add(pics, B(picture(("stall0", "stall1", "stall2", "stall3")[k % 4], w - 0.6, 5.0), 0, 2.2, dp / 2 - 0.2), tint=1.0 if lit else 0.5, refine=False, vis=520)
        for j in range(6):
            c0, c1 = -w / 2 + w * j / 6 - 0.1, -w / 2 + w * (j + 1) / 6 + 0.1; t.add(flat, B(both(mf.concat([facing(prims.quad((c0, h + 0.8, dp / 2), (c0, h - 1.2, -dp / 2 - 1.8), (c1, h - 1.2, -dp / 2 - 1.8), (c1, h + 0.8, dp / 2)), (0, 1, -0.2)), facing(plate([(c0, h - 1.2), (c1, h - 1.2), ((c0 + c1) / 2, h - 2.7)], -dp / 2 - 1.8), (0, 0, -1))]))), tint=tk.rgb(stripe(k)[j % 2]) * (0.95 if lit else 0.6), refine=False, vis=520)
        if lit:
            t.lamp((x - side * 1.0, DECK + 5.6, z), (WARM, "#ff9a5a", "#9fd8c8")[k % 3] if not MID else GREEN, level=1.5, at=5, reach=30); string([(x - side * 3.95, DECK + 5.2, z + q) for q in np.linspace(-5.6, 5.6, 8)], 0.24)
FACES = ((-318, "moon"), (-206, "clown"), (-92, "squid"), (62, "cat"), (178, "moon"))
for k, (z, name) in enumerate(FACES):
    for side in (-1, 1):
        n = (name, ("clown", "squid", "cat", "moon", "clown")[k])[side > 0]; c = (side * 33.5, DECK - 1.0, z + 12 * side); m = moved(picture(n, 25, 25), *c, ry=side * 58, rx=0); t.add(pics, m); t.add(pics, moved(moved(picture(("cat", "squid", "moon", "clown", "squid")[k] if side > 0 else ("squid", "cat", "clown", "moon", "cat")[k], 24, 24), 0, 0.4, 0.95, ry=180), *c, ry=side * 58), tint=1.0); t.lamp(np.array(c) + [side * 17, 10, 9], WARM if not MID else GREEN, level=1.1, at=15, reach=40, aim=np.array(c) + [0, 12, 0], half=80); b = moved(mf.box(25.6, 25.6, 0.5), 0, -0.3, 0.35); t.add(deck, moved(b, *c, ry=side * 58), refine=False)
        for q in (-9, 9):
            t.add(iron, moved(moved(mf.beam((q, -2.5, 1.4), (q, 20, 1.4), 0.7), 0, 0, 0), *c, ry=side * 58), refine=False)
        e = np.array(c) + np.array([-side * 11, 15, -7]); t.lamp(e, WARM if not MID else GREEN, level=1.7, at=13, reach=40, aim=np.array(c) + [0, 12, 0], half=70)
t.wall(L - 335, L - 291, r=16.4); t.wall(L - 290.5, L - 1, r=17.9); t.wall(0, S("mouth") - 14, r=17.9); t.wall(S("mouth") - 13, S("mouth") - 2, x0=-15.5, x1=15.5, y0=-12.0, y1=10.5)

# =============================================================================================== the fairground at the pier head
PLAT = [(-46, 246), (182, 246), (182, 470), (150, 640), (-46, 640)]
top = plate([(x, z) for x, z in PLAT], 0); top.P = np.stack([top.P[:, 0], np.full(top.nv, DECK), top.P[:, 1]], 1); top.N[:] = (0, 1, 0); t.add(deck, prims._orient(top), tint=1.9); t.add(deck, [moved(mf.box(1, 1, 1), 0, 0, 0)] and prims.extrude_xy([(x, z) for x, z in PLAT], 2.6, caps=False).rotate(90, 0, 0).move(0, DECK - 1.3, 0), tint=0.8)
for x in np.arange(-44, 182, 25.0):
    for z in np.arange(250, 640, 26.0):
        edge = x < -40 or x > 150 or z < 256 or z > 610
        if (edge or rng.random() < 0.45) and (x < 160 or z < 460):
            t.add(peel, mf.tube([(x, 1, z), (x, DECK - 1, z)], 1.1, 7, False), tint="#7d786a", refine=False); t.add(crust, mf.tube([(x, -1, z), (x, 5.5, z)], 1.5, 7, True), refine=False)

for x, z, r, (a_, b_) in ((112, 300, 34, (RED, BONE)), (122, 432, 38, (VIOLET, GREEN)), (14, 452, 30, (TEAL, BONE)), (62, 584, 38, (RED, WARM))):      # sunbursts painted on the boards, to be seen from the wheels and the coaster
    for c in (0, 1):
        m = mf.concat([facing(mf.Mesh([(x + q0 * r * math.cos(w), DECK + 0.07, z + q0 * r * math.sin(w)) for q0, w in ((0.24, k * math.pi / 12), (1, k * math.pi / 12), (1, (k + 1) * math.pi / 12), (0.24, (k + 1) * math.pi / 12))], [(0, 1, 2), (0, 2, 3)]), (0, 1, 0)) for k in range(c, 24, 2)]); keep = np.array([-45 < p[0] < 181 and 247 < p[2] < 639 and (p[0] < 150 or p[2] < 470) for p in m.P[m.I].mean(1)]); m.I = np.array(m.I)[keep]; t.add(flat, m, tint=(a_, b_)[c], refine=False)
    t.lamp((x, DECK + 28, z), BULB, level=1.5, at=26, reach=74)

# =============================================================================================== the laughing mouth
FZ = 258.0
HEAD = [(-33, DECK - 0.5), (-34.5, 45), (-33.5, 58), (-29.5, 70), (-21, 80), (-10, 85.5), (0, 87), (10, 85.5), (21, 80), (29.5, 70), (33.5, 58), (34.5, 45), (33, DECK - 0.5)]
u = np.linspace(-1, 1, 21); lip_up = np.stack([23.5 * u, 60.5 + 5.0 * u ** 2 - 1.6 * (np.abs(u) > 0.99)], 1); MOUTH = [(-15.5, DECK + 0.6), (-19.5, 33), (-22.5, 45), (-24.5, 58)] + [tuple(p) for p in lip_up] + [(24.5, 58), (22.5, 45), (19.5, 33), (15.5, DECK + 0.6)]
big = lambda pts, k, c=(0, 55): [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k) for x, y in pts]  # noqa: E731
F = lambda m, dz=0.0: moved(m, 0, 0, FZ + dz)  # noqa: E731
t.add(flat, F(plate(big(HEAD, 1.055), 0, [big(MOUTH, 1.0)], depth=2.0), 1.0), tint=INK); t.add(peel, F(plate(HEAD, 0, [big(MOUTH, 1.045, (0, 47))], depth=1.2)), tint=GREEN); t.add(flat, F(plate(big(MOUTH, 1.045, (0, 47)), 0, [MOUTH], depth=1.4), -0.35), tint=INK); t.add(deck, F(plate(big(HEAD, 1.05), 0, [big(MOUTH, 1.0)], front=1), 3.1)); t.add(flat, F(plate(big(MOUTH, 1.045, (0, 47)), 0, [MOUTH], front=1), 1.06), tint=INK)
for sx in (-1, 1):
    ear = [(sx * 11, 85), (sx * 33, 66), (sx * 45, 103)]; t.add(flat, F(plate(big(ear, 1.10, (sx * 30, 85)), 0, depth=1.6), 2.6), tint=INK); t.add(deck, F(plate(big(ear, 1.10, (sx * 30, 85)), 0, front=1), 4.3)); t.add(peel, F(plate(ear, 0, depth=1.0), 1.4), tint=GREEN); t.add(flat, F(plate(big(ear, 0.52, (sx * 33, 87)), 0, depth=0.4), 0.7), tint=INK); string([(sx * a_, b_, FZ + 0.4) for a_, b_ in zip(np.linspace(33, 45, 10), np.linspace(66, 103, 10))] + [(sx * a_, b_, FZ + 0.4) for a_, b_ in zip(np.linspace(45, 11, 11), np.linspace(103, 85, 11))][1:], 0.55, 0.1)
    eye = [(sx * 4.2, 66.5), (sx * 8, 73.5), (sx * 17, 79), (sx * 24.5, 78), (sx * 23, 71.5), (sx * 16, 67.2), (sx * 9, 65.4)]; t.add(flat, F(plate(eye, 0, depth=0.6), -0.9), tint=INK)
    ball = mf.sphere(5.0, 18, 10); ball.P[:, 2] *= 0.55; t.add(flat, moved(ball, sx * 13.8, 71.8, FZ - 1.0), tint=BONE); t.add(glow, F(plate(oval(sx * 13.0, 71.2, 2.9, 2.9, 18), 0), -4.0), tint="#ff4a26" if not MID else "#d8ff6a"); t.add(flat, F(plate(oval(sx * 12.7, 71.0, 1.3, 1.9, 12), 0), -4.2), tint=INK); t.lamp((sx * 14, 70, FZ - 9), "#ff6a3a" if not MID else GREEN, level=0.9, at=8, reach=30)
    t.add(pics, F(plate([(sx * 25.6, 40), (sx * 33.6, 40), (sx * 33.2, 57), (sx * 26.6, 57)][::sx], 0, pic="dots", box=(min(sx * 25.6, sx * 33.6), 27, max(sx * 25.6, sx * 33.6), 60)), -0.5), tint=GREEN); t.add(peel, F(plate([(sx * 3, 78.5), (sx * 26, 84), (sx * 25, 80.5), (sx * 6, 74.6)][::sx], 0, depth=1.0), -1.9), tint="#2c4a10")
t.add(flat, F(plate([(-4, 65.2), (0, 69), (4, 65.2), (0, 61.8)], 0, depth=0.8), -1.0), tint=INK)
for k in range(9):                                                           # the teeth hang over the ring; two are missing
    x = -20 + 5 * k; y = float(np.interp(x, lip_up[:, 0], lip_up[:, 1])) + 0.5; h = (5.4, 7.6, 6.6, 8.6, 7.4, 8.6, 6.6, 7.6, 5.4)[k]
    if k != 5:
        t.add(peel, moved(mf.cone(2.35, h, 8), x, y, FZ - 0.4, rx=180), tint=BONE)
for k in range(6):
    x = -12.5 + 5 * k
    if k != 1:
        t.add(peel, moved(mf.cone(2.2, 4.6 if k % 2 else 3.4, 8), x, DECK + 0.2, FZ - 0.4), tint=BONE)
string([(x, y, FZ - 1.2) for x, y in big(MOUTH, 1.03, (0, 47))[1:-1]], 0.5, 0.05); string([(x, y, FZ + 0.2) for x, y in zip(np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, 13), [p[0] for p in HEAD]) * 1.03, np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, 13), [p[1] for p in HEAD]))], 0.5, 0.12)
for x, y, z, lv in ((0, 34, FZ - 26, 0.9), (-30, 32, FZ - 22, 1.0), (30, 32, FZ - 22, 1.0)):
    t.lamp((x, y, z), "#e8ffb0" if not MID else GREEN, level=lv, at=30, reach=80, aim=(x * 0.5, 66, FZ), half=75)
t.lamp((0, 44, FZ + 9), "#ff5a2a" if not MID else GREEN, level=1.3, at=9, reach=30)

# =============================================================================================== inside: the ride
A, B_ = S("mouth") - 3, S("skull"); HALL0, HALL1 = 548.0, 640.0
room = lambda s: tk.smoothstep(HALL0, HALL0 + 22, s)  # noqa: E731
inner = lambda s: tk.rect(28.6 + 17 * room(s), -12.2, 12.4 + 19 * room(s), 2.6)  # noqa: E731
t.add(peel, t.loft(A, HALL1, inner, inside=True), tint="#5a4488"); outer = lambda s: tk.rect(33 + 17 * room(s), -14.2, 15.5 + 19 * room(s), 3.0)  # noqa: E731
cuts = np.linspace(A - 0.2, B_ - 6, 33)
for k, (s0, s1) in enumerate(zip(cuts[:-1], cuts[1:])):
    t.add(peel, t.loft(s0, s1, outer), tint=("#7a5ab0", "#b8ab8c")[k % 2])
t.add(peel, t.put(plate([tuple(q) for q in tk.rect(34, -14.4, 15.8, 3.0)], 0, [[tuple(q) for q in tk.rect(28.4, -12.1, 12.3, 2.6)]], depth=0.6), A - 0.6), tint=RED)
for s0, s1, x, y in ((A + 2, 545, 16.4, 13.2), (A + 2, 545, -16.4, 13.2), (575, 640, 25, 32), (575, 640, -25, 32)):      # its eaves in bulbs
    string([t.off(s, x * 1.03, y) for s in np.arange(s0, s1, 6.5)], 0.5, 0.25)
for s, n in ((352, "clown"), (508, "cat"), (606, "squid")):                    # and three old faces on the wall the wheel looks at
    t.add(pics, t.put(picture(n, 23, 23), s, 18.4 + 8.5 * float(room(s)), -9.0 + 8 * float(room(s)), ry=-90), tint=1.0); e = t.off(s, 34 + 8 * float(room(s)), 6); t.lamp(e, WARM if not MID else GREEN, level=1.7, at=16, reach=46, aim=t.off(s, 18, 2), half=80)
t.wall(A + 2, 560, x0=-13.6, x1=13.6, y0=-11.0, y1=11.3); t.wall(560.5, 570, x0=-18, x1=18, y0=-11.0, y1=20); t.wall(570.5, 632, x0=-20.5, x1=20.5, y0=-11.0, y1=28)
for x in (-3.2, 3.2):
    t.add(iron, t.loft(A - 12, HALL1 + 34, sq(x, -11.7, 0.5, 0.6)), tint="#c0b8a8")
for s in np.arange(A - 10, HALL1 + 34, 7.0):
    t.add(deck, t.put(mf.box(9.5, 0.4, 1.3), s, 0, -12.15), refine=False)
for k, s in enumerate(np.arange(A + 6, HALL1 - 6, 9.0)):                      # studs of light along both skirtings: the line, and the speed
    for sx in (-1, 1):
        t.add(glow, t.put(mf.box(0.35, 0.5, 1.5), s, sx * (13.6 + 8.4 * float(room(s))), -9.8), tint=("#ff5a2a", GREEN)[k % 2] if not MID else GREEN, refine=False)
for k, s in enumerate((A + 20, 354, 420, 474, 536)):                          # painted portals
    t.add(peel, [t.put(mf.box(1.9, 24.4, 1.6), s, sx * 13.4, -12) for sx in (-1, 1)] + [t.put(mf.box(27.4, 2.0, 1.6), s, 0, 11.2)], tint=(RED, VIOLET, GREEN, RED, VIOLET)[k])
    string([t.off(s - 1.1, sx * 13.2, y) for sx in (-1, 1) for y in np.linspace(-9, 9, 9)] + [t.off(s - 1.1, x, 12.0) for x in np.linspace(-11, 11, 10)], 0.26, 0.2)


def scene(row, s0, s1, side, y0=-7.6, y1=7.6, lat=13.95, light=WARM, flip=False, level=1.7):
    """One painted scene along a wall, lit by its own footlights and nothing else."""
    pr = [(lat, y0), (lat, y1)] if side > 0 else [(-lat, y1), (-lat, y0)]; m = t.loft(s0, s1, pr, step=4.0, closed=False); H = y1 - y0; u = m.UV[:, 0] / (s1 - s0); v = m.UV[:, 1] / H; v = v if side > 0 else 1 - v; v0 = 1 - (row + 1) / 4 + 0.006; m.UV = np.stack([(u if (side < 0) != flip else 1 - u) * 0.99 + 0.005, v0 + v * 0.238], 1).astype(np.float32) * np.float32(art.PM); t.add(scenes, m, tint=1.25)
    bar(glow, s0, s1, side * (lat - 1.0), y0 - 0.5, 0.35, 0.35, light, 8); bar(peel, s0 - 0.6, s1 + 0.6, side * (lat - 0.4), y1 + 0.6, 1.4, 1.1, "#7a5f40", 8)
    for q in np.linspace(s0 + 8, s1 - 8, max(2, int((s1 - s0) / 18))):
        t.lamp(t.off(q, side * (lat - 7.5), y0 + 1.0), light, level=level, at=9, reach=22, aim=t.off(q, side * lat, (y0 + y1) / 2 + 1), half=88); t.lamp(t.off(q, side * (lat - 8.5), y1 - 1.0), light, level=level * 0.6, at=9, reach=22, aim=t.off(q, side * lat, 0), half=88)


scene(0, 284, 346, -1, light="#b48cff" if not MID else GREEN); scene(2, 338, 398, 1, light="#ff8a4a" if not MID else GREEN); scene(1, 392, 452, -1, light="#5fe8d0" if not MID else GREEN); scene(0, 462, 520, 1, light="#a8ff6a", flip=True); scene(2, 486, 540, -1, light="#ff5a8a" if not MID else GREEN, flip=True)
scene(3, 566, 634, 1, -8, 11, 22.4, "#ffb050" if not MID else GREEN, level=2.0); scene(3, 566, 634, -1, -8, 11, 22.4, "#ffb050" if not MID else GREEN, flip=True, level=2.0)

# the giant skull at the end of the ride: in through the teeth, out through the crack in the back
K = lambda m, lat=0.0, vert=0.0, ahead=0.0, **q: t.put(m, HALL1, lat, vert, ahead, **q)  # noqa: E731
hole = [(-10.8, -11.4), (-12.8, -7), (-13.2, 2), (-12.0, 8.6), (-8, 11.6), (8, 11.6), (12.0, 8.6), (13.2, 2), (12.8, -7), (10.8, -11.4)]
t.add(flat, K(plate(oval(0, 0, 22, 22, 24), 0, [oval(0, 0, 13.0, 13.0, 24)]), 0, 0, 0.4), tint="#8f8668"); t.add(flat, K(plate([(-23.5, -12), (23.5, -12), (23.5, 31.5), (-23.5, 31.5)], 0, [hole])), tint="#14101c")
SHELLS = []
for sc_, p_ in (((19.5, 10.0, 6.0), (0, 21.9, 0.5)), ((6.2, 5.2, 4.2), (-15.5, 8.0, -1)), ((6.2, 5.2, 4.2), (15.5, 8.0, -1)), ((4.6, 9.5, 3.2), (-17.0, -2.5, 0)), ((4.6, 9.5, 3.2), (17.0, -2.5, 0))):
    b = mf.sphere(1.0, 26, 14); D_ = b.P / np.linalg.norm(b.P, axis=1, keepdims=True); face = b.P[b.I].mean(1)[:, 2] < 0.05 / sc_[2]; b.UV = np.float32(np.stack([np.arctan2(D_[:, 0], -D_[:, 2]) / (2 * math.pi) * 2 + 0.13 * p_[0], 1 - np.arccos(np.clip(D_[:, 1], -1, 1)) / math.pi], 1) * 100); hull = b.copy().scale(*[q + 0.45 for q in sc_]); hull.I = hull.I[:, ::-1]; hull.N = -hull.N; b = b.scale(*sc_); t.add(skull_paint, K(b.select(face), *p_), tint="#ffffff")
    if not os.environ.get("NOHULL"):                                         # the ink line round each bone: a bigger black one turned inside out (the preview shows it pink: NOHULL=1 leaves it out)
        n_ = len(t.items); t.add(flat, K(hull.select(face), *p_), tint=INK, bake=False, refine=False); SHELLS.extend(t.items[n_:])
for sx in (-1, 1):
    t.add(flat, K(plate(oval(sx * 8.4, 20.6, 4.9, 4.4, 20, sx * 14), 0), 0, 0, -6.4), tint=INK); t.add(glow, K(plate(oval(sx * 7.8, 20.0, 1.9, 1.9, 14), 0), 0, 0, -6.7), tint=GREEN); t.lamp(t.off(HALL1, sx * 8, 18, -12), GREEN, level=0.8, at=8, reach=26)
t.add(flat, K(plate([(-2.2, 13.4), (0, 16.6), (2.2, 13.4)], 0), 0, 0, -6.0), tint=INK)
for k in range(8):
    x = -9.6 + 2.75 * k; t.add(flat, K(mf.box(2.45, 3.0 if k != 5 else 1.5, 1.8, 0.35), x, 11.7 - (1.8 if k != 5 else 0.3) - 1.0 * abs(x) / 10, -1.6), tint="#f2e8cc"); t.add(flat, K(mf.box(2.3, 1.7 if k != 2 else 0.6, 1.8, 0.35), x * 0.97, -11.6, -1.6), tint="#e0d4b4")
barrel = t.loft(HALL1 - 1, B_ + 2, tk.circle(13.3, 24), inside=True, step=4); barrel.UV = np.float32(np.stack([barrel.UV[:, 1] / barrel.UV[:, 1].max() * 100, barrel.UV[:, 0] / 42.0 * 100], 1)); t.add(vortex, barrel, tint="#ffffff"); t.wall(632.5, B_ + 1, r=11.8)
for k, s in enumerate(np.arange(HALL1 + 6, B_ - 2, 8.0)):
    t.add(flat, t.put(mf.torus(13.1, 0.55, 24, 5).rotate(90, 0, 0), s), tint=(INK, GOLD)[k % 2])
t.lamp(t.off(HALL1 + 10, 0, 6), GREEN, level=1.0, at=12, reach=28); t.lamp(t.off(HALL1 + 27, 0, 6), "#7fe0c8", level=0.7, at=12, reach=26)
c0 = t.off(B_ - 17, 0, 5.5); dome = mf.sphere(24.0, 34, 22); dome.P = (dome.P * np.float32([1, 0.92, 1.02]) + np.float32(c0)); cen = dome.P[dome.I].mean(1) - t.at(B_); fr = t.frame(B_); q = cen @ fr; rad = np.hypot(q[:, 0], q[:, 1]); jag = 13.6 + 2.8 * np.abs(np.sin(np.arctan2(q[:, 1], q[:, 0]) * 4.5 + 0.6)); keep = ~((q[:, 2] > -22) & (rad < jag)) & (q[:, 2] > -40) & ~((q[:, 2] < -30) & (rad < 24))
t.add(flat, dome.select(keep), tint=BONE); t.lamp(t.off(B_ + 14, -20, -6), WARM if not MID else GREEN, level=0.8, at=16, reach=44); t.lamp(t.off(B_ + 6, 24, 20), "#9fe8d8", level=0.7, at=14, reach=40)
t.moment(S("mouth"), "hz_animatronic", "INTO THE MOUTH"); t.moment(S("skull") - 2, "hz_gust", "OUT OF THE SKULL")

# =============================================================================================== the roller coaster (a closed loop with two holes in it)
IN = lambda s, lat, vert: tuple(t.off(s, lat, vert))  # noqa: E731
SA, SB = 787.0, 1086.0                                                       # where the trains jump across the line
CA, CB = t.at(SA), t.at(SB); hb = tk.unit(t.right(SB) * -1.0 + t.fwd(SB) * 0.18)
way = [(-100, 38, CA[2] - 4), (-46, CA[1] + 1.5, CA[2]), tuple(CA + [0, 0.5, 0]), tuple(CA + [34, 2.0, 2])] + [IN(882, 25, 9)] + [IN(s, 17.5, v) for s, v in ((925, 5), (965, -2), (1005, 1), (1035, 4))] + [tuple(CB - hb * 30 + [0, 1.5, 0]), tuple(CB), tuple(CB + hb * 34 + [0, -2, 0])]
way += [(326, CB[1] - 10, 752), (322, 38, 812), (262, 26, 858), (150, 22, 872), (30, 30, 868), (-62, 58, 842), (-92, 96, 770), (-82, 112, 690), (-76, 74, 610), (-78, 36, 540), (-84, 60, 470), (-96, 92, 408), (-128, 98, 366), (-164, 84, 400), (-172, 46, 470), (-164, 34, 550), (-154, 66, 628), (-150, 78, 684), (-132, 58, 716)]
RAIL, RT, RL, _ = tk.resample(np.array(way, float)); RAIL = np.asarray(RAIL)
gap = lambda p: min(np.linalg.norm(p - CA), np.linalg.norm(p - CB)) < 16.5  # noqa: E731
T_, U_, R_ = frames(RAIL, True); low_ = RAIL - U_ * 2.1; hasrail = np.array([not gap(p) for p in RAIL])
for i, j in tk._runs(hasrail):
    q = low_[i:j + 1:6]; q = np.concatenate([q, low_[j:j + 1]]) if len(q) and np.linalg.norm(q[-1] - low_[j]) > 1.5 else q
    if len(q) > 2:
        t.add(peel, [along(q, sq(-1.25, 0, 0.36)), along(q, sq(1.25, 0, 0.36))], tint=BONE, refine=False); t.add(peel, along(q, sq(0, -1.1, 0.8, 0.9)), tint=RED, refine=False); t.add(glow, along(q, sq(0, -0.42, 0.34, 0.24)), tint="#ff3c3c" if not MID else GREEN, refine=False)
for i in range(0, len(RAIL), 5):
    if hasrail[i]:
        t.add(peel, prims.beam(low_[i] - R_[i] * 1.6 - U_[i] * 0.3, low_[i] + R_[i] * 1.6 - U_[i] * 0.3, 0.45, 0.3), tint="#8f8672", refine=False)
    if hasrail[i]:
        string([low_[i] + R_[i] * 1.9, low_[i] - R_[i] * 1.9], 0.42, 0.30)
    if hasrail[i] and i % 45 == 0:
        t.lamp(low_[i] - U_[i] * 5, BULB if i % 90 else "#ff7a5a", level=1.1, at=9, reach=34)
for i in range(0, len(RAIL), 22):                                             # trestles down to the sea (or to the deck)
    p = low_[i] - U_[i] * 1.5; base = DECK if -46 < p[0] < 150 and 246 < p[2] < 640 else -1.0
    if not hasrail[i] or p[1] - base < 4:
        continue
    out = R_[i] * np.array([1, 0, 1]); out = tk.unit(out); sp = 2.0 + 0.16 * (p[1] - base); feet = [np.array([p[0], base, p[2]]) + out * sg * sp for sg in (-1, 1)]
    if all(min(np.min(np.linalg.norm(t.P - (p + (f_ - p) * k), axis=1)) for k in np.linspace(0, 1, 7)) > 12.5 for f_ in feet):
        t.add(peel, [mf.beam(p + out * sg * 1.0, f_, 0.75) for sg, f_ in zip((-1, 1), feet)], tint="#a8a08a", refine=False); n = int((p[1] - base) // 14)
        for k in range(1, n + 1):
            a_, b_ = (p + out * sg + (f_ - p - out * sg) * k / (n + 1) for sg, f_ in zip((-1, 1), feet)); t.add(peel, mf.beam(a_, b_, 0.45), tint=RUST, refine=False)
for c, h_ in ((CA, np.array([1.0, 0, 0])), (CB, hb)):                          # where the track is broken: bent ends with a warning light
    for sg in (-1, 1):
        e = c + h_ * sg * 17.5 - [0, 2.0, 0]; r = np.cross([0, 1, 0], h_)
        for q in (-1.25, 1.25):
            t.add(peel, prims.tube([e + r * q, e + r * q - h_ * sg * 2.6 + [0, -0.4, 0], e + r * q * 1.3 - h_ * sg * 4.6 + [0, -2.2 + q * 0.7, 0]], 0.26, 5), tint=RUST)
        t.add(glow, octa([e + [0, 1.6, 0]], 0.9), tint="#ff2a1a"); t.lamp(e + [0, 2.4, 0], "#ff3a20", level=0.9, at=5, reach=22)


def car(first):
    """A coffin on wheels; the first one has a skull with a headlamp."""
    body = mf.extrude_xy([(-1.35, -1.3), (1.35, -1.3), (1.6, 0.2), (1.35, 0.9), (-1.35, 0.9), (-1.6, 0.2)], 4.6); rows = [(peel, body, RED), (flat, mf.concat([moved(mf.box(2.0, 0.5, 3.9), 0, 0.85, 0)]), INK)]
    for z in (1.0, -1.1):
        a_, b_ = spook(2.6, 8); rows += [(flat, moved(a_, 0, 1.7, z, ry=180), BONE), (flat, moved(b_, 0, 1.7, z, ry=180), INK)]
    if first:
        a_, b_ = skull_head(1.7); rows += [(flat, moved(a_, 0, 0.3, 2.9, ry=180), BONE), (flat, moved(b_, 0, 0.3, 2.9, ry=180), INK), (glow, mf.concat([moved(octa([(x, 0.45, 4.6)], 0.5)) for x in (-0.68, 0.68)]), "#fff0b0")]
    return inked(rows, 0.07)


TRAINS, CARS, GAPB = 4, 4, 6.4; d1 = RL / (TRAINS * 24.0)
i0 = float(np.argmin(np.linalg.norm(RAIL - CA, axis=1))); ph = -i0 / d1                    # a train jumps the first hole every 24 beats
path = RAIL[::4]; plen = np.sum(np.linalg.norm(np.roll(path, -1, 0) - path, axis=1)); d1 = plen / (TRAINS * 24.0); CAP = [tk.capsule((0, 0.4, -1.5), (0, 0.4, 2.0), 1.8)]
runs = lambda sh, vis: [t.part(car(c == 0) if vis else (), "path", path=path, world=True, d1=d1, phase=(i0 / d1) + (4.0 if MID else 3.0) - 24.0 * k - k % 2 - c * GAPB / d1, shapes=sh) for k in range(TRAINS) for c in range(CARS)]  # noqa: E731
for p in runs((), True):
    t.mover(p)
t.hazard("COASTER", SA, runs(CAP, False), sound="hz_coaster", reach=6, cue="hz_coaster", cue_beat=17.0 if MID else 18.0)
t.hazard("COASTER", SB, runs(CAP, False), sound="hz_coaster", reach=9)

# =============================================================================================== the hall of mirrors: the brave way straight on
HA, HB = t.at(S("hall")), t.at(S("hall_end")); hd = tk.unit(HB - HA); hr = tk.unit(np.cross([0, 1, 0], hd)); hu = np.cross(hd, hr); HF = np.stack([hr, hu, hd], 1); span = np.linalg.norm(HB - HA)
H = lambda m, lat, vert, d: m.copy().transform(np.block([[HF, (HA + hd * d + hr * lat + hu * vert)[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]))  # noqa: E731
D0, D1 = span / 2 - 38, span / 2 + 38; Lh = D1 - D0
t.add(glass, [H(mf.box(0.4, 15.0, Lh), sx * 8.2, -7.5, (D0 + D1) / 2) for sx in (-1, 1)], tint=1.25); t.add(peel, [H(mf.box(18.6, 0.8, Lh + 2), 0, 7.4, (D0 + D1) / 2), H(mf.box(18.6, 0.8, Lh + 2), 0, -8.3, (D0 + D1) / 2)], tint=VIOLET); t.add(peel, [H(mf.box(0.5, 16.4, Lh + 1), sx * 9.0, -8.2, (D0 + D1) / 2) for sx in (-1, 1)], tint=RED)
fins = []
for k, d in enumerate(np.arange(D0 + 12, D1 - 6, 17.5)):                       # mirrored wings from alternate sides leave 7 metres
    sx = -1 if k % 2 else 1; x0, x1 = sorted((sx * 8.0, sx * -1.0)); w = x1 - x0; t.add(glass, H(mf.box(w, 14.6, 0.5), (x0 + x1) / 2, -7.3, d), tint=1.35); t.add(glow, H(mf.box(0.28, 14.6, 0.8), sx * -1.0, -7.3, d), tint=GREEN); t.add(glow, [H(mf.box(w, 0.2, 0.7), (x0 + x1) / 2, y, d) for y in (-7.2, 7.0)], tint="#ff4aa0" if not MID else GREEN); fins.append(tk.box(((x0 + x1) / 2, 0, d - (D0 + D1) / 2), (w / 2, 7.4, 0.4)))
    t.lamp(HA + hd * (d - 5) + hu * 3, ("#ffd9a0", "#c8a0ff", "#a0f0ff")[k % 3] if not MID else GREEN, level=1.3, at=6, reach=20)
for d in np.arange(D0 + 2, D1, 5.0):
    string([HA + hd * d + hr * x + hu * 7.1 for x in (-7.6, 7.6)] + [HA + hd * d + hr * x - hu * 7.2 for x in (-7.6, 7.6)], 0.26, 0.05)
fins += [tk.box((sx * 8.7, 0, 0), (0.7, 8.2, Lh / 2)) for sx in (-1, 1)] + [tk.box((0, sy * 8.0, 0), (9.0, 0.6, Lh / 2)) for sy in (-1, 1)]; yaw = math.degrees(math.atan2(hd[0], hd[2])); pit = math.degrees(-math.asin(hd[1]))
t.hazard("MIRRORS", (S("hall") + S("hall_end")) / 2, t.part((), "hold", pivot=HA + hd * (D0 + D1) / 2, rot=(pit, yaw, 0), world=True, shapes=fins), solid=True, reach=6)
for d, sg in ((D0 - 1.2, 1), (D1 + 1.2, -1)):                                 # the fun-house front: a grinning mouth of bulbs
    fr_ = [(-15, -9.5), (15, -9.5), (15, 8), (11, 15), (0, 19), (-11, 15), (-15, 8)]; ho = [(-7.9, -7.4), (7.9, -7.4), (7.9, 6.9), (-7.9, 6.9)]; f_ = plate(fr_, 0, [ho], depth=0.8); f_ = mf.concat([f_, plate(fr_, 0.86, [ho], front=1)]); f_ = f_ if sg > 0 else moved(f_, ry=180); t.add(peel, H(f_, 0, 0, d), tint=VIOLET)
    for ex in (-1, 1):
        t.add(pics, H(moved(picture("pod0" if ex < 0 else "pod2", 6.4, 6.4), 0, 0, 0, ry=0 if sg > 0 else 180), ex * 5.2, 8.0, d - 0.25 * sg), tint=1.3)
    string([HA + hd * (d - 0.4 * sg) + hr * x + hu * y for x, y in zip(np.interp(np.linspace(0, 1, 30), np.linspace(0, 1, 6), [p[0] for p in fr_[1:]]), np.interp(np.linspace(0, 1, 30), np.linspace(0, 1, 6), [p[1] for p in fr_[1:]]))], 0.4, 0.05); t.lamp(HA + hd * (d - 9 * sg) + hu * 8, "#e0b0ff" if not MID else GREEN, level=1.2, at=10, reach=34)
c = HA + hd * span / 2; t.add(peel, moved(mf.cone(13, 16, 12), c[0], c[1] + 8.0, c[2]), tint=RED); t.add(glow, octa([c + [0, 25, 0]], 1.2), tint=BULB)
for x in (-8, 8):
    for z in (-34, -11, 11, 34):
        a_ = c + hr * x + hd * z; b_ = np.array([a_[0] + x * 0.9, -1.0, a_[2]]); t.add(peel, mf.beam(a_ - [0, 8, 0], b_, 1.1), tint="#a8a08a", refine=False)
    for k in range(3):
        y0, y1 = 4 + 18 * k, 20 + 18 * k; t.add(peel, [mf.beam((c[0] + x * 1.3, y0 if q else y1, c[2] - 34 + 23 * q), (c[0] + x * 1.3, y1 if q else y0, c[2] - 11 + 23 * q), 0.5) for q in range(3)], tint=RUST, refine=False)
for k, s in enumerate(np.linspace(S("hall") + 26, S("hall_end") - 26, 9)):       # arrows round the easy way, on buoys of light
    for q in (0, 3.0):
        t.add(glow, t.put(mf.concat([mf.beam((0, 3.0, 0), (2.8, 0, 0), 0.75), mf.beam((0, -3.0, 0), (2.8, 0, 0), 0.75)]), s, -17.5 + q, 0), tint=RED if not MID else GREEN, refine=False)
    t.add(deck, t.put(mf.box(9.8, 8.8, 0.4), s, -15.7, -4.4, 0.75), tint="#2c3040", refine=False); t.add(iron, [t.put(mf.box(9.8, 0.5, 0.6), s, -15.7, y, 0.7) for y in (-4.7, 4.3)] + [t.put(mf.beam((x, 4.5, 0.8), (x * 0.6 - 6.3, 12.0, 0.8), 0.14), s) for x in (-19.5, -11.9)], refine=False)
    for x, c_ in ((-18.0, RED), (-13.4, (GOLD, TEAL, VIOLET)[k % 3])):
        t.add(peel, t.put(mf.sphere(1, 12, 8).scale(2.5, 3.0, 2.5), s, x, 14.4 + (k + int(x)) % 2, 0.8), tint=c_, refine=False)

# =============================================================================================== the flying chairs
SC = S("chairs") + 74; hub = t.off(SC, 25.2, 0); yc = t.at(SC)[1]; t.add(peel, mf.lathe([(4.2, -1), (3.0, 20), (2.2, yc - 6), (2.6, yc + 5.0)], 10).move(hub[0], 0, hub[2]), tint="#9c9480")
t.add(peel, [mf.beam((hub[0] + 14 * c_, -1, hub[2] + 14 * s_), (hub[0] + 1.5 * c_, 44, hub[2] + 1.5 * s_), 0.9) for c_, s_ in ((1, 0), (-1, 0), (0, 1), (0, -1))], tint=RUST, refine=False); t.lamp(hub + [0, 2, 0], "#ffb070" if not MID else GREEN, level=1.1, at=12, reach=44)
canopy, chairs, holes_, rods, tips = [], [], [], [], []
for k in range(12):
    q0, q1 = math.radians(30 * k), math.radians(30 * k + 30); m = mf.Mesh([(0, 13.5, 0), (13 * math.cos(q0), 7.5, 13 * math.sin(q0)), (13 * math.cos(q1), 7.5, 13 * math.sin(q1)), (13 * math.cos(q0), 5.6, 13 * math.sin(q0)), (13 * math.cos(q1), 5.6, 13 * math.sin(q1))], [(0, 1, 2), (1, 3, 4), (1, 4, 2)]); c_ = tk.unit(m.P[m.I].mean(1)); m = m.flat() or m; g_ = m.P[m.I]; n = np.cross(g_[:, 1] - g_[:, 0], g_[:, 2] - g_[:, 0]); bad = (n * (g_.mean(1) - [0, 4, 0])).sum(1) < 0; m.I[bad] = m.I[bad][:, ::-1]; m.recompute_normals(); canopy.append(tk.tinted(m, RED if k % 2 else BONE)); tips.append((13 * math.cos(q0), 5.4, 13 * math.sin(q0)))
NCH, RCH = 9, 24.5
for k in range(NCH):
    q = math.radians(360 / NCH * k); o = np.array([math.cos(q), 0, math.sin(q)]); seat = o * RCH + [0, -1.4, 0]; a_, b_ = spook(4.2, 9); ry = 90 - math.degrees(q) + 180; chairs.append(moved(a_, *(seat + [0, 1.4, 0]), ry=ry)); holes_.append(moved(b_, *(seat + [0, 1.4, 0]), ry=ry)); rods += [mf.beam(o * 12.5 + [0, 6, 0] + np.cross(o, [0, 1, 0]) * e, seat + [0, 0.5, 0] + np.cross(o, [0, 1, 0]) * e, 0.14) for e in (-1.2, 1.2)]; rods.append(moved(mf.box(3.0, 0.4, 2.4), *(seat - [0, 1.2, 0]), ry=ry))
t.hazard("FLYING CHAIRS", SC, t.part(inked([(flat, both(mf.concat(canopy)), None), (flat, mf.concat(chairs), BONE), (flat, mf.concat(holes_), INK), (flat, mf.concat(rods), RUST), (glow, octa(tips, 0.6), BULB)], 0.11), "spin", pivot=hub, world=True, axis=(0, 1, 0), a1=11.25 if MID else -9.0, shapes=[tk.capsule((RCH * math.cos(2 * math.pi * k / NCH), -2.6, RCH * math.sin(2 * math.pi * k / NCH)), (RCH * math.cos(2 * math.pi * k / NCH), 1.6, RCH * math.sin(2 * math.pi * k / NCH)), 1.5) for k in range(NCH)]), sound="hz_wheel", reach=31)      # the ring of chairs lies close to the bend for 60 metres

# =============================================================================================== the wheel
WR = 64.0; WC = np.array([100.0, 98.0, t.at(W1)[2]]); NS = 10
spokes, hoops, lights, pods = [], [], [], []
for k in range(NS):
    q = 2 * math.pi * (k + 0.5) / NS; o = np.array([math.cos(q), math.sin(q), 0]); spokes += [mf.beam(o * 6 + [0, 0, sg * 6.5], o * WR + [0, 0, sg * 1.6], 0.8, 0.8, up=(0, 0, 1)) for sg in (-1, 1)] + [mf.beam(o * r + [0, 0, -6.5 + 4.9 * (r - 6) / 58], o * r + [0, 0, 6.5 - 4.9 * (r - 6) / 58], 0.5) for r in (22, 40)]; lights += [o * r + [0, 0, sg * (7.2 - 4.9 * (r - 6) / 58)] for r in np.arange(14, 63, 4.0) for sg in (-1, 1)]
for sg in (-1, 1):
    hoops += [moved(tk.ring_pipe(WR, 0.75, 60, 5), z=sg * 2.4), moved(tk.ring_pipe(26, 0.45, 30, 4), z=sg * 4.9)]
for k in range(NS * 2):
    q = 2 * math.pi * k / (NS * 2); o = np.array([math.cos(q), math.sin(q), 0]); hoops.append(mf.beam(o * WR + [0, 0, -2.4], o * WR + [0, 0, 2.4], 0.5)); p = mf.sphere(4.7, 14, 9); b = art.cell("pod%d" % (k % 4)); f_ = (p.P[:, 2] < 0)[:, None]; p.UV = np.float32(np.stack([b[0] + (0.5 + np.where(p.P[:, 2] < 0.01, 1, -1) * p.P[:, 0] / 10.6) * (b[2] - b[0]), b[1] + (0.5 + p.P[:, 1] / 10.6) * (b[3] - b[1])], 1)); pods.append(p.rotate(0, 0, math.degrees(q) - 90 + 180).move(*(o * WR)))
hubm = [moved(mf.cylinder(6.2, 16, 18), 0, 0, -8, rx=90), moved(mf.cylinder(8.4, 2, 18), 0, 0, 6, rx=90), moved(mf.cylinder(8.4, 2, 18), 0, 0, -8, rx=90)]; hface = [plate(oval(0, 0, 8.0, 8.0, 24), -8.15, pic="clown"), moved(plate(oval(0, 0, 8.0, 8.0, 24), -8.15, pic="cat"), ry=180)]
A1 = -3.0
t.mover(t.part([(iron, mf.concat(spokes + hoops), "#c9b9a0"), (peel, mf.concat(hubm), RED), (pics, mf.concat(pods + hface), 1.5), (glow, mf.concat([octa(lights, 0.62), moved(tk.ring_pipe(WR - 1.4, 0.42, 60, 4), z=-3.0), moved(tk.ring_pipe(WR - 1.4, 0.42, 60, 4), z=3.0)]), BULB if not MID else GOLD)], "turn" if MID else "spin", pivot=WC, world=True, a1=A1))
sh = [tk.capsule((8 * math.cos(q), 8 * math.sin(q), 0), (WR * math.cos(q), WR * math.sin(q), 0), 1.5) for q in (2 * math.pi * (k + 0.5) / NS for k in range(NS))] + [tk.capsule((WR * math.cos(q), WR * math.sin(q), -0.2), (WR * math.cos(q), WR * math.sin(q), 0.2), 4.7) for q in (2 * math.pi * k / (NS * 2) for k in range(NS * 2))]
for s in (W1, W2):
    t.hazard("THE WHEEL", s, t.part((), "turn" if MID else "spin", pivot=WC, world=True, a1=A1, shapes=sh), sound="hz_wheel", reach=5)
for sz in (-1, 1):
    for sx in (-1, 1):
        t.add(peel, mf.beam(WC + [sx * 2, 0, sz * 10], (WC[0] + sx * 34, DECK, WC[2] + sz * 24), 2.4), tint="#a8a08a")
    t.add(peel, mf.beam((WC[0] - 18, 62, WC[2] + sz * 17.2), (WC[0] + 18, 62, WC[2] + sz * 17.2), 1.2), tint=RUST); t.lamp(WC + [0, 0, sz * 26], WARM if not MID else GOLD, level=1.7, at=26, reach=100); t.lamp((WC[0], DECK + 6, WC[2] + sz * 34), "#ff9a6a" if not MID else GREEN, level=1.0, at=20, reach=70)
t.moment(W1 - 4, "hz_wheel", "THROUGH THE WHEEL"); t.moment(S("dive") + 6, "hz_gust", "THE DROP")

# the rest of the fairground, seen from above: tents, a carousel, booths, strings of bulbs
for k, (x, z, r, h) in enumerate(((-22, 300, 15, 16), (150, 285, 17, 18), (-24, 372, 13, 13), (150, 420, 18, 17), (-20, 455, 15, 17), (-26, 540, 13, 14), (118, 545, 18, 18), (86, 604, 14, 14), (160, 480, 11, 12))):
    if not clear_of_line((x, DECK + h, z), r + 14):
        continue
    a_ = np.arange(17) * 2 * math.pi / 16
    for j in range(16):
        c_, s_, c2, s2 = math.cos(a_[j]), math.sin(a_[j]), math.cos(a_[j + 1]), math.sin(a_[j + 1]); pr = ((r, 0), (r * 1.02, h * 0.42), (r * 0.42, h * 0.72), (0.2, h * 1.12))
        for (r0, y0), (r1, y1) in zip(pr[:-1], pr[1:]):
            t.add(flat, prims.quad((x + r0 * c2, DECK + y0, z + r0 * s2), (x + r0 * c_, DECK + y0, z + r0 * s_), (x + r1 * c_, DECK + y1, z + r1 * s_), (x + r1 * c2, DECK + y1, z + r1 * s2)), tint=((RED, BONE), (TEAL, BONE), (VIOLET, BONE))[k % 3][j % 2], refine=False)
    string([(x + r * 1.05 * math.cos(q), DECK + h * 0.42, z + r * 1.05 * math.sin(q)) for q in np.linspace(0, 6.283, 22)[:-1]], 0.42, 0.25); t.lamp((x + (r + 7) * (1 if x < 50 else -1), DECK + 9, z - 6), WARM if not MID else GREEN, level=1.0, at=11, reach=42)

# =============================================================================================== under the pier
t.wall(2322, 2371, x0=-10.8, x1=10.8, y0=-10.6, y1=8.6); t.wall(2371.5, S("tower") + 2, x0=-11.2, x1=11.2, y0=-10.6, y1=11.0); t.wall(S("tower") + 2.5, S("tower") + 58, x0=-13, x1=13, y0=-10.6, y1=9.5)
for z in np.arange(-320, 60, 40.0):
    x = 20 if int(z // 40) % 2 else -20; t.lamp((x, 20, z), WARM if (z // 40) % 3 else "#6fd8c8", level=3.4, at=9, reach=55); t.add(iron, moved(mf.box(1.1, 1.5, 1.1, 0.2), x, 19.4, z), refine=False); t.add(glow, moved(octa([(0, 0, 0)], 0.6, 1.3), x, 18.8, z), tint=BULB); t.add(iron, mf.beam((x, 21, z), (x, 24, z), 0.12), refine=False); t.lamp((-x * 0.45, 5.5, z + 20), "#58d8c4" if not MID else GREEN, level=1.5, at=9, reach=34); shine(x, z, "#c98a45" if not MID else "#3f7a20", 12, 1.9)
for k in range(26):                                                          # weed, rope and a few long legs of light
    z = rng.uniform(-320, 90); x = rng.choice([-1, 1]) * rng.uniform(12.6, 25); h = rng.uniform(3, 9)
    if clear_of_line((x, 20, z), 14):
        t.add(crust, mf.concat([mf.beam((x + q, 24.2, z), (x + q * 1.4 + rng.uniform(-.4, .4), 24.2 - h * rng.uniform(.6, 1), z), 0.22) for q in (-0.5, 0, 0.6)]), tint="#6f8a6a", refine=False, soft=True)
JELLY = [(0.08, 0.47), (0.12, 0.24), (0.32, 0.05), (0.68, 0.05), (0.88, 0.24), (0.92, 0.47), (0.86, 0.88), (0.60, 0.99), (0.40, 0.99), (0.14, 0.88)]
for k, z in enumerate(np.arange(50, -340, -30.0)):                             # light thrown up from the water, so the painted boards overhead can be seen
    t.lamp(((-5, 5)[k % 2], 3.0, z), ("#58d8c4", "#b48cff", "#ff9a6a")[k % 3] if not MID else GREEN, level=0.75, at=21, reach=52, aim=((-3, 3)[k % 2], DECK, z - 4), half=82)
for k, z in enumerate(np.arange(-622, -396, 28.0)):                          # the far end of the pier has lamps on its rail
    for sx in (-1, 1):
        t.add(iron, mf.box(0.5, 6.5, 0.5).move(sx * 27.2, DECK, z), refine=False); t.add(glow, octa([(sx * 27.2, DECK + 7.2, z)], 0.8), tint=BULB, refine=False); t.lamp((sx * 24.5, DECK + 8.5, z), BULB, level=1.25, at=12, reach=44)
for k, z in enumerate(np.arange(33, -330, -33.0)):                            # what drifts between the legs: jellyfish that have died and do not mind
    x = (20.6, -20.6)[k % 2]; w = (8.6, 7.0, 9.4)[k % 3]; y = 12.5 + (k * 7 % 5) - 2; t.add(pics, moved(facing(plate([((a_ - 0.5) * w, (0.5 - b_) * w) for a_, b_ in JELLY], 0, pic="jelly", box=(-w / 2, -w / 2, w / 2, w / 2), front=1), (0, 0, 1)), x, y, z, ry=-12 * np.sign(x)), tint=1.0, refine=False); t.lamp((x * 0.92, y + 1, z + 5.5), ("#8ff0e0", "#c8a8ff", "#ffb0c0")[k % 3] if not MID else GREEN, level=1.5, at=6, reach=30)
for z in (-250, -130, -30):
    t.add(haze, tk.beam((rng.choice([-9, 9]), 24.2, z), (rng.choice([-13, 13]), 0.5, z - 6), 0.8, 3.6, 8, 0.16), tint="#9fe0c8")

# =============================================================================================== the helter-skelter
tx, tz = TOWER; body = mf.lathe([(25, -2), (22.5, 8), (17, 40), (13.5, 66), (13.5, 68)], 20); body = body.move(tx, 0, tz); ang = np.arctan2(body.P[:, 2] - tz, body.P[:, 0] - tx); band = ((np.floor((body.P[body.I].mean(1)[:, 1]) / 9)) % 2).astype(int)
ring_y = np.arange(-2, 68.1, 7.0); prof = lambda y: np.interp(y, [-2, 8, 40, 66, 68], [25, 22.5, 17, 13.5, 13.5])  # noqa: E731
for k, (y0, y1) in enumerate(zip(ring_y[:-1], ring_y[1:])):
    t.add(peel, mf.lathe([(prof(y0), y0), (prof(y1), y1)], 20).move(tx, 0, tz), tint=(BONE, RED)[k % 2])
q = np.linspace(0, 2 * math.pi * 3.6, 88); yy = 3 + 60 * q / q[-1]; rr = np.array([prof(y) for y in yy]) + 2.9; ch = np.stack([tx + rr * np.cos(-q + 1.0), yy, tz + rr * np.sin(-q + 1.0)], 1)       # the chute, with bulbs on its lip
t.add(peel, along(ch, [(-2.9, 0), (2.9, 0), (2.9, 1.7), (2.5, 1.7), (2.5, 0.4), (-2.9, 0.4)][::1]), tint=TEAL); T2, U2, R2 = frames(ch); outw = tk.unit((ch - [tx, 0, tz]) * [1, 0, 1]); string((ch + outw * 2.9 + [0, 2.0, 0])[::1], 0.36, 0.15)
t.add(peel, mf.lathe([(16.5, 68), (16.5, 70), (15.0, 70.2), (11, 78), (4, 86), (0.3, 97)], 16).move(tx, 0, tz), tint=RED); string([(tx + 16.9 * math.cos(a_), 69, tz + 16.9 * math.sin(a_)) for a_ in np.linspace(0, 6.283, 25)[:-1]], 0.5, 0.1); t.add(glow, octa([(tx, 98, tz)], 1.4), tint=BULB); t.add(glow, [moved(plate(oval(0, 0, 1.5, 2.2, 12), 0), tx + 13.3 * math.sin(a_), 62, tz - 13.3 * math.cos(a_), ry=-math.degrees(a_)) for a_ in np.arange(8) * math.pi / 4], tint="#ffb050" if not MID else GREEN)
for a_ in np.arange(6) * math.pi / 3:
    t.lamp((tx + 37 * math.cos(a_), 14 + 9 * (int(a_ * 2) % 3), tz + 37 * math.sin(a_)), WARM if not MID else GREEN, level=0.62, at=15, reach=48)
for k in range(26):
    a_ = k * 2.4; r = 25 + rng.uniform(0, 12); m = mf.icosphere(rng.uniform(2.5, 5.5), 1); m.P *= np.float32([1.2, 0.7, 1]); p = np.array([tx + r * math.cos(a_), 0, tz + r * math.sin(a_)])
    if clear_of_line(p + [0, 4, 0], 14.5):
        t.add(crust, m.move(*p), refine=False)
for k in range(5):                                                           # ghosts on mats go down the chute for ever
    a_, b_ = spook(4.4, 9); lift = [0, 2.2, 0]; back = ch[::-1][::2] + lift; loop = np.concatenate([back, [back[-1] + [0, -9, 0], [tx, -9, tz], [tx, 60, tz]]]); lw = np.sum(np.linalg.norm(np.roll(loop, -1, 0) - loop, axis=1)); t.mover(t.part(inked([(flat, moved(a_, ry=180), BONE), (flat, moved(b_, ry=180), INK), (peel, mf.box(2.6, 0.3, 3.6).move(0, -2.3, 0), (RED, VIOLET, GREEN, TEAL, GOLD)[k])], 0.12), "path", path=loop, world=True, d1=lw / 60, phase=12 * k))

# =============================================================================================== out at sea: the serpent ride, the hook-a-ducks that got away, two last billboards
q = np.linspace(0, 1, 74); ph_ = np.radians(38 + 134 * q); hump = -9 + 42 * np.sin(q * math.pi * 4.4) ** 2 * (0.55 + 0.45 * q); rad_ = 208 + 14 * np.sin(q * 9); body = np.stack([135 - rad_ * np.cos(ph_), hump, 678 + rad_ * np.sin(ph_)], 1); neck = body[-1] + np.array([[-3, 16, -7], [-8, 31, -10], [-15, 43, -10], [-25, 50, -8]]); BP = prims.catmull_rom(np.concatenate([body, neck]), 2); n_ = len(BP); wd = np.interp(np.arange(n_), [0, n_ * 0.3, n_ - 10, n_ - 1], [2.5, 8.2, 8.2, 6.4])
for j in range(0, n_ - 1, 4):                                                 # a painted segment every few metres, like the cars of a children's ride
    k = slice(j, min(j + 5, n_))
    if BP[k][:, 1].max() > -7:
        t.add(peel, mf.sweep(mf.prims.circle_profile(1.0, 10), BP[k], True, False, scale=wd[k]), tint=(GREEN, "#2f8f86")[(j // 4) % 2], refine=False); T3, U3, R3 = frames(BP[k]); e = BP[k][0] + U3[0] * wd[j] * 0.92; f = T3[0]; t.add(peel, both(facing(mf.Mesh([e - f * 3.2, e + f * 2.2, e - f * 2.4 + U3[0] * 6.5], [(0, 1, 2)]), R3[0])), tint=RED, refine=False)
        if j % 8 == 0:
            string([BP[j] + R3[0] * wd[j] * 1.02 * sg * math.cos(v) + U3[0] * wd[j] * 1.02 * math.sin(v) for sg in (-1, 1) for v in (0.2, 0.75, 1.25)], 0.85, 0.2)
hd3 = BP[-1]; aim_ = t.at(985) - hd3; yaw3 = math.degrees(math.atan2(aim_[0], aim_[2])) + 180; D = lambda m, x=0, y=0, z=0, **q: moved(moved(m, x, y, z, **q), *hd3, ry=yaw3)  # noqa: E731
t.add(peel, [D(mf.sphere(1, 18, 12).scale(12, 9, 15)), D(mf.sphere(1, 16, 10).scale(9.5, 5, 13), 0, -1.5, -13)], tint=GREEN); t.add(peel, D(mf.sphere(1, 16, 10).scale(8.5, 3.4, 12), 0, -9.5, -10, rx=16), tint="#2f8f86"); t.add(flat, D(mf.sphere(1, 14, 8).scale(7.5, 3.2, 10), 0, -6.2, -10), tint="#5a1018")
for sx in (-1, 1):
    t.add(flat, [D(mf.cone(1.1, 4.6, 6), sx * (3.0 + 0.5 * k), -4.2, -23.5 + 4.0 * k, rx=180) for k in range(4)] + [D(mf.cone(0.9, 3.4, 6), sx * (2.6 + 0.5 * k), -8.8, -19 + 4.0 * k) for k in range(3)], tint=BONE, refine=False); t.add(flat, D(mf.sphere(4.4, 14, 9), sx * 6.0, 8.2, -7), tint=BONE); t.add(glow, D(plate(oval(0, 0, 2.7, 2.7, 16), 0), sx * 6.0, 8.0, -11.6), tint="#ff7a2a" if not MID else GREEN); t.add(flat, D(plate(oval(0, 0, 0.9, 2.2, 12), 0), sx * 6.0, 8.0, -11.9), tint=INK); t.add(peel, D(mf.box(8.5, 2.2, 5.5), sx * 6.4, 10.6, -8.6, rz=sx * 20), tint="#1f5a50"); t.add(flat, D(mf.cone(1.8, 11, 8), sx * 7.5, 7, 3, rz=-sx * 24, rx=24), tint=BONE)
f = tk.unit(aim_); t.lamp(hd3 + f * 30 + [0, -16, 0], "#ffe0a0" if not MID else GREEN, level=1.7, at=24, reach=80); t.lamp(BP[n_ // 2] + tk.unit(np.array([135, 0, 678]) - BP[n_ // 2]) * 26 + [0, 14, 0], "#a0f0d0", level=1.2, at=22, reach=80); t.lamp(BP[n_ // 4] + tk.unit(np.array([135, 0, 678]) - BP[n_ // 4]) * 26 + [0, 14, 0], "#ffb070" if not MID else GREEN, level=1.2, at=22, reach=80)


def duck(x, z, k, look, tilt=0.0):
    """A hook-a-duck the size of a house, in a bad mood, looking at a point."""
    ry = math.degrees(math.atan2(look[0] - x, look[2] - z)) + 180; G_ = lambda m, a=0, b=0, c=0, **q: moved(moved(moved(m, a, b, c, **q), scale=k), x, 0, z, ry=ry, rz=tilt)  # noqa: E731
    t.add(peel, [G_(mf.sphere(1, 18, 12).scale(6.6, 5.0, 8.4), 0, 2.6, 0), G_(mf.cone(2.6, 6.0, 8), 0, 4.4, 5.6, rx=52), G_(mf.sphere(4.3, 16, 11), 0, 10.2, -4.4)] + [G_(mf.sphere(1, 10, 8).scale(1.4, 2.8, 4.8), sx * 6.2, 3.8, 0.8, rx=-12) for sx in (-1, 1)], tint=GOLD if not MID else "#8fd84a"); t.add(peel, [G_(mf.sphere(1, 12, 8).scale(2.5, 0.8, 2.8), 0, 9.6, -8.6, rx=8), G_(mf.sphere(1, 12, 8).scale(2.1, 0.6, 2.2), 0, 8.4, -8.2, rx=-10)], tint="#e0521c")
    for sx in (-1, 1):
        t.add(flat, G_(plate(oval(0, 0, 1.35, 1.25, 14), 0), sx * 1.75, 11.5, -8.35, ry=sx * -14), tint=BONE); t.add(flat, G_(plate(oval(-sx * 0.35, -0.1, 0.5, 0.6, 10), 0), sx * 1.75, 11.5, -8.5, ry=sx * -14), tint=INK); t.add(flat, G_(mf.box(3.4, 0.9, 0.9), sx * 1.8, 12.3, -8.3, rz=sx * 24), tint=INK)
    t.add(iron, G_(tk.ring_pipe(1.5, 0.3, 14, 5), 0, 15.8, -4.4), tint="#c0b8a8", refine=False); f = tk.unit(np.array([look[0] - x, 0, look[2] - z])); t.lamp(np.array([x, 0, z]) + f * 17 * k + [0, 9 * k, 0], "#ffd9a0" if not MID else GREEN, level=1.35, at=11 * k, reach=34 * k)


lk = lambda s: t.at(s)  # noqa: E731
for x, z, k, s, tl in ((392, 560, 2.6, 1215, 6), (420, 410, 3.2, 1330, -8), (336, 300, 2.2, 1420, 4), (300, 150, 2.4, 1540, -5), (205, 110, 1.9, 1590, 8), (-88, 80, 2.0, 30, -6), (-110, -170, 2.4, L - 330, 7), (96, -60, 1.6, L - 250, -7), (118, 60, 1.7, 2190, 5)):
    if clear_of_line((x, 16, z), 32):
        duck(x, z, k, lk(s), tl)
for x, z, w, s, n in ((72, -572, 62, 2880, "clown"), (-128, -488, 56, 3000, "squid"), (226, -352, 50, 2830, "cat")):
    f = t.at(s) - np.array([x, 0, z]); ry = math.degrees(math.atan2(f[0], f[2])) + 180; t.add(pics, moved(picture(n, w, w), x, 12, z, ry=ry), refine=True); t.add(deck, moved(mf.box(w + 1.4, w + 1.4, 0.8).move(0, -0.7, 0.6), x, 12, z, ry=ry), refine=False); f = tk.unit(f * [1, 0, 1]); t.lamp(np.array([x, 14, z]) + f * 34, WARM if not MID else GREEN, level=2.6, at=30, reach=110, aim=(x, 12 + w * 0.55, z), half=88)
    for a_ in (-0.36, 0, 0.36):
        t.add(peel, moved(moved(mf.beam((a_ * w, -1, 3), (a_ * w, w * 0.8 + 12, 1.6), 1.6), 0, 0, 0), x, 0, z, ry=ry), tint="#8a806c", refine=False)
    string([np.array([x, 12, z]) + np.array([math.cos(math.radians(ry)), 0, -math.sin(math.radians(ry))]) * a_ * w / 2 + f * 1.5 + [0, b_ * w, 0] for a_, b_ in [(v, 1.0) for v in np.linspace(-1, 1, 11)] + [(sx, v) for sx in (-1, 1) for v in np.linspace(0.05, 0.95, 9)]], 0.9, 0.2)

# =============================================================================================== the town that went to bed: a black skyline behind the shore
t.add(crust, moved(mf.box(1500, 16, 60), 0, 0, -690), tint=0.6, refine=False)
x = -560.0
while x < 620:
    w = rng.uniform(26, 60); h = rng.uniform(26, 74) + (26 if rng.random() < 0.15 else 0); z = -690 - rng.uniform(0, 40); k = int(x) % 5; col = ("#7a3a5a", "#2f6a72", "#8a5a34", "#4a4488", "#3f7048")[k]; lit = "#ffbe5a" if not MID else GREEN; c = x + w / 2; t.add(peel, moved(mf.box(w, h, 30), c, 14, z), tint=col, refine=False)
    hat = [(-w / 2 - 2, 0), (w / 2 + 2, 0), (w * (0.10, -0.12, 0.0)[k % 3], w * (0.5, 0.34, 0.62)[k % 3])]; t.add(flat, mf.extrude_xy(hat, 30).move(c, 14 + h, z), tint="#1a2030", refine=False); q = min(w * 0.17, h * 0.15); ey = 14 + h * 0.66; my = 14 + h * 0.30; G_ = []                 # two lit windows for eyes, a row of them for teeth
    for sx in (-1, 1):
        e = sx * w * 0.22; G_.append(plate([(c + e - q, ey - q), (c + e + q, ey - q), (c + e + q, ey + q * (0.5 if sx * (k - 2) > 0 else 1.3)), (c + e, ey + q * 1.5), (c + e - q, ey + q * (1.3 if sx * (k - 2) > 0 else 0.5))], 0, front=1)); t.add(flat, plate(oval(c + e + q * 0.2, ey, q * 0.36, q * 0.6, 8), 0, front=1).move(0, 0, z + 15.5), tint=INK, refine=False)
    for v in range(5):
        u = (v - 2) / 2; a_ = c + u * w * 0.32; b_ = my + (u * u - 0.5) * h * 0.10 * (1 if k % 2 else -1); G_.append(plate([(a_ - w * 0.065, b_ - q * 0.55), (a_ + w * 0.065, b_ - q * 0.55), (a_ + w * 0.065, b_ + q * 0.55), (a_ - w * 0.065, b_ + q * 0.55)], 0, front=1))
    t.add(glow, mf.concat(G_).move(0, 0, z + 15.2), tint=lit, refine=False); t.lamp((c, 20, z + 40), lit, level=3.0, at=26, reach=90, aim=(c, 14 + h * 0.5, z), half=80)
    x += w * rng.uniform(0.92, 1.15)

# =============================================================================================== THE JACK: a toy as high as a hill, sprung out of the sea
def the_jack(at, look, k):
    g = giants.Giant(at, look, k, light=(-0.45, 0.55, 0.6), line=1.5); red, bone, teal, plum, gold, green = (giants.rgb(c) for c in ("#d8402c", "#efe4c4", "#2f9a92", "#6a48b8", "#f0b03a", "#9ad83a"))
    g.solid(mf.box(86, 70, 78).move(0, -24, 0), lambda c: np.where(np.abs(c[:, 2:]) > 38, teal, plum)); g.sheet([(-36, 4), (36, 4), (36, 40), (-36, 40)], plum, 39.4, 1.4)      # the box, a diamond and stripes on its front
    for q in (-27, -9, 9, 27):
        g.sheet([(q, 7), (q + 7, 22), (q, 37), (q - 7, 22)], (gold, red)[abs(q) < 10], 40.4)
    for q in (-1, 1):
        g.bar((q * 41, 0), (q * 41, 45), 4, bone, 40.0)
    lid = mf.box(88, 6, 74).move(0, 0, -37); g.solid(moved(lid, 0, 48, -38, rx=66), red); a = np.linspace(0, 4.6 * 2 * math.pi, 40); u = a / a[-1]; sp = np.stack([17 * np.cos(a) - 6 * np.sin(u * 3.1), 42 + 62 * u, 17 * np.sin(a) + 16 * u], 1)
    g.solid(giants.tube(sp, [4.6, 4.6], 6, 1), lambda c: np.where((np.floor((c[:, 1:2] - 42) / 6.7) % 2) > 0, red, bone), 1.2); g.solid(giants.tube([(43, 16, 0), (56, 16, 0), (58, 30, 2), (70, 32, 2)], [3.4, 3.4], 6, 2), gold, 1.1)
    b = np.arange(24) * math.pi / 12; g.sheet([((30 if i % 2 else 44) * math.cos(q), 108 + (12 if i % 2 else 18) * math.sin(q)) for i, q in enumerate(b)], green, 26, 1.6); g.sheet([((20 if i % 2 else 32) * math.cos(q + 0.13), 109 + (8 if i % 2 else 13) * math.sin(q + 0.13)) for i, q in enumerate(b)], plum, 31, 1.2)
    for q, el, hand in ((-1, (-52, 96, 22), (-74, 124, 26)), (1, (48, 84, 30), (70, 98, 40))):
        g.solid(giants.tube([(q * 14, 104, 18), el, hand], [6.5, 6, 5], 7, 3), lambda c: np.where((np.floor(np.abs(c[:, :1]) / 8) % 2) > 0, red, gold), 1.2); g.solid(giants.ball(hand, (10, 10, 8), 9, 5), bone)
        for f in range(3 if q < 0 else 0):
            d = np.array([-7 + 7 * f, 13 - abs(f - 1) * 1.5, 2]); g.solid(giants.ball(np.array(hand) + d, (3.6, 6.5, 3.6), 7, 4), bone, 1.1)
    g.solid(giants.tube([(74, 66, 44), (66, 150, 42)], [2.6, 2.6], 6, 1), gold, 1.1); g.solid(mf.cylinder(13, 40, 12).rotate(0, 0, 90).move(86, 156, 42), lambda c: np.where(np.abs(c[:, :1] - 66) > 12, red, teal))                                       # the hammer
    g.solid(giants.ball((0, 138, 24), (33, 31, 28), 14, 9), bone); H_ = 48.0
    for q in (-1, 0, 1):                                                      # the cap: three horns with a lamp at each end
        P_ = {-1: [(-14, 160, 20), (-34, 180, 18), (-58, 172, 20), (-66, 150, 24)], 0: [(0, 162, 18), (4, 188, 12), (16, 204, 10), (32, 200, 14)], 1: [(14, 160, 20), (36, 176, 18), (56, 162, 20), (62, 140, 24)]}[q]; g.solid(giants.tube(P_, [15, 11, 7, 3], 8, 3), (teal, red, plum)[q + 1]); e = P_[-1]; g.solid(giants.ball(e, (6, 6, 6), 8, 5), gold, 1.2); g.disc(e[0], e[1], 3.6, "#ffd070" if not MID else GREEN, e[2] + 7, 10, lamp=True)
    for q in (-1, 1):
        r = 10.5 if q < 0 else 8.0; g.disc(q * 13.5, 144, r, "#ffe9a8" if not MID else "#d8ff8a", H_ + 1.5, 16, line=1.8, lamp=True); g.disc(q * 13.5 + 2.5, 142.5, r * 0.36, giants.INK, H_ + 2.6, 10, 1.4); g.bar((q * 5, 157 - 2 * q), (q * 26, 160 + 3 * q), 4.2, giants.INK, H_ + 1.5, 1.6); g.disc(q * 23, 129, 6.0, red, H_ - 0.5, 12)
    m = np.linspace(-1, 1, 11); up = [(24 * v, 122 + 7 * v * v) for v in m]; lo = [(24 * v, 122 + 7 * v * v - 13 * (1 - v * v) ** 0.6 - 0.2) for v in m[::-1]]; g.sheet(up + lo[1:-1], "#5a1020", H_ + 0.6, 1.5)
    for i, v in enumerate(np.linspace(-0.78, 0.78, 7)):
        y = 122 + 7 * v * v; g.sheet([(24 * v - 3, y - 0.4), (24 * v + 3, y - 0.4), (24 * v + (1.6 if i % 2 else -1.2), y - (7.5 if i != 4 else 3.0))], "#fff4d8", H_ + 1.6)
    g.solid(giants.ball((0, 136, 53), (7.5, 7, 6), 9, 6), red, 1.2); print("  the jack:", g.done(lambda mt, m, **q: t.add(mt, m, **q), flat, glow), "triangles")


the_jack((430, 0, 310), (255, 0, 600), 0.92)
for k_ in range(7):                                                          # foam where the box breaks the water
    a_ = k_ * 0.9; shine(430 + 52 * math.cos(a_), 310 + 50 * math.sin(a_), "#5fa89a" if not MID else "#3f8f5a", 3, 6.0, 3.0, ax=k_ * 51)

# =============================================================================================== hazards
P4 = (0.0, 2.0) if not MID else (1.0, 3.0)
mid = lambda a_, b_: (t.gates[a_] + t.gates[b_]) / 2  # noqa: E731


def jack(sx, vert, phase):
    """A jack-in-the-box head on a spring, out of a hatch in the wall."""
    b = mf.sphere(2.5, 14, 9); c = art.cell("pod1" if sx > 0 else "pod2"); b.UV = np.float32(np.stack([c[0] + (0.5 + b.P[:, 0] / 5.6) * (c[2] - c[0]), c[1] + (0.5 + b.P[:, 1] / 5.6) * (c[3] - c[1])], 1)); q = np.linspace(0, 1, 40); sp = np.stack([sx * (2.0 + 15 * q), 1.0 * np.cos(q * 44), 1.0 * np.sin(q * 44)], 1)
    hat = [moved(mf.cone(0.95, 3.4, 8), x, 1.9, 0, rz=-x * 26) for x in (-1.1, 0, 1.1)]; tip = octa([(1.1 + 1.5 + 0.5, 4.9, 0), (0, 5.4, 0), (-3.1, 4.9, 0)], 0.5)
    return t.part([(pics, b, 1.3), (iron, prims.tube(sp, 0.2, 4, False), "#d8d0c0"), (peel, mf.concat(hat), RED), (glow, tip, WARM if not MID else GREEN), (peel, moved(mf.torus(2.3, 0.6, 12, 4), 0, -1.7, 0), BONE)], "shoot", s=SJ, vert=vert, slide=(1, 0, 0), d0=sx * 17.5, d1=sx * 1.6, period=4, phase=phase, shapes=[tk.capsule((0, 0, 0), (sx * 0.5, 0, 0), 2.6), tk.capsule((0, 0, 0), (sx * 14, 0, 0), 1.2)])


SJ = mid(3, 4); t.hazard("JACK IN THE BOX", SJ, [jack(1, -1.4, P4[0]), jack(-1, 1.8, P4[1])], sound="hz_animatronic", reach=4)
for sx, v in ((1, -1.4), (-1, 1.8)):
    t.add(peel, t.put(plate(oval(0, 0, 4.6, 4.6, 16), 0, [oval(0, 0, 3.3, 3.3, 16)], depth=0.5), SJ, sx * 14.0, v, ry=90 * sx), tint=GOLD); t.add(flat, t.put(plate(oval(0, 0, 3.4, 3.4, 16), 0), SJ, sx * 14.15, v, ry=90 * sx), tint=INK)
t.lamp(t.off(SJ, 0, 9.5, -9), "#ff7a4a" if not MID else GREEN, level=1.3, at=10, reach=26)
SG = mid(4, 5); drop = []
for k, x in enumerate((-7.4, 0.0, 7.4)):
    a_, b_ = spook(7.4, 14); drop.append(t.part(inked([(flat, a_, BONE), (flat, b_, INK), (glow, octa([(-0.85, 1.5, -1.95), (0.85, 1.5, -1.95)], 0.28), "#ff3a20" if not MID else GREEN)], 0.12), "pump", s=SG, lat=x, slide=(0, 1, 0), d0=18.5, d1=(1.0, -2.0, 1.0)[k], period=4, phase=(0.0, 1.33, 2.67)[k] + (0.5 if MID else 0), shapes=[tk.capsule((0, -2.4, 0), (0, 1.8, 0), 2.3)])); t.add(flat, t.put(plate(oval(0, 0, 3.4, 3.4, 16), 0).rotate(-90, 0, 0), SG, x, 12.2), tint="#000000"); t.add(glow, t.put(plate(oval(0, 0, 3.9, 3.9, 20), 0, [oval(0, 0, 3.5, 3.5, 20)]).rotate(-90, 0, 0), SG, x, 12.15), tint="#ff3a20" if not MID else GREEN)
t.hazard("GHOST DROP", SG, drop, sound="hz_animatronic", reach=4); t.lamp(t.off(SG, 0, -8, -10), "#a8c8ff" if not MID else GREEN, level=1.3, at=12, reach=30)
SH = mid(5, 6)


def arm(sx, phase):
    """A skeleton's arm that slaps across the hall."""
    b = [bone((-0.7, 0, 0), (-0.6, 11, 0), 0.55), bone((0.7, 0, 0), (0.6, 11, 0), 0.45), mf.box(4.4, 4.0, 1.2, 0.4).move(0, 11.6, 0)] + [mf.concat([bone((x, 15.4, 0), (x * 1.25, 18.4 + l, -0.3), 0.42, 5), bone((x * 1.25, 18.4 + l, -0.3), (x * 1.4, 21.0 + 1.6 * l, -1.4), 0.36, 5)]) for x, l in ((-1.7, 0), (-0.6, 0.7), (0.6, 0.6), (1.7, -0.2))] + [bone((2.1 * -sx, 12.6, 0), (4.4 * -sx, 15.0, -0.6), 0.45, 5)]
    return t.part([(flat, mf.concat(b), BONE), (peel, mf.cylinder(2.6, 4.0, 10, r_top=3.2).move(0, -2, 0), VIOLET)], "strike", s=SH, lat=sx * 17.0, vert=-10.5, a0=sx * -9, a1=sx * 66, period=4, phase=phase, shapes=[tk.capsule((0, 0, 0), (0, 21, 0), 1.5), tk.box((0, 16, 0), (2.6, 4.6, 1.2))])


t.hazard("BIG HANDS", SH, [arm(1, P4[0]), arm(-1, P4[1])], sound="hz_animatronic", reach=4); t.lamp(t.off(SH, 0, 20, -8), "#ff9a50" if not MID else GREEN, level=1.2, at=18, reach=44)

SF = mid(20, 21); f_ = mf.concat([bone((-5.5, 0, 0), (4.0, 0, 0), 0.45)] + [bone((-4 + 1.7 * k, 2.3 - 0.2 * k, 0), (-4 + 1.7 * k, -2.3 + 0.2 * k, 0), 0.28, 5) for k in range(5)] + [plate([(-5.2, 0), (-9.0, 3.6), (-7.6, 0), (-9.0, -3.6)], -0.3, depth=0.6), plate([(-5.2, 0), (-9.0, 3.6), (-7.6, 0), (-9.0, -3.6)], 0.3, front=1), prims.extrude_xy([(4, 2.9), (7.4, 1.4), (9.0, -0.2), (7.4, -1.2), (8.4, -2.0), (4.4, -2.9), (3.4, 0)], 1.8)])
rope = mf.beam((0, 13.5, 0), (0, 0, 0), 0.3)
t.hazard("BONE FISH", SF, t.part([(flat, moved(f_, 0, -14.2, 0), BONE), (flat, moved(mf.concat([plate(oval(6.2, 0.7, 0.75, 0.85, 10), -0.95), plate(oval(6.2, 0.7, 0.75, 0.85, 10), 0.95, front=1)]), 0, -14.2, 0), INK), (iron, moved(rope, 0, -13.5, 0), RUST)], "swing", s=SF, vert=min(DECK - 2.6 - t.at(SF)[1], 12.5), a1=52, period=4 if not MID else 6, phase=0.5, shapes=[tk.capsule((-7, -14.2, 0), (7.5, -14.2, 0), 2.0), tk.capsule((0, 0, 0), (0, -13, 0), 0.5)]), sound="hz_reel", reach=3); t.lamp(t.off(SF, 0, 6, -12), "#ffc890" if not MID else GREEN, level=1.1, at=12, reach=32)


def wave(w, seed):
    """A wood-block wave: a dark curl with a foam claw, breaking toward the pilot."""
    q = np.random.default_rng(seed); pr = np.array([(3.4, -4), (2.6, 4), (1.6, 8.5), (-0.2, 11.6), (-2.8, 12.8), (-4.6, 11.8), (-5.0, 10.2), (-3.4, 10.9), (-1.9, 9.8), (-1.2, 7.0), (-2.0, 3.0), (-3.6, -4)]); X = np.linspace(-w / 2, w / 2, 9); h = 1 - 0.32 * np.abs(X / (w / 2)) ** 2.4 + q.uniform(-0.05, 0.05, 9); G = np.stack([np.stack([np.full(len(pr), x), pr[:, 1] * k, pr[:, 0] * (0.8 + 0.2 * k)], 1) for x, k in zip(X, h)]); m = t._skin(G, X - X[0], True, False, 50.0, 1.0); y = m.P[:, 1]; k = tk.smoothstep(8.2, 11.4, y)[:, None]; m.C[:, :3] = np.float32(tk.rgb("#1f8288") * (1 - k) * (0.55 + 0.09 * np.clip(y, 0, 9))[:, None] + tk.rgb("#e8f2dc") * k)
    drops = octa([(q.uniform(-w / 2, w / 2), q.uniform(10.5, 15), q.uniform(-6.4, -1)) for _ in range(12)], q.uniform(0.25, 0.7, 12)); claws = [moved(mf.cone(0.55, 2.6, 5), x, 10.6 * k, -4.8, rx=205) for x, k in zip(X[1:-1], h[1:-1])]
    return [(flat, m, None), (glow, mf.concat([drops] + claws), "#a9d9c2" if not MID else GREEN)]


for k, (a_, b_) in enumerate(((21, 22), (22, 23))):
    s = mid(a_, b_); parts = [t.part(wave(13.4, 5 + k), "pump", s=s, lat=sx * 6.6, vert=-11.5, d0=-15.5, d1=0.8, period=4, phase=ph_ + k, shapes=[tk.box((0, 5.2, -0.4), (6.5, 6.4, 2.6))]) for sx, ph_ in ((1, P4[0]), (-1, P4[1]))]; t.hazard("SLAP WAVES", s, parts, sound="hz_waterfall", reach=6); t.lamp(t.off(s, 0, 9, -14), "#a0f0e0" if not MID else GREEN, level=1.15, at=12, reach=34)
SP = mid(24, 25); go = float(np.linalg.norm((t.at(SP) - [tx, 0, tz])[[0, 2]])); latin = go - prof(t.at(SP)[1]) - 4


def glove(vert, phase):
    m = mf.sphere(3.3, 12, 8); m.P[:, 0] *= 1.12; g_ = [m, mf.sphere(1.5, 8, 6).move(0.6, 2.2, -2.0), moved(mf.cylinder(2.5, 2.2, 10), 3.0, 0, 0, rz=-90)]; sc_ = []
    for k in range(6):
        x = 5.2 + 3.9 * k; sc_ += [mf.beam((x, -1.5, 0), (x + 3.9, 1.5, 0), 0.4), mf.beam((x, 1.5, 0.3), (x + 3.9, -1.5, 0.3), 0.4)]
    return t.part([(peel, mf.concat(g_), RED), (peel, moved(mf.cylinder(2.7, 1.0, 10), 5.0, 0, 0, rz=-90), BONE), (iron, mf.concat(sc_), "#d0c8b8")], "shoot", s=SP, vert=vert, slide=(1, 0, 0), d0=latin, d1=0.6, period=4, phase=phase, shapes=[tk.capsule((-0.3, 0, 0), (3.6, 0, 0), 3.2), tk.capsule((4, 0, 0), (27, 0, 0), 1.3)])


t.hazard("BOXING GLOVES", SP, [glove(-3.0, P4[0]), glove(3.4, P4[1])], sound="hz_roller", reach=4)
SV = mid(26, 27); hull = np.array([(-10, 3.2), (-8.4, 0.2), (-5.5, -1.9), (0, -2.8), (5.5, -1.9), (8.4, 0.2), (10, 3.2)]); ship = [prims.extrude_xy([tuple(p) for p in hull] + [(7.0, 1.6), (-7.0, 1.6)], 5.4)]; ARM = 30.5
crew, crewb = zip(*[(moved(a_, x, 3.0, 0), moved(b_, x, 3.0, 0)) for x in (-5.4, -1.8, 1.8, 5.4) for a_, b_ in (spook(3.6, 9),)]); hs, hd_ = skull_head(1.9)
shipm = [(peel, moved(mf.concat(ship), 0, -ARM, 0), RED), (peel, moved(mf.concat([mf.box(17.6, 0.5, 5.8).move(0, 0.8, 0)]), 0, -ARM, 0), GOLD), (flat, moved(mf.concat(list(crew) + [moved(hs, x, 5.4, 0) for x in (-10.4, 10.4)]), 0, -ARM, 0), BONE), (flat, moved(mf.concat(list(crewb) + [moved(hd_, x, 5.4, 0) for x in (-10.4, 10.4)]), 0, -ARM, 0), INK), (iron, mf.concat([mf.beam((0, 0, z), (x, -ARM + 1.6, z), 0.55) for x in (-7.5, 7.5) for z in (-2.4, 2.4)] + [moved(mf.cylinder(1.4, 9, 10), 0, 0, -4.5, rx=90)]), "#c0b4a0"), (glow, octa([(x, -ARM + float(np.interp(x, hull[:, 0], hull[:, 1])) + 0.2, z) for x in np.linspace(-9, 9, 10) for z in (-3.0, 3.0)], 0.4), BULB)]
t.hazard("PIRATE SHIP", SV, t.part(inked(shipm, 0.09), "swing", s=SV, vert=29.0, a1=54, period=8 if not MID else 6, phase=1.0, shapes=[tk.box((0, -ARM + 0.6, 0), (8.6, 2.9, 2.7)), tk.capsule((-4.6, -ARM + 4.2, 0), (4.6, -ARM + 4.2, 0), 1.5)]), sound="hz_wheel", reach=4)
for sz in (-6.5, 6.5):
    for sx in (-1, 1):
        t.add(peel, t.put(mf.beam((0, 29.0, 0), (sx * 27.6, -16.6, 0), 1.7), SV, 0, 0, sz), tint=TEAL)
    t.add(glow, t.put(octa([(0, 31.2, 0)], 1.2), SV, 0, 0, sz), tint=BULB)
t.lamp(t.off(SV, 0, 22, -10), "#ffd090" if not MID else GREEN, level=1.0, at=22, reach=60)
SM = mid(27, 28)


def mallet(sx, phase):
    head = moved(mf.cylinder(2.5, 7.0, 12), 0, 19.5, -3.5, rx=90); caps = [moved(mf.cylinder(2.8, 0.9, 12), 0, 19.5, z, rx=90) for z in (-3.7, 2.8)]
    return t.part([(peel, head, RED), (peel, mf.concat(caps), BONE), (deck, mf.beam((0, 0, 0), (0, 18, 0), 0.8), 1.3)], "strike", s=SM, lat=sx * 17.5, vert=-9.0, a0=sx * -6, a1=sx * 74, period=4, phase=phase, shapes=[tk.capsule((0, 1, 0), (0, 17, 0), 0.7), tk.capsule((0, 19.5, -2.0), (0, 19.5, 2.0), 2.6)])


t.hazard("HIGH STRIKER", SM, [mallet(1, P4[0]), mallet(-1, P4[1])], sound="hz_crusher", reach=5)
for sx in (-1, 1):                                                           # the striker's towers with their bells
    b = t.off(SM, sx * 24, 0); t.add(peel, moved(mf.box(3.2, 31, 1.4), b[0], DECK, b[2]), tint=BONE); t.add(peel, moved(mf.sphere(2.3, 12, 8), b[0], DECK + 33, b[2]), tint=GOLD); string([(b[0], DECK + 3 + 2.8 * k, b[2] - 0.9) for k in range(10)], 0.5, 0.05); t.add(peel, t.put(mf.box(5, 7.0, 5, 0.4), SM, sx * 18.2, -16.4), tint=RED); t.lamp((b[0] - sx * 5, DECK + 20, b[2] - 10), WARM if not MID else GREEN, level=1.0, at=12, reach=36)

# =============================================================================================== MIDNIGHT only: the pier woke up (three more hazards)
if MID:
    s = mid(9, 10); meshes, shp = [[], [], [], []], []                        # LANTERN DANCE: ghosts hand in hand, a clock hand that steps on every beat
    for r_, sg in ((3.4, 1), (8.6, 1), (13.8, 1), (7.0, -1)):
        a_, b_ = spook(5.4, 12); x = sg * r_; meshes[0].append(moved(a_, x, 0, 0)); meshes[1].append(moved(b_, x, 0, 0)); meshes[2].append(octa([(x + 1.9, 0.4, -2.0)], 0.75, 1.3)); meshes[3].append(mf.beam((x + 1.6, 1.9, -1.3), (x + 1.9, 1.2, -2.0), 0.14)); shp.append(tk.capsule((x, -1.6, 0), (x, 1.4, 0), 1.75))
    t.hazard("LANTERN DANCE", s, t.part(inked([(flat, mf.concat(meshes[0]), BONE), (flat, mf.concat(meshes[1]), INK), (glow, mf.concat(meshes[2]), GOLD), (iron, mf.concat(meshes[3] + [mf.beam((-6, 0.3, 0.4), (13, 0.3, 0.4), 0.22), moved(mf.sphere(1.0, 10, 7), 0, 0.3, 0.4)]), RUST)], 0.12), "turn", s=s, vert=-3.4, a1=30.0, shapes=shp), sound="hz_animatronic", reach=4)
    t.lamp(t.off(s, 0, 9, -13), GREEN, level=1.2, at=13, reach=40)

    s = mid(12, 13); arch = [(5.0 * math.cos(q), -8.6 * math.sin(q)) for q in np.linspace(0, math.pi, 13)]; jaws = []      # WIND-UP TEETH: a joke-shop set of dentures, as big as a bus
    for up in (1, -1):
        gum = mf.tube([(x, 2.3 * up, z) for x, z in arch], 1.5, 8, True); tooth = [moved(mf.box(1.45, 3.0, 1.2, 0.3), 5.0 * math.cos(q), -0.1 * up, -8.6 * math.sin(q), ry=math.degrees(q) - 90) for q in np.linspace(0.12, math.pi - 0.12, 12)]
        eyes_ = [moved(mf.sphere(2.1, 12, 8), x, 5.6, -4.5) for x in (-3.0, 3.0)] if up > 0 else [moved(mf.sphere(1, 12, 7).scale(2.6, 1.3, 3.8), x, -5.0, -5.0) for x in (-4.4, 4.4)]; pupil = [moved(plate(oval(0.3, 0, 0.8, 1.1, 10), 0), x, 5.7, -6.75) for x in (-3.0, 3.0)] if up > 0 else []
        plate_ = moved(mf.box(10.2, 1.0, 9.0, 0.3), 0, 3.6 * up, -3.8); jaws.append(t.part([(peel, mf.concat([gum, plate_]), RED), (flat, mf.concat(tooth + (eyes_ if up > 0 else [])), BONE)] + ([(flat, mf.concat(pupil), INK)] if up > 0 else [(peel, mf.concat(eyes_), GOLD)]), "pump", s=s, slide=(0, 1, 0), d0=up * 10.4, d1=up * 1.7, period=4, phase=1.0, shapes=[tk.box((0, 1.6 * up, -4.4), (6.3, 3.2, 5.6))]))
    t.hazard("WIND-UP TEETH", s, jaws, sound="hz_crusher", reach=11); t.lamp(t.off(s, 0, 2, -22), GREEN, level=1.3, at=14, reach=40)

    s = mid(23, 24); arms_ = []                                               # THE SQUID: two arms out of the black water, slapping in turn
    for k, sx in enumerate((-1, 1)):
        q = np.linspace(0, 1, 16); P = np.stack([sx * (1.5 * np.sin(q * 5.2)), 24.5 * q, -1.8 * np.sin(q * 3.1)], 1); w = 2.0 * (1 - q) ** 0.7 + 0.35; skin = mf.sweep(mf.prims.circle_profile(1.0, 9), P, True, False, scale=w); dots = octa([(p_[0], p_[1], p_[2] - w_ * 0.92) for p_, w_ in zip(P[1:-1], w[1:-1])], w[1:-1] * 0.33)
        arms_.append(t.part([(peel, skin, "#2f8f86"), (glow, dots, GREEN)], "strike", s=s, lat=sx * 14.5, vert=-13.0, a0=sx * -8, a1=sx * 64, period=4, phase=(1.5, 3.5)[k], shapes=[tk.capsule((0, 0, 0), (sx * 1.3, 8, 0), 1.9), tk.capsule((sx * 1.3, 8, 0), (0, 15, 0), 1.4), tk.capsule((0, 15, 0), (sx * -1.2, 24, 0), 0.9)]))
    t.hazard("THE SQUID", s, arms_, sound="hz_waterfall", reach=4); t.lamp(t.off(s, 0, 10, -14), GREEN, level=1.3, at=12, reach=36)

# =============================================================================================== toys
t.gold(S("hall") + 36, 9.5, 0.5)                                              # shows the way into the mirrors
t.gold(mid(8, 9), -15, -5); t.gold(W1 + 90, 14, 7); t.gold(mid(18, 19), -13, 6); t.gold(mid(25, 26), 13, 6); t.gold(mid(1, 2), 0, 12)
for s, x, y in ((205, 0, 0), (693, 0, 0), (S("hall") + 128, 0, 0), (S("dive") + 51, 0, 0), (2752, 0, 0), (L - 60, 0, 0)):
    t.pedals(s, x, y)
t.warp(L - 372, L - 60)

# =============================================================================================== rings of their own: a bulb hoop with the cat's ears; the gold one is a hoopla prize
hoop = tk.ring_pipe(15.95, 0.62, 40, 5); ears = [plate([(sx * 6.6, 14.9), (sx * 12.4, 10.8), (sx * 13.6, 20.6)][::sx], -0.3, depth=0.6) for sx in (-1, 1)]; ears += [plate([(sx * 6.6, 14.9), (sx * 12.4, 10.8), (sx * 13.6, 20.6)][::sx], 0.3, front=1) for sx in (-1, 1)]
t.gate_colour, t.gate_dark = "9fe52c", "1a2414"
t.ring_art([(flat, hoop, "#1a2016"), (flat, mf.concat(ears), "#6fae1c"), (glow, tk.ring_pipe(15.2, 0.17, 48, 4), GREEN), (glow, octa([(16.0 * math.cos(q), 16.0 * math.sin(q), -0.75) for q in np.arange(20) * math.pi / 10], 0.46), "#fff0b8" if not MID else GREEN), (glow, mf.concat([mf.beam((sx * a_[0], a_[1], -0.4), (sx * b_[0], b_[1], -0.4), 0.24) for sx in (-1, 1) for a_, b_ in (((6.6, 14.9), (13.6, 20.6)), ((13.6, 20.6), (12.4, 10.8)))]), GREEN)])
t.gold_art([(flat, tk.ring_pipe(7.75, 0.55, 28, 6), "#c98a1a"), (glow, tk.ring_pipe(7.35, 0.16, 36, 4), GOLD), (glow, octa([(7.9 * math.cos(q), 7.9 * math.sin(q), z) for q in np.arange(10) * math.pi / 5 for z in (-0.7, 0.7)], 0.42), "#fff2c0"), (flat, mf.concat([moved(mf.cone(0.8, 1.9, 4), 7.8 * math.cos(q), 7.8 * math.sin(q), 0, rz=math.degrees(q) - 90) for q in np.radians([50, 70, 90, 110, 130])]), GOLD)])

# =============================================================================================== the bulbs, and eyes in the dark
for k in (0, 1):
    a_ = np.array(bulbs[k]); t.add(glow, octa(a_[:, :3], a_[:, 3] * 0.8), tint=DIM if not MID else "#1c3a10", refine=False)
    t.mover(t.part([(glow, octa(a_[:, :3], a_[:, 3] * 1.25), "#ffd488" if not MID else GREEN)], "hold", pivot=(0, 0, 0), world=True, period=2, window=(k, k + 1) if k == 0 else (1, 2)))
eyes = [[], []]
for k in range(34):
    s = rng.uniform(A + 24, HALL1 - 40); sx = rng.choice([-1, 1]); hi = float(room(s)); y = rng.uniform(8.6, 11.0) + 14 * hi * rng.random(); r = rng.uniform(0.28, 0.6); x = sx * (13.2 + 8.0 * hi)
    for e in (-1, 1):
        eyes[k % 2].append(t.put(plate(oval(e * r * 1.5, 0, r, r * 0.6, 8, -e * 18), 0), s, x, y, ry=sx * 62))
for k in (0, 1):
    t.mover(t.part([(glow, mf.concat(eyes[k]), ("#ffd040", "#ff4a20")[k] if not MID else GREEN)], "hold", pivot=(0, 0, 0), world=True, period=8, window=((0, 6.5), (4, 2.5))[k]))

MEDALS = dict(bronze=79.0, silver=71.0, gold=63.5, raceGold=215.5) if MID else dict(bronze=74.0, silver=66.5, gold=59.0, raceGold=201.0)      # seconds, all runs of 22 Dec: gold = strong pilot's best lap - 1 %, silver 1.12 x gold, bronze 1.25 x gold (as on SOUNDHOLE); race: strong pilot + 2 %


def medals():
    """Measured medal times instead of the kit's guess from the lap length."""
    if MEDALS:
        path = os.path.join(t.out, "track.json"); d = json.load(open(path)); m = dict(MEDALS); d["raceGold"] = m.pop("raceGold"); d["medals"] = m; json.dump(d, open(path, "w"), separators=(",", ":"))


_bake = t._bake


def bake_without_shells():
    """The ink shells round the bones would keep every lamp off them."""
    rows = t.items[:]; mine = {id(q) for q in SHELLS}; t.items = [q for q in rows if id(q) not in mine]; _bake(); t.items += [q for q in rows if id(q) in mine]


t._bake = bake_without_shells

if __name__ == "__main__":
    print("  %d triangles before the bake, %d of them in %d bulbs" % (sum(it.mesh.nt for it in t.items), sum(len(b) for b in bulbs) * 8, sum(len(b) for b in bulbs)))
    if "--count" in sys.argv:
        by = {}
        for it in t.items:
            by[it.mat.name] = by.get(it.mat.name, 0) + it.mesh.nt
        print(sorted(by.items(), key=lambda q: -q[1])); sys.exit()
    if "--rules" in sys.argv:                                                # line, clearance and hazards only: no bake, so no lock needed
        t.check(); sys.exit()
    memo = os.path.join(tk.STAGE, t.slug, "look.json")
    if "--look" in sys.argv:                                                 # pictures of the last build: no bake, no lock
        q = json.load(open(memo)); t._still, t.gate_ids, t.gold_ids = q["still"], q["gate"], q["gold"]
        for p, c in zip(t._parts(), q["parts"]):
            p.chunks = c
    else:
        t.plan(); t.roof = 110.844; t.build(129000 if MID else 140000); json.dump(dict(still=t._still, gate=t.gate_ids, gold=t.gold_ids, parts=[p.chunks for p in t._parts()]), open(memo, "w")); medals()
    if "--look" not in sys.argv and "--nocheck" not in sys.argv:
        t.check()
    if "--shots" in sys.argv:
        for s in map(float, sys.argv[sys.argv.index("--shots") + 1].split(",")):
            t.shot("at-%04d" % s, t.off(s, 0, 0.9), t.at(s + 28), 76, s / 46, 960, 600)
    if "--mirrors" in sys.argv:                                              # down the shortcut
        for k, d in enumerate((-26, 14, D0 + 2, D0 + 30, D1 + 4)):
            t.shot("mirrors-%d" % k, HA + hd * d + hu * 0.9 + hr * (0 if k != 3 else 3), HA + hd * (d + 40), 76, 26.0, 960, 600)
    if "--fly" in sys.argv:
        t.fly(28, W=640, H=400)
    if "--over" in sys.argv:
        t.overview(900, 640)
    if "--install" in sys.argv:
        t.install()
