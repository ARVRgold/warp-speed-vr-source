"""What the two dragons of floor 8 share (hoardrock, ashley): curves for neck and tail, wings that fold, states that mix. Not a foe."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8 import *                                                                                                                 # noqa: F401,F403
from foekit_anim import _align, _ortho
from foekit_sdf import spline
from scipy.spatial import cKDTree

X_ = V3(1, 0, 0); Y_ = V3(0, 1, 0); nrm = lambda v: np.asarray(v, float) / max(np.linalg.norm(v), 1e-9)                           # noqa: E731
MIR = lambda v, s: np.asarray(v, float) * (1 if s < 0 else -1, 1, 1)                                                              # noqa: E731    values are given for the left side (x < 0)


def bez(a, b, c, d, n=20): t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * b + 3 * t * t * (1 - t) * c + t ** 3 * d      # noqa: E702


def chain(p, bones, end, pts, side=X_, smooth=True):
    """Lays a row of bones along a curve of world points (the whole row is stretched evenly over it); end = bind point after the last bone."""
    sk = p.sk; H = np.array([sk.pos(b) for b in bones] + [V3(*end)]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]; q = spline(np.asarray(pts, float), 48) if smooth else np.asarray(pts, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; w = L / L[-1] * s[-1]; J = np.stack([np.interp(w, s, q[:, k]) for k in range(3)], 1); sd = np.asarray(side, float)
    A, T = p.world(); i0 = sk.i(bones[0]); pa = sk.parent[i0]; Ap, Tp = A[pa], T[pa]
    for k, b in enumerate(bones):                                                                                                 # written straight into the pose: one look at the world instead of eleven
        d1 = nrm(J[k + 1] - J[k]); sd = nrm(sd - d1 * (sd @ d1)); M = _align(H[k + 1] - H[k], X_, d1, sd); i = sk.i(b); par = sk.parent[i]
        p.c[i, 3:6] = np.linalg.solve(Ap, J[k] - Tp) - (sk.head[i] - sk.head[par]); O = _ortho(Ap); p.D[i] = O.T @ M; Ap, Tp = Ap @ p.D[i] @ np.diag(p.c[i, 6:]), J[k]
    p._w = None; return J


def neckto(p, bones, tgt, att, base=(0, .45, .9), into=(0, .45, .9), arch=.42):
    """Neck from the chest to the head bone at tgt; att = attitude of the head (degrees or matrix)."""
    a = p.where(bones[0]); A = _ortho(p.world()[0][p.sk.i('chest')]); M = att if np.ndim(att) == 2 else rot(att); t = V3(*tgt); L = np.linalg.norm(t - a); chain(p, bones, p.sk.pos('head'), bez(a, a + A @ nrm(base) * L * arch, t - M @ nrm(into) * L * arch, t), A @ X_, smooth=False); put(p, 'head', t); p.face('head', M); return p


def wingpose(p, w, pole, c, d, sides=('L', 'R'), tw=0.):
    """Wing from numbers of the left side in the space of the chest: w = wrist from the shoulder, c, d = where the two fingers point."""
    A = _ortho(p.world()[0][p.sk.i('chest')]); sk = p.sk
    for q in sides:
        s = -1 if q == 'L' else 1; a = p.where('wingA' + q); p.ik('wingA' + q, 'wingB' + q, 'wingC' + q, a + A @ MIR(w, s), A @ MIR(pole, s), flat=False); c0, d0 = MIR(p.C0, s), MIR(p.D0, s); c1, d1 = nrm(A @ MIR(c, s)), nrm(A @ MIR(d, s)); n0, n1 = np.cross(c0, d0), np.cross(c1, d1); p.face('wingC' + q, _align(c0, n0, c1, n1)); p.face('wingD' + q, _align(d0, n0, d1, n1))
    return p


def turnv(v, z=0., x=0., y=0.): return rot((x, y, z)) @ np.asarray(v, float)                                                      # a vector of the left wing: z < 0 lifts it


def mix(a, b, k):
    """Between two states: every key of a, with b's numbers where b has them."""
    if k <= 0: return dict(a)
    return {n: (np.asarray(v, float) * (1 - k) + np.asarray(b.get(n, v), float) * k) for n, v in a.items()}


