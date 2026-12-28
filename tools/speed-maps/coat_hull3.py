#!/usr/bin/env python3
"""THE HULL's third coat: FLASH. Runs the untouched build_hull.py with the second coat (coat_hull.py) and tattoos the ship from bow to stern (shapes: coat_hull3_art.py):

  the deck     bow: a shark whose mouth is the hatch; round the stage dark plates and ring ropes; a sailor's star; a heart with a dagger; fire; a dart board round the helipad
  the tower    THE BOSUN: the arch you fly through is his mouth, the portholes are his pupils, the fire on the deck is his breath
  the holds    tongue and teeth, a keyboard under the organ, the star's light, a dance floor, embers, a cog
  the boxes    three containers with faces, hatch lids and funnels in the stripes of their zone

No picture files and nothing laid on top: the plates themselves are cut along the lines and take the color, rivets, rust and scuffs stay. Nothing here has a collider; gameplay,
gig places, boxes and collision come out of the old builder unchanged (compare_play.py).
  coat_hull3.py [--dry] [--check] [--look[=a,b]]        put.py installs"""
import json
import math
import os
import sys

import numpy as np

import coat_hull as c1
import coat_hull3_art as art
import coat_hull3_rooms as rm
import coatbase_b as cb
from coatkit_b import mf, nz, rgb

SLUG = "hull"; HERE = cb.HERE; LANE = os.path.join(cb.LANE, SLUG); UP = np.array([0, 1.0, 0]); DRY = "--dry" in sys.argv; DK, HF = 18.0, -6.0; GAIN = {"keys": 0.60, "ember": 0.70, "flames": 0.86, "tongue": 0.62, "heart": 0.92}; TOTAL = 149400; WIND = None; EXTRA = (); MORE = []      # MORE: the fourth coat hooks in here (coat_hull4.py)


class Scene(object):
    def __init__(self, G):
        self.G, self.s, self.MAT = G, G["s"], G["MAT"]; self.t = self.b = 0; self.mean = {}

    def items(self, *keys):
        mats = [self.MAT[k] for k in keys]; return [it for it in self.s.items if it.visible and self.s.mats[it.mat] in mats and it.mesh.nt]

    def swap(self, it, m):
        """New skin for an item; what is solid stays what it was."""
        if it.collide and it.collider is None:
            it.collider = it.mesh.copy()
        a, b = cb.size_of([m]); c, d = cb.size_of([it.mesh]); self.t += a - c; self.b += b - d; it.mesh = m

    def ink(self, key, col, gain=1.0):
        """What the corners must carry so that this material's own picture ends up in the wanted color."""
        if key not in self.mean:
            m = np.asarray(self.MAT[key].mean_albedo(), float) if hasattr(self.MAT[key], "mean_albedo") else np.full(3, 0.4); self.mean[key] = np.maximum(m[:3], 0.05); print("  mean of %-6s %s" % (key, np.round(m, 3)))
        return np.clip(rgb(col) / self.mean[key] * gain, 0.0, 2.6)


def split(piece, p, d):
    """A convex piece (rows of corner values, the last two are the drawing's coordinates) cut by the line through p along d: (left, right)."""
    v = d[0] * (piece[:, -1] - p[1]) - d[1] * (piece[:, -2] - p[0]); v[np.abs(v) < 1e-5] = 0.0
    if (v >= 0).all():
        return piece, None
    if (v <= 0).all():
        return None, piece
    a, b = [], []; n = len(piece)
    for i in range(n):
        j = (i + 1) % n
        if v[i] >= 0:
            a.append(piece[i])
        if v[i] <= 0:
            b.append(piece[i])
        if v[i] * v[j] < 0:
            x = piece[i] + (piece[j] - piece[i]) * (v[i] / (v[i] - v[j])); a.append(x); b.append(x)
    return np.array(a), np.array(b)


def crosses(piece, p, q):
    """Does the stretch from p to q run through the inside of this convex piece?"""
    Q = piece[:, -2:]; d = q - p; t0, t1 = 0.0, 1.0; e = np.roll(Q, -1, 0) - Q; s = 1.0 if (Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1]).sum() > 0 else -1.0
    for (o, f) in zip(Q, e):
        L = math.hypot(f[0], f[1])
        if L < 1e-9:
            continue
        nx, ny = -f[1] / L * s, f[0] / L * s; a = (p[0] - o[0]) * nx + (p[1] - o[1]) * ny - 2e-4; b = d[0] * nx + d[1] * ny
        if abs(b) < 1e-12:
            if a < 0:
                return False
        elif b > 0:
            t0 = max(t0, -a / b)
        else:
            t1 = min(t1, -a / b)
        if t0 >= t1:
            return False
    return (t1 - t0) * math.hypot(d[0], d[1]) > 1e-3


