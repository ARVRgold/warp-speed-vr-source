"""SIR CUDDLES: a three-meter teddy knight. A colander for a helmet, a picnic cloth for a cape, a cushion for a shield, and one long seam that must not open."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
import numpy as np

f = Foe('sircuddles', 'SIR CUDDLES', 'He only wants a hug. A long one.', floor=1, size=3.0, radius=.85, height=2.95, tex=2048, pen=.0125, accent='#ffb52a', stats=dict(hp=220, speed=1.5), stride=1.65, aim='head', aimLimit=(50, 25), outline=1.5, pitch=8)
SH, EL, HA = np.array([-.60, 1.70, .0]), np.array([-.98, 1.36, .05]), np.array([-1.08, .92, .18])                                 # shoulder, elbow, paw (left)
f.bone('root', None, (0, 0, 0)); f.bone('spin', 'root', (0, .95, 0)); f.bone('hips', 'spin', (0, .80, 0)); f.bone('body', 'hips', (0, 1.0, 0)); f.bone('chest', 'body', (0, 1.45, 0)); f.bone('head', 'chest', (0, 1.98, .04)); f.bone('jaw', 'head', (0, 2.06, .20)); f.bone('pot', 'head', (0, 2.62, 0))
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = np.array([-s, 1, 1]); f.bone('arm' + S_, 'chest', SH * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('hand' + S_, 'fore' + S_, HA * m); f.bone('foot' + S_, 'spin', (s * .40, .16, .06)); f.bone('ear' + S_, 'head', (s * .34, 2.60, 0))
    f.bone('lip' + S_, 'body', (s * .06, 1.0, .55)); f.bone('rip' + S_, 'chest', (s * .06, 1.62, .45))
f.bone('shield', 'foreL', (-1.10, 1.18, .34)); f.bone('cape', 'chest', (0, 1.90, -.36)); f.bone('cape1', 'cape', (0, 1.30, -.66)); f.bone('button', 'head', (-.19, 2.47, .46))

# ---- body: one big belly with a slit from chin to belly (its walls are the pink inside)
S = Sculpt(res=.0135, zone='fur', bone='body')
S.add(ell((0, 1.16, .02), (.74, .68, .63))).add(ell((0, 1.60, -.02), (.61, .44, .47)), .20).add(ell((0, .72, -.02), (.60, .30, .50)), .16)
S.disp(lambda P: .030 * (noise(P * (1, .8, 1), 3.2, 2, 3) - .5))
S.cut(box((0, 1.27, .64), (.013, .69, .30), .0), .0, 'guts')


def torso(V):
    x, y, z = V.T; fr = ss(.30, .54, z) * ss(.55, .03, np.abs(x)); up = ss(1.15, 1.45, y); v = ss(.50, .74, y) * ss(2.06, 1.88, y); g = fr * v; r = 1 - g; k = ss(.70, 1.0, y); c = ss(1.20, 1.62, y); L = x < 0
    return dict(lipL=g * (1 - up) * L, lipR=g * (1 - up) * ~L, ripL=g * up * L, ripR=g * up * ~L, hips=r * (1 - k), body=r * k * (1 - c), chest=r * k * c)


f.sculpt('torso', S, tris=2300, weights=torso, wobble=.12, maxedge=.24)
for i, y in enumerate(np.linspace(.78, 1.86, 7)):                                                                                # the laces that hold it shut
    p = [S.ray((x, y + dy, 1.4), (0, 0, -1))[0] + (0, 0, .012) for x, dy in ((-.125, .03), (-.05, .012), (.05, -.012), (.125, -.03))]
    f.add('lace%d' % i, pipe(p, .021, 5, 5), 'thread', lambda V, u=ss(1.15, 1.45, y): (lambda a: dict(lipL=(1 - a) * (1 - u), lipR=a * (1 - u), ripL=(1 - a) * u, ripR=a * u))(ss(-.05, .05, V[:, 0])), line=.8, contact=.8)

# ---- limbs: stuffed tubes with paws; the feet carry the legs like rubber
S = Sculpt(res=.0165, zone='fur')
S.add(tube([SH + (.10, .02, 0), SH, EL, HA], [.25, .25, .215, .23], 12)).add(ell(HA + (-.02, -.10, .03), (.225, .25, .225), (0, 0, -8)), .08).add(ell(HA + (.17, -.02, .13), (.09, .13, .09), (0, 0, 30)), .06)
S.add(ell(HA + (.085, -.14, .17), (.125, .145, .085), (0, 25, 0)), .02, 'pad')
f.sculpt('armL', S, tris=760, weights=Chain(['armL', 'foreL', 'handL'], tuple(HA + (0, -.3, .05)), .85), wobble=.08, maxedge=.2); f.mirror('armL')
f.add('clawsL', same([horn(HA + (-.10 + .085 * i, -.27, .13), HA + (-.12 + .10 * i, -.475, .27), .050, (0, -.02, -.05), 6, 4, .8) for i in range(3)]), 'bone', 'handL', line=.9); f.mirror('clawsL')
S = Sculpt(res=.0165, zone='fur')
S.add(tube([(-.33, .84, 0), (-.38, .52, .01), (-.40, .20, .03)], [.31, .29, .26], 10)).add(ell((-.41, .165, .13), (.27, .175, .37), (0, -8, 0)), .07).add(ell((-.435, .19, .43), (.185, .155, .10), (-14, -8, 0)), .02, 'pad').keep(plane((0, -1, 0), 0), .02)
f.sculpt('legL', S, tris=640, weights=lambda V: dict(hips=ss(.26, .66, V[:, 1]), footL=1 - ss(.26, .66, V[:, 1])), wobble=.05, maxedge=.2); f.mirror('legL')

# ---- head
S = Sculpt(res=.0125, zone='fur', bone='head')
S.add(ell((0, 2.30, .02), (.52, .45, .44))).add(ell((0, 2.10, .10), (.44, .24, .34)), .10).pair(ell((-.40, 2.66, -.03), (.185, .185, .085), (0, 0, 14)), .05, 'fur', 'earL').pair(ell((-.41, 2.67, .055), (.115, .115, .055), (0, 0, 14)), .012, 'earin', 'earL', op=1)
S.add(ell((0, 2.20, .44), (.275, .165, .225)), .03, 'pale').add(ell((0, 1.985, .30), (.30, .10, .30)), .02, 'pale', 'jaw').add(ell((0, 2.305, .635), (.115, .075, .06)), .015, 'nose').pair(ell((-.20, 2.525, .36), (.185, .058, .12), (18, 12, -24)), .03)
S.cut(box((0, 2.075, .60), (.275, .026, .30), .01, (5, 0, 0)), .015, 'maw', 'head').cut(ball((.56, 2.80, .02), .085), .01, 'fur', 'earR')
S.disp(lambda P: .020 * (noise(P, 5, 2, 8) - .5))
f.sculpt('head', S, tris=2200, weights=Soft(.035), dens=1.35, wobble=.06)
f.eye('eyeR', (.195, 2.385, .400), .122, 'head', deg=(-3, 10, 0), iris='#ff3b1f', pupil=.30, irisr=.62, lid='#9a5a4a', lidopen=24, lidtilt=30, veins=7, both=False, glow=.6, dens=1.7, n=16)
f.add('button', merge(turned([(0, -.020), (.112, -.020), (.128, -.004), (.122, .018), (.092, .020), (.082, .008), (0, .008)], 16).at((-.205, 2.375, .478), R=look((-.30, .05, 1.))), pipe([(-.19, 2.50, .43), (-.185, 2.44, .50), (-.205, 2.385, .497)], .012, 4, 5)), 'button', 'button', line=.9, dens=1.4)
f.add('fangs', teeth([(-.245, 2.125, .420), (-.16, 2.105, .585), (0, 2.095, .650), (.16, 2.105, .585), (.245, 2.125, .420)], 8, [.14, .10, .075, .10, .14], (0, -1, .05), .036, jitter=.22, k=5, shrink=.1), 'bone', 'head', line=.9, contact=.7, dens=1.3)
f.add('unders', teeth([(-.23, 2.030, .400), (-.14, 2.045, .545), (0, 2.045, .590), (.14, 2.045, .545), (.23, 2.030, .400)], 7, [.09, .075, .06, .075, .09], (0, 1, .05), .032, jitter=.25, seed=5, k=5, shrink=.1), 'bone', 'jaw', line=.8, contact=.7, dens=1.3)
f.add('tufts', merge(*[horn(a, b, r, (0, .02, 0), 5, 3, .55) for a, b, r in (((-.415, 2.16, .16), (-.68, 2.06, .20), .085), ((-.46, 2.27, .10), (-.70, 2.26, .10), .075), ((-.37, 2.06, .20), (-.56, 1.90, .26), .070), ((.415, 2.16, .16), (.68, 2.06, .20), .085), ((.46, 2.27, .10), (.70, 2.26, .10), .075), ((.40, 2.06, .18), (.56, 1.90, .24), .075))]), 'fur', 'head', wobble=.3, line=.8)

# ---- the knight: colander, pot lids on the shoulders, a tufted cushion, a picnic cloth
TILT = rot((-9, 0, -8)); POT = np.array([.0, 2.60, -.02])
f.add('pot', turned([(0, .02), (.35, .02), (.405, .0), (.430, .016), (.390, .045), (.380, .14), (.340, .235), (.250, .312), (.125, .352), (0, .360)], 20, shape=lambda a, y: 1 - .10 * np.clip(np.cos(a - 2.4) * 3 - 2, 0, 1) * (y > .05)).at(POT, R=TILT), 'steel', 'pot')
f.add('guard', plate([(-.050, .17), (.050, .17), (.048, .02), (.088, -.05), (.080, -.165), (-.080, -.165), (-.088, -.05), (-.048, .02)], .024, .007).at((0, 2.535, .485), (-24, 0, 0)), 'steel', 'pot', line=.9)
f.add('plume', merge(*[horn(POT + TILT @ np.array((.0, .315, -.03)), POT + TILT @ np.array(b), .070, c, 5, 5, .5, .55) for b, c in (((-.05, .47, -.58), (0, .20, .02)), ((.12, .55, -.48), (.02, .20, .03)), ((-.17, .57, -.40), (-.02, .19, .03)), ((.02, .66, -.30), (0, .16, .06)))]), 'plume', 'pot', wobble=1.)
LID = turned([(0, -.035), (.27, -.055), (.292, -.040), (.285, -.012), (.21, .040), (.05, .062), (.035, .080), (.062, .110), (.040, .138), (0, .140)], 18)
f.add('lidplateL', LID.at(SH + (-.135, .165, .01), R=look((-.62, .78, .06))), 'steel', lambda V: dict(armL=.6 + 0 * V[:, 0], chest=.4 + 0 * V[:, 0])); f.mirror('lidplateL')
CU = np.array([-1.12, 1.20, .52])


def cushion(P):
    d = P - CU; return -.030 * sum(np.exp(-((d[:, 0] - a) ** 2 + (d[:, 1] - b) ** 2) / .004) for a in (-.27, .27) for b in (-.27, .27))


S = Sculpt(res=.0145, zone='cushion'); S.add(box(CU, (.37, .37, .035), .035)).add(ell(CU, (.545, .545, .205)), .16).keep(box(CU, (.535, .535, .5), .05), .05)
for a in (-1, 1):
    for b in (-1, 1): S.add(cone(CU + (a * .36, b * .36, 0), CU + (a * .60, b * .60, 0), .105, .030), .09)
S.disp(cushion)
f.sculpt('cushion', S, tris=900, weights='shield', wobble=.10, maxedge=.22)
f.add('tassels', same([horn(CU + (a * .60, b * .60, 0), CU + (a * .72, b * .60 - .17, 0), .040, (a * .06, .05, 0), 6, 4, 1., .3) for a in (-1, 1) for b in (-1, 1)]), 'rope', 'shield', wobble=.6, line=.8)
f.add('strapL', ring(EL * .55 + HA * .45, .235, .030, 14, 5, (0, 0, -14), 2.6), 'grip', 'foreL', line=.9); f.mirror('strapL')


def cloth(u, v):
    a = (u - .5) * 2; w = .60 + .36 * v ** .8; rag = .10 * (np.abs(np.mod(u * 7 + .3, 1) - .5) * 2 - .5) * ss(.75, 1, v); x = a * w; z = -.06 - .36 * np.sqrt(np.clip(1 - (a * .93) ** 2, 0, 1)) - .52 * v * (1 - .30 * a * a) + .045 * np.sin(a * 9) * v; return np.stack([x, 1.93 - .10 * a * a - 1.42 * v - rag, z], -1)


f.add('cape', sheet(cloth, 16, 7, .022, zones=('cape', 'cape')), 'cape', Chain(['chest', 'cape', 'cape1'], (0, .45, -.95), .8), wobble=lambda V: ss(1.6, .6, V[:, 1]), contact=0, dens=.8)

# ---- colors
FUR = '#efdfb6'
f.coat('fur', FUR, shade='#9c5f68', hi='#fffaf0', dots=.8, scuff=0, grime=.35, crease=.9); f.coat('pale', '#eda92c', shade='#8f431a', scuff=0, grime=.3); f.coat('pad', '#eda92c', shade='#8f431a', scuff=0, grime=.4); f.coat('earin', '#c9572e', shade='#6e1c2a', scuff=0); f.coat('guts', '#ff3f8e', shade='#a3125a', light=0, glow=.8, scuff=0, grime=0, dots=.7, ao=0, crease=0, line=.35); f.coat('thread', '#ff5fa2', shade='#94145a', shine=.3, grime=0, scuff=0)
f.coat('maw', '#3a0a1c', light=0, scuff=0, grime=0); f.coat('nose', '#2a1a28', shine=.8, scuff=0); f.coat('bone', '#fff3d6', shade='#c9a05a', shine=.5, grime=.1, scuff=0); f.coat('button', '#30304a', shade='#12101f', shine=.35, scuff=.4); f.coat('lidR', '#9a5a4a', shine=0, scuff=0)
f.coat('steel', '#b4bcc4', shade='#4f5670', shine=.55, scuff=.6, grime=.6); f.coat('grip', '#3a2a35', shade='#17101a', shine=.4); f.coat('plume', '#e8321e', shade='#7a1226', dots=.9, scuff=0); f.coat('cushion', '#5d8a2e', shade='#24450f', hi='#b8d86a', dots=.9, scuff=.2, grime=.4); f.coat('rope', '#ffd35a', shade='#a8641c', scuff=0); f.coat('cape', '#f4e6c8', shade='#a8785f', light=0, grime=.4, scuff=0)


@f.under
def cloths(t):
    x, y, z = t.P.T; c = t.at('cape'); b = .165; i = (np.mod(np.arctan2(x, -z) * 5.2, 1) < .5); j = np.mod(y / b, 1) < .5; t.fill(c * (i ^ j), '#ee6a55'); t.fill(c * (i & j), '#c81f2c')
    d = t.P - CU; m = t.at('cushion'); t.fill(m * t.edge(np.abs(d[:, 2]) - .022), '#ffd35a')
    b = t.at('fur'); n = t.noise(2.2, 2, 6); t.fill(b * ss(.62, .65, n), '#d9bd84')


@f.over
def print_(t):
    # fur: short strokes that run down the body
    t.fur('fur', .10, .085, ['#a0606a', '#8a4a3a', '#ffffff'], .0058)
    # seams of the maker, patches of nobody
    t.stitch([(x, 2.74 - .55 * x * x, .0 + 0 * x) for x in np.linspace(-.25, .25, 5)], w=.010, color='#3a1420', on='fur')
    for s in (-1, 1):
        t.stitch([(s * (.60 + .245 * np.cos(a) * .6), 1.70 + .25 * np.cos(a) * .8, .25 * np.sin(a)) for a in np.linspace(-.4, 2.9, 9)], w=.009, color='#f4e6c8', on='fur', cross=True)
        t.stitch([(s * .20, .60, .53), (s * .36, .66, .42), (s * .52, .72, .22)], w=.009, color='#f4e6c8', on='fur', cross=True)
        def paw(cv): cv.put(cv.mask(ellipse((0, -10), 20, 15)), '#b8401e'); [cv.put(cv.mask(ellipse((x, y), 7.5)), '#b8401e') for x, y in ((-24, 12), (-9, 22), (9, 22), (24, 12))]                               # noqa: E306
        t.decal((s * .445, .21, .50), (s * -.14, .22, 1), .40, paw, on='pad', depth=.12)
    def patch(a, b):                                                                                                             # noqa: E306
        def go(cv):
            M = cv.shape([(-34, -30, 1), (-36, 30, 1), (32, 35, 1), (36, -32, 1)], a, 2.6, smooth=False)
            with cv.inside(M): [cv.brush([(x, -40), (x + 3, 40)], 3.4, b, taper=(0, 0)) for x in (-24, -4, 16)]; [cv.brush([(-40, y), (40, y + 3)], 3.4, b, taper=(0, 0)) for y in (-20, 2, 24)]
            for q in np.linspace(-26, 26, 5): [cv.brush([(q, e), (q + 1, e * 1.36)], 2.4, '#f4e6c8', taper=(0, 0)) for e in (-28, 28)]; [cv.brush([(e, q), (e * 1.32, q + 1)], 2.4, '#f4e6c8', taper=(0, 0)) for e in (-30, 30)]
        return go
    t.decal((.46, 1.02, .46), (.62, -.05, .75), .46, patch('#6b3f8f', '#9a6ac0'), on='fur', up=(.12, 1, 0), depth=.22); t.decal((-.42, .50, .29), (-.3, 0, 1), .34, patch('#4f7a35', '#b8d86a'), on='fur', up=(-.2, 1, 0), depth=.15); t.decal((.30, 1.4, -.44), (.4, .1, -1), .40, patch('#c81f2c', '#ffb52a'), on='fur', depth=.2)
    def arms(cv):                                                                                                                # his coat of arms: a bear skull over crossed needles
        for s in (-1, 1): cv.brush([(-33 * s, -34), (33 * s, 30)], [2.2, 3.6], '#0e0a14', taper=(0, 0)); cv.brush([(-32 * s, -33), (32 * s, 29)], [1.0, 2.0], '#ffd35a', taper=(0, 0))
        for s in (-1, 1): cv.put(cv.mask(ellipse((s * 17, 23), 11.5))); cv.put(cv.mask(ellipse((s * 17, 23), 9)), '#fff0d0'); cv.put(cv.mask(ellipse((s * 17, 23), 4.5)), '#c81f2c')
        cv.shape([(-24, 6), (-16, 23), (0, 27), (16, 23), (24, 6), (17, -9), (11, -13), (10, -23), (0, -25), (-10, -23), (-11, -13), (-17, -9)], '#fff0d0', 2.4, tone='#c9a05a', depth=.4)
        for s in (-1, 1): cv.put(cv.mask(path([(s * 4, 3), (s * 8, 12), (s * 17, 11), (s * 17, 2), (s * 10, -2)], True)))
        cv.put(cv.mask(path([(0, 0), (-4, -7), (4, -7)], True))); [cv.brush([(x, -13), (x, -23)], 1.3, taper=(0, 0)) for x in (-6, -2, 2, 6)]
    t.decal(CU + (0, 0, .2), (0, 0, 1), .92, arms, on='cushion', depth=.12)
    for a in (-1, 1):
        for b in (-1, 1):
            q = CU + (a * .27, b * .27, .16); t.decal(q, (0, 0, 1), .10, lambda cv: (cv.put(cv.mask(ellipse((0, 0), 34))), cv.put(cv.mask(ellipse((0, 0), 25)), '#ffd35a')), on='cushion', depth=.12)
            [t.stroke([q + (np.cos(w) * .05, np.sin(w) * .05, 0), q + (np.cos(w) * .12, np.sin(w) * .12, .01)], .007, on='cushion', depth=8) for w in (a * .4 + np.arange(5) * TAU / 5)]
    B = np.array([-.205, 2.375, .478]); d = np.array([-.30, .05, 1.])
    def btn(cv): [cv.put(cv.mask(ellipse((x, y), 6.5)), '#0a0812') for x in (-12, 12) for y in (-12, 12)]; cv.brush([(-12, -12), (12, 12)], 4.6, '#ff5fa2', taper=(0, 0)); cv.brush([(-12, 12), (12, -12)], 4.6, '#ff5fa2', taper=(0, 0))      # noqa: E306
    t.decal(B + d * .015, d, .25, btn, on='button', depth=.03)
    for s in (-1, 1): t.stroke([(s * .30, 2.20, .40), (s * .34, 2.13, .37), (s * .33, 2.05, .37)], .010, on='pale'); [t.stroke([(s * x, y, .62), (s * (x + .012), y + .012, .62)], .010, '#8f431a', on='pale', depth=8, taper=(0, 0)) for x, y in ((.10, 2.23), (.15, 2.20), (.12, 2.16), (.18, 2.25))]
    t.stroke([(0, 2.25, .66), (0, 2.20, .665), (0, 2.14, .655)], .011, on='pale')
    for y, rr, n in ((.09, .388, 18), (.17, .372, 16), (.245, .33, 13), (.31, .25, 9)):                                             # the holes of the colander, the slots of the spatula
        for a in np.arange(n) / n * TAU + y * 9: p = POT + TILT @ np.array([rr * np.cos(a), y, rr * np.sin(a)]); t.stroke([p, p + (0, .001, 0)], .0165, '#1a1626', on='pot', depth=5, taper=(0, 0), wob=0)
    for x in (-.042, 0, .042): t.stroke([(x, 2.50, .505), (x, 2.41, .545)], .0095, '#1a1626', on='guard', depth=5, taper=(0, 0))


# ---- moves. Paws are placed with ik: P(x, y, z) are places of its left paw, the right one mirrors x
REST = np.array([-1.08, .95, .30]); RR = np.array([1.08, .95, .30]); POLE = (-1, -.2, -.6)
SW = [(['cape', 'cape1'], 1.1, .28), (['earL', 'earR'], 3., .22), ('button', 2.2, .16)]


def paws(p, l=REST, r=RR, sh=(6, -24, 4), wl=(0, 0, 0), wr=(0, 0, 0)):
    p.ik('armL', 'foreL', 'handL', l, POLE, flat=False); p.ik('armR', 'foreR', 'handR', r, (1, -.2, -.6), flat=False); p.rot('handL', *wl); p.rot('handR', *wr); p.face('shield', x=sh[0], y=sh[1], z=sh[2])
    c = p.world()[0][p.sk.i('chest')][:, 1]; p.rot('cape', 1.5 * np.degrees(np.arcsin(np.clip(-c[2], 0, .6))) * ss(.55, .85, c[1])); return p                        # leaning back: the cape hangs clear of his back (lying down it stays flat)


def V3(*q): return np.array(q, float)
def brisk(fn, k): return lambda p, t, u: fn(p, t * k, u)                                                                          # the same move, k times faster (FORMATS limits spawn, taunt and die)


def breathe(p, u, a=1.): p.squash('body', 1 + .020 * a * wave(u)); p.size('chest', 1 + .012 * a * wave(u, 1, .1)); return p                                                                                       # noqa: E302,E704


def idle(p, t, u): breathe(p, u); p.rot('chest', 0, 4 * wave(u, 1, .1), 2 * wave(u, 1, .3)); p.rot('head', 4 + 2 * wave(u, 1, .2), 5 * wave(u, 1, .35), 7 * wave(u, 1, .15)); p.rot('jaw', 5 + 4 * wave(u, 1, .3)); p.rot('lidR', 55 * bump(u, .62, .69)); p.rot('earR', 0, 0, 26 * bump(u, .3, .38)); paws(p, REST + V3(0, .03 * wave(u, 1, .2), 0), RR + V3(0, .03 * wave(u, 1, .1), .02))      # noqa: E302,E704


f.clip('idle', 2.4, loop=True, fn=idle, follow=SW)


def walk(p, t, u):
    for b, ph in (('footL', 0.), ('footR', .5)): z, y, on = stride(u, 1.65, .30, .58, ph); p.move(b, z=z, y=y); p.rot(b, 0 if on else -22 * np.sin(np.pi * min(y / .30, 1)) * .5)
    s = np.cos(TAU * (u - .29)); p.move('hips', x=-.13 * s, y=.07 * abs(np.sin(TAU * (u - .29))) - .04); p.rot('hips', 3, -10 * wave(u, 1), 7 * s); p.rot('chest', 5, 14 * wave(u, 1), -8 * s); p.rot('head', -2 + 4 * wave(u, 2), -6 * wave(u, 1), 9 * np.cos(TAU * (u - .40))); p.rot('jaw', 8 + 7 * wave(u, 2)); p.squash('body', 1 - .035 * np.cos(2 * TAU * (u - .04)))
    c = V3(-.13 * s, 0, 0); paws(p, REST + c + V3(-.02, .10 + .06 * wave(u, 2), .10 - .22 * wave(u, 1)), RR + c + V3(0, .08 + .08 * wave(u, 2), .06 + .36 * wave(u, 1)), sh=(6 + 5 * wave(u, 2), -24, 6 * s))


f.clip('move', 1.1, loop=True, fn=walk, events=[(.02, 'step'), (.57, 'step')], follow=SW)


def spawn(p, t, u):
    y = key(t, (0, 4.2), (.42, 0, 'in')); q = key(t, (0, 1.15), (.42, 1.15), (.52, .62, 'out'), (.78, 1.10, 'back'), (1.0, .97), (1.4, 1)); p.move('root', y=y); p.squash('hips', q); p.rot('head', key(t, (0, -20), (.42, -20), (.55, 40, 'out'), (.95, -22, 'back'), (1.6, 4))); p.rot('jaw', key(t, (.5, 0), (.95, 34, 'back'), (1.3, 30), (1.6, 5))); p.rot('head', 0, 0, 7 * np.sin(t * 40) * bump(t, .9, 1.4))
    up = key(t, (0, 1), (.42, 1), (.56, -.6, 'out'), (.95, .55, 'back'), (1.25, .5), (1.6, 0)); d = V3(-.10, .95, .05) * max(up, 0) + V3(-.10, .35, .2) * min(up, 0); paws(p, REST + d + V3(0, y, 0), RR + d * (-1, 1, 1) + V3(0, y, 0), sh=(6 - 50 * max(up, 0), -24, 4))
    for s in 'LR': p.move('foot' + s, x=(-.12 if s == 'L' else .12) * bump(t, .40, .9))


f.clip('spawn', 1.2, fn=brisk(spawn, 1.6 / 1.2), events=dict(land=.32, roar=.71), follow=SW)


def hurt(p, t, u): k = bump(u, -.25, 1); p.rot('chest', -11 * k, 10 * k); p.rot('head', -16 * k + 4, 0, 14 * k); p.rot('jaw', 5 + 24 * k); p.rot('lidR', 50 * k); p.squash('body', 1 - .06 * k); paws(p, REST + V3(-.05, .12, -.10) * k, RR + V3(.05, .22, -.10) * k)                                    # noqa: E302,E704


f.clip('hurt', .3, fn=hurt, follow=SW[:2])


def stun(p, t, u): p.rot('hips', 5 * wave(u, 1), 0, 6 * wave(u, 1, .25)); p.rot('chest', 6 + 5 * wave(u, 1, .1), 0, 7 * wave(u, 1, .35)); p.rot('head', 14 + 9 * wave(u, 1, .2), 0, 18 * wave(u, 1, .45)); p.rot('jaw', 22); p.rot('eyeR', 26 * wave(u, 2), 26 * wave(u, 2, .25)); p.rot('lidR', 14); p.rot('pot', 5 * wave(u, 1), 0, 8 * wave(u, 1, .6)); paws(p, REST + V3(.10 + .06 * wave(u, 1), -.14, .10 * wave(u, 1, .2)), RR + V3(-.10 + .06 * wave(u, 1), -.14, .10 * wave(u, 1, .5)), sh=(16, -30, 22))      # noqa: E302,E704


f.clip('stun', 2., loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                            # bangs the cushion like a drum, then opens his arms: come here
    w = key(t, (0, 0), (.2, 1), (1.0, 1), (1.3, 0)); hit = max(bump(t, .22, .42), bump(t, .48, .68), bump(t, .74, .94)); g = key(t, (.98, 0), (1.2, 1, 'back'), (1.5, 1), (1.8, 0)); a = V3(-.30, 1.35, .72); b = V3(.42 - .40 * hit, 1.42, .92)
    paws(p, REST + (a - REST) * w + V3(-.38, .55, .15) * g, RR + (b - RR) * w + V3(.38, .55, .15) * g, sh=(4 + 10 * hit, -24 + 24 * w, 4)); p.rot('head', 4 - 10 * g + 8 * hit, 0, 14 * g - 5 * w * np.sin(t * 12)); p.rot('jaw', 6 + 20 * hit + 16 * g); p.rot('chest', 5 * hit - 8 * g); p.squash('body', 1 - .05 * hit + .03 * g); p.rot('lidR', 26 * w)


f.clip('taunt', 1.5, fn=brisk(taunt, 1.2), events=[(.27, 'bang'), (.48, 'bang'), (.70, 'bang')], follow=SW)


def die(p, t, u):                                                                                                              # knees go, he sits down, tips over and stays on his back
    k = key(t, (0, 0), (.25, .3), (.55, 1, 'in')); b = key(t, (.80, 0), (1.35, 1, 'in')); w = b * (1 + .05 * bump(t, 1.35, 1.6)); p.move('hips', y=-.42 * k, z=-.10 * k); p.squash('hips', 1 - .16 * bump(t, .5, .85) - .10 * b)
    for s, n in ((-1, 'L'), (1, 'R')): p.move('foot' + n, x=s * .18 * k, z=.45 * k, y=.06 * k); p.rot('foot' + n, -62 * k, s * 14 * k, 0)
    p.rot('spin', -78 * w); p.rot('head', key(t, (0, 4), (.25, -24, 'out'), (.6, 26, 'in'), (1.0, 18), (1.4, -12, 'in'), (1.8, 2)), 0, 16 * b); p.rot('jaw', key(t, (0, 5), (.25, 36, 'out'), (.7, 12), (1.4, 26, 'in'))); p.rot('lidR', 95 * ramp(t, 1.2, 1.5)); p.move('pot', y=.26 * b, z=-.10 * b); p.rot('pot', -30 * b, 0, 26 * b); p.rot('cape', -17 * b); p.rot('cape1', -10 * b)
    A, T = p.world(); i = p.sk.i('chest'); at = lambda q: T[i] + A[i] @ (np.asarray(q, float) - p.sk.head[i]); fl = V3(-1.50, 1.75, -.10); paws(p, at(REST + (fl - REST) * max(b, .25 * bump(t, 0, .5))), at(RR + (fl * (-1, 1, 1) - RR) * max(b, .25 * bump(t, 0, .5)))); p.D[p.sk.i('shield')] = None; p.rot('shield', 0, -24 * (1 - b), 0); p._w = None


f.clip('die', 1.4, fn=brisk(die, 1.9 / 1.4), events=dict(fall=.38, land=.98), follow=SW[1:])

# hug: arms fly open as wide as the hall, then shut
WIDE = V3(-1.42, 2.02, .22); SHUT = V3(-.22, 1.42, 1.62)


def tell_hug(p, t, u): k = key(t, (0, 0), (.18, -.18, 'ease'), (.55, 1, 'back'), (.9, 1)); s = .02 * np.sin(t * 60) * ramp(t, .5, .7); paws(p, REST + (WIDE - REST) * k + V3(0, s, 0), RR + (WIDE * (-1, 1, 1) - RR) * k + V3(0, -s, 0), sh=(6, -24 - 30 * k, 4 + 20 * k), wl=(-30 * k, 0, -30 * k), wr=(-30 * k, 0, 30 * k)); p.move('root', z=-.18 * k); p.rot('chest', -15 * k); p.rot('head', 4 - 6 * k, 0, 16 * k); p.rot('jaw', 5 + 28 * k); p.squash('body', 1 + .06 * k); p.size('armL', 1 + .10 * k); p.size('armR', 1 + .10 * k)      # noqa: E302,E704


def do_hug(p, t, u):
    k = key(t, (0, 1), (.16, 0, 'in')); c = key(t, (0, 0), (.16, 1, 'in'), (.55, 1), (1.0, 0)); o = 1 - k - c; r = lambda a, b, z: a * k + b * c + z * o                                                                                                                                                                       # noqa: E731
    L = r(WIDE, SHUT, REST); R = r(WIDE * (-1, 1, 1), SHUT * (-1, 1, 1) + V3(.0, -.16, .06), RR); z = key(t, (0, -.18), (.16, .62, 'in'), (.55, .56), (1.0, 0)); paws(p, L + V3(0, 0, z * c * .55), R + V3(0, 0, z * c * .55), sh=(6, -24 - 30 * k + 60 * c, 4 + 20 * k), wl=(-30 * k, 40 * c, -30 * k), wr=(-30 * k, -40 * c, 30 * k)); p.move('root', z=z); p.rot('chest', -15 * k + 20 * c); p.rot('head', 4 - 6 * k - 14 * c, 0, 16 * k); p.rot('jaw', 5 + 28 * k + 8 * c); p.squash('body', 1 + .06 * k - .05 * c); p.size('armL', 1 + .10 * k + .16 * c); p.size('armR', 1 + .10 * k + .16 * c); p.rot('lidR', 34 * c)
    for s in 'LR': p.move('foot' + s, z=-(z - (.10 if s == 'L' else -.25) * c) * c * .6)


f.clip('tell_hug', .9, fn=tell_hug, events=dict(open=.40), follow=SW)
f.clip('do_hug', 1., fn=do_hug, events=dict(step=.05, strike=.15), follow=SW)


def squeeze(p, t, u):                                                                                                          # someone is in there: root stands at rest, the arms hold a place 1 m in front
    k = .5 + .5 * wave(u, 1, -.25); a = V3(-.20, 1.42, 1.02 - .12 * k); paws(p, a, a * (-1, 1, 1) + V3(0, -.18, .05), sh=(6, 36, 4), wl=(0, 40, 0), wr=(0, -40, 0)); p.rot('chest', 8 + 6 * k, 0, 5 * wave(u, 1)); p.squash('body', 1 - .05 * k); p.size('chest', 1 + .05 * k); p.rot('head', 16 - 8 * k, 0, 20 * wave(u, 1)); p.rot('jaw', 4 + 10 * k); p.rot('lidR', 60); p.rot('hips', 0, 6 * wave(u, 1), 0)


f.clip('squeeze', .8, loop=True, fn=squeeze, events=[(.4, 'squeeze')], follow=SW)

# slam: the cushion goes up behind the head and comes down flat
HIGH = V3(-.42, 2.62, -.02); DOWN = V3(-.35, .62, 1.18)


def tell_slam(p, t, u): k = key(t, (0, 0), (.15, -.12), (.55, 1, 'back'), (.9, 1)); s = np.sin(t * 58) * ramp(t, .55, .75); paws(p, REST + (HIGH - REST) * k, RR + V3(.05, .30, .45) * k, sh=(6 - 76 * k + 2 * s, -24 * (1 - k), 4 + 3 * s)); p.size('armL', 1 + .12 * k); p.size('shield', 1 + .18 * k); p.rot('chest', -13 * k, 16 * k, -6 * k); p.rot('head', 4 - 6 * k, -8 * k, 8 * k); p.rot('jaw', 5 + 24 * k); p.move('hips', y=.05 * k)                       # noqa: E302,E704


def do_slam(p, t, u):
    k = key(t, (0, 1), (.16, 0, 'in')); c = key(t, (.04, 0), (.16, 1, 'in'), (.60, 1), (1.1, 0)); o = 1 - k - c; b = bump(t, .16, .45); L = HIGH * k + DOWN * c + REST * o; paws(p, L, RR + V3(.05, .30, .45) * k + V3(.12, .25, -.35) * c, sh=(6 - 76 * k + 82 * c, -24 * o, 4 * o)); p.size('armL', 1 + .12 * k + .22 * c); p.size('shield', 1 + .18 * k + (.18 + .25 * b) * c, 1 + .18 * k + (.18 + .25 * b) * c, 1 + .18 * k - .45 * b * c); p.rot('chest', -13 * k + 34 * c, 16 * k + 10 * c, -6 * k); p.rot('head', 4 - 6 * k - 24 * c, -8 * k, 8 * k); p.rot('jaw', 5 + 24 * k + 16 * c); p.move('hips', y=.05 * k - .20 * c, z=.16 * c); p.rot('hips', 10 * c); p.squash('body', 1 - .05 * c)


f.clip('tell_slam', .9, fn=tell_slam, events=dict(step=.1), follow=SW)
f.clip('do_slam', 1.1, fn=do_slam, events=dict(strike=.15, land=.16), follow=SW)


def ball_(p, k):                                                                                                               # tucks everything in
    p.move('hips', y=-.10 * k); p.rot('chest', 26 * k); p.rot('head', 34 * k); p.move('head', y=-.30 * k, z=-.02 * k); p.size('pot', 1 - .1 * k); p.size('cape', 1 - .5 * k, 1 - .55 * k, 1 - .2 * k);
    for s, n in ((-1, 'L'), (1, 'R')): p.move('foot' + n, y=.42 * k, z=.36 * k, x=-s * .10 * k); p.rot('foot' + n, -70 * k)
    A, T = p.world(); i = p.sk.i('chest'); at = lambda q: T[i] + A[i] @ (np.asarray(q, float) - p.sk.head[i]); a = REST + (V3(-.42, 1.18, .62) - REST) * k; paws(p, at(a) if k > 0 else a, at(a * (-1, 1, 1)) if k > 0 else a * (-1, 1, 1)); i = p.sk.i('shield'); p.D[i] = None; p.c[i, :3] = 0; p.rot('shield', 6 * (1 - k), -24 * (1 - k), 4 * (1 - k)); p.move('shield', x=.34 * k, z=-.08 * k); p._w = None


def tell_roll(p, t, u): k = key(t, (0, 0), (.16, -.10), (.50, .85, 'back'), (.9, .85)); g = ramp(t, .45, .85); p.rot('jaw', 5); p.rot('lidR', 30 * max(k, 0)); p.rot('spin', -20 * g + 2.5 * np.sin(t * 50) * g * (1 - ramp(t, .8, .9))); p.move('root', z=-.32 * g); ball_(p, max(k, 0)); p.squash('hips', 1 + .04 * k)                                                     # noqa: E302,E704


def do_roll(p, t, u): k = key(t, (0, .85), (.1, 1), (.95, 1), (1.2, 0, 'back')); p.rot('jaw', 5); p.rot('lidR', 30 * k); p.rot('spin', key(t, (0, -20), (.12, 30, 'in'), (.92, 372, 'lin'), (1.15, 356), (1.4, 360))); p.move('root', z=key(t, (0, -.32), (.2, 0))); ball_(p, max(k, 0)); p.squash('hips', key(t, (0, 1.034), (.1, 1), (.95, 1), (1.05, .86, 'out'), (1.4, 1, 'back')))      # noqa: E302,E704


f.clip('tell_roll', .9, fn=tell_roll, events=dict(step=.35), follow=SW[1:])
f.clip('do_roll', 1.4, fn=do_roll, events=dict(step=.10, strike=.16, land=.95), follow=SW[1:])


def split(p, t, u):                                                                                                            # the laces stretch, the seam runs open from chin to belly, he sags empty
    a = key(t, (.25, 0), (.60, 1, 'back')); b = key(t, (.45, 0), (.85, 1, 'back')); s = key(t, (.95, 0), (1.7, 1, 'ease')); sh = np.sin(t * 52) * bump(t, 0, .5)
    for sg, n in ((-1, 'L'), (1, 'R')): p.move('rip' + n, x=sg * .27 * a, z=.03 * a - .10 * s); p.rot('rip' + n, 0, sg * -34 * a); p.move('lip' + n, x=sg * .30 * b, z=.05 * b - .08 * s); p.rot('lip' + n, 0, sg * -34 * b); p.move('foot' + n, x=sg * .10 * s, z=.16 * s)
    p.rot('chest', key(t, (0, 0), (.25, 12), (.6, -20, 'back'), (1.7, 24)), 2 * sh); p.rot('head', key(t, (0, 4), (.25, 24), (.6, -34, 'back'), (1.0, -26), (1.7, 40)), 0, 3 * sh + 14 * s); p.rot('jaw', key(t, (0, 5), (.6, 40, 'back'), (1.0, 34), (1.7, 16))); p.rot('lidR', key(t, (.3, 0), (.6, -20), (1.1, 0), (1.7, 88))); p.move('hips', y=-.34 * s); p.size('body', 1 + .06 * b - .03 * s, 1 - .22 * s, 1 - .16 * s); p.size('chest', 1 + .02 * a, 1 - .06 * s, 1 - .05 * s)
    w = key(t, (.2, 0), (.6, 1, 'back'), (1.0, .9), (1.7, 0)); paws(p, REST + V3(-.42, .75, -.10) * w + V3(-.05, -.62, .20) * s, RR + V3(.42, .75, -.10) * w + V3(.05, -.62, .20) * s, sh=(6 + 14 * s, -24 - 20 * w, 4 + 10 * s))


f.clip('split', 1.8, fn=split, events=dict(rip=.30, open=.55), follow=SW)

f.hit('body', 'sphere', .80, (0, .14, .02)); f.hit('chest', 'sphere', .64, (0, .16, -.03)); f.hit('head', 'sphere', .62, (0, .36, .06)); f.hit('shield', 'box', (1.24, 1.24, .42), (CU - f.sk.pos('shield')), 'armor'); f.hit('body', 'capsule', (.17, 1.30), (0, .30, .56), 'weak')
f.hit('foreL', 'capsule', (.42, 1.36), (.08, -.10, .05)); f.hit('foreR', 'capsule', (.42, 1.36), (-.08, -.10, .05)); f.hit('spin', 'box', (1.45, .75, 1.05), (0, -.58, .08))
f.point('grab', 'chest', (0, 1.42, 1.02), model=True); f.point('seam', 'chest', (0, 1.50, .55), model=True); f.point('mouth', 'jaw', (0, 2.06, .55), model=True)

if __name__ == '__main__': f.main()
