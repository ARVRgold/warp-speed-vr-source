"""Warp Speed 0.3.0: the eight you race against. Every one is a mascot of the game's own cast on an instrument that can fly.

  python racer_band.py build   --out DIR [--only a,b]    <id>.bytes (one mesh, one draw) and <id>.png (one 1024 sheet)
  python racer_band.py look    --out DIR [--only a,b]    look-<id>.jpg, six views each, and look-all.jpg from behind at race distance
  python racer_band.py install --out DIR                 into Speed/Skyjack/Resources/SkyjackBand

Space: the race's craft space, +z forward, +y up, the game draws it at 1.7 times this size. The rider is posed by the ends of its limbs
(hips, hands, feet) and thinned out with Blender's edge collapse. The sheet holds the rider's own prints, its paws and the instrument's."""
import argparse, json, os, shutil, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'speed-outfits')]
import avatar_render as AR
AP = os.path.join(ROOT, 'Assets/StreamingAssets/PlayableR23/Appearance'); INSTALL = os.path.join(ROOT, 'Assets/Ashfall/Integration/Playable/Speed/Skyjack/Resources/SkyjackBand')
PI, S, K = np.pi, 1024, .70         # K: craft units per metre of rider
BIG = 1.20                          # heads and paws are drawn larger than life, to be read from forty metres away
V = lambda *a: np.array(a, float)
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def euler(yaw, pitch=0., roll=0.):     # Unity's order: roll, then pitch (nose down is positive), then yaw
    y, p, r = np.radians((yaw, pitch, roll)); cy, sy, cp, sp, cr, sr = np.cos(y), np.sin(y), np.cos(p), np.sin(p), np.cos(r), np.sin(r)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])

# ------------------------------------------------------------------ the sheet
BODY, HAND, DECK, SIDE = (0, 0, 768, 768), (768, 0, 256, 256), (768, 256, 256, 512), (0, 768, 512, 256)
SW = [(512 + 128 * i, 768, 128, 256) for i in range(4)]
def at(rect, u, v, pad=3): x, y, w, h = rect; return np.stack([(x + pad + np.asarray(u) * (w - 2 * pad)) / S, 1 - (y + pad + np.asarray(v) * (h - 2 * pad)) / S], -1)       # v runs down the picture

