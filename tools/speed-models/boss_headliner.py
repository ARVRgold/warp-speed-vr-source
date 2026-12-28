"""THE HEADLINER: porcelain skull under a smashed mirror ball, a halo of stage lamps, stiff panel cape, magenta heart."""
from boss_base import *

MAG = V3(1., .05, .52); BLK = V3(.028, .026, .032); PORC = V3(.87, .84, .78); WARM = V3(1., .74, .36)
T = Loft([.86, .93, 1.02, 1.12, 1.22, 1.32, 1.40, 1.46, 1.50], [.148, .148, .134, .140, .166, .186, .188, .164, .104], [.096, .098, .092, .104, .124, .130, .116, .090, .068],
         [.100, .104, .096, .104, .118, .124, .118, .100, .078], 2.4, -.004)
H = Loft([1.445, 1.52, 1.55, 1.59, 1.65, 1.71, 1.77, 1.82, 1.850], [.046, .048, .062, .084, .106, .114, .108, .086, .058], [.046, .048, .078, .106, .116, .118, .108, .084, .052],
         [.048, .050, .066, .098, .124, .132, .124, .098, .064], 2.05, -.008)
HC = V3(0, 1.715, -.095); HR = .305           # halo centre and radius
BC, BR = V3(0, 1.765, -.012), .142            # mirror ball


