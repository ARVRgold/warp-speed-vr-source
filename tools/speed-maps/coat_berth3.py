"""LAST BERTH's third coat (Dec 23): repaint, add nothing. The beach is cut into dry sand, wet sand and tar with ink between them; every plate,
wall and crate gets a printed face; the photographs of rust, paint and concrete are gone. Colliders, boxes and markers stay as the old builder
made them: old parts are hidden and drawn again."""
import inspect
import math

import numpy as np

import coat_berth3_pages as pg
import coat_print as cp
import coatkit as ck
from coat_berth3_pages import BONE, CORAL, CREAM, GOLD, INDIGO, K, RED, TEAL
from coat_stone3 import blur, field, on_edge, pickt, sides, take
from coatkit import mf, rgb, unit
from mapforge import noise as nz

smooth = ck.smooth
DRY, WET, SLAB, WALL = "#ffb877", "#5a4bd2", "#cdbcff", "#a78cf0"
LOW = np.array([.70, .50, .86])                                                                 # what the side away from the sun does to a color
BASE = np.array([0xd4, 0xd0, 0xc8]) / 255.0                                                     # the old gray paint under every vertex color
SNAP = [("#21a3a0", TEAL), ("#17808a", "#157f92"), ("#e2432f", RED), ("#b0243c", "#c2204c"), ("#f3e4c4", BONE), ("#ffc038", GOLD), ("#ff7a2a", "#ff8432"), ("#84d8c8", "#7fe3cd"), ("#2d2640", "#35214e"), ("#4d62a6", "#5a50d6"), ("#e58a55", "#f58a45"),
        ("#a8573a", "#d8502e"), ("#7c6a5a", "#b5607a"), ("#5573a0", "#4f5fc4"), ("#94543e", "#c4553a"), ("#3a6a8a", "#3a62c0"), ("#a9a69f", BONE)]
SCRAP = ["#ff8a3a", "#e2543a", "#b43a5e", "#ffb044"]


def light(s):
    """The sky burns, but the paper is lit: near-white from everywhere, so a color prints as it was mixed."""
    s.env.ambient(sky="#e6d2ea", equator="#d6bede", ground="#b08cb4", intensity=1.0); sun = s.env.data["sun"]; s.env.sun(azimuth=sun["azimuth"], elevation=sun["elevation"], color="#ffd9b0", intensity=0.40, shadows=True, shadowStrength=0.62)
    s.env.fog(density=.0009, color="#8a2348")


def tame(s):
    for l in s.env.data.get("lights", ()):
        l["intensity"] = l["intensity"] * .10


SMALL = dict(fence=(1536, 384), faces=(768, 768), sea=(256, 256))                              # what is only seen from afar, or in small, needs no more


def pages():
    src = open(pg.__file__).read(); head = src.split("# ====")[0]; M = {}; sub = dict(p_strips=[pg._strip] + pg.STRIPS, p_faces=[pg._head] + pg.HEADS, p_road=[pg.clipped])
    kind = dict(sand="coat_print_sand", road="coat_print_soil", plates="coat_plates_metal", corr="coat_corr_metal", conc="coat_blocks_concrete", wood="coat_planks_wood", sea="coat_sea_water", fence="coat_fence_metal", strips="coat_strips_metal", faces="coat_faces_metal", pools="coat_pools_water")
    for k, (fn, size) in pg.PAGES.items():
        go, size = (pg.small(fn, SMALL[k]), SMALL[k]) if k in SMALL else (fn, size); M[k] = cp.page("berth3_" + k, go, size, tile=1.0, code=head + inspect.getsource(fn) + "".join(inspect.getsource(f) for f in sub.get(fn.__name__, [])), mat=kind[k])
    return M


