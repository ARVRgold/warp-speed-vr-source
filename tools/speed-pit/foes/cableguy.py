"""CABLE GUY: a lineman who has been on the pole so long that only the cable is left. Twisted bundle for a body, a ball of wire for a head, white hard hat, plugs for hands, belt full of things he will not lend you.
Slouches, smirks, chews a zip tie; swings the red plug round his head like a lasso and drives it into the ground. Then it is stuck, and he pulls at it like a dog at a sock. Weak: the red plug."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f4 import *                                                                                                                 # noqa: F401,F403

f = Foe('cableguy', 'CABLE GUY', 'Somewhere between eight and never.', floor=FLOOR, size=1.9, radius=.42, height=1.92, tex=1024, pen=.0078, accent='#ff4fd0', stats=dict(hp=160, speed=1.8), stride=1.1, stance='hips y-.02; chest rx6; head rx-6', aim='head', aimLimit=(55, 30), outline=1., pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .78, 0)); f.bone('chest', 'hips', (0, 1.02, 0)); f.bone('head', 'chest', (0, 1.42, .03)); f.bone('jaw', 'head', (0, 1.52, .10)); f.bone('hat', 'head', (0, 1.66, -.02)); f.bone('tie', 'head', (.06, 1.50, .19)); f.bone('tool', 'hips', (.23, .78, .04)); f.bone('roll', 'hips', (-.21, .77, .08)); f.bone('loop', 'chest', (.05, 1.22, -.18)); f.bone('loop1', 'loop', (.09, .88, -.30))
ARM = dict(L=[(-.27, 1.33, 0), (-.42, 1.08, .0), (-.47, .84, .06), (-.46, .62, .14), (-.45, .36, .20)], R=[(.27, 1.33, 0), (.42, 1.08, .0), (.47, .84, .06), (.46, .62, .14), (.45, .36, .20)]); SEG = ('arm', 'fore', 'wri', 'hand')
for q, P_ in ARM.items():
    for i, n in enumerate(SEG): f.bone(n + q, 'chest' if not i else SEG[i - 1] + q, P_[i])
    s = -1 if q == 'L' else 1; f.bone('leg' + q, 'hips', (s * .11, .74, 0)); f.bone('foot' + q, 'root', (s * .15, .10, .02))

# ---- body: strands that run round it; the same numbers bend the shape and choose the paint
def strand(P, n=9, tw=13.): return (np.arctan2(P[:, 0], P[:, 2]) * n / TAU + P[:, 1] * tw / TAU * 1.0)                             # noqa: E302,E704  whole numbers = grooves
def coil(P): return (P[:, 1] - 1.40) / .034 + np.arctan2(P[:, 0], P[:, 2] - .03) / TAU + .22 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 2 + .7)                                 # noqa: E302,E704


S = Sculpt(res=.0115, zone='wire', bone='hips')
S.add(ell((0, .82, 0), (.205, .160, .168))).add(ell((0, 1.16, -.005), (.225, .250, .165)), .10, 'wire', 'chest').pair(ell((-.215, 1.315, 0), (.095, .085, .088)), .05, 'wire', 'chest').add(cone((0, 1.32, .0), (0, 1.46, .02), .085, .070), .05, 'wire', 'chest')
S.disp(lambda P: -.015 * (np.abs(np.cos(np.pi * strand(P))) ** 3) * ss(1.44, 1.36, P[:, 1])); f.sculpt('body', S, tris=1100, weights=Soft(.12))
H = Sculpt(res=.0085, zone='coil', bone='head')
H.add(ell((0, 1.580, .030), (.160, .150, .150))).add(ell((0, 1.505, .060), (.150, .085, .135)), .05, 'coil', 'head').add(ell((0, 1.462, .080), (.120, .050, .110)), .02, 'coil', 'jaw')
H.cut(extrude((0, 0, 0), [(-.13, 1.538), (-.06, 1.514), (.03, 1.512), (.135, 1.545), (.120, 1.500), (.04, 1.470), (-.06, 1.474), (-.115, 1.498)], .10, .004).at((0, 0, .20)), .008, 'mouth', 'jaw'); f.sculpt('headS', H, tris=900, weights=Soft(.035))
f.add('teeth', teeth([(-.108, 1.532, .150), (-.05, 1.516, .184), (.03, 1.514, .188), (.112, 1.536, .150)], 6, [.030, .036, .036, .028, .036, .028], (0, -1, 0), .021, k=4, flat=.7, sharp=False, skip=(3,)), 'copper', 'head', line=.7, contact=.4)
f.add('nose', pipe([(0, 1.625, .165), (0, 1.605, .220), (0, 1.560, .235), (0, 1.545, .205)], [.024, .032, .040, .030], 7, 7), 'nose', 'head', line=.9, contact=.5)
f.eye('eyeL', (-.070, 1.632, .132), .062, 'head', deg=(-2, -10, 0), iris='#33d6ff', pupil=.40, irisr=.62, lid='#8a3ae0', lidopen=12, lidtilt=-8, glow=.35, n=10); f.get('eyeL').contact = f.get('eyeR').contact = 0
f.add('zip', merge(rounded((.020, .014, .15), .004, (18, 24, 0), (.085, 1.494, .250)), rounded((.036, .026, .034), .007, (18, 24, 0), (.113, 1.470, .316))), 'ziptie', 'tie', line=.5, contact=0)
# hard hat, lamp, frayed copper hair looking out below it
f.add('hat', turned([(0, .175), (.075, .160), (.135, .110), (.165, .035), (.172, 0), (.225, -.014), (.225, -.030), (.160, -.030), (.14, -.02), (0, -.02)][::-1], 18, zones=['hatin'] * 2 + ['hat'] * 7).at((0, 1.705, .010), deg=(-6, 0, -5), scale=(1, 1, 1.10)), 'hat', 'hat', line=1.); f.add('ridge', pipe([(0, 1.745, .185), (0, 1.850, .110), (0, 1.885, -.01), (0, 1.840, -.120), (0, 1.735, -.175)], .020, 5, 7, flat=1.5, cap='flat').at((0, 0, 0)), 'hatb', 'hat', line=.7)
f.add('lampS', turned([(0, 0), (.050, 0), (.056, .034), (.048, .040), (.044, .040), (0, .052)], 12, zones=['hatb'] * 3 + ['glass'] * 2).at((-.012, 1.762, .165), R=look(V3(0, .12, 1))), 'hatb', 'hat', line=.5, contact=0)
f.add('hair', [horn((np.sin(a) * .135, 1.675, .01 + np.cos(a) * .135), (np.sin(a) * (.225 + .03 * (k % 2)), 1.640 - .05 * (k % 3), .01 + np.cos(a) * (.225 + .03 * (k % 2))), .013, (0, .022, 0), 4, 3) for k, a in enumerate(np.radians([62, 82, 104, 128, 152, 176, 200, 224, 250, 276, 298]))], 'copper', 'head', line=.5, wobble=.6, contact=.3)

# ---- arms: three strands twisted, plugs at the ends. The left one is the one he shakes hands with, the right one bites
f.add('armL', pipe(ARM['L'][:4] + [(-.455, .53, .165)], [.058, .054, .050, .050, .050], 8, 16, cap='flat'), 'cord', Chain([n + 'L' for n in SEG], ARM['L'][4], .9), line=.9); f.mirror('armL')
DN = V3(.0, -.26, .06); DN /= np.linalg.norm(DN); PL = lambda k: [turned([(0, .02), (.050, .018), (.062, .0), (.060, -.022), (.052, -.03), (.062, -.044), (.060, -.066), (.052, -.074), (.080, -.095)], 10, edge=60), rounded((.200 * k, .115, .120), .028, None, (0, -.145, 0), taper=1)]           # noqa: E731
def plug(at, k): R = look(-DN); return R, V3(*at)                                                                                  # noqa: E302,E704
for q, z, k in (('L', 'plugA', 1.), ('R', 'plugB', 1.12)):
    R, c = plug(ARM[q][3], k); c = c + DN * .06; f.add('plug' + q, merge(turned([(0, -.100), (.070, -.098), (.060, -.074), (.052, -.060), (.060, -.046), (.050, -.032), (.058, -.018), (.046, 0), (0, .004)], 10).zoned('sleeve'), rounded((.205, .125, .135), .030, None, (0, -.150, 0))).at(c, R=R, scale=k), z, 'hand' + q, line=1.)
    f.add('prong' + q, same([rounded((.018, .125, .052), .006, None, (x, -.265, 0)) for x in (-.056, .056)]).at(c, R=R, scale=k), 'steel', 'hand' + q, line=.8, contact=.3)

# ---- legs and boots
f.add('legL', pipe([(-.105, .78, 0), (-.135, .56, .015), (-.150, .36, .01), (-.150, .16, 0)], [.092, .082, .072, .072], 9, 10, cap='flat'), 'cord2', lambda V: dict(legL=ss(.24, .62, V[:, 1]), footL=1 - ss(.24, .62, V[:, 1])), line=.9); f.mirror('legL')
B = Sculpt(res=.0105, zone='boot', bone='footL'); B.add(cone((-.150, .085, -.02), (-.155, .200, -.02), .083, .080)).add(ell((-.155, .078, .085), (.088, .076, .125)), .03).add(torus((-.153, .205, -.02), .074, .020), .004, 'cuff'); f.sculpt('bootL', B, tris=330, weights='footL')
f.add('soleL', rounded((.185, .036, .305), .012, None, (-.155, .020, .045)), 'sole', 'footL', line=.8); f.add('spurL', merge(horn((-.075, .12, -.02), (-.030, .02, -.01), .020, (.012, 0, 0), 5, 3), pipe([(-.066, .22, -.02), (-.070, .11, -.02)], .012, 4, 2, cap='flat')), 'steel', 'footL', line=.6); f.mirror('bootL', 'soleL', 'spurL')

# ---- belt and its treasures, the coil on his back
f.add('belt', turned([(.150, -.042), (.196, -.040), (.204, -.030), (.204, .030), (.196, .040), (.150, .042)], 18, edge=60).at((0, .800, 0), scale=(1, 1, .84)), 'belt', 'hips', line=.9); f.add('buckle', merge(rounded((.095, .080, .026), .010, None, (0, .800, .172)), rounded((.050, .036, .030), .008, None, (0, .800, .178)).zoned('belt')), 'copper', 'hips', line=.7)
f.add('pouch', rounded((.110, .130, .080), .022, (0, 58, 0), (.185, .745, .105)), 'pouch', 'hips', line=.8); f.add('wrench', merge(rounded((.030, .20, .016), .006, None, (0, 0, 0)), turned([(.024, -.009), (.046, -.009), (.046, .009), (.024, .009)], 10).at((0, .115, 0), deg=(90, 0, 0)), turned([(0, -.009), (.034, -.009), (.034, .009), (0, .009)], 6).at((0, -.105, 0), deg=(90, 0, 0))).at((.250, .700, .00), deg=(4, 80, 6)), 'steel', 'tool', line=.7)
f.add('tapeR', turned([(.036, -.024), (.070, -.024), (.070, .024), (.036, .024), (.036, -.024)], 13).at((-.205, .720, .090), R=look(V3(-.8, .1, .55))), 'gaff', 'roll', line=.8)
f.add('coilB', merge(*[ring((0, 0, 0), .150 - .014 * i, .024, 14, 5).at((.02, 1.08 + .014 * i, -.205 - .030 * i), R=look(V3(.1 * (i - 1), .1, -1))) for i in range(2)]), 'cord2', lambda V: dict(loop=ss(1.24, 1.05, V[:, 1]) * .5, chest=1 - ss(1.24, 1.05, V[:, 1]) * .5), line=.8, contact=.5)
f.add('dangle', pipe([(.10, 1.02, -.24), (.13, .84, -.30), (.10, .66, -.29), (.12, .52, -.27)], .020, 6, 8), 'cord', Chain(['loop', 'loop1'], (.12, .5, -.27)), line=.7); f.add('strapsL', pipe([(-.13, 1.375, .07), (-.150, 1.22, .165), (-.120, 1.02, .165), (-.09, .83, .15)], .030, 4, 7, flat=.35, up=(0, 0, 1), cap='flat'), 'strap', lambda V: dict(chest=ss(.84, 1.02, V[:, 1]), hips=1 - ss(.84, 1.02, V[:, 1])), line=.8, contact=.6); f.mirror('strapsL')

C1, C2, C3, C4 = '#ff3fae', '#7a3ae8', '#c8f03a', '#22c4e8'
f.coat('wire', C2, shade='#2c1270', hi='#d8b0ff', shine=.12, grime=.1); f.coat('coil', '#ff5fc0', shade='#8a1a7a', hi='#ffd0f0', shine=.10, grime=0, scuff=.1); f.coat('mouth', '#3a0a3a', shade='#1a0420', light=0, crease=0, grime=0); f.coat('copper', '#ffa04a', shade='#a83a1a', hi='#fff0c0', shine=.6, grime=0); f.coat('nose', '#c8f03a', shade='#4a8a1a', hi='#ffffd0', shine=.2, grime=0); f.coat('ziptie', '#ffffff', shade='#9a9ad0', grime=0)
f.coat('hat', '#ffffff', shade='#9aa4dc', shine=.3, grime=.1, scuff=.5); f.coat('hatb', '#ff7a1a', shade='#a8301a', shine=.3, grime=0); f.coat('hatin', '#5a4a8a', shade='#2a1a4a', light=0, grime=0); f.coat('glass', '#fff6b0', shade='#ffc84a', glow=.7, shine=.6, grime=0, ao=0); f.coat('cord', C3, shade='#4a7a1a', hi='#fbffd0', shine=.12, grime=.1); f.coat('cord2', C1, shade='#8a1060', hi='#ffc0e8', shine=.12, grime=.2)
f.coat('sleeve', '#2e2560', shade='#140c36', hi='#8a7ad8', shine=.2, grime=0); f.coat('plugA', '#fff0d8', shade='#b88a9a', shine=.3); hot(f, 'plugB', shine=.35); f.coat('steel', '#ccd4ea', shade='#5a5e92', shine=.6, grime=0); f.coat('boot', '#c86a2a', shade='#5e2430', hi='#ffc890', shine=.1, grime=.4); f.coat('cuff', '#ffd9a0', shade='#b06a4a', grime=.1); f.coat('sole', '#2e2560', shade='#140c36')
f.coat('belt', '#8a4a2a', shade='#3e1a2a', shine=.15); f.coat('pouch', '#b8642e', shade='#5a2430'); f.coat('gaff', '#dfe4f4', shade='#7078b0', shine=.3, grime=0); f.coat('strap', '#ff7a1a', shade='#a8301a', grime=.1)


@f.under
def cables(t):
    m = t.at('wire'); k = strand(t.P) - .5; i = np.floor(k).astype(int) % 3; t.fill(m * (i == 0), C1); t.fill(m * (i == 1), C4); fr = np.abs(k - np.floor(k) - .5); t.fill(m * (fr > .43), '#1a0c40'); t.fill(m * (i == 2) * (np.abs(fr) < .09), '#ffffff')
    m = t.at('coil'); k = coil(t.P) - .5; i = np.floor(k).astype(int) % 4; t.fill(m * (i == 0), C4); t.fill(m * (i == 2), C2); fr = np.abs(k - np.floor(k) - .5); t.fill(m * (fr > .42), '#2a0c40')
    for z, n, k, a, line_ in (('armL', 3, 7., '#ff9a1a', '#3a5a10'), ('legL', 3, 5., '#ffb0e4', '#6a0a4a')):                      # three strands laid round each other
        m = t.at(z); s, d, g = t.along(ARM['L'][:4] + [(-.455, .53, .165)] if z == 'armL' else [(-.105, .78, 0), (-.135, .56, .015), (-.150, .36, .01), (-.150, .16, 0)]); q = g * n / TAU + s * k; i = np.floor(q).astype(int) % 3; t.fill(m * (i == 0), a); fr = np.abs(q - np.floor(q) - .5); t.fill(m * (fr > .42), line_)
    t.fill(t.at('dangle') * t.bands(t.P[:, 1], .10, .3), '#ff9a1a')


@f.over
def ink(t):
    for s in (-1, 1): t.decal((s * .165, 1.80, .05), (s, .5, .2), .13, lambda cv: cv.shape([(-6, 40, 1), (18, 40, 1), (4, 8, 1), (24, 8, 1), (-14, -42, 1), (-4, -6, 1), (-24, -6, 1)], '#ff7a1a', 4), on='hat', depth=.12)
    t.decal((.45, .43, .27), (0, .2, 1), .16, lambda cv: cv.shape([(-4, 40, 1), (18, 40, 1), (4, 8, 1), (24, 8, 1), (-14, -42, 1), (-4, -6, 1), (-24, -6, 1)], '#ffe6a0', 5), on='plugB', depth=.1)
    t.decal((-.45, .42, .26), (0, .2, 1), .13, lambda cv: (cv.put(cv.mask(ellipse((-14, 8), 5, 8))), cv.put(cv.mask(ellipse((14, 8), 5, 8))), cv.brush([(-20, -16), (0, -26), (20, -16)], 5)), on='plugA', depth=.1)                         # somebody drew a face on it
    t.stitch([(.150, .775, .165), (.215, .775, .125)], w=.004, color='#ffd9a0', on='pouch'); t.stroke([(-.10, .20, .06), (-.15, .185, .075), (-.20, .20, .06)], .006, '#ffd9a0', on='boot'); t.stroke([(-.10, .155, .095), (-.15, .145, .11), (-.20, .155, .095)], .006, '#ffd9a0', on='boot')


# ---- arms that go anywhere: a bent line from the shoulder to the hand, the bones ride on it
def reach(p, q, hand, bow=(0, 0, 0), M=None, tip=None):
    """Hand of side q at a place in the room; bow bends the cable; tip = direction the prongs point."""
    i = p.sk.i('arm' + q); A, T = p.world(); a = T[i].copy(); b = V3(*hand); t = np.array([0, 1 / 3, 2 / 3, 1.])[:, None]; Q = a + (b - a) * t + V3(*bow) * 4 * t * (1 - t); B0 = np.array(ARM[q], float); s = V3(1, 0, 0)
    for k, n in enumerate(SEG):
        d0 = B0[k + 1] - B0[k]; d1 = (Q[k + 1] - Q[k - 1] if k else Q[1] - Q[0]) if k < 3 else (V3(*tip) if tip is not None else Q[3] - Q[2]); d1 = d1 / max(np.linalg.norm(d1), 1e-6); side = s - d1 * (s @ d1)
        if np.linalg.norm(side) < .2: side = V3(0, 0, 1) - d1 * d1[2]
        put(p, n + q, Q[k] if k else None, turnto(d0 / np.linalg.norm(d0), s, d1, side))
    return p


def sway(u, a=.03, ph=0., n=1): return a * wave(u, n, ph)                                                                          # noqa: E302,E704
FO = [(['loop', 'loop1'], 2.2, .18), (['tool'], 3.5, .2), (['roll'], 3., .2), (['tie'], 5., .3), (['hat'], 5., .35, .35)]


def idle(p, t, u):
    p.move('hips', x=.035 * wave(u, 1), y=-.012 + .010 * wave(u, 2)); p.rot('hips', 0, 0, -3 * wave(u, 1)); p.rot('chest', 2 * wave(u, 2, .2), 5 * wave(u, 1, .1), 4 * wave(u, 1, .05)); p.rot('head', 2 * wave(u, 2), -5 * wave(u, 1, .1), 6 * wave(u, 1, .2)); p.rot('jaw', 3 + 3 * wave(u, 4)); p.rot('tie', 12 * wave(u, 4), 0, 0); blink(p, u, .30, .36)
    reach(p, 'L', (-.46 + sway(u), .62, .13 + sway(u, .03, .2)), (-.05, 0, -.02)); reach(p, 'R', (.47 + sway(u, .03, .1), .60 + .02 * wave(u, 2), .15 + sway(u, .05, .3)), (.06, 0, -.02))


f.clip('idle', 2.2, loop=True, fn=idle, follow=FO)


def walk(p, t, u):
    walkfeet(p, u, 1.1, .16, .58, 26); w = wave(u, 1); p.move('hips', y=-.045 + .035 * abs(np.sin(TAU * (u - .2))), x=.03 * np.cos(TAU * u)); p.rot('hips', 0, -9 * w, 5 * np.cos(TAU * u)); p.rot('chest', 8, 16 * w, -6 * np.cos(TAU * u)); p.rot('head', -6 + 3 * wave(u, 2), -8 * w, 0); p.rot('jaw', 4)
    reach(p, 'L', (-.44, .66 + .05 * abs(w), .10 + .30 * w), (-.05, -.03, -.03 * w)); reach(p, 'R', (.46, .64 + .05 * abs(w), .10 - .30 * w), (.05, -.03, .03 * w))


f.clip('move', 1.0, loop=True, fn=walk, events=[(.02, 'step'), (.52, 'step')], follow=FO); f.clip('walk', 1.0, loop=True, fn=walk, events=[(.02, 'step'), (.52, 'step')], follow=FO)


def climb(p, t, u):                                                                                                               # faces the wall (it is at z = .45); one hand over the other
    a, b = .5 + .5 * np.sin(TAU * u), .5 - .5 * np.sin(TAU * u); ga, gb = max(0, np.cos(TAU * u)), max(0, -np.cos(TAU * u)); p.move('hips', y=.02 * wave(u, 2), x=.05 * wave(u, 1), z=.05); p.rot('hips', 8, 0, 8 * wave(u, 1)); p.rot('chest', 4, 0, -14 * wave(u, 1)); p.rot('head', -24, 20 * wave(u, 1, .1), 0)
    reach(p, 'L', (-.30, 1.36 + .44 * a, .40 - .14 * ga), (-.16, 0, -.05), tip=(0, .15, 1)); reach(p, 'R', (.30, 1.36 + .44 * b, .40 - .14 * gb), (.16, 0, -.05), tip=(0, .15, 1))
    for q, s, k, g in (('L', -1, b, gb), ('R', 1, a, ga)): p.move('foot' + q, x=s * .10, y=.06 + .32 * k, z=.17 - .08 * g); p.rot('foot' + q, -34)


f.clip('climb', .9, loop=True, fn=climb, events=[(.22, 'step'), (.67, 'step')], follow=FO, floor=None)
HOLE = V3(.10, .27, 1.02)                                                                                                          # where the plug goes into the ground


def tug(p, t, k, j=0.):                                                                                                           # leaning back against a stuck plug; j = the pull right now
    p.move('hips', y=-.16 * k - .03 * j, z=-.16 * k - .08 * j); p.rot('hips', -16 * k - 8 * j); p.rot('chest', 8 * k - 8 * j, -14 * k); p.rot('head', 16 * k + 6 * j, 10 * k, -6 * j); p.move('footL', x=-.08 * k, z=.24 * k); p.move('footR', x=.06 * k, z=.10 * k); p.rot('footL', -20 * k); p.rot('jaw', 14 * j + 6 * k); [p.rot(n, 26 * j) for n in ('lidL', 'lidR')]


def whip(p, t, u):
    c = key(t, (0, 0), (.16, -.4, 'out'), (.36, 1, 'back'), (.62, 1), (.80, 0, 'in')); s = key(t, (.62, 0), (.80, 1, 'in'), (1.4, 1)); g = key(t, (.62, 0), (.80, 1, 'snap'), (.95, 1), (1.4, 0))                    # wind-up, blow, follow-through
    tug(p, t, ramp(t, .95, 1.35)); p.rot('chest', -14 * c + 34 * g, 22 * c - 16 * g, -8 * c); p.rot('head', -4 * c - 16 * g, -16 * c + 10 * g); p.move('hips', y=-.05 * c - .14 * g, z=-.06 * c + .10 * g); p.rot('jaw', 22 * c + 16 * g); p.move('footL', z=.20 * g); p.move('footR', z=-.12 * g)
    if t < .80:
        w = ramp(t, .10, .36); a = TAU * 2.6 * max(0, t - .12) / .5; R0 = V3(.47, .60, .15); R1 = V3(.30 + .52 * np.sin(a), 2.12 + .10 * np.cos(a), -.05 + .52 * np.cos(a)); h = lerp(R0, R1, w); h = lerp(h, HOLE, s); reach(p, 'R', h, V3(.10, .20, 0) * w * (1 - s) + V3(0, .55, .10) * bump(s, 0, 1), tip=lerp(V3(np.cos(a), -.2, -np.sin(a)) * w + V3(0, -1, .2) * (1 - w), V3(0, -1, .1), s))
    else: reach(p, 'R', HOLE - V3(0, .02, 0) * bump(t, .8, .95), V3(.0, .10 * np.cos(t * 34) * ramp(t, 1.2, .8) + .06, 0), tip=(0, -1, .1))
    k = max(c, 0); reach(p, 'L', lerp(lerp((-.46, .62, .13), (-.62, 1.02, .30), k), (-.52, .78, -.24), max(g, ramp(t, .8, 1.) * (1 - ramp(t, 1.0, 1.3)))) if t < 1.3 else lerp((-.46, .62, .13), (.02, .98, .44), 0), (-.08, 0, -.04))


def lefthand(p, k): i = p.sk.i('armR'); a = p.world()[1][i]; reach(p, 'L', lerp((-.46, .62, .13), a + (HOLE - a) * .42 + V3(-.03, .05, 0), k), (-.10, -.06, .02), tip=lerp((0, -1, .2), (.9, -.2, .3), k))       # noqa: E302,E704


def stuck(p, t, u): j = max(0, wave(u, 2)) ** .7; tug(p, t, 1, j); p.move('hips', x=.02 * wave(u, 1)); reach(p, 'R', HOLE, (0, .05 * (1 - 2 * j), 0), tip=(0, -1, .1)); lefthand(p, 1)      # noqa: E302,E704


def whip2(p, t, u): whip(p, t, u); t > 1.0 and lefthand(p, ramp(t, 1.0, 1.35))                                                     # noqa: E302,E704


f.clip('whip', 1.4, fn=whip2, events=dict(step=.34, strike=.80), follow=FO); f.clip('stuck', 1.2, loop=True, fn=stuck, follow=FO)
def free(p, t, u):                                                                                                                # noqa: E302  plop: out it comes, he sits down nearly
    k = 1 - ramp(t, .22, .45); g = bump(t, .20, .85); tug(p, t, k, key(t, (0, 0), (.18, 1.3), (.24, 0))); p.rot('hips', -26 * g); p.move('hips', y=-.16 * g, z=-.16 * g); p.rot('head', 20 * g); p.rot('jaw', 26 * g); p.move('footL', z=.18 * g, y=.12 * bump(t, .24, .6)); h = lerp(HOLE, (.47, .60, .15), ramp(t, .22, .85)) + V3(.2, 1.05, -.35) * bump(t, .20, .8); reach(p, 'R', h, V3(.05, .1, 0) * g, tip=lerp((0, -1, .1), (.1, .8, -.4), g)); lefthand(p, k) if t < .22 else reach(p, 'L', lerp((-.46, .62, .13), (-.70, 1.25, .10), g), (-.08, 0, 0))


f.clip('free', .9, fn=free, events=dict(open=.22, land=.55), follow=FO)


def zap(p, t, u):                                                                                                                 # knocks the plugs together: everybody gets some, he most
    c = key(t, (0, 0), (.24, 1, 'back'), (.34, 1), (.40, 0, 'in')); z = ramp(t, .36, .42) * (1 - ramp(t, .74, .84)); n = np.sin(t * 118); m = np.sin(t * 81 + 1); p.move('hips', y=-.05 * c + .07 * z + .012 * n * z, x=.022 * m * z); p.rot('chest', -14 * c + 6 * n * z, 0, 8 * m * z); p.rot('head', -12 * z + 8 * m * z, 0, 12 * n * z); p.rot('jaw', 34 * z); [p.rot(e, -36 * z) for e in ('lidL', 'lidR')]; p.move('hat', y=.12 * z + .03 * n * z); p.rot('hat', 0, 0, 16 * m * z); p.size('eyeL', 1 + .35 * z); p.size('eyeR', 1 + .35 * z); p.move('footL', x=-.10 * z, y=.03 * max(0, n) * z); p.move('footR', x=.10 * z, y=.03 * max(0, -n) * z)
    A, B_ = V3(-.62, 1.30, .22), V3(-.13, 1.18, .52); w = ramp(t, 0, .2) * (1 - ramp(t, .82, 1.)); g = np.clip(1 - c, 0, 1) * (t > .24)
    for q, s in (('L', -1), ('R', 1)): h = lerp((s * .465, .61, .14), lerp(A * (-s, 1, 1), B_ * (-s, 1, 1), g) + V3(.02 * n, .02 * m, 0) * z, w); reach(p, q, h, (s * .10 * w, .02, -.05), tip=lerp((0, -1, .2), (-s, .05, .15), w))


f.clip('zap', 1.0, fn=zap, events=dict(strike=.42), follow=FO)


def spawn(p, t, u):                                                                                                               # slides down his own cable
    k = key(t, (0, 1), (.42, 0, 'in')); q = key(t, (.40, 0), (.50, 1, 'out'), (.95, 0, 'back')); p.move('root', y=2.4 * k); p.squash('hips', 1 - .16 * q); p.move('hips', y=-.20 * q); p.rot('chest', 20 * q); p.rot('head', -16 * k - 10 * q); p.move('footL', x=-.10 * q, y=.10 * (k > 0)); p.move('footR', x=.10 * q); w = 1 - ramp(t, .40, .75); reach(p, 'R', lerp((.47, .60, .15), (.10, 2.4 * k + 2.0, .14), w), (.08 * w, 0, 0), tip=lerp((0, -1, .2), (0, 1, 0), w)); reach(p, 'L', lerp((-.46, .62, .13), (-.62, 2.4 * k + 1.2, .1), w), (-.06, 0, 0)); p.move('hat', y=.10 * bump(t, .42, .7))


f.clip('spawn', 1.0, fn=spawn, events=dict(land=.42), follow=FO)


def base(p): reach(p, 'L', (-.46, .62, .13), (-.05, 0, -.02)); return reach(p, 'R', (.47, .60, .15), (.06, 0, -.02))                # noqa: E302,E704


def hurt(p, t, u): h = hit(u); p.rot('chest', -20 * h, 12 * h, 10 * h); p.rot('head', -20 * h, 0, 16 * h); p.rot('jaw', 30 * h); [p.rot(n, 40 * h) for n in ('lidL', 'lidR')]; p.move('hat', y=.05 * h); p.move('hips', y=-.04 * h, z=-.05 * h); reach(p, 'L', V3(-.46, .62, .13) + V3(-.16, .32, .10) * h, (-.05, 0, -.02)); reach(p, 'R', V3(.47, .60, .15) + V3(.18, .30, .06) * h, (.06, 0, -.02))      # noqa: E302,E704


f.clip('hurt', .25, fn=hurt, follow=FO)


def stun(p, t, u): p.move('hips', x=.07 * wave(u), y=-.06); p.rot('hips', 0, 0, -8 * wave(u)); p.rot('chest', 14, 10 * wave(u, 1, .2), 14 * wave(u, 1, .15)); p.rot('head', 14 * wave(u, 1, .3), 0, 22 * wave(u, 1, .25)); p.rot('jaw', 24); [p.rot(n, 24) for n in ('lidL', 'lidR')]; spin_eyes(p, u); reach(p, 'L', (-.40 + .1 * wave(u, 1, .1), .52, .20 + .08 * wave(u, 1, .3)), (-.03, -.04, 0)); reach(p, 'R', (.42 + .1 * wave(u, 1, .1), .50, .20 + .08 * wave(u, 1, .4)), (.03, -.04, 0))      # noqa: E302,E704


f.clip('stun', 1.6, loop=True, fn=stun, follow=FO)


def taunt(p, t, u):                                                                                                               # looks at a wrist without a watch, shrugs: not today
    a = bump(u, .02, .55); b = bump(u, .45, 1.); p.rot('head', 22 * a - 10 * b, -20 * a, 14 * b); p.rot('chest', 4 * a - 6 * b); p.move('hips', y=-.03 * b); p.rot('jaw', 18 * b * abs(wave(u, 5))); reach(p, 'L', V3(-.46, .62, .13) + V3(.34, .52, .30) * a + V3(-.30, .62, .22) * b, (-.12 * a - .05, -.05 * b, 0), tip=lerp(lerp((0, -1, .2), (1, .2, .2), a), (-.5, .7, .4), b)); reach(p, 'R', V3(.47, .60, .15) + V3(.28, .62, .20) * b + V3(-.05, .1, .1) * a, (.06, -.05 * b, 0), tip=lerp((0, -1, .2), (.5, .7, .4), b)); p.rot('hat', -8 * b)


f.clip('taunt', 1.4, fn=taunt, follow=FO)


def die(p, t, u):                                                                                                                 # all tension goes out of the cable: a heap, the hat falls on top
    k = key(t, (.20, 0), (.70, 1, 'in'), (1.3, 1)); a = bump(t, 0, .30); p.rot('chest', -22 * a + 66 * k, 0, 16 * k); p.move('hips', y=.05 * a - .60 * k, z=-.05 * k); p.rot('hips', 0, 26 * k, 8 * k); p.size('chest', 1 + .15 * k, 1 - .35 * k, 1 + .15 * k); p.rot('head', -20 * a - 30 * k, 0, 24 * k); p.rot('jaw', 30 * a + 20 * k); [p.rot(n, 74 * ramp(t, .5, .75)) for n in ('lidL', 'lidR')]
    p.move('hat', y=.34 * bump(t, .1, .95) + .02); p.rot('hat', 0, 0, 40 * bump(t, .15, .95) - 14 * k); p.move('footL', x=-.22 * k, z=.10 * k); p.move('footR', x=.24 * k, z=-.06 * k); p.rot('footL', 0, -60 * k, 0); p.rot('footR', 0, 70 * k, 0); reach(p, 'L', lerp(V3(-.46, .62, .13) + V3(-.3, .7, 0) * a, (-.62, .10, .34), k), V3(-.06, .10 * k, 0), tip=lerp((0, -1, .2), (-.6, -.05, .8), k)); reach(p, 'R', lerp(V3(.47, .60, .15) + V3(.3, .8, 0) * a, (.66, .11, .24), k), V3(.06, .10 * k, 0), tip=lerp((0, -1, .2), (.9, -.05, .4), k))


f.clip('die', 1.3, fn=die, events=dict(land=.68), follow=[(['loop', 'loop1'], 2.2, .3)])
f.hit('chest', 'capsule', (.27, .78), (0, .06, -.02)); f.hit('head', 'sphere', .23, (0, .19, .02), 'soft'); f.hit('hips', 'box', (.52, .30, .42), (0, -.02, 0)); f.hit('handR', 'sphere', .21, (0, -.12, .03), 'weak'); f.hit('handL', 'sphere', .18, (0, -.12, .03)); f.hit('foreR', 'capsule', (.10, .5), (.03, -.16, .04)); f.hit('footL', 'box', (.24, .62, .36), (0, .20, .02)); f.hit('footR', 'box', (.24, .62, .36), (0, .20, .02))
f.point('mouth', 'jaw', (0, 1.50, .24), model=True); f.point('plug', 'handR', (.45, .30, .22), model=True); f.point('handL', 'handL', (-.45, .30, .22), model=True); f.point('handR', 'handR', (.45, .30, .22), model=True); f.point('weak', 'handR', (.45, .44, .20), model=True)

if __name__ == '__main__': f.main()