def build():
    S = []; R = []
    S.append(T.sweep('Jacket', 'bodice', mod=lambda th, q: .0025 * fold(th, .86 + .64 * q, 9, 1., 1), nu=48, nv=34))
    # gold rib cage opening round the heart
    for k in range(5):
        y = 1.395 - .062 * k; w = (.60, .40, .36, .44, .62)[k]
        for sd in (-1, 1):
            th = np.linspace(PI / 2 - sd * w, PI / 2 - sd * (2.0 - .06 * k), 9); yy = y - .052 * np.linspace(0, 1, 9) ** 1.4 * (1 if k < 4 else .6)
            S.append(tube(polyline(T.surf(th, yy, .010), 1), A=interp([0, .1, .6, 1], [.012, .0175, .0145, .008]), Bp=interp([0, .3, 1], [.015, .013, .006]), ref=lambda t: V3(0, 1, 0), nu=10, nv=22, tag='rib', part='Jacket', side=sd, data=dict(k=k)))
    S.append(strap([T.surf(PI / 2, y, .012 + (.0 if y > 1.2 else .004)) for y in (1.225, 1.16, 1.09, 1.02, .96)], radial, .015, .008, 'Jacket', 'sternum', nv=18))
    HT = V3(0, 1.318, .136)
    S.append(Sweep(line_center(HT, HT), K.axis_frame([0, 1, 0], [1, 0, 0]), const(.050), const(.034), Bn=const(.02), cap=(.062, .046), capfrac=(.55, .45), ex=const(2.), nu=9, nv=7, tag='heart', part='ChestPlate', data=dict(ts=2., crease=12)))
    for k in range(4):
        a = PI / 4 + PI / 2 * k; p = [HT + V3(.066 * np.cos(a), .070 * np.sin(a), -.016), HT + V3(.052 * np.cos(a), .056 * np.sin(a), .016), HT + V3(.030 * np.cos(a), .036 * np.sin(a), .032)]
        S.append(tube(polyline(p, 2), A=interp([0, 1], [.0070, .0022]), nu=6, nv=8, ref=(0, 0, 1), tag='claw', part='ChestPlate', data=dict(k=k)))
    for sd in (-1, 1): S.append(T.wrap(PI / 2 - sd * .14, PI / 2 - sd * 1.02, 1.108, .905, .010, 'Jacket', 'cummer', h=.004, flip=sd, nu=18, nv=16, side=sd, pv=8, dome=lambda s, v: .004 * np.abs(np.sin(3 * PI * v)), s1=lambda v: 1 - .25 * v))
    # stiff collar and the panelled cape: upper panels ride the chest, lower ones the belt
    def cpan(th, wid, y0, y1, r0, r1, zc, crest, tip=.0, sx=1.):
        """panel standing or hanging at angle th (0 = +x, -pi/2 = back)"""
        d = V3(np.cos(th), 0, np.sin(th)); a = V3(-np.sin(th), 0, np.cos(th))
        def mid(s, t):
            t = np.clip(A_(t, float), -.05, 1.05); q = (A_(s, float) - .5) * 2; rx = r0[0] + (r1[0] - r0[0]) * np.maximum(t, 0) ** crest; rz = r0[1] + (r1[1] - r0[1]) * np.maximum(t, 0) ** crest; w = (wid[0] + (wid[1] - wid[0]) * t) * q
            y = y0 + (y1 - y0) * t - tip * q * q * smooth(.4, 1., t) * (1 if y1 > y0 else -1)
            rr = np.stack([d[0] * rx, 0 * rx, d[2] * rz], -1)
            return rr + a * w[..., None] + np.stack([0 * y, y, zc + 0 * y], -1) - d * (.10 * w * w / max(wid))[..., None]
        return mid
    for k, th in enumerate((-.30, -.72, -1.14)):
        R.append(Sheet(cpan(th, (.040, .062), 1.478, (1.628, 1.665, 1.655)[k], (.118, .100), (.300 - .03 * k, .235), -.012, 1.3, .035), .0050, 'Jacket', 'collar', nu=14, nv=16, flip=-1, side=1, pu=14, pv=20, data=dict(k=k, two=True, ts=1.1)))
    R.append(Sheet(cpan(.16, (.036, .050), 1.470, 1.560, (.124, .10), (.262, .20), -.004, 1.2, .030), .0050, 'Jacket', 'collar', nu=14, nv=12, flip=-1, side=1, pu=14, pv=20, data=dict(k=3, two=True, ts=1.1)))
    ang = (-.18, -.52, -.86, -1.20, -1.52)
    for k, th in enumerate(ang):
        o = .007 * (k % 2)
        R.append(Sheet(cpan(th, (.058, .070), 1.492, .955, (.150 + o, .120 + o), (.262 + o, .205 + o), -.016, .75), .0048, 'Jacket', 'cape', nu=14, nv=22, flip=1, side=1, pu=14, pv=30, dome=lambda s, v: .006 * np.exp(-((s - .5) / .06) ** 2), data=dict(k=k, two=True)))
        yb = (.330, .270, .215, .190, .185)[k]
        R.append(Sheet(cpan(th, (.066, .088), .985, yb, (.252 + o, .196 + o), (.372 + o, .318 + o), -.016, 1.0, -.045), .0048, 'Belt', 'cape', nu=14, nv=22, flip=1, side=1, pu=14, pv=30, dome=lambda s, v: .006 * np.exp(-((s - .5) / .06) ** 2), data=dict(k=k + 5, two=True)))
    ep = lambda s, t: np.stack([.120 + .150 * t, 1.492 - .020 * t - .045 * t ** 3 + .030 * np.cos((s - .5) * PI) * (1 - .3 * t), (s - .5) * (.200 - .02 * t) - .006], -1)
    R.append(Sheet(ep, .008, 'Jacket', 'epaulet', nu=22, nv=16, flip=1, side=1, pv=8, relief=lambda s, t: .014 * np.cos((s - .5) * PI)))
    # hips
    hip = Loft([.76, .80, .86, .93, .975], [.055, .116, .146, .150, .144], [.066, .084, .096, .100, .096], [.074, .096, .106, .108, .102], 2.3, -.004)
    S.append(hip.sweep('Belt', 'hips', cap=(.02, .01), capfrac=(.12, .06), nu=40, nv=16))
    S.append(strap(lambda t: hip.surf(2 * PI * t, .940 - .012 * np.sin(2 * PI * t), .008), radial, .020, .006, 'Belt', 'belt', ring=True, nu=10, nv=48))
    S.append(lathe(hip.surf(PI / 2, .928, .012), (0, 0, 1), [(0, .001), (0, .036), (.008, .036), (.014, .028), (.018, .026), (.018, .001)], 'Belt', 'buckle', nu=24, data=dict(ts=1.3)))
    for k, (th, L) in enumerate(((PI / 2, .30), (PI / 2 - .55, .22), (PI / 2 + .55, .22))):
        p = hip.surf(th, .915, .014); ax = nrm3(p * [1, 0, 1]); a = np.cross(ax, V3(0, 1, 0))
        S.append(Sheet(lambda s, t, p=p, a=a, ax=ax, L=L: p + a * ((A_(s) - .5) * .088 * (1 + .1 * A_(t)))[..., None] + ax * (.035 * A_(t))[..., None] + V3(0, -1, 0) * (L * A_(t) - .0)[..., None], .0045, 'Belt', 'tasset', t1=lambda s: 1 - .26 * np.abs(2 * s - 1) ** 1.2, nu=14, nv=14, flip=-1, pu=14, pv=30, dome=lambda s, v: .007 * np.exp(-((s - .5) / .07) ** 2), data=dict(k=k)))
    # arms: puffed black sleeves, gold gauntlets
    R.append(limb('RUpperArm', [.066, .068, .056, .048], folds=lambda th, y, q: .005 * fold(th, y, 9, 1.4, 2)))
    for k, y in enumerate((-.06, .14)): R.append(limb_wrap('RUpperArm', .066 - .006 * k, -PI * .6, PI * .6, y, y + .24, 'lame', h=.004, nu=20, nv=8, pv=5, flip=1, data=dict(k=k)))
    R.append(limb('RForearm', [.050, .053, .044, .040], folds=lambda th, y, q: .003 * fold(th, y, 12, 1.2, 4)))
    R.append(limb_wrap('RForearm', lambda t: .066 - .022 * smooth(0, .9, t) + .006 * smooth(.8, 1, t), -PI * .98, PI * .98, -.42, .40, 'gauntlet', h=.004, nu=32, nv=20, pv=10, flip=1, t0=lambda s: .20 * np.abs(2 * s - 1) ** 1.5))
    for k in range(3): R.append(spike(limb_pt('RForearm', .10, -.36 + .16 * k, .060 - .004 * k), limb_dir(.10, -.8), .060 - .012 * k, .0085, 'RForearm', nu=8, tag='thorn'))
    # legs
    R.append(limb('RThigh', [.072, .072, .060, .051], Bk=[.076, .074, .061, .051], folds=lambda th, y, q: .004 * fold(th, y, 8, 1.4, 5)))
    R.append(limb_wrap('RThigh', lambda t: .078 - .016 * t, -PI * .22, PI * 1.02, -.12, .34, 'cuisse', h=.0045, nu=26, nv=14, pv=6, flip=1, dome=lambda s, v: .008 * np.exp(-((s - .5) / .09) ** 2), t0=lambda s: .35 * np.abs(2 * s - 1) ** 1.6))
    R.append(limb('RShin', [.050, .054, .047, .044], Bk=[.052, .066, .052, .045], folds=lambda th, y, q: .004 * fold(th, y, 10, 1.2, 8)))
    R.append(limb_wrap('RShin', lambda t: .066 - .014 * t, -PI * .16, PI * 1.16, -.34, .42, 'greave', h=.0045, nu=30, nv=22, pv=10, flip=1, dome=lambda s, v: .012 * np.exp(-((s - .5) / .07) ** 2), t0=lambda s: .22 * np.abs(2 * s - 1) ** 1.4))
    R.append(Sweep(line_center(V3(0, -.172, -.050), V3(0, -.172, -.050)), K.axis_frame([0, 0, -1], [1, 0, 0]), const(.040), const(.058), ex=const(1.6), cap=(.004, .040), capfrac=(.35, .5), nu=16, nv=10, tag='knee', part='RShin', side=1, data=dict(crease=30)))
    R += boot(.94, .94, .160, .040, .016, sole=.010, heel=.026, bands=((.30, .47, .0085, 'sabaton', 0), (.45, .62, .0070, 'sabaton', 1), (.60, .77, .0055, 'sabaton', 2), (.75, 1., .0040, 'sabaton', 3)))
    S += mirrored(R)
    # head: skull mask, jaw, ball shell, shards
    S.append(H.sweep('AvatarHead', 'inner', cap=(0, .010), capfrac=(.03, .18), nu=36, nv=28, data=dict(ts=.8), mod=lambda th, q: -.034 * np.exp(-((np.mod(th - PI / 2 + PI, 2 * PI) - PI) / .85) ** 4) * smooth(.30, .42, q) * smooth(.88, .78, q)))
    S.append(Sheet(skull, .004, 'AvatarHead', 'skull', s0=lambda v: .30 * smooth(.46, .92, v) ** 1.3, s1=lambda v: 1 - .30 * smooth(.46, .92, v) ** 1.3, nu=64, nv=52, flip=1, pu=18, pv=16, data=dict(ts=2.3)))
    rng = np.random.default_rng(12)
    def ball(s, t):             # s azimuth from behind, t pole -> brim
        a = 2 * PI * s + PI; p = PI * (.045 + .505 * t); return BC + BR * np.stack([np.sin(p) * np.sin(a), np.cos(p), np.sin(p) * np.cos(a)], -1)
    brk = ragged(27, .62, 21); face = lambda s: np.exp(-((s - .5) / .17) ** 4)
    S.append(Sheet(ball, .0055, 'AvatarHead', 'ball', t0=lambda s: .10 + .46 * smooth(.40, .75, .5 + .5 * np.sin(2 * PI * s + 2.35)) * brk(s) + .10 * brk((s * 3) % 1), t1=lambda s: 1. - .20 * face(s), nu=60, nv=22, flip=1, pv=30, data=dict(ts=1.7, two=True)))
    for k in range(11):         # shards bursting out of the break
        a = -2.0 + .40 * k + rng.uniform(-.1, .1); d = nrm3(V3(np.sin(a) * .62 + .16, 1.0 + .1 * (k % 3), np.cos(a) * .42 - .10)); b = BC + d * BR * .80 + V3(np.sin(a), 0, np.cos(a)) * .045; L = (.115, .165, .20, .145, .185, .13, .215, .155, .12, .17, .10)[k]; w = .020 + .010 * rng.random()
        e = nrm3(np.cross(d, V3(np.cos(a * 1.7), .2, np.sin(a * 1.7)))); sk = rng.uniform(-.35, .35)
        S.append(Sheet(lambda s, t, b=b, d=d, e=e, L=L, w=w, sk=sk: b + d * (L * A_(t))[..., None] + e * ((A_(s) - .5) * 2 * w * (1 - .96 * np.clip(A_(t), 0, 1)) + sk * w * A_(t) * 2)[..., None], .0038, 'AvatarHead', 'shard', nu=6, nv=4, pu=8, pv=40, cluster=0., data=dict(k=k, ts=1.4)))
    # halo of lamps on a bent truss
    a0 = np.radians(-14); arcp = lambda t, r=HR, z=0.: HC + np.stack([r * np.cos(a0 + (PI - 2 * a0) * A_(t)), r * np.sin(a0 + (PI - 2 * a0) * A_(t)), 0 * A_(t) + z], -1)
    for r, z, w in ((HR - .020, -.012, .0055), (HR + .012, -.012, .0055)): S.append(tube(lambda t, r=r, z=z: arcp(t, r, z), A=w, ref=(0, 0, 1), nu=6, nv=48, tag='truss', part='AvatarHead'))
    for k in range(20):
        t = (k + .5) / 20; p, q = arcp(t - .018, HR - .020, -.012), arcp(t + .018, HR + .012, -.012); S.append(tube(line_center(p, q) if k % 2 else line_center(arcp(t + .018, HR - .020, -.012), arcp(t - .018, HR + .012, -.012)), A=.0032, ref=(0, 0, 1), nu=5, nv=2, tag='truss', part='AvatarHead', data=dict(k=1)))
    for sd in (-1, 0, 1): S.append(tube(polyline([V3(sd * .06, 1.72 + (.05 if not sd else 0), -.12), V3(sd * .13, 1.76 + (.10 if not sd else .02), -.135), HC + V3(sd * .70, .714 if sd else 1., 0) * (HR - .02)], 2), A=.0062, ref=(0, 0, 1), nu=6, nv=10, tag='truss', part='AvatarHead', data=dict(k=2)))
    for k in range(9):
        t = (k + .5) / 9; c = arcp(t, HR + .006, .0); d = nrm3(V3((c - HC)[0] * -.35, (c - HC)[1] * -.25, 1.)); rr = .0385 if k % 2 == 0 else .032
        S.append(lathe(c - d * .042, d, [(0, .002), (0, .55 * rr), (.012, .80 * rr), (.050, .92 * rr), (.066, rr), (.070, rr), (.070, .88 * rr), (.060, .84 * rr)], 'AvatarHead', 'can', nu=16, nv=14, data=dict(k=k, ts=.9)))
        S.append(Sweep(line_center(c + d * .018, c + d * .018), K.axis_frame(d, [1, 0, 0]), const(.86 * rr), const(.86 * rr), cap=(.003, .010), capfrac=(.12, .88), nu=16, nv=7, tag='bulb', part='AvatarHead', data=dict(k=k, ts=1.4)))
    return S


