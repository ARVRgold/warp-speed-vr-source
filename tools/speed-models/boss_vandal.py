"""VANDAL: tall hood, two big filters, paint-soaked poncho, a rack of spray cans and boots like paint tins."""
from boss_base import *

UV = col('#4B1FC8'); ACID = col('#A6F000'); ORG = col('#FF6A0A'); BLK = V3(.040, .038, .050); CANVAS = V3(.30, .20, .52)
T = Loft([.86, .93, 1.02, 1.12, 1.22, 1.32, 1.40, 1.46, 1.50], [.166, .168, .156, .160, .180, .194, .194, .174, .120], [.108, .110, .106, .116, .130, .132, .118, .094, .074],
         [.112, .115, .110, .115, .124, .128, .122, .106, .084], 2.5, -.004)
H = Loft([1.445, 1.52, 1.55, 1.59, 1.65, 1.71, 1.77, 1.82, 1.850], [.056, .058, .080, .102, .112, .114, .104, .080, .054], [.054, .058, .096, .118, .120, .116, .102, .078, .05],
         [.056, .058, .080, .108, .122, .126, .116, .092, .060], 2.1, -.008)
CANS = [('acid', ACID), ('org', ORG), ('uv', col('#7A3BFF')), ('bone', BONE), ('acid', ACID), ('org', ORG)]


def poncho(s, t, off=0.):
    """s 0..1 round the body from the back (closed), t neck -> hem."""
    th = 2 * PI * s - PI / 2; c, sn = np.cos(th), np.sin(th); t = np.maximum(A_(t, float), 0); g = 1 - (1 - np.minimum(t, 1.)) ** 2.3
    fb = np.abs(sn) ** 1.5; hem = 1.225 + (.800 - 1.225) * fb; top = 1.520; y = top - (top - hem) * (t ** 1.55) * (1 - .10 * (1 - fb)) - .010 * g
    X = c * (.076 + (.216 + .105 * t) * g + off); Z = sn * (.066 + np.where(sn > 0, .102, .112) * g + .058 * t * g * fb + off) - .006
    X = X * (1 - .10 * smooth(.5, 1, t) * fb)
    return np.stack([X, y, Z], -1)


