"""Shape helpers and props for the CEASEFIRE track. A prop is a list of (material key, mesh, tint) round its own origin; it looks toward -z (at the pilot) and
stands on y = 0 unless it says otherwise. Keys: camo plate flat conc quilt scrap mirror water disco = painted, pics = the picture sheet, glow = shines."""
import math

import numpy as np

import trackkit as tk
from trackkit import V, mf, moved
from mapforge import prims

import ceasefire_art as art
from ceasefire_art import AQUA, CORAL, CREAM, FLAMINGO, INK, KHAKI, MINT, MUSTARD, NAVY, OLIVE, PINE, PLUM, TEAL, TOMATO
import star_jar_kit as base
from star_jar_kit import carve, cbox, facing, grid_mesh, octa, on, path_bar, pipe_along, plate, ring_skin, sag, shell, struts  # noqa: F401

base.art = art                                                               # pic, two, upright now cut from this track's sheet
pic, two, upright = base.pic, base.two, base.upright
TAU = 2 * math.pi
UV_ = lambda name: art.cell(name)                                             # noqa: E731


def place(rows, x=0.0, y=0.0, z=0.0, yaw=0.0, pitch=0.0, roll=0.0, k=1.0, tint=None):
    """A turned, moved, scaled copy of a prop."""
    out = []
    for r in rows:
        m = moved(r[1], x, y, z, rx=pitch, ry=yaw, rz=roll, scale=k); out.append((r[0], m, r[2] if len(r) > 2 else None))
    return out


def painted(m, col):
    """The mesh with its color baked into the vertices, so that parts of many colors can share a row."""
    return tk.tinted(m.copy(), col)


def turned(m):
    """The same sheet, seen from its other side."""
    q = m.copy(); q.flip(); return q


def both(m, gap=0.24):
    """A sheet seen from both sides: two skins a hand apart, so that they never fight for the same depth."""
    a, b = m.copy(), m.copy(); a.P += np.float32(a.N * gap / 2); b.flip(); b.P += np.float32(b.N * gap / 2); return mf.concat([a, b])


def bent(name, w, h, R, cy=0.0, n=6, back=False):
    """A picture wrapped round an upright cylinder of radius R, looking toward -z."""
    m = pic(name, w, h, 0, cy, nx=n, ny=1); a = m.P[:, 0] / R; m.P = np.float32(np.stack([R * np.sin(a), m.P[:, 1], -R * np.cos(a)], 1)); m.N = np.float32(np.stack([np.sin(a), 0 * a, -np.cos(a)], 1)); m = facing(m, None); return m.rotate(0, 180, 0) if back else m


def on_ball(name, w, h, rx, ry, rz, up=0.0, n=8, grow=1.02):
    """A picture laid on the front (-z) of an ellipsoid; w, h in metres, up = degrees above its equator."""
    m = pic(name, w, h, nx=n, ny=n); a, b = m.P[:, 0] / ((rx + rz) / 2), m.P[:, 1] / ry + math.radians(up); d = np.stack([np.sin(a) * np.cos(b), np.sin(b), -np.cos(a) * np.cos(b)], 1); m.P = np.float32(d * [rx * grow, ry * grow, rz * grow]); m.N = np.float32(tk.unit(d / [rx, ry, rz])); return facing(m, None)


def egg(rx, ry, rz, seg=20, rings=10, stripes=None):
    """An ellipsoid with its long seams along z; stripes: colors that take turns round it (a balloon's gores)."""
    th = np.linspace(0, math.pi, rings + 1); a = np.linspace(0, TAU, seg + 1); T, A = np.meshgrid(th, a, indexing="ij"); d = np.stack([np.sin(T) * np.cos(A), np.sin(T) * np.sin(A), -np.cos(T)], 2); G = d * [rx, ry, rz]
    if stripes is None:
        m = grid_mesh(G, out=d.reshape(-1, 3)); m.N = np.float32(tk.unit(d.reshape(-1, 3) / [rx, ry, rz])); return facing(m, None)
    out = []
    for j in range(seg):
        m = grid_mesh(G[:, j:j + 2], out=d[:, j:j + 2].reshape(-1, 3)); m.N = np.float32(tk.unit(d[:, j:j + 2].reshape(-1, 3) / [rx, ry, rz])); out.append(painted(facing(m, None), stripes[j % len(stripes)]))
    return mf.concat(out)


