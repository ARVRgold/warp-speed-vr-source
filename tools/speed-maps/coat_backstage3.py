#!/usr/bin/env python3
"""BACKSTAGE's rooms: INSIDE THE ANIMAL. Runs coat_backstage2.py (hall and mouth stage stay as they are) and prints everything behind them from one page
(coat_backstage3_art.py):

  west   a green gullet with seven dressing rooms: every mirror stares back, every costume rack has somebody hanging in it
  east   the orange guts, a workshop where spare parts are built: ear, foot, mouth, a hand, an eye
  below  the red stomach: things that were swallowed float in the acid
  stage  a teal mouth with molars; above it the fly tower is a violet ribcage with catwalks of piano keys and a heart that listens to music
  a pink tongue lies along both corridors and turns off where a door leads to the hall; the food on the walls marches the same way; red lips are a door to the hall

Boxes, collision, spawns and loot stay (coatkit_c.only_added and compare_play.py prove it). The page takes the place of seven materials.
  coat_backstage3.py [--dry]"""
import hashlib
import math
import sys

import numpy as np

import coat_backstage2 as c2
import coat_backstage3_art as art3
import coat_relay3 as r3
import coat_rooms

cb = c2.cb; G, s, mf, MAT, rgb, unit, UP = cb.G, cb.s, cb.mf, cb.MAT, cb.rgb, cb.unit, cb.UP; ck = cb.ck
HZ1, FZ0, TZ1, STAGE_Y, TRAP_Y = (G[k] for k in ("HZ1", "FZ0", "TZ1", "STAGE_Y", "TRAP_Y")); X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
cb.BUDGET = 146000                                 # what the big rectangles save goes into finer edges of light, and some of it stays saved
WALLS = ("print", "bricks", "plaster", "brick"); HID = {}; SEEN = {}; WHERE = [""]; MODE = []
ROOMS = [(-46.0, -38.5), (-20.5, -13.0), (5.5, 13.0), (13.0, 20.5), (20.5, 28.5), (28.5, 37.0), (37.0, 45.5)]          # dressing rooms: diva, yeti, magician, clown, nobody, gorgon, vampire
HUE = [(1.0, 0.92, 0.80), (0.86, 0.96, 1.0), (0.96, 0.92, 1.0), (1.0, 0.94, 0.94), (0.95, 0.90, 1.0), (0.90, 1.0, 0.92), (1.0, 0.88, 0.92)]

#            the lamps of a room are nearly white now: the walls bring the color
for _k, _c in dict(west="#eeffc4", east="#ffe0b0", trap="#ffb898", stage="#c8f5e0", loft="#c2b0ff").items():
    c2.AREAS[_k] = (*c2.AREAS[_k][:2], _c)


# ================================================================================================= materials
def paint_materials(first=cb.paint_materials):
    first(); cm = G["custom_mat"]; C = G["CUSTOM"]; rev = hashlib.sha1(open(art3.__file__, "rb").read()).hexdigest()[:10]

    def bs4_page(size=2048, rev="", **_):
        return G["tg"].out(art3.page(), None, 0.88)
    C["bs4_page"] = bs4_page; G["tg"].GENERATORS.update(C); MAT["page"] = cm("room_prints_paper", "bs4_page", 1.0, size=2048, normal=0.0, params=dict(rev=rev))
    MAT["gilt0"] = MAT["gilt"]; MAT["print"] = cm("circus_wall_plaster", "bs3_plaster", 8.0, size=512, normal=0.0, params=dict(rev=1))


c2.FLAT = tuple(k for k in c2.FLAT if k not in ("bricks", "marble", "lino")) + ("page",)


# ================================================================================================= flat pieces from the page
def patch(P, n, uv, tint=1.0):
    """One convex outline with its place on the page."""
    P = np.asarray(P, float); m = r3.mesh(P, [(0, i, i + 1) for i in range(1, len(P) - 1)], n, uv); m.C[:, :3] = np.float32(np.ones(3) * np.asarray(tint, float)); m.tags = None; return m


def quad(c, n, up, w, h, name, a=(0, 1), b=(0, 1), tint=1.0, nu=1, nv=1):
    """A flat piece: middle c, looking along n, up. a, b: which part of the picture, from the viewer's left to right and from below to above."""
    c, n, up = (np.asarray(q, float) for q in (c, n, up)); r = np.cross(n, up); u, v = np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1); U, V = np.meshgrid(u, v, indexing="ij"); U, V = U.ravel(), V.ravel()
    P = c + np.outer((U - 0.5) * w, r) + np.outer((V - 0.5) * h, up); I = [t for i in range(nu) for j in range(nv) for k in [i * (nv + 1) + j] for t in ((k, k + nv + 1, k + nv + 2), (k, k + nv + 2, k + 1))]
    m = r3.mesh(P, I, n, art3.uv(name, a[0] + U * (a[1] - a[0]), b[0] + V * (b[1] - b[0]))); m.C[:, :3] = np.float32(np.ones(3) * np.asarray(tint, float)); m.tags = None; return m


def lay(ms):
    G["B"]("page", mf.concat(ms))


def boxed(c, R, h, front=None, right=None, back=None, left=None, top=None, under=None, tint=1.0):
    """The faces of a box as pictures. Every face: a name, or (name, a, b)."""
    c, R, h = (np.asarray(q, float) for q in (c, R, h)); out = []; x, y, z = R.T
    for q, n, up, w, t, d in ((front, z, y, h[0], h[1], h[2]), (back, -z, y, h[0], h[1], h[2]), (right, x, y, h[2], h[1], h[0]), (left, -x, y, h[2], h[1], h[0]), (top, y, z, h[0], h[2], h[1]), (under, -y, z, h[0], h[2], h[1])):
        if q:
            q = q if isinstance(q, tuple) else (q,); out.append(quad(c + n * d, n, up, 2 * w, 2 * t, *q, tint=tint))
    return out


def frame(x, y, z, yaw):
    return (G["translate"](x, y, z) @ G["rot_y"](yaw))[:3, :3]


def hide(mat, m):
    """The solid stays exactly what and where it was; only its paint is gone."""
    HID.setdefault(mat, []).append(m)


