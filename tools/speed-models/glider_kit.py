"""Warp Speed 0.3.0 gliders: shared space, packing, painted bake and the .bytes writer (boss_kit surfaces).

Glider space is SpeedGliderVisuals': +Z nose, +Y up, +X right, origin at the hang point, metres. Meshes stay in that space;
SpeedGliderModels.cs turns each part about its pivot. Parts: Hub, RWing, LWing and sometimes Fin.
Maps: <id>-albedo.png 2048 (RGB painted colour, A = chrome) and <id>-mask.png 1024 (R primary tint, G accent tint,
B heat field, A always-on light). Vertex colour: R whip weight, G whip phase, B cone pump.
"""
import os, struct, hashlib
import numpy as np
from boss_base import *          # noqa  (V3, A_, Sheet, lathe, box, strap, tube, spike, paint helpers)
import boss_kit as B
from PIL import Image

PIVOT0 = np.zeros(3)
B.to_local = lambda part, P: np.asarray(P, float)
B.LIMB = {}


def arc(s, rows=1):
    """box-like sweep: u runs evenly along the outline (flat faces keep straight paint) and the mesh gets lines at the corners."""
    a, b, e = float(np.mean(s.A(np.linspace(0, 1, 5)))), float(np.mean(s.Bp(np.linspace(0, 1, 5)))), float(s.ex(.5)); th = np.linspace(0, 2 * PI, 20001); cx, sz = superellipse(th, e)
    d = np.r_[0, np.cumsum(np.hypot(np.diff(a * cx), np.diff(b * sz)))]; d /= d[-1]; call = type(s).__call__
    k = []                                             # corner points: where the outline has turned 12, 45 and 78 degrees
    tx, ty = np.gradient(a * cx), np.gradient(b * sz); tn = np.unwrap(np.arctan2(ty, tx)); tn = tn - tn[0] + PI / 2
    for q in range(4): k += [np.interp(np.radians(90 + 90 * q + w), tn, d) for w in (10, 45, 80)]
    k = np.unique(np.round(np.r_[0, k, 1], 6)); s.u_lines = np.unique(np.concatenate([np.linspace(x, y, 1 + (rows if y - x > .06 else 1)) for x, y in zip(k[:-1], k[1:])]))
    class Arc(type(s)):
        def __call__(self, u, v): return call(self, np.interp(np.asarray(u, float), d, th) / (2 * PI), v)
    s.__class__ = Arc; return s


GRIP = V3(.36, -.30, .06); APEX = V3(0, -.02, .18)          # DELTA's control bar: the pilot's hands


def bar(tag='bar', grip='grip', r=.0155, tip=None):
    """DELTA's control bar: two struts and the cross tube, padded where the hands close."""
    R = [tube(line_center(APEX + V3(.012, 0, 0), GRIP), A=r, ref=(0, 0, 1), nu=7, nv=2, tag=tag, part='Hub', data=dict(k=0)),
         tube(line_center(V3(0, GRIP[1], GRIP[2]), GRIP + V3(.045, 0, 0)), A=r, ref=(0, 0, 1), nu=7, nv=2, tag=tag, part='Hub', data=dict(k=1)),
         tube(line_center(V3(.215, GRIP[1], GRIP[2]), V3(.345, GRIP[1], GRIP[2])), A=r * 1.55, ref=(0, 0, 1), nu=9, nv=4, tag=grip, part='Hub', data=dict(k=0)),
         ellipsoid(GRIP + V3(.047, 0, 0), .024, .020, .024, nu=7, nv=5, axis=(1, 0, 0), e1=(0, 1, 0), tag=tag, part='Hub', data=dict(k=2))]
    return R


# ------------------------------------------------------------------ paint helpers: tint zones and heat
def zone(c, m, which, value=.84, sm=.4, seed=0):
    """neutral light paint that the game multiplies by the primary (0) or accent (1) colour."""
    m = np.clip(m, 0, 1); n = c.n(7, 4, seed + 3, .6); f = c.n(60, 3, seed + 4)
    c.put(m, V3(1, 1, 1) * (value * (.82 + .22 * n + .12 * (f - .5)))[..., None], 0, sm)
    c.emis[..., 1 - which] *= 1 - m; c.emis[..., which] = np.maximum(c.emis[..., which], m); return m


def solid(c, m, colr, metal=0., sm=.4, h=None):
    """opaque untinted paint over whatever is there."""
    m = np.clip(m, 0, 1); c.put(m, colr, metal, sm, h=h); c.emis[..., 0] *= 1 - m; c.emis[..., 1] *= 1 - m; return m


def heat(c, f): c.emis[..., 2] = np.maximum(c.emis[..., 2], np.clip(f, 0, 1))


def neon(c, f, colr=None):
    f = np.clip(f, 0, 1); c.neon = np.maximum(getattr(c, 'neon', np.zeros_like(f)), f)
    if colr is not None: solid(c, f, colr)


def wear(c, k=.5, under=None, seed=11, edge=(30, 130)):
    """chips and scratches down to bare metal; they also cut the tint."""
    under = STEEL * .9 if under is None else A_(under); f = c.n(60, 4, seed, .5)
    e = smooth(*edge, c.edge) * .30 + (c.n(20, 5, seed + 1, 1.2) - .5) * 1.1 + (c.n(4, 2, seed + 2) - .5) * .4; th = .42 - .22 * k
    ch = smooth(th, th + .02, e); s = scratches(c, seed) * .7 * k; solid(c, ch, under * (.6 + .8 * f[..., None]), .7, .5, h=-.0004)
    solid(c, s, under * 1.2, .5, .5); return ch


