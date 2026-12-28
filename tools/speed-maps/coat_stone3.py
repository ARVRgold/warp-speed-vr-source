"""STONEWOOD's third coat (Dec 23): everything is printed now. The meadow is a patchwork cut along the paths, the banks and the hills; the
strata run only where there is a hill; the moon's shadow is one flat blue-violet shape; every stone has a face on every side.
Colliders, boxes and markers stay as the old builder made them: old parts are hidden and drawn again."""
import hashlib
import inspect
import math
import os

import numpy as np

import coat_print as cp
import coat_stone3_pages as pg
import coatkit as ck
from coat_stone3_pages import BONE, CORAL, CREAM, K, LIME, MARI, MOSS, PLUM, ROSE, SKY, TEAL, VIOLET
from coatkit import mf, rgb, unit
from mapforge import noise as nz

smooth = ck.smooth
LOW = np.array([.70, .62, .98])                                                                 # what the blue-violet side does to a color
SHADE = {MOSS: "#4a63d8", MARI: "#c25a86", CORAL: "#9a48b8", VIOLET: "#4b39b4"}
STONE = ("limestone_monolith", "limestone_blocks", "greenstone")


def light(s):
    """Night in the sky, but the paper is lit: near-white from everywhere, so a color prints as it was mixed."""
    s.env.ambient(sky="#dcd6fb", equator="#cdc2ea", ground="#a892cc", intensity=1.0); sun = s.env.data["sun"]; s.env.sun(azimuth=sun["azimuth"], elevation=sun["elevation"], color="#ffe2b8", intensity=0.36, shadows=True, shadowStrength=0.62)
    s.env.fog(density=.0010, color="#4a3aa0")


def pages():
    src = open(pg.__file__).read(); head = src.split("# ====")[0]; M = {}

    def code(fn):                                                                               # the text of this painting and of everything it calls
        t = inspect.getsource(fn); return head + t + ("".join(inspect.getsource(f) for f in pg.HEADS + [pg._head]) if fn is pg.p_faces else "".join(inspect.getsource(f) for f in pg.BOARDS + [pg._board]) if fn is pg.p_boards else "".join(inspect.getsource(f) for f in pg.STRIPS + [pg._strip]) if fn is pg.p_strips else "")
    kind = dict(quilt="coat_quilt_grass", strata="coat_strata_stone", road="coat_road_soil", faces="coat_faces_stone", boards="coat_boards_stone", strips="coat_strips_stone", bark="coat_bark_wood", rings="coat_rings_wood", leaves="coat_leaves_grass", brook="coat_brook_water")
    for k, (fn, size) in pg.PAGES.items():
        M[k] = cp.page("stone3_" + k, fn, size, tile={"bark": 6.5, "leaves": 5.2}.get(k, 1.0), code=code(fn), mat=kind[k])
    return M


# ================================================================================================= the ground
def on_edge(T, A, f, c, sel, eps=0.06, steps=7):
    """Cuts triangles along the curve f(x, z) = c. The crossing is searched on the edge itself, so a coarse mesh still gets a true curve."""
    d = f(T[..., 0], T[..., 2]) - c; d = np.where(np.abs(d) < eps, 0.0, d); go = sel & (d.min(1) < 0) & (d.max(1) > 0); src = np.arange(len(T))
    if not go.any():
        return T, A, src
    g = np.flatnonzero(go); D = d[g]; s = np.sign(D); two = (s == 0).any(1); lone = np.where(two, np.argmin(np.abs(s), 1), np.argmax(s * -np.sign(s.sum(1, keepdims=True)), 1)); r = np.stack([lone, (lone + 1) % 3, (lone + 2) % 3], 1); k = np.arange(len(g))[:, None]; P, B, D = T[g][k, r], A[g][k, r], D[k, r]

    def mix(i, j, q):
        a, b, da, db, Ba, Bb = P[q, i], P[q, j], D[q, i], D[q, j], B[q, i], B[q, j]; swap = (a[:, 0] > b[:, 0]) | ((a[:, 0] == b[:, 0]) & (a[:, 2] > b[:, 2])); sw = swap[:, None]; a, b = np.where(sw, b, a), np.where(sw, a, b); da, db = np.where(swap, db, da), np.where(swap, da, db); Ba, Bb = np.where(sw, Bb, Ba), np.where(sw, Ba, Bb)
        lo, hi = np.zeros(len(a)), np.ones(len(a)); sa = np.sign(da)
        for _ in range(steps):
            m = (lo + hi) / 2; p = a + (b - a) * m[:, None]; same = np.sign(f(p[:, 0], p[:, 2]) - c) == sa; lo, hi = np.where(same, m, lo), np.where(same, hi, m)
        t = ((lo + hi) / 2)[:, None]; return a + (b - a) * t, Ba + (Bb - Ba) * t
    outT, outA, outS = [T[~go]], [A[~go]], [src[~go]]; q = np.flatnonzero(two)
    if len(q):
        p, b = mix(1, 2, q); outT += [np.stack([P[q, 0], P[q, 1], p], 1), np.stack([P[q, 0], p, P[q, 2]], 1)]; outA += [np.stack([B[q, 0], B[q, 1], b], 1), np.stack([B[q, 0], b, B[q, 2]], 1)]; outS += [g[q], g[q]]
    q = np.flatnonzero(~two)
    if len(q):
        p, b = mix(0, 1, q); w, e = mix(0, 2, q); outT += [np.stack([P[q, 0], p, w], 1), np.stack([p, P[q, 1], P[q, 2]], 1), np.stack([p, P[q, 2], w], 1)]; outA += [np.stack([B[q, 0], b, e], 1), np.stack([b, B[q, 1], B[q, 2]], 1), np.stack([b, B[q, 2], e], 1)]; outS += [g[q]] * 3
    return np.concatenate(outT), np.concatenate(outA), np.concatenate(outS)


