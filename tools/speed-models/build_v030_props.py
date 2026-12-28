#!/usr/bin/env python3
"""Warp Speed 0.3.0 props: speaker stack, two hoverbikes, bootleg tape, stage light, heist lock and heist core.

  WORK=/home/you/ashfall/campaign/speed/v030/props/work
  $WORK/run.sh  build_v030_props.py --only speaker_stack            bake (memory cap + bake lock, warp_art env)
  $WORK/light.sh build_v030_props.py --clay --only speaker_stack    geometry only, unpainted preview, no lock
  $WORK/light.sh build_v030_props.py --sheet --only speaker_stack   evidence sheets from the baked files
  $WORK/light.sh build_v030_props.py --lineup                       every prop to one scale beside a 1.75 m figure
  build_v030_props.py --install [--only ids]
Same skinbin, maps and shader as the gliders (glider_kit.py, SpeedGlider.shader). Metres, +Y up, +Z front, parts in prop space.
Mask map: r primary tint, g accent tint, b heat, a always lit. Vertex colour b = cone pump. This file is its own small kit:
exact-edge boxes with recesses (Prism), boards with a hole (Board), torn cloth (rag), copies that share texels (Inst),
folded textures on turned parts, and light baked per group so loose pieces do not shade the prop they fly off.
"""
import argparse, hashlib, os, shutil, sys, time
from PIL import ImageChops
from glider_kit import *            # noqa
from boss_kit import Sheet, Mirrored, nrm3, fib, blur

WORK = '/home/you/ashfall/campaign/speed/v030/props'
STAGE = WORK + '/work/stage'
CRIM = col('#B80F2A'); INK = V3(.045, .042, .055); CHROME = V3(.84, .86, .90); IVORY = V3(.90, .87, .80); BONEP = V3(.86, .80, .66); PLY = V3(.52, .36, .20)
I3 = np.eye(3); UP, FWD, RIGHT = V3(0, 1, 0), V3(0, 0, 1), V3(1, 0, 0)


# ================================================================== kit: surfaces
class Prism:
    """Rounded-rectangle section w x h swept along local z by rows (z, inset). inset=None closes the end (mitred), a row that
    goes back in z makes a recess. o centre, R columns = local axes. bend(P) moves finished points (dents, tapers)."""
    fold = False

    def __init__(s, o, R, w, h, prof, part, tag, r=.012, seg=1, rows=1, taper=None, bend=None, fold=False, **data):
        s.o, s.R, s.W, s.H, s.r = A_(o, float), I3 if R is None else A_(R, float), w / 2, h / 2, min(r, min(w, h) / 2 - 1e-4)
        q = min(s.W, s.H); prof = [(z, q if i is None else i) for z, i in prof]; s.prof = A_(prof, float); d = np.hypot(*np.diff(s.prof, axis=0).T)
        s.prof_t = np.r_[0, np.cumsum(d)] / d.sum(); s.part, s.tag, s.taper, s.bend, s.side, s.sign, s.rows, s.seg = part, tag, taper, bend, 0, 1, rows, seg; s.data = dict(crease=32., o=s.o, R=s.R, dim=(w, h)); s.data.update(data)
        k = []                                                   # knots (sx, sy, angle): corner arcs joined by straight edges
        for a, sx, sy in ((270, 1, -1), (0, 1, 1), (90, -1, 1), (180, -1, -1)):
            if fold and a in (270, 90): k.append((0, sy, np.radians(a)))          # seams at the bottom and top middle: left mirrors right
            for j in range(seg + 1): k.append((sx, sy, np.radians(a + 90 * j / seg)))
        if fold: s.fold_n = 2
        k.append(k[0]); s.k = A_(k, float); p = s._pt(np.arange(len(k)), 0.); L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s.ku = L / L[-1]
        long_ = np.diff(s.ku) > .5 * min(w, h) / L[-1]; s.u_lines = np.unique(np.concatenate([np.linspace(a, b, 1 + (rows if g else 1)) for a, b, g in zip(s.ku[:-1], s.ku[1:], long_)])); s.nu, s.nv = len(s.u_lines) - 1, len(prof) - 1

    def _pt(s, i, q):
        k = s.k[i]; rr = np.maximum(s.r - q, 0); ex = s.r - rr                    # inset eats the corner radius first
        f = lambda W, sg, tr: sg * np.maximum(W - s.r - np.maximum(q - s.r, 0), 0) + rr * tr
        return np.stack([f(s.W, k[..., 0], np.cos(k[..., 2])), f(s.H, k[..., 1], np.sin(k[..., 2]))], -1)

    def __call__(s, U, V):
        U, V = np.broadcast_arrays(A_(U, float), A_(V, float)); i = np.clip(np.searchsorted(s.ku, U, 'right') - 1, 0, len(s.ku) - 2); f = ((U - s.ku[i]) / (s.ku[i + 1] - s.ku[i]))[..., None]
        z = np.interp(V, s.prof_t, s.prof[:, 0]); q = np.interp(V, s.prof_t, s.prof[:, 1]); p = s._pt(i, q) * (1 - f) + s._pt(i + 1, q) * f
        if s.taper is not None: p = p * np.stack(np.broadcast_arrays(*s.taper(z)), -1)
        P = s.o + np.concatenate([p, z[..., None]], -1) @ s.R.T; return P if s.bend is None else s.bend(P)

    def disp(s, U, V): return np.zeros(np.shape(U))


class Face:
    """Flat end of a Prism with straight texture coordinates (a mitred fan would skew painted detail)."""
    fold = False

    def __init__(s, p, z, q, up):
        s.p, s.z, s.up, s.part, s.tag, s.data, s.side, s.sign = p, z, up, p.part, p.tag, p.data, 0, 1; s.X, s.Y = p.W - q, p.H - q; s.c = max(p.r - q, 0); s.fold_n = getattr(p, 'fold_n', 1)
        def lines(H, mid): a = np.linspace(0, H - s.c, p.rows + 1) if mid else np.linspace(-(H - s.c), H - s.c, p.rows + 1); a = np.r_[a, -a, H, -H]; return np.unique(np.round((a / H + 1) / 2, 7))
        s.u_lines, s.v_lines = lines(s.X, s.fold_n == 2), lines(s.Y, False); s.nu, s.nv = len(s.u_lines) - 1, len(s.v_lines) - 1

    def __call__(s, U, V):
        U, V = np.broadcast_arrays(A_(U, float), A_(V, float)); x, y = (1 - 2 * U) * s.X, (2 * V - 1) * s.Y
        if s.c > 0: a, b = np.clip((np.abs(x) - s.X + s.c) / s.c, 0, 1), np.clip((np.abs(y) - s.Y + s.c) / s.c, 0, 1); k = (1 - (.2929 if s.p.seg > 1 else .5) * np.minimum(a, b)); x, y = np.where(b * a > 0, np.sign(x) * (s.X - s.c + a * s.c * k), x), np.where(b * a > 0, np.sign(y) * (s.Y - s.c + b * s.c * k), y)
        z = np.full(x.shape, s.z); q = np.stack([x, y], -1)
        if s.p.taper is not None: q = q * np.stack(np.broadcast_arrays(*s.p.taper(z)), -1)
        P = s.p.o + np.concatenate([q, z[..., None]], -1) @ s.p.R.T; return P if s.p.bend is None else s.p.bend(P)

    def disp(s, U, V): return np.zeros(np.shape(U))


def explode(surfs):
    """split the flat ends off every Prism (and its copies) into Faces."""
    ends = {}
    for s in {id(getattr(s, 'src', s)): getattr(s, 'src', s) for s in surfs}.values():
        if not isinstance(s, Prism): continue
        f = []; z, q = s.prof.T; full = min(s.W, s.H) - 1e-9
        if q[0] >= full and z[0] == z[1]: f.append(Face(s, z[0], q[1], -1)); s.prof = s.prof[1:]
        if q[-1] >= full and z[-1] == z[-2]: f.append(Face(s, z[-1], q[-2], 1)); s.prof = s.prof[:-1]
        for g in f: g.data = dict(s.data, face=s.R[:, 2] * g.up)
        d = np.hypot(*np.diff(s.prof, axis=0).T); s.prof_t = np.r_[0, np.cumsum(d)] / d.sum(); s.nv = len(s.prof) - 1; ends[id(s)] = f
    out = []
    for s in surfs: o = getattr(s, 'src', s); out.append(s); out += [g if o is s else Inst(g, s.part, s.M, s.t) for g in ends.get(id(o), ())]
    return out


def slab(o, size, part, tag, R=None, b=.008, r=None, **kw):
    """solid block with bevelled ends; size along local x, y, z."""
    w, h, d = size; b = min(b, d * .3, min(w, h) * .3); return Prism(o, R, w, h, [(-d / 2, None), (-d / 2, b), (-d / 2 + b, 0), (d / 2 - b, 0), (d / 2, b), (d / 2, None)], part, tag, r=b if r is None else r, **kw)


class Board:
    """Rectangular panel with a round hole; the front face looks along local +z."""
    fold = False

    def __init__(s, o, R, w, h, hole, part, tag, at=(0, 0), th=.03, n=24, fold=True, **data):
        s.o, s.R, s.w, s.h, s.at, s.hole, s.th = A_(o, float), I3 if R is None else A_(R, float), w / 2, h / 2, at, hole, th; s.part, s.tag, s.side, s.sign = part, tag, 0, 1; s.data = dict(crease=32., o=s.o, R=s.R, dim=(w, h)); s.data.update(data)
        e = max(w, h) * .4 - hole * .5; L = np.cumsum([0, th, max(.03, e), th]); s.prof_t = L / L[-1]
        s.fold_n = 1 + fold; a = np.r_[np.linspace(0, 1, n + 1), [np.mod(np.arctan2(y * s.h - at[1], x * s.w - at[0]) / (2 * PI) + .25, 1) for x in (-1, 1) for y in (-1, 1)]]; a = np.sort(a); s.u_lines = a[np.r_[True, np.diff(a) > 1e-4]]; s.nu, s.nv = len(s.u_lines) - 1, 3

    def __call__(s, U, V):
        U, V = np.broadcast_arrays(A_(U, float), A_(V, float)); a = 2 * PI * U - PI / 2; c, q = np.cos(a), np.sin(a); far = lambda d, lim, x0: np.where(np.abs(d) > 1e-9, (np.sign(d) * lim - x0) / np.where(np.abs(d) > 1e-9, d, 1), 1e9)
        R = np.minimum(far(c, s.w, s.at[0]), far(q, s.h, s.at[1])); t = s.prof_t; f = np.clip((V - t[1]) / (t[2] - t[1]), 0, 1); r = s.hole + (R - s.hole) * f; z = np.interp(V, t, [-s.th, 0, 0, -s.th])
        return s.o + np.stack([s.at[0] + r * c, s.at[1] + r * q, z], -1) @ s.R.T

    def disp(s, U, V): return np.zeros(np.shape(U))


class Inst(Mirrored):
    """Moved, turned, scaled or mirrored copy that samples the same texels: P -> M P + t."""

    def __init__(s, src, part, M=None, t=(0, 0, 0)):
        M = I3 if M is None else A_(M, float); t = A_(t, float)
        if isinstance(src, Inst): M, t, src = M @ src.M, M @ src.t + t, src.src
        s.src, s.part, s.M, s.t, s.tag, s.data, s.nu, s.nv, s.side, s.sign = src, part, M, t, src.tag, src.data, src.nu, src.nv, 0, 1

    def __call__(s, U, V): return s.src(U, V) @ s.M.T + s.t


FLIP = np.diag([-1., 1, 1])
def inst(S, part=None, M=None, t=(0, 0, 0)): return [Inst(s, part or s.part, M, t) for s in S]
def about(S, part, pivot, M, t=(0, 0, 0)): p = A_(pivot, float); return inst(S, part, M, p - A_(M) @ p + A_(t, float))
def flip(S, names=None): return [Inst(s, (names or {}).get(s.part, s.part), FLIP) for s in S]


def folded(s, n=2):
    """a turned part whose texture covers 1/n of the turn and mirrors round the rest."""
    s.fold_n = n; u = getattr(s, 'u_lines', np.linspace(0, 1, s.nu + 1)); s.u_lines = np.unique(np.round(np.r_[u, np.arange(n + 1) / n], 6)); return s


def rag(mid, hem, part, tag, face=(0, 0, 1), nv=3, h=.0035, relief=None, **data):
    """torn cloth: mid(s, t) hangs from t=0; hem = [(s, t)] knots of the torn lower edge."""
    xs, ts = A_(sorted(hem), float).T; s = Sheet(mid, h, part, tag, t1=lambda q: np.interp(q, xs, ts), nu=len(xs) * 2, nv=nv, relief=relief, cluster=0., pu=60, pv=60, data=dict(dict(outward=False, crease=60), **data))
    s.u_lines = np.unique(np.r_[xs / 2, 1 - xs / 2]); g = np.meshgrid(np.linspace(.1, .4, 5), np.linspace(.1, .7, 5)); s.flip = 1 if ((s(*g) - s(1 - g[0], g[1])) @ A_(face, float)).sum() >= 0 else -1; return s          # painted side looks along face


def teeth(n, base, amp, seed, curve=lambda s: 0 * s, sub=.5):
    """hem of n torn points: valleys near base, tips amp lower, uneven spacing; curve(s) adds a mean line."""
    r = np.random.default_rng(seed); x = np.linspace(0, 1, 2 * n + 1); x[1:-1] += r.uniform(-.22, .22, 2 * n - 1) / (2 * n); y = np.where(np.arange(2 * n + 1) % 2 == 1, base + amp * r.uniform(1 - sub, 1, 2 * n + 1), base * r.uniform(.8, 1.15, 2 * n + 1)); return [(a, b + curve(a)) for a, b in zip(x, y)]


def wire(pts, r, part, tag, nv=14, nu=5, it=3, ref=(0, 0, 1), **data): return tube(polyline(pts, it), A=r, ref=ref, nu=nu, nv=nv, part=part, tag=tag, data=dict(data), capfrac=(.01, .01))
def rod(a, b, r, part, tag, nu=6, nv=2, ref=None, **data): a, b = A_(a, float), A_(b, float); return tube(line_center(a, b), A=r, ref=ref or ((0, 0, 1) if abs(nrm3(b - a)[2]) < .9 else (0, 1, 0)), nu=nu, nv=nv, part=part, tag=tag, data=dict(data), capfrac=(.04, .04))
def turned(c, axis, prof, part, tag, nu=16, fold=0, **data): (data.setdefault('face', axis) if prof[0][1] > .012 and prof[-1][1] < .012 else 0); prof = [(z, max(q, 2e-5) if q > .0015 else 2e-5) for z, q in prof]; s = lathe(c, axis, prof, part, tag, nu=nu, data=dict(data, poles=(prof[0][1] < .0015, prof[-1][1] < .0015))); return folded(s, fold) if fold else s
def euler(x=0, y=0, z=0): return rot(UP, y) @ rot(RIGHT, x) @ rot(FWD, z)


# ================================================================== kit: mesh, pack, light, bake
def surface(s):
    o = getattr(s, 'src', s); U, V = np.meshgrid(getattr(o, 'u_lines', np.linspace(0, 1, s.nu + 1)), o.v_lines if hasattr(o, 'v_lines') else np.unique(o.prof_t) if hasattr(o, 'prof_t') else np.linspace(0, 1, s.nv + 1) if isinstance(o, Sheet) else B.v_lines(o, s.nv)); P = s(U, V); M = P.reshape(-1, 3)
    n1, m1 = U.shape; idx = np.arange(n1 * m1).reshape(n1, m1); a, b, c, d = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(); T = np.concatenate([np.stack([a, b, c], 1), np.stack([c, b, d], 1)])
    C = M.mean(0); e1, e2 = M[T[:, 1]] - M[T[:, 0]], M[T[:, 2]] - M[T[:, 0]]
    if o is not s and hasattr(s, 'M'): s.sign = o.sign * (1 if np.linalg.det(s.M) > 0 else -1)
    elif s.data.get('face') is not None: s.sign = 1 if (np.cross(e1, e2) @ A_(s.data['face'], float)).sum() >= 0 else -1      # open bowls: which way they look
    elif isinstance(o, Prism) and len(o.prof) < 6 and o.prof[0, 1] + o.prof[-1, 1] < .2: q = M[T].mean(1) - o.o; q = q - (q @ o.R[:, 2])[:, None] * o.R[:, 2]; s.sign = 1 if np.einsum('ij,ij->', np.cross(e1, e2), q) >= 0 else -1
    else: s.sign = 1 if np.einsum('ij,ij->i', M[T[:, 0]] - C, np.cross(M[T[:, 1]] - C, M[T[:, 2]] - C)).sum() >= 0 else -1
    if s.sign < 0: T = T[:, [0, 2, 1]]
    fm = np.cross(M[T[:, 1]] - M[T[:, 0]], M[T[:, 2]] - M[T[:, 0]]); ar = np.linalg.norm(fm, axis=1); keep = ar > 1e-9; T, fm, ar = T[keep], fm[keep], ar[keep]
    _, inv = np.unique(np.round(M / 2e-5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); W = inv[T]; order = np.argsort(W.ravel(), kind='stable'); start = np.searchsorted(W.ravel()[order], np.arange(inv.max() + 2)); out = np.empty((len(T), 3, 3))
    B._corner_normals(W.astype(np.int64), start.astype(np.int64), (order // 3).astype(np.int64), fm, fm / ar[:, None], np.cos(np.radians(s.data.get('crease', 48.))), out)
    q = np.concatenate([T.reshape(-1, 1).astype(np.int64), np.round(out.reshape(-1, 3) * 200).astype(np.int64)], 1); _, first, iv = np.unique(q, axis=0, return_index=True, return_inverse=True); src = T.ravel()[first]
    return M[src], out.reshape(-1, 3)[first], U.ravel()[src], V.ravel()[src], iv.ravel().reshape(-1, 3)


def folds(s): return getattr(s, 'fold_n', 2 if getattr(s, 'fold', False) else 1)
def tex_u(s, U): n = folds(s); return U if n == 1 else 1 - np.abs(np.mod(U * n, 2) - 1)         # 0 -> 0, 1/n -> 1, 2/n -> 0


def texel_grid(s):
    w, h = s.rect[2:]; g = lambda k: np.clip((np.arange(k) + .5 - B.PAD) / (k - 2 * B.PAD), 0, 1); U, V = np.meshgrid(g(w), g(h)); return U / folds(s), V


B.texel_grid = texel_grid


def pack(surfs, size):
    un = [s for s in surfs if not isinstance(s, Mirrored)]; lost = {(s.src.tag, s.part) for s in surfs if isinstance(s, Mirrored) and not any(s.src is u for u in un)}; assert not lost, f'copies whose source is not in the prop: {lost}'
    for s in un: _, _, P = B.grid(s, 32, 32); du = np.linalg.norm(np.diff(P, axis=1), axis=-1).sum(1) / folds(s); dv = np.linalg.norm(np.diff(P, axis=0), axis=-1).sum(0); s.metric_dims = (max(2e-3, np.percentile(du, 80)), max(2e-3, np.percentile(dv, 60)))
    def attempt(rho):
        side = lambda s, w: int(min(size - 2, max(14, w * rho * s.data.get('ts', 1.) + 2 * B.PAD))); rects = [(side(s, s.metric_dims[0] * s.data.get('tu', 1.)), side(s, s.metric_dims[1])) for s in un]
        if sum(a * b for a, b in rects) > size * size: return None
        sky = np.zeros(size, np.int64); pos = [None] * len(rects)
        for i in sorted(range(len(rects)), key=lambda i: (-rects[i][1], -rects[i][0])):
            w, h = rects[i]; win = np.lib.stride_tricks.sliding_window_view(sky, w).max(1); x = int(np.argmin(win)); y = int(win[x])
            if y + h > size: return None
            sky[x:x + w] = y + h; pos[i] = (x, y)
        return pos, rects
    lo, hi, best = 20., 8000., None
    for _ in range(24):
        mid = (lo + hi) / 2; r = attempt(mid)
        if r: lo, best = mid, r
        else: hi = mid
    for s, p, r in zip(un, *best): s.rect = (*p, *r)
    for s in surfs:
        if isinstance(s, Mirrored): s.rect, s.metric_dims = s.src.rect, s.src.metric_dims
    return lo


def seen(P, T, dirs, res=1400):
    import moderngl
    c = moderngl.create_standalone_context(backend='egl'); ctr = (P.min(0) + P.max(0)) / 2; rad = np.linalg.norm(P - ctr, axis=1).max() * 1.01; prog = c.program(vertex_shader='#version 330\nin vec3 p; uniform mat4 m; void main(){gl_Position=m*vec4(p,1);}', fragment_shader='#version 330\nout int o; void main(){o=gl_PrimitiveID+1;}')
    vao = c.vertex_array(prog, [(c.buffer(P.astype('f4').tobytes()), '3f', 'p')], c.buffer(T.astype('i4').tobytes())); tex = c.texture((res, res), 1, dtype='i4'); fbo = c.framebuffer([tex], c.depth_renderbuffer((res, res))); fbo.use(); c.enable(moderngl.DEPTH_TEST); hit = np.zeros(len(T) + 1)
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]) / 2; full = np.maximum(0, fn @ np.asarray(dirs).T).sum(1) * (res / 2 / rad) ** 2; face = np.r_[False, np.ones(len(T), bool)]; ids = np.empty(0)
    for d in dirs:
        x = nrm3(np.cross([0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0], d)); y = np.cross(d, x); M = np.eye(4); A = np.stack([x, y, -d]) / rad; M[:3, :3] = A; M[:3, 3] = -A @ ctr
        fbo.clear(); prog['m'].write(M.T.astype('f4').tobytes()); vao.render(); h = np.bincount(np.frombuffer(tex.read(), 'i4'), minlength=len(hit)).astype(float); h[1:] *= fn @ d > 0; hit += h          # only from its front side
    c.release(); return hit[1:] > np.minimum(.03 * full, 40.)


def cull(surfs, parts):
    """drop triangles nobody outside can see (per part, so every pose is safe)."""
    dirs = fib(96); n0 = n1 = 0
    for part in parts:
        ss = [s for s in surfs if s.part == part]; off = np.cumsum([0] + [len(s.cache[0]) for s in ss]); P = np.concatenate([s.cache[0] for s in ss]); T = np.concatenate([s.cache[4] + o for s, o in zip(ss, off)])
        vis = seen(P, T, dirs); _, w = np.unique(np.round(P / 3e-5).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); near = np.isin(w[T], np.unique(w[T[vis]])).sum(1) == 3; vis = vis | near & (np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) < 2e-3); a = 0
        for s in ss: k = len(s.cache[4]); s.keep = vis[a:a + k]; a += k; n0 += k; n1 += s.keep.sum()
    print(f'  {n0} triangles made, {n0 - n1} hidden ones dropped')


def assemble(surfs, parts):
    for s in sorted(surfs, key=lambda s: isinstance(s, Inst)): s.cache = surface(s)
    cull(surfs, parts); acc = {p: [] for p in parts}
    for s in surfs:
        L, N, U, V, T = s.cache; x0, y0, w, h = s.rect; T = T[s.keep]; used = np.zeros(len(L), bool); used[T.ravel()] = True; T = (np.cumsum(used) - 1)[T]; L, N, U, V = L[used], N[used], U[used], V[used]; s.mesh = (L, T)
        if not len(T): continue
        o = getattr(s, 'src', s); q = colors(o, U, V)
        acc[s.part].append((L, N, np.stack([(x0 + B.PAD + tex_u(o, U) * (w - 2 * B.PAD)) / B.TEX, 1 - (y0 + B.PAD + V * (h - 2 * B.PAD)) / B.TEX], 1), q, T))
    out = []
    for p in parts:
        b = 0; I = []
        for m in acc[p]: I.append(m[4] + b); b += len(m[0])
        out.append((p, *(np.concatenate([m[k] for m in acc[p]]) for k in range(4)), np.concatenate(I)))
    return out


def light(surfs, groups, ndir=96):
    """ambient visibility and soft top light at every texel; each group of parts is lit on its own. floor=y adds the ground."""
    got = {}; dirs = fib(ndir); w = np.maximum(0, dirs @ nrm3(V3(0, .86, .5))) ** 2; full = (np.maximum(0, dirs @ nrm3(V3(0, .75, .66))) * w).sum()
    for names, floor in groups:
        ss = [s for s in surfs if s.part in names]; b = 0; P, T = [], []
        for s in ss: L, t = s.mesh; P.append(L); T.append(t + b); b += len(L)
        P, T = np.concatenate(P), np.concatenate(T)
        if floor is not None: a, e = P.min(0) - .4, P.max(0) + .4; T = np.concatenate([T, [[b, b + 1, b + 2], [b, b + 2, b + 3]]]); P = np.concatenate([P, [[a[0], floor, a[2]], [a[0], floor, e[2]], [e[0], floor, e[2]], [e[0], floor, a[2]]]])
        maps, mats, rad = B.depth_maps(P, T, dirs, 1400)
        for s in ss:
            if isinstance(s, Mirrored): continue
            U, V = texel_grid(s); W = s(U, V); N = s.sign * np.cross(np.gradient(W, axis=0), np.gradient(W, axis=1)); m = np.linalg.norm(N, axis=-1); N = nrm3(N); bad = m < .02 * np.median(m); N = np.where(bad[..., None], nrm3(np.stack([blur(np.where(bad, 0, N[..., k]), 5) for k in range(3)], -1)), N); r = np.empty((U.size, 2)); B._gather(W.reshape(-1, 3), N.reshape(-1, 3), maps, mats, dirs, w, .004 / rad, r); r = r.reshape(U.shape + (2,)); got[id(s)] = (blur(r[..., 0], 2), np.clip(blur(r[..., 1], 2) / full, 0, 1.2))
    return got


def bake(surfs, groups, paint, opts):
    from multiprocessing import get_context
    un = [s for s in surfs if not isinstance(s, Mirrored)]; lit = light(surfs, groups); n = B.TEX; base = np.full((n, n, 3), .12, 'f4'); mr = np.zeros((n, n, 2), 'f4'); emi = np.zeros((n, n, 3), 'f4')
    def go(c):
        c.neon = np.zeros_like(c.u); c.uu = c.u * c.s.metric_dims[0] * folds(c.s); d = c.data; c.L = (c.P - d['o']) @ d['R'] if 'R' in d else c.P; o = c.s
        if isinstance(o, Prism): q = np.interp(c.v, o.prof_t, o.prof[:, 1]); i = np.clip(np.searchsorted(o.prof_t, c.v[:, 0], 'right') - 1, 0, len(o.prof) - 2); c.edge = np.where((np.diff(o.prof[:, 0])[i] == 0)[:, None] & (q > .03), 0, c.edge)          # mitre lines on flat ends are not edges
        paint(c)
    B._JOB = [(s, (np.zeros(3), I3, np.ones(3)), go, *lit[id(s)], opts) for s in un]
    with get_context('fork').Pool(6) as p:
        for i, r in p.imap_unordered(B._run, sorted(range(len(un)), key=lambda i: -un[i].rect[2] * un[i].rect[3])): 
            x, y, w, h = un[i].rect; q = (slice(y, y + h), slice(x, x + w)); a, b = un[i].data.get('poles', (0, 0)); n_ = B.PAD + 4
            for m in (r[0], r[2], r[4]) if h > 6 * n_ else ():          # the middle of a turned end has no usable normal: carry the ring next to it inwards
                if a: m[:n_] = m[n_].mean(0)
                if b: m[-n_:] = m[-n_ - 1].mean(0)
            base[q], mr[q], emi[q] = r[0], r[2], r[4]
    return base, mr, emi


def make(pid, clay=False):
    d = PROPS[pid]; surfs = explode(d['geo']()); B.TEX = d.get('tex', 2048); known = {s.part for s in surfs}; assert known == set(d['parts']), (known, d['parts'])
    rho = pack(surfs, B.TEX); parts = assemble(surfs, d['parts']); nt = {p[0]: len(p[5]) for p in parts}; P = np.concatenate([p[1] for p in parts])
    print(f'{pid}: {sum(nt.values())} tris {nt}, {sum(len(p[1]) for p in parts)} verts, {rho / 1000:.2f} px/mm, x {P[:, 0].min():.2f}..{P[:, 0].max():.2f} y {P[:, 1].min():.2f}..{P[:, 1].max():.2f} z {P[:, 2].min():.2f}..{P[:, 2].max():.2f}', flush=True)
    if clay: return parts
    base, mr, emi = bake(surfs, d['groups'], d['paint'], dict(k=.62, hl=1.1)); os.makedirs(STAGE, exist_ok=True); write_bytes(f'{STAGE}/{pid}.bytes', parts)
    im = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{STAGE}/{pid}-{n}.png', compress_level=7)
    im(np.concatenate([base, mr[..., :1]], -1), 'albedo'); im(B.half(np.concatenate([emi, mr[..., 1:]], -1)), 'mask'); return parts


# ================================================================== kit: paint
def disk(x, y, r, s=.0015): return smooth(r + s, r - s, np.hypot(x, y))
def ring(x, y, r, w, s=.0015): return smooth(w + s, w - s, np.abs(np.hypot(x, y) - r))
def rect(x, y, a, b, s=.0015): return smooth(a + s, a - s, np.abs(x)) * smooth(b + s, b - s, np.abs(y))
def turn2(x, y, deg): c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); return c * x + s * y, c * y - s * x
def line2(x, y, a, b, w, s=.0015): a, b = A_(a, float), A_(b, float); d = b - a; t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1); return smooth(w + s, w - s, np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1]))


def poly2(x, y, pts, s=.0015):
    """filled polygon mask (even-odd) with a soft edge."""
    x, y = A_(x, float), A_(y, float); ins = np.zeros(x.shape, bool); d = np.full(x.shape, 1e9); n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]; ex, ey = x1 - x0, y1 - y0; t = np.clip(((x - x0) * ex + (y - y0) * ey) / (ex * ex + ey * ey), 0, 1); d = np.minimum(d, np.hypot(x - x0 - t * ex, y - y0 - t * ey))
        ins ^= ((y0 > y) != (y1 > y)) & (x < ex * (y - y0) / (ey if ey else 1e-12) + x0)
    return smooth(-s, s, np.where(ins, d, -d))


BOLT = [(.10, 1), (-.52, -.12), (-.08, -.06), (-.26, -1), (.52, .20), (.06, .14), (.42, 1)]
def bolt(x, y, r, s=.0015): return poly2(x / r, y / r, BOLT, s / r)


def skull(x, y, r, s=.0015, horns=False):
    """original stencil: cross-eyed skull, gap teeth; bridges are left like a cut stencil."""
    X, Y = x / r, y / r; a = np.abs(X); e = s / r; m = np.maximum(smooth(1 + e * 3, 1 - e * 3, np.hypot(a / .80, (Y - .24) / .74)), smooth(e, -e, a - .50 - .12 * (Y + .5)) * smooth(-.98 - e, -.98 + e, Y) * smooth(.1, .0, Y))
    ex, ey = a - .35, Y - .10; m = m * (1 - smooth(1 + e * 5, 1 - e * 5, np.hypot(ex / .235, (ey - .25 * ex) / .20))) * (1 - poly2(a, Y, [(-.01, -.10), (.13, -.38), (.05, -.36), (-.01, -.30)], e))
    m = m * (1 - smooth(.022 + e, .022 - e, np.abs(np.mod(X + .09, .18) - .09)) * smooth(-.54 + e, -.54 - e, Y) * (a < .46)) * (1 - smooth(.026 + e, .026 - e, np.abs(Y + .50)) * (a < .56))
    m = m * (1 - np.maximum(line2(X, Y, (.30, .98), (.18, .62), .018, e), np.maximum(line2(X, Y, (.18, .62), (.30, .50), .018, e), line2(X, Y, (.30, .50), (.22, .36), .014, e))))
    if horns: m = np.maximum(m, poly2(a, Y, [(.42, .84), (.78, 1.02), (.86, 1.46), (1.10, .98), (.92, .62), (.74, .56)], e))
    return m


def spray(c, m, k=.75, seed=5): f = c.n(420, 2, seed); g = c.n(26, 3, seed + 1); return np.clip(m * 1.25, 0, 1) * smooth(.62, .42, f * (1.25 - .75 * m)) * (1 - (1 - k) * smooth(.45, .62, g))
def drips(c, x, y, y0, seed=3, w=.035, L=.35):
    """runs falling from a line y0; x, y metres."""
    k = np.floor(x / w); h = np.mod(np.sin(k * 91.7 + seed * 13.1) * 4375.85, 1); g = np.mod(np.sin(k * 41.3 + seed * 7.7) * 9341.3, 1); u = np.mod(x / w, 1) - .5; ln = L * h ** 2.5; hw = .10 + .13 * g; t = (y0 - y) / np.maximum(ln, 1e-4); end = smooth(1.0, .97, np.hypot(np.maximum(t - 1, 0) * ln / (w * hw), u / hw)); return (y < y0) * end * (h > .35)


def tape(c, m, colr=None, seed=9):
    """gaffer tape: cloth ribs, lifted darker edge."""
    colr = V3(.085, .083, .095) if colr is None else colr; n = c.n(14, 3, seed); w = .5 + .5 * np.sin(c.vv * 1500); solid(c, m, colr * (.85 + .35 * n + .12 * w)[..., None], 0, .32); c.height += m * .0014; e = np.clip(m * (1 - m) * 4, 0, 1); c.albedo *= (1 - .5 * e)[..., None]


def tolex(c, m, colr, seed=2, peel=.35):
    """pebbled vinyl, scuffed, worn through to plywood on hard edges."""
    b = c.n(230, 2, seed); g = c.n(6, 4, seed + 1, .7); f = c.n(46, 4, seed + 2, .5); solid(c, m, A_(colr) * (.72 + .28 * g + .34 * (b - .5))[..., None], 0, .34); c.height += m * .0012 * (b - .5)
    s = scratches(c, seed + 4, 22, .02) * .6; solid(c, m * s, A_(colr) * 1.6 + .08, 0, .3); e = smooth(14, 60, c.edge) * .30 + (f - .5) * 1.1 + (g - .5) * .5; k = smooth(.40 - .24 * peel, .42 - .24 * peel, e) * m; ply(c, k); c.height -= k * .0015; c.albedo *= (1 - .45 * np.clip(k * (1 - k) * 4, 0, 1))[..., None]; return k


