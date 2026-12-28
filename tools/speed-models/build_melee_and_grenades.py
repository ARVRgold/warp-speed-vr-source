#!/usr/bin/env python3
"""SPEED Wave 2A: original procedural melee weapons and grenades.

Builds six 100% original models entirely from code (no third-party mesh or image data):

    knife          FIELD KNIFE      HandsWeapons/knife.*
    katana         ASH KATANA       HandsWeapons/katana.*
    excalibur      RIDGE EXCALIBUR  HandsWeapons/excalibur.*
    cyberblade     ARC CYBERBLADE   HandsWeapons/cyberblade.*
    shieldgrenade  SHIELD GRENADE   Explosives/shieldgrenade.*
    frag           FRAG             Explosives/frag.*

Pipeline per model:
  1. geometry  - parametric charts (lofted tubes, lathes, chamfered extrusions, sweeps). Each chart has its own
                 vertices, analytic grid normals and a metric surface parametrisation (ST, metres). Chart borders
                 are hard edges; smoothness inside a chart comes from the grid.
  2. atlas     - shelf-pack every chart's ST rectangle into one texture at a uniform texel density.
  3. bake      - rasterise all charts into the atlas: per texel 3D position, normal, part attributes, chart id.
                 Gutter dilation, crease (hard edge) distance for edge wear, hemisphere AO from 48 splatted
                 depth maps.
  4. paint     - per-model procedural PBR shader over the texel buffers -> base colour, metal, smoothness,
                 height (metres) and emission. Height becomes a tangent-space normal map using each texel's
                 true metres-per-pixel along +U and +V, so it matches Unity's RecalculateTangents frame.
  5. export    - R23 .meshbin (magic 0x5232334d, one part: nv, index count, material index, P/N/UV float32,
                 int32 indices), manifest JSON in the plain material format R23Visuals / R23GrenadeAssets read,
                 PNG maps, attribution, deterministic .meta files.
  6. verify    - re-read every meshbin the way R23Visuals does, compare bounds with the replaced models, and
                 render multi-angle preview sheets with a small software rasteriser.

Coordinate conventions (measured from the replaced models): Unity model space, Y up along the blade, grip at
(0, -0.057, -0.025). A triangle's front face is the side cross(v1-v0, v2-v0) points to; vertex normals agree.

Usage:  python3 tools/speed-models/build_melee_and_grenades.py [--only knife,frag] [--no-preview]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SA = ROOT / 'Assets' / 'StreamingAssets' / 'PlayableR23'
HW = SA / 'HandsWeapons'
EX = SA / 'Explosives'
PREVIEWS = ROOT / 'deliverables' / 'wave2a-previews'  # overridable with --previews-dir
MAGIC = 0x5232334D
TOOL = 'tools/speed-models/build_melee_and_grenades.py'

VOLT = np.array([0xC8, 0xFF, 0x00]) / 255.0
CRIMSON = np.array([0xFF, 0x1E, 0x56]) / 255.0
CYAN = np.array([0x2C, 0xF0, 0xFF]) / 255.0

# Bounds of the replaced models, measured from their .meshbin before replacement (min xyz, max xyz).
ORIGINAL_BOUNDS = {
    'knife': ((-0.0207, -0.1342, -0.0569), (0.0209, 0.2460, 0.0130)),
    'katana': ((-0.0361, -0.2920, -0.0632), (0.0356, 1.1151, 0.0911)),
    'excalibur': ((-0.0145, -0.2920, -0.1586), (0.0145, 1.1181, 0.1086)),
    'cyberblade': ((-0.0312, -0.2928, -0.0365), (0.0312, 1.1180, 0.0981)),
    'shieldgrenade': ((-0.0252, -0.1070, -0.0252), (0.0312, 0.0660, 0.0252)),
    'frag': ((-0.0537, -0.0700, -0.0507), (0.0541, 0.0700, 0.0506)),
}


# ======================================================================================================== math utils
def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mix(a, b, t):
    t = np.asarray(t, float)
    if np.ndim(a) and np.shape(a)[-1] == 3 and t.ndim and (t.shape[-1] != 3):
        t = t[..., None]
    return a + (b - a) * t


def hexrgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def perp(v):
    v = unit(v)
    a = np.array([1.0, 0, 0]) if abs(v[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = unit(np.cross(v, a))
    return e1, np.cross(v, e1)


# ======================================================================================================== noise
def _hash3(ix, iy, iz, seed):
    h = (ix.astype(np.uint32) * np.uint32(0x8DA6B343)) ^ (iy.astype(np.uint32) * np.uint32(0xD8163841)) \
        ^ (iz.astype(np.uint32) * np.uint32(0xCB1AB31F)) ^ np.uint32((seed * 0x165667B1) & 0xFFFFFFFF)
    h ^= h >> np.uint32(13)
    h *= np.uint32(0x5BD1E995)
    h ^= h >> np.uint32(15)
    return (h & np.uint32(0xFFFFFF)).astype(np.float32) / np.float32(16777215.0)


def vnoise(p, freq, seed=0):
    """3D value noise in [0,1]. p (...,3) metres, freq cycles per metre (scalar or 3-vector)."""
    q = np.asarray(p, np.float64) * freq
    i = np.floor(q)
    f = (q - i).astype(np.float32)
    u = f * f * (3 - 2 * f)
    i = i.astype(np.int64)
    x0, y0, z0 = i[..., 0], i[..., 1], i[..., 2]
    x1, y1, z1 = x0 + 1, y0 + 1, z0 + 1
    c000 = _hash3(x0, y0, z0, seed); c100 = _hash3(x1, y0, z0, seed)
    c010 = _hash3(x0, y1, z0, seed); c110 = _hash3(x1, y1, z0, seed)
    c001 = _hash3(x0, y0, z1, seed); c101 = _hash3(x1, y0, z1, seed)
    c011 = _hash3(x0, y1, z1, seed); c111 = _hash3(x1, y1, z1, seed)
    ux, uy, uz = u[..., 0], u[..., 1], u[..., 2]
    a = c000 + (c100 - c000) * ux
    b = c010 + (c110 - c010) * ux
    c = c001 + (c101 - c001) * ux
    d = c011 + (c111 - c011) * ux
    e = a + (b - a) * uy
    g = c + (d - c) * uy
    return e + (g - e) * uz


def fbm(p, freq, octaves=4, seed=0, gain=0.5, lac=2.07):
    tot = np.zeros(np.shape(p)[:-1], np.float32)
    amp, norm = 1.0, 0.0
    for o in range(octaves):
        tot += amp * vnoise(p, freq * lac ** o, seed + 101 * o)
        norm += amp
        amp *= gain
    return tot / norm


def worley(p, freq, seed=0):
    """3D cellular noise: distance to nearest feature point (in cell units, ~0..1)."""
    q = np.asarray(p, np.float64) * freq
    i = np.floor(q).astype(np.int64)
    f = q - i
    best = np.full(q.shape[:-1], 9.0)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                cx, cy, cz = i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz
                fx = _hash3(cx, cy, cz, seed) + dx
                fy = _hash3(cx, cy, cz, seed + 7) + dy
                fz = _hash3(cx, cy, cz, seed + 13) + dz
                d = (fx - f[..., 0]) ** 2 + (fy - f[..., 1]) ** 2 + (fz - f[..., 2]) ** 2
                best = np.minimum(best, d)
    return np.sqrt(best)


def inside_poly(poly, x, y):
    """Even-odd point in polygon; poly (k,2), x/y arrays."""
    inside = np.zeros(np.shape(x), bool)
    n = len(poly)
    for k in range(n):
        x0, y0 = poly[k]
        x1, y1 = poly[(k + 1) % n]
        cond = (y0 > y) != (y1 > y)
        xi = (x1 - x0) * (y - y0) / ((y1 - y0) if y1 != y0 else 1e-30) + x0
        inside ^= cond & (x < xi)
    return inside


BOLT = np.array([(0.58, 0.0), (0.16, 0.56), (0.47, 0.56), (0.28, 1.0), (0.86, 0.40), (0.55, 0.40), (0.80, 0.0)])


def bolt_mask(u, v):
    """Lightning bolt stencil in a unit square (u right, v down)."""
    return inside_poly(BOLT, u, v)


def skull_mask(u, v):
    """Stylised punk skull stencil (no lettering) in a unit square (u right, v down). Returns 0/1 float."""
    cr = ((u - 0.5) / 0.40) ** 2 + ((v - 0.40) / 0.36) ** 2 < 1.0
    jaw = (np.abs(u - 0.5) < 0.24) & (v > 0.55) & (v < 0.92)
    eyes = (((u - 0.34) / 0.10) ** 2 + ((v - 0.42) / 0.11) ** 2 < 1) | (((u - 0.66) / 0.10) ** 2 + ((v - 0.42) / 0.11) ** 2 < 1)
    nose = inside_poly(np.array([(0.5, 0.55), (0.45, 0.66), (0.55, 0.66)]), u, v)
    teeth = (v > 0.74) & (v < 0.92) & (np.abs(u - 0.5) < 0.22) & (np.mod((u - 0.28) / 0.088, 1.0) < 0.16)
    return ((cr | jaw) & ~eyes & ~nose & ~teeth).astype(np.float32)


# ======================================================================================================== geometry
class Chart:
    def __init__(self, P, N, ST, T, mat, A=None):
        self.P = np.asarray(P, float).reshape(-1, 3)
        self.N = unit(np.asarray(N, float).reshape(-1, 3))
        self.ST = np.asarray(ST, float).reshape(-1, 2)
        self.T = np.asarray(T, np.int64).reshape(-1, 3)
        self.mat = mat
        self.A = np.zeros((len(self.P), 3)) if A is None else np.asarray(A, float).reshape(-1, 3)
        if len(self.ST):
            self.ST = self.ST - self.ST.min(0)
        self.size = self.ST.max(0) if len(self.ST) else np.zeros(2)


def _orient(P, N, ref):
    kind = ref[0]
    if kind == 'dir':
        r = np.broadcast_to(np.asarray(ref[1], float), P.shape)
    elif kind == 'point':
        r = P - np.asarray(ref[1], float)
    elif kind == 'refs':
        r = P - np.asarray(ref[1], float).reshape(-1, 3)
    elif kind == 'dirs':
        r = np.asarray(ref[1], float).reshape(-1, 3)
    else:
        raise ValueError(kind)
    return 1.0 if float((N * r).sum()) >= 0 else -1.0


def grid_chart(G, mat, ref, A=None, wrap_v=False, iso_t=False):
    """Chart from a (nu, nv, 3) position grid. wrap_v: last column duplicates the first (closed tube)."""
    G = np.asarray(G, float)
    nu, nv, _ = G.shape
    if nu < 2 or nv < 2:
        return None
    du = np.gradient(G, axis=0)
    if wrap_v:
        U = G[:, :-1]
        dv = np.roll(U, -1, 1) - np.roll(U, 1, 1)
        dv = np.concatenate([dv, dv[:, :1]], 1)
    else:
        dv = np.gradient(G, axis=1)
    N = np.cross(du, dv)
    L = np.linalg.norm(N, axis=-1)
    good = L > (np.median(L[L > 0]) * 1e-5 if (L > 0).any() else 1)
    N = unit(N)
    bad = ~good
    for _ in range(6):
        if not bad.any():
            break
        acc = np.zeros_like(N)
        cnt = np.zeros(bad.shape)
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
            Ns = np.roll(N, sh, ax)
            ok = np.roll(~bad, sh, ax)
            if ax == 0:
                ok[0 if sh == 1 else -1, :] = False
            elif not wrap_v:
                ok[:, 0 if sh == 1 else -1] = False
            acc += Ns * ok[..., None]
            cnt += ok
        fix = bad & (cnt > 0)
        N[fix] = unit(acc[fix])
        bad &= ~fix
    Pf = G.reshape(-1, 3)
    Nf = N.reshape(-1, 3)
    if ref[0] in ('refs', 'dirs'):
        ref = (ref[0], np.asarray(ref[1], float).reshape(-1, 3))
    sg = _orient(Pf, Nf, ref)
    Nf = Nf * sg
    idx = np.arange(nu * nv).reshape(nu, nv)
    a, b, c, d = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()
    if sg > 0:
        T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    else:
        T = np.concatenate([np.stack([a, c, b], 1), np.stack([a, d, c], 1)])
    area = np.linalg.norm(np.cross(Pf[T[:, 1]] - Pf[T[:, 0]], Pf[T[:, 2]] - Pf[T[:, 0]]), axis=1)
    T = T[area > 1e-13]
    if len(T) == 0:
        return None
    ds = np.linalg.norm(np.diff(G, axis=0), axis=-1).mean(1)
    s = np.concatenate([[0], np.cumsum(ds)])
    if iso_t:
        dt = np.linalg.norm(np.diff(G, axis=1), axis=-1)
        t = np.concatenate([np.zeros((nu, 1)), np.cumsum(dt, 1)], 1)
        t = t - t[:, -1:] / 2
    else:
        dt = np.linalg.norm(np.diff(G, axis=1), axis=-1).mean(0)
        t = np.broadcast_to(np.concatenate([[0], np.cumsum(dt)])[None, :], (nu, nv))
    S = np.broadcast_to(s[:, None], (nu, nv))
    ST = np.stack([S.ravel(), np.asarray(t).ravel()], 1)
    Af = None if A is None else np.asarray(A, float).reshape(-1, 3)
    return Chart(Pf, Nf, ST, T, mat, Af)


def earclip(q):
    """Triangulate a simple polygon (k,2). Returns index triples (CCW in q's plane)."""
    q = np.asarray(q, float)
    n = len(q)
    area = 0.5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
    idx = list(range(n)) if area > 0 else list(range(n))[::-1]
    tris = []
    guard = 0
    while len(idx) > 3 and guard < 20 * n:
        guard += 1
        m = len(idx)
        found = False
        for k in range(m):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % m]
            a, b, c = q[i0], q[i1], q[i2]
            cr = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if cr <= 1e-16:
                continue
            others = np.array([j for j in idx if j not in (i0, i1, i2)], int)
            if len(others):
                p = q[others]
                d0 = (b[0] - a[0]) * (p[:, 1] - a[1]) - (b[1] - a[1]) * (p[:, 0] - a[0])
                d1 = (c[0] - b[0]) * (p[:, 1] - b[1]) - (c[1] - b[1]) * (p[:, 0] - b[0])
                d2 = (a[0] - c[0]) * (p[:, 1] - c[1]) - (a[1] - c[1]) * (p[:, 0] - c[0])
                if np.any((d0 > -1e-15) & (d1 > -1e-15) & (d2 > -1e-15)):
                    continue
            tris.append((i0, i1, i2))
            idx.pop(k)
            found = True
            break
        if not found:  # numerically stuck: fan the rest
            for k in range(1, len(idx) - 1):
                tris.append((idx[0], idx[k], idx[k + 1]))
            idx = []
            break
    if len(idx) == 3:
        tris.append(tuple(idx))
    return np.array(tris, np.int64).reshape(-1, 3)


def planar_chart(P3, normal, mat, A=None):
    P3 = np.asarray(P3, float)
    normal = unit(normal)
    e1, e2 = perp(normal)
    c = P3.mean(0)
    q = np.stack([(P3 - c) @ e1, (P3 - c) @ e2], 1)
    if abs(0.5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])) < 1e-12:
        return None
    T = earclip(q)
    if len(T) == 0:
        return None
    cr = np.cross(P3[T[:, 1]] - P3[T[:, 0]], P3[T[:, 2]] - P3[T[:, 0]])
    flip = (cr @ normal) < 0
    T[flip] = T[flip][:, [0, 2, 1]]
    area = np.linalg.norm(cr, axis=1)
    T = T[area > 1e-14]
    return Chart(P3, np.broadcast_to(normal, P3.shape), q, T, mat, A)


def sheet(G, mat, ref, sharp=None, row_breaks=(), wrap=True, A=None, iso=False, max_len=None):
    """Split a (n, m, 3) closed-profile grid into charts at sharp profile vertices and at row breaks."""
    n, m, _ = G.shape
    if A is None:
        A = np.zeros((n, m, 3))
    rows = {0, n - 1} | {int(r) for r in row_breaks if 0 < r < n - 1}
    if max_len:
        seg = np.linalg.norm(np.diff(G.mean(1), axis=0), axis=-1)
        acc = 0.0
        for i, d in enumerate(seg):
            acc += d
            if acc > max_len:
                rows.add(i + 1)
                acc = 0.0
    rows = sorted(r for r in rows if r <= n - 1)
    sh = np.zeros(m, bool) if sharp is None else np.asarray(sharp, bool)
    if not wrap:
        sh = sh.copy()
    col_sets = []
    if wrap and not sh.any():
        col_sets.append((list(range(m)) + [0], True))
    elif wrap:
        ks = list(np.nonzero(sh)[0])
        for a, k0 in enumerate(ks):
            k1 = ks[(a + 1) % len(ks)]
            cols = [k0]
            j = k0
            while j != k1:
                j = (j + 1) % m
                cols.append(j)
            col_sets.append((cols, False))
    else:
        ks = [0] + [k for k in np.nonzero(sh)[0] if 0 < k < m - 1] + [m - 1]
        for k0, k1 in zip(ks[:-1], ks[1:]):
            col_sets.append((list(range(k0, k1 + 1)), False))
    R = ref[1] if ref[0] in ('refs', 'dirs') else None
    out = []
    for r0, r1 in zip(rows[:-1], rows[1:]):
        for cols, wv in col_sets:
            g = G[r0:r1 + 1][:, cols]
            rr = ref if R is None else (ref[0], R[r0:r1 + 1][:, cols])
            c = grid_chart(g, mat, rr, A=A[r0:r1 + 1][:, cols], wrap_v=wv, iso_t=iso)
            if c is not None:
                out.append(c)
    return out


