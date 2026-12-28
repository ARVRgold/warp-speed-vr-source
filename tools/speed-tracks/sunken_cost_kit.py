"""Shapes and props for the SUNKEN COST track. A prop is a list of (material key, mesh, tint) round its own origin; it looks toward -z (at the pilot) and stands on y = 0
unless it says otherwise. Keys: planks hull rock coral damask tape flesh mirror flat = painted, pics = the picture sheet, cast = the game's own creatures, glow = shines."""
import math

import numpy as np

import trackkit as tk
from trackkit import V, mf, moved
from mapforge import prims

import sunken_cost_art as art
from sunken_cost_art import AQUA, BRASS, CORAL, CREAM, DEEP, GOLD, INK, LEMON, MINT, NAVY, PINK, PLUM, RED, ROSE, SAND, TEAL, VIOLET, WINE  # noqa: F401
import star_jar_kit as base
from star_jar_kit import carve, cbox, facing, grid_mesh, octa, path_bar, pipe_along, plate, ring_skin, sag, shell, struts  # noqa: F401

base.art = art                                                               # pic, two, upright now cut from this track's sheet
pic, two, upright = base.pic, base.two, base.upright
TAU, PM = 2 * math.pi, art.PM
CASTFILE = "/home/you/ashfall/campaign/speed/v055/tracks/sunken-cost/cast/cast.npz"


# ------------------------------------------------------------------------------------------------ the preview shows ink hulls the way the game does
def see_like_the_game(magenta=False):
    """The game does not draw the back of a one-sided surface; the pictures of the kit paint it magenta. Outlines are such backs, so here they are skipped (--magenta: the old way)."""
    if magenta:
        return
    old = tk.Look._surface

    def surface(self, S, tri, bu, bv, d, dist, px):
        c, mt = old(self, S, tri, bu, bv, d, dist, px); f = S["P"][S["I"][tri]]; back = (np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]) * d).sum(1) > 0; one = np.array([r["cull"] == 2 for r in self.rows]); two_ = np.array([r["transparency"] for r in self.rows]); del one
        magenta_ = back & (c[:, 0] == 1.0) & (c[:, 1] == 0.0) & (c[:, 2] == 1.0) & (two_[mt] != 2); c[magenta_, 3] = -5.0; return c, mt

    def shade(self, o, d, px, mv):
        t = self.t; n = len(d); col = self.sky(d); far = np.full(n, 1e9); layers = []; cuts = np.array([r["alphaCutoff"] if r["transparency"] == 2 else -1 for r in self.rows])
        for S in (self.still[0], mv[0]):
            if S is None:
                continue
            live = np.arange(n); base_ = np.zeros(n)
            for _ in range(16):
                h, tri, bu, bv = S["b"].intersect(o[live] + d[live] * base_[live, None], d[live], t.far); g = (tri >= 0) & (base_[live] + h < far[live])
                if not g.any():
                    break
                q = live[g]; dist = base_[q] + h[g]; c, mt = self._surface(S, tri[g], bu[g], bv[g], d[q], dist, px); keep = c[:, 3] > cuts[mt]; f = np.exp(-t.fog_density * dist)[:, None]; col[q[keep]] = (np.clip(c[:, :3], 0, 1) * f + t.fog_colour * (1 - f))[keep]; far[q[keep]] = dist[keep]; live = q[~keep]; base_[live] = dist[~keep] + 0.01
                if not len(live):
                    break
        for S in (self.still[1], mv[1]):
            if S is None:
                continue
            live = np.arange(n); base_ = np.zeros(n)
            for _ in range(8):
                h, tri, bu, bv = S["b"].intersect(o[live] + d[live] * base_[live, None], d[live], t.far); g = (tri >= 0) & (base_[live] + h < far[live])
                if not g.any():
                    break
                q = live[g]; dist = base_[q] + h[g]; c, _m = old(self, S, tri[g], bu[g], bv[g], d[q], dist, px); f = np.exp(-t.fog_density * dist)[:, None]; full = np.zeros((n, 4)); full[q, :3] = np.clip(c[:, :3], 0, 1) * f + t.fog_colour * (1 - f); full[q, 3] = np.clip(c[:, 3], 0, 1); layers.append(full.astype(np.float32)); base_[q] = dist + 0.02; live = q
        for c in reversed(layers):
            col = col * (1 - c[:, 3:4]) + c[:, :3] * c[:, 3:4]
        return col
    tk.Look._surface, tk.Look._shade = surface, shade


# ------------------------------------------------------------------------------------------------ little helpers
def place(rows, x=0.0, y=0.0, z=0.0, yaw=0.0, pitch=0.0, roll=0.0, k=1.0):
    """A turned, moved, scaled copy of a prop."""
    return [(r[0], moved(r[1], x, y, z, rx=pitch, ry=yaw, rz=roll, scale=k), r[2] if len(r) > 2 else None) for r in rows]


def painted(m, col):
    return tk.tinted(m.copy(), col)


def turned(m):
    q = m.copy(); q.flip(); return q


def both(m, gap=0.24):
    """A sheet seen from both sides: two skins a hand apart."""
    a, b = m.copy(), m.copy(); a.P += np.float32(a.N * gap / 2); b.flip(); b.P += np.float32(b.N * gap / 2); return mf.concat([a, b])


def ink(m, w=0.5, faces=True):
    """The comic outline: a black skin w metres outside the mesh, seen only from its far side. Vertices that share a place move together."""
    P = m.P.astype(float); I = m.I.astype(np.int64); _, idx, inv = np.unique(np.round(P * 200).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); J = inv[I]; J = J[(J[:, 0] != J[:, 1]) & (J[:, 1] != J[:, 2]) & (J[:, 0] != J[:, 2])]; Q = P[idx]; f = np.cross(Q[J[:, 1]] - Q[J[:, 0]], Q[J[:, 2]] - Q[J[:, 0]]); N = np.zeros_like(Q)
    f = tk.unit(f) if faces else f
    for c in range(3):
        np.add.at(N, J[:, c], f)
    N = tk.unit(N); q = mf.Mesh(Q + N * w, J[:, ::-1].copy(), -N, np.zeros((len(Q), 2))); q.C[:, :3] = 0.012; return q


def inked(rows, w=0.5, keys=("flat", "planks", "hull", "rock", "coral", "damask", "mirror", "flesh")):
    """The prop plus one outline round all of its painted parts."""
    return rows + [("ink", ink(r[1], w), None) for r in rows if r[0] in keys]


def bent(name, w, h, R, cy=0.0, n=6):
    """A picture wrapped round an upright cylinder of radius R, looking toward -z."""
    m = pic(name, w, h, 0, cy, nx=n, ny=1); a = m.P[:, 0] / R; m.P = np.float32(np.stack([R * np.sin(a), m.P[:, 1], -R * np.cos(a)], 1)); m.N = np.float32(np.stack([np.sin(a), 0 * a, -np.cos(a)], 1)); return facing(m, None)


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


def ribbon(P, side, w, uvk=1.0, u0=0.0):
    """A band of tape along points P, w wide toward `side` (one direction or one per point). The tape's picture runs along it, one ribbon per tile of 8 m."""
    P = np.asarray(P, float); side = tk.unit(np.broadcast_to(np.asarray(side, float), P.shape)); w = np.broadcast_to(np.asarray(w, float).reshape(-1, 1), (len(P), 1)); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) * uvk + u0
    G = np.stack([P - side * w / 2, P + side * w / 2], 1); uv = np.stack([np.stack([d, np.full(len(P), v)], 1) for v in (0.0, 8.0)], 1).reshape(-1, 2); return both(grid_mesh(G, uv=uv), 0.16)


def post(x, z, y0, y1, r, n=8, r1=None):
    """An upright timber with the grain running up."""
    m = mf.cylinder(r, y1 - y0, n, False, r if r1 is None else r1).move(x, y0, z); m.UV = m.UV[:, ::-1].copy(); return m


def dome(r, squash=1.0, seg=16, rings=6, a1=90.0):
    """The upper cap of a ball standing on y = 0."""
    q = np.radians(np.linspace(0, a1, rings + 1)); return mf.lathe([(max(r * math.cos(a), 0.01), r * squash * math.sin(a)) for a in q], seg)


# ------------------------------------------------------------------------------------------------ the game's own creatures
_CAST = {}


def _skin(q):
    """One part of a creature with its corners welded: triangles that meet in a point and lie on the same piece of skin share it (a third of the vertices)."""
    if q in _CAST:
        return _CAST[q]
    d = _CAST.setdefault("npz", dict(np.load(CASTFILE))); P, N, UV, C, I = (d[q + "." + c].astype(float) for c in ("P", "N", "UV", "C", "I")); key = np.unique(np.round(P * 4000).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1); order = np.argsort(key, kind="stable"); cut = np.concatenate([[0], np.flatnonzero(np.diff(key[order])) + 1, [len(order)]]); name = np.zeros(len(P), int); n = 0
    for a, b in zip(cut[:-1], cut[1:]):
        left = order[a:b]
        while len(left):
            g = np.linalg.norm(UV[left] - UV[left[0]], axis=1) < 0.0075; name[left[g]] = n; n += 1; left = left[~g]
    w = np.bincount(name, minlength=n)[:, None]; mean = lambda A: np.stack([np.bincount(name, A[:, k], n) for k in range(A.shape[1])], 1) / w      # noqa: E731
    _CAST[q] = (mean(P), tk.unit(mean(N)), mean(UV), mean(C), name[I.astype(np.int64)]); return _CAST[q]


