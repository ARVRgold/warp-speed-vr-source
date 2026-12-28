"""SUB WOOFER: a bulldog who is a bass cabinet. Two round grille doors on the chest; to bark he throws them open and breathes in until the bare cone glows. Volume knobs on the collar, a coiled cable for a tail, and behind him, well, that is the bass port.
Proud of: his chest. Hit: the jowls arrive half a second after the face. Hiccups when somebody slaps the cone."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3b import *                                                                                                                # noqa: F401,F403

f = Foe('subwoofer', 'SUB WOOFER', 'His bark is worse than your bite.', floor=3, size=1.6, radius=.72, height=1.6, tex=2048, pen=.0085, accent='#b8ff2e', stats=stats('subwoofer'), stride=1.35, aim='head', aimLimit=(40, 18), outline=1.2, pitch=8)
C = V3(0, .70, .47)                                                                                                               # middle of the cone
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .70, -.60)); f.bone('body', 'hips', (0, .76, -.20)); f.bone('cone', 'body', C); f.bone('head', 'body', (0, 1.10, .28)); f.bone('jaw', 'head', (0, 1.06, .48)); f.bone('tongue', 'jaw', (.06, 1.02, .70)); f.bone('tongue1', 'tongue', (.10, .97, .82))
f.bone('tail', 'body', (0, 1.19, -.70)); f.bone('tail1', 'tail', (0, 1.38, -.88))
LEGS = {'FL': (-.60, .30), 'FR': (.60, .30), 'BL': (-.40, -.70), 'BR': (.40, -.70)}
for k, (x, z) in LEGS.items(): f.bone('foot' + k, 'root', (x, .10, z))
for s, S_ in ((-1, 'L'), (1, 'R')): f.bone('gril' + S_, 'body', (s * .455, .70, .525)); f.bone('jowl' + S_, 'head', (s * .17, 1.20, .62)); f.bone('ear' + S_, 'head', (s * .29, 1.50, .36)); f.bone('brow' + S_, 'head', (s * .15, 1.47, .62))

# ---- the cabinet with a dog round it
S = Sculpt(res=.0165, zone='fur', bone='body')
S.add(cyl((0, .72, .20), .53, .56, .10, (90, 0, 0))).pair(ell((-.45, .78, .16), (.25, .33, .27)), .10).add(cone((0, .98, .10), (0, 1.16, .32), .36, .31), .08).add(ell((0, .60, .05), (.42, .30, .40)), .08).add(ell((0, .50, .18), (.43, .345, .40)), .03, 'pale')
S.pair(ell((-.33, .58, -.68), (.21, .27, .25)), .06, 'fur', 'hips').add(ell((0, .60, -.62), (.34, .26, .24)), .06, 'fur', 'hips')
S.add(box((0, .84, -.36), (.445, .37, .40), .07), .015, 'tolex', 'body')
S.cut(cyl((0, .70, .53), .435, .66, .01, (90, 0, 0)), .012, 'baffle')
f.sculpt('body', S, tris=2250, weights=lambda V: (lambda k: dict(hips=k, body=1 - k))(ss(-.40, -.62, V[:, 2])), wobble=.03, maxedge=.28, dens=.95, contact=.4)
P = [(0, -.13), (.425, -.13), (.425, .0), (.405, .040), (.365, .055), (.325, .035), (.305, -.01), (.135, -.125), (.125, -.085), (.085, -.045), (0, -.030)]
f.add('cone', turned(P, 26, zones=['cone', 'cone', 'surr', 'surr', 'surr', 'surr', 'cone', 'dust', 'dust', 'dust'], edge=99).at(C, R=look((0, 0, 1))), 'cone', 'cone', line=.7, contact=0)
# grille doors: half a disk each, a dog bone across both
hd = [(np.cos(a) * -.425, np.sin(a) * .425) for a in np.linspace(-np.pi / 2, np.pi / 2, 15)]; G = lambda m: m.at((0, .70, .525))    # noqa: E731
f.add('grilL', G(plate([(-.006, .424)] + [(x - .006, y) for x, y in hd[::-1][1:-1]] + [(-.006, -.424)], .022, .005, dome=.075, rings=2)), 'mesh', 'grilL', line=.8, contact=0)
f.add('grimL', G(pipe([(-.012, .400, .012)] + [(x * 1.03 - .010, y * 1.03, .012) for x, y in hd[::-1]] + [(-.012, -.400, .012), (-.012, -.15, .062), (-.012, .15, .062)], .024, 5, 26, closed=True)), 'chrome', 'grilL', line=.8, contact=.5)
f.add('badgeL', G(merge(pipe([(-.006, 0, .098), (-.105, 0, .094)], [.034, .034], 7, 2, flat=.6, cap='flat'), globe((-.128, .034, .092), (.044, .044, .028), 8, 5), globe((-.128, -.034, .092), (.044, .044, .028), 8, 5))), 'ivory', 'grilL', line=.8, dens=1.2)
f.add('hingeL', merge(*[pipe([(-.462, .70 + y - .05, .525), (-.462, .70 + y + .05, .525)], .026, 7, 2) for y in (-.17, .17)]), 'chrome', 'body', line=.7); f.mirror('grilL', 'grimL', 'badgeL', 'hingeL')

# ---- legs
for k, X, r in (('FL', [(-.46, .80, .16), (-.62, .52, .15), (-.63, .28, .22), (-.60, .13, .28)], [.23, .215, .165, .150]), ('BL', [(-.33, .60, -.68), (-.42, .40, -.66), (-.41, .22, -.75), (-.40, .11, -.72)], [.20, .175, .12, .115])):
    x, z = LEGS[k]; fr = k[0] == 'F'; w = 1. if fr else .82; S = Sculpt(res=.0155, zone='fur', bone='foot' + k); S.add(tube(X, r, 12)).add(ell((x, .085 * w, z + .06), (.175 * w, .100 * w, .185 * w)), .06)
    for i in (-1, 0, 1): S.add(ell((x + i * .098 * w, .070 * w, z + (.185 - .03 * abs(i)) * w), (.064 * w, .070 * w, .085 * w)), .012, 'pale')
    S.keep(plane((0, -1, 0), 0), .02); f.sculpt('leg' + k, S, tris=620 if fr else 480, weights=lambda V, b='foot' + k, h='body' if fr else 'hips': {h: ss(.18, .56, V[:, 1]), b: 1 - ss(.18, .56, V[:, 1])}, maxedge=.2, contact=.4)
    f.add('claw' + k, same([horn((x + i * .098 * w, .062 * w, z + (.250 - .03 * abs(i)) * w), (x + i * .104 * w, .018, z + (.335 - .03 * abs(i)) * w), .030 * w, (0, .018, 0), 5, 4, .9) for i in (-1, 0, 1)]), 'ivory', 'foot' + k, line=.7); f.mirror('leg' + k, 'claw' + k)

# ---- head: all wrinkles and lower teeth
H = Sculpt(res=.0118, zone='fur', bone='head')
H.add(ell((0, 1.325, .42), (.365, .275, .30))).pair(ell((-.255, 1.215, .52), (.150, .150, .150)), .05).add(ell((0, 1.225, .655), (.235, .115, .130)), .05, 'pale')
H.pair(ell((-.175, 1.115, .665), (.128, .185, .125), (0, 0, -14)), .018, 'pale', 'jowlL').add(ell((0, 1.315, .775), (.105, .070, .060)), .012, 'nose').pair(ell((-.05, 1.300, .826), (.022, .016, .03), (0, 0, -20)), .006, 'maw', 'head', op=1)
H.pair(tube([(-.03, 1.435, .690), (-.12, 1.480, .690), (-.235, 1.475, .625), (-.31, 1.420, .52)], [.032, .052, .046, .03], 10), .018, 'fur', 'browL').pair(tube([(-.02, 1.385, .725), (-.085, 1.350, .745), (-.135, 1.290, .735)], [.024, .030, .02], 8), .016)
H.add(ell((0, .985, .585), (.225, .085, .215), (-6, 0, 0)), .0, 'fur', 'jaw').cut(box((0, 1.055, .74), (.195, .030, .24), .02, (-4, 0, 0)), .012, 'maw', 'head')
f.sculpt('head', H, tris=2700, weights=Soft(.030), dens=1.35, wobble=.05)
f.eye('eyeL', (-.150, 1.385, .640), .092, 'head', deg=(-2, -9, 0), iris='#ffcf1f', pupil=.36, irisr=.56, lid='#ff8a3d', lidopen=30, low='#ff6f7f', lowopen=20, lidtilt=-20, veins=5, glow=.25, dens=1.5, n=14)
f.add('earL', sheet(lambda u, v: np.stack([-.27 - .02 * np.cos(u * np.pi) - .20 * v - .02 * np.sin(v * 3), 1.545 + .075 * np.sin(v * 2.6) - .17 * v ** 2.2 - .05 * np.abs(u * 2 - 1) ** 2, .34 + (u - .5) * (.23 - .13 * v ** 2) + .10 * v], -1), 5, 5, .030, zones=('pink', 'fur')), 'fur', 'earL', wobble=.25, line=.9); f.mirror('earL')
f.add('tuskL', horn((-.138, 1.015, .735), (-.165, 1.185, .800), .042, (-.012, 0, .022), 7, 5, .9, .6), 'ivory', 'jaw', line=.8, dens=1.2); f.mirror('tuskL')
f.add('unders', teeth([(-.095, 1.035, .775), (0, 1.035, .800), (.095, 1.035, .775)], 4, .050, (0, 1, .10), .024, jitter=.3, seed=2, sharp=False, k=5, flat=.7, shrink=.1), 'ivory', 'jaw', line=.6, contact=.5)
f.add('tongue', pipe([(.02, 1.045, .58), (.055, 1.052, .72), (.085, 1.025, .815), (.105, .955, .850), (.110, .880, .840)], [.050, .060, .064, .062, .040], 8, 9, flat=[2.0], up=(0, 1, .4), cap='round').warp(lambda q: q), 'pink', Chain(['tongue', 'tongue1'], (.11, .86, .84), .8), wobble=.5, line=.8)

# ---- collar of volume knobs, tag, corners, handles, port, tail
NC_, NR = V3(0, 1.165, .235), rot((40, 0, 0))                                                                                     # a ring that leans from the nape to the chest
f.add('collar', pipe([NC_ + NR @ V3(np.sin(a) * .405, 0, np.cos(a) * .400) for a in np.arange(18) / 18 * TAU], .046, 5, 18, flat=.6, up=(0, .77, .64), closed=True), 'strap', 'body', line=.9)
KN = turned([(0, -.02), (.052, -.02), (.054, .012), (.042, .020), (.040, .062), (.030, .072), (0, .072)], 9, zones=['chrome'] * 4 + ['strap'] * 2)
f.add('knobs', same([KN.at(NC_ + NR @ V3(np.sin(a) * .432, 0, np.cos(a) * .427), R=look(NR @ V3(np.sin(a), 0, np.cos(a)))) for a in np.radians([-162, -126, -90, 90, 126, 162])]), 'chrome', 'body', line=.8, dens=1.2)
f.add('cornL', merge(*[rounded((.15, .15, .15), .045, at=(-.390, y, z)) for y, z in ((1.150, -.70), (1.150, -.025), (.530, -.70))]), 'chrome', 'body', line=.9, contact=.7); f.mirror('cornL')
f.add('gripL', merge(rounded((.020, .16, .30), .008, at=(-.448, .90, -.36)), pipe([(-.445, .930, -.475), (-.492, .925, -.455), (-.500, .905, -.36), (-.492, .925, -.265), (-.445, .930, -.245)], .020, 5, 9, cap='flat')), 'strap', 'body', line=.8); f.mirror('gripL')
f.add('port', turned([(0, .006), (.098, .006), (.112, .040), (.140, .052), (.168, .036), (.172, -.02)], 18, zones=['hole', 'chrome', 'chrome', 'chrome', 'chrome'], edge=50).at((0, .985, -.76), R=look((0, 0, -1))), 'chrome', 'body', line=.9)
f.add('coil', spring((0, 1.19, -.70), (0, 1.40, -.90), .050, .018, 4, 5, 24), 'cord', Chain(['tail', 'tail1'], (0, 1.46, -.96), .8), line=.7)
f.add('plug', merge(turned([(0, 0), (.040, 0), (.052, .03), (.050, .11), (.026, .135), (0, .135)], 9), pipe([(0, .13, 0), (0, .22, 0)], .015, 6, 2)).at((0, 1.385, -.885), R=look((0, 1, -.85))), 'pink', 'tail1', line=.8)

f.coat('fur', '#ff8f3f', shade='#a8325e', hi='#ffd9a0', rim='#ffb0d8', scuff=0, grime=.22, dots=.9, shine=.03); f.coat('pale', '#fff0d2', shade='#d08a9a', hi='#ffffff', scuff=0, grime=.18); f.coat('tolex', '#5634c4', shade='#26126a', hi='#a78dff', shine=.10, scuff=.35, grime=.2); f.coat('baffle', '#2a1748', shade='#140926', hi='#6a4ab0', scuff=0, grime=0)
f.coat('cone', '#7a34d8', shade='#4a1a9c', hi='#c79aff', shine=.10, scuff=0, grime=0, ao=.25, glow=.55, crease=0); f.coat('surr', ACID, shade='#7fd81f', hi='#f4ffc0', glow=.95, ao=.1, scuff=0, grime=0, crease=0, line=.5, solid=0); f.coat('dust', '#e8ffb0', shade='#a8f03a', hi='#ffffff', glow=.95, ao=.1, scuff=0, grime=0, shine=.2, crease=0, solid=0)
f.coat('mesh', '#cfd3ea', shade='#6d64a4', hi='#ffffff', shine=.25, scuff=0, grime=.05); f.coat('chrome', '#e6eaf6', shade='#6a6fa6', hi='#ffffff', shine=.75, scuff=.1, grime=.05); f.coat('ivory', '#fff6dc', shade='#c99a7a', shine=.35, scuff=.1, grime=0); f.coat('nose', '#4a2456', shade='#210c30', hi='#c79aff', shine=.7, scuff=0, grime=0); f.coat('maw', '#7a1038', shade='#3a0620', light=0, scuff=0, grime=0, dots=.3); f.coat('pink', '#ff5a9a', shade='#b81f63', hi='#ffc4dc', shine=.3, scuff=0, grime=0)
f.coat('strap', '#33214f', shade='#170b2a', hi='#9f86dc', shine=.25, scuff=.2, grime=0); f.coat('gold', '#ffd23a', shade='#b0601a', hi='#fffbd0', shine=.6, scuff=0, grime=0); f.coat('hole', '#1c0e30', shade='#0e0618', light=0, scuff=0, grime=0); f.coat('cord', '#ff5a9a', shade='#8c1654', hi='#ffc4dc', shine=.2, scuff=0, grime=0)


@f.under
def pattern(t):
    x, y, z = t.P.T; m = t.at('mesh'); d = holes(t, m * (np.hypot(x, y - .70) < .392), x, y - .70, .046, .0150, '#2c1c48'); holes(t, m * (np.hypot(x, y - .70) < .392), x, y - .70, .046, .0085, '#9be32a'); del d
    c = t.at('cone'); r = np.hypot(x, y - .70); t.fill(c * t.bands(r + .004 * np.sin(np.arctan2(x, y - .7) * 40), .040, .26), '#5a22b0'); w = t.at('fur'); n = t.noise(3.2, 2, 6)                      # brindle
    q = np.sin((y * 1.15 + z * .65 + .10 * n) * 26 + 3 * np.sin(x * 5)); t.fill(w * ss(.80, .86, q + .32 * (n - .5)) * ss(.05, -.30, z) * 1., '#d9562f'); t.fill(w * t.at('head') * t.edge(np.abs(x + .012 * np.sin(y * 30)) - .040 - .05 * ss(1.40, 1.62, y)) * (y > 1.38), '#ffe2ae')


@f.over
def ink(t):
    x, y, z = t.P.T; b = t.at('tolex'); g = np.maximum(np.abs(x) - .330, np.abs(y - .84) - .255)
    side = b * (np.abs(x) > .425); d = np.maximum(np.abs(y - .86) - .235, np.abs(z + .36) - .275); t.fill(side * t.line(d, .0085), '#fff0d2'); top = b * (y > 1.18); d = np.maximum(np.abs(x) - .310, np.abs(z + .36) - .275); t.fill(top * t.line(d, .0085), '#fff0d2'); back = b * (z < -.74); t.fill(back * t.line(g, .0085), '#fff0d2')
    t.dots(b, .16, '#8a6cf0', pitch=5, deg=30)
    # gaffer tape and a paw print on the cabinet
    def tape(cv): cv.shape([(-46, -9), (-40, 12), (44, 10), (47, -11)], '#cfd3ea', 1.2); [cv.brush([(-34 + 15 * i, -9), (-32 + 15 * i, 10)], .7, '#8a86b8', taper=(0, 0)) for i in range(5)]                          # noqa: E704
    t.decal((.16, 1.21, -.44), (0, 1, 0), .34, tape, up=(.45, 0, 1), on='tolex', depth=.06); t.decal((.15, 1.21, -.42), (0, 1, 0), .30, tape, up=(1, 0, -.5), on='tolex', depth=.06)
    def paw(cv): cv.put(cv.mask(ellipse((0, -14), 24, 19)), ACID); [cv.put(cv.mask(ellipse((u, v), 9.5, 13, -u * .5)), ACID) for u, v in ((-31, 12), (-11, 27), (11, 27), (31, 12))]                                          # noqa: E704
    for s in (-1, 1): t.decal((s * .45, .755, -.36), (s, 0, 0), .20, paw, on='tolex', depth=.05)
    # face: folds, freckles on the jowls, a scar
    for s in (-1, 1):
        t.stroke([(s * .02, 1.415, .74), (s * .09, 1.400, .75), (s * .16, 1.335, .73), (s * .17, 1.27, .72)], .0065, '#7a1f48', on='fur'); t.stroke([(s * .06, 1.545, .60), (s * .13, 1.565, .54), (s * .21, 1.545, .50)], .0065, '#7a1f48', on='fur'); t.stroke([(s * .33, 1.30, .60), (s * .355, 1.22, .58), (s * .33, 1.13, .57)], .0065, '#7a1f48', on='fur')
        for u, v in ((.13, 1.175), (.20, 1.165), (.255, 1.135), (.165, 1.115), (.225, 1.095)): t.fill(t.at('pale') * t.edge(np.hypot(x - s * u, y - v) - .0095) * (z > .5), '#8a3a5a')
    t.stroke([(0, 1.225, .80), (0, 1.17, .79), (0, 1.11, .78)], .009, INK, on='pale')
    t.fur('fur', .046, .050, ['#e0602a', '#ffbf78', '#c9445a'], .0040, flow=lambda P: np.stack([.5 * np.sign(P[:, 0]), -.8 + 0 * P[:, 0], -.6 * np.sign(P[:, 2] - .2) * (P[:, 1] > 1.) - .35], 1), curl=.2, open_=.3)
    s_ = t.at('surr'); r = np.hypot(x, y - .70); t.fill(s_ * t.line(r - .365, .0045), '#5fbf1f'); u = t.at('dust'); t.fill(u * t.line(r - .062, .004), '#5fbf1f')


# ---- moves
SW = [(['jowlL', 'jowlR'], 2.6, .20, 1.1), (['earL', 'earR'], 3.2, .24, .9), (['tongue', 'tongue1'], 2.4, .24, .9), (['tail', 'tail1'], 2.6, .15, .9)]


def doors(p, a): p.rot('grilL', 0, a); p.rot('grilR', 0, -a); return p                                                              # 0 shut, 130 flat against the shoulders


def cone(p, z, s=1.): p.move('cone', z=z); p.size('cone', s, s, 1 + max(z, 0) * 1.2); return p                                         # noqa: F811


def feet(p, **q):
    for k, (x, y, z) in q.items(): p.move('foot' + k, x, y, z)
    return p


def lids(p, a, b=None): p.rot('lidL', a); p.rot('lidR', a if b is None else b); return p


def idle(p, t, u):                                                                                                             # pants; the chest does it, the head only comes along
    b = wave(u, 4); s = wave(u, 1); p.squash('body', 1 + .014 * b); p.move('body', y=.008 * b); p.rot('body', 0, 0, 1.6 * s); p.rot('head', 2 + 2.5 * b, 5 * wave(u, 1, .2), 4 * wave(u, 1, .1)); p.rot('jaw', 8 + 5 * b); cone(p, .012 * wave(u, 4, .1)); lids(p, 70 * bump(u, .62, .68) + 6); p.rot('lowL', -4); p.rot('lowR', -4); p.rot('tail', 0, 0, 24 * wave(u, 6) * bump(u, .1, .5)); p.rot('earL', 0, 0, -14 * bump(u, .40, .47)); doors(p, 2 + 1.5 * b)


f.clip('idle', 2.4, loop=True, fn=idle, follow=SW)
PH = {'FL': 0., 'BR': .06, 'FR': .5, 'BL': .56}


def move(p, t, u):                                                                                                             # a boxer's trot: the shoulders roll, the small behind tries to keep up
    for k, h in PH.items(): z, y, on = stride(u, 1.35, .17 if k[0] == 'F' else .12, .46, h); p.move('foot' + k, z=z, y=y); p.rot('foot' + k, 0 if on else 22)
    c = np.cos(TAU * (u - .23)); d = abs(np.sin(TAU * (u - .23))); p.move('hips', y=.045 * d - .02, x=.02 * c); p.rot('hips', 3 * np.cos(TAU * 2 * (u - .1)), -8 * c, -6 * c); p.rot('body', -3 * np.cos(TAU * 2 * (u - .1)), 12 * c, 9 * c); p.rot('head', 4 * np.cos(TAU * 2 * u), -7 * c, -6 * c); p.rot('jaw', 14 + 6 * wave(u, 2)); cone(p, .02 * wave(u, 2)); doors(p, 4 + 3 * d); p.rot('tail', 0, 0, 20 * c); lids(p, 4)


f.clip('move', .54, loop=True, fn=move, events=[(.01, 'step'), (.28, 'step')], follow=SW)


def spawn(p, t, u):                                                                                                            # drops in like a flight case, the doors slam last
    y = key(t, (0, 1.7), (.30, 0, 'in')); q = key(t, (0, 1.12), (.30, 1.14), (.38, .66, 'out'), (.58, 1.08, 'back'), (.80, 1.)); p.move('root', y=y); p.squash('root', q); a = 1 - ramp(t, .22, .30)
    for k, (x, z) in LEGS.items(): p.move('foot' + k, y=.10 * a, z=(.16 if k[0] == 'F' else -.14) * a); p.rot('foot' + k, 40 * a)
    p.rot('head', -24 * a + key(t, (.3, 0), (.38, 22, 'out'), (.60, -12), (.85, 0))); p.rot('jaw', 10 + 24 * a + 26 * bump(t, .5, .86)); doors(p, key(t, (0, 60), (.30, 70), (.42, 105, 'out'), (.80, 2, 'in'))); cone(p, .10 * bump(t, .32, .62)); lids(p, -10 * a + 60 * bump(t, .30, .46)); p.rot('tail', 40 * a)


f.clip('spawn', 1.05, fn=spawn, events=[(.30, 'land'), (.80, 'shut')], follow=SW)


def hurt(p, t, u): k = hit(u); p.rot('hips', -4 * k, 0, 0); p.rot('body', -9 * k, 7 * k); p.move('hips', z=-.07 * k, y=-.03 * k); p.rot('head', -14 * k, -10 * k, 14 * k); p.rot('jaw', 24 * k); p.rot('jowlL', 0, 0, -40 * k); p.rot('jowlR', 0, 0, -26 * k); lids(p, 46 * k); p.rot('earL', 0, 0, -36 * k); p.rot('earR', 0, 0, 36 * k); doors(p, 26 * k); cone(p, -.05 * k); p.rot('tongue', -20 * k, 0, 30 * k)      # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):                                                                                                             # sits, doors hang open, the cone flutters
    p.move('hips', y=-.22, z=-.04, x=.03 * wave(u)); p.rot('hips', -20, 0, 4 * wave(u)); p.rot('body', 4 + 3 * wave(u, 2), 0, 5 * wave(u, 1, .2)); p.rot('head', 22 + 8 * wave(u, 1, .1), 0, 16 * wave(u, 1, .35)); p.rot('jaw', 22); doors(p, 88 + 14 * wave(u, 1, .3)); cone(p, .03 * wave(u, 4)); lids(p, 24, 40); feet(p, BL=(-.06, 0, .10), BR=(.06, 0, .10), FL=(-.05, 0, .06), FR=(.05, 0, .06))
    for n, h in (('L', 0), ('R', .5)): p.rot('eye' + n, 24 * wave(u, 2, h), 24 * wave(u, 2, h + .25))


f.clip('stun', 1.6, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                            # two woofs that are really hiccups; each pops the doors
    e = max(bump(t, .22, .42), bump(t, .66, .88)); a = max(ramp(t, 0, .20) * (1 - ramp(t, .22, .30)), ramp(t, .44, .62) * (1 - ramp(t, .66, .72))); p.move('hips', y=.10 * e - .05 * a); p.rot('hips', -8 * e + 5 * a); p.rot('body', -6 * e + 6 * a); p.squash('body', 1 + .10 * e - .07 * a); p.rot('head', -22 * e + 14 * a, 0, 6 * e); p.rot('jaw', 6 + 34 * e); doors(p, 70 * e); cone(p, .16 * e - .04 * a); lids(p, 44 * a - 10 * e); p.rot('tail', 0, 0, 20 * wave(u, 5)); p.rot('jowlL', 0, 0, -34 * e); p.rot('jowlR', 0, 0, 34 * e); p.rot('earL', 0, 0, -40 * e); p.rot('earR', 0, 0, 40 * e)
    for k in LEGS: p.move('foot' + k, y=.05 * e if k[0] == 'F' else 0)


f.clip('taunt', 1.1, fn=taunt, events=[(.30, 'woof'), (.75, 'woof')], follow=SW)


# the bark: breathes in with open doors until he stands on his hind legs, then the cone comes at you
def breath(p, k, s=0.):
    p.move('hips', y=-.04 * k, z=-.04 * k); p.rot('hips', -9 * k); p.rot('body', -7 * k, 0, 1.2 * s); p.size('body', 1 + .15 * k, 1 + .10 * k, 1 + .06 * k); p.size('head', 1 / (1 + .13 * k), 1 / (1 + .09 * k), 1 / (1 + .05 * k)); p.rot('head', -20 * k, 0, 1.5 * s); p.rot('jaw', 8 + 26 * k); doors(p, 166 * min(k * 1.3, 1)); cone(p, -.09 * k + .008 * s, 1 + .06 * k); p.rot('jowlL', 26 * k, 0, 18 * k); p.rot('jowlR', 26 * k, 0, -18 * k); p.rot('tongue', 0, 0, 0); lids(p, -8 * k); p.rot('earL', 0, 40 * k, 24 * k); p.rot('earR', 0, -40 * k, -24 * k); feet(p, FL=(-.07 * k, 0, .02 * k), FR=(.07 * k, 0, .02 * k)); return p


def inhale(p, t, u): breath(p, key(t, (0, 0), (.16, .62, 'back'), (1.1, 1, 'ease')), np.sin(t * 34) * ramp(t, .2, .8) * (1 - ramp(t, 1., 1.1)))   # noqa: E302,E704


f.clip('inhale', 1.1, fn=inhale, events=[(.06, 'open')], follow=SW[:1] + SW[3:])


def rear(p, k): p.move('hips', y=.05 * k, z=-.14 * k); p.rot('hips', -25 * k); p.rot('head', 20 * k); feet(p, FL=(-.10 * k, .44 * k, -.02 * k), FR=(.10 * k, .44 * k, -.02 * k)); p.rot('footFL', 34 * k, 0, -14 * k); p.rot('footFR', 34 * k, 0, 14 * k); feet(p, BL=(-.05 * k, 0, .10 * k), BR=(.05 * k, 0, .10 * k)); return p     # noqa: E302,E704


def tell_bark(p, t, u): breath(p, 1 + .10 * ramp(t, .1, .5), np.sin(t * 46) * (1 - ramp(t, .5, .6))); rear(p, key(t, (0, 0), (.34, 1, 'back'), (.60, 1)))       # noqa: E302,E704


def do_bark(p, t, u):
    k = key(t, (0, 1), (.10, 0, 'in')); c = key(t, (.02, 0), (.10, 1, 'in'), (.30, .92), (.62, 0)); sh = np.sin(t * 90) * bump(t, .08, .46); d = key(t, (0, 1), (.40, 1), (.85, 0, 'in')); breath(p, 1.10 * k); rear(p, k); p.rot('grilL', 0, 166 * (d - min(k * 1.43, 1))); p.rot('grilR', 0, -166 * (d - min(k * 1.43, 1)))
    p.move('hips', y=-.07 * c, z=.14 * c); p.rot('hips', 7 * c); p.rot('body', 5 * c, 0, 1.2 * sh); p.size('body', 1 - .03 * c, 1 - .10 * c, 1 + .10 * c); p.rot('head', -20 * c, 0, 2 * sh); p.rot('jaw', 40 * c); p.move('cone', z=.20 * c + .025 * sh); p.size('cone', 1 + .10 * c, 1 + .10 * c, 1 + .55 * c); p.rot('jowlL', -20 * c, 0, -70 * c + 12 * sh); p.rot('jowlR', -20 * c, 0, 70 * c + 12 * sh); lids(p, 34 * c); p.rot('earL', 0, -40 * c, -50 * c); p.rot('earR', 0, 40 * c, 50 * c); feet(p, FL=(-.10 * c, 0, .14 * c), FR=(.10 * c, 0, .14 * c)); p.rot('tongue', -30 * c, 0, 20 * sh); p.rot('jaw', 8 * (1 - k - c) if k + c < 1 else 0)


f.clip('tell_bark', .60, fn=tell_bark, follow=SW[3:]); f.clip('do_bark', .95, fn=do_bark, events=[(.10, 'land'), (.10, 'strike'), (.80, 'shut')], follow=SW[3:])


# the bite: chest down, behind up, everything back, then the whole dog arrives
def tell_bite(p, t, u):
    k = key(t, (0, 0), (.10, -.12), (.38, 1, 'back'), (.60, 1)); s = tremble(t, .36, .46, .60, 11); p.move('hips', z=-.20 * k, y=.10 * k); p.rot('hips', 17 * k, 0, 1.6 * s); p.rot('body', 2 * k); p.rot('head', -30 * k, 0, 3 * s); p.rot('jaw', 8 + 30 * k); p.rot('jowlL', 0, 0, -50 * k); p.rot('jowlR', 0, 0, 50 * k); lids(p, 16 * k); p.rot('earL', 0, -40 * k, -46 * k); p.rot('earR', 0, 40 * k, 46 * k); p.rot('tail', 0, 0, 22 * s); feet(p, FL=(-.12 * k, 0, .16 * k), FR=(.12 * k, 0, .16 * k)); doors(p, 2)


def do_bite(p, t, u):
    k = key(t, (0, 1), (.10, 0, 'in')); c = key(t, (.0, 0), (.12, 1, 'in'), (.22, 1), (.60, 0)); m = key(t, (0, 1), (.07, 1.5), (.13, 0, 'in'), (.22, .05), (.42, .4)); p.move('root', z=.62 * c, y=.10 * bump(t, .02, .16)); p.move('hips', z=-.20 * k + .10 * c, y=.10 * k - .02 * c); p.rot('hips', 17 * k - 3 * c); p.rot('body', 2 * k - 2 * c); p.rot('head', -30 * k + 14 * c); p.move('head', z=.10 * c, y=-.03 * c); p.rot('jaw', 6 + 32 * m); p.rot('jowlL', 0, 0, -50 * k - 24 * bump(t, .1, .4)); p.rot('jowlR', 0, 0, 50 * k + 24 * bump(t, .1, .4)); lids(p, 16 * k + 30 * c); p.rot('earL', 0, -40 * k, -46 * k - 20 * c); p.rot('earR', 0, 40 * k, 46 * k + 20 * c)
    a = bump(t, .0, .13); feet(p, FL=(-.12 * k - .04 * c, .16 * a, .16 * k + .12 * c), FR=(.12 * k + .04 * c, .16 * a, .16 * k + .12 * c), BL=(0, .05 * a, -.24 * c), BR=(0, .05 * a, -.24 * c)); doors(p, 2)


f.clip('tell_bite', .60, fn=tell_bite, follow=SW[3:]); f.clip('do_bite', .70, fn=do_bite, events=[(.02, 'step'), (.12, 'strike')], follow=SW[3:])


def die(p, t, u):                                                                                                              # the last bark goes the wrong way: he swells, the doors fly off, he lies down like a tired dog, one leg up
    a = key(t, (0, 0), (.34, 1, 'back'), (.46, 0, 'in')); r = key(t, (.42, 0), (.86, 1, 'in')); b = key(t, (.86, 0), (1.0, .12, 'out'), (1.15, 0, 'in')); p.size('body', 1 + .24 * a, 1 + .18 * a, 1 + .14 * a); p.size('head', 1 / (1 + .2 * a)); p.rot('root', 0, 0, -84 * r + 10 * b); p.move('root', x=-.35 * r, y=.05 * r); d = key(t, (.30, 0), (.46, 150, 'out'), (1.3, 96)); doors(p, d); cone(p, -.10 * a + .30 * key(t, (.40, 0), (.50, 1, 'out'), (.9, .9)), 1); p.rot('head', -18 * a + 20 * r, 0, 16 * r); p.rot('jaw', 10 + 26 * r); lids(p, -10 * a + 96 * ramp(t, .8, 1.1)); p.rot('tongue', 20 * r, 0, -30 * r); p.rot('cone', 0, 10 * r, 16 * r)
    for k in LEGS: s = -1 if k[1] == 'L' else 1; p.move('foot' + k, y=.10 * r * (s < 0) + .05 * a, x=.05 * r, z=(.10 if k[0] == 'F' else -.05) * r); p.rot('foot' + k, 30 * r + 14 * np.sin(t * 40) * bump(t, .9, 1.35) * (k == 'FL'))


f.clip('die', 1.4, fn=die, events=[(.46, 'pop'), (.86, 'land')], follow=SW)

f.hit('cone', 'sphere', .44, (0, 0, -.08), 'weak', 'open'); f.hit('body', 'box', (1.06, 1.02, 1.12), (0, -.02, .14)); f.hit('head', 'sphere', .40, (0, .17, .20)); f.hit('hips', 'box', (.98, .86, .60), (0, .04, .02)); f.hit('footFL', 'sphere', .26, (0, .10, 0)); f.hit('footFR', 'sphere', .26, (0, .10, 0)); f.hit('footBL', 'sphere', .23, (0, .08, 0)); f.hit('footBR', 'sphere', .23, (0, .08, 0))
f.point('mouth', 'jaw', (0, 1.03, .80), model=True); f.point('cone', 'cone', tuple(C + (0, 0, .05)), model=True); f.point('tail', 'tail1', (0, 1.56, -1.03), model=True)

if __name__ == '__main__': f.main()