# ================================================================================================= the ground
def grid(G, x0, z0, res):
    """A grid (z, x) as a function of x and z."""
    nz_, nx_ = G.shape

    def f(x, z):
        u = np.clip((np.asarray(x, float) - x0) / res, 0, nx_ - 1.001); v = np.clip((np.asarray(z, float) - z0) / res, 0, nz_ - 1.001); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j
        return (G[j, i] * (1 - u) + G[j, i + 1] * u) * (1 - v) + (G[j + 1, i] * (1 - u) + G[j + 1, i + 1] * u) * v
    return f


class Ways(object):
    """The haul roads: soft bends through the old corner points."""
    def __init__(self, roads):
        self.p, self.s = [], []
        for rd in roads:
            q = mf.catmull_rom([(x, 0, z) for x, z in rd], 6)[:, [0, 2]] if len(rd) > 2 else np.array(rd, float); q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-6]]; self.p.append(q); self.s.append(np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])

    def near(self, x, z, only=None):
        """(distance, signed distance, way along, which road)."""
        x, z = np.asarray(x, float), np.asarray(z, float); sh = x.shape; P = np.stack([x.ravel(), z.ravel()], 1); best = np.full(len(P), 1e9); sg, al, wh = np.zeros(len(P)), np.zeros(len(P)), np.zeros(len(P), int)
        for n, (q, s) in enumerate(zip(self.p, self.s)):
            for k in range(len(q) - 1):
                a, d = q[k], q[k + 1] - q[k]; l = np.linalg.norm(d); u = d / l; v = P - a; t = v @ u; tc = np.clip(t, 0, l); e = v - tc[:, None] * u; D = np.linalg.norm(e, axis=1); ok = D < best - 1e-9 if only is None else (only == n) & (D < best - 1e-9); side = v[:, 0] * u[1] - v[:, 1] * u[0]
                best = np.where(ok, D, best); sg = np.where(ok, np.where(side >= 0, D, -D), sg); al = np.where(ok, s[k] + tc, al); wh = np.where(ok, n, wh)
        return best.reshape(sh), sg.reshape(sh), al.reshape(sh), wh.reshape(sh)


def polydist(path, X, Z):
    best = np.full(X.shape, 1e9)
    for a, b in zip(path[:-1], path[1:]):
        a, b = np.array(a, float), np.array(b, float); d = b - a; l2 = d @ d; t = np.clip(((X - a[0]) * d[0] + (Z - a[1]) * d[1]) / l2, 0, 1); best = np.minimum(best, np.hypot(X - a[0] - t * d[0], Z - a[1] - t * d[1]))
    return best


