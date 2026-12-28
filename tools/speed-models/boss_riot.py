"""RIOT: the biker behind the headlight. Tyre-and-plate shoulders, sunburst of spikes, one round lamp for a face."""
from boss_base import *

RED = col('#8E1424'); BLK = V3(.040, .034, .036); LAMP = V3(1., .90, .66)
T = Loft([.86, .93, 1.02, 1.12, 1.22, 1.32, 1.40, 1.46, 1.50], [.180, .184, .176, .186, .208, .224, .224, .202, .150],
         [.120, .124, .124, .142, .162, .166, .146, .114, .084], [.122, .126, .122, .130, .146, .152, .144, .124, .092], 2.6, -.004)
H = Loft([1.445, 1.52, 1.55, 1.59, 1.65, 1.71, 1.77, 1.82, 1.845], [.062, .066, .102, .124, .134, .134, .122, .096, .072],
         [.060, .064, .104, .128, .136, .132, .114, .084, .060], [.060, .064, .096, .130, .148, .150, .134, .102, .076], 2.2, -.008)
LC = V3(0, 1.672, .118)          # headlight centre


def build():
    S = []; R = []
    body = lambda th, q: .0075 * fold(th, .86 + .64 * q, 6, 1.6, 3) * smooth(.95, .75, q) + .004 * np.exp(-((q - .20) / .05) ** 2)
    S.append(T.sweep('Jacket', 'jacket', mod=body, nu=60, nv=44))
    # lapels, storm collar, zip
    for sd in (-1, 1):
        w = lambda s, t: .012 + .010 * s
        S.append(T.wrap(PI / 2 - sd * .10, PI / 2 - sd * .74, 1.485, 1.27, .012, 'Jacket', 'lapel', h=.0045, flip=sd, nu=18, nv=12,
                        s1=lambda v: 1 - .72 * v ** 1.6, data=dict(k=sd)))
    S.append(strap([T.surf(PI / 2 + a, y, .004) for a, y in ((.02, 1.36), (.08, 1.25), (.13, 1.10), (.16, .95))], radial, .007, .004, 'Jacket', 'zip', nv=24))
    S.append(strap(lambda t: T.surf(2 * PI * t, 1.02 + 0 * t, .006), radial, .046, .009, 'Jacket', 'kidney', ring=True, nu=12, nv=56, ex=5.))
    for sd in (-1, 1): S.append(box(T.surf(PI / 2 + sd * .20, 1.02, .018), (.03, .085, .012), None, 'Jacket', 'clamp'))
    neck = lambda s, t: np.stack([(.100 + .055 * t + .012 * np.sin(s * 40)) * np.sin(2 * PI * s + PI), 1.545 - .085 * t - .050 * t * np.maximum(0, -np.cos(2 * PI * s)),
                                  (.092 + .040 * t + .010 * np.cos(s * 34)) * np.cos(2 * PI * s + PI) - .012], -1)
    S.append(Sheet(neck, .007, 'Jacket', 'scarf', relief=lambda s, t: .008 * (pleat(s, t, 13, 2) - .6), t1=ragged(31, .22, 4), nu=56, nv=12, flip=-1))
    S.append(Sheet(lambda s, t: T.surf(PI / 2 + .42 - .30 * s + .22 * t, 1.47 - .36 * t, .024 + .01 * t), .003, 'Jacket', 'scarf', s0=lambda v: .28 * v, s1=lambda v: 1 - .32 * v,
                   t1=ragged(7, .26, 9), relief=lambda s, t: .007 * (pleat(s, t, 3, 5) - .6), nu=16, nv=14, flip=-1, data=dict(k=2)))
    # chain bandolier: left shoulder, across the heart, right hip and round the back
    a = np.linspace(0, 1, 60); th = PI / 2 + 1.15 - 2 * PI * a; yy = 1.245 + .235 * np.cos(2 * PI * a - .12)
    loop = polyline(T.surf(th, np.clip(yy, .97, 1.47), .021), 1)
    S += chain(loop, radial, 38, .072, .038, .0075, 'Jacket')
    # shoulders: bone plate over crimson plate over a slab of tyre
    def arch(x0, x1, y0, y1, r0, r1, a0, a1, zs=1.12):
        def mid(s, t):
            q = np.radians(a0 + (a1 - a0) * s); rr = r0 + (r1 - r0) * t; x = x0 + (x1 - x0) * t
            return np.stack([x + (1 - np.cos(q)) * .012, y0 + (y1 - y0) * np.maximum(t, 0) ** 1.5 + rr * np.cos(q), rr * np.sin(q) * zs - .008], -1)
        return mid
    R.append(Sheet(arch(.118, .262, 1.440, 1.448, .092, .124, -98, 98), .0075, 'Jacket', 'plate_bone', nu=40, nv=10, pv=5, dome=lambda s, v: .008 * np.sin(PI * v), flip=-1))
    R.append(Sheet(arch(.232, .352, 1.436, 1.408, .138, .134, -106, 106), .0075, 'Jacket', 'plate_red', nu=40, nv=10, pv=5, dome=lambda s, v: .007 * np.sin(PI * v), flip=-1))
    tyre = arch(.322, .412, 1.402, 1.372, .146, .128, -112, 112)
    R.append(Sheet(tyre, .017, 'Jacket', 'tyre', nu=44, nv=10, pv=4, pu=20, dome=lambda s, v: .010 * np.sin(PI * v), flip=-1, data=dict(ts=.8)))
    for k in range(13):
        s = (k + .5) / 13; q = np.radians(-112 + 224 * s); up = nrm3(V3(.22, np.cos(q), np.sin(q)))
        for j, t in enumerate((.10, .90)):
            c = tyre(s + (.5 / 13 if j else 0) * .8, t) + up * (.024 - .004 * j); ax = V3(1, 0, 0); ax = nrm3(ax - up * (ax @ up))
            R.append(box(c, (.040, .020, .026), np.stack([ax, up, np.cross(ax, up)], 1), 'Jacket', 'lug', ex=6, nu=8, nv=4, data=dict(k=0, ts=.7)))
    for x, y, z, d, L in ((.175, 1.548, .035, (.12, 1, .32), .100), (.185, 1.548, -.05, (.15, 1, -.42), .105), (.292, 1.570, .045, (.42, 1, .32), .128), (.300, 1.572, -.045, (.42, 1, -.36), .128),
                          (.296, 1.520, .118, (.40, .55, 1), .105), (.296, 1.515, -.128, (.4, .5, -1), .105)):
        R.append(spike((x, y, z), d, L, .0155, 'Jacket', nu=10)); R.append(lathe(V3(x, y, z) - nrm3(V3(*d)) * .006, d, [(0, .001), (0, .024), (.008, .024), (.012, .018), (.012, .001)], 'Jacket', 'nut', nu=6))
    for sgn in (-1, 1): R.append(strap([T.surf(PI / 2 * sgn - sgn * .60, 1.40, .012), T.surf(PI / 2 * sgn - sgn * .78, 1.45, .016), V3(.215, 1.475, sgn * .115)], radial, .014, .004, 'Jacket', 'strap', nv=10))
    # stacks: a pair of exhausts up the spine
    for ang, r in ((0, 0),):
        p = polyline([(.050, 1.02, -.150), (.075, 1.03, -.205), (.098, 1.12, -.222), (.118, 1.32, -.224), (.158, 1.47, -.246), (.232, 1.62, -.300)], 3)
        R.append(tube(p, A=interp([0, .15, .3, .72, .8, 1], [.024, .026, .036, .036, .026, .034]), ref=(1, 0, 0), nu=16, nv=34, tag='pipe', part='Jacket', cap=(.004, .001)))
    R.append(strap(lambda t: V3(.106, 1.20, -.222) + np.stack([.041 * np.cos(2 * PI * A_(t)), 0 * A_(t), .041 * np.sin(2 * PI * A_(t))], -1), lambda P: P - V3(.106, 1.2, -.222), .008, .003, 'Jacket', 'clampring', ring=True, nu=8, nv=18))
    S.append(box((0, 1.22, -.182), (.150, .165, .05), None, 'Jacket', 'engine', ex=7, nu=20, nv=8))
    # hips
    hip = Loft([.76, .80, .86, .93, .975], [.07, .14, .176, .184, .182], [.075, .105, .118, .124, .122], [.085, .12, .128, .130, .126], 2.4, -.004)
    S.append(hip.sweep('Belt', 'hips', cap=(.02, .01), capfrac=(.12, .06), nu=48, nv=18))
    S.append(strap(lambda t: hip.surf(2 * PI * t, .935 + 0 * t, .008), radial, .026, .006, 'Belt', 'belt', ring=True, nu=10, nv=56))
    S.append(lathe((0, .935, .132), (0, 0, 1), [(0, .001), (0, .046), (.008, .046), (.012, .040), (.012, .020), (.020, .018), (.020, .001)], 'Belt', 'buckle', nu=28))
    for k, (t0, t1, yb, sd) in enumerate(((-.35, -1.75, .56, 3), (-1.45, -3.05, .50, 5), (PI + .55, PI - .30, .62, 8))):
        S.append(Sheet(lambda s, t, t0=t0, t1=t1, yb=yb: hip.surf(t0 + (t1 - t0) * s, np.maximum(.925 + (yb - .925) * t, .80), .014 + .05 * t + .012 * np.sin(s * 9 + k)) * [1, 0, 1] + np.stack([0 * s, .925 + (yb - .925) * t, 0 * s], -1),
                       .003, 'Belt', 'rag', t1=ragged(15, .30, sd, .12), relief=lambda s, t, k=k: .012 * t * (pleat(s, t, 7, k) - .55), nu=30, nv=18, flip=1, data=dict(k=k)))
    # arms
    R.append(limb('RUpperArm', [.072, .072, .066, .060], folds=lambda th, y, q: .006 * fold(th, y, 9, 1.2, 1) * smooth(0, .3, q)))
    for i, y in enumerate((-.10, .10, .30)):
        R.append(limb_wrap('RUpperArm', .074 - .003 * i, -PI * .62, PI * .62, y, y + .26, 'armlame', h=.004, nu=22, nv=8, pv=5, flip=1, data=dict(k=i)))
    R.append(limb('RForearm', [.060, .064, .057, .050], folds=lambda th, y, q: .004 * fold(th, y, 11, 1.1, 2)))
    R.append(limb_wrap('RForearm', lambda t: .070 - .010 * t, -PI * .55, PI * .80, -.40, .30, 'bracer', h=.005, nu=26, nv=14, pv=8, dome=lambda s, v: .005 * np.sin(PI * v), flip=1))
    for y in (-.33, -.06, .21): R.append(spike(limb_pt('RForearm', .15, y, .070 - .010 * (y + .4)), limb_dir(.15, -.25), .052, .011, 'RForearm', nu=8))
    for y in (-.22, .16): R.append(strap(lambda t, y=y: np.stack([(.069 - .012 * (y + .4)) * np.cos(2 * PI * A_(t)), 0 * A_(t) + y * .21, (.069 - .012 * (y + .4)) * np.sin(2 * PI * A_(t))], -1), radial, .008, .003, 'RForearm', 'strap', ring=True, nu=8, nv=24, data=dict(k=5)))
    # legs
    R.append(limb('RThigh', [.092, .092, .080, .068], Bk=[.094, .092, .080, .068], folds=lambda th, y, q: .008 * fold(th, y, 7, 1.3, 4) * (.35 + .65 * q)))
    R.append(limb_wrap('RThigh', lambda t: .098 - .010 * t, -PI * .30, PI * .34, -.30, .22, 'thighplate', h=.006, nu=20, nv=12, pv=6, dome=lambda s, v: .007 * np.sin(PI * v), flip=1))
    for y in (-.18, .10): R.append(strap(lambda t, y=y: np.stack([.096 * np.cos(2 * PI * A_(t)), 0 * A_(t) + y * .40, .096 * np.sin(2 * PI * A_(t))], -1), radial, .011, .0035, 'RThigh', 'strap', ring=True, nu=8, nv=26, data=dict(k=6)))
    R.append(limb('RShin', [.066, .072, .064, .058], Bk=[.070, .084, .068, .058], folds=lambda th, y, q: .006 * fold(th, y, 8, 1.1, 6)))
    R.append(limb_wrap('RShin', lambda t: .080 - .010 * t + .010 * np.exp(-((t - .1) / .1) ** 2), -PI * .10, PI * 1.10, -.30, .40, 'shinplate', h=.006, nu=30, nv=18, pv=8, flip=1,
                       dome=lambda s, v: .012 * np.exp(-((s - .5) / .10) ** 2) + .004 * np.sin(PI * v)))
    R.append(Sweep(line_center(V3(0, -.175, -.062), V3(0, -.175, -.062)), K.axis_frame([0, 0, -1], [1, 0, 0]), const(.058), const(.070), ex=const(2.6), cap=(.004, .042), capfrac=(.35, .5), nu=26, nv=12, tag='knee', part='RShin', side=1))
    for y in (-.10, .20): R.append(strap(lambda t, y=y: np.stack([(.083 - .01 * y) * np.cos(2 * PI * A_(t)), 0 * A_(t) + y * .39, (.083 - .01 * y) * np.sin(2 * PI * A_(t))], -1), radial, .010, .0035, 'RShin', 'strap', ring=True, nu=8, nv=26, data=dict(k=7)))
    R += boot(1.22, 1.22, .165, .0, .050, sole=.017, bands=((.73, 1., .0055, 'toecap', 0), (.50, .59, .007, 'strap', 8), (0., .20, .005, 'heelcap', 1)))
    o = V3(.13, .08, .03)
    R.append(strap(lambda t: o + np.stack([.082 * np.cos(2 * PI * A_(t)), .095 + .010 * np.sin(2 * PI * A_(t)), -.026 + .092 * np.sin(2 * PI * A_(t))], -1), lambda P: (P - o - V3(0, 0, -.026)) * [1, 0, 1], .012, .004, 'RBoot', 'strap', ring=True, nu=8, nv=26, data=dict(k=8)))
    for y, z, x in ((.030, .046, .078), (.095, -.026, .084)): R.append(box(o + (x, y, z), (.010, .034, .030), None, 'RBoot', 'clamp', nu=10, nv=4))
    S += mirrored(R)
    # helmet: bucket shell, radiator jaw, lamp
    S.append(H.sweep('AvatarHead', 'helmet', cap=(0, .020), capfrac=(.03, .16), nu=52, nv=40, data=dict(ts=1.5)))
    S.append(H.wrap(PI / 2 + 1.15, PI / 2 - 1.15, 1.600, 1.522, .014, 'AvatarHead', 'jaw', h=.008, nu=34, nv=10, pv=5, flip=1, dome=lambda s, v: .014 * np.exp(-((s - .5) / .26) ** 2), data=dict(ts=1.3)))
    S.append(strap(lambda t: H.surf(PI / 2 + 1.7 - 3.4 * A_(t), 1.768 - .02 * np.cos(3.4 * (A_(t) - .5)), .006), radial, .010, .005, 'AvatarHead', 'rim', nu=8, nv=34))
    S.append(lathe(LC, (0, 0, 1), [(-.035, .070), (.0, .092), (.030, .099), (.036, .102), (.046, .102), (.050, .096), (.046, .088), (.040, .086)], 'AvatarHead', 'bucket', nu=40, nv=20, data=dict(ts=1.5)))
    S.append(Sweep(line_center(LC + V3(0, 0, .040), LC + V3(0, 0, .040)), K.axis_frame([0, 0, 1], [1, 0, 0]), const(.088), const(.088), cap=(.01, .022), capfrac=(.12, .88), nu=36, nv=16, tag='lens', part='AvatarHead', data=dict(ts=1.8)))
    for x in (-.045, 0, .045):
        yh = np.sqrt(.099 ** 2 - x * x); S.append(tube(polyline([LC + V3(x, -yh, .040), LC + V3(x, -yh * .8, .068), LC + V3(x, 0, .078), LC + V3(x, yh * .8, .068), LC + V3(x, yh, .040)], 2), A=.0042, ref=(1, 0, 0), nu=8, nv=14, tag='guard', part='AvatarHead'))
    for sd in (-1, 1): S.append(lathe(H.surf(0 if sd > 0 else PI, 1.655, -.004), (sd, 0, 0), [(0, .001), (0, .044), (.010, .044), (.016, .036), (.016, .022), (.026, .020), (.026, .001)], 'AvatarHead', 'earbolt', nu=20, data=dict(ts=1.2)))
    for ring, (n, tilt, L0, r) in enumerate(((9, .10, .150, .0165), (6, -.62, .115, .0155), (3, -1.15, .095, .015))):
        for k in range(n):
            q = (k + .5) / n * 2 - 1 if n % 2 == 0 else k / (n - 1) * 2 - 1; q *= (1.62, 1.25, .80)[ring]
            d = nrm3(V3(np.sin(q), np.cos(q) * np.cos(tilt), np.sin(tilt) + .0)); base = V3(d[0] * .126, 1.70 + d[1] * .148, -.01 + d[2] * .140)
            L = L0 * (1 - .22 * abs(q) / 1.6) * (1 + .10 * ((k * 7) % 3 - 1)); S.append(spike(base, d, L, r, 'AvatarHead', nu=10, nv=5, data=dict(k=k % 3)))
            S.append(lathe(base - d * .004, d, [(0, .001), (0, .024), (.007, .024), (.011, .019), (.011, .001)], 'AvatarHead', 'nut', nu=6))
    # badge that satisfies the required ChestPlate part: a bent road plate over the heart
    S.append(T.wrap(PI / 2 - .30, PI / 2 - .95, 1.30, 1.16, .018, 'ChestPlate', 'chestplate', h=.004, nu=16, nv=10, flip=-1, pv=8, dome=lambda s, v: .004 * np.sin(PI * s)))
    return S

