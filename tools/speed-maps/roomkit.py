#!/usr/bin/env python3
"""roomkit - the shared kit for Warp Speed's indoor combat maps (0.3.0): NO VACANCY, HOT WAX, GRAVE SHIFT.

A map script describes a building as letters on a 2.5 m grid, one drawing per floor, plus a list of openings and holes.
The kit turns that into walls with two different faces, floors, ceilings and broken rims; checks the "not a maze" rules
of BRIEF-closequarters.md; draws the plan; bakes lamps, sky and two bounces into vertex colors; renders eye-level
pictures close to the headset look; flies the jump pads; runs the game's own bots offline; and installs the map.
How to use it: FORMAT-roomkit.md. Uses mapforge read-only and never calls its install(). Imports nothing from other maps.
"""
import contextlib
import hashlib
import inspect
import json
import math
import os
import shutil
import subprocess
import sys
import time

import numpy as np

sys.path.insert(0, os.path.expanduser("~/ashfall/tools/mapforge"))
import mapforge as mf  # noqa: E402
from mapforge import texgen as tg  # noqa: E402
from mapforge import noise as nz  # noqa: E402
from mapforge import writer as mf_writer  # noqa: E402
from mapforge.mesh import rot_x, rot_y, rot_z, translate, look_rotation  # noqa: E402,F401

HERE = os.path.dirname(os.path.abspath(__file__))
SPEED = os.path.abspath(os.path.join(HERE, "..", ".."))
MAPS = os.path.join(SPEED, "Assets", "StreamingAssets", "PlayableR23", "Maps")
CAMPAIGN = os.path.expanduser("~/ashfall/campaign/speed")
G = 9.8
JOBS = 6

_split_original = mf_writer._split
mf_writer._split = lambda I, P, cell, most: _split_original(I, P, -1, most)      # one chunk per group, in this process only


# =============================================================================================== small helpers
def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-12)


def unit_rows(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def rgb(c):
    return np.asarray(tg.rgb(c) if isinstance(c, str) else c, np.float64)


def colored(mesh, c):
    mesh.C[:, :3] = rgb(c).astype(np.float32)
    return mesh


def cuts(a, b, step, extra=()):
    """Grid lines from a to b about `step` apart that always include the `extra` positions."""
    keys = sorted({float(a), float(b)} | {float(e) for e in extra if a < e < b})
    out = [keys[0]]
    for p, q in zip(keys[:-1], keys[1:]):
        n = max(1, int(round((q - p) / step)))
        out += list(p + (q - p) * np.arange(1, n + 1) / n)
    return np.array(out)


def merge_cells(full, at, thick, idx):
    """Cover the whole cells of a plate with the largest flat rectangles (every grid point within 1.5 cm of its bilinear place)."""
    W = [at(0.0)] + ([at(-thick)] if thick > 0 else []); left = full.copy(); out = []; nu, nv = full.shape

    def flat(i0, i1, j0, j1):
        a = np.linspace(0, 1, i1 - i0 + 1)[:, None, None]; b = np.linspace(0, 1, j1 - j0 + 1)[None, :, None]
        for w in W:
            g = w[i0:i1 + 1, j0:j1 + 1]; e, f, h, k = g[0, 0], g[-1, 0], g[-1, -1], g[0, -1]
            n = np.cross(f - e, k - e); n = n / max(np.linalg.norm(n), 1e-9)
            if abs((h - e) @ n) > 0.015 or np.abs((g - e) @ n).max() > 0.015:
                return False
            for s0, s1, r in ((e, k, g[0]), (f, h, g[-1]), (e, f, g[:, 0]), (k, h, g[:, -1])):    # the four sides must be straight
                d = s1 - s0; d = d / max(np.linalg.norm(d), 1e-9); q = r - s0
                if np.linalg.norm(q - np.outer(q @ d, d), axis=1).max() > 0.015:
                    return False
        return True

    for i in range(nu):
        for j in range(nv):
            if not left[i, j]:
                continue
            i1, j1 = i + 1, j + 1
            while j1 < nv and left[i, j1] and flat(i, i1, j, j1 + 1):
                j1 += 1
            while i1 < nu and left[i1, j:j1].all() and flat(i, i1 + 1, j, j1):
                i1 += 1
            left[i:i1, j:j1] = False; a, b, d, e = idx[(i, j)], idx[(i1, j)], idx[(i1, j1)], idx[(i, j1)]; out += [(a, b, d), (a, d, e)]
    return out


def coarser(full, us, vs, step, node, center):
    """Big tiles where nothing is cut. The fine grid lines a ragged hole needs run through the whole plate; away from the hole
    whole blocks of up to `step` meters become one tile. A tile beside fine cells keeps their corners on its edge (a fan round
    its middle), so there are no T-shaped joints. Returns the triangles and the cells they cover."""
    def stops(a):
        k = [0]
        while k[-1] < len(a) - 1:
            q = int(np.searchsorted(a, a[k[-1]] + step + 1e-6, "right")) - 1; k.append(max(q, k[-1] + 1))
        return k
    A, B = stops(us), stops(vs); big = np.array([[full[A[p]:A[p + 1], B[q]:B[q + 1]].all() for q in range(len(B) - 1)] for p in range(len(A) - 1)], bool); done = np.zeros_like(full); out = []
    fine = lambda p, q: 0 <= p < big.shape[0] and 0 <= q < big.shape[1] and not big[p, q]                       # noqa: E731
    for p, q in zip(*np.nonzero(big)):
        i0, i1, j0, j1 = A[p], A[p + 1], B[q], B[q + 1]; done[i0:i1, j0:j1] = True
        ring = [(i, j0) for i in (range(i0, i1) if fine(p, q - 1) else (i0,))] + [(i1, j) for j in (range(j0, j1) if fine(p + 1, q) else (j0,))] + [(i, j1) for i in (range(i1, i0, -1) if fine(p, q + 1) else (i1,))] + [(i0, j) for j in (range(j1, j0, -1) if fine(p - 1, q) else (j1,))]
        c = [node(*k) for k in ring]
        if len(c) == 4:
            out += [(c[0], c[1], c[2]), (c[0], c[2], c[3])] if (p + q) % 2 else [(c[0], c[1], c[3]), (c[1], c[2], c[3])]
        else:
            m = center(((us[i0] + us[i1]) / 2, (vs[j0] + vs[j1]) / 2)); out += [(c[k], c[(k + 1) % len(c)], m) for k in range(len(c))]
    return out, done


def sheet(us, vs, M, field=None, mask=None, thick=0.0, rim_outer=True, flip=False, step=None):
    """A plate over a (u, v) grid with rectangular holes (`mask(uc, vc)` True = keep the cell) and ragged holes (`field(u, v)`
    > 0 = keep, cut by marching squares). M(u, v, w) -> world points; w runs from 0 (front) to -thick (back).
    Returns front, back and rim meshes with UVs in metres. Front normals follow dM/dw (or its opposite with flip)."""
    us, vs = np.asarray(us, float), np.asarray(vs, float)
    nu, nv = len(us), len(vs)
    U, Vv = np.meshgrid(us, vs, indexing="ij")
    Fv = np.ones_like(U) if field is None else np.asarray(field(U, Vv), float)
    Fv = np.where(np.abs(Fv) < 1e-5, 1e-5, Fv)
    keep = np.ones((nu - 1, nv - 1), bool)
    if mask is not None:
        keep = np.asarray(mask((us[:-1, None] + us[1:, None]) / 2 + 0 * vs[None, :-1], (vs[None, :-1] + vs[None, 1:]) / 2 + 0 * us[:-1, None]), bool)
    pts, idx, tris, full, part = [], {}, [], np.zeros((nu - 1, nv - 1), bool), []

    def node(i, j):
        k = (i, j)
        if k not in idx:
            idx[k] = len(pts); pts.append((us[i], vs[j]))
        return idx[k]

    def cross(a, b):
        k = (a, b) if a < b else (b, a)
        if k not in idx:
            fa, fb = Fv[k[0]], Fv[k[1]]
            t = float(np.clip(fa / (fa - fb), 0.06, 0.94))
            idx[k] = len(pts)
            pts.append((us[k[0][0]] * (1 - t) + us[k[1][0]] * t, vs[k[0][1]] * (1 - t) + vs[k[1][1]] * t))
        return idx[k]

    done = np.zeros_like(full); solid_at = Fv > 0
    if step is not None:
        def center(p):
            pts.append(p); return len(pts) - 1
        big, done = coarser(keep & solid_at[:-1, :-1] & solid_at[1:, :-1] & solid_at[1:, 1:] & solid_at[:-1, 1:], us, vs, step, node, center); tris += big
    for i, j in zip(*np.nonzero(keep)):
        c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        s_ = [Fv[k] > 0 for k in c]
        if all(s_):
            a, b, d, e = (node(*k) for k in c); full[i, j] = True
            if done[i, j]:
                continue
            tris += [(a, b, d), (a, d, e)] if (i + j) % 2 else [(a, b, e), (b, d, e)]
        elif any(s_):
            if s_[0] == s_[2] and s_[1] == s_[3]:                      # saddle: two separate corners
                for q in range(4):
                    if s_[q]:
                        tris.append((node(*c[q]), cross(c[q], c[(q + 1) % 4]), cross(c[(q - 1) % 4], c[q]))); part.append(tris[-1])
                continue
            poly = []
            for q in range(4):
                if s_[q]:
                    poly.append(node(*c[q]))
                if s_[q] != s_[(q + 1) % 4]:
                    poly.append(cross(c[q], c[(q + 1) % 4]))
            new = [(poly[0], poly[q], poly[q + 1]) for q in range(1, len(poly) - 1)]; tris += new; part += new
    p2 = np.array(pts, float).reshape(-1, 2); I = np.array(tris, int).reshape(-1, 3)
    if len(I) == 0:
        return mf.Mesh(), mf.Mesh(), mf.Mesh()
    P0 = np.asarray(M(p2[:, 0], p2[:, 1], np.zeros(len(p2))), float)
    e_ = 1e-3
    N0 = np.asarray(M(p2[:, 0], p2[:, 1], np.full(len(p2), e_)), float) - P0
    N0 /= np.maximum(np.linalg.norm(N0, axis=1, keepdims=True), 1e-12)
    if flip:
        N0 = -N0
    fn = np.cross(P0[I[:, 1]] - P0[I[:, 0]], P0[I[:, 2]] - P0[I[:, 0]])
    bad = (fn * N0[I[:, 0]]).sum(1) < 0
    I[bad] = I[bad][:, ::-1]
    front = _used(mf.Mesh(P0, I, N0, p2))
    Ic = np.array(merge_cells(full, lambda w: np.asarray(M(U.ravel(), Vv.ravel(), np.full(nu * nv, w)), float).reshape(nu, nv, 3), thick, idx) + part, int).reshape(-1, 3)
    bad = (np.cross(P0[Ic[:, 1]] - P0[Ic[:, 0]], P0[Ic[:, 2]] - P0[Ic[:, 0]]) * N0[Ic[:, 0]]).sum(1) < 0; Ic[bad] = Ic[bad][:, ::-1]
    front.tags = dict(solid=mf.Mesh(P0, Ic, N0, p2))                        # what the player bumps into: the same plate in far fewer triangles
    if thick <= 0:
        return front, mf.Mesh(), mf.Mesh()
    P1 = np.asarray(M(p2[:, 0], p2[:, 1], np.full(len(p2), -thick)), float)
    back = _used(mf.Mesh(P1, I[:, ::-1].copy(), -N0, p2)); back.tags = dict(solid=mf.Mesh(P1, Ic[:, ::-1].copy(), -N0, p2))
    ed = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]])
    key = np.sort(ed, 1)
    _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    b = ed[cnt[inv.reshape(-1)] == 1]
    if not rim_outer:
        tol = 1e-6
        on = lambda k, v: (np.abs(p2[b[:, 0], k] - v) < tol) & (np.abs(p2[b[:, 1], k] - v) < tol)  # noqa: E731
        b = b[~(on(0, us[0]) | on(0, us[-1]) | on(1, vs[0]) | on(1, vs[-1]))]
    if len(b) == 0:
        return front, back, mf.Mesh()
    nxt, left, order = {int(q[0]): k for k, q in enumerate(b)}, set(range(len(b))), []                          # one edge after the other, loop by loop
    while left:
        k = min(left)
        while k in left:
            left.discard(k); order.append(k); k = nxt.get(int(b[k][1]), -1)
    b = b[order]; e = P0[b[:, 1]] - P0[b[:, 0]]; L = np.linalg.norm(e, axis=1); acc = np.concatenate([[0], np.cumsum(L)]); n = np.cross(e, P1[b[:, 0]] - P0[b[:, 0]]); n = -n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    Pr, Nr, UVr, Ir, last = [], [], [], [], None
    for k, (i, j) in enumerate(b):
        if last is None or b[k - 1][1] != i or n[k - 1] @ n[k] < 0.55:       # a sharp corner, or a new loop
            last = len(Pr); Pr += [P0[i], P1[i]]; Nr += [n[k], n[k]]; UVr += [(acc[k], 0), (acc[k], thick)]
        else:
            Nr[last] = Nr[last + 1] = n[k - 1] + n[k]
        q = len(Pr); Pr += [P0[j], P1[j]]; Nr += [n[k], n[k]]; UVr += [(acc[k + 1], 0), (acc[k + 1], thick)]; Ir += [(last, q + 1, q), (last, last + 1, q + 1)]; last = q
    rim = mf.Mesh(np.array(Pr), np.array(Ir), unit_rows(np.array(Nr)), np.array(UVr))
    return front, back, rim


def _used(m):
    """The mesh without the points no triangle needs."""
    k, inv = np.unique(m.I, return_inverse=True); return mf.Mesh(m.P[k], inv.reshape(-1, 3), m.N[k], m.UV[k])


def sound_mesh(m):
    """Without triangles of no size (the poles of a flat-shaded sphere) and without normals of no length."""
    P = m.P[m.I].astype(float); keep = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) > 1e-10
    if not keep.all():
        k, inv = np.unique(m.I[keep], return_inverse=True); q = mf.Mesh(m.P[k], inv.reshape(-1, 3), m.N[k], m.UV[k]); q.C[:] = m.C[k]; q.tags = m.tags; m = q
    bad = ~(np.linalg.norm(m.N, axis=1) > 0.5); m.N[bad] = (0, 1, 0); return m


def plane_map(o, u, v, n):
    """Affine map for sheet(): origin o, unit axes u and v, front normal n."""
    o, u, v, n = (np.asarray(a, float) for a in (o, u, v, n))
    return lambda a, b, w: o + np.outer(a, u) + np.outer(b, v) + np.outer(w, n)


def rect_mask(*rects):
    """Keep cells that are outside every (u0, u1, v0, v1) rectangle."""
    def f(u, v):
        k = np.ones(np.broadcast(u, v).shape, bool)
        for (a, b, c, d) in rects:
            k &= ~((u > a) & (u < b) & (v > c) & (v < d))
        return k
    return f


def ragged(cu, cv, ru, rv, seed, rough=0.16, scale=6.0):
    """Signed field of a burnt hole: > 0 outside a noisy ellipse (metres, roughly)."""
    def f(u, v):
        du, dv = (np.asarray(u) - cu) / ru, (np.asarray(v) - cv) / rv
        r = np.hypot(du, dv)
        n = nz.fbm2(np.asarray(u) / scale + seed * 3.1, np.asarray(v) / scale - seed * 1.7, 3, seed=seed)
        return (r - 1 - rough * 1.7 * n) * min(ru, rv)
    return f



def slim(m, widest=0.46):
    """Bars and slats up to a hand's width share their eight corners (24 vertices become 8); nobody can see the softened edge."""
    c, R, h = m.tags["obbs"][0]; h = np.asarray(h, float); o = np.argsort(-h)
    if 2 * h[o[1]] > widest:
        return m
    L = (m.P.astype(float) - c) @ R; k = np.round(L / np.maximum(h, 1e-6)).astype(int); _, idx, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    if len(idx) != 8:
        return m
    N_ = np.sign(k[idx]).astype(float); N_[:, o[0]] *= 0.25; N_ = N_ @ np.asarray(R).T; N_ /= np.linalg.norm(N_, axis=1, keepdims=True); l = L[idx]
    r = mf.Mesh(m.P[idx], inv.reshape(-1)[m.I], N_, np.stack([l[:, o[0]] + h[o[0]], l[:, o[1]] + l[:, o[2]]], 1)); r.C[:] = m.C[idx]; r.tags = m.tags
    return r



def plate(m, thin=0.105):
    """Boards and panels: both big faces keep their own flat shading, the narrow rim borrows their corners (8 vertices for 24)."""
    c, R, h = m.tags["obbs"][0]; h = np.asarray(h, float); o = np.argsort(-h)
    if 2 * h[o[2]] > thin:
        return m
    L = (m.P.astype(float) - c) @ R; k = np.round(L / np.maximum(h, 1e-6)).astype(int); _, idx, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    if len(idx) != 8:
        return m
    N_ = np.zeros((8, 3)); N_[:, o[2]] = np.sign(k[idx][:, o[2]]); l = L[idx]
    r = mf.Mesh(m.P[idx], inv.reshape(-1)[m.I], N_ @ np.asarray(R).T, np.stack([l[:, o[0]] + h[o[0]], l[:, o[1]]], 1)); r.C[:] = m.C[idx]; r.tags = m.tags
    return r


def octa(p, r, ry=None):
    ry = r if ry is None else ry
    V_ = np.array([[r, 0, 0], [0, 0, r], [-r, 0, 0], [0, 0, -r], [0, ry, 0], [0, -ry, 0]], float) + np.asarray(p, float)
    I_ = [[0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0], [1, 5, 0], [2, 5, 1], [3, 5, 2], [0, 5, 3]]
    m = mf.Mesh(V_, np.array(I_), None, V_[:, :2])
    if (np.cross(V_[I_[0][1]] - V_[I_[0][0]], V_[I_[0][2]] - V_[I_[0][0]]) @ (V_[I_[0][0]] - np.asarray(p, float))) < 0:
        m.flip()
    return m



def _top(m):
    """A box without its underside."""
    f = m.P[m.I]; return m.select(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, 1] > -1e-6 * np.abs(f).max())


def rod(p0, p1, r):
    """Three-sided open bar for ropes, rails and wires: 6 triangles instead of a box's 12."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = unit(p1 - p0); a = unit(np.cross(d, [0.2, 0.31, 0.93] if abs(d[2]) < 0.8 else [0.1, 1.0, 0.2])); b = np.cross(d, a)
    N_ = np.array([a * math.cos(t) + b * math.sin(t) for t in (0, 2.0944, 4.18879)]); P_ = np.concatenate([p0 + N_ * r, p1 + N_ * r]); L = float(np.linalg.norm(p1 - p0))
    m = mf.Mesh(P_, np.array([[0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [2, 0, 3], [2, 3, 5]]), np.concatenate([N_, N_]), np.array([[0, 0], [0.2, 0], [0.4, 0], [0, L], [0.2, L], [0.4, L]]))
    f = np.cross(P_[1] - P_[0], P_[4] - P_[0])
    if f @ (N_[0] + N_[1]) < 0:
        m.I = m.I[:, ::-1].copy()
    return m


def beam(p0, p1, w=0.2, h=None):
    if max(w, h or w) <= 0.135:
        return rod(p0, p1, max(w, h or w) * 0.62)
    return mf.beam(tuple(p0), tuple(p1), w, h)


def frame(center, forward, up=(0, 1, 0)):
    """4x4 with +z along `forward`."""
    M = np.eye(4); M[:3, :3] = look_rotation(forward, up); M[:3, 3] = center
    return M



# =============================================================================================== textures
CUSTOM, CUSTOM_USES = {}, {}


def texture(name, *uses):
    """Decorator: register a texture generator under a name; `uses` are helper functions whose code it depends on."""
    def f(fn):
        CUSTOM[name] = fn; CUSTOM_USES[name] = uses; tg.GENERATORS[name] = fn; return fn
    return f


def relief(h, k=1.0):
    """Shading painted into the color, lit from above and a little from the left (the baked light knows no bumps)."""
    return 1 + np.clip(k * ((np.roll(h, -1, 0) - np.roll(h, 1, 0)) + 0.45 * (np.roll(h, -1, 1) - np.roll(h, 1, 1))), -0.45, 0.45)


def meters(size, tile):
    """x and height above the lower edge, in meters, for every pixel (row 0 is the top)."""
    a = (np.arange(size) + 0.5) / size * tile; return np.meshgrid(a, tile - a)


def bumps(d, w):
    """1 on a ridge of half width w (meters), round at its edges."""
    return np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1))


def painted(alb, h, k=1.0, alpha=None):
    z = np.zeros(h.shape); c = np.clip(alb * relief(h, k)[..., None], 0, 1); return tg.out(c, z, z + 0.85, 0.0, 1.0, alpha=alpha) if alpha is not None else tg.out(c, z, z + 0.85)


PAINT = (relief, meters, bumps, painted)


@texture("rk_wall", *PAINT)
def _t_wall(size=1024, seed=0, motif="damask", paper="#cdbf9e", ink="#a98f5e", dado="wood", low="#5a3420", gold="#c79a4a", wear=0.5, **_):
    """A papered wall 5 m high and 5 m wide: skirting, paneled dado to 1.2 m, wallpaper, picture rail, cornice at 4.5 m. Repeats per floor."""
    x, y = meters(size, 5.0); n1, n2, n3 = tg.n01(size, 5, 5, seed + 1), tg.n01(size, 24, 4, seed + 2), tg.n01(size, 90, 3, seed + 3); h = np.zeros((size, size)); P, K_, L, Au = rgb(paper), rgb(ink), rgb(low), rgb(gold)
    if motif == "damask":
        w, t = 0.625, 5 / 6; col = np.floor(x / w); a = (x / w - col - 0.5) * 2; b = ((y / t + 0.5 * (col % 2)) % 1 - 0.5) * 2; r = np.hypot(a * 1.15, b * 0.95); th = np.arctan2(a, b)
        m = tg.smooth(0.03, -0.03, r - (0.36 + 0.13 * np.cos(4 * th) + 0.06 * np.cos(8 * th))); m = np.maximum(m, tg.smooth(0.022, 0.0, np.abs(np.abs(a) - 0.5 - 0.42 * np.cos(np.pi * b)) * 0.5 - 0.035)); m = m * (1 - tg.smooth(0.03, -0.03, np.abs(r - 0.22) - 0.03)); m = np.maximum(m, tg.smooth(0.03, -0.03, np.hypot(np.abs(a) - 0.98, np.abs(b) - 0.0) - 0.13))
    elif motif == "stripe":
        q = (x / 0.625) % 1; m = tg.smooth(0.27, 0.25, np.abs(q - 0.5)); fine = tg.smooth(0.012, 0.006, np.abs(np.abs(q - 0.5) - 0.32)); w = 5 / 16; col = np.floor(x / 0.625); a = (x / 0.625 % 1 - 0.5) * 2; b = ((y / w + 0.5 * (col % 2)) % 1 - 0.5) * 2 * (w / 0.625)
        star = tg.smooth(0.02, -0.02, np.hypot(a, b) * (1 + 0.5 * np.cos(5 * np.arctan2(a, b))) - 0.13); m = np.clip(m * 0.62 + fine + star * 0.9 * (m > 0.5), 0, 1)
    elif motif == "deco":
        w, t = 0.625, 0.3125; m = np.zeros((size, size)); best = np.full((size, size), 9.0)
        for k in range(3, -1, -1):                                          # overlapping fans, upper rows first
            row = np.floor(y / t) - k; cx = np.where(row % 2 == 0, 0.5, 0.0); a = ((x / w - cx + 0.5) % 1 - 0.5) * w; b = y - row * t; r = np.hypot(a, b); inn = r < w / 2 + 0.002; ray = tg.smooth(0.34, 0.16, np.abs(((np.arctan2(a, b) / 0.35) % 1) - 0.5)) * (r > 0.08); f = np.maximum(tg.smooth(0.010, 0.004, np.abs(r - w / 2 + 0.012)), np.maximum(tg.smooth(0.007, 0.003, np.abs(r - 0.21)), ray * 0.55 * (r < 0.2))); m = np.where(inn, f, m); best = np.where(inn, r, best)
    else:                                                                    # leaves
        w, t = 0.625, 0.625; col = np.floor(x / w); a = (x / w - col - 0.5) * 2; b = ((y / t + 0.5 * (col % 2)) % 1 - 0.5) * 2; stem = np.abs(a - 0.22 * np.sin(np.pi * b)); m = tg.smooth(0.035, 0.02, stem)
        for k in np.arange(-0.8, 1.0, 0.4):
            for sg in (-1, 1):
                u, v = a - 0.22 * math.sin(math.pi * k) - sg * 0.32, b - k - 0.12; c, s_ = math.cos(0.7 * sg), math.sin(0.7 * sg); m = np.maximum(m, tg.smooth(0.06, 0.0, np.hypot((u * c + v * s_) / 0.30, (v * c - u * s_) / 0.115) - 1))
    wall = tg.mix(np.broadcast_to(P, (size, size, 3)), K_, np.clip(m, 0, 1) * (0.72 + 0.28 * n2)); h += 0.10 * m; seam = tg.smooth(0.010, 0.002, np.abs((x / 0.625 + 0.001) % 1 - 0.0) * 0.625); wall = wall * (1 - 0.10 * seam[..., None])
    wall = wall * (0.80 + 0.32 * n1[..., None]) * (0.95 + 0.10 * n3[..., None]); dirt = tg.smooth(0.42, 0.95, n1 * 0.6 + 0.55 * np.exp(-(y - 1.25) / 0.55)); wall = tg.mix(wall, wall * np.array([0.62, 0.52, 0.42]), dirt * wear)
    tear = tg.n01(size, 6, 6, seed + 11, 0.55, 0.4) + 0.10 * tg.n01(size, 34, 3, seed + 12); lvl = np.quantile(tear, 1 - 0.11 * wear); hole = tg.smooth(lvl, lvl + 0.008, tear) * (y > 1.3) * (y < 4.0); rim_ = tg.smooth(lvl - 0.022, lvl, tear) * (1 - hole) * (y > 1.3) * (y < 4.0)
    under = np.array([0.66, 0.60, 0.52]) * (0.72 + 0.45 * n2[..., None]) * (0.9 + 0.2 * n3[..., None]); wall = tg.mix(wall, np.array([0.86, 0.82, 0.74]), rim_ * 0.75); wall = tg.mix(wall, under, hole); h = h * (1 - hole) + 0.9 * rim_ - 0.5 * hole
    # woodwork: panels are 0.625 m wide
    g = tg.n01(size, 3, 3, seed + 21); grain = tg.n01(size, 8, 4, seed + 22); fiber = np.repeat(np.random.default_rng(seed + 5).random((1, size)), size, 0); fiber = tg.blur(fiber, 1); wood = L * (0.72 + 0.35 * grain[..., None] + 0.30 * (fiber[..., None] - 0.5) + 0.12 * (n3[..., None] - 0.5))
    if dado == "paint":
        chip = tg.smooth(0.66, 0.70, tg.n01(size, 20, 5, seed + 31)) * tg.smooth(0.35, 0.75, n1); wood = tg.mix(L * (0.88 + 0.16 * n2[..., None]), np.array([0.34, 0.24, 0.17]) * (0.8 + 0.4 * grain[..., None]), chip); h -= chip * 0.25 * (y < 1.25)
    q = np.abs((x / 0.625) % 1 - 0.5) * 0.625; inside = np.minimum(0.24 - q, np.minimum(y - 0.40, 1.02 - y)); panel = tg.smooth(0.0, 0.03, inside) - 0.6 * tg.smooth(0.035, 0.065, inside); dh = 1.2 * panel; low_ = y < 1.13; h = np.where(low_, dh + 0.12 * grain, h); wall = np.where(low_[..., None], wood * (1 - 0.35 * (np.abs(inside) < 0.008)[..., None]), wall)
    rail = (y >= 1.13) & (y < 1.25); h = np.where(rail, 1.6 * bumps(y - 1.19, 0.062) + 0.6 * bumps(y - 1.215, 0.02), h); wall = np.where(rail[..., None], wood * 1.12, wall)
    sk = y < 0.30; h = np.where(sk, 1.0 * tg.smooth(0.30, 0.22, y) + 0.5 * bumps(y - 0.25, 0.025), h); wall = np.where(sk[..., None], wood * (0.72 + 0.35 * tg.smooth(0.0, 0.20, y)[..., None]), wall)
    pic = np.abs(y - 3.55) < 0.035; h = np.where(pic, 1.3 * bumps(y - 3.55, 0.035), h); wall = np.where(pic[..., None], wood * 1.05, wall)
    co = y > 4.08; bead = bumps(((x / 0.0625) % 1 - 0.5) * 0.0625, 0.026) * bumps(y - 4.13, 0.026); dent = (np.abs((x / 0.15625) % 1 - 0.5) < 0.30) & (np.abs(y - 4.25) < 0.045); prof = 1.3 * bumps(y - 4.19, 0.03) + 0.9 * dent + 1.5 * tg.smooth(4.31, 4.46, y) + bead * 1.4
    cream = tg.mix(np.broadcast_to(P * 0.95, (size, size, 3)), Au, np.clip(bead + 0.8 * bumps(y - 4.19, 0.03) + 0.35 * dent, 0, 1)) * (0.74 + 0.30 * n2[..., None]); h = np.where(co, prof, h); wall = np.where(co[..., None], cream, wall)
    wall = wall * (1 - 0.35 * tg.smooth(0.10, 0.0, np.abs(y - 1.27))[..., None] * (y > 1.25)[..., None]) * (1 - 0.35 * tg.smooth(0.12, 0.0, 4.08 - y)[..., None] * (y < 4.08)[..., None]) * (1 - 0.30 * tg.smooth(0.10, 0.0, np.abs(y - 3.49))[..., None] * (y < 3.515)[..., None]); return painted(wall, h, 0.55)


@texture("rk_tilewall", *PAINT)
def _t_tilewall(size=1024, seed=0, tile="#dfe3dc", band="#23282c", paint="#cfcab8", high=2.1875, **_):
    """A bathroom or kitchen wall 5 m high: 15.6 cm tiles to about 2.2 m with a dark band, flaking paint above, a pipe under the ceiling."""
    x, y = meters(size, 5.0); t = 5 / 32; i, j = np.floor(x / t), np.floor(y / t); a, b = np.abs(x / t - i - 0.5), np.abs(y / t - j - 0.5); e = np.maximum(a, b); g = tg.smooth(0.455, 0.475, e); r = np.random.default_rng(seed + 3).random((32, 32)); v = r[j.astype(int) % 32, i.astype(int) % 32]; n1, n2, n3 = tg.n01(size, 5, 5, seed + 1), tg.n01(size, 26, 4, seed + 2), tg.n01(size, 90, 3, seed + 4)
    c = rgb(tile) * (0.86 + 0.16 * v)[..., None] * (1 + 0.10 * tg.smooth(0.30, 0.0, np.hypot(x / t - i - 0.3, y / t - j - 0.72))[..., None]); k = int(round(high / t)); dark = (j == k - 1) | (j == 0); chk = (j == k - 3) & (i % 2 == 0); c = np.where((dark | chk)[..., None], rgb(band) * (0.8 + 0.5 * v)[..., None], c); crack = tg._cracks(size, seed + 6, 9, 0.010) * (v > 0.72); gone = (v > 0.965) & (j < k - 1) & (j > 0)
    c = tg.mix(c, np.array([0.25, 0.22, 0.20]), np.clip(crack, 0, 1) * 0.8); grout = np.array([0.42, 0.39, 0.34]) * (0.6 + 0.6 * n2[..., None]); c = tg.mix(c, grout, np.maximum(g, gone * 1.0)); h = (1 - g) * (1 - gone) + 0.25 * gone * n3
    c = c * (1 - 0.45 * tg.smooth(0.55, 1.0, n1 * 0.55 + 0.6 * np.exp(-y / 0.35))[..., None] * np.array([0.6, 0.8, 1.0])); up = y > k * t; f = tg.n01(size, 9, 6, seed + 9, 0.55, 0.3); lv = np.quantile(f, 0.86); fl = tg.smooth(lv, lv + 0.01, f); p = tg.mix(rgb(paint) * (0.80 + 0.30 * n1[..., None]) * (0.94 + 0.12 * n3[..., None]), np.array([0.56, 0.50, 0.44]) * (0.75 + 0.5 * n2[..., None]), fl)
    drip = tg.smooth(0.60, 0.9, np.repeat(tg.n01(size, 40, 3, seed + 12)[:1], size, 0) * (0.55 + 0.6 * tg.smooth(2.4, 4.4, y))) * tg.n01(size, 12, 3, seed + 13); p = tg.mix(p, p * np.array([0.62, 0.50, 0.36]), np.clip(drip * 1.6, 0, 0.8)); cap = np.abs(y - k * t - 0.03) < 0.035; c = np.where(up[..., None], p, c); h = np.where(up, 0.4 * (1 - fl), h); c = np.where(cap[..., None], rgb(tile) * 0.92, c); h = np.where(cap, 1.4 * bumps(y - k * t - 0.03, 0.035), h)
    for yy, rr in ((4.12, 0.055), (3.96, 0.03)):
        pi = np.abs(y - yy) < rr; col = np.where((np.abs((x / 1.25) % 1 - 0.5) < 0.03)[..., None], np.array([0.42, 0.40, 0.38]), np.array([0.62, 0.52, 0.42]) * (0.8 + 0.4 * n2[..., None])); s_ = bumps(y - yy, rr); c = np.where(pi[..., None], col * (0.45 + 0.75 * s_ * tg.smooth(-rr, rr * 0.6, y - yy))[..., None], c); sh = tg.smooth(0.16, 0.0, yy - y) * (y < yy - rr); c = c * (1 - 0.35 * sh[..., None])
    return painted(c, h, 0.40)


@texture("rk_tiles", *PAINT)
def _t_tiles(size=512, seed=0, a="#e4e2da", b="#2b2d30", n=16, check=False, **_):
    """Small floor tiles, 2.5 m square."""
    x, y = meters(size, 1.0); i, j = np.floor(x * n), np.floor(y * n); e = np.maximum(np.abs(x * n - i - 0.5), np.abs(y * n - j - 0.5)); g = tg.smooth(0.44, 0.47, e); v = np.random.default_rng(seed + 2).random((n, n))[j.astype(int) % n, i.astype(int) % n]; n1, n2 = tg.n01(size, 4, 5, seed + 1), tg.n01(size, 40, 3, seed + 3)
    dark = ((i + j) % 2 == 0) if check else (((i % 4 == 0) & (j % 4 == 0))); c = np.where(dark[..., None], rgb(b), rgb(a)) * (0.80 + 0.26 * v)[..., None]; c = tg.mix(c, np.array([0.30, 0.26, 0.22]), np.clip(tg._cracks(size, seed + 6, 7, 0.012), 0, 1) * 0.7 * (v > 0.5)); c = tg.mix(c, np.array([0.36, 0.33, 0.29]) * (0.7 + 0.5 * n2[..., None]), g); return painted(c * (0.72 + 0.40 * n1[..., None]), 1 - g, 0.30)


@texture("rk_brick", *PAINT)
def _t_brick(size=512, seed=0, color="#8a4a38", mortar="#7d756b", lime=0.18, **_):
    """Old brick, 2.5 m square: 24 courses."""
    x, y = meters(size, 1.0); R_, C_ = 24, 10; j = np.floor(y * R_); u = x * C_ + 0.5 * (j % 2); i = np.floor(u) % C_; du, dv = np.abs(u - np.floor(u) - 0.5) / C_ * R_, np.abs(y * R_ - j - 0.5); w = 0.5 * R_ / C_; n1, n2, n3 = tg.n01(size, 5, 5, seed + 1), tg.n01(size, 32, 4, seed + 2), tg.n01(size, 80, 3, seed + 4); g = np.maximum(tg.smooth(w - 0.16, w - 0.06, du + 0.10 * (n2 - 0.5)), tg.smooth(0.36, 0.45, dv + 0.10 * (n2 - 0.5)))
    r = np.random.default_rng(seed + 5); v = r.random((R_, C_))[j.astype(int) % R_, i.astype(int)]; hue = r.random((R_, C_, 1))[j.astype(int) % R_, i.astype(int)]; c = rgb(color) * (0.62 + 0.60 * v)[..., None] * (1 + (hue - 0.5) * np.array([0.10, 0.22, 0.26])) * (0.75 + 0.45 * n3[..., None]); c = tg.mix(c, rgb(mortar) * (0.65 + 0.5 * n2[..., None]), g); lv = np.quantile(n1, 1 - lime); c = tg.mix(c, np.array([0.74, 0.70, 0.64]) * (0.7 + 0.4 * n2[..., None]), tg.smooth(lv, lv + 0.10, n1) * 0.55 * (0.4 + 0.6 * n3)); return painted(c, (1 - g) * (0.7 + 0.5 * n3), 0.42)


@texture("rk_plaster", *PAINT)
def _t_plaster(size=512, seed=0, color="#cfc6b6", lath=0.10, **_):
    """Bare old plaster with hairline cracks and spots where it fell off the laths, 2.5 m square."""
    n1, n2, n3 = tg.n01(size, 4, 6, seed + 1), tg.n01(size, 22, 4, seed + 2), tg.n01(size, 80, 3, seed + 3); x, y = meters(size, 1.0); c = rgb(color) * (0.72 + 0.36 * n1[..., None]) * (0.90 + 0.18 * n3[..., None]); f = tg.n01(size, 5, 6, seed + 8, 0.55, 0.3); lv = np.quantile(f, 1 - lath); m = tg.smooth(lv, lv + 0.012, f); q = (y * 40) % 1; la = np.where((q < 0.72)[..., None], np.array([0.42, 0.31, 0.21]) * (0.65 + 0.7 * n2[..., None]), np.array([0.10, 0.08, 0.07])); c = tg.mix(c, la, m)
    cr = np.clip(tg._cracks(size, seed + 6, 5, 0.007), 0, 1); c = c * (1 - 0.5 * cr[..., None]); return painted(c, (1 - m) * 1.0 + 0.12 * n2 - 0.3 * cr + m * 0.3 * (q < 0.72), 0.55)


@texture("rk_tin", *PAINT)
def _t_tin(size=512, seed=0, color="#cfcabc", **_):
    """Pressed tin ceiling: 62.5 cm coffers with a rosette, some rust, 2.5 m square."""
    x, y = meters(size, 1.0); a, b = (x * 4 % 1 - 0.5) * 2, (y * 4 % 1 - 0.5) * 2; e = np.maximum(np.abs(a), np.abs(b)); r = np.hypot(a, b); th = np.arctan2(a, b); h = 1.2 * tg.smooth(0.80, 0.90, e) - 0.5 * tg.smooth(0.94, 0.98, e) + 0.9 * bumps(e - 0.68, 0.05) + tg.smooth(0.04, -0.04, r - 0.34 - 0.10 * np.cos(8 * th)) * (0.7 + 0.4 * np.cos(8 * th)) + 0.9 * bumps(r, 0.13) + 0.5 * bumps(np.hypot(np.abs(a) - 0.52, np.abs(b) - 0.52), 0.09); n1, n2, n3 = tg.n01(size, 4, 5, seed + 1), tg.n01(size, 18, 5, seed + 2), tg.n01(size, 70, 3, seed + 3); lv = np.quantile(n2, 0.90)
    c = rgb(color) * (0.74 + 0.30 * n1[..., None]) * (0.94 + 0.12 * n3[..., None]) * (1 - 0.30 * tg.smooth(0.10, 0.0, np.abs(e - 0.78)))[..., None]; c = tg.mix(c, np.array([0.40, 0.23, 0.12]) * (0.7 + 0.6 * n3[..., None]), tg.smooth(lv, lv + 0.12, n2) * tg.smooth(0.3, 0.7, n1)); return painted(c, h, 0.42)


@texture("rk_carpet", *PAINT)
def _t_carpet(size=512, seed=0, a="#54304e", b="#d8b25c", c="#2a1a2e", d="#e6dccb", **_):
    """Loud hotel carpet: crescents on their backs and wide-open eyes in a lattice of ribbons, 2.5 m square."""
    x, y = meters(size, 1.0); n1, n2 = tg.n01(size, 4, 5, seed + 1), np.random.default_rng(seed + 2).random((size, size)); col = np.floor(x * 4); u, v = (x * 4 % 1 - 0.5) * 2, ((y * 4 + 0.5 * (col % 2)) % 1 - 0.5) * 2; m = np.broadcast_to(rgb(a), (size, size, 3)).copy(); rib = np.abs(np.abs(u) - 0.52 - 0.40 * np.cos(np.pi * v))
    m = tg.mix(m, rgb(c), tg.smooth(0.20, 0.17, rib)); m = tg.mix(m, rgb(b), tg.smooth(0.105, 0.075, rib)); odd = (col % 2 == 1)
    moon = tg.smooth(0.34, 0.31, np.hypot(u, v)) * tg.smooth(0.30, 0.33, np.hypot(u, v - 0.17)); eye = tg.smooth(0.0, 0.03, 0.25 * np.cos(np.clip(u / 0.42, -1, 1) * np.pi / 2) - np.abs(v)) * (np.abs(u) < 0.42); iris = tg.smooth(0.15, 0.12, np.hypot(u, v)); pupil = tg.smooth(0.07, 0.045, np.hypot(u, v))
    m = tg.mix(m, rgb(d), np.where(odd, eye, moon)); m = tg.mix(m, rgb(b) * 0.8, iris * odd); m = tg.mix(m, rgb(c) * 0.6, pupil * odd); m = tg.mix(m, rgb(d), tg.smooth(0.10, 0.07, np.hypot(np.abs(u) - 1.0, v)))
    return painted(m * (0.62 + 0.42 * n1[..., None]) * (0.90 + 0.20 * n2[..., None]), 0 * x, 0.0)


@texture("rk_boards", *PAINT)
def _t_boards(size=512, seed=0, color="#9a6a42", **_):
    """Herringbone parquet with scuffs, 2.5 m square."""
    x, y = meters(size, 1.0); n = 8; W = 1.0 / (4 * n); L = 4 * W; X, Y_ = x / W, y / W; ix, iy = np.floor(X).astype(int), np.floor(Y_).astype(int); k = (ix - iy) % 8; hor = k < 4; pu = np.where(hor, (X - iy) % 8, (Y_ - ix - 1 + 0) % 8 % 4); along = np.where(hor, pu, pu) / 4; across = np.where(hor, Y_ - iy, X - ix); pid = np.where(hor, iy * 131 + ((ix - iy) // 8) * 17, ix * 173 + ((iy - ix) // 8) * 29 + 7) % 997; v = np.random.default_rng(seed + 1).random(997)[pid]
    n1, n2, n3 = tg.n01(size, 4, 5, seed + 2), tg.n01(size, 60, 3, seed + 3), tg.n01(size, 14, 5, seed + 4); grain = 0.5 + 0.5 * np.sin((across * 9 + 1.6 * n3 + v * 20) * 2.2); c = rgb(color) * (0.62 + 0.50 * v)[..., None] * (0.86 + 0.18 * grain[..., None]) * (0.90 + 0.18 * n2[..., None]); gap = np.maximum(tg.smooth(0.44, 0.50, np.abs(across - 0.5)), tg.smooth(0.485, 0.5, np.abs(along - 0.5))); c = c * (1 - 0.55 * gap[..., None]); worn = tg.smooth(0.55, 0.8, n1); c = tg.mix(c, np.array([0.55, 0.47, 0.38]) * (0.7 + 0.4 * n2[..., None]), worn * 0.45); return painted(c, 1 - gap, 0.16)


@texture("rk_checker", *PAINT)
def _t_checker(size=512, seed=0, a="#e2d8c4", b="#3a2a28", n=4, **_):
    """Marble checker with brass strips and chipped corners, 2.5 m square."""
    x, y = meters(size, 1.0); i, j = np.floor(x * n), np.floor(y * n); u, w = x * n - i - 0.5, y * n - j - 0.5; e = np.maximum(np.abs(u), np.abs(w)); v = np.random.default_rng(seed + 1).random((n, n))[j.astype(int) % n, i.astype(int) % n]; f = tg.n01(size, 7, 6, seed + 2, 0.6, 0.5); vein = tg.smooth(0.045, 0.0, np.abs(f - 0.5)); n1, n2 = tg.n01(size, 4, 5, seed + 3), tg.n01(size, 60, 3, seed + 4); dark = ((i + j) % 2 == 0)[..., None]
    c = np.where(dark, tg.mix(np.broadcast_to(rgb(b), (size, size, 3)), rgb(b) * 2.2, vein * 0.6), tg.mix(np.broadcast_to(rgb(a), (size, size, 3)), rgb(a) * 0.70, vein * 0.8)) * (0.86 + 0.20 * v)[..., None]; line = tg.smooth(0.482, 0.490, e); c = tg.mix(c, np.array([0.62, 0.46, 0.22]) * (0.7 + 0.5 * n2[..., None]), line); chip = tg.smooth(0.90, 0.95, np.abs(u) + np.abs(w) + 0.25 * (n2 - 0.5)); c = tg.mix(c, np.array([0.30, 0.26, 0.23]), chip); cr = np.clip(tg._cracks(size, seed + 6, 4, 0.006), 0, 1); c = c * (1 - 0.55 * cr[..., None]); return painted(c * (0.72 + 0.38 * n1[..., None]), 1 - 0.6 * line - chip - 0.6 * cr, 0.22)


@texture("rk_concrete", *PAINT)
def _t_concrete(size=512, seed=0, color="#8f8a82", wet=0.0, **_):
    """Cellar concrete: patches, cracks, spills, 2.5 m square."""
    n1, n2, n3 = tg.n01(size, 4, 6, seed + 1), tg.n01(size, 20, 5, seed + 2), tg.n01(size, 90, 3, seed + 3); c = rgb(color) * (0.62 + 0.50 * n1[..., None]) * (0.86 + 0.26 * n3[..., None]); cr = np.clip(tg._cracks(size, seed + 6, 4, 0.008), 0, 1); c = c * (1 - 0.55 * cr[..., None]); lv = np.quantile(n2, 0.86); c = tg.mix(c, c * np.array([0.52, 0.46, 0.42]), tg.smooth(lv, lv + 0.10, n2)); c = c * (1 - wet * 0.55 * tg.smooth(0.40, 0.62, n1)[..., None]); pit = tg.smooth(0.74, 0.80, n3 * 0.6 + 0.4 * n2); return painted(c, 0.4 * n2 - pit - cr, 0.40)


TRIM = ("wood", "brass", "white", "black", "steel", "ply", "leather", "cloth")


@texture("rk_trim", *PAINT)
def _t_trim(size=1024, seed=0, wood="#7a4a2c", **_):
    """The trim sheet: eight strips, each 4 m long and 0.5 m high, that repeat along their length. All furniture and joinery comes from it."""
    x = (np.arange(size) + 0.5) / size; H = size // 8; out, hs = [], []; r = np.random.default_rng(seed + 1); N = lambda f, o, sd: tg.n01(size, f, o, seed + sd)[:H]                      # noqa: E731
    v = (np.arange(H)[:, None] + 0.5) / H * np.ones((1, size)); edge = np.minimum(v, 1 - v); soft = tg.smooth(0.0, 0.07, edge); fine, mid, big = N(120, 3, 2), N(30, 4, 3), N(6, 4, 4); streak = tg.blur(np.repeat(r.random((H, 1)), size, 1), 0) * 0.5 + 0.5 * np.repeat(np.repeat(r.random((H // 4, 1)), 4, 0), size, 1); lin = np.clip(streak + 0.25 * (N(4, 3, 7) - 0.5), 0, 1)
    c = rgb(wood) * (0.55 + 0.62 * lin + 0.22 * (mid - 0.5))[..., None] * (0.70 + 0.38 * soft)[..., None]; sc = tg.smooth(0.74, 0.79, mid) * tg.smooth(0.4, 0.7, big); c = tg.mix(c, np.array([0.62, 0.46, 0.32]), sc * 0.6); out.append(c); hs.append(0.5 * lin + 1.2 * soft - 0.5 * sc)
    c = tg.mix(np.broadcast_to(rgb("#c9973f"), (H, size, 3)), rgb("#6d4a1c"), tg.smooth(0.45, 0.8, mid) * 0.8) * (0.62 + 0.55 * np.sin(np.pi * v) ** 0.7)[..., None] * (0.9 + 0.2 * fine)[..., None]; c = c + 0.38 * np.exp(-((v - 0.32) / 0.07) ** 2)[..., None] * np.array([1, 0.92, 0.72]); out.append(c); hs.append(0 * v)
    ch = tg.smooth(0.63, 0.67, mid) * tg.smooth(0.35, 0.7, big); c = tg.mix(rgb("#ddd6c6") * (0.80 + 0.22 * big[..., None]) * (0.95 + 0.1 * fine[..., None]), np.array([0.36, 0.26, 0.19]) * (0.7 + 0.6 * lin[..., None]), ch); out.append(c * (0.72 + 0.34 * soft)[..., None]); hs.append(1.2 * soft - 0.6 * ch)
    ch = tg.smooth(0.64, 0.70, mid) * tg.smooth(0.3, 0.7, big); c = tg.mix(np.array([0.17, 0.165, 0.18]) * (0.75 + 0.5 * mid[..., None]), np.array([0.46, 0.25, 0.13]) * (0.6 + 0.8 * fine[..., None]), ch); out.append(c * (0.75 + 0.45 * soft)[..., None] + 0.05 * np.exp(-((v - 0.25) / 0.10) ** 2)[..., None]); hs.append(1.0 * soft - 0.5 * ch)
    c = np.array([0.60, 0.61, 0.63]) * (0.58 + 0.62 * np.sin(np.pi * v) ** 0.6)[..., None] * (0.80 + 0.36 * lin[..., None]) * (0.92 + 0.14 * fine[..., None]); c = c + 0.30 * np.exp(-((v - 0.30) / 0.06) ** 2)[..., None]; dent = tg.smooth(0.70, 0.76, mid); out.append(c * (1 - 0.35 * dent[..., None])); hs.append(-0.5 * dent)
    kn = np.zeros((H, size)); xx = x[None, :] * size
    for _q in range(26):
        kx, ky, kr = r.uniform(0, size), r.uniform(0.1, 0.9) * H, r.uniform(3, 7); d = np.hypot((np.abs(xx - kx + size / 2) % size - size / 2) / 1.8, (v * H - ky)) / kr; kn = np.maximum(kn, np.exp(-d ** 2))
    c = np.array([0.66, 0.50, 0.33]) * (0.62 + 0.55 * lin + 0.25 * (mid - 0.5))[..., None]; c = tg.mix(c, np.array([0.26, 0.16, 0.09]), kn * 0.85); joint = tg.smooth(0.004, 0.002, np.abs(x[None, :] * 4 % 1 - 0.5) / 4 * np.ones((H, 1))); out.append(c * (1 - 0.6 * joint[..., None]) * (0.75 + 0.3 * soft)[..., None]); hs.append(0.4 * lin - joint)
    bx, by = x[None, :] * 32, v * 4 + 0.0; row = np.floor(by * 1.0); a = (bx + 0.5 * (row % 2)) % 1 - 0.5; b = by - row - 0.5; d1 = np.abs(np.abs(a) + np.abs(b) - 0.5); but = np.hypot(a, b); q = np.sqrt(np.clip(d1 * 2.2, 0, 1)); c = np.array([0.62, 0.60, 0.58]) * (0.34 + 0.72 * q)[..., None] * (0.88 + 0.2 * fine[..., None]); c = tg.mix(c, np.array([0.78, 0.64, 0.36]), tg.smooth(0.085, 0.06, but)); out.append(c); hs.append(1.4 * q)
    st = (x[None, :] * 64) % 1 * np.ones((H, 1)); c = np.array([0.86, 0.82, 0.74]) * (0.82 + 0.22 * big[..., None]) * (0.90 + 0.16 * fine[..., None]); c = tg.mix(c, np.array([0.34, 0.40, 0.55]), (tg.smooth(0.13, 0.10, np.abs(st - 0.5)) + 0.7 * tg.smooth(0.03, 0.02, np.abs(np.abs(st - 0.5) - 0.2))) * 0.75); stain = tg.smooth(0.60, 0.78, mid) * tg.smooth(0.4, 0.8, big); c = tg.mix(c, c * np.array([0.72, 0.58, 0.38]), stain * 0.8); out.append(c * (0.70 + 0.36 * soft)[..., None]); hs.append(0.9 * soft)
    return painted(np.concatenate(out), np.concatenate(hs), 0.30)


def trim_bands():
    """Where each strip of rk_trim is: name -> (v0, v1, meters per repeat)."""
    return {n: (1 - (k + 1) / 8, 1 - k / 8, 4.0) for k, n in enumerate(TRIM)}


class Atlas(object):
    """A sheet of small pictures, drawn 3x too large with PIL and scaled down. cell(name, col, row, w, h) returns a brush with
    its own 0..100 coordinate system; cells() gives the UV rectangles. grime() dirties a finished picture."""
    def __init__(self, size=1024, grid=8, back=(0.1, 0.1, 0.1), ss=3, alpha=False):
        from PIL import Image, ImageDraw
        self.size, self.grid, self.ss = size, grid, ss; n = size * ss; self.im = Image.new("RGBA", (n, n), tuple(int(255 * v) for v in back) + (0 if alpha else 255,)); self.d = ImageDraw.Draw(self.im); self.where = {}; self.u = n / grid

    def cell(self, name, c, r, w=1, h=1):
        self.where[name] = (c, r, w, h); return Brush(self, c * self.u, r * self.u, w * self.u, h * self.u)

    def cells(self, inset=0.35):
        e = inset / self.size; return {k: (c / self.grid + e, 1 - (r + h) / self.grid + e, (c + w) / self.grid - e, 1 - r / self.grid - e) for k, (c, r, w, h) in self.where.items()}

    def image(self):
        from PIL import Image
        return np.asarray(self.im.resize((self.size, self.size), Image.LANCZOS), np.float64) / 255.0


class Brush(object):
    """Draws in a cell: x and y run from 0 to 100, y downward."""
    def __init__(self, atlas, x, y, w, h):
        self.a, self.x, self.y, self.w, self.h = atlas, x, y, w, h; self.k = min(w, h) / 100

    def _p(self, pts):
        return [(self.x + min(max(px, 0), 100) * self.w / 100, self.y + min(max(py, 0), 100) * self.h / 100) for px, py in pts]

    @staticmethod
    def ink(c, a=1.0):
        c = np.clip(rgb(c), 0, 1); return tuple(int(255 * v + 0.5) for v in c) + (int(255 * a),)

    def fill(self, c):
        return self.rect(0, 0, 100, 100, c)

    def rect(self, x0, y0, x1, y1, c, line=None, w=1.0, round_=0):
        p = self._p([(x0, y0), (x1, y1)]); p = [p[0], (max(p[1][0] - 1, p[0][0]), max(p[1][1] - 1, p[0][1]))]
        (self.a.d.rounded_rectangle(p, round_ * self.k, None if c is None else self.ink(c), None if line is None else self.ink(line), max(1, int(w * self.k))) if round_ else self.a.d.rectangle(p, None if c is None else self.ink(c), None if line is None else self.ink(line), max(1, int(w * self.k)))); return self

    def oval(self, cx, cy, rx, ry, c, line=None, w=1.0):
        p = self._p([(cx - rx, cy - ry), (cx + rx, cy + ry)]); self.a.d.ellipse(p, None if c is None else self.ink(c), None if line is None else self.ink(line), max(1, int(w * self.k))); return self

    def poly(self, pts, c):
        self.a.d.polygon(self._p(pts), self.ink(c)); return self

    def line(self, pts, c, w=1.0):
        self.a.d.line(self._p(pts), self.ink(c), max(1, int(w * self.k)), joint="curve"); return self

    def shade(self, f):
        """Multiply the cell by f(u, v) (0..1, v downward; arrays in, array or (.., 3) out)."""
        from PIL import Image
        box = (int(self.x), int(self.y), int(self.x + self.w), int(self.y + self.h)); q = np.asarray(self.a.im.crop(box), np.float64); H, W = q.shape[:2]; u, v = np.meshgrid((np.arange(W) + 0.5) / W, (np.arange(H) + 0.5) / H); m = np.asarray(f(u, v)); q = q.copy(); q[..., :3] = np.clip(q[..., :3] * (m if m.ndim == 3 else m[..., None]), 0, 255); self.a.im.paste(Image.fromarray(q.astype(np.uint8), "RGBA"), box[:2]); return self

    def grime(self, amount=0.4, seed=0, edge=0.25):
        def f(u, v):
            n = 0.5 + 0.5 * nz.fbm2(u * 5 * self.w / self.a.u + seed * 3.7, v * 5 * self.h / self.a.u + seed, 4, seed=seed + 5); e = np.minimum(np.minimum(u, 1 - u) * self.w, np.minimum(v, 1 - v) * self.h) / self.a.u; return np.clip(1 - amount * smoothstep(0.42, 0.85, n) - edge * (1 - smoothstep(0, 0.10, e)), 0, 1.3)
        return self.shade(f)


# ----------------------------------------------------------------------------------------------- pictures for atlases
PICTURES = {}


def picture(name):
    """Register a painter f(b, r): b is a Brush (0..100 both ways, y down), r a random generator. Maps list the pictures they want."""
    def f(fn):
        PICTURES[name] = fn; return fn
    return f


@texture("rk_atlas", Atlas, Brush)
def _t_atlas(size=1024, seed=0, layout=None, grid=8, alpha=False, back=(0.1, 0.1, 0.1), **_):
    """A sheet of pictures. layout: name -> [column, row, columns, rows]; 'name:3' is variant 3 of picture 'name'."""
    a = Atlas(size, grid, back, 3 if size > 600 else 4, alpha)
    for key, (c, r, w, h) in layout.items():
        n, _, q = key.partition(":"); PICTURES[n](a.cell(key, c, r, w, h), np.random.default_rng(seed + int(q or 0) * 977 + sum(map(ord, n))))
    im = a.image(); z = np.zeros(im.shape[:2]); return tg.out(im[..., :3], z, z + 0.85, 0.0, 1.0, alpha=im[..., 3]) if alpha else tg.out(im[..., :3], z, z + 0.85)


def atlas_cells(layout, size=1024, grid=8, inset=0.75):
    """UV rectangles of a layout: name -> (u0, v0, u1, v1)."""
    e = inset / size; return {k: (c / grid + e, 1 - (r + h) / grid + e, (c + w) / grid - e, 1 - r / grid - e) for k, (c, r, w, h) in layout.items()}


def moon_eye(b, cx, cy, r, c1, c2, k=1.0):
    """The hotel's mark: a crescent on its back holding an eye. k = height/width of a cell unit."""
    b.oval(cx, cy, r, r * k, c1); b.oval(cx, cy - r * 0.42 * k, r * 0.86, r * 0.80 * k, c2)
    e = r * 0.52; n = 14; up = [(cx - e + 2 * e * i / n, cy - r * 0.18 * k - e * 0.62 * k * math.sin(math.pi * i / n)) for i in range(n + 1)]; lo = [(x, 2 * (cy - r * 0.18 * k) - y) for x, y in reversed(up)]; b.poly(up + lo, c1); b.oval(cx, cy - r * 0.18 * k, r * 0.20, r * 0.20 * k, c2)


