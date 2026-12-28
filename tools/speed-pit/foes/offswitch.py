"""THE OFF SWITCH, first body: the smart little box on the wall. Cream, round, polite; its mouth is the switch. When the green lamp on its head comes up and it clicks, the world is quiet. Pink face = it is thinking, hit it now.
The box sits on a bellows and can lean far out of the wall; behind it hide seven leaves that fold out at the end of the first act."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _off import *                                                                                                                # noqa: F401,F403

manyhits()
f = Foe('offswitch', 'THE OFF SWITCH', 'Your fun has been paused.', floor=FLOOR, size=6., radius=3., height=6., tex=2048, pen=.024, accent='#7dffcf', stats=dict(hp=3000, speed=0.), stride=0., aim='head', aimLimit=(26, 16), outline=2.4, pitch=5, ground=False)
C = V3(0, 3, 1.80); f.bone('root', None, (0, 0, 0)); f.bone('neck', 'root', (0, 3, .06)); f.bone('head', 'root', (0, 3, .95)); F = Face(f, C)
f.bone('slider', 'head', (3.20, 4.30, 1.0)); f.bone('paper', 'head', (0, .35, 1.0))
S = Sculpt(res=.055, zone='shell', bone='head'); S.add(box((0, 3, .98), (2.98, 2.98, .84), .74)); S.cut(cyl((0, 3, 1.85), 2.5, .9, .05, (90, 0, 0)), .06); f.sculpt('box', S, tris=1700, weights='head', contact=.4)
f.add('back', rounded((5.0, 5.0, .16), .05, at=(0, 3, .08)), 'lilac', 'root', line=.9, contact=0); f.add('screws', merge(*[merge(turned([(0, 0), (.25, 0), (.25, .05), (.17, .11), (0, .12)], 12, at=(x, 3 + y, 1.72), axis=(np.sign(x) * .25, np.sign(y) * .25, 1)), rounded((.30, .06, .05), .015, deg=(0, 0, 38 * np.sign(x * y))).at(pos=(x + .03 * np.sign(x), 3 + y + .03 * np.sign(y), 1.84)).zoned('dark')) for x in (-2.38, 2.38) for y in (-2.38, 2.38)]), 'brass', 'head', line=.7, contact=.3)
BW = [(1.30 if i % 2 else 1.62, i / 12) for i in range(13)]; f.add('neck', turned([(0, 0)] + BW + [(0, 1)], 20, at=(0, 3, .06), axis=(0, 0, 1), edge=50), 'dark', 'neck', line=.8, contact=0, dens=.6)
f.add('rail', merge(rounded((.36, 3.7, .56), .12, at=(3.10, 3, 1.0)), *[rounded((.10, .07, .30), .02, at=(3.30, y, 1.0)).zoned('dark') for y in np.linspace(1.5, 4.5, 7)]), 'lilac', 'head', line=.8, contact=.3); f.add('slider', rounded((.66, .52, .92), .12, at=(3.22, 4.30, 1.0)), 'coral', 'slider', line=.9, contact=0)
f.add('slot', rounded((2.5, .16, .50), .06, at=(0, .06, 1.0)), 'dark', 'head', line=.7, contact=0); f.add('paper', sheet(lambda u, v: np.stack([(u - .5) * 1.9, .30 + 1.75 * v, 1.0 + .05 * np.sin(v * 6)], 1), 4, 8, .035, zones=('page', 'page')), 'page', 'paper', line=.7, contact=0, dens=1.)

# ---- seven leaves behind the box: left, right, up and down; each opens around its hinge, then its second leaf
LW = 5.1; KIND = dict(L0='moon', L1='quiet', R0='sun', R1='bell', U0='clock', U1='glass', D0='lock'); LEAF = {}
for n, (z, hinge) in dict(L0=(.22, (-2.70, 3)), L1=(.31, (2.40, 3)), R0=(.40, (2.70, 3)), R1=(.49, (-2.40, 3)), U0=(.58, (0, 5.70)), U1=(.67, (0, .60)), D0=(.76, (0, .30))).items():
    f.bone('leaf' + n, 'root' if n[1] == '0' else 'leaf' + n[0] + '0', (*hinge, z)); s = {'L': 1, 'R': -1}.get(n[0], 0) * (1 if n[1] == '0' else -1); v = {'U': -1, 'D': 1}.get(n[0], 0) * (1 if n[1] == '0' else -1); c = V3(hinge[0] + s * LW / 2, hinge[1] + v * LW / 2, z); LEAF[n] = (c, 1 if n[1] == '1' else -1); q = LEAF[n][1]
    f.add('leaf' + n, merge(rounded((LW, LW, .085), .03, at=tuple(c)).zoned('shell'), rounded((LW - .9, LW - .9, .03), .01, at=tuple(c + (0, 0, q * .045))).zoned('ink' + n)), 'shell', 'leaf' + n, line=.8, contact=0, dens=.55)
    f.coat('ink' + n, NAVY, shade='#0a0c34', hi='#5a6ae0', glow=.4, light=0, ao=0, crease=0, dots=.3, solid=0, **N0)

f.coat('shell', CREAM, shade='#a878b8', hi='#ffffff', shine=.35, dots=.6, **N0); f.coat('dark', '#33207a', shade='#150c44', hi='#9a88f0', shine=.3, ao=.2, **N0); f.coat('brass', '#ffb62e', shade='#a0402a', hi='#fff0b0', shine=.7, **N0); f.coat('coral', CORAL, shade='#a0284a', hi='#ffe0c0', shine=.4, ao=0, **N0); f.coat('page', '#f4fbff', shade='#9aa8e0', hi='#ffffff', light=0, ao=0, crease=0, dots=.2, **N0)


@f.under
def pattern(t):
    P = t.P; m = t.at('shell') * (P[:, 2] > 1.0); r = np.hypot(P[:, 0], P[:, 1] - 3); t.fill(m * (np.abs(r - 3.02) < .05) * (P[:, 2] > 1.5), '#ffc08a'); a = t.at('shell') * (P[:, 1] < .95) * (P[:, 2] > 1.0)
    for i in range(-3, 4): pass


@f.over
def drawings(t):
    F.paint(t); P = t.P
    for n, (c, q) in LEAF.items():
        m = t.at('ink' + n); x, y = (P[:, 0] - c[0]) * q, P[:, 1] - c[1]
        if n in ('U0', 'U1', 'D0'): x, y = (x * q, y * q) if n != 'U1' else (x, y)
        x = -x; t.fill(m, NAVY); t.fill(m * (np.hypot(np.mod(x, .3) - .15, np.mod(y, .3) - .15) < .045), '#262c78'); t.fill(m * t.edge(icon(KIND[n], x / 1.62, y / 1.62) * 1.62), MINT); t.fill(m * t.line(rect(x, y, 0, 0, 1.92, 1.92), .04), '#3a46b0')
    m = t.at('page'); x, y = P[:, 0], P[:, 1]; [(t.fill(m * t.line(rect(x, y, -.62, c, .13, .13), .03), '#3a4ac8'), t.fill(m * t.line(y - c - .03 * np.sin(x * 16), .03) * (np.abs(x - .20) < .52), '#3a4ac8')) for c in (.62, 1.02, 1.42)]; t.fill(m * (rect(x, y, .42, 1.80, .34, .11) < 0), CORAL)


# ---- moves
def pose(p, out=0., x=0., y=0., yaw=0., nod=0., tilt=0., slider=0., paper=0., q=1., bez=1., big=1., **k):
    """out = how far the box leans out of the wall; nod + = looks down; tilt + = to its left; slider 0..1 down; paper 0..1 out of the slot."""
    p.move('head', x=x, y=y, z=out); p.rot('head', nod, yaw, tilt); p.size('head', big * q ** -.5, big * q, big); p.size('neck', .80, .80, max(out + .45, .12)); p.move('slider', y=-2.60 * slider); p.move('paper', y=-1.98 * paper); p.size('paper', 1, 1 if paper > .02 else .6, 1); p.size('bezel', bez, bez, 1 + (bez - 1) * .4); F.mood(p, **k); return p


BL = lambda u, *c: sum(bump(u, q, q + .05) for q in c)                                                                              # noqa: E731   blinks


def idle(p, t, u): s = wave(u, 2); g = 1.2 * np.sign(wave(u)) * abs(wave(u)) ** .4; pose(p, .10 + .04 * s, y=.03 * s, yaw=4 * wave(u, 1, .05), tilt=1.2 * wave(u, 1, .2), look=(g, .3 * wave(u, 1, .2)), blink=BL(u, .22, .72, .80), lamp=.12, grin=1 + .02 * s)      # noqa: E302,E702


for n in ('idle', 'move'): f.clip(n, 3.2, loop=True, fn=idle)


def talk(p, t, u):                                                                                                                # like a voice in an elevator: small nods, the switch rocks with each word
    b = abs(wave(u, 5)) * (1 - .8 * bump(u, .42, .56)) * (1 - .8 * bump(u, .90, 1.0)); pose(p, .30 + .06 * wave(u, 2), y=.05 * wave(u, 2, .1), yaw=5 * wave(u, 1), nod=2.5 * wave(u, 2, .2), tilt=4 * wave(u, 1, .3), look=(.8 * wave(u, 1), .2), blink=BL(u, .47, .93), lamp=.12, beat=2.2 * b - .6, mouth=(0, .4 * b), grin=1.02 - .06 * b); p.rot('mouth', 9 * wave(u, 5))


f.clip('talk', 1.6, loop=True, fn=talk)
f.clip('happy', 2.0, loop=True, fn=lambda p, t, u: pose(p, .35 + .10 * wave(u, 4), y=.10 * abs(wave(u, 2)), tilt=8 * wave(u, 1), yaw=5 * wave(u, 1, .25), q=1 + .025 * wave(u, 4), open=0, happy=1, wide=1.08, lamp=.12, grin=1.10 + .03 * wave(u, 4), mouth=(0, .3)))
f.clip('think', 2.0, loop=True, fn=lambda p, t, u: pose(p, .55 + .05 * wave(u, 2), tilt=-9 + 2.5 * wave(u), nod=-4 + 1.5 * wave(u, 1, .3), yaw=6 * wave(u, 1, .1), open=0, load=1, wide=1.1, turn=2 * u, bare=1, lamp=.12, grin=.72, mouth=(.8 * wave(u), 0)))
f.clip('sorry', 2.4, loop=True, fn=lambda p, t, u: sorry(p, u))


def sorry(p, u): pose(p, .40 + .05 * wave(u, 1), y=-.14, nod=8 + 2 * wave(u, 1, .2), yaw=8 * wave(u, 2) * (1 - bump(u, .55, 1.0)), look=(0, -.9 + 1.6 * bump(u, .55, .95)), blink=BL(u, .30, .52) + .10, wide=1.14, lamp=.05, grin=.56, mouth=(0, -.8), lid=.62, brow=24); p.rot('head', 0, 0, 5 * wave(u, 1, .1))      # noqa: E302


def look_(p, t, u): a = key(u, (0, 0), (.10, 0), (.18, -1, 'ease'), (.42, -1), (.56, 1, 'ease'), (.82, 1), (.94, 0, 'ease'), (1, 0)); e = key(u, (0, 0), (.04, 0), (.08, -1), (.44, -1), (.49, 1), (.84, 1), (.90, 0), (1, 0)); pose(p, .20 + 1.5 * bump(u, .06, .97), yaw=34 * a, nod=7 * abs(a), tilt=-3 * a, look=(2.2 * e, -.8 * abs(e)), blink=BL(u, .12, .50, .90), lid=.75 * abs(a), brow=-4 * abs(a), uneven=.22 * a, lamp=.12 + .1 * abs(a), grin=.96)      # noqa: E302


f.clip('look', 3.0, loop=True, fn=look_)


# the click: lamp up, one breath, clack
def warn(p, t, u): a = key(t, (0, .12), (.12, .0), (.34, 2.0, 'out'), (.45, 1.8)); l = ss(.30, .38, t) * (1 + .16 * np.sin(TAU * 4 * t)); w = ss(.05, .3, t); pose(p, .10 + .55 * w, nod=5 * w, tilt=2.0 * np.sin(TAU * 4 * t) * ss(.4, .6, t), look=(0, 1.9 * bump(t, .12, .62)), blink=bump(t, .10, .18), thin=.3 * ss(.60, .74, t), lid=1.12 * ss(.58, .74, t), brow=-3 * ss(.6, .74, t), lamp=a, lit=l, grin=1 + .08 * w)      # noqa: E302


def click(p, t, u):
    k = key(t, (0, 0), (.30, -.16, 'out'), (.40, 1.10, 'in'), (.48, .96), (.55, 1), (.80, 1), (.92, -.05, 'in'), (1., 0)); r = np.sin(TAU * 9 * t) * np.exp(-8 * max(t - .40, 0)) * (t > .40); o = key(t, (0, .65), (.30, .95, 'out'), (.40, .30, 'in'), (1., .10, 'ease'))
    pose(p, o, nod=5 - 9 * bump(t, .1, .4) + 7 * bump(t, .38, .62) - 5 * ss(.6, .95, t), tilt=3 * r, q=1 - .07 * bump(t, .37, .55), thin=.3 * (1 - ss(.84, .94, t)), lid=(1.12 + .3 * bump(t, .36, .90)) * (1 - ss(.84, .94, t)), brow=-3 - 9 * bump(t, .36, .90), lamp=1.8 - 1.68 * ss(.42, .62, t), lit=(t < .43) * (1 + .16 * np.sin(TAU * 4 * t)), flip=k, grin=1.08 + .10 * bump(t, .36, .60), bez=1 + .05 * bump(t, .38, .55))


f.clip('warn', 1.0, fn=warn, events=dict(clack=.34)); f.clip('click', 1.0, fn=click, events=dict(click=.40))


# a form comes out of the slot like a ticket
f.clip('tellform', .8, fn=lambda p, t, u: pose(p, .10 + .8 * ss(0, .3, t), nod=-6 * ss(.1, .5, t), y=.10 * bump(t, .1, .8), tilt=2 * tremor(t, .15, .7, 8), open=1 - ss(.30, .38, t), happy=ss(.30, .38, t), wide=1.06, paper=key(t, (0, 0), (.16, 0), (.30, .35), (.36, .35), (.50, .70), (.56, .70), (.70, 1.0), (.8, 1)), lamp=.12, grin=1.05), events=dict(clack=.30))
f.clip('form', .9, fn=lambda p, t, u: pose(p, .90 + .9 * bump(t, .08, .40) - .8 * ss(.35, .8, t), nod=key(t, (0, -6), (.12, -14, 'out'), (.20, 16, 'in'), (.45, 6), (.9, 0, 'ease')), open=ss(.62, .72, t), happy=1 - ss(.62, .72, t), wide=1.06, paper=1.0 if t < .20 else 0., lamp=.12, grin=1.05 + .08 * bump(t, .15, .5)), events=dict(fire=.20))


# the dark beam: it leans far out, its eyes go flat, the head sweeps
def beampose(p, a, yaw, u=0.): pose(p, .10 + 2.7 * a, y=-.25 * a, yaw=yaw, nod=11 * a, tilt=-.05 * yaw, thin=.2 * a, wide=1 + .14 * a, lid=.95 * a, brow=-15 * a, lamp=.12, grin=1 - .12 * a, bez=1 + .05 * a + .02 * wave(u, 6) * a)      # noqa: E302


f.clip('tellbeam', .9, fn=lambda p, t, u: beampose(p, key(t, (0, 0), (.12, -.06, 'out'), (.45, 1.04, 'back'), (.9, 1)), -58 * key(t, (0, 0), (.35, 0), (.85, 1, 'ease'), (.9, 1)))); f.clip('beam', 1.6, loop=True, fn=lambda p, t, u: beampose(p, 1., -58 * np.cos(TAU * u), u)); f.clip('beamoff', .5, fn=lambda p, t, u: beampose(p, 1 - ss(.05, .46, t), -58 * (1 - ss(0, .42, t))))
f.clip('tellring', .7, fn=lambda p, t, u: (lambda a: pose(p, .10 + .35 * a, nod=-3 * a, q=1 - .05 * a, bez=1 - .13 * a + .02 * tremor(t, .25, .75, 12), thin=.1 * a, lid=.8 * a, brow=-10 * a, lamp=.12, grin=1 - .22 * a, tilt=1.6 * tremor(t, .25, .75, 12)))(key(t, (0, 0), (.42, 1, 'back'), (.7, 1))))
f.clip('ring', .9, fn=lambda p, t, u: pose(p, key(t, (0, .45), (.12, .05, 'out'), (.25, 1.9, 'in'), (.34, 1.7), (.9, .10, 'ease')), nod=5 * bump(t, .2, .6), q=1 + .06 * bump(t, .20, .45), bez=key(t, (0, .87), (.14, .82), (.25, 1.26, 'in'), (.42, .97, 'ease'), (.55, 1.02), (.9, 1)), thin=.1 * (1 - ss(.45, .7, t)), lid=.8 * (1 - ss(.18, .25, t)), brow=-10, wide=1 + .22 * bump(t, .2, .5), lamp=.12, grin=.78 + .35 * ss(.18, .26, t) - .13 * ss(.4, .8, t)), events=dict(shock=.25))


# dim: the slider on its side goes down, and with it a light in the world
f.clip('dim', 1.4, fn=lambda p, t, u: (lambda k, w: pose(p, .10 + .45 * w, tilt=-7 * w, yaw=-9 * w, slider=k, look=(1.7 * w, .9 * w - 2.2 * w * k), lid=1.05 * w * k, brow=3 * w, blink=bump(t, 1.10, 1.22), lamp=.12, grin=1 - .10 * w * k))(key(t, (0, 0), (.28, 0), (.60, 1, 'in'), (.95, 1), (1.30, 0, 'ease'), (1.4, 0)), bump(t, .02, 1.36) ** .5), events=dict(dim=.60))


def unfold(p, t, u):                                                                                                              # a crack, a pause as if nothing had happened, then the leaves open one after the other; it is much bigger than one thought
    e = lambda a, b: key(t, (0, 0), (a, 0), (b, 1.05, 'in'), (b + .10, .98, 'out'), (b + .18, 1), (3.0, 1)) if b + .18 < 3. else ss(a, b, t)                                                                                          # noqa: E731
    r = tremor(t, .05, .52, 14) + .8 * tremor(t, 1.0, 1.55, 13); o = key(t, (0, .10), (.42, .10), (.50, 1.5, 'out'), (.62, 1.2), (1.05, 1.2), (1.6, 4.2, 'ease'), (3.0, 4.6)); g = 1 + .33 * ss(1.55, 2.7, t); L = {'L0': e(1.25, 1.60), 'R0': e(1.38, 1.73), 'U0': e(1.55, 1.90), 'D0': e(1.70, 2.0), 'L1': e(1.95, 2.25), 'R1': e(2.05, 2.35), 'U1': e(2.20, 2.50)}
    pose(p, o, y=.9 * ss(1.6, 2.7, t), tilt=2.2 * r + 5 * bump(t, .5, 1.0), nod=-5 * ss(1.6, 2.6, t), big=g, look=(1.6 * bump(t, .62, .84) - 1.6 * bump(t, .80, 1.02), 0), blink=bump(t, .50, .58) + bump(t, 2.72, 2.80), wide=1 + .12 * ss(.5, .55, t), lid=1.0 * ss(1.1, 1.3, t), brow=-13 * ss(1.1, 1.3, t), lamp=.12 + .88 * ss(2.4, 2.6, t), lit=ss(2.55, 2.62, t), grin=1 + .10 * ss(1.6, 2.4, t), bez=1 + .03 * r)
    p.rot('leafL0', 0, -180 * L['L0'], 0); p.rot('leafL1', 0, 180 * L['L1'], 0); p.rot('leafR0', 0, 180 * L['R0'], 0); p.rot('leafR1', 0, -180 * L['R1'], 0); p.rot('leafU0', -180 * L['U0']); p.rot('leafU1', 180 * L['U1']); p.rot('leafD0', 180 * L['D0'])


f.clip('unfold', 3.0, fn=unfold, events=[(.50, 'crack'), (1.60, 'open'), (1.73, 'clack'), (1.90, 'clack'), (2.0, 'clack'), (2.25, 'clack'), (2.35, 'clack'), (2.50, 'clack')])

# ---- the rest
f.clip('hurt', .25, fn=lambda p, t, u: (p.move('head', z=-.10 * hit(u)), p.rot('head', -5 * hit(u), 0, 4 * hit(u)), [p.size('eye' + k, 1 + .1 * hit(u), 1 - .8 * hit(u), 1) for k in 'LR'], p.rot('mouth', 24 * hit(u))))
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: pose(p, .9 + .1 * wave(u, 2), y=-.2, nod=10 + 4 * wave(u, 1, .25), tilt=11 * wave(u), look=(1.8 * np.sin(TAU * u), 1.4 * np.cos(TAU * u)), wide=1 + .10 * wave(u, 2), lid=.75, uneven=.45 * wave(u, 2), brow=14, flip=.5 + .28 * wave(u, 2), lamp=.5 + .3 * wave(u, 2), grin=.9))
f.clip('taunt', 1.4, fn=lambda p, t, u: (lambda w: pose(p, .10 + .9 * w, yaw=15 * np.sin(TAU * 2.2 * t) * w, tilt=-5 * w, nod=4 * w, open=1 - w, happy=w, wide=1.05, lamp=.12, grin=1 + .08 * w))(ss(.05, .3, t) * (1 - ss(1.1, 1.35, t))))
f.clip('spawn', 1.2, fn=lambda p, t, u: pose(p, key(t, (0, -1.9), (.30, -1.9), (.52, .9, 'out'), (.70, -.02), (.84, .22), (1.2, .10)), tilt=6 * bump(t, .4, .75), big=.72 + .28 * ss(.30, .46, t), open=ss(.72, .80, t), happy=0, blink=bump(t, .92, 1.0), wide=1 + .15 * bump(t, .7, 1.0), lamp=.12, grin=.35 + .65 * ss(.80, 1.0, t), bez=1 + .06 * bump(t, .46, .70)), events=[(.36, 'pop'), (.80, 'clack')])


def die(p, t, u):                                                                                                                 # the switch flips one last time, the lamp pops, the box hangs from its bellows
    k = key(t, (0, 0), (.16, -.2, 'out'), (.24, 1.1, 'in'), (.32, 1)); d = key(t, (0, 0), (.45, 0), (.80, 1.15, 'in'), (.96, .90, 'out'), (1.10, 1.04), (1.4, 1)); pose(p, .10 + 1.6 * ss(.2, .6, t), y=-1.0 * d, nod=38 * d, tilt=9 * d * np.cos(TAU * 1.4 * (t - .8)) * np.exp(-1.6 * max(t - .8, 0)), lid=.9 * ss(.24, .30, t) + .35 * ss(1.0, 1.2, t), brow=20 * ss(.3, .7, t), uneven=.25 * ss(.7, .95, t), slider=key(t, (0, 0), (.72, 0), (.92, 1, 'in'), (1.0, .94), (1.08, 1)), flip=k, lamp=1.0 * bump(t, .1, .62) ** .5, lit=(t < .45) * ss(.12, .2, t) * (1.1 + .3 * np.sin(TAU * 9 * t)), grin=1 - .15 * d, paper=key(t, (0, 0), (.86, 0), (1.02, 1, 'in'), (1.4, 1)))


f.clip('die', 1.4, fn=die, events=[(.24, 'click'), (.45, 'pop'), (.80, 'creak')])
f.hit('head', 'sphere', 2.45, tuple(C - (0, 0, 1.55) - f.sk.pos('head')), 'weak', 'open'); f.hit('head', 'box', (6.1, 6.1, 1.8), (0, 0, .02), 'body'); f.hit('lamp', 'sphere', .55, (0, .4, 0), 'body'); f.hit('head', 'box', (.8, 3.9, 1.1), (3.2, 0, .05), 'body')
f.point('mouth', 'head', tuple(F.M + (0, 0, .5)), model=True); f.point('face', 'head', tuple(C + (0, 0, .7)), model=True); f.point('lamp', 'lamp', tuple(f.sk.pos('lamp') + (0, .5, .4)), model=True)
if __name__ == '__main__': f.main()
