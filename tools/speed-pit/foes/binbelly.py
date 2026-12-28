"""BIN BELLY: a trash bag that ate too much. Shiny crumpled plastic, torn mouth with bottle caps, tin cans for feet."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
import numpy as np

f = Foe('binbelly', 'BIN BELLY', 'Eats everything. Keeps nothing down.', floor=1, size=1.3, radius=.48, height=1.35, tex=1024, pen=.0062, accent='#ffc21f', stats=dict(hp=90, speed=1.15), stride=.70, aim='top', aimLimit=(40, 20), outline=1., pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('belly', 'root', (0, .30, 0)); f.bone('top', 'belly', (0, .78, 0)); f.bone('jaw', 'belly', (0, .60, .16)); f.bone('tongue', 'jaw', (.03, .56, .30)); f.bone('tongue1', 'tongue', (.05, .50, .47))
f.bone('knot', 'top', (0, 1.10, -.02)); f.bone('earL', 'knot', (-.05, 1.16, -.02)); f.bone('earR', 'knot', (.05, 1.16, -.02)); f.bone('loopL', 'knot', (-.09, 1.12, -.02)); f.bone('loopL1', 'loopL', (-.34, 1.02, -.02)); f.bone('loopR', 'knot', (.09, 1.12, -.02)); f.bone('loopR1', 'loopR', (.34, 1.02, -.02))
f.bone('footL', 'root', (-.21, .12, .03)); f.bone('footR', 'root', (.21, .12, .03))

# ---- the bag: a sagging blob, pulled together at the knot, crumpled
C = np.array([0, 1.12, -.02])


def crumple(P):
    d = P - C; a = np.arctan2(d[:, 0], d[:, 2]); r = np.linalg.norm(d, axis=1); w = a * 11 + 1.6 * np.sin(a * 3 + 1); star = np.sin(w) * .020 * ss(.62, .22, r) * ss(.03, .12, r); n = noise(P * (1, .7, 1), 5.2, 1, 4); m = noise(P * (1.2, .8, 1), 9, 1, 8); return star + .034 * (np.abs(n - .5) * 2 - .28) * ss(.25, .5, r) + .012 * (np.abs(m - .5) * 2 - .3)


S = Sculpt(res=.013, zone='bag')
S.add(ell((0, .62, 0), (.47, .42, .42))).add(ell((0, .44, .02), (.51, .30, .45)), .16).add(cone((0, .92, -.01), (0, 1.08, -.02), .22, .085), .16).cut(box((0, -.86, 0), (1, 1, 1)), .06)
JAG = [(-.39, .15), (-.29, .14), (-.25, .10), (-.14, .165), (-.08, .115), (.02, .17), (.09, .12), (.18, .16), (.23, .10), (.40, .16), (.31, .03), (.34, -.04), (.23, -.07), (.19, -.14), (.10, -.10), (.02, -.17), (-.06, -.10), (-.15, -.15), (-.21, -.07), (-.33, -.06), (-.29, .03)]
S.disp(crumple); S.cut(extrude((0, .62, .40), [(x, y * 1.05) for x, y in JAG], .26, .01), .012, 'mouth')


def bag(V):
    x, y, z = V.T; t = ss(.45, .95, y); lip = np.interp(np.abs(x), [0, .33], [.61, .63]); j = ss(.06, .30, z) * ss(lip + .015, lip - .03, y) * ss(.24, .46, y) * ss(.46, .30, np.abs(x)); k = ss(1.00, 1.09, y); return dict(jaw=j, belly=(1 - j) * (1 - t), top=(1 - j) * t * (1 - k), knot=(1 - j) * t * k)


f.sculpt('body', S, tris=2700, weights=bag, wobble=lambda V: .25 * ss(.3, .5, np.hypot(V[:, 0], V[:, 2])), maxedge=.16)
ear = lambda s: [pipe([(s * .02, 1.08, -.02), (s * .07, 1.17, -.02), (s * .17, 1.27, -.03), (s * .22, 1.31, -.02)], [.040, .055, .085, .050], 8, 7, flat=[.9, .5, .28, .25], up=(s, .4, 0), shape=lambda a: 1 + .16 * np.sin(a * 4))]                                     # noqa: E731
f.add('earL', ear(-1), 'bag', Chain(['knot', 'earL'], (-.22, 1.31, -.02)), wobble=.7); f.mirror('earL')
f.add('tie', ring((0, 1.085, -.02), .088, .030, 14, 6, (8, 0, 5)), 'string', 'knot')
f.add('loopL', pipe([(-.05, 1.105, .02), (-.16, 1.16, .03), (-.33, 1.06, .02), (-.38, .90, .03), (-.29, .86, .05), (-.20, .96, .06), (-.08, 1.10, .05)], .017, 6, 17), 'string', Chain(['loopL', 'loopL1'], (-.36, .86, 0)), wobble=1., line=.8); f.mirror('loopL')

# ---- bottle caps for teeth
CAP = lambda r: turned([(0, -.012), (r * .98, -.014), (r * 1.06, -.008), (r * .90, .010), (r * .70, .016), (0, .016)], 14, shape=lambda a, y: 1 + .055 * np.sin(a * 7) * (y < 0), edge=70)          # noqa: E731
up = [(-.275, .765, .068), (-.150, .775, .070), (-.010, .790, .080), (.130, .775, .068), (.262, .760, .066)]; dn = [(-.235, .520, .058), (-.110, .482, .070), (.060, .476, .064), (.195, .505, .068)]
ZC = ['capA', 'capB', 'capC']; rng = np.random.default_rng(4)
for nm, row, b, s in (('capU', up, 'belly', 1), ('capD', dn, 'jaw', -1)):
    q = []
    for x, y, r in row: p, n = S.ray((x * 1.6, y + s * .045, 1.), (-x * .6, 0, -1)); q.append(CAP(r).at(deg=(0, rng.uniform(0, 50), 0)).at(p + n * .004 - np.array([0, s * .070, .012]), R=look(n + np.array([0, .10 * s, 0]) + rng.normal(0, .08, 3))))
    for k in range(3): f.add(nm + 'ABC'[k], same(q[k::3]), ZC[(k + (s < 0)) % 3], b, line=.8, contact=.8)
f.add('tongue', pipe([(.02, .57, .14), (.03, .58, .30), (.05, .555, .46), (.07, .46, .53), (.08, .36, .525)], [.075, .095, .095, .085, .05], 8, 9, flat=.32, up=(1, 0, 0)), 'tongue', Chain(['jaw', 'tongue', 'tongue1'], (.08, .36, .52)), wobble=.5)

# ---- eyes looking out of two holes, tin cans as shoes
f.eye('eyeL', (-.155, .895, .300), .128, 'top', deg=(-4, -10, 0), iris='#ffc21f', pupil=.30, irisr=.62, lid='#3a3152', lidopen=26, lidtilt=-24, veins=7, both=False, glow=.25)
f.eye('eyeR', (.150, .900, .305), .098, 'top', deg=(-4, 12, 0), iris='#ffc21f', pupil=.26, irisr=.62, lid='#3a3152', lidopen=20, lidtilt=24, veins=5, both=False, glow=.25)
can = turned([(0, .002), (.088, .002), (.108, 0), (.112, .012), (.103, .022), (.103, .060), (.107, .068), (.103, .076), (.103, .110), (.107, .118), (.103, .126), (.103, .160), (.112, .170), (.106, .182), (.088, .178), (.086, .150), (0, .150)], 14, zones=['tin'] * 5 + ['label'] * 6 + ['tin'] * 4 + ['dark'], shape=lambda a, y: 1 - .10 * np.clip(np.cos(a - .6), .55, 1) * (.03 < y < .15))
f.add('canL', can.at((-.21, 0, .03), (0, 25, 0)), 'tin', 'footL', line=.9); f.mirror('canL')
f.add('legL', pipe([(-.17, .36, 0), (-.20, .24, .02), (-.21, .15, .03)], [.12, .082, .075], 9, 5, shape=lambda a: 1 + .08 * np.sin(a * 5)), 'bag', lambda V: dict(belly=ss(.18, .32, V[:, 1]), footL=1 - ss(.18, .32, V[:, 1]))); f.mirror('legL')

# ---- colors
BAG = '#2c2440'
f.coat('bag', BAG, shade='#130d20', hi='#8c80c4', rim=None, shine=.12, dots=.7, solid=.6, light=0, scuff=0, grime=.2, crease=.8); f.coat('lid', BAG, shade='#130d20', shine=.6); f.coat('lidL', BAG, shine=.12, scuff=0, light=0); f.coat('lidR', BAG, shine=.12, scuff=0, light=0)
f.coat('mouth', '#8c1540', shade='#3a0720', light=0, dots=1.); f.coat('tongue', '#b4d334', shade='#5c7d14', shine=.7, light=.8); f.coat('string', '#ff3f8e', shade='#9c1560', light=.5)
f.coat('capA', '#e8481c', shine=.7, scuff=.7); f.coat('capB', '#ffc21f', shade='#b3560f', shine=.7, scuff=.7); f.coat('capC', '#f4e6c4', shade='#a88a76', shine=.7, scuff=.7); f.coat('tin', '#b9b6ae', shade='#5d5668', shine=.8, scuff=.8, grime=.9); f.coat('label', '#6f8a2a', shade='#34460f', scuff=.8, grime=.8); f.coat('dark', '#1a1420')


@f.over
def print_(t):
    # plastic: hard streaks where folds face the light, a cool bounce from the other side
    b = t.at('bag', 'lidL', 'lidR'); n = t.N; H = np.array([.30, .80, .52]); H /= np.linalg.norm(H); s = n @ H + .05 * (t.noise(14, 2, 3) - .5); op = b * ss(.35, .6, t.occ); t.dots(op, np.clip((s - .72) * 2.2, 0, .55), '#6a5fa8'); t.fill(op * ss(.945, .955, s), '#8f86cf'); t.fill(op * ss(.978, .984, s), '#f1ecff')
    B = np.array([-.80, -.50, .05]); B /= np.linalg.norm(B); q = np.maximum(n @ B, n @ (B * (-1, 1, 1))) + .06 * (t.noise(9, 2, 6) - .5); t.dots(op, np.clip((q - .84) * 5, 0, .7), '#ff2f86'); t.fill(op * ss(.965, .97, q), '#ff2f86')
    B = np.array([-.86, .30, .25]); B /= np.linalg.norm(B); q = np.maximum(n @ B, n @ (B * (-1, 1, 1))); t.dots(op, np.clip((q - .90) * 5, 0, .45), '#5f8fd6')
    # gaffer tape on the side of the belly, with a star nobody asked for
    def tape(cv):
        for a in (38, -34):
            with cv.at((0, 0), 1, a): cv.shape([(-46, -9, 1), (-41, -4, 1), (-46, 1, 1), (-42, 5, 1), (-46, 10, 1), (46, 9, 1), (42, 4, 1), (46, -1, 1), (41, -5, 1), (46, -10, 1)], '#ffc21f', 2.2, tone='#c2641a', depth=.4, smooth=False); cv.brush([(-34, 4), (30, 5)], .9, '#fff0b8'); cv.brush([(-30, -5), (24, -4)], .8, '#8a4a12')
    t.decal((-.40, .50, .26), (-.86, 0, .52), .30, tape, on='bag'); t.decal((.36, .72, -.30), (.62, .25, -.74), .26, tape, on='bag', up=(.3, 1, 0))
    for p in t.foe.uniq:                                                                                                        # caps: ring and a stamped sign
        if not p.name.startswith('cap'): continue
        c = p.V.mean(0); k = np.argmax(np.linalg.norm(p.V - c, axis=1)); u, w, vt = np.linalg.svd(p.V - c); nn = vt[2] * np.sign(vt[2] @ np.array([0, 0, 1.])); r = np.linalg.norm(p.V[k] - c)

        def sign(cv, z=p.zone):
            [cv.brush([(37 * np.cos(q), 37 * np.sin(q)), (50 * np.cos(q), 50 * np.sin(q))], [1.2, 2.6], taper=(.2, 0), smooth=False) for q in np.arange(18) / 18 * TAU]; cv.put(cv.mask(ellipse((0, 0), 34))); cv.put(cv.mask(ellipse((0, 0), 31.5)), dict(capA='#ffd9a0', capB='#2a2233', capC='#ff3f8e')[z])
            col = dict(capA='#e8481c', capB='#ffc21f', capC='#fff3d6')[z]
            if z == 'capA': cv.put(cv.mask(star((0, 0), 11, 27, 5, deg=90, jitter=0)), col)
            elif z == 'capB': cv.brush([(-16, -16), (16, 16)], 6, col, taper=(0, 0)); cv.brush([(-16, 16), (16, -16)], 6, col, taper=(0, 0))
            else: cv.put(cv.mask(path([(-6, 26, 1), (12, 26, 1), (3, 5, 1), (15, 5, 1), (-8, -27, 1), (-2, -3, 1), (-14, -3, 1)], True)), col)
        t.decal(c, nn, r * 2.05, sign, on=p.name, depth=r * .6)
    for a in range(9): t.stroke([(np.sin(q) * .104 - .21, .092 + .02 * np.sin(q * 3 + a), np.cos(q) * .104 + .03) for q in np.linspace(a * .7, a * .7 + .45, 5)], .003, '#f4e6c4', on='label')
    t.stroke([(.03, .585, .20), (.045, .575, .42), (.065, .47, .545), (.075, .40, .55)], .006, '#4d6b10', on='tongue')


# ---- moves
SW = [(['loopL', 'loopL1', 'loopR', 'loopR1'], 2.4, .35, .8), (['earL', 'earR'], 3.2, .25), (['tongue', 'tongue1'], 2.6, .3)]
f.clip('idle', 2., loop=True, fn=lambda p, t, u: p.squash('belly', 1 + .045 * wave(u, 1)).rot('top', 3 * wave(u, 1, .15), 0, 3 * wave(u, 1, .4)).rot('knot', 0, 0, 7 * wave(u, 1, .55)).rot('jaw', 4 + 5 * wave(u, 1, .2)).rot('lidL', 55 * bump(u, .70, .80)).rot('lidR', 55 * bump(u, .72, .82)).rot('eyeL', 0, 9 * wave(u, 1), 0).rot('eyeR', 0, 9 * wave(u, 1), 0), follow=SW)


def waddle(p, t, u):
    for b, ph in (('footL', 0.), ('footR', .5)): z, y, on = stride(u, .70, .13, .56, ph); p.move(b, z=z, y=y); p.rot(b, 0 if on else -18 * np.sin(y / .13 * 1.5))
    s = np.cos(TAU * (u - .28)); p.move('belly', x=-.055 * s, y=.035 * abs(np.sin(TAU * (u - .28))) - .01); p.rot('belly', 5, -7 * wave(u, 1), 11 * s); p.squash('belly', 1 - .07 * np.cos(2 * TAU * (u - .05))); p.rot('top', 2, 6 * wave(u, 1, .1), -7 * np.cos(TAU * (u - .38))); p.rot('jaw', 6 + 6 * wave(u, 2)); p.rot('knot', 0, 0, -10 * np.cos(TAU * (u - .45)))


f.clip('move', .6, loop=True, fn=waddle, events=[(.01, 'step'), (.31, 'step')], follow=SW)
f.clip('spawn', 1.15, keys={0: 'root y1.7 q1.25; foot* y.18 s.05; jaw rx-14; lid* rx95; top rx10', .30: ('root y0 q1.3; foot* y.18 s.05; jaw rx-14; lid* rx95', 'in'), .42: ('root q.45; foot* y.18 s.05; jaw rx-14; lid* rx95', 'out'), .62: ('root y.16 q1.2; foot* s1.; jaw rx20; lid* rx-22', 'back'), .80: ('root q.88; jaw rx14; lid* rx-22', 'in'), 1.15: ('jaw rx4', 'ease')}, events=dict(land=.30, open=.55), follow=SW)
f.clip('hurt', .25, keys={0: 'jaw rx4', .08: ('belly rx-14 q.84 z-.08; top rx-14; jaw rx26; lid* rx50', 'out'), .25: 'jaw rx4'}, follow=SW[:2])
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: p.add('jaw rx20; lidL rx34; lidR rx4').rot('belly', 9 * wave(u, 1), 0, 11 * wave(u, 1, .25)).rot('top', 9 * wave(u, 1, .9), 0, 11 * wave(u, 1, .15)).rot('eyeL', 30 * wave(u, 2), 30 * wave(u, 2, .25)).rot('eyeR', 30 * wave(u, 2, .5), 30 * wave(u, 2, .75)).rot('knot', 14 * wave(u, 1, .8), 0, 18 * wave(u, 1, .05)), follow=SW)
f.clip('taunt', 1.3, keys={0: 'jaw rx4', .2: ('belly q.88; top rx-10; jaw rx30; lid* rx30', 'ease'), .35: ('belly q1.12 y.05; top rx-18; jaw rx6; lid* rx30', 'out'), .5: ('belly q.86; top rx-14; jaw rx32; lid* rx30', 'in'), .65: ('belly q1.12 y.05; top rx-18; jaw rx6; lid* rx30', 'out'), .8: ('belly q.86; top rx-14; jaw rx32; lid* rx30', 'in'), 1.: ('belly q1.06; top rx-6; jaw rx2', 'ease'), 1.3: 'jaw rx4'}, follow=SW)
f.clip('die', 1.3, keys={0: 'jaw rx4', .15: ('belly q.86; jaw rx-16; lid* rx10', 'ease'), .72: ('belly s1.42 y.06; top s1.05 rx-6; jaw rx-18; lid* rx-40; eye* s1.25', 'in'), .80: ('belly s1.55 y.08; top s1.08; jaw rx-10; lid* rx-45; eye* s1.4', 'lin'), .86: ('belly sx1.75 sy.16 sz1.75 y-.24; top s.8; jaw rx10; lid* rx90; eye* s.6', 'out'), 1.3: 'belly sx1.65 sy.10 sz1.65 y-.27; top s.7; jaw rx10; lid* rx90; eye* s.6'}, fn=lambda p, t, u: p.rot('belly', 0, 0, 5 * np.sin(t * 70) * (t < .8) * ramp(t, .2, .75)), events=dict(open=.82), follow=SW)
FULL = 'root z-.10; belly s1.24 rx-14; top rx-16 s1.08; jaw rx-15; lid* rx40; knot rx-10'
f.clip('tell_lob', .75, keys={0: 'jaw rx4', .15: ('belly rx8 q.92; jaw rx24', 'ease'), .55: (FULL, 'back'), .75: FULL}, fn=lambda p, t, u: p.rot('top', 0, 0, 4 * np.sin(t * 55) * ramp(u, .6, .8) * ramp(u, 1., .88)).squash('belly', 1 + .02 * np.sin(t * 60) * ramp(u, .6, .8) * ramp(u, 1., .88)), follow=SW)
COUGH = 'root z.10; belly s1.%02d rx20 y.02; top rx-34; jaw rx44; lid* rx-20'
f.clip('do_lob', 1.15, keys={0: FULL, .10: (COUGH % 6, 'snap'), .24: ('belly s1.14 rx-6; top rx-14; jaw rx-8; lid* rx40', 'ease'), .36: (COUGH % 2, 'snap'), .50: ('belly s1.08 rx-6; top rx-14; jaw rx-8; lid* rx40', 'ease'), .62: ('root z.10; belly s.95 rx24 y.02; top rx-34; jaw rx48; lid* rx-20', 'snap'), .85: ('belly q.94; jaw rx10; top rx6', 'ease'), 1.15: 'jaw rx4'}, events=[(.08, 'fire'), (.34, 'fire'), (.60, 'fire')], follow=SW)
SUCK = 'root z-.30; belly rx-24 sx.86 sy1.12 sz.80; top s1.22 rx-8; jaw rx-14; lid* rx45'
f.clip('tell_belly', .6, keys={0: 'jaw rx4', .4: (SUCK, 'back'), .6: SUCK}, fn=lambda p, t, u: p.rot('belly', 0, 0, 4 * np.sin(t * 50) * ramp(u, .6, .8) * ramp(u, 1., .88)), follow=SW)
f.clip('do_belly', .75, keys={0: SUCK, .12: ('root z.75 y.10; belly rx-20 sx1.25 sy.98 sz1.42; top rx-26 s.9; jaw rx20; lid* rx-15; footL z-.2; footR z-.2', 'snap'), .24: ('root z.70; belly rx-14 s1.12; top rx-20; jaw rx30', 'ease'), .5: ('root z.25 q.92; belly rx8; jaw rx10', 'ease'), .75: 'jaw rx4'}, events=dict(strike=.12, land=.24), follow=SW)

f.hit('belly', 'sphere', .50, (0, .28, .02)); f.hit('top', 'sphere', .30, (0, .10, .05)); f.hit('knot', 'sphere', .22, (0, .06, 0), 'weak'); f.hit('footL', 'sphere', .15); f.hit('footR', 'sphere', .15)
f.point('mouth', 'jaw', (0, .62, .46), model=True)

if __name__ == '__main__': f.main()