def ply(c, m, tone=1., axis=(4, 60, 4)):
    n = c.n(A_(axis, float), 4, 31, .6); r = .5 + .5 * np.sin(n * 34); solid(c, m, PLY * tone * (.62 + .30 * r + .3 * c.n(5, 3, 7))[..., None], 0, .15)


def grille_cloth(c, colr, x, y, seed=4):
    """salt-and-pepper speaker cloth, stained and pulled."""
    w = np.sin(x * 780) * np.sin(y * 780); q = np.sin((x + y) * 210) * np.sin((x - y) * 210); g = c.n(5, 4, seed, 1.1); f = c.n(38, 3, seed + 1); solid(c, c.ones, A_(colr) * (.80 + .16 * w + .22 * (q > .35) - .20 * (q < -.45) + .5 * (g - .5) + .2 * (f - .5))[..., None], 0, .12)
    st = smooth(.54, .72, c.n(3.2, 4, seed + 2, 1.6)); c.put(st * .75, A_(colr) * .34 + V3(.03, .012, .004), 0, .1); return st


def cone_paint(c, v0=.36, v1=.80, hot=1., rim=V3(.20, .20, .23), sur=1):
    """driver: bolted rim, rubber surround, ribbed paper that heats, dented dust cap. v0, v1: where paper starts and ends."""
    v = c.v; solid(c, c.ones, rim * (.8 + .5 * c.n(40, 3, 1)[..., None]), .25, .5); a = c.u * folds(c.s); wear(c, .35, STEEL, 5, (30, 120)); r0 = v0 * .52; bolt_ = smooth(.013, .010, np.hypot((np.mod(c.u * 8 + .5, 1) - .5) / 8 * c.s.metric_dims[0] * folds(c.s), (v - r0 * .72) * c.s.metric_dims[1])); solid(c, bolt_, STEEL * 1.3, .6, .6)
    s = smooth(r0 - .01, r0 + .01, v) * smooth(v0 + .008, v0 - .008, v); solid(c, s, V3(.05, .047, .055), 0, .55); (zone(c, s * smooth(.16, .10, np.abs(v - (r0 + v0) / 2) / (v0 - r0)), sur, .84) if sur is not None else None)
    p = smooth(v0 - .008, v0 + .008, v) * smooth(v1 + .006, v1 - .006, v); fib_ = c.n(V3(120, 120, 120), 3, 8); solid(c, p, V3(.150, .130, .128) * (.7 + .7 * fib_)[..., None], 0, .2); rb = ridge(v * 46); c.height += .0022 * p * rb; c.albedo *= (1 - .32 * p * (1 - rb))[..., None]
    solid(c, p * smooth(.60, .68, c.n(9, 4, 3, 1.2)) * .7, V3(.20, .11, .06), 0, .2); cap = smooth(v1 - .004, v1 + .004, v); solid(c, cap, V3(.60, .43, .20) * (.7 + .5 * c.n(18, 3, 4)[..., None]), .55, .7); heat(c, hot * p * smooth(v0 - .02, v1, v) ** .8 * (.80 + .35 * rb)); heat(c, .75 * hot * cap); dirt(c, .35)


def steel(c, tone=1., rust=.35, m=None, chrome=.55, seed=0): metal(c, STEEL * tone, m, sm=.6, rust=rust, seed=seed); c.metal *= chrome if m is None else 1 - (1 - chrome) * np.clip(m, 0, 1)
def lit(c, m, colr): neon(c, m, A_(colr)); c.metal *= 1 - np.clip(m, 0, 1)
def loop(c, n): return np.abs(np.mod(n, 1) - .5)


# ================================================================== SPEAKER STACK
LOWC, HIGHC, HEADC = V3(0, 1.13, 0), V3(.03, 2.70, -.02), V3(-.02, 3.735, -.03)
HIGHR, HEADR = euler(0, 2.6, -.9), euler(0, -5, .6)


def dents(rows):
    def f(P):
        for c, d, r in rows: P = P + A_(d) * np.exp(-(np.linalg.norm(P - A_(c), axis=-1) / r) ** 2)[..., None]
        return P
    return f


def cabinet(o, R, w, h, d, part, tag, lip=.075, deep=.40, bend=None, k=0, ts=1.):
    b = .014; z = d / 2; return Prism(o, R, w, h, [(-z, None), (-z, b), (-z + b, 0), (z - b, 0), (z, b), (z, lip - .012), (z - .012, lip), (z - deep, lip)] + ([(z - deep, None)] if k == 2 else []), part, tag, r=.035, seg=2, rows=2, bend=bend, k=k, fold=True, size=(w, h, d), ts=ts)


def driver(c, axis, r, depth, part, tag='cone', nu=22, k=0, ts=1.):
    p = [(0, r), (.028, r), (.042, r * .955), (.040, r * .885), (.016, r * .865), (.040, r * .80), (.018, r * .745), (-depth, r * .30), (-depth + .045 * r / .37, r * .22), (-depth + .075 * r / .37, r * .10), (-depth + .08 * r / .37, .001)]
    s = turned(c, axis, p, part, tag, nu=nu, fold=4, k=k, crease=50, ts=ts, face=axis); t = s.prof_t; s.data.update(v0=float(t[6]), v1=float(t[7]), pump=lambda U, V: smooth(t[5], t[6], V)); return s


def speaker_stack():
    S = []; lo, hi, hd = 'Low', 'High', 'Head'
    # ---- Low: dolly, one huge mouth
    S.append(slab((0, .255, 0), (1.90, .085, 1.02), lo, 'dolly', b=.010)); P0 = V3(.80, 0, .38)
    cs = [turned(P0 + V3(-.034, .098, -.02), RIGHT, [(0, .001), (0, .040), (.006, .098), (.062, .098), (.068, .040), (.068, .001)], lo, 'wheel', nu=10, fold=2, ts=.8),
          Prism(P0 + V3(0, .170, -.004), rot(RIGHT, -90), .092, .13, [(-.075, None), (-.075, 0), (.05, 0), (.05, None)], lo, 'fork', r=.02, taper=lambda z: (1 + 0 * z, .55 + .45 * smooth(-.075, .03, z)))]
    S += cs + flip(cs) + about(cs, lo, V3(.8, 0, .38), rot(UP, 38), (0, 0, -.80)) + about(flip(cs), lo, V3(-.8, 0, .38), rot(UP, -20), (0, 0, -.80))
    S.append(cabinet(LOWC, None, 1.96, 1.66, 1.04, lo, 'cab', deep=.15, k=0, bend=dents([((.98, 1.96, .52), (-.10, -.075, -.06), .16), ((-.98, .30, .52), (.06, .05, -.09), .17), ((-.98, 1.35, -.1), (.035, 0, 0), .30)])))
    S.append(Board(LOWC + V3(0, 0, .40), None, 1.812, 1.512, .640, lo, 'board', at=(0, -.02), n=24, k=0)); sub = driver(LOWC + V3(0, -.02, .398), FWD, .70, .245, lo, 'cone', nu=24, k=0, ts=.8); S.append(sub)
    tw = turned(LOWC + V3(.775, .615, .398), FWD, [(0, .092), (.018, .092), (.026, .078), (.006, .062), (.004, .046), (.036, .030), (.044, .001)], lo, 'tweeter', nu=14, fold=2, k=0); S += [tw] + flip([tw])
    face = lambda o, R, w, z, y0, sg, bow: lambda s, t: o + (np.stack(np.broadcast_arrays((A_(s, float) - .5) * w, y0 + sg * A_(t, float), z + bow(A_(s, float), A_(t, float))), -1)) @ R.T
    bw = lambda s, t: .020 * np.sin(PI * np.clip(s, 0, 1)) * t + .012 * np.sin(s * 19) * t
    S.append(rag(face(LOWC, I3, 1.80, .470, .750, -1, bw), teeth(8, .20, .40, 5, lambda s: .10 * np.sin(PI * s) - .02), lo, 'rag', nv=3, k=0))
    S.append(rag(face(LOWC, I3, 1.80, .468, -.750, 1, bw), teeth(7, .17, .34, 11, lambda s: .06 * np.sin(PI * s) - .03), lo, 'rag', nv=3, k=1))
    # ---- High: two eyes under torn, angry cloth
    hw = lambda P: HIGHC + A_(P, float) @ HIGHR.T; F = HIGHR[:, 2]
    S.append(cabinet(HIGHC, HIGHR, 1.84, 1.40, .96, hi, 'cab', deep=.15, k=1, bend=dents([(hw((-.92, .70, .48)), (.085, -.10, -.05), .17), (hw((.92, -.70, .48)), (-.05, .04, -.07), .15), (hw((.92, .1, -.2)), (-.03, 0, 0), .3)])))
    bd = Board(V3(.4215, 0, .36), None, .843, 1.252, .335, hi, 'board', at=(.0, .03), n=20, k=1, fold=False); eye = driver(V3(.4215, .03, .358), FWD, .378, .185, hi, 'cone', nu=18, k=1); b2 = [bd, eye]
    b2 = b2 + flip(b2); base = [bd, eye]; bd.__dict__.update(o=HIGHC + HIGHR @ bd.o, R=HIGHR); bd.data.update(o=bd.o, R=HIGHR); eye = driver(hw((.4215, .03, .358)), F, .378, .185, hi, 'cone', nu=18, k=1)
    mir = HIGHR @ FLIP @ HIGHR.T; S += [bd, eye] + about([bd, eye], hi, HIGHC, mir)
    brow = lambda s: .46 * np.exp(-(np.abs(s - .5) / .20) ** 1.5) - .015
    S.append(rag(face(HIGHC, HIGHR, 1.69, .425, .618, -1, bw), teeth(9, .16, .15, 23, brow), hi, 'rag', nv=3, k=2)); S.append(rag(face(HIGHC, HIGHR, 1.69, .423, -.618, 1, bw), teeth(8, .10, .17, 31, lambda s: .05 * np.cos(4 * PI * s)), hi, 'rag', nv=2, k=3))
    # steel corners, handles
    cr = slab(LOWC + V3(.98 - .078, .83 - .078, .52 - .078), (.172, .172, .172), lo, 'corner', b=.022); hf = lambda S, sx, sy, sz, part, M, t: inst(S, part, M @ np.diag([sx, sy, sz]) * 1., t)
    c0 = Inst(cr, lo, None, -LOWC); S.append(cr)
    for sx in (1, -1):
        for sy in (1, -1):
            for sz in (1, -1):
                g = np.diag([float(sx), sy, sz])
                if (sx, sy, sz) != (1, 1, 1): S.append(Inst(c0, lo, g, LOWC + (V3(-.055, -.045, -.05) * 0)))
                S.append(Inst(c0, hi, HIGHR @ g, HIGHC + HIGHR @ (V3(.92 - .98, .70 - .83, .48 - .52) * (sx, sy, sz))))
    hn = [slab((.985, .72, -.02), (.020, .20, .42), lo, 'hplate', b=.006), tube(polyline([(.985, .72, -.17), (1.028, .72, -.12), (1.028, .72, .08), (.985, .72, .13)], 1), A=.016, ref=(1, 0, 0), nu=6, nv=5, part=lo, tag='hbar')]
    S += hn + flip(hn); h2 = inst(hn, hi, HIGHR, HIGHC + HIGHR @ V3(-.062, -.72 - .40, 0)); S += h2 + about(h2, hi, HIGHC, mir)
    # ---- Head: caged valves, knobs, two horns, a crown of spikes
    hq = lambda P: HEADC + A_(P, float) @ HEADR.T; pt = lambda S: inst(S, hd, HEADR, HEADC)
    S.append(cabinet(HEADC, HEADR, 1.30, .56, .62, hd, 'cab', lip=.045, deep=.42, k=2, ts=1.15))
    H = [slab((0, -.170, .235), (1.215, .180, .13), hd, 'panel', b=.012, ts=1.3), slab((0, -.070, .0), (1.20, .022, .34), hd, 'shelf', b=.004)]
    for k in range(7): H.append(turned(V3(-.48 + .16 * k, -.06, .045 - .02 * (k % 2)), UP, [(0, .040), (.045, .042), (.052, .036), (.085, .052), (.190, .054), (.232, .030), (.258, .001)], hd, 'valve', nu=7, k=0) if k == 0 else Inst(H[2], hd, None, (.16 * k, 0, -.02 * (k % 2))))
    kn = turned(V3(-.53, -.170, .298), FWD, [(0, .036), (.014, .034), (.018, .026), (.054, .022), (.054, .001)], hd, 'knob', nu=6, ts=1.2)
    H += [kn] + [Inst(kn, hd, None, (x, 0, 0)) for x in (.105, .21, .315, .745, .85, .955, 1.06)]
    for k in range(9): H.append(rod((-.52 + .13 * k, -.075, .285), (-.52 + .13 * k + .02 * np.sin(k * 5), .245, .285), .0085, hd, 'guard', nu=4, nv=1) if k == 0 else Inst([h for h in H if h.tag == 'guard'][0], hd, rot(FWD, 3 * np.sin(k * 2.2)), (.13 * k, 0, .012 * (k == 4))))
    H.append(tube(polyline([(-.30, .27, -.02), (-.27, .37, -.02), (.27, .37, -.02), (.30, .27, -.02)], 1), A=.020, Bp=.030, ref=(0, 0, 1), nu=6, nv=5, part=hd, tag='hbar'))
    hr = nrm3(V3(.40, .22, 1)); hc = V3(.82, .03, -.10); hn = [turned(hc, hr, [(-.20, .001), (-.20, .062), (-.06, .066), (-.04, .030), (.12, .052), (.28, .120), (.38, .226), (.394, .228), (.380, .208), (.26, .096), (.10, .030), (.10, .001)], hd, 'horn', nu=18, fold=2, ts=1.1), slab((.70, -.02, -.12), (.16, .05, .09), hd, 'fork', b=.006)]
    H += hn + flip(hn)
    for k, (x, a, L) in enumerate(((-.55, -34, .20), (-.37, -20, .235), (-.19, -9, .26), (0, 0, .28), (.19, 9, .26), (.37, 20, .235), (.55, 34, .20))): H.append(spike((x, .275, .17), (np.sin(np.radians(a)), np.cos(np.radians(a)), .12), L, .046, hd, 'spike', nu=6, nv=1))
    for q in H: q.__dict__.setdefault('_raw', 1)
    raw = [h for h in H if not isinstance(h, Inst)]
    for h in raw: place(h, HEADR, HEADC)
    S += raw + [Inst(h.src, hd, HEADR @ h.M @ HEADR.T, HEADC + HEADR @ h.t - HEADR @ h.M @ HEADR.T @ HEADC) for h in H if isinstance(h, Inst)]
    # cables
    S.append(wire([hq((.40, -.10, -.32)), hq((.42, -.25, -.44)), hw((.55, .30, -.60)), hw((.35, -.10, -.56)), hw((.30, -.25, -.49))], .017, hi, 'cable', nv=12, k=0)); S.append(wire([hw((.25, -.30, -.49)), hw((.20, -.60, -.64)), LOWC + V3(-.10, .45, -.66), LOWC + V3(-.32, .10, -.60), LOWC + V3(-.30, -.05, -.53)], .017, lo, 'cable', nv=12, k=1))
    S.append(wire([hq((-.60, .05, -.32)), hq((-.86, -.10, -.36)), HIGHC + V3(-1.00, -.10, .10), HIGHC + V3(-.99, -.50, .30), LOWC + V3(-1.03, .95, .05), LOWC + V3(-1.02, .35, -.30), LOWC + V3(-.99, .20, -.40)], .015, hi, 'cable', nv=16, k=2))
    # ---- flying pieces round their own middle
    q = .30 / .378; S += [Inst(eye, 'Cone', HIGHR.T * q, V3(0, 0, .045) - HIGHR.T @ hw((.4215, .03, .358)) * q)]
    S.append(turned((0, 0, .046), -FWD, [(0, .292), (.03, .285), (.115, .165), (.120, .098), (.175, .098), (.185, .088), (.185, .001)], 'Cone', 'basket', nu=14, fold=2))
    pk = lambda s, t: np.stack(np.broadcast_arrays((A_(s, float) - .5) * .34, A_(t, float) * 1.12 - .56, .030 * np.sin(PI * A_(t, float)) + .02 * (A_(s, float) - .5)), -1)
    pl = Sheet(pk, .013, 'Plank', 'plank', t0=lambda s: np.interp(s, [0, .13, .22, .38, .5, .63, .78, .9, 1], [.10, .02, .14, .0, .12, .04, .17, .05, .15]), t1=lambda s: np.interp(s, [0, .12, .25, .36, .52, .66, .75, .88, 1], [.92, .80, .97, .84, 1., .78, .95, .86, .99]), cluster=0., pu=50, pv=50, nv=3, nu=16, data=dict(outward=False, two=True, crease=40)); xs = np.r_[0, .12, .22, .37, .51, .64, .765, .89, 1]; pl.u_lines = np.unique(np.r_[xs / 2, 1 - xs / 2]); S.append(pl)
    fr = [(-.42, -.30, .02), (-.44, .24, -.05), (-.30, .33, .03), (.10, .27, .10), (.40, .34, .0), (.46, .05, -.10), (.38, -.31, .02), (-.05, -.27, -.07), (-.42, -.30, .02)]
    S.append(tube(polyline(fr[:-1], 0) if 0 else (lambda t, f=polyline(fr, 1): f(np.mod(t, 1))), A=.018, ring=True, ref=(0, 0, 1), nu=4, nv=14, part='Grille', tag='frame'))
    mesh = lambda s, t: np.stack(np.broadcast_arrays((A_(s, float) - .5) * .82, .28 - A_(t, float) * .56, .05 * np.sin(A_(s, float) * 7 + 1) * (.4 + A_(t, float)) - .02), -1); S.append(rag(mesh, teeth(6, .42, .55, 3), 'Grille', 'rag', nv=3, k=4))
    S.append(rod((-.43, .02, -.01), (.44, -.02, -.03), .010, 'Grille', 'guard', nu=4, nv=1))
    # ---- Wreck: the bottom of the big box, burst open
    w = 'Wreck'; S.append(Prism((0, .22, 0), rot(RIGHT, -90) @ rot(FWD, 0), 1.90, 1.04, [(-.10, None), (-.10, .01), (-.09, 0), (.07, 0), (.075, .012), (.06, .05), (-.03, .055), (-.03, None)], w, 'tray', r=.03, seg=1, rows=2, bend=dents([((.95, .2, .5), (-.14, .06, -.10), .28), ((-.95, .2, -.4), (.08, -.05, .05), .3)])))
    def wall(a, b, hem, k, lean): a, b = A_(a, float), A_(b, float); n = nrm3(np.cross(b - a, UP)); return rag(lambda s, t: a + (b - a) * A_(s, float)[..., None] + UP * A_(t, float)[..., None] + n * (lean * A_(t, float) ** 2)[..., None], hem, w, 'shard', nv=2, h=.012, k=k, crease=40)
    S.append(wall((-.90, .24, -.47), (.90, .24, -.47), teeth(6, .24, .42, 41, lambda s: .18 * (1 - s)), 0, .22)); S.append(wall((-.92, .24, .46), (-.92, .24, -.45), teeth(4, .20, .36, 43, lambda s: .20 * s), 1, .18)); S.append(wall((.90, .24, -.45), (.88, .24, .40), teeth(4, .10, .30, 47, lambda s: .12 * (1 - s)), 2, .25))
    S.append(Inst(sub, w, euler(-55, 12, 0) * .94, V3(.16, .545, -.02) - euler(-55, 12, 0) * .94 @ (LOWC + V3(0, -.02, .398)))); M = euler(-28, -34, 12); S.append(Inst(eye, w, M @ HIGHR.T * .9, V3(-.60, .46, .20) - M @ HIGHR.T * .9 @ hw((.4215, .03, .358)))); S += inst([s for s in S if s.part == 'Cone' and s.tag == 'basket'], w, M * 1.02, V3(-.60, .46, .20))
    for k, (e, t) in enumerate(((euler(68, 24, 34), (-.52, .33, .52)), (euler(12, -65, 62), (.30, .50, -.30)))): S.append(Inst(pl, w, e, t))
    for k, p in enumerate((((-.5, .3, -.2), (-.62, .85, -.05), (-.30, .98, .15), (-.18, .70, .22)), ((.3, .3, -.1), (.42, .80, .1), (.75, .82, .22), (.70, .45, .42)), ((.35, .25, .3), (.20, .5, .62), (.42, .20, .80), (.70, .03, .74)), ((.60, .3, 0), (.95, .60, .05), (1.02, .20, .22), (.98, .03, .45)))): S.append(wire(p, .012, w, 'cable', nv=8, nu=4, k=3 + k % 2))
    S += inst(cs, w)
    return S


def place(s, R, t):
    """turn and move a raw surface before anything else uses it."""
    if isinstance(s, (Prism, Board)): s.o = A_(t) + R @ s.o; s.R = R @ s.R; s.data.update(o=s.o, R=s.R); return
    call = type(s).__call__
    class Placed(type(s)):
        def __call__(q, u, v): return call(q, u, v) @ R.T + t
    s.__class__ = Placed; s.data.setdefault('o', A_(t)); s.data.setdefault('R', R)


def paint_stack(c):
    t, k = c.tag, c.data.get('k', 0); black = V3(.110, .102, .124)
    if t == 'cab':
        w, h, d = c.data['size']; x, y, z = c.L[..., 0], c.L[..., 1], c.L[..., 2]; W, H, D = w / 2, h / 2, d / 2; lip = .045 if k == 2 else .075; front = z > D - .016; back = z < -D + .016; inside = (np.abs(x) < W - lip + .004) & (np.abs(y) < H - lip + .004) & ~back; side = (np.abs(x) > W - .05) & ~front & ~back & ~inside; top = ~side & ~front & ~back & ~inside
        worn = tolex(c, c.ones, black, peel=.42 if k < 2 else .3); sg = np.sign(x); u = z * sg
        if k < 2:            # sides: slash of colour with runs, stencilled skull
            yy = y - (.10 if k == 0 else .02); band_ = smooth(.0, .012, u * .55 + yy + .34) * smooth(.012, .0, u * .55 + yy - .30); run = drips(c, u, u * .55 + yy + .34, 0, 3 + k, .045, .55); m = side * np.maximum(band_, run) * (1 - worn) * smooth(.30, .40, c.n(30, 4, 8, .6) + .2); zone(c, m, 0, .86, .45)
            sk = side * skull(u + .02, yy - .02, .33 if k == 0 else .29, .003, True) * (1 - worn); sk = spray(c, sk, .8); zone(c, sk, 1, .94, .4); zone(c, side * (1 - worn) * .35 * spray(c, np.exp(-(np.hypot(u + .02, yy - .02) / .46) ** 6) * (1 - skull(u + .02, yy - .02, .33, .02, True)), .6, 9) * 0, 1, .9)
            for q in ((-D + .06), (D - .10)): riv(c, y + 1, z - q, .16, .009, side * 1., STEEL)
            tape(c, side * rect(*turn2(u - .26, y + H * .62, 24), .15, .030, .002) + side * rect(*turn2(u + .28, y - H * .70, -40), .11, .028, .002)); solid(c, side * bolt(u + .33, y + H * .60, .10), V3(.92, .74, .10), 0, .5)
        else: m = side * smooth(.0, .01, y + .06) * smooth(.01, 0, y - .12); zone(c, m * (1 - worn), 0, .86); zone(c, side * (1 - worn) * ring(z, y - .03, .085, .012), 1, .94)
        zone(c, top * (y > 0) * (np.abs(np.mod(x + z, .36) - .18) < .09) * (np.abs(z) < .16) * (1 - worn) * (k == 1), 0, .82)
        fl = front * 1.; solid(c, fl * (1 - worn * .6), black * .8, 0, .6); e = np.minimum(W - np.abs(x), H - np.abs(y)); zone(c, front * smooth(.007, .005, np.abs(e - lip * .55)) * smooth(.30, .36, c.n(18, 4, 21)), 1, .94)
        solid(c, inside * 1., V3(.062, .056, .068), 0, .2); heat(c, inside * (z < D - .30) * .22)
        # back: ply panel, vents that heat, jack plate, big hand-painted arrow bolt
        ply(c, back * smooth(.03, .034, e), .92); solid(c, back * .45 * smooth(.42, .6, c.n(4, 4, 12, .8)), black, 0, .2); riv(c, x + 2, np.minimum(np.abs(np.abs(y) - H + .055), 1), .19, .010, back * 1., STEEL); vy = y - H * .52; vent = back * rect(x, vy, W * .62, H * .24, .003); slot = vent * smooth(.30, .24, loop(c, vy / .062)) * (np.abs(np.mod(x, W * .42) - W * .21) < W * .19); solid(c, slot, V3(.02, .012, .012), 0, .1, h=-.006); heat(c, slot * 1.)
        jp = back * rect(x + W * .20, y + H * .16, .26, .13); solid(c, jp, V3(.13, .13, .145), .4, .5); r = np.hypot(np.mod(x + W * .20 + .05, .10) - .05, y + H * .16); solid(c, jp * (r < .026), CHROME, .8, .8); solid(c, jp * (r < .015), V3(.01, .01, .01)); b = back * bolt(x - W * .52, y + H * .42, .26 if k < 2 else .10, .003); zone(c, spray(c, b, .8), 0, .9); wear(c, .16, V3(.12, .11, .12), 6, (60, 220)); dirt(c, .55, 61); grime(c, .5 if k == 0 else .25, 77, low=1. if k == 0 else 0.)
    elif t == 'board':
        x, y = c.L[..., 0], c.L[..., 1]; tolex(c, c.ones, V3(.088, .081, .097), peel=.1)
        if k == 0: r = np.hypot(np.abs(x) - .775, y + .600); solid(c, disk(np.abs(x) - .775, y + .600, .085), V3(.012, .01, .01), 0, .1); heat(c, .8 * disk(np.abs(x) - .775, y + .600, .085)); steel(c, .9, .4, ring(np.abs(x) - .775, y + .600, .094, .010)); zone(c, ring(x, y + .02, .735, .010) * smooth(.4, .5, c.n(12, 4, 5)), 1, .9)
        else: n = poly2(-x - .4215 + .843, y, [(.0, -.20), (.0, -.50), (.17, -.56), (.075, -.33)], .003); n = poly2(x + .4215, y, [(.025, -.22), (.025, -.44), (.19, -.56), (.10, -.34)], .003); solid(c, n, V3(.012, .01, .01), 0, .1, h=-.006); heat(c, n * .95); zone(c, ring(x, y - .03, .400, .008) * smooth(.4, .5, c.n(12, 4, 5)), 1, .9)
        riv(c, c.L[..., 0] + 2, np.abs(np.abs(y) - (.72 if k == 0 else .595)), .2, .010, 1., STEEL); dirt(c, .5)
    elif t == 'cone': cone_paint(c, c.data['v0'], c.data['v1'], sur=1 if k else 0)
    elif t == 'tweeter': steel(c, 1., .3); v = c.v; solid(c, (v > .45), V3(.05, .045, .05), 0, .3); solid(c, v > .70, V3(.70, .50, .22), .6, .7); heat(c, smooth(.45, .75, v)); dirt(c, .3)
    elif t == 'basket': v = c.v; steel(c, .55, .5); a = loop(c, c.u * 6); win = smooth(.34, .30, a) * smooth(.12, .16, v) * smooth(.46, .42, v); solid(c, win, V3(.03, .025, .025), 0, .1); heat(c, win * .8); mg = v > .52; solid(c, mg * 1., V3(.10, .10, .115), .2, .5); zone(c, mg * (np.abs(v - .68) < .035), 0, .85); wear(c, .5); dirt(c, .5)
    elif t == 'rag':
        x, y = c.P[..., 0], c.P[..., 1]; st = grille_cloth(c, V3(.84, .78, .64), x, y, 4 + k); e = c.v01; fr = smooth(.74, 1., e + .22 * (c.n(30, 3, 77) - .5)); c.albedo *= (1 - .45 * fr)[..., None]; thr = smooth(.35, .7, np.sin(x * 900 + 3 * c.n(20, 2, 3)) * .5 + .5) * smooth(.90, .97, e); c.put(thr, c.albedo * 1.8 + .06); d = c.v01 * c.T
        solid(c, smooth(.030, .024, np.abs(c.T - .012)) * (k < 4), V3(.10, .09, .10), 0, .4); q = smooth(.006, .003, np.abs(np.mod(x, .07) - .035)) * smooth(.012, .010, np.abs(c.T - .022)); solid(c, q * (k < 4), STEEL * 1.5, .6, .6)
        heat(c, .28 * smooth(.2, 1., e) * (k < 3)); dirt(c, .6)
    elif t == 'corner': steel(c, 1.15, .45, chrome=.6); q = np.abs(c.L); a = np.sort(q, -1); m = np.hypot(a[..., 0] - .045, a[..., 1] - .045); solid(c, smooth(.012, .010, m), V3(.22, .20, .2), .5, .5); c.height += smooth(.012, .004, m) * .003; wear(c, .5, STEEL * 1.6, 4, (15, 60)); dirt(c, .5)
    elif t in ('dolly', 'fork', 'tray'):
        if t == 'tray': tolex(c, c.ones, black, peel=.75); ply(c, smooth(.0, .02, c.L[..., 2] - .055) + smooth(.955, .95, np.abs(c.L[..., 0]) + .06) * (c.L[..., 2] > -.05) * 1., .8); grime(c, .6, 5)
        else: hz = stripes(c.x + c.y + c.z, .20, .5, .02); solid(c, c.ones, INK, 0, .4); zone(c, hz * (t == 'dolly'), 0, .86); wear(c, .6, STEEL * .8); steel(c, .7, .5, c.ones * (t == 'fork')); dirt(c, .6)
    elif t == 'wheel': v = c.v; solid(c, c.ones, V3(.055, .052, .058) * (.7 + .6 * c.n(40, 3, 2)[..., None]), 0, .35); steel(c, .9, .5, smooth(.40, .36, np.hypot(c.P[..., 1] - .098, c.P[..., 2] - .36) / .15)); c.height += .002 * ridge(c.u * 14) * (np.hypot(c.P[..., 1] - .098, c.P[..., 2] - .36) > .09); dirt(c, .7)
    elif t in ('hplate', 'hbar', 'guard', 'shelf', 'frame'): solid(c, c.ones, INK * 1.4, 0, .45); wear(c, .8 if t in ('hbar', 'guard', 'frame') else .4, STEEL, 3, (10, 60)); (heat(c, .5 * smooth(.35, 1, c.v) * (t == 'guard')) if t == 'guard' else None); dirt(c, .4)
    elif t == 'panel':
        x, y, z = c.L[..., 0], c.L[..., 1], c.L[..., 2]; f = z > .055; br = c.n(V3(220, 6, 6), 2, 1); solid(c, c.ones, V3(.70, .52, .24) * (.55 + .55 * br)[..., None], .55, .6); d = np.minimum(.6075 - np.abs(x), .09 - np.abs(y)); solid(c, f * smooth(.012, .009, d) + ~f, INK, 0, .5)
        kx = np.minimum(np.abs(np.mod(x + .53 + .0525, .105) - .0525) + 9 * (x > -.16), np.abs(np.mod(x - .215 + .0525, .105) - .0525) + 9 * (x < .16)); a = np.arctan2(y, kx); solid(c, f * smooth(.004, .002, np.abs(np.hypot(kx, y) - .050)) * (loop(c, a / (2 * PI) * 22) < .2) * (y > -.035), INK, 0, .4)
        xx = np.abs(x) - .074; solid(c, f * rect(xx, y, .066, .068), INK, 0, .5); vu = f * rect(xx, y, .058, .058); lit(c, vu, V3(1., .78, .38)); r = np.hypot(xx, y + .046); a2 = np.arctan2(xx, y + .046); fan = np.abs(a2) < .75; solid(c, vu * smooth(.0045, .003, np.abs(r - .078)) * fan, INK); solid(c, vu * (np.abs(r - .086) < .008) * fan * (loop(c, a2 / .25) > .42), INK); solid(c, vu * smooth(.0045, .003, np.abs(a2 - .38) * r) * (r < .092), V3(.75, .04, .05)); solid(c, vu * disk(xx, y + .046, .017), INK); c.neon *= 1 - vu * disk(xx, y + .046, .017); wear(c, .25, V3(.2, .16, .12)); dirt(c, .45)
    elif t == 'valve': v = c.v; solid(c, c.ones, V3(.80, .40, .20) * (.7 + .4 * c.n(30, 3, 2)[..., None]), 0, .9); solid(c, v < .30, INK * 1.3, 0, .5); gl = smooth(.32, .42, v) * smooth(1., .86, v); core = np.exp(-((v - .56) / .13) ** 2); solid(c, gl, V3(.42, .13, .06)[None, None] * (1 - core[..., None]) + V3(1., .66, .26) * core[..., None], 0, .9); neon(c, gl * (.25 + .6 * core)); g = smooth(.16, .08, loop(c, c.u * 4)); solid(c, gl * g * .8, V3(.25, .12, .08)); c.neon *= 1 - .7 * g * gl; heat(c, gl * (.75 + .45 * (1 - g))); solid(c, v > .90, CHROME * .7, .7, .8)
    elif t == 'knob': solid(c, c.ones, INK, 0, .6); solid(c, (c.v > .25) * (c.v < .45), CHROME, .7, .8); solid(c, smooth(.05, .03, np.abs(np.mod(c.u + .25, 1) - .5)) * (c.v > .40), IVORY); dirt(c, .3)
    elif t == 'horn': v = c.v; solid(c, c.ones, V3(.11, .105, .125) * (.7 + .5 * c.n(14, 4, 2)[..., None]), .1, .5); zone(c, smooth(.47, .48, v) * smooth(.60, .59, v), 0, .88); zone(c, smooth(.585, .59, v) * smooth(.625, .62, v), 1, .95); inn = v > .625; solid(c, inn, V3(.10, .07, .07), 0, .35); heat(c, inn * smooth(.62, .92, v)); wear(c, .5); dirt(c, .5)
    elif t == 'spike': steel(c, 1.3, .2, chrome=.85); solid(c, smooth(.25, .2, c.v), INK, 0, .4); heat(c, .5 * smooth(.6, 1, c.v))
    elif t == 'cable':
        solid(c, c.ones, [V3(.055, .052, .06), V3(.055, .052, .06), V3(.42, .05, .07), V3(.42, .05, .07), V3(.70, .55, .12)][k], 0, .5); c.height += .001 * ridge(c.vv / .02); tape(c, smooth(.05, .04, loop(c, c.v * 3)) * (k < 3)); (solid(c, smooth(.96, .97, c.v) + smooth(.04, .03, c.v), V3(.62, .38, .20), .7, .7) if k > 2 else None); dirt(c, .4)
    elif t in ('plank', 'shard'):
        n = c.front if t == 'plank' else c.ones > 0; tolex(c, 1. * n, black, peel=.6); zone(c, n * smooth(.02, .0, np.abs(c.P[..., 1] * .8 + c.P[..., 0] + c.P[..., 2] - .1) - .13), 0, .84); ply(c, 1. * ~n if t == 'plank' else 0 * c.u, 1.05, (30, 3, 30)); e = np.minimum(c.v01, 1 - c.v01) if t == 'plank' else 1 - c.v01; ply(c, smooth(.13, .05, e + .10 * (c.n(V3(60, 5, 60), 3, 4) - .5)), 1.25, (40, 3, 40)); dirt(c, .45)


