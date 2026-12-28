#!/usr/bin/env python3
"""THE HULL's second coat: OVERSPRAY AND TIDE. Runs the untouched build_hull.py and paints on top of it (coat_hull_art.py has the pictures):

  the yards        sixty coats of flaking bottom paint, stripes along the drop, spilled tins, overspray ghosts in front of every start
  the dry dock     the sea painted back on both walls, a moray through all the bays, the wall above the ledge in red lead
  the vault        worn gold leaf over red lead lacquer, a moray round a keyhole on every panel

Nothing here has a collider. Gameplay, gig places, boxes and collision come out of the old builder unchanged (compare_play.py).
  coat_hull.py [--check] [--look[=a,b]] [--install]"""
import json
import math
import os
import sys

import numpy as np

import coat_hull_art as art
import coatbase_b as cb
import coatkit_b as ck
from coatkit_b import mf, rgb

SLUG = "hull"; HERE = cb.HERE; LANE = os.path.join(cb.LANE, SLUG); OUT = os.path.join(HERE, "build", SLUG, "forge-" + SLUG); OLD = os.path.join(LANE, "backup", "forge-hull.20261222_2007")
UP = np.array([0, 1.0, 0]); MINE = {}; LEAF = 0.54               # how bright the gold is: the vault has strong lamps


def grid(P, nu, nv, picture, tint=1.0, u=(0, 1), v=(0, 1), face=None):
    """A flat picture. P(a, b) -> points for a, b in 0..1 (right, up), looking at its front."""
    a, b = (q.ravel() for q in np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing="ij")); I = np.array([t for i in range(nu) for j in range(nv) for k in [i * (nv + 1) + j] for t in ((k, k + 1, k + nv + 2), (k, k + nv + 2, k + nv + 1))])
    U, V = u[0] + (u[1] - u[0]) * a, v[0] + (v[1] - v[0]) * b; m = mf.Mesh(P(a, b), I, None, art.uv(picture, U, V) if isinstance(picture, str) else picture(U, V)); m = m if (m.N @ np.asarray(face, float)).mean() > 0 else m.flip()
    m.C[:, :3] = np.float32(rgb(tint) if isinstance(tint, str) or np.ndim(tint) else np.ones(3) * tint); return m


def put(key, m):
    MINE.setdefault(key, []).append(m); return m


# ================================================================================================= the dry dock
def tide(G):
    """A wave a bay on both long walls; on the south side the moray swims west, on the north side east. The pump arch and the ramp's mouth stay bare."""
    DW, DF, LEDGE = G["DW"], G["DF"], G["LEDGE"]; heads = {-1: (1, 5, 8, 12, 15, 18), 1: (2, 5, 9, 13, 16)}
    for q in (-1, 1):
        for k in range(19):
            x0, x1 = -226 + 24.0 * k + 1.45, -226 + 24.0 * (k + 1) - 1.45; x1 = min(x1, 235.8)
            if q < 0 and x0 < 122 and x1 > 110:
                continue
            pic = "moray" if k in heads[q] else "wave"; z = q * (DW - 0.035); part = (x1 - x0) / 21.1
            put("tide", grid(lambda a, b: np.stack([x0 + (x1 - x0) * a if q > 0 else x1 - (x1 - x0) * a, DF + 0.05 + (LEDGE - DF - 0.12) * b, np.full(a.shape, z)], 1), max(2, int(round(7 * part))), 3, pic, 1.0, (0, min(1.0, part)), face=(0, 0, -q)))
        put("tide", grid(lambda a, b: np.stack([-237.9 + 10.4 * (a if q > 0 else 1 - a), DF + 0.05 + (LEDGE - DF - 0.12) * b, np.full(a.shape, q * (DW - 0.035))], 1), 3, 3, "wave", 1.0, (0.5, 1.0), face=(0, 0, -q)))
    for k in range(5):                                                                              # the head of the dock
        z1 = 55.9 - 22.36 * k; put("tide", grid(lambda a, b: np.stack([np.full(a.shape, 235.965), DF + 0.05 + (LEDGE - DF - 0.12) * b, z1 - 22.36 * a], 1), 7, 3, "moray" if k in (1, 4) else "wave", 1.0, face=(-1, 0, 0)))
    x0, x1, z0, z1 = G["GAL_ROOM"]                                                                 # the long gallery behind the north wall, 168 m of plain concrete until now
    for k in range(16):
        a0 = x0 + 0.1 + k * (x1 - x0 - 0.2) / 16; w = (x1 - x0 - 0.2) / 16
        put("tide", grid(lambda a, b: np.stack([a0 + w * a, LEDGE + 0.03 + 5.12 * b, np.full(a.shape, z1 - 0.018)], 1), 4, 2, "moray" if k in (2, 6, 9, 13) else "wave", 1.0, face=(0, 0, -1)))

    zr = z0 + 0.02; box = lambda a0, a1, b0, b1: (lambda a, b: np.stack([a1 + (a0 - a1) * a, b0 + (b1 - b0) * b, np.full(a.shape, zr)], 1))  # noqa: E731    # right is west here
    for k in range(6):
        c = -95.5 + 24.0 * k; y0, y1 = LEDGE + 0.06, LEDGE + 5.0
        if k % 2 == 0:
            put("tide", grid(box(c - 6.6, c + 6.6, y0, y1), 5, 2, "angler", 1.45, (1, 0) if k % 4 == 0 else (0, 1), face=(0, 0, 1)))
        else:
            for q, pic in ((-1, "mermaid"), (1, "gear")):
                put("tide", grid(box(c + q * 3.7 - 2.9, c + q * 3.7 + 2.9, y0, y1), 2, 2, pic, 1.45 if pic == "mermaid" else "#ffc060", face=(0, 0, 1)))
    for c, pic in ((-116.0, "mermaid"), (44.5, "gear")):
        put("tide", grid(box(c - 2.9, c + 2.9, y0, y1), 2, 2, pic, 1.45 if pic == "mermaid" else "#ffc060", face=(0, 0, 1)))


