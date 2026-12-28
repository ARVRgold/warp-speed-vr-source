"""SPLITLIP: a thin blade duelist. Side plume, one split grin, scythe forearms, a coat torn into long tails."""
from boss_base import *

RED = col('#C4101E'); WHT = V3(.86, .84, .79); BLK = V3(.030, .029, .034)
T = Loft([.86, .93, 1.02, 1.12, 1.22, 1.32, 1.40, 1.46, 1.50], [.136, .134, .116, .118, .142, .164, .166, .140, .088],
         [.088, .088, .080, .092, .112, .116, .100, .078, .058], [.092, .094, .082, .090, .104, .110, .104, .088, .066], 2.3, -.004)
H = Loft([1.445, 1.52, 1.55, 1.59, 1.65, 1.71, 1.77, 1.82, 1.850], [.044, .045, .062, .086, .101, .105, .098, .078, .050],
         [.044, .046, .080, .108, .118, .116, .104, .080, .050], [.046, .048, .066, .096, .116, .122, .114, .090, .058], 2.05, -.008)


def blade(part, a, spine, w, h=.0045, tag='blade', nv=22, side=1):
    """flat scythe standing out of a limb in the direction a; spine rows (y metres, radius), w(t) half width."""
    c = polyline([(r, y, 0) for y, r in spine], 3); d = np.array([np.cos(a), 0, -np.sin(a)]); up = V3(0, 1, 0)
    def mid(s, t):
        t = A_(t, float); p = c(np.clip(t, 0, 1)); e = 1e-2; q = nrm3(c(np.clip(t + e, 0, 1)) - c(np.clip(t - e, 0, 1))); wd = (s - .5) * 2 * w(np.clip(t, 0, 1))
        r = p[..., 0] - q[..., 1] * wd; y = p[..., 1] + q[..., 0] * wd
        y = np.clip(y, -.118, .110)          # the runtime fits sleeves by their y span: stay inside the bare sleeve
        return d * r[..., None] + up * y[..., None]
    return Sheet(mid, h, part, tag, nu=10, nv=nv, pu=1.25, pv=30, side=side, data=dict(two=False, crease=25))


