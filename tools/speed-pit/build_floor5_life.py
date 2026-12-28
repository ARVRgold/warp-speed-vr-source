"""build_floor5_life - what grows in DEEP CUTS: a sea bed made of music. Kelp of cassette tape, coral of loudspeakers, tubas, microphone anemones,
brain coral of coiled cable, cymbal clams, organ pipes that smoke, chandeliers on their heads. Every function draws in the coordinates of k.here."""
import math

import numpy as np

import pitkit as pk
from pitkit import frame, mf, octa, rgb, rod, unit, unit_rows  # noqa: F401

TAPE = ("#8a5426", "#a86a2c", "#6e4420", "#c08a3a"); REEF = ("#ff6a5a", "#ffb03a", "#ff5fb0", "#3ad0c0", "#9a7af0", "#b8e04a"); BRASS, SILVER = "#f0b838", "#c8d4e8"


# =============================================================================================== shapes
def tinted(k, mesh, C, collide=None, mat="trim"):
    """A mesh with its own color at every corner (lit, without ink)."""
    n = mesh.nv; mesh.UV = np.float32(k.frames.skin.uv(("flat",), np.full(n, 0.5), np.full(n, 0.5))) if mat in ("trim", "cloth") else mesh.UV; C = np.asarray(C, float); mesh.C[:, :3] = np.float32((np.tile(C, (n, 1)) if C.ndim == 1 else C) * 1.16); k.bins.setdefault((mat, collide, k.group), []).append(k._in(mesh))


def hose(path, radii, seg=8, caps=True):
    """A round tube along a way with its own radius at every point."""
    P = np.asarray(path, float); r = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(np.atleast_1d(radii))), np.atleast_1d(radii)); D = unit_rows(np.gradient(P, axis=0)); u = unit(np.cross(D[0], [0.123, 0.95, 0.31])); V, N, T = [], [], np.arange(seg) * 2 * math.pi / seg
    for p, d, q in zip(P, D, r):
        u = unit(u - d * (u @ d)); v = np.cross(d, u); n = np.cos(T)[:, None] * u + np.sin(T)[:, None] * v; V.append(p + n * q); N.append(n)
    m = len(P); I = [t for i in range(m - 1) for j in range(seg) for a, b, c, e in ((i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j),) for t in ((a, b, c), (a, c, e))]; V, N = np.concatenate(V), np.concatenate(N); U = np.stack([np.tile(np.arange(seg) / seg, m), np.repeat(np.arange(m) / m, seg)], 1)
    if caps:
        for i, s in ((0, -1), (m - 1, 1)):
            o = len(V); V = np.concatenate([V, V[i * seg:(i + 1) * seg]]); N = np.concatenate([N, np.tile(D[i] * s, (seg, 1))]); U = np.concatenate([U, np.zeros((seg, 2))]); I += [(o, o + j, o + j + 1)[::s] for j in range(1, seg - 1)]
    return mf.Mesh(V, np.array(I), N, U)


def smoothed(k, path, radii, color, seg=8, collide=None, ends=1.0, caps=False):
    """A tube of flesh or bone: no ink frame, darker toward its ends."""
    m = hose(path, radii, seg, caps); v = m.UV[:, 1]; c = rgb(color) * ((1.00 + 0.16 * m.N[:, 1]) * (1 - (1 - ends) * np.abs(2 * v - 1) ** 3))[:, None]; tinted(k, m, c.clip(0, 1.25), collide)