def bloom(r, n=9, petal=CREAM, heart=MUSTARD, r0=0.26, cup=0.12, ink=0.05, depth=0.0, seed=0):
    """A flower that looks toward -z: solid petals with an ink rim behind them. Returns prop rows (flat)."""
    g = np.random.default_rng(seed); rows = []; q = np.linspace(-1, 1, 9); w = r * 1.02 * math.sin(math.pi / n) * 1.10
    for i in range(n):
        a = 360 / n * i + g.uniform(-3, 3); L = r * g.uniform(0.94, 1.05)
        rim = lambda e: [(-w * 0.45 - e, r * r0 * 0.6), (w * 0.45 + e, r * r0 * 0.6)] + [((w + e) * math.cos(u) * (1.0 if u > 0 else 0.86), L - w + (w + e) * math.sin(u)) for u in np.linspace(-0.5, math.pi + 0.5, 10)]  # noqa: E731
        for e, z, c in ((ink * r, 0.02 * r, INK), (0.0, 0.0, petal)):
            m = plate(rim(e), z, depth=depth if e == 0 else 0.0); m.P[:, 2] -= np.float32(cup * r * (np.hypot(m.P[:, 0], m.P[:, 1]) / r) ** 2); m.recompute_normals(smooth=True); m = moved(facing(m, (0, 0, -1)) if depth <= 0 else facing(m, None), rz=a); rows.append(("flat", painted(m, c), None))
    heart_ = mf.sphere(r * r0, 14, 7).scale(1, 1, 0.55).move(0, 0, -0.04 * r); rows += [("flat", heart_, heart), ("flat", moved(tk.ring_pipe(r * r0, r * 0.035, 20, 4), 0, 0, -0.02 * r), INK)]
    del q; return rows


def stadium(L, H, n=7):
    """Outline of a tank track in (z, y), standing on y = 0, counterclockwise."""
    r = H / 2; a = np.linspace(-math.pi / 2, math.pi / 2, n); return np.concatenate([np.stack([L / 2 - r + r * np.cos(a), r + r * np.sin(a)], 1), np.stack([-L / 2 + r - r * np.cos(a), r - r * np.sin(a)], 1)])


def track_loop(L, H, w):
    """One caterpillar: the printed belt round it, ink sides, wheels."""
    P = stadium(L, H); Q = np.concatenate([P, P[:1]]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); u0, v0, u1, v1 = UV_("tread"); G = np.stack([np.stack([np.full(len(Q), sg * w / 2), Q[:, 1], Q[:, 0]], 1) for sg in (-1, 1)], 1); uv = np.stack([np.stack([u0 + (u1 - u0) * d / d[-1], np.full(len(Q), v)], 1) for v in (v0, v1)], 1).reshape(-1, 2)
    c = np.array([0, H / 2, 0]); out = G.reshape(-1, 3) - c; out[:, 0] = 0; out[:, 2] = np.where(np.abs(out[:, 2]) < L / 2 - H / 2, 0, out[:, 2]); m = grid_mesh(G, uv=uv, out=out); rows = [("pics", facing(m, None), 1.0)]
    for sg in (-1, 1):
        s = plate([(p[0], p[1]) for p in P * [1, 1]], 0.0); s = moved(s, sg * w / 2, 0, 0, ry=90 if sg < 0 else -90); rows.append(("flat", facing(s, (sg, 0, 0)), INK)); n = max(3, int(L / H) + 1)
        for k in range(n):
            z = -L / 2 + H / 2 + (L - H) * k / (n - 1); rows.append(("pics", facing(moved(pic("wheel", H * 0.72, H * 0.72), sg * (w / 2 + 0.06), H / 2, z, ry=90 if sg < 0 else -90), (sg, 0, 0)), 1.0))
    return rows


def bouquet(k=1.0, names=("poppies", "daisies")):
    """Flowers standing up out of a muzzle at the origin."""
    return [("pics", facing(moved(pic(names[i % len(names)], 5.6 * k, 5.6 * k, 0, 2.5 * k), ry=90 * i), None), 1.05) for i in range(2)]


