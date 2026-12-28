"""STAR JAR: a stolen star in a bottle. The lap runs through a stellarator (a fusion reactor whose plasma vessel is a twisted loop), round the
star it keeps, down the exhaust into the helium hall, up a cooling tower and home past the wind turbines."""
import json
import math
import os
import sys

import numpy as np

import trackkit as tk
from trackkit import V, mf, moved

t = tk.Track("star-jar", "STAR JAR", song="star_jar", bpm=155, tagline="a stolen star in a bottle", far=1500)
rng = np.random.default_rng(1951)                                            # the year of the first stellarator
YARD, COLD = 0.0, -52.0                                                      # floors: the yard, the helium hall
LINE_Y = 27.0
_part = t.part


def part(meshes, *a, **k):
    """Same as t.part, with all meshes of one material joined (fewer draw calls)."""
    rows, by = [], {}
    for q in meshes or ():
        m = q[1].copy(); m = tk.tinted(m, q[2]) if len(q) > 2 and q[2] is not None else m
        if id(q[0]) not in by:
            by[id(q[0])] = len(rows); rows.append((q[0], []))
        rows[by[id(q[0])]][1].append(m)
    return _part([(a_, mf.concat(ms)) for a_, ms in rows], *a, **k)


t.part = part

# =============================================================================================== the line
pen = t.pen(0, LINE_Y, 0, heading=0)
pen.straight(175, 0).mark("door")                                            # yard, between the coils, to the jaws in the reactor wall
pen.straight(30, 1).arc(95, 62, 10).arc(88, -84, 14).mark("cage")            # the twisted vessel, closed
pen.arc(92, 78, 10).arc(100, -56, 12).mark("cage_end").straight(46, 4)       # the same vessel with its skin off: only coils
ORBIT, TURN, FALL = 80.0, 442.0, -48.0
pen.mark("star"); h = math.radians(pen.h); STAR = V(pen.x + math.cos(h) * ORBIT, pen.y + FALL / 2, pen.z - math.sin(h) * ORBIT)
pen.arc(ORBIT, TURN, FALL).mark("star_end")
pen.straight(50, -4).mark("exhaust").straight(125, -76).mark("exhaust_end")
pen.straight(45, -3).arc(120, 48, 0).mark("cold").straight(130, 0).arc(110, -44, 0).straight(50, 0).mark("tower")
TR, TT = 52.0, 440.0
h = math.radians(pen.h); TOWER = V(pen.x + math.cos(h) * TR, YARD, pen.z - math.sin(h) * TR)
pen.arc(TR, TT, 172).mark("lip")
pen.straight(90, 14).mark("sky").arc(115, 62, 4)
pen.straight(165, -78).mark("wind").straight(50, -5).arc(125, 44, -4).straight(95, 0).arc(125, -58, 3).straight(70, 0).mark("volts")
pen.arc(110, -40, -3).arc(110, 52, -6).straight(60, -4)
pen.go(0, LINE_Y, -215, 0, r=98.0, turns="lsr").mark("yard").straight(215, 0)
pen.pts.pop()
t.line(pen)
S, L = t.s, t.length
print("star", STAR.round(1), "tower", TOWER.round(1))
if "--line" in sys.argv:
    t.plan(); sys.exit()

import star_jar_art as art                                                   # noqa: E402
from star_jar_art import BONE, COPPER, DEEP, ICE, INK, LIME, ORANGE, PINK, ROSE, SKYBLUE, VIOLET, WINE, YELLOW  # noqa: E402
from star_jar_kit import cbox, coil, octa, on, path_bar, pic, pipe_along, plate, ring_skin, sag, shell, struts, two, upright, carve, grid_mesh, mix, facing  # noqa: E402
import star_jar_kit as kit                                                   # noqa: E402

# =============================================================================================== rings, extras
t.gates = [0, 92, 186, 262, 372, 452, 560, 628, 716, 824, 905, 1012, 1090, 1205, 1290, 1375, 1500, 1590, 1668, 1776, 1856, 1950, 2062, 2140, 2255, 2340, 2416, 2500, 2600, 2700, 2790, 2905, 3045, 3130, 3240, 3330, 3440, 3530, 3650, 3745, 3840, 3930]
t.radius(178, 640, 10.6); t.radius(650, 1392, 13.0); t.radius(1393, 1540, 11.0); t.radius(1541, 1880, 12.0); t.radius(1881, 2380, 13.0)
for s, x, y in ((865, 11.0, 0.0), (1546, -17.0, 9.0), (2100, -15.0, 2.0), (2650, 15.0, -10.0), (3285, -18.0, 5.0), (3792, 17.0, 7.0)):
    t.gold(s, x, y)
for s in (410, 1050, 1630, 2300, 2955, 3700):
    t.pedals(s)
t.warp(3864, L - 6); t.warp(2606, 2760)
t.moment(172, "hz_crusher", "INTO THE FURNACE"); t.moment(640, "hz_lightning", "THE STOLEN STAR"); t.moment(1378, "hz_gust", "DOWN THE EXHAUST"); t.moment(1545, "hz_waterfall", "ABSOLUTE ZERO"); t.moment(2372, "hz_gust", "OVER THE TOP"); t.moment(3204, "hz_lightning", "HIGH VOLTAGE")

# =============================================================================================== air, light, materials
SKY = os.path.join(tk.STAGE, t.slug, "sky-%s.png" % art.rev(art.sky))
if not os.path.exists(SKY):
    art.sky(SKY)
t.sky("#c4cc74", "#f2e49a", "#5a3a5a", light=0.80, floor=(0.085, 0.060, 0.085), panorama=SKY); t.fog("#ecd43a", 0.00042); t.sun(232, 40, "#fff0c4", 1.15, glow=0.0); t.racers_light("#c6cc8c", "#c4a878", "#6a486a", 1.0)
t.cell = 520.0; t.exposure = 1.0; t.par = 41.0; t.roof = 170.0


def M(name, gen, **k):
    return t.mat(name, gen, **k, rev=art.rev(gen))


iron = M("iron", art.paint_iron, tile=6.0, relief=0.2); copper = M("copper", art.copper, tile=8.0, relief=0.2); flat = M("flat", art.flat_paint, tile=9.0, size=256, relief=0.0); conc = M("conc", art.concrete, tile=40.0, size=1024, relief=0.2)
yard = M("yard", art.yard, tile=64.0, size=1024, relief=0.0); fields = M("fields", art.fields, tile=90.0, size=1024, relief=0.0); ice = M("ice", art.ice, tile=36.0, size=1024, relief=0.0); lake = M("lake", art.frozen, tile=60.0, size=1024, relief=0.0); tiles = M("tiles", art.vessel, tile=24.0, size=512, relief=0.2)
plasma = M("plasma", art.plasma, kind="glow", tile=30.0, size=1024, relief=0.0, emit=1.2); glass = M("glass", art.glass, tile=100.0, size=1024, relief=0.0)
pics = M("pics", art.pictures, kind="cut", tile=art.PM, size=art.SIZE, relief=0.0); glow = t.mat("glow", kind="glow", emit=1.3); haze = t.mat("haze", kind="beam")
neon = tk.Mat(); neon.name, neon.kind, neon.m, neon.emit = "neon", "glow", pics.m, 0.5
for q in t.mats.values():                                                    # unshaded materials never read roughness or occlusion: leave those maps out (half the memory)
    if q.m.unshaded and q.m.gen:
        q.m.textures = lambda f=q.m.textures: {k: v for k, v in f().items() if k != "orm"}
COUNT, HELPERS = {}, ("paint", "put", "coils", "trestle", "add")


def add(mat, mesh, tint=None, **k):
    n = len(t.items); t.add(mat, mesh, tint=tint, **k); f = sys._getframe(1)
    while f.f_code.co_name in HELPERS:
        f = f.f_back
    for it in t.items[n:]:
        COUNT[id(it)] = f.f_lineno


def paint(mesh, tint=1.0, **k):
    """A picture that keeps its own colors: fluorescent paint."""
    add(pics, mesh, tint, bake=False, **k)


def put(mat, mesh, s, lat=0.0, vert=0.0, tint=None, ry=0.0, rz=0.0, rx=0.0, level=True, **k):
    add(mat, t.put(mesh, s, lat, vert, level=level, rx=rx, ry=ry, rz=rz), tint, **k)


def stand(mesh, x, y, z, yaw=0.0, pitch=0.0):
    """A prop facing -z, turned so that it looks toward azimuth yaw + 180 (yaw 0 looks south)."""
    return moved(mesh, x, y, z, ry=yaw, rx=pitch)


def look_at_line(p, s):
    """The yaw that turns a picture (which faces -z) from p toward the line at s."""
    d = t.at(s) - V(p); return math.degrees(math.atan2(-d[0], -d[2]))


def line_distance(P, s0, s1, step=1.0):
    P = np.asarray(P, float).reshape(-1, 3); Q = t.at(np.arange(s0, s1, step)); d = np.full(len(P), 1e9)
    for q in Q:
        d = np.minimum(d, np.linalg.norm(P - q, axis=1))
    return d


def coils(s, r, seed, col, w=3.4, h=2.2, **k):
    b, rim, wind = coil(r, seed, w, h, **k); put(iron, b, s, tint=col, level=False, refine=False); put(flat, rim, s, tint=INK, level=False, refine=False); put(copper, wind, s, tint="#ffb070", level=False, refine=False)


UPR = V(0, 1, 0)

# =============================================================================================== the ground: the plant's asphalt, solar fields all round
PLANT = [(-120, 240, -420, 180), (240, 420, -240, 120), (-120, 420, 180, 840), (600, 960, 420, 720)]
in_plant = lambda x, z: np.any([(x > a) & (x < b) & (z > c) & (z < d) for a, b, c, d in PLANT], axis=0)  # noqa: E731