def inside(P, q):
    x, y = q; a, b = P, np.roll(P, -1, 0); c = (a[:, 1] > y) != (b[:, 1] > y); return bool((c & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / np.where(c, b[:, 1] - a[:, 1], 1.0) + a[:, 0])).sum() % 2)


def tattoo(m, sel, flat, shapes, tint, keep=0.75):
    """Cuts the chosen triangles of m along the edges of the shapes and colors them. flat(P) -> the drawing's coordinates; tint(color) -> what the corners carry; keep: how much of the old stains stays."""
    rest = m.select(~sel); g = m.I[sel]; old = m.C[:, :3].astype(float); lum = old.mean(1); base = np.median(lum[g]) if len(g) else 1.0; k = 1 + keep * (np.clip(lum / max(base, 1e-6), 0.5, 1.6) - 1)
    row = np.concatenate([m.P.astype(float), m.N.astype(float), m.UV.astype(float), k[:, None], flat(m.P.astype(float))], 1); S_ = []
    for p, c in shapes:
        p = np.asarray(p, float); a, b = p, np.roll(p, -1, 0); S_.append((p, tint(c), np.minimum(a, b), np.maximum(a, b), p.min(0), p.max(0)))
    V, C, I = [], [], []; cuts = 0
    for tri in g:
        piece0 = row[tri]; lo, hi = piece0[:, -2:].min(0), piece0[:, -2:].max(0); near = [s for s in S_ if (s[4] < hi).all() and (s[5] > lo).all()]; pieces = [piece0]
        for (p, c, a, b, _, _) in near:
            hit = np.flatnonzero((a < hi - 1e-6).all(1) & (b > lo + 1e-6).all(1))
            for i in hit:
                u, w = p[i], p[(i + 1) % len(p)]; out = []
                for q in pieces:
                    if crosses(q, u, w):
                        l, r = split(q, u, w - u); out += [z for z in (l, r) if z is not None and len(z) > 2]; cuts += 1
                    else:
                        out.append(q)
                pieces = out
        done = []
        for q in pieces:
            z = q[:, -2:].mean(0); top = -1
            for j in range(len(near) - 1, -1, -1):
                if (near[j][4] <= z).all() and (near[j][5] >= z).all() and inside(near[j][0], z):
                    top = j; break
            done.append((top, q))
        done = join(done)
        for top, q in done:
            i0 = len(V); V += list(q); C += [(near[top][1] if top >= 0 else np.ones(3) * base) * w for w in q[:, -3]]; I += [(i0, i0 + i, i0 + i + 1) for i in range(1, len(q) - 1)]
    V = np.array(V); r = mf.Mesh(V[:, :3], np.array(I), V[:, 3:6], V[:, 6:8]); r.C[:, :3] = np.float32(np.array(C)); T = r.P[r.I].astype(float); A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); r = weld(r.select(A > 2e-4)); out = mf.concat([rest, r]) if rest.nt else r
    out.tags = m.tags; return out, len(g), r.nt


def join(done):
    """Puts neighbors of the same shape back together while they stay convex: fewer triangles for the same picture."""
    again = True
    while again and len(done) > 1:
        again = False
        for i in range(len(done)):
            for j in range(i + 1, len(done)):
                if done[i][0] != done[j][0]:
                    continue
                m = fuse(done[i][1], done[j][1])
                if m is not None:
                    done[i] = (done[i][0], m); del done[j]; again = True; break
            if again:
                break
    return done


def fuse(a, b):
    A, B = np.round(a[:, -2:], 4), np.round(b[:, -2:], 4); n, k = len(a), len(b)
    for i in range(n):
        p, q = A[i], A[(i + 1) % n]
        for j in range(k):
            if (B[j] == q).all() and (B[(j + 1) % k] == p).all():
                ring = [a[(i + 1 + t) % n] for t in range(n)] + [b[(j + 2 + t) % k] for t in range(k - 2)]; R = np.array(ring); Q = R[:, -2:]; e0, e1 = Q - np.roll(Q, 1, 0), np.roll(Q, -1, 0) - Q; z = e0[:, 0] * e1[:, 1] - e0[:, 1] * e1[:, 0]; L = np.linalg.norm(e0, axis=1) * np.linalg.norm(e1, axis=1) + 1e-12; z = z / L
                if (z > -1e-5).all() or (z < 1e-5).all():
                    return R[np.abs(z) > 1e-5] if (np.abs(z) > 1e-5).sum() > 2 else None
    return None


def weld(m):
    k = np.concatenate([np.round(m.P * 1000), np.round(m.N * 100), np.round(m.UV * 1000), np.round(m.C * 128)], 1).astype(np.int64); _, idx, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); r = mf.Mesh(m.P[idx], inv.reshape(-1)[m.I], m.N[idx], m.UV[idx]); r.C[:] = m.C[idx]; return r