def build():
    S = []; R = []
    S.append(T.sweep('Jacket', 'corset', mod=lambda th, q: .003 * fold(th, .86 + .64 * q, 9, 1., 1), nu=48, nv=34))
    # cutaway coat: two fronts, a back, high stand collar and pagoda shoulders
    for sd in (-1, 1):
        S.append(T.wrap(PI / 2 - sd * .34, PI / 2 - sd * 2.05, 1.475, .955, .0095, 'Jacket', 'coat', h=.0035, flip=sd, nu=26, nv=26, side=sd, s0=lambda v: .02 + .42 * smooth(.35, 1, v) + .10 * np.sin(PI * v) ** 2,
                        relief=lambda s, t, sd=sd: .0045 * fold(s * 2.6 + sd, 1.475 - .52 * t, 7, 1.5, 7 + sd)))
        S.append(T.wrap(PI / 2 - sd * .30, PI / 2 - sd * .95, 1.485, 1.14, .017, 'Jacket', 'lapel', h=.003, flip=sd, nu=16, nv=20, side=sd, s0=lambda v: .06 + .30 * v, s1=lambda v: np.where(v < .22, .60 + 1.7 * v, np.maximum(.975 - .95 * (v - .22), .37))))
        for k in range(5): S.append(lathe(T.surf(PI / 2 - sd * (.60 + .045 * k), 1.29 - .055 * k, .012), T.surf(PI / 2 - sd * (.60 + .045 * k), 0) * [1, 0, 1], [(0, .001), (0, .0095), (.004, .0095), (.007, .006), (.007, .001)], 'Jacket', 'button', nu=12))
        col_ = lambda s, t, sd=sd: np.stack([sd * (.066 + .072 * t ** 1.5) * np.sin(.38 + 2.72 * s), 1.485 + .175 * t * (.42 + .58 * smooth(0, .4, s)) - .012 * np.sin(PI * s), (.070 + .062 * t ** 1.5) * np.cos(.38 + 2.72 * s) - .016], -1)
        S.append(Sheet(col_, .0032, 'Jacket', 'collar', nu=24, nv=12, flip=-sd, side=sd, t1=lambda s: 1 - .16 * np.sin(PI * np.clip((s - .1) / .55, 0, 1)), data=dict(two=True)))
    S.append(T.wrap(-PI / 2 - .62, -PI / 2 + .62, 1.475, .955, .013, 'Jacket', 'coatback', h=.0035, nu=24, nv=26, relief=lambda s, t: .0045 * fold(s * 1.5, 1.475 - .52 * t, 7, 1.4, 21)))
    def pag(s, t):              # pointed cap that sits on the shoulder and sweeps up past the arm
        q = np.abs(2 * s - 1); t = np.clip(t, 0, 1); return np.stack([.082 + .238 * t - .030 * q * q * t, 1.500 + .020 * np.sin(PI * t) + .082 * t ** 2.4 - (.070 - .030 * t) * q ** 1.7 * (1 - .75 * t ** 2), (s - .5) * 2 * (.090 - .083 * t ** 1.7) - .006], -1)
    R.append(Sheet(pag, .0045, 'Jacket', 'pagoda', nu=20, nv=18, side=1, pu=14, pv=24))
    for k, y in enumerate(np.linspace(1.36, 1.00, 9)):     # corset lacing
        for sd in (-1, 1):
            S.append(tube(polyline([T.surf(PI / 2 - sd * .20, y, .003), T.surf(PI / 2, y - .020, .007 + .002 * sd), T.surf(PI / 2 + sd * .20, y - .040, .003)], 1), A=.0032, ref=(0, 0, 1), nu=6, nv=8, tag='lace', part='Jacket', data=dict(k=k)))
    # belt and the tails
    hip = Loft([.76, .80, .86, .93, .975], [.05, .108, .134, .138, .132], [.062, .078, .088, .090, .088], [.070, .090, .098, .098, .094], 2.3, -.004)
    S.append(hip.sweep('Belt', 'hips', cap=(.02, .01), capfrac=(.12, .06), nu=40, nv=16))
    for j, y in enumerate((.952, .915)): S.append(strap(lambda t, y=y, j=j: hip.surf(2 * PI * t, y - (.012 + .02 * j) * np.sin(2 * PI * t + 1.1 * j), .012 + .003 * j), radial, .011, .004, 'Belt', 'belt', ring=True, nu=8, nv=44, data=dict(k=j)))
    S.append(box(hip.surf(PI / 2, .945, .022), (.040, .036, .008), None, 'Belt', 'buckle', nu=14))
    def tail(x0, x1, z0, zb, y1, seed, tw, nv=30, nu=20, tagk=0, sp=.0):
        """hangs from the belt; spreads, lifts off the legs and ends in a torn point"""
        def mid(s, t):
            x = (x0 + (x1 - x0) * s) * (1 + .55 * t) + sp * t * t; z = z0 - (zb * t ** 1.25) + .055 * (s - .5) ** 2 * 4 * (1 - .4 * t) + tw * (s - .5) * t
            return np.stack([x, .955 + (y1 - .955) * t, z], -1)
        rg = ragged(9, .16, seed, .05); w = lambda v: smooth(.50, 1.02, v)
        return Sheet(lambda s, t: mid(s, np.maximum(t, 0)), .0032, 'Belt', 'tail', s0=lambda v: .02 + .50 * w(v), s1=lambda v: 1 - .20 * w(v), t1=lambda s: rg(s) * (1 - .10 * s), nu=nu, nv=nv, flip=1,
                     relief=lambda s, t: .016 * np.clip(t, 0, 1) ** .8 * (pleat(s, t, 3.2, seed) - .5), side=1, data=dict(two=True, k=tagk))
    R.append(tail(.006, .098, -.108, .150, .165, 3, .03, sp=.055))
    R.append(tail(.092, .148, -.062, .100, .420, 5, .10, nv=22, nu=14, tagk=1, sp=.05))
    S.append(Sheet(lambda s, t: hip.surf(.55 - .55 * s, .94, .018 + .03 * t) * [1, 0, 1] + np.stack([.05 * t, .94 - .36 * t, .02 * t], -1), .003, 'Belt', 'tail', t1=ragged(7, .30, 12, .1), s1=lambda v: 1 - .45 * v, nu=12, nv=16, flip=-1,
                   relief=lambda s, t: .010 * t * (pleat(s, t, 3, 6) - .5), data=dict(two=True, k=2)))
    for k in range(3): S.append(blade_knife(hip, k))
    # arms: slim sleeves, laced cuffs and the scythes
    R.append(limb('RUpperArm', [.050, .052, .047, .043], folds=lambda th, y, q: .0045 * fold(th, y, 11, 1.3, 2)))
    for y in (-.12, .22): R.append(strap(lambda t, y=y: np.stack([.0505 * np.cos(2 * PI * A_(t)), y * .23 + .012 * np.sin(2 * PI * A_(t)), .0505 * np.sin(2 * PI * A_(t))], -1), radial, .008, .0028, 'RUpperArm', 'strap', ring=True, nu=8, nv=22))
    R.append(limb('RForearm', [.046, .050, .042, .037], folds=lambda th, y, q: .003 * fold(th, y, 13, 1.2, 4)))
    R.append(limb_wrap('RForearm', lambda t: .054 - .010 * t, -.9, 1.7, -.42, .36, 'vambrace', h=.004, nu=20, nv=16, pv=8, flip=1, dome=lambda s, v: .006 * np.exp(-((s - .5) / .16) ** 2)))
    A = .52
    R.append(blade('RForearm', A, [(.074, .040), (.046, .084), (.006, .150), (-.040, .228), (-.100, .345)], lambda t: .036 * (1 - t) ** .62 * (1 + .25 * np.sin(PI * t)) + .0006, h=.0060, nv=26))
    R.append(blade('RForearm', A + 1.05, [(.078, .038), (.040, .068), (-.006, .115), (-.056, .195)], lambda t: .024 * (1 - t) ** .7 + .0005, h=.0045, nv=16, tag='blade2'))
    for y, r in ((.27, .052), (-.02, .056)): R.append(strap(lambda t, y=y, r=r: np.stack([r * np.cos(2 * PI * A_(t)), 0 * A_(t) + y * .21, r * np.sin(2 * PI * A_(t))], -1), radial, .0085, .003, 'RForearm', 'strap', ring=True, nu=8, nv=22, data=dict(k=1)))
    # legs: stove-pipe trousers, buckled gaiters, winklepickers
    R.append(limb('RThigh', [.066, .066, .055, .047], Bk=[.070, .068, .056, .047], folds=lambda th, y, q: .005 * fold(th, y, 8, 1.4, 5) * (.4 + .6 * q)))
    R.append(strap(lambda t: np.stack([.066 * np.cos(2 * PI * A_(t)), -.02 + .022 * np.sin(2 * PI * A_(t) + .6), .068 * np.sin(2 * PI * A_(t))], -1), radial, .010, .003, 'RThigh', 'strap', ring=True, nu=8, nv=26, data=dict(k=2)))
    R.append(limb('RShin', [.047, .050, .043, .040], Bk=[.050, .062, .048, .042], folds=lambda th, y, q: .0045 * fold(th, y, 10, 1.2, 8)))
    for k, y in enumerate((-.02, .10, .22, .34)): R.append(strap(lambda t, y=y, k=k: np.stack([(.057 - .012 * (y + .02)) * np.cos(2 * PI * A_(t)), y * .39 + .008 * np.sin(2 * PI * A_(t) + k), (.060 - .014 * (y + .02)) * np.sin(2 * PI * A_(t)) + .003], -1), radial, .0085, .003, 'RShin', 'strap', ring=True, nu=8, nv=24, data=dict(k=3 + k)))
    R += boot(.86, .84, .160, .052, .014, sole=.008, heel=.034, curl=.016, bands=((.76, 1., .003, 'toecap', 0), (.40, .47, .004, 'strap', 4)))
    for sgn in (-1, 1): R.append(spike(V3(.13 + sgn * .046, .115, -.03), (sgn, .15, -.4), .035, .008, 'RBoot', nu=8))
    S += mirrored(R)
    # head: laced leather hood under a white mask
    S.append(H.sweep('AvatarHead', 'hood', cap=(0, .016), capfrac=(.03, .18), nu=44, nv=36, data=dict(ts=1.3), mod=lambda th, q: .0025 * fold(th, 1.445 + .4 * q, 9, 1.5, 9) * smooth(.12, .3, q)))
    mk = lambda s, t: H.surf(PI / 2 + 1.22 - 2.44 * s, 1.800 - .262 * t, .010 + .020 * np.exp(-(((s - .5) / .055) ** 2 + ((t - .44) / .20) ** 2)) - .013 * np.exp(-((np.abs(s - .5) - .185) / .085) ** 2 - ((t - .36) / .11) ** 2)
                             + .008 * np.exp(-((t - 1.) / .20) ** 2 - ((s - .5) / .16) ** 2))
    S.append(Sheet(mk, .004, 'AvatarHead', 'mask', s0=lambda v: .22 * smooth(.42, 1, v) ** 1.5 + .10 * (1 - smooth(0, .20, v)), s1=lambda v: 1 - .22 * smooth(.42, 1, v) ** 1.5 - .10 * (1 - smooth(0, .20, v)), nu=56, nv=40, flip=1, pu=16, pv=16, data=dict(ts=2.3)))
    for k in range(9):          # staples over the grin
        s = .235 + .066 * k; t = grin(s); a, b = mk(A_(s - .008), A_(t - .060)), mk(A_(s + .010), A_(t + .056)); n = nrm3((a + b) * .5 * [1, 0, 1])
        S.append(tube(polyline([a + n * .000, a + n * .009, (a + b) / 2 + n * .012, b + n * .009, b], 1), A=.0024, ref=(1, 0, 0), nu=6, nv=10, tag='staple', part='AvatarHead', data=dict(k=k)))
    for y, tl, r in ((1.775, .02, .012), (1.655, -.10, .011)): S.append(strap(lambda t, y=y, tl=tl, r=r: H.surf(-.42 - (PI - .84) * A_(t), y + tl * np.sin(PI * A_(t)), .007), radial, .009, .0028, 'AvatarHead', 'strap', nu=8, nv=26, data=dict(k=4)))
    # the plume: a knot of straps thrown over one side
    root = V3(.052, 1.838, -.030); S.append(lathe(root - V3(.012, .02, 0), (.62, .78, -.10), [(0, .020), (.012, .031), (.024, .031), (.030, .024), (.040, .024), (.046, .034), (.054, .034), (.060, .010)], 'AvatarHead', 'knot', nu=18))
    root = root + V3(.018, .025, -.004); rng = np.random.default_rng(5)
    for k in range(11):
        f = k / 10; L = 0; up = .185 - .13 * f; out = .36 + .10 * np.sin(PI * f); drop = .30 + .36 * f; bk = -.05 - .16 * ((k * 4) % 11) / 10
        p = polyline([root, root + V3(out * .22, up * .8, bk * .2), root + V3(out * .56, up, bk * .5), root + V3(out * .86, up * .35 - drop * .30, bk * .8), root + V3(out * 1.0 + .03 * np.sin(k * 2.1), up * .1 - drop * .85, bk)], 3)
        wd = .013 + .006 * ((k * 5) % 3) / 2
        S.append(tube(p, A=interp([0, .12, .55, .9, 1], [.007, wd, wd * 1.05, wd * .55, .001]), Bp=interp([0, 1], [.0035, .0012]), ref=lambda t, k=k: nrm3(V3(.25 * np.sin(k * 1.9), .75, .55 + .4 * np.cos(k * 2.7)) + 0 * A_(t)[..., None]), ex=3., nu=8, nv=22, tag='plume', part='AvatarHead', cap=(.001, .001), data=dict(k=k)))
    for sd in (-1, 1): S.append(T.wrap(PI / 2 - sd * .02, PI / 2 - sd * .30, 1.452, 1.255 + .03 * (sd > 0), lambda s, t: .012 + .016 * np.sin(PI * np.clip(t, 0, 1)), 'ChestPlate', 'jabot', h=.003, flip=sd, side=sd, nu=12, nv=14, s1=lambda v: .22 + .78 * smooth(0, .8, v), t1=lambda s: 1 - .34 * s, relief=lambda s, t: .010 * smooth(0, .3, t) * (pleat(s, t, 2.4, 4) - .4)))
    S.append(ellipsoid(T.surf(PI / 2, 1.448, .018), .024, .020, .014, nu=12, nv=8, tag='jabot', part='ChestPlate', data=dict(k=1)))
    return S