def tank(col=OLIVE, face=0, hat=TOMATO, pitch=48.0, barrel=9.0):
    """A tank with a face; the gun is its nose and holds a bouquet. 12 m wide, 16 long, 14 high without flowers."""
    rows = []
    for sg in (-1, 1):
        rows += place(track_loop(16.0, 5.0, 3.2), sg * 4.7, 0, 0)
    hull = moved(plate([(-8.4, 4.2), (6.6, 3.0), (8.2, 5.0), (6.8, 7.8), (-7.0, 7.8)], -3.0, depth=6.0), ry=90); hull = facing(hull, None); body = mf.concat([facing(moved(prims.extrude_xy([(-8.4, 4.2), (6.6, 3.0), (8.2, 5.0), (6.8, 7.8), (-7.0, 7.8)], 6.0), ry=90), None), cbox(12.4, 0.7, 14.6, 0.2).move(0, 5.7, 0)]); del hull
    rows += [("camo", body, col), ("flat", cbox(12.6, 0.25, 14.8).move(0, 5.25, 0), INK)]
    prof = [(5.0, 7.8), (5.6, 8.6), (5.5, 12.2), (4.6, 13.8), (0.01, 14.3)]; rows += [("flat", mf.lathe(prof, 18), col), ("flat", mf.cylinder(5.7, 0.5, 18, False).move(0, 8.4, 0), INK), ("pics", bent("tankface%d" % face, 9.6, 5.4, 5.72, 11.0), 1.05)]
    a = math.radians(pitch); d = V(0, math.sin(a), -math.cos(a)); b = V(0, 11.4, -5.0); X = tk.rot_euler(90 - pitch, 180, 0)[:3, :3]; g = [("camo", mf.lathe([(0.85, 0), (0.75, barrel * 0.86), (1.35, barrel * 0.88), (1.35, barrel)], 10), col), ("flat", mf.disc(1.35, 10).move(0, barrel, 0), INK), ("flat", mf.cylinder(0.95, 0.5, 10, False).move(0, barrel * 0.4, 0), INK)] + [(r[0], r[1].move(0, barrel - 0.3, 0), r[2]) for r in bouquet(0.95)]
    for r in g:
        m = r[1].copy(); m.P = np.float32(m.P @ X.T + b); m.N = np.float32(m.N @ X.T); rows.append((r[0], m, r[2]))
    del d; rows += [("flat", mf.cone(1.9, 5.2, 10, False).move(1.8, 13.8, 1.0), hat), ("flat", octa([(1.8, 19.2, 1.0)], 0.9), CREAM)]
    return rows


def whale(k=0, L=42.0, r=11.0, cols=(FLAMINGO, "#ff86a6")):
    """A barrage balloon that would rather sleep: nose toward -z, middle at the origin."""
    rows = [("flat", egg(r, r * 0.92, L / 2, 16, 10, cols), None), ("pics", on_ball("whale%d" % k, r * 1.95, r * 1.52, r, r * 0.92, L / 2, 0, 10, 1.03), 1.0)]
    F = [(r * 0.30, L * 0.20), (r * 1.25, L * 0.36), (r * 1.55, L * 0.52), (r * 1.10, L * 0.50), (r * 0.25, L * 0.44)]      # (out, back)
    for q in (90, 210, 330):
        rows.append(("flat", facing(moved(facing(moved(prims.extrude_xy([(x, -z) for x, z in F], 1.3), rx=-90), None), rz=q), None), cols[1]))
    rows += [("flat", moved(tk.ring_pipe(r * 0.99, 0.35, 24, 3).scale(1, 0.92, 1), 0, 0, z), INK) for z in (0.0,)]
    return rows