def sampler(G, x0, res):
    """A grid (z, x) as a function of x and z."""
    n = G.shape[0]

    def f(x, z):
        u = np.clip((np.asarray(x, float) - x0) / res, 0, n - 1.001); v = np.clip((np.asarray(z, float) - x0) / res, 0, n - 1.001); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j
        return (G[j, i] * (1 - u) + G[j, i + 1] * u) * (1 - v) + (G[j + 1, i] * (1 - u) + G[j + 1, i + 1] * u) * v
    return f


def blur(G, k=(1, 4, 6, 4, 1), times=1):
    k = np.asarray(k, float) / sum(k); m = len(k) // 2
    for _ in range(times):
        for ax in (0, 1):
            G = np.apply_along_axis(lambda a: np.convolve(np.pad(a, m, mode="edge"), k, "valid"), ax, G)
    return G


class Roads(object):
    def __init__(self, W):
        self.p = [mf.catmull_rom([(x, 0, z) for x, z in rd], 8)[:, [0, 2]] for rd in W["ROADS"]]; self.p = [q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-6]] for q in self.p]; self.s = [np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))] for q in self.p]

    def near(self, x, z, only=None):
        """(distance, signed distance, way along, which road)."""
        x, z = np.asarray(x, float), np.asarray(z, float); sh = x.shape; P = np.stack([x.ravel(), z.ravel()], 1); best = np.full(len(P), 1e9); sg = np.zeros(len(P)); al = np.zeros(len(P)); wh = np.zeros(len(P), int)
        for n, (q, s) in enumerate(zip(self.p, self.s)):
            for k in range(len(q) - 1):
                a, d = q[k], q[k + 1] - q[k]; l = np.linalg.norm(d); u = d / l; v = P - a; t = v @ u; tc = np.clip(t, 0, l); e = v - tc[:, None] * u; D = np.linalg.norm(e, axis=1); ok = D < best - 1e-9 if only is None else (only == n) & (D < best - 1e-9); side = v[:, 0] * u[1] - v[:, 1] * u[0]
                best = np.where(ok, D, best); sg = np.where(ok, np.where(side >= 0, D, -D), sg); al = np.where(ok, s[k] + tc, al); wh = np.where(ok, n, wh)
        return best.reshape(sh), sg.reshape(sh), al.reshape(sh), wh.reshape(sh)


def field(V, least, hole):
    """Where V > 0, as a signed distance in meters (negative inside), without islands and holes of fewer grid points."""
    def spots(M):
        L = np.zeros(M.shape, int); n = 0; todo = set(zip(*np.nonzero(M)))
        while todo:
            n += 1; st = [todo.pop()]; L[st[0]] = n
            while st:
                j, i = st.pop()
                for q in ((j + 1, i), (j - 1, i), (j, i + 1), (j, i - 1)):
                    if q in todo:
                        todo.remove(q); L[q] = n; st.append(q)
        return L, np.bincount(L.ravel(), minlength=n + 1)
    V = V.copy()
    for sg, few in ((1, least), (-1, hole)):
        L, c = spots(V * sg > 0); bad = (L > 0) & (c[L] < few); V[bad] = -sg * np.maximum(np.abs(V[bad]), 0.25 * np.std(V))
    g = np.hypot(*np.gradient(V, 4.0)); return -V / np.maximum(blur(g), 1e-3 + 0.35 * np.percentile(g[np.abs(V) < np.percentile(np.abs(V), 30)], 60))


HALF = pg.ROAD[0] / 2
FINE = [float(v) for v in os.environ.get('COAT_FINE', '14,0.7,0.14,0.28,0.32').split(',')]