# ================================================================== HOVERBIKES (both sit on R25BikePresentation's root: y=0 is the vehicle root, .55 m over the road)
GRIPS = ((-.3825, .55, .55), (.3825, .55, .55))


def loftz(st, part, tag, ex=2.4, nu=18, cap=.02, capfrac=.05, fold=True, arc=False, **data):
    """body along z through stations (z, half width, bottom y, top y); the left side mirrors the right one's texels."""
    st = A_(st, float); z = st[:, 0]; t = np.abs(z - z[0]) / abs(z[-1] - z[0]); t = np.r_[0, np.cumsum(np.hypot(np.diff(z), np.abs(np.diff(st[:, 1:], axis=0)).max(1)))] if arc else t; t = t / t[-1]; mid = (st[:, 2] + st[:, 3]) / 2; hh = (st[:, 3] - st[:, 2]) / 2; f = lambda a: (lambda q: np.interp(q, t, a))
    s = Sweep(lambda q: np.stack([0 * A_(q, float), np.interp(q, t, mid), np.interp(q, t, z)], -1), K.axis_frame(FWD * np.sign(z[-1] - z[0]), RIGHT), f(st[:, 1]), f(hh), ex=const(ex), cap=(cap, cap), capfrac=(capfrac, capfrac), theta0=-PI / 2, nu=nu, nv=len(st), part=part, tag=tag, data=dict(data))
    s.v_lines = np.unique(np.r_[0, capfrac / 2, capfrac + t * (1 - 2 * capfrac), 1 - capfrac / 2, 1]); return folded(s, 2) if fold else s


def aim(a, b):
    """rotation that turns direction a into b."""
    a, b = nrm3(A_(a, float)), nrm3(A_(b, float)); v = np.cross(a, b); n = np.linalg.norm(v); return I3 if n < 1e-9 else rot(v / n, np.degrees(np.arctan2(n, a @ b)))


def links(curve, nrmf, n, L, w, r, part, tag='chain'):
    """chain of copies of one link: every other link turned on its side."""
    def ring_(q): a = 2 * PI * A_(q, float)[..., None]; c, s = np.cos(a), np.sin(a); return V3(1, 0, 0) * L / 2 * np.sign(c) * np.abs(c) ** .75 + V3(0, 1, 0) * w / 2 * np.sign(s) * np.abs(s) ** .75
    one = tube(ring_, A=r, ring=True, ref=(0, 0, 1), nu=4, nv=6, part=part, tag=tag, data=dict(ts=1.2)); out = []; t = (np.arange(n) + .5) / n
    for k in range(n):
        c = curve(t[k]); T = nrm3(curve(min(1, t[k] + 1e-3)) - curve(max(0, t[k] - 1e-3))); N = nrm3(nrmf(t[k])); N = nrm3(N - T * (N @ T)); B_ = np.cross(T, N); side = B_ if k % 2 == 0 else nrm3(N * .8 + B_ * .6); M = np.stack([T, side, np.cross(T, side)], 1); out.append((M, c))
    place(one, *out[0]); M0, c0 = out[0]; return [one] + [Inst(one, part, M @ M0.T, c - M @ M0.T @ c0) for M, c in out[1:]]


def tire(o, r, h, part, nu=20, **data):
    """an old tire lying flat with a turbine in the hub: the hover unit of both bikes."""
    lug = lambda th, t: .055 * r * np.where(np.abs(np.mod(th / (2 * PI) * nu / 2, 1) - .5) < .25, 1, -1) * smooth(.30, .36, t) * smooth(.70, .64, t)
    s = lathe(o, UP, [(h * .42, r * .60), (h * .50, r * .80), (h * .30, r), (-h * .30, r), (-h * .50, r * .80), (-h * .42, r * .60)], part, 'tire', nu=nu, data=dict(dict(crease=30, face=None, r=r, h=h, mid=A_(o, float)), **data)); s.mod = lug; s.u_lines = np.linspace(0, 1, nu + 1); s.fold_n = 2
    hub = lambda sg: turned(A_(o, float), UP * sg, [(h * .42, r * .62), (h * .30, r * .56), (h * .30, r * .30), (h * .52, r * .24), (h * .56, .001)], part, 'hub', nu=10, fold=2, k=sg, r=r, h=h, mid=A_(o, float), **{k: v for k, v in data.items() if k == 'ts'}); return [s, hub(1), hub(-1)]


BC = V3(0, -.115, -.90)          # rear hover unit
STEER_P, STEER_A = V3(0, .40, .62), nrm3(V3(0, .743, -.669))


def riot_bike():
    S = []; b, f = 'Body', 'Fork'; R = []
    # tank, seat, fender
    tank = loftz([(.01, .085, .20, .36), (.08, .150, .185, .43), (.20, .205, .19, .495), (.36, .215, .20, .53), (.50, .180, .23, .525), (.585, .100, .30, .49)], b, 'tank', ex=2.7, nu=18, cap=.02); S.append(tank)
    S.append(turned((0, .515, .36), (0, 1, -.08), [(0, .050), (.022, .050), (.030, .040), (.034, .001)], b, 'cap', nu=8))
    S.append(loftz([(.05, .075, .17, .285), (-.07, .115, .15, .285), (-.20, .172, .14, .275), (-.36, .188, .14, .285), (-.47, .180, .16, .345), (-.56, .120, .22, .405)], b, 'seat', ex=2.8, nu=16, cap=.02))
    fp = polyline([(0, .29, -.44), (0, .32, -.62), (0, .31, -.88), (0, .17, -1.17), (0, -.07, -1.34)], 3)
    def fend(s, t): c = fp(np.clip(A_(t, float), 0, 1)); T = fp(np.clip(A_(t, float) + 1e-3, 0, 1)) - fp(np.clip(A_(t, float) - 1e-3, 0, 1)); n = nrm3(np.stack([0 * T[..., 0], -T[..., 2], T[..., 1]], -1)); a = (A_(s, float) - .5) * 2.3; w = .205 - .035 * A_(t, float); return c + RIGHT * (w * np.sin(a) / np.sin(1.15))[..., None] - n * (.24 * (1 - np.cos(a)) * .8)[..., None]
    fs = Sheet(fend, .008, b, 'fender', nu=16, nv=8, cluster=0., pu=60, pv=60, data=dict(outward=False)); fs.flip = 1 if (fs(A_(.25), A_(.3)) - fs(A_(.75), A_(.3)))[1] > 0 else -1; S.append(fs)
    S.append(slab((0, .115, -1.262), (.19, .060, .036), b, 'tail', R=euler(-40), b=.010, ts=1.2))
    # frame and engine: a V of two finned pots between the knees
    R.append(wire([(.055, .40, .60), (.115, .06, .56), (.150, -.20, .42), (.155, -.25, .10), (.150, -.22, -.38), (.125, .06, -.56), (.08, .26, -.50)], .0235, b, 'frame', nv=11, nu=6, it=2, ref=(1, 0, 0)))
    S.append(rod((0, .47, .555), (0, .30, .71), .048, b, 'frame', nu=10, nv=2, k=1)); S.append(slab((0, -.145, .03), (.27, .20, .46), b, 'crank', b=.030, ts=1.1))
    for sg, z in ((1, .17), (-1, -.10)):
        fins = [(-.115, None), (-.115, .0)]
        for k in range(5): y = -.105 + .040 * k; fins += [(y, 0), (y + .018, 0), (y + .018, .020), (y + .038, .020)]
        fins += [(.098, .02), (.098, 0), (.140, .0), (.150, .025), (.150, None)]; S.append(Prism((0, .055, z), euler(-90 + sg * 20), .245, .185, fins, b, 'pot', r=.028, k=sg, ts=1.1))
    R.append(turned((.135, -.135, .03), RIGHT, [(0, .118), (.028, .118), (.040, .104), (.040, .078), (.030, .070), (.034, .040), (.048, .028), (.050, .001)], b, 'cover', nu=14, ts=1.2))
    R.append(turned((.118, .060, .035), RIGHT, [(0, .060), (.055, .060), (.072, .046), (.074, .001)], b, 'filter', nu=12, fold=2))
    R.append(slab((.166, .045, -.44), (.024, .235, .30), b, 'plate', R=euler(0, -6, 0) , b=.008, r=.02)); R.append(rod((.125, -.238, .19), (.355, -.295, .19), .019, b, 'peg', nu=6, nv=1))
    # four stacks
    tip = [(-.15, .046), (-.14, .062), (0, .068), (.004, .056), (-.10, .046), (-.10, .001)]; ends = []
    for k, pts in enumerate(([(.115, .10, .16), (.215, .02, .10), (.225, -.09, -.16), (.215, -.10, -.55), (.205, .14, -.80), (.225, .84, -1.02)], [(.115, .10, -.12), (.205, -.02, -.20), (.300, -.16, -.40), (.350, -.10, -.72), (.385, .20, -.93), (.455, .70, -1.14)])):
        R.append(tube(polyline(pts, 2), A=interp([0, .6, 1], [.036, .040, .050]), ref=(1, 0, 0), nu=8, nv=8, part=b, tag='pipe', data=dict(k=k), capfrac=(.02, .02))); e, d = V3(*pts[-1]), nrm3(V3(*pts[-1]) - V3(*pts[-2])); ends.append((e, d))
    t0 = turned(ends[0][0] + ends[0][1] * .10, ends[0][1], tip, b, 'tip', nu=12, fold=2, ts=1.2); R += [t0, Inst(t0, b, aim(ends[0][1], ends[1][1]), ends[1][0] + ends[1][1] * .10 - aim(ends[0][1], ends[1][1]) @ (ends[0][0] + ends[0][1] * .10))]
    R.append(rod((.19, .22, -.74), (.43, .42, -1.02), .014, b, 'frame', nu=5, nv=1, k=2)); S.append(rod((-.215, .52, -.915), (.215, .52, -.915), .016, b, 'frame', nu=6, nv=1, k=3))
    # rear hover unit and the arms of the front pods
    big = tire(BC, .285, .20, b, nu=20); S += big; R.append(wire([(.135, -.20, -.30), (.19, -.10, -.52), (.13, .035, -.88)], .030, b, 'frame', nv=5, nu=6, it=1, ref=(1, 0, 0), k=4)); S.append(slab((0, .035, -.90), (.30, .05, .11), b, 'crank', b=.012, k=1, ts=.8))
    PC = V3(.425, -.13, .80); q = .175 / .285
    for a, e in (((.12, .02, .565), PC + (0, .075, -.03)), ((.14, -.20, .42), PC + (-.02, .055, -.05))): R.append(rod(a, e, .020, b, 'frame', nu=6, nv=1, k=5))
    pod = [Inst(s, 'PodR', I3 * q, PC - q * BC) for s in big]; pod += [turned(PC + UP * .058, UP, [(0, .046), (.028, .046), (.040, .034), (.042, .001)], 'PodR', 'cover', nu=10, k=1), rod(PC + V3(0, .035, .150), PC + V3(0, .01, .285), .001, 'PodR', 'horn', nu=6, nv=1)]
    pod[-1] = spike(PC + V3(.0, .01, .155), (.10, .12, 1), .15, .030, 'PodR', 'spike', nu=6, nv=1); pod.append(Inst(pod[-1], 'PodR', rot(UP, 48), PC - rot(UP, 48) @ PC)); S += pod + [Inst(p, 'PodL', FLIP) for p in pod]
    # chain round the tank
    def wrap(t): t = A_(t, float); return tank(np.mod(.08 + 2.15 * t, 1), .20 + .60 * t)
    cv = lambda t: wrap(t) + nrm3(wrap(t) - V3(0, .35, float(wrap(t)[2]))) * .010; S += links(cv, lambda t: wrap(t) - V3(0, .35, float(wrap(t)[2])), 25, .102, .060, .0100, b)
    lk = [s for s in S if s.tag == 'chain'][0]
    for k in range(3): p = V3(.205, .20 - .070 * k, .33 + .012 * k); M = np.stack([V3(0, -1, .1 * k), V3((k % 2) * 1., .0, 1 - k % 2), V3(1 - k % 2, 0, -(k % 2))], 1); M = np.linalg.qr(M)[0]; M = M * np.sign(np.linalg.det(M)); S.append(Inst(lk.src if isinstance(lk, Inst) else lk, b, M @ lk.data['R'].T, p - M @ lk.data['R'].T @ lk.data['o']))
    for k in range(5): R.append(spike(V3(.0, .0, 0) + tank(A_(.5 + .075), A_(.24 + .12 * k)), (.35, 1, -.1), .040, .015, b, 'spike', nu=5, nv=1)) if k == 0 else R.append(Inst(R[-1] if k == 1 else R[-1], b, None, tank(A_(.575), A_(.24 + .12 * k)) - tank(A_(.575), A_(.24 + .12 * (k - 1)))))
    # torn colours tied to the stacks
    e = ends[0][0] - ends[0][1] * .16
    def rb(L, w, ph, o): return lambda s, t: np.stack(np.broadcast_arrays(o[0] + .05 * np.sin(5 * A_(t, float) + ph) * A_(t, float), o[1] - (A_(s, float) - .5) * w - .16 * A_(t, float) + .04 * np.sin(6 * A_(t, float) + ph), o[2] - .05 - L * A_(t, float)), -1)
    S.append(rag(rb(.62, .15, .5, e), [(0, .86), (.18, .70), (.30, .95), (.45, .74), (.60, 1.), (.78, .78), (1, .90)], b, 'rag', face=(1, 0, 0), nv=5, k=0, whip=(0, .85, 0, .8))); S.append(rag(rb(.44, .10, 2.1, e * V3(-1, 1, 1)), [(0, .8), (.25, 1), (.5, .72), (.8, .96), (1, .7)], b, 'rag', face=(-1, 0, 0), nv=4, k=1, whip=(0, .75, .1, .7)))
    # ---- Fork: legs, clamps, bars, the bucket of the lamp
    A, N = STEER_A, nrm3(V3(0, .669, .743)); at = lambda s, x=0, n=0: STEER_P + A * s + N * n + RIGHT * x; G = []
    G.append(tube(line_center(at(.15, .135, .05), at(-.46, .135, .05)), A=.036, ref=(1, 0, 0), nu=8, nv=2, part=f, tag='leg', data=dict(k=0), capfrac=(.03, .03))); G.append(tube(line_center(at(-.44, .135, .05), at(-.96, .135, .05)), A=.027, ref=(1, 0, 0), nu=8, nv=2, part=f, tag='leg', data=dict(k=1), capfrac=(.03, .03)))
    for s in (.115, -.13): S.append(slab(at(s, 0, .035), (.36, .13, .042), f, 'clamp', R=np.stack([RIGHT, N, -A], 1) * V3(1, 1, 1), b=.010, r=.03)) if s > 0 else S.append(Inst(S[-1], f, None, A * (s - .115)))
    fc = at(-.99, 0, .05) + V3(0, -.02, .02); q2 = .205 / .285; S += [Inst(s, f, I3 * q2, fc - q2 * BC) for s in big]; G.append(slab(at(-.92, .155, .05), (.050, .10, .16), f, 'clamp', R=np.stack([RIGHT, N, -A], 1), b=.010, k=1))
    G.append(tube(polyline([fc + V3(.12, .02, .10), fc + V3(.20, .01, .22), fc + V3(.19, .10, .33), fc + V3(.13, .27, .35)], 2), A=interp([0, .3, 1], [.034, .032, .004]), ref=(0, 1, 0), nu=6, nv=7, part=f, tag='tusk'))
    G.append(tube(polyline([(.0, .505, .605), (.07, .505, .605), (.15, .575, .625), (.25, .572, .575), (.335, .55, .55), (.425, .55, .55)], 2), A=.0165, ref=(0, 0, 1), nu=6, nv=9, part=f, tag='bar', capfrac=(.01, .01))); G.append(tube(line_center(V3(.325, .55, .55), V3(.440, .55, .55)), A=.0225, ref=(0, 0, 1), nu=8, nv=2, part=f, tag='grip', capfrac=(.05, .05)))
    G.append(spike((.440, .55, .55), RIGHT, .085, .024, f, 'spike', nu=6, nv=1, data=dict(k=1))); G.append(rod((.315, .553, .572), (.418, .548, .610), .006, f, 'bar', nu=4, nv=1, k=1)); G.append(wire([(.30, .55, .56), (.24, .50, .74), (.12, .36, .78), (.05, .28, .66)], .0085, f, 'hose', nv=8, nu=4))
    lc = V3(0, .455, 1.045); fw = nrm3(V3(0, -.03, 1)); S.append(turned(lc, fw, [(-.33, .001), (-.33, .075), (-.27, .165), (-.15, .243), (-.045, .272), (-.040, .292), (.030, .292), (.044, .276), (.030, .250), (-.035, .245)], f, 'bucket', nu=20, fold=2, face=None)); S.append(turned(lc, fw, [(-.035, .247), (-.004, .232), (.022, .175), (.034, .090), (.038, .001)], 'Lamp', 'lens', nu=24, fold=4, ts=1.4))
    for x in (0, .092, .176): h = float(np.sqrt(.258 ** 2 - x * x)); g = tube(polyline([lc + fw * .030 + V3(x, -h, 0), lc + fw * .066 + V3(x * .97, -h * .62, 0), lc + fw * .078 + V3(x * .96, 0, 0), lc + fw * .066 + V3(x * .97, h * .62, 0), lc + fw * .030 + V3(x, h, 0)], 1), A=.0095, ref=(1, 0, 0), nu=4, nv=5, part=f, tag='guard', capfrac=(.02, .02)); (S if x == 0 else G).append(g)
    for k, a in enumerate((0, 26, 52, 78, 104)): d = V3(np.sin(np.radians(a)), np.cos(np.radians(a)), -.10); L = (.20, .185, .16, .13, .10)[k]; (S if a == 0 else G).append(spike(lc - fw * .005 + nrm3(d) * .284, d, L, .026, f, 'spike', nu=6, nv=1))
    G.append(rod(at(.02, .135, .05), lc + V3(.13, -.10, -.20), .016, f, 'bar', nu=5, nv=1, k=2)); S.append(turned((0, .60, .645), (0, .55, -1), [(-.03, .050), (.0, .062), (.010, .062), (.012, .050), (.004, .047), (.004, .001)], f, 'gauge', nu=12, ts=1.6))
    return S + R + flip(R) + G + flip(G)


def hazard(c, a, per=.13, duty=.5, seed=3, wearing=.85):
    """bone enamel with crimson bars, chipped down to primer and steel."""
    n = c.n(9, 4, seed, .7); f = c.n(60, 3, seed + 1); solid(c, c.ones, BONEP * (.80 + .22 * n + .10 * (f - .5))[..., None], 0, .45); e = a + .006 * (c.n(30, 3, seed + 2) - .5); m = stripes(e, per, duty, .025); solid(c, m, CRIM * (.86 + .3 * n)[..., None], 0, .5)
    splat(c, V3(.045, .04, .05), seed + 5, .72, 7., run=.6); rust = smooth(.53, .72, c.n(V3(26, 5, 26), 5, seed + 9, 1.2)); solid(c, rust * .55, RUST * 1.1 * (.7 + .6 * f)[..., None], 0, .15); b = smooth(.48, .66, c.n(5, 4, seed + 12, 1.4)); c.put(b * .42, V3(.10, .075, .055), 0, .2); ch = wear(c, wearing, STEEL * .62, seed + 7, (16, 90)); e = np.clip(blur(ch, 3) - ch, 0, 1); c.albedo *= (1 - .6 * e)[..., None]; return ch


def tire_paint(c, tone=1.):
    d = c.data; r = np.hypot(c.P[..., 0] - d['mid'][0], c.P[..., 2] - d['mid'][2]) / d['r']; h = (c.P[..., 1] - d['mid'][1]) / d['h']; a = np.arctan2(c.P[..., 2] - d['mid'][2], c.P[..., 0] - d['mid'][0]) / (2 * PI)
    if c.tag == 'tire':
        solid(c, c.ones, V3(.078, .073, .082) * (.75 + .5 * c.n(18, 4, 2)[..., None]), 0, .28); lug = smooth(.94, .96, r); c.height += .004 * lug * smooth(.32, .24, loop(c, a * 20)); c.albedo *= (1 - .45 * lug * smooth(.24, .34, loop(c, a * 20)))[..., None]; side = smooth(.93, .91, r)
        solid(c, side * smooth(.018, .012, np.abs(r - .74)) * smooth(.42, .5, c.n(16, 3, 9)), BONEP * .9, 0, .3); c.height += .0015 * side * ridge(r * 26); heat(c, .55 * smooth(.70, .60, r) * (h < 0)); dirt(c, .75)
    else:
        steel(c, .75, .5); bl = np.mod(a * 11 + r * 1.1 * d['k'], 1); fan = smooth(.60, .58, r) * smooth(.30, .32, r); solid(c, fan * smooth(.40, .48, bl) * smooth(1., .9, bl), V3(.02, .016, .02), 0, .15, h=-.01); low = 1. if d['k'] < 0 else .75; heat(c, fan * low * (.55 + .55 * smooth(.3, .6, bl))); lit(c, smooth(.05, .03, np.abs(r - .585)) * (d['k'] < 0) * .75, V3(1, .42, .16)); solid(c, smooth(.26, .24, r), CRIM * .9, .1, .5); solid(c, smooth(.13, .12, r), CHROME * .8, .8, .8); wear(c, .4, STEEL); dirt(c, .5)


def bike_common(c):
    """parts both bikes share. True when painted."""
    t, k = c.tag, c.data.get('k', 0)
    if t in ('tire', 'hub'): tire_paint(c)
    elif t == 'spike': steel(c, 1.35, .15, chrome=.9); solid(c, smooth(.22, .16, c.v), INK, 0, .4)
    elif t == 'grip': solid(c, c.ones, V3(.07, .065, .075), 0, .35); rb = ridge(c.vv / .0085); c.height += .0025 * rb; c.albedo *= (.6 + .5 * rb)[..., None]; tape(c, smooth(.10, .09, np.abs(c.v - .15)) * 1., V3(.60, .07, .11)); dirt(c, .4)
    elif t == 'hose': solid(c, c.ones, V3(.075, .07, .08), 0, .5); c.height += .001 * ridge(c.vv / .012); solid(c, smooth(.05, .04, np.abs(c.v - .06)) + smooth(.05, .04, np.abs(c.v - .94)), V3(.65, .47, .2), .7, .7)
    elif t == 'chain': steel(c, .95, .7, chrome=.7); dirt(c, .5)
    elif t in ('bar', 'guard', 'leg'): steel(c, 1.35 if t != 'leg' or k else 1.0, .25, chrome=.9); (solid(c, stripes(c.vv, .16, .35) * smooth(.12, .16, c.v) * smooth(.9, .86, c.v), INK, 0, .4) if t == 'leg' and k == 0 else None); dirt(c, .3)
    elif t == 'peg': solid(c, c.ones, INK * 1.6, 0, .3); c.height += .003 * ridge(c.vv / .02); wear(c, .6, STEEL); dirt(c, .6)
    elif t == 'gauge': steel(c, 1.2, .1, chrome=.85); q = c.v > .62; x = c.P[..., 0]; y = (c.P - V3(0, .60, .645)) @ nrm3(np.cross(nrm3(V3(0, .55, -1)), RIGHT)); y = -y if y.ravel()[np.argmax(c.P[..., 1])] < 0 else y; r = np.hypot(x, y); a = np.arctan2(x, y); solid(c, q * 1., V3(.05, .045, .055), 0, .7); fc = q * (r < .045); lit(c, fc * smooth(.0028, .0016, np.abs(r - .038)) * (np.abs(a) < 2.2) + fc * (r > .031) * (r < .041) * (loop(c, a / .55) > .40) * (np.abs(a) < 2.2), V3(1, .80, .50)); lit(c, fc * smooth(.0030, .0018, np.abs(r * np.sin(a - 1.5))) * (np.cos(a - 1.5) > 0) * (r < .036), V3(1, .10, .10)); solid(c, fc * (r < .006), CHROME, .8, .8)
    else: return False
    return True


def paint_riot(c):
    t, k = c.tag, c.data.get('k', 0); x, y, z = c.x, c.y, c.z; ax = np.abs(x)
    if bike_common(c): return
    if t == 'tank':
        hazard(c, z * .9 + y * 1.0, .155); sd = smooth(.35, .6, np.abs(c.N[..., 0])); pz, py = z - .315, y - .365; dk = sd * disk(pz, py, .098, .002); solid(c, dk, V3(.055, .05, .06), 0, .45); sk = sd * skull(pz, py - .004, .072, .0015); solid(c, sk * smooth(.28, .36, c.n(50, 3, 3)), BONEP, 0, .4); solid(c, smooth(.030, .027, ax) * (y > .40), INK, 0, .5); solid(c, smooth(.036, .033, ax) * smooth(.030, .032, ax) * (y > .40), CHROME, .7, .8); wear(c, .35, STEEL * .8, 19, (25, 110)); dirt(c, .5)
    elif t == 'seat':
        leather(c, V3(.17, .035, .05), sm=.42, wear=.8); d = np.abs(np.mod(z + .02, .085) - .0425); q = np.exp(-(d / .006) ** 2) * (y > .2) * (ax < .155) * (z < 0); c.height -= .006 * q; c.albedo *= (1 - .5 * q)[..., None]; tape(c, (y > .19) * (rect(*turn2(x - .06, z + .27, 28), .085, .024) + rect(*turn2(x - .05, z + .30, -52), .070, .022)) * (x > -.3)); riv(c, c.vv, np.abs(y - .205), .05, .007, (z < -.05) * 1., BRASS * 1.3); dirt(c, .4)
    elif t == 'fender': u, v = sheet_uv(c); hazard(c, v + np.abs(u) * .9, .19); d = border(c); steel(c, .9, .3, smooth(.014, .012, d)); riv(c, v, d - .030, .075, .0065, 1., STEEL); dirt(c, .55)
    elif t == 'tail': solid(c, c.ones, INK, 0, .4); f = (c.L[..., 2] < -.008) * rect(c.L[..., 0], c.L[..., 1], .078, .018); lit(c, f * (loop(c, c.L[..., 0] / .03) < .42), V3(1, .06, .05))
    elif t in ('plate', 'clamp'): hazard(c, c.L[..., 1] + c.L[..., 2] * (1 if t == 'plate' else 0) + c.L[..., 0] * (0 if t == 'plate' else 1), .10); (solid(c, (c.L[..., 0] > 0) * ring(c.L[..., 2], c.L[..., 1], .062, .008) + (c.L[..., 0] > 0) * (line2(c.L[..., 2], c.L[..., 1], (-.05, -.05), (.05, .05), .007) + line2(c.L[..., 2], c.L[..., 1], (-.05, .05), (.05, -.05), .007)), INK, 0, .4) if t == 'plate' else None); (riv(c, c.L[..., 2] + 1, np.abs(np.abs(c.L[..., 1]) - .098), .06, .008, 1., STEEL) if t == 'plate' else None); wear(c, .6, STEEL * .8, 23); dirt(c, .5)
    elif t == 'frame': solid(c, c.ones, V3(.085, .078, .092), .1, .45); solid(c, stripes(c.vv, .22, .22) * (k == 0), CRIM, 0, .45); wear(c, .7, STEEL, 3, (15, 70)); dirt(c, .6)
    elif t in ('crank', 'cover', 'filter', 'cap'):
        steel(c, .8 if t != 'cap' else 1.2, .45, chrome=.55); c.height += .0008 * c.n(140, 2, 2)
        if t == 'cover': r = np.hypot(c.P[..., 1] - (-.135 if k == 0 else c.P[..., 1]), c.P[..., 2] - .03) if k == 0 else c.v * 0; a = np.arctan2(c.P[..., 1] + .135, c.P[..., 2] - .03) / (2 * PI); (solid(c, smooth(.010, .008, np.hypot(np.mod(a * 8, 1) - .5, 0) * .08) * smooth(.012, .010, np.abs(r - .092)), INK), solid(c, smooth(.069, .066, r), CRIM, .1, .5), solid(c, (r < .062) * (loop(c, a * 6 + r * 9) < .16) * (r > .030), V3(.02, .015, .015), 0, .1), heat(c, (r < .062) * (loop(c, a * 6 + r * 9) < .16) * (r > .030) * 1.)) if k == 0 else solid(c, c.ones, CRIM, 0, .5)
        if t == 'filter': solid(c, smooth(.60, .55, c.v), V3(.10, .09, .10), 0, .2); c.height += .004 * ridge(c.u * 24) * (c.v < .55); solid(c, smooth(.60, .64, c.v), BONEP, 0, .5); solid(c, (c.v > .64) * rect(np.mod(c.P[..., 1] - .060 + c.P[..., 2] - .035 + .5, .04) - .02, 0, .010, 1), CRIM, 0, .5)
        if t == 'crank': fr = (c.L[..., 2] > .2) * (loop(c, c.L[..., 0] * 16) < .22) * (np.abs(c.L[..., 1]) < .06); solid(c, fr, V3(.02, .015, .015), 0, .1, h=-.004); heat(c, fr * 1.)
        wear(c, .4, STEEL * 1.3, 5); grime(c, .7, 31)
    elif t == 'pot': steel(c, .62, .4, chrome=.45); zz = c.L[..., 2]; gap = smooth(.012, .016, .12 - np.abs(c.L[..., 0])) * 0 + (np.abs(np.mod(zz + .105 - .028, .040) - .020) < .007) * (zz < .09) * (zz > -.10); solid(c, gap, V3(.05, .035, .035), 0, .1); heat(c, gap * .95); solid(c, (zz > .10) * 1., BONEP * .95, 0, .5); solid(c, (zz > .148) * rect(np.mod(c.L[..., 0] + .03, .06) - .03, 0, .012, 1), CRIM, 0, .5); wear(c, .5, STEEL); grime(c, .5, 33)
    elif t in ('pipe', 'tip'):
        steel(c, 1.25, .3, chrome=.85); h = smooth(.55, 1, c.v) if t == 'pipe' else c.v * 0 + 1; blue = smooth(.55, .95, c.v + .12 * (c.n(10, 3, 4) - .5)) if t == 'pipe' else c.ones * .8; c.albedo *= (1 - blue[..., None] * (1 - V3(.78, .52, .42))); solid(c, smooth(.42, .5, c.n(9, 4, 9, 1.)) * .35 * (1 - h), V3(.25, .13, .07), .2, .2)
        if t == 'pipe': w = smooth(.17, .19, c.v) * smooth(.47, .45, c.v); cloth(c, V3(.62, .55, .42), w, stain=.6); d = np.mod(c.vv / .045 + c.u, 1); c.albedo *= (1 - .45 * w * np.exp(-((d - .5) / .10) ** 2))[..., None]; c.metal *= 1 - w; heat(c, .55 * smooth(.62, 1., c.v))
        else: inn = c.v > .64; solid(c, inn * 1., V3(.05, .03, .03), 0, .1); heat(c, np.where(inn, 1., .55 * smooth(.1, .6, c.v))); solid(c, smooth(.05, .03, np.abs(c.v - .30)) * 1., CRIM, 0, .5)
        dirt(c, .3)
    elif t == 'tusk': n = c.n(V3(30, 30, 30), 3, 2); solid(c, c.ones, BONE * 1.15 * (.75 + .35 * n[..., None]), 0, .45); solid(c, smooth(.30, .22, c.v), V3(.30, .20, .12), 0, .3); solid(c, smooth(.13, .12, c.v), INK, .2, .4); steel(c, 1.3, .1, smooth(.86, .88, c.v)); dirt(c, .5)
    elif t == 'bucket':
        lc = V3(0, .455, 1.045); a = np.arctan2(x, y - lc[1]); zz = z - lc[2]; hazard(c, a * .30, .157); tth = smooth(-.31, -.30, zz) * smooth(-.045, -.05, zz) * (np.abs(np.abs(a) - PI) < 1.0) * (loop(c, a * 14 / PI) < .36); solid(c, tth, V3(.03, .025, .03), 0, .2, h=-.004); heat(c, tth * .8); rim = c.v > .60; steel(c, 1.45, .12, rim * 1., chrome=.95, seed=3); riv(c, a * .29, np.abs(zz - .0) + 9 * (c.v > .72), .29 * PI / 8, .008, 1., STEEL * .5); inn = c.v > .90; solid(c, inn * 1., V3(1, .95, .80), 0, .5); neon(c, inn * .8); dirt(c, .3)
    elif t == 'lens':
        lc = V3(0, .455, 1.045); r = np.hypot(x, y - lc[1]); q = r / .247; a = np.arctan2(x, y - lc[1]); base = V3(1, .99, .95)[None, None] * (1 - smooth(.70, 1.05, q))[..., None] + V3(1, .86, .60) * smooth(.70, 1.05, q)[..., None]; rb = smooth(.10, .04, loop(c, r / .038)) * (q > .5) * .09 + smooth(.06, .02, loop(c, a * 12 / PI)) * (q > .62) * .09; solid(c, c.ones, base * (1 - rb)[..., None], 0, .9); neon(c, c.ones)
    elif t == 'rag': cloth(c, CRIM * .85 if k == 0 else V3(.10, .09, .11), sm=.12, stain=.6); u, v = c.S, c.T; solid(c, (k == 0) * (np.abs(np.mod(v * 6, 1) - .5) < .10) * smooth(.42, .5, c.n(24, 3, 4)), BONEP, 0, .2); fray(c, .8); dirt(c, .4)


