"""Shared anatomy, props and paint for the four 0.3.0 bosses (boss_kit surfaces, metres everywhere)."""
import numpy as np
from boss_kit import *  # noqa
from boss_kit import _edge
import boss_kit as B

V3 = lambda *a: np.array(a, float)
A_ = np.asarray


def rot(axis, deg):
    a = nrm3(A_(axis, float)); t = np.radians(deg); c, s = np.cos(t), np.sin(t); x, y, z = a
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


# ------------------------------------------------------------------ body maps
class Loft:
    """Vertical body: rows of (y, half width, front depth, back depth, z centre). surf(theta, y, off): theta 0 = +x, pi/2 = front."""

    def __init__(self, ys, W, F, Bk, e=2.4, cz=0.):
        self.ys, self.W, self.F, self.B, self.e = map(A_, (ys, W, F, Bk, e)); self.cz = A_(cz) + np.zeros(len(ys))

    def surf(self, th, y, off=0.):
        th, y = np.broadcast_arrays(A_(th, float), A_(y, float)); f = lambda a: np.interp(y, self.ys, a)
        cx, sz = superellipse(th, float(self.e)); X = f(self.W) * cx; Z = np.where(sz >= 0, f(self.F), f(self.B)) * sz
        r = np.sqrt(X * X + Z * Z) + 1e-9
        return np.stack([X + off * X / r, y, Z + off * Z / r + f(self.cz)], -1)

    def sweep(self, part, tag, cap=(.01, .03), capfrac=(.05, .12), nu=56, nv=36, mod=None, y0=None, y1=None, **kw):
        y0 = self.ys[0] if y0 is None else y0; y1 = self.ys[-1] if y1 is None else y1
        t = (self.ys - y0) / (y1 - y0)
        return loft_y(y0, y1, dict(A=interp(t, self.W), Bp=interp(t, self.F), Bn=interp(t, self.B), ex=const(float(self.e))),
                      cz=interp(t, self.cz), cap=cap, capfrac=capfrac, nu=nu, nv=nv, mod=mod, tag=tag, part=part, **kw)

    def wrap(self, th0, th1, y0, y1, off, part, tag, **kw):
        """sheet hugging the body: s runs th0->th1, t runs y0->y1 (off may be f(s, t))."""
        o = off if callable(off) else (lambda s, t: off)
        return Sheet(lambda s, t: self.surf(th0 + (th1 - th0) * s, y0 + (y1 - y0) * t, o(s, t)), part=part, tag=tag, **kw)


def strap(pts, nrmf, w, h, part, tag, nv=24, nu=10, ex=5., smooth_iter=3, ring=False, **kw):
    """flat band of half width w and half thickness h along pts; nrmf(P) is the outward normal at a point."""
    c = polyline(pts, smooth_iter) if not callable(pts) else pts
    ref = (lambda t: nrm3(nrmf(c(t))))
    return tube(c, A=w, Bp=h, ref=ref, ex=ex, nu=nu, nv=nv, part=part, tag=tag, ring=ring, **kw)


radial = lambda P: np.stack([P[..., 0], 0 * P[..., 1], P[..., 2]], -1)


def lathe(c, axis, prof, part, tag, nu=20, nv=None, **kw):
    """turned part: prof rows (distance along axis, radius)."""
    prof = A_(prof, float); axis = nrm3(A_(axis, float)); c = A_(c, float); d = np.linalg.norm(np.diff(prof, axis=0), axis=1)
    t = np.concatenate([[0], np.cumsum(d)]) / d.sum()
    e1 = nrm3(np.cross([0, 1., 0] if abs(axis[1]) < .9 else [1., 0, 0], axis)); e2 = np.cross(axis, e1)
    cen = lambda q: c + axis * np.interp(q, t, prof[:, 0])[..., None]
    fr = lambda q: tuple(np.broadcast_to(v, np.shape(q) + (3,)) for v in (axis, e1, e2))
    s = Sweep(cen, fr, interp(t, prof[:, 1]), interp(t, prof[:, 1]), ex=const(2.), cap=(0, 0), capfrac=(0., 0.), nu=nu, nv=nv or 2 * len(prof),
              part=part, tag=tag, **kw)
    s.data.setdefault('crease', 38.); s.prof_t = t; return s