def wingparts(f, S, E, W, F1, F2, F3, B, r, tag='wing', zones=('glass', 'glass2'), thick=.10, seg=(7, 5), scal=.17, arm='skin', lineR=.9):
    """Left wing: arm, three fingers, three skins. Bones wingAL wingBL wingCL wingDL must exist; F3 hangs between forearm and second finger, B on the body (bone chest)."""
    S, E, W, F1, F2, F3, B = [V3(*q) for q in (S, E, W, F1, F2, F3, B)]; nu, nv = seg; bl = ['wingAL', 'wingBL', 'wingCL', 'wingDL', 'chest']; pts, wts = [], []
    def w3(k): return np.array([0, 1 - .55 * k, 0, .55 * k, 0])                                                                   # noqa: E306    third finger
    def w12(j, k): e = np.zeros(5); e[1] = max(0, 1 - 5 * k); e[j] = 1 - e[1]; return e                                           # noqa: E306
    def lead(u): x = u * 2; return (S + (E - S) * x, np.array([1., 0, 0, 0, 0])) if x < 1 else (E + (W - E) * (x - 1), np.array([0, 1., 0, 0, 0]))      # noqa: E306
    def fan(Ta, Tb, wa, wb, belly):                                                                                               # noqa: E306
        def g(u, v): e = 1 - scal * np.sin(np.pi * v) * u; q = W + u * e * ((1 - v) * (Ta - W) + v * (Tb - W)); q = q + V3(0, belly * np.sin(np.pi * v) * u, 0); return q, (1 - v) * wa(u) + v * wb(u)      # noqa: E702
        return g
    def arm_(u, v): a, wa = lead(u); k = u; tr = B + (F3 - B) * k; tr = tr + (a - tr) * scal * 1.1 * np.sin(np.pi * k); q = a + (tr - a) * v; q = q + V3(0, .06 * np.linalg.norm(tr - a) * np.sin(np.pi * v), 0); wt = np.array([0, 0, 0, 0, 1.]) * (1 - k) + w3(1.) * k; return q, wa * (1 - v) + wt * v      # noqa: E306,E702
    for name, g, a, b in (('a', fan(F1, F2, lambda k: w12(2, k), lambda k: w12(3, k), r * .5), nu, nv), ('b', fan(F2, F3, lambda k: w12(3, k), w3, r * .5), nu, nv), ('c', arm_, nu + 2, nv + 1)):
        P, Q = [], []
        for u in np.linspace(0 if name == 'c' else .02, 1, 24):
            for v in np.linspace(0, 1, 16): x, y = g(u, v); P.append(x); Q.append(y)                                              # noqa: E702
        tr, Q = cKDTree(np.array(P)), np.array(Q)
        def wfun(V, tr=tr, Q=Q): d, k = tr.query(V, k=4); w = 1 / (d + 1e-4) ** 2; w /= w.sum(1, keepdims=True); m = (Q[k] * w[:, :, None]).sum(1); return {n: m[:, j] for j, n in enumerate(bl)}      # noqa: E306,E702
        fu = lambda u, v, g=g, lo=(0 if name == 'c' else .02): np.stack([g(lo + (1 - lo) * a_, b_)[0] for a_, b_ in zip(np.ravel(u), np.ravel(v))])      # noqa: E731
        f.add(tag + name + 'L', sheet(fu, a, b, thick, zones=zones), zones[0], wfun, line=lineR, contact=.2, dens=.85, wobble=.15)
    f.add(tag + 'armL', merge(pipe([S + (S - E) * .12, S, lerp(S, E, .5) + (0, r * .5, 0), E, lerp(E, W, .5) + (0, -r * .15, 0), W], [r * 1.35, r * 1.4, r * 1.05, r * .95, r * .75, r * .72], 8, 12)), arm, Chain(['wingAL', 'wingBL'], tuple(W), .5), line=1., contact=.4)
    for name, T, wt, k in (('f1', F1, 'wingCL', 1.), ('f2', F2, 'wingDL', .9), ('f3', F3, lambda V: (lambda x: dict(wingBL=1 - .55 * x, wingDL=.55 * x))(np.clip(((V - W) @ (F3 - W)) / ((F3 - W) @ (F3 - W)), 0, 1)), .75)): f.add(tag + name + 'L', pipe([W, lerp(W, T, .35) + (0, r * .55, 0), lerp(W, T, .7) + (0, r * .35, 0), T], [r * .62 * k, r * .46 * k, r * .30 * k, r * .08], 6, 8), arm, wt, line=.9, contact=.3)
    f.add(tag + 'clawL', solid(horn(W + (0, r * .3, 0), W + (r * .3, r * 2.2, r * 1.9), r * .55, bend=(0, r * .5, r * .3), n=6, rows=5)), 'claw', 'wingBL', line=.8, contact=.4)
    names = [tag + x + 'L' for x in ('a', 'b', 'c', 'arm', 'f1', 'f2', 'f3', 'claw')]; f.mirror(*names); return names


