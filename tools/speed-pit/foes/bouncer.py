"""BOUNCER: a silverback in a cream dinner jacket (the sleeves gave up years ago). His shield is the padded door of the last club that let somebody in: torn out of the wall, bricks still on the hinges. The hinges glow, and they are what breaks.
Proud of: the door. Behind him he looks over the wrong shoulder first. Knocked out he still feels for his earpiece. Dead: the door falls shut on him, and the peephole opens once more."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3b import *                                                                                                                # noqa: F401,F403

f = Foe('bouncer', 'BOUNCER', 'Your name is not on the list. There is no list.', floor=3, size=3.0, radius=1.05, height=3.0, tex=2048, pen=.0125, accent=ACID, stats=stats('bouncer'), stride=1.9, stance='head y.05 s1.13', aim='head', aimLimit=(35, 18), outline=1.5, pitch=8)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, 1.02, -.28)); f.bone('body', 'hips', (0, 1.18, -.22)); f.bone('head', 'body', (0, 2.22, .16)); f.bone('jaw', 'head', (0, 2.27, .36)); f.bone('shades', 'head', (0, 2.44, .62))
SL, EL, HL = V3(-.66, 2.00, -.02), V3(-1.06, 1.30, -.06), V3(-1.12, .56, .08); KL, AL = V3(-.48, .60, -.02), V3(-.46, .17, -.22)
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + S_, 'body', SL * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('hand' + S_, 'fore' + S_, HL * m); f.bone('idx' + S_, 'hand' + S_, (HL + (.0, -.20, .115)) * m); f.bone('leg' + S_, 'hips', (s * .30, 1.0, -.28)); f.bone('shin' + S_, 'leg' + S_, KL * m); f.bone('foot' + S_, 'shin' + S_, AL * m); f.bone('coat' + S_, 'body', (s * .22, 1.10, -.60)); f.bone('brow' + S_, 'head', (s * .13, 2.56, .46))
DC = V3(0, 1.25, 1.75); f.bone('door', 'root', DC); f.bone('flap', 'door', DC + (-.16, .60, .075))
RP = [V3(.575 - .012 * i, 1.15, .10 - .108 * i) + (.05 * np.sin(np.pi * i / 6), -.60 * np.sin(np.pi * i / 6) ** .8, 0) for i in range(7)]                                       # the rope hangs in a bow from belt to belt
for i in range(6): f.bone('rope%d' % i, 'hips' if not i else 'rope%d' % (i - 1), RP[i])
f.bone('hook', 'rope5', RP[6])

# ---- barrel of a man
S = Sculpt(res=.024, zone='tux', bone='body')
S.add(ell((0, 1.74, -.10), (.67, .52, .47))).pair(ell((-.56, 1.98, -.06), (.30, .27, .30)), .10).add(ell((0, 2.10, -.10), (.44, .24, .34)), .12).add(ell((0, 1.32, .02), (.52, .40, .45)), .14).add(ell((0, 1.06, -.22), (.46, .24, .38)), .08, 'pants', 'hips')
f.sculpt('torso', S, tris=1000, weights=lambda V: (lambda k: dict(hips=1 - k, body=k))(ss(1.02, 1.24, V[:, 1])), wobble=.06, maxedge=.30, contact=.5)
A = Sculpt(res=.0195, zone='fur', bone='armL')
A.add(tube([SL + (.06, .02, 0), SL + (-.10, -.12, 0), (SL + EL) / 2 + (-.03, 0, 0), EL], [.24, .265, .225, .19], 14)).add(tube([EL, (EL * .62 + HL * .38), HL + (0, .10, 0), HL], [.19, .245, .175, .150], 14), .05, 'fur', 'foreL')
f.sculpt('armL', A, tris=700, weights=Chain(['armL', 'foreL'], tuple(HL), .7), wobble=.05, maxedge=.17); f.mirror('armL')
f.add('ripL', sheet(lambda u, v: (lambda a, c: np.stack([-.80 - .16 * v * (1 + .35 * np.sign(np.sin(a * 9 + 1))), 1.92 + .33 * np.cos(a) - .10 * v, -.02 + .33 * np.sin(a)], -1))(u * TAU, 0), 22, 1, .030, close_u=True), 'tux', 'armL', line=.9, wobble=.12); f.mirror('ripL')
f.add('cuffL', turned([(.15, -.075), (.205, -.080), (.215, 0), (.195, .085), (.15, .080)], 16, edge=70).at(HL + (0, .045, 0), R=look(EL - HL)), 'shirt', 'foreL', line=.9); f.add('linkL', globe(HL + (-.225, .03, .03), (.035, .048, .048), 8, 6), 'gold', 'foreL', line=.7); f.mirror('cuffL', 'linkL')
H_ = Sculpt(res=.0155, zone='skin', bone='handL'); H_.add(box(HL + (.0, -.175, .015), (.105, .145, .150), .075)).add(cone(HL + (.110, -.09, .11), HL + (.120, -.23, .15), .058, .050), .025)
for i, z in enumerate((-.105, -.030, .045)): H_.add(tube([HL + (-.055, -.20, z), HL + (-.075, -.325, z + .01), HL + (.050, -.335, z + .01), HL + (.085, -.25, z + .01)], [.050, .054, .050, .038], 9), .008)
f.sculpt('fistL', H_, tris=400, weights='handL', wobble=0); f.mirror('fistL')
f.add('idxL', pipe([HL + (-.05, -.19, .118), HL + (-.062, -.315, .125), HL + (-.050, -.47, .125)], [.054, .054, .044], 8, 6), 'skin', 'idxL', line=.8, contact=.3); f.mirror('idxL')
f.add('legL', pipe([(-.24, 1.08, -.27), (-.32, .92, -.24), KL, (-.47, .34, -.14), (-.46, .16, -.19)], [.27, .285, .215, .185, .215], 10, 8), 'pants', Chain(['hips', 'legL', 'shinL'], tuple(AL), .6), contact=.4, wobble=.06, dens=.9); f.mirror('legL')
F_ = Sculpt(res=.018, zone='shoe', bone='footL'); F_.add(ell((-.46, .115, -.18), (.150, .115, .19))).add(ell((-.475, .110, .06), (.165, .110, .175)), .07).add(box((-.468, .030, -.055), (.160, .030, .290), .028), .004, 'sole').keep(plane((0, -1, 0), 0), .004)
f.sculpt('shoeL', F_, tris=230, weights='footL', maxedge=.2); f.mirror('shoeL')

# ---- jacket: lapels lie on the chest, two tails, bow tie, belt with the clips of the rope
VX = lambda y: .03 + .30 * ss(1.18, 2.02, y)                                                                                         # noqa: E731  # half width of the shirt front
def lapel(u, v): y = 1.16 + .88 * v; w = .035 + .175 * np.sin(np.pi * np.minimum(v * .72, 1)) ** .8 * (v < .74) + .10 * (v >= .74); x = -VX(y) - w * u; return onto(S, x, y, .018 + .020 * np.sin(np.pi * u))                           # noqa: E302,E704
f.add('lapelL', sheet(lapel, 3, 9, .030), 'satin', 'body', line=.9, contact=.6); f.mirror('lapelL')
def tail(u, v): x = -.03 - (.40 - .10 * v) * u; return np.stack([x, 1.20 - .62 * v + .05 * u, -.50 - .10 * np.sin(np.pi * v * .6) - .10 * v + .22 * u ** 2], -1)                                                                   # noqa: E302,E704
f.add('tailL', sheet(tail, 4, 4, .035, zones=('tux', 'satin')), 'tux', lambda V: (lambda k: dict(body=1 - k, coatL=k))(ss(1.16, 1.0, V[:, 1])), line=.9, wobble=.3, contact=.4); f.mirror('tailL')
f.add('bow', merge(plate([(0, .045), (-.17, .115), (-.20, .03), (-.185, -.10), (0, -.045)], .08, .025).at((0, 2.035, .400), (-14, -8, 0)), plate([(0, .045), (-.17, .115), (-.20, .03), (-.185, -.10), (0, -.045)], .08, .025).flip().at((0, 2.035, .400), (-14, 8, 0)), rounded((.095, .115, .10), .03, at=(0, 2.035, .420))), 'gold', 'body', line=.9, contact=.6)
f.add('studs', same([globe(onto(S, 0, y, .004), (.030, .030, .018), 7, 4) for y in (1.78, 1.58, 1.38)]), 'gold', 'body', line=.7, contact=.4)
f.add('belt', turned([(.40, 1.10), (.475, 1.105), (.485, 1.15), (.470, 1.20), (.40, 1.20)], 22, edge=70).at((0, 0, -.155), scale=(1.06, 1, .93)), 'satin', 'hips', line=.8, contact=.4)
f.add('clips', merge(ring((.555, 1.17, .10), .050, .017, 8, 4, (0, 0, 90)), ring((.49, 1.17, -.55), .050, .017, 8, 4, (0, 30, 90))), 'gold', 'hips', line=.7)
f.add('rope', pipe(curve(RP, 19), .052, 6, 16, cap='flat'), 'velvet', Chain(['rope%d' % i for i in range(6)], tuple(RP[6]), .7), line=.8, wobble=0, contact=0)
def snap(at, d): return merge(turned([(0, -.06), (.066, -.06), (.074, -.02), (.060, .05), (.040, .07), (0, .07)], 9), ring((0, .135, 0), .060, .019, 10, 5, (90, 0, 0))).at(at, R=look(d))                                               # noqa: E302,E704
f.add('hookA', snap(RP[0], RP[0] - RP[1]), 'gold', 'rope0', line=.7); f.add('hookB', snap(RP[6], RP[6] - RP[5]), 'gold', 'hook', line=.7)

# ---- head: brow, muzzle, underbite, two small eyes over two smaller lenses
H = Sculpt(res=.0145, zone='fur', bone='head')
H.add(ell((0, 2.52, .10), (.285, .300, .300))).add(ell((0, 2.715, -.03), (.185, .155, .245)), .09).pair(ell((-.235, 2.36, .16), (.185, .235, .190)), .06).add(ell((0, 2.24, .02), (.33, .22, .25)), .08)
H.add(ell((0, 2.455, .300), (.225, .170, .150)), .02, 'skin').pair(tube([(-.012, 2.592, .440), (-.12, 2.622, .435), (-.240, 2.580, .335), (-.285, 2.48, .235)], [.050, .066, .058, .036], 10), .025, 'skin', 'browL')
H.add(ell((0, 2.300, .400), (.250, .155, .205)), .035, 'muzz').pair(ell((-.062, 2.415, .540), (.080, .056, .070)), .020, 'nose').pair(ell((-.056, 2.405, .610), (.026, .024, .04), (0, 0, 28)), .006, 'maw', 'head', op=1)
H.add(ell((0, 2.165, .370), (.262, .105, .205), (-4, 0, 0)), .0, 'muzz', 'jaw').cut(box((0, 2.236, .56), (.215, .024, .23), .02, (-3, 0, 0)), .012, 'maw', 'head').pair(ell((-.335, 2.46, .03), (.065, .095, .055), (0, -25, 0)), .015, 'skin').pair(ell((-.355, 2.46, .065), (.038, .060, .035)), .008, 'maw', 'head', op=1)
f.sculpt('head', H, tris=1950, weights=Soft(.026), dens=1.35, wobble=.03)
f.eye('eyeL', (-.112, 2.505, .405), .092, 'head', deg=(4, -8, 0), white='#fff3b8', iris='#ff8a1f', pupil=.42, irisr=.60, lid='#8a6ad8', lidopen=34, low='#8a6ad8', lowopen=32, lidtilt=-16, glow=.3, dens=1.5, n=12)
GL = [(-.105, .052), (.090, .058), (.102, .020), (.070, -.052), (-.060, -.060), (-.108, -.010)]
f.add('lensL', plate(GL, .030, .010, dome=.014, rings=1).at((-.128, 2.362, .618), (-8, -14, 0)), 'lens', 'shades', line=.9, contact=.5, dens=1.5); f.mirror('lensL')
f.add('wire', merge(wire([(-.045, 2.385, .634), (0, 2.412, .656), (.045, 2.385, .634)], .014, 5, 5), wire([(-.225, 2.402, .580), (-.31, 2.47, .36), (-.345, 2.50, .06)], .013, 5, 5), wire([(.225, 2.402, .580), (.31, 2.47, .36), (.345, 2.50, .06)], .013, 5, 5)), 'gold', 'shades', line=.7, contact=.3)
f.add('fangL', horn((-.150, 2.215, .520), (-.172, 2.355, .575), .040, (-.012, 0, .018), 7, 5, .9, .6), 'ivory', 'jaw', line=.8, dens=1.2); f.mirror('fangL')
f.add('teeth', teeth([(-.095, 2.225, .560), (0, 2.225, .582), (.095, 2.225, .560)], 4, .042, (0, 1, .10), .024, jitter=.2, seed=2, sharp=False, k=5, flat=.7, shrink=.1), 'ivory', 'jaw', line=.6, contact=.5)
f.add('bud', merge(globe((.392, 2.455, .075), (.034, .046, .046), 8, 6), pipe([(.392, 2.42, .08), (.36, 2.32, .17), (.315, 2.265, .235)], .014, 5, 5)), 'acid', 'head', line=.7)
f.add('coil', spring((.392, 2.42, .040), (.34, 2.10, -.13), .042, .0145, 5, 4, 30), 'acid', lambda V: (lambda k: dict(head=k, body=1 - k))(ss(2.10, 2.42, V[:, 1])), line=.6, contact=0)

# ---- the door
W2, H2 = .66, 1.04
D = Sculpt(res=.024, zone='pad', bone='door'); D.add(box(DC, (W2, H2, .055), .03)).disp(lambda P: .026 * ss(1.00, .92, np.abs(P[:, 1] - 1.25)) * ss(.62, .55, np.abs(P[:, 0])) * np.sqrt(np.abs(np.sin((P[:, 0] / .30 + (P[:, 1] - 1.25) / .42) * np.pi) * np.sin((P[:, 0] / .30 - (P[:, 1] - 1.25) / .42) * np.pi)) + 1e-9) * (P[:, 2] > DC[2]))
D.cut(box(DC + (0, .60, 0), (.235, .085, .3), .02), .004, 'edge'); f.sculpt('door', D, tris=950, weights='door', wobble=0, dens=1., contact=.3, maxedge=.3)
f.add('rimL', merge(*[pipe([DC + (.004, s * H2, 0), DC + (-W2 + .06, s * H2, 0), DC + (-W2, s * (H2 - .06), 0), DC + (-W2, 0, 0)], .062, 6, 7, flat=1.35, up=(0, 0, 1), cap='flat') for s in (-1, 1)]), 'chrome', 'door', line=.9, contact=.5); f.mirror('rimL')
f.add('slot', merge(*[rounded(q, .022, at=DC + a + (0, 0, .055)) for q, a in (((.60, .060, .10), (0, .705, 0)), ((.60, .060, .10), (0, .495, 0)), ((.065, .26, .10), (-.265, .60, 0)), ((.065, .26, .10), (.265, .60, 0)))]), 'chrome', 'door', line=.9, contact=.5)
f.add('flap', rounded((.20, .155, .035), .012, at=DC + (-.16, .60, .075)), 'gold', 'flap', line=.9)
f.add('kick', rounded((1.10, .22, .05), .018, at=DC + (0, -.865, .075)), 'chrome', 'door', line=.9, contact=.5); f.add('push', merge(pipe([DC + (.42, -.42, .06), DC + (.42, -.40, .17), DC + (.42, .16, .17), DC + (.42, .18, .06)], [.045, .050, .050, .045], 7, 7), *[turned([(0, 0), (.080, 0), (.070, .03), (0, .03)], 7).at(DC + (.42, y, .055), R=look((0, 0, 1))) for y in (-.42, .18)]), 'gold', 'door', line=.9)
f.add('grip', pipe([DC + (-.12, -.30, -.05), DC + (-.12, -.28, -.20), DC + (-.12, .28, -.20), DC + (-.12, .30, -.05)], .046, 6, 6), 'gold', 'door', line=.8)
HX = -W2 - .105
f.add('hinge', merge(*[pipe([DC + (HX, y - .22, .03), DC + (HX, y + .22, .03)], .092, 9, 2) for y in (-.58, .58)]), 'acid', 'door', line=.9, dens=1.2)
f.add('pins', merge(*[turned([(0, -.27), (.05, -.27), (.066, -.23), (.05, -.20), (.05, .20), (.066, .23), (.05, .27), (0, .27)], 6).at(DC + (HX, y, .03)) for y in (-.58, .58)], *[rounded((.30, .30, .035), .012, at=DC + (-W2 + .10, y, .085)) for y in (-.58, .58)]), 'chrome', 'door', line=.9)
f.add('bricks', merge(*[rounded(q, .025, d, DC + a) for q, d, a in (((.24, .13, .17), (0, 0, 8), (HX - .13, .70, .0)), ((.20, .13, .17), (0, 0, 5), (HX - .15, .555, .01)), ((.15, .12, .16), (0, 0, -9), (HX - .10, .43, 0)), ((.23, .13, .17), (0, 0, -6), (HX - .14, -.50, 0)), ((.17, .13, .16), (0, 0, 12), (HX - .12, -.66, .01)))]), 'brick', 'door', line=1., contact=.5)

f.coat('fur', '#3c55d8', shade='#1c1464', hi='#9cc0ff', rim='#c58cff', scuff=0, grime=.10, dots=.9, shine=.05); f.coat('skin', '#a98cf0', shade='#4c2a94', hi='#e6d8ff', rim='#ff9ad0', shine=.18, scuff=0, grime=.05); f.coat('muzz', '#c4aef8', shade='#6a42b4', hi='#ffffff', shine=.15, scuff=0, grime=0); f.coat('nose', '#3a2270', shade='#1e0f44', hi='#b8a0ff', shine=.6, scuff=0, grime=0); f.coat('maw', '#7a1038', shade='#3a0620', light=0, scuff=0, grime=0)
f.coat('tux', '#ffe9ba', shade='#c8647e', hi='#ffffff', scuff=.05, grime=.12, shine=.05); f.coat('satin', '#5a2a9e', shade='#2a1058', hi='#c8a0ff', shine=.45, scuff=0, grime=0); f.coat('shirt', '#ffffff', shade='#a49ae0', hi='#ffffff', scuff=0, grime=0); f.coat('pants', '#4a2590', shade='#200c4c', hi='#9a78ec', shine=.12, scuff=0, grime=.1); f.coat('shoe', '#2c1758', shade='#140830', hi='#c8b0ff', shine=.7, scuff=0, grime=0); f.coat('sole', '#ffffff', shade='#a49ae0', scuff=.2, grime=.2)
f.coat('gold', '#ffcf33', shade='#b4541c', hi='#fffbd0', shine=.65, scuff=.05, grime=0); f.coat('chrome', '#dfe5f8', shade='#666ca8', hi='#ffffff', shine=.6, scuff=.25, grime=.1); f.coat('velvet', '#e01648', shade='#7a0638', hi='#ff8aa4', shine=.05, dots=1., scuff=0, grime=0); f.coat('ivory', '#fff6dc', shade='#c99a7a', shine=.35, scuff=0, grime=0); f.coat('lens', '#1c0c38', shade='#0e0520', hi='#ff5ab0', shine=.8, scuff=0, grime=0, light=.6)
f.coat('pad', '#ff3b82', shade='#96104e', hi='#ffb4d4', shine=.22, scuff=.06, grime=.15); f.coat('edge', '#4a1030', shade='#2a0620', light=.2, scuff=0, grime=0); f.coat('acid', ACID, shade='#6fc41c', hi='#f8ffd8', glow=1., ao=.1, crease=0, solid=0, shine=.3, scuff=0, grime=0); f.coat('brick', '#ff8c4a', shade='#a83a3a', hi='#ffd0a0', scuff=.3, grime=.1)
f.coat('lidL', '#8a6ad8', shade='#4c2a94', ao=.15, dots=.4); f.coat('lidR', '#8a6ad8', shade='#4c2a94', ao=.15, dots=.4)


@f.under
def pattern(t):
    x, y, z = t.P.T; b = t.at('torso') * t.at('tux'); front = b * (z > .02) * t.edge(np.abs(x) - VX(y)) * (y > 1.17); t.fill(front, '#ffffff'); t.fill(front * t.edge(np.abs(np.mod(np.abs(x) / .072 + .5, 1) - .5) * .072 - .0045) * (np.abs(x) > .045), '#b8b0ec')
    fr = t.at('fur') * t.at('head'); t.fill(fr * ss(.08, -.10, z + .30 * (y - 2.5) + .05 * np.sin(x * 40)), '#c9d4ff'); a = t.at('armL') * t.at('fur'); t.fill(a * ss(1.62, 1.80, y + .05 * np.sin(np.arctan2(x + .8, z) * 9)), '#2c3cb4')
    g = (x / .30 + (y - 1.25) / .42), (x / .30 - (y - 1.25) / .42); p = t.at('pad') * (z > DC[2]); q = [np.mod(k, 1) - .5 for k in g]; t.fill(p * ss(.10, .55, q[0] * .5 - q[1] * .5), '#ff7aac'); t.fill(p * ss(.14, .50, q[1] * .5 - q[0] * .5), '#c81c62')
    e = t.at('brick'); t.fill(e * (t.noise(14, 2, 3) > .62), '#d85a3a'); v = t.at('velvet'); s, d, a_ = t.along(np.array(curve(RP, 19))); t.fill(v * t.bands(s + a_ * .010, .085, .16), '#a80c40')


@f.over
def ink(t):
    x, y, z = t.P.T; p = t.at('pad') * (z > DC[2] - .01); g = (x / .30 + (y - 1.25) / .42), (x / .30 - (y - 1.25) / .42); d = np.minimum(*[np.abs(np.mod(k + .5, 1) - .5) for k in g]) * .244; t.fill(p * t.edge(d - .0075), '#7a0a42')
    k = np.round(g[0]), np.round(g[1]); cx, cy = (k[0] + k[1]) * .15, (k[0] - k[1]) * .21 + 1.25; r = np.hypot(x - cx, y - cy); t.fill(p * t.edge(r - .036), INK); t.fill(p * t.edge(r - .027), '#ffcf33'); t.fill(p * t.edge(np.hypot(x - cx + .008, y - cy - .009) - .009), '#fffbd0')
    bk = t.at('door') * t.at('pad') * (z < DC[2]); t.fill(bk, '#7a4a8c'); t.fill(bk * t.edge(np.abs(np.mod(x / .22, 1) - .5) * .22 - .006), '#3a1450'); [t.stroke([(s * .55, 1.25 - s2 * .9, DC[2] - .1), (-s * .0, 1.25, DC[2] - .1), (s * .55, 1.25 + s2 * .9, DC[2] - .1)], .016, '#5a2a6c', on='door', taper=(0, 0)) for s in (-1, 1) for s2 in (1,)]
    c = t.at('kick') * (z > DC[2] + .05); [t.stroke([DC + (a, -.85 + b_, .13), DC + (a + .12, -.89 + b_, .13), DC + (a + .22, -.83 + b_, .13)], .011, '#7a80b8', on='kick') for a, b_ in ((-.45, .02), (-.10, -.06), (.18, .04))]; [t.fill(c * t.edge(np.hypot(x - a, y - 1.25 + b_) - .018), INK) for a in (-.50, .50) for b_ in (.79, .94)]
    def sole(cv): cv.put(cv.mask(ellipse((0, 16), 17, 26)), '#7a80b8'); cv.put(cv.mask(ellipse((2, -28), 13, 16)), '#7a80b8'); [cv.brush([(-20, v), (22, v + 4)], 2.4, '#dfe5f8', taper=(0, 0)) for v in (0, 9, 18, 27, -30, -22)]                           # noqa: E704
    t.decal(DC + (-.18, -.865, .10), (0, 0, 1), .21, sole, up=(.5, 1, 0), on='kick', depth=.05); a = t.at('acid') * t.at('hinge'); t.fill(a * t.edge(np.abs(np.mod((y - 1.25) / .147, 1) - .5) * .147 - .008), '#3f8f1c')
    # face and fur
    for s in (-1, 1): t.stroke([(s * .035, 2.52, .53), (s * .020, 2.47, .54)], .009, '#4c2a94', on='skin'); t.stroke([(s * .10, 2.330, .60), (s * .175, 2.315, .56), (s * .225, 2.27, .48)], .010, '#5a34a4', on='muzz'); t.stroke([(s * .19, 2.40, .44), (s * .235, 2.35, .42), (s * .245, 2.29, .40)], .010, '#5a34a4', on='muzz'); [t.fill(t.at('muzz') * t.edge(np.hypot(x - s * u, y - v) - .010) * (z > .4), '#5a34a4') for u, v in ((.10, 2.285), (.155, 2.275), (.13, 2.31))]
    t.fur('fur', .085, .105, ['#2436b0', '#86a6ff', '#1c1a78'], .0068, flow=lambda P: np.stack([.55 * np.sign(P[:, 0]) * (P[:, 1] > 2.1), -1 + 0 * P[:, 0], -.5 * (P[:, 1] > 2.3)], 1), curl=.15, open_=.35)
    [t.stroke([(.04 + .03 * i, 2.96 - .012 * i, .10), (.05 + .04 * i, 2.90 - .02 * i, -.05), (.05 + .045 * i, 2.80 - .02 * i, -.20)], .009, '#1c1a78', on='fur') for i in range(4)]
    [t.stroke([(HL[0] - .10, HL[1] - .22, HL[2] + d_), (HL[0] - .12, HL[1] - .33, HL[2] + d_), (HL[0] - .06, HL[1] - .385, HL[2] + d_)], .009, INK, on='fistL', depth=.05) for d_ in (-.066, .010, .085)]
    # the jacket was cut for somebody else: a burst seam down the back, a pocket with a cloth
    k = t.at('torso') * t.at('tux') * (z < -.05); sp = np.abs(x + .018 * np.sin(y * 46)) - .075 * np.sin(np.pi * np.clip((y - 1.42) / .62, 0, 1)) ** .7 * ((y > 1.42) & (y < 2.04)); t.fill(k * t.edge(sp) * (y > 1.42) * (y < 2.04), '#c9d4ff'); t.fill(k * t.line(sp, .010) * (y > 1.40) * (y < 2.06), INK); [t.stroke([(-.14, y0, -.62), (.14, y0 + .02, -.62)], .011, '#e01648', on='torso', depth=.12, taper=(0, 0)) for y0 in (1.55, 1.70, 1.85)]
    t.fill(k * t.edge(np.abs(x) - .006) * ((y < 1.42) | (y > 2.04)), INK); [t.stroke([(s * .02, 1.60 + .1 * i, .4), (s * .20, 1.60 + .13 * i, .4)], .008, '#c8647e', on='tux', depth=.3) for s in (-1, 1) for i in (0,)]
    sat = t.at('pants') * t.at('legL'); sd = np.arctan2(-(x + .42), z + .16); t.fill(sat * t.edge(np.abs(sd - np.pi / 2) * .22 - .030), '#c8a0ff')


# ---- moves. The door is a thing of its own (place D, attitude dr); the left hand holds on to it as long as grip says so. The rope hangs at the belt or lies along points
DOWN, FWD = (0, 0, 0), (-90, 0, 0)


def before(p, g, to, Ro):
    M = rot(g['dr']); D = g['D']; put(p, 'door', to(D), Ro @ M); p.move('flap', y=.205 * g['flap'][0]); k = g['grip'][0]; q = dict(g)
    if k > 0: q['LH'] = lerp(g['LH'], D + M @ V3(-.12 + .0, g['hy'][0], -.20) - (M @ rot(FWD)) @ V3(0, -.27, .015), k); q['lM'] = blend(rot(g['lw']), M @ rot(FWD), k)
    k = g['grip2'][0]
    if k > 0: q['RH'] = lerp(g['RH'], D + M @ V3(.40, g['hy'][0], -.055) - (M @ rot(FWD)) @ V3(0, -.36, 0), k); q['rM'] = blend(rot(g['rw']), M @ rot(FWD), k)
    return q


def blend(A, B, k): u, _, v = np.linalg.svd(A * (1 - k) + B * k); return u @ v                                                         # noqa: E302,E704


def after(p, g, to, Ro): p.rot('idxR', 0, 0, -g['idx'][0]); p.size('idxR', 1, 1 - .25 * g['idx'][0] / 115, 1); p.rot('idxL', 0, 0, 115); p.size('idxL', 1, .75, 1); p.rot('rope0', 0, 0, g['sw'][0]); p.rot('browL', 0, 0, -g['brow'][0]); p.rot('browR', 0, 0, g['brow'][0]); p.rot('lidL', g['lid'][0]); p.rot('lidR', g['lid'][0] + g['wink'][0]); p.move('shades', y=g['sh'][0], z=-.4 * g['sh'][0])        # noqa: E302,E704


R_ = Puppet(dict(D=[-.62, 1.10, .74], dr=[0, -16, 0], grip=1., grip2=0., hy=0., flap=0., LH=HL, RH=[1.12, .62, .20], LF=[-.48, .17, -.10], RF=[.48, .17, -.10], lf=[0, -16, 0], rf=[0, 16, 0], le=[-1, -.1, -.5], re=[1, -.1, -.5], br=[10, 0, 0], hd=[-8, 0, 0], idx=115., sw=0., brow=0., lid=0., wink=0., sh=0.), before, after, hands='root')
mk = R_.mk; P0 = R_.P0; on = R_.on; track = R_.track
HANG = np.array(RP); SW = [(['coatL', 'coatR'], 2.2, .25, .9)]; SWR = SW
B0 = mk(); ROPE = ['rope%d' % i for i in range(6)]


def idle(p, t, u):                                                                                                             # shifts his weight; every loop somebody talks into his ear
    a = np.sin(TAU * u); b = np.sin(TAU * u * 2); k = bump(u, .30, .82); on(p, mk(hip=[.05 * a, -.03 + .012 * b, 0], hr=[0, 0, 1.6 * a], br=[10 + 1.2 * b, 4 * a, -2 * a], hd=[-8 + 5 * k, -5 * a - 16 * k, 10 * k], D=[-.62 + .03 * a, 1.10 + .012 * b, .74], RH=lerp([1.12, .62 + .02 * b, .20], [.66, 2.30, .34], k), rw=lerp([0, 0, 0], [-165, 0, -14], k), re=lerp([1, -.1, -.5], [1, -.5, .1], k), idx=115 - 110 * k, sw=5 * a, brow=8 * k, lid=10 * k)); p.squash('body', 1 + .012 * b); p.rot('eyeL', 0, 14 * a); p.rot('eyeR', 0, 14 * a)


f.clip('idle', 3.2, loop=True, fn=idle, follow=SWR)


def move(p, t, u):                                                                                                             # the knuckle walk of a great ape, with a door
    q = {}
    for s, n, ph in ((-1, 'L', 0.), (1, 'R', .5)): z, y, ok = stride(u, 1.9, .16, .60, ph); q[n] = ([s * .46, .17 + y, z - .22], [0 if ok else 22 * np.sin(np.pi * min(y / .16, 1)), s * 14, 0])
    z, y, ok = stride(u, 1.9, .30, .50, .06); w = wave(u, 1, -.05); d = np.sin(TAU * 2 * (u - .10)); on(p, mk(hip=[.05 * w, -.13 + .035 * d, 0], hr=[6, -7 * w, 4 * w], br=[25 + 2 * d, 10 * w, -5 * w], hd=[-27 - 2 * d, -4 * w, 2 * w], LF=q['L'][0], RF=q['R'][0], lf=q['L'][1], rf=q['R'][1], RH=[.98, .40 + y, .56 + z * .92], rw=[0 if ok else 30 * np.sin(np.pi * min(y / .3, 1)), 0, 0], re=[1, .1, -.4], D=[-.50 + .03 * w, 1.16 + .05 * d, .98], dr=[4, -10 + 4 * w, -3 * w], brow=6, sw=12 * np.sin(TAU * (u - .2))))


f.clip('move', 1.9 / 2.4, loop=True, fn=move, events=[(.02, 'step'), (1.9 / 4.8, 'step')], follow=SWR)
G0 = mk(hip=[0, -.36, -.02], hr=[6, 0, 0], br=[22, 0, 0], hd=[-25, 0, 0], D=[0, 1.24, 1.24], dr=[-3, 0, 0], RH=[.98, .40, .62], LF=[-.56, .17, -.02], RF=[.56, .17, -.30], flap=1., brow=10, lid=8)


def guard(p, t, u): a, b = np.sin(TAU * u), np.sin(TAU * 2 * u); k = bump(u, .55, .75); on(p, mk(G0, hip=[.03 * a, -.36 + .012 * b, -.02], D=[.02 * a, 1.24 + .010 * b, 1.24], hd=[-25, 5 * a, 0], lid=8 + 60 * k * (np.sin(np.pi * k) > .2))); p.rot('eyeL', 0, 20 * a); p.rot('eyeR', 0, 20 * a)                 # noqa: E302,E704


f.clip('guard', 2.0, loop=True, fn=guard, follow=SWR)
U1 = mk(hip=[0, -.05, 0], br=[8, 30, 0], hd=[-4, 62, -6], RH=[.70, 2.42, .46], rw=[-170, 0, -60], idx=0, re=[1, -.4, .1], D=[-.62, 1.12, .62], dr=[0, -4, 0], brow=12); U2 = mk(hip=[0, -.03, 0], br=[4, 32, 0], hd=[-10, 66, 6], RH=[.70, 2.42, .46], rw=[-170, 0, -60], idx=0, re=[1, -.4, .1], D=[-.62, 1.12, .62], dr=[0, -4, 0], brow=-14, lid=-16, sh=-.02); U3 = mk(hip=[0, -.10, 0], br=[14, -34, 0], hd=[-8, -64, -4], D=[-.84, 1.18, .30], dr=[0, -42, 0], brow=14, RH=[1.0, .95, .55])
g_tu = track([(0, B0, None), (.16, U1, 'out'), (.42, U1, None), (.52, U2, 'back'), (.62, U2, None), (.84, U3, 'back'), (1.40, U3, None), (1.60, mk(U3, hd=[-8, -50, -4]), 'ease')])


def turn(p, t, u):                                                                                                             # the wrong shoulder; nobody there; oh; then he shuffles round
    d = {k: v.copy() for k, v in P0.items()}; on(p, g_tu(t)); del d; k = ramp(t, .62, .74) * (1 - ramp(t, 1.5, 1.6))
    if k > 0: s = np.sin(TAU * (t - .62) / .44); p.move('hips', y=.05 * abs(s) * k); p.rot('body', 0, 0, 5 * s * k)


f.clip('turn', 1.6, fn=turn, events=[(.52, 'huh'), (.84, 'step'), (1.06, 'step'), (1.28, 'step')], follow=SW)


def hurt(p, t, u): k = hit(u); on(p, mk(hip=[0, -.03 * k, -.06 * k], br=[10 - 10 * k, 8 * k, 3 * k], hd=[-8 - 16 * k, -10 * k, 10 * k], D=[-.62, 1.10 + .02 * k, .74 - .10 * k], dr=[6 * k, -16 - 6 * k, 4 * k], jaw=16 * k, sh=-.05 * k, lid=30 * k, RH=lerp(P0['RH'], [1.20, .84, .34], k)))                  # noqa: E302,E704


f.clip('hurt', .3, fn=hurt)

# shield on the floor, he sits behind it and counts birds
ST = mk(grip=0., hip=[0, -.62, -.30], hr=[-14, 0, 0], br=[18, 0, 0], hd=[2, 0, 0], LF=[-.62, .14, .52], RF=[.62, .14, .48], lf=[-48, -26, 0], rf=[-48, 26, 0], D=[-.10, .115, 1.52], dr=[-90, 8, 0], LH=[-.95, .40, .28], RH=[.52, 2.02, .30], rw=[-165, 0, -20], re=[1, -.3, 0], idx=0, jaw=14, lid=16, sh=-.07, brow=-14)


def stun(p, t, u): a = TAU * u; on(p, mk(ST, hr=[-14, 0, 3 * np.sin(a)], br=[18 + 3 * np.sin(2 * a), 5 * np.sin(a), 6 * np.sin(a + .5)], hd=[4 + 9 * np.cos(a), 14 * np.sin(a), 13 * np.sin(a + .8)], RH=[.52 + .06 * np.sin(a), 1.98, .34 + .04 * np.cos(a)], jaw=14 + 5 * np.sin(2 * a))); p.rot('eyeL', 16 * np.cos(2 * a), 20 * np.sin(2 * a)); p.rot('eyeR', 16 * np.cos(2 * a + 2), 20 * np.sin(2 * a + 2))   # noqa: E302,E704


f.clip('stun', 2.0, loop=True, fn=stun, follow=SW)
N1 = mk(hd=[-10, 0, 0], RH=[.62, 1.92, .92], rw=[-172, 0, 0], idx=0., re=[1, -.5, 0], br=[8, -6, 0], brow=14, lid=16); OUT = mk(hd=[-4, 20, 8], br=[4, 14, 0], RH=[1.12, 2.10, .05], rw=[-150, 0, -78], idx=115, re=[.6, -1, 0], jaw=12, brow=-6)
g_ta = track([(0, B0, None), (.22, N1, 'back'), (.78, N1, None), (.98, OUT, 'back'), (1.16, OUT, None), (1.42, B0, 'ease')])


def taunt(p, t, u): on(p, g_ta(t)); k = ramp(t, .18, .28) * (1 - ramp(t, .74, .86)); s = np.sin(TAU * t / .27); p.rot('head', 0, 13 * s * k); p.rot('handR', 0, 0, 22 * s * k)                                # no. no. no. out.   # noqa: E302,E704


f.clip('taunt', 1.42, fn=taunt, events=[(.98, 'pose')], follow=SWR)

# he comes in through his own door
S0 = mk(grip=0., D=[.1, 1.12, .55], dr=[0, 0, 0], hip=[0, -.12, -.70], LF=[-.40, .17, -.8], RF=[.40, .17, -.8], LH=[-.95, .7, -.4], br=[18, 0, 0], hd=[-14, 0, 0], brow=12)
def ajar(a, k=1.): h = V3(HX, 0, .03); return V3(.1, 1.12, .55) + h - rot((0, a, 0)) @ h                                                                                                                     # noqa: E302,E704  # center of the door when it has turned round its hinges by a
g_sp = track([(0, S0, None), (.26, mk(S0, br=[8, 0, 0]), None), (.36, mk(S0, hip=[.05, -.02, -.60], RH=[.62, 1.30, .55], rw=FWD, br=[4, -20, 0], D=ajar(20), dr=[0, 20, 0], jaw=16), 'in'), (.50, mk(S0, hip=[.1, -.04, -.30], RH=[.85, 1.35, .75], rw=FWD, br=[12, -14, 0], D=ajar(104), dr=[0, 104, 0], RF=[.44, .17, .1], LF=[-.4, .17, -.4]), 'out'), (.66, mk(S0, hip=[.05, -.05, 0], D=ajar(92), dr=[0, 92, 0], RF=[.48, .17, -.05], LF=[-.46, .17, -.05], LH=[-.98, 1.15, .5], lw=FWD), 'ease'), (.86, mk(hip=[0, -.10, 0], br=[16, -8, 0], D=[-.56, 1.36, .74], dr=[-6, -16, 0]), 'ease'), (1.0, mk(hip=[0, -.10, 0], br=[16, 0, 0], D=[-.52, 1.08, .80], brow=12, jaw=10), 'in'), (1.18, B0, 'ease')])


def spawn(p, t, u): on(p, g_sp(t)); p.move('door', y=key(t, (0, 2.6), (.22, 0, 'in'))); s = key(t, (0, .001), (.05, .001), (.24, 1, 'out')); p.size('hips', s, s, s); put(p, 'hips', (.1, 3.6, .5)) if s < .01 else None                                                     # noqa: E302,E704


f.clip('spawn', 1.2, fn=spawn, events=[(.22, 'land'), (.36, 'kick'), (1.0, 'land')], follow=SW)

# slam: the door goes up over his head and comes down flat like a fly swatter
UP = mk(grip2=1., hip=[0, .02, -.06], hr=[-6, 0, 0], br=[-16, 0, 0], hd=[-4, 0, 0], D=[0, 3.32, -.10], dr=[-46, 0, 0], hy=-.66, LF=[-.60, .17, -.02], RF=[.60, .17, -.34], jaw=26, brow=18, lid=-8, le=[-1, .3, .1], re=[1, .3, .1]); FL = mk(grip2=1., hip=[0, -.40, .16], hr=[14, 0, 0], br=[44, 0, 0], hd=[-34, 0, 0], D=[0, .15, 1.62], dr=[88, 0, 0], hy=-.62, LF=[-.60, .17, .10], RF=[.60, .17, -.42], rf=[24, 16, 0], jaw=8, brow=18, le=[-1, .4, -.2], re=[1, .4, -.2])
CR = mk(hip=[0, -.22, .04], hr=[8, 0, 0], br=[24, 0, 0], hd=[-16, 0, 0], D=[-.2, .98, .92], dr=[4, 0, 0], RH=[.60, 1.0, .75], rw=FWD, LF=[-.60, .17, -.02], RF=[.60, .17, -.34], brow=14)
g_ts = track([(0, B0, None), (.20, CR, 'ease'), (.50, UP, 'back'), (.85, UP, None)]); g_ds = track([(0, UP, None), (.07, mk(UP, D=[0, 2.75, 1.10], dr=[20, 0, 0], br=[8, 0, 0], hip=[0, -.10, .06]), 'in'), (.13, FL, 'lin'), (.20, mk(FL, D=[0, .22, 1.62], dr=[82, 0, 0], hip=[0, -.34, .14]), 'out'), (.27, FL, 'in'), (.52, FL, None), (.80, CR, 'ease'), (1.05, B0, 'ease')])


def tell_slam(p, t, u): on(p, g_ts(t)); q = tremble(t, .48, .56, .85, 8); p.rot('door', 0, 0, 1.6 * q); p.rot('hips', 0, 0, .8 * q)       # noqa: E302,E704
def do_slam(p, t, u): on(p, g_ds(t)); p.squash('body', key(t, (.10, 1), (.16, .90, 'out'), (.36, 1)))                               # noqa: E302


f.clip('tell_slam', .85, fn=tell_slam, follow=SW); f.clip('do_slam', 1.05, fn=do_slam, events=[(.13, 'strike')], follow=SW)

# rope: whirled over his head, then straight at you, then he hauls
W1 = mk(hip=[0, -.06, -.06], br=[-4, 22, -4], hd=[-6, -20, 4], RH=[.72, 2.62, .30], rw=[-180, 0, 0], idx=115, re=[1, -.2, -.1], D=[-.78, 1.12, .60], dr=[0, -26, 0], brow=16, jaw=14, RF=[.56, .17, -.30], LF=[-.50, .17, .02]); TH = mk(W1, hip=[0, -.16, .14], hr=[4, -12, 0], br=[20, -26, 0], hd=[-20, 32, 0], RH=[.46, 1.72, 1.34], rw=[-92, 0, 0], jaw=22, D=[-.92, 1.12, .40], dr=[0, -48, 0]); HA = mk(W1, hip=[0, -.14, -.16], hr=[-8, 10, 0], br=[-6, 26, 0], hd=[4, -28, 0], RH=[.92, 1.42, .10], rw=[-60, 0, 0], jaw=4, D=[-.80, 1.12, .60], dr=[0, -30, 0])
GR = mk(hip=[0, -.10, 0], br=[10, 20, 6], hd=[-2, 10, 6], RH=[.80, .98, .08], rw=[0, 0, 0], brow=8)


def rope(p, Q): lay(p, ROPE, Q, RP[6]); return p                                                                                    # noqa: E302,E704


def palm(p): A, T = p.world(); i = p.sk.i('handR'); return T[i] + A[i] @ (V3(0, -.20, .02))                                              # noqa: E302,E704


def lasso(p, t, w):                                                                                                               # a loop that turns over the hand
    h = palm(p); a = w * TAU; L = []
    for i in range(7): x = i / 6.; b = a - 3.0 * x; r = 1.05 * ss(0, .45, x) * (.9 + .1 * x); L.append(h + V3(np.cos(b) * r, .24 + .20 * ss(0, .4, x) - .55 * np.sin(b) * r, np.sin(b) * r * .8))
    L[0] = h; return np.array(L)


g_tr = track([(0, B0, None), (.17, GR, 'ease'), (.42, W1, 'back'), (.80, W1, None)]); g_dr = track([(0, W1, None), (.12, TH, 'in'), (.34, TH, None), (.52, HA, 'back'), (.72, HA, None), (.84, GR, 'ease'), (1.0, B0, 'ease')])
SPIN = lambda t: .10 + 1.9 * (t - .8)                                                                                               # noqa: E731


def tell_rope(p, t, u):
    on(p, g_tr(t)); h = now(p, ROPE, RP[6]); k = ramp(t, .17, .40)
    if k > 0: rope(p, lerp(h, lasso(p, t, SPIN(t)), k))


def do_rope(p, t, u):
    on(p, g_dr(t)); h = now(p, ROPE, RP[6]); a = palm(p); s = np.linspace(0, 1, 7)[:, None]; k = key(t, (0, 0), (.12, 1, 'in')); far = key(t, (0, 1.2), (.12, 4.3, 'in'), (.34, 4.3), (.56, 3.0, 'ease'), (.80, .9, 'in')); d = V3(-.10, -.06, 1.); line = a + d * far * s + V3(0, 1, 0) * (np.sin(np.pi * s) * key(t, (.12, .10), (.34, -.30), (.52, .0), (.80, -.35))) + V3(1, 0, 0) * np.sin(s * 9 - t * 30) * .10 * ramp(t, .1, .2) * (1 - ramp(t, .3, .5))
    Q = lerp(lasso(p, t, SPIN(.8 + t)), line, k); rope(p, lerp(Q, h, ramp(t, .80, .98)))


f.clip('tell_rope', .80, fn=tell_rope, events=[(.17, 'grab')], follow=SW); f.clip('do_rope', 1.0, fn=do_rope, events=[(.12, 'strike')], follow=SW)

# shield rush
C1 = mk(hip=[0, -.34, -.24], hr=[10, 0, 0], br=[30, 0, 0], hd=[-26, 0, 0], D=[0, 1.10, .98], dr=[14, 0, 0], RH=[1.02, .42, .52], LF=[-.56, .17, .06], RF=[.54, .17, -.70], rf=[20, 14, 0], brow=20, lid=6, flap=1.); C2 = mk(C1, hip=[0, -.28, -.10], RF=[.54, .34, -.30], rf=[10, 14, 0], D=[0, 1.30, .86], dr=[-12, 0, 0], hd=[-34, 0, 0], jaw=26, br=[22, 0, 0])
g_tc = track([(0, B0, None), (.16, C2, 'out'), (.32, C1, 'in'), (.44, C2, 'ease'), (.58, C1, 'in'), (.75, C1, None)]); BR = mk(C1, hip=[0, -.30, -.16], br=[8, 0, 0], hd=[-14, 0, 0], D=[0, 1.10, 1.02], dr=[-14, 0, 0], LF=[-.58, .17, .46], RF=[.56, .17, .22], lf=[-22, -14, 0], rf=[-22, 14, 0])


def tell_shieldrush(p, t, u): on(p, g_tc(t)); q = tremble(t, .56, .62, .75, 11); p.rot('door', 0, 0, 1.4 * q)                             # noqa: E302,E704


def do_shieldrush(p, t, u):                                                                                                       # gallops in place: four bounds, then the brakes
    k = ramp(t, 0, .10) * (1 - ramp(t, 1.62, 1.80)); w = (t / .42) % 1.; s, c = np.sin(TAU * w), np.cos(TAU * w); q = {}
    for x, n, ph in ((-1, 'L', 0.), (1, 'R', .10)): b = TAU * (w + ph); q[n] = [x * .50, .17 + .20 * max(np.sin(b), 0), -.20 + .48 * np.cos(b)], [16 * np.sin(b), x * 12, 0]
    b = TAU * (w + .45); G = mk(C1, hip=[0, -.22 + .07 * s, -.04], hr=[10 + 7 * c, 0, 0], br=[32 - 4 * c, 0, 0], hd=[-32 - 4 * c, 0, 0], D=[0, 1.12 + .06 * s, 1.10], dr=[16 + 4 * s, 0, 2 * c], LF=q['L'][0], RF=q['R'][0], lf=q['L'][1], rf=q['R'][1], RH=[1.0, .42 + .26 * max(np.sin(b), 0), .45 + .52 * np.cos(b)], jaw=22)
    v = lerp(R_.vec(C1), R_.vec(G), ramp(t, 0, .10)); on(p, lerp(v, R_.vec(BR), 1 - k) if t > .2 else v)


f.clip('tell_shieldrush', .75, fn=tell_shieldrush, events=[(.32, 'step'), (.58, 'step')], follow=SW); f.clip('do_shieldrush', 1.9, fn=do_shieldrush, events=[(.02, 'step')] + [(.21 + .42 * i, 'step') for i in range(4)] + [(1.72, 'land')], follow=SW)

# the door shuts on him
DY = [(0, B0, None), (.18, mk(grip=0., hip=[.05, .0, -.15], br=[-12, 14, 6], hd=[-26, 10, 14], LH=[-1.2, 1.9, .3], RH=[1.3, 1.8, .3], D=[-.30, 1.16, .95], dr=[-6, -4, 0], jaw=30, lid=30, sh=-.06, brow=-16), 'out')]; LY = dict(grip=0., jaw=16, lid=60, brow=-16, sh=.10, LF=[-.50, .17, .0], RF=[.50, .17, .0], LH=[-1.55, 1.75, -.05], RH=[1.55, 1.75, -.05], lw=[0, 0, -80], rw=[0, 0, 80], le=[-1, -.2, -.3], re=[1, -.2, -.3])
g_di = track(DY + [(.55, mk(hip=[0, 0, 0], br=[-4, 0, 0], hd=[-16, 0, 0], D=[-.1, 1.10, 1.15], dr=[-14, 0, 0], **LY), 'in'), (1.4, mk(hip=[0, 0, 0], br=[-4, 0, 0], hd=[-16, 0, 0], D=[-.1, 1.10, 1.15], dr=[-14, 0, 0], **LY), None)])


def die(p, t, u):
    on(p, g_di(t)); a = key(t, (.16, 0), (.55, -86, 'in'), (.64, -80, 'out'), (.72, -86, 'in')); p.rot('hips', a); p.move('hips', y=-.52 * ramp(t, .2, .55), z=-.35 * ramp(t, .2, .55))
    for n, s in (('L', -1), ('R', 1)): A, T = p.world(); i = p.sk.i('leg' + n); p.ik('leg' + n, 'shin' + n, 'foot' + n, T[i] + V3(s * .20, key(t, (.2, -.8), (.55, .30, 'in'), (.8, -.10, 'ease')), key(t, (.2, .1), (.55, .72, 'in'))), (s * .3, 1, 0), flat=False); p.face('foot' + n, rot((key(t, (.2, 0), (.55, -80)), s * 24, 0))); i = p.sk.i('arm' + n); A, T = p.world(); p.ik('arm' + n, 'fore' + n, 'hand' + n, lerp(T[i] + V3(s * .7, .9, .3), V3(s * 1.62, .22, -1.55), ramp(t, .3, .6)), (s * .4, 1, .2), flat=False); p.face('hand' + n, rot((0, 0, s * 80)))
    b = key(t, (.40, 0), (.86, 1, 'in'), (.94, .93, 'out'), (1.02, 1, 'in')); put(p, 'door', lerp([-.1, 1.10, 1.15], [0, 1.16, -.50], b) + V3(0, .55 * np.sin(np.pi * min(b, 1)) * .4, 0), rot((lerp(-14, -98, b), 0, 0))); p.move('flap', y=.205 * key(t, (1.0, 0), (1.10, 1, 'back'), (1.30, 1), (1.38, 0)))


f.clip('die', 1.4, fn=die, events=[(.55, 'land'), (.86, 'land'), (1.10, 'tick'), (1.36, 'tick')], follow=SW)

f.hit('door', 'box', (1.42, 2.16, .24), (0, 0, .03), 'armor'); f.hit('door', 'capsule', (.17, 1.75), (HX, 0, .04), 'weak'); f.hit('head', 'sphere', .43, (0, .30, .12)); f.hit('body', 'box', (1.30, 1.50, .95), (0, .30, .10), 'soft'); f.hit('foreL', 'capsule', (.25, 1.35), (-.02, -.42, .06)); f.hit('foreR', 'capsule', (.25, 1.35), (.02, -.42, .06)); f.hit('shinL', 'capsule', (.25, .85), (0, -.18, -.08)); f.hit('shinR', 'capsule', (.25, .85), (0, -.18, -.08))
f.point('hand', 'handR', tuple((HL + (0, -.22, .02)) * V3(-1, 1, 1)), model=True); f.point('mouth', 'head', (0, 2.24, .62), model=True); f.point('hinge', 'door', tuple(DC + (HX, 0, .08)), model=True)

if __name__ == '__main__': f.main()
