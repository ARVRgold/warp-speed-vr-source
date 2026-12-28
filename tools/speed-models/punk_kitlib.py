"""Procedural appearance-kit toolkit for PlayableR23 outfits.

Builds closed swept surfaces (lofts, tubes, cones), packs them into one 1024 atlas, bakes
procedural PBR maps per texel from the true 3D surface point, and writes the exact
R23 .meshbin (magic 0x52323341, float32 position/normal/uv + int32 indices) consumed by
R23PlayerAppearance.Kit.Build.

Part author spaces (all metres unless noted; +z is the avatar front, +x the avatar right):
  Jacket      preview world  -> local (x, (y-1.20)/.55, z)
  ChestPlate  preview world  -> local (x, y-1.24, z-.17)      (chestplateFollowsJacket)
  Belt        preview world  -> local (x, y-.91, z)
  L/RBoot     preview world  -> local (x-side*.13, y-.08, z-.03)
  AvatarHead  head local (eye height 1.68, face toward +z)
  limbs       normalised segment units (x,z * diameter, y * length; legs/forearm front is -z)
"""
import json, os, struct
import numpy as np
from PIL import Image

TEX = 1024
PAD = 3
PART_ORDER = ["Jacket", "ChestPlate", "Belt", "LUpperArm", "RUpperArm", "LForearm", "RForearm",
              "LThigh", "RThigh", "LShin", "RShin", "LBoot", "RBoot", "AvatarHead"]
LIMB_METRIC = {"Thigh": (.14, .40), "Shin": (.115, .39), "UpperArm": (.105, .23), "Forearm": (.085, .21)}


def hexrgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255. for i in (0, 2, 4)])


# ------------------------------------------------------------------ noise
def _hash(ix, iy, iz, seed):
    with np.errstate(over='ignore'):
        h = (ix * np.int64(73856093)) ^ (iy * np.int64(19349663)) ^ (iz * np.int64(83492791)) ^ np.int64(seed * 97531 + 12345)
        h = (h ^ (h >> 13)) * np.int64(1274126177)
        h = h ^ (h >> 16)
    return (h & 0xFFFFFF).astype(np.float64) / float(0xFFFFFF)


def vnoise(p, seed=0):
    p = np.asarray(p, float)
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f)
    out = 0.
    for dx in (0, 1):
        wx = f[..., 0] if dx else 1 - f[..., 0]
        for dy in (0, 1):
            wy = f[..., 1] if dy else 1 - f[..., 1]
            for dz in (0, 1):
                wz = f[..., 2] if dz else 1 - f[..., 2]
                out = out + wx * wy * wz * _hash(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz, seed)
    return out


def fbm(p, octaves=4, seed=0):
    tot, amp, norm = 0., 1., 0.
    for k in range(octaves):
        tot = tot + amp * vnoise(p * (2 ** k), seed + k * 17); norm += amp; amp *= .5
    return tot / norm


def cellular(p, seed=0):
    """distance to nearest jittered feature point (3D Worley), returns (d1, d2)."""
    p = np.asarray(p, float); i = np.floor(p).astype(np.int64)
    d1 = np.full(p.shape[:-1], 9.); d2 = np.full(p.shape[:-1], 9.)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                cx, cy, cz = i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz
                fx = cx + _hash(cx, cy, cz, seed); fy = cy + _hash(cx, cy, cz, seed + 1); fz = cz + _hash(cx, cy, cz, seed + 2)
                d = np.sqrt((p[..., 0] - fx) ** 2 + (p[..., 1] - fy) ** 2 + (p[..., 2] - fz) ** 2)
                d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    return d1, d2


def smooth(e0, e1, x):
    d = e1 - e0; d = np.where(np.abs(d) < 1e-9, 1e-9, d)
    t = np.clip((x - e0) / d, 0, 1); return t * t * (3 - 2 * t)


def band(x, a, b, soft=.002):
    return smooth(a - soft, a + soft, x) * (1 - smooth(b - soft, b + soft, x))


# ------------------------------------------------------------------ geometry
def superellipse(theta, e):
    c, s = np.cos(theta), np.sin(theta)
    return np.sign(c) * np.abs(c) ** (2. / e), np.sign(s) * np.abs(s) ** (2. / e)