# ================================================================================================= what the old builder puts into the rooms
def hook(first=cb.hook):
    o0 = {k: G[k] for k in ("decal", "puddle", "deck", "arch_neon")}; T = lambda *q: G["translate"](*q)                                            # noqa: E731

    def decal(center, normal, size, cell, *a, **q):
        """The colored posters of the first coat are gone: outside and in the hall the photocopied giants hang there, in the rooms the walls speak."""
        w = WHERE[-1]; SEEN["decal"] = SEEN.get("decal", 0) + 1
        if w in ("build_west_strip", "build_east_strip") or size < 0.1:
            return
        big = size > 12; c = np.asarray(center, float); wide = min(size * (0.80 if big else 0.84), 12.0); cb.paste(cb.panel(c, unit(np.asarray(normal, float)), wide, cb.art.CELLS[(SEEN["decal"] * 3) % 10], lift=0.06, spill=0), big)

    def puddle(x, y, z, rx, rz, seed=0):
        if WHERE[-1] == "build_street_art":
            return o0["puddle"](x, y, z, rx, rz, seed)
    G["decal"], G["puddle"] = decal, puddle; first()
    names = [k for k in G if k.startswith("build_") and callable(G[k])]; o = {k: G[k] for k in names + ["B", "lamp", "bulb", "flush", "big_hand", "big_eye"]}

    def named(k):
        def f(*a, **q):
            WHERE.append(k); r = o[k](*a, **q); WHERE.pop(); return r
        return f
    for k in names + ["big_hand", "big_eye"]:
        G[k] = named(k)

    def crate(x, y, z, sx, sy, sz, yaw=0.0, tint=(0.75, 0.62, 0.48), mat="boards", edge=True):
        if mat != "boards":
            return o_crate(x, y, z, sx, sy, sz, yaw, tint, mat, edge)
        SEEN["case"] = k = SEEN.get("case", 0) + 1; M = T(x, y, z) @ G["rot_y"](yaw); hide("boards", mf.box(sx, sy, sz).transform(M)); q = "case_" + "abc"[k % 3]; lay(boxed((x, y + sy / 2, z), M[:3, :3], (sx / 2, sy / 2, sz / 2), q, q, q, q, "case_top"))

    def table(x, y, z, yaw=0.0):
        """A low road case with a mouth all round; its lid is pale, so that dark guns read against it."""
        SEEN["table"] = k = SEEN.get("table", 0) + 1; M = T(x, y, z) @ G["rot_y"](yaw); R = M[:3, :3]; q = "low_" + "ab"[k % 2]; hide("iron", mf.box(2.7, 0.54, 2.7).transform(M)); hide("concrete", mf.box(2.5, 0.08, 2.5).move(0, 0.54, 0).transform(M))
        lay(boxed((x, y + 0.27, z), R, (1.35, 0.27, 1.35), q, q, q, q, "c_dark") + boxed((x, y + 0.58, z), R, (1.25, 0.04, 1.25), "c_ink", "c_ink", "c_ink", "c_ink", "case_top")); s.loot((x, y + 0.68, z)); G["KEEP"].append((x, y, z, 2.4))

    def deck(x0, x1, y, z0, z1, *a, **q):
        MODE.append((x0, x1, y, z0, z1)); o0["deck"](x0, x1, y, z0, z1, *a, **q); MODE.pop()

    def arch_neon(x, z, w, h, color, *a, **q):
        return o0["arch_neon"](x, z, w, h, "#ffd02e" if x > 0 else color, *a, **q)
    o_crate = G["crate"]; G["crate"], G["table"], G["deck"], G["arch_neon"] = crate, table, deck, arch_neon

    def B(mat, mesh, tint=None, collide=None):
        w = WHERE[-1]
        if mesh is None or mesh.nt == 0 or not isinstance(mat, str):
            return o["B"](mat, mesh, tint, collide)
        ob = (mesh.tags or {}).get("obbs"); ob = ob[0] if ob is not None and len(ob) == 1 else None; ext = np.ptp(mesh.P.astype(float), axis=0)
        if MODE and mat == "boards":                                          # a catwalk of piano keys
            x0, x1, y, z0, z1 = MODE[-1]; hide(mat, mesh); long_x = x1 - x0 > z1 - z0; L, D = (x1 - x0, z1 - z0) if long_x else (z1 - z0, x1 - x0); n = max(1, int(round(L / 4.4))); out = []; along = X if long_x else Z
            for k in range(n):
                c = np.array([(x0 + x1) / 2, y, (z0 + z1) / 2]) + along * ((k + 0.5) / n - 0.5) * L; out += [quad(c, UP, along, D, L / n, "keys"), quad(c - UP * 0.35, -UP, along, D, L / n, "keys", tint=(0.52, 0.44, 0.60))]
            return lay(out + boxed(((x0 + x1) / 2, y - 0.175, (z0 + z1) / 2), np.eye(3), ((x1 - x0) / 2, 0.175, (z1 - z0) / 2), "c_ink", "c_ink", "c_ink", "c_ink"))
        if w == "build_stage_art":
            if mat == "iron" and collide == "box" and ob is not None and abs(mesh.nt - 12) < 1 and np.allclose(sorted(2 * np.asarray(ob[2])), (1.3, 1.5, 2.6), atol=0.02):          # loudspeakers
                SEEN["amp"] = k = SEEN.get("amp", 0) + 1; hide(mat, mesh); return lay(boxed(*ob, "amp_" + "ab"[k % 2], "c_dark", "c_dark", "c_dark", "c_dark"))
            if (mat == "iron" and mesh.nt in (10, 14) and collide is None and ext[1] < 1.02 and mesh.P[:, 2].min() > 45) or (mat == "gilt" and mesh.nt == 12):                 # their cones
                return
            if mat == "boards" and ob is not None:                             # the drum riser
                hide(mat, mesh); return lay(boxed(*ob, "low_b", "low_a", "low_b", "low_a", ("shop_a",)))
        if w == "build_east_strip" and mat == "plaster" and collide == "box" and ob is not None:                 # the spare parts lean against the wall
            SEEN["part"] = k = SEEN.get("part", 0) + 1; hide(mat, mesh); c, R, h = ob; n = R[:, 2]; second = k % 2 == 0; name = ("nose", "ear", "mouth", "foot", "ear", "mouth")[k - 1]; c = np.asarray(c, float) + n * (0.25 if second else 0.0)
            return lay(boxed(c, R, h, name, "c_wood", "c_wood", "c_wood", "c_wood"))
        if w in ("big_hand", "big_eye") and mat == "plaster":                 # skin with ink dots; the eye is red from the dust
            nail = collide is None; p = mesh.P.astype(float); q = (p - p.min(0)) / np.maximum(np.ptp(p, axis=0), 1e-6); mesh.UV = np.float32(art3.uv("ball" if w == "big_eye" else "c_hot" if nail else "skin", q[:, 2], q[:, 1])); mesh.C[:, :3] = 1.0; mesh.tags = None; return o["B"]("page", mesh, None, collide)
        if w == "build_west_strip":
            if mat == "plaster" and collide == "box":                         # walls between the dressing rooms
                hide(mat, mesh); c, R, h = ob; z = float(c[2]); f = [k for k, (a, b) in enumerate(ROOMS) if abs(a - z) < 0.3]; b_ = [k for k, (a, b) in enumerate(ROOMS) if abs(b - z) < 0.3]; out = [quad(c + X * h[0], X, UP, 2 * h[2], 2 * h[1], "c_hot")]
                for n, k in ((Z, f), (-Z, b_)):
                    if k:
                        out += [quad(c + n * h[2] + X * i * h[0] / 2 + UP * j * h[1] / 2, n, UP, h[0], h[1], "p%d" % k[0], tint=HUE[k[0]]) for i in (-1, 1) for j in (-1, 1)]
                    else:
                        out += [quad(c + n * h[2], n, UP, 2 * h[0], 2 * h[1], "fold", (0, 1), (0, 0.79))]
                return lay(out)
            if mat == "iron" and collide is None and np.allclose(ext, (0.12, 2.2, 3.4), atol=0.03):               # a mirror that stares back
                SEEN["mirror"] = k = SEEN.get("mirror", 0) + 1; c = mesh.P.astype(float); c = (c.min(0) + c.max(0)) / 2 + X * 0.07; return lay([quad(c - X * 0.03, X, UP, 3.62, 2.42, "c_ink"), quad(c, X, UP, 3.4, 2.2, "m%d" % (k - 1), tint=1.12)])
            if mat == "velvet" and collide is None and mesh.nt > 12:           # a costume: all eight are one picture now, and somebody is still in there
                SEEN["dress"] = k = SEEN.get("dress", 0) + 1
                if k % 8 == 1:
                    r = k // 8; z1 = ROOMS[r][1] - 0.9; c = np.array([-51.18, STAGE_Y + 1.27, z1]); q = "rack_" + "ab"[r % 2]; hang = [quad(c - Z * 0.24, -Z, UP, 3.9, 2.1, q), quad(c + Z * 0.10, Z, UP, 3.9, 2.1, "c_dark"), quad(c + X * 1.95 - Z * 0.07, X, UP, 0.34, 2.1, "rack_b", (0.80, 0.97)), quad(c - Z * 0.07 + UP * 1.05, UP, Z, 3.9, 0.34, "c_dark")]
                    lay(hang)
                return
            if mat == "velvet" and ob is not None:                            # the sofa is a mouth, too
                c, R, h = ob
                if collide == "box":
                    hide(mat, mesh)
                    if h[1] < 0.4:
                        return lay(boxed(c, R, h, ("sofa", (0, 1), (0, 0.414)), None, "c_hot", None, ("c_pink",)))
                    return lay([quad(c + Z * h[2] + UP * 0.22, Z, UP, 2 * h[0], 0.86, "sofa", (0, 1), (0.414, 1.0))] + boxed(c, R, h, None, "c_hot", "c_hot", "c_hot", "c_hot"))
                return lay(boxed(c, R, h, "c_hot", "c_red", "c_hot", "c_red", "c_pink"))
        return o["B"](mat, mesh, tint, collide)
    G["B"] = B

    def lamp(pos, color, power, *a, **q):
        if WHERE[-1] == "build_west_strip" and isinstance(color, str) and color == G["HOT"] and pos[0] < -52:                                                  # the bulbs round the mirrors
            color, power = "#fff0d0", power * 1.55
        return o["lamp"](pos, color, power, *a, **q)
    G["lamp"] = lamp

    def flush():
        for mat, ms in HID.items():
            s.add(mf.concat(ms), MAT[mat], collide="box", visible=False, shadows=False)
        HID.clear(); o["flush"]()
    G["flush"] = flush; light = G["FILL"]

    def fill(p, n):
        """A little more light in the corridors and below, so that nobody waits there unseen."""
        ax = np.abs(p[:, 0]); strip = (ax > 25.9) & (ax < 54.5) & (p[:, 1] > 1.9) & (p[:, 1] < 12.6) & (p[:, 2] > FZ0) & (p[:, 2] < TZ1); inner = strip & ~((ax < 30.2) & (p[:, 2] < -50)); trap = (ax < 45) & (p[:, 1] < 1.6) & (p[:, 2] > -2.1) & (p[:, 2] < TZ1 + 0.1)
        return light(p, n) + np.where(inner[:, None], np.array([0.115, 0.115, 0.110]), 0.0) + np.where(trap[:, None], np.array([0.085, 0.060, 0.070]), 0.0)
    G["FILL"] = fill


