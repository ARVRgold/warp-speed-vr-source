"""Shape helpers and props for CONGA LINE. A prop is a list of (material key, mesh, tint) round its own origin; it looks toward -z (at the pilot) and stands on
y = 0 unless it says otherwise. Keys: flat brick tiles street city bay foam vinyl kong = painted, pics = the picture sheet, glow = shines, ink = black hull."""
import math
import multiprocessing
import os
import struct

import numpy as np

import trackkit as tk
from trackkit import V, mf, moved
from mapforge import prims

import conga_line_art as art
from conga_line_art import BLUE, CREAM, CYAN, INK, LILAC, MAGENTA, MINT, NIGHT, ORANGE, PLUM, ROSE, TEAL, TOMATO, VIOLET, YELLOW
import star_jar_kit as base
from star_jar_kit import carve, cbox, facing, grid_mesh, octa, on, path_bar, pipe_along, plate, ring_skin, sag, shell, struts  # noqa: F401

base.art = art                                                               # pic, two, upright now cut from this track's sheet
pic, two, upright = base.pic, base.two, base.upright
TAU = 2 * math.pi


def place(rows, x=0.0, y=0.0, z=0.0, yaw=0.0, pitch=0.0, roll=0.0, k=1.0):
    """A turned, moved, scaled copy of a prop."""
    return [(r[0], moved(r[1], x, y, z, rx=pitch, ry=yaw, rz=roll, scale=k), r[2] if len(r) > 2 else None) for r in rows]


def painted(m, col):
    return tk.tinted(m.copy(), col)


def both(m, gap=0.24):
    """A sheet seen from both sides: two skins a hand apart."""
    a, b = m.copy(), m.copy(); a.P += np.float32(a.N * gap / 2); b.flip(); b.P += np.float32(b.N * gap / 2); return mf.concat([a, b])


def bent(name, w, h, R, cy=0.0, n=6, back=False):
    """A picture wrapped round an upright cylinder of radius R, looking toward -z."""
    m = pic(name, w, h, 0, cy, nx=n, ny=1); a = m.P[:, 0] / R; m.P = np.float32(np.stack([R * np.sin(a), m.P[:, 1], -R * np.cos(a)], 1)); m.N = np.float32(np.stack([np.sin(a), 0 * a, -np.cos(a)], 1)); m = facing(m, None); return m.rotate(0, 180, 0) if back else m


def on_ball(name, w, h, rx, ry, rz, up=0.0, n=8, grow=1.02):
    """A picture laid on the front (-z) of an ellipsoid; w, h in metres, up = degrees above its equator."""
    m = pic(name, w, h, nx=n, ny=n); a, b = m.P[:, 0] / ((rx + rz) / 2), m.P[:, 1] / ry + math.radians(up); d = np.stack([np.sin(a) * np.cos(b), np.sin(b), -np.cos(a) * np.cos(b)], 1); m.P = np.float32(d * [rx * grow, ry * grow, rz * grow]); m.N = np.float32(tk.unit(d / [rx, ry, rz])); return facing(m, None)


def egg(rx, ry, rz, seg=20, rings=10, stripes=None):
    """An ellipsoid with its long seams along z; stripes: colors that take turns round it."""
    th = np.linspace(0, math.pi, rings + 1); a = np.linspace(0, TAU, seg + 1); T, A = np.meshgrid(th, a, indexing="ij"); d = np.stack([np.sin(T) * np.cos(A), np.sin(T) * np.sin(A), -np.cos(T)], 2); G = d * [rx, ry, rz]
    if stripes is None:
        m = grid_mesh(G, out=d.reshape(-1, 3)); m.N = np.float32(tk.unit(d.reshape(-1, 3) / [rx, ry, rz])); return facing(m, None)
    out = []
    for j in range(seg):
        m = grid_mesh(G[:, j:j + 2], out=d[:, j:j + 2].reshape(-1, 3)); m.N = np.float32(tk.unit(d[:, j:j + 2].reshape(-1, 3) / [rx, ry, rz])); out.append(painted(facing(m, None), stripes[j % len(stripes)]))
    return mf.concat(out)


def strip(name, w, h, cx=0.0, cy=0.0, a=0.0, b=1.0, front=-1):
    """A part of a wide picture, from a to b of its width."""
    m = pic(name, w, h, cx, cy, front=front); u0, _, u1, _ = art.cell(name); k = (m.UV[:, 0] - u0) / (u1 - u0); m.UV[:, 0] = np.float32(u0 + (a + (b - a) * k) * (u1 - u0)); return m