def interp(xs, ys):
    xs = np.asarray(xs, float); ys = np.asarray(ys, float)
    return lambda t: np.interp(t, xs, ys)


def const(c):
    return lambda t: np.full(np.shape(t), float(c))


class Sweep:
    """Closed swept surface. center(t)->(...,3); frame(t)->(T,E1,E2) each (...,3);
    section half extents A (along E1), Bp (+E2), Bn (-E2) and superellipse exponent ex as
    functions of body parameter t in [0,1]. Dome caps (cap0/cap1 lengths) close both ends;
    mod(theta, t) adds a radial offset (metres in author space) for sculpted relief."""

    def __init__(self, center, frame, A, Bp, Bn=None, ex=None, cap=(0., 0.), capfrac=(.1, .1), mod=None,
                 theta0=0., nu=32, nv=24, tag='', part='', ring=False, metric=None, side=0, data=None):
        self.center, self.frame, self.A, self.Bp = center, frame, A, Bp
        self.Bn = Bn or Bp; self.ex = ex or const(2.)
        self.cap, self.capfrac, self.mod, self.theta0 = cap, capfrac, mod, theta0
        self.nu, self.nv, self.tag, self.part, self.ring, self.side = nu, nv, tag, part, ring, side
        self.data = data or {}
        self.sign = 1
        if ring: self.capfrac = (0., 0.)

    def __call__(self, u, v):
        u = np.asarray(u, float); v = np.asarray(v, float)
        c0, c1 = self.capfrac
        t = np.clip((v - c0) / max(1e-9, 1 - c0 - c1), 0, 1)
        scale = np.ones_like(v); shift = np.zeros_like(v)
        if c0 > 0:
            k = np.clip(v / c0, 0, 1); m = v < c0
            phi = k * np.pi / 2
            scale = np.where(m, np.sin(phi), scale); shift = np.where(m, -self.cap[0] * np.cos(phi), shift)
        if c1 > 0:
            k = np.clip((1 - v) / c1, 0, 1); m = v > 1 - c1
            phi = k * np.pi / 2
            scale = np.where(m, np.sin(phi), scale); shift = np.where(m, self.cap[1] * np.cos(phi), shift)
        theta = self.theta0 + 2 * np.pi * u
        T, E1, E2 = self.frame(t)
        cx, sz = superellipse(theta, self.ex(t))
        X = self.A(t) * cx
        Y = np.where(sz >= 0, self.Bp(t), self.Bn(t)) * sz
        if self.mod is not None:
            r = np.sqrt(X * X + Y * Y) + 1e-12
            off = self.mod(theta, t) * scale
            X = X + off * X / r; Y = Y + off * Y / r
        X = X * scale; Y = Y * scale
        C = self.center(t)
        return C + T * shift[..., None] + E1 * X[..., None] + E2 * Y[..., None]


def axis_frame(T, E1):
    T = np.asarray(T, float); T = T / np.linalg.norm(T)
    E1 = np.asarray(E1, float); E1 = E1 - T * np.dot(E1, T); E1 /= np.linalg.norm(E1)
    E2 = np.cross(T, E1)
    return lambda t: (np.broadcast_to(T, np.shape(t) + (3,)), np.broadcast_to(E1, np.shape(t) + (3,)), np.broadcast_to(E2, np.shape(t) + (3,)))


def line_center(p0, p1):
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    return lambda t: p0 + (p1 - p0) * np.asarray(t)[..., None]


def loft_y(y0, y1, prof, cx=0., cz=0., **kw):
    """Vertical loft: prof(t) gives dict-like callables; E1=+x, E2=+z (front for torso)."""
    cxf = cx if callable(cx) else const(cx); czf = cz if callable(cz) else const(cz)
    def center(t):
        t = np.asarray(t, float)
        return np.stack([cxf(t), y0 + (y1 - y0) * t, czf(t)], -1)
    def frame(t):  # T=+y, E1=+x, E2=+z (theta=pi/2 is +z); winding is fixed later by signed volume
        sh = np.shape(t) + (3,)
        return (np.broadcast_to([0., 1, 0], sh), np.broadcast_to([1., 0, 0], sh), np.broadcast_to([0., 0, 1], sh))
    return Sweep(center, frame, **prof, **kw)


