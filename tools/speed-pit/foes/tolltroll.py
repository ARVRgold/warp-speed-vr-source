"""TOLL TROLL: gatekeeper of the bridge, with a cash register where others keep a belly and the barrier over his shoulder. The drawer springs open now and then: what glows red in it = hit it. Origin between the feet.
The barrier stands beside him in the bind pose and is put into his right hand by every clip (club)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8 import *                                                                                                                 # noqa: F401,F403

f = Foe('tolltroll', 'TOLL TROLL', 'Crossing is free. Everything on you is not.', floor=FLOOR, size=3.2, radius=1.0, height=3.0, tex=2048, pen=.0120, accent='#3ae0c0', stats=dict(hp=600, speed=1.1), stride=1.32, aim='chest', aimLimit=(26, 12), outline=1.6, pitch=7)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, 1.02, -.12)); f.bone('chest', 'hips', (0, 1.50, -.10)); f.bone('head', 'chest', (0, 2.24, .22)); f.bone('jaw', 'head', (0, 2.20, .34)); f.bone('nose', 'head', (0, 2.40, .66)); f.bone('nose2', 'nose', (0, 2.24, .90)); f.bone('visor', 'head', (0, 2.60, .50)); f.bone('tuft', 'head', (0, 2.66, .20))
SH, EL, WR = V3(-.80, 1.98, -.08), V3(-1.17, 1.38, -.18), V3(-1.12, .72, .14); HS = .60; HD = (0, 0, 0)
for s, q in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + q, 'chest', SH * m); f.bone('fore' + q, 'arm' + q, EL * m); f.bone('hand' + q, 'fore' + q, WR * m); f.bone('leg' + q, 'hips', (s * .32, .92, -.12)); f.bone('shin' + q, 'leg' + q, (s * .37, .53, -.03)); f.bone('foot' + q, 'shin' + q, (s * .39, .15, -.08)); f.bone('ear' + q, 'head', (s * .32, 2.38, .18)); f.bone('brow' + q, 'head', (s * .15, 2.60, .58))
f.bone('reg', 'hips', (0, 1.30, .20)); f.bone('drawer', 'reg', (0, 1.10, .45)); f.bone('crank', 'reg', (.48, 1.42, .42)); BO = V3(2.3, .4, .0); f.bone('boom', 'root', tuple(BO)); HOLE = mitt_hole(WR, HD, HS); HR = HOLE * (-1, 1, 1); WRr = WR * (-1, 1, 1)

# ---- body: a waistcoat that has given up at the seams
S = Sculpt(res=.030, zone='vest', bone='chest'); S.add(ell((0, 1.72, -.10), (.74, .54, .50))).add(ell((0, 2.06, -.20), (.60, .34, .40)), .12).add(ell((0, 1.20, -.04), (.60, .44, .50)), .14, 'vest', 'hips').add(ell((0, .92, -.10), (.46, .24, .38)), .06, 'pants', 'hips').add(cone((0, 2.08, .02), (0, 2.26, .24), .30, .27), .06, 'skin', 'chest')
S.disp(lambda P: .012 * np.sin(P[:, 1] * 26 + 2 * np.abs(P[:, 0])) * ss(1.5, 1.2, P[:, 1]) * (P[:, 1] > .95)); f.sculpt('body', S, tris=1400, weights=Soft(.16), dens=.8, wobble=lambda V: .35 * ss(1.7, 1.2, V[:, 1]))
# ---- head: low between the shoulders, a nose for money
H = Sculpt(res=.0165, zone='skin', bone='head'); H.add(ell((0, 2.40, .36), (.36, .32, .33))).add(ell((0, 2.22, .46), (.40, .185, .30)), .07, 'skin', 'jaw').add(ell((0, 2.155, .60), (.285, .105, .18)), .05, 'skin', 'jaw').pair(ell((-.26, 2.335, .56), (.13, .11, .12)), .05).pair(cone((-.28, 2.40, .22), (-.62, 2.44, .06), .105, .075), .05, 'skin', 'earL').pair(cone((-.62, 2.44, .06), (-1.00, 2.32, -.06), .075, .014), .04, 'skin', 'earL')
H.pair(ell((-.56, 2.445, .125), (.22, .036, .05), (0, -22, 0)), .02, 'inner', 'earL', op=1); H.cut(ell((0, 2.235, .74), (.300, .050, .26), (-6, 0, 0)), .012, 'maw', 'jaw'); H.pair(ell((-.155, 2.62, .57), (.150, .046, .075), (0, 0, -10)), .035, 'skin', 'browL')
f.sculpt('head', H, tris=1750, weights=Soft(.05), dens=1.25)
f.add('nose', solid(pipe([(0, 2.46, .58), (0, 2.45, .74), (0, 2.38, .90), (0, 2.26, 1.00), (0, 2.14, 1.02)], [.100, .118, .125, .140, .118], 12, 12)), 'nose', Chain(['nose', 'nose2'], (0, 2.10, 1.02), .6), line=1., contact=.7, wobble=.4); f.add('wart', merge(globe((.105, 2.42, .86), (.040, .040, .040), 7, 5), globe((-.07, 2.30, 1.10), (.030, .030, .030), 7, 5)), 'wart', 'nose', line=.6, contact=.4)
f.eye('eyeL', (-.160, 2.475, .600), .118, 'head', deg=(0, -8, 0), iris='#ffc81f', pupil=.34, irisr=.60, white='#ffffff', lid='#1fa8b8', lidopen=30, lidtilt=8, low='#1fa8b8', lowopen=30, glow=.95, dens=1.5, n=12); f.get('eyeL').contact = 0; f.get('eyeL').line = .4
f.add('tusks', merge(*[solid(horn((s * .205, 2.185, .735), (s * .235, 2.375, .765), .048, bend=(s * .02, 0, .03), n=7, rows=4)) for s in (-1, 1)], *[rounded((.062, .070, .045), .012, (0, 9 * k, 0), (.075 * k, 2.215, .775 - .012 * abs(k))) for k in (-1, 0, 1)]), 'teeth', 'jaw', line=.5, contact=.2); f.add('gold1', rounded((.064, .074, .047), .012, (0, 0, 0), (0.0, 2.216, .779)), 'gold', 'jaw', line=.5, contact=.1)
# ---- the eyeshade of a man who counts by lamplight, a pencil behind the ear
f.add('band', pipe([(np.sin(a) * .372, 2.565 + .02 * np.cos(a), .34 + np.cos(a) * .335) for a in np.arange(18) / 18 * TAU], .034, 5, 18, closed=True, flat=.6), 'strap', 'visor', line=.7, contact=.4)
f.add('shade', sheet(lambda u, v: np.stack([np.sin(np.radians(166 * (u - .5))) * (.375 + .215 * v), 2.590 + .02 * np.cos(np.radians(166 * (u - .5))) + .085 * v * np.cos(np.radians(150 * (u - .5))), .34 + np.cos(np.radians(166 * (u - .5))) * (.340 + .300 * v)], 1), 14, 2, .020, zones=('shade', 'shade2')), 'shade', 'visor', line=.9, contact=.2)
f.add('tuft', merge(*[solid(horn((x, 2.62, z), (x * 2.2 + dx, 2.62 + h, z - .10), .085, bend=(dx * .4, .04, 0), n=6, rows=4, flat=.7)) for x, z, dx, h in ((-.10, .28, -.08, .30), (.02, .20, .02, .42), (.13, .26, .10, .28), (-.02, .06, -.05, .26))]), 'hair', 'tuft', line=.9, contact=.5, wobble=.3)
f.add('pencil', merge(pipe([(.40, 2.47, .05), (.415, 2.50, .52)], .024, 6, 2, cap='flat').zoned('gold'), solid(horn((.415, 2.50, .52), (.4175, 2.507, .60), .024, n=6, rows=2, power=1.)).zoned('teeth'), pipe([(.3985, 2.467, .0), (.40, 2.47, .05)], .026, 6, 2, cap='flat').zoned('bow')), 'gold', 'head', line=.6, contact=.3)
f.add('bow', merge(*[solid(horn((0, 2.02, .44), (s * .27, 2.03, .44), .105, n=7, rows=4, flat=.5, power=.32)) for s in (-1, 1)], globe((0, 2.02, .47), (.062, .062, .052), 8, 6)), 'bow', 'chest', line=.9, contact=.5)
# ---- arms down to the floor, shirt sleeves, sleeve garters
A = Sculpt(res=.027, zone='shirt', bone='armL'); A.add(ell(tuple(SH + (.02, .02, 0)), (.37, .36, .37))).add(cone(SH, EL, .29, .225), .06, 'shirt', 'armL').add(cone(EL, lerp(EL, WR, .82), .225, .185), .06, 'shirt', 'foreL').disp(lambda P: .010 * np.sin(P[:, 1] * 30 + P[:, 2] * 8)); f.sculpt('armL', A, tris=800, weights=Soft(.12), dens=.9); f.mirror('armL')
f.add('garterL', ring(tuple(lerp(SH, EL, .62)), .262, .048, 16, 6).at(tuple(-lerp(SH, EL, .62))).at((0, 0, 0), R=look(SH - EL)).at(tuple(lerp(SH, EL, .62))), 'garter', 'armL', line=.8, contact=.5); f.mirror('garterL'); f.add('cuffL', turned([(.150, 0), (.215, .0), (.245, .13), (.200, .155)], 13, at=tuple(lerp(EL, WR, 1.0)), R=look(EL - WR)), 'cuff', 'foreL', line=.9, contact=.5); f.mirror('cuffL')
f.add('linkL', globe(tuple(lerp(EL, WR, .92) + (-.215, .0, .06)), (.045, .045, .045), 7, 5), 'gold', 'foreL', line=.6, contact=.2); f.mirror('linkL')
G = Sculpt(res=.024, zone='skin', bone='handL'); mitt(G, WR, HD, HS, 'handL', 'hand', curl=.9, cuff=False); f.sculpt('handL', G, tris=480, weights='handL', dens=1.); f.mirror('handL')
# ---- short legs, bare feet
f.add('legL', pipe([(-.27, 1.02, -.12), (-.32, .92, -.12), (-.37, .53, -.03), (-.39, .20, -.08)], [.26, .27, .205, .185], 11, 8), 'pants', Chain(['legL', 'shinL'], (-.39, .15, -.08), .6), line=.9, contact=.6); f.mirror('legL'); f.add('hemL', turned([(.19, .0), (.225, .01), (.225, .10), (.18, .105)], 13, at=(-.39, .20, -.08)), 'bow', 'shinL', line=.8, contact=.5); f.mirror('hemL')
T = Sculpt(res=.021, zone='skin', bone='footL'); T.add(ell((-.41, .125, .03), (.195, .125, .27))).add(ball((-.41, .085, .32), .088), .03).add(ball((-.545, .075, .27), .075), .03).add(ball((-.285, .08, .285), .080), .03).keep(plane((0, -1, 0), 0.), .01); f.sculpt('footL', T, tris=360, weights='footL', dens=.9); f.mirror('footL'); f.add('nailsL', same([globe(q, (.040, .030, .030), 7, 5) for q in ((-.41, .125, .385), (-.548, .108, .325), (-.285, .115, .345))]), 'nail', 'footL', line=.5, contact=.3); f.mirror('nailsL')
# ---- the register: his belly, and what he lives for
prof = [(.10, .97), (.72, .97), (.72, 1.23), (.52, 1.50), (.52, 1.74), (.44, 1.80), (.10, 1.80)]; f.add('regbox', plate([(z, y) for z, y in prof], .94, .028, deg=(0, -90, 0)), 'brass', 'reg', line=1., contact=.5, dens=1.1)
f.add('cheekL', plate([(z, y) for z, y in ((.08, .93), (.77, .93), (.77, 1.26), (.565, 1.54), (.565, 1.78), (.46, 1.86), (.08, 1.86))], .055, .016, at=(-.475, 0, 0), deg=(0, -90, 0)), 'brass2', 'reg', line=.9, contact=.3); f.mirror('cheekL')
f.add('window', rounded((.66, .165, .03), .012, (0, 0, 0), (0, 1.635, .525)), 'glass', 'reg', line=.8, contact=.2, dens=1.3); f.add('bell', merge(cupola(.115, 0, 90, 12, 4, .014).at((0, 1.80, .30)).zoned('gold'), globe((0, 1.925, .30), (.030, .030, .030), 7, 5).zoned('gold')), 'gold', 'reg', line=.8, contact=.4)
nk = V3(0, .20, .27) / np.hypot(.20, .27); [f.add('keys%d' % k, same([globe(V3(x, lerp(1.23, 1.50, v), lerp(.72, .52, v)) + nk * .035, (.046, .046, .036), 7, 5, (36.5 - 90 + 90, 0, 0)) for x in np.linspace(-.35, .35, 6)]), 'key%d' % k, 'reg', line=.6, contact=.4) for k, v in ((1, .20), (2, .50), (3, .80))]
f.add('tray', merge(rounded((.76, .025, .52), .008, (0, 0, 0), (0, 1.00, .46)), *[rounded((.025, .15, .52), .008, (0, 0, 0), (s * .38, 1.07, .46)) for s in (-1, 1)], rounded((.76, .15, .025), .008, (0, 0, 0), (0, 1.07, .21))), 'brass2', 'drawer', line=.7, contact=.2)
f.add('front', merge(rounded((.86, .22, .06), .018, (0, 0, 0), (0, 1.095, .745)).zoned('brass'), pipe([(-.15, 1.10, .775), (-.13, 1.08, .835), (.13, 1.08, .835), (.15, 1.10, .775)], .022, 6, 7).zoned('gold')), 'brass', 'drawer', line=.9, contact=.3)
f.add('loot', merge(globe((0, 1.06, .44), (.345, .285, .235), 14, 7).warp(lambda P: np.stack([P[:, 0], np.maximum(P[:, 1], 1.02), P[:, 2]], 1)), *[turned([(0, -.016), (.082, -.016), (.082, .016), (0, .016)], 9, at=q, deg=d) for q, d in (((-.17, 1.30, .50), (40, 0, 20)), ((.06, 1.35, .42), (-20, 0, 12)), ((.21, 1.25, .54), (62, 0, -20)), ((-.02, 1.26, .62), (72, 10, 5)), ((-.27, 1.17, .52), (60, 0, 40)))]), 'rune', 'drawer', line=.7, contact=.2)
f.add('crank', merge(pipe([(.46, 1.42, .42), (.60, 1.42, .42)], .034, 7, 2, cap='flat').zoned('brass2'), pipe([(.585, 1.42, .42), (.600, 1.62, .42)], [.036, .028], 7, 3).zoned('gold'), pipe([(.60, 1.62, .42), (.74, 1.62, .42)], [.045, .055], 8, 3).zoned('bow')), 'gold', 'crank', line=.8, contact=.3)
# ---- the barrier, torn off its post
X, Y, Z = BO; f.add('boom', pipe([(X, Y, Z - .62), (X, Y, Z + .3), (X, Y, Z + 2.42)], [.092, .092, .074], 8, 12, cap='flat'), 'boom', 'boom', line=.9, contact=.3); f.add('weight', merge(rounded((.36, .34, .30), .05, (0, 0, 0), (X, Y, Z - .74)).zoned('iron'), *[ring((X, Y, Z + z), .098, .026, 10, 5, (90, 0, 0)).zoned('gold') for z in (-.52, -.26, .26)], pipe([(X, Y, Z - .25), (X, Y, Z + .25)], .102, 9, 3, cap='flat').zoned('strap')), 'iron', 'boom', line=.9, contact=.4)
f.add('disk', merge(turned([(0, -.035), (.20, -.035), (.235, 0), (.20, .035), (0, .035)], 16, deg=(90, 0, 0)).at((X, Y, Z)).at((0, 0, 0)).warp(lambda P: P + (0, 0, 0)).at((0, .0, 2.02)), ring((X, Y, Z + 2.43), .062, .030, 10, 5, (90, 0, 0))), 'gold', 'boom', line=.9, contact=.3)

f.coat('skin', '#3fe0c4', shade='#1a58c8', hi='#e8fff0', shine=.06); f.coat('hand', '#3fe0c4', shade='#22a0d0', hi='#e8fff0', shine=.06, ao=.35, dots=.5, **N0); f.coat('inner', '#ff8ab8', shade='#a02a90', line=.5, **N0); f.coat('nose', '#ff9ac0', shade='#c03aa8', hi='#fff0f4', shine=.18, **N0); f.coat('wart', '#ffd060', shade='#d0603a', **N0); f.coat('maw', '#8a1450', shade='#4a0a3a', light=0, crease=0, ao=.3, **N0); f.coat('teeth', '#fffbe8', shade='#e8c0a0', glow=.5, ao=0, crease=0, line=.35, light=0, **N0)
f.coat('vest', '#8a30e0', shade='#3a0c90', hi='#e0b0ff', shine=.05, **N0); f.coat('pants', '#4a2ac0', shade='#1e0c70', hi='#a8a0ff', **N0); f.coat('shirt', '#fff2cc', shade='#e08ab0', hi='#ffffff', dots=.8, **N0); f.coat('cuff', '#ffffff', shade='#c8a0e0', **N0); f.coat('garter', '#ff5aa8', shade='#a01a80', hi='#ffd8f0', shine=.2, **N0); f.coat('bow', '#ff8a2a', shade='#e0304a', hi='#ffe0b0', shine=.1, ao=.25, crease=.3, **N0); f.coat('strap', '#5a22a8', shade='#2a0a6a', **N0)
f.coat('shade', '#5aff8a', shade='#1ab890', hi='#f0ffd8', glow=.35, shine=.35, **N0); f.coat('shade2', '#a8ffa0', shade='#3ad890', glow=.5, light=0, ao=.2, **N0); f.coat('hair', '#ff9a2a', shade='#d0303a', hi='#fff0b0', **N0); f.coat('gold', '#ffc62a', shade='#c0481c', hi='#fff8c0', shine=.5, glow=.05, **N0); f.coat('brass', '#ffb42a', shade='#b83c2a', hi='#fff2b0', shine=.18, **N0); f.coat('brass2', '#ff8a3a', shade='#a0244a', hi='#ffe0a8', shine=.15, **N0); f.coat('iron', '#6a6ae0', shade='#2a1a8a', hi='#d8d8ff', shine=.2)
f.coat('glass', '#2a1a70', shade='#1a0c50', glow=.4, ao=0, light=0, **N0); f.coat('boom', '#fff6ea', shade='#d0a8d8', hi='#ffffff', shine=.1); f.coat('nail', '#ffe08a', shade='#e08a5a', **N0); [f.coat('key%d' % k, c, shade=s, hi='#ffffff', shine=.4, **N0) for k, c, s in ((1, '#4ae8ff', '#2a5ad0'), (2, '#fff4d8', '#d890a8'), (3, '#ff6ab0', '#a01a80'))]; hotrune(f, 'rune')


@f.under
def pattern(t):
    P = t.P; v = t.at('body') * t.at('vest'); a = np.arctan2(P[:, 0], P[:, 2] + .1); t.fill(v * (np.abs(np.mod(a * 9 / np.pi + .5, 1) - .5) < .13), '#ff6ac0'); t.fill(v * (np.abs(np.mod(a * 9 / np.pi, 1) - .5) < .035), '#ffd040'); b = t.at('boom'); t.fill(b * t.bands(P[:, 2] + .35 * P[:, 1] * 0 + .5 * np.sin(np.arctan2(P[:, 1] - Y, P[:, 0] - X)) * .10, .46, .5), '#ff4a6a')
    t.fill(t.at('shirt') * t.bands(np.arctan2(P[:, 0] + 1.0, P[:, 2] + .1), TAU / 26, .22), '#7ad8f0'); s = t.at('head') * t.at('skin'); t.fill(s * t.edge(np.hypot(np.abs(P[:, 0]) - .27, P[:, 1] - 2.33) - .075) * (P[:, 2] > .4) * .8, '#ff8ab0'); t.fill(t.at('skin', 'hand') * t.edge(.27 - t.noise(4, 2, 3)) * .55, '#8af0a0'); t.fill(t.at('bow') * t.at('hemL', 'hemR') * 1, '#ffb03a')
    d = t.at('disk') * (np.abs(P[:, 2] - Z - 2.02) < .2); r = np.hypot(P[:, 0] - X, P[:, 1] - Y); t.fill(d * t.edge(r - .15), '#4ae8ff'); t.fill(d * t.edge(r - .07), '#fff6ea')


@f.over
def ink(t):
    P = t.P; V = t.at('body') * t.at('vest') * (P[:, 2] > 0); t.fill(V * t.line(P[:, 0], .010) * (P[:, 1] > 1.80), '#240a60')
    def win(cv):                                                                                                                  # pictures, no figures: three coins and a hand
        for k, c in enumerate(('#ffd23a', '#ffd23a', '#ff6ab0')): q = -34 + 24 * k; cv.put(cv.mask(ellipse((q, 0), 8.5, 8.5)), c); cv.put(cv.mask(ellipse((q, 0), 4.6, 4.6)), '#2a1a70')
        cv.shape(path([(20, -4), (34, -4), (34, -11), (46, 0), (34, 11), (34, 4), (20, 4)]) if False else [(20, -4), (33, -4), (33, -10), (46, 0), (33, 10), (33, 4), (20, 4)], '#5affa0', 0)
    t.decal((0, 1.635, .545), (0, 0, 1), .64, win, on='window', depth=.05); t.fill(t.at('regbox') * t.line(np.maximum(np.abs(P[:, 0]) - .43, np.abs(P[:, 1] - 1.095) - .105), .008) * (P[:, 2] > .70), '#5a1040'); t.fill(t.at('regbox') * t.edge(np.maximum(np.abs(P[:, 0]) - .39, np.abs(P[:, 1] - 1.095) - .085)) * (P[:, 2] > .70), '#2a0a4a')
    b = t.at('front') * t.at('brass') * (P[:, 2] > .74); t.fill(b * t.line(np.maximum(np.abs(P[:, 0]) - .38, np.abs(P[:, 1] - 1.095) - .075), .006), '#8a2040')


# ------------------------------------------------------------------------------------------------ poses
def rodM(d): d = np.asarray(d, float) / np.linalg.norm(d); return rot((-np.degrees(np.arcsin(d[1])), np.degrees(np.arctan2(d[0], d[2])), 0))
def club(p, at, d, roll=0., pole=(1, -.2, -.6)):                                                                                    # noqa: E302
    """Barrier in the right hand: the grip at `at`, its long end toward d."""
    M = rodM(d); w = V3(*at) - M @ (HR - WRr); p.ik('armR', 'foreR', 'handR', w, pole); a = M.T @ (p.where('handR') - p.where('foreR')); H = M @ rot((0, 0, roll + np.clip(np.degrees(np.arctan2(a[0], -a[1])), -100, 100))); w = V3(*at) - H @ (HR - WRr); p.ik('armR', 'foreR', 'handR', w, pole); p.face('handR', H); put(p, 'boom', p.where('handR', HR), M if False else tuple((0, 0, 0))); p.face('boom', M); return p


PALM = np.array([[0, 0, -1.], [1, 0, 0], [0, -1, 0]])                                                                             # left hand, palm up, fingers forward
def left(p, at, M=(0, 0, 0), pole=(-1, .1, -.7)): p.ik('armL', 'foreL', 'handL', at, pole); p.face('handL', M if isinstance(M, np.ndarray) else rot(M)); return p      # noqa: E302
FIST = V3(-1.16, .735, .42); GRIP = V3(1.20, 1.36, .56); CARRY = V3(.46, .74, -.50)                                                # noqa: E305
SW = [(['earL'], 2.2, .2, .9), (['earR'], 2.2, .2, .9), (['nose', 'nose2'], 2.4, .2, .8), (['tuft'], 2.6, .2, .8)]


def feet(p, a=.06, c=0.): return legs(p, (a, 0, .04 + c, 0), (a, 0, -.04 - c, 0))
def body(p, u, b=0., low=0.): p.move('hips', y=-.03 - low + .014 * b); p.squash('chest', 1 + .018 * b); p.rot('hips', 5); p.rot('chest', 8 + 1.5 * b); p.rot('head', -12 - 2 * b); return p      # noqa: E302
def shut_(p): p.size('loot' if False else 'drawer', 1); return p


def idle(p, t, u): b = wave(u, 2); feet(p); body(p, u, b); p.rot('chest', 0, 5 * wave(u, 1)); p.rot('head', 0, 18 * wave(u, 1, .1), 5 * wave(u, 1, .3)); blink(p, u, .55, .62); left(p, FIST + (0, .0, 0)); club(p, GRIP + V3(0, .02 * b, 0), CARRY + V3(0, .02 * b, 0)); p.rot('crank', 14 * wave(u, 1)); p.rot('jaw', 3 + 3 * b); p.rot('browL', 0, 0, 5 * wave(u, 1, .4)); return p


f.clip('idle', 2.6, loop=True, fn=idle, follow=SW)


def move(p, t, u):
    c = np.cos(TAU * u); s_ = wave(u, 1); body(p, u, 0, .02); p.move('hips', x=.07 * s_, y=.03 * np.cos(TAU * 2 * u)); p.rot('hips', 0, 9 * c, 7 * s_); p.rot('chest', 5, -14 * c, -4 * s_); p.rot('head', -4, 8 * c, 0); gait2(p, u, 1.32, .16, .58, 24, side=.03); z, y, on = stride(u, 1.32, .30, .56, .30); left(p, V3(-1.14, .735 + y, .42 + z), (0 if on else -18, 0, 0)); club(p, p.where('chest', GRIP + (0, .0, .02)), CARRY + V3(.05 * s_, .04 * c, 0)); p.rot('reg', 0, 0, 3 * s_); p.rot('jaw', 5 + 4 * c); return p


f.clip('move', 1.2, loop=True, fn=move, events=[(.02, 'step'), (.62, 'step')], follow=SW)
f.clip('spawn', 1.2, fn=lambda p, t, u: (lambda h, k: (idle(p, 0, 0), p.move('root', y=3.4 * h), p.size('root', key(t, (0, .02), (.16, 1), (1.2, 1))), p.squash('root', 1 + .30 * h * (h < .98) - .30 * k), p.rot('head', 16 * k), p.rot('drawer', 0), p.move('drawer', z=.0), p.rot('jaw', 26 * k), p.rot('lidL', -20 * k), p.rot('lidR', -20 * k), p.rot('earL', 0, 0, -50 * h + 40 * k), p.rot('earR', 0, 0, 50 * h - 40 * k), p.rot('crank', 720 * ramp(t, .4, 1.1))))(key(t, (0, 1), (.42, 0, 'in'), (1.2, 0)), key(t, (0, 0), (.41, 0), (.48, 1, 'out'), (.72, -.25), (.95, 0), (1.2, 0))), events=dict(land=.42), follow=SW)
f.clip('hurt', .28, fn=lambda p, t, u: (lambda h: (idle(p, 0, 0), p.rot('chest', -13 * h, 10 * h), p.rot('head', -16 * h, 10 * h, 12 * h), p.rot('jaw', 24 * h), p.rot('lidL', 40 * h), p.rot('nose', -30 * h), p.rot('crank', 90 * h), p.rot('earL', 0, 0, -30 * h), p.rot('earR', 0, 0, 30 * h), club(p, GRIP + V3(.12 * h, .10 * h, -.05 * h), CARRY + V3(.2 * h, 0, 0))))(hit(u)), follow=SW)


def stun(p, t, u):
    feet(p, .12); a, b = wave(u, 1), wave(u, 1, .25); p.move('hips', y=-.12, x=.05 * a); p.rot('hips', 8 + 4 * b, 0, 6 * a); p.rot('chest', 14 + 4 * b, 8 * a, 7 * b); p.rot('head', 10 + 6 * a, 14 * a, 16 * b); spin_eyes(p, u, 26, 2); p.rot('lidL', -14); p.rot('lidR', -14); p.rot('jaw', 22 + 4 * a); p.rot('earL', 0, 0, 28); p.rot('earR', 0, 0, -28); p.rot('crank', -360 * u); left(p, V3(-1.05 + .06 * a, .95, .62), (-20, 0, 0)); club(p, V3(1.10, .86, .62 + .05 * b), V3(.55 + .1 * a, -.22, .75)); return p


f.clip('stun', 1.6, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                               # rubs his fingers, turns the crank with his eyes on you
    k = key(t, (0, 0), (.25, 1, 'back'), (1.12, 1), (1.4, 0)); w = np.sin(t * 24) * bump(t, .2, 1.2); feet(p); body(p, 0, 0); p.rot('chest', -8 * k, -10 * k); p.rot('head', 6 * k, 10 * k, -9 * k + 3 * w); a = p.where('head', (-.72, 2.18, .86)); left(p, lerp(FIST, a, k) + V3(0, .03 * w, .03 * w), (-150 * k, 40 * k, 0), (-1, -.4, -.2)); club(p, GRIP, CARRY); p.rot('crank', 720 * ramp(t, .25, 1.15)); p.rot('jaw', 12 * k + 6 * w); p.rot('browL', 0, 0, 14 * k); p.rot('browR', 0, 0, 14 * k); p.rot('lidR', 24 * k); p.move('hips', y=.02 * abs(w)); return p


f.clip('taunt', 1.4, fn=taunt, follow=SW)


def toll(p, t, u): b = wave(u, 2); feet(p, .06, .10); p.move('hips', y=-.08, z=.10); p.rot('hips', 6, 10); p.rot('chest', 15 + 1.5 * b, 14); p.rot('head', -20, -20 + 4 * wave(u, 1), 9 + 5 * wave(u, 1, .2)); left(p, V3(-.42, 1.30 + .035 * b, 1.60 + .05 * wave(u, 1)), rot((0, 0, 8)) @ PALM, (-1, -.6, -.2)); club(p, GRIP + V3(.02, -.04, -.02), CARRY); p.rot('jaw', 9 + 6 * max(0, wave(u, 2, .2))); p.rot('lidL', -8); p.rot('lidR', -8 + 60 * bump(u, .5, .58)); p.rot('browL', 0, 0, 12); p.rot('browR', 0, 0, -12); return p


f.clip('toll', 2.0, loop=True, fn=toll, follow=SW)


def swing(p, k, a, h=1.02, drop=0.):
    """k = 0 idle .. 1 in the sweep; a = where the barrier points in degrees from straight ahead, + = his right."""
    A = np.radians(a); d = V3(np.sin(A), drop, np.cos(A)); tw = np.clip(a * .42, -36, 42); feet(p, .06 + .10 * k, .10 * k); body(p, 0, 0, .10 * k); p.rot('hips', 0, .4 * tw * k); p.rot('chest', 4 * k, .6 * tw * k); p.rot('head', 0, -.8 * tw * k); c = p.where('chest', (0, 1.50, .10)); g = V3(c[0] + .95 * np.sin(A * .72 + .35), h, c[2] + .92 * np.cos(A * .72 + .35)); club(p, lerp(GRIP, g, k), lerp(CARRY / np.linalg.norm(CARRY), d, k), 0, (1, .3, -.6)); return p


f.clip('tell_sweep', .8, fn=lambda p, t, u: (lambda k, s: (swing(p, k, 104 * k + 3 * s, 1.08), left(p, lerp(FIST, V3(-.95, 1.25, .75), k), (-60 * k, 0, 0)), p.rot('jaw', 24 * k), p.rot('lidL', -12 * k), p.rot('lidR', -12 * k), p.rot('browL', 0, 0, -10 * k), p.rot('browR', 0, 0, 10 * k)))(key(t, (0, 0), (.36, 1, 'back'), (.8, 1)), tremble(t, .4, .5, .8)), follow=SW)


def do_sweep(p, t, u): a = key(t, (0, 104), (.12, 96), (.25, 0, 'lin'), (.36, -78, 'out'), (.62, -84), (1., -30)); k = 1 - ramp(t, .62, .98); swing(p, k, a, 1.0); left(p, lerp(FIST, V3(-1.05 - .1 * bump(t, .2, .6), 1.15, .10 + .65 * (1 - ramp(t, .1, .3))), k), (-40 * k, 0, 0)); p.rot('jaw', 26 * k); p.move('root', z=.18 * bump(t, .12, .55)); return p


f.clip('do_sweep', 1.0, fn=do_sweep, events=dict(strike=.25), follow=SW)


def grab(p, r, k, twist=0.):
    """r = wind-up 0..1, k = reach 0..1 of the left hand."""
    feet(p, .08, -.10 * r + .22 * k); body(p, 0, 0, .06 * r + .14 * k); p.move('hips', z=.34 * k - .10 * r); p.rot('hips', 8 * k - 4 * r, 24 * k - 18 * r); p.rot('chest', 20 * k - 16 * r, 22 * k - 20 * r); p.rot('head', -26 * k + 8 * r, -40 * k + 30 * r); a = p.where('chest', (-1.10, 2.62, -.10)); L = lerp(lerp(FIST, a, r), V3(-.10, 1.18, 2.05), k); left(p, L, lerp(rot((-165 * r, 0, 10 * r)), rot((-84, 0, -20)), k) if k > .5 else rot((-165 * r * (1 - k) - 84 * k, 0, 0)), (-1, .2, -.4)); club(p, GRIP + V3(.04, 0, -.10 * k), CARRY); p.rot('jaw', 22 * max(r, k)); p.rot('lidL', -12 * max(r, k)); p.rot('lidR', -12 * max(r, k)); return p


f.clip('tell_grab', .7, fn=lambda p, t, u: (grab(p, key(t, (0, 0), (.32, 1, 'back'), (.7, 1)), 0), p.rot('chest', 2 * tremble(t, .36, .45, .7)), p.rot('handL', 0, 0, 0)), follow=SW)
f.clip('do_grab', 1.0, fn=lambda p, t, u: grab(p, key(t, (0, 1), (.10, 1.05), (.25, 0, 'in'), (1., 0)), key(t, (0, 0), (.10, 0), (.25, 1, 'in'), (.40, 1.0), (.62, .35), (.95, 0), (1., 0))), events=dict(strike=.25), follow=SW)


def shocked(p, t, k, o, w=0.):
    """k = how shocked, o = drawer 0 shut .. 1 out."""
    p.move('drawer', z=.46 * o, y=-.01 * o); feet(p, .10); p.move('hips', y=-.05 * k, z=-.06 * k); p.rot('hips', -6 * k + 5 * (1 - k)); p.rot('chest', -8 * k + 8 * (1 - k)); p.rot('head', 26 * k - 12 * (1 - k), 10 * w * k, 6 * w * k); p.rot('jaw', 28 * k); [p.rot(b, -16 * k) for b in ('lidL', 'lidR')]; p.move('browL', y=.04 * k); p.move('browR', y=.04 * k); p.rot('earL', 0, 0, -34 * k); p.rot('earR', 0, 0, 34 * k); left(p, lerp(FIST, V3(-1.02 - .05 * w, 1.62 + .08 * w, .72), k), (-120 * k, 0, 0), (-1, -.4, -.4)); club(p, lerp(GRIP, V3(1.30, 1.55 - .07 * w, .52), k), lerp(CARRY, V3(.75, .55, -.1), k)); return p


f.clip('ring', .6, fn=lambda p, t, u: (lambda c, k, o: (shocked(p, t, k, o, 0), p.rot('crank', 540 * ramp(t, 0, .34)), p.squash('reg', 1 - .10 * bump(t, .02, .26) + .08 * bump(t, .28, .42)), p.rot('chest', 12 * c), p.move('reg', y=.012 * np.sin(t * 90) * bump(t, 0, .34))))(bump(t, .0, .28), key(t, (0, 0), (.28, .1), (.46, 1, 'back'), (.6, 1)), key(t, (0, 0), (.29, 0), (.36, 1.14, 'out'), (.46, .95), (.6, 1))), events=dict(open=.30), follow=SW)
f.clip('open', 1.6, loop=True, fn=lambda p, t, u: (shocked(p, t, 1, 1 + .03 * wave(u, 4), wave(u, 4)), p.rot('chest', 0, 6 * wave(u, 2)), p.move('hips', y=.02 * wave(u, 4, .25))), follow=SW)


def shut(p, t, u):
    k = 1 - ramp(t, .04, .22); c = bump(t, .06, .48); o = key(t, (0, 1), (.20, 1), (.30, 0, 'in'), (.5, 0)); shocked(p, t, k, o); p.rot('chest', 14 * c); z = p.where('drawer', (0, 1.10, .84)); g = min(1, 1.3 * bump(t, .02, .50)); left(p, lerp(p.where('handL'), z + V3(-.05, .04, .56), g), rot((-88 * g - 120 * k * (1 - g), 0, 0)), (-1, .1, -.3)); p.rot('jaw', 10 * c); p.squash('reg', 1 + .08 * bump(t, .29, .42)); p.rot('crank', -60 * ramp(t, .2, .3)); return p


f.clip('shut', .5, fn=shut, events=dict(shut=.30), follow=SW)


def die(p, t, u):                                                                                                                 # the register gives everything back, then he lies down in it
    o = key(t, (0, 0), (.14, 1.15, 'out'), (.24, 1), (1.4, 1)); s = ramp(t, .28, .58); d = key(t, (0, 0), (.62, 0), (1.02, 1, 'in'), (1.12, .95), (1.22, 1), (1.4, 1)); p.move('drawer', z=.46 * o); p.rot('crank', -1080 * ramp(t, 0, .8)); p.move('hips', y=-.50 * s, z=-.12 * s); p.rot('hips', 5 - 84 * d); p.move('hips', y=-.02 * d, z=-.30 * d); legs(p, (.14, .0 + .02 * d, .34 * s + .22 * d, -50 * d), (.14, .0 + .02 * d, .28 * s + .20 * d, -50 * d), pole=(0, 1, .6), out=.5); p.rot('chest', 8 - 10 * d, 0, 5 * s * (1 - d)); p.rot('head', -12 + 20 * s * (1 - d) + 18 * d, 0, 14 * s); p.rot('jaw', 26); spin_eyes(p, u, 20 * (1 - d), 3); p.rot('lidL', -14 + 60 * d); p.rot('lidR', -14 + 20 * d); h = 1 - .9 * d
    left(p, lerp(FIST, lerp(V3(-1.15, 1.25, .75), V3(-1.62, .30, -.85), d), min(1, s * 2)), rot((-60 * s * (1 - d) - 90 * d, 0, 70 * d)), (-1, .6, -.2)); g = lerp(lerp(GRIP, V3(1.45, .80, .55), s), V3(1.62, .20, -.35), d); club(p, g, lerp(CARRY, V3(.50, -.12 * (1 - d) + .015, .85), s), 0, (1, .6, -.2)); return p


f.clip('die', 1.4, fn=die, events=dict(open=.14, land=1.02), follow=SW[2:])
manyhits(); f.hit('chest', 'sphere', .76, (0, .24, -.03)); f.hit('head', 'sphere', .42, (0, .14, .20)); f.hit('nose', 'sphere', .20, (0, -.12, .24)); f.hit('hips', 'box', (1.20, 1.0, .90), (0, .10, .08)); f.hit('armL', 'capsule', (.34, .90), (-.10, -.20, 0)); f.hit('armR', 'capsule', (.34, .90), (.10, -.20, 0)); f.hit('handL', 'sphere', .34, (0, -.20, .0)); f.hit('handR', 'sphere', .34, (0, -.20, .0)); f.hit('foreL', 'capsule', (.24, .80), (0, -.30, .10)); f.hit('foreR', 'capsule', (.24, .80), (0, -.30, .10)); f.hit('boom', 'box', (.20, .20, 3.3), (0, 0, .80), 'soft'); f.hit('footL', 'sphere', .34, (0, .02, .12)); f.hit('footR', 'sphere', .34, (0, .02, .12)); f.hit('drawer', 'box', (.92, .34, .56), (0, 0, .06), 'weak', when='open')
f.point('mouth', 'jaw', (0, 2.22, .78), model=True); f.point('hand', 'handL', tuple(HOLE), model=True); f.point('drawer', 'drawer', (0, 1.12, .55), model=True); f.point('boom', 'boom', tuple(BO + (0, 0, 2.4)), model=True)

if __name__ == '__main__': f.main()