def panel(a, b, y0, y1, nx=1, ny=1, u0=0.0, v0=0.0, inward=False):
    """An upright wall from a to b (x, z) with its pattern in metres. It faces to the right of the way from a to b (for a = -x, b = +x that is -z)."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); X, Y = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1), indexing="ij"); X, Y = X.reshape(-1), Y.reshape(-1); d = (b - a) / max(L, 1e-9); n = V(d[1], 0, -d[0]) * (-1 if inward else 1)
    return facing(mf.Mesh(np.stack([a[0] + (b - a)[0] * X, y0 + (y1 - y0) * Y, a[1] + (b - a)[1] * X], 1), prims._grid_indices(nx, ny), np.tile(n, (len(X), 1)), np.stack([u0 + X * L, v0 + Y * (y1 - y0)], 1)), n)


def lid(x0, x1, z0, z1, y, nx=1, nz=1, up=1):
    """A flat piece at height y."""
    X, Z = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1), indexing="ij"); X, Z = X.reshape(-1), Z.reshape(-1); return facing(mf.Mesh(np.stack([X, np.full(len(X), y), Z], 1), prims._grid_indices(nx, nz), np.tile([0, float(up), 0], (len(X), 1)), np.stack([X, Z], 1)), (0, up, 0))


def block(w, h, d, seed=0, ny=2):
    """A tower of the city further off: printed fronts (4 m a window, 6 m a floor), a dark roof with a rim. Rows, no tint on the fronts yet."""
    w, d, h = 4.0 * max(2, round(w / 4)), 4.0 * max(2, round(d / 4)), 6.0 * max(1, round(h / 6)); g = np.random.default_rng(seed); u, v = 4.0 * g.integers(18), 6.0 * g.integers(12); x, z = w / 2, d / 2
    f = mf.concat([panel((-x, -z), (x, -z), 0, h, 1, ny, u, v), panel((x, -z), (x, z), 0, h, 1, ny, u + w, v), panel((x, z), (-x, z), 0, h, 1, ny, u + w + d, v), panel((-x, z), (-x, -z), 0, h, 1, ny, u + 2 * w + d, v)]); return w, h, d, f


def tank(k=1.0, col=TOMATO, legs=9.0, hat=True):
    """A water tower for a roof; its cone is a party hat."""
    rows = [("flat", struts([(sx * 4, 0, sz * 4) for sx in (-1, 1) for sz in (-1, 1)] + [(-4, 1.5, -4), (4, 1.5, -4)], [(sx * 3.4, legs, sz * 3.4) for sx in (-1, 1) for sz in (-1, 1)] + [(3.5, legs * 0.85, -3.5), (-3.5, legs * 0.85, -3.5)], 0.42, 4), INK), ("flat", mf.cylinder(5.4, 9.5, 12, False).move(0, legs, 0), col)]
    rows += [("flat", mf.cylinder(5.62, 0.9, 12, False).move(0, legs + y, 0), INK) for y in (0.0, 4.4, 8.8)]
    if hat:
        rows += [("flat", mf.lathe([(6.4, legs + 9.4), (3.2, legs + 14.4)], 12), YELLOW), ("flat", mf.lathe([(3.2, legs + 14.4), (0.02, legs + 19.2)], 12), CREAM), ("flat", mf.sphere(1.2, 8, 5).move(0, legs + 19.6, 0), MAGENTA), ("flat", moved(mf.disc(6.4, 12), 0, legs + 9.4, 0, rx=180), INK)]
    else:
        rows += [("flat", mf.disc(5.4, 12).move(0, legs + 9.5, 0), INK)]
    return place(rows, k=k)


def hatbig(k=1.0, col=MAGENTA, band=YELLOW):
    """A top hat for a house."""
    return place([("flat", mf.lathe([(10.5, 0), (10.8, 0.8), (6.6, 1.2), (6.2, 11.0), (6.9, 13.4), (6.8, 13.6), (0.01, 13.0)], 16), col), ("flat", mf.cylinder(6.62, 2.6, 16, False).move(0, 1.4, 0), band), ("flat", moved(mf.disc(10.5, 16), rx=180), INK)], k=k)


HOUSES = (MAGENTA, "#ff6a4a", VIOLET, ORANGE, "#d8368a", TEAL, "#e8503a", "#8a4af0", "#f2a03a", "#3a6af0")
TRIM = (CREAM, YELLOW, CYAN, CREAM, MINT, YELLOW, CREAM, ROSE, CREAM, YELLOW)


def house(w, h, d, i=0, seed=0, face=None, roof=None, shop=True, sides=True):
    """A house whose front (z = 0, looking to -z) is one big party. Returns (rows, pose A, pose B): the last two are the windows, which take turns."""
    g = np.random.default_rng(seed + 100); col, tr = HOUSES[i % 10], TRIM[i % 10]; x = w / 2; rows, A, B = [], [], []; y0 = w * 0.222 if shop else 0.0
    rows.append(("brick", panel((-x, 0), (x, 0), y0, h, 2, max(2, int(h / 12)), 7.0 * i, 0), col))
    if sides:
        dk = tk.rgb(col) * 0.86; rows += [("brick", panel((x, 0), (x, d), 0, h, 1, 3), dk), ("brick", panel((-x, d), (-x, 0), 0, h, 1, 3), dk), ("flat", lid(-x, x, 0, d, h), NIGHT), ("brick", panel((x, d), (-x, d), 0, h, 1, 3), dk)] + [("pics", moved(pic("dark%d" % int(g.integers(4)), 4.4, 5.6), a, b, d + 0.1, ry=180), 1.0) for a in np.arange(-x + 5, x - 3, 8.0) for b in np.arange(12, h - 6, 12.0) if g.random() < 0.6]
    if shop:
        rows.append(("pics", pic("shopfront%d" % (i % 2), w, y0, 0, y0 / 2).move(0, 0, -0.05), 1.0)); rows.append(("flat", cbox(w + 0.8, 1.0, 1.4).move(0, y0 + 0.3, -0.5), tr))
    for sg in (-1, 1):                                                       # corner stones and the cornice
        rows.append(("flat", panel((sg * (x - 0.9) - 0.9, -0.22), (sg * (x - 0.9) + 0.9, -0.22), y0, h, 1, 3), tr))
    rows += [("flat", cbox(w + 2.0, 2.0, 3.2).move(0, h - 0.4, 0.2), tr), ("flat", cbox(w + 1.0, 1.1, 2.4).move(0, h - 2.0, 0.2), INK)]
    if i % 3 == 0:                                                           # stepped gable
        rows += [("brick", plate([(-x * 0.62, 0), (x * 0.62, 0), (x * 0.62, 4.5), (x * 0.36, 4.5), (x * 0.36, 9), (-x * 0.36, 9), (-x * 0.36, 4.5), (-x * 0.62, 4.5)], 0.0).move(0, h + 0.6, 0.2), col), ("flat", plate([(-x * 0.66, -0.4), (x * 0.66, -0.4), (x * 0.66, 5.5), (x * 0.40, 5.5), (x * 0.40, 10), (-x * 0.40, 10), (-x * 0.40, 5.5), (-x * 0.66, 5.5)], 0.0, depth=1.0).move(0, h + 0.6, 0.5), tr)]
    n = max(2, int(round((w - 3.0) / 6.4))); m = max(2, int((h - y0 - 5.0) / 8.4)); dx, dy = (w - 3.6) / n, (h - y0 - 5.2) / m; ww, wh = min(5.2, dx * 0.84), min(6.8, dy * 0.86); fh = 0.0
    if face is not None:                                                     # the face takes the place of the upper floors
        fw = w * 0.90; fh = fw * 300 / 330; rows.append(("pics", pic("houseface%d" % face, fw, fh, 0, h - 3.6 - fh / 2).move(0, 0, -0.16), 1.0))
    for a in range(n):
        for b in range(m):
            cx, cy = -w / 2 + 1.8 + dx * (a + 0.5), y0 + 1.6 + dy * (b + 0.5)
            if cy + wh / 2 > h - 3.6 - fh:
                continue
            if g.random() < 0.70:
                k = int(g.integers(8)); p = int(g.integers(2)); A.append(("pics", pic("win%d" % (2 * k + p), ww, wh, cx, cy).move(0, 0, -0.10), 1.0)); B.append(("pics", pic("win%d" % (2 * k + 1 - p), ww, wh, cx, cy).move(0, 0, -0.10), 1.0))
            else:
                rows.append(("pics", pic("dark%d" % int(g.integers(4)), ww * 0.90, wh * 0.90, cx, cy).move(0, 0, -0.10), 1.0))
    if roof == "tank":
        rows += place(tank(1.0, TOMATO), 0, h, d * 0.42)
    elif roof == "hat":
        rows += place(hatbig(w / 19.0, (MAGENTA, CYAN, YELLOW)[i % 3], (YELLOW, MAGENTA, TOMATO)[i % 3]), 0, h + 1.0, 4.0, roll=(8, -7)[i % 2])
    elif roof == "crowd":
        for q, C in ((0, A), (1, B)):
            C.append(("pics", two("crowd%d" % q, w * 0.98, w * 0.98 * 216 / 1160, 0, h + 1.2 + w * 0.09).move(0, 0, 1.6), 1.0))
    elif roof == "neon":
        k = int(g.integers(6)); s = w * 0.62; rows += [("neon", two("neon%d" % k, s, s * 200 / 190, 0, h + 4.4 + s / 2, 0.5).move(0, 0, 3.0), 1.0), ("flat", struts([(-s * 0.4, h, 3.4), (s * 0.4, h, 3.4)], [(-s * 0.4, h + 5.5, 3.4), (s * 0.4, h + 5.5, 3.4)], 0.4, 4), INK)]
    return rows, A, B


def taxi(i=0, col=None, k=1.0, arms=True, roof=False):
    """A taxi that dances in line, its hands on the one ahead of it (toward -z). 8.6 m long."""
    c = col or (YELLOW, MAGENTA, CYAN, ORANGE)[i % 4]; w, h, z0, z1 = 5.4, 4.1, -4.3, 4.3; prof = [(z0, 0.7), (z1, 0.7), (z1, 2.7), (z1 - 0.5, 3.0), (z1 - 1.5, 4.7), (z0 + 0.45, 4.7), (z0, 4.4)]
    body = prims.extrude_xy([(-q[0], q[1]) for q in prof], w).rotate(0, -90, 0); rows = [("flat", facing(body, None), c)]; rows.append(("pics", pic("taxi%d" % (i % 4), w * 0.98, h * 0.98, 0, 0.75 + h / 2).move(0, 0, z0 - 0.06), 1.0))
    rows.append(("pics", pic("taxi%d" % (i % 4), w * 0.98, h * 0.98, 0, 0.75 + h / 2, front=1).move(0, 0, z1 + 0.06), 1.0))      # a face at the back too: whoever follows is looked at
    poly = lambda q, n, z: facing(mf.Mesh([(q * math.cos(a), q * math.sin(a), 0) for a in (np.arange(n) + 0.5) * TAU / n], [(0, k_ + 1, k_ + 2) for k_ in range(n - 2)], np.tile([0, 0, -1.0], (n, 1)), np.zeros((n, 2))), (0, 0, -1)).move(0, 0, z)      # noqa: E731
    for sg in (-1, 1):
        rows.append(("pics", moved(pic("taxiside", 7.8, 3.2, 0, 0, flip=sg > 0), sg * (w / 2 + 0.06), 2.95, 0.1, ry=-90 * sg), 1.0)); rows += [("flat", moved(poly(q, n, 0), sg * (w / 2 + e), 1.05, z, ry=-90 * sg), c_) for z in (-2.7, 2.7) for q, n, e, c_ in ((1.2, 8, 0.12, INK), (0.62, 4, 0.2, CREAM))]
        if arms:
            rows += [("flat", path_bar([(sg * 2.5, 2.4, z0), (sg * 3.7, 2.0, z0 - 1.6), (sg * 2.5, 3.0, z0 - 3.3)], 0.34, 3), c), ("flat", octa([(sg * 2.4, 3.1, z0 - 3.5)], 0.95), CREAM)]
    if roof:                                                                 # the party goes on up there
        a = 0.17 * (i * 2 % 5); rows += [("pics", strip("crowd%d" % (i % 2), 5.0, 4.6, 0, 6.9, a, a + 0.2).move(0, 0, 0.6), 1.0)]
    else:
        rows += [("glow", cbox(2.2, 0.9, 1.2).move(0, 5.1, -0.4), "#fff0a8")]
    return place(rows, k=k)


def hydrant(i=0, k=1.0):
    """A hydrant with a face; it dances too."""
    c = (TOMATO, MAGENTA)[i % 2]; rows = [("flat", mf.lathe([(2.4, 0), (2.4, 0.8), (1.7, 1.0), (1.75, 5.2), (2.2, 5.4), (2.2, 6.0), (1.7, 6.2), (1.3, 7.2), (0.5, 7.8), (0.5, 8.5), (0.01, 8.6)], 12), c), ("pics", bent("hydrant%d" % (i % 2), 2.9, 3.1, 1.80, 3.4, 4), 1.0)]
    for sg in (-1, 1):
        rows += [("flat", moved(mf.cylinder(0.85, 1.3, 8), sg * 1.5, 3.0, 0, rz=-90 * sg), c), ("flat", moved(mf.disc(0.6, 8), sg * 2.85, 3.0, 0, rz=-90 * sg), YELLOW)]
    return place(rows, k=k)


def lamp_head(on=0, k=1.0):
    """The head of a walking traffic light: rows (still), rows (its lamps, `on` = which one is awake)."""
    w, h, d = 11.0, 30.0, 8.0; still = [("flat", mf.box(w, h, d, 1.2), "#2a2150"), ("flat", facing(plate([(-w / 2 - 1.2, -1.2), (w / 2 + 1.2, -1.2), (w / 2 + 1.2, h + 1.2), (-w / 2 - 1.2, h + 1.2)], d * 0.30), (0, 0, -1)), YELLOW), ("flat", facing(plate([(-w / 2 - 1.2, -1.2), (w / 2 + 1.2, -1.2), (w / 2 + 1.2, h + 1.2), (-w / 2 - 1.2, h + 1.2)], d * 0.33, front=1), (0, 0, 1)), ORANGE)]; lamps = []
    for j, y in enumerate((25.0, 15.0, 5.0)):
        for back in (0, 1):
            still += [("flat", moved(both(shell([4.6, 4.6], [0.0, 3.2], -100, 100, 10), 0.2), 0, y, (d / 2 + 0.1) * (1 if back else -1), rx=90 if back else -90, ry=0 if not back else 0), INK)]
            lamps.append(("neon", moved(pic("lens%d" % (j + (3 if j == on else 0)), 8.6, 8.6), 0, y, -(d / 2 + 0.12)).rotate(0, 180 * back, 0), 1.0))
    return place(still, k=k), place(lamps, k=k)


def striped(A, B, r, cols, n=8, seg=10):
    """A stocking from A to B."""
    A, B = V(A), V(B); q = [A + (B - A) * i / n for i in range(n + 1)]; return [("flat", struts([q[i] for i in range(n) if i % 2 == j], [q[i + 1] for i in range(n) if i % 2 == j], r, seg), cols[j]) for j in (0, 1)]


def shoe(k=1.0, col=TOMATO, sole=CREAM):
    """A sneaker, its toe toward -z, the ankle at the origin."""
    body = [(3.4, 0), (3.6, -3.4), (-7.0, -3.4), (-7.6, -1.6), (-4.4, 0.0), (-2.6, 2.2), (2.8, 2.2)]; P = lambda q, w: facing(prims.extrude_xy([(-a, b) for a, b in q], w).rotate(0, -90, 0), None)      # noqa: E731
    return place([("flat", P(body, 5.2), col), ("flat", P([(3.9, -3.2), (3.9, -4.7), (-7.6, -4.7), (-8.0, -3.2)], 5.8), sole), ("flat", P([(-4.6, -3.0), (-7.4, -3.0), (-7.75, -1.5), (-5.6, -0.4)], 5.4), sole), ("flat", struts([(-2.3, 0.8 - 0.9 * i, -2.2 - 1.0 * i) for i in range(3)], [(2.3, 1.0 - 0.9 * i, -2.2 - 1.0 * i) for i in range(3)], 0.34, 4), INK)], k=k)


def washer(w=18.0, i=0, deep=8.0):
    """A washing machine, its feet at y = 0. Rows, then the drum (front at the origin, turns about z), its middle and radius."""
    h = w * 340 / 300; m = pic("washer%d" % (i % 2), w, h, 0, h / 2); c = (MINT, "#ffb0cc")[i % 2]; x = w / 2; rows = [("pics", m, 1.0), ("flat", mf.concat([panel((x, 0), (x, deep), 0, h), panel((-x, deep), (-x, 0), 0, h)]), tk.rgb(c) * 0.8), ("flat", lid(-x, x, 0, deep, h), c)]
    R = 0.302 * w; cy = 0.40 * h; drum = [("pics", pic("suds%d" % (i % 2), 2 * R, 2 * R).move(0, 0, -0.12), 1.0)]; return rows, drum, cy, R


def loco(k=1.0):
    """The night express, front toward -z, 11 m wide, middle of the car at the origin."""
    w, h, L = 11.0, 11.0, 24.0; q = [(-w / 2, -h / 2 + 1), (-w / 2 + 1, -h / 2), (w / 2 - 1, -h / 2), (w / 2, -h / 2 + 1), (w / 2, h / 2 - 2.4), (w / 2 - 2.4, h / 2), (-w / 2 + 2.4, h / 2), (-w / 2, h / 2 - 2.4)]; rows = [("flat", facing(prims.extrude_xy(q, L), None), TOMATO), ("neon", pic("express", w * 1.06, h * 1.06).move(0, 0, -L / 2 - 0.12), 1.0)]
    rows += [("flat", mf.cylinder(1.3, 3.2, 10).move(0, h / 2, -L * 0.30), YELLOW), ("flat", mf.cylinder(1.9, 0.9, 10).move(0, h / 2 + 3.0, -L * 0.30), INK), ("glow", octa([(sg * (w / 2 - 1.0), h / 2 - 0.9, z) for sg in (-1, 1) for z in np.arange(-L / 2 + 2, L / 2, 4.0)], 0.55), "#fff0a8")]
    for sg in (-1, 1):                                                       # a cab window with the driver's friends in it, a yellow lightning stripe down the side
        rows += [("neon", moved(strip("coach0", 15.0, 6.6, 0, 0, 0.02, 0.44), sg * (w / 2 + 0.10), 0.0, 3.0, ry=-90 * sg), 1.0), ("flat", moved(facing(plate([(-11.6, -3.6), (0.5, -3.6), (-1.5, -1.4), (11.6, -4.6), (11.6, -5.2), (-1.0, -4.6), (0.0, -4.9), (-11.6, -4.6)], 0), (0, 0, -1)), sg * (w / 2 + 0.16), 0.2, 0, ry=-90 * sg), YELLOW)]
    return place(rows, k=k)


def coach(pose=0, L=36.0, k=1.0):
    """A coach full of dancers: rows (still), rows (its sides in one of two poses)."""
    w, h = 10.6, 10.6; q = [(-w / 2, -h / 2 + 1), (-w / 2 + 1, -h / 2), (w / 2 - 1, -h / 2), (w / 2, -h / 2 + 1), (w / 2, h / 2 - 2.4), (w / 2 - 2.4, h / 2), (-w / 2 + 2.4, h / 2), (-w / 2, h / 2 - 2.4)]; sh = L * 196 / 1000
    still = [("flat", facing(prims.extrude_xy(q, L), None), TOMATO), ("glow", octa([(sg * (w / 2 - 1.0), h / 2 - 0.9, z) for sg in (-1, 1) for z in np.arange(-L / 2 + 2, L / 2, 4.0)], 0.55), "#fff0a8")] + [("flat", cbox(3, 4, 3.4).move(0, -h / 4, L / 2 + 1.4), INK)]
    side = [("neon", moved(pic("coach%d" % pose, L * 0.985, sh * 1.04, flip=False), sg * (w / 2 + 0.10), -0.55, 0, ry=-90 * sg), 1.0) for sg in (-1, 1)]; return place(still, k=k), place(side, k=k)


def bigneon(P, col, r=1.1, dark=True):
    """A neon tube along points, with a white heart."""
    P = np.asarray(P, float); return ([("flat", path_bar(P + [0, 0, r * 0.9], r * 2.0, 5), "#241046")] if dark else []) + [("glow", path_bar(P, r, 6), col), ("glow", path_bar(P - [0, 0, r * 0.75], r * 0.42, 4), "#fffbe8")]


def crane(H, reach, col=YELLOW, back=0.35, k=1.0):
    """A tower crane, its arm toward -z at height H."""
    a, b, r = [], [], []; w = 2.2
    for y in np.arange(0, H, 6.0):
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            a.append((sx * w, y, sz * w)); b.append((-sz * w, y + 6, sx * w)); r.append(0.34)
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        a.append((sx * w, 0, sz * w)); b.append((sx * w, H + 2, sz * w)); r.append(0.55)
    z0, z1 = reach * back, -reach
    for sx, y in ((-1.8, 0), (1.8, 0), (0, 3.6)):
        a.append((sx, H + 2 + y, z0)); b.append((sx, H + 2 + (y if y == 0 else y * 0.6), z1)); r.append(0.55)
    for i, z in enumerate(np.arange(z1, z0, 5.0)):
        a += [(-1.8, H + 2, z), (1.8, H + 2, z)]; b += [(0, H + 5.4, z + 2.5)] * 2; r += [0.28] * 2; a += [(0, H + 5.4, z + 2.5)] * 2; b += [(-1.8, H + 2, z + 5), (1.8, H + 2, z + 5)]; r += [0.28] * 2
    a += [(0, H + 5, 0), (0, H + 15, 0), (0, H + 15, 0)]; b += [(0, H + 15, 0), (0, H + 5, z1 * 0.72), (0, H + 5, z0 * 0.9)]; r += [0.7, 0.24, 0.24]
    return place([("flat", struts(a, b, r, 4), col), ("flat", cbox(5, 5, 6).move(0, H - 0.6, z0 - 3), INK), ("flat", cbox(5, 5.2, 5, 0.5).move(3.6, H - 0.4, -3), CREAM)], k=k)


def discoball(r=7.0, seg=18, rings=10):
    """Facets in four tints, a cap."""
    m = mf.sphere(r, seg, rings); g = np.random.default_rng(2); I = m.I.reshape(-1, 3); P = m.P[I].reshape(-1, 3); n = np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3]); out = mf.Mesh(P, np.arange(len(P)).reshape(-1, 3), np.repeat(tk.unit(n), 3, 0), np.zeros((len(P), 2))); out = facing(out, None); mid = P.reshape(-1, 3, 3).mean(1)
    cell_ = np.floor((np.arctan2(mid[:, 0], mid[:, 2]) / TAU * seg) % seg).astype(int) + 31 * np.floor(np.arccos(np.clip(mid[:, 1] / np.maximum(np.linalg.norm(mid, axis=1), 1e-6), -1, 1)) / math.pi * rings).astype(int); pal = np.stack([tk.rgb(c) for c in (CREAM, "#d8c8ff", "#a88af0", "#6a4ad0", "#ffc0e0", CYAN)]); w = {q: pal[g.integers(6)] for q in np.unique(cell_)}; out.C[:, :3] = np.repeat(np.float32([w[q] for q in cell_]), 3, 0)
    return [("glow", out, 0.92), ("flat", mf.cylinder(r * 0.22, r * 0.25, 10).move(0, r * 0.95, 0), INK)]


def blimp(L=62.0, r=15.0):
    """A blimp that likes what it sees: nose toward -z, a gondola with a crowd."""
    rows = [("flat", egg(r, r, L / 2, 16, 12, (MAGENTA, CREAM, VIOLET, CREAM)), None), ("neon", on_ball("blimp", r * 2.0, r * 1.6, r, r, L / 2, 6, 8, 1.012), 1.0)]
    for a in range(4):
        f = plate([(r * 0.30, -9), (r * 1.10, -7), (r * 1.10, 3), (r * 0.62, 9)], 0.0); f = moved(f, ry=0).rotate(90, 0, 0); rows.append(("flat", moved(both(facing(f, None), 0.6), 0, 0, L * 0.42, rz=45 + 90 * a), (TOMATO, YELLOW)[a % 2]))
    rows += [("flat", cbox(6, 5, 18, 0.8).move(0, -r - 2.0, -2), YELLOW), ("glow", octa([(sg * 3.1, -r - 1.6, z) for sg in (-1, 1) for z in np.arange(-9, 6, 2.6)], 0.9), "#fff3b0"), ("glow", octa([(r * 1.01 * math.sin(a), r * 1.01 * math.cos(a), 0) for a in np.arange(20) * TAU / 20], 0.7), "#ffe27a")]
    return rows


def tug(i=0, k=1.0):
    """A tug boat, bow toward -z, water line at y = 0."""
    c = (TOMATO, TEAL)[i % 2]; hull = grid_mesh(np.stack([[(sg * wx, y, z) for z, wx in zip((-11, -8.5, -4, 2, 8, 10), ws)] for sg, y, ws in ((-1, 5.2, (0.6, 4.2, 5.4, 5.6, 5.0, 4.2)), (-1, 1.6, (0.3, 3.6, 5.0, 5.2, 4.6, 3.8)), (-1, -2.4, (0.1, 1.8, 3.2, 3.4, 3.0, 2.0)), (1, -2.4, (0.1, 1.8, 3.2, 3.4, 3.0, 2.0)), (1, 1.6, (0.3, 3.6, 5.0, 5.2, 4.6, 3.8)), (1, 5.2, (0.6, 4.2, 5.4, 5.6, 5.0, 4.2)))]).astype(float)); m = hull; out = m.P.astype(float) - [0, 4, 0]; m = m if (m.N * out).sum() > 0 else (m.flip() or m); m = facing(m, None)
    dk = [(-0.6, -11), (0.6, -11), (4.2, -8.5), (5.4, -4), (5.6, 2), (5.0, 8), (4.2, 10), (-4.2, 10), (-5.0, 8), (-5.6, 2), (-5.4, -4), (-4.2, -8.5)]; deck = moved(plate([(a, b) for a, b in dk], 0.0), rx=90); deck = facing(deck, (0, 1, 0)).move(0, 5.0, 0)
    rows = [("flat", m, c), ("flat", deck, "#e8a85a"), ("flat", panel((4.2, 10), (-4.2, 10), -1, 5.2, inward=False), c), ("flat", cbox(6.2, 5.5, 7, 0.5).move(0, 7.5, 1.0), CREAM), ("flat", cbox(7.2, 0.9, 8.2).move(0, 10.6, 1.0), INK), ("flat", mf.cylinder(1.3, 5.0, 10).move(0, 10.6, 3.0), c), ("flat", mf.cylinder(1.5, 1.2, 10).move(0, 14.8, 3.0), INK), ("pics", pic("boat%d" % (i % 2), 5.6, 4.9, 0, 7.6).move(0, 0, -2.62), 1.0)]
    rows += [("flat", octa([(sg * 5.6, 3.2, z) for sg in (-1, 1) for z in (-5, 0, 5)], 1.1), INK)]; return place(rows, k=k)


def lift(w=16.0, i=0):
    """A window cleaners' lift with two of the crew dancing on it (pose = i)."""
    rows = [("flat", cbox(w, 1.2, 5.0).move(0, 0, 0), (TOMATO, CYAN)[i % 2]), ("flat", cbox(w + 1, 0.6, 0.5).move(0, 4.4, -2.4), YELLOW), ("flat", struts([(x, 0, -2.4) for x in np.linspace(-w / 2, w / 2, 7)], [(x, 4.4, -2.4) for x in np.linspace(-w / 2, w / 2, 7)], 0.22, 4), YELLOW), ("flat", mf.lathe([(1.0, 0.6), (1.4, 3.0)], 10).move(w * 0.36, 0, 0), CYAN), ("glow", octa([(w * 0.36 + a, 3.6 + b, c) for a, b, c in ((0, 0, 0), (0.9, 0.3, 0.3), (-0.8, 0.2, -0.2), (0.2, 0.9, 0.1))], 0.9), "#f0faff")]
    return rows