def curve_frame(curve, ref, periodic=False):
    ref = ref if callable(ref) else np.asarray(ref, float)
    def frame(t):
        t = np.asarray(t, float); dt = 1e-4
        if periodic: T = curve((t + dt) % 1.0) - curve((t - dt) % 1.0)
        else: T = curve(np.clip(t + dt, 0, 1)) - curve(np.clip(t - dt, 0, 1))
        T = T / np.maximum(1e-12, np.linalg.norm(T, axis=-1, keepdims=True))
        r = ref if not callable(ref) else ref(t)
        E1 = np.cross(np.broadcast_to(r, T.shape), T)
        E1 = E1 / np.maximum(1e-12, np.linalg.norm(E1, axis=-1, keepdims=True))
        E2 = np.cross(T, E1)
        return T, E1, E2
    return frame


def tube(curve, A, Bp=None, ref=(0, 1, 0), ex=None, cap=None, ring=False, **kw):
    """Sweep a section along curve(t)->(...,3). ref steers the section roll: E1 = ref x T."""
    A = A if callable(A) else const(A)
    Bp = A if Bp is None else (Bp if callable(Bp) else const(Bp))
    if ex is not None and not callable(ex): ex = const(ex)
    if ring:
        return Sweep(curve, curve_frame(curve, ref, True), A, Bp, ex=ex, ring=True, **kw)
    if cap is None: cap = (min(.6 * float(A(0.)), .03), min(.6 * float(A(1.)), .03))
    return Sweep(curve, curve_frame(curve, ref), A, Bp, ex=ex, cap=cap, capfrac=kw.pop('capfrac', (.12, .12)), **kw)


def cone(base, tip, r0, r1=0., ex=2., e1=None, flat=1., **kw):
    """Tapered spike from base to tip. flat squashes the E2 axis (blades)."""
    base = np.asarray(base, float); tip = np.asarray(tip, float)
    T = tip - base
    if e1 is None: e1 = np.cross([0, 1, 0], T) if abs(T[1]) < .9 * np.linalg.norm(T) else np.cross([1, 0, 0], T)
    A = lambda t: r0 + (r1 - r0) * np.asarray(t)
    B = lambda t: (r0 + (r1 - r0) * np.asarray(t)) * flat
    return Sweep(line_center(base, tip), axis_frame(T, e1), A, B, ex=const(ex), cap=(r0 * .3, max(r1, 1e-4) * .3),
                 capfrac=(.1, .08), **kw)


def ellipsoid(c, rx, ry, rz, nu=24, nv=16, e1=(1, 0, 0), axis=(0, 1, 0), ex=2., **kw):
    c = np.asarray(c, float); axis = np.asarray(axis, float); axis = axis / np.linalg.norm(axis)
    p0 = c - axis * ry; p1 = c + axis * ry
    A = lambda t: rx * np.ones_like(np.asarray(t)); B = lambda t: rz * np.ones_like(np.asarray(t))
    # sphere-like: center line + caps that take the whole length
    return Sweep(line_center(c, c), axis_frame(axis, e1), A, B, ex=const(ex), cap=(ry, ry), capfrac=(.5, .5),
                 nu=nu, nv=nv, **kw)


def arc(center, radius_x, radius_z, a0, a1, y=0., plane='xz', tilt=None):
    """Arc in the horizontal plane (angle measured from +z toward +x)."""
    center = np.asarray(center, float)
    def f(t):
        t = np.asarray(t, float); a = a0 + (a1 - a0) * t
        yy = y(t) if callable(y) else np.full_like(t, y)
        p = np.stack([radius_x * np.sin(a), yy, radius_z * np.cos(a)], -1)
        return center + p
    return f