def cap_chart(ring, normal, mat, a_value=None):
    A = None
    if a_value is not None:
        A = np.broadcast_to(np.asarray(a_value, float), ring.shape).copy()
    return planar_chart(ring, normal, mat, A)


def tube(C, EXd, EZd, prof, mat, sharp=None, caps=(False, False), row_breaks=(), max_len=None, A=None, iso=False,
         cap_mat=None, refdirs=None):
    """Loft a closed 2D profile (n, m, 2) along centres C with per-station axes EXd/EZd."""
    C = np.asarray(C, float)
    n = len(C)
    prof = np.asarray(prof, float)
    if prof.ndim == 2:
        prof = np.broadcast_to(prof, (n,) + prof.shape)
    EXd = np.broadcast_to(np.asarray(EXd, float), (n, 3))
    EZd = np.broadcast_to(np.asarray(EZd, float), (n, 3))
    G = C[:, None, :] + prof[..., 0:1] * EXd[:, None, :] + prof[..., 1:2] * EZd[:, None, :]
    if A is None:
        arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
        m = prof.shape[1]
        A = np.zeros(G.shape)
        A[..., 0] = arc[:, None]
        A[..., 1] = (np.arange(m) / m)[None, :]
    ref = ('dirs', refdirs) if refdirs is not None else ('refs', np.broadcast_to(C[:, None, :], G.shape))
    charts = sheet(G, mat, ref, sharp=sharp, row_breaks=row_breaks, wrap=True, A=A, iso=iso, max_len=max_len)
    T0 = unit(C[1] - C[0]) if n > 1 else np.array([0, 1.0, 0])
    T1 = unit(C[-1] - C[-2]) if n > 1 else np.array([0, 1.0, 0])
    if caps[0]:
        c = cap_chart(G[0], -T0, cap_mat or mat, A[0, 0])
        if c is not None:
            charts.append(c)
    if caps[1]:
        c = cap_chart(G[-1], T1, cap_mat or mat, A[-1, 0])
        if c is not None:
            charts.append(c)
    return charts


def frame_along(C, up):
    C = np.asarray(C, float)
    T = unit(np.gradient(C, axis=0))
    up = np.asarray(up, float)
    EXd = unit(up[None, :] - (T @ up)[:, None] * T)
    EZd = np.cross(T, EXd)
    return EXd, EZd


def lathe(prof, mat, segs=48, origin=(0, 0, 0), axis=(0, 1, 0), ex=(1, 0, 0), sx=1.0, sz=1.0, creases=(),
          caps=(False, False), theta0=0.0, A_tag=0.0, max_len=None, cap_mat=None):
    """Surface of revolution. prof rows (h, r) from bottom to top: outward normal = profile tangent turned right."""
    prof = np.asarray(prof, float)
    h, r = prof[:, 0], prof[:, 1]
    axis = unit(axis)
    ex = unit(np.asarray(ex, float) - np.dot(ex, axis) * axis)
    ez = np.cross(ex, axis)
    o = np.asarray(origin, float)
    th = theta0 + 2 * np.pi * np.arange(segs) / segs
    cs, sn = np.cos(th), np.sin(th)
    C = o[None, :] + h[:, None] * axis[None, :]
    prof2 = np.stack([r[:, None] * sx * cs[None, :], r[:, None] * sz * sn[None, :]], -1)
    dh = np.gradient(h)
    dr = np.gradient(r)
    # outward (in the r,h half-plane) = (dh, -dr)
    radial = cs[None, :, None] * ex[None, None, :] + sn[None, :, None] * ez[None, None, :]
    dirs = dh[:, None, None] * radial - dr[:, None, None] * axis[None, None, :]
    A = np.zeros((len(h), segs, 3))
    A[..., 0] = h[:, None]
    A[..., 1] = (th / (2 * np.pi))[None, :] % 1.0
    A[..., 2] = A_tag
    return tube(C, ex, ez, prof2, mat, caps=caps, row_breaks=creases, A=A, refdirs=dirs, max_len=max_len,
                cap_mat=cap_mat)


def poly_offset(poly, d):
    """Offset a CCW polygon inward by d (mitred, clamped)."""
    e = np.roll(poly, -1, 0) - poly
    en = unit(np.stack([e[:, 1], -e[:, 0]], 1))  # outward edge normals for CCW
    vn = en + np.roll(en, 1, 0)
    vn = vn / np.maximum((vn * en).sum(1, keepdims=True), 0.35)
    return poly - d * vn


def extrude(poly, origin, e1, e2, e3, d0, d1, mat, chamfer=0.0, sharp_deg=28.0, caps=True, cap_mat=None, A_tag=0.0):
    """Extrude a 2D polygon (coordinates along e1, e2 from origin) along e3 from d0 to d1 with optional chamfer."""
    poly = np.asarray(poly, float)
    area = 0.5 * np.sum(poly[:, 0] * np.roll(poly[:, 1], -1) - np.roll(poly[:, 0], -1) * poly[:, 1])
    if area < 0:
        poly = poly[::-1].copy()
    o = np.asarray(origin, float)
    e1, e2, e3 = (unit(np.asarray(v, float)) for v in (e1, e2, e3))
    e = np.roll(poly, -1, 0) - poly
    ed = unit(e)
    en = np.stack([ed[:, 1], -ed[:, 0]], 1)
    vn2 = unit(en + np.roll(en, 1, 0))
    cosang = (ed * np.roll(ed, 1, 0)).sum(1)
    sharp = cosang < math.cos(math.radians(sharp_deg))
    if chamfer > 0:
        inset = poly_offset(poly, chamfer)
        layers = [(d0, inset), (d0 + chamfer, poly), (d1 - chamfer, poly), (d1, inset)]
        breaks = [1, 2]
    else:
        layers = [(d0, poly), (d1, poly)]
        breaks = []
    G = np.stack([o[None, :] + p[:, 0:1] * e1 + p[:, 1:2] * e2 + d * e3 for d, p in layers])
    vn3 = vn2[:, 0:1] * e1 + vn2[:, 1:2] * e2
    dirs = np.stack([vn3 + (-e3 if k == 0 and chamfer > 0 else e3 if k == len(layers) - 1 and chamfer > 0 else 0)
                     for k in range(len(layers))])
    A = np.zeros(G.shape)
    A[..., 0] = np.array([d for d, _ in layers])[:, None]
    A[..., 2] = A_tag
    charts = sheet(G, mat, ('dirs', dirs), sharp=sharp, row_breaks=breaks, wrap=True, A=A)
    if caps:
        for k, nrm in ((0, -e3), (len(layers) - 1, e3)):
            c = cap_chart(G[k], nrm, cap_mat or mat, (layers[k][0], 0, A_tag + 0.5))
            if c is not None:
                charts.append(c)
    return charts


