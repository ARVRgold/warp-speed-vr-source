"""POPPER: a chrome toaster that believes it is a duck. The crumb tray is the bill, the browning dials are the eyes, the levers are the wings, the plug is the tail. Proud of its shine. Hit: rattles, bread jumps, one dial spins."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from foes._f2a import *                                                                                                           # noqa: F401,F403
import numpy as np

f = Foe('popper', 'POPPER', 'Medium rare, fully loaded.', floor=2, size=.8, radius=.32, height=.86, tex=1024, pen=.0042, accent='#ff5a1f', stats=dict(hp=130, speed=2.2), stride=.52, aim='body', aimLimit=(40, 18), outline=.7, pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .30, 0)); f.bone('jaw', 'body', (0, .372, .13)); f.bone('coil', 'body', (0, .56, 0))
TX = (-.112, .112)
for s, S_ in ((-1, 'L'), (1, 'R')):
    f.bone('toast' + S_, 'body', (s * .112, .60, 0)); f.bone('lever' + S_, 'body', (s * .30, .56, .01)); f.bone('leg' + S_, 'body', (s * .13, .30, .0)); f.bone('shin' + S_, 'leg' + S_, (s * .135, .175, -.035)); f.bone('foot' + S_, 'shin' + S_, (s * .14, .040, .0))
f.bone('tail', 'body', (0, .40, -.14)); f.bone('tail1', 'tail', (0, .40, -.24)); f.bone('tail2', 'tail1', (0, .49, -.31)); f.bone('plug', 'tail2', (0, .585, -.32))

# ---- the shell: a rounded loaf of chrome with two slots, bakelite feet band, a hollow for the tray
W, D = .272, .142
S = Sculpt(res=.0068, zone='chrome', bone='body')
S.add(box((0, .475, 0), (W, .175, D), .085)).add(ell((0, .50, 0), (W * 1.03, .165, D * 1.10)), .05).add(box((0, .318, 0), (W * .97, .034, D * .97), .025), .012, 'band')
S.groove(plane((0, 1, 0), .565), .005, .005).groove(plane((0, 1, 0), .583), .005, .005)
for x in TX: S.cut(box((x, .66, 0), (.096, .115, .036), .012), .010, 'slot')
S.cut(box((0, .392, .17), (.150, .022, .10), .012), .008, 'maw')                                                                  # where the tray comes out
for s in (-1, 1): S.cut(box((s * .30, .505, .0), (.05, .085, .011), .004), .004, 'slit')
f.sculpt('shell', S, tris=2050, weights='body', maxedge=.12, dens=1.1)

# ---- the bill: upper lip of the tray and the tray itself, copper, a bit bent
S = Sculpt(res=.0056, zone='bill', bone='body')
S.add(cone((0, .442, .10), (0, .428, .19), .052, .024)).add(ell((0, .424, .165), (.128, .021, .085), (-4, 0, 0)), .03).add(ell((0, .432, .232), (.168, .0165, .064), (-13, 0, 0)), .03).pair(ell((-.135, .440, .215), (.045, .016, .062), (-10, 0, 26)), .02)
S.pair(ell((-.026, .462, .178), (.010, .012, .017), (0, -18, 0)), .004, 'maw', op=1)
f.sculpt('billU', S, tris=520, weights='body', dens=1.15)
S = Sculpt(res=.0056, zone='bill', bone='jaw')
S.add(ell((0, .378, .150), (.122, .020, .085))).add(ell((0, .384, .208), (.146, .018, .058), (-10, 0, 0)), .02).cut(ell((0, .404, .165), (.118, .022, .088), (-6, 0, 0)), .004, 'crumbs')
f.sculpt('tray', S, tris=420, weights='jaw', dens=1.15)
f.add('teeth', teeth([(-.140, .418, .170), (-.110, .412, .245), (0, .410, .270), (.110, .412, .245), (.140, .418, .170)], 8, [.032, .024, .020, .024, .032], (0, -1, .05), .0130, jitter=.2, k=4, sharp=False, shrink=0, flat=.6), 'crust', 'body', line=.7, contact=.6)

# ---- dials for eyes, a chrome lid each
for s, r, nm in ((-1, .086, 'eyeL'), (1, .070, 'eyeR')):
    c = (s * .118, .538 + (s < 0) * .006, .148); dg = (-4, 7 * s, 0)
    f.eye(nm, c, r, 'body', deg=dg, flat=.55, white='#fff2d2', iris='#ff6a1f', pupil=.30, irisr=.50, lid='#b9c4cc', lidopen=26 if s < 0 else 14, lidtilt=-16 * -s, both=False, n=12, dens=1.35, glow=.25)
    M = rot(dg); f.add('ring' + nm[-1], ring((0, 0, 0), r * 1.13, .0135, 16, 6, (90, 0, 0)).at(np.array(c) + M @ (0, 0, -.004), R=M), 'knob', 'body', line=.8, contact=.8)
clean_eyes(f); fat_lids(f, 1.05)

# ---- bread: two slices with a bite out of one; levers with tomato knobs; the plug
def slice_(bite):
    q = [(-.075, -.115), (-.083, -.02), (-.080, .055), (-.098, .085), (-.090, .118), (-.055, .135), (0, .128), (.055, .135), (.090, .118), (.098, .085), (.080, .055), (.083, -.02), (.075, -.115)]
    if bite: q = q[:9] + [(.066, .108), (.062, .086), (.044, .080), (.052, .060), (.078, .052)] + q[10:]
    return q


for (s, S_), x, bt, dg in zip(((-1, 'L'), (1, 'R')), TX, (False, True), ((-3, 0, 5), (2, 0, -7))):
    f.add('toast' + S_, plate(slice_(bt), .042, .010).at((x, .680, 0), dg), 'toast', 'toast' + S_, line=.9, dens=1.2)
f.add('leverL', merge(pipe([(-.262, .56, .0), (-.315, .562, .0)], [.011, .012], 6, 2), rounded((.022, .050, .046), .008, at=(-.318, .562, 0)).zoned('knob'), globe((-.352, .575, 0), (.036, .040, .036), 10, 7).zoned('red')), 'knob', 'leverL', line=.9)
f.mirror('leverL')
f.add('cord', pipe([(0, .40, -.13), (0, .395, -.20), (0, .43, -.285), (0, .52, -.325), (0, .59, -.32)], .0135, 6, 13, cap='flat'), 'cord', Chain(['tail', 'tail1', 'tail2'], (0, .60, -.32)), line=.8, wobble=.4)
f.add('plug', merge(turned([(0, .575), (.018, .575), (.030, .60), (.036, .625), (.036, .660), (.028, .672), (0, .672)], 9).at((0, 0, -.32)), *[rounded((.010, .058, .016), .003, at=(s * .017, .698, -.32)).zoned('steel') for s in (-1, 1)]), 'red', 'plug', line=.9)

# ---- duck legs with webbed feet
f.add('thighL', pipe([(-.125, .325, 0), (-.130, .25, -.012), (-.135, .175, -.035)], [.052, .034, .021], 7, 5), 'legs', lambda V: dict(legL=ss(.165, .20, V[:, 1]), shinL=1 - ss(.165, .20, V[:, 1])), line=.8, contact=0)
f.add('shinL', pipe([(-.135, .185, -.035), (-.138, .10, -.014), (-.14, .038, .0)], [.022, .017, .019], 7, 6), 'legs', lambda V: dict(shinL=ss(.040, .075, V[:, 1]), footL=1 - ss(.040, .075, V[:, 1])), line=.8, contact=0)
S = Sculpt(res=.0058, zone='legs', bone='footL')
for a in (-34, 0, 34): t_ = np.radians(a); S.add(cone((-.14, .030, -.012), (-.14 + np.sin(t_) * .150, .017, np.cos(t_) * .150 - .008), .020, .0165), .012)
S.add(extrude((-.14, .013, -.005), [(0, .02), (-.070, -.105), (-.040, -.115), (0, -.145), (.040, -.115), (.070, -.105)], .0085, .006, (-90, 0, 0)), .010, 'web').add(cone((-.14, .026, -.01), (-.14, .016, -.062), .015, .011), .012).keep(plane((0, -1, 0), 0), .003)
f.sculpt('footL', S, tris=300, weights='footL')
f.mirror('thighL', 'shinL', 'footL')
f.add('coils', same([pipe([(x - .075, .50, z), (x - .04, .515, z), (x, .50, z), (x + .04, .515, z), (x + .075, .50, z)], .006, 4, 7, cap='flat') for x in TX for z in (-.026, .026)]), 'hot', 'coil', line=.4, contact=0)

# ---- colors
f.coat('chrome', '#bfe3e6', shade='#2f7f8c', hi='#ffffff', dots=.9, solid=.7, light=0, shine=.5, scuff=0, grime=0); f.coat('band', '#20343f', shade='#0f1a26', shine=.4, light=.3, grime=.1); f.coat('slot', '#ff6a1f', shade='#c42a16', glow=.85, light=0, ao=.2, scuff=0, grime=0, crease=0); f.coat('slit', '#1c2a35', light=0); f.coat('maw', '#3a0c18', light=0)
f.coat('bill', '#ff9a1f', shade='#b8400f', hi='#ffe08a', shine=.35, light=.8, scuff=.2, grime=0); f.coat('crumbs', '#a34a14', shade='#5a1d10', light=0, dots=.9); f.coat('crust', '#fff0c8', shade='#c98a4a', light=.2, grime=0)
f.coat('knob', '#20343f', shade='#0c1620', shine=.6, grime=0); f.coat('red', '#f0301c', shade='#8a0f22', shine=.7, light=.8, grime=0, scuff=0); f.coat('toast', '#f3bd62', shade='#a5571a', light=.25, grime=0, scuff=0); f.coat('cord', '#20343f', shade='#0c1620', shine=.3); f.coat('steel', '#d8dde4', shade='#5a6078', shine=.8); f.coat('legs', '#ff9a1f', shade='#b8400f', shine=.2, grime=.2, scuff=0); f.coat('web', '#ffb84a', shade='#c4551a', grime=.2, scuff=0); f.coat('hot', '#ff8a2a', shade='#ff5a1f', glow=1, light=0, ao=0)
for z in ('lidL', 'lidR'): f.coat(z, '#9fd2d6', shade='#2f7f8c', shine=.5, light=.6, ao=.3, crease=0, scuff=0, grime=0)


@f.under
def metal(t):
    """Chrome as a print shop draws it: sky above, a dark wavy horizon, warm floor below."""
    c = t.at('chrome', 'lidL', 'lidR'); n = t.N; e = n[:, 1] + .10 * np.sin(t.P[:, 0] * 22 + t.P[:, 1] * 9) + .05 * (t.noise(9, 2, 2) - .5); face = ss(.55, .75, np.abs(n[:, 2])) * t.at('chrome')
    k = t.P[:, 1] + .010 * np.sin(t.P[:, 0] * 34 + 1) + .016 * np.sin(t.P[:, 0] * 13); t.fill(c * ss(.72, .74, e), '#f4ffff'); t.fill(c * ss(.02, -.02, e) * (1 - face), '#5fa9b2'); t.fill(c * ss(-.40, -.44, e), '#ffb27a')
    t.fill(face * t.edge(k - .435), '#7fc3ca'); t.fill(face * t.line(k - .437, .006), '#2f7f8c'); t.fill(face * t.edge(k - .395), '#ffc79a')
    b = t.at('toastL') + t.at('toastR')
    for S_, x, dg in (('L', TX[0], (-3, 0, 5)), ('R', TX[1], (2, 0, -7))):
        m = t.at('toast' + S_); q = (t.P - (x, .680, 0)) @ rot(dg); d = np.maximum(np.abs(q[:, 0]) - .066 - .012 * (q[:, 1] > .06), np.abs(q[:, 1] - .006) - .108 + .02 * np.abs(q[:, 0] / .08) ** 2); f1 = m * (np.abs(q[:, 2]) > .012); t.fill(m, '#c4702a'); t.fill(f1 * t.edge(d), '#ffd98c'); t.fill(f1 * t.edge(d) * ss(.52, .56, t.noise(22, 3, 4 + (S_ == 'R'))), '#f0a63f'); t.fill(f1 * t.edge(d + .02) * ss(.67, .70, t.noise(17, 3, 9)), '#c4702a')
        for j in range(3): t.fill(f1 * t.edge(d) * t.line(q[:, 1] - .058 + j * .052 + .004 * np.sin(q[:, 0] * 40), .0065), '#8a3a14')
    _ = b


@f.over
def print_(t):
    sockets(t, 'chrome')
    for z, r, cx, op in (('eyeL', .086, -1, 0), ('eyeR', .070, 1, 0)):                                                          # tick marks of the dial
        e = next(q for q in t.foe.eyes if q[0] == z); L = (t.P - e[1]) @ e[2]; a = np.arctan2(L[:, 1], L[:, 0]); d = np.hypot(L[:, 0], L[:, 1]) / r; m = t.at(z) * (L[:, 2] > 0); w = np.abs(np.mod(a / TAU * 16, 1) - .5) * TAU / 16 * d * r; t.fill(m * t.edge(w - .0028) * (d > .72) * (d < .90), '#c43a1a')
    # glare: two hard slanted windows on the front, a star on the corner
    for x0, w in ((.185, .012), (.215, .005)): t.stroke([(x0 + .022, .628, .13), (x0, .56, .155), (x0 - .010, .47, .15)], w, '#ffffff', taper=(.15, .3), wob=.05, on='chrome', depth=6)
    t.stroke([(-.236, .600, .10), (-.252, .555, .10), (-.256, .49, .10)], .008, '#ffffff', taper=(.2, .5), on='chrome', depth=6)
    for s in (-1, 1): t.stroke([(s * .10, .640, -.10), (s * .20, .622, -.10), (s * .25, .57, -.09)], .007, '#ffffff', on='chrome', depth=6)
    t.stroke([(-.12, .455, .225), (-.06, .452, .252), (.02, .449, .262)], .0055, '#fff0c0', on='bill', depth=5)
    t.spots(34, (.004, .010), '#ffd98c', on='crumbs', seed=3); t.spots(22, (.003, .007), '#4a1a10', on='crumbs', seed=5)

    def flame(cv):                                                                                                                # a hot-rod flame on the back, where nobody asked for it
        cv.shape([(-46, -20, 1), (-40, 6), (-30, -4), (-24, 22), (-12, 2), (-2, 34), (8, 4), (20, 24), (26, -2), (38, 10), (46, -20, 1)], '#ff5a1f', 2.2, tone='#a5141c', depth=.4); cv.shape([(-34, -20, 1), (-24, 0), (-14, -10), (-2, 14), (8, -10), (20, 2), (32, -20, 1)], '#ffc22a', 1.2)
    t.decal((0, .455, -.15), (0, .05, -1), .40, flame, on='chrome')
    for s in (-1, 1): t.stroke([(s * .14 + np.sin(q) * .02, .115 + .012 * j, -.018 + np.cos(q) * .02) for j in range(1) for q in np.linspace(-1.2, 1.2, 5)], .003, '#8a2f0c', on='legs')


# ---- moves
SW = [(['tail', 'tail1', 'tail2'], 2.6, .30, .7), (['toastL', 'toastR'], 4.5, .2, .5), ('plug', 3, .3)]
REST = 'jaw rx8'


def idle(p, t, u):
    p.squash('body', 1 + .035 * wave(u)).rot('body', 2 * wave(u, 1, .2), 5 * wave(u, 1, .1), 3 * wave(u, 1, .35)).rot('jaw', 8 + 5 * wave(u, 1, 0)); p.move('toastL', y=.008 * wave(u, 1, .3)); p.move('toastR', y=.008 * wave(u, 1, .55)); p.rot('leverL', 0, 0, -6 * wave(u, 1, .2)); p.rot('leverR', 0, 0, 6 * wave(u, 1, .2)); p.rot('tail', 0, 16 * wave(u, 2)); p.rot('lidL', 56 * bump(u, .60, .70)).rot('lidR', 56 * bump(u, .62, .72)); legs(p)


def legs(p, zl=0., yl=0., zr=0., yr=0., pl=0., pr=0.):
    """Feet stay on the floor whatever the body does."""
    for s, S_, z, y, a in ((-1, 'L', zl, yl, pl), (1, 'R', zr, yr, pr)):
        p.c[p.sk.i('foot' + S_), 0] += a; p.ik('leg' + S_, 'shin' + S_, 'foot' + S_, (s * .14, .040 + y, z), (0, 0, -1))
    return p


f.clip('idle', 1.6, loop=True, fn=idle, follow=SW)


def waddle(p, t, u):
    q = []
    for ph in (0., .5): z, y, on = stride(u, .52, .10, .56, ph); q += [z, y, 0 if on else 26 * np.sin(y / .10 * 1.4)]
    s = np.cos(TAU * (u - .28)); p.move('root', x=-.030 * s, y=.022 * abs(np.sin(TAU * (u - .28))) - .02); p.rot('body', 6, -9 * wave(u), 13 * s); p.squash('body', 1 - .05 * np.cos(2 * TAU * (u - .05))); p.rot('jaw', 6 + 7 * wave(u, 2)); p.rot('leverL', 0, 0, -22 - 22 * wave(u, 2)).rot('leverR', 0, 0, 22 + 22 * wave(u, 2)); p.rot('tail', 0, 26 * s)
    p.move('toastL', y=.018 * wave(u, 2)); p.move('toastR', y=.018 * wave(u, 2, .4)); rx = p.c[p.sk.i('root'), 3]; ry = p.c[p.sk.i('root'), 4]
    for (s_, S_), k in zip(((-1, 'L'), (1, 'R')), (0, 3)): p.c[p.sk.i('foot' + S_), 0] += q[k + 2]; p.ik('leg' + S_, 'shin' + S_, 'foot' + S_, (s_ * .14, .040 + q[k + 1], q[k]), (0, 0, -1))
    _ = rx, ry


f.clip('move', .42, loop=True, fn=waddle, events=[(.02, 'step'), (.23, 'step')], follow=SW)
stand = lambda p, t, u: legs(p)                                                                                                   # noqa: E731
NOBREAD = 'toast* y-.17'
DOWN = 'body y-.205 sx1.10 sy.80 sz1.14 rx-4; toast* y-.165; lever* y-.095 rz-20; jaw rx-3; lid* rx26; coil y.02'
f.clip('spawn', 1.1, keys={0: 'root y1.4; body q1.1 rx-14; toast* y-.16; lever* rz50; jaw rx22', .30: ('root y0; body q1.1; toast* y-.16; lever* rz50; jaw rx22', 'in'), .40: (DOWN, 'out'), .58: DOWN, .68: ('root y.10; body q1.16; toast* y.16; lever* y.03 rz34; jaw rx26; lid* rx-16', 'snap'), .82: ('body y-.05 q.92; toast* y-.02; jaw rx8', 'in'), 1.1: (REST, 'back')}, fn=stand, events=dict(land=.30, open=.66), follow=SW)
f.clip('hurt', .25, keys={0: REST, .08: ('body rx-18 rz6 z-.05 q.90; jaw rx30; toast* y.07 rz-10; lever* rz34; eyeL rz90; lidL rx-20; lidR rx50', 'out'), .25: REST}, fn=stand, follow=SW[:1])
f.clip('stun', 1.5, loop=True, fn=lambda p, t, u: legs(p.add('jaw rx20; lidL rx-10; lidR rx30; body y-.03').rot('body', 8 * wave(u), 0, 11 * wave(u, 1, .25)).rot('eyeL', 0, 0, 360 * u).rot('eyeR', 0, 0, -360 * u).rot('leverL', 0, 0, 24 + 10 * wave(u, 2)).rot('leverR', 0, 0, -24 - 10 * wave(u, 2, .3)).rot('toastL', 0, 0, 14 * wave(u, 1, .1)).rot('toastR', 0, 0, 14 * wave(u, 1, .4))), follow=SW)
f.clip('taunt', 1.2, keys={0: REST, .18: ('body y-.07 q.9 rx6; jaw rx-3; lever* rz-20', 'ease'), .34: ('body y.02 q1.1 rx-16; jaw rx30; lever* rz62; toast* y.05', 'back'), .90: 'body y.02 q1.08 rx-16; jaw rx24; lever* rz58; toast* y.04', 1.2: REST}, fn=lambda p, t, u: legs(p.rot('jaw', 14 * np.sin(t * 34) * bump(u, .25, .80)).rot('leverL', 0, 0, -26 * np.sin(t * 40) * bump(u, .25, .8)).rot('leverR', 0, 0, 26 * np.sin(t * 40) * bump(u, .25, .8)).rot('body', 0, 16 * np.sin(t * 9) * bump(u, .2, .85))), follow=SW)


def fall(p, t, u):
    legs(p) if t < .30 else p.add('leg* rx-70; shin* rx30; foot* rx50', ramp(t, .30, .50)).rot('legL', 20 * np.sin(t * 26) * ramp(t, .5, .6) * ramp(t, 1.2, .8)).rot('legR', -20 * np.sin(t * 26) * ramp(t, .5, .6) * ramp(t, 1.2, .8))


f.clip('die', 1.3, keys={0: REST, .14: ('body y.03 q1.1 rx-10; jaw rx34; toast* y.10; lever* rz50; lid* rx-20', 'out'), .30: ('body y-.05 rx-30 q.95; jaw rx30; toast* y.02; lever* rz20', 'ease'), .56: ('body y-.13 z-.06 rx-88; jaw rx26; toastL y.24 rz30 z-.05; toastR y.20 rz-20 z-.05; lever* rz-30; lid* rx40; tail ry60 rx-10', 'in'), .68: ('body y-.09 z-.08 rx-84; jaw rx10; toastL y.30 rz40 z-.04; toastR y.25 rz-30 z-.03; lever* rz-20; lid* rx60; tail ry80 rx-10; tail2 rx-50', 'out'), .84: ('body y-.13 z-.09 rx-90; jaw rx20; toastL y.29 rz44 z-.11; toastR y.24 rz-34 z-.11; lever* rz-30; lid* rx80; tail ry85 rx-10; tail1 ry20; tail2 rx-60', 'in'), 1.3: 'body y-.13 z-.09 rx-90; jaw rx14; toastL y.29 rz44 z-.11; toastR y.24 rz-34 z-.11; lever* rz-30; lid* rx92; tail ry85 rx-10; tail1 ry20; tail2 rx-60'}, fn=fall, events=dict(land=.56))


def heat(p, t, a, b): k = ramp(t, a, b); p.rot('body', 0, 0, 2.6 * np.sin(t * 62) * k).size('body', 1 + .02 * np.sin(t * 50) * k, 1, 1 + .02 * np.sin(t * 50) * k); return legs(p)


HOLD = 'body y-.170 sx1.30 sy.74 sz1.20 rx-6; toast* y-.165; lever* y-.090 rz-34; jaw rx-4; lidL rx-14; lidR rx-14; eye* s1.18'
f.clip('tell_pop', .75, keys={0: REST, .16: ('body y.06 q1.16 rx-8; toast* y.05; lever* y.05 rz64; jaw rx24; lid* rx-14', 'back'), .26: 'body y.05 q1.14 rx-8; toast* y.05; lever* y.05 rz64; jaw rx24; lid* rx-14', .38: (HOLD, 'in'), .48: ('body y-.185 sx1.36 sy.68 sz1.24 rx-6; toast* y-.165; lever* y-.095 rz-40; jaw rx-4; lidL rx-14; lidR rx-14; eye* s1.22', 'out'), .75: HOLD}, fn=lambda p, t, u: heat(p, t * 1., .40, .50) if t < .68 else legs(p), events=[(.37, 'shut')], follow=[(['tail', 'tail1', 'tail2'], 4.5, .55, .5)])
KICK = 'body y.06 sx.90 sy1.22 sz.92 rx-14 rz%d; toastL %s; toastR %s; lever* y.03 rz50; jaw rx30; lid* rx-10'
f.clip('do_pop', 1.25, keys={0: HOLD, .08: (KICK % (7, 'y.34 rx-10 s1.', 'y-.165'), 'snap'), .12: (KICK % (6, 'y.50 s.01', 'y-.165'), 'lin'), .24: ('body y-.12 sx1.18 sy.82 sz1.14; toastL y-.165 s.01; toastR y-.165; lever* y-.08 rz-30; jaw rx-2; eye* s1.1', 'in'), .34: (KICK % (-7, 'y-.165 s.01', 'y.34 rx-10 s1.'), 'snap'), .38: (KICK % (-6, 'y-.165 s.01', 'y.50 s.01'), 'lin'), .55: ('body y-.05 q.94 rx4; toastL y-.165 s.01; toastR y-.165 s.01; jaw rx14; lid* rx20', 'ease'), .85: ('body y-.02 rx6; toastL y-.165 s1.; toastR y-.165 s1.; jaw rx10; lid* rx30; lever* rz-10', 'ease'), .98: ('body y.02 q1.08; toast* y.06; jaw rx18; lever* rz30', 'back'), 1.25: (REST, 'ease')}, fn=stand, events=[(.08, 'fire'), (.34, 'fire'), (.92, 'open')], follow=[(['tail', 'tail1', 'tail2'], 4., .45, .6)])
DOWN = 'body y-.215 sx1.10 sy.74 sz1.12 rx8; toast* y-.165; lever* y-.09 rz-30; jaw rx-4; lid* rx56; tail rx40'; PEEK = 'body y-.205 sx1.08 sy.78 sz1.10 rx2; toast* y-.165; lever* y-.09 rz-30; jaw rx-4; lid%s rx0; lid%s rx44; tail rx40'


def shuffle(p, t, u):
    """In the shell it keeps walking: small quick steps under a chrome box. The code holds the last picture, so it stays down until it is let go."""
    k = ramp(t, .16, .26) * ramp(t, 1.8, 1.7); p.rot('body', 0, 0, 3 * k * np.sin(t * TAU * 4)); look_ = bump(t, .5, .95) - bump(t, 1.1, 1.55); p.rot('eyeL', 0, 26 * look_).rot('eyeR', 0, 26 * look_); st = [(.03 * k * np.cos(t * TAU * 4 + a), .035 * k * max(0, -np.sin(t * TAU * 4 + a))) for a in (0, np.pi)]; return legs(p, *st[0], *st[1])


f.clip('duck', 1.8, keys={0: REST, .10: ('body y-.215 sx1.12 sy.72 sz1.14 rx8; toast* y-.165; lever* y-.09 rz-30; jaw rx-4; lid* rx60; tail rx40', 'snap'), .45: (DOWN, 'ease'), .55: PEEK % ('L', 'R'), .90: PEEK % ('L', 'R'), 1.0: (DOWN, 'ease'), 1.12: PEEK % ('R', 'L'), 1.5: PEEK % ('R', 'L'), 1.62: (DOWN, 'ease'), 1.8: DOWN}, fn=shuffle, events=[(.08, 'shut')], follow=SW[:1])

f.hit('body', 'box', (.62, .44, .38), (0, .17, .01)); f.hit('jaw', 'box', (.32, .10, .20), (0, .02, .06)); f.hit('coil', 'box', (.44, .30, .16), (0, .13, 0), 'weak'); f.hit('legL', 'capsule', (.08, .30), (0, -.13, 0)); f.hit('legR', 'capsule', (.08, .30), (0, -.13, 0)); f.hit('tail1', 'sphere', .15, (0, .10, -.05))
f.hit('footL', 'sphere', .10, (0, 0, .05)); f.hit('footR', 'sphere', .10, (0, 0, .05))
f.point('slots', 'body', (0, .66, 0), model=True); f.point('slotL', 'body', (TX[0], .66, 0), model=True); f.point('slotR', 'body', (TX[1], .66, 0), model=True); f.point('mouth', 'jaw', (0, .39, .22), model=True)

if __name__ == '__main__': f.main()