def oval_card(k, cell, center, normal, w, h, seg=26):
    """A picture cut to an oval."""
    n = unit(np.asarray(normal, float)); u_ = unit(np.array([0, 1.0, 0]) - n * n[1]); r_ = np.cross(u_, n); a = np.arange(seg) * 2 * math.pi / seg; u0, v0, u1, v1 = k.cells_[cell]; Q = np.r_[[[0.0, 0.0]], np.stack([np.cos(a), np.sin(a)], 1)] * 0.485; P = np.asarray(center, float) + Q[:, :1] * 2 * w / 2 * r_ + Q[:, 1:] * 2 * h / 2 * u_; I = np.array([(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]); T = P[I[0]]; I = I if np.cross(T[1] - T[0], T[2] - T[0]) @ n > 0 else I[:, ::-1]; k.B(k.sheet_of[cell], mf.Mesh(P, I, np.tile(n, (seg + 1, 1)), np.float32(np.stack([u0 + (u1 - u0) * (0.5 + Q[:, 0]), v0 + (v1 - v0) * (0.5 + Q[:, 1])], 1))), (1, 1, 1))


def curve3(pts, n=6):
    return mf.catmull_rom(np.asarray(pts, float), n) if len(pts) > 2 else np.asarray(pts, float)


def onto(k, mesh, cell, nu=1, nv=1, tint=(1, 1, 1), collide=None):
    """A round thing with a picture of the sheet wrapped nu x nv times (every second time mirrored)."""
    u0, v0, u1, v1 = k.cells_[cell]; q = np.asarray(mesh.UV, float); lo, hi = q.min(0), q.max(0); q = (q - lo) / np.maximum(hi - lo, 1e-9) * [nu, nv]; q = 1 - np.abs(q % 2 - 1); mesh.UV = np.float32(np.stack([u0 + (u1 - u0) * q[:, 0], v0 + (v1 - v0) * q[:, 1]], 1)); k.B(k.sheet_of[cell], mesh, tint, collide)


def flat_(P, n, both=True):
    """A flat polygon (fan around its middle)."""
    P = np.asarray(P, float); n = unit(n); c = P.mean(0); Q = np.concatenate([[c], P]); m = len(P); I = np.array([(0, 1 + i, 1 + (i + 1) % m) for i in range(m)]); a = mf.Mesh(Q, I if np.cross(Q[1] - c, Q[2] - c) @ n > 0 else I[:, ::-1], np.tile(n, (m + 1, 1)), np.zeros((m + 1, 2))); return mf.concat([a, mf.Mesh(Q - n * 0.012, a.I[:, ::-1], -a.N, a.UV.copy())]) if both else a


# =============================================================================================== plants of tape
def tape(k, x, z, h=12.0, n=4, seed=0, y=0.0, w=0.42, cols=TAPE, lean=1.6, seg=11, reel=True):
    """Kelp: ribbons of cassette tape that rise from a reel and turn on their way up; one edge shines."""
    g = np.random.default_rng(900 + seed); t = np.linspace(0, 1, seg)
    for i in range(n):
        a, f, tw = g.uniform(0, 6.28), g.uniform(0, 6.28, 3), g.uniform(2.0, 5.0) * g.choice([-1, 1]); H = h * g.uniform(0.72, 1.0); r = 0.35 + lean * t ** 1.3 * 0.7; c = np.stack([x + r * np.cos(a) * 0.6 + 0.45 * np.sin(t * 6 + f[0]) * t, y + H * t, z + r * np.sin(a) * 0.6 + 0.45 * np.sin(t * 5 + f[1]) * t], 1); q = f[2] + tw * t; W = w * g.uniform(0.75, 1.15) * (0.55 + 0.45 * np.sin(np.pi * np.clip(t * 0.9 + 0.12, 0, 1))) / 2; d = np.stack([np.cos(q), 0.25 * np.sin(q * 2), np.sin(q)], 1) * W[:, None]
        col = rgb(cols[int(g.integers(0, len(cols)))]); hi = rgb("#ffd890"); shine = 0.5 + 0.5 * np.sin(q * 2 + 0.8)
        for s0, s1, e in ((-1.0, 0.62, 0.0), (0.62, 1.0, 1.0)):
            A, B = c + d * s0, c + d * s1; P = np.concatenate([A, B]); I = np.array([v for j in range(seg - 1) for v in ((j, j + 1, seg + j + 1), (j, seg + j + 1, seg + j))]); C = col * (0.55 + 0.75 * t)[:, None] * (1 - e) + (hi * 0.75 + col * 0.25) * (0.45 + 0.65 * shine)[:, None] * e; C = np.concatenate([C, C]).clip(0, 1); T = P[I]; nn = unit_rows(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); N = np.zeros_like(P); [np.add.at(N, I[:, v], nn) for v in range(3)]; N = unit_rows(N)
            tinted(k, mf.Mesh(P, I, N, np.zeros((len(P), 2))), C, mat="cloth")
    if reel:
        with k.here(x, z, float(g.uniform(0, 360)), y + 0.02, pitch=float(g.uniform(-14, 14))):
            k.T("black", mf.cylinder(0.62, 0.20, 12)); k.round_card("reel", (0, 0.215, 0), (0, 1, 0), 0.62, 12)


def cassette(k, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, q=0, solid=True):
    """A cassette as big as a door."""
    with k.here(x, z, yaw, y, pitch=pitch, roll=roll):
        k.T("black", mf.box(2.0 * s, 1.24 * s, 0.30 * s), "#4a3f5c"); [k.card("cassette:%d" % (q % 3), (0, 0.62 * s, e * 0.152 * s), (0, 0, e), 1.96 * s, 1.20 * s) for e in (-1, 1)]; solid and k.block((0, 0.62 * s, 0), (2.0 * s, 1.24 * s, 0.32 * s), "plastic cassette")


# =============================================================================================== animals that are instruments
def cones(k, x, z, s=1.0, seed=0, y=0.0, n=5, tint=None, glow=None, solid=True):
    """Coral of loudspeakers: arms that end in cones."""
    g = np.random.default_rng(300 + seed); c = tint or REEF[seed % len(REEF)]; k.P(hose([(x, y - 0.3, z), (x, y + 0.45 * s, z)], [0.36 * s, 0.24 * s], 7, False), rgb(c) * 0.62)
    for i in range(n):
        a = 6.28 * i / n + g.uniform(-0.4, 0.4); el = g.uniform(0.35, 1.25); L = s * g.uniform(0.7, 1.5); d = np.array([math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)]); p0 = np.array([x, y + 0.35 * s, z]); p1 = p0 + d * L; k.P(hose(curve3([p0, p0 + (d + [0, 0.35, 0]) * L * 0.5, p1], 3), [0.13 * s, 0.08 * s], 6, False), rgb(c) * 0.72); r = s * g.uniform(0.30, 0.52); f = unit(d + [0, 0.25, 0]); M = frame(p1, f)
        k.P(mf.lathe([(0.10 * s, -0.10 * s), (r * 0.55, 0.12 * s), (r, 0.34 * s)], 10, cap_ends=False).rotate(x=90).transform(M), c); k.round_card("cone", p1 + f * 0.24 * s, f, r * 0.88, 10, tint=rgb(c) * 0.35 + 0.65); glow and k.glow(mf.sphere(0.16 * r + 0.03, 6, 4).move(*(p1 + f * 0.30 * s)), glow, 1.1)
    solid and k.block((x, y + 0.6 * s, z), (1.1 * s, 1.6 * s, 1.1 * s), "coral")