def boot(col=TOMATO, sole=INK, leg=16.0, stripes=(CREAM, TEAL)):
    """A big boot on a striped stocking: hangs from the hip at the origin, toe toward -z. The sole is 13 m below the knee."""
    y = -leg; S = [(4.2, y), (-4.4, y), (-5.0, y - 6.2), (-11.0, y - 8.0), (-12.4, y - 10.4), (-11.8, y - 12.0), (4.6, y - 12.0), (4.4, y - 6.0)]; up = moved(prims.extrude_xy([(-a, b) for a, b in S], 6.6), ry=90); sl = moved(prims.extrude_xy([(-a, b) for a, b in [(5.0, y - 12.0), (-12.8, y - 12.0), (-12.8, y - 14.0), (-2.0, y - 14.0), (-1.0, y - 13.2), (0.6, y - 13.2), (0.8, y - 15.0), (5.2, y - 15.0)]], 7.4), ry=90)
    rows = [("camo", facing(up, None), col), ("flat", facing(sl, None), sole), ("flat", mf.disc(3.5, 12), INK), ("flat", cbox(7.4, 1.6, 9.8, 0.3).move(0, y + 0.4, 0), CREAM)]; n = 7; h = leg / n
    for i in range(n):
        rows.append(("flat", mf.cylinder(3.3, h, 12, False, 3.5).move(0, -leg + i * h, 0), stripes[i % 2]))
    for i in range(4):
        rows.append(("flat", cbox(4.8, 0.5, 0.5).move(0, y - 1.6 - i * 1.3, -4.9 - i * 0.14), CREAM))
    rows.append(("flat", facing(moved(prims.extrude_xy([(-a_, b) for a_, b in [(5.0, y - 11.4), (-12.6, y - 11.4), (-12.6, y - 12.6), (5.0, y - 12.6)]], 7.7), ry=90), None), MUSTARD))      # the welt
    for z0, x_, yy in ((-4.4, 5.6, 14.0), (-2.9, 5.6, 14.0), (1.7, 5.4, 15.0), (3.3, 5.4, 15.0)):                                                                                  # the tread: seen when a boot kicks
        rows += [("flat", moved(cbox(x_ * 0.56, 0.35, 0.8, 0.1), sg * x_ * 0.25, y - yy - 0.1, z0, ry=sg * 24), MUSTARD if z0 < 0 else CREAM) for sg in (-1, 1)]
    rows.append(("pics", facing(moved(pic("smiley1", 6.6, 6.6), 0, y - 14.12, -8.8, rx=-90), (0, -1, 0)), 1.0)); f = [("pics", facing(moved(pic("boot", 9.0, 7.5), sg * 3.45, y - 8.2, -4.5, ry=90 if sg < 0 else -90), (sg, 0, 0)), 1.05) for sg in (-1, 1)]; return rows + f


def cup(k=0, col=CREAM, band=TOMATO, r=5.2, h=8.4):
    """A tea cup with a face, standing on y = 0."""
    rows = [("plate", mf.lathe([(r * 0.62, 0), (r * 0.94, h * 0.30), (r, h), (r * 0.90, h), (r * 0.84, h * 0.80)], 18), col), ("flat", mf.disc(r * 0.86, 16).move(0, h * 0.80, 0), "#b5542e"), ("flat", mf.cylinder(r * 1.02, h * 0.10, 18, False).move(0, h * 0.86, 0), band), ("pics", bent("cup%d" % k, r * 1.75, r * 1.32, r * 0.99, h * 0.45), 1.05)]
    rows += [("plate", moved(tk.ring_pipe(h * 0.27, 0.62, 14, 6), r * 1.18, h * 0.55, 0), col), ("flat", mf.lathe([(r * 0.6, 0.0), (r * 1.55, 0.7), (r * 1.55, 1.0), (r * 0.6, 0.35)], 20).move(0, -0.5, 0), band)]
    return rows


def missile(col=CREAM, tip=TOMATO, r=4.6, h=34.0, face=True):
    """A rocket that has taken up partying, nose up."""
    rows = [("plate", mf.lathe([(r * 0.8, 0), (r, 2.0), (r, h * 0.70), (r * 0.9, h * 0.80)], 16), col), ("plate", mf.lathe([(r * 0.9, h * 0.80), (r * 0.62, h * 0.92), (0.01, h)], 16), tip), ("flat", mf.cylinder(r * 1.03, 1.0, 16, False).move(0, h * 0.78, 0), INK), ("flat", mf.cylinder(r * 1.03, 2.2, 16, False).move(0, h * 0.22, 0), tip)]
    for q in (45, 135, 225, 315):
        rows.append(("flat", moved(prims.extrude_xy([(r * 0.8, 0.0), (r * 2.0, -1.5), (r * 2.0, 4.0), (r * 0.8, h * 0.22)], 0.7), ry=q), TEAL))
    if face:
        rows.append(("pics", bent("missile", r * 2.1, r * 2.1, r * 1.03, h * 0.55), 1.05))
    return rows


def hat(r, h, col=TOMATO, band=CREAM):
    out = [("flat", mf.cylinder(r * (1 - u), h / 5, 12, False, r * (1 - u - 0.2) + 1e-3).move(0, h * u, 0), col if i % 2 == 0 else band) for i, u in enumerate((0, 0.2, 0.4, 0.6, 0.8))]; return out + [("flat", octa([(0, h, 0)], r * 0.32), MUSTARD)]