def pyramid(base_c, nrm, tan, half, height, mat):
    nrm, tan = unit(nrm), unit(tan)
    bit = np.cross(nrm, tan)
    apex = base_c + nrm * height
    corners = [base_c + half * (sx * tan + sy * bit) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    out = []
    for k in range(4):
        a, b = corners[k], corners[(k + 1) % 4]
        fn = unit(np.cross(b - a, apex - a))
        if np.dot(fn, (a + b + apex) / 3 - base_c) < 0:
            fn = -fn
        c = planar_chart(np.array([a, b, apex]), fn, mat, np.array([[0, 0, 0.9]] * 3))
        if c is not None:
            out.append(c)
    return out


def torus_tube(center, normal, R, r, mat, segs=48, sides=12):
    e1, e2 = perp(normal)
    t = np.linspace(0, 2 * np.pi, segs + 1)
    C = center + R * (np.cos(t)[:, None] * e1 + np.sin(t)[:, None] * e2)
    EXd = unit(C - center)
    EZd = np.broadcast_to(unit(normal), C.shape)
    ph = 2 * np.pi * np.arange(sides) / sides
    prof = np.stack([r * np.cos(ph), r * np.sin(ph)], 1)
    return tube(C, EXd, EZd, prof, mat)


# ======================================================================================================== models
# Every builder returns (charts, materials) where materials is the ordered list of material-zone names; a chart's
# mat is its zone name. Paint functions receive the zone index per texel.

def build_knife():
    ch = []
    zc = -0.025
    # --- wrapped contoured grip
    ys = np.linspace(-0.1205, 0.0125, 72)
    th = 2 * np.pi * np.arange(40) / 40
    hx = 0.0136 + 0.0008 * np.sin(np.pi * (ys + 0.1205) / 0.133)
    fingers = sum(np.exp(-((ys - yc) / 0.0072) ** 2) for yc in (-0.083, -0.054, -0.026))
    hz_m = 0.0184 - 0.0030 * fingers
    hz_p = 0.0166 + 0.0012 * np.sin(np.pi * (ys + 0.1205) / 0.133)
    p = 2.6
    cs, sn = np.cos(th), np.sin(th)
    sx = np.sign(cs) * np.abs(cs) ** (2 / p)
    sz = np.sign(sn) * np.abs(sn) ** (2 / p)
    hz = np.where(sn[None, :] < 0, hz_m[:, None], hz_p[:, None])
    prof = np.stack([hx[:, None] * sx[None, :], hz * sz[None, :]], -1)
    C = np.stack([np.zeros_like(ys), ys, np.full_like(ys, zc)], 1)
    A = np.zeros((len(ys), len(th), 3))
    A[..., 0] = ys[:, None]
    A[..., 1] = (th / (2 * np.pi))[None, :]
    ch += tube(C, (1, 0, 0), (0, 0, 1), prof, 'grip', A=A, caps=(True, False))
    # --- studded pommel
    pom = [(-0.1341, 0.0042), (-0.1330, 0.0094), (-0.1308, 0.0140), (-0.1278, 0.0172), (-0.1245, 0.0190),
           (-0.1215, 0.0190), (-0.1192, 0.0176), (-0.1176, 0.0155), (-0.1160, 0.0142)]
    ch += lathe(pom, 'pommel', segs=40, origin=(0, 0, zc), sz=1.04, caps=(True, False))
    for k in range(8):
        a = 2 * np.pi * k / 8
        d = np.array([np.cos(a), 0, np.sin(a) * 1.04])
        base = np.array([0, -0.1230, zc]) + 0.0187 * d
        ch += pyramid(base, unit(d), (0, 1, 0), 0.0021, 0.0022, 'stud')
    # --- notched finger guard (profile in z,y; thickness along x)
    guard = [(0.0080, 0.0098), (0.0122, 0.0125), (0.0131, 0.0195), (0.0120, 0.0268), (0.0082, 0.0302),
             (-0.0080, 0.0312), (-0.0300, 0.0312), (-0.0372, 0.0296), (-0.0392, 0.0268), (-0.0410, 0.0294),
             (-0.0458, 0.0284), (-0.0474, 0.0256), (-0.0492, 0.0280), (-0.0538, 0.0254), (-0.0563, 0.0204),
             (-0.0568, 0.0128), (-0.0556, 0.0062), (-0.0528, 0.0036), (-0.0504, 0.0060), (-0.0494, 0.0128),
             (-0.0466, 0.0164), (-0.0404, 0.0150), (-0.0300, 0.0110), (-0.0100, 0.0098)]
    ch += extrude(guard, (0, 0, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0), -0.0084, 0.0084, 'guard', chamfer=0.0013)
    # --- clipped drop-point serrated blade
    y = np.concatenate([np.linspace(0.0295, 0.0440, 10), np.linspace(0.0440, 0.0980, 130)[1:],
                        np.linspace(0.0980, 0.2460, 90)[1:]])
    zs = np.where(y < 0.160, 0.0015, 0.0015 - 0.0265 * np.clip((y - 0.160) / 0.086, 0, 1) ** 1.7)
    ze = -0.0305 - 0.0080 * smoothstep(0.034, 0.042, y)
    tb = np.clip((y - 0.150) / 0.096, 0, 1)
    ze = ze + 0.0135 * (1 - np.sqrt(np.maximum(0, 1 - tb * tb)))
    ph = (y - 0.0465) / 0.0071
    serr = (y > 0.0465) & (y < 0.0465 + 7 * 0.0071)
    ze = ze + np.where(serr, 0.0027 * np.sin(np.pi * np.mod(ph, 1.0)) ** 0.7, 0)
    sm = (y - 0.0295) / (0.246 - 0.0295)
    hs = 0.0027 * (1 - 0.55 * sm ** 2)
    fd = 0.0009 * smoothstep(0.052, 0.066, y) * (1 - smoothstep(0.150, 0.178, y))
    pts = [(1, 0.00, 0, 1), (1, 0.10, 0, 0), (1, 0.14, 0.5, 0), (1, 0.19, 1, 0), (1, 0.27, 1, 0), (1, 0.32, 0.5, 0),
           (1, 0.36, 0, 0), (1, 0.46, 0, 1), (0, 1.0, 0, 1)]
    prof_pts = pts + [(-s, w, f, sh) for (s, w, f, sh) in reversed(pts)]
    m = len(prof_pts)
    prof = np.zeros((len(y), m, 2))
    W = np.zeros((len(y), m))
    zmid = (zs + ze) / 2
    for j, (sgn, w, f, sh) in enumerate(prof_pts):
        if sgn == 0 or (sgn == -0 and w == 1.0):
            xv = (0.00028 if j < m // 2 else -0.00028) * np.ones_like(y)
        else:
            xv = sgn * (hs - f * fd)
        prof[:, j, 0] = xv
        prof[:, j, 1] = zs + w * (ze - zs) - zmid
        W[:, j] = w
    sharp = [p_[3] == 1 for p_ in prof_pts]
    C = np.stack([np.zeros_like(y), y, zmid], 1)
    A = np.zeros((len(y), m, 3))
    A[..., 0] = y[:, None]
    A[..., 1] = W
    A[..., 2] = (ze - zs)[:, None]
    ch += tube(C, (1, 0, 0), (0, 0, 1), prof, 'blade', sharp=sharp, A=A, iso=True, caps=(True, False))
    return ch, ['grip', 'pommel', 'stud', 'guard', 'blade']


KATANA_AXIS_Z = -0.025  # handle centreline and blade-base centreline (parallel to Y, collinear at the tsuba)


def katana_curves():
    # Forward is +Z in the grip. The spine recedes toward the wielder, leaving
    # the honed +Z bevel on the convex outside and the kissaki on the spine.
    y = np.linspace(0.088, 1.115, 230)
    c = KATANA_AXIS_Z - 0.0525 * ((y - y[0]) / (y[-1] - y[0])) ** 2
    w = np.interp(y, [0.09, 0.2, 0.5, 0.8, 1.0, 1.115], [0.0330, 0.0322, 0.0300, 0.0280, 0.0258, 0.0250])
    zs = c - w / 2
    assert np.isclose(zs[-1], -0.090) and np.all(np.diff(c, 2) < 0)
    tk = np.clip((y - 1.040) / (1.115 - 1.040), 0, 1)
    weff = w * np.sqrt(np.maximum(0, 1 - tk ** 2.0))
    return y, zs, weff, w


def build_katana():
    ch = []
    zh = lambda yy: KATANA_AXIS_Z + 0.0 * np.asarray(yy, float)  # straight handle, parallel to the blade base
    # --- tsuka with geometric diamond wrap
    ys = np.linspace(-0.2780, 0.0600, 124)
    th = 2 * np.pi * np.arange(36) / 36
    a = ys[:, None] / 0.0340 + (th[None, :] + np.pi / 2) / np.pi
    b = ys[:, None] / 0.0340 - (th[None, :] + np.pi / 2) / np.pi
    band = lambda x: 1 - smoothstep(0.17, 0.27, 0.5 - np.abs(np.mod(x, 1.0) - 0.5))
    wrap = np.maximum(band(a), band(b))
    waist = 1 - 0.035 * np.sin(np.pi * (ys - ys[0]) / (ys[-1] - ys[0]))
    rmod = waist[:, None] * (1.0 + 0.055 * wrap - 0.02)
    prof = np.stack([0.0114 * np.cos(th)[None, :] * rmod, 0.0172 * np.sin(th)[None, :] * rmod], -1)
    C = np.stack([np.zeros_like(ys), ys, zh(ys)], 1)
    A = np.zeros((len(ys), len(th), 3))
    A[..., 0] = ys[:, None]
    A[..., 1] = (th / (2 * np.pi))[None, :]
    ch += tube(C, (1, 0, 0), (0, 0, 1), prof, 'tsuka', A=A, max_len=0.2)
    # --- kashira and fuchi
    kas = [(-0.2920, 0.50), (-0.2916, 0.78), (-0.2903, 0.95), (-0.2885, 1.03), (-0.2800, 1.05), (-0.2770, 1.00)]
    ch += lathe(kas, 'fitting', segs=48, origin=(0, 0, zh(-0.285)), sx=0.0114, sz=0.0172, caps=(True, False))
    fuc = [(0.0560, 0.97), (0.0570, 1.05), (0.0790, 1.08), (0.0805, 1.02)]
    ch += lathe(fuc, 'fitting', segs=48, origin=(0, 0, zh(0.068)), sx=0.0114, sz=0.0172, creases=[1, 2])
    # --- gear menuki on both faces
    gth = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    gr = 0.0068 - 0.0016 * (0.5 + 0.5 * np.tanh(5 * np.sin(8 * gth)))
    gear = np.stack([gr * np.cos(gth), gr * np.sin(gth)], 1)
    for sgn in (1, -1):
        o = np.array([0, -0.125, zh(-0.125)])
        ch += extrude(gear, o, (0, 0, 1), (0, 1, 0), (sgn, 0, 0), 0.0098, 0.0128, 'menuki', chamfer=0.0006)
    # --- octagonal punk-gear tsuba
    zt = zh(0.085)
    tth = np.linspace(0, 2 * np.pi, 256, endpoint=False)
    Ro = 0.0357
    ap = Ro * math.cos(math.pi / 8)
    roct = ap / np.cos(np.mod(tth, np.pi / 4) - np.pi / 8)
    teeth = 0.5 + 0.5 * np.tanh(7 * np.sin(32 * tth))
    rt = roct - 0.0024 * (1 - teeth)
    tsuba = np.stack([rt * np.cos(tth), rt * np.sin(tth)], 1)
    ch += extrude(tsuba, (0, 0, zt), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.0800, 0.0898, 'tsuba', chamfer=0.0009,
                  sharp_deg=35)
    # seppa washers
    sth = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    seppa = np.stack([0.0110 * np.cos(sth), 0.0232 * np.sin(sth)], 1)
    for d0, d1 in ((0.0770, 0.0801), (0.0897, 0.0925)):
        ch += extrude(seppa, (0, 0, zt + 0.0015), (1, 0, 0), (0, 0, 1), (0, 1, 0), d0, d1, 'fitting', chamfer=0.0005)
    for k in range(8):
        ang = 2 * np.pi * (k + 0.5) / 8
        for top in (True, False):
            base = np.array([0.0282 * math.cos(ang), 0.0898 if top else 0.0800, zt + 0.0282 * math.sin(ang)])
            dome = [(0.0, 0.0024), (0.0006, 0.0020), (0.0011, 0.0011), (0.0013, 0.0003)]
            ch += lathe(dome, 'rivet', segs=14, origin=base, axis=(0, 1 if top else -1, 0), caps=(False, True))
    # --- habaki collar
    y, zs, weff, w = katana_curves()
    hy = np.linspace(0.0920, 0.1180, 8)
    hzs = np.interp(hy, y, zs)
    hw = np.interp(hy, y, w)
    hth = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    hc, hsn = np.cos(hth), np.sin(hth)
    pp = 4.0
    hxs = np.sign(hc) * np.abs(hc) ** (2 / pp)
    hzz = np.sign(hsn) * np.abs(hsn) ** (2 / pp)
    hprof = np.stack([(0.0056 - 0.0008 * (hy - hy[0]) / (hy[-1] - hy[0]))[:, None] * hxs[None, :],
                      (hw / 2 + 0.0016)[:, None] * hzz[None, :]], -1)
    C = np.stack([np.zeros_like(hy), hy, hzs + hw / 2], 1)
    ch += tube(C, (1, 0, 0), (0, 0, 1), hprof, 'habaki', caps=(False, True))
    # --- curved single-edged blade (edge on +Z, the convex side)
    s = (y - y[0]) / (y[-1] - y[0])
    hs = 0.0034 - 0.0013 * s
    prof_pts = [(0, 0.0, 1, True), (0.72, 0.035, 1, True), (1.0, 0.28, 1, True), (0.80, 0.62, 1, False),
                (0.0, 1.0, 1, True)]
    full = []
    for (f, wv, sg, shp) in prof_pts[:-1]:
        full.append((f, wv, 1, shp))
    full.append((0.0, 1.0, 1, True))
    full.append((0.0, 1.0, -1, True))
    for (f, wv, sg, shp) in reversed(prof_pts[1:-1]):
        full.append((f, wv, -1, shp))
    m = len(full)
    prof = np.zeros((len(y), m, 2))
    W = np.zeros((len(y), m))
    zmid = zs + weff / 2
    for j, (f, wv, sg, shp) in enumerate(full):
        if wv == 1.0:
            xv = sg * 0.00035 * np.ones_like(y)
        else:
            xv = sg * f * hs
        prof[:, j, 0] = xv
        prof[:, j, 1] = zs + wv * weff - zmid
        W[:, j] = wv
    sharp = [e[3] for e in full]
    C = np.stack([np.zeros_like(y), y, zmid], 1)
    A = np.zeros((len(y), m, 3))
    A[..., 0] = y[:, None]
    A[..., 1] = W
    A[..., 2] = weff[:, None]
    ch += tube(C, (1, 0, 0), (0, 0, 1), prof, 'blade', sharp=sharp, A=A, iso=True, max_len=0.30)
    return ch, ['tsuka', 'fitting', 'menuki', 'tsuba', 'rivet', 'habaki', 'blade']


def build_excalibur():
    ch = []
    zc = -0.025
    # --- heavy wheel counter-pommel (axis along X)
    pom = [(-0.0124, 0.0105), (-0.0120, 0.0160), (-0.0106, 0.0212), (-0.0088, 0.0245), (-0.0070, 0.0262),
           (0.0070, 0.0262), (0.0088, 0.0245), (0.0106, 0.0212), (0.0120, 0.0160), (0.0124, 0.0105)]
    ch += lathe(pom, 'pommel', segs=56, origin=(0, -0.2660, zc), axis=(1, 0, 0), ex=(0, 1, 0), sx=1.0, sz=1.2,
                caps=(True, True), creases=[4, 5])
    hexp = np.array([(0.0088 * math.cos(a), 0.0088 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 6, endpoint=False) + np.pi / 6])
    for sgn in (1, -1):
        ch += extrude(hexp, (0, -0.2660, zc), (0, 0, 1), (0, 1, 0), (sgn, 0, 0), 0.0118, 0.0145, 'boss', chamfer=0.0007)
    for k in range(8):
        a = 2 * np.pi * (k + 0.5) / 8
        d = np.array([0, math.cos(a), 1.2 * math.sin(a)])
        base = np.array([0, -0.2660, zc]) + 0.0258 * d
        ch += pyramid(base, unit(d), (1, 0, 0), 0.0024, 0.0022, 'stud')
    # --- ferrules + ribbed leather/iron grip
    for y0, y1 in ((-0.2440, -0.2340), (-0.0130, -0.0010)):
        fer = [(y0, 0.94), (y0 + 0.0008, 1.08), (y1 - 0.0008, 1.08), (y1, 0.94)]
        ch += lathe(fer, 'iron', segs=40, origin=(0, 0, zc), sx=0.0098, sz=0.0158, creases=[1, 2])
    rib_y = (-0.205, -0.163, -0.121, -0.079, -0.037)
    ys = np.unique(np.round(np.concatenate([np.linspace(-0.2360, -0.0110, 56)] + [yr + np.linspace(-0.0055, 0.0055, 9) for yr in rib_y]), 6))
    th = 2 * np.pi * np.arange(32) / 32
    ribs = sum(np.exp(-((ys - yr) / 0.0022) ** 2) for yr in (-0.205, -0.163, -0.121, -0.079, -0.037))
    swell = 1 + 0.05 * np.sin(np.pi * (ys - ys[0]) / (ys[-1] - ys[0]))
    r = swell * (1 + 0.11 * ribs)
    prof = np.stack([0.0090 * r[:, None] * np.cos(th)[None, :], 0.0148 * r[:, None] * np.sin(th)[None, :]], -1)
    C = np.stack([np.zeros_like(ys), ys, np.full_like(ys, zc)], 1)
    A = np.zeros((len(ys), len(th), 3))
    A[..., 0] = ys[:, None]
    A[..., 1] = (th / (2 * np.pi))[None, :]
    A[..., 2] = ribs[:, None]
    ch += tube(C, (1, 0, 0), (0, 0, 1), prof, 'grip', A=A)
    # --- aggressive flared crossguard: a swept hexagonal bar, tips at z -0.1586 / +0.1086
    dz = np.linspace(-0.1336, 0.1336, 121)
    u = np.abs(dz) / 0.1336
    gy = 0.0185 + 0.0745 * u ** 2.1
    Cg = np.stack([np.zeros_like(dz), gy, zc + dz], 1)
    EXd, EZd = frame_along(Cg, (1, 0, 0))
    taper = np.where(u > 0.86, 1 - 0.78 * (np.clip(u - 0.86, 0, None) / 0.14) ** 1.3, 1.0)
    tx = (0.0100 - 0.0050 * u) * taper
    ty = (0.0100 - 0.0052 * u) * taper
    hexs = np.array([(1, 0), (0.55, 1), (-0.55, 1), (-1, 0), (-0.55, -1), (0.55, -1)])
    prof = np.stack([hexs[None, :, 0] * tx[:, None], hexs[None, :, 1] * ty[:, None]], -1)
    A = np.zeros((len(dz), 6, 3))
    A[..., 0] = dz[:, None]
    A[..., 1] = u[:, None]
    ch += tube(Cg, EXd, EZd, prof, 'crossguard', sharp=[True] * 6, A=A, caps=(True, True))
    # ecusson / langet block with crimson enamel boss
    ecu = [(0.0, -0.0080), (0.0205, 0.0120), (0.0165, 0.0400), (0.0, 0.0700), (-0.0165, 0.0400), (-0.0205, 0.0120)]
    ch += extrude(ecu, (0, 0, zc), (0, 0, 1), (0, 1, 0), (1, 0, 0), -0.0104, 0.0104, 'crossguard', chamfer=0.0016)
    gem = np.array([(0.0058 * math.cos(a), 0.0058 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 6, endpoint=False)])
    for sgn in (1, -1):
        ch += extrude(gem, (0, 0.0230, zc), (0, 0, 1), (0, 1, 0), (sgn, 0, 0), 0.0096, 0.0122, 'gem', chamfer=0.0008)
    # --- double-edged war blade with central fuller
    y = np.linspace(0.0300, 1.1181, 190)
    hw = np.where(y <= 0.90, 0.0260 - 0.0058 * (y - 0.03) / 0.87,
                  0.0202 * np.maximum(0, 1 - np.clip((y - 0.90) / 0.2181, 0, 1) ** 1.8) ** 0.62)
    Tt = 0.0047 - 0.0019 * (y - 0.03) / 1.09
    fd = 0.0015 * smoothstep(0.075, 0.110, y) * (1 - smoothstep(0.70, 0.80, y))
    qs = [-1, -0.58, -0.40, -0.26, 0, 0.26, 0.40, 0.58, 1]
    xf = [None, 1, 1, 0.8, 1.0, 0.8, 1, 1, None]
    sharp_q = [True, True, False, False, False, False, False, True, True]
    pts = []
    for q, f, sh in zip(qs, xf, sharp_q):
        pts.append((q, f, 1, sh))
    for q, f, sh in reversed(list(zip(qs, xf, sharp_q))):
        pts.append((q, f, -1, sh))
    m = len(pts)
    prof = np.zeros((len(y), m, 2))
    Q = np.zeros((len(y), m))
    for j, (q, f, sg, sh) in enumerate(pts):
        if f is None:
            xv = sg * 0.00035 * np.ones_like(y)
        elif abs(q) < 0.39:
            xv = sg * (Tt - fd * f)
        else:
            xv = sg * Tt
        prof[:, j, 0] = xv
        prof[:, j, 1] = q * hw
        Q[:, j] = q
    C = np.stack([np.zeros_like(y), y, np.full_like(y, zc)], 1)
    A = np.zeros((len(y), m, 3))
    A[..., 0] = y[:, None]
    A[..., 1] = Q
    A[..., 2] = hw[:, None]
    ch += tube(C, (1, 0, 0), (0, 0, 1), prof, 'blade', sharp=[p[3] for p in pts], A=A, iso=True, max_len=0.30,
               caps=(True, False))
    return ch, ['pommel', 'boss', 'stud', 'iron', 'grip', 'crossguard', 'gem', 'blade']


def cyber_curves():
    yb = np.array([0.118, 0.175, 0.225, 0.275, 0.325, 0.375, 0.425, 0.475, 0.525, 0.575, 0.625, 0.675, 0.725, 0.775,
                   0.825, 0.875, 0.925, 0.975, 1.025, 1.060])
    L = np.array([0.0040, 0.0060, 0.0098, 0.0125, 0.0160, 0.0193, 0.0226, 0.0256, 0.0278, 0.0298, 0.0313, 0.0318,
                  0.0318, 0.0305, 0.0280, 0.0243, 0.0198, 0.0140, 0.0060, -0.0010]) + 0.0010
    U = np.array([0.0500, 0.0510, 0.0550, 0.0598, 0.0630, 0.0665, 0.0700, 0.0720, 0.0745, 0.0760, 0.0765, 0.0767,
                  0.0765, 0.0760, 0.0740, 0.0720, 0.0682, 0.0628, 0.0560, 0.0500]) - 0.0010
    y1 = np.linspace(0.118, 1.060, 200)
    k = np.ones(5) / 5
    Ls = np.interp(y1, yb, L)
    Us = np.interp(y1, yb, U)
    Ls = np.convolve(np.pad(Ls, 2, mode='edge'), k, 'valid')
    Us = np.convolve(np.pad(Us, 2, mode='edge'), k, 'valid')
    y2 = np.linspace(1.060, 1.118, 24)[1:]
    t = (y2 - 1.060) / 0.058
    L2 = Ls[-1] + (-0.0093 - Ls[-1]) * t
    U2 = Us[-1] + (-0.0093 - Us[-1]) * t
    return np.concatenate([y1, y2]), np.concatenate([Ls, L2]), np.concatenate([Us, U2]), len(y1) - 1


def build_cyberblade():
    ch = []
    zh = lambda yy: 0.0095 + 0.068 * yy
    # --- segmented tech grip (chamfered rectangle, recessed segment rings)
    ys = np.linspace(-0.2700, 0.0060, 260)
    seg = np.mod(ys + 0.2700, 0.0240)
    groove = smoothstep(0.0, 0.0010, seg) * (1 - smoothstep(0.0040, 0.0050, seg))
    groove *= (ys > -0.258) & (ys < -0.004)
    sc = 1 - 0.13 * groove
    hx, hz, chf = 0.0128, 0.0235, 0.0060
    rect = np.array([(hx, -hz + chf), (hx, hz - chf), (hx - chf, hz), (-hx + chf, hz), (-hx, hz - chf),
                     (-hx, -hz + chf), (-hx + chf, -hz), (hx - chf, -hz)])
    prof = rect[None, :, :] * sc[:, None, None]
    C = np.stack([np.zeros_like(ys), ys, zh(ys)], 1)
    A = np.zeros((len(ys), 8, 3))
    A[..., 0] = ys[:, None]
    A[..., 1] = (np.arange(8) / 8)[None, :]
    A[..., 2] = groove[:, None]
    ch += tube(C, (1, 0, 0), (0, 0, 1), prof, 'grip', sharp=[True] * 8, A=A, max_len=0.15)
    # --- angular pommel
    pm = np.array([(0.0140, -0.016), (0.0140, 0.018), (0.0080, 0.0268), (-0.0080, 0.0268), (-0.0140, 0.018),
                   (-0.0140, -0.016), (-0.0060, -0.0268), (0.0060, -0.0268)])
    ch += extrude(pm, (0, 0, zh(-0.281)), (1, 0, 0), (0, 0, 1), (0, 1, 0), -0.2928, -0.2685, 'chassis', chamfer=0.0022)
    # --- guard block, wing fins and knuckle shroud
    gblk = [(-0.0200, 0.0000), (0.0370, 0.0000), (0.0500, 0.0300), (0.0700, 0.0550), (0.0950, 0.0850),
            (0.0978, 0.1000), (0.0800, 0.1120), (0.0560, 0.1180), (0.0300, 0.1260), (0.0050, 0.1300),
            (-0.0150, 0.1280), (-0.0268, 0.1120), (-0.0268, 0.0850), (-0.0220, 0.0400)]
    ch += extrude(gblk, (0, 0, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0), -0.0172, 0.0172, 'chassis', chamfer=0.0024)
    wing = [(-0.0120, 0.0600), (0.0450, 0.0700), (0.0750, 0.0900), (0.0920, 0.1040), (0.0600, 0.1120),
            (0.0200, 0.1180), (-0.0180, 0.1100)]
    ch += extrude(wing, (0, 0, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0), 0.0160, 0.0308, 'wing', chamfer=0.0022)
    ch += extrude(wing, (0, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0), 0.0160, 0.0308, 'wing', chamfer=0.0022)
    ctrl = np.array([(0.044, 0.050), (0.020, 0.058), (-0.030, 0.060), (-0.100, 0.058), (-0.170, 0.056),
                     (-0.225, 0.052), (-0.255, 0.042), (-0.272, 0.026), (-0.280, 0.012)])
    tt = np.linspace(0, 1, 90)
    sy = np.interp(tt, np.linspace(0, 1, len(ctrl)), ctrl[:, 0])
    off = np.interp(tt, np.linspace(0, 1, len(ctrl)), ctrl[:, 1])
    k5 = np.ones(7) / 7
    sy = np.convolve(np.pad(sy, 3, mode='edge'), k5, 'valid')
    off = np.convolve(np.pad(off, 3, mode='edge'), k5, 'valid')
    sz = zh(sy) + off
    Cs = np.stack([np.zeros_like(sy), sy, sz], 1)
    EXd, EZd = frame_along(Cs, (1, 0, 0))
    tap = np.ones_like(sy)
    hexs = np.array([(1, 0), (0.6, 1), (-0.6, 1), (-1, 0), (-0.6, -1), (0.6, -1)])
    prof = np.stack([hexs[None, :, 0] * (0.0062 * tap)[:, None], hexs[None, :, 1] * (0.0030 * tap)[:, None]], -1)
    ch += tube(Cs, EXd, EZd, prof, 'shroud', sharp=[True] * 6, caps=(True, True))
    # --- angular edge-lit blade (edge on +Z), tanto point with a hard crease at the angle
    y, L, U, kcrease = cyber_curves()
    s = (y - y[0]) / (y[-1] - y[0])
    hs = 0.0062 - 0.0020 * s ** 2
    g = 0.0013
    pts = [(0.80, 0.00, 0), (1.0, 0.05, 0), (1.0, 0.28, 0), (1.0, 0.30, 1), (1.0, 0.42, 1), (1.0, 0.44, 0),
           (0.95, 0.62, 0), (None, 1.0, 0)]
    full = [(f, w, gg, 1) for (f, w, gg) in pts] + [(f, w, gg, -1) for (f, w, gg) in reversed(pts)]
    m = len(full)
    prof = np.zeros((len(y), m, 2))
    Wm = np.zeros((len(y), m))
    zmid = (L + U) / 2
    for j, (f, w, gg, sg) in enumerate(full):
        if f is None:
            xv = sg * 0.0004 * np.ones_like(y)
        else:
            xv = sg * (f * hs - gg * g)
        prof[:, j, 0] = xv
        prof[:, j, 1] = L + w * (U - L) - zmid
        Wm[:, j] = w
    C = np.stack([np.zeros_like(y), y, zmid], 1)
    A = np.zeros((len(y), m, 3))
    A[..., 0] = y[:, None]
    A[..., 1] = Wm
    A[..., 2] = (U - L)[:, None]
    ch += tube(C, (1, 0, 0), (0, 0, 1), prof, 'blade', sharp=[True] * m, A=A, iso=True, max_len=0.30,
               row_breaks=[kcrease], caps=(True, False))
    return ch, ['grip', 'chassis', 'wing', 'shroud', 'blade']


def build_shieldgrenade():
    ch = []
    low = [(-0.1069, 0.0036), (-0.1064, 0.0070), (-0.1052, 0.0091), (-0.1030, 0.0100), (-0.0990, 0.0102),
           (-0.0978, 0.0140), (-0.0948, 0.0149), (-0.0922, 0.0141), (-0.0908, 0.0108), (-0.0790, 0.0112),
           (-0.0748, 0.0150), (-0.0716, 0.0190), (-0.0702, 0.0229), (-0.0690, 0.0241), (-0.0632, 0.0241),
           (-0.0627, 0.0228), (-0.0606, 0.0228), (-0.0601, 0.0241), (-0.0543, 0.0241), (-0.0538, 0.0228),
           (-0.0517, 0.0228), (-0.0512, 0.0241), (-0.0444, 0.0241), (-0.0428, 0.0222), (-0.0412, 0.0196),
           (-0.0410, 0.0120)]
    ch += lathe(low, 'cap', segs=48, caps=(True, False), creases=[4, 5, 7, 8, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24])
    top = [(0.0222, 0.0120), (0.0224, 0.0196), (0.0236, 0.0236), (0.0248, 0.0245), (0.0300, 0.0245),
           (0.0305, 0.0232), (0.0322, 0.0232), (0.0327, 0.0245), (0.0400, 0.0245), (0.0405, 0.0232),
           (0.0422, 0.0232), (0.0427, 0.0245), (0.0482, 0.0245), (0.0492, 0.0226), (0.0500, 0.0224),
           (0.0503, 0.0231), (0.0560, 0.0231), (0.0566, 0.0212), (0.0590, 0.0196), (0.0620, 0.0170),
           (0.0640, 0.0132), (0.0650, 0.0090), (0.0652, 0.0064), (0.0656, 0.0060), (0.0660, 0.0040)]
    ch += lathe(top, 'cap', segs=48, caps=(False, True),
                creases=[1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 22, 23])
    # hexagonal energy core (vertex on +X) between the caps
    hexc = np.array([(0.0168 * math.cos(a), 0.0168 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 6, endpoint=False)])
    ys = np.linspace(-0.0412, 0.0224, 24)
    C = np.stack([np.zeros_like(ys), ys, np.zeros_like(ys)], 1)
    A = np.zeros((len(ys), 6, 3))
    A[..., 0] = ys[:, None]
    A[..., 1] = (np.arange(6) / 6)[None, :]
    ch += tube(C, (1, 0, 0), (0, 0, 1), hexc, 'core', sharp=[True] * 6, A=A)
    # six armoured struts at the hex vertices
    for k in range(6):
        a = 2 * np.pi * k / 6
        e1 = np.array([math.cos(a), 0, math.sin(a)])
        e2 = np.array([-math.sin(a), 0, math.cos(a)])
        strut = [(0.0148, -0.0030), (0.0246, -0.0034), (0.0246, 0.0034), (0.0148, 0.0030)]
        ch += extrude(strut, (0, 0, 0), e1, e2, (0, 1, 0), -0.0432, 0.0240, 'strut', chamfer=0.0008, A_tag=k)
    # status LEDs (-X side) and spoon lever (+X side) with hinge pin
    for ang in (150, 180, 210):
        a = math.radians(ang)
        d = np.array([math.cos(a), 0, math.sin(a)])
        dome = [(0.0, 0.0019), (0.0005, 0.0017), (0.0009, 0.0011), (0.0011, 0.0003)]
        ch += lathe(dome, 'led', segs=16, origin=d * 0.0243 + np.array([0, 0.0363, 0]), axis=d, caps=(False, True))
    path = np.array([(0.0196, 0.0588), (0.0238, 0.0572), (0.0270, 0.0532), (0.0285, 0.0470), (0.0289, 0.0300),
                     (0.0290, 0.0100), (0.0289, -0.0100), (0.0282, -0.0220), (0.0268, -0.0300)])
    tt = np.linspace(0, 1, 40)
    pth = np.stack([np.interp(tt, np.linspace(0, 1, len(path)), path[:, 0]),
                    np.interp(tt, np.linspace(0, 1, len(path)), path[:, 1])], 1)
    k5 = np.ones(5) / 5
    pth = np.stack([np.convolve(np.pad(pth[:, i], 2, mode='edge'), k5, 'valid') for i in range(2)], 1)
    Cs = np.stack([pth[:, 0], pth[:, 1], np.zeros(len(tt))], 1)
    EXd, EZd = frame_along(Cs, (0, 0, 1))
    sp = np.array([(0.0060, -0.0009), (0.0060, 0.0009), (-0.0060, 0.0009), (-0.0060, -0.0009)])
    A = np.zeros((len(tt), 4, 3))
    A[..., 0] = tt[:, None]
    ch += tube(Cs, EXd, EZd, sp, 'spoon', sharp=[True] * 4, A=A, caps=(True, True))
    pin = [(-0.0072, 0.0016), (0.0072, 0.0016)]
    ch += lathe(pin, 'cap', segs=16, origin=(0.0200, 0.0585, 0), axis=(0, 0, 1), caps=(True, True))
    return ch, ['cap', 'core', 'strut', 'led', 'spoon']


FRAG_C = np.array([0.005, 0.0, 0.0])


def frag_r0(y):
    yc, ry, R, p = -0.0110, 0.0575, 0.0490, 2.4
    t = np.clip((y - yc) / ry, -1, 1)
    return R * np.maximum(0, 1 - np.abs(t) ** p) ** (1 / p)


FRAG_ROWS = np.linspace(-0.0570, 0.0340, 6)


def frag_waffle(y, th, r0):
    """Groove mask (0 face .. 1 groove centre) of the cast segment grid."""
    cols = 8
    dth = np.abs(np.mod(th * cols / (2 * np.pi) + 0.5, 1.0) - 0.5) * (2 * np.pi / cols)
    d_th = dth * r0
    d_y = np.min(np.abs(y[..., None] - FRAG_ROWS), axis=-1)
    gv = (1 - smoothstep(0.0011, 0.0025, d_th)) * smoothstep(FRAG_ROWS[0] - 0.002, FRAG_ROWS[0] + 0.001, y) \
        * (1 - smoothstep(FRAG_ROWS[-1] - 0.001, FRAG_ROWS[-1] + 0.002, y))
    gh = (1 - smoothstep(0.0011, 0.0025, d_y))
    return np.maximum(gv, gh)


def build_frag():
    ch = []
    ny, nt = 88, 96
    y = np.linspace(-0.0682, 0.0462, ny)
    th = 2 * np.pi * np.arange(nt + 1) / nt
    Y, TH = np.meshgrid(y, th, indexing='ij')
    r0 = frag_r0(Y)
    gr = frag_waffle(Y, TH, r0)
    inside = smoothstep(FRAG_ROWS[0] - 0.006, FRAG_ROWS[0] - 0.002, Y) * (1 - smoothstep(FRAG_ROWS[-1] + 0.002, FRAG_ROWS[-1] + 0.006, Y))
    r = r0 - 0.0032 * gr * inside
    G = np.stack([FRAG_C[0] + r * np.cos(TH), Y, FRAG_C[2] + r * np.sin(TH)], -1)
    A = np.stack([Y, TH / (2 * np.pi), gr * inside], -1)
    refs = np.stack([np.full_like(Y, FRAG_C[0]), np.full_like(Y, -0.011), np.zeros_like(Y)], -1)
    c = grid_chart(G, 'body', ('refs', refs), A=A, wrap_v=True, iso_t=True)
    ch.append(c)
    base = [(-0.0702, 0.0), (-0.0702, 0.0062), (-0.0698, 0.0084), (-0.0690, 0.0098), (-0.0660, 0.0104),
            (-0.0650, 0.0112)]
    ch += lathe(base, 'fuse', segs=40, origin=FRAG_C, creases=[1, 3, 4])
    neck = [(0.0436, 0.0146), (0.0441, 0.0153), (0.0468, 0.0153), (0.0473, 0.0140), (0.0478, 0.0120),
            (0.0500, 0.0120), (0.0503, 0.0128), (0.0512, 0.0128), (0.0515, 0.0120), (0.0524, 0.0120),
            (0.0527, 0.0128), (0.0536, 0.0128), (0.0539, 0.0120), (0.0572, 0.0118), (0.0577, 0.0104),
            (0.0654, 0.0104), (0.0662, 0.0088), (0.0667, 0.0)]
    ch += lathe(neck, 'fuse', segs=40, origin=FRAG_C, creases=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16])
    path = np.array([(0.0120, 0.0684), (-0.0040, 0.0686), (-0.0210, 0.0683), (-0.0325, 0.0632), (-0.0402, 0.0520),
                     (-0.0452, 0.0380), (-0.0482, 0.0220), (-0.0497, 0.0050), (-0.0492, -0.0120), (-0.0472, -0.0230)])
    tt = np.linspace(0, 1, 48)
    pth = np.stack([np.interp(tt, np.linspace(0, 1, len(path)), path[:, i]) for i in range(2)], 1)
    k5 = np.ones(7) / 7
    pth = np.stack([np.convolve(np.pad(pth[:, i], 3, mode='edge'), k5, 'valid') for i in range(2)], 1)
    Cs = np.stack([pth[:, 0], pth[:, 1], np.zeros(len(tt))], 1)
    EXd, EZd = frame_along(Cs, (0, 0, 1))
    zz = np.linspace(-0.0085, 0.0085, 9)
    chan = 0.0009 * (1 - (zz / 0.0085) ** 2)
    outer = [(z, 0.0008 - c) for z, c in zip(zz, chan)]
    inner = [(z, -0.0008 - c) for z, c in zip(zz[::-1], chan[::-1])]
    sp = np.array(outer + inner)
    sharp = [k in (0, 8, 9, 17) for k in range(18)]
    A = np.zeros((len(tt), 18, 3))
    A[..., 0] = tt[:, None]
    A[..., 1] = np.concatenate([zz, zz[::-1]])[None, :] / 0.0085
    ch += tube(Cs, EXd, EZd, sp, 'spoon', sharp=sharp, A=A, caps=(True, True))
    pin = [(-0.0135, 0.0011), (0.0170, 0.0011)]
    ch += lathe(pin, 'ring', segs=12, origin=FRAG_C + np.array([0, 0.0606, 0]), axis=(0, 0, 1), caps=(True, True))
    ch += torus_tube(FRAG_C + np.array([0, 0.0560, 0.0268]), (1, 0, 0), 0.0094, 0.0013, 'ring')
    return ch, ['body', 'fuse', 'spoon', 'ring']


# ======================================================================================================== atlas
def pack(charts, size, gutter):
    boxes = []
    for i, c in enumerate(charts):
        w, h = float(c.size[0]), float(c.size[1])
        rot = h > w
        boxes.append((i, (h, w) if rot else (w, h), rot))
    total = sum(max(b[1][0], 1e-5) * max(b[1][1], 1e-5) for b in boxes)
    lo, hi = 10.0, math.sqrt(size * size / max(total, 1e-9)) * 1.2
    best = None
    for _ in range(26):
        sc = (lo + hi) / 2
        res = _shelf(boxes, sc, size, gutter)
        if res is None:
            hi = sc
        else:
            lo = sc
            best = (sc, res)
    if best is None:
        raise RuntimeError('atlas packing failed')
    return best


def _shelf(boxes, sc, size, gutter):
    order = sorted(boxes, key=lambda b: -(b[1][1]))
    x = y = 0
    row_h = 0
    out = {}
    for i, (w, h), rot in order:
        pw = int(math.ceil(w * sc)) + 2 * gutter + 1
        ph = int(math.ceil(h * sc)) + 2 * gutter + 1
        if pw > size:
            return None
        if x + pw > size:
            y += row_h
            x = 0
            row_h = 0
        if y + ph > size:
            return None
        out[i] = (x + gutter, y + gutter, rot)
        x += pw
        row_h = max(row_h, ph)
    return out


def chart_pixels(c, place, sc):
    ox, oy, rot = place
    s, t = c.ST[:, 0], c.ST[:, 1]
    if rot:
        return np.stack([ox + 0.5 + t * sc, oy + 0.5 + s * sc], 1)
    return np.stack([ox + 0.5 + s * sc, oy + 0.5 + t * sc], 1)


# ======================================================================================================== raster
def raster(px, attr, ids, W, H, out, idbuf):
    for t in range(len(px)):
        (x0, y0), (x1, y1), (x2, y2) = px[t]
        xmin = max(int(math.floor(min(x0, x1, x2) - 0.5)), 0)
        xmax = min(int(math.ceil(max(x0, x1, x2) - 0.5)), W - 1)
        ymin = max(int(math.floor(min(y0, y1, y2) - 0.5)), 0)
        ymax = min(int(math.ceil(max(y0, y1, y2) - 0.5)), H - 1)
        if xmax < xmin or ymax < ymin:
            continue
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-12:
            continue
        X, Y = np.meshgrid(np.arange(xmin, xmax + 1) + 0.5, np.arange(ymin, ymax + 1) + 0.5)
        l0 = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / den
        l1 = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / den
        l2 = 1 - l0 - l1
        mk = (l0 >= -1e-3) & (l1 >= -1e-3) & (l2 >= -1e-3)
        if not mk.any():
            continue
        a = attr[t]
        sub = out[ymin:ymax + 1, xmin:xmax + 1]
        sub[mk] = l0[mk, None] * a[0] + l1[mk, None] * a[1] + l2[mk, None] * a[2]
        idbuf[ymin:ymax + 1, xmin:xmax + 1][mk] = ids[t]


def dilate(buf, idb, iters):
    """Fill unassigned texels (id<0) from assigned 8-neighbours, repeatedly. Edits in place."""
    H, W = idb.shape
    for _ in range(iters):
        empty = idb < 0
        if not empty.any():
            break
        acc = np.zeros_like(buf)
        cnt = np.zeros((H, W), np.float32)
        nid = np.full((H, W), -1, np.int32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                sid = np.full((H, W), -1, np.int32)
                sb = np.zeros_like(buf)
                ys0, ys1 = max(dy, 0), H + min(dy, 0)
                xs0, xs1 = max(dx, 0), W + min(dx, 0)
                sid[ys0:ys1, xs0:xs1] = idb[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
                sb[ys0:ys1, xs0:xs1] = buf[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
                ok = (sid >= 0) & empty
                acc[ok] += sb[ok]
                cnt[ok] += 1
                nid = np.where(ok & (nid < 0), sid, nid)
        fill = empty & (cnt > 0)
        buf[fill] = acc[fill] / cnt[fill, None]
        idb[fill] = nid[fill]


def box_blur(img, r):
    if r < 1:
        return img
    out = img.astype(np.float32)
    for ax in (0, 1):
        pad = [(0, 0)] * out.ndim
        pad[ax] = (r + 1, r)
        p = np.pad(out, pad, mode='edge')
        cs = np.cumsum(p, axis=ax, dtype=np.float64)
        n = out.shape[ax]
        a = np.take(cs, np.arange(2 * r + 1, 2 * r + 1 + n), axis=ax)
        b = np.take(cs, np.arange(0, n), axis=ax)
        out = ((a - b) / (2 * r + 1)).astype(np.float32)
    return out


class Bake:
    pass


def bake(charts, mats, size, gutter, log):
    sc, places = pack(charts, size, gutter)
    W = H = size
    C = 12
    buf = np.zeros((H, W, C), np.float32)
    idb = np.full((H, W), -1, np.int32)
    uv_all = []
    for ci, c in enumerate(charts):
        pxl = chart_pixels(c, places[ci], sc)
        uv_all.append(pxl)
        attr = np.concatenate([c.P, c.N, c.A, c.ST, np.full((len(c.P), 1), mats.index(c.mat))], 1)
        raster(pxl[c.T], attr[c.T], np.full(len(c.T), ci, np.int32), W, H, buf, idb)
    orig = idb >= 0
    log(f'    atlas {size}px  {sc:.0f} px/m ({1000 / sc:.3f} mm/px)  charts {len(charts)}  coverage {orig.mean() * 100:.1f}%')
    # crease mask (hard edges between charts) for edge wear
    crease = np.zeros((H, W), bool)
    keyd = {}
    q = lambda p: tuple(np.round(p / 2e-5).astype(np.int64))
    bnd = []
    for ci, c in enumerate(charts):
        e = np.concatenate([c.T[:, [0, 1]], c.T[:, [1, 2]], c.T[:, [2, 0]]])
        es = np.sort(e, 1)
        u, inv, cnt = np.unique(es, axis=0, return_inverse=True, return_counts=True)
        once = u[cnt == 1]
        for a, b in once:
            k = tuple(sorted((q(c.P[a]), q(c.P[b]))))
            keyd.setdefault(k, []).append((ci, a, b))
            bnd.append((ci, a, b, k))
    for ci, a, b, k in bnd:
        c = charts[ci]
        smooth = False
        for cj, a2, b2 in keyd[k]:
            if cj == ci and {a2, b2} == {a, b}:
                continue
            c2 = charts[cj]
            na = c2.N[a2] if q(c2.P[a2]) == q(c.P[a]) else c2.N[b2]
            nb = c2.N[b2] if q(c2.P[b2]) == q(c.P[b]) else c2.N[a2]
            if np.dot(na, c.N[a]) > 0.92 and np.dot(nb, c.N[b]) > 0.92:
                smooth = True
                break
        if smooth:
            continue
        p0, p1 = uv_all[ci][a], uv_all[ci][b]
        n = int(np.ceil(np.linalg.norm(p1 - p0) * 2)) + 2
        tt = np.linspace(0, 1, n)[:, None]
        pp = (p0 + (p1 - p0) * tt - 0.5)
        xi = np.clip(np.round(pp[:, 0]).astype(int), 0, W - 1)
        yi = np.clip(np.round(pp[:, 1]).astype(int), 0, H - 1)
        okk = idb[yi, xi] == ci
        crease[yi[okk], xi[okk]] = True
    R = int(np.clip(round(0.0022 * sc), 3, 18))
    dist = np.where(crease, 0.0, np.inf).astype(np.float32)
    front = crease.copy()
    for k in range(1, R + 1):
        nf = np.zeros_like(front)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            sf = np.roll(np.roll(front, dy, 0), dx, 1)
            sid = np.roll(np.roll(idb, dy, 0), dx, 1)
            nf |= sf & (sid == idb) & ~np.isfinite(dist) & orig
        dist[nf] = k
        front = nf
    edge_m = np.where(np.isfinite(dist), dist / sc, 1.0)
    # gutter dilation
    edge_buf = edge_m[..., None].astype(np.float32)
    full = np.concatenate([buf, edge_buf], 2)
    dilate(full, idb, gutter + 3)
    B = Bake()
    B.size, B.sc, B.mpp, B.orig, B.idb = size, sc, 1.0 / sc, orig, idb
    B.valid = idb >= 0
    B.P, B.N, B.A, B.ST = full[..., 0:3], unit(full[..., 3:6]), full[..., 6:9], full[..., 9:11]
    B.mid = np.where(B.valid, np.round(full[..., 11]).astype(np.int32), -1)
    B.edge_m = full[..., 12]
    B.uv_px = uv_all
    B.places = places
    # AO from splatted depth maps
    t0 = time.time()
    B.ao = ambient_occlusion(B)
    log(f'    AO {time.time() - t0:.1f}s')
    return B


def fib_dirs(n):
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = np.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.cos(phi), np.sin(th) * np.sin(phi)], 1)


def ambient_occlusion(B, ndirs=48):
    pts = B.P[B.orig]
    if len(pts) > 1_500_000:
        pts = pts[:: int(math.ceil(len(pts) / 1_500_000))]
    vm = B.valid
    P = B.P[vm]
    N = B.N[vm]
    c = pts.mean(0)
    rad = np.linalg.norm(pts - c, axis=1).max() * 1.02
    res = int(np.clip(2 * rad / 0.0012, 160, 900))
    pix = 2 * rad / res
    vis = np.zeros(len(P), np.float32)
    wsum = np.zeros(len(P), np.float32)
    for d in fib_dirs(ndirs):
        e1, e2 = perp(d)
        u = ((pts - c) @ e1 + rad) / pix
        v = ((pts - c) @ e2 + rad) / pix
        z = (pts - c) @ d
        ui = np.clip(u.astype(int), 0, res - 1)
        vi = np.clip(v.astype(int), 0, res - 1)
        dm = np.full(res * res, -np.inf, np.float32)
        np.maximum.at(dm, vi * res + ui, z.astype(np.float32))
        dm = dm.reshape(res, res)
        w = np.clip(N @ d, 0, None).astype(np.float32)
        act = w > 0
        if not act.any():
            continue
        Pa = P[act]
        ua = np.clip((((Pa - c) @ e1 + rad) / pix).astype(int), 0, res - 1)
        va = np.clip((((Pa - c) @ e2 + rad) / pix).astype(int), 0, res - 1)
        za = (Pa - c) @ d
        cosang = w[act]
        bias = pix * (1.5 + np.minimum(3.0, np.sqrt(np.maximum(0, 1 - cosang ** 2)) / np.maximum(cosang, 0.2)))
        occ = dm[va, ua] > za + bias
        vis[act] += w[act] * (~occ)
        wsum[act] += w[act]
    ao = np.ones(B.valid.shape, np.float32)
    ao[vm] = np.where(wsum > 0, vis / np.maximum(wsum, 1e-6), 1)
    return np.clip(box_blur(ao, 1), 0, 1)


# ======================================================================================================== paint helpers
class Paint:
    def __init__(self, B):
        H = W = B.size
        self.base = np.zeros((H, W, 3), np.float32)
        self.metal = np.zeros((H, W), np.float32)
        self.smooth = np.full((H, W), 0.5, np.float32)
        self.height = np.zeros((H, W), np.float32)
        self.emis = np.zeros((H, W, 3), np.float32)

    def set(self, m, base=None, metal=None, smooth=None, height=None, emis=None):
        if base is not None:
            self.base[m] = np.broadcast_to(base, self.base.shape)[m] if np.ndim(base) == 3 else base
        if metal is not None:
            self.metal[m] = np.broadcast_to(metal, self.metal.shape)[m] if np.ndim(metal) == 2 else metal
        if smooth is not None:
            self.smooth[m] = np.broadcast_to(smooth, self.smooth.shape)[m] if np.ndim(smooth) == 2 else smooth
        if height is not None:
            self.height[m] = np.broadcast_to(height, self.height.shape)[m] if np.ndim(height) == 2 else height
        if emis is not None:
            self.emis[m] = np.broadcast_to(emis, self.emis.shape)[m] if np.ndim(emis) == 3 else emis


def zone(B, mats, name):
    return B.mid == mats.index(name)


def wear_mask(B, P, width, seed, rough=0.5):
    """Edge wear: 1 on worn convex edges, breaking up with noise."""
    e = 1 - smoothstep(0.0, width, B.edge_m)
    n = fbm(P, 900.0, 3, seed)
    return np.clip(smoothstep(0.35, 0.75, e * (0.6 + rough * n) + 0.25 * (n - 0.5)), 0, 1)


def grime(B, P, seed):
    return np.clip((1 - B.ao) * 1.4 + 0.4 * (fbm(P, 160.0, 4, seed) - 0.5), 0, 1)


def brushed(P, axis, seed, f_along=60.0, f_across=6000.0):
    axis = unit(np.asarray(axis, float))
    e1, e2 = perp(axis)
    q = np.stack([P @ axis * f_along, P @ e1 * f_across, P @ e2 * f_across], -1)
    return vnoise(q, 1.0, seed)


def scratches(P, seed, freq=420.0, density=0.985):
    """Thin random scratches: ridged anisotropic noise in a few random orientations."""
    out = np.zeros(P.shape[:-1], np.float32)
    rng = np.random.default_rng(seed)
    for k in range(3):
        d = unit(rng.normal(size=3))
        e1, e2 = perp(d)
        q = np.stack([P @ d * freq * 0.08, P @ e1 * freq, P @ e2 * freq], -1)
        n = vnoise(q, 1.0, seed + 31 * k)
        out = np.maximum(out, smoothstep(density, 1.0, 1 - np.abs(2 * n - 1)) * smoothstep(0.55, 0.7, vnoise(P, 40.0, seed + 5 * k)))
    return out


def paint_cut(m, mask):
    return m & mask


# ======================================================================================================== paint: knife
def paint_knife(B, mats, P_):
    pp = Paint(B)
    P, N, A = B.P, B.N, B.A
    # grip: black paracord wrap with crimson tracer, diamond weave
    g = zone(B, mats, 'grip')
    y, th = A[..., 0], A[..., 1]
    u = y / 0.0105
    a = u + th * 6.0
    b = u - th * 6.0
    cord = lambda x: np.abs(np.mod(x, 1.0) - 0.5) * 2
    over = np.mod(np.floor(a) + np.floor(b), 2) == 0
    hA = 1 - cord(a) ** 2
    hB = 1 - cord(b) ** 2
    h = np.where(over, np.maximum(hA, 0.7 * hB), np.maximum(hB, 0.7 * hA))
    fib = vnoise(np.stack([a * 3, b * 3, y * 4000], -1), 1.0, 3)
    tracer = (np.mod(np.floor(a), 5) == 0) & over
    base = mix(np.array([0.055, 0.058, 0.060]), np.array([0.13, 0.135, 0.13]), h * 0.6 + 0.4 * fib)
    base = np.where(tracer[..., None], mix(CRIMSON * 0.55, CRIMSON * 0.9, h), base)
    dirt = grime(B, P, 7)
    base = mix(base, np.array([0.09, 0.075, 0.06]), dirt * 0.5)
    pp.set(g, base=base, metal=0.0, smooth=0.18 + 0.15 * h, height=0.00055 * h + 0.00008 * fib)
    # pommel + studs: gunmetal with bright polished stud tips and crimson paint
    pm = zone(B, mats, 'pommel') | zone(B, mats, 'stud')
    st = zone(B, mats, 'stud')
    w = wear_mask(B, P, 0.0012, 11)
    gm = np.array([0.20, 0.205, 0.215]) + 0.06 * (fbm(P, 700.0, 3, 9)[..., None] - 0.5)
    base = mix(gm, np.array([0.66, 0.66, 0.68]), w)
    pm_paint = pm & (P[..., 1] > -0.1215) & ~st
    base = np.where((pm_paint & (w < 0.4))[..., None], CRIMSON * 0.8, base)
    pp.set(pm, base=base, metal=np.where(pm_paint & (w < 0.4), 0.0, 0.95), smooth=0.45 + 0.4 * w,
           height=0.00004 * fbm(P, 2500.0, 2, 4))
    pp.set(st, base=mix(np.array([0.62, 0.62, 0.64]), np.array([0.8, 0.8, 0.82]), w), metal=1.0, smooth=0.8)
    # guard: blackened steel, crimson-painted quillon with worn edges, skull stencil
    gd = zone(B, mats, 'guard')
    w = wear_mask(B, P, 0.0015, 13)
    zz = P[..., 2]
    painted = zz < -0.034
    bs = np.array([0.15, 0.155, 0.17]) + 0.05 * (fbm(P, 500.0, 3, 21)[..., None] - 0.5)
    base = np.where(painted[..., None], CRIMSON * (0.72 + 0.1 * fbm(P, 800.0, 2, 2)[..., None]), bs)
    base = mix(base, np.array([0.62, 0.63, 0.65]), w)
    sk_u = (zz + 0.0005 - 0.0075) / -0.0150
    sk_v = (0.0285 - P[..., 1]) / 0.0175
    side = np.abs(N[..., 0]) > 0.8
    skull = skull_mask(sk_u, sk_v) * (side & (sk_u > 0) & (sk_u < 1) & (sk_v > 0) & (sk_v < 1))
    base = mix(base, VOLT * 0.9, skull * (1 - w))
    met = np.where(painted & (w < 0.5), 0.0, 0.9)
    met = np.where(skull > 0.5, 0.0, met)
    pp.set(gd, base=base, metal=met, smooth=np.where(painted, 0.45, 0.5) + 0.3 * w,
           height=-0.00006 * skull + 0.00003 * fbm(P, 2000.0, 2, 3))
    # blade: blackened flats, satin ground bevels, fuller, paint marks, bolt etch, serration bite
    bl = zone(B, mats, 'blade')
    y, wv = A[..., 0], A[..., 1]
    bevel = wv > 0.455
    br = brushed(P, (0, 1, 0), 41, 40.0, 9000.0)
    fl = np.array([0.11, 0.115, 0.125]) * (0.85 + 0.3 * br[..., None])
    ground = np.array([0.56, 0.57, 0.59]) * (0.85 + 0.25 * brushed(P, (0, 0.3, 1), 42, 50.0, 7000.0)[..., None])
    base = np.where(bevel[..., None], ground, fl)
    edge_hone = smoothstep(0.93, 0.995, wv)
    base = mix(base, np.array([0.78, 0.78, 0.8]), edge_hone)
    sc = scratches(P, 77, 600.0)
    base = mix(base, np.array([0.5, 0.5, 0.52]), sc * 0.7 * (~bevel))
    w = wear_mask(B, P, 0.0010, 15)
    # crimson stripe near the guard and volt drip marks; worn
    stripe = (y > 0.040) & (y < 0.052) & ~bevel
    wornp = fbm(P, 1100.0, 3, 61)
    paintm = stripe & (wornp > 0.38)
    drips = (~bevel) & (wv < 0.42) & (y > 0.120) & (y < 0.150) & (np.mod(wv * 9 + 0.3 * vnoise(P, 900.0, 2), 1) < 0.22) & (wornp > 0.42)
    side = np.abs(N[..., 0]) > 0.5
    bolt_u = (wv - 0.05) / 0.30
    bolt_v = (0.112 - y) / -0.040
    bolt = bolt_mask(bolt_u, bolt_v) & (~bevel) & side & (P[..., 0] > 0)
    base = np.where(paintm[..., None], CRIMSON * 0.85, base)
    base = np.where(drips[..., None], VOLT * 0.85, base)
    base = np.where(bolt[..., None], np.array([0.42, 0.43, 0.45]), base)
    base = mix(base, np.array([0.70, 0.71, 0.73]), w * 0.8)
    met = np.where(bevel, 1.0, 0.75)
    met = np.where(paintm | drips, 0.0, met)
    smooth = np.where(bevel, 0.75, 0.55) + 0.2 * edge_hone
    smooth = np.where(paintm | drips, 0.5, smooth)
    hgt = 0.000012 * br - 0.00005 * bolt + 0.00004 * (paintm | drips) - 0.00002 * sc
    pp.set(bl, base=base, metal=met, smooth=smooth, height=hgt)
    return pp


# ======================================================================================================== paint: katana
def paint_katana(B, mats, P_):
    pp = Paint(B)
    P, N, A = B.P, B.N, B.A
    # tsuka: distressed crimson ito over black samegawa
    ts = zone(B, mats, 'tsuka')
    y, th = A[..., 0], A[..., 1] * 2 * np.pi
    a = y / 0.0340 + (th + np.pi / 2) / np.pi
    b = y / 0.0340 - (th + np.pi / 2) / np.pi
    band = lambda x: 1 - smoothstep(0.17, 0.27, 0.5 - np.abs(np.mod(x, 1.0) - 0.5))
    ba, bb = band(a), band(b)
    top_a = np.mod(np.floor(a + 0.5) + np.floor(b + 0.5), 2) == 0
    cordh = np.where(top_a, np.maximum(ba, 0.6 * bb), np.maximum(bb, 0.6 * ba))
    cord = cordh > 0.3
    weave = vnoise(np.stack([np.where(top_a, a, b) * 40, y * 1500, th * 3], -1), 1.0, 5)
    same = worley(P * np.array([1, 1, 1]), 1400.0, 9)
    samegawa = np.array([0.05, 0.05, 0.055]) + 0.10 * (1 - smoothstep(0.1, 0.5, same))[..., None]
    wornc = fbm(P, 700.0, 4, 23)
    ito = CRIMSON * (0.55 + 0.25 * weave[..., None]) * (0.75 + 0.35 * wornc[..., None])
    ito = mix(ito, np.array([0.25, 0.08, 0.10]), smoothstep(0.55, 0.85, wornc) * 0.8)
    base = np.where(cord[..., None], ito, samegawa)
    base = mix(base, np.array([0.06, 0.05, 0.05]), (1 - B.ao) * 0.8)
    pp.set(ts, base=base, metal=0.0, smooth=np.where(cord, 0.22, 0.4),
           height=0.0006 * cordh + 0.00008 * weave * cord + 0.00012 * (1 - same) * ~cord)
    # fittings (kashira, fuchi, seppa): blackened iron with volt inlay line and worn edges
    ft = zone(B, mats, 'fitting') | zone(B, mats, 'habaki')
    w = wear_mask(B, P, 0.0010, 31)
    ham = worley(P, 900.0, 12)
    iron = np.array([0.12, 0.12, 0.13]) * (0.8 + 0.4 * ham[..., None])
    base = mix(iron, np.array([0.55, 0.55, 0.57]), w)
    hb = zone(B, mats, 'habaki')
    base = np.where(hb[..., None], mix(np.array([0.32, 0.12, 0.10]), np.array([0.75, 0.45, 0.32]), w), base)
    pp.set(ft, base=base, metal=0.95, smooth=0.4 + 0.4 * w, height=0.00006 * ham)
    mk = zone(B, mats, 'menuki') | zone(B, mats, 'rivet')
    w = wear_mask(B, P, 0.0008, 33)
    pp.set(mk, base=mix(VOLT * 0.75, np.array([0.7, 0.72, 0.6]), w), metal=np.where(w > 0.4, 1.0, 0.2), smooth=0.55)
    # tsuba: hammered dark iron, crimson-lacquered gear ring, engraved spokes
    tb = zone(B, mats, 'tsuba')
    zt = -0.0268 + 0.0293 * 0.085
    rr = np.hypot(P[..., 0], P[..., 2] - zt)
    ang = np.arctan2(P[..., 2] - zt, P[..., 0])
    face = np.abs(N[..., 1]) > 0.7
    w = wear_mask(B, P, 0.0012, 35)
    ham = worley(P, 700.0, 14)
    iron = np.array([0.10, 0.10, 0.11]) * (0.75 + 0.6 * ham[..., None])
    ringz = face & (rr > 0.0245) & (rr < 0.0315)
    spokes = face & (rr > 0.013) & (rr < 0.0245) & (np.abs(np.mod(ang * 8 / (2 * np.pi), 1) - 0.5) < 0.09)
    base = np.where(ringz[..., None], CRIMSON * (0.65 + 0.2 * ham[..., None]), iron)
    base = np.where(spokes[..., None], np.array([0.05, 0.05, 0.05]), base)
    base = mix(base, np.array([0.6, 0.6, 0.62]), w)
    pp.set(tb, base=base, metal=np.where(ringz & (w < 0.4), 0.1, 0.9), smooth=0.35 + 0.35 * w,
           height=0.00012 * ham - 0.00012 * spokes + 0.00005 * ringz)
    # blade: dark folded steel with a hammered hamon edge
    bl = zone(B, mats, 'blade')
    y, wv = A[..., 0], A[..., 1]
    warp = fbm(P, 60.0, 3, 41)
    layers = 0.5 + 0.5 * np.sin((y * 90 + warp * 9 + wv * 4) * 2 * np.pi * 0.6)
    fold = smoothstep(0.2, 0.8, layers) * 0.5 + 0.5 * fbm(P * np.array([1, 0.15, 1]), 2400.0, 2, 44)
    hamon = 0.66 + 0.06 * np.sin(y * 2 * np.pi / 0.045) + 0.035 * np.sin(y * 2 * np.pi / 0.017 + 1.3) + 0.04 * (fbm(P, 250.0, 3, 47) - 0.5)
    hz = smoothstep(hamon - 0.02, hamon + 0.02, wv)
    nioi = np.exp(-((wv - hamon) / 0.018) ** 2)
    kissaki = y > 1.040
    dark = np.array([0.10, 0.105, 0.115]) * (0.75 + 0.5 * fold[..., None])
    edge = np.array([0.62, 0.63, 0.65]) * (0.9 + 0.15 * fbm(P, 3000.0, 2, 49)[..., None])
    base = mix(dark, edge, hz)
    base = mix(base, np.array([0.82, 0.83, 0.85]), nioi * 0.5)
    shino = (wv < 0.285) & (wv > 0.03)
    dents = worley(P, 1800.0, 51)
    base = np.where(shino[..., None], base * (0.85 + 0.25 * dents[..., None]), base)
    base = np.where((kissaki & (wv > 0.3))[..., None], mix(base, edge, 0.5), base)
    mune = wv < 0.034
    base = np.where(mune[..., None], np.array([0.18, 0.18, 0.19]), base)
    sc = scratches(P, 88, 500.0, 0.988)
    base = mix(base, np.array([0.55, 0.55, 0.57]), sc * 0.5)
    hgt = 0.00003 * fold + 0.00008 * dents * shino + 0.00002 * nioi - 0.00001 * sc
    pp.set(bl, base=base, metal=mix(0.7, 1.0, hz), smooth=mix(0.55, 0.8, hz) + 0.1 * nioi, height=hgt)
    return pp


# ======================================================================================================== paint: excalibur
def paint_excalibur(B, mats, P_):
    pp = Paint(B)
    P, N, A = B.P, B.N, B.A
    zc = -0.025
    w = wear_mask(B, P, 0.0015, 61)
    steel_dark = np.array([0.20, 0.205, 0.215])
    worn = np.array([0.64, 0.645, 0.66])
    for name in ('pommel', 'iron', 'stud', 'crossguard', 'boss'):
        m = zone(B, mats, name)
        ham = worley(P, 650.0, 63)
        rust = smoothstep(0.62, 0.85, fbm(P, 300.0, 4, 65)) * (1 - B.ao * 0.3)
        base = steel_dark * (0.8 + 0.4 * ham[..., None])
        base = mix(base, np.array([0.22, 0.12, 0.07]), rust * 0.6)
        base = mix(base, worn, w)
        sm = 0.35 + 0.4 * w - 0.2 * rust
        if name == 'crossguard':
            u = A[..., 1]
            stripe = (np.abs(N[..., 0]) > 0.6) & (u > 0.30) & (u < 0.80) & (np.abs(np.mod(u * 10, 1) - 0.5) < 0.16)
            base = np.where((stripe & (w < 0.5))[..., None], CRIMSON * 0.8, base)
            pp.set(m, base=base, metal=np.where(stripe, 0.0, 0.95), smooth=sm, height=0.0001 * ham - 0.00008 * stripe)
        elif name == 'boss':
            rad = np.hypot(P[..., 1] + 0.266, P[..., 2] - zc)
            ring = (rad > 0.0045) & (rad < 0.0060)
            base = np.where((ring & (np.abs(N[..., 0]) > 0.7))[..., None], VOLT * 0.85, base)
            pp.set(m, base=base, metal=np.where(ring, 0.1, 0.95), smooth=sm, height=0.00008 * ham)
        else:
            pp.set(m, base=base, metal=0.95, smooth=sm, height=0.0001 * ham)
    st = zone(B, mats, 'stud')
    pp.set(st, base=mix(np.array([0.55, 0.55, 0.57]), np.array([0.8, 0.8, 0.82]), w), metal=1.0, smooth=0.75)
    gm = zone(B, mats, 'gem')
    facet = fbm(P, 3000.0, 2, 67)
    pp.set(gm, base=CRIMSON * (0.55 + 0.3 * facet[..., None]), metal=0.0, smooth=0.95,
           emis=CRIMSON * 0.35 * (0.6 + 0.4 * facet[..., None]))
    # grip: dark leather spiral with iron rib rings
    g = zone(B, mats, 'grip')
    y, th, ribs = A[..., 0], A[..., 1], A[..., 2]
    spiral = np.mod(y / 0.009 + th * 4, 1.0)
    seam = 1 - smoothstep(0.0, 0.08, np.minimum(spiral, 1 - spiral))
    grain = fbm(P, 2500.0, 3, 71)
    leather = np.array([0.12, 0.075, 0.055]) * (0.75 + 0.5 * grain[..., None])
    leather = mix(leather, np.array([0.04, 0.03, 0.025]), seam * 0.8)
    rib = ribs > 0.35
    base = np.where(rib[..., None], mix(steel_dark, worn, smoothstep(0.6, 0.95, ribs)), leather)
    base = mix(base, np.array([0.03, 0.025, 0.02]), (1 - B.ao) * 0.6)
    pp.set(g, base=base, metal=np.where(rib, 0.95, 0.0), smooth=np.where(rib, 0.55, 0.28),
           height=0.00045 * (1 - seam) * ~rib + 0.00006 * grain)
    # blade: darkened weathered steel, bright honed edges, crimson fuller stripe with a volt pinline, etched sigils
    bl = zone(B, mats, 'blade')
    y, q, hw = A[..., 0], A[..., 1], A[..., 2]
    aq = np.abs(q)
    bevel = aq > 0.58
    br = brushed(P, (0, 1, 0), 73, 30.0, 8000.0)
    weather = fbm(P, 120.0, 4, 75)
    flat = np.array([0.24, 0.245, 0.26]) * (0.75 + 0.25 * br[..., None]) * (0.8 + 0.4 * weather[..., None])
    bev = np.array([0.58, 0.59, 0.61]) * (0.85 + 0.2 * br[..., None])
    base = np.where(bevel[..., None], bev, flat)
    base = mix(base, np.array([0.82, 0.82, 0.84]), smoothstep(0.93, 0.995, aq))
    fuller = (aq < 0.37) & (y > 0.10) & (y < 0.79)
    fpaint = fuller & (aq < 0.26) & (fbm(P, 900.0, 3, 77) > 0.40)
    pin = fuller & (np.abs(aq - 0.31) < 0.025)
    base = np.where(fpaint[..., None], CRIMSON * 0.78, base)
    base = np.where(pin[..., None], VOLT * 0.9, base)
    # etched angular sigils (chevrons + bolts, no lettering) along the upper flat
    sig_zone = (y > 0.80) & (y < 0.92) & (aq < 0.45) & ~bevel
    cell = (y - 0.80) / 0.024
    cu = np.mod(cell, 1.0)
    cv = (q / 0.45 + 1) / 2
    chevron = np.abs(np.abs(cv - 0.5) * 1.6 - (cu - 0.2)) < 0.09
    bolt_cell = (np.floor(cell) % 2 == 1)
    etched = sig_zone & np.where(bolt_cell, bolt_mask(cv, 1 - cu), chevron)
    base = np.where(etched[..., None], np.array([0.06, 0.06, 0.065]), base)
    sc = scratches(P, 99, 450.0, 0.986)
    base = mix(base, np.array([0.6, 0.6, 0.62]), sc * 0.5)
    w = wear_mask(B, P, 0.0010, 79)
    base = mix(base, np.array([0.75, 0.75, 0.77]), w * 0.6)
    met = np.where(fpaint | pin, 0.0, np.where(etched, 0.6, 0.9))
    sm = np.where(bevel, 0.72, 0.5) - 0.15 * weather + np.where(fpaint, 0.0, 0)
    hgt = 0.00002 * br - 0.00006 * etched + 0.00003 * fpaint - 0.00001 * sc
    pp.set(bl, base=base, metal=met, smooth=sm, height=hgt)
    return pp


# ======================================================================================================== paint: cyberblade
def paint_cyberblade(B, mats, P_):
    pp = Paint(B)
    P, N, A = B.P, B.N, B.A
    carbon_u = lambda: None
    # chassis + wings + shroud: dark carbon-slate panels with volt channels
    for name in ('chassis', 'wing', 'shroud'):
        m = zone(B, mats, name)
        w = wear_mask(B, P, 0.0010, 101)
        tw = np.mod(np.floor(P[..., 1] / 0.0018) + np.floor((P[..., 2] + P[..., 0]) / 0.0018), 2)
        weave = 0.5 + 0.5 * tw * (0.6 + 0.4 * vnoise(P, 3500.0, 103))
        slate = np.array([0.075, 0.08, 0.09]) * (0.85 + 0.3 * weave[..., None])
        base = mix(slate, np.array([0.42, 0.43, 0.46]), w * 0.7)
        em = np.zeros(P.shape, np.float32)
        hgt = 0.00002 * weave
        if name == 'wing':
            ch1 = np.abs(P[..., 1] - 0.0045 - 0.98 * (P[..., 2] * 0.45 + 0.06)) < 0.0011
            ch1 &= np.abs(N[..., 0]) > 0.8
            em = np.where(ch1[..., None], VOLT, em)
            base = np.where(ch1[..., None], VOLT * 0.7, base)
            hgt = hgt - 0.0002 * ch1
        if name == 'chassis':
            side = np.abs(N[..., 0]) > 0.8
            ln = side & (np.abs(P[..., 1] - (0.030 + 0.55 * np.maximum(P[..., 2], -0.02))) < 0.0010) & (P[..., 1] > 0.0)
            pm = side & (P[..., 1] < -0.268) & (np.abs(P[..., 1] + 0.2807) < 0.0012)
            em = np.where(ln[..., None], VOLT, em)
            em = np.where(pm[..., None], CRIMSON, em)
            base = np.where((ln | pm)[..., None], em * 0.7, base)
            hgt = hgt - 0.00025 * (ln | pm)
        if name == 'shroud':
            dots = (np.mod(P[..., 1] / 0.012, 1) < 0.25) & (np.abs(N[..., 0]) > 0.8)
            em = np.where(dots[..., None], CRIMSON, em)
            base = np.where(dots[..., None], CRIMSON * 0.6, base)
        pp.set(m, base=base, metal=0.65, smooth=0.55 + 0.2 * w, height=hgt, emis=em)
    # grip: rubberised segments with crimson glowing gaps and a volt status pinstripe
    g = zone(B, mats, 'grip')
    y, groove = A[..., 0], A[..., 2]
    knurl = (np.mod(P[..., 1] * 1300 + P[..., 2] * 900, 1) < 0.5) ^ (np.mod(P[..., 1] * 1300 - P[..., 2] * 900, 1) < 0.5)
    rub = np.array([0.045, 0.047, 0.052]) * (0.85 + 0.3 * knurl[..., None])
    gl = groove > 0.5
    pin = (np.abs(N[..., 0]) > 0.8) & (np.abs(P[..., 2] - (0.0095 + 0.068 * P[..., 1])) < 0.0009) & ~gl
    base = np.where(gl[..., None], CRIMSON * 0.7, rub)
    base = np.where(pin[..., None], VOLT * 0.8, base)
    em = np.where(gl[..., None], CRIMSON * 0.9, 0) + np.where(pin[..., None], VOLT, 0)
    pp.set(g, base=base, metal=np.where(gl, 0.2, 0.05), smooth=np.where(gl, 0.7, 0.3),
           height=0.00008 * knurl * ~gl, emis=em)
    # blade: carbon-slate chassis, mirror edge bevel lit volt, volt energy channel, crimson spine vents
    bl = zone(B, mats, 'blade')
    y, wv, wid = A[..., 0], A[..., 1], A[..., 2]
    chan = (wv > 0.30) & (wv < 0.42)
    bevel = wv > 0.625
    spine = wv < 0.05
    br = brushed(P, (0, 1, 0), 107, 25.0, 9000.0)
    slate = np.array([0.08, 0.085, 0.095]) * (0.8 + 0.4 * br[..., None])
    hexp = np.mod(np.floor(y / 0.006) + np.floor(wv * 6), 2)
    slate = slate * (0.92 + 0.12 * hexp[..., None])
    mirror = np.array([0.72, 0.74, 0.78]) * (0.9 + 0.1 * br[..., None])
    base = np.where(bevel[..., None], mirror, slate)
    edge_glow = smoothstep(0.80, 0.99, wv) * bevel
    pulse = 0.75 + 0.25 * np.sin(y * 2 * np.pi / 0.11) ** 2
    em = VOLT * (edge_glow * 0.85)[..., None]
    em = np.where(chan[..., None], VOLT * pulse[..., None], em)
    base = np.where(chan[..., None], VOLT * 0.75, base)
    vent = spine & (np.mod(y / 0.022, 1) < 0.45) & (y < 1.0)
    em = np.where(vent[..., None], CRIMSON, em)
    base = np.where(vent[..., None], CRIMSON * 0.6, base)
    # crimson tick marks across the flats
    ticks = (~bevel) & (~chan) & (wv > 0.47) & (wv < 0.60) & (np.mod(y / 0.045, 1) < 0.08) & (y < 1.0)
    em = np.where(ticks[..., None], CRIMSON * 0.9, em)
    base = np.where(ticks[..., None], CRIMSON * 0.7, base)
    w = wear_mask(B, P, 0.0008, 109)
    base = mix(base, np.array([0.5, 0.5, 0.54]), w * (~chan) * (~vent) * 0.5)
    met = np.where(bevel, 1.0, 0.7)
    met = np.where(chan | vent | ticks, 0.0, met)
    sm = np.where(bevel, 0.95, 0.6)
    hgt = 0.000015 * br - 0.0002 * vent - 0.00004 * ticks
    pp.set(bl, base=base, metal=met, smooth=sm, height=hgt, emis=em)
    return pp


# ======================================================================================================== paint: shield grenade
def paint_shieldgrenade(B, mats, P_):
    pp = Paint(B)
    P, N, A = B.P, B.N, B.A
    w = wear_mask(B, P, 0.0007, 121)
    cap = zone(B, mats, 'cap')
    yy = P[..., 1]
    ham = fbm(P, 1800.0, 3, 123)
    steel = np.array([0.13, 0.135, 0.15]) * (0.8 + 0.4 * ham[..., None])
    base = mix(steel, np.array([0.6, 0.61, 0.64]), w)
    ring = (yy > 0.0500) & (yy < 0.0566)
    ang = np.arctan2(P[..., 2], P[..., 0])
    knurl = ring & ((np.mod(ang * 60 / (2 * np.pi) + yy * 300, 1) < 0.5) ^ (np.mod(ang * 60 / (2 * np.pi) - yy * 300, 1) < 0.5))
    base = np.where(ring[..., None], mix(CRIMSON * 0.75, np.array([0.65, 0.3, 0.35]), w)[...], base)
    button = yy > 0.0652
    base = np.where(button[..., None], VOLT * 0.8, base)
    foot = (yy < -0.0905) & (yy > -0.0980)
    base = np.where(foot[..., None], CRIMSON * 0.7, base)
    stripe = (yy > 0.0300) & (yy < 0.0400) & (np.abs(np.mod(ang * 6 / (2 * np.pi), 1) - 0.5) < 0.18) & (N[..., 1] < 0.5)
    hazard = stripe & (np.mod((ang * 0.0245 + yy) / 0.004, 1) < 0.5)
    base = np.where(hazard[..., None], np.array([0.05, 0.05, 0.05]), base)
    base = np.where((stripe & ~hazard)[..., None], VOLT * 0.85, base)
    em = np.where(button[..., None], VOLT * 0.9, 0) + np.zeros(P.shape, np.float32)
    bot_ring = (yy < -0.0405) & (yy > -0.0445)
    em = np.where(bot_ring[..., None], CYAN * 0.35, em)
    met = np.where(ring | button | foot | stripe, 0.1, 0.95)
    pp.set(cap, base=base, metal=met, smooth=0.45 + 0.35 * w, height=0.00006 * ham + 0.00012 * knurl, emis=em)
    # energy core: hex honeycomb cells glowing cyan with volt cell walls
    co = zone(B, mats, 'core')
    yv = P[..., 1]
    face_ang = A[..., 1]
    th = np.arctan2(P[..., 2], P[..., 0])
    s = th * 0.0168
    hx = s / 0.0042
    hy = yv / (0.0042 * 0.866)
    row = np.floor(hy)
    hx2 = hx + 0.5 * (np.mod(row, 2))
    fx = np.mod(hx2, 1.0) - 0.5
    fy = np.mod(hy, 1.0) - 0.5
    dcell = np.maximum(np.abs(fx) * 0.866 + np.abs(fy) * 0.5, np.abs(fy))
    wall = smoothstep(0.36, 0.44, dcell)
    flick = vnoise(np.stack([np.floor(hx2), row, np.zeros_like(row)], -1), 1.0, 131)
    core = mix(CYAN * (0.55 + 0.45 * flick[..., None]), VOLT, wall)
    pp.set(co, base=core * 0.6, metal=0.0, smooth=0.9, height=-0.00012 * wall, emis=core * (0.75 + 0.25 * flick[..., None]))
    # struts: armoured dark steel with crimson rivet dots and worn edges
    sr = zone(B, mats, 'strut')
    outer = np.hypot(P[..., 0], P[..., 2]) > 0.0240
    rivet = outer & ((np.abs(yy - 0.0180) < 0.0015) | (np.abs(yy + 0.0360) < 0.0015)) & (np.abs(N[..., 1]) < 0.5)
    stp = mix(np.array([0.10, 0.10, 0.11]) * (0.85 + 0.3 * ham[..., None]), np.array([0.62, 0.62, 0.65]), w)
    stp = np.where(rivet[..., None], CRIMSON * 0.8, stp)
    pp.set(sr, base=stp, metal=np.where(rivet, 0.1, 0.9), smooth=0.4 + 0.4 * w, height=0.0001 * rivet)
    ld = zone(B, mats, 'led')
    led_col = np.where((P[..., 2] > 0.004)[..., None], VOLT, np.where((P[..., 2] < -0.004)[..., None], CRIMSON, CYAN))
    pp.set(ld, base=led_col * 0.7, metal=0.0, smooth=0.95, emis=led_col)
    spn = zone(B, mats, 'spoon')
    t = A[..., 0]
    sp = mix(np.array([0.55, 0.56, 0.58]), np.array([0.75, 0.76, 0.78]), w)
    band = (t > 0.45) & (t < 0.62)
    sp = np.where(band[..., None], CRIMSON * 0.8, sp)
    pp.set(spn, base=sp, metal=np.where(band, 0.1, 1.0), smooth=0.6, height=0.00003 * ham)
    return pp


# ======================================================================================================== paint: frag
def paint_frag(B, mats, P_):
    pp = Paint(B)
    P, N, A = B.P, B.N, B.A
    w = wear_mask(B, P, 0.0010, 141)
    bd = zone(B, mats, 'body')
    y, th, groove = A[..., 0], A[..., 1], A[..., 2]
    cast = fbm(P, 2200.0, 3, 143)
    pits = smoothstep(0.62, 0.8, vnoise(P, 5200.0, 145))
    olive = np.array([0.20, 0.22, 0.14]) * (0.75 + 0.45 * fbm(P, 300.0, 3, 147)[..., None])
    charcoal = np.array([0.08, 0.08, 0.085])
    base = mix(olive, charcoal, smoothstep(0.35, 0.75, groove))
    # face-edge wear: segment ridges (convex) catch wear: low groove value near the groove shoulder
    ridge = smoothstep(0.05, 0.25, groove) * (1 - smoothstep(0.35, 0.6, groove))
    edge_w = smoothstep(0.55, 0.85, ridge * (0.5 + 0.8 * fbm(P, 1500.0, 2, 149)))
    iron = np.array([0.45, 0.45, 0.46])
    # crimson warning band on the upper segment row, worn
    bandz = (y > FRAG_ROWS[-2]) & (y < FRAG_ROWS[-1]) & (groove < 0.4)
    bandp = bandz & (fbm(P, 1100.0, 3, 151) > 0.33)
    base = np.where(bandp[..., None], CRIMSON * 0.78, base)
    # stencilled lightning on two front segments (+Z), skull on the back (-Z)
    ang = th * 2 * np.pi
    seg_mid_y = (FRAG_ROWS[1] + FRAG_ROWS[3]) / 2
    def stencil(center, mask_fn, col, half_ang=0.55, half_h=0.024):
        da = np.mod(ang - center + np.pi, 2 * np.pi) - np.pi
        u = (da / half_ang + 1) / 2
        v = (seg_mid_y + half_h - y) / (2 * half_h)
        inb = (u > 0) & (u < 1) & (v > 0) & (v < 1) & (groove < 0.5)
        mm = np.where(inb, mask_fn(u, v), 0) > 0.5
        spray = fbm(P, 2600.0, 2, 153) > 0.3
        return mm & spray
    bolt = stencil(np.pi / 2, lambda u, v: bolt_mask(u, v).astype(np.float32), VOLT)
    skull = stencil(-np.pi / 2, skull_mask, VOLT)
    base = np.where(bolt[..., None], VOLT * 0.85, base)
    base = np.where(skull[..., None], np.array([0.75, 0.74, 0.70]), base)
    base = mix(base, iron, np.maximum(edge_w, w) * (1 - groove))
    base = base * (1 - 0.35 * pits[..., None])
    paint = bandp | bolt | skull
    pp.set(bd, base=base, metal=np.where(paint, 0.0, 0.35 + 0.5 * np.maximum(edge_w, w)),
           smooth=0.3 + 0.35 * edge_w + 0.1 * paint, height=0.00006 * cast - 0.00008 * pits + 0.00003 * paint)
    fu = zone(B, mats, 'fuse')
    brass = np.array([0.42, 0.33, 0.16]) * (0.6 + 0.5 * fbm(P, 1200.0, 3, 155)[..., None])
    base = mix(brass, np.array([0.78, 0.66, 0.38]), w)
    base = mix(base, np.array([0.10, 0.09, 0.07]), (1 - B.ao) * 0.7)
    pp.set(fu, base=base, metal=0.95, smooth=0.45 + 0.3 * w, height=0.00004 * cast)
    sp = zone(B, mats, 'spoon')
    t, across = A[..., 0], A[..., 1]
    stamped = np.array([0.46, 0.47, 0.48]) * (0.85 + 0.25 * brushed(P, (1, 0, 0), 157, 30, 6000)[..., None])
    outer = (np.abs(across) < 0.55) & (t > 0.30) & (t < 0.90)
    strip = outer & (np.mod(t / 0.08, 1) < 0.5) & (fbm(P, 1200.0, 2, 159) > 0.3)
    base = np.where(strip[..., None], CRIMSON * 0.8, stamped)
    base = mix(base, np.array([0.7, 0.71, 0.73]), w)
    pp.set(sp, base=base, metal=np.where(strip, 0.1, 1.0), smooth=0.55)
    rg = zone(B, mats, 'ring')
    pp.set(rg, base=mix(np.array([0.55, 0.56, 0.58]), np.array([0.8, 0.8, 0.82]), w), metal=1.0, smooth=0.7)
    return pp


# ======================================================================================================== finishing + export
def finish(B, pp, normal_strength=1.0):
    h = pp.height.astype(np.float64)
    P = B.P.astype(np.float64)
    dPx = (np.roll(P, -1, 1) - np.roll(P, 1, 1)) / 2
    dPy = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) / 2
    lx = np.maximum(np.linalg.norm(dPx, axis=-1), B.mpp * 0.3)
    ly = np.maximum(np.linalg.norm(dPy, axis=-1), B.mpp * 0.3)
    idb = B.idb
    same_x = (np.roll(idb, -1, 1) == idb) & (np.roll(idb, 1, 1) == idb)
    same_y = (np.roll(idb, -1, 0) == idb) & (np.roll(idb, 1, 0) == idb)
    sx = np.where(same_x, (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 / lx, 0)
    sy = np.where(same_y, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 / ly, 0)
    sx *= normal_strength
    sy *= normal_strength
    # tangent-space: +x pixel = +U = tangent, +V = bitangent = -y pixel
    n = np.stack([-sx, sy, np.ones_like(sx)], -1)
    n = n / np.linalg.norm(n, axis=-1, keepdims=True)
    nrm = (n * 0.5 + 0.5)
    # cavity from height (blurred difference)
    r = max(1, int(round(0.0012 / B.mpp)))
    cav = h - box_blur(h.astype(np.float32), r)
    cav = np.clip(-cav / (np.abs(cav).max() * 0.5 + 1e-9), 0, 1)
    ao = np.clip(B.ao * (1 - 0.45 * cav), 0, 1)
    base = np.clip(pp.base, 0, 1) * (0.55 + 0.45 * ao[..., None])
    for arr in (base, nrm):
        arr[~B.valid] = 0
    nrm[~B.valid] = (0.5, 0.5, 1.0)
    smooth = np.clip(pp.smooth, 0, 1)
    metal = np.clip(pp.metal, 0, 1)
    emis = np.clip(pp.emis, 0, 1)
    return dict(base=base, normal=nrm, metal=metal, smooth=smooth, ao=ao, emis=emis)


def to_u8(a):
    return (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)


def assemble_mesh(charts, B):
    Ps, Ns, UVs, Ts = [], [], [], []
    off = 0
    for ci, c in enumerate(charts):
        used = np.unique(c.T)
        remap = np.full(len(c.P), -1, np.int64)
        remap[used] = np.arange(len(used))
        px = B.uv_px[ci][used]
        uv = np.stack([px[:, 0] / B.size, 1.0 - px[:, 1] / B.size], 1)
        Ps.append(c.P[used])
        Ns.append(c.N[used])
        UVs.append(uv)
        Ts.append(remap[c.T] + off)
        off += len(used)
    return np.concatenate(Ps), unit(np.concatenate(Ns)), np.concatenate(UVs), np.concatenate(Ts)


def write_meshbin(path, P, N, UV, T):
    nv = len(P)
    idx = T.astype(np.int32).ravel()
    vert = np.concatenate([P, N, UV], 1).astype('<f4')
    with open(path, 'wb') as f:
        f.write(struct.pack('<ii', MAGIC, 1))
        f.write(struct.pack('<iii', nv, len(idx), 0))
        f.write(vert.tobytes())
        f.write(idx.astype('<i4').tobytes())


def read_meshbin(path):
    """Mirror of R23Visuals.Load's binary reader (magic, part count, nv / index count / material, P N UV, indices)."""
    b = Path(path).read_bytes()
    o = 0
    magic, cnt = struct.unpack_from('<ii', b, o)
    o += 8
    if magic != MAGIC:
        raise IOError('R23 mesh header')
    parts = []
    for _ in range(cnt):
        nv, nt, mi = struct.unpack_from('<iii', b, o)
        o += 12
        a = np.frombuffer(b, '<f4', nv * 8, o).reshape(nv, 8)
        o += nv * 32
        ix = np.frombuffer(b, '<i4', nt, o)
        o += nt * 4
        parts.append((a, ix, mi))
    if o != len(b):
        raise IOError(f'trailing bytes {len(b) - o}')
    return parts


def guid_for(rel):
    return hashlib.md5(('speed-wave2a:' + rel).encode()).hexdigest()


def ensure_meta(path):
    meta = Path(str(path) + '.meta')
    if not meta.exists():
        rel = str(Path(path).relative_to(ROOT))
        meta.write_text(f'fileFormatVersion: 2\nguid: {guid_for(rel)}\n')
        return True
    return False


SPECS = {
    'knife': dict(folder=HW, build=build_knife, paint=paint_knife, size=1024, gutter=4, emission=False,
                  attribution='knife-ATTRIBUTION.txt', title='FIELD KNIFE', ns=1.0,
                  rot_y_axis_z=-0.025),  # edge / finger guard / clip point now face +Z (forward)
    'katana': dict(folder=HW, build=build_katana, paint=paint_katana, size=2048, gutter=6, emission=False,
                   attribution='katana-ATTRIBUTION.txt', title='ASH KATANA', ns=1.0),
    'excalibur': dict(folder=HW, build=build_excalibur, paint=paint_excalibur, size=2048, gutter=6, emission=True,
                      attribution='excalibur-ATTRIBUTION.txt', title='RIDGE EXCALIBUR', ns=1.0),
    'cyberblade': dict(folder=HW, build=build_cyberblade, paint=paint_cyberblade, size=2048, gutter=6, emission=True,
                       attribution='cyberblade-ATTRIBUTION.txt', title='ARC CYBERBLADE', ns=1.0),
    'shieldgrenade': dict(folder=EX, build=build_shieldgrenade, paint=paint_shieldgrenade, size=1024, gutter=4,
                          emission=True, attribution='shieldgrenade-ATTRIBUTION.txt', title='SHIELD GRENADE', ns=1.0),
    'frag': dict(folder=EX, build=build_frag, paint=paint_frag, size=1024, gutter=4, emission=False,
                 attribution='frag-ATTRIBUTION.txt', title='FRAG', ns=1.0),
}

DESCRIPTIONS = {
    'knife': 'Tactical punk field knife: contoured paracord-wrapped grip, studded pommel cap, notched finger guard, '
             'clipped drop-point serrated blade with fuller, blackened steel with worn crimson and volt paint.',
    'katana': 'Punk forged katana: curved single-edged blade with hammered hamon, diamond-wrapped tsuka, octagonal '
              'gear tsuba with rivets, dark folded steel and distressed crimson wrap.',
    'excalibur': 'Heavy punk broadsword: double-edged war blade with central fuller, flared crossguard, ribbed '
                 'leather and iron hilt, studded counter-pommel, weathered steel with crimson/volt stripe and etched '
                 'geometric sigils.',
    'cyberblade': 'Neon-punk cyberblade: angular edge-lit tanto blade with vented spine, segmented tech grip, '
                  'knuckle shroud and wing guard, carbon-slate chassis with volt #C8FF00 and crimson #FF1E56 '
                  'energy channels.',
    'shieldgrenade': 'Hexagonal punk-tech shield emitter grenade: ribbed dark-steel caps, six armoured struts around '
                     'a glowing cyan/volt honeycomb core, knurled crimson activation ring, status LEDs, spoon lever.',
    'frag': 'Punk fragmentation grenade: waffle-segmented cast-iron body, threaded fuse neck, stamped spoon lever, '
            'pull-pin ring, distressed olive/charcoal paint, crimson warning band and stencilled lightning and skull.',
}


def build_one(name, log, outdir_previews, do_preview):
    spec = SPECS[name]
    t0 = time.time()
    charts, mats = spec['build']()
    charts = [c for c in charts if c is not None and len(c.T)]
    log(f'[{name}] charts {len(charts)}  tris {sum(len(c.T) for c in charts)}')
    B = bake(charts, mats, spec['size'], spec['gutter'], log)
    pp = spec['paint'](B, mats, None)
    maps = finish(B, pp, spec['ns'])
    folder = spec['folder']
    P, N, UV, T = assemble_mesh(charts, B)
    if spec.get('rot_y_axis_z') is not None:
        # Wave 3C: proper 180 deg rotation about the vertical axis through (x=0, z=zc): textures/UVs are untouched.
        P = P * np.array([-1.0, 1.0, -1.0]) + np.array([0.0, 0.0, 2.0 * spec['rot_y_axis_z']])
        N = N * np.array([-1.0, 1.0, -1.0])
    write_meshbin(folder / f'{name}.meshbin', P, N, UV, T)
    files = {}
    files['baseColor'] = f'{name}-0-baseColor.png'
    files['normal'] = f'{name}-0-normal.png'
    files['metallic'] = f'{name}-0-metallic.png'
    files['occlusion'] = f'{name}-0-occlusion.png'
    Image.fromarray(to_u8(maps['base']), 'RGB').save(folder / files['baseColor'])
    Image.fromarray(to_u8(maps['normal']), 'RGB').save(folder / files['normal'])
    mr = np.stack([maps['metal'], maps['metal'], maps['metal'], maps['smooth']], -1)
    Image.fromarray(to_u8(mr), 'RGBA').save(folder / files['metallic'])
    ao = maps['ao']
    Image.fromarray(to_u8(np.stack([ao, ao, ao], -1)), 'RGB').save(folder / files['occlusion'])
    mat = {'color': [1, 1, 1, 1], 'metallic': 1, 'roughness': 0.45, 'doubleSided': True, 'alphaMode': 'OPAQUE',
           'baseColor': files['baseColor'], 'normal': files['normal'], 'metallicMap': files['metallic'],
           'occlusion': files['occlusion']}
    if spec['emission']:
        files['emission'] = f'{name}-0-emission.png'
        Image.fromarray(to_u8(maps['emis']), 'RGB').save(folder / files['emission'])
        mat['emissionColor'] = [1.0, 1.0, 1.0]
        mat['emission'] = files['emission']
        if folder == EX:
            mat['emissionStrength'] = 1.4
    if folder == EX:
        mat['occlusionStrength'] = 1.0
    manifest = {'materials': [mat], 'parts': ['Body'],
                'generator': TOOL, 'description': DESCRIPTIONS[name]}
    (folder / f'{name}.json').write_text(json.dumps(manifest, indent=1) + '\n')
    (folder / spec['attribution']).write_text(
        f'{spec["title"]} ({name}): Original SPEED procedural model ({TOOL}).\n'
        f'{DESCRIPTIONS[name]}\n'
        'Geometry, UV atlas and every texture map (base colour, normal, metallic/smoothness, occlusion'
        + (', emission' if spec['emission'] else '') + ') are generated entirely from code in this repository; '
        'no third-party mesh, scan, photo or texture data is used.\n'
        'Fitted to the existing gameplay datums (grip, blade base/tip, collider and bounds) so physics and hand fit are unchanged.\n')
    new_meta = []
    for f in [f'{name}.meshbin', f'{name}.json', spec['attribution']] + list(files.values()):
        if ensure_meta(folder / f):
            new_meta.append(f)
    log(f'[{name}] wrote {len(P)} verts {len(T)} tris in {time.time() - t0:.1f}s; new metas: {new_meta or "none"}')
    return dict(name=name, P=P, N=N, UV=UV, T=T, maps=maps, files=files, folder=folder, new_meta=new_meta)


# ======================================================================================================== preview render
def srgb_to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(c):
    c = np.clip(c, 0, None)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def sample(img, uv):
    H, W = img.shape[:2]
    x = uv[:, 0] * W - 0.5
    y = (1 - uv[:, 1]) * H - 0.5
    x0 = np.clip(np.floor(x).astype(int), 0, W - 1)
    y0 = np.clip(np.floor(y).astype(int), 0, H - 1)
    x1 = np.clip(x0 + 1, 0, W - 1)
    y1 = np.clip(y0 + 1, 0, H - 1)
    fx = np.clip(x - x0, 0, 1)
    fy = np.clip(y - y0, 0, 1)
    if img.ndim == 2:
        fx2, fy2 = fx, fy
    else:
        fx2, fy2 = fx[:, None], fy[:, None]
    a = img[y0, x0] * (1 - fx2) + img[y0, x1] * fx2
    b = img[y1, x0] * (1 - fx2) + img[y1, x1] * fx2
    return a * (1 - fy2) + b * fy2


def vertex_tangents(P, N, UV, T):
    p0, p1, p2 = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    w0, w1, w2 = UV[T[:, 0]], UV[T[:, 1]], UV[T[:, 2]]
    e1, e2 = p1 - p0, p2 - p0
    d1, d2 = w1 - w0, w2 - w0
    r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
    r = np.where(np.abs(r) < 1e-14, 1e-14, r)
    sdir = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / r[:, None]
    tdir = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / r[:, None]
    tan = np.zeros_like(P)
    bit = np.zeros_like(P)
    for k in range(3):
        np.add.at(tan, T[:, k], sdir)
        np.add.at(bit, T[:, k], tdir)
    tan = unit(tan - N * (tan * N).sum(1, keepdims=True))
    w = np.sign((np.cross(N, tan) * bit).sum(1))
    w[w == 0] = 1
    return tan, w


def look_at(eye, target, up):
    f = unit(np.asarray(target, float) - eye)
    r = unit(np.cross(f, up))
    u = np.cross(r, f)
    return r, u, f


def render(mesh, maps, eye, target, up=(0, 1, 0), fov=26.0, W=480, H=480, bg=(0.07, 0.07, 0.085)):
    P, N, UV, T = mesh['P'], mesh['N'], mesh['UV'], mesh['T']
    eye = np.asarray(eye, float)
    r, u, f = look_at(eye, target, np.asarray(up, float))
    rel = P - eye
    xc, yc, zc = rel @ r, rel @ u, rel @ f
    fpx = 0.5 * H / math.tan(math.radians(fov) / 2)
    sx = W / 2 + fpx * xc / np.maximum(zc, 1e-4)
    sy = H / 2 - fpx * yc / np.maximum(zc, 1e-4)
    iw = 1.0 / np.maximum(zc, 1e-4)
    zbuf = np.zeros((H, W), np.float64)
    tid = np.full((H, W), -1, np.int64)
    bary = np.zeros((H, W, 3), np.float64)
    for t in range(len(T)):
        i0, i1, i2 = T[t]
        x0, y0, x1, y1, x2, y2 = sx[i0], sy[i0], sx[i1], sy[i1], sx[i2], sy[i2]
        xmin = max(int(math.floor(min(x0, x1, x2))), 0)
        xmax = min(int(math.ceil(max(x0, x1, x2))), W - 1)
        ymin = max(int(math.floor(min(y0, y1, y2))), 0)
        ymax = min(int(math.ceil(max(y0, y1, y2))), H - 1)
        if xmax < xmin or ymax < ymin:
            continue
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-12:
            continue
        X, Y = np.meshgrid(np.arange(xmin, xmax + 1) + 0.5, np.arange(ymin, ymax + 1) + 0.5)
        l0 = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / den
        l1 = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / den
        l2 = 1 - l0 - l1
        mk = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        if not mk.any():
            continue
        z = l0 * iw[i0] + l1 * iw[i1] + l2 * iw[i2]
        zb = zbuf[ymin:ymax + 1, xmin:xmax + 1]
        win = mk & (z > zb)
        if not win.any():
            continue
        zb[win] = z[win]
        tid[ymin:ymax + 1, xmin:xmax + 1][win] = t
        bb = bary[ymin:ymax + 1, xmin:xmax + 1]
        bb[win] = np.stack([l0[win], l1[win], l2[win]], -1)
    img = np.ones((H, W, 3)) * np.array(bg)
    gy = np.linspace(0, 1, H)[:, None, None]
    img = img * (1.25 - 0.45 * gy)
    hit = tid >= 0
    if not hit.any():
        return lin_to_srgb(img)
    tt = tid[hit]
    bc = bary[hit]
    tri = T[tt]
    bw = bc * iw[tri]
    bw = bw / bw.sum(1, keepdims=True)
    def interp(a):
        return (a[tri] * bw[..., None]).sum(1)
    pos = interp(P)
    nrm = unit(interp(N))
    uv = interp(UV)
    tan = unit(interp(mesh['tan']))
    wsign = np.sign(interp(mesh['w'][:, None]))[:, 0]
    wsign[wsign == 0] = 1
    tex_n = sample(maps['normal'], uv) * 2 - 1
    bit = np.cross(nrm, tan) * wsign[:, None]
    n2 = unit(tan * tex_n[:, 0:1] + bit * tex_n[:, 1:2] + nrm * tex_n[:, 2:3])
    view = unit(eye - pos)
    flip = (n2 * view).sum(1) < 0
    n2[flip] = -n2[flip]
    base = srgb_to_lin(sample(maps['base'], uv))
    metal = sample(maps['metal'], uv)[:, None]
    smooth = sample(maps['smooth'], uv)[:, None] * 0.55
    ao = sample(maps['ao'], uv)[:, None]
    emis = srgb_to_lin(sample(maps['emis'], uv))
    rough = np.clip(1 - smooth, 0.08, 1)
    alpha = rough * rough
    lights = [(unit(np.array([0.5, 0.8, 0.45])), np.array([1.0, 0.96, 0.9]) * 2.6),
              (unit(np.array([-0.7, 0.2, -0.5])), np.array([0.55, 0.7, 1.0]) * 1.4),
              (unit(np.array([0.1, -0.6, 0.8])), np.array([1.0, 0.35, 0.5]) * 0.5)]
    f0 = 0.04 * (1 - metal) + base * metal
    diff = base * (1 - metal)
    col = np.zeros_like(base)
    ndv = np.clip((n2 * view).sum(1, keepdims=True), 1e-3, 1)
    for ldir, lc in lights:
        ndl = np.clip(n2 @ ldir, 0, 1)[:, None]
        hv = unit(ldir[None, :] + view)
        ndh = np.clip((n2 * hv).sum(1, keepdims=True), 0, 1)
        d = alpha ** 2 / (np.pi * ((ndh ** 2) * (alpha ** 2 - 1) + 1) ** 2)
        k = (rough + 1) ** 2 / 8
        g = (ndl / (ndl * (1 - k) + k)) * (ndv / (ndv * (1 - k) + k))
        vdh = np.clip((view * hv).sum(1, keepdims=True), 0, 1)
        fr = f0 + (1 - f0) * (1 - vdh) ** 5
        spec = d * g * fr / np.maximum(4 * ndl * ndv, 1e-3)
        col += (diff / np.pi + spec) * lc * ndl
    refl = unit(2 * (n2 * view).sum(1, keepdims=True) * n2 - view)
    sky = 0.35 + 0.65 * np.clip(refl[:, 1:2], -1, 1)
    band = np.exp(-((refl[:, 1:2] - 0.25) / 0.12) ** 2) * 2.5
    env_sharp = np.array([0.30, 0.32, 0.38]) * sky + band * np.array([1.0, 0.98, 0.95]) * 0.5
    env_blur = np.array([0.22, 0.23, 0.27]) * (0.5 + 0.5 * np.clip(n2[:, 1:2], -1, 1))
    env = env_sharp * (1 - rough) + env_blur * rough
    fr_env = f0 + (np.maximum(1 - rough, f0) - f0) * (1 - ndv) ** 5
    col += env * fr_env * ao
    amb = np.array([0.16, 0.16, 0.19]) * (0.6 + 0.4 * n2[:, 1:2])
    col += diff * amb * ao
    col += emis * 1.6
    col = col / (1 + col * 0.35)
    img[hit] = col
    return np.clip(lin_to_srgb(img), 0, 1)


def preview_views(name, P):
    lo, hi = P.min(0), P.max(0)
    c = (lo + hi) / 2
    ext = np.linalg.norm(hi - lo)
    if name in ('knife', 'katana', 'excalibur', 'cyberblade'):
        L = hi[1] - lo[1]
        dist = L / (2 * math.tan(math.radians(13))) * 1.08
        knife = name == 'knife'
        hilt = np.array([0, -0.04 if knife else -0.08, -0.025])
        tip = np.array([0, hi[1] - (0.07 if knife else 0.16), c[2]])
        return [('side +X', c + np.array([dist, 0, 0]), c, 480, 720),
                ('side -X', c + np.array([-dist, 0, 0]), c, 480, 720),
                ('edge +Z', c + np.array([0, 0, dist]), c, 480, 720),
                ('3/4 hero', c + dist * unit(np.array([0.75, 0.25, 0.6])), c, 480, 720),
                ('hilt close', hilt + (0.42 if knife else 0.95) * unit(np.array([0.8, 0.30, 0.55])), hilt, 480, 720),
                ('tip close', tip + (0.30 if knife else 0.55) * unit(np.array([0.85, 0.1, 0.5])), tip, 480, 720)]
    dist = ext / (2 * math.tan(math.radians(13))) * 0.95
    return [('front +Z', c + np.array([0, 0, dist]), c, 480, 480),
            ('side +X', c + np.array([dist, 0, 0]), c, 480, 480),
            ('back -Z', c + np.array([0, 0, -dist]), c, 480, 480),
            ('side -X', c + np.array([-dist, 0, 0]), c, 480, 480),
            ('3/4 top', c + dist * unit(np.array([0.6, 0.65, 0.55])), c, 480, 480),
            ('3/4 low', c + dist * unit(np.array([-0.55, -0.35, 0.7])), c, 480, 480)]


def font(sz):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf'):
        if Path(f).exists():
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def make_sheet(res, log):
    name = res['name']
    P = res['P']
    tan, w = vertex_tangents(res['P'], res['N'], res['UV'], res['T'])
    mesh = dict(P=res['P'], N=res['N'], UV=res['UV'], T=res['T'], tan=tan, w=w)
    maps = {k: v.astype(np.float64) if k != 'normal' else v.astype(np.float64) for k, v in res['maps'].items()}
    views = preview_views(name, P)
    tiles = []
    for label, eye, tgt, Wv, Hv in views:
        t0 = time.time()
        im = render(mesh, maps, eye, tgt, W=Wv, H=Hv)
        tile = Image.fromarray(to_u8(im))
        d = ImageDraw.Draw(tile)
        d.text((10, 8), label, fill=(235, 235, 240), font=font(18))
        tiles.append(tile)
        log(f'    view {label} {time.time() - t0:.1f}s')
    Wt, Ht = tiles[0].size
    cols = 3 if len(tiles) > 4 else 2
    rows = int(math.ceil(len(tiles) / cols))
    head = 64
    atlas_th = 360
    sheet_img = Image.new('RGB', (cols * Wt, head + rows * Ht + atlas_th + 10), (14, 14, 18))
    d = ImageDraw.Draw(sheet_img)
    d.text((12, 10), f'{SPECS[name]["title"]}  ({name})  -  original SPEED procedural model', fill=(255, 255, 255), font=font(24))
    d.text((12, 40), f'{len(res["P"])} verts  {len(res["T"])} tris  atlas {SPECS[name]["size"]}px', fill=(200, 255, 0), font=font(16))
    for k, t in enumerate(tiles):
        sheet_img.paste(t, ((k % cols) * Wt, head + (k // cols) * Ht))
    # texture strip
    maps_show = [('baseColor', res['maps']['base']), ('normal', res['maps']['normal']),
                 ('metal/smooth', np.stack([res['maps']['metal'], res['maps']['smooth'], np.zeros_like(res['maps']['metal'])], -1)),
                 ('occlusion', np.repeat(res['maps']['ao'][..., None], 3, -1))]
    if SPECS[name]['emission']:
        maps_show.append(('emission', res['maps']['emis']))
    x = 10
    y0 = head + rows * Ht + 5
    for label, arr in maps_show:
        im = Image.fromarray(to_u8(arr)).resize((atlas_th - 30, atlas_th - 30), Image.LANCZOS)
        sheet_img.paste(im, (x, y0 + 25))
        d.text((x, y0 + 4), label, fill=(235, 235, 240), font=font(15))
        x += atlas_th - 20
    out = PREVIEWS / f'{name}-sheet.png'
    sheet_img.save(out)
    hero = tiles[3]
    return out, hero


# ======================================================================================================== verification
def verify(name, folder):
    parts = read_meshbin(folder / f'{name}.meshbin')
    man = json.loads((folder / f'{name}.json').read_text())
    probs = []
    for a, ix, mi in parts:
        if mi >= len(man['materials']):
            probs.append('material index out of range')
        if len(ix) % 3 or len(ix) == 0:
            probs.append('index count')
        if ix.min() < 0 or ix.max() >= len(a):
            probs.append('index range')
        if not np.isfinite(a).all():
            probs.append('non-finite vertex data')
        nl = np.linalg.norm(a[:, 3:6], axis=1)
        if np.abs(nl - 1).max() > 1e-3:
            probs.append(f'normal length dev {np.abs(nl - 1).max():.2e}')
        if a[:, 6:8].min() < 0 or a[:, 6:8].max() > 1:
            probs.append('uv outside [0,1]')
        t = ix.reshape(-1, 3)
        P = a[:, :3]
        cr = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]])
        agree = ((cr * a[t, 3:6].mean(1)).sum(1) > 0).mean()
        if agree < 0.995:
            probs.append(f'winding/normal agreement {agree:.4f}')
    for m in man['materials']:
        for k in ('baseColor', 'normal', 'metallicMap', 'occlusion', 'emission'):
            if m.get(k):
                f = folder / m[k]
                if not f.exists():
                    probs.append(f'missing {m[k]}')
                else:
                    Image.open(f).verify()
    allv = np.concatenate([p[0][:, :3] for p in parts])
    lo, hi = allv.min(0), allv.max(0)
    olo, ohi = map(np.array, ORIGINAL_BOUNDS[name])
    size, osize = hi - lo, ohi - olo
    tris = sum(len(p[1]) // 3 for p in parts)
    agree = float(np.mean([((np.cross(p[0][p[1].reshape(-1, 3)[:, 1], :3] - p[0][p[1].reshape(-1, 3)[:, 0], :3],
                                       p[0][p[1].reshape(-1, 3)[:, 2], :3] - p[0][p[1].reshape(-1, 3)[:, 0], :3])
                              * p[0][p[1].reshape(-1, 3), 3:6].mean(1)).sum(1) > 0).mean() for p in parts]))
    return dict(name=name, verts=int(sum(len(p[0]) for p in parts)), tris=int(tris), lo=lo.tolist(), hi=hi.tolist(),
                size=size.tolist(), olo=olo.tolist(), ohi=ohi.tolist(), osize=osize.tolist(),
                size_err=((size - osize) / osize).tolist(), winding=agree, problems=probs)


def cleanup_old(log):
    removed = []
    for f in ['shieldgrenade-pack-color.png', 'shieldgrenade-pack-metal.png', 'shieldgrenade-pack-normal.png',
              'frag-0-emission.png']:
        for p in (EX / f, EX / (f + '.meta')):
            if p.exists():
                p.unlink()
                removed.append(str(p.relative_to(ROOT)))
    log(f'removed: {removed}')
    return removed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--only', default='', help='comma list of models')
    ap.add_argument('--no-preview', action='store_true')
    ap.add_argument('--previews-dir', default='', help='write preview sheets / verification here')
    ap.add_argument('--no-write-clean', action='store_true', help='skip deleting the old pack/emission files')
    args = ap.parse_args()
    names = [n for n in args.only.split(',') if n] or list(SPECS)
    global PREVIEWS
    if args.previews_dir:
        PREVIEWS = Path(args.previews_dir)
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    log = lambda s: print(s, flush=True)
    results = []
    heroes = []
    for n in names:
        res = build_one(n, log, PREVIEWS, not args.no_preview)
        if not args.no_preview:
            sheet_path, hero = make_sheet(res, log)
            heroes.append((n, hero))
            log(f'    sheet {sheet_path}')
        results.append(res)
    removed = [] if args.no_write_clean else cleanup_old(log)
    table = [verify(n, SPECS[n]['folder']) for n in names]
    report = {'generator': TOOL, 'models': table, 'removed': removed,
              'new_meta': {r['name']: r['new_meta'] for r in results}}
    (PREVIEWS / 'verification.json').write_text(json.dumps(report, indent=1) + '\n')
    lines = ['| model | verts | tris | new size x/y/z (m) | original size x/y/z (m) | size error x/y/z | winding | problems |',
             '|---|---|---|---|---|---|---|---|']
    for t in table:
        lines.append(f"| {t['name']} | {t['verts']} | {t['tris']} | " + ' / '.join(f'{v:.4f}' for v in t['size'])
                     + ' | ' + ' / '.join(f'{v:.4f}' for v in t['osize']) + ' | '
                     + ' / '.join(f'{v * 100:+.1f}%' for v in t['size_err']) + f" | {t['winding'] * 100:.2f}% | "
                     + (', '.join(t['problems']) or 'none') + ' |')
    (PREVIEWS / 'verification.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    if heroes and len(names) == len(SPECS):
        Wt, Ht = heroes[0][1].size
        ov = Image.new('RGB', (Wt * 3, Ht * 2), (14, 14, 18))
        for k, (n, h) in enumerate(heroes):
            ov.paste(h.resize((Wt, Ht)), ((k % 3) * Wt, (k // 3) * Ht))
            ImageDraw.Draw(ov).text(((k % 3) * Wt + 10, (k // 3) * Ht + Ht - 30), SPECS[n]['title'], fill=(200, 255, 0), font=font(18))
        ov.save(PREVIEWS / 'overview.png')


if __name__ == '__main__':
    main()