@picture("amp4")
def _p_amp4(b, r):
    b.fill("#15141a").rect(3, 3, 97, 97, "#22212a", round_=4).rect(7, 7, 93, 93, "#d8cfae").rect(8.4, 8.4, 91.6, 91.6, "#39343a")
    for i in range(46):
        b.line([(8.4 + i * 1.83, 8.4), (8.4 + i * 1.83, 91.6)], "#2f2a31", 0.5); b.line([(8.4, 8.4 + i * 1.83), (91.6, 8.4 + i * 1.83)], "#474049", 0.4)
    for x in (30, 70):
        for y in (30, 70):
            for q, c in ((18, "#1d1a20"), (16.5, "#2c272e"), (13, "#242026"), (9, "#322c34"), (5, "#4a424b"), (4, "#38323a")):
                b.oval(x, y, q, q, c)
    for x in (0, 88):
        for y in (0, 88):
            b.rect(x, y, x + 12, y + 12, "#8b8d92", round_=3); b.oval(x + 6, y + 6, 1.6, 1.6, "#3a3a3e")
    b.rect(12, 80, 30, 86, "#b98d3a", round_=2); b.grime(0.45, 3)


@picture("amphead")
def _p_amphead(b, r):
    b.fill("#1b1a20").rect(2, 6, 98, 94, "#26242c", round_=6).rect(5, 12, 95, 52, "#2f2a31").rect(5, 56, 95, 88, "#c9a24a").rect(6, 58, 94, 86, "#d9b560")
    for i in range(8):
        x = 14 + i * 8.6; b.oval(x, 72, 2.9, 9, "#17161a").oval(x, 72, 1.9, 6, "#4a474e"); a = r.uniform(-2, 2); b.line([(x, 72), (x + 2.0 * math.sin(a), 72 - 6.5 * math.cos(a))], "#f4ead2", 1.4)
    b.oval(87, 72, 3, 9, "#7a0f0a").oval(87, 71, 2, 6, "#ff5a3a"); b.rect(79, 63, 81.5, 81, "#303036")
    for i in range(30):
        b.line([(6 + i * 3, 13), (6 + i * 3, 51)], "#3d363f", 1.0)
    b.rect(42, 26, 58, 38, "#b98d3a", round_=3); b.grime(0.35, 5)


@picture("kick")
def _p_kick(b, r):
    b.fill("#2a2422").oval(50, 50, 49, 49, "#8f7a4a").oval(50, 50, 46, 46, "#e6dcc4").oval(50, 50, 41, 41, "#efe7d2"); moon_eye(b, 50, 55, 27, "#1d1a22", "#efe7d2"); b.oval(76, 74, 6, 6, "#2c2624"); b.grime(0.35, 8, 0.0)


@picture("washer")
def _p_washer(b, r):
    b.fill("#cfd5d6").rect(2, 2, 98, 98, "#e4e8e6", round_=4).rect(4, 4, 96, 20, "#aeb9bd", round_=2)
    for x, q in ((12, 4.5), (24, 4.5), (84, 6)):
        b.oval(x, 12, q, q, "#3a4146").oval(x, 12, q * 0.7, q * 0.7, "#dfe3e2").line([(x, 12), (x + q * 0.5, 12 - q * 0.5)], "#23282c", 0.8)
    for i, c in enumerate(("#ff5a3a", "#ffc23a", "#4ae08a")):
        b.oval(44 + i * 7, 12, 1.9, 1.9, c)
    b.oval(50, 60, 34, 34, "#8d979b").oval(50, 60, 31.5, 31.5, "#d6dcdc").oval(50, 60, 27, 27, "#39454d").oval(50, 60, 25, 25, "#16202a")
    for i in range(9):
        a = i * 0.7 + r.uniform(-0.2, 0.2); b.poly([(50 + q * math.cos(a + d), 60 + q * math.sin(a + d)) for q, d in ((8, 0), (15, -0.35), (23, 0.05), (22, 0.45), (13, 0.5))], ["#c23a52", "#e8b23a", "#3a8ac2", "#e6e0d2", "#5ab07a"][i % 5])
    b.line([(33, 46), (40, 41), (46, 39)], "#cfe6f0", 2.2); b.rect(82, 56, 88, 66, "#767f84", round_=2); b.line([(10, 97), (90, 97)], "#8a9294", 2); b.grime(0.30, 11, 0.12)


@picture("tv")
def _p_tv(b, r):
    b.fill("#4a2f1e").rect(3, 3, 97, 97, "#6a452b", round_=6)
    for i in range(18):
        y = 5 + i * 5; b.line([(4, y), (96, y + r.uniform(-1.5, 1.5))], "#5a3922", 0.7)
    b.rect(6, 9, 73, 91, "#c9bfa6", round_=12).rect(8, 11, 71, 89, "#16161a", round_=12); b.rect(76, 9, 95, 91, "#b9a97e", round_=3).rect(77, 10, 94, 90, "#3b3430", round_=3)
    for y in (22, 40):
        b.oval(85.5, y, 6, 6, "#d9c48a").oval(85.5, y, 4, 4, "#8a7443").line([(85.5, y), (88, y - 3.5)], "#2a2118", 1.2)
    for i in range(9):
        b.line([(79, 54 + i * 3.6), (92, 54 + i * 3.6)], "#8a7443", 1.0)
    b.grime(0.30, 17)


@picture("keys")
def _p_keys(b, r):
    b.fill("#3a2115").rect(1.5, 1.5, 98.5, 98.5, "#5a3620"); n, m = 6, 6
    for i in range(n):
        for j in range(m):
            x, y = 3 + i * 15.8, 3 + j * 15.8; b.rect(x, y, x + 14, y + 14, "#1d110c").rect(x + 1, y + 1.6, x + 13, y + 14, "#2b1a12"); b.rect(x + 4.6, y - 1.4, x + 9.4, y + 0.7, "#c9973f", round_=1)
            if r.random() < 0.80:
                cx = x + 7 + r.uniform(-1, 1); c = ["#c23a32", "#c23a32", "#e8c24a", "#3a8a7a", "#d8d2c2"][r.integers(5)]; b.oval(cx, y + 3, 1.3, 1.3, "#e8c26a"); b.poly([(cx - 2.2, y + 5.5), (cx + 2.2, y + 5.5), (cx + 3.0, y + 11), (cx, y + 13.2), (cx - 3.0, y + 11)], c); b.oval(cx, y + 7, 0.8, 0.8, "#2b1a12"); b.line([(cx + 3.6, y + 4), (cx + 3.6, y + 9)], "#e0b85a", 0.9); b.line([(cx + 3.6, y + 8.6), (cx + 5.2, y + 8.6)], "#e0b85a", 0.9)
            elif r.random() < 0.6:
                b.poly([(x + 2, y + 13.5), (x + 4, y + 4), (x + 11, y + 5), (x + 12, y + 13.5)], "#d9d2bd")
    b.grime(0.30, 21)


def _panel(b, x0, y0, x1, y1, base, dark, light, e=1.6, k=1.0):
    b.rect(x0, y0, x1, y1, dark).rect(x0 + e, y0 + e * k, x1, y1, light).rect(x0 + e, y0 + e * k, x1 - e, y1 - e * k, base)


@picture("door")
def _p_door(b, r):
    b.fill("#6a3f25")
    for i in range(34):
        x = r.uniform(0, 100); b.line([(x, 0), (x + r.uniform(-2, 2), 100)], ["#5d3620", "#74472b"][i % 2], r.uniform(0.5, 1.6))
    for (x0, y0, x1, y1) in ((11, 5, 46, 34), (54, 5, 89, 34), (11, 39, 46, 62), (54, 39, 89, 62), (11, 67, 89, 95)):
        _panel(b, x0, y0, x1, y1, "#5f3821", "#3a2013", "#8a5836", 2.4, 0.5); _panel(b, x0 + 7, y0 + 3.4, x1 - 7, y1 - 3.4, "#6f4329", "#8a5836", "#3f2415", 1.6, 0.5)
    b.oval(92.5, 52, 4.2, 2.1, "#e0b04a").oval(91.6, 51.6, 1.8, 0.9, "#fff0b8").rect(89.8, 55, 95, 60, "#b98a36", round_=2).oval(92.4, 57, 0.9, 0.7, "#1a100a"); moon_eye(b, 50, 36.4, 5, "#e0b04a", "#6a3f25", 0.5); b.grime(0.40, 23, 0.2)


@picture("door2")
def _p_door2(b, r):
    b.fill("#d8d2c0").rect(9, 4, 91, 44, "#c4bda9").rect(12, 5.5, 88, 42.5, "#ddd7c6").rect(9, 49, 91, 96, "#c4bda9").rect(12, 50.5, 88, 94.5, "#ddd7c6")
    for i in range(9):                                                        # stickers
        x, y, q = r.uniform(18, 80), r.uniform(12, 88), r.uniform(6, 11); c, d = [("#e8442f", "#1c1a20"), ("#f2c230", "#1c1a20"), ("#23a08c", "#f0e8d2"), ("#1c1a20", "#e8442f"), ("#e84a92", "#f0e8d2")][i % 5]
        if i % 3 == 0:
            b.oval(x, y, q, q * 0.5, c); moon_eye(b, x, y + 0.6, q * 0.62, d, c, 0.5)
        elif i % 3 == 1:
            b.rect(x - q, y - q * 0.34, x + q, y + q * 0.34, c, round_=2).poly([(x - q * .5, y - q * .2), (x + q * .2, y - q * .24), (x, y), (x + q * .5, y - q * .02), (x - q * .2, y + q * .26), (x, y + q * .04)], d)
        else:
            b.poly([(x + q * (1 if k % 2 == 0 else 0.45) * math.sin(k * math.pi / 5), y - 0.5 * q * (1 if k % 2 == 0 else 0.45) * math.cos(k * math.pi / 5)) for k in range(10)], c)
    b.oval(93, 52, 4, 2, "#9a9da2").oval(92.3, 51.6, 1.7, 0.8, "#f4f6f8"); b.poly([(20, 78), (30, 74), (42, 77), (46, 84), (38, 90), (25, 89), (17, 84)], "#2a201a").poly([(24, 79), (32, 77), (40, 80), (40, 85), (32, 88), (24, 85)], "#120d0b"); b.grime(0.45, 27, 0.25)


@picture("steeldoor")
def _p_steeldoor(b, r):
    b.fill("#8d979a").rect(3, 1.5, 97, 98.5, "#a3adb0", round_=2).oval(50, 24, 20, 10, "#6b7478").oval(50, 24, 16.5, 8.2, "#1c262c").line([(38, 25), (47, 19)], "#8fb0c0", 2.4).rect(8, 82, 92, 97, "#c0c6c8").rect(78, 46, 92, 58, "#c8cdce", round_=2)
    for i in range(14):
        x, y = r.uniform(12, 88), r.uniform(84, 95); b.line([(x, y), (x + r.uniform(-9, 9), y + r.uniform(-2, 2))], "#8b9498", 0.8)
    b.grime(0.40, 29, 0.2)


def _portrait(b, back, coat, skin):
    b.fill(back).oval(50, 40, 44, 46, tuple(np.clip(rgb(back) * 1.5, 0, 1))); b.poly([(8, 100), (16, 74), (38, 64), (62, 64), (84, 74), (92, 100)], coat); b.poly([(40, 64), (60, 64), (50, 86)], "#efe6d0"); b.oval(50, 44, 17, 22, skin)


@picture("bones")
def _p_bones(b, r):
    """Portrait of the founder, a cheerful skeleton in a bellhop hat."""
    _portrait(b, "#3a2a22", "#7a1c22", "#e9dfc6"); b.oval(43, 43, 5.2, 6, "#1b1310").oval(57, 43, 5.2, 6, "#1b1310").oval(43.6, 43, 1.3, 1.3, "#ffd27a").oval(57.6, 43, 1.3, 1.3, "#ffd27a").poly([(50, 48), (47.6, 54), (52.4, 54)], "#1b1310").rect(40, 57, 60, 62, "#1b1310", round_=6)
    for i in range(6):
        b.rect(41 + i * 3.2, 57.6, 43.6 + i * 3.2, 61.4, "#f6eed8")
    b.rect(35, 15, 65, 27, "#a4262c", round_=4).rect(35, 24, 65, 28, "#d8a840"); b.oval(50, 13.6, 2.4, 2.4, "#d8a840")
    for y in (74, 84, 94):
        b.oval(46, y, 1.8, 1.8, "#e0b04a").oval(54, y, 1.8, 1.8, "#e0b04a")
    b.shade(lambda u, v: 1.12 - 0.75 * ((u - 0.45) ** 2 + (v - 0.42) ** 2) * 1.6)


@picture("cat")
def _p_cat(b, r):
    """A cat who clearly runs the place."""
    _portrait(b, "#24413c", "#1c1c2c", "#3a3438"); b.poly([(34, 34), (31, 14), (45, 26)], "#3a3438").poly([(66, 34), (69, 14), (55, 26)], "#3a3438").poly([(35.5, 29), (34, 19), (41, 26)], "#c78a8a").poly([(64.5, 29), (66, 19), (59, 26)], "#c78a8a"); b.oval(43, 42, 4.6, 4.2, "#e6d23a").oval(57, 42, 4.6, 4.2, "#e6d23a").oval(43, 42, 1.0, 3.8, "#101010").oval(57, 42, 1.0, 3.8, "#101010").poly([(47.6, 50), (52.4, 50), (50, 53)], "#d88a92")
    for sg in (-1, 1):
        for y in (50, 53, 56):
            b.line([(50 + sg * 7, 52), (50 + sg * 26, y - 1)], "#d9d2c6", 0.6)
    b.rect(38, 65, 62, 70, "#d8a840"); b.oval(50, 72, 3.2, 3.2, "#f2cc5a"); b.shade(lambda u, v: 1.15 - 0.75 * ((u - 0.45) ** 2 + (v - 0.42) ** 2) * 1.6)


@picture("sea")
def _p_sea(b, r):
    """A ship under a crescent moon that looks back."""
    b.fill("#182038")
    for i in range(20):
        b.rect(0, i * 3, 100, i * 3 + 3.2, tuple(np.array([0.08, 0.11, 0.22]) + i / 20 * np.array([0.22, 0.20, 0.26])))
    moon_eye(b, 68, 27, 14, "#f2e6b8", "#26304c")
    for j in range(9):
        y = 58 + j * 5; b.poly([(0, 100)] + [(x, y + 2.4 * math.sin(x * 0.18 + j * 1.9)) for x in range(0, 101, 4)] + [(100, 100)], tuple(np.array([0.05, 0.16, 0.24]) * (1.6 - j * 0.12)))
    b.poly([(22, 62), (54, 62), (48, 71), (28, 71)], "#5a3420").line([(37, 62), (37, 30)], "#3a2418", 1.4).poly([(38.5, 31), (38.5, 58), (54, 56)], "#e2d6bc").poly([(35.5, 35), (35.5, 58), (24, 56)], "#c9bca0"); b.shade(lambda u, v: 1.08 - 0.5 * ((u - 0.5) ** 2 + (v - 0.45) ** 2) * 1.7)


@picture("bolt")
def _p_bolt(b, r):
    """Gig poster without a word: a fist of lightning."""
    b.fill("#e8c23a")
    for i in range(16):
        a = i * math.pi / 8; b.poly([(50, 54), (50 + 90 * math.cos(a), 54 + 90 * math.sin(a)), (50 + 90 * math.cos(a + 0.2), 54 + 90 * math.sin(a + 0.2))], "#e8842a")
    b.poly([(58, 6), (26, 56), (47, 56), (36, 95), (76, 41), (54, 41), (70, 6)], "#1c1a20").poly([(58, 11), (33, 52), (52, 52), (43, 83), (69, 45), (49, 45), (64, 11)], "#f4ecd8"); b.rect(0, 0, 100, 100, None, "#1c1a20", 5); b.grime(0.35, 31, 0.1)


@picture("eyeposter")
def _p_eyeposter(b, r):
    b.fill("#b8285a")
    for q, c in ((60, "#d23a6a"), (48, "#b8285a"), (40, "#e85a8a"), (30, "#b8285a")):
        b.oval(50, 52, q, q, c)
    moon_eye(b, 50, 62, 32, "#f6ead0", "#2a1830"); b.rect(12, 88, 88, 91, "#f6ead0").rect(24, 93.5, 76, 95, "#f6ead0"); b.rect(0, 0, 100, 100, None, "#f6ead0", 4); b.grime(0.35, 33, 0.1)


@picture("handposter")
def _p_handposter(b, r):
    b.fill("#1f8f86").oval(50, 45, 38, 38, "#f2e2c0").oval(50, 45, 33, 33, "#1a3a44")
    b.poly([(38, 92), (36, 58), (33, 40), (38, 38), (43, 54), (44, 54), (41, 22), (47, 21), (50, 52), (51, 52), (53, 20), (59, 21), (57, 54), (58, 54), (64, 34), (69, 36), (64, 62), (62, 92)], "#f2703a"); moon_eye(b, 51, 72, 8, "#f2e2c0", "#1a3a44"); b.rect(0, 0, 100, 100, None, "#f2e2c0", 4); b.grime(0.35, 35, 0.1)


@picture("suit")
def _p_suit(b, r):
    c = ["#8a5a32", "#3f6a66", "#8c3230"][int(r.integers(3))]; b.fill("#1f1612").rect(1.5, 1.5, 98.5, 98.5, c, round_=9); d = tuple(rgb(c) * 0.62)
    for i in range(60):
        x, y = r.uniform(4, 96), r.uniform(4, 96); b.line([(x, y), (x + r.uniform(-7, 7), y + r.uniform(-2, 2))], tuple(rgb(c) * r.uniform(0.8, 1.2)), 0.5)
    b.line([(2, 50), (98, 50)], "#2a1d14", 1.6)
    for x in (22, 78):
        b.rect(x - 4, 1, x + 4, 99, d).line([(x - 3, 1), (x - 3, 99)], "#cdb78a", 0.5).line([(x + 3, 1), (x + 3, 99)], "#cdb78a", 0.5).rect(x - 5.5, 44, x + 5.5, 57, "#d0a23e", round_=2).rect(x - 3.2, 47, x + 3.2, 54, d)
    for x in (0, 88):
        for y in (0, 88):
            b.rect(x, y, x + 12, y + 12, "#c99a44", round_=4)
    for i in range(3):
        x, y, q = r.uniform(34, 66), r.uniform(14, 86), r.uniform(8, 13); k, e = [("#e8442f", "#f4ecd8"), ("#f2c230", "#23323c"), ("#2f9ac2", "#f4ecd8"), ("#f0e6d0", "#b8285a")][int(r.integers(4))]
        b.oval(x, y, q, q * 0.8, k); moon_eye(b, x, y + 1, q * 0.6, e, k)
    b.grime(0.42, 37, 0.2)