def build():
    S = []; R = []
    S.append(T.sweep('Jacket', 'shirt', nu=40, nv=24, data=dict(ts=.6)))
    S.append(Sheet(poncho, .0042, 'Jacket', 'poncho', t1=lambda s: ragged(41, .13, 6, .06)(s), nu=88, nv=34, flip=-1, data=dict(two=False, ts=1.),
                   relief=lambda s, t: np.clip(t, 0, 1) ** 1.2 * .026 * (pleat(s, t, 17, 3) - .55) + .004 * fold(2 * PI * s, 1.5 - .6 * t, 6, 1.6, 4) * smooth(.12, .4, t)))
    cowl = lambda s, t: np.stack([(.082 + .072 * np.sin(PI * np.clip(t, 0, 1)) + .03 * t) * np.sin(2 * PI * s + PI), 1.560 - .085 * t + .020 * np.sin(PI * t) - .030 * t * np.cos(2 * PI * s + PI), (.078 + .062 * np.sin(PI * np.clip(t, 0, 1)) + .03 * t) * np.cos(2 * PI * s + PI) - .014], -1)
    S.append(Sheet(cowl, .006, 'Jacket', 'cowl', relief=lambda s, t: .008 * fold(2 * PI * s, .14 * t, 10, 2, 8), nu=44, nv=14, flip=-1))
    # paint tank on the back, straps, wand
    S.append(lathe((0, .985, -.262), (0, 1, 0), [(0, .002), (0, .060), (.012, .082), (.030, .088), (.300, .088), (.325, .080), (.345, .050), (.350, .030), (.375, .030), (.375, .002)], 'Jacket', 'tank', nu=30, nv=26, data=dict(ts=1.)))
    for y in (1.06, 1.24): S.append(strap(lambda t, y=y: V3(0, y, -.262) + np.stack([.0915 * np.cos(2 * PI * A_(t)), 0 * A_(t), .0915 * np.sin(2 * PI * A_(t))], -1), lambda P: P * [1, 0, 1] + [0, 0, .262], .011, .003, 'Jacket', 'tankband', ring=True, nu=8, nv=30))
    S.append(lathe((0, 1.348, -.262), (0, 1, 0), [(0, .010), (.012, .010), (.012, .026), (.022, .026), (.022, .008), (.034, .008), (.034, .001)], 'Jacket', 'valve', nu=14))
    S.append(lathe((-.062, 1.318, -.300), (-.4, .35, -.85), [(0, .012), (.014, .012), (.014, .029), (.026, .029), (.028, .024), (.028, .001)], 'Jacket', 'gauge', nu=20, data=dict(ts=1.4)))
    S.append(tube(polyline([(.02, 1.36, -.262), (.10, 1.44, -.262), (.215, 1.43, -.17), (.235, 1.30, -.06), (.215, 1.19, .06), (.13, 1.12, .175)], 3), A=.0125, nu=10, nv=40, tag='hose', part='Jacket'))
    wa, wb = V3(-.155, 1.02, -.252), V3(-.262, 1.70, -.275); wd = nrm3(wb - wa)
    S.append(tube(line_center(wa, wb), A=.0095, ref=(0, 0, 1), nu=10, nv=6, tag='wand', part='Jacket'))
    S.append(tube(polyline([wb, wb + wd * .03, wb + wd * .045 + V3(.09, .02, 0), wb + wd * .11 + V3(.095, .02, 0), wb + wd * .118 + V3(.02, .01, 0)], 1), A=.0055, ref=(0, 0, 1), nu=6, nv=16, tag='wand', part='Jacket', data=dict(k=1)))
    rc = wb + wd * .118; S.append(lathe(rc - V3(-.026, .0, 0) - V3(.118, -.012, 0), (1, -.10, 0), [(0, .002), (0, .026), (.004, .031), (.150, .031), (.154, .026), (.154, .002)], 'Jacket', 'roller', nu=18, nv=12))
    # cans across the chest
    for k, (nm, cc) in enumerate(CANS):
        x = (k - 2.5) * .0665; y = 1.262 - .030 * (k - 2.5) * .55; z = .213 - .62 * x * x * 1.6 + .012; ax = nrm3(V3(-.10 - .02 * k + .05, 1, -.10)); b = V3(x, y - .06, z)
        S.append(lathe(b, ax, [(0, .002), (0, .025), (.003, .0285), (.100, .0285), (.103, .0300), (.106, .0285), (.116, .021), (.120, .0165), (.120, .002)], 'ChestPlate', 'can', nu=18, nv=18, data=dict(k=k, ts=1.15)))
        S.append(lathe(b + ax * .121, ax, [(0, .002), (0, .0185), (.028, .0175), (.031, .014), (.031, .002)] if k not in (1, 4) else [(0, .006), (.004, .006), (.004, .0085), (.016, .0085), (.018, .006), (.018, .001)], 'ChestPlate', 'cap', nu=14, nv=8, data=dict(k=k)))
    for y0, tg in ((1.232, 'rack'), (1.292, 'rack')):
        zf = lambda x: .213 - .99 * x * x + .043
        S.append(strap([V3(x, y0 - .030 * (x / .0665) * .55, zf(x)) for x in np.linspace(-.205, .205, 13)], lambda P: np.stack([P[..., 0] * 2, 0 * P[..., 0], 0 * P[..., 0] + 1], -1), .011, .003, 'ChestPlate', tg, nv=30, nu=8, smooth_iter=1))
    S.append(strap([V3(x, 1.262 - .030 * (x / .0665) * .55, .213 - .99 * x * x - .020) for x in np.linspace(-.215, .215, 9)], lambda P: np.stack([P[..., 0] * 2, 0 * P[..., 0], 0 * P[..., 0] + 1], -1), .044, .006, 'ChestPlate', 'rackback', nv=20, nu=8, smooth_iter=1))
    # hips and rag
    hip = Loft([.76, .80, .86, .93, .975], [.07, .14, .176, .180, .176], [.08, .110, .120, .120, .116], [.09, .125, .132, .130, .124], 2.4, -.004)
    S.append(hip.sweep('Belt', 'trouser', cap=(.02, .01), capfrac=(.12, .06), nu=44, nv=18, mod=lambda th, q: .005 * fold(th, .76 + .2 * q, 8, 1.4, 15)))
    S.append(strap(lambda t: hip.surf(2 * PI * t, .925 + 0 * t, .008), radial, .022, .005, 'Belt', 'belt', ring=True, nu=8, nv=48))
    for sd, k in ((1, 0), (-1, 1)): S.append(box(hip.surf(.12 if sd > 0 else PI - .12, .868, .036), (.052, .125, .100), rot((0, 1, 0), 6 * sd), 'Belt', 'pouch', ex=5, nu=18, nv=10, data=dict(k=k)))
    S.append(Sheet(lambda s, t: np.stack([-.118 - .075 * s + .02 * t, .925 - .34 * t, .118 - .075 * s + .035 * t], -1), .003, 'Belt', 'rag', t1=ragged(7, .28, 3, .1), s1=lambda v: 1 - .3 * v, relief=lambda s, t: .012 * t * (pleat(s, t, 3, 2) - .5), nu=12, nv=14, flip=1))
    # arms
    R.append(limb('RUpperArm', [.068, .072, .068, .062], folds=lambda th, y, q: .007 * fold(th, y, 8, 1.4, 1)))
    R.append(limb('RForearm', [.066, .068, .056, .046], folds=lambda th, y, q: .006 * fold(th, y, 9, 1.4, 2)))
    R.append(limb_wrap('RForearm', lambda t: .060 - .006 * t, 0, 2 * PI, -.02, .42, 'cuff', h=.004, nu=26, nv=10, pv=6, flip=1))
    for y in (.08, .30): R.append(strap(lambda t, y=y: np.stack([.0635 * np.cos(2 * PI * A_(t)), 0 * A_(t) + y * .21, .0635 * np.sin(2 * PI * A_(t))], -1), radial, .007, .003, 'RForearm', 'strap', ring=True, nu=8, nv=24))
    # legs: sagging painter's trousers over huge boots
    R.append(limb('RThigh', [.096, .102, .098, .086], Bk=[.102, .104, .098, .086], folds=lambda th, y, q: .010 * fold(th, y, 5.5, 1.5, 4) * (.45 + .55 * q), nu=32, nv=26))
    R.append(box(V3(.098, .02, .004), (.046, .150, .130), rot((0, 0, 1), 2), 'RThigh', 'pocket', ex=5, nu=18, nv=10, side=1))
    R.append(limb('RShin', [.084, .094, .100, .098], Bk=[.086, .100, .104, .100], folds=lambda th, y, q: .012 * fold(th, y, 6, 1.0, 6) * (.4 + .6 * q), nu=32, nv=26))
    R.append(limb_wrap('RShin', .098, PI * .16, PI * .84, -.42, -.02, 'kneepatch', h=.004, nu=16, nv=10, pv=5, flip=1, dome=lambda s, v: .010 * np.sin(PI * v)))
    R += boot(1.55, 1.55, .175, .012, .062, sole=.026, welt=1.05)
    o = V3(.13, .08, .03)
    for y, z in ((.062, .040), (.115, -.020)):
        R.append(strap(lambda t, y=y, z=z: o + np.stack([.0985 * np.cos(2 * PI * A_(t)), y + .016 * np.sin(2 * PI * A_(t)), z + (.088 if z > 0 else .100) * np.sin(2 * PI * A_(t)) - .010], -1), lambda P, z=z: (P - o - V3(0, 0, z)) * [1, 0, 1], .013, .005, 'RBoot', 'strap', ring=True, nu=8, nv=26, data=dict(k=8)))
    S += mirrored(R)
    # head: rubber face, tall hood
    S.append(H.sweep('AvatarHead', 'rubber', cap=(0, .016), capfrac=(.03, .18), nu=40, nv=34, data=dict(ts=1.3)))
    # hood: a deep, slouched cowl. Broad and round over the head, then a heavy tail that folds back and hangs to one side
    ys = polyline([(0, 1.452, -.030), (0, 1.60, -.018), (0, 1.73, -.020), (.004, 1.830, -.036), (.020, 1.915, -.078), (.048, 1.955, -.150), (.078, 1.915, -.222), (.094, 1.830, -.256), (.098, 1.755, -.262)], 3)
    kn = [0, .07, .16, .26, .385, .50, .60, .72, .86, 1]
    rx = interp(kn, [.206, .182, .166, .160, .150, .134, .114, .092, .068, .020]); rz = interp(kn, [.168, .152, .152, .162, .156, .136, .112, .086, .058, .016])
    op = lambda t: .98 * (1 - smooth(.255, .365, t)) * (.84 + .16 * smooth(0, .12, t)) + .012; fr = K.curve_frame(ys, (0, 0, 1.))
    def hood(s, t):
        t = np.clip(A_(t, float), 0, 1); a = op(t) + (2 * PI - 2 * op(t)) * s; Tn, _, _ = fr(t); ex = nrm3(np.cross(Tn, np.cross([1., 0, 0], Tn))); ez = np.cross(ex, Tn); lip = (.024 + .030 * np.exp(-((t - .33) / .07) ** 2)) * np.exp(-((s * (1 - s) * 4) / .12) ** 2) * (1 - smooth(.25, .40, t))
        return ys(t) + ex * ((rx(t) + lip * .5) * np.sin(a))[..., None] + ez * ((rz(t) + lip) * np.cos(a))[..., None]
    S.append(Sheet(hood, .006, 'AvatarHead', 'hood', nu=48, nv=54, data=dict(two=True, ts=1.15), pu=20, relief=lambda s, t: .0095 * fold(2 * PI * s, 1.1 * t, 4.5, 2.4, 14) * smooth(0, .12, t)))
    # mask: brow plate, lenses, snout, two big canisters
    S.append(H.wrap(PI / 2 + 1.05, PI / 2 - 1.05, 1.765, 1.535, .010, 'AvatarHead', 'maskplate', h=.006, nu=40, nv=26, flip=1, pv=10, data=dict(ts=1.8), dome=lambda s, v: .030 * np.exp(-((s - .5) / .15) ** 2 - ((v - .72) / .26) ** 2)))
    for sd in (-1, 1):
        d = nrm3(V3(sd * .30, .03, 1)); c = V3(sd * .050, 1.695, .112)
        S.append(lathe(c - d * .012, d, [(0, .036), (.012, .047), (.024, .049), (.030, .047), (.031, .041), (.026, .038)], 'AvatarHead', 'lensring', nu=28, nv=14, side=sd, data=dict(ts=1.5)))
        S.append(Sweep(line_center(c + d * .012, c + d * .012), K.axis_frame(d, [1, 0, 0]), const(.039), const(.039), cap=(.006, .010), capfrac=(.14, .86), nu=26, nv=12, tag='lens', part='AvatarHead', side=sd, data=dict(ts=2.)))
        d = nrm3(V3(sd * .84, -.36, .46)); c = V3(sd * .088, 1.584, .112)
        S.append(lathe(c, d, [(-.012, .030), (.018, .032), (.020, .052), (.026, .063), (.092, .063), (.099, .059), (.101, .052), (.094, .048), (.094, .001)], 'AvatarHead', 'filter', nu=30, nv=26, side=sd, data=dict(ts=1.5)))
    S.append(lathe((0, 1.592, .150), (0, -.22, 1), [(-.02, .034), (.012, .034), (.016, .030), (.030, .028), (.032, .020), (.026, .018), (.026, .001)], 'AvatarHead', 'valve', nu=22, data=dict(ts=1.4)))
    for sd in (-1, 1):          # drawcords with brass tips
        L = .205 if sd > 0 else .150; c0 = V3(sd * .088, 1.500, .128); S.append(tube(polyline([c0, c0 + V3(sd * .010, -.035, .030), c0 + V3(sd * .004, -L * .6, .052), c0 + V3(sd * .014, -L, .058)], 2), A=.0048, ref=(0, 0, 1), nu=6, nv=14, tag='cord', part='Jacket', data=dict(k=sd)))
        S.append(lathe(c0 + V3(sd * .014, -L + .004, .058), (sd * .1, -1, .05), [(0, .002), (0, .0078), (.030, .0062), (.030, .001)], 'Jacket', 'cordtip', nu=8))
    return S