def red_lead(G):
    """The six meters of wall above the ledge, painted like the bottom of a ship, run through with rust; a bone line where the tide would stop."""
    s, MAT = G["s"], G["MAT"]; n = 0
    for it in s.items:
        if it.visible and s.mats[it.mat] is MAT["conc"]:
            m = it.mesh; P, N = m.P, m.N; sel = (np.abs(np.abs(P[:, 2]) - G["DU"]) < 0.06) & (np.abs(N[:, 2]) > 0.8) & (P[:, 1] > -6.05) & (P[:, 1] < 0.05); sel |= (np.abs(P[:, 0] - G["DX1"]) < 0.06) & (N[:, 0] < -0.8) & (P[:, 1] > -5.9)
            m.C[sel, :3] = np.float32(np.clip(m.C[sel, :3], 0.5, 1.4) * [1.55, 0.50, 0.34]); n += int(sel.sum())
            hall = (np.abs(P[:, 2] - G["GAL_ROOM"][2]) < 0.12) & (N[:, 2] > 0.8) & (P[:, 1] > -6.05) & (P[:, 1] < 0.05); low = hall & (P[:, 1] < -4.6); m.C[hall, :3] *= np.float32([1.45, 1.30, 1.05]); m.C[low, :3] *= np.float32([1.05, 0.34, 0.26])      # the gallery's river side: bone over red
    print("  red lead: %d corners" % n)


def yard(G):
    """Where the paint lies thick and where a hundred boots went through it: slow changes of tone over the yards."""
    from coatkit_b import nz, smooth
    s, MAT = G["s"], G["MAT"]
    for it in s.items:
        if it.visible and s.mats[it.mat] is MAT["dirt"]:
            m = it.mesh; x, z = m.P[:, 0].astype(float), m.P[:, 2].astype(float); a, b = nz.fbm2(x / 46, z / 46, 3, seed=5), nz.fbm2(x / 70 + 9, z / 70, 2, seed=6); k = (0.92 + 0.75 * a)[:, None] * (np.ones(3) + np.outer(np.clip(b * 2.2, -1, 1), [0.22, -0.06, -0.14])); m.C[:, :3] = np.float32(m.C[:, :3] * np.clip(k, 0.45, 1.5))


