"""FLIGHT CASE: ROADIE's road case, opened like a book and flown upside down. Two planes with cables crossed between them, casters on the roof that
spin up, a loudspeaker for an engine, and a rack at the nose whose two meters watch the rider: the needles are the speed."""
from gliderkit import *                                                                                                            # noqa: F401,F403


def make():
    f = Glider('flight_case', 'FLIGHT CASE', '#7a3df0', '#ff8a1c')
    LO, HI, Z0, Z1, W0, W1 = .030, .500, .02, .74, .215, 1.42                                                                      # heights of the two planes, chord, span
    f.part('RWing', (W0, LO, .38), fold=((0, 0, 1), 94), style='slam', bank=.09, axis=(0, 0, 1), wag=.35, rate=1.7, mirror=True)
    f.part('RLid', (.0, HI, .30), 'RWing', slide=(0, -.36, 0), window=(.0, .45), slow=True, style='snap', axis=(1, 0, 0), rush=-5., warp=-4., wag=.5, rate=1.1, mirror=True)
    f.part('RWheels', (.77, HI + .128, .31), 'RLid', spin=((1, 0, 0), 1), mirror=True)
    # the rack looks at the rider
    C = V3(0, -.088, .862); n = EYE - C; n /= np.linalg.norm(n); up = np.cross(-n, (1., 0, 0)); K = np.stack([V3(1, 0, 0), up, -n], 1); q = lambda x, y, z=0.: C + K @ V3(x, y, z)                                      # noqa: E731
    # built at C in full size, then made smaller and hung higher, so that it does not hide the road: nothing below 24 degrees over the horizon
    S_, C2 = .74, C + up * .032 + V3(0, 0, .012); small = lambda p: C2 + S_ * (np.asarray(p, float) - C); big = lambda p: C + (np.asarray(p, float) - C2) / S_                      # noqa: E731
    f.part('RNeedle', small(q(.112, -.018, -.040)), fold=(n, 0), axis=tuple(n), gauge=92., wag=5., rate=2.3, rush=-14., warp=-12., mirror=True)

    slab = lambda x0, x1, y, z0, z1, h=.088: rounded((x1 - x0, h, z1 - z0), .014, None, ((x0 + x1) / 2, y, (z0 + z1) / 2))         # noqa: E731
    f.add('baseR', slab(W0 + .004, W1, LO, Z0, Z1), 'case', 'RWing'); f.twin('baseR'); f.add('lidR', slab(.004, W1, HI, Z0 - .10, Z1 - .10), 'case', 'RLid'); f.twin('lidR')
    f.add('base', slab(-W0, W0, LO + .002, Z0 - .02, Z1 + .02, .094), 'case', 'Hub')
    knob = lambda x, y, z: globe((x, y, z), (.052, .058, .052), 8, 4)                                                              # noqa: E731
    f.add('cornersR', same([knob(W1 - .012, LO, z) for z in (Z0 + .012, Z1 - .012)]), 'alu', 'RWing', dens=.8); f.twin('cornersR'); f.add('cornersLidR', same([knob(W1 - .012, HI, z) for z in (Z0 - .088, Z1 - .112)]), 'alu', 'RLid', dens=.8); f.twin('cornersLidR')
    # latches on the front edges, a handle at the tip
    latch = lambda x, y, z: merge(rounded((.115, .062, .016), .005, None, (x, y, z)), rounded((.050, .030, .018), .006, None, (x, y, z + .013)))                                                                       # noqa: E731
    f.add('latchR', same([latch(x, LO, Z1 + .006) for x in (.50, 1.08)]), 'alu', 'RWing', line=0); f.twin('latchR'); f.add('latchLidR', same([latch(x, HI, Z0 - .106) for x in (.36, 1.02)]), 'alu', 'RLid', line=0); f.twin('latchLidR')
    f.add('handleR', pipe([(W1, LO, .27), (W1 + .055, LO, .285), (W1 + .055, LO, .475), (W1, LO, .49)], .013, 5, 5), 'rubber', 'RWing', line=.6); f.twin('handleR')
    # stay at the tip and crossed cables
    f.add('stayR', pipe([(W1 - .11, LO + .03, .44), (W1 - .11, HI - .02, .26)], .017, 6, 2), 'alu', 'RWing', line=.8); f.twin('stayR')
    cable = lambda a, b, sag, r=.0125: pipe([V3(*a), (V3(*a) + V3(*b)) / 2 - V3(0, sag, 0), V3(*b)], r, 4, 6)                       # noqa: E731
    f.add('cableAR', cable((W0 + .06, LO + .04, .10), (W1 - .16, HI - .03, .04), .045), 'cableA', 'RWing', line=0, dens=.7); f.add('cableBR', cable((W0 + .04, HI - .03, .06), (W1 - .13, LO + .04, .12), .045), 'cableB', 'RWing', line=0, dens=.7); f.twin('cableAR', 'cableBR')
    f.add('cableCR', cable((W0 + .06, LO + .04, .64), (W1 - .16, HI - .03, .56), .045), 'cableC', 'RWing', line=0, dens=.7); f.twin('cableCR')
    f.add('rigR', cable((.10, -.045, .30), (1.00, LO - .035, .34), .055, .010), 'cableB', 'RWing', line=0, dens=.7); f.twin('rigR')
    # casters on the roof
    for x, nme in ((.42, 'aR'), (1.12, 'bR')):
        f.add('yoke' + nme, merge(turned([(0, 0), (.052, 0), (.052, .016), (0, .016)], 7).at((x, HI + .042, .31)), rounded((.012, .105, .046), .004, None, (x - .036, HI + .105, .31)), rounded((.012, .105, .046), .004, None, (x + .036, HI + .105, .31))), 'alu', 'RLid', line=0, dens=.8); f.twin('yoke' + nme)
        f.add('wheel' + nme, turned([(0, -.026), (.034, -.022), (.058, -.022), (.067, -.010), (.067, .010), (.058, .022), (.034, .022), (0, .026)], 12, zones=['hubcap', 'tire', 'tire', 'tire', 'tire', 'tire', 'hubcap']).at((x, HI + .128, .31), R=look((1, 0, 0))), 'tire', 'RWheels', dens=.9); f.twin('wheel' + nme)
    # the engine: a loudspeaker that blows backward, in a cage of its own
    at, ax = V3(0, .268, -.075), V3(0, 0, -1); R = look(ax); f.add('engine', speaker(.205, .13, 18).at(at, R=R), 'cone', 'Hub', pump=pumped(at, ax, .205), dens=1.1)
    f.add('studs', same([turned([(0, 0), (.017, 0), (.015, .010), (0, .013)], 5).at(at + V3(np.sin(a) * .193, np.cos(a) * .193, -.014), R=R) for a in (np.arange(8) + .5) / 8 * TAU]), 'alu', 'Hub', line=0)
    f.add('postR', same([pipe([(.185, LO + .03, z), (.185, HI - .035, z - .05)], .013, 6, 2) for z in (.10, .60)]), 'alu', 'Hub', line=.6); f.twin('postR')
    f.add('magnet', turned([(0, 0), (.128, .004), (.128, .070), (.062, .078), (.058, .110), (0, .112)], 12).at((0, .268, .118), R=look((0, 0, 1))), 'magnet', 'Hub', dens=.9)
    # the nose: lamp for the road, rack for the rider
    f.add('lamp', turned([(0, -.10), (.044, -.10), (.064, -.070), (.066, .062), (.079, .068), (.077, .084), (.060, .072), (0, .078)], 12, zones=['black', 'black', 'black', 'alu', 'alu', 'glass', 'glass']).at((0, .150, .775), R=look((0, .06, 1))), 'black', 'Hub')
    f.add('doors', merge(*[plate([(-.050, 0), (.050, 0), (.068, .080), (-.068, .080)], .008, .003).at(V3(0, .154, .850) + rot((0, 0, a)) @ V3(0, .072, 0), R=rot((0, 0, a)) @ rot((52, 0, 0))) for a in (0, 90, 180, 270)]), 'black', 'Hub', line=.6)
    box_ = lambda w, h, d, x, y, z, b=.004: rounded((w, h, d), b, None, (x, y, z)).at(C, R=K)                                      # noqa: E731
    f.add('rack', box_(.50, .205, .085, 0, 0, .030, .008), 'rack', 'Hub', dens=1.5)
    f.add('bezelR', turned([(0, 0), (.077, .002), (.074, .020), (.064, .018), (.062, .008), (0, .008)], 16, zones=['alu', 'alu', 'alu', 'dial', 'dial']).at(q(.112, .018, -.012), R=look(n, up)), 'alu', 'Hub', line=.5, dens=2., contact=0); f.twin('bezelR')
    for s, w in ((1, 'R'), (-1, 'L')): f.add('needle' + w, plate([(-.0055, -.010), (.0055, -.010), (.0022, .070), (-.0022, .070)], .005, .0015).at(q(s * .112, -.018, -.0245), R=K @ rot((0, 0, 46 * s))), 'needle', w + 'Needle', line=.28, contact=0); f.add('pin' + w, turned([(0, 0), (.011, 0), (0, .010)], 6).at(q(s * .112, -.018, -.022), R=look(n)), 'red', 'Hub', line=0, contact=0)
    f.add('lidsR', plate([(-.088, -.012), (.080, .026), (.082, .052), (-.090, .020)], .022, .006).at(q(.112, .062, -.030), R=K), 'red', 'Hub', line=.7, dens=1.4); f.twin('lidsR')
    f.add('nose', turned([(0, 0), (.024, 0), (.024, .011), (.018, .034), (0, .037)], 12, shape=lambda a, y: 1 + .06 * np.cos(a * 8)).at(q(0, .004, -.012), R=look(n, up)), 'red', 'Hub', line=.5, dens=1.6)
    rng = np.random.default_rng(4); f.add('teeth', same([rounded((.0235, .038, .018), .004, (0, 0, rng.uniform(-7, 7)), (0, 0, 0)).at((x, -.075 + 1.4 * x * x + rng.uniform(-.006, .006), -.020)).at(C, R=K) for x in np.linspace(-.080, .080, 6)]), 'tooth', 'Hub', line=0, dens=1.6)
    f.add('ears', merge(*[pipe([(s * .236, -.070, -.010), (s * .240, -.070, -.050), (s * .240, .070, -.050), (s * .236, .070, -.010)], .0085, 5, 4, smooth=False).at(C, R=K) for s in (1, -1)]), 'alu', 'Hub', line=0)
    a = q(.17, -.095, -.01); f.add('patch', pipe([q(-.17, -.088, -.012), q(-.175, -.125, -.050), q(-.08, -.160, -.040), q(.05, -.168, -.046), q(.165, -.128, -.050), a], .0085, 4, 11), 'cableA', 'Hub', line=.5)
    # his pass flutters beside it
    P = q(.262, -.030, .02); f.add('lanyard', pipe([P, P + V3(.006, -.05, -.004), P + V3(.0, -.098, -.008)], .0045, 4, 3), 'accentpaint', 'Hub', line=0, whip=lambda V: (np.clip((P[1] - V[:, 1]) / .25, 0, 1) * .75, V[:, 1] * 0 + .3))
    f.add('pass', sheet(lambda u, v: np.stack([P[0] - .038 + .076 * u, P[1] - .095 - .105 * v, P[2] - .010 + .012 * v], 1), 2, 3, .006), 'pass', 'Hub', line=.6, dens=1.7, whip=lambda V: (np.clip((P[1] - V[:, 1]) / .25, 0, 1) * .75, V[:, 1] * 0 + .3))
    for p_ in f.parts:
        if p_.name.split('#')[0] in ('rack', 'bezelR', 'bezelL', 'needleR', 'needleL', 'pinR', 'pinL', 'lidsR', 'lidsL', 'nose', 'teeth', 'ears', 'patch', 'lanyard', 'pass'):
            p_.dens = p_.dens / S_; down_ = lambda m: m.at(C2 - S_ * C, scale=S_); full = lambda m: m.at(C - C2 / S_, scale=1 / S_)                                 # noqa: E731
            if p_.share: p_.xf = lambda m, old=p_.xf: down_(old(full(m)))
            else: p_.mesh = down_(p_.mesh)
            if p_.whip is not None: p_.whip = lambda V, w=p_.whip: w(big(V))
    bar(f, 'alu', 'grip')

    f.coat('case', '#7a3df0', tint=0, dots=.8, scuff=.32, grime=.25); f.coat('alu', '#ccd4e2', shade='#6b7498', hi='#ffffff', shine=.55, scuff=.25, grime=.1); f.coat('rubber', '#2c2440', shade='#140f22', hi='#8d80c4', scuff=.2); f.coat('cableA', '#ff3f8e', shade='#981a5e', hi='#ffc2dc', scuff=.05); f.coat('cableB', '#ffd12e', shade='#b0601a', hi='#fff3b8', scuff=.05); f.coat('cableC', '#22c8d8', shade='#0f6a94', hi='#c0f7ff', scuff=.05)
    f.coat('tire', '#ff4a3c', shade='#8f1636', hi='#ffc0a0', scuff=.2); f.coat('hubcap', '#f4ead2', shade='#8a7f9c', shine=.3); f.coat('rim', '#d6dce8', shade='#6b7498', shine=.55); f.coat('surround', '#2a2238', shade='#120d1c', hi='#7d70b0'); f.coat('cone', '#ffb21e', shade='#b04a1c', hi='#fff0b0', scuff=.05); f.coat('cap', '#ff4a3c', shade='#8f1636', hi='#ffd0b8', shine=.2); f.coat('steel', '#5a6386', shade='#2c3050', shine=.3)
    f.coat('magnet', '#39304e', shade='#17122a', hi='#a596e0', shine=.2); f.coat('black', '#2b2338', shade='#110d1a', hi='#8f82c0', scuff=.3); f.coat('glass', '#fff6c8', shade='#ffd860', glow=1, dots=0, solid=0); f.coat('rack', '#3b2f5e', ao=.35, shade='#150f24', hi='#7c6fb4', scuff=.18, grime=.1); f.coat('dial', '#fff0c4', shade='#e0b070', glow=.8, dots=0, solid=0, scuff=0, grime=0, light=0); f.coat('needle', '#1a1220', line=0, scuff=0, grime=0); f.coat('red', '#ff4a3c', ao=.4, shade='#8f1636', hi='#ffc0a0', shine=.2, scuff=.1)
    f.coat('tooth', '#fff8e0', ao=.35, shade='#c9a878', shine=.2, scuff=0, grime=.1); f.coat('accentpaint', '#ff8a1c', tint=1, scuff=.05); f.coat('pass', '#fff4dc', shade='#bfa6b8', scuff=0, grime=0); f.coat('grip', '#ff8a1c', tint=1, scuff=.1)

    def edges(t, name, x0, x1, z0, z1, inner):
        """aluminum rails round a panel; inner = +1: foam on its upper face, -1 below."""
        x, y, z = t.P.T; x = np.abs(x); m = t.at(name); flat = np.abs(t.N[:, 1]) > .5; d = np.minimum(np.minimum(z - z0, z1 - z), (x1 - x) if x0 < .1 else np.minimum(x - x0, x1 - x)); return m, x, z, flat * m, d, m * flat * (t.N[:, 1] * inner > 0)

    BOXES = [('baseR', W0 + .004, W1, Z0, Z1, 1), ('lidR', 0, W1, Z0 - .10, Z1 - .10, -1), ('base', 0, W0, Z0 - .02, Z1 + .02, 1)]

    @f.under
    def panels(t):
        for name, x0, x1, z0, z1, inner in BOXES:
            m, x, z, flat, d, foam = edges(t, name, x0, x1, z0, z1, inner); skin = flat * (1 - foam)
            k = np.hypot(np.mod(x, .072) - .036, np.mod(z, .072) - .036) / .036; t.fill(foam, '#4b3f6e'); t.fill(foam * t.edge((k - .72) * .036), '#6f61a0'); t.fill(foam * t.edge((k - .34) * .036), '#a495dc')
            if name != 'base': t.fill(skin * t.bands(x + z, .20, .5) * t.edge(np.abs(x - (W1 - .20)) - .085), ACCENT)                  # warning stripes across the wing, in the second color
            t.fill(m * np.maximum(1 - flat, t.edge(d - .036)), '#ccd4e2'); t.shine = np.maximum(t.shine, .5 * m * np.maximum(1 - flat, t.edge(d - .036)))
        x, y, z = t.P.T; m = t.at('wheelaR', 'wheelbR') * t.at('tire'); a = np.arctan2(y - (HI + .128), z - .31); t.fill(m * (np.mod(a / TAU * 6 + np.hypot(y - HI - .128, z - .31) * 14, 1) < .5), '#fff0d0')

    @f.over
    def art(t):
        x, y, z = t.P.T
        for name, x0, x1, z0, z1, inner in BOXES:
            m, ax_, z_, flat, d, foam = edges(t, name, x0, x1, z0, z1, inner); t.fill(flat * t.line(d - .036, .0022), INK); r = np.hypot(np.mod(np.where(np.minimum(z_ - z0, z1 - z_) < x1 - ax_, ax_, z_), .12) - .06, d - .018); t.fill(flat * t.edge(r - .0068), INK); t.fill(flat * t.edge(r - .0040), '#ffffff')
        down, top = V3(0, -1, 0), V3(0, 1, 0)

        def arrows(cv):                                                                                                              # this way up, as printed on every box: they point down
            for u in (-21, 21): cv.shape([(u - 6, 30), (u + 6, 30), (u + 6, -6), (u + 17, -6), (u, -34), (u - 17, -6), (u - 6, -6)], '#fff4dc', 2.2, smooth=False)
            cv.brush([(-42, 40), (42, 40)], 2.4, '#fff4dc')

        def glass(cv):                                                                                                               # fragile: a wine glass that lost
            cv.shape([(-24, 40), (24, 40), (20, 6), (0, -8), (-20, 6)], '#ffe27a', 2.4, tone='#c0641a', smooth=False); cv.shape([(-4, -8), (4, -8), (5, -34), (22, -40), (-22, -40), (-5, -34)], '#fff4dc', 2., smooth=False); cv.brush([(4, 40), (-6, 24), (8, 16), (-3, -2)], 2.2, INK, taper=(0, .4), smooth=False); cv.brush([(-6, 24), (-16, 18)], 1.8, INK)

        def skull(cv):
            cv.shape(ellipse((0, 8), 34, 30), '#fff4dc', 2.6, tone='#b096b4'); cv.shape([(-18, -16), (18, -16), (16, -38), (-16, -38)], '#fff4dc', 2.4, tone='#b096b4', smooth=False); [cv.shape(ellipse((s * 14, 4), 10, 11), INK, 1) for s in (-1, 1)]; [cv.brush([(k, -20), (k, -37)], 1.6, INK, taper=(0, 0)) for k in (-8, 0, 8)]; cv.brush([(-38, 6), (-30, 34), (0, 46), (30, 34), (38, 6)], 3.2, '#ff3f8e'); [cv.shape(ellipse((s * 38, 2), 9, 14), '#ff3f8e', 2.2) for s in (-1, 1)]

        def bolt(cv): cv.shape([(8, 46), (-26, -4), (-4, -4), (-12, -46), (26, 8), (4, 8), (16, 46)], '#ffe12e', 2.8, tone='#e08a1c', smooth=False)

        def bat(cv): cv.shape(star((0, 0), 20, 45, 9, seed=3), '#22c8d8', 2.4, tone='#0f6a94', smooth=False); [cv.shape(ellipse((s * 9, 5), 6, 8), '#ffffff', 1.4) for s in (-1, 1)]; [cv.shape(ellipse((s * 8, 4), 2.4, 3.4), INK, .5) for s in (-1, 1)]; cv.brush([(-12, -8), (0, -14), (12, -8)], 2.4, INK)
        for (px, pz), s, d in (((.50, .40), .26, arrows), ((.80, .52), .20, glass), ((.78, .22), .19, skull), ((.36, .60), .14, bolt), ((1.06, .30), .15, bat)): t.decal((px, LO - .044, pz), down, s, d, up=(0, 0, 1), on='baseR', depth=.02, ppm=8)
        for (px, pz), s, d in (((.22, .30), .30, skull), ((.72, .14), .20, bat), ((.78, .42), .24, bolt), ((1.02, .20), .17, glass)): t.decal((px, HI + .044, pz), top, s, d, up=(0, 0, 1), on='lidR', depth=.02, ppm=8)
        t.decal((0, LO - .045, .42), down, .30, skull, up=(0, 0, 1), on='base', depth=.02, ppm=8)

        def tools(cv):                                                                                                               # cut-outs in the foam: spanner, tape, a sandwich that has been there a while
            cv.shape([(-44, 10), (-34, 20), (-26, 14), (-30, 6), (24, 6), (30, 14), (42, 12), (34, 2), (42, -8), (30, -10), (24, -4), (-30, -4), (-26, -12), (-34, -18), (-44, -8), (-36, 1)], '#ccd4e2', 2.4, tone='#6b7498', smooth=False)

        def snack(cv): cv.shape([(-40, -26), (40, -26), (0, 36)], '#ffe2a0', 2.6, tone='#c07a3a', smooth=False); cv.shape([(-44, -26), (-30, -36), (-14, -28), (4, -38), (22, -28), (44, -34), (40, -24)], '#7fd23a', 2, tone='#2f7a2a'); [cv.shape(ellipse((s * 12, -8), 4, 5), INK, 1) for s in (-1, 1)]; cv.brush([(-10, -18), (0, -14), (10, -18)], 2, INK)

        def tape(cv): cv.shape(ellipse((0, 0), 40), '#ff8a1c', 2.6, tone='#a03c14'); cv.shape(ellipse((0, 0), 20), '#241c36', 2.4)
        for (px, pz), s, d in (((.52, .34), .42, tools), ((.96, .44), .24, snack), ((.92, .18), .17, tape)): t.decal((px, LO + .044, pz), top, s, d, up=(0, 0, 1), on='baseR', depth=.02, ppm=8)
        for (px, pz), s, d in (((.45, .30), .40, tools), ((.95, .22), .22, tape)): t.decal((px, HI - .044, pz), down, s, d, up=(0, 0, 1), on='lidR', depth=.02, ppm=8)

        def dial(cv):
            a = np.radians(np.linspace(142, 38, 24)); cv.brush(np.c_[np.cos(a) * 36, np.sin(a) * 36 - 12], 1.6, INK, taper=(0, 0)); b = np.radians(np.linspace(72, 38, 12)); cv.brush(np.c_[np.cos(b) * 40, np.sin(b) * 40 - 12], 4.2, '#ff2a2a', taper=(0, 0)); [cv.brush([(np.cos(k) * 34, np.sin(k) * 34 - 12), (np.cos(k) * 27, np.sin(k) * 27 - 12)], 1.5, INK, taper=(0, 0)) for k in np.radians(np.linspace(142, 38, 8))]
        t.decal(small(q(.112, .018, -.018)), n, .128 * S_, dial, up=up, on='dial', depth=.02, ppm=13)
        t.decal(small(C + V3(0, .0, .07)), (0, .3, 1), .17 * S_, skull, on='rack', depth=.12, ppm=10)
        # rack: ladders of lamps beside the eyes, screws, vents
        d = big(t.P) - C; u, v, w = d @ K[:, 0], d @ K[:, 1], d @ K[:, 2]; m = t.at('rack') * (t.N @ n > .7); au = np.abs(u)
        for i, k in enumerate(np.linspace(-.066, .072, 8)): c = ('#4dff7a', '#4dff7a', '#4dff7a', '#b8ff3a', '#ffe12e', '#ffb01e', '#ff5a2a', '#ff2a4a')[i]; r = np.hypot(au - .2115, v - k); t.fill(m * t.edge(r - .0088), INK); t.light(m * t.edge(r - .0062), c)
        for a_, b_ in ((.226, .086), (.226, -.086)): r = np.hypot(au - a_, v - b_); t.fill(m * t.edge(r - .010), '#ccd4e2'); t.fill(m * t.line(r - .010, .0014), INK); t.fill(m * t.edge(r - .008) * t.line(au - a_ + v - b_, .0016), INK)
        t.fill(m * t.edge(np.maximum(au - .100, np.abs(v + .071 - .9 * u * u) - .024)), '#7a0f2c')
        e = t.at('engine'); r = np.hypot(x - at[0], y - at[1]); t.hot(e * t.at('cone') * ss(.20, .05, r)); t.hot(e * t.at('cap') * .9); t.fill(e * t.at('cone') * t.line(np.mod(r, .026) - .013, .0016), '#b04a1c'); t.hot(t.at('magnet') * .5 * (z < .16))
        x, y, z = big(t.P).T; c = t.at('pass'); t.fill(c * t.edge(np.maximum(np.abs(x - P[0]) - .029, np.abs(y - (P[1] - .165)) - .032)), '#22c8d8'); t.decal(small((P[0], P[1] - .160, P[2] - .01)), (0, 0, -1), .062 * S_, skull, on='pass', depth=.05, ppm=8); t.fill(c * t.edge(np.maximum(np.abs(x - P[0]) - .012, np.abs(y - (P[1] - .106)) - .003)), INK)
    return f
