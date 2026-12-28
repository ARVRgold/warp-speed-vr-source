"""EARRING: one loop of the earworm that stands out of the lawn like a gate, with an ear on top and a green plug in it. Pull the plug and he hears himself; saw along the dotted line and the loop gets up, bow-legged, and leaves the show early."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f7worm import *                                                                                                             # noqa: F401,F403
from _f4 import manyhits

f = Foe('earring', 'EARRING', 'One loop of the song. It has more.', floor=FLOOR, size=5., radius=3.6, height=5.2, tex=2048, pen=.0180, accent='#ff5cc4', stats=dict(hp=700, speed=0.), aim='ear', aimLimit=(14, 8), outline=2.4, pitch=10, ground=False); manyhits()
R0 = .84; f.bone('root', None, (0, 0, 0))
ARCH = [(-2.95, -2.2, 0), (-3.02, -.6, 0), (-2.96, 1.1, 0), (-2.40, 2.80, 0), (-1.20, 3.76, 0), (0, 3.94, 0), (1.20, 3.76, 0), (2.40, 2.80, 0), (2.96, 1.1, 0), (3.02, -.6, 0), (2.95, -2.2, 0)]; CB = Curve(ARCH); LB = CB.L - 2.4      # the loop itself: 1.2 m shorter on both sides than the curve it lies on
K = 13; M0 = K // 2; CH = Chain7(f, ['n%d' % i for i in range(K)], ARCH, CB.L / 2 + (np.arange(K) - M0) * (LB - .9) / (K - 1), anchor=M0)
XA, XB = CB.L / 2 - LB / 2, CB.L / 2 + LB / 2; NR = 21; R_ = rings(f, CH, XA, XB, LB / NR, R0, 20, off=1, taper=lambda x: R0 - .16 * np.exp(-((x - CB.L / 2) / 1.1) ** 2)); atx = lambda X, Y: float(CB.s[np.argmin(np.hypot(CB.q[:, 0] - X, CB.q[:, 1] - Y))])                                       # noqa: E731
LG = legs(f, CH, [atx(-3., .85), atx(-2.88, 1.72)], R0, 1.0, 1.30) + legs(f, CH, [atx(3., .85), atx(2.88, 1.72)], R0, 1.0, 1.30, down=1., bone='gel')
# ---- both ends are cut like a sausage, and inside he is all record
for nm, x, s in (('endA', XA, -1), ('endB', XB, 1)):
    c, F = CH.frame(x); f.add(nm, turned([(0, -.02), (.40, -.02), (.72, -.02), (.80, -.10), (.80, -.20)], 24, at=c + F @ V3(0, s * .085, 0), R=F @ (np.eye(3) if s > 0 else np.diag([1., -1., -1.]))), 'vinyl', CH.names[0 if s < 0 else -1], line=.8, contact=0, dens=1.2)
SP = {}
for q, s in (('L', -1), ('R', 1)):
    b = 'stump' + q; c = V3(s * 3.0, -4.6, 0); SP[q] = c; f.bone(b, 'root', c); f.add(b, pipe([c + V3(0, y, 0) for y in (-.80, -.62, -.42, -.22, -.08)], [R0 * .8, R0 * .97, R0, R0 * .97, R0 * .82], 20, 5, cap='flat', smooth=False), 'plumz', b, contact=0); f.add(b + 'v', turned([(0, 0), (.40, 0), (.66, 0), (.72, -.08), (.72, -.16)], 22, at=c), 'vinyl', b, line=.8, contact=0)
# ---- the ear
EC = V3(0, 4.46, 1.0); NE = V3(0, -.10, 1.); NE /= np.linalg.norm(NE); f.bone('ear', 'n%d' % M0, (0, 3.95, .25)); Me, eat = ear(f, EC, NE, 1.86, 'ear', tris=1600, res=.030); PC = eat(.02, .02, .10); f.bone('plug', 'ear', PC)
f.add('stalk', pipe([(0, 3.90, .10), (0, 4.10, .40), (0, 4.24, .62)], [.66, .58, .44], 12, 4), 'pinkz', 'ear', line=.6, contact=0)
f.add('plug', turned([(0, -.16), (.47, -.16), (.52, .06), (.54, .44), (.50, .68), (.38, .90), (.20, 1.02), (0, 1.05)], 18, at=PC, R=aim(NE)), 'plug', 'plug', line=1., contact=0, dens=1.3)
HP = eat(-.18, -.92, .05); f.bone('hoop', 'ear', HP); f.add('hoop', ring(HP + (0, -.46, .02), .46, .075, 22, 8, (90, 0, 0)), 'phone', 'hoop', line=.9, contact=0, dens=1.2)
# ---- cut here: a dotted line all the way round, shows itself when the ear is open
XS_ = atx(-2.62, 2.45); SC, SF_ = CH.frame(XS_); SB = CH.names[int(np.argmin(np.abs(CH.d - XS_)))]; f.bone('seam', SB, SC); f.add('seam', merge(*[rounded((.46, .21, .14), .06).at((0, 0, R0 + .46)).at(deg=(0, a, 0)).at(SC, R=SF_) for a in np.arange(0, 360, 36)]), 'seam', 'seam', line=.9, contact=0)

N0 = dict(grime=0, scuff=0); coats(f); f.coat('earin', '#7a24c0', shade='#2c0c5c', hi='#d8a8ff', light=0, **N0); f.coat('earin2', '#ff8ad8', shade='#a02a9a', hi='#ffe0f6', **N0); green(f, 'plug', glow=.95)
f.coat('phone', '#12b8c4', shade='#0a3a88', hi='#c8fff8', shine=.55, ao=.1, **N0); f.coat('vinyl', '#1c1040', shade='#0a0620', hi='#8a7ae0', shine=.5, ao=0, light=0, **N0); f.coat('seam', '#ffc81a', shade='#c0600f', hi='#fffbd0', glow=.85, ao=0, crease=.1, **N0)
RIMS = [CH.frame(XA)[0], CH.frame(XB)[0]]


@f.under
def pattern(t):
    x, y, z = t.P.T; socks(t, LG, 1.30); mid = CH.frame
    for i, (n, a, b) in enumerate(R_):
        c, F = CH.frame((a + b) / 2); q = (t.P - c) @ F; t.fill(t.at(n) * t.edge((np.hypot(q[:, 0] / .44, q[:, 1] / (.40 * (b - a))) - 1) * .2) * (q[:, 2] > 0), PEACH if i % 2 else '#c880ff')
    q = t.P - PC; al = q @ NE; ra = np.linalg.norm(q - al[:, None] * NE, axis=1); p = t.at('plug'); t.fill(p * t.edge(np.abs(al - .46) - .032), '#e8ffb0'); t.fill(p * t.edge(np.abs(ra - .21) - .022) * (al > .75), '#3a9a10')
    v = t.at('vinyl'); d = np.min([np.linalg.norm(t.P - c, axis=1) for c in RIMS + [SP['L'], SP['R']]], axis=0); t.fill(v * t.edge(np.abs(np.mod(d, .11) - .055) - .012), '#6a4ad0'); t.fill(v * t.edge(d - .27), '#ff8a1e'); t.fill(v * t.edge(np.abs(d - .20) - .015), '#fff2d0'); t.fill(v * t.edge(d - .055), '#1c1040')


@f.over
def drawings(t):
    for i, col, s in ((4, '#ff8a1e', 1), (15, '#12b8c4', -1), (18, '#ff8a1e', 1)): n, a, b = R_[i]; c, F = CH.frame((a + b) / 2); patch(t, n, c + F @ V3(s * .52, 0, .60), F @ V3(s * .6, 0, .75), .44, col, deg=14 * s, seed=i)


# ================================================================================================ moves: a pose = eleven points of the loop
A0_ = np.array(ARCH, float); SW = [('hoop', 1.7, .20, 1.), ('ear', 2.4, .22, .35)]; LEGS = [q[0] for q in LG]; UPK = np.array([0, .06, .30, .62, .92, 1., .92, .62, .30, .06, 0])


def arch(up=0., lean=0., sway=0., wide=0., twist=0.):
    """The gate, its top moved: up (meters), lean (toward +Z), sway (+X), wide (shoulders out), twist (left shoulder forward)."""
    P = A0_.copy(); P += UPK[:, None] * V3(sway, up, lean); w = np.array([0, .1, .6, 1, .5, 0, .5, 1, .6, .1, 0]); P[:, 0] += w * wide * np.sign(A0_[:, 0]); P[:, 2] += w * twist * -np.sign(A0_[:, 0]); return P


def stand(fl, fr, up=0., sway=0., lean=0., bow=1.):
    """The loop as a pair of trousers: feet at fl and fr. The height follows from the length, so both ends touch the ground."""
    fl, fr = V3(*fl), V3(*fr); W = np.array([0, .16, .40, .66, .90, 1., .90, .66, .40, .16, 0]); X = np.array([0, -.10, -.62, -.90, -.50, 0, .50, .90, .62, .10, 0]) * bow; k = np.array([0, .02, .08, .22, .38, .5, .62, .78, .92, .98, 1.])[:, None]; base = fl * (1 - k) + fr * k; lo, hi = 1., 8.

    def P(H): Q_ = base.copy(); Q_[:, 1] = base[:, 1] * (1 - W) + H * W; Q_[:, 0] += X; Q_ += W[:, None] * V3(sway, 0, lean); return Q_
    for _ in range(14):
        H = (lo + hi) / 2
        if Curve(P(H), 60).L < LB: lo = H
        else: hi = H
    return P(H + up)


def put(p, P, t=0., plug=1., seam=0., step=1., jaw=0., stump=None):
    """Lays the loop on P. seam = 0 hidden inside the body, 1 shown; stump = height of the two stubs in the ground (None = gone)."""
    CH.pose(p, P); p.size('plug', max(.001, plug if plug > .011 else 0)); p.size('seam', .45 + .28 * seam if seam < 1 else .73 * seam)
    for i, n in enumerate(LEGS): p.rot(n, 24 * step * np.sin(TAU * (t - i // 2 * .19 + (i % 2) * .5)), 0, 10 * step * np.cos(TAU * (t - i // 2 * .19)))
    for s in 'LR':
        if stump is not None: p.move('stump' + s, 0, 4.6 + stump, 0)
    p._w = None; return p


def mixP(t, *ks):
    if t <= ks[0][0]: return ks[0][1]
    for a, b in zip(ks[:-1], ks[1:]):
        if t <= b[0]: k = key(t, (a[0], 0.), (b[0], 1., b[2] if len(b) > 2 else 'ease')); return a[1] + (b[1] - a[1]) * k
    return ks[-1][1]


def idle_(u): return arch(.12 * wave(u, 2), .10 * wave(u, 1, .2), .22 * wave(u, 1), .10 * wave(u, 2, .5), .12 * wave(u, 1, .1))


f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: (put(p, idle_(u), t), p.turn('ear', rot((3 * wave(u, 2), 0, -6 * wave(u, 1))))), follow=SW)
f.clip('move', 1.0, loop=True, fn=lambda p, t, u: put(p, arch(.22 * wave(u, 2), .15 * wave(u, 1), .40 * wave(u, 1), .16 * wave(u, 2, .5), .30 * wave(u, 1, .2)), t * 2, step=1.4), follow=SW)


def wave_(p, t, u):                                                                                                               # a sea snake: the hump runs from one side to the other, twice in four beats
    P = arch(0, .12 * wave(u, 1), 0, 0, .25 * wave(u, 1)); g = np.exp(-((np.linspace(0, 1, 11) - (.5 + .34 * wave(u, 1))) / .20) ** 2); P[:, 1] += (UPK > .2) * g * .62 - .16 * UPK; P[:, 0] += UPK * .50 * wave(u, 1); put(p, P, t * 2, step=1.4); p.turn('ear', rot((0, 0, -14 * wave(u, 1, .05))))


f.clip('wave', 2.0, loop=True, fn=wave_, follow=SW)
DEEP = A0_ + V3(0, -6.4, 0); TALL = arch(1.05, 0, 0, -.55); FLAT = arch(-.75, .1, 0, .40)
f.clip('hidden', 1.0, loop=True, fn=lambda p, t, u: put(p, DEEP, t), floor=None)


def rise(p, t, u): put(p, mixP(t, (0, DEEP), (.32, DEEP + V3(0, .6, 0)), (.58, TALL, 'out'), (.80, FLAT), (.98, arch(.22)), (1.2, idle_(0.))), t * 2, step=1.5); p.turn('ear', rot((-22 * bump(t, .4, .75) + 14 * bump(t, .7, 1.0), 0, 0)))          # noqa: E704


f.clip('rise', 1.2, fn=rise, events=dict(shock=.40), follow=SW, floor=None); f.clip('spawn', 1.2, fn=rise, events=dict(shock=.40), follow=SW, floor=None)
f.clip('sink', 1.0, fn=lambda p, t, u: put(p, mixP(t, (0, idle_(0.)), (.24, arch(.45, 0, 0, -.2), 'out'), (.86, DEEP, 'in'), (1.0, DEEP)), t * 2), follow=SW, floor=None)
f.clip('hurt', .3, fn=lambda p, t, u: (put(p, idle_(0.) + (arch(-.35, -.55, .25, .30, .3) - A0_) * hit(u), t), p.turn('ear', rot((-16 * hit(u), 0, 12 * hit(u))))), follow=SW)
f.clip('stun', 2.0, loop=True, fn=lambda p, t, u: (put(p, arch(-.75 + .12 * wave(u, 2), .55 * wave(u, 1, .25), .60 * wave(u, 1), .35, .2 * wave(u, 1)), t, step=.4), p.turn('ear', rot((14 + 8 * wave(u, 1, .2), 0, 18 * wave(u, 1))))), follow=SW)


def taunt(p, t, u): a = bump(t, .08, 1.5); s = np.sin(TAU * t * 1.25); put(p, arch(.30 * a - .5 * abs(s) * a, .3 * a, .85 * s * a, .15 * a, .35 * s * a), t * 2, step=1.8); p.turn('ear', rot((0, 0, -26 * s * a)))                                   # noqa: E704


f.clip('taunt', 1.6, fn=taunt, follow=SW)
# ---- the plug leaves, the ear stands open, the dotted line shows
OW = arch(.30, -.75, 0, -.15)
def bare_(u): return arch(-.18 + .12 * wave(u, 2), -.30 + .10 * wave(u, 1), .16 * np.sin(TAU * u * 4), .12, .18 * wave(u, 1))      # noqa: E302
def barear(p, u): p.turn('ear', rot((-8 + 4 * wave(u, 2), 0, 9 * wave(u, 1)))); p.size('ear', 1.12 + .05 * wave(u, 2))              # noqa: E302,E704


def pop(p, t, u):
    k = ramp(t, .10, .55); put(p, mixP(t, (0, idle_(0.)), (.10, arch(-.2, .35)), (.24, OW, 'out'), (.46, arch(-.4, .1, .2)), (.80, bare_(0.))), t * 2, plug=1.16 - .16 * k if t < .56 else .01, seam=key(t, (.3, 0.), (.55, 1.25, 'back'), (.8, 1.06)), step=2.); barear(p, 0.) if t > .75 else (p.turn('ear', rot((20 * bump(t, 0, .16) - 30 * bump(t, .1, .7) - 8 * ramp(t, .4, .8), 0, 0))), p.size('ear', 1 + .12 * ramp(t, .1, .3)))
    if t > .10: p.move('plug', 1.2 * k, 1.5 * np.sin(np.pi * min(1, k * 1.1)), 6.5 * k); p.rot('plug', 640 * k, 0, 200 * k)


f.clip('pop', .8, fn=pop, events=dict(burst=.10), follow=SW[:1])
f.clip('bare', 1.2, loop=True, fn=lambda p, t, u: (put(p, bare_(u), t * 1.6667, plug=.01, seam=1.06 + .09 * wave(u, 2), step=2.), barear(p, u)), follow=SW[:1])
FT = (-1.95, 0, 0), (1.95, 0, 0)


def cut(p, t, u):                                                                                                                 # saw, crack, hop: both ends come out of the lawn, he looks at himself, stands
    sh = .07 * tremble(t, .02, .05, .32); S0 = stand(*FT); AIR = stand((-2.7, 1.3, .2), (2.7, 1.3, .2), .2, bow=.6); P = mixP(t, (0, bare_(0.)), (.30, arch(-.35, 0, -.35, .2)), (.40, arch(.5, 0, .1, -.1)), (.62, AIR, 'out'), (.90, stand(*FT, up=-.1), 'in'), (1.02, stand((-2.3, 0, 0), (2.3, 0, 0), bow=1.5), 'out'), (1.18, stand(*FT, up=.12, bow=.9)), (1.4, S0)); put(p, P + V3(sh, 0, 0), t * 2, plug=.01, seam=1.06 if t < .32 else 0., step=2., stump=key(t, (.30, -1.), (.42, .62, 'back'), (.80, .50), (1.12, -1., 'in')) if .30 < t < 1.12 else None); p.size('ear', 1.12); p.turn('ear', rot((-8 - 16 * bump(t, .35, .8) + 24 * bump(t, .85, 1.15), 0, 0)))


f.clip('cut', 1.4, fn=cut, events=dict(crack=.30, land=.90), follow=SW[:1])


def walk(p, t, u):
    def foot(v): v = v % 1.; return (.5 - 2 * v, 0.) if v < .5 else (-.5 + (1 - np.cos(np.pi * (v - .5) * 2)) / 2, .75 * np.sin(np.pi * (v - .5) * 2))
    (za, ya), (zb, yb) = foot(u), foot(u + .5); s = wave(u, 1); put(p, stand((-1.95, ya, za), (1.95, yb, zb), sway=.55 * s, lean=.15 * wave(u, 2)), t * 1.6667, plug=.01, step=1.6); p.size('ear', 1.12); p.turn('ear', rot((-6 + 7 * wave(u, 2), 8 * s, -6 * s)))


f.clip('walkoff', 1.2, loop=True, fn=walk, follow=SW[:1])


def die(p, t, u):                                                                                                                 # goes stiff, sags, and somebody below pulls him in like a noodle
    P = mixP(t, (0, idle_(0.)), (.16, TALL, 'out'), (.52, TALL), (.92, FLAT + UPK[:, None] * V3(0, -.9, .3), 'in'), (1.10, FLAT + UPK[:, None] * V3(0, -.6, .2), 'out'), (1.30, FLAT + UPK[:, None] * V3(0, -1.0, .3)), (1.75, DEEP, 'in'), (2.0, DEEP)); k = ramp(t, .14, .60); put(p, P + UPK[:, None] * V3(.10 * tremble(t, .16, .2, .6), 0, 0), t * 2, plug=1 - ramp(t, .5, .62), step=2 * (t < .9)); p.move('plug', 0, 2.6 * np.sin(np.pi * k * .9), 5 * k); p.rot('plug', 700 * k, 0, 0); p.turn('ear', rot((-20 * bump(t, .1, .8) + 34 * ramp(t, .6, 1.) * (t < 1.4) , 0, 22 * bump(t, .8, 1.5))))


f.clip('die', 2.0, fn=die, events=dict(pop=.14, land=.92), follow=SW, floor=None)
LB_ = {f.sk.names[f.sk.parent[f.sk.i(n)]] for n in LEGS} if hasattr(f, 'sk') else set()
[f.hit('stump' + q, 'capsule', (.86, 1.8), (0, -.4, 0), 'armor') for q in 'LR']
f.hit('plug', 'sphere', .72, NE * .45, 'weak'); f.hit('ear', 'box', (2.3, 3.1, .9), (0, .45, .28))
for i in range(K): f.hit(CH.names[i], 'sphere', 1.38 if CH.names[i] in LB_ else 1.02, (0, 0, 0))
f.hit('hoop', 'sphere', .55, (0, -.46, 0), 'armor')
f.point('plug', 'plug', PC + NE * 1.05, model=True); f.point('saw', SB, SC, model=True); f.point('ear', 'ear', EC, model=True); f.point('top', 'n%d' % M0, (0, 4.75, 0), model=True)

if __name__ == '__main__': f.main()