def terrain(W, M, paint_out):
    """One mesh, cut into pieces: nothing lies on anything, so nothing flickers."""
    s, t = W["s"], W["t"]; gone = ("sand_soil_tidal", "gravel_soil_haul", "sea_water", "far_stone_hills")
    for it in [i for i in s.items if i.visible and s.mats[i.mat].name in gone]:
        name = s.mats[it.mat].name; far = np.abs(it.mesh.P[:, [0, 2]]).max() > 700; m = it.mesh
        if name == "sea_water":
            s.add(cp.soup(m.P[m.I].astype(float), np.tile([0, 1.0, 0], (m.nt, 3, 1)), m.P[m.I][..., [0, 2]].astype(float) / 10, np.ones((m.nt, 3, 3))), M["sea"], collide=None, shadows=False)
        elif name == "far_stone_hills":
            m = m.copy(); up = m.P[:, 1].max(); q = cp.paint_by(m, lambda N, c: np.where((c[:, 2:3] < 900) & (np.abs(N[:, 1:2]) > .6), rgb("#7a2f6e"), np.where((np.hypot(c[:, 0], c[:, 2]) > 1300)[:, None], rgb("#5c1f58"), rgb("#7a2a5e")))); paint_out.append(q)
        elif far:                                                                               # the beach that nobody walks
            s.add(cp.soup(m.P[m.I].astype(float), np.tile([0, 1.0, 0], (m.nt, 3, 1)), m.P[m.I][..., [0, 2]].astype(float) / 12, np.tile(rgb(DRY), (m.nt, 3, 1))), M["sand"], collide=None, shadows=False)
        if it.collide:
            it.visible = False
        else:
            s.items.remove(it)
    B = ck.pad_grid(t); H = np.asarray(B.h, float); X, Z = B.X, B.Z; x0, z0, res = float(B.x[0]), float(B.z[0]), t.res; way = Ways(W["ROADS"]); BX, BZ0, BZ1 = W["BX"], W["BZ0"], W["BZ1"]; reach = np.maximum(np.abs(X) - BX, np.maximum(BZ0 - Z, Z - BZ1)); near = smooth(24, 0, reach)
    f_road = lambda x, z: np.maximum(way.near(x, z)[0] - pg.ROAD[0] / 2, np.asarray(z, float) - 196.0)  # noqa: E731
    d = 34.0 * (.10 - nz.fbm2(X / 58, Z / 58, 3, seed=33))                                       # wet places: the shore, the creeks, the lagoons and what the tide forgot
    d = np.minimum(d, Z + 176 + 13 * nz.fbm2(X / 40, Z / 40, 2, seed=5))
    for path, w in W["CREEKS"]:
        d = np.minimum(d, polydist(path, X, Z) - w - 3.0 + 3.0 * nz.fbm2(X / 14, Z / 14, 2, seed=8))
    for x, z, r in W["LAGOONS"]:
        d = np.minimum(d, np.hypot(X - x, Z - z) - r - 3.5 + 2.0 * nz.fbm2(X / 9, Z / 9, 2, seed=9))
    for cx, cz, hw, hl in W["HULL_RECTS"]:                                                       # under the ships it never dries
        d = np.minimum(d, np.maximum(np.abs(X - cx) - hw, np.abs(Z - cz) - hl) - 3.0 + 3.0 * nz.fbm2(X / 12, Z / 12, 2, seed=10))
    f_wet = grid(field(-blur(d, times=1), 40, 40), x0, z0, res); clip = lambda G, w: np.clip(G / w, -1, 1) * .7  # noqa: E731
    C = np.dstack([clip(f_road(X, Z), 14) * near, clip(f_wet(X, Z), 14) * near]); J = ck.adaptive(H, res, 1.0 * (.060 / 1.0) ** near, C, 0.42); P = np.stack([X, H, Z], -1); N = np.asarray(B.normals()) if hasattr(B, "normals") else None
    T, A = P[J[..., 0], J[..., 1]].astype(float), N[J[..., 0], J[..., 1]].astype(float); f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); bad = f[:, 1] < 0; T[bad], A[bad] = T[bad][:, ::-1], A[bad][:, ::-1]; keep = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])).max(1) > 1e-6; T, A = T[keep], A[keep]; cnt = [len(T)]
    inside = lambda T: (np.maximum(np.abs(T[..., 0]) - BX, np.maximum(BZ0 - T[..., 2], T[..., 2] - BZ1)).min(1) < 14.0); w = .17; at = lambda T, f, c: (f(T[..., 0], T[..., 2]) - c).sum(1)  # noqa: E731
    T, A, _ = on_edge(T, A, f_road, 0.0, inside(T), eps=.25); cnt.append(len(T))
    for c in (-w, w):
        T, A, _ = on_edge(T, A, f_wet, c, inside(T) & (f_road(T[..., 0], T[..., 2]).max(1) > 0), eps=.05)
    cnt.append(len(T)); T, A = cp.seal(T, A); cnt.append(len(T)); print("  ground: %s triangles (mesh, road, wet, sealed)" % cnt)
    road = (at(T, f_road, 0) < 0) & inside(T); wet = ~road & (at(T, f_wet, -w) < 0); dry = ~road & (at(T, f_wet, w) > 0); inkz = ~road & ~wet & ~dry; far = ~inside(T); dry |= inkz & far; inkz &= ~far
    for q, col in ((dry, DRY), (wet, WET)):
        s.add(cp.soup(T[q], A[q], T[q][..., [0, 2]] / 12, np.broadcast_to(rgb(col), (int(q.sum()), 3, 3))), M["sand"], collide=None, shadows=False)
    if inkz.any():
        paint_out.append(cp.soup(T[inkz], A[inkz], np.zeros((int(inkz.sum()), 3, 2)), np.broadcast_to(rgb(K), (int(inkz.sum()), 3, 3))))
    c = T[road].mean(1); wh = way.near(c[:, 0], c[:, 2])[3]; _, sg, al, _ = way.near(T[road][..., 0], T[road][..., 2], np.repeat(wh[:, None], 3, 1).ravel()); s.add(cp.soup(T[road], A[road], np.stack([np.clip(.5 + sg / pg.ROAD[0], .004, .996), al / pg.ROAD[1]], -1), np.ones((int(road.sum()), 3, 3))), M["road"], collide=None, shadows=False)
    print("    dry %d, wet %d, road %d, ink %d" % (dry.sum(), wet.sum(), road.sum(), inkz.sum()))


