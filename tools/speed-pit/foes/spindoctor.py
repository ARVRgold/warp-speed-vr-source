"""SPIN DOCTOR: a record for a rotor, a phonograph needle for a nose, a bedside manner for sale. Winds the fallen up again. Proud of: never having lost a patient for longer than ten seconds. Hit: the record skips."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3a import *                                                                                                                # noqa: F401,F403
from foekit import about                                                                                                          # noqa: F401

f = Foe('spindoctor', 'SPIN DOCTOR', 'Nobody died. They took a creative pause.', floor=3, size=.8, radius=.38, height=.94, tex=1024, pen=.0046, accent='#b8f52a', stats=dict(hp=130, speed=3.2), stride=.5, aim='head', aimLimit=(50, 30), outline=.75, pitch=6, ground=False)
DC, TILT = V3(0, .742, -.040), (7, 0, 0); DN = rot(TILT) @ V3(0, 1, 0)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .34, 0)); f.bone('head', 'body', (0, .40, 0)); f.bone('mast', 'head', (0, .600, -.020)); f.bone('disc', 'mast', DC); f.bone('cap', 'mast', DC + DN * .03)
f.bone('jaw', 'head', (0, .432, .02)); f.bone('nose', 'head', (0, .478, .15)); f.bone('nose1', 'nose', (0, .455, .30)); f.bone('hem', 'body', (0, .24, 0)); f.bone('browL', 'head', (-.07, .60, .12)); f.bone('browR', 'head', (.07, .60, .12))
SH, EL, HA = V3(-.115, .345, .02), V3(-.215, .275, .03), V3(-.275, .175, .09)
for s, S_ in ((-1, 'L'), (1, 'R')): m = V3(-s, 1, 1); f.bone('arm' + S_, 'body', SH * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('hand' + S_, 'fore' + S_, HA * m)
f.bone('st0', 'body', (.030, .235, .165)); f.bone('st1', 'st0', (.034, .165, .180)); f.bone('st2', 'st1', (.034, .100, .180)); f.bone('bell', 'st2', (.034, .050, .180))

# ---- head and coat: a pawn
S = Sculpt(res=.0062, zone='skin', bone='head')
S.add(ell((0, .485, 0), (.158, .140, .150))).add(ell((0, .432, .065), (.118, .068, .098)), .04).cut(extrude((0, .428, .15), [(-.082, .030), (-.05, .008), (0, .001), (.05, .008), (.082, .030), (.070, -.012), (0, -.034), (-.070, -.012)], .07, .006), .006, 'maw')
f.sculpt('face', S, tris=720, weights=lambda V: (lambda j: dict(jaw=j, head=1 - j))(ss(.435, .415, V[:, 1]) * ss(.02, .07, V[:, 2])))
S = Sculpt(res=.0068, zone='coat', bone='body')
S.add(lathe((0, 0, 0), [(0, .395), (.095, .390), (.125, .350), (.140, .285), (.165, .210), (.205, .125), (.196, .118), (.150, .190), (0, .215)], .006)).add(torus((0, .378, .006), .098, .024, (12, 0, 0), .8), .008, 'collar')
S.cut(box((0, .17, .22), (.012, .10, .12), .008), .008, 'lining')
f.sculpt('coat', S, tris=560, weights=lambda V: (lambda k: dict(hem=k, body=1 - k))(ss(.27, .15, V[:, 1])), wobble=lambda V: .35 * ss(.22, .12, V[:, 1]))
f.add('pants', pipe([(0, .26, 0), (0, .16, -.005), (0, .095, -.01), (0, .045, .01)], [.095, .085, .060, .020], 9, 6), 'scrub', Chain(['body', 'hem'], (0, .02, 0), .8), line=.8, wobble=.3)
GX = np.linspace(-.054, .054, 6); f.add('teeth', same([rounded((.0195, .026, .016), .005, (0, x * 420, -x * 230), (x, .430 + x * x * 3.4, .160 - x * x * 5)) for x in GX]), 'tooth', 'head', line=.4, contact=0, dens=1.2)
f.eye('eyeL', (-.066, .518, .112), .060, 'head', deg=(-2, -8, 0), iris='#7a4dff', pupil=.42, irisr=.60, lid='#ff5a9a', lidopen=20, lidtilt=8, low='#ff5a9a', lowopen=40, both=False, glow=.35, dens=1.6, n=12); f.get('eyeL').contact = 0; f.eye('eyeR', (.066, .518, .112), .060, 'head', deg=(-2, 8, 0), iris='#7a4dff', pupil=.42, irisr=.60, lid='#ff5a9a', lidopen=20, lidtilt=-8, low='#ff5a9a', lowopen=40, both=False, glow=.35, dens=1.6, n=12); f.get('eyeR').contact = 0
for s, n in ((-1, 'L'), (1, 'R')): f.add('brow' + n, pipe([(s * .016, .574, .150), (s * .062, .600, .134), (s * .116, .580, .090)], [.010, .017, .008], 5, 5), 'hair', 'brow' + n, line=.6, contact=.4)
# head mirror: a chrome dish with a hole, a small green light looks through
MP, MN = V3(.030, .622, .128), (-32, 8, -6)
f.add('mirror', turned([(.018, .000), (.042, .003), (.066, .018), (.072, .025), (.068, .030), (.040, .015), (.016, .012), (.018, .000)], 16, edge=60).at(MP, R=rot(MN) @ rot((90, 0, 0))), 'chrome', 'head', line=.8, contact=.3, dens=1.2); f.add('lamp', globe(MP + rot(MN) @ V3(0, 0, -.006), (.025, .025, .018), 9, 5, MN), 'lamp', 'head', line=0, contact=0)
f.add('strap', pipe([(np.sin(a) * .160, .555 + .012 * np.cos(a), np.cos(a) * .148) for a in np.arange(12) / 12 * TAU], .0125, 4, 14, flat=.40, up=(0, 1, 0), closed=True), 'orange', 'head', line=.6, contact=.6)
# nose: a needle in its cartridge
f.add('cartridge', merge(rounded((.050, .044, .115), .012, (9, 0, 0), (0, .474, .205), 1.), pipe([(0, .478, .135), (0, .478, .165)], [.020, .024], 7, 2, cap='flat')), 'orange', 'nose', line=.8, contact=.7); f.add('needle', merge(pipe([(0, .464, .255), (0, .452, .310), (0, .440, .350)], [.014, .010, .007], 6, 4), horn((0, .443, .342), (0, .405, .415), .009, (0, .004, .006), 5, 3)), 'steel', Chain(['nose', 'nose1'], (0, .41, .42), .4), line=.8, contact=.4); f.add('drop', globe((0, .402, .418), (.016, .021, .016), 7, 5), 'lamp', 'nose1', line=.5, contact=0)
# rotor
f.add('mast', pipe([V3(0, .600, -.010), DC + DN * .01], [.026, .018], 8, 3, cap='flat'), 'chrome', 'mast', line=.7, contact=.6)
f.add('disc', turned([(0, -.010), (.16, -.010), (.372, -.012), (.385, -.004), (.385, .006), (.372, .014), (.36, .010), (.165, .010), (.155, .016), (0, .016)], 30, edge=99, zones=['vinyl'] * 7 + ['label'] * 2).at(DC, R=rot(TILT)), 'vinyl', 'disc', line=.9, contact=.3)
f.add('cap', turned([(0, .010), (.062, .010), (.072, .022), (.066, .050), (.044, .078), (.026, .086), (.030, .104), (.020, .120), (0, .124)], 14).at(DC, R=rot(TILT)), 'lamp', 'cap', line=.9, contact=.8)
# arms, gloves, stethoscope
f.add('armL', pipe([SH + (.04, .01, 0), SH, (SH + EL) / 2, EL, (EL + HA) / 2, HA + (.018, .022, -.012)], [.034, .038, .036, .036, .038, .048], 7, 8), 'coat', Chain(['armL', 'foreL', 'handL'], tuple(HA + (-.05, -.08, .05)), .7), line=.9)
S = Sculpt(res=.0060, zone='glove', bone='handL'); S.add(ell(HA + (-.004, -.012, .008), (.036, .040, .038))).add(torus(HA + (.012, .018, -.010), .026, .010, (30, 0, -30)), .004)
for a, b, r in (((-.012, -.030, -.012), (-.020, -.074, -.010), .0135), ((-.010, -.032, .012), (-.012, -.080, .018), .014), ((-.006, -.024, .034), (.002, -.066, .046), .013), ((.022, -.004, .022), (.046, -.030, .036), .0125)): S.add(cone(HA + a, HA + b, r, r * .95), .008)
f.sculpt('handL', S, tris=210, weights='handL', dens=1.1); f.mirror('armL', 'handL')
f.add('tubes', merge(*[pipe([(s * .090, .400, -.02), (s * .112, .370, .055), (s * .085, .310, .125), (.018 + s * .022, .255, .160), (.030, .225, .168)], .0095, 5, 9, cap='flat') for s in (-1, 1)]), 'tube', 'body', line=.7, contact=.5)
f.add('hose', pipe([(.030, .238, .164), (.034, .165, .180), (.034, .100, .180), (.034, .055, .180)], .0105, 6, 9, cap='flat'), 'tube', Chain(['st0', 'st1', 'st2'], (.034, .05, .18), .9), line=.7, contact=.3)
f.add('bell', turned([(0, -.020), (.044, -.020), (.054, -.008), (.050, .008), (.024, .014), (.016, .034), (0, .036)], 14, zones=['lamp', 'chrome', 'chrome', 'chrome', 'chrome', 'chrome']).at((.034, .024, .180), (-14, 0, 0)), 'chrome', 'bell', line=.8, contact=.3)

f.coat('skin', '#ff6aa6', shade='#a81f7a', hi='#ffd6e6', rim='#ffb03a', dots=.9, shine=.10, scuff=0, grime=0); f.coat('maw', '#5a0a3a', shade='#2a041c', light=0, scuff=0, grime=0); f.coat('tooth', '#ffffff', shade='#cdbcf6', shine=.3, scuff=0, grime=0, ao=.05, dots=.5, light=0, glow=.12); f.coat('hair', '#4a2a86', shade='#22104a', hi='#b9a2ff', scuff=0, grime=0)
f.coat('coat', '#ffffff', shade='#9d95dc', hi='#ffffff', dots=.8, scuff=0, grime=0, ao=.8); f.coat('collar', '#ffffff', shade='#9d95dc', scuff=0, grime=0); f.coat('lining', '#5a4ab0', light=0, scuff=0, grime=0); f.coat('scrub', '#35c9c0', shade='#17698c', hi='#c0fff2', scuff=0, grime=0); f.coat('chrome', '#cfd8ee', shine=.6, dots=0, solid=0, light=0, scuff=0, grime=0); f.coat('steel', '#f2f5ff', shade='#8b86c8', shine=.6, scuff=0, grime=0, ao=.4)
f.coat('lamp', ACID, shade='#4fae30', hi='#fbffe0', glow=.65, ao=.2, crease=0, scuff=0, grime=0, dots=.5, shine=.4); f.coat('orange', '#ff7420', shade='#a02a3a', hi='#ffd09a', shine=.3, scuff=0, grime=0); f.coat('vinyl', '#4b2a9c', shade='#24115c', hi='#9a78ff', shine=.32, dots=.4, light=0, scuff=0, grime=0, ao=.5); f.coat('label', '#ff3f98', shade='#96125f', hi='#ffc0de', light=0, scuff=0, grime=0, ao=.5); f.coat('tube', '#ff7420', shade='#a02a3a', hi='#ffd09a', shine=.3, scuff=0, grime=0); f.coat('glove', '#35c9c0', shade='#17698c', hi='#d0fff6', shine=.25, scuff=0, grime=0)
[f.coat(q + w, '#ff5a9a', shade='#a81f7a', scuff=0) for q in ('lid', 'low') for w in 'LR']


@f.under
def pattern(t):
    q = (t.P - DC) @ rot(TILT); r = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 0], q[:, 2]); v = t.at('vinyl') * t.at('disc'); w = np.maximum(np.cos((a - .6) * 2), 0) ** 7
    t.fill(v * ss(.55, .58, w), '#8f63ff'); t.fill(v * ss(.86, .88, w), '#ff8ad0'); t.fill(v * t.edge(np.abs(r - .270) - .008), '#ff3f98')
    l = t.at('label'); t.fill(l * (np.sin(a * 1. + r * 26) > .15), '#ffd21f'); t.fill(l * t.edge(np.abs(r - .150) - .006), '#ffffff')
    x, y, z = t.P.T; t.fill(t.at('skin') * t.edge(np.hypot((np.abs(x) - .100) / 1.1, y - .462) - .024) * (z > .05), '#ff3f7a'); h = t.at('cap'); t.fill(h * t.edge(np.abs(q[:, 1] - .036) - .008), '#ffffff')


@f.over
def drawings(t):
    chrome(t, t.at('chrome'), sky='#ffffff', mid='#b7a9f2', horizon='#2a1660', ground='#8f7ae6', deep='#3a2478'); x, y, z = t.P.T; q = (t.P - DC) @ rot(TILT); r = np.hypot(q[:, 0], q[:, 2]); v = t.at('vinyl') * t.at('disc')
    for rr in (.185, .205, .225, .247, .290, .312, .334, .352): t.fill(v * t.line(r - rr, .0016), '#1c0c44')
    for s in (-1, 1): t.stroke([(s * .080, .462, .140), (s * .100, .474, .122), (s * .104, .494, .110)], .0040, on='skin', depth=6)
    t.stroke([(-.105, .488, .11), (-.070, .478, .135), (-.040, .486, .145)], .0032, '#a81f7a', on='skin', depth=6)
    for yy in (.300, .235, .175): t.decal((-.030, yy, .17), (0, .2, 1), .026, lambda cv: (cv.put(cv.mask(ellipse((0, 0), 46))), cv.put(cv.mask(ellipse((0, 0), 34)), ACID)), on='coat', depth=.06)
    t.stroke([(0, .372, .12), (0, .30, .145), (0, .22, .165)], .0036, on='coat', depth=6, taper=(0, 0)); t.stroke([(-.128, .238, .09), (-.085, .228, .135), (-.055, .230, .150)], .0040, on='coat', depth=8, taper=(0, 0)); t.stroke([(-.105, .234, .115), (-.100, .275, .105)], .0060, '#ff7420', on='coat', depth=8, taper=(0, 0)); t.stroke([(-.088, .230, .13), (-.085, .268, .12)], .0050, '#7a4dff', on='coat', depth=8, taper=(0, 0))


# ---- moves
SW = [(['st0', 'st1', 'st2', 'bell'], 2.0, .22), ('hem', 2.4, .28, .8)]
LH, RH = V3(-.265, .215, .10), V3(.265, .215, .10)


def spin_disc(p, deg): return p.turn('disc', about(DN, deg))                                                                      # noqa: E302,E704


def hands(p, l=LH, r=RH, wl=(0, 0, 0), wr=(0, 0, 0), pl=(-1, .2, -.4), pr=(1, .2, -.4)): p.rot('handL', *wl); p.rot('handR', *wr); p.ik('armL', 'foreL', 'handL', l, pl, flat=False); p.ik('armR', 'foreR', 'handR', r, pr, flat=False); return p                    # noqa: E302,E704


def idle(p, t, u):                                                                                                             # hovers, washes his hands
    p.move('body', y=.030 * wave(u)); p.rot('body', 3 * wave(u, 1, .2), 0, 4 * wave(u, 1, .1)); p.rot('head', 2 * wave(u, 1, .4), 8 * wave(u, 1, .3), -3 * wave(u, 1, .1)); spin_disc(p, -1080 * u); p.rot('jaw', 3 + 3 * wave(u, 2)); k = bump(u, .62, .70); [p.rot(q, 50 * k) for q in ('lidL', 'lidR')]; p.rot('browL', 0, 0, -7 * bump(u, .3, .55)); a = TAU * u * 2; hands(p, V3(-.050 + .016 * np.sin(a), .292 + .012 * np.cos(a), .215), V3(.050 + .016 * np.sin(a + 2.4), .286 + .012 * np.cos(a + 2.4), .225), (0, 0, 70), (0, 0, -70), (-1, -.3, 0), (1, -.3, 0))


f.clip('idle', 1.6, loop=True, fn=idle, follow=SW)


def fly(p, t, u): p.move('body', y=.018 * wave(u, 2)); p.rot('body', 20 + 2 * wave(u, 2, .2), 5 * wave(u), 5 * wave(u, 1, .2)); p.rot('head', -14, -4 * wave(u), 0); spin_disc(p, -1080 * u); p.rot('jaw', 6); p.rot('hem', 16); hands(p, V3(-.25, .22, -.12 + .02 * wave(u)), V3(.25, .22, -.12 - .02 * wave(u)), (40, 0, 0), (40, 0, 0))                          # noqa: E302,E704


f.clip('move', .7, loop=True, fn=fly, follow=SW)


def spawn(p, t, u):                                                                                                            # the record first, spinning; he drops out from under it
    d = key(t, (0, .02), (.24, 1.15, 'out'), (.36, 1)); p.size('disc', d, 1, d); g = key(t, (.22, .02), (.48, 1.12, 'out'), (.64, 1)); h = max(g, .02); p.size('body', min(h, 1) ** .5, h, min(h, 1) ** .5); p.move('body', y=.32 * (1 - min(g, 1))); q = 1 / max(min(h, 1) ** .5, .05); p.size('disc', min(q, 8), min(1 / max(h, .05), 8), min(q, 8)); p.size('cap', min(q, 8) * d, min(1 / max(h, .05), 8) * d, min(q, 8) * d); spin_disc(p, -1400 * t); p.rot('jaw', 24 * bump(t, .4, .9)); u_ = bump(t, .45, .95); hands(p, lerp(LH, (-.30, .46, .08), u_), lerp(RH, (.30, .46, .08), u_))


f.clip('spawn', 1., fn=spawn, events=[(.02, 'open'), (.50, 'land')], follow=SW)


def hurt(p, t, u): k = hit(u); p.rot('body', -26 * k, 0, 10 * k); p.move('body', z=-.05 * k); p.rot('mast', -14 * k, 0, 22 * k); p.rot('head', 14 * k); p.rot('jaw', 26 * k); p.rot('nose', -24 * k); [p.rot(q, 40 * k) for q in ('lidL', 'lidR')]; hands(p, LH + V3(-.05, .10, 0) * k, RH + V3(.05, .10, 0) * k)                         # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):                                                                                                             # the record skips: a turn forward, half a turn back
    s = -360 * u - 60 * np.sin(TAU * u * 3); spin_disc(p, s); p.rot('mast', 14 * wave(u, 1), 0, 14 * wave(u, 1, .25)); p.move('body', y=-.05 + .02 * wave(u, 3)); p.rot('body', 12 * wave(u), 0, 14 * wave(u, 1, .25)); p.rot('head', 8, 0, -8 * wave(u, 1, .2)); p.rot('jaw', 20); spin_eyes(p, u); [p.rot(q, -10) for q in ('lidL', 'lidR')]; p.rot('nose', 16, 12 * wave(u, 2), 0); hands(p, V3(-.24, .165 + .02 * wave(u), .06), V3(.24, .165 - .02 * wave(u), .06))


f.clip('stun', 1.4, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                            # listens to your heart, shakes his head
    k = key(t, (0, 0), (.24, 1, 'back'), (1.05, 1), (1.25, 0)); n = np.sin(t * 13) * bump(t, .3, 1.05); spin_disc(p, -900 * t); p.rot('body', 10 * k); p.rot('head', 4 * k, 24 * n, 6 * k); p.rot('jaw', 10 * k); p.rot('browL', 0, 0, -16 * k); p.rot('browR', 0, 0, 16 * k); [p.rot(q, 26 * k) for q in ('lidL', 'lidR')]; hands(p, lerp(LH, (-.245, .47, .10), k), lerp(RH, (.12, .30, .33), k), (0, 0, -60 * k), (-70 * k, 0, 0)); p.rot('st0', -66 * k, 14 * k)


f.clip('taunt', 1.25, fn=taunt, follow=[('hem', 2.4, .28, .8), ('bell', 2., .3)])


# needle: pulls the nose in like a syringe and tips the whole record at you: a line becomes a circle
def draw(p, k, s, t): p.rot('body', -16 * k); p.move('body', y=.05 * k, z=-.06 * k); p.squash('body', 1 + .07 * k); p.rot('mast', 40 * k + 1.5 * s, 0, 2 * s); p.move('mast', y=.05 * k, z=-.03 * k); p.rot('head', 8 * k); p.move('nose', z=-.055 * k, y=.006 * s); p.rot('nose', -10 * k); p.size('nose1', 1 + .5 * k); p.rot('jaw', 14 * k); [p.rot(q, 24 * k) for q in ('lidL', 'lidR')]; p.rot('browL', 0, 0, 20 * k); p.rot('browR', 0, 0, -20 * k); return p                 # noqa: E302,E704


def tell_needle(p, t, u): k = pose3(t, .40, .68); s = tremble(t, .40, .48, .68); draw(p, k, s, t); spin_disc(p, -900 * t - 900 * t * t); hands(p, lerp(LH, (-.33, .42, .02), k), lerp(RH, (.33, .42, .02), k), (0, 0, -50 * k), (0, 0, 50 * k))                                       # noqa: E302,E704


def do_needle(p, t, u):
    k, c, o = blow(t, .11, .22, .60); draw(p, k, 0, t); p.rot('body', 24 * c); p.move('body', z=.10 * c); p.rot('head', -10 * c); p.move('nose', z=.07 * c); p.rot('mast', -16 * c); p.rot('jaw', 22 * c); spin_disc(p, -1028 - 1592 * t + 508.9 * t * t); p.size('nose1', 1 - .5 * c); hands(p, LH * o + V3(-.33, .42, .02) * k + V3(-.24, .24, -.16) * c, RH * o + V3(.33, .42, .02) * k + V3(.24, .24, -.16) * c, (0, 0, -50 * k), (0, 0, 50 * k))


f.clip('tell_needle', .68, fn=tell_needle, follow=SW); f.clip('do_needle', .60, fn=do_needle, events=[(.11, 'fire')], follow=SW)


def rewind(p, t, u):                                                                                                           # bends over the patient, the bell on the chest, the record runs backward, the other hand cranks
    p.move('body', y=-.03 + .018 * wave(u, 2), z=-.02); p.rot('body', 34 + 3 * wave(u, 2, .2), 0, 4 * wave(u)); p.rot('head', 6 + 4 * wave(u, 2, .4), 0, 6 * wave(u, 1, .2)); spin_disc(p, 1080 * u); p.rot('mast', 6 * wave(u, 2), 0, 6 * wave(u, 2, .25)); p.rot('jaw', 14 + 8 * wave(u, 2)); [p.rot(q, 30) for q in ('lidL', 'lidR')]; p.rot('browL', 0, 0, -14); p.rot('browR', 0, 0, 14); a = TAU * u * 2; p.face('st0', rot((-24, 0, 5 * wave(u)))); hands(p, V3(-.30 + .07 * np.cos(a), .33 + .09 * np.sin(a), .16), V3(.10, .17 + .012 * wave(u, 2), .27), (0, 0, -40), (-30, 0, -30))


f.clip('rewind', 1.0, loop=True, fn=rewind, follow=[('hem', 2.4, .28, .8), (['st1', 'st2', 'bell'], 2.4, .3, .6)])


def die(p, t, u):                                                                                                              # the record winds down and slides off, the coat keeps the smile
    w = key(t, (0, 0), (.95, 1, 'out')); spin_disc(p, -620 * w); m = key(t, (.12, 0), (.55, 1, 'ease')); p.rot('mast', 20 * m, 0, 58 * m); p.move('mast', x=.10 * m, y=-.08 * m); p.rot('body', key(t, (0, 0), (.12, -24, 'out'), (.6, 30), (1., 62)), 0, 26 * m); p.move('body', y=key(t, (0, 0), (.14, .08, 'out'), (.7, -.08), (1., -.14))); p.squash('body', key(t, (0, 1), (.12, 1.12), (.6, .92), (1., .80))); p.rot('jaw', 24 * bump(t, 0, .6) + 8); [p.rot(q, key(t, (.35, 0), (.8, 80))) for q in ('lidL', 'lidR')]; p.rot('head', key(t, (0, 0), (.6, 24)), 0, -10 * m); p.rot('nose', 40 * m); hands(p, lerp(LH, (-.30, .40, .02), bump(t, 0, .7)), lerp(RH, (.30, .40, .02), bump(t, 0, .7)))


f.clip('die', 1.0, fn=die, events=[(.10, 'scratch')], follow=SW)

f.hit('head', 'sphere', .20, (0, .09, .03)); f.hit('hem', 'sphere', .20, (0, -.03, 0)); f.hit('disc', 'box', (.60, .07, .60)); f.hit('cap', 'sphere', .13, (0, .05, 0), 'weak'); f.hit('nose1', 'sphere', .09, (0, 0, .03)); f.hit('handL', 'sphere', .085, (0, -.02, 0)); f.hit('handR', 'sphere', .085, (0, -.02, 0)); f.hit('bell', 'sphere', .08, (0, -.02, 0))
f.point('mouth', 'nose1', (0, .402, .42), model=True); f.point('disc', 'disc', DC, model=True); f.point('bell', 'bell', (.034, .0, .180), model=True)

if __name__ == '__main__': f.main()