def tuba(k, x, z, s=1.0, yaw=0.0, y=0.0, roll=0.0, tint=BRASS, solid=True, fishy=False):
    """A tuba that took root: loops, three valves, a bell full of water."""
    with k.here(x, z, yaw, y - 0.1 * s, roll=roll):
        t = np.linspace(0, 1, 26); a = -0.5 + t * 2 * math.pi * 1.78; R = (0.62 - 0.14 * t) * s; p = np.stack([R * np.cos(a) * 0.86, 0.85 * s + R * np.sin(a) * 1.25, 0.14 * s * np.sin(t * 9)], 1); k.T("brass", hose(p, [0.17 * s, 0.13 * s, 0.10 * s, 0.07 * s], 7), tint); up = [(0.52 * s, 0.55 * s, 0), (0.60 * s, 1.25 * s, 0.02 * s), (0.50 * s, 1.95 * s, 0.05 * s)]; k.T("brass", hose(curve3(up, 3), [0.17 * s, 0.21 * s, 0.27 * s], 9, False), tint)
        k.T("brass", mf.lathe([(0.27 * s, 0.0), (0.34 * s, 0.25 * s), (0.52 * s, 0.46 * s), (0.86 * s, 0.60 * s), (0.90 * s, 0.63 * s), (0.50 * s, 0.50 * s), (0.30 * s, 0.25 * s)], 16, cap_ends=False).move(0.50 * s, 1.93 * s, 0.05 * s), tint); k.T("black", mf.disc(0.36 * s, 12).move(0.50 * s, 2.27 * s, 0.05 * s))
        [k.T("steel", mf.cylinder(0.065 * s, 0.42 * s, 7).move((-0.16 + 0.17 * i) * s, 0.72 * s, 0.16 * s), SILVER) or k.T("white", mf.cylinder(0.05 * s, 0.05 * s, 6).move((-0.16 + 0.17 * i) * s, (1.17 + 0.05 * (i % 2)) * s, 0.16 * s)) for i in range(3)]
        if solid:
            k.block((0.1 * s, 1.0 * s, 0), ((1.7 if s > 3 else 1.5) * s, 2.0 * s, (0.75 if s > 3 else 0.6) * s), "brass tuba")
            s > 3 and k.block((0.50 * s, 2.24 * s, 0.05 * s), (1.5 * s, 0.70 * s, 1.5 * s), "brass bell")      # nobody swims into the horn