# ------------------------------------------------------------------------------------------------ looking at something forty meters long
def _start(self, eye, target, fov, back=(.13, .10, .22), box=None, n=.12, fa=300.):
    """Look.start of the kit with a far plane that lets a dragon in."""
    import moderngl
    c = self.c; self.ms.use(); x, y, w, h = box; c.viewport = (x, self.h - y - h, w, h); c.scissor = c.viewport; c.clear(*back, 1.); c.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.front_face = 'cw'
    e, t = np.asarray(eye, float), np.asarray(target, float); f = nrm(t - e); r = nrm(np.cross([0, 1., 0], f)); u = np.cross(f, r); V = np.eye(4); V[:3, :3] = r, u, f; V[:3, 3] = -V[:3, :3] @ e; k = 1 / np.tan(np.radians(fov) / 2); Pm = np.zeros((4, 4)); Pm[0, 0] = k * h / w; Pm[1, 1] = k; Pm[2, 2] = (fa + n) / (fa - n); Pm[2, 3] = -2 * fa * n / (fa - n); Pm[3, 2] = 1
    L = -.30 * r + .86 * u - .40 * f; self.eye = e; self.vp = Pm @ V; p = self.pr; p['vp'].write(self.vp.T.astype('f4').tobytes()); p['eye'] = tuple(e); p['L'] = tuple(nrm(L)); p['R'] = (1., 1., 1.)


def _soil(L, h, col=(.62, .42, .12), R=34):
    """The bed of gold: flat to 11 m, h lower from 20 m on; a person of 1.8 m on the floor in front."""
    rs = [0, 6, 11, 13, 15, 17, 20, 26, R]; a = np.linspace(0, TAU, 33); P = np.array([(r * np.sin(q), -h * ss(11, 20, r), r * np.cos(q)) for r in rs for q in a]); F = []
    for i in range(len(rs) - 1):
        for j in range(32): k = i * 33 + j; F += [(k, k + 33, k + 1), (k + 1, k + 33, k + 34), (k, k + 1, k + 33), (k + 1, k + 34, k + 33)]      # noqa: E702
    N = np.tile((0., 1., 0.), (len(P), 1)); t = L.c.texture((1, 1), 4, bytes(int(v * 255) for v in col) + b'\x00'); L.mesh(P, N, np.zeros((len(P), 2)), np.full((len(P), 4), (255, 0, 0, 0)), np.array(F), t, False); t.release()


def _pt(f, name): q = f.j['points'][name]; return f.bones.index(q['bone']), q['at']                                               # bone number and place in that bone


