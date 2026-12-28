"""MASS HYSTERIA: five little planets that scream round nothing at all. The nothing is a hole; it pulls. What it swallows goes into their cheeks, and then everybody screams it out again.
Feed it something heavy, or something with a fuse."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f6 import *                                                                                                                 # noqa: F401,F403

f = Foe('masshysteria', 'MASS HYSTERIA', 'Five voices, one nerve.', floor=FLOOR, size=2.2, radius=1.0, height=2.1, tex=1024, pen=.0072, accent='#d85aff', stats=dict(hp=260, speed=1.2), stride=1.2, aim='middle', aimLimit=(20, 10), outline=1., pitch=5, ground=False)
#        radius, skin, shade, light, eye color, mouth (half width, half height as shares), eyes (x, y, size)
PL = [(.315, '#ff5a3a', '#8a1040', '#ffd0a0', '#ffd21a', (.46, .33), (.36, .34, .27)), (.275, '#3aa8ff', '#1c2a9c', '#d8f8ff', '#ff5a9a', (.36, .30), (.38, .32, .30)), (.255, '#86e03a', '#1a7a4a', '#f4ffc0', '#ff7a1a', (.44, .26), (.42, .36, .33)),
      (.245, '#ff78cc', '#8a1a80', '#ffe0f4', '#2ad8d8', (.34, .38), (.36, .34, .28)), (.200, '#ffd22a', '#d0541a', '#fffbc8', '#8a3af0', (.58, .48), (.40, .48, .26))]
RO = .71; ANG = [90 + 72 * k for k in range(5)]


def orbit(k, a, r=1., tilt=1.):
    """Where planet k is after the wheel has turned by a degrees (r = share of the orbit)."""
    q = np.radians(ANG[k] + a); return V3(np.cos(q) * RO * r, np.sin(q) * RO * .94 * r, .20 * np.sin(q * 2 + .6) * tilt * r)


C = [orbit(k, 0) for k in range(5)]
f.bone('root', None, (0, 0, 0)); f.bone('all', 'root', (0, 0, 0)); f.bone('middle', 'all', (0, 0, 0)); f.bone('disk', 'all', (0, 0, 0)); f.bone('disk1', 'all', (0, 0, 0))
f.add('hole', globe((0, 0, 0), (.225, .225, .225), 16, 10), 'hole', 'middle', contact=0)
W1 = np.arange(24) / 24 * TAU; T1, T2 = rot((62, 0, 18)), rot((74, 0, -34))
f.add('ring0', Mesh(*(lambda m: (m.V @ T1.T, m.F, m.st, [q @ T1.T for q in m.lines]))(pipe([(np.sin(a) * .325, 0, np.cos(a) * .325) for a in W1], .030, 5, 24, closed=True, up=(0, 1, 0), flat=2.0))), 'glowA', 'disk', contact=0, line=.5)
f.add('ring1', Mesh(*(lambda m: (m.V @ T2.T, m.F, m.st, [q @ T2.T for q in m.lines]))(pipe([(np.sin(a) * .415, 0, np.cos(a) * .415) for a in W1], .013, 4, 24, closed=True, up=(0, 1, 0), flat=1.8))), 'glowB', 'disk1', contact=0, line=.4)
for k, (r, c, sh, hi, ic, (mw, mh), (ex, ey, er)) in enumerate(PL):
    n = str(k + 1); b = 'planet' + n; o = C[k]; f.bone(b, 'all', o); mc = o + V3(0, -.34, .90) * r; f.bone('mouth' + n, b, mc); sz = lambda x, y: np.sqrt(max(1 - x * x - y * y, .02))      # noqa: E731
    f.add('ball' + n, globe(o, (r, r * (.97, 1.02, .96, 1., 1.)[k], r), 17 if k < 2 else 16, 10), 'skin' + n, b, dens=1.05, contact=0); f.coat('skin' + n, c, shade=sh, hi=hi, shine=.18, glow=.14, dots=.8, **N0)
    A = np.arange(13) / 13 * TAU; rim = [o + r * V3(np.cos(a) * mw, -.30 + np.sin(a) * mh * (1.25 if np.sin(a) < 0 else .8), sz(np.cos(a) * mw, -.30 + np.sin(a) * mh * (1.25 if np.sin(a) < 0 else .8)) * 1.01) for a in A]
    f.add('lip' + n, pipe(rim, r * .072, 4, 13, closed=True, up=(0, 0, 1)), 'lip' + n, 'mouth' + n, contact=.3, line=.8); f.coat('lip' + n, mix(c, '#ffffff', .22) if k != 3 else '#ff2f7a', shade=sh, hi=hi, shine=.5, glow=.18, **N0)
    m = globe((0, 0, 0), (r * mw * .98, r * mh * 1.02, r * .13), 11, 5); f.add('maw' + n, m.at(deg=(16, 0, 0)).at(o + r * V3(0, -.30 - mh * .22, .895)), 'maw', 'mouth' + n, contact=0, line=.3)
    f.add('tong' + n, globe(o + r * V3(0, -.30 - mh * .78, .985), (r * mw * .55, r * mh * .34, r * .09), 9, 5), 'tongue', 'mouth' + n, contact=.2, line=.5)
    if k in (0, 2, 4): q = mw * .55; f.add('teeth' + n, teeth([o + r * V3(x, -.30 + mh * .8 * np.sqrt(1 - (x / mw) ** 2) - .02, sz(x, -.30 + mh * .6) * 1.0) for x in (-q, 0, q)], (4, 0, 2, 0, 3)[k], r * (.15, 0, .24, 0, .17)[k], (0, -1, .1), r * .075, jitter=.12, k=4, sharp=k == 4, shrink=.05), 'tooth', 'mouth' + n, line=.5, contact=.2)
    for s, q in ((-1, 'a'), (1, 'b')): f.eye('eye%s%s' % (n, q), o + r * V3(s * ex, ey, sz(ex, ey) * .90), r * er * (1.12 if (s > 0) == (k % 2 == 0) else .92), b, deg=(-12, s * 16, 0), both=False, iris=ic, pupil=(.26, .5, .2, .3, .24)[k], irisr=(.46, .7, .42, .5, .46)[k], lid=mix(c, sh, .35), lidopen=(34, 26, 52, 40, 48)[k], lidtilt=s * -1 * (16, -14, -6, 10, 12)[k], glow=.55, n=8, dens=1.2, flat=.84)
# ---- what each of them wears on the head
P0, P1, P2, P3, P4 = C; r0, r1, r2, r3, r4 = [q[0] for q in PL]
f.add('volcano', merge(*[turned([(rr * 1.9, -.02), (rr * 1.5, .5 * h), (rr, h), (rr * .55, h * .9), (0, h * .8)][::1] + [], 8, at=P0 + r0 * V3(np.sin(a) * .5, .80, -.10 + np.cos(a) * .3), axis=(np.sin(a) * .5, 1, 0)) for a, rr, h in ((-.9, .040, .10), (.15, .055, .14), (1.2, .036, .08))]), 'skin1', 'planet1', contact=.5, line=.8)
f.add('cap', turned([(r1 * .86, r1 * .52), (r1 * .84, r1 * .66), (r1 * .62, r1 * .90), (r1 * .30, r1 * 1.06), (0, r1 * 1.10)], 12, at=P1, shape=lambda a, y: 1 + .10 * np.sin(a * 5) * (y < r1 * .75)), 'ice', 'planet2', contact=.4, line=.8)
f.add('palm', pipe([P2 + r2 * V3(0, .92, 0), P2 + r2 * V3(.10, 1.20, 0), P2 + r2 * V3(.02, 1.52, 0)], [r2 * .11, r2 * .08, r2 * .07], 6, 5), 'wood', 'planet3', contact=.4, line=.7); f.add('leaves', same([horn(P2 + r2 * V3(.02, 1.50, 0), P2 + r2 * V3(.02 + np.sin(a) * .72, 1.42 + .10 * (i % 2), np.cos(a) * .62), r2 * .19, (0, r2 * .26, 0), 5, 4, .35) for i, a in enumerate(np.arange(6) / 6 * TAU + .3)]), 'leaf', 'planet3', contact=.3, line=.7)
f.add('halo', pipe([P3 + r3 * V3(np.sin(a) * 1.50, .36 + np.sin(a) * .34 + np.cos(a) * .66, np.cos(a) * 1.36) for a in np.arange(20) / 20 * TAU], r3 * .10, 4, 20, closed=True, up=(-.22, 1, -.45), flat=2.2), 'halo', 'planet4', contact=0, line=.6)
f.add('flame', merge(*[flame(P4 + r4 * V3(x, .84, -.05), P4 + r4 * V3(x * 1.9, 1.35 + h, -.35), r4 * w, (r4 * .1, 0, 0), 5, 5, .7) for x, h, w in ((-.38, .1, .24), (0, .55, .32), (.38, .2, .24))]), 'fire', 'planet5', contact=.2, line=.7)
f.bone('tears', 'planet2', P1); f.add('tears', same([globe(P1 + r1 * V3(s * .98, .02 + y, .52), (r1 * .10, r1 * .15, r1 * .10), 6, 4) for s, y in ((-1, .10), (1, .25), (-1.02, -.42), (1.04, -.30))]), 'tear', 'tears', contact=0, line=.6)

f.coat('hole', '#2a0a5a', shade='#0c0220', hi='#b05aff', glow=.75, shine=0, ao=0, crease=0, light=0, dots=.3, **N0); f.coat('glowA', '#ffb03a', shade='#ff3f8a', hi='#ffffff', glow=1., ao=0, crease=0, dots=.4, light=0, **N0); f.coat('glowB', '#d85aff', shade='#7a2aff', hi='#ffffff', glow=1., ao=0, crease=0, light=0, **N0)
f.coat('maw', '#5a0a3a', shade='#2a0422', light=0, ao=.2, glow=.2, **N0); f.coat('tongue', '#ff5a8a', shade='#a01a5a', ao=.2, shine=.4, **N0); f.coat('tooth', '#ffffff', shade='#c0c0f0', glow=.4, ao=.1, **N0); f.coat('ice', '#f4fdff', shade='#8ab4ff', hi='#ffffff', shine=.4, glow=.35, **N0); f.coat('wood', '#c87a3a', shade='#6a2a2a', **N0); f.coat('leaf', '#2ad87a', shade='#0a6a5a', hi='#d0ffb0', glow=.15, **N0)
f.coat('halo', '#ffe08a', shade='#e0703a', hi='#ffffff', glow=.6, ao=.1, **N0); f.coat('fire', '#ff8a1a', shade='#ff3a1a', hi='#fff0a0', glow=1., ao=0, crease=0, light=0, dots=.4, **N0); f.coat('tear', '#d0f8ff', shade='#6ac0ff', glow=.8, shine=.8, ao=0, **N0)
deepen(f, 1.08, *['lid%d%s' % (k, q) for k in range(1, 6) for q in 'ab'])
quiet(f, *['eye%d%s' % (k, q) for k in range(1, 6) for q in 'ab'], *['lid%d%s' % (k, q) for k in range(1, 6) for q in 'ab'])


@f.under
def pattern(t):
    P = t.P; h = t.at('hole'); d = np.arctan2(P[:, 0], P[:, 1]); r = np.hypot(P[:, 0], P[:, 1]); t.fill(h * (np.mod(d * 3 / TAU - r * 7.5, 1) < .30) * ss(.03, .10, r), '#8a2af0'); t.fill(h * (np.mod(d * 3 / TAU - r * 7.5 + .03, 1) < .10) * ss(.05, .12, r), '#ff8af0'); t.fill(h * t.edge(r - .055), '#0a0216')
    a = t.at('glowA'); q = np.linalg.norm(P, axis=1); t.fill(a * t.edge(np.abs(q - .325) - .012), '#fff8d0')
    s = t.at('skin1'); craters(t, s, P0, r0, [((-.75, .1, .65), .055), ((.85, -.45, .3), .070), ((.2, .3, -.95), .10), ((-.8, -.3, -.5), .08), ((.62, .62, .5), .035)], '#b0203a', '#ff9a5a'); t.fill(s * (P[:, 1] > P0[1] + r0 * 1.13), '#ffd23a')
    s = t.at('skin2'); n = t.noise(6, 3, 3); [t.fill(s * t.edge(np.abs(P[:, 1] - P1[1] + .05 * np.sin(P[:, 0] * 22 + i) - y) - .012), '#a8ecff') for i, y in enumerate((-.20, -.09, .03))]; t.fill(s * (n > .62) * (P[:, 1] < P1[1] + .05), '#2ad0c0')
    s = t.at('skin3'); y = P[:, 1] - P2[1] + .10 * (P[:, 0] - P2[0]) + .02 * t.noise(9, 2, 5); t.fill(s * t.bands(y, .118, .38), '#d8f85a'); t.fill(s * t.bands(y + .028, .118, .10), '#2aa04a')
    s = t.at('skin4'); [t.fill(s * t.edge(np.linalg.norm(P - (P3 + r3 * np.asarray(d_) / np.linalg.norm(d_)), axis=1) - w), '#ffc8ec') for d_, w in (((-.8, -.1, .6), .040), ((.85, -.2, .5), .032), ((.5, .8, .3), .045), ((-.3, .3, -.9), .08), ((.7, .2, -.7), .06), ((-.6, -.7, -.2), .05))]
    s = t.at('skin5'); v = np.abs(np.mod(t.noise(7, 2, 11) * 4, 1) - .5); t.fill(s * ss(.07, .03, v), '#ff5a1a'); f_ = t.at('fire'); t.fill(f_ * ss(.62, .36, (P[:, 1] - P4[1]) / r4 - .6), '#ffe04a')


# ================================================================================================ moves
FO = []
def mth(p, k, w=1., h=1.): p.size('mouth%d' % (k + 1), w, h, 1); return p                                                        # noqa: E302
def lid(p, k, a): [p.rot('lid%d%s' % (k + 1, q), a) for q in 'ab']; return p                                                      # noqa: E302


def wheel(p, a, r=1., shake=0., t=0., look=1.):
    """All five on their way round; they always look at the player and lean into the curve."""
    for k in range(5):
        q = orbit(k, a, r) - C[k]; w = np.sin(t * 37 + k * 2.1) * shake; p.move('planet%d' % (k + 1), q[0] + .02 * w, q[1] + .02 * np.cos(t * 41 + k) * shake, q[2]); g = np.radians(ANG[k] + a); p.rot('planet%d' % (k + 1), -10 * np.sin(g) * look, 14 * np.cos(g) * look, 9 * np.sin(g + k) + 7 * w)
    p.rot('disk', 0, 0, 0); return p


def disks(p, a, k=1.): p.turn('disk', rot((9 * np.sin(np.radians(a)), 9 * np.cos(np.radians(a)), 0))); p.turn('disk1', rot((-12 * np.cos(np.radians(a)), 12 * np.sin(np.radians(a)), 0))); p.size('disk', k); p.size('disk1', k); p.rot('middle', 0, 0, -a * 2); return p


def voices(p, u, n=1, base=.75, amp=.35):
    """Never all at the same time: the scream runs round."""
    for k in range(5):
        v = max(0, wave(u, n, -k / 5.)) ** 2; mth(p, k, 1 - .12 * v, base + amp * 2 * v); lid(p, k, -12 * v)
    p.move('tears', y=-.03 * (u * 2 * n % 1.)); return p


def idle(p, t, u, turns=1, n=2): wheel(p, 360 * u * turns); disks(p, 360 * u, 1 + .03 * wave(u, 4)); voices(p, u, n); p.move('root', y=.04 * wave(u, 1)); p.size('middle', 1 + .05 * wave(u, 4)); [lid(p, k, 70 * max(bump((u + .23 * k) % 1., .5, .54), 0) - 12 * max(0, wave(u, n, -k / 5.)) ** 2) for k in range(5)]; return p


f.clip('idle', 4.0, loop=True, fn=idle); f.clip('fly', 2.4, loop=True, fn=lambda p, t, u: (idle(p, t, u, 1, 2), p.rot('all', 14, 0, 6 * wave(u, 1)))); also(f, move='fly')
AP = lambda t: 360 * (key(t, (0, 0), (.8, .25, 'in')) + max(t - .8, 0) * .625 + max(t - .8, 0) ** 2 * 0)                                # noqa: E731


def pullp(p, t, a, k):
    """k = 1: the hole is awake; everybody breathes in with a small round mouth and is pulled flat."""
    wheel(p, a, 1 - .10 * k, .6 * k, t); g = 1 + .75 * k + .10 * np.sin(t * TAU * 5) * k; p.size('middle', g); disks(p, a * 2, 1 + .55 * k + .06 * np.sin(t * TAU * 5) * k); p.rot('middle', 0, 0, -a * 3)
    for i in range(5): mth(p, i, 1 - .42 * k, .75 + .42 * k); lid(p, i, -20 * k); p.size('planet%d' % (i + 1), 1 - .06 * k, 1 - .06 * k, 1 + .26 * k)
    p.move('tears', z=-.05 * k); return p


def pull(p, t, u): k = key(t, (0, 0), (.35, -.35, 'out'), (.8, 1, 'back'), (2., 1)); pullp(p, t, 360 * key(t, (0, 0), (.8, .25, 'in'), (2.0, 2., 'lin') if 0 else (2.0, 2.)), k); p.move('root', z=-.12 * max(-k, 0) * 2)


f.clip('pull', 2.0, fn=pull, events=dict(pull=.80)); f.clip('pullhold', .8, loop=True, fn=lambda p, t, u: pullp(p, u * .8, 360 * u, 1.))


def fullp(p, t, k, a=0.):
    """Cheeks: mouths shut to a line, everybody twice as wide, eyes out."""
    wheel(p, a, 1 + .06 * k, 1.3 * k, t); p.size('middle', 1 - .55 * k); disks(p, a, 1 - .45 * k); w = .03 * np.sin(t * TAU * 9)
    for i in range(5): p.size('planet%d' % (i + 1), 1 + (.34 + w) * k, 1 + (.16 - w) * k, 1 + .22 * k); mth(p, i, 1 - .35 * k, .75 - .62 * k); lid(p, i, -30 * k); [p.size('eye%d%s' % (i + 1, q), 1 + .18 * k) for q in 'ab']
    return p


f.clip('full', 1.0, fn=lambda p, t, u: (fullp(p, t, key(t, (0, 0), (.16, 1, 'back'), (1., 1.12)), 0), p.move('root', y=-.10 * bump(t, .0, .4))), events=dict(gulp=.12))


def scream(p, t, u):
    k = key(t, (0, 1), (.32, 1.3), (.42, 0, 'out')); b = key(t, (.32, 0), (.46, 1, 'out'), (.95, .8), (1.4, 0)); fullp(p, t, max(k, 0), 0) if t < .42 else None
    if t >= .42:
        wheel(p, 0, 1 + .42 * b, 1.0 * b, t); p.size('middle', .45 + .55 * ramp(t, .8, 1.3)); disks(p, 0, .5 + 1.4 * bump(t, .40, 1.1) + .5 * ramp(t, .9, 1.3)); [(mth(p, i, 1 + .10 * b, .75 + (1.05 + .10 * np.sin(t * 50 + i)) * b), lid(p, i, (62 if i in (0, 3) else -34) * b), p.size('planet%d' % (i + 1), 1 + .08 * b, 1 + .24 * b, 1 + .1 * b)) for i in range(5)]


f.clip('scream', 1.4, fn=scream, events=dict(burst=.40))


def pop(p, t, u):                                                                                                                 # it had a fuse: the middle goes, the five are thrown five ways
    k = key(t, (0, .4), (.36, 1.7), (.42, 0)); fullp(p, t, k, 0); b = ramp(t, .40, 1.1) ** .6 if t > .4 else 0.
    if t > .4:
        wheel(p, 0, 1 + 1.3 * b, 0, t); p.size('middle', .004); disks(p, 0, max(.004, 1.6 * bump(t, .38, .75)))
        for i in range(5): g = 1 if i % 2 else -1; p.rot('planet%d' % (i + 1), 360 * b * g, 0, 300 * b * g); mth(p, i, 1, 1.9 - .6 * b); [p.rot('eye%d%s' % (i + 1, q), 20 * np.sin(t * 20 + i), 20 * np.cos(t * 20 + i), 0) for q in 'ab']; p.size('planet%d' % (i + 1), 1 - .35 * ramp(t, .7, 1.1))


f.clip('pop', 1.1, fn=pop, events=dict(burst=.40))
f.clip('spawn', 1.1, fn=lambda p, t, u: (lambda k: (wheel(p, -420 * (1 - k), .05 + .95 * k), disks(p, -700 * (1 - k), .3 + .7 * k + .5 * bump(t, .1, .7)), p.size('middle', .2 + .8 * ramp(t, 0, .3) + .8 * bump(t, .1, .7)), [(p.size('planet%d' % (i + 1), max(.05, k)), mth(p, i, 1, .75 + .9 * bump(t, .5, 1.1))) for i in range(5)]))(key(t, (.15, 0), (.85, 1.06, 'out'), (1.1, 1))))
f.clip('hurt', .25, fn=lambda p, t, u: (idle(p, 0, 0), wheel(p, 0, 1 + .16 * hit(u), 1.5 * hit(u), t), [(mth(p, i, 1, .75 + .9 * hit(u)), lid(p, i, 50 * hit(u))) for i in range(5)], p.rot('all', -10 * hit(u), 0, 14 * hit(u))))


def stun(p, t, u):                                                                                                                # the wheel has lost its middle: each drifts for itself
    wheel(p, 14 * wave(u, 1), 1.10 + .06 * wave(u, 2), 0, t, .3); disks(p, 360 * u, .7 + .08 * wave(u, 2)); p.size('middle', .72 + .06 * wave(u, 3))
    for i in range(5): p.rot('planet%d' % (i + 1), 8 * wave(u, 1, i / 5.), 0, 24 * wave(u, 1, .3 + i / 5.)); mth(p, i, .8, .55 + .15 * wave(u, 2, i / 5.)); [p.rot('eye%d%s' % (i + 1, q), 24 * np.sin(TAU * (u * 2 + i / 5.)), 24 * np.cos(TAU * (u * 2 + i / 5.)), 0) for q in 'ab']


f.clip('stun', 1.6, loop=True, fn=stun)


def taunt(p, t, u):                                                                                                               # the smallest starts, the rest stare at it, then everybody
    a = bump(t, .05, .60) ** .5 if .05 < t < .60 else 0.; b = bump(t, .62, 1.42) ** .5 if .62 < t < 1.42 else 0.; wheel(p, 0, 1 - .05 * a + .10 * b, .9 * b, t); disks(p, 0, 1 + .2 * b); mth(p, 4, 1, .75 + 1. * a + .9 * b); p.size('planet5', 1 + .30 * a + .1 * b)
    for i in range(4): d = C[4] - C[i]; [p.rot('eye%d%s' % (i + 1, q), -np.sign(d[1]) * 26 * a, np.sign(d[0]) * 30 * a, 0) for q in 'ab']; mth(p, i, 1, .75 - .45 * a + .95 * b); lid(p, i, -16 * (a + b))
    lid(p, 4, 60 * a - 10 * b)


f.clip('taunt', 1.5, fn=taunt)


def die(p, t, u):                                                                                                                 # the hole swallows its own choir, one after the other, and hiccups
    disks(p, 900 * u, 1 + .5 * bump(t, 0, .9) - .996 * ramp(t, .95, 1.2)); wheel(p, 200 * u, 1, .8, t)
    for i in range(5):
        o = (4, 2, 0, 3, 1)[i]; k = ramp(t, .10 + .13 * o, .42 + .13 * o); q = orbit(i, 200 * u, 1 - k) - C[i]; p.move('planet%d' % (i + 1), *q); s = max(1 - k, .004); p.size('planet%d' % (i + 1), s, s, s * (1 + 1.2 * np.sin(np.pi * k))); mth(p, i, 1, 1.5); lid(p, i, -34)
    p.size('middle', max(.004, (1 + .6 * ramp(t, .1, .9)) * (1 - ramp(t, 1.05, 1.28)) + .35 * bump(t, .95, 1.10)))


f.clip('die', 1.3, fn=die, events=dict(burst=1.08))
f.hit('middle', 'sphere', .26, (0, 0, 0), 'weak')
for k in range(5): f.hit('planet%d' % (k + 1), 'sphere', PL[k][0] * 1.12, (0, .02, 0))
f.point('mouth', 'middle', (0, 0, .25), model=True); f.point('middle', 'middle', (0, 0, 0), model=True)

if __name__ == '__main__': f.main()
