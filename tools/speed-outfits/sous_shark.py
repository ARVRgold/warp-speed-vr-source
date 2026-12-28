"""SOUS SHARK: a hammerhead who works the line. Burnt whites, a hat with a bite in it, oven mitts, more knives than the kitchen owns.
Tell him apart: the T of the hammer under the tall hat, the fin through the back of the jacket, the tail."""
from outfitkit import *                                                                                                            # noqa: F401,F403


def make():
    f = Outfit('sous_shark', 'SOUS SHARK', 36, '#ff4a26', energy=2.4)
    # ---- head: the hammer
    H = 'AvatarHead'; S = Sculpt(res=.0078, zone='skin', bone=H)
    S.add(ell((0, 1.655, -.015), (.112, .125, .140))).add(cone((0, 1.475, -.012), (0, 1.60, -.01), .074, .088), .05)
    S.add(tube([(-.285, 1.752, .030), (-.17, 1.748, .085), (0, 1.742, .118), (.17, 1.748, .085), (.285, 1.752, .030)], [.052, .050, .060, .050, .052], 22), .055)
    S.add(ell((0, 1.655, .085), (.118, .085, .078)), .05).add(ell((0, 1.568, .062), (.098, .046, .098)), .03, 'belly')
    S.cut(extrude((0, 1.622, .15), [(-.104, .040), (-.05, .022), (0, .017), (.05, .022), (.104, .040), (.088, -.018), (.045, -.042), (0, -.049), (-.045, -.042), (-.088, -.018)], .105, .006), .010, 'maw')
    S.pair(ball((-.030, 1.700, .192), .011), 0, 'maw', op=1)                                                                       # nostrils
    f.sculpt('head', S, tris=2600, weights=H, dens=1.15)
    top = [(x, 1.6435 - .017 * (1 - (x / .1) ** 2) + .010, .158 - x * x * 5.2) for x in np.linspace(-.088, .088, 9)]; low = [(x, 1.578 + .036 * (x / .085) ** 2 - .002, .150 - x * x * 5.0) for x in np.linspace(-.070, .070, 8)]
    f.add('teeth', teeth(top, 9, .036, (0, -1, .10), .0125, 3, .30, k=5), 'tooth', H, line=.45, contact=.6, dens=1.2); f.add('unders', teeth(low, 8, .030, (0, 1, .10), .011, 5, .30, k=5), 'tooth', H, line=.45, contact=.6, dens=1.2)
    f.add('goldtooth', horn((.034, 1.646, .156), (.036, 1.600, .160), .0125, n=5, rows=2, flat=.7), 'gold', H, line=.5)
    f.eye('eyeL', (-.285, 1.752, .052), .058, H, deg=(2, -16, 0), iris='#ffb81f', pupil=.36, irisr=.60, slit=.55, lid='#0f8f92', lidopen=22, lidtilt=-22, glow=.35, dens=1.5, n=14, veins=5)
    f.add('browL', pipe([(-.225, 1.795, .100), (-.29, 1.822, .080), (-.352, 1.828, .035)], [.012, .019, .009], 5, 5), 'dark', H, line=.6); f.mirror('browL')
    f.add('gillflap', same([sheet(lambda u, v, k=k: np.stack([-.092 + .004 * k - .010 * np.sin(np.pi * v) + 0 * u, 1.515 + .085 * v, -.055 + .030 * k + .022 * u], 1), 2, 3, .008) for k in range(3)]), 'skin', H, line=.4); f.mirror('gillflap')
    # ---- hat: tall, burnt, bitten
    HR = rot((-9, 0, 9)); HC = V3(.012, 1.805, -.005); hq = lambda *v: HC + HR @ V3(*v)                                             # noqa: E731
    f.add('band', turned([(0, -.030), (.112, -.030), (.120, -.022), (.121, .045), (.114, .054), (0, .054)], 20).at(HC, R=HR), 'hat', H, dens=1.1)
    S = Sculpt(res=.0085, zone='hat', bone=H); S.add(cone(hq(0, .04, 0), hq(0, .16, 0), .102, .118))
    for i in range(7): a = i / 7 * TAU + .3; r = .064 + .010 * np.sin(i * 2.4); S.add(ball(hq(.098 * np.sin(a), .195 + .012 * np.cos(i * 1.7), .098 * np.cos(a)), r), .012)
    S.add(ball(hq(0, .225, 0), .085), .02)
    for a, y, r in ((.95, .225, .030), (.62, .262, .032), (.36, .292, .030), (1.25, .185, .026)): S.cut(ball(hq(.165 * np.sin(a), y, .165 * np.cos(a)), r * 1.25), .003, 'coal')
    f.sculpt('toque', S, tris=1500, weights=H)
    # ---- jacket
    S = torso(w=1.12, belly=.060); S.add(torus((0, 1.478, -.010), .083, .021, (8, 0, 0)), .008).welt(extrude((.035, 1.2, .1), [(-.075, -.4), (-.070, .12), (-.045, .27), (.2, .27), (.2, -.4)], .2), .006, .010)
    for x, w in ((-.13, .020), (-.055, .026), (.03, .022), (.115, .024), (.16, .02)):
        for z in (.13, -.13): S.cut(cone((x, .84, z), (x + .01, .905 + w, z), w * 1.2, .002), .004)
    f.sculpt('coat', S, tris=3300, weights='Jacket'); f.lid(S, 'coat')
    f.add('lapel', patch(S, lambda u, v: (.078 + .062 * (1 - v) * u + .012 * v, 1.425 - .175 * v - .03 * u * (1 - v), .012 * u * (1 - v)), 4, 5, .005, .008), 'check', 'Jacket', line=.7, dens=1.2); f.add('pocket', patch(S, quad((-.138, 1.290), (-.062, 1.296), (-.066, 1.205), (-.134, 1.200)), 4, 4, .004, .009), 'coat', 'Jacket', line=.7)
    f.add('towel', patch(S, lambda u, v: (-.125 + .045 * u + .010 * np.sin(v * 5), 1.300 - .165 * v, .012 + .004 * np.sin(u * 9)), 5, 6, .006, .007), 'check', 'Jacket', line=.6, dens=1.2)
    f.add('buttons', same([turned([(0, -.006), (.0155, -.006), (.0165, .002), (.011, .008), (0, .009)], 9).at(p, R=look(nr)) for p, nr in [S.ray((x, y, .5), (0, 0, -1)) for y in (1.345, 1.245, 1.145, 1.045) for x in (-.030, .072)]]), 'copper', 'Jacket', line=.6, dens=1.5)
    f.add('scarf', pipe([(.105 * np.sin(a), 1.492 - .020 * np.cos(a), -.010 + .100 * np.cos(a)) for a in np.arange(12) / 12 * TAU], .022, 7, 24, closed=True, shape=lambda a: 1 + .12 * np.sin(a * 3)), 'red', 'Jacket', line=.8)
    f.add('knot', merge(globe((.0, 1.459, .108), (.026, .022, .019), 8, 5), plate([(-.010, .008), (.010, .008), (.036, -.070), (.012, -.060), (-.004, -.078)], .012, .004).at((.012, 1.4245, .120), (-14, 8, 16)), plate([(-.010, .008), (.010, .008), (.010, -.062), (-.010, -.052), (-.030, -.060)], .012, .004).at((-.012, 1.4245, .118), (-12, -10, -18))), 'red', 'Jacket', line=.4, contact=0)
    fin = [(.0, -.150), (.045, -.115), (.110, -.080), (.170, -.020), (.215, .060), (.250, .150), (.262, .215), (.215, .205), (.140, .160), (.070, .125), (.0, .105)]; f.add('fin', plate(fin, .034, .013).at((0, 1.285, -.095), R=rot((0, 90, 0))), 'skin', 'Jacket', dens=.9)
    f.add('rip', plate([(-.030, -.135), (-.018, -.09), (-.036, -.04), (-.022, .02), (-.034, .07), (-.010, .135), (.012, .125), (.034, .06), (.020, .01), (.038, -.05), (.020, -.10), (.024, -.14)], .014, .005, dome=.010).at((0, 1.275, -.122), (-4, 180, 0)), 'coal', 'Jacket', line=.4)
    f.add('badge', plate([(np.sin(a) * .036, np.cos(a) * .030 + .006 * np.cos(2 * a)) for a in np.arange(12) / 12 * TAU], .010, .004, dome=.006).at((-.095, 1.345, .128), (-8, -30, 0)), 'badge', 'ChestPlate', line=.7, dens=1.6)
    f.add('thermo', merge(turned([(0, -.012), (.007, -.012), (.007, .070), (0, .074)], 7).at((.120, 1.262, .122), (8, 0, 6)), globe((.123, 1.335, .133), (.017, .017, .010), 9, 5)), 'copper', 'ChestPlate', line=.6, dens=1.5)
    # ---- arms: rolled whites, mitts up to the elbow
    fold = lambda k, n=3: (lambda a, y: 1 + k * np.sin(a * n + y * 70))                                                             # noqa: E731
    f.sleeve('upL', 'UpperArmL', [(0, .066), (.12, .073), (.30, .073), (.52, .069), (.64, .074), (.70, .078), (.78, .077), (.86, .070), (1, .060)], 'coat', 16, shape=fold(.035)); f.mirror('upL')
    f.sleeve('foreL', 'ForearmL', [(0, .056), (.12, .059), (.26, .061), (.30, .069), (.36, .071), (.42, .066), (.60, .060), (.80, .054), (.90, .052), (1, .046)], 'mitt', 16, zones=['coat', 'coat', 'coat', 'trim', 'trim', 'mitt', 'mitt', 'mitt', 'mitt', 'mitt'][:9] + ['mitt'], dens=1.6); f.mirror('foreL')
    f.add('loopL', f.seg['ForearmL'].mesh(pipe([(-.066, .075, 0), (-.092, .060, 0), (-.100, .082, 0), (-.084, .100, 0), (-.064, .094, 0)], .005, 5, 10)), 'trim', 'ForearmL', line=.5); f.mirror('loopL')
    # ---- belt, knives, apron, tail
    f.sculpt('hips', pelvis(w=1.04), tris=900, weights='Belt'); f.add('belt', pipe([(np.sin(a) * .186, .925, np.cos(a) * .147 + .010) for a in np.arange(20) / 20 * TAU], .024, 6, 20, flat=.42, closed=True), 'dark', 'Belt', line=.8, dens=1.2)
    f.add('buckle', merge(rounded((.070, .056, .018), .007, None, (0, .925, .166)), globe((0, .925, .176), (.018, .015, .010), 8, 4)), 'copper', 'Belt', line=.8, dens=1.5)
    f.add('apron', sheet(lambda u, v: np.stack([(u - .5) * (.235 + .05 * v), .905 - .30 * v + .020 * np.abs(np.sin(u * 9)) * (v > .95), .145 + .030 * v - .75 * (u - .5) ** 2 * .23 * 4 * .35 + .010 * np.sin(u * 12) * v], 1), 9, 6, .010), 'red', 'Belt', dens=1.)

    def knife(kind):
        if kind == 'cleaver': b = plate([(-.052, -.215), (.040, -.215), (.046, -.075), (.018, -.045), (-.052, -.045)], .012, .004).zoned('steel')
        elif kind == 'chef': b = plate([(-.026, -.045), (.022, -.045), (.022, -.150), (.010, -.215), (-.012, -.262), (-.026, -.200)], .010, .004).zoned('steel')
        else: b = plate([(-.012, -.045), (.013, -.045), (.015, -.150), (0, -.235), (-.012, -.180)], .010, .0035).zoned('steel')
        return merge(b, rounded((.036, .020, .026), .006, None, (0, -.040, 0)).zoned('copper'), rounded((.030, .092, .024), .009, None, (0, .012, 0), 1.12).zoned('grip'))
    for n, kind, a, tilt in (('cleaver', 'cleaver', 78, 7), ('chefknife', 'chef', 112, -9), ('boner', 'bone', 146, 6), ('chefknife2', 'chef', -80, -7), ('boner2', 'bone', -112, 8)):
        q_ = np.radians(a); f.add(n, knife(kind).at((np.sin(q_) * .232, .905, np.cos(q_) * .188 + .008), R=rot((0, a, 0)) @ rot((-6, 0, tilt))), 'steel', 'Belt', line=.7, dens=.95)
    f.add('ring', links([(np.sin(a) * .232, .872 - .045 * np.sin((a - .55) / 1.0 * np.pi), np.cos(a) * .190 + .012) for a in np.linspace(.55, 1.35, 6)], .034, .0048), 'copper', 'Belt', line=.45)
    f.add('tail', pipe([(0, .885, -.095), (0, .80, -.185), (.012, .745, -.30), (.030, .770, -.415)], [.070, .058, .038, .020], 10, 12, flat=.8), 'skin', 'Belt', dens=.8)
    f.add('fluke', merge(plate([(-.030, -.020), (.010, -.045), (.055, -.020), (.165, .160), (.120, .150), (.045, .065), (-.020, .030)], .024, .009).at((.030, .770, -.405), R=rot((0, 90, 0)) @ rot((0, 0, 14))), plate([(-.030, .018), (.030, .030), (.055, -.010), (.105, -.150), (.060, -.120), (.000, -.050)], .024, .009).at((.030, .770, -.405), R=rot((0, 90, 0)) @ rot((0, 0, 14)))), 'skin', 'Belt', dens=.8)
    # ---- legs, boots
    leg(f, 'pants', (.090, .100, .093, .080), (.078, .084, .070, .058), shape=fold(.03, 4)); f.mirror('thighL', 'shinL')
    f.sculpt('bootL', boot(w=1.06, l=1.04, toe=.012), tris=900, weights='BootL'); f.mirror('bootL'); g = f.seg['ShinL']; f.add('shaftL', g.mesh(turned([(0, .245), (.078, .245), (.091, .250), (.095, .262), (.090, .276), (.082, .300), (.080, .350), (.078, g.L - .012), (0, g.L)], 16, zones=['trim', 'trim', 'trim', 'trim', 'boot', 'boot', 'boot', 'boot'])), 'boot', 'ShinL', contact=.5); f.mirror('shaftL')
    # ---- a pot for a shoulder guard, the burnt skirt of the jacket
    PR = rot((-6, 0, 24)); f.add('pot', turned([(0, .040), (.060, .038), (.092, .022), (.104, -.004), (.112, -.012), (.110, -.020), (.098, -.020), (0, -.016)], 18).at((-.208, 1.512, -.004), R=PR), 'copper', 'Jacket', dens=1.1, contact=0); f.add('potknob', merge(turned([(0, 0), (.012, 0), (.010, .014), (.021, .022), (.019, .034), (0, .038)], 9).at((-.208, 1.512, -.004), R=PR).at(tuple(PR @ V3(0, .036, 0))), pipe([V3(-.208, 1.512, -.004) + PR @ V3(*q) for q in ((-.02, .006, -.095), (-.03, .022, -.16), (-.034, .050, -.235))], [.012, .013, .017], 7, 7, flat=.55)), 'dark', 'Jacket', line=.8, contact=0)
    hem = lambda a: .775 + .022 * np.sin(a * 5 + 1) + .016 * np.sin(a * 11) + .012 * np.sin(a * 17 + 2)                              # noqa: E731
    f.add('skirt', sheet(lambda u, v: (lambda a: np.stack([np.sin(a) * (.178 + .050 * v), .945 + (hem(a) - .945) * v, np.cos(a) * (.138 + .046 * v) + .006], 1))(np.pi * .20 + u * TAU * .80), 34, 4, .011), 'coat', 'Belt', dens=1.)
    f.coat('skin', '#19b3ac', shade='#0c5f7c', hi='#8ff2df', rim='#2fd0d8', shine=.35, scuff=.1, grime=.1); f.coat('belly', '#ffe9c4', shade='#d99a6a', shine=.2, scuff=0, grime=.1); f.coat('maw', '#8c0f2c', shade='#4a0820', light=0, scuff=0, grime=0); f.coat('tooth', '#fffbe6', shade='#d8b06a', shine=.5, scuff=0, grime=0); f.coat('gold', '#ffc928', shade='#b0601a', hi='#fffbd0', shine=.6, scuff=0)
    f.coat('hat', '#fff6e2', shade='#b9a3b8', hi='#ffffff', scuff=0, grime=.25); f.coat('coat', '#fdf1da', shade='#b096b4', ao=.45, hi='#ffffff', scuff=0, grime=.35); f.coat('coal', '#2b1a22', shade='#150c14', scuff=.1); f.coat('red', '#ee3323', shade='#8a1030', hi='#ff9a70', scuff=.1, grime=.2); f.coat('copper', '#e98a3c', shade='#8a3a24', hi='#ffe0a0', shine=.6, scuff=.1); f.coat('badge', '#ffd23a', shade='#c0641a', scuff=0)
    f.coat('check', '#fff1da', shade='#b096b4', scuff=0, grime=.1); f.coat('mitt', '#ee3323', shade='#8a1030', hi='#ff9a70', scuff=.05, grime=.1); f.coat('trim', '#ffd23a', shade='#c0641a', scuff=0, grime=.1); f.coat('dark', '#33234a', shade='#160e26', hi='#9a86d8', scuff=.15); f.coat('steel', '#c9d6e4', shade='#66739c', hi='#ffffff', shine=.8, scuff=.3, grime=0); f.coat('grip', '#5a2c22', shade='#2c1218', hi='#d08a5a', scuff=.2); f.coat('pants', '#3e3a6e', shade='#1e1a3e', hi='#9a94e0', scuff=.1, grime=.3); f.coat('boot', '#ff8a1f', shade='#a8361a', hi='#ffd08a', shine=.35, scuff=.3, grime=.5); f.coat('lidL', '#0f8f92', shade='#0a4a62', scuff=0)

    @f.under
    def cloth(t):
        x, y, z = t.P.T; m = t.at('head') * t.at('skin'); n = t.noise(16, 2, 3); t.fill(m * t.edge(y - 1.700 + .10 * np.clip(z - .02, 0, 1) - .012 * n) * (z > -.04 + .05 * n), '#ffe9c4'); t.fill(t.at('head', 'fin', 'tail') * t.at('skin') * (y > 1.76) * 0 + t.at('fin', 'fluke', 'tail') * ss(.60, .62, t.noise(20, 2, 7)), '#0f8f92'); t.fill(t.at('head') * t.at('skin') * (y > 1.755) * ss(.60, .62, t.noise(30, 2, 8)), '#0f8f92')
        a = np.arctan2(x, z)
        for b, k in (('ThighL', 'thighL'), ('ShinL', 'shinL')): s, g, r = f.seg[b].of(t.P); m = t.at(k); u, v = g * .085, s * .40; w = .034; t.fill(m * (np.mod(u, w) < w / 2), '#8f88e6'); t.fill(m * (np.mod(v, w) < w / 2), '#8f88e6'); t.fill(m * (np.mod(u, w) < w / 2) * (np.mod(v, w) < w / 2), '#e9e4ff')
        m = t.at('hips'); w = .034; t.fill(m * (np.mod(a * .15, w) < w / 2), '#8f88e6'); t.fill(m * (np.mod(y, w) < w / 2), '#8f88e6'); t.fill(m * (np.mod(a * .15, w) < w / 2) * (np.mod(y, w) < w / 2), '#e9e4ff')
        s, g, r = f.seg['ForearmL'].of(t.P); m = t.at('mitt'); u, v = g * .062, s * .245; t.fill(m * (s > .44) * (np.mod(np.floor((u + v) / .030) + np.floor((u - v) / .030), 2) < 1), '#ff5a36'); w = .024; k = t.at('check'); t.fill(k * (np.mod(x, w) < w / 2), '#f58a78'); t.fill(k * (np.mod(y, w) < w / 2), '#f58a78'); t.fill(k * (np.mod(x, w) < w / 2) * (np.mod(y, w) < w / 2), '#ee3323'); t.fill(t.at('apron') * t.bands(x + .004 * np.sin(y * 40), .046, .30), '#fff1da')

    @f.over
    def art(t):
        x, y, z = t.P.T; s, g, r = f.seg['ForearmL'].of(t.P); m = t.at('mitt') * (s > .44); u, v = g * .062, s * .245; q = lambda c: np.abs(np.mod(c / .030, 1) - .5) * .030                                                       # noqa: E731
        t.fill(m * np.maximum(t.line(.015 - q(u + v), .0015), t.line(.015 - q(u - v), .0015)), '#7a0f2c'); n = t.noise(14, 3, 11)
        c = t.at('coat') * t.at('coat'); body = t.at('buttons') * 0 + (t.zone == t.names.index('coat')) * 1.; sl = f.seg['UpperArmL'].of(t.P)[0]; onb = t.at('coat')
        torso_ = np.isin(t.part, [i for i, p in enumerate(f.uniq) if p.name == 'coat']).astype(float); ember(t, t.at('skirt'), (.935 - y) / .15 + (n - .5) * 1.5, .92, .10); ember(t, torso_ * body * (z < 0), .62 - np.hypot(x, (y - 1.29) * .75) / .22 + (n - .5) * .9 + .35, .60); ember(t, torso_ * body * (z > 0), .5 - np.hypot(x - .10, y - 1.05) / .13 + (n - .5) * .9 + .3, .56)
        up = t.at('upL'); ember(t, up, (sl - .50) * 2.0 * (sl < .62) + (n - .5) * 1.6, .62); h = t.at('toque', 'band') * t.at('hat'); d = np.min([np.linalg.norm(t.P - hq(.165 * np.sin(a), yy, .165 * np.cos(a)), axis=1) - r_ * 1.25 for a, yy, r_ in ((.95, .225, .030), (.62, .262, .032), (.36, .292, .030), (1.25, .185, .026))], 0); ember(t, h, .5 - d / .06 + (n - .5) * .55, .22)
        for k in range(16): a = k / 16 * TAU; t.stroke([hq(np.sin(a) * .121, .046, np.cos(a) * .121), hq(np.sin(a + .04) * .112, .10, np.cos(a + .04) * .112), hq(np.sin(a) * .118, .155, np.cos(a) * .118)], .0030, '#6a5272', on='toque', depth=8, taper=(.1, .7))
        for i, (xx, yy) in enumerate(((-.030, 1.345), (.072, 1.245), (-.030, 1.145), (.072, 1.045))): t.stroke([(xx + (.03 if i % 2 == 0 else -.03), yy - .006, .16), (xx + (.055 if i % 2 == 0 else -.055), yy - .018, .16), (xx + (.085 if i % 2 == 0 else -.085), yy - .022, .15)], .0028, '#6a5272', on='coat', depth=14, taper=(.1, .7))
        for pts, w_ in (([(-.16, .985, .10), (-.10, 1.00, .14), (-.05, .985, .15)], .0036), ([(.17, 1.03, .09), (.12, 1.05, .13), (.07, 1.035, .15)], .0036), ([(-.17, 1.40, .07), (-.13, 1.37, .11), (-.11, 1.33, .12)], .0032), ([(.165, 1.38, .08), (.14, 1.34, .11)], .003), ([(-.10, 1.02, -.13), (-.03, 1.05, -.14), (.04, 1.03, -.14)], .0036), ([(.12, 1.16, -.12), (.06, 1.19, -.14)], .0034), ([(-.13, 1.36, -.11), (-.08, 1.33, -.13), (-.05, 1.28, -.135)], .0034)): t.stroke(pts, w_, '#5a4468', on='coat', depth=14, taper=(.15, .7))
        for a_, s0, s1 in ((-.6, .62, .76), (.5, .60, .73), (1.7, .63, .78), (2.9, .60, .74), (-1.8, .62, .75)): t.stroke([f.seg['UpperArmL'].p(sq, .069 * np.sin(a_ + 6 * (sq - s0)), -.069 * np.cos(a_ + 6 * (sq - s0))) for sq in np.linspace(s0, s1, 4)], .0030, '#5a4468', on='upL', depth=8, taper=(.2, .6))
        t.stitch([(-.036 + .0, 1.40, .125), (-.040, 1.25, .150), (-.042, 1.10, .165), (-.043, .98, .160)], .016, .009, .0020, '#ee3323', on='coat')
        t.decal((-.095, 1.345, .135), (-.5, .1, .86), .066, lambda cv: (cv.put(cv.mask(ellipse((0, 0), 34, 15))), cv.put(cv.mask(ellipse((0, 0), 30, 11)), '#19b3ac'), cv.put(cv.mask([(24, 0), (44, 16), (38, 0), (44, -16)]), '#19b3ac'), cv.put(cv.mask(ellipse((-18, 3), 4)), '#0e0a14'), cv.brush([(-34, -26), (30, -30)], 3), cv.brush([(-30, 24), (28, 28)], 3)), on='badge', depth=.05)
        for k in range(3): t.stroke([(-.093, 1.602, -.052 + .030 * k), (-.106, 1.56, -.050 + .030 * k), (-.095, 1.515, -.048 + .030 * k)], .0050, '#7a0f2c', on='head', depth=8)
        t.stroke([(-.16, 1.782, .105), (-.12, 1.760, .135), (-.105, 1.722, .150)], .0032, '#ffb0a0', on='head', depth=6); t.stitch([(-.165, 1.780, .10), (-.125, 1.762, .134), (-.105, 1.722, .150)], .014, .016, .0026, '#0e0a14', back=None if False else '#ffb0a0', on='head')
        for n_ in ('cleaver', 'chefknife', 'chefknife2'): t.fill(t.at(n_) * t.at('steel') * ss(.70, .72, t.noise(26, 2, 19)) * (y < .83), '#e2443a')
        a = t.at('apron'); t.fill(a * ss(.66, .68, t.noise(18, 2, 21)) * (y < .78), '#8a3a1c'); t.stroke([(-.07, .80, .17), (-.02, .74, .185), (.05, .70, .19), (.03, .66, .19)], .010, '#ffc928', on='apron', depth=5)
        b = t.at('bootL') * t.at('boot'); t.fill(b * t.edge(y - .062 - .018 * np.abs(np.mod(np.arctan2(x + .13, z - .05) * 2.2, 1) * 2 - 1) * 2), '#ee3323'); t.fill(b * t.edge(y - .046 - .012 * np.abs(np.mod(np.arctan2(x + .13, z - .05) * 2.2 + .5, 1) * 2 - 1) * 2), '#ffd23a')
    return f


GLOVE = dict(base='#ee3323', pat='quilt', ink2='#8a1030', claw='#ffd23a', pad='#ffd23a', belly='#fff1da', cuff='#ffd23a', how='stitch', cuff2='#8a1030', disc='#19b3ac', mark='flame', ink='#17111C')


def quilt(x, y, a, R): q = lambda c: np.abs(np.mod(c / .0105, 1) - .5) * .0105; d = np.minimum(q(x + y), q(x - y)); return np.clip((.0009 - d) * 1400 + .5, 0, 1)      # noqa: E302,E704,E731


PATTERNS = dict(quilt=quilt)
