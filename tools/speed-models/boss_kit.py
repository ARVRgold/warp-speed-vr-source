"""Warp Speed 0.3.0 boss kits: sculpt + bake library on top of punk_kitlib.

What it adds to the punk kits' pipeline (same 14 rigid parts, same .meshbin):
  Sheet         closed thin shell on any (s, t) -> point map: coat tails, capes, straps, armour plates, collars
  mirrored()    left/right copies that share atlas space (more texels per metre)
  crease-aware vertex normals, so plates stay crisp and cloth stays soft
  residual relief: folds too fine for the mesh go into the normal map (displacement minus what the mesh already has)
  whole-figure ambient shadow + soft top light, traced with depth maps and painted into the base colour
  curvature (edge) and cavity masks that drive paint chips, scuffs and dirt

Author space is metres everywhere: preview-podium world for Jacket/ChestPlate/Belt/Boots/AvatarHead, and metres about
the limb centre for limbs (y runs shoulder->elbow, elbow->wrist, hip->knee, knee->ankle; legs' front is -z).
"""
import os, sys, struct, json, hashlib
import numpy as np
from numba import njit, prange
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import punk_kitlib as K
import avatar_render as AR
from punk_kitlib import Sweep, interp, const, superellipse, loft_y, tube, cone, ellipsoid, arc, polyline, smooth, band, hexrgb

PI = np.pi
TEX = 2048
PAD = 6
LIMB = {'UpperArm': (.105, .23), 'Forearm': (.085, .21), 'Thigh': (.14, .40), 'Shin': (.115, .39)}
PART_ORDER = K.PART_ORDER


# ------------------------------------------------------------------ noise (numba)
@njit(cache=True, inline='always')
def _h(ix, iy, iz, seed):
    h = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791) ^ (seed * 97531 + 12345)
    h = (h ^ (h >> 13)) * 1274126177
    h = h ^ (h >> 16)
    return (h & 0xFFFFFF) / 16777215.0


@njit(cache=True, fastmath=True)
def _fbm(p, octaves, seed, out):
    for n in range(p.shape[0]):
        amp = 1.0; norm = 0.0; tot = 0.0; f = 1.0
        for k in range(octaves):
            x = p[n, 0] * f; y = p[n, 1] * f; z = p[n, 2] * f
            ix = int(np.floor(x)); iy = int(np.floor(y)); iz = int(np.floor(z))
            fx = x - ix; fy = y - iy; fz = z - iz
            fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); fz = fz * fz * (3 - 2 * fz)
            s = seed + k * 17; v = 0.0
            for dx in range(2):
                wx = fx if dx else 1 - fx
                for dy in range(2):
                    wy = fy if dy else 1 - fy
                    for dz in range(2):
                        v += wx * wy * (fz if dz else 1 - fz) * _h(ix + dx, iy + dy, iz + dz, s)
            tot += amp * v; norm += amp; amp *= .5; f *= 2.0
        out[n] = tot / norm


@njit(cache=True, fastmath=True)
def _cell(p, seed, d1, d2, ident):
    for n in range(p.shape[0]):
        x, y, z = p[n, 0], p[n, 1], p[n, 2]
        ix = int(np.floor(x)); iy = int(np.floor(y)); iz = int(np.floor(z))
        a = 9.0; b = 9.0; c = 0.0
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                for dz in range(-1, 2):
                    cx = ix + dx; cy = iy + dy; cz = iz + dz
                    fx = cx + _h(cx, cy, cz, seed); fy = cy + _h(cx, cy, cz, seed + 1); fz = cz + _h(cx, cy, cz, seed + 2)
                    d = np.sqrt((x - fx) ** 2 + (y - fy) ** 2 + (z - fz) ** 2)
                    if d < a: b = a; a = d; c = _h(cx, cy, cz, seed + 7)
                    elif d < b: b = d
        d1[n] = a; d2[n] = b; ident[n] = c


def fbm(p, octaves=4, seed=0):
    p = np.asarray(p, float); q = np.ascontiguousarray(p.reshape(-1, 3)); o = np.empty(len(q))
    _fbm(q, octaves, seed, o); return o.reshape(p.shape[:-1])


def cellular(p, seed=0):
    p = np.asarray(p, float); q = np.ascontiguousarray(p.reshape(-1, 3))
    a = np.empty(len(q)); b = np.empty(len(q)); c = np.empty(len(q)); _cell(q, seed, a, b, c)
    s = p.shape[:-1]; return a.reshape(s), b.reshape(s), c.reshape(s)


def ridge(x):
    """0..1 periodic ridge (period 1) with rounded crests and pinched valleys."""
    return np.abs(np.cos(PI * x)) ** .7