@picture("case")
def _p_case(b, r):
    b.fill("#8f9296").rect(3.5, 3.5, 96.5, 96.5, "#1b1b20").rect(7, 7, 93, 93, "#26262d")
    for i in range(70):
        x, y = r.uniform(8, 92), r.uniform(8, 92); b.line([(x, y), (x + r.uniform(-8, 8), y + r.uniform(-3, 3))], ["#34343c", "#1e1e24", "#4a4a52"][i % 3], 0.5)
    b.line([(4, 38), (96, 38)], "#a3a6aa", 3.4).line([(4, 38), (96, 38)], "#5a5c60", 0.8)
    for x in (24, 76):
        b.rect(x - 8, 30, x + 8, 47, "#b4b7ba", round_=2).rect(x - 5.5, 33, x + 5.5, 44, "#4a4c50").oval(x, 38.5, 3.4, 3.4, "#c8cacc")
    for x in (0, 86):
        for y in (0, 86):
            b.oval(x + 7, y + 7, 7.5, 7.5, "#b9bcc0").oval(x + 7, y + 7, 2.0, 2.0, "#6a6c70")
    if r.random() < 0.7:
        moon_eye(b, 50, 74, 11, "#e6dcc0", "#26262d")
    b.rect(42, 58, 58, 61, None); b.grime(0.35, 41, 0.1)


@picture("books")
def _p_books(b, r):
    b.fill("#1c120d")
    for y in (2, 35, 68):
        x = 1.0
        while x < 96:
            w, h = r.uniform(3, 7.5), r.uniform(22, 29); c = np.array([[0.5, 0.16, 0.14], [0.16, 0.30, 0.34], [0.62, 0.5, 0.26], [0.20, 0.22, 0.38], [0.36, 0.42, 0.24], [0.74, 0.68, 0.55]][int(r.integers(6))]) * r.uniform(0.7, 1.15)
            b.rect(x, y + 30 - h, min(x + w, 99), y + 30, tuple(c)).line([(x + 0.7, y + 33 - h), (x + w - 0.7, y + 33 - h)], "#d8b45a", 0.8).line([(x + 0.7, y + 26), (x + w - 0.7, y + 26)], "#d8b45a", 0.6); x += w + 0.4
        b.rect(0, y + 30, 100, y + 33, "#5a3620")
    b.grime(0.30, 43, 0.15)


@picture("bottles")
def _p_bottles(b, r):
    b.fill("#2a160c"); b.shade(lambda u, v: np.stack([1.2 + 4.6 * np.exp(-((v % 0.5) - 0.40) ** 2 / 0.03), 1.0 + 3.6 * np.exp(-((v % 0.5) - 0.40) ** 2 / 0.03), 1.0 + 1.6 * np.exp(-((v % 0.5) - 0.40) ** 2 / 0.03)], 2))
    for y in (45, 95):
        x = 1.5
        while x < 96:
            w, h = r.uniform(3.2, 4.8), r.uniform(26, 38); c = [(0.86, 0.46, 0.10), (0.16, 0.56, 0.24), (0.80, 0.80, 0.72), (0.66, 0.14, 0.10), (0.18, 0.42, 0.66), (0.94, 0.72, 0.26)][int(r.integers(6))]; d = tuple(np.array(c) * 0.55)
            b.rect(x, y - h * 0.62, x + w, y, c, round_=1.5).poly([(x, y - h * 0.60), (x + w, y - h * 0.60), (x + w * 0.66, y - h * 0.74), (x + w * 0.34, y - h * 0.74)], c).rect(x + w * 0.34, y - h, x + w * 0.66, y - h * 0.72, d).rect(x + 0.3, y - h * 0.44, x + w - 0.3, y - h * 0.16, "#efe4c8").rect(x + w * 0.3, y - h * 0.36, x + w * 0.7, y - h * 0.24, d).line([(x + 0.7, y - h * 0.58), (x + 0.7, y - 2)], tuple(np.clip(np.array(c) * 1.7, 0, 1)), 0.7); x += w + r.uniform(0.3, 1.4)
        b.rect(0, y, 100, y + 5, "#6a3c1e").line([(0, y + 0.8), (100, y + 0.8)], "#ffcf7a", 1.4)


@picture("locker")
def _p_locker(b, r):
    b.fill("#5c6468").rect(2, 1, 98, 99, "#87929a").rect(6, 2.5, 94, 97.5, "#7a868e").rect(8, 3.5, 92, 96.5, "#909ca3")
    for y in (8, 11, 14, 84, 87, 90):
        b.line([(28, y), (72, y)], "#3a4246", 1.6)
    b.rect(78, 44, 88, 56, "#c4cacc", round_=2); b.poly([(20, 62), (40, 60), (42, 72), (22, 73)], "#e8c23a"); moon_eye(b, 31, 68, 6, "#1c1a20", "#e8c23a", 0.5); b.grime(0.5, 47, 0.2)


@picture("jukebox")
def _p_jukebox(b, r):
    b.fill("#1c0f12").rect(4, 10, 96, 99, "#5a2418", round_=20).oval(50, 26, 46, 24, "#5a2418")
    for q, c in ((43, "#ff9a2a"), (38, "#ffd86a"), (34, "#ff4a5a"), (30, "#5a2418")):
        b.oval(50, 26, q, q * 0.5, c); b.rect(50 - q, 26, 50 + q, 94 - (43 - q) * 0.2, c)
    b.rect(24, 24, 76, 50, "#1a1016", round_=5).oval(50, 39, 20, 9.6, "#0c0b0e").oval(50, 39, 7, 3.4, "#e8c24a").oval(50, 39, 1.2, 0.6, "#111111").rect(24, 54, 76, 62, "#efe2c0", round_=2)
    for i in range(9):
        b.rect(26 + i * 5.5, 55.6, 29.6 + i * 5.5, 60.4, ["#d8402f", "#2a8a8a", "#e8b23a"][i % 3])
    for i in range(10):
        b.line([(27 + i * 5.1, 66), (27 + i * 5.1, 92)], "#d8a840", 2.0)
    b.grime(0.12, 49, 0.1)


@picture("rug")
def _p_rug(b, r):
    b.fill("#d8c8a0").rect(2, 1.4, 98, 98.6, "#6a1f2a").rect(6, 4, 94, 96, "#d8a84a").rect(7.4, 5, 92.6, 95, "#23323f")
    for i in range(12):
        for y in (8.6, 91.4):
            b.poly([(12 + i * 6.9, y - 2.2), (15 + i * 6.9, y), (12 + i * 6.9, y + 2.2), (9 + i * 6.9, y)], "#e2c88a")
    for j in range(16):
        for x in (12.4, 87.6):
            b.poly([(x, 14 + j * 4.8 - 2), (x + 3, 14 + j * 4.8), (x, 14 + j * 4.8 + 2), (x - 3, 14 + j * 4.8)], "#e2c88a")
    b.rect(18, 13, 82, 87, "#d8a84a").rect(19.4, 14, 80.6, 86, "#7d2632")
    for q, c in ((30, "#d8a84a"), (28, "#1f4a4e"), (22, "#e2c88a"), (20.4, "#7d2632")):
        b.poly([(50 + q * math.sin(a * math.pi / 8) * (1 if a % 2 == 0 else 0.86), 50 - q * 1.05 * math.cos(a * math.pi / 8) * (1 if a % 2 == 0 else 0.86)) for a in range(16)], c)
    moon_eye(b, 50, 55, 15, "#e2c88a", "#7d2632")
    for x in (26, 74):
        for y in (21, 79):
            b.poly([(x + 5 * math.sin(a * math.pi / 4) * (1 if a % 2 == 0 else 0.45), y - 5 * math.cos(a * math.pi / 4) * (1 if a % 2 == 0 else 0.45)) for a in range(8)], "#d8a84a")
    n = r.random((64, 64)); b.shade(lambda u, v: 0.86 + 0.24 * n[(v * 63.9).astype(int), (u * 63.9).astype(int)] * 0.6); b.grime(0.45, 53, 0.1)


@picture("gauges")
def _p_gauges(b, r):
    b.fill("#4a5254").rect(4, 4, 96, 96, "#5f6a6c", round_=4)
    for x, y, q in ((27, 28, 18), (72, 26, 15), (25, 72, 14), (66, 68, 20)):
        b.oval(x, y, q, q, "#b98a3a").oval(x, y, q * 0.86, q * 0.86, "#efe6cc"); [b.line([(x + q * 0.8 * math.cos(a), y - q * 0.8 * math.sin(a)), (x + q * 0.62 * math.cos(a), y - q * 0.62 * math.sin(a))], "#23201c", 0.9) for a in np.linspace(-0.6, 3.74, 11)]
        a = r.uniform(-0.6, 0.4); b.line([(x, y), (x + q * 0.7 * math.cos(a), y - q * 0.7 * math.sin(a))], "#c22a1c", 1.8).oval(x, y, q * 0.12, q * 0.12, "#23201c")
    b.grime(0.4, 57, 0.15)


@picture("pianokeys")
def _p_pianokeys(b, r):
    b.fill("#0f0d10"); n = 30
    for i in range(n):
        if r.random() > 0.07:
            b.rect(i * 100 / n + 0.12, 4, (i + 1) * 100 / n - 0.12, 98, tuple(np.array([0.94, 0.90, 0.80]) * r.uniform(0.82, 1.0)))
    for i in range(n):
        if i % 7 in (0, 1, 3, 4, 5):
            b.rect((i + 0.68) * 100 / n, 3, (i + 1.30) * 100 / n, 62, "#141216")
    b.grime(0.25, 59, 0.0)


@picture("harp")
def _p_harp(b, r):
    """The inside of a grand piano: gold frame and strings over the sounding board."""
    b.fill("#8a5a30")
    for i in range(30):
        b.line([(0, i * 3.4), (100, i * 3.4 + 6)], "#7a4c26", 0.8)
    for i in range(44):
        b.line([(3 + i * 2.15, 4), (12 + i * 1.75, 97)], "#e8e0cc" if i > 14 else "#c98a4a", 0.42)
    for p in (((0, 0), (100, 0), (100, 9), (0, 9)), ((0, 90), (100, 90), (100, 100), (0, 100)), ((0, 0), (6, 0), (6, 100), (0, 100)), ((30, 5), (36, 5), (44, 95), (38, 95)), ((66, 5), (71, 5), (74, 95), (69, 95))):
        b.poly(p, "#d8a63e")
    for x in range(5, 98, 7):
        b.oval(x, 4.5, 1.7, 1.7, "#5a3c14")
    b.grime(0.35, 61, 0.1)


@picture("phone")
def _p_phone(b, r):
    b.fill("#8b8f92").rect(6, 3, 94, 97, "#23242a", round_=8).rect(12, 8, 40, 88, "#17171b", round_=10).oval(26, 20, 13, 11, "#33343c").oval(26, 76, 13, 11, "#33343c").rect(48, 8, 88, 22, "#a6abae", round_=3).oval(68, 47, 20, 20, "#a6abae").oval(68, 47, 17, 17, "#2c2d34")
    for i in range(10):
        a = i * 0.56 + 0.5; b.oval(68 + 12.4 * math.cos(a), 47 + 12.4 * math.sin(a), 3.1, 3.1, "#d9dcde")
    b.oval(68, 47, 6, 6, "#c7a14a").rect(52, 76, 84, 90, "#75797d", round_=3).rect(56, 80, 80, 88, "#141418"); b.grime(0.3, 63, 0.1)


@picture("clock")
def _p_clock(b, r):
    b.fill("#3a2115").oval(50, 50, 48, 48, "#c9973f").oval(50, 50, 42, 42, "#efe5cc")
    for i in range(12):
        a = i * math.pi / 6; b.line([(50 + 38 * math.sin(a), 50 - 38 * math.cos(a)), (50 + (30 if i % 3 == 0 else 34) * math.sin(a), 50 - (30 if i % 3 == 0 else 34) * math.cos(a))], "#1c1510", 3.0 if i % 3 == 0 else 1.6)
    moon_eye(b, 50, 66, 9, "#8a5a2a", "#efe5cc"); b.line([(50, 50), (38, 32)], "#1c1510", 3.6).line([(50, 50), (64, 20)], "#1c1510", 2.4).oval(50, 50, 3.4, 3.4, "#a02a20"); b.grime(0.2, 65, 0.0)


@picture("chalk")
def _p_chalk(b, r):
    b.fill("#6a4226").rect(4, 4, 96, 96, "#1f2a28"); c = "#e8ece2"
    b.oval(24, 28, 13, 5, None, c, 1.2).oval(24, 24, 13, 5, None, c, 1.2).oval(24, 20, 13, 5, None, c, 1.2).line([(14, 14), (24, 9), (33, 14)], c, 1.2)              # pancakes
    b.oval(60, 25, 13, 15, None, c, 1.2).oval(60, 25, 5, 5, "#f2c23a").oval(84, 27, 4, 8, None, c, 1.2)                                                               # an egg
    b.poly([(16, 52), (40, 52), (28, 80)], None or "#c23a2a").line([(16, 52), (40, 52), (28, 80), (16, 52)], c, 1.2).oval(25, 58, 2, 2, "#f2c23a").oval(31, 60, 2, 2, "#f2c23a")   # a slice
    b.line([(56, 60), (56, 82), (74, 82), (74, 60), (56, 60)], c, 1.2).line([(74, 65), (81, 65), (81, 76), (74, 76)], c, 1.2).line([(61, 54), (64, 49), (61, 44)], c, 1.0).line([(68, 54), (71, 49), (68, 44)], c, 1.0); b.shade(lambda u, v: 0.9 + 0.25 * nz.fbm2(u * 6, v * 6, 3, seed=5))


@picture("stove")
def _p_stove(b, r):
    b.fill("#a9b0b2").rect(3, 3, 97, 97, "#30343a", round_=3)
    for x in (27, 73):
        for y in (28, 72):
            b.oval(x, y, 20, 20, "#1a1c20").oval(x, y, 11, 11, "#4a4f56").oval(x, y, 7, 7, "#23262b")
            for a in range(8):
                b.line([(x + 8 * math.cos(a * math.pi / 4), y + 8 * math.sin(a * math.pi / 4)), (x + 19 * math.cos(a * math.pi / 4), y + 19 * math.sin(a * math.pi / 4))], "#6a7078", 2.0)
    b.grime(0.4, 67, 0.1)


@picture("oven")
def _p_oven(b, r):
    b.fill("#b8bec0").rect(2, 2, 98, 98, "#ced3d4", round_=2)
    for i in range(6):
        b.oval(12 + i * 15.2, 11, 4.4, 4.4, "#2a2d31").line([(12 + i * 15.2, 11), (12 + i * 15.2 + r.uniform(-3, 3), 7.6)], "#e8e8e8", 1.2)
    b.rect(8, 26, 92, 90, "#8a9294", round_=4).rect(18, 40, 82, 76, "#14181c", round_=3).rect(20, 42, 80, 74, "#3a2212").rect(12, 29, 88, 33, "#eef0f0", round_=2); b.grime(0.42, 69, 0.15)


@picture("record")
def _p_record(b, r):
    b.fill("#3a2a22").rect(3, 3, 97, 97, "#54402f").oval(48, 50, 41, 41, "#17171b")
    for q in range(12, 41, 3):
        b.oval(48, 50, q, q, None, "#2c2c33", 0.6)
    b.oval(48, 50, 13, 13, "#d8482f").oval(48, 50, 1.6, 1.6, "#e8e8e8").line([(90, 14), (84, 40), (66, 54)], "#d0d3d6", 2.6).oval(90, 14, 5, 5, "#a9acb0"); b.grime(0.2, 71, 0.1)


@picture("gold")
def _p_gold(b, r):
    b.fill("#1c1210").rect(4, 4, 96, 96, "#c9973f").rect(8, 8, 92, 92, "#2a1b20").oval(50, 44, 31, 31, "#c98f22")
    for q in range(11, 31, 2):
        b.oval(50, 44, q, q, None, "#f0c654" if q % 4 == 1 else "#a8741a", 0.7)
    b.poly([(50, 44), (72, 20), (78, 28)], "#ffe9a0").poly([(50, 44), (26, 66), (22, 58)], "#ffe9a0").oval(50, 44, 10, 10, "#8a1f22").oval(50, 44, 1.6, 1.6, "#1c1210").rect(34, 80, 66, 87, "#e0b85a")


@picture("liftdial")
def _p_liftdial(b, r):
    b.fill("#5a3a1c").rect(1.5, 3, 98.5, 97, "#c9973f", round_=6).rect(4, 8, 96, 92, "#2a1c18", round_=4).oval(50, 92, 44, 76, "#e8dcc0").oval(50, 92, 18, 30, "#c9973f").rect(1.5, 91, 98.5, 97, "#c9973f")
    for i in range(4):
        a = math.pi * (0.88 - 0.253 * i); x, y = 50 + 34 * math.cos(a), 92 - 59 * math.sin(a); [b.oval(x + (q - i / 2) * 4.6, y, 1.8, 3.6, "#8a1f22") for q in range(i + 1)]
    b.line([(50, 92), (55, 28)], "#1a1210", 1.6).oval(50, 90, 3, 6, "#1a1210"); b.grime(0.3, 73, 0.1)


@picture("pizza")
def _p_pizza(b, r):
    b.fill("#c9a878").rect(3, 3, 97, 97, "#d8bb8c").oval(50, 50, 42, 42, "#b06a2a").oval(50, 50, 38, 38, "#e8b23a")
    for i in range(9):
        a, q = r.uniform(0, 6.28), r.uniform(4, 31); b.oval(50 + q * math.cos(a), 50 + q * math.sin(a), 5.4, 5.4, "#a4281c").oval(49 + q * math.cos(a), 49 + q * math.sin(a), 3.6, 3.6, "#c23a28")
    b.poly([(50, 50), (96, 30), (96, 66)], "#d8bb8c"); b.oval(82, 80, 3, 3, "#a4281c"); b.grime(0.2, 75, 0.1)


@picture("paper")
def _p_paper(b, r):
    b.fill("#d8d0ba"); moon_eye(b, 50, 16, 9, "#23201c", "#d8d0ba"); b.rect(6, 4, 94, 5, "#23201c").rect(6, 25, 94, 26, "#23201c").rect(8, 30, 48, 62, "#6a665c"); b.oval(28, 44, 9, 11, "#c4bca6").rect(16, 54, 40, 62, "#3a3732")
    for i in range(22):
        b.line([(54, 31 + i * 3), (r.uniform(84, 92), 31 + i * 3)], "#7a7568", 0.9)
    for i in range(10):
        b.line([(8, 67 + i * 3), (r.uniform(40, 48), 67 + i * 3)], "#7a7568", 0.9)


@picture("dart")
def _p_dart(b, r):
    b.fill("#2a1a12").oval(50, 50, 48, 48, "#17151a")
    for i in range(20):
        a0, a1 = i * math.pi / 10 - math.pi / 20, (i + 1) * math.pi / 10 - math.pi / 20
        for q0, q1, c in ((40, 37, ("#c2342a", "#2a8a4a")), (37, 24, ("#efe5cc", "#1c1a1e")), (24, 21, ("#c2342a", "#2a8a4a")), (21, 6, ("#efe5cc", "#1c1a1e"))):
            b.poly([(50 + q * math.sin(a), 50 - q * math.cos(a)) for q, a in ((q0, a0), (q0, a1), (q1, a1), (q1, a0))], c[i % 2])
    b.oval(50, 50, 6, 6, "#2a8a4a").oval(50, 50, 2.6, 2.6, "#c2342a"); b.line([(44, 38), (36, 26)], "#e8e8ea", 1.6).line([(62, 57), (74, 48)], "#e8c23a", 1.6); b.grime(0.25, 77, 0.0)


# ------------------------------------------------------------------------------- glowing pictures (unlit atlas "screen")
@picture("rain")
def _p_rain(b, r):
    """A city at night through wet glass."""
    b.fill("#0f1830"); b.shade(lambda u, v: np.stack([0.7 + 1.5 * v, 0.8 + 1.4 * v, 1.0 + 1.0 * v], 2))
    for i in range(9):
        x, w, h = r.uniform(-5, 95), r.uniform(10, 24), r.uniform(20, 66); b.rect(max(x, 0), 100 - h, min(x + w, 100), 100, tuple(np.array([0.035, 0.05, 0.10]) * r.uniform(0.8, 1.7)))
        for j in range(12):
            if r.random() < 0.55 and 2 < x < 86:
                q = r.uniform(0, w - 3); y = 100 - h + 4 + r.uniform(0, h * 0.8); b.rect(x + q, y, x + q + 2.4, y + 1.6, ["#ffcf7a", "#ff9a4a", "#7ad8ff"][int(r.integers(3))])
    for i in range(16):
        x, y = r.uniform(4, 96), r.uniform(45, 96); q = r.uniform(1.5, 4.5); b.oval(x, y, q, q * 0.5, tuple(np.array([[0.95, 0.6, 0.25], [0.9, 0.25, 0.45], [0.35, 0.75, 0.95]][int(r.integers(3))]) * 0.75))
    for i in range(46):
        x, y, h = r.uniform(2, 98), r.uniform(0, 90), r.uniform(2, 14); b.line([(x, y), (x + r.uniform(-1, 1), y + h)], "#5a7aa8", 0.5).oval(x, y + h, 0.9, 0.7, "#a8c8f0")


@picture("static")
def _p_static(b, r):
    n = r.random((48, 64)); lines_ = r.random(48); b.fill("#ffffff"); b.shade(lambda u, v: 0.16 + 0.80 * n[np.minimum((v * 48).astype(int), 47), np.minimum((u * 64).astype(int), 63)] ** 1.4 * (0.6 + 0.5 * lines_[np.minimum((v * 48).astype(int), 47)])); b.shade(lambda u, v: np.stack([0.80 + 0 * u, 0.92 + 0 * u, 1.0 + 0 * u], 2) * (1 - 1.1 * ((u - 0.5) ** 2 + (v - 0.5) ** 2))[..., None])


def _tube(b):
    b.shade(lambda u, v: (1 - 0.9 * ((u - 0.5) ** 2 + (v - 0.5) ** 2)) * (0.86 + 0.14 * np.sign(np.sin(v * 150))))


@picture("bars")
def _p_bars(b, r):
    for i, c in enumerate(("#e6e6e0", "#e6d23a", "#36d0d0", "#3ac04a", "#d040c0", "#d83a30", "#3048d8")):
        b.rect(i * 14.3, 0, (i + 1) * 14.3, 72, c)
    b.rect(0, 72, 100, 100, "#14141c").rect(20, 72, 44, 100, "#e6e6e0"); _tube(b)


@picture("eyeshow")
def _p_eyeshow(b, r):
    b.fill("#23105a").oval(50, 50, 46, 40, "#6a28c0").oval(50, 50, 38, 32, "#23105a"); b.poly([(6, 50)] + [(6 + 88 * i / 12, 50 - 30 * math.sin(math.pi * i / 12)) for i in range(13)] + [(94 - 88 * i / 12, 50 + 30 * math.sin(math.pi * i / 12)) for i in range(13)], "#f4f0ff").oval(56, 50, 19, 24, "#36c0ff").oval(57, 50, 9, 12, "#0a0a18").oval(61, 43, 4, 4, "#ffffff"); _tube(b)


@picture("moonshow")
def _p_moonshow(b, r):
    b.fill("#0c1a3a"); [b.oval(r.uniform(3, 97), r.uniform(3, 97), 0.9, 0.9, "#ffffff") for _ in range(26)]; b.oval(46, 50, 32, 36, "#fff0a8").oval(60, 42, 27, 31, "#0c1a3a").oval(28, 55, 2.6, 4, "#0c1a3a"); b.line([(26, 68), (34, 72), (42, 70)], "#0c1a3a", 3); _tube(b)


@picture("heartshow")
def _p_heartshow(b, r):
    b.fill("#5a0a30")
    for q, c in ((44, "#ff3f98"), (32, "#ffd0e4"), (20, "#ff3f98")):
        b.poly([(50 + q * 0.062 * 16 * math.sin(t) ** 3, 48 - q * 0.062 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 6.283, 40)], c)
    _tube(b)


@picture("cook")
def _p_cook(b, r):
    b.fill("#f2a03a").oval(50, 58, 34, 14, "#8a4a1c").oval(50, 52, 34, 14, "#e8b86a").oval(50, 44, 34, 14, "#8a4a1c").oval(50, 38, 34, 14, "#e8b86a").poly([(40, 34), (58, 32), (62, 42), (44, 44)], "#fff0a0").rect(0, 80, 100, 100, "#c2482a"); _tube(b)


@picture("fire")
def _p_fire(b, r):
    b.fill("#3a0a04")
    for q, c in ((1.0, "#c8260a"), (0.74, "#ff6a14"), (0.50, "#ffb22a"), (0.26, "#fff0a0")):
        b.poly([(50 - 48 * q, 100), (50 - 44 * q, 100 - 46 * q), (50 - 32 * q, 100 - 34 * q), (50 - 24 * q, 100 - 84 * q), (50 - 8 * q, 100 - 54 * q), (50 + 6 * q, 100 - 98 * q), (50 + 18 * q, 100 - 52 * q), (50 + 30 * q, 100 - 76 * q), (50 + 38 * q, 100 - 34 * q), (50 + 48 * q, 100)], c)


@picture("street")
def _p_street(b, r):
    """The front of the house across the street, windows lit and unlit."""
    b.fill("#171420"); base = np.array([[0.13, 0.10, 0.14], [0.09, 0.11, 0.16], [0.15, 0.11, 0.11]][int(r.integers(3))]); b.rect(0, 0, 100, 100, tuple(base))
    for j in range(20):
        b.line([(0, j * 5), (100, j * 5)], tuple(base * 0.86), 0.4)
    for j in range(4):
        b.rect(0, j * 25 + 23, 100, j * 25 + 24.5, tuple(base * 1.5))
        for i in range(4):
            x, y = 5 + i * 24.5, 4 + j * 25; k = r.random(); c = "#ffc468" if k < 0.22 else "#ff8a3a" if k < 0.30 else "#58c8d8" if k < 0.38 else "#0a0d18"; b.rect(x - 1.2, y - 1.2, x + 17.7, y + 17.4, tuple(base * 1.7)).rect(x, y, x + 16.5, y + 16, c)
            if k < 0.38:
                b.rect(x, y, x + r.uniform(3, 7), y + 16, tuple(np.array(rgb(c)) * 0.55)); b.rect(x + 13, y, x + 16.5, y + 16, tuple(np.array(rgb(c)) * 0.62))
                if r.random() < 0.4:
                    b.oval(x + 9.6, y + 9.6, 1.8, 2.0, "#1a1210").rect(x + 6.8, y + 11.6, x + 12.6, y + 16, "#1a1210")
            else:
                b.line([(x + 2, y + 13), (x + 9, y + 3)], "#1c2640", 1.4)
            b.line([(x + 8.2, y), (x + 8.2, y + 16)], tuple(base * 1.3), 0.9).line([(x, y + 7), (x + 16.5, y + 7)], tuple(base * 1.3), 0.7)


# ------------------------------------------------------------------------------- cutouts (atlas "decal")
def _blob(b, r, cx, cy, q, c, n=26, wild=0.35):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); f = 1 + wild * (0.6 * np.sin(a * 3 + r.uniform(0, 6)) + 0.4 * np.sin(a * 5 + r.uniform(0, 6)) + 0.35 * r.uniform(-1, 1, n)); b.poly([(cx + q * k * math.cos(t), cy + q * k * math.sin(t)) for k, t in zip(f, a)], c)


@picture("crack")
def _p_crack(b, r):
    for i in range(7):
        a = i * 0.9 + r.uniform(-0.3, 0.3); p = np.array([50.0, 50.0]); w = r.uniform(1.4, 2.2)
        while w > 0.35 and 3 < p[0] < 97 and 3 < p[1] < 97:
            a += r.uniform(-0.6, 0.6); q = p + r.uniform(4, 9) * np.array([math.cos(a), math.sin(a)]); b.line([tuple(p), tuple(q)], "#1c1714", w); p = q; w *= 0.86
            if r.random() < 0.3:
                e = a + r.choice([-1, 1]) * 0.9; b.line([tuple(p), tuple(p + 8 * np.array([math.cos(e), math.sin(e)]))], "#1c1714", w * 0.7)
    _blob(b, r, 50, 50, 6, "#2a221d")


@picture("lath")
def _p_lath(b, r):
    """A fist-sized piece of wall missing: laths behind plaster."""
    k = int(r.integers(1000)); a = np.linspace(0, 2 * np.pi, 34, endpoint=False); g = np.random.default_rng(k); f = 1 + 0.16 * np.sin(a * 3 + k) + 0.10 * np.sin(a * 5 + 2 * k) + 0.07 * g.uniform(-1, 1, 34); edge = lambda q: [(50 + q * v * math.cos(t), 50 + q * v * math.sin(t)) for v, t in zip(f, a)]                             # noqa: E731
    b.poly(edge(38), "#d8d0c0").poly(edge(33), "#1a120d")
    for y in range(18, 84, 8):                                               # each lath is as long as the hole is wide there
        w = [x for x, yy in edge(33) if abs(yy - y - 2) < 9]
        if len(w) > 1 and max(w) - min(w) > 12:
            b.poly([(min(w) + 2, y), (max(w) - 2, y + r.uniform(-1, 1)), (max(w) - 2, y + 5), (min(w) + 2, y + 5)], tuple(np.array([0.44, 0.32, 0.21]) * r.uniform(0.7, 1.1)))


@picture("soot")
def _p_soot(b, r):
    for i in range(240):
        a, q = r.uniform(0, 6.28), 46 * r.random() ** 0.8; b.oval(50 + q * math.cos(a), 50 + q * math.sin(a), 1.2 + 5 * (1 - q / 46), 1.2 + 5 * (1 - q / 46), tuple(np.array([0.07, 0.06, 0.06]) * r.uniform(0.7, 1.6)))


@picture("splat")
def _p_splat(b, r):
    _blob(b, r, 50, 46, 22, "#ffffff", 40, 0.55)
    for i in range(20):
        a, q = r.uniform(0, 6.28), r.uniform(22, 46); e = r.uniform(0.8, 3.4); b.oval(50 + q * math.cos(a), 46 + q * math.sin(a), e, e, "#ffffff")
    for x in (38, 47, 58):
        h = r.uniform(24, 48); b.line([(x, 50), (x, 46 + h)], "#ffffff", 2.6).oval(x, 46 + h, 2.0, 2.4, "#ffffff")


@picture("boots")
def _p_boots(b, r):
    for x, y in ((32, 28), (66, 70)):
        b.oval(x, y - 8, 9, 14, "#2a221e").oval(x, y + 15, 7, 7, "#2a221e")
        for i in range(5):
            b.line([(x - 9, y - 18 + i * 5), (x + 9, y - 18 + i * 5)], "#4a3e36", 1.4)


@picture("tapex")
def _p_tapex(b, r):
    b.poly([(8, 16), (16, 8), (92, 84), (84, 92)], "#e8e23a").poly([(84, 8), (92, 16), (16, 92), (8, 84)], "#f2ec5a")


@picture("cards")
def _p_cards(b, r):
    for i in range(9):
        x, y, a = r.uniform(18, 82), r.uniform(18, 82), r.uniform(0, 3.14); c, s_ = math.cos(a), math.sin(a); q = lambda u, v: (x + u * c - v * s_, y + u * s_ + v * c)                # noqa: E731
        b.poly([q(-7, -10), q(7, -10), q(7, 10), q(-7, 10)], "#f2ead8"); b.poly([q(0, -4), q(3.4, 0), q(0, 4), q(-3.4, 0)], "#c2342a" if i % 2 else "#1c1a20")


@picture("shards")
def _p_shards(b, r):
    for i in range(70):
        x, y, a, q = r.uniform(8, 92), r.uniform(8, 92), r.uniform(0, 6.28), r.uniform(2.0, 8.0); b.poly([(x + q * math.cos(a), y + q * math.sin(a)), (x + q * 0.7 * math.cos(a + 2.0), y + q * 0.7 * math.sin(a + 2.0)), (x + q * 0.5 * math.cos(a + 4.0), y + q * 0.5 * math.sin(a + 4.0))], ["#cfe6f0", "#8fb4c8", "#f4fbff"][i % 3])


@picture("confetti")
def _p_confetti(b, r):
    for i in range(110):
        x, y, a = r.uniform(3, 97), r.uniform(3, 97), r.uniform(0, 3.14); c, s_ = 1.8 * math.cos(a), 1.8 * math.sin(a); b.poly([(x + c, y + s_), (x - s_ * .5, y + c * .5), (x - c, y - s_), (x + s_ * .5, y - c * .5)], ["#ff3f98", "#ffd23a", "#36d0c0", "#f4f0e0", "#7a5aff"][i % 5])


@picture("skull")
def _p_skull(b, r):
    """Marker drawings on a wall: no words, just opinions."""
    c = "#ffffff"; b.oval(50, 42, 30, 28, None, c, 4).oval(39, 42, 7, 8, c).oval(61, 42, 7, 8, c).line([(38, 66), (38, 82), (62, 82), (62, 66)], c, 4).line([(46, 68), (46, 82)], c, 3).line([(54, 68), (54, 82)], c, 3)


@picture("crown")
def _p_crown(b, r):
    b.line([(16, 74), (14, 34), (33, 54), (50, 24), (67, 54), (86, 34), (84, 74), (16, 74)], "#ffffff", 4.4).line([(18, 84), (82, 84)], "#ffffff", 4.4)


@picture("ringbolt")
def _p_ringbolt(b, r):
    b.oval(50, 50, 42, 42, None, "#ffffff", 4.4).poly([(56, 16), (30, 54), (48, 54), (42, 84), (70, 44), (52, 44), (62, 16)], "#ffffff")


@picture("eyemark")
def _p_eyemark(b, r):
    c = "#ffffff"; b.oval(50, 50, 40, 40, None, c, 4.4).line([(22, 50), (36, 38), (50, 34), (64, 38), (78, 50), (64, 62), (50, 66), (36, 62), (22, 50)], c, 4).oval(50, 50, 8, 8, c)


@picture("catmark")
def _p_cat_scrawl(b, r):
    """A cat drawn by somebody who had been awake for three days."""
    c = "#ffffff"; b.oval(50, 56, 27, 24, None, c, 4).line([(28, 42), (26, 16), (42, 33)], c, 4).line([(72, 42), (74, 16), (58, 33)], c, 4).oval(40, 52, 4, 6, c).oval(60, 52, 4, 6, c).line([(42, 66), (50, 71), (58, 66)], c, 3.4).line([(18, 60), (34, 62)], c, 2.6).line([(82, 60), (66, 62)], c, 2.6)


@picture("peel")
def _p_peel(b, r):
    """A strip of wallpaper that gave up."""
    b.poly([(6, 0), (94, 0), (92, 40), (97, 70), (80, 92), (60, 82), (44, 99), (24, 88), (10, 96), (4, 60)], "#e8dcc2")
    for x in (24, 50, 76):
        b.line([(x, 0), (x - 1, 80)], "#b9a57c", 3); [b.oval(x - 13, y, 4, 5, "#b9a57c") for y in range(8, 84, 18)]
    b.shade(lambda u, v: 1.05 - 0.35 * np.abs(np.sin(v * 7 + u)))


@picture("damp")
def _p_damp(b, r):
    s = np.random.default_rng(9)                                             # mold: speckles that crowd toward the middle, and a few runs
    for i in range(210):
        a, q = s.uniform(0, 6.283), 46 * s.random() ** 0.62; w = s.uniform(0.8, 3.4) * (1.25 - q / 50); x, y = 50 + q * math.cos(a), 46 + q * 0.86 * math.sin(a)
        b.oval(x, y, w, w * s.uniform(0.7, 1.1), ("#4a4438", "#3a3a34", "#5a5444", "#2e322e")[i % 4])
    for i in range(9):
        x = s.uniform(24, 76); y = s.uniform(48, 60); b.line([(x, y), (x + s.uniform(-1, 1), y + s.uniform(14, 36))], "#4a4438", s.uniform(0.8, 1.8))


def lines(a, b, step, must=(), dense=()):
    """Grid lines from a to b: multiples of `step`, every position in `must`, and finer lines inside the `dense`
    (lo, hi, step) stretches. Lines closer than 15 cm to a wanted one are dropped, so no sliver triangles appear."""
    keep = {round(float(a), 4), round(float(b), 4)} | {round(float(m), 4) for m in must if a + 0.02 < m < b - 0.02}
    for lo, hi, st in dense:
        lo, hi = max(a, lo), min(b, hi)
        if hi - lo > 0.05:
            keep |= {round(float(q), 4) for q in np.arange(math.ceil(lo / st - 1e-6) * st, hi + 1e-6, st) if min([abs(q - k) for k in keep] + [9]) > 0.12 and a < q < b}
    inside = lambda q: any(lo - 0.02 < q < hi + 0.02 for lo, hi, _ in dense)                                    # noqa: E731
    base = [q for q in np.arange(math.ceil(a / step) * step, b + 1e-6, step) if a < q < b and not inside(q) and min(abs(q - k) for k in keep) > 0.15]
    out = sorted(keep | {round(float(q), 4) for q in base}); return np.array(out)


def point_tri(p, T):
    """Distance from one point to every triangle in T (n, 3, 3)."""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; ab, ac, ap = b - a, c - a, p - a
    d1, d2 = (ab * ap).sum(1), (ac * ap).sum(1); bp = p - b; d3, d4 = (ab * bp).sum(1), (ac * bp).sum(1); cp = p - c; d5, d6 = (ab * cp).sum(1), (ac * cp).sum(1)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2; den = np.where(np.abs(va + vb + vc) < 1e-14, 1e-14, va + vb + vc)
    q = a + ab * (vb / den)[:, None] + ac * (vc / den)[:, None]; inside = (va >= 0) & (vb >= 0) & (vc >= 0)
    best = np.where(inside, np.linalg.norm(p - q, axis=1), 1e9)
    for s0, e in ((a, ab), (a, ac), (b, c - b)):
        t = np.clip(((p - s0) * e).sum(1) / np.maximum((e * e).sum(1), 1e-14), 0, 1); best = np.minimum(best, np.linalg.norm(p - s0 - e * t[:, None], axis=1))
    return best


# =============================================================================================== the building
class Space(object):
    """One named space: a room, a gallery, a corridor, the big hall in the middle, a balcony."""
    def __init__(self, key, title, kind="room", node=None, light="#ffffff", hero="", wall=("plaster", None), floor=("concrete", None), ceil=("plaster", None), low=0.0):
        self.key, self.title, self.kind, self.node, self.light, self.hero = key, title, kind, node or key, light, hero
        self.wall, self.floor, self.ceil, self.low, self.cells, self.level = wall, floor, ceil, low, {}, None

    def box(self, level=None):
        c = np.array(self.cells[self.level if level is None else level]); return c.min(0), c.max(0) + 1


INDOOR = ("room", "hall", "anchor", "nook")


# =============================================================================================== furniture
IVORY = (0.90, 0.84, 0.70)