# ------------------------------------------------------------------ solids: every one is closed, so its winding can be told from its volume
class Mesh:
    def __init__(s): s.P, s.Q = [], []
    def add(s, P, UV, T, solid=True):
        P, UV, T = np.asarray(P, float), np.asarray(UV, float), np.asarray(T, int); p = P[T]
        if solid and np.einsum('ij,ij->', p[:, 0] - P.mean(0), np.cross(p[:, 1] - P.mean(0), p[:, 2] - P.mean(0))) < 0: T = T[:, ::-1]
        s.P.append(P[T]); s.Q.append(UV[T])
    def grid(s, P, rect, uv=None, rep=(1, 1), solid=True, inside=False):
        """P[v, u]: a sheet closed onto itself. rep: how often the swatch runs around and along; the picture is mirrored back and forth, so it has no seam"""
        h, w = P.shape[:2]; U, W = np.meshgrid(np.linspace(0, rep[0], w), np.linspace(0, rep[1], h)); tri = lambda t: 1 - np.abs(np.mod(t, 2) - 1); Q = at(rect, tri(U), tri(W)) if uv is None else uv
        i = np.arange(h * w).reshape(h, w); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); s.add(P.reshape(-1, 3), Q.reshape(-1, 2), np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), solid); s.P[-1] = s.P[-1][:, ::-1] if inside else s.P[-1]; s.Q[-1] = s.Q[-1][:, ::-1] if inside else s.Q[-1]
    def tube(s, pts, r, sw, nu=9, nv=None, flat=1., rep=(2, 1), up=(0, 1, 0), smoothing=True):
        pts = np.asarray(pts, float); n = nv or (len(pts) if not smoothing or len(pts) < 3 else (len(pts) - 1) * 3 + 1); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; t = np.linspace(0, d[-1], n) if smoothing or len(pts) < 3 else d; r = np.interp(t, d, r if np.ndim(r) else [r] * len(d))
        if smoothing and len(pts) > 2:
            m = np.gradient(pts, d, axis=0); k = np.clip(np.searchsorted(d, t, 'right') - 1, 0, len(d) - 2); h = (d[k + 1] - d[k])[:, None]; x = ((t - d[k])[:, None]) / h; c = (2 * x ** 3 - 3 * x ** 2 + 1) * pts[k] + (x ** 3 - 2 * x ** 2 + x) * h * m[k] + (-2 * x ** 3 + 3 * x ** 2) * pts[k + 1] + (x ** 3 - x ** 2) * h * m[k + 1]
        else: c = np.stack([np.interp(t, d, pts[:, i]) for i in range(3)], 1)
        w = unit(np.gradient(c, t, axis=0)); a = unit(np.cross(np.broadcast_to(V(*up), w.shape) + 1e-4, w)); b = np.cross(w, a); g = np.linspace(0, 2 * PI, nu + 1); ring = c[:, None] + (a[:, None] * np.cos(g)[None, :, None] + b[:, None] * np.sin(g)[None, :, None] * flat) * r[:, None, None]
        s.grid(np.concatenate([np.repeat(c[:1, None], nu + 1, 1), ring, np.repeat(c[-1:, None], nu + 1, 1)]), sw, rep=rep)
    def lathe(s, prof, sw, o=(0, 0, 0), R=None, nu=14, rep=(2, 1), squash=(1, 1), uv=None, inside=False, disc=None):
        """prof [(along +z, radius)], closed when it starts and ends on the axis"""
        z, r = np.array(prof, float).T; g = np.linspace(0, 2 * PI, nu + 1); P = np.stack([np.cos(g)[None] * r[:, None] * squash[0], np.sin(g)[None] * r[:, None] * squash[1], np.broadcast_to(z[:, None], (len(z), nu + 1))], -1); uv = uv if disc is None else at(disc[0], .5 - P[..., 0] / disc[1] * .5, .5 * (.5 - P[..., 1] / disc[1] * .5)).reshape(-1, 2); s.grid(P @ (np.eye(3) if R is None else R).T + V(*o), sw, rep=rep, uv=uv, inside=inside)
    def horn(s, o, R, L, r0, r1, sw, throat, teeth=0, tooth=None, lip=None, nu=16):
        """a bell: opens toward local -z, its throat is a second picture, teeth stand on the rim"""
        t = np.linspace(0, 1, 6); f = lambda q: r0 + (r1 - r0) * q ** 2.3; s.lathe([(0, 0), *[(-L * q, f(q)) for q in t], (-L * .97, f(.97) * .93)], sw, o, R, nu, rep=(4, 1)); s.lathe([(-L * .97, f(.97) * .94), (-L * .72, f(.72) * .86), (-L * .40, f(.40) * .72), (-L * .18, 0)], throat, o, R, nu, rep=(2, 1), inside=True)
        g = np.linspace(0, 2 * PI, nu + 1); ring = np.stack([np.cos(g) * r1, np.sin(g) * r1, 0 * g - L], -1); s.ring(V(*o) + V(0, 0, -L) @ R.T, R, r1 * .97, .022 + r1 * .07, lip or sw, nu)
        for k in range(teeth): a = 2 * PI * (k + .5) / teeth; c = V(np.cos(a), np.sin(a), 0); p = c * r1 * .95 + V(0, 0, -L); d = unit(-c * .75 + V(0, 0, -.65)); s.spike(V(*o) + R @ p, R @ d, r1 * (.52 if k % 2 else .40), r1 * .155, tooth or sw)
    def ring(s, c, R, r, w, sw, nu=16, nv=6): g, q = np.meshgrid(np.linspace(0, 2 * PI, nu + 1), np.linspace(0, 2 * PI, nv + 1)); P = np.stack([np.cos(g) * (r + w * np.cos(q)), np.sin(g) * (r + w * np.cos(q)), w * np.sin(q)], -1); s.grid(P @ R.T + V(*c), sw, rep=(4, 1))
    def spike(s, p, d, L, r, sw, n=5, bend=0.): d = unit(V(*d)); a = unit(np.cross(d, [.3, 1, .2])); b = np.cross(d, a); g = np.linspace(0, 2 * PI, n + 1); c = np.cos(g)[:, None] * a + np.sin(g)[:, None] * b; p = V(*p); s.grid(np.stack([np.repeat(p[None], n + 1, 0), p + c * r, p + d * L * .5 + c * r * .62 + V(0, bend * .3, 0), np.repeat((p + d * L + V(0, bend, 0))[None], n + 1, 0)]), sw, rep=(1, 1))
    def ball(s, c, r, sw, R=None, nu=14, nv=9, rep=(2, 1), face=None):
        """face: a rect; its picture is laid on from the front (+z)"""
        th = np.linspace(0, PI, nv); g = np.linspace(0, 2 * PI, nu + 1); P = np.stack([np.sin(th)[:, None] * np.cos(g), np.sin(th)[:, None] * np.sin(g), np.broadcast_to(np.cos(th)[:, None], (nv, nu + 1))], -1); uv = None if face is None else at(face, .5 - P[..., 0] * .5, .5 - P[..., 1] * .5).reshape(-1, 2); s.grid(P * np.asarray(r) @ (np.eye(3) if R is None else R).T + V(*c), sw, uv=uv, rep=rep)
    def box(s, c, size, sw, R=None, top=None, front=None, bev=.0):
        R = np.eye(3) if R is None else R; h = V(*size) / 2; c = V(*c)
        for ax in range(3):
            for sg in (-1, 1):
                n = np.zeros(3); n[ax] = sg; u = V(0, 0, 1) if ax == 0 else V(1, 0, 0); w = np.cross(n, u); q = [n * h + a * u * h + b * w * h for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; P = np.array(q)
                if ax == 1 and sg == 1 and top is not None: uv = at(top, .5 + P[:, 0] / size[0], .5 - P[:, 2] / size[2])
                elif ax == 2 and front is not None: uv = at(front, .5 - sg * P[:, 0] / size[0], .5 - P[:, 1] / size[1])
                else: a0, a1 = [i for i in range(3) if i != ax]; m = max(size); uv = at(sw, .5 + P[:, a0] / m, .5 + P[:, a1] / m)
                T = np.array([[0, 1, 2], [0, 2, 3]]); T = T[:, ::-1] if np.cross(P[1] - P[0], P[2] - P[0]) @ n < 0 else T; s.add(P @ R.T + c, uv, T, False)
    def slab(s, out, y, th, top, side, under=None, bevel=.03, art=None, arch=0.):
        """an outline (x, z) cut from a plank: a picture on top, art = the outline's box in that picture"""
        out = np.asarray(out, float); out = out[::-1] if area(out) < 0 else out; e = unit(np.roll(out, -1, 0) - out); n = unit(np.stack([e[:, 1], -e[:, 0]], 1) + np.roll(np.stack([e[:, 1], -e[:, 0]], 1), 1, 0)); lo, hi = out.min(0), out.max(0); inn = out - n * bevel; T = earclip(inn); m = len(out)
        x0, z0, x1, z1 = art or (lo[0], lo[1], hi[0], hi[1]); tuv = lambda q: at(top, (q[:, 0] - x0) / (x1 - x0), 1 - (q[:, 1] - z0) / (z1 - z0)); Y = lambda q, d: np.full(len(q), y + d) + arch * (1 - (q[:, 0] / max(hi[0], 1e-6)) ** 2) * (d > 0); lay = lambda q, d: np.stack([q[:, 0], Y(q, d), q[:, 1]], 1)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[out, out[:1]], axis=0), axis=1))]; d /= d[-1]; A, B_ = lay(inn, th / 2), lay(out, th / 2 - bevel); C, D = lay(out, -th / 2 + bevel), lay(inn, -th / 2); w = lambda X: np.r_[X, X[:1]]
        F = lambda P, tri, sg: tri if np.cross(P[tri[0, 1]] - P[tri[0, 0]], P[tri[0, 2]] - P[tri[0, 0]])[1] * sg > 0 else tri[:, ::-1]; s.add(A, tuv(inn), F(A, T, 1), False); s.add(D, tuv(inn) if under is None else at(under, (inn[:, 0] - lo[0]) / (hi - lo)[0], (inn[:, 1] - lo[1]) / (hi - lo)[1]), F(D, T, -1), False)
        band = np.stack([w(A), w(B_), w(C), w(D)]); i = np.arange(band.shape[0] * (m + 1)).reshape(4, m + 1); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); T2 = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); P2 = band.reshape(-1, 3); f = np.cross(P2[T2[:, 1]] - P2[T2[:, 0]], P2[T2[:, 2]] - P2[T2[:, 0]]); mid = P2[T2].mean(1); nn = np.r_[n, n[:1]]; near = (T2[:, 0] % (m + 1)); sg = np.sum(f[:, [0, 2]] * nn[near], 1).sum(); T2 = T2[:, ::-1] if sg < 0 else T2
        tri = lambda t: 1 - np.abs(np.mod(t, 2) - 1); uv = at(side, np.broadcast_to(np.array([.02, .2, .8, .98])[:, None], (4, m + 1)), np.broadcast_to(tri(d * 6)[None], (4, m + 1))).reshape(-1, 2); s.add(P2, uv, T2, False)
    def fin(s, quad, th, sw, art=None, n=5, sag=0.):
        """a thin wing between its root (a, b) and its tip (c, d): a front, b back, c tip back, d tip front"""
        a, b, c, d = [V(*q) for q in quad]; nrm = unit(np.cross(d - a, b - a)); u, w = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, 4)); M = (a * (1 - w[..., None]) + b * w[..., None]) * (1 - u[..., None]) + (d * (1 - w[..., None]) + c * w[..., None]) * u[..., None] + V(0, 1, 0) * (np.sin(u * PI) * sag)[..., None]; k = (th / 2 * np.sin(np.clip(w * .92 + .04, 0, 1) * PI) * (1 - .6 * u) * (np.abs(u - .5) < .499))[..., None]
        P = np.concatenate([M + nrm * k, (M - nrm * k)[::-1]]); P = np.concatenate([P, P[:1]]); uv1 = at(art or sw, u, w); uv = np.concatenate([uv1, uv1[::-1], uv1[:1]]); s.grid(P, sw, uv=uv)
    def ribbon(s, pts, w, th, sw, rep=2):
        pts = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; t = np.linspace(0, d[-1], len(pts) * 2 - 1); c = np.stack([np.interp(t, d, pts[:, i]) for i in range(3)], 1); w = np.interp(t, d, w); f = unit(np.gradient(c, axis=0)); up = unit(np.cross(f, unit(np.cross(V(0, 1, 0) + 1e-3, f)))); x = np.cross(up, f); e = lambda a, b: c + up * (w * a)[:, None] + x * (th * b); s.grid(np.stack([e(-1, 0), e(0, 1), e(1, 0), e(0, -1), e(-1, 0)], 1), sw, rep=(2, rep), solid=True)
def area(p): return np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) / 2
def earclip(p):
    I, T = list(range(len(p))), []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(I) > 3:
        best = None
        for k in range(len(I)):
            a, b, c = I[k - 1], I[k], I[(k + 1) % len(I)]; A = cr(p[a], p[b], p[c])
            if A <= 1e-12 or any(cr(p[a], p[b], p[j]) >= 0 and cr(p[b], p[c], p[j]) >= 0 and cr(p[c], p[a], p[j]) >= 0 for j in I if j not in (a, b, c)): continue
            q = A / (np.linalg.norm(p[a] - p[c]) ** 2 + 1e-9)
            if best is None or q > best[0]: best = (q, k, (a, b, c))
        if best is None: best = (0, 0, (I[-1], I[0], I[1]))
        T.append(best[2]); I.pop(best[1])
    return np.array(T + [tuple(I)])
def mirror(half): h = np.asarray(half, float); return np.r_[h, (h * [-1, 1])[::-1][(1 if abs(h[-1, 0]) < 1e-9 else 0):len(h) - (1 if abs(h[0, 0]) < 1e-9 else 0)]]
def spline(pts, n=5):         # a closed soft outline through a few points
    p = np.asarray(pts, float); a, b, c, d = np.roll(p, 1, 0), p, np.roll(p, -1, 0), np.roll(p, -2, 0); t = (np.arange(n) / n)[:, None, None]; q = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3); return q.transpose(1, 0, 2).reshape(-1, 2)

# ------------------------------------------------------------------ the rider
def limb(a, t, l1, l2, pole):
    """two bones from a to t with the joint toward pole"""
    a, t = V(*a), V(*t); d = t - a; L = min(np.linalg.norm(d), (l1 + l2) * .985); d = unit(d); t = a + d * L; x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = np.sqrt(max(l1 * l1 - x * x, 0)); p = V(*pole); p = unit(p - d * (p @ d)); return a + d * x + p * h, t