def coil(o, r, a, part, n=18):
    """a bare hover coil lying flat: copper wound on an iron ring, three clamps, a puck on spokes in the middle."""
    o = A_(o, float); crv = lambda q: o + np.stack([r * np.cos(2 * PI * A_(q, float)), 0 * A_(q, float), r * np.sin(2 * PI * A_(q, float))], -1)
    w = tube(crv, A=a, Bp=a * 1.15, ring=True, ref=(0, 1, 0), nu=8, nv=n, part=part, tag='coil', data=dict(mid=o, r=r, a=a, crease=60)); S = [w]
    c = slab(o + V3(r, 0, 0), (a * 2.5, a * 2.9, .046), part, 'cclamp', b=.007, ts=1.1); S += [c] + [Inst(c, part, rot(UP, q), o - rot(UP, q) @ o) for q in (120, 240)]
    sp = slab(o + V3(r * .5, -.004, 0), (r * .80, .022, .036), part, 'cspoke', b=.004); S += [sp] + [Inst(sp, part, rot(UP, q), o - rot(UP, q) @ o) for q in (120, 240)]
    pk = turned(o, UP, [(-.045, .001), (-.045, .055), (-.030, .066), (.030, .066), (.044, .050), (.060, .046), (.064, .030), (.064, .001)], part, 'puck', nu=10, fold=2, mid=o); S.append(pk); return S


def thief_bike():
    S = []; R = []; G = []; b, f = 'Body', 'Fork'
    # bare frame: two bent tubes and a trellis, a rack behind
    R.append(wire([(.05, .43, .60), (.150, .30, .50), (.160, .17, .20), (.150, .16, -.20), (.150, .27, -.50), (.150, .335, -.90)], .0170, b, 'frame', nv=9, nu=6, it=1, ref=(1, 0, 0)))
    R.append(wire([(.05, .33, .66), (.120, .02, .55), (.135, -.23, .36), (.140, -.245, -.10), (.150, -.10, -.42), (.150, .26, -.60)], .0170, b, 'frame', nv=9, nu=6, it=1, ref=(1, 0, 0), k=1))
    for a, e in (((.155, .22, .34), (.130, -.20, .40)), ((.130, -.20, .40), (.155, .17, .04)), ((.155, .17, .04), (.140, -.24, -.10)), ((.140, -.24, -.10), (.150, .20, -.30))): R.append(rod(a, e, .0105, b, 'frame', nu=5, nv=1, k=2, ts=.8))
    S.append(rod((0, .47, .555), (0, .30, .71), .042, b, 'frame', nu=10, nv=1, k=3)); R.append(rod((.125, -.238, .19), (.355, -.295, .19), .017, b, 'peg', nu=6, nv=1)); S.append(slab((0, .335, -.755), (.33, .022, .40), b, 'rack', b=.004))
    # what is left of the engine: three coils in the open, a car battery strapped where the tank was
    s0 = None
    for k, z in enumerate((.285, .105, -.075)):
        if s0 is None: s0 = [turned((0, -.215, z), UP, [(0, .001), (0, .092), (.022, .092), (.022, .066), (.036, .074), (.300, .074), (.314, .066), (.314, .092), (.336, .092), (.336, .001)], b, 'solenoid', nu=12, fold=2, mid=V3(0, -.215, z))]; S += s0
        else: S += [Inst(s0[0], b, None, (0, 0, z - .285))]
    S.append(slab((0, .285, .325), (.265, .250, .345), b, 'battery', b=.016, r=.02)); S.append(slab((0, .286, .325), (.277, .262, .050), b, 'strap', b=.004)); S.append(slab((0, .418, .325), (.215, .022, .28), b, 'batlid', b=.006))
    for sx in (1, -1): S.append(turned((.066 * sx, .428, .40), UP, [(0, .021), (.028, .017), (.028, .001)], b, 'post', nu=7, k=sx, ts=1.2))
    S.append(wire([(.066, .452, .40), (.10, .50, .34), (.185, .40, .22), (.175, .18, .19), (.085, .10, .16)], .0095, b, 'cable', nv=10, nu=5, k=0)); S.append(wire([(-.066, .452, .40), (-.09, .505, .37), (-.180, .42, .30), (-.185, .20, .02), (-.085, .09, -.04)], .0095, b, 'cable', nv=10, nu=5, k=1))
    S.append(slab((.066, .463, .385), (.030, .022, .085), b, 'jaw', R=euler(8, 25), b=.004, k=0, ts=1.2)); S.append(slab((-.066, .463, .39), (.030, .022, .085), b, 'jaw', R=euler(8, -20), b=.004, k=1, ts=1.2))
    # seat, one side panel nobody has stolen yet
    S.append(loftz([(.10, .060, .185, .285), (-.03, .105, .175, .292), (-.20, .150, .170, .280), (-.36, .160, .175, .288), (-.48, .145, .20, .325), (-.545, .095, .24, .350)], b, 'seat', ex=2.9, nu=16, cap=.02))
    sp = lambda s, t: np.stack(np.broadcast_arrays(.168 + .022 * np.sin(PI * A_(t, float)) + .02 * A_(s, float), .275 - .20 * A_(t, float) + .10 * A_(s, float), -.14 - .44 * A_(s, float)), -1)
    S.append(rag(sp, [(0, .50), (.12, .72), (.2, .58), (.34, .95), (.55, 1.), (.68, .82), (.76, .98), (1, .55)], b, 'panel', face=(1, 0, 0), nv=3, h=.005, k=0))
    # ---- fairing: a cracked courier nose with a bandit mask sprayed over its lamps
    zt = lambda t: 1.135 - .50 * t; W = interp([0, .12, .3, .6, 1], [.060, .135, .205, .245, .262]); Yt = interp([0, .12, .3, .6, 1], [.345, .425, .505, .585, .640]); Yb = interp([0, .12, .3, .6, 1], [.235, .175, .120, .075, .060])
    def shell(s, t):
        s, t = np.broadcast_arrays(A_(s, float), A_(t, float)); a = (s - .5) * 2 * 2.30; w, yt, yb = W(t), Yt(t), Yb(t); ym = yb + (yt - yb) * .42; c, q = np.cos(a), np.sin(a); up = np.where(c > 0, np.abs(c) ** .82 * (yt - ym), -np.abs(c) ** .9 * (ym - yb) * 1.5)
        return np.stack([w * np.sign(q) * np.abs(q) ** .72, ym + up, zt(t) - .16 * np.abs(q) ** 3 * t * (c < .3) + .03 * np.cos(a) * (1 - t)], -1)
    fs = Sheet(shell, .007, b, 'fairing', t1=lambda s: np.interp(s, [0, .07, .12, .2, .27, .33, .37, .43, .5, .57, .61, .66, .74, .8, .86, .92, 1], [.80, .95, .84, 1, .97, 1.02, .93, 1.0, .98, 1., .97, 1.02, .82, .72, .93, .86, 1.]), nu=36, nv=7, cluster=0., pu=60, pv=60, data=dict(outward=False, crease=42, two=True, ts=1.25))
    fs.flip = 1 if (fs(A_(.25), A_(.5)) - fs(A_(.75), A_(.5)))[1] > 0 else -1; fs.u_lines = np.unique(np.r_[np.linspace(0, .5, 19), np.linspace(.5, 1, 19)]); S.append(fs)
    S.append(slab((0, .285, 1.150), (.088, .092, .034), b, 'nose', b=.012, R=euler(-6)))
    lk = nrm3(V3(.34, .06, 1)); lp = V3(.138, .374, 1.108); lamp = lambda q, k: turned(lp, lk, [(-.10, .001), (-.10, .050), (-.02, .075), (.020, .080), (.026, .070), (.008, .064)] + ([(.014, .040), (.017, .001)] if q else [(-.045, .035), (-.050, .001)]), b, 'lamp', nu=14, k=k, face=None, mid=lp, ax=lk, ts=1.3)
    S.append(lamp(1, 0)); L2 = lamp(0, 1); place(L2, FLIP @ np.diag([-1., 1, 1]), V3(0, 0, 0)); ax2 = lk * V3(-1, 1, 1); S.append(turned(lp * V3(-1, 1, 1), ax2, [(-.10, .001), (-.10, .050), (-.02, .075), (.020, .080), (.026, .070), (.002, .062), (-.045, .035), (-.050, .001)], b, 'lamp', nu=14, k=1, face=None, mid=lp * V3(-1, 1, 1), ax=ax2, ts=1.3))
    # broken screen
    scr = lambda s, t: np.stack(np.broadcast_arrays((A_(s, float) - .5) * .33 * (1 - .25 * A_(t, float)), .555 + .23 * A_(t, float) - .10 * (2 * A_(s, float) - 1) ** 2 * (1 - .4 * A_(t, float)), .825 - .16 * A_(t, float) - .11 * (2 * A_(s, float) - 1) ** 2), -1)
    S.append(rag(scr, [(0, .72), (.15, .92), (.32, 1.0), (.45, .97), (.52, .60), (.60, .74), (.66, .42), (.78, .66), (.88, .5), (1, .66)], b, 'screen', face=(0, .3, 1), nv=3, h=.004))
    R.append(rod((.10, .36, .62), (.16, .37, .86), .009, b, 'frame', nu=4, nv=1, k=4))
    # ---- crate with the loot
    CR = V3(0, .350, -.765); cw, ch, cd = .190, .285, .190; ringp = lambda y, r, tp: tube(polyline([V3(x * (1 + tp), 0, z * (1 + tp)) + CR + UP * y for x, z in ((0, -cd), (cw, -cd), (cw, cd), (-cw, cd), (-cw, -cd), (0, -cd))], 0), A=r, Bp=r * 1.9, ref=(0, 1, 0), nu=4, nv=5, part=b, tag='crate', data=dict(crease=30))
    def ringbox(y, h, th, o=0):
        P = Prism(CR + UP * y, rot(RIGHT, -90), 2 * (cw + o), 2 * (cd + o), [(0, th), (0, 0), (h, 0), (h, th), (0, th)], b, 'crate', r=.022, seg=1, k=0, ts=.9, fold=True); return P
    S += [ringbox(.0, .045, .014), ringbox(.105, .030, .012), ringbox(.235, .055, .016, .006)]; S.append(slab(CR + UP * .010, (2 * cw - .02, .014, 2 * cd - .02), b, 'crate', b=.003, k=1, ts=.6))
    post = None
    for sd in range(4):
        for k, x in enumerate((-.167, -.10, -.033, .033, .10, .167)):
            M = rot(UP, 90 * sd); q = CR + M @ V3(x, .14, cd - .007)
            if post is None: post = slab(q, (.020 if 0 else .026, .20, .010), b, 'slat', b=.0025, ts=.9); S.append(post); q0 = q
            else: S.append(Inst(post, b, M, q - M @ q0))
    amp = [slab(CR + V3(-.055, .185, .035), (.215, .270, .150), b, 'amp', R=euler(-9, 12, 7), b=.010, r=.014)]; S += amp
    gd = turned(CR + V3(.075, .250, -.060), nrm3(V3(.35, .25, -1)), [(-.004, .001), (-.004, .165), (.004, .165), (.004, .001)], b, 'record', nu=20, fold=2, k=0, mid=CR + V3(.075, .250, -.060), face=None); S.append(gd); mv = euler(6, 16, 4); S.append(turned(CR + V3(.040, .225, -.105), nrm3(V3(.15, .22, -1)), [(-.003, .001), (-.003, .150), (.003, .150), (.003, .001)], b, 'record', nu=20, fold=2, k=1, mid=CR + V3(.040, .225, -.105), face=None))
    nk0, nk1 = CR + V3(.105, .06, .075), CR + V3(.215, .660, -.235); d = nrm3(nk1 - nk0); sd = nrm3(np.cross(d, V3(.2, .3, 1))); fr = np.stack([sd, np.cross(d, sd), d], 1)
    S.append(Prism((nk0 + nk1) / 2, fr, .046, .026, [(-.33, None), (-.33, .002), (.33, .004), (.33, None)], b, 'neck', r=.006, k=0, ts=1.2)); S.append(Prism(nk1 + d * .075, fr @ rot(RIGHT, 0), .082, .022, [(-.085, None), (-.085, .020), (-.055, .002), (.060, 0), (.090, .024), (.090, None)], b, 'head', r=.006, ts=1.2, bend=lambda P, c=nk1 + d * .075, a=sd, e=d: P + a * (.10 * np.clip((P - c) @ e, 0, 1) ** 1.0)[..., None] + np.cross(e, a) * (-.18 * np.clip((P - c) @ e + .085, 0, 1))[..., None]))
    pg = rod(nk1 + d * .035 + sd * .034, nk1 + d * .035 + sd * .068, .0085, b, 'pegs', nu=5, nv=1)
    for k in range(3):
        for sg in (1, -1): S.append(pg if (k, sg) == (0, 1) else Inst(pg, b, I3 if sg > 0 else fr @ np.diag([-1., 1, 1]) @ fr.T, (d * .036 * k + sd * .0036 * k) if sg > 0 else nk1 - fr @ np.diag([-1., 1, 1]) @ fr.T @ nk1 + d * .036 * k + sd * .0036 * k))
    cz = lambda x, y, z: CR + V3(x, y, z); S.append(wire([cz(-.205, .25, .12), cz(-.12, .335, .115), cz(.03, .335, .02), cz(.12, .37, -.10), cz(.205, .25, -.13)], .0065, b, 'bungee', nv=10, nu=4)); S.append(wire([cz(.205, .25, .13), cz(.13, .31, .13), cz(-.02, .338, .08), cz(-.13, .34, -.02), cz(-.205, .25, -.14)], .0065, b, 'bungee', nv=10, nu=4, k=1))
    # courier's whip flag
    p0, p1 = cz(-.188, .02, -.188), cz(-.215, .80, -.30); S.append(tube(line_center(p0, p1), A=interp([0, 1], [.0065, .0035]), ref=(1, 0, 0), nu=4, nv=3, part=b, tag='pole', data=dict(whip=(0, .30, 0, .25)), capfrac=(.02, .02)))
    fl = lambda s, t: p1 + V3(.0, -.02, 0) + np.stack(np.broadcast_arrays(.03 * np.sin(5 * A_(t, float)) * A_(t, float), -A_(s, float) * .17 * (1 - .15 * A_(t, float)) - .05 * A_(t, float), -.34 * A_(t, float)), -1)
    S.append(rag(fl, [(0, .84), (.16, .98), (.30, .72), (.46, .90), (.60, .62), (.78, 1.0), (1, .80)], b, 'flag', face=(1, 0, 0), nv=4, whip=(.28, .85, .25, .8)))
    # rear pods, arms
    PC = V3(.335, -.13, -.60); pod = coil(PC, .185, .050, 'PodR'); S += pod + [Inst(p, 'PodL', FLIP) for p in pod]
    R.append(wire([(.140, -.17, -.28), (.22, -.10, -.42), (.335, -.065, -.60)], .020, b, 'frame', nv=4, nu=6, it=1, ref=(0, 1, 0), k=4)); R.append(rod((.150, .20, -.62), (.325, -.08, -.60), .013, b, 'frame', nu=5, nv=1, k=2)); R.append(wire([(.07, .05, -.06), (.17, .02, -.16), (.25, .0, -.38), (.31, -.075, -.52)], .0080, b, 'cable', nv=8, nu=4, k=2))
    # ---- Fork
    A, N = STEER_A, nrm3(V3(0, .669, .743)); at = lambda s, x=0, n=0: STEER_P + A * s + N * n + RIGHT * x; FR = np.stack([RIGHT, N, -A], 1)
    G.append(tube(line_center(at(.15, .105, .035), at(-.58, .105, .035)), A=.0225, ref=(1, 0, 0), nu=8, nv=2, part=f, tag='leg', data=dict(k=1), capfrac=(.03, .03))); G.append(turned(at(-.30, .105, .035), -A, [(0, .024), (.012, .034), (.17, .030), (.182, .024)], f, 'boot', nu=8, fold=2))
    c1 = slab(at(.115, 0, .025), (.285, .10, .034), f, 'yokep', R=FR, b=.008, r=.025); S += [c1, Inst(c1, f, None, A * -.22)]; FC = at(-.62, 0, .035) + V3(0, -.045, .03); S += [Inst(p, f, I3 * .92, FC - .92 * PC) for p in pod]; G.append(slab(at(-.57, .108, .035), (.034, .060, .105), f, 'yokep', R=FR, b=.007, k=1))
    G.append(tube(polyline([(.0, .505, .605), (.07, .505, .605), (.15, .565, .620), (.25, .565, .575), (.335, .55, .55), (.425, .55, .55)], 2), A=.0145, ref=(0, 0, 1), nu=6, nv=8, part=f, tag='bar', capfrac=(.01, .01)))
    gr = tube(line_center(V3(.325, .55, .55), V3(.445, .55, .55)), A=.0225, ref=(0, 0, 1), nu=8, nv=2, part=f, tag='grip', capfrac=(.05, .05)); G.append(gr); G.append(rod((.315, .553, .572), (.418, .548, .610), .0055, f, 'bar', nu=4, nv=1, k=1))
    S.append(rod((.265, .57, .575), (.330, .715, .545), .006, f, 'bar', nu=4, nv=1, k=1)); S.append(rod((-.265, .57, .575), (-.300, .640, .555), .006, f, 'bar', nu=4, nv=1, k=1)); S.append(turned((.345, .745, .555), (-.10, -.05, -1), [(-.022, .001), (-.018, .034), (.0, .052), (.010, .052), (.006, .046), (.006, .001)], f, 'mirror', nu=12, face=None, mid=V3(.345, .745, .555)))
    S.append(turned((0, .555, .640), (0, .62, -1), [(-.045, .030), (-.02, .043), (.006, .043), (.008, .036), (.0, .034), (.0, .001)], f, 'gauge', nu=12, ts=1.6)); S.append(slab((.085, .535, .600), (.060, .050, .055), f, 'ignition', R=euler(-30, 0, 8), b=.007, ts=1.3))
    for k, q in enumerate(((.095, .60, .575), (.13, .575, .53), (.075, .585, .52))): S.append(wire([(.085, .545, .580), V3(.085, .59, .575) * .5 + A_(q) * .5, A_(q), A_(q) + V3(.012 * (k - 1), -.035, -.02)], .0036, f, 'spark', nv=6, nu=4, k=k, ts=1.4))
    return S + R + flip(R) + G + flip(G)


def paint_thief(c):
    t, k = c.tag, c.data.get('k', 0); x, y, z = c.x, c.y, c.z; ax = np.abs(x)
    if t not in ('gauge',) and bike_common(c): return
    if t == 'gauge':
        steel(c, 1.1, .2, chrome=.8); m = V3(0, .555, .640); n = nrm3(V3(0, .62, -1)); v = nrm3(np.cross(n, RIGHT)); v = v * np.sign(v[1]); Y = (c.P - m) @ v; r = np.hypot(x, Y); a = np.arctan2(x, Y); q = c.v > .60; solid(c, q * 1., V3(.05, .045, .055), 0, .7); lit(c, q * (r > .022) * (r < .029) * (loop(c, a / .5) > .38) * (np.abs(a) < 2.2), V3(1, .72, .3)); lit(c, q * smooth(.0026, .0016, np.abs(r * np.sin(a + .9))) * (np.cos(a + .9) > 0) * (r < .026), V3(1, .1, .08)); cr = q * smooth(.0012, .0006, np.minimum(np.abs(x * .8 + Y - .006), np.abs(x - Y * .5 + .004))); solid(c, cr, V3(.75, .75, .8), 0, .4); c.neon *= 1 - cr
    elif t == 'fairing':
        fr = c.front; n = c.n(6, 4, 3, .8); zone(c, c.ones, 0, .88, .5); e = np.minimum(1 - c.v01, 1) * c.s.metric_dims[1]
        solid(c, fr * smooth(.016, .013, np.abs(ax * .55 + (1.13 - z) * .50 - .215 + (y - .4) * .25)) * smooth(.34, .42, c.n(26, 4, 8)), BONEP, 0, .45); solid(c, fr * smooth(.006, .004, np.abs(ax * .55 + (1.13 - z) * .50 - .250 + (y - .4) * .25)) * smooth(.34, .42, c.n(26, 4, 8)), INK, 0, .45)
        pr = fr * smooth(.60, .63, c.n(5.5, 4, 17, 1.4)); solid(c, pr, V3(.36, .33, .31) * (.8 + .4 * c.n(30, 3, 2))[..., None], 0, .15)                                  # primer patches
        # courier emblem on the cheek (winged arrow), crossed out by hand
        Z, Y = z - .805, y - .290; sd = fr * smooth(.45, .7, np.abs(c.N[..., 0])); em = np.maximum(poly2(Z, Y, [(.105, 0), (.045, .046), (.045, .016), (-.03, .016), (-.03, -.016), (.045, -.016), (.045, -.046)]), np.maximum(poly2(Z, Y, [(-.035, .018), (-.02, .058), (-.115, .072), (-.075, .046), (-.10, .042), (-.06, .018)]), poly2(Z, Y, [(-.04, -.014), (-.12, .010), (-.09, -.016), (-.105, -.030), (-.04, -.030)]))); solid(c, sd * em * smooth(.30, .36, c.n(40, 3, 6)), BONEP, 0, .45)
        X = np.maximum(line2(Z, Y, (-.105, -.085), (.10, .10), .012, .003), line2(Z, Y, (-.10, .105), (.095, -.080), .013, .003)); X = np.maximum(X, .9 * drips(c, Z, Y, -.050, 5, .030, .16) * (np.abs(np.abs(Z) - .075) < .035)); solid(c, sd * spray(c, X, .9), INK, 0, .5)
        # the mask: one black band across both lamps, tails blown back along the cheeks
        yb = .362 + .10 * (1.03 - z).clip(0, 1); band_ = smooth(.074 - .05 * smooth(.08, .30, 1.03 - z), .068 - .05 * smooth(.08, .30, 1.03 - z), np.abs(y - yb + .006 * np.sin(z * 60))) * smooth(.30, .27, 1.03 - z + .02 * np.sin(y * 90)); band_ = fr * np.maximum(band_, .9 * drips(c, x * 1. + z, y, .300, 9, .042, .10) * (z > .93)); solid(c, spray(c, band_, .92, 12), INK, 0, .5)
        sk = fr * skull(x - .004, z - .820, .062, .0015) * (y > .45); solid(c, fr * (y > .45) * disk(x - .004, z - .820, .078) , INK, 0, .45); solid(c, sk, BONEP, 0, .4)
        ck = np.abs(c.n(V3(9, 9, 9), 3, 41) - .5); ck = fr * smooth(.0045, .002, ck) * smooth(.50, .56, c.n(4, 2, 44)); solid(c, ck, V3(.02, .02, .022), 0, .2, h=-.0015)
        tp = np.maximum(rect(*turn2(x - .055, z - .985 + .0, 34), .085, .019), rect(*turn2(x - .075, z - .965, -58), .062, .018)) * (y > .40); tp = np.maximum(tp, (x < 0) * sd * rect(*turn2(Z - .07, Y - .10, 62), .075, .020)); tp = np.maximum(tp, (x > 0) * sd * rect(*turn2(Z + .04, Y + .10, -20), .080, .020)); tape(c, fr * tp)
        wear(c, .75, V3(.30, .28, .27), 11, (18, 90)); solid(c, smooth(.010, .006, e) * fr, V3(.55, .53, .50), 0, .2); solid(c, ~fr * 1., V3(.10, .095, .10) * (.7 + .5 * n)[..., None], 0, .2); splat(c, V3(.10, .08, .06), 71, .68, 9., run=.6); q = smooth(.50, .72, c.n(V3(40, 5, 40), 4, 77, 1.1)) * fr; c.put(q * .35, V3(.20, .11, .06), 0, .2); c.albedo *= (.86 + .28 * c.n(90, 3, 78))[..., None]; dirt(c, .8)
    elif t == 'panel': u, v = sheet_uv(c); zone(c, c.ones, 0, .88, .5); solid(c, smooth(.012, .010, np.abs(v - .055 + u * .25)), BONEP, 0, .45); solid(c, spray(c, bolt(u, v - .10, .05), .9), INK, 0, .4); wear(c, .8, V3(.30, .28, .27), 5, (16, 80)); fray(c, .6); dirt(c, .5)
    elif t == 'nose': zone(c, c.ones, 0, .7, .4); g = (c.L[..., 2] > .008) * rect(c.L[..., 0], c.L[..., 1], .036, .046); solid(c, g, V3(.02, .02, .025), 0, .2); solid(c, g * (loop(c, c.L[..., 1] / .018) < .16), STEEL * .7, .5, .4); wear(c, .6, V3(.3, .28, .27)); dirt(c, .5)
    elif t == 'lamp':
        d = c.data; p = c.P - d['mid']; ax_ = d['ax']; h = p @ ax_; q = p - h[..., None] * ax_; e1 = nrm3(np.cross(UP, ax_)); X, Y = q @ e1, q @ np.cross(ax_, e1); r = np.hypot(X, Y); a = np.arctan2(Y, X) / (2 * PI); steel(c, 1.2, .35, chrome=.85); inn = c.v > (.66 if k == 0 else .52); solid(c, (c.v < .40) * 1., INK * 1.4, 0, .4)
        if k == 0: rb = smooth(.12, .05, loop(c, X / .016)) * .14; solid(c, inn * 1., V3(1, .95, .78)[None, None] * (1 - rb - .22 * smooth(.02, .062, r))[..., None], 0, .9); neon(c, inn * 1.)
        else: solid(c, inn * 1., V3(.10, .10, .12) * (1.2 - 8 * r.clip(0, .1))[..., None], .3, .6); sh = inn * smooth(.46, .5, c.n(V3(30, 30, 30), 2, 5)) * smooth(.034, .040, r + .010 * np.sin(a * 44)); solid(c, sh, V3(.62, .68, .74), .5, .9); solid(c, inn * disk(X, Y, .011), V3(.5, .32, .12), .4, .6)
        wear(c, .3, STEEL, 4); dirt(c, .3)
    elif t == 'screen': u, v = sheet_uv(c); solid(c, c.ones, V3(.075, .080, .10) * (.8 + .5 * c.n(5, 3, 2))[..., None], .15, .9); st = smooth(.012, .0, np.abs(np.mod(u + v * .7, .16) - .05) - .012); c.put(st * .35, V3(.26, .29, .34), .3, .9); r = np.hypot(u - .035, v - .10); a = np.arctan2(u - .035, v - .10) / (2 * PI); ck = np.maximum(smooth(.0016, .0006, np.abs(loop(c, a * 9 + .10 * np.sin(r * 70)) * r * .70)) * (r < .13), smooth(.0016, .0006, np.abs(r - .030 - .006 * np.sin(a * 50))) ); solid(c, ck, V3(.72, .76, .82), 0, .5); solid(c, smooth(.007, .004, border(c)), V3(.42, .45, .5), 0, .6); tape(c, rect(*turn2(u + .10, v - .06, 50), .07, .017)); dirt(c, .35)
    elif t == 'coil':
        d = c.data; a = np.arctan2(z - d['mid'][2], x - d['mid'][0]); n = 58; w = np.mod(a / (2 * PI) * n + .35 * c.u * 2, 1); rb = np.sin(PI * w) ** .7; tone = (.70 + .45 * c.n(24, 3, 3) + .25 * (np.mod(np.floor(a / (2 * PI) * n + .35 * c.u * 2) * .618, 1) - .5))[..., None]; solid(c, c.ones, V3(.72, .34, .16) * tone, .75, .65); c.albedo *= (.34 + .74 * rb)[..., None]; c.height += .0035 * rb; burn = smooth(.50, .68, c.n(7, 4, 9, 1.3)); c.put(burn * .7, V3(.10, .06, .06), .3, .3); grn = smooth(.60, .72, c.n(9, 4, 21, 1.2)); c.put(grn * .55, V3(.16, .34, .27), .1, .2); heat(c, (.55 + .45 * rb) * smooth(-.6, .9, -(y - d['mid'][1]) / d['a'] + .25 * (np.hypot(x - d['mid'][0], z - d['mid'][2]) < d['r']))); dirt(c, .35)
    elif t in ('cclamp', 'cspoke', 'yokep', 'rack'): solid(c, c.ones, V3(.115, .108, .125), .2, .45); (solid(c, stripes(c.L[..., 0] + c.L[..., 1], .05, .5) * (np.abs(c.L[..., 2]) < .1), V3(.78, .58, .12), 0, .4) if t == 'cclamp' else None); (heat(c, .5 * (c.L[..., 1] < 0) * smooth(.4, .1, np.abs(c.L[..., 0]) / .1)) if t == 'cspoke' else None); wear(c, .75, STEEL, 3, (14, 70)); dirt(c, .5)
    elif t == 'puck': r = np.hypot(x - c.data['mid'][0], z - c.data['mid'][2]); low = y < c.data['mid'][1] - .038; steel(c, .9, .4); solid(c, low * smooth(.056, .052, r), V3(.05, .03, .03)); lit(c, low * smooth(.006, .004, np.abs(r - .034)) * .8, V3(1, .46, .16)); heat(c, low * 1.); solid(c, (y > c.data['mid'][1] + .040) * smooth(.048, .046, r), CRIM * .8, 0, .5); wear(c, .5); dirt(c, .4)
    elif t == 'solenoid':
        h = y - c.data['mid'][1]; win = smooth(.026, .034, h) * smooth(.310, .302, h); solid(c, c.ones, V3(.12, .112, .13), .2, .5); w = np.mod(h / .0115 + c.u, 1); rb = np.sin(PI * w) ** .7; solid(c, win, V3(.76, .36, .17) * (.75 + .4 * c.n(22, 3, 4))[..., None], .75, .65); c.albedo *= (1 - win * (.62 - .70 * rb))[..., None]; c.height += win * .003 * rb; c.put(win * smooth(.52, .7, c.n(6, 4, 8, 1.3)) * .7, V3(.10, .055, .05), .3, .3); tp = win * smooth(.018, .016, np.abs(h - .205)); tape(c, tp, V3(.62, .50, .12)); heat(c, win * (1 - tp) * (.62 + .38 * rb) * smooth(.0, .10, h) * smooth(.34, .24, h)); wear(c, .4, STEEL, 3); grime(c, .5, 8)
    elif t == 'battery':
        X, Y, Zz = c.L[..., 0], c.L[..., 1], c.L[..., 2]; solid(c, c.ones, V3(.080, .078, .092) * (.75 + .5 * c.n(14, 4, 2))[..., None], 0, .4); sd = np.abs(X) > .12; c.height += .0022 * sd * smooth(.30, .20, loop(c, Zz / .043)) * (np.abs(Y) < .095); c.albedo *= (1 - .45 * sd * smooth(.36, .44, loop(c, Zz / .043)) * (np.abs(Y) < .095))[..., None]; lb = rect(Zz - .09, Y - .01, .055, .062) * sd; solid(c, lb, V3(.80, .60, .11), 0, .45); solid(c, lb * bolt(Zz - .09, Y - .01, .048), INK); solid(c, lb * smooth(.0, .002, np.abs(Zz - .09) - .049) + lb * smooth(.0, .002, np.abs(Y - .01) - .056), INK); fz = smooth(.55, .7, c.n(22, 4, 12)) * smooth(.03, .11, Y); solid(c, fz * .8, V3(.55, .66, .58), 0, .1); wear(c, .4, V3(.2, .19, .2)); grime(c, .6, 31)
    elif t == 'strap': cloth(c, V3(.60, .24, .07), sm=.2, stain=.7); w = np.abs(c.L[..., 2]); solid(c, smooth(.003, .002, np.abs(w - .014)), V3(.08, .07, .07), 0, .2); bk = rect(c.L[..., 0], c.L[..., 2], .040, .022) * (c.L[..., 1] > .12); solid(c, bk, STEEL * 1.1, .7, .6); dirt(c, .5)
    elif t == 'batlid': solid(c, c.ones, V3(.36, .06, .07), 0, .45); cc = np.hypot(np.mod(c.L[..., 2] + .14, .056) - .028, c.L[..., 0]); solid(c, smooth(.017, .015, cc), INK * 1.4, 0, .5); solid(c, smooth(.004, .003, np.abs(cc - .010)), V3(.3, .3, .3)); wear(c, .5, V3(.2, .19, .2)); grime(c, .5, 33)
    elif t == 'post': solid(c, c.ones, STEEL * 1.2, .8, .6); solid(c, smooth(.5, .3, c.v), V3(.6, .04, .05) if k > 0 else INK, 0, .4); solid(c, smooth(.55, .7, c.n(60, 3, 2)), V3(.55, .66, .58), 0, .1)
    elif t == 'jaw': solid(c, c.ones, V3(.72, .05, .06) if k == 0 else V3(.09, .085, .1), 0, .5); solid(c, smooth(-.012, -.016, c.L[..., 2]) * 0 + (c.L[..., 2] > .018), V3(.72, .40, .20), .8, .6); wear(c, .4)
    elif t == 'cable': solid(c, c.ones, (V3(.58, .045, .06), V3(.075, .07, .08), V3(.62, .42, .08))[k], 0, .5); tape(c, smooth(.045, .035, np.abs(c.v - .55)) * (k < 2)); solid(c, smooth(.95, .96, c.v), V3(.72, .40, .20), .8, .6); dirt(c, .4)
    elif t == 'seat':
        leather(c, V3(.095, .080, .085), sm=.4, wear=.8); top = y > .20; foam = np.maximum(poly2(x - .02, z + .10, [(-.05, -.03), (.0, .028), (.05, .010), (.032, -.026), (.0, -.045)], .003), poly2(x - .10, z + .39, [(-.035, -.02), (.0, .04), (.035, .0), (.01, -.04)], .003)) * top; solid(c, foam, V3(.72, .60, .34) * (.6 + .7 * c.n(90, 3, 3))[..., None], 0, .1, h=-.004); e = np.clip(foam * (1 - foam) * 4, 0, 1); c.albedo *= (1 - .6 * e)[..., None]
        for j, (px, pz, an, L) in enumerate(((.03, -.17, 24, .15), (.05, -.22, -58, .11), (.02, -.30, 6, .17), (.07, -.36, 78, .09), (.02, -.45, -14, .14))): tape(c, top * rect(*turn2(x - px, z - pz, an), L, .023, .001), V3(.56, .57, .60) if j % 3 != 1 else V3(.80, .14, .12), 9 + j); c.metal *= .6
        riv(c, z + 2, y - .195, .045, .006, 1., BRASS * 1.2); dirt(c, .5)
    elif t == 'frame': solid(c, c.ones, V3(.60, .57, .52) * (.75 + .4 * c.n(9, 4, 5))[..., None], 0, .3); wear(c, .9, RUST * 1.2, 3, (12, 60)); steel(c, .8, .9, smooth(.50, .62, c.n(8, 4, 7, 1.2)), chrome=.35); (tape(c, smooth(.05, .045, np.abs(c.v - .42))) if k < 2 else None); grime(c, .55, 9)
    elif t in ('crate', 'slat'): solid(c, c.ones, V3(.80, .53, .10) * (.72 + .38 * c.n(8, 4, 2))[..., None], 0, .4); fd = smooth(.45, .65, c.n(3, 3, 6)); c.put(fd * .45, V3(.86, .72, .38), 0, .25); wear(c, .6, V3(.38, .25, .06), 7, (15, 70)); dirt(c, .8, 63)
    elif t == 'amp':
        X, Y, Zz = c.L[..., 0], c.L[..., 1], c.L[..., 2]; k_ = tolex(c, c.ones, V3(.12, .16, .22), peel=.35); f = Zz > .068; g = f * rect(X, Y + .030, .088, .092); grille_cloth_ = (.8 + .2 * np.sin(X * 1500) * np.sin(Y * 1500)); solid(c, g, V3(.72, .62, .42) * grille_cloth_[..., None], 0, .1); solid(c, f * smooth(.003, .002, np.abs(np.maximum(np.abs(X) / .088, np.abs(Y + .030) / .092) - 1) * .09), BRASS * 1.4, .7, .7); p = f * rect(X, Y - .098, .088, .022); solid(c, p, V3(.70, .52, .24), .5, .6); solid(c, p * (np.hypot(np.mod(X + .088, .035) - .0175, Y - .098) < .010), INK, 0, .6); lit(c, f * disk(X - .072, Y - .098, .005, .001), V3(1, .1, .06)); solid(c, g * ring(X, Y + .03, .062, .003) * .6, V3(.3, .2, .1)); dirt(c, .5)
    elif t == 'record':
        r = np.hypot(*(np.linalg.norm(c.P - c.data['mid'], axis=-1), 0 * x)); R0 = .165 if k == 0 else .150; gv = .5 + .5 * np.sin(r * 2600); solid(c, c.ones, (V3(1.0, .74, .28) if k == 0 else V3(.045, .042, .05)) * (.78 + .22 * gv)[..., None], .9 if k == 0 else .1, .85); solid(c, (np.mod(r, .034) < .003) * 1., V3(.72, .5, .16) if k == 0 else V3(.02, .02, .02), .5, .8); solid(c, smooth(.052, .050, r), CRIM if k else BONEP, 0, .4); solid(c, smooth(.003, .002, np.abs(r - .040)), INK); solid(c, r < .006, INK); dirt(c, .25)
    elif t == 'neck': X, Y, Zz = c.L.transpose(2, 0, 1); f = Y > .008; wd = c.n(V3(60, 12, 60), 3, 2); solid(c, c.ones, V3(.50, .26, .10) * (.7 + .6 * wd)[..., None], 0, .5); solid(c, f * 1., V3(.10, .055, .035), 0, .5); solid(c, f * (np.abs(np.mod(Zz, .034) - .017) < .0018), STEEL * 1.5, .9, .7); solid(c, f * (np.abs(np.mod(Zz, .102) - .034) < .005) * (np.abs(X) < .006), BONEP); solid(c, f * (np.abs(np.mod(X + .0035, .007) - .0035) < .0008) * (np.abs(X) < .02), STEEL * 1.7, .9, .8); dirt(c, .3)
    elif t == 'head': solid(c, c.ones, V3(.09, .03, .04), 0, .7); X, Zz = c.L[..., 0], c.L[..., 2]; f = c.L[..., 1] > .004; solid(c, f * skull(X, Zz - .02, .022, .001), BONEP, 0, .5); wear(c, .5, V3(.5, .26, .1)); dirt(c, .3)
    elif t == 'pegs': solid(c, c.ones, STEEL * 1.4, .9, .8)
    elif t == 'bungee': solid(c, c.ones, CRIM if k == 0 else V3(.07, .065, .075), 0, .3); solid(c, stripes(c.vv + .02 * c.u, .024, .4), INK if k == 0 else V3(.75, .55, .1), 0, .3)
    elif t == 'pole': solid(c, c.ones, V3(.75, .73, .68), 0, .6)
    elif t == 'flag': cloth(c, V3(.86, .44, .07), sm=.12, stain=.6); u, v = c.S, c.T; m = spray(c, skull((v - .38) * .34, (.5 - u) * .17, .062, .0015), .9); solid(c, m, INK, 0, .2); fray(c, .8); dirt(c, .4)
    elif t == 'mirror': inn = c.v > .60; solid(c, c.ones, INK * 1.3, 0, .5); p = c.P - c.data['mid']; r = np.hypot(p[..., 0], p[..., 1]); a = np.arctan2(p[..., 1] - .012, p[..., 0] + .01); solid(c, inn * (r < .046), V3(.62, .68, .76) * (.8 + 3.5 * p[..., 1])[..., None].clip(.5, 1.2), .9, .95); solid(c, inn * smooth(.0012, .0006, np.abs(np.sin(a * 3.5 + 1)) * np.hypot(p[..., 0] + .01, p[..., 1] - .012) * .3) , V3(.06, .06, .07)); wear(c, .3)
    elif t == 'ignition': solid(c, c.ones, V3(.11, .105, .12), .1, .4); h = smooth(.018, .016, np.hypot(c.L[..., 0], c.L[..., 2]) + .003 * c.n(90, 2, 1)) * (c.L[..., 1] > .01); solid(c, h, V3(.015, .012, .015), 0, .1, h=-.006); solid(c, ring(c.L[..., 0], c.L[..., 2], .020, .002) * (c.L[..., 1] > .01), STEEL, .8, .6); wear(c, .9, STEEL * 1.2)
    elif t == 'spark': solid(c, c.ones, (V3(.85, .10, .08), V3(.88, .66, .10), V3(.22, .42, .75))[k], 0, .5); solid(c, smooth(.80, .82, c.v), V3(.85, .48, .24), .9, .8)
    elif t == 'boot': solid(c, c.ones, V3(.06, .056, .065), 0, .35); rb = ridge(c.vv / .018); c.height += .003 * rb; c.albedo *= (.55 + .6 * rb)[..., None]; dirt(c, .5)