# =============================================================================================== KING CONGA himself: the campaign's own model, his arms posed for the drums
SKIN = 150.0                                                                 # metres that the skin texture stands for (the preview picks its mip level by this)


class Foe(object):
    """A foe of the campaign, read from its file: skin, bones, clips (world matrices of every bone per frame, 20 a second)."""

    def __init__(self, path):
        b = open(path, "rb").read(); mg, ver, nv, ni, nb, nc, _ = struct.unpack_from("<7I", b, 0); assert mg == 0x46544950 and ver == 1; o = 28
        v = np.frombuffer(b, np.dtype([("p", "<f4", 3), ("n", "<f4", 3), ("uv", "<f4", 2), ("c", "u1", 4), ("b", "u1", 4), ("w", "u1", 4)]), nv, o); o += 44 * nv; self.P, self.N, self.UV, self.B, self.W = v["p"].astype(float), v["n"].astype(float), v["uv"].astype(float), v["b"].astype(int), v["w"].astype(float)
        self.F = np.frombuffer(b, "<u4", ni, o).reshape(-1, 3).astype(np.int64); o += 4 * ni; self.bones, self.parent, lp, lr = [], [], [], []
        for _ in range(nb):
            self.bones.append(b[o:o + 24].rstrip(b"\0").decode()); q = struct.unpack_from("<i7f", b, o + 24); self.parent.append(q[0]); lp.append(q[1:4]); lr.append(q[4:]); o += 56
        self.bind = self.world(np.array(lr)[None], np.array(lp)[None], np.ones((1, nb, 3)))[0]; self.inv = np.linalg.inv(self.bind); self.clips = {}
        for _ in range(nc):
            n = b[o:o + 24].rstrip(b"\0").decode(); _, _, F, E = struct.unpack_from("<fIII", b, o + 24); o += 40; a = np.frombuffer(b, "<f4", F * nb * 10, o).reshape(F, nb, 10).astype(float); o += 40 * F * nb + 24 * E; self.clips[n] = dict(M=self.world(a[..., :4], a[..., 4:7], a[..., 7:]))

    def world(self, q, p, s):
        x, y, z, w = (q[..., i] for i in range(4)); L = np.zeros(q.shape[:-1] + (4, 4)); L[..., 3, 3] = 1; R = np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2); L[..., :3, :3] = R * s[..., None, :]; L[..., :3, 3] = p; W = L.copy()
        for i, k in enumerate(self.parent):
            if k >= 0:
                W[:, i] = W[:, k] @ L[:, i]
        return W