def grin(s): return .665 - .105 * np.abs((A_(s) - .5) / .30) ** 1.8 + .055 * (A_(s) - .5) / .3


def blade_knife(hip, k):
    p = hip.surf(PI - .25 - .22 * k, .93, .018); d = nrm3(V3(-.10 - .05 * k, -1, -.05 * k)); n = nrm3(p * [1, 0, 1]); a = np.cross(d, n)
    mid = lambda s, t: p + d * (A_(t)[..., None] * .20) + a * ((A_(s) - .5) * .026 * (1 - smooth(.55, 1., A_(t))) * 1.)[..., None] + n * .004
    return Sheet(mid, .004, 'Belt', 'knife', nu=8, nv=12, pu=1.4, pv=20, data=dict(k=k, crease=25))

LIGHT = dict(k=.58)
ENERGY = 2.8
GLOVE = ((.030, .029, .033), (.74, .72, .67), (.62, .05, .09))


def paint(c):
    t, k = c.tag, c.data.get('k', 0); W8 = V3(.80, .77, .70)
    if t == 'corset':
        leather(c, W8, sm=.42, wear=.5, worn=V3(.95, .93, .88), crack=1., grain=.6); th = np.arctan2(c.x, c.z); a = np.abs(th)
        for q in (.30, .62, .98, 1.4): d = (a - q) * .115; seam(c, d, w=.0022, stitch=(.45, .05, .07)); c.height += .0016 * np.exp(-((d - .010) / .006) ** 2)
        gap = smooth(.085, .070, a + .01 * np.sin(c.y * 90)) * (c.y < 1.385) * (c.z > 0); c.put(gap, V3(.035, .010, .014), 0, .15, h=-.002); eye = np.hypot((a - .20) * .11, np.mod(c.y - 1.36 + .0225, .045) - .0225); c.put(eye < .0062, STEEL * 1.1, 1, .7, h=.0015); c.put(eye < .003, V3(.02, .01, .01))
        run = splat(c, RED * .72, 11, .665, 7, .5); grime(c, .55)
    elif t in ('coat', 'coatback'):
        cloth(c, BLK, sm=.22, stain=.2, fade=.8); x, y = sheet_uv(c); c.put(stripes(x + .004 * np.sin(y * 20), .021, .06) * .55, V3(.17, .165, .17)); d = border(c); seam(c, d - .007, stitch=(.34, .33, .33)); trim(c, d, .0030, V3(.55, .53, .49), .0, .3, .0008)
        if t == 'coatback': seam(c, x, stitch=(.4, .38, .38)); [seam(c, np.abs(x) - (.045 + .10 * (c.v01 - .55) ** 2), stitch=(.4, .38, .38))]
        tear = smooth(.665, .68, c.n(V3(26, 8, 26), 3, 5)) * (d > .012); c.put(tear, RED * .75, 0, .3, h=-.0012); grime(c, .4)
    elif t == 'lapel': n = c.n(V3(60, 8, 60), 3, 1); c.put(c.ones, RED * .92 * (.78 + .4 * n[..., None]), 0, .58); d = border(c); trim(c, d, .0034, BLK * 1.4, 0, .3); seam(c, d - .009, stitch=(.75, .62, .55)); grime(c, .35)
    elif t == 'collar':
        d = border(c); cloth(c, BLK, c.front, sm=.25, fade=.7); n = c.n(V3(50, 12, 50), 3, 1); c.put(~c.front, RED * .95 * (.75 + .4 * n[..., None]), 0, .55); r = stripes(c.S, .09, .10) * ~c.front; c.height += r * .001; c.albedo *= (1 - .4 * r)[..., None]; trim(c, d, .0040, W8, 0, .35)
    elif t == 'pagoda':
        leather(c, BLK * 1.1, sm=.55, wear=1., worn=V3(.20, .19, .19)); x, y = sheet_uv(c); d = border(c); w = np.exp(-(x / .0055) ** 2); c.put(smooth(.3, .6, w), W8, 0, .4, h=.0012); trim(c, np.minimum(c.s01, 1 - c.s01) * c.s.metric_dims[0], .0055, W8, 0, .4); c.put(smooth(.86, .87, c.v01), STEEL * 1.3, 1, .75)
    elif t in ('lace', 'staple'): n = c.n(V3(30, 260, 30), 2, 1); c.put(c.ones, (RED * 1.15 if t == 'lace' else V3(.040, .032, .034)) * (.65 + .6 * n[..., None]), 0, .3); c.height += .0006 * ridge(c.vv / .0045 + c.u * 2)
    elif t in ('button', 'buckle', 'knot'): metal(c, STEEL * 1.1, sm=.74, rust=.1); c.put(smooth(.5, .7, c.n(30, 3, 3)) * .4, BLK, .5, .4)
    elif t in ('belt', 'strap'):
        leather(c, W8 * .92 if (t == 'belt' and k == 1) or k in (1, 4) else BLK * 1.2, sm=.45, wear=.9, worn=V3(.22, .20, .19) if k not in (1, 4) else V3(.95, .92, .86)); u = np.mod(c.vv, .030) - .015; w = c.s.metric_dims[0] / 2; q = np.hypot(u, np.mod(c.uu, w) - w / 2); c.put(q < .0034, STEEL * 1.2, 1, .7, h=.0010)
        b = np.abs(c.vv - c.s.metric_dims[1] * .30); bk = (b < .013); inn = (b < .009) * (np.abs(np.mod(c.uu, w) - w / 2) < .0048); c.put(bk & ~inn, STEEL * 1.2, 1, .7, h=.0018); grime(c, .4)
    elif t == 'tail':
        out = c.front if k != 2 else c.ones > 0; cloth(c, BLK, sm=.2, stain=.2, fade=.8); n = c.n(V3(60, 6, 60), 3, 1); inn = ~out; c.put(inn, RED * .86 * (.70 + .5 * n[..., None]), 0, .5); d = np.minimum(c.s01, 1 - c.s01) * c.s.metric_dims[0] * .5
        if k == 2: c.put(c.ones, W8 * .85 * (.7 + .4 * n[..., None]), 0, .25)
        trim(c, d, .0045, W8 if k != 2 else BLK, 0, .3, .0008); drip = smooth(.60, .615, fbm(np.stack([c.s01 * 16, c.v01 * 1.5 + 0 * c.s01, 0 * c.s01 + k], -1), 3, 9) * .8 + .36 * (c.v01 - .55)); c.put(drip, RED * .8 if k == 2 else V3(.62, .60, .56) * (.3 if inn.all() else 1) if False else RED * .85, 0, .45); fray(c, .8); grime(c, .35)
    elif t == 'knife' or t.startswith('blade'):
        x, y = sheet_uv(c); metal(c, V3(.62, .63, .66), sm=.80, rust=.06, scratch=1.); e = np.minimum(c.s01, 1 - c.s01); brush = c.n(V3(20, 20, 20), 2, 1); c.albedo *= (.75 + .35 * stripes(c.v01 * 1. + .02 * brush, .01, .5, .4))[..., None]
        c.put(smooth(.17, .13, e), V3(.93, .94, .97), 1, .9, h=-.0004); c.put(np.exp(-((c.s01 - .5) / .035) ** 2) * (c.v01 < .82) * (c.v01 > .12), GUN * .7, 1, .6, h=-.0016)
        if t != 'knife':
            band = smooth(.30, .27, c.v01 + .05 * (c.n(40, 3, 5) - .5)); leather(c, RED * .8, band, sm=.45, worn=RED * 1.4 + .08); c.height += band * .0014 * ridge(c.v01 * 26 + x * 24); bl = smooth(.60, .62, c.n(V3(24, 24, 24), 3, 8) * .7 + .55 * np.clip(c.v01 - .45, 0, 1)); c.put(bl * smooth(.35, .5, c.v01), RED * .75, .1, .66); c.emis += (V3(1, .05, .08) * .38) * (smooth(.075, .045, e) * smooth(.3, .5, c.v01))[..., None]
        else: leather(c, BLK, smooth(.36, .34, c.v01), sm=.4)
    elif t in ('upperarm', 'forearm', 'thigh', 'hips'):
        cloth(c, BLK * 1.05, sm=.24, stain=.2, fade=.8); a = np.arctan2(c.z, c.x * c.side if t != 'hips' else np.abs(c.x)); m = smooth(.17, .15, np.abs(a) if t != 'hips' else 9 + 0 * a); c.put(m, W8 * .92, 0, .3); seam(c, (np.abs(a) - .16) * .06, stitch=(.5, .05, .07)); tear = smooth(.67, .68, c.n(V3(30, 12, 30), 3, 4)); c.put(tear, W8 * .7, 0, .2, h=-.001); grime(c, .4)
    elif t == 'shin': cloth(c, W8 * .86, sm=.2, stain=.55); wr = np.mod((c.y + .012 * np.sin(np.arctan2(c.z, c.x) * 1 + 2 * PI * c.y / .036)) / .030, 1); g = smooth(.10, .0, np.minimum(wr, 1 - wr)); c.height += .0018 * (wr - .5) - .001 * g; c.albedo *= (1 - .5 * g)[..., None]; splat(c, RED * .7, 5, .66, 9); grime(c, .55, low=.7)
    elif t == 'vambrace': painted(c, W8 * 1.0, chips=.35, seed=3, under=BLK * 2, primer=V3(.4, .35, .3), streak=.2, sm=.6); x, y = sheet_uv(c); d = border(c); trim(c, d, .0045, BLK * 1.4, 0, .4); g = np.exp(-((np.abs(x) - .018 - .1 * c.v01 * .1) / .0011) ** 2); c.put(g, RED, 0, .5, h=-.001); splat(c, RED * .8, 8, .68, 10); grime(c, .4)
    elif t == 'toecap': metal(c, STEEL * 1.3, sm=.80, rust=.08, scratch=.9); c.put(np.exp(-((c.v - .10) / .03) ** 2), GUN, 1, .5, h=-.001)
    elif t.startswith('boot'):
        leather(c, BLK * 1.1, sm=.66, wear=.7, worn=V3(.2, .19, .19), grain=.5)
        if t == 'boot_sole': c.put(c.ones, RED * (.7 + .4 * c.n(40, 2, 1)[..., None]), 0, .45)
        if t == 'boot_foot': seam(c, c.z - .07 + 2.5 * c.x * 0, stitch=(.5, .48, .46), along=c.uu)
        if t == 'boot_shaft': c.put(smooth(.006, .004, np.abs(np.mod(c.y - .1, .024) - .012)) * smooth(.022, .018, np.abs(c.x - .13 * c.side)) * (c.z > .0), W8, 0, .3, h=.0014)
        grime(c, .45, low=.8)
    elif t == 'hood': leather(c, BLK * 1.15, sm=.52, wear=.9, worn=V3(.2, .19, .19)); seam(c, c.x, stitch=(.6, .57, .5)); seam(c, c.y - 1.735, stitch=(.45, .43, .4), along=c.uu); grime(c, .3)
    elif t == 'plume':
        cc = (RED, BLK * 1.4, RED * .8, W8, RED, BLK * 1.2, W8 * .9, RED * .9, BLK * 1.3, RED * .75, W8)[k]; leather(c, cc, sm=.5, wear=.6, worn=np.minimum(cc * 1.5 + .06, 1)); q = np.abs(np.mod(c.u, .5) - .25); seam(c, (q - .13) * .035, stitch=(.75, .7, .62) if cc.sum() < 1.6 else (.4, .05, .07)); c.put(smooth(.86, .9, c.v) * .85, V3(1, .16, .2) * .8 if k % 2 == 0 else cc * .5); g = np.mod(c.vv, .10); c.put((np.abs(g - .05) < .0045) * (c.v < .8), STEEL * 1.2, 1, .7, h=.0008)
    elif t == 'jabot': cloth(c, RED * 1.05, sm=.3, stain=.3); (fray(c, .8) if k != 1 else None)
    elif t == 'mask': mask(c)
    else: leather(c, BLK)