def mids(m):
    P = m.P.astype(float); c = P[m.I].mean(1); n = m.N[m.I].astype(float).mean(1); return c, n


# ================================================================================================= the ship
def floors(S, y, zones, half):
    """Paints the deck or the floor of the holds, zone by zone. The zones meet on straight lines, so the plates are cut there first."""
    done = 0
    for it in S.items("deck"):
        for (x0, x1, f) in zones:
            if f is None:
                continue
            c, n = mids(it.mesh); X = it.mesh.P[it.mesh.I][:, :, 0]; sel = (np.abs(c[:, 1] - y) < 0.06) & (n[:, 1] > 0.9) & (np.abs(c[:, 2]) < half) & (X.max(1) > x0 + 1e-3) & (X.min(1) < x1 - 1e-3)
            if not sel.any():
                continue
            clip = [(np.array(p), q) for p, q in f()]; frame = [(np.array([(x0, -40), (x1, -40), (x1, 40), (x0, 40)]), None)]; new, a, b = tattoo_zone(S, it.mesh, sel, clip, frame, x0, x1, GAIN.get(f.__name__, 1.0)); S.swap(it, new); done += 1; print("    %-8s %5d -> %5d triangles" % (f.__name__, a, b))
    return done


def tattoo_zone(S, m, sel, shapes, frame, x0, x1, gain=1.0):
    """Like tattoo, but nothing outside x0..x1 is touched: those parts are cut off first and keep their color."""
    g = m.select(sel); rest = m.select(~sel); parts, keep = [g], []
    for x, side in ((x0, 1), (x1, -1)):
        nxt = []
        for q in parts:
            a, b = halves(q, x); (nxt if side > 0 else keep).append(b); (keep if side > 0 else nxt).append(a)
        parts = [q for q in nxt if q is not None and q.nt]
    g = mf.concat(parts); out, a, b = tattoo(g, np.ones(g.nt, bool), lambda P: P[:, [0, 2]], shapes, lambda c: S.ink("deck", c, gain)); r = mf.concat([q for q in [rest, out] + keep if q is not None and q.nt]); r.tags = m.tags; return r, a, b


def halves(m, x):
    """(west of x, east of x)"""
    X = m.P[m.I][:, :, 0]; w, e = X.max(1) <= x + 1e-4, X.min(1) >= x - 1e-4; mid = ~(w | e)
    if not mid.any():
        return (m.select(w) if w.any() else None), (m.select(e) if e.any() else None)
    row = np.concatenate([m.P, m.N, m.UV, m.C, m.P[:, [0, 2]]], 1).astype(float); bags = ([], [])
    for t in m.I[mid]:
        a, b = split(row[t], np.array([x, 0.0]), np.array([0.0, 1.0]))                # left of a line that runs north is west
        for k, q in ((0, a), (1, b)):
            if q is not None and len(q) > 2:
                bags[k].append(q)
    out = []
    for k, sel in ((0, w), (1, e)):
        V, I = [], []
        for q in bags[k]:
            i0 = len(V); V += list(q); I += [(i0, i0 + i, i0 + i + 1) for i in range(1, len(q) - 1)]
        V = np.array(V); r = mf.Mesh(V[:, :3], np.array(I), V[:, 3:6], V[:, 6:8]); r.C[:] = np.float32(V[:, 8:12]); out.append(mf.concat([m.select(sel), r]) if sel.any() else r)
    return out


def bare(S):
    """The second coat's stencils and spills on deck and in the holds make room: two pictures on one floor are none."""
    n = 0
    for it in S.items("tide", "paint"):
        P = it.mesh.P[it.mesh.I].astype(float); c = P.mean(1); flat = np.ptp(P[:, :, 1], axis=1) < 0.02; k = flat & (np.abs(c[:, 2]) < 23.8) & (c[:, 0] > -150) & (c[:, 0] < 166) & (((c[:, 1] > DK + 0.005) & (c[:, 1] < DK + 0.06)) | ((c[:, 1] > HF + 0.005) & (c[:, 1] < HF + 0.06)))
        if k.any() and it.collide is None:
            n += int(k.sum()); S.swap(it, it.mesh.select(~k))
    print("  old stencils and spills lifted: %d triangles" % n)


