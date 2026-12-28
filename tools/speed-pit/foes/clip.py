"""PAPER CLIPPER: one long striped wire and a snapping clamp for a head. The wire bends itself into a crab, a snake or a crane, the head slides along it to the place where a head belongs. The hot pink pin is his hat. Hit while he bends = a knot.
The 36 bones of the wire hang on the root side by side; wire_() lays them along 37 points and stretches each one to fit, so every animal is just a list of points."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f10 import *                                                                                                                # noqa: F401,F403
from _f1b import short, put
from foekit_anim import _ortho

manyhits()
f = Foe('clip', 'PAPER CLIPPER', 'He bends into anything. He never helps.', floor=FLOOR, size=2.2, radius=.85, height=2.2, tex=1024, pen=.0095, accent='#ff8a3a', stats=dict(hp=190, speed=3.2), stride=1.2, aim='', outline=1.15, pitch=8)
N = 36; D = .38; X0 = -N * D / 2; WY = .10; W = ['w%d' % i for i in range(N)]; f.bone('root', None, (0, 0, 0))
for i, b in enumerate(W): f.bone(b, 'root', (X0 + i * D, WY, 0))
H0 = V3(0, 1.45, 0); f.bone('head', 'root', tuple(H0)); f.bone('jaw', 'head', tuple(H0 + (0, 0, -.26))); f.bone('pin', 'head', tuple(H0 + (.02, .20, -.14))); f.bone('earL', 'head', tuple(H0 + (-.25, .14, .06))); f.bone('earR', 'head', tuple(H0 + (.25, .14, .06)))

# ---- the wire: candy stripes, round ends
R0 = .078; f.add('wire', pipe([(X0 - .02, WY, 0), (-X0 + .02, WY, 0)], R0, 7, N * 4 + 1), 'wire', Chain(W, (-X0, WY, 0), .7), line=.9, contact=0, dens=.85)


# ---- the clamp: two bent plates of spotted tin that meet in a rolled lip, sharp little teeth, a dark throat
def shell(s): 
    """Upper (1) or lower (-1) half: from the middle of the back over the edge down to the lip."""
    prof = np.array([(-.285, .0), (-.300, .10), (-.285, .205), (-.215, .245), (.05, .190), (.30, .100), (.44, .050)])                # z, y
    def g(u, v): z = np.interp(v, np.linspace(0, 1, 7), prof[:, 0]); y = np.interp(v, np.linspace(0, 1, 7), prof[:, 1]); w = .50 - .02 * np.cos(v * np.pi) * 0 - .04 * (v < .2); return np.stack([H0[0] + (u - .5) * 2 * w * s, H0[1] + s * y, H0[2] + z], 1)      # noqa: E306
    return sheet(g, 5, 12, .055, zones=('tin', 'tin'))


f.add('top', merge(shell(1), pipe([H0 + (-.50, .062, .455), H0 + (.50, .062, .455)], .055, 8, 3).zoned('steel')), 'tin', 'head', contact=.4); f.add('bot', merge(shell(-1), pipe([H0 + (-.50, -.062, .455), H0 + (.50, -.062, .455)], .055, 8, 3).zoned('steel')), 'tin', 'jaw', contact=.4)
f.add('maw', merge(plate([(-.20, -.20), (.36, -.01), (.36, .01), (-.20, .20)], .86, .02).at(tuple(H0 + (0, 0, 0)), (0, -90, 0))), 'maw', 'head', line=.4, contact=0)
TX = np.linspace(-.42, .42, 6); f.add('teethU', merge(*[horn(H0 + (x, .045, .455), H0 + (x, -.085, .49), .062, n=4, rows=2, flat=.7) for x in TX]), 'tooth', 'head', line=.3, contact=0, dens=2.); f.add('teethD', merge(*[horn(H0 + (x + .084, -.045, .445), H0 + (x + .084, .080, .455), .058, n=4, rows=2, flat=.7) for x in TX[:-1]]), 'tooth', 'jaw', line=.3, contact=0, dens=2.)

# ---- the two handles stand up like ears, an eye in each
EC = H0 + (-.288, .56, .10)
a = np.linspace(-np.pi * .5 - .28, -np.pi * 2.5 + .28, 15); LP = [H0 + (-.20, .17, .10), H0 + (-.23, .27, .10)] + [EC + (np.cos(q) * .252, np.sin(q) * .268, 0) for q in a] + [H0 + (-.345, .27, .10), H0 + (-.375, .15, .10)]
f.eye('eyeL', tuple(EC + (0, 0, .015)), .196, 'earL', deg=(-2, -5, 0), flat=.80, iris='#35d07a', pupil=.36, irisr=.66, white='#fffdf0', lid='#ff8a1f', lidopen=30, low='#ff8a1f', lowopen=46, lidtilt=-10, glow=.35, n=14, dens=1.5); f.get('eyeL').contact = 0; puffy(f, k=1.13)
for z in ('lidL', 'lowL'): c = f.coats_[z]; c.shine = 0; c.line = .5; c.ao = .2; c.dots = .2; c.solid = 0; c.light = 0
f.add('earL', pipe(LP, .040, 6, 27, cap='flat'), 'steel', 'earL', line=.8, contact=.3); f.mirror('earL')

# ---- the pin
PN = H0 + (.02, .20, -.14); f.add('pin', merge(turned([(0, .0), (.030, .0), (.030, .10), (0, .10)], 6).zoned('steel'), turned([(0, .10), (.165, .10), (.180, .13), (.165, .165), (.095, .185), (.078, .26), (.082, .40), (.115, .47), (.185, .49), (.195, .53), (.165, .575), (0, .585)], 14, edge=40)).at(tuple(PN), (-20, 0, -9)), 'hot', 'pin', line=.9, contact=.2, dens=1.4)

f.coat('wire', '#fff0d2', shade='#fff0d2', hi='#ffffff', light=0, ao=0, crease=0, dots=0, solid=0, glow=.14, line=.8, **N0); f.coat('tin', '#ff8a1f', shade='#9c2a4a', hi='#ffe2a0', shine=.35, dots=.7, **N0); f.coat('steel', '#dfe6ff', shade='#5a58b8', hi='#ffffff', shine=.8, **N0); f.coat('maw', '#5a0a3a', shade='#2a0424', light=0, ao=.2, **N0)
f.coat('tooth', '#fffbe8', shade='#fff3d8', hi='#ffffff', light=0, ao=0, crease=0, solid=0, dots=0, glow=.25, **N0); pink(f, 'hot', shine=.5)


@f.under
def pattern(t):
    P = t.P; m = t.at('wire'); a = np.arctan2(P[:, 1] - WY, P[:, 2]) / TAU; k = np.mod((P[:, 0] - X0) / .42 + a, 1); t.fill(m * (k < .46), '#2f62f0'); t.fill(m * (k > .40) * (k < .46), '#16268a'); t.fill(m * (a > .16) * (a < .34) * (k > .5), '#ffffff')
    q = P - H0; z = t.at('tin'); u, v = q[:, 0] / .20, (q[:, 2] + .3) / .20; o = np.mod(np.floor(v), 2) * .5; t.fill(z * (np.hypot(np.mod(u + o, 1) - .5, np.mod(v, 1) - .5) < .27) * (np.abs(q[:, 1]) > .05), '#fff2d0')


@f.over
def drawings(t): lids(t, f, color='#ff8a1f', lines=(34.,), low=True)


# ---- the wire on its points
def wire_(p, Q):
    Q = np.asarray(Q, float); e = V3(1, 0, 0); R = np.eye(3)
    for i, b in enumerate(W):
        d = Q[i + 1] - Q[i]; n = max(np.linalg.norm(d), 1e-3); R = short(R @ e, d) @ R; p.move(b, *(Q[i] - p.sk.pos(b))); p.turn(b, R); p.size(b, n / D, 1, 1)
    p._w = None; return p


def at_(Q, s): s = np.clip(s, 0, N); return np.array([np.interp(s, np.arange(N + 1), Q[:, k]) for k in range(3)])                  # noqa: E302


class An:
    """One animal at one moment: 37 points, where the head sits on the wire (s) and how far off it, its attitude."""

    def __init__(self, Q, s, off, att=(0, 0, 0)): self.Q, self.s, self.off, self.att = np.asarray(Q, float), s, V3(*off), V3(*att)

    def mix(self, o, k, lag=0., kh=None):
        w = np.clip(k * (1 + lag) - lag * np.abs(np.arange(N + 1) - N / 2) / (N / 2), 0, 1)[:, None] if lag else k; h = k if kh is None else kh; return An(self.Q + (o.Q - self.Q) * w, lerp(self.s, o.s, h), lerp(self.off, o.off, h), lerp(self.att, o.att, h))


def show(p, A, jaw=0., ears=0., blink_=0., y=0., cross=0., look_=(0, 0), pin=0., head=(0, 0, 0)):
    wire_(p, A.Q); p.move('root', y=y); put(p, 'head', at_(A.Q, A.s) + A.off + V3(0, y, 0)); p.face('head', None, *(A.att + V3(*head))); p.rot('jaw', jaw * .62); p.rot('head', -jaw * .38); p.rot('earL', -4 * ears, 0, 16 * ears); p.rot('earR', -4 * ears, 0, -16 * ears); [(p.rot('lid' + q, 70 * blink_), p.rot('low' + q, -30 * blink_)) for q in 'LR']; [p.rot('eye' + q, look_[1], look_[0] + s * cross) for q, s in (('L', 1), ('R', -1))]; p.rot('pin', 0, 0, pin); return p


# ---- crab: a claw, four legs of doubled wire, a claw
CF = dict(FL=(-1.22, .085, .62), BL=(-1.12, .085, -.72), BR=(1.12, .085, -.72), FR=(1.22, .085, .62))


def claw(s, w, op=1., r=.30, yaw=0., up=0.):
    """Five points of an open hook in front of the wrist w; op = 1 wide open, 0 shut. From the wrist outward to the tip."""
    A = [(.12, .16), (.34, .42), (.24, .84), (-.10, .98), (-.30, .72)] if op is None else None; g = lerp(V3(.10, .30, .46, .52, .30), V3(.06, .36, .62, .70, .62), op); o = lerp(V3(.20, .28, .06, -.16, -.22), V3(.22, .38, .30, .04, -.24), op); R = rot((up, s * yaw, 0)); return [w + R @ V3(s * o[k], .02 * k, g[k] * 1.25) for k in range(5)]


def crab(feet=None, y=0., cl=None, cr=None, op=(1., 1.), tilt=0., x=0., z=0., att=(0, 0, 0), up=(-48., -48.), high=0., yaw=(18, 18), roll=0.):
    """feet = offsets by name; cl, cr = where the left and right wrist are; op = how open the claws are."""
    c = V3(x, 1.02 + y, z); b = lambda px, py, pz: c + V3(px, py + px * np.sin(np.radians(roll)) + pz * -np.sin(np.radians(tilt)), pz)                                                                    # noqa: E731
    h = [b(-.40, -.02, .30), b(-.44, .04, -.10), b(0, .16, -.12), b(.44, .04, -.10), b(.40, -.02, .30)]; Q = [None] * 37; cl = V3(-1.10, .92, 1.05) if cl is None else cl; cr = V3(1.10, .92, 1.05) if cr is None else cr
    for k, (n, i) in enumerate((('FL', 9), ('BL', 14), ('BR', 19), ('FR', 24))):                                                    # a leg is a long loop of the wire, as at the end of a paper clip
        g = V3(*CF[n]) + V3(*(feet or {}).get(n, (0, 0, 0))); m = (h[k] + h[k + 1]) / 2; o = g - m; o[1] = 0; o /= max(np.linalg.norm(o), 1e-6); sd = V3(-o[2], 0, o[0]) * .135 * (1 if n[1] == 'L' else -1) * (-1 if n[0] == 'F' else -1); kn = m + (g - m) * .58; kn[1] = max(c[1] + .34 + high, g[1] + .55); Q[i] = kn + sd; Q[i + 1] = g + sd; Q[i + 2] = g - sd; Q[i + 3] = kn - sd
    for j, k in zip((8, 13, 18, 23, 28), range(5)): Q[j] = h[k]
    for s, w, i0, st, j in ((-1, cl, 5, -1, 0), (1, cr, 31, 1, 1)):
        sh = b(s * .30, .10, .44); el = (sh + w) / 2 + V3(s * .42, .22, -.05); Q[i0 + (2 if s < 0 else -2)] = sh; Q[i0 + (1 if s < 0 else -1)] = el; Q[i0] = w; hk = claw(s, w, op[j], yaw=yaw[j], up=up[j])
        for k in range(5): Q[i0 + st * (k + 1)] = hk[k]
    return An(Q, 18, (0, .30, .12), V3(tilt * .5, 0, roll) + V3(*att))


def spin_(n, r, y, c, a0=0., turns=1., r1=None, y1=None): k = np.linspace(0, 1, n); a = a0 + TAU * turns * k; rr = lerp(r, r if r1 is None else r1, k); yy = lerp(y, y if y1 is None else y1, k); return [V3(c[0] + np.cos(x) * q, w, c[1] + np.sin(x) * q) for x, q, w in zip(a, rr, yy)]


# ---- snake: coils, a neck like an S, the head at the end
def snake(u=0., hd=(0, 1.50, .42), tight=1., att=(0, 0, 0), neck=1., sway=0.):
    co = spin_(28, 1.02 * (.86 if tight > 1 else 1), .085, (0, -.25), 2.4, 2.35, .50, .46 + .10 * tight); b = co[-1]; h = V3(*hd); out = []
    for i in range(1, 10): k = i / 9; q = b + (h - b) * k; q = q + V3(.34 * np.sin(TAU * k) * neck + sway * np.sin(np.pi * k), .10 * np.sin(np.pi * k), .30 * np.sin(TAU * k + .3) * neck * (1 - k) ** .3); out.append(q)
    out[-1] = h; return An(co + out, N, (0, .02, .22), att)


def slither(u, L=1.8, A=.42):
    s = np.arange(N + 1) / N; z = -3.3 + 3.9 * np.clip(s / .78, 0, 1); a = TAU * (z / L + u); x = A * np.sin(a) * np.clip(1.15 - 1.0 * np.clip((s - .62) / .30, 0, 1), 0, 1) * np.clip(.35 + s * 3, 0, 1); Q = np.stack([x, np.full(N + 1, .085), z], 1); k = np.clip((s - .74) / .26, 0, 1); r = k * k * (3 - 2 * k)
    Q[:, 1] += 1.15 * r; Q[:, 2] += .18 * np.sin(np.pi * k) + .16 * k; Q[:, 0] += .10 * np.sin(TAU * u) * r; return An(Q, N, (0, .02, .22), (4, 7 * np.sin(TAU * u + .6), 0))


# ---- crane: two long legs, wings, a tail, the neck of a question mark
def crane(fl=(0, 0, 0), fr=(0, 0, 0), y=0., z=0., hd=(0, 2.62, .52), wing=0., att=(0, 0, 0), lean=0., nk=1., flap=0.):
    fl, fr = V3(*fl), V3(*fr); c = V3(0, 1.62 + y, z); q = lambda *v: c + rot((lean, 0, 0)) @ V3(*v); FL = V3(-.36, .085, .05) + fl; FR = V3(.36, .085, .05) + fr; hl, hr = q(-.17, -.06, .02), q(.17, -.06, .02)                                       # noqa: E731
    kl = (hl + FL) / 2 + V3(-.02, .05, -.42); kr = (hr + FR) / 2 + V3(.02, .05, -.42); o = V3(.09, .02, .05); up = .95 * wing
    Q = [FL + (.13, 0, .46), FL + (0, .0, -.06), (FL + kl) / 2 + V3(0, 0, -.04), kl, hl, hr, kr, FR + (.06, .02, -.06), FR + (.16, 0, .46), FR + (-.13, 0, .44), FR + (-.05, .02, -.03), kr - o, hr - o * V3(1, -1, 2)]
    w = lambda s: [q(s * (.55 - .12 * wing), .26 + .62 * up, -.18), q(s * (1.18 - .30 * wing), .10 + 1.35 * up + flap, -.62), q(s * (.66 - .16 * wing), -.10 + .75 * up, -.85)]                                                 # noqa: E731
    Q += w(1) + [q(.07, .02, -.50), q(0, .20, -1.22)] + [q(-.07, .02, -.50)] + w(-1)[::-1]; Q += [q(-.06, .10, -.05), q(0, -.16, .34)]; h = V3(*hd); b = q(0, -.02, .66); n = N + 1 - len(Q)
    for i in range(n): k = i / (n - 1); v = b + (h - b) * k; v = v + V3(0, 0, .26 * np.sin(TAU * k) * nk + .06 * np.sin(np.pi * k)); Q.append(v)
    return An(Q, N, (0, .02, .22), att)


# ---- a knot: a pretzel in three dimensions, the head hangs out of it upside down
def knot(u=0., r=.52, w=0.):
    a = TAU * 2 * np.arange(N + 1) / (N * 1.02) + .3; k = 1.5; R = r * (1 + .42 * np.cos(k * a)); Q = np.stack([R * np.cos(a) * 1.15, .80 + R * np.sin(a) * .98, r * .62 * np.sin(k * a)], 1); M = rot((4 * np.sin(TAU * u), 6 * np.sin(TAU * u + 1), 9 * np.sin(TAU * u) + w)); Q = (Q - (0, .80, 0)) @ M.T + (0, .80, 0); Q[0] += (-.55, .25, .25); Q[-1] += (.62, .30, .10); Q[-2] += (.28, .16, .05); return An(Q, 15.2, (0, -.05, .42), (12, 10 * np.sin(TAU * u), 168 + 8 * np.sin(TAU * u + .8)))


def straight(top=5.0, z=0., bend=0., y0=.05, wob=0., s=N - 1.5): k = np.arange(N + 1) / N; Q = np.stack([wob * np.sin(k * 9), y0 + (top - y0) * k, z + bend * k * k], 1); return An(Q, s, (0, 0, .20), (0, 0, 0))


def spring_(t, a, hz=5., d=7.): return float(np.sin(TAU * hz * (t - a)) * np.exp(-d * (t - a))) if t > a else 0.                    # noqa: E302   the ringing of a wire that has just been bent


# ---- crab clips
def crabidle(p, t, u):
    s = wave(u, 2); k = bump(u, .55, .80); show(p, crab(None, .03 * s, V3(-1.10, .92 + .05 * wave(u, 1), 1.05), V3(1.10, .92 + .05 * wave(u, 1, .4), 1.05), (1 - .8 * (bump(u, .20, .28) + bump(u, .31, .39)), 1 - .8 * (bump(u, .62, .70) + bump(u, .73, .81))), att=(2 * s, 11 * wave(u), 7 * k)), jaw=5 + 5 * s, ears=.2 * s, blink_=bump(u, .42, .48) + bump(u, .90, .96), look_=(10 * wave(u), 0), pin=4 * wave(u, 1, .2))


for n in ('idle', 'crab'): f.clip(n, 1.6, loop=True, fn=crabidle)


def crabwalk(p, t, u):
    d = {}
    for n, ph in (('FL', 0), ('BR', .08), ('FR', .5), ('BL', .58)): z, y, _ = stride(u, 1.2, .30, .52, ph); d[n] = (0, y, z)
    s = wave(u, 2, .1); show(p, crab(d, .05 + .05 * s, V3(-1.12, 1.02 + .08 * s, 1.10 + .10 * wave(u)), V3(1.12, 1.02 + .08 * s, 1.10 - .10 * wave(u)), (.7 + .3 * wave(u, 2), .7 - .3 * wave(u, 2)), roll=5 * wave(u), att=(6, 0, -3 * wave(u))), jaw=10 + 8 * s, ears=.25 * s, pin=6 * wave(u))


for n in ('move', 'crabwalk'): f.clip(n, .6, loop=True, fn=crabwalk, events=[(.02, 'step'), (.32, 'step')])


def armed(a, b=0., op=(1., 1.), y=0.):
    """Claws: a = raised high and wide, b = shot out together 1.8 m in front."""
    L = lambda s: lerp(lerp(V3(s * 1.10, .92, 1.05), V3(s * 1.02, 2.0, .22), a), V3(s * .30, 1.05, 1.62), b)                          # noqa: E731
    return crab(dict(FL=(-.08 * a, 0, .12 * a), FR=(.08 * a, 0, .12 * a)), .12 * a - .14 * b + y, L(-1), L(1), op, tilt=-14 * a + 12 * b, z=-.16 * a + .20 * b, up=(-48 - 20 * a + 48 * b, -48 - 20 * a + 48 * b), yaw=(18 - 30 * a - 8 * b, 18 - 30 * a - 8 * b), att=(-4 * a, 0, 0))


f.clip('tellpinch', .6, fn=lambda p, t, u: (lambda a, c: show(p, armed(a, 0, (1.15 - 1.1 * c, 1.15 - 1.1 * c)), jaw=26 * ss(.2, .45, t), ears=.5 * a, look_=(0, 6), pin=8 * tremor(t, .3, .62, 12)))(key(t, (0, 0), (.10, -.12, 'out'), (.32, 1, 'back'), (.6, 1)), bump(t, .30, .40) + bump(t, .42, .52)))
f.clip('pinch', .8, fn=lambda p, t, u: (lambda a, b, o: show(p, armed(a, b, (o, o)), jaw=key(t, (0, 26), (.14, 34), (.18, 0, 'in'), (.8, 5)), ears=.5 * a - .5 * b, blink_=.6 * bump(t, .15, .45)))(key(t, (0, 1), (.05, 1.08), (.16, 0, 'in')), key(t, (.03, 0), (.16, 1, 'in'), (.42, .92), (.8, 0, 'ease')), key(t, (0, 1.15), (.12, 1.15), (.17, -.05, 'in'), (.40, .0), (.55, 1, 'back'), (.8, 1))), events=dict(strike=.16, clack=.17))


# ---- from one animal to the next: the wire whips straight through, rings for a moment
def bend(A, B, sec, hop=.45, h1=0., h2=0.):
    def fn(p, t, u):
        k = key(t, (0, 0), (.12, -.10, 'out'), (.45, 1.0, 'in')) if t < .45 else 1.; r = spring_(t, .45, 6., 11.) * (1 - ss(sec - .16, sec, t)); X = A(t).mix(B(t), k, .0 if t > .44 else .25, ss(.10, .44, t)); X.Q = X.Q + (V3(0, .16, .10) * r) * np.sin(np.arange(N + 1) * 1.3)[:, None]; w = bump(t, .10, .46); X.Q[:, 1] = np.maximum(X.Q[:, 1], .085)
        show(p, X, jaw=10 + 30 * w + 14 * r, ears=.8 * r - .3 * w, y=hop * w, head=(0, 360 * ss(.12, .44, t) if h1 else 0, 14 * r), blink_=.5 * w, pin=20 * r)
    return fn


f.clip('crabsnake', .7, fn=bend(lambda t: crab(), lambda t: snake(), .7, .5, 1), events=dict(clack=.45)); f.clip('snakecrane', .7, fn=bend(lambda t: snake(), lambda t: crane(), .7, .3, 1), events=dict(clack=.45)); f.clip('cranecrab', .7, fn=bend(lambda t: crane(), lambda t: crab(), .7, .35, 1), events=dict(clack=.45))


# ---- snake
def snakeidle(p, t, u): s = wave(u); k = bump(u, .5, .9); show(p, snake(u, (.16 * s, 1.50 + .06 * wave(u, 2), .42 + .06 * wave(u, 2, .2)), att=(2 * wave(u, 2), 9 * s, -10 * s), sway=.08 * s), jaw=6 + 22 * (bump(u, .55, .63) + bump(u, .66, .74)), ears=.2 * wave(u, 2), blink_=.18 + .7 * bump(u, .30, .37), look_=(-9 * s, 0), pin=6 * s)      # noqa: E302


f.clip('snake', 1.6, loop=True, fn=snakeidle); f.clip('snakemove', .8, loop=True, fn=lambda p, t, u: show(p, slither(u), jaw=8 + 6 * wave(u, 2), ears=.2 * wave(u, 2), blink_=.15, look_=(-6 * np.sin(TAU * u + .6), 0), pin=8 * wave(u)))


def coil(a): return snake(0, lerp(V3(0, 1.50, .42), V3(.10, 1.42, -.72), a), 1 + 1.2 * a, (-8 * a, 0, 0), 1 + .9 * a)             # noqa: E302
f.clip('telllunge', .7, fn=lambda p, t, u: (lambda a: show(p, coil(a), jaw=8 + 34 * ss(.25, .5, t), ears=-.7 * a, look_=(0, -4 * a), pin=10 * tremor(t, .38, .72, 12), head=(0, 0, 3 * tremor(t, .38, .72, 12))))(key(t, (0, 0), (.10, -.12, 'out'), (.42, 1, 'back'), (.7, 1))))      # noqa: E305


def lunge(p, t, u):
    b = key(t, (0, 0), (.04, -.05), (.18, 1, 'in'), (.38, .94), (.9, 0, 'ease')); A = coil(1.).mix(snake(), ss(.40, .9, t)); k = np.arange(N + 1) / N; q = A.Q[8]; e = V3(0, .92, 3.0); L = np.stack([lerp(q[i], e[i], np.clip((k - .25) / .75, 0, 1)) for i in range(3)], 1); L[:9] = A.Q[:9]; L[:, 1] = L[:, 1] + .16 * np.sin(np.pi * np.clip((k - .25) / .75, 0, 1)); r = spring_(t, .18, 7., 9.)
    L[:, 0] += .16 * r * np.sin(k * 16); B = An(L, N, (0, .02, .22), (4, 0, 0)); X = A.mix(B, b); X.Q[:, 1] = np.maximum(X.Q[:, 1], .085); show(p, X, jaw=key(t, (0, 42), (.15, 52), (.19, 0, 'in'), (.30, 6), (.36, 0), (.9, 6)), ears=-.7 * (1 - ss(.2, .6, t)), blink_=.5 * bump(t, .17, .5), pin=26 * r)


f.clip('lunge', .9, fn=lunge, events=dict(strike=.18, clack=.19))


# ---- crane
def craneidle(p, t, u): k = bump(u, .45, .75); s = wave(u); show(p, crane(fl=(0, .42 * k, .10 * k), y=.02 * wave(u, 2), hd=(0, 2.62 + .05 * wave(u, 2, .2), .52), wing=.04 + .05 * wave(u, 2), att=(6, 26 * key(u, (0, 0), (.12, 1, 'ease'), (.38, 1), (.48, -1, 'ease'), (.80, -1), (.92, 0, 'ease'), (1, 0)), 10 * k)), jaw=4 + 16 * bump(u, .84, .94), blink_=bump(u, .10, .16) + bump(u, .44, .50) + bump(u, .82, .88), ears=.15 * s, pin=5 * s)      # noqa: E302


f.clip('crane', 1.6, loop=True, fn=craneidle)


def cranewalk(p, t, u):
    zl, yl, _ = stride(u, 1.6, .62, .56, 0); zr, yr, _ = stride(u, 1.6, .62, .56, .5); g = lambda w: .20 * (np.mod(w * 2, 1) - .5) if np.mod(w * 2, 1) < .7 else .20 * (.2 - (np.mod(w * 2, 1) - .7) / .3 * .7); s = wave(u, 2)      # noqa: E731   the head stays behind, then jerks forward, as a pigeon's does
    show(p, crane((0, yl, zl), (0, yr, zr), .04 * s, 0, (0, 2.58 + .04 * s, .62 - g(u)), wing=.10 + .10 * s, flap=.08 * s, lean=6 + 2 * s, att=(8, 0, 4 * wave(u))), jaw=6 + 5 * s, ears=.2 * s, pin=8 * s)


f.clip('cranewalk', 1.0, loop=True, fn=cranewalk, events=[(.02, 'step'), (.52, 'step')])


def reach(a, b=0., y=0.): return crane(y=.10 * a - .34 * b + y, z=-.12 * a + .10 * b, hd=lerp(lerp(V3(0, 2.62, .52), V3(0, 3.02, -.22), a), V3(0, .42, 1.72), b), wing=1.0 * a + .25 * b, lean=-13 * a + 30 * b, att=(-6 * a + 58 * b, 0, 0), nk=lerp(1 + .5 * a, .25, b))                                  # noqa: E302


f.clip('tellpeck', .7, fn=lambda p, t, u: (lambda a: show(p, reach(a), jaw=30 * ss(.2, .45, t) * (1 - .8 * bump(t, .46, .54)), ears=.5 * a, look_=(0, 12 * a), pin=8 * tremor(t, .4, .72, 12)))(key(t, (0, 0), (.10, -.12, 'out'), (.42, 1, 'back'), (.7, 1))))
f.clip('peck', .9, fn=lambda p, t, u: (lambda a, b, r: show(p, reach(a, b), jaw=key(t, (0, 30), (.14, 38), (.19, 0, 'in'), (.32, 0), (.40, 20), (.46, 0), (.9, 4)), ears=.5 * a - .8 * r, blink_=.6 * bump(t, .16, .5), pin=24 * r, head=(0, 0, 12 * r)))(key(t, (0, 1), (.05, 1.05), (.18, 0, 'in')), key(t, (.04, 0), (.18, 1, 'in'), (.46, .96), (.9, 0, 'ease')), spring_(t, .19, 7, 9)), events=dict(strike=.18, clack=.19))


# ---- the knot
def tangle(p, t, u): k = key(t, (0, 0), (.20, 1.12, 'in'), (.30, .94, 'out'), (.5, 1)); X = crab().mix(knot(0), k, .3 if t < .2 else 0, ss(0, .2, t)); show(p, X, jaw=40 * bump(t, .02, .5) + 22 * ss(.3, .5, t), cross=20 * ss(.1, .3, t), y=.35 * bump(t, 0, .24), ears=.6 * bump(t, .1, .5), pin=30 * bump(t, .1, .5))                             # noqa: E302


f.clip('tangle', .5, fn=tangle, events=dict(clack=.20))
f.clip('knot', 1.4, loop=True, fn=lambda p, t, u: show(p, knot(u, w=3 * wave(u, 4)), jaw=22 + 9 * wave(u, 2), cross=20 + 4 * wave(u, 4), look_=(12 * np.sin(TAU * 2 * u), 12 * np.cos(TAU * 2 * u)), blink_=bump(u, .4, .47), ears=.5 + .2 * wave(u, 2), pin=8 * wave(u, 2)))


def untangle(p, t, u): k = key(t, (0, 0), (.14, -.18, 'out'), (.34, 1.10, 'in'), (.44, .95, 'out'), (.6, 1)); r = spring_(t, .34, 6, 9) * (1 - ss(.46, .6, t)); X = knot(0).mix(crab(), k, 0, ss(.12, .36, t)); X.Q = X.Q + (V3(0, .14, 0) * r) * np.sin(np.arange(N + 1) * 1.3)[:, None]; show(p, X, jaw=22 * (1 - k) + 20 * bump(t, .3, .5), cross=20 * (1 - ss(.1, .3, t)), y=.45 * bump(t, .10, .40), ears=.7 * r, pin=20 * r)      # noqa: E302


f.clip('untangle', .6, fn=untangle, events=dict(clack=.34))

# ---- the rest
f.clip('hurt', .25, fn=lambda p, t, u: (p.rot('head', -14 * hit(u), 0, 10 * hit(u)), p.rot('jaw', 22 * hit(u)), [p.rot('lid' + q, 66 * hit(u)) for q in 'LR'], p.rot('earL', 0, 0, 14 * hit(u)), p.rot('earR', 0, 0, -14 * hit(u)), p.rot('pin', 0, 0, 16 * hit(u)), p.move('root', z=-.05 * hit(u))))
f.clip('stun', 1.4, loop=True, fn=lambda p, t, u: show(p, crab(dict(FL=(-.25, 0, .1), FR=(.25, 0, .1), BL=(-.25, 0, 0), BR=(.25, 0, 0)), -.36 + .03 * wave(u, 2), V3(-1.25, .22, 1.0), V3(1.25, .22, 1.0), (.5 + .2 * wave(u), .5 - .2 * wave(u)), roll=7 * wave(u), att=(14 + 8 * wave(u, 1, .25), 0, 12 * wave(u)), up=(0, 0)), jaw=22 + 8 * wave(u, 2), look_=(18 * np.sin(TAU * u), 18 * np.cos(TAU * u)), ears=.5 * wave(u, 1, .3), blink_=.2, pin=14 * wave(u)))


def taunt(p, t, u):                                                                                                               # bends into a question mark, the head is its dot; then he pretends he never asked
    a = np.linspace(0, 1, N + 1); q = np.array([(-.62, 2.35), (-.60, 2.75), (-.22, 3.08), (.25, 3.05), (.60, 2.72), (.52, 2.25), (.14, 1.95), (0, 1.62), (0, 1.30)]); C = np.stack([np.interp(a, np.linspace(0, 1, 9), q[:, 0]), np.interp(a, np.linspace(0, 1, 9), q[:, 1]) - .1, 0 * a], 1); r = spring_(t, .30, 5, 6) * (1 - ss(.9, 1., t)); X = An(C, N, (0, -.72, .1), (0, 0, 16 * np.sin(TAU * 1.6 * t) * bump(t, .3, 1.0))); k = key(t, (0, 0), (.08, -.1), (.30, 1, 'in'), (.95, 1), (1.18, 1.0 - 1.06, 'in'), (1.4, 0)); Y = crab().mix(X, k, 0, float(np.clip(k, 0, 1))); Y.Q[:, 0] += .10 * r * np.sin(a * 7)
    show(p, Y, jaw=6 + 20 * bump(t, .40, .60) + 20 * bump(t, .62, .82), ears=.8 * bump(t, .3, 1.), blink_=.5 * bump(t, .3, 1.0), pin=20 * r)


f.clip('taunt', 1.4, fn=taunt, events=[(.30, 'clack'), (1.18, 'clack')])


def die(p, t, u):                                                                                                                 # for once in his life perfectly straight: up like a flagpole, then he tips over; the head comes down after him and the pin after the head
    k = key(t, (0, 0), (.08, -.12, 'out'), (.24, 1, 'in')) if t < .24 else 1.; f_ = key(t, (0, 0), (.42, 0), (.86, 1, 'in'), (.95, .965, 'out'), (1.03, 1, 'in'), (1.4, 1)); r = spring_(t, .24, 7, 7) + .6 * spring_(t, .86, 8, 9); S = straight(4.6, s=N - 1.); X = crab().mix(S, k, .2 if t < .22 else 0, ss(.05, .24, t)); a = np.radians(90 * f_ * .985)
    if t > .24: L = X.Q[:, 1] - .05; X.Q = np.stack([.10 * r * np.sin(np.arange(N + 1) * .5), .085 + L * np.cos(a), -1.9 * f_ + L * np.sin(a)], 1)
    show(p, X, jaw=36 * bump(t, .1, .5) + 30 * ss(.86, .95, t) * (1 - .8 * ss(1.0, 1.1, t)), ears=.8 * bump(t, .2, .8) - .9 * ss(.9, 1.0, t), cross=18 * ss(.86, .9, t), blink_=.95 * ss(1.12, 1.24, t), pin=20 * r)
    if t > .60: y = key(t, (.60, 0), (.74, .75, 'out'), (1.04, -.02, 'in'), (1.14, .16, 'out'), (1.24, 0, 'in'), (1.4, 0)); b = p.where('head'); g = lerp(V3(0, 4.1 - 3.8 * ss(.42, .9, t) ** 2, 2.0 * ss(.42, .9, t)), V3(.15, .32, 2.25), ss(.7, 1.04, t)); w = ss(.60, .72, t); put(p, 'head', lerp(b, V3(g[0], max(g[1], .32) + y, g[2]), w)); p.face('head', None, 0, 300 * ss(.62, 1.04, t) + 60 * ss(1.04, 1.24, t), 26 * bump(t, .7, 1.1)); p.rot('head', -4)
    if t > .70: q = ss(.70, 1.30, t); p.move('pin', .75 * q, 1.9 * 4 * q * (1 - q) * .42 - .42 * q, .15 * q); p.rot('pin', 560 * q, 0, 90 * q)


f.clip('die', 1.4, fn=die, events=dict(clack=.24, land=.86, step=1.04, ting=1.30))


def spawn(p, t, u):                                                                                                               # a straight wire falls out of the dark, sticks, sings, and decides to be a crab
    y = key(t, (0, 7.), (.26, -.40, 'in'), (.36, -.30, 'out'), (.60, -.30), (1.1, 0)); r = spring_(t, .26, 8, 6) * (t < .72); k = key(t, (0, 0), (.62, 0), (.70, -.10), (.88, 1.08, 'in'), (.98, .96, 'out'), (1.1, 1)); S = straight(4.4, s=N - 1.); S.Q[:, 0] += .20 * r * (np.arange(N + 1) / N) ** 1.5; S.Q[:, 1] += y; C = crab(); X = S.mix(C, k, 0, ss(.66, .90, t)); show(p, X, jaw=10 + 24 * bump(t, .26, .6) + 20 * bump(t, .84, 1.05), cross=10 * bump(t, .26, .6), ears=.8 * r + .6 * bump(t, .85, 1.05), blink_=.7 * bump(t, .5, .66), pin=16 * r)


f.clip('spawn', 1.1, fn=spawn, events=dict(land=.26, clack=.88), floor=None)
f.hit('pin', 'sphere', .27, (0, .36, -.10), 'weak'); f.hit('head', 'box', (1.10, 1.16, .84), (0, .28, .08), 'soft')
for i in range(1, N, 2): f.hit('w%d' % i, 'sphere', .27, (0, 0, 0))
f.point('mouth', 'head', tuple(H0 + (0, 0, .52)), model=True); f.point('pin', 'pin', tuple(PN + (0, .42, -.12)), model=True)
if __name__ == '__main__': f.main()