def terrain(W, coat, M, moss=MOSS):
    """One mesh, cut into pieces: nothing lies on anything, so nothing flickers."""
    import stonewood_coat as art
    s, T = W["s"], W["T"]; old = [i for i in s.items if i.visible and s.mats[i.mat].name == "meadow_grass" and i.mesh.nt > 9000]; assert len(old) == 1; s.items.remove(old[0])
    B = mf.Terrain(size=640.0, res=4.0, center=(20.0, 20.0)); n = T.h.shape[0]; H = np.pad(np.asarray(T.h, float), ((0, B.h.shape[0] - n), (0, B.h.shape[1] - n)), mode="edge"); i = np.arange(H.shape[0]); over = np.maximum(np.maximum(i[:, None], i[None]) - (n - 1), 0); H -= 7.0 * (over > 0) + 1.0 * over
    for line in (0, n - 1):                                                                    # the outer landscape starts on a 12 m polyline
        for ax in (0, 1):
            v = H[line, :n] if ax == 0 else H[:n, line]; v[:] = np.interp(np.arange(n), np.arange(0, n, 3), v[::3])
    B.h[:] = H; X, Z = B.X, B.Z; x0 = float(B.x[0]); far = np.maximum(np.abs(X), np.abs(Z)); road = Roads(W); trees = [(q_["pos"][0], q_["pos"][2], 9.0 * q_["scale"]) for q_ in W["aspen_spots"] if q_["scale"] > np.percentile([a_["scale"] for a_ in W["aspen_spots"]], 30)] + [(0, 0, 30)]
    # ---- the fields. Every one is a distance in meters (about), negative inside
    f_road = lambda x, z: np.maximum(road.near(x, z)[0] - HALF, 10.5 - W["river_dist"](x, z))  # noqa: E731
    f_wash = lambda x, z: W["river_dist"](x, z) - 13.0  # noqa: E731
    gx, gz = np.gradient(blur(H, times=5), 4.0)[::-1]; tilt = np.degrees(np.arctan(np.hypot(gx, gz))); t1 = np.degrees(np.arctan(np.hypot(*np.gradient(blur(H), 4.0)))); yard = np.full(X.shape, 99.0); loc = blur(t1, times=1)
    for p in list(s.ffa) + [s.warmup_pt] + [q_ for v_ in s.teams.values() for q_ in v_]:        # a start stands on the meadow, not on a slice of the hill
        d = np.hypot(X - p["position"][0], Z - p["position"][2]); yard = np.minimum(yard, d - 17.0 + np.clip(loc - 17.0, 0, 30) * 1.2)
    f_hill = sampler(np.maximum(field(blur(np.minimum(blur(tilt, times=2) - 15.5, blur(t1, times=3) - 12.0), times=3), 110, 60), -blur(yard)), x0, 4.0)
    dr = np.full(X.shape, 1e9)
    for x, z, r in trees:
        dr = np.minimum(dr, np.hypot(X - x - 0.25 * r, Z - z + 0.2 * r) - r * 0.95)
    dr = dr + 2.6 * nz.fbm2(X / 16, Z / 16, 2, seed=75)
    for p in list(s.ffa) + [s.warmup_pt] + [q_ for v_ in s.teams.values() for q_ in v_]:        # who starts beside the leaves does not start on their edge
        px, pz = p["position"][0], p["position"][2]
        if sampler(dr, x0, 4.0)(px, pz) > -1.0:
            dr = np.maximum(dr, 13.0 - np.hypot(X - px, Z - pz))
    f_leaf = sampler(dr, x0, 4.0)
    sh = art.shade_map(s, T)[..., 2]; sh = np.pad((1 - sh) / 0.14, ((0, H.shape[0] - n), (0, H.shape[1] - n)), mode="edge"); f_dark = sampler(field(blur(sh, times=2) - 0.42, 30, 30), x0, 4.0)
    lines = lambda x, z, h: h / 3.4 + 0.45 * nz.fbm2(np.asarray(x) / 46, np.asarray(z) / 46, 2, seed=71)  # noqa: E731
    hf = sampler(H, x0, 4.0)
    W['DBG'] = dict(road=f_road, wash=f_wash, hill=f_hill, leaf=f_leaf, dark=f_dark, tilt=sampler(tilt, x0, 4.0), t1=sampler(t1, x0, 4.0), yard=sampler(yard, x0, 4.0))
    # ---- a mesh that is fine where a line will run and coarse everywhere else
    near = smooth(250, 222, far); clip = lambda G, w: np.clip(G / FINE[0], -1, 1) * FINE[1]  # noqa: E731
    Fh = f_hill(X, Z); inside = smooth(3, -3, Fh); C = np.dstack([clip(f_road(X, Z), 6) * near, clip(f_wash(X, Z), 6) * near, clip(Fh, 6) * (.3 + .7 * near), clip(f_leaf(X, Z), 6) * near, clip(f_dark(X, Z), 5) * near * .7, lines(X, Z, H) * inside * (FINE[2] + FINE[3] * near)])
    if os.environ.get("COAT_ABL"):
        for nm, ch, tl in [("height .34", [], .34), ("height .6", [], .6)] + [(n_, [k_], .6) for k_, n_ in enumerate(("road", "wash", "hill", "leaf", "dark", "lines"))]:
            q = ck.adaptive(H, 4.0, 1.8 * (tl / 1.8) ** near, C[..., ch] if ch else None, 0.42); ff = far[q[..., 0], q[..., 1]].max(1); print("   abl %-10s %6d of them outside 235: %d" % (nm, len(q), (ff > 235).sum()))
    J = ck.adaptive(H, 4.0, 3.6 * (FINE[4] / 3.6) ** near, C, 0.42); P = np.stack([X, H, Z], -1); N = np.asarray(B.normals()); T_ = P[J[..., 0], J[..., 1]].astype(float); A = N[J[..., 0], J[..., 1]].astype(float); f = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); bad = f[:, 1] < 0; T_[bad], A[bad] = T_[bad][:, ::-1], A[bad][:, ::-1]
    keep = ~((T_[:, :, 0] >= 299.9).all(1) | (T_[:, :, 2] >= 299.9).all(1) | (T_[:, :, 0].max(1) > 304) | (T_[:, :, 2].max(1) > 304)); T_, A = T_[keep], A[keep]; n0 = len(T_); cnt = [n0]
    if os.environ.get("COAT_TOP"):
        from PIL import Image
        q = np.linspace(-298, 298, 600); QX, QZ = np.meshgrid(q, q[::-1]); im = np.zeros(QX.shape + (3,)) + rgb(MOSS); im[np.abs(f_leaf(QX, QZ)) < .5] = 0; im[f_leaf(QX, QZ) < 0] = rgb(CORAL); h_ = f_hill(QX, QZ); im[h_ < 0] = rgb(ROSE); im[np.abs(h_) < .7] = 0; im[f_wash(QX, QZ) < 0] = rgb(VIOLET); im[f_road(QX, QZ) < 0] = rgb(MARI); im[f_dark(QX, QZ) < 0] *= LOW * .8; Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(os.environ["COAT_TOP"])
    # ---- the cuts, the strongest line first; a weaker one stops where a stronger one rules
    mid = lambda f, T: f(T[..., 0].mean(1), T[..., 2].mean(1)); small = lambda T, r: np.maximum(np.abs(T[..., 0]), np.abs(T[..., 2])).min(1) < r  # noqa: E731
    w = 0.16; ruled = lambda T, *fs: np.all([f(T[..., 0], T[..., 2]).max(1) > e for f, e in fs], axis=0) if fs else np.ones(len(T), bool)  # noqa: E731
    for f, cs, over_, reach in ((f_road, (0.0,), (), 240), (f_wash, (-w, w), ((f_road, 0.0),), 240), (f_hill, (-w, w), ((f_road, 0.0), (f_wash, w)), 262), (f_leaf, (-w, w), ((f_road, 0.0), (f_wash, w), (f_hill, w)), 232), (f_dark, (0.0,), (), 212)):
        for c in cs:
            T_, A, _ = on_edge(T_, A, f, c, small(T_, reach if c <= 0 else min(reach, 236)) & ruled(T_, *over_), eps=0.30 if len(cs) == 1 else 0.05)
        cnt.append(len(T_))
    T_, A = cp.seal(T_, A); cnt.append(len(T_)); print("  ground: %s triangles (mesh, road, wash, hill, leaves, shade, sealed)" % cnt)
    # ---- what every piece is
    cx, cz = T_[..., 0].mean(1), T_[..., 2].mean(1); at = lambda f, c: (f(T_[..., 0], T_[..., 2]) - c).sum(1)  # noqa: E731  (a piece lies on the side of its corners: a curve can bulge past the middle of a long one)
    r_, dk = at(f_road, 0) < 0, at(f_dark, 0) < 0; (wl, wh), (hl, hh), (ll, lh) = [(at(f, -w) < 0, at(f, w) > 0) for f in (f_wash, f_hill, f_leaf)]; outer = ~small(T_, 236); dk &= small(T_, 212); r_ &= small(T_, 240); wash = ~r_ & wl; hill = ~r_ & wh & hl; leaf = ~r_ & wh & hh & ll
    ink = ~r_ & ~hill & ~wash & ~leaf & ~(wh & hh & lh) & ~outer; rest = ~(r_ | hill | wash | leaf | ink); y = T_[..., 1]; res = {}
    pick = lambda q, col: np.broadcast_to(np.where(dk[q][:, None], rgb(SHADE[col]) if col in SHADE else rgb(col) * LOW, rgb(col))[:, None], (int(q.sum()), 3, 3))  # noqa: E731
    for q, col in ((rest, MOSS), (leaf, CORAL), (wash, VIOLET)):
        if q.any():
            res.setdefault("quilt", []).append(cp.soup(T_[q], A[q], np.stack([T_[q][..., 0] / 12, T_[q][..., 2] / 12], -1), pick(q, col)))
    if ink.any():
        res["paint"] = [cp.soup(T_[ink], A[ink], np.zeros((int(ink.sum()), 3, 2)), np.broadcast_to(rgb(K), (int(ink.sum()), 3, 3)))]
    q = hill; V = lines(T_[q][..., 0], T_[q][..., 2], y[q]) / 4; fn = np.cross(T_[q][:, 1] - T_[q][:, 0], T_[q][:, 2] - T_[q][:, 0]); alongz = np.abs(fn[:, 0]) > np.abs(fn[:, 2]); U = np.where(alongz[:, None], T_[q][..., 2], T_[q][..., 0]) / pg.STRATA; res["strata"] = [cp.soup(T_[q], A[q], np.stack([U, V], -1), pick(q, "#ffffff"))]
    q = r_
    if q.any():
        wh = road.near(cx[q], cz[q])[3]; _, sg, al, _ = road.near(T_[q][..., 0], T_[q][..., 2], np.repeat(wh[:, None], 3, 1).ravel()); res["road"] = [cp.soup(T_[q], A[q], np.stack([np.clip(0.5 + sg / pg.ROAD[0], .004, .996), al / pg.ROAD[1]], -1), np.broadcast_to(np.where(dk[q][:, None], rgb("#a678e0"), 1.0)[:, None], (int(q.sum()), 3, 3)))]
    paint = res.pop("paint", [])
    for key, ms in res.items():
        s.add(mf.concat(ms), M[key], collide=None, shadows=False); print("    %-8s %6d" % (key, sum(m.nt for m in ms)))
    print("    %-8s %6d" % ("ink", sum(m.nt for m in paint))); coat.parts.setdefault("paint", []).extend(paint); return hf


