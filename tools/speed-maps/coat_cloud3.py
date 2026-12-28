"""CLOUDWEIR's third coat, WASH DAY (Dec 23): a village in the clouds on a bright, uneasy morning. The ground is cloud, cut along the wind paths
and the pools of sky; the hills are banks of cloud; every ledge is a thunderhead asleep; every boulder a fat bird; decks are laid of kites;
walls, towers and crates wear a picture each. Colliders, boxes and markers stay as the old builder made them: old parts are hidden and drawn
again, nothing is added that a player could touch."""
import inspect
import math

import numpy as np

import coat_cloud3_pages as pg
import coat_print as cp
import coatkit as ck
from coat_berth3 import Ways, grid, raw
from coat_cloud3_pages import APRICOT, BLUE, CORAL, CREAM, INDIGO, K, LEMON, LILAC, MINT, ROSE, SKY, SUN, TEAL
from coat_stone3 import blur, field, on_edge, pickt, sides, take
from coatkit import mf, rgb, unit
from mapforge import noise as nz

smooth = ck.smooth
LOW = np.array([.92, .88, 1.0])                                                                 # what the side away from the sun does to a color
FLOOR = 9.0                                                                                     # one repeat of the kites
CLOUD, POOL = "#9df0db", "#86cdff"                                                              # the two colors of the ground
HILL = [(-4, "#6fa8ff"), (10, "#8fa2ff"), (24, "#c0a2ff"), (42, "#ff9fb6"), (68, "#ffc4a6")]     # the hills, printed with a split fountain
TRAILS = [[(-140, 26), (-92, 68), (-14, 114)], [(140, 26), (92, 66), (8, 114)], [(-140, -26), (-88, -66), (-8, -104)], [(140, -26), (88, -68), (12, -104)], [(-136, 0), (-42, 0)], [(136, 0), (42, 0)], [(0, 40), (0, 102)], [(0, -40), (0, -96)],
          [(-144, 126), (-94, 76)], [(144, 126), (94, 74)], [(-144, -126), (-92, -74)], [(144, -126), (92, -76)], [(-148, 66), (-146, 128)], [(148, 66), (146, 128)], [(-148, -66), (-146, -128)], [(148, -66), (146, -128)]]   # as build_terrain() has them
KIND = dict(curls="coat_curls_soil", kites="coat_kites_stone", wind="coat_wind_soil", banks="coat_banks_soil", storms="coat_storms_stone", birds="coat_birds_stone", faces="coat_faces_stone", boards="coat_mural_metal", strips="coat_strips_stone", tall="coat_tall_stone", plumes="coat_plumes_fabric", puddle="coat_puddle_water")


def light(s):
    """The paper is lit: near white from everywhere, so a color prints as it was mixed; a little sun for the shadows."""
    s.env.ambient(sky="#dbe6e2", equator="#f0edf4", ground="#cdc6ea", intensity=1.0); sun = s.env.data["sun"]; s.env.sun(azimuth=sun["azimuth"], elevation=sun["elevation"], color="#fff0c8", intensity=0.28, shadows=True, shadowStrength=0.62)


def tame(s):
    for l in s.env.data.get("lights", ()):
        l["intensity"] = l["intensity"] * .10


def pages():
    src = open(pg.__file__).read(); head = src.split("# ==========")[0] + src.split("# ==========")[1]; sub = dict(p_faces=pg.HEADS + [pg._head], p_boards=pg.BOARDS + [pg._board], p_strips=pg.STRIPS + [pg._strip, pg._rails], p_tall=pg.TALL + [pg._col, pg._edges], p_storms=[pg._storm], p_birds=[pg._rockbird])
    return {k: cp.page("cloud3_" + k, fn, size, tile=1.0, code=head + inspect.getsource(fn) + "".join(inspect.getsource(f) for f in sub.get(fn.__name__, [])), mat=KIND[k]) for k, (fn, size) in pg.PAGES.items()}


def flat_paint():
    return mf.Material("coat_paint_metal", roughness=.95, metallic=0.0)


def stops(L, y):
    e = [a for a, _ in L]; c = np.array([rgb(b) for _, b in L]); return np.stack([np.interp(y, e, c[:, k]) for k in range(3)], -1)


# ================================================================================================= the ground
RA, RB, RR = 150.0, 140.0, 62.0                                                                 # the block the hills stand round, and how far out they are measured
RIM = 39.0                                                                                      # one repeat of the banks out there


def around(x, z):
    """(way round the valley in repeats, distance outward)."""
    dx, dz = np.maximum(np.abs(x) - RA, 0), np.maximum(np.abs(z) - RB, 0); r = np.hypot(dx, dz); phi = np.arctan2(dz, np.maximum(dx, 1e-9)); q = math.pi / 2 * RR
    a = np.where(dx > 0, np.where(dz > 0, RB + phi * RR, np.abs(z)), RB + q + RA - np.abs(x)); quarter = RA + RB + q; k = np.where(x >= 0, np.where(z >= 0, 0, 3), np.where(z >= 0, 1, 2)); s = np.where(k == 0, a, np.where(k == 1, 2 * quarter - a, np.where(k == 2, 2 * quarter + a, 4 * quarter - a)))
    return s / (4 * quarter) * round(4 * quarter / RIM), r


