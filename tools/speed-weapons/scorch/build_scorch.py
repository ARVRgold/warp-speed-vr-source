#!/usr/bin/env python3
"""SCORCHLINE (id "scorch"): Warp Speed 0.2.1's original continuous heat lance (campaign/speed/v021/beam/LOG.md).

A scrap-built punk beam gun: a slab receiver in chipped oxide-red paint, a caged glowing charge cell for its magazine,
a copper induction coil and a stack of heat-blued fins round the barrel, a three-claw emitter round a hot lens, a
hazard-taped feed hose along the right flank, rag-wrapped fore-grip and a skeletal tube stock. No lettering or marks.

Everything is built here from boxes, tubes and extrusions in model millimetres (modelScales 1, ReloadScale 1:
model mm = world mm; x right, y up, z forward to the muzzle; grip origin at 0,0,0 like every SPEED gun) and written as
the game's own base art:

    Assets/StreamingAssets/PlayableR23/HandsWeapons/scorch.json / scorch.meshbin / scorch-0-baseColor.png (+ .meta)
    Assets/Ashfall/Integration/Playable/HandsWeapons/Resources/R242Inventory/scorch.bytes (+ .meta)  kit/wheel picture

Run:  python3 tools/speed-weapons/scorch/build_scorch.py [--review OUT_DIR]
The script prints the C# datums (Offer, Insert, Charging, support, muzzle, magazine home, sights) it asserts against.
"""
import argparse, io, json, math, os, struct, sys, uuid
import numpy as np
from PIL import Image, ImageFilter

SPEED = '/home/you/ashfall/speed'
HW = SPEED + '/Assets/StreamingAssets/PlayableR23/HandsWeapons/'
ICONS = SPEED + '/Assets/Ashfall/Integration/Playable/HandsWeapons/Resources/R242Inventory/'
NAME = 'scorch'

# ------------------------------------------------------------------------------------------ datums (model mm)
BORE_Y = 52.0
MUZZLE = (0.0, BORE_Y, 562.0)
CELL_Z, CELL_R = 128.0, 22.0
CELL_Y = (-112.0, 8.0)                       # cell bottom cap .. top collar
MAG_HOME = (0.0, (CELL_Y[0] + CELL_Y[1]) / 2, CELL_Z)
CHARGING = (-40.0, 70.0, 150.0)              # the lever knob, left flank, racks back 90 mm along -z
SUPPORT = (0.0, -31.0, 320.0)                # fist under the rag-wrapped fore-grip (bottom face y 2, as hyper2: 33 mm)
REAR_SIGHT = (0.0, 106.0, -18.0)
FRONT_SIGHT = (0.0, 106.0, 458.0)
GRIP_Y = (14.0, -122.0)

# ------------------------------------------------------------------------------------------ materials (slot order)
# Colours multiply the shared grime map (scorch-0-baseColor.png); the glow material is unlit-bright through emission.
MATS = [
    dict(name='paint', color=[0.42, 0.11, 0.07, 1], metallic=0.25, roughness=0.62, tex=True),     # chipped oxide-red slab
    dict(name='steel', color=[0.30, 0.31, 0.33, 1], metallic=0.85, roughness=0.42, tex=True),     # scorched gunmetal
    dict(name='copper', color=[0.62, 0.33, 0.17, 1], metallic=0.9, roughness=0.36, tex=True),     # coil and heat-blued fins
    dict(name='rubber', color=[0.075, 0.07, 0.068, 1], metallic=0.0, roughness=0.85, tex=True),   # grip, hose, butt pad
    dict(name='hazard', color=[0.86, 0.62, 0.07, 1], metallic=0.0, roughness=0.6, tex=True),      # tape bands, collar
    dict(name='glow', color=[1.0, 0.55, 0.18, 1], metallic=0.0, roughness=0.3, tex=False, emission=[2.6, 0.95, 0.22]),
    dict(name='rag', color=[0.30, 0.26, 0.20, 1], metallic=0.0, roughness=0.9, tex=True),         # wrapped cloth
]
M = {m['name']: i for i, m in enumerate(MATS)}