def stripes(G):
    """Teeth of bone and red along both edges of the drop."""
    V, I, C = [], [], []; DU = G["DU"]
    for q in (-1, 1):
        for k in range(196):
            x = -236 + 2.4 * k
            if x + 2.4 > 234 or (q < 0 and 108 < x < 124):
                continue
            for (a, b, c) in ((0.0, 1.2, art.RED), (1.2, 2.4, art.BONE)):
                i = len(V); V += [(x + a, 0.03, q * (DU + 0.95)), (x + b, 0.03, q * (DU + 0.95)), (x + b + 0.9, 0.03, q * (DU + 2.0)), (x + a + 0.9, 0.03, q * (DU + 2.0))]; I += [(i, i + 1, i + 2), (i, i + 2, i + 3)] if q < 0 else [(i, i + 2, i + 1), (i, i + 3, i + 2)]; C += [rgb(c) * 0.9] * 4
    m = mf.Mesh(np.array(V), np.array(I), np.tile(UP, (len(V), 1)), np.zeros((len(V), 2))); m = m if m.face_normals()[:, 1].mean() > 0 else m.flip(); m.N[:] = UP; m.C[:, :3] = np.float32(np.array(C)); put("paint", m)


# ================================================================================================= overspray ghosts and spilled tins
class Ground(object):
    """Finds level, open floor for a picture."""
    def __init__(self, G):
        self.bvh = G["solid_bvh"]; self.at = []; self.keep = [(q[0], q[1], q[2], 5.0) for q in G["LOCKS"]] + [(-82, 18, 0, 26.0)]

    def frame(self, c, yaw):
        a = math.radians(yaw); return np.asarray(c, float), np.array([math.cos(a), 0, -math.sin(a)]), np.array([math.sin(a), 0, math.cos(a)])      # center, right, up (away from who looks along yaw)

    def fits(self, c, yaw, w, h, blocked=0.14):
        c, r, f = self.frame(c, yaw); n, k = max(5, int(w / 1.5)), max(5, int(h / 1.5)); a, b = (q.ravel() for q in np.meshgrid(np.linspace(-0.5, 0.5, n), np.linspace(-0.5, 0.5, k), indexing="ij")); P = c + r * (a * w)[:, None] + f * (b * h)[:, None]
        if any(math.hypot(c[0] - x, c[2] - z) < d + max(w, h) * 0.45 and abs(c[1] - y) < 5 for (x, y, z, d) in self.keep):
            return False
        for (c2, r2, f2, w2, h2) in self.at:
            if abs(c2[1] - c[1]) < 2:
                D = P - c2
                if ((np.abs(D @ r2) < w2 / 2) & (np.abs(D @ f2) < h2 / 2)).mean() > 0.02:
                    return False
        t, tri, _, _ = self.bvh.intersect(P + UP * 1.5, np.tile(-UP, (len(P), 1)), 40.0); d = np.where(tri >= 0, t - 1.5, 99.0)
        return not (d > 0.07).any() and (d < -0.07).mean() <= blocked

    def take(self, c, yaw, w, h):
        self.at.append((*self.frame(c, yaw), w, h))


def ghost(g, c, yaw, pic, w, h, tint):
    c, r, f = g.frame(c, yaw); g.take(c, yaw, w, h); nu, nv = (2, 2) if w < 4.5 else (max(3, int(w / 3.0)), max(3, int(h / 3.0)))
    put("tide", grid(lambda a, b: c + UP * 0.022 + r * ((a - 0.5) * w)[:, None] + f * ((b - 0.5) * h)[:, None], nu, nv, pic, tint, face=UP))


def spill(r, c, R, col):
    """A tin that fell over: a puddle with arms, still wet."""
    n = 18; a = np.arange(n) * 2 * math.pi / n; k = 0.62 + 0.38 * np.sin(a * r.integers(2, 5) + r.uniform(0, 6)) * r.uniform(0.3, 1.0) + r.uniform(-0.10, 0.10, n); k[r.integers(0, n)] += 0.7; yaw = r.uniform(0, 6.28); X = R * k * np.cos(a); Z = R * 0.72 * k * np.sin(a); q, w = math.cos(yaw), math.sin(yaw)
    P = np.concatenate([[c], c + np.stack([X * q - Z * w, 0 * X, X * w + Z * q], 1)]) + UP * 0.034; m = mf.Mesh(P, [[0, 1 + (i + 1) % n, 1 + i] for i in range(n)], np.tile(UP, (n + 1, 1)), np.zeros((n + 1, 2))); m = m if m.face_normals()[:, 1].mean() > 0 else m.flip(); m.N[:] = UP; m.C[:, :3] = np.float32(rgb(col)); put("paint", m)


