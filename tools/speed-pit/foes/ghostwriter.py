"""GHOST WRITER: the ink that was never signed. A fountain pen from the tail up: gold nib, ring, a body of wet ink, the cap for a hat; reading glasses, and round the neck the endless scroll of what he wrote for others.
Proud of: his handwriting. Hit: glasses and cap jump, he blots. When he dives and the nib sticks in the floor, he pulls at his own tail with both hands."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3b import *                                                                                                                # noqa: F401,F403

f = Foe('ghostwriter', 'GHOST WRITER', 'Wrote every hit you know. Ask him about it.', floor=3, size=1.9, radius=.45, height=2.1, tex=2048, pen=.0076, accent='#b8ff2e', stats=stats('ghostwriter'), stride=0, aim='head', aimLimit=(45, 25), outline=1.1, pitch=8, ground=False)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, 1.00, 0)); f.bone('body', 'hips', (0, 1.10, 0)); f.bone('head', 'body', (0, 1.36, .03)); f.bone('jaw', 'head', (0, 1.42, .06)); f.bone('cap', 'head', (0, 1.66, .02)); f.bone('specs', 'head', (0, 1.53, .24))
f.bone('tail0', 'hips', (0, .94, 0)); f.bone('tail1', 'tail0', (0, .74, -.045)); f.bone('tail2', 'tail1', (0, .56, -.045)); f.bone('nib', 'tail2', (0, .40, -.01))
SL, EL, HL = V3(-.25, 1.22, .0), V3(-.50, 1.00, -.04), V3(-.44, 1.02, .24)
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + S_, 'body', SL * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('hand' + S_, 'fore' + S_, HL * m); f.bone('brow' + S_, 'head', (s * .10, 1.63, .22)); f.bone('hem' + S_, 'hips', (s * .24, .84, 0))
f.bone('hemF', 'hips', (0, .84, .24)); f.bone('hemB', 'hips', (0, .84, -.24))
SA = [(-.13, 1.25, -.20), (-.26, 1.20, -.46), (-.34, 1.02, -.70), (-.44, .92, -.96), (-.50, .98, -1.18)]; SB = [(.12, 1.24, .20), (.17, 1.08, .315), (.19, .86, .37), (.20, .64, .36)]
for i in range(3): f.bone('sa%d' % i, 'body' if not i else 'sa%d' % (i - 1), SA[i]); f.bone('sb%d' % i, 'body' if not i else 'sb%d' % (i - 1), SB[i])

# ---- ink
S = Sculpt(res=.0125, zone='ink', bone='body')
S.add(tube([(0, .38, .000), (0, .52, -.022), (0, .68, -.038), (0, .86, -.020), (0, 1.04, .0), (0, 1.20, .010)], [.052, .066, .098, .165, .225, .235], 20)).pair(ell((-.185, 1.215, -.01), (.125, .100, .125), (0, 0, 18)), .06)
S.add(ell((0, 1.18, -.09), (.19, .17, .15)), .06).add(ell((0, 1.525, .035), (.255, .250, .225)), .05, 'ink', 'head').pair(ell((-.150, 1.395, .130), (.095, .085, .090)), .05, 'ink', 'head').add(ell((0, 1.320, .150), (.150, .075, .115), (8, 0, 0)), .03, 'ink', 'jaw')
S.cut(extrude((0, 1.378, .25), [(-.135, -.024), (-.085, .020), (0, .034), (.085, .020), (.135, -.024), (.080, -.032), (0, -.024), (-.080, -.032)], .125, .008), .010, 'maw', 'head')
f.sculpt('body', S, tris=2900, weights=Soft(.035), maxedge=.10, wobble=lambda V: .10 + .15 * ss(1.0, .6, V[:, 1]), dens=1.05)


def hang(V):                                                                                                                      # skirt: hips, and the four corners of the hem
    x, y, z = V.T; k = ss(.98, .78, y); a = np.arctan2(x, z); w = {n: np.maximum(np.cos(a - q), 0) ** 2 for n, q in (('hemF', 0), ('hemR', np.pi / 2), ('hemB', np.pi), ('hemL', -np.pi / 2))}; o = {n: k * v for n, v in w.items()}; o['hips'] = 1 - k; return o


DR = np.random.default_rng(7).uniform(.0, 1., 9)


def skirt(u, v):                                                                                                                  # a gown of ink that runs out in drops
    a = TAU * u; r = .238 + .135 * v ** 1.3 + .022 * v * np.sin(a * 9); d = np.interp(np.mod(u * 9, 9), np.arange(10), np.r_[DR, DR[0]]); y = 1.02 - v * (.34 + .11 * np.cos(a * 9) * ss(.3, 1., v) + .16 * (d - .5) * v); return np.stack([np.sin(a) * r, y, np.cos(a) * r * .94 - .015], -1)


f.add('skirt', sheet(skirt, 54, 6, .020, close_u=True, zones=('under', 'ink')), 'ink', hang, wobble=lambda V: .5 * ss(.95, .6, V[:, 1]), line=.9, contact=.3)
drop = lambda p, r, l: turned([(0, -l * .5), (r * .7, -l * .38), (r, -l * .12), (r * .72, l * .15), (r * .25, l * .42), (0, l * .62)], 9).at(p)       # noqa: E731
f.add('drops', same([drop((np.sin(a) * .375, y, np.cos(a) * .35 - .015), .024, .10) for a, y in ((.38, .545), (2.45, .53), (-1.05, .54), (-2.5, .55))]), 'ink', 'hips', wobble=.6, line=.8)

# ---- the pen: nib, ring, cap with clip
NB = turned([(0, 0), (.010, .006), (.040, .090), (.082, .205), (.100, .285), (.090, .345), (.060, .400), (0, .405)], 14, zones=['drop', 'gold', 'gold', 'gold', 'gold', 'gold', 'gold'], edge=60)
f.add('nib', NB.at(scale=(1., 1., .62)).at((0, .0, .055), (-8, 0, 0)), 'gold', 'nib', line=.9, contact=.4, dens=1.3); f.add('ringA', turned([(.050, -.035), (.074, -.030), (.078, .0), (.074, .030), (.050, .035)], 14, zones=['band', 'gold', 'gold', 'band']).at((0, .430, -.008), (-8, 0, 0)), 'band', 'tail2', line=.8)
CM = rot((-10, 0, -13)); CP = V3(0, 1.690, .005)
f.add('cap', turned([(0, -.03), (.205, -.03), (.236, -.018), (.238, .022), (.226, .030), (.226, .052), (.238, .060), (.238, .118), (.226, .128), (.222, .30), (.208, .40), (.172, .475), (.110, .520), (.060, .532), (.058, .556), (.034, .574), (0, .578)], 22, zones=['band', 'gold', 'gold', 'gold', 'band', 'gold', 'gold', 'gold', 'resin', 'resin', 'resin', 'resin', 'resin', 'gold', 'gold', 'gold'], edge=62).at(CP, R=CM), 'resin', 'cap', line=.9, contact=.5)
f.add('clip', merge(pipe([CP + CM @ V3(*q) for q in ((.03, .470, .120), (.045, .490, .205), (.055, .43, .262), (.062, .25, .276), (.066, .12, .268))], [.030, .034, .032, .026, .022], 6, 9, flat=.5, up=(0, .3, 1)), globe(CP + CM @ V3(.066, .098, .270), .036, 9, 6)), 'gold', 'cap', line=.8, dens=1.2)

# ---- face: tired eyes, reading glasses low on them, a mouth that has read everything
f.eye('eyeL', (-.108, 1.560, .215), .102, 'head', deg=(0, -5, 0), white='#fffbe6', iris='#b8ff2e', pupil=.34, irisr=.54, lid='#5a48ea', lidopen=42, lidtilt=8, low='#4a38d0', lowopen=38, glow=.55, dens=1.5, n=14)
f.add('browL', pipe([(-.018, 1.672, .262), (-.095, 1.700, .262), (-.195, 1.668, .200), (-.240, 1.620, .13)], [.012, .024, .022, .006], 6, 7), 'band', 'browL', line=.7, contact=0, wobble=.2); f.mirror('browL')
f.add('glassL', merge(ring((-.112, 1.520, .325), .108, .0125, 20, 5, (80, -8, 0)), wire([(-.216, 1.530, .305), (-.266, 1.555, .15), (-.268, 1.565, .02)], .009, 4, 4)), 'gold', 'specs', line=.7, contact=0, dens=1.2); f.mirror('glassL'); f.add('bridge', wire([(-.012, 1.535, .336), (0, 1.548, .340), (.012, 1.535, .336)], .010, 5, 4), 'gold', 'specs', line=.7)
f.add('keys', same([turned([(0, -.022), (.017, -.022), (.020, .0), (.017, .010), (0, .012)], 8).at(p, (12, 0, 0)) for p in ((-.075, 1.345, .230), (-.038, 1.342, .252), (0, 1.341, .260), (.038, 1.342, .252), (.075, 1.345, .230))]), 'key', 'jaw', line=.7, contact=.4, dens=1.3)

# ---- noodle arms, long fingers that end in drops
f.add('armL', pipe([SL + (.05, -.01, 0), SL + (-.03, -.02, 0), (SL + EL) / 2, EL, (EL + HL) / 2, HL], [.075, .072, .052, .056, .062, .040], 8, 12), 'ink', Chain(['armL', 'foreL', 'handL'], tuple(HL + (0, 0, .2)), .8), wobble=.15); f.mirror('armL')
S = Sculpt(res=.0085, zone='ink', bone='handL'); S.add(ell(HL + (0, -.005, .045), (.052, .036, .062)))
for a, m, b in (((-.034, -.01, .085), (-.050, -.030, .150), (-.056, -.115, .175)), ((-.004, -.01, .095), (-.006, -.030, .175), (-.008, -.135, .200)), ((.028, -.01, .085), (.040, -.030, .150), (.046, -.110, .172)), ((.045, -.01, .035), (.085, -.022, .075), (.092, -.075, .100))): S.add(tube([HL + a, HL + m, HL + b], [.024, .020, .013], 10), .012)
f.sculpt('handL', S, tris=380, weights='handL', dens=1.1); f.mirror('handL')

# ---- the scroll
W = .085
def strip(Q, side):                                                                                                               # noqa: E302
    Q = np.asarray(Q, float)

    def g(u, v): q = np.stack([np.interp(v, np.linspace(0, 1, 40), curve(Q, 40)[:, k]) for k in range(3)], -1); sd = np.asarray(side(v)); sd = sd / np.linalg.norm(sd, axis=-1, keepdims=True); return q + sd * ((u - .5) * 2 * W)[..., None]
    return g


f.add('collar', sheet(lambda u, v: np.stack([np.sin(TAU * u) * (.215 + .045 * np.sin(v * np.pi)), 1.205 + .115 * v + .035 * np.cos(TAU * u) * -1, np.cos(TAU * u) * (.205 + .045 * np.sin(v * np.pi)) + .005], -1), 20, 3, .016, close_u=True), 'paper', 'body', line=.9, contact=.5)
f.add('scrollA', sheet(strip(SA, lambda v: np.stack([.25 + 0 * v, 1 - .3 * v, .35 * v], -1)), 2, 12, .012), 'paper', Chain(['sa0', 'sa1', 'sa2'], SA[-1], .8), wobble=lambda V: .6 * ss(-.2, -1., V[:, 2]), line=.9); f.add('scrollB', sheet(strip(SB, lambda v: np.stack([1 + 0 * v, .15 * (1 - v), -.25 + 0 * v], -1)), 2, 9, .012), 'paper', Chain(['sb0', 'sb1', 'sb2'], SB[-1], .8), wobble=lambda V: .5 * ss(1.1, .7, V[:, 1]), line=.9)
f.add('rollB', turned([(0, -.10), (.026, -.10), (.034, -.095), (.034, .095), (.026, .10), (0, .10)], 10).at((.205, .625, .365), (0, 0, 90)), 'paper', 'sb2', wobble=.4, line=.9)

f.coat('ink', '#3a2ad2', shade='#150a5c', hi='#a9b4ff', rim='#c07aff', shine=.40, scuff=0, grime=0, dots=.8, ao=.8); f.coat('under', '#1c0f6a', shade='#0c0538', light=0, scuff=0, grime=0); f.coat('maw', '#5c0e78', shade='#28063c', light=0, scuff=0, grime=0); f.coat('gold', '#ffd23a', shade='#c0661a', hi='#fffbd6', shine=.6, scuff=.05, grime=0); f.coat('drop', ACID, shade='#6ad01e', hi='#ffffff', glow=.8, shine=.5, ao=0, crease=0, scuff=0, grime=0)
f.coat('band', '#2a1258', shade='#12062c', hi='#8a6cf0', shine=.5, scuff=0, grime=0); f.coat('resin', '#d8246e', shade='#6e0c4e', hi='#ffb0d0', shine=.45, scuff=.05, grime=0); f.coat('paper', '#fff8e4', shade='#c3a4d4', hi='#ffffff', shine=.03, scuff=0, grime=.05, dots=.7); f.coat('key', '#fffbe6', shade='#b8a0d8', hi='#ffffff', shine=.4, scuff=0, grime=0)
for q in ('lidL', 'lidR'): f.coat(q, '#5a48ea', shade='#2a1a9a', hi='#c0c6ff', scuff=0, grime=0, ao=.2, dots=.4)
for q in ('lowL', 'lowR'): f.coat(q, '#4a38d0', shade='#2a1a9a', hi='#a9b4ff', scuff=0, grime=0, ao=.2, dots=.4)


@f.under
def pattern(t):
    x, y, z = t.P.T; c = t.at('resin'); p = (t.P - CP) @ CM; a = np.arctan2(p[:, 0], p[:, 2]); n = t.noise(4.2, 3, 5); q = np.sin(a * 2 + p[:, 1] * 16 + 9 * n); t.fill(c * ss(.55, .62, q), '#ff6aa4'); t.fill(c * ss(.93, .95, q), '#ffd9e8'); t.fill(c * ss(-.80, -.86, q), '#8a1060')      # marbled like an old pen
    k = t.at('ink'); w = t.noise(3.2, 2, 11); t.fill(k * ss(.62, .64, w + .22 * ss(1., .55, y) - .08), '#2c1cb4'); t.fill(k * t.at('body') * t.edge(np.hypot(x * .8, y - 1.46) - .10) * 0, '#5a48ea')


@f.over
def ink_(t):
    x, y, z = t.P.T; m = t.at('gold') * t.at('nib') * (z > .035); t.fill(m * t.edge(np.abs(x) - .0035) * (y > .012) * (y < .225), '#5a2408'); t.fill(m * t.edge(np.hypot(x, y - .235) - .017), '#3a1406'); t.fill(m * t.line(np.hypot(x, (y - .30) * 1.6) - .058, .0035) * (y > .27), '#a8561a'); t.fill(t.at('gold') * t.at('nib') * t.edge(y - .062 - .010 * np.sin(x * 160)), '#2c1cb4')
    # the scroll: lines of a hand nobody can read, one struck out in green, blots
    def page(cv):
        rng = np.random.default_rng(3)
        for i in range(9):
            v = 40 - i * 9.6; u = -44.
            while u < 40: w = rng.uniform(7, 17); q = np.linspace(0, 1, 9); h = rng.uniform(1.2, 2.9); cv.brush([(u + w * k, v + h * np.sin(k * 22 + i) * (1 if j % 2 else .5)) for j, k in enumerate(q)], .95, '#3a2ad2', taper=(0, .3)); u += w + 4.
            if i in (2, 6): cv.brush([(-42, v + 1), (0, v - 1.5), (42, v + 1)], 1.7, '#e8246e')
        cv.put(cv.mask(ellipse((22, -12), 7, 6)), '#3a2ad2'); cv.put(cv.mask(ellipse((31, -17), 2.4, 2)), '#3a2ad2')
    Q = curve(np.array(SA), 5); [t.decal((Q[i] + Q[i + 1]) / 2, np.cross(Q[i + 1] - Q[i], (.25, 1, 0)), .30, page, up=(.2, 1, 0), on='scrollA', depth=.05, back=True) for i in range(4)]
    Q = curve(np.array(SB), 3); [t.decal((Q[i] + Q[i + 1]) / 2, (.25, .10, 1), .30, page, up=(-.1, 1, 0), on='scrollB', depth=.06, back=True) for i in range(2)]
    c = t.at('collar'); a = np.arctan2(x, z); r = np.mod(y / .024, 1); t.fill(c * t.edge(np.abs(r - .5 + .22 * np.sin(a * 60)) * .024 - .0022) * (np.sin(a * 9) > -.55), '#3a2ad2')
    # wet lights on the ink, tear streaks
    for s in (-1, 1): t.stroke([(s * .150, 1.440, .25), (s * .160, 1.390, .235), (s * .152, 1.330, .22)], .010, '#150a5c', on='ink', taper=(.1, 1)); t.stroke([(s * .075, 1.448, .28), (s * .070, 1.425, .28)], .008, '#150a5c', on='ink')
    for q in ([(-.205, 1.02, .16), (-.245, .90, .20), (-.262, .78, .235)], [(.10, 1.0, .235), (.125, .88, .285), (.135, .78, .315)], [(.24, 1.0, -.02), (.29, .88, -.02), (.32, .76, -.02)]): t.stroke(q, .011, '#a9b4ff', on='skirt', taper=(.6, 1))
    t.stroke([(-.215, 1.60, .10), (-.235, 1.52, .09), (-.232, 1.44, .10)], .012, '#a9b4ff', on='ink', taper=(.5, 1))


# ---- moves
SW = [(['sa0', 'sa1', 'sa2'], 1.5, .22, 1.), (['sb0', 'sb1', 'sb2'], 1.9, .22, .9), (['hemL', 'hemR', 'hemF', 'hemB'], 2.2, .24, .9), ('cap', 4., .22, .5)]
RL, RR_ = V3(-.42, 1.06, .30), V3(.42, 1.06, .30)                                                                                 # hands hang in front, like in every ghost story


def hands(p, l=RL, r=RR_, wl=(0, 0, 0), wr=(0, 0, 0), pl=(-1, -.7, -.3), pr=(1, -.7, -.3)): p.turn('handL', rot(wl)); p.turn('handR', rot(wr)); p.ik('armL', 'foreL', 'handL', V3(*l), pl, flat=False); p.ik('armR', 'foreR', 'handR', V3(*r), pr, flat=False); return p


def tail(p, a, b=None, c=None, n=0., side=0.):
    """Bends the pen: minus = nib comes forward and up."""
    b = a if b is None else b; c = b if c is None else c; p.rot('tail0', a, 0, side); p.rot('tail1', b, 0, side * .8); p.rot('tail2', c, 0, side * .6); p.rot('nib', n); return p


def hem(p, a): p.rot('hemF', -a); p.rot('hemB', a); p.rot('hemL', 0, 0, -a); p.rot('hemR', 0, 0, a); return p                          # opens the gown


def lids(p, a, b=0.): p.rot('lidL', a); p.rot('lidR', a); p.rot('lowL', -b); p.rot('lowR', -b); return p


def idle(p, t, u):
    b = wave(u); p.move('root', y=.10 + .035 * b); p.rot('body', 4 + 2 * wave(u, 1, .2), 5 * wave(u, 1, .1), 2 * wave(u, 1, .3)); p.rot('head', 4 + 3 * wave(u, 1, .4), 7 * wave(u, 1, .3), 4 * wave(u, 1, .15)); p.rot('jaw', 5 + 3 * wave(u, 2)); tail(p, 6 + 5 * wave(u, 1, .1), -10 + 7 * wave(u, 1, .22), -14 + 9 * wave(u, 1, .34), 0, 5 * wave(u, 1, .5)); hem(p, 3 + 4 * wave(u, 1, .25)); lids(p, 6 + 60 * bump(u, .70, .76)); q = .03 * wave(u, 1, .15); hands(p, RL + (0, q, 0), RR_ + (0, -q, .02), (8 * wave(u, 1, .3), 0, 0), (8 * wave(u, 1, .8), 0, 0))
    k = ramp(u, .30, .38) * (1 - ramp(u, .52, .60)); p.move('specs', y=.035 * k); p.move('browL', y=.018 * k); p.move('browR', y=.018 * k); p.rot('sa0', 0, 8 * wave(u, 1, .1), 6 * wave(u, 2)); p.rot('sa1', 0, 14 * wave(u, 1, .95), 8 * wave(u, 2, .85)); p.rot('sa2', 0, 18 * wave(u, 1, .8), 10 * wave(u, 2, .7))


f.clip('idle', 2.4, loop=True, fn=idle, follow=SW[1:])


def move(p, t, u):                                                                                                             # swims through the air, the pen writes one long wave behind him
    b = wave(u); p.move('root', y=.10 + .03 * b); p.rot('hips', 16, 0, 3 * b); p.rot('body', 8, 4 * b, 3 * wave(u, 1, .1)); p.rot('head', -18, -4 * b, -3 * b); p.rot('jaw', 8); tail(p, 14 + 10 * wave(u, 1, .1), 12 + 16 * wave(u, 1, .25), 10 + 20 * wave(u, 1, .4), 0, 0); hem(p, 6 + 5 * wave(u, 2)); p.rot('hemB', 10); hands(p, (-.50, 1.02 + .05 * b, .06), (.50, 1.02 - .05 * b, .06), (-10, 0, 0), (-10, 0, 0)); lids(p, 0); p.rot('sa0', 0, 10 * wave(u, 1, .1), 10); p.rot('sa1', 0, 18 * wave(u, 1, .95), 0); p.rot('sa2', 0, 22 * wave(u, 1, .8), 0)


f.clip('move', 1.0, loop=True, fn=move, follow=SW[1:])


def spawn(p, t, u):                                                                                                            # a blot on the floor stands up and puts itself in order
    y = key(t, (0, .06), (.12, .05), (.42, 1.28, 'out'), (.62, .93), (.80, 1.03), (1., 1)); w = key(t, (0, 1.9), (.12, 2.0), (.42, .72, 'out'), (.62, 1.08), (.80, .98), (1., 1)); p.size('root', w, y, w); p.move('root', y=key(t, (.12, 0), (.5, .16), (1., .10))); tail(p, 6 - 20 * bump(t, .3, .8), -10 + 24 * bump(t, .4, .9), -14); hands(p, lerp(RL, (-.62, 1.50, .1), bump(t, .2, .75)), lerp(RR_, (.62, 1.50, .1), bump(t, .2, .75)), (-60 * bump(t, .2, .75), 0, 0), (-60 * bump(t, .2, .75), 0, 0)); p.rot('jaw', 5 + 22 * bump(t, .3, .8)); lids(p, key(t, (.4, 70), (.55, -16), (.9, 0))); hem(p, 26 * bump(t, .3, .7)); p.move('cap', y=.22 * bump(t, .40, .70)); p.rot('head', -12 * bump(t, .3, .8))


f.clip('spawn', 1.05, fn=spawn, events=[(.12, 'drip'), (.42, 'pop')], follow=SW)


def hurt(p, t, u): k = hit(u); p.move('root', y=.10 + .03 * k, z=-.07 * k); p.rot('body', -14 * k, 9 * k, 6 * k); p.rot('head', -12 * k, -14 * k, 14 * k); p.rot('jaw', 5 + 24 * k); p.move('specs', y=.10 * k, z=.05 * k); p.rot('specs', 0, 0, -26 * k); p.move('cap', y=.12 * k); p.rot('cap', 0, 0, 20 * k); lids(p, 50 * k); tail(p, 6 - 26 * k, -10 - 18 * k, -14); hem(p, 3 + 24 * k); hands(p, lerp(RL, (-.66, 1.36, .14), k), lerp(RR_, (.60, 1.24, .20), k), (-50 * k, 0, 0), (-50 * k, 0, 0))     # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):                                                                                                             # the nib sticks in the floor; both hands on his own tail, he pulls, twice in a loop, and his face gets longer
    g = max(bump(u, .06, .40), bump(u, .54, .90)); w = np.sin(TAU * 2 * u); p.move('root', y=-.13); p.rot('root', 4 * w, 0, 5 * wave(u)); tail(p, 10 * g, -8 * g, 0); p.move('hips', y=-.20 + .20 * g);  p.rot('body', 30 - 22 * g, 0, 4 * wave(u, 1, .1)); p.rot('head', 12 - 30 * g, 0, 9 * wave(u, 1, .3)); p.rot('jaw', 10 + 18 * g); lids(p, 34 * g + 6, 20 * g); hem(p, 20 + 8 * w)
    p.move('specs', y=-.045, z=.02); p.rot('specs', 0, 0, 14); p.rot('cap', 0, 0, -14 + 8 * wave(u, 1, .2)); A = p.where('tail1'); N = V3(0, .27, 0); lay(p, ['tail1', 'tail2', 'nib'], np.array([A, lerp(A, N, .55), N, (0, -.12, .02)]), (0, 0, .055)); q = p.where('hips'); hands(p, q + (-.17, -.30 + .10 * g, .40), q + (.17, -.30 + .10 * g, .40), (40, 30, 0), (40, -30, 0), (-1, .1, -.1), (1, .1, -.1))


f.clip('stun', 1.7, loop=True, fn=stun, events=[(.40, 'tug'), (1.25, 'tug')], follow=SW)


def taunt(p, t, u):                                                                                                            # holds up the scroll, reads a line of it, and dies laughing at it
    k = ramp(t, .05, .30) * (1 - ramp(t, 1.1, 1.32)); l = np.sin(t * 34) * ramp(t, .55, .65) * (1 - ramp(t, 1.0, 1.1)); p.move('root', y=.10 + .04 * k + .012 * l); p.rot('body', -6 * k - 5 * abs(l), 0, 3 * l); p.rot('head', key(t, (0, 4), (.3, 16), (.52, 16), (.64, -16, 'back'), (1.05, -14), (1.32, 4)), 0, 7 * l); p.rot('jaw', 5 + 24 * ramp(t, .55, .64) * k + 6 * l); lids(p, 6 + 34 * k); tail(p, 6 - 14 * k, -10 - 10 * k, -14 + 10 * l); hands(p, lerp(RL, (-.40, 1.26, .46), k), lerp(RR_, (.40, 1.22, .46), k), (-46 * k, 0, 0), (-46 * k, 0, 0)); p.rot('sb0', -64 * k); p.rot('sb1', 20 * k); hem(p, 3 + 10 * k)


f.clip('taunt', 1.35, fn=taunt, events=[(.62, 'laugh')], follow=SW)

FD = lambda p, k: (p.move('root', y=.10 + .10 * k), p.rot('hips', 46 * k), p.size('hips', 1 - .42 * k, 1 + .16 * k, 1 - .42 * k), p.rot('body', 14 * k), p.rot('head', -30 * k))        # noqa: E731


def fade(p, t, u):                                                                                                             # draws himself out into one stroke and slips between the lines
    k = key(t, (0, 0), (.10, -.18, 'out'), (.42, 1, 'in'), (.5, 1)); FD(p, k); p.rot('jaw', 5 * (1 - k)); lids(p, 6 + 44 * max(k, 0)); tail(p, 6 + 6 * k, -10 + 12 * k, -14 + 14 * k); hem(p, 3 - 14 * max(k, 0) - 30 * min(k, 0)); hands(p, lerp(RL, (-.24, .78, -.40), max(k, 0)), lerp(RR_, (.24, .78, -.40), max(k, 0)), (50 * k, 0, 0), (50 * k, 0, 0)); p.rot('sa0', 0, 0, 20 * k)


def solid(p, t, u):
    k = key(t, (0, 1), (.20, -.30, 'back'), (.36, .06), (.6, 0)); FD(p, k); e = bump(t, .06, .46); lids(p, 6 + 44 * max(k, 0) - 14 * e); p.rot('jaw', 26 * e + 5 * ramp(t, .3, .6)); tail(p, 6 + 6 * k, -10 + 12 * k - 20 * e, -14 + 14 * k); hem(p, 3 - 14 * max(k, 0) + 32 * e); hands(p, lerp(lerp(RL, (-.24, .78, -.40), max(k, 0)), (-.70, 1.46, .16), e), lerp(lerp(RR_, (.24, .78, -.40), max(k, 0)), (.70, 1.46, .16), e), (50 * max(k, 0) - 60 * e, 0, 0), (50 * max(k, 0) - 60 * e, 0, 0)); p.move('cap', y=.10 * e)


f.clip('fade', .5, fn=fade, follow=SW[:3]); f.clip('solid', .6, fn=solid, events=[(.20, 'pop')], follow=SW)


# writing: the pen comes up between his hands and he writes with his whole body, the scroll stretched over his head
def write(p, k, a=0., r=0.):
    x, y = np.cos(a) * r, np.sin(a) * r; p.move('root', y=.10 + .16 * k); p.rot('hips', -16 * k, 0, 0); p.rot('body', 12 * k, 0, -5 * x); p.rot('head', 16 * k, 0, 6 * x); tail(p, 6 - (52 + 10 * y) * k, -10 - (24 + 14 * y) * k, -14 - 8 * k, 0, 16 * x * k); hem(p, 3 + 22 * k); lids(p, 6 - 12 * k); p.rot('jaw', 5 + 9 * k); p.move('browL', y=-.012 * k); p.move('browR', y=-.012 * k); hands(p, lerp(RL, (-.74, 1.66 + .02 * y, .06), k), lerp(RR_, (.74, 1.66 - .02 * y, .06), k), (-96 * k, 0, -14 * k), (-96 * k, 0, 14 * k), (-1, -.3, -.6), (1, -.3, -.6)); p.rot('sa0', 0, 0, -20 * k); return p


def tell_write(p, t, u): write(p, key(u, (0, 0), (.06, -.10), (.30, 1, 'back'), (1, 1)), TAU * 3.2 * t, ramp(u, .22, .34) * (1 - ramp(u, .70, .82)))        # noqa: E302,E704


def do_write(p, t, u):                                                                                                         # and the full stop
    k = key(t, (0, 1), (.05, 1.08), (.28, .9), (.75, 0)); c = key(t, (0, 0), (.05, -.35, 'out'), (.12, 1, 'in'), (.30, .9), (.62, 0)); write(p, k); p.move('root', y=-.08 * c, z=.24 * c); p.rot('hips', -14 * c); p.rot('tail0', -8 * c); p.rot('nib', -16 * c); p.rot('head', -10 * c); p.rot('jaw', 18 * max(c, 0)); hem(p, 12 * max(c, 0)); q = max(c, 0); hands(p, lerp(lerp(RL, (-.74, 1.66, .06), k), (-.80, 1.10, -.10), q), lerp(lerp(RR_, (.74, 1.66, .06), k), (.80, 1.10, -.10), q), (-96 * k * (1 - q), 0, -14 * k), (-96 * k * (1 - q), 0, 14 * k))


f.clip('tell_write', 1.05, fn=tell_write, follow=SW); f.clip('do_write', .80, fn=do_write, events=[(.12, 'strike')], follow=SW)


# the dive: the tail comes up over his head like that of a scorpion, then nib first
def tell_stab(p, t, u):
    k = key(t, (0, 0), (.08, -.10), (.40, 1, 'back'), (.65, 1)); s = tremble(t, .38, .46, .65, 11); p.move('root', y=.10 + .34 * k); p.rot('hips', -58 * k, 0, 1.5 * s); p.rot('body', 34 * k); p.rot('head', 26 * k, 0, 3 * s); tail(p, 6 - 24 * k, -10 - 6 * k, -14 + 2 * k, 0, 2 * s); p.size('nib', 1 + .30 * k); hem(p, 3 + 26 * k); lids(p, 6 + 12 * k, 12 * k); p.rot('jaw', 5 + 16 * k); p.move('browL', y=-.02 * k); p.move('browR', y=-.02 * k); hands(p, lerp(RL, (-.78, 1.42, -.05), k), lerp(RR_, (.78, 1.42, -.05), k), (-70 * k, 0, -20 * k), (-70 * k, 0, 20 * k), (-1, -.4, -.4), (1, -.4, -.4))


def do_stab(p, t, u):
    k = key(t, (0, 1), (.05, 1.06), (.34, .55), (.45, 0, 'in')); b = key(t, (.40, 0), (.45, 1, 'in'), (.60, .8)); q = ramp(t, .02, .16) * (1 - ramp(t, .36, .45)); p.move('root', y=.10 + .34 * k - .23 * b); p.rot('hips', -58 * k); p.size('hips', 1 - .16 * q + .10 * b, 1 + .24 * q - .16 * b, 1 - .16 * q + .10 * b); p.rot('body', 34 * k + 30 * b); p.rot('head', 26 * k + 10 * b); tail(p, 6 * (1 - b) - (24 - 14 * q) * k, -10 * (1 - b) - 6 * k, -14 * (1 - b) + 2 * k, 0); p.size('nib', 1 + .30 * min(k, 1)); hem(p, 3 + 20 * k + 20 * b); lids(p, 6 + 12 * k + 30 * b, 12 * k); p.rot('jaw', 5 + 16 * k + 12 * b); at = p.where('tail2'); hands(p, lerp(lerp(lerp(RL, (-.78, 1.42, -.05), k), (-.36, 1.60, -.50), q), at + (-.10, .12, .12), .8 * b), lerp(lerp(lerp(RR_, (.78, 1.42, -.05), k), (.36, 1.60, -.50), q), at + (.10, .18, .12), .8 * b), (-70 * k, 0, 0), (-70 * k, 0, 0))


f.clip('tell_stab', .65, fn=tell_stab, follow=SW); f.clip('do_stab', .60, fn=do_stab, events=[(.03, 'step'), (.45, 'land')], follow=SW)


def die(p, t, u):                                                                                                              # swells with everything he never said, bursts into one blot; the cap and the glasses lie on it, the nib stands in the floor
    a = key(t, (0, 0), (.34, 1, 'back'), (.44, 1.15)); b = key(t, (.44, 0), (.62, 1, 'in'), (.72, .92), (.84, 1)); w = lerp(1 + .30 * a, 1.75, b); y = lerp(1 + .12 * a, .075, b); p.size('hips', w, y, w); p.move('hips', y=-.93 * b); p.move('root', y=.10 * (1 - b)); s = np.sin(t * 80) * bump(t, .1, .46); p.rot('body', 0, 0, 3 * s * (1 - b)); p.rot('jaw', 5 + 20 * a * (1 - b)); lids(p, -10 * a * (1 - b)); tail(p, 6 * (1 - b), -10 * (1 - b), -14 * (1 - b)); hem(p, 3 + 30 * a * (1 - b)); hands(p, lerp(RL, (-.80, 1.50, .10), min(a, 1) * (1 - b)), lerp(RR_, (.80, 1.50, .10), min(a, 1) * (1 - b)))
    e = key(t, (.44, 0), (.62, .55, 'out'), (.92, 0, 'in'), (1.0, .06), (1.1, 0)); p.size('cap', 1 / w, 1 / y, 1 / w); p.size('specs', 1 / w, 1 / y, 1 / w); p.move('cap', y=(e * .95 - .02 * b) / y, x=.10 * b / w); p.rot('cap', 0, 0, 0); p.move('specs', y=e * .6 / y + .30 * b, z=.10 * b)


f.clip('die', 1.2, fn=die, events=[(.44, 'pop'), (.92, 'land')], follow=SW[:2])

f.hit('head', 'sphere', .34, (0, .17, .04)); f.hit('body', 'capsule', (.33, .80), (0, -.02, 0)); f.hit('hips', 'sphere', .42, (0, -.22, .02)); f.hit('tail1', 'capsule', (.13, .45), (0, -.12, .02)); f.hit('nib', 'capsule', (.12, .42), (0, -.20, .03), 'armor'); f.hit('cap', 'capsule', (.26, .62), (0, .26, 0)); f.hit('handL', 'sphere', .17, (0, -.04, .08)); f.hit('handR', 'sphere', .17, (0, -.04, .08))
f.point('nib', 'nib', (0, .0, .055), model=True); f.point('mouth', 'jaw', (0, 1.38, .28), model=True); f.point('hand', 'handR', tuple(HL * V3(-1, 1, 1) + V3(0, 0, .12)), model=True)

if __name__ == '__main__': f.main()