# ------------------------------------------------------------------------------------------ mesh kit
class Mesh:
    def __init__(self): self.P, self.N, self.T = [], [], []; self.n = 0

    def add(self, P, N, T):
        P = np.asarray(P, float); N = np.asarray(N, float); T = np.asarray(T, np.int64)
        self.P.append(P); self.N.append(N); self.T.append(T + self.n); self.n += len(P)

    def arrays(self):
        if not self.P: return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3), np.int64)
        P, N, T = np.vstack(self.P), np.vstack(self.N), np.vstack(self.T).copy()
        # SPEED meshbins wind every triangle so cross(b - a, c - a) points along the stored normal (hyper2, fal, xbow: 100%).
        g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); flip = (g * N[T].mean(1)).sum(1) < 0
        T[flip] = T[flip][:, [0, 2, 1]]
        return P, N, T


def _unit(v): v = np.asarray(v, float); n = np.linalg.norm(v); return v / n if n > 1e-12 else v


def flat_quads(mesh, quads):
    """quads: list of 4 points (counter-clockwise seen from outside); flat normals, own vertices."""
    for q in quads:
        q = np.asarray(q, float); n = _unit(np.cross(q[1] - q[0], q[2] - q[0]))
        mesh.add(q, np.tile(n, (4, 1)), [[0, 1, 2], [0, 2, 3]])


def box(mesh, lo, hi, rot=None, at=None):
    """Axis-aligned box [lo, hi] (mm), optionally rotated (3x3) about `at` (default its centre)."""
    lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    x0, y0, z0 = lo; x1, y1, z1 = hi
    c = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    c = np.array(c, float)
    if rot is not None:
        p = (lo + hi) / 2 if at is None else np.asarray(at, float); c = (c - p) @ np.asarray(rot).T + p
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)]
    flat_quads(mesh, [c[list(f)] for f in faces])


def frame(axis):
    a = _unit(axis); ref = np.array([0, 1, 0.0]) if abs(a[1]) < .9 else np.array([1, 0, 0.0])
    u = _unit(np.cross(ref, a)); v = np.cross(a, u); return a, u, v


def tube(mesh, p0, p1, r0, r1=None, seg=16, caps=True, phase=0.0):
    """Cylinder / cone frustum from p0 to p1 (smooth sides, flat caps)."""
    r1 = r0 if r1 is None else r1; p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    a, u, v = frame(p1 - p0); L = np.linalg.norm(p1 - p0)
    ang = phase + np.linspace(0, 2 * np.pi, seg, endpoint=False); ring = np.outer(np.cos(ang), u) + np.outer(np.sin(ang), v)
    slope = (r0 - r1) / max(L, 1e-9); nrm = np.array([_unit(r + a * slope) for r in ring])
    P = np.vstack([p0 + ring * r0, p1 + ring * r1]); N = np.vstack([nrm, nrm]); T = []
    for i in range(seg):
        j = (i + 1) % seg; T += [[i, j, seg + j], [i, seg + j, seg + i]]
    mesh.add(P, N, T)
    if caps:
        for p, r, s in ((p0, r0, -1), (p1, r1, 1)):
            if r <= 0: continue
            P = np.vstack([p, p + ring * r]); N = np.tile(a * s, (seg + 1, 1)); T = []
            for i in range(seg):
                j = (i + 1) % seg; T.append([0, 1 + i, 1 + j] if s > 0 else [0, 1 + j, 1 + i])
            mesh.add(P, N, T)


def ring_disc(mesh, c, axis, r_in, r_out, t, seg=24):
    """A flat annulus (fin) of thickness t centred at c on axis."""
    c = np.asarray(c, float); a, u, v = frame(axis); ang = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    ring = np.outer(np.cos(ang), u) + np.outer(np.sin(ang), v)
    for s in (-1, 1):
        f = c + a * (t / 2) * s; P = np.vstack([f + ring * r_in, f + ring * r_out]); N = np.tile(a * s, (2 * seg, 1)); T = []
        for i in range(seg):
            j = (i + 1) % seg; q = [i, j, seg + j, seg + i]
            T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]] if s < 0 else [[q[0], q[2], q[1]], [q[0], q[3], q[2]]]
        mesh.add(P, N, T)
    tube(mesh, c - a * t / 2, c + a * t / 2, r_out, seg=seg, caps=False)