def actor(name, parts=("all",), k=1.0, hull=0.03, light=(-0.35, 0.75, -0.55), shade=0.42, tint=None, ahead=False, hole=None, above=None):
    """A creature of DEEP CUTS as one mesh: painted light in the vertex colors, ink outline `hull` (part of its size) round it. It looks toward -z; ahead=True: toward +z, the way a part on a path swims."""
    d = _CAST.setdefault("npz", dict(np.load(CASTFILE))); light = tk.unit(V(light)); out = []; dark = np.array([0.40, 0.44, 0.78])
    for p in ((parts,) if isinstance(parts, str) else parts):
        q = name + "." + p; P, N, UV, C, I = _skin(q); S = 1 if ahead else -1; flip = np.array([S, 1, S]); P, N = P * flip, N * flip; size = np.linalg.norm(P.max(0) - P.min(0)); lit = np.clip((N @ (light * [-S, 1, -S]) + 0.25) / 0.7, 0, 1); lit = lit * lit * (3 - 2 * lit); col = dark * shade / 0.42 * (1 - lit[:, None]) + 1.10 * lit[:, None]; e = np.clip(C[:, 1:2], 0, 1); col = (col * (0.35 + 0.65 * C[:, :1])) * (1 - e) + 1.35 * e
        m = mf.Mesh(P * k, I, np.tile([0, 1.0, 0], (len(P), 1)), UV * PM); m.C[:, :3] = np.float32(np.round(col * 24) / 24 * (1.0 if tint is None else tk.rgb(tint))); out.append(tk.compact(m))
        if hull and q + ".hP" in d:
            hP, hN, hI = (d[q + "." + c].astype(float) for c in ("hP", "hN", "hI")); hP, hN = hP * flip, hN * flip; w = hull * min(size, 6.0) * 0.30; h = mf.Mesh((hP + hN * w) * k, hI.astype(np.int64)[:, ::-1].copy(), -hN, np.tile([[0.5, 0.5]], (len(hP), 1))); h.C[:, :3] = 0.0; h = h if above is None else tk.compact(mf.Mesh(h.P, h.I[(h.P[h.I][:, :, 1] > above * k).all(1)], h.N, h.UV, h.C)); out.append(h)
    m = mf.concat(out)
    if hole is not None:
        m = carve(m, hole, 2)
    return [("cast", m, None)]


def joint(name, bone, k=1.0, ahead=False):
    S = 1 if ahead else -1; return V(_CAST.setdefault("npz", dict(np.load(CASTFILE)))[name + ".at." + bone]) * [S, 1, S] * k


def pieces(m):
    """Which connected piece of a mesh every triangle belongs to."""
    key = np.unique(np.round(m.P * 200).astype(int), axis=0, return_inverse=True)[1].reshape(-1); I = key[m.I]; l = np.arange(key.max() + 1)
    while True:
        lo = l[I].min(1); n = l.copy(); np.minimum.at(n, I.reshape(-1), np.repeat(lo, 3)); n = n[n]
        if (n == l).all():
            return l[I[:, 0]]
        l = n


def dentist(m, k, up, z0):
    """Takes the many-cornered teeth out of a jaw (size k) and puts clean ones in the same holes: (jaw, tooth rows). up: they stand."""
    lt = pieces(m); keep = np.ones(len(m.I), bool); rows = []; T_ = []
    for c in np.unique(lt):
        q = m.P[m.I[lt == c].reshape(-1)] / k; a, b = q.min(0), q.max(0); c_, s_ = (a + b) / 2, b - a
        if s_.max() < 1.6 and c_[2] > z0 and (lt == c).sum() < 40 and (up or c_[1] < 1.5):
            keep[lt == c] = False
            if (lt == c).sum() >= 14:
                h = max(s_[1], 0.62) * 1.12; r = 0.17 + 0.12 * h; f = mf.lathe([(r * 0.95, -0.12), (r, 0.10 * h), (r * 0.80, 0.45 * h), (r * 0.42, 0.80 * h), (0.01, h)], 8); f = f if up else moved(f, rx=180); y = a[1] if up else b[1]; o = c_[0] / 2.2; f = moved(facing(f, None), c_[0], y, c_[2], rx=-8 if up else 8, rz=(-10 if up else 10) * o); T_.append(facing(mf.Mesh(f.P * k, f.I, f.N, f.UV), None))
    t = mf.concat(T_); g = np.clip(t.N @ tk.unit(V(-0.3, 0.6, 0.75)), -0.3, 1.0)[:, None]; ink_ = ink(t, 0.030 * k); t.C[:, :3] = np.float32(tk.rgb("#fff0b0") * (0.70 + 0.34 * g)); return tk.compact(mf.Mesh(m.P, m.I[keep], m.N, m.UV, m.C)), [("glow", t, None), ("ink", ink_, None)]


def punk(r=7.4, fat=True, col="#ff8a2a"):
    """A puffer fish with a mohawk, looking toward -z; fat: puffed up, spikes out."""
    b = egg(r, r * (0.94 if fat else 0.72), r * (0.98 if fat else 1.25), 18, 9); u = b.P[:, 1] / r; k = (0.80 + 0.28 * np.clip(b.N @ tk.unit(V(-0.4, 0.75, -0.5)), -0.5, 1))[:, None]; b.C[:, :3] = np.float32(np.where((u < -0.34)[:, None], tk.rgb("#fff0cc"), tk.rgb(col)) * k); rows = [("glow", b, None), ("ink", ink(b, 0.055 * r), None)]; sp = []; hy = 1 if fat else 0.75; n = 30; ln = r * (0.42 if fat else 0.16)
    for i in range(n):                                                       # spikes, evenly spread, none in the face
        y = 1 - 2 * (i + 0.5) / n; a = i * 2.399963; q = math.sqrt(1 - y * y); d = V(q * math.sin(a), y, q * math.cos(a))
        if d[2] < -0.55 or y > 0.80:
            continue
        o = d * [r, r * hy * 0.94, r * (0.98 if fat else 1.25)]; sp.append(pipe_along(np.array([o * 0.97, o + d * ln]), np.array([0.10 * r, 0.004]), 5))
    rows.append(("glow", mf.concat(sp), "#ff3f3a"))
    for i, a in enumerate((-46, -23, 0, 23, 46)):                            # mohawk
        d = V(0, math.cos(math.radians(a)), -math.sin(math.radians(a))); o = d * [r, r * hy * 0.94, r]; m = moved(plate([(-0.17 * r, 0), (0.17 * r, 0), (0.02 * r, 0.62 * r)], 0.0, depth=0.12 * r), ry=90); rows.append(("glow", facing(moved(m, *(o * 0.95), rx=-a), None), (LEMON, PINK)[i % 2]))
    rows.append(("pics", on_ball("eyes2", r * 1.55, r * 0.82, r, r * hy * 0.94, r * (0.98 if fat else 1.25), 16, 8, 1.075), 1.05)); mz = r * (0.98 if fat else 1.25); lip = facing(moved(mf.torus(0.20 * r, 0.085 * r, 12, 6), 0, -0.36 * r * hy, -mz * 0.965, rx=90 + 20), None); rows += [("glow", lip, "#d82a9a"), ("ink", facing(moved(mf.disc(0.20 * r, 12), 0, -0.36 * r * hy, -mz * 0.955, rx=-90 + 20), (0, 0, -1)), None)]
    for sg in (-1, 1):                                                       # fins with rings in them
        f = facing(moved(plate([(0, -0.16 * r), (0.42 * r, -0.34 * r), (0.52 * r, 0), (0.42 * r, 0.30 * r), (0, 0.16 * r)], 0.0, depth=0.05 * r), 0, 0, 0), None); f = f if sg > 0 else facing(mf.Mesh(f.P * [-1, 1, 1], f.I, f.N, f.UV), None); rows.append(("glow", f.move(sg * r * 0.97, -0.05 * r, 0.1 * r), "#b83ae0"))
    tl = facing(moved(plate([(0, -0.10 * r), (0.50 * r, -0.42 * r), (0.40 * r, 0), (0.50 * r, 0.42 * r), (0, 0.10 * r)], 0.0, depth=0.05 * r), 0, 0, mz * 0.95, ry=-90), None); return rows + [("glow", tl, "#b83ae0")]