def polyline(points, smooth_iter=2):
    pts = np.asarray(points, float)
    for _ in range(smooth_iter):  # Chaikin
        q = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]): q += [.75 * a + .25 * b, .25 * a + .75 * b]
        q.append(pts[-1]); pts = np.asarray(q)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)]); s /= s[-1]
    def f(t):
        t = np.asarray(t, float)
        return np.stack([np.interp(t, s, pts[:, k]) for k in range(3)], -1)
    return f


# ------------------------------------------------------------------ parts / spaces
def to_local(part, P):
    P = np.asarray(P, float).copy()
    if part == 'Jacket': P[..., 1] = (P[..., 1] - 1.20) / .55
    elif part == 'ChestPlate': P[..., 1] -= 1.24; P[..., 2] -= .17
    elif part == 'Belt': P[..., 1] -= .91
    elif part in ('LBoot', 'RBoot'):
        s = -1 if part[0] == 'L' else 1; P[..., 0] -= s * .13; P[..., 1] -= .08; P[..., 2] -= .03
    return P


def to_metric(part, P):
    """author coords -> metric coords used for painting/atlas density."""
    for k, (d, L) in LIMB_METRIC.items():
        if part.endswith(k):
            P = np.asarray(P, float).copy(); P[..., 0] *= d; P[..., 2] *= d; P[..., 1] *= L; return P
    return np.asarray(P, float)


# ------------------------------------------------------------------ mesh build
def grid(s, nu=None, nv=None):
    nu = nu or s.nu; nv = nv or s.nv
    U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1))
    return U, V, s(U, V)


def build_surface_mesh(s):
    U, V, P = grid(s)
    nv1, nu1 = U.shape
    L = to_local(s.part, P).reshape(-1, 3)
    idx = np.arange(nv1 * nu1).reshape(nv1, nu1)
    a = idx[:-1, :-1].ravel(); b = idx[1:, :-1].ravel(); c = idx[:-1, 1:].ravel(); d = idx[1:, 1:].ravel()
    tris = np.concatenate([np.stack([a, b, c], 1), np.stack([c, b, d], 1)])
    vol = np.einsum('ij,ij->i', L[tris[:, 0]], np.cross(L[tris[:, 1]], L[tris[:, 2]])).sum()
    if vol < 0:
        tris = tris[:, [0, 2, 1]]; s.sign = -1
    else: s.sign = 1
    # drop fully degenerate triangles (collapsed pole rows)
    fn = np.cross(L[tris[:, 1]] - L[tris[:, 0]], L[tris[:, 2]] - L[tris[:, 0]])
    area = np.linalg.norm(fn, axis=1)
    keep = area > 1e-14; tris = tris[keep]; fn = fn[keep]
    # weld for smooth normals (seams/poles)
    key = np.round(L / 1e-5).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel()
    acc = np.zeros((inv.max() + 1, 3))
    for k in range(3): np.add.at(acc, inv[tris[:, k]], fn)
    N = acc[inv]; N /= np.maximum(1e-20, np.linalg.norm(N, axis=1, keepdims=True))
    bad = np.linalg.norm(N, axis=1) < .5
    if bad.any(): N[bad] = (0, 1, 0)
    return L, N, U.ravel(), V.ravel(), tris


# ------------------------------------------------------------------ atlas
def measure(s):
    U, V, P = grid(s, 24, 24)
    M = to_metric(s.part, P)
    du = np.linalg.norm(np.diff(M, axis=1), axis=-1).sum(1)  # per row perimeter
    dv = np.linalg.norm(np.diff(M, axis=0), axis=-1).sum(0)
    return max(1e-3, np.percentile(du, 75)), max(1e-3, dv.mean())


