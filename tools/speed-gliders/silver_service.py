"""SILVER SERVICE: SOUS SHARK's tray leaves the kitchen on its own. The cover splits like a beetle's shell, the good cutlery spreads out as feathers,
a gas ring pushes from behind. Dinner has not been killed yet: a lobster holds on to the front rim and looks back under it at whoever hangs below."""
from gliderkit import *                                                                                                            # noqa: F401,F403


def blade(kind):
    """Cutlery in its own plane: x along the piece from the handle's end, y across, z = thickness. Zones: grip, brass, steel."""
    g = lambda L, w: merge(plate([(0, -w * .55), (.03, -w * .72), (L * .5, -w * .42), (L, -w * .52), (L, w * .52), (L * .5, w * .42), (.03, w * .72), (0, w * .55)], .042, .014).zoned('grip'), rounded((.034, w * 1.12, .050), .007, None, (L + .012, 0, 0)).zoned('brass'))          # noqa: E731
    if kind == 'cleaver': q = [(.27, -.055), (.40, -.060), (.415, -.185), (1.03, -.205), (1.06, -.180), (1.06, .085), (.98, .105), (.33, .080), (.27, .050)]; return merge(g(.25, .080), plate(q, .020, .008).zoned('steel'))
    if kind == 'chef': q = [(.25, -.085), (.60, -.080), (.88, -.045), (1.12, .055), (.90, .062), (.60, .062), (.25, .045)]; return merge(g(.23, .070), plate(q, .018, .007).zoned('steel'))
    if kind == 'fork':
        q = [(.22, -.020), (.52, -.022), (.60, -.075), (.70, -.092), (.98, -.090), (.99, -.066), (.76, -.058), (.76, -.036), (1.01, -.030), (1.02, -.010), (.76, -.008), (.76, .014), (1.01, .024), (1.00, .044), (.76, .038), (.76, .058), (.97, .078), (.95, .100), (.68, .090), (.60, .068), (.52, .020), (.22, .018)]
        return merge(g(.20, .058), plate(q, .020, .006).zoned('steel'))