def see_open(T, n, reach=14.0):
    """How many of ten rays from each triangle get away: only skin that sees the open gets a hull, no lines between his teeth."""
    C = T.mean(1); n = tk.unit(n); b = tk.BVH(T.astype(np.float32)); g = np.random.default_rng(1); free = np.zeros(len(C))
    for _ in range(10):
        free += ~b.occluded(C + n * 0.05, tk.unit(n + 0.9 * tk.unit(g.normal(size=n.shape))), reach)
    return free


def lining(m, c, r):
    """The inside of a sleeve: the skin within r of c once more, turned inside out."""
    P = m.P.astype(float); k = np.linalg.norm(P[m.I].mean(1) - V(c), axis=1) < r; u = np.unique(m.I[k]); at = np.zeros(len(P), int); at[u] = np.arange(len(u)); return mf.Mesh(P[u], at[m.I[k]][:, ::-1], -m.N[u], P[u][:, :2])


class Kong(object):
    """Own axes of the model: +z = where he looks, his right hand at +x. Everything that leaves this class is scaled by K and turned to look toward -z."""

    def __init__(self, K=3.6):
        self.f = f = Foe(os.path.join(art.KONG, "foe.bytes")); self.K = K; self.ix = {n: i for i, n in enumerate(f.bones)}; self.dom = f.B[np.arange(len(f.P)), f.W.argmax(1)]

    def clip(self, name, t):
        c = self.f.clips[name]["M"]; return c[min(int(round(t * 20)), len(c) - 1)].copy()

    def kids(self, name):
        out = {self.ix[name]}
        for i, p in enumerate(self.f.parent):
            if p in out:
                out.add(i)
        return sorted(out)

    def borrow(self, M, src, root, names):
        """Bones `names` as they stand in pose src, carried by bone `root` of M."""
        r = self.ix[root]; Q = M[r] @ np.linalg.inv(src[r])
        for n in names:
            for i in self.kids(n):
                M[i] = Q @ src[i]
        return M

    @staticmethod
    def swing(a, b):
        """The smallest turn that brings direction a to b."""
        a, b = tk.unit(V(a)), tk.unit(V(b)); v = np.cross(a, b); c = float(a @ b); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c) if c > -0.9999 else np.diag([-1.0, 1, -1])

    def reach(self, M, side, elbow, wrist, tip):
        """Puts an arm: directions (own axes) of the upper arm, the forearm and the hand; the bones keep their lengths."""
        a, e, h = (self.ix[n + side] for n in ("arm", "fore", "hand")); m0, m1 = self.ix["ixa" + side], self.ix["mda" + side]; p, q, r, k = M[a][:3, 3].copy(), M[e][:3, 3].copy(), M[h][:3, 3].copy(), (M[m0][:3, 3] + M[m1][:3, 3]) / 2; Pe = p + tk.unit(V(elbow)) * np.linalg.norm(q - p); Pw = Pe + tk.unit(V(wrist)) * np.linalg.norm(r - q); old = M.copy()
        for i, R, a0, a1 in ((a, self.swing(q - p, elbow), p, p), (e, self.swing(r - q, wrist), q, Pe)):
            T = np.eye(4); T[:3, :3] = R; T[:3, 3] = a1 - R @ a0; M[i] = T @ old[i]
        T = np.eye(4); T[:3, :3] = self.swing(k - r, tip); T[:3, 3] = Pw - T[:3, :3] @ r
        for i in self.kids("hand" + side):
            M[i] = T @ old[i]
        return M

    def mesh(self, M, bones, pivot=(0, 0, 0), soft=0.02, but=()):
        """The skin that hangs on `bones` (names), posed by M, round `pivot` (own axes); a little overlap at the joints. but: leave out every triangle that these bones touch."""
        f = self.f; S = np.zeros(len(f.bones)); S[[self.ix[b] for b in bones]] = 1.0; W = f.W / 255.0; w = (W * S[f.B]).sum(1); k = (w[f.F] > soft).any(1); S[:] = 0.0; S[[self.ix[b] for b in but]] = 1.0; k &= ~((W * S[f.B]).sum(1)[f.F] > 0.004).any(1); X = M @ f.inv; H = np.c_[f.P, np.ones(len(f.P))]; P = np.einsum("nk,nkij,nj->ni", W, X[f.B][:, :, :3, :], H); N = tk.unit(np.einsum("nk,nkij,nj->ni", W, X[f.B][:, :, :3, :3], f.N.astype(float)))
        P = (P - V(pivot)) * self.K * [-1, 1, -1]; N = N * [-1, 1, -1]; m = mf.Mesh(P, f.F[k], N, f.UV * SKIN); m = facing(m, None); used = np.unique(m.I); at = np.zeros(len(m.P), int); at[used] = np.arange(len(used)); return mf.Mesh(m.P[used], at[m.I], m.N[used], m.UV[used])

    def rows(self, m, ink=0.9, cell=2.0, dome=0.0):
        """Skin plus its ink hull: the same surface with fewer triangles, blown up a little and turned inside out."""
        with multiprocessing.get_context("fork").Pool(1) as pool:            # in a child: no ray thread may start here before the picture workers do
            free = pool.apply(see_open, (m.P[m.I].astype(float), m.N[m.I].astype(float).mean(1)))
        J = m.I[free >= 4]; key = np.floor(m.P / cell).astype(int); u, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1); n = np.bincount(inv).astype(float)[:, None]; P = np.zeros((len(u), 3)); N = np.zeros((len(u), 3)); np.add.at(P, inv, m.P); np.add.at(N, inv, m.N); P /= n; N = tk.unit(N); I = inv[J]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 2] != I[:, 0])]; _, at = np.unique(np.sort(I, 1), axis=0, return_index=True); I = I[at]
        h = mf.Mesh(P + N * ink, I, N, np.zeros((len(P), 2))); h = facing(h, None); h.I = h.I[:, ::-1].copy(); return [("kong", m, 1.0), ("ink", h, INK)] + (self.cap(m, dome) if dome else [])

    @staticmethod
    def cap(m, dome):
        """Closes the open end of a limb that starts at the origin: a ball in the rim, so that nobody looks into his sleeve."""
        _, w = np.unique(np.round(m.P * 50), axis=0, return_inverse=True); w = w.reshape(-1); I = w[m.I]; e = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); v = np.concatenate([m.I[:, [0, 1]], m.I[:, [1, 2]], m.I[:, [2, 0]]]); _, inv, n = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); rim = v[(n[inv.reshape(-1)] == 1) & (e[:, 0] != e[:, 1])]; P = m.P.astype(float)
        rim = rim[np.linalg.norm(P[rim].mean(1), axis=1) < 26.0]; c = P[rim].mean((0, 1)); r = np.linalg.norm(P[rim].reshape(-1, 3) - c, axis=1); print("    sleeve", np.round(c, 1), "rim %.1f to %.1f" % (r.min(), r.max()))
        return [("kong", knit(float(r.max()) * 1.1, 16, 11).move(*c), 1.0), ("flat", lining(m, c, 1.3 * r.max()), "#e2603a")]

    def own(self, p):
        """A point in his own axes, as the props see it."""
        return V(p) * self.K * [-1, 1, -1]


def knit(r, seg, rings, at=(0.122, 0.136), k=0.030):
    """A ball in his own orange knitting: a plain patch of his skin (at: its middle, k: its half width) laid over it from both sides."""
    m = mf.sphere(r, seg, rings); m.UV = np.stack([at[0] + k * m.N[:, 0], at[1] + k * m.N[:, 1]], 1) * SKIN; return m


def hand_outline(k=1.0, n=7):
    """An open hand, thumb out, as a smooth outline: palm down at the bottom."""
    def tip(cx, cy, r, a0, a1):
        return [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.radians(np.linspace(a0, a1, n))]
    P = [(-9.5, -26), (-10.5, -12)] + [(-20.5, -2.5)] + tip(-23.0, 3.6, 3.6, 215, 60) + [(-12.0, -1.0), (-10.8, 2.0)] + tip(-10.0, 22.5, 3.3, 190, 5) + [(-5.2, 6.0)] + tip(-2.0, 27.0, 3.4, 178, 2) + [(1.6, 6.2)] + tip(5.4, 24.0, 3.3, 176, 0) + [(8.4, 5.0)] + tip(12.0, 17.0, 3.0, 175, -8) + [(12.0, -10), (9.5, -26)]; return np.array(P, float) * k