def sweep(mesh, path, r, seg=8, closed=False):
    """A round tube swept along a polyline (hoses, coil wire)."""
    path = np.asarray(path, float); n = len(path); rings = []; prev_u = None
    for i in range(n):
        t = _unit(path[min(i + 1, n - 1)] - path[max(i - 1, 0)])
        if prev_u is None: _, u, v = frame(t)
        else: u = _unit(prev_u - t * (prev_u @ t)); v = np.cross(t, u)
        prev_u = u; ang = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        rings.append(np.outer(np.cos(ang), u) + np.outer(np.sin(ang), v))
    P = np.vstack([path[i] + rings[i] * r for i in range(n)]); N = np.vstack(rings); T = []
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg; c, d = a + seg, b + seg; T += [[a, b, d], [a, d, c]]
    mesh.add(P, N, T)
    if not closed:
        for i, s in ((0, -1), (n - 1, 1)):
            t = _unit(path[min(i + 1, n - 1)] - path[max(i - 1, 0)]) * s
            P = np.vstack([path[i], path[i] + rings[i] * r]); N = np.tile(t, (seg + 1, 1)); T = []
            for k in range(seg):
                kk = (k + 1) % seg; T.append([0, 1 + k, 1 + kk] if s > 0 else [0, 1 + kk, 1 + k])
            mesh.add(P, N, T)


def _area(poly): x, y = poly[:, 0], poly[:, 1]; return .5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def earclip(poly):
    poly = np.asarray(poly, float); idx = list(range(len(poly)))
    if _area(poly) < 0: idx.reverse()
    tris = []; guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1; m = len(idx); clipped = False
        for k in range(m):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % m]; a, b, c = poly[i0], poly[i1], poly[i2]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) <= 1e-9: continue
            inside = False
            for j in idx:
                if j in (i0, i1, i2): continue
                p = poly[j]; d1 = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
                d2 = (c[0] - b[0]) * (p[1] - b[1]) - (c[1] - b[1]) * (p[0] - b[0]); d3 = (a[0] - c[0]) * (p[1] - c[1]) - (a[1] - c[1]) * (p[0] - c[0])
                if d1 >= 0 and d2 >= 0 and d3 >= 0: inside = True; break
            if inside: continue
            tris.append((i0, i1, i2)); idx.pop(k); clipped = True; break
        if not clipped: break
    if len(idx) == 3: tris.append(tuple(idx))
    return tris


def xprism(mesh, zy, x0, x1):
    """Extrude a (z, y) outline across x from x0 to x1 (grip, guard, stock plates). Flat-shaded sides."""
    zy = np.asarray(zy, float)
    if _area(zy) < 0: zy = zy[::-1]
    tris = earclip(zy); n = len(zy)
    for x, s in ((x0, -1), (x1, 1)):
        P = np.array([[x, y, z] for z, y in zy]); N = np.tile([s, 0, 0], (n, 1))
        # (z, y) counter-clockwise -> seen from +x the face winds clockwise in Unity's left-handed frame; flip per side
        T = [[a, b, c] if s < 0 else [a, c, b] for a, b, c in tris]
        mesh.add(P, N, T)
    quads = []
    for i in range(n):
        z0, y0 = zy[i]; z1, y1 = zy[(i + 1) % n]
        quads.append([(x0, y0, z0), (x0, y1, z1), (x1, y1, z1), (x1, y0, z0)])
    flat_quads(mesh, quads)


