"""CORDON BLEUGH: the best cook in the world, and he knows it. An octopus sitting in his own soup, a mustache made of two small arms (he cooks with it), a hat full of stars he sewed on himself. The secret under the hat is a microwave with a frozen dinner in it; the plug hangs out at the back all the time.
Clips without a prefix are the acts in the pot (hat on, soup round him); bald_* are the same ones for act 3 (hat gone, soup gone, microwave out, on eight stumps with plasters). move, stun, tell_rush, do_rush, out, die belong to act 3 anyway."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f2b import *                                                                                                                # noqa: F401,F403

f = Foe('cordonbleugh', 'CORDON BLEUGH', 'Nine stars. He counted them himself.', floor=2, size=8.0, radius=2.0, height=8.0, tex=2048, pen=.021, accent='#ff5a2a', stats=dict(hp=5600, speed=2.0), stride=0, stance='head rx7', aim='head', aimLimit=(32, 16), outline=2.0, pitch=7)
TEAL, NAVY = '#18bdb4', '#173a86'
f.bone('root', None, (0, 0, 0)); f.bone('soup', 'root', (0, 2.3, 0)); f.bone('all', 'root', (0, 0, 0)); f.bone('body', 'all', (0, .95, 0)); f.bone('chest', 'body', (0, 2.15, 0)); f.bone('kerch', 'chest', (0, 3.0, 1.22)); f.bone('head', 'chest', (0, 3.12, .0)); f.bone('jaw', 'head', (0, 3.62, .25))
AZ = [22.5 + 45 * i for i in range(8)]
for i, a in enumerate(AZ): b = np.radians(a); f.bone('st%d' % i, 'all', (np.sin(b) * 1.62, .42, np.cos(b) * 1.62))
MU = V3((.10, 3.84, 1.36), (.80, 3.66, 1.58), (1.46, 3.50, 1.36), (1.98, 3.78, 1.12))
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = V3(s, 1, 1); f.bone('cheek' + S_, 'head', (s * .95, 3.72, .72)); f.bone('brow' + S_, 'head', (s * .62, 4.86, 1.12))
    for k in range(4): f.bone('mu%d%s' % (k, S_), 'mu%d%s' % (k - 1, S_) if k else 'head', MU[k] * m)
f.bone('ladle', 'mu3R', (1.86, 4.12, 1.17)); f.bone('micro', 'head', (0, 5.74, -.12)); f.bone('dish', 'micro', (-.22, 5.96, .05)); f.bone('hat0', 'head', (0, 5.0, -.10)); f.bone('hat1', 'hat0', (0, 5.95, -.14)); f.bone('hat2', 'hat1', (0, 7.0, -.20))
CO = V3((-.28, 5.90, -.72), (-.30, 5.30, -1.36), (-.32, 4.45, -1.46), (-.30, 3.65, -1.40))
for k in range(3): f.bone('cord%d' % k, 'cord%d' % (k - 1) if k else 'micro', CO[k])

# ---- head: wide face, bald dome, a mouth with a beak in it
S = Sculpt(res=.045, zone='skin', bone='head'); S.add(ell((0, 3.98, .02), (1.52, .94, 1.24))).add(ell((0, 4.86, -.14), (1.22, 1.10, 1.17)), .22).add(ell((0, 3.32, .20), (1.10, .42, 1.02)), .16)
S.pair(ell((-1.02, 3.70, .62), (.58, .48, .58)), .14).pair(ell((-.66, 4.38, .82), (.58, .57, .46)), .12)
S.add(tube([(-.95, 3.72, .98), (-.5, 3.70, 1.24), (0, 3.74, 1.32), (.5, 3.70, 1.24), (.95, 3.72, .98)], [.10, .16, .17, .16, .10], 18), .08)
S.cut(extrude((0, 3.50, 1.2), [(-.86, .13), (-.70, .045), (-.40, .0), (0, -.02), (.40, .0), (.70, .045), (.86, .13), (.62, -.10), (.30, -.18), (0, -.20), (-.30, -.18), (-.62, -.10)], .85, .02), .02, 'maw')
S.add(tube([(-.66, 3.33, 1.03), (-.34, 3.235, 1.22), (0, 3.21, 1.27), (.34, 3.235, 1.22), (.66, 3.33, 1.03)], [.07, .095, .10, .095, .07], 16), .05, 'lip'); S.pair(ball((-.66, 4.375, 1.01), .432), .035, op=1)
S.disp(lambda P: -.020 * ss(.5, 1.0, np.abs(P[:, 0])) * np.maximum(0, np.sin(P[:, 1] * 15 + np.abs(P[:, 0]) * 6)) ** 3 * ss(4.4, 4.1, P[:, 1]) * ss(3.2, 3.4, P[:, 1]) * (P[:, 2] < .7))


def whead(V):
    x, y, z = V.T; my = 3.46 + .16 * np.clip(np.abs(x) / .86, 0, 1) ** 2; j = ss(.20, .55, z) * ss(my + .04, my - .05, y) * ss(1.10, .80, np.abs(x)) * ss(2.95, 3.12, y); q = {'jaw': j}
    for s, S_ in ((-1, 'L'), (1, 'R')): q['cheek' + S_] = (1 - j) * np.exp(-(((x - s * .98) / .34) ** 2 + ((y - 3.72) / .30) ** 2 + ((z - .74) / .42) ** 2)) * .95
    q['head'] = 1 - j - q['cheekL'] - q['cheekR']; return q


f.sculpt('head', S, tris=4700, dens=1.25, weights=whead, wobble=.10, contact=.6)
f.add('beakU', horn((0, 3.68, .80), (0, 3.33, 1.27), .37, (0, .11, .07), 9, 6, .8), 'beak', 'head', line=.9, contact=0); f.add('beakD', horn((0, 3.14, .80), (0, 3.41, 1.15), .29, (0, -.06, .05), 9, 5, .8), 'beak', 'jaw', line=.9, contact=0)
f.eye('eyeL', (-.66, 4.38, .97), .46, 'head', deg=(3, -9, 90), flat=.86, white='#fff4c8', iris='#ffa62a', pupil=.42, irisr=.66, slit=.42, veins=6, glow=.55, n=20, dens=1.6)
RE = rot((3, -9, 0))
for nm, op, up, tl in (('lid', 26, 1, 6), ('low', 40, -1, 0)):
    for S_, s in (('L', -1), ('R', 1)): f.bone(nm + S_, 'head', (s * .66, 4.38, .97))
    f.add(nm + 'L', cupola(.506, 0, 90, 18, 5, .055).at(deg=(-90 * up, 0, 0)).at(deg=(-op * up, 0, 0), scale=(1, 1, .90)).at(deg=(0, 0, tl)).at((-.66, 4.38, .97), R=RE), 'lid', nm + 'L', line=.8, contact=0); f.mirror(nm + 'L')
f.add('browL', pipe([(-.14, 4.76, 1.30), (-.36, 4.89, 1.36), (-.68, 5.02, 1.29), (-1.02, 5.02, 1.05), (-1.26, 4.88, .80)], [.055, .135, .150, .110, .030], 8, 12, flat=.8), 'brow', 'browL', line=.9, contact=.5); f.mirror('browL')
MP = [tuple(q) for q in V3((.04, 3.86, 1.30), (.34, 3.83, 1.52), (.80, 3.66, 1.60), (1.16, 3.52, 1.50), (1.50, 3.50, 1.33), (1.82, 3.60, 1.18), (2.03, 3.84, 1.11), (2.06, 4.12, 1.13), (1.90, 4.30, 1.17), (1.70, 4.24, 1.20), (1.66, 4.06, 1.21), (1.80, 3.98, 1.20))]
f.add('muL', pipe([(-q[0], q[1], q[2]) for q in MP], [.13, .20, .205, .185, .165, .145, .125, .105, .088, .072, .056, .030], 9, 32, cap='flat'), 'must', Chain(['mu%dL' % k for k in range(4)], (-2.02, 4.3, 1.15), .9), line=.9, contact=.5); f.mirror('muL')

# ---- jacket, kerchief, stumps
S = Sculpt(res=.055, zone='cloth', bone='body'); S.add(lathe((0, 0, 0), [(0, .62), (1.56, .62), (1.72, .74), (1.86, 1.20), (1.90, 1.75), (1.74, 2.30), (1.50, 2.72), (1.18, 3.02), (.95, 3.16), (0, 3.16)], .05)).add(ell((0, 1.65, .38), (1.52, 1.0, 1.66)), .2)
S.add(torus((0, 3.10, .02), 1.10, .16, (4, 0, 0), .7), .05, 'collar').cut(lathe((0, 0, 0), [(0, .3), (1.5, .3), (1.50, .80), (1.2, 1.0), (0, 1.0)], .03), .02, 'lining')
S.pair(ell((-1.30, 2.60, .0), (.52, .40, .58), (0, 0, 24)), .12); S.disp(lambda P: .035 * np.sin(P[:, 1] * 7 + 1.6 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 3)) * ss(2.7, 1.9, P[:, 1]) * ss(.6, 1.1, np.abs(P[:, 0])) + .030 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 14) * ss(1.25, .7, P[:, 1]))
BT = []
for s in (-1, 1):
    for y in (1.10, 1.62, 2.12, 2.56): q, n = S.ray((s * (.40 + .05 * (y - 1.1)), y, 4.), (0, 0, -1)); BT.append((q, n))
f.sculpt('jacket', S, tris=3500, weights=lambda V: {'chest': ss(1.6, 2.5, V[:, 1]), 'body': 1 - ss(1.6, 2.5, V[:, 1])}, wobble=.12, contact=.6)
f.add('buttons', same([turned([(0, -.02), (.13, -.02), (.14, .02), (.11, .07), (.05, .085), (0, .08)], 10).at(q + n * .01, R=look(tuple(n))) for q, n in BT]), 'brass', lambda V: {'chest': ss(1.6, 2.5, V[:, 1]), 'body': 1 - ss(1.6, 2.5, V[:, 1])}, line=.8)
K = Sculpt(res=.045, zone='scarf', bone='chest'); K.add(torus((0, 3.06, .07), 1.25, .175, (10, 0, 0), .85)).add(ell((0, 2.90, 1.40), (.24, .20, .19)), .04, 'scarf', 'kerch').pair(cone((-.10, 2.84, 1.46), (-.44, 2.40, 1.64), .11, .21), .05, 'scarf', 'kerch').pair(ell((-.47, 2.33, 1.67), (.22, .11, .07), (-20, 0, 34)), .05, 'scarf', 'kerch')
f.sculpt('scarf', K, tris=850, weights=lambda V: {'kerch': ss(.95, 1.25, V[:, 2]) * ss(.62, .40, np.abs(V[:, 0])) * ss(3.02, 2.86, V[:, 1]), 'chest': 1 - ss(.95, 1.25, V[:, 2]) * ss(.62, .40, np.abs(V[:, 0])) * ss(3.02, 2.86, V[:, 1])}, contact=.6)
ST = [(0, .98, 1.02), (0, .80, 1.30), (0, .50, 1.56), (0, .36, 1.86), (0, .40, 2.14)]
stump = merge(pipe(ST, [.40, .43, .39, .33, .27], 10, 9), ring((0, .66, 1.44), .40, .12, 13, 5, (60, 0, 0), .8).zoned('cuff'))
f.add('stumps', same([stump.at(R=rot((0, a, 0))) for a in AZ]), 'stump', lambda V: (lambda a, r: dict([('st%d' % i, ss(1.05, 1.55, r) * (np.floor(a / 45) == i)) for i in range(8)], body=1 - ss(1.05, 1.55, r)))(np.degrees(np.arctan2(V[:, 0], V[:, 2])) % 360, np.hypot(V[:, 0], V[:, 2])), line=.9, contact=.5)

# ---- the hat, and what is under it
S = Sculpt(res=.055, zone='hat', bone='hat0'); S.add(lathe((0, 0, -.10), [(0, 4.98), (1.36, 4.98), (1.40, 5.05), (1.34, 5.45), (1.36, 5.92), (0, 5.92)], .03, (-3, 0, 0)), 0, 'band').add(ell((0, 6.45, -.14), (1.50, .75, 1.45)), .10).add(ell((0, 7.10, -.18), (1.55, .80, 1.50)), .10)
for i in range(7): a = i / 7 * TAU + .22; S.add(ball((np.sin(a) * 1.12, 6.78 + .16 * np.sin(i * 2.3), np.cos(a) * 1.08 - .16), .80 + .07 * np.sin(i * 1.7)), .035)
S.add(ell((.10, 7.55, -.20), (.95, .52, .90)), .05).cut(lathe((0, 0, -.10), [(0, 4.8), (1.24, 4.8), (1.24, 5.9), (1.02, 6.72), (0, 6.80)], .02, (-3, 0, 0)), .02, 'lining')
f.sculpt('hat', S, tris=3100, weights=lambda V: (lambda a, b: {'hat0': 1 - a, 'hat1': a - b, 'hat2': b})(ss(5.75, 6.3, V[:, 1]), ss(6.6, 7.4, V[:, 1])), wobble=lambda V: .5 * ss(5.9, 7.5, V[:, 1]), contact=0)
MC, W_, H_, D_, T_ = V3(0, 6.20, -.12), 1.72, 1.02, 1.16, .09                                                                    # the microwave: a box with an open window, 1.7 m wide
bx = lambda x0, x1, y0, y1, z0, z1, zn, b=.03: rounded((x1 - x0, y1 - y0, z1 - z0), b).at(tuple(MC + ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))).zoned(zn)                                                        # noqa: E731
w, h, d = W_ / 2, H_ / 2, D_ / 2; px = .34
f.add('micro', merge(bx(-w, w, h - T_, h, -d, d, 'tin'), bx(-w, w, -h, -h + T_, -d, d, 'tin'), bx(-w, -w + T_, -h + .02, h - .02, -d, d, 'tin'), bx(px, w, -h + .02, h - .02, -d, d - .01, 'tin'), bx(-w + .03, px, -h + .03, h - .03, -d + .06, -d + T_ + .05, 'hot'), bx(-w + .02, px + .02, -h + .02, h - .02, -d, -d + .07, 'tin'), bx(-w + .09, px, -h + .08, -h + .115, -d + .05, d - .06, 'hot', .01), bx(-w + .09, px, h - .115, h - .08, -d + .05, d - .06, 'hot', .01), bx(-w + .085, -w + .12, -h + .1, h - .1, -d + .05, d - .06, 'hot', .01), bx(px - .03, px + .005, -h + .1, h - .1, -d + .05, d - .06, 'hot', .01),
                     bx(-w - .02, px + .02, h - .13, h + .02, d - .05, d + .05, 'dark'), bx(-w - .02, px + .02, -h - .02, -h + .13, d - .05, d + .05, 'dark'), bx(-w - .02, -w + .13, -h, h, d - .05, d + .05, 'dark'), bx(px - .12, px + .02, -h, h, d - .05, d + .05, 'dark'), turned([(0, 0), (.13, 0), (.13, .06), (.10, .09), (0, .09)], 12).at(MC + (.60, -.20, d), R=look((0, 0, 1))).zoned('dark'), pipe([MC + (px - .05, -.26, d + .05), MC + (px - .05, -.24, d + .13), MC + (px - .05, .24, d + .13), MC + (px - .05, .26, d + .05)], .03, 6, 6).zoned('brass')), 'tin', 'micro', line=.9, contact=0, dens=1.3)
f.add('dinner', merge(turned([(0, 0), (.20, 0), (.40, .05), (.41, .075), (.24, .035), (0, .03)], 16).zoned('plate'), globe((-.12, .10, .08), (.17, .11, .15), 9, 6).zoned('mash'), pipe([(.04, .10, -.20), (.16, .12, -.06), (.18, .11, .12)], .065, 7, 6).zoned('sausage'), pipe([(-.10, .09, -.24), (.02, .11, -.12), (.03, .10, .05)], .065, 7, 6).zoned('sausage'), *[globe(q, .040, 6, 5).zoned('pea') for q in ((-.24, .07, -.10), (-.17, .07, -.17), (-.27, .07, -.02), (.05, .08, .24), (-.03, .07, .27))]).at((-.22, 5.88, .02)), 'plate', 'dish', line=.7, contact=0)
f.add('strap', merge(ring((0, 5.30, -.14), 1.085, .060, 26, 5, (-3, 0, 0), .7), *[pipe([(s * 1.10, 5.24, .05), (s * 1.02, 5.60, .05), (s * .93, 5.90, .05), (s * .90, 6.40, .05), (s * .86, 6.735, .05), (s * .4, 6.75, .05), (0, 6.75, .05)], .05, 5, 12, flat=.5, up=(0, 0, 1)) for s in (-1, 1)]), 'leather', 'micro', line=.8, contact=0)
f.add('cord', pipe([tuple(CO[0] + (0, 0, .08)), tuple(CO[0]), (-.29, 5.65, -1.22), tuple(CO[1]), (-.38, 4.9, -1.50), tuple(CO[2]), (-.24, 4.05, -1.48), tuple(CO[3])], .042, 6, 18), 'cordz', Chain(['cord0', 'cord1', 'cord2'], tuple(CO[3]), .9), line=.7, contact=.4)
f.add('plug', merge(rounded((.20, .26, .15), .05).at((-.30, 3.55, -1.40)), *[rounded((.035, .16, .045), .01).at((-.30 + s * .055, 3.36, -1.40)).zoned('brass') for s in (-1, 1)]), 'cordz', 'cord2', line=.8)

# ---- ladle and soup
LC = V3(1.86, 4.12, 1.17); LD = V3(.22, .96, .02); LD /= np.linalg.norm(LD); LR = look(tuple(LD))
f.add('ladle', merge(pipe([(0, -.95, 0), (0, -.3, 0), (0, .55, 0), (0, .92, -.02), (0, 1.06, .02)], [.062, .050, .046, .054, .06], 7, 9), ring((0, -1.05, 0), .095, .030, 12, 5, (90, 0, 0)), turned([(0, -.24), (.18, -.21), (.32, -.08), (.36, .08), (.32, .08), (.26, -.05), (0, -.13)], 16).at((0, 1.20, .33), (16, 0, 0)), turned([(0, .0), (.29, .0), (.30, .015), (0, .03)], 14).at((0, 1.215, .335), (16, 0, 0)).zoned('soup')).at(tuple(LC), R=LR), 'copper', 'ladle', line=.9, contact=.5)
Q = Sculpt(res=.07, zone='soup', bone='soup'); rng = np.random.default_rng(12); Q.add(lathe((0, 0, 0), [(0, 1.85), (3.55, 1.85), (3.60, 2.0), (3.0, 2.18), (2.45, 2.40), (2.05, 2.56), (1.5, 2.60), (0, 2.60)], .05)); VG = []
for k in range(15): a = k / 15 * TAU + rng.uniform(-.1, .1); r = rng.uniform(2.05, 2.9); y = np.interp(r, [2., 2.45, 3.0], [2.50, 2.36, 2.14]); Q.add(ball((np.sin(a) * r, y, np.cos(a) * r), rng.uniform(.18, .34)), .03, 'bubble' if k % 2 else 'soup')
Q.disp(lambda P: .05 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 9 + P[:, 1] * 3)); f.sculpt('soup', Q, tris=1250, weights='soup', wobble=.5, contact=0, dens=.55)
veg = [turned([(0, -.05), (.24, -.05), (.24, .05), (0, .05)], 10).at((np.sin(a) * r, y - .24, np.cos(a) * r), (g, a * 57, 14)).zoned('carrot') for a, r, y, g in ((.55, 2.30, 2.83, 24), (-1.0, 2.35, 2.82, 30), (2.6, 2.3, 2.84, 30), (3.9, 2.4, 2.78, 26))] + [globe((np.sin(a) * r, y - .24, np.cos(a) * r), .10, 6, 5).zoned('pea') for a, r, y in ((-.45, 2.2, 2.92), (-.36, 2.38, 2.84), (1.35, 2.3, 2.88), (1.9, 2.4, 2.80), (-2.2, 2.3, 2.86))]
f.add('veg', merge(*veg), 'carrot', 'soup', line=.8, contact=.5)

f.coat('skin', TEAL, shade=NAVY, hi='#d8fff0', rim='#7a6af0', shine=.22, dots=.9, scuff=0, grime=0, ao=.22); f.coat('stump', TEAL, shade=NAVY, hi='#d8fff0', rim='#7a6af0', shine=.22, dots=.9, scuff=0, grime=0, ao=.12); f.coat('lip', '#ff8a78', shade='#c8385e', hi='#ffd8c8', rim='#ffb09a', shine=.2, scuff=0, grime=0, ao=.15, glow=.06); f.coat('maw', '#6a1440', shade='#2a0828', light=0, scuff=0, grime=0, ao=.8); f.coat('beak', '#ffd25a', shade='#e08a2a', hi='#ffffff', rim='#ffe9a0', shine=.4, scuff=0, grime=0, ao=.05, glow=.22); f.coat('lid', '#159a9c', shade=NAVY, hi='#c0fff0', shine=.25, scuff=0, grime=0)
f.coat('brow', '#2a2470', shade='#120c3a', hi='#a090ff', rim='#ff8a6a', shine=.25, scuff=0, grime=0, ao=.4); f.coat('must', '#5a3ad0', shade='#1e1258', hi='#c8b8ff', rim='#ff9a7a', shine=.40, scuff=0, grime=0, ao=.4)
f.coat('cloth', '#fbf7ee', shade='#8a96d0', hi='#ffffff', rim='#ffc89a', shine=.05, scuff=0, grime=.2, ao=.25); f.coat('collar', '#fffaf0', shade='#8a96d0', hi='#ffffff', shine=.05, scuff=0, grime=0, ao=.8); f.coat('cuff', '#fffaf0', shade='#8a96d0', hi='#ffffff', shine=.05, scuff=0, grime=0, ao=.1); f.coat('lining', '#5a4a8a', shade='#2a2050', light=0, scuff=0, grime=0); f.coat('scarf', '#f0364a', shade='#7e1246', hi='#ffc0b8', rim='#ffb060', shine=.12, scuff=0, grime=0, ao=.25)
f.coat('hat', '#fffaf0', shade='#98a4e0', hi='#ffffff', rim='#ffd0a0', shine=.05, dots=.9, scuff=0, grime=0, ao=1.); f.coat('band', '#fffaf0', shade='#98a4e0', hi='#ffffff', rim='#ffd0a0', shine=.05, scuff=0, grime=0, ao=.8); f.coat('brass', '#ffc93a', shade='#b0601e', hi='#fff6c0', shine=.6, scuff=.2, grime=0); f.coat('copper', '#f0824a', shade='#8a2f3a', hi='#ffe0c0', rim='#ffd060', shine=.55, scuff=.2, grime=0)
f.coat('tin', '#ffeac8', shade='#d8909a', hi='#ffffff', shine=.3, scuff=.4, grime=0, ao=0); f.coat('dark', '#3a3560', shade='#1a1438', hi='#9a90d8', shine=.4, scuff=.3, grime=0, ao=0); f.coat('hot', '#ffb02a', shade='#ff6a1a', hi='#fff6b0', glow=1., line=.4, ao=.0, crease=.2, scuff=0, grime=0, light=0); f.coat('plate', '#fff6e0', shade='#e08a4a', hi='#ffffff', glow=.4, scuff=0, grime=0, ao=.2); f.coat('mash', '#ffe9a0', shade='#e0902a', hi='#ffffff', glow=.4, scuff=0, grime=0, ao=.2); f.coat('sausage', '#c8442a', shade='#7a1a2a', hi='#ffc090', glow=.2, shine=.4, scuff=0, grime=0, ao=.2)
f.coat('leather', '#e0304e', shade='#7a1440', hi='#ff9aa8', scuff=.3, grime=0, ao=0); f.coat('cordz', '#4a4480', shade='#1e1840', hi='#b0a8f0', shine=.3, scuff=0, grime=0, ao=0); f.coat('soup', '#ff8a22', shade='#d0401a', hi='#ffd070', glow=.25, shine=.2, light=.5, scuff=0, grime=0, ao=.4); f.coat('bubble', '#ffc65a', shade='#e06a1a', hi='#ffffff', glow=.25, shine=.7, scuff=0, grime=0, ao=.3); f.coat('carrot', '#ff6a1a', shade='#b83a1a', hi='#ffd890', scuff=0, grime=0); f.coat('pea', '#8ee03a', shade='#2a8a3a', hi='#f0ffb0', shine=.4, scuff=0, grime=0)


@f.under
def pattern(t):
    x, y, z = t.P.T; k = t.at('skin') * t.at('head'); n = t.noise(1.9, 2, 4); mz = np.hypot(x / 1.12, (y - 3.55) / .62); t.fill(k * ss(.30, .10, z + .5 * (n - .5)), '#1590b0'); t.fill(k * ss(.61, .63, n) * (z < .55), '#1a6cb0'); t.fill(k * t.edge((mz - .92) * .5) * (z > .3), '#74e0c6'); t.fill(k * ss(5.0, 5.25, y + .25 * (n - .5)), '#3ad0c2')
    for s in (-1, 1): t.dots(k * ss(.30, .10, np.hypot(x - s * 1.02, y - 3.80)) * (z > .5), .55, '#ff8a7a')
    m = t.at('must'); t.fill(m * t.edge(t.N[:, 1] + .62), '#8a6af0'); s = t.at('stump'); t.fill(s * (t.N[:, 1] < -.25), '#ffb8a0'); c = t.at('scarf'); u = np.arctan2(x, z) * 1.2; t.fill(c * ss(.30, .27, np.hypot((u * 4) % 1 - .5, ((y + .125 * np.floor(u * 4 % 2) * 1.) * 4) % 1 - .5)), '#ffe0a0')
    q = t.at('cloth'); t.fill(q * t.edge(np.abs(y - .80) - .07), '#f0364a'); hb = t.at('band'); t.fill(hb * t.edge(np.abs(y - 5.86) - .030), '#f0364a')


def nstar(cv): cv.put(cv.mask(star((0, 0), 20, 47, 5, jitter=0, deg=18)), '#5a2a1a'); cv.put(cv.mask(star((0, 0), 16, 39, 5, jitter=0, deg=18)), '#ffc93a'); cv.put(cv.mask(star((-2, 3), 7, 18, 5, jitter=0, deg=18)), '#fff0a0')         # noqa: E302,E704


def fake(cv): cv.brush([(-2, 40), (-14, 10), (-40, 8), (-18, -10), (-26, -38), (0, -20), (26, -36), (17, -8), (40, 10), (12, 12), (-2, 40)], 5, '#e0362a', taper=(0, 0), smooth=False)     # the ninth is drawn on with ketchup  # noqa: E704


def plaster(cv):
    for d_ in (1, -1):
        with cv.at((0, 0), 1., 40 * d_): cv.shape([(-46, -12), (-49, 0), (-46, 12), (46, 12), (49, 0), (46, -12)], '#ffe0b8', 3.2)
    cv.shape([(-13, -11), (-13, 11), (13, 11), (13, -11)], '#fff6e4', 2.4, smooth=False)


def panel(cv):                                                                                                                  # microwave: a snowflake, waves, a hen that is not one; no numbers
    cv.shape([(-40, 20), (40, 20), (40, 46), (-40, 46)], '#1a2a2a', 3, smooth=False); [cv.brush([(-28 + np.cos(a) * -9, 33 - np.sin(a) * 9), (-28 + np.cos(a) * 9, 33 + np.sin(a) * 9)], 2.4, '#6affc0', taper=(0, 0)) for a in (0, 1.05, 2.1)]; [cv.brush([(-8 + 0, 27 + 6 * i), (6, 31 + 6 * i), (18, 27 + 6 * i), (32, 31 + 6 * i)], 2.6, '#6affc0', taper=(0, 0)) for i in range(3)]
    [cv.shape([(x - 9, y_ - 6), (x + 9, y_ - 6), (x + 9, y_ + 6), (x - 9, y_ + 6)], c, 2.4, smooth=False) for x, y_, c in ((-26, 8, '#ff5a2a'), (0, 8, '#ffc93a'), (26, 8, '#8ee03a'))]


@f.over
def drawings(t):
    t.flush(); L = (t.at('lip', 'maw') > .5); old = t.rgb[L].copy()
    for sd, c1, c2 in ((5, '#12265e', '#7ef0e0'), (11, '#12265e', '#18a0c8')): t.spots(17, .15, c1, on='head', seed=sd); t.spots(17, .080, c2, on='head', seed=sd)
    t.flush(); t.rgb[L] = old
    for s in (-1, 1): t.stroke([(s * .34, 5.72, .62), (s * .62, 5.50, .72), (s * .86, 5.16, .72)], .035, '#f4fffc', on='skin', depth=5); t.stroke([(s * .98, 3.60, 1.10), (s * 1.10, 3.78, 1.02), (s * 1.06, 3.98, .98)], .020, on='skin', depth=6); t.stroke([(s * .30, 4.70, 1.2), (s * .22, 4.52, 1.22), (s * .24, 4.32, 1.20)], .016, '#12265e', on='skin', depth=6)
    t.stroke([(0, 3.02, 1.6), (.05, 2.4, 1.9), (.06, 1.6, 2.1), (.02, .66, 2.)], .020, on='cloth', depth=7, taper=(0, 0)); t.stroke([(-.72, 2.9, 1.5), (-.80, 2.2, 1.8), (-.78, 1.5, 1.9), (-.70, .70, 1.9)], .014, '#f0364a', on='cloth', depth=7, taper=(0, 0)); t.stroke([(.72, 2.9, 1.5), (.80, 2.2, 1.8), (.78, 1.5, 1.9), (.70, .70, 1.9)], .014, '#f0364a', on='cloth', depth=7, taper=(0, 0))
    t.decal((1.18, 2.25, 1.45), (.6, .2, 1), .62, lambda cv: splash(cv, '#ff8a2a', '#ffd070', 3, 24), on='cloth', depth=.5); t.decal((-1.25, 1.55, 1.35), (-.7, .1, 1), .5, lambda cv: splash(cv, '#8a3a2a', '#d0704a', 6, 22), on='cloth', depth=.5); t.decal((-1.05, 2.42, 1.35), (-.6, .25, 1), .52, nstar, on='cloth', depth=.5); [t.stroke([(s * .9, y_, -1.9), (s * .5, y_ - .10, -2.), (0, y_ - .13, -2.)], .016, '#5a68b0', on='cloth', depth=7) for s, y_ in ((1, 2.3), (-1, 1.9), (1, 1.4))]; t.stroke([(0, 2.9, -1.6), (.03, 1.8, -2.), (0, .9, -2.)], .016, '#8a96d0', on='cloth', depth=7, taper=(0, 0))
    for i, a in enumerate((-64, -38, -13, 13, 38, 64, 102, -102)): t.decal(tuple(rot((0, a, 0)) @ V3(0, 0, 1.36) + (0, 5.42 + .15 * (abs(a) < 20) + .06 * (20 < abs(a) < 50) + .04 * np.sin(i * 2.6), -.10)), tuple(rot((0, a, 0)) @ V3(0, 0, 1)), (.44 if abs(a) < 20 else .56), nstar, up=tuple(rot((0, 0, 9 * np.sin(i * 4.1))) @ V3(0, 1, 0)), on='band', depth=.5)
    t.decal((.52, 6.45, 1.55), (.3, 0, 1), .72, fake, on='hat', depth=.6); t.decal((-.86, 6.95, 1.2), (-.6, .1, 1), .60, lambda cv: splash(cv, '#ff8a2a', '#ffd070', 8, 24), on='hat', depth=.6)
    for s in (-1, 0, 1): t.stroke([(s * .55, 6.05, 1.6), (s * .60, 6.35, 1.8), (s * .52, 6.70, 1.9)], .016, '#5a68b0', on='hat', depth=7) if s else None
    for a in AZ: t.decal(tuple(rot((0, a, 0)) @ V3(0, .40, 2.40)), tuple(rot((0, a, 0)) @ V3(0, .05, 1)), .52, plaster, on='stump', depth=.4)
    t.decal(tuple(MC + (.60, .18, d)), (0, 0, 1), .46, panel, on='tin', depth=.08); t.stroke([MC + (.60, -.20, d + .1), MC + (.66, -.11, d + .1)], .016, '#ffc93a', on='dark', depth=3, taper=(0, 0)); t.spots(18, .05, '#c08a5a', on='tin', seed=4); t.spots(34, .05, '#fff0a0', on='soup', seed=2)


# ---------------------------------------------------------------------------------------------------- moves
HATS = [(['hat1', 'hat2'], 1.6, .22, 1.), (['kerch'], 2.2, .25, .8), (['cord0', 'cord1', 'cord2'], 1.3, .20, 1.), (['mu2L', 'mu3L'], 2.4, .28, .7), (['mu2R', 'mu3R'], 2.4, .28, .6)]; CALM = [(b, hz * 1.6, .85, g * .5) for b, hz, _, g in HATS]


def secret(p, k):
    """k = 1: the microwave is packed small, so that it cannot poke through the swinging hat; only the plug hangs out."""
    s = 1 - .55 * k; p.size('micro', s); p.size('cord0', 1 / s); p.move('cord0', -.33 * k, .20 * k, -.73 * k); return p


def bare(p, on=1.):
    """Act 3: the hat and the soup are gone."""
    if on: p.move('hat0', y=-1.0); p.size('hat0', .01); p.move('soup', y=-1.4); p.size('soup', .01)
    else: secret(p, 1.)
    return p


def must(p, lift=(0, 0, 0, 0), fwd=(0, 0, 0, 0), S_='LR', flip=1.):
    """Mustache arms: lift + = up, fwd + = to the front, degrees for the four joints."""
    for n in S_:
        s = -1 if n == 'L' else 1
        for k in range(4): p.rot('mu%d%s' % (k, n), 0, -s * fwd[k], s * lift[k] * flip)
    return p


def lids(p, a, b=0., r=None): p.rot('lidL', a); p.rot('lidR', a if r is None else r); p.rot('lowL', -b); p.rot('lowR', -b); return p


def brow(p, y=0., tilt=0., r=None):
    """y up in m, tilt + = angry (inner ends down)."""
    for n, s in (('L', -1), ('R', 1)): v = y if (r is None or n == 'L') else r; p.move('brow' + n, y=v); p.rot('brow' + n, 0, 0, s * tilt)
    return p


def gaze(p, yaw, pitch=0.): [p.rot('eye' + n, pitch, yaw) for n in 'LR']; return p


def cheeks(p, k): [p.size('cheek' + n, 1 + .55 * k, 1 + .55 * k, 1 + .60 * k) for n in 'LR']; [p.move('cheek' + n, x=s * .16 * k, z=.10 * k) for n, s in (('L', -1), ('R', 1))]; return p


def dish(p, deg): p.rot('dish', 0, deg); return p


def boil(p, u, n=2, k=1.): p.size('soup', 1 + .012 * k * wave(u, n), 1 + .10 * k * wave(u, n, .3), 1 + .012 * k * wave(u, n, .5)); return p


def feet(p, d):
    for i, q in d.items(): p.move('st%d' % i, *q)
    return p


def idle(p, t, u, bald=0):
    b = wave(u, 1); bare(p, bald); p.squash('body', 1 + .014 * b); p.rot('chest', 1.5 * b, 0, 2.2 * wave(u, 1, .2)); lk = key(u, (0, 0), (.12, 18, 'ease'), (.36, 18), (.50, -18, 'ease'), (.74, -18), (.90, 0, 'ease'), (1, 0)); p.rot('head', -4 + 2 * wave(u, 2, .1) + (6 if bald else 0), lk * .5, 3 * wave(u, 1, .3)); gaze(p, lk * .7); p.rot('jaw', 2 + 2 * wave(u, 2)); lids(p, 70 * (bump(u, .42, .47) + bump(u, .93, .98)) + (-6 if bald else 8), 0); brow(p, .05 * bump(u, .1, .4), 14 if bald else -4, .16 * bump(u, .1, .4)); boil(p, u)
    must(p, (5 * b, 5 * wave(u, 1, .1), 7 * wave(u, 1, .2), 12 * wave(u, 2, .2)), (4 * b, 0, 0, 0), 'L'); st = u * TAU; must(p, (4 * b, 4 * wave(u, 1, .1), 5 * wave(u, 1, .2), 0), (4 * b, 0, 0, 0), 'R'); p.rot('ladle', 5 * np.sin(st * 2), 0, 5 * np.cos(st * 2)); dish(p, 360 * u)
    if bald: feet(p, {i: (0, .10 * bump((u * 2 + i * .125 * 3) % 1, 0, .22), 0) for i in range(8)})


f.clip('idle', 3.2, loop=True, fn=idle, follow=HATS); f.clip('bald_idle', 2.0, loop=True, fn=lambda p, t, u: idle(p, t, u, 1), follow=HATS)


def trot(p, t, u, lean=0., n=2):
    """On eight stumps, four and four."""
    for i in range(8): ph = (u + (.5 if i % 2 else 0)) % 1; p.move('st%d' % i, y=.34 * max(np.sin(ph * TAU), 0), z=.30 * np.cos(ph * TAU)); p.rot('st%d' % i, 18 * np.sin(ph * TAU))
    p.move('body', y=.12 + .10 * abs(np.sin(u * TAU))); p.rot('body', lean, 0, 5 * wave(u))


def move(p, t, u): bare(p); trot(p, t, u, 4); p.rot('chest', 3, 0, -4 * wave(u)); p.rot('head', -4 + 3 * wave(u, 2), 0, -3 * wave(u, 1, .1)); brow(p, 0, 16); lids(p, 2); p.rot('jaw', 6 + 5 * wave(u, 2)); must(p, (8 * wave(u, 2), 8 * wave(u, 2, .1), 10 * wave(u, 2, .2), 0), (-10, 0, 0, 0)); dish(p, 360 * u)      # noqa: E302,E704


for c in ('move', 'bald_move'): f.clip(c, .80, loop=True, fn=move, events=[(.20, 'step'), (.60, 'step')], follow=HATS)


def spawn(p, t, u):                                                                                                              # the hat first, like a floating island; then him
    y = key(t, (0, -6.4), (.35, -3.6, 'out'), (.60, -3.7), (.98, .35, 'out'), (1.18, 0)); p.move('all', y=y); bare(p, 0); k = bump(t, .60, 1.1); p.squash('chest', 1 + .10 * k); p.rot('head', -14 * k); must(p, (24 * k, 4 * k, -14 * k, 0)); lids(p, key(t, (.6, 60), (.95, -14), (1.2, 8))); brow(p, .12 * k); p.rot('jaw', 24 * k); q = bump(t, .1, .5) + 1.4 * bump(t, .6, 1.1); p.size('soup', 1 + .05 * q, 1 + .5 * q, 1 + .05 * q)


f.clip('spawn', 1.2, fn=spawn, events=[(.10, 'open'), (.66, 'whoosh')], follow=HATS, floor=None)


def hurt(p, t, u): k = hit(u); bare(p, 0); p.rot('chest', -5 * k); p.rot('head', -9 * k, 5 * k); lids(p, 44 * k, 14 * k); brow(p, -.05 * k, 14 * k); p.rot('jaw', 14 * k); must(p, (14 * k, 6 * k, -8 * k, 14 * k)); dish(p, 0)                                                                    # noqa: E302,E704


f.clip('hurt', .30, fn=hurt)


def limp(p, u, a=1., bald=1):
    """Hangs over forward so that the bald top comes down to the people; tongue-tied, mustache on the floor."""
    w = wave(u); bare(p, bald) if bald is not None else None; p.move('body', y=-.42 * a + .02 * wave(u, 2)); p.squash('body', 1 - .16 * a); p.rot('body', 12 * a); p.rot('chest', 20 * a + 1.5 * wave(u, 2), 0, 3 * w); p.move('chest', y=-.22 * a, z=.20 * a); p.rot('head', -8 * a, 0, 7 * w); p.move('head', y=-.22 * a, z=.15 * a); p.rot('jaw', 20 * a + 4 * wave(u, 2)); must(p, (-34 * a, -20 * a, -14 * a, -10 * a + 6 * w), (10 * a, 6 * a, 0, 0)); p.rot('ladle', 0, 0, -70 * a)
    feet(p, {i: (np.sin(np.radians(q)) * .34 * a, 0, np.cos(np.radians(q)) * .34 * a) for i, q in enumerate(AZ)}); return p


def stun(p, t, u): limp(p, u); lids(p, 6 + 6 * wave(u, 2), 0, 24 + 6 * wave(u, 2)); brow(p, .10, -20); a = u * TAU; p.rot('eyeL', 16 * np.sin(a), 20 * np.cos(a)); p.rot('eyeR', 16 * np.sin(-a), 20 * np.cos(a)); dish(p, 720 * u)                                                      # noqa: E302,E704


for c in ('stun', 'bald_stun'): f.clip(c, 1.8, loop=True, fn=stun, follow=HATS)


def taunt(p, t, u, bald=0):                                                                                                      # chef's kiss with the left end of the mustache
    a = key(t, (0, 0), (.35, 1, 'ease'), (.62, 1), (.78, 0, 'out')); b = key(t, (.62, 0), (.80, 1, 'back'), (1.15, 1), (1.5, 0, 'ease')); bare(p, bald); p.rot('chest', 3 * a - 6 * b); p.rot('head', 4 * a - 13 * b, 5 * a, 5 * a - 4 * b); lids(p, 62 * a + 20 * b, 10 * a); brow(p, .14 * a + .05 * b, -10 * a); p.rot('jaw', 4 * a + 18 * b); must(p, (-6 * a + 26 * b, -8 * a + 34 * b, 26 * a + 26 * b, 40 * a - 60 * b), (14 * a + 16 * b, 56 * a - 6 * b, 80 * a - 8 * b, 40 * a), 'L'); must(p, (8 * b, 10 * b, 10 * b, 0), (0, 0, 0, 0), 'R'); boil(p, u) if not bald else None; dish(p, 360 * u)


f.clip('taunt', 1.5, fn=taunt, follow=HATS)


def laugh(p, t, u):                                                                                                              # with the belly, at you
    a = key(t, (0, 0), (.25, 1, 'back'), (1.55, 1), (1.9, 0, 'ease')); h_ = abs(np.sin(t * TAU * 2.6)) * a; bare(p, 0); p.rot('chest', -9 * a + 5 * h_); p.move('chest', y=.10 * h_); p.squash('body', 1 + .06 * h_); p.rot('head', -16 * a + 7 * h_, 0, 5 * a * np.sin(t * 5)); p.rot('jaw', 32 * a - 14 * h_); p.move('head', y=.26 * a, z=.10 * a); cheeks(p, .35 * a); lids(p, 48 * a, 26 * a); brow(p, .16 * a, -8 * a); must(p, (16 * a + 9 * h_, 2 * a + 8 * h_, -16 * a, -10 * a + 16 * h_)); p.size('soup', 1 + .02 * h_, 1 + .3 * h_, 1 + .02 * h_); dish(p, 360 * u)


f.clip('laugh', 1.9, fn=laugh, events=dict(step=.35), follow=HATS)


# spit: cheeks like balloons, then the whole beak
def fill(p, k, s=0.): K = max(k, 0); p.squash('chest', 1 + .05 * K); p.rot('chest', -9 * k); p.rot('head', -11 * k, 0, 1.4 * s); cheeks(p, 1.35 * k + .05 * s); p.rot('jaw', -3 * K); lids(p, -10 * K, -8 * K); brow(p, .18 * K, -10 * K); must(p, (26 * k + 2 * s, 4 * k, -22 * k, -26 * k), (-12 * k, -10 * k, 0, 0)); p.move('kerch', z=.05 * K); return p


def tell_spit(p, t, u, bald=0): bare(p, bald); fill(p, key(t, (0, 0), (.12, -.14), (.50, 1, 'back'), (.80, 1)), tremble(t, .46, .56, .80)); boil(p, 0, 1, 0); dish(p, 180 * u)


def do_spit(p, t, u, bald=0):
    k = key(t, (0, 1), (.09, 1.08, 'in'), (.15, 0, 'in')); c = key(t, (.07, 0), (.14, 1, 'in'), (.32, 1), (.85, 0, 'ease')); r = np.exp(-max(t - .12, 0) * 7) * np.sin(max(t - .12, 0) * 42); bare(p, bald); fill(p, k); p.rot('chest', 7 * c + 2 * r); p.move('chest', z=.22 * c); p.rot('head', -15 * c); p.rot('jaw', 40 * c); lids(p, 34 * c, 24 * c); brow(p, -.04 * c, 20 * c); cheeks(p, -.25 * c); must(p, (34 * c + 6 * r, 6 * c + 12 * r, -12 * c + 18 * r, -30 * c + 20 * r), (8 * c, -14 * c, -22 * c, 0)); p.move('head', y=.36 * c, z=.20 * c); p.rot('ladle', 0, 0, -20 * c); dish(p, 180 + 180 * u)


# throw: the ladle goes down into the soup, comes up full, over the head it goes
def scoop(p, k, s=0.): K = max(k, 0); p.rot('chest', -8 * k, 16 * k); p.rot('head', -4 * k, -10 * k, 2 * s); lids(p, 4 * K); brow(p, .10 * K, 10 * K); p.rot('jaw', 12 * K); must(p, (32 * k + 2 * s, 8 * k, -18 * k, -20 * k), (4 * k, 0, 0, 0), 'R'); must(p, (-10 * k, -8 * k, 10 * k, 20 * k), (20 * k, 14 * k, 0, 0), 'L'); p.rot('ladle', -20 * k, 0, -34 * k); p.size('ladle', 1 + .45 * K); return p


def tell_throw(p, t, u, bald=0): g = bump(t, .02, .42); k = key(t, (.22, 0), (.62, 1, 'back'), (1.0, 1)); s = tremble(t, .60, .72, 1.0, 8); bare(p, bald); must(p, (-26 * g, -40 * g, -30 * g, 0), (8 * g, 0, 0, 0), 'R'); p.rot('ladle', 60 * g, 0, -110 * g); p.rot('chest', 6 * g, 0, -5 * g); scoop(p, k, s); dish(p, 180 * u)


def do_throw(p, t, u, bald=0):
    k = key(t, (0, 1), (.04, 1.05), (.19, 0, 'in')); c = key(t, (.06, 0), (.20, 1, 'in'), (.36, 1), (.95, 0, 'ease')); bare(p, bald); scoop(p, k); p.rot('chest', 13 * c, -14 * c); p.rot('head', 2 * c, 8 * c); p.rot('jaw', 24 * c); brow(p, .05 * c, 16 * c); must(p, (30 * c, 16 * c, -10 * c, -20 * c), (44 * c, 40 * c, 30 * c, 0), 'R'); must(p, (14 * c, 20 * c, 20 * c, 0), (-10 * c, 0, 0, 0), 'L'); p.rot('ladle', 72 * c, 0, -20 * c); p.size('ladle', 1 + .45 * c); dish(p, 180 + 180 * u)


for pre, bald in (('', 0), ('bald_', 1)):
    f.clip(pre + 'tell_spit', .80, fn=lambda p, t, u, bald=bald: tell_spit(p, t, u, bald), follow=CALM); f.clip(pre + 'do_spit', .90, fn=lambda p, t, u, bald=bald: do_spit(p, t, u, bald), events=[(.12, 'fire')], follow=HATS)
    f.clip(pre + 'tell_throw', 1.0, fn=lambda p, t, u, bald=bald: tell_throw(p, t, u, bald), follow=CALM); f.clip(pre + 'do_throw', 1.0, fn=lambda p, t, u, bald=bald: do_throw(p, t, u, bald), events=[(.18, 'fire')], follow=HATS)


# rush: rears up, digs in, goes
def rear(p, k, s=0.): K = max(k, 0); p.move('body', y=.34 * K, z=-.42 * k); p.rot('body', -15 * k); p.rot('chest', -9 * k); p.rot('head', 16 * k, 0, 2 * s); lids(p, 14 * K); brow(p, -.08 * K, 24 * K); p.rot('jaw', 28 * K); must(p, (28 * k, 6 * k, -16 * k, -10 * k), (-14 * k, -18 * k, -10 * k, 0)); p.rot('ladle', -30 * k); p.size('micro', 1 + .10 * K); return p


def charge(p, t, u, a=1.):
    p.move('body', y=.12 * a + (.10 * abs(np.sin(u * TAU)) if a == 1 else 0)); p.rot('body', 15 * a, 0, 5 * wave(u) * a); w, w1, w2 = wave(u, 2), wave(u, 2, .15), wave(u, 2, .3); p.rot('chest', (11 + 4 * w) * a); p.rot('head', (-10 + 5 * w1) * a); lids(p, -8 * a); brow(p, -.08 * a, 26 * a); p.rot('jaw', (34 + 8 * w) * a); must(p, ((18 + 8 * w) * a, (14 + 10 * w1) * a, 10 * w2 * a, 0), (-34 * a, -30 * a, -22 * a, 0)); p.rot('ladle', (-20 + 20 * wave(u)) * a)


def tell_rush(p, t, u):
    k = key(t, (0, 0), (.12, -.12), (.42, 1, 'back'), (.72, 1), (.86, 0, 'in')); s = tremble(t, .40, .50, .76, 9); e = key(t, (.72, 0), (.86, 1, 'in'), (1.0, 1)); bare(p); rear(p, k, s); dish(p, 720 * u); charge(p, 0., 0., e)
    for i, a in enumerate(AZ): front = np.cos(np.radians(a)) > 0; dig = (np.sin(t * TAU * 3.2 + i) * ramp(t, .34, .45) * (1 - ramp(t, .66, .76))); p.move('st%d' % i, y=(.55 * max(k, 0) + .12 * dig if front else 0), z=(.10 * k + .16 * dig if front else -.14 * k) + .30 * e * (1 if i % 2 == 0 else -1))


f.clip('tell_rush', 1.0, fn=tell_rush, follow=CALM)


def do_rush(p, t, u):                                                                                                            # four and four, as fast as stumps go
    bare(p); charge(p, t, u); dish(p, 360 * u)
    for i in range(8): ph = (u + (.5 if i % 2 else 0)) % 1; p.move('st%d' % i, y=.34 * max(np.sin(ph * TAU), 0), z=.30 * np.cos(ph * TAU)); p.rot('st%d' % i, 18 * np.sin(ph * TAU))


f.clip('do_rush', .50, loop=True, fn=do_rush, events=[(.05, 'strike'), (.12, 'step'), (.37, 'step')], follow=CALM)


def hurtbig(p, t, u, bald=0):                                                                                                    # comes down with all his weight, then the pain arrives
    q = np.exp(-t * 5.5) * np.cos(t * 17); a = key(t, (0, 0), (.10, 1), (.55, .7), (1.1, .8), (1.6, 0, 'ease')); r = np.sin(t * 26) * np.exp(-t * 2.2); bare(p, bald); p.squash('body', 1 - .24 * q); p.squash('chest', 1 - .12 * q); p.move('chest', y=-.30 * max(q, 0)); p.rot('chest', 10 * a, 0, 5 * r); p.rot('head', -14 * a + 4 * r, 12 * np.sin(t * 9) * a, 8 * r); p.rot('jaw', 40 * a); lids(p, 60 * a * bump(t, -.2, .6) + 20 * a, 30 * a); brow(p, .10 * a, -22 * a); must(p, (-30 * a + 10 * r, -20 * a + 14 * r, 20 * r, 24 * r), (0, 0, 0, 0)); p.rot('ladle', 30 * r, 0, -30 * a); dish(p, 360 * u)
    feet(p, {i: (np.sin(np.radians(g)) * .25 * a, 0, np.cos(np.radians(g)) * .25 * a) for i, g in enumerate(AZ)}); p.size('soup', 1 + .06 * a, 1 + .7 * bump(t, 0, .5), 1 + .06 * a) if not bald else None


f.clip('hurtbig', 1.6, fn=hurtbig, events=[(.02, 'land')], follow=[(b, h * 1.3, .5, g * .35) for b, h, _, g in HATS[:1]] + HATS[1:]); f.clip('bald_hurtbig', 1.6, fn=lambda p, t, u: hurtbig(p, t, u, 1), events=[(.02, 'land')], follow=HATS)


def duckunder(p, t, u):                                                                                                          # down he goes; the hat floats, circles like a fin, comes up under full steam
    y = key(t, (0, 0), (.16, .25, 'out'), (.60, -5.2, 'in'), (1.75, -5.2), (2.15, .45, 'out'), (2.45, 0, 'ease')); fl = key(t, (.40, 0), (.62, 1), (1.70, 1), (1.95, 0)); p.move('all', y=y); a = key(t, (.55, 0), (1.72, 360, 'ease')); bare(p, 0); must(p, tuple(x * bump(t, 0, .6) for x in (34, 14, 0, -10))); lids(p, 70 * bump(t, .05, .6)); k = bump(t, 1.75, 2.4); p.rot('head', -16 * k); p.rot('jaw', 36 * k); brow(p, 0, 22 * bump(t, 1.7, 2.45)); q = 1.3 * bump(t, .25, .75) + 1.8 * bump(t, 1.72, 2.2); p.size('soup', 1 + .05 * q, 1 + .5 * q + .06 * np.sin(t * 20) * fl, 1 + .05 * q)
    if fl > 0: G_, T = p.world(); i = p.sk.i('hat0'); w_ = V3(np.sin(np.radians(a)) * 1.5, 2.55 + .10 * np.sin(t * 9), np.cos(np.radians(a)) * 1.5 - 1.6); put(p, 'hat0', lerp(T[i], w_, fl), (10 * np.sin(t * 7) * fl, a * 0, 10 * np.cos(t * 6) * fl))


f.clip('duckunder', 2.45, fn=duckunder, events=[(.45, 'splash'), (1.80, 'whoosh')], follow=HATS[1:], floor=None)


def hatoff(p, t, u):                                                                                                             # steam lifts the hat; ping; he would rather nobody had seen that
    a = key(t, (0, 0), (.45, 1, 'ease'), (.80, 1), (.92, 0)); sh = np.sin(t * TAU * 8) * ramp(t, .15, .7) * (t < .85); e = key(t, (.84, 0), (1.05, 1, 'out'), (1.62, 1), (1.95, 0, 'ease')); an = ramp(t, 1.70, 2.05); p.squash('chest', 1 + .06 * a); cheeks(p, .8 * a); p.rot('head', 8 * a - 12 * e, 3 * sh, 2 * sh); lids(p, 40 * a - 22 * e - 6 * an, 20 * a - 10 * e); brow(p, -.04 * a + .30 * e, 18 * a - 24 * e + 14 * an); gaze(p, 0, -34 * e); p.rot('jaw', 24 * e + 2 * an); must(p, (24 * a - 30 * e, 6 * a - 26 * e, -14 * a, 0)); dish(p, 720 * u); secret(p, 1 - key(t, (.80, 0), (.96, 1, 'back')))
    G_, T = p.world(); i = p.sk.i('hat0'); z = t - .84
    if z > 0: k = min(z / .9, 1); put(p, 'hat0', T[i] + (2.6 * k, 7.5 * np.sin(min(k * 1.25, 1) * np.pi * .5) , -4.5 * k), (-320 * k, 0, -200 * k)); p.size('hat0', max(1 - ramp(z, .55, .9), .01))
    else: p.move('hat0', y=.10 * a + .03 * sh); p.rot('hat0', 0, 0, 5 * sh)
    if z > .95: p.c[i, :6] = 0; p.D.pop(i, None) if isinstance(p.D, dict) else p.D.__setitem__(i, np.eye(3)); p.move('hat0', y=-1.0)
    g = ramp(t, 1.5, 2.05); p.move('soup', y=-1.4 * g); p.size('soup', max(1 - g, .01))


f.clip('hatoff', 2.1, fn=hatoff, events=[(.84, 'pop'), (1.12, 'ding')], follow=HATS[1:], floor=None)


def out(p, t, u):                                                                                                                # over the rim; the game carries him
    a = key(t, (0, 0), (.10, -.6, 'out'), (.30, 1, 'out'), (.85, .8), (1.05, 0)); g = key(t, (.10, 0), (.30, 1), (.80, 1), (1.08, 0)); bare(p); p.squash('body', 1 + .16 * a); p.squash('chest', 1 + .08 * a); p.rot('body', 14 * a * (t < .7)); p.rot('head', -12 * g); p.rot('jaw', 34 * g); lids(p, -14 * g); brow(p, .10 * g, 20 * g); must(p, (30 * g, 8 * g, -14 * g, 0)); dish(p, 540 * u)
    feet(p, {i: (-np.sin(np.radians(q)) * .35 * g, -.30 * g + .06 * np.sin(t * 30 + i) * g, -np.cos(np.radians(q)) * .35 * g) for i, q in enumerate(AZ)})


f.clip('out', 1.1, fn=out, events=[(.12, 'step'), (1.05, 'land')], follow=HATS, floor=None)


def die(p, t, u):                                                                                                                # ping. The dinner is ready, he is done. Swells, lets go of everything, and the hat comes back down on top
    a = ramp(t, 0, .7); s = bump(t, .5, 1.25); w = np.sin(t * TAU * 9) * ramp(t, .2, .7) * (t < .95); b = key(t, (.95, 0), (1.45, 1, 'in'), (3.0, 1)); bare(p); limp(p, 0., a * (1 - ramp(t, .5, .8)), None); p.size('body', 1 + .22 * s + .50 * b, 1 + .10 * s - .72 * b, 1 + .22 * s + .50 * b); p.size('chest', 1 - .10 * b, 1 - .20 * b, 1 - .10 * b); p.move('chest', y=-.75 * b); p.size('head', 1 + .10 * s, 1 + .10 * s + 1.0 * b, 1 + .10 * s); p.move('head', y=-.35 * b + .04 * w); p.rot('head', -20 * s + 6 * b, 0, 3 * w + 5 * b); cheeks(p, 1.2 * s); p.rot('jaw', 30 * s + 26 * b)
    p.move('body', y=-.40 * b); lids(p, -16 * s + 84 * ramp(t, 1.5, 1.8), 0); brow(p, .2 * s, -20 * a); gaze(p, 0, -20 * s); must(p, (26 * s + 8 * b, 4 * s + 6 * b, -20 * s, -20 * s), (0, 0, 0, 0)); p.rot('ladle', 0, 0, -80 * b); dish(p, key(t, (0, 0), (.95, 1080, 'in'), (1.4, 1100))); q = _hs(p, p.sk.i('head')); p.size('micro', *(q * (1 + .16 * s + .05 * w)))
    feet(p, {i: (np.sin(np.radians(q)) * .9 * b, -.10 * b, np.cos(np.radians(q)) * .9 * b) for i, q in enumerate(AZ)}); k = ramp(t, 1.35, 1.45)
    if k > 0: i = p.sk.i('hat0'); p.c[i, :6] = 0; p.c[i, 6:] = 1; h_ = key(t, (1.35, 9.), (2.05, 2.75, 'in'), (2.20, 3.10, 'out'), (2.36, 2.75, 'in'), (3.0, 2.75)); G_, T = p.world(); j = p.sk.i('head'); hm = T[p.sk.i('micro')]; h_ = h_ - 2.75 + hm[1] - .42; q = _hs(p, j); p.size('hat0', q[0], q[1] * (1 - .16 * bump(t, 2.03, 2.25)), q[2]); put(p, 'hat0', (hm[0] + .05, h_, hm[2] + .05), (4, 0, key(t, (1.35, -60), (2.05, -8), (2.2, -14), (2.4, -10))))


def _hs(p, j): A, T = p.world(); return 1 / np.linalg.norm(A[j], axis=0)                                                          # what undoes the size of a parent


f.clip('die', 2.8, fn=die, events=dict(ding=.02, boom=.95, land=1.45, hat=2.05), follow=HATS[1:], floor=None)

f.hit('head', 'sphere', 1.42, (0, .92, .05)); f.hit('head', 'box', (2.30, .95, .60), (0, 1.26, 1.15), 'weak'); f.hit('micro', 'box', (1.85, 1.20, 1.35), (0, .46, .02), 'weak', 'open'); f.hit('hat1', 'sphere', 1.85, (0, .72, -.04), 'soft'); f.hit('body', 'capsule', (1.80, 3.60), (0, .72, .05)); f.hit('all', 'box', (4.4, .95, 4.4), (0, .48, 0)); f.hit('mu3L', 'sphere', .50, (.10, .35, .06), 'soft'); f.hit('mu3R', 'sphere', .50, (-.10, .35, .06), 'soft')
f.point('mouth', 'head', (0, 3.50, 1.75), model=True); f.point('hat', 'hat2', (0, 7.9, -.2), model=True); f.point('micro', 'micro', (0, 6.2, .6), model=True); f.point('ladle', 'ladle', tuple(LC + LR @ V3(0, 1.3, .33)), model=True)

if __name__ == '__main__': f.main()