def tower(S):
    """THE BOSUN. Outer walls at x 78 (face), z 20 and -20 (sides), x 108 (back); what lies flush on them gets the same color."""
    t = lambda c: S.ink("hull", c); tot = 0                                                                                                             # noqa: E731
    walls = [((0, 78.0, -1), lambda P: np.stack([-P[:, 2], P[:, 1]], 1), art.face()), ((0, 108.0, 1), lambda P: np.stack([P[:, 2], P[:, 1]], 1), art.back()), ((2, -20.0, -1), lambda P: np.stack([P[:, 0] - 93.0, P[:, 1]], 1), art.side(-1)), ((2, 20.0, 1), lambda P: np.stack([93.0 - P[:, 0], P[:, 1]], 1), art.side(1))]
    for it in S.items("hull"):
        for (ax, at, sg), flat, shapes in walls:
            c, n = mids(it.mesh); k = (np.abs(c[:, ax] - at) < 0.05) & (n[:, ax] * sg > 0.9) & (c[:, 1] > DK) & (c[:, 1] < 42.1) & (c[:, 0] > 77.9) & (c[:, 0] < 108.1) & (np.abs(c[:, 2]) < 20.1)
            if k.any():
                new, a, b = tattoo(it.mesh, k, flat, shapes, t); S.swap(it, new); tot += b; print("    tower %s %+d: %d -> %d triangles" % ("xyz"[ax], int(at), a, b))
        c, n = mids(it.mesh); k = (np.abs(np.abs(c[:, 2]) - 7.7) < 0.45) & (np.abs(n[:, 2]) > 0.9) & (c[:, 0] > 78.2) & (c[:, 0] < 107.8) & (c[:, 1] > DK) & (c[:, 1] < 30.0)
        if k.any():                                                          # the throat
            ribs = [(art.box(77, 109, 17, 31), art.BLOOD)] + [(art.arr([(x, 17), (x + 1.7, 17), (x + 2.6, 24), (x + 1.7, 31), (x, 31), (x + 0.9, 24)]), art.RED) for x in np.arange(80.5, 106, 4.4)]; new, a, b = tattoo(it.mesh, k, lambda P: P[:, [0, 1]], ribs, t); S.swap(it, new); print("    throat: %d -> %d" % (a, b))
    for it in S.items("deck"):                                               # his tongue, and the tower's tiles left and right of it
        c, n = mids(it.mesh); k = (np.abs(c[:, 1] - DK) < 0.06) & (n[:, 1] > 0.9) & (c[:, 0] > 78) & (c[:, 0] < 108) & (np.abs(c[:, 2]) < 20)
        if k.any():
            sh = [(art.box(70, 115, -25, 25), art.NAVY)] + [(art.box(x, x + 3.0, -25, 25), art.BONE) for x in np.arange(80, 108, 6.0)] + [(art.box(70, 115, -7.8, 7.8), art.BLOOD)] + art.inked([(70, -5.2), (99, -5.2), (103.2, -3.0), (104.6, 0), (103.2, 3.0), (99, 5.2), (70, 5.2)], art.RED, 0.5) + [(art.arr([(70, -0.35), (99, 0), (70, 0.35)]), art.BLOOD)]
            new, a, b = tattoo(it.mesh, k, lambda P: P[:, [0, 2]], sh, lambda q: S.ink("deck", q)); S.swap(it, new); print("    tongue and tiles: %d -> %d" % (a, b))