def jet(col=TEAL, belly=CREAM, k=1.0):
    """A small fat jet, nose toward -z, middle at the origin: 26 m long, 22 m wide."""
    prof = [(0.05, -13.0), (1.5, -11.6), (2.9, -7.0), (3.3, 0.0), (2.9, 6.0), (2.2, 11.0), (1.7, 11.0)]; b = moved(mf.lathe([(r_, z) for r_, z in prof], 14), rx=90); rows = [("camo", facing(b, None), col)]
    wing = lambda P, t_: facing(moved(prims.extrude_xy([(x, z) for x, z in P], t_), rx=90), None)  # noqa: E731
    for sg in (-1, 1):
        rows += [("flat", wing([(sg * 2.4, -3.0), (sg * 11.0, 4.0), (sg * 11.0, 7.0), (sg * 2.4, 5.4)], 0.5), belly), ("flat", wing([(sg * 1.8, 7.6), (sg * 5.6, 11.0), (sg * 5.6, 12.6), (sg * 1.8, 11.4)], 0.4), TOMATO), ("flat", moved(mf.capsule(0.8, 5.5, 8), sg * 11.0, -2.7, 5.4, rx=0), MUSTARD) if False else ("flat", octa([(sg * 11.2, 0, 5.4)], 1.0), MUSTARD), ("pics", facing(moved(pic("jet", 4.4, 4.4), sg * 3.05, 0.9, -6.0, ry=(90 if sg < 0 else -90) + sg * 12), None), 1.05)]
    rows += [("flat", moved(prims.extrude_xy([(5.0, 2.4), (11.4, 2.0), (13.0, 8.4), (10.6, 8.4)], 0.5), ry=-90), TOMATO), ("glow", mf.sphere(1.0, 10, 6).scale(1.7, 1.5, 3.6).move(0, 2.6, -4.6), "#8fe8ff"), ("flat", moved(mf.disc(1.7, 12), 0, 0, 11.0, rx=90), INK)]
    n = 6; T = []
    for i in range(n):                                                       # a mouth full of teeth round the nose
        a = math.radians(180 + 24 + 132 * (i + 0.5) / n); T.append((2.15 * math.cos(a), 2.15 * math.sin(a), -9.4))
    rows.append(("flat", octa(T, 0.62), CREAM)); return rows if k == 1.0 else place(rows, k=k)


BODY = [(0.52, -0.22), (0.30, -0.12), (0.05, -0.24), (-0.32, -0.34), (-0.48, -0.10), (-0.44, 0.20), (-0.22, 0.36), (0.06, 0.24), (0.30, 0.14), (0.58, 0.28), (0.44, 0.0)]


def guitar(L=20.0, col=TOMATO, neck=KHAKI):
    """An electric guitar as a sledge hammer: the head at the origin (where it is held), the body hangs down. L = whole length. Faces -z."""
    k = L / 2.05; f = lambda P: [(b * k, (a - 1.55) * k) for a, b in P]  # noqa: E731
    d = 0.10 * k; rows = [("flat", prims.extrude_xy(f(BODY), d * 2), col), ("flat", prims.extrude_xy([(x * 1.05, (y + 1.55 * k) * 1.05 - 1.55 * k) for x, y in f(BODY)], d * 1.1), INK), ("flat", cbox(0.12 * k, 1.35 * k, d).move(0, (0.82 - 1.55) * k, -d * 0.8), neck), ("flat", prims.extrude_xy(f([(1.42, -0.12), (1.80, -0.17), (1.72, 0.12), (1.42, 0.11)]), d), col)]
    rows += [("flat", cbox(0.42 * k, 0.10 * k, 0.1 * k).move(0, (y - 1.55) * k, -d * 1.1), c) for y, c in ((0.16, INK), (-0.02, INK), (-0.24, CREAM))]; rows += [("flat", cbox(0.02 * k, 1.75 * k, 0.03 * k).move(x * k, (0.62 - 1.55) * k, -d * 1.5), CREAM) for x in (-0.03, 0.0, 0.03)]
    return rows