# ------------------------------------------------------------------ surfaces
def nrm3(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def _edge(x, p):
    return np.maximum(0, 1 - np.abs(2 * np.clip(x, 0, 1) - 1) ** p) ** (1. / p)


class Sheet:
    """Closed thin shell. mid(s, t) -> points for s, t in [0, 1]; u runs over the front face (s 0->1) and back over
    the rear face. s0/s1(v) taper the sides, t0/t1(s) cut the ends (jagged hems). relief(s, t) is a displacement along
    the normal shared by both faces (folds); dome(s, v) bulges only the front face (padding, plate crowns)."""

    def __init__(self, mid, h=.003, part='', tag='', s0=0., s1=1., t0=0., t1=1., relief=None, dome=None, nu=24, nv=16,
                 pu=10., pv=14., side=0, flip=1, data=None, cluster=.5):
        f = lambda c: c if callable(c) else const(c)
        self.mid, self.h, self.part, self.tag = mid, f(h), part, tag
        self.s0, self.s1, self.t0, self.t1 = f(s0), f(s1), f(t0), f(t1)
        self.relief, self.dome = relief, dome
        self.nu, self.nv, self.pu, self.pv, self.side, self.flip = nu, nv, pu, pv, side, flip
        self.data = data or {}; self.sign = 1; self.cl = cluster
        self.fold = not self.data.get('two')     # the hidden rear face reuses the front face's texels
        self.flip = 1
        if part and self.data.get('outward', True):       # front face = the side turned away from the body or limb axis
            U, V = np.meshgrid(np.linspace(.06, .44, 9), np.linspace(.08, .92, 9)); a = self(U, V); self.flip = -1; b = self(U, V)
            c = np.array([.13 * (-1 if part[0] == 'L' else 1), 0, .03]) if part.endswith('Boot') else np.zeros(3)
            r = (a + b) / 2 - c
            if part == 'AvatarHead': r[..., 1] -= 1.66
            else: r[..., 1] = 0
            self.flip = 1 if ((a - b) * r).sum() >= 0 else -1
        else: self.flip = flip

    def st(self, U, V):
        U = np.asarray(U, float); V = np.asarray(V, float)
        front = U <= .5
        s = np.where(front, 2 * U, 2 - 2 * U)
        sc = s - self.cl * np.sin(2 * PI * s) / (2 * PI)
        vc = V - self.cl * np.sin(2 * PI * V) / (2 * PI)
        S = self.s0(vc) + (self.s1(vc) - self.s0(vc)) * sc
        T = self.t0(sc) + (self.t1(sc) - self.t0(sc)) * vc
        return front, sc, vc, S, T

    def disp(self, U, V):
        front, sc, vc, S, T = self.st(U, V)
        d = np.zeros_like(S)
        if self.relief is not None: d = d + self.relief(S, T) * np.where(front, 1, -1)
        if self.dome is not None: d = d + np.where(front, self.dome(sc, vc), 0) * _edge(sc, self.pu) * _edge(vc, self.pv)
        return d

    def __call__(self, U, V):
        front, sc, vc, S, T = self.st(U, V)
        P = self.mid(S, T); e = 2e-3
        lo, hi = (lambda q: np.maximum(q - e, 0)), (lambda q: np.maximum(q + e, 0))
        a = self.mid(hi(S), T) - self.mid(lo(S), T); b = self.mid(S, hi(T)) - self.mid(S, lo(T))
        N = nrm3(np.cross(a, b)) * self.flip
        face = np.where(front, 1., -1.)
        th = self.h(vc) * _edge(sc, self.pu) * _edge(vc, self.pv)
        off = face * th
        if self.relief is not None: off = off + self.relief(S, T)
        if self.dome is not None: off = off + np.where(front, self.dome(sc, vc), 0) * _edge(sc, self.pu) * _edge(vc, self.pv)
        return P + N * off[..., None]


def sweep_disp(s, U, V):
    if s.mod is None: return np.zeros(np.shape(U))
    c0, c1 = s.capfrac; V = np.asarray(V, float)
    t = np.clip((V - c0) / max(1e-9, 1 - c0 - c1), 0, 1); sc = np.ones_like(V)
    if c0 > 0: sc = np.where(V < c0, np.sin(np.clip(V / c0, 0, 1) * PI / 2), sc)
    if c1 > 0: sc = np.where(V > 1 - c1, np.sin(np.clip((1 - V) / c1, 0, 1) * PI / 2), sc)
    return s.mod(s.theta0 + 2 * PI * np.asarray(U, float), t) * sc


def disp(s, U, V):
    return s.disp(U, V) if hasattr(s, 'disp') else sweep_disp(s, U, V)


class Mirrored:
    """x -> -x copy of a surface that samples the same atlas rectangle."""

    def __init__(self, src, part):
        self.src, self.part, self.tag, self.data = src, part, src.tag, src.data
        self.nu, self.nv, self.side, self.sign = src.nu, src.nv, -src.side, 1

    def __call__(self, U, V):
        P = np.array(self.src(U, V)); P[..., 0] *= -1; return P

    def disp(self, U, V): return disp(self.src, U, V)


def swap_part(p):
    if p[0] == 'R' and p[1].isupper(): return 'L' + p[1:]
    if p[0] == 'L' and p[1].isupper(): return 'R' + p[1:]
    return p


def mirrored(S):
    """S authored on the right (+x); returns S plus left copies sharing its texels."""
    return list(S) + [Mirrored(s, swap_part(s.part)) for s in S]


# ------------------------------------------------------------------ spaces and pose
def to_local(part, P):
    P = np.asarray(P, float)
    k = part[1:]
    if k in LIMB:
        d, L = LIMB[k]; return P / np.array([d, L, d])
    return K.to_local(part, P)


def poses(local_pts, arms='hang'):
    """part -> (at, R, scale), the podium transforms of avatar_render.pose_kit for in-memory parts."""
    I = np.eye(3)
    xf = {'Jacket': (np.array([0, 1.20, 0]), I, np.array([1, .55, 1])), 'ChestPlate': (np.array([0, 1.24, .17]), I, np.ones(3)),
          'Belt': (np.array([0, .91, 0]), I, np.ones(3)), 'AvatarHead': (np.array([0, 0, -.025]), I, np.ones(3))}
    game = arms == 'game'       # R23PlayerAppearance.Present for a remote player standing at 1.68 m: longer chest, lower hip
    if game:
        z = -.06; xf['Jacket'] = (np.array([0, 1.1616, z]), I, np.array([1, .6768, 1])); xf['ChestPlate'] = (np.array([0, .8232 + .6768 * (.5 + .04 / .55), z + .17]), I, np.array([1, .6768 / .55, 1]))
        xf['Belt'] = (np.array([0, .8232, z]), I, np.ones(3)); xf['AvatarHead'] = (np.array([0, 0, -.095]), I, np.ones(3))
    for side, pre in ((-1, 'L'), (1, 'R')):
        for lab, a, b, d in ((('Thigh', (side * .105, .823, -.06), (side * .11, .447, .04), .14), ('Shin', (side * .11, .447, .04), (side * .115, .07, -.10), .115)) if game else
                             (('Thigh', (side * .105, .91, 0), (side * .12, .51, .02), .14), ('Shin', (side * .12, .51, .02), (side * .13, .12, -.015), .115))):
            a = np.array(a); b = np.array(b); along = (b - a) / np.linalg.norm(b - a)
            across = np.array([1., 0, 0]) - along * along[0]; across /= np.linalg.norm(across)
            xf[pre + lab] = ((a + b) / 2, AR.look_rotation(np.cross(across, along), along), np.array([d, np.linalg.norm(b - a), d]))
        xf[pre + 'Boot'] = (np.array([side * .115, .07, -.055]) if game else np.array([side * .13, .08, .03]), I, np.ones(3))
        sh = np.array([side * .205, 1.47, 0.]); el, wr = arms[side] if isinstance(arms, dict) else {
            'hang': (np.array([side * .25, 1.17, -.03]), np.array([side * .27, .93, .07])),
            'spread': (np.array([side * .40, 1.26, 0.]), np.array([side * .56, 1.06, .06])),
            'aim': (np.array([side * .33, 1.22, .02]), np.array([side * .13, 1.33, .24])),
            'game': (np.array([side * .32, 1.27, .0]), np.array([side * .10, 1.33, .20])),
            'hips': (np.array([side * .40, 1.24, -.05]), np.array([side * .29, 1.02, .05])),
        }[arms]
        for lab, a, b, d in (('UpperArm', sh, el, .105), ('Forearm', el, wr, .085)):
            lf, lt = AR.span(local_pts[pre + lab]); xf[pre + lab] = AR.fit_segment(lf, lt, a, b, d)
    return xf


def apply_xf(xf, L):
    at, R, s = xf
    return (np.asarray(L) * s) @ R.T + at


# ------------------------------------------------------------------ mesh
def grid(s, nu=None, nv=None):
    U, V = np.meshgrid(np.linspace(0, 1, (nu or s.nu) + 1), np.linspace(0, 1, (nv or s.nv) + 1)); return U, V, s(U, V)


@njit(cache=True)
def _corner_normals(tri_w, start, faces, fl, fm, cosc, out):
    for t in range(tri_w.shape[0]):
        for k in range(3):
            w = tri_w[t, k]; x = 0.; y = 0.; z = 0.
            for j in range(start[w], start[w + 1]):
                f = faces[j]
                if fm[t, 0] * fm[f, 0] + fm[t, 1] * fm[f, 1] + fm[t, 2] * fm[f, 2] >= cosc:
                    x += fl[f, 0]; y += fl[f, 1]; z += fl[f, 2]
            n = np.sqrt(x * x + y * y + z * z)
            if n < 1e-20: x, y, z = fl[t, 0], fl[t, 1], fl[t, 2]; n = max(1e-20, np.sqrt(x * x + y * y + z * z))
            out[t, k, 0] = x / n; out[t, k, 1] = y / n; out[t, k, 2] = z / n


EXACT_LATHE = False   # mesh turned parts on their profile points only
LOD = .84          # mesh rows and columns against the authored counts


def v_lines(o, nv):
    """rows for a coarse sweep: one exactly where each end cap meets the body, so short tubes and boxes keep their full section."""
    v = np.linspace(0, 1, nv + 1); cf = getattr(o, 'capfrac', (0, 0)); cuts = [c for c, on in ((cf[0], cf[0] > 0), (1 - cf[1], cf[1] > 0)) if on]
    if not cuts: return v
    keep = [x for x in v if x in (0., 1.) or (nv > 2 and all(abs(x - c) > .55 / nv for c in cuts))]; return np.unique(np.r_[keep, cuts])


def surface_mesh(s):
    """local positions, normals, (u, v), triangles with crease-split normals; sets s.sign."""
    f = s.data.get('lod', LOD); q = lambda n: n if n < 11 else max(10, int(round(n * f)))
    pt = getattr(getattr(s, 'src', s), 'prof_t', None)
    if EXACT_LATHE and pt is not None: U, V = np.meshgrid(np.linspace(0, 1, s.nu + 1), np.unique(np.concatenate([np.linspace(a, b, 1 + max(1, int((b - a) * 7))) for a, b in zip(pt[:-1], pt[1:]) if b > a]))); P = s(U, V)
    elif EXACT_LATHE: o = getattr(s, 'src', s); U, V = np.meshgrid(getattr(o, 'u_lines', np.linspace(0, 1, s.nu + 1)), v_lines(o, s.nv)); P = s(U, V)
    else: U, V, P = grid(s, q(s.nu), s.nv if pt is not None else q(s.nv))
    nv1, nu1 = U.shape
    M = P.reshape(-1, 3); L = to_local(s.part, P).reshape(-1, 3)
    idx = np.arange(nv1 * nu1).reshape(nv1, nu1)
    a = idx[:-1, :-1].ravel(); b = idx[1:, :-1].ravel(); c = idx[:-1, 1:].ravel(); d = idx[1:, 1:].ravel()
    T = np.concatenate([np.stack([a, b, c], 1), np.stack([c, b, d], 1)])
    C = M.mean(0)
    vol = np.einsum('ij,ij->i', M[T[:, 0]] - C, np.cross(M[T[:, 1]] - C, M[T[:, 2]] - C)).sum()
    s.sign = 1 if vol >= 0 else -1
    if s.sign < 0: T = T[:, [0, 2, 1]]
    fm = np.cross(M[T[:, 1]] - M[T[:, 0]], M[T[:, 2]] - M[T[:, 0]]); ar = np.linalg.norm(fm, axis=1)
    keep = ar > 1e-10; T, fm, ar = T[keep], fm[keep], ar[keep]
    fl = np.cross(L[T[:, 1]] - L[T[:, 0]], L[T[:, 2]] - L[T[:, 0]])
    _, inv = np.unique(np.round(M / 2e-5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel()
    W = inv[T]; order = np.argsort(W.ravel(), kind='stable'); start = np.searchsorted(W.ravel()[order], np.arange(inv.max() + 2))
    out = np.empty((len(T), 3, 3))
    _corner_normals(W.astype(np.int64), start.astype(np.int64), (order // 3).astype(np.int64), fl, fm / ar[:, None],
                    np.cos(np.radians(s.data.get('crease', 48.))), out)
    q = np.concatenate([T.reshape(-1, 1).astype(np.int64), np.round(out.reshape(-1, 3) * 200).astype(np.int64)], 1)
    _, first, iv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    src = T.ravel()[first]
    return L[src], out.reshape(-1, 3)[first], U.ravel()[src], V.ravel()[src], iv.ravel().reshape(-1, 3)


def pack(surfs, size=TEX):
    uniq = [s for s in surfs if not isinstance(s, Mirrored)]
    dims = []
    for s in uniq:
        _, _, P = grid(s, 32, 32)
        du = np.linalg.norm(np.diff(P, axis=1), axis=-1).sum(1); dv = np.linalg.norm(np.diff(P, axis=0), axis=-1).sum(0)
        if getattr(s, 'fold', False): du = du / 2
        s.metric_dims = (max(2e-3, np.percentile(du, 80)), max(2e-3, np.percentile(dv, 60))); dims.append(s.metric_dims)

    def attempt(rho):
        rects = [(int(min(size - 2, max(16, w * rho * s.data.get('ts', 1.) + 2 * PAD))),
                  int(min(size - 2, max(16, h * rho * s.data.get('ts', 1.) + 2 * PAD)))) for s, (w, h) in zip(uniq, dims)]
        if sum(a * b for a, b in rects) > size * size: return None
        sky = np.zeros(size, np.int64); pos = [None] * len(rects)
        for i in sorted(range(len(rects)), key=lambda i: (-rects[i][1], -rects[i][0])):
            w, h = rects[i]; win = np.lib.stride_tricks.sliding_window_view(sky, w).max(1)
            x = int(np.argmin(win)); y = int(win[x])
            if y + h > size: return None
            sky[x:x + w] = y + h; pos[i] = (x, y)
        return pos, rects
    lo, hi, best = 60., 6000., None
    for _ in range(22):
        mid = (lo + hi) / 2; r = attempt(mid)
        if r: lo, best = mid, r
        else: hi = mid
    for s, p, r in zip(uniq, *best): s.rect = (*p, *r)
    for s in surfs:
        if isinstance(s, Mirrored): s.rect = s.src.rect; s.metric_dims = s.src.metric_dims
    return lo


def seen_triangles(P, T, dirs, res=1100):
    """triangles of one rigid part that some outside direction can see (occluded only by the same part, so any pose is safe)."""
    import moderngl
    c = moderngl.create_standalone_context(backend='egl'); ctr = (P.min(0) + P.max(0)) / 2; rad = np.linalg.norm(P - ctr, axis=1).max() * 1.01
    prog = c.program(vertex_shader='#version 330\nin vec3 p; uniform mat4 m; void main(){gl_Position=m*vec4(p,1);}',
                     fragment_shader='#version 330\nout int o; void main(){o=gl_PrimitiveID+1;}')
    vao = c.vertex_array(prog, [(c.buffer(P.astype('f4').tobytes()), '3f', 'p')], c.buffer(T.astype('i4').tobytes()))
    tex = c.texture((res, res), 1, dtype='i4'); fbo = c.framebuffer([tex], c.depth_renderbuffer((res, res))); fbo.use(); c.enable(moderngl.DEPTH_TEST); hit = np.zeros(len(T) + 1)
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]) / 2; full = np.maximum(0, fn @ np.asarray(dirs).T).sum(1) * (res / 2 / rad) ** 2
    for d in dirs:
        x = nrm3(np.cross([0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0], d)); y = np.cross(d, x); M = np.eye(4); A = np.stack([x, y, -d]) / rad; M[:3, :3] = A; M[:3, 3] = -A @ ctr
        fbo.clear(); prog['m'].write(M.T.astype('f4').tobytes()); vao.render(); hit += np.bincount(np.frombuffer(tex.read(), 'i4'), minlength=len(hit))
    c.release(); return (hit[1:] > .03 * full) & (hit[1:] > 0)


def cull(surfs):
    """drop triangles that no view of their own part can reach; one ring of neighbours is kept as a margin."""
    n0 = n1 = 0; dirs = fib(72)
    for part in PART_ORDER:
        ss = [s for s in surfs if s.part == part and not (isinstance(s, Mirrored) and s.part[0] == 'L' and s.part != 'Jacket' and s.part not in ('Belt', 'ChestPlate', 'AvatarHead'))]
        if not ss: continue
        k = part[1:]; sc = np.array([LIMB[k][0], LIMB[k][1], LIMB[k][0]]) if k in LIMB else np.array([1, .6, 1]) if part == 'Jacket' else np.ones(3)
        M = [s.cache for s in ss]; off = np.cumsum([0] + [len(m[0]) for m in M]); P = np.concatenate([m[0] for m in M]) * sc; T = np.concatenate([m[4] + o for m, o in zip(M, off)])
        vis = seen_triangles(P, T, dirs); _, w = np.unique(np.round(P / 3e-5).astype(np.int64), axis=0, return_inverse=True); w = w.ravel()
        vis = np.isin(w[T], np.unique(w[T[vis]])).all(1); a = 0
        for s, m in zip(ss, M):
            kp = vis[a:a + len(m[4])]; a += len(m[4]); s.keep = kp; n0 += len(kp); n1 += kp.sum()
    for s in surfs:
        if isinstance(s, Mirrored) and not hasattr(s, 'keep'): s.keep = s.src.keep
    print(f'  culled {n0 - n1} hidden triangles'); return surfs


def assemble(surfs, culling=True):
    acc = {}
    for s in surfs: s.cache = surface_mesh(s)
    if culling: cull(surfs)
    for s in surfs:
        L, N, U, V, T = s.cache; x0, y0, w, h = s.rect
        if culling:
            T = T[s.keep]; used = np.zeros(len(L), bool); used[T.ravel()] = True; T = (np.cumsum(used) - 1)[T]; L, N, U, V = L[used], N[used], U[used], V[used]
            if not len(T): s.mesh = (L, T); continue
        if getattr(getattr(s, 'src', s), 'fold', False): U = 2 * np.minimum(U, 1 - U)
        uv = np.stack([(x0 + PAD + U * (w - 2 * PAD)) / TEX, 1 - (y0 + PAD + V * (h - 2 * PAD)) / TEX], 1)
        s.mesh = (L, T); acc.setdefault(s.part, []).append((L, N, uv, T))
    out = []
    for lab in PART_ORDER:
        P, N, Q, I, base = [], [], [], [], 0
        for L, n, uv, T in acc[lab]: P.append(L); N.append(n); Q.append(uv); I.append(T.ravel() + base); base += len(L)
        out.append((lab, *map(np.concatenate, (P, N, Q, I)), 0))
    return out


# ------------------------------------------------------------------ whole-figure light
def fib(n):
    i = np.arange(n) + .5; y = 1 - 2 * i / n; r = np.sqrt(1 - y * y); a = PI * (1 + 5 ** .5) * i
    return np.stack([r * np.cos(a), y, r * np.sin(a)], 1)


def depth_maps(P, T, dirs, res=1024):
    import moderngl
    c = moderngl.create_standalone_context(backend='egl')
    prog = c.program(vertex_shader='#version 330\nin vec3 p; uniform mat4 m; void main(){gl_Position=m*vec4(p,1);}',
                     fragment_shader='#version 330\nvoid main(){}')
    vao = c.vertex_array(prog, [(c.buffer(P.astype('f4').tobytes()), '3f', 'p')], c.buffer(T.astype('i4').tobytes()))
    dep = c.depth_texture((res, res)); fbo = c.framebuffer([], dep); fbo.use(); c.enable(moderngl.DEPTH_TEST)
    ctr = (P.min(0) + P.max(0)) / 2; rad = np.linalg.norm(P - ctr, axis=1).max() * 1.02
    maps = np.empty((len(dirs), res, res), 'f4'); mats = np.empty((len(dirs), 3, 4))
    for i, d in enumerate(dirs):
        x = nrm3(np.cross([0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0], d)); y = np.cross(d, x)
        A = np.stack([x, y, -d]) / rad; M = np.eye(4); M[:3, :3] = A; M[:3, 3] = -A @ ctr   # z grows away from the light
        fbo.clear(depth=1.); prog['m'].write(M.T.astype('f4').tobytes()); vao.render()
        maps[i] = np.frombuffer(dep.read(), 'f4').reshape(res, res); mats[i] = M[:3]
    c.release(); return maps, mats, rad


@njit(cache=True, parallel=True, fastmath=True)
def _gather(P, N, maps, mats, dirs, w, bias, out):
    res = maps.shape[1]
    for n in prange(P.shape[0]):
        a = 0.; an = 0.; k = 0.; kn = 0.
        for i in range(dirs.shape[0]):
            nl = N[n, 0] * dirs[i, 0] + N[n, 1] * dirs[i, 1] + N[n, 2] * dirs[i, 2]
            if nl > 0:
                an += nl
                x = P[n, 0] + N[n, 0] * .004; y = P[n, 1] + N[n, 1] * .004; z = P[n, 2] + N[n, 2] * .004; m = mats[i]
                px = int((m[0, 0] * x + m[0, 1] * y + m[0, 2] * z + m[0, 3] + 1) * .5 * res)
                py = int((m[1, 0] * x + m[1, 1] * y + m[1, 2] * z + m[1, 3] + 1) * .5 * res)
                q = (m[2, 0] * x + m[2, 1] * y + m[2, 2] * z + m[2, 3] + 1) * .5
                if px < 0 or py < 0 or px >= res or py >= res or q <= maps[i, py, px] + bias:
                    a += nl; k += nl * w[i]
        out[n, 0] = a / max(an, 1e-6); out[n, 1] = k


# ------------------------------------------------------------------ paint context
class Ctx:
    def __init__(self, s, U, V, P, N, W, NW, ao, key, D, edge):
        self.s, self.u, self.v, self.P, self.N, self.W, self.NW = s, U, V, P, N, W, NW
        self.occ, self.key, self.D, self.edge = ao, key, D, edge
        self.part, self.tag, self.side, self.data = s.part, s.tag, s.side, s.data
        self.x, self.y, self.z = P[..., 0], P[..., 1], P[..., 2]; sh = U.shape
        self.albedo = np.full(sh + (3,), .5); self.metal = np.zeros(sh); self.smooth = np.full(sh, .3)
        self.emis = np.zeros(sh + (3,)); self.height = np.zeros(sh)
        self.uu, self.vv = U * s.metric_dims[0] * (2 if getattr(s, 'fold', False) else 1), V * s.metric_dims[1]
        if isinstance(s, Sheet):
            self.front, self.s01, self.v01, self.S, self.T = s.st(U, V)
        self.ones = np.ones(sh)

    def put(self, m, col=None, metal=None, sm=None, emis=None, h=None):
        m = np.clip(m, 0, 1).astype(float)
        if col is not None: self.albedo += (np.asarray(col, float) - self.albedo) * m[..., None]
        if metal is not None: self.metal += (metal - self.metal) * m
        if sm is not None: self.smooth += (sm - self.smooth) * m
        if emis is not None: self.emis += (np.asarray(emis, float) - self.emis) * m[..., None]
        if h is not None: self.height = self.height + h * m
        return m

    def n(self, f, octaves=3, seed=0, warp=0.):
        p = self.P * np.asarray(f, float) + seed * 3.17 + hash_tag(self.s)
        if warp: p = p + warp * (fbm(p * .7, 2, seed + 91) - .5)[..., None]
        return fbm(p, octaves, seed)


def hash_tag(s):
    return (int(hashlib.md5((s.tag + str(s.data.get('k', 0))).encode()).hexdigest()[:4], 16) % 97) * 1.37


def blur(a, r):
    from scipy.ndimage import uniform_filter
    return uniform_filter(uniform_filter(a, 2 * r + 1, mode='nearest'), 2 * r + 1, mode='nearest')


def texel_grid(s):
    w, h = s.rect[2:]
    U, V = np.meshgrid(np.clip((np.arange(w) + .5 - PAD) / (w - 2 * PAD), 0, 1), np.clip((np.arange(h) + .5 - PAD) / (h - 2 * PAD), 0, 1))
    return (U * .5 if getattr(s, 'fold', False) else U), V


def bake_one(args):
    s, xf, paint, ao, key, light = args
    U, V = texel_grid(s); P = s(U, V); W = apply_xf(xf, to_local(s.part, P))
    Ui, Vi = np.meshgrid(np.arange(s.rect[2]) * 1., np.arange(s.rect[3]) * 1.)
    dU = np.gradient(W, axis=1); dV = np.gradient(W, axis=0)
    su = np.maximum(np.linalg.norm(dU, axis=-1), 2e-5); sv = np.maximum(np.linalg.norm(dV, axis=-1), 2e-5)
    N = nrm3(s.sign * np.cross(dV, dU))
    # convexity (1/radius) from the turning of the normal, smoothed over a few texels
    e = (np.einsum('...i,...i', np.gradient(N, axis=1), dU) / su ** 2 + np.einsum('...i,...i', np.gradient(N, axis=0), dV) / sv ** 2)
    e = blur(np.clip(e, -600, 600), 2)
    # relief the mesh cannot carry
    D = disp(s, U, V)
    if np.any(D):
        gu = np.linspace(0, 1, s.nu + 1); gv = np.linspace(0, 1, s.nv + 1); G = disp(s, *np.meshgrid(gu, gv))
        fu = U * s.nu; fv = V * s.nv; iu = np.minimum(fu.astype(int), s.nu - 1); iv = np.minimum(fv.astype(int), s.nv - 1); fu -= iu; fv -= iv
        R = D - ((G[iv, iu] * (1 - fu) + G[iv, iu + 1] * fu) * (1 - fv) + (G[iv + 1, iu] * (1 - fu) + G[iv + 1, iu + 1] * fu) * fv)
    else: R = D
    c = Ctx(s, U, V, P, nrm3(N), W, N, ao, key, D, e); paint(c)
    H = c.height + R; g = light.get('normal', 1.6)
    gx = np.gradient(H, axis=1) / su; gy = np.gradient(H, axis=0) / sv
    lim = np.maximum(1, np.hypot(gx, gy) * g / 1.6); gx = gx / lim * g; gy = gy / lim * g
    n = nrm3(np.stack([-gx, gy, np.ones_like(H)], -1))
    # painted light: broad form shadow, fold/cavity shading, crest highlights
    nd = nrm3(N - (gx * 1.)[..., None] * dU / su[..., None] - (gy * 1.)[..., None] * dV / sv[..., None])
    kd = np.array([.18, .80, .57]); up = np.clip(nd @ kd, -1, 1) - np.clip(N @ kd, -1, 1)
    T = D + c.height; cav = np.zeros_like(T)
    for r, q in ((2, 900), (7, 330), (22, 120)): cav += np.clip((T - blur(T, r)) * q, -.5, .5)
    k = light.get('k', .62); form = (.42 + .58 * smooth(.05, .95, ao)) * (.72 + .42 * key)
    sh = (1 - k + k * form * 1.12) * np.clip(1 + .55 * np.clip(cav, -.75, .5), .35, 1.3) * np.clip(1 + .75 * up, .45, 1.5)
    col = np.clip(c.albedo, 0, 1) * sh[..., None]
    gloss = c.smooth * (1 - .3 * c.metal); hl = np.clip(up, 0, 1) * gloss ** 2 * .22 + np.clip(cav, 0, .5) * gloss * .05
    col = col + (hl * (.4 + .6 * c.key))[..., None] * (c.albedo * .5 + .5) * light.get('hl', 1.)
    return (np.clip(col, 0, 1).astype('f4'), n.astype('f4'), np.stack([c.metal, getattr(c, 'neon', c.smooth)], -1).astype('f4'),
            np.clip(ao * (1 + np.clip(cav, -.5, 0)), 0, 1).astype('f4'), np.clip(c.emis, 0, 1).astype('f4'))


def figure_light(surfs, xf, ndir=80):
    """per unique surface: (ambient visibility, soft top/front key) at every texel."""
    Ps, Ts, b = [], [], 0
    for s in surfs:
        L, T = s.mesh; Ps.append(apply_xf(xf[s.part], L)); Ts.append(T + b); b += len(L)
    dirs = fib(ndir); w = np.maximum(0, dirs @ nrm3(np.array([0., .86, .5]))) ** 2
    maps, mats, rad = depth_maps(np.concatenate(Ps), np.concatenate(Ts), dirs)
    un = [s for s in surfs if not isinstance(s, Mirrored)]; out = []
    full = (np.maximum(0, dirs @ nrm3(np.array([0., .75, .66]))) * w).sum()
    for s in un:
        U, V = texel_grid(s); W = apply_xf(xf[s.part], to_local(s.part, s(U, V)))
        N = nrm3(s.sign * np.cross(np.gradient(W, axis=0), np.gradient(W, axis=1)))
        r = np.empty((U.size, 2)); _gather(W.reshape(-1, 3), N.reshape(-1, 3), maps, mats, dirs, w, .0025 / rad, r)
        r = r.reshape(U.shape + (2,)); out.append((blur(r[..., 0], 2), np.clip(blur(r[..., 1], 2) / full, 0, 1.2)))
    return un, out


def bake(surfs, paint, xf, light=None, workers=8):
    from multiprocessing import get_context
    un, lit = figure_light(surfs, xf); light = light or {}
    base = np.full((TEX, TEX, 3), .12, 'f4'); nrm = np.zeros((TEX, TEX, 3), 'f4'); nrm[..., 2] = 1
    mr = np.zeros((TEX, TEX, 2), 'f4'); occ = np.ones((TEX, TEX), 'f4'); emi = np.zeros((TEX, TEX, 3), 'f4')
    global _JOB
    _JOB = [(s, xf[s.part], paint, a, k, light) for s, (a, k) in zip(un, lit)]
    order = sorted(range(len(un)), key=lambda i: -un[i].rect[2] * un[i].rect[3])
    with get_context('fork').Pool(workers) as p:
        for i, r in p.imap_unordered(_run, order):
            x, y, w, h = un[i].rect; q = (slice(y, y + h), slice(x, x + w))
            base[q], nrm[q], mr[q], occ[q], emi[q] = r
    return base, nrm, mr, occ, emi


def _run(i): return i, bake_one(_JOB[i])


# ------------------------------------------------------------------ files
def half(a, f=2):
    a = a.reshape(a.shape[0] // f, f, a.shape[1] // f, f, -1).mean((1, 3)); return a


def png(a, path):
    a = np.clip(a, 0, 1)
    if a.shape[-1] == 3: a = np.concatenate([a, np.ones(a.shape[:2] + (1,), a.dtype)], -1)
    Image.fromarray((a * 255 + .5).astype(np.uint8), 'RGBA').save(path, optimize=False, compress_level=7)


def write_maps(out, kit, base, nrm, mr, occ, emi):
    p = lambda c: os.path.join(out, f'{kit}-body-{c}.png')
    png(base, p('baseColor')); png(nrm3(half(nrm)) * .5 + .5, p('normal'))
    m = half(mr); png(np.stack([m[..., 0], 0 * m[..., 0], 0 * m[..., 0], m[..., 1]], -1), p('metallic'))
    o = half(occ[..., None], 4); png(np.concatenate([0 * o, .35 + .65 * o, 0 * o], -1), p('occlusion')); png(half(emi), p('emission'))