# ================================================================================================= stones
def take(item):
    if item.collide and item.collider is None:
        item.collider = item.mesh.copy()
    m = item.mesh.copy(); item.visible = False; m.C[:] = 1.0; return m


def pickt(m, tris):
    k = np.zeros(m.nt, bool); k[tris] = True; return k


def sides(m):
    """The flat faces of a stone: [(normal, triangle numbers)], the big ones first."""
    N = m.face_normals(); c = m.P[m.I].mean(1); key = np.round(np.c_[N * 24, (N * c).sum(1) * 14]).astype(int); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1); Q = m.P[m.I]; ar = np.linalg.norm(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]), axis=1) / 2
    return sorted([(float(ar[inv == k].sum()), N[inv == k][0].astype(float), np.flatnonzero(inv == k)) for k in range(inv.max() + 1)], key=lambda q: -q[0])


TALLY = {}


class Stones(object):
    TOP = [CREAM, "#ffd0dc", "#cdbcff", "#bff0dc"]; SIDE = [CORAL, VIOLET, TEAL, ROSE, "#5b6cf0", MARI]

    def __init__(self, W, coat, sun):
        self.W, self.coat, self.sun = W, coat, sun; self.out = {k: [] for k in ("quilt", "faces", "boards", "strips", "strata", "paint")}; self.n = {}; self.last = -1

    def quad(self, key, V, uv, n, tint):
        V = np.asarray(V, float); I = np.array([(0, 1, 2), (0, 2, 3)]); f = np.cross(V[1] - V[0], V[2] - V[0]); I = I[:, ::-1] if f @ n < 0 else I; m = mf.Mesh(V, I, np.tile(n, (4, 1)), np.asarray(uv, float)); m.C[:, :3] = np.float32(tint); self.out[key].append(m); self.n[key] = self.n.get(key, 0) + 1

    def flat(self, m, tris, col):
        q = m.select(pickt(m, tris)); q.C[:, :3] = np.float32(col); q.UV[:] = 0; self.out["paint"].append(q)

    def tiled(self, m, tris, n, col):
        """A side with an odd outline: the patchwork, laid flat on it."""
        q = m.select(pickt(m, tris)); right = unit(np.cross(n, [0, 1.0, 0])) if abs(n[1]) < .95 else np.array([1.0, 0, 0]); up = unit(np.cross(right, n)); up = up if up[1] >= 0 else -up; q.UV = np.stack([q.P @ right / 7.0, q.P @ up / 7.0], 1).astype(np.float32); q.C[:, :3] = np.float32(col); self.out["quilt"].append(q); self.n["tiled"] = self.n.get("tiled", 0) + 1

    def stone(self, m, k, key=None):
        if m.nt > 12 and m.is_boxes and len(m.tags["obbs"]) == 1:                               # a rounded edge nobody can see from two steps away: the print has its own ink edge
            c, R, h = m.tags["obbs"][0]; R = np.asarray(R, float); M4 = np.eye(4); M4[:3, :3] = R; M4[:3, 3] = c; h = np.asarray(h, float); m = mf.box(2 * h[0], 2 * h[1], 2 * h[2], 0).move(0, -h[1], 0).transform(M4)
        r = np.random.default_rng(9100 + k); gy = self.W["ground_min"]; rows = sides(m); total = sum(a for a, _, _ in rows); hue = self.SIDE[int(r.integers(6))]; face0 = int(r.integers(8)); pal = self.TOP[int(r.integers(4))]; tops = [a for a, n, _ in rows if n[1] > .7]
        dim = lambda n: np.where(float(n @ self.sun) < 0.05, LOW * 1.06, 1.0)  # noqa: E731
        if len(rows) > 24 and rows[5][0] < 3:                                                  # round things: plinths, bowls, rings
            q = cp.paint_by(m, lambda N, c: np.where(N[:, 1:2] > .7, rgb(pal), np.where((N @ self.sun)[:, None] > .25, rgb(hue), rgb(hue) * LOW))); self.out["paint"].append(q); return
        for j, (a, n, tris) in enumerate(rows):
            if n[1] < -.7:
                Q = m.P[np.unique(m.I[tris])].astype(float); g = [float(self.W["GROUND_Y"](p[0], p[2])) for p in Q]
                if np.all(Q[:, 1] < np.array(g) + .12):                                        # it lies on the ground
                    continue
                if a > 5.0:
                    q = m.select(pickt(m, tris)); q.UV = np.stack([q.P[:, 0] / 9.0, q.P[:, 2] / 9.0], 1).astype(np.float32); q.C[:, :3] = np.float32(rgb("#5b46d0")); self.out["quilt"].append(q)
                else:
                    self.flat(m, tris, rgb("#3b2a8c"))
                continue
            if a > 6.0 and a < .012 * total and abs(n[1]) < .5:                               # the way into the great tree: flesh between the bark, in layers, no more black walls
                q = m.select(pickt(m, tris)); right = unit(np.cross(n, [0, 1.0, 0])); q.UV = np.stack([q.P @ right / 7.0, q.P[:, 1] / 6.4], 1).astype(np.float32); q.C[:, :3] = np.float32(dim(n)); self.out["strata"].append(q); self.n["way in"] = self.n.get("way in", 0) + 1; continue
            if a < .30 or a < .012 * total:
                self.flat(m, tris, rgb(K)); continue
            Q = m.P[np.unique(m.I[tris])].astype(float)
            if n[1] > .45:
                right = unit(np.cross(n, [0, 0, 1.0])); w2 = min(np.ptp(Q @ right), np.ptp(Q @ np.cross(right, n)))
                if a > 3.0 and w2 > 1.3:
                    q = m.select(pickt(m, tris)); q.UV = np.stack([q.P[:, 0] / 9.0, q.P[:, 2] / 9.0], 1).astype(np.float32); q.C[:, :3] = np.float32(rgb(pal)); self.out["quilt"].append(q)
                else:
                    self.flat(m, tris, rgb(pal))
                continue
            right = unit(np.cross(n, [0, 1.0, 0]))
            if len(Q) == 4:                                                                   # a leaning stone: its own edges are the frame
                E = [Q[b_] - Q[a_] for a_ in range(4) for b_ in range(a_ + 1, 4)]; E = sorted(E, key=np.linalg.norm)[:4]; e = max(E, key=lambda q: abs(unit(q) @ right)); e = unit(e); right = e if e @ right > 0 else -e
            up = np.cross(right, n); u, v = Q @ right, Q @ up; w, h = float(np.ptp(u)), float(np.ptp(v)); t = dim(n)
            if abs(n[1]) > .30 or a < .93 * w * h or len(Q) < 4:
                self.tiled(m, tris, n, rgb(hue) * t); continue
            o = n * float(Q[0] @ n); at = lambda a_, b_: o + right * a_ + up * b_; bot = at((u.min() + u.max()) / 2, v.min())  # noqa: E731
            ends = [at(u.min() + w * e, v.min()) + n * .05 for e in (.1, .5, .9)]; g = min(float(self.W["GROUND_Y"](p[0], p[2])) for p in ends); cut = float(np.clip(g - .06 - bot[1], 0, h)); h2 = h - cut
            if h2 < .10:
                self.flat(m, tris, rgb(K)); continue
            V = [at(u.min(), v.min() + cut), at(u.max(), v.min() + cut), at(u.max(), v.max()), at(u.min(), v.max())]; ratio = w / h2
            if min(w, h2) < .34:
                self.flat(m, tris, rgb(hue) * t)
            elif ratio > 2.9:                                                                  # a border
                e = int(r.integers(4)) if j == 0 or not hasattr(self, "row") else self.row; self.row = e; reps = max(1, round(w / (4 * h2))); a0 = float(r.integers(4)) / 4; lo, hi_ = e / 4 + .004, (e + 1) / 4 - .004; self.quad("strips", V, [(a0, lo), (a0 + reps, lo), (a0 + reps, hi_), (a0, hi_)], n, t)
            elif ratio >= 1.42:
                e = (k * 3 + j) % 4; e = (e + 1) % 4 if e == self.last else e; self.last = e; self.quad("boards", V, [(.002, e / 4 + .001), (.998, e / 4 + .001), (.998, (e + 1) / 4 - .001), (.002, (e + 1) / 4 - .001)], n, t)
            elif ratio >= .70:
                e = (face0 + j * 3) % 8; col, row = e // 4, e % 4; self.quad("faces", V, [(col / 2 + .001, row / 4 + .0005), (col / 2 + .499, row / 4 + .0005), (col / 2 + .499, row / 4 + .2495), (col / 2 + .001, row / 4 + .2495)], n, t)
            else:                                                                              # a totem: heads up to the top, the last one whole
                reps = max(2, round(h2 / w)); reps = reps - 1 if reps * w > h2 * 1.28 and reps > 2 else reps; col = (face0 // 4 + j) % 2; b = (face0 + reps) % 4 + 4; b = float(b); self.quad("faces", V, [(col / 2 + .001, b / 4 - reps / 4), (col / 2 + .499, b / 4 - reps / 4), (col / 2 + .499, b / 4 - .0005), (col / 2 + .001, b / 4 - .0005)], n, t)

    def count(self):
        print("  stones:", self.n, {k: sum(m.nt for m in v) for k, v in self.out.items()})


# ================================================================================================= the axe, cut out of paper
def axe_paint(art, coat):
    """The head was a photograph of paint. Now it is paint."""
    coat.parts.pop("axe", None); body = np.array(art.BODY, float); T = 1.9; mid = body.mean(0); at = art.at

    def poly(pts, n, col):
        P = np.asarray(pts, float); q, t = mf.prims.triangulate([tuple(p) for p in P]); V = at(q[:, 0], q[:, 1], n); I = np.asarray(t).reshape(-1, 3); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]) @ art.AN * np.sign(n); I = np.where((f < 0)[:, None], I[:, ::-1], I); m = mf.Mesh(V, I, np.tile(art.AN * np.sign(n), (len(V), 1)), np.zeros((len(V), 2))); m.C[:, :3] = np.float32(rgb(col)); coat.parts.setdefault("paint", []).append(m)
    S = np.linspace(0, 1, 11); a = np.stack([np.interp(S, np.linspace(0, 1, 4), [p[k] for p in art.EDGE_IN]) for k in (0, 1)], 1); c = np.stack([np.interp(S, np.linspace(0, 1, 6), [p[k] for p in art.EDGE_OUT]) for k in (0, 1)], 1)
    for sg in (1, -1):
        poly(art.BODY, sg * T, K); inner = mid + (body - mid) * .915; poly(inner, sg * (T + .05), LIME if sg > 0 else "#a8d81e"); r = np.random.default_rng(4)
        for base, col, k, dz in ((0, K, 1.0, .10), (0, "#ff5a3c", .80, .15), (0, "#ffd23c", .46, .20)):                       # flames lick up from the blade
            for j in range(6):
                u = -15.0 + 3.7 * j; H = (11.5, 8.0, 13.0, 9.0, 11.0, 6.5)[j] * k; wf = 4.3 * (.55 + .45 * k); t = np.linspace(0, 1, 6); lean = 1.6 + .4 * (j % 3); y0 = -8.4; u0 = u + (4.3 - wf) / 2
                left = [(u0 + lean * s_ ** 1.6, y0 + H * s_) for s_ in t]; right = [(u0 + wf * (1 - s_) ** .8 + lean * s_ ** 1.6, y0 + H * s_) for s_ in t[::-1][1:]]; poly(left + right, sg * (T + dz), col)
        H3 = np.array([1.55, 1.05, .06]); band = lambda t: a + (c - a) * t; zz = lambda t: np.interp(t, [0, .58, 1.0], H3)  # noqa: E731
        for t0, t1, col in ((0, .10, K), (.10, .54, "#8f7cf5"), (.54, .60, K), (.60, 1.0, CREAM)):
            p, q = band(t0), band(t1)
            V = np.concatenate([at(p[:, 0], p[:, 1], sg * zz(t0)), at(q[:, 0], q[:, 1], sg * zz(t1))]); n = len(p); I = np.array([x for i in range(n - 1) for x in ((i, i + 1, i + 1 + n), (i, i + 1 + n, i + n))]); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]) @ art.AN * sg; I = np.where((f < 0)[:, None], I[:, ::-1], I); m = mf.Mesh(V, I, np.tile(art.AN * sg, (len(V), 1)), np.zeros((len(V), 2))); m.C[:, :3] = np.float32(rgb(col)); coat.parts["paint"].append(m)