def spike(p, d, L, r, part, tag='spike', nu=8, nv=4, **kw):
    p = A_(p, float); d = nrm3(A_(d, float))
    s = cone(p - d * r * .5, p + d * L, r, 0., nu=nu, nv=nv, part=part, tag=tag, **kw); return s


def box(c, size, R, part, tag, ex=8., nu=12, nv=5, **kw):
    """rounded block, size = full extents along the columns of R (sweep runs along the third)."""
    R = np.eye(3) if R is None else R; c = A_(c, float); a, b, l = A_(size, float) / 2; k = min(a, b, l) * .35
    return Sweep(line_center(c - R[:, 2] * (l - k), c + R[:, 2] * (l - k)), K.axis_frame(R[:, 2], R[:, 0]), const(a), const(b), ex=const(ex),
                 cap=(k, k), capfrac=(.18, .18), nu=nu, nv=nv, part=part, tag=tag, **kw)


line_center = K.line_center


def chain(curve, nrmf, n, L, w, r, part, tag='chain', nu=6, nv=10):
    """alternating oval links along curve(t)."""
    out = []; t = (np.arange(n) + .5) / n; e = 1e-3
    for k in range(n):
        c = curve(t[k]); T = nrm3(curve(min(1, t[k] + e)) - curve(max(0, t[k] - e))); N = nrm3(nrmf(c)); N = nrm3(N - T * (N @ T)); Bn = np.cross(T, N)
        side = Bn if k % 2 == 0 else nrm3(N * .75 + Bn * .66); face = np.cross(T, side)
        def ln(q, c=c, T=T, side=side):
            a = 2 * PI * A_(q, float)[..., None]; cs, sn = np.cos(a), np.sin(a)
            return c + T * L / 2 * np.sign(cs) * np.abs(cs) ** .75 + side * w / 2 * np.sign(sn) * np.abs(sn) ** .75
        out.append(tube(ln, A=r, ring=True, ref=face, nu=nu, nv=nv, part=part, tag=tag, data=dict(k=k % 4)))
    return out


# ------------------------------------------------------------------ folds
def fold(a, y, f=9., tw=1.1, seed=0, pinch=1.):
    """pulled and bunched cloth round a limb or trunk: a set of long, tapering creases. f sets how tightly they
    bunch (creases per ~10 cm), tw how steeply they run. Returns about -1..1."""
    r = np.random.default_rng(1000 + seed); a = A_(a, float); y = A_(y, float); lo, hi = float(np.min(y)), float(np.max(y))
    lo, hi = np.floor(lo * 5) / 5 - .1, np.ceil(hi * 5) / 5 + .1; n = int(min(46, max(10, (hi - lo) * f * 9)))
    out = np.zeros(np.broadcast(a, y).shape); wob = (fbm(np.stack([np.cos(a) * 1.3, y * 6 + 0 * a, np.sin(a) * 1.3], -1) + seed, 2, seed) - .5) * .035
    for _ in range(n):
        ak, yk = r.uniform(-PI, PI), r.uniform(lo, hi); sl = r.normal(0, .035) * tw; cv = r.normal(0, .012); w = r.uniform(.55, 1.5) * .075 / f; ln = r.uniform(.5, 1.5)
        d = np.mod(a - ak + PI, 2 * PI) - PI; q = y - yk - sl * d - cv * d * d - wob; win = np.exp(-(d / ln) ** 4) * (1 - .3 * np.abs(d) / ln).clip(0, 1)
        out += win * r.uniform(.5, 1.1) * (np.exp(-(q / w) ** 2) - .62 * np.exp(-((q - 1.7 * w) / (1.1 * w)) ** 2))
    return np.clip(out * .8, -1.2, 1.3) * pinch


def pleat(x, y, n=9, seed=0, sharp=1.):
    """hanging pleats: x in 0..1 across the cloth, y downwards; returns 0..1 ridges that wander"""
    w = fbm(np.stack([x * n * .55, y * 1.6, 0 * x + seed], -1), 2, seed) - .5
    return ridge(x * n + w * 2.2) ** sharp


def ragged(n=17, amp=.12, seed=0, tear=.0):
    """hem multiplier along s: torn zigzag."""
    r = np.random.default_rng(seed); xs = np.sort(np.r_[0, 1, r.uniform(0, 1, n)]); v = 1 - amp * r.uniform(0, 1, n + 2) - tear * (r.uniform(0, 1, n + 2) > .8)
    v[::2] = np.minimum(1., v[::2] + amp * .8)
    return lambda s: np.interp(s, xs, v)