def last(S):
    """What was still gray after the first look: the raised foredeck, the tower's roof, the strips of deck beside it, the speakers, the casings of the engine, the room behind the nose."""
    d = lambda q: S.ink("deck", q)                                                                                                                       # noqa: E731
    floors(S, 21.0, ((-150.0, -129.0, art.snout),), 22.2)
    for it in S.items("iron"):                                               # the capstans: pupils
        P = it.mesh.P; k = ((P[:, 0] > -145.0) & (P[:, 0] < -141.8) & (P[:, 1] > 21.2) & (P[:, 1] < 23.3) & (np.abs(P[:, 2]) > 7.2) & (np.abs(P[:, 2]) < 10.6))[it.mesh.I].all(1)
        if k.any():
            r = it.mesh.select(k); r.C[:, :3] = np.float32(S.ink("iron", "#1c1730")); m = mf.concat([it.mesh.select(~k), r]); m.tags = it.mesh.tags; S.swap(it, m); print("    capstans: %d triangles" % k.sum())
        c, n = mids(it.mesh)
        for sg in (-1, 1):
            c, n = mids(it.mesh); k = (np.abs(c[:, 2] - 19.2 * sg) < 0.06) & (n[:, 2] * sg < -0.9) & (c[:, 1] > DK) & (c[:, 1] < 25.6) & (c[:, 0] > -97.3) & (c[:, 0] < -66.7)
            if k.any():
                X = it.mesh.P[it.mesh.I[k]][:, :, 0]; mid = np.unique(np.round((X.min(1) + X.max(1)) / 2, 2)); new, a, b = tattoo(it.mesh, k, lambda P: P[:, [0, 1]], art.cones(mid), lambda q: S.ink("iron", q)); S.swap(it, new); print("    speakers at %s: %d -> %d" % (mid, a, b))
    for it in S.items("deck"):
        c, n = mids(it.mesh); k = (np.abs(c[:, 1] - 42.0) < 0.06) & (n[:, 1] > 0.9) & (c[:, 0] > 78) & (c[:, 0] < 108) & (np.abs(c[:, 2]) < 20)
        if k.any():
            new, a, b = tattoo(it.mesh, k, lambda P: P[:, [0, 2]], art.roof(), d); S.swap(it, new); print("    roof: %d -> %d" % (a, b))
    strip = [(art.box(76, 110, -25, 25), art.NAVY)] + [(art.box(x, x + 3.0, -25, 25), art.BONE) for x in np.arange(80, 108, 6.0)]
    for it in S.items("deck"):
        c, n = mids(it.mesh); X = it.mesh.P[it.mesh.I][:, :, 0]; k = (np.abs(c[:, 1] - DK) < 0.06) & (n[:, 1] > 0.9) & (X.min(1) > 77.9) & (X.max(1) < 108.1) & (np.abs(c[:, 2]) > 20) & (np.abs(c[:, 2]) < 24.1)
        if k.any():
            new, a, b = tattoo(it.mesh, k, lambda P: P[:, [0, 2]], strip, d); S.swap(it, new); print("    strips beside the tower: %d -> %d" % (a, b))
    for it in S.items("paint"):
        for z, sg, y0, y1, up, col in ((-10.6, 1, 2.8, 5.8, True, art.RED), (10.2, -1, 0.4, 5.8, False, "#1f7a52")):
            c, n = mids(it.mesh); k = (np.abs(c[:, 2] - z) < 0.06) & (n[:, 2] * sg > 0.9) & (c[:, 0] > 71) & (c[:, 0] < 105) & (c[:, 1] > y0) & (c[:, 1] < y1)
            if k.any():
                new, a, b = tattoo(it.mesh, k, lambda P: P[:, [0, 1]], art.jaw(y0, y1, up, col), lambda q: S.ink("paint", q, 0.8)); S.swap(it, new); print("    casing at %.1f: %d -> %d" % (z, a, b))


def boxes(S):
    """Three containers with faces."""
    for n_, (x, z, along) in enumerate(((-3.5, -18.8, 0), (30.5, -5.0, 2), (66.0, -8.0, 0))):
        for it in S.items("iron"):
            P = it.mesh.P.astype(float); q = np.stack([P[:, 0] - x, P[:, 1] - DK, P[:, 2] - z], 1); q = q if along == 2 else q[:, [2, 1, 0]]; ok = (np.abs(q[:, 0]) < 1.36) & (q[:, 1] > -0.02) & (q[:, 1] < 2.66) & (np.abs(q[:, 2]) < 3.1); k = ok[it.mesh.I].all(1); c = q[it.mesh.I].mean(1)
            if not k.any():
                continue
            c = q[it.mesh.I].mean(1); fold = k & (np.abs(c[:, 0]) > 1.21); base = np.float32(S.ink("iron", (art.PINK, art.MINT, art.GOLD)[n_]))
            m = it.mesh.select(~fold); c0 = c; c = c[~fold]; box = k[~fold]; r = m.select(box); r.C[:, :3] = base * 0.8; new = [m.select(~box), r]
            if (fold & (np.abs(c0[:, 0]) < 1.225)).any():
                for sg in (-1, 1):                                           # the folded sheets give way to flat ones, a hand's breadth further out than the folds were
                    o = np.array([x, DK, z]); u = np.array([1.0, 0, 0]) * sg if along == 0 else np.array([0, 0, -1.0]) * sg; n = np.array([0, 0, 1.0]) * -sg if along == 0 else np.array([1.0, 0, 0]) * -sg; P4 = np.array([o + n * 1.325 + u * a + UP * h for a, h in ((-3.05, 0.06), (3.05, 0.06), (3.05, 2.6), (-3.05, 2.6))]); f = mf.Mesh(P4, np.array([[0, 1, 2], [0, 2, 3]]), np.tile(n, (4, 1)), np.array([(-3.05, 0.06), (3.05, 0.06), (3.05, 2.6), (-3.05, 2.6)]))
                    if (np.cross(P4[1] - P4[0], P4[2] - P4[0]) @ n) * WIND < 0:
                        f.I = f.I[:, ::-1].copy()
                    f, a_, b_ = tattoo(f, np.ones(2, bool), lambda P, o=o, u=u: np.stack([(P - o) @ u, P[:, 1] - DK], 1), art.crate_face(6.1, n_), lambda h: S.ink("iron", h), 0.0); new.append(f)
            m = mf.concat([w for w in new if w.nt]); m.tags = it.mesh.tags; a_ = it.mesh.nt; S.swap(it, m); print("    container %d: %d -> %d triangles" % (n_, a_, m.nt))


