"""CARRIER PIGEON: a civil servant as round as a ball. Flying helmet, headset, satchel full of paper bags; far too heavy for its wings, which is why they never stop.
Bored lids, the neck of an oil puddle, the head keeps nodding even in the air. Proud of forty years without a lost bag. Skin b = the leader: golden helmet, red scarf."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f4 import *                                                                                                                 # noqa: F401,F403

f = Foe('pigeon', 'CARRIER PIGEON', 'Neither snow nor rain nor manners.', floor=FLOOR, size=.5, radius=.24, height=.52, tex=512, pen=.0038, accent='#ff8a2a', stats=dict(hp=14, speed=4.5), stride=1.6, aim='body', aimLimit=(50, 30), outline=.6, pitch=5, ground=False)
f.bone('root', None, (0, .24, 0)); f.bone('body', 'root', (0, .24, 0)); f.bone('head', 'body', (0, .345, .055)); f.bone('jaw', 'head', (0, .385, .125)); f.bone('mic', 'head', (.080, .395, .04)); f.bone('tail', 'body', (0, .215, -.125)); f.bone('bag', 'body', (0, .135, .03)); f.bone('flap', 'bag', (0, .118, .045)); f.bone('feet', 'body', (0, .13, -.06))
for s, q in ((-1, 'L'), (1, 'R')): f.bone('wing' + q, 'body', (s * .115, .290, -.02)); f.bone('hand' + q, 'wing' + q, (s * .255, .310, -.03)); f.bone('strap' + q, 'head', (s * .055, .335, .06))

# a ball with a chest; the head sits on it without a neck worth the name
S = Sculpt(res=.0065, zone='plume', bone='body')
S.add(ell((0, .225, -.005), (.142, .128, .148), (-8, 0, 0))).add(ell((0, .255, .060), (.112, .100, .092)), .05).add(ell((0, .215, -.125), (.060, .042, .075), (12, 0, 0)), .05).add(cone((0, .285, .035), (0, .365, .055), .096, .076), .035, 'neck', 'head')
S.add(ell((0, .405, .055), (.081, .078, .082)), .03, 'plume', 'head')
f.sculpt('body', S, tris=440, weights=Soft(.05))
S = Sculpt(res=.0055, zone='helmet', bone='head')                                                                                  # leather flying helmet with rolled rim and ear cups
S.add(ell((0, .415, .042), (.092, .084, .090))).cut(box((0, .345, .10), (.2, .066, .10), 0, (-16, 0, 0)), .006).cut(box((0, .30, 0), (.3, .065, .3)), .004)
f.sculpt('helmet', S, tris=190, weights='head', line=.9, contact=.5)
f.add('gogs', pipe([(-.088, .452, .045), (-.060, .474, .098), (0, .482, .118), (.060, .474, .098), (.088, .452, .045)], .009, 5, 7, flat=.6, cap='flat'), 'strap', 'head', line=.6, contact=.3)
f.add('gogL', turned([(0, 0), (.032, 0), (.034, .010), (.026, .014), (.024, .009), (0, .010)], 8, zones=['brass', 'brass', 'brass', 'brass', 'glass']).at((-.036, .474, .104), R=look(V3(-.25, .45, .86))), 'brass', 'head', line=.6, contact=0); f.mirror('gogL')
f.add('cupL', turned([(0, 0), (.034, 0), (.038, .010), (.034, .024), (0, .028)], 8).at((-.076, .398, .030), R=look(V3(-1, 0, 0))), 'cup', 'head', line=.7, contact=.3); f.mirror('cupL')
f.add('band', pipe([(-.094, .405, .026), (-.082, .470, .018), (0, .511, .012), (.082, .470, .018), (.094, .405, .026)], .0085, 4, 7, cap='flat'), 'cup', 'head', line=.6, contact=.3)
f.add('micA', pipe([(.092, .388, .038), (.100, .360, .080), (.060, .345, .130)], .0045, 4, 5, cap='flat'), 'cup', 'mic', line=.4, contact=0); f.add('micB', globe((.052, .345, .137), (.017, .013, .013), 7, 4), 'foam', 'mic', line=.6, contact=0)
f.eye('eyeL', (-.043, .415, .112), .034, 'head', deg=(-2, -20, 0), iris='#ff7a1a', pupil=.42, irisr=.80, white='#fff6df', lid='#8ea2dc', lidopen=8, lidtilt=6, glow=.35, n=9, dens=1.25)
f.add('beak', merge(horn((0, .392, .118), (0, .368, .198), .024, (0, .012, 0), 6, 4, .9), globe((-.013, .404, .135), (.014, .010, .015), 6, 4), globe((.013, .404, .135), (.014, .010, .015), 6, 4)), 'beak', 'head', line=.7, contact=.3)
f.add('under', horn((0, .378, .116), (0, .358, .172), .017, (0, .002, 0), 5, 3, .9), 'beak2', 'jaw', line=.6, contact=.3)

# wings: two boards with fingers, tipped so that both the pilot below and the one ahead see them
R = np.stack([V3(0, -.62, -.785), V3(-1, 0, 0), np.cross(V3(0, -.62, -.785), V3(-1, 0, 0))], 1)                                      # plate x = toward the trailing edge, y = outward
arm = [(-.028, -.03), (-.036, .08), (-.034, .165), (.055, .170), (.090, .135), (.070, .115), (.098, .075), (.075, .060), (.088, .020), (.05, -.03)]
hand = [(-.034, 0), (-.034, .07), (-.020, .150), (.004, .178), (.018, .150), (.030, .168), (.046, .130), (.058, .142), (.070, .100), (.086, .100), (.088, .050), (.060, .0)]
f.add('wingL', plate(arm, .016, .005, at=(-.105, .290, -.02), R=R), 'wing', 'wingL', line=.8, contact=.3); f.add('handL', plate(hand, .014, .005, at=(-.262, .292, -.02), R=R), 'wing', 'handL', line=.8, contact=.2, wobble=lambda V: .5 * ss(-.30, -.42, V[:, 0])); f.mirror('wingL', 'handL')
f.add('tail', plate(feathers(4, [.110, .126, .126, .110], .05, .17, .10, k=2), .014, .005, at=(0, .225, -.150), deg=(-104, 0, 0)), 'wing', 'tail', line=.8, contact=.3)
f.add('feetL', merge(*[pipe([(-.034, .145, -.075), (-.040 + x * .5, .112, -.105), (-.040 + x, .098, -.140)], [.010, .008, .005], 4, 3, cap='flat') for x in (-.022, 0, .022)]), 'beak2', 'feet', line=.6, contact=.3); f.mirror('feetL')

# the satchel: stuffed, its flap hangs in front, a paper bag looks out
f.add('bag', rounded((.170, .100, .082), .020, at=(0, .080, .062), taper=.92), 'bag', 'bag', line=.8); f.add('flapF', sheet(lambda u, v: np.stack([(u - .5) * .184, .140 - .070 * v ** 1.6 - .006 * np.cos((u - .5) * 6), .004 + .112 * np.sin(np.minimum(v * 1.9, 1.57)) + .002 * v], 1), 4, 4, .010), 'flap', 'flap', line=.8, contact=.4)
f.add('paper', rounded((.060, .070, .050), .008, (0, 24, 10), (.045, .140, .062)), 'paper', 'bag', line=.6)
f.add('sling', pipe([(-.086, .118, .060), (-.140, .205, .078), (-.112, .300, .106), (0, .318, .150), (.112, .270, .128), (.140, .195, .086), (.086, .118, .060)], .012, 4, 10, flat=.5, up=(0, 0, 1), cap='flat'), 'strap', lambda V: dict(body=ss(.14, .20, V[:, 1]), bag=1 - ss(.14, .20, V[:, 1])), line=.6, contact=.4)

f.coat('plume', '#a9b8ee', shade='#5a55b8', hi='#eef2ff', grime=0, scuff=0, shine=.03); f.coat('neck', '#18b48a', shade='#5a1f9a', hi='#b8ffd8', grime=0, scuff=0, shine=.22); f.coat('helmet', '#c4622a', shade='#6a1f2a', hi='#ffc08a', grime=.1, shine=.18); f.coat('strap', '#5a2a3a', shade='#2a0f26', grime=0)
f.coat('brass', '#ffc23a', shade='#b0561a', shine=.5, grime=0); f.coat('glass', '#5ff0ff', shade='#1a7ab8', hi='#ffffff', shine=.8, glow=.25, grime=0, ao=.2); f.coat('cup', '#33265a', shade='#160c30', hi='#8a7ad8', shine=.3, grime=0); f.coat('foam', '#ff4a3a', shade='#a01030', grime=0, light=.3, glow=.2)
f.coat('beak', '#fff0dc', shade='#d08a9a', grime=0, scuff=0, shine=.2); f.coat('beak2', '#ff8a6a', shade='#b03a5a', grime=0, scuff=0); f.coat('wing', '#c3cffa', shade='#8a84e0', grime=0, scuff=0); f.coat('bag', '#e8862a', shade='#8f3320', grime=.2); f.coat('flap', '#ffab3a', shade='#b04a1e', hi='#ffe6a8', grime=.1); f.coat('paper', '#f3dcae', shade='#b08458', grime=0)


@f.under
def pattern(t):
    w = t.at('wing'); d = np.where(np.abs(t.P[:, 0]) > .14, np.abs(t.P[:, 0]) - .36, -(t.P[:, 2] + .235)); t.fill(w * (d > 0), '#4a4aa8'); y = np.abs(t.P[:, 0]); t.fill(w * (np.abs(y - .195) < .012) * (y > .1), '#4a4aa8'); t.fill(w * (np.abs(y - .235) < .010), '#4a4aa8')
    n = t.at('neck'); t.fill(n * t.edge(.018 * np.sin(np.arctan2(t.P[:, 0], t.P[:, 2]) * 5) + .325 - t.P[:, 1]), '#2ad0a0'); t.fill(n * t.edge(t.P[:, 1] - .316 + .008 * np.sin(np.arctan2(t.P[:, 0], t.P[:, 2]) * 7)), '#d04ad8')
    m = t.at('plume') * (t.P[:, 1] < .335); wob = .010 * np.sin(np.arctan2(t.P[:, 0], t.P[:, 2]) * 9); t.fill(m * t.edge(.288 + wob - t.P[:, 1]), '#d04ad8'); t.fill(m * t.edge(np.hypot(t.P[:, 0] / .095, (t.P[:, 1] - .19) / .085) * .09 - .09) * (t.P[:, 2] > 0), '#dfe6ff')


@f.over
def ink(t):
    for j, y in enumerate((.262, .232, .202)):                                                                                    # scallops of the chest
        for i in range(-3, 4): a = (i + .5 * (j % 2)) * .42; q = [V3(np.sin(a + d) * .150, y - .012 * np.cos(d * 9), np.cos(a + d) * .165) for d in (-.17, -.08, 0, .08, .17)]; t.stroke(q, .0026, '#6a62c4' if j else '#7a1f9a', on='plume', depth=.06, taper=(.3, .3))
    t.stitch([(-.078, .086, .112), (0, .078, .116), (.078, .086, .112)], w=.0022, color='#fff0c0', on='flap'); t.decal((0, .098, .118), (0, .2, 1), .066, lambda cv: (cv.shape(path([(-40, -22), (-40, 22), (40, 22), (40, -22)], True, smooth=False) if False else [(-40, -22, 1), (-40, 22, 1), (40, 22, 1), (40, -22, 1)], '#fff3d6', 5), cv.brush([(-40, 22), (0, -4), (40, 22)], 5)), on='flap')
    t.stroke([(0, .50, .06), (0, .505, 0), (0, .47, -.05)], .0022, '#6a1f2a', on='helmet'); t.stitch([(-.045, .47, .085), (-.052, .49, .02), (-.05, .46, -.04)], w=.002, color='#ffd9a0', on='helmet'); t.stitch([(.045, .47, .085), (.052, .49, .02), (.05, .46, -.04)], w=.002, color='#ffd9a0', on='helmet')


@f.skin('b')
def leader(g): recolor(g, 'helmet', '#ffd02a', '#c05a10', '#fff6c0'); recolor(g, 'strap', '#ff2f3a', '#8f0a2a'); recolor(g, 'cup foam', '#e02040', '#7a0a2a'); recolor(g, 'plume', '#eef0ff', '#7a74c8')


# ---- moves: head and body trade places when it nods
FO = [(['bag'], 6., .35, .7), (['flap'], 11., .5, .5), (['feet'], 3., .25), (['tail'], 4., .3), (['mic'], 6., .25)]
def flap(p, u, n=2, up=62, dn=-46, ph=0., bias=0.):                                                                                 # noqa: E302
    s = wave(u, n, ph); c = wave(u, n, ph - .16); a, b = (up + dn) / 2 + (up - dn) / 2 * s + bias, 34 * c - 6
    for q, k in (('L', -1), ('R', 1)): p.rot('wing' + q, 12 * wave(u, n, ph + .25), 0, k * a); p.rot('hand' + q, 0, 0, k * b)
    return p


def coo(p, u, n=2, k=1.): w = wave(u, n, .1); w = np.sign(w) * abs(w) ** .6; return p.move('head', z=.026 * k * w, y=-.006 * k * abs(w)).rot('head', 8 * k * w)


f.clip('idle', .9, loop=True, fn=lambda p, t, u: blink(coo(flap(p, u, 3), u, 1).move('root', y=-.018 * wave(u, 3, .12)).rot('body', -10, 0, 3 * wave(u, 1)).rot('tail', -14 + 6 * wave(u, 3)), u), follow=FO)
def fly(p, t, u): blink(coo(flap(p, u, 2, 56, -40), u, 1, 1.2).move('root', y=-.02 * wave(u, 2, .12)).rot('body', 14, 0, 4 * wave(u, 1)).rot('head', -8).rot('tail', -6 + 8 * wave(u, 2)), u)                              # noqa: E302,E704
f.clip('move', .56, loop=True, fn=fly, follow=FO); f.clip('fly', .56, loop=True, fn=fly, follow=FO)


def fold(p, k): [p.rot('wing' + q, 0, s * 58 * k, s * -22 * k).rot('hand' + q, 0, s * 26 * k, s * -16 * k) for q, s in (('L', -1), ('R', 1))]; return p


def dive(p, t, u):
    k = ramp(t, .22, .42) * (1 - ramp(t, .92, 1.15)); a = key(t, (0, 0), (.20, -34, 'out'), (.42, 62, 'ease'), (.85, 62), (1.0, -30, 'back'), (1.2, 0)); fold(flap(p, u * 4, 1, 60 * (1 - k), -40 * (1 - k)) if k < .5 else p, k); p.rot('body', a); p.rot('head', -a * .55); p.move('root', y=.05 * bump(t, .05, .35)); p.size('body', 1 - .10 * k, 1 - .06 * k, 1 + .22 * k); p.rot('jaw', 34 * k); [p.rot(n, -30 * k) for n in ('lidL', 'lidR')]; p.rot('tail', 20 * k + 30 * bump(t, .85, 1.1)); p.size('head', 1 + .18 * k)


f.clip('dive', 1.2, fn=dive, events=dict(strike=.62), follow=FO)


def drop(p, t, u):
    flap(p, u, 2); k = key(t, (0, 0), (.14, 1, 'back'), (.30, 1), (.6, 0)); p.rot('body', -10 - 22 * k); p.rot('flap', -112 * key(t, (0, 0), (.18, 1, 'back'), (.40, 1), (.6, 0))); p.move('bag', y=-.03 * bump(t, .18, .34), z=.03 * k); p.squash('bag', 1 + .30 * k - .45 * bump(t, .2, .38)); p.rot('head', 34 * k); p.move('root', y=.05 * bump(t, .22, .6)); p.rot('jaw', 20 * k)


f.clip('drop', .6, fn=drop, events=dict(fire=.25), follow=FO)
def scatter(p, t, u): k = key(t, (0, 0), (.10, 1, 'out'), (.55, 1), (.8, 0)); flap(p, u, 5, 70, -60); p.rot('body', -30 * k, 0, 360 * ramp(t, .08, .62)); [p.rot(n, -34 * k) for n in ('lidL', 'lidR')]; p.rot('jaw', 40 * k); p.squash('body', 1 + .18 * k); p.size('head', 1 + .2 * k); p.rot('head', 10 * np.sin(t * 60) * k)      # noqa: E302,E704
f.clip('scatter', .8, fn=scatter, follow=FO)
f.clip('spawn', .8, fn=lambda p, t, u: (flap(p, u, 4, 66, -50), p.move('root', y=key(t, (0, .7), (.34, -.07, 'in'), (.8, 0, 'back'))), p.rot('body', key(t, (0, 50), (.34, -34, 'out'), (.8, -10))), p.squash('body', key(t, (0, 1.15), (.34, .78), (.55, 1.08), (.8, 1)))), events=dict(open=.34), follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (flap(p, u, 1, 74, 30), p.rot('body', -10 - 40 * hit(u), 0, 30 * hit(u)), p.squash('body', 1 - .2 * hit(u)), p.rot('jaw', 40 * hit(u)), [p.rot(n, -34 * hit(u)) for n in ('lidL', 'lidR')]), follow=FO)
f.clip('stun', 1.2, loop=True, fn=lambda p, t, u: spin_eyes(flap(p, u, 3, 20, -70), u, 24).rot('body', 16 * wave(u), 0, 18 * wave(u, 1, .25)).rot('head', 14 * wave(u, 1, .4), 0, 24 * wave(u, 1, .1)).rot('jaw', 26), follow=FO)
f.clip('taunt', 1.2, fn=lambda p, t, u: (flap(p, u, 4), coo(p, u, 4, 1.8 * bump(u, .05, .95)), p.rot('body', -26 * bump(u, .0, 1), 0, 6 * wave(u, 2)), p.squash('body', 1 + .16 * bump(u, .1, .9)), p.rot('jaw', 22 * abs(wave(u, 4)) * bump(u, .1, .9)), p.rot('tail', -50 * bump(u, .1, .9))), follow=FO)
def die(p, t, u):                                                                                                                 # noqa: E302
    k = ramp(t, .1, .4); flap(p, u, 3, 60 - 20 * k, -30 + 60 * k); p.rot('body', key(t, (0, -10), (.12, -60, 'out'), (.9, 178, 'ease')), 0, 200 * ramp(t, .1, .9)); p.squash('body', key(t, (0, 1), (.10, .72), (.25, 1.14), (.9, 1))); p.rot('jaw', 44); [p.rot(n, a * ramp(t, .4, .7)) for n, a in (('lidL', 74), ('lidR', 40))]; p.rot('feet', -60 * k); p.rot('flap', -120 * k); p.move('root', y=key(t, (0, 0), (.15, .10, 'out'), (.9, -.10)))


f.clip('die', .9, fn=die, events=dict(land=.9), follow=FO)
f.hit('body', 'sphere', .20, (0, .0, 0)); f.hit('head', 'sphere', .125, (0, .065, .01), 'weak'); f.hit('bag', 'sphere', .11, (0, -.04, .01)); f.hit('wingL', 'sphere', .13, (-.13, 0, 0)); f.hit('wingR', 'sphere', .13, (.13, 0, 0))
f.point('mouth', 'jaw', (0, .37, .18), model=True); f.point('bag', 'bag', (0, .03, .05), model=True)

if __name__ == '__main__': f.main()
