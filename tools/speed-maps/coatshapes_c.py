"""Small shapes shared by the second coats of STARWELL and LULLABY: turned bodies, balls, bunches of spikes, pictures laid on the ground."""
import math
import os
import sys

sys.path.insert(0, os.path.expanduser("~/ashfall/tools/mapforge"))
import numpy as np
import mapforge as mf

from coatkit_c import frame, rgb, unit

UP = np.array([0, 1.0, 0])


def turned(p, d, prof, n, cols, inside=False, a0=0.0, a1=2 * math.pi, up=(0, 1, 0), squash=1.0):
    """A turned shape round the axis d through p. prof: [(along, radius)], cols: one color (or a list to go round) per step."""
    M = frame(p, d, up); a = np.linspace(a0, a1, n + 1); ring = np.outer(np.cos(a), M[:3, 0]) + np.outer(np.sin(a), M[:3, 1]) * squash; P, N, C, I = [], [], [], []
    for k, ((s0, r0), (s1, r1)) in enumerate(zip(prof[:-1], prof[1:])):
        c = cols[k % len(cols)]; c = [c] if isinstance(c, str) or np.ndim(c) == 1 and not isinstance(c, list) else c; L = math.hypot(s1 - s0, r1 - r0) or 1.0; nr, ns = (s1 - s0) / L, -(r1 - r0) / L
        for i in range(n):
            j = len(P); P += [M[:3, 3] + M[:3, 2] * s + ring[q] * r for s, r, q in ((s0, r0, i), (s0, r0, i + 1), (s1, r1, i + 1), (s1, r1, i))]; N += [ring[q] * nr + M[:3, 2] * ns for q in (i, i + 1, i + 1, i)]; C += [rgb(c[i % len(c)])] * 4
            I += [(j, j + 1, j + 2)] * (r0 > 1e-6) + [(j, j + 2, j + 3)] * (r1 > 1e-6)
    P, N, I = np.array(P), np.array(N) * (-1 if inside else 1), np.array(I); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); w = ((f * N[I].mean(1)).sum(1) < 0); I = np.where(w[:, None], I[:, ::-1], I)
    m = mf.Mesh(P, I, N, np.zeros((len(P), 2))); m.C[:, :3] = np.float32(np.array(C)); return m


def ball(p, r, n, m, col, d=UP, v0=0.0, v1=math.pi, up=(0, 0, 1)):
    """An ellipsoid (or a cap of one). r: 3 radii in the frame of d (x, y, along d). col(unit points) -> colors, or one color."""
    M = frame(p, d, up); r = np.asarray(r if np.ndim(r) else [r] * 3, float); u, v = np.meshgrid(np.linspace(0, 2 * math.pi, n + 1), np.linspace(v0, v1, m + 1), indexing="ij"); q = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)], -1).reshape(-1, 3)
    P = M[:3, 3] + (q * r) @ M[:3, :3].T; N = (q / r) @ M[:3, :3].T; N /= np.linalg.norm(N, axis=1, keepdims=True); I = []
    for i in range(n):
        for j in range(m):
            b = i * (m + 1) + j; I += [(b, b + 1, b + m + 2)] * (j < m - 1 or v1 < 3.14) + [(b, b + m + 2, b + m + 1)] * (j > 0 or v0 > 0)
    I = np.array(I); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); I = np.where(((f * N[I].mean(1)).sum(1) < 0)[:, None], I[:, ::-1], I)
    me = mf.Mesh(P, I, N, np.stack([u.reshape(-1) / 2 / math.pi, 1 - (v.reshape(-1) - v0) / (v1 - v0)], 1)); me.C[:, :3] = np.float32(col(q @ M[:3, :3].T) if callable(col) else rgb(col)); return me


def spikes(P, D, L, W, c0, c1, sides=3):
    """Many cones at once: fur, icicles, claws. P roots, D unit directions, L lengths, W radii, colors root and tip."""
    P, D = np.asarray(P, float), np.asarray(D, float); n = len(P); D = D / np.linalg.norm(D, axis=1, keepdims=True); h = np.where(np.abs(D[:, 1:2]) > 0.9, [[1.0, 0, 0]], [[0, 1.0, 0]]); X = np.cross(h, D); X /= np.linalg.norm(X, axis=1, keepdims=True); Y = np.cross(D, X)
    a = np.arange(sides) / sides * 2 * math.pi; R = np.einsum("k,nd->nkd", np.cos(a), X) + np.einsum("k,nd->nkd", np.sin(a), Y); W = np.broadcast_to(W, n)[:, None, None]; L = np.broadcast_to(L, n)[:, None]; V = np.concatenate([P[:, None] + R * W, (P + D * L)[:, None]], 1); N = np.concatenate([R, (D * 0.6 + R[:, 0] * 0.0)[:, None]], 1)
    I = np.array([(k, (k + 1) % sides, sides) for k in range(sides)]); f = np.cross(V[0][I[0][1]] - V[0][I[0][0]], V[0][I[0][2]] - V[0][I[0][0]]); I = I if f @ R[0, 0] > 0 or f @ (R[0, 0] + R[0, 1]) > 0 else I[:, ::-1]
    I = (np.arange(n)[:, None, None] * (sides + 1) + I).reshape(-1, 3); m = mf.Mesh(V.reshape(-1, 3), I, N.reshape(-1, 3), np.zeros((n * (sides + 1), 2))); c0, c1 = (np.broadcast_to(rgb(c) if isinstance(c, str) else c, (n, 3)) for c in (c0, c1)); C = np.concatenate([np.repeat(c0[:, None], sides, 1), c1[:, None]], 1); m.C[:, :3] = np.float32(C.reshape(-1, 3)); return m