def pillow(w, h, d, n=8, k=0.10):
    """A stuffed cushion, middle at the origin, w x h x d, its broad sides toward -z and +z, corners pulled out."""
    q = np.sin(np.linspace(-1, 1, n + 1) * math.pi / 2); U, W = np.meshgrid(q, q, indexing="ij"); puff = np.sqrt(np.clip((1 - np.abs(U) ** 3) * (1 - np.abs(W) ** 3), 0, 1)); ear = 1 + k * (np.abs(U * W) ** 2) - 0.5 * k * ((1 - np.abs(U)) * np.abs(W) ** 6 + (1 - np.abs(W)) * np.abs(U) ** 6); out = []
    for sg in (-1, 1):
        G = np.stack([U * w / 2 * ear, W * h / 2 * ear, sg * d / 2 * puff], 2); m = grid_mesh(G, out=np.tile([0, 0, float(sg)], ((n + 1) ** 2, 1))); g = m.P[m.I]; bad = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0])[:, 2] * sg < 0; m.I[bad] = m.I[bad][:, ::-1]; out.append(m)      # each half looks to its own side, folded corners too
    return mf.concat(out)


def petals(r0, r1, n, w, col=CREAM, col2=None, lean=0.16, ink=0.9, twist=0.0):
    """A ring of big petals round an open middle, looking toward -z; they lean toward the pilot at the tips."""
    out = []; u = np.array([0, 0.2, 0.42, 0.62, 0.78, 0.89, 0.96, 1.0]); wide = w * np.array([0.42, 0.70, 0.93, 1.0, 0.95, 0.76, 0.48, 0.0])
    for i in range(n):
        for e, z, c in ((ink, 0.9, INK), (0.0, 0.0, col if col2 is None or i % 2 == 0 else col2)):
            R = r0 + (r1 - r0) * u + np.array([0, 0, 0, 0, 0, e * 0.4, e * 0.8, e]); W_ = wide + e * np.array([1.6] * 6 + [1.8, 1.6]); G = np.stack([np.stack([k * W_ / 2, R, z - lean * (r1 - r0) * u ** 1.6 + 0.10 * W_ * abs(k) ** 2 * -1.0 + 0 * u], 1) for k in (-1, -0.45, 0.45, 1)], 1)
            m = grid_mesh(G, out=np.tile([0, 0, -1.0], (32, 1)), uvk=1.0); m = facing(m, None); out.append(("flat", painted(moved(m, rz=360 / n * i + twist), c), None)); k2 = m.copy(); k2.flip()
            if e:
                out.append(("flat", painted(moved(facing(k2, None), 0, 0, 0.05, rz=360 / n * i + twist), "#b98a86"), None))
    return out


def duck_pool(r, name="flamingo", col=TOMATO, k=1.0):
    """A shell hole somebody has filled: rim, water, an inflatable."""
    rim = mf.lathe([(r + 6.0, -0.6), (r + 3.0, 1.6), (r + 0.8, 2.2), (r - 0.4, 0.4)], 22); return [("mud", rim, CREAM), ("water", mf.disc(r, 22).move(0, 0.7, 0), None), ("flat", mf.torus(r + 0.6, 0.55, 22, 4).move(0, 2.2, 0), col), ("pics", pic(name, r * 1.5 * k, r * 1.5 * k * 240 / 220 if name == "flamingo" else r * 1.35 * k, 0, r * 0.74 * k), 1.05)]