def sax(k, x, z, s=1.0, yaw=0.0, y=0.0, tint=BRASS, roll=0.0, solid=True):
    with k.here(x, z, yaw, y, roll=roll):
        p = curve3([(-0.05 * s, 2.75 * s, 0), (0.15 * s, 2.85 * s, 0), (0.30 * s, 2.55 * s, 0), (0.30 * s, 1.5 * s, 0), (0.28 * s, 0.55 * s, 0), (0.02 * s, 0.12 * s, 0), (-0.32 * s, 0.35 * s, 0), (-0.42 * s, 0.95 * s, 0.05)], 4); k.T("brass", hose(p, [0.035 * s, 0.06 * s, 0.09 * s, 0.12 * s, 0.16 * s, 0.20 * s, 0.24 * s, 0.30 * s], 8, False), tint)
        f = unit(p[-1] - p[-2]); k.T("brass", mf.lathe([(0.30 * s, 0.0), (0.40 * s, 0.22 * s), (0.56 * s, 0.36 * s), (0.42 * s, 0.24 * s), (0.26 * s, 0.02 * s)], 12, cap_ends=False).rotate(x=90).transform(frame(p[-1], f)), tint); k.T("black", mf.disc(0.30 * s, 10).rotate(x=90).transform(frame(p[-1] + f * 0.10 * s, f))); [k.T("white", mf.cylinder(0.065 * s, 0.05 * s, 7).rotate(x=90).move((0.30 - 0.002 * i) * s, (0.8 + 0.24 * i) * s, 0.13 * s), "#fff0c8") for i in range(6)]; solid and k.block((0, 1.35 * s, 0), ((1.15 if s > 3 else 0.9) * s, 2.9 * s, (0.8 if s > 3 else 0.5) * s), "brass horn")


def mics(k, x, z, s=1.0, seed=0, y=0.0, n=6, glow=False, solid=True):
    """An anemone: microphones on bending necks, foam balls in all colors."""
    g = np.random.default_rng(500 + seed); k.P(mf.sphere(0.46 * s, 10, 5).scale(1, 0.55, 1).move(x, y + 0.05, z), "#7a3a6a")
    for i in range(n):
        a = 6.28 * i / n + g.uniform(-0.3, 0.3); L = s * g.uniform(0.7, 1.35); o = np.array([math.cos(a), 0, math.sin(a)]); p = curve3([np.array([x, y + 0.15 * s, z]) + o * 0.18 * s, np.array([x, y + 0.6 * L, z]) + o * 0.30 * s, np.array([x, y + L, z]) + o * (0.45 + 0.25 * g.random()) * s], 3); k.T("steel", hose(p, [0.07 * s, 0.05 * s], 6, False), "#5a5f7a"); f = unit(p[-1] - p[-2]); c = REEF[(seed + i) % len(REEF)]; q = p[-1] + f * 0.12 * s; onto(k, mf.sphere(0.21 * s, 8, 6).move(*q), "foam", 2, 1, tint=c); k.T("steel", hose([p[-1] - f * 0.10 * s, p[-1] + f * 0.02 * s], [0.06 * s, 0.13 * s], 7, False), SILVER)
        glow and k.halo(q, 0.55 * s, c, 0.30)
    solid and k.block((x, y + 0.5 * s, z), (0.8 * s, 1.0 * s, 0.8 * s), "coral")


def brain(k, x, z, s=1.0, seed=0, y=0.0, tint=None, solid=True):
    """Brain coral: a ball of coiled telephone cable."""
    c = tint or REEF[(seed * 2 + 1) % len(REEF)]; onto(k, mf.sphere(s, 16, 8).scale(1.1, 0.75, 1.0).rotate(y=seed * 40).move(x, y + 0.12 * s, z), "coil", 4, 2, tint=c); solid and k.block((x, y + 0.4 * s, z), (1.5 * s, 0.9 * s, 1.5 * s), "coral")