# ================================================================== SMALL PROPS
class Panel:
    """Thick plate with a shaped opening. hole(c, q) = radius towards direction (c, q); rows (z, kind, inset): kind 0 follows
    the opening, kind 1 the outer rectangle (corners cut by `cut`)."""
    fold = False

    def __init__(s, o, R, w, h, hole, rows, part, tag, at=(0, 0), cut=0., n=32, bend=None, **data):
        s.o, s.R, s.w, s.h, s.at, s.hole, s.rows_, s.cut, s.bend = A_(o, float), I3 if R is None else A_(R, float), w / 2, h / 2, at, hole, rows, cut, bend; s.part, s.tag, s.side, s.sign = part, tag, 0, 1; s.data = dict(crease=32., o=s.o, R=s.R, dim=(w, h), face=s.R[:, 2]); s.data.update(data)
        L = [abs(b[0] - a[0]) + abs(b[2] - a[2]) + (.35 * min(w, h) if a[1] != b[1] else 0) for a, b in zip(rows[:-1], rows[1:])]; s.prof_t = np.r_[0, np.cumsum(L)] / sum(L)
        cs = [(x * (s.w - i * cut), y * (s.h - (1 - i) * cut)) for x in (-1, 1) for y in (-1, 1) for i in ((0, 1) if cut else (0,))]; a = np.sort(np.r_[np.linspace(0, 1, n + 1), [np.mod(np.arctan2(y - at[1], x - at[0]) / (2 * PI) + .25, 1) for x, y in cs]]); s.u_lines = a[np.r_[True, np.diff(a) > 2e-4]]; s.nu, s.nv = len(s.u_lines) - 1, len(rows) - 1

    def __call__(s, U, V):
        U, V = np.broadcast_arrays(A_(U, float), A_(V, float)); a = 2 * PI * U - PI / 2; c, q = np.cos(a), np.sin(a); sd = lambda d, lim, x0: np.where(np.abs(d) > 1e-9, (np.sign(d) * lim - x0) / np.where(np.abs(d) > 1e-9, d, 1), 1e9)
        def out(i):
            r = np.minimum(sd(c, s.w - i, s.at[0]), sd(q, s.h - i, s.at[1]))
            if s.cut: k = np.abs(c) + np.abs(q); r = np.minimum(r, (s.w + s.h - s.cut - 1.4142 * i - np.sign(c) * s.at[0] - np.sign(q) * s.at[1]) / k)
            return r
        h = s.hole(c, q); rr = np.stack([h + i if k == 0 else out(i) for _, k, i in s.rows_]); z = A_([r[0] for r in s.rows_]); j = np.clip(np.searchsorted(s.prof_t, V, 'right') - 1, 0, len(z) - 2); f = (V - s.prof_t[j]) / (s.prof_t[j + 1] - s.prof_t[j]); g = lambda k: np.take_along_axis(rr, k[None], 0)[0]; r = g(j) * (1 - f) + g(j + 1) * f
        P = s.o + np.stack([s.at[0] + r * c, s.at[1] + r * q, z[j] * (1 - f) + z[j + 1] * f], -1) @ s.R.T; return P if s.bend is None else s.bend(P)

    def disp(s, U, V): return np.zeros(np.shape(U))


def oval(a, b, n=4.): return lambda c, q: (np.abs(c / a) ** n + np.abs(q / b) ** n) ** (-1 / n)
def hoop(pts, r, part, tag, nv, nu=4, ref=(0, 1, 0), it=1, **data): g = polyline(list(pts) + [pts[0]], it); return tube(lambda t: g(np.mod(t, 1)), A=r, ring=True, ref=ref, nu=nu, nv=nv, part=part, tag=tag, data=dict(data))
def boxloop(a, b, r):
    """rounded rectangle path in a plane: half sizes a, b and corner cut r -> [(p, q)]."""
    return [(0, -b), (a - r, -b), (a, -b + r), (a, b - r), (a - r, b), (-a + r, b), (-a, b - r), (-a, -b + r), (-a + r, -b)]
def glow(c, m, v=1., sm=.7): zone(c, m, 1, v, sm); c.neon = np.maximum(c.neon, np.clip(m, 0, 1)); c.metal *= 1 - np.clip(m, 0, 1)
def padlock(p, R, w, part): p = A_(p, float); return [slab(p, (w, w * .92, w * .42), part, 'lockb', R=R, b=w * .07, r=w * .16, ts=1.3), tube(polyline([p + R @ (V3(x, y, 0) * w) for x, y in ((-.32, .40), (-.32, .80), (-.12, 1.02), (.12, 1.02), (.32, .80), (.32, .40))], 1), A=w * .085, ref=tuple(R[:, 2]), nu=6, nv=7, part=part, tag='shackle')]


def kit_paint(c):
    """iron, tape, cable and lock paint the four small props share. True when painted."""
    t, k = c.tag, c.data.get('k', 0)
    if t == 'lockb': steel(c, 1., .5, chrome=.6); solid(c, (c.L[..., 2] > 0) * bolt(c.L[..., 0], c.L[..., 1] - .1 * c.data['dim'][1], c.data['dim'][1] * .34, .0008), INK, 0, .4); wear(c, .5, STEEL * 1.4); dirt(c, .4)
    elif t in ('shackle', 'wirecage', 'rodd'): steel(c, 1.25, .55, chrome=.8); dirt(c, .4)
    elif t == 'spike': steel(c, 1.35, .15, chrome=.9); solid(c, smooth(.22, .16, c.v), INK, 0, .4)
    elif t == 'hose': solid(c, c.ones, (V3(.065, .06, .07), V3(.50, .04, .06), V3(.62, .43, .08))[k], 0, .45); c.height += .0008 * ridge(c.vv / .012); tape(c, smooth(.05, .04, np.abs(c.v - .5)), V3(.45, .46, .49)); solid(c, smooth(.95, .96, c.v), V3(.80, .44, .22), .9, .8); dirt(c, .4)
    elif t == 'chain': steel(c, 1., .6, chrome=.75); dirt(c, .4)
    elif t == 'iron': solid(c, c.ones, V3(.115, .108, .125) * (.8 + .4 * c.n(20, 4, 4))[..., None], .2, .42); wear(c, .85, STEEL, 3, (14, 70)); splat(c, RUST * .8, 7, .66, 12., run=.6); dirt(c, .5)
    elif t == 'grip': solid(c, c.ones, V3(.07, .065, .075), 0, .35); a = np.mod(c.vv / .016 + c.u, 1); c.height += .0016 * np.sin(PI * a); c.albedo *= (1 - .5 * np.exp(-((a - .04) / .06) ** 2))[..., None]; solid(c, smooth(.06, .05, np.abs(c.v - .2)) + smooth(.06, .05, np.abs(c.v - .8)), CRIM, 0, .4); wear(c, .3, V3(.25, .22, .2)); dirt(c, .4)
    else: return False
    return True


# ------------------------------------------------------------------ bootleg tape: a cassette with a face; the reels are its eyes
EYE = .098
def bootleg_tape():
    S = []; c = 'Case'; hole = oval(.186, .064, 5.); dn = dents([((.27, .17, .045), (-.030, -.022, -.012), .055), ((-.27, -.17, .045), (.012, .016, -.008), .05), ((-.26, .10, .045), (.004, 0, -.010), .07)])
    sh = Panel((0, 0, 0), None, .545, .345, hole, [(.003, 0, 0), (.038, 0, 0), (.044, 0, .006), (.044, 1, .007), (.037, 1, 0), (0, 1, 0)], c, 'shell', at=(0, .022), cut=.018, n=30, bend=dn, ts=2.4, tu=.42); back = np.diag([-1., 1, -1]); S += [sh, Inst(sh, c, back)]
    S.append(slab((0, .022, 0), (.385, .140, .005), c, 'glow', b=.001, ts=.35))
    jaw = Prism((0, -.124, 0), None, .335, .080, [(.030, 0), (.052, .0), (.058, .006), (.058, None)], c, 'jaw', r=.004, ts=1.7, taper=lambda z: (1 + 0 * z, 1 + 0 * z), bend=lambda P: P * np.stack([1 - .14 * np.clip((P[..., 1] + .164) / .08, 0, 1), 1 + 0 * P[..., 0], 1 + 0 * P[..., 0]], -1)); S += [jaw, Inst(jaw, c, back)]
    # reels: pack of tape, toothed hub; both faces
    for part, x, r in (('ReelL', -EYE, .084), ('ReelR', EYE, .056)):
        o = V3(x, .022, 0); G = [turned(o, FWD, [(.004, r), (.014, r), (.017, r - .004), (.017, .036), (.034, .034), (.036, .030), (.036, .0215), (.020, .0205), (.020, .001)], part, 'reel', nu=20, mid=o, r=r, k=int(x > 0), face=FWD, ts=.9)]
        if part == 'ReelL': tooth = slab(o + V3(0, .0175, .028), (.0065, .011, .015), part, 'tooth', b=.0015, ts=1.2)
        t0 = Inst(tooth, part, None, o - V3(-EYE, .022, 0)) if part == 'ReelR' else tooth; G += [t0] + [Inst(tooth, part, rot(FWD, q), o - rot(FWD, q) @ V3(-EYE, .022, 0)) for q in range(60, 360, 60)]
        S += G + [Inst(g, part, back, o - back @ o) for g in G]
    # wire cage: hoops round the case, one cut open and bent away
    a, b, d = .305, .195, .072; w = .0056
    v0 = hoop([(-.235, y, z) for z, y in boxloop(d, b, .020)], w, c, 'wirecage', 16, ref=(1, 0, 0), ts=.45); S += [v0] + [Inst(v0, c, None, (x, 0, 0)) for x in (.115, .355, .470)]
    h0 = hoop([(x, .135, z) for x, z in boxloop(a, d, .022)], w, c, 'wirecage', 16, ts=.45); S += [h0, Inst(h0, c, None, (0, -.235, 0))]
    fr = hoop([(x, y, d) for x, y in boxloop(a, b, .030)], w * 1.35, c, 'wirecage', 18, ref=(0, 0, 1), k=1, ts=.45); S += [fr, Inst(fr, c, None, (0, 0, -2 * d))]
    S.append(wire([(0, b, d), (.004, .150, d + .004), (.018, .115, d + .035), (.050, .100, d + .060)], w, c, 'wirecage', nv=6, nu=4)); S.append(wire([(0, -b, d), (-.002, -.140, d + .002), (-.022, -.095, d + .028)], w, c, 'wirecage', nv=5, nu=4))
    for x in (1, -1): S.append(slab((.272 * x, -.150, 0), (.075, .070, .124), c, 'foot', b=.010, r=.012)) if x > 0 else S.append(Inst(S[-1], c, FLIP))
    # strap on two rings, a lock, spilled tape
    pin = hoop([(.300 + .0 * z, .205 + y, z) for z, y in boxloop(.030, .014, .010)], .0042, c, 'wirecage', 9, ref=(1, 0, 0), k=2); S += [pin, Inst(pin, c, FLIP)]
    path = polyline([(-.300, .200, .0), (-.318, .285, .010), (-.215, .365, .035), (-.02, .372, .050), (.175, .350, .030), (.312, .290, .008), (.300, .200, .0)], 2)
    st = Sheet(lambda s, t: path(np.clip(A_(t, float), 0, 1)) + np.stack(np.broadcast_arrays(.010 * np.sin(7 * A_(t, float)) * (A_(s, float) - .5), 0 * A_(t, float), (A_(s, float) - .5) * .046), -1), .0022, c, 'strap', nu=4, nv=14, cluster=0., pu=60, pv=60, data=dict(outward=False, crease=60, ts=.7)); st.flip = 1 if (st(A_(.25), A_(.5)) - st(A_(.75), A_(.5)))[1] > 0 else -1; S.append(st)
    q = path(np.array(.70)); S.append(slab(q + V3(0, .002, 0), (.040, .011, .060), c, 'buckle', R=euler(0, 0, -9), b=.003))
    S += padlock((.235, -.052, d + .016), euler(0, 0, -8), .050, c)
    rp = polyline([(-.045, -.160, .020), (-.060, -.225, .050), (.010, -.245, .062), (.030, -.205, .030), (-.020, -.200, .012), (-.050, -.270, .020), (.040, -.320, .040)], 2); S.append(Sheet(lambda s, t: rp(np.clip(A_(t, float), 0, 1)) + np.stack(np.broadcast_arrays(.004 * np.sin(9 * A_(t, float)), 0 * A_(t, float), (A_(s, float) - .5) * .017), -1), .0011, c, 'ribbon', nu=2, nv=22, cluster=0., pu=60, pv=60, data=dict(outward=False, crease=70, two=True, ts=.5, whip=(0, .35, 0, .4)))); S[-1].u_lines = np.r_[0, .5, 1.]
    return S


def paint_tape(c):
    t, k = c.tag, c.data.get('k', 0)
    if t == 'wirecage': steel(c, 1.3, .55, chrome=.85); solid(c, smooth(.42, .55, c.n(14, 4, 4)) * .85, V3(.70, .50, .09), 0, .4) if k == 1 else None; dirt(c, .4); return
    if kit_paint(c): return
    if t == 'shell':
        x, y, z = c.L[..., 0], c.L[..., 1], c.L[..., 2]; fr = z > .036; n = c.n(12, 4, 3); solid(c, c.ones, V3(.070, .064, .078) * (.8 + .4 * n)[..., None], 0, .5); a = np.arctan2(y - .03, x); ray = fr * smooth(.02, .03, loop(c, a * 14 / PI) - .22); zone(c, ray * smooth(.34, .40, c.n(34, 4, 8)), 0, .9)
        ax = np.abs(x); head = np.maximum(smooth(1.02, .99, (ax / .222) ** 2.6 + (np.abs(y - .035) / .118) ** 2.6), smooth(.004, 0, ax - .150 - .1 * (y + .06)) * (y < .0)); m = fr * head; edge = fr * smooth(1.16, 1.13, (ax / .222) ** 2.6 + (np.abs(y - .035) / .118) ** 2.6); solid(c, edge, V3(.050, .045, .055), 0, .4); solid(c, m * smooth(.27, .33, c.n(40, 4, 12) + .1 * head), BONEP * (.86 + .24 * n)[..., None], 0, .4)
        e = np.hypot(np.maximum(ax - .122, 0), y - .022); sock = m * smooth(.082, .078, e); solid(c, sock, V3(.040, .035, .042), 0, .3); cr = np.maximum(line2(x, y, (.10, .150), (.075, .125), .0022, .0008), np.maximum(line2(x, y, (.075, .125), (.098, .112), .0022, .0008), line2(x, y, (.098, .112), (.080, .096), .0018, .0008))); solid(c, m * cr, INK); solid(c, m * poly2(ax, y, [(-.01, -.052), (.022, -.080), (.006, -.080), (-.01, -.072)], .001), INK)
        q = np.hypot(ax - .248, np.abs(y) - .150); solid(c, fr * smooth(.0125, .0115, q), STEEL * 1.2, .8, .6); solid(c, fr * (q < .010) * (np.minimum(np.abs((ax - .248) + (np.abs(y) - .15)), np.abs((ax - .248) - (np.abs(y) - .15))) < .0022), INK); solid(c, ~fr * (np.abs(z - .004) < .0025) * 1., INK * .5); hz = (~fr) * (np.abs(x) > .25) * stripes(y + z, .05, .5); zone(c, hz, 0, .85)
        tape(c, fr * rect(*turn2(x - .205, y - .118, -40), .085, .020)); tape(c, fr * rect(*turn2(x + .225, y + .100, 62), .060, .017), V3(.55, .56, .60)); wear(c, .75, V3(.34, .31, .30), 5, (30, 160)); ck = smooth(.0014, .0006, np.abs(c.n(V3(16, 16, 16), 3, 41) - .5) * .05) * smooth(.52, .56, c.n(7, 2, 44)); solid(c, fr * ck, INK * .4, 0, .2, h=-.001); inn = (np.abs(x) < .186) * (np.abs(y - .022) < .066) * ~fr; glow(c, inn * smooth(.044, .004, z) * .95); dirt(c, .6); dd = np.hypot(np.maximum(ax - .125, 0), y - .022) - .062; sp = fr * smooth(.040, .0, dd) ** 1.6; zone(c, sp * .75, 1, .95); c.neon = np.maximum(c.neon, sp * .85)
    elif t == 'jaw':
        x, y, z = c.L[..., 0], c.L[..., 1], c.L[..., 2]; n = c.n(14, 4, 3); f = z > .050; solid(c, c.ones, V3(.070, .064, .078), 0, .5); solid(c, f * smooth(.30, .36, c.n(40, 4, 12) + .06), BONEP * (.84 + .24 * n)[..., None], 0, .4); s = np.abs(np.mod(x + .0225, .045) - .0225); sl = f * smooth(.0036, .0022, np.abs(s - .0225)) * (np.abs(y) < .030) * (np.abs(x) < .125); gm = f * smooth(.0024, .0014, np.abs(y - .002 + .006 * np.cos(x * 40))) * (np.abs(x) < .13); q = np.maximum(sl, gm); solid(c, f * smooth(.0062, .0040, np.minimum(np.abs(s - .0225) + 9 * (np.abs(y) > .032), np.abs(y - .002 + .006 * np.cos(x * 40)))) * (np.abs(x) < .13), INK); wear(c, .6, V3(.34, .31, .30), 5, (30, 160)); dirt(c, .6); glow(c, q)
    elif t == 'glow': r = np.minimum(np.hypot(c.x - EYE, c.y - .022), np.hypot(c.x + EYE, c.y - .022)); solid(c, c.ones, V3(.9, .9, .9)); glow(c, c.ones, .98); mid_ = np.hypot(c.x * .8, (c.y - .022) * 1.0); hot = smooth(.085, .01, mid_); c.albedo *= (1 - .12 * ridge(r / .006) * (1 - hot))[..., None]; c.put(hot * .85, V3(1, .97, .86), 0, .5)
    elif t == 'reel':
        d = c.data; p = c.P - d['mid']; r = np.hypot(p[..., 0], p[..., 1]); a = np.arctan2(p[..., 1], p[..., 0]); z = p[..., 2]; gv = c.n(V3(1, 1, 1), 2, 4); wv = .5 + .5 * np.sin(r * 2400); solid(c, c.ones, V3(.115, .062, .040) * (.65 + .4 * wv + .35 * smooth(.3, 1, np.cos(2 * a + r * 30)))[..., None], .15, .85); hub = r < .0365; solid(c, hub * 1., BONEP * 1.02, 0, .55); gl = (np.mod(a * 3 / PI, 1) > .30) * (np.mod(a * 3 / PI, 1) < .70) * (r > .040) * (r < .048) * (z < .02); glow(c, gl); inn = r < .0210; solid(c, inn * 1., INK); glow(c, inn * smooth(.0215, .017, r) * 1.); solid(c, hub * (r > .0215) * (np.abs(np.mod(a * 3 / PI, 1) - .5) < .07) * 1., CRIM); dirt(c, .25)
    elif t == 'tooth': solid(c, c.ones, BONEP, 0, .5)
    elif t == 'foot': solid(c, c.ones, V3(.115, .108, .125), .2, .42); solid(c, stripes(c.L[..., 0] + c.L[..., 1] + c.L[..., 2], .040, .5), V3(.78, .58, .12), 0, .4); wear(c, .85, STEEL, 3, (30, 140)); dirt(c, .5)
    elif t == 'strap': u, v = sheet_uv(c); cloth(c, V3(.62, .055, .075), sm=.2, weave=1400, stain=.7); solid(c, smooth(.0030, .0020, np.abs(np.abs(u) - .011)), BONEP, 0, .2); c.albedo *= (1 - .4 * smooth(.6, .9, ridge(v / .006)) * (np.abs(u) > .019))[..., None]; dirt(c, .5)
    elif t == 'buckle': steel(c, 1.2, .4, chrome=.8); solid(c, rect(c.L[..., 0], c.L[..., 2], .008, .021), INK, 0, .3); dirt(c, .4)
    elif t == 'ribbon': solid(c, c.ones, V3(.17, .085, .050) * (.7 + .8 * smooth(.2, 1, np.sin(c.vv * 60) * .5 + .5))[..., None], .3, .9)


# ------------------------------------------------------------------ heist core: a master reel in an iron drum
def heist_core():
    S = []; c, r = 'Case', 'Reel'; back = np.diag([-1., 1, -1])
    S.append(turned((0, 0, 0), FWD, [(.080, .128), (.088, .134), (.088, .154), (.078, .164), (.040, .164), (.034, .156), (-.034, .156), (-.040, .164), (-.078, .164), (-.088, .154), (-.088, .134), (-.080, .128), (.080, .128)], c, 'drum', nu=30, fold=2, face=None))
    def sec(s, t): a = PI / 2 + (A_(s, float) - .5) * np.radians(58) * (1 + .35 * (1 - A_(t, float))); q = .036 + (.138 - .036) * A_(t, float); return np.stack(np.broadcast_arrays(q * np.cos(a), q * np.sin(a), .076 + .006 * (1 - A_(t, float))), -1)
    sp = Sheet(sec, .006, c, 'spoke', nu=16, nv=2, cluster=0., pu=60, pv=60, data=dict(outward=False, crease=30, two=False)); sp.flip = 1 if (sp(A_(.25), A_(.5)) - sp(A_(.75), A_(.5)))[2] > 0 else -1
    hub = turned((0, 0, 0), FWD, [(.070, .050), (.090, .050), (.098, .042), (.098, .030), (.108, .024), (.110, .001)], c, 'hub', nu=16); G = [sp, Inst(sp, c, rot(FWD, 120)), Inst(sp, c, rot(FWD, 240)), hub]
    bl = turned((0, .146, .086), FWD, [(0, .0095), (.007, .0095), (.010, .006), (.010, .001)], c, 'bolt', nu=6, ts=1.3); G += [bl] + [Inst(bl, c, rot(FWD, q)) for q in range(45, 360, 45)]; S += G + [Inst(g, c, back) for g in G]
    # grips and their brackets, toggle latches, lugs, torn leads
    g0 = [tube(polyline([(.150, .085, 0), (.196, .092, 0), (.216, .070, 0), (.216, -.070, 0), (.196, -.092, 0), (.150, -.085, 0)], 1), A=.0110, ref=(0, 0, 1), nu=6, nv=10, part=c, tag='rodd'), tube(line_center((.216, .062, 0), (.216, -.062, 0)), A=.0150, ref=(0, 0, 1), nu=8, nv=2, part=c, tag='grip', capfrac=(.04, .04)), slab((.149, .087, 0), (.030, .036, .060), c, 'iron', b=.006), slab((.149, -.087, 0), (.030, .036, .060), c, 'iron', b=.006)]; S += g0 + flip(g0)
    lt = [slab((0, .166, .0), (.050, .016, .110), c, 'latch', b=.004), slab((0, .178, .028), (.026, .012, .060), c, 'iron', R=euler(-8), b=.003, k=1)]
    for q in (28, -28, 152, 208): S += [lt[0], lt[1]] if q == 28 else about(lt, c, (0, 0, 0), rot(FWD, q - 28))
    for h in lt: place(h, rot(FWD, 28), V3(0, 0, 0))
    ey = hoop([(x, .186 + y, 0) for x, y in boxloop(.024, .022, .012)], .0070, c, 'rodd', 10, ref=(0, 0, 1)); S.append(ey)
    S.append(wire([(-.040, -.152, -.03), (-.060, -.190, -.02), (-.030, -.222, .02), (-.052, -.255, .05)], .0085, c, 'hose', nv=8, nu=5, k=1)); S.append(wire([(.025, -.152, -.03), (.030, -.190, -.03), (.068, -.215, -.005), (.060, -.240, .02)], .0070, c, 'hose', nv=8, nu=5, k=0)); S.append(wire([(-.005, -.152, .02), (.0, -.185, .03), (.018, -.200, .05)], .0060, c, 'hose', nv=6, nu=4, k=2))
    # the reel: two flanges with three round-cornered windows over a glowing pack
    S.append(turned((0, 0, 0), FWD, [(.048, .001), (.048, .120), (.040, .124), (-.040, .124), (-.048, .120), (-.048, .001)], r, 'pack', nu=24, fold=2, face=None))
    fl = Panel((0, 0, .050), None, .2, .2, lambda cc, q: .108 + 0 * cc, [(.0, 0, 0), (.010, 0, 0), (.010, 0, .017), (.0, 0, .017)], r, 'flange', n=24); fl.data['face'] = FWD; F = [fl]
    def arm(s, t): a = (A_(s, float) - .5); return np.stack(np.broadcast_arrays(a * (.046 + .030 * (2 * A_(t, float) - 1) ** 2), .022 + .092 * A_(t, float), .057), -1)
    am = Sheet(arm, .0040, r, 'arm', nu=4, nv=4, cluster=0., pu=60, pv=60, data=dict(outward=False, crease=30)); am.flip = 1 if (am(A_(.25), A_(.5)) - am(A_(.75), A_(.5)))[2] > 0 else -1; F += [am, Inst(am, r, rot(FWD, 120)), Inst(am, r, rot(FWD, 240)), turned((0, 0, 0), FWD, [(.050, .034), (.064, .032), (.066, .001)], r, 'arm', nu=12, k=1)]; S += F + [Inst(f, r, back) for f in F]
    return S