def diva():
    """Pearl, who sings here every night: a pearl with a hairdo in an open shell, 19 m high, feet on y = 0, looking toward -z."""
    sun = tk.unit(V(-0.4, 0.75, -0.5)); lit_ = lambda m, c, k=0.30: m.C.__setitem__((slice(None), slice(0, 3)), np.float32(tk.rgb(c) * (0.80 + k * np.clip(m.N @ sun, -0.6, 1.0))[:, None])) or m      # noqa: E731
    b = np.linspace(-1.35, 1.35, 15); up = np.array([[(k * 12.5 * (1 + (0.05 if i % 2 else -0.04)) * math.sin(q), 3.0 + k * 13.0 * (1 + (0.05 if i % 2 else -0.04)) * math.cos(q) * (1.0 if abs(q) < 1.2 else 0.9), 5.0 + 5.0 * k * k - 4.4 * k ** 4 + (0.5 if i % 2 else -0.5) * k) for k in (0.06, 0.45, 0.8, 1.0)] for i, q in enumerate(b)]); f = facing(grid_mesh(up, out=np.tile([0, 0, -1.0], (60, 1))), (0, 0, -1)); stripe = np.repeat(np.arange(15) % 2 == 1, 4)[:, None]; f.C[:, :3] = np.float32(np.where(stripe, tk.rgb("#ff9ad0"), tk.rgb("#b85ae0")) * np.tile([0.62, 0.8, 0.95, 1.08], 15)[:, None])
    back = turned(f).move(0, 0, 0.8); back.C[:, :3] = tk.rgb("#5a2ab8"); rim = path_bar(up[:, -1], [0.75], 6); rows = [("glow", f, None), ("glow", back, None), ("glow", rim, "#fff0f8"), ("ink", ink(rim, 0.35), None)]
    a = np.linspace(0, TAU, 25); w = 1 + 0.05 * np.cos(12 * a); G = np.array([[(k * 10.5 * q_ * math.sin(q), y, k * 9.0 * q_ * math.cos(q) + 0.5) for k, y in ((1.0, 4.6), (0.96, 2.6), (0.55, 0.0))] for q, q_ in zip(a, w)]); lo = grid_mesh(G, out=(G * [1, 0.2, 1]).reshape(-1, 3)); lo.C[:, :3] = np.float32(np.where(np.repeat(np.cos(12 * a) > 0, 3)[:, None], tk.rgb("#ff9ad0"), tk.rgb("#b85ae0"))); G2 = np.array([[(k * 10.5 * q_ * math.sin(q), y, k * 9.0 * q_ * math.cos(q) + 0.5) for k, y in ((1.0, 4.6), (0.05, 3.2))] for q, q_ in zip(a, w)]); rows += [("glow", lo, None), ("ink", ink(lo, 0.35), None), ("glow", grid_mesh(G2, out=np.tile([0, 1.0, 0], (50, 1))), "#ff5aa8")]
    ball = lit_(mf.sphere(5.0, 20, 12).move(0, 8.4, -0.4), "#ffeef8", 0.24); hair = mf.concat([mf.sphere(3.3, 12, 7).scale(1.25, 0.72, 1.1).move(0, 13.0, 0.4), mf.sphere(2.3, 10, 6).scale(1.2, 0.8, 1).move(0.6, 15.4, 0.6), mf.sphere(1.4, 9, 5).move(1.0, 17.3, 0.6)] + [mf.sphere(1.7, 9, 6).move(sg * 4.6, 11.0 - 1.9 * j, 0.6) for sg in (-1, 1) for j in range(2)]); lit_(hair, "#1ec8c0", 0.4)
    rows += [("glow", ball, None), ("glow", hair, None), ("ink", ink(ball, 0.34), None), ("ink", ink(hair, 0.3), None), ("pics", on_ball("eyes1", 7.4, 3.9, 5.0, 5.0, 5.0, 10, 8, 1.085).move(0, 8.4, -0.4), 1.05), ("glow", facing(moved(mf.torus(1.1, 0.48, 14, 7), 0, 6.2, -4.95, rx=90 + 24), None), "#ff2a62"), ("flat", facing(moved(mf.disc(1.1, 12), 0, 6.2, -4.9, rx=-90 + 24), (0, 0, -1)), INK), ("glow", octa([(sg * 4.7, 6.2, -0.6) for sg in (-1, 1)], 0.75), LEMON), ("glow", mf.sphere(0.42, 7, 4).move(2.6, 7.2, -4.7), INK)]
    q = np.linspace(-1.25, 1.25, 11); rows.append(("glow", octa(np.stack([4.2 * np.sin(q), 4.5 - 0.8 * np.cos(q), -0.4 - 4.2 * np.cos(q)], 1), 0.62), "#fff6d8"))
    return rows + [("flat", mf.concat([mf.lathe([(2.0, 0), (1.8, 0.5), (0.3, 0.8), (0.28, 5.6)], 8).move(-1.4, 0, -10.6)]), "#cfd8ea"), ("mirror", mf.sphere(1.1, 10, 7).move(-1.4, 6.3, -10.4), "#ffffff"), ("ink", ink(mf.sphere(1.1, 10, 7).move(-1.4, 6.3, -10.4), 0.2), None)]


def eyes_for(rows, k, at, r, turn_, iris=GOLD, lid="#2a4ed0"):
    """Takes the many-cornered eyes off a creature (size k, looking along +z) and gives it painted ones: at = middle of the right eye in its own measure."""
    m = rows[0][1]; lt = pieces(m); keep = np.ones(len(m.I), bool); at = np.asarray(at, float); out = []
    for c in np.unique(lt):
        q = m.P[m.I[lt == c].reshape(-1)] / k; a, b = q.min(0), q.max(0)
        if (b - a).max() < 2.4 * r and min(np.linalg.norm((a + b) / 2 - at), np.linalg.norm((a + b) / 2 - at * [-1, 1, 1])) < r:
            keep[lt == c] = False
    for sg in (-1, 1):
        out += place(eyeball(r * k, iris, lid, 0.55), sg * at[0] * k, at[1] * k, at[2] * k, yaw=-sg * turn_)
    return [("cast", tk.compact(mf.Mesh(m.P, m.I[keep], m.N, m.UV, m.C)), None)] + out


def eel(sg=1, tip=-26.0, end=64.0, r=3.9, col="#ff6a3a", col2="#7a2ad0"):
    """A moray that comes out of a wall on the side sg: head toward -sg x (tip = how far past its origin), body back into the rock; its face is on the pilot's side (-z)."""
    x = np.concatenate([[tip + 9.0], np.linspace(tip + 13.0, end, 15)]); wv = lambda q: 1.5 * np.sin((q - tip) * 0.16) * np.clip((q - tip - 8) / 14, 0, 1); P = np.stack([sg * x, wv(x), 0.5 * np.sin(x * 0.13) * np.clip((x - tip - 8) / 14, 0, 1)], 1); b = pipe_along(P, np.concatenate([[r * 1.05], np.full(15, r)]), 10); band = np.sin(b.P[:, 0] * sg * 0.55) > 0.1; k = (0.80 + 0.30 * np.clip(b.N @ tk.unit(V(-0.3, 0.8, -0.5)), -0.6, 1))[:, None]; c = np.where(band[:, None], tk.rgb(col), tk.rgb(col2)); c = np.where((b.N[:, 1] < -0.55)[:, None], tk.rgb("#ffd9a0"), c); b.C[:, :3] = np.float32(c * k)
    fin = [(q, wv(q) + r * 0.85, wv(q) + r * (1.75 + 0.25 * (-1) ** i)) for i, q in enumerate(np.linspace(tip + 14, end, 26))]; G = np.array([[(sg * q, a, 0), (sg * q, d, 0)] for q, a, d in fin]); f = both(grid_mesh(G, out=np.tile([0, 0, -1.0], (52, 1))), 0.3)
    jaw = lambda up, c_: lit_eel(facing(mf.sphere(1.0, 12, 8).scale(8.6, 2.5 if up else 1.9, 3.7).move(sg * (tip + 8.4), 0, 0), None), c_)      # noqa: E731
    hi = moved(jaw(True, col), sg * 0.0, 1.5, 0, rz=0); lo = moved(jaw(False, col2), 0, -2.9, 0); gum = facing(mf.sphere(1.0, 10, 6).scale(7.2, 1.7, 3.2).move(sg * (tip + 9.2), -1.0, 0), None); T_ = []
    for i in range(6):
        q = tip + 2.2 + 2.0 * i; z = -2.0 - 1.35 * math.sin(math.pi * min(1.0, (i + 1) / 4) / 2); T_ += [moved(mf.lathe([(0.55, 0), (0.42, 0.9), (0.01, 2.1)], 5), sg * q, 0.35, z, rx=180), moved(mf.lathe([(0.5, 0), (0.38, 0.8), (0.01, 1.8)], 5), sg * (q + 1.0), -2.3, z * 0.96)]
    t_ = mf.concat(T_); body = mf.concat([b, hi, lo]); return [("glow", b, None), ("glow", hi, None), ("glow", lo, None), ("ink", ink(body, 0.42), None), ("glow", gum, "#5a1040"), ("glow", t_, "#fff4d0"), ("ink", ink(t_, 0.14), None), ("glow", f, LEMON)] + place(eyeball(1.75, LEMON, VIOLET, 0.6), sg * (tip + 9.6), 3.0, -2.5, yaw=sg * 14)


def lit_eel(m, c):
    m.C[:, :3] = np.float32(tk.rgb(c) * (0.80 + 0.30 * np.clip(m.N @ tk.unit(V(-0.3, 0.8, -0.5)), -0.6, 1))[:, None]); return m


