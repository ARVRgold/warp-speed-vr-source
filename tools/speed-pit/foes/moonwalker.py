"""MOONWALKER: a full moon in shorts, white socks and polished loafers. Glides up to you backwards, ever so smooth: from behind he is nothing but rock and suspenders. Then the spin, the kick,
and a glowing man-in-the-moon face that is very, very pleased with itself."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f6 import *                                                                                                                 # noqa: F401,F403

C = V3(0, 1.30, 0); R0 = .57; ST = 1.04
f = Foe('moonwalker', 'MOONWALKER', 'One small step. Backwards.', floor=FLOOR, size=2.0, radius=.60, height=2.0, tex=1024, pen=.0068, accent='#ffe86a', stats=dict(hp=220, speed=1.8), stride=ST, aim='moon', aimLimit=(40, 20), outline=1.1, pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .74, 0)); f.bone('moon', 'hips', C); f.bone('jaw', 'moon', (0, 1.14, .32)); f.bone('tongue', 'jaw', (0, 1.12, .40)); f.bone('flag', 'moon', (.16, 1.84, -.06)); f.bone('flag1', 'flag', (.18, 2.02, -.08)); f.bone('quiff', 'moon', (0, 1.80, .26)); f.bone('quiff1', 'quiff', (0, 1.92, .40))
for s, q in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + q, 'moon', V3(-.53, 1.20, 0) * m); f.bone('fore' + q, 'arm' + q, V3(-.74, .98, .02) * m); f.bone('hand' + q, 'fore' + q, V3(-.80, .76, .14) * m); f.bone('fing' + q, 'hand' + q, V3(-.80, .70, .22) * m); f.bone('brow' + q, 'moon', V3(-.19, 1.58, .47) * m)
    f.bone('leg' + q, 'hips', V3(-.17, .68, 0) * m); f.bone('shin' + q, 'leg' + q, V3(-.18, .40, .03) * m); f.bone('foot' + q, 'shin' + q, V3(-.18, .10, .0) * m); f.bone('toe' + q, 'foot' + q, V3(-.18, .035, .13) * m)

# ---- the moon: rock behind, a face in front, crescent in profile
S = Sculpt(res=.0165, zone='rock', bone='moon'); S.add(ell(C, (R0, .55, .53)))
S.add(ell((0, 1.63, .30), (.36, .20, .26)), .10, 'face', 'moon').add(ell((0, 1.40, .36), (.41, .30, .20)), .08, 'face', 'moon').pair(ell((-.27, 1.29, .38), (.15, .12, .14)), .07, 'face', 'moon').add(ell((0, .99, .40), (.17, .12, .20)), .10, 'face', 'jaw').add(cone((0, .97, .48), (0, .985, .60), .085, .060), .06, 'face', 'jaw').add(ell((0, 1.10, .37), (.345, .13, .185)), .06, 'face', 'jaw')
S.add(cone((0, 1.44, .52), (0, 1.35, .68), .050, .086), .05, 'nose', 'moon')
S.cut(tube([(-.255, 1.27, .50), (-.15, 1.175, .56), (0, 1.145, .59), (.15, 1.175, .56), (.255, 1.27, .50)], [.010, .042, .056, .042, .010], 14), .012, 'maw', 'moon')
CRB = [((-.55, .35, -.75), .135), ((.40, .62, -.68), .100), ((.62, .02, -.78), .150), ((-.10, -.05, -1.), .110), ((-.85, -.05, -.45), .095), ((.10, .85, -.50), .075), ((.92, .30, -.15), .090), ((-.80, .60, .0), .080), ((-.35, -.45, -.85), .070)]
for d, r in CRB: d = V3(*d) / np.linalg.norm(d); p = C + d * (R0, .55, .53); S.add(torus(p - d * .008, r, r * .20), .025, 'rock', 'moon') if False else S.add(torus((0, 0, 0), r, r * .22).at(p - d * .006, R=look(d)), .03, 'rock', 'moon').cut(ell((0, 0, 0), (r * .86, r * .42, r * .86)).at(p + d * r * .12, R=look(d)), .018, 'pit')
f.sculpt('moon', S, tris=1560, weights=Soft(.07), dens=1.15)
f.add('teeth', teeth([(-.195, 1.250, .505), (-.09, 1.207, .575), (.09, 1.207, .575), (.195, 1.250, .505)], 6, .060, (0, -1, .1), .034, jitter=.08, sharp=False, k=5, shrink=.25), 'tooth', 'moon', line=.6, contact=.4); f.add('tongue', globe((.0, 1.105, .455), (.120, .034, .100), 10, 6, (8, 0, 0)), 'tongue', 'tongue', line=.6, contact=.3)
f.eye('eyeL', (-.175, 1.462, .478), .122, 'moon', deg=(-4, -9, 0), iris='#2a9aff', pupil=.34, irisr=.58, lid='#b088f0', lidopen=34, lidtilt=7, glow=.75, n=11, dens=1.3)
f.add('browL', pipe([(-.330, 1.610, .470), (-.21, 1.680, .535), (-.070, 1.625, .580)], [.016, .036, .024], 6, 6), 'hair', 'browL', line=.6, contact=.4); f.mirror('browL')
Q = lambda x, k: [(x, 1.76, .20), (x * 1.1, 1.90 + .02 * k, .30), (x * .9, 1.93 + .03 * k, .46), (x * .5, 1.80 + .02 * k, .56), (x * .4 + .03, 1.765, .50)]      # noqa: E731   moon dust, combed and set
f.add('quiff', merge(*[pipe(Q(x, k), [.085, .095, .080, .050, .018], 6, 8, flat=1.05) for x, k in ((-.13, 0), (.0, 1), (.13, 0))]), 'hair', Chain(['quiff', 'quiff1'], (0, 1.80, .55), .8), contact=.6, wobble=.12)

# ---- shorts, suspenders, legs, socks, loafers
S = Sculpt(res=.016, zone='shorts', bone='hips'); S.add(ell(C + (0, -.02, 0), (.612, .585, .572))).keep(plane((0, 1, 0), 1.015), .01).cut(plane((0, -1, 0), -.62) if False else ell((0, 5, 0), (.1, .1, .1)), 0.).pair(cone((-.17, .84, 0), (-.185, .57, .0), .205, .175), .05, 'shorts', 'legL')
S.cut(cyl((-.186, .47, 0), .150, .20), .008, 'dark', 'legL').cut(cyl((.186, .47, 0), .150, .20), .008, 'dark', 'legR').keep(plane((0, -1, 0), -.555), .006); f.sculpt('shorts', S, tris=600, weights=Soft(.09), dens=.95)
f.add('waist', pipe([(np.sin(a) * .555, 1.015, np.cos(a) * .520) for a in np.arange(22) / 22 * TAU], .030, 5, 22, closed=True, flat=.8), 'belt', 'hips', contact=.5)
STR = lambda x: [(x * .75, 1.02, .535), (x * 1.0, 1.18, .60), ]                                                                   # noqa: E731
def onball(d, k=1.022): d = V3(*d) / np.linalg.norm(d); return C + d * (R0 * k, .55 * k, .53 * k)                                  # noqa: E302,E731
f.add('braceL', pipe([onball(d) for d in ((-.62, -.50, .62), (-.78, -.02, .62), (-.80, .45, .40), (-.62, .80, .0), (-.40, .72, -.55), (-.12, .28, -.95), (.18, -.18, -1.), (.36, -.52, -.80))], .030, 5, 15, flat=.34, up=(-1, .4, 0), cap='flat'), 'belt', 'moon', contact=.6, dens=.8); f.mirror('braceL')
f.add('buttonL', same([turned([(0, 0), (.048, 0), (.052, .012), (.036, .022), (0, .018)], 10, at=onball(d, 1.05), axis=V3(*d)) for d in ((-.62, -.44, .62), (.36, -.46, -.80))]), 'gold', 'hips', contact=.4); f.mirror('buttonL')
LW = lambda V: (lambda a, b: dict(legL=a, shinL=(1 - a) * b, footL=(1 - a) * (1 - b)))(ss(.34, .46, V[:, 1]), ss(.08, .15, V[:, 1]))        # noqa: E731
f.add('legL', pipe([(-.182, .62, .0), (-.182, .50, .01), (-.181, .40, .02), (-.180, .28, .01)], [.082, .076, .070, .068], 8, 8, cap='flat'), 'skin', LW, contact=.4)
f.add('sockL', pipe([(-.180, .335, .012), (-.180, .27, .010), (-.180, .20, .006), (-.180, .13, .0), (-.180, .075, .02)], [.090, .084, .080, .078, .084], 9, 6, cap='flat'), 'sock', LW, contact=.4); f.add('sockrL', ring((-.180, .330, .012), .083, .021, 12, 5), 'sock', 'shinL', contact=.4)
B = Sculpt(res=.0115, zone='shoe', bone='footL'); B.add(ell((-.180, .070, -.02), (.098, .068, .115))).add(ell((-.182, .058, .135), (.100, .052, .150)), .05, 'shoe', 'toeL').cut(ell((-.180, .150, -.01), (.082, .070, .100)), .01).keep(plane((0, -1, 0), -.022), .004); f.sculpt('shoeL', B, tris=270, weights=Soft(.06), dens=1.2)
f.add('soleL', plate([(-.092, -.115), (-.060, -.145), (.060, -.145), (.092, -.115), (.090, .02), (.108, .14), (.090, .245), (.030, .292), (-.030, .292), (-.090, .245), (-.108, .14), (-.090, .02)], .026, .006, deg=(90, 0, 0), at=(-.181, .013, .0)), 'sole', lambda V: dict(footL=1 - ss(.07, .14, V[:, 2]), toeL=ss(.07, .14, V[:, 2])), contact=.4)
f.add('tassL', merge(rounded((.150, .022, .050), .009, at=(-.181, .118, .105), deg=(26, 0, 0)), *[horn((-.181 + s * .022, .124, .118), (-.181 + s * .050, .104, .185), .017, (0, .01, 0), 5, 3) for s in (-1, 1)]), 'gold', 'toeL', contact=.4, line=.7); f.mirror('legL', 'sockL', 'sockrL', 'shoeL', 'soleL', 'tassL')

# ---- arms
f.add('armL', pipe([(-.47, 1.22, .0), (-.60, 1.15, .0), (-.74, .98, .02), (-.79, .86, .08), (-.80, .77, .135)], [.066, .060, .058, .054, .056], 8, 12, cap='flat'), 'skin', Chain(['armL', 'foreL', 'handL'], (-.8, .7, .25), .7), contact=.5)
f.add('cuffL', turned([(0, -.030), (.068, -.030), (.078, -.018), (.078, .018), (.068, .030), (0, .030)], 11, at=(-.797, .800, .118), axis=(-.1, -.8, .55)), 'sock', 'handL', contact=.4)
G = Sculpt(res=.0125, zone='skin', bone='handL'); G.add(ell((-.802, .715, .205), (.066, .074, .066), (-38, 0, 0))).add(tube([(-.755, .735, .205), (-.712, .745, .245), (-.700, .735, .290)], [.032, .030, .022], 7), .02)
for x in (-.848, -.803, -.760): G.add(tube([(x, .700, .255), (x, .672, .312), (x + .002, .625, .335)], [.031, .030, .024], 7), .012, 'skin', 'fingL')
f.sculpt('handL', G, tris=210, weights=Soft(.03), contact=.3); f.mirror('armL', 'cuffL', 'handL')

# ---- somebody was here before
f.add('pole', pipe([(.16, 1.82, -.06), (.20, 2.13, -.09)], .0110, 5, 2, cap='flat'), 'gold', 'flag', contact=.4); f.add('flag', sheet(lambda u, v: np.stack([.198 + .235 * u, 2.12 - .150 * v - .03 * u, -.09 + .020 * np.sin(u * 6)], 1), 6, 3, .012), 'flag', Chain(['flag', 'flag1'], (.42, 2.05, -.09), .9), wobble=.5, contact=.3)

f.coat('rock', '#8f88d8', shade='#3a2f8a', hi='#dcd8ff', rim='#5a9aff', shine=.03, grime=0, scuff=.25, dots=.9); f.coat('pit', '#5a50b0', shade='#2a2070', hi='#8a80e0', light=.2, ao=.5, **N0); f.coat('face', '#fff0b0', shade='#d88a6a', hi='#ffffff', shine=.18, glow=.45, dots=.8, solid=.25, ao=.55, **N0); f.coat('nose', '#ffd878', shade='#d8704a', hi='#fff8d0', shine=.4, glow=.45, **N0)
f.coat('maw', '#7a1a4a', shade='#40082c', light=0, ao=.3, crease=0, **N0); f.coat('tooth', '#ffffff', shade='#c8b8f0', shine=.6, glow=.5, ao=.1, **N0); f.coat('tongue', '#ff6a8a', shade='#b01a5a', shine=.4, ao=.2, glow=.15, **N0); f.coat('hair', '#5a3ae0', shade='#281478', hi='#c0a8ff', shine=.45, glow=.08, **N0)
f.coat('shorts', '#ff5a2e', shade='#a01648', hi='#ffc08a', shine=.05, dots=.8, grime=.05, scuff=.05); f.coat('dark', '#5a0e38', shade='#38082a', light=0, crease=0, **N0); f.coat('belt', '#18c8b8', shade='#0c6a8a', hi='#c0fff0', shine=.2, **N0); f.coat('gold', '#ffcf3a', shade='#b8561c', hi='#fffac0', shine=.6, **N0)
f.coat('skin', '#c8c0ff', shade='#5a50b8', hi='#ffffff', shine=.05, dots=.8, **N0); f.coat('sock', '#ffffff', shade='#a098e0', hi='#ffffff', glow=.30, **N0); f.coat('shoe', '#6a2ae0', shade='#2c0c80', hi='#e0c8ff', shine=.8, **N0); f.coat('sole', '#ffb85a', shade='#a0482a', **N0); f.coat('flag', '#ff3a78', shade='#980c50', hi='#ffc0d4', glow=.15, **N0)
quiet(f, 'eyeL', 'eyeR', 'lidL', 'lidR')
for z in ('lidL',): f.coats_[z].glow = .3


@f.under
def pattern(t):
    P = t.P; m = t.at('rock'); n = t.noise(3.2, 3, 4); t.fill(m * t.edge(.44 - n) * .8 * (n > 0) * ss(.44, .46, n) * 0, '#7a70c8'); t.fill(m * ss(.60, .62, n), '#7068c0'); t.fill(m * ss(.36, .34, n), '#aaa4f0'); t.spots(60, (.008, .020), '#5a50b0', on='rock', seed=3)
    fa = t.at('face'); craters(t, fa, C, R0, [((-.42, .72, .62), .050), ((.30, .86, .55), .036), ((.62, .32, .72), .030), ((-.62, .05, .78), .026)], '#e8b878', '#fffbe0'); t.fill(fa * ss(.13, .03, np.linalg.norm((np.abs(P[:, 0]) - .29, P[:, 1] - 1.29, (P[:, 2] - .50) * .6), axis=0)), '#ff9a6a')
    s = t.at('sock'); t.fill(s * (np.abs(np.mod(P[:, 1], .026) - .013) < .0030) * (P[:, 1] > .1), '#c0b8ec'); g = t.at('shorts'); t.fill(g * t.edge(np.abs(P[:, 1] - .592) - .013), '#ffd23a'); a = np.arctan2(P[:, 0], P[:, 2]); t.fill(g * t.edge(np.abs(np.abs(P[:, 0]) - .330) - .010 - 1. * (P[:, 1] > .98)) * (P[:, 1] < .95), '#ffd23a'); b = t.at('belt'); 
    r = t.at('hair'); t.fill(r * t.bands(P[:, 0] + .1 * P[:, 1], .045, .24), '#8a6aff')


@f.over
def ink(t):
    t.decal((.315, 2.04, -.09), (0, 0, 1), .20, lambda cv: [cv.put(cv.mask(ellipse((dx, dy), w, h, -8)), '#fff4d0') for dx, dy, w, h in ((-6, 8, 11, 17), (-3, -18, 8, 9))], on='flag', depth=.06, back=True)
    for s in (-1, 1): t.stroke([(s * .262, 1.30, .50), (s * .318, 1.29, .45), (s * .345, 1.24, .40)], .0070, '#b8501c', on='face')
    t.stroke([(-.04, .945, .66), (.0, .930, .665), (.04, .945, .66)], .0065, '#b8501c', on='face'); t.stitch([(-.42, .86, -.36), (-.42, .74, -.34), (-.30, .66, -.36), (-.18, .74, -.45), (-.18, .86, -.48)], on='shorts', color='#ffd23a', w=.006)


# ================================================================================================ moves
FO = [(['flag', 'flag1'], 3.2, .2, .8), (['quiff', 'quiff1'], 4.2, .25, .5)]
def lids(p, a, b=0.): [p.rot('lid' + q, a) for q in 'LR']; return p                                       # noqa: E302
def brows(p, y, z=0.): [(p.move('brow' + q, y=y), p.rot('brow' + q, 0, 0, z * s)) for q, s in (('L', 1), ('R', -1))]; return p    # noqa: E302


def feet(p, L, R, tL=0., tR=0.):
    """Ankles to (x, y, z) from their places, tL and tR = degrees the heel is up (toes stay on the floor)."""
    for q, s, o, h in (('L', -1, L, tL), ('R', 1, R, tR)):
        a = np.radians(h); lift = .13 * np.sin(a) + .10 * (np.cos(a) - 1); p.ik('leg' + q, 'shin' + q, 'foot' + q, V3(s * .18 + o[0], .10 + o[1] + lift, o[2] + .13 * (1 - np.cos(a)) + .09 * np.sin(a)), (s * .15, 0, 1), flat=False); p.face('foot' + q, None, h, s * (o[3] if len(o) > 3 else 6), 0); p.face('toe' + q, None, h * .15 if o[1] < .01 else h, s * (o[3] if len(o) > 3 else 6), 0)
    return p


def arm(p, q, target, curl=0., pole=None):
    s = -1 if q == 'L' else 1; p.ik('arm' + q, 'fore' + q, 'hand' + q, V3(*target), pole or (s * 1., .1, -.7), flat=False); p.rot('fing' + q, curl); return p


def at(p, s, x, y, z): return p.where('moon', V3(s * x, y, z))


def idle(p, t, u):                                                                                                                # taps along with music only he can hear
    b = abs(wave(u, 1)); p.move('hips', y=-.055 + .03 * b, x=.03 * wave(u, 1, .25)); p.rot('hips', 0, 0, 4 * wave(u, 1, .25)); p.rot('moon', 3 * wave(u, 2), 7 * wave(u, 1, .1), -5 * wave(u, 1, .30)); p.squash('moon', 1 + .015 * wave(u, 2)); feet(p, (-.03, 0, .04, 14), (.05, 0, .02, 16), 0, 26 * max(0, wave(u, 2)))
    arm(p, 'L', at(p, -1, .74, .84, .10) + (0, .03 * wave(u, 2), 0)); arm(p, 'R', at(p, 1, .80, 1.10, .34) + (0, .05 * wave(u, 2, .2), 0), 40 * max(0, wave(u, 2))); p.rot('jaw', 3 + 4 * wave(u, 1)); lids(p, 6); blink(p, u, .60, .67, 60); brows(p, .012 * wave(u, 2))


f.clip('idle', 1.8, loop=True, fn=idle, follow=FO)


def glide(p, t, u):
    """Backwards along -z. The foot on its toe stands still on the floor (so it wanders forward under him), the flat one slides back; ST meters per loop."""
    Rr = ST / 4; F = {}
    for q, ph in (('L', 0.), ('R', .5)): w = (u + ph) % 1.; F[q] = ((0, 0, -Rr + ST * w), 42 * np.sin(np.pi * min(w * 2 * 1.05, 1)) ** .45) if w < .5 else ((0, 0, Rr - ST * (w - .5)), 0.)
    c = np.cos(TAU * u); p.move('hips', y=-.085, z=-.03); p.rot('hips', 7, 9 * c, 0); p.rot('moon', 6, -7 * c, 3 * wave(u, 1)); p.move('moon', z=.05 * np.sin(TAU * 2 * u)); feet(p, F['L'][0], F['R'][0], F['L'][1], F['R'][1])
    arm(p, 'L', at(p, -1, .72, .82, .26 * c)); arm(p, 'R', at(p, 1, .72, .82, -.26 * c)); lids(p, 22); p.rot('jaw', 4); brows(p, .02)


f.clip('glide', 1.0, loop=True, fn=glide, follow=FO)


def walk(p, t, u):
    b = abs(np.sin(TAU * (u - .28))); p.move('hips', y=-.07 + .05 * b); p.rot('hips', 6, -10 * wave(u), 5 * np.cos(TAU * (u - .28))); p.rot('moon', 4, 10 * wave(u), -5 * np.cos(TAU * (u - .28))); Z = {}
    for q, ph in (('L', 0.), ('R', .5)): z, y, on = stride(u, ST, .16, .56, ph); Z[q] = ((0, y, z), 0 if on else 24 * np.sin(np.pi * min(y / .16, 1) * .5))
    feet(p, Z['L'][0], Z['R'][0], Z['L'][1], Z['R'][1]); arm(p, 'L', at(p, -1, .74, .86, .10 - .28 * wave(u))); arm(p, 'R', at(p, 1, .74, .86, .10 + .28 * wave(u))); p.rot('jaw', 6 + 4 * wave(u, 2)); lids(p, 4)


f.clip('move', .9, loop=True, fn=walk, events=[(.02, 'step'), (.47, 'step')], follow=FO)


def spin(p, t, u):
    """One and a half turns on one toe. Ends looking the other way: the game then turns him by 180 degrees and plays kick, face or idle."""
    a = 540 * key(t, (0, -.0), (.12, -.05, 'out'), (.52, 1.02, 'ease'), (.60, 1)); k = bump(t, .08, .60) ** .6 if .08 < t < .6 else 0.; p.turn('root', rot((0, a, 0))); p.move('hips', y=-.12 * bump(t, 0, .22) + .10 * k - .05); p.squash('moon', 1 + .07 * k); feet(p, (.12 * k, .22 * k, .06 * k, 20), (-.14 * k, 0, 0, 0), 30 * k, 50 * k); arm(p, 'L', lerp(at(p, -1, .74, .86, .10), at(p, -1, .28, 1.02, .66), k)); arm(p, 'R', lerp(at(p, 1, .74, .86, .10), at(p, 1, .28, .92, .70), k)); lids(p, 30 * k); p.rot('jaw', 4)


f.clip('spin', .6, fn=spin, events=dict(turn=.52), follow=[(['flag', 'flag1'], 3.2, .3, .5)])


def kick(p, t, u):
    a = key(t, (0, 0), (.12, 1, 'out'), (.25, 0, 'in')); k = key(t, (.10, 0), (.25, 1, 'in'), (.36, .94), (.70, 0)); p.move('hips', y=-.12 * a - .02 + .05 * k, z=-.08 * a + .12 * k); p.rot('hips', 12 * a - 24 * k, 16 * a - 20 * k); p.rot('moon', 8 * a - 8 * k, -8 * a + 14 * k, -8 * k); L = (-.02, 0, -.02 + .04 * k, 14); H = p.where('hips'); T = lerp(lerp(V3(.0, 0, .02), V3(.02, .22, -.42), a), V3(-.06, 1.02, .98), k); feet(p, L, (*T, 0), 26 * k, 60 * a - 70 * k)
    arm(p, 'L', at(p, -1, .82, 1.10 + .30 * k, .30 * a - .30 * k)); arm(p, 'R', at(p, 1, .82, 1.02 + .40 * k, -.36 * k)); p.rot('jaw', 6 + 22 * k); lids(p, -12 * k); brows(p, .05 * k)


f.clip('kick', .7, fn=kick, events=dict(strike=.25), follow=FO)


def face(p, t, u):                                                                                                                # the spin was one turn too many: he looks at you with nothing in his way
    p.move('hips', y=-.07, x=.05 * wave(u, 1)); p.rot('hips', 6 * wave(u, 1, .25), 0, 8 * wave(u, 1)); p.rot('moon', 8 + 6 * wave(u, 1, .4), 0, 10 * wave(u, 1, .15)); feet(p, (-.10, 0, .05, 24), (.10, 0, -.02, 24), 14 * max(0, wave(u, 1)), 14 * max(0, -wave(u, 1))); arm(p, 'L', at(p, -1, .95, .98, .12) + (0, .12 * wave(u, 1, .2), 0), -10); arm(p, 'R', at(p, 1, .95, .98, .12) + (0, -.12 * wave(u, 1, .2), 0), -10); spin_eyes(p, u, 24, 2); lids(p, -8, -6); brows(p, .05, -14); p.rot('jaw', 20 + 5 * wave(u, 2)); p.move('tongue', z=.05, y=-.01); p.size('moon', 1.03)


f.clip('face', 1.4, loop=True, fn=face, follow=FO); f.clip('stun', 1.4, loop=True, fn=face, follow=FO)


def bow(p, t, u):
    k = key(t, (0, 0), (.45, 1, 'back'), (.95, 1), (1.4, 0)); p.move('hips', y=-.10 * k - .03, z=-.12 * k); p.rot('hips', 26 * k); p.rot('moon', 26 * k); feet(p, (-.02, 0, .22 * k, 10), (.02, 0, -.16 * k, 26), 0, 34 * k); arm(p, 'L', lerp(at(p, -1, .74, .86, .10), at(p, -1, .10, 1.02, .66), k), pole=(-1, -.4, 0)); arm(p, 'R', lerp(at(p, 1, .74, .86, .10), at(p, 1, .98, 1.55, -.30), k)); lids(p, 60 * k); p.rot('jaw', 4 + 6 * k)


f.clip('bow', 1.4, fn=bow, follow=FO)
f.clip('spawn', 1.1, fn=lambda p, t, u: (lambda k: (p.turn('root', rot((0, 180 + 180 * ramp(t, .55, .95), 0))), p.move('root', z=1.5 * (1 - ramp(t, 0, .62)), y=0), p.move('hips', y=-.09 + .05 * bump(t, .55, .95)), p.rot('hips', 7 * (1 - k)), feet(p, (0, 0, .20 * (1 - k)), (0, 0, -.20 * (1 - k)), 0, 40 * (1 - k)), arm(p, 'L', at(p, -1, .74, .86, .10 + .2 * (1 - k))), arm(p, 'R', at(p, 1, .74 + .1 * k, .86 + .3 * bump(t, .7, 1.1), .10)), lids(p, 6 + 16 * bump(t, .7, 1.1))))(ramp(t, .5, .9)), events=dict(land=.90), follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (idle(p, 0, 0), p.rot('moon', -16 * hit(u), 0, 8 * hit(u)), p.squash('moon', 1 - .10 * hit(u)), p.rot('jaw', 22 * hit(u)), lids(p, 60 * hit(u)), brows(p, .04 * hit(u), -16 * hit(u))), follow=FO)


def taunt(p, t, u):                                                                                                               # up on his toes, chin high, one finger to the stars
    k = key(t, (0, 0), (.10, -.25, 'out'), (.32, 1, 'back'), (1.1, 1), (1.4, 0)); a, d = max(k, 0), max(-k, 0); p.move('hips', y=-.05 - .25 * d + .105 * a); p.rot('hips', -8 * a, 0, -8 * a); p.rot('moon', -10 * a, 14 * a, 14 * a); feet(p, (.04, 0, .02, 0), (-.04, 0, .06, 0), 62 * a, 62 * a); arm(p, 'R', lerp(at(p, 1, .74, .86, .10), at(p, 1, .74, 1.98, .02), a), 0, (1, 0, -.2)); arm(p, 'L', lerp(at(p, -1, .74, .86, .10), at(p, -1, .50, .84, .44), a), 30, (-1, -.2, -.4)); lids(p, 34 * a); brows(p, .03 * a); p.rot('jaw', 4 + 10 * a)


f.clip('taunt', 1.4, fn=taunt, follow=FO)


def die(p, t, u):                                                                                                                 # leans back, further, further than anybody should, and goes over like a gong
    w = key(t, (0, 0), (.55, 18, 'out'), (1.02, 88, 'in'), (1.14, 82, 'out'), (1.28, 87, 'in')); M = rot((-w, 0, 0)); c = V3(0, .02, -.05); p.turn('root', M); p.move('root', *(c - M @ c)); b = ramp(t, .8, 1.02); p.move('root', y=.10 * b); p.move('hips', y=-.05); feet_free = 1 - b
    [p.rot('leg' + q, -60 * b * (1 if q == 'L' else .6), 0, s * 14 * b) for q, s in (('L', -1), ('R', 1))]; [p.rot('shin' + q, 40 * b) for q in 'LR']; f_ = 260 * t; [arm(p, q, at(p, s, .86, 1.10 + .24 * np.sin(np.radians(f_ + 180 * (s > 0))) * (1 - b) + .30 * b, .30 * np.cos(np.radians(f_)) * (1 - b) - .30 * b)) for q, s in (('L', -1), ('R', 1))]; lids(p, -14 + 100 * ramp(t, 1.0, 1.25)); brows(p, .05 * (1 - b), -14); p.rot('jaw', 24 * ramp(t, 0, .3)); p.move('tongue', z=.05 * b)


f.clip('die', 1.4, fn=die, events=dict(land=1.02), follow=FO, floor='above')
f.hit('moon', 'box', (1.16, 1.06, .72), (0, .0, -.20), 'armor'); f.hit('moon', 'sphere', .40, (0, .05, .26), 'weak'); f.hit('hips', 'box', (.92, .44, .76), (0, -.02, 0)); f.hit('footL', 'box', (.24, .44, .46), (0, .10, .07)); f.hit('footR', 'box', (.24, .44, .46), (0, .10, .07)); f.hit('handL', 'sphere', .20, (0, .02, .06)); f.hit('handR', 'sphere', .20, (0, .02, .06)); f.hit('quiff', 'sphere', .20, (0, .08, .14))
f.point('mouth', 'jaw', (0, 1.17, .62), model=True); f.point('face', 'moon', (0, 1.40, .62), model=True); f.point('foot', 'footR', (.18, .05, .20), model=True)

if __name__ == '__main__': f.main()