def battleship(L=150.0, col="#8fa3b8"):
    """A retired battleship, run aground in the meadow: bow toward -z, waterline at y = 0. Guns, funnels and masts hold flowers and laundry."""
    q = np.linspace(-1, 1, 15); hw = 13.0 * np.clip(1 - np.abs(np.where(q < 0, q, q * 0.92)) ** 2.6, 0.02, 1) ** 0.8; y1 = 12.0 + 5.0 * np.clip(-q - 0.3, 0, 1) ** 1.5 * 1.6; z = q * L / 2; zt = z - 6.0 * np.clip(-q - 0.6, 0, 1) * 2.5; rows = []
    side = lambda sg, y0, y1_, k0, k1: np.stack([np.stack([sg * hw * k0, y0, z + (zt - z) * (y0 / 17)], 1), np.stack([sg * hw * k1, y1_, z + (zt - z) * (y1_ / 17)], 1)], 1)  # noqa: E731
    for sg in (-1, 1):
        o = np.tile([float(sg), 0, 0], (30, 1)); rows += [("steel", facing(grid_mesh(side(sg, 0 * q - 1.0, 0 * q + 4.0, 0.80, 0.86), out=o), None), TOMATO), ("steel", facing(grid_mesh(side(sg, 0 * q + 4.0, y1, 0.86, 1.0), out=o), None), col), ("flat", both(facing(grid_mesh(side(sg, y1 - 0.2, y1 + 1.6, 1.01, 1.03), out=o), None), 0.12), INK)]
        rows += [("pics", facing(moved(pic("smiley%d" % (sg > 0), 11, 11), sg * 12.9, 8.0, 10, ry=90 if sg < 0 else -90), (sg, 0, 0)), 1.0)] + [("glow", facing(moved(mf.disc(1.2, 8), sg * 13.0, 8.4, k, rz=-sg * 90), (sg, 0, 0)), "#fff0b0") for k in (-14, -6, 26, 34)]
    deck = np.stack([np.stack([-hw, y1, zt], 1), np.stack([hw, y1, zt], 1)], 1); rows.append(("flat", facing(grid_mesh(deck, out=np.tile([0, 1.0, 0], (30, 1))), (0, 1, 0)), KHAKI))
    for w, h, d, y, zz, c in ((17, 7, 46, 12, 6, CREAM), (13, 6, 26, 19, 0, col), (10, 6, 13, 25, -4, CREAM)):
        rows += [("steel", mf.box(w, h, d, 0.6).move(0, y, zz), c), ("flat", mf.box(w + 0.8, 0.9, d + 0.8).move(0, y + h - 0.5, zz), INK)]
    rows.append(("flat", struts([(0, -1.0, -L / 2 - 0.1)], [(0, float(y1[0]) + 1.8, float(zt[0]) - 0.7)], 1.0, 6), INK))                 # the stem
    rows.append(("pics", pic("tankface1", 9.4, 5.3).move(0, 28.2, -10.9), 1.05))
    for zz, c, f in ((8, TOMATO, FLAMINGO), (21, MUSTARD, CREAM)):            # the funnels are vases
        rows += [("flat", mf.cylinder(3.6, 20, 14, False, 3.2).move(0, 19, zz), c), ("flat", mf.cylinder(3.7, 2.2, 14, False).move(0, 33.5, zz), INK), ("flat", mf.disc(3.2, 14).move(0, 38.6, zz), INK)]
        for k, (x, y, r_) in enumerate(((-4.5, 47, 5.0), (0.5, 51, 5.8), (5.0, 46, 4.8))):
            rows += [("flat", struts([(0, 38, zz)], [(x, y, zz)], 0.35, 4), "#3f9a4a")] + place([(r_m[0], r_m[1], "#b8406a" if r_m[2] == INK else r_m[2], *r_m[3:]) for r_m in bloom(r_, 8, (f, CREAM, FLAMINGO)[k], MUSTARD, seed=k)] + [("flat", painted(turned(r_m[1]), "#c9567c"), None) for r_m in bloom(r_, 8, seed=k)[:16:2]], x, y, zz - 0.6 * k, yaw=20 * (k - 1), pitch=-12)
    for zz, y, tn, c in ((-48, 14.2, 180, TEAL), (-32, 17.5, 180, OLIVE), (50, 12.0, 0, TEAL)):
        t_ = [("steel", mf.lathe([(6.4, 0), (6.0, 4.4), (0.01, 5.0)], 12), c)]
        for x in (-2.4, 2.4):
            t_ += [("flat", struts([(x, 3, 4)], [(x, 11, 15)], 0.75, 7), INK)] + place(bouquet(0.8), x, 11, 15)
        rows += place(t_, 0, y, zz, yaw=tn)
    masts = [(0, 60, -10), (0, 52, 42), (0, 34, -66), (0, 26, 70)]
    rows.append(("flat", struts([(0, 25, -4), (0, 12, 42)], [masts[0], masts[1]], 0.6, 5), INK))
    for a, b in ((0, 1), (0, 2), (1, 3)):                                     # washing day
        P = sag(masts[a], masts[b], 3.0, 8); rows.append(("flat", path_bar(P, 0.14), INK))
        for i in range(1, 8):
            nm, w, h = (("pants", 5.4, 5.0), ("sock", 3.2, 5.4))[i % 2]; rows.append(("pics", facing(moved(pic(nm, w, h, 0, -h / 2), *P[i], ry=90), (1, 0, 0)), 1.0))
    return [("plate" if r[0] == "steel" else r[0],) + tuple(r[1:]) for r in rows]