def stripes(S):
    """Hatch lids and funnels in the colors of their zone."""
    G = S.G; lids = {-34.0: (art.BONE, art.RED), 2.0: (art.INK, art.PINK), 40.0: (art.FLAME, art.RED)}
    for it in S.items("hull"):
        for (x0, x1, z0, z1) in G["HATCH"][1:4]:
            c, n = mids(it.mesh); k = (c[:, 0] > x0) & (c[:, 0] < x1) & (np.abs(c[:, 2]) > z1 + 0.6) & (np.abs(c[:, 2]) < z1 + 4.6) & (c[:, 1] > DK + 0.2) & (c[:, 1] < DK + 5.6)
            if k.any():
                a_, b_ = lids[x0]; sh = [(art.box(x0 - 2, x1 + 2, 10, 30), a_)] + [(art.arr([(x, 17), (x + 2.2, 17), (x + 5.2, 24.5), (x + 3.0, 24.5)]), b_) for x in np.arange(x0 - 5.0, x1 + 1, 4.4)]; new, a, b = tattoo(it.mesh, k, lambda P: P[:, [0, 1]], sh, lambda h: S.ink("hull", h)); S.swap(it, new); print("    lids at %d: %d -> %d" % (x0, a, b))
        c, n = mids(it.mesh); k = (np.hypot(c[:, 0] - 118, np.abs(c[:, 2]) - 12.5) < 4.2) & (c[:, 1] > DK) & (c[:, 1] < 43.4)
        if k.any():
            sh = [(art.box(-9, 9, 10, 60), art.INK)] + [(art.box(-9, 9, y, y + 2.0), art.MINT) for y in (21.0, 26.5)] + [(art.box(-9, 9, 41.0, 45), art.RED)]; new, a, b = tattoo(it.mesh, k, lambda P: np.stack([np.arctan2(P[:, 0] - 118, np.abs(P[:, 2]) - 12.5), P[:, 1]], 1), sh, lambda h: S.ink("hull", h)); S.swap(it, new); print("    funnels: %d -> %d" % (a, b))
    for it in S.items("deck"):                                               # the helipad's rim round its eye
        c, n = mids(it.mesh); k = (np.abs(c[:, 1] - 22.2) < 0.1) & (n[:, 1] > 0.9) & (np.hypot(c[:, 0] - 146, c[:, 2]) < 13.2)
        if k.any():
            seg = [(art.oval(146, 0, 14, 14, 20), art.BONE), (art.oval(146, 0, 11.6, 11.6, 20), art.RED)]; new, a, b = tattoo(it.mesh, k, lambda P: P[:, [0, 2]], seg, lambda h: S.ink("deck", h)); S.swap(it, new); print("    helipad: %d -> %d" % (a, b))
        c, n = mids(it.mesh); k = (np.abs(c[:, 1] - 18.35) < 0.05) & (n[:, 1] > 0.9) & (np.abs(c[:, 0] + 82) < 22.1) & (np.abs(c[:, 2]) < 15.1)
        if k.any():                                                          # the stage's own margin stays the darkest thing on deck
            r = it.mesh.select(k); r.C[:, :3] = np.float32(S.ink("deck", art.NIGHT)); new = mf.concat([it.mesh.select(~k), r]); new.tags = it.mesh.tags; S.swap(it, new)


def buried(S):
    """Drops what nobody can ever see: triangles that lie inside another solid. From each of four points of such a triangle every ray meets the inside of a skin."""
    import time
    from mapforge.raycast import BVH
    t0 = time.time(); skip = {S.MAT[k].name for k in ("glow", "beam", "decal", "cloth", "grate", "tide", "mural", "moon", "sea") if k in S.MAT}; its = [it for it in S.s.items if it.visible and it.mesh.nt and S.s.mats[it.mat].name not in skip and not getattr(it, "two_sided", False) and S.s.mats[it.mat].transparency in (None, "", "opaque", 0)]
    T = np.concatenate([it.mesh.P[it.mesh.I] for it in its]).astype(np.float32); N = np.concatenate([it.mesh.N[it.mesh.I].mean(1) for it in its]).astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).astype(float); n *= np.sign((n * N).sum(1))[:, None]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; bvh = BVH(T); r = np.random.default_rng(5); hid = np.ones(len(T), bool); rays = 0
    for w in ((1 / 3, 1 / 3, 1 / 3), (0.94, 0.03, 0.03), (0.03, 0.94, 0.03), (0.03, 0.03, 0.94)):
        for _ in range(12):
            i = np.flatnonzero(hid)
            if not len(i):
                break
            d = r.normal(size=(len(i), 3)); d /= np.linalg.norm(d, axis=1)[:, None]; f = (d * n[i]).sum(1); d = d - np.minimum(f, 0)[:, None] * 2 * n[i]; d = d + 0.05 * n[i]; d /= np.linalg.norm(d, axis=1)[:, None]; p = (T[i] * np.array(w)[None, :, None]).sum(1) + n[i] * 0.004; _, tri, _, _ = bvh.intersect(p.astype(np.float32), d.astype(np.float32), 200.0); rays += len(i); hid[i] = (tri >= 0) & ((n[np.maximum(tri, 0)] * d).sum(1) > 0)
    at = 0; by = {}
    for it in its:
        k = hid[at:at + it.mesh.nt]; at += it.mesh.nt
        if k.any():
            by[S.s.mats[it.mat].name] = by.get(S.s.mats[it.mat].name, 0) + int(k.sum()); tags = it.mesh.tags; m = it.mesh.select(~k); m.tags = tags; S.swap(it, m)
    print("  buried in something solid: %d of %d triangles, %s (%d rays, %.1f s)" % (hid.sum(), len(T), by, rays, time.time() - t0))