def mask(c):
    s, t = c.S, c.T; porcelain = V3(.90, .88, .82); n = c.n(12, 4, 3, .8); c.put(c.ones, porcelain * (.86 + .18 * n[..., None]), 0, .66)
    c.put(smooth(.52, .72, c.n(7, 4, 5, 1.2)) * .35, V3(.55, .46, .36), 0, .4)                                  # age
    d1, d2, _ = cellular(c.P * V3(30, 30, 30) + .35 * fbm(c.P * 60, 2, 2)[..., None], 6); ck = smooth(.045, .01, d2 - d1) * smooth(.46, .62, c.n(9, 3, 8)); c.put(ck, V3(.10, .07, .06), 0, .3, h=-.0005)
    q = (s - .5) / .30; g = grin(s) + .010 * np.sin(q * 21) * .35; wid = .036 * np.clip(1 - np.abs(q) ** 2.6, 0, 1) ** .7 + .0035; d = (t - g) / wid; inside = smooth(1.05, .92, np.abs(d)) * (np.abs(q) < 1.13)
    lip = smooth(2.1, 1.1, np.abs(d)) * (np.abs(q) < 1.18) * (1 - inside); c.put(lip * .92, RED * .62, 0, .6, h=.0012); c.put(inside, V3(.05, .004, .008), 0, .5, h=-.0045)
    tooth = np.abs(np.mod(s * 26 + .15 * np.sin(s * 60), 1) - .5) * 2; tth = inside * smooth(.96, .80, tooth) * smooth(1.0, .55, np.abs(d)) * (np.abs(d) > .10) * (np.abs(q) < .98); c.put(tth, V3(.88, .80, .62) * (.75 + .3 * n[..., None]), 0, .6, h=.0018)
    c.emis += V3(1, .03, .06) * (inside * (1 - tth) * .85)[..., None]
    for e, sg in ((.5 - .185, -1), (.5 + .185, 1)):
        a = (s - e) * .29; b = (t - .36) * .262; r = np.hypot(a / 1.25, b); c.put(smooth(.034, .012, r + .006 * (n - .5)) * .88, V3(.030, .022, .026), 0, .4)
        if sg > 0:                # sewn shut
            for u, v in ((1, 1), (1, -1)): dd = np.abs(a * u * .7 + b * v * .7 + .0015 * np.sin(a * 900)); c.put((dd < .0030) * (np.hypot(a, b) < .030), V3(.72, .05, .08), 0, .4, h=.0022)
        else: sl = np.hypot(a / .0055, b / .021); c.put(smooth(1.15, .9, sl), V3(.6, .03, .05), 0, .8); c.emis += V3(1, .06, .08) * (smooth(1.15, .5, sl))[..., None]; c.put(np.exp(-(a / .0024) ** 2) * smooth(.0, .02, b) * smooth(.155, .10, b) * .95, RED * .85, 0, .6)
    dr = smooth(.60, .615, fbm(np.stack([s * 34, t * 1.6, 0 * s], -1), 2, 12) * .9 + .30 * np.exp(-((t - g) / .10) ** 2) - .25 * np.clip(t - g - .12, 0, 1) * 4) * (t > g) * (np.abs(q) < 1.2); c.put(dr, RED * .78, 0, .66, h=.0005)
    c.put(np.exp(-((s - .5) / .004) ** 2) * (t < .30), V3(.10, .08, .08), 0, .3, h=-.0010); m = np.abs(np.mod(t, .034) - .017) < .004; c.put(m * (np.abs(s - .5) < .022) * (t < .30), V3(.045, .035, .04), 0, .3, h=.0016); dd = border(c); trim(c, dd, .0040, BLK * 1.6, 0, .4); seam(c, dd - .010, stitch=(.45, .05, .07)); grime(c, .35)
