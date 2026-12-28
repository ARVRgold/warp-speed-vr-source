"""ENCORE WIDOW: glam punk spider. Records for eyes, a mirror ball for a behind, a spiked jacket with six sleeves too many. She does not
leave the stage before you do.
Tell her apart: the arms folded over her shoulders like a crown of hooks, the round ball behind her, the hair."""
from outfitkit import *                                                                                                            # noqa: F401,F403

UV, PINK, ACID, CHROME, PAPER, PLUM = '#6a35d8', '#ff2f92', '#b8f22c', '#dfe4fb', '#fff0f6', '#4a1f8e'
BALL, BR = V3(0, 1.095, -.315), .170
UPPER = [(-.075, 1.345, -.115), (-.215, 1.560, -.215), (-.345, 1.850, -.225), (-.440, 1.690, -.185), (-.520, 1.490, -.120)]
LOWER = [(-.080, 1.215, -.120), (-.225, 1.330, -.250), (-.420, 1.475, -.270), (-.475, 1.270, -.230), (-.455, 1.020, -.170)]


def make():
    f = Outfit('encore_widow', 'ENCORE WIDOW', 38, '#ff2f92', energy=2.4); H = 'AvatarHead'
    # ---- head
    S = Sculpt(res=.0076, zone='skin', bone=H); S.add(ell((0, 1.700, -.010), (.128, .130, .132))).add(ell((0, 1.605, .030), (.088, .078, .090)), .05).add(cone((0, 1.450, -.012), (0, 1.58, -.008), .060, .066), .03).add(ell((0, 1.655, .126), (.018, .016, .014)), .012)
    S.cut(extrude((0, 1.596, .12), [(-.070, .034), (-.035, .012), (0, .006), (.035, .012), (.070, .034), (.056, -.010), (.028, -.028), (0, -.033), (-.028, -.028), (-.056, -.010)], .070, .005), .006, 'maw'); f.sculpt('head', S, tris=2300, weights=H, dens=1.15)
    LIP = lambda k, y: pipe([(x, y(x), .121 - x * x * 7.0) for x in np.linspace(-.078, .078, 9)], [.003, .0075, .0095, .0100, .0080, .0100, .0095, .0075, .003][::k], 6, 15)                    # noqa: E731
    f.add('lipT', LIP(1, lambda x: 1.603 + .036 * (abs(x) / .078) ** 1.5 + .004 * np.exp(-((abs(x) - .014) / .010) ** 2)), 'lip', H, line=.5, dens=1.3); f.add('lipB', LIP(1, lambda x: 1.561 + .070 * (abs(x) / .078) ** 2), 'lip', H, line=.5, dens=1.3)
    f.add('teeth', teeth([(x, 1.600 + .030 * (abs(x) / .07) ** 1.5, .112 - x * x * 7) for x in np.linspace(-.056, .056, 8)], 8, .019, (0, -1, .1), .0085, 2, .15, k=5), 'tooth', H, line=.35, contact=.4, dens=1.2); f.add('fangL', horn((-.030, 1.606, .112), (-.026, 1.538, .122), .0125, (-.006, 0, .012), 6, 3, .8), 'tooth', H, line=.5, dens=1.4); f.mirror('fangL')
    # record eyes, six small ones
    disc = turned([(0, -.012), (.070, -.012), (.074, -.006), (.074, .004), (.070, .008), (.030, .003), (.027, .007), (0, .010)], 24, deg=(90, 0, 0), zones=['vinyl', 'vinyl', 'vinyl', 'vinyl', 'vinyl', 'labelr', 'labelr'])
    f.add('eyeL', disc.at((-.066, 1.704, .112), (3, -17, 0)), 'vinyl', H, line=.8, dens=1.7); f.mirror('eyeL')
    f.add('lidL', sheet(lambda u, v: (lambda a, r: V3(-.066, 1.704, .112) + np.stack([r * np.cos(a), r * np.sin(a), .014 + .010 * v], 1) @ rot((3, -17, 0)).T)(np.pi * (.06 + .80 * u) + .02, .084 - .030 * v * np.sin(np.pi * u) ** .5), 10, 2, .009), 'shadow', H, line=.6, contact=.5); f.mirror('lidL')
    f.add('lashL', same([horn(V3(-.066, 1.704, .112) + rot((3, -17, 0)) @ V3(.080 * np.cos(a), .080 * np.sin(a), .010), V3(-.066, 1.704, .112) + rot((3, -17, 0)) @ V3(.118 * np.cos(a + .10), .118 * np.sin(a + .10), .022), .0065, n=4, rows=2, flat=.6) for a in (1.95, 2.25, 2.55, 2.85)]), 'dark', H, line=.4); f.mirror('lashL')
    f.add('gemsL', merge(*[globe(p, (r, r, r * .7), 8, 5, d) for p, r, d in (((-.022, 1.788, .098), .0145, (-30, -8, 0)), ((-.058, 1.800, .078), .0115, (-34, -24, 0)), ((-.092, 1.790, .058), .009, (-30, -46, 0)))]), 'gem', H, line=.6, dens=1.4, contact=.5); f.mirror('gemsL')
    # ---- hair: teased up and back, one white bolt
    S = Sculpt(res=.0092, zone='hair', bone=H); S.add(ell((0, 1.735, -.045), (.142, .128, .130))).cut(ell((0, 1.655, .085), (.150, .165, .115)), .010)
    for a, b, r0, r1 in (((0, 1.800, -.02), (.0, 1.960, -.085), .118, .100), ((0, 1.955, -.080), (.030, 2.060, -.165), .096, .050), ((-.070, 1.830, -.03), (-.105, 1.955, -.055), .062, .026), ((.072, 1.830, -.03), (.115, 1.945, -.050), .062, .024), ((0, 1.72, -.10), (0, 1.555, -.135), .095, .055), ((-.075, 1.68, -.08), (-.120, 1.535, -.095), .050, .016), ((.075, 1.68, -.08), (.125, 1.545, -.095), .050, .016), ((.028, 2.045, -.160), (.075, 2.075, -.235), .042, .010)): S.add(cone(a, b, r0, r1), .025)
    S.disp(lambda P: .0050 * np.sin(np.arctan2(P[:, 0], P[:, 2] + .06) * 13 + 16 * (P[:, 1] - 1.8)) * ss(1.74, 1.84, P[:, 1])); f.sculpt('hair', S, tris=1650, weights=H)
    f.add('comb', merge(pipe([(.150 * np.sin(a), 1.822 + .012 * np.cos(a), -.018 + .118 * np.cos(a)) for a in np.linspace(-1.45, 1.45, 11)], .0085, 6, 16), *[turned([(0, -.012), (.0115, -.012), (.0105, .004), (0, .044 + .018 * np.cos(a * 1.2))], 6).at((.150 * np.sin(a), 1.828 + .012 * np.cos(a), -.018 + .122 * np.cos(a)), R=look((.55 * np.sin(a), 1, .55 * np.cos(a)))) for a in np.linspace(-1.2, 1.2, 7)]), 'chrome', H, line=.6, dens=1.1)
    f.add('earL', merge(ring((-.142, 1.600, .0), .020, .0045, 12, 4, (90, 70, 0)), globe((-.144, 1.566, .0), (.013, .013, .013), 8, 6)), 'chrome', H, line=.5); f.mirror('earL')
    # ---- jacket
    S = torso(w=1.0, belly=.0, zone='jacket'); S.add(cone((-.165, 1.440, -.004), (-.205, 1.450, -.004), .058, .050), .03).add(cone((.165, 1.440, -.004), (.205, 1.450, -.004), .058, .050), .03); f.sculpt('jacket', S, tris=2500, weights='Jacket'); f.lid(S, 'jacket')
    f.add('shirt', patch(S, lambda u, v: ((u - .5) * (.075 + .055 * (1 - v)), 1.455 - .500 * v), 6, 10, .003, .006), 'mesh', 'Jacket', line=.5, dens=1.1)
    LW = ((0, .050), (.20, .088), (.34, .122), (.36, .072), (.40, .070), (.44, .118), (.62, .084), (1, .006)); lap = lambda u, v: (-(.036 + .020 * (1 - v)) - np.interp(v, *zip(*LW)) * u, 1.462 - .345 * v + (.052 * (1 - v) + .034 * ((v > .30) - 1. * 0) * (v < .37) * 0) * u, .012 * u)                                    # noqa: E731
    f.add('lapelL', patch(S, lambda u, v: lap(u, np.interp(v, np.linspace(0, 1, 9), (0, .20, .34, .36, .40, .44, .62, .82, 1))), 3, 8, .008, .011), 'lapel', 'Jacket', line=.9); f.mirror('lapelL'); f.add('zipL', patch(S, lambda u, v: (-(.036 + .012 * u), 1.130 - .175 * v), 1, 5, .006, .008), 'chrome', 'Jacket', line=.6); f.mirror('zipL')
    f.add('collarL', sheet(lambda u, v: (lambda a: np.stack([-(.090 + .080 * v) * np.sin(a), 1.455 + (.075 + .070 * u) * v, -.012 - (.086 + .050 * v) * np.cos(a)], 1))(.10 + 2.0 * u), 7, 3, .012), 'jacket', 'Jacket', line=.9); f.mirror('collarL')
    pts, nrs = [], []
    for y, n_ in ((1.300, 4), (1.225, 4), (1.150, 3)):
        for i in range(n_): p, n = S.ray((-.148 + .001 * i + (.030 * i if y > 1.16 else .034 * i) * .0 - .0 + (-.0) + (i - 1.5) * .0, y, .5), (0, 0, -1)) if False else S.ray((-.60, y, .090 - .052 * i), (1, 0, 0)); pts.append(p); nrs.append(n)
    f.add('studsL', studs(pts, nrs, .0115, .013), 'chrome', 'Jacket', line=.45, dens=.9); f.mirror('studsL')
    sp = [((-.150 - .022 * i, 1.505 - .010 * i, dz), (-.30 - .35 * i, 1, dz * 6)) for i in range(3) for dz in (-.034, .030)]; f.add('spikesL', spikes([p for p, _ in sp], [n for _, n in sp], .0135, .062), 'chrome', 'Jacket', line=.6); f.mirror('spikesL')
    f.add('brooch', merge(plate([(-.026, .036), (.026, .036), (.006, 0), (.026, -.036), (-.026, -.036), (-.006, 0)], .012, .004).at((-.092, 1.330, .148), (-4, -26, 8))), 'glowpink', 'ChestPlate', line=.8, dens=1.4, contact=0)

    # ---- the other six sleeves
    def limb(P, r, n=8, rows=12): return pipe(P, r, n, rows, shape=lambda a: 1 + .03 * np.cos(a * 3))
    for nm, P in (('up', UPPER), ('low', LOWER)):
        q = [V3(*p) for p in P]; f.add(nm + 'armL', limb(q, [.040, .036, .030, .027, .020]), nm, 'Jacket', line=.9, dens=.95)
        k = q[2]; o = (q[2] - (q[1] + q[3]) / 2); o /= np.linalg.norm(o); f.add(nm + 'kneeL', spikes([k - o * .004, k - o * .012 + (q[1] - k) * .14, k - o * .012 + (q[3] - k) * .16], [o, o + (q[1] - k) * 2.2, o + (q[3] - k) * 2.2], .015, .068), 'chrome', 'Jacket', line=.55)
        d = q[4] - q[3]; d /= np.linalg.norm(d); f.add(nm + 'cuffL', turned([(0, -.022), (.029, -.022), (.034, -.014), (.034, .010), (.029, .018), (0, .018)], 10).at(q[4] - d * .012, R=look(d)), 'chrome', 'Jacket', line=.6)
        G = Sculpt(res=.0068, zone='glovex', bone='Jacket'); c = q[4] + d * .030; side = np.cross(d, (0, 0, 1.)); side /= np.linalg.norm(side); fw = np.cross(side, d); G.add(ell(c, (.027, .030, .024)))
        for j in (-1, 0, 1): G.add(cone(c + side * .016 * j + d * .015, c + side * .024 * j + d * .062 + fw * .010, .0115, .0085), .008).add(cone(c + side * .024 * j + d * .062 + fw * .010, c + side * .020 * j + d * .090 + fw * .034, .0085, .003), .003, 'claw')
        G.add(cone(c + fw * .012, c + fw * .044 + d * .020, .012, .007), .008); f.sculpt(nm + 'handL', G, tris=270, weights='Jacket', dens=1.); f.mirror(nm + 'armL', nm + 'kneeL', nm + 'cuffL', nm + 'handL')
    fold = [(-.150, 1.200, .040), (-.205, 1.105, .100), (-.150, 1.075, .180), (-.020, 1.115, .205), (.085, 1.150, .185)]; f.add('foldA', limb([V3(*p) for p in fold], [.036, .036, .032, .029, .024], 8, 12), 'up', 'Jacket', line=.9); f.add('foldB', limb([V3(*p) * (-1, 1, 1) + V3(0, -.030, .012) * (i > 1) for i, p in enumerate(fold)], [.036, .036, .032, .029, .024], 8, 12), 'low', 'Jacket', line=.9)
    for nm, c, s_ in (('foldhandA', V3(.118, 1.162, .172), 1), ('foldhandB', V3(-.118, 1.132, .188), -1)):
        G = Sculpt(res=.0068, zone='glovex', bone='Jacket'); G.add(ell(c, (.030, .026, .022), (0, 34 * s_, 0)))
        for j in (-1, 0, 1): G.add(cone(c + V3(s_ * .014, .015 * j, 0), c + V3(s_ * .048, .020 * j + .006, -.026), .0110, .0085), .007).add(cone(c + V3(s_ * .048, .020 * j + .006, -.026), c + V3(s_ * .062, .018 * j, -.058), .0085, .003), .003, 'claw')
        f.sculpt(nm, G, tris=280, weights='Jacket')
    # ---- the mirror ball
    BM = rot((-24, 0, 0)); a = np.arange(0, 11) / 10 * np.pi; prof = [(BR * np.sin(v) * (1 if 0 < i < 10 else 0), -BR * np.cos(v)) for i, v in enumerate(a)]; f.add('ball', turned(prof, 20, deg=(-90, 0, 0), edge=400).at(BALL, R=BM), 'mirror', 'Jacket', dens=1.05, line=1.1)
    f.add('waist', pipe([(0, 1.150, -.095), (0, 1.130, -.150), BALL + BM @ V3(0, 0, BR * .92)], [.050, .034, .046], 9, 6), 'chrome', 'Jacket', line=.8); f.add('motor', merge(turned([(0, -.014), (.044, -.014), (.048, -.004), (.040, .012), (.030, .016), (.028, .040), (0, .044)], 12), ring((0, .058, 0), .018, .0055, 9, 4, (90, 0, 0))).at(BALL + V3(0, BR, 0) * 1.0), 'chrome', 'Jacket', line=.7)
    # ---- her own arms
    f.sleeve('upL', 'UpperArmL', [(0, .062), (.15, .067), (.45, .066), (.80, .064), (1, .056)], 'jacket', 16); g = f.seg['ForearmL']; f.sleeve('foreL', 'ForearmL', [(0, .055), (.14, .060), (.34, .062), (.60, .060), (.80, .056), (.86, .055), (1, .046)], 'jacket', 16, zones=['jacket', 'jacket', 'jacket', 'jacket', 'jacket', 'lapel', 'lapel'], dens=1.6)
    f.add('ringsL', same([g.mesh(turned([(.060, -.006), (.066, -.006), (.0675, 0), (.066, .006), (.060, .006)] + [(.060, -.006)], 14).at((0, y, 0))) for y in (.092, .166)]), 'chrome', 'ForearmL', line=.4, dens=1.2, contact=0)
    f.add('armspikesL', same([turned([(0, -.008), (.0095, -.008), (.0085, .004), (0, .030)], 5).at(g.p(.518, .059 * np.sin(b), -.059 * np.cos(b)), R=look(g.R @ V3(np.sin(b), 0, -np.cos(b)))) for b in np.arange(8) / 8 * TAU]), 'chrome', 'ForearmL', line=.4, dens=1.2, contact=0); f.mirror('upL', 'foreL', 'ringsL', 'armspikesL')
    # ---- belts, legs, platforms
    f.sculpt('hips', pelvis(w=1.0, zone='tights'), tris=800, weights='Belt'); f.add('belt', pipe([(np.sin(a_) * .182, .932, np.cos(a_) * .142 + .008) for a_ in np.arange(20) / 20 * TAU], .023, 6, 20, flat=.42, closed=True), 'dark', 'Belt', line=.8, dens=1.1); f.add('belt2', pipe([(np.sin(a_) * .194, .880 - .030 * np.sin(a_ + .4), np.cos(a_) * .156 + .008) for a_ in np.arange(20) / 20 * TAU], .019, 6, 20, flat=.42, closed=True), 'lapel', 'Belt', line=.8, dens=1.1)
    f.add('beltstuds', studs([(np.sin(a_) * .194, .932, np.cos(a_) * .154 + .008) for a_ in np.arange(20) / 20 * TAU + .157], [(np.sin(a_), 0, np.cos(a_)) for a_ in np.arange(20) / 20 * TAU + .157], .0105, .011), 'chrome', 'Belt', line=.35, dens=.9)
    f.add('buckle', plate([(-.036, .042), (.036, .042), (.009, 0), (.036, -.042), (-.036, -.042), (-.009, 0)], .018, .006).at((0, .926, .166)), 'glowpink', 'Belt', line=.8, dens=1.3)
    f.add('skirt', sheet(lambda u, v: (lambda a_: np.stack([np.sin(a_) * (.176 + .060 * v), .905 - (.120 + .035 * np.abs(np.sin(a_ * 6))) * v, np.cos(a_) * (.136 + .062 * v) + .008], 1))(u * TAU), 36, 3, .010), 'tulle', 'Belt', line=.8, dens=.8)
    leg(f, 'tights', (.082, .088, .080, .070), (.068, .072, .066, .056)); f.mirror('thighL', 'shinL'); g = f.seg['ShinL']
    f.add('shaftL', g.mesh(turned([(0, .150), (.074, .150), (.086, .142), (.090, .156), (.084, .170), (.082, .230), (.079, .310), (.077, g.L - .010), (0, g.L)], 16, zones=['chrome', 'chrome', 'chrome', 'chrome', 'boot', 'boot', 'boot', 'boot'])), 'boot', 'ShinL', contact=.5); f.mirror('shaftL')
    B = Sculpt(res=.0085, zone='boot', bone='BootL'); B.add(cone((-.130, .150, -.012), (-.130, .115, -.004), .070, .070)).add(ell((-.130, .104, .050), (.070, .050, .125)), .03).add(ell((-.131, .106, .125), (.068, .048, .068)), .02).add(box((-.130, .034, .085), (.070, .034, .100), .014), .004, 'sole').add(box((-.130, .040, -.062), (.050, .040, .034), .010), .008, 'sole').keep(plane((0, -1, 0), 0), .004); f.sculpt('bootL', B, tris=880, weights='BootL'); f.mirror('bootL')
    f.add('bootspikesL', spikes([(-.131 + .062 * np.sin(b), .100, .120 + .064 * np.cos(b)) for b in (-1.1, -.55, 0, .55, 1.1)], [(np.sin(b), .25, np.cos(b)) for b in (-1.1, -.55, 0, .55, 1.1)], .010, .034, 5), 'chrome', 'BootL', line=.5); f.mirror('bootspikesL')

    f.coat('skin', '#a77cf6', shade='#5a30b8', hi='#eadcff', rim='#ff7ad0', scuff=0, grime=0); f.coat('maw', '#6a0c3a', shade='#380620', light=0, scuff=0, grime=0, crease=0); f.coat('lip', PINK, shade='#a01058', hi='#ffffff', shine=.9, scuff=0, grime=0, ao=.4); f.coat('tooth', '#ffffff', shade='#c8a0d8', shine=.6, scuff=0, grime=0, ao=.5); f.coat('vinyl', '#2a1650', shade='#160a30', hi='#7a5ad0', shine=.9, scuff=0, grime=0, dots=.3); f.coat('labelr', ACID, shade='#6aa81a', hi='#f4ffc0', glow=.9, ao=0, scuff=0, grime=0); f.coat('shadow', PINK, shade='#a01058', hi='#ffc0e0', scuff=0, grime=0); f.coat('dark', '#2c1650', shade='#140828', hi='#8a6ae0', shine=.5, scuff=.1, grime=0); f.coat('gem', PINK, shade='#a01058', hi='#ffffff', glow=.9, ao=.2, shine=1., scuff=0, grime=0)
    f.coat('hair', '#38187c', shade='#1c0a4a', hi='#8a5af0', shine=.4, scuff=0, grime=0, crease=.8); f.coat('chrome', CHROME, shade='#6a62b0', hi='#ffffff', shine=.9, scuff=0, grime=0, ao=.6); f.coat('jacket', UV, shade='#30148a', hi='#b890ff', rim='#ff5ab8', shine=.4, scuff=.15, grime=.1); f.coat('lapel', PINK, shade='#a01058', hi='#ffc0e0', shine=.3, ao=.2, scuff=.1, grime=.1); f.coat('mesh', '#3a1c70', shade='#1c0a40', ao=.4, scuff=0, grime=0); f.coat('glowpink', '#ff4fa8', shade='#d01a78', hi='#ffffff', glow=1., ao=0, scuff=0, grime=0)
    f.coat('up', UV, shade='#30148a', hi='#b890ff', shine=.4, scuff=0, grime=0); f.coat('low', UV, shade='#30148a', hi='#b890ff', shine=.4, scuff=0, grime=0); f.coat('glovex', PINK, shade='#a01058', hi='#ffc0e0', scuff=0, grime=0); f.coat('claw', ACID, shade='#6aa81a', hi='#f8ffd0', shine=.7, scuff=0, grime=0); f.coat('mirror', '#c8d0ff', shade='#6a58c8', hi='#ffffff', shine=1., dots=.5, solid=.2, scuff=0, grime=0, ao=.5); f.coat('tights', '#4a2a9c', shade='#22105a', hi='#9a78f0', scuff=0, grime=.1); f.coat('tulle', PINK, shade='#a01058', hi='#ffc0e0', scuff=0, grime=.1); f.coat('boot', PINK, shade='#a01058', hi='#ffffff', shine=.8, scuff=.15, grime=.2); f.coat('sole', '#2c1650', shade='#140828', hi='#8a6ae0', scuff=.2, grime=.2)

    def facets(t):
        """Which tile of the ball: column, row, distance to its edge in meters."""
        q = ((t.P - BALL) @ BM) @ rot((-90, 0, 0)); th = np.arccos(np.clip(q[:, 1] / np.maximum(np.linalg.norm(q, axis=1), 1e-6), -1, 1)); ph = np.arctan2(q[:, 0], q[:, 2]); R_ = 13; r = th / np.pi * R_; j = np.clip(np.floor(r), 0, R_ - 1); n = np.maximum(4, np.round(26 * np.sin((j + .5) / R_ * np.pi))); c = (ph / TAU + .5) * n; i = np.floor(c); w = np.pi * BR / R_; d = np.minimum(.5 - np.abs(r - j - .5), 99) * w; e = (.5 - np.abs(c - i - .5)) * TAU * BR * np.sin(th) / n; return i, j, np.minimum(d, e), th, ph

    @f.under
    def cloth(t):
        x, y, z = t.P.T; hp = np.mod; i, j, d, th, ph = facets(t); m = t.at('ball'); h = np.abs(np.sin(i * 12.9898 + j * 78.233) * 43758.5453) % 1
        for lo, col in ((0, '#8f86e8'), (.22, '#c8d0ff'), (.45, '#ffffff'), (.60, '#7a4ae8'), (.72, '#ff8ad0'), (.84, '#7ff0ff'), (.93, '#e8ff9a')): t.fill(m * (h >= lo), col)
        hg = (np.abs(ph) * np.sin(th) * BR < np.abs(th - np.pi * .5) * BR * .62 + .012) * (np.abs(th - np.pi * .5) < .74); q = (t.P - BALL) @ BM; back = (np.abs(q[:, 0]) < np.abs(q[:, 1]) * .72 + .010) * (np.abs(q[:, 1]) < .088) * (q[:, 2] < 0); t.fill(m * back, PINK); t.fill(m * back * (h > .55), '#ff86c4'); t.hot = np.maximum(t.hot, m * np.maximum((h > .90) * .75, back * .70))
        for nm, P in (('uparmL', UPPER), ('lowarmL', LOWER), ('foldA', None), ('foldB', None)):
            if P is None: k = t.at(nm); P = [(-.150, 1.200, .040), (-.205, 1.105, .100), (-.150, 1.075, .180), (-.020, 1.115, .205), (.085, 1.150, .185)]; P = P if nm == 'foldA' else [(-p[0], p[1] - .030 * (i_ > 1), p[2] + .012 * (i_ > 1)) for i_, p in enumerate(P)]
            else: k = t.at(nm)
            s, _, _ = t.along(P, 90); t.fill(k * (hp(s, .078) < .036), PAPER if nm in ('uparmL', 'foldA') else PINK); t.fill(k * (hp(s, .078) < .036) * (hp(s, .078) > .029), ACID)
        a = np.arctan2(x, z); hr = t.at('hair'); bolt = np.abs(x - .040 - .022 * np.sign(np.sin(y * 42)) * np.abs(np.sin(y * 42)) ** .5 - .25 * (y - 1.86)) < .020 + .012 * (y - 1.8) * 4; t.fill(hr * bolt * (z > -.12 - (y - 1.9)), PAPER); sr = np.sin(a * 13 + 16 * (y - 1.8)); t.fill(hr * (1 - bolt * (z > -.12 - (y - 1.9))) * (sr > .80), '#5a2cc0')
        # web tights, web shirt
        for b, k_ in (('ThighL', 'thighL'), ('ShinL', 'shinL')): s, g, r = f.seg[b].of(t.P); m = t.at(k_); v = s * f.seg[b].L; n = 7; u = hp(g / TAU * n, 1) - .5; w = .050; t.fill(m * t.line(u * TAU * .08 / n, .0013), PAPER); t.fill(m * t.line(hp(v + .016 * (4 * u * u), w) - w / 2, .0013), PAPER)
        m = t.at('shirt'); u = np.arctan2(x, 1.52 - y); n = 14; e = hp(u / np.pi * n, 1) - .5; r = np.hypot(x, y - 1.52); w = .034; t.fill(m * t.line(e * np.pi * r / n, .0021), PINK); t.fill(m * t.line(hp(r + .012 * 4 * e * e, w) - w / 2, .0021), PINK); m = t.at('hips'); t.fill(m * t.line(hp(a / TAU * 14, 1) * .06 - .03, .0013), PAPER); t.fill(m * t.line(hp(y, .050) - .025, .0013), PAPER)
        m = t.at('tulle'); t.fill(m * (hp(a * 3.0 + 3 * y, .5) < .22), '#ff86c4')
        s, g, r = f.seg['UpperArmL'].of(t.P); m = t.at('upL'); q = np.mod(g / TAU * 5, 1) - .5; zz = s - .50 - .13 * (np.abs(q) * 4 - 1); t.fill(m * (np.abs(zz) < .115), PINK); t.fill(m * (np.abs(zz) < .050), PAPER); t.fill(m * t.line((np.abs(zz) - .115) * f.seg['UpperArmL'].L, .0016), INK); t.fill(m * (np.hypot(q * .075, (s - .50) * f.seg['UpperArmL'].L * 0 + (s - .78) * .27) < .010), ACID)
        s, g, r = f.seg['ForearmL'].of(t.P); m = t.at('foreL') * t.at('jacket'); v = s * f.seg['ForearmL'].L; q = hp(g / TAU * 6, 1) - .5; t.fill(m * (s > .12) * (s < .38) * (np.abs(q) < .5 - np.abs(s - .25) * 3.6), PINK); t.fill(m * (s > .68) * (s < .80) * (hp(g / TAU * 12, 1) < .5), PAPER)

    @f.over
    def art(t):
        x, y, z = t.P.T; i, j, d, th, ph = facets(t); m = t.at('ball'); t.fill(m * t.line(d, .0016), '#38187c')
        for c, r in ((V3(-.07, 1.20, -.42), .030), (V3(.06, 1.02, -.47), .022), (V3(.10, 1.19, -.38), .018)):                      # sparkle
            n = (c - BALL) / np.linalg.norm(c - BALL); t.decal(BALL + n * BR, n, r * 3.6, lambda cv: cv.put(cv.mask(star((0, 0), 5, 48, 4, jitter=0)), '#ffffff'), on='ball', depth=.05)
        for s_ in (-1,):
            c = V3(-.066, 1.704, .112); R = rot((3, -17, 0)); q = (t.P - c) @ R; r = np.hypot(q[:, 0], q[:, 1]); m = t.at('eyeL') * (q[:, 2] > -.006); v = m * (r > .030) * (r < .069); t.fill(v * t.line(np.mod(r, .0078) - .0039, .0011), '#8468d8'); an = np.arctan2(q[:, 1], q[:, 0]); t.fill(v * (np.abs(np.mod(an - .75 + np.pi / 2, np.pi) - np.pi / 2) < .20), '#a890ff'); t.fill(v * (np.abs(np.mod(an - .75 + np.pi / 2, np.pi) - np.pi / 2) < .07), '#ffffff'); t.fill(m * t.edge(np.hypot(q[:, 0] * 1.9, q[:, 1]) - .017), INK); t.fill(m * t.edge(np.hypot(q[:, 0] + .009, q[:, 1] - .010) - .0052), '#ffffff'); t.fill(m * t.line(r - .029, .0016), INK)
        t.stroke([(-.105, 1.640, .070), (-.092, 1.620, .086), (-.070, 1.612, .102)], .0032, '#5a30b8', on='head', depth=8); t.decal((.076, 1.640, .100), (.55, -.1, .85), .020, lambda cv: cv.put(cv.mask(star((0, 0), 20, 48, 5, jitter=0))), on='head', depth=.03)
        t.stitch([(-.20, 1.40, .05), (-.185, 1.36, .07)], .012, .008, .002, on='jacket')
        t.decal((0, 1.330, -.135), (0, 0, -1), .150, lambda cv: ([cv.brush([(0, 0), (46 * np.sin(a_), 46 * np.cos(a_))], 1.6, '#ff2f92') for a_ in np.arange(8) / 8 * TAU], [cv.brush([(r_ * np.sin(a_), r_ * np.cos(a_)) for a_ in np.linspace(0, TAU, 9)], 1.5, '#ff2f92', smooth=False) for r_ in (14, 27, 40)]), on='jacket', depth=.06)
        for p_ in ([(-.17, 1.02, .06), (-.12, 1.035, .10), (-.08, 1.02, .115)], [(-.155, 1.12, -.07), (-.09, 1.15, -.115), (-.03, 1.14, -.12)]): t.stroke(p_, .0034, '#24106a', on='jacket', depth=12, taper=(.2, .7))
        b = t.at('boot') * t.at('bootL'); [t.stroke([(-.160 + .003 * i_, .150 - .012 * i_, .045 + .026 * i_), (-.100 - .003 * i_, .146 - .012 * i_, .047 + .026 * i_)], .0040, PAPER, on='bootL', depth=10) for i_ in range(3)]
    return f


GLOVE = dict(base='#6a35d8', pat='web', ink2='#ff2f92', claw='#b8f22c', pad='#ff2f92', belly='#a77cf6', cuff='#2c1650', how='studs', cuff2='#dfe4fb', disc='#ff2f92', mark='diamond', ink='#17111C')
FACE = dict(zoom=.92)


def web(x, y, a, R): u = np.mod(x / .0105, 1) - .5; q = np.mod((y + .0042 * 4 * u * u) / .0115, 1) - .5; return np.clip((.00055 - np.minimum(np.abs(u) * .0105, np.abs(q) * .0115)) * 2000 + .5, 0, 1)      # noqa: E302


PATTERNS = dict(web=web)