# ------------------------------------------------------------------ limbs (metres; y spans equal the shipped kits)
SPAN = {'UpperArm': (-.58, .55), 'Forearm': (-.52, .48), 'Thigh': (-.54, .53), 'Shin': (-.52, .49)}


def limb(part, A, F=None, Bk=None, tag=None, folds=None, nu=28, nv=22, ex=2., **kw):
    k = part[1:]; L = LIMB[k][1]; y0, y1 = SPAN[k][0] * L, SPAN[k][1] * L; F = A if F is None else F; Bk = A if Bk is None else Bk
    q = np.linspace(0, 1, 33); rd = .60 + .40 * np.sqrt(1 - np.clip(1 - q / .20, 0, 1) ** 2) if k == 'UpperArm' else 1.   # round the shoulder end
    A, F, Bk = (np.interp(q, np.linspace(0, 1, len(a)), a) * rd for a in (A, F, Bk)); t = q
    mod = None
    if folds is not None: mod = lambda th, q: folds(th, y0 + (y1 - y0) * q, q)
    return loft_y(y0, y1, dict(A=interp(t, A), Bp=interp(np.linspace(0, 1, len(Bk)), Bk), Bn=interp(np.linspace(0, 1, len(F)), F), ex=const(ex)),
                  cap=(.08 * L, .08 * L), capfrac=(.1, .1), nu=nu, nv=nv, mod=mod, tag=tag or k.lower(), part=part, side=1 if part[0] == 'R' else -1, **kw)


def limb_wrap(part, r, a0, a1, y0, y1, tag, bulge=0., **kw):
    """plate round a limb: angle a from the outside (+x on the right side) toward the front (-z); y0..y1 as fractions of the span; r(t) metres."""
    L = LIMB[part[1:]][1]; rf = r if callable(r) else (lambda t: np.full(np.shape(t), float(r)))
    def mid(s, t):
        a = a0 + (a1 - a0) * s; R = rf(t) + bulge * np.sin(PI * np.clip(s, 0, 1)); return np.stack([R * np.cos(a), (y0 + (y1 - y0) * t) * L, -R * np.sin(a)], -1)
    return Sheet(mid, part=part, tag=tag, side=1, **kw)


def limb_pt(part, a, y, r):
    return np.array([r * np.cos(a), y * LIMB[part[1:]][1], -r * np.sin(a)])


def limb_dir(a, up=0.): return nrm3(np.array([np.cos(a), up, -np.sin(a)]))