def debevel(s):
    """A rounded edge nobody can see from two steps away: the print has its own ink edge."""
    n = 0
    for it in s.items:
        m = it.mesh
        if not it.visible or m is None or m.nt <= 12 or not m.is_boxes or len(m.tags["obbs"]) != 1 or s.mats[it.mat].name.startswith("coat_"):
            continue
        if it.collide and it.collider is None:
            it.collider = m.copy()
        c, R, h = m.tags["obbs"][0]; R, h = np.asarray(R, float), np.asarray(h, float); M4 = np.eye(4); M4[:3, :3] = R; M4[:3, 3] = c; q = mf.box(2 * h[0], 2 * h[1], 2 * h[2], 0).move(0, -h[1], 0).transform(M4); q.C[:, :3] = m.C[:, :3].mean(0); n += m.nt - q.nt; it.mesh = q
    print("  round edges left out: %d triangles" % n)


# ================================================================================================= faces for everything
class Skins(object):
    def __init__(self, W, M):
        self.W, self.s, self.M = W, W["s"], M; self.sun = unit(np.asarray(self.s.env.sun_dir(), float)); self.out = {}; self.n = {}; a = [np.abs(rgb(p)) for p, _ in SNAP]; self.key = np.array([q / q.max() for q in a]); self.val = np.array([q.max() for q in a]); self.col = np.array([rgb(q) for _, q in SNAP]); self.k = 0; self.done = []

    def snap(self, C):
        """The old color, with its dirt and its shading, to the print color it was meant to be."""
        C = np.asarray(C, float).reshape(-1, 3) * BASE; v = C.max(1, keepdims=True); d = np.abs(C / np.maximum(v, 1e-3) - self.key[:, None]).sum(-1) + .22 * np.abs(v[:, 0] - self.val[:, None]); return self.col[d.argmin(0)]

    def dim(self, N):
        return np.where((N @ self.sun)[..., None] < .02, LOW, 1.0)

    def put(self, key, m):
        self.out.setdefault(key, []).append(m); self.n[key] = self.n.get(key, 0) + 1

    def quad(self, key, V, uv, n, tint):
        V = np.asarray(V, float); I = np.array([(0, 1, 2), (0, 2, 3)]); f = np.cross(V[1] - V[0], V[2] - V[0]); I = I[:, ::-1] if f @ n < 0 else I; m = mf.Mesh(V, I, np.tile(n, (4, 1)), np.asarray(uv, float)); m.C[:, :3] = np.float32(tint); self.put(key, m)

    def flat(self, m, col):
        """col: one color, or one for every triangle."""
        N = m.face_normals().astype(float); T = m.P[m.I].astype(float); c = np.broadcast_to(np.asarray(col, float).reshape(-1, 3), (m.nt, 3)) * self.dim(N); self.put("paint", raw(T, m.N[m.I], np.zeros((m.nt, 3, 2)), np.repeat(c[:, None], 3, 1)))

    def sheet(self, m, key, col, size):
        """A repeating page laid on along the axes of the map."""
        N = m.face_normals().astype(float); T = m.P[m.I].astype(float); a = np.abs(N); top = a[:, 1] > .72; ex = (a[:, 0] > a[:, 2]) & ~top; u = np.where(ex[:, None], T[..., 2] * np.sign(-N[:, :1] + 1e-9) * -1, T[..., 0]); v = np.where(top[:, None], T[..., 2], T[..., 1])
        H = N[~top][:, [0, 2]]; H = H / np.maximum(np.linalg.norm(H, axis=1, keepdims=True), 1e-6)
        if len(H) and len(np.unique(np.round(H * 12), axis=0)) <= 10:                           # flat walls, whichever way they face: measured along the wall
            R = np.stack([-H[:, 1], H[:, 0]], 1); R[(R[:, 0] < -.01) | ((np.abs(R[:, 0]) <= .01) & (R[:, 1] < 0))] *= -1; u = u.copy(); u[~top] = (T[~top][..., [0, 2]] * R[:, None]).sum(-1); u[~top] *= np.where(R[:, 0] * -N[~top][:, 2] + R[:, 1] * N[~top][:, 0] >= 0, 1, -1)[:, None]
        c = np.broadcast_to(np.asarray(col, float).reshape(-1, 3), (m.nt, 3)) * self.dim(N); self.put(key, raw(T, m.N[m.I], np.stack([u, v], -1) / size, np.repeat(c[:, None], 3, 1)))

    def box(self, m, name, col, k):
        """Every side of a block by its shape: a border, a head, or plates."""
        low = {"plates": pg_size("plates"), "corr": pg_size("corr"), "conc": pg_size("conc"), "wood": pg_size("wood")}; pal = col[0] if len(col) else rgb(BONE); page = {"hull_metal_paint": "plates", "ship_shell_metal": "plates", "rust_metal_scrap": "plates", "shed_metal_corrugated": "corr", "apron_concrete": "conc", "plank_wood": "wood"}[name]; r = np.random.default_rng(700 + k); e0 = int(r.integers(4)); f0 = int(r.integers(4))
        for j, (a, n, tris) in enumerate(sides(m)):
            q = m.select(pickt(m, tris)); Q = m.P[np.unique(m.I[tris])].astype(float); d = np.where(float(n @ self.sun) < .02, LOW, 1.0)
            if a < .30:
                self.put("paint", raw(q.P[q.I].astype(float), q.N[q.I], np.zeros((q.nt, 3, 2)), np.broadcast_to(pal * d, (q.nt, 3, 3)))); continue
            right = unit(np.cross(n, [0, 1.0, 0])) if abs(n[1]) < .9 else np.array([1.0, 0, 0])
            if len(Q) == 4:                                                                     # its own edges are the frame
                E = sorted([Q[b] - Q[a_] for a_ in range(4) for b in range(a_ + 1, 4)], key=np.linalg.norm)[:4]; e = unit(max(E, key=lambda q_: abs(unit(q_) @ right))); right = e if e @ right > 0 else -e
            up = np.cross(right, n); up = -up if up[1] < -1e-6 else up; u, v = Q @ right, Q @ up; w, h = float(np.ptp(u)), float(np.ptp(v)); whole = len(Q) == 4 and a > .93 * w * h; ratio = w / max(h, 1e-6)
            if min(w, h) < .62:
                self.put("paint", raw(q.P[q.I].astype(float), q.N[q.I], np.zeros((q.nt, 3, 2)), np.broadcast_to(pal * d, (q.nt, 3, 3)))); continue
            o = n * float(Q[0] @ n); at = lambda a_, b_: o + right * a_ + up * b_; V = [at(u.min(), v.min()), at(u.max(), v.min()), at(u.max(), v.max()), at(u.min(), v.max())]  # noqa: E731
            if whole and abs(n[1]) < .5 and page != "wood":
                if h > 2.4 and w > 24 and page == "corr":                                       # the long walls
                    lo = max(v.min(), .2) if h < 9 else v.min(); reps = max(1, round(w / (4 * (v.max() - lo)))); y0 = (v.min() - lo) / (v.max() - lo); self.quad("fence", V, [(0, y0), (reps, y0), (reps, 1), (0, 1)], n, d); continue
                if h < 5.7 and ratio > 2.9 and (page != "conc" or h > 2) and (page != "plates" or h < 3.4):
                    e = 0 if page == "conc" and w > 900 else 1 if page == "conc" else (e0 + (j > 1)) % 4; reps = max(1, round(w / (4 * h))); a0 = float(r.integers(4)) / 4; lo, hi = e / 4 + .004, (e + 1) / 4 - .004; self.quad("strips", V, [(a0, lo), (a0 + reps, lo), (a0 + reps, hi), (a0, hi)], n, d); continue
                if .62 < ratio < 1.6 and 1.1 < h < 5.2 and page != "conc":
                    e = (f0 + j) % 4; c_, r_ = e % 2, 1 - e // 2; self.quad("faces", V, [(c_ / 2 + .002, r_ / 2 + .002), (c_ / 2 + .498, r_ / 2 + .002), (c_ / 2 + .498, r_ / 2 + .498), (c_ / 2 + .002, r_ / 2 + .498)], n, d); continue
            tint = {"plates": pal, "corr": pal, "conc": rgb(SLAB if n[1] > .5 else WALL), "wood": np.ones(3)}[page]; S = low[page]; T = q.P[q.I].astype(float); self.put(page, raw(T, q.N[q.I], np.stack([T @ right, T @ up], -1) / S, np.broadcast_to(tint * d, (q.nt, 3, 3))))

    def throat(self, m, g, r, L, k, c):
        """A pipe you can walk through: plates outside, a gullet inside, ribs with ink between them, teeth at both mouths, a tongue to walk on."""
        O, R = g.M[:3, 3], g.M[:3, :3]; ri = r - .28; hy = r - .5; q = (m.P - O) @ R; rad = np.hypot(q[:, 0], q[:, 1] - hy); th = np.degrees(np.arctan2(q[:, 0], hy - q[:, 1])); a = np.unique(np.round(th[rad < r - .14] % 360, 2)); a = a[a < 359.9]; n = len(a); assert n == 16, n                  # 0 = the bottom
        rib, rib2, tongue, skin = (("#ff5a48", "#c8263f", "#ff8fb0", "#ff8a4a"), ("#ff9a2e", "#dd5a1e", "#ff5f8a", "#ffb044"), ("#b04ae0", "#7a2fb8", "#ff6fa8", "#e0508c"), ("#22b8ac", "#14808c", "#ff7a8c", "#7fe3cd"))[k % 4]
        at = lambda t, z, d: O + R @ np.array([d * math.sin(math.radians(t)), hy - d * math.cos(math.radians(t)), z]); N = m.face_normals() @ R; ends = np.abs(N[:, 2]) > .9; q = m.select(ends); self.put("paint", raw(q.P[q.I].astype(float), q.N[q.I], np.zeros((q.nt, 3, 2)), np.broadcast_to(rgb(K), (q.nt, 3, 3)))); h = L / 2
        rows = [(0, 0, BONE), (.30 * r, .17 * r, K), (.30 * r + .16, .17 * r, rib)]; d0 = rows[-1][0]; nr = max(2, round((h - d0) / 1.35)); s = (h - d0) / nr
        for j in range(1, nr):                                                               # distance from the mouth, how far the zigzag swings, color from there on
            rows += [(d0 + j * s, .34, K), (d0 + j * s + .13, .34, (rib2, rib)[j % 2 == 0])]
        rows.append((h, 0, None)); print("  throat %d: radius %.1f, %d ribs" % (k, ri, 2 * nr))
        for i in range(n):
            t0, t1 = a[i], a[(i + 1) % n] + (360 if i == n - 1 else 0); mid = (t0 + t1) / 2; nin = R @ np.array([-math.sin(math.radians(mid)), math.cos(math.radians(mid)), 0]); low = min(mid % 360, 360 - mid % 360) < 32; d = self.dim(nin[None])[0]
            sg = 1 if mid % 360 <= 180.01 else -1; f0, f1 = (t0, t1) if sg > 0 else (360 - t0, 360 - t1); f0, f1 = [math.radians(v) * r / 12.8 for v in (f0, f1)]; self.quad("plates", [at(t0, -h, r), at(t0, h, r), at(t1, h, r), at(t1, -h, r)], [(-sg * h / 12.8 + .31 * k, f0), (sg * h / 12.8 + .31 * k, f0), (sg * h / 12.8 + .31 * k, f1), (-sg * h / 12.8 + .31 * k, f1)], -nin, rgb(skin) * self.dim(-nin[None])[0])
            for e in (-1, 1):
                for (z0, w0, col), (z1, w1, _c) in zip(rows[:-1], rows[1:]):
                    s0, s1 = (-1) ** i, (-1) ** (i + 1); V = [at(t0, e * (h - z0 - w0 * s0), ri), at(t1, e * (h - z0 - w0 * s1), ri), at(t1, e * (h - z1 - w1 * s1), ri), at(t0, e * (h - z1 - w1 * s0), ri)]; self.quad("paint", V, np.zeros((4, 2)), nin, rgb(tongue if low and col in (rib, rib2) else col) * d)
        side = [(a[i] + a[(i + 1) % n] + (360 if i == n - 1 else 0)) / 2 % 360 for i in range(n)]; face = lambda want: min(side, key=lambda v: abs((v - want + 180) % 360 - 180)); w = 2 * ri * math.sin(math.pi / n)  # noqa: E731
        for j, (want, z) in enumerate(((78, -.42), (282, -.30), (102, .05), (258, .16), (78, .44), (282, .36), (148, -.12), (212, .30))):                  # eyes in the wall
            t = face(want); p = at(t, z * h, ri * math.cos(math.pi / n)); nin = R @ np.array([-math.sin(math.radians(t)), math.cos(math.radians(t)), 0]); u = cp.Cut(p, nin, (0, 1.0, 0)); e = w * (.44, .36, .40)[j % 3]; look = np.array([(-.3, .1), (.28, -.1), (.05, .3)][j % 3]) * e
            for rr, col, sh in ((1.0, K, 0), (.86, BONE, 0), (.55, (GOLD, "#5ff5e0", "#ffd23c")[(j + k) % 3], 1), (.27, K, 1.25)):
                u.flat(cp.oval(look[0] * sh, look[1] * sh, e * rr, n=(14, 14, 11, 8)[(1.0, .86, .55, .27).index(rr)]), col, u.z + .004); u.z += .008
            if j % 2:                                                                        # half asleep
                u.flat([(-e, .12 * e), (e, .30 * e), (e * .80, .72 * e), (e * .30, e * 1.0), (-e * .30, e * 1.0), (-e * .84, .60 * e)], rib2, u.z + .004)
            c.parts.setdefault("paint", []).append(u.mesh())

    def flush(self, c):
        print("  skins:", self.n, {k: sum(m.nt for m in v) for k, v in self.out.items()})
        for k, ms in self.out.items():
            if k != "paint":
                self.s.add(cp.weld(mf.concat(ms)), self.M[k], collide=None, shadows=k in ("plates", "strips", "faces", "corr", "wood"), hung=True)
        c.parts.setdefault("paint", []).append(cp.weld(mf.concat(self.out["paint"])))