class Furniture(object):
    """Things that hotels, record shops and chapels have. All methods draw in the coordinates of the innermost `with k.here(...)`:
    origin on the floor, +z is the front. Parts come from the trim sheet (T), the props atlas (card, boxed) or plain paint (P)."""

    # ---- small tools
    def bx(self, name, w, h, d, x=0.0, y=0.0, z=0.0, tint=(1, 1, 1), collide=None, rx=0.0, ry=0.0, rz=0.0):
        m = mf.box(w, h, d)
        if rx or ry or rz:
            m = m.move(0, -h / 2, 0).rotate(x=rx, y=ry, z=rz).move(0, h / 2, 0)
        self.T(name, m.move(x, y, z), tint, collide)

    def P(self, mesh, tint, collide=None, mat="plain"):
        """Painted, no picture on it."""
        self.B(mat, mesh, tint, collide)

    def boxed(self, w, h, d, cell, x=0.0, y=0.0, z=0.0, tint=(1, 1, 1), collide=None, ry=0.0, rx=0.0, rz=0.0):
        """A box with the same picture on every side."""
        m = self.fit(mf.box(w, h, d), cell)
        if rx or ry or rz:
            m = m.move(0, -h / 2, 0).rotate(x=rx, y=ry, z=rz).move(0, h / 2, 0)
        self.B("props", m.move(x, y, z), tint, collide)

    def card(self, cell, center, normal, w, h, up=(0, 1, 0), tint=(1, 1, 1), off=0.012, spin=0.0, mat="props"):
        """One picture. mat "props" is lit, "screen" glows (its cells are in k.screens)."""
        self.quad(mat, center, normal, w, h, up, (self.cells_ if mat == "props" else self.screens)[cell], tint, spin, off)

    def round_card(self, cell, center, normal, r, seg=14, tint=(1, 1, 1), up=(0, 1, 0), mat="props"):
        n = unit(np.asarray(normal, float)); u_ = np.asarray(up, float); u_ = unit(u_ - n * float(u_ @ n)) if abs(float(u_ @ n)) < 0.95 else unit(np.cross(n, [1.0, 0, 0])); r_ = np.cross(u_, n); u0, v0, u1, v1 = (self.cells_ if mat == "props" else self.screens)[cell]; a = np.arange(seg) * 2 * np.pi / seg; c = np.asarray(center, float)
        P_ = np.concatenate([[c], c + r * (np.cos(a)[:, None] * r_ + np.sin(a)[:, None] * u_)]); UV = np.concatenate([[[0.5, 0.5]], np.stack([0.5 + 0.5 * np.cos(a), 0.5 + 0.5 * np.sin(a)], 1)]) * [u1 - u0, v1 - v0] + [u0, v0]
        m = mf.Mesh(P_, np.array([(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]), np.tile(n, (seg + 1, 1)), UV); f = np.cross(P_[1] - P_[0], P_[2] - P_[0])
        if f @ n < 0:
            m.I = m.I[:, ::-1].copy()
        self.B(mat, m, tint)

    def rods(self, name, segs, r=0.02, tint=(1, 1, 1)):
        for a, b in segs:
            self.T(name, rod(a, b, r), tint)

    def glass(self, center, normal, w, h, color=(0.6, 0.8, 0.9), a=0.12, up=(0, 1, 0)):
        """A pane you can see through (drawn blended, without texture)."""
        n = unit(np.asarray(normal, float)); u_ = np.asarray(up, float); u_ = unit(u_ - n * float(u_ @ n)); r_ = np.cross(u_, n); c = np.asarray(center, float); m = mf.Mesh(np.array([c - r_ * w / 2 - u_ * h / 2, c + r_ * w / 2 - u_ * h / 2, c + r_ * w / 2 + u_ * h / 2, c - r_ * w / 2 + u_ * h / 2]), np.array([[0, 1, 2], [0, 2, 3]]), None, np.zeros((4, 2)))
        m.C[:, :3] = rgb(color); m.C[:, 3] = [a * 0.7, a, a * 1.5, a * 0.8]; self.beams.append(self._in(m))

    # ---- lights
    def bulb(self, p, color, power=2.0, reach=6.0, size=0.05, halo=0.45, a=0.30, lamp=True):
        p = np.asarray(p, float); self.glow(octa(p, size), color, 1.25)
        if halo:
            self.halo(p, halo, color, a)
        if lamp:
            self.lamp(p, color, power, reach)

    def shade_lamp(self, p, color, r=0.17, h=0.22, power=2.4, reach=6.0, halo=0.55):
        """Glowing cloth shade around a point."""
        p = np.asarray(p, float); m = mf.lathe([(r, -h / 2), (r * 0.62, h / 2)], 8); c = rgb(color); m.C[:, :3] = np.where((m.P[:, 1] < 0)[:, None], np.minimum(c * 1.15 + 0.10, 1.4), c * 0.72); self.B("glow", m.move(*p)); self.lamp(p, color, power, reach)
        if halo:
            self.halo(p, halo, color, 0.20)

    def table_lamp(self, y=0.0, color="#ffd08a", power=2.2, reach=6.0, x=0.0, z=0.0, tint=(1, 1, 1)):
        self.T("brass", mf.lathe([(0.09, 0.0), (0.03, 0.05), (0.055, 0.14), (0.015, 0.24), (0.012, 0.30)], 6).move(x, y, z), tint); self.shade_lamp((x, y + 0.38, z), color, power=power, reach=reach)

    def floor_lamp(self, color="#ffd08a", power=3.4, reach=7.5, h=1.62, fallen=False):
        self.T("brass", mf.cylinder(0.16, 0.04, 8)); self.T("brass", rod((0, 0.03, 0), (0, h - 0.1, 0), 0.018)); self.shade_lamp((0, h, 0), color, 0.24, 0.30, power, reach, 0.75)

    def sconce(self, p, n, color, power=2.6, reach=6.5, tint=(1, 1, 1)):
        """Two-armed wall lamp."""
        p, n = np.asarray(p, float), unit(np.asarray(n, float)); s_ = np.cross([0, 1.0, 0], n); self.quad("trim", p, n, 0.12, 0.30, uv=self.strip_uv("brass", 0.12), off=0.03, tint=tint)
        for e in (-1, 1):
            q = p + n * 0.14 + s_ * e * 0.13; self.T("brass", rod(p + n * 0.02 - [0, 0.05, 0], q - [0, 0.05, 0], 0.014), tint); m = mf.lathe([(0.028, -0.02), (0.062, 0.12)], 6); m.C[:, :3] = rgb(color) * 1.15; self.B("glow", m.move(*q))
        self.halo(p + n * 0.16 + [0, 0.05, 0], 0.62, color, 0.22, n); self.lamp(p + n * 0.34 + [0, 0.10, 0], color, power, reach)

    def pendant(self, p, top, color, power=4.0, reach=8.0, r=0.26, shade="black", tint=(1, 1, 1), halo=0.8, aim=None, half=80.0):
        """Metal shade on a cable that hangs from height `top`."""
        p = np.asarray(p, float); self.T("black", rod((p[0], top, p[2]), p + [0, 0.18, 0], 0.012)); self.T(shade, mf.lathe([(r, 0.0), (r * 0.55, 0.13), (0.05, 0.20)], 9, cap_ends=False).move(*p), tint); self.glow(mf.disc(r * 0.86, 7).flip().move(p[0], p[1] + 0.02, p[2]), color, 1.2)
        if halo:
            self.halo(p - [0, 0.05, 0], halo, color, 0.20, (0, 0, 1))
        self.lamp(p - [0, 0.12, 0], color, power, reach, p - [0, 3.0, 0] if aim is None else aim, half)      # a metal shade: the light falls down, the ceiling stays dark
        self.lamp(p - [0, 0.20, 0], color, power * 0.10, reach * 0.8)

    def chandelier(self, p, top, r=0.8, arms=6, color="#ffcf8a", power=9.0, reach=12.0, tint=(1, 1, 1), drops=True, missing=()):
        p = np.asarray(p, float); self.T("brass", rod((p[0], top, p[2]), p + [0, 0.5, 0], 0.022), tint); self.T("brass", mf.lathe([(0.03, -0.32), (0.10, -0.18), (0.04, 0.0), (0.12, 0.16), (0.03, 0.55)], 8).move(*p), tint); self.T("brass", mf.torus(r, 0.022, 14, 3).move(*p), tint)
        for i in range(arms):
            a = i * 2 * math.pi / arms; d = np.array([math.cos(a), 0, math.sin(a)]); q = p + d * r; self.T("brass", rod(p + [0, 0.12, 0], q + [0, 0.03, 0], 0.014), tint)
            if i not in missing:
                self.P(rod(q + [0, 0.02, 0], q + [0, 0.15, 0], 0.026), (0.92, 0.88, 0.78)); self.glow(octa(q + [0, 0.19, 0], 0.024, 0.05), color, 1.3); self.halo(q + [0, 0.19, 0], 0.26, color, 0.34)
            if drops:
                for t, w in ((0.40, 0.034), (0.76, 0.028)):                  # cut glass: flat diamonds, seen from both sides
                    b = p + d * r * t - [0, 0.04 + 0.10 * t, 0]; m = mf.Mesh(np.array([b + [0, w * 2.2, 0], b + d * w, b - [0, w * 2.2, 0], b - d * w]), np.array([(0, 1, 2), (0, 2, 3)]), None, np.zeros((4, 2))); m.C[:, :3] = [(1.0, 1.1, 1.2), (0.62, 0.72, 0.84), (0.95, 1.0, 1.1), (0.45, 0.52, 0.62)]; self.B("cloth", m)
        self.lamp(p - [0, 0.45, 0], color, power, reach)

    def candle(self, p, h=0.14, color="#ffb95a", power=0.0):
        p = np.asarray(p, float); self.P(mf.cylinder(0.03, h, 5, True).move(*p), (0.92, 0.86, 0.74)); self.glow(octa(p + [0, h + 0.045, 0], 0.016, 0.042), color, 1.3); self.halo(p + [0, h + 0.05, 0], 0.22, color, 0.30)
        if power:
            self.lamp(p + [0, h + 0.10, 0], color, power, 4.5)

    # ---- seats, tables, beds
    def chair(self, tint=(1, 1, 1), seat=(0.55, 0.16, 0.14), style="wood", solid=False):
        for x in (-0.19, 0.19):
            self.T(style, rod((x, 0, 0.19), (x, 0.43, 0.18), 0.024), tint); self.T(style, rod((x, 0, -0.21), (x * 1.04, 0.96, -0.25), 0.024), tint)
        self.bx("leather", 0.45, 0.07, 0.44, 0, 0.41, 0, seat); self.bx(style, 0.44, 0.16, 0.035, 0, 0.78, -0.235, tint); self.bx(style, 0.40, 0.06, 0.03, 0, 0.60, -0.225, tint)
        if solid:
            self.block((0, 0.45, 0), (0.45, 0.9, 0.5), "wood chair")

    def stool(self, h=0.74, seat=(0.60, 0.14, 0.12)):
        self.T("steel", mf.cylinder(0.19, 0.03, 8)); self.T("steel", rod((0, 0.02, 0), (0, h, 0), 0.028)); self.T("leather", mf.cylinder(0.19, 0.09, 9).move(0, h - 0.03, 0), seat)

    def table(self, w=1.4, d=0.8, h=0.76, style="wood", tint=(1, 1, 1), solid=True):
        self.bx(style, w, 0.06, d, 0, h - 0.06, 0, tint); self.bx(style, w - 0.14, 0.10, d - 0.14, 0, h - 0.16, 0, tint)
        for x in (-1, 1):
            for z in (-1, 1):
                self.bx(style, 0.07, h - 0.06, 0.07, x * (w / 2 - 0.08), 0, z * (d / 2 - 0.08), tint)
        if solid:
            self.block((0, h / 2, 0), (w, h, d), "wood table")

    def round_table(self, r=0.5, h=0.76, cloth=None, style="wood", tint=(1, 1, 1), solid=True):
        self.T(style, mf.cylinder(r, 0.05, 12).move(0, h - 0.05, 0), tint) if cloth is None else None; self.T(style, mf.lathe([(0.26, 0.0), (0.05, 0.10), (0.05, h - 0.05)], 6), tint)
        if cloth is not None:
            n = 16; a = np.arange(n) * 2 * np.pi / n; q = np.stack([np.cos(a), np.sin(a)], 1); k = 1.10 + 0.07 * np.cos(a * 8); P_ = np.concatenate([[[0, h + 0.006, 0]], np.stack([q[:, 0] * r * 1.02, np.full(n, h + 0.006), q[:, 1] * r * 1.02], 1), np.stack([q[:, 0] * r * k, h - 0.26 - 0.05 * np.cos(a * 4), q[:, 1] * r * k], 1)])
            I_ = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [t for i in range(n) for t in ((1 + i, 1 + (i + 1) % n, 1 + n + (i + 1) % n), (1 + i, 1 + n + (i + 1) % n, 1 + n + i))]; m = mf.Mesh(P_, np.array(I_), None, P_[:, [0, 2]]); m.C[:, :3] = rgb(cloth) * np.where(np.abs(m.P[:, 1:2] - h) < 0.02, 1.0, 0.72 + 0.12 * (np.arange(len(P_)) % 2)[:, None]); self.B("cloth", m)
        if solid:
            self.block((0, h / 2, 0), (2 * r * 0.86, h, 2 * r * 0.86), "wood table")

    def sofa(self, w=1.9, tint=(0.45, 0.12, 0.14), solid=True, seats=None):
        t = np.asarray(tint, float); self.bx("leather", w, 0.26, 0.84, 0, 0.12, 0, t * 0.8); self.bx("leather", w, 0.56, 0.22, 0, 0.36, -0.33, t, rx=-8); n = seats or max(1, int(round(w / 0.75))); g = (w - 0.44) / n
        for e in (-1, 1):
            self.bx("leather", 0.22, 0.46, 0.86, e * (w / 2 - 0.10), 0.14, 0.01, t)
        for i in range(n):
            self.bx("leather", g - 0.02, 0.15, 0.60, -w / 2 + 0.22 + g * (i + 0.5), 0.38, 0.09, t * 1.12)
        self.bx("wood", w - 0.10, 0.12, 0.70, 0, 0, 0, (0.4, 0.35, 0.35))
        if solid:
            self.block((0, 0.29, 0.02), (w, 0.58, 0.84), "cloth sofa"); self.block((0, 0.62, -0.34), (w, 0.62, 0.24), "cloth sofa")

    def pillow(self, x, y, z, ry=0.0, w=0.62, d=0.40, tint=(1.0, 0.98, 0.94), rx=0.0, rz=0.0):
        m = mf.sphere(0.5, 7, 4).scale(w, 0.20, d); self.T("cloth", m.rotate(x=rx, y=ry, z=rz).move(x, y + 0.08, z), tint)

    def bed(self, w=1.7, l=2.1, quilt=(0.60, 0.20, 0.24), made=True, head=1.25, tint=(1, 1, 1), solid=True, pillows=2):
        """Head end at -z."""
        self.bx("wood", w + 0.10, 0.26, l, 0, 0.10, 0, tint); self.bx("cloth", w, 0.24, l - 0.06, 0, 0.36, 0.02); self.bx("wood", w + 0.26, head, 0.09, 0, 0, -l / 2, tint); self.bx("wood", w + 0.34, 0.09, 0.14, 0, head - 0.04, -l / 2, tint); self.bx("wood", w + 0.18, 0.62, 0.08, 0, 0, l / 2, tint)
        for x in (-1, 1):
            self.T("brass", octa((x * (w / 2 + 0.12), head + 0.12, -l / 2), 0.055, 0.075))
        if made:
            self.bx("leather", w + 0.05, 0.10, l * 0.66, 0, 0.53, l * 0.155, quilt); self.bx("cloth", w + 0.05, 0.105, 0.24, 0, 0.53, -l * 0.23)
            for e in (-1, 1):
                self.bx("leather", 0.05, 0.30, l * 0.66, e * (w / 2 + 0.03), 0.28, l * 0.155, np.asarray(rgb(quilt)) * 0.8)
        for i in range(pillows):
            self.pillow((i - (pillows - 1) / 2) * 0.72, 0.58, -l / 2 + 0.32, rx=-14, ry=4 * (i - 0.5))
        if solid:
            self.block((0, 0.31, 0), (w + 0.1, 0.62, l), "cloth bed"); self.block((0, head / 2, -l / 2), (w + 0.26, head, 0.12), "wood bed")

    def nightstand(self, tint=(1, 1, 1), lamp=None, power=2.0, reach=6.0):
        self.bx("wood", 0.48, 0.56, 0.40, 0, 0.04, 0, tint); self.bx("wood", 0.54, 0.04, 0.46, 0, 0.60, 0, tint)
        for y in (0.16, 0.40):
            self.bx("wood", 0.40, 0.17, 0.02, 0, y, 0.205, np.asarray(tint) * 1.25); self.T("brass", octa((0, y + 0.085, 0.235), 0.022))
        if lamp is not None:
            self.table_lamp(0.64, lamp, power, reach)

    def dresser(self, w=1.3, h=0.95, d=0.5, rows=3, tint=(1, 1, 1), open_=(), solid=True):
        self.bx("wood", w, h - 0.05, d, 0, 0.02, 0, tint); self.bx("wood", w + 0.08, 0.05, d + 0.06, 0, h - 0.04, 0.01, tint); g = (h - 0.16) / rows
        for i in range(rows):
            e = 0.24 if i in open_ else 0.0; self.bx("wood", w - 0.10, g - 0.04, 0.03 + e, 0, 0.08 + g * i, d / 2 + 0.005 + e / 2, np.asarray(tint) * 1.22)
            for x in (-w / 4, w / 4):
                self.T("brass", octa((x, 0.08 + g * (i + 0.45), d / 2 + 0.045 + e), 0.026))
        if solid:
            self.block((0, h / 2, 0), (w, h, d), "wood dresser")

    def wardrobe(self, w=1.3, h=2.15, d=0.58, cell="door", tint=(1, 1, 1)):
        self.bx("wood", w, h, d, 0, 0, 0, tint); self.bx("wood", w + 0.12, 0.10, d + 0.10, 0, h, 0, tint)
        for e in (-1, 1):
            self.card(cell, (e * w / 4, h / 2 + 0.03, d / 2), (0, 0, 1), w / 2 - 0.03, h - 0.12, tint=tint)
        self.block((0, h / 2, 0), (w, h, d), "wood wardrobe")

    def shelf(self, w=1.6, h=2.1, d=0.32, rows=5, cell="books", tint=(1, 1, 1), solid=True):
        """A tall shelf; its front is a picture between real boards."""
        self.bx("wood", w, h, d - 0.06, 0, 0, -0.03, np.asarray(tint) * 0.6); n = max(1, int(round(w / 1.0)))
        for i in range(n):
            self.card(cell, (-w / 2 + (i + 0.5) * w / n, h / 2, d / 2 - 0.06), (0, 0, 1), w / n, h - 0.06, tint=tint)
        for e in (-1, 1):
            self.bx("wood", 0.06, h, d, e * w / 2, 0, 0, tint)
        self.bx("wood", w + 0.12, 0.09, d + 0.05, 0, h - 0.02, 0, tint); self.bx("wood", w + 0.06, 0.12, d + 0.02, 0, 0, 0, tint)
        if solid:
            self.block((0, h / 2, 0), (w, h, d), "wood shelf")

    def folding_screen(self, w=2.0, h=2.0, tint=(0.4, 0.3, 0.5), leaves=4, solid=True):
        """A paper screen, higher than a head: full cover that cuts a long view."""
        g = w / leaves
        for i in range(leaves):
            e = (-1) ** i
            with self.here(-w / 2 + g * (i + 0.5), 0.0, yaw=20 * e):
                self.bx("leather", g, h - 0.10, 0.03, 0, 0.06, 0, np.asarray(rgb(tint)) * (1.1 if i % 2 else 0.85)); self.bx("wood", g + 0.03, 0.07, 0.05, 0, h - 0.06, 0); self.bx("wood", 0.05, h, 0.05, g / 2, 0, 0)
        if solid:
            self.block((0, h / 2, 0), (w, h, 0.16), "wood screen")

    # ---- music
    def amp(self, w=1.15, h=1.15, d=0.42, cell="amp4", head=False, tint=(1, 1, 1), solid=True):
        self.bx("black", w, h, d, 0, 0, 0, np.asarray(tint) * 0.8); self.card(cell, (0, h / 2, d / 2), (0, 0, 1), w - 0.01, h - 0.01, tint=tint, off=0.006)
        if head:
            self.bx("black", w * 0.94, 0.30, d * 0.80, 0, h + 0.015, 0, np.asarray(tint) * 0.8); self.card("amphead", (0, h + 0.165, d * 0.40), (0, 0, 1), w * 0.92, 0.29, tint=tint, off=0.006); self.bx("black", 0.30, 0.03, 0.05, 0, h + 0.32, 0)
            if "ampglow" not in self.off:
                self.glow(octa((w * 0.36, h + 0.10, d * 0.40 + 0.015), 0.02), "#ff4a2a", 1.3)
        if solid:
            self.block((0, (h + (0.3 if head else 0)) / 2, 0), (w, h + (0.3 if head else 0), d), "wood cabinet")

    def drum(self, r, h, tint, x=0.0, y=0.0, z=0.0, rx=0.0, rz=0.0, cell=None, seg=12):
        m = mf.cylinder(r, h, seg, False); t = mf.disc(r * 0.98, seg).move(0, h + 0.004, 0); lo = mf.lathe([(r, 0.0), (r + 0.016, 0.025), (r, 0.05)], seg, cap_ends=False); hi = lo.copy().move(0, h - 0.045, 0); put = lambda q: q.rotate(x=rx, z=rz).move(x, y, z)                                     # noqa: E731
        self.T("leather", put(m), tint); self.T("steel", put(lo)); self.T("steel", put(hi)); self.P(put(t), (0.88, 0.85, 0.76))

    def cymbal(self, p, r=0.24, tilt=12, stand=True, tint=(1, 1, 1)):
        p = np.asarray(p, float); self.B("cloth", mf.lathe([(r, 0.0), (r * 0.25, 0.022), (0.01, 0.05)], 14).rotate(x=tilt, z=tilt * 0.4).move(*p), np.asarray((0.86, 0.62, 0.24)) * tint)
        if stand:
            self.T("steel", rod((p[0], 0, p[2]), p, 0.014)); [self.T("steel", rod((p[0], 0.32, p[2]), (p[0] + 0.24 * math.cos(a), 0, p[2] + 0.24 * math.sin(a)), 0.012)) for a in (0.4, 2.5, 4.6)]

    def drum_kit(self, tint=(0.70, 0.12, 0.10), cell="kick", stool=True, solid=True):
        """Faces +z."""
        self.T("leather", mf.cylinder(0.30, 0.42, 14, False).rotate(x=90).move(0, 0.32, -0.22), tint); self.round_card(cell, (0, 0.32, 0.215), (0, 0, 1), 0.30); self.T("steel", mf.torus(0.30, 0.02, 14, 3).rotate(x=90).move(0, 0.32, 0.20)); self.T("steel", mf.torus(0.30, 0.02, 14, 3).rotate(x=90).move(0, 0.32, -0.20))
        for x in (-0.18, 0.18):
            self.drum(0.15, 0.20, tint, x, 0.68, -0.08, rx=-16)
        self.drum(0.21, 0.40, tint, -0.52, 0.16, -0.42); self.drum(0.17, 0.14, (0.75, 0.75, 0.78), 0.40, 0.50, -0.46); self.T("steel", rod((0.40, 0, -0.46), (0.40, 0.5, -0.46), 0.03))
        self.cymbal((-0.56, 1.18, 0.0)); self.cymbal((0.52, 1.24, 0.02), 0.27, 16); self.cymbal((0.68, 0.84, -0.42), 0.17, 0)
        if stool:
            self.T("steel", rod((0, 0, -0.85), (0, 0.46, -0.85), 0.03)); self.T("leather", mf.cylinder(0.18, 0.08, 9).move(0, 0.44, -0.85), (0.2, 0.2, 0.22))
        if solid:
            self.block((0, 0.45, -0.25), (1.25, 0.9, 0.85), "wood drums")

    _BODY = [(0.0, -0.21), (0.13, -0.20), (0.175, -0.10), (0.150, 0.0), (0.105, 0.055), (0.125, 0.13), (0.115, 0.21), (0.06, 0.205), (0.035, 0.15), (-0.035, 0.15), (-0.06, 0.205), (-0.115, 0.21), (-0.125, 0.13), (-0.105, 0.055), (-0.150, 0.0), (-0.175, -0.10), (-0.13, -0.20)]
    _BOLT = [(0.02, -0.24), (0.20, -0.06), (0.09, -0.03), (0.23, 0.22), (0.035, 0.13), (-0.035, 0.13), (-0.13, 0.20), (-0.20, 0.06), (-0.08, 0.02), (-0.18, -0.16)]

    def guitar(self, tint=(0.80, 0.16, 0.12), body="round", neck=0.62, k=1.0, bass=False):
        """Lies along +y with its face to +z, lower end at the origin; turn it with k.here(pitch=, roll=)."""
        pts = np.array(self._BODY if body == "round" else self._BOLT) * k; m = mf.prism([(float(a), float(b)) for a, b in pts], 0.055 * k).rotate(x=-90); lo, hi = m.bounds(); m = m.move(0, 0.24 * k - 0, -(lo[2] + hi[2]) / 2); self.T("leather", m, tint)
        L = neck * k * (1.25 if bass else 1.0); y0 = 0.34 * k; self.bx("wood", 0.052 * k, L, 0.03 * k, 0, y0, 0.022 * k, (0.9, 0.8, 0.7)); self.bx("black", 0.11 * k, 0.17 * k, 0.025 * k, 0.012 * k, y0 + L, 0.018 * k)
        self.quad("trim", (0, (0.10 * k + y0 + L) / 2, 0.045 * k), (0, 0, 1), 0.026 * k, y0 + L - 0.10 * k, uv=self.strip_uv("steel", 0.02)); self.bx("black", 0.085 * k, 0.035 * k, 0.012, 0, 0.17 * k, 0.027 * k); self.bx("black", 0.085 * k, 0.035 * k, 0.012, 0, 0.26 * k, 0.027 * k); self.bx("steel", 0.10 * k, 0.03 * k, 0.02, 0, 0.09 * k, 0.027 * k)

    def mic(self, h=1.5, boom=True):
        self.T("black", mf.cylinder(0.14, 0.03, 8)); self.T("steel", rod((0, 0, 0), (0, h * 0.86, 0), 0.014)); q = (0, h, 0.20) if boom else (0, h, 0.03); self.T("steel", rod((0, h * 0.86, 0), q, 0.012)); self.T("steel", octa(q, 0.042, 0.055)); self.T("black", rod(q, (q[0], q[1] - 0.10, q[2] - 0.08), 0.02))

    # ---- boxes, bottles, screens
    def keg(self, x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0, tint=(1, 1, 1), seg=8):
        m = mf.lathe([(0.175, 0.0), (0.225, 0.09), (0.207, 0.22), (0.207, 0.38), (0.225, 0.51), (0.175, 0.60)], seg, cap_ends=False); t = mf.disc(0.17, seg).move(0, 0.575, 0); u = mf.disc(0.17, seg).flip().move(0, 0.03, 0); mv = lambda q: q.move(0, -0.3, 0).rotate(x=rx, y=ry).move(x, y + 0.3, z)                                   # noqa: E731
        self.T("steel", mv(m), tint); self.T("black", mv(t), (1.6, 1.6, 1.7)); self.T("black", mv(u), (1.6, 1.6, 1.7))

    def bottle(self, x, y, z, color=(0.12, 0.42, 0.18), h=0.30, lie=None):
        m = mf.lathe([(0.037, 0.0), (0.037, 0.58 * h), (0.013, 0.78 * h), (0.013, h)], 5, cap_ends=False)
        if lie is not None:
            m = m.rotate(x=90, y=lie).move(0, 0.037, 0)
        self.P(m.move(x, y, z), color); self.quad("plain", (x, y + 0.34 * h, z + 0.038), (0, 0, 1), 0.05, 0.08, tint=(0.88, 0.82, 0.66)) if lie is None else None

    def tv(self, w=0.62, show="static", power=0.0, color="#cfe0ff", tint=(1, 1, 1), depth=None, antenna=True, solid=False):
        h = w * 0.80; d = depth or w * 0.72; self.bx("wood", w, h, d, 0, 0.03, 0, np.asarray(tint) * 0.8); self.card("tv", (0, 0.03 + h / 2, d / 2), (0, 0, 1), w, h, tint=tint, off=0.006)
        if show:
            self.card(show, (-0.105 * w, 0.03 + h / 2, d / 2), (0, 0, 1), w * 0.60, h * 0.74, mat="screen", off=0.012)
        if antenna:
            self.T("steel", rod((0, h + 0.02, 0), (-0.20 * w / 0.6, h + 0.36, -0.04), 0.008)); self.T("steel", rod((0, h + 0.02, 0), (0.24 * w / 0.6, h + 0.30, 0.02), 0.008))
        if power:
            self.lamp((-0.1 * w, h / 2 + 0.05, d / 2 + 0.35), color, power, 5.5)
        if solid:
            self.block((0, h / 2, 0), (w, h, d), "glass tv")

    def picture_frame(self, p, n, w, h, cell, spin=0.0, band="brass", tint=(1, 1, 1)):
        p, n = np.asarray(p, float), unit(np.asarray(n, float)); self.card(cell, p, n, w, h, off=0.03, spin=spin, tint=tint); R = np.eye(4); R[:3, :3] = look_rotation(tuple(n), (0, 1, 0)); R[:3, 3] = p; a = rot_z(spin)
        c4 = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1.0)]); ring = [np.concatenate([c4 * [w / 2 + e, h / 2 + e], np.full((4, 1), z)], 1) for e, z in ((-0.01, 0.045), (0.05, 0.085), (0.10, 0.0))]
        for (p_, q_) in ((ring[0], ring[1]), (ring[1], ring[2])):              # a bevelled ring, mitred at the corners
            m = mf.Mesh(np.concatenate([np.array([p_[i], p_[(i + 1) % 4], q_[(i + 1) % 4], q_[i]]) for i in range(4)]), np.array([t for i in range(4) for t in ((4 * i, 4 * i + 2, 4 * i + 1), (4 * i, 4 * i + 3, 4 * i + 2))]), None, np.zeros((16, 2)))
            if m.N[0][2] < 0:
                m.flip()
            self.T(band, m.transform(R @ a), tint)

    def night_window(self, p, n, w=1.6, h=2.1, cell="rain", curtain=(0.45, 0.12, 0.14), glow=1.5, style="wood", tint=(1, 1, 1), color="#7fa8ff"):
        """A window that is not there: the rainy city on a card, with real bars, sill and drapes; it lights the floor in front."""
        p, n = np.asarray(p, float), unit(np.asarray(n, float)); s_ = np.cross([0, 1.0, 0], n); self.card(cell, p, n, w, h, mat="screen", off=0.02); R = np.eye(4); R[:3, :3] = look_rotation(tuple(n), (0, 1, 0)); R[:3, 3] = p
        for m in (mf.box(w + 0.26, 0.13, 0.10).move(0, h / 2, 0.05), mf.box(w + 0.36, 0.08, 0.22).move(0, -h / 2 - 0.08, 0.10), mf.box(0.13, h, 0.10).move(-w / 2 - 0.06, -h / 2, 0.05), mf.box(0.13, h, 0.10).move(w / 2 + 0.06, -h / 2, 0.05), mf.box(0.05, h, 0.06).move(0, -h / 2, 0.04), mf.box(w, 0.05, 0.06).move(0, h * 0.12, 0.04)):
            self.T(style, m.transform(R), tint)
        if curtain is not None:
            self.T("brass", rod(p + s_ * (w / 2 + 0.45) + n * 0.17 + [0, h / 2 + 0.22, 0], p - s_ * (w / 2 + 0.45) + n * 0.17 + [0, h / 2 + 0.22, 0], 0.022))
            for e in (-1, 1):
                self.drape(p + s_ * e * (w / 2 + 0.16) + n * 0.17 + [0, h / 2 + 0.20, 0], s_ * e, n, 0.62, h + 0.55, curtain)
        if glow:
            self.lamp(p + n * 0.5, color, glow, 6.5, p + n * 3.0 - [0, 2.2, 0], 78)

    def drape(self, top, along, n, w, h, color, folds=5, gather=0.0, ragged_=0.06):
        """Cloth hanging from `top` (middle of its upper edge)."""
        top, al, n = np.asarray(top, float), unit(np.asarray(along, float)), unit(np.asarray(n, float)); k = folds * 2 + 1; g = np.random.default_rng(int(abs(top @ [31, 7, 53]) * 10) % 100000); P_, C_, I_ = [], [], []; c = rgb(color)
        for j, t in enumerate((0.0, 0.5, 1.0)):
            for i in range(k):
                x = (i / (k - 1) - 0.5) * w * (1 - gather * math.sin(math.pi * t)); z = (0.055 if i % 2 else -0.045) * (0.5 + 0.7 * t); P_.append(top + al * x + n * z - np.array([0, h * t + (g.uniform(-1, 1) * ragged_ if j == 2 else 0), 0])); C_.append(c * (1.18 if i % 2 else 0.55) * (1.0 - 0.18 * t))
        for j in range(2):
            for i in range(k - 1):
                a = j * k + i; I_ += [(a, a + 1, a + k + 1), (a, a + k + 1, a + k)]
        m = mf.Mesh(np.array(P_), np.array(I_), np.tile(n, (len(P_), 1)), np.zeros((len(P_), 2))); m.C[:, :3] = np.array(C_); self.B("cloth", m)

    def rug(self, w, l, cell="rug", tint=(1, 1, 1), y=0.012, x=0.0, z=0.0, spin=0.0):
        self.quad("props", (x, y + (self.floor_y if self.M is None else 0.0), z), (0, 1, 0), w, l, (0, 0, 1), self.cells_[cell], tint, spin)

    def balloon(self, p, color, string=1.0, r=0.17):
        p = np.asarray(p, float); m = mf.sphere(r, 7, 4).scale(1, 1.2, 1); m.C[:, :3] = 1.0; k = np.clip((m.P[:, 1:2] / r + 0.4) * 0.35, 0, 0.6); m.C[:, :3] = rgb(color) * (0.75 + k) + 0.25 * k ** 2; self.B("plain", m.move(*p)); self.T("white", rod(p - [0, r * 1.2, 0], p - [0.05, r + string, 0.04], 0.005))

    def palm(self, h=1.5, dead=True, tint=(1, 1, 1), seed=1):
        g = np.random.default_rng(seed); self.T("brass", mf.lathe([(0.16, 0.0), (0.24, 0.30), (0.26, 0.40)], 9), tint); self.P(mf.disc(0.23, 8).move(0, 0.36, 0), (0.10, 0.07, 0.05)); self.T("wood", rod((0, 0.3, 0), (0.04, h, 0.02), 0.035), (0.8, 0.7, 0.6)); c = np.array((0.42, 0.33, 0.16) if dead else (0.16, 0.36, 0.14))
        for i in range(9):
            a = i * 0.70 + g.uniform(-0.2, 0.2); d = np.array([math.cos(a), 0, math.sin(a)]); s_ = np.array([-d[2], 0, d[0]]); q = np.array([0.04, h, 0.02]); L = g.uniform(0.5, 0.8); up = 0.35 if not dead else 0.12; pts = [q, q + d * L * 0.5 + [0, up * L, 0], q + d * L * 0.95 + [0, -0.42 * L if dead else -0.1 * L, 0]]
            P_ = np.array([pts[0], pts[1] + s_ * 0.075, pts[1] - s_ * 0.075, pts[2]]); m = mf.Mesh(P_, np.array([(0, 1, 2), (1, 3, 2)]), np.tile([0, 1.0, 0], (4, 1)), np.zeros((4, 2))); m.C[:, :3] = c * g.uniform(0.7, 1.4); self.B("cloth", m)

    # ---- bathrooms
    def bathtub(self, tint=(0.93, 0.92, 0.88), water=None, feet=True, l=1.0):
        """Free-standing tub, 1.7 m long along z."""
        m = mf.lathe([(0.20, 0.10), (0.32, 0.18), (0.385, 0.50), (0.42, 0.60), (0.40, 0.625), (0.355, 0.60), (0.31, 0.28), (0.20, 0.19), (0.001, 0.18)], 14).scale(1, 1, 2.05 * l); self.T("white", m, tint)
        if water is not None:
            self.P(mf.disc(0.335, 12).scale(1, 1, 2.05 * l).move(0, 0.47, 0), water)
        if feet:
            for x in (-0.24, 0.24):
                for z in (-0.52, 0.52):
                    self.T("brass", octa((x, 0.07, z), 0.075, 0.08))
        self.T("brass", rod((0, 0.60, -0.90), (0, 0.95, -0.86), 0.022)); self.T("brass", rod((0, 0.95, -0.86), (0, 0.90, -0.66), 0.022)); self.T("brass", octa((-0.09, 0.80, -0.87), 0.035)); self.T("brass", octa((0.09, 0.80, -0.87), 0.035))

    def toilet(self, tint=(0.92, 0.92, 0.88), lid=True, seat="wood"):
        """Back at -z."""
        self.T("white", mf.lathe([(0.13, 0.0), (0.10, 0.12), (0.20, 0.34), (0.215, 0.40)], 10).scale(0.9, 1, 1.2).move(0, 0, 0.06), tint); self.T(seat, mf.torus(0.17, 0.035, 12, 4).scale(0.9, 0.7, 1.2).move(0, 0.42, 0.07)); self.bx("white", 0.40, 0.36, 0.18, 0, 0.44, -0.27, tint); self.bx("white", 0.44, 0.04, 0.21, 0, 0.80, -0.27, tint)
        if lid:
            self.T(seat, mf.cylinder(0.19, 0.03, 10).rotate(x=98).scale(1, 1.1, 1).move(0, 0.62, -0.16))

    def sink(self, tint=(0.92, 0.92, 0.88), mirror=None):
        """Wall at -z."""
        self.T("white", mf.lathe([(0.05, 0.62), (0.22, 0.74), (0.27, 0.86), (0.23, 0.86), (0.05, 0.72)], 10).scale(1.1, 1, 0.9).move(0, 0, 0.06), tint); self.T("white", mf.cylinder(0.07, 0.70, 8, False).move(0, 0, 0.02), tint); self.T("steel", rod((0, 0.86, -0.17), (0, 1.02, -0.05), 0.016))
        if mirror is not None:
            self.quad("plain", (0, 1.62, -0.21), (0, 0, 1), 0.56, 0.74, tint=mirror); [self.bx("brass", 0.04, 0.80, 0.03, e * 0.29, 1.22, -0.21) for e in (-1, 1)]

    # ---- guests who never checked out
    def bones(self, pose="stand", hat=None, hands=((-0.30, 0.95, 0.20), (0.30, 0.95, 0.20)), look=(0.0, 0.0), eyes="#ffb347", tint=IVORY, y=0.0, feet=None, coat=None):
        """A friendly skeleton facing +z. pose: stand, sit (seat at 0.46 m), lie is a sit or stand inside a pitched k.here. hands: left, right."""
        c = rgb(tint); sit = pose == "sit"; hip = np.array([0, y + (0.54 if sit else 0.92), 0.0]); neck = hip + [0, 0.50, 0.02 if sit else 0.0]; B_ = lambda a, b, r=0.017: self.P(rod(a, b, r), c)                                                                                                     # noqa: E731
        self.P(mf.box(0.05, 0.50, 0.05).move(*hip), c * 0.85)                                                                                                    # spine
        for q in range(4 if coat is None else 0):                                                                                                                # ribs
            r = (0.13, 0.15, 0.15, 0.125)[q]; self.B("cloth", mf.lathe([(r * 0.97, 0.0), (r, 0.030)], 9, cap_ends=False).scale(1.0, 1.0, 0.72).rotate(x=10).move(*(hip + [0, 0.185 + q * 0.072, 0.045])), c * (0.86 + 0.05 * q))
        self.P(octa(hip + [-0.075, 0.02, 0], 0.095, 0.075), c * 0.92); self.P(octa(hip + [0.075, 0.02, 0], 0.095, 0.075), c * 0.92); B_(neck + [-0.18, -0.03, 0], neck + [0.18, -0.03, 0], 0.018)
        if coat is not None:
            self.B("cloth", mf.lathe([(0.17, 0.10), (0.185, 0.28), (0.20, 0.44), (0.09, 0.50)], 8, cap_ends=False).scale(1.0, 1, 0.76).move(*(hip + [0, 0, 0.03])), coat); [self.T("brass", octa(hip + [0, 0.18 + 0.08 * q, 0.175], 0.014)) for q in range(3)]
        for e, h in zip((-1, 1), hands):
            sh = neck + [e * 0.19, -0.04, 0]; h = np.asarray(h, float) + [0, y, 0]; d = h - sh; D = float(np.linalg.norm(d)); h = sh + d * min(1.0, 0.55 / max(D, 1e-6)); d = h - sh; D = float(np.linalg.norm(d)); side = unit(np.cross(np.cross(d, [e * 0.5, -0.8, -0.35]), d)); el = (sh + h) / 2 + side * math.sqrt(max(0.283 ** 2 - (D / 2) ** 2, 0.0004)); B_(sh, el); B_(el, h, 0.015); self.P(octa(sh, 0.032), c) if coat is None else None; self.P(octa(el, 0.027), c); f = unit(h - el); self.P(octa(h, 0.032), c)
            o_ = np.cross(f, side); m = mf.Mesh(np.array([v for q in (-1, 0, 1) for v in (h + o_ * (q * 0.016 - 0.007), h + o_ * (q * 0.016 + 0.007), h + f * 0.115 + o_ * q * 0.036 + side * 0.012 * abs(q))]), np.arange(9).reshape(3, 3), None, np.zeros((9, 2))); self.B("cloth", m, c)     # three finger bones
        for i, e in enumerate((-1, 1)):
            th = hip + [e * 0.095, 0, 0]; kn, ft = ((hip + [e * 0.13, 0.0, 0.42], np.array([e * 0.13, y + 0.06, 0.44])) if sit else (np.array([e * 0.11, y + 0.49, 0.05]), np.array([e * 0.11, y + 0.05, 0.0])))
            if feet is not None:
                ft = np.asarray(feet[i], float) + [0, y, 0]; m = (th + ft) / 2; kn = m + unit(np.array([0, 0.35, 1.0])) * math.sqrt(max(0.435 ** 2 - (np.linalg.norm(ft - th) / 2) ** 2, 0.0004))
            B_(th, kn, 0.021); B_(kn, ft, 0.018); self.P(octa(kn, 0.038), c); self.P(mf.box(0.075, 0.05, 0.21).move(ft[0], ft[1] - 0.05, ft[2] + 0.06), c * 0.9)
        with self.here(*(neck + [0, 0, 0.02])[[0, 2]], yaw=look[0], pitch=look[1], y=float(neck[1])):                                                               # head
            self.P(mf.sphere(0.5, 8, 5).scale(0.185, 0.215, 0.215).move(0, 0.165, 0.01), c * 1.05); self.P(mf.box(0.105, 0.06, 0.10).move(0, 0.022, 0.055), c * 0.96); self.quad("plain", (0, 0.078, 0.112), (0, -0.15, 1), 0.09, 0.022, tint=(0.10, 0.07, 0.06))
            for e in (-1, 1):
                self.P(octa((e * 0.040, 0.158, 0.098), 0.030, 0.032), (0.05, 0.035, 0.03))
                if eyes:
                    self.glow(octa((e * 0.040, 0.158, 0.125), 0.009), eyes, 1.3)
            self.P(octa((0, 0.112, 0.112), 0.013, 0.018), (0.05, 0.035, 0.03))
            if hat == "bell":
                self.P(mf.cylinder(0.095, 0.075, 10).rotate(z=-8).move(0.02, 0.255, 0), (0.62, 0.08, 0.10)); self.T("brass", mf.torus(0.096, 0.010, 10, 3).rotate(z=-8).move(0.02, 0.265, 0))
            elif hat == "top":
                self.P(mf.cylinder(0.17, 0.012, 12).rotate(x=-6).move(0, 0.25, 0), (0.06, 0.06, 0.08)); self.P(mf.cylinder(0.10, 0.19, 10, True, 0.112).rotate(x=-6).move(0, 0.255, 0), (0.07, 0.07, 0.09)); self.P(mf.cylinder(0.106, 0.035, 10, False).rotate(x=-6).move(0, 0.262, 0), (0.70, 0.12, 0.16))
            elif hat == "chef":
                self.P(mf.cylinder(0.098, 0.10, 9, False).move(0, 0.235, 0), (0.92, 0.92, 0.90)); self.P(mf.sphere(0.5, 9, 5).scale(0.29, 0.17, 0.29).move(0, 0.38, 0), (0.95, 0.95, 0.93))
            elif hat == "crown":
                self.B("cloth", mf.lathe([(0.10, 0.0), (0.115, 0.10)], 10).move(0, 0.235, 0), (0.95, 0.68, 0.20)); [self.P(octa((0.112 * math.cos(a), 0.355, 0.112 * math.sin(a)), 0.020, 0.036), (0.95, 0.68, 0.20)) for a in np.arange(5) * 1.2566]
            elif hat == "party":
                self.P(mf.cone(0.08, 0.20, 8).rotate(z=9).move(-0.01, 0.255, 0), (0.95, 0.24, 0.56)); self.P(octa((-0.04, 0.46, 0), 0.03), (1.0, 0.85, 0.2))
            elif hat == "hair":                                                                                                                                  # a rock star keeps the hair
                g = np.random.default_rng(3)
                for q in range(15):
                    a = 0.35 + q * 0.40; d = np.array([math.sin(a + 0.9), 0, -abs(math.cos(a * 0.5 + 0.2))]); d = unit(d + [0, g.uniform(-0.1, 0.9), 0]); s_ = unit(np.cross(d, [0.1, 1.0, 0.3])); o = np.array([0, 0.20, 0.0]) + d * 0.06; P_ = np.array([o - s_ * 0.05, o + s_ * 0.05, o + d * g.uniform(0.20, 0.32) - [0, 0.05, 0]]); m = mf.Mesh(P_, np.array([(0, 1, 2)]), None, np.zeros((3, 2))); m.C[:, :3] = rgb((0.95, 0.55, 0.12)) * g.uniform(0.5, 1.2); self.B("cloth", m)
            elif hat == "shades":
                [self.P(mf.box(0.070, 0.045, 0.012).move(e * 0.042, 0.135, 0.118), (0.02, 0.02, 0.03)) for e in (-1, 1)]; self.P(mf.box(0.17, 0.010, 0.010).move(0, 0.172, 0.118), (0.02, 0.02, 0.03))