def clam(k, x, z, s=1.0, yaw=0.0, y=0.0, pearl="#fff0c8", tint=BRASS, open_=38.0, solid=True):
    """A clam of two cymbals, a lamp for a pearl."""
    pr_ = [(0.0, 0.16 * s), (0.16 * s, 0.15 * s), (0.22 * s, 0.09 * s), (0.6 * s, 0.05 * s), (1.0 * s, 0.0)]
    with k.here(x, z, yaw, y + 0.16 * s):
        d = mf.lathe(pr_[::-1], 18, cap_ends=False); k.T("brass", mf.concat([d.copy(), d.copy().flip()]).rotate(x=180), tint); u = mf.concat([d.copy(), d.copy().flip()]).move(0, 0, s).rotate(x=-open_).move(0, 0.03, -s); k.T("brass", u, tint); k.P(mf.sphere(0.55 * s, 10, 5).scale(1.2, 0.25, 1.1).move(0, 0.02, 0), "#ff8aa0"); k.glow(mf.sphere(0.20 * s, 9, 6).move(0, 0.20 * s, 0.1 * s), pearl, 1.1); k.halo((0, 0.2 * s, 0.1 * s), 0.7 * s, pearl, 0.4)
        solid and k.block((0, 0.2 * s, 0), (1.5 * s, 0.6 * s, 1.5 * s), "brass cymbal")


def pick(k, p, n, s=0.4, tint="#ff5fb0", spin=0.0):
    """A starfish of five guitar picks."""
    n = unit(n); u = unit(np.cross(n, [0.21, 0.9, 0.37])); v = np.cross(n, u); p = np.asarray(p, float); S = np.array([(0.10, -0.06), (0.30, -0.30), (0.62, -0.36), (0.92, -0.20), (1.02, 0.0), (0.92, 0.20), (0.62, 0.36), (0.30, 0.30), (0.10, 0.06)]) * s
    for i in range(5):
        a = spin + i * 2 * math.pi / 5; d, e = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a); k.P(flat_(p + S[:, :1] * d + S[:, 1:] * e * 0.8 + n * (0.05 + 0.004 * i), n, False), rgb(tint) * (1.0 if i % 2 else 0.82))
    k.P(mf.sphere(0.15 * s, 6, 4).move(*(p + n * 0.06)), rgb(tint) * 0.6)


def drum(k, x, z, r=0.7, h=0.5, yaw=0.0, y=0.0, pitch=0.0, roll=0.0, tint="#c83a5a", solid=True, head="drumhead"):
    """A drum on its side: the head looks along +z."""
    with k.here(x, z, yaw, y, pitch=pitch, roll=roll):
        k.P(mf.cylinder(r, h, 18, False).rotate(x=90).move(0, r, -h / 2), tint); [k.round_card(head, (0, r, e * h / 2), (0, 0, e), r, 18) for e in (-1, 1)]; [k.T("steel", mf.torus(r * 1.02, 0.045 * r + 0.012, 18, 4).rotate(x=90).move(0, r, e * h / 2), SILVER) for e in (-1, 1)]; [k.T("steel", rod((r * 1.05 * math.cos(a), r + r * 1.05 * math.sin(a), -h * 0.42), (r * 1.05 * math.cos(a), r + r * 1.05 * math.sin(a), h * 0.42), 0.018), SILVER) for a in np.arange(8) * math.pi / 4 + 0.2]; solid and k.block((0, r, 0), (1.7 * r, 1.9 * r, h), "drum")


def vinyl(k, p, n, r=0.5, label="#ff5fb0"):
    n = unit(n); p = np.asarray(p, float); u = unit(np.cross(n, [0.13, 0.2, 0.95] if abs(n[2]) < 0.9 else [0, 1.0, 0])); v = np.cross(n, u); ring = lambda q, m, o: p + n * o + q * (np.cos(np.arange(m) * 2 * math.pi / m)[:, None] * u + np.sin(np.arange(m) * 2 * math.pi / m)[:, None] * v); k.P(flat_(ring(r, 14, 0.0), n), "#2a2438")           # noqa: E731
    for e in (1, -1):
        k.P(flat_(ring(r * 0.72, 12, 0.006 if e > 0 else -0.020), n * e, False), "#3a3350"); k.P(flat_(ring(r * 0.34, 8, 0.012 if e > 0 else -0.026), n * e, False), label); k.P(flat_(ring(r * 0.06, 4, 0.018 if e > 0 else -0.032), n * e, False), "#fff0d8")