def slim(m, longest=2.6, rim=True):
    """Corners that cutting left behind in the middle of a flat piece go again (a corner slides onto a neighbor when nothing visible changes);
    (copied from coat_indoor.py: importing that file would also change how collision is split)
    no edge gets longer than `longest`, so the lamps still find corners to shine on."""
    P = m.P.astype(float); n = m.N.astype(float); T = [list(map(int, t)) for t in m.I]; at = [set() for _ in range(len(P))]
    for i, t in enumerate(T):
        for v in t:
            at[v].add(i)
    ax = np.abs(n).argmax(1); flat = [P[i][[(ax[i] + 1) % 3, (ax[i] + 2) % 3]].tolist() for i in range(len(P))]; UV = m.UV.astype(float).tolist(); gone = [False] * len(T); limit = longest ** 2
    area = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])                        # noqa: E731
    for _ in range(14):
        moved = 0
        for v in range(len(P)):
            ring = at[v]
            if not ring:
                continue
            edge = {}
            for i in ring:
                for w in T[i]:
                    if w != v:
                        edge[w] = edge.get(w, 0) + 1
            if any(c > 2 for c in edge.values()):
                continue
            rimv = [w for w, c in edge.items() if c == 1]
            if len(rimv) not in (0, 2) or (rimv and not rim):
                continue
            pv = flat[v]
            if rimv:                                                     # on the rim only a corner in the middle of a straight line may go
                a, b = flat[rimv[0]], flat[rimv[1]]; long = math.hypot(b[0] - a[0], b[1] - a[1])
                if long < 1e-6 or abs(area(a, b, pv)) / long > 1e-3 or (pv[0] - a[0]) * (pv[0] - b[0]) + (pv[1] - a[1]) * (pv[1] - b[1]) > 0:
                    continue
            best = None
            for w in (rimv or edge):
                pw = flat[w]; bad = False; worst = 0.0
                for i in ring:
                    t = T[i]
                    if w in t:
                        continue
                    q = [flat[x] for x in t]; r = [pw if x == v else flat[x] for x in t]; s0, s1 = area(*q), area(*r)
                    if s0 * s1 <= 0 or abs(s1) < 2e-4:
                        bad = True; break
                    for x in range(3):
                        d = (r[x][0] - r[x - 1][0]) ** 2 + (r[x][1] - r[x - 1][1]) ** 2; worst = max(worst, d)
                    d = [(r[x][0] - r[x - 1][0]) ** 2 + (r[x][1] - r[x - 1][1]) ** 2 for x in range(3)]
                    if abs(s1) / max(d) < 0.02 <= abs(s0) / max((q[x][0] - q[x - 1][0]) ** 2 + (q[x][1] - q[x - 1][1]) ** 2 for x in range(3)):
                        bad = True; break
                    k = t.index(v); a, b = t[(k + 1) % 3], t[(k + 2) % 3]; A, B, C = q[k], flat[a], flat[b]; den = area(A, B, C); l1, l2 = area(A, pw, C) / den, area(A, B, pw) / den      # the picture at w must be what this triangle says it is
                    if any(abs(UV[v][c] + l1 * (UV[a][c] - UV[v][c]) + l2 * (UV[b][c] - UV[v][c]) - UV[w][c]) > 6e-4 for c in (0, 1)):
                        bad = True; break
                if not bad and (worst <= limit) and (best is None or worst < best[0]):
                    best = (worst, w)
            if best is None:
                continue
            w = best[1]; moved += 1
            for i in list(ring):
                if w in T[i]:
                    gone[i] = True
                    for x in T[i]:
                        at[x].discard(i)
                else:
                    T[i][T[i].index(v)] = w; at[w].add(i)
            at[v] = set()
        if not moved:
            break
    I = np.array([t for t, g in zip(T, gone) if not g], np.int64).reshape(-1, 3); u, inv = np.unique(I, return_inverse=True); r = mf.Mesh(m.P[u], inv.reshape(-1, 3), m.N[u], m.UV[u]); r.C[:] = m.C[u]; return r


