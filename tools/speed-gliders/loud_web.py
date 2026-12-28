"""LOUD WEB: ENCORE WIDOW's pet. A spider in eight pink boots with a loudspeaker for a belly, and a web full of small speakers between its knees that
jump with the beat. From the seat you look up into the web; its little one hangs on a thread at the nose and has its own headphones."""
from gliderkit import *                                                                                                            # noqa: F401,F403

HIP, KNEE, FOOT = 0, 1, 2
LEGS = dict(a=((.11, .17, .42), (.44, .55, .95), (.66, .20, 1.32)), b=((.15, .17, .32), (.80, .74, .56), (1.24, .12, .80)), c=((.15, .17, .18), (.84, .66, .08), (1.42, .04, .06)), d=((.12, .17, .06), (.56, .60, -.40), (.92, .02, -.66)))


def make():
    f = Glider('loud_web', 'LOUD WEB', '#7a2ff0', '#ff2f92', pump=(0, -.80, -.60)); L = {k: [V3(*p) for p in v] for k, v in LEGS.items()}
    f.part('RWing', (.15, .17, .25), fold=((0, 1, 0), 62), window=(0, .85), style='snap', bank=.10, axis=(0, 0, 1), wag=1.6, rate=1.2, rush=3., warp=5., mirror=True)
    f.part('RHind', (.12, .17, .06), fold=((0, 1, 0), 38), window=(.1, 1), style='snap', bank=.06, axis=(0, .5, 1), wag=2.2, rate=1.5, phase=.3, rush=5., warp=8., mirror=True)
    f.part('Front', (0, .16, .42), fold=((1, 0, 0), -118), window=(.15, .75), slow=True, style='slam', axis=(1, 0, 0), wag=1.1, rate=.9, rush=-4., warp=-6.)
    f.part('Baby', (0, .20, 1.20), 'Front', fold=((1, 0, 0), 0), slide=(0, .16, 0), window=(.5, 1), slow=True, style='slam', axis=(1, 0, 0), wag=7., rate=.7, rush=26., warp=18., phase=.2)
    own = dict(a='Front', b='RWing', c='RWing', d='RHind')

    def on(k, s):                                                                                                                  # a point of a leg: 0 hip, 1 knee, 2 foot
        h, n, t = L[k]; return h + (n - h) * s + V3(0, .05, 0) * np.sin(np.pi * s) if s <= 1 else n + (t - n) * (s - 1) + (V3(n[0], 0, n[2]) - V3(t[0], 0, t[2])) * -.10 * np.sin(np.pi * (s - 1))
    for k in 'abcd':
        w = own[k]; d = L[k][2] - L[k][1]; d /= np.linalg.norm(d)
        f.add('leg' + k + 'R', pipe([on(k, s) for s in np.linspace(0, 1.86, 9)], [.036, .050, .052, .046, .040, .040, .041, .036, .030], 6, 7), 'sock', w, dens=.9)
        f.add('knee' + k + 'R', turned([(0, -.050), (.054, -.016), (.044, .030), (.018, .058), (0, .110)], 7, edge=75).at(L[k][1] + V3(0, .004, 0), R=look(V3(L[k][1][0] * .6, 1, 0))), 'pad', w, line=.8)
        ft = L[k][2]; o = V3(d[0], 0, d[2]); o /= np.linalg.norm(o); B = np.stack([np.cross((0, 1., 0), o), V3(0, 1, 0), o], 1)                       # boots point outward
        f.add('boot' + k + 'R', merge(turned([(0, .122), (.054, .122), (.052, .092), (.042, .084), (.046, .0), (0, -.01)], 7, zones=['cuff', 'cuff', 'cuff', 'boot', 'boot']).at(ft, R=B), globe((0, -.016, .032), (.052, .050, .088), 7, 4).at(ft, R=B).zoned('boot')), 'boot', w, line=.8)
        [f.twin(p + k + 'R') for p in ('leg', 'knee', 'boot')]
    # the web: strands from leg to leg, pulled toward the beast, a speaker in the knots
    HUB, RINGS = V3(0, .22, .30), (.55, .97, 1.36, 1.74)

    def ends(a, b, i): A_, B_ = on(a, RINGS[i]), on(b, RINGS[i]) if a != b else on(a, RINGS[i]) * (-1, 1, 1); return A_, (A_ + B_) / 2 * .84 + HUB * .16 - V3(0, .035 + .02 * i, 0), B_
    thread = lambda q, rows: pipe(q, .0085, 3, rows, cap='flat')                                                                   # noqa: E731
    for a, b, part, twin in (('a', 'b', 'RWing', 1), ('b', 'c', 'RWing', 1), ('c', 'd', 'RHind', 1), ('a', 'a', 'Front', 0)):
        n_ = 'web' + a + b + ('R' if twin else ''); f.add(n_, merge(*[thread(ends(a, b, i), 4) for i in range(4)], thread([HUB + (ends(a, b, 0)[1] - HUB) * .35] + [ends(a, b, i)[1] for i in range(4)], 6)), 'silk', part, line=0, dens=.7, contact=0)
        if twin: f.twin(n_)

    def box(name, a, b, i, r, part):
        p = ends(a, b, i)[1]; d = (V3(0, EYE[1] - .1, EYE[2]) - p) * (.25, 1, 1); d = d / np.linalg.norm(d); D_ = r * .55; p = p + d * r * .75      # the threads run behind it
        f.add(name, turned([(0, -D_ * 1.3), (r * .46, -D_ * 1.2), (r, -r * .12), (r * 1.02, r * .08), (r * .82, r * .06), (r * .68, -r * .02), (r * .32, -D_ * .5), (0, -D_ * .22)], 8, zones=['steel', 'steel', 'rim', 'rim', 'surround', 'cone', 'cap'], edge=30).at(p, R=look(d)), None, part, pump=pumped(p, d, r), line=0, dens=1.15, contact=0)
        if name[-1] == 'R': f.twin(name)
    for q in (('spk1R', 'b', 'c', 1, .085, 'RWing'), ('spk2R', 'b', 'c', 2, .115, 'RWing'), ('spk3R', 'a', 'b', 2, .095, 'RWing'), ('spk4R', 'a', 'b', 3, .070, 'RWing'), ('spk5R', 'c', 'd', 2, .090, 'RHind'), ('spk6', 'a', 'a', 1, .085, 'Front'), ('spk7', 'a', 'a', 2, .110, 'Front')): box(*q)
    # the beast: belly = big loudspeaker to the rear, chest, head that looks ahead over the web
    S = Sculpt(res=.011, zone='fur', bone='Hub'); S.add(ell((0, .24, -.14), (.225, .215, .200))).add(ell((0, .185, .20), (.135, .105, .185)), .05).add(ell((0, .215, .44), (.120, .100, .105)), .04); S.cut(cyl((0, .25, -.36), .176, .32, .0, (90, 0, 0)), .008, 'dark'); f.sculpt('beast', S, tris=440, weights='Hub', dens=1.)
    at, ax = V3(0, .25, -.300), V3(0, 0, -1); f.add('belly', speaker(.182, .10, 16, zones=('rim', 'surround', 'bigcone', 'cap', 'dark')).at(at, R=look(ax)), None, 'Hub', dens=1.1, contact=0, line=0, pump=lambda V: pumped(at, ax, .182)(V) * .5)
    f.add('eyes', same([globe(p, r, 8, 4) for p, r in ((( .045, .275, .520), .036), ((-.045, .275, .520), .036), (( .098, .258, .488), .025), ((-.098, .258, .488), .025), (( .030, .322, .488), .019), ((-.030, .322, .488), .019))]), 'eye', 'Hub', line=0, dens=1.5, contact=0)
    f.add('fangR', horn((.040, .150, .520), (.022, .050, .545), .024, (.022, 0, .015), 6, 4), 'tooth', 'Hub', line=.5); f.twin('fangR')
    f.add('mohawk', same([horn((0, .285 + .055 * np.sin(t * 2.2), .41 - .30 * t), (0, .42 + .06 * np.sin(t * 3), .37 - .34 * t), .034, n=5, rows=3, flat=.5, up=(0, 0, 1)) for t in np.linspace(0, 1, 6)]), 'pad', 'Hub', line=0)
    hg = V3(0, .070, .16); f.add('glass', merge(turned([(0, -.058), (.052, -.055), (.050, -.040), (.012, 0), (.050, .040), (.052, .055), (0, .058)], 8, edge=50).at(hg + V3(0, 0, .0), R=look((0, .2, 1)))), 'glass', 'Hub', line=0, dens=1.2)
    # the little one
    p0 = ends('a', 'a', 3)[1]; c = V3(0, -.055, p0[2]); f.add('thread', pipe([p0, c + V3(0, .05, 0)], .0036, 4, 2, smooth=False), 'silk', 'Baby', line=0, contact=0, dens=.8); f.add('babybody', merge(globe(c, (.064, .060, .060), 10, 6)), 'baby', 'Baby', line=.8, dens=1.7, contact=.6)
    f.add('babyeyes', same([globe(c + V3(s * .025, .010, -.049), (.0235, .027, .015), 8, 4) for s in (1, -1)]), 'beye', 'Baby', line=.4, dens=2.2, contact=0)
    f.add('phones', merge(pipe([c + V3(np.sin(a) * .072, np.cos(a) * .076, 0) for a in np.linspace(-1.45, 1.45, 7)], 0.0085, 4, 6), *[turned([(0, -.012), (.028, -.012), (.030, .010), (0, .016)], 8).at(c + V3(s * .066, .0, 0), R=look((s, 0, 0))) for s in (1, -1)]), 'pad', 'Baby', line=0, dens=1.5)
    f.add('babylegs', same([pipe([c + V3(s * .040, -.020, z), c + V3(s * .100, .012 + .012 * i, z * 1.8), c + V3(s * .114, -.056 + .010 * i, z * 2.2)], [.0085, .0075, .0095], 4, 3) for s in (1, -1) for i, z in enumerate((-.026, .0, .026))]), 'sock', 'Baby', line=0, dens=1.2)
    bar(f, 'dark', 'grip')

    f.coat('sock', '#7a2ff0', tint=0, scuff=.05); f.coat('pad', '#ff2f92', tint=1, scuff=.1); f.coat('boot', '#ff2f92', tint=1, scuff=.1); f.coat('cuff', '#fff0f8', shade='#b096c8', scuff=.05); f.coat('sole', '#241a3a', shade='#120c20', hi='#8070c0'); f.coat('silk', '#f2ecff', shade='#a08fd8', dots=0, scuff=0, ao=0)
    f.coat('rim', '#cdd2ea', shade='#6b6fa8', shine=.45, scuff=.1); f.coat('surround', '#2a1f44', shade='#150e26', hi='#8d7fd0'); f.coat('cone', '#ffd12e', shade='#c0541c', hi='#fff6c0', scuff=0, ao=.5); f.coat('cap', '#ff2f92', shade='#8f1458', hi='#ffc6e2', shine=.3, scuff=0); f.coat('steel', '#4a3f74', shade='#241c40', shine=.3); f.coat('bigcone', '#ff2f92', shade='#8f1458', hi='#ffc6e2', scuff=0, ao=.5)
    f.coat('beye', '#ffffff', shade='#c0a8e0', shine=.4, glow=.5, dots=0, scuff=0); f.coat('fur', '#3a2380', shade='#1b1048', hi='#9a7cf0', scuff=.0); f.coat('dark', '#2a1f44', shade='#120c20', hi='#8d7fd0', shine=.1, scuff=.2); f.coat('eye', '#e8ff5a', shade='#7fa02a', hi='#ffffff', shine=.4, glow=.7, dots=0, scuff=0); f.coat('tooth', '#fff8e6', shade='#c9a0b8', shine=.3, scuff=0); f.coat('glass', '#ff2a6a', shade='#a01040', glow=1., dots=.2, scuff=0); f.coat('baby', '#ff8a1c', shade='#a8401c', hi='#ffe0a8', scuff=0, ao=.5); f.coat('grip', '#ff2f92', tint=1, scuff=.05)

    @f.under
    def socks(t):
        for k in 'abcd':
            h, n, e = L[k]
            for (a, b), up in (((h, n), 1), ((n, e), 0)): d = b - a; d = d / np.linalg.norm(d); u = (t.P - a) @ d; far_ = ((t.P - n) @ ((e - n) / np.linalg.norm(e - n)) > (t.P - n) @ ((h - n) / np.linalg.norm(h - n))); m = t.at('leg' + k + 'R') * (far_ != bool(up)); t.fill(m * t.bands(u, .125, .46), ACCENT); t.fill(m * t.bands(u + .028, .125, .07) + 0, '#fff0f8')
        for k in 'abcd': ft = L[k][2]; m = t.at('boot' + k + 'R') * (t.zone == t.names.index('boot')); t.fill(m * t.edge(t.P[:, 1] - ft[1] + .044), '#241a3a')
        x, y, z = t.P.T; m = t.at('babylegs'); t.fill(m * (np.mod(y, .030) < .015), '#fff0f8')
        m = t.at('beast') * (t.zone == t.names.index('fur')); q = (t.P - V3(0, .24, -.14)) / (.225, .215, .200); a = np.arctan2(q[:, 0], q[:, 1]); s = np.arccos(np.clip(-q[:, 2] / np.maximum(np.linalg.norm(q, axis=1), 1e-6), -1, 1)); rib = np.abs(np.mod(a / TAU * 12, 1) - .5) / 12 * TAU * .2; bel = m * (z < .06); w = np.abs(np.mod(s / .30 + .10 * np.cos(a * 12), 1) - .5) * .30 * .2; t.fill(bel * np.maximum(t.edge(rib - .0052), t.edge(w - .0052)), '#c9b6ff')

    @f.over
    def art(t):
        x, y, z = t.P.T; m = t.at('beast') * (t.zone == t.names.index('fur')); t.fur('fur', .034, .030, ('#1b1048', '#6a48d0'), w=.0022, flow=(0, -.4, -1), seed=3, curl=.2)
        e = t.at('babyeyes'); X = np.abs(x) - .022; t.fill(e * t.edge(np.hypot(X, y - c[1] - .006) - .0125) * (z < c[2] - .02), INK); t.fill(e * t.edge(np.hypot(X - .004, y - c[1] - .013) - .0042) * (z < c[2] - .02), '#ffffff')
        t.stroke([c + V3(-.024, -.024, -.050), c + V3(0, -.036, -.048), c + V3(.024, -.024, -.050)], .0032, INK, on='babybody')
        for sx, yy, zz, r in ((.045, .275, .52, .015), (.098, .258, .488, .010), (.030, .322, .488, .007)):
            d = np.sqrt((np.abs(x) - sx * 1.02) ** 2 + (y - yy - .002) ** 2); t.fill(t.at('eyes') * t.edge(np.maximum(d - r, zz - z)), INK)
        r = np.hypot(x - at[0], y - at[1]); b = t.at('belly'); t.fill(b * t.at('bigcone') * t.line(np.mod(r, .024) - .012, .0016), '#8f1458'); t.hot(b * t.at('bigcone') * ss(.20, .05, r)); t.hot(b * t.at('cap') * .9); t.hot(t.at('cone') * .55 + t.at('cap') * .7)

        def widow(cv): cv.shape([(-26, 40), (26, 40), (5, 0), (26, -40), (-26, -40), (-5, 0)], '#ffd12e', 3, tone='#c0541c', smooth=False)
        t.decal(at + V3(0, 0, -.05), ax, .085, widow, on='cap', depth=.12, ppm=8)
    return f