LIGHT = dict(k=.60)
ENERGY = 3.0
GLOVE = ((.050, .042, .042), (.62, .56, .44), (.50, .06, .09))
HZ = V3(.80, .73, .58)


def haz(c, a, b, base, other, period=.052, seed=0, m=None, **kw):
    f = stripes(a + b * .9, period, .5, .03)[..., None]; painted(c, A_(base) * (1 - f) + A_(other) * f, m, seed=seed, **kw)


def paint(c):
    t, k = c.tag, c.data.get('k', 0)
    if t == 'jacket':
        leather(c, BLK, sm=.5, wear=.9, worn=V3(.20, .17, .16)); th = np.arctan2(c.x, c.z)
        yoke = smooth(1.355, 1.358, c.y + .03 * np.abs(np.sin(th * 2))); flank = smooth(.95, .97, np.abs(np.sin(th))) * (c.y < 1.33); red = np.clip(yoke + flank, 0, 1); leather(c, RED * .72, red, sm=.44, wear=.9, worn=RED * 1.3 + .10, seed=5)
        seam(c, c.y + .03 * np.abs(np.sin(th * 2)) - 1.356, stitch=(.62, .55, .42), along=c.uu); seam(c, (np.abs(np.sin(th)) - .96) * .16 + 5 * (c.y > 1.33), stitch=(.62, .55, .42)); seam(c, c.y - 1.115 + .02 * np.cos(th * 2), stitch=(.5, .44, .34), along=c.uu); grime(c, .55)
    elif t == 'lapel':
        leather(c, RED * .8, sm=.5, wear=.9, worn=RED * 1.4 + .1); x, y = sheet_uv(c); d = border(c); seam(c, d - .006, stitch=(.7, .62, .46)); r = .0052; gx, gy = np.mod(x + .011, .022) - .011, np.mod(y, .022) - .011
        q = np.clip(1 - np.hypot(gx, gy) / r, 0, 1) * (d > .012); c.put(q > 0, STEEL * (.7 + .8 * q[..., None]), 1, .7); c.height += q * .0028; grime(c, .4)
    elif t == 'zip': metal(c, BRASS * .8, sm=.6, rust=.2); c.height += .0012 * stripes(c.vv, .006); c.albedo *= (.55 + .45 * stripes(c.vv, .006))[..., None]
    elif t in ('scarf', 'rag'):
        r = RED * (1.05 if t == 'scarf' else .82); cloth(c, r, stain=.55)
        if t == 'rag': x, y = sheet_uv(c); p = stripes(c.S * .5 + .02 * np.sin(c.T * 9), .13, .22) * .8; c.put(p, V3(.05, .04, .045)); c.put(stripes(y, .11, .2) * .6, V3(.05, .04, .045)); splat(c, V3(.03, .022, .02), 3, .66, 7)
        fray(c); grime(c, .5)
    elif t in ('kidney', 'belt', 'strap'):
        leather(c, V3(.055, .042, .038), sm=.45, worn=V3(.26, .19, .14))
        if t == 'kidney': c.height += .0016 * ridge(c.y / .018) * (np.abs(c.y - 1.02) < .040); seam(c, np.abs(c.y - 1.02) - .042, stitch=RED * 1.3, along=c.vv)
        else:
            u = np.mod(c.vv, .036) - .018; hole = smooth(.0042, .0034, np.hypot(u, c.u * 0 + (np.mod(c.uu, c.s.metric_dims[0] / 2) - c.s.metric_dims[0] / 4))); c.put(hole, STEEL * 1.2, 1, .65, h=.0012)
        grime(c, .5)
    elif t in ('clamp', 'nut', 'clampring', 'guard'): metal(c, STEEL * .8 if t != 'guard' else STEEL * 1.1, sm=.62, rust=.5)
    elif t == 'buckle':
        metal(c, STEEL * .9, sm=.66, rust=.35); a = np.arctan2(c.y - .935, c.x); r = np.hypot(c.y - .935, c.x); teeth = stripes(a / (2 * PI) + 1, 1 / 14, .5); c.albedo *= (1 - .75 * teeth * smooth(.038, .041, r))[..., None]; c.put(r < .019, RED * 1.1, .2, .6); c.put(r < .010, V3(.03, .03, .03), .5, .5)
    elif t == 'chain': metal(c, STEEL * (.75 + .12 * k), sm=.68, rust=.45, scratch=.9); c.put((k == 1) * smooth(.5, .7, c.n(30, 3, 3)) * .8, RED * .9, .1, .4)
    elif t == 'plate_bone':
        x, y = sheet_uv(c); haz(c, x, y, BONE * .98, BONE * .98, chips=.62, seed=2, streak=.6); d = border(c); a = c.v01 > .60; f = stripes(x + y * .9, .062, .5, .03) * smooth(.60, .605, c.v01); g = .5 + .5 * smooth(.30, .40, c.n(26, 4, 9)); c.put(f * g * (c.metal < .3), RED * 1.05, 0, .4)
        seam(c, (c.v01 - .60) * c.s.metric_dims[1], deep=.0018); rv(c, d, .011); grime(c, .5)
    elif t == 'plate_red':
        x, y = sheet_uv(c); painted(c, RED * 1.08, chips=.66, seed=4, streak=.7, under=STEEL * .75, primer=V3(.55, .48, .36)); d = border(c); b = smooth(.012, .013, np.abs(c.v01 - .45) * c.s.metric_dims[1]); c.put((1 - b) * (c.metal < .3) * smooth(.28, .42, c.n(30, 4, 4)), BONE * .95, 0, .4); rv(c, d, .011); grime(c, .5)
    elif t in ('tyre', 'lug'):
        n = c.n(40, 4, 2); c.put(c.ones, V3(.050, .047, .046)[None, None] * (.7 + .7 * n[..., None]), 0, .22)
        if t == 'tyre': x, y = sheet_uv(c); z = np.abs(np.mod(x / .034 + 1.6 * np.abs(c.v01 - .5) * 2, 1) - .5) * 2; g = smooth(.70, .85, z) * (c.front); c.height -= g * .0032; c.albedo *= (1 - .6 * g)[..., None]; c.put(np.exp(-((c.v01 - .5) * c.s.metric_dims[1] / .004) ** 2), V3(.02, .02, .02), h=-.002)
        c.put(smooth(8, 70, c.edge) * smooth(.4, .6, n) * .7, V3(.20, .185, .17), 0, .15); c.put(smooth(.56, .7, c.n(9, 4, 8)) * .75, V3(.24, .175, .115), 0, .1); grime(c, .3)
    elif t == 'spike': metal(c, STEEL * 1.05, sm=.72, rust=.35 * (1 - 0), scratch=.7); c.put(smooth(.55, .30, c.v) * .7, GUN * .8, .9, .5); c.put(smooth(.70, .80, c.v + .10 * (c.n(60, 3, 4) - .5)) * .9, RED * 1.25, .1, .5)
    elif t == 'pipe':
        h = smooth(1.0, 1.62, c.y) + .22 * (c.n(9, 3, 3) - .5); ramp = [(0, STEEL * 1.05), (.30, V3(.52, .42, .24)), (.45, V3(.50, .26, .12)), (.60, V3(.27, .12, .24)), (.75, V3(.12, .16, .34)), (1, V3(.07, .065, .07))]; cc = np.stack([np.interp(h, [q[0] for q in ramp], [q[1][i] for q in ramp]) for i in range(3)], -1); metal(c, cc, sm=.7, rust=.25)
        sh = (np.abs(c.v - .52) < .20) * 1.; sl = smooth(.35, .5, np.abs(np.sin(c.vv / .022 * PI))) * (np.abs(np.mod(c.u, .25) - .125) < .055) * sh; c.put(sl, V3(.015, .012, .012), .2, .1, h=-.003); em = smooth(.965, .985, c.v); c.put(em, V3(.5, .12, .03), 0, .1, emis=V3(1, .28, .05)); c.emis += (V3(1, .25, .04) * .30) * (sl * smooth(.45, .7, c.v))[..., None]
    elif t == 'engine': metal(c, V3(.20, .20, .21), sm=.42, rust=.4); f = ridge(c.y / .0165); c.height += .005 * f; c.albedo *= (.45 + .6 * f)[..., None]; grime(c, .8, colr=(.03, .022, .018))
    elif t == 'chestplate': x, y = sheet_uv(c); haz(c, x, y, BONE, RED * 1.05, .045, 7, chips=.6, streak=.5); rv(c, border(c), .009)
    elif t == 'armlame': x, y = sheet_uv(c); painted(c, BONE * .92 if k == 1 else RED * .95, chips=.6, seed=6 + k, streak=.6); d = border(c); trim(c, d, .004, STEEL * .8, .9, .5); rv(c, d, .010); grime(c, .5)
    elif t == 'bracer': x, y = sheet_uv(c); haz(c, x, y, BONE * .92, RED, .05, 5, chips=.60, streak=.5); d = border(c); trim(c, d, .0045, STEEL * .8, .9, .5); rv(c, d, .011); grime(c, .5)
    elif t in ('thighplate', 'shinplate', 'knee'):
        if t == 'knee': painted(c, BONE * .98, chips=.62, seed=9, streak=.4); r = np.hypot(c.x, c.y + .175); c.height -= .0016 * np.exp(-((r - .036) / .0022) ** 2); c.albedo *= (1 - .5 * np.exp(-((r - .036) / .0022) ** 2))[..., None]
        else:
            x, y = sheet_uv(c); painted(c, RED * 1.0 if t == 'shinplate' else BONE * .92, chips=.62, seed=8, streak=.6, under=STEEL * .7); d = border(c)
            if t == 'shinplate': f = stripes(x + y * .9, .060, .5, .03) * (np.abs(c.v01 - .80) < .13); c.put(f * (c.metal < .3) * (.4 + .6 * smooth(.3, .42, c.n(28, 4, 3))), BONE * .95); [seam(c, (c.v01 - q) * c.s.metric_dims[1], deep=.0016) for q in (.67, .93)]
            else: f = stripes(x + y * .9, .055, .5, .03) * (c.v01 > .55); c.put(f * (c.metal < .3), RED * 1.0)
            trim(c, d, .005, STEEL * .75, .9, .5); rv(c, d, .012)
        grime(c, .55, low=.6)
    elif t in ('upperarm', 'forearm', 'thigh', 'shin', 'hips'):
        leather(c, BLK * 1.1, sm=.48, wear=.9, worn=V3(.19, .16, .15)); a = np.arctan2(c.z, c.x * c.side)
        if t == 'thigh': m = np.abs(a) < .20; c.put(m, RED * .75, 0, .4); seam(c, (np.abs(a) - .20) * .085, stitch=(.6, .52, .4)); c.height += .0012 * m * ridge(c.y / .014)
        if t in ('shin', 'forearm'): seam(c, a * .06, stitch=(.5, .44, .34))
        grime(c, .5, low=.5)
    elif t.startswith('boot'):
        leather(c, V3(.045, .038, .036), sm=.5, wear=1., worn=V3(.24, .19, .15))
        if t == 'boot_sole': n = c.n(50, 3, 4); c.put(c.ones, V3(.045, .042, .04) * (.7 + .6 * n[..., None]), 0, .15); c.height += .003 * stripes(c.z, .020)
        elif t == 'boot_foot': seam(c, c.y - .078 - .3 * np.maximum(0, .02 - c.z) ** 1., stitch=(.55, .48, .36), along=c.z)
        grime(c, .7, low=1.)
    elif t in ('toecap', 'heelcap'): haz(c, c.x, c.z * .9, BONE * .95, RED, .046, 6, chips=.66, streak=.2, under=STEEL * .9); trim(c, c.v * .08, .007, STEEL * .9, 1, .6); grime(c, .5, low=.7)
    elif t == 'helmet':
        painted(c, BONE * 1.02, chips=.55, seed=1, streak=.55, sm=.5); st = (np.abs(c.x + .004) < .024) * (c.y > 1.60); st2 = np.abs(np.abs(c.x + .004) - .032) < .0035; w = smooth(.30, .44, c.n(22, 4, 6)) * (c.metal < .3); c.put(np.clip(st + st2 * (c.y > 1.6), 0, 1) * w, RED * 1.08)
        cr = np.abs(fbm(c.P * V3(16, 24, 16) + 4, 3, 31) - .5); q = smooth(.012, .002, cr) * smooth(.5, .66, c.n(6, 2, 12)); c.put(q, V3(.05, .035, .03), 0, .2, h=-.0008); c.put(smooth(1.545, 1.540, c.y), V3(.04, .036, .036), 0, .25); grime(c, .55)
    elif t == 'rim': x = np.arctan2(c.x, c.z) * .14; painted(c, mixc(c, RED * 1.05, V3(.045, .04, .04), stripes(x + c.y, .034, .5)), chips=.6, seed=3); c.put(smooth(.42, .5, np.abs(c.u - .25)) * 0, STEEL)
    elif t == 'jaw':
        x, y = sheet_uv(c); metal(c, STEEL * .62, sm=.55, rust=.6); d = border(c); tooth = np.abs(np.mod(x / .0195 + .5, 1) - .5) * 2; inner = smooth(.0085, .0105, d); bar = 1 - smooth(.62, .74, tooth); c.put(inner, V3(.012, .010, .010), .2, .2); c.height -= inner * (1 - bar) * .006
        n = c.n(40, 3, 5); c.put(inner * bar, BONE * (.72 + .34 * n[..., None]) * (1 - .35 * np.abs(c.v01 - .5) * 2)[..., None], 0, .45); c.put(inner * np.exp(-((c.v01 - .52) * c.s.metric_dims[1] / .0022) ** 2), V3(.012, .01, .01), h=-.002); c.put(inner * bar * smooth(.55, .7, c.n(18, 4, 9)), RUST * .9)
    elif t == 'bucket':
        metal(c, V3(.60, .61, .64), sm=.80, rust=.22, scratch=.8); r = np.hypot(c.x, c.y - LC[1]); g = np.exp(-((c.v - .72) / .05) ** 2); c.albedo *= (1 - .6 * g)[..., None]; a = np.arctan2(c.y - LC[1], c.x); c.put((np.abs(np.mod(a / (2 * PI) * 8, 1) - .5) < .06) * smooth(.60, .62, c.v) * smooth(.80, .78, c.v), GUN * .6, 1, .5); c.emis += (LAMP * .25)[None, None] * smooth(.86, .97, c.v)[..., None]
    elif t == 'lens':
        x, y = c.x, c.y - LC[1]; r = np.hypot(x, y) / .088; fl = .5 + .5 * np.cos(x / .0075 * 2 * PI); pr = (np.abs(np.mod(y, .030) - .015) < .0012); core = np.exp(-(r / .42) ** 2); I = .40 + .60 * core + .13 * (fl - .5) - .22 * pr + .20 * np.exp(-((r - .80) / .10) ** 2)
        crk = smooth(.010, .002, np.abs(fbm(np.stack([x * 24, y * 24, 0 * x], -1) + 9, 2, 4) - .5)) * smooth(-.01, .03, x + y); I = I * (1 - .55 * crk); c.put(c.ones, V3(.92, .86, .70), 0, .9); c.emis[:] = np.clip(mixc(c, V3(1, .62, .26), V3(1, .95, .80), np.clip(I, 0, 1)) * np.clip(I, 0, 1.05)[..., None], 0, 1); c.height += .0006 * fl - .0008 * crk
    elif t == 'earbolt': painted(c, RED * 1.05, chips=.75, seed=5); metal(c, STEEL, smooth(.55, .57, c.v), sm=.66)
    else: metal(c, STEEL)


def rv(c, d, inset, step=.034, r=.0042):
    """rivet row running round a plate at a distance from its border"""
    x, y = sheet_uv(c); W = c.s.metric_dims[0]; L = c.s.metric_dims[1]
    for along, across in ((x, np.minimum(c.v01, 1 - c.v01) * L), (y, np.minimum(c.s01, 1 - c.s01) * W)):
        n = max(1, round((W if along is x else L) / step)); st = (W if along is x else L) / n; q = np.hypot(np.mod(along + (W / 2 if along is x else 0), st) - st / 2, across - inset); k = np.sqrt(np.clip(1 - (q / r) ** 2, 0, 1)); m = q < r
        c.albedo *= (1 - .55 * smooth(r * 1.9, r, q) * (q >= r))[..., None]; c.put(m, STEEL * (.55 + .7 * k[..., None]), 1, .62); c.height += k * .0022