def paint_core(c):
    t, k = c.tag, c.data.get('k', 0); x, y, z = c.x, c.y, c.z; r = np.hypot(x, y); a = np.arctan2(y, x)
    if kit_paint(c): return
    if t == 'drum':
        solid(c, c.ones, V3(.135, .128, .145) * (.75 + .5 * c.n(16, 4, 4))[..., None], .25, .45); out = r > .150; fc = (np.abs(z) > .082) * 1.; hz = fc * stripes(a * .148, .0580, .5, .04); zone(c, hz * smooth(.32, .40, c.n(36, 4, 8)), 0, .88); mid_ = out * (np.abs(z) < .032); zone(c, mid_ * smooth(.30, .40, c.n(30, 4, 9)), 0, .8); solid(c, mid_ * smooth(.0030, .0018, np.abs(np.abs(z) - .022)), BONEP, 0, .4); vs = mid_ * (loop(c, a * 18 / PI) < .17) * (np.abs(z) < .013) * (np.abs(np.sin(a)) > .75); solid(c, vs, V3(.02, .015, .015)); glow(c, vs * .9)
        inn = r < .129; solid(c, inn * 1., V3(.10, .09, .10)); glow(c, inn * smooth(.082, .02, np.abs(z)) * .55, .8); wear(c, .9, STEEL * 1.1, 5, (25, 120)); splat(c, RUST * .7, 9, .66, 14., run=.5); dirt(c, .55)
    elif t == 'spoke': solid(c, c.ones, V3(.135, .128, .145) * (.75 + .5 * c.n(16, 4, 4))[..., None], .25, .45); d = border(c); steel(c, 1.1, .3, smooth(.007, .006, d)); solid(c, c.front * bolt(x, y - .094, .027, .0008), BONEP, 0, .4); wear(c, .35, STEEL * 1.1, 15, (25, 120)); dirt(c, .5)
    elif t == 'hub': steel(c, 1.1, .35, chrome=.75); solid(c, (z > .088) * (r < .041) * (r > .031), INK, 0, .4); solid(c, (z > .09) * smooth(.0305, .0295, r), CRIM * .95, 0, .5); solid(c, (z > .1) * skull(x, y - .001, .0215, .0008), BONEP, 0, .45); q = np.hypot(np.mod(a * 3 / PI + .5, 1) - .5, 0) * .036; solid(c, (z > .09) * smooth(.0040, .0032, np.hypot(q, r - .036)), STEEL * 1.4, .8, .7); wear(c, .5, STEEL * 1.2); dirt(c, .4)
    elif t == 'bolt': steel(c, 1.3, .5, chrome=.8); dirt(c, .3)
    elif t == 'latch': steel(c, 1.1, .5, chrome=.7); solid(c, stripes(c.L[..., 2] + c.L[..., 0], .030, .5) * (np.abs(c.L[..., 2]) > .032), CRIM, 0, .4); wear(c, .7, STEEL * 1.2); dirt(c, .4)
    elif t == 'pack': wv = .5 + .5 * np.sin(r * 1300); swirl = smooth(.15, .85, .5 + .5 * np.sin(3 * a + r * 46)); solid(c, c.ones, V3(.12, .05, .03)); glow(c, c.ones); c.albedo *= ((.52 + .50 * swirl) * (.82 + .18 * wv))[..., None]; side = np.abs(z) < .041; c.albedo *= np.where(side, .75 + .25 * np.sin(z * 900), 1)[..., None]; hot = smooth(.100, .045, r + .012 * np.sin(3 * a + r * 46)) * (np.abs(z) > .045); c.put(hot * .92, V3(1, .97, .88), 0, .8); heat(c, .28 * swirl)
    elif t in ('flange', 'arm'): steel(c, 1.2, .2, chrome=.85); solid(c, (t == 'arm') * (k == 1) * smooth(.024, .023, r), INK, 0, .4); rr = np.abs(r - .1165); solid(c, (t == 'flange') * (loop(c, a * 12 / PI) < .10) * (rr < .004), INK); wear(c, .3); dirt(c, .2)


# ------------------------------------------------------------------ heist lock: an iron fuse cabinet with one burning tube
DOOR_H = V3(-.425, .70, .215); TUBE = V3(0, .705, .135)
def heist_lock():
    S = []; c, d, b = 'Case', 'Door', 'Bulb'; bd = dents([((.46, 1.31, .2), (-.03, -.035, -.03), .11), ((-.46, .12, .2), (.02, .02, -.03), .12), ((.46, .6, 0), (-.018, 0, 0), .22)])
    S.append(Prism((0, .70, -.02), None, .92, 1.22, [(-.20, None), (-.20, .014), (-.186, 0), (.186, 0), (.20, .014), (.20, .040), (.188, .052), (-.095, .052), (-.095, None)], c, 'box', r=.030, seg=2, rows=2, bend=bd))
    S.append(slab((0, 1.333, .0), (1.00, .050, .49), c, 'roof', b=.014, r=.03, bend=dents([((.5, 1.33, .24), (-.02, -.04, -.02), .13)]))); sk = slab((.36, .045, -.01), (.15, .090, .47), c, 'skid', b=.012); S += [sk, Inst(sk, c, FLIP)]
    ins = turned((.27, 1.352, -.03), UP, [(0, .070), (.014, .070), (.020, .040), (.034, .076), (.050, .070), (.056, .036), (.070, .066), (.086, .060), (.092, .032), (.106, .055), (.120, .048), (.126, .028), (.140, .030), (.152, .018), (.154, .001)], c, 'ceramic', nu=14, fold=2); S += [ins, Inst(ins, c, FLIP)]
    S.append(wire([(.27, 1.492, -.03), (.12, 1.44, -.02), (-.10, 1.405, .02), (-.27, 1.492, -.03)], .011, c, 'hose', nv=10, nu=5, k=0)); S.append(wire([(.27, 1.488, -.03), (.36, 1.50, -.12), (.40, 1.30, -.265), (.38, .90, -.262), (.36, .55, -.235)], .014, c, 'hose', nv=12, nu=5, k=1))
    lamp = [turned((0, 1.358, .13), UP, [(0, .050), (.022, .050), (.028, .040), (.028, .036), (.062, .034), (.082, .020), (.086, .001)], c, 'beacon', nu=12, fold=2)]; S += lamp
    for k, x in enumerate((-.42, -.21, .21, .42)): S.append(spike((x, 1.350, .205), (0, 1, .25), .085, .022, c, 'spike', nu=6, nv=1)) if k == 0 else S.append(Inst([s for s in S if s.tag == 'spike'][0], c, None, (x + .42, 0, 0)))
    # conduits down the sides, with straps
    S.append(tube(polyline([(.480, 1.30, -.08), (.484, 1.0, -.08), (.484, .30, -.08), (.480, .02, -.06)], 1), A=.021, ref=(0, 0, 1), nu=7, nv=5, part=c, tag='iron')); S.append(tube(polyline([(-.480, 1.30, -.02), (-.484, .80, -.02), (-.482, .52, -.02), (-.44, .42, -.02)], 1), A=.021, ref=(0, 0, 1), nu=7, nv=6, part=c, tag='iron')); st = slab((.482, 1.02, -.08), (.034, .040, .070), c, 'rodd', b=.006); S += [st, Inst(st, c, None, (0, -.62, 0)), Inst(st, c, FLIP, (0, -.05, .06))]
    # inside: bus bars, porcelain fuses, sockets with what is left of the glass
    bus = slab((.265, .70, -.100), (.050, .98, .018), c, 'bus', b=.003, ts=.8); S += [bus, Inst(bus, c, FLIP)]
    fu = turned((.265, .50, -.052), UP, [(-.075, .001), (-.075, .026), (-.045, .028), (-.042, .036), (.042, .036), (.045, .028), (.075, .026), (.075, .001)], c, 'fuse', nu=10, fold=2, mid=V3(.265, .50, -.052)); S.append(fu); S += [Inst(fu, c, None, (0, y, 0)) for y in (.20, .40)] + [Inst(fu, c, FLIP, (0, y, 0)) for y in (0, .40)]; S.append(Inst(fu, c, FLIP @ rot(FWD, 24), V3(-.27, .69, -.045) - FLIP @ rot(FWD, 24) @ V3(.265, .50, -.052)))
    up = [turned(TUBE + V3(0, .400, 0), UP, [(0, .066), (.012, .078), (.050, .078), (.062, .060), (.090, .040), (.090, .001)], c, 'socket', nu=14, fold=2, face=UP), slab(TUBE + V3(0, .455, -.13), (.070, .055, .22), c, 'iron', b=.008)]
    cy = lambda y0, sg, r: lambda s, t: TUBE + np.stack(np.broadcast_arrays(r * np.sin(2 * PI * A_(s, float)), y0 + sg * A_(t, float), r * np.cos(2 * PI * A_(s, float))), -1)
    hem = teeth(6, .035, .085, 7); hem[-1] = (1., hem[0][1]); up.append(Sheet(cy(.408, -1, .046), .0035, c, 'glass', t1=lambda s, xs=A_(hem).T: np.interp(s, *xs), nu=24, nv=2, cluster=0., pu=60, pv=60, data=dict(outward=False, crease=50))); up[-1].flip = 1 if (up[-1](A_(.25 * .5), A_(.3)) - up[-1](A_(1 - .25 * .5), A_(.3)))[0] * 1 > 0 else -1; up[-1].u_lines = np.unique(np.r_[A_(hem)[:, 0] / 2, 1 - A_(hem)[:, 0] / 2]); S += up
    S += [Inst(s, c, np.diag([1., -1, 1]) @ (rot(UP, 70) if s.tag != 'iron' else I3), TUBE - np.diag([1., -1, 1]) @ (rot(UP, 70) if s.tag != 'iron' else I3) @ TUBE) for s in up]
    S.append(wire([(.05, 1.16, -.08), (.13, 1.08, -.03), (.11, .92, .0), (.20, .86, -.07)], .009, c, 'hose', nv=8, nu=4, k=1)); S.append(wire([(-.05, .26, -.08), (-.14, .30, -.02), (-.10, .46, .01), (-.22, .55, -.07)], .009, c, 'hose', nv=8, nu=4, k=2)); S.append(wire([(.05, .26, -.08), (.12, .24, .02), (.16, .36, .04), (.12, .42, .06)], .008, c, 'hose', nv=8, nu=4, k=0))
    # the tube
    S.append(turned(TUBE, UP, [(-.405, .001), (-.405, .050), (-.340, .052), (-.300, .056), (0, .060), (.300, .056), (.340, .052), (.405, .050), (.405, .001)], b, 'tube', nu=16, face=None, ts=1.1)); S[-1].v_lines = None; del S[-1].v_lines
    # the door
    o = V3(0, .70, .222); hl = oval(.150, .395, 5.); S.append(Panel(o, None, .85, 1.14, hl, [(-.030, 0, 0), (.004, 0, 0), (.012, 0, .010), (.012, 0, .034), (0, 0, .040), (0, 1, .016), (-.010, 1, 0), (-.030, 1, 0)], d, 'door', cut=.03, n=36, bend=dents([((.40, 1.22, .22), (0, -.01, .022), .12), ((.30, .30, .22), (0, 0, -.018), .13)])))
    S.append(Panel(o - V3(0, 0, .030), rot(UP, 180), .85, 1.14, hl, [(0, 0, 0), (0, 1, 0)], d, 'doorin', cut=.03, n=36, ts=.5))
    gb = tube(polyline([(-.172, .93, .232), (-.12, .93, .262), (0, .935, .272), (.12, .93, .262), (.172, .93, .232)], 1), A=.0105, ref=(0, 1, 0), nu=6, nv=6, part=d, tag='rodd'); S += [gb, Inst(gb, d, None, (0, -.46, 0)), Inst(gb, d, rot(FWD, 6), V3(0, .70, 0) - rot(FWD, 6) @ V3(0, .93, 0))]
    for y in (1.08, .32): S.append(turned((DOOR_H[0], y - .055, DOOR_H[2] + .012), UP, [(0, .001), (0, .020), (.110, .020), (.110, .001)], d, 'iron', nu=8, face=None)) if y > 1 else S.append(Inst(S[-1], d, None, (0, -.76, 0)))
    ha = slab((.360, .70, .236), (.110, .090, .022), d, 'iron', b=.005); S.append(ha); S += padlock((.375, .610, .262), euler(0, 0, 6), .105, d)
    return S


def paint_lock(c):
    t, k = c.tag, c.data.get('k', 0); x, y, z = c.x, c.y, c.z; ax = np.abs(x)
    if kit_paint(c): return
    if t == 'box':
        X, Y, Z = c.L.transpose(2, 0, 1); front = Z > .184; back = Z < -.186; inside = (np.abs(X) < .409) & (np.abs(Y) < .559) & ~back & ~(Z > .195); side = (np.abs(X) > .42) & ~front & ~back & ~inside; n = c.n(9, 4, 4); solid(c, c.ones, V3(.155, .150, .165) * (.72 + .55 * n)[..., None], .25, .42); band_ = side * (np.abs(Y + .30) < .12); solid(c, band_ * stripes(Z + Y, .13, .5, .02) * smooth(.30, .40, c.n(24, 4, 6)), V3(.76, .55, .10), 0, .4); zone(c, side * (Y > -.14) * smooth(.30, .36, c.n(16, 4, 9)), 0, .82)
        lv = side * rect(np.abs(Z), Y - .36, .115, .10) * (loop(c, Y / .044) < .20); solid(c, lv, V3(.02, .015, .015), 0, .1, h=-.004); heat(c, lv * .9); sk = side * skull(np.sign(X) * Z, Y - .08, .10, .0025); solid(c, spray(c, sk, .85), BONEP, 0, .3); riv(c, Y + 2, np.abs(np.abs(Z) - .165), .12, .011, side * 1., STEEL); riv(c, X + 2, np.abs(np.abs(Y) - .57), .12, .011, back * 1., STEEL); jb = back * rect(X, Y - .1, .20, .22, .003); solid(c, jb, V3(.10, .095, .11), .2, .4); solid(c, back * bolt(X, Y - .1, .16, .003), V3(.80, .60, .11), 0, .4)
        solid(c, inside * 1., V3(.105, .098, .105) * (.7 + .6 * n)[..., None], .1, .3); so = inside * smooth(.42, .08, np.hypot(X, (Y) * .62)); c.put(so * .75, V3(.030, .022, .022), 0, .1); heat(c, inside * smooth(.36, .02, np.hypot(X, np.maximum(np.abs(Y) - .30, 0))) ** 1.5 * .30); wear(c, .8, STEEL, 5, (16, 80)); ru = smooth(.55, .72, c.n(V3(20, 3, 20), 5, 12, 1.2)) * ~inside; c.put(ru * .75, RUST * .95, 0, .15); dirt(c, .6)
    elif t in ('roof', 'skid'): solid(c, c.ones, V3(.135, .128, .145) * (.75 + .5 * c.n(9, 4, 4))[..., None], .25, .42); (zone(c, smooth(.30, .38, c.n(16, 4, 9)) * 1., 0, .74) if t == 'roof' else None); (riv(c, x + 2, np.abs(np.abs(z) - .215), .10, .010, (y > 1.355) * 1., STEEL) if t == 'roof' else None); (solid(c, (z > .24) * stripes(x + y, .10, .5, .02), V3(.76, .55, .10), 0, .4) if t == 'roof' else None); wear(c, .9, STEEL, 5, (16, 80)); c.put(smooth(.52, .70, c.n(8, 5, 12, 1.2)) * .7, RUST * .95, 0, .15); dirt(c, .6)
    elif t == 'ceramic': solid(c, c.ones, V3(.80, .74, .62) * (.8 + .3 * c.n(14, 4, 3))[..., None], 0, .8); solid(c, smooth(.90, .92, c.v), STEEL * 1.2, .8, .7); solid(c, smooth(.09, .07, c.v), INK * 1.5, .3, .4); cr = smooth(.0024, .001, np.abs(c.n(V3(20, 20, 20), 3, 41) - .5) * .05) * smooth(.5, .56, c.n(9, 2, 4)); solid(c, cr, INK); splat(c, V3(.09, .06, .045), 5, .62, 14.); dirt(c, .6)
    elif t == 'beacon': gl = smooth(.42, .46, c.v); steel(c, .9, .5); solid(c, gl, V3(.75, .05, .04), 0, .9); c.neon = np.maximum(c.neon, gl * .45); heat(c, gl * .9); solid(c, gl * (loop(c, c.u * 6) < .06), INK, 0, .4); dirt(c, .3)
    elif t == 'bus': solid(c, c.ones, V3(.80, .40, .20) * (.7 + .4 * c.n(20, 4, 4))[..., None], .85, .6); q = np.abs(np.mod(c.L[..., 1] + .5, .1) - .05); solid(c, (c.L[..., 2] > 0) * smooth(.012, .010, np.hypot(q, c.L[..., 0])), STEEL * 1.3, .9, .7); c.put(smooth(.5, .7, c.n(12, 4, 7, 1.2)) * .7, V3(.15, .32, .26), .1, .2); heat(c, .16); dirt(c, .4)
    elif t == 'fuse': h = np.abs(c.v - .5); solid(c, c.ones, BONEP * (.85 + .2 * c.n(20, 3, 3))[..., None], 0, .7); solid(c, smooth(.24, .25, h), BRASS * 1.4, .8, .7); lit(c, smooth(.07, .06, np.abs(loop(c, c.u * 1 + .25))) * smooth(.10, .09, h), V3(1, .30, .08)); solid(c, smooth(.013, .010, np.abs(h - .20)), CRIM, 0, .5); c.put(smooth(.5, .7, c.n(16, 4, 9)) * .6, V3(.05, .035, .03), 0, .2)
    elif t == 'socket': solid(c, c.ones, BRASS * 1.35 * (.75 + .4 * c.n(16, 4, 3))[..., None], .85, .7); solid(c, (c.v > .22) * (c.v < .48) * (loop(c, c.u * 14) < .16), BRASS * .4, .6, .4); solid(c, smooth(.72, .74, c.v), INK * 1.5, .3, .4); c.put(smooth(.45, .65, c.n(14, 4, 8)) * .55, V3(.06, .04, .03), .2, .2); heat(c, smooth(.4, 0., c.v) * .8); dirt(c, .3)
    elif t == 'glass': solid(c, c.ones, V3(.40, .36, .33), .15, .95); solid(c, smooth(.86, .95, c.v01), V3(.85, .88, .90), .1, .95); c.put(smooth(.6, .0, c.v01) * .8, V3(.06, .04, .035), 0, .6); heat(c, smooth(.5, .0, c.v01) * .5)
    elif t == 'tube':
        h = y - TUBE[1]; a = np.arctan2(x, z - TUBE[2]); n = c.n(V3(9, 5, 9), 4, 3, 1.4); solid(c, c.ones, V3(.9, .9, .9)); glow(c, c.ones, 1., .95); e = smooth(.27, .39, np.abs(h)); c.albedo *= (.74 + .30 * n - .25 * smooth(.35, .75, np.abs(n - .5) * 2))[..., None]; w_ = .22 * np.sin(h * 23.) + .5 * (n - .5); fil = np.maximum(.5 + .5 * np.cos(a - h * 104. + w_), .5 + .5 * np.cos(a + h * 57. + 1.3 + w_) - .02); hot = smooth(.86, .97, fil) * smooth(.36, .30, np.abs(h)); hz = smooth(.45, .95, fil) * smooth(.36, .30, np.abs(h)); c.albedo *= (.80 + .24 * hz)[..., None]; solid(c, hot, V3(1, .98, .90), 0, .9); c.neon = np.maximum(c.neon, 1. * (np.abs(h) < .39)); solid(c, e * .8, V3(.16, .07, .03), 0, .8); c.neon *= 1 - .75 * e; cap = np.abs(h) > .372; solid(c, cap * 1., BRASS * 1.3, .85, .7); c.neon *= ~cap; heat(c, .22 * (1. - cap)); st = smooth(.05, .03, np.abs(np.mod(a / PI + .75, 1) - .5)) * (np.abs(h) < .33); solid(c, st * .35, V3(1, 1, 1), 0, 1.)
    elif t == 'door':
        X, Y, Z = c.L.transpose(2, 0, 1); n = c.n(9, 4, 4); solid(c, c.ones, V3(.135, .128, .145), .2, .42); pt = c.s.prof_t; rim = (c.v < pt[4] - .004) * 1.; f = (c.v >= pt[4] - .004) * (c.v < pt[5] + .002) * 1.; zone(c, f * smooth(.28, .34, c.n(15, 4, 9) + .08), 0, .86); solid(c, rim * stripes(np.arctan2(Y * .6, X) * .24, .075, .5, .04), V3(.80, .58, .10), 0, .4); sk = f * skull(X, Y - .500, .047, .0016); solid(c, f * disk(X, Y - .500, .062, .002), INK, 0, .4); solid(c, sk, BONEP, 0, .4)
        for sx, dg in ((1, -14), (-1, 14)): solid(c, f * bolt(*turn2(X - .27 * sx, Y - .40, dg), .095, .002) * smooth(.28, .35, c.n(30, 3, 3)), V3(.80, .58, .10), 0, .4)
        dr = f * drips(c, X, Y, -.42, 7, .030, .13) * (np.abs(X) < .15); solid(c, dr * .9, V3(.05, .045, .05), 0, .5); zone(c, spray(c, f * ring(X - .29, Y + .33, .070, .009, .003), .85), 1, .95); zone(c, spray(c, f * np.maximum(line2(X, Y, (.24, -.38), (.34, -.28), .009, .003), line2(X, Y, (.24, -.28), (.34, -.38), .009, .003)), .85), 1, .95); riv(c, X + 2, np.abs(np.abs(Y) - .535), .10, .012, f, STEEL); riv(c, Y + 2, np.abs(np.abs(X) - .392), .10, .012, f, STEEL)
        tape(c, f * rect(*turn2(X + .29, Y + .20, 28), .10, .024)); tape(c, f * rect(*turn2(X + .28, Y + .20, -46), .09, .022), V3(.52, .53, .56)); ch = wear(c, .95, STEEL, 5, (16, 80)); ru = smooth(.53, .70, c.n(V3(24, 3, 24), 5, 12, 1.2)); c.put(ru * .8, RUST * 1.0, 0, .15); burn = f * smooth(.10, .0, np.maximum(np.abs(X) - .19, 0) + np.maximum(np.abs(Y) - .30, 0)); c.put(burn * .55 * smooth(.3, .6, c.n(12, 4, 6)), V3(.04, .03, .03), 0, .15); dirt(c, .6)
    elif t == 'doorin': X, Y, _ = c.L.transpose(2, 0, 1); solid(c, c.ones, V3(.12, .112, .125) * (.7 + .6 * c.n(9, 4, 4))[..., None], .2, .35); e = np.hypot(np.maximum(np.abs(X) - .12, 0), np.maximum(np.abs(Y) - .36, 0)); c.put(smooth(.22, .03, e) * .85, V3(.025, .018, .018), 0, .1); solid(c, smooth(.006, .004, np.abs(np.maximum(np.abs(X) / .40, np.abs(Y) / .545) - .95) * .4), STEEL * .6, .5, .4); wear(c, .6, RUST, 5, (16, 80)); dirt(c, .6)


# ------------------------------------------------------------------ stage light
PIN = V3(0, -.565, 0)
def stage_light():
    S = []; c, y, h = 'Clamp', 'Yoke', 'Head'
    # hook round a 50 mm pipe that runs along X through the origin
    hk = polyline([(0, -.075, .050), (0, -.020, .052), (0, .022, .040), (0, .043, .0), (0, .024, -.038), (0, -.006, -.043)], 2); S.append(tube(hk, A=.021, Bp=.0095, ref=(1, 0, 0), ex=6., nu=8, nv=12, part=c, tag='iron')); S.append(slab((0, -.072, .010), (.052, .040, .105), c, 'iron', b=.006)); S.append(rod((0, -.030, -.052), (0, -.075, -.110), .0075, c, 'rodd', nu=6, nv=1)); S.append(slab((0, -.080, -.117), (.050, .010, .020), c, 'rodd', R=euler(-52), b=.003)); S.append(rod((0, -.030, -.02), (0, -.09, -.02), .012, c, 'rodd', nu=6, nv=1))
    S.append(Prism((0, -.137, 0), rot(RIGHT, -90), .36, .235, [(-.046, None), (-.046, .020), (-.030, .0), (.026, .0), (.046, .026), (.046, None)], c, 'base', r=.035, seg=2, rows=1)); pl = slab((.182, -.135, 0), (.018, .034, .13), c, 'rodd', b=.005); S += [pl, Inst(pl, c, FLIP)]
    S.append(wire([(-.10, -.10, -.10), (-.13, -.04, -.12), (-.05, .035, -.075), (.06, .040, -.06), (.13, -.03, -.10), (.11, -.10, -.09)], .0060, c, 'safety', nv=14, nu=4)); S.append(wire([(.06, -.12, -.115), (.10, -.10, -.17), (.20, -.05, -.17), (.28, .02, -.10)], .0095, c, 'hose', nv=9, nu=5, k=0))
    # yoke: a turntable and two hollow arms
    S.append(turned((0, -.183, 0), -UP, [(0, .092), (.016, .092), (.022, .084), (.022, .001)], y, 'iron', nu=18, fold=2, face=-UP))
    arm = [(0, -.222, 0), (.110, -.222, 0), (.196, -.262, 0), (.216, -.350, 0), (.216, -.655, 0)]; S.append(tube(polyline([(-a_, b_, 0) for a_, b_, _ in arm[:0:-1]] + arm, 1), A=interp([0, .08, .3, .5, .7, .92, 1], [.050, .062, .050, .060, .050, .062, .050]), Bp=.0165, ref=(0, 0, 1), ex=5., nu=10, nv=18, part=y, tag='yoke', data=dict(crease=36)))
    kn = turned((.226, PIN[1], 0), RIGHT, [(0, .040), (.010, .040), (.012, .030), (.030, .034), (.034, .028), (.034, .001)], y, 'knob', nu=12, fold=2); S += [kn, Inst(kn, y, FLIP)]; hd = tube(polyline([(.232, -.30, .034), (.262, -.33, .034), (.262, -.43, .034), (.232, -.46, .034)], 1), A=.0075, ref=(0, 0, 1), nu=5, nv=6, part=y, tag='rodd'); S += [hd, Inst(hd, y, FLIP)]
    # head, lens towards +Z
    o = PIN; S.append(turned(o, FWD, [(-.235, .001), (-.235, .062), (-.222, .080), (-.200, .084), (-.195, .118), (-.180, .126), (-.166, .118), (-.150, .118), (-.145, .130), (-.128, .130), (-.123, .118), (-.108, .118), (-.103, .134), (-.086, .134), (-.081, .122), (-.060, .128), (-.045, .146), (.075, .146), (.085, .154), (.150, .154), (.160, .146), (.160, .132), (.120, .124)], h, 'barrel', nu=22, fold=2, face=None))
    S.append(turned(o, FWD, [(.118, .126), (.140, .112), (.156, .080), (.164, .040), (.166, .001)], h, 'lens', nu=22, fold=2, face=FWD, ts=1.2))
    tr = turned(o + V3(.146, 0, 0), RIGHT, [(-.012, .046), (.040, .046), (.050, .038), (.054, .001)], h, 'iron', nu=10); S += [tr, Inst(tr, h, FLIP)]
    ring_ = Prism(o + V3(0, 0, .160), None, .300, .300, [(-.010, .012), (-.010, 0), (.006, 0), (.006, .022), (-.010, .022)], h, 'frame', r=.03, seg=1, rows=1); S.append(ring_)
    def flap(w0, w1, L): return lambda s, t: np.stack(np.broadcast_arrays((A_(s, float) - .5) * (w0 + (w1 - w0) * A_(t, float)), 0 * A_(t, float), L * A_(t, float)), -1)
    def leaf(w0, w1, L, k, t1, R, t): m = flap(w0, w1, L); s = Sheet(lambda a, b: A_(t) + m(a, b) @ R.T, .0028, h, 'leaf', t1=t1, nu=12, nv=2, cluster=0., pu=60, pv=60, data=dict(outward=False, crease=30, two=True, k=k, o=A_(t), R=R)); n = R @ UP; s.flip = 1 if (s(A_(.25), A_(.5)) - s(A_(.75), A_(.5))) @ n > 0 else -1; return s
    tq = lambda s: 1. + 0 * A_(s, float); te = lambda s: np.interp(s, [0, .30, .38, .47, .55, 1], [1., 1., .74, .92, .98, 1.])
    S.append(leaf(.250, .200, .155, 0, te, euler(-34), o + V3(0, .146, .166))); S.append(leaf(.250, .200, .155, 1, tq, euler(0, 0, 180) @ euler(-26), o + V3(0, -.146, .166)))
    S.append(leaf(.235, .290, .130, 2, tq, rot(FWD, -90) @ euler(-40), o + V3(.146, 0, .166))); S.append(leaf(.235, .290, .130, 3, lambda s: np.interp(s, [0, .62, .8, 1], [1, 1, .86, .55]), rot(FWD, 90) @ euler(-22), o + V3(-.146, 0, .166)))
    for q in (0, 90, 180, 270): S.append(rod(o + V3(-.105, .148, .168), o + V3(.105, .148, .168), .0070, h, 'rodd', nu=5, nv=1)) if q == 0 else S.append(Inst([s for s in S if s.tag == 'rodd' and s.part == h][0], h, rot(FWD, q), o - rot(FWD, q) @ o))
    S.append(tube(polyline([o + V3(-.055, .118, -.165), o + V3(-.055, .172, -.175), o + V3(.055, .172, -.175), o + V3(.055, .118, -.165)], 1), A=.0085, ref=(0, 0, 1), nu=6, nv=7, part=h, tag='rodd')); S.append(slab(o + V3(0, 0, -.236), (.100, .075, .020), h, 'panel', b=.005, ts=1.2))
    S.append(wire([o + V3(.030, -.020, -.24), o + V3(.05, -.07, -.30), o + V3(.13, -.06, -.27), o + V3(.158, .02, -.12), o + V3(.150, .03, -.03)], .0080, h, 'hose', nv=10, nu=5, k=1))
    for k, a in enumerate((-40, 0, 40)): d = V3(np.sin(np.radians(a)), np.cos(np.radians(a)), 0); S.append(spike(o + d * .150 + V3(0, 0, .118), d, .050, .015, h, 'spike', nu=6, nv=1)) if k == 0 else S.append(Inst([s for s in S if s.tag == 'spike'][0], h, rot(FWD, -a - 40) if 0 else rot(FWD, -(a + 40)), o - rot(FWD, -(a + 40)) @ o))
    return S


def paint_stage(c):
    t, k = c.tag, c.data.get('k', 0); x, y, z = c.x, c.y, c.z; blk = V3(.150, .142, .165)
    if kit_paint(c): return
    if t in ('base', 'yoke', 'barrel', 'frame', 'panel'):
        n = c.n(14, 4, 4); solid(c, c.ones, blk * (.72 + .55 * n)[..., None], .15, .45); c.height += .0006 * c.n(260, 2, 2)
        if t == 'base': X, Y, Z = c.L.transpose(2, 0, 1); f = Y < -.11; sc = f * rect(X + .05, Z, .075, .022); solid(c, sc, V3(.02, .03, .03), 0, .8); lit(c, sc * (np.abs(np.mod(X, .018) - .009) < .006) * (Z < -.022 + .036 * (.3 + .7 * np.abs(np.sin(np.floor(X / .018) * 2.3)))), V3(.25, .95, .55)); q = np.hypot(np.mod(X - .05, .032) - .016, Z); solid(c, f * (q < .010) * (X > .05) * (X < .146), V3(.55, .53, .50), 0, .5); sd = np.abs(X) > .15; zone(c, sd * stripes(Y + Z, .06, .5, .03), 0, .85); bk = Y > .108; vs = bk * (loop(c, X / .02) < .2) * (np.abs(Z) < .024) * (np.abs(X) < .13); solid(c, vs, V3(.015, .012, .012)); heat(c, vs * .8); lo = Z < -.04; solid(c, lo * 1., STEEL * .6, .5, .4)
        if t == 'yoke': a = np.abs(x) > .19; e = np.abs(z); zone(c, a * (np.abs(y + .40) < .11) * smooth(.30, .38, c.n(26, 4, 9)), 0, .88); sk = a * (np.abs(y + .40) < .11) * skull(z * np.sign(x), y + .395, .042, .0012); solid(c, sk, INK, 0, .4); solid(c, (np.abs(x) < .13) * (e < .034) * stripes(x + z, .05, .5, .03), V3(.76, .55, .10), 0, .4); solid(c, smooth(.0030, .002, np.abs(e - .045)) * a, BONEP * .8, 0, .3)
        if t == 'barrel':
            Z = z; r = np.hypot(x, y - PIN[1]); a = np.arctan2(x, y - PIN[1]); g = (Z < -.075) * (Z > -.198) * smooth(.124, .118, r); solid(c, g, V3(.03, .02, .02), 0, .1); heat(c, g * 1.); heat(c, .35 * (Z < -.075) * (Z > -.2)); zone(c, (Z > -.035) * (Z < .068) * (np.abs(Z - .017) < .030) * smooth(.30, .37, c.n(22, 4, 9)), 0, .88); solid(c, smooth(.0028, .0018, np.abs(np.abs(Z - .017) - .040)) * (Z < .07), BONEP, 0, .4)
            u = np.abs(a) * .146 - .20; st = (Z > -.04) * (Z < .075); solid(c, st * disk(u, Z - .017, .040), INK, 0, .4); solid(c, st * bolt(u, Z - .017, .034, .001), BONEP, 0, .4); tape(c, st * rect(*turn2(np.abs(a) * .146 - .08, Z - .02, 68), .070, .016)); inn = (Z > .115) * (r < .134); steel(c, 1.4, .1, inn * 1., chrome=.95); c.neon = np.maximum(c.neon, inn * .5); riv(c, a * .154, Z - .118, .154 * PI / 6, .007, (Z > .09) * (r > .15) * 1., STEEL)
        if t == 'panel': X, Y, Z = c.L.transpose(2, 0, 1); f = Z < -.008; lit(c, f * disk(X - .030, Y - .018, .005, .001), V3(1, .12, .06)); lit(c, f * disk(X - .014, Y - .018, .005, .001), V3(.2, 1, .35)); solid(c, f * rect(X + .018, Y, .022, .022), INK * .4); solid(c, f * (np.hypot(np.abs(X + .018) - .008, Y) < .003), BRASS, .8, .7)
        wear(c, .95, STEEL, 5, (24, 120)); c.put(smooth(.58, .72, c.n(12, 5, 12, 1.2)) * .6, RUST * .8, 0, .15); dirt(c, .5)
    elif t == 'lens':
        r = np.hypot(x, y - PIN[1]); a = np.arctan2(y - PIN[1], x); solid(c, c.ones, V3(.95, .95, .95)); glow(c, c.ones, 1.06, .95); rg = ridge(r / .0125); c.albedo *= (1 - .34 * smooth(.45, .95, rg) * smooth(.02, .05, r))[..., None]; c.albedo *= (1 - .25 * smooth(.085, .125, r))[..., None]; solid(c, smooth(.052, .030, r), V3(1, .99, .95), 0, .95); c.neon = c.neon * 0 + 1.
    elif t == 'leaf':
        X, Y, Z = c.L.transpose(2, 0, 1); up = c.front; solid(c, c.ones, blk * (.75 + .5 * c.n(16, 4, 4 + k))[..., None], .1, .4); inn = ~up; steel(c, .75, .3, inn * 1., chrome=.45, seed=k); d = Z * 0 + border(c); solid(c, up * smooth(.0020, .0012, np.abs(Z - .022)), INK * .5); (zone(c, up * stripes(X + Z, .070, .5, .03) * (Z > .034) * smooth(.30, .37, c.n(26, 4, 9)), 0, .88) if k < 2 else tape(c, up * rect(*turn2(X - .02, Z - .07, 32), .075, .020))); gl = inn * smooth(.12, .0, Z) * .55; zone(c, gl, 1, .9); c.neon = np.maximum(c.neon, gl * .45); wear(c, 1., STEEL, 5 + k, (24, 120)); c.put(smooth(.58, .72, c.n(12, 5, 12, 1.2)) * .7 * up, RUST * .8, 0, .15); dirt(c, .5)
    elif t == 'knob': solid(c, c.ones, INK, 0, .5); c.height += .002 * ridge(c.u * 18) * (c.v > .3) * (c.v < .75); solid(c, smooth(.80, .82, c.v), CRIM, 0, .5); wear(c, .7); dirt(c, .4)
    elif t == 'safety': steel(c, 1.3, .3, chrome=.8); a = np.mod(c.vv / .008 + c.u, 1); c.height += .0006 * np.sin(PI * a); c.albedo *= (.6 + .5 * np.sin(PI * a))[..., None]