# ================================================================================================= everything else that was a photograph
def steps(m, sun, lit, mid, low, a=.45, b=-.05):
    """Three flat colors by how a facet looks at the moon."""
    return cp.paint_by(m, lambda N, c: np.where((N @ sun)[:, None] > a, rgb(lit), np.where((N @ sun)[:, None] > b, rgb(mid), rgb(low))))


def ramped(m, sun, tint, lo=-.35, hi=.25, low=None):
    """For wood and leaves with a page of their own: its color in the light, another one away from it."""
    k = smooth(lo, hi, m.N.astype(float) @ sun)[:, None]; m.C[:, :3] = np.float32((rgb(low) if low else rgb(tint) * LOW * .92) * (1 - k) + rgb(tint) * k); return m


def old(W, coat, M, limit=None):
    """All that the old builder drew: stones get faces, wood its print, leaves scallops, metal two flat colors."""
    s = W["s"]; sun = unit(np.asarray(s.env.sun_dir(), float)); st = Stones(W, coat, sun); paint = coat.parts.setdefault("paint", []); n_old = coat.solid0[1]
    for k, it in enumerate(list(s.items)):
        if not it.visible:
            continue
        name = s.mats[it.mat].name; TALLY[name + "."] = TALLY.get(name + ".", 0) + it.mesh.nt
        if name in STONE:
            st.stone(take(it), k)
        elif name == "petrified_stone_bark":
            m = take(it); big = m.P.max(0) - m.P.min(0); tint = ("#ffffff", "#ffd8e4", "#ffffff", "#e6d0ff")[k % 4]; s.add(ramped(m, sun, tint), M["bark"], collide=None, shadows=True, hung=True)
        elif name == "petrified_stone_rings":
            m = take(it); m.C[:, :3] = 1.0; s.add(m, M["rings"], collide=None, shadows=True, hung=True)
        elif name == "autumn_maple_leaves":
            m = take(it)
            if np.ptp(m.P[:, 1]) < 18 and m.nt < 1700 and m.P[:, 1].min() < 0:                   # the litter on the ground: the patchwork has enough going on
                continue
            q = np.round(m.P[:, [0, 2]] / 30).astype(int); pal = np.array([rgb(c) for c in ("#ff7a3a", "#ffae2e", "#ff5a4a", "#ffc93a")]); t = smooth(-.55, .15, m.N.astype(float) @ sun)[:, None]; hue = pal[(q[:, 0] * 7 + q[:, 1] * 3) % 4]; m.C[:, :3] = np.float32(hue * t + hue * np.array([.86, .42, .78]) * (1 - t)); s.add(m, M["leaves"], collide=None, shadows=True, hung=True)
        elif name == "aspen_wood_bark":
            paint.append(steps(take(it), sun, CREAM, "#e8cfe6", "#8f78d8", .30, -.20))
        elif name == "boulder_stone" and 6.5 < np.ptp(it.mesh.P, axis=0).max() < 60:                 # the ledges: the same strata as the hills, on their edge
            m = take(it); N = m.face_normals(); up = N[:, 1] > .72; dn = N[:, 1] < -.6; e = m.select(~up & ~dn)
            if up.any():
                q = m.select(up); q.UV = np.stack([q.P[:, 0] / 9.0, q.P[:, 2] / 9.0], 1).astype(np.float32); q.C[:, :3] = np.float32(rgb("#d8c8ff")); st.out["quilt"].append(q)
            if dn.any():
                q = m.select(dn); q.UV = np.stack([q.P[:, 0] / 9.0, q.P[:, 2] / 9.0], 1).astype(np.float32); q.C[:, :3] = np.float32(rgb("#5b46d0")); st.out["quilt"].append(q)
            if e.nt:
                e = cp.paint_by(e, lambda n_, c: np.where((n_ @ sun)[:, None] < .05, LOW, 1.0) + 0 * n_); a = np.abs(e.N[:, 0]) > np.abs(e.N[:, 2]); e.UV = np.stack([np.where(a, e.P[:, 2], e.P[:, 0]) / 7.0, (e.P[:, 1] - e.P[:, 1].min() + .3 * (k % 5)) / 6.4], 1).astype(np.float32); s.add(e, M["strata"], collide=None, shadows=True, hung=True)
        elif name == "boulder_stone":
            paint.append(steps(take(it), sun, "#a892ff", "#7d66e8", "#4b38ac", .50, .08))
        elif name == "hammered_amber":
            paint.append(steps(take(it), sun, "#ffd23c", "#ffb02e", "#d9702c", .5, -.1))
        elif name == "verdigris_metal":
            paint.append(steps(take(it), sun, "#6ff0d0", "#2fc4b4", "#1f7fa8", .5, -.1))
        elif name == "distant_stone":
            m = take(it); P = m.P[m.I].mean(1); f = m.face_normals() @ sun; q = cp.paint_by(m, lambda N, c: np.where((N @ sun)[:, None] > .18, rgb("#7a4fd0") * (1 - .30 * smooth(20, 190, c[:, 1:2])), rgb("#4a2f9c") * (1 - .30 * smooth(20, 190, c[:, 1:2])))); paint.append(q)
        elif name == "river_water":
            m = take(it); m.UV = np.stack([m.P[:, 0] / 8, m.P[:, 2] / 8], 1).astype(np.float32); m.C[:, :3] = np.float32(rgb("#ffffff")); s.add(m, M["brook"], collide=None, shadows=False)
    st.count(); TALLY.update({s.mats[i.mat].name: TALLY.get(s.mats[i.mat].name, 0) + i.mesh.nt for i in s.items if i.visible}); print("  flat parts: %d triangles from the old builder" % sum(m.nt for m in paint))
    for key, ms in st.out.items():
        if ms and key != "paint":
            s.add(mf.concat(ms), M[key], collide=None, shadows=True, hung=True)
    paint.extend(st.out["paint"])