def quads(X, Z, y, size, n=1):
    """Flat squares with their middles at X, Z."""
    k = size / 2; P = np.stack([np.stack([X + a * k, np.full(len(X), y), Z + b * k], 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).reshape(-1, 3); i = np.arange(len(X))[:, None] * 4; I = np.concatenate([i + [0, 2, 1], i + [0, 3, 2]]); return facing(mf.Mesh(P, I, np.tile([0, 1.0, 0], (len(P), 1)), P[:, [0, 2]].copy()), (0, 1, 0))


gx, gz = np.meshgrid(np.arange(-1170, 1770, 60.0), np.arange(-1290, 1650, 60.0)); gx, gz = gx.reshape(-1), gz.reshape(-1); k = ~in_plant(gx, gz) & (np.hypot(gx - 300, gz - 180) < 1450); add(fields, quads(gx[k], gz[k], -1.2, 60.0), refine=False)
gx, gz = np.meshgrid(np.arange(-105, 960, 30.0), np.arange(-405, 840, 30.0)); gx, gz = gx.reshape(-1), gz.reshape(-1); k = in_plant(gx, gz); pl = quads(gx[k], gz[k], 0.0, 30.0)
hole = lambda P: (np.hypot(P[:, 0] - TOWER[0], P[:, 2] - TOWER[2]) < 83.0) | (line_distance(P, 1396, 1470) < 14.4)  # noqa: E731
add(yard, carve(pl, hole, 4), refine=False)
kerb = []
for x, z in zip(gx[k], gz[k]):
    for dx, dz in ((30, 0), (-30, 0), (0, 30), (0, -30)):
        if not in_plant(x + dx, z + dz):
            kerb.append((V(x + dx / 2 - dz / 2, 0, z + dz / 2 - dx / 2), V(x + dx / 2 + dz / 2, 0, z + dz / 2 + dx / 2)))
add(pics, mf.concat([upright(a - [0, 1.2, 0], b - [0, 1.2, 0], 3.4, "stripes") for a, b in kerb]), refine=False)

# =============================================================================================== the yard: coils waiting to be fitted, and the furnace face
for s, r, seed, col in ((72, 26.5, 0.4, PINK), (108, 26.0, 2.1, SKYBLUE), (143, 25.5, 3.7, ORANGE), (L - 78, 26.5, 1.2, LIME), (L - 122, 26.5, 4.4, PINK), (L - 166, 26.5, 5.6, ORANGE)):
    coils(s, r, seed, col, 5.0, 3.0, n=52)
FACE = 176.0
sil = [(-46, -1), (46, -1), (46, 30), (41, 30), (41, 46), (34, 46), (34, 58), (22, 58), (22, 66), (-22, 66), (-22, 58), (-34, 58), (-34, 46), (-41, 46), (-41, 30), (-46, 30)]
rim_ = [(15.2 * math.cos(q), LINE_Y + 15.2 * math.sin(q)) for q in np.arange(40) * math.pi / 20]
add(conc, plate(sil, FACE, [rim_], depth=16.0).copy(), "#b06ad0", refine=False); W_ = 67.9; hd = W_ * 700 / 760; y0 = LINE_Y + 0.152 * hd - hd / 2; m = plate([(-W_ / 2, y0), (W_ / 2, y0), (W_ / 2, y0 + hd), (-W_ / 2, y0 + hd)], FACE - 0.5, [[(14.0 * math.cos(q), LINE_Y + 14.0 * math.sin(q)) for q in np.arange(40) * math.pi / 20]]); u0, v0, u1, v1 = art.cell("door"); m.UV = np.stack([u0 + (m.P[:, 0] / W_ + 0.5) * (u1 - u0), v0 + (m.P[:, 1] - y0) / hd * (v1 - v0)], 1).astype(np.float32); paint(m)
for sg in (-1, 1):
    add(iron, mf.cylinder(5.0, 96, 16, True, 3.8).move(sg * 56, 0, 192), "#ff7a3a"); add(flat, mf.concat([mf.cylinder(5.0 - y * 0.0125 + 0.35, 4, 16, False, 5.0 - y * 0.0125 + 0.30).move(sg * 56, y, 192) for y in (20, 44, 68, 88)]), INK, refine=False); paint(moved(two("flame", 13, 24, 0, 12), sg * 56, 95, 192), soft=True)
    paint(stand(pic("poster%d" % (1 + sg), 15, 20.6), sg * 38.4, 13, FACE - 0.4)); paint(stand(pic("gauge", 10, 10), sg * 27, 55, FACE - 0.6))

# =============================================================================================== the vessel: a tube with two helical troughs full of plasma
TWIST = 2 * math.pi / 165.0; V0, V1 = 177.0, 438.0
phi = lambda s: (s - V0) * TWIST + 0.6                                         # noqa: E731
ALPHA = np.concatenate([[-0.62, -0.50, -0.25, 0, 0.25, 0.50, 0.62], np.linspace(0.62, math.pi - 0.62, 8)[1:-1]]); ALPHA = np.concatenate([ALPHA, ALPHA + math.pi])
BORE = np.tile(np.concatenate([[12.9, 15.6, 15.9, 16.0, 15.9, 15.6, 12.9], np.full(6, 12.9)]), 2)


def bore(s):
    a = ALPHA + phi(s); return np.stack([np.cos(a) * BORE, np.sin(a) * BORE], 1)


def ribbon(s, k, r0=13.3, r1=None, half=0.50):
    a = np.linspace(-half, half, 6) + phi(s) + k * math.pi; q = np.stack([np.cos(a), np.sin(a)], 1); return q * r0 if r1 is None else np.concatenate([q * (r1 - 0.6 * (np.linspace(-1, 1, 6) ** 2))[:, None], (q * (r0 + 0.5 * (np.linspace(-1, 1, 6) ** 2))[:, None])[::-1]])


add(tiles, t.loft(V0, V1, bore, step=4.0, inside=True, crease=50), "#ffc8d8", vis=460)
for k in (0, 1):
    add(plasma, t.loft(V0, V1, lambda s, k=k: ribbon(s, k), step=4.0, closed=False), vis=460)
for s in np.arange(V0 + 14, V1 - 5, 22.0):
    put(copper, moved(tk.ring_pipe(13.35, 0.62, 36, 5), 0, 0, 0), s, tint=COPPER, level=False, refine=False)
add(iron, t.loft(V0 + 12, V1, tk.circle(17.4, 20), step=8.0), "#c86adf"); CO = (PINK, LIME, ORANGE, SKYBLUE, YELLOW)
for i, s in enumerate(np.arange(214, V1 - 8, 22.0)):
    coils(s, 19.6, i * 1.7, CO[i % 5], 3.6, 2.4, n=36)
coils(V1, 16.6, 0.3, BONE, 4.0, 6.0, wob=0.0)
t.wall(V0, V1, r=11.9)


def trestle(s, r, half=7.0, tint="#7a4a9a"):
    """Legs under something round the line: two leaning poles and rungs down to the yard."""
    p = t.at(s); f = t.fwd(s) * [1, 0, 1]; f = tk.unit(f); x = np.cross(UPR, f); top, y = p - [0, r, 0], p[1] - r; A, B = [], []
    if y < 3:
        return
    for sg in (-1, 1):
        A.append(top + x * sg * half * 0.6 + [0, 3, 0]); B.append(top * [1, 0, 1] + x * sg * half * 1.5)
    m = max(1, int(y / 12)); P = [[A[i] + (B[i] - A[i]) * j / m for j in range(m + 1)] for i in (0, 1)]; thin = [(P[0][j], P[1][j]) for j in range(1, m)] + [(P[0][j], P[1][j + 1]) for j in range(m)]
    add(iron, struts(A, B, 1.0, 6), tint, refine=False); add(iron, struts([q[0] for q in thin], [q[1] for q in thin], 0.4, 4), tint, refine=False)


for s in range(214, 438, 44):
    trestle(s, 19)

# =============================================================================================== the cage: the same vessel with its skin off
CAGE = np.arange(462, 612, 21.0)
for i, s in enumerate(CAGE):
    coils(s, 17.2, 0.9 + i * 1.7, CO[(i + 2) % 5], 3.6, 2.4, n=44)
    if i % 2 == 0:
        trestle(s, 18.5)
for k in (0, 1):
    add(plasma, t.loft(V1, 640, lambda s, k=k: ribbon(s, k, 13.6, 14.8), step=4.0), soft=True)
q = np.arange(V1, 641, 5.0)
for c, col in ((0, LIME), (1, ICE)):
    for k in (0, 1):
        a = phi(q) + math.pi * k + (1.1 if c else 2.05); add(glow, path_bar(t.off(q, np.cos(a) * 14.6, np.sin(a) * 14.6), 0.16), col, soft=True, refine=False)

# =============================================================================================== the jar and the star
JR, J0, J1 = 112.0, 2.0, 150.0; PORT, OUTLET = (606, 662), (1386, 1440); jar = lambda m: m.move(STAR[0], 0, STAR[2])  # noqa: E731
opening = lambda P: (line_distance(P, *PORT) < 14.9) | (line_distance(P, *OUTLET) < 14.4)  # noqa: E731
FACE_AZ = 205.0                                                              # one face of the glass looks at the start line
for k in range(4):
    g = jar(shell([JR] * 11, np.linspace(J0, J1, 11), FACE_AZ - 45 + 90 * k, FACE_AZ + 45 + 90 * k, 16, u0=0, u1=100, v0=0, v1=100)); add(glass, carve(g, opening, 3), refine=False)
prof = [(JR, J1), (110.5, 156), (105, 162), (96, 166), (90, 168), (90, 174)]; add(iron, jar(shell([p[0] for p in prof], [p[1] for p in prof])), "#7a2f96")
lid = [(97, 172), (99, 173.5), (99, 193), (96, 196), (60, 199), (0.01, 200)]; add(iron, jar(shell([p[0] for p in lid], [p[1] for p in lid])), YELLOW); add(flat, jar(shell([90, 97], [172, 172], inside=False)), INK, refine=False)
a = np.radians(np.arange(0, 360, 7.5)); add(flat, struts(np.stack([STAR[0] + 99.4 * np.sin(a), 0 * a + 175, STAR[2] + 99.4 * np.cos(a)], 1), np.stack([STAR[0] + 99.4 * np.sin(a), 0 * a + 191.5, STAR[2] + 99.4 * np.cos(a)], 1), 0.8, 4), INK, refine=False)
add(copper, carve(jar(shell([JR + 1, JR + 4, JR + 4, JR + 0.5], [-1, -1, 7, 9])), opening, 4), COPPER); add(copper, jar(shell([JR + 0.3, JR + 2, JR + 2, JR + 0.3], [146, 147, 151, 152])), COPPER, refine=False)
# from inside: tinted glass you can see the plant through, copper ribs, long shines
gl = carve(jar(shell([JR - 0.8] * 7, np.linspace(J0, J1, 7), n=48, inside=True)), opening, 3); y = (gl.P[:, 1] - J0) / (J1 - J0); d = np.exp(-((gl.P[:, 1] - STAR[1]) / 38) ** 2); gl.C[:, :3] = np.float32(mix("#4a1a80", "#ff3a8a", d * 0.75)); gl.C[:, 3] = np.float32(0.62 + 0.10 * d); add(haze, gl)
dome = [(JR - 0.8, J1), (109, 156), (104, 161), (92, 166), (0.01, 171)]; add(flat, jar(shell([p[0] for p in dome], [p[1] for p in dome], inside=True)), "#7a2f96")
for k in range(16):
    q = math.radians(FACE_AZ + 45 + 22.5 * k); p = np.stack([np.full(12, STAR[0] + (JR - 1.6) * math.sin(q)), np.linspace(J0, J1, 12), np.full(12, STAR[2] + (JR - 1.6) * math.cos(q))], 1); near = opening(p + 0); ok = [(p[i], p[i + 1]) for i in range(11) if line_distance([(p[i] + (p[i + 1] - p[i]) * u) for u in (0, 0.5, 1)], *PORT).min() > 17 and line_distance([(p[i] + (p[i + 1] - p[i]) * u) for u in (0, 0.5, 1)], *OUTLET).min() > 17]; add(copper, struts([o[0] for o in ok], [o[1] for o in ok], 1.5 if k % 4 == 0 else 0.8, 6), COPPER if k % 4 == 0 else "#ffb03a", refine=False)
    for dq, w, lo, hi in ((5, 1.5, 0.52, 0.93), (8, 0.7, 0.62, 0.90)):
        m = jar(shell([JR - 2.2] * 5, np.linspace(J0 + lo * 148, J0 + hi * 148, 5), math.degrees(q) + dq, math.degrees(q) + dq + w, 1, inside=True)); m.C[:, :3] = np.float32(tk.rgb(BONE)); m.C[:, 3] = 0.75; add(haze, m)
fl = quads(*[q.reshape(-1) for q in np.meshgrid(np.arange(-105, 120, 30.0), np.arange(-105, 120, 30.0))], 0, 30.0); fl = jar(fl); add(iron, carve(fl, lambda P: (np.hypot(P[:, 0] - STAR[0], P[:, 2] - STAR[2]) > JR) | (line_distance(P, *OUTLET) < 14.4), 4).move(0, J0, 0), "#8a3aa0")
for r, col in ((30, YELLOW), (52, PINK), (74, ORANGE), (96, YELLOW)):
    add(plasma, carve(jar(shell([r, r + 3.5], [J0 + 0.3, J0 + 0.3], n=48)), opening, 3), col, refine=False)
for r in PORT, :                                                             # the port: a thick copper sleeve round the line
    add(copper, t.loft(r[0] + 8, r[1] - 8, tk.circle(16.6, 28), step=4), COPPER); add(tiles, t.loft(r[0] + 8, r[1] - 8, tk.circle(14.3, 28), step=4, inside=True)); add(flat, mf.concat([t.put(tk.ring_pipe(15.5, 1.5, 36, 6), s) for s in (r[0] + 8, r[1] - 8)]), YELLOW, refine=False)
SR = 53.0; A0 = math.degrees(math.atan2(*(t.at(S("star") + 20) - STAR)[[0, 2]])); m = mf.sphere(SR, 40, 20); m.UV[:] = np.float32(m.UV / np.maximum(np.abs(m.UV).max(0), 1e-6) * [300, 150]); add(plasma, m.move(*STAR), "#ffc83a")
for k in range(4):                                                           # asleep, woken, furious, howling: they come up in turn as the line goes round
    u0, v0, u1, v1 = art.cell("starface%d" % k); g = np.linspace(-1, 1, 13); X, Y = np.meshgrid(g, g, indexing="ij"); ro = np.radians(44.5) * np.hypot(X, Y); th = np.arctan2(Y, X); a_ = math.radians(A0 + 90 * k); n_, e_ = V(math.sin(a_), 0, math.cos(a_)), V(-math.cos(a_), 0, math.sin(a_))
    D = n_ * np.cos(ro)[..., None] + (e_ * np.cos(th)[..., None] + UPR * np.sin(th)[..., None]) * np.sin(ro)[..., None]; m = mf.Mesh((STAR + D * (SR + 0.8)).reshape(-1, 3), kit.prims._grid_indices(12, 12), D.reshape(-1, 3), np.stack([u0 + (X + 1) / 2 * (u1 - u0), v0 + (Y + 1) / 2 * (v1 - v0)], 2).reshape(-1, 2)); paint(facing(m, None))
cones, tips = [], []
for i in range(230):                                                         # the mane: spikes between the four faces and over the poles
    y = 1 - 2 * (i + 0.5) / 230; q = i * 2.39996; e = math.degrees(math.asin(y)); a_ = (math.degrees(q) - A0) % 90; a_ = min(a_, 90 - a_)
    if (a_ / 45.0) ** 2 + (e / 45.0) ** 2 < 1:
        continue
    d = V(math.sin(q) * math.cos(math.radians(e)), y, math.cos(q) * math.cos(math.radians(e))); h = 11.5 + 3.5 * math.sin(i * 2.7); h = min(h, 9.0) if abs(e) < 40 else h; m = mf.cone(3.6, h, 5, False); m.transform(np.block([[tk.look_rotation(np.cross(d, [0.2, 1.0, 0.1]), d), np.zeros((3, 1))], [np.zeros((1, 3)), np.ones((1, 1))]])); (cones if i % 2 else tips).append(m.move(*(STAR + d * (SR - 0.8))))
add(plasma, mf.concat(cones), "#ffd84a", refine=False, soft=True); add(plasma, mf.concat(tips), "#ff8a3a", refine=False, soft=True)
for i, (s, ra, rb, tilt) in enumerate(((742, 26, 20, 0.2), (800, 24, 24, -0.3), (930, 27, 19, 0.25), (1052, 24, 23, -0.2), (1112, 28, 20, 0.1), (1236, 25, 24, -0.3), (1318, 26, 20, 0.2))):      # loops of plasma that leave the star and come back to it: the line flies through them
    q = np.linspace(0, 2 * math.pi, 41); X = 4 + ra * np.cos(q); Y = rb * np.sin(q) + tilt * X; add(plasma, pipe_along(t.off(np.full(41, s) + 3 * np.sin(2 * q), X, Y), 1.7 + 0.6 * np.cos(q) + 0.25 * np.sin(5 * q), 7, uv=1.6), "#ffe27a" if i % 2 else "#ff9ad0", soft=True, refine=False)


def room(s, side, R_of_y, c, grow=1.0):
    """How far to one side the line may be left before the round wall round c is met."""
    p, r = t.at(s), t.right(s) * side
    for x in np.arange(6, 90, 0.5):
        q = p + r * x
        if math.hypot(q[0] - c[0], q[2] - c[2]) > R_of_y(q[1]) - grow:
            return x
    return 90.0


for s in range(659, 1384, 18):
    e = min(s + 18, 1384); t.wall(s, e, x0=-min(room(q, -1, lambda y: JR, STAR) for q in (s, e)), x1=25.0, y0=-(t.at(e)[1] - J0 - 1.5), y1=J1 - t.at(s)[1])
t.wall(PORT[0] + 8, 658, r=13.2)
t.lamp(STAR, "#ff9a3a", level=0.9, at=80, reach=190)

# =============================================================================================== the exhaust: down through the floor, from hot to cold
E0, E1 = 1387.0, 1523.0; add(tiles, t.loft(E0, E1, tk.circle(13.6, 28), step=5.0, inside=True), vis=420); add(copper, t.loft(E0, 1462, tk.circle(14.6, 28), step=6.0), COPPER); add(flat, t.put(tk.ring_pipe(14.6, 1.2, 36, 6), E0), YELLOW, refine=False)
for i, s in enumerate(np.arange(1404, E1 - 4, 14.0)):
    u = (s - 1400) / (E1 - 1400); put(flat, tk.ring_pipe(13.75, 0.75, 28, 5), s, tint=INK, level=False, refine=False); put(glow, tk.ring_pipe(13.15, 0.26, 28, 4), s + 1.4, tint=mix("#ff3a5a", "#5ad8ff", u), level=False); t.lamp(t.off(s + 6, 0, 8), mix("#ff6a5a", "#7adcff", u), level=0.9, at=8, reach=26)
t.wall(E0, 1528, r=12.4)

# =============================================================================================== the helium hall
C0, C1 = 1522.0, 1926.0; HW, FLOOR, CEIL = 34.0, -66.0, -18.0; TOP = lambda y: 70.0 * np.sqrt(1 + ((np.asarray(y, float) - 95.0) / 157.8) ** 2)  # noqa: E731
N0, N1, NW, NH = 1770.0, 1838.0, 26.0, -28.0                                  # the stage: a niche in the outer wall of the bend


def hall(pts):
    return lambda s: np.array([(x, y - t.at(s)[1]) for x, y in pts], float)


in_tower = lambda P, m=0.0: np.hypot(P[:, 0] - TOWER[0], P[:, 2] - TOWER[2]) < TOP(P[:, 1]) - m  # noqa: E731
clip = lambda m: carve(m, lambda P: in_tower(P, -0.4), 3)                     # noqa: E731
CM = 1838.0; up_ = np.linspace(FLOOR, CEIL, 9); ac = np.linspace(-HW, HW, 13)       # up to CM plain slabs; from there a finer grid, because the round wall cuts it
add(lake, clip(t.loft(C0, C1, hall([(-HW, FLOOR), (HW + NW, FLOOR)]), step=9, closed=False)))
add(ice, t.loft(C0, CM, hall([(-HW, CEIL), (-HW, FLOOR)]), step=9, closed=False)); add(ice, t.loft(C0, CM, hall([(HW, CEIL), (-HW, CEIL)]), step=9, closed=False)); add(ice, t.loft(C0, N0, hall([(HW, FLOOR), (HW, CEIL)]), step=9, closed=False)); add(ice, t.loft(N0, N1, hall([(HW, NH), (HW, CEIL)]), step=9, closed=False), refine=False)
for pts in ([(-HW, y) for y in up_[::-1]], [(x, CEIL) for x in ac[::-1]], [(HW, y) for y in up_]):
    add(ice, clip(t.loft(CM, C1, hall(pts), step=5.5, closed=False)), refine=False)
add(flat, t.loft(N0, N1, hall([(HW + NW, FLOOR), (HW + NW, NH), (HW, NH)]), step=9, closed=False), PINK)
end = plate([(-HW, FLOOR), (HW, FLOOR), (HW, CEIL), (-HW, CEIL)], 0, [[(14.0 * math.cos(q), t.at(C0)[1] + 14.0 * math.sin(q)) for q in np.arange(32) * math.pi / 16]], front=1)
m = np.eye(4); m[:3, :3] = t.frame(C0, True); m[:3, 3] = t.at(C0) * [1, 0, 1]; add(ice, end.transform(m)); put(copper, tk.ring_pipe(14.9, 1.4, 32, 6), C0 + 1, tint=COPPER, level=False)
for s0, face_ in ((N0, 1), (N1, -1)):
    w = plate([(HW, FLOOR), (HW + NW, FLOOR), (HW + NW, NH), (HW, NH)], 0, front=face_); m = np.eye(4); m[:3, :3] = t.frame(s0, True); m[:3, 3] = t.at(s0) * [1, 0, 1]; add(flat, w.transform(m), ROSE)
for s in np.arange(C0 + 16, 1846, 22.0):                                     # icicles along the ceiling, ribs, cold lamps
    for j, x in enumerate((-22.0, 0.0, 22.0)):                                # a third of the picture each, three times as big
        w, h = 20.0, 11.0; m = pic("icicles", w, h, 0, -h / 2); u0, v0, u1, v1 = art.cell("icicles"); m.UV = np.float32(np.stack([u0 + (u1 - u0) * ((m.P[:, 0] / w + 0.5) / 3 + ((j + int(s)) % 3) / 3.0), m.UV[:, 1]], 1)); paint(t.put(m, s + (x != 0) * 9, x, CEIL - t.at(s)[1] + 0.2, level=True), soft=True)
    t.lamp(t.off(s, 0, 24), "#bfeaff", level=1.0, at=26, reach=80)
for s in np.arange(C0 + 26, 1840, 44.0):
    y = t.at(s)[1]; b = [(-HW + 0.9, FLOOR - y), (-HW + 0.9, CEIL - y - 0.9), (HW - 0.9, CEIL - y - 0.9), (HW - 0.9, FLOOR - y)]; add(copper, struts([t.off(s, *b[i]) for i in range(3)], [t.off(s, *b[i + 1]) for i in range(3)], 1.1, 6), COPPER, refine=False) if not N0 < s < N1 else None
t.wall(1529, 1660, x0=-HW + 1, x1=HW - 1, y0=FLOOR + 1 + 53, y1=33); t.wall(1660, 1884, x0=-HW + 1, x1=HW - 1, y0=FLOOR + 1 + 53, y1=33)
STG = 1806.0; back = look_at_line(t.off(STG, HW + 14, -10), 1700)             # the band
for name, ds, x, h in (("penguin2", 13, 17, 19), ("penguin0", 0, 11, 22), ("penguin1", -13, 14, 19)):
    p = t.off(STG + ds, HW + x); paint(stand(pic(name, h * 250 / 325, h, 0, h / 2), p[0], FLOOR + 4, p[2], look_at_line(p, 1705)), 1.1)
add(iron, t.loft(N0 + 1, N1 - 1, hall([(HW + 4, FLOOR), (HW + NW, FLOOR), (HW + NW, FLOOR + 4), (HW + 4, FLOOR + 4)]), step=9), "#ffb03a", refine=False)
for ds in (-27, 27):
    for y in (4, 13, 22):
        put(iron, cbox(9, 8.4, 9), STG + ds, HW + 9, FLOOR + y + 4.4 - t.at(STG)[1], "#3a2a5a", ry=0, refine=False)
        for z in (-1, 1):
            put(flat, moved(mf.cylinder(3.2, 0.4, 16), 0, 0, 0, rz=90), STG + ds, HW + 4.4, FLOOR + y + 4.4 - t.at(STG)[1], ICE, refine=False)
for k in range(5):
    p = t.off(STG - 24 + 12 * k, HW + 8, 0); t.lamp(V(p[0], NH - 2, p[2]), (PINK, YELLOW, LIME, YELLOW, PINK)[k], level=1.3, at=14, reach=44)

# =============================================================================================== the cooling tower
Y_ = np.concatenate([np.linspace(FLOOR, 0, 7), np.linspace(12, 108, 9)]); RIM = 108.0; tw = lambda m: m.move(TOWER[0], 0, TOWER[2])  # noqa: E731
door_ = lambda P: np.array([(FLOOR - 1 < p[1] < CEIL) for p in P]) & (np.abs(lat_of(P)) < HW) & (P[:, 0] < TOWER[0] - 4)  # noqa: E731


def lat_of(P):
    """Sideways distance from the hall's middle line, for points near the tower's doorway."""
    q = np.arange(1815, 1940, 1.0); Q, Rr, Ff = t.at(q), t.right(q), t.fwd(q); d = np.stack([np.hypot(P[:, 0] - a[0], P[:, 2] - a[2]) for a in Q]); i = d.argmin(0); e = P - Q[i]; k = np.abs((e * Ff[i]).sum(1)) < 6; return np.where(k, (e * Rr[i]).sum(1), 1e3)


add(conc, carve(tw(shell(TOP(Y_), Y_, n=72, inside=True)), door_, 4), "#e8c8f4")
seam = []                                                                    # a copper frame where the hall meets the round wall
for x, y in [(-HW, y) for y in np.linspace(FLOOR, CEIL, 9)] + [(x, CEIL) for x in np.linspace(-HW, HW, 13)[1:-1]] + [(HW, y) for y in np.linspace(CEIL, FLOOR, 9)]:
    for q in np.arange(1800, 1935, 0.5):
        p = t.off(q, x, y - t.at(q)[1])
        if math.hypot(p[0] - TOWER[0], p[2] - TOWER[2]) < TOP(p[1]):
            break
    seam.append(p)
for i, j in ((0, 9), (8, 21), (20, len(seam))):                               # three straight runs: one pipe through the corners pinches itself
    add(copper, pipe_along(seam[i:j], 2.3, 8), COPPER, refine=False)
add(flat, octa([seam[8], seam[20]], 5.4), YELLOW, refine=False)
YO = np.linspace(-1, RIM, 15); BANDS = [(0, 7, "#e8c8f0"), (7, 9, ORANGE), (9, 11, BONE), (11, 12, ORANGE), (12, 14, BONE)]
add(conc, tw(shell(TOP(YO) + 1.6, YO, n=64)), "#f0c8e0"); add(iron, tw(shell([TOP(RIM), TOP(RIM), TOP(RIM) + 3, TOP(RIM) + 3], [RIM - 1, RIM + 2, RIM + 2, RIM - 4])), ORANGE, refine=False)
for y0, y1, col in ((66, 74, ORANGE), (84, 92, ORANGE)):
    add(iron, tw(shell(TOP([y0, y1]) + 2.0, [y0, y1], n=64)), col, refine=False)
u0, v0, u1, v1 = art.cell("skull"); y = np.linspace(4, 82, 9); hw_ = 78 * 420 / 520 / 2 / 76
for azm in (228.0, 48.0):
    paint(tw(shell(TOP(y) + 2.6, y, azm - math.degrees(hw_), azm + math.degrees(hw_), 14, u0=u0, u1=u1, v0=v0, v1=v1)))
add(lake, tw(mf.disc(TOP(FLOOR) + 1, 48).move(0, FLOOR + 0.02, 0)), refine=False); d = t.items[-1].mesh; d.UV[:] = d.P[:, [0, 2]]
q = np.arange(1940, 2392, 6.0); P = t.at(q); a = np.arctan2(P[:, 0] - TOWER[0], P[:, 2] - TOWER[2])                     # a lit gutter winds up the wall beside the line
for dy, col, w in ((-9.0, PINK, 0.8), (9.0, LIME, 0.5)):
    y = np.minimum(P[:, 1] + dy, RIM - 1); r = TOP(y) - 1.4; add(glow, pipe_along(np.stack([TOWER[0] + r * np.sin(a), y, TOWER[2] + r * np.cos(a)], 1), w, 5), col, refine=False); add(glow, octa([(TOWER[0] + r[i] * math.sin(a[i]), y[i], TOWER[2] + r[i] * math.cos(a[i])) for i in (0, -1)], w * 2.2), col, refine=False)
for i, s in enumerate(np.arange(1952, 2390, 37.0)):
    p = t.at(s); a_ = math.degrees(math.atan2(p[0] - TOWER[0], p[2] - TOWER[2])); u0, v0, u1, v1 = art.cell("chevrons"); h = 9.0; w = math.degrees(18.0 / TOP(p[1])); g = np.linspace(-w / 2, w / 2, 7); ys = np.array([-h / 2, h / 2]); r = lambda y: TOP(y) - 1.0  # noqa: E731
    G = np.stack([[(TOWER[0] + r(p[1] + dy + 0.42 * x * 1.2) * math.sin(math.radians(a_ + x)), p[1] + dy + 0.42 * x * 1.2, TOWER[2] + r(p[1] + dy + 0.42 * x * 1.2) * math.cos(math.radians(a_ + x))) for x in g] for dy in ys]); uv = np.array([[(u0 + (u1 - u0) * (j / 6), v0 + (v1 - v0) * i_) for j in range(7)] for i_ in (0, 1)]).reshape(-1, 2); paint(facing(grid_mesh(G, uv=uv), None))
    t.lamp(t.off(s, 0, 4), "#ffd8f0", level=0.85, at=18, reach=60)
CR = 11.0; add(copper, tw(mf.cylinder(CR, 150, 20, True, CR * 0.8).move(0, FLOOR, 0)), COPPER)
for i, y in enumerate(np.arange(-52, 80, 17.0)):                              # the riser: collars and big painted valve wheels
    r = CR * (1 - 0.2 * (y - FLOOR) / 150); add(flat, tw(mf.cylinder(r + 1.6, 3.0, 20).move(0, y, 0)), (INK, YELLOW)[i % 2], refine=False)
    for k in range(3):
        a_ = 120 * k + 40 * i; paint(tw(moved(pic("hub%d" % ((i + k) % 3), 11, 11), 0, y + 9, -(r + 1.8)).copy().rotate(0, a_, 0)))
add(iron, tw(mf.cylinder(5, 8, 16, True, 14).move(0, FLOOR + 150, 0)), YELLOW)
for s in range(1885, 2316, 12):
    e = s + 12; low = min(t.at(s)[1], t.at(e)[1]); t.wall(s, e, x0=-min(room(q, -1, TOP, TOWER) for q in (s, e)), x1=min(38.0, min(room(q, 1, TOP, TOWER) for q in (s, e))), **(dict(y0=FLOOR + 1 - low) if low < -10 else {}))

# the painted climb: a wide printed band winds up the tower's wall under the line
q = np.arange(1940, 2388, 8.0); P = t.at(q); a = np.arctan2(P[:, 0] - TOWER[0], P[:, 2] - TOWER[2])
for lo, hi, col in ((-26, -12, VIOLET), (-12, -9.5, INK), (12, 14, INK), (14, 28, "#d0407a")):
    rows = [np.clip(P[:, 1] + h, FLOOR + 0.5, RIM - 1.5) for h in (lo, (lo + hi) / 2, hi)]; G = np.stack([np.stack([TOWER[0] + (TOP(y) - 0.7) * np.sin(a), y, TOWER[2] + (TOP(y) - 0.7) * np.cos(a)], 1) for y in rows], 1); m = grid_mesh(G); add(flat, facing(m if ((m.N * (G.reshape(-1, 3) - TOWER) * [1, 0, 1]).sum() < 0) else m.flip() or m, None), col, vis=520)

# =============================================================================================== hazards
def lash(s, side, base, reach_, mesh, v=4.0, r=4.3, period=8, length=52.0, extra=()):
    """Two arms that shoot across the line in turn, one high, one low. side: where they come from; base: how far out their tips rest."""
    out = []
    for k in (0, 1):
        out.append(t.part([(q[0], q[1], q[2]) for q in mesh(side, k)], "shoot", s, side * base, (v, -v)[k], level=True, slide=(-side, 0, 0), d0=0.0, d1=base + reach_, period=period, phase=(0, period / 2)[k], shapes=[tk.capsule((side * r, 0, 0), (side * length, 0, 0), r)]))
    return out


turn3 = lambda m, q: m.rotate(0, 0, q)                                         # noqa: E731


def tongue(side, rs, n=9):
    """A lumpy arm along x whose tip is at x = 0: radii rs = [(distance from the tip, radius)]."""
    q = np.array(rs, float); a = np.arange(n) * 2 * math.pi / n; return ring_skin(np.stack([np.stack([np.full(n, side * x), r * np.cos(a), r * np.sin(a)], 1) for x, r in q]), 70.0, 1.5)


FL = [(0, 0.05), (1.2, 2.6), (4, 4.3), (8, 4.5), (13, 3.4), (18, 4.2), (24, 3.2), (31, 4.4), (40, 3.6), (52, 5.5)]
flare = lambda side, k: [(plasma, tongue(side, FL), "#ffe27a" if k else "#ff9ad0"), (neon, pic("hub1" if k else "hub0", 9.0, 9.0).move(side * 4.8, 0, -4.7), 1.15)]  # noqa: E731
for i, s in enumerate((770, 960, 1150)):
    t.hazard("SOLAR FLARE", s, lash(s, 1, 35.0, 11.0, flare), sound="hz_lightning", reach=5, cue="hz_gust", cue_beat=0.0)
ST = [(0, 0.05), (1.0, 2.4), (3.5, 4.2), (7, 3.6), (11, 4.4), (16, 3.2), (22, 4.0), (30, 3.6), (38, 2.8), (46, 2.4), (52, 2.0), (52.2, 0.05)]
steam = lambda side, k: [(glow, tongue(side, ST), "#dcecf4"), (glow, tongue(side, [(x + 0.8, r * 0.93) for x, r in ST[1:]]).move(0, -0.9, -0.3), "#7ac4e4"), (neon, pic("hub2", 7.0, 7.0).move(side * 4.6, 0, -4.4), 1.1)]  # noqa: E731
for s in (2008, 2200):
    t.hazard("STEAM VALVE", s, lash(s, 1, 41.0, 10.0, steam, v=4.6, length=52.0), sound="hz_waterfall", reach=5, cue="hz_gust", cue_beat=0.0)
    nose = TR - CR * (1 - 0.2 * (t.at(s)[1] - FLOOR) / 150) - 3.5             # the muzzles stand clear of the riser, on the pilot's side
    for v in (4.6, -4.6):
        back = TR + float(TOP(t.at(s)[1] + v)) + 1.0; put(iron, moved(mf.cylinder(4.9, back - nose, 14, True), rz=-90), s, nose + 0.6, v, "#b060e0", refine=False); put(iron, moved(mf.cylinder(5.2, 2.4, 14, True), rz=-90), s, nose, v, YELLOW, refine=False)
        put(flat, mf.concat([moved(mf.cylinder(5.05, 1.0, 14, True), rz=-90).move(x, 0, 0) for x in (66, 71, 76)] + [moved(mf.cylinder(4.5, 0.3, 14, True), rz=-90).move(nose - 0.15, 0, 0)]), s, 0, v, INK, refine=False)
        print("  steam cannon at %d: muzzle %.1f, wall %.1f" % (s, nose, back))

bl = [(glow, struts([(0, sg * 2.0, 0)], [(0, sg * 11.6, 0)], 0.75, 6), YELLOW) for sg in (-1, 1)] + [(flat, struts([(0, sg * 2.0, z)], [(0, sg * 11.6, z)], 0.5, 4), INK) for sg in (-1, 1) for z in (-0.8, 0.8)] + [(iron, moved(mf.cylinder(2.3, 1.6, 14), 0, 0, -0.8, rx=90), PINK), (neon, pic("warning0", 3.4, 3.2).move(0, 0, -1.0), 1.0)]
t.hazard("PROBE ARM", 318, t.part(bl, "spin", 318, a1=30.0, shapes=[tk.capsule((0, -11.4, 0), (0, 11.4, 0), 1.0), tk.capsule((0, 0, -0.8), (0, 0, 0.8), 1.8)]), sound="hz_reel", reach=3)


def jaw(sg):
    """Half a gate with teeth, like the furnace's mouth."""
    n = 7; H = 15.5; zig = [p for i in range(n) for p in ((0.0, -H + (i + 0.0) * 2 * H / n), (-3.2, -H + (i + 0.5) * 2 * H / n))] + [(0.0, H)]; W = 11.0
    gum = plate([(sg * x, y) for x, y in [(0.0, -H), (W, -H), (W, H), (0.0, H)]], -0.9, depth=1.8); tooth = plate([(sg * x, y) for x, y in zig + [(1.2, H), (1.2, -H)]], -1.0, depth=2.0)
    back = mf.concat([gum, moved(gum, ry=180, z=0).copy()]) if False else gum
    return [(flat, back, PINK), (flat, tooth, tk.rgb(BONE) * 1.15), (flat, struts([(sg * W, -H, 0)], [(sg * W, H, 0)], 1.4, 6), INK), (neon, pic("hub1", 8, 8).move(sg * 6.0, 0, -1.3), 1.1)]


JW = 506.0
t.hazard("COIL JAWS", JW, [t.part(jaw(sg), "pump", JW, sg * 15.0, 0, slide=(-sg, 0, 0), d0=0.0, d1=12.0, period=8, shapes=[tk.box((sg * 4.4, 0, 0), (7.4, 15.4, 0.9))]) for sg in (-1, 1)], sound="hz_crusher", reach=2, cue="hz_crusher", cue_beat=0.0)

EF = 1452.0; fb = [turn3(pic("stripes", 10.4, 3.0, 7.0, 0), q) for q in (87, 207, 327)]
t.hazard("EXHAUST FAN", EF, t.part([(neon, mf.concat(fb), 1.1), (glow, struts([(2.0 * math.sin(q), 2.0 * math.cos(q), 0.6) for q in np.radians((3, 123, 243))], [(12.0 * math.sin(q), 12.0 * math.cos(q), 0.6) for q in np.radians((3, 123, 243))], 0.5, 4), ORANGE), (iron, moved(mf.cylinder(2.7, 3.0, 16), 0, 0, -1.5, rx=90), INK), (neon, pic("hub1", 5.6, 5.6).move(0, 0, -1.7), 1.15)], "spin", EF, a1=22.5, shapes=[tk.capsule((0, 0, -1), (0, 0, 1), 2.4)] + [tk.capsule((2.2 * math.sin(q), 2.2 * math.cos(q), 0), (11.4 * math.sin(q), 11.4 * math.cos(q), 0), 1.2) for q in np.radians((3, 123, 243))]), sound="hz_shredder", reach=3)

PI = 1722.0
def piston(sg, up):
    b = mf.cylinder(4.1, 36, 16); b = b.move(0, 0, 0) if up else moved(b, rx=180); face_ = pic("hub0" if up else "hub1", 6.6, 6.6).move(0, 8.0 * (1 if up else -1), -4.25); return [(ice, b, "#ffffff"), (flat, moved(mf.cylinder(4.7, 2.6, 16), 0, 0 if up else -2.6, 0), PINK), (flat, mf.concat([moved(mf.cylinder(4.35, 1.0, 16), 0, (y if up else -y - 1.0), 0) for y in (14, 22, 30)]), INK), (neon, face_, 1.1)]  # noqa: E702


t.hazard("ICE PISTONS", PI, [t.part(piston(-1, True), "pump", PI, -3.7, 0, level=True, slide=(0, 1, 0), d0=33.5, d1=-8.5, period=8, phase=0, shapes=[tk.capsule((0, 4, 0), (0, 32, 0), 4.1)]), t.part(piston(1, True), "pump", PI, 3.7, 0, level=True, slide=(0, 1, 0), d0=33.5, d1=-8.5, period=8, phase=4, shapes=[tk.capsule((0, 4, 0), (0, 32, 0), 4.1)])], sound="hz_crusher", reach=5, cue="hz_crusher", cue_beat=0.0)


# =============================================================================================== wind
def blades(R, n=3):
    out, tip = [], []
    for k in range(n):
        out.append(moved(plate([(-1.1, 1.5), (1.1, 1.5), (2.3, R * 0.22), (1.0, R * 0.78), (-0.7, R * 0.78)], -0.35, depth=0.7), rz=360 / n * k)); tip.append(moved(plate([(-0.7, R * 0.78), (1.0, R * 0.78), (0.35, R), (-0.35, R)], -0.35, depth=0.7), rz=360 / n * k))
    back = [moved(facing(plate([(-1.1, 1.5), (1.1, 1.5), (2.3, R * 0.22), (1.0, R * 0.78), (0.35, R), (-0.35, R), (-0.7, R * 0.78)], 0.36, front=1), (0, 0, 1)), rz=360 / n * k) for k in range(n)]
    return mf.concat(out), mf.concat(tip), mf.concat(back)


def turbine(s, lat, vert, R, face_, spin, phase=0.0, danger=True, col="#e8dcff"):
    hub = t.off(s, lat, vert); X = t.frame(s, True); b, tip, back = blades(R); foot = V(hub[0], 0, hub[2]) + X @ V(0, 0, 5.0); hh = hub[1]
    add(iron, mf.cylinder(2.9, hh, 14, False, 1.7).move(*(foot - [0, 1, 0])), col, refine=False); add(flat, mf.concat([mf.cylinder(2.9 - 1.2 * y / hh + 0.15, 2.4, 14, False, 2.9 - 1.2 * (y + 2.4) / hh + 0.15).move(*(foot + [0, y - 1, 0])) for y in (hh * 0.25, hh * 0.5, hh * 0.75)]), PINK, refine=False); add(iron, moved(cbox(4.6, 4.6, 9.5, 0.8)).transform(np.block([[X, (hub + X @ V(0, 0, 5.6)).reshape(3, 1)], [np.zeros((1, 3)), np.ones((1, 1))]])), ORANGE, refine=False)
    p = t.part([(flat, b, tk.rgb(BONE) * 1.1), (flat, back, "#c8b8d8"), (flat, tip, ORANGE), (flat, moved(mf.cylinder(3.4, 1.8, 16), 0, 0, -1.0, rx=90), INK), (neon, pic(face_, 8.4, 8.4).move(0, 0, -1.25), 1.1)], "spin", s, lat, vert, level=True, a1=spin, phase=phase, shapes=[tk.capsule((3 * math.sin(q), 3 * math.cos(q), 0), ((R - 1) * math.sin(q), (R - 1) * math.cos(q), 0), 1.2) for q in np.radians((0, 120, 240))] + [tk.capsule((0, 0, -0.5), (0, 0, 0.5), 3.2)] if danger else ())
    if danger:
        t.hazard("WIND TURBINE", s, p, sound="hz_wheel", reach=3)
    else:
        t.mover(p)


turbine(2850, 17.0, 2.0, 27.0, "hub2", 22.5); turbine(2990, -17.0, 1.0, 27.0, "hub0", -22.5, 2.0); turbine(3185, 16.5, -2.0, 27.0, "hub1", 30.0)
for s, lat, vert, R, f_ in ((2640, 62, -34, 30, "hub2"), (2715, -58, 4, 30, "hub1"), (2915, 62, 14, 30, "hub1"), (2905, -66, 18, 32, "hub2"), (3075, 56, 20, 30, "hub0"), (3110, -52, 12, 28, "hub2")):
    turbine(s, lat, vert, R, f_, 11.25 if lat > 0 else -11.25, s * 0.1, danger=False)
for i, (s, lat, h) in enumerate(((2560, 38, 78), (2590, -44, 86), (2622, 34, 74), (2668, -36, 72), (2690, 36, 60), (2735, 30, 50), (2752, -30, 54), (2795, -33, 48), (2812, 34, 52), (2872, -30, 60), (2935, 30, 56), (2962, 40, 66), (3020, -36, 64), (3030, 30, 50), (3088, -28, 46), (3140, 32, 62), (3160, -34, 58), (3215, -30, 52))):
    p = t.off(s, lat, 0) * [1, 0, 1]; paint(stand(two("sunflower", h * 220 / 390, h, 0, h / 2 - 1.2, 0.6), p[0], 0, p[2], look_at_line(p, s - 110)))
for x0_, z0_, n_x, n_z in ((560, 130, 5, 6), (450, 250, 6, 3), (700, 180, 4, 5)):     # rows of tilted panels under the wind farm
    P, I, U = [], [], []
    for i in range(n_x):
        for j in range(n_z):
            x, z = x0_ + i * 26, z0_ + j * 16; b = len(P); P += [(x, 1.5, z), (x + 22, 1.5, z), (x + 22, 8, z + 8), (x, 8, z + 8)]; I += [(b, b + 1, b + 2), (b, b + 2, b + 3)]; U += [(0, 0), (22, 0), (22, 10), (0, 10)]
    if all(True for _ in P):
        m = mf.Mesh(P, I, np.tile(tk.unit(V(0, 1, -0.8)), (len(P), 1)), U); add(fields, facing(m, (0, 1, -0.8)), "#ffffff", refine=False); m = m.copy(); m.move(0, -0.2, 0); add(flat, facing(m, (0, -1, 0.8)), VIOLET, refine=False)

# =============================================================================================== high voltage
def tesla(p, h, r=5.6, col=PINK):
    """A coil with a doughnut on top: the thing that throws the sparks. p: middle of the doughnut."""
    x, _, z = p; y = p[1]; add(iron, mf.lathe([(7.0, 0), (6.4, 5), (3.6, 7), (3.2, y - 3)], 16).move(x, 0, z), col, refine=False); add(copper, mf.cylinder(3.75, y - 16, 14, False).move(x, 9, z), "#ffb070", refine=False); add(flat, mf.concat([mf.cylinder(4.3, 1.0, 14).move(x, q, z) for q in (8, y - 7)]), INK, refine=False)
    add(iron, mf.torus(r, 2.5, 20, 8).move(x, y, z), YELLOW, refine=False); add(flat, mf.torus(r, 2.62, 20, 4).scale(1.0, 0.16, 1.0).move(x, y, z) if False else mf.cylinder(r, 0.8, 16).move(x, y - 0.4, z), INK, refine=False); add(glow, octa([(x, y, z)], 3.4), "#d8f4ff", refine=False)


def spark(a, b, seed, n=9, amp=2.6, w=0.55):
    r = np.random.default_rng(seed); a, b = V(a), V(b); u = np.linspace(0, 1, n + 1)[:, None]; P = a + (b - a) * u; P[1:-1] += r.uniform(-amp, amp, (n - 1, 3)) * [0.4, 1, 0.5]; return pipe_along(P, w * np.r_[0.35, np.full(n - 1, 0.8), 0.35], 4)


for i, s in enumerate((3385, 3590)):
    X = 24.0
    for sg in (-1, 1):
        tesla(t.off(s, sg * X, 0), 0, col=(PINK, SKYBLUE)[(i + (sg > 0)) % 2])
    A, B = (-X + 6, 0, 0), (X - 6, 0, 0); bolt_ = lambda k, w: mf.concat([spark(A, B, 10 * i + k, w=w), spark(A, B, 10 * i + k + 1, w=w * 0.6), spark(A, B, 10 * i + k + 2, w=w * 0.45, amp=4.0)])  # noqa: E731
    row = [t.part([(glow, bolt_(q, 0.6), "#e8f8ff"), (glow, bolt_(q + 3, 0.34), SKYBLUE)], "hold", s, level=True, period=4, window=(q * 0.45, q * 0.45 + 0.45)) for q in range(4)] + [t.part((), "hold", s, level=True, period=4, window=(0, 1.8), shapes=[tk.box((0, 0, 0), (X - 6, 2.7, 1.0))])]
    row += [t.part([(glow, mf.concat([spark((sg * (X - 6), 0, 0), (sg * (X - 14), 2 * sg, 0), 50 + i, 4, 1.6, 0.25) for sg in (-1, 1)]), SKYBLUE)], "hold", s, level=True, period=4, window=(3.0, 4.0))]
    t.hazard("SPARK GAP", s, row, sound="hz_lightning", reach=2, cue="hz_lightning", cue_beat=0.0)
TOPS = []


def giant(s, lat, H, face_, col):
    """A pylon with a head: steel legs, arms out, a wire in each fist."""
    p = t.off(s, lat, 0) * [1, 0, 1]; yaw = look_at_line(p, s - 90); m = tk.rot_euler(0, yaw, 0).copy(); m[:3, 3] = p; w = lambda *q: on(m, *q); A, B, r = [], [], []  # noqa: E731,E702
    def rod(a, b, k):
        A.append(w(*a)); B.append(w(*b)); r.append(k)
    hip, sh, hd_ = H * 0.46, H * 0.76, H * 0.90
    for sg in (-1, 1):
        for z in (-2.2, 2.2):
            rod((sg * H * 0.20, 0, z), (sg * 3.2, hip, z), 0.62); rod((sg * H * 0.20 - sg * 4.5, 0, z), (sg * 1.0, hip, z), 0.5); rod((sg * 3.2, hip, z), (sg * 6.0, sh, z), 0.62); rod((sg * 6.0, sh, z), (sg * H * 0.36, sh + 1.0, 0), 0.5); rod((sg * 5.0, sh - 6, z), (sg * H * 0.36, sh + 1.0, 0), 0.4); rod((sg * 3.2, hip, z), (-sg * 6.0, sh, z), 0.36)
            for k in range(4):
                u = k / 4; rod((sg * (H * 0.20 + (3.2 - H * 0.20) * u), hip * u, z), (sg * (H * 0.20 - 4.5 + (1.0 - H * 0.20 + 4.5) * (u + 0.25)), hip * (u + 0.25), z), 0.3)
    rod((-6, sh, 0), (6, sh, 0), 0.8); rod((-3.2, hip, 0), (3.2, hip, 0), 0.8); rod((0, sh, 0), (0, hd_, 0), 1.0)
    add(iron, struts(A, B, r, 4), col, refine=False); f = 15.0; paint(moved(two(face_, f, f, 0, 0, 1.0), 0, hd_ + 2, 0).transform(m)); sp = [moved(mf.cone(1.5, 7.5, 4, False), 0, f / 2 - 0.6, 0, rz=q) for q in (-50, -25, 0, 25, 50)]; add(flat, mf.concat([q.move(0, hd_ + 2, 0) for q in sp]).transform(m), (LIME, ORANGE, SKYBLUE)[int(s) % 3], refine=False)
    fists = [w(sg * H * 0.36, sh - 4, 0) for sg in (-1, 1)]; add(flat, struts([w(sg * H * 0.36, sh + 1, 0) for sg in (-1, 1)], fists, 0.9, 6), LIME, refine=False); TOPS.append(fists)


for i, (s, lat, H) in enumerate(((3222, 50, 78), (3222, -52, 74), (3310, 54, 80), (3310, -56, 78), (3470, 50, 74), (3470, -50, 76), (3545, 52, 70), (3545, -54, 74))):
    giant(s, lat, H, "hub%d" % (i % 3), ("#ff5a9a", "#6ad0ff", "#ffb03a", "#b060e0")[i % 4])
for i in range(len(TOPS) - 2):
    if True:
        a, b = TOPS[i], TOPS[i + 2]; da = [np.linalg.norm(a[0] - b[0]) + np.linalg.norm(a[1] - b[1]), np.linalg.norm(a[0] - b[1]) + np.linalg.norm(a[1] - b[0])]; b = b if da[0] < da[1] else b[::-1]
        for k in (0, 1):
            add(flat, path_bar(sag(a[k], b[k], 9, 8), 0.22), INK, refine=False)

# =============================================================================================== the battery park, the stands, the sheds
def battery(x, z, r, h, col, face_=None, yaw=0.0):
    add(iron, mf.cylinder(r, h * 0.70, 18, False).move(x, 0, z), INK if col != INK else VIOLET, refine=False); add(iron, mf.cylinder(r, h * 0.30, 18, False).move(x, h * 0.70, z), COPPER, refine=False); add(copper, mf.lathe([(r, h), (r * 0.96, h + 0.8), (r * 0.42, h + 0.8), (r * 0.42, h + 4.2), (0.01, h + 4.3)], 18).move(x, 0, z), "#ffd0a0", refine=False); add(iron, mf.cylinder(r + 0.25, h * 0.46, 18, False).move(x, h * 0.12, z), col, refine=False)
    if face_:
        paint(stand(pic(face_, r * 1.25, r * 1.25), x, h * 0.36, z).move(-x, 0, -z).move(0, 0, -r - 0.5).rotate(0, yaw, 0).move(x, 0, z))


k = 0
for s in np.arange(3628, 3868, 26.0):
    for sg in (-1, 1):
        lat = sg * (31 + 13 * ((k * 7) % 3) / 2); p = t.off(s + 5 * sg, lat, 0); h = t.at(s)[1] + (6, -6, 14, 0)[k % 4]; battery(p[0], p[2], 8.0 + (k % 3), h, (LIME, PINK, SKYBLUE, YELLOW, ORANGE)[k % 5], ("hub2", "warning1", "hub0", "hub1")[k % 4], look_at_line(p, s - 70)); k += 1
for a_, b_, sides in ((76, 166, (-1, 1)), (L - 188, L - 196, ())):
    for sg in sides:
        for r_, (lat, y) in enumerate(((36, 6.0), (43, 11.0), (50, 16.0))):
            A, B = t.off(a_, sg * lat, 0) * [1, 0, 1], t.off(b_, sg * lat, 0) * [1, 0, 1]; paint(upright(A + [0, y, 0], B + [0, y, 0], 9.0, "crowd", 2), vis=700); m = cbox(6.8, 0, 0) if False else mf.box(6.8, y + 0.4, b_ - a_); put(flat, m, (a_ + b_) / 2, sg * lat, -LINE_Y, (VIOLET, WINE, VIOLET)[r_], refine=False)


def shed(x, z, w, d, h, col, yaw=0.0):
    """A hall with a saw-tooth roof and lit windows."""
    m = tk.rot_euler(0, yaw, 0).copy(); m[:3, 3] = (x, 0, z); teeth_ = max(1, int(w / 16)); prof = [(-w / 2, 0), (w / 2, 0), (w / 2, h)] + [p for i in range(teeth_) for p in ((w / 2 - (i + 0.0) * w / teeth_, h + 7), (w / 2 - (i + 1) * w / teeth_, h))]; box_ = [plate(prof, sg * d / 2, front=sg) for sg in (-1, 1)] + [mf.extrude_xy(prof, d, (), z0=-d / 2, caps=False)]; add(conc, mf.concat(box_).transform(m), col, refine=False)
    n = max(1, int(w / 22)); win = [pic("windows", w / n * 0.86, h * 0.62, (i + 0.5) * w / n - w / 2, h * 0.52).move(0, 0, -d / 2 - 0.2) for i in range(n)] + [pic("windows", w / n * 0.86, h * 0.62, (i + 0.5) * w / n - w / 2, h * 0.52, front=1).move(0, 0, d / 2 + 0.2) for i in range(n)]; n = max(1, int(d / 22)); win += [moved(pic("windows", d / n * 0.86, h * 0.62, (i + 0.5) * d / n - d / 2, h * 0.52).move(0, 0, -w / 2 - 0.2), ry=q) for i in range(n) for q in (90, -90)]; paint(mf.concat(win).transform(m))


for x, z, w, d, h, col in ((-88, 40, 40, 90, 26, "#c060a8"), (-90, -90, 36, 80, 20, "#8a5ad0"), (-92, 330, 44, 110, 34, "#e07a5a"), (-86, 520, 50, 90, 28, "#8a5ad0"), (-70, 690, 70, 60, 42, "#c060a8"), (60, 770, 90, 50, 30, "#e07a5a"), (200, 330, 60, 60, 26, "#8a5ad0"), (330, 330, 80, 50, 36, "#c060a8"), (360, 450, 60, 44, 24, "#e07a5a"), (190, 90, 44, 70, 24, "#e07a5a"), (930, 690, 40, 40, 24, "#8a5ad0"), (640, 450, 50, 40, 26, "#c060a8"), (395, 60, 40, 80, 22, "#8a5ad0"), (120, -120, 60, 80, 20, "#c060a8")):
    shed(x, z, w, d, h, col)


def puffs(x, y, z, k, n=5):
    r = np.random.default_rng(k); ms = []
    for i in range(n):
        q = mf.icosphere(9 + 5.0 * i + r.uniform(-1, 2), 1); ms.append(q.move(x + i * 11 + r.uniform(-4, 4), y + 8 + i * 17, z + r.uniform(-7, 7)))
    m = mf.concat(ms); k_ = np.clip((m.N[:, 1] + 0.5) / 1.1, 0, 1); m.C[:, :3] = np.float32(mix("#ff9ac0", "#fff4e0", k_)); add(flat, m, bake=False, refine=False)


for i, (x, z, k_, f_) in enumerate(((-420, 700, 1.0, "hub1"), (1130, 200, 0.95, "hub2"), (-330, 60, 0.8, "hub0"))):       # its brothers on the skyline
    y = np.array([-1, 20, 45, 70, 90, 108]) * k_; R = TOP(np.array([-1, 20, 45, 70, 90, 108])) * 0.8 * k_; add(conc, shell(R, y, n=28).move(x, 0, z), "#f0c8e0", refine=False); add(iron, shell(R[3:5] + 0.8, y[3:5], n=28).move(x, 0, z), (PINK, SKYBLUE, LIME)[i], refine=False); add(flat, mf.disc(R[-1], 28).move(x, y[-1] - 0.3, z), WINE, refine=False); puffs(x, y[-1] - 6, z, i)
    a_ = math.degrees(math.atan2(400 - x, 250 - z)); u0, v0, u1, v1 = art.cell(f_); yy = np.linspace(20, 72, 5) * k_; w = math.degrees(26 / 62); paint(shell(np.interp(yy, y, R) + 1.6, yy, a_ - w, a_ + w, 8, u0=u0, u1=u1, v0=v0, v1=v1).move(x, 0, z))
for i, (x, z) in enumerate(((20, 470), (30, 560), (330, 480), (150, 470), (40, 640))):      # helium tanks round the cage
    c = (ICE, BONE, SKYBLUE)[i % 3]; add(iron, mf.sphere(13, 18, 10).move(x, 17, z), c, refine=False); add(flat, mf.concat([mf.torus(13.1, 0.5, 24, 4).move(x, 17, z)]), INK, refine=False); add(iron, struts([(x + 10 * math.cos(q), 0, z + 10 * math.sin(q)) for q in np.arange(5) * 1.2566], [(x + 11.5 * math.cos(q), 14, z + 11.5 * math.sin(q)) for q in np.arange(5) * 1.2566], 0.7, 5), VIOLET, refine=False); d = look_at_line((x, 17, z), 520); paint(moved(pic("warning0", 10, 9), 0, 0, -13.6).rotate(0, d, 0).move(x, 18, z))

# =============================================================================================== rings
turn = lambda m, q: m.rotate(0, 0, q)                                          # noqa: E731
clamps = mf.concat([turn(mf.cylinder(1.12, 1.5, 8).move(0, -0.75, 0).move(16.25, 0, 0), q) for q in np.arange(15, 360, 30.0)]); rays = mf.concat([turn(mf.cone(1.15, 3.4, 4, True).move(0, 16.8, 0), q) for q in np.arange(0, 360, 30.0)])
t.ring_art([(flat, tk.ring_pipe(16.2, 0.74, 48, 6), tk.rgb(PINK) * 1.1), (flat, clamps, INK), (flat, rays, tk.rgb(YELLOW) * 1.2), (flat, tk.ring_pipe(17.05, 0.16, 48, 3), INK), (glow, tk.ring_pipe(15.22, 0.22, 48, 4), "#2af0ff")])
bz = plate([(0.35, 2.4), (-1.1, -0.1), (-0.05, -0.1), (-0.5, -2.4), (1.1, 0.5), (0.1, 0.5)], -0.3, depth=0.6)
t.gold_art([(flat, tk.ring_pipe(7.95, 0.58, 30, 6), tk.rgb("#e0a020") * 1.35), (glow, tk.ring_pipe(7.35, 0.17, 32, 4), "#ffd23a"), (glow, mf.concat([moved(bz, 10.6 * math.sin(q), 10.6 * math.cos(q), 0, rz=-math.degrees(q)) for q in np.arange(6) * math.pi / 3]), "#fff0a0")])

# =============================================================================================== how the preview treats the jar: its outside skin is one-sided, so from inside you look through it (as in the game)
_surface = tk.Look._surface


def surface(self, S_, tri, bu, bv, d, dist, px):
    c, mt = _surface(self, S_, tri, bu, bv, d, dist, px); k = [i for i, r in enumerate(self.rows) if r["name"].startswith("glass")]; back = np.isin(mt, k) & (np.abs(c[:, :3] - [1.0, 0.0, 1.0]).max(1) < 1e-6); c[back, 3] = -2.0; return c, mt


tk.Look._surface = surface


def fit_walls():
    """Pulls the box walls in until none lies behind the art (sleeves, lips and ribs stick out into the open)."""
    S_ = np.arange(0, L, 3.0); clr = t._clearance(); a = np.arange(clr.shape[1]) * 2 * math.pi / clr.shape[1]
    for i, s in enumerate(S_):
        w = t._wall_at(s)
        if w is None or w["r"] > 0:
            continue
        for q, c in zip(a, clr[i]):
            x, y = math.cos(q), math.sin(q); dx = (w["x1"] if x > 0 else w["x0"]) / x if abs(x) > 1e-6 else 1e9; dy = (w["y1"] if y > 0 else w["y0"]) / y if abs(y) > 1e-6 else 1e9
            if min(dx, dy) < 75 and min(dx, dy) - c > 2.0:
                if abs(y) > 0.45:
                    w["y1" if y > 0 else "y0"] = round(float((c + 1.5) * y), 2)
                else:
                    w["x1" if x > 0 else "x0"] = round(float((c + 1.5) * x), 2)


def ledger(top=16):
    """Where the triangles go."""
    n = {}
    for it in t.items:
        q = COUNT.get(id(it), 0); n[q] = n.get(q, 0) + it.mesh.nt
    src = open(__file__).read().split("\n"); print("  triangles by line: " + "; ".join("%d %s" % (v, src[q - 1].strip()[:46]) for q, v in sorted(n.items(), key=lambda r: -r[1])[:top]))


def wall_faults():
    """Where a soft wall lies behind the art: the ray that fails, per stretch."""
    S_ = np.arange(0, L, 3.0); clr = t._clearance(); a = np.arange(clr.shape[1]) * 2 * math.pi / clr.shape[1]; last = -99
    for i, s in enumerate(S_):
        w = t._wall_at(s)
        if w is None or s - last < 24:
            continue
        with np.errstate(divide="ignore"):
            d = np.full(len(a), w["r"]) if w["r"] > 0 else np.minimum(np.where(np.cos(a) > 1e-6, w["x1"] / np.cos(a), np.where(np.cos(a) < -1e-6, w["x0"] / np.cos(a), 1e9)), np.where(np.sin(a) > 1e-6, w["y1"] / np.sin(a), np.where(np.sin(a) < -1e-6, w["y0"] / np.sin(a), 1e9)))
        k = np.where(d < 70, d - clr[i], -9); j = int(k.argmax())
        if k[j] > 2.5:
            last = s; print("    wall fault s %.0f at %.0f deg: wall %.1f, art %.1f" % (s, math.degrees(a[j]), d[j], clr[i][j]))


MEDALS = dict(bronze=97.0, silver=87.0, gold=77.5, raceGold=242.5)          # seconds, engine runs of 23 Dec: gold = strong pilot's best lap (78.2) - 1 %, silver 1.12 x gold, bronze 1.25 x gold; race: strong pilot (237.9) + 2 %


def medals():
    """Measured medal times instead of the kit's guess from the lap length."""
    path = os.path.join(t.out, "track.json"); d = json.load(open(path)); m = dict(MEDALS); d["raceGold"] = m.pop("raceGold"); d["medals"] = m; json.dump(d, open(path, "w"), separators=(",", ":"))


# =============================================================================================== build
if __name__ == "__main__":
    if "--where" in sys.argv:                                                # which pictures of the furnace face exist, and where
        u0, v0, u1, v1 = art.cell("door")
        for it in t.items:
            if it.mat is pics and it.mesh.nv and u0 - 0.2 <= it.mesh.UV[:, 0].min() and it.mesh.UV[:, 0].max() <= u1 + 0.2 and v0 - 0.2 <= it.mesh.UV[:, 1].min() and it.mesh.UV[:, 1].max() <= v1 + 0.2:
                print("door picture", it.mesh.P.min(0).round(1), it.mesh.P.max(0).round(1), it.mesh.nt)
    fit_walls(); ledger(); t.build(); medals(); t.check(); wall_faults()
    for q in [a for a in sys.argv if a.startswith("--at=")]:                 # --at=640,1200:0:0:40  full-size pictures: s : lat : vert : degrees to the right : degrees up
        for k in q[5:].split(","):
            v = [float(x) for x in k.split(":")] + [0.0] * 5; F = t.frame(v[0]); a, b = math.radians(v[3]), math.radians(v[4]); e = t.off(v[0], v[1], v[2] + 0.8); t.shot("at-%s" % k.replace(":", "_"), e, e + F @ V(math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)) * 20, t=v[0] / 46.0, ss=2)
    if "--fly" in sys.argv:
        t.fly(24, W=640, H=400); t.overview()
    for q in [a for a in sys.argv if a.startswith("--to=")]:                 # --to=<project>: install into another copy of the game (a test copy)
        tk.GAME = q[5:]; tk.TRACKS = os.path.join(tk.GAME, "Assets/StreamingAssets/PlayableR23/Tracks"); t.install()
    if "--install" in sys.argv:
        t.install()