def skull(s, t):
    """bare-toothed skull front: brow, sunken sockets, nose pit, cheekbones, tooth row, narrow chin."""
    s = A_(s, float); t = A_(t, float); q = (s - .5) * 2; aq = np.abs(q); g = lambda a, b, c, d: np.exp(-((a - b) / c) ** 2 - ((t - d[0]) / d[1]) ** 2)
    off = .012 + .013 * g(aq, .30, .24, (.285, .060)) - .030 * g(aq, .33, .155, (.430, .088)) + .012 * g(aq, .56, .16, (.575, .070)) - .022 * g(aq, 0, .070, (.590, .068)) + .010 * g(q, 0, .045, (.470, .080))
    off = off - .010 * g(aq, .52, .15, (.76, .10)) + .016 * g(q, 0, .30, (.775, .100)) + .010 * g(q, 0, .20, (.985, .085))
    return H.surf(PI / 2 + 1.24 - 2.48 * s, 1.812 - .286 * t, off)

LIGHT = dict(k=.55, hl=1.3)
ENERGY = 3.0
GLOVE = ((.030, .028, .034), (.70, .50, .18), (.95, .05, .50))
G2 = V3(.74, .50, .155)


def gilt(c, m=None, seed=0, wear=.5, sm=.70):
    """beaten gold leaf over black: soft hammering, worn to the ground coat on high edges"""
    m = c.ones if m is None else m; d1, d2, i = cellular(c.P * 95, seed + 3); n = c.n(16, 4, seed + 1, .7); f = c.n(90, 3, seed + 2)
    c.put(m, mixc(c, G2 * .62, V3(.98, .76, .34), np.clip(.15 + .55 * n + .30 * (i - .3), 0, 1)), .85, sm + .1 * (n - .5)); c.height += m * d1 ** 2 * .0010
    w = smooth(.66, .69, c.n(24, 5, seed + 5, 1.) * .8 + .35 * smooth(40, 170, c.edge) * f) * wear; c.put(m * w, V3(.13, .055, .035), .1, .35); c.put(m * smooth(60, 200, c.edge) * .5 * (1 - w), V3(1, .86, .50), .9, .8)