def tub(r=30.0, col=OLIVE):
    """A steel helmet the size of a house, turned over, heated, full of bathers."""
    rows = [("camo", facing(mf.lathe([(4, 5.5), (r * 0.55, 8), (r * 0.86, 15), (r, 25), (r * 1.10, 28), (r * 1.10, 29.2), (r * 0.98, 29.0)], 26), None), col), ("flat", mf.cylinder(r * 1.12, 1.2, 26, False).move(0, 27.6, 0), INK), ("water", mf.disc(r * 0.99, 26).move(0, 27.0, 0), None), ("pics", bent("tankface2", 30, 17, r * 1.005, 20), 1.0)]
    lip = mf.lathe([(r * 0.985, 26.4), (r * 0.985, 29.05)], 26); lip = turned(lip) if (lip.N[:, [0, 2]] * lip.P[:, [0, 2]]).sum() > 0 else lip; rows.append(("flat", lip, "#c9b06a"))      # the inside of the rim
    for i in range(3):
        a = TAU * i / 3; rows.append(("conc", mf.box(9, 11, 9, 1.0).move(17 * math.sin(a), 0, 17 * math.cos(a)), CREAM))
    rows.append(("glow", mf.concat([mf.cone(2.6, 8.0, 5, False).move(7 * math.sin(a), 0, 7 * math.cos(a)) for a in np.arange(7) * TAU / 7]), "#ff9a2a")); u0, v0, u1, v1 = art.cell("crowd")
    for i in range(6):
        a, b = TAU * i / 6, TAU * (i + 1) / 6; k = r * 0.80; m = upright((k * math.sin(a), 25.0, k * math.cos(a)), (k * math.sin(b), 25.0, k * math.cos(b)), 8.0, "crowd"); m.UV[:, 0] = u0 + (u1 - u0) * (0.12 * i + 0.34 * (m.UV[:, 0] - u0) / (u1 - u0)); m.UV[:, 1] = v0 + (v1 - v0) * (0.16 + 0.84 * (m.UV[:, 1] - v0) / (v1 - v0)); rows.append(("pics", m, 1.0))
    rows += [("pics", pic("duck", 12, 11, 8, 33), 1.0), ("pics", pic("flamingo", 15, 16, -9, 35, flip=True).move(0, 0, 5), 1.0), ("flat", struts([(r * 0.7, 26, -4)], [(r * 1.5, 52, -8)], 1.0, 6), KHAKI)]; return rows


def submarine(L=110.0, col=FLAMINGO):
    """It surfaced in a meadow and is happy with that: nose toward -z."""
    rows = [("plate", egg(11.5, 11.0, L / 2, 18, 12).move(0, 5, 0), col), ("flat", moved(tk.ring_pipe(11.7, 0.5, 26, 4), 0, 5, -8), INK), ("plate", facing(moved(prims.extrude_xy([(-9, 0), (9, 0), (7, 13), (-7, 13)], 7.0), 0, 14, -4, ry=90), None), MUSTARD), ("flat", mf.box(8.2, 1.0, 17).move(0, 26.6, -4), INK)]
    rows += [("flat", pipe_along([(0, 26, -4), (0, 40, -4), (0, 43, -5.5), (0, 44, -9)], 1.1, 8), TEAL), ("flat", moved(mf.cylinder(2.8, 3, 12), 0, 44, -9, rx=-90), INK), ("pics", pic("doveye", 7.5, 7.5).move(0, 44, -12.2), 1.05), ("pics", on_ball("whale1", 17, 13.5, 11.5, 11.0, L / 2, 6, 8, 1.03).move(0, 5, 0), 1.0)]
    for sg in (-1, 1):
        rows += [("glow", facing(moved(mf.disc(2.0, 12), sg * 11.4, 9.0, k, rz=-sg * 82), None), "#fff0b0") for k in (-16, -4, 8, 20)] + [("flat", facing(moved(prims.extrude_xy([(0, 0), (sg * 15, -5), (sg * 15, 5), (0, 7)], 1.4), sg * 6, 7, L * 0.38, rx=90), None), TOMATO)]
    rows += [("flat", facing(moved(prims.extrude_xy([(-7, 0), (6, 0), (9, 16), (1, 16)], 1.4), 0, 11, L * 0.40, ry=-90), None), TOMATO)]; return rows