def pack(surfs, size=TEX):
    dims = [measure(s) for s in surfs]
    for s, d in zip(surfs, dims): s.metric_dims = d
    def attempt(rho):
        rects = []
        for s, (w, h) in zip(surfs, dims):
            ts = s.data.get('texscale', 1.)
            rw = int(min(size - 2, max(10, np.ceil(w * rho * ts) + 2 * PAD)))
            rh = int(min(size - 2, max(10, np.ceil(h * rho * ts) + 2 * PAD)))
            rects.append((rw, rh))
        # skyline bottom-left packing (image rows grow downward)
        sky = np.zeros(size, np.int64); pos = [None] * len(rects)
        order = sorted(range(len(rects)), key=lambda i: (-rects[i][1], -rects[i][0]))
        for i in order:
            w, h = rects[i]
            win = np.lib.stride_tricks.sliding_window_view(sky, w).max(1)
            x = int(np.argmin(win)); y = int(win[x])
            if y + h > size: return False, None, None
            sky[x:x + w] = y + h; pos[i] = (x, y)
        return True, pos, rects
    lo, hi = 50., 6000.
    best = None
    for _ in range(32):
        mid = (lo + hi) / 2; ok, pos, rects = attempt(mid)
        if ok: lo = mid; best = (pos, rects)
        else: hi = mid
    pos, rects = best
    for s, p, r in zip(surfs, pos, rects): s.rect = (p[0], p[1], r[0], r[1])
    return lo


# ------------------------------------------------------------------ painting
class Ctx:
    def __init__(self, s, U, V, P, M, N):
        self.s, self.u, self.v, self.P, self.M, self.N = s, U, V, P, M, N
        self.part, self.tag, self.side, self.data = s.part, s.tag, s.side, s.data
        sh = U.shape
        self.albedo = np.zeros(sh + (3,)); self.albedo[:] = .5
        self.metal = np.zeros(sh); self.smooth = np.full(sh, .3)
        self.emis = np.zeros(sh + (3,)); self.height = np.zeros(sh); self.ao = np.ones(sh)
        self.x, self.y, self.z = M[..., 0], M[..., 1], M[..., 2]
        w, h = s.metric_dims
        self.uu, self.vv = U * w, V * h

    def fill(self, col, metal=0., sm=.3):
        self.albedo[:] = col; self.metal[:] = metal; self.smooth[:] = sm

    def put(self, mask, col=None, metal=None, sm=None, emis=None, h=None, ao=None):
        m = np.clip(mask, 0, 1)
        if col is not None:
            col = np.asarray(col, float)
            self.albedo = self.albedo * (1 - m[..., None]) + col * m[..., None]
        if metal is not None: self.metal = self.metal * (1 - m) + metal * m
        if sm is not None: self.smooth = self.smooth * (1 - m) + sm * m
        if emis is not None:
            emis = np.asarray(emis, float); self.emis = self.emis * (1 - m[..., None]) + emis * m[..., None]
        if h is not None: self.height = self.height + h * m
        if ao is not None: self.ao = self.ao * (1 - m) + ao * m

    def tint(self, factor):
        self.albedo = np.clip(self.albedo * np.asarray(factor)[..., None] if np.ndim(factor) else self.albedo * factor, 0, 1)

    def noise(self, freq, seed=0, octaves=3):
        return fbm(self.M * freq, octaves, seed)