def lacquer(c, m=None, seed=0, tint=None):
    m = c.ones if m is None else m; n = c.n(10, 4, seed, .6); c.put(m, (BLK * 1.1 if tint is None else A_(tint))[None, None] * (.75 + .5 * n[..., None]), 0, .66); s = scratches(c, seed) * .6 + smooth(50, 200, c.edge) * smooth(.4, .6, c.n(50, 3, seed + 3)); c.put(m * s, V3(.26, .24, .25), .1, .5)


def paint(c):
    t, k = c.tag, c.data.get('k', 0); HT = V3(0, 1.318, .136)
    if t in ('bodice', 'hips', 'upperarm', 'forearm', 'thigh', 'shin'):
        n = c.n(80, 2, 1); c.put(c.ones, BLK * (.8 + .5 * n[..., None]), 0, .30); a = np.arctan2(c.z, c.x * (c.side or 1)) if t != 'bodice' else np.arctan2(c.x, c.z); w = a * (.16 if t == 'bodice' else .07)
        p, q = np.mod(w / .036 + .5 * (np.floor(c.y / .036) % 2), 1) - .5, np.mod(c.y / .036, 1) - .5; r = np.hypot(p, q); pet = np.abs(r - .30 - .10 * np.cos(4 * np.arctan2(q, p))) ; m = smooth(.055, .03, pet) * smooth(.30, .55, c.n(12, 3, 4)); c.put(m, G2 * .45, .4, .5, h=.0003)
        if t == 'bodice': d = np.linalg.norm(c.P - HT, axis=-1); c.emis += MAG * (np.exp(-(d / .070) ** 2) * .40 * (c.z > .02))[..., None]; c.albedo += MAG * (np.exp(-(d / .10) ** 2) * .12 * (c.z > .02))[..., None]
        grime(c, .2)
    elif t in ('rib', 'claw', 'sternum', 'buckle', 'epaulet', 'gauntlet', 'knee', 'sabaton', 'thorn', 'greave'):
        gilt(c, seed=k, wear=.55)
        if t == 'rib': g = np.exp(-((np.mod(c.u, 1) - .5) / .03) ** 2) * 0; c.albedo *= (1 - .3 * np.abs(np.sin(c.vv / .02)) ** 12)[..., None]; d = np.linalg.norm(c.P - HT, axis=-1); c.emis += MAG * (np.exp(-(d / .060) ** 2) * .22)[..., None]
        if t == 'sabaton': a = np.abs(np.mod(c.u, .5) - .25); lacquer(c, np.exp(-((c.v - .16) / .05) ** 2), 3); seam(c, (a - .02) * .10, deep=.0012) if k == 3 else None
        if t == 'greave': x, y = sheet_uv(c); d = border(c); v = np.abs(np.mod((y + np.abs(x) * 1.1) / .058, 1) - .5) * .058; m = smooth(.0075, .0062, v) * (d > .012); lacquer(c, m, 3); c.height -= m * .0016; trim(c, d, .0060, V3(.95, .72, .32), .9, .74, .0018); grime(c, .25, low=.6)
        if t == 'sternum': c.height += .003 * ridge(c.vv / .030); c.albedo *= (.45 + .6 * ridge(c.vv / .030))[..., None]
        if t in ('gauntlet', 'epaulet'):
            x, y = sheet_uv(c); d = border(c); ray = np.abs(np.mod(np.arctan2(x, y + .05) * 7 / PI, 1) - .5) * 2; m = smooth(.74, .80, ray) * (d > .010); lacquer(c, m, 3); c.height -= m * .0014; trim(c, d, .006, V3(.95, .72, .32), .9, .74)
            if t == 'gauntlet': [seam(c, (c.v01 - q) * c.s.metric_dims[1], deep=.002) for q in (.30, .82)]
        if t == 'buckle': r = np.hypot(c.x, c.y - .928); c.put(r < .024, MAG * .5, 0, .8); c.emis += MAG * (smooth(.024, .010, r) * .8 * (c.v > .5))[..., None]
        if t == 'knee': a = np.arctan2(c.x, c.y + .172); m = smooth(.55, .65, np.abs(np.mod(a * 10 / (2 * PI), 1) - .5) * 2); lacquer(c, m, 4); c.height -= m * .001
    elif t == 'heart':
        n = c.n(30, 3, 1); q = nrm3(c.N); f = .55 + .45 * np.clip(q @ nrm3(V3(.3, .5, .8)), -1, 1); crk = smooth(.02, .005, np.abs(c.n(26, 3, 5) - .5)); I = np.clip(f * .8 + .25 * n + .35 * crk, 0, 1); c.put(c.ones, V3(.9, .1, .5), 0, .92); c.emis[:] = np.clip(mixc(c, V3(.75, .0, .34), V3(1, .50, .82), smooth(.5, 1., I)) * (.45 + .55 * I)[..., None], 0, 1)
    elif t in ('cape', 'collar', 'tasset', 'cummer'):
        x, y = sheet_uv(c); two = not getattr(c.s, 'fold', False); inn = (~c.front) if two else np.zeros_like(c.front); lacquer(c, None, k); d = np.minimum(c.s01, 1 - c.s01) * c.s.metric_dims[0] * (.5 if two else 1); db = border(c)
        n = c.n(V3(40, 7, 40), 3, 2); c.put(inn, V3(.46, .012, .20) * (.45 + .75 * n[..., None]), 0, .60)
        rays = np.abs(np.mod(x / .024 + .5, 1) - .5) * .024; m = smooth(.0017, .0008, rays) * (db > .009) * (~inn) * smooth(.30, .5, c.n(14, 3, 7)); c.put(m, G2, .85, .66, h=.0006)
        if t == 'cape': ch = np.abs(np.mod((y - np.abs(x) * 1.2) / .11, 1) - .5) * .11; m = smooth(.0022, .0012, ch) * (db > .009) * (~inn); c.put(m, G2 * 1.05, .85, .68, h=.0006)
        if t == 'collar': ry = np.abs(np.mod(x / (.012 + .010 * c.v01) + .5, 1) - .5) * 2; m = smooth(.10, .20, ry) * (db > .004); gilt(c, m * inn, 5, .25); gilt(c, m * ~inn * smooth(.45, .55, ry), 6, .4)
        if t == 'cummer': lacquer(c, None, 3, V3(.14, .012, .065)); c.height += .003 * ridge(c.v01 * 6)
        trim(c, (np.minimum(d, (1 - c.v01) * c.s.metric_dims[1]) if k < 5 else d) if t == 'cape' else db, .0055 if t != 'tasset' else .0065, V3(.88, .63, .24), .9, .72, .0016); rag_ = smooth(.93, 1.0, c.v01 + .05 * (c.n(30, 3, 9) - .5)) * (t == 'cape') * (k > 4); c.put(rag_ * .7, V3(.05, .03, .02), 0, .2); grime(c, .22, low=.5 * (t == 'cape'))
    elif t in ('lame', 'cuisse'):
        x, y = sheet_uv(c); d = border(c); lacquer(c, None, 5); v = np.abs(np.mod((y + np.abs(x) * 1.1) / .044, 1) - .5) * .044; gilt(c, smooth(.0030, .0020, v) * (d > .008) * (t != 'lame'), 3, .5); gilt(c, np.exp(-(x / .0045) ** 4) * (t != 'lame'), 4, .5); trim(c, d, .0055, V3(.92, .68, .28), .9, .72, .0018); grime(c, .25, low=.6)
    elif t == 'belt': gilt(c, seed=6); c.height += .002 * stripes(c.vv, .026, .7); c.albedo *= (.5 + .5 * stripes(c.vv, .026, .8))[..., None]
    elif t.startswith('boot'):
        lacquer(c, None, 4)
        if t == 'boot_sole': gilt(c, None, 5, .8)
        if t == 'boot_shaft': c.put(np.abs(np.mod(c.y, .030) - .015) < .0014, G2, .85, .6, h=.0008)
        grime(c, .3, low=.8)
    elif t == 'inner': c.put(c.ones, V3(.020, .016, .022), 0, .3); d = c.y > 1.76; c.emis += MAG * (d * (.35 + .5 * smooth(.45, .75, c.n(22, 4, 3))))[..., None]
    elif t == 'skull': skull_paint(c)
    elif t == 'ball':
        inn = ~c.front; a = 2 * PI * c.S; p = PI * (.045 + .505 * c.T); rows = p * BR / .0165; ir = np.floor(rows); cols = np.maximum(6, np.round(2 * PI * np.sin((ir + .5) * .0165 / BR) * BR / .0165)); cu = a / (2 * PI) * cols + ir * .37; ic = np.floor(cu); fx, fy = np.abs(cu - ic - .5), np.abs(rows - ir - .5); tile = smooth(.455, .43, np.maximum(fx, fy))
        q = np.stack([ic * 1.17, ir * 2.31, 0 * ic], -1); r1, r2 = fbm(q + .5, 1, 5), fbm(q + 9.5, 1, 8); L = np.clip((r1 - .5) * 2.4 + .5, 0, 1); cc = mixc(c, V3(.10, .11, .15), V3(.93, .95, 1.), L ** 1.5); cc = mixc(c, cc, V3(1., .30, .66), smooth(.68, .74, r2) * .8); cc = mixc(c, cc, V3(1, .78, .40), smooth(.33, .27, r2) * .75)
        cc = cc * (.72 + .5 * smooth(-.5, .5, (cu - ic - .5) + (rows - ir - .5) * .8))[..., None]; gone = smooth(.70, .71, fbm(q * .31 + 4, 2, 3)); c.put(c.ones, V3(.045, .038, .045), .2, .3); m = tile * (1 - gone); c.put(m, cc, 1, .93, h=.0022); ck = smooth(.014, .004, np.abs(c.n(15, 3, 6) - .5)); c.put(ck * m, V3(.02, .02, .03), .4, .4, h=-.001); c.emis += cc * (m * smooth(.80, .95, L) * .28)[..., None]; c.put(inn, V3(.16, .02, .08), .3, .5); c.emis += MAG * (inn * .55)[..., None]
        e = np.minimum(c.v01, 1 - c.v01) * c.s.metric_dims[1]; c.put(smooth(.0045, .003, e) * (c.v01 > .5), G2, .9, .7, h=.001)
    elif t == 'shard':
        x, y = sheet_uv(c); g = c.v01 * .6 + .35 * c.s01 + .15 * np.sin(k * 2.); cc = mixc(c, V3(.20, .22, .30), V3(.96, .98, 1), smooth(.25, .55, np.abs(np.mod(g * 1.7 + k * .37, 1) - .5) * 2)); c.put(c.ones, cc, 1, .94); [c.put(np.abs(x + q * .012 + .2 * (y - .06) * (-1) ** k) < .0009, V3(.03, .03, .04), .5, .4, h=-.001) for q in (-.6, .5)]; e = np.minimum(c.s01, 1 - c.s01); c.emis += MAG * (smooth(.16, .04, e) * .55 + .10)[..., None]
    elif t == 'truss': (gilt(c, None, 3, .7) if k == 2 else painted(c, V3(.055, .05, .055), chips=.62, seed=2, under=G2 * .8, primer=V3(.2, .12, .06)))
    elif t == 'can': painted(c, V3(.045, .042, .048), chips=.55, seed=3 + k, under=STEEL * .7); c.put(np.abs(np.mod(c.v, .09) - .045) < .012 * (c.v < .5), V3(.01, .01, .01), h=-.0015); c.put(smooth(.74, .77, c.v) * smooth(.88, .85, c.v), G2, .9, .7); c.emis += WARM * (smooth(.88, .97, c.v) * .55)[..., None]
    elif t == 'bulb':
        cen = c.P.reshape(-1, 3).mean(0); r = np.hypot(c.x - cen[0], c.y - cen[1]) / .033; I = np.clip(.55 + .5 * np.exp(-(r / .5) ** 2), 0, 1) * (1 - .25 * (np.abs(np.mod(c.x, .008) - .004) < .0007)); broken = k == 6; cc = V3(1, .74, .36); hot = V3(1, .95, .80); c.put(c.ones, V3(.9, .8, .6), 0, .9); c.emis[:] = mixc(c, cc, hot, smooth(.6, 1, I)) * I[..., None] * (.12 if broken else 1)
    else: gilt(c)