def terrain(s, t, M, ink):
    """One mesh, cut into pieces: nothing lies on anything, so nothing flickers."""
    for it in [i for i in s.items if i.visible and s.mats[i.mat].name in ("basalt_ground_stone", "basalt_cliff_stone") and np.ptp(i.mesh.P[:, 0]) > 500]:
        it.visible = False
    B = ck.pad_grid(t); H = np.asarray(B.h, float); X, Z = B.X, B.Z; x0, z0, res = float(B.x[0]), float(B.z[0]), t.res; way = Ways(TRAILS); reach = np.maximum(np.abs(X) - 200, np.abs(Z) - 190); near = smooth(24, 0, reach); f = lambda G: grid(G, x0, z0, res)  # noqa: E731
    f_wind = lambda x, z: way.near(x, z)[0] - pg.WIND[0] / 2  # noqa: E731
    gx, gz = np.gradient(blur(H, times=3), res)[::-1]; tilt = np.degrees(np.arctan(np.hypot(gx, gz))); hill = field(blur(tilt - 17.0, times=2), 60, 40); yard = np.full(X.shape, 99.0)
    for p in list(s.ffa) + [s.warmup_pt] + [q for v in s.teams.values() for q in v]:            # who starts on the ground starts on the cloud, not on its edge
        yard = np.minimum(yard, np.hypot(X - p["position"][0], Z - p["position"][2]) - 12.0)
    hill = np.maximum(hill, -yard); edge = 193.0 + 2.6 * nz.fbm2(X / 22, Z / 22, 2, seed=4); f_bank = f(np.minimum(hill, np.minimum(edge - np.abs(X), edge - 10 - np.abs(Z))))
    pool = 30.0 * (nz.fbm2(X / 54, Z / 54, 3, seed=21) + .10); f_pool = f(field(-blur(pool, times=2), 60, 60)); clip = lambda G, w: np.clip(G / w, -1, 1) * .7  # noqa: E731
    C = np.dstack([clip(f_wind(X, Z), 14) * near, clip(f_bank(X, Z), 14) * near, clip(f_pool(X, Z), 14) * near]); J = ck.adaptive(H, res, 1.6 * (.050 / 1.6) ** near, C, .42); P = np.stack([X, H, Z], -1); N = np.asarray(B.normals()); T, A = P[J[..., 0], J[..., 1]].astype(float), N[J[..., 0], J[..., 1]].astype(float)
    fc = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); bad = fc[:, 1] < 0; T[bad], A[bad] = T[bad][:, ::-1], A[bad][:, ::-1]; keep = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])).max(1) > 1e-6; T, A = T[keep], A[keep]; cnt = [len(T)]
    inside = lambda T: np.maximum(np.abs(T[..., 0]) - 200, np.abs(T[..., 2]) - 190).min(1) < 16.0; w = .17; at = lambda T, g, c: (g(T[..., 0], T[..., 2]) - c).sum(1); above = lambda T, g, c: g(T[..., 0], T[..., 2]).max(1) > c  # noqa: E731
    T, A, _ = on_edge(T, A, f_wind, 0.0, inside(T), eps=.25); cnt.append(len(T))
    for c in (-w, w):
        T, A, _ = on_edge(T, A, f_bank, c, inside(T) & above(T, f_wind, 0), eps=.05)
    cnt.append(len(T))
    for c in (-w, w):
        T, A, _ = on_edge(T, A, f_pool, c, inside(T) & above(T, f_wind, 0) & above(T, f_bank, w), eps=.05)
    cnt.append(len(T)); T, A = cp.seal(T, A); cnt.append(len(T)); print("  ground: %s triangles (mesh, wind, banks, pools, sealed)" % cnt)
    far = ~inside(T); road = (at(T, f_wind, 0) < 0) & ~far; bank = ~road & (far | (at(T, f_bank, -w) < 0)); fr = ~road & ~bank; line = fr & (at(T, f_bank, w) < 0); fr &= ~line; pl = fr & (at(T, f_pool, -w) < 0); cl = fr & (at(T, f_pool, w) > 0); line |= fr & ~pl & ~cl
    for q, col in ((cl, CLOUD), (pl, POOL)):
        s.add(cp.soup(T[q], A[q], T[q][..., [0, 2]] / 12, np.broadcast_to(rgb(col), (int(q.sum()), 3, 3))), M["curls"], collide=None, shadows=False)
    ink.append(cp.soup(T[line], A[line], np.zeros((int(line.sum()), 3, 2)), np.broadcast_to(rgb(K), (int(line.sum()), 3, 3))))
    q = bank; Q = T[q]; c = Q.mean(1); out = np.maximum(np.abs(c[:, 0]) - 184, np.abs(c[:, 2]) - 174) > 0; u, r = around(Q[..., 0], Q[..., 2]); n = round(4 * (RA + RB + math.pi / 2 * RR) / RIM); u = u - n * np.round((u - u[:, :1]) / n); v = (Q[..., 1] * .80 + (r - 45) * .60) / RIM
    fn = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); alongz = np.abs(fn[:, 0]) > np.abs(fn[:, 2]); ui, vi = np.where(alongz[:, None], Q[..., 2], Q[..., 0]) / 13.0, Q[..., 1] * 1.8 / 13.0; UV = np.stack([np.where(out[:, None], u, ui), np.where(out[:, None], v, vi)], -1)
    s.add(cp.soup(Q, A[q], UV, np.where(out[:, None, None], stops(HILL, Q[..., 1]), stops([(0, "#a9b8ff"), (14, "#ffb7c8")], Q[..., 1]))), M["banks"], collide=None, shadows=False)
    c = T[road].mean(1); wh = way.near(c[:, 0], c[:, 2])[3]; _, sg, al, _ = way.near(T[road][..., 0], T[road][..., 2], np.repeat(wh[:, None], 3, 1).ravel()); s.add(cp.soup(T[road], A[road], np.stack([np.clip(.5 + sg / pg.WIND[0], .004, .996), al / pg.WIND[1]], -1), np.ones((int(road.sum()), 3, 3))), M["wind"], collide=None, shadows=False)
    print("    cloud %d, pools %d, banks %d, wind %d, ink %d" % (cl.sum(), pl.sum(), bank.sum(), road.sum(), line.sum()))