def duck(r=20.0):
    """A rubber duck that did not float, looking toward -z. Its middle at the origin."""
    body = egg(r * 0.86, r * 0.66, r * 1.1, 18, 9); head = mf.sphere(r * 0.52, 16, 10).move(0, r * 0.90, -r * 0.52); tail = facing(moved(mf.lathe([(r * 0.36, 0), (r * 0.26, r * 0.3), (0.05, r * 0.66)], 10), 0, r * 0.22, r * 0.82, rx=42), None); b = mf.concat([body, tail, head]); k = (0.78 + 0.30 * np.clip(b.N @ tk.unit(V(-0.4, 0.75, -0.5)), -0.6, 1))[:, None]; b.C[:, :3] = np.float32(tk.rgb("#ffcf2e") * k)
    bill = mf.concat([facing(moved(mf.lathe([(r * 0.26, 0), (r * 0.24, r * 0.16), (r * 0.14, r * 0.32), (0.05, r * 0.36)], 12).scale(1.15, 1, 0.42), 0, r * 0.84 + q, -r * 0.94, rx=-90 + t), None) for q, t in ((0.05 * r, 8), (-0.06 * r, -10))]); kb = (0.78 + 0.30 * np.clip(bill.N @ tk.unit(V(-0.4, 0.75, -0.5)), -0.6, 1))[:, None]; bill.C[:, :3] = np.float32(tk.rgb("#ff7a2a") * kb); rows = [("glow", b, None), ("glow", bill, None), ("ink", ink(b, 0.022 * r), None), ("ink", ink(bill, 0.020 * r), None)]
    e = moved(on_ball("eyes1", r * 0.62, r * 0.33, r * 0.52, r * 0.52, r * 0.52, 22, 6, 1.03), 0, r * 0.90, -r * 0.52); return rows + [("pics", e, 1.05)]


def bottle(l=60.0, r=11.0):
    """A bottle with a letter in it, lying along +y before it is laid down."""
    g = facing(mf.lathe([(0.05, 0), (r * 0.8, 0.3), (r, 2.5), (r, l * 0.55), (r * 0.86, l * 0.64), (r * 0.42, l * 0.76), (r * 0.34, l * 0.95), (r * 0.44, l * 0.955), (r * 0.44, l)], 14), None); letter = facing(mf.lathe([(r * 0.40, l * 0.10), (r * 0.40, l * 0.58)], 10), None).move(0, 0, 0); return [("flat", mf.concat([facing(mf.lathe([(r * 0.30, l * 0.93), (r * 0.30, l * 1.05), (0.05, l * 1.05)], 8), None)]), "#b87a4a"), ("flat", g, "#58d8a0"), ("ink", ink(g, 0.5), None), ("flat", facing(mf.lathe([(r * 1.012, l * 0.16), (r * 1.012, l * 0.46)], 14), None), CREAM), ("pics", moved(pic("portrait", r * 1.25, r * 1.5), 0, l * 0.31, -r * 1.06), 1.0), letter and ("flat", letter, CREAM)]


def tophat(r=1.0, h=1.7, band=PINK, col=INK):
    """A top hat standing on y = 0, r = radius of the crown."""
    return [("flat", mf.lathe([(r * 1.75, 0.0), (r * 1.78, r * 0.12), (r * 1.02, r * 0.16), (r * 0.96, h * r), (0.01, h * r * 1.02)], 14), col), ("flat", mf.cylinder(r * 1.05, r * 0.36, 14, False).move(0, r * 0.17, 0), band)]


def bow(w=1.0, col=PINK):
    """A bow tie, w wide, at the origin."""
    m = [facing(plate([(0, 0.10 * w), (sg * 0.5 * w, 0.30 * w), (sg * 0.5 * w, -0.30 * w), (0, -0.10 * w)], 0.0, depth=0.16 * w), None) for sg in (-1, 1)]; return [("flat", mf.concat(m), col), ("flat", mf.sphere(0.13 * w, 8, 5).move(0, 0, 0.02 * w), WINE)]


def prism(poly, y0, y1, bottom=False):
    """A block with outline poly (x, z) from height y0 to y1: sides and top."""
    P = np.asarray(poly, float); q = np.concatenate([P, P[:1]]); c = P.mean(0); m = []
    for a, b in zip(q[:-1], q[1:]):
        e = b - a; n = np.array([e[1], 0, -e[0]]); n = n if n @ [(a + b)[0] / 2 - c[0], 0, (a + b)[1] / 2 - c[1]] >= 0 else -n; w = np.hypot(*e); m.append(facing(mf.Mesh([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], [(0, 1, 2), (0, 2, 3)], np.tile(n / max(w, 1e-6), (4, 1)), [(0, 0), (w, 0), (w, y1 - y0), (0, y1 - y0)]), n))
    pts, tri = prims.triangulate([tuple(map(float, p)) for p in P], []); pts = np.asarray(pts, float)
    for y, s in ((y1, 1.0),) + (((y0, -1.0),) if bottom else ()):
        m.append(facing(mf.Mesh(np.c_[pts[:, 0], np.full(len(pts), y), pts[:, 1]], tri, np.tile([0, s, 0], (len(pts), 1)), pts.copy()), (0, s, 0)))
    return mf.concat(m)


def shrink(poly, e):
    """The outline moved inward by e metres."""
    P = np.asarray(poly, float); a = P - np.roll(P, 1, 0); b = np.roll(P, -1, 0) - P; na, nb = (np.stack([q[:, 1], -q[:, 0]], 1) / np.maximum(np.linalg.norm(q, axis=1), 1e-6)[:, None] for q in (a, b)); n = na + nb; n = n / np.maximum((n * na).sum(1), 0.35)[:, None]; s = np.sign(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])); return P - n * e * s


# ------------------------------------------------------------------------------------------------ the beach
def grand(side=1, face=2, W=40.0, D=48.0):
    """A grand piano, keyboard toward -z, straight side toward the race (side 1: it stands on the right). Returns (piano, lid round its hinge, hinge at (x, y))."""
    x = np.array([-W / 2, W / 2]); out = [(-W / 2, 0), (W / 2, 0), (W / 2, D * 0.46)] + [(W / 2 - W * 0.62 * u ** 0.8, D * (0.46 + 0.50 * math.sin(u * math.pi / 2))) for u in np.linspace(0.15, 0.9, 6)] + [(-W * 0.22, D), (-W * 0.42, D), (-W / 2, D * 0.94)]; out = [(side * a, b) for a, b in out]; H = 11.0
    body = [("flat", prism(out, 0, H), "#241d52"), ("flat", prism(shrink(out, 1.6), H - 1, H + 0.12), BRASS), ("flat", prism(shrink(out, 2.6), H - 1, H + 0.25), "#8a2a3a")]
    for i in range(9):                                                       # strings
        a = -W * 0.42 + i * W * 0.085; z = D * (0.90 - 0.052 * i); body.append(("flat", struts([(side * a, H + 0.8, 5)], [(side * (a + 1.5), H + 0.8, z)], 0.22, 3), LEMON))
    body += [("flat", cbox(W * 1.02, 2.6, 8.4, 0.5).move(0, 4.4, -3.2), "#241d52"), ("pics", pic("keys", W * 0.94, 5.4, 0, 7.6).move(0, 0, -0.35), 1.0), ("flat", cbox(W * 0.94, 0.5, 5.4).move(0, 5.9, -3.9), CREAM)] + [("flat", cbox(3.6, 6.0, 7.6, 0.6).move(sg * W * 0.49, 5.6, -3.0), "#241d52") for sg in (-1, 1)]
    desk = [(-W * 0.36, 10.4), (W * 0.36, 10.4), (W * 0.40, 15), (W * 0.36, 21), (W * 0.24, 23.5), (W * 0.10, 22), (0, 23.4), (-W * 0.10, 22), (-W * 0.24, 23.5), (-W * 0.36, 21), (-W * 0.40, 15)]; body += [("flat", facing(plate(desk, 1.0, depth=1.4), None), "#3a2c78"), ("pics", pic("eyes%d" % face, 25, 13.3, 0, 16.6).move(0, 0, 0.8), 1.05)]
    hx = -side * W / 2; lid_ = [(a - hx, b) for a, b in out]; lid = [("flat", prism(lid_, 0.0, 1.5, True), "#241d52"), ("flat", facing(prism(shrink(lid_, 1.5), -0.14, 0.0, True), None), PINK)]; q = shrink(lid_, 1.5); c = np.mean(q, 0)
    for r_, col in ((0.80, LEMON), (0.62, PINK), (0.44, LEMON), (0.24, PINK)):
        lid.append(("flat", prism([tuple(c + (np.asarray(p) - c) * r_) for p in q], -0.16 - 0.10 * (1 - r_), 0.0, True), col))
    del x; return inked(body, 0.5), inked(lid, 0.5), (hx, H + 0.3)