# ================================================================================================= printing on the walls
class Paint(object):
    """Lifts the drawn faces of one plane (their colliders stay) and gives it back as few big rectangles, every one a picture."""
    def __init__(self):
        self.S = r3.Scene(dict(s=s, MAT=MAT)); self.page, self.old, self.n = [], {}, [0, 0]

    def lift(self, keys, test):
        R = []
        for it in self.S.items(*keys):
            m = it.mesh; c = m.P[m.I].astype(float).mean(1); f = r3.cross(m) * r3.W3; f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9); k = test(c, f)
            if k.any():
                q = self.S.take(it, k); R.append(np.concatenate([q.P[q.I], q.N[q.I], q.UV[q.I], q.C[q.I]], 2).astype(float))
        T = np.concatenate(R) if R else np.zeros((0, 3, 12)); self.n[0] += len(T); return T

    def plane(self, n, at, lo, hi, cells, up=UP, keys=WALLS, tol=0.04, place=None, extra=(), T=None):
        """All faces that look along n in the plane at n: at (place = at * |n|) between lo and hi (world). cells: dicts
        u=(u0, u1), v=(v0, v1) in world coordinates along the viewer's right and up; pic; a, b: part of the picture; tint; up: another way up; mat: an old material instead."""
        n, up = np.asarray(n, float), np.asarray(up, float); ax = int(np.argmax(np.abs(n))); r = np.cross(n, up); iu, iv = int(np.argmax(np.abs(r))), int(np.argmax(np.abs(up)))
        if T is None:
            lo, hi = np.asarray(lo, float), np.asarray(hi, float)
            T = self.lift(keys, lambda c, f: (f @ n > 0.99) & (np.abs(c[:, ax] - at) < tol) & (c >= lo - 1e-3).all(1) & (c <= hi + 1e-3).all(1))
        if not len(T) and not len(extra):
            return
        at_ = float(np.median(T[:, :, ax])) if len(T) else at; T = T.copy(); T[:, :, 6:8] = 0; T[:, :, ax] = at_; polys = coat_rooms.join(T, T[:, :, [iu, iv]].copy(), True) if len(T) else []; rects, odd = [tuple(q) for q in extra], []
        for p in polys:
            p = np.asarray(p); q = p[:, 12:]; e = np.abs(np.roll(q, -1, 0) - q)
            if len(q) == 4 and (e.min(1) < 2e-3).all():
                rects.append((*q.min(0), *q.max(0)))
            else:
                odd.append(q)
        if place is None:
            def place(u, v):
                P = np.zeros((len(u), 3)); P[:, ax] = at_; P[:, iu] = u; P[:, iv] = v; return P
        R = np.array(rects, float).reshape(-1, 4); snap = lambda q: np.unique(np.round(q, 3))                                                         # noqa: E731
        us = snap(np.concatenate([R[:, [0, 2]].ravel(), [x for c in cells for x in c["u"]]])); vs = snap(np.concatenate([R[:, [1, 3]].ravel(), [x for c in cells for x in c["v"]]])); occ = np.zeros((len(us) - 1, len(vs) - 1), bool); find = lambda g, x: int(np.argmin(np.abs(g - x)))       # noqa: E731
        for a, b, c, d in R:
            occ[find(us, a):find(us, c), find(vs, b):find(vs, d)] = True
        for c in cells:
            i0, i1, j0, j1 = find(us, c["u"][0]), find(us, c["u"][1]), find(vs, c["v"][0]), find(vs, c["v"][1]); f = occ[i0:i1, j0:j1].copy()
            while f.any():                                                  # the biggest rectangle first
                best = (0,)
                for i in range(f.shape[0]):
                    for j in range(f.shape[1]):
                        if not f[i, j]:
                            continue
                        w = f.shape[0]
                        for jj in range(j, f.shape[1]):
                            if not f[i, jj]:
                                break
                            k = i
                            while k < w and f[k, jj]:
                                k += 1
                            w = k; size = (us[i0 + w] - us[i0 + i]) * (vs[j0 + jj + 1] - vs[j0 + j])
                            if size > best[0]:
                                best = (size, i, w, j, jj + 1)
                _, i, k, j, m = best; f[i:k, j:m] = False; a, b, c_, d = us[i0 + i], vs[j0 + j], us[i0 + k], vs[j0 + m]
                self.piece(np.array([(a, b), (c_, b), (c_, d), (a, d)]), c, n, up, iu, iv, place)
            for q in odd:                                                    # what the fire has torn: cut along the picture's edge
                p = q
                for ia, x, sg in ((0, c["u"][0], -1), (0, c["u"][1], 1), (1, c["v"][0], -1), (1, c["v"][1], 1)):
                    if len(p) > 2 and (sg * p[:, ia] > sg * x + 1e-6).any():
                        p = np.array(coat_rooms.Print.cut(list(p), *((sg, 0) if ia == 0 else (0, sg)), sg * x)).reshape(-1, 2)
                if len(p) > 2 and abs(((p[1:-1] - p[0])[:, 0] * (p[2:] - p[0])[:, 1] - (p[1:-1] - p[0])[:, 1] * (p[2:] - p[0])[:, 0]).sum()) > 1e-3:
                    self.piece(p, c, n, up, iu, iv, place)

    def piece(self, q, c, n, up, iu, iv, place):
        P = place(q[:, 0], q[:, 1]); tint = c.get("tint", 1.0); tint = tint(P) if callable(tint) else tint
        if n is not None and place.__code__.co_name != "place":
            e = np.cross(P[1] - P[0], P[2] - P[0]); e /= np.linalg.norm(e); n = e if e @ n > 0 else -e
        if "mat" in c:
            m = r3.mesh(P, [(0, i, i + 1) for i in range(1, len(P) - 1)], n, q); m.C[:, :3] = np.float32(np.ones(3) * tint); self.old.setdefault(c["mat"], []).append(m); return
        w = np.asarray(c.get("up", up), float); r = np.cross(np.sign(n) * (np.abs(n) > 0.7), w); f = lambda ax_: (q[:, 0] - c["u"][0]) / (c["u"][1] - c["u"][0]) if ax_ == iu else (q[:, 1] - c["v"][0]) / (c["v"][1] - c["v"][0])       # noqa: E731
        ka, kb = int(np.argmax(np.abs(r))), int(np.argmax(np.abs(w))); a, b = f(ka), f(kb); a, b = a if r[ka] > 0 else 1 - a, b if w[kb] > 0 else 1 - b; (a0, a1), (b0, b1) = c.get("a", (0, 1)), c.get("b", (0, 1))
        self.page.append(patch(P, n, art3.uv(c["pic"], np.clip(a0 + a * (a1 - a0), 0, 1), np.clip(b0 + b * (b1 - b0), 0, 1)), tint))

    def done(self, what):
        for key, ms in [("page", self.page)] + list(self.old.items()):
            if ms:
                m = r3.weld(mf.concat(ms)); m.tags = None; self.n[1] += m.nt; s.add(m, MAT[key], collide=None, shadows=False, hung=True); G["SHELL"].add(id(s.items[-1]))
        print("  %-18s %5d triangles instead of %d" % (what, self.n[1], self.n[0])); self.page, self.old, self.n = [], {}, [0, 0]