SLIM = dict(petrified_stone_bark=.30, hammered_amber=.30, verdigris_metal=.28, petrified_stone_rings=.30, aspen_wood_bark=.48, boulder_stone=.45, distant_stone=9.0, autumn_maple_leaves=.24, river_water=.07)


def slim(s):
    """Fewer triangles where the eye does not miss them; the colliders stay as they are. The old colors go first: a color seam stops a collapse."""
    for i in s.items:
        if i.visible and s.mats[i.mat].name in SLIM and s.mats[i.mat].name != "coat_paint_metal":
            if i.collide and i.collider is None:
                i.collider = i.mesh.copy()
            i.mesh = i.mesh.copy(); i.mesh.C[:, :3] = 1.0
    from coatkit_b import slim as go
    go(s, tuple(SLIM), tol=SLIM)


def thin(m, keep=2, of=4):
    """Two plants of every four."""
    c = m.P[m.I].mean(1); K = np.round(m.P / 1e-3).astype(np.int64); _, inv = np.unique(K, axis=0, return_inverse=True); I = inv.reshape(-1)[m.I]; g = np.arange(I.max() + 1)
    while True:
        lo = g[I].min(1); h = g.copy(); np.minimum.at(h, I.ravel(), np.repeat(lo, 3)); h = h[h]
        if (h == g).all():
            break
        g = h
    lab = g[I[:, 0]]; _, lab = np.unique(lab, return_inverse=True); C = np.array([c[lab == k].mean(0) for k in range(lab.max() + 1)]); cell = np.round(C[:, [0, 2]] / 1.6).astype(int); return m.select((((cell[:, 0] * 31 + cell[:, 1] * 17) % of) < keep)[lab])