def fan(k, x, z, s=1.0, yaw=0.0, seed=0, y=0.0):
    """A sea fan that carries records instead of leaves."""
    g = np.random.default_rng(700 + seed)
    with k.here(x, z, yaw, y):
        k.P(hose([(0, -0.2, 0), (0, 0.6 * s, 0)], [0.10 * s, 0.07 * s], 6, False), "#7a3a8a")
        for i, a in enumerate(np.linspace(0.45, 2.70, 6)):
            L = s * g.uniform(1.0, 1.7); q = np.array([L * math.cos(a), 0.5 * s + L * math.sin(a), 0.05 * (i % 2)]); k.P(hose(curve3([(0, 0.5 * s, 0), q * 0.55 + [0, 0.30 * s, 0], q], 3), [0.05 * s, 0.025 * s], 5, False), "#7a3a8a"); vinyl(k, q, (g.uniform(-0.3, 0.3), g.uniform(-0.2, 0.2), 1), s * g.uniform(0.26, 0.42), REEF[(i + seed) % 6])


def organ(k, x, z, s=1.0, seed=0, y=0.0, hot="#ff7a2a", n=7, power=12.0, smoke=True, solid=True):
    """A black smoker: organ pipes that grow out of the ground, fire in their mouths."""
    g = np.random.default_rng(800 + seed); onto(k, mf.sphere(1.25 * s, 10, 5).scale(1, 0.42, 1).move(x, y, z), "coil", 3, 1, tint="#6a5a78")
    for i in range(n):
        a = i * 2.4; r = 0.22 * s * math.sqrt(i) * 1.15; h = s * (2.9 - 0.30 * i) * g.uniform(0.9, 1.1); q = 0.20 * s * g.uniform(0.85, 1.15); X, Z = x + r * math.cos(a), z + r * math.sin(a); k.T("steel", mf.lathe([(q * 0.55, 0.0), (q, 0.35 * s), (q, h), (q * 1.12, h), (q * 1.12, h + 0.06 * s), (q * 0.8, h + 0.06 * s)], 9, cap_ends=False).move(X, y, Z), ("#a8a0c8", "#8a84b0", "#c0b0b8")[i % 3]); k.glow(mf.disc(q * 0.82, 9).move(X, y + h + 0.03 * s, Z), hot, 1.0); o = np.array([math.cos(a), 0, math.sin(a)]) if i else np.array([0, 0, -1.0]); c = np.array([X, y + 0.62 * s, Z]) + o * q * 1.02; e = np.array([-o[2], 0, o[0]]); k.glow(flat_([c - e * q * 0.5, c + e * q * 0.5, c + e * q * 0.35 + [0, 0.30 * s, 0], c - e * q * 0.35 + [0, 0.30 * s, 0]], o, False), hot, 1.0)
    smoke and k.light_beam((x, y + 2.4 * s, z), (x + 0.5 * s, y + 7.5 * s, z), 0.35 * s, 1.3 * s, hot, 0.30, 0.0); k.halo((x, y + 2.6 * s, z), 1.6 * s, hot, 0.35); power and k.lamp((x, y + 3.2 * s, z), hot, power, 9 * s + 3); solid and k.block((x, y + 1.3 * s, z), (1.5 * s, 2.6 * s, 1.5 * s), "steel pipe")