def pig(k=1.0):
    """The piggy bank that went down with the money: 48 m long, half sunk, a crack over one eye, a slot nobody feeds any more."""
    R = (22.0, 20.0, 27.0); m = egg(*R, 22, 12); rows = [("flat", m, "#ff86bc"), ("pics", on_ball("piggy", 30, 24.5, *R, 8, 8, 1.03), 1.0)]
    for sg in (-1, 1):
        ear = facing(mf.Mesh([(0, 0, 0), (9, 1.5, 1), (4.0, 12, -3.5), (3.6, 4, 3.5)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)], [(0, 0, -1), (1, 0, 0), (0, 1, 0), (0, 0, 1)], [(0, 0), (4, 0), (2, 5), (2, 2)]), None).scale(sg, 1, 1); ear = facing(ear, None); rows.append(("flat", both(ear, 0.5).move(sg * 8, 14.5, -13), "#ff5fa2"))
    rows.append(("flat", moved(cbox(3.0, 0.8, 12.0), 0, 19.9, 2.0), INK)); cr = [(6, 19.2, -6), (9.5, 17.8, -8), (8.5, 14.2, -15), (13.5, 11.5, -14.5), (12.6, 7.4, -19.5), (17, 4.0, -15.6)]; cr = [tuple(tk.unit(V(p) / R) * R * 1.012) for p in cr]; rows.append(("flat", path_bar(cr, [0.75], 5), INK)); return inked(rows, 0.5)


def coins(n, r, h, seed=0, size=5.0):
    """A heap of coins: a gold mound with coins leaning on it."""
    g = np.random.default_rng(seed); rows = [("flat", dome(r, h / r, 16, 4), "#d98f24")]
    for i in range(n):
        a, u = g.uniform(0, TAU), math.sqrt(g.random()); x, z = r * u * math.sin(a), r * u * math.cos(a); y = h * math.sqrt(max(0, 1 - u * u)); m = moved(pic("coin", size, size), rx=g.uniform(20, 75), ry=math.degrees(a) + 180 + g.uniform(-40, 40), rz=g.uniform(0, 360)); rows.append(("pics", m.move(x, y + 0.9, z), 1.0))
    return rows


# ------------------------------------------------------------------------------------------------ the forest of tape
def strand(h, seed=0, w=4.6, lean=6.0):
    """One ribbon of tape grown up from the sand like kelp."""
    g = np.random.default_rng(seed); n = 12; u = np.linspace(0, 1, n); a, b = g.uniform(0, TAU, 2); P = np.stack([lean * u * math.sin(a) + 3.4 * u ** 0.6 * np.sin(u * 8.5 + b), -5 + (h + 5) * u, lean * u * math.cos(a) + 3.4 * u ** 0.6 * np.cos(u * 7.1 + a)], 1); q = a + 2.6 * u * (1 if g.random() < 0.5 else -1); return P, ribbon(P, np.stack([np.cos(q), 0 * q, np.sin(q)], 1), w * np.where(u > 0.94, 0.45, 1.0), 1.0, g.uniform(0, 8))


def cassette_wall(W=150.0, H=94.0, depth=9.0):
    """The giant cassette, middle of its window at the origin, front and back, all in flat shapes so that it stays crisp from near."""
    cy = H * 0.065; box_ = lambda x0, y0, x1, y1, b: [(x0 + b, y0), (x1 - b, y0), (x1, y0 + b), (x1, y1 - b), (x1 - b, y1), (x0 + b, y1), (x0, y1 - b), (x0, y0 + b)]      # noqa: E731
    hole = box_(-0.300 * W, -0.205 * H, 0.300 * W, 0.205 * H, 7.0); out = box_(-W / 2, -H / 2 - cy, W / 2, H / 2 - cy, 5.0); lab = box_(-0.455 * W, -0.305 * H, 0.455 * W, 0.375 * H, 3.0); rows = [("flat", facing(prims.extrude_xy(out, depth, [hole], caps=False), None), NAVY)]
    y0, y1 = -0.305 * H, 0.375 * H; band = lambda a, b, c, d: [(-0.455 * W, a), (0.455 * W, b), (0.455 * W, d), (-0.455 * W, c)]      # noqa: E731
    for f in (-1, 1):
        z = lambda k: f * (depth / 2 + 0.16 * k); P = lambda poly, k, col, holes=(): rows.append(("flat", plate(poly, z(k), holes, front=f), col))      # noqa: E731,B023
        P(out, 0, "#22389a", [hole]); P(out, 1, INK, [list(map(tuple, shrink(out, 1.6)))]); P(lab, 1, CREAM, [hole]); P(lab, 3.4, INK, [list(map(tuple, shrink(lab, 0.9)))])
        for a, b, c, d, col in ((-0.055 * H, 0.0, -0.17 * H, -0.115 * H, PINK), (-0.17 * H, -0.115 * H, -0.265 * H, -0.21 * H, LEMON), (-0.265 * H, -0.21 * H, -0.295 * H, -0.24 * H, "#1fb0b8")):
            for x0, x1 in ((-0.449, -0.300), (0.300, 0.449)):
                g = lambda y_a, y_b, x: y_a + (y_b - y_a) * (x + 0.455) / 0.91; P([(x0 * W, g(a, b, x0)), (x1 * W, g(a, b, x1)), (x1 * W, g(c, d, x1)), (x0 * W, g(c, d, x0))], 2, col)      # noqa: E731
        for a, b, c, d, col in ((-0.205, -0.205, -0.262, -0.216, LEMON), (-0.262, -0.216, -0.292, -0.246, "#1fb0b8")):
            P([(-0.3 * W, a * H), (0.3 * W, b * H), (0.3 * W, d * H), (-0.3 * W, c * H)], 2, col)
        x = np.linspace(-0.40, 0.40, 44) * W; w = np.stack([x, 0.300 * H + 1.7 * np.sin(x * 0.38) * np.sin(x * 0.06 + 1)], 1); d_ = tk.unit(np.c_[np.gradient(w, axis=0), np.zeros(len(w))]); n = np.stack([-d_[:, 1], d_[:, 0]], 1) * 0.5; G = np.stack([np.c_[w - n, np.full(len(w), z(3))], np.c_[w + n, np.full(len(w), z(3))]], 1); rows.append(("flat", facing(grid_mesh(G), (0, 0, f)), INK))
        P(hole, 3.6, INK, [list(map(tuple, [(x_ * 0.985, y_ * 0.965) for x_, y_ in hole]))])
        tz = [(-0.30 * W, -H / 2 - cy + 1), (-0.25 * W, -0.375 * H), (0.25 * W, -0.375 * H), (0.30 * W, -H / 2 - cy + 1)]; P(tz, 2, INK); P(shrink(tz, 1.0), 3, "#5a58a8")
        for sx in (-1, 1):
            for yy in (-0.51, 0.40):
                d0 = moved(mf.disc(2.3, 12), rx=90 * f).move(sx * 0.475 * W, yy * H, z(2)); rows.append(("flat", facing(d0, (0, 0, f)), INK)); d1 = moved(mf.disc(1.6, 12), rx=90 * f).move(sx * 0.475 * W, yy * H, z(3)); rows.append(("flat", facing(d1, (0, 0, f)), BRASS))
            for i in range(5):
                for j in range(3):
                    x_, y_ = sx * (0.322 + 0.027 * i) * W, -0.078 * H - 0.036 * j * H + 0.055 * H * sx * (0.322 + 0.027 * i) / 0.91; rows.append(("flat", facing(moved(mf.disc(0.45 + 0.42 * j, 8), rx=90 * f).move(x_, y_, z(3)), (0, 0, f)), CREAM))
    del y0, y1, band; return rows


def pencil(l=46.0, r=1.7):
    """A pencil along +x from the origin, point at x = l."""
    c = lambda x0, x1, r0, r1, col, n=6: ("flat", facing(moved(mf.cylinder(r0, x1 - x0, n, True, r1), x0, 0, 0, rz=-90), None), col)      # noqa: E731
    return [c(-7, -4.5, r * 1.1, r * 1.1, PINK, 10), c(-4.5, -2.5, r * 1.15, r * 1.15, BRASS, 10), c(-2.5, l - 7.5, r, r, LEMON), c(l - 7.5, l - 2.0, r, r * 0.36, "#f0c890", 8), c(l - 2.0, l, r * 0.36, 0.05, INK, 8)]


def reel_wheel(r):
    """A reel of tape on edge, facing -z and +z."""
    return [("pics", two("reel", 2 * r, 2 * r, 0, 0, 2.6), 1.0), ("tape", facing(moved(mf.cylinder(r * 0.93, 2.4, 22, False), 0, 0, 0, rx=90).move(0, 0, -1.2), None), 0.8)]


# ------------------------------------------------------------------------------------------------ on board
def lamp_globe(h=9.0, r=1.7, col=LEMON):
    """A brass lamp with three globes, standing on y = 0."""
    rows = [("flat", mf.lathe([(1.7, 0), (1.5, 0.8), (0.5, 1.4), (0.42, h * 0.8), (0.9, h * 0.84), (0.3, h * 0.9)], 8), BRASS)]
    for i in range(3):
        a = TAU * i / 3; p = V(math.sin(a) * r * 1.35, h, math.cos(a) * r * 1.35); m = mf.sphere(r, 9, 6); m.C[:, :3] = np.float32(tk.rgb(col) * (0.82 + 0.26 * m.N[:, 1:2])); rows.append(("glow", m.move(*p), None)); rows.append(("flat", struts([(0, h * 0.82, 0)], [p - [0, r, 0]], 0.22, 4), BRASS))
    return rows