def pg_size(k):
    return dict(plates=12.8, corr=4.8, conc=6.0, wood=4.0)[k]


def raw(T, N, uv, C):
    n = len(T); m = mf.Mesh(T.reshape(-1, 3), np.arange(3 * n).reshape(-1, 3), np.asarray(N, float).reshape(-1, 3), np.asarray(uv, float).reshape(-1, 2)); m.C[:, :3] = np.float32(np.asarray(C, float).reshape(-1, 3)); return m


def repaint(W, c, M):
    """All that the old builder drew, in print."""
    s = W["s"]; S = Skins(W, M); glow = c.parts.setdefault("glow", [])
    for k, it in enumerate(list(s.items)):
        if not it.visible or it.mesh.nt == 0:
            continue
        name = s.mats[it.mat].name
        if name in ("lamp_glow", "torch_glow"):
            m = take(it); c.glow(m, "#5ff5e0" if name[0] == "l" else "#ff8a2c"); continue
        if name not in ("hull_metal_paint", "ship_shell_metal", "rust_metal_scrap", "shed_metal_corrugated", "apron_concrete", "plank_wood", "window_glass_dark", "far_metal_hull"):
            continue
        tube = [t for t in W.get("TUBES", ()) if t[0] is it]
        if tube:
            S.throat(take(it), *tube[0][1:], len(S.done), c); S.done.append(it); S.k += 1; continue
        m = it.mesh.copy(); old = m.C[:, :3].copy(); boxed = m.is_boxes; take(it); tri = old[m.I].mean(1); ext = np.sort(np.ptp(m.P, axis=0)); S.k += 1
        if name == "window_glass_dark":
            S.flat(m, rgb("#2a1c5c")); continue
        if name in ("hull_metal_paint", "ship_shell_metal", "far_metal_hull"):
            col = S.snap(tri)
        elif name == "rust_metal_scrap":
            col = np.tile(rgb(SCRAP[(k * 7) % 4]), (m.nt, 1))
        elif name == "shed_metal_corrugated":
            col = np.tile(rgb(("#7fd8d0", "#ffb35c", "#ff8a78", "#b9a4ff")[(k * 5) % 4]), (m.nt, 1))
        elif name == "apron_concrete":
            col = np.where((m.face_normals()[:, 1] > .5)[:, None], rgb(SLAB), rgb(WALL))
        else:
            col = np.ones((m.nt, 3))
        quads = m.nt <= 12 and len(sides(m)) <= 6                                               # a block, even if somebody took a side away
        if quads and ext[1] > .62 and name != "far_metal_hull":
            S.box(m, name, col, k)
        elif name == "plank_wood":
            S.sheet(m, "wood", (1, 1, 1), 4.0) if ext[1] > .5 else S.flat(m, rgb("#e07a40"))
        elif name == "apron_concrete":
            S.sheet(m, "conc", col, 6.0)
        elif name in ("rust_metal_scrap", "hull_metal_paint") and ext[0] > 1.45 and ext[1] < 2.2 and 24 < m.nt < 200:   # drums you can stand beside; not on the plates, whose chunk would fall into four
            S.sheet(m, "corr", col, 4.8)
        elif name == "far_metal_hull" or ext[1] < 2.2 or name == "rust_metal_scrap":
            S.flat(m, col)
        elif name == "shed_metal_corrugated":
            S.sheet(m, "corr", col, 4.8)
        else:
            S.sheet(m, "plates", col, pg_size("plates"))
    S.flush(c)


def plain(s):
    """Materials that nobody sees any more lose their pictures; the names stay (the game picks footsteps and bullet marks by name)."""
    seen = {it.mat for it in s.items if it.visible}
    for k, m in enumerate(s.mats):
        if k not in seen:
            s.mats[k] = mf.Material(name=m.name, tint=(.5, .5, .5, 1), roughness=.9, metallic=0.0)