def rot_x(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


# ------------------------------------------------------------------------------------------ the gun
def build():
    """{(part, material): Mesh}; parts are Body / Magazine / Bolt."""
    parts = {}

    def m(part, mat):
        return parts.setdefault((part, M[mat]), Mesh())

    B = 'Body'
    # receiver slab and top plate, bolted flanks
    box(m(B, 'paint'), (-24, 18, -62), (24, 92, 202))
    box(m(B, 'steel'), (-18, 92, -66), (18, 99, 206))
    box(m(B, 'steel'), (-25.5, 64, 54), (-24, 76, 166))              # the charging slot (dark strip) on the left flank
    box(m(B, 'rubber'), (-25.8, 66, 56), (-25.4, 74, 164))
    for z in (-40, 20, 90, 180):
        for x, s in ((24, 1), (-24, -1)):
            for y in (30, 84):
                tube(m(B, 'steel'), (x, y, z), (x + 3.2 * s, y, z), 3.4, seg=6)
    # a welded patch plate (riveted) on the right flank
    box(m(B, 'steel'), (24, 34, 96), (26.5, 58, 176), rot=rot_x(-6))
    # lower: trigger housing, well collar round the cell, trigger and guard
    box(m(B, 'steel'), (-17, -12, -42), (17, 18, 92))
    tube(m(B, 'steel'), (0, 8, CELL_Z), (0, 18, CELL_Z), 27, seg=20)
    xprism(m(B, 'steel'), [(26, -12), (30, -12), (30, -24), (76, -24), (80, -20), (80, -12), (84, -12), (84, -28), (78, -30), (28, -30), (24, -26)], -4, 4)
    xprism(m(B, 'steel'), [(44, -12), (50, -12), (46, -4 - 20), (40, -26)], -2.5, 2.5)
    # pistol grip (rubber), angled like every SPEED grip: palm on its back at the glove datum
    gb = lambda y: -24.76 + .25 * (y + 57.0)
    zy = [(gb(GRIP_Y[0]), GRIP_Y[0]), (gb(GRIP_Y[0]) + 38, GRIP_Y[0])]
    for y in np.linspace(GRIP_Y[0], GRIP_Y[1], 9)[1:]:
        zy.append((gb(y) + 38 + 2.2 * math.sin((y + 20) / 9.0), y))
    zy += [(gb(GRIP_Y[1]), GRIP_Y[1])]
    zy += [(gb(y) - 1.5 * math.exp(-((y + 62) / 26) ** 2), y) for y in np.linspace(GRIP_Y[1], GRIP_Y[0], 9)[1:-1]]
    xprism(m(B, 'rubber'), zy, -14.5, 14.5)
    for y in (-30, -62, -94):                                          # hazard tape turns round the grip
        zb, zf = gb(y) - 2.2, gb(y) + 41.5
        xprism(m(B, 'hazard'), [(zb, y - 5), (zf, y - 5), (zf + .8, y + 5), (zb + .8, y + 5)], -15.6, 15.6)
    box(m(B, 'steel'), (-16, -128, gb(-122) - 4), (16, -120, gb(-122) + 40))       # grip cap
    # barrel: shroud, induction coil, fins, emitter claws and lens
    tube(m(B, 'steel'), (0, BORE_Y, 200), (0, BORE_Y, 474), 20, seg=24)
    tube(m(B, 'steel'), (0, BORE_Y, 202), (0, BORE_Y, 258), 15.5, seg=20)
    coil = [(23.5 * math.cos(t), BORE_Y + 23.5 * math.sin(t), 206 + 48 * t / (2 * math.pi * 8)) for t in np.linspace(0, 2 * math.pi * 8, 8 * 14 + 1)]
    sweep(m(B, 'copper'), coil, 2.6, seg=6)
    for z in (204, 256):
        ring_disc(m(B, 'steel'), (0, BORE_Y, z), (0, 0, 1), 15, 28, 4, seg=20)
    for k, z in enumerate(np.arange(392, 466, 9.0)):
        ring_disc(m(B, 'copper'), (0, BORE_Y, z), (0, 0, 1), 19.5, 33 - (1.5 if k % 2 else 0), 3.0, seg=20)
    tube(m(B, 'steel'), (0, BORE_Y, 474), (0, BORE_Y, 518), 22, 15, seg=20)
    for k in range(3):
        a = math.radians(90 + 120 * k); d = np.array([math.cos(a), math.sin(a), 0.0])
        base = np.array([0, BORE_Y, 0.0]) + d * 15
        claw = [base + np.array([0, 0, 506]), base + d * 3 + np.array([0, 0, 534]), base - d * 4 + np.array([0, 0, 566])]
        sweep(m(B, 'steel'), claw, 3.6, seg=6)
    tube(m(B, 'glow'), (0, BORE_Y, 516), (0, BORE_Y, 540), 9.5, 8.0, seg=16)
    tube(m(B, 'steel'), (0, BORE_Y, 538), (0, BORE_Y, 544), 12.5, seg=16)
    # rag-wrapped fore-grip under the shroud, two tape turns
    box(m(B, 'rag'), (-17, 2, 262), (17, 33, 382))
    for z in (282, 352):
        box(m(B, 'hazard'), (-18, 1, z), (18, 34, z + 9))
    # front sight post and rear notch (open sights along the top)
    box(m(B, 'steel'), (-2.5, 70, FRONT_SIGHT[2] - 3.5), (2.5, FRONT_SIGHT[1], FRONT_SIGHT[2] + 3.5))
    for x in (-9, 5):
        box(m(B, 'steel'), (x, 99, REAR_SIGHT[2] - 4), (x + 4, REAR_SIGHT[1] + 2, REAR_SIGHT[2] + 4))
    box(m(B, 'steel'), (-9, 99, REAR_SIGHT[2] - 4), (9, 101, REAR_SIGHT[2] + 4))
    # feed hose on the right flank: from the receiver's rear top corner, forward past the fins, into the emitter collar
    hose = [(22, 92, -20), (30, 90, 20), (32, 82, 90), (32, 80, 200), (32, 80, 300), (32, 80, 380), (31, 79, 440), (24, 72, 488), (12, 62, 506)]
    pts = []
    for i in range(len(hose) - 1):
        a, b = np.array(hose[i], float), np.array(hose[i + 1], float)
        for t in np.linspace(0, 1, 5)[:-1]: pts.append(a + (b - a) * t)
    pts.append(np.array(hose[-1], float))
    sweep(m(B, 'rubber'), pts, 5.2, seg=8)
    for z in (60, 230, 410):
        k = int(np.argmin([abs(p[2] - z) for p in pts])); p = pts[k]; d = _unit(pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)])
        tube(m(B, 'hazard'), p - d * 5, p + d * 5, 6.4, seg=8)
    # skeletal stock: two tubes to a butt plate with a rubber pad, a rag wrap on the upper tube
    tube(m(B, 'steel'), (0, 72, -64), (0, 66, -246), 8.5, seg=12)
    tube(m(B, 'steel'), (0, 4, -40), (0, -34, -246), 7.5, seg=12)
    tube(m(B, 'rag'), (0, 70.5, -140), (0, 68.5, -210), 11.5, seg=12)
    xprism(m(B, 'paint'), [(-262, -58), (-244, -50), (-244, 82), (-262, 86)], -21, 21)
    xprism(m(B, 'rubber'), [(-276, -62), (-262, -58), (-262, 86), (-276, 90)], -22.5, 22.5)

    # MAGAZINE: the caged charge cell (bounds centre = MAG_HOME); hot core, steel cage and caps, hazard collar
    Mg = 'Magazine'
    tube(m(Mg, 'steel'), (0, CELL_Y[0], CELL_Z), (0, CELL_Y[0] + 14, CELL_Z), CELL_R + 2, seg=20)
    tube(m(Mg, 'glow'), (0, CELL_Y[0] + 14, CELL_Z), (0, -6, CELL_Z), 17.5, seg=20)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        tube(m(Mg, 'steel'), (CELL_R * math.cos(a), CELL_Y[0] + 14, CELL_Z + CELL_R * math.sin(a)),
             (CELL_R * math.cos(a), -6, CELL_Z + CELL_R * math.sin(a)), 2.6, seg=6)
    for y in (-72, -38):
        tube(m(Mg, 'steel'), (0, y - 2, CELL_Z), (0, y + 2, CELL_Z), CELL_R + 1.2, seg=20)
    tube(m(Mg, 'hazard'), (0, -6, CELL_Z), (0, CELL_Y[1], CELL_Z), CELL_R + 2, seg=20)

    # BOLT: the charging lever (knob on a stem out of the left slot) and its carrier block inside the slot
    Bo = 'Bolt'
    box(m(Bo, 'steel'), (-25.2, 66, CHARGING[2] - 12), (-22, 74, CHARGING[2] + 8))
    tube(m(Bo, 'steel'), (-25, CHARGING[1], CHARGING[2]), (CHARGING[0] - 2, CHARGING[1], CHARGING[2]), 3.2, seg=10)
    tube(m(Bo, 'hazard'), (CHARGING[0] - 6, CHARGING[1], CHARGING[2]), (CHARGING[0] + 6, CHARGING[1], CHARGING[2]), 7.5, seg=14)
    return parts