# ------------------------------------------------------------------ boots (right side; origin as the shipped kits)
def boot(width=1., chunky=1., shaft=.17, toe=0., toe_w=.042, heel=0., sole=.012, folds=None, part='RBoot', nu=26, tag='boot', welt=1.06, curl=0., bands=()):
    """shaft, foot, cup sole; heel > 0 lifts the back of the foot onto a stacked heel, curl turns the toe up.
    bands rows (t0, t1, grow, tag, k): plates or straps that follow the foot between two stations (0 heel, 1 toe)."""
    o = V3(.13, .08, .03); S = []
    S.append(loft_y(o[1] - .01, o[1] + shaft, dict(A=interp([0, .22, .5, 1], [.050 * width, .053 * width, .055 * width, .062 * width]), Bp=interp([0, .22, .5, 1], [.074, .058, .056, .066 * width]),
                    Bn=interp([0, .4, 1], [.066, .062, .068 * width]), ex=const(2.2)), cx=o[0], cz=o[2] - .03, cap=(.01, .012), capfrac=(.06, .08), nu=nu, nv=18,
                    mod=folds, tag=tag + '_shaft', part=part, side=1))
    zs = np.array([-.108, -.07, 0, .07, .135, .165 + toe]); t = (zs - zs[0]) / (zs[-1] - zs[0]); lift = heel * np.array([1, 1, .55, .06, 0, 0]) + curl * np.array([0, 0, 0, 0, .15, 1])
    low = -.047 + (sole - .012) + lift; top = np.array([.050, .072, .072, .050, .036, .018 if toe else .024]); top = np.maximum(low + (top + .047) * chunky - lift * .75, low + .018)
    cy = low + .36 * (top - low); wd = np.array([.046, .054, .057, .061, .055, toe_w]) * width; fr = K.axis_frame([0, 0, 1], [1, 0, 0])
    def piece(a, b, g, cap, frac, tg, data=None, nv=18):
        r = lambda q: a + (b - a) * A_(q, float)
        cen = lambda q: np.stack([np.full(np.shape(q), o[0]), o[1] + np.interp(r(q), t, cy), o[2] + zs[0] + (zs[-1] - zs[0]) * r(q)], -1)
        return Sweep(cen, fr, lambda q: np.interp(r(q), t, wd) + g, lambda q: np.interp(r(q), t, top - cy) + g, lambda q: np.interp(r(q), t, cy - low) + g * .5, ex=const(2.5), cap=cap, capfrac=frac, nu=nu, nv=nv, tag=tg, part=part, side=1, data=data)
    S.append(piece(0, 1, 0, (.012, .016), (.08, .1), tag + '_foot'))
    for a, b, g, tg, k in bands: S.append(piece(a, b, g, (.002, .018 if b >= 1 else .002), (.12, .22 if b >= 1 else .12), tg, dict(k=k), 10 if b >= 1 else 6))
    hs = sole * 1.35; zz = np.r_[zs[0] - .010, zs[1:-1], zs[-1] + .018]; tq = (zz - zz[0]) / (zz[-1] - zz[0]); W = np.array([.050, .056, .053, .067, .060, toe_w]) * width * welt
    wq = lambda q: .5 - .5 * np.cos(PI * A_(q, float)); rnd = lambda q: np.clip(1 - np.abs(2 * wq(q) - 1) ** 7, 0, 1) ** .46
    sc = lambda q: np.stack([np.full(np.shape(q), o[0]), o[1] - .071 + hs + np.interp(wq(q), tq, lift), o[2] + zz[0] + (zz[-1] - zz[0]) * wq(q)], -1)
    S.append(Sweep(sc, fr, lambda q: np.interp(wq(q), tq, W) * rnd(q) + .002, const(hs), ex=const(5.), cap=(.001, .001), capfrac=(.04, .04), nu=14, nv=20, tag=tag + '_sole', part=part, side=1))
    if heel: S.append(loft_y(o[1] - .0705, o[1] - .060 + heel, dict(A=interp([0, 1], [.030 * width, .046 * width]), Bp=interp([0, 1], [.022, .036]), Bn=interp([0, 1], [.026, .038]), ex=const(2.6)), cx=o[0], cz=o[2] - .066,
                              cap=(.001, .001), capfrac=(.04, .04), nu=16, nv=6, tag=tag + '_sole', part=part, side=1, data=dict(k=1)))
    return S


# ------------------------------------------------------------------ paint
def col(h): return hexrgb(h) ** 1.0
STEEL = V3(.46, .47, .50); GUN = V3(.13, .135, .15); BRASS = V3(.62, .43, .16); GOLD = V3(.80, .55, .17); RUST = V3(.33, .14, .06); BONE = V3(.80, .74, .60)


def tx(v): return v[None, None] if v.ndim == 1 else v


def mixc(c, a, b, m): return A_(a) * (1 - m[..., None]) + A_(b) * m[..., None]


def leather(c, colr, m=None, sm=.46, wear=.6, worn=None, grain=1., crack=.6, seed=0):
    """worn hide: pebble grain, crease cracks, scuffed convex edges and dusty hollows."""
    m = c.ones if m is None else m; colr = A_(colr, float); worn = colr * 1.9 + .06 if worn is None else A_(worn, float)
    d1, d2, _ = cellular(c.P * 210 + hash_tag(c.s), seed); peb = np.clip((d2 - d1) * 1.6, 0, 1)
    big = c.n(9, 4, seed + 2, .8); mid = c.n(42, 3, seed + 3)
    cr = np.abs(fbm(c.P * A_([26, 40, 26]) + 5, 3, seed + 5) - .5); cr = (1 - smooth(.0, .035, cr)) * smooth(.45, .7, c.n(12, 3, seed + 6)) * crack
    c.put(m, tx(colr) * (.74 + .34 * big + .22 * (mid - .5))[..., None], 0., sm + .12 * (mid - .5))
    sc = np.clip(smooth(6, 60, c.edge) * .8 + smooth(.60, .80, big * .6 + mid * .4) * .5, 0, 1) * smooth(.30, .62, c.n(70, 3, seed + 7)) * wear
    c.put(m * sc, worn, 0., sm * .55); c.put(m * cr, colr * .35, 0., .2)
    c.height += m * ((peb - .5) * .00022 * grain - cr * .0005)
    return c