def skull_paint(c):
    s, t = c.S, c.T; q = (s - .5) * 2; aq = np.abs(q); n = c.n(9, 4, 3, .8); f = c.n(60, 3, 4); c.put(c.ones, PORC * (.84 + .18 * n + .05 * (f - .5))[..., None], 0, .74)
    c.put(smooth(.5, .75, c.n(6, 4, 8, 1.1)) * .30, V3(.62, .52, .40), 0, .5); c.put(np.exp(-((aq - .56) / .13) ** 2 - ((t - .74) / .13) ** 2) * .55, V3(.36, .27, .25), 0, .5)
    so = np.hypot((aq - .335) / .158, (t - .430) / .095 + .10 * (aq - .33) * 4); m = smooth(1.12, .90, so); c.put(m, V3(.022, .010, .020), 0, .35, h=-.003); c.put(smooth(1.5, 1.05, so) * (1 - m) * .55, V3(.30, .16, .18)); c.emis += (MAG * .9 + V3(0, .35, .35) * smooth(.30, .05, np.hypot((aq - .325) / .158, (t - .437) / .095))[..., None]) * (smooth(.52, .22, np.hypot((aq - .325) / .158, (t - .437) / .095)) + m * .16)[..., None]
    for sg in (-1, 1): ns = np.hypot((q - sg * .042) / (.040 + .12 * np.clip(t - .56, 0, .1)), (t - .595) / .062); c.put(smooth(1.1, .85, ns), V3(.022, .012, .018), 0, .3, h=-.003)
    y0 = .765 - .05 * q ** 2; tm = smooth(.098, .088, np.abs(t - y0)) * smooth(.50, .47, aq); tw = np.abs(np.mod(q * 8.4 + .5, 1) - .5) * 2; up = t < y0; gap = np.clip(smooth(.74, .90, tw) + smooth(.012, .005, np.abs(t - y0 - .004 * np.sin(q * 30))), 0, 1); rt = smooth(.05, .095, np.abs(t - y0)); c.put(tm, V3(.93, .89, .78) * (.80 + .2 * n[..., None]) * (1 - .45 * rt)[..., None], 0, .8, h=.0022); c.put(tm * gap, V3(.035, .018, .022), 0, .3, h=-.0042)
    gold = tm * (1 - gap) * ((np.floor(q * 8.4 + .5) == 2) * up + (np.floor(q * 8.4 + .5) == -1) * ~up); gilt(c, gold, 3, .1, .8); c.put(smooth(.012, .004, np.abs(np.abs(t - y0) - .098)) * (aq < .5) * .6, V3(.25, .15, .14))
    d1, d2, _ = cellular(c.P * V3(17, 15, 17) + .5 * fbm(c.P * 34, 2, 5)[..., None], 9); ck = d2 - d1; w = .020 + .022 * n; k = smooth(w + .012, w, ck) * smooth(.44, .52, c.n(5, 2, 6)) * (1 - m) * (1 - tm); gilt(c, k, 8, 0., .8); c.height += k * .0009; hair = smooth(.012, .004, np.abs(c.n(30, 3, 14) - .5)) * smooth(.5, .65, c.n(8, 2, 15)) * (1 - m); c.put(hair * .7, V3(.25, .18, .16), h=-.0003); trim(c, border(c), .0045, V3(.9, .66, .27), .9, .72)