def chandelier(drop=39.0, r=8.5):
    """A chandelier that hangs from the origin; its middle is `drop` below. Three crowns of glass, a jellyfish asleep in the lowest."""
    y = -drop; rows = [("flat", struts([(0, 0, 0)], [(0, y + 7, 0)], 0.45, 5), BRASS), ("flat", octa([(0, y + q, 0) for q in np.arange(9, drop - 1, 3.2)], 0.95), BRASS), ("flat", mf.lathe([(0.4, 7), (1.6, 5.4), (1.0, 3.6), (2.6, 2.0), (1.6, 0.0), (2.2, -2.2), (0.05, -6.5)], 10).move(0, y, 0), GOLD)]
    for n, rr, yy, h in ((14, r, 0.0, 2.6), (10, r * 0.66, 3.6, 2.2), (6, r * 0.36, 6.6, 1.8)):
        rows.append(("flat", moved(tk.ring_pipe(rr, 0.42, 22, 4), 0, y + yy, 0, rx=90), BRASS)); a = np.arange(n) * TAU / n; P = np.stack([rr * np.sin(a), np.full(n, y + yy), rr * np.cos(a)], 1); rows += [("flat", struts(P, P + [0, h * 0.6, 0], 0.42, 5), CREAM), ("glow", octa(P + [0, h * 0.6 + 0.9, 0], 0.95), "#ffe27a"), ("flat", struts(P[::2], np.tile([[0, y + yy - 0.6, 0]], (len(P[::2]), 1)), 0.26, 4), GOLD)]
        q = np.stack([np.stack([rr * np.sin(a + 0.5 * TAU / n), np.full(n, y + yy - 1.9), rr * np.cos(a + 0.5 * TAU / n)], 1)])[0]; rows.append(("glow", octa(q, 0.62), "#b8f4ff"))
        for i in range(n):
            rows.append(("glow", octa([P[i] * [1, 0, 1] + (P[(i + 1) % n] - P[i]) * [u, 0, u] + [0, y + yy - 3.4 * u * (1 - u), 0] for u in (0.25, 0.75)], 0.34), "#dff8ff"))
    return inked(rows, 0.28)


def jelly(k=4.6, col=PINK, col2="#a83ae0", frill=LEMON, eyes="eyes2", sway=0.0):
    """A jellyfish that dances, looking toward -z, 1.6 k high, middle at the origin: striped bell with a scalloped hem, a frill, five curly legs, big eyes, a smile."""
    n = 14; a = np.arange(n + 1) * TAU / n; hem = 0.5 + 0.5 * np.cos(a * 7); shade = lambda N: (0.74 + 0.36 * np.clip(N @ tk.unit(V(-0.35, 0.8, -0.5)), -0.5, 1))[:, None]      # noqa: E731
    ring = lambda r, y, w=0.0, d=0.0: np.stack([(r + w * hem) * np.sin(a), y - d * hem, (r + w * hem) * np.cos(a)], 1)      # noqa: E731
    G = np.stack([ring(0.375, -0.02, 0.03, 0.09), ring(0.40, 0.12), ring(0.36, 0.34), ring(0.235, 0.53), ring(0.012, 0.62)]); bell = grid_mesh(G, out=(G - V(0, 0.1, 0)).reshape(-1, 3)); N = bell.N.astype(float)
    band = np.tile((np.arange(n + 1) % 2 == 0)[None], (5, 1)).reshape(-1, 1); bell.C[:, :3] = np.float32(np.where(band, tk.rgb(col), 0.55 * tk.rgb(col) + 0.45 * tk.rgb(col2)) * shade(N) * np.where(G.reshape(-1, 3)[:, 1:2] < 0.02, 1.18, 1.0))
    F = np.stack([ring(0.30, 0.02), ring(0.33, -0.20, 0.09, -0.03)]); f = both(grid_mesh(F, out=(F * [1, 0, 1]).reshape(-1, 3)), 0.012); f.C[:, :3] = np.float32(tk.rgb(frill) * np.where(np.abs(f.P[:, 1:2]) > 0.1, 1.0, 0.72)); legs = []; dome = mf.concat([bell])
    for i in range(5):
        b = TAU * (i + 0.5) / 5; u = np.linspace(0, 1, 6); r_ = 0.17 + 0.06 * np.sin(u * 6.0 + i + sway); P = np.stack([r_ * np.sin(b + 0.9 * u), -0.04 - (0.72 + 0.08 * (i % 2)) * u, r_ * np.cos(b + 0.9 * u)], 1); m = pipe_along(P, np.array([0.060, 0.062, 0.054, 0.044, 0.034, 0.012]), 4); m.C[:, :3] = np.float32(tk.rgb((col2, frill)[i % 2]) * (0.86 + 0.24 * (P[0, 1] + 0.04 - m.P[:, 1:2]) * -1.0 + 0.12)); legs.append(m)
    legs = mf.concat(legs); q = np.linspace(-0.55, 0.55, 5); smile = path_bar(np.stack([0.40 * np.sin(q * 0.62), 0.085 + 0.055 * (q / 0.55) ** 2, -0.415 * np.cos(q * 0.62)], 1), 0.022) if "path_bar" in globals() else None
    look = pic(eyes, 0.66, 0.35, nx=6, ny=4); y = 0.285 + look.P[:, 1]; b = look.P[:, 0] / 0.38; r_ = np.interp(y, [0.10, 0.34, 0.53], [0.40, 0.36, 0.25]) + 0.035; look = facing(mf.Mesh(np.stack([r_ * np.sin(b), y, -r_ * np.cos(b)], 1), look.I, look.N, look.UV), None)
    rows = [("glow", bell, None), ("glow", f, None), ("glow", legs, None), ("ink", ink(dome, 0.022), None), ("ink", ink(legs, 0.016), None), ("pics", look, 1.08)] + ([("glow", smile, INK)] if smile is not None else [])
    return place(rows, k=k)


def couple(k=4.2, i=0):
    """Two jellyfish in evening dress, arm in arm, 11 m high, middle at the origin."""
    w = 0.80 * k; c = ((PINK, "#8a3af0", LEMON), ("#ff9a3a", "#d8287a", AQUA), (AQUA, "#3a5af0", PINK))[i % 3]; d = (("#b48cff", "#6a2ad8", AQUA), (AQUA, "#2a7ad8", LEMON), (PINK, "#a02ad0", LEMON))[i % 3]
    rows = place(jelly(k, *c, "eyes3", 0.0), -w * 0.52, 0, 0, yaw=-52, roll=-5) + place(jelly(k * 0.95, *d, "eyes1", 1.6), w * 0.52, -0.2, 0, yaw=52, roll=5)
    rows += place(tophat(k * 0.20, 1.6, (RED, LEMON, AQUA)[i % 3]), -w * 0.50, k * 0.56, 0, roll=8) + place(bow(k * 0.46, (RED, LEMON, AQUA)[i % 3]), w * 0.44, k * 0.60, -k * 0.10, yaw=30, roll=-12)
    q = np.arange(10) * TAU / 10; rows.append(("flat", octa(np.stack([w * 0.52 + k * 0.40 * np.sin(q), np.full(10, -k * 0.10), k * 0.40 * np.cos(q)], 1), k * 0.045), CREAM)); return rows


def plaster(w=20.0, h=6.5):
    """A sticking plaster, flat, facing -z."""
    o = [(sx * (w / 2 - h * 0.3 * (1 - math.cos(a))), sy * h / 2 * math.sin(a)) for sx, sy, A in ((1, 1, (0.2, 1.57)), (-1, 1, (1.57, 0.2)), (-1, -1, (0.2, 1.57)), (1, -1, (1.57, 0.2))) for a in np.linspace(A[0], A[1], 4)]; o = [(sx * w / 2 * (1 if abs(q) < 0.6 else 0.96), sy * h / 2 * (1 if abs(q) >= 0.6 else 0.6)) for sx, sy, q in ((1, 1, 0.3), (1, 1, 0.9), (-1, 1, 0.9), (-1, 1, 0.3), (-1, -1, 0.3), (-1, -1, 0.9), (1, -1, 0.9), (1, -1, 0.3))]
    rows = [("flat", plate(o, 0.0), INK), ("flat", plate(shrink(o, 0.5), -0.15), "#f0b48a"), ("flat", plate([(-h * 0.5, -h * 0.5 + 0.5), (h * 0.5, -h * 0.5 + 0.5), (h * 0.5, h * 0.5 - 0.5), (-h * 0.5, h * 0.5 - 0.5)], -0.3), CREAM)]
    rows += [("flat", facing(moved(mf.disc(0.32, 6), sx * w * x, y * h, -0.32, rx=-90), (0, 0, -1)), "#b06a4a") for sx in (-1, 1) for x in (0.27, 0.36) for y in (-0.22, 0.0, 0.22)]; return rows


def funnel(h=44.0, r=11.0, cols=(RED, CREAM, INK)):
    """A ship's funnel, open at the top."""
    s = lambda y0, y1, c: ("flat", mf.lathe([(r * (1 - 0.0015 * y0), y0), (r * (1 - 0.0015 * y1), y1)], 18).scale(0.8, 1, 1.15), c)      # noqa: E731
    return inked([s(0, h * 0.52, cols[0]), s(h * 0.52, h * 0.72, cols[1]), s(h * 0.72, h, cols[2])], 0.5) + [("flat", mf.disc(r * 0.93, 18).scale(0.8, 1, 1.15).move(0, h - 0.4, 0), "#2a1a4a"), ("flat", moved(tk.ring_pipe(r * 0.98, 0.7, 18, 4), 0, h, 0, rx=90).scale(0.8, 1, 1.15), "#4a3a7a")]