# ================================================================== HEIST JET: a bomber's nose, two ducted engines and a guitar amp
JET_E, JET_G, JET_L = V3(2.45, .13, -.15), V3(1.24, -.58, 0), V3(0, -.55, 2.80)          # hinges: engine (axis X), gun (axis Z), search light
OXB, IRON = col('#64141A'), V3(.125, .117, .135)


def jaw_bend(P):
    """underbite: the lower lip is narrower and pushed forward."""
    P = A_(P, float); f = smooth(-.30, -1.05, P[..., 1]); return np.stack([P[..., 0] * (1 - .15 * f), P[..., 1], P[..., 2] + .20 * f * np.clip((P[..., 2] - 1.6) / 1.4, 0, 1)], -1)


def heist_jet():
    S, R = [], []; b = 'Body'; gr = 'GunR'; er = 'EngineR'
    # ---- head: blunt nose, brow plates, jaw with torn grille and teeth
    S.append(loftz([(1.20, .92, -.68, .94), (1.62, 1.00, -.64, 1.02), (2.20, 1.02, -.40, 1.04), (2.70, .95, -.18, .97), (3.05, .84, -.10, .81), (3.30, .68, -.04, .63), (3.48, .46, .04, .47), (3.56, .22, .14, .36), (3.585, .012, .24, .264)], b, 'nose', ex=2.6, nu=24, cap=.004, capfrac=.01, arc=True, ts=1.45))
    bx = nrm3(V3(.80, .30, -.70)); bz = V3(.30, .45, .84); bz = nrm3(bz - bx * (bz @ bx)); by = np.cross(bz, bx); R.append(Prism(V3(.47, .775, 3.00), np.stack([bx, by, bz], 1), 1.08, .17, [(-.12, None), (-.12, 0), (.07, 0), (.10, .035), (.10, None)], b, 'brow', r=.03, ts=1.3))
    S.append(Prism((0, .09, 1.24), None, 2.10, 1.92, [(-.05, None), (-.05, .02), (.05, .02), (.05, None)], b, 'ring', r=.18, seg=2, fold=True, ts=.8))
    S.append(Prism((0, -.60, 2.30), None, 2.02, .98, [(-.78, None), (-.78, .10), (-.55, .0), (.70, .0), (.76, .03), (.76, .075), (.66, .115), (.16, .16), (.16, None)], b, 'jaw', r=.13, seg=2, rows=2, fold=True, bend=jaw_bend, ts=1.15))
    ms = lambda y0, sg: lambda s, t: jaw_bend(np.stack(np.broadcast_arrays((A_(s, float) - .5) * 1.80, y0 + sg * A_(t, float), 2.90 + .03 * np.sin(A_(s, float) * 17) + .10 * A_(t, float)), -1))
    S.append(rag(ms(-.17, -1), [(0, .62), (.07, .50), (.13, .70), (.21, .40), (.27, .46), (.33, .20), (.42, .10), (.50, .16), (.60, .08), (.68, .22), (.73, .52), (.80, .36), (.87, .66), (.94, .44), (1, .70)], b, 'mesh', nv=2, h=.012)); S.append(rag(ms(-1.03, 1), [(0, .30), (.10, .18), (.20, .34), (.30, .12), (.45, .05), (.55, .10), (.70, .06), (.80, .30), (.90, .14), (1, .26)], b, 'mesh', nv=2, h=.012, k=1))
    T0 = tube(polyline([(0, .06, 0), (0, -.10, .015), (0, -.24, .02), (.0, -.36, -.05)], 1), A=interp([0, .35, .75, 1], [.105, .092, .046, .006]), Bp=interp([0, .6, 1], [.034, .026, .005]), ref=(0, 0, 1), ex=2.4, nu=5, nv=3, part=b, tag='tooth', capfrac=(.02, .02), data=dict(ts=1.2)); first = True
    for x, L, a, up in ((-.17, .52, 5, 1), (-.41, 1.10, -4, 1), (-.62, .84, 7, 1), (-.82, .62, 3, 1), (.20, .40, -9, 1), (.43, 1.0, 6, 1), (.66, .92, -10, 1), (.83, .58, -4, 1), (-.30, .74, -6, 0), (-.54, 1.0, 5, 0), (-.77, .66, 9, 0), (.10, .42, 3, 0), (.36, .70, 8, 0), (.60, .94, -4, 0), (.79, .72, -12, 0)):
        M = rot(FWD, a) @ np.diag([.80 + .25 * L, L if up else -L, 1.]) @ rot(RIGHT, 0); p = jaw_bend(V3(x, -.20 if up else -1.00, 3.00))
        if first: first = False; S.append(T0); place(T0, I3, p * 0); base_ = T0
        S.append(Inst(T0, b, M, p))
    S.remove(T0); T0.part = b; src = S.index([s for s in S if isinstance(s, Inst) and s.src is T0][0]); I0 = S[src]; M0, t0 = I0.M, I0.t; place(T0, M0, t0); Mi = np.linalg.inv(M0); S[src] = T0; S = [Inst(T0, b, s.M @ Mi, s.t - s.M @ Mi @ t0) if isinstance(s, Inst) and s.src is T0 else s for s in S]
    # bull horns, tow truck light bar
    R.append(tube(polyline([(.60, .84, 1.78), (.98, 1.00, 1.80), (1.33, 1.13, 2.02), (1.43, 1.32, 2.42), (1.31, 1.455, 2.84)], 2), A=interp([0, .12, .16, .6, 1], [.19, .18, .145, .10, .012]), ref=(0, 1, 0), nu=8, nv=9, part=b, tag='horn', capfrac=(.02, .02)))
    S.append(slab((0, 1.115, 1.98), (.94, .075, .24), b, 'iron', b=.015)); bc = turned((-.32, 1.15, 1.98), UP, [(0, .098), (.03, .098), (.035, .082), (.11, .078), (.155, .045), (.165, .001)], b, 'beacon', nu=10, fold=2, ts=1.2); S += [bc, Inst(bc, b, None, (.32, 0, 0)), Inst(bc, b, np.diag([1., .32, 1]), V3(.64, 1.15 - .32 * 1.15, 0))]
    # ---- the amp: cabinet, corners, belly and side speakers, caged valves
    AC = V3(0, .08, -.05); S.append(Prism(AC, None, 1.84, 1.72, [(-1.30, None), (-1.30, .02), (-1.28, 0), (1.28, 0), (1.30, .02)], b, 'cab', r=.05, fold=True, rows=2))
    cr = slab(AC + V3(.92 - .115, .86 - .115, -1.30 + .115), (.26, .26, .26), b, 'corner', b=.03, ts=.8); S.append(cr); S += [Inst(cr, b, np.diag([sx, sy, 1.]), AC - np.diag([sx, sy, 1.]) @ AC) for sx, sy in ((-1., 1.), (1., -1.), (-1., -1.))]
    pod = lambda c, ax, r, nu, ts: turned(c, ax, [(-.02, r * 1.10), (r * .27, r * 1.10), (r * .32, r * 1.03), (r * .32, r * .93), (r * .25, r * .88), (r * .30, r * .78), (r * .23, r * .72), (r * -.02, r * .30), (r * .07, r * .20), (r * .11, .001)], b, 'jcone', nu=nu, fold=4, crease=50, mid=A_(c, float), ax=A_(ax, float), r=r, face=ax, ts=ts)
    S.append(pod((0, -.77, -.25), -UP, .60, 20, .9)); sc = pod((.915, .06, .70), RIGHT, .40, 12, .8); R.append(sc)
    vl = turned((.30, .935, -.32), UP, [(0, .12), (.10, .12), (.12, .10), (.16, .135), (.29, .135), (.36, .07), (.39, .001)], b, 'valve', nu=6, fold=2); S += [vl] + [Inst(vl, b, None, t) for t in ((-.60, 0, 0), (0, 0, -.52), (-.60, 0, -.52))]
    hp = tube(polyline([(-.66, .92, -.12), (-.60, 1.37, -.12), (.60, 1.37, -.12), (.66, .92, -.12)], 1), A=.028, ref=(0, 0, 1), nu=4, nv=5, part=b, tag='rodd'); S += [hp, Inst(hp, b, None, (0, 0, -.47)), Inst(hp, b, None, (0, 0, -.94))]; R.append(rod((.55, 1.36, -.10), (.55, 1.36, -1.08), .022, b, 'rodd', nu=4, nv=1))
    # ---- shoulders: axle drums, struts, armour
    E, G = JET_E, JET_G; R.append(turned((.90, E[1], E[2]), RIGHT, [(0, .38), (.30, .38), (.33, .34), (.33, .28), (.60, .28), (.615, .25), (.615, .001)], b, 'drum', nu=14, fold=2, face=None, mid=V3(.90, E[1], E[2])))
    R.append(slab((1.18, .74, -.15), (.70, .055, 1.25), b, 'plate', R=euler(0, 0, -27), b=.018)); R += [rod((.90, .80, .28), (1.40, .33, -.02), .040, b, 'rodd', nu=5, nv=1), rod((.90, -.62, .20), (1.42, -.10, -.08), .045, b, 'rodd', nu=5, nv=1)]
    # gun housings with a belt of shells, skids
    R.append(slab((1.20, G[1], 1.90), (.44, .40, .52), b, 'iron', b=.04, k=1)); R.append(tube(polyline([(.98, .42, 1.42), (1.20, .30, 1.52), (1.34, -.05, 1.70), (1.24, -.42, 1.86)], 2), A=.105, Bp=.030, ref=(0, 0, 1), ex=5., nu=6, nv=6, part=b, tag='belt'))
    R.append(tube(polyline([(.62, -.96, 1.22), (.62, -1.13, 1.00), (.62, -1.14, -1.05), (.62, -1.05, -1.30)], 1), A=.075, Bp=.030, ref=(0, 1, 0), ex=4., nu=6, nv=5, part=b, tag='skid')); R += [rod((.70, -.74, .75), (.62, -1.12, .85), .036, b, 'rodd', nu=5, nv=1), rod((.70, -.74, -1.0), (.62, -1.12, -.95), .036, b, 'rodd', nu=5, nv=1)]
    # ---- tail: gas bottle in a truss, scrap fins, a winch with the tow hook
    S.append(turned((0, .14, -1.33), -FWD, [(0, .48), (.10, .48), (.13, .43), (1.22, .43), (1.42, .30), (1.46, .13), (1.60, .11), (1.62, .001)], b, 'tank', nu=16, fold=2, ts=.8, face=None))
    for a, e in (((.74, .76, -1.30), (.23, .40, -3.30)), ((.74, -.58, -1.30), (.23, -.08, -3.30)), ((.70, .73, -1.42), (.55, -.40, -2.05)), ((.55, -.40, -2.05), (.36, .49, -2.80))): R.append(rod(a, e, .042, b, 'truss', nu=5, nv=1, ts=.8))
    S.append(slab((0, .16, -3.32), (.56, .62, .32), b, 'iron', b=.05, k=2)); S.append(turned((0, .16, -3.46), -FWD, [(0, .15), (.26, .13), (.28, .10), (.08, .08), (.08, .001)], b, 'pipe', nu=10, fold=2))
    def fin(r0, r1, t0, t1): r0, r1, t0, t1 = (A_(q, float) for q in (r0, r1, t0, t1)); return lambda s, t: (r0 + (r1 - r0) * A_(s, float)[..., None]) * (1 - A_(t, float)[..., None]) + (t0 + (t1 - t0) * A_(s, float)[..., None]) * A_(t, float)[..., None]
    R.append(rag(fin((.24, .38, -2.62), (.24, .38, -3.46), (1.36, 1.42, -3.22), (1.36, 1.42, -3.82)), [(0, 1.), (.22, .93), (.34, 1.), (.52, .80), (.66, .97), (.82, .70), (1, .86)], b, 'fin', face=(-.6, .8, 0), nv=2, h=.018)); R.append(rag(fin((.24, .0, -2.80), (.24, .0, -3.46), (1.02, -.86, -3.24), (1.02, -.86, -3.66)), [(0, 1.), (.30, .88), (.48, 1.), (.70, .78), (1, .94)], b, 'fin', face=(-.6, -.8, 0), nv=2, h=.018, k=1))
    S.append(turned((-.24, -.50, -1.72), RIGHT, [(0, .001), (0, .20), (.05, .20), (.06, .13), (.42, .13), (.43, .20), (.48, .20), (.48, .001)], b, 'winch', nu=8, fold=2, mid=V3(0, -.50, -1.72))); R.append(slab((.27, -.40, -1.66), (.04, .42, .22), b, 'iron', b=.01, k=3))
    S += links(polyline([(0, -.52, -1.88), (0, -.86, -1.90)], 0), lambda t: V3(1, 0, 0), 3, .19, .12, .022, b); S.append(tube(polyline([(0, -.80, -1.90), (0, -.90, -1.95), (0, -1.06, -1.93), (0, -1.14, -1.76), (0, -1.05, -1.58), (0, -.90, -1.58)], 1), A=interp([0, .5, .85, 1], [.042, .055, .045, .008]), ref=(1, 0, 0), nu=5, nv=7, part=b, tag='hook', capfrac=(.03, .03)))
    S.append(wire([(.50, .70, 1.12), (.62, .98, .72), (.40, 1.06, .30), (.32, .95, -.02)], .040, b, 'hose', nv=7, nu=5, k=1)); S.append(wire([(-.55, .72, 1.12), (-.68, 1.00, .80), (-.52, 1.04, .35), (-.60, .90, .05)], .040, b, 'hose', nv=7, nu=5, k=0))
    S.append(rag(lambda s, t: V3(-.62, 1.36, -1.08) + np.stack(np.broadcast_arrays(.10 * np.sin(5 * A_(t, float)) * A_(t, float), -A_(s, float) * .20 - .10 * A_(t, float), -1.05 * A_(t, float)), -1), [(0, .84), (.2, 1.), (.38, .74), (.6, .95), (.8, .62), (1, .88)], b, 'jrag', face=(-1, 0, 0), nv=4, whip=(0, .8, 0, .8)))
    # ---- engine: cowl, vanes, spinner; the fire is its own part
    pr = [(.32, .70), (.72, .745), (.90, .80), (.985, .86), (.965, .915), (.82, .93), (.50, .925), (.47, .865), (-.28, .85), (-.31, .905), (-.47, .905), (-.52, .82), (-1.02, .625), (-1.05, .585), (-1.00, .56), (-.45, .665), (.32, .70)]
    D = [turned(E, FWD, pr, er, 'duct', nu=24, fold=2, mid=E, face=None, crease=40, ts=.92)]; D[0].data['pt'] = D[0].prof_t
    def blade(s, t): r = .15 + .575 * A_(t, float); q = (A_(s, float) - .5) * (.10 + .13 * A_(t, float)); return E + np.stack(np.broadcast_arrays(q * .86, r, .56 + q * .55), -1)          # straight, broad fan blades: never bent arms
    bl = Sheet(blade, .016, er, 'vane', nu=2, nv=1, cluster=0., pu=60, pv=60, data=dict(outward=False, crease=30, mid=E)); bl.flip = 1 if (bl(A_(.25), A_(.5)) - bl(A_(.75), A_(.5)))[2] > 0 else -1; bl.u_lines = np.linspace(0, 1, 3); D += [bl] + [Inst(bl, er, rot(FWD, 360 / 7 * k), E - rot(FWD, 360 / 7 * k) @ E) for k in range(1, 7)]
    D.append(turned(E, FWD, [(.40, .001), (.40, .19), (.64, .205), (.78, .16), (.89, .07), (.92, .001)], er, 'spin', nu=12, fold=1, mid=E, face=None)); D.append(turned((1.525, E[1], E[2]), RIGHT, [(0, .001), (0, .31), (.20, .31), (.20, .001)], er, 'drum', nu=12, fold=2, k=1, mid=V3(1.525, E[1], E[2])))
    D.append(slab(E + V3(-.30, .870, .02), (.34, .10, .62), er, 'iron', R=euler(0, 0, 19), b=.03, k=4)); D.append(tube(polyline([E + V3(.52, .72, .62), E + V3(.60, .78, .40), E + V3(.60, .78, -.25), E + V3(.50, .70, -.62), E + V3(.44, .60, -.78)], 1), A=.050, ref=(0, 1, 0), nu=6, nv=7, part=er, tag='pipe', data=dict(k=1), capfrac=(.02, .02)))
    D.append(turned(E, FWD, [(.34, .001), (.31, .30), (.27, .695), (-.40, .650), (-.34, .52), (-.26, .30), (-.56, .15), (-.82, .001)], 'FlameR', 'flame', nu=16, fold=2, mid=E, face=None, crease=70, ts=.7)); S += D + flip(D, {er: 'EngineL', 'FlameR': 'FlameL'})
    # ---- gun: five barrels on a drum; everything turns
    ba = rod(G + V3(0, .088, 2.36), G + V3(0, .088, 3.38), .036, gr, 'barrel', nu=6, nv=1); Q = [ba] + [Inst(ba, gr, rot(FWD, 72 * k), G - rot(FWD, 72 * k) @ G) for k in range(1, 5)]; Q.append(turned(G, FWD, [(2.10, .001), (2.10, .16), (2.40, .16), (2.46, .12), (2.46, .001)], gr, 'gdrum', nu=10, fold=2, mid=G)); cl = turned(G, FWD, [(3.14, .001), (3.14, .138), (3.21, .138), (3.21, .001)], gr, 'gdrum', nu=10, fold=2, mid=G, k=1); Q += [cl, Inst(cl, gr, None, (0, 0, -.38))]; S += Q + flip(Q, {gr: 'GunL'})
    # ---- search light
    S.append(turned(JET_L, FWD, [(-.30, .001), (-.30, .12), (-.16, .24), (.06, .315), (.20, .325), (.27, .345), (.31, .335), (.31, .300), (.235, .290)], 'Lamp', 'jbucket', nu=18, fold=2, face=None, mid=JET_L)); S.append(turned(JET_L, FWD, [(.235, .292), (.275, .21), (.300, .10), (.306, .001)], 'Lamp', 'jlens', nu=18, fold=2, face=FWD, mid=JET_L, ts=.9))
    return S + R + flip(R)


def paint_jet(c):
    t, k = c.tag, c.data.get('k', 0); x, y, z = c.x, c.y, c.z; ax = np.abs(x); n = c.n(3.2, 4, 3); f = c.n(14, 4, 5)
    def soot(m, a=.8): c.put(np.clip(m, 0, 1) * a, V3(.030, .024, .024) * (.7 + .6 * f)[..., None], 0, .12)
    def chips(a=.8, seed=5, under=None): wear(c, a, STEEL * .8 if under is None else under, seed, (5, 26)); r_ = smooth(.56, .72, c.n(V3(6, 1.4, 6), 5, seed + 9, 1.2)); c.put(r_ * .6, RUST * (.7 + .6 * f)[..., None], 0, .15)
    iron = lambda m=c.ones, q=1.: solid(c, m, IRON * q * (.72 + .55 * n)[..., None], .25, .42)
    if t in ('hose', 'rodd', 'chain'): kit_paint(c); return
    if t == 'nose':
        fr = smooth(.0, .15, c.N[..., 2]) if c.N[..., 2].max() > .5 else smooth(1.8, 2.0, z); bone = BONEP * (.74 + .34 * n + .10 * (f - .5))[..., None]; solid(c, c.ones, bone, 0, .4)
        # oxblood from the neck forward in flames, plate seams, rivets
        a = np.arctan2(x, y - .2); tg = 2.02 + .62 * (1 - 2 * loop(c, ax * 0 + np.abs(a) * 1.9 + .25)) + .10 * (n - .5); ox = smooth(.02, -.02, z - tg); solid(c, ox * smooth(.22, .30, c.n(9, 4, 8) + .1), OXB * (.75 + .5 * n)[..., None], 0, .45); solid(c, smooth(.028, .018, np.abs(z - tg - .035)) * (z > 1.5), INK, 0, .4)
        for q in (1.62, 2.36, 2.80): c.height -= .01 * smooth(.014, .006, np.abs(z - q)); c.albedo *= (1 - .6 * smooth(.016, .008, np.abs(z - q)))[..., None]; riv(c, np.abs(a) * 1.0, z - q + .055, .13, .019, 1., STEEL * .9)
        # blind glass: black slanted eyes with bent frames
        eye = poly2(ax, y, [(.065, .315), (.66, .425), (.86, .60), (.90, .93), (.45, .80), (.065, .575)], .012) * fr; rim = poly2(ax, y, [(.02, .265), (.68, .375), (.92, .58), (.98, 1.0), (.45, .87), (.02, .62)], .012) * fr
        dr = fr * drips(c, ax, y, .36 + .12 * np.clip(ax - .1, 0, 1), 5, .085, .62) * (ax < .72) * (ax > .16)
        chips(.75); soot(smooth(.50, .72, c.n(V3(2.2, 2.2, 1.1), 4, 21, 1.2)) * .8 + smooth(.10, -.30, y) * .6 + smooth(.35, .75, c.n(V3(5, 5, .8), 4, 31, 1.2)) * smooth(3.1, 2.2, z) * .7, .85)
        soot(rim * smooth(.25, .6, f + .3) * .95 + fr * smooth(.34, .0, np.abs(y - .52) + .35 * smooth(.9, 1.1, ax)) * smooth(.35, .65, f) * .6, .9); solid(c, eye, V3(.012, .012, .016), .10, .97); solid(c, eye * smooth(.045, .015, np.abs(ax * .55 + y - .97 + .02 * f)) * .45, V3(.20, .22, .27), .2, .97)
        fm = np.minimum(np.abs(ax - .30 - .10 * (y - .5)), np.abs(ax - .56 - .22 * (y - .5))); solid(c, eye * smooth(.018, .010, fm), IRON * .9, .3, .4); solid(c, dr * (1 - eye), OXB * .8, 0, .55)
        ns = poly2(ax, y, [(-.01, .245), (.030, .235), (.125, .080), (.115, .035), (.055, .030), (.012, .085), (-.01, .085)], .010) * fr; soot(poly2(ax, y, [(-.05, .30), (.05, .28), (.18, .08), (.16, .0), (.04, -.01), (-.05, .03)], .030) * fr * smooth(.3, .6, f + .2), .8); solid(c, ns, V3(.010, .008, .008), 0, .1); heat(c, ns); wl = smooth(.010, .004, np.abs(c.n(2.6, 2, 44) - .5) * .35) * (z < 2.9) * (1 - eye); c.height += .006 * wl; c.put(wl * .7, STEEL * .7, .5, .4); c.neon *= 1 - eye
    elif t == 'brow':
        X, Y, Z = c.L.transpose(2, 0, 1); solid(c, c.ones, BONEP * (.70 + .34 * n)[..., None], 0, .4); solid(c, smooth(.075, .055, np.abs(X + Y * .8 - .18)) * smooth(.26, .34, c.n(10, 4, 8) + .08), OXB, 0, .45); riv(c, X + 2, Y - .045, .18, .018, 1., STEEL * .8); chips(1.); soot(smooth(.02, -.07, Y) + smooth(.46, .66, c.n(3, 4, 21, 1.2)) * .8, .85)
    elif t in ('ring', 'drum', 'truss', 'iron', 'skid', 'winch', 'gdrum', 'corner'):
        iron(q=1.1 if t != 'corner' else 1.)
        if t == 'ring': riv(c, c.L[..., 0] + 2, np.abs(np.abs(c.L[..., 1]) - .88), .14, .024, 1., STEEL); riv(c, c.L[..., 1] + 2, np.abs(np.abs(c.L[..., 0]) - .97), .14, .024, 1., STEEL)
        if t == 'drum': p = c.P - c.data['mid']; a = np.arctan2(p[..., 1], p[..., 2]); r = np.hypot(p[..., 1], p[..., 2]); steel(c, .9, .4, (r < .29) * 1., chrome=.5); riv(c, a * .34, p[..., 0] - .15, .34 * PI / 6, .024, (r > .32) * 1., STEEL)
        if t == 'corner': steel(c, 1.1, .5, chrome=.55); q = np.sort(np.abs(c.L), -1); riv(c, q[..., 0] + .06, q[..., 1] - .06, .12, .024, 1., STEEL)
        if t == 'iron' and k == 1: solid(c, smooth(.075, .055, np.abs(c.L[..., 1] + c.L[..., 2] - .02)) * smooth(.28, .36, c.n(9, 4, 8)), BONEP * .9, 0, .4); riv(c, c.L[..., 2] + 2, np.abs(np.abs(c.L[..., 1]) - .15), .15, .020, 1., STEEL)
        if t == 'iron' and k in (0, 4): solid(c, smooth(.28, .36, c.n(9, 4, 8)), OXB, 0, .45)
        if t == 'iron' and k == 4: q = (c.L[..., 1] > .03) * (loop(c, c.L[..., 2] / .11) < .22) * (np.abs(c.L[..., 0]) < .11); solid(c, q, V3(.02, .015, .015), 0, .1); heat(c, q * .9)
        if t == 'winch': q = np.hypot(c.P[..., 1] + .50, c.P[..., 2] + 1.72) < .15; solid(c, q * 1., STEEL * .9, .7, .5); c.height += .01 * q * ridge(x / .035)
        if t == 'gdrum': steel(c, .85, .35, chrome=.6); solid(c, (np.hypot(x - JET_G[0], y - JET_G[1]) > .125) * (loop(c, c.u * 6) < .20), INK, 0, .4); heat(c, .5 * c.ones * (k == 1))
        chips(.9)
    elif t == 'jaw':
        X, Y, Z = c.L.transpose(2, 0, 1); v = c.v; pt = getattr(c.s, 'prof_t', None); ins = v > pt[5] if pt is not None else Z > -.3; iron(); lip = (v > pt[3] - .06) & ~ins if pt is not None else ~ins; solid(c, ~ins * smooth(.26, .33, c.n(7, 4, 8) + .06) * (Z < .52 + .16 * (1 - 2 * loop(c, (X + Y) * 2.2))), OXB * (.75 + .5 * n)[..., None], 0, .45); solid(c, lip * 1., IRON * 1.2, .3, .45)
        riv(c, X + 2, np.abs(np.abs(Y) - .455), .13, .021, lip * 1., STEEL * 1.1); riv(c, Y + 2, np.abs(np.abs(X) - .955), .13, .021, lip * 1., STEEL * 1.1); bl = ~ins & (Y < -.46); solid(c, spray(c, bl * skull(X, Z - .06, .52, .02, True), .9), BONEP, 0, .35); chips(.95); soot(~ins * smooth(.42, .64, c.n(1.8, 4, 23, 1.2)), .8)
        d = np.clip((.70 - Z) / .55, 0, 1); solid(c, ins * 1., V3(.045, .022, .020), 0, .2); g = ins * smooth(.10, .9, d) * (.55 + .45 * smooth(.35, .6, f)); lit(c, g * .92, np.stack([.95 * g, .20 * g ** 1.6, .03 * g ** 2], -1)); heat(c, ins * .8 * d)
    elif t == 'mesh':
        u, v = sheet_uv(c); p, q = (u + v) / .080, (u - v) / .080; hole = smooth(.30, .22, np.maximum(loop(c, p) * 0 + np.abs(np.mod(p, 1) - .5), np.abs(np.mod(q, 1) - .5))); steel(c, .95, .5, chrome=.5); solid(c, hole, V3(.10, .022, .012), 0, .1); lit(c, hole * .55, V3(.42, .06, .015)); heat(c, hole * .6); e = smooth(.030, .018, border(c)); steel(c, 1.35, .2, e, chrome=.7); c.neon *= 1 - e; soot(smooth(.55, .7, f), .5)
    elif t == 'tooth': steel(c, 1.75, .18, chrome=.45); c.albedo = np.minimum(c.albedo * 1.15 + .05, 1); soot(smooth(.24, .02, c.v), .85); c.put(smooth(.30, .10, c.v) * smooth(.45, .6, f) * .8, OXB, 0, .5)
    elif t == 'horn': v = c.v; solid(c, c.ones, BONEP * (.78 + .34 * n)[..., None], 0, .5); rg = .5 + .5 * np.sin(c.vv * 62 + 2 * f); c.albedo *= (1 - .30 * rg * smooth(.85, .3, v))[..., None]; c.height += .006 * rg * (v < .8); iron(smooth(.165, .155, v), 1.2); riv(c, c.uu, c.vv - .20, .12, .020, 1. * (v < .2), STEEL); soot(smooth(.50, .15, v) * .8, .8); steel(c, 1.6, .05, smooth(.80, .84, v), chrome=.8)
    elif t == 'beacon': g = smooth(.44, .48, c.v); steel(c, .9, .5); solid(c, g, V3(1, .42, .06), 0, .9); c.neon = np.maximum(c.neon, g * .9); solid(c, g * (loop(c, c.u * 5) < .07), INK, 0, .4); heat(c, g * .5)
    elif t == 'cab':
        X, Y, Z = c.L.transpose(2, 0, 1); W, H, D = .92, .86, 1.30; back = Z < -D + .015; side = (np.abs(X) > W - .02) & ~back; bot = (Y < -H + .02) & ~back; top = (Y > H - .02) & ~back; worn = tolex(c, c.ones, V3(.115, .106, .128), peel=.30); ok_ = 1 - worn
        sl = smooth(0, .02, Z * .6 + Y + .42) * smooth(.02, 0, Z * .6 + Y - .30); run = drips(c, Z, Y, -.42 - Z * .6, 4, .09, .7); solid(c, side * np.maximum(sl, run) * ok_, OXB * (.75 + .5 * n)[..., None], 0, .45); solid(c, spray(c, side * skull(Z + .72, Y - .22, .34, .008, True), .9) * ok_, BONEP, 0, .35)
        r = np.hypot(X, Z + .20); a = np.arctan2(X, Z + .20); ray = bot * (r < .875) * (r > .665 + .36 * loop(c, a * 8 / PI)); solid(c, ray * smooth(.25, .33, c.n(8, 4, 9)), BONEP * (.8 + .3 * n)[..., None], 0, .4); solid(c, bot * smooth(.80, .78, np.abs(X)) * 0 + bot * (np.abs(X) > .76) * stripes(Z + ax, .24, .5, .03), OXB, 0, .4); solid(c, top * stripes(Z, .30, .4, .03) * (np.abs(X) > .62), OXB, 0, .4)
        e = np.minimum(H - np.abs(Y), W - np.abs(X)); ply(c, back * 1., .9, (1.2, 14, 1.2)); vt = back * rect(X, Y - .42, .62, .26, .01) * (loop(c, Y / .115) < .24); solid(c, vt, V3(.02, .012, .012), 0, .1); lit(c, vt * .5, V3(.9, .25, .05)); heat(c, vt * 1.); solid(c, back * rect(X, Y + .50, .55, .16, .01), INK * 1.6, .2, .5); solid(c, back * (np.hypot(np.mod(X, .20) - .10, Y + .50) < .055) * (np.abs(X) < .5), CHROME * .8, .7, .7); riv(c, X + 2, np.abs(np.abs(Y) - .79), .22, .026, back * 1., STEEL)
        solid(c, side * smooth(.022, .014, np.abs(np.minimum(e + 9 * (np.abs(X) < W - .03), 1.30 - np.abs(Z)) - .10)) * 0, BONEP); soot(smooth(.52, .72, c.n(1.6, 4, 23, 1.2)), .6); soot(top * 1., .45); chips(.5, 6)
    elif t == 'jcone':
        d = c.data; p = c.P - d['mid']; h = p @ d['ax']; r = np.linalg.norm(p - h[..., None] * d['ax'], axis=-1) / d['r']; steel(c, .8, .5, chrome=.4); solid(c, (r > 1.02) * (h < d['r'] * .24) * 1., OXB, 0, .4); solid(c, (r < .94) * 1., V3(.05, .046, .052), 0, .5); pc = (r < .73) * 1.; solid(c, pc, V3(.19, .14, .12) * (.7 + .6 * f)[..., None], 0, .2); rg = ridge(r * 13); c.albedo *= (1 - .45 * pc * (1 - rg))[..., None]; c.height += .006 * pc * rg; cp = (r < .205) * 1.; solid(c, cp, V3(.70, .50, .22), .5, .7); heat(c, pc * smooth(.75, .15, r) * (.75 + .3 * rg)); ring_ = smooth(.03, .018, np.abs(r - .83)); solid(c, ring_, BONEP, 0, .4); a = c.u * 4; lit(c, smooth(.030, .018, np.abs(r - .70)) * .8, V3(.95, .24, .05)); chips(.45)
    elif t == 'valve': v = c.v; g = smooth(.44, .52, v) * smooth(1., .88, v); solid(c, c.ones, INK * 1.4, 0, .5); q = np.exp(-((v - .66) / .10) ** 2); lit(c, g, V3(.50, .13, .04)[None, None] * (1 - q[..., None]) + V3(1., .60, .20) * q[..., None]); heat(c, g); solid(c, (v > .92) * 1., CHROME * .7, .7, .8)
    elif t == 'plate': X, Y, Z = c.L.transpose(2, 0, 1); iron(); m = smooth(.24, .31, c.n(6, 4, 8) + .06); solid(c, m, OXB * (.75 + .5 * n)[..., None], 0, .45); riv(c, Z + 2, np.abs(np.abs(X) - .30), .16, .022, 1., STEEL); chips(.9); soot(smooth(.55, .7, c.n(3, 4, 23)), .6)
    elif t == 'belt': a = np.mod(c.vv / .085, 1); solid(c, c.ones, BRASS * 1.5 * (.55 + .6 * np.sin(PI * a))[..., None], .8, .7); solid(c, (a < .16) * 1., INK, 0, .4); c.height += .012 * np.sin(PI * a); solid(c, smooth(.020, .012, np.abs(np.mod(c.u, .5) - .25) * .4) * 1., STEEL * .8, .6, .5); dirt(c, .5)
    elif t == 'tank': h = -1.33 - z; r = np.hypot(x, y - .14); solid(c, c.ones, BONEP * (.62 + .36 * n)[..., None], 0, .4); solid(c, stripes(h + .35 * np.abs(np.arctan2(x, y - .14)), .44, .48, .03) * (h > .16) * (h < 1.2), OXB * (.75 + .5 * n)[..., None], 0, .45); iron((h < .13) + (h > 1.38) * 1., 1.1); iron(smooth(.055, .045, np.abs(h - .62)), 1.2); riv(c, np.abs(np.arctan2(x, y - .14)) * .43, h - .62, .15, .020, 1., STEEL); chips(.85); soot(smooth(.42, .66, c.n(2, 4, 23, 1.2)) + smooth(.8, 1.3, h) * .8, .85)
    elif t == 'fin': u, v = sheet_uv(c); d = border(c); iron(); m = smooth(.24, .31, c.n(6, 4, 8) + .06); solid(c, m, OXB * (.75 + .5 * n)[..., None], 0, .45); iron(smooth(.03, -.03, v - 1.02 - .16 * (1 - 2 * loop(c, u * 3.2))), 1.05); steel(c, 1.0, .4, smooth(.035, .022, d), chrome=.5); riv(c, v, d - .075, .16, .020, 1., STEEL); chips(.9); soot(smooth(.45, .0, v) * .5 + smooth(.55, .7, c.n(3, 4, 23)), .7)
    elif t == 'pipe': steel(c, 1.1, .5, chrome=.6); c.albedo *= (1 - smooth(.3, 1, c.v)[..., None] * (1 - V3(.70, .45, .36))); q = (c.v > .52) * (k == 0); solid(c, q * 1., V3(.05, .03, .03)); heat(c, np.maximum(q * 1., .6 * smooth(.4, 1, c.v))); soot(smooth(.4, .7, f) * .5, .6)
    elif t == 'hook': solid(c, c.ones, V3(.80, .56, .10) * (.75 + .4 * n)[..., None], 0, .45); chips(1.); steel(c, 1.5, .1, smooth(.88, .92, c.v), chrome=.7)
    elif t == 'jrag': cloth(c, OXB, sm=.12, stain=.6); u, v = c.S, c.T; solid(c, (np.abs(np.mod(v * 5, 1) - .5) < .12) * smooth(.40, .5, c.n(12, 3, 4)), BONEP, 0, .2); fray(c, .8)
    elif t == 'duct':
        p = c.P - c.data['mid']; h, r = p[..., 2], np.hypot(p[..., 0], p[..., 1]); a = np.arctan2(p[..., 0], p[..., 1]); v = c.v; pt = c.data['pt']; fi = v < pt[2]; bi = v > pt[13]; out = ~fi & ~bi; iron()
        cw = out & (h > .485) & (h < .84); solid(c, cw * smooth(.24, .31, c.n(6, 4, 8) + .07), OXB * (.72 + .55 * n)[..., None], 0, .45); lp = out & (h >= .80); zz = h - .80 - .13 * (1 - 2 * loop(c, a * 11 / PI)); tooth = np.where(r > .905, zz > 0, 1.); solid(c, lp * 1., INK, 0, .4); solid(c, lp * smooth(.0, .02, zz + .02), BONEP * (.86 + .28 * n)[..., None], 0, .45); tz = fi & (h > .60 + .26 * 2 * loop(c, a * 9 / PI))
        md = out & (h < .475) & (h > -.285); solid(c, md * smooth(.02, 0, np.abs(h - .10) - .10) * smooth(.26, .34, c.n(8, 4, 18) + .05) * (np.abs(np.abs(a) - 1.45) < .75), BONEP * (.72 + .36 * n)[..., None], 0, .4)
        for q in (.42, -.22): riv(c, a * .86, h - q, .86 * PI / 16, .022, md * 1., STEEL)
        solid(c, md * (np.abs(np.abs(a) - 2.55) < .10) * (np.abs(h - .1) < .22) * (loop(c, h / .09) < .24), V3(.02, .015, .015)); hz = out & (h <= -.29) & (h > -.50); riv(c, a * .9, h + .39, .9 * PI / 12, .026, hz * 1., STEEL); chips(.95); soot(out * smooth(.42, .66, c.n(V3(2.4, 2.4, .9), 4, 23, 1.2)) + out * smooth(-.1, -.5, h) * .5, .85)
        nz = out & (h <= -.50); steel(c, .95, .4, nz * 1., chrome=.55); c.albedo *= np.where(nz[..., None], 1 - smooth(-.6, -1.05, h)[..., None] * (1 - V3(.62, .42, .36)), 1); c.albedo *= (1 - .75 * nz * smooth(.07, .03, loop(c, a * 9 / PI)))[..., None]; heat(c, nz * smooth(-.55, -1.05, h) * .85); soot(nz * smooth(.45, .65, f) * .7, .6)
        g = fi * smooth(.80, .34, h) + bi * smooth(-1.10, -.70, h) * 1.; g = np.clip(g, 0, 1) * ~tz; solid(c, (fi | bi) * 1., V3(.05, .03, .028), 0, .25); solid(c, tz * 1., BONEP * (.80 + .3 * n)[..., None], 0, .4); lit(c, g, np.stack([.98 * g, .36 * g ** 1.5, .06 * g ** 2.2], -1) * np.where(bi, .62, 1.)[..., None]); heat(c, (fi | bi) * .6 * g)
    elif t == 'vane': steel(c, .26, .4, chrome=.35); chips(.7); heat(c, .12 * c.ones)
    elif t == 'spin': p = c.P - c.data['mid']; r = np.hypot(p[..., 0], p[..., 1]); a = np.arctan2(p[..., 0], p[..., 1]) / (2 * PI); m = smooth(.27, .23, loop(c, a + r * 5.2)); solid(c, c.ones, INK * 1.3, 0, .5); solid(c, m * smooth(.012, .03, r), BONEP, 0, .5); solid(c, smooth(.045, .035, r), OXB * 1.2, 0, .5); chips(.35)
    elif t == 'flame':
        p = c.P - c.data['mid']; h, r = p[..., 2], np.hypot(p[..., 0], p[..., 1]); a = np.arctan2(p[..., 0], p[..., 1]); fw = h > .20; lick = c.n(V3(6, 6, 3), 3, 6, 1.2); st_ = .5 + .5 * np.sin(a * 14 + 9 * r + 3 * lick); q = np.where(fw, np.clip((r - .22) / .50, 0, 1), np.clip((r - .06) / .56, 0, 1)) ** 1.15 + .40 * (lick - .5) + .26 * (st_ - .5) * smooth(.1, .4, r); q = np.clip(q, 0, 1.2)[..., None]; w, o, d = V3(1., .94, .70), V3(1., .46, .05), V3(.42, .040, .008); col_ = np.where(q < .45, w + (o - w) * (q / .45), o + (d - o) * np.clip((q - .45) / .55, 0, 1)); lit(c, c.ones, col_); c.neon = c.neon * 0 + 1.; heat(c, .12 + .40 * (1 - np.clip(q[..., 0], 0, 1)))
    elif t == 'barrel': steel(c, .62, .25, chrome=.75); solid(c, smooth(.955, .96, c.v), V3(.015, .012, .012), 0, .2); c.albedo *= (1 - smooth(.6, .95, c.v)[..., None] * (1 - V3(.62, .42, .36))); heat(c, .9 * smooth(.45, 1., c.v))
    elif t == 'jbucket': p = c.P - c.data['mid']; h, r = p[..., 2], np.hypot(p[..., 0], p[..., 1]); iron(); a = np.arctan2(p[..., 0], p[..., 1]); solid(c, (h > .19) * (r > .31) * 1., STEEL * 1.3, .7, .6); riv(c, a * .33, h - .24, .33 * PI / 6, .018, 1., INK); chips(.5); q = (r < .303) * (h > .2); lit(c, q * 1., V3(1, .96, .84))
    elif t == 'jlens': r = np.linalg.norm((c.P - c.data['mid'])[..., :2], axis=-1); rg = ridge(r / .052); lit(c, c.ones, V3(1, .985, .93)[None, None] * (1 - .16 * smooth(.5, .95, rg) * smooth(.06, .14, r))[..., None] * (1 - .10 * smooth(.20, .29, r))[..., None]); c.neon = c.neon * 0 + 1.