def ghosts(G):
    play = json.load(open(os.path.join(OLD, "gameplay.json"))); sp = play["spawns"]; starts = [(p["position"], p["yaw"]) for p in sp["ffa"]] + [(p["position"], p["yaw"]) for t in sp["teams"] for p in t["points"]]; g = Ground(G); r = np.random.default_rng(7); TINS = (art.RED, art.SEA, art.BONE, "#f0a030"); got = {}
    ck_ = G["VAULT"]; ghost(g, (ck_[0], 0.0, ck_[2]), 0.0, "mermaid", 15.0, 15.0, "#ffd9a0"); g.keep.append((ck_[0], 0, ck_[2], 9.0))
    SIZES = [("angler", 24.0, 17.0), ("angler", 17.0, 12.0), ("mermaid", 13.0, 17.0), ("gear", 12.0, 16.0), ("mermaid", 9.0, 12.0), ("gear", 8.0, 11.0), ("angler", 11.0, 8.0), ("gear", 6.0, 8.5), ("gear", 5.0, 6.0)]      # deeper than wide: they are looked at from 1.7 m
    for n, (p, yaw) in enumerate(starts):
        p = np.array(p, float); t, tri, _, _ = g.bvh.intersect((p + UP * 0.6)[None], -UP[None], 4.0); p[1] -= float(t[0]) - 0.6 if tri[0] >= 0 else 0.0; f = np.array([math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); side = np.array([f[2], 0, -f[0]]); done = False; order = SIZES if n % 3 == 0 else SIZES[2:4] + SIZES[:2] + SIZES[4:] if n % 3 == 1 else SIZES[3:4] + SIZES[1:3] + SIZES[4:]
        for (pic, w, h) in order:
            tw = 28.0 if pic == "angler" else 0.0                                                     # its head comes round toward the start
            for d in (h / 2 + 0.9, h / 2 + 2.4, h / 2 + 4.5):
                for o in (0.0, 2.5, -2.5, 5.0, -5.0):
                    c = p + f * d + side * o; c[1] = p[1]
                    if not done and g.fits(c, yaw + tw, w, h):
                        ghost(g, c, yaw + tw, pic, w, h, TINS[n % 4] if pic == "gear" else 1.0); got[pic] = got.get(pic, 0) + 1; done = True
        for (pic, w, h) in (("gear", 3.6, 4.4), ("mermaid", 3.0, 3.8), ("gear", 2.4, 3.0)):             # in a hut: a small one on the floor
            for d in (h / 2 + 0.6, h / 2 + 0.1, h / 2 - 0.8, 0.3):
                for o in (0.0, 0.7, -0.7, 1.4, -1.4):
                    c = p + f * d + side * o; c[1] = p[1]
                    if not done and g.fits(c, yaw, w, h, 0.10):
                        ghost(g, c, yaw, pic, w, h, TINS[(n + 2) % 4] if pic == "gear" else 1.0); got["small"] = got.get("small", 0) + 1; done = True
        if not done:
            got.setdefault('none at', []).append([round(float(v)) for v in p])
        for k in range(2):
            c = p + f * r.uniform(3.0, 7.0) + side * r.uniform(1.6, 4.2) * (1 if k else -1); c[1] = p[1]; R = r.uniform(0.7, 1.5)
            if n % 2 == k % 2 and g.fits(c, 0, 2.4 * R, 2.4 * R, 0.0) or (n < 31 and g.fits(c, 0, 2.4 * R, 2.4 * R, 0.0)):
                spill(r, c, R, TINS[(n + k * 2 + 1) % 4])
    for k in range(900):                                                                            # and more of them where nobody starts
        y, z = ((0.0, r.uniform(-124, -66)), (0.0, r.uniform(66, 124)), (-18.0, r.uniform(-47, 47)))[k % 3]; x = r.uniform(-232, 230); pic, w, h = SIZES[(0, 2, 3, 1)[k % 4]]; yaw = float(r.choice([0, 90, 180, 270]) + r.uniform(-14, 14))
        if len(g.at) < 80 and g.fits((x, y, z), yaw, w, h, 0.05):
            ghost(g, (x, y, z), yaw, pic, w, h, TINS[k % 4] if pic == "gear" else 1.0); got[pic + "+"] = got.get(pic + "+", 0) + 1
    for (x, z, yaw) in ((60.0, 14.0, 320.0),):                                                      # the deck start whose right half was bare plate
        t, tri, _, _ = g.bvh.intersect(np.array([[x, 19.0, z]]), -UP[None], 4.0); y = 19.0 - float(t[0]); f = np.array([math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); side = np.array([f[2], 0, -f[0]]); n = 0
        for (pic, w, h, tint) in (("mermaid", 12.0, 14.0, 1.0), ("gear", 9.0, 11.0, art.RED), ("mermaid", 8.0, 10.0, 1.0), ("gear", 6.5, 8.0, "#f0a030"), ("gear", 4.5, 5.5, art.SEA)):
            best = None
            for d in np.arange(3.0, 17.0, 0.8):
                for o in np.arange(1.0, 14.0, 0.8):
                    c = np.array([x, y, z]) + f * d + side * o; far = d - 0.75 * h / 2 + 0.35 * abs(o - 0.75 * d)
                    if far > 0.6 and (best is None or far < best[0]) and g.fits(c, yaw + 24.0, w, h, 0.04):
                        best = (far, c)
            if best and n < 3:
                ghost(g, best[1], yaw + 24.0, pic, w, h, tint); got["deck " + pic] = [round(float(q), 1) for q in best[1]]; n += 1
        for k in range(60):
            c = np.array([x, y, z]) + f * r.uniform(1.8, 11.0) + side * r.uniform(0.5, 9.0); R = r.uniform(0.5, 1.2)
            if n < 8 and g.fits(c, 0, 2.2 * R, 2.2 * R, 0.0):
                spill(r, c, R, TINS[k % 4]); n += 1
    print("  ghosts:", got, "of %d starts" % len(starts))


# ================================================================================================= the vault
def plain(P, N):
    """Leaf without a picture: the right half of the leaf sheet, long side along v."""
    ax = np.abs(N).argmax(1); a = np.where((ax == 0)[:, None], P[:, [2, 1]], np.where((ax == 1)[:, None], P[:, [0, 2]], P[:, [0, 1]])); return a


def regild(m, fine=1.0):
    """Box-projected leaf for whatever was yellow paint, piece by piece: the short side across the sheet, the long side along it."""
    m.C[:, :3] = LEAF; T = m.P[m.I]; n = m.face_normals(); ax = np.abs(n).argmax(1); V = np.arange(len(m.I) * 3); P = m.P[m.I].reshape(-1, 3); N = m.N[m.I].reshape(-1, 3); A = np.repeat(ax, 3); ab = {0: (2, 1), 1: (0, 2), 2: (0, 1)}
    a = np.array([P[i, ab[A[i]][0]] for i in range(len(P))]); b = np.array([P[i, ab[A[i]][1]] for i in range(len(P))]); ta, tb = a.reshape(-1, 3), b.reshape(-1, 3); ea, eb = np.repeat(np.ptp(ta, axis=1), 3), np.repeat(np.ptp(tb, axis=1), 3)
    s, l = np.where(ea > eb, b, a), np.where(ea > eb, a, b); s0 = np.repeat(np.where(ea > eb, b, a).reshape(-1, 3).min(1), 3); u = 0.52 + np.clip((s - s0) * fine / 16.0, 0, 0.46) + 0.0; k = np.floor(np.repeat(ta.mean(1) + tb.mean(1), 3) * 0.37) % 4 * 0.09; u = np.clip(u + k, 0.505, 0.995)
    r = mf.Mesh(P, V.reshape(-1, 3), N, np.stack([u, l * fine / 8.0], 1)); return r


def vault(G):
    s, MAT = G["s"], G["MAT"]; cx, _, cz = G["VAULT"]; hx, hz, h, t = 11.0, 9.0, 8.0, 1.2; near = lambda c, m: np.abs(c - np.asarray(m)).max(1) < 0.012  # noqa: E731
    cut = {}
    for it in list(s.items):
        if not it.visible or s.mats[it.mat] not in (MAT["iron"], MAT["conc"]):
            continue
        m = it.mesh; c = m.P[m.I].mean(1); col = m.C[m.I][:, :, :3].mean(1); shed = (c[:, 0] > 38.5) & (c[:, 0] < 125.5) & (c[:, 2] > -129.8) & (c[:, 2] < -80.2)
        if s.mats[it.mat] is MAT["conc"]:
            room = shed & (np.abs(c[:, 0] - cx) < 12.5) & (np.abs(c[:, 2] - cz) < 10.5) & (c[:, 1] > 0.0) & (c[:, 1] < 8.05); wall = room & (np.hypot(c[:, 0] - cx, c[:, 2] - cz) > 2.6); sets = (("gold", room & ~wall), ("gone", wall))
        else:
            gold = shed & (near(col, rgb(G["YELLOW"])) | near(col, G["BRASS"])); door = shed & near(col, (0.72, 0.74, 0.78)); sets = (("gold", gold), ("lacquer", door))
        off = np.zeros(m.nt, bool)
        for name, sel in sets:
            if sel.any():
                cut[name] = cut.get(name, 0) + int(sel.sum()); off |= sel
                if name == "gold":
                    put("leaf", regild(m.select(sel)))
                if name == "lacquer":
                    d = m.select(sel); d.C[:, :3] = np.float32(rgb("#a92a16")); put("paint", d)
        if off.any():
            if it.collide and it.collider is None:
                it.collider = m.copy()
            it.mesh = m.select(~off)
    print("  vault: faces", cut)
    pic = lambda u, v: np.stack([0.003 + 0.494 * u, 0.004 + 0.992 * v], -1); bare = lambda u, v: np.stack([0.51 + 0.48 * u, v], -1)  # noqa: E731
    for (a0, a1, b0, b1) in ((cx - hx - t, cx - 3.0, cz + hz, cz + hz + t), (cx + 3.0, cx + hx + t, cz + hz, cz + hz + t), (cx - hx - t, cx + hx + t, cz - hz - t, cz - hz), (cx - hx - t, cx - hx, cz + 3.0, cz + hz), (cx - hx - t, cx - hx, cz - hz, cz - 3.0), (cx + hx, cx + hx + t, cz + 6.6, cz + hz), (cx + hx, cx + hx + t, cz - hz, cz - 6.6)):
        for (p, q, n) in (((a0, b0), (a1, b0), (0, 0, -1)), ((a1, b1), (a0, b1), (0, 0, 1)), ((a0, b1), (a0, b0), (-1, 0, 0)), ((a1, b0), (a1, b1), (1, 0, 0))):
            p, q = np.array(p), np.array(q); L = float(np.linalg.norm(q - p)); k = max(1, int(round(L / 7.4)))
            for i in range(k):
                e0, e1 = p + (q - p) * i / k, p + (q - p) * (i + 1) / k; w = L / k; f = lambda a, b: np.stack([e0[0] + (e1[0] - e0[0]) * a, h * b, e0[1] + (e1[1] - e0[1]) * a], 1)  # noqa: E731
                put("leaf", grid(f, 4 if w > 5 else 2 if w > 2 else 1, 4, pic if w > 5 else bare, LEAF, (0, 1) if w > 5 else (0.1 * (i % 3), 0.1 * (i % 3) + min(0.6, w / 8)), face=n))
    r = np.random.default_rng(3)                                                                    # bars on top of the three shelves
    for (x, z, yaw) in ((cx - 7.6, cz - 6.0, 0), (cx + 6.0, cz + 6.2, 30), (cx - 6.6, cz + 6.0, 60)):
        M = G["at"](x, 1.3, z, yaw)
        for k, (a, y, b) in enumerate(((-0.9, 0, -0.2), (-0.35, 0, -0.2), (0.2, 0, -0.2), (-0.62, 0.17, -0.2), (-0.08, 0.17, -0.2), (-0.35, 0.34, -0.2), (0.95, 0, 0.1))):
            m = mf.box(0.46, 0.17, 0.95).transform(G["at"](a + r.uniform(-0.02, 0.02), y, b, r.uniform(-5, 5))).transform(M); m = regild(m, 5.0); m.C[:, :3] = 0.46; put("leaf", m)
    for i, (p, col, power, reach, aim, half) in enumerate(G["LAMPS"]):                              # less yellow on yellow: gold wants white light
        if 38 < p[0] < 126 and -130 < p[2] < -80 and p[1] > 2:
            G["LAMPS"][i] = (p, col * 0.35 + rgb("#ffe6cc") * 0.65, power, reach, aim, half)


# ================================================================================================= into the scene
def coat(G):
    s, MAT, tg = G["s"], G["MAT"], G["tg"]; tg.GENERATORS.update(hull2_sheet=art.sheet, hull2_leaf=art.leaf, hull2_slab=art.slab, hull2_flakes=art.flakes); rev = cb.hashlib.sha1(open(art.__file__, "rb").read()).hexdigest()[:10]
    for k, gen, tile, size in (("slab", "hull2_slab", 12.0, 1024), ("dirt", "hull2_flakes", 14.0, 512)):
        MAT[k].gen, MAT[k].params, MAT[k].tile, MAT[k].size = gen, dict(rev=rev), tile, size
    MAT["tide"] = mf.Material("tide_paint_decal", gen="hull2_sheet", params=dict(rev=rev), tile=1.0, size=2048, roughness=0.8, metallic=0.0, normal=0.0, transparency="cutout", alpha_cutoff=0.5)
    MAT["leaf"] = mf.Material("vault_leaf_metal", gen="hull2_leaf", params=dict(rev=rev), tile=1.0, size=1024, roughness=1.0, metallic=1.0, normal=0.0)
    tide(G); red_lead(G); yard(G); stripes(G); ghosts(G); vault(G)
    for q in (-1, 1):                                                                               # somebody hung lights so that you can see the painting
        for k in range(19):
            x = -214 + 24.0 * k
            if not (q < 0 and 98 < x < 134):
                G["lamp"]((x, -11.0, q * 47.5), "#ffe9d0", 62, 24)
    new = {k: mf.concat(v) for k, v in MINE.items()}; t, b = cb.size_of(new.values()); G["GEO_LIMIT"] += b; G["TRI_BUDGET"] += t
    for k, m in new.items():
        s.add(m, MAT[k], collide=None, shadows=False, hung=True); print("  coat %-6s %5d triangles" % (k, m.nt))
    print("  coat: %d triangles, %.0f KiB" % (t, b / 1024))


def trim(G, out):
    mp = os.path.join(out, "map.json"); man = json.load(open(mp)); drop = set()
    for r in man["materials"]:
        if r["name"] == "tide_paint_decal":
            for k in ("roughnessMap", "metallicMap", "occlusionMap", "normal"):
                drop.add(r.get(k) or ""); r[k] = ""
            r["roughness"] = 0.80; r["metallic"] = 0.0
    json.dump(man, open(mp, "w"), separators=(",", ":")); used = {r.get(k) for r in man["materials"] for k in ("color", "normal", "roughnessMap", "metallicMap", "occlusionMap", "emissionMap")}
    for f in drop - used - {""}:
        os.remove(os.path.join(out, f))
    files = sorted(os.listdir(out)); cb.shrink(out, [f for f in files if f.endswith("_m.png")], 128); cb.shrink(out, [f for f in files if f.endswith("_n.png")], 256); cb.shrink(out, [r["color"] for r in man["materials"] if r["name"] == "dock_concrete"], 512); cb.shrink(out, [r["color"] for r in man["materials"] if r["name"] in ("pressed_scrap_metal", "boards_wood")], 256); print("  textures in memory: %.1f MB, %d materials" % (cb.textures_mb(out), len(man["materials"])))


if __name__ == "__main__":
    args = list(sys.argv[1:]); draw = any(a.startswith("--draw=") for a in args); sys.argv = [sys.argv[0]] + (args if draw else ["--no-preview"] + [a for a in args if a == "--check"]); G = cb.run(SLUG, __file__, coat, trim)
    look = [a for a in args if a.startswith("--look")]
    if look:
        shots = json.load(open(os.path.join(cb.LANE, "ranking", "shots", SLUG + ".json")))["shots"] + json.load(open(os.path.join(LANE, "coat-shots.json")))["shots"]; only = look[0].partition("=")[2]; shots = [dict(q, width=960, height=540) for q in shots if not only or any(q["name"].startswith(o) for o in only.split(","))]; G["draw"](shots, 1.0)
    if "--install" in args:
        if G["errors"]:
            sys.exit("not installed: %s" % G["errors"])
        ck.install(OUT, SLUG)