def big(id, out, views, h=5., S=(300, 220), n=6, soil=True, props=False, marks=(), reins=False, seat=False):
    """Contact sheet: views = [(clip, eye, target, opening angle, seconds or None)]. With seconds None: a row of n moments; else one picture (n to a row)."""
    import foe_look as fl
    from PIL import ImageDraw
    w = os.path.join(fl.WORK, id) if not props else os.path.join('/home/you/ashfall/campaign/speed/pit/props', id); f = fl.FoeFile(w); rows = [v for v in views if v[4] is None]; one = [v for v in views if v[4] is not None]; cells = []
    for r, (c, e, g, a, _) in enumerate(rows): F = len(f.clips[c]['a']); cells += [(c, e, g, a, int(k * (F - 1) / (n if f.clips[c]['loop'] else n - 1)), k, r) for k in range(n)]      # noqa: E702
    cells += [(c, e, g, a, f.at(c, t), i % n, len(rows) + i // n) for i, (c, e, g, a, t) in enumerate(one)]; L = fl.Look(n * S[0], (max(q[6] for q in cells) + 1) * S[1], 4)
    for c, e, g, a, fr, i, r in cells:
        _start(L, e, g, a, box=(i * S[0], r * S[1], *S), back=(.16, .13, .26) if (i + r) % 2 else (.13, .10, .22)); (_soil(L, h) if soil else None)
        for m in marks: L.flat([([(m[0] - .4, m[1], m[2]), (m[0] - .4, m[1] + 1.8, m[2]), (m[0] + .4, m[1] + 1.8, m[2]), (m[0] + .4, m[1], m[2])], (.1, .9, 1.))])      # noqa: E701
        L.foe(f, c, fr)
        if reins or seat:                                                                                                         # straps from the hands to the rings as PitDragon.cs lays them; a red block where the first rider sits
            M = f.clips[c]['M'][fr]; pt = lambda n: (lambda b, o: (np.asarray(M[b]) @ np.append(np.asarray(o, float), 1.))[:3])(*_pt(f, n))      # noqa: E731
            for sg, n in ((-1, 'rein1'), (1, 'rein2')):
                a0, b0 = V3(sg * .27, 3.02, .5), pt(n); u = V3(0, .012, 0); L.flat([([a0 - u, a0 + u, b0 + u, b0 - u], (.95, .1, .45)), ([a0 - (.012, 0, 0), a0 + (.012, 0, 0), b0 + (.012, 0, 0), b0 - (.012, 0, 0)], (.95, .1, .45))])      # noqa: E702
            if seat: L.flat([([(-.2, 2.4, .1 + z), (-.2, 3.35, .1 + z), (.2, 3.35, .1 + z), (.2, 2.4, .1 + z)], (1., .3, .3)) for z in (0, -1.5, -3, -4.5)])
    im = L.read()
    for c, e, g, a, fr, i, r in cells: T = f.clips[c]['T'] * fr / max(len(f.clips[c]['a']) - 1, 1); ev = ' '.join(x for t, x in f.clips[c]['ev'] if abs(t - T) < .04); fl.label(im, (i * S[0] + 4, r * S[1] + 4), '%s %.2f %s' % (c, T, ev), 13)      # noqa: E701,E702
    im.save(out); L.c.release(); return im


if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'big':                                                        # big <id> out.png [prop] [h=5] [n=6] [px=300,220] [marks] clip:ex,ey,ez:tx,ty,tz:fov[:sec]
    o = dict(q.split('=') for q in sys.argv[4:] if '=' in q); nums = lambda q: tuple(float(k) for k in q.split(','))              # noqa: E731
    big(sys.argv[2], sys.argv[3], [(q[0], nums(q[1]), nums(q[2]), float(q[3]), float(q[4]) if len(q) > 4 else None) for q in (x.split(':') for x in sys.argv[4:] if ':' in x)], float(o.get('h', 5)), tuple(int(v) for v in o.get('px', '300,220').split(',')), int(o.get('n', 6)), 'nosoil' not in sys.argv, 'prop' in sys.argv,
        [(-24.6, -4, 4.3), (-16, -4, 19.2), (0, -4, 25), (16, -4, 19.2), (24.6, -4, 4.3)] if 'marks' in sys.argv else (), 'reins' in sys.argv, 'seat' in sys.argv)
if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'where':                                                      # where <id> [prop] clip point ...     the path of points through a clip (min, max, moments)
    import foe_look as fl
    pr = 'prop' in sys.argv; ar = [x for x in sys.argv[3:] if x != 'prop']; f_ = fl.FoeFile(os.path.join('/home/you/ashfall/campaign/speed/pit/props' if pr else fl.WORK, sys.argv[2])); M = f_.clips[ar[0]]['M']
    for n in ar[1:]: b, o = _pt(f_, n); Q = np.array([(m[b] @ np.append(o, 1.))[:3] for m in M]); print(ar[0], n, 'from', Q.min(0).round(3), 'to', Q.max(0).round(3), 'at 0', Q[0].round(3))      # noqa: E701,E702
