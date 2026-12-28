"""The arms of CORDON BLEUGH, one builder for all four (cb_arm_a cleaver, _b whisk, _c rolling pin, _d torch). Not a foe by itself. An arm in a rolled-up chef's sleeve comes out of a puddle of soup; the seventh joint is sore and has a plaster on it: the best cook in the world cuts himself all the time."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f2b import *                                                                                                                # noqa: F401,F403

N = 12; Y = np.array([0, .50, .98, 1.44, 1.88, 2.30, 2.70, 3.08, 3.45, 3.80, 4.13, 4.44]); YE = 4.72; A = ['a%d' % i for i in range(N)]
R_ = lambda y: np.interp(y, [0, .5, 1.5, 3.0, 4.0, 4.72], [.36, .345, .305, .235, .170, .115])                                   # noqa: E731  half width of the arm
ARC = np.linspace(0, 1, N); H = V3(0, 4.72, 0)                                                                                    # H = the middle of the grip
TEAL, NAVY = '#18bdb4', '#173a86'


def bend(p, lean, side=0., yaw=0., stretch=1., roll=0.):
    """lean: twelve angles from the vertical (forward +), side the same to its right, yaw turns the whole arm, roll turns the tool in the grip."""
    lean = np.broadcast_to(np.asarray(lean, float), N); side = np.broadcast_to(np.asarray(side, float), N)
    for i in range(N): p.rot(A[i], lean[i] - (lean[i - 1] if i else 0), 0, -(side[i] - (side[i - 1] if i else 0)))
    p.rot('swing', 0, yaw, 0); p.rot('tool', 0, roll, 0)
    if stretch != 1: p.size('swing', stretch ** -.35, stretch, stretch ** -.35)
    return p


# ---------------------------------------------------------------------------------------------------- tools, all in the grip at H
def cleaver(f):
    X = (0, -90, 0); C = H + (0, .42, 0)
    f.add('blade', plate([(-.20, .0), (.22, -.04), (.66, -.10), (.70, .40), (.70, .92), (.60, 1.04), (-.22, 1.02), (-.27, .92), (-.26, .30)], .062, .014).at(C, X), 'steel', 'tool', line=.9, contact=.5); f.add('bolster', rounded((.13, .20, .30), .03).at(C + (0, -.02, -.02)), 'brass', 'tool', line=.8, contact=.5)
    f.add('haft', merge(rounded((.13, .66, .20), .055, None, tuple(H + (0, .06, 0))), rounded((.15, .14, .24), .06, None, tuple(H + (0, -.27, .01)))), 'wood', 'tool', line=.9, contact=.6); f.add('rivets', merge(*[globe(H + (s * .066, y, 0), (.018, .034, .034), 8, 5) for s in (-1, 1) for y in (.28, .08, -.12)]), 'brass', 'tool', line=.6)


def whisk(f):
    b = H + (0, .40, 0); W = []; n = 6; k_ = 1.32; bb = H + k_ * V3(0, .40, 0)
    for i in range(n):
        a = i / n * np.pi; d = V3(np.sin(a), 0, np.cos(a)); u = np.linspace(0, 1, 13); r = .43 * np.sin(np.pi * u) ** .75 * np.sign(1) * np.where(u < .5, 1, 1); h = 1.02 * np.sin(np.pi * u) ** .62; s = np.cos(np.pi * u); W.append(pipe([tuple(b + d * (.07 * s[k] + .40 * np.sin(np.pi * u[k]) ** .9 * s[k] * 1.25) + (0, h[k], 0)) for k in range(13)], .024, 5, 20, cap='flat')); _ = r
    f.add('wires', merge(*W), 'steel', 'tool', line=.8, contact=.4); f.add('haft', merge(turned([(0, -.26), (.05, -.26), (.085, -.20), (.075, -.10), (.075, .20), (.095, .30), (.125, .40), (.115, .47), (.0, .47)], 12).at(H)), 'copper', 'tool', line=.9, contact=.6); f.add('loop', ring(H + (0, .43, 0), .118, .020, 14, 5), 'brass', 'tool', line=.8)
    Q = Sculpt(res=.022, zone='cream', bone='tool'); rng = np.random.default_rng(4); Q.add(ell(tuple(bb + k_ * V3(0, .60, 0)), (.33, .35, .33)))
    for k in range(9): a = k * 2.4; Q.add(ball(tuple(bb + k_ * V3(np.sin(a) * .20, .48 + .05 * (k % 6), np.cos(a) * .20)), rng.uniform(.12, .18)), .06)
    Q.add(cone(tuple(bb + k_ * V3(.05, .85, .0)), tuple(bb + k_ * V3(.16, 1.14, .03)), .13, .03), .08); f.sculpt('cream', Q, tris=760, weights='tool', wobble=.5, contact=.4)


def pin(f):
    c = H + (0, .10, .02); T = lambda pr, x: turned(pr, 16).at(c + (x, 0, 0), R=look((1, 0, 0)))                                  # noqa: E731
    f.add('roll', T([(0, -.68), (.20, -.68), (.255, -.63), (.262, -.50), (.262, .50), (.255, .63), (.20, .68), (0, .68)], 0), 'wood', 'tool', line=.9, contact=.6)
    f.add('grips', merge(*[turned([(0, 0), (.06, 0), (.06, .05), (.105, .10), (.115, .20), (.085, .30), (.10, .36), (.06, .41), (0, .42)], 12).at(c + (s * .67, 0, 0), R=look((s, 0, 0))) for s in (-1, 1)]), 'copper', 'tool', line=.9, contact=.5)
    Q = Sculpt(res=.02, zone='dough', bone='tool'); g = lambda a, x: tuple(c + (x, np.cos(a) * .275, np.sin(a) * .275))           # noqa: E731
    for k, (x, a0, a1) in enumerate(((.36, -.5, 2.3), (.47, -.3, 1.8), (.27, .0, 2.7))): Q.add(tube([g(a, x + .03 * np.sin(a * 3 + k)) for a in np.linspace(a0, a1, 9)], [.05] * 9, 14), .05)
    Q.add(cone(g(2.5, .30), tuple(V3(*g(2.7, .30)) + (0, -.24, .03)), .055, .030), .05).add(ball(tuple(V3(*g(2.7, .30)) + (0, -.27, .03)), .055), .03); f.sculpt('dough', Q, tris=760, weights='tool', wobble=.4, contact=.5)


def torch(f):
    f.add('can', turned([(0, -.34), (.15, -.34), (.20, -.28), (.205, -.05), (.205, .22), (.17, .36), (.10, .42), (.10, .48), (0, .48)], 16).at(H), 'paint', 'tool', line=.9, contact=.6)
    f.add('head', merge(turned([(0, .46), (.145, .46), (.155, .50), (.155, .62), (.10, .68), (.075, .70), (.075, .96), (.12, .98), (.135, 1.16), (.105, 1.17), (.095, 1.05), (0, 1.05)], 14).at(H), turned([(0, 0), (.055, 0), (.065, .03), (.10, .05), (.10, .12), (0, .13)], 10).at(H + (0, .56, -.14), R=look((0, 0, -1)))), 'brass', 'tool', line=.9, contact=.5); f.add('lever', pipe([H + (0, .64, .12), H + (0, .60, .27), H + (0, .40, .33), H + (0, .18, .33)], .028, 6, 8), 'steel', 'tool', line=.8, contact=.3)
    fl = lambda pr, n, z, sc: turned(pr, n, shape=lambda a, y: 1 + .16 * np.sin(a * 3 + y * 9) * (y > .1)).at(H + (0, 1.06, 0)).zoned(z)                                                       # noqa: E731
    f.add('fire', fl([(0, 0), (.10, 0), (.20, .18), (.205, .36), (.145, .58), (.07, .78), (0, .92)], 12, 'fire', 1), 'fire', 'flame', line=.5, contact=0, glow=.6, wobble=lambda V: 1. * ss(6.0, 6.9, V[:, 1])); f.add('core', merge(*[horn(H + (np.sin(a) * .10, 1.16, np.cos(a) * .10), H + (np.sin(a) * .25, 1.16 + h, np.cos(a) * .25), .065, (.03, .04, 0), 6, 4) for a, h in ((.4, .34), (1.7, .42), (2.9, .30), (4.1, .44), (5.3, .36))]), 'core', 'flame', line=.4, contact=0, glow=.6, wobble=.7)


def fork(f, c, R): f.add('extra', merge(turned([(0, -.55), (.045, -.55), (.055, -.42), (.035, -.10), (.030, .16), (0, .18)], 9), plate([(-.13, .30), (-.05, .15), (.05, .15), (.13, .30), (.13, .62), (.10, .66), (.075, .62), (.07, .36), (.03, .36), (.025, .62), (0, .66), (-.025, .62), (-.03, .36), (-.07, .36), (-.075, .62), (-.10, .66), (-.13, .62)], .045, .010)).at(c, R=R), 'steel', 'extra', line=.8, contact=.5)            # noqa: E302,E704


def ladle(f, c, R): f.add('extra', merge(pipe([(0, -.52, 0), (0, -.1, 0), (0, .24, 0), (0, .36, .01)], [.038, .030, .028, .034], 7, 8), ring((0, -.58, 0), .055, .018, 10, 5, (90, 0, 0)), turned([(0, -.13), (.09, -.115), (.155, -.05), (.175, .04), (.155, .04), (.12, -.03), (0, -.07)], 14).at((0, .42, .14), (18, 0, 0))).at(c, R=R), 'copper', 'extra', line=.8, contact=.5)                                                      # noqa: E302,E704


def pan(f, c, R): f.add('extra', merge(pipe([(0, -.56, 0), (0, -.2, 0), (0, .16, .02)], [.050, .040, .034], 7, 6), turned([(0, -.05), (.20, -.05), (.27, .04), (.25, .045), (.19, -.015), (0, -.015)], 18).at((0, .40, .06), (90, 0, 0))).at(c, R=R), 'steel', 'extra', line=.8, contact=.5)                               # noqa: E302,E704


def mill(f, c, R): f.add('extra', merge(turned([(0, -.50), (.13, -.50), (.14, -.44), (.09, -.30), (.075, -.12), (.10, .02), (.12, .12), (.08, .20), (.11, .30), (.12, .40), (.08, .50), (.035, .53), (.045, .60), (0, .63)], 13)).at(c, R=R), 'wood', 'extra', line=.8, contact=.5)                                               # noqa: E302,E704


KIT = dict(a=(cleaver, fork, 'He cuts corners. You are standing in one.'), b=(whisk, ladle, 'Stiff peaks. Yours, mostly.'), c=(pin, pan, 'Rolled thin, served cold.'), d=(torch, mill, 'Creme brulee is a threat.'))


class Bigger:
    """Passes meshes on to the foe, enlarged by k around the grip."""
    def __init__(self, f, k): self.f, self.k = f, k                                                                               # noqa: E301

    def add(self, name, m, *a, **kw): self.f.add(name, m.at(tuple(H * (1 - self.k)), scale=self.k), *a, **kw)

    def sculpt(self, *a, **kw): self.f.sculpt(*a, **kw)


def make(id, kind):
    tool, extra, card = KIT[kind]; K = dict(a=1.18, b=1.32, c=1.05, d=1.25)[kind]; HK = lambda *q: tuple(H + K * V3(*q)); f = Foe(id, 'SOUS ARM', card, floor=2, size=6.0, radius=.6, height=6.0, tex=2048, pen=.016, accent='#ff5a2a', stats=dict(hp=360, speed=1.0), stride=0, outline=1.6, pitch=7)
    f.bone('root', None, (0, 0, 0)); f.bone('puddle', 'root', (0, .02, 0)); f.bone('swing', 'root', (0, 0, 0))
    for i in range(N): f.bone(A[i], A[i - 1] if i else 'swing', (0, Y[i], 0))
    f.bone('tool', 'a11', H); f.bone('flame', 'tool', H + (0, 1.06 * K, 0)); f.bone('extra', 'a3', (.26, 1.72, -.18)); f.bone('drip', 'a5', (0, 2.50, -.26))

    # ---- arm: a tube with two rows of suckers in front, a swollen joint at a7
    S = Sculpt(res=.024, zone='skin', bone='a0'); ys = np.linspace(.9, YE + .02, 30); S.add(tube([(0, y, 0) for y in ys], [float(R_(y)) for y in ys], 34)); S.add(ell((0, Y[7] + .08, -.01), (.315, .235, .325)), .10, 'sore', 'a7'); y = 1.62; k = 0
    S.add(tube([(0, y_, -R_(y_) * .93) for y_ in np.linspace(1.1, 4.5, 16)], [.20 * float(R_(y_)) for y_ in np.linspace(1.1, 4.5, 16)], 26), .08)
    while y < 4.36:
        for s in (-1, 1):
            r = max(R_(y) * .41, .082) * (1 if s < 0 else .92); a = np.radians(25 * s); c = V3(np.sin(a), 0, np.cos(a)); yy = y + .09 * s * R_(y) / .3; q = c * R_(yy)
            if abs(yy - Y[7] - .08) < .30: continue
            S.add(cone(tuple(q * .82 + (0, yy, 0)), tuple(q * 1.09 + (0, yy, 0)), r, r * .87), .018, 'sucker').cut(ball(tuple(q * 1.12 + c * r * .92 + (0, yy, 0)), r * .80), .012, 'cupz')
        y += .13 + .70 * R_(y); k += 1
    f.sculpt('arm', S, tris=5000, weights=lambda V: {A[i]: w for i, w in enumerate(Chain(A, (0, YE, 0), .95)(f.sk, V, None)[:, [f.sk.i(b) for b in A]].T)}, wobble=.12, contact=.5, line=.9, maxedge=.20)
    if kind != 'c': g = [(np.sin(a) * r, y, np.cos(a) * r) for a, r, y in zip(np.linspace(np.pi, np.pi + 2.5 * TAU / 2 + 1.9, 15), [.0, .10, *[.31 if kind == 'd' else .20] * 12, .33 if kind == 'd' else .22], np.linspace(4.60, 5.04, 15))]
    else: c0 = H + (0, .10, .02); g = [(x, *(c0[1:] + r * V3(np.cos(a), np.sin(a)))) for a, r, x in zip(np.linspace(np.pi, np.pi + 1.55 * TAU, 17), [.12, .24, *[.315] * 14, .33], np.linspace(.0, -.40, 17))]
    f.add('grip', pipe(g, list(np.linspace(.118, .030, len(g))), 8, 26, cap='flat'), 'skin', 'tool', line=.9, contact=.6)

    # ---- sleeve, puddle, strap with the small tool
    S = Sculpt(res=.028, zone='cloth', bone='a0'); S.add(tube([(0, y, 0) for y in (-.02, .25, .55, .85, 1.10)], [.50, .47, .44, .42, .40], 16)); S.add(torus((0, 1.12, 0), .385, .085, (4, 0, 3), .75), .02, 'cuff').add(torus((0, 1.25, 0), .375, .080, (-3, 0, -4), .75), .02, 'cuff'); S.cut(box((0, -.5, 0), (1, .5, 1)), .002)
    S.disp(lambda P: .022 * np.sin(P[:, 1] * 17 + 2.2 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 2)) * ss(1.0, .75, P[:, 1])); f.sculpt('sleeve', S, tris=1700, weights=lambda V: {A[i]: w for i, w in enumerate(Chain(A[:3], (0, 1.5, 0), .95)(f.sk, V, None)[:, [f.sk.i(b) for b in A[:3]]].T)}, contact=.6, maxedge=.22)
    f.add('buttons', merge(*[globe((-np.cos(a) * r, y, np.sin(a) * r), (.035, .055, .055), 9, 6, (0, np.degrees(a), 0)) for a, r, y in ((.75, .475, .32), (.75, .455, .58), (.75, .435, .84))]), 'brass', lambda V: {'a0': (V[:, 1] < .70) * 1., 'a1': (V[:, 1] >= .70) * 1.}, line=.8)
    Q = Sculpt(res=.03, zone='soup', bone='puddle'); rng = np.random.default_rng(ord(kind)); Q.add(ell((0, .0, 0), (.74, .085, .74)))
    for k in range(13): a = k / 13 * TAU + rng.uniform(-.15, .15); r = rng.uniform(.55, .82); Q.add(ell((np.sin(a) * r, .0, np.cos(a) * r), (rng.uniform(.13, .26), rng.uniform(.06, .10), rng.uniform(.13, .26))), .06)
    for k in range(6): a = rng.uniform(0, TAU); r = rng.uniform(.58, .76); Q.add(ball((np.sin(a) * r, .06, np.cos(a) * r), rng.uniform(.05, .10)), .012, 'bubble')
    Q.cut(box((0, -.5, 0), (2, .5, 2)), .002); f.sculpt('puddle', Q, tris=850, weights='puddle', wobble=.5, contact=.5)
    f.add('veg', merge(turned([(0, -.03), (.11, -.03), (.12, 0), (.11, .03), (0, .03)], 12).at((.62, .11, .30), (18, 0, 12)).zoned('carrot'), turned([(0, -.03), (.09, -.03), (.10, 0), (.09, .03), (0, .03)], 12).at((-.50, .10, .52), (-14, 0, 10)).zoned('carrot'), *[globe(q, .052, 8, 6).zoned('pea') for q in ((-.70, .10, .12), (-.62, .11, .22), (.30, .11, .72), (.42, .10, -.62))]), 'carrot', 'puddle', line=.8, contact=.5)
    f.add('strap', ring((0, 1.76, 0), .298, .036, 20, 5, sq=.45), 'leather', 'a3', line=.8, contact=.6); f.add('buckle', merge(*[pipe([(x0, y0, .335), (x1, y1, .335)], .020, 5, 2) for x0, y0, x1, y1 in ((-.08, 1.69, .08, 1.69), (.08, 1.69, .08, 1.83), (.08, 1.83, -.08, 1.83), (-.08, 1.83, -.08, 1.69))]).at((0, 0, 0), (0, -62, 0)), 'brass', 'a3', line=.7)
    extra(f, V3(.300, 1.80, -.205), rot((0, 124, 0)) @ rot((-5, 0, 14))); tool(Bigger(f, K))

    # ---- paint
    f.coat('skin', TEAL, shade=NAVY, hi='#d8fff0', rim='#7a6af0', shine=.24, dots=.9, scuff=0, grime=0, ao=.6); f.coat('sucker', '#ffc4a8', shade='#c0406a', hi='#ffffff', shine=.3, line=.6, scuff=0, grime=0, ao=.5); f.coat('cupz', '#e0506a', shade='#7a1c50', light=.3, scuff=0, grime=0, ao=.6); f.coat('sore', '#ff6a3a', shade='#c02850', hi='#ffe0a0', glow=.35, shine=.3, scuff=0, grime=0, ao=.4)
    f.coat('cloth', '#fbf7ee', shade='#8a96d0', hi='#ffffff', rim='#ffc89a', shine=.05, scuff=0, grime=.35, ao=.9); f.coat('cuff', '#fffaf0', shade='#8a96d0', hi='#ffffff', rim='#ffc89a', shine=.05, scuff=0, grime=0, ao=.8); f.coat('soup', '#ff9a2a', shade='#d0481a', hi='#fff0a0', glow=.25, shine=.5, scuff=0, grime=0, ao=.4); f.coat('bubble', '#ffc65a', shade='#e06a1a', hi='#ffffff', glow=.25, shine=.7, scuff=0, grime=0, ao=.3)
    f.coat('carrot', '#ff7a1a', shade='#b83a1a', hi='#ffd890', scuff=0, grime=0); f.coat('pea', '#8ee03a', shade='#2a8a3a', hi='#f0ffb0', shine=.4, scuff=0, grime=0); f.coat('leather', '#8a3a5a', shade='#4a1a40', hi='#e08aa0', scuff=.3, grime=0); f.coat('steel', '#c4d4e2', shade='#46548a', hi='#ffffff', rim='#ffb070', shine=.5, scuff=.35, grime=0, ao=.7); f.coat('brass', '#ffc93a', shade='#b0601e', hi='#fff6c0', shine=.6, scuff=.2, grime=0)
    f.coat('wood', '#e89a4a', shade='#8f3f2c', hi='#ffe0a0', shine=.2, scuff=.2, grime=0); f.coat('copper', '#f0824a', shade='#8a2f3a', hi='#ffe0c0', rim='#ffd060', shine=.55, scuff=.2, grime=0); f.coat('cream', '#fff0a8', shade='#e0a040', hi='#ffffff', shine=.3, scuff=0, grime=0, ao=.5); f.coat('dough', '#ffe9c0', shade='#d0985a', hi='#ffffff', shine=.2, scuff=0, grime=0, ao=.5); f.coat('paint', '#e8364a', shade='#7a1440', hi='#ffd0d0', rim='#ffb060', shine=.45, scuff=.3, grime=0)
    f.coat('fire', '#ffb020', shade='#ff6a1a', hi='#fff6b0', glow=1., line=.4, scuff=0, grime=0, ao=0, crease=0, dots=.3); f.coat('core', '#6ad8ff', shade='#3a7aff', hi='#ffffff', glow=1., line=.4, scuff=0, grime=0, ao=0, crease=0, dots=.3)

    @f.under
    def pattern(t):
        x, y, z = t.P.T; k = t.at('skin') * t.at('arm'); n = t.noise(2.6, 2, 4); R = R_(y); t.fill(k * ss(.02, -.06, z + .06 * np.sin(y * 5)), '#1590b0'); t.fill(k * ss(.61, .63, n) * (z < .1), '#1a6cb0'); t.fill(k * t.edge(np.abs(x) - R * .74) * (z > 0), '#ffb8a0'); s = t.at('sore'); t.fill(s * ss(.55, .58, t.noise(6, 2, 7)), '#ff8a4a')
        if kind == 'a':
            b = t.at('blade'); v = (y - H[1]) / K; z = z / K; q = z - .02 * np.sin(v * 30); t.fill(b * t.edge(.52 - q), '#eef8ff'); t.fill(b * ss(.0, .02, .05 - np.hypot(z + .10, v - 1.28) * 1.), '#1c1440'); t.fill(b * t.bands(y * .9 + z * .5, .34, .22), '#dcecf6')
        if kind in 'cd': w = t.at('wood'); t.fill(w * t.bands((z if kind == 'd' else y) + .10 * t.noise(3, 2, 5) + .15 * t.noise(1.1, 2, 2), .062, .34), '#d07e38')
        if kind == 'a': w = t.at('wood'); t.fill(w * t.bands(z + .10 * t.noise(3, 2, 5), .05, .34), '#cc7a36')
        if kind == 'd':
            c = t.at('can'); v = (y - H[1]) / K; t.fill(c * t.edge(np.abs(v - .02) - .15), '#fff2d0'); t.fill(c * t.edge(np.abs(np.abs(v - .02) - .19) - .015), '#ffc93a'); e = t.at('fire'); h = v - 1.06; t.fill(e * t.edge(h - .44 + .10 * np.sin(np.arctan2(x, z) * 4)), '#ffe45a'); t.fill(e * t.edge(h - .24 + .07 * np.sin(np.arctan2(x, z) * 4 + 1)), '#fffbe0')

    def plaster(cv):                                                                                                              # two crossed plasters
        for d in (1, -1):
            with cv.at((0, 0), 1., 38 * d): cv.shape([(-46, -12), (-49, 0), (-46, 12), (46, 12), (49, 0), (46, -12)], '#ffe0b8', 3.2); [cv.put(cv.mask(ellipse((x, y), 1.8, 1.8)), '#c87a5a') for x in (-38, -30, 30, 38) for y in (-5, 5)]
        cv.shape([(-13, -11), (-13, 11), (13, 11), (13, -11)], '#fff6e4', 2.4, smooth=False)

    def flame(cv): cv.shape([(0, -40), (-26, -22), (-24, 6), (-8, 2), (-10, 34), (12, 12), (16, 22), (28, -8), (22, -30)], '#ff6a1a', 3.); cv.shape([(0, -34), (-12, -20), (-4, -4), (2, 6), (12, -14), (10, -30)], '#ffd23a', 0)  # noqa: E302,E704

    @f.over
    def drawings(t):
        for sd, c1, c2 in ((5, '#12265e', '#7ef0e0'), (11, '#12265e', '#18a0c8')): t.spots(26, .062, c1, on='arm', seed=sd); t.spots(26, .030, c2, on='arm', seed=sd)
        for a in (0, 90, -90, 180): t.decal(tuple(rot((0, a, 0)) @ V3(0, 0, .32) + (0, Y[7] + .08, 0)), tuple(rot((0, a, 0)) @ V3(0, 0, 1)), .37, plaster, on='sore', depth=.2, bend=1.6)
        for r, y_, tl in ((.475, 1.115, 4), (.465, 1.25, -3)): t.stroke([(np.sin(b) * r, y_ + .018 * tl / 4 * np.sin(b), np.cos(b) * r) for b in np.linspace(0, TAU, 26)], .013, '#e8364a', on='cuff', depth=4, taper=(0, 0))
        t.stroke([(-.32, .95, .30), (-.335, .55, .32), (-.35, .06, .345)], .008, on='cloth', depth=7); [t.stroke([(s * .30, y_, .36), (s * .12, y_ - .05, .45), (0, y_ - .02, .46)], .008, '#5a68b0', on='cloth', depth=7) for s, y_ in ((1, .30), (-1, .16), (1, .66))]
        t.decal((.30, .42, .36), (.6, 0, 1), .36, lambda cv: splash(cv, '#ff8a2a', '#ffd070', 3, 24), on='cloth', depth=.2); t.spots(26, .020, '#fff0a0', on='soup', seed=2)
        for y_ in np.linspace(1.5, 4.4, 14): t.stroke([(-R_(y_) * .9, y_, -R_(y_) * .45), (-R_(y_) * .55, y_ + .03, -R_(y_) * .85), (0, y_ + .02, -R_(y_) * 1.12)], .009, '#12265e', on='arm', depth=6) if int(y_ * 9) % 3 else None
        if kind == 'a': [t.stroke([HK(s * .05, .55 + .1 * j, .10 + .12 * j), HK(s * .05, .95 + .12 * j, -.04 + .14 * j)], .010, '#ffffff', on='blade', depth=3) for s in (-1, 1) for j in (0, 1)]; [t.decal(HK(s * .04, .98, .24), (s, 0, 0), .42, lambda cv: splash(cv, '#ff8a2a', '#ffd070', 5, 20), on='blade', depth=.1) for s in (-1, 1)]
        if kind == 'd': [t.decal(HK(*(rot((0, a, 0)) @ V3(0, .02, .20))), tuple(rot((0, a, 0)) @ V3(0, 0, 1)), .37, flame, on='paint', depth=.12, bend=.8) for a in (0, 120, 240)]
        if kind == 'c': t.spots(16, .05, '#fff8ec', on='roll', seed=3); t.spots(30, .018, '#fff8ec', on='roll', seed=8)

    # ---------------------------------------------------------------------------------------------------- moves
    ROLL = dict(a=58, b=0, c=0, d=20)[kind]; SW = [(A[6:], 1.5, .30, .5), (['extra'], 3., .25, .5)]; SOFT = [(A[6:], 3.2, .95, .30), (['extra'], 3., .25, .5)]
    REST = np.array([-4, -10, -17, -20, -18, -10, 4, 20, 34, 40, 36, 28.]); UP = np.array([-6, -15, -22, -22, -15, -6, 0, 2, -6, -18, -34, -46.]); FLAT = np.array([22, 60, 100, 110, 101, 94, 91, 90, 90, 90, 89, 88.]); HUMP = np.array([-12, -22, -22, -8, 12, 22, 18, 8, 2, 0, 0, 2.])

    def fire(p, t, a=1.): p.size('flame', 1 + .10 * np.sin(t * TAU * 5), a * (1 + .16 * np.sin(t * TAU * 5 + 1) + .08 * np.sin(t * TAU * 10)), 1 + .10 * np.sin(t * TAU * 5 + 2)); return p                                                    # noqa: E704

    def soup(p, u, n=1): p.size('puddle', 1 + .03 * wave(u, n), 1 + .25 * wave(u, n, .3), 1 + .03 * wave(u, n, .5))                  # noqa: E704

    def sway(p, t, u, w=1.):
        a = np.array([wave(u, 1, -.07 * i) for i in range(N)]); b = np.array([wave(u, 1, .25 - .07 * i) for i in range(N)]); bend(p, REST + 6 * w * a * (.3 + ARC), 13 * w * b * (.2 + ARC), 4 * wave(u), 1, ROLL + 12 * wave(u, 1, .1)); fire(p, t); soup(p, u, 2)
    f.clip('idle', 2.8, loop=True, fn=sway, follow=SW); f.clip('sway', 2.0, loop=True, fn=lambda p, t, u: sway(p, t, u, 1.4), follow=SW); f.clip('move', 1.4, loop=True, fn=lambda p, t, u: sway(p, t, u, 1.2), events=[(.05, 'step')], follow=SW)

    def rise(p, t, u):                                                                                                           # the tool comes out first
        y = key(t, (0, -6.6), (.14, -5.2, 'out'), (.30, -5.1), (.74, .20, 'out'), (.94, 0)); k = key(t, (.34, 0), (.78, 1, 'out')); bend(p, REST * k, 9 * np.sin(t * 15) * (1 - ramp(t, .5, 1.1)) * ARC, 200 * (1 - ramp(t, .1, .8)), 1 + .08 * bump(t, .4, .8), ROLL); p.move('swing', y=y); fire(p, t); q = bump(t, .0, .3) + bump(t, .3, .8); p.size('puddle', 1 + .22 * q, 1 + 1.2 * q, 1 + .22 * q)
    for c in ('rise', 'spawn'): f.clip(c, 1.15, fn=rise, events=[(.05, 'open'), (.36, 'whoosh')], follow=SW, floor=None)

    def hurt(p, t, u): k = hit(u); bend(p, REST - 15 * k * ARC, 14 * k * ARC, 0, 1, ROLL); fire(p, 0)                      # noqa: E704
    f.clip('hurt', .25, fn=hurt)

    def stun(p, t, u):
        w = np.array([wave(u, 1, -.06 * i) for i in range(N)]); v = np.array([wave(u, 1, .25 - .06 * i) for i in range(N)]); bend(p, np.array([0, 4, 10, 20, 36, 58, 84, 110, 130, 142, 148, 150.]) + 5 * w, 12 * v * ARC, 0, 1, ROLL + 30 * wave(u)); fire(p, t, .6); soup(p, u)
    f.clip('stun', 1.8, loop=True, fn=stun, follow=SW)

    def taunt(p, t, u):                                                                                                          # twirls the tool like a baton
        a = key(t, (0, 0), (.25, 1, 'ease'), (1.05, 1), (1.4, 0, 'ease')); bend(p, lerp(REST, [-4, -8, -8, -2, 4, 6, 4, 0, -4, -4, 0, 0], a), 10 * a * ARC, 0, 1, ROLL + key(t, (.10, 0), (1.15, 1080, 'ease'))); fire(p, t, 1 + .4 * a)
    f.clip('taunt', 1.45, fn=taunt, follow=SW)

    def slamrest(p, t, pull=0., side=0.): bend(p, FLAT + HUMP * pull, side * ARC, 0, 1.12, 0); fire(p, t); return p                   # noqa: E704

    def tell_slam(p, t, u): k = key(t, (0, 0), (.14, -.12), (.56, 1, 'back'), (.90, 1)); s = tremble(t, .52, .64, .90, 8); K = max(k, 0); bend(p, lerp(REST, UP, k) + 1.4 * s * ARC, 0, 0, 1 + .10 * K, ROLL * (1 + .3 * K)); p.size('tool', 1 + .25 * K); fire(p, t, 1 + .5 * K); p.size('puddle', 1 + .1 * K, 1 + .5 * K, 1 + .1 * K)                                                   # noqa: E704

    def do_slam(p, t, u):
        q = np.array([key(t, (0, 0), (.03 + .006 * i, 0), (.16 + .005 * i, 1, 'in'), (.60, 1)) for i in range(N)]); r = np.exp(-max(t - .215, 0) * 10) * np.sin(max(t - .215, 0) * 34) * (t > .215); L = UP * (1 - q) + FLAT * q; e = float(q[-1]); bend(p, L - 5 * r * ARC, 0, 0, 1.10 + .02 * e, ROLL * 1.3 * (1 - e)); p.size('tool', 1.25 - .10 * e); fire(p, t, 1.5 - .4 * e); b = bump(t, .16, .5); p.size('puddle', 1.1 - .1 * e + .2 * b, 1.5 - .5 * e + 1.0 * b, 1.1 - .1 * e + .2 * b)
    f.clip('tell_slam', .90, fn=tell_slam, follow=SOFT); f.clip('do_slam', .60, fn=do_slam, events=[(.215, 'strike')], follow=SW[1:], floor=None)

    def stuck(p, t, u): a = bump(u, .08, .34) + bump(u, .46, .72); slamrest(p, t, a, 5 * wave(u, 4) * a); p.size('tool', 1.15); p.rot('tool', 0, 0, 6 * a * wave(u, 6)); soup(p, u, 2)                                                                   # noqa: E704
    f.clip('stuck', 1.4, loop=True, fn=stuck, follow=SW[1:], floor=None)
    # sweep: goes to its right, low, coiled, then once across the floor
    LOW = np.array([16, 50, 92, 108, 100, 92, 88, 88, 89, 90, 90, 90.]); COIL = np.array([0, 0, 0, 8, 18, 30, 42, 52, 58, 60, 58, 50.]); YAW = 74

    def tell_sweep(p, t, u): k = key(t, (0, 0), (.14, -.06), (.56, 1, 'ease'), (.85, 1)); s = tremble(t, .50, .60, .85, 8); K = max(k, 0); bend(p, lerp(REST, LOW, k), COIL * k + 2 * s * ARC, YAW * k, 1 + .04 * K, ROLL * (1 - K) + 90 * K * (kind == 'a')); p.size('tool', 1 + .2 * K); fire(p, t, 1 + .4 * K)                                                             # noqa: E704

    def do_sweep(p, t, u):
        w = key(t, (0, 1), (.04, 1.06), (.32, -1, 'ease'), (.46, -1.06), (.95, 0, 'ease')); v = key(t, (0, 1), (.10, .9), (.24, -.55, 'ease'), (.34, -.3), (.48, .35, 'ease'), (.95, 0, 'ease')); d = key(t, (.42, 0), (.95, 1, 'ease')); bend(p, lerp(LOW, FLAT, d), COIL * v, YAW * w, 1.04 + .08 * d, 90 * (1 - d) * (kind == 'a')); p.size('tool', 1.2 - .05 * d); fire(p, t, 1.4 - .3 * d)
    f.clip('tell_sweep', .85, fn=tell_sweep, follow=SOFT[1:], floor=None); f.clip('do_sweep', .95, fn=do_sweep, events=[(.05, 'whoosh'), (.20, 'strike')], follow=SW[1:], floor=None)
    BK = np.array([-4, -12, -24, -38, -52, -66, -82, -98, -112, -124, -132, -138.]); FW = np.array([4, 12, 22, 32, 42, 50, 56, 60, 63, 66, 70, 76.])

    def tell_throw(p, t, u): k = key(t, (0, 0), (.14, -.12), (.52, 1, 'back'), (.80, 1)); s = tremble(t, .48, .58, .80, 8); bend(p, lerp(REST, BK, k) + 1.5 * s * ARC, 0, 0, 1 + .05 * max(k, 0), ROLL); fire(p, t)                                                                                             # noqa: E704

    def do_throw(p, t, u):
        q = np.array([key(t, (0, 0), (.02 + .006 * i, 0), (.12 + .006 * i, 1, 'in'), (.32, 1), (.95 - .01 * i, 0, 'ease')) for i in range(N)]); a = np.array([key(t, (0, 1), (.02 + .006 * i, 1), (.12 + .006 * i, 0, 'in')) for i in range(N)]); bend(p, REST + (BK - REST) * a + (FW - REST) * q, 0, 0, 1 + .05 * a[0] + .08 * q[5], ROLL); fire(p, t)
    f.clip('tell_throw', .80, fn=tell_throw, follow=SOFT); f.clip('do_throw', .95, fn=do_throw, events=[(.15, 'fire')], follow=SW[1:])

    def cutoff(p, t, u):                                                                                                         # off below the sore joint: the top falls over with the tool, the stump waves about and goes
        k = ramp(t, 0, .06); e = np.exp(-t * 2.5); w = np.array([np.sin(t * 30 - .8 * i) for i in range(N)]); a = ramp(t, 0, .3); bend(p, REST * (1 - a) + 10 * e * w * (.3 + ARC), 14 * e * w * (.3 + ARC), 0, 1, ROLL); p.move('swing', y=key(t, (.35, 0), (1.15, -3.4, 'in'))); j = p.sk.i('a6'); G_, T = p.world(); fire(p, t, 1 - .9 * ramp(t, .6, 1.))
        if t > .02:
            h = key(t, (0, T[j][1]), (.12, 2.9, 'out'), (.52, .30, 'in'), (.60, .46, 'out'), (.70, .26, 'in'), (1.3, .24)); p.size('a5', 1 - .95 * k); p.size('a6', 1 / (1 - .95 * k)); put(p, 'a6', (0, h, key(t, (0, T[j][2]), (.52, .7), (1.3, .9))), (key(t, (0, 4), (.52, 88, 'in'), (.60, 80, 'out'), (.70, 88, 'in'), (1.3, 88)), 0, 0)); v = ramp(t, .55, .7); [p.rot(A[i], 0, 0, 16 * v * np.sin(t * 20 - i) * np.exp(-max(t - .6, 0) * 4)) for i in range(7, 12)]
        q = bump(t, 0, .4); p.size('puddle', 1 + .2 * q, 1 + q, 1 + .2 * q)
    f.clip('cutoff', 1.3, fn=cutoff, events=dict(pop=.02, land=.52), floor=None)

    def die(p, t, u):                                                                                                            # gives in: wilts, slides home, the tool goes last
        a = ramp(t, .05, .6); s = bump(t, 0, .3); bend(p, REST * (1 - a) + np.array([0, 4, 10, 16, 20, 14, 0, -20, -40, -50, -40, -20.]) * a - 20 * s * ARC, 0, 0, 1, ROLL); p.move('swing', y=key(t, (.35, 0), (1.3, -6.6, 'in'))); fire(p, t, 1 - .9 * a); q = bump(t, .3, 1.35); p.size('puddle', 1 + .15 * q, 1 + .8 * q, 1 + .15 * q)
    f.clip('die', 1.4, fn=die, events=dict(sink=.35, land=1.25), floor=None)

    f.hit('a7', 'sphere', .36, (0, .08, 0), 'weak'); f.hit('a1', 'capsule', (.50, 1.30), (0, .16, 0)); f.hit('a3', 'capsule', (.40, 1.15), (0, .30, 0)); f.hit('a5', 'capsule', (.32, .95), (0, .22, 0)); f.hit('a9', 'capsule', (.28, 1.35), (0, .18, 0)); f.hit('puddle', 'box', (1.9, .24, 1.9), (0, .05, 0), 'soft')
    dict(a=lambda: (f.hit('tool', 'box', (.22, 1.45, 1.35), (0, 1.05, .22), 'armor'), f.hit('tool', 'capsule', (.22, .95), (0, -.12, 0))), b=lambda: f.hit('tool', 'capsule', (.58, 2.80), (0, .55, 0), 'armor'), c=lambda: f.hit('tool', 'box', (2.25, .66, .70), (0, .08, .02), 'armor'), d=lambda: (f.hit('tool', 'capsule', (.33, 2.10), (0, .28, 0), 'armor'), f.hit('flame', 'sphere', .46, (0, .50, 0), 'soft')))[kind]()
    f.point('a11', 'tool', dict(a=(0, 5.9, .2), b=(0, 6.0, 0), c=(0, 4.9, .2), d=(0, 6.6, 0))[kind], model=True); f.point('mouth', 'tool', dict(a=(0, 5.9, .2), b=(0, 6.0, 0), c=(0, 4.9, .2), d=(0, 6.6, 0))[kind], model=True); f.point('joint', 'a7', (0, Y[7] + .08, .33), model=True); return f