def lay(P):
    """A loose polygon (fan from its middle)."""
    P = np.asarray(P, float); m = P.mean(0); n = len(P); V = np.concatenate([[m], P]); return V, np.array([(0, 1 + k, 1 + (k + 1) % n) for k in range(n)])


def draped(c, b, center, yaw, w, h, cell, nx=6, ny=3, flip=False, step=0.55, lift=0.05, tint=1.0):
    """One cutout picture pressed into the snow; skipped where the ground is too rough."""
    a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)]); r = np.array([math.cos(a), 0, -math.sin(a)]); U, V = np.meshgrid(np.linspace(-0.5, 0.5, 2 * nx + 1), np.linspace(-0.5, 0.5, 2 * ny + 1), indexing="ij"); o = np.asarray(center, float) + U[..., None] * w * r + V[..., None] * h * f; t, tri, _, _ = b.intersect(o.reshape(-1, 3), np.tile([0, -1.0, 0], (U.size, 1)), 60.0)
    if (tri < 0).any() or (np.abs(b.fn[tri][:, 1]) < 0.72).any():
        return False
    y = (o[..., 1].reshape(-1) - t).reshape(U.shape)
    if max(np.abs(np.diff(y, axis=0)).max(), np.abs(np.diff(y, axis=1)).max()) > step:
        return False
    y2 = y[::2, ::2].copy()
    for _ in range(6):
        fine = np.empty_like(y); fine[::2, ::2] = y2; fine[1::2, ::2] = (y2[1:] + y2[:-1]) / 2; fine[:, 1::2] = (fine[:, 2::2] + fine[:, :-1:2]) / 2; low = np.maximum(y - fine, 0); y2 += np.maximum.reduce([np.pad(low, 1)[1 + i:1 + i + low.shape[0], 1 + j:1 + j + low.shape[1]] for i in (-1, 0, 1) for j in (-1, 0, 1)])[::2, ::2] * 0.6
    o2 = o[::2, ::2]; P = np.stack([o2[..., 0], y2 + lift, o2[..., 2]], -1).reshape(-1, 3); I = np.array([q for i in range(nx) for j in range(ny) for k in [i * (ny + 1) + j] for q in ((k, k + 1, k + ny + 2), (k, k + ny + 2, k + ny + 1))]); fc = np.cross(P[I[0][1]] - P[I[0][0]], P[I[0][2]] - P[I[0][0]]); I = I if fc[1] > 0 else I[:, ::-1]
    v = V[::2, ::2] + 0.5; m = mf.Mesh(P, I, np.tile([0, 1.0, 0], (len(P), 1)), c.uv(cell, U[::2, ::2] + 0.5, 1 - v if flip else v).reshape(-1, 2)); m.C[:, :3] = tint; c.parts.setdefault("snowart", []).append(m); return True


def cel(c, m, light, tint=None, dark=(0.70, 0.40, 0.86)):
    """Painted like a comic: bright whatever the hour, three steps of shade that go to red and violet instead of brown. light: (azimuth, elevation)."""
    if tint is not None:
        m.C[:, :3] = np.float32(rgb(tint))
    a, e = math.radians(light[0]), math.radians(light[1]); L = unit([math.sin(a) * math.cos(e), math.sin(e) + 0.35, math.cos(a) * math.cos(e)]); k = m.face_normals() @ L; step = np.array([dark, (0.90, 0.80, 0.98), (1.0, 1.0, 1.0)])[(k > -0.25).astype(int) + (k > 0.30)]
    C = m.C.copy(); C[m.I.reshape(-1), :3] = m.C[m.I.reshape(-1), :3] * np.repeat(step, 3, 0); m.C = C; return c.B("glow", m)


def pool(c, x, z, y, R, wide, seed, bands, n=10):
    """A painted puddle, never lit: the one baked reflection of a map is brown or black in most corners. bands: (scale, color, (dx, dz)) from the rim inward."""
    a = np.linspace(0, 2 * math.pi, n + 1)[:-1]; r = R * (1 + 0.22 * np.sin(2 * a + seed) + 0.16 * np.sin(3 * a + 2.3 * seed)); q = np.stack([wide * r * np.cos(a), r * np.sin(a)], 1); P, I, C = [], [], []
    ring = [np.stack([x + k * q[:, 0] + R * o[0], 0 * a + y, z + k * q[:, 1] + R * o[1]], 1) for k, _, o in bands]
    for k, (_, col, o) in enumerate(bands):
        j = len(P); P += list(ring[k]); last = k == len(bands) - 1; P += [np.array([x + R * o[0], y, z + R * o[1]])] if last else list(ring[k + 1]); C += [rgb(col)] * (len(P) - j)
        for i in range(n):
            i2 = (i + 1) % n; I += [(j + n, j + i2, j + i)] if last else [(j + i, j + n + i, j + n + i2), (j + i, j + n + i2, j + i2)]
    P, I = np.array(P), np.array(I); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])[:, 1] < 0; I[f] = I[f][:, ::-1]; m = mf.Mesh(P, I, np.tile(UP, (len(P), 1)), np.zeros((len(P), 2))); return c.B("glow", m, np.array(C))