# =============================================================================================== chains, anchors, wrecks
def chain(k, p0, p1, r=0.30, sag=0.4, tint="#8a8298", thick=0.24, solid=False):
    """Big links, every second one turned."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = np.linalg.norm(p1 - p0); n = max(2, int(round(L / (r * 2.3)))); t = np.linspace(0, 1, n + 1); P = p0 + (p1 - p0) * t[:, None] - np.array([0, 1, 0]) * (np.sin(np.pi * t) * sag)[:, None]
    for i in range(n):
        a, b = P[i], P[i + 1]; f = unit(b - a); k.T("iron", mf.torus(r, r * thick, 10, 5).scale(0.72, 1, 1.42).rotate(z=90 * (i % 2) + 20).transform(frame((a + b) / 2, f)), tint)
    if solid:
        c = (p0 + p1) / 2; k.block(tuple(c), tuple(np.maximum(np.abs(p1 - p0), 2 * r)), "iron chain")


def anchor(k, x, z, s=1.0, yaw=0.0, y=0.0, pitch=0.0, roll=0.0, tint="#7a7290", solid=True):
    with k.here(x, z, yaw, y, pitch=pitch, roll=roll):
        k.T("iron", hose([(0, 0.1 * s, 0), (0, 3.0 * s, 0)], [0.22 * s, 0.15 * s], 7), tint); k.T("iron", mf.torus(0.32 * s, 0.075 * s, 12, 5).rotate(x=90).move(0, 3.3 * s, 0), tint); k.T("iron", hose([(-0.95 * s, 2.5 * s, 0), (0.95 * s, 2.5 * s, 0)], [0.10 * s], 6), tint); p = curve3([(-1.35 * s, 1.15 * s, 0), (-0.95 * s, 0.35 * s, 0), (0, 0.0, 0), (0.95 * s, 0.35 * s, 0), (1.35 * s, 1.15 * s, 0)], 3); k.T("iron", hose(p, [0.08 * s, 0.17 * s, 0.24 * s, 0.17 * s, 0.08 * s], 7), tint)
        [k.T("iron", mf.cone(0.34 * s, 0.62 * s, 4).scale(1, 1, 0.4).rotate(z=e * -22).move(e * 1.36 * s, 0.95 * s, 0), tint) for e in (-1, 1)]; solid and k.block((0, 1.6 * s, 0), (1.0 * s, 3.2 * s, 0.6 * s), "iron anchor")


def boulder(k, x, z, s=1.0, seed=0, y=0.0, tint="#7a90a0", solid=True, squash=0.7):
    m = mf.rock(2 * s, seed, 1, 0.65, 0.30, True).scale(1, squash, 1).move(x, y + 0.30 * s, z); m.UV = np.float32(np.stack([m.P[:, 0] + m.P[:, 1] * 0.4, m.P[:, 2] + m.P[:, 1] * 0.7], 1)); k.B("rock", m, tint, "mesh" if solid else None)


def chandelier(k, x, z, s=1.0, y=0.0, up=1, arms=8, color="#ffd070", power=30.0, solid=True, tiers=2):
    """A chandelier. up = 1: it grows out of the floor, for the ship lies on its head."""
    Y = lambda v: y + up * v * s                                             # noqa: E731
    k.T("brass", hose([(x, Y(0), z), (x, Y(0.5), z), (x, Y(0.7), z), (x, Y(1.4), z), (x, Y(1.7), z), (x, Y(2.6), z), (x, Y(3.2), z)], [0.42 * s, 0.16 * s, 0.26 * s, 0.10 * s, 0.30 * s, 0.12 * s, 0.34 * s], 7), BRASS); k.T("brass", mf.sphere(0.36 * s, 8, 5).move(x, Y(3.4), z), BRASS)
    for j in range(tiers):
        R, h0 = (1.9 - 0.75 * j) * s, 2.9 - 1.15 * (1 - j) if tiers > 1 else 2.6; h0 = 1.55 + 1.15 * j; m = max(5, arms - 2 * j)
        for i in range(m):
            a = 2 * math.pi * (i + 0.5 * j) / m; o = np.array([math.cos(a), 0, math.sin(a)]); at = lambda r, v: np.array([x, Y(v), z]) + o * r; k.T("brass", hose(curve3([at(0.15 * s, h0), at(R * 0.5, h0 + 0.42), at(R * 0.95, h0 + 0.10), at(R, h0 - 0.35)], 2), [0.06 * s, 0.035 * s], 3, False), BRASS); p = at(R, h0 - 0.42); k.T("brass", mf.lathe([(0.05 * s, 0.0), (0.17 * s, -0.10 * s * up), (0.19 * s, -0.12 * s * up)][::up], 6, cap_ends=False).move(*p), BRASS); k.glow(mf.sphere(0.13 * s, 6, 3).scale(1, 1.5, 1).move(*(p - [0, up * 0.26 * s, 0])), color, 1.1); i % 2 == 0 and k.halo(p - [0, up * 0.26 * s, 0], 0.62 * s, color, 0.40)
            q = [at(R * (0.25 + 0.75 * t), h0 - 0.10 + 0.55 * math.sin(math.pi * t) * 0.4 + 0.1) for t in (0.1, 0.45, 0.8)]; [k.glow(octa(v + np.array([0, up * 0.20 * s, 0]), 0.055 * s, 0.10 * s), "#d8f0ff", 0.95) for v in q[1:2]]
    power and k.lamp((x, Y(2.6), z), color, power, 10 * s + 4); solid and k.block((x, Y(1.7), z), (1.4 * s, 3.4 * s, 1.4 * s), "brass chandelier")


def piano(k, x, z, yaw=0.0, y=0.0, pitch=0.0, roll=0.0, s=1.0, tint="#2a2238", lid=True, solid=True):
    """A grand piano; its keys look along +z."""
    with k.here(x, z, yaw, y, pitch=pitch, roll=roll):
        t = [(0.78, 0.55), (0.78, -0.60), (0.66, -1.00), (0.30, -1.25), (-0.10, -1.55), (-0.50, -1.70), (-0.78, -1.45), (-0.78, 0.55)]; Q = np.array(t) * s; top, low = 1.02 * s, 0.70 * s; cc = Q.mean(0)
        for i in range(len(Q)):
            a, b = Q[i], Q[(i + 1) % len(Q)]; n = np.array([-(b - a)[1], 0, (b - a)[0]]); m_ = (a + b) / 2 - cc; n = n if n[[0, 2]] @ m_ > 0 else -n; P = [(a[0], low, a[1]), (b[0], low, b[1]), (b[0], top, b[1]), (a[0], top, a[1])]; k.P(flat_(P, n, False), tint)
        k.P(flat_([(a, top - 0.06 * s, b) for a, b in Q], (0, 1, 0), False), "#c88a3a"); k.P(flat_([(a, low, b) for a, b in Q], (0, -1, 0), False), tint); k.T("black", mf.box(1.56 * s, 0.10 * s, 0.34 * s).move(0, 0.74 * s, 0.70 * s), tint); k.card("keys", (0, 0.845 * s, 0.70 * s), (0, 1, 0), 1.46 * s, 0.30 * s, up=(0, 0, -1)); [k.T("black", mf.cylinder(0.06 * s, 0.72 * s, 7).move(a * s, 0, b * s), tint) for a, b in ((-0.62, 0.45), (0.62, 0.45), (-0.45, -1.35))]
        if lid:
            e = math.radians(42); P = [((-0.78 + (a / s + 0.78) * math.cos(e)) * s, top + (a / s + 0.78) * math.sin(e) * s, b) for a, b in Q]; k.P(flat_(P, (-math.sin(e), math.cos(e), 0)), rgb(tint) * 1.5); k.T("wood", rod((0.55 * s, top, -0.3 * s), (0.18 * s, top + 0.86 * s, -0.3 * s), 0.02 * s))
        solid and k.block((0, 0.55 * s, -0.4 * s), (1.56 * s, 1.1 * s, 2.3 * s), "wood piano")


def bubbles(k, x, z, y0, y1, n=14, seed=0, r=0.09, wide=0.5, color="#c8f8ff"):
    """A string of bubbles that stands still (the moving ones come from the game)."""
    g = np.random.default_rng(100 + seed)
    for t in g.uniform(0, 1, n):
        p = (x + g.normal() * wide * (0.3 + t), y0 + (y1 - y0) * t, z + g.normal() * wide * (0.3 + t)); q = r * g.uniform(0.4, 1.3); m = mf.torus(q, q * 0.16, 9, 3).rotate(x=90, y=float(g.uniform(0, 180))).move(*p); k.glow(m, color, 0.9); k.glow(octa((p[0] - q * 0.4, p[1] + q * 0.45, p[2]), q * 0.2), "#ffffff", 1.0)


def lantern(k, x, z, y=0.0, h=3.4, color="#ffb84a", power=16.0, reach=11.0, solid=True):
    """A harbor lantern on a post."""
    k.T("wood", mf.cylinder(0.09, h, 7).move(x, y, z), "#8a5a34"); k.T("iron", rod((x, y + h - 0.1, z), (x + 0.5, y + h + 0.05, z), 0.03)); lamp(k, x + 0.5, y + h - 0.42, z, color, power, reach); solid and k.block((x, y + h / 2, z), (0.2, h, 0.2), "wood post")


def lamp(k, x, y, z, color="#ffb84a", power=16.0, reach=11.0, s=1.0, halo=1.0):
    """A ship's lantern that hangs with its handle at y + .4."""
    k.glow(mf.cylinder(0.13 * s, 0.26 * s, 8, False).move(x, y - 0.10 * s, z), color, 1.1); k.T("brass", mf.lathe([(0.17 * s, -0.12 * s), (0.17 * s, -0.09 * s)], 8, cap_ends=True).move(x, y - 0.02, z), BRASS); k.T("brass", mf.lathe([(0.20 * s, 0.15 * s), (0.12 * s, 0.26 * s), (0.04 * s, 0.33 * s)], 8, cap_ends=False).move(x, y, z), BRASS); k.halo((x, y + 0.03, z), 0.75 * s * halo, color, 0.42); power and k.lamp((x, y - 0.15, z), color, power, reach)