def rider(kit, hip, spine, belt, head, hands, feet, elbows, knees, toes, palms):
    """hip, hands, feet in craft units; spine, belt, head = (yaw, pitch, roll); everything inside runs in metres around the hips"""
    parts = AR.read_meshbin(os.path.join(AP, kit + '.meshbin')); pts = {}
    for p in parts: pts.setdefault(p['name'], []).append(p['pos'])
    pts = {k: np.concatenate(v) for k, v in pts.items()}; Rt, Rb, Rh = euler(*spine), euler(*belt), euler(*head); hip = V(*hip); m = lambda q: (V(*q) - hip) / K; xf = {}; I1 = np.ones(3)
    xf['Belt'] = (V(0, 0, 0), Rb, I1); xf['Jacket'] = (Rt @ V(0, .29, 0), Rt, V(1, .55, 1)); xf['ChestPlate'] = (Rt @ V(0, .33, .17), Rt, I1); neck = Rt @ V(0, .585, -.015); xf['AvatarHead'] = (neck - Rh @ V(0, 1.488, .005) * BIG, Rh, I1 * BIG); ends, joints = {}, []
    for i, (sd, pre) in enumerate(((-1, 'L'), (1, 'R'))):
        a = Rb @ V(sd * .105, 0, 0); kn, an = limb(a, m(feet[i]), .40, .39, knees[i])
        for lab, p, q, d in (('Thigh', a, kn, .14), ('Shin', kn, an, .115)): along = unit(q - p); side = Rb @ V(1, 0, 0); ac = unit(side - along * (side @ along)); xf[pre + lab] = ((p + q) / 2, AR.look_rotation(np.cross(ac, along), along), V(d, np.linalg.norm(q - p), d))
        joints += [(pre + 'Thigh', a, .070, 1), (pre + 'Thigh', kn, .062, -1)]
        Rf = euler(*toes[i]); xf[pre + 'Boot'] = (an + Rf @ V(0, -.04, .045), Rf, I1)
        sh = Rt @ V(sd * .205, .56, 0); el, wr = limb(sh, m(hands[i]), .305, .27, elbows[i])
        for lab, p, q, d in (('UpperArm', sh, el, .105), ('Forearm', el, wr, .085)): lf, lt = AR.span(pts[pre + lab]); xf[pre + lab] = AR.fit_segment(lf, lt, p, q, d)
        ends[i] = (wr, unit(wr - el)); joints += [(pre + 'UpperArm', sh, .062, 1), (pre + 'UpperArm', el, .050, -1)]
    out = []
    for p in parts:
        o, R, s = xf[p['name']]; P = (p['pos'] * s) @ R.T + o; T = p['idx']; N = unit((p['nrm'] / s) @ R.T); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T[:, ::-1] if np.sum(f * N[T[:, 0]]) < 0 else T; uv = p['uv']; out.append((p['name'], P * K + hip, np.stack([(uv[:, 0] * BODY[2]) / S, 1 - (1 - uv[:, 1]) * BODY[3] / S], 1), T))
    tex = np.asarray(Image.open(os.path.join(AP, kit + '-body-baseColor.png')).convert('RGB').resize((BODY[2], BODY[3]), Image.LANCZOS), float); done = {n: (P, uv) for n, P, uv, T in out}
    for name, c, rad, end in joints:       # one plain color of the limb it belongs to
        P, uv = done[name]; c = c * K + hip; near = np.argsort(np.linalg.norm(P - c, axis=1))[:60]; px = tex[np.clip(((1 - uv[near, 1]) * S).astype(int), 0, BODY[3] - 1), np.clip((uv[near, 0] * S).astype(int), 0, BODY[2] - 1)]; best = near[np.argmin(np.linalg.norm(px - np.median(px, 0), axis=1))]; b = Mesh(); b.ball(c, rad * K, HAND, nu=9, nv=7); q = np.concatenate(b.P).reshape(-1, 3); out.append(('Joint', q, np.repeat(uv[best][None], len(q), 0), np.arange(len(q)).reshape(-1, 3)))
    import hands_paint as HP
    for i, side in enumerate(('left', 'right')):
        P, N, uv, T = HP.posed(HANDS, side, 'grip'); wr, d = ends[i]; pal = V(*palms[i]); z = d; y = unit(-pal - z * (-pal @ z)); x = np.cross(y, z); R = np.stack([x, y, z], 1); q = (P - V(0, .023, -.052)) * BIG * 1.06; P = q @ R.T + wr; N = N @ R.T; f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T[:, ::-1] if np.sum(f * N[T[:, 0]]) < 0 else T; out.append(('Hand', P * K + hip, np.stack([(HAND[0] + uv[:, 0] * HAND[2]) / S, 1 - (HAND[1] + (1 - uv[:, 1]) * HAND[3]) / S], 1), T))
    return out, [(wr * K + hip, d) for wr, d in (ends[0], ends[1])]
HANDS = '/home/you/ashfall/campaign/speed/v030/characters/hands/stage'
def thin(P, UV, T, goal):
    """edge collapse that keeps the prints where they are"""
    import bpy
    _, first, w = np.unique(np.round(P * 2e4).astype(np.int64), axis=0, return_index=True, return_inverse=True); w = w.ravel(); F = w[T]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, T = F[ok], T[ok]; key = np.sort(F, 1); _, one = np.unique(key, axis=0, return_index=True); F, T = F[one], T[one]
    me = bpy.data.meshes.new('m'); me.from_pydata((P[first] * 10).tolist(), [], F.tolist()); lay = me.uv_layers.new(name='u'); lay.data.foreach_set('uv', UV[T].reshape(-1).astype('f4')); ob = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(ob)
    if goal < len(F): d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = goal / len(F); d.use_collapse_triangulate = True
    g = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = g.to_mesh(); q.calc_loop_triangles(); v = np.empty(len(q.vertices) * 3, 'f4'); q.vertices.foreach_get('co', v); lt = np.empty(len(q.loop_triangles) * 3, 'i4'); q.loop_triangles.foreach_get('loops', lt); lv = np.empty(len(q.loops), 'i4'); q.loops.foreach_get('vertex_index', lv); uv = np.empty(len(q.loops) * 2, 'f4'); q.uv_layers[0].data.foreach_get('uv', uv)
    out = v.reshape(-1, 3)[lv[lt]].reshape(-1, 3, 3) / 10., uv.reshape(-1, 2)[lt].reshape(-1, 3, 2).astype(float); g.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return out