class Kit(Furniture):
    def __init__(self, slug, title, script, creator="SPEED", evidence=None, cell=2.5, pitch=5.0, slab=0.5, grid=(0, 0, 8, 8), env="moonlit"):
        """grid = (x of the first column, z of the first row, columns, rows)."""
        self.slug, self.map_id, self.title, self.script, self.creator = slug, "forge:" + slug, title, os.path.abspath(script), creator
        self.cell, self.pitch, self.slab, self.clear = cell, pitch, slab, pitch - slab
        self.gx, self.gz, self.nx, self.nz = grid
        self.stage = os.path.join(HERE, "build", slug); self.out = os.path.join(self.stage, "forge-" + slug)
        self.evidence = evidence or os.path.join(CAMPAIGN, "v030", "maps", slug); self.previews = os.path.join(self.evidence, "previews")
        self.gray, self.fast = "--gray" in sys.argv, "--fast" in sys.argv
        s = self.s = mf.Scene(slug, title=title, creator=creator, env=env); s.openness = False      # vertex alpha is real alpha here
        self.mat, self.strip, self.unlit, self.two_sided = {}, set(), {"glow", "beam"}, set()
        self.levels, self.maps, self.spaces, self.voids, self.joined, self.openings, self.holes, self.links, self.walls = [], [], {}, set(), set(), [], [], [], []
        self.heavy_lines, self.partition, self.heavy = set(), 0.25, 0.5
        self.bins, self.lamps, self.beams, self.keep, self.pads, self.tables, self.lookups = {}, [], [], [], [], [], {}
        self.group, self.detail_range, self.M, self.floor_y = 0, 9.0, None, 0.0
        self.screens, self.off, self.rough, self._n = {}, set(), {}, 0
        self.plain_v = False            # True: textures keep the height they have in the pictures. The game shader adds 1 - uvScale to v, which lifts a 5 m wall pattern by 1 m
        self.bands, self.cells_, self.decals = {}, {}, {}
        self.amb = dict(sky=(0.50, 0.52, 0.60), equator=(0.46, 0.46, 0.52), ground=(0.34, 0.31, 0.34))
        self.sun_dir, self.sun_i, self.sun_c, self.sun_e = unit((0.3, 0.8, -0.5)), 0.0, np.ones(3), np.zeros(3)
        self.floor_light = np.array([0.13, 0.13, 0.16]); self.gain = (1.35, 1.8); self.chroma, self.contrast, self.shoulder = 0.78, 0.35, (0.70, 0.45); self.sky_radiance = lambda d: np.zeros((len(d), 3))
        self.shell, self.home, self.sky_file, self.tri_budget = set(), {}, "sky_%s.jpg" % slug.replace("-", "_"), 142000
        self.trim_maps, self.cover, self.sight = set(), None, None; self.wash = None
        self.R = np.random.default_rng(20261222)

    # ------------------------------------------------------------------------------------------- the plan
    def material(self, key, gen=None, tile=1.0, size=512, params=None, maps=False, **kw):
        """A map material. Textures are plain color unless maps=True, because lamps are baked and a normal map would only cost memory."""
        p = dict(params or {})
        if gen in CUSTOM:
            code = [CUSTOM[gen], *CUSTOM_USES.get(gen, ())] + ([PICTURES[q] for q in sorted({n.partition(":")[0] for n in p["layout"]})] + [moon_eye, _portrait, _panel, _tube, _blob] if "layout" in p else []); p["code"] = hashlib.sha1("".join(inspect.getsource(f) for f in code).encode()).hexdigest()[:10]
        kw.setdefault("normal", 0.8 if maps else 0.0); m = mf.Material(kw.pop("name", key), gen=gen, params=p, tile=tile, size=size, **kw); self.mat[key] = m
        if gen and not maps:
            self.trim_maps.add(m.name)
        if kw.get("cull") == "off":
            self.two_sided.add(key)
        return m

    def level(self, y, rows, legend):
        """One floor: `rows` from north to south, one letter per cell, '#' solid, '.' open air. legend: letter -> space key."""
        L = len(self.levels); rows = [r.replace(" ", "") for r in rows]
        assert len(rows) == self.nz and all(len(r) == self.nx for r in rows), "floor %d: want %d rows of %d letters, got %s" % (L, self.nz, self.nx, [len(r) for r in rows])
        grid = [[None] * self.nz for _ in range(self.nx)]
        for q, row in enumerate(rows):
            for i, ch in enumerate(row):
                j = self.nz - 1 - q; k = None if ch in "#." else legend[ch]; grid[i][j] = k
                if k is not None:
                    sp = self.spaces[k]; sp.cells.setdefault(L, []).append((i, j)); sp.level = L if sp.level is None else sp.level
        self.levels.append(float(y)); self.maps.append(grid); self.lookups[L] = rows; return L

    def space(self, key, title, **kw):
        self.spaces[key] = Space(key, title, **kw); return self.spaces[key]

    def void(self, level, *keys):
        self.voids |= {(level, k) for k in keys}

    def join(self, level, a, b):
        self.joined |= {(level, a, b), (level, b, a)}

    def at(self, L, i, j):
        return self.maps[L][i][j] if 0 <= L < len(self.maps) and 0 <= i < self.nx and 0 <= j < self.nz else None

    def cell_of(self, x, z):
        return int(math.floor((x - self.gx) / self.cell + 1e-9)), int(math.floor((z - self.gz) / self.cell + 1e-9))

    def who(self, L, x, z):
        return self.at(L, *self.cell_of(x, z))

    def floor_here(self, L, i, j):
        k = self.at(L, i, j); return k is not None and (L, k) not in self.voids

    def lid_here(self, L, i, j):
        """Is there a ceiling over this cell?"""
        k = self.at(L, i, j)
        if k is None:
            return False
        if L + 1 < len(self.maps):
            up = self.at(L + 1, i, j)
            return self.floor_here(L + 1, i, j) if up is not None else self.spaces[k].kind in INDOOR and k not in getattr(self, "open_top", ())
        return self.spaces[k].kind in INDOOR and k not in getattr(self, "open_top", ())

    def rect(self, key, level=None):
        """(x0, x1, z0, z1, y) of a space's cells on a floor."""
        sp = self.spaces[key]; a, b = sp.box(level); L = sp.level if level is None else level
        return self.gx + a[0] * self.cell, self.gx + b[0] * self.cell, self.gz + a[1] * self.cell, self.gz + b[1] * self.cell, self.levels[L]

    def open(self, level, x, z, kind="door", w=2.0, h=2.8, sill=0.0, seed=0, walk=None, see=True, dress=True, name="", **kw):
        """An opening in the wall at (x, z). kind: door, arch, breach (kicked in, ragged), window, grille. Its center belongs on a cell's center line."""
        c = self.cell; ax = "x" if abs((x - self.gx) / c - round((x - self.gx) / c)) < 1e-6 else "z"
        if walk is None:
            walk = kind in ("door", "arch", "breach")
        o = dict(level=level, x=float(x), z=float(z), axis=ax, kind=kind, w=float(w), h=float(h), sill=float(sill), seed=seed or len(self.openings) + 11, walk=walk, see=see, dress=dress, name=name, a=None, b=None, **kw)
        self.openings.append(o); return o

    def hole(self, level, x, z, rx, rz=None, kind="ragged", seed=0, field=None, walk=True, dress=True, rough=0.16, name=""):
        """A hole in the floor of `level` (and in the ceiling below it). rect: half sizes. field: your own function (> 0 keeps)."""
        h = dict(level=level, x=float(x), z=float(z), rx=float(rx), rz=float(rx if rz is None else rz), kind=kind, seed=seed or len(self.holes) + 5, field=field, walk=walk, dress=dress, rough=rough, name=name)
        if kind == "ragged" and field is None:
            h["field"] = ragged(h["x"], h["z"], h["rx"], h["rz"], h["seed"], rough, 2.2)
        self.holes.append(h); return h

    def link(self, a, b, kind, la, pa, lb, pb):
        """A way between floors that is no hole: a stair or a pad. la, lb are floors; pa, pb are (x, z) at both ends."""
        self.links.append(dict(a=a, b=b, kind=kind, la=la, pa=pa, lb=lb, pb=pb))

    # ------------------------------------------------------------------------------------------- the shell
    def _edge(self, L, ax, i, j):
        """What stands on one grid edge: None or (key a, key b, thickness, v0, v1, cap below, cap above). ax 'x': the line x = i between columns i-1 and i."""
        ca, cb = ((i - 1, j), (i, j)) if ax == "x" else ((i, j - 1), (i, j)); a, b = self.at(L, *ca), self.at(L, *cb)
        if a == b or (L, a, b) in self.joined:
            return None
        inner = lambda k: k is not None and self.spaces[k].kind in INDOOR                                         # noqa: E731
        if not inner(a) and not inner(b):
            return None
        line = (ax, round((self.gx if ax == "x" else self.gz) + (i if ax == "x" else j) * self.cell, 3))
        t = self.heavy if a is None or b is None or line in self.heavy_lines or not (inner(a) and inner(b)) else self.partition
        low = [c for c, k in ((ca, a), (cb, b)) if k is not None and not self.floor_here(L, *c)]; high = [c for c, k in ((ca, a), (cb, b)) if k is not None and not self.lid_here(L, *c)]
        below = L > 0 and bool(low) and self._wall_key(L - 1, ax, i, j); above = L + 1 < len(self.maps) and bool(high) and self._wall_key(L + 1, ax, i, j)
        v0 = -self.slab if low and not below else 0.0; v1 = self.pitch if high else self.clear
        return a, b, t, v0, v1, bool(low and not below), bool(high and not above and L + 1 < len(self.maps))

    def _wall_key(self, L, ax, i, j):
        ca, cb = ((i - 1, j), (i, j)) if ax == "x" else ((i, j - 1), (i, j)); a, b = self.at(L, *ca), self.at(L, *cb)
        return a != b and (L, a, b) not in self.joined and any(k is not None and self.spaces[k].kind in INDOOR for k in (a, b))

    def plan_walls(self):
        """Walls as straight runs with the same two neighbors; openings are assigned to them."""
        self.walls = []; self.wall_at = {}
        for L in range(len(self.levels)):
            for ax, n, m in (("x", self.nx, self.nz), ("z", self.nz, self.nx)):
                for i in range(n + 1):
                    run = None
                    for j in range(m + 1):
                        e = self._edge(L, ax, *((i, j) if ax == "x" else (j, i))) if j < m else None
                        if e is not None:
                            self.wall_at[(L, ax, i, j)] = e
                        if run is not None and (e is None or e != run["e"]):
                            run["j1"] = j; self.walls.append(run); run = None
                        if e is not None and run is None:
                            run = dict(level=L, ax=ax, i=i, j0=j, e=e, holes=[])
        for w in self.walls:
            g0, h0 = (self.gx, self.gz) if w["ax"] == "x" else (self.gz, self.gx); w["pos"] = g0 + w["i"] * self.cell; w["u0"], w["u1"] = h0 + w["j0"] * self.cell, h0 + w["j1"] * self.cell
        for o in self.openings:
            hit = None
            for ax in (o["axis"], "z" if o["axis"] == "x" else "x"):         # on a grid corner the wall decides which way the opening faces
                p, u = (o["x"], o["z"]) if ax == "x" else (o["z"], o["x"])
                for w in self.walls:
                    if hit is None and w["level"] == o["level"] and w["ax"] == ax and abs(w["pos"] - p) < 1e-3 and w["u0"] + 0.1 < u < w["u1"] - 0.1:
                        hit = w; o["axis"] = ax; break
                if hit is not None:
                    break
            if hit is None:
                raise SystemExit("opening on floor %d at (%.2f, %.2f) %s: no wall there; spaces %s" % (o["level"], o["x"], o["z"], o["name"], (self.who(o["level"], o["x"] - 0.1, o["z"] - 0.1), self.who(o["level"], o["x"] + 0.1, o["z"] + 0.1))))
            if u - o["w"] / 2 < hit["u0"] + 0.15 or u + o["w"] / 2 > hit["u1"] - 0.15:
                raise SystemExit("opening on floor %d at (%.2f, %.2f): does not fit its wall %.2f..%.2f" % (o["level"], o["x"], o["z"], hit["u0"], hit["u1"]))
            hit["holes"].append(o); o["a"], o["b"], o["t"], o["wall"] = hit["e"][0], hit["e"][1], hit["e"][2], hit

    def opening_field(self, o):
        """> 0 keeps the wall."""
        uc = o["z"] if o["axis"] == "x" else o["x"]; hw, h, sill = o["w"] / 2, o["h"], o["sill"]
        if o["kind"] == "arch":
            rise = min(hw, o.get("rise", hw), h * 0.7); spring = sill + h - rise

            def f(u, v):
                du = np.abs(np.asarray(u) - uc); dv = np.maximum(np.asarray(v) - spring, 0); r = np.hypot(du / hw, dv / rise); return np.maximum((r - 1) * min(hw, rise), sill - np.asarray(v))
        else:
            mid = sill + h * 0.42; seed = o["seed"]

            def f(u, v):
                u, v = np.asarray(u, float), np.asarray(v, float); dv = np.where(v > mid, (v - mid) / (h + sill - mid), np.where(sill > 0, (v - mid) / max(mid - sill, 0.1), 0.0)); r = np.hypot((u - uc) / hw, dv)
                n = nz.fbm2(u / 1.1 + seed * 3.1, v / 1.1 - seed * 1.7, 3, seed=seed); st = 0.09 * np.sign(np.sin(v * 21 + seed)) * (np.abs(u - uc) > hw * 0.6)    # brick steps
                return (r - 1 - 0.30 * n + st) * min(hw, h / 2)
        return f

    def nudge(self, P, L, key):
        """Where to measure the light for points on a room's walls, floor and ceiling: moved out of the masonry into the room."""
        P = np.array(P, float); c = self.cell; y0 = self.levels[L]; out = P.copy()
        out[:, 1] = np.clip(P[:, 1], y0 + 0.05, y0 + self.clear - 0.05) if (L, key) not in self.voids else P[:, 1]
        for n, p in enumerate(P):
            fx, fz = (p[0] - self.gx) / c, (p[2] - self.gz) / c; best = None
            for i in {int(math.floor(fx - 0.21)), int(math.floor(fx + 0.21))}:
                for j in {int(math.floor(fz - 0.21)), int(math.floor(fz + 0.21))}:
                    if self.at(L, i, j) == key:
                        d = (i + 0.5 - fx) ** 2 + (j + 0.5 - fz) ** 2
                        if best is None or d < best[0]:
                            best = (d, i, j)
            if best is None:
                continue
            _, i, j = best; x0, z0 = self.gx + i * c, self.gz + j * c
            for ax, ii, jj, side in (("x", i, j, 0), ("x", i + 1, j, 1), ("z", j, i, 0), ("z", j + 1, i, 1)):
                e = self.wall_at.get((L, ax, ii, jj))
                if e is not None:
                    m = e[2] / 2 + 0.05; k = 0 if ax == "x" else 2; lo = (x0 if k == 0 else z0) + side * c
                    out[n, k] = max(out[n, k], lo + m) if side == 0 else min(out[n, k], lo - m)
        return out

    def _hole_field(self, L, box):
        """(must lines x, dense x, must z, dense z, field, rect list) of the holes in floor L that touch a box (x0, x1, z0, z1)."""
        mx, dx, mz, dz, fs, rs = [], [], [], [], [], []
        for h in self.holes:
            if h["level"] != L or h["x"] + h["rx"] * 1.4 < box[0] or h["x"] - h["rx"] * 1.4 > box[1] or h["z"] + h["rz"] * 1.4 < box[2] or h["z"] - h["rz"] * 1.4 > box[3]:
                continue
            if h["kind"] == "rect":
                r = (h["x"] - h["rx"], h["x"] + h["rx"], h["z"] - h["rz"], h["z"] + h["rz"]); rs.append(r); mx += r[:2]; mz += r[2:]
            else:
                st = 0.3125 if max(h["rx"], h["rz"]) < 1.8 else 0.4167
                dx.append((h["x"] - h["rx"] * 1.25, h["x"] + h["rx"] * 1.25, st)); dz.append((h["z"] - h["rz"] * 1.25, h["z"] + h["rz"] * 1.25, st)); fs.append(h["field"])
        f = None if not fs else (lambda u, v: np.min([np.asarray(g(u, v), float) for g in fs], axis=0))
        return mx, dx, mz, dz, f, rs

    def build_shell(self):
        self.plan_walls(); n0 = len(self.s.items); c = self.cell; coarse = c / 2
        for w in self.walls:
            self._wall(w, coarse)
        for key, sp in self.spaces.items():
            for L, cells in sp.cells.items():
                y = self.levels[L]; have = set(cells); a, b = sp.box(L); x0, x1, z0, z1 = self.gx + a[0] * c, self.gx + b[0] * c, self.gz + a[1] * c, self.gz + b[1] * c

                def inside(u, v, test):
                    I, J = np.floor((u - self.gx) / c + 1e-9).astype(int), np.floor((v - self.gz) / c + 1e-9).astype(int)
                    return np.array([[(i, j) in have and test(L, i, j) for i, j in zip(p, q)] for p, q in zip(I, J)], bool)
                if (L, key) not in self.voids:
                    mx, dx, mz, dz, f, rs = self._hole_field(L, (x0, x1, z0, z1)); cut = rect_mask(*rs)
                    fr, bk, rim = sheet(lines(x0, x1, coarse, mx, dx), lines(z0, z1, coarse, mz, dz), plane_map((0, y, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), f, lambda u, v: inside(u, v, self.floor_here) & cut(u, v), self.slab, step=coarse + 0.05)
                    self._shell(fr, sp.floor, L, key)
                    if rim.nt:                                               # only the edges of real holes: the outer edges are walls or fascias
                        q = rim.P[rim.I].mean(1); near = np.zeros(len(q), bool)
                        for h in self.holes:
                            if h["level"] == L:
                                near |= (np.abs(q[:, 0] - h["x"]) < h["rx"] * 1.4 + 0.02) & (np.abs(q[:, 2] - h["z"]) < h["rz"] * 1.4 + 0.02) if h["kind"] != "rect" else (np.abs(q[:, 0] - h["x"]) < h["rx"] + 0.02) & (np.abs(q[:, 2] - h["z"]) < h["rz"] + 0.02)
                        on = np.abs((q[:, [0, 2]] - [self.gx, self.gz]) / c - np.round((q[:, [0, 2]] - [self.gx, self.gz]) / c)) * c < 1e-3; v = rim.P[rim.I]; flat = np.abs(v.max(1) - v.min(1))[:, [0, 2]] < 1e-3
                        edge = (on & flat).any(1) & ~np.array([any(h["kind"] == "rect" and h["level"] == L and (abs(abs(p[0] - h["x"]) - h["rx"]) < 2e-3 or abs(abs(p[2] - h["z"]) - h["rz"]) < 2e-3) for h in self.holes) for p in q], bool)
                        self._shell(rim.select(near & ~edge), self.skin["rim"], None, None)
                    self._fascia(L, key, cells, y, f)
                if any(self.lid_here(L, *q) for q in cells):
                    yc = y + self.clear - sp.low; mx, dx, mz, dz, f, rs = self._hole_field(L + 1, (x0, x1, z0, z1)); cut2 = rect_mask(*rs)
                    fr, _, _ = sheet(lines(x0, x1, coarse, mx, dx), lines(z0, z1, coarse, mz, dz), plane_map((0, yc, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), f, lambda u, v: inside(u, v, self.lid_here) & cut2(u, v), 0.0, step=2 * coarse + 0.05)
                    self._shell(fr, sp.ceil, L, key)
        self._solids()
        for it in self.s.items[n0:]:
            self.shell.add(id(it))

    def _shell(self, mesh, look, L, key):
        if mesh is None or mesh.nt == 0 or look is None:
            return
        mat, tint = look[0], look[1]
        if tint is not None:
            colored(mesh, tint)
        if self.wash is not None:
            self.wash(mesh, mat)
        solid = (mesh.tags or {}).get("solid"); mesh.tags = None
        it = self.s.add(mesh, self.mat[mat], collide="mesh", shadows=False, collider=solid); it.float_ok = 1
        if key is not None:
            self.home[id(it)] = (L, key)
        return it

    def _fascia(self, L, key, cells, y, field):
        """The edge of a floor where it meets the open air of the big hall or the street."""
        P, UV = [], []; c = self.cell
        for (i, j) in cells:
            for ax, ii, jj, ni, nj, n in (("x", i, j, i - 1, j, (-1, 0)), ("x", i + 1, j, i + 1, j, (1, 0)), ("z", j, i, i, j - 1, (0, -1)), ("z", j + 1, i, i, j + 1, (0, 1))):
                if self.floor_here(L, ni, nj) or (L, ax, ii, jj) in self.wall_at:
                    continue
                k = self.at(L, ni, nj)
                if k is None and self.spaces[key].kind in INDOOR:
                    continue
                pos = (self.gx if ax == "x" else self.gz) + ii * c; u0 = (self.gz if ax == "x" else self.gx) + jj * c; steps = 2 if field is None else 6
                for q in range(steps):
                    a, b = u0 + c * q / steps, u0 + c * (q + 1) / steps; pt = (lambda u: (pos, u)) if ax == "x" else (lambda u: (u, pos))
                    if field is not None and float(field(np.array([pt((a + b) / 2)[0]]), np.array([pt((a + b) / 2)[1]]))[0]) <= 0:
                        continue
                    A, B = pt(a), pt(b); quad = [(A[0], y - self.slab, A[1]), (B[0], y - self.slab, B[1]), (B[0], y, B[1]), (A[0], y, A[1])]; uv = [(a, 0), (b, 0), (b, self.slab), (a, self.slab)]
                    if np.cross(np.subtract(quad[1], quad[0]), np.subtract(quad[2], quad[0])) @ np.array([n[0], 0, n[1]]) < 0:
                        quad, uv = quad[::-1], uv[::-1]
                    P += quad; UV += uv
        if P:
            I = np.arange(len(P)).reshape(-1, 4); UV = np.array(UV, float); look = self.skin["fascia"]
            if len(look) > 2:                                                # (material, tint, strip): the edge of the floor is one strip of the trim sheet
                v0, v1, per = self.bands[look[2]]; UV = np.stack([UV[:, 0] / per, v0 + (v1 - v0) * (0.02 + 0.96 * UV[:, 1] / self.slab)], 1)
            self._shell(mf.Mesh(np.array(P, float), np.concatenate([I[:, [0, 1, 2]], I[:, [0, 2, 3]]]), None, UV), look[:2], None, None)

    def _solids(self):
        """Solid parts of the plan are really solid (the back of a wall face is no hiding place)."""
        for L, y in enumerate(self.levels):
            left = {(i, j) for i in range(self.nx) for j in range(self.nz) if self.lookups[L][self.nz - 1 - j][i] == "#"}
            while left:
                i, j = min(left); w = 1
                while (i + w, j) in left:
                    w += 1
                d = 1
                while all((i + q, j + d) in left for q in range(w)):
                    d += 1
                left -= {(i + p, j + q) for p in range(w) for q in range(d)}; c = self.cell
                self.s.box_collider((self.gx + (i + w / 2) * c, y + self.pitch / 2 - self.slab, self.gz + (j + d / 2) * c), (w * c - 0.3, self.pitch, d * c - 0.3), name="masonry")
        self._backing()

    def _backing(self, step=1.25, thick=0.55):
        """Boxes behind the faces. A wall face is one triangle thick: a body pushed hard into a corner can end up behind it, and behind an
        outer wall it is out of the map. A box pushes it back in. Players only: bullets stop at the faces. (0.55 m: the simulator puts climbable
        plates into thicker boxes.)"""
        put = lambda a, b, n: self.s.box_collider(tuple((np.array(a) + b) / 2), tuple(np.array(b) - a), name=n, layer="player")          # noqa: E731
        for w in self.walls:                                                 # behind the outer walls
            a, b, t, v0, v1 = w["e"][:5]
            if a is not None and b is not None or self.lookups_at(w) == "#":
                continue
            y, p = self.levels[w["level"]], w["pos"]; sg = 1 if b is None else -1; q = sorted((p - sg * (t / 2 - 0.02), p - sg * (t / 2 - 0.02 - thick)))
            lo, hi = (q[0], y - self.slab, w["u0"]), (q[1], y + self.pitch, w["u1"])
            put(lo, hi, "outer wall") if w["ax"] == "x" else put(lo[::-1], hi[::-1], "outer wall")
        n, m = int(round(self.nx * self.cell / step)), int(round(self.nz * self.cell / step)); X, Z = self.gx + (np.arange(n) + 0.5) * step, self.gz + (np.arange(m) + 0.5) * step; k = self.cell / step
        for L in range(len(self.levels) + 1):                                # inside the slabs, under the lowest floor and on the roof
            full = np.zeros((n, m), bool); e = np.linspace(-0.5, 0.5, 5) * step
            for i in range(n):
                for j in range(m):
                    c = (int(i / k), int(j / k)); full[i, j] = self.floor_here(L, *c) if L < len(self.levels) else self.lid_here(L - 1, *c) or self.lookups[L - 1][self.nz - 1 - c[1]][c[0]] == "#"
                    if full[i, j] and L < len(self.levels):
                        *_, f, rs = self._hole_field(L, (X[i] - step / 2, X[i] + step / 2, Z[j] - step / 2, Z[j] + step / 2)); u, v = np.meshgrid(X[i] + e, Z[j] + e, indexing="ij")
                        full[i, j] = not any(r[0] < X[i] + step / 2 - 1e-6 and r[1] > X[i] - step / 2 + 1e-6 and r[2] < Z[j] + step / 2 - 1e-6 and r[3] > Z[j] - step / 2 + 1e-6 for r in rs) and (f is None or bool((np.asarray(f(u, v)) > 0.02).all()))
            y1 = self.levels[L] - 0.02 if L < len(self.levels) else self.levels[-1] + self.clear + 0.02 + thick; y0 = y1 - thick if L in (0, len(self.levels)) else self.levels[L - 1] + self.clear + 0.02
            while full.any():                                                # largest rectangle that starts at the first free cell
                i, j = np.argwhere(full)[0]; best = (0, 0, 0); d = m
                for w in range(1, n - i + 1):
                    run = full[i + w - 1, j:]; d = min(d, len(run) if run.all() else int(np.argmin(run)))
                    if d == 0:
                        break
                    best = max(best, (w * d, w, d))
                _, w, d = best; full[i:i + w, j:j + d] = False
                put((self.gx + i * step + 0.02, y0, self.gz + j * step + 0.02), (self.gx + (i + w) * step - 0.02, y1, self.gz + (j + d) * step - 0.02), "slab")

    def lookups_at(self, w):
        """What the drawing says on the side of an outer wall where no space is: '#', '.' or nothing (outside the grid)."""
        i, j = w["i"], w["j0"]; a = w["e"][0]; c = ((i - 1, j) if a is None else (i, j)) if w["ax"] == "x" else ((j, i - 1) if a is None else (j, i))
        return self.lookups[w["level"]][self.nz - 1 - c[1]][c[0]] if 0 <= c[0] < self.nx and 0 <= c[1] < self.nz else ""

    def _wall(self, w, coarse):
        a, b, t, v0, v1, cap0, cap1 = w["e"]; L, ax, i, y = w["level"], w["ax"], w["i"], self.levels[w["level"]]; single = a is None or b is None; ends = []
        for j, d in ((w["j0"], -1), (w["j1"], 1)):
            if (L, ax, i, j if d > 0 else j - 1) in self.wall_at:                # the wall goes on in the same line
                ends.append((0.0, False)); continue
            other = "z" if ax == "x" else "x"; cross_ = [self.wall_at[k][2] for k in ((L, other, j, i - 1), (L, other, j, i)) if k in self.wall_at]
            through = len(cross_) == 2; ends.append((0.0, False) if through else (max(cross_) / 2 - (0.0 if single else 0.01), not single) if cross_ else (0.0, not single))
        u0, u1 = w["u0"] - ends[0][0], w["u1"] + ends[1][0]; must_u, must_v, dense_u, dense_v, rects, fields = [w["u0"], w["u1"]] if single else [], [0.0, self.clear], [], [], [], []
        for o in w["holes"]:
            uc = o["z"] if ax == "x" else o["x"]
            if o["kind"] in ("door", "window", "grille"):
                r = (uc - o["w"] / 2, uc + o["w"] / 2, o["sill"], o["sill"] + o["h"]); rects.append(r); must_u += r[:2]; must_v += r[2:]
            else:
                st = 0.36 if o["kind"] == "breach" else 0.34; pad_ = 0.4 if o["kind"] == "breach" else 0.05
                dense_u.append((uc - o["w"] / 2 - pad_, uc + o["w"] / 2 + pad_, st)); dense_v.append((max(o["sill"] - pad_, 0) if o["kind"] == "breach" else o["sill"], min(o["sill"] + o["h"] + pad_, v1), st)); fields.append(self.opening_field(o))
                if o["kind"] == "arch" and o["sill"] > 0:
                    must_v.append(o["sill"])
        us, vs = lines(u0, u1, coarse, must_u, dense_u), lines(v0, v1, self.clear / 3, must_v, dense_v)
        f = None if not fields else (lambda u, v: np.min([g(u, v) for g in fields], axis=0))
        n = np.array([-1.0, 0, 0]) if ax == "x" else np.array([0, 0, -1.0]); o_ = np.array([w["pos"], y, 0.0]) if ax == "x" else np.array([0.0, y, w["pos"]]); U = (0, 0, 1) if ax == "x" else (1, 0, 0)
        fr, bk, rim = sheet(us, vs, plane_map(o_ + n * t / 2, U, (0, 1, 0), n), f, rect_mask(*rects), t, rim_outer=False, step=self.clear / 3 + 0.05)
        if a is not None:
            self._shell(fr, self.spaces[a].wall, L, a)
        if b is not None:
            self._shell(bk, self.spaces[b].wall, L, b)
        if not single:
            self._shell(rim, self.skin["reveal"] if not any(o["kind"] == "breach" for o in w["holes"]) else self.skin["rim"], None, None); caps = []
            q = lambda p0, p1, p2, p3, nn: caps.append((p0, p1, p2, p3, nn))                                       # noqa: E731
            pt = (lambda u, v, s_: np.array([w["pos"] - s_ * t / 2, y + v, u])) if ax == "x" else (lambda u, v, s_: np.array([u, y + v, w["pos"] - s_ * t / 2]))
            for (ext, cap), u, sg in ((ends[0], u0, -1), (ends[1], u1, 1)):
                if cap:
                    q(pt(u, v0, 1), pt(u, v0, -1), pt(u, v1, -1), pt(u, v1, 1), np.array(U, float) * sg)
            if cap0:
                q(pt(u0, v0, 1), pt(u1, v0, 1), pt(u1, v0, -1), pt(u0, v0, -1), np.array([0, -1.0, 0]))
            if cap1:
                q(pt(u0, v1, 1), pt(u1, v1, 1), pt(u1, v1, -1), pt(u0, v1, -1), np.array([0, 1.0, 0]))
            for p0, p1, p2, p3, nn in caps:
                m = mf.Mesh(np.array([p0, p1, p2, p3]), np.array([[0, 1, 2], [0, 2, 3]]), None, np.array([[0, 0], [np.linalg.norm(p1 - p0), 0], [np.linalg.norm(p1 - p0), np.linalg.norm(p2 - p1)], [0, np.linalg.norm(p2 - p1)]]))
                if m.N[0] @ nn < 0:
                    m.flip()
                self._shell(m, self.skin["reveal"], None, None)

    # ------------------------------------------------------------------------------------------- placing things
    def B(self, mat, mesh, tint=None, collide=None):
        """Put a prop part into the bin of its material and floor. collide: None, "box" (exact boxes), "bbox" (one box round it), "mesh"."""
        if mesh is None or mesh.nt == 0:
            return
        if tint is not None:
            colored(mesh, rgb(tint))
        if self.M is not None:
            mesh = self._in(mesh)
        if mesh.nt == 12 and mesh.nv == 24 and mesh.tags and len(mesh.tags.get("obbs") or ()) == 1 and mat not in ("props", "screen", "decal"):
            mesh = slim(mesh, 0.155); mesh = plate(mesh, 0.20) if mesh.nv == 24 and mat in ("plain", "cloth", "glow") else mesh
        self.bins.setdefault((mat, collide, self.group), []).append(mesh)

    def flush(self):
        for (mat, col, grp), ms in self.bins.items():
            m = self.mat[mat]
            if col == "bbox":
                for q in ms:
                    self.s._mesh_box(q, m, 1, m.name, fit=True)
                col = None
            it = self.s.add(sound_mesh(mf.concat(ms)), m, collide=col, shadows=False, two_sided=mat in self.two_sided, vis_range=self.detail_range if grp else 0.0)
            it.float_ok = 1 + grp
        self.bins.clear()
        if self.beams:
            it = self.s.add(mf.concat(self.beams), self.mat["beam"], collide=None, shadows=False); it.float_ok = 1; self.beams.clear()

    def on(self, level):
        """Props from here on belong to this floor: they are drawn only when the camera is within detail_range of it."""
        self.group = 0 if level is None else level + 1; self.floor_y = 0.0 if level is None else self.levels[level]; return self

    @contextlib.contextmanager
    def here(self, x=0.0, z=0.0, yaw=0.0, y=None, pitch=0.0, roll=0.0, scale=1.0, up=0.0):
        """Local coordinates for everything placed inside: origin on the current floor (or at height y), +z is the front, yaw
        clockwise from north. pitch > 0 tips the front down. Blocks nest; an inner y counts from the outer origin."""
        old = self.M; S = np.diag([scale, scale, scale, 1.0]); M = translate(x, (self.floor_y if old is None else 0.0) + up if y is None else y + up, z) @ rot_y(yaw) @ rot_x(pitch) @ rot_z(roll) @ S; self.M = M if old is None else old @ M
        try:
            yield self
        finally:
            self.M = old

    def _in(self, mesh):
        return mesh if self.M is None else mesh.transform(self.M)

    def _pt(self, p):
        p = np.asarray(p, float); return p if self.M is None else self.M[:3, :3] @ p + self.M[:3, 3]

    def block(self, center, size, name="wood", layer="world"):
        """An invisible solid box in local coordinates. The first word of its name is its sound and spark."""
        if self.M is None:
            return self.s.box_collider(tuple(center), tuple(size), name=name, layer=layer)
        k = float(np.linalg.norm(self.M[:3, 0])); self.s.box_collider(tuple(self._pt(center)), tuple(float(v) * k for v in size), rotation=self.M[:3, :3] / k, name=name, layer=layer)

    def strip_uv(self, name, long, m=0.06):
        """UV rectangle of a flat piece of a trim strip, `long` meters along it."""
        v0, v1, per = self.bands[name]; self._n += 1; u = (self._n * 0.37) % 1.0; e = (v1 - v0) * m; return u, v0 + e, u + long / per, v1 - e

    def lamp(self, pos, color, power, reach=9.0, aim=None, half=30.0):
        self.lamps.append((self._pt(pos), rgb(color), float(power), float(reach), None if aim is None else unit(self._pt(aim) - self._pt(pos)), float(half)))

    def glow(self, mesh, color, energy=1.0):
        self.B("glow", mesh, rgb(color) * energy)

    def light_beam(self, p0, p1, r0, r1, color, a0=0.20, a1=0.0, n=2):
        """Lit dust: crossed sheets, clear at their edges and at the far end, so a beam has no hard outline."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = unit(p1 - p0); s1 = unit(np.cross(d, [0.31, 0.2, 0.93])); s2 = np.cross(d, s1)
        for q in range(n):
            ax = s1 * math.cos(math.pi * q / n) + s2 * math.sin(math.pi * q / n); P_, C_ = [], []
            for t, k in ((0, 1.0), (0.12, 0.82), (0.4, 0.42), (0.75, 0.16), (1.0, 0.0)):
                for e, f in ((-1, 0), (-0.5, 0.62), (0, 1.0), (0.5, 0.62), (1, 0)):
                    P_.append(p0 + (p1 - p0) * t + ax * e * (r0 + (r1 - r0) * t)); C_.append((*rgb(color), (a1 + (a0 - a1) * k) * f * (1 if k else 0)))
            I_ = [x for i in range(4) for j in range(4) for b in [i * 5 + j] for x in ((b, b + 1, b + 6), (b, b + 6, b + 5))]
            m = mf.Mesh(np.array(P_), np.array(I_), None, np.zeros((len(P_), 2))); m.C[:] = np.float32(np.array(C_)); self.beams.append(self._in(m))

    def halo(self, p, r, color, a=0.35, n=(0, 0, 1)):
        """A soft disc of light round a lamp: two crossed cards that fade to nothing (small ones without a middle ring)."""
        p = np.asarray(p, float); n = unit(n); u = unit(np.cross(n, [0.13, 1.0, 0.07])); v = np.cross(n, u); big = r > 0.5; k = 6 if big else 5
        for (a_, b_) in ((u, v), (n, v)):
            t = np.arange(k) * 2 * np.pi / k; ring = lambda q: p + q * (np.cos(t)[:, None] * a_ + np.sin(t)[:, None] * b_)                       # noqa: E731
            if big:
                P_ = np.concatenate([[p], ring(0.45 * r), ring(r)]); I_ = [(0, 1 + q, 1 + (q + 1) % k) for q in range(k)] + [x for q in range(k) for x in ((1 + q, 1 + k + q, 1 + k + (q + 1) % k), (1 + q, 1 + k + (q + 1) % k, 1 + (q + 1) % k))]
            else:
                P_ = np.concatenate([[p], ring(r)]); I_ = [(0, 1 + q, 1 + (q + 1) % k) for q in range(k)]
            m = mf.Mesh(P_, np.array(I_), None, np.zeros((len(P_), 2))); m.C[:, :3] = rgb(color); m.C[:, 3] = 0; m.C[0, 3] = a
            if big:
                m.C[1:1 + k, 3] = a * 0.34
            self.beams.append(self._in(m))

    def count(self):
        """Triangles placed so far (shell included)."""
        return sum(it.mesh.nt for it in self.s.items if it.visible) + sum(m.nt for v in self.bins.values() for m in v) + sum(m.nt for m in self.beams)

    def quad(self, mat, center, normal, w, h, up=(0, 1, 0), uv=None, tint=None, spin=0.0, off=0.0, collide=None):
        """One flat card. uv: (u0, v0, u1, v1); default meters."""
        n = unit(normal); u_ = np.asarray(up, float); u_ = unit(u_ - n * float(u_ @ n)); r_ = np.cross(u_, n)
        if spin:
            a = math.radians(spin); r_, u_ = r_ * math.cos(a) + u_ * math.sin(a), u_ * math.cos(a) - r_ * math.sin(a)
        c = np.asarray(center, float) + n * off; u0, v0, u1, v1 = uv or (0, 0, w, h)
        m = mf.Mesh(np.array([c - r_ * w / 2 - u_ * h / 2, c + r_ * w / 2 - u_ * h / 2, c + r_ * w / 2 + u_ * h / 2, c - r_ * w / 2 + u_ * h / 2]), np.array([[0, 1, 2], [0, 2, 3]]), None, np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]]))
        if (m.N @ n).mean() < 0:
            m.flip()
        self.B(mat, m, (1, 1, 1) if tint is None else tint, collide)

    def decal(self, center, normal, size, cell, up=(0, 1, 0), spin=0.0, tint=1.0, off=0.02, aspect=1.0):
        self.quad("decal", center, normal, size * aspect, size, up, self.decals[cell], np.ones(3) * tint if np.isscalar(tint) else tint, spin, off)

    def fit(self, mesh, cell, turn=False):
        """Give every four-cornered face of a mesh one whole picture of the props atlas (cell = its name)."""
        u0, v0, u1, v1 = self.cells_[cell]; k = mesh.nv // 4; q = np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]]); f = self._corner_order(mesh); mesh.UV = np.float32(q[(f + (1 if turn else 0)) % 4].reshape(k * 4, 2)); return mesh

    @staticmethod
    def _corner_order(mesh):
        """For quads stored as four corners: 0..3 = lower left, lower right, upper right, upper left, by their meter UVs."""
        uv = mesh.UV.reshape(-1, 4, 2).astype(float); c = uv.mean(1, keepdims=True); d = uv - c; right, top = d[:, :, 0] > 0, d[:, :, 1] > 0
        return np.where(~top, np.where(right, 1, 0), np.where(right, 2, 3))

    def band(self, mesh, name, scale=1.0):
        """Map a mesh onto one strip of the trim sheet: the long way runs along the strip, the short way across it."""
        v0, v1, per = self.bands[name]; hi = (v1 - v0)
        if mesh.nv % 4 == 0 and mesh.nt * 2 == mesh.nv:
            P = mesh.P.reshape(-1, 4, 3).astype(float); e1, e2 = P[:, 1] - P[:, 0], P[:, 3] - P[:, 0]; a, b = np.linalg.norm(e1, axis=1), np.linalg.norm(e2, axis=1); long1 = a >= b
            s_, t_ = np.array([0, 1, 1, 0.0]), np.array([0, 0, 1, 1.0]); L_ = np.where(long1, a, b); W_ = np.where(long1, b, a); self._n += 1; start = np.abs(P[:, 0]).sum(1) * 0.37 + self._n * 0.137 % 1.0
            along = np.where(long1[:, None], s_, t_) * L_[:, None] * scale / per + start[:, None]; part = np.minimum(W_ / (hi * per), 1.0)[:, None]; mid = (v0 + v1) / 2
            across = mid + (np.where(long1[:, None], t_, s_) - 0.5) * hi * np.maximum(part, 0.22) * 0.96; mesh.UV = np.float32(np.stack([along, across], 2).reshape(-1, 2))
        else:
            uv = mesh.UV.astype(float); r = np.ptp(uv, axis=0); lo = uv.min(0); mesh.UV = np.float32(np.stack([uv[:, 0] * scale / per, v0 + hi * (0.03 + 0.94 * (uv[:, 1] - lo[1]) / max(r[1], 1e-6))], 1))
        return mesh

    def T(self, name, mesh, tint=(1, 1, 1), collide=None, scale=1.0):
        """A part made of a trim-sheet strip."""
        if mesh.nt == 12 and mesh.nv == 24 and mesh.tags and len(mesh.tags.get("obbs") or ()) == 1:
            mesh = slim(mesh, 0.19); mesh = plate(mesh) if mesh.nv == 24 else mesh
        self.B("trim", self.band(mesh, name, scale), tint, collide)

    # ------------------------------------------------------------------------------------------- parts every building needs
    def stair(self, x, z, y0, y1, run, width, toward, tread=("carpet", None), side="wood", rail=True, steps=None, solid=False):
        """A straight flight. (x, z): middle of the foot; toward: '+z', '-z', '+x', '-x'. Walking surface is one smooth slope."""
        d = np.array({"+z": (0, 0, 1.0), "-z": (0, 0, -1.0), "+x": (1.0, 0, 0), "-x": (-1.0, 0, 0)}[toward]); r = np.cross([0, 1.0, 0], d); n = steps or int(round((y1 - y0) / 0.25)); rise, go = (y1 - y0) / n, run / n; foot = np.array([x, y0, z], float); P, I, N, UV = [], [], [], []

        def q(a, b, c, e, nn, uv):
            k = len(P); P.extend([a, b, c, e]); UV.extend(uv); N.extend([nn] * 4); I.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)] if np.cross(b - a, c - a) @ nn > 0 else [(k, k + 2, k + 1), (k, k + 3, k + 2)])
        h = r * width / 2
        for k in range(n):
            a = foot + d * go * k + [0, rise * k, 0]; b = a + [0, rise, 0]; c = b + d * go
            q(a - h, a + h, b + h, b - h, -d, [(0, 0), (width, 0), (width, rise), (0, rise)]); q(b - h, b + h, c + h, c - h, np.array([0, 1.0, 0]), [(0, rise), (width, rise), (width, rise + go), (0, rise + go)])
        self.B(tread[0], mf.Mesh(np.array(P), np.array(I), np.array(N), np.array(UV)), tread[1])
        top = foot + d * run + [0, y1 - y0, 0]; al = unit(top - foot); nn = np.cross(al, r); nn = nn if nn[1] > 0 else -nn; L = float(np.linalg.norm(top - foot))
        for sg in (-1, 1):                                                   # strings, both sides
            c0, c1 = foot + r * sg * (width / 2 - 0.03) - nn * 0.10, top + r * sg * (width / 2 - 0.03) - nn * 0.10; self.T(side, mf.beam(tuple(c0), tuple(c1), 0.07, 0.42))
        M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = r, nn, al; M[:3, 3] = (foot + top) / 2 - nn * (0.21 - rise * 0.30); under = mf.box(width - 0.1, 0.10, L).move(0, -0.05, 0)
        self.T(side, under.transform(M)); R = M[:3, :3].copy()
        if np.linalg.det(R) < 0:
            R[:, 0] *= -1
        self.s.box_collider(tuple((foot + top) / 2 - nn * (0.15 - rise * 0.32)), (width, 0.30, L + 0.1), rotation=R, name="wood stair")
        if rail:
            for sg in ((-1, 1) if rail is True else (rail,)):
                self.balustrade(foot + r * sg * (width / 2 - 0.06) + [0, 0.02, 0], top + r * sg * (width / 2 - 0.06) + [0, 0.02, 0], style=side)
        self.keep.append((*foot, 1.4)); self.keep.append((*top, 1.4))
        return foot, top

    def balustrade(self, p0, p1, h=1.02, style="wood", post=1.5, collide=True, infill="turned", tint=(1, 1, 1)):
        """Hand rail, bottom rail, posts and spindles; blocks bodies with one thin box."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = float(np.linalg.norm(p1 - p0)); n = max(1, int(round(L / post))); up = np.array([0, 1.0, 0])
        self.T(style, mf.beam(tuple(p0 + up * h), tuple(p1 + up * h), 0.11, 0.07), tint); self.T(style, mf.beam(tuple(p0 + up * 0.12), tuple(p1 + up * 0.12), 0.06, 0.05), tint)
        for k in range(n + 1):
            p = p0 + (p1 - p0) * k / n; self.T(style, mf.box(0.10, h + 0.10, 0.10).move(*p), tint)
        m = int(L / 0.52) if infill and infill != "bars" else 0
        if infill == "bars":                                                # three long bars: iron rails outdoors
            for v in (0.36, 0.58, 0.80):
                self.T(style, rod(p0 + up * v, p1 + up * v, 0.026), tint)
        for k in range(m):
            p = p0 + (p1 - p0) * (k + 0.5) / m
            self.T("brass" if infill == "brass" else style, rod(p + up * 0.13, p + up * (h - 0.03), 0.022), tint)
        if collide:
            f = unit(p1 - p0); R = look_rotation(tuple(f), (0, 1, 0)); self.s.box_collider(tuple((p0 + p1) / 2 + up * (h + 0.05) / 2), (0.10, h + 0.05, L), rotation=R, name=style + " rail")

    def column(self, x, z, y, h=None, r=0.26, style="wood", base=0.38, tint=(1, 1, 1), collide=True):
        h = self.clear if h is None else h; self.T(style, mf.cylinder(r, h - 0.62, 10, False).move(x, y + 0.40, z), tint); self.T(style, mf.box(2 * base, 0.42, 2 * base).move(x, y, z), tint); self.T(style, mf.box(2 * base, 0.22, 2 * base).move(x, y + h - 0.24, z), tint); [self.T("brass", mf.lathe([(r, -0.045), (r + 0.055, 0.0), (r, 0.045)], 10, cap_ends=False).move(x, y + v, z)) for v in (0.48, h - 0.30)]
        if collide:
            self.s.box_collider((x, y + h / 2, z), (2 * r, h, 2 * r), name=style + " column")

    def frame(self, o, style="wood", tint=(1, 1, 1), deep=0.05, wide=0.14):
        """Architrave on both faces of a straight opening, sill and head included."""
        L = o["level"]; y = self.levels[L] + o["sill"]; t = o["t"] / 2; ax = o["axis"]; hw = o["w"] / 2; h = o["h"]
        at = (lambda u, v, s_: (o["x"] + s_, y + v, o["z"] + u)) if ax == "x" else (lambda u, v, s_: (o["x"] + u, y + v, o["z"] + s_)); bx = (lambda a, b, c: mf.box(c, b, a)) if ax == "x" else (lambda a, b, c: mf.box(a, b, c))
        for sg, k in ((-1, o["a"]), (1, o["b"])):
            if k is None:
                continue
            f0, f1 = sg * t, sg * (t + deep); i_, o_, H = hw - 0.01, hw + wide - 0.01, h - 0.01; Q = []       # (u, v, depth) corners of every visible face
            for e in (-1, 1):
                Q += [((e * i_, 0, f1), (e * o_, 0, f1), (e * o_, H + wide, f1), (e * i_, H, f1), (0, 0, sg)), ((e * i_, 0, f0), (e * i_, 0, f1), (e * i_, H, f1), (e * i_, H, f0), (-e, 0, 0)), ((e * o_, 0, f0), (e * o_, 0, f1), (e * o_, H + wide, f1), (e * o_, H + wide, f0), (e, 0, 0))]
            Q += [((-i_, H, f1), (i_, H, f1), (o_, H + wide, f1), (-o_, H + wide, f1), (0, 0, sg)), ((-i_, H, f0), (i_, H, f0), (i_, H, f1), (-i_, H, f1), (0, -1, 0)), ((-o_, H + wide, f0), (o_, H + wide, f0), (o_, H + wide, f1), (-o_, H + wide, f1), (0, 1, 0))]
            P_, I_ = [], []
            for c4 in Q:
                p4 = [np.array(at(*c)) for c in c4[:4]]; n4 = np.array([c4[4][2], c4[4][1], c4[4][0]]) if ax == "x" else np.array(c4[4]); k4 = len(P_); P_ += p4; I_ += [(k4, k4 + 1, k4 + 2), (k4, k4 + 2, k4 + 3)] if np.cross(p4[1] - p4[0], p4[2] - p4[0]) @ n4 > 0 else [(k4, k4 + 2, k4 + 1), (k4, k4 + 3, k4 + 2)]
            self.T(style, mf.Mesh(np.array(P_), np.array(I_), None, np.zeros((len(P_), 2))), tint)
            if o["sill"] > 0:
                self.T(style, bx(2 * hw + 2 * wide + 0.08, 0.07, 0.16).move(*at(0, -0.07, sg * (t + 0.06))), tint)

    def door_leaf(self, o, cell, swing=80, side=1, hinge=-1, tint=(1, 1, 1), collide=False, part=0.5):
        """An open door on its hinge (a picture of the props atlas on both faces)."""
        L = o["level"]; y = self.levels[L] + o["sill"]; ax = o["axis"]; w, h = o["w"] * part - 0.05, o["h"] - 0.05; t = o["t"] / 2; a = math.radians(swing); U = np.array([0, 0, 1.0]) if ax == "x" else np.array([1.0, 0, 0]); N = (np.array([1.0, 0, 0]) if ax == "x" else np.array([0, 0, 1.0])) * side
        base = np.array([o["x"], y + 0.02, o["z"]]) + U * hinge * (o["w"] / 2) + N * t; d = -U * hinge * math.cos(a) + N * math.sin(a); n = unit(np.cross([0, 1.0, 0], d)); c = base + d * w / 2 + [0, h / 2, 0]
        for sg in (-1, 1):
            self.quad("props", c, n * sg, w, h, uv=self.cells_[cell], tint=tint, off=0.025)
        for q, wd in ((base + d * w, 0.05),):
            self.T("wood", mf.box(0.05, h, 0.05).move(*q), tint)
        if collide:
            self.s.box_collider(tuple(c), (0.06, h, w), rotation=look_rotation(tuple(d), (0, 1, 0)), name="wood door")

    def panes(self, o, cols=2, rows=2, style="white", glass=None, broken=(), tint=(1, 1, 1), blind=False):
        """Glazing bars in a window; glass: a color for lit panes (a flat glowing card), None leaves it open."""
        L = o["level"]; y = self.levels[L] + o["sill"]; ax = o["axis"]; hw = o["w"] / 2; h = o["h"]; at = (lambda u, v: (o["x"], y + v, o["z"] + u)) if ax == "x" else (lambda u, v: (o["x"] + u, y + v, o["z"])); bx = (lambda a, b, c: mf.box(c, b, a)) if ax == "x" else (lambda a, b, c: mf.box(a, b, c))
        for k in range(cols + 1):
            self.T(style, bx(0.07, h, 0.07).move(*at(-hw + 0.035 + (2 * hw - 0.07) * k / cols, 0)), tint)
        for k in range(rows + 1):
            self.T(style, bx(2 * hw, 0.07, 0.06).move(*at(0, (h - 0.07) * k / rows)), tint)

    def arch_trim(self, o, style="wood", tint=(1, 1, 1), wide=0.16, deep=0.06, seg=8):
        """Stones along an arch, on both faces, with a key stone on top and posts down to the floor or sill."""
        L = o["level"]; y = self.levels[L]; t = o["t"] / 2; ax = o["axis"]; hw, h, sill = o["w"] / 2, o["h"], o["sill"]; rise = min(hw, o.get("rise", hw), h * 0.7); spring = sill + h - rise
        at = (lambda u, v, s_: np.array([o["x"] + s_, y + v, o["z"] + u])) if ax == "x" else (lambda u, v, s_: np.array([o["x"] + u, y + v, o["z"] + s_])); nn = np.array([1.0, 0, 0]) if ax == "x" else np.array([0, 0, 1.0])
        for sg, k in ((-1, o["a"]), (1, o["b"])):
            if k is None:
                continue
            s_ = sg * (t + deep / 2); a = np.linspace(0, math.pi, seg + 1); pts = [at(hw * 1.03 * math.cos(q) , spring + rise * 1.03 * math.sin(q), s_) for q in a]; pts = [at(hw * 1.03, sill, s_)] + pts + [at(-hw * 1.03, sill, s_)]
            c = at(0, spring, s_); face = sg * nn; P_, I_, UV_ = [], [], []; v0, v1, per = self.bands[style]; run = np.concatenate([[0], np.cumsum([np.linalg.norm(q - p) for p, q in zip(pts[:-1], pts[1:])])]) / per
            for j, p in enumerate(pts):                                      # one bent molding: its face, its inner and its outer edge
                out = unit(np.array([(p - c) @ (np.array([0, 0, 1.0]) if ax == "x" else np.array([1.0, 0, 0])) / hw ** 2, max((p - c)[1], 0.0) / rise ** 2])); out = (np.array([0, out[1], out[0]]) if ax == "x" else np.array([out[0], out[1], 0])); lo, hi, back = p - out * wide / 2 + face * deep / 2, p + out * wide / 2 + face * deep / 2, face * deep
                P_ += [lo, hi, lo - back, lo, hi, hi - back]; UV_ += [(run[j], v0 + (v1 - v0) * e) for e in (0.05, 0.95, 0.05, 0.3, 0.7, 0.95)]
            for j in range(len(pts) - 1):
                for e in (0, 2, 4):
                    b = 6 * j + e; I_ += [(b, b + 1, b + 7), (b, b + 7, b + 6)]
            m = mf.Mesh(np.array(P_), np.array(I_), None, np.array(UV_))
            for e, want in ((0, face), (2, None), (4, None)):                # every strip faces away from the middle of the molding
                T_ = m.I[[i for i in range(len(I_)) if (i // 2) % 3 == e // 2]]
                for tr in T_:
                    tri = np.array(P_)[tr]; nrm = np.cross(tri[1] - tri[0], tri[2] - tri[0]); mid = tri.mean(0); q_ = mid - c; q_ = q_ * [1, 0, 1] if q_[1] < 0 else q_; w_ = want if want is not None else (-q_ if e == 2 else q_)
                    if nrm @ w_ < 0:
                        tr[:] = tr[::-1].copy()
                m.I[[i for i in range(len(I_)) if (i // 2) % 3 == e // 2]] = T_
            m = mf.Mesh(m.P, m.I, None, m.UV); self.B("trim", m, tint)
            key = mf.box(deep * 1.8, 0.34, 0.24) if ax == "x" else mf.box(0.24, 0.34, deep * 1.8); self.T(style, key.move(*at(0, sill + h - 0.05, s_)), np.asarray(tint) * 1.15)
            if sill > 0:
                b2 = mf.box(0.16, 0.07, 2 * hw + 0.36) if ax == "x" else mf.box(2 * hw + 0.36, 0.07, 0.16); self.T(style, b2.move(*at(0, sill - 0.07, sg * (t + 0.05))), tint)

    def breach_dress(self, o, n=9, wood=(0.72, 0.60, 0.48), tint=(1, 1, 1), mat="brick", decals=("lath:0", "lath:1", "crack:0")):
        """What a boot leaves of a wall: broken studs in the edge, laths laid bare beside it, bricks on the floor (no collision)."""
        g = np.random.default_rng(o["seed"] * 3 + 1); L = o["level"]; y = self.levels[L]; ax = o["axis"]; f = self.opening_field(o); uc = o["z"] if ax == "x" else o["x"]; at = (lambda u, v, s_: np.array([o["x"] + s_, y + v, o["z"] + u])) if ax == "x" else (lambda u, v, s_: np.array([o["x"] + u, y + v, o["z"] + s_])); nn = np.array([1.0, 0, 0]) if ax == "x" else np.array([0, 0, 1.0])
        for u in np.arange(-o["w"] / 2 * 0.72, o["w"] / 2 * 0.73, 0.42):        # stud ends that hang from the head of the hole
            v = np.linspace(o["sill"] + 1.2, 4.3, 60); inside = np.flatnonzero(np.asarray(f(np.full(60, uc + u), v)) < 0)
            if len(inside):
                top = v[inside[-1]]; a = at(u, top + 0.18, 0); b = at(u + g.uniform(-0.08, 0.08), top - g.uniform(0.05, 0.34), g.uniform(-0.05, 0.05)); self.T("ply", mf.beam(tuple(a), tuple(b), 0.055, 0.085), np.asarray(wood) * g.uniform(0.75, 1.2))
        for e in (-1, 1):                                                       # splinters from the sides
            for v in np.arange(0.35, o["h"] * 0.85, 0.40):
                q = np.linspace(0, o["w"], 50); keep = np.flatnonzero(np.asarray(f(uc + e * q, np.full(50, v))) > 0)
                if len(keep) and g.random() < 0.75:
                    u = e * q[keep[0]]; self.T("ply", mf.beam(tuple(at(u + e * 0.15, v, 0)), tuple(at(u - e * g.uniform(0.04, 0.26), v + g.uniform(-0.05, 0.05), g.uniform(-0.06, 0.06))), 0.04, 0.05), np.asarray(wood) * g.uniform(0.75, 1.2))
        for sg, k in ((-1, o["a"]), (1, o["b"])):
            if k is None:
                continue
            c = at(0, 0, sg * (o["t"] / 2 + 0.55)); self.rubble(c, n, 0.95, o["seed"] + (3 if sg > 0 else 0), mat=mat, tint=tint)
            for q, (du, v, r) in enumerate(((-1, g.uniform(0.9, 2.0), g.uniform(0.7, 1.0)), (1, g.uniform(1.4, 2.6), g.uniform(0.7, 1.0)))):
                if decals:
                    self.decal(at(du * (o["w"] / 2 + 0.42), v, sg * o["t"] / 2), nn * sg, r, decals[int(g.integers(len(decals)))], spin=g.uniform(-25, 25), off=0.012 + 0.004 * q)

    def rubble(self, p, n, r, seed, sizes=(0.10, 0.30), mat="brick", tint=(1, 1, 1), up=0.0):
        """Loose broken pieces round a spot."""
        g = np.random.default_rng(seed); p = np.asarray(p, float)
        for _ in range(n):
            a, q = g.uniform(0, 6.283), r * math.sqrt(g.random()); w = g.uniform(*sizes); m = _top(slim(mf.box(w, w * g.uniform(0.35, 0.6), w * g.uniform(0.5, 0.9)), 9)).rotate(x=g.uniform(-25, 25), y=g.uniform(0, 180), z=g.uniform(-25, 25)); k = g.uniform(0.7, 1.1)
            self.B(mat, m.move(p[0] + q * math.cos(a), p[1] + up - 0.02, p[2] + q * math.sin(a)), np.asarray(tint) * k)

    def hole_dress(self, h, wood=(0.62, 0.48, 0.36), joist=0.55, seed=None, rebar=False):
        """Broken joists and splintered boards round a ragged hole in a floor."""
        g = np.random.default_rng(seed or h["seed"] * 7 + 1); y = self.levels[h["level"]]; f = h["field"]; x0, z0 = h["x"], h["z"]
        for k in np.arange(-h["rx"] * 0.95, h["rx"] * 0.96, joist):              # joists run along z, cut at the hole
            zz = np.linspace(-h["rz"] * 1.5, h["rz"] * 1.5, 61); v = np.asarray(f(np.full(61, x0 + k), z0 + zz), float); inside = np.flatnonzero(v < 0)
            if not len(inside):
                continue
            for e, sg in ((zz[inside[0]], 1), (zz[inside[-1]], -1)):
                L_ = g.uniform(0.15, 0.85) * min(1.0, h["rz"] * 0.5); a = np.array([x0 + k, y - 0.28, z0 + e - sg * 0.30]); b = a + [g.uniform(-0.04, 0.04), g.uniform(-0.22, 0.02), sg * (0.30 + L_)]
                self.T("steel" if rebar else "ply", mf.beam(tuple(a), tuple(b), 0.05 if rebar else 0.09, 0.05 if rebar else 0.2), wood)
        for _ in range(int(9 * max(h["rx"], h["rz"]))):                          # splinters of floor board
            a = g.uniform(0, 6.283); r = 1.0
            for _q in range(30):
                p = (x0 + math.cos(a) * h["rx"] * r, z0 + math.sin(a) * h["rz"] * r)
                if float(np.asarray(f(np.array([p[0]]), np.array([p[1]])))[0]) > 0.02:
                    break
                r += 0.05
            q = np.array([p[0], y - 0.03, p[1]]); d = -np.array([math.cos(a), 0, math.sin(a)]); L_ = g.uniform(0.15, 0.6); w = g.uniform(0.06, 0.14)
            m = mf.box(w, 0.03, L_ + 0.25).move(0, 0, L_ / 2 - 0.1); M = np.eye(4); M[:3, :3] = look_rotation(tuple(unit(d + [g.uniform(-0.5, 0.5), g.uniform(-0.7, 0.12), g.uniform(-0.5, 0.5)])), (0, 1, 0)); M[:3, 3] = q; self.T("ply", m.transform(M), np.asarray(wood) * g.uniform(0.8, 1.3))

    # ------------------------------------------------------------------------------------------- is it a maze?
    def solid_tris(self):
        from mapforge.mapdata import _box_tris
        T = [np.asarray((it.collider or it.mesh).P[(it.collider or it.mesh).I], np.float32) for it in self.s.items if it.collide] + [_box_tris(b).astype(np.float32) for b in self.s.boxes if b.get("sourceLayer", 1) == 1]
        return np.concatenate(T)

    def leaks(self, start, h=0.4):
        """Can a body get out of the building? Floods the air from `start` in steps of h, through everything players collide with.
        Returns the places where it slipped out (the way back from the first cells outside), at most eight."""
        from mapforge.mapdata import _box_tris
        from mapforge.raycast import BVH
        bvh = BVH(np.concatenate([self.solid_tris()] + [_box_tris(b).astype(np.float32) for b in self.s.boxes if b.get("sourceLayer", 1) != 1])); a = [np.arange(lo - 3.03, hi + 3.0, h) for lo, hi in ((self.gx, self.gx + self.nx * self.cell), (self.levels[0], self.levels[-1] + self.pitch + 3.0), (self.gz, self.gz + self.nz * self.cell))]
        P = np.stack(np.meshgrid(*a, indexing="ij"), -1); way = []
        for ax in range(3):
            q = [slice(None)] * 3; q[ax] = slice(0, -1); O = P[tuple(q)].reshape(-1, 3); d = np.zeros(3); d[ax] = 1.0; D = np.tile(d, (len(O), 1)); way.append((~(bvh.occluded(O, D, h) | bvh.occluded(O + d * h, -D, h))).reshape(P[tuple(q)].shape[:3]))
        R = np.zeros(P.shape[:3], np.int32); R[tuple(int(np.argmin(abs(a[i] - v))) for i, v in enumerate(start))] = n = 1
        while True:
            on = R > 0; new = np.zeros_like(on); n += 1
            for ax in range(3):
                lo, hi = [slice(None)] * 3, [slice(None)] * 3; lo[ax], hi[ax] = slice(0, -1), slice(1, None); lo, hi = tuple(lo), tuple(hi); new[hi] |= on[lo] & way[ax]; new[lo] |= on[hi] & way[ax]
            new &= ~on
            if not new.any():
                break
            R[new] = n
        rim = np.ones(R.shape, bool); rim[1:-1, 1:-1, 1:-1] = False; out = np.argwhere((R > 0) & rim); got = []; T = self.solid_tris(); lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
        for v in out[np.argsort(R[tuple(out.T)])][::max(1, len(out) // 200)]:
            v = tuple(v)
            while R[v] > 1 and not all(l + 1.2 < x < g_ - 1.2 for l, x, g_ in zip(lo, P[v], hi)):
                for ax, sg in ((0, -1), (0, 1), (1, -1), (1, 1), (2, -1), (2, 1)):
                    w = list(v); w[ax] += sg
                    if 0 <= w[ax] < R.shape[ax] and R[tuple(w)] == R[v] - 1 and way[ax][tuple(min(p, q) for p, q in zip(v, w))]:
                        v = tuple(w); break
            if not any(np.linalg.norm(P[v] - q) < 2 for q in got):
                got.append(P[v])
        return got[:8]

    def edges(self):
        """Every way between two spaces: (node a, node b, kind, x, y, z, see through)."""
        out = []; nd = lambda k: self.spaces[k].node                                                                # noqa: E731
        for o in self.openings:
            if o["a"] and o["b"]:
                out.append((nd(o["a"]), nd(o["b"]), o["kind"], o["x"], self.levels[o["level"]] + o["sill"] + 1, o["z"], o["see"], o["walk"]))
        for h in self.holes:
            a, b = self.who(h["level"], h["x"], h["z"]), self.who(h["level"] - 1, h["x"], h["z"])
            if a and b:
                out.append((nd(a), nd(b), "hole", h["x"], self.levels[h["level"]], h["z"], True, h["walk"]))
        for k in self.links:
            out.append((nd(k["a"]), nd(k["b"]), k["kind"], k["pa"][0], self.levels[k["la"]], k["pa"][1], True, True))
        for (L, a, b) in self.joined:
            if a < b and nd(a) != nd(b):
                out.append((nd(a), nd(b), "open side", 0, self.levels[L], 0, True, True))
        return out

    def check_plan(self, bvh=None, out=None):
        """The rules of BRIEF-closequarters.md, measured. Returns (ok, text)."""
        E = self.edges(); W = [e for e in E if e[7] and e[0] != e[1]]; kind = {}
        for sp in self.spaces.values():
            kind.setdefault(sp.node, sp.kind)
        inside = [n for n, k in kind.items() if k in INDOOR]; rooms = [sp for sp in self.spaces.values() if sp.kind == "room"]; adj = {n: set() for n in kind}
        for e in W:
            adj[e[0]].add(e[1]); adj[e[1]].add(e[0])
        anchor = [n for n, k in kind.items() if k == "anchor"]; hop = {n: 0 for n in anchor}; q = list(anchor)
        while q:
            n = q.pop(0)
            for m in adj[n]:
                if m not in hop:
                    hop[m] = hop[n] + 1; q.append(m)
        rows, bad = [], []
        # visibility and sight lines
        seen, longest = {}, (0, None); span = {}; over = 0
        if bvh is not None:
            eye = {}
            for sp in self.spaces.values():
                for L, cells in sp.cells.items():
                    if sp.kind in INDOOR and (L, sp.key) not in self.voids:
                        eye.setdefault(sp.node, []).extend([(self.gx + (i + 0.5) * self.cell, self.levels[L] + 1.6, self.gz + (j + 0.5) * self.cell) for i, j in cells])
            for sp in rooms:
                x0, x1, z0, z1, y = self.rect(sp.key); mid = np.array([(x0 + x1) / 2, y + 1.6, (z0 + z1) / 2]); starts = mid + np.array([[0, 0, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]]) * 1.2; got = set()
                for n, pts in eye.items():
                    if n == sp.node:
                        continue
                    P = np.array(pts); O = np.repeat(starts, len(P), 0); D = np.tile(P, (len(starts), 1)) - O; d = np.linalg.norm(D, axis=1); k = d < 40
                    if k.any() and (~bvh.occluded(O[k], D[k] / d[k][:, None], d[k] - 0.05)).any():
                        got.add(n)
                seen[sp.key] = got
            a = np.linspace(0, 2 * math.pi, 181)[:-1]; D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); lo, hi = np.array([self.gx, self.gz]), np.array([self.gx + self.nx * self.cell, self.gz + self.nz * self.cell]); dist = []
            for n, pts in eye.items():
                for p in pts:
                    p = np.array(p); t, tri, _, _ = bvh.intersect(np.tile(p, (180, 1)), D, 200.0); t = np.where(tri >= 0, t, 200.0)
                    with np.errstate(divide="ignore", invalid="ignore"):
                        edge = np.minimum(np.where(D[:, 0] > 0, (hi[0] - p[0]) / D[:, 0], (lo[0] - p[0]) / D[:, 0]), np.where(D[:, 2] > 0, (hi[1] - p[2]) / D[:, 2], (lo[1] - p[2]) / D[:, 2]))
                    t = np.minimum(t, np.nan_to_num(edge, nan=200.0, posinf=200.0)); dist.append(np.median(t)); k = int(np.argmax(t))
                    if t[k] > longest[0]:
                        longest = (float(t[k]), n, p.round(1).tolist(), (p + D[k] * t[k]).round(1).tolist())
                    over += int((t > 40).sum())
        # is the floor really there? (a hole's shape can eat more than its hole, and gliding bots do not notice)
        gone = []
        if bvh is not None:
            for sp in self.spaces.values():
                for L, cells in sp.cells.items():
                    if (L, sp.key) in self.voids:
                        continue
                    for i, j in cells:
                        P = np.array([(self.gx + (i + u) * self.cell, self.levels[L] + 0.6, self.gz + (j + v) * self.cell) for u in (0.12, 0.5, 0.88) for v in (0.12, 0.5, 0.88)])
                        P = np.array([p for p in P if not any(h["level"] == L and abs(p[0] - h["x"]) < h["rx"] * 1.45 + 0.1 and abs(p[2] - h["z"]) < h["rz"] * 1.45 + 0.1 for h in self.holes)]).reshape(-1, 3)
                        if len(P) and (bvh.intersect(P, np.tile([0, -1.0, 0], (len(P), 1)), 0.75)[1] < 0).any():
                            gone.append("%s (%.1f, %.1f)" % (sp.title, self.gx + (i + 0.5) * self.cell, self.gz + (j + 0.5) * self.cell))
        # how far to another floor
        ways = {L: [] for L in range(len(self.levels))}
        for h in self.holes:
            if h["walk"]:
                ways[h["level"]].append((h["x"], h["z"]))
        for k in self.links:
            ways[k["la"]].append(k["pa"]); ways[k["lb"]].append(k["pb"])
        for L in ways:
            D = {}; q = []
            for (x, z) in ways[L]:
                c = self.cell_of(x, z); D[c] = 0.0; q.append(c)
            while q:
                i, j = q.pop(0)
                for ax, ii, jj, ni, nj in (("x", i, j, i - 1, j), ("x", i + 1, j, i + 1, j), ("z", j, i, i, j - 1), ("z", j + 1, i, i, j + 1)):
                    if (ni, nj) in D or self.at(L, ni, nj) is None:
                        continue
                    e = self.wall_at.get((L, ax, ii, jj))
                    if e is not None:
                        u = (self.gz if ax == "x" else self.gx) + (jj + 0.5) * self.cell; pos = (self.gx if ax == "x" else self.gz) + ii * self.cell
                        if not any(o["walk"] and o["level"] == L and o["axis"] == ax and abs((o["x"] if ax == "x" else o["z"]) - pos) < 1e-3 and abs((o["z"] if ax == "x" else o["x"]) - u) < o["w"] / 2 for o in self.openings):
                            continue
                    D[(ni, nj)] = D[(i, j)] + self.cell; q.append((ni, nj))
            for sp in self.spaces.values():
                for c in sp.cells.get(L, []):
                    span[sp.key] = max(span.get(sp.key, 0), D.get(c, 99))
        for sp in rooms:
            x0, x1, z0, z1, y = self.rect(sp.key); mine = [e for e in W if sp.node in e[:2]]; ways_ = len(mine); to = sorted({(e[1] if e[0] == sp.node else e[0]) for e in mine}); s_ = span.get(sp.key, 99); why = []
            if ways_ < 2:
                why.append("dead end")
            if hop.get(sp.node, 99) > 2:
                why.append("%d doors from the anchor" % hop.get(sp.node, 99))
            if s_ / 7.0 > 5:
                why.append("other floor %.0f m away" % s_)
            if bvh is not None and len(seen[sp.key]) < 2:
                why.append("sees only %s" % (sorted(seen[sp.key]) or "itself"))
            if why:
                bad.append("%s: %s" % (sp.title, ", ".join(why)))
            size = "%.1fx%.1f" % (x1 - x0, z1 - z0) + ("*" if len(sp.cells[sp.level]) * self.cell ** 2 < (x1 - x0) * (z1 - z0) - 0.1 else "")
            rows.append("%5.1f  %-30s %-10s %4d %5d %6.1f %5.1f %5s  %-8s %-34s %s" % (y, sp.title, size, ways_, hop.get(sp.node, 99), s_, s_ / 7.0, len(seen[sp.key]) if bvh is not None else "-", sp.light, sp.hero[:34], ", ".join(to)))
        # windows and doors between neighbors, loops, corridors, colors
        pairs, through = {}, set()
        for w in self.walls:
            a, b = w["e"][0], w["e"][1]
            if a and b and self.spaces[a].kind in INDOOR and self.spaces[b].kind in INDOOR:
                pairs[tuple(sorted((a, b)))] = 1
                if any(o["see"] for o in w["holes"]):
                    through.add(tuple(sorted((a, b))))
        und = {tuple(sorted(e[:2])) for e in W if e[0] in inside and e[1] in inside}; loops = len(und) - len(inside) + 1; need = 0.4 * len(rooms); hall = []
        for sp in self.spaces.values():
            if sp.kind != "hall" and not (sp.kind == "anchor" and "ring" in sp.key):
                continue
            for L, cells in sp.cells.items():
                have = set(cells); D = {}; q = []
                for (i, j) in cells:
                    touch = False
                    for ax, ii, jj, ni, nj in (("x", i, j, i - 1, j), ("x", i + 1, j, i + 1, j), ("z", j, i, i, j - 1), ("z", j + 1, i, i, j + 1)):
                        k = self.at(L, ni, nj)
                        if k is not None and k != sp.key and (L, ax, ii, jj) not in self.wall_at:
                            touch = True
                        u = (self.gz if ax == "x" else self.gx) + (jj + 0.5) * self.cell; pos = (self.gx if ax == "x" else self.gz) + ii * self.cell
                        touch |= any(o["level"] == L and o["axis"] == ax and abs((o["x"] if ax == "x" else o["z"]) - pos) < 1e-3 and abs((o["z"] if ax == "x" else o["x"]) - u) < o["w"] / 2 + 0.01 for o in self.openings)
                    if touch:
                        D[(i, j)] = 0; q.append((i, j))
                while q:
                    i, j = q.pop(0)
                    for c in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
                        if c in have and c not in D:
                            D[c] = D[(i, j)] + 1; q.append(c)
                run = lambda i, j, di, dj: 1 + sum(1 for sg in (1, -1) for n in range(1, 40) if all((i + sg * di * m, j + sg * dj * m) in have for m in range(1, n + 1)))    # noqa: E731
                slim_ = [c for c in cells if min(run(*c, 1, 0), run(*c, 0, 1)) <= 2]                               # only where it is a corridor, not a hall
                hall.append((sp.title, L, 2 * self.cell * max([D.get(c, 9) for c in slim_] + [0]) + self.cell))
        clash = []
        for L in range(len(self.levels)):
            rs = [sp for sp in rooms if sp.level == L]
            for p in range(len(rs)):
                for r in range(p):
                    if np.linalg.norm(rgb(rs[p].light) - rgb(rs[r].light)) < 0.14:
                        clash.append("%s / %s" % (rs[p].title, rs[r].title))
        heroes = [sp.title for sp in rooms if not sp.hero]; sizes = [round((self.rect(sp.key)[1] - self.rect(sp.key)[0]) * (self.rect(sp.key)[3] - self.rect(sp.key)[2])) for sp in rooms]
        tests = [("one anchor", len(anchor) == 1, "%s" % anchor), ("every room at most 2 doors from it", max(hop.get(sp.node, 99) for sp in rooms) <= 2, "farthest %d" % max(hop.get(sp.node, 99) for sp in rooms)),
                 ("no dead ends (2 ways out or more)", not any("dead end" in b for b in bad), "fewest %d, mean %.1f" % (min(sum(sp.node in e[:2] for e in W) for sp in rooms), np.mean([sum(sp.node in e[:2] for e in W) for sp in rooms]))),
                 ("corridors: 18 m at most between openings", max([h[2] for h in hall] + [0]) <= 18, "longest %.1f m (%s)" % (max(hall, key=lambda h: h[2])[2], max(hall, key=lambda h: h[2])[0]) if hall else "none"), ("one hero prop per room", not heroes, "missing: %s" % heroes if heroes else "all %d" % len(rooms)), ("own light color per floor", not clash, "; ".join(clash) or "all different"),
                 ("a third of the shared walls open", len(through) >= len(pairs) / 3, "%d of %d (%.0f%%)" % (len(through), len(pairs), 100 * len(through) / max(len(pairs), 1))),
                 ("loops at least 40% of rooms", loops >= need, "%d loops, %d rooms, need %.1f" % (loops, len(rooms), need)), ("18 to 26 rooms", 18 <= len(rooms) <= 26, "%d rooms, %.0f to %.0f m2" % (len(rooms), min(sizes), max(sizes))), ("another floor within 5 s of every room", max(span.get(sp.key, 99) for sp in rooms) / 7 <= 5, "worst %.1f s at 7 m/s" % (max(span.get(sp.key, 99) for sp in rooms) / 7))]
        if bvh is not None:
            tests += [("every floor is there", not gone, "all cells" if not gone else "%d cells without a floor: %s" % (len(gone), ", ".join(gone[:6]))), ("from the middle of a room you see 2 others", not any("sees only" in b for b in bad), "fewest %d" % min(len(v) for v in seen.values())), ("no sight line over 40 m", longest[0] <= 40, "longest %.1f m (%s %s -> %s), median view %.1f m, %d lines over 40 m" % (*longest, float(np.median(dist)), over))]
        text = ["NOT A MAZE: %s" % self.title, "", "%5s  %-30s %-10s %4s %5s %6s %5s %5s  %-8s %-34s %s" % ("y", "room", "size m", "ways", "doors", "floor m", "s", "sees", "light", "hero", "leads to")] + rows + ["", "ways = doors, holes and open sides; doors = how many to the anchor; floor = walk to the nearest way to another floor; sees = other spaces visible from the middle; * = not a rectangle", ""]
        text += ["%-4s  %-46s %s" % ("PASS" if ok else "FAIL", n, d) for n, ok, d in tests] + ([""] + ["  look at: " + b for b in bad] if bad else []); ok = all(t[1] for t in tests); text = "\n".join(text) + "\n"
        if out:
            os.makedirs(os.path.dirname(out), exist_ok=True); open(out, "w").write(text)
        return ok, text

    # ------------------------------------------------------------------------------------------- where the bots can go (same rule as R26BotNav)
    def nav(self, start, tris=None, verbose=True):
        """Cells a bot may stand in (a 0.6 m ball fits) and links it may take (a 0.45 m ball passes). Lists spaces and openings it cannot use."""
        T = np.asarray(self.solid_tris() if tris is None else tris, float); lo, hi = T.min(1), T.max(1); c = self.cell; ny = int(round((self.levels[-1] + self.pitch + 5 - self.levels[0]) / c)); y0 = self.levels[0]; free = {}
        P = lambda k: np.array([self.gx + (k[0] + 0.5) * c, y0 + (k[1] + 0.5) * c, self.gz + (k[2] + 0.5) * c])                # noqa: E731

        def near(a, b, r):
            k = ((lo <= np.maximum(a, b) + r) & (hi >= np.minimum(a, b) - r)).all(1); return T[k]
        for i in range(self.nx):
            for j in range(self.nz):
                for h in range(ny):
                    if self.at(min(h // 2, len(self.levels) - 1), i, j) is None:
                        continue
                    p = P((i, h, j)); t = near(p, p, 0.6); free[(i, h, j)] = not len(t) or point_tri(p, t).min() > 0.6
        comp = {}; q = [min((k for k in free if free[k]), key=lambda k: np.linalg.norm(P(k) - np.asarray(start) - [0, 1.2, 0]))]; comp[q[0]] = 1; link = {}
        while q:
            k = q.pop()
            for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                m = (k[0] + d[0], k[1] + d[1], k[2] + d[2])
                if not free.get(m) or m in comp:
                    continue
                a, b = P(k), P(m); t = near(a, b, 0.45); ok = not len(t) or all(point_tri(a + (b - a) * f, t).min() > 0.45 for f in np.linspace(0, 1, 13)); link[(k, m)] = ok
                if ok:
                    comp[m] = 1; q.append(m)
        bad = []; self.nav_cells = {k: k in comp for k in free if free[k]}
        for sp in self.spaces.values():
            for L, cells in sp.cells.items():
                if (L, sp.key) in self.voids:
                    continue
                n = sum((i, 2 * L, j) in comp for i, j in cells); m = sum((i, 2 * L + 1, j) in comp for i, j in cells)
                if n < 0.6 * len(cells):
                    bad.append("%s (floor %d): bots reach %d of %d cells near the floor, %d above" % (sp.title, L, n, len(cells), m))
        for o in self.openings:
            if o["walk"]:
                half = c / 2; h = int(math.floor((self.levels[o["level"]] - y0) / c + (0 if o["sill"] < 1.2 else 1) + 1e-6)); span_ = np.arange(-math.floor(o["w"] / 2 / c + 0.45), math.floor(o["w"] / 2 / c + 0.45) + 1) * c; ok = False
                for du in list(span_) + [d + half for d in span_] + [d - half for d in span_]:
                    x, z = (o["x"], o["z"] + du) if o["axis"] == "x" else (o["x"] + du, o["z"]); e = np.array([0.01, 0]) if o["axis"] == "x" else np.array([0, 0.01]); A, B_ = self.cell_of(x - e[0], z - e[1]), self.cell_of(x + e[0], z + e[1]); ka, kb = (A[0], h, A[1]), (B_[0], h, B_[1])
                    if ka in comp and kb in comp:
                        a, b = P(ka), P(kb); t = near(a, b, 0.45); ok |= not len(t) or all(point_tri(a + (b - a) * f, t).min() > 0.45 for f in np.linspace(0, 1, 13))
                if not ok:
                    bad.append("%s on floor %d at (%.2f, %.2f) %s: no bot can pass" % (o["kind"], o["level"], o["x"], o["z"], o["name"]))
        if verbose:
            print("  bot cells: %d free, %d reached; %d remarks" % (sum(free.values()), len(comp), len(bad)))
            for b in bad:
                print("     " + b)
        return bad

    # ------------------------------------------------------------------------------------------- the plan drawing
    def draw_plan(self, path, cols=2):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle, Ellipse
        n = len(self.levels); rows = int(math.ceil(n / cols)); W, H = self.nx * self.cell, self.nz * self.cell
        fig, axs = plt.subplots(rows, cols, figsize=(11 * cols, 11 * cols * (H + 4) / (W + 3) * rows / cols), squeeze=False); fig.patch.set_facecolor("#14141a")
        for L in range(n):
            ax = axs[rows - 1 - L // cols][L % cols]; ax.set_facecolor("#14141a"); ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(self.gx - 1.5, self.gx + W + 1.5); ax.set_ylim(self.gz - 1.5, self.gz + H + 2.5)
            ax.text(self.gx, self.gz + H + 0.9, "%s   y = %g m" % (getattr(self, "floor_names", {}).get(L, "FLOOR %d" % L), self.levels[L]), color="white", fontsize=21, weight="bold")
            for i in range(self.nx):
                for j in range(self.nz):
                    k = self.at(L, i, j); p = (self.gx + i * self.cell, self.gz + j * self.cell)
                    if k is None:
                        if self.lookups[L][self.nz - 1 - j][i] == "#":
                            ax.add_patch(Rectangle(p, self.cell, self.cell, fc="#2a2a33", ec="none"))
                        continue
                    sp = self.spaces[k]; c = rgb(sp.light); v = (L, k) in self.voids; m = {"room": 0.42, "hall": 0.24, "anchor": 0.17, "nook": 0.32}.get(sp.kind, 0.10); ax.add_patch(Rectangle(p, self.cell, self.cell, fc=tuple(np.clip(c * m + 0.06, 0, 1)) if not v else "#08080c", ec=(1, 1, 1, 0.045), lw=0.6, hatch="//" if v else None))
            for w in self.walls:
                if w["level"] == L:
                    t = w["e"][2]; seg = [(w["u0"], w["u1"])]
                    for o in sorted(w["holes"], key=lambda o: o["x"] + o["z"]):
                        uc = o["z"] if w["ax"] == "x" else o["x"]; new = []
                        for a, b in seg:
                            new += [(a, min(b, uc - o["w"] / 2)), (max(a, uc + o["w"] / 2), b)]
                        seg = [q for q in new if q[1] - q[0] > 0.01]; col = {"door": "#ffd23c", "arch": "#ffffff", "breach": "#ff6a3c", "window": "#54b8ff", "grille": "#54b8ff"}[o["kind"]]; a, b = uc - o["w"] / 2, uc + o["w"] / 2
                        ax.plot(*((([w["pos"]] * 2, [a, b])) if w["ax"] == "x" else ([a, b], [w["pos"]] * 2)), color=col, lw=5 if o["walk"] else 2.5, solid_capstyle="butt")
                    for a, b in seg:
                        ax.add_patch(Rectangle((w["pos"] - t / 2, a), t, b - a, fc="#e9e4da") if w["ax"] == "x" else Rectangle((a, w["pos"] - t / 2), b - a, t, fc="#e9e4da"))
            for h in self.holes:
                if h["level"] in (L, L + 1):
                    down = h["level"] == L; a = dict(fc="#000000" if down else "none", ec="#ff6a3c" if down else "#9aa0ff", lw=2, ls="-" if down else ":")
                    ax.add_patch(Rectangle((h["x"] - h["rx"], h["z"] - h["rz"]), 2 * h["rx"], 2 * h["rz"], **a) if h["kind"] == "rect" else Ellipse((h["x"], h["z"]), 2 * h["rx"], 2 * h["rz"], **a)); ax.text(h["x"], h["z"], "down" if down else "up", color="#ff9a6c" if down else "#b9beff", ha="center", va="center", fontsize=10)
            for k in self.links:
                if L in (k["la"], k["lb"]):
                    a, b = (k["pa"], k["pb"]) if L == k["la"] else (k["pb"], k["pa"]); up = k["lb"] > k["la"] if L == k["la"] else k["la"] > k["lb"]
                    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color="#7dff9a", lw=2.5, alpha=0.9 if up else 0.4)); ax.text((a[0] + b[0]) / 2 + 0.5, (a[1] + b[1]) / 2, "%s %s" % (k["kind"], "up" if up else "down"), color="#7dff9a", fontsize=10, rotation=0 if k["kind"] == "pad" else 90, va="center")
            for sp in self.spaces.values():
                if L in sp.cells and (L, sp.key) not in self.voids and (sp.kind in ("room", "nook") or sp.kind == "hall" or L == sp.level):
                    c = np.array(sp.cells[L], float).mean(0) + 0.5; words = sp.title.split(); lab = sp.title if len(sp.title) < 15 else "\n".join([" ".join(words[:(len(words) + 1) // 2]), " ".join(words[(len(words) + 1) // 2:])])
                    ax.text(self.gx + c[0] * self.cell, self.gz + c[1] * self.cell + 0.9, lab, color="white", ha="center", va="center", fontsize=12.5 if sp.kind == "room" else 10.5, weight="bold" if sp.kind == "room" else "normal"); 
                    if sp.kind == "room":
                        ax.text(self.gx + c[0] * self.cell, self.gz + c[1] * self.cell - 0.9, sp.hero, color=tuple(np.clip(rgb(sp.light) * 0.6 + 0.4, 0, 1)), ha="center", va="center", fontsize=8.5, style="italic")
            y = self.levels[L]; here = lambda p: y - 0.6 < p[1] < y + self.pitch - 0.6                                # noqa: E731
            for t, ps in sorted(self.s.teams.items()):
                for q in ps:
                    if here(q["position"]):
                        ax.plot(q["position"][0], q["position"][2], marker=(3, 0, -q["yaw"]), color=["#3f8cff", "#ff4b4b", "#3fd07a", "#ffc23f"][(t - 1) % 4], ms=10)
            for q in self.s.ffa:
                if here(q["position"]):
                    ax.plot(q["position"][0], q["position"][2], marker=(3, 0, -q["yaw"]), color="white", ms=8, mfc="none", mew=1.5)
            for q in self.s.caches:
                if here(q["position"]):
                    ax.plot(q["position"][0], q["position"][2], "s", color="#ffd23c", ms=5)
            for q in self.s.stations:
                if here(q["position"]):
                    ax.plot(q["position"][0], q["position"][2], "P", color="#3dffa0", ms=10)
            for q in self.s.pads:
                if here(q["position"]):
                    ax.plot(q["position"][0], q["position"][2], "o", color="#ffb03d", ms=13, mfc="none", mew=3)
        fig.text(0.01, 0.004, "white walls  |  yellow door  |  orange kicked-in hole  |  white line arch  |  blue window or grille  |  dotted: hole above  |  triangles: starts (colored = teams, hollow = everyone)  |  square: guns  |  plus: health  |  ring: jump pad", color="#c8c8d0", fontsize=12)
        fig.tight_layout(rect=(0, 0.015, 1, 1)); os.makedirs(os.path.dirname(path), exist_ok=True); fig.savefig(path, dpi=80, facecolor=fig.get_facecolor()); fig.savefig(os.path.splitext(path)[0] + ".pdf", facecolor=fig.get_facecolor()); plt.close(fig)

    # ------------------------------------------------------------------------------------------- light
    def env_light(self, N):
        ny = N[:, 1:2]; sk, eq, gr = (np.array(self.amb[k]) for k in ("sky", "equator", "ground")); a = np.where(ny >= 0, eq * (1 - ny) + sk * ny, eq * (1 + ny) - gr * ny)
        return a + self.sun_i * np.asarray(self.sun_c) * np.clip(N @ self.sun_dir, 0, 1)[:, None]

    def lit_items(self):
        dark = {self.mat[k].name for k in self.unlit if k in self.mat}; return [it for it in self.s.items if it.visible and self.s.mats[it.mat].name not in dark]

    def sample_points(self, it):
        h = self.home.get(id(it)); return it.mesh.P.astype(float) if h is None else self.nudge(it.mesh.P, *h)

    def bake_light(self):
        t0 = time.time(); lit = self.lit_items(); bake = Bake(self, lit); bake.solve(); print("  bake: %d triangles, %d lamps, bounces %.1f s" % (len(bake.T), len(self.lamps), time.time() - t0)); shell = [it for it in lit if id(it) in self.shell]; n0 = sum(it.mesh.nt for it in lit)
        for it in shell:
            if it.collide and it.collider is None:
                it.collider = it.mesh.copy()
        self.refine(shell, bake, self.tri_budget - sum(it.mesh.nt for it in self.s.items if it.visible), 1 if self.fast else 3); print("  bake: refined %d -> %d triangles, %.1f s" % (n0, sum(it.mesh.nt for it in lit), time.time() - t0))
        P = np.concatenate([self.sample_points(it) for it in lit]); N = np.concatenate([it.mesh.N for it in lit]).astype(float); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        key = np.concatenate([np.round(P * 12), np.round(N * 3)], 1).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); p, n = P[idx], N[idx]
        D = bake.direct(p, n); g = bake.gather(p, n, 24 if self.fast else 64, 1); E = self.gain[0] * D + self.gain[1] * g + self.floor_light
        E = self.grade(E); V = (E / self.env_light(n))[inv]; at = 0                    # soft shoulder: lamps never bleach the paint
        for it in lit:
            k = it.mesh.nv; it.mesh.C[:, :3] = (it.mesh.C[:, :3] * V[at:at + k]).astype(np.float32); at += k
        print("  bake: %d light samples, %.1f s in all" % (len(idx), time.time() - t0))

    def grade(self, E):
        """From light to paint. Strong colored lamps lose part of their color (a wallpaper under a green lamp is still a wallpaper),
        shadows get a little deeper, and a soft shoulder keeps lit walls below bleaching."""
        L = (E @ np.array([0.30, 0.55, 0.15]))[:, None]; E = L + (E - L) * self.chroma; seen = 0.35 * L + 0.65 * E.max(1, keepdims=True); k = np.clip(seen / 0.55, 0.02, 1.0) ** self.contrast; E = np.maximum(E, 0.0) * k; top, soft = self.shoulder
        m = np.maximum(E.max(1, keepdims=True), 1e-6); return E * np.where(m > top, (top + soft * (1 - np.exp(-(m - top) / soft))) / m, 1.0)      # all three channels together, so the hue stays

    def refine(self, items, bake, budget, rounds=3, smallest=0.62):
        """Crisp shadow edges where they are missed most, for at most `budget` extra triangles over all shell items together."""
        for q in range(rounds):
            E = [self._edge_errors(it, bake, smallest * 2 if q == 0 else smallest) for it in items]; every = np.sort(np.concatenate([e[2] for e in E]))[::-1]; n = int(max(budget, 0) / 2 / (rounds - q)); tol = max(0.05, float(every[min(n, len(every) - 1)]))
            for it, (u, inv, err) in zip(items, E):
                if (err > tol).any():
                    k = it.mesh.nt; it.mesh = split_edges(it.mesh, u, inv, err > tol); budget -= it.mesh.nt - k
            print("    refine round %d: error above %.2f split, %d triangles left" % (q + 1, tol, budget))

    def _edge_errors(self, it, bake, min_len):
        m = it.mesh; P, N, I = m.P.astype(float), m.N.astype(float), m.I.astype(np.int64); e = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True)
        a, b = u[:, 0], u[:, 1]; L = np.linalg.norm(P[a] - P[b], axis=1); err = np.zeros(len(u)); c = np.flatnonzero(L > min_len)
        if len(c):
            h = self.home.get(id(it)); at = (lambda q: q) if h is None else (lambda q: self.nudge(q, *h)); E = bake.direct(at(P), N); Nm = (N[a] + N[b])[c]; Nm /= np.maximum(np.linalg.norm(Nm, axis=1, keepdims=True), 1e-9); Em = bake.direct(at((P[a] + P[b])[c] / 2), Nm)
            err[c] = np.abs(np.minimum(Em, 1.2) - np.minimum((E[a] + E[b])[c] / 2, 1.2)).max(1) * np.minimum(L[c], 2.0)
        return u, inv.reshape(-1).reshape(3, -1).T, err

    # ------------------------------------------------------------------------------------------- tidying
    def tidy(self):
        """Drop faces pressed flat against something solid (nobody can see them) and share corners where nothing is shaded."""
        from mapforge.raycast import BVH
        names = lambda ks: {self.mat[k].name for k in ks if k in self.mat}                                         # noqa: E731
        vis = [it for it in self.s.items if it.visible]; soft = names(self.unlit | {"decal"} | self.two_sided); solid = [it for it in vis if self.s.mats[it.mat].name not in soft]; plain = names({"glow", "beam"})
        bvh = BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in solid]).astype(np.float32)); n0 = n1 = 0
        for it in vis:
            m = it.mesh; nm = self.s.mats[it.mat].name; n0 += m.nt
            if nm in plain:
                k = np.concatenate([np.round(m.P * 500), np.round(m.C * 64)], 1).astype(np.int64); _, idx, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); r = mf.Mesh(m.P[idx], inv.reshape(-1)[m.I], np.tile([0, 1.0, 0], (len(idx), 1)), m.UV[idx]); r.C[:] = m.C[idx]; it.mesh = r
            else:
                if nm not in soft and id(it) not in self.shell:
                    T = m.P[m.I].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1, keepdims=True); n /= np.maximum(a, 1e-12); hid = a[:, 0] > 1e-9
                    for w in ((1 / 3, 1 / 3, 1 / 3), (0.90, 0.05, 0.05), (0.05, 0.90, 0.05), (0.05, 0.05, 0.90)):
                        p = (T * np.array(w)[None, :, None]).sum(1); t, tri, _, _ = bvh.intersect(p + n * 0.004, n, 0.07); hid &= tri >= 0
                    hid |= a[:, 0] <= 1e-9
                    if hid.any():
                        if it.collide and it.collider is None:
                            it.collider = m
                        it.mesh = m = m.select(~hid)
                k = np.concatenate([np.round(m.P * 1000), np.round(m.N * 50), np.round(m.UV * 2000), np.round(m.C * 128)], 1).astype(np.int64); _, idx, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
                if len(idx) < m.nv:
                    r = mf.Mesh(m.P[idx], inv.reshape(-1)[m.I], m.N[idx], m.UV[idx]); r.C[:] = m.C[idx]; r.tags = m.tags; it.collider = it.collider or (m if it.collide else None); it.mesh = r
            n1 += it.mesh.nt
        print("  tidy: %d -> %d triangles, %d vertices" % (n0, n1, sum(it.mesh.nv for it in vis))); self.report()

    def report(self):
        a, b, t = {}, {}, {}
        for it in self.s.items:
            n = self.s.mats[it.mat].name
            if it.visible:
                a[n] = a.get(n, 0) + it.mesh.nv; t[n] = t.get(n, 0) + it.mesh.nt
            if it.collide:
                b[n] = b.get(n, 0) + (it.collider or it.mesh).nt
        show = lambda d: ", ".join("%s %d" % q for q in sorted(d.items(), key=lambda q: -q[1])[:14])                # noqa: E731
        print("  triangles:", show(t)); print("  collision triangles:", show(b))

    def lean_colliders(self):
        """The physics mesh needs no normals or texture coordinates: corners at the same place become one vertex."""
        n0 = n1 = 0
        for it in self.s.items:
            if it.collide and it.collide != "box":
                m = (it.collider or it.mesh).copy(); n0 += m.nv; m.weld(1e-3); n1 += m.nv; it.collider = m
        print("  collision: %d -> %d vertices" % (n0, n1))

    def overlaps(self):
        """Pairs of faces in the same plane that face the same way (they would flicker): a ray onto a face must hit that face, nothing else."""
        from mapforge.raycast import BVH
        vis = [it for it in self.s.items if it.visible and self.s.mats[it.mat].name != self.mat["beam"].name]; T = np.concatenate([it.mesh.P[it.mesh.I] for it in vis]).astype(float); own = np.concatenate([np.full(it.mesh.nt, k) for k, it in enumerate(vis)])
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); n /= np.maximum(a, 1e-12)[:, None]; bvh = BVH(T.astype(np.float32)); A, B_ = [], []
        for w in ((1 / 3, 1 / 3, 1 / 3), (0.8, 0.1, 0.1), (0.1, 0.8, 0.1), (0.1, 0.1, 0.8), (0.45, 0.45, 0.1), (0.1, 0.45, 0.45), (0.45, 0.1, 0.45)):
            p = (T * np.array(w)[None, :, None]).sum(1); t, tri, _, _ = bvh.intersect(p + n * 0.02, -n, 0.05); tri = np.asarray(tri); bad = np.flatnonzero((tri >= 0) & (tri != np.arange(len(T))) & (np.abs(t - 0.02) < 0.004) & (a > 0.004))
            bad = bad[(n[bad] * n[tri[bad]]).sum(1) > 0.99]; A.append(bad); B_.append(tri[bad])
        return vis, own, T, n, a / 2, np.concatenate(A), np.concatenate(B_)

    def settle(self, step=0.008, rounds=4):
        """Wherever two plates or boxes share a plane, sink the smaller one a little, so no wall flickers in the headset."""
        def pieces(I, m):                                                    # connected parts of an index list, by spreading the smallest label
            lab = np.arange(m)
            while True:
                new = lab.copy(); low = lab[I].min(1)
                for c in range(3):
                    np.minimum.at(new, I[:, c], low)
                new = new[new]
                if (new == lab).all():
                    return lab
                lab = new
        for q in range(rounds + 1):
            vis, own, T, n, area, A, B_ = self.overlaps(); print("  %s: %d faces share a plane, %.1f m2" % ("overlaps" if q == 0 else "after round %d" % q, len(np.unique(A)), area[np.unique(A)].sum()))
            if q == rounds or not len(A):
                for k in np.unique(A)[np.argsort(-area[np.unique(A)])][:8]:
                    print("     still shared: %s near %s facing %s, %.2f m2" % (self.s.mats[vis[own[k]].mat].name, np.round(T[k].mean(0), 1).tolist(), np.round(n[k], 1).tolist(), area[k]))
                return
            part, base, at = np.zeros(len(T), int), 0, 0
            for it in vis:                                                   # loose pieces of every item (a box, a plate)
                _, w = np.unique(np.round(it.mesh.P * 500).astype(np.int64), axis=0, return_inverse=True); I = w.reshape(-1)[it.mesh.I]; m = int(I.max()) + 1; lab = pieces(I, m); part[at:at + len(I)] = base + lab[I[:, 0]]; base += m; at += len(I)
            d = (T[:, 0] * n).sum(1); key = np.stack([part, *np.round(n * 50).astype(int).T, np.round(d * 100).astype(int)], 1); _, plane = np.unique(key, axis=0, return_inverse=True); plane = plane.reshape(-1); size = np.bincount(plane, area); sink = set()
            for i, j in zip(plane[A], plane[B_]):
                if i != j and i not in sink and j not in sink:
                    sink.add(i if (size[i], i) < (size[j], j) else j)
            off = np.isin(plane, list(sink)); at = 0
            for it in vis:
                k = it.mesh.nt; o = off[at:at + k]
                if o.any():
                    v = it.mesh.I[o].ravel(); mv = np.zeros_like(it.mesh.P); mv[v] = np.repeat(n[at:at + k][o], 3, 0) * step; it.mesh.P = (it.mesh.P - mv).astype(np.float32)
                at += k

    # ------------------------------------------------------------------------------------------- game markers
    def jump_pad(self, pos, vel, note, radius=0.95):
        """vel: launch velocity (m/s). Bodies start 1 m above the pad."""
        v = np.asarray(vel, float); sp = float(np.linalg.norm(v)); n = v / sp; c = np.asarray(pos, float) + [0, 0.10 + (radius + 0.25) * math.sqrt(max(0.0, 1 - n[1] ** 2)), 0]; self.s.jump_pad(tuple(c), normal=tuple(n), speed=sp, radius=radius, model=False); self.pads.append(dict(note=note, pos=c, vel=v)); self.keep.append((*pos, radius + 0.6))
        M = frame(c, n, (0, 0, 1) if abs(n[1]) > 0.9 else (0, 1, 0)); up = np.eye(4); up[:3, :3] = rot_x(90)[:3, :3]; M = M @ up      # a steel drum lid with two rings of light: no material of its own
        self.T("steel", mf.cylinder(radius + 0.20, 0.14, 18).move(0, -0.12, 0).transform(M), (0.8, 0.8, 0.85), "mesh"); a = np.arange(19) * 2 * np.pi / 18
        for r0, r1 in ((radius * 0.80, radius), (radius * 0.34, radius * 0.52)):
            P_ = np.concatenate([np.stack([q * np.cos(a), 0 * a + 0.032, q * np.sin(a)], 1) for q in (r0, r1)]); m = mf.Mesh(P_, np.array([t for i in range(18) for t in ((i, i + 1, i + 20), (i, i + 20, i + 19))]), None, np.zeros((38, 2))); self.glow(m.transform(M), "#ffb03d", 1.1)

    @staticmethod
    def throw(p0, p1, apex):
        """Launch velocity from p0 to p1 with its highest point at height `apex`."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); vy = math.sqrt(2 * G * (apex - p0[1])); t = vy / G + math.sqrt(max(2 * (apex - p1[1]) / G, 0)); return np.array([(p1[0] - p0[0]) / t, vy, (p1[2] - p0[2]) / t])

    def simulate_pads(self):
        """Fly every pad in Speed physics (g = 9.8, quadratic drag on the way down) against the built collision, body 0.45 m wide."""
        from mapforge.mapdata import MapData
        bvh = MapData(self.out).collision_bvh(); rep = []
        for i, (row, meta) in enumerate(zip(json.load(open(os.path.join(self.out, "gameplay.json")))["jumpPads"], self.pads)):
            p = np.asarray(row["position"], float) + [0, 1.0, 0]; v = np.asarray(row["normal"], float) * row["speed"]; apex, land, dt, brush = p[1], None, 1 / 60.0, ""
            for _ in range(int(12 / dt)):
                a = np.array([0, -G, 0]) - (G / 70.0 ** 2 * np.linalg.norm(v) * v if v[1] < 0 else 0); nv = v + a * dt; np_ = p + (v + nv) / 2 * dt; seg = np_ - p; L = float(np.linalg.norm(seg)); d = seg / max(L, 1e-9); tt, tri, _, _ = bvh.intersect([p], [d], L)
                if tri[0] >= 0:
                    land = p + d * tt[0]; break
                if not brush and _ > 6:
                    side = unit(np.cross(d, [0.0, 0.02, 1.0])); up = np.cross(side, d); O = np.array([p + 0.45 * (side * math.cos(t) + up * math.sin(t)) for t in np.arange(8) * math.pi / 4]); t2, k2, _, _ = bvh.intersect(O, np.tile(d, (8, 1)), L)
                    if (k2 >= 0).any() and v[1] > 0:
                        brush = "  [brushes something at y=%.1f on the way up]" % p[1]
                p, v = np_, nv; apex = max(apex, p[1])
            rep.append("pad %2d %-34s v=%4.1f m/s  apex y=%5.1f  -> %s" % (i, meta["note"], row["speed"], apex - 1, "lands at (%.1f, %.1f, %.1f)%s" % (*land, "  [still rising]" if v[1] > 0 else "") if land is not None else "NO LANDING") + brush)
        return rep

    def heal_pad(self, pos, color="#3dffa0", radius=0.8):
        """A health station: a dark plate and a thin ring of light (the game draws the floating ring above it)."""
        self.s.health_station(tuple(pos), radius=1.1, model=False); x, y, z = pos; a = np.arange(17) * 2 * np.pi / 16; self.T("steel", mf.cylinder(radius, 0.05, 16).move(x, y - 0.03, z), (0.5, 0.55, 0.55)); self.keep.append((x, y, z, 1.3))
        P_ = np.concatenate([np.stack([x + q * np.cos(a), 0 * a + y + 0.026, z + q * np.sin(a)], 1) for q in (radius * 0.74, radius * 0.88)]); self.glow(mf.Mesh(P_, np.array([t for i in range(16) for t in ((i, i + 18, i + 1), (i, i + 17, i + 18))]), np.tile([0, 1.0, 0], (34, 1)), np.zeros((34, 2))), color, 0.9)
        for w, d in ((0.62, 0.20), (0.20, 0.62)):
            self.quad("glow", (x, y + 0.028 + (0.001 if w < d else 0), z), (0, 1, 0), w, d, (0, 0, 1), tint=rgb(color) * 0.9)

    def stand_points(self, keys, bvh, step=1.25, wide=0.75):
        """Places in these spaces where a player can stand, each with the direction of the best doorway in view.
        Returns rows (x, y, z, yaw, key, how far the doorway is, how much stands within 6 m of the eyes)."""
        a = np.linspace(0, 2 * math.pi, 17)[:-1]; ring = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); out = []
        for key in keys:
            sp = self.spaces[key]
            for L, cells in sp.cells.items():
                if (L, key) in self.voids:
                    continue
                y = self.levels[L]; pts = {(round(self.gx + (i + 0.5) * self.cell + dx, 3), round(self.gz + (j + 0.5) * self.cell + dz, 3)) for i, j in cells for dx in np.arange(-step, step + 0.01, step) for dz in np.arange(-step, step + 0.01, step)}
                doors = [o for o in self.openings if o["level"] == L and key in (o["a"], o["b"]) and o["walk"]]
                for x, z in sorted(pts):
                    if any(math.hypot(x - q[0], z - q[2]) < q[3] and abs(y - q[1]) < 2 for q in self.keep if len(q) == 4 and q[3] > 0):
                        continue
                    p = np.array([x, y, z]); t, tri, _, _ = bvh.intersect(np.concatenate([p[None], p + ring * wide]) + [0, 0.6, 0], np.tile([0, -1.0, 0], (17, 1)), 3.0); f = np.where(tri >= 0, t - 0.6, 9.0)
                    if np.abs(f).max() > 0.12:
                        continue
                    if any((bvh.intersect(np.tile(p + [0, h, 0], (16, 1)), ring, wide)[1] >= 0).any() for h in (0.35, 0.9, 1.5)) or bvh.occluded((p + [0, 0.5, 0])[None], np.array([[0, 1.0, 0]]), 1.7)[0]:
                        continue
                    best = None
                    for o in doors:
                        q = np.array([o["x"], y + 1.6, o["z"]]); d = q - (p + [0, 1.6, 0]); D = float(np.linalg.norm(d))
                        if D < 1.6 or bvh.occluded((p + [0, 1.6, 0])[None], (d / D)[None], D - 0.05)[0]:
                            continue
                        t2, k2, _, _ = bvh.intersect((p + [0, 1.6, 0])[None], (d / D)[None], 60.0); far = float(t2[0]) if k2[0] >= 0 else 60.0; w = np.arctan2(d[0], d[2]) + np.radians(np.arange(-40, 41, 10)); fan = np.any([q.occluded(np.tile(p + [0, 1.75, 0], (9, 1)), np.stack([np.sin(w), 0 * w, np.cos(w)], 1), 6.2) for q in (bvh, self.sight or bvh)], 0); poor = 0.5 * float(fan.sum()) + (8.0 if fan[4] else 0.0); score = abs(D - 5.0) + max(far - 20.0, 0) * 0.5 + poor
                        if best is None or score < best[0]:
                            best = (score, math.degrees(math.atan2(d[0], d[2])) % 360, D, poor)
                    if best is not None:
                        out.append((x, y, z, round(best[1], 1), key, best[2], best[3]))
        return out

    def clear_points(self, points, bvh, wide=0.9, reach=4.5):
        """Moves every point to the nearest place of its room with room for a body all round it."""
        out = []
        for p in points:
            L = int(np.argmin([abs(p[1] - y) for y in self.levels])); key = self.who(L, p[0], p[2]); rows = [q for q in self.stand_points([key], bvh, step=0.625, wide=wide) if abs(q[1] - p[1]) < 1] if key else []
            q = min(rows, key=lambda q: math.hypot(q[0] - p[0], q[2] - p[2])) if rows else None; out.append(tuple(q[:3]) if q and math.hypot(q[0] - p[0], q[2] - p[2]) < reach else tuple(p))
        return out

    def pick_starts(self, keys, n, bvh, taken=(), apart=2.2, hidden=True, avoid=()):
        """The n stand points that lie farthest from each other (a floor counts like 12 m). hidden: none sees another one or a
        point of `taken`; avoid: points no start may see (the other team's)."""
        rows = self.stand_points(keys, bvh); eye = lambda q: np.array([q[0], q[1] + 1.6, q[2]]); got = []                       # noqa: E731
        sees = lambda p, q: not all(t.occluded(eye(p)[None], unit(eye(q) - eye(p))[None], float(np.linalg.norm(eye(q) - eye(p))) - 0.1)[0] for t in (bvh, self.sight or bvh))     # noqa: E731
        far = lambda p, q: math.hypot(p[0] - q[0], p[2] - q[2]) + 12.0 * abs(p[1] - q[1]) / self.pitch                          # noqa: E731
        rows = [p for p in rows if not any(far(p, q) < 45 and sees(p, q) for q in avoid)]
        while rows and len(got) < n:
            ref = got + list(taken); score = [min([far(p, q) for q in ref] + [99.0]) - 0.15 * abs(p[5] - 5) - 0.8 * p[6] - (0.0 if ref else 0.02 * i) for i, p in enumerate(rows)]; k = int(np.argmax(score)); p = rows.pop(k)
            if ref and min(far(p, q) for q in ref) < apart:
                break
            if hidden and any(sees(p, q) for q in ref):
                continue
            got.append(p)
        return got

    def check_markers(self, bvh):
        """Every place a player or a gun appears: floor right below, headroom, nothing within a body's width, inside the bounds; starts out of each other's sight and facing open air."""
        s = self.s; rows = ([("warmup", s.warmup_pt["position"], 2.2, 0.8, 3.0)] if s.warmup_pt else []) + [("ffa %d" % k, p["position"], 2.0, 0.6, 0.6) for k, p in enumerate(s.ffa)] + [("team %d #%d" % (t, k), p["position"], 2.0, 0.6, 0.6) for t, ps in s.teams.items() for k, p in enumerate(ps)]
        rows += [("loot %d" % k, p["position"], 1.1, 0.20, 0.13) for k, p in enumerate(s.caches)] + [("health %d" % k, p["position"], 2.0, 0.8, 0.9) for k, p in enumerate(s.stations)]; bad = []; a = np.linspace(0, 2 * math.pi, 17)[:-1]; ring = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); lo, hi = np.array(s.play_bounds[:2]), np.array(s.play_bounds[2:])
        for name, pos, head, wide, level in rows:
            p = np.asarray(pos, float); o = p + [0, 0.5, 0]; why = []; t, tri, _, _ = bvh.intersect(o[None], np.array([[0, -1.0, 0]]), 5.0); drop = float(t[0]) - 0.5 if tri[0] >= 0 else 99
            if not -0.12 <= drop <= 0.35:
                why.append("floor %.2f m below" % drop)
            t, tri, _, _ = bvh.intersect(o[None], np.array([[0, 1.0, 0]]), 6.0)
            if tri[0] >= 0 and t[0] + 0.5 < head:
                why.append("headroom %.2f" % (t[0] + 0.5))
            for h in (0.45, 1.3) if head > 1.5 else (0.45,):
                t, tri, _, _ = bvh.intersect(np.tile(p + [0, h, 0], (16, 1)), ring, 10.0); m = np.where(tri >= 0, t, 9.0)
                if m.min() < wide:
                    why.append("something %.2f m away at height %.1f toward %.0f deg" % (m.min(), h, math.degrees(a[int(np.argmin(m))])))
            t, tri, _, _ = bvh.intersect(p + ring * level + [0, 0.5, 0], np.tile([0, -1.0, 0], (16, 1)), 4.0); f = np.where(tri >= 0, t - 0.5, 9.0)
            if np.abs(f - drop).max() > 0.45:
                why.append("floor not level within %.1f m (%.2f)" % (level, np.abs(f - drop).max()))
            if (p[[0, 2]] < lo + 0.5).any() or (p[[0, 2]] > hi - 0.5).any():
                why.append("outside the bounds")
            if why:
                bad.append("%s at %s: %s" % (name, np.round(p, 1).tolist(), "; ".join(why)))
        eye = lambda q: np.asarray(q["position"], float) + [0, 1.6, 0]                                              # noqa: E731
        for name, q in [("ffa %d" % k, p) for k, p in enumerate(s.ffa)] + [("team %d #%d" % (t, k), p) for t, ps in s.teams.items() for k, p in enumerate(ps)]:
            y = math.radians(q["yaw"]); d = np.array([[math.sin(y + e), 0, math.cos(y + e)] for e in (-0.2, 0, 0.2)]); t, tri, _, _ = bvh.intersect(np.tile(eye(q), (3, 1)), d, 60.0)
            if np.where(tri >= 0, t, 60).max() < 3.0:
                bad.append("%s faces a wall %.1f m away" % (name, np.where(tri >= 0, t, 60).max()))
        groups = [("ffa", [("ffa %d" % k, eye(p)) for k, p in enumerate(s.ffa)], None)]
        for i, (na, pa) in enumerate(groups[0][1]):
            for nb, pb in groups[0][1][:i]:
                d = pb - pa; L = np.linalg.norm(d)
                if not bvh.occluded(pa[None], (d / L)[None], L - 0.1)[0]:
                    bad.append("%s and %s see each other (%.0f m)" % (na, nb, L))
        T = sorted(s.teams.items())
        for i, (ta, A) in enumerate(T):
            for tb, B_ in T[:i]:
                n = sum(not bvh.occluded(eye(p)[None], unit(eye(q) - eye(p))[None], float(np.linalg.norm(eye(q) - eye(p))) - 0.1)[0] for p in A for q in B_)
                if n:
                    bad.append("team %d and team %d see each other from %d of %d pairs of starts" % (ta, tb, n, len(A) * len(B_)))
        print("markers: %d checked, %d remarks" % (len(rows), len(bad))); print("\n".join("   " + b for b in bad)); return bad



# =============================================================================================== the light bake
def _dirs(n, seed=0):
    i = np.arange(n) + 0.5; u = i / n; ph = i * 2.399963 + seed
    r = np.sqrt(u); return np.stack([r * np.cos(ph), r * np.sin(ph), np.sqrt(1 - u)], 1)                       # cosine weighted, +z up


def _basis(N):
    a = np.where(np.abs(N[:, 1:2]) < 0.9, np.array([[0, 1.0, 0]]), np.array([[1.0, 0, 0]])); t = np.cross(a, N); t /= np.linalg.norm(t, axis=1, keepdims=True)
    return t, np.cross(N, t)


class Bake(object):
    def __init__(self, kit, items):
        from mapforge.raycast import BVH
        self.kit = kit; T, A = [], []
        for it in items:
            m = kit.s.mats[it.mat]; al = np.array(m.mean_albedo()); T.append(it.mesh.P[it.mesh.I]); A.append(al[None] * it.mesh.C[it.mesh.I][:, :, :3].mean(1))
        self.T = np.concatenate(T).astype(np.float32); self.A = np.clip(np.concatenate(A), 0, 0.9); self.bvh = BVH(self.T); self.L = kit.sun_dir
        self.rad = np.zeros_like(self.A)
        self.lp = np.array([q[0] for q in kit.lamps]); self.t = 0.0

    def direct(self, P, N):
        O = P + N * 0.06; E = np.zeros((len(P), 3)); up = N @ self.L; f = np.flatnonzero(up > 0.01) if np.any(self.kit.sun_e) else []
        if len(f):
            t1, t2 = _basis(self.L[None]); vis = np.zeros(len(f))
            for (a, b) in ((0.010, 0.0), (-0.006, 0.009), (-0.006, -0.009)):
                d = unit(self.L + a * t1[0] + b * t2[0]); vis += ~self.bvh.occluded(O[f], np.broadcast_to(d, (len(f), 3)), 400.0)
            E[f] += self.kit.sun_e * (up[f] * vis / 3)[:, None]
        for (p, col, power, reach, aim, half) in self.kit.lamps:
            v = p - O; d2 = (v * v).sum(1); k = np.flatnonzero(d2 < reach * reach)
            if not len(k):
                continue
            d = np.sqrt(d2[k]); vn = v[k] / d[:, None]; ndl = np.clip((N[k] * vn).sum(1) * 0.92 + 0.08, 0, 1); w = ndl * power / (d2[k] + 0.7) * (1 - (d / reach) ** 4) ** 2
            if aim is not None:
                ca = -(vn @ aim); w *= smoothstep(math.cos(math.radians(half)), math.cos(math.radians(half * 0.55)), ca)
            g = w > 0.004; k, d, vn, w = k[g], d[g], vn[g], w[g]
            if len(k):
                lit = np.zeros(len(k))
                for q in ((0.0, 0.0, 0.0), (0.16, 0.05, -0.09), (-0.09, -0.05, 0.16), (-0.08, 0.06, -0.12)):    # a lamp has a size: soft edges
                    u = p + np.array(q) - O[k]; e = np.linalg.norm(u, axis=1); lit += ~self.bvh.occluded(O[k], u / e[:, None], np.maximum(e - 0.30, 0.01))
                E[k] += col * (w * lit / 4)[:, None]
        return E

    def gather(self, P, N, n, seed=0):
        t, b = _basis(N); D = _dirs(n, seed); O = P + N * 0.06; out = np.zeros((len(P), 3))
        for q in D:
            d = t * q[0] + b * q[1] + N * q[2]; tt, tri, _, _ = self.bvh.intersect(O, d, 400.0); hit = tri >= 0
            out += np.where(hit[:, None], self.rad[np.maximum(tri, 0)], self.kit.sky_radiance(d))
        return out / n

    def solve(self):
        C = self.T.mean(1).astype(float); N = np.cross(self.T[:, 1] - self.T[:, 0], self.T[:, 2] - self.T[:, 0]).astype(float); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        key = np.round(np.concatenate([C * 0.8, N * 2], 1)).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
        D = self.direct(C[idx], N[idx]); self.rad = self.A * (D[inv] + 0.05)
        for k in range(2):
            self.rad = self.A * (D[inv] + self.gather(C[idx], N[idx], 16, k)[inv] + 0.04)


def split_edges(m, u, inv, sel):
    P, N, UV, C, I = (np.asarray(q, float) for q in (m.P, m.N, m.UV, m.C, m.I)); I = I.astype(np.int64); a, b = u[sel, 0], u[sel, 1]
    new = np.full(len(u), -1); new[sel] = len(P) + np.arange(int(sel.sum())); Nm = N[a] + N[b]; Nm /= np.maximum(np.linalg.norm(Nm, axis=1, keepdims=True), 1e-9)
    P, N, UV, C = (np.concatenate([q, w]) for q, w in ((P, (P[a] + P[b]) / 2), (N, Nm), (UV, (UV[a] + UV[b]) / 2), (C, (C[a] + C[b]) / 2)))
    k = new[inv]; cnt = (k >= 0).sum(1); out = [I[cnt == 0]]
    for r in range(3):                                                       # rotate so the pattern starts at edge r
        i0, i1, i2 = I[:, r], I[:, (r + 1) % 3], I[:, (r + 2) % 3]; k0, k1, k2 = k[:, r], k[:, (r + 1) % 3], k[:, (r + 2) % 3]
        g = (cnt == 1) & (k0 >= 0); out += [np.stack([i0[g], k0[g], i2[g]], 1), np.stack([k0[g], i1[g], i2[g]], 1)]
        g = (cnt == 2) & (k2 < 0); out += [np.stack([k0[g], i1[g], k1[g]], 1), np.stack([i0[g], k0[g], k1[g]], 1), np.stack([i0[g], k1[g], i2[g]], 1)]
    g = cnt == 3; i0, i1, i2 = I[g].T; k0, k1, k2 = k[g].T
    out += [np.stack([i0, k0, k2], 1), np.stack([k0, i1, k1], 1), np.stack([k2, k1, i2], 1), np.stack([k0, k1, k2], 1)]
    r = mf.Mesh(P, np.concatenate(out), N, UV); r.C[:] = np.float32(C)
    return r


# =============================================================================================== pictures
class Look(object):
    """Offline renderer close to the headset shader: textures at full size, vertex light, cutouts, blended beams, puddle mirrors."""
    def __init__(self, kit):
        from mapforge.mapdata import MapData
        from mapforge.raycast import BVH
        from PIL import Image
        self.kit = kit; out = kit.out; md = self.md = MapData(out); self.rows = md.materials; blend = np.array([r["transparency"] == 1 for r in self.rows])[md.tri_mat]
        self.I0, self.I1 = md.I[~blend], md.I[blend]; self.m0 = md.tri_mat[~blend]
        self.wet = {kit.mat[k].name for k in ("water", "wet") if k in kit.mat}; self.b0 = BVH(md.P[self.I0]); self.b1 = BVH(md.P[self.I1]) if len(self.I1) else None; self.tex = {}
        for r in self.rows:
            for k in ("color", "emissionMap"):
                if r.get(k) and r[k] not in self.tex:
                    im = Image.open(os.path.join(out, r[k])); self.tex[r[k]] = np.asarray(im.convert("RGBA"), np.float32) / 255.0
        self.pano = np.asarray(Image.open(os.path.join(out, kit.sky_file)).convert("RGB"), np.float32) / 255.0

    def sky(self, d):
        H, W = self.pano.shape[:2]; u = (np.arctan2(d[:, 0], d[:, 2]) % (2 * np.pi)) / (2 * np.pi) * W; v = (0.5 - np.arcsin(np.clip(d[:, 1], -1, 1)) / np.pi) * H
        return self.pano[np.clip(v.astype(int), 0, H - 1), u.astype(int) % W].astype(float)

    def sample(self, name, uv, lod):
        t = self.tex[name]; H, W = t.shape[:2]; out = np.zeros((len(uv), 4))
        for (a, b) in ((0.25, 0.25), (-0.25, 0.25), (0.25, -0.25), (-0.25, -0.25)):                                  # box filter over the pixel footprint
            x = (np.mod(uv[:, 0] + a * lod, 1) * W).astype(int) % W; y = (np.mod(1 - uv[:, 1] + b * lod, 1) * H).astype(int) % H; out += t[y, x]
        return out / 4

    def shade(self, o, d, px, depth=0):
        md = self.md; col = self.sky(d); far = np.full(len(d), 1e9); live = np.arange(len(d)); oo = o.copy(); base = np.zeros(len(d))
        for _pass in range(4):
            t, tri, bu, bv = self.b0.intersect(oo[live], d[live], 6000.0); h = tri >= 0
            if not h.any():
                break
            q = live[h]; tri, t, bu, bv = tri[h], t[h], bu[h], bv[h]; I = self.I0[tri]; w = np.stack([1 - bu - bv, bu, bv], 1)[:, :, None]
            mix = lambda A: (A[I] * w).sum(1)                                                                    # noqa: E731
            P, N, uv, vc, mt = mix(md.P), mix(md.N), mix(md.UV), mix(md.C), self.m0[tri]; N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); N = np.where(((N * d[q]).sum(1) > 0)[:, None], -N, N)
            dist = base[q] + t; keep = np.ones(len(q), bool); c = np.zeros((len(q), 3))
            for k in np.unique(mt):
                r = self.rows[k]; g = np.flatnonzero(mt == k); sc = r["uvScale"][0]; cosv = np.maximum(np.abs((N[g] * d[q[g]]).sum(1)), 0.12); lod = np.minimum(dist[g] * px * sc / cosv ** 0.5, 0.5)
                a = np.ones((len(g), 4)) * np.array(r["tint"])
                if r["color"]:
                    a = a * self.sample(r["color"], np.stack([uv[g, 0] * sc, uv[g, 1] * sc], 1), lod)
                a[:, :3] *= vc[g, :3]
                if r["transparency"] == 2:
                    keep[g] = a[:, 3] * vc[g, 3] > r["alphaCutoff"]
                if r["unshaded"]:
                    c[g] = a[:, :3]; continue
                c[g] = a[:, :3] * self.kit.env_light(N[g])
                if r["emissionEnabled"] and r["emissionMap"]:
                    c[g] += self.sample(r["emissionMap"], np.stack([uv[g, 0] * sc, uv[g, 1] * sc], 1), lod)[:, :3] * r["emissionEnergy"]
                if r["name"] in self.wet and depth == 0 and len(g):
                    v = d[q[g]]; rf = v - 2 * (v * N[g]).sum(1)[:, None] * N[g]; fr = 0.06 + 0.94 * (1 - np.clip(-(v * N[g]).sum(1), 0, 1)) ** 4; c[g] = c[g] * 0.5 + self.shade(P[g] + N[g] * 0.05, rf, px, 1) * np.minimum(fr + 0.12, 1)[:, None]
            col[q[keep]] = np.clip(c[keep], 0, 1); far[q[keep]] = dist[keep]; rest = q[~keep]
            if not len(rest):
                break
            adv = dist[~keep] + 0.02; oo[rest] = o[rest] + d[rest] * adv[:, None]; base[rest] = adv; live = rest
        if self.b1 is not None and depth == 0:
            layers = []; live = np.arange(len(d)); base = np.zeros(len(d))
            for _pass in range(10):
                t, tri, bu, bv = self.b1.intersect(o[live] + d[live] * base[live, None], d[live], 3000.0); h = (tri >= 0) & (base[live] + t < far[live])
                if not h.any():
                    break
                q = live[h]; I = self.I1[tri[h]]; w = np.stack([1 - bu[h] - bv[h], bu[h], bv[h]], 1)[:, :, None]; layers.append((q, (md.C[I] * w).sum(1))); base[q] += t[h] + 0.01; live = q
            for q, c in reversed(layers):
                a = np.clip(c[:, 3:4], 0, 1); col[q] = col[q] * (1 - a) + np.clip(c[:, :3], 0, 1) * a
        return np.clip(col, 0, 1)

    def render(self, shot, W, H, ss=2):
        from mapforge import preview as pv
        o, d = pv.make_rays(shot, W * ss, H * ss); px = 2 * math.tan(math.radians(shot.get("fov", 60) / 2)) / (H * ss) * 1.5
        o, d = np.array(o, float), np.array(d, float); c = np.concatenate([self.shade(o[k:k + 480000], d[k:k + 480000], px) for k in range(0, len(d), 480000)])    # in bands, to keep memory low
        return c.reshape(H, ss, W, ss, 3).mean((1, 3))


# =============================================================================================== the game's own bots, offline
SIM = os.path.join(CAMPAIGN, "fun", "sim")
UNITY = os.path.expanduser("~/Unity/Hub/Editor/6000.6.8f1/Editor/Data")


# What R26BotPilot would need on maps of rooms (route cell under 4 m); tried in a private copy only, the game is not touched.
PILOT_PATCH = [("if(!OrderedGoal)return true;", "if(!OrderedGoal && nav.Cell>=4)return true;"),
               ("flat < 4.5f && Math.Abs(d.Y) < 4.5f || beyond || passed", "(nav.Cell<4 ? flat < 1.2f && Math.Abs(d.Y) < 1.3f : flat < 4.5f && Math.Abs(d.Y) < 4.5f || beyond) || passed"),
               ("float aimRise = (OrderedGoal", "if(nav.Cell<4 && wantGlide && distance<14){wantGlide=false;wantStick=distance>.25f;}\n            float aimRise = (OrderedGoal"),
               ("if (wantStick) { R26Vec steer = R26Vec.FromYaw(heading);", "if (wantStick) { R26Vec steer = R26Vec.FromYaw(heading) * (nav.Cell<4 ? Math.Min(1f, distance / 2.2f) : 1f);"),
               ("if (!wait) { Controls.MoveX = move.X; Controls.MoveZ = move.Z; }", "if (!wait) { float ease = nav.Cell<4 && !following && !haveDrop && !haveDetour ? Math.Max(.12f, Math.Min(1f, distance / 1.8f)) : 1f; Controls.MoveX = move.X * ease; Controls.MoveZ = move.Z * ease; }")]


def indoor_simulator(careful=False):
    """careful: also let the pilot look before it cuts a corner (the game only does that for ordered goals); a what-if, not the game.
    The shared simulator only sends bots to goals 70 m away in plan, farther than an indoor map is wide, so nobody would go
    anywhere. This builds a private copy (git-ignored, under build/) that picks goals 12 m away or on another floor."""
    out = os.path.join(HERE, "build", "botsim-careful" if careful else "botsim"); exe = os.path.join(out, "botsim.exe"); os.makedirs(out, exist_ok=True); srcs = sorted(f for f in os.listdir(SIM) if f.endswith(".cs")); A = os.path.join(SPEED, "Assets", "Ashfall"); B_ = os.path.join(A, "Integration", "Playable", "BotMove")
    game = [os.path.join(A, "Core", "Contracts.cs")] + [os.path.join(A, "Modules", d, f) for d in ("Climbing", "Flight", "Player") for f in sorted(os.listdir(os.path.join(A, "Modules", d))) if f.endswith(".cs")]
    game += [os.path.join(A, "Integration", "Playable", "Climbing", "R23ClimbState.cs"), os.path.join(A, "Integration", "Playable", "Traversal", "R25TraversalMath.cs")] + [os.path.join(B_, "R26" + f + ".cs") for f in ("BotMath", "BotSpeed", "BotBody", "BotNav", "BotPilot", "BotStrokes", "BotStrokeData", "MoveLog")]
    newest = max(os.path.getmtime(f) for f in game + [os.path.join(SIM, f) for f in srcs] + [os.path.abspath(__file__)])
    if os.path.exists(exe) and os.path.getmtime(exe) > newest:
        return exe
    for f in srcs:
        t = open(os.path.join(SIM, f), encoding="utf-8").read()
        if f == "Tour.cs":
            n = t.count("RandomSurface(map, sky, bot.Random, from, 70)") + t.count("RandomSurface(map, sky, bot.Random, pilot.Body.Feet, 30)"); assert n == 2, "Tour.cs changed: %d" % n
            t = t.replace("RandomSurface(map, sky, bot.Random, from, 70)", "RandomSurface(map, sky, bot.Random, from, 12)").replace("RandomSurface(map, sky, bot.Random, pilot.Body.Feet, 30)", "RandomSurface(map, sky, bot.Random, pilot.Body.Feet, 10)")
        open(os.path.join(out, f), "w", encoding="utf-8").write(t)
    if careful:                                                              # the pilot with corner rules for a 2.5 m grid: see PILOT_PATCH
        k = [i for i, f in enumerate(game) if f.endswith("R26BotPilot.cs")][0]; t = open(game[k], encoding="utf-8").read()
        for a, b in PILOT_PATCH:
            if b in t:                                                      # already in the game since 2026-12-22
                continue
            assert t.count(a) == 1, "R26BotPilot.cs changed: " + a; t = t.replace(a, b)
        os.makedirs(os.path.join(out, "game"), exist_ok=True); game[k] = os.path.join(out, "game", "R26BotPilot.cs"); open(game[k], "w", encoding="utf-8").write(t)
    import glob
    csc = sorted(glob.glob(UNITY + "/DotNetSdk/sdk/*/Roslyn/bincore/csc.dll"))[0]; fw = UNITY + "/MonoBleedingEdge/lib/mono/4.7.1-api"
    subprocess.run([UNITY + "/NetCoreRuntime/dotnet", csc, "/noconfig", "/nostdlib+", "/nologo", "/optimize+", "/warn:0", "/r:" + fw + "/mscorlib.dll", "/r:" + fw + "/System.dll", "/r:" + fw + "/System.Core.dll", "/out:" + exe] + game + [os.path.join(out, f) for f in srcs], check=True)
    return exe


def bots(kit, seeds=(1, 2, 3), count=8, minutes=4, careful=False):
    """Bots on the built map, with indoor goals, one process per seed. Prints lost routes, stuck per bot-minute, falls and which rooms were visited."""
    exe = indoor_simulator(careful); play = json.load(open(os.path.join(kit.out, "gameplay.json")))["closeQuarters"]; grid = ",cell=%g,origin=%s" % (max(2.5, play["cell"]), "/".join("%g" % v for v in play["origin"])); rep = []; ok_all = True; runs = []
    for seed in seeds:
        out = os.path.join(kit.stage, "bots", ("careful" if careful else "seed") + "%d" % seed); shutil.rmtree(out, ignore_errors=True); os.makedirs(out); sim = os.path.join(out, "simmap")
        subprocess.run([sys.executable, os.path.join(CAMPAIGN, "maps", "spillway", "sim", "make_simmap.py"), kit.out, sim], check=True, stdout=subprocess.DEVNULL)
        runs.append((seed, out, sim, subprocess.Popen([UNITY + "/MonoBleedingEdge/bin/mono", "--gc=sgen", exe, "tour", sim, str(count), str(minutes), str(seed), out, "jet" + grid], stdout=open(os.path.join(out, "log.txt"), "w"), env=dict(os.environ, PULSE_SINK="ashfall_test_null"))))
    for seed, out, sim, p in runs:
        assert p.wait(timeout=900) == 0, "simulator failed, see " + out
        shutil.rmtree(sim); t = json.load(open(os.path.join(out, "metrics.json"))); m = t["total"]; seen, heat = {}, {}
        for i in range(count):
            for row in open(os.path.join(out, "path-%d.csv" % i)).read().split("\n")[1:]:
                if row:
                    q = row.split(","); x, y, z = float(q[1]), float(q[2]), float(q[3]); L = int(math.floor((y - kit.levels[0] + 0.3) / kit.pitch)); k = kit.who(L, x, z) if 0 <= L < len(kit.levels) else None; seen.setdefault(k, set()).add(i); heat[k] = heat.get(k, 0) + 1
        rooms = [sp for sp in kit.spaces.values() if sp.kind == "room"]; miss = [sp.title for sp in rooms if sp.key not in seen]; tot = sum(heat.values()); ok = m["noRoute"] == 0 and m["stuckPerBotMinute"] < 0.6 and m["falls"] == 0 and not miss; ok_all &= ok
        rep.append("seed %d%s: %-4s lost routes %d, stuck %.3f per bot-minute, falls %d, goals %d, timeouts %d, respawns %d, unreachable goals rejected %d, rooms visited %d of %d%s" % (seed, " careful" if careful else "", "PASS" if ok else "FAIL", m["noRoute"], m["stuckPerBotMinute"], m["falls"], m["goals"], m["timeouts"], m["respawns"], t["unreachableGoalsRejected"], len(rooms) - len(miss), len(rooms), "" if not miss else "; never: " + ", ".join(miss)))
        rep.append("        time share by space: " + ", ".join("%s %.1f%%" % (kit.spaces[k].title if k else "between", 100 * v / tot) for k, v in sorted(heat.items(), key=lambda q: -q[1])[:10])); where = {}
        for i in range(count):
            for e in open(os.path.join(out, "events-%d.txt" % i)):
                if " stuck at (" in e:
                    x, y, z = (float(v) for v in e.split("stuck at (")[1].split(")")[0].split(",")); L = int(math.floor((y - kit.levels[0] + 0.3) / kit.pitch)); k = kit.who(L, x, z) if 0 <= L < len(kit.levels) else None; w = (kit.spaces[k].title if k else "?", L); where[w] = where.get(w, 0) + 1
        rep.append("        stuck by space: " + ", ".join("%s/%d %d" % (*w, n) for w, n in sorted(where.items(), key=lambda q: -q[1])[:10]))
    return ok_all, "\n".join(rep) + "\n"


# =============================================================================================== building, pictures, install
def draw(kit, shots, scale):
    """Pictures in separate processes (a fork would hang: the ray caster's threads do not survive it)."""
    os.makedirs(kit.previews, exist_ok=True); json.dump(dict(shots=shots, scale=scale), open(os.path.join(kit.stage, "shots.json"), "w")); env = dict(os.environ, OMP_NUM_THREADS="4")
    kids = [subprocess.Popen([sys.executable, kit.script, "--draw=%d" % k], env=env) for k in range(min(JOBS, len(shots)))]; bad = [k for k, p in enumerate(kids) if p.wait() != 0]
    if bad:
        print("  RENDER PROCESSES FAILED:", bad)


def draw_part(kit, k):
    from PIL import Image
    todo = json.load(open(os.path.join(kit.stage, "shots.json"))); lk = Look(kit)
    for sh in todo["shots"][k::JOBS]:
        Image.fromarray((lk.render(sh, int(sh["width"] * todo["scale"]), int(sh["height"] * todo["scale"])) * 255 + 0.5).astype(np.uint8)).save(os.path.join(kit.previews, sh["name"] + ".png"))


def shot(name, pos, look, fov=90, w=1600, h=900):
    return dict(name=name, position=[float(v) for v in pos], lookAt=[float(v) for v in look], fov=fov, width=w, height=h)


def install(kit):
    """Seal, copy into StreamingAssets with stable .meta files, and splice one row into the index without touching any other byte."""
    import forge_install
    dest = os.path.join(MAPS, "forge-" + kit.slug); index = os.path.join(MAPS, "forge-index.json"); guid = lambda rel: hashlib.md5(("speed-forge-%s/" % kit.slug + rel).encode()).hexdigest()   # noqa: E731
    if os.path.isdir(dest):
        shutil.rmtree(dest)
    shutil.copytree(kit.out, dest); digest = forge_install.seal(dest); tail = "DefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
    for f in sorted(os.listdir(dest)):
        open(os.path.join(dest, f + ".meta"), "w").write("fileFormatVersion: 2\nguid: %s\n" % guid(f) + tail)
    open(dest + ".meta", "w").write("fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\n" % guid("") + tail)
    row = '  {\n   "id": "%s",\n   "title": "%s",\n   "creator": "%s",\n   "folder": "Maps/forge-%s",\n   "manifestSha256": "%s"\n  }' % (kit.map_id, kit.title, json.load(open(os.path.join(dest, "map.json")))["forge"]["creator"], kit.slug, digest)
    old = open(index, "rb").read().decode(); before = [r for r in json.loads(old)["maps"] if r["id"] != kit.map_id]
    if '"id": "%s"' % kit.map_id in old:                                     # reinstall: only this row changes
        a = old.rindex("  {", 0, old.index('"id": "%s"' % kit.map_id)); new = old[:a] + row + old[old.index("}", a) + 1:]
    else:                                                                    # first install: third place, after the default map and BACKSTAGE
        bak = os.path.join(CAMPAIGN, "v030", "maps", "backup"); os.makedirs(bak, exist_ok=True); shutil.copyfile(index, os.path.join(bak, "forge-index." + time.strftime("%Y%m%d_%H%M") + ".json"))
        a = 0
        for _ in range(min(2, len(before))):
            a = old.index("}", a) + 1
        a = old.index("  {", a) if old.find("  {", a) >= 0 else None; new = old[:a] + row + ",\n" + old[a:]
    got = json.loads(new)["maps"]
    assert [r for r in got if r["id"] != kit.map_id] == before and sum(r["id"] == kit.map_id for r in got) == 1, "index splice failed"
    assert open(index, "rb").read().decode() == old, "the index changed under us, run --install again"
    open(index + ".tmp", "wb").write(new.encode()); os.replace(index + ".tmp", index); print("installed %s  manifest %s" % (dest, digest))


def run(kit, plan, assemble, gameplay, shots, sky, extra=None):
    """The whole build. plan(kit): letters, openings, holes. assemble(kit): everything you see. gameplay(kit): starts, guns, pads.
    shots(kit): pictures. sky(path): paints the panorama. extra: more keys for gameplay.json.

      --plan         shell and markers, the not-a-maze table, the plan drawing, bot cells; no light, no folder (a few seconds)
      --gray         a walkable folder without art, coarse light       --fast   coarse light, half-size pictures
      --bots[=1,2]   run the game's bots on the result                 --shots=a,b   only pictures whose name starts so
      --no-preview   no pictures      --check   mapforge.check         --install     copy into the game (never by default)"""
    for a in sys.argv:
        if a.startswith("--draw="):
            return draw_part(kit, int(a[7:]))
    from mapforge.raycast import BVH
    t0 = time.time(); os.makedirs(kit.stage, exist_ok=True); os.makedirs(kit.evidence, exist_ok=True); plan(kit); kit.build_shell()
    print("shell: %d triangles, %.1f s" % (sum(it.mesh.nt for it in kit.s.items if it.visible), time.time() - t0)); assemble(kit); kit.flush(); T0 = kit.solid_tris(); kit.bvh = BVH(T0); kit.sight = BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in kit.s.items if it.visible]).astype(np.float32)); gameplay(kit); kit.flush(); T = kit.solid_tris(); bvh = BVH(T); kit.bvh = bvh; print("assembled: %d triangles, %d boxes, %.1f s" % (sum(it.mesh.nt for it in kit.s.items if it.visible), len(kit.s.boxes), time.time() - t0))
    ok, text = kit.check_plan(bvh); gone = kit.leaks(np.array(kit.s.warmup_pt["position"], float) + [0, 1.2, 0]); ok = ok and not gone; text += "\n%s  %-46s %s\n" % (("FAIL", "nobody gets out of the building", "near " + ", ".join("(%.1f, %.1f, %.1f)" % tuple(p) for p in gone)) if gone else ("PASS", "nobody gets out of the building", "sealed for a body 0.4 m wide")); open(os.path.join(kit.evidence, "not-a-maze.txt"), "w").write(text); print(text); marks = kit.check_markers(bvh); cells = kit.nav(kit.s.warmup_pt["position"], T); kit.draw_plan(os.path.join(kit.evidence, "plan.png"))
    open(os.path.join(kit.evidence, "markers.txt"), "w").write("\n".join(marks + ["", "bot cells:"] + cells) + "\n"); print("plan %s, %.1f s" % ("ok" if ok else "NOT OK", time.time() - t0))
    if "--plan" in sys.argv:
        kit.settle(rounds=0); return kit.tidy()
    kit.settle(); kit.tidy(); kit.bake_light(); kit.lean_colliders(); pano = os.path.join(kit.stage, kit.sky_file); sky(pano); s = kit.s; keep = s.validate; s.validate = lambda: ([], []); out = s.build(kit.out, cell=-1); s.validate = keep; shutil.copyfile(pano, os.path.join(out, kit.sky_file))
    mp = os.path.join(out, "map.json"); man = json.load(open(mp)); drop, used = set(), set()   # baked light: most textures need no roughness and occlusion maps
    for r in man["materials"]:
        if r["name"] in kit.trim_maps:
            for k in ("roughnessMap", "metallicMap", "occlusionMap"):
                drop.add(r[k]); r[k] = ""
            r["roughness"] = kit.rough.get(r["name"], 0.9); r["metallic"] = 0.0
        if kit.plain_v and not r["uvTriplanar"]:
            r["uvOffset"] = [0, round(1 - r["uvScale"][1], 6), 0]
        used |= {r[k] for k in ("color", "normal", "roughnessMap", "metallicMap", "occlusionMap", "emissionMap")}
    json.dump(man, open(mp, "w"), separators=(",", ":"))
    for f in drop - used - {""}:
        os.remove(os.path.join(out, f))
    gp = os.path.join(out, "gameplay.json"); play = json.load(open(gp)); play["closeQuarters"] = dict(cell=kit.cell, origin=[0, 0, 0], heat=1.35, speedKill=14, warp=0.35); play.update(extra or {}); json.dump(play, open(gp, "w"), indent=1)
    import forge_install
    errors, warns = forge_install.validate(out)
    for w in warns:
        print("  validate warning:", w)
    for e in errors:
        print("  VALIDATE ERROR:", e)
    from PIL import Image
    tex = sum(int(np.prod(Image.open(os.path.join(out, f)).size)) * 4 * 1.333 for f in os.listdir(out) if f.endswith((".png", ".jpg")) and f != "preview.jpg") / 1048576; gb = os.path.getsize(os.path.join(out, "geometry.bytes")) / 1048576
    near = sum(1 for it in kit.s.items if it.visible); print("  textures %.1f MB decoded, geometry %.2f MiB, %d materials, %d render chunks, %d triangles; %.1f s" % (tex, gb, len(man["materials"]), s.stats["renderChunks"], s.stats["renderTriangles"], time.time() - t0)); del near
    pads = kit.simulate_pads(); open(os.path.join(kit.evidence, "pads.txt"), "w").write("\n".join(pads) + "\n"); print("\n".join(pads))
    if "--no-preview" not in sys.argv:
        todo = shots(kit); only = [a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--shots=")]; draw(kit, [q for q in todo if not only or any(q["name"].startswith(o) for o in only[0])], 0.5 if kit.fast else 1.0)
    cover = os.path.join(kit.previews, "%s.png" % kit.cover)
    if os.path.exists(cover):
        Image.open(cover).convert("RGB").resize((512, 288), Image.LANCZOS).save(os.path.join(out, "preview.jpg"), quality=88)
    print("built %.1f s" % (time.time() - t0)); go = [a for a in sys.argv if a.startswith("--bots")]
    if go:
        good, rep = bots(kit, [int(v) for v in go[0][7:].split(",")] if "=" in go[0] else (1, 2, 3), careful="--careful" in sys.argv); open(os.path.join(kit.evidence, "bots-indoor%s.txt" % ("-careful" if "--careful" in sys.argv else "")), "w").write(rep); print(rep)
    if "--check" in sys.argv:
        from mapforge.check import check_folder
        check_folder(out, os.path.join(kit.stage, "check")); print("checked %.1f s" % (time.time() - t0))
    if "--install" in sys.argv:
        if errors or kit.fast or kit.gray or not ok:
            raise SystemExit("not installed: " + ("; ".join(errors) or "--fast and --gray builds and failed plans stay out of the game"))
        install(kit)
