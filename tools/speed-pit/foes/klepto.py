"""KLEPTO: a magpie that never paid for anything. Mask, watch cap with the price tag still on, striped jersey (its own belly), a collar of other people's wristwatches. Knows exactly what time it is and that somebody is behind it.
Guilty eyes, always checks over its shoulder. Grabs with its feet, then cannot help showing you what it took. Hit: the head under the pink cap."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
import numpy as np

f = Foe('klepto', 'KLEPTO', 'Has your time. And your gun.', floor=1, size=.7, radius=.26, height=.74, tex=1024, pen=.0044, accent='#ffd23f', stats=dict(hp=60, speed=5.5), stride=1.6, aim='body', aimLimit=(50, 30), outline=.75, pitch=6, ground=False)
f.bone('root', None, (0, .36, 0)); f.bone('body', 'root', (0, .36, 0)); f.bone('head', 'body', (0, .485, .015)); f.bone('jaw', 'head', (0, .515, .10)); f.bone('cap', 'head', (0, .655, -.01)); f.bone('collar', 'body', (0, .455, .01)); f.bone('fob', 'collar', (0, .425, .135))
f.bone('maskA', 'head', (-.03, .59, -.11)); f.bone('maskB', 'head', (.03, .59, -.11)); f.bone('tail', 'body', (0, .26, -.095)); f.bone('tail1', 'tail', (0, .155, -.20)); f.bone('claws', 'body', (0, .24, .015))
for s, q in ((-1, 'L'), (1, 'R')): f.bone('leg' + q, 'claws', (s * .055, .19, .015)); f.bone('foot' + q, 'leg' + q, (s * .060, .075, .030)); f.bone('wing' + q, 'body', (s * .095, .425, -.03)); f.bone('elbow' + q, 'wing' + q, (s * .255, .480, -.040)); f.bone('hand' + q, 'elbow' + q, (s * .385, .455, -.040))

# ---- body: an egg with a big head; the beak is part of it, so that it can grin
S = Sculpt(res=.0062, zone='plume', bone='body')
S.add(ell((0, .345, 0), (.128, .150, .120), (10, 0, 0))).add(ell((0, .330, .035), (.112, .128, .100)), .03, 'belly').add(ell((0, .285, -.075), (.075, .070, .070), (30, 0, 0)), .05)
S.pair(ell((-.056, .215, .018), (.046, .055, .048)), .025, 'plume', 'body')
S.add(ell((0, .560, .010), (.132, .118, .122)), .035, 'plume', 'head').pair(ell((-.075, .530, .055), (.058, .052, .055)), .03, 'plume', 'head')
S.add(cone((0, .548, .110), (0, .532, .235), .050, .022), .016, 'beak', 'head').add(cone((0, .534, .235), (0, .500, .285), .022, .007), .02, 'beak', 'head')
S.add(cone((0, .492, .090), (0, .486, .205), .040, .013), .012, 'beak', 'jaw')
S.cut(extrude((0, 0, 0), [(.075, .522), (.150, .512), (.255, .515), (.255, .503), (.150, .502), (.075, .514)], .09, .001).at(R=np.array([[0, 0, 1.], [0, 1, 0], [1, 0, 0]])), .004, 'mouth', 'jaw')
S.disp(lambda P: .0035 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 13 + P[:, 1] * 60) * ss(.05, -.02, P[:, 2]) * ss(.0, .06, np.abs(P[:, 0])) * (P[:, 1] < .62))
f.sculpt('body', S, tris=1450, weights=Soft(.035), wobble=.10, maxedge=.075)
f.add('tooth', turned([(0, .004), (.0095, .002), (.0085, -.012), (.0055, -.016), (0, -.016)], 6).at((-.022, .512, .190), deg=(8, 0, -10)), 'gold', 'head', line=.6, contact=.3); f.add('tongue', pipe([(0, .502, .10), (0, .505, .15), (0, .503, .185)], [.018, .016, .007], 6, 4, flat=.4, up=(1, 0, 0)), 'tongue', 'jaw', line=.5, contact=.4)
f.eye('eyeL', (-.060, .590, .104), .063, 'head', deg=(-2, -12, 0), iris='#ffc21f', pupil=.27, irisr=.50, lid='#7a6cf0', lidopen=40, lidtilt=20, glow=.45, n=12)
for q in 'LR': f.get('eye' + q).contact = 0

# the watch cap: knitted, rolled brim, the price tag still on. Pink = hit me
C = Sculpt(res=.0068, zone='cap', bone='cap')
C.add(ell((0, .672, -.026), (.112, .080, .104), (-12, 0, 0))).add(ell((.012, .728, -.070), (.055, .040, .060), (-30, 0, 0)), .03).cut(box((0, .60, 0), (.3, .056, .3), 0, (-12, 0, 0)), .008).add(torus((0, .666, -.020), .103, .020, (-12, 0, 0), sq=.75), .006, 'brim')
f.sculpt('capS', C, tris=360, weights=lambda V: dict(cap=ss(.66, .70, V[:, 1]), head=1 - ss(.66, .70, V[:, 1])), wobble=lambda V: .6 * ss(.68, .76, V[:, 1]), line=.9)


f.bone('tag', 'cap', (.105, .672, .02)); f.add('tagS', pipe([(.108, .674, .010), (.128, .662, .018), (.140, .640, .020)], .0028, 4, 3, cap='flat'), 'brim', 'tag', line=.4, contact=0); f.add('tagP', plate([(-.016, 0), (-.026, -.012), (-.026, -.070), (.026, -.070), (.026, -.012), (.016, 0)], .006, .0016).at((.143, .642, .020), deg=(0, 62, 12)), 'tag', 'tag', line=.8, contact=0)


# ---- wings: they stand in the picture plane, so that they read from the front; the flight feathers are fingers
def feather(a, deg, L, w, z=0., yaw=0.):                                                                                          # from a, pointing at deg (0 = outward left, 90 = down)
    o = [(-.32, 0), (-.62, .22), (-.86, .50), (-.88, .76), (-.62, .93), (0, 1.0), (.55, .92), (.80, .74), (.74, .48), (.42, .20), (.30, 0)]; m = plate([(x * w, y * L) for x, y in o], .009, .0028); c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); ax = np.array([-c, -s, 0]); R = np.stack([np.array([-s, c, 0]), ax, np.cross(np.array([-s, c, 0]), ax)], 1); return m.at((a[0], a[1], a[2] + z), R=R @ rot((yaw, 0, 0)))


PR = [((-.392, .468, -.038), 4, .235, .030), ((-.390, .455, -.040), 24, .240, .032), ((-.378, .446, -.042), 44, .232, .033), ((-.355, .445, -.044), 63, .212, .033)]
SE = [((-.310, .462, -.046), 76, .190, .036), ((-.255, .468, -.048), 82, .178, .037), ((-.195, .452, -.050), 86, .168, .037), ((-.140, .432, -.052), 92, .150, .036)]
f.add('primL', [feather(a, d, L, w, -.004 * i, 3) for i, (a, d, L, w) in enumerate(PR)], 'flight', 'handL', line=.9, wobble=lambda V: .6 * ss(-.42, -.60, V[:, 0]), contact=.6)
f.add('secL', [feather(a, d, L, w, -.004 * i, 3) for i, (a, d, L, w) in enumerate(SE)], 'flight', lambda V: (lambda h: dict(elbowL=h, wingL=1 - h))(ss(-.235, -.275, V[:, 0])), line=.9, contact=.6)
W = Sculpt(res=.0062, zone='covert', bone='wingL')
W.add(cone((-.085, .425, -.032), (-.255, .480, -.040), .040, .031)).add(cone((-.255, .480, -.040), (-.390, .458, -.040), .031, .024), .01, 'covert', 'elbowL').add(ell((-.165, .418, -.036), (.095, .050, .020), (0, 0, -16)), .02).add(ell((-.300, .435, -.040), (.085, .040, .017), (0, 0, 8)), .02, 'covert', 'elbowL').keep(box((0, .4, -.036), (.5, .4, .026), .02), .01)
W.disp(lambda P: -.0035 * np.abs(np.sin(P[:, 0] * 62 + 1.2 * np.sin(P[:, 1] * 40))) * ss(.475, .43, P[:, 1]))
f.sculpt('armL', W, tris=330, weights=Soft(.05), line=.9); f.get('armL').contact = .15; f.mirror('primL', 'secL', 'armL')


# ---- tail: long, as magpies have it
def quill(x, L, dx): c = np.array([0, .262, -.088]); d = np.array([dx, -.70, -.66]); d /= np.linalg.norm(d); n = np.cross([1., 0, 0], d); n /= np.linalg.norm(n); u = np.cross(d, n); o = [(-.5, 0), (-.72, .3), (-.95, .72), (-.80, .93), (0, 1.02), (.80, .93), (.95, .72), (.72, .3), (.5, 0)]; return plate([(a * .031, b * L) for a, b in o], .009, .0028).at(c + n * .0045 * (3 - 1.4 * abs(x)) + [x * .010, 0, 0], R=np.stack([u, d, n], 1))       # noqa: E302,E704


f.add('tailF', [quill(0, .345, 0), quill(-1, .305, -.17), quill(1, .305, .17), quill(-2, .255, -.36), quill(2, .255, .36)], 'flight', Chain(['tail', 'tail1'], (0, .03, -.33)), line=.9, wobble=lambda V: .5 * ss(.18, .04, V[:, 1]), contact=.6)
f.add('knotM', globe((0, .592, -.112), (.022, .018, .014), 7, 4), 'mask', 'head', line=.7)
for n, s in (('maskA', -1), ('maskB', 1)): f.add(n, plate([(-.012, 0), (-.020, -.060), (-.016, -.118), (.004, -.100), (.022, -.112), (.018, -.055), (.010, 0)], .007, .002).at((s * .012, .592, -.118), deg=(24, 0, s * 34)), 'mask', n, line=.8, wobble=.8)

# ---- legs and claws
f.add('legL', pipe([(-.055, .200, .015), (-.056, .140, .004), (-.060, .075, .024)], [.0135, .0115, .0125], 6, 4, cap='flat'), 'shin', Chain(['legL', 'footL'], (-.06, .03, .03), .5), line=.8); f.mirror('legL')
f.add('toesL', merge(*[pipe([(-.060, .070, .026), (-.060 + x * .55, .058, .026 + z * .55), (-.060 + x, .030, .026 + z)], [.0125, .0115, .0085], 5, 3) for x, z in ((-.036, .052), (0, .064), (.036, .052), (0, -.045))]), 'shin', 'footL', line=.8); f.mirror('toesL')
f.add('nailsL', same([horn((-.060 + x, .036, .026 + z), (-.060 + x * 1.18, .002, .026 + z * 1.25), .0095, (x * .1, .006, z * .16), 4, 4) for x, z in ((-.036, .052), (0, .064), (.036, .052), (0, -.045))]), 'nail', 'footL', line=.6); f.mirror('nailsL')


# ---- loot: four watches on the collar, one on each ankle, a pocket watch on its chain
def watch(r): return turned([(0, -.010), (r * .98, -.010), (r * 1.10, -.002), (r * 1.04, .007), (r * .84, .010), (r * .82, .0055), (0, .0065)], 11, zones=['gold', 'gold', 'gold', 'gold', 'dial', 'dial'])                           # noqa: E302,E704


f.add('strap', ring((0, .452, .008), .113, .0150, 15, 5, (14, 0, 0), sq=.55), 'strap', 'collar', line=.8, contact=.6); Rc = rot((14, 0, 0)); WA = []
for i, (a, r) in enumerate(((-88, .034), (-42, .043), (40, .038), (84, .041))):
    d = np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))]); n = Rc @ (d + [0, .10, 0]); n /= np.linalg.norm(n); at = np.array([0, .452, .008]) + Rc @ d * .127; WA.append((at, n, r)); f.add('watch%d' % i, watch(r).at(at, R=look(n)), 'gold', 'collar', line=.3, contact=0)
at = np.array([0, .325, .166]); n = np.array([0, .12, 1.]); n /= np.linalg.norm(n); WA.append((at, n, .043)); f.add('fobW', watch(.043).at(at, R=look(n)), 'gold', 'fob', line=.3, contact=0); f.add('fobR', ring((0, .371, .163), .011, .0040, 7, 4, (90, 0, 0)), 'gold', 'fob', line=.6); f.add('chain', pipe([(-.012, .432, .132), (-.010, .405, .150), (0, .380, .163)], .0042, 4, 4, cap='flat'), 'gold', Chain(['collar', 'fob'], (0, .33, .165)), line=.6)
at = np.array([-.060, .108, .030]); f.add('ankleL', merge(watch(.024).at(at, R=look(np.array([-.35, .1, 1.]) / 1.064)), ring((-.059, .108, .013), .0165, .0060, 7, 3)), 'gold', 'legL', line=.5, contact=.1); f.mirror('ankleL'); WA.append((at, np.array([-.35, .1, 1.]) / 1.064, .024))

# ---- colors
f.coat('plume', '#4a42b8', shade='#1c1356', hi='#a9b4ff', scuff=0, grime=0, shine=.05); f.coat('belly', '#fbf6ff', shade='#9a8fd8', scuff=0, grime=0, light=.4); f.coat('beak', '#ffb52a', shade='#c2521a', hi='#fff0b0', shine=.25, scuff=.3, grime=0); f.coat('mouth', '#5a0f3a', shade='#26061c', light=0, crease=0, scuff=0, grime=0); f.coat('tongue', '#ff6f8f', shade='#a82a5a', scuff=0, grime=0, ao=.3)
f.coat('covert', '#4a42b8', shade='#1c1356', hi='#a9b4ff', scuff=0, grime=0, shine=.06); f.coat('flight', '#2f7fea', shade='#1a2f8a', hi='#9fe8ff', scuff=0, grime=0, shine=.10); f.coat('mask', '#1d1330', shade='#0c0716', hi='#6a50a8', scuff=0, grime=0, light=.4); f.coat('tag', '#fff6e0', shade='#c8a8a0', scuff=0, grime=0, ao=.1, crease=0); f.coat('cap', '#ff3f8e', shade='#a3146a', hi='#ffc0dc', scuff=0, grime=0); f.coat('brim', '#ff77b0', shade='#c2297a', hi='#ffe0ee', scuff=0, grime=0)
f.coat('shin', '#ff8a2a', shade='#b3401a', scuff=.2, grime=0); f.coat('nail', '#2a2040', shade='#120a20', hi='#a8a0d8', shine=.5, scuff=0, grime=0); f.coat('gold', '#ffd23f', shade='#d8801a', hi='#fffbe0', shine=.5, scuff=0, grime=0, ao=.05, crease=0, glow=.2, light=.6, line=.35); f.coat('dial', '#fffaf0', shade='#d8c8e0', light=0, scuff=0, grime=0, ao=.1, crease=0, glow=.2); f.coat('strap', '#e23a26', shade='#74123a', scuff=.3, grime=0)
for q in ('lidL', 'lidR'): f.coat(q, '#7a6cf0', shade='#3a2f98', hi='#d0c8ff', ao=0, crease=0, light=.5, shine=.2, scuff=0, grime=0)
for q in ('eyeL', 'eyeR'):
    if q in f.coats_: e = f.coats_[q]; e.ao = 0; e.crease = 0; e.light = 0; e.dots = 0; e.shine = .3


@f.under
def pattern(t):
    P = t.P; b = t.at('belly'); t.fill(b * t.bands(P[:, 1] + .10 * (P[:, 2] - .1) + .004 * np.sin(P[:, 0] * 45), .044, .46), '#2a1f56')                                 # the jersey
    # mask: a band round the head with a bow over each eye
    y0 = .592 + .012 * np.clip(-P[:, 2] / .1, 0, 1); h = .030 + .046 * np.exp(-((np.abs(P[:, 0]) - .060) / .052) ** 2) * (P[:, 2] > .02); m = t.at('plume') * (P[:, 1] > .50); t.fill(m * t.edge(np.abs(P[:, 1] - y0 + .006 * (P[:, 2] > .02)) - h - .0060), '#c8c0ff'); t.fill(m * t.edge(np.abs(P[:, 1] - y0 + .006 * (P[:, 2] > .02)) - h), '#1d1330')
    # small feathers: rows of scallops, turquoise where they catch the light
    a = np.arctan2(P[:, 0], P[:, 2]); m = t.at('body') * (t.at('plume')) * (P[:, 1] < .455); v = (P[:, 1] + .02 * P[:, 2]) / .034; j = np.floor(v); u = np.mod(a / TAU * 20 + .5 * j, 1) - .5; d = np.hypot(u * 1.05, (v - j) - 1.02) - .74; t.fill(m * t.line(d * .034, .0016), '#1c1356'); t.fill(m * t.edge(np.abs(d + .13) * .034 - .0014) * (np.abs(u) < .30), '#35c8d8')
    m = t.at('armL') * (P[:, 1] < np.interp(P[:, 0], [-.39, -.255, -.085], [.462, .486, .432])); v = (P[:, 1] - .16 * P[:, 0]) / .026; j = np.floor(v); u = np.mod(P[:, 0] / .030 + .5 * j, 1) - .5; d = np.hypot(u * 1.05, (v - j) - 1.02) - .74; t.fill(m * t.line(d * .026, .0015), '#1c1356'); t.fill(m * t.edge(np.abs(d + .13) * .026 - .0014) * (np.abs(u) < .30), '#35c8d8')
    # flight feathers: turquoise to violet, the white windows of a magpie
    w = t.at('primL'); r = np.hypot(P[:, 0] + .375, P[:, 1] - .455); t.fill(w * t.edge(r - .058), '#4a42b8'); t.fill(w * t.edge(np.abs(r - .125) - .040), '#fbf6ff'); t.fill(w * t.edge(.205 - r), '#19c8b4')
    w = t.at('secL'); d = .455 - P[:, 1]; t.fill(w * t.edge(.118 - d), '#19c8b4'); w = t.at('tailF'); d = .262 - P[:, 1]; t.fill(w * t.edge(.165 - d), '#19c8b4'); t.fill(w * t.edge(.220 - d), '#7a4fe0')
    c = t.at('cap'); a = np.arctan2(P[:, 0], P[:, 2] + .018); t.fill(c * t.line((np.mod(a / TAU * 22, 1) - .5) * TAU / 22 * .10, .0016), '#a3146a'); g = t.at('tagP'); t.fill(g * (np.abs(P[:, 1] - .602) < .013) * (np.mod(P[:, 2] * 230 + .8 * np.sin(P[:, 2] * 900), 1) < .5) * (np.abs(P[:, 2] - .020) < .0105), INK); t.fill(g * t.edge(np.abs(P[:, 1] - .581) - .004) * (np.abs(P[:, 2] - .020) < .0105), '#ff3f8e'); t.fill(g * t.edge(np.linalg.norm(P - [.143, .630, .020], axis=1) - .0055), INK)
    k = t.at('strap'); t.fill(k * t.line((np.mod(a / TAU * 26, 1) - .5) * .027, .0026), '#ffd23f')


@f.over
def print_(t):
    P = t.P
    for name, at, R, r, flat, *_ in t.foe.eyes: L = (P - at) @ R / (1, 1, flat * 1.04); t.fill(t.at('plume') * t.edge(np.linalg.norm(L, axis=1) - r * 1.10 - .0055), INK)
    for part, FE in (('primL', PR), ('secL', SE)):                                                                                # quills and a few splits in the vane
        for a, d, L, w in FE:
            c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); at = lambda q, x=0.: (a[0] - c * L * q + s * x, a[1] - s * L * q - c * x, a[2] - .006); t.stroke([at(.10), at(.55), at(.95)], [.0024, .0020, .0008], '#142a6a', on=part, depth=6)      # noqa: E731,B023
            for q, sd in ((.42, 1), (.62, -1), (.78, 1)): t.stroke([at(q, 0), at(q + .10, sd * w * .75)], [.0010, .0022], '#142a6a', on=part, depth=6)
    for x, L, dx in ((0, .345, 0), (-1, .305, -.17), (1, .305, .17), (-2, .255, -.36), (2, .255, .36)):
        d = np.array([dx, -.70, -.66]); d /= np.linalg.norm(d); c = np.array([x * .010, .262, -.088]); t.stroke([c + d * L * q for q in (.25, .6, .96)], [.0024, .0020, .0008], '#142a6a', on='tailF', depth=6)
    for s in (-1, 1): t.fill(t.at('beak') * t.edge(np.linalg.norm((P - [s * .034, .558, .150]) * (1, 1.6, 1), axis=1) - .0085), INK)                      # nostrils
    for x, y, z in ((-.10, .485, .075), (.10, .485, .075), (-.115, .515, .05), (.115, .515, .05)): t.stroke([(x, y + .012, z), (x * 1.02, y, z + .004), (x * .97, y - .012, z + .002)], [.001, .0028, .001], '#1c1356', on='plume')
    # dials: ring, twelve ticks, two hands; every one shows another time
    for i, (at, n, r) in enumerate(WA):
        def draw(cv, i=i):
            col = ('#ff3f8e', '#19b0a0', '#ffd23f', '#e23a26', '#4a42b8', '#19b0a0')[i]; cv.put(cv.mask(ellipse((0, 0), 40)), col); cv.put(cv.mask(ellipse((0, 0), 33)), '#fffaf0')
            for q in np.arange(12) / 12 * TAU: cv.brush([(22 * np.cos(q), 22 * np.sin(q)), (31 * np.cos(q), 31 * np.sin(q))], 3.4 if round(q / TAU * 12) % 3 == 0 else 1.8, INK, taper=(0, 0), smooth=False)
            for q, l, w in ((i * 97 + 40, 17, 5.4), (i * 151 + 200, 27, 3.6)): q = np.radians(q); cv.brush([(-4 * np.cos(q), -4 * np.sin(q)), (l * np.cos(q), l * np.sin(q))], w, INK, taper=(0, .3))
            cv.put(cv.mask(ellipse((0, 0), 5)), '#ff3f8e')
        t.decal(at + n * .006, n, r * 2.05, draw, on='dial', depth=r * .5)


# ---- moves. One flap is a quarter of a second: arms down, the hand follows late and folds on the way up
SW = [(['tail', 'tail1'], 2.6, .25, .7), (['fob'], 2.6, .25, .45), (['maskA', 'maskB'], 3., .22), (['cap'], 4., .22, .6), (['tag'], 2.4, .15, 1.), (['collar'], 5., .3, .5)]


def flap(p, ph, a=1., up=8., fold=1., sweep=0., one=None):
    for s, q in ((-1, 'L'), (1, 'R')):
        if one and q != one: continue
        w = np.cos(TAU * ph); h = np.cos(TAU * (ph - .20)); p.rot('wing' + q, 0, s * (sweep + 16 * a * np.sin(TAU * ph)), s * (up + 40 * a * w)); p.rot('elbow' + q, 0, s * 8 * a * np.sin(TAU * ph), s * (-4 + 24 * a * h - 14 * fold * (1 - w) / 2)); p.rot('hand' + q, 0, 0, s * (-4 + 30 * a * np.cos(TAU * (ph - .32))))
    p.move('root', y=-.020 * a * np.cos(TAU * (ph - .30)))


def look_(p, yaw, pitch=0., roll=0., eyes=1.): p.rot('head', pitch, yaw, roll); [p.rot(q, 0, np.clip(yaw * .5, -24, 24) * eyes) for q in ('eyeL', 'eyeR')]          # noqa: E302,E704
def lids(p, up, low=0.): [p.rot(q, up + .3 * low) for q in ('lidL', 'lidR')]                       # noqa: E302,E704
def grip(p, k, fwd=0.):                                                                                                           # k = 1 closed; fwd swings both legs forward
    p.rot('claws', -fwd); [p.rot('leg' + q, 0, 0, -s * 5 * k) for s, q in ((-1, 'L'), (1, 'R'))]; [p.rot('foot' + q, 14 * k) for q in 'LR']


def idle(p, t, u):                                                                                                                # nobody there? nobody there. And behind?
    flap(p, t / .25, .85); a = key(u, (0, 0), (.10, 0), (.17, -118, 'back'), (.34, -112), (.42, 14, 'back'), (.54, 10), (.61, 124, 'back'), (.80, 118), (.88, 0, 'back'), (1, 0)); look_(p, a, 4, 4 * np.sign(a) * min(1, abs(a) / 60)); p.rot('body', 6 + 2 * wave(u, 1), 0, 4 * wave(u, 1, .2)); p.move('root', x=.02 * wave(u, 1), y=.02 * wave(u, 2))
    lids(p, -8 * bump(u, .14, .40) - 8 * bump(u, .58, .86) + 62 * max(bump(u, .38, .45), bump(u, .84, .90)), 4); grip(p, .3 + .2 * wave(u, 3), 12); p.rot('jaw', 2)


f.clip('idle', 2.5, loop=True, fn=idle, follow=SW)


def fly(p, t, u):                                                                                                                 # getaway: flat out, one look back
    flap(p, t / .20, 1.05, 14, sweep=-10); p.rot('body', 46 + 3 * wave(u, 2), 0, 5 * wave(u, 1)); a = key(u, (0, 0), (.45, 0), (.56, 150, 'back'), (.78, 144), (.90, 0, 'ease'), (1, 0)); q = min(1, abs(a) / 90); p.rot('head', -40 * (1 - q) - 12 * q, a, 0); [p.rot(e, 0, 10 * q) for e in ('eyeL', 'eyeR')]; lids(p, -6 - 10 * q, 10 * (1 - q)); p.rot('claws', 58); grip(p, .8); p.rot('tail', -26)


f.clip('move', 1.2, loop=True, fn=fly, follow=SW)


def wrap(p, k):                                                                                                                   # wings closed in front like a cloak
    for s, q in ((-1, 'L'), (1, 'R')): p.rot('wing' + q, 0, s * -62 * k, s * -34 * k); p.rot('elbow' + q, 0, s * -78 * k, s * -14 * k); p.rot('hand' + q, 0, s * -30 * k, s * -30 * k)


def spawn(p, t, u):                                                                                                               # slides in behind its own cloak, looks left, looks right, opens up
    k = key(t, (0, 1), (.66, 1), (.80, 0, 'out')); p.size('root', .35 + .65 * ramp(t, 0, .16)); wrap(p, k); p.move('root', y=.10 * bump(t, .70, 1.05) - .10 * k); look_(p, key(t, (0, 0), (.16, 0), (.26, -62, 'out'), (.40, -62), (.50, 62, 'out'), (.64, 62), (.74, 0, 'ease')), 14 * k); lids(p, 16 * k, 14 * k)
    if k < .99: g = 1 - max(k, 0); q = (t - .68) / .22; [p.rot('wing' + b, 0, 0, s * (8 + 34 * np.cos(TAU * q)) * g) for s, b in ((-1, 'L'), (1, 'R'))]; [p.rot('hand' + b, 0, 0, s * 24 * np.cos(TAU * (q - .3)) * g) for s, b in ((-1, 'L'), (1, 'R'))]
    p.rot('body', 18 * k); grip(p, .9 * k)


f.clip('spawn', 1.15, fn=spawn, events=[(.68, 'open')], follow=SW)
f.clip('hurt', .25, fn=lambda p, t, u: (flap(p, .25 + u, 1.1, 20), p.rot('body', -24 * bump(u, 0, 1), 0, 12 * bump(u, 0, 1)), p.rot('head', -22 * bump(u, 0, 1)), p.rot('jaw', 26 * bump(u, 0, 1)), lids(p, 72 * bump(u, -.1, 1), 20 * bump(u, 0, 1)), p.squash('body', 1 - .12 * bump(u, 0, .8)), p.rot('cap', -16 * bump(u, 0, 1)), grip(p, 0, 30 * bump(u, 0, 1))), follow=SW)


def stun(p, t, u):                                                                                                                # sits on the floor with its legs out, cap over one eye, the watches all run
    p.move('root', y=-.175); p.rot('body', -14 + 5 * wave(u, 1), 0, 7 * wave(u, 1, .25)); p.rot('claws', -72); p.rot('legL', 0, -16, -10); p.rot('legR', 0, 16, 10); p.rot('tail', 34); p.rot('head', 12 * wave(u, 1, .1), 16 * wave(u, 1, .35), 15 * wave(u, 1, .35)); p.rot('jaw', 16 + 4 * wave(u, 2)); p.rot('cap', 20, 0, 22); p.move('cap', y=-.02, z=.02)
    for s, q in ((-1, 'L'), (1, 'R')): p.rot('wing' + q, 0, s * 26, s * (-34 + 4 * wave(u, 1, .3 + .2 * s))); p.rot('elbow' + q, 0, 0, s * 16); p.rot('hand' + q, 0, s * 10, s * (26 + 5 * wave(u, 2)))
    p.rot('eyeL', 30 * wave(u, 2), 30 * wave(u, 2, .25)); p.rot('eyeR', 30 * wave(u, 2, .5), 30 * wave(u, 2, .75)); p.rot('lidL', 30); p.rot('lidR', -8)


f.clip('stun', 1.6, loop=True, fn=stun, follow=SW, floor='plant')


def taunt(p, t, u):                                                                                                               # holds a wing up to its face, reads the time on it, taps its foot, shrugs
    k = key(t, (0, 0), (.24, 1, 'back'), (.92, 1), (1.08, 0, 'ease')); flap(p, t / .20, .9 + .15 * k, 10, one='R'); g = 1 - np.clip(k, 0, 1); w = np.cos(TAU * t / .25); p.rot('wingL', 0, 58 * k, 30 * k - (8 + 34 * w) * g); p.rot('elbowL', 0, 84 * k, 34 * k - 20 * w * g); p.rot('handL', 0, 34 * k, 6 * k - 24 * w * g)
    p.rot('body', 4, -10 * k, -9 * k); p.rot('head', 18 * k - 14 * bump(t, .92, 1.3), -20 * k, 7 * k); [p.rot(q, 14 * k, -12 * k) for q in ('eyeL', 'eyeR')]; lids(p, 16 * k, 16 * k); p.rot('footR', -26 * k * max(0, np.sin(t * 30))); p.rot('jaw', 14 * bump(t, .62, .80) + 14 * bump(t, .80, .98)); grip(p, .2, 20 * k)


f.clip('taunt', 1.35, fn=taunt, follow=SW)


def die(p, t, u):                                                                                                                 # one last look at the time, then it drops everything it owns: on its back, feet up
    k = key(t, (0, 0), (.12, -.15, 'out'), (.60, 1, 'in'), (.70, .93, 'out'), (.80, 1, 'ease')); q = np.clip(k, 0, 1); flap(p, t / .16, 1.2 * (1 - ramp(t, .2, .5)), 8 * (1 - q)) ; p.move('root', y=.10 * bump(t, 0, .4) - .215 * q); p.rot('root', -86 * q, 360 * ramp(t, .05, .60), 0)
    for s, b in ((-1, 'L'), (1, 'R')): p.rot('wing' + b, 0, s * 8 * q, s * -30 * q); p.rot('elbow' + b, 0, 0, s * 12 * q); p.rot('hand' + b, 0, 0, s * 20 * q); p.rot('leg' + b, 0, 0, s * 12 * q); p.rot('foot' + b, 24 * q + 20 * bump(t, .78, .92) + 12 * bump(t, .95, 1.05))
    p.rot('claws', -4 * q); p.rot('tail', -42 * q); p.rot('head', 8 * q, 26 * q, 0); p.rot('jaw', 24 * bump(t, .02, .5) + 12 * q); lids(p, 86 * ramp(t, .5, .64) - 14 * bump(t, 0, .5), 30 * ramp(t, .5, .64)); p.rot('cap', -30 * q); p.move('cap', y=.05 * q, z=-.02 * q)


f.clip('die', 1.2, fn=die, events=[(.60, 'fall')], follow=SW[1:5], floor='above')


def rear(p, k, tr=0., t=0.):                                                                                                      # wings high and wide, claws out: twice as big as before
    for s, q in ((-1, 'L'), (1, 'R')): p.rot('wing' + q, 0, s * -12 * k, s * (52 * k + 2.4 * tr * np.sin(t * 60))); p.rot('elbow' + q, 0, 0, s * 4 * k); p.rot('hand' + q, 0, 0, s * 12 * k); p.rot('leg' + q, -14 * k, 0, s * 12 * k); p.rot('foot' + q, -36 * k)
    p.rot('body', -28 * k + 1.2 * tr * np.sin(t * 60)); p.rot('claws', -46 * k); p.rot('head', 26 * k); p.rot('jaw', 32 * k); lids(p, -10 * k, -6 * k); p.move('root', y=.06 * k); p.size('body', 1 + .06 * k); p.rot('tail', 24 * k); [p.size(q, 1 + .12 * k) for q in ('eyeL', 'eyeR')]


def tell(p, t, u): k = key(t, (0, 0), (.12, -.18, 'ease'), (.36, 1.08, 'back'), (.7, 1)); g = 1 - ramp(t, .10, .24); flap(p, t / .25, .85 * g, 8 * g, g); rear(p, k, ramp(t, .34, .42) * ramp(t, .68, .58), t)                   # noqa: E302,E704


f.clip('tell_snatch', .7, fn=tell, follow=SW)


def snatch(p, t, u):                                                                                                              # falls on you feet first, shuts them, hauls away upward
    k = max(0., 1 - t / .12); rear(p, k); d = ramp(t, .02, .16) * ramp(t, .52, .34); c = ramp(t, .26, .32); r = ramp(t, .32, .48)
    for s, q in ((-1, 'L'), (1, 'R')): p.rot('wing' + q, 0, s * 46 * d, s * 30 * d); p.rot('elbow' + q, 0, s * 20 * d, s * -20 * d); p.rot('hand' + q, 0, s * 20 * d, s * -26 * d); p.rot('leg' + q, 0, 0, s * (9 * d * (1 - c))); p.rot('foot' + q, -40 * d * (1 - c) + 26 * c * (1 - ramp(t, .85, 1.)))
    p.rot('body', -6 * d + 20 * r * ramp(t, 1., .8)); p.rot('claws', -64 * d); p.move('claws', z=.05 * d, y=.01 * d); p.rot('head', 16 * d); p.rot('jaw', 26 * d * (1 - c)); lids(p, 10 * d, 10 * d); p.rot('tail', -14 * d); p.rot('fob', -30 * ramp(t, .02, .10) * ramp(t, 1., .7))
    if r > 0: flap(p, (t - .30) / .175, 1.15 * r * (1 - .25 * ramp(t, .85, 1.)), 12 * r)


f.clip('do_snatch', 1., fn=snatch, events=[(.05, 'step'), (.30, 'strike')], follow=SW)


def carry(p, t, u):                                                                                                               # too heavy, but it is MINE; looks back all the time
    flap(p, t / .20, 1.15, 16); a = key(u, (0, -100), (.38, -108), (.50, 104, 'back'), (.88, 110), (1, -100, 'back')); look_(p, a, 6); p.rot('body', 24 + 4 * wave(u, 2), 0, 7 * wave(u, 1)); grip(p, 1, -14 + 6 * wave(u, 1, .2)); lids(p, -8 + 60 * max(bump(u, .40, .48), bump(u, .90, .98)), 6); p.rot('tail', 12); p.rot('jaw', 5 + 5 * wave(u, 4))


f.clip('carry', 1.6, loop=True, fn=carry, follow=SW)


def gloat(p, t, u):                                                                                                               # look what I have, look what I have: laughs, swings it to and fro
    flap(p, t / .24, .8, 14); s = wave(u, 1); p.rot('body', -16, 12 * s, 11 * s); p.rot('claws', -30, 0, 14 * wave(u, 1, .12)); [p.rot('foot' + q, 12) for q in 'LR']; [p.rot('leg' + q, 0, 0, -g * 5) for g, q in ((-1, 'L'), (1, 'R'))]
    p.rot('head', -12 + 7 * wave(u, 4), 0, -14 * s); p.rot('jaw', 18 + 13 * wave(u, 4)); lids(p, 24, 26); [p.rot(q, 6, 0) for q in ('eyeL', 'eyeR')]; p.move('root', y=.025 * abs(wave(u, 1)))


f.clip('gloat', 1.2, loop=True, fn=gloat, follow=SW)

f.hit('head', 'sphere', .165, (0, .09, .02), 'weak'); f.hit('body', 'sphere', .17, (0, -.02, 0)); f.hit('elbowL', 'sphere', .15, (0, -.06, 0)); f.hit('elbowR', 'sphere', .15, (0, -.06, 0)); f.hit('handL', 'sphere', .14, (-.10, -.05, 0)); f.hit('handR', 'sphere', .14, (.10, -.05, 0)); f.hit('claws', 'sphere', .12, (0, -.15, .02)); f.hit('tail1', 'sphere', .13, (0, -.05, -.05))
f.point('claws', 'claws', (0, .012, .035), model=True); f.point('mouth', 'head', (0, .505, .25), model=True)

if __name__ == '__main__': f.main()