def cloth(c, colr, m=None, sm=.14, weave=900., stain=.4, seed=0, fade=.35):
    m = c.ones if m is None else m; colr = A_(colr, float); big = c.n(7, 4, seed + 1, .9); f = c.n(120, 2, seed + 2)
    w = np.sin(c.uu * weave * 2) * np.sin(c.vv * weave * 2)
    c.put(m, tx(colr) * (.76 + .30 * big + .16 * (f - .5) + .05 * w)[..., None], 0., sm)
    c.put(m * smooth(4, 40, c.edge) * fade * smooth(.35, .6, c.n(50, 3, seed + 3)), colr * 1.5 + .07, 0., sm * .8)
    c.put(m * smooth(.55, .74, c.n(5.5, 4, seed + 4, 1.4)) * stain, colr * .38 + V3(.02, .014, .008), 0., sm * .7)
    c.height += m * (w * .00006 + (f - .5) * .0002); return c


def metal(c, colr, m=None, sm=.62, scratch=.6, rust=.25, seed=0, dent=.5, met=1.):
    m = c.ones if m is None else m; colr = A_(colr, float); big = c.n(11, 4, seed + 1, .7); f = c.n(70, 3, seed + 2)
    c.put(m, tx(colr) * (.66 + .5 * big + .2 * (f - .5))[..., None], met, sm + .16 * (big - .5))
    s = scratches(c, seed) * scratch
    c.put(m * np.clip(smooth(40, 180, c.edge) * .8 * smooth(.3, .55, f) + s, 0, 1), np.minimum(colr * 1.75 + .12, 1), met, min(.85, sm + .12))
    r = smooth(.56, .74, c.n(17, 5, seed + 4, 1.) * .7 + .3 * (1 - c.occ)) * rust
    c.put(m * r, RUST * (.6 + .9 * f[..., None]), .1, .15); c.height += m * ((big - .5) * .0012 * dent - s * .0002 + r * .0003 * f); return c


def scratches(c, seed=0, f=70, w=.03):
    out = np.zeros_like(c.u)
    for k, a in enumerate(((.18, 1, .25), (1, .2, .3), (.6, .7, .1))):
        p = c.P * A_(a) * f + seed + k * 3; q = np.abs(fbm(p, 1, seed + k * 5) - .5)
        out = np.maximum(out, (1 - smooth(0, w, q)) * smooth(.58, .72, fbm(c.P * f * .3 + k * 9, 2, seed + 40 + k)))
    return out


def painted(c, colr, m=None, sm=.42, chips=.5, under=None, primer=None, seed=0, edge=(35, 150), streak=.4, flake=1.):
    """enamel over metal: chips at edges and at random, primer ring, rust bleeding downwards."""
    m = c.ones if m is None else m; colr = A_(colr, float); under = STEEL * .6 if under is None else A_(under, float)
    big = c.n(8, 4, seed + 1, .6); f = c.n(60, 4, seed + 2, .5)
    if colr.ndim == 1: colr = colr[None, None]
    c.put(m, colr * (.80 + .24 * big + .14 * (f - .5))[..., None], 0., sm + .1 * (big - .5))
    e = smooth(*edge, c.edge) * .30 + (c.n(26, 5, seed + 3, 1.2) - .5) * 1.15 + (c.n(5, 2, seed + 4) - .5) * .5
    th = .40 - .24 * chips; ch = smooth(th, th + .02, e); ring = smooth(th - .045, th - .02, e) * (1 - ch)
    pr = A_(primer if primer is not None else V3(.30, .16, .11), float)
    c.put(m * ring * .75 * flake, pr, 0., .2); c.put(m * ch * flake, under * (.6 + .8 * f[..., None]), .75, .45)
    st = smooth(.56, .72, fbm(np.stack([c.x * 70, c.y * 5, c.z * 70], -1) + seed, 3, seed + 9)) * smooth(.42, .6, big) * streak
    c.put(m * st, colr * .45 + RUST * .25, 0., sm * .6); s = scratches(c, seed + 3) * .5
    c.put(m * s, colr * .5 + .25, .1, sm); c.height += m * flake * (-(ch * .00035 + s * .0001)) + m * (f - .5) * .00012; return c