def lean(S, longest_=None, only=None):
    """Corners in the middle of flat, evenly painted pieces go: the triangles are needed where the paint changes and, later, where the light does."""
    for key, longest in (("deck", 10.0), ("hull", 10.0), ("inner", 12.0), ("conc", 14.0)) + EXTRA:
        if only and key not in only:
            continue
        longest = longest_ or longest
        a = b = 0
        for it in S.items(key):
            if it.mesh.nt > 60:
                a += it.mesh.nt; tags = it.mesh.tags; m = slim(weld(it.mesh), longest); m.tags = tags; S.swap(it, m); b += m.nt
        print("  lean %-6s %d -> %d" % (key, a, b))


def lights(G):
    """Work lights over the paintings (they only exist in the light bake)."""
    for (x, z, col, pw) in ((-138, 0, "#e6f4ff", 420), (-112, 15, "#e6f4ff", 160), (-112, -15, "#e6f4ff", 160), (-50, 0, "#dfe6ff", 320), (-24, 17, "#fff0d8", 220), (-24, -17, "#fff0d8", 220), (0, 0, "#ffe0ea", 240), (12, 18, "#ffe0ea", 200), (12, -18, "#ffe0ea", 200), (36, 0, "#ffe2b8", 260), (61, 0, "#ffd8a0", 300), (48, 17, "#ffd8a0", 180), (48, -17, "#ffd8a0", 180), (128, 0, "#dcfff2", 200), (158, 12, "#dcfff2", 200), (158, -12, "#dcfff2", 200)):
        G["lamp"]((x, 29.0, z), col, pw, 34)
    for z in (-12, 0, 12):
        G["lamp"]((63.0, 31.0, z), "#fff0dc", 330, 34)
    for q in (-1, 1):
        G["lamp"]((93.0, 33.0, q * 33.0), "#fff0dc", 260, 30)
    G["lamp"]((121.0, 31.0, 0.0), "#e4fff6", 240, 30)


def coat(G):
    global WIND
    c1.coat(G); old = np.asarray(G["MAT"]["inner"].mean_albedo()[:3], float); G["tg"].GENERATORS.update(hull3_plate=rm.plate); M = G["MAT"]["inner"]; M.gen, M.params = "hull3_plate", dict(rev=cb.hashlib.sha1(open(rm.__file__, "rb").read()).hexdigest()[:10]); M._tex = None; S = Scene(G)
    k = old / np.asarray(M.mean_albedo()[:3], float); print("  the drawn plate: corners x %s" % np.round(k, 3))                                             # what is not painted keeps its brightness
    for it in S.s.items:
        if it.visible and S.s.mats[it.mat] is M:
            it.mesh.C[:, :3] = np.float32(it.mesh.C[:, :3] * k)
    q = S.items("deck")[0].mesh; T = q.P[q.I].astype(float); WIND = float(np.sign((np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * q.N[q.I].mean(1)).sum())); s = S.s; bare(S); floors(S, DK, art.DECK, 24.1); floors(S, HF, art.HOLD, 22.1); tower(S); boxes(S); stripes(S); last(S); lean(S, 12.0, ("inner",)); rm.paint(S, tattoo, halves, mids, mf); [f(S) for f in MORE]; buried(S); lean(S); lights(G); vis = {}
    for it in s.items:
        if it.visible:
            vis[s.mats[it.mat].name] = vis.get(s.mats[it.mat].name, 0) + it.mesh.nt
    n = sum(vis.values()); G["GEO_LIMIT"] += max(0, S.b); G["TRI_BUDGET"] = TOTAL; print("  third coat: %+d triangles, %+.0f KiB; %d in view before the light is refined, room for %d more" % (S.t, S.b / 1024, n, TOTAL - n)); coat.S = S
    if DRY:
        print("  dry:", vis); raise SystemExit("dry run ends here")


def trim(G, out):
    c1.trim(G, out); man = json.load(open(os.path.join(out, "map.json"))); print("  third coat: textures %.1f MB, %d materials" % (cb.textures_mb(out), len(man["materials"])))


if __name__ == "__main__":
    args = list(sys.argv[1:]); draw = any(a.startswith("--draw=") for a in args); sys.argv = [sys.argv[0]] + (args if draw else ["--no-preview"] + [a for a in args if a == "--check"]); G = cb.run(SLUG, __file__, coat, trim); look = [a for a in args if a.startswith("--look")]
    if look:
        only = look[0].partition("=")[2]; shots = [dict(q, width=960, height=540) for q in json.load(open(os.path.join(LANE, "shots.json")))["shots"] if not only or any(q["name"].startswith(o) for o in only.split(","))]; G["draw"](shots, 1.0)