def _blur(a, r):
    if r < 1: return a
    k = 2 * r + 1
    p = np.pad(a, r, mode='edge')
    c = np.cumsum(np.cumsum(p, 0), 1)
    c = np.pad(c, ((1, 0), (1, 0)))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def bake(surfs, paint, normal_gain=2.0):
    base = np.zeros((TEX, TEX, 3)); base[:] = .25
    nrm = np.zeros((TEX, TEX, 3)); nrm[:] = (.5, .5, 1.)
    met = np.zeros((TEX, TEX, 4)); occ = np.ones((TEX, TEX)); emi = np.zeros((TEX, TEX, 3))
    for s in surfs:
        x0, y0, w, h = s.rect
        cols = np.arange(w) + .5 - PAD; rows = np.arange(h) + .5 - PAD
        U, V = np.meshgrid(np.clip(cols / (w - 2 * PAD), 0, 1), np.clip(rows / (h - 2 * PAD), 0, 1))
        P = s(U, V); M = to_metric(s.part, P)
        dMu = np.gradient(M, axis=1); dMv = np.gradient(M, axis=0)
        N = s.sign * np.cross(dMv, dMu)
        nl = np.linalg.norm(N, axis=-1, keepdims=True)
        N = np.where(nl > 1e-12, N / np.maximum(nl, 1e-12), np.array([0, 1., 0]))
        ctx = Ctx(s, U, V, P, M, N)
        paint(ctx)
        H = ctx.height
        su = np.maximum(np.linalg.norm(dMu, axis=-1), 2e-5); sv = np.maximum(np.linalg.norm(dMv, axis=-1), 2e-5)
        gx = np.gradient(H, axis=1) / su; gy = np.gradient(H, axis=0) / sv
        n = np.stack([-gx * normal_gain, gy * normal_gain, np.ones_like(H)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        cav = _blur(H, 3) - H
        ao = np.clip(1 - np.maximum(cav, 0) * 260, .45, 1) * ctx.ao
        sl = (slice(y0, y0 + h), slice(x0, x0 + w))
        base[sl] = np.clip(ctx.albedo, 0, 1); nrm[sl] = n * .5 + .5
        met[sl][..., 0] = np.clip(ctx.metal, 0, 1); met[sl][..., 3] = np.clip(ctx.smooth, 0, 1)
        occ[sl] = ao; emi[sl] = np.clip(ctx.emis, 0, 1)
    return base, nrm, met, occ, emi


def save_png(arr, path, mode='RGB'):
    a = (np.clip(arr, 0, 1) * 255 + .5).astype(np.uint8)
    if a.ndim == 2: a = np.stack([a] * 3, -1)
    if a.shape[-1] == 3: a = np.concatenate([a, np.full(a.shape[:2] + (1,), 255, np.uint8)], -1)
    Image.fromarray(a, 'RGBA').save(path, optimize=True)


def write_maps(outdir, kit, base, nrm, met, occ, emi):
    save_png(base, os.path.join(outdir, f'{kit}-body-baseColor.png'))
    save_png(nrm, os.path.join(outdir, f'{kit}-body-normal.png'))
    m = np.zeros((TEX, TEX, 4)); m[..., 0] = met[..., 0]; m[..., 3] = met[..., 3]
    a = (np.clip(m, 0, 1) * 255 + .5).astype(np.uint8)
    Image.fromarray(a, 'RGBA').save(os.path.join(outdir, f'{kit}-body-metallic.png'), optimize=True)
    o = np.zeros((TEX, TEX, 3)); o[..., 1] = occ
    save_png(o, os.path.join(outdir, f'{kit}-body-occlusion.png'))
    save_png(emi, os.path.join(outdir, f'{kit}-body-emission.png'))


def write_meshbin(path, parts):
    """parts: list of (label, positions(n,3), normals(n,3), uv(n,2), indices(m,), material)."""
    out = bytearray(struct.pack('<ii', 0x52323341, len(parts)))
    for label, P, N, UV, I, mi in parts:
        name = label.encode('utf-8')
        assert 3 <= len(P) <= 100000 and len(I) % 3 == 0 and 3 <= len(I) <= 300000, (label, len(P), len(I))
        out += struct.pack('<i', len(name)) + name + struct.pack('<iii', len(P), len(I), mi)
        v = np.concatenate([P, N, UV], 1).astype('<f4'); out += v.tobytes()
        out += np.asarray(I, '<i4').tobytes()
    open(path, 'wb').write(bytes(out))


def assemble(surfs):
    """Group surfaces into PART_ORDER meshes with atlas uvs."""
    meshes = {}
    for s in surfs:
        L, N, U, V, tris = build_surface_mesh(s)
        x0, y0, w, h = s.rect
        uv = np.stack([(x0 + PAD + U * (w - 2 * PAD)) / TEX, 1 - (y0 + PAD + V * (h - 2 * PAD)) / TEX], 1)
        meshes.setdefault(s.part, []).append((L, N, uv, tris))
    out = []
    for label in PART_ORDER:
        if label not in meshes: raise RuntimeError('missing part ' + label)
        Ps, Ns, UVs, Is = [], [], [], []; base = 0
        for L, N, uv, tris in meshes[label]:
            Ps.append(L); Ns.append(N); UVs.append(uv); Is.append(tris.ravel() + base); base += len(L)
        out.append((label, np.concatenate(Ps), np.concatenate(Ns), np.concatenate(UVs), np.concatenate(Is), 0))
    return out