# ------------------------------------------------------------------------------------------------ the deep
def rim(P, c, w):
    """A thin three-sided bar along the closed line P round c."""
    d = tk.unit((P - c) * [1, 1, 0]); G = np.stack([P + d * w, P + [0, 0, -1.0 * w], P - d * w * 0.7 + [0, 0, 0.5 * w]]); G = np.concatenate([G, G[:1]]); C = P[None] + 0 * G; return grid_mesh(G, closed=True, out=(G - C)[:, list(range(len(P))) + [0]].reshape(-1, 3))


def fishfist(z=5.2):
    """A school of flat fish that swims as a raised fist, about 34 m high, facing -z: four fingers, a thumb across them, a wrist."""
    at = []
    for f in range(4):                                                       # fingers: columns of three, the outer ones shorter
        x = (f - 1.5) * 6.0; top = (10.6, 12.6, 12.2, 9.8)[f]; at += [(x, top - 3.7 * i, -1.6, 90 - 4 * (f - 1.5), 1.0, ("note0", "note2")[f % 2]) for i in range(3)]
    at += [(-12.6 + 5.0 * i, -1.4 + 0.9 * i, -3.0, 10, 1.18, "note1") for i in range(4)]              # thumb, over the fingers
    at += [(x * 5.6 + (0.0, 2.2)[r % 2], -5.4 - 3.5 * r, 0.0, 0, 1.0, ("note2", "note0")[r % 2]) for r in range(2) for x in (-1.7, -0.7, 0.3, 1.3)]
    at += [(x * 5.2, -12.4 - 3.6 * r, 0.6, 0, 0.92, "note1") for r in range(3) for x in (-1.0, 0.0, 1.0)]
    return [("pics", moved(two(n, 1.55 * z * k, 1.24 * z * k), x, y, d, rz=a), 1.1) for x, y, d, a, k, n in at]


def horn(h=26.0, r=9.0, col=PINK, hot=1, lean=0.0, wall=False, petals=7):
    """A coral that is a loudspeaker: a stalk that opens into a wavy bell toward -z, bright inside, the cone deep in it. Stands on y = 0; wall=True: grows out of a cliff behind it, middle of the bell at the origin."""
    c = V(0, 0, 0) if wall else V(lean, h, 0); P = np.array([(0, -h * 0.42, r * 2.3), (0, -h * 0.34, r * 1.5), (0, -h * 0.14, r * 0.95), (0, -h * 0.02, r * 0.45), (0, 0, 0)], float) if wall else np.array([(0, -4, 5), (0, h * 0.35, 6.5), (lean, h * 0.72, 5.0), (lean, h * 0.93, 2.6), (lean, h, 0)], float); petals = 6 if wall else petals; n = 2 * petals; a = np.arange(n) * TAU / n; col2 = {PINK: "#ffb0dc", LEMON: "#ff8a3c", AQUA: "#a8fff0", CORAL: "#ffd27a"}.get(col, "#ff7ac8")
    stem = pipe_along(P, np.array([0.34, 0.25, 0.24, 0.30, 0.44]) * r, 6 if wall else 9); wav = lambda k: 1 + 0.10 * k * np.cos(petals * a); ringp = lambda q, z, k: np.stack([c[0] + q * r * wav(k) * np.sin(a), c[1] + q * r * wav(k) * np.cos(a), np.full(n, z * r) - 0.10 * r * k * np.cos(petals * a)], 1)      # noqa: E731
    G = np.stack([ringp(0.42, 0.05, 0), ringp(0.56, -0.22, 0.2), ringp(0.80, -0.48, 0.6), ringp(1.08, -0.66, 1.0)]); outer = grid_mesh(G, closed=True, out=np.repeat((G - c) * [1, 1, 0], 1, 0)[:, list(range(n)) + [0]].reshape(-1, 3)); G2 = np.stack([ringp(1.06, -0.72, 1.0), ringp(0.82, -0.62, 0.55), ringp(0.60, -0.40, 0.0)]); inner = grid_mesh(G2, closed=True, out=(c + [0, 0, -3 * r] - G2)[:, list(range(n)) + [0]].reshape(-1, 3))
    deep_ = tk.rgb({PINK: "#6a1a8a", LEMON: "#b02a50", AQUA: "#1a4aa8", CORAL: "#7a1a6a"}.get(col, "#2a1a80")); k_ = np.clip((np.hypot(inner.P[:, 0] - c[0], inner.P[:, 1] - c[1]) / r - 0.60) / 0.40, 0, 1)[:, None]; inner.C[:, :3] = np.float32(deep_ * (1 - k_) + tk.rgb(col2) * 0.86 * k_)
    rows = [("coral", mf.concat([stem, outer]), col), ("flat", inner, None), ("pics", pic("woofer%d" % hot, r * 1.26, r * 1.26).move(*(c + [0, 0, -r * 0.39])), None if hot else col)]; return rows + [("ink", ink(outer if wall else mf.concat([stem, outer]), 0.030 * r + 0.15), None), ("ink", rim(G[3], c, 0.055 * r), INK)]


def amp(w=16.0, h=22.0, d=10.0, col="#5a3ac0"):
    """A rock that is a loudspeaker box: two cones, corners grown round."""
    b = cbox(w, h, d, 1.0).move(0, h / 2, 0); return inked([("coral", b, col)], 0.5) + [("pics", pic("woofer1", w * 0.80, w * 0.80, 0, h * 0.34).move(0, 0, -d / 2 - 0.2), 1.0), ("pics", pic("woofer0", w * 0.42, w * 0.42, 0, h * 0.80).move(0, 0, -d / 2 - 0.2), LEMON)]


def organ(n=5, h=30.0, r=2.6, col=BRASS):
    """Vents of the deep: a row of organ pipes with mouths, standing on y = 0."""
    rows = []
    for i in range(n):
        x = (i - (n - 1) / 2) * r * 2.3; hh = h * (1 - 0.13 * abs(i - (n - 1) / 2) - 0.05 * (i % 2)); m = mf.lathe([(r * 0.35, -3), (r, r * 2.0), (r, hh)], 10).move(x, 0, 0); rows += [("flat", m, (col, "#c97b2c")[i % 2]), ("ink", ink(m, 0.3), None), ("flat", mf.disc(r * 0.94, 10).move(x, hh - 0.2, 0), INK), ("flat", facing(plate([(-r * 0.62, 0), (r * 0.62, 0), (0, r * 1.7)], 0).move(x, r * 2.3, -r * 1.02), (0, 0, -1)), INK), ("flat", facing(plate([(-r * 0.75, -0.5), (r * 0.75, -0.5), (r * 0.75, 0.1), (-r * 0.75, 0.1)], 0).move(x, r * 2.3, -r * 1.12), (0, 0, -1)), CREAM)]
    return rows


def eyeball(r, iris=GOLD, lid=VIOLET, shut=0.42):
    """A big eye that shines by itself, looking toward -z."""
    def cap(q, g, c, dx=0.0, dy=0.0, seg=22):
        th = np.linspace(0, math.asin(q), 4); m = facing(mf.lathe([(max(r * g * math.sin(x), 0.001), r * g * math.cos(x)) for x in th], seg), None); return ("glow", moved(m, rx=-90 + dy, ry=dx) if not dx else moved(moved(m, rx=-90 + dy), ry=dx), c)

    m = mf.sphere(r, 20, 12); rows = [("glow", m, "#f2ecd6"), ("ink", ink(m, 0.06 * r), None), cap(0.66, 1.010, INK), cap(0.59, 1.020, iris), cap(0.36, 1.030, INK), cap(0.12, 1.045, "#ffffff", 13, 15, 10)]
    a = np.linspace(0, math.pi, 13); b = np.linspace(-0.35, 1.0 - shut * 0.55, 6); G = np.array([[(1.07 * r * math.cos(q) * 1.0, 1.07 * r * math.sin(q) * math.cos(e * math.pi / 2) if False else 1.07 * r * math.sin(q) * math.sin(math.pi / 2 - e * math.pi / 2 * 0.98 + 0.0), -1.07 * r * math.sin(q) * math.cos(math.pi / 2 - e * math.pi / 2 * 0.98)) for e in b] for q in a]); lid_ = grid_mesh(G, out=G.reshape(-1, 3))
    rows += [("glow", both(lid_, 0.02 * r), painted_(lid, 0.75)), ("ink", path_bar(G[:, -1] * 1.01, [0.05 * r], 5), None)]; return rows


def painted_(c, k):
    return tuple(np.asarray(tk.rgb(c)[:3]) * k)


