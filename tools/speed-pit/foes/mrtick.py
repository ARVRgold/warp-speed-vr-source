"""MISTER TICK: a man built round a metronome. Alarm clock for a head on a spring for a neck, mustache = the two hands, a needle for a nose that swings the beat, the right arm is a pendulum with an axe at its end.
Proud of: never late. The coat is his case: when he has struck he must open it and wind himself up. Hit: the bells jump apart and the mustache drops from ten past ten to twenty past eight."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3b import *                                                                                                                # noqa: F401,F403

f = Foe('mrtick', 'MISTER TICK', 'You are late. He is not.', floor=3, size=2.2, radius=.55, height=2.25, tex=2048, pen=.0082, accent='#b8ff2e', stats=stats('mrtick'), stride=1.04, aim='head', aimLimit=(40, 18), outline=1.2, pitch=8)
BT = 60 / 128.                                                                                                                    # one beat
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .60, 0)); f.bone('body', 'hips', (0, .72, 0)); f.bone('head', 'body', (0, 1.50, .04)); f.bone('jaw', 'head', (0, 1.60, .10)); f.bone('nose', 'head', (0, 1.735, .25)); f.bone('ham', 'head', (0, 2.02, .03)); f.bone('key', 'body', (0, 1.17, -.22))
f.bone('pend', 'body', (0, .70, .17)); f.bone('bob', 'pend', (0, 1.02, .14)); f.bone('mustL', 'head', (0, 1.660, .285)); f.bone('mustR', 'head', (0, 1.660, .290))
SR, ER, BR = V3(.235, 1.30, 0), V3(.50, 1.10, .02), V3(.60, .36, .06); SL, EL, HL = V3(-.235, 1.30, 0), V3(-.50, 1.06, .0), V3(-.50, .76, .10)
f.bone('armR', 'body', SR); f.bone('foreR', 'armR', ER); f.bone('blade', 'foreR', BR); f.bone('armL', 'body', SL); f.bone('foreL', 'armL', EL); f.bone('handL', 'foreL', HL)
for s, S_ in ((-1, 'L'), (1, 'R')): f.bone('bell' + S_, 'head', (s * .15, 1.98, .03)); f.bone('brow' + S_, 'head', (s * .115, 1.90, .22)); f.bone('flap' + S_, 'body', (s * .245, .96, .285)); f.bone('tail' + S_, 'hips', (s * .16, .64, -.30)); f.bone('leg' + S_, 'hips', (s * .145, .58, 0)); f.bone('shin' + S_, 'leg' + S_, (s * .155, .34, .025)); f.bone('foot' + S_, 'shin' + S_, (s * .155, .09, 0))

# ---- the case: a coat cut like a metronome
HX, HZ = lambda y: .47 - .315 * (y - .46), lambda y: .37 - .217 * (y - .46)                                                         # noqa: E731
LEAN = np.degrees(np.arctan(.217)); FR = lambda x, y, o=0.: V3(x, y, HZ(y)) + o * V3(0, np.sin(np.radians(LEAN)), np.cos(np.radians(LEAN)))                     # a place on the front   # noqa: E731
S = Sculpt(res=.0145, zone='coat', bone='body'); S.add(box((0, .95, 0), (.60, .50, .50), .02))
for n, d in (((1, .315, 0), .47 + .315 * .46), ((-1, .315, 0), .47 + .315 * .46), ((0, .217, 1), .37 + .217 * .46), ((0, .217, -1), .37 + .217 * .46)): q = np.linalg.norm(n); S.keep(plane(tuple(V3(*n) / q), d / q), .05)
S.pair(ell((-.225, 1.325, 0), (.135, .110, .135), (0, 0, 24)), .03).cut(extrude((0, 0, .30), [(-.255, .64), (.255, .64), (.120, 1.285), (-.120, 1.285)], .20, .02), .008, 'inner').cut(box((0, .44, 0), (.40, .07, .30), .02), .02, 'inner')
f.sculpt('coat', S, tris=1700, weights=lambda V: (lambda k: dict(hips=1 - k, body=k))(ss(.50, .80, V[:, 1])), maxedge=.22, wobble=.05, contact=.5)
# the two front flaps are doors, acid lining inside
FL = [(-.315, .615), (-.004, .615), (-.004, 1.20), (-.055, 1.335), (-.150, 1.335)]
f.add('flapL', plate([(x, (y - .615) / np.cos(np.radians(LEAN))) for x, y in FL], .024, .006).zoned('coat').at(FR(0, .615, .014), (-LEAN, 0, 0)), None, 'flapL', line=.9, contact=.3, wobble=.05); f.mirror('flapL')
AX = {s: V3(-s * .165, .72, -.156) * V3(1, 1, 1) for s in (-1, 1)}                                                                  # hinge line of a flap, bottom to top
f.add('doorL', plate([(x * .97 - .004, (y - .615) / np.cos(np.radians(LEAN))) for x, y in FL], .012, .004).at(FR(0, .615, -.006), (-LEAN, 0, 0)), 'lining', 'flapL', line=.7, contact=0); f.mirror('doorL')
f.add('lapelL', plate([(-.012, .36), (-.150, .60), (-.225, .73), (-.120, .755), (-.020, .60)], .030, .008).at(FR(0, .615, .034), (-LEAN, 0, 0)), 'lapel', 'flapL', line=.9); f.mirror('lapelL')
KN = turned([(0, 0), (.036, 0), (.040, .010), (.026, .024), (0, .028)], 10)
f.add('buttonL', same([KN.at(FR(-.062, y, .026), (90 - LEAN, 0, 0)) for y in (.70, .82, .94)]), 'glow', 'flapL', line=.8, dens=1.2); f.mirror('buttonL')
# works in the chest: a dial, the little pendulum, the weight
f.add('dial', plate([(-.225, .655), (.225, .655), (.108, 1.265), (-.108, 1.265)], .02, .004, at=(0, 0, .112)), 'brass', 'body', line=.8, contact=.6)
f.add('rod', pipe([(0, .665, .175), (0, 1.02, .160), (0, 1.245, .150)], [.012, .011, .010], 6, 3), 'chrome', 'pend', line=.7); f.add('hub', globe((0, .700, .175), (.045, .045, .030), 10, 5), 'chrome', 'body', line=.8)
f.add('weight', plate([(-.078, -.090), (.078, -.090), (.118, .090), (-.118, .090)], .075, .014, dome=.02, rings=2).at((0, 1.02, .170)), 'heart', 'bob', line=.8, dens=1.4, contact=0)
# tails, belt of the coat, key
f.add('tailL', sheet(lambda u, v: np.stack([-.03 - .33 * (1 - u) * (1 - .25 * v), .66 - .52 * v - .06 * np.sin(u * np.pi) * v, -.352 - .15 * v + .02 * np.sin(u * 5)], -1), 4, 5, .022, zones=('coat', 'lining')), 'coat', lambda V: (lambda k: dict(hips=1 - k, tailL=k))(ss(.62, .48, V[:, 1])), wobble=.4, line=.9, contact=0); f.mirror('tailL')
KR = look((0, .62, -1)); KP = V3(0, 1.17, -.20)
f.add('keyrod', pipe([KP, KP + KR @ V3(0, .24, 0)], .030, 8, 2), 'chrome', 'key', line=.8); wing = lambda s: ring((s * .125, .33, 0), .098, .030, 14, 6, (90, 0, 0), .7)                                # noqa: E731
f.add('key', merge(wing(-1), wing(1), rounded((.10, .10, .055), .014, at=(0, .29, 0))).at(KP, R=KR), 'glow', 'key', line=.9)

# ---- collar and spring neck
f.add('neck', spring((0, 1.38, .02), (0, 1.56, .03), .078, .021, 4, 5, 34), 'chrome', lambda V: (lambda k: dict(body=1 - k, head=k))(ss(1.38, 1.54, V[:, 1])), line=.7)
def coll(u, v): a = np.radians(-128 + 256 * u) + np.pi; w = np.abs(u * 2 - 1); r = .150 + .235 * v ** 1.2; return np.stack([np.sin(a) * r * 1.12, 1.375 + v * (.30 + .11 * w ** 4 - .05 * (1 - w) ** 2), np.cos(a) * r - .02 + .05 * v * w ** 3], -1)       # noqa: E302,E704
f.add('collar', sheet(coll, 14, 3, .022, zones=('coat', 'lining')), 'lining', 'body', wobble=lambda V: .25 * ss(1.45, 1.7, V[:, 1]), line=.9, contact=.4)

# ---- head: an alarm clock with manners
H = Sculpt(res=.0105, zone='case', bone='head')
H.add(cyl((0, 1.735, .010), .318, .24, .035, (90, 0, 0))).add(torus((0, 1.735, .125), .300, .030, (90, 0, 0)), .006, 'rim').add(cyl((0, 1.735, .125), .285, .13, .02, (90, 0, 0)), .0, 'face').add(ell((0, 1.735, .150), (.205, .225, .125)), .035, 'face').add(ell((0, 1.545, .205), (.125, .080, .085)), .035, 'face', 'jaw')
H.pair(ell((-.150, 1.655, .225), (.066, .055, .055)), .03, 'face').cut(extrude((0, 1.576, .30), [(-.130, .036), (-.07, .012), (0, .006), (.07, .012), (.130, .036), (.09, -.014), (0, -.034), (-.09, -.014)], .10, .006), .008, 'maw', 'head')
f.sculpt('head', H, tris=1900, weights=Soft(.028), dens=1.35, wobble=.02)
f.add('teeth', teeth([(-.092, 1.598, .262), (0, 1.580, .294), (.092, 1.598, .262)], 6, .028, (0, -1, 0), .019, jitter=0, sharp=False, k=5, flat=.6, gap=.02), 'tooth', 'head', line=.6, contact=.5)
f.eye('eyeL', (-.118, 1.822, .212), .092, 'head', deg=(-3, -9, 0), iris='#ff3f8e', pupil=.34, irisr=.56, lid='#c9b8ff', lidopen=30, lidtilt=-16, glow=.35, dens=1.5, n=14)
f.add('browL', pipe([(-.030, 1.915, .262), (-.110, 1.955, .245), (-.215, 1.935, .185)], [.016, .026, .008], 6, 7, flat=.7), 'ink', 'browL', line=.7, contact=0); f.mirror('browL')
f.add('nose', merge(horn((0, 1.735, .250), (0, 1.700, .640), .048, (0, .015, 0), 9, 6, 1., .75)), 'nose', 'nose', wobble=.2, line=.9); f.add('nosetip', globe((0, 1.701, .630), .024, 9, 6), 'heart', 'nose', line=.8)
HAND = lambda l, w: [(0, -.018), (l * .55, -.012), (l * .60, -w), (l * .78, -w * .75), (l, 0), (l * .78, w * .75), (l * .60, w), (l * .55, .012), (0, .018)]                                 # noqa: E731
f.add('mustL', plate([(-a, b) for a, b in HAND(.27, .056)], .018, .005).at((0, 1.660, .300), (0, 0, -30)), 'ink', 'mustL', line=.8, dens=1.3, contact=0); f.add('mustR', plate(HAND(.36, .050), .018, .005).at((0, 1.660, .312), (0, 0, 30)), 'ink', 'mustR', line=.8, dens=1.3, contact=0); f.add('pin', globe((0, 1.660, .326), (.026, .026, .018), 9, 5), 'glow', 'head', line=.8)
BL_ = look((-.62, 1, .0)); f.add('bellL', turned([(0, .125), (.055, .115), (.100, .080), (.122, .025), (.128, -.005), (.112, -.006), (.09, .05), (0, .075)], 16, edge=60).at((-.185, 2.035, .025), R=BL_), 'glow', 'bellL', line=.9); f.add('bellpinL', merge(pipe([(-.13, 1.96, .02), (-.185, 2.035, .025)], .018, 6, 2), globe((-.185 - .13 * .527, 2.035 + .13 * .85, .025), .022, 8, 5)), 'chrome', 'bellL', line=.7); f.mirror('bellL', 'bellpinL')
f.add('hammer', merge(pipe([(0, 2.02, .03), (0, 2.16, .03)], .012, 6, 2), pipe([(-.048, 2.17, .03), (.048, 2.17, .03)], .030, 8, 2)), 'chrome', 'ham', line=.8, dens=1.2)

# ---- pendulum arm, glove arm
f.add('sleeveL', pipe([SL + (.03, .0, 0), SL + (-.05, -.03, 0), (SL + EL) / 2, EL, (EL + HL) / 2, HL + (0, .06, -.02)], [.095, .098, .078, .072, .080, .100], 9, 9), 'coat', Chain(['armL', 'foreL', 'handL'], tuple(HL + (0, -.2, .05)), .7), wobble=.1, contact=.4)
f.add('cuffL', merge(turned([(.060, -.030), (.098, -.030), (.106, .0), (.098, .030), (.060, .030)], 12).at(HL + (0, .045, -.015), R=look(EL - HL))), 'tooth', 'foreL', line=.8)
S = Sculpt(res=.0095, zone='tooth', bone='handL'); S.add(ell(HL + (0, -.055, .02), (.052, .074, .066)))
for i, (a, b) in enumerate((((-.0, -.10, -.030), (.030, -.205, -.045)), ((-.0, -.11, .010), (.030, -.225, .012)), ((0, -.10, .050), (.030, -.200, .070)), ((.030, -.04, .055), (.085, -.10, .100)))): S.add(tube([HL + a, HL + (V3(*a) + V3(*b)) / 2 + (-.012, 0, 0), HL + b], [.028, .026, .020], 8), .014)
f.sculpt('gloveL', S, tris=300, weights='handL', dens=1.1)
f.add('sleeveR', pipe([SR + (-.03, 0, 0), SR + (.05, -.03, 0), (SR + ER) / 2, ER + (-.02, .02, 0)], [.095, .102, .092, .088], 9, 6), 'coat', Chain(['armR', 'foreR'], tuple(ER + V3(.1, -.4, 0)), .4), wobble=.1, contact=.4); AXR = (BR - ER) / np.linalg.norm(BR - ER); RR = look(-AXR)
f.add('elbow', globe(ER, .100, 12, 7), 'glow', 'foreR', line=.9); f.add('arm', merge(pipe([ER, BR], .030, 8, 4), turned([(.0, -.05), (.052, -.05), (.066, -.03), (.066, .03), (.052, .05), (0, .05)], 12).at(ER + AXR * .30, R=RR)), 'chrome', 'foreR', line=.8)
CR = [(np.sin(a) * .335, .045 - np.cos(a) * .335) for a in np.radians(np.linspace(-78, 78, 13))] + [(np.sin(a) * .235, .105 - np.cos(a) * .185) for a in np.radians(np.linspace(80, -80, 9))]
f.add('axe', plate(CR, .034, .012, dome=.0).at(BR, R=RR), 'steel', 'blade', line=.9, dens=1.1); f.add('disc', merge(turned([(0, -.045), (.10, -.045), (.125, -.02), (.125, .02), (.10, .045), (0, .045)], 18).at(BR, R=RR @ rot((90, 0, 0)))), 'glow', 'blade', line=.9)

# ---- legs like striped socks, spats, shoes that point
f.add('legL', pipe([(-.13, .62, 0), (-.150, .50, .01), (-.156, .36, .025), (-.156, .22, .01), (-.155, .11, 0)], [.085, .080, .066, .060, .058], 9, 9), 'sock', Chain(['hips', 'legL', 'shinL'], (-.155, .09, 0), .7), contact=.4); f.mirror('legL')
S = Sculpt(res=.0105, zone='shoe', bone='footL'); S.add(ell((-.155, .062, .05), (.080, .062, .135))).add(cone((-.158, .052, .13), (-.170, .070, .345), .056, .022), .03).add(ell((-.172, .100, .365), (.026, .030, .026)), .015, 'glow').add(box((-.155, .035, -.05), (.052, .035, .045), .012), .01).add(cone((-.155, .20, -.005), (-.155, .085, .02), .070, .092), .006, 'tooth').keep(plane((0, -1, 0), 0), .004)
f.sculpt('shoeL', S, tris=420, weights='footL', maxedge=.12); f.mirror('shoeL')

f.coat('coat', '#14aebc', shade='#123a86', hi='#a4f6ea', rim='#8fd8ff', scuff=0, grime=.12, dots=.8, shine=.05); f.coat('lining', HOT, shade='#9c1260', hi='#ffc4dc', scuff=0, grime=.05, glow=.10); f.coat('lapel', '#43246c', shade='#1c0c38', hi='#a07ae0', shine=.2, scuff=0, grime=0); f.coat('inner', '#24104a', shade='#120824', light=0, scuff=0, grime=0)
f.coat('glow', ACID, shade='#4c9c1c', hi='#fbffe0', shine=.35, scuff=.05, grime=0, glow=.35); f.coat('chrome', '#dfe4f8', shade='#5f62a4', hi='#ffffff', shine=.7, scuff=.05, grime=.05); f.coat('steel', '#e4e8fa', shade='#6a66b0', hi='#ffffff', shine=.5, scuff=.1, grime=0); f.coat('brass', '#3a1a66', shade='#1c0a38', hi='#8a5cd8', scuff=0, grime=0, ao=.2, crease=0)
f.coat('heart', HOT, shade='#d81868', hi='#ffe0ee', glow=1., ao=0, crease=0, line=.6, solid=0, shine=.4, scuff=0, grime=0); f.coat('case', '#43246c', shade='#1c0c38', hi='#a07ae0', shine=.4, scuff=.1, grime=0); f.coat('lidL', '#b9a4f0', shade='#6a48a8', hi='#e8dcff', scuff=0, grime=0, ao=.15, dots=.4); f.coat('lidR', '#b9a4f0', shade='#6a48a8', hi='#e8dcff', scuff=0, grime=0, ao=.15, dots=.4); f.coat('rim', '#e8ecfa', shade='#6d6ab0', hi='#ffffff', shine=.7, scuff=.05, grime=0); f.coat('face', '#fff4e2', shade='#c08aa8', hi='#ffffff', shine=.08, scuff=0, grime=0, dots=.45, ao=.45); f.coat('maw', '#5a0c3c', shade='#2a0620', light=0, scuff=0, grime=0); f.coat('tooth', '#fffaf0', shade='#b59ac8', hi='#ffffff', shine=.15, scuff=0, grime=.05)
f.coat('nose', '#ffb9a0', shade='#d8486a', hi='#fff0e4', shine=.25, scuff=0, grime=0); f.coat('ink', '#33184e', shade='#170a28', hi='#a07ae0', shine=.3, scuff=0, grime=0); f.coat('sock', '#fff4e2', shade='#b08ac0', hi='#ffffff', scuff=0, grime=.1); f.coat('shoe', '#43246c', shade='#1c0c38', hi='#b89aff', shine=.5, scuff=.1, grime=.1)


@f.under
def pattern(t):
    x, y, z = t.P.T; c = t.at('coat'); sl = t.at('sleeveL', 'sleeveR'); fr = np.abs(t.N[:, 2]) > np.abs(t.N[:, 0]); w = np.where(fr, x / np.maximum(HX(np.clip(y, .3, 1.6)), .05), z / np.maximum(HZ(np.clip(y, .3, 1.6)), .05)); t.fill(c * (1 - sl) * ss(.30, .36, np.abs(np.mod(w * 3.5, 1) - .5)), '#0c8fb0')
    s, d, a = t.along([SL, EL, HL]); t.fill(c * t.at('sleeveL') * t.bands(s, .085, .42), '#0c8fb0'); s, d, a = t.along([SR, ER]); t.fill(c * t.at('sleeveR') * t.bands(s, .085, .42), '#0c8fb0'); t.fill(t.at('sock') * t.bands(y + .01, .078, .5), '#e8447e')
    [t.dots(t.at('face') * t.edge(np.hypot(x - s * .155, y - 1.660) - .042), .40, '#ff9a90', pitch=6) for s in (-1, 1)]


@f.over
def ink(t):
    x, y, z = t.P.T; q = t.at('face') * (z > .06); g = np.hypot(x, y - 1.735); a = np.arctan2(x, y - 1.735) / TAU * 12; h = np.abs(a - np.round(a)) / 12 * TAU * g; big = np.mod(np.round(a), 3) == 0                   # the marks of a clock, no numbers
    t.fill(q * (np.abs(g - np.where(big, .238, .246)) < np.where(big, .030, .019)) * t.edge(h - np.where(big, .0120, .0075)), '#33184e');
    t.stroke([(.17, 1.975, .20), (.150, 1.93, .22), (.19, 1.895, .22), (.175, 1.86, .23), (.215, 1.83, .21)], .0045, '#8a5a7a', on='face'); t.stroke([(.19, 1.895, .22), (.235, 1.90, .20)], .0035, '#8a5a7a', on='face'); t.stroke([(-.10, 1.50, .28), (0, 1.487, .29), (.10, 1.50, .28)], .005, '#a8708a', on='face')
    b = t.at('dial'); [t.fill(b * t.edge(np.abs(y - yy) - .0045) * (np.abs(x) > .035 + (.0 if i % 2 else .03)) * (np.abs(x) < .20 - .19 * (y - .655)), ACID) for i, yy in enumerate(np.arange(.76, 1.25, .048))]; t.fill(b * t.edge(np.abs(np.abs(x) - (.205 - .19 * (y - .655))) - .005), ACID)
    c = t.at('coat'); t.fill(c * t.at('coat') * t.line(y - .492, .0085) * (np.abs(t.N[:, 1]) < .7), '#fff4e2'); e = t.at('flapL') * (np.abs(t.N[:, 2]) > .5); t.fill(e * t.edge(np.abs(np.abs(x) - .018) - .005) * (y < 1.20), ACID); t.fill(e * t.line(y - .640, .005), ACID)
    l = t.at('lining') * t.at('collar'); [t.stroke([(np.sin(k) * .20, 1.42, np.cos(k) * .17), (np.sin(k) * .36, 1.66, np.cos(k) * .33)], .005, '#b8185e', on='collar') for k in np.radians(np.linspace(65, 295, 9))]; del l
    m = t.at('axe'); p = (t.P - BR) @ RR; r = np.hypot(p[:, 0], p[:, 1] - .045); t.fill(m * t.edge(.292 - r + .010 * np.sin(np.arctan2(p[:, 0], p[:, 1]) * 26)), ACID); t.fill(m * t.line(r - .290, .0045), INK)
    d = t.at('disc'); r = np.hypot(p[:, 0], p[:, 1]); t.fill(d * (np.abs(p[:, 2]) > .03) * t.line(r - .078, .006), '#33184e'); k = np.arctan2(p[:, 0], p[:, 1]) / TAU * 8; t.fill(d * (np.abs(p[:, 2]) > .03) * (r < .070) * t.edge((np.abs(k - np.round(k)) / 8 * TAU * r) - .006) * (r > .02), '#33184e')
    t.stroke([(-.155, .19, .075), (-.156, .13, .105)], .004, INK, on='shoeL', depth=.1); [t.decal((-.235, yy, .02), (-1, 0, .2), .032, lambda cv: cv.put(cv.mask(ellipse((0, 0), 44)), '#33184e'), on='tooth', depth=.05) for yy in (.175, .135)]


# ---- moves: everything he does is on the beat, and between two beats he does nothing
SW = [(['bellL', 'bellR'], 5., .16, .7), ('nose', 4.4, .16, .7), (['tailL', 'tailR'], 2.2, .24, .9)]


def tick(x, sharp=.30):
    """A pointer that jumps from -1 to 1 and back, once per beat, with a small bounce: x in beats."""
    n = np.floor(x); v = x - n; s = 1. if int(n) % 2 == 0 else -1.; k = min(v / sharp, 1.); e = 1 - (1 - k) ** 3 * np.cos(k * 5.); return s * (2 * e - 1)


def flaps(p, a):
    """0 shut, 120 wide open: the doors turn on their own slanted hinges."""
    for s, n in ((-1, 'L'), (1, 'R')): p.turn('flap' + n, spin((-s * .155, .72, -.156), s * -a))
    return p


def legs(p, l=(-.155, .09, 0), r=(.155, .09, 0), tl=0., tr=0., yaw=8):
    for n, q, a, s in (('L', l, tl, -1), ('R', r, tr, 1)): p.rot('foot' + n, a, s * yaw); p.ik('leg' + n, 'shin' + n, 'foot' + n, q, (0, .1, 1))
    return p


def hand(p, at=(-.56, .80, .12), deg=(0, 0, 0), pole=(-1, -.1, -.6)): p.rot('handL', *deg); p.ik('armL', 'foreL', 'handL', V3(*at), pole, flat=False); return p


def swing(p, a, b=0., c=0., out=0., edge=0.): p.rot('armR', a, b, c); p.rot('foreR', out); p.turn('blade', spin(AXR, 90 * edge)); return p                                           # a: forward and up (minus), c: sideways and up (plus)


def face(p, s, droop=0., big=0.):
    """s: -1 tick (left eye open), 1 tock (right eye open); droop 0 ten past ten, 1 twenty past eight."""
    p.rot('lidL', 26 * max(s, 0) * (1 - big) - 14 * big); p.rot('lidR', 26 * max(-s, 0) * (1 - big) - 14 * big); p.move('browL', y=.022 * max(-s, 0) + .03 * big); p.move('browR', y=.022 * max(s, 0) + .03 * big); p.rot('mustL', 0, 0, 62 * droop + 5 * s); p.rot('mustR', 0, 0, -62 * droop + 5 * s); p.rot('nose', 0, 17 * s, 0); p.rot('pend', 0, 0, -20 * s); return p


def idle(p, t, u):
    x = u * 4; s = tick(x); d = tick(x - .10, .4); b = np.exp(-6 * (x % 1)); p.move('hips', x=.028 * d, y=-.022 * b); p.rot('hips', 0, 0, -2 * d); p.rot('body', 2, 5 * d, -3 * d); p.rot('head', 3, 8 * d, -8 * s); face(p, s); p.rot('ham', 0, 0, -34 * s); p.rot('jaw', 6 * b); p.rot('key', 0, 0, 0); p.turn('key', spin((0, .62, -1), 90 * (np.floor(x) + min((x % 1) / .35, 1)))); legs(p); hand(p, (-.55, .80 + .015 * d, .12 + .03 * d), (0, 0, 10 * d)); swing(p, -4, 0, 6 + 9 * d, 0); flaps(p, 0)


f.clip('idle', 4 * BT, loop=True, fn=idle, events=[(.02, 'tick'), (BT, 'tock'), (2 * BT, 'tick'), (3 * BT, 'tock')], follow=SW)


def move(p, t, u):                                                                                                             # small exact steps, two to a beat; the coat stays level like something on rails
    q = {}
    for s, n, ph in ((-1, 'L', 0.), (1, 'R', .5)): z, y, on = stride(u, 1.04, .13, .52, ph); q[n] = (s * .13, .09 + y, z); q['t' + n] = 0 if on else 24 * np.sin(np.pi * min(y / .13, 1)) * .8
    c = np.cos(TAU * (u - .26)); p.move('hips', y=-.035 + .022 * abs(np.sin(TAU * (u - .26))), x=-.03 * c); p.rot('hips', 6, -9 * wave(u), 3 * c); p.rot('body', 5, 14 * wave(u), -6 * c); p.rot('head', -6, -6 * wave(u), 9 * c); face(p, np.clip(-2.2 * c, -1, 1)); p.rot('ham', 0, 0, 30 * c); legs(p, q['L'], q['R'], q['tL'], q['tR'], 4); hand(p, (-.50, .86, .10 + .26 * wave(u)), (-20 * wave(u), 0, 0)); swing(p, 26 * wave(u) - 6, 0, 8, -8 * wave(u, 1, .1)); p.turn('key', spin((0, .62, -1), 180 * u)); flaps(p, 2)


f.clip('move', BT, loop=True, fn=move, events=[(.0, 'step'), (BT / 2, 'step')], follow=SW)


def thin(p, k, sw=0.):
    """k 1: folded to a line, as if somebody shut the case; 0 he is there."""
    p.size('root', max(1 - k, .012), 1 + .30 * np.sin(np.pi * min(k, 1)) - .25 * k, max(1 - .75 * k, .02)); p.rot('root', 0, 0, sw)


def spawn(p, t, u):                                                                                                            # unfolds on the spot; the head comes last, on its spring
    k = key(t, (0, 1), (.10, .9), (.34, 0, 'back')); thin(p, np.clip(k, 0, 1), 0); h = key(t, (.0, -.16), (.36, -.16), (.50, .34, 'out'), (.66, -.05), (.80, .05), (.95, 0)); p.move('head', y=h); p.squash('body', key(t, (.3, 1), (.38, .84, 'out'), (.55, 1.06, 'back'), (.72, 1))); p.rot('head', key(t, (.4, 0), (.5, -18, 'out'), (.7, 12), (.9, 0)), 0, 0); s = tick(max(t - .55, 0) / .16) if t < .95 else tick(0.); face(p, s if t > .55 else -1, key(t, (.4, 1), (.7, -.2, 'back'), (.9, 0)), bump(t, .40, .75)); p.rot('ham', 0, 0, -36 * s * (t > .5)); flaps(p, key(t, (.2, 90), (.55, 100), (.75, 0, 'in'))); legs(p); hand(p, lerp((-.56, .80, .12), (-.80, 1.30, .25), bump(t, .3, .9))); swing(p, 0, 0, 5 + 50 * bump(t, .28, .95))


f.clip('spawn', 1.10, fn=spawn, events=[(.34, 'land'), (.50, 'ring'), (.75, 'shut')], follow=SW)


def hurt(p, t, u):
    k = hit(u); p.move('hips', z=-.06 * k); p.rot('body', -10 * k, 9 * k, 5 * k); p.move('head', y=.10 * k, z=-.05 * k); p.rot('head', -16 * k, -14 * k, 14 * k); face(p, 0, 1. * k, k); p.rot('jaw', 24 * k); p.rot('bellL', 0, 0, 40 * k); p.rot('bellR', 0, 0, -40 * k); p.rot('ham', 0, 0, 34 * k); legs(p); hand(p, lerp((-.56, .80, .12), (-.74, 1.05, .20), k)); swing(p, -20 * k, 0, 5 + 14 * k); flaps(p, 24 * k)


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):                                                                                                             # the spring runs backward: head on its coil, hands of the mustache go round, coat open
    a = TAU * u; p.move('hips', y=-.06, x=.04 * np.sin(a)); p.rot('hips', 0, 0, 4 * np.sin(a)); p.rot('body', 14 + 3 * np.sin(2 * a), 0, 6 * np.sin(a + .6)); p.move('head', y=.24 + .05 * np.sin(2 * a), x=.12 * np.sin(a), z=.08 + .05 * np.cos(a)); p.rot('head', 8 + 12 * np.cos(a), 0, -22 * np.sin(a)); face(p, 0); p.rot('mustL', 0, 0, -360 * u); p.rot('mustR', 0, 0, 360 * 2 * u); p.rot('lidL', 8); p.rot('lidR', 20); p.rot('jaw', 24); p.rot('pend', 0, 0, 30 * np.sin(3 * a)); p.rot('ham', 0, 0, 30 * np.sin(6 * a)); p.rot('nose', 14, 26 * np.sin(a + 1), 0); p.turn('key', spin((0, .62, -1), -360 * 2 * u)); flaps(p, 118 + 8 * np.sin(2 * a)); legs(p, (-.20, .09, .04), (.20, .09, -.03)); hand(p, (-.66, .66 + .03 * np.sin(2 * a), .22), (0, 0, 14 * np.sin(a))); swing(p, -6 + 5 * np.sin(a), 0, 14 + 4 * np.sin(a + 1))
    for n, h in (('L', 0.), ('R', .5)): p.rot('eye' + n, 24 * np.sin(2 * a + h * TAU), 24 * np.cos(2 * a + h * TAU))


f.clip('stun', 1.8, loop=True, fn=stun, follow=SW[2:])


def taunt(p, t, u):                                                                                                            # taps the glass of his own face: late, late, late
    k = ramp(t, .05, .28) * (1 - ramp(t, 1.05, 1.28)); n = max(bump(t, .34, .50), bump(t, .54, .70), bump(t, .74, .90)); p.rot('body', -4 * k, -10 * k, 4 * k); p.rot('head', 6 * k - 5 * n, 14 * k, 14 * k); face(p, -k if k > .02 else tick(0.), 0, 0); p.rot('nose', 0, lerp(17, -10, k)); p.rot('jaw', 14 * n); p.rot('ham', 0, 0, 34 * (1 - 2 * n) * k - 34 * (1 - k)); p.rot('mustR', 0, 0, 16 * n); legs(p); hand(p, lerp((-.56, .80, .12), V3(-.16, 1.62, .50 - .055 * n), k), tuple(V3(-150, 0, 20) * k), (-1, -.8, .2)); swing(p, -8 * k, 0, 5 + 14 * k); p.move('hips', x=-.03 * k)


f.clip('taunt', 1.35, fn=taunt, events=[(.42, 'tick'), (.62, 'tick'), (.82, 'tick')], follow=SW)


def notch(u): return key(u, (0, 0), (.06, -.06), (.27, .22), (.36, .40, 'back'), (.53, .40), (.62, .70, 'back'), (.80, .70), (.90, 1.0, 'back'), (1, 1))                      # noqa: E302,E704  # three ticks, then it hangs there


def beatface(p, u):
    s = -1 if u < .27 else 1 if u < .53 else -1 if u < .80 else 0; j = max(np.exp(-14 * (u - a)) if u >= a else 0. for a in (.27, .53, .80)); face(p, s, 0, 1. if u >= .80 else 0.); p.rot('ham', 0, 0, (-36, 36, -36, 36)[int(u >= .27) + int(u >= .53) + int(u >= .80)]); p.rot('bellL', 0, 0, 14 * j); p.rot('bellR', 0, 0, -14 * j); return s, j


def up(p, k, w=0.): swing(p, -160 * k, 0, 5 + 8 * k + w, -8 * k); return p                                    # the axe goes up over the front, over the head   # noqa: E302,E704


def tell_strike(p, t, u):
    k = notch(u); s, j = beatface(p, u); w = tremble(t, .82, .88, 1., 10); p.move('hips', y=-.07 * k + .02 * j, z=-.12 * k); p.rot('hips', -4 * k, -10 * k); p.rot('body', -12 * k, -12 * k, -5 * k); p.move('head', y=.04 * k); p.rot('head', 12 * k, 18 * k, 9 * s * (1 - .6 * k)); up(p, k, 2.5 * w); legs(p, (-.18, .09, .16 * k), (.20, .09, -.22 * k)); hand(p, lerp((-.56, .80, .12), (-.52, 1.18, .62), k), (-70 * k, 0, 0)); p.rot('jaw', 6 + 14 * k); flaps(p, 0)


f.clip('tell_strike', 1.0, fn=tell_strike, events=[(.27, 'tick'), (.53, 'tock'), (.80, 'tick')], follow=SW)


def do_strike(p, t, u):
    k = key(t, (0, 1), (.03, 1.06), (.12, 0, 'in')); c = key(t, (.0, 0), (.12, 1, 'in'), (.42, 1), (.88, 0)); q = key(t, (.12, 0), (.17, 1, 'out'), (.34, 0)); p.move('root', z=.62 * c); p.move('hips', y=-.07 * k - .14 * c, z=-.12 * k); p.rot('hips', -4 * k + 12 * c, -10 * k + 8 * c); p.rot('body', -12 * k + 24 * c, -12 * k + 14 * c, -5 * k); p.move('head', y=.04 * k + .12 * q, z=.10 * q); p.rot('head', 12 * k - 24 * c + 18 * q, 18 * k - 12 * c, 0)
    face(p, 0, .0 + .9 * q, max(k, 0)); p.rot('ham', 0, 0, 36); swing(p, -160 * k - 120 * c + 6 * q, 0, 5 + 8 * k - 9 * c, -8 * k + 6 * c, max(1 - k, 0) * ramp(t, 0, .06) * (1 - ramp(t, .55, .88))); legs(p, (-.18, .09, .16 * k + .14 * c), (.20, .09, -.22 * k - .52 * c), 0, 34 * c); hand(p, lerp(lerp((-.56, .80, .12), (-.52, 1.18, .62), k), (-.72, .86, -.30), c), (-70 * k + 30 * c, 0, 0)); p.rot('jaw', 6 + 14 * k + 20 * c)


f.clip('do_strike', .90, fn=do_strike, events=[(.04, 'step'), (.12, 'strike')], follow=SW)


def tell_sweep(p, t, u):                                                                                                       # down on one knee, the axe laid out behind him along the floor, the free hand counts
    k = notch(u); s, j = beatface(p, u); w = tremble(t, .82, .88, 1., 10); p.move('hips', y=-.28 * k + .015 * j, x=-.06 * k); p.rot('hips', 6 * k, 32 * k); p.rot('body', 8 * k, 26 * k, -12 * k); p.rot('head', -8 * k, -46 * k, 8 * s * (1 - .6 * k) + 8 * k); swing(p, 14 * k, 0, 5 + 50 * k + 2 * w, 0); legs(p, (-.24, .09, .20 * k), (.22, .09, -.26 * k), 0, 30 * k); hand(p, lerp((-.56, .80, .12), (-.62, 1.30, .50), k), (-110 * k, 0, 0)); p.rot('jaw', 6 + 14 * k)


def do_sweep(p, t, u):
    k = key(t, (0, 1), (.16, 0, 'in')); a = key(t, (0, 32), (.04, 36), (.18, -50, 'lin'), (.30, -78, 'out'), (.62, -70), (1., 0)); b = key(t, (0, 26), (.04, 32), (.18, -40, 'lin'), (.30, -60, 'out'), (.62, -52), (1., 0)); c = ramp(t, .0, .16) * (1 - ramp(t, .62, .98)); d = max(k, c); p.move('hips', y=-.28 * d, x=-.06 * k + .04 * c); p.rot('hips', 6 * d, a); p.rot('body', 8 * d, b, -12 * d); p.rot('head', -8 * d, np.clip(-.8 * (a + b), -56, 66), 8 * d); swing(p, 14 * k - 18 * c, 0, 5 + 52 * d, 0); legs(p, (-.24, .09, .20 * k - .14 * c), (.22, .09, -.26 * k + .20 * c), 20 * c, 30 * k); hand(p, lerp(lerp((-.56, .80, .12), (-.62, 1.30, .50), k), (-.80, 1.10, -.20), c), (-110 * k, 0, 0)); face(p, 0, .5 * c, k); p.rot('jaw', 6 + 14 * d)


f.clip('tell_sweep', 1.0, fn=tell_sweep, events=[(.27, 'tick'), (.53, 'tock'), (.80, 'tick')], follow=SW); f.clip('do_sweep', 1.0, fn=do_sweep, events=[(.13, 'strike')], follow=SW)


def wind(p, t, u):                                                                                                             # bent over his axe like an old man over a stick, the coat hangs open, one hand works the key on his back
    x = u * 4; s = tick(x, .55); n = min((x % 1) / .6, 1); e = 1 - (1 - n) ** 2; b = np.exp(-5 * (x % 1)); p.move('hips', y=-.10 - .03 * b, z=-.05); p.rot('hips', 8, 0, 2 * s); p.rot('body', 17 - 5 * e, 8, 3 * s); p.rot('head', -16 + 10 * b, -8, 10 * s); face(p, s, .85); p.rot('jaw', 14 + 10 * b); flaps(p, 112 + 6 * s); p.rot('pend', 0, 0, -26 * s); p.move('bob', y=-.10 + .16 * u if u < .9 else -.10 + .144 * (1 - u) / .1); p.turn('key', spin((0, .62, -1), 180 * (np.floor(x) + e))); legs(p, (-.21, .09, .08), (.19, .09, -.08)); a = np.pi * (np.floor(x) + e); hand(p, (-.30 - .10 * np.cos(a), 1.34 + .10 * np.sin(a), -.34), (60, 0, -40), (-1, .5, .1)); swing(p, -30, 0, 8, 10)


f.clip('wind', 4 * BT, loop=True, fn=wind, events=[(k * BT + .02, 'crank') for k in range(4)], follow=SW)


def vanish_(p, t, u): k = key(t, (0, 0), (.14, -.12, 'out'), (.42, 1, 'in'), (.5, 1)); thin(p, max(k, 0), 0); p.squash('root', 1 - .5 * max(-k, 0)); face(p, 0, 0, bump(t, 0, .4)); p.rot('head', 0, 0, 0); legs(p); hand(p, lerp((-.56, .80, .12), (-.30, 1.0, .30), ramp(t, 0, .2))); swing(p, 0, 0, 5); flaps(p, 0); p.move('head', y=.18 * bump(t, .10, .5))      # noqa: E302,E704


def appear(p, t, u): thin(p, np.clip(key(t, (0, 1), (.08, .95), (.28, 0, 'back')), 0, 1), 0); p.move('head', y=key(t, (.0, .20), (.24, .26), (.36, -.05, 'in'), (.5, 0))); face(p, -1 if t > .3 else 0, 0, 1 - ramp(t, .3, .4)); legs(p); hand(p, lerp((-.56, .80, .12), (-.86, 1.24, .20), bump(t, .12, .5))); swing(p, 0, 0, 5 + 44 * bump(t, .12, .5)); flaps(p, 50 * bump(t, .1, .45)); p.rot('ham', 0, 0, 34 if t < .34 else -34)      # noqa: E302,E704


f.clip('vanish', .5, fn=vanish_, events=[(.42, 'gone')]); f.clip('appear', .5, fn=appear, events=[(.28, 'land')], follow=SW)


def die(p, t, u):                                                                                                              # overwound: rings himself up, the head flies off on its spring, the case folds shut and falls on its face
    a = ramp(t, .0, .30); r = np.sin(t * 90) * bump(t, .02, .50); q = key(t, (.36, 0), (.50, 1, 'out'), (.78, .75), (1.02, .05, 'in'), (1.4, 0)); b = key(t, (.62, 0), (1.02, 1, 'in'), (1.14, .95, 'out'), (1.24, 1, 'in')); e = 1 - ramp(t, 1.02, 1.12) * .0
    p.rot('root', 88 * b, 0, 0); p.move('root', y=.10 * b, z=-.45 * b); p.squash('body', 1 - .14 * bump(t, .28, .5) + .10 * a * (t < .36)); p.rot('body', -8 * a * (1 - b), 0, 5 * r); p.move('head', y=.62 * q * e + .06 * b, z=.0); p.rot('head', -30 * q - 40 * b, 50 * q, 10 * r + 30 * q); face(p, 0, 1 - .0 * a, 1); p.rot('mustL', 0, 0, -540 * ramp(t, .1, 1.1)); p.rot('mustR', 0, 0, 700 * ramp(t, .1, 1.1)); p.rot('ham', 0, 0, 36 * np.sign(r) if abs(r) > .05 else 0); p.rot('jaw', 26); flaps(p, key(t, (.25, 0), (.45, 130, 'out'), (1.0, 100), (1.1, 30))); p.rot('pend', 0, 0, 40 * np.sin(t * 20) * (1 - b)); p.turn('key', spin((0, .62, -1), -900 * ramp(t, 0, 1.1)))
    legs(p, (-.18, .09, 0), (.18, .09, 0)) if b < .02 else [p.rot('leg' + n, -6 * b, 0, s * 10 * b) or p.rot('foot' + n, 50 * b) for n, s in (('L', -1), ('R', 1))]; hand(p, lerp((-.56, .80, .12), (-.80, 1.45, .10), a)) if b < .02 else p.rot('armL', -40 * b, 0, -100); swing(p, -20 * b, 0, 5 + 85 * a)


f.clip('die', 1.4, fn=die, events=[(.36, 'pop'), (1.02, 'land')], follow=SW[2:])

f.hit('bob', 'sphere', .24, (0, 0, .02), 'weak', 'open'); f.hit('body', 'box', (.78, .92, .66), (0, .24, 0)); f.hit('head', 'sphere', .36, (0, .235, .05)); f.hit('foreR', 'capsule', (.13, .95), (.06, -.45, .02), 'armor'); f.hit('footL', 'sphere', .20, (0, .10, .05)); f.hit('footR', 'sphere', .20, (0, .10, .05))
f.point('hand', 'blade', tuple(BR + V3(.04, -.25, .02)), model=True); f.point('mouth', 'head', (0, 1.57, .33), model=True); f.point('blade', 'blade', tuple(BR + V3(.04, -.25, .02)), model=True); f.point('heart', 'bob', (0, 1.02, .22), model=True)

if __name__ == '__main__': f.main()