def even(lo, hi, w):
    k = max(1, int(round((hi - lo) / w))); return np.linspace(lo, hi, k + 1)


def pairs(lo, hi, first=0):
    """Columns for the two food ribbons, which are not equally long: (from, to, which)."""
    L = hi - lo; best = min(range(1, 24), key=lambda k: abs(sum((7.8, 6.3)[(i + first) % 2] for i in range(k)) / L - 1)); w = np.array([(7.8, 6.3)[(i + first) % 2] for i in range(best)]); e = lo + np.concatenate([[0], np.cumsum(w)]) * L / w.sum()
    return [(e[i], e[i + 1], (i + first) % 2) for i in range(best)]


def cell(u, v, pic, a=(0, 1), b=(0, 1), tint=1.0, **k):
    return dict(u=(float(min(u)), float(max(u))), v=(float(min(v)), float(max(v))), pic=pic, a=a, b=b, tint=tint, **k)


def gullet(p, n, at, lo, hi, main, toward=None, y0=2.0, high=None, extra=(), first=0, keep=False, T=None):
    """A corridor wall between lo and hi: folds, the parade of food at eye level that walks `toward` a door, a row of teeth under the ceiling."""
    n = np.asarray(n, float); ax = int(np.argmax(np.abs(n))); r = np.cross(n, UP); iu = int(np.argmax(np.abs(r))); cells = []; k = lambda a, b: ((a - 2.0) / 9.4, (b - 2.0) / 9.4)                                             # noqa: E731
    for a, b, w in pairs(lo, hi, first):
        go = toward((a + b) / 2) if toward else 0
        if go:
            cells += [cell((a, b), (y0, 4.4), main, b=k(y0, 4.4)), cell((a, b), (4.4, 6.0), "ribbon_" + "ab"[w], (0, 1) if go * r[iu] > 0 else (1, 0), tint=1.05), cell((a, b), (6.0, 11.4), high or main, b=(0, 1) if high else k(6.0, 11.4))]
        else:
            cells += [cell((a, b), (y0, 11.4), main, b=k(y0, 11.4))]
        cells.append(cell((a, b), (11.4, 12.4), "gum"))
    if abs(at) == 36.0 and hi > 15:                                          # the end of the thick wall behind the stage looks out over the roof
        cells.append(dict(u=(12.0, 16.0), v=(12.4, 18.0), mat="plaster", tint=(0.34, 0.28, 0.36)))
    if keep:                                                                 # over the roof the old plaster stays
        cells.append(dict(u=(lo, hi), v=(12.4, 14.2), mat="plaster", tint=(0.46, 0.38, 0.42)))
    a, b = np.full(3, -99.0), np.full(3, 99.0); a[iu], b[iu], a[1], b[1] = lo, hi, -0.3, 14.2 if keep else 13.05; p.plane(n, at, a, b, cells, extra=extra, T=T)