def bike_extra(pid):
    def f(v):
        s = PROPS[pid]['cell']; fl = dict(id='floor', m=mat(t=(0, -.55, 0))); h = lambda q: {p: hinge(STEER_P, STEER_A, q) for p in ('Fork', 'Lamp')}; man = 'man-' + pid
        return [v.shot([dict(id=pid, heat=1.), man, fl], s, (2.4, .75, 3.6), (0, .25, .15), 36), v.shot([pid, man, fl], s, (4.6, .3, .1), (0, .32, .1), 32), v.shot([dict(id=pid, parts=h(24)), fl], s, (-1.9, .9, 3.4), (0, .15, .35), 36), v.shot([pid, fl], s, (0, 1.06, 0), (0, .55, .95), 80), v.shot([dict(id=pid, heat=1.), fl], s, (-2.0, .5, -3.1), (0, .15, -.25), 36) if pid == 'riot_bike' else v.shot([dict(id=pid, heat=.5, tint=(q, 'E9DFC6'), m=mat(euler(0, 24), (1.55 * k - 1.55, 0, -.4 * (k == 1)))) for k, q in enumerate(('E0A21B', '2FB8A0', 'A23BD0'))] + [fl], s, (0, 1.2, 6.2), (0, .22, 0), 34)]
    return f


PROPS = {
    'speaker_stack': dict(geo=speaker_stack, paint=paint_stack, parts=['Low', 'High', 'Head', 'Cone', 'Plank', 'Grille', 'Wreck'], groups=[(('Low', 'High', 'Head'), 0.), (('Cone',), None), (('Plank',), None), (('Grille',), None), (('Wreck',), 0.)],
                          tint=('B80F2A', 'E9DFC6'), loose=('Cone', 'Plank', 'Grille', 'Wreck'), view=(2.1, 7.6)),
}


# ================================================================== previews: the maths of SpeedGlider.shader (glider_render.py)
def riv(c, x, y, step, r=.010, m=None, colr=None):
    """painted dome rivets on a metric grid"""
    q = np.hypot(np.mod(x, step) - step / 2, y); k = np.sqrt(np.clip(1 - (q / r) ** 2, 0, 1)); m = 1. if m is None else m; c.albedo *= (1 - .55 * m * smooth(r * 1.8, r, q) * (q >= r))[..., None]; solid(c, m * (q < r), (STEEL if colr is None else colr) * (.55 + .75 * k[..., None]), .5, .6); c.height += m * k * .004


def capsule(a, b, r0, r1=None, colr=(.42, .43, .47), nu=10):
    a, b = A_(a, float), A_(b, float); s = tube(line_center(a, b), A=interp([0, 1], [r0, r1 or r0]), ref=(0, 0, 1) if abs(nrm3(b - a)[2]) < .9 else (0, 1, 0), nu=nu, nv=8, cap=(r0, r1 or r0), part='m', tag='m', capfrac=(.25, .25)); L, N, U, V, T = surface(s); return L, N, T, np.tile(A_(colr), (len(L), 1))


def figure(pose='stand', grips=None, eye=1.63):
    """plain 1.75 m mannequin; 'ride' sits where R23PlayerAppearance puts a hoverbike rider."""
    M = []
    if pose == 'stand': e = V3(0, 1.63, 0); sh, hip = V3(0, 1.42, -.05), V3(0, .92, -.03); legs = [(V3(s * .10, .92, -.03), V3(s * .11, .48, .02), V3(s * .12, .06, -.03)) for s in (-1, 1)]; arms = [(V3(s * .19, 1.41, -.05), V3(s * .26, 1.14, -.05), V3(s * .28, .90, .04)) for s in (-1, 1)]
    else: e = V3(0, 1.06, 0); sh = e - UP * .265 - FWD * .12; hip = sh - UP * .55; legs = [(hip + RIGHT * s * .105, hip + V3(s * .285, -.17, .35), hip + V3(s * .285, -.51, .25)) for s in (-1, 1)]; arms = [(sh + V3(s * .19, -.02, 0), (sh + V3(s * .19, -.02, 0) + A_(g)) / 2 + V3(s * .09, -.10, -.02), A_(g)) for s, g in zip((-1, 1), grips)]
    M.append(capsule(e + V3(0, -.05, -.06), e + V3(0, .04, -.05), .095, .10)); M.append(capsule(hip + UP * .06, sh - UP * .05, .145, .17)); M.append(capsule(sh, e - V3(0, .1, .06), .06))
    for h, k, f in legs: M += [capsule(h, k, .085, .065), capsule(k, f, .06, .045), capsule(f + V3(0, -.02, -.04), f + V3(0, -.02, .15), .045)]
    for a, b, g in arms: M += [capsule(a, b, .055, .045), capsule(b, g, .042, .035), capsule(g, g + (g - b) * .12, .045)]
    n = 0; T = []
    for m in M: T.append(m[2] + n); n += len(m[0])
    return np.concatenate([m[0] for m in M]), np.concatenate([m[1] for m in M]), np.concatenate(T), np.concatenate([m[3] for m in M])


def mat(R=None, t=(0, 0, 0)): M = np.eye(4); M[:3, :3] = I3 if R is None else R; M[:3, 3] = t; return M
def hinge(p, axis, deg): R = rot(axis, deg); p = A_(p, float); return mat(R, p - R @ p)


class View:
    def __init__(s, root=STAGE):
        import moderngl, glider_render as GR
        s.gl, s.G, s.root, s.c = moderngl, GR, root, moderngl.create_standalone_context(backend='egl'); s.p = s.c.program(vertex_shader=GR.VS, fragment_shader=GR.FS); s.kit = {}

    def raw(s, name, parts, tex=None):
        s.kit[name] = ({n: s.c.vertex_array(s.p, [(s.c.buffer(np.concatenate([P, N, Q, C], 1).astype('f4').tobytes()), '3f 3f 2f 4f', 'p', 'n', 'uv', 'col')], s.c.buffer(np.ascontiguousarray(T, 'i4').tobytes())) for n, (P, N, Q, C, T) in parts.items()}, tex)

    def load(s, name):
        if name in s.kit: return s.kit[name]
        if name.startswith('man'): L, N, T, C = figure(*(('stand',) if name == 'man' else ('ride', PROPS[name[4:]]['grips']))); s.raw(name, {'m': (L, N, L[:, :2] * 0, np.c_[C * (.55 + .45 * (N @ nrm3(V3(.35, .85, .4)))[:, None].clip(-.4, 1)), np.ones(len(L))], T)}); return s.kit[name]
        if name == 'floor': q = 60.; P = A_([[-q, 0, -q], [-q, 0, q], [q, 0, q], [q, 0, -q]], float); s.raw(name, {'f': (P, P * 0 + UP, P[:, :2] * 0, np.tile([.27, .27, .31, 1.], (4, 1)), A_([[0, 1, 2], [0, 2, 3]]))}); return s.kit[name]
        parts = {}
        for n, (P, N, Q, col_, T) in read_bytes(f'{s.root}/{name}.bytes').items(): parts[n] = (P, N, Q, np.stack([(col_ >> k & 255) / 255 for k in (0, 8, 16, 24)], 1), T)
        tx = []
        for f in ('albedo', 'mask'): im = Image.open(f'{s.root}/{name}-{f}.png').convert('RGBA').transpose(Image.FLIP_TOP_BOTTOM); t = s.c.texture(im.size, 4, im.tobytes()); t.build_mipmaps(); t.filter = (s.gl.LINEAR_MIPMAP_LINEAR, s.gl.LINEAR); t.anisotropy = 8; tx.append(t)
        s.raw(name, parts, tx); return s.kit[name]

    def clay(s, name, parts):
        s.raw(name, {n: (P, N, Q, np.c_[A_([.62, .60, .57]) * (.35 + .65 * (.5 + .5 * N @ nrm3(V3(.45, .7, .55))))[:, None] ** 1.3, np.ones(len(P))], T) for n, P, N, Q, C, T in parts})

    def shot(s, items, size, eye, at, fov=30., ortho=None, mode=0, bg=(.36, .39, .47)):
        """items: dicts id, m (4x4), parts {name: 4x4}, hide, only, heat, warp, thump, tint. Left-handed like Unity."""
        c = s.c; W, H = size; eye, at = A_(eye, float), A_(at, float); f = nrm3(at - eye); r = nrm3(np.cross(UP if abs(f[1]) < .99 else FWD, f)); u = np.cross(f, r); V = np.eye(4); V[:3, :3] = np.stack([r, u, f]); V[:3, 3] = -V[:3, :3] @ eye; n, fa = .05, 200.; Pm = np.zeros((4, 4))
        if ortho: Pm[0, 0] = 2 / ortho; Pm[1, 1] = 2 / ortho * W / H; Pm[2, 2] = 2 / (fa - n); Pm[2, 3] = -(fa + n) / (fa - n); Pm[3, 3] = 1
        else: k = 1 / np.tan(np.radians(fov) / 2); Pm[0, 0] = k * H / W; Pm[1, 1] = k; Pm[2, 2] = (fa + n) / (fa - n); Pm[2, 3] = -2 * fa * n / (fa - n); Pm[3, 2] = 1
        ms = c.framebuffer([c.renderbuffer(size, 4, samples=8)], c.depth_renderbuffer(size, samples=8)); out = c.framebuffer([c.texture(size, 4)]); ms.use(); ms.clear(*bg, 1.); c.enable(s.gl.DEPTH_TEST | s.gl.CULL_FACE); c.front_face = 'cw'; p = s.p; p['vp'].write((Pm @ V).T.astype('f4').tobytes())
        def st(k, v):
            if k in p: p[k].value = v
        st('eye', tuple(eye)); st('albedo', 0); st('mask', 1)
        for it in items:
            if isinstance(it, str): it = dict(id=it)
            va, tx = s.load(it['id']); d = PROPS.get(it['id'], {}); hx = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)); a, b = (hx(h) for h in it.get('tint') or d.get('tint', ('FFFFFF', 'FFFFFF')))
            st('whip', 1. if tx else 0.)               # plain vertex colours must not move the mesh
            if tx: tx[0].use(0); tx[1].use(1)
            st('primary', (*a, it.get('heat', 0.))); st('accent', (*b, it.get('warp', 0.))); st('state', (1., 0., .5, it.get('thump', 0.))); st('mode', mode if mode == 1 else 0 if tx else 2)
            for n_, v in va.items():
                if n_ in it.get('hide', d.get('loose', ())) and n_ not in it.get('only', ()) or it.get('only') and n_ not in it['only']: continue
                p['model'].write((it.get('m', np.eye(4)) @ it.get('parts', {}).get(n_, np.eye(4))).T.astype('f4').tobytes()); v.render()
        c.copy_framebuffer(out, ms); im = Image.frombytes('RGBA', size, out.read(components=4)).transpose(Image.FLIP_TOP_BOTTOM).convert('RGB'); ms.release(); out.release(); return im


def grid_of(ims, n):
    w = max(i.width for i in ims); h = max(i.height for i in ims); o = Image.new('RGB', (n * w, -(-len(ims) // n) * h), (20, 20, 24)); [o.paste(im, ((k % n) * w, (k // n) * h)) for k, im in enumerate(ims)]; return o


def turntable(v, pid, **kw):
    """front, side, back three-quarter, front three-quarter."""
    y, d = PROPS[pid]['view']; C = PROPS[pid].get('at', (0, y, 0)); C = A_(C, float); size = PROPS[pid].get('cell', (640, 760)); it = [dict(id=pid, **kw)] + ([] if PROPS[pid].get('air') else [dict(id='floor', m=mat(t=(0, PROPS[pid].get('floor', 0), 0)))]); a = lambda yaw, up: C + d * V3(np.sin(np.radians(yaw)) * np.cos(np.radians(up)), np.sin(np.radians(up)), np.cos(np.radians(yaw)) * np.cos(np.radians(up)))
    return [v.shot(it, size, a(q, u), C, PROPS[pid].get('fov', 36)) for q, u in ((0, 2), (90, 3), (212, 14), (32, 8))]


def silhouette(v, pid, size, dist=40., **kw):
    """black against dusk at 40 m: magnified, with the true headset size (25 px per degree) in the corner."""
    y, d = PROPS[pid]['view']; C = V3(0, PROPS[pid].get('at', (0, y, 0))[1], 0); fov = 2 * np.degrees(np.arctan(np.tan(np.radians(PROPS[pid].get('fov', 36) / 2)) * d / dist)); yaw = np.radians(PROPS[pid].get('sil', 18)); e = C + dist * V3(np.sin(yaw), .04, np.cos(yaw)); im = v.shot([dict(id=pid, **kw)], size, e, C, fov, mode=1, bg=(.80, .78, .73)); h = max(8, int(round(fov * 25))); s = v.shot([dict(id=pid, **kw)], (int(h * size[0] / size[1]), h), e, C, fov, mode=1, bg=(.80, .78, .73)); q = Image.new('RGB', size, (255, 255, 255)); q.paste(s, (6, size[1] - h - 6 if h < .3 * size[1] else 6)); im = ImageChops.darker(im.convert('RGB'), q); return im


def sheet(v, pid):
    d = PROPS[pid]; cell = d.get('cell', (640, 760)); ims = turntable(v, pid); ims.insert(3, silhouette(v, pid, cell)); extra = d['extra'](v) if 'extra' in d else []; im = grid_of(ims[:5] + [e.resize(cell, Image.LANCZOS) if e.size != cell else e for e in extra], 5 if len(extra) % 5 == 0 else 4); im.save(f'{WORK}/evidence/{pid}.png'); print('saved', f'{WORK}/evidence/{pid}.png', im.size)


def stack_extra(v):
    lay = lambda n, t, R=None: dict(id='speaker_stack', only=(n,), m=mat(R, t)); s = (640, 760); hot = dict(id='speaker_stack', heat=1., thump=1.)
    return [v.shot([dict(id='speaker_stack', heat=.55, thump=.5), 'floor'], s, (3.2, 1.7, 6.6), (0, 2.1, 0), 36), v.shot([hot, 'floor'], s, (3.2, 1.7, 6.6), (0, 2.1, 0), 36), v.shot(['speaker_stack', 'floor'], s, (.3, 1.65, 2.3), (0, 1.9, .3), 62), v.shot([lay('Wreck', (0, 0, 0)), 'floor'], s, (1.6, 1.6, 2.7), (0, .35, 0), 40),
            v.shot([lay('Cone', (-.35, .35, 0), euler(-10, 25)), lay('Cone', (.40, .35, 0), euler(0, 205)), lay('Plank', (-.35, 1.0, 0), euler(0, 20, 75)), lay('Plank', (.75, 1.1, 0), euler(0, 190, 20)), lay('Grille', (0, 1.75, 0), euler(0, 15)), 'floor'], s, (.6, 1.3, 3.6), (.1, 1.0, 0), 38)]


PROPS['speaker_stack']['extra'] = stack_extra


for g_, d_ in {'riot_bike': dict(geo=riot_bike, paint=paint_riot, parts=['Body', 'Fork', 'Lamp', 'PodL', 'PodR'], tint=('FFFFFF', 'FFFFFF')),
               'thief_bike': dict(geo=thief_bike, paint=paint_thief, parts=['Body', 'Fork', 'PodL', 'PodR'], tint=('2FB8A0', 'E9DFC6'), at=(0, .34, .02), view=(.2, 3.9))}.items(): PROPS[g_] = dict(d_, groups=[(tuple(d_['parts']), None)], at=d_.pop('at', (0, .16, .05)), view=d_.pop('view', (.2, 4.0)), cell=(900, 640), floor=-.55, grips=GRIPS, sil=35, extra=bike_extra(g_))


FL = lambda y: dict(id='floor', m=mat(t=(0, y, 0)))
def tape_extra(v):
    s = (640, 560); i = 'bootleg_tape'; o = lambda x: (x * EYE, .022, 0); sp = {'ReelL': hinge(o(-1), FWD, 25), 'ReelR': hinge(o(1), FWD, 40)}; return [v.shot([dict(id=i, parts=sp)], s, (.12, .10, .62), (0, .03, 0), 46), v.shot([dict(id=i, parts=sp)], s, (.55, .55, .60), (0, .05, 0), 34), v.shot([dict(id=i, tint=('2FB8A0', 'FF3D6E'))], s, (-.5, .1, .8), (0, .05, 0), 34), v.shot(['man', dict(id=i, m=mat(euler(0, 25), (.42, 1.0, .25))), 'floor'], s, (.6, 1.2, 2.7), (.1, .95, 0), 42), v.shot([i], s, (0, .02, 20.), (0, .02, 0), 2.2)]
def core_extra(v):
    s = (640, 640); i = 'heist_core'; return [v.shot([dict(id=i, heat=1.)], s, (.12, .08, .50), (0, 0, 0), 50), v.shot([dict(id=i, parts={'Reel': mat(rot(FWD, 50))})], s, (.35, .40, .40), (0, 0, 0), 38), v.shot([dict(id=i, tint=('2FB8A0', '4FE0FF'))], s, (-.45, .1, .5), (0, 0, 0), 38), v.shot(['man', dict(id=i, m=mat(euler(0, 20), (.0, 1.0, .36))), 'floor'], s, (.9, 1.2, 2.6), (0, .95, 0), 42), v.shot([i], s, (0, 0, 15.), (0, 0, 0), 2.6)]
def lock_extra(v):
    s = (640, 760); i = 'heist_lock'; op = lambda q: {'Door': hinge(DOOR_H, UP, -q)}; fl = FL(0); return [v.shot([dict(id=i, heat=1.), fl], s, (1.2, 1.2, 2.6), (0, .74, 0), 38), v.shot([dict(id=i, only=('Case', 'Door'), parts=op(112)), fl], s, (.55, 1.1, 2.6), (-.1, .74, 0), 42), v.shot([dict(id=i, only=('Case', 'Door'), parts=op(125)), fl], s, (.35, 1.0, 1.0), (0, .74, 0), 62), v.shot([i, fl], s, (.35, 1.0, 1.15), (0, .74, .1), 62), v.shot(['man', dict(id=i, m=mat(None, (.85, 0, 0)), heat=.4), fl], s, (.9, 1.3, 4.6), (.4, .85, 0), 32)]
def stage_extra(v):
    s = (640, 760); i = 'stage_light'; ps = lambda a, b: {'Yoke': mat(rot(UP, a)), 'Head': mat(rot(UP, a)) @ hinge(PIN, RIGHT, b)}; return [v.shot([dict(id=i, parts=ps(25, 40), heat=.6)], s, (.35, -.75, 1.5), (0, -.42, 0), 40), v.shot([dict(id=i, parts=ps(-50, 85), tint=('2FB8A0', 'FF3D6E'))], s, (.6, -.9, 1.4), (0, -.42, 0), 40), v.shot([dict(id=i, parts=ps(0, 20))], s, (.28, -.62, .72), (0, -.52, 0), 50), v.shot([dict(id=i, parts=ps(150, 10), heat=1.)], s, (.45, -.25, 1.3), (0, -.42, 0), 42), v.shot([dict(id=i, parts=ps(-90, -30), tint=('B80F2A', '55C8FF'))], s, (.5, -.3, 1.4), (0, -.42, 0), 40)]


PROPS['bootleg_tape'] = dict(geo=bootleg_tape, paint=paint_tape, parts=['Case', 'ReelL', 'ReelR'], groups=[(('Case', 'ReelL', 'ReelR'), None)], tint=('B80F2A', 'FFB23E'), at=(0, .04, 0), view=(.04, 1.25), cell=(640, 560), air=1, tex=1024, extra=tape_extra)
PROPS['stage_light'] = dict(geo=stage_light, paint=paint_stage, parts=['Clamp', 'Yoke', 'Head'], groups=[(('Clamp',), None), (('Yoke',), None), (('Head',), None)], tint=('B80F2A', 'FFD9A0'), at=(0, -.40, .04), view=(-.40, 1.75), cell=(640, 760), air=1, tex=1024, extra=stage_extra)
PROPS['heist_lock'] = dict(geo=heist_lock, paint=paint_lock, parts=['Case', 'Bulb', 'Door'], groups=[(('Case',), 0.), (('Bulb',), None), (('Door',), None)], tint=('5E7F78', 'FFA23A'), at=(0, .76, 0), view=(.76, 2.9), cell=(640, 760), extra=lock_extra)
PROPS['heist_core'] = dict(geo=heist_core, paint=paint_core, parts=['Case', 'Reel'], groups=[(('Case',), None), (('Reel',), None)], tint=('B80F2A', 'FFA23A'), at=(0, -.01, 0), view=(0, .95), cell=(640, 640), air=1, tex=1024, extra=core_extra)

def jet_extra(v):
    i = 'heist_jet'; s = (900, 640); night = (.030, .034, .055); tk = lambda q: {**{e + d: hinge(JET_E * V3(-1 if d == 'L' else 1, 1, 1), RIGHT, q) for e in ('Engine', 'Flame') for d in 'LR'}}; far = v.shot([i], (320, 228), (0, 1.0, 60), (0, .1, 0), 228 / 25., bg=night).resize(s, Image.NEAREST)
    return [far, v.shot([i], s, (6.4, 2.2, 10.0), (0, .1, .3), 32, bg=night), v.shot([dict(id=i, heat=.6, thump=.5)], s, (3.0, -8.5, 6.0), (0, 0, .1), 40, bg=night), v.shot([dict(id=i, heat=1., parts=tk(-80))], s, (5.6, 1.6, 8.0), (0, .1, .2), 40), v.shot([i], s, (.9, .1, 6.4), (0, .12, 2.6), 46), v.shot([dict(id=i, heat=.5)], s, (-5.0, 2.6, -8.6), (0, .1, -.4), 40)]


PROPS['heist_jet'] = dict(geo=heist_jet, paint=paint_jet, parts=['Body', 'Lamp', 'EngineL', 'EngineR', 'FlameL', 'FlameR', 'GunL', 'GunR'], groups=[(('Body', 'Lamp', 'GunL', 'GunR'), None), (('EngineL', 'EngineR', 'FlameL', 'FlameR'), None)], tint=('FFFFFF', 'FFFFFF'), at=(0, .12, 0), view=(.12, 10.6), cell=(900, 640), air=1, tex=1024, fov=40, sil=0, extra=jet_extra)


def lineup(v, out):
    """every prop to one scale on one floor beside a 1.75 m figure."""
    r = lambda i, x, y=0., yaw=22., z=0., **k: dict(id=i, m=mat(euler(0, yaw), (x, y, z)), **k); it = [r('speaker_stack', -4.35, yaw=14, heat=.4, hide=('Cone', 'Plank', 'Grille', 'Wreck')), r('man', -2.75, yaw=10), r('riot_bike', -1.05, .55, 62), r('thief_bike', 1.85, .55, 62), r('heist_lock', 3.75, yaw=8), r('bootleg_tape', 4.85, 1.05, 15), r('heist_core', 5.60, 1.05, 15), r('stage_light', 5.25, 2.70, 25), 'floor']
    v.shot(it, (3600, 1500), (.55, 1.9, 26.), (.55, 1.95, 0), None, ortho=12.4).save(out); print('saved', out)


# ================================================================== files
def install(ids):
    import build_v030_gliders as G
    dst = os.path.join(os.path.dirname(G.INSTALL), 'SpeedProps'); os.makedirs(dst, exist_ok=True)
    def meta(path, body):
        if not os.path.exists(path + '.meta'): open(path + '.meta', 'w').write('fileFormatVersion: 2\nguid: ' + hashlib.md5(('warp-v030-prop:' + os.path.basename(path)).encode()).hexdigest() + '\n' + body)
    meta(dst, G.META_DIR)
    for g in ids:
        n = PROPS[g].get('tex', 2048)
        for f, m in ((f'{g}.bytes', G.META_TEXT), (f'{g}-albedo.png', G.tex_meta(1, n)), (f'{g}-mask.png', G.tex_meta(0, n // 2))): shutil.copyfile(f'{STAGE}/{f}', f'{dst}/{f}'); meta(f'{dst}/{f}', m)
    print('installed', ids, dst)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--only', default=''); ap.add_argument('--out', default='')
    for f in ('install', 'clay', 'sheet', 'lineup'): ap.add_argument('--' + f, action='store_true')
    a = ap.parse_args(); ids = [g for g in PROPS if not a.only or g in a.only.split(',')]
    if a.install: install(ids); sys.exit()
    if a.clay:
        parts = {g: make(g, True) for g in ids}; v = View()
        for g in ids: v.clay(g, parts[g]); grid_of(turntable(v, g) + (PROPS[g]['extra'](v) if 'extra' in PROPS[g] else []), 4).save(a.out or f'{WORK}/work/clay_{g}.png')
        sys.exit()
    if a.sheet:
        v = View(); [sheet(v, g) for g in ids]; sys.exit()
    if a.lineup: lineup(View(), a.out or f'{WORK}/evidence/lineup.png'); sys.exit()
    for g in ids: t0 = time.time(); make(g); print(f'  {time.time() - t0:.1f}s', flush=True)