def dirt(c, k=.4, seed=60): g = grime(c, k, seed); c.emis[..., :2] *= (1 - .5 * g)[..., None]


# ------------------------------------------------------------------ build
def colors(s, U, V):
    """vertex colour bytes for a surface: data 'whip' = (weight0, weight1, phase0, phase1) along v, 'pump' = f(u, v)."""
    w = s.data.get('whip'); r = np.zeros_like(U); g = np.zeros_like(U); b = np.zeros_like(U)
    if w: r = np.clip(w[0] + (w[1] - w[0]) * V, 0, 1); g = np.clip(w[2] + (w[3] - w[2]) * V, 0, 1)
    if s.data.get('pump') is not None: b = s.data['pump'](U, V)
    q = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint32); return q(r) | q(g) << 8 | q(b) << 16 | np.uint32(255) << 24


def assemble(surfs):
    parts = [p for p in ('Hub', 'RWing', 'LWing', 'Fin') if any(s.part == p for s in surfs)]; B.PART_ORDER = parts; B.LOD = 1.; B.EXACT_LATHE = True
    for s in surfs: s.cache = B.surface_mesh(s)
    B.cull(surfs); out = {}
    for s in surfs:
        L, N, U, V, T = s.cache; x0, y0, w, h = s.rect; T = T[s.keep]
        used = np.zeros(len(L), bool); used[T.ravel()] = True; T = (np.cumsum(used) - 1)[T]; L, N, U, V = L[used], N[used], U[used], V[used]
        s.mesh = (L, T)
        if not len(T): continue
        col = colors(getattr(s, 'src', s), U, V); u = 2 * np.minimum(U, 1 - U) if getattr(getattr(s, 'src', s), 'fold', False) else U
        uv = np.stack([(x0 + B.PAD + u * (w - 2 * B.PAD)) / B.TEX, 1 - (y0 + B.PAD + V * (h - 2 * B.PAD)) / B.TEX], 1)
        out.setdefault(s.part, []).append((L, N, uv, col, T))
    res = []
    for p in parts:
        b = 0; P, N, Q, C, I = [], [], [], [], []
        for l, n, uv, col, t in out[p]: P.append(l); N.append(n); Q.append(uv); C.append(col); I.append(t + b); b += len(l)
        res.append((p, *map(np.concatenate, (P, N, Q, C, I))))
    return res


def write_bytes(path, parts):
    """the skinbin SpeedUltralightArt reads: magic, 2, slot count, then name, 0, counts, 52-byte vertices, int indices."""
    with open(path, 'wb') as f:
        f.write(struct.pack('<iii', 0x53363252, 2, len(parts)))
        for name, P, N, Q, C, T in parts:
            t = np.cross(N, [0, 0, 1.]); t = np.where(np.linalg.norm(t, axis=1, keepdims=True) < 1e-3, [1., 0, 0], t); t = nrm3(t)
            f.write(struct.pack('<i', len(name)) + name.encode() + struct.pack('<iii', 0, len(P), T.size))
            v = np.zeros(len(P), np.dtype([('a', '<f4', 12), ('c', '<u4')])); v['a'] = np.concatenate([P, nrm3(N), t, np.ones((len(P), 1)), Q], 1); v['c'] = C
            f.write(v.tobytes()); f.write(T.astype('<i4').ravel().tobytes())


def read_bytes(path):
    d = open(path, 'rb').read(); assert struct.unpack_from('<ii', d) == (0x53363252, 2); n = struct.unpack_from('<i', d, 8)[0]; o = 12; out = {}
    for _ in range(n):
        k = struct.unpack_from('<i', d, o)[0]; name = d[o + 4:o + 4 + k].decode(); o += 4 + k; z, nv, ni = struct.unpack_from('<iii', d, o); o += 12; assert z == 0
        v = np.frombuffer(d, np.dtype([('a', '<f4', 12), ('c', '<u4')]), nv, o); o += 52 * nv; t = np.frombuffer(d, '<i4', ni, o).reshape(-1, 3); o += 4 * ni
        out[name] = (v['a'][:, :3], v['a'][:, 3:6], v['a'][:, 10:12], v['c'], t)
    assert o == len(d); return out


def build(gid, surfs, paint, out, light=None):
    rho = B.pack(surfs); parts = assemble(surfs); xf = {p[0]: (PIVOT0, np.eye(3), np.ones(3)) for p in parts}
    base, nrm, mr, occ, emi = B.bake(surfs, paint, xf, dict(dict(k=.50, hl=1.1), **(light or {})))
    os.makedirs(out, exist_ok=True); write_bytes(os.path.join(out, gid + '.bytes'), parts)
    im = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(os.path.join(out, n), compress_level=7)
    im(np.concatenate([base, mr[..., :1]], -1), f'{gid}-albedo.png'); im(B.half(np.concatenate([emi, mr[..., 1:]], -1)), f'{gid}-mask.png')
    P = np.concatenate([p[1] for p in parts]); nt = {p[0]: len(p[5]) for p in parts}
    print(f'{gid}: {sum(nt.values())} tris {nt}, {sum(len(p[1]) for p in parts)} verts, {rho / 1000:.2f} px/mm, x {P[:, 0].min():.2f}..{P[:, 0].max():.2f} y {P[:, 1].min():.2f}..{P[:, 1].max():.2f} z {P[:, 2].min():.2f}..{P[:, 2].max():.2f}', flush=True)
    return parts