def corridors(p):
    for sx, main, sky, floor in ((-1, "fold", "roof_w", "wet"), (1, "guts", "roof_e", None)):
        inn, out = np.array([sx, 0, 0.0]), np.array([-sx, 0, 0.0]); hall = lambda z: 1 if z < -7 else -1                                                                                                                                     # noqa: E731
        gullet(p, inn, sx * 36.0, -50.0, -12.0, main, hall); gullet(p, inn, sx * 36.0, -12.0, -2.0, main); gullet(p, inn, sx * 36.0, -2.0, 16.0, main, hall)                                  # the hall's side
        gullet(p, inn, sx * 26.0, 16.0, 20.0, main, None, first=1); gullet(p, inn, sx * 26.0, 20.0, 31.0, main); gullet(p, inn, sx * 26.0, 31.0, TZ1, main, lambda z: -1, high="choir" if sx < 0 else None)
        gullet(p, inn, sx * 30.7, FZ0, -50.0, main, lambda z: 1); gullet(p, -Z, -50.0, min(sx * 30.0, sx * 36.0), max(sx * 30.0, sx * 36.0), main)
        m = [cell((sx * 26.0, sx * 36.0), (2.0, 11.4), "choir" if sx < 0 else "guts", b=(0, 1)), cell((sx * 26.0, sx * 36.0), (11.4, 12.4), "gum")]                                      # the wall one sees coming from the wings
        if sx > 0:
            m = [cell((26.0, 31.2), (2.0, 11.4), "guts"), cell((31.2, 36.0), (2.0, 11.4), "guts"), cell((26.0, 36.0), (11.4, 12.4), "gum")]
        else:
            m = [cell((-36.0, -26.0), (2.0, 4.4), "fold", b=(0, 0.255))] + [cell((x, x + 5.0), (4.4, 11.4), "choir") for x in (-36.0, -31.0)] + m[1:]
        m.append(dict(u=(min(sx * 26.0, sx * 36.0), max(sx * 26.0, sx * 36.0)), v=(12.4, 13.7), mat="plaster", tint=(0.34, 0.28, 0.36)))          # over the roof
        p.plane(Z, 16.0, (min(sx * 26.0, sx * 36.0), -0.3, -99), (max(sx * 26.0, sx * 36.0), 13.1, 99), m)
        for n, z in ((-Z, 55.3), (Z, -74.3)):
            lo, hi = (26.0, 55.0) if z > 0 else (30.0, 55.0); gullet(p, n, z, min(sx * lo, sx * hi), max(sx * lo, sx * hi), main, keep=True)
        if sx > 0:
            gullet(p, out, 54.3, FZ0, TZ1, main, keep=True)
        else:                                                                # outer wall in the west: folds and seven rooms
            edge = FZ0; T = p.lift(WALLS, lambda c, f: (f @ out > 0.99) & (np.abs(c[:, 0] + 54.3) < 0.04) & (c[:, 1] < 14.2))                # all of it at once: the old squares do not end where the rooms do
            for k, (a, b) in enumerate(ROOMS):
                if a > edge + 0.1:
                    gullet(p, out, -54.3, edge, a, main, keep=True, T=T)
                x = np.linspace(a, b, 3); c = [cell((x[i], x[i + 1]), (2.0 + 3.7 * j, 5.7 + 3.7 * j), "p%d" % k, tint=HUE[k]) for i in range(2) for j in range(2)] + [cell((a, b), (9.4, 11.4), main, b=(0.787, 1.0)), cell((a, b), (11.4, 12.4), "gum"), dict(u=(a, b), v=(12.4, 14.2), mat="plaster", tint=(0.46, 0.38, 0.42))]
                p.plane(out, -54.3, None, None, c, T=T); edge = b
            gullet(p, out, -54.3, edge, TZ1, main, keep=True, T=T)
        # rings overhead
        xs = [26.0, 31.0, 36.0, 42.1, 48.2, 55.0]; zs = np.concatenate([even(FZ0, 16.0, 3.8), even(16.0, TZ1, 3.8)[1:]]); T = p.lift(WALLS, lambda c, f: (f[:, 1] < -0.9999) & (np.abs(c[:, 1] - 12.4) < 0.04) & (c[:, 0] * sx > 25.9) & ((c[:, 0] * sx > 35.9) | (c[:, 2] > 15.9) | (c[:, 2] < -49.9))); p.plane(-UP, 12.4, None, None, [cell((sx * xs[i], sx * xs[i + 1]), (zs[j], zs[j + 1]), sky) for i in range(5) for j in range(len(zs) - 1) if i > 1 or zs[j] > 15.9 or zs[j] < -49], up=Z, T=T)
        ground(p, sx)
    p.done("corridors")