def leftovers(W, coat):
    """What is left of the old grass and needles, and the lantern panes."""
    s = W["s"]; sun = unit(np.asarray(s.env.sun_dir(), float))
    for it in [i for i in s.items if i.visible]:
        name = s.mats[it.mat].name
        if name in ("meadow_grass", "pine_needles"):
            skirt = it.mesh.P[:, 1].min() < -20; m = take(it); m = m if skirt or np.abs(m.P).max() < 300 and name == "pine_needles" else thin(m, 5, 16) if name != "pine_needles" else thin(m, 3, 9); m.UV[:] = 0; m.C[:, :3] = np.float32(rgb("#4a2f9c") if skirt else rgb("#1f7f8c") if name == "pine_needles" else rgb("#2fb48c")); s.add(m, coat.mat["cloth"], collide=None, shadows=False, hung=True)
        elif name == "amber_lantern":
            m = take(it); m.C[:, :3] = 1.0; coat.glow(m, "#ffd383")
    for l in s.env.data.get("lights", ()):
        l["intensity"] = l["intensity"] * .10


def still(coat):
    """What comes after the toadstools casts no shadow in the engine: the ink of the ground, the old metal, the far hills (the old map cast none of it either)."""
    for k in ("paint", "cloth"):
        if coat.parts.get(k):
            for m in coat.parts[k]:
                if m.UV is None or np.ptp(m.UV, axis=0).max() < 1e-6:
                    m.UV = np.full((len(m.P), 2), 1.5, np.float32)
            coat.s.add(mf.concat(coat.parts.pop(k)), coat.mat[k], collide=None, shadows=False, hung=True)
    for it in coat.s.items:
        if it.visible and it.shadows and coat.s.mats[it.mat].name in ("coat_strata_stone", "coat_rings_wood", "coat_cloth_fabric"):
            it.shadows = False


def chips(art, coat, M):
    """The chips of the axe wore a cell of the old atlas: the rings now have their own page."""
    ms = coat.parts.pop("mural", [])
    for m in ms:
        u, v = m.UV[:, 0] * 2, m.UV[:, 1] * 4; v = v - np.floor(v.mean()); m.UV = np.stack([.5 + (u - u.mean()) * 1.5, .5 + (v - v.mean()) * .75], 1).astype(np.float32)
    if ms:
        coat.s.add(mf.concat(ms), M["rings"], collide=None, shadows=True, hung=True)


def plain(s):
    """Materials that nobody sees any more lose their pictures; the names stay (the game picks footsteps and bullet marks by name)."""
    seen = {it.mat for it in s.items if it.visible}
    for k, m in enumerate(s.mats):
        if k not in seen:
            s.mats[k] = mf.Material(name=m.name, tint=(.5, .5, .5, 1), roughness=.9, metallic=0.0)
