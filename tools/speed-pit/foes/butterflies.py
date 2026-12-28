"""BUTTERFLIES: the ones one has in the stomach. Seven of them, teal and lime, with teeth all along the edge of the wings, so every flap is a bite. One foe, one flock: it hangs in the air as a loose cloud,
then the seven make ONE BIG MOUTH out of themselves, fly at you and snap. What gets through sits on a hand and nibbles until the hand is shaken. With every wound one butterfly less."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f5 import *                                                                                                                 # noqa: F401,F403

N = 7; MID = V3(0, .62, 0)                                                                                                        # how many, and the middle of the cloud above the origin
AT = [V3(0, 0, 0), V3(-.46, .16, .10), V3(.44, .22, -.06), V3(-.24, -.36, -.10), V3(.30, -.32, .12), V3(-.10, .44, -.14), V3(.72, -.06, .02)]; AT = [MID + a - V3(.09, 0, 0) for a in AT]
f = Foe('butterflies', 'BUTTERFLIES', 'You always get them when you are nervous.', floor=FLOOR, size=1.25, radius=.55, height=1.25, tex=1024, pen=.0032, accent='#5affc8', stats=dict(hp=190, speed=3.2), stride=1.2, aim='', outline=.55, pitch=6, ground=False)
f.bone('root', None, (0, 0, 0)); f.bone('flock', 'root', tuple(MID))
for i, a in enumerate(AT): f.bone('b%d' % i, 'flock', tuple(a)); f.bone('w%dL' % i, 'b%d' % i, tuple(a + (-.014, 0, 0))); f.bone('w%dR' % i, 'b%d' % i, tuple(a + (.014, 0, 0)))
f.bone('maw', 'flock', tuple(MID + (0, 0, .05)))

# one butterfly, pinned open: it looks along +Z with the insides of its wings, the head is up
O = AT[0]
WING = [(-.006, .030), (-.045, .125), (-.120, .195), (-.200, .200), (-.245, .150), (-.235, .075), (-.180, .015), (-.200, -.040), (-.205, -.110), (-.160, -.175), (-.095, -.165), (-.045, -.095), (-.006, -.040)]
edge = [(-.120, .192, .004), (-.200, .196, .004), (-.240, .148, .004), (-.230, .078, .004), (-.182, .018, .004), (-.196, -.042, .004), (-.200, -.108, .004), (-.158, -.170, .004)]
f.add('wing0L', plate(WING, .010, .003, at=tuple(O), dome=.012), 'wing', 'w0L', line=1., contact=.3, dens=1.2)
f.add('fang0L', teeth([tuple(O + e) for e in edge], 7, [.070, .088, .064, .080, .066, .084, .074], (-.35, 0, 1.), .021, k=4), 'tooth', 'w0L', line=.7, contact=.3)
f.add('wing0R', plate([(-x, y) for x, y in WING][::-1], .010, .003, at=tuple(O), dome=.012), 'wing', 'w0R', line=1., contact=.3, dens=1.2)
f.add('fang0R', teeth([tuple(O + (-e[0], e[1], e[2])) for e in edge], 7, [.070, .088, .064, .080, .066, .084, .074], (.35, 0, 1.), .021, k=4), 'tooth', 'w0R', line=.7, contact=.3)
f.add('body0', pipe([tuple(O + q) for q in ((0, .062, .012), (0, .020, .012), (0, -.040, .010), (0, -.100, .004), (0, -.140, -.006))], [.026, .030, .027, .022, .010], 6, 5), 'fuzz', 'b0', line=.8)
f.add('head0', globe(tuple(O + (0, .092, .020)), (.040, .034, .036), 6, 4), 'fuzz', 'b0', line=.8)
f.add('eyes0', merge(*[globe(tuple(O + (s * .027, .104, .044)), (.026, .030, .020), 6, 4) for s in (-1, 1)]), 'eyewhite', 'b0', line=.7, dens=1.6)
f.add('horns0', merge(*[wire([tuple(O + q) for q in ((s * .012, .120, .016), (s * .040, .175, .020), (s * .078, .188, .030), (s * .086, .168, .036))], [.006, .005, .005, .010], 4, 4) for s in (-1, 1)]), 'fuzz', 'b0', line=.6, wobble=.5)
PARTS = [(n, w) for n, w in (('wing0L', 'w%dL'), ('fang0L', 'w%dL'), ('wing0R', 'w%dR'), ('fang0R', 'w%dR'), ('body0', 'b%d'), ('head0', 'b%d'), ('eyes0', 'b%d'), ('horns0', 'b%d'))]
for i in range(1, N): [f.again(n, n.replace('0', str(i)), w % i, pos=tuple(AT[i] - O)) for n, w in PARTS]

f.coat('wing', '#18c8b4', shade='#0a4a8a', hi='#d0fff0', rim='#8affea', shine=.10, glow=.22, grime=0, scuff=0); f.coat('tooth', '#fffbe8', shade='#d0a878', shine=.4, glow=.2, grime=0, scuff=0); f.coat('fuzz', '#4a1a8a', shade='#1c0a4a', hi='#d08aff', rim='#ff7ae0', grime=0, scuff=0)
f.coat('eyewhite', '#fffde0', shade='#c0b060', shine=.6, glow=.4, grime=0, scuff=0)


@f.under
def pattern(t):
    P = t.P - O; w = t.at('wing'); x, y = np.abs(P[:, 0]), P[:, 1]; up = y > .0
    d1 = np.hypot((x - .150) * 1.0, y - .118); d2 = np.hypot(x - .128, (y + .090) * 1.0); rim_ = .030 + .006 * np.sin(np.arctan2(y, x) * 26)
    Q = np.array(WING); Q[:, 0] = -Q[:, 0]; a, b = Q, np.roll(Q, -1, 0); best = np.full(len(P), 9.)
    for p, q in zip(a, b): e = q - p; k = np.clip(((np.stack([x, y], 1) - p) @ e) / (e @ e), 0, 1); best = np.minimum(best, np.hypot(x - p[0] - k * e[0], y - p[1] - k * e[1]))
    t.fill(w * t.edge(best - rim_ * (x > .05)), '#2a1470')
    for d, r in ((d1, .050), (d2, .040)): t.fill(w * t.edge(d - r), '#c8ff3a'); t.fill(w * t.edge(d - r * .66), '#ff3f9a'); t.fill(w * t.edge(d - r * .30), '#2a0a3a')
    for k in range(5): a0 = np.radians(-62 + k * 34); s = x * np.sin(a0) - y * np.cos(a0); t.fill(w * t.line(s, .0022) * (x * np.cos(a0) + y * np.sin(a0) > .02) * (d1 > .055) * (d2 > .045), '#0a5a8a')
    t.fill(t.at('fuzz') * t.bands(P[:, 1], .034, .4) * (P[:, 1] < .05), '#ff9a3a')
    e = t.at('eyewhite'); t.fill(e * t.edge(np.hypot(np.abs(P[:, 0]) - .022, P[:, 1] - .104) - .013) * (P[:, 2] > .045), '#2a0a3a')


# ---- moves: every butterfly gets a place and an attitude; the wings are the jaws (45 = half shut, 88 = shut)
def put(p, i, at, rx=0., ry=0., rz=0., open_=20., size=1.):
    d = V3(*at) - AT[i]; p.move('b%d' % i, *d); p.rot('b%d' % i, rx, ry, rz); p.rot('w%dL' % i, 0, open_, 0); p.rot('w%dR' % i, 0, -open_, 0)
    if size != 1.: p.size('b%d' % i, size)


def flap(u, i, n, lo=-16, hi=66): return lo + (hi - lo) * (.5 + .5 * wave(u, n, i * .37)) ** 1.3


PH = [0, .31, .57, .83, .14, .71, .42]


def cloud(u, i, wide=1., k=1): a = AT[i] - MID; return MID + V3(a[0] + .10 * wave(u, k, PH[i]), a[1] + .09 * wave(u, 2 * k, PH[i] * 2.3), a[2] + .12 * wave(u, k, PH[i] + .25)) * (wide, wide, wide)


def hover(p, t, u): [put(p, i, cloud(u, i), 16 + 8 * wave(u, 1, PH[i]), 22 * wave(u, 1, PH[i] + .4), 12 * wave(u, 1, PH[i] + .1), flap(u, i, 7)) for i in range(N)]


f.clip('idle', 1.5, loop=True, fn=hover)
f.clip('move', .8, loop=True, fn=lambda p, t, u: [put(p, i, MID + (cloud(u, i) - MID) * (.72, .80, 1.5) + (0, 0, -.12 * (i % 3)), 40 + 8 * wave(u, 1, PH[i]), 10 * wave(u, 1, PH[i]), 16 * wave(u, 1, PH[i] + .3), flap(u, i, 4)) for i in range(N)])
f.clip('spawn', 1.0, fn=lambda p, t, u: [put(p, i, MID + (cloud(u, i) - MID) * k + V3(np.sin(a), 0, np.cos(a)) * .5 * k * (1 - k) + (0, -.55 * (1 - k), 0), 16, 300 * (1 - k), 0, flap(u, i, 6), max(.02, min(1, k * 1.2))) for i in range(N) for k in [float(ramp(u, .04 * i, .62 + .05 * i))] for a in [PH[i] * TAU + 5 * u]], events=dict(land=.8))
f.clip('hurt', .25, fn=lambda p, t, u: [put(p, i, MID + (cloud(0, i) - MID) * (1 + .5 * bump(u, 0, 1.0001)), 16 - 50 * bump(u, 0, 1.0001), 22 * wave(0, 1, PH[i] + .4), 12 * wave(0, 1, PH[i] + .1) + 50 * bump(u, 0, 1.0001) * (1 if i % 2 else -1), flap(0, i, 7)) for i in range(N)])
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: [put(p, i, MID + (cloud(u, i) - MID) * (1.25, .55, 1.25) + (0, -.26 + .07 * wave(u, 2, PH[i]), 0), 52 + 14 * wave(u, 2, PH[i]), 170 * wave(u, 1, PH[i]), 40 * wave(u, 2, PH[i] + .2), 20 + 34 * wave(u, 3, PH[i])) for i in range(N)])


def ring(i, r, spin=0.):
    """Seven in a circle: a mouth of wings. Every one stands with its head outward."""
    a = i / N * TAU + spin; return MID + V3(np.sin(a) * r, np.cos(a) * r, .04), -np.degrees(a)


ORDER = [0, 5, 2, 6, 4, 3, 1]                                                                                                     # who takes which place in the mouth: the nearest one


def mouth(p, t, u, r, spin, k, shut, tremble=0., lean=0.):
    for q, i in enumerate(ORDER):
        at, rz = ring(q, r, spin); c = cloud(0, i); s = (-1) ** q; put(p, i, c * (1 - k) + at * k + V3(.012 * np.sin(t * 70 + i * 2), .012 * np.sin(t * 61 + i), 0) * tremble, 16 * (1 - k) - lean * k, 22 * wave(0, 1, PH[i] + .4) * (1 - k), 12 * wave(0, 1, PH[i] + .1) * (1 - k) + ((rz + 180) % 360 - 180) * k, flap(0, i, 7) * (1 - k) + shut * k + tremble * 7 * np.sin(t * 55 + i))


f.clip('tell_bite', .95, fn=lambda p, t, u: mouth(p, t, u, .40 + .06 * ramp(u, .3, .8), 0, float(key(t, (0, 0), (.42, 1, 'back'), (.95, 1))), -22, ramp(u, .4, .55) * ramp(u, 1, .93)))


def snap(p, t, u):
    k = float(key(t, (0, 1), (.42, 1), (.80, 0))); mouth(p, t, u, float(key(t, (0, .46), (.10, .50, 'out'), (.20, .17, 'in'), (.42, .20), (.80, .4))), 0, k, float(key(t, (0, -22), (.12, -30), (.20, 80, 'in'), (.26, 40), (.32, 84), (.42, 30), (.80, 0))), 0., float(key(t, (0, 0), (.2, 34), (.8, 0)))); p.move('flock', z=float(key(t, (0, 0), (.20, .22, 'in'), (.80, 0))))


f.clip('do_bite', .8, fn=snap, events=dict(strike=.20))
f.clip('nibble', .8, loop=True, fn=lambda p, t, u: [put(p, i, MID + V3(np.sin(a) * r, .13 * np.cos(i * 2.1) + .03 * wave(u, 2, PH[i]), np.cos(a) * r), 24, np.degrees(a) + 180, 20 * wave(u, 1, PH[i]), 30 + 54 * (wave(u, 4, PH[i]) > 0) * abs(wave(u, 4, PH[i])) ** .5) for i in range(N) for a in [i / N * TAU + .5 * wave(u, 1, PH[i])] for r in [.17 + .04 * wave(u, 2, PH[i])]])
f.clip('taunt', 1.4, fn=lambda p, t, u: [put(p, i, (cloud(0, i) * (1 - k) + (MID + V3(np.sin(a) * .42, .42 - .14 * j, np.cos(a) * .42)) * k), 16, 0, 0, flap(u, i, 6)) for j, i in enumerate(ORDER) for k in [ramp(u, 0, .25) * ramp(u, 1, .75)] for a in [j / N * TAU + u * TAU]])
f.clip('die', 1.1, fn=lambda p, t, u: [put(p, i, MID + (cloud(0, i) - MID) * (1 + .9 * ramp(u, 0, .4)) + (.05 * np.sin(t * 9 + i), .10 * bump(u, 0, .3) - (MID[1] + AT[i][1] - MID[1] - .06) * ramp(u, .12, .95), 0), 16 + 74 * ramp(u, .1, .8), 420 * u * (1 if i % 2 else -1) * .39, 30 * np.sin(t * 12 + i) * (1 - u), 40 + 40 * np.sin(t * 26 + i * 2) * (1 - u), 1 - .75 * ramp(u, .8, 1)) for i in range(N)], events=dict(land=.95))

for i in range(N): f.hit('b%d' % i, 'sphere', .235, (0, .01, 0))
f.hit('maw', 'sphere', .30, (0, 0, -.05))
f.point('mouth', 'maw', (0, 0, 0)); f.point('mid', 'flock', (0, 0, 0))

if __name__ == '__main__': f.main()