LIGHT = dict(k=.58)
ENERGY = 2.6
GLOVE = ((.045, .040, .055), (.22, .12, .50), (.62, .92, .02))
CAN = {'acid': ACID, 'org': ORG, 'uv': col('#7A3BFF'), 'bone': BONE}


def spray(c, d, w, colr, seed=0, k=1.):
    """aerosol line: solid core, speckled haze"""
    core = smooth(w, w * .55, d + .003 * (c.n(80, 2, seed) - .5)); haze = np.exp(-(d / (w * 2.2)) ** 2) * smooth(.35, .75, c.n(420, 2, seed + 1) + .25 * np.exp(-(d / w) ** 2)); m = np.clip(core + haze * .8, 0, 1) * k; c.put(m, A_(colr) * (.88 + .2 * c.n(30, 2, seed + 2)[..., None]), 0, .35); return m


def soak(c, seed, k=1., run=1.):
    splat(c, ORG, seed + 3, .665 / k, 5.5, .55, run=run); splat(c, ACID, seed + 1, .640 / k, 5., .6, emis=.10, run=run); splat(c, col('#D9D2C0'), seed + 7, .72 / k, 8, .4, run=.5)


def paint(c):
    t, k = c.tag, c.data.get('k', 0)
    if t == 'poncho':
        cloth(c, UV * .66, sm=.2, stain=.5, fade=.9); th = 2 * PI * c.S - PI / 2; v = c.T; R3 = np.stack([np.cos(th) * 9, v * .7, np.sin(th) * 9], -1)
        pour = smooth(.60, .612, fbm(R3 + 3, 3, 9) * .62 + .52 * np.exp(-(v / .30) ** 2)); c.put(pour, ACID * .96, 0, .60, h=.0007); c.emis += ACID * (pour * .08)[..., None]       # poured over the shoulders
        splat(c, ORG, 7, .735, 5.5, .55); splat(c, col('#D9D2C0'), 11, .775, 8, .4, run=.5)
        for y0, w, cc, sd in ((.70, .0075, ORG, 1), (.755, .005, ACID, 5)): spray(c, np.abs(v - y0 - .035 * np.sin(th * 5 + sd) - .022 * np.sin(th * 11 + sd)) * .62 + 9 * ((np.abs(c.x) < .17) * (c.z > .05)), w, cc, sd, .95)
        gx, gy = c.x + .012, 1.022 - c.y; bk = 9 * (c.z < .05); gr = np.hypot(gx, gy * 1.04) + bk; R = .098      # sprayed grin with crossed eyes, stencilled flat from the front
        spray(c, np.abs(gr - R - .005 * np.sin(np.arctan2(gy, gx) * 3)), .0100, ORG, 9, 1)
        for ex_ in (-.038, .038):
            for k_ in (-1, 1): spray(c, np.abs((gx - ex_) * .7 + k_ * (gy + .030) * .7) + bk + 9 * (np.hypot(gx - ex_, gy + .030) > .024), .0072, ORG, 12, 1)
        spray(c, np.abs(np.hypot(gx, gy * 1.1 + .010) - .062) + bk + 9 * (gy < .014), .0088, ORG, 14, 1)
        ds = np.mod(c.S + .5, 1) - .5; d = np.hypot(ds * 1.15, (v - .30) * .62)
        for q in (1, .55): spray(c, np.abs(d - .07 * q), .0062, ORG, 9, 1)
        hem = smooth(.80, 1.0, c.v01 + .22 * (c.n(12, 3, 9) - .5)); c.put(hem * .85, V3(.030, .020, .055), 0, .5); dr = smooth(.60, .615, fbm(np.stack([np.cos(th) * 9, v * .8, np.sin(th) * 9], -1), 3, 21) * .70 + .40 * (v - .5)); c.put(dr, ACID, 0, .62, h=.0006); c.emis += ACID * (dr * .10)[..., None]
        seam(c, (c.v01 - .955) * c.s.metric_dims[1], stitch=(.75, .70, .6), along=c.uu); fray(c, .4); grime(c, .4)
    elif t in ('cowl', 'hood'):
        inn = (~c.front) if t == 'hood' else c.ones * 0; cloth(c, UV * (.72 if t == 'hood' else .5), sm=.2, stain=.45, fade=.9)
        if t == 'hood':
            d = np.minimum(c.s01, 1 - c.s01) * c.s.metric_dims[0] * .5; T_ = c.T; dr = smooth(.60, .612, fbm(np.stack([np.cos(2 * PI * c.S) * 5, T_ * 1.3, np.sin(2 * PI * c.S) * 5], -1), 3, 5) * .8 + .20 * np.exp(-((T_ - .50) / .14) ** 2)); c.put(dr, ACID, 0, .6, h=.0007); c.emis += ACID * (dr * .12)[..., None]
            splat(c, ORG, 14, .74, 5.5, .55, run=.6); spray(c, np.abs(d - .022), .0070, ORG, 3); seam(c, d - .010, stitch=(.8, .76, .66)); seam(c, (np.abs(c.S - .5) - .0) * .8, stitch=(.75, .7, .6)); c.put(smooth(.86, .90, T_ + .05 * (c.n(20, 3, 4) - .5)), ACID * .9, 0, .5); c.put(inn, V3(.040, .030, .075), 0, .15)
        grime(c, .4)
    elif t == 'cord': cloth(c, BONE * .9, sm=.2); c.height += .001 * ridge(c.vv / .006 + c.u * 2); c.put(smooth(.6, .7, c.v), ACID * .9, 0, .5)
    elif t == 'cordtip': metal(c, BRASS, sm=.66)
    elif t == 'shirt': cloth(c, V3(.05, .045, .06))
    elif t in ('rubber', 'maskplate', 'hose', 'belt', 'strap', 'tankband', 'rack', 'rackback'):
        n = c.n(30, 4, 2); c.put(c.ones, V3(.052, .050, .060)[None, None] * (.75 + .5 * n[..., None]), 0, .46); c.put(smooth(8, 60, c.edge) * smooth(.4, .6, n) * .6, V3(.20, .19, .22), 0, .3)
        if t == 'hose': c.height += .0030 * ridge(c.vv / .011); c.albedo *= (.55 + .55 * ridge(c.vv / .011))[..., None]
        if t == 'maskplate': x, y = sheet_uv(c); seam(c, border(c) - .008, deep=.002); [seam(c, np.abs(x) - q, deep=.0012) for q in (.022,)]; splat(c, ACID, 6, .70, 10, emis=.1); c.put(smooth(.0095, .0075, border(c)) * .6, V3(.16, .15, .19))
        if t in ('strap', 'rack', 'belt', 'tankband'): w = c.s.metric_dims[0] / 2; q = np.hypot(np.mod(c.vv, .030) - .015, np.mod(c.uu, w) - w / 2); c.put(q < .0036, BRASS if t != 'tankband' else STEEL, 1, .62, h=.001); splat(c, ORG if t == 'strap' else ACID, 5, .69, 12)
        grime(c, .4)
    elif t == 'tank':
        painted(c, ORG * .92, chips=.6, seed=2, streak=.6, primer=V3(.6, .55, .45)); y = c.y; b = np.abs(y - 1.15) < .030; c.put(b * (c.metal < .3), V3(.05, .045, .06), 0, .4); f = stripes(c.uu + y * 1.0, .040, .5) * b; c.put(f * (c.metal < .3), BONE); dr = smooth(.56, .575, fbm(np.stack([c.x * 40, y * 3, c.z * 40], -1), 3, 5) + 1.1 * (y - 1.22)); c.put(dr, ACID, 0, .65, h=.0008); c.emis += ACID * (dr * .12)[..., None]; [seam(c, y - q, deep=.0015) for q in (1.015, 1.285)]; grime(c, .5)
    elif t == 'gauge':
        metal(c, BRASS, sm=.66); f = c.v > .80; d = nrm3(V3(-.4, .35, -.85)); p = c.P - V3(-.062, 1.318, -.300); r = np.linalg.norm(p - (p @ d)[..., None] * d, axis=-1); a = np.arctan2(p[..., 1], p[..., 0]); c.put(f, V3(.05, .08, .02), 0, .8); m = f * (r > .012) * (r < .020) * (a > -.4); c.put(m, ACID); c.emis += ACID * (m * .9 + f * .18)[..., None]; c.put(f * (np.abs(np.sin(a - 1.1)) * r < .0018) * (r < .018), ORG)
    elif t in ('wand', 'valve'): metal(c, STEEL if t == 'wand' else V3(.20, .19, .22), sm=.6, rust=.3); (splat(c, UV * 1.5, 4, .60, 14) if t == 'wand' else c.put(np.abs(np.mod(c.u * 8, 1) - .5) * smooth(.75, .8, c.v) > .30, V3(.02, .02, .02), 0, .2, h=-.002))
    elif t == 'roller': cloth(c, col('#7A3BFF') * .8, sm=.4, stain=.2); c.put(smooth(.5, .52, c.n(V3(30, 60, 60), 3, 3)), UV * 1.3, 0, .62, h=.0006); c.height += .002 * c.n(200, 2, 5)
    elif t == 'can':
        nm = CANS[k][0]; cc = CAN[nm]; v = c.v; al = V3(.62, .63, .66); metal(c, al, sm=.74, rust=.08); lab = smooth(.225, .235, v) * smooth(.60, .59, v); body = lab; painted(c, cc * .95, body, chips=.42, seed=3 + k, under=al, primer=al * .8, streak=.2, sm=.55); w = c.u * 2 * PI
        blk = body * (np.abs(v - .30 - .02 * np.sin(w * 2 + k)) < .035); c.put(blk, V3(.05, .04, .06), 0, .5); z = body * (np.abs((v - .47) * 1.6 - .05 * np.sin(w * 3 + k)) < .022); c.put(z, V3(.92, .90, .84), 0, .5); dr = smooth(.60, .615, fbm(np.stack([np.cos(w) * 2, v * 2.5, np.sin(w) * 2 + k], -1), 3, k) + .45 * (v - .62)); c.put(dr, cc, 0, .7, h=.0005); grime(c, .4)
    elif t == 'cap': cc = CAN[CANS[k][0]]; n = c.n(60, 3, k); c.put(c.ones, cc * (.75 + .35 * n[..., None]), 0, .5); c.emis += cc * .10
    elif t == 'filter':
        painted(c, ACID * .86, chips=.55, seed=4, primer=V3(.2, .22, .1), under=GUN * 1.3, streak=.4, sm=.5); v = c.v; c.put(smooth(.20, .17, v), V3(.05, .05, .06), 0, .4); b = (np.abs(v - .47) < .055); c.put(b * (c.metal < .3), V3(.05, .045, .06)); c.height += .0012 * ridge(v * 24) * (np.abs(v - .47) > .06) * (v > .28) * (v < .68); f = v > .80; sd = c.side; d = nrm3(V3(sd * .84, -.36, .46)); e1 = nrm3(np.cross([0, 1., 0], d)); e2 = np.cross(d, e1); p = c.P - V3(sd * .088, 1.584, .112); a, b2 = p @ e1, p @ e2
        c.put(f, V3(.10, .10, .115), .7, .5); q = np.hypot(np.mod(a, .0125) - .00625, np.mod(b2, .0125) - .00625); c.put(f * (q < .0036), V3(.008, .006, .012), 0, .1, h=-.003); splat(c, ORG, 5, .70, 12); grime(c, .35)
    elif t == 'lensring': painted(c, V3(.10, .095, .12), chips=.6, seed=5, sm=.55); rr = np.abs(np.mod(c.u * 6, 1) - .5) < .07; c.put(rr * smooth(.3, .35, c.v) * smooth(.62, .58, c.v), BRASS, 1, .66); c.put(smooth(.88, .93, c.v), V3(.25, .10, .7)); c.emis += V3(.45, .16, 1) * (smooth(.86, .96, c.v) * .5)[..., None]
    elif t == 'lens':
        sd = c.side; d = nrm3(V3(sd * .30, .03, 1)); p = c.P - V3(sd * .050, 1.695, .112); e1 = nrm3(np.cross([0, 1., 0], d)); a, b = p @ e1, p[..., 1]; r = np.hypot(a, b) / .039; I = .30 + .55 * np.exp(-((r - .62) / .20) ** 2) + .25 * smooth(.2, -.9, b / .039); c.put(c.ones, V3(.16, .05, .42), 0, .92); c.emis[:] = np.clip(mixc(c, V3(.30, .06, .95), V3(.82, .55, 1.), np.clip(I * 1.1 - .2, 0, 1)) * I[..., None], 0, 1); gl = np.exp(-(((a - .012) / .009) ** 2 + ((b - .015) / .006) ** 2)); c.emis += V3(1, 1, 1) * (gl * .7)[..., None]; dr = smooth(.60, .61, fbm(np.stack([a * 90, b * 9, 0 * a + sd], -1), 2, 7) + .25 * (b / .039)); c.put(dr, ACID * .9, 0, .6); c.emis *= (1 - .85 * dr)[..., None]
    elif t in ('trouser', 'thigh', 'shin', 'pocket', 'pouch', 'rag', 'upperarm', 'forearm'):
        base = V3(.36, .33, .29) if t in ('trouser', 'thigh', 'shin', 'pocket') else V3(.085, .075, .105) if t in ('upperarm', 'forearm') else V3(.20, .17, .13) if t == 'pouch' else ORG * .8
        cloth(c, base, sm=.16, stain=.7); a = np.arctan2(c.z, c.x * (c.side or 1))
        if t in ('thigh', 'shin'): seam(c, a * .09, stitch=(.62, .58, .5)); soak(c, 21 + (t == 'shin'), .98 if t == 'thigh' else 1.04)
        elif t in ('pocket', 'pouch'): seam(c, c.y - (.05 if t == 'pocket' else .895), stitch=(.6, .56, .46), along=c.uu, deep=.003); soak(c, 31, .98)
        elif t == 'rag': fray(c); splat(c, UV, 4, .58, 9)
        elif t != 'trouser': splat(c, UV * 1.3, 6, .60, 8); splat(c, ACID, 8, .67, 9, emis=.1); splat(c, ORG, 18, .68, 9)
        grime(c, .55, low=.6)
    elif t in ('cuff', 'kneepatch'): leather(c, ORG * .78 if t == 'kneepatch' else ACID * .72, sm=.42, worn=V3(.9, .8, .6)); d = border(c); seam(c, d - .006, stitch=(.08, .06, .1)); splat(c, UV, 3, .64, 10); grime(c, .5, low=.3)
    elif t.startswith('boot'):
        leather(c, V3(.055, .048, .062), sm=.5, wear=1., worn=V3(.24, .22, .26))
        if t == 'boot_sole': c.put(c.ones, V3(.30, .28, .25) * (.7 + .5 * c.n(40, 3, 1)[..., None]), 0, .2); c.height += .004 * stripes(c.z, .026); c.put(smooth(.026, .029, c.y), UV * 1.1, 0, .5)
        dip = smooth(.110, .104, c.y + .022 * (c.n(V3(26, 3, 26), 2, 3) - .5) * 2); c.put(dip * (t != 'boot_sole'), ACID * .95, 0, .62, h=.0008); c.emis += ACID * (dip * (t != 'boot_sole') * .12)[..., None]; splat(c, ORG, 9, .63, 9); splat(c, UV * 1.4, 14, .66, 9); grime(c, .45, low=.9)
    else: cloth(c, UV * .5)