ORDER = [('Body', M['paint']), ('Body', M['steel']), ('Body', M['copper']), ('Body', M['rubber']), ('Body', M['hazard']), ('Body', M['glow']), ('Body', M['rag']),
         ('Magazine', M['steel']), ('Magazine', M['glow']), ('Magazine', M['hazard']), ('Bolt', M['steel']), ('Bolt', M['hazard'])]


def uv_box(P, N, scale=1 / 180.0):
    a = np.abs(N); k = np.argmax(a, 1); uv = np.zeros((len(P), 2))
    uv[k == 0] = P[k == 0][:, [2, 1]]; uv[k == 1] = P[k == 1][:, [0, 2]]; uv[k == 2] = P[k == 2][:, [0, 1]]
    return uv * scale + .5


def grime(size=512, seed=21):
    """Shared multiply map: chips, soot, rust blooms and scratches (no marks, no lettering)."""
    rng = np.random.default_rng(seed); img = np.ones((size, size, 3)) * .9

    def fbm(oct=5):
        out = np.zeros((size, size))
        for o in range(oct):
            n = 4 * 2 ** o; g = rng.random((n + 1, n + 1))
            im = Image.fromarray((g * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC)
            out += (np.asarray(im, float) / 255 - .5) / 2 ** o
        return out
    soot = fbm(); rust = fbm(); chip = fbm(6)
    img *= (1 + .22 * soot)[..., None]
    r = np.clip((rust - .18) * 4, 0, 1)[..., None]
    img = img * (1 - .55 * r) + r * .55 * np.array([.78, .42, .22])
    c = np.clip((chip - .28) * 8, 0, 1)[..., None]
    img = img * (1 - c) + c * np.array([.62, .62, .6])
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    for _ in range(90):
        x, y = rng.integers(0, size, 2); L = rng.integers(8, 60); a = rng.random() * math.pi
        d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=tuple(int(v) for v in rng.integers(185, 235, 3)), width=1)
    return im.filter(ImageFilter.GaussianBlur(.4))