def ground(p, sx):
    """The tongue: along the corridor, a fork at every door to the hall."""
    e = "_e" if sx > 0 else ""; turn = (0, 1) if sx < 0 else (1, 0); cells = []; way = 0.96; X_ = lambda a, b: (sx * a, sx * b)                                                                               # noqa: E731
    ends = (-66.0, 47.6) if sx < 0 else (-66.0, 36.0); stops = [(ends[0], -12.05), (-1.95, 20.45), (30.55, ends[1])]
    for a, b in stops:
        z = even(a, b, 6.75); cells += [cell(X_(39, 45), (z[i], z[i + 1]), "tongue" + e, turn, tint=way) for i in range(len(z) - 1)]
    for z in (-7.0, 25.5):
        cells.append(cell(X_(36, 45), (z - 5.05, z + 5.05), "fork" + e, turn, tint=way))
    x = (26.0, 31.0, 36.0); cells += [cell(X_(x[i], x[i + 1]), (22.13, 28.87), "tongue" + e, tint=way, up=X) for i in range(2)]
    cells += [cell(X_(39, 45), (ends[0] - 3.4, ends[0]), "tip" + e, turn, tint=way, up=-Z), cell(X_(39, 45), (ends[1], ends[1] + 3.4), "tip" + e, turn, tint=way)]
    busy = [(min(c["u"]), max(c["u"]), *c["v"]) for c in cells]; r = np.random.default_rng(12); zs = sorted({FZ0, TZ1, *(round(v, 3) for b in busy for v in b[2:])}); xs = [26.0, 31.0, 36.0, 39.0, 45.0, 50.0, 55.0] if sx > 0 else [26.0, 31.0, 36.0, 39.0, 45.0, 50.0, 55.0]
    lines = [np.concatenate([even(a, b, 4.2)[:-1] for a, b in zip(zs[:-1], zs[1:]) if b - a > 0.01] + [[TZ1]])][0]                          # calm ground beside it, on the same lines
    for i in range(len(xs) - 1):
        for a, b in zip(lines[:-1], lines[1:]):
            u, m = sorted(X_(xs[i], xs[i + 1])), (a + b) / 2; c = (u[0] + u[1]) / 2
            if any(q[0] - 1e-3 < c < q[1] + 1e-3 and q[2] < m < q[3] for q in busy):
                continue
            cells.append(cell(u, (a, b), "wet" if sx < 0 else "shop_" + str(r.choice(["a", "a", "a", "b", "c"])), tint=0.92))
    p.plane(UP, STAGE_Y, (-60 if sx < 0 else 25.5, 1, FZ0 - 1), (-25.5 if sx < 0 else 60, 3, TZ1 + 1), cells, up=Z, keys=("lino",))


def below(p):
    """The stomach: pit, trap room, ramp."""
    def wall(n, at, lo, hi, top, parade=0):
        n = np.asarray(n, float); r = np.cross(n, UP); iu = int(np.argmax(np.abs(r))); cells = []; k = lambda a: (a + 5.33) / 6.83                                                                                               # noqa: E731
        for i, (a, b) in enumerate(zip(even(lo, hi, 6.6)[:-1], even(lo, hi, 6.6)[1:])):
            cells.append(cell((a, b), (TRAP_Y, -5.33), "acid"))
            if parade:
                cells += [cell((a, b), (-5.33, -4.6), "stomach", b=(k(-5.33), k(-4.6))), cell((a, b), (-4.6, -3.0), "ribbon_" + "ab"[i % 2], (0, 1) if parade * r[iu] > 0 else (1, 0), tint=1.05), cell((a, b), (-3.0, top), "stomach", b=(k(-3.0), k(top)))]
            else:
                cells.append(cell((a, b), (-5.33, top), "stomach", b=(0, k(top))))
        a, b = np.full(3, -99.0), np.full(3, 99.0); a[iu], b[iu], a[1], b[1] = lo - (abs(lo) == 25), hi + (abs(hi) == 25), TRAP_Y - 1.2, 1.95; p.plane(n, at, a, b, cells)              # the old squares reach into the corner
    for sx in (-1, 1):
        wall((-sx, 0, 0), sx * 25.0, 16.0, TZ1, 1.5, -1); wall((-sx, 0, 0), sx * 15.0, -2.0, 16.0, 1.5); wall(Z, 16.0, min(sx * 15.0, sx * 25.0), max(sx * 15.0, sx * 25.0), 1.5)
    wall(Z, -2.0, -15.0, 15.0, 0.0); wall(-Z, TZ1, -25.0, 25.0, 1.5)
    r = np.random.default_rng(3); xs, zs = even(-25.0, 25.0, 4.2), np.concatenate([even(-2.0, 16.0, 4.2)[:-1], even(16.0, TZ1, 4.2)]); p.plane(UP, TRAP_Y, (-26, -9, -3), (26, -7, TZ1 + 1), [cell((xs[i], xs[i + 1]), (zs[j], zs[j + 1]), "belly_" + str(r.choice(["a", "a", "a", "b", "c"]))) for i in range(len(xs) - 1) for j in range(len(zs) - 1)], up=Z, keys=("lino",))
    # the ramp: a tongue that comes up from below
    T = p.lift(("boards",), lambda c, f: (c[:, 0] > 25) & (c[:, 0] < 45) & (c[:, 2] > 40) & (c[:, 2] < 50) & (c[:, 1] < 2.0) & (f[:, 1] > 0.5)); xs = [27.0, 33.0, 39.0, 45.0]
    if len(T):
        flat = np.abs(T[:, :, 1].max(1) - TRAP_Y) < 1e-2; lift = float(np.median(T[flat][:, :, 1])) - TRAP_Y if flat.any() else 0.0

        def slope(u, v):
            return np.stack([u, TRAP_Y + lift + np.maximum(u - 27.0, 0) * 10.0 / 18.0, v], 1)
        side = [cell((xs[i], xs[i + 1]), z, "shop_a", (0, 0.62), tint=0.9, up=X) for i in range(3) for z in ((40, 42), (48, 50))]; p.plane(UP, 0, (0, 0, 0), (0, 0, 0), side + [cell((xs[i], xs[i + 1]), (42, 48), "tongue_e", up=X) for i in range(3)] + [cell((25, 27), (42, 48), "tip_e", up=-X), cell((25, 27), (40, 42), "shop_a", tint=0.9), cell((25, 27), (48, 50), "shop_a", tint=0.9)], up=Z, T=T, place=slope)
    for n, z in ((Z, 40.0), (-Z, 50.0)):
        x = even(25.0, 45.0, 5.0); p.plane(n, z, (24.9, TRAP_Y - 0.1, 0), (45.1, 2.1, 99), [cell((x[i], x[i + 1]), v, "stomach", b=b) for i in range(4) for v, b in (((-8, -4.8), (0.53, 1)), ((-4.8, 2.0), (0, 1)))])
    p.plane(-UP, 0.0, (24.9, -0.1, 39.9), (29.1, 0.1, 50.1), [cell((25, 29), (40, 45), "stomach", up=X), cell((25, 29), (45, 50), "stomach", up=X)], up=Z); p.plane(X, 29.0, (28, -0.1, 39.9), (30, 2.1, 50.1), [cell((40, 45), (0, 2), "gum"), cell((45, 50), (0, 2), "gum")])
    p.done("stomach")