def grime(c, k=.5, seed=60, colr=(.045, .034, .026), low=0.):
    g = np.clip(smooth(.45, .75, c.n(10, 5, seed, 1.2)) * .7 + (1 - smooth(.15, .7, c.occ)) * .7 + low * smooth(.45, .05, c.W[..., 1]), 0, 1) * k
    c.put(g, A_(colr) * (.7 + .6 * c.n(60, 2, seed + 1)[..., None]), None, None); c.smooth *= 1 - .5 * g; return g


def seam(c, d, w=.0016, deep=.0012, stitch=None, gap=.0055, period=.0065, along=None):
    """pressed seam where d (metres, signed) = 0, with a stitch row beside it."""
    g = np.exp(-(d / w) ** 2); c.height -= g * deep; c.albedo *= (1 - .55 * g)[..., None]
    if stitch is not None:
        a = c.vv if along is None else along; r = (1 - smooth(.0005, .0011, np.abs(np.abs(d) - gap))) * (np.abs(((a / period) % 1) - .5) < .32)
        c.put(r, stitch, 0., .25, h=.0005)


def rivets(c, pts, r=.004, colr=STEEL, h=.002, met=1., sm=.6):
    """round heads at metric (uu, vv) positions."""
    for x, y in pts:
        d = np.hypot(c.uu - x, c.vv - y); k = np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)); c.put(d < r, A_(colr) * (.6 + .5 * k[..., None]), met, sm); c.height += k * h
        c.albedo *= (1 - .5 * (smooth(r * 1.7, r, d) * (d >= r)))[..., None]


def splat(c, colr, seed, n=.62, f=9., sm=.55, emis=0., run=1.):
    """thrown and dripping paint: hard blobs with vertical runs."""
    p = np.stack([c.x, c.y * .75, c.z], -1); a = fbm(p * f + seed, 2, seed); b = fbm(p * f * 4 + seed, 2, seed + 1)
    dr = fbm(np.stack([c.x * f * 7, c.y * f * .45, c.z * f * 7], -1) + seed, 2, seed + 2)
    v = np.maximum(a * .8 + b * .2, run * (dr * .74 + a * .24)); m = smooth(n, n + .012, v); rim = smooth(n, n + .03, v) * (1 - smooth(n + .03, n + .09, v))
    c.put(m, A_(colr) * (.85 + .25 * b[..., None]), 0., sm, h=.0005); c.height += rim * .0003
    if emis: c.emis += (A_(colr) * emis) * m[..., None]
    return m


def border(c):
    """metres to the nearest edge of a sheet"""
    w = c.s.metric_dims[0] * (1 if getattr(c.s, 'fold', False) else .5); return np.minimum(np.minimum(c.s01, 1 - c.s01) * w, np.minimum(c.v01, 1 - c.v01) * c.s.metric_dims[1])


def sheet_uv(c):
    """metric (across, down) coordinates of a sheet's face, centred across"""
    w = c.s.metric_dims[0] * (1 if getattr(c.s, 'fold', False) else .5); return (c.s01 - .5) * w, c.v01 * c.s.metric_dims[1]


def stripes(a, period, duty=.5, soft=.02):
    f = np.abs((a / period) % 1. - .5) * 2; return smooth(1 - duty - soft, 1 - duty + soft, f)


def trim(c, d, w, colr, met=1., sm=.62, h=.0012, seed=0):
    """raised metal binding along an edge distance d"""
    m = 1 - smooth(w - .0006, w + .0006, d); n = c.n(60, 3, seed + 31); c.put(m, A_(colr) * (.72 + .5 * n[..., None]), met, sm); c.height += m * h * (1 - .5 * (np.abs(d / w - .5) * 2) ** 3)
    c.albedo *= (1 - .55 * np.exp(-((d - w * 1.12) / (w * .16 + .0006)) ** 2))[..., None]; return m


def fray(c, k=1.):
    """dark, stained and threadbare towards a sheet's lower hem"""
    e = smooth(.72, 1.0, c.v01 + .16 * (c.n(30, 3, 77) - .5)); c.albedo *= (1 - .55 * k * e)[..., None]; t = smooth(.45, .8, np.sin(c.s01 * 900) * .5 + .5) * smooth(.93, .99, c.v01) * k; c.put(t, c.albedo * 1.7 + .05)
