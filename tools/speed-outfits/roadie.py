"""ROADIE: the voice in your headset. What is left of somebody after nine hundred load-ins: cables, gaffer tape and flashlights.
Tell him apart: two flashlights like horns, the coil of cable slung across him like a life belt, plugs for hair."""
from outfitkit import *                                                                                                            # noqa: F401,F403

NIGHT, PINK, SUN, TEAL, BONE = '#6248c4', '#ff3d8b', '#ffb21e', '#18b8b0', '#fff1da'


def make():
    f = Outfit('roadie', 'ROADIE', 35, '#ffb21e', energy=2.6); H = 'AvatarHead'
    # ---- head: a knot of cable with a face in the gap
    knot = Yarn((0, 1.690, -.010), [((0, 1, .1), 0, 1, ['#7a5ee0', '#9a84f4']), ((.75, .55, .2), .035, .055, [PINK, '#ff78b0']), ((-.7, .62, -.1), .050, .050, [SUN, '#ffd060']), ((.12, .95, -.55), .075, .042, [NIGHT, TEAL]), ((.05, .80, .70), -.098, .034, [SUN, PINK])], .0235)
    S = Sculpt(res=.0076, zone='cable', bone=H); S.add(ell((0, 1.700, -.012), (.142, .148, .150))).add(ell((0, 1.585, .035), (.112, .072, .105)), .035).add(cone((0, 1.450, -.012), (0, 1.60, -.012), .070, .085), .03); S.disp(lambda P: knot.relief(P) * ss(1.50, 1.56, P[:, 1]))
    S.cut(extrude((0, 1.710, .15), [(-.126, .036), (-.06, .058), (.06, .056), (.124, .036), (.116, -.040), (.05, -.052), (-.05, -.052), (-.118, -.040)], .080, .010), .008, 'void'); S.cut(extrude((0, 1.590, .15), [(-.100, .042), (0, .022), (.100, .042), (.092, -.006), (.045, -.036), (0, -.043), (-.045, -.036), (-.092, -.006)], .085, .006), .008, 'maw')
    f.sculpt('head', S, tris=2500, weights=H, dens=1.1)
    top = [(x, 1.612 + .016 * (x / .08) ** 2) for x in np.linspace(-.076, .076, 7)]; f.add('jacks', same([plug((x, y, .108 - x * x * 3), (x * .8, -1, .18), .0098, .040) for x, y in top]), 'steel', H, line=.35, dens=1.5, contact=.35)
    f.add('unders', same([plug((x, 1.553 + .012 * (x / .06) ** 2, .104 - x * x * 3), (x * .6, 1, .14), .0092, .031) for x in np.linspace(-.056, .056, 6)]), 'steel', H, line=.35, dens=1.5, contact=.35)
    f.eye('eyeL', (-.060, 1.714, .104), .064, H, deg=(0, -4, 0), iris='#ffb21e', pupil=.36, irisr=.56, lid=PINK, lidopen=34, lidtilt=-12, both=False, glow=.55, dens=1.4, veins=6)
    LR = rot((0, 5, 0)); LC = V3(.058, 1.712, .070); f.add('lens', turned([(0, 0), (.054, 0), (.054, .030), (.060, .034), (.060, .056), (.054, .060), (.050, .078), (.043, .080), (.040, .064), (0, .060)], 18, deg=(90, 0, 0), zones=['dark', 'dark', 'dark', 'sun', 'dark', 'dark', 'dark', 'dark', 'glass'], shape=lambda a, y: 1 + .025 * np.sign(np.sin(a * 9)) * (.032 < y < .058)).at(LC, R=LR), 'dark', H, dens=1.5, line=.8)
    f.add('browL', pipe([(-.128, 1.782, .112), (-.066, 1.806, .150), (-.004, 1.780, .150)], [.008, .015, .009], 5, 5), 'tape', H, line=.6)
    # ---- headset: cups, band, boom
    f.add('band', pipe([(.158 * np.cos(a), 1.705 + .165 * np.sin(a), -.012) for a in np.linspace(.12, np.pi - .12, 11)], .014, 6, 18, flat=2.0, up=(0, 0, 1)), 'dark', H, line=.9); f.add('cupL', merge(turned([(0, 0), (.050, 0), (.058, .010), (.058, .026), (.048, .034)], 14, deg=(0, 0, 90)).at((-.134, 1.695, -.012)).zoned('pad'), turned([(0, .030), (.054, .030), (.056, .044), (.040, .058), (.022, .060), (0, .058)], 14, deg=(0, 0, 90)).at((-.134, 1.695, -.012))), 'sun', H, dens=1.1); f.mirror('cupL')
    f.add('boom', pipe([(-.178, 1.668, .020), (-.190, 1.600, .100), (-.130, 1.548, .180), (-.070, 1.548, .205)], .0065, 5, 12), 'dark', H, line=.7); f.add('foam', globe((-.046, 1.550, .208), (.030, .021, .021), 9, 6), 'pad', H, line=.8); f.add('led', globe((-.197, 1.695, -.012), (.010, .020, .020), 8, 5), 'led', H, line=.6, contact=0)

    # ---- flashlights
    def torch(L=.17, r=.0215): return turned([(0, 0), (r * .92, 0), (r, .010), (r, L * .60), (r * 1.55, L * .78), (r * 1.70, L * .82), (r * 1.70, L * .97), (r * 1.50, L), (r * 1.40, L * .955), (0, L * .955)], 12, zones=['torch', 'torch', 'torch', 'torch', 'sun', 'sun', 'sun', 'sun', 'beam'])
    TR = look((-.66, .62, .52)); f.add('torchL', torch(.285, .029).at((-.090, 1.790, -.035), R=TR), 'torch', H, dens=1.1); f.mirror('torchL'); f.add('strapL', merge(ring((0, 0, 0), .0290, .007, 10, 4, sq=.45).at(V3(-.090, 1.790, -.035) + TR @ V3(0, .060, 0), R=TR), ring((0, 0, 0), .0290, .007, 10, 4, sq=.45).at(V3(-.090, 1.790, -.035) + TR @ V3(0, .092, 0), R=TR)), 'tape', H, line=.5); f.mirror('strapL')
    # ---- hair: loose ends with plugs
    rng = np.random.default_rng(4); hair, ends = [], []
    for i, a in enumerate(np.linspace(-1.9, 1.9, 9)):
        q = np.pi + a * .82; d = V3(np.sin(q), 0, np.cos(q)); L = .20 + .09 * rng.random(); p0 = V3(0, 1.735 + .06 * np.cos(a * 1.1), -.012) + d * .125; p1 = p0 + d * .085 + V3(0, .030, 0); p2 = p0 + d * .135 + V3(0, -L * .50, 0); p3 = p0 + d * (.17 + .07 * rng.random()) + V3(0, -L * .95, 0); hair.append((pipe([p0, p1, p2, p3], .0130, 5, 8), i % 3)); ends.append(plug(p3, p3 - p2 + V3(0, -.02, 0), .0135, .062))
    for k, z in enumerate(('hairA', 'hairB', 'hairC')): f.add(z, merge(*[m for m, j in hair if j == k]), z, H, line=.75)
    f.add('ends', same(ends), 'steel', H, line=.6, dens=1.1, contact=.4)
    # ---- body: wound cable in a hi-vis vest
    B = torso(w=1.04, belly=.035, zone='cable'); wound = Yarn((0, 1.20, 0), [((.06, 1, .05), 0, 9, [NIGHT, NIGHT, '#8168e0', NIGHT, TEAL]), ((.55, .80, .1), .03, .075, [NIGHT, PINK, NIGHT])], .026); B.disp(lambda P: wound.relief(P, .005) * ss(1.46, 1.42, P[:, 1])); f.sculpt('trunk', B, tris=1700, weights='Jacket'); f.lid(B, 'vest')
    V = torso(w=1.04, belly=.035, zone='vest', res=.009)

    def half(u, v): y = 1.450 - .50 * v; x0 = .062 + .020 * v + .012 * np.sin(v * 9); return (-(x0 + (.182 - x0) * u), y)
    f.add('vestL', patch(V, half, 4, 8, .020, .010), 'vest', 'Jacket', line=.9); f.add('vestR', patch(V, lambda u, v: (lambda q: (-q[0], q[1]))(half(u, v)), 4, 8, .020, .010), 'vest', 'Jacket', line=.9); f.add('vestback', patch(V, lambda u, v: ((u - .5) * .37, 1.462 - .51 * v), 8, 8, .020, .010, way=(0, 0, 1)), 'vest', 'Jacket', line=.9)
    # ---- the coil, right shoulder to left hip
    CR = rot((8, 0, 0)) @ rot((0, 0, -58)); coil = []
    for i, (o, k, w) in enumerate(((-.036, 1.02, 0), (-.012, 1.08, .008), (.014, 1.06, -.006), (.038, 1.0, .004), (.004, 1.13, 0))):
        # two closed pieces: the wearer does not see what is above y 1.435, and an open cut there would show him the black inside of the ink
        q = np.array([V3(.012, 1.215, .004) + CR @ V3((.335 + .030 * (np.cos(a) < 0)) * k * np.cos(a) + .006 * np.sin(5 * a + i), o + .008 * np.sin(3 * a + 2 * i), (.172 + w) * k * np.sin(a)) for a in np.arange(96) / 96 * TAU]); high = q[:, 1] > 1.408; j = int(np.flatnonzero(high & ~np.roll(high, 1))[0]); q, high = np.roll(q, -j, 0), np.roll(high, -j); m = int(high.sum()); assert high[:m].all()
        low = q[m:]; up = np.flatnonzero(q[:m, 1] > 1.464); pts = np.concatenate([q[-2:-1], q[up[np.linspace(0, len(up) - 1, 8).round().astype(int)]], q[m + 1:m + 2]])
        # the high piece: a thin end inside the low one, and from the second ring on all of it above the line
        coil += [pipe(pts, [.011] + [.0205] * 8 + [.011], 6, 10, smooth=False).zoned('coil' + 'ABC'[i % 3]), pipe(low[::4], .0205, 6, 20).zoned('coil' + 'ABC'[i % 3])]
    f.add('coil', merge(*coil), 'coilA', 'Jacket', line=.8, dens=.85)
    ties = []
    for a in (.9, 2.02, 4.4): p = V3(.012, 1.215, .004) + CR @ V3(.330 * np.cos(a), 0, .186 * np.sin(a)); T = CR @ V3(-.30 * np.sin(a), 0, .18 * np.cos(a)); ties.append(turned([(0, -.024), (.048, -.024), (.054, -.018), (.054, .018), (.048, .024), (0, .024)], 10).at(p, R=look(T)))
    f.add('ties', same(ties), 'tape', 'Jacket', line=.6, dens=1.1); f.add('coilplug', plug((-.145, .985, .150), (-.35, -1, .25), .020, .095), 'steel', 'Jacket', line=.7)
    # ---- the rack on his back
    f.add('rack', merge(rounded((.250, .290, .120), .016, (4, 0, 0), (0, 1.225, -.205)).zoned('case'), *[globe((x, y, z), (.020, .020, .020), 6, 4).zoned('steel') for x in (-.120, .120) for y, z in ((1.365, -.150), (1.365, -.255), (1.085, -.170), (1.085, -.275))]), 'case', 'Jacket', dens=.95)
    f.add('dials', merge(turned([(0, 0), (.062, 0), (.066, .008), (.058, .014), (.050, .010), (.016, .004), (0, .006)], 14, zones=['steel', 'steel', 'steel', 'steel', 'cone', 'cone'], deg=(-90, 0, 0)).at((-.045, 1.190, -.268), (4, 0, 0)), *[turned([(0, 0), (.015, 0), (.013, .016), (0, .018)], 8, deg=(-90, 0, 0)).at((x, 1.305, -.262)).zoned('sun') for x in (-.09, -.05, -.01)]), 'sun', 'Jacket', line=.6, dens=1.1)
    f.add('meter', rounded((.080, .046, .014), .005, (4, 0, 0), (.066, 1.300, -.262)), 'led', 'Jacket', line=.7, dens=1.4, contact=.5); f.add('leds', same([globe((.070, 1.240 - .030 * i, -.270 + .002 * i), (.013, .010, .009), 7, 4) for i in range(4)]), 'led', 'Jacket', line=.5, dens=1.2, contact=0)
    f.add('mast', merge(wire([(.105, 1.35, -.21), (.125, 1.52, -.225), (.15, 1.70, -.245)], .0055, 5, 5).zoned('dark'), globe((.152, 1.715, -.246), (.015, .015, .015), 7, 5).zoned('pad')), 'dark', 'Jacket', line=.7)
    # ---- a stage lamp on a bent pole, over his shoulder
    LP = V3(-.330, 1.850, -.120); LM = look((-.10, -.26, 1)); f.add('pole', pipe([(-.100, 1.330, -.215), (-.165, 1.560, -.260), (-.285, 1.735, -.245), (-.328, 1.846, -.185)], .0120, 6, 9), 'dark', 'Jacket', line=.8)
    f.add('par', turned([(0, -.090), (.030, -.088), (.052, -.070), (.060, -.020), (.066, .066), (.074, .070), (.074, .084), (.062, .086), (.058, .060), (0, .068)], 14, zones=['dark', 'dark', 'pad', 'pad', 'sun', 'sun', 'sun', 'sun', 'beam']).at(LP, R=LM), 'pad', 'Jacket', line=.9, dens=1.1)
    f.add('doors', same([plate([(-.052, 0), (.052, 0), (.074, .072), (-.074, .072)], .009, .003).at((0, .068, 0)).at((0, 0, .080), R=rot((42, 0, 0))).at((0, 0, 0), R=rot((0, 0, 90 * i))).at(LP, R=LM @ rot((-90, 0, 0))) for i in range(4)]), 'dark', 'Jacket', line=.8, contact=.4)
    # ---- pass on a string, badge
    f.add('string', pipe([(-.060, 1.462, .080), (.030, 1.38, .150), (.072, 1.310, .172), (.082, 1.38, .145), (.070, 1.462, .070)], .0045, 4, 12), 'pad', 'Jacket', line=.4); f.add('pass', plate([(-.032, -.044), (.032, -.044), (.032, .044), (-.032, .044)], .008, .003).at((.075, 1.262, .186), (2, 14, -6)), 'pass', 'ChestPlate', line=.7, dens=1.8)
    # ---- arms
    AR_ = f.seg['ForearmL']
    f.sleeve('upL', 'UpperArmL', [(0, .063), (.10, .067), (.24, .070), (.36, .068), (.42, .061), (.60, .059), (.80, .061), (1, .056)], 'shirt', 16, zones=['shirt', 'shirt', 'shirt', 'shirt', 'cable', 'cable', 'cable', 'cable'][:7] + ['cable']); f.mirror('upL')
    f.sleeve('foreL', 'ForearmL', [(0, .055), (.14, .060), (.30, .064), (.50, .063), (.70, .058), (.86, .053), (1, .046)], 'cable', 16, dens=1.6); f.mirror('foreL')
    f.add('bandL', AR_.mesh(turned([(0, .070), (.066, .070), (.0705, .074), (.0705, .100), (.066, .104), (0, .104)], 14)), 'tape', 'ForearmL', line=.6, dens=1.4); f.mirror('bandL'); f.add('wristlight', AR_.mesh(torch(.105, .0135).at((-.074, .066, 0))), 'torch', 'ForearmL', line=.6, dens=1.5)
    f.add('wristlight2', f.seg['ForearmR'].mesh(torch(.105, .0135).at((.074, .066, 0))), 'torch', 'ForearmR', line=.6, dens=1.5)
    # ---- belt: rolls of tape on a hook, a pouch, a tail of cable
    f.sculpt('hips', pelvis(w=1.05), tris=800, weights='Belt', contact=.2); f.add('belt', pipe([(np.sin(a) * .190, .930, np.cos(a) * .152 + .012) for a in np.arange(20) / 20 * TAU], .022, 6, 20, flat=.42, closed=True), 'dark', 'Belt', line=.8, dens=1.1)
    roll = lambda R, w: turned([(R * .58, -w), (R * .96, -w), (R, -w * .8), (R, w * .8), (R * .96, w), (R * .58, w), (R * .55, 0), (R * .58, -w)], 16)                                         # noqa: E731
    for n, z, p, d, R, w in (('rollA', 'tape', (-.262, .815, .020), (0, 0, 82), .078, .024), ('rollB', 'rollpink', (-.232, .790, -.110), (20, 0, 78), .062, .020), ('rollC', 'rollsun', (.252, .820, -.060), (-12, 0, 96), .068, .022)): f.add(n, roll(R, w).at(p, d), z, 'Belt', line=.85, dens=1.)
    f.add('hooks', merge(ring((-.232, .885, .020), .030, .006, 10, 5, (90, 0, 0)), ring((-.212, .860, -.105), .028, .006, 10, 5, (90, 0, 0)), ring((.222, .890, -.060), .028, .006, 10, 5, (90, 0, 0))), 'steel', 'Belt', line=.5); f.add('pouch', merge(rounded((.050, .115, .110), .014, (0, 12, -4), (.222, .845, .070)), rounded((.056, .040, .116), .012, (0, 12, -4), (.224, .892, .072))), 'moss', 'Belt', line=.9)
    f.add('buckle', merge(rounded((.066, .050, .016), .006, None, (0, .930, .172)), globe((0, .930, .180), (.014, .014, .008), 8, 4)), 'sun', 'Belt', line=.7, dens=1.4); f.add('tail', pipe([(.06, .90, -.150), (.09, .80, -.215), (.04, .66, -.235), (.10, .54, -.215), (.08, .45, -.25)], .0125, 6, 16), 'hairB', 'Belt', line=.8); f.add('tailplug', plug((.08, .455, -.25), (-.1, -1, -.25), .017, .080), 'steel', 'Belt', line=.7)
    # ---- shorts, cable legs, tape knees, boots
    f.sleeve('thighL', 'ThighL', [(0, .090), (.25, .104), (.55, .108), (.66, .110), (.69, .104), (.72, .080), (.86, .078), (1, .072)], 'moss', 18, zones=['moss', 'moss', 'moss', 'moss', 'moss', 'cable', 'cable', 'cable'], dens=1., shape=lambda a, y: 1 + .025 * np.sin(a * 4 + y * 30) * (y < .27)); T = f.seg['ThighL']; f.add('cargoL', T.mesh(merge(rounded((.040, .125, .105), .012, (0, 0, 0), (-.105, .165, 0)), rounded((.046, .036, .111), .010, (0, 0, 0), (-.106, .108, 0)))), 'moss', 'ThighL', line=.8); f.mirror('thighL', 'cargoL')
    f.sleeve('shinL', 'ShinL', [(0, .073), (.20, .078), (.50, .074), (.66, .070), (.80, .062), (1, .055)], 'cable', 16, dens=1.); g = f.seg['ShinL']; f.add('kneeL', g.mesh(turned([(0, .020), (.080, .020), (.086, .028), (.087, .085), (.081, .094), (0, .094)], 14)), 'tape', 'ShinL', line=.8, contact=.5); f.add('shaftL', g.mesh(turned([(0, .272), (.078, .272), (.088, .278), (.088, .296), (.080, .304), (.077, .355), (.075, g.L - .010), (0, g.L)], 16, zones=['pad', 'pad', 'pad', 'pad', 'boot', 'boot', 'boot'])), 'boot', 'ShinL', contact=.5); f.mirror('shinL', 'kneeL', 'shaftL')
    f.sculpt('bootL', boot(w=1.06, l=1.05, toe=.010), tris=850, weights='BootL'); f.mirror('bootL')

    f.coat('pants', '#7d8c2e', shade='#3c4a24', grime=.2); f.coat('cable', NIGHT, shade='#2e1c70', hi='#c0b4ff', ao=.45, dots=.35, scuff=0, grime=.1, crease=0, shine=.3); f.coat('void', '#3a1f66', shade='#1a0c38', light=0, scuff=0, grime=0, crease=0); f.coat('maw', '#a8144e', shade='#5a0a30', light=0, scuff=0, grime=0, crease=0); f.coat('steel', '#eef2fb', shade='#8288b4', hi='#ffffff', shine=.8, scuff=.1, grime=0); f.coat('gold', '#ffd84a', shade='#c8781a', hi='#fffbd0', ao=.4, shine=.6, scuff=0, grime=0)
    f.coat('dark', '#35264f', shade='#160e26', hi='#9a86d8', shine=.4, scuff=.15, grime=.1); f.coat('sun', SUN, shade='#c0521a', hi='#fff0a8', shine=.35, scuff=.2, grime=.1); f.coat('glass', '#5ff0ff', shade='#1a86c8', hi='#ffffff', glow=.85, scuff=0, grime=0, shine=1., ao=0); f.coat('beam', '#fff6c8', shade='#ffe07a', hi='#ffffff', glow=1., ao=0, dots=0, scuff=0, grime=0); f.coat('led', '#59ff7a', shade='#149a4a', hi='#eaffea', glow=1., ao=0, scuff=0, grime=0)
    f.coat('pad', PINK, shade='#8f1560', hi='#ffb0d4', scuff=.1, grime=.1); f.coat('tape', '#c9cede', shade='#737aa4', hi='#ffffff', shine=.5, scuff=.25, grime=.25); f.coat('torch', '#e8412a', shade='#7a1233', hi='#ffb090', shine=.6, scuff=.25, grime=.1); f.coat('vest', '#ff7a1a', shade='#b0321e', hi='#ffd08a', scuff=.1, grime=.25); f.coat('shirt', '#ff7a1a', shade='#b0321e', hi='#ffd08a', scuff=.1, grime=.2); f.coat('case', '#2f7f86', shade='#123c56', hi='#8fe6da', shine=.3, scuff=.4, grime=.2); f.coat('cone', '#2a1a40', shade='#120a20', scuff=0); f.coat('pass', BONE, shade='#c0a0a8', scuff=0, grime=.1)
    f.coat('hairA', PINK, shade='#8f1560', hi='#ffc0dc', shine=.3, scuff=0); f.coat('hairB', NIGHT, shade='#2e1c70', hi='#c0b4ff', shine=.3, scuff=0); f.coat('hairC', SUN, shade='#b0521a', hi='#fff0a8', shine=.3, scuff=0); f.coat('coilA', SUN, shade='#b0521a', hi='#fff0a8', shine=.3, scuff=.1); f.coat('coilB', NIGHT, shade='#2e1c70', hi='#c0b4ff', shine=.3, scuff=0); f.coat('coilC', PINK, shade='#8f1560', hi='#ffc0dc', shine=.3, scuff=.1)
    f.coat('moss', '#7d8c2e', shade='#3c4a24', hi='#d2dc78', scuff=.2, grime=.3); f.coat('boot', '#7a4a2e', shade='#3a1a22', hi='#e8a870', shine=.3, scuff=.35, grime=.5); f.coat('hazard', '#ffc928', shade='#b0601a', hi='#fff3a8', shine=.4, scuff=.4, grime=.2); f.coat('rollpink', PINK, shade='#8f1560', scuff=.1); f.coat('rollsun', TEAL, shade='#0c5f7c', scuff=.1); f.coat('lidL', PINK, shade='#8f1560', scuff=0)

    @f.under
    def wind(t):
        knot.paint(t, t.at('head') * t.at('cable'), .06); wound.paint(t, t.at('trunk'), .09); c3 = [NIGHT, NIGHT, '#8168e0', NIGHT, TEAL]
        for b, k, cols in (('UpperArmL', 'upL', c3), ('ForearmL', 'foreL', [NIGHT, PINK, NIGHT, '#8168e0', SUN]), ('ThighL', 'thighL', c3), ('ShinL', 'shinL', [NIGHT, NIGHT, '#8168e0', TEAL])): s, a, r = f.seg[b].of(t.P); cord(t, t.at(k) * t.at('cable'), s * f.seg[b].L + a / TAU * .021, .021, cols, seed=len(k))
        x, y, z = t.P.T; b = t.at('bootL') * t.at('boot'); toe = b * (z > .118 + .012 * np.cos((np.abs(x) - .13) * 40)); t.fill(toe, '#ffc928'); t.fill(toe * (np.mod(np.abs(x) + y * .8, .044) < .022), '#2a1a40'); t.fill(b * t.line(z - .118 - .012 * np.cos((np.abs(x) - .13) * 40), .003), INK); v = t.at('vest'); n = t.noise(14, 2, 5)
        for a, b in ((1.300, 1.255), (1.060, 1.015)): m = v * (y < a) * (y > b); t.fill(v * (y < a + .008) * (y > b - .008), '#ffe04a'); t.fill(m, '#eef2ff'); t.fill(m * (np.mod(x + y, .016) < .005), '#b8c0e0')
        s, a, r = f.seg['UpperArmL'].of(t.P); m = t.at('shirt'); t.fill(m * (s > .20) * (s < .32), '#ffe04a'); t.fill(m * (s > .225) * (s < .295), '#eef2ff')
        for z_, ax in (('hairA', None),): pass

    @f.over
    def art(t):
        x, y, z = t.P.T; n = t.noise(20, 3, 6)
        for k in ('tape', 'rollpink', 'rollsun'): t.fill(t.at(k) * ss(.70, .72, t.noise(34, 2, 12)) * .6, '#ffffff')
        g = f.seg['ForearmL']; s, a, r = g.of(t.P); m = t.at('bandL'); t.stroke([g.p(.36 + .01 * np.sin(k * 3), .071 * np.sin(k), -.071 * np.cos(k)) for k in np.linspace(-3, 3, 14)], .0016, '#4a4f78', on='bandL', depth=8)
        t.decal((.075, 1.262, .19), (.24, .03, 1), .064, lambda cv: (cv.put(cv.rect(-50, 50, 22, 70), '#ff3d8b'), cv.put(cv.mask(ellipse((0, -6), 24)), INK), cv.put(cv.mask(ellipse((0, -6), 19)), '#4a3580'), cv.put(cv.mask(ellipse((-8, -2), 6)), '#ffb21e'), cv.put(cv.mask(ellipse((8, -2), 6)), '#5ff0ff'), cv.brush([(-28, -44), (28, -46)], 4), cv.brush([(-28, -56), (10, -57)], 4)), on='pass', depth=.03)
        t.decal((.066, 1.300, -.272), (0, .07, -1), (.078, .044), lambda cv: (cv.put(cv.rect(-50, 50, -30, 30), '#eaffb0'), cv.brush([(-38, -8), (0, 14), (38, -8)], 3), cv.brush([(4, -24), (22, 10)], 4, '#e8412a'), [cv.brush([(u, 4 + 8 * (1 - (u / 40) ** 2)), (u, 14 + 8 * (1 - (u / 40) ** 2))], 2) for u in (-30, -15, 0, 15, 30)]), on='meter', depth=.03)
        c = t.at('case'); t.stroke([(-.12, 1.255, -.27), (.12, 1.255, -.27)], .0035, INK, on='rack', depth=8, taper=(0, 0)); t.fill(c * ss(.64, .66, t.noise(9, 2, 15)) * (z < -.25), '#ff3d8b'); t.fill(t.at('cone') * t.line(np.mod(np.hypot(x + .045, y - 1.19), .014) - .007, .002), '#7a5ab8')
        t.fill(t.at('cable') * t.at('head') * 0, INK)
        for sx in (0,): t.stroke([(-.085, 1.648, .135), (-.10, 1.625, .13), (-.095, 1.60, .128)], .004, INK, on='head')
        b = t.at('moss'); t.fill(b * ss(.62, .64, t.noise(12, 2, 21)) * .8, '#5f6e26'); [t.stroke([(-.135 - .004 * i, .155 - .022 * i, .060 + .030 * i), (-.095 + .004 * i, .150 - .022 * i, .068 + .030 * i)], .0045, '#ffb21e', on='bootL', depth=10) for i in range(3)]
        t.stitch([V3(x_, y_, z_) for x_, y_, z_ in ((-.066, 1.42, .13), (-.072, 1.25, .165), (-.078, 1.05, .175))], .018, .010, .0022, '#ffe04a', on='vestL')
    return f


GLOVE = dict(base='#f0a030', pat='tapes', ink2='#e4e8f4', claw='#6248c4', pad='#ff3d8b', belly='#ffd28a', cuff='#ff7a1a', how='stripes', cuff2='#eef2ff', disc='#18b8b0', mark='bolt', ink='#17111C')
FACE = dict(zoom=.86)


def tapes(x, y, a, R): return np.clip((.0058 - np.abs(np.mod(y + .012 + .002 * np.sin(x * 160), .046) - .023)) * 1200 + .5, 0, 1)      # noqa: E302


PATTERNS = dict(tapes=tapes)