def tower(p):
    """Stage: a mouth from inside. Above it a ribcage."""
    low = np.array([0.80, 1.06, 1.04]); high = np.array([1.06, 0.90, 1.06]); deep = lambda P: low + (high - low) * np.clip((P[:, 1:2] - 14) / 30, 0, 1); ys = 13.0 + 5.78 * np.arange(11)                                                      # noqa: E731

    def mouth(n, at, us):
        out = []
        for a, b in zip(us[:-1], us[1:]):
            out += [cell((a, b), (2.0, 4.5), "molars"), cell((a, b), (4.5, 8.25), "palate"), cell((a, b), (8.25, 12.0), "palate"), cell((a, b), (12.0, 13.0), "gum")]
        return out

    def ribs(us, spine=None):
        out = []
        for i, (a, b) in enumerate(zip(us[:-1], us[1:])):
            for v0, v1 in zip(ys[:-1], ys[1:]):
                out.append(cell((a, b), (v0, v1), "vertebra" if i == spine else "rib", (0, 1) if i % 2 else (1, 0), tint=deep))
        return out
    for sx in (-1, 1):
        p.plane((-sx, 0, 0), sx * 25.0, (-99, 1.95, 15.9), (99, 72, TZ1 + 0.1), mouth(None, 0, even(16.0, TZ1, 5.0)) + ribs([16.0, 29.33, 42.67, TZ1]))
    p.plane(-Z, TZ1, (-26.1, 1.95, 0), (26.1, 72, 99), mouth(None, 0, even(-25.0, 25.0, 5.0)) + ribs([-25.0, -13.8, -2.67, 2.67, 13.8, 25.0], 2)); p.plane(Z, 16.0, (-26.05, 1.95, 0), (26.05, 72, 99), mouth(None, 0, even(-25.0, 25.0, 5.0)) + ribs([-25.0, -13.8, -2.67, 2.67, 13.8, 25.0], 2)); p.done("mouth and ribs")
    for it in p.S.items("boards"):                                           # the stage boards turn from gray to honey
        m = it.mesh; k = (np.abs(m.P[:, 1] - STAGE_Y) < 0.05) & (np.abs(m.P[:, 0]) < 25.1) & (m.N[:, 1] > 0.9); m.C[k, :3] *= np.float32((0.98 / 0.74, 0.70 / 0.58, 0.50 / 0.66))


def foyer(p):
    xs = even(-30.0, 30.0, 4.0); zs = np.concatenate([even(FZ0, -50.0, 4.2)[:-1], [-50.0, -48.6]]); p.plane(UP, STAGE_Y, (-31, 1, FZ0 - 1), (31, 3, -48), [cell((xs[i], xs[i + 1]), (zs[j], zs[j + 1]), "bite", b=(0, 1) if zs[j + 1] - zs[j] > 2 else (0, 0.35), tint=(1.30, 0.56, 0.72) if (i + j) % 2 else (1.30, 0.86, 0.46)) for i in range(len(xs) - 1) for j in range(len(zs) - 1)], up=Z, keys=("marble",)); p.done("foyer floor")


def rest(p):
    """What nobody can ever see goes, what is left of the old bricks gets bricks from the page."""
    T = p.lift(("bricks",), lambda c, f: ((c[:, 2] < -14.05) & (np.abs(c[:, 0]) < 35.98) & (c[:, 2] > -49.9) & (np.hypot(c[:, 0], c[:, 2] + 14) > 35.6) & (np.hypot(c[:, 0], c[:, 2] + 14) < 36.2) & (np.abs(f[:, 1]) < 0.1) & ((f[:, 0] * c[:, 0] + f[:, 2] * (c[:, 2] + 14)) > 0)) | ((np.abs(c[:, 2] + 50.0) < 0.06) & (f[:, 2] < -0.9) & (np.abs(c[:, 0]) < 29.9) & (c[:, 1] < 20.5) & ~((np.abs(c[:, 0]) < 6.6) & (c[:, 1] > 12))) | ((np.abs(c[:, 2] - 16.0) < 0.05) & (np.abs(c[:, 0]) > 25.05) & (c[:, 1] < 1.9)) | (c[:, 1] < -0.1) & (np.abs(c[:, 0]) > 50)); gone = len(T); T = p.lift(("bricks", "lino", "marble"), lambda c, f: np.ones(len(c), bool)); at = {}
    n = np.cross(T[:, 1, :3] - T[:, 0, :3], T[:, 2, :3] - T[:, 0, :3]) * r3.W3; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    for k, q in enumerate(n):
        at.setdefault(tuple(np.round([*q, float(T[k, 0, :3] @ q)], 2)), []).append(k)
    for rows in at.values():
        q = n[rows[0]]; up = Z if abs(q[1]) > 0.7 else UP; up = unit(up - q * float(up @ q)); r = np.cross(q, up); t = T[rows].copy(); t[:, :, 6:8] = 0
        for g in coat_rooms.join(t, np.stack([t[:, :, :3] @ r, t[:, :, :3] @ up], 2), True):
            g = np.asarray(g); a = g[:, 12:]; w = np.ptp(a, axis=0); a = (a - a.min(0)) / 3.3 / max(1.0, w.max() / 3.3); c = g[:, :3].mean(0); x, y, z = c
            if 24.9 < abs(x) < 26.1 and 19.5 < z < 31.5 and 1.5 < y < 12.2:                    # the sills of the doors to the stage: lime in the west, orange in the east
                name, tint = "c_lime" if x < 0 else "c_orange", 1.0
            elif 24.9 < abs(x) < 26.1 and 39 < z < 51 and y < 0.3:
                name, tint = "c_hot", 1.0
            else:
                name, tint = "brick", c2.tint_of(np.array([c + q * 0.6]), 1)[0] * 1.25
            p.page.append(patch(g[:, :3], q, art3.uv(name, a[:, 0], a[:, 1]), tint))
    p.done("bricks"); print("  %d hidden faces dropped" % gone)