def finish(P, Q, crease=52):
    """corner soup -> vertices with creased normals"""
    import boss_kit as B
    f = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ar = np.linalg.norm(f, axis=1); ok = ar > 1e-9; P, Q, f, ar = P[ok], Q[ok], f[ok], ar[ok]; M = P.reshape(-1, 3); _, w = np.unique(np.round(M / 2e-5).astype(np.int64), axis=0, return_inverse=True); W = w.ravel().reshape(-1, 3); order = np.argsort(W.ravel(), kind='stable'); start = np.searchsorted(W.ravel()[order], np.arange(W.max() + 2)); N = np.empty((len(P), 3, 3))
    B._corner_normals(W.astype(np.int64), start.astype(np.int64), (order // 3).astype(np.int64), f, f / ar[:, None], np.cos(np.radians(crease)), N); A = np.c_[M, N.reshape(-1, 3), Q.reshape(-1, 2)]; _, i, inv = np.unique(np.round(A * np.r_[[2e4] * 3, [200] * 3, [8192] * 2]).astype(np.int64), axis=0, return_index=True, return_inverse=True); return A[i, :3], unit(A[i, 3:6]), A[i, 6:], inv.ravel().reshape(-1, 3)
def shade(P, N, T, rays=48):
    """how much sky every vertex sees, with the whole craft in the way"""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    tree = BVHTree.FromPolygons(P.tolist(), T.tolist()); i = np.arange(rays) + .5; y = 1 - 2 * i / rays; r = np.sqrt(1 - y * y); a = PI * (1 + 5 ** .5) * i; D = np.stack([r * np.cos(a), y, r * np.sin(a)], 1); out = np.empty(len(P))
    for k in range(len(P)):
        c = D @ N[k]; use = np.nonzero(c > .05)[0]; o = Vector(P[k] + N[k] * .006); hit = sum(c[j] for j in use if tree.ray_cast(o, Vector(D[j]), .55)[0] is not None); out[k] = 1 - hit / c[use].sum()
    return out

# ------------------------------------------------------------------ prints: cut paper, a fat ink line, dots
INK, PAPER = '#151118', '#EEE4CD'
def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.
def dots(h, w, tone, cell=9., ang=.7854): y, x = np.mgrid[:h, :w] + .5; u, v = (x * np.cos(ang) + y * np.sin(ang)) / cell, (y * np.cos(ang) - x * np.sin(ang)) / cell; d = np.hypot(u - np.floor(u) - .5, v - np.floor(v) - .5); r = np.sqrt(np.clip(tone, 0, 1)) * .72; return np.clip((r - d) * cell * .9 + .5, 0, 1)[..., None]
def swatch(kind, a, b, k=2):
    """a 128 x 256 strip, drawn at twice the size. x runs around a tube, y along it; both ends mirror"""
    h, w = 256 * k, 128 * k; y, x = (np.mgrid[:h, :w] + .5) / k; a, b, ink = rgb(a), rgb(b), rgb(INK); im = np.ones((h, w, 3)) * a; put = lambda m, c: im.__iadd__((np.asarray(c) - im) * (m if m.ndim == 3 else m[..., None])); edge = lambda d: np.clip(d * k + .5, 0, 1)
    if kind == 'metal':          # bands of light round a tube
        put(dots(h, w, smooth(40, 110, x) * .85, 7 * k), a * .55); put(edge(9 - np.abs(x - 26)), b); put(edge(2.5 - np.abs(x - 44)), b); put(edge(3 - np.abs(x - 112)), a * .35)
        for q in (20, 128, 236): put(edge(5 - np.abs(y - q)), ink); put(edge(1.6 - np.abs(y - q - 9)), b)
    elif kind == 'wood':
        g = np.sin(x * .16 + 2.2 * np.sin(y * .021 + 1) + .8 * np.sin(y * .06)); put(edge((g - .55) * 9), b); put(dots(h, w, smooth(70, 128, x) * .7, 7 * k), a * .5)
    elif kind == 'stripe':
        d = np.abs(((y + x * .55) / 32) % 2 - 1); put(edge((d - .5) * 30), b); put(edge(2.4 - np.abs(d - .5) * 30), ink); put(dots(h, w, smooth(64, 128, x) * .6, 7 * k) , ink)
    elif kind == 'flame':
        t = 120 + 60 * np.sin(x * .098) + 22 * np.sin(x * .245 + 1); put(edge(t - y), b); put(edge(3.5 - np.abs(t - y)), ink); put(dots(h, w, smooth(150, 0, y) * .7, 7 * k) * (y < t - 8)[..., None], b * .6 + a * .4)
    elif kind == 'check':
        c = (np.floor(x / 16) + np.floor(y / 16)) % 2; put(c, b); put(dots(h, w, np.full((h, w), .16), 7 * k), ink)
    elif kind == 'throat':       # y runs from the rim into the dark
        put(edge(y - 34 + 7 * np.sin(x * .3)), b); put(dots(h, w, smooth(30, 170, y), 8 * k) * (y > 30)[..., None], ink); put(edge(y - 190), ink)
        for q in range(4): put(edge(3 - np.abs(((x / 32) % 1 - .5) * 32)) * (y < 150)[..., None][..., 0], ink)
    elif kind == 'bone':
        put(dots(h, w, smooth(50, 128, x) * .8, 7 * k), b); g = np.sin(x * .3 + 3 * np.sin(y * .03)); put(edge((g - .96) * 40), b * .5)
    elif kind == 'mesh':
        d = np.minimum(np.abs(((x + y) / 14) % 1 - .5), np.abs(((x - y) / 14) % 1 - .5)) * 14; put(edge(1.9 - d), b); put(dots(h, w, smooth(60, 128, x) * .5, 7 * k), ink)
    elif kind == 'scale':
        r = np.floor(y / 16); u = (x + 8 * (r % 2)) % 16 - 8; d = np.hypot(u, (y % 16) - 2); put(edge(d - 9.5), b); put(edge(1.6 - np.abs(d - 10)), ink); put(dots(h, w, smooth(64, 128, x) * .6, 7 * k), a * .5)
    elif kind == 'leaf':
        put(edge(3 - np.abs(x - 64)), b); d = np.abs(((y + np.abs(x - 64) * .9) / 26) % 1 - .5) * 26; put(edge(1.7 - d), b); put(dots(h, w, smooth(20, 64, np.abs(x - 64)) * .6, 7 * k), a * .5)
    elif kind == 'dot': put(dots(h, w, np.full((h, w), .3), 20 * k), b)
    im = np.clip(im, 0, 1); return Image.fromarray((im * 255 + .5).astype('u1')).resize((128, 256), Image.LANCZOS)
def picture(svg, w, h):
    """svg in a 200-wide frame"""
    from zine import shoot
    im = shoot('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %g %g">%s</svg>' % (w * 2, h * 2, *((200, 200. * h / w) if h > w else (400, 400. * h / w)), svg), w * 2, h * 2); return Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype('u1')).resize((w, h), Image.LANCZOS)
def dotted(x, y, w, h, col, n=8, a=.0, b=1., right=True):   # a wedge of halftone inside a drawing
    out = ''
    for j in range(int(h / n) + 1):
        for i in range(int(w / n) + 1):
            t = i * n / w; t = t if right else 1 - t; r = n * .62 * np.sqrt(max(0, a + (b - a) * t)); out += '<circle cx="%.1f" cy="%.1f" r="%.2f" fill="%s"/>' % (x + (i + .5 * (j % 2)) * n, y + j * n, r, col) if r > .6 else ''
    return out
def fholes(x0, x1, y, s, c=INK): return ''.join('<path d="M%g %gq%g %g 0 %gq%g %g 0 %g" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="round"/><circle cx="%g" cy="%g" r="%g" fill="%s"/><circle cx="%g" cy="%g" r="%g" fill="%s"/>' % (x, y - s, d * s * .5, s * .2, s, d * -s * .5, s * .6, s * .9, c, s * .22, x + d * s * .14, y - s, s * .2, c, x - d * s * .1, y + s * .95, s * .2, c) for x, d in ((x0, 1), (x1, -1)))

from faces import P as PATH, G as POLY, C as CIRC, O as OVAL, L as LINE, eye as EYE, grin as GRIN, star as STAR
def strings(xs, y0, y1, c=PAPER, w=2.2): return ''.join('<path d="M%g %gL%g %g" stroke="%s" stroke-width="%g"/>' % (x, y0, 100 + (x - 100) * .8, y1, c, w) for x in xs)

# ------------------------------------------------------------------ the band
I3 = np.eye(3); BACK = I3
BAND = {}
def member(id, kit, inks, sw, flame, pose, hold=None):
    def deco(f): BAND[id] = dict(kit=kit, inks=inks, sw=sw, flame=flame, pose=pose, build=f, hold=hold); return f
    return deco

@member('treble', 'aurora_medic', ('#FF3D7F', PAPER, '#7C1238'), (('wood', '#E0235F', '#8E1440'), ('stripe', '#FF3D7F', PAPER), ('metal', '#FFC845', '#FFF6D8'), ('throat', '#FF7A2E', '#A3123A')), (0, .00, -1.05),
        dict(hip=(-.05, .62, -.12), spine=(52, 14, -6), belt=(58, 6, 0), head=(6, 4, -4), hands=((-.10, .74, .62), (.02, .92, -.80)), feet=((.02, .175, .34), (-.02, .175, -.46)), elbows=((-.4, .5, .6), (.4, .6, -1)), knees=((.9, .3, .9), (.9, .3, -.5)), toes=((64, 0, 0), (74, 0, 0)), palms=((0, -1, .2), (0, -1, 0))))
def treble(m, s):               # a violin that bites, on its own bow
    out = mirror(spline([(0, .47), (.22, .44), (.36, .30), (.36, .12), (.25, .00), (.23, -.16), (.33, -.30), (.45, -.50), (.42, -.74), (.24, -.90), (0, -.94)], 2)[:-2]); m.slab(out, 0, .20, DECK, s[0], s[0], .035, art=(-.47, -.96, .47, .92))
    m.box((0, .125, .62), (.105, .05, 1.05), s[2], top=None); m.tube([(0, .05, .40), (0, .055, 1.22)], [.075, .055], s[0], nu=8)
    g = np.linspace(-.4, 3.9 * PI, 26); r = .155 - .009 * g; m.tube([(0, .05, 1.16)] + [(0, .175 - rr * np.cos(a), 1.26 + rr * np.sin(a)) for a, rr in zip(g, r)], np.r_[.055, np.linspace(.055, .026, 26)], s[0], nu=7, smoothing=False, rep=(2, 3))
    for k in range(4): m.tube([(-.17 if k % 2 else .02, .07, 1.02 + k * .055), (-.02 if k % 2 else .17, .07, 1.02 + k * .055)], .016, s[2], nu=5); m.ball((-.18 if k % 2 else .18, .07, 1.02 + k * .055), .034, s[2], nu=6, nv=5)
    m.horn((0, .0, -.80), I3, .30, .13, .27, s[2], s[3], 9, s[1], s[2])
    x = np.linspace(-1, 1, 11); m.tube(np.stack([x * 1.28, -.13 + .10 * (1 - x * x) + .02, .02 - .52 * np.abs(x) ** 1.6], 1), .034 - .012 * np.abs(x), s[0], nu=7, rep=(2, 6)); m.ribbon(np.stack([x * 1.24, -.13 + .02 * x * x, -.10 - .52 * np.abs(x) ** 1.6], 1), np.full(11, .010), .055, s[1], 6)
    for sd in (-1, 1): m.box((sd * 1.24, -.10, -.53), (.09, .08, .15), s[2]); m.fin(((sd * .30, -.04, -.40), (sd * .24, -.04, -.84), (sd * .74, .20, -1.12), (sd * .72, .16, -.88)), .05, s[1])
def treble_art(c): a, b, d = c; return '<rect width="200" height="400" fill="%s"/>' % a + dotted(96, 0, 104, 400, d, 9) + PATH('M100 20L100 214', 'none', 34, INK) + ''.join('<rect x="86" y="%g" width="28" height="3" fill="%s"/>' % (30 + i * 19, b) for i in range(9)) + EYE(62, 250, 25, b, look=(5, -6)) + EYE(138, 250, 25, b, look=(-5, -6)) + fholes(38, 162, 318, 26) + GRIN(100, 300, 96, 16, 62, 8) + strings((92, 97, 103, 108), 372, 20, b)

@member('bass', 'thunderhead', ('#3D5CFF', '#FFC229', '#16206B'), (('flame', '#3D5CFF', '#FFC229'), ('check', '#FFC229', INK), ('metal', '#C9D2E4', '#FFFFFF'), ('throat', '#FFC229', '#5A1D8C')), (0, -.02, -1.10),
        dict(hip=(.02, .56, -.20), spine=(18, 26, 4), belt=(24, 10, 0), head=(-2, 6, 0), hands=((-.34, .60, .44), (.50, .74, -.10)), feet=((-.12, .175, .20), (.14, .175, -.52)), elbows=((-1, .4, -.2), (1, .2, -.4)), knees=((-.5, .3, 1), (.8, .3, .7)), toes=((14, 0, 0), (48, 0, 0)), palms=((.2, -1, 0), (-1, -.3, .2))))
def bass(m, s):                 # a bass with horns and two jets under its arms
    out = spline([(.02, .24), (.17, .30), (.25, .55), (.38, .56), (.40, .34), (.34, .10), (.33, -.12), (.44, -.34), (.50, -.62), (.38, -.88), (.10, -.94), (-.22, -.90), (-.46, -.72), (-.48, -.44), (-.36, -.18), (-.36, .02), (-.44, .24), (-.40, .42), (-.27, .38), (-.15, .22)], 3); m.slab(out, 0, .19, DECK, s[1], s[0], .035, art=(-.52, -.96, .52, 1.12))
    m.box((0, .105, .72), (.13, .07, 1.05), s[1]); m.slab([(-.08, 1.18), (.08, 1.18), (.13, 1.34), (.10, 1.62), (-.06, 1.70), (-.15, 1.52), (-.12, 1.30)], .10, .08, s[0], s[0], bevel=.015)
    for k in range(4): sd = -1 if k % 2 else 1; z = 1.32 + k * .075; m.tube([(sd * .10, .10, z), (sd * .20, .10, z)], .014, s[2], nu=5); m.ball((sd * .23, .10, z), (.045, .018, .04), s[2], nu=7, nv=5)
    m.spike((-.05, .12, 1.66), (-.4, .35, 1), .30, .05, s[2]); m.spike((.08, .12, 1.60), (.5, .35, 1), .30, .05, s[2])
    m.horn((0, -.01, -.82), I3, .32, .13, .25, s[2], s[3], 8, s[2], s[1])
    for sd in (-1, 1): m.tube([(sd * .60, -.05, .22), (sd * .60, -.05, .10), (sd * .60, -.05, -.62), (sd * .60, -.05, -.70)], [.02, .105, .115, .085], s[0], nu=10, rep=(2, 1)); m.horn((sd * .60, -.05, -.66), I3, .22, .09, .16, s[2], s[3], 0, None, s[1], 12); m.fin(((sd * .34, .00, .02), (sd * .34, .00, -.50), (sd * .60, -.04, -.56), (sd * .60, -.04, -.06)), .05, s[1]); m.fin(((sd * .64, -.03, -.16), (sd * .64, -.03, -.58), (sd * 1.02, .16, -.86), (sd * .98, .13, -.62)), .045, s[0])
def bass_art(c): a, b, d = c; return '<rect width="200" height="400" fill="%s"/>' % a + dotted(90, 0, 110, 400, d, 9) + PATH('M14 400Q60 330 40 290Q86 312 78 262Q112 300 116 250Q134 300 168 270Q150 320 190 400Z', b, 9) + EYE(64, 236, 22, PAPER, look=(4, -5)) + EYE(134, 236, 22, PAPER, look=(-4, -5)) + GRIN(100, 300, 118, 12, 60, 9, 'square') + strings((90, 97, 104, 111), 384, 0, PAPER, 2.8)

@member('alto', 'verdant_reclaimer', ('#2EE59D', '#0F6E4A', INK), (('metal', '#FFC845', '#FFF3C4'), ('leaf', '#3FCB4E', '#0F5E3A'), ('metal', '#2B2636', '#8C7FB0'), ('throat', '#FF4D9A', '#7A0F4A')), (0, .20, -1.12),
        dict(hip=(0, .30, -.14), spine=(0, 32, 0), belt=(0, 14, 0), head=(0, 4, 5), hands=((-.25, .47, .40), (.25, .47, .40)), feet=((-.24, -.09, -.20), (.24, -.09, -.20)), elbows=((-1, .5, 0), (1, .5, 0)), knees=((-.7, .2, 1), (.7, .2, 1)), toes=((-12, 18, 0), (12, 18, 0)), palms=((0, -.4, 1), (0, -.4, 1))))
def alto(m, s):                 # a saxophone grown over by something hungry
    m.tube([(0, .60, 1.12), (0, .58, .98), (0, .52, .78), (0, .30, .64), (0, .08, .44), (0, -.04, .10), (0, -.06, -.40), (0, .02, -.74)], [.030, .045, .055, .075, .105, .130, .165, .20], s[0], nu=12, rep=(4, 4)); R = euler(0, 22); m.horn((0, .015, -.70), R, .52, .19, .43, s[0], s[3], 11, s[0], s[0], 18); m.tube([(0, .61, 1.24), (0, .60, 1.06)], [.018, .046], s[2], nu=8)
    m.tube([(-.38, .47, .36), (-.24, .47, .42), (0, .43, .47), (.24, .47, .42), (.38, .47, .36)], .026, s[2], nu=7); m.tube([(0, .10, .44), (0, .28, .50), (0, .43, .47)], .030, s[2], nu=7)
    for k in range(6): z = .30 - k * .15; r = .052 + .007 * k; sd = 1 if k % 2 else -1; m.lathe([(0, 0), (0, r), (.03, r * .9), (.03, 0)], s[2], (sd * (.115 + .008 * k), .06 - .01 * k, z), AR.look_rotation(V(sd, .8, 0), V(0, 0, 1)), 9); m.tube([(sd * .15, .05, z), (sd * .15, .06, z - .16)], .010, s[2], nu=5)
    for sd in (-1, 1): m.tube([(0, -.05, -.24), (sd * .30, -.10, -.24)], .020, s[2], nu=6)
    for sd in (-1, 1):
        m.fin(((sd * .10, .02, .34), (sd * .12, .00, -.42), (sd * .92, .22, -.98), (sd * 1.02, .26, -.34)), .05, s[1], sag=.10); m.fin(((sd * .08, .10, .66), (sd * .08, .08, .36), (sd * .50, .24, .22), (sd * .56, .26, .46)), .04, s[1], sag=.05)
        for k in range(5): q = k / 4; m.spike((sd * (.98 - .06 * q), .25 - .02 * q, -.36 - .58 * q), (sd * .9, .15, -.5), .15, .030, s[1])
def alto_art(c): return '<rect width="200" height="400" fill="%s"/>' % c[0]

@member('tenor', 'rivet_bruiser', ('#FF8A1F', INK, '#8A2B0C'), (('metal', '#F08A24', '#FFE2A8'), ('stripe', '#FFC229', INK), ('metal', '#4A4358', '#C9C2DA'), ('throat', '#FFC229', '#8C1D12')), (0, .10, -1.14),
        dict(hip=(0, .22, -.26), spine=(0, -10, 0), belt=(0, -24, 0), head=(0, 4, 0), hands=((-.22, .47, .03), (.22, .47, .03)), feet=((-.20, .13, .24), (.20, .13, .24)), elbows=((-1, -.4, -.2), (1, -.4, -.2)), knees=((-.3, 1, .2), (.3, 1, .2)), toes=((-8, -32, 0), (8, -32, 0)), palms=((0, -.6, .8), (0, -.6, .8))))
def tenor(m, s):                # a trombone built like a dragster
    for sd in (-1, 1): m.tube([(sd * .105, 0, -.50), (sd * .105, 0, .30)], .040, s[2], nu=8); m.tube([(sd * .105, 0, .28), (sd * .105, 0, 1.52), (sd * .085, 0, 1.64), (0, 0, 1.70)], [.052, .052, .052, .052], s[0], nu=9, rep=(2, 4)); m.tube([(sd * .24, .06, -.62), (sd * .27, .04, .20), (sd * .36, .10, .40), (sd * .50, .20, .44)], [.040, .040, .040, .052], s[2], nu=8, rep=(2, 3))
    m.spike((0, 0, 1.68), (0, .1, 1), .24, .07, s[2]); [m.tube([(-.105, 0, z), (.105, 0, z)], .024, s[2], nu=6) for z in (.36, .52, 1.28)]; m.tube([(0, 0, .34), (0, .30, .20), (0, .45, .08)], .026, s[2], nu=6); m.tube([(-.34, .47, .00), (-.20, .47, .05), (0, .45, .09), (.20, .47, .05), (.34, .47, .00)], .026, s[2], nu=7); m.tube([(-.33, .05, .28), (.33, .05, .28)], .030, s[2], nu=6)
    m.box((0, .02, -.34), (.36, .15, .62), s[1], top=DECK); m.box((0, .24, -.62), (.34, .36, .07), s[1], euler(0, -14)); m.tube([(0, .05, -.55), (0, .08, -.80)], [.12, .15], s[0], nu=12); m.horn((0, .08, -.72), I3, .46, .15, .45, s[0], s[3], 10, s[2], s[0], 20)
    for k in range(9): a = PI * (k / 8.) * 2; m.spike((np.cos(a) * .43, .08 + np.sin(a) * .43, -1.12), (np.cos(a), np.sin(a), .35), .15, .036, s[2])
    for sd in (-1, 1): m.fin(((sd * .16, .02, .10), (sd * .18, .02, -.44), (sd * .88, .12, -.78), (sd * .84, .12, -.52)), .06, s[1]); m.fin(((sd * .12, .02, 1.42), (sd * .12, .02, 1.12), (sd * .44, .06, 1.02), (sd * .42, .06, 1.18)), .045, s[1])
def tenor_art(c): return '<rect width="200" height="400" fill="%s"/>' % c[0] + dotted(90, 0, 110, 400, c[2], 9) + GRIN(100, 150, 160, 20, 130, 7)

@member('reed', 'mirage_thief', ('#B44DFF', '#0FE3E8', '#3E1468'), (('metal', '#2A2038', '#8E6BD6'), ('stripe', '#B44DFF', '#0FE3E8'), ('metal', '#D8D2EA', '#FFFFFF'), ('throat', '#0FE3E8', '#3E1468')), (0, .00, -1.16),
        dict(hip=(0, .27, -.34), spine=(0, 58, 0), belt=(0, 40, 0), head=(0, 8, -6), hands=((-.11, .13, .24), (.11, .13, .12)), feet=((-.17, .03, -.86), (.17, .03, -.78)), elbows=((-1, .1, .1), (1, .1, .1)), knees=((-.8, -.3, 1), (.8, -.3, 1)), toes=((-6, 52, 0), (6, 52, 0)), palms=((.4, -1, 0), (-.4, -1, 0))))
def reed(m, s):                 # a clarinet, ridden like a getaway rocket
    m.lathe([(1.66, 0), (1.64, .020), (1.30, .072), (1.12, .080), (1.10, .098), (1.02, .098), (1.00, .084), (.42, .096), (.40, .116), (.32, .116), (.30, .100), (-.40, .118), (-.42, .140), (-.52, .140), (-.54, .122), (-.84, .150), (-.84, 0)], s[0], nu=14, rep=(4, 6)); m.box((0, .055, 1.44), (.085, .035, .38), s[2], euler(0, 9))
    [m.ring((0, 0, z), I3, r, .022, s[2], 14, 5) for z, r in ((1.06, .098), (.36, .116), (-.47, .140))]; m.horn((0, 0, -.78), I3, .46, .15, .36, s[0], s[3], 10, s[2], s[2], 18)
    for k in range(7): z = .92 - k * .17 - .10 * (k > 3); r = .042; m.lathe([(0, 0), (0, r), (.022, r * .85), (.022, 0)], s[2], (.05 * (-1) ** k, .098, z), AR.look_rotation(V(.35 * (-1) ** k, 1, 0), V(0, 0, 1)), 9)
    for sd in (-1, 1): m.tube([(sd * .115, .03, .90), (sd * .135, .03, .30), (sd * .15, .02, -.36)], .013, s[2], nu=5); m.fin(((sd * .10, 0, .06), (sd * .12, 0, -.60), (sd * .98, .20, -1.16), (sd * .92, .16, -.88)), .05, s[1]); m.fin(((sd * .08, .0, 1.10), (sd * .09, .0, .86), (sd * .42, .08, .74), (sd * .40, .08, .86)), .04, s[1]); m.fin(((sd * .08, -.08, -.30), (sd * .09, -.10, -.66), (sd * .40, -.46, -1.02), (sd * .36, -.42, -.84)), .04, s[1])
def reed_art(c): return '<rect width="200" height="400" fill="%s"/>' % c[0]

@member('conductor', 'kiln_duelist', (PAPER, '#FFC229', '#C81E2E'), (('bone', '#F6EFDC', '#B9AE96'), ('metal', '#FFC845', '#FFF6D8'), ('wood', '#C81E2E', '#6E0F1A'), ('throat', '#FFC229', '#C81E2E')), (0, .02, -1.10),
        dict(hip=(.02, .60, -.24), spine=(20, 4, 3), belt=(26, 0, 0), head=(-4, 2, 0), hands=((-.42, .62, -.04), (.40, 1.42, .10)), feet=((-.05, .16, .14), (.09, .16, -.54)), elbows=((-1, .2, -.6), (1, .1, -.5)), knees=((-.2, .3, 1), (.7, .3, 1)), toes=((8, 0, 0), (50, 0, 0)), palms=((1, 0, 0), (-.6, 0, 1))), lambda m, s, e: hold_baton(m, s, e[1]))
def conductor(m, s):            # his baton, with two pages of the score for wings
    m.lathe([(1.86, 0), (1.80, .024), (.60, .070), (.10, .098), (-.30, .130), (-.36, .165), (-.60, .205), (-.80, .165), (-.86, 0)], s[0], nu=12, rep=(4, 3)); m.ball((0, 0, 1.84), .062, s[1], nu=10, nv=7)
    [m.ring((0, 0, z), I3, r, .030, s[1], 14, 5) for z, r in ((1.10, .052), (.24, .092), (-.33, .150))]; m.horn((0, .02, -.74), I3, .36, .15, .30, s[1], s[3], 9, s[0], s[1], 16); m.box((0, .10, -.18), (.26, .05, .95), s[2])
    for sd, u in ((-1, 0), (1, 128)):
        art = (DECK[0] + u, DECK[1], 128, 512); m.fin(((sd * .10, .02, .52), (sd * .12, .02, -.40), (sd * 1.06, .16, -.74), (sd * 1.12, .20, .10)), .035, s[0], art, 7, .16); m.fin(((sd * .10, -.02, .30), (sd * .12, -.02, -.50), (sd * .80, -.20, -.96), (sd * .84, -.18, -.24)), .03, s[0], art, 6, -.10)
        m.ribbon([(sd * .10, .04, -.50), (sd * .22, .00, -.90), (sd * .30, .10, -1.34)], [.05, .09, .03], .012, s[2], 1)
def hold_baton(m, s, e): c, d = e[0] + e[1] * .075, unit(V(.35, 1, .75)); m.tube([c - d * .07, c + d * .16, c + d * .48], [.020, .015, .006], s[0], nu=6); m.ball(c - d * .08, .032, s[1], nu=8, nv=6)
def conductor_art(c):
    out = '<rect width="200" height="400" fill="%s"/>' % c[0]
    for x0 in (0, 100): out += dotted(x0 + 40, 0, 60, 400, '#CFC4AA', 7)
    out += '<g transform="scale(1 2.5)">'     # a page is wider than its share of the sheet: drawn tall, it comes out round
    for x0 in (0, 100):
        for j in range(2):
            for i in range(5): out += '<path d="M%g %gH%g" stroke="%s" stroke-width="1.6"/>' % (x0 + 6, 36 + j * 76 + i * 9, x0 + 94, INK)
            for i in range(4): x, y = x0 + 18 + i * 21, 36 + j * 76 + ((i * 3 + j * 2) % 5) * 9; out += '<ellipse cx="%g" cy="%g" rx="6.5" ry="5" transform="rotate(-20 %g %g)" fill="%s"/><path d="M%g %gV%g" stroke="%s" stroke-width="2.6"/>' % (x, y, x, y, c[2] if (i + j) % 5 == 0 else INK, x + 5.6, y, y - 30, INK)
    return out + '</g>'

@member('feedback', 'tephra_diver', ('#9DFF4D', INK, '#2E6B12'), (('mesh', '#24212C', '#5B5468'), ('dot', '#9DFF4D', '#2E6B12'), ('metal', '#C9CEDC', '#FFFFFF'), ('throat', '#9DFF4D', '#14601C')), (0, -.06, -1.16),
        dict(hip=(.02, .82, -.30), spine=(10, 8, -4), belt=(14, 4, 0), head=(-4, 2, 4), hands=((-.33, .98, .22), (.42, 1.70, -.06)), feet=((-.20, .285, .02), (.24, .285, -.42)), elbows=((-1, .2, -.3), (1, .2, -.2)), knees=((-.4, .2, 1), (.5, .2, 1)), toes=((-6, 0, 0), (26, 0, 0)), palms=((.4, -1, .2), (-.3, .1, 1))))
def feedback(m, s):             # a speaker cabinet with eyes for cones
    m.box((0, -.03, -.08), (1.16, .52, 1.48), s[0], top=DECK, front=SIDE)
    for x in (-1, 1):
        for y in (-1, 1): m.tube([(x * .58, -.03 + y * .26, -.80), (x * .58, -.03 + y * .26, .64)], .030, s[1], nu=6, rep=(2, 6)); [m.ball((x * .58, -.03 + y * .26, z), .062, s[2], nu=7, nv=5) for z in (-.82, .66)]
        for z in (-.82, .66): m.tube([(x * .58, -.29, z), (x * .58, .23, z)], .030, s[1], nu=6, rep=(2, 3))
        for k in range(3): m.spike((x * .58, -.02, .20 - k * .30), (x, .05, -.45), .34 - .03 * k, .075, s[2])
    for z in (-.82, .66): [m.tube([(-.58, -.03 + y * .26, z), (.58, -.03 + y * .26, z)], .030, s[1], nu=6, rep=(2, 5)) for y in (-1, 1)]
    m.box((0, .37, .40), (.80, .27, .34), s[0], front=None); m.box((0, .37, .575), (.72, .17, .02), s[1]); m.box((0, .37, .225), (.72, .17, .02), s[1]); [m.lathe([(0, 0), (0, .038), (.05, .030), (.05, 0)], s[2], (-.27 + k * .135, .37, .58), None, 8) for k in range(5)]
    for x in (-1, 1): m.horn((x * .33, -.05, -.80), I3, .26, .12, .21, s[2], s[3], 6, s[2], s[1], 14)
    m.horn((0, -.05, -.80), I3, .34, .12, .25, s[2], s[3], 8, s[2], s[1], 14); m.tube([(.40, .42, .30), (.72, .50, .02), (.74, .36, -.60), (.92, .48, -1.10), (.80, .36, -1.62)], [.024, .024, .024, .022, .016], s[1], nu=6, rep=(2, 8))
def feedback_art(c): return '<rect width="200" height="400" fill="#24212C"/>' + dotted(80, 0, 120, 400, '#0F0D14', 9) + POLY(STAR(100, 262, 78, .56, 9), c[0], 8) + CIRC(100, 262, 26, INK, 0) + ''.join(PATH('M%g 24l-10 34h14l-12 34' % x, 'none', 9, c[0]) for x in (40, 104, 168))
def feedback_side(c): return '<rect width="400" height="200" fill="#1A1722"/>' + dotted(0, 0, 400, 200, '#3C364A', 12, .2, .3) + EYE(100, 82, 62, PAPER, look=(12, 6)) + EYE(300, 82, 62, PAPER, look=(-12, 6)) + CIRC(100, 82, 62, 'none', 12, c[0]) + CIRC(300, 82, 62, 'none', 12, c[0]) + GRIN(200, 122, 300, 8, 62, 13)

@member('encore', 'crimson_reaper', ('#FF2244', '#FFF6DB', '#7A0B1E'), (('metal', '#D3D7E4', '#FFFFFF'), ('stripe', '#FF2244', '#FFF6DB'), ('mesh', '#C9CEDC', '#3A3545'), ('throat', '#FFC229', '#B3122E')), (0, .00, -1.10),
        dict(hip=(0, .19, -.18), spine=(8, 44, 0), belt=(0, 24, 0), head=(4, 6, -5), hands=((-.07, .08, .24), (.34, .78, .50)), feet=((-.20, -.10, -.52), (.20, -.10, -.42)), elbows=((-1, .1, 0), (1, -.4, -.2)), knees=((-.6, .1, 1), (.6, .1, 1)), toes=((-8, 34, 0), (8, 34, 0)), palms=((.3, -1, 0), (-1, 0, .3))), lambda m, s, e: hold_mic(m, s, e[1]))
def encore(m, s):               # a microphone stand, ridden like a broom
    m.tube([(0, 0, 1.18), (0, 0, -.90)], .046, s[0], nu=9, rep=(2, 5)); [m.lathe([(z + .09, 0), (z + .09, .062), (z + .07, .086), (z - .07, .086), (z - .09, .062), (z - .09, 0)], s[1], nu=10) for z in (.86, -.02, -.64)]
    m.lathe([(1.10, 0), (1.10, .070), (1.22, .110), (1.30, .165), (1.36, .165), (1.36, 0)], s[0], nu=14); m.ring((0, 0, 1.36), I3, .180, .030, s[1], 16, 6); m.ball((0, 0, 1.52), (.205, .205, .235), s[2], nu=16, nv=10, rep=(4, 2)); m.lathe([(-.80, 0), (-.80, .30), (-.84, .42), (-.90, .45), (-.93, .42), (-.93, 0)], s[1], nu=20, disc=(DECK, .46)); m.horn((0, 0, -.88), I3, .30, .14, .26, s[0], s[3], 9, s[0], s[0], 16)
    for sd in (-1, 1): m.ribbon([(0, .06, .26), (sd * .30, .16, -.14), (sd * .26, .02, -.62), (sd * .52, .18, -1.16), (sd * .44, .04, -1.72)], [.03, .09, .11, .10, .02], .012, s[1], 4); m.fin(((sd * .04, 0, .52), (sd * .04, 0, .16), (sd * .54, .10, -.04), (sd * .50, .10, .16)), .045, s[1]); m.spike((sd * .40, 0, -.87), (sd, 0, -.35), .26, .06, s[0])
def hold_mic(m, s, e): c, d = e[0] + e[1] * .075, unit(V(-.15, 1, .25)); m.tube([c - d * .10, c + d * .10], [.020, .030], s[0], nu=7); m.ball(c + d * .15, .058, s[2], nu=10, nv=7)
def encore_art(c): return '<rect width="200" height="400" fill="%s"/>' % c[0] + dotted(100, 0, 100, 200, c[2], 8) + POLY(STAR(100, 100, 96, .74, 12), c[1], 5) + CIRC(100, 100, 62, c[0], 5) + CIRC(100, 100, 44, INK, 0)

# ------------------------------------------------------------------ build
GOAL = dict(AvatarHead=900, Jacket=560, ChestPlate=120, Belt=260, Hand=210, Boot=110, Limb=90)
def build(id, out):
    d = BAND[id]; m = Mesh(); d['build'](m, SW); parts, ends = rider(d['kit'], **d['pose']); d['hold'] and d['hold'](m, SW, ends); cP, cQ = np.concatenate(m.P), np.concatenate(m.Q); P, Q = [cP], [cQ]; count = {'craft': len(cP)}
    for name, p, uv, T in parts:
        k = 'Boot' if 'Boot' in name else name if name in GOAL else 'Limb'; a, b = (p[T], uv[T]) if name == 'Joint' else thin(p, uv, T, GOAL[k]); P.append(a); Q.append(b); count[name] = count.get(name, 0) + len(a)
    P, N, UV, T = finish(np.concatenate(P), np.concatenate(Q)); ao = shade(P, N, T); import glider_kit as G
    col = (np.clip(ao, 0, 1) * 255 + .5).astype(np.uint32); os.makedirs(out, exist_ok=True); G.write_bytes(os.path.join(out, id + '.bytes'), [('band', P, N, UV, col | col << 8 | col << 16 | (255 << 24), T)]); sheet(id).save(os.path.join(out, id + '.png'), optimize=True)
    print(id, d['kit'], 'tris', len(T), 'verts', len(P), count, 'box', np.round(P.min(0), 2), np.round(P.max(0), 2), flush=True)
def sheet(id):
    d = BAND[id]; im = Image.new('RGB', (S, S)); img = lambda f, r: im.paste(Image.open(os.path.join(f)).convert('RGB').resize((r[2], r[3]), Image.LANCZOS), r[:2]); img(os.path.join(AP, d['kit'] + '-body-baseColor.png'), BODY); img(os.path.join(HANDS, d['kit'] + '-glove-baseColor.png'), HAND)
    for r, a in zip(SW, d['sw']): im.paste(swatch(*a), r[:2])
    g = globals(); im.paste(picture(g[id + '_art'](d['inks']), 256, 512), DECK[:2])
    if id + '_side' in g: im.paste(picture(g[id + '_side'](d['inks']), 512, 256), SIDE[:2])
    return im

# ------------------------------------------------------------------ a look at it: the race shader's light, roughly
VS = "#version 330\nin vec3 p; in vec3 n; in vec2 t; in float a; uniform mat4 m; out vec3 N; out vec2 T; out float A; out vec3 W; void main(){ gl_Position = m * vec4(p, 1); N = n; T = t; A = a; W = p; }"
FS = "#version 330\nin vec3 N; in vec2 T; in float A; in vec3 W; uniform sampler2D tex; uniform vec3 sun; uniform vec3 eye; out vec4 o; void main(){ vec3 n = normalize(N), d = normalize(W - eye); float s = max(dot(n, sun), 0), f = clamp(-dot(n, d), 0, 1); vec3 c = texture(tex, T).rgb; c *= vec3(.90, .92, .98) + vec3(.26, .19, .08) * s; c *= mix(vec3(.52, .42, .66), vec3(1), smoothstep(.15, .85, A)) * (gl_FrontFacing ? vec3(1) : vec3(1, 0, 1)); c += vec3(.9, .8, .9) * pow(1 - f, 4) * .22; o = vec4(c, 1); }"
_GL = []
def draw(items, eye, aim, size, fov=40, bg=(.55, .72, .88)):
    import moderngl
    if not _GL: g = moderngl.create_standalone_context(backend='egl'); _GL.extend([g, g.program(vertex_shader=VS, fragment_shader=FS)])
    g, prog = _GL; w, h = size[0] * 2, size[1] * 2; t_, dep = g.texture((w, h), 3), g.depth_renderbuffer((w, h)); fb = g.framebuffer([t_], dep); fb.use(); fb.clear(*bg); g.enable(moderngl.DEPTH_TEST); eye, aim = V(*eye), V(*aim); f = unit(aim - eye); r = unit(np.cross(V(0, 1, 0), f)); u = np.cross(f, r); R = np.eye(4); R[0, :3], R[1, :3], R[2, :3] = r, u, f; R[:3, 3] = -R[:3, :3] @ eye; k = 1 / np.tan(np.radians(fov) / 2); n_, z_ = .1, 200.
    Pm = np.array([[k * h / w, 0, 0, 0], [0, k, 0, 0], [0, 0, (z_ + n_) / (z_ - n_), -2 * z_ * n_ / (z_ - n_)], [0, 0, 1, 0]]); prog['m'].write((Pm @ R).T.astype('f4').tobytes()); prog['sun'].value = tuple(unit(V(.42, .62, .55))); prog['eye'].value = tuple(eye); g.front_face = 'cw'
    for (P, N, UV, C, T), im, off in items:
        a = (C & 255) / 255.; t = g.texture(im.size, 3, im.transpose(Image.FLIP_TOP_BOTTOM).tobytes()); t.build_mipmaps(); t.anisotropy = 8; t.use(); vb = g.buffer(np.c_[P + V(*off), N, UV, a].astype('f4').tobytes()); ib = g.buffer(T.astype('i4').tobytes()); va = g.vertex_array(prog, [(vb, '3f 3f 2f 1f', 'p', 'n', 't', 'a')], ib); va.render(); [o.release() for o in (va, vb, ib, t)]
    im = Image.frombytes('RGB', (w, h), fb.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM).resize(size, Image.LANCZOS); [o.release() for o in (fb, t_, dep)]; return im
def look(out, only):
    import glider_kit as G
    row = []; views = (((-.5, 1.3, -4.2), (0, .45, 0)), ((3.2, 1.0, -2.6), (0, .45, 0)), ((3.6, .9, .2), (0, .45, .1)), ((-2.0, 1.1, 3.6), (0, .45, 0)), ((.4, .7, 3.9), (0, .45, 0)), ((-1.2, 4.2, -1.2), (0, .3, 0)))
    for id in BAND:
        f = os.path.join(out, id)
        if not os.path.exists(f + '.bytes'): continue
        me, im = G.read_bytes(f + '.bytes')['band'], Image.open(f + '.png').convert('RGB'); row.append((me, im))
        if only and id not in only: continue
        s = Image.new('RGB', (640 * 3, 600 * 2)); [s.paste(draw([(me, im, (0, 0, 0))], e, a, (640, 600), 34), ((i % 3) * 640, (i // 3) * 600)) for i, (e, a) in enumerate(views)]; s.save(os.path.join(out, 'look-%s.jpg' % id), quality=90)
    x = lambda i: ((i % 4) - 1.5) * 3.0; items = [(me, im, (x(i), (i // 4) * 2.6, 0)) for i, (me, im) in enumerate(row)]; draw(items, (0, 3.4, -13), (0, 1.9, 0), (1900, 950), 30).save(os.path.join(out, 'look-all.jpg'), quality=92)

def install(out):
    import build_v030_gliders as BG
    os.makedirs(INSTALL, exist_ok=True); BG.write_meta(INSTALL, BG.META_DIR)
    for id in BAND:
        for f, m in ((id + '.bytes', BG.META_TEXT), (id + '.png', BG.tex_meta(1, 1024))): shutil.copyfile(os.path.join(out, f), os.path.join(INSTALL, f)); BG.write_meta(os.path.join(INSTALL, f), m)
    print('installed', list(BAND))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('mode'); ap.add_argument('--out', required=True); ap.add_argument('--only', default=''); a = ap.parse_args(); only = [x for x in a.only.split(',') if x]
    if a.mode == 'build':
        ids = [i for i in BAND if not only or i in only]
        if len(ids) == 1: build(ids[0], a.out)
        else:
            import subprocess; from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(4) as ex: [print((r.stdout + r.stderr[-1500:]).strip(), flush=True) for r in ex.map(lambda i: subprocess.run([sys.executable, '-B', os.path.abspath(__file__), 'build', '--out', a.out, '--only', i], capture_output=True, text=True), ids)]
    elif a.mode == 'look': look(a.out, only)
    elif a.mode == 'install': install(a.out)