# ================================================================================================= everything that stands
SAT = [CORAL, SKY, LEMON, ROSE, LILAC, APRICOT]
NAME = dict(iron_dark_metal=("#3438b4", "#4a50d0"), teal_iron_metal=(BLUE, "#5c86ff"), brass_trim_metal=(SUN, LEMON), timber_dark_wood=("#f2603f", CORAL), cedar_wood=("#ff8f5c", APRICOT), sandstone_stone=(ROSE, CREAM), sandstone_dark_stone=(CORAL, LEMON), flagstone_stone=(SKY, CREAM), cistern_tile_stone=(TEAL, MINT),
            storm_concrete=(LILAC, CREAM), sail_vermilion_fabric=(CORAL, CORAL), sail_saffron_fabric=(LEMON, LEMON), storm_grass=(MINT, CREAM), basalt_cliff_stone=("#7f8cff", "#c9c2ff"))   # what is too small for a picture: (sides, top)


class Paper(object):
    def __init__(self, s, t, M, eyes):
        self.s, self.t, self.M, self.eyes = s, t, M, eyes; self.sun = unit(np.asarray(s.env.sun_dir(), float)); self.out = {}; self.n = {}; self.near = {}; self.floors = []
        self.H = lambda x, z: np.asarray(t.height_at(x, z), float)  # noqa: E731

    # ---- small tools
    def put(self, key, m):
        if m.nt:
            self.out.setdefault(key, []).append(m); self.n[key] = self.n.get(key, 0) + 1

    def dim(self, n):
        return LOW if float(np.asarray(n, float) @ self.sun) < .02 else np.ones(3)

    def quad(self, key, V, uv, n, tint):
        V = np.asarray(V, float); I = np.array([(0, 1, 2), (0, 2, 3)]); f = np.cross(V[1] - V[0], V[2] - V[0]); I = I[:, ::-1] if f @ n < 0 else I; m = mf.Mesh(V, I, np.tile(n, (4, 1)), np.asarray(uv, float)); m.C[:, :3] = np.float32(tint); self.put(key, m)

    def tris(self, key, m, sel, uv, tint):
        """Triangles sel of m with uv (n, 3, 2)."""
        T = m.P[m.I[sel]].astype(float); self.put(key, raw(T, m.N[m.I[sel]], uv, np.broadcast_to(tint, (len(T), 3, 3))))

    def steps(self, m, side, top, low=None):
        low = rgb(side) * LOW if low is None else rgb(low); self.put("paint", cp.paint_by(m, lambda N, c: np.where(N[:, 1:2] > .7, rgb(top), np.where((N @ self.sun)[:, None] > .02, rgb(side), low))))

    def choose(self, page, n, p, want=None):
        """The picture that hangs farthest away from its own copies."""
        used = self.near.setdefault(page, []); p = np.asarray(p, float); best = max(want or range(n), key=lambda e: (min([np.linalg.norm(p - q) for k, q in used if k == e] + [70.0]) - 8.0 * sum(k == e for k, _ in used) / max(len(used), 1), -e)); used.append((best, p)); return best

    def zone(self, p):
        """The color of a floor: every quarter of the village has its own."""
        x, y, z = p
        if math.hypot(x, z) < 40:
            return "#ffc9c4" if y < 14 else "#ffe27a"
        if abs(x) > 128 and abs(z) < 60:
            return "#ffb9a8" if x < 0 else "#ffe27a"
        if abs(x) > 110 and abs(z) > 90:
            return ("#ffe27a", "#ffb3c0", "#d6c9ff", "#ffc3b2")[(x > 0) + 2 * (z > 0)]
        if z > 90:
            return "#e2d4ff"
        if z < -96:
            return "#ffbccb"
        if abs(z) < 14:
            return "#ffe27a"
        if abs(x) < 18:
            return "#ffc3b2"
        return ("#ffe27a", "#e2d4ff", "#ffbccb", "#ffe27a")[(x > 0) + 2 * (z > 0)]

    # ---- whole bodies
    def body(self, m, name, k):
        """A thing with flat sides: every side by its shape."""
        if m.nt > 12 and m.is_boxes and len(m.tags["obbs"]) == 1:                               # a rounded edge nobody can see from two steps away: the print has its own ink edge
            c, R, h = m.tags["obbs"][0]; R, h = np.asarray(R, float), np.asarray(h, float); M4 = np.eye(4); M4[:3, :3] = R; M4[:3, 3] = c; m = mf.box(2 * h[0], 2 * h[1], 2 * h[2], 0).move(0, -h[1], 0).transform(M4)
        rows = sides(m); lo, hi = m.P.min(0).astype(float), m.P.max(0).astype(float); mid = (lo + hi) / 2; ext = np.sort(hi - lo); side, top = NAME[name]; sail = name.startswith("sail"); flag = name in ("flagstone_stone", "cistern_tile_stone", "cedar_wood"); dark = {}
        if ext[1] < .42 or len(rows) > 26 and (len(rows) < 6 or rows[5][0] < 2.2) and rows[0][0] < 12:
            self.steps(m, side, top); return
        round_ = len(rows) > 26 and rows[5][0] < 2.2; left = np.ones(m.nt, bool); picture = None
        for j, (a, n, tris) in enumerate(rows):
            Q = m.P[np.unique(m.I[tris])].astype(float); d = self.dim(n)
            if n[1] < -.6:                                                                      # what hangs over your head is the sky of somebody else
                if np.all(Q[:, 1] < self.H(Q[:, 0], Q[:, 2]) + .15):
                    left[tris] = False; continue
                if a > 6.0:
                    T = m.P[m.I[tris]].astype(float); self.tris("curls", m, tris, T[..., [0, 2]] / 12, rgb("#8ec6ff")); left[tris] = False
                continue
            if n[1] > .5:
                E = Q[1:] - Q[0]; e = E - (E @ n)[:, None] * n; e = e[np.argmax(np.linalg.norm(e, axis=1))] if len(Q) != 4 else max(sorted([Q[b] - Q[a_] for a_ in range(4) for b in range(a_ + 1, 4)], key=np.linalg.norm)[:4], key=np.linalg.norm)
                e = unit(e) if len(Q) == 4 else unit(np.cross(np.cross(n, [0, 0, 1.0]), n)); e = e * (1 if abs(e[0]) > abs(e[2]) and e[0] > 0 or abs(e[0]) <= abs(e[2]) and e[2] > 0 else -1); r = unit(np.cross(n, e)); r = -r if r @ np.cross([0, 1.0, 0], e) < 0 else r; w2 = min(np.ptp(Q @ r), np.ptp(Q @ e))
                if a > 3.4 and w2 > 1.3:
                    T = m.P[m.I[tris]].astype(float); key = "plumes" if sail else "kites"; S = 4.0 if sail else FLOOR; self.tris(key, m, tris, np.stack([T @ r, T @ e], -1) / S, rgb(top if sail else self.zone(Q.mean(0)))); left[tris] = False
                    if key == "kites" and a > 60 and n[1] > .999 and len(Q) == 4:
                        self.floors.append((len(self.out["kites"]) - 1, Q, e, r))
                continue
            right = unit(np.cross(n, [0, 1.0, 0]))
            if a < .30 or round_:
                continue
            if len(Q) == 4:                                                                     # its own edges are the frame
                E = sorted([Q[b] - Q[a_] for a_ in range(4) for b in range(a_ + 1, 4)], key=np.linalg.norm)[:4]; e = unit(max(E, key=lambda q: abs(unit(q) @ right))); right = e if e @ right > 0 else -e
            up = np.cross(right, n); u, v = Q @ right, Q @ up; w, h = float(np.ptp(u)), float(np.ptp(v)); whole = len(Q) == 4 and a > .93 * w * h
            if min(w, h) < .42:
                continue
            left[tris] = False
            if not whole:
                T = m.P[m.I[tris]].astype(float); self.tris("plumes", m, tris, np.stack([T @ right, T @ up], -1) / 4.0, rgb(side) * d); continue
            o = n * float(Q[0] @ n); at = lambda a_, b_: o + right * a_ + up * b_; bot = at((u.min() + u.max()) / 2, v.min()); g = min(float(self.H(*(at(u.min() + w * f, v.min()) + n * .05)[[0, 2]])) for f in (.05, .5, .95)); cut = float(np.clip(g - .08 - bot[1], 0, h)); h2 = h - cut  # noqa: E731
            if h2 < .12:
                continue
            V = [at(u.min(), v.min() + cut), at(u.max(), v.min() + cut), at(u.max(), v.max()), at(u.min(), v.max())]; ratio = w / h2; p = np.mean(V, 0)
            if min(w, h2) < .42:
                self.quad("paint", V, np.zeros((4, 2)), n, rgb(side) * d); continue
            if ratio > 2.9:                                                                    # a border
                e = 0 if flag or h2 < .75 else dark.get("row", self.choose("strips", 5, mid, (1, 2, 3, 4))); dark["row"] = e; reps = max(1, round(w / (4 * h2))); a0 = (k % 4) / 4 if e else 0; self.quad("strips", V, [(a0, e / 5 + .003), (a0 + reps, e / 5 + .003), (a0 + reps, (e + 1) / 5 - .003), (a0, (e + 1) / 5 - .003)], n, d)
            elif ratio >= 1.42:
                e = self.choose("boards", 8, p, (1, 3, 7) if sail else None); c_, r_ = e % 2, 3 - e // 2; self.quad("boards", V, [((c_ + x) / 2, (r_ + y) / 4) for x, y in ((.003, .003), (.997, .003), (.997, .997), (.003, .997))], n, d)
            elif ratio >= .70:
                e = self.choose("faces", 8, p); c_, r_ = e // 4, e % 4; self.quad("faces", V, [((c_ + x) / 2, (r_ + y) / 4) for x, y in ((.003, .003), (.997, .003), (.997, .997), (.003, .997))], n, d)
            else:                                                                              # a column of them, whole from the foot up
                e = 1 if sail else dark.get("col", self.choose("tall", 4, mid, (0, 2, 3) if w > 1.6 else None)); dark["col"] = e; v1 = h2 / (4 * w); v1 = max(.25, round(v1 * 4) / 4) if e != 1 and v1 > .4 else v1; self.quad("tall", V, [(e / 4 + .0015, 0), (e / 4 + .2485, 0), (e / 4 + .2485, v1), (e / 4 + .0015, v1)], n, d)
        if left.any():
            self.steps(m.select(left), side, top)

    def shelf(self, m, k):
        """A ledge of rock: a row of thunderheads, asleep. v runs from the foot on one side over the crest to the foot on the other."""
        T = m.P[m.I].astype(float); n, L = 8, 6; R = np.zeros((L, n, 3)); same = lambda a, b: np.linalg.norm(a - b) < 1e-3  # noqa: E731
        for l in range(L - 1):                                                                  # the builder's order: (a, b', b), (a, a', b') for every cell
            for i in range(n):
                t0, t1 = T[(l * n + i) * 2], T[(l * n + i) * 2 + 1]; a = [p for p in t0 if any(same(p, q) for q in t1)]; b = [p for p in t0 if not any(same(p, q) for q in t1)][0]; a1 = [q for q in t1 if not any(same(p, q) for p in t0)][0]; R[l, (i + 1) % n], R[l + 1, i] = b, a1
        ax = unit((R[-1].mean(0) - R[0].mean(0)) * [1, 0, 1]); ln = float((R[-1].mean(0) - R[0].mean(0)) @ ax); kind = self.choose("storms", 2, m.center()) / 2; reps = max(2, round(ln / 6.4)); u = [(R[l].mean(0) - R[0].mean(0)) @ ax / ln * reps / 2 + .5 * (k % 2) for l in range(L)]; V, N, UV, C, I = [], [], [], [], []
        for idx, vs in (((1, 2, 3, 4, 5), (.03, .42, .78, .90, .985)), ((0, 7, 6, 5), (.03, .32, .72, .985))):
            G = R[:, idx].copy()
            for l in range(L):                                                                  # only what shows: the foot goes up to just below the ground
                foot, knee = G[l, 0], G[l, 1]; g = min(float(self.H(*(foot + ax * e)[[0, 2]])) for e in (-3, -1.5, 0, 1.5, 3)); f = np.clip((g - .30 - foot[1]) / max(knee[1] - foot[1], 1e-6), 0, .92); G[l, 0] = foot + (knee - foot) * f
            du = np.gradient(G, axis=0); dv = np.gradient(G, axis=1); nn = np.cross(du, dv); nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-9); nn = nn * np.where((nn * (G - R.mean(1, keepdims=True))).sum(-1, keepdims=True).mean() < 0, -1, 1); m_ = len(idx); b0 = len(V); sgn = 1 if idx[0] == 0 else -1
            for l in range(L):
                for j in range(m_):
                    V.append(G[l, j]); N.append(nn[l, j]); e_ = .56 if l in (0, L - 1) else 1.0; UV.append((sgn * u[l], kind + max(vs[j] * e_, .03) / 2)); C.append(self.dim(nn[l, j] * [1, .4, 1]) if vs[j] < .7 else np.ones(3))
            for l in range(L - 1):
                for j in range(m_ - 1):
                    a = b0 + l * m_ + j; quad = (a, a + m_, a + m_ + 1, a + 1); fn = np.cross(G[l + 1, j + 1] - G[l, j], G[l, j + 1] - G[l + 1, j]); r = np.cross([0, 1.0, 0], ax); s_, inner = (-1, 1) if l == 0 else (1, L - 2)
                    if l in (0, L - 2) and abs(fn @ ax) > .8 * abs(fn @ r):                      # seen from the end: one face, across the whole width
                        w_ = np.ptp(R[inner] @ r); mid_ = R[inner].mean(0) @ r; lo_, hi_ = G[inner, 0, 1] + .3, R[inner][:, 1].max(); at_ = len(V)
                        for i_ in quad:
                            q_ = V[i_]; V.append(q_); N.append(unit(N[i_] + ax * s_ * .6)); UV.append((.25 + s_ * .5 * (q_ @ r - mid_) / (1.12 * w_), kind + np.clip((q_[1] - lo_) / (hi_ - lo_) * .88, .03, .97) / 2)); C.append(np.ones(3))
                        quad = tuple(range(at_, at_ + 4))
                    I += [(quad[0], quad[1], quad[2]), (quad[0], quad[2], quad[3])]
            if idx[0] == 1:
                A = G
        for l, s_ in ((0, -1), (L - 1, 1)):                                                     # the two ends
            b0 = len(V); ring = np.concatenate([A[l], G[l][:-1][::-1]]); r = np.cross([0, 1.0, 0], ax); q_ = R[1 if l == 0 else L - 2]; w = [.25 + s_ * .5 * ((p - q_.mean(0)) @ r) / (1.12 * np.ptp(q_ @ r)) for p in ring]; vv = [float(np.clip((p[1] - A[1 if l == 0 else L - 2, 0, 1] - .3) / (q_[:, 1].max() - A[1 if l == 0 else L - 2, 0, 1] - .3) * .88, .03, .97)) for p in ring]
            for p, v, x in zip(ring, vv, w):
                V.append(p); N.append(ax * s_); UV.append((x, kind + v / 2)); C.append(self.dim(ax * s_))
            I += [(b0, b0 + j, b0 + j + 1) for j in range(1, len(ring) - 1)]
        q = mf.Mesh(np.array(V), np.array(I), np.array(N), np.array(UV)); q.C[:, :3] = np.float32(np.array(C)); f = np.cross(q.P[q.I[:, 1]] - q.P[q.I[:, 0]], q.P[q.I[:, 2]] - q.P[q.I[:, 0]]); bad = (f * q.N[q.I].mean(1)).sum(1) < 0; q.I = np.where(bad[:, None], q.I[:, ::-1], q.I).astype(np.int32); self.put("storms", q)

    def boulders(self, m, k):
        """Fat birds, 80 triangles each. The picture is there twice, front and back, mirrored: no seam."""
        for b in range(m.nt // 80):
            T = m.P[m.I[b * 80:(b + 1) * 80]].astype(float); c = (T.reshape(-1, 3).max(0) + T.reshape(-1, 3).min(0)) / 2; g = float(self.H(c[0], c[2])); G = self.H(T[..., 0], T[..., 2]); keep = (T[..., 1] > G - .05).any(1); T = T[keep]; top = T[..., 1].max(); r = np.random.default_rng(100 * k + b); e = self.choose("birds", 4, c)
            front = math.atan2(-c[0], -c[2]) + r.uniform(-.7, .7); d = T - c; phi = np.arctan2(d[..., 0], d[..., 2]) - front; h = np.hypot(d[..., 0], d[..., 2]); far = h > .06 * h.max()
            for i in range(3):                                                                  # a corner on the axis has no direction of its own
                a, b_ = (i + 1) % 3, (i + 2) % 3; mid = np.arctan2(np.sin(phi[:, a]) + np.sin(phi[:, b_]), np.cos(phi[:, a]) + np.cos(phi[:, b_])); phi[:, i] = np.where(far[:, i], phi[:, i], mid)
            u = np.abs(((phi / math.pi + .5) % 2) - 1); u = 1 - np.abs(np.arcsin(np.clip(np.cos(phi), -1, 1)) * 0 + u); v = np.clip((T[..., 1] - g + .05) / (top - g + .05), .01, .985); N = d / np.linalg.norm(d, axis=2, keepdims=True); lit = np.where((N @ self.sun)[..., None] < -.12, LOW, 1.0); col, row = e % 2, 1 - e // 2
            self.put("birds", raw(T, N, np.stack([(col + .006 + .988 * u) / 2, (row + v) / 2], -1), lit))

    def spire(self, m, k):
        """A tower of cloud."""
        T = m.P[m.I].astype(float); c = (m.P.max(0) + m.P.min(0)).astype(float) / 2; g = float(self.H(c[0], c[2])); keep = (T[..., 1] > self.H(T[..., 0], T[..., 2]) - .1).any(1); T, N = T[keep], m.N[m.I[keep]].astype(float); d = T - c; R = np.percentile(np.hypot(d[..., 0], d[..., 2]), 70); n = max(1, round(2 * math.pi * R / 13)); u = np.arctan2(d[..., 0], d[..., 2]) / (2 * math.pi) * n; u = u - n * np.round((u - u[:, :1]) / n); y = T[..., 1] - g; top = y.max()
        col = stops([(0, "#7f9cff"), (.35, "#b9a4ff"), (.7, "#ffa9bd"), (1, "#ffe1b8")], y / top) * np.where((N @ self.sun)[..., None] < -.05, LOW, 1.0); self.put("banks", raw(T, N, np.stack([-u, (y + 1.6 * k) / 13], -1), col))

    def cliff(self, m, k):
        """The walls at the end of the world: storms, a size larger."""
        for a, n, tris in sides(m):
            T = m.P[m.I[tris]].astype(float); Q = T.reshape(-1, 3); g = self.H(Q[:, 0], Q[:, 2])
            if n[1] < -.5 or np.all(Q[:, 1] < g):
                continue
            if n[1] > .5:
                self.tris("curls", m, tris, T[..., [0, 2]] / 12, rgb("#ffc9d2")); continue
            r = unit(np.cross(n, [0, 1.0, 0])); u = T @ r; w = np.ptp(u); base = float(np.min(g)) - .4; top = m.P[:, 1].max(); reps = max(1, round(w / 7.4)); e = (k + int(n @ [1, 0, 2] > 0)) % 2 / 2; self.tris("storms", m, tris, np.stack([(u - u.min()) / w * reps / 2, e + np.clip((T[..., 1] - base) / (top - base), .004, .99) / 2], -1), self.dim(n))

    def pines(self, m, k):
        """Umbrellas, one over the other: the awning page, bent into a cone. 54 triangles a tier; the same outline as the old trees."""
        T = m.P[m.I].astype(float); ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); tier = np.arange(len(T)) // 54; tree = tier // (len(T) // 54 // 19); tints = [rgb(c) for c in ("#ffffff", "#ffe48a", "#ffd0e6", "#ffffff")]
        for q in range(tier.max() + 1):
            s_ = (tier == q) & (ar > 1e-6); t = T[s_]; P = t.reshape(-1, 3); c = (P.max(0) + P.min(0)) / 2; tip = P[P[:, 1].argmax()]; c[[0, 2]] = tip[[0, 2]]; lo, hi = np.percentile(P[:, 1], 8), P[:, 1].max(); f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n = f / np.linalg.norm(f, axis=1, keepdims=True); d = t - c; rr = np.hypot(d[..., 0], d[..., 2]); rim = rr.max()
            m3 = d.mean(1); az = np.arctan2(m3[:, 0], m3[:, 2]) / (2 * math.pi) * 9; phase = np.angle(np.exp(2j * math.pi * (np.arctan2(d[..., 0], d[..., 2]) / (2 * math.pi) * 9)[rr > .4 * rim]).mean()) / (2 * math.pi); gore = np.floor(az - phase); under = n[:, 1] < -.05
            a = np.arctan2(d[..., 0], d[..., 2]) / (2 * math.pi) * 9 - phase - gore[:, None]; a = a - 9 * np.round((a - .5) / 9); a = np.where(rr < .05 * rim, .5, np.clip(a, .02, .98)); v = np.clip(1 - rr / rim, 0, 1) * .88 + .035; g = gore.astype(int) % 9 % 8
            uv = np.stack([(g[:, None] + a) / 8, v / 5], -1); uv[under] = [.0, .012 / 5]; N = np.repeat(n[:, None], 3, 1); col = np.where(((n @ self.sun) < -.10)[:, None], LOW, 1.0) * tints[int(tree[s_][0] * 7 + k) % 4]; self.put("strips", raw(t, N, uv, np.repeat(col[:, None], 3, 1)))

    def trunks(self, m, k):
        """Poles, in two colors."""
        n = m.nt // 19
        for q in range(19):
            T = m.P[m.I[q * n:(q + 1) * n]].astype(float).reshape(-1, 3); lo, hi = T[:, 1].min(), T[:, 1].max(); a, b = T[T[:, 1] < lo + .25 * (hi - lo)], T[T[:, 1] > hi - .12 * (hi - lo)]; p0, p1 = a.mean(0), b.mean(0); p0[1], p1[1] = lo, hi; r0, r1 = np.hypot(*(a - p0)[:, [0, 2]].T).max(), np.hypot(*(b - p1)[:, [0, 2]].T).max(); nb = 7
            for j in range(nb):
                e = [p0 + (p1 - p0) * (j + i) / nb for i in (0, 1)]; ring = np.array([[math.sin(x), 0, math.cos(x)] for x in np.arange(5) / 5 * 2 * math.pi]); r = [r0 + (r1 - r0) * (j + i) / nb for i in (0, 1)]
                for i in range(5):
                    x, y = ring[i], ring[(i + 1) % 5]; self.quad("paint", [e[0] + x * r[0], e[0] + y * r[0], e[1] + y * r[1], e[1] + x * r[1]], np.zeros((4, 2)), unit(x + y), rgb((CREAM, "#f2603f")[j % 2]) * self.dim(x + y))

    # ---- the plaza
    def plaza(self, m):
        """The dial of a barometer that has given up: rings and rays, flat on the old floor."""
        top = float(m.P[:, 1].max()); P = m.P[np.abs(m.P[:, 1] - top) < 1e-3].astype(float); r = np.hypot(P[:, 0], P[:, 2]); q = P[r > .9 * r.max()]; a0 = float(np.arctan2(q[0, 0], q[0, 2])); Ro = float(r.max()); n = 96; k16 = 2 * math.pi / 16
        ph = lambda i: a0 + 2 * math.pi * i / n; lim = lambda a, R: R * math.cos(k16 / 2) / math.cos((a - a0) % k16 - k16 / 2) if R > Ro - .5 else R  # noqa: E731
        at = lambda i, R: np.array([lim(ph(i), R) * math.sin(ph(i)), top, lim(ph(i), R) * math.cos(ph(i))]); up = np.array([0, 1.0, 0]); z = np.zeros((4, 2)); put = lambda V, col: self.quad("paint", V, z, up, rgb(col))  # noqa: E731
        ring = lambda i0, i1, r0, r1, col: [put([at(i, r0), at(i, r1), at(i + 1, r1), at(i + 1, r0)], col) for i in range(i0, i1)]  # noqa: E731
        bands = [(11.0, 13.6, lambda i: (CORAL, CREAM)[i // 3 % 2]), (13.6, 13.85, K), None, (24.6, 24.85, K), (24.85, 27.6, lambda i: K if i % 4 == 0 or i % 32 in (1, 31) else CREAM if i % 32 < 16 else "#ffd0cb"), (27.6, 27.85, K), (27.85, 33.2, lambda i: (SKY, "#a9deff")[i // 6 % 2]), (33.2, 33.45, K), (33.45, Ro, lambda i: (LEMON, CORAL)[i // 3 % 2])]
        for b in bands:
            if b:
                for i in range(n):
                    ring(i, i + 1, b[0], b[1], b[2](i) if callable(b[2]) else b[2])
        r0, r1 = 13.85, 24.6                                                                   # the rose: sixteen rays with an ink edge
        for j in range(16):
            i0 = j * 6; tip, l, r_ = at(i0 + 3, r1 - (0 if j % 2 == 0 else 3.6)), at(i0, r0), at(i0 + 6, r0); mid = at(i0 + 3, r0); col = ((SUN, LEMON), (ROSE, CORAL))[j % 2]; V = [l, mid, tip]; tri = lambda A, B, C_, c: self.put("paint", self._tri(A, B, C_, up, c))  # noqa: E731
            tri(l, mid, tip, col[0]); tri(mid, r_, tip, col[1])
            out = [at(i, r1) for i in range(i0, i0 + 7)]; e = .20; L0, R0 = at(i0, r0 + e * 2.2), at(i0 + 6, r0 + e * 2.2); T0 = at(i0 + 3, np.hypot(tip[0], tip[2]) + (0 if j % 2 == 0 else .45))
            tri(l, tip, L0, K); tri(L0, tip, T0, K); tri(r_, R0, tip, K); tri(R0, T0, tip, K); bg = "#8fd6ff"                                                                  # a wedge of ink, broad at the foot
            for i in range(3):                                                                  # what is left of the disc
                f0, f1 = L0 + (T0 - L0) * i / 3, L0 + (T0 - L0) * (i + 1) / 3; put([f0, out[i], out[i + 1], f1], bg); f0, f1 = T0 + (R0 - T0) * i / 3, T0 + (R0 - T0) * (i + 1) / 3; put([f0, out[3 + i], out[4 + i], f1], bg)
        c = m.P[m.I].mean(1); rest = ~((m.face_normals()[:, 1] > .9) & (c[:, 1] > top - .01)); return m.select(rest)

    @staticmethod
    def _tri(a, b, c, n, col):
        V = np.array([a, b, c], float); I = np.array([(0, 1, 2)]) if np.cross(V[1] - V[0], V[2] - V[0]) @ n > 0 else np.array([(0, 2, 1)]); m = mf.Mesh(V, I, np.tile(n, (3, 1)), np.zeros((3, 2))); m.C[:, :3] = np.float32(rgb(col)); return m

    def pictures(self, eyes, most=12):
        """Big pictures on the decks, where people start: the kites are cut out round them, so nothing lies on anything."""
        done, bad = [], {}; O = [np.array(pg.outline(k), float) for k in range(3)]
        for p, yaw in eyes:
            a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)]); r = np.array([math.cos(a), 0, -math.sin(a)]); hit = False
            for dist in (7.0, 8.5, 10.0, 12.0):
                for sh in (0, -3.0, 3.0):
                    for i, (m, Q, e, rr) in enumerate(self.floors):
                        y = Q[:, 1].max(); c = p + f * dist + r * sh; c[1] = y
                        if i in bad or not -.5 < p[1] - 1.6 - y < 1.2 or any(np.linalg.norm(c - q) < 16 for q in done) or len(done) >= most:
                            continue
                        k = len(done) % 3; S = 3.9; W = c + ((O[k][:, :1] - 1) * r + (O[k][:, 1:] - .5) * f) * S; d = (W - Q.mean(0)); hw, hl = np.abs((Q - Q.mean(0)) @ rr).max(), np.abs((Q - Q.mean(0)) @ e).max()
                        if (np.abs(d @ rr) > hw - .3).any() or (np.abs(d @ e) > hl - .3).any():
                            continue
                        to = lambda V: [(float(x), float(z)) for x, z in zip((V - Q.mean(0)) @ rr, (V - Q.mean(0)) @ e)]; ang = np.argsort(np.arctan2((Q - Q.mean(0)) @ e, (Q - Q.mean(0)) @ rr)); back = lambda q: Q.mean(0) + np.outer(q[:, 0], rr) + np.outer(q[:, 1], e)  # noqa: E731
                        for key, (q, tri), uv in (("kites", mf.prims.triangulate(to(Q[ang]), [to(W)]), None), ("boards", mf.prims.triangulate(to(W)), k)):
                            V = back(np.asarray(q, float)); I = np.asarray(tri, int).reshape(-1, 3); g = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); I = np.where((g[:, 1] < 0)[:, None], I[:, ::-1], I); old = self.out["kites"][m]
                            if uv is None:
                                UV = np.stack([V @ rr, V @ e], -1) / FLOOR; col = old.C[0, :3]
                            else:
                                b = np.stack([(V - c) @ r / S + 1, (V - c) @ f / S + .5], -1); UV = np.stack([(k % 2 + np.clip(b[:, 0] / 2, .003, .997)) / 2, (3 - k // 2 + np.clip(b[:, 1], .003, .997)) / 4], -1); col = np.ones(3)
                            q_ = mf.Mesh(V, I, np.tile([0, 1.0, 0], (len(V), 1)), UV); q_.C[:, :3] = np.float32(col)
                            if uv is None:
                                self.out["kites"][m] = q_
                            else:
                                self.put("boards", q_)
                        bad[i] = 1; done.append(c); hit = True; break
                    if hit:
                        break
                if hit:
                    break
        print("  pictures in the floor: %d %s" % (len(done), [np.round(q).astype(int).tolist() for q in done]))

    def flush(self, c, flat):
        print("  paper:", self.n, {k: sum(m.nt for m in v) for k, v in self.out.items()})
        for k, ms in self.out.items():
            if k == "paint":
                self.s.add(cp.weld(mf.concat(ms)), flat, collide=None, shadows=False, hung=True)
            else:
                self.s.add(cp.weld(mf.concat(ms)), self.M[k], collide=None, shadows=k in ("kites", "strips", "boards", "tall"), hung=True)


GLOW = dict(amber_glow="#ffd34a", mint_glow="#2fe0b4", pad_glow="#ff8a2a", scoreboard_trim_68d9d2="#ffe156")


def repaint(s, t, c, M, old, names, eyes, flat):
    """All that the old builder drew, in print. old: its items, names: what they were made of."""
    P = Paper(s, t, M, eyes); boards = [np.asarray(i.mesh.center(), float) for i in old if names[id(i)].startswith("scoreboard_trim")]; nk = 0
    for k, it in enumerate(old):
        if not it.visible or it.mesh.nt == 0:
            continue
        name = names[id(it)]; m = take(it); ext = np.ptp(m.P, axis=0); nk += 1
        if name in GLOW:
            c.glow(m, GLOW[name])
        elif name == "rain_water":
            T = m.P[m.I].astype(float); P.tris("puddle", m, np.arange(m.nt), T[..., [0, 2]] / 8, np.ones(3))
        elif name == "pine_leaves":
            P.pines(m, k)
        elif name == "timber_dark_wood" and m.nt > 1000:
            P.trunks(m, k)
        elif name == "basalt_cliff_stone" and m.nt > 2000:
            P.boulders(m, k)
        elif name == "basalt_cliff_stone" and m.nt == 92:
            P.shelf(m, k)
        elif name == "basalt_cliff_stone" and m.nt > 200:
            P.spire(m, k)
        elif name == "basalt_cliff_stone" and not m.is_boxes:
            P.cliff(m, k)
        elif name == "storm_grass":
            T = m.P[m.I].astype(float); P.tris("curls", m, np.arange(m.nt), np.stack([T[..., 0], T[..., 2] + T[..., 1]], -1) / 12, rgb("#fff2c8"))
        elif name == "teal_iron_metal" and ext.max() > 4 and any(np.linalg.norm(m.center() - b) < 7 for b in boards) and np.sort(ext)[0] < .8:
            P.steps(m, "#1d1b52", K, "#1d1b52")                                                 # the scoreboards stay dark: the game writes on them
        elif name == "flagstone_stone" and 70 < ext[0] < 72 and ext[1] < 1:
            P.body(P.plaza(m), name, k)
        else:
            P.body(m, name, k)
    P.pictures(eyes); P.flush(c, flat); print("  repainted: %d parts of the old builder" % nk); return P


def plain(s):
    """Materials that nobody sees any more lose their pictures; the names stay (the game picks footsteps and bullet marks by name)."""
    seen = {it.mat for it in s.items if it.visible}
    for k, m in enumerate(s.mats):
        if k not in seen:
            s.mats[k] = mf.Material(name=m.name, tint=(.5, .5, .5, 1), roughness=.9, metallic=0.0)