# ================================================================================================= what is added on top
def lips(n, at, u0, u1, y0, y1, w=1.35, teeth=9):
    """Red lips round a door: here it goes to the hall."""
    n = np.asarray(n, float); r = np.cross(n, UP); iu = int(np.argmax(np.abs(r))); k = 0.7; inn = np.array([(u0, y0), (u0, y1 - k), (u0 + k, y1), (u1 - k, y1), (u1, y1 - k), (u1, y0)]); mid = np.array([(u0 + u1) / 2, y1 - 3]); d = np.array([(-1, 0), (-1, 0.41), (-0.41, 1), (0.41, 1), (1, 0.41), (1, 0)], float); out = inn + d * w; ax = 1 if False else int(np.argmax(np.abs(n)))
    at3 = lambda q, off: np.array([*[0.0] * 3]) + n * (abs(at) * np.sign(at * n[ax]) + off) + np.eye(3)[iu] * q[0] + UP * q[1]; way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff((inn + out) / 2, axis=0), axis=1))]) * 1.7                                                      # noqa: E731
    P, UV, I = [], [], []
    for i in range(6):
        for f, off in ((0.0, 0.05), (0.52, 0.42), (1.0, 0.03)):
            P.append(at3(inn[i] + (out[i] - inn[i]) * f, off)); UV.append((way[i], c2.UP1 + 1.66 + 2.40 * f))
    for i in range(5):
        for j in range(2):
            a = 3 * i + j; I += [(a, a + 3, a + 4), (a, a + 4, a + 1)]
    m = r3.mesh(np.array(P), I, np.tile(n, (18, 1)), np.array(UV)); f = r3.cross(m) * r3.W3; N = np.zeros((18, 3))
    for t, q in zip(m.I, f):
        N[t] += q
    m.N = np.float32(N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)); m.tags = None; G["B"]("jaws", m, (1.0, 0.94, 0.96)); e = np.linspace(u0 + 0.3, u1 - 0.3, teeth + 1); ms = []
    for i in range(teeth):
        a, b = e[i], e[i + 1]; L = 1.15 if i in (1, teeth - 2) else 0.80; c = (a + b) / 2
        for name, g, off in (("c_ink", 0.09, 0.10), ("c_gold" if i == teeth // 2 + 1 else "c_bone", 0.0, 0.13)):
            q = [at3((a - g * 0.6, y1 + 0.15), off), at3((b + g * 0.6, y1 + 0.15), off), at3((c, y1 - L - g * 1.6), off)]; ms.append(patch(q, n, art3.uv(name, [0.3, 0.7, 0.5], [0.3, 0.3, 0.7])))
    lay(ms)


def trims():
    for sx in (-1, 1):
        inn = (sx, 0, 0); lips(inn, sx * 36.0, -12.0, -2.0, 2.0, 10.0); lips(inn, sx * 26.0, 20.0, 31.0, 2.0, 12.0 - 0.6); lips(inn, sx * 30.7, -69.0, -58.0, 2.0, 11.6 - 0.4)
        n = np.array([-sx, 0, 0.0]); c, name = np.array([sx * 25.0, 0, 0]) + n * 0.05, "c_lime" if sx < 0 else "c_orange"                              # from the stage: the lime door leads to the green side, the orange one to the workshop
        lay([quad(c + (0, 7.0, 19.7), n, UP, 0.6, 10.0, name), quad(c + (0, 7.0, 31.3), n, UP, 0.6, 10.0, name), quad(c + (0, 12.3, 25.5), n, UP, 12.2, 0.6, name)])
    lay([quad((24.95, -4.0, 39.7), -X, UP, 0.6, 8.0, "c_hot"), quad((24.95, -4.0, 50.3), -X, UP, 0.6, 8.0, "c_hot"), quad((24.95, 0.3, 45.0), -X, UP, 11.2, 0.6, "c_hot")]); lay([quad((-24.95, 25.7, 38.2), X, UP, 11.5, 11.5, "heart", nu=3, nv=3, tint=1.1)])
    lay([quad((sx * 36.0, 0.95, z), (-sx, 0, 0), UP, 5.0, 2.1, "gum", b=(1, 0)) for sx in (-1, 1) for z in (-9.5, -4.5)])                           # the lower jaw: the step from the hall up to the corridor was a black slit
    for sx in (-1, 1):                                                       # light in the doors to the hall
        cb.lamp((sx * 38.6, 7.6, -7.0), "#ff6a8c", 26.0, 13.0); cb.lamp((sx * 28.6, 8.6, 25.5), "#ff6a8c", 24.0, 13.0); cb.lamp((sx * 33.2, 8.0, -63.5), "#ff6a8c", 20.0, 12.0)
    for x, y, z in ((-42.0, 9.0, -27.0), (-42.0, 9.0, 0.5), (42.0, 9.0, -27.0), (42.0, 9.0, 1.0), (44.0, 9.0, 30.0), (-42.0, 9.0, -68.0), (42.0, 9.0, -68.0), (-42.0, 9.0, -55.0), (42.0, 9.0, -55.0)):          # and a little more in the corridors
        cb.lamp((x, y, z), c2.AREAS["west" if x < 0 else "east"][2], 26.0, 17.0)


def second_coat(first=cb.second_coat):
    first(); lit = 0
    for it in s.items:                                                       # the canopy at the front door stays dark, or its bulbs drown in the gold
        if it.visible and s.mats[it.mat] is MAT["gilt"]:
            m = it.mesh; k = (np.abs(m.P[:, 0]) < 16.0) & (m.P[:, 1] > 11.4) & (m.P[:, 1] < 13.7) & (m.P[:, 2] > -82.6) & (m.P[:, 2] < -75.3); m.C[k, :3] *= np.float32((0.46, 0.19, 0.24)); lit += int(k.sum())
    print("  canopy: %d corners darker" % lit)
    n0 = sum(it.mesh.nt for it in s.items if it.visible); p = Paint(); corridors(p); below(p); tower(p); foyer(p); rest(p); trims(); plain = next(it.mat for it in s.items if it.visible and s.mats[it.mat] is MAT["plaster"])
    for it in s.items:                                                       # nothing left to draw: only the solid stays, and no picture is kept for its sake
        if it.visible and not it.mesh.nt:
            it.visible = False
        if not it.visible:
            it.mat = plain
    print("rooms: %+d triangles in the shell; %s" % (sum(it.mesh.nt for it in s.items if it.visible) - n0, SEEN))


HOME = "/home/you/ashfall/speed/Assets/StreamingAssets/PlayableR23/Maps/forge-backstage/map.json"


def one_each(first=G["lean_colliders"]):
    import json
    first(); ck.unify(s); key = lambda b: json.dumps(b, sort_keys=True); was = {key(b): i for i, b in enumerate(json.load(open(HOME))["boxes"])}; s.boxes.sort(key=lambda b: was.get(key(b), len(was)))          # the invisible boxes keep the order they were installed in   # noqa: E731
    print("  %d materials: %s" % (len(s.mats), ", ".join(m.name for m in s.mats)))


def shrink(out, first=cb.shrink):
    """Smaller relief on the walls outside, which are paper and paint by now."""
    import json
    import os
    from PIL import Image
    first(out); man = json.load(open(os.path.join(out, "map.json"))); mb = 0.0
    for r in man["materials"]:
        f = r.get("normalMap" if "normalMap" in r else "normal")
        if r["name"] in ("brick_soot", "plaster_soot") and isinstance(f, str) and f:
            im = Image.open(os.path.join(out, f)); im.resize((256, 256), Image.LANCZOS).save(os.path.join(out, f)) if im.size[0] > 256 else None
    for f in os.listdir(out):
        if f.endswith((".png", ".jpg")) and f != "preview.jpg":
            mb += float(np.prod(Image.open(os.path.join(out, f)).size)) * 4 * 1.333 / 1048576
    print("  textures after the rooms: %.1f MB with the sky" % mb); return mb


G["lean_colliders"] = one_each; cb.paint_materials, cb.hook, cb.second_coat, cb.shrink = paint_materials, hook, second_coat, shrink

if __name__ == "__main__":
    cb.ARGV = sys.argv; cb.DRY = "--dry" in sys.argv; cb.main()