def boat(l=26.0):
    """A rowing boat that is a pirate station: DJ, mast with a loudspeaker, dish."""
    q = np.linspace(-1, 1, 9); w = 5.0 * np.sqrt(np.maximum(1 - np.abs(q) ** 2.4, 0.0)) + 0.1; G = np.array([[(x * l / 2, 0.0 + 1.6 * abs(x) ** 2, 0), (x * l / 2, 1.2 + 1.6 * abs(x) ** 2, -a * 0.75), (x * l / 2, 5.0 + 2.2 * abs(x) ** 2, -a)] for x, a in zip(q, w)]); a = grid_mesh(G, out=np.tile([0, 0, -1.0], (27, 1))); b = grid_mesh(G * [1, 1, -1], out=np.tile([0, 0, 1.0], (27, 1))); m = mf.concat([a, b]); rows = [("planks", both(m, 0.4), "#c0603c"), ("ink", ink(m, 0.4), None), ("pics", two("radio", 13.0, 16.1, -1.0, 11.0, 0.4), 1.05), ("flat", struts([(8, 2, 0)], [(8.6, 27, 0)], 0.45, 5), BRASS), ("flat", cbox(9.0, 3.4, 5.0).move(4.5, 6.0, 0), WINE)]
    return rows + place(horn(7.0, 4.2, LEMON, 1), 8.6, 21, 0, yaw=0) + [("glow", octa([(8.6, 31, 0)], 0.9), RED)]


def clam(R=70.0, n=14):
    """Lower half of a giant shell with a dance floor in it (floor at y = 0), and the upper half as a band shell. Returns (bowl, band shell round its foot)."""
    a = np.linspace(0, TAU, 2 * n * 2 + 1); wav = 1 + 0.045 * np.cos(a * n); G = np.array([[(R * k * w_ * math.sin(q), y * (1 + 0.0), R * k * w_ * math.cos(q)) for k, y in ((1.10, 5.0), (1.12, 2.0), (0.98, -9.0), (0.66, -20.0), (0.20, -27.0))] for q, w_ in zip(a, wav)]); m = grid_mesh(G, out=(G * [1, 0.4, 1] - [0, 6, 0]).reshape(-1, 3)); inner = np.array([[(R * k * w_ * math.sin(q), y, R * k * w_ * math.cos(q)) for k, y in ((1.10, 5.0), (1.00, 0.0))] for q, w_ in zip(a, wav)]); nq = 4 * (G.shape[1] - 1) * (len(a) - 1); fl = np.repeat(np.cos(a * n) > -0.1, G.shape[1])[:, None]; m.C[:, :3] = np.float32(np.where(fl, tk.rgb("#ff7ab4"), tk.rgb("#ffd0b0"))) if len(m.P) == len(fl) else m.C[:, :3]; rows = [("flat", m, None), ("flat", grid_mesh(inner, out=(-inner * [1, 0, 1] + [0, 30, 0]).reshape(-1, 3)), "#ffe4d8"), ("ink", ink(m, 0.7), None)]
    b = np.linspace(-1.25, 1.25, 2 * n + 1); H = 86.0; sh = []
    for i, q in enumerate(b):
        r_ = H * (1.0 - 0.10 * abs(q) ** 2) * (1 + (0.035 if i % 2 else -0.02)); z = 2.6 if i % 2 else -2.6; sh.append([(k * r_ * math.sin(q), k * r_ * math.cos(q), 26.0 * k * k - 16.0 * k ** 4 + z * k) for k in (0.05, 0.35, 0.68, 0.92, 1.0)])
    sh = np.array(sh); f = grid_mesh(sh, out=np.tile([0, 0, -1.0], (sh.shape[0] * 5, 1))); fl = np.repeat(np.arange(len(b)) % 2 == 1, 5)[:, None]; f.C[:, :3] = np.float32(np.where(fl, tk.rgb("#ff5aa8"), tk.rgb("#c23a9a"))) if len(f.P) == len(fl) else f.C[:, :3]; band = [("flat", f, None), ("flat", turned(f).move(0, 0, 1.4), "#a878e0"), ("flat", path_bar(sh[:, -1], [1.6], 5), CREAM), ("ink", path_bar(sh[:, -1] + [0, 1.0, 0.9], [1.7], 4), None)]
    for i in range(1, len(b) - 1, 2):
        band.append(("flat", path_bar(sh[i] + [0, 0, -0.5], [0.55], 4), LEMON))
    return rows, band


def fork(l=62.0, w=15.0, eyes=0):
    """A fork that stabs along -y: points at y = 0, handle up."""
    st, dk = "#dfe8f6", "#93a6cc"; rows = []; t_ = w / 7
    for i in range(4):
        x = (i - 1.5) * t_ * 1.9; m = moved(mf.lathe([(0.05, 0), (t_ * 0.42, 3.0), (t_ * 0.55, 13.0)], 6), x, 0, 0); rows.append(("flat", m, st))
    head = [(-w / 2, 12.5), (w / 2, 12.5), (w / 2, 17), (w * 0.36, 23), (w * 0.13, 27), (w * 0.10, l * 0.72), (w * 0.17, l * 0.86), (w * 0.12, l * 0.98), (0, l), (-w * 0.12, l * 0.98), (-w * 0.17, l * 0.86), (-w * 0.10, l * 0.72), (-w * 0.13, 27), (-w * 0.36, 23), (-w / 2, 17)]; body = facing(prims.extrude_xy(head, 2.4), None); rows += [("flat", body, st), ("flat", facing(plate([(x * 0.6, l * 0.70 + (y - l * 0.70) * 0.86) for x, y in head[5:12]], -1.35), (0, 0, -1)), dk)]; rows = inked(rows, 0.42)
    return rows + [("pics", pic("eyes%d" % eyes, w * 0.86, w * 0.457, 0, 17.5).move(0, 0, -1.6), 1.05), ("flat", facing(plate([(-3, 0), (3, 0), (1.8, -1.2), (-1.8, -1.2)], -1.5).move(0, 13.6, 0), (0, 0, -1)), INK)]


def spoon(l=44.0, w=13.0):
    """A teaspoon along +y from the middle of its handle's end at the origin, bowl at the far end, looking toward -z."""
    st, dk = "#dfe8f6", "#93a6cc"; q = np.linspace(0, TAU, 19)[:-1]; bowl = [(w / 2 * math.sin(a), l - w * 0.62 + w * 0.66 * math.cos(a)) for a in q]; hd = [(-w * 0.13, 0), (w * 0.13, 0), (w * 0.08, l * 0.45), (w * 0.10, l - w * 1.15), (-w * 0.10, l - w * 1.15), (-w * 0.08, l * 0.45)]; rows = inked([("flat", facing(prims.extrude_xy(bowl, 2.2), None), st), ("flat", facing(prims.extrude_xy(hd, 1.8), None), st)], 0.42); c = np.mean(bowl, 0)
    return rows + [("flat", plate([tuple(c + (np.array(p) - c) * 0.76) for p in bowl], -1.3), dk), ("pics", pic("eyes3", w * 0.74, w * 0.40, 0, c[1] + 1.0).move(0, 0, -1.6), 1.05), ("flat", facing(moved(mf.disc(w * 0.10, 10), 0, c[1] - w * 0.26, -1.5, rx=-90), (0, 0, -1)), PLUM)]


def lighthouse(h=84.0):
    """A lighthouse that went down with its light on."""
    n = 6; rows = []
    for i in range(n):
        y0, y1 = h * i / n, h * (i + 1) / n; r = lambda y: 13.0 - 5.2 * y / h; rows.append(("planks", mf.lathe([(r(y0), y0), (r(y1), y1)], 16), (RED, CREAM)[i % 2]))      # noqa: E731
    rows += [("flat", mf.lathe([(10.5, h), (11.2, h + 1.6), (6.4, h + 1.7), (6.4, h + 11.5)], 14), "#2a3a78"), ("flat", mf.lathe([(8.2, h + 11), (7.6, h + 13), (0.05, h + 20)], 14), RED)]; rows = inked(rows, 0.5)
    rows += [("glow", mf.cylinder(6.6, 7.0, 14, False).move(0, h + 3.2, 0), LEMON), ("flat", struts([(6.8 * math.sin(a), h + 1.6, 6.8 * math.cos(a)) for a in np.arange(7) * TAU / 7], [(6.8 * math.sin(a), h + 11.4, 6.8 * math.cos(a)) for a in np.arange(7) * TAU / 7], 0.35, 4), INK), ("pics", bent("eyes1", 19.0, 10.1, 9.9, h * 0.66, 8), 1.05)]
    rows.append(("flat", path_bar([(9.9 * 1.09 * math.sin(a), h * 0.50 - 2.5 * math.cos(a * 2.2), -9.9 * 1.09 * math.cos(a)) for a in np.linspace(-0.42, 0.42, 7)], [0.6], 5), INK)); return rows


def treasure():
    """An open chest, stuffed with bills nobody paid."""
    rows = [("planks", cbox(30, 13, 19, 0.8).move(0, 6.5, 0), "#a8603a")]
    lid = facing(moved(prims.extrude_xy([(0, 0)] + [(10 + 10 * math.cos(a), 9 * math.sin(a)) for a in np.linspace(math.pi, 0, 8)][1:], 30.0), ry=-90), None); rows.append(("planks", moved(lid, 0, 13, 9.0, rx=-62), "#8a4a30")); rows = inked(rows, 0.45)
    rows += [("flat", cbox(2.4, 13.6, 19.8).move(x, 6.5, 0), BRASS) for x in (-11, 11)] + [("flat", cbox(5, 5, 1.2).move(0, 10.5, -9.8), GOLD)] + place(coins(14, 13.5, 5, 9, 4.4), 0, 12.0, 0); return rows
