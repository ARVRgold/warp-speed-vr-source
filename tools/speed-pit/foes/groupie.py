"""GROUPIE: a shop-window dummy with every pass there ever was and nowhere to be. Moves only when nobody looks. White china, no face, a hole where an eye should be; the only eye is the camera on its neck. Proud of: having been there. Hit: it rocks like a vase."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3a import *                                                                                                                # noqa: F401,F403

f = Foe('groupie', 'GROUPIE', 'It only wants one picture. Then one more.', floor=3, size=1.8, radius=.32, height=1.84, tex=1024, pen=.0052, accent='#b8f52a', stats=dict(hp=200, speed=4.4), stride=1.3, aim='head', aimLimit=(70, 30), outline=.9, pitch=6)
SH, EL, HA = V3(-.180, 1.385, 0), V3(-.215, 1.120, -.015), V3(-.225, .880, .030); HI, KN, AN = V3(-.078, .905, 0), V3(-.084, .515, .015), V3(-.085, .135, -.015); FN = HA + V3(0, -.080, .005)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .92, 0)); f.bone('chest', 'hips', (0, 1.13, 0)); f.bone('neck', 'chest', (0, 1.43, 0)); f.bone('head', 'neck', (0, 1.555, 0)); f.bone('wig', 'head', (0, 1.68, -.02)); f.bone('hem', 'hips', (0, .90, 0))
for s, S_ in ((1, 'L'), (-1, 'R')):
    m = V3(s, 1, 1); f.bone('arm' + S_, 'chest', SH * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('hand' + S_, 'fore' + S_, HA * m); f.bone('fing' + S_, 'hand' + S_, FN * m); f.bone('leg' + S_, 'hips', HI * m); f.bone('shin' + S_, 'leg' + S_, KN * m); f.bone('foot' + S_, 'shin' + S_, AN * m)
CA = V3(.0, 1.100, .165); f.bone('cam', 'chest', CA); PA = [V3(-.085, 1.185, .130), V3(.085, 1.215, .125), V3(-.040, 1.300, .125)]
for i, q in enumerate(PA): f.bone('pass%d' % i, 'chest', q + V3(0, .055, 0))

# ---- china: every piece hard, a ball in every joint
S = Sculpt(res=.0060, zone='china', bone='head'); S.add(ell((0, 1.655, -.004), (.098, .132, .112))).add(ell((0, 1.592, .026), (.068, .076, .080)), .035).add(ell((0, 1.632, .104), (.012, .034, .016)), .018)
for s in (-1, 1): S.cut(ell((s * .041, 1.668, .122), (.028, .018, .020)), .016)
S.cut(extrude((.043, 1.664, .085), [(-.030, .012), (-.014, .040), (.010, .030), (.030, .044), (.036, .008), (.052, -.016), (.022, -.022), (.012, -.050), (-.006, -.022), (-.026, -.018)], .048, .0), .002, 'hollow')
f.sculpt('face', S, tris=900, weights='head', dens=1.3); f.add('ember', globe((.046, 1.664, .062), .013, 8, 5), 'ember', 'head', line=0, contact=0)
f.add('neck', merge(pipe([(0, 1.415, -.008), (0, 1.47, -.004), (0, 1.565, .0)], [.050, .038, .042], 9, 4)), 'china', 'neck', line=.9); f.add('collar', ring((0, 1.452, -.004), .043, .010, 12, 5), 'joint', 'neck', line=.6, contact=.4)
S = Sculpt(res=.0070, zone='wig', bone='wig'); S.add(ell((0, 1.700, -.018), (.120, .118, .132))).add(box((0, 1.600, -.040), (.116, .095, .088), .034), .03).cut(box((0, 1.560, .120), (.079, .138, .112), .02), .008).cut(box((0, 1.46, 0), (.2, .036, .2), 0), .004).cut(ell((0, 1.640, -.004), (.096, .130, .110)), .003)
f.sculpt('wig', S, tris=520, weights='wig')
f.add('armL', pipe([SH, (SH + EL) / 2, EL], [.036, .033, .027], 8, 4), 'china', 'armL', line=.9, dens=.9); f.add('foreL', pipe([EL, (EL + HA) / 2, HA], [.029, .029, .019], 8, 4), 'china', 'foreL', line=.9, dens=.9); f.add('ballsL', globe(EL, .034, 9, 6), 'joint', 'foreL', line=.7, contact=.3); f.add('wristL', globe(HA, .024, 8, 5), 'joint', 'handL', line=.7, contact=.3)
S = Sculpt(res=.0048, zone='china', bone='handL'); S.add(ell(HA + V3(0, -.048, .004), (.015, .042, .031)))
for z, L, w in ((-.024, .092, -.016), (-.008, .112, -.004), (.009, .108, .006), (.025, .090, .018)): a = HA + V3(0, -.078, z); S.add(cone(a, a + V3(-.006, -L * .5, w * .5), .0088, .0078), .004).add(cone(a + V3(-.006, -L * .5, w * .5), a + V3(.004, -L, w), .0078, .0050), .003)
S.add(cone(HA + V3(.004, -.030, .026), HA + V3(.014, -.092, .062), .010, .0058), .006); f.sculpt('handL', S, tris=300, weights=lambda V: (lambda k: dict(fingL=k, handL=1 - k))(ss(HA[1] - .070, HA[1] - .092, V[:, 1])), dens=1.1)
f.add('sleeveL', merge(pipe([SH + (.050, .020, 0), SH + (.0, .000, 0), SH + (-.024, -.105, -.004)], [.050, .050, .044], 9, 4, cap='flat'), horn(SH + (.030, .010, 0), SH + (-.075, .105, -.004), .056, (-.004, .020, 0), 8, 4, 1., .75)), 'dress', 'armL', line=1., contact=.7); f.mirror('armL', 'foreL', 'ballsL', 'wristL', 'handL', 'sleeveL')
f.add('legL', pipe([HI + (0, .02, 0), (HI + KN) / 2, KN], [.056, .050, .040], 9, 4), 'china', 'legL', line=.9, dens=.9); f.add('shinL', pipe([KN, KN * .72 + AN * .28 + (0, 0, -.012), AN], [.041, .045, .024], 9, 5), 'china', 'shinL', line=.9, dens=.9); f.add('kneeL', globe(KN, .045, 9, 6), 'joint', 'shinL', line=.7, contact=.3); f.add('ankleL', globe(AN, .029, 8, 5), 'joint', 'footL', line=.7, contact=.3); f.mirror('legL', 'shinL', 'kneeL', 'ankleL')
S = Sculpt(res=.0060, zone='china', bone='footL'); S.add(cone(AN + V3(0, -.018, .004), (-.085, .040, .070), .024, .024)).add(ell((-.087, .024, .098), (.030, .020, .040)), .02).cut(box((-.085, -.10, 0), (1, .10, 1), 0), .003); f.sculpt('footL', S, tris=170, weights='footL')                                     # bare, on tiptoe
S = Sculpt(res=.0060, zone='shoe', bone='footR'); S.add(cone((.085, .115, -.018), (.085, .072, .072), .032, .034)).add(ell((.087, .062, .098), (.040, .030, .052)), .02).add(box((.087, .020, .092), (.039, .020, .056), .012), .01, 'sole').add(cone((.085, .100, -.030), (.085, .010, -.040), .026, .014), .008, 'sole').cut(box((0, -.10, 0), (1, .10, 1), 0), .003).cut(ell((.085, .142, .020), (.026, .034, .052)), .006, 'china'); f.sculpt('footR', S, tris=260, weights='footR')
# ---- the dress, passes, camera
S = Sculpt(res=.0085, zone='dress', bone='chest'); S.add(ell((0, 1.335, -.004), (.152, .120, .098))).add(ell((0, 1.120, 0), (.108, .170, .086)), .05).add(lathe((0, 0, 0), [(0, 1.08), (.104, 1.06), (.140, .95), (.180, .78), (.216, .600), (.206, .594), (.166, .76), (0, .92)], .006), .03)
f.sculpt('dress', S, tris=760, weights=lambda V: (lambda k, h: dict(hem=h, hips=(1 - h) * k, chest=(1 - h) * (1 - k)))(ss(1.16, 1.02, V[:, 1]), ss(.90, .66, V[:, 1])), wobble=lambda V: .3 * ss(.80, .62, V[:, 1]))
for i, (q, c) in enumerate(zip(PA, ('acid', 'pink', 'cyan'))):
    s = -1 if q[0] < 0 else 1; f.add('band%d' % i, pipe([(-s * .050, 1.452, -.030), (-s * .066, 1.440, .045), (q[0] * .5 - s * .02, 1.355, .108), (q[0], q[1] + .060, .126 + .004 * i)], .0085, 4, 7, flat=.35, up=(1, 0, 0), cap='flat'), c, 'chest', line=.5, contact=.4)
    f.add('band%db' % i, pipe([(s * .050, 1.452, -.030), (s * .070, 1.440, .045), (q[0] + s * .012, 1.350, .112), (q[0], q[1] + .060, .126 + .004 * i)], .0085, 4, 7, flat=.35, up=(1, 0, 0), cap='flat'), c, 'chest', line=.5, contact=.4)
    f.add('card%d' % i, merge(rounded((.092, .124, .010), .004, (0, 0, (6, -7, 3)[i]), q + V3(0, 0, .006 + .008 * i))), 'card' + c, 'pass%d' % i, line=.9, contact=.5, dens=1.5)
f.add('strap', pipe([(-.058, 1.458, -.030), (-.095, 1.40, .055), (-.115, 1.25, .115), (-.100, 1.13, .150)], .0095, 4, 8, flat=.4, up=(1, 0, 0), cap='flat'), 'strap', 'chest', line=.5, contact=.4); f.add('strapb', pipe([(.058, 1.458, -.030), (.095, 1.40, .055), (.115, 1.25, .115), (.100, 1.13, .150)], .0095, 4, 8, flat=.4, up=(1, 0, 0), cap='flat'), 'strap', 'chest', line=.5, contact=.4)
f.add('camera', merge(rounded((.205, .125, .075), .018, (0, 0, 0), CA), rounded((.070, .036, .050), .010, (0, 0, 0), CA + (.0, .072, .0)), turned([(0, 0), (.054, 0), (.056, .022), (.047, .026), (.047, .052), (.040, .056), (0, .056)], 16, zones=['chrome', 'chrome', 'chrome', 'cambody', 'chrome', 'cambody']).at(CA + (0, -.006, .034), (90, 0, 0)), turned([(0, 0), (.014, 0), (.014, .012), (0, .012)], 8).at(CA + (-.074, .062, 0)).zoned('pink')), 'cambody', 'cam', line=.9, contact=.5, dens=1.2)
f.add('lens', globe(CA + (0, -.006, .082), (.041, .041, .018), 14, 6), 'lens', 'cam', line=.6, contact=0, dens=1.6); f.add('flash', rounded((.052, .030, .014), .005, (0, 0, 0), CA + (.066, .040, .040)), 'flash', 'cam', line=.7, contact=.2)

f.coat('china', '#ffffff', shade='#a99ce8', hi='#ffffff', shine=.9, dots=.7, scuff=0, grime=0, ao=.8); f.coat('joint', '#8f7ae0', shade='#40298c', hi='#e0d6ff', shine=.6, scuff=0, grime=0); f.coat('hollow', '#1a0a38', shade='#0c0420', light=0, crease=0, scuff=0, grime=0); f.coat('ember', '#c79aff', shade='#8a4dff', glow=1., ao=0, crease=0, scuff=0, grime=0); f.coat('wig', '#2c1a63', shade='#120632', hi='#a58cff', shine=.9, dots=.7, scuff=0, grime=0, ao=.6)
f.coat('dress', '#2a1a55', shade='#12072e', hi='#6d54c8', dots=.8, scuff=0, grime=0, ao=.7); f.coat('shoe', '#ff3f98', shade='#96125f', hi='#ffc0de', shine=.9, scuff=0, grime=0); f.coat('sole', '#ff7ac0', shade='#96125f', shine=.4, scuff=0, grime=0); f.coat('strap', '#ff7420', shade='#a02a3a', scuff=0, grime=0); f.coat('cambody', '#ff7420', shade='#a02a3a', hi='#ffd09a', shine=.5, scuff=0, grime=0); f.coat('chrome', '#cfd8ee', shine=.6, dots=0, solid=0, light=0, scuff=0, grime=0); f.coat('lens', '#12062a', shade='#080214', shine=1., glow=.4, ao=0, light=0, crease=0, scuff=0, grime=0); f.coat('flash', '#fffbe0', shade='#cbb8ff', glow=.7, ao=0, scuff=0, grime=0)
for z, c, d in (('acid', ACID, '#4fae30'), ('pink', '#ff3f98', '#96125f'), ('cyan', '#24c8ee', '#136aa8')): f.coat(z, c, shade=d, scuff=0, grime=0); f.coat('card' + z, c, shade=d, shine=.4, light=0, scuff=0, grime=0, ao=.4, glow=.25)


@f.under
def pattern(t):
    x, y, z = t.P.T; d = t.at('dress'); a = np.arctan2(x, z); t.fill(d * t.at('dress') * t.edge(np.abs(y - .648) - .013), ACID); t.fill(d * t.edge(np.abs(y - .616) - .004), ACID); q = t.at('sleeveL', 'sleeveR'); t.fill(q * t.edge(np.abs(y - 1.292) - .006), ACID)
    for i, c in enumerate(('acid', 'pink', 'cyan')): k = t.at('card%d' % i); u, v = x - PA[i][0], y - PA[i][1]; t.fill(k * t.edge(np.maximum(np.abs(u) - .034, np.abs(v + .010) - .036)), '#ffffff'); t.fill(k * t.edge(np.maximum(np.abs(u) - .012, np.abs(v - .050) - .004)), '#2a1a55')
    h = t.at('wig'); t.fill(h * t.edge(np.abs(y - 1.735 - .010 * np.sin(a * 9)) - .013) * (y > 1.6), '#7a5ce8'); t.fill(h * t.edge(np.abs(y - 1.757 - .008 * np.sin(a * 9 + .6)) - .004), '#c8b4ff')


@f.over
def drawings(t):
    chrome(t, t.at('chrome'), sky='#ffffff', mid='#b7a9f2', horizon='#2a1660', ground='#8f7ae6', deep='#3a2478'); x, y, z = t.P.T
    for i in range(3): q = PA[i]; k = t.at('card%d' % i) * (z > .12); u, v = x - q[0], y - q[1]; t.fill(k * t.edge(np.hypot(u, (v - .002) / 1.15) - .014), '#2a1a55'); t.fill(k * t.edge(np.hypot(u / 1.35, (v + .040) / 1.) - .018) * (v > -.045), '#2a1a55')                    # a head and shoulders without a face
    def crack(pts, on, w=.0034):                                                                                                  # noqa: E306
        q = np.array(pts, float); t.stroke(q, w * 1.9, '#3a1f9a', on=on, smooth=False, depth=8, taper=(.0, .5)); t.stroke(q, w * .95, '#a07cff', on=on, smooth=False, depth=8, taper=(.0, .5))
    F = 'china'; crack([(.058, 1.614, .10), (.050, 1.596, .10), (.060, 1.578, .09), (.044, 1.560, .09), (.050, 1.540, .08)], F); crack([(.017, 1.655, .11), (.000, 1.648, .12), (-.014, 1.655, .115), (-.030, 1.640, .10), (-.052, 1.645, .10), (-.066, 1.628, .08)], F); crack([(.050, 1.596, .10), (.030, 1.590, .11), (.018, 1.600, .11)], F, .0026); crack([(.042, 1.704, .10), (.036, 1.722, .10)], F)
    L = lambda a, b, k, dx=0, dz=.03: tuple(a + (b - a) * k + V3(dx, 0, dz))                                                       # noqa: E731
    crack([L(EL, HA, .15, -.012), L(EL, HA, .28, .010), L(EL, HA, .38, -.010), L(EL, HA, .55, .006), L(EL, HA, .66, -.012)], F); m = V3(-1, 1, 1); crack([L(KN * m, AN * m, .16, .012), L(KN * m, AN * m, .28, -.012), L(KN * m, AN * m, .36, .014), L(KN * m, AN * m, .50, -.006), L(KN * m, AN * m, .62, .010)], F); crack([L(HI, KN, .55, .02), L(HI, KN, .68, -.01), L(HI, KN, .78, .02)], F)
    c = t.at('lens') * (z > CA[2] + .07); r = np.hypot(x - CA[0], y - CA[1] + .006); t.fill(c * t.edge(np.abs(r - .026) - .0075), ACID); t.fill(c * t.edge(r - .0095), '#f6ffd0'); t.fill(c * t.edge(np.hypot(x + .014, y - CA[1] - .012) - .0062), '#ffffff')
    d = t.at('dress') * (z > 0); t.decal((0, .850, .15), (0, .1, 1), .165, lambda cv: (cv.put(cv.mask(star((0, 0), 20, 46, 5, deg=90, jitter=0)), '#ffffff'), cv.put(cv.mask(star((0, 0), 12, 28, 5, deg=90, jitter=0)), '#ff3f98')), on='dress', depth=.08)


# ---- stands the way it was put
SW = [(['pass0', 'pass1', 'pass2'], 2.4, .22), ('hem', 3.2, .4, .22)]
FL_, FR_ = V3(*AN), V3(*AN) * (-1, 1, 1); REST = dict(hips=(0, 0, 0), hr=(0, 0, 0), cr=(0, 0, 0), nr=(0, 0, 0), dr=(0, 0, 0), l=V3(-.235, .885, .06), r=V3(.235, .885, .06), wl=(0, 0, 0), wr=(0, 0, 0), pl=(-.6, 0, -1), pr=(.6, 0, -1), fl=0., fr=0., a=FL_, b=FR_, ta=0., tb=0., ka=(-.1, 0, 1), kb=(.1, 0, 1), cam=None, cd=(0, 0, 0), root=(0, 0, 0))
POSE = [
    dict(hips=(.035, -.010, 0), hr=(0, 6, 5), cr=(0, -10, -9), dr=(0, 38, 6), r=V3(.190, 1.030, .050), pr=(1, 0, -.35), wr=(0, 0, 40), fr=10., l=V3(-.40, 1.10, .20), wl=(0, 0, -58), pl=(-.5, -.6, -.6), a=(-.125, .135, .13), ta=-6.),                                                     # the window: hand on hip
    dict(hips=(-.030, -.012, 0), hr=(0, -8, -4), cr=(-4, 4, 6), dr=(4, -14, 16), l=V3(-.36, 1.19, .24), r=V3(.38, 1.16, .22), wl=(-40, 0, -80), wr=(-40, 0, 80), pl=(-.4, -1, -.3), pr=(.4, -1, -.3), a=(-.080, .135, -.05), b=(.110, .135, .12)),                                    # and this is the living room
    dict(hips=(0, -.012, 0), cr=(3, 0, 0), dr=(8, 0, 13), l=V3(-.125, 1.560, .215), r=V3(.125, 1.560, .215), wl=(-10, 0, 40), wr=(-10, 0, -40), pl=(-1, -.8, -.1), pr=(1, -.8, -.1), fl=34., fr=34., cam=(0, 1.655, .185), a=(-.10, .135, .06)),                                       # the camera is its face
    dict(hips=(0, -.050, .04), hr=(6, 8, 0), cr=(10, -14, 6), nr=(6, 0, 16), dr=(-8, 0, 50), l=V3(-.20, 1.300, .500), wl=(-70, 0, 0), pl=(-1, -.6, 0), fl=-14., r=V3(.250, .930, -.20), a=(-.095, .135, -.30), b=(.090, .135, .30), ta=26.),                                   # caught in the middle of a step, the head has fallen to one side
    dict(root=(0, 180, 0), hips=(0, -.020, 0), hr=(-6, 0, 0), cr=(-12, 0, 4), nr=(-8, 60, 0), dr=(-6, 120, 12), l=V3(-.250, .900, -.10), r=V3(.26, .900, -.12), wl=(40, 0, 0), wr=(40, 0, 0), a=(-.09, .135, .10), b=(.09, .135, -.12)),                                            # its back to you, its face as well
    dict(hips=(0, -.330, -.30), hr=(62, 0, 0), cr=(22, 0, 6), nr=(-44, 0, 0), dr=(-36, 0, 38), l=V3(-.27, .175, .52), r=V3(.33, .175, .30), wl=(-60, 0, -10), wr=(-60, 0, 10), pl=(-1, .5, -.6), pr=(1, .5, -.6), a=(-.30, .135, -.42), b=(.28, .135, -.22), ka=(-1, .8, .8), kb=(1, .8, .8), cam=(0, .52, .34), cd=(20, 0, 0)),   # down on all fours
    dict(hips=(0, -.030, .02), hr=(12, 0, 0), cr=(20, 0, 0), nr=(-10, 0, 40), dr=(-20, 0, 118), l=V3(-.130, 1.330, .660), r=V3(.150, 1.360, .640), wl=(-62, -14, 0), wr=(-62, 14, 0), pl=(-1, -.2, .1), pr=(1, -.2, .1), fl=-18., fr=-18., a=(-.10, .135, .26), b=(.10, .135, -.24), tb=24.)]                      # there; upside down


def stand(p, q=None, k=1., to=None, **kw):
    """A pose out of numbers; `to` with k blends two of them."""
    A = dict(REST, **(q or {})); B = dict(REST, **to) if to else A; g = lambda n: lerp(A[n], B[n], k)                              # noqa: E731
    v = {n: g(n) for n in REST if n != 'cam'}; v.update(kw); p.rot('root', *v['root']); p.move('hips', *v['hips']); p.rot('hips', *v['hr']); p.rot('chest', *v['cr']); p.rot('neck', *v['nr']); p.rot('head', *v['dr']); p.size('neck', 1, 1.35, 1); p.size('head', .84, .84 / 1.35, .84)
    G = rot(tuple(v['root'])); T = lambda q_: G @ V3(*q_)                                                                         # noqa: E731
    for n, h, w, o, fi, an, to_, kn in (('L', 'l', 'wl', 'pl', 'fl', 'a', 'ta', 'ka'), ('R', 'r', 'wr', 'pr', 'fr', 'b', 'tb', 'kb')):
        p.rot('foot' + n, v[to_]); p.ik('leg' + n, 'shin' + n, 'foot' + n, T(v[an]), T(v[kn])); p.rot('hand' + n, *v[w]); p.ik('arm' + n, 'fore' + n, 'hand' + n, T(v[h]), T(v[o]), flat=False); p.rot('fing' + n, v[fi])
    A_, T_ = p.world(); i = p.sk.i('hips'); fr, bk, wd = .205, -.205, .205                                                        # the skirt makes room for the knees
    for n in 'LR':
        a = np.linalg.solve(A_[i], T_[p.sk.i('shin' + n)] - T_[i]); y = a[1] + .92; r = float(np.interp(y, (.60, .78, .95), (.205, .172, .135))); w = max(float(ss(.90, .66, y)), .30); fr = max(fr, .205 + (a[2] + .070 - r) / w); bk = min(bk, -.205 + (a[2] - .055 + r) / w); wd = max(wd, .205 + (abs(a[0]) + .050 - r) / w)
    fr, bk, wd = min(fr, .46), max(bk, -.36), min(wd, .33); p.size('hem', wd / .205, 1, (fr - bk) / .41); p.move('hem', z=(fr + bk) / 2)
    c = kw.get('cam_', None)
    if c is None:
        w = p.where('cam'); ca, cb = (w if A['cam'] is None else T(A['cam'])), (w if B['cam'] is None else T(B['cam'])); c = lerp(ca, cb, k)
        if A['cam'] is None and B['cam'] is None: return p
    put(p, 'cam', at=c); p.face('cam', G @ rot(tuple(v['cd']))); return p


f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: (stand(p, POSE[0]), p.rot('pass0', 0, 0, 3 * wave(u)), p.rot('pass1', 0, 0, 3 * wave(u, 1, .3)), p.rot('head', 0, 5 * wave(u))))
for i, q in enumerate(POSE): f.clip('pose%d' % i, .5, fn=lambda p, t, u, q=q: (stand(p, q), p.rot('pass0', 0, 0, 5 * bump(t, 0, .5)), p.rot('pass1', 0, 0, -5 * bump(t, 0, .5))))


def spawn(p, t, u):                                                                                                            # put together from below, the head comes last and the wrong way round
    stand(p, POSE[0]); a = key(t, (0, .02), (.26, 1.06, 'out'), (.36, 1)); p.size('root', a ** .3, a, a ** .3); b = key(t, (.30, .02), (.46, 1.2, 'out'), (.56, 1)); [grow(p, 'arm' + n, b) for n in 'LR']; h = key(t, (.50, .02), (.66, 1.25, 'out'), (.78, 1)); grow(p, 'neck', h); p.rot('head', 0, 300 * key(t, (.60, 1), (1.0, 0)))


f.clip('spawn', 1.05, fn=spawn, events=[(.30, 'clack'), (.46, 'clack'), (.66, 'clack')], follow=SW)


def hurt(p, t, u): k = hit(u); stand(p, POSE[0]); p.rot('root', -13 * k, 0, 6 * k); p.move('root', y=.02 * k); p.rot('head', -16 * k, 30 * k); p.rot('wig', -12 * k, 14 * k); [p.rot('pass%d' % i, -30 * k) for i in range(3)]                                # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):                                                                                                             # rocks like a vase on a shelf; the head goes all the way round
    stand(p, dict(l=V3(-.40, 1.02, .10), r=V3(.40, 1.02, .10), wl=(0, 0, -60), wr=(0, 0, 60), dr=(6, 0, 14))); p.rot('root', 11 * np.cos(TAU * u), 0, 11 * np.sin(TAU * u)); p.rot('head', 0, 360 * u); p.rot('wig', 0, -30 * wave(u), 0); p.move('root', x=.05 * np.sin(TAU * u), z=-.05 * np.cos(TAU * u))


f.clip('stun', 1.6, loop=True, fn=stun, follow=SW, floor='plant')


def taunt(p, t, u):                                                                                                            # one picture together: cheek to cheek, two fingers up, flash; it stays like that
    k = key(t, (0, 0), (.30, 1, 'back'), (1.2, 1)); C = V3(.34, 1.62, .47)
    stand(p, POSE[0], k, dict(hips=(.02, -.03, 0), hr=(0, 10, 6), cr=(4, 12, 8), nr=(0, 0, 10), dr=(0, 22, 24), r=C + V3(.045, -.045, .035), wr=(-20, 0, -30), pr=(1, -.8, 0), fr=40., l=V3(-.215, 1.52, .20), wl=(-165, 0, 30), pl=(-.8, -1, -.2), a=(-.12, .135, .06)), cam_=lerp(p.where('cam'), C, k)); p.face('cam', rot((0, 200 * k, -10 * k))); p.rot('root', 0, 0, 3 * bump(t, .42, .60))


f.clip('taunt', 1.2, fn=taunt, events=[(.45, 'flash')], follow=SW)
WIDE = dict(hips=(0, .0, -.06), hr=(-6, 0, 0), cr=(-14, 0, 0), nr=(14, 0, 0), dr=(14, 0, 0), l=V3(-.52, 1.68, .22), r=V3(.52, 1.68, .22), wl=(-50, 0, 30), wr=(-50, 0, -30), pl=(-1, -.6, -.4), pr=(1, -.6, -.4), fl=-26., fr=-26., a=(-.11, .135, -.16), b=(.11, .135, .12), ta=14.)
HUG = dict(hips=(0, -.035, .16), hr=(14, 0, 0), cr=(20, 0, 0), nr=(-12, 0, 0), dr=(-14, 0, 34), l=V3(.02, 1.300, .600), r=V3(-.02, 1.180, .600), wl=(-20, 60, 0), wr=(-20, -60, 0), pl=(-1, .1, .3), pr=(1, .1, .3), fl=30., fr=30., a=(-.11, .135, -.20), b=(.11, .135, .34), ta=30.)


def tell_grab(p, t, u): k = key(t, (0, 0), (.32, 1, 'back'), (.60, 1)); s = tremble(t, .30, .40, .60, 12); stand(p, POSE[0], k, WIDE); p.rot('head', 0, 6 * s, 3 * s); p.rot('chest', 0, 0, .8 * s)                                                                     # noqa: E302,E704


def do_grab(p, t, u):
    c = key(t, (0, 0), (.12, 1, 'in'), (.34, 1)); o = key(t, (.34, 0), (.80, 1))
    if o <= 0: stand(p, WIDE, c, HUG)
    else: stand(p, HUG, o, POSE[0])
    p.size('chest', 1 + .06 * bump(t, .08, .3))


f.clip('tell_grab', .60, fn=tell_grab, follow=SW); f.clip('do_grab', .80, fn=do_grab, events=[(.12, 'strike')], follow=SW[:1])


def die(p, t, u):                                                                                                              # tips over stiff; where it lands it is only parts
    a = key(t, (.08, 0), (.48, 1, 'in')); b = key(t, (.48, 0), (.62, .16, 'out'), (.72, 0)); stand(p, POSE[1]); p.rot('root', -88 * a + 20 * b); p.move('root', y=.10 * a, z=.30 * a); s = key(t, (.48, 0), (1.0, 1, 'out')); h = .22 * bump(t, .48, .80)
    p.rot('head', 0, 0, 0); G = np.linalg.inv(p.world()[0][p.sk.i('chest')])
    for n, d, sp in (('neck', (.10, -.10, -.46), 220), ('armL', (-.42, .0, .02), -110), ('armR', (.46, .0, -.10), 140), ('legR', (.22, .0, .30), 40), ('wig', (-.10, -.16, -.16), -60)): i = p.sk.i(n); q = p.sk.parent[i]; A = p.world()[0][q]; p.c[i, 3:6] += np.linalg.solve(A, V3(*d) * s + V3(0, h, 0)); p._w = None; p.rot(n, 0, sp * s if n in ('neck', 'wig') else 0, 0 if n in ('neck', 'wig') else sp * s)


f.clip('die', 1.15, fn=die, events=[(.48, 'land'), (.50, 'smash')], follow=[SW[0]])

f.hit('head', 'sphere', .155, (0, .105, 0), 'weak'); f.hit('chest', 'box', (.40, .36, .26), (0, .13, .03)); f.hit('hips', 'box', (.36, .34, .32), (0, -.06, 0)); f.hit('shinL', 'sphere', .16, (0, -.12, 0)); f.hit('shinR', 'sphere', .16, (0, -.12, 0)); f.hit('foreL', 'sphere', .15, (0, -.13, .01)); f.hit('foreR', 'sphere', .15, (0, -.13, .01)); f.hit('cam', 'sphere', .10, (0, 0, .02))
f.point('mouth', 'head', (0, 1.60, .11), model=True); f.point('lens', 'cam', CA + V3(0, 0, .10), model=True); f.point('flash', 'cam', CA + V3(.066, .04, .05), model=True)

if __name__ == '__main__': f.main()