def make():
    f = Glider('silver_service', 'SILVER SERVICE', '#12b8c4', '#ff4a26')
    TC, TR = V3(0, .02, .40), (.40, .60)                                                                                          # tray: middle, half axes
    # feathers: each blade is laid along a direction, its flat turned toward the people behind
    def lay(d, face, at): x = np.asarray(d, float); x = x / np.linalg.norm(x); z = np.asarray(face, float); z = z - x * (z @ x); z /= np.linalg.norm(z); return dict(pos=at, R=np.stack([x, np.cross(z, x), z], 1))
    B = dict(cleaver=((.985, .17, .10), (.34, .06, .20)), chef=((.93, .02, -.36), (.33, .035, .10)), fork=((.80, .60, -.05), (.26, .09, .06)))
    f.part('RWing', (.32, .05, .16), fold=((0, 1, 0), 98), window=(0, .8), style='snap', bank=.11, axis=(0, 0, 1), wag=.9, rate=1.6, rush=2., warp=0, mirror=True)
    f.part('RFork', (.26, .09, .06), fold=((0, 0, 1), 52), window=(.15, 1.), style='snap', bank=.08, axis=(0, 0, 1), wag=1.4, rate=2.1, rush=7., warp=9., mirror=True)
    f.part('RShell', (.13, .10, -.10), fold=((.15, .55, 1), 62), window=(.0, .5), slow=True, style='snap', axis=(.15, .55, 1), wag=2.2, rate=1.9, rush=11., warp=14., bank=.05, phase=.35, mirror=True)
    f.part('RClaw', (.20, .035, .88), fold=((0, 1, 0), -20), window=(.3, .8), slow=True, style='snap', axis=(.2, 1, .1), wag=9., rate=.62, rush=-16., warp=10., phase=.1, mirror=True)
    for k, part in (('cleaver', 'RWing'), ('chef', 'RWing'), ('fork', 'RFork')):
        d, at = B[k]; f.add(k + 'R', blade(k).at(**lay(d, (.0, .72, -.70) if k != 'fork' else (-.15, .30, -.94), at)), None, part, line=.9, dens=1.); f.twin(k + 'R')
    # tray
    ring_ = lambda k, y: (TR[0] * k, y)                                                                                            # noqa: E731
    f.add('tray', turned([(0, -.012), (.80, -.012), (.90, .004), (1.03, .040), (1.06, .054), (1.03, .068), (.96, .058), (.84, .014), (0, .008)], 20, edge=30, zones=['under', 'under', 'under', 'silver', 'silver', 'silver', 'cloth', 'cloth']).at(TC, scale=(TR[0], 1, TR[1])), 'silver', 'Hub', dens=1.1, contact=0)
    f.add('lugR', pipe([(.375, .062, .24), (.47, .075, .27), (.47, .075, .47), (.385, .062, .50)], .016, 5, 5), 'brass', 'Hub', line=.5, contact=0); f.twin('lugR')
    # the cover, split: quarter shells standing up behind like a beetle that is about to go
    def half(u, v):                                                                                                                  # u round the opening edge to the rim, v from the front to the back
        a, b = np.pi * v, np.pi / 2 * u; return np.stack([np.sin(a) * np.sin(b) * .36, np.sin(a) * np.cos(b) * .40, np.cos(a) * .47], 1)
    Rs = rot((0, -16, 0)) @ rot((0, 0, -40)) ; Rs = Rs if (Rs @ V3(0, 1, 0))[0] > 0 else rot((0, -16, 0)) @ rot((0, 0, 40)); sh = sheet(half, 5, 8, .020, zones=('shell', 'lining')); so = V3(.17, .10, -.10)
    m = sh.at(so + V3(.02, .05, .0), R=Rs); f.add('shellR', m, None, 'RShell', dens=.95, contact=0); f.twin('shellR')
    kn = so + V3(.02, .05, 0) + Rs @ V3(.012, .40, 0); f.add('knobR', turned([(0, -.01), (.020, -.01), (.016, .02), (.040, .045), (.036, .075), (0, .088)], 9).at(kn, R=look(Rs @ V3(0, 1, 0))), 'brass', 'RShell', line=.5); f.twin('knobR')
    # the gas ring behind
    gz = -.30; f.add('burner', turned([(0, -.10), (.090, -.10), (.120, -.075), (.128, -.02), (.150, -.01), (.150, .030), (.110, .040), (.060, .026), (0, .026)], 12, zones=['iron', 'iron', 'iron', 'iron', 'iron', 'iron', 'jet', 'jet']).at((0, .085, gz + .05), R=look((0, 0, -1))), 'iron', 'Hub', dens=1., line=0)
    f.add('flames', same([horn((np.sin(a) * .104, .085 + np.cos(a) * .104, gz + .02), (np.sin(a) * .150, .085 + np.cos(a) * .150, gz - .145), .030, (np.sin(a) * .018, np.cos(a) * .018, 0), 5, 4) for a in np.arange(8) / 8 * TAU]), 'flame', 'Hub', line=.5, whip=whipped((0, 0, gz + .02), (0, 0, -1), .30, .2), contact=0)
    f.add('pipe', pipe([(0, .085, gz + .14), (0, .055, -.12), (0, .010, .0)], .026, 7, 5), 'brass', 'Hub', line=0)
    # the lobster: tail over the tray, chest at the rim, face hanging over it upside down and backward
    zf = TC[2] + TR[1]; f.add('tail', same([turned([(0, -.034), (.070, -.034), (.082, -.010), (.076, .026), (0, .034)], 8).at((0, .108 + .030 * np.sin(k * .8), zf - .20 - k * .064), R=look((0, .1, -1)), scale=(1 - .10 * k, .72 - .05 * k, 1)) for k in range(5)]), 'shellred', 'Hub', line=0)
    f.add('fan', same([plate(ellipse((0, .070), .036, .074, n=9), .016, .005).at((0, .135, zf - .485), R=rot((-62, 0, 0)) @ rot((0, 0, a))) for a in (-52, -26, 0, 26, 52)]), 'shellred', 'Hub', line=0, contact=0)
    S = Sculpt(res=.0085, zone='shellred', bone='Hub'); S.add(ell((0, .140, zf - .080), (.098, .066, .125))).add(ell((0, .092, zf + .036), (.082, .062, .085)), .05).add(ell((0, .020, zf + .062), (.066, .070, .058)), .045); f.sculpt('chest', S, tris=310, weights='Hub', dens=1.2)
    F = V3(0, .0, zf + .055); n = EYE - F; n /= np.linalg.norm(n); up = np.cross(-n, (1., 0, 0)); up = up if up[1] > 0 else -up; K = np.stack([np.cross(up, n), up, n], 1); g = lambda x, y, z=0.: F + K @ V3(x, y, z)                                              # noqa: E731
    f.add('stalksR', pipe([g(.030, .010, .02), g(.058, .018, .055), g(.066, .022, .070)], [.016, .013, .013], 6, 3), 'shellred', 'Hub', line=0); f.twin('stalksR')
    f.add('leyes', same([globe(g(s * .069, .024, .088), (.036, .038, .030), 10, 5, R=K) for s in (1, -1)]), 'eye', 'Hub', line=.6, dens=2., contact=0)
    f.add('lidR', cupola(.040, 0, 74, 9, 3, .006).at(g(.069, .024, .088), R=K @ rot((-64, 0, -16))), 'shellred', 'Hub', line=.4, contact=0, dens=1.3); f.twin('lidR')
    f.add('gape', plate([(-.044, .008), (-.020, .016), (0, .012), (.020, .016), (.044, .008), (.030, -.026), (0, -.036), (-.030, -.026)], .020, .006).at(g(0, -.034, .052), R=K), 'maw', 'Hub', line=0, dens=1.8, contact=0)
    f.add('fringe', teeth([g(-.036, -.026, .064), g(0, -.021, .066), g(.036, -.026, .064)], 6, .017, tuple(-up), .0065, 2, .3, k=4), 'tooth', 'Hub', line=0, dens=1.8, contact=0)
    side = np.sign((K @ V3(1, 0, 0))[0]); ant = lambda s: [g(side * s * .024, .040, .03), g(side * s * .10, .13, .06), V3(s * .34, .10, zf + .02), V3(s * .62, .04, zf - .02), V3(s * .88, -.02, zf - .26)]                                                                                            # noqa: E731
    f.add('feelerR', pipe(ant(1), [.0095, .008, .007, .006, .004], 4, 9), 'feeler', 'Hub', line=.45, dens=.9, whip=lambda V: (np.clip((V[:, 0] - .12) / .85, 0, 1) * .85, np.clip(V[:, 0], 0, 1) * .6), contact=0); f.twin('feelerR')
    # claws over the rim
    cl = V3(.20, .035, .88); f.add('armR', pipe([(.085, .10, zf - .06), (.15, .125, zf - .10), cl + V3(.015, .045, .03)], [.020, .024, .026], 6, 5), 'shellred', 'RClaw', line=.6)
    up_ = [(-.030, -.060), (.030, -.060), (.060, -.010), (.056, .055), (.030, .110), (-.006, .150), (-.004, .100), (-.020, .058), (-.052, .062), (-.062, .020), (-.052, -.028)]; th_ = [(-.046, .030), (-.020, .050), (-.030, .090), (-.052, .128), (-.074, .092), (-.074, .050)]
    M_ = np.stack([V3(1, 0, 0), -np.cross(n, (1., 0, 0)) * np.sign((-np.cross(n, (1., 0, 0)))[1]) * -1, V3(0, 0, 0)], 1); down = -up; M_ = np.stack([np.cross(down, n), down, n], 1); co = cl + V3(.055, -.030, .125)
    f.add('clawR', merge(plate(up_, .062, .020, dome=.010), plate(th_, .046, .014, dome=.006)).at(co, R=M_ @ rot((0, 0, 14)), scale=(1.12, 1.12, 1)), 'claw', 'RClaw', line=.8, dens=1.6); f.twin('armR', 'clawR')
    # what else is on the tray: half a lemon, parsley
    f.add('lemon', turned([(0, -.05), (.040, -.042), (.066, -.012), (.070, .012), (.062, .016), (0, .014)], 12, zones=['peel', 'peel', 'peel', 'peel', 'pulp']).at((-.20, .10, .52), R=look((-.35, .8, -.45))), 'peel', 'Hub', line=0)
    f.add('parsley', same([globe(p, (.040, .034, .040), 6, 4) for p in ((.19, .07, .36), (.235, .075, .41), (.20, .115, .40))]), 'green', 'Hub', line=0)
    bar(f, 'silver', 'grip', r=.0145)

    f.coat('steel', '#e6ecf8', shade='#a4b0dc', hi='#ffffff', shine=.22, scuff=.2, glow=.22); f.coat('silver', '#d9e0ee', shade='#7380ac', hi='#ffffff', shine=.6, scuff=.2); f.coat('under', '#fff4e2', shade='#c0a0c0', shine=0, scuff=.05); f.coat('grip', '#ff4a26', tint=1, scuff=.1); f.coat('brass', '#ffc23a', shade='#a0581c', hi='#fffbd0', shine=.5, scuff=.1)
    f.coat('cloth', '#fff4e2', shade='#b9a0c0', scuff=0); f.coat('shell', '#12b8c4', tint=0, shine=.35, scuff=.12); f.coat('lining', '#fff0d8', shade='#c99a90', scuff=0, light=.2); f.coat('iron', '#3a3048', shade='#17122a', hi='#9a8ac8', shine=.15, scuff=.3); f.coat('jet', '#fff6dc', shade='#f0c890', glow=1, dots=0); f.coat('flame', '#39b8ff', shade='#2a50e0', hi='#e8fbff', glow=1., dots=.5, scuff=0)
    f.coat('shellred', '#ff3a22', shade='#96102e', hi='#ffc09a', shine=.25, scuff=0, ao=.6); f.coat('claw', '#ff3a22', shade='#96102e', hi='#ffc09a', shine=.25, scuff=0, ao=.5); f.coat('eye', '#fff8e4', shade='#c8a8c8', shine=.5, scuff=0, dots=0, glow=.35); f.coat('maw', '#5a0a20', shade='#30040f', scuff=0, light=0); f.coat('tooth', '#fff8e0', shade='#c9a878', scuff=0); f.coat('feeler', '#ff8a4a', shade='#b03a1c', scuff=0, ao=0); f.coat('peel', '#ffd92e', shade='#d07a1a', scuff=0); f.coat('pulp', '#fff3a0', shade='#e0b030', scuff=0); f.coat('green', '#4fc83a', shade='#1c7040', hi='#d0ff90', scuff=0)

    @f.under
    def cloth(t):
        x, y, z = t.P.T; m = t.at('cloth'); w = .10; a, b = np.mod(x + .025, w) < w / 2, np.mod(z, w) < w / 2; t.fill(m * a, '#ff8a78'); t.fill(m * b, '#ff8a78'); t.fill(m * a * b, '#ff4a36')
        m = t.at('lining'); a, b = np.mod(x + y, w) < w / 2, np.mod(z, w) < w / 2; t.fill(m * a, '#ffb09a'); t.fill(m * b, '#ffb09a'); t.fill(m * a * b, '#ff6a50')
        u = t.at('under'); q = np.hypot((x - TC[0]) / TR[0], (z - TC[2]) / TR[1]); ang = np.arctan2(x / TR[0], (z - TC[2]) / TR[1]); pet = .56 + .10 * np.abs(np.sin(ang * 8)); t.fill(u * t.edge((np.abs(q - pet - .06) - .035) * .45), '#ffc23a'); t.fill(u * t.edge((q - .40) * .45), PRIMARY); t.fill(u * t.edge((np.abs(q - .30) - .018) * .45), '#fff4e2'); t.fill(u * t.edge((.80 - q) * .45) * (np.mod(ang / TAU * 40, 1) < .5), ACCENT); t.fill(u * t.edge((np.abs(q - .785) - .012) * .45), '#7a1830')
        m = t.at('chest', 'claw', 'tail', 'fan') * 1.; t.fill(m * ss(.66, .69, t.noise(34, 2, 5)), '#ff7a4a')

    @f.over
    def art(t):
        x, y, z = t.P.T
        # shells: a painted rim, a grin of rivets along the split, a face on the back like a bug that wants to look dangerous
        for k, (d, at) in B.items():
            L = lay(d, (.0, .72, -.70) if k != 'fork' else (-.15, .30, -.94), at); q = (t.P - at) @ L['R']; m = t.at(k + 'R'); st = m * (t.zone == t.names.index('steel')); gr = m * (t.zone == t.names.index('grip')); u, v = q[:, 0], q[:, 1]
            for r0 in (.07, .13, .19): r = np.hypot(u - r0, v); t.fill(gr * t.edge(r - .0125), INK); t.fill(gr * t.edge(r - .0085), '#ffc23a')
            if k == 'cleaver': t.fill(st * t.edge(np.abs(v + .165 + .006 * np.sin(u * 40)) - .004), '#7c88b4'); t.fill(st * t.edge(v + .165 + .006 * np.sin(u * 40)), '#ffffff'); r = np.hypot(u - .97, v - .035); t.fill(st * t.edge(r - .036), INK); t.fill(st * t.edge(np.abs(v - .03 * np.sin(u * 16) + .02 - 0 * u) - .0035) * (u > .46) * (u < .84), '#7c88b4')
            if k == 'chef': t.fill(st * t.edge(v + .052 - .12 * np.clip(u - .62, 0, 1) - .10 * np.clip(u - .9, 0, 1)), '#ffffff'); [t.fill(st * t.line(u - v * .8 - c_, .0028) * (np.abs(v) < .05), '#9aa6cc') for c_ in (.42, .47, .52)]
        # blood red smile on the cleaver? no: teeth marks, somebody bit it
        R1, o1 = Rs, so + V3(.02, .05, 0); q = (t.P - o1) @ R1; m = t.at('shell'); th = np.arctan2(q[:, 0] / .36, q[:, 1] / .40); al = np.arccos(np.clip(q[:, 2] / .47, -1, 1)); e = np.sin(al) * np.sin(th) * .36
        t.fill(m * t.edge(np.abs(e - .030) - .010), '#ffc23a'); t.fill(m * t.edge(np.abs(np.sin(al) * np.cos(th) * .40 - .030) - .010), '#ffc23a')
        eye = lambda c, r: np.hypot((al - c[0]) * .42, (th - c[1]) * .36 * np.sin(al)) - r                                            # noqa: E731
        c1 = (2.12, .66); t.fill(m * t.edge(eye(c1, .098)), INK); t.fill(m * t.edge(eye(c1, .088)), '#fff4d8'); t.fill(m * t.edge(eye((2.20, .58), .050)), ACCENT); t.fill(m * t.edge(eye((2.22, .56), .026)), INK); t.fill(m * t.edge(eye((2.13, .66), .012)), '#ffffff')
        for c2, r in (((1.10, .80), .055), ((.78, .45), .034), ((1.42, 1.22), .036)): t.fill(m * t.edge(eye(c2, r)), INK); t.fill(m * t.edge(eye(c2, r - .010)), '#ffd92e')
        # lobster
        d = (t.P - F) @ K; X = np.abs(d[:, 0]); e = t.at('eye'); t.fill(e * t.edge(np.hypot(X - .063, d[:, 1] - .022) - .0165) * (d[:, 2] > .09), INK); t.fill(e * t.edge(np.hypot(X - .068, d[:, 1] - .030) - .0055) * (d[:, 2] > .09), '#ffffff')
        m = t.at('claw'); q = (t.P - co) @ (M_ @ rot((0, 0, 14))); r = np.hypot(q[:, 0] - .008, q[:, 1] - .010); t.fill(m * t.edge(np.abs(r - .030) - .0035), '#96102e'); [t.fill(m * t.edge(np.hypot(q[:, 0] - a, q[:, 1] - b) - .0062), '#ffd0a8') for a, b in ((.0, .0), (.018, .022), (.002, .030))]
        t.hot(t.at('jet')); j = t.at('jet') * (z < gz + .10); an = np.arctan2(x, y - .085); rj = np.hypot(x, y - .085); t.fill(j * t.edge(rj - .040), INK); t.fill(j * t.edge(rj - .036), '#ffb81e'); t.fill(j * t.edge(np.hypot(x + .012, y - .099) - .009), '#ffffff'); fl = t.at('flame'); t.fill(fl * t.edge(z - gz + .02 - 0 * x) * 0, '#ffffff'); t.fill(fl * ss(gz - .02, gz - .10, z), '#b8f4ff'); t.hot(t.at('burner') * (z < gz + .04) * .5)
        k = t.at('pulp'); q = (t.P - V3(-.20, .10, .52)) @ look((-.35, .8, -.45)); a = np.arctan2(q[:, 0], q[:, 2]); r = np.hypot(q[:, 0], q[:, 2]); t.fill(k * t.edge(np.abs(np.mod(a / TAU * 9, 1) - .5) / 9 * TAU * r - .0035), '#ffffff'); t.fill(k * t.edge(.055 - r), '#ffffff')
    return f