META_TEXT = 'fileFormatVersion: 2\nguid: %s\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n'
BYTES_META = 'fileFormatVersion: 2\nguid: %s\nTextScriptImporter:\n  externalObjects: {}\n  userData:\n  assetBundleName:\n  assetBundleVariant:\n'


def guid(name): return uuid.uuid5(uuid.NAMESPACE_URL, 'ashfall-speed/v021/scorch/' + name).hex


def write(path, data, meta_text, log):
    tmp = path + '.tmp'; open(tmp, 'wb').write(data); os.replace(tmp, path)
    if not os.path.exists(path + '.meta'): open(path + '.meta', 'w', newline='').write(meta_text % guid(os.path.basename(path)))
    log('%s %d bytes' % (path, len(data)))


def offer_drop(parts):
    """R24MagazineClearance.Offer replayed in model mm (per Body part bounds, as the game measures them)."""
    seat = np.array(MAG_HOME); edge = -np.inf
    for (p, _), mesh in parts.items():
        if p != 'Body': continue
        P = mesh.arrays()[0]; edge = max(edge, seat[1] - P[:, 1].min())
    mag = np.vstack([mesh.arrays()[0] for (p, _), mesh in parts.items() if p == 'Magazine'])
    near = -(mag[:, 1].max() - mag[:, 1].min()) / 2
    return max(120.0, edge - near + 35.0), edge, near


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--review', default=None); ap.add_argument('--no-install', action='store_true'); a = ap.parse_args()
    log = print; parts = build()
    blob = bytearray(struct.pack('<iI', 0x5232334d, len(ORDER))); names = []; tris = 0
    for key in ORDER:
        P, N, T = parts[key].arrays(); uv = uv_box(P, N)
        v = np.zeros((len(P), 8), '<f4'); v[:, :3] = P * .001; v[:, 3:6] = N; v[:, 6:8] = uv
        idx = T.astype('<i4').ravel(); tris += len(T)
        blob += struct.pack('<iii', len(v), len(idx), key[1]) + v.tobytes() + idx.tobytes(); names.append(key[0])
    mats = []
    for mm in MATS:
        e = dict(color=mm['color'], metallic=mm['metallic'], roughness=mm['roughness'], doubleSided=False, alphaMode='OPAQUE',
                 baseColor=NAME + '-0-baseColor.png' if mm['tex'] else '', normal='', metallicMap='', occlusion='')
        if 'emission' in mm: e['emissionColor'] = mm['emission']
        mats.append(e)
    manifest = json.dumps(dict(materials=mats, parts=names))
    # checks: magazine bounds centre, offer drop, triangle budget, overall length
    mag = np.vstack([parts[k].arrays()[0] for k in ORDER if k[0] == 'Magazine'])
    centre = (mag.min(0) + mag.max(0)) / 2; assert np.allclose(centre, MAG_HOME, atol=.6), centre
    allp = np.vstack([parts[k].arrays()[0] for k in ORDER]); lo, hi = allp.min(0), allp.max(0)
    drop, edge, near = offer_drop(parts); offer = (0.0, MAG_HOME[1] - drop, MAG_HOME[2])
    log('triangles %d; bounds %s .. %s mm (length %.0f); magazine centre %s; offer drop %.1f (edge %.1f near %.1f) -> offer %s'
        % (tris, lo.round(1), hi.round(1), hi[2] - lo[2], centre.round(2), drop, edge, near, offer))
    assert tris < 40000
    f = lambda p: 'new Float3(%gf,%gf,%gf)' % tuple(round(c * .001, 6) for c in p)
    log('C#: Offer %s Insert %s Charging %s Support %s Muzzle %s MagHome %s Rear %s Front %s'
        % (f(offer), f(MAG_HOME), f(CHARGING), f(SUPPORT), f(MUZZLE), f(MAG_HOME), f(REAR_SIGHT), f(FRONT_SIGHT)))
    if a.no_install: return
    write(HW + NAME + '.meshbin', bytes(blob), META_TEXT, log)
    write(HW + NAME + '.json', manifest.encode(), META_TEXT, log)
    bio = io.BytesIO(); grime().save(bio, 'PNG', optimize=True); write(HW + NAME + '-0-baseColor.png', bio.getvalue(), META_TEXT, log)
    # kit / wheel picture through SPEED's own thumbnail renderer (same rig and framing as the other gun pictures)
    sys.path.insert(0, SPEED + '/tools/speed-branding')
    import render_thumbnails as R
    from pathlib import Path
    key, im = R.render_icon(R.IconSpec(key=NAME, source='meshbin', profile=NAME, folder=Path(HW)))
    write(ICONS + NAME + '.bytes', R.encode_png(im), BYTES_META, log)
    if a.review:
        os.makedirs(a.review, exist_ok=True); im.save(os.path.join(a.review, 'icon.png'))
        parts_r = R.load_meshbin_parts(Path(HW), NAME)
        for tag, base, yaw, pitch in (('left', (1, 0, 0), 14, 7), ('right', (-1, 0, 0), -14, 7), ('front34', (0.6, 0, -0.8), 20, 12), ('rear34', (0.7, 0, 0.7), -15, 14), ('top', (0, -1, 0.001), 0, 0)):
            cam = R.Camera.make(base, yaw, pitch, 0.0)
            srgb, cov = R.render_parts(parts_r, (1200, 600), cam, ss=2, fit=(.92, .9))
            img = R.to_rgba(srgb, cov); bg = Image.new('RGBA', img.size, (46, 48, 54, 255)); bg.alpha_composite(img); bg.convert('RGB').save(os.path.join(a.review, 'view-%s.png' % tag))
        log('review renders in ' + a.review)


if __name__ == '__main__':
    main()
