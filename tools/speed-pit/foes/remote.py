"""REMOTE CONTROLLER: a bulldog of a remote. Head low, rear high, six big rubber buttons on his back; what he does to you he shows first: the button lights up pink, he stands on his front paws so that you cannot miss it, and his red nose fires.
Hit the lit button: short circuit, he rolls over, legs up, batteries bare. The body is built lying flat; pose() tilts it (rear up) and keeps the face level."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f10 import *                                                                                                                # noqa: F401,F403
from foekit_anim import _ortho

manyhits()
f = Foe('remote', 'REMOTE CONTROLLER', 'Hit the button that lights up.', floor=FLOOR, size=3.2, radius=1.15, height=2.5, tex=2048, pen=.0135, accent='#ff8a3a', stats=dict(hp=340, speed=2.6), stride=1.6, aim='', outline=1.35, pitch=8)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, 1.20, 0)); f.bone('head', 'body', (0, 1.20, .72)); f.bone('nose', 'head', (0, 1.27, 1.42)); f.bone('fire', 'nose', (0, 1.27, 1.48)); f.bone('jaw', 'head', (0, 1.08, .92)); f.bone('tongue', 'jaw', (0, 1.02, 1.10)); f.bone('tongue1', 'tongue', (0, 1.02, 1.42))
LEG = {'FL': (-.92, .11, 1.02), 'FR': (.92, .11, 1.02), 'BL': (-.80, .11, -1.00), 'BR': (.80, .11, -1.00)}
for n, q in LEG.items():
    s = np.sign(q[0]); F = n[0] == 'F'; f.bone('hip' + n, 'body', (s * .60, 1.10, .60 if F else -.92)); f.bone('shin' + n, 'hip' + n, (s * 1.04, .80, .80) if F else (s * .98, 1.02, -1.52)); f.bone('foot' + n, 'shin' + n, q)
BX, BZ = .315, (.215, -.265, -.745); BT = 1.455; BP = [V3(s * BX, BT, z) for z in BZ for s in (1, -1)]                              # 1 and 2 behind the head, 5 and 6 at the tail; odd = his right (+x)
for i, q in enumerate(BP): f.bone('button%d' % (i + 1), 'body', tuple(q)); f.bone('lit%d' % (i + 1), 'button%d' % (i + 1), tuple(q))
f.bone('battery', 'body', (0, 1.02, -.24)); f.bone('door', 'body', (0, .95, -.76)); f.bone('brow', 'head', (0, 1.62, 1.10))
for i, q in enumerate([(0, 1.24, -1.36), (0, 1.20, -1.66), (0, 1.10, -1.98)]): f.bone('tail%d' % i, 'body' if i == 0 else 'tail%d' % (i - 1), q)

# ---- the slab: one rubber skin from nose to tail, a cream face plate set into it
S = Sculpt(res=.047, zone='shell', bone='body'); S.add(box((0, 1.20, -.36), (.60, .235, 1.02), .16)).add(box((0, 1.20, .30), (.66, .245, .60), .18), .10); S.add(ell((0, 1.20, -1.10), (.56, .245, .34)), .10); S.pair(ell((-.52, 1.10, .60), (.24, .24, .30)), .12); S.pair(ell((-.50, 1.10, -.92), (.22, .22, .30)), .10)
S.cut(box((0, 1.47, -.24), (.555, .055, .98), .05), .02, 'plate'); S.cut(box((0, .995, -.24), (.40, .15, .50), .04), .02, 'bay')
S.add(box((0, 1.24, 1.02), (.64, .25, .38), .20), .10, 'shell', 'head'); S.pair(ell((-.33, 1.12, 1.30), (.245, .20, .19), (0, 0, 18)), .06, 'shell', 'head'); S.add(ell((0, 1.24, 1.36), (.26, .17, .14)), .07, 'shell', 'head'); S.cut(box((0, .93, 1.24), (.44, .10, .30), .06), .05, 'maw')
f.sculpt('body', S, tris=3000, weights=Soft(.17), contact=.5)
J = Sculpt(res=.040, zone='shell', bone='jaw'); J.add(box((0, .90, 1.16), (.52, .105, .37), .10)).add(ell((0, .92, 1.42), (.46, .14, .16)), .06).cut(box((0, 1.03, 1.16), (.40, .075, .32), .05), .03, 'maw'); f.sculpt('jaw', J, tris=760, weights='jaw', contact=.5)
f.add('teeth', merge(*[rounded((.115, h, .075), .022, at=(x, .985 + h / 2, z), deg=(-6, x * 40, 0), taper=.86) for x, z, h in ((-.36, 1.36, .13), (-.225, 1.46, .11), (-.09, 1.50, .10), (.09, 1.50, .10), (.225, 1.46, .11), (.36, 1.36, .13))]), 'tooth', 'jaw', line=.25, contact=0, dens=2.4)
f.add('fangL', horn((-.395, .97, 1.44), (-.42, 1.30, 1.50), .072, (-.03, 0, .03), 8, 5), 'tooth', 'jaw', line=.3, contact=0, dens=2.0); f.mirror('fangL')
f.add('tongue', pipe([(0, 1.00, 1.02), (0, 1.02, 1.22), (0, 1.02, 1.42), (0, 1.00, 1.56)], [.12, .15, .15, .11], 9, 8, flat=[.30, .30], up=(1, 0, 0)), 'tongue', Chain(['tongue', 'tongue1'], (0, 1.0, 1.56)), line=.7, contact=.2)

# ---- the nose: a red bulb in a chrome ring, its lit twin with a crown of rays
f.add('bezel', turned([(.10, -.03), (.205, -.03), (.215, .01), (.195, .05), (.16, .055), (.15, .02), (.10, .01), (.10, -.03)], 18, at=(0, 1.27, 1.465), axis=(0, .14, 1)), 'steel', 'head', contact=.4, line=.9); f.add('nose', globe((0, 1.275, 1.50), (.155, .150, .135), 14, 8, (-8, 0, 0)), 'nose', 'nose', contact=.2, line=.8)
f.add('fire', globe((0, 1.275, 1.51), (.172, .167, .155), 14, 8, (-8, 0, 0)), 'fire', 'fire', contact=0, line=.6, dens=.6); f.bone('rays', 'fire', (0, 1.275, 1.50)); f.add('rays', merge(*[horn(V3(0, 1.275, 1.50) + V3(np.sin(a), np.cos(a), 0) * .25, V3(0, 1.275, 1.53) + V3(np.sin(a), np.cos(a), 0) * (.44 if i % 2 else .36), .042, n=4, rows=2, flat=.5) for i, a in enumerate(np.linspace(0, TAU, 10, endpoint=False))]), 'fire', 'rays', contact=0, line=.6, dens=.6)

# ---- eyes of a bulldog under one thick brow
f.eye('eyeL', (-.300, 1.500, 1.115), .222, 'head', deg=(-16, -9, 0), flat=.80, iris='#ff9a1f', pupil=.36, irisr=.66, white='#fffdf0', lid='#6a3ad0', lidopen=24, low='#6a3ad0', lowopen=40, lidtilt=-15, glow=.35, n=16, dens=1.4); f.get('eyeL').contact = 0; puffy(f, k=1.10)
for z in ('lidL', 'lowL'): c = f.coats_[z]; c.shine = 0; c.line = .5; c.ao = .2; c.dots = .2; c.solid = 0; c.light = 0
f.add('browL', pipe([(-.045, 1.60, 1.27), (-.20, 1.71, 1.25), (-.40, 1.755, 1.14), (-.545, 1.70, 1.00)], [.050, .078, .070, .030], 8, 8, flat=1.2), 'dark', 'brow', line=.9, contact=.3); f.mirror('browL')

# ---- six rubber buttons and their pink twins; the signs are pictures
CB = ('#2f9dff', '#8a7aa8', '#ff8a1f', '#2fcf6a', '#ff4a3a', '#22d0d8')
for i, q in enumerate(BP):
    n = i + 1; f.add('button%d' % n, rounded((.46, .20, .385), .055, at=q + V3(0, .055, 0), taper=.90), 'b%d' % n, 'button%d' % n, line=.9, contact=0, dens=1.25); f.coat('b%d' % n, CB[i], shade=mix(CB[i], '#1c1060', .62), hi=mix(CB[i], '#ffffff', .75), shine=.35, glow=.20, dots=.6, ao=0, crease=.15, **N0)
    f.add('lit%d' % n, rounded((.492, .215, .417), .060, at=q + V3(0, .060, 0), taper=.90), 'hot%d' % n, 'lit%d' % n, line=.7, contact=0, dens=1.1); pink(f, 'hot%d' % n, ao=0, light=0)
f.add('knobs', merge(*[turned([(0, 0), (.062, 0), (.062, .055), (.045, .075), (0, .08)], 10, at=(x, 1.415, -1.115)) for x in (-.34, -.12, .12, .34)]), 'dark', 'body', line=.7, contact=.5)

# ---- batteries behind a little door in the belly
f.add('battery', merge(*[merge(pipe([(s * .195, 1.02, -.62), (s * .195, 1.02, .12)], .152, 12, 2, cap='flat'), pipe([(s * .195, 1.02, .11 if s > 0 else -.61), (s * .195, 1.02, .20 if s > 0 else -.70)], .062, 8, 2, cap='flat').zoned('gold')) for s in (-1, 1)]), 'hot', 'battery', line=.9, contact=.4, dens=1.1)
f.add('door', rounded((.86, .145, 1.06), .045, at=(0, .905, -.24)), 'shell', 'door', line=.9, contact=.3); f.add('latch', rounded((.24, .06, .10), .02, at=(0, .825, .20)), 'steel', 'door', line=.7, contact=.3)

# ---- four bowed legs with rubber feet, a wrist strap as a tail
for n in ('FL', 'BL'):
    a, b, c = (f.sk.pos(k + n) for k in ('hip', 'shin', 'foot')); F = n[0] == 'F'
    f.add('thigh' + n[0] + 'L', pipe([a + V3(.10, .02, 0), a + (b - a) * .5 + V3(-.02, .05, 0), b], [.215, .20, .150] if F else [.23, .205, .150], 10, 5), 'shell', 'hip' + n, contact=.5); f.add('shin' + n[0] + 'L', pipe([b, b + (c - b) * .5 + V3(-.02, 0, .03), c + V3(0, .05, 0)], [.150, .125, .135], 10, 5), 'shell', 'shin' + n, contact=.5)
    f.add('cuff' + n[0] + 'L', ring(c + V3(0, .115, 0), .140, .042, 14, 6), 'orange', 'foot' + n, line=.8, contact=.4)
    Z = Sculpt(res=.036, zone='paw', bone='foot' + n); Z.add(ell(c + V3(0, .0, .08), (.225, .125, .235))); [Z.add(ell(c + V3(x, -.02, .25 - abs(x) * .35), (.085, .085, .10)), .03) for x in (-.155, 0, .155)]; Z.cut(plane((0, 1, 0), .008)); f.sculpt('paw' + n[0] + 'L', Z, tris=330, weights='foot' + n, line=1.); f.mirror('thigh' + n[0] + 'L', 'shin' + n[0] + 'L', 'cuff' + n[0] + 'L', 'paw' + n[0] + 'L')
TL = [(0, 1.24, -1.32), (-.05, 1.23, -1.55), (-.17, 1.17, -1.80), (-.13, 1.06, -2.08), (0, 1.02, -2.17), (.13, 1.06, -2.08), (.17, 1.17, -1.80), (.05, 1.23, -1.55), (0, 1.25, -1.33)]
f.add('strap', pipe(TL, .038, 6, 20, flat=.5, up=(0, 1, 0)), 'orange', Chain(['tail0', 'tail1', 'tail2'], (0, 1.02, -2.17)), line=.8, contact=.3); f.add('slider', rounded((.17, .10, .12), .03, at=(0, 1.215, -1.60), deg=(10, 0, 0)), 'dark', 'tail0', line=.8, contact=.4)

f.coat('shell', '#6a3ad0', shade='#1f1068', hi='#c8a8ff', shine=.22, dots=.7, **N0); f.coat('plate', '#fff0d2', shade='#b06a9a', hi='#ffffff', shine=.12, dots=.5, **N0); f.coat('bay', '#2a1660', shade='#120838', light=0, ao=.3, **N0); f.coat('maw', '#5a0a3a', shade='#2a0424', light=0, ao=.3, **N0)
f.coat('dark', '#33207a', shade='#150c44', hi='#9a88f0', shine=.3, **N0); f.coat('orange', '#ff8a2a', shade='#a0323a', hi='#ffe0a0', shine=.3, **N0); f.coat('paw', '#ffe9c8', shade='#b8607a', hi='#ffffff', dots=.6, **N0); f.coat('steel', '#d4dcff', shade='#5250b0', hi='#ffffff', shine=.7, **N0); f.coat('gold', '#ffc23a', shade='#a8502a', hi='#fff4b8', shine=.7, **N0)
f.coat('tooth', '#fff3d0', shade='#d8a080', hi='#ffffff', light=0, ao=0, crease=0, solid=0, dots=.3, **N0); f.coat('tongue', '#ff6a8a', shade='#b01f5a', hi='#ffc8d0', shine=.4, **N0); f.coat('nose', '#c81f2f', shade='#5a0a34', hi='#ff9a8a', shine=.9, ao=.1, **N0); f.coat('fire', '#ff3a2a', shade='#ff3a2a', hi='#ffd0a0', glow=1., light=0, ao=0, crease=.1, dots=0, solid=0, line=.5, **N0); pink(f, 'hot')
D_ = (lambda x, y, *Q: np.min([pdist(x, y, q) for q in Q], 0))                                                                     # the union of some polygons
TRI = lambda x, s: [(x - s * .055, -.068), (x + s * .060, 0), (x - s * .055, .068)]                                                # noqa: E731
BAR = lambda x, w, h: [(x - w, -h), (x + w, -h), (x + w, h), (x - w, h)]                                                           # noqa: E731


def sign(i, x, y):
    """Signed distance to the picture on button i; x to the right and y up as seen by one who stands before him (his head toward you: y up = toward his tail)."""
    if i == 0: r = np.hypot(x, y); a = np.arctan2(y, x); k = np.min([np.abs(r - (.016 + .0135 * (a + TAU * n) / TAU * 1.55 + .001)) for n in range(0, 5)], 0); return np.where(r < .092, k - .0085, r - .085)      # a snail: slow
    if i == 1: return np.minimum(D_(x, y, BAR(-.075, .022, .032), [(-.062, -.030), (-.005, -.082), (-.005, .082), (-.062, .030)]), np.minimum(D_(x - .062, y, [(-.050, -.036), (-.036, -.050), (.050, .036), (.036, .050)]), D_(x - .062, y, [(-.050, .036), (-.036, .050), (.050, -.036), (.036, -.050)])))      # a mouth without sound
    if i == 2: return D_(x, y, TRI(-.050, -1), TRI(.060, -1))
    if i == 3: return np.minimum(D_(x, y - .042, BAR(-.022, .062, .014), [(.030, -.042), (.095, 0), (.030, .042)]), D_(x, y + .042, BAR(.022, .062, .014), [(-.030, -.042), (-.095, 0), (-.030, .042)]))
    if i == 4: return D_(x, y, [(-.080, -.022), (.080, -.022), (0, .078)], BAR(0, .080, .017) if False else [(-.080, -.078), (.080, -.078), (.080, -.044), (-.080, -.044)])
    return D_(x, y, TRI(-.060, 1), TRI(.050, 1))


@f.under
def pattern(t):
    P = t.P; X, Y, Z = P.T; m = t.at('plate') * (Y > 1.38); t.fill(m * t.line(np.maximum(np.abs(X) - .515, np.abs(Z + .24) - .94) + .02, .008), '#ff8a2a')
    for i, q in enumerate(BP): t.fill(m * t.line(np.maximum(np.abs(X - q[0]) - .262, np.abs(Z - q[2]) - .222) - .0, .010), '#b06a9a')
    s = t.at('shell'); t.fill(s * (np.abs(Y - 1.20) < .030) * (Z < .72) * (Z > -1.46) * (np.abs(X) > .3), '#ff8a2a'); t.fill(s * (Y < 1.02) * (Z > .7) * (Y > .8) * 0, '#8a5ae8')
    b = t.at('hot') * (Y < 1.3); t.fill(b * (Z < -.40) * (X < 0), '#5a1a9a'); t.fill(b * (Z > -.08) * (X > 0), '#5a1a9a'); d = t.at('door'); st = t.st


@f.over
def drawings(t):
    P = t.P; lids(t, f, color='#6a3ad0', lines=(34.,), low=True)
    for i, q in enumerate(BP):
        up = P[:, 1] > BT + .10; x, y = -(P[:, 0] - q[0]), -(P[:, 2] - q[2]); d = sign(i, x * 1.0 / 1.35, y / 1.35) * 1.35; t.fill(t.at('b%d' % (i + 1)) * up * t.edge(d), '#fffbea'); t.fill(t.at('hot%d' % (i + 1)) * up * t.edge(d - (.004 if i else -.001)), '#ffffff')


# ---- moves
FO = [(['tail0', 'tail1', 'tail2'], 2.6, .22, 1.), (['brow'], 4., .3, .4), (['jaw'], 4.2, .28, .5)]
C0 = f.sk.pos('body'); T0 = 25.                                                                                                  # the tilt he walks with


def pose(p, tilt=T0, y=0., z=0., x=0., head=0., hy=0., hz=0., jaw=0., feet=None, lit=0, on=1., press=None, fire=0., blink_=0., angry=0., tongue=0., roll=0., pole=None, swing=0.):
    """tilt = rear up; head = his nod against level; feet = offsets in the world by name (or 'free:' positions as (x, y, z, 1)); lit = number of the shining button, on = how bright; press = how deep it is (0..1)."""
    p.move('body', x=x, y=y, z=z); p.rot('body', tilt, swing, roll); p.rot('head', -tilt * .93 + head, hy, hz)
    for n, q in LEG.items():
        s = np.sign(q[0]); d = V3(*(feet or {}).get(n, (0, 0, 0))); B = _ortho(p.world()[0][p.sk.i('body')]); g = p.sk.pos('foot' + n) + d; k = V3(s * 1., .35, .55) if n[0] == 'F' else V3(s * .42, .25, -1.); p.ik('hip' + n, 'shin' + n, 'foot' + n, g, k if pole is None else B @ pole(n, s))
    for i in range(1, 7): k = on if i == lit else 0.; p.size('lit%d' % i, max(k, .001)); p.move('button%d' % i, y=(.085 * min(k, 1.) if i == lit else 0) - (.155 * press if press is not None and i == lit else 0))
    p.move('battery', y=.03); p.rot('jaw', 3 + jaw); p.size('fire', max(fire, .001)); p.move('fire', z=-.12 * (fire < .05)); p.size('tongue', .75 + .25 * tongue, None, .45 + .75 * tongue); p.move('tongue', z=-.10 * (1 - tongue)); [(p.rot('lid' + q, 66 * blink_), p.rot('low' + q, -30 * blink_)) for q in 'LR']; p.move('brow', y=-.035 * angry - .03 * blink_ * (angry <= 0), z=.02 * angry); return p


def look_(p, x=0., y=0.): [p.rot('eye' + q, y, x) for q in 'LR']


def idle(p, t, u):                                                                                                                # chews, wags the strap, tries a button that does nothing
    s = wave(u, 2); k = bump(u, .55, .85); pose(p, T0 + 1.2 * s, y=.025 * s, head=2 * s - 3 * k, hy=9 * wave(u, 1, .1) * (1 - k), hz=7 * k, jaw=4 + 4 * wave(u, 4) * (1 - k), blink_=bump(u, .30, .36) + bump(u, .90, .96)); look_(p, 10 * wave(u, 1, .1)); p.rot('tail0', 12 + 6 * s, 16 * wave(u, 3)); p.move('button4', y=-.05 * bump(u, .60, .68)); p.move('button2', y=-.05 * bump(u, .70, .78))


f.clip('idle', 2.4, loop=True, fn=idle, follow=FO)


def walk(p, t, u, sgn=1., L=1.6):
    d = {}
    for n, ph in (('FL', 0), ('BR', .10), ('FR', .5), ('BL', .60)): z, y, _ = stride(u if sgn > 0 else 1 - u, L, .24, .58, ph); d[n] = (0, y, z)
    s = wave(u, 2); pose(p, T0 + 2.5 * wave(u, 2, .15), y=-.02 + .05 * wave(u, 2, .05), head=3 * wave(u, 2, .3), hz=-4 * wave(u), jaw=5 + 5 * s, feet=d, roll=5 * wave(u, 1, .08), swing=3 * wave(u)); p.rot('tail0', 14, -14 * wave(u))


f.clip('move', .7, loop=True, fn=walk, events=[(.02, 'step'), (.37, 'step')], follow=FO)


def back(p, t, u): walk(p, t, u, -1.); p.rot('head', -4, 14); look_(p, 20, 0); p.size('button3', 1.)                               # noqa: E302


f.clip('back', .6, loop=True, fn=back, events=[(.02, 'step'), (.32, 'step')], follow=FO)

UP = 57.                                                                                                                          # the handstand that shows you the board


def handstand(p, a, i, on=1., press=None, fire=0., kick=0., jaw=0., angry=1., extra=0., hy=0., hz=0., wag=0., tongue=0., blink_=0., x=0.):
    """a = 0 standing, 1 = on his front paws, the whole board toward you, hind legs curled in the air."""
    t = T0 + (UP - T0) * a + extra; y = .60 * max(a, -.3); f_ = {}
    for n, s in (('BL', -1), ('BR', 1)): f_[n] = (s * .10 * a, 1.02 * a + (.05 * wag * s), -.42 * a - .20 * kick * a)
    pose(p, t, y=y, z=-.30 * a, x=x, head=-2 * a, hy=hy, hz=hz, jaw=jaw, feet=f_, lit=i, on=on, press=press, fire=fire, angry=angry * a, tongue=tongue, blink_=blink_); p.move('head', y=-.13 * a, z=.10 * a)


def tell(i):
    def fn(p, t, u):
        a = key(t, (0, 0), (.12, -.16, 'out'), (.42, 1, 'back'), (.9, 1)); on = key(t, (0, 0), (.10, 1.25, 'out'), (.20, 1)) * (1 + .10 * np.sin(TAU * 5 * t) * (t > .2)); w = bump(t, .40, .92); k = {}
        if i == 1: k = dict(hz=9 * np.sin(TAU * 1.4 * (t - .4)) * w, blink_=.42 * w)                                                 # slow: sleepy, sways
        if i == 2: k = dict(jaw=-6 * w)                                                                                          # mute: shuts his mouth
        if i == 3: k = dict(extra=-7 * w, hy=-12 * w)                                                                            # rewind: leans back
        if i == 4: k = dict(hz=17 * np.sin(TAU * 2.6 * (t - .4)) * w)                                                            # swap: left, right, left
        if i == 5: k = dict(extra=5 * abs(np.sin(TAU * 2.2 * (t - .4))) * w, jaw=14 * w)                                          # eject: bounces
        if i == 6: k = dict(x=.03 * np.sin(TAU * 13 * t) * w, jaw=8 * w, tongue=.8 * w)                                          # fast: cannot hold still
        handstand(p, a, i, on, wag=wave(t, 3) * w, **k); p.rot('tail0', 30 * max(a, 0)); p.move('root', x=.010 * tremor(t, .55, .92, 14))
        if i == 4: look_(p, 0, 0); p.rot('eyeL', 0, 16 * w); p.rot('eyeR', 0, -16 * w)
    return fn


def press(i):
    def fn(p, t, u):
        d = key(t, (0, 0), (.09, 1., 'in'), (.30, .85), (.42, 0, 'back')); on = key(t, (0, 1), (.09, 1.05), (.24, 1.15), (.40, 0, 'in')); fr = key(t, (0, 0), (.10, .5), (.20, 1.35, 'out'), (.40, 1.0), (.52, 0)); a = key(t, (0, 1), (.12, 1.05), (.20, .86, 'in'), (.42, .90), (.8, 0, 'ease')); r = bump(t, .17, .46)
        handstand(p, a, i, max(on, .001), d, fr, kick=1.4 * r, jaw=26 * r - 4 * bump(t, .02, .16), extra=-6 * r + 0, angry=1., wag=0); p.rot('head', -9 * r); p.move('head', z=-.07 * r); p.rot('rays', 0, 0, 200 * t); p.rot('tail0', 30 * a)
    return fn


for i in range(1, 7): f.clip('tell%d' % i, .9, fn=tell(i), follow=FO[:1]); f.clip('press%d' % i, .8, fn=press(i), events=dict(clack=.09, fire=.20), follow=FO[:1])


def rear(p, a, jaw=0., b=0.):
    """On the hind legs, paws high: the other end up. b = slammed down."""
    pose(p, T0 * (1 - a) - 44 * a + 9 * b, y=.36 * a - .20 * b, z=-.30 * a + .12 * b, head=-T0 * 0 + 40 * a * .3 - 6 * b, jaw=jaw, feet=dict(FL=(-.06 * a, 1.55 * a, .22 * a), FR=(.06 * a, 1.42 * a, .16 * a), BL=(-.14 * a, 0, .10 * a), BR=(.14 * a, 0, .10 * a)), angry=max(a, b), blink_=.8 * bump(b, .4, 1.6))


f.clip('tellstomp', .8, fn=lambda p, t, u: (p.move('root', x=.012 * tremor(t, .5, .82, 13)), rear(p, key(t, (0, 0), (.12, -.10, 'out'), (.46, 1, 'back'), (.8, 1)), 24 * ss(.2, .5, t))), follow=FO[:1])
f.clip('stomp', .9, fn=lambda p, t, u: rear(p, key(t, (0, 1), (.14, 1.10, 'out'), (.30, 0, 'in')), key(t, (0, 24), (.30, -4, 'in'), (.40, 12), (.9, 0)), key(t, (0, 0), (.24, 0), (.30, 1, 'in'), (.42, .85), (.9, 0, 'ease'))), events=dict(shock=.30), follow=FO)


def jam(p, t, u):                                                                                                                 # the button bites back: he goes stiff, every lamp flickers
    k = bump(t, .04, .62); z = np.sin(TAU * 17 * t); handstand(p, 1 - .10 * k, 1 + int(t * 30) % 6, 1.15 * (t > .06), None, .9 * (int(t * 24) % 2) * (t > .05), jaw=20 * k + 8 * z * k, angry=-1., wag=2 * z * k, hz=6 * z * k); p.rot('body', 0, 3 * z * k, 5 * z * k); [p.rot('eye' + q, 0, s * 26 * k) for q, s in (('L', 1), ('R', -1))]; p.rot('tail0', 40 + 20 * z); [p.rot('lid' + q, -14 * k) for q in 'LR']


f.clip('jam', .6, fn=jam, events=dict(spark=.08))
HB, QB = .72, 25.                                                                                                                          # how high his middle lies when he is on his back


def over(p, w, y, q=0., lay_=1., jaw=16., tongue=1., door=1., s1=0., s2=0., head=0., hz=0., x=0.):
    """On his back: w = roll about his long axis (180 = legs up); q = pitch, rear up, so that the belly looks at you; the batteries stick out as the door opens."""
    p.move('body', x=x, y=y - C0[1]); p.turn('body', rot((q, 0, 0)) @ rot((0, 0, w))); B = _ortho(p.world()[0][p.sk.i('body')]); O = p.where('body')
    for i, (n, g) in enumerate(LEG.items()): s = np.sign(g[0]); F = n[0] == 'F'; v = V3(s * (.86 + .10 * s1 * (1 if i % 2 else -1)), -1.02 + .14 * s2 * (1 if n in ('FL', 'BR') else -1), (.86 if F else -1.02) + .16 * s1 * (1 if n in ('FL', 'BR') else -1)); p.ik('hip' + n, 'shin' + n, 'foot' + n, O + B @ v, B @ V3(s * 1., -.1, .3 if F else -.6), flat=False); p.rot('foot' + n, 24 + 12 * s2 * (1 if i % 2 else -1))
    p.rot('head', head, 0, hz); p.rot('jaw', -jaw * 0 + jaw); p.size('fire', .001); p.move('fire', z=-.12); [p.size('lit%d' % i, .001) for i in range(1, 7)]; p.size('tongue', 1, None, .55 + .75 * tongue); p.rot('tongue', 0, 0, 0); p.rot('tongue1', -34 * tongue, 16 * tongue); p.rot('door', 128 * door); p.move('battery', y=.03 - .13 * door); p.move('brow', y=.05 * door)


def flip(p, t, u):
    y0 = 1.80; w = key(t, (0, 0), (.08, -10, 'out'), (.52, 190, 'ease'), (.62, 178), (.9, 180)); y = key(t, (0, y0), (.26, 2.35, 'out'), (.55, .44, 'in'), (.70, HB + .10, 'out'), (.9, HB)); q = key(t, (0, UP), (.40, 20, 'ease'), (.55, 8), (.70, QB + 6, 'out'), (.9, QB)); over(p, w, y, q, jaw=26 + 10 * bump(t, .1, .5), tongue=ss(.3, .6, t), door=key(t, (0, 0), (.55, .10), (.68, 1.15, 'out'), (.8, .92), (.9, 1)), s1=np.sin(TAU * 3 * t), s2=np.cos(TAU * 3 * t), head=lerp(-UP * .93, QB + 6, ss(.1, .5, t)))
    [p.rot('lid' + z, 40 * bump(t, .5, .9)) for z in 'LR']; p.size('battery', 1 + .12 * bump(t, .55, .8))


f.clip('flip', .9, fn=flip, events=dict(land=.55), follow=FO[:1])


def flipped(p, t, u): over(p, 180 + 5 * wave(u, 2), HB + .02 * wave(u, 4), QB + 2 * wave(u, 4), jaw=20 + 8 * wave(u, 2), s1=.9 * wave(u, 2), s2=.9 * wave(u, 2, .25), head=QB + 6 + 5 * wave(u, 2, .1), hz=9 * wave(u)); [p.rot('eye' + q, 20 * np.sin(TAU * (u * s)), 20 * np.cos(TAU * u * s)) for q, s in (('L', 1), ('R', -1))]; p.size('battery', 1 + .05 * wave(u, 4)); p.rot('tail0', 0, 20 * wave(u, 2))                                 # noqa: E302


f.clip('flipped', 1.4, loop=True, fn=flipped, follow=FO[:1])


def unflip(p, t, u):
    k = ss(.52, .72, t); w = key(t, (0, 180), (.14, 200, 'ease'), (.52, 0, 'ease'), (.9, 0)); y = key(t, (0, HB), (.14, HB), (.36, 1.75, 'out'), (.60, 1.16, 'in'), (.70, 1.12), (.9, C0[1])); q = key(t, (0, QB), (.12, QB + 7), (.30, 12), (.58, T0 + 3, 'ease'), (.9, T0))
    if t < .56: over(p, w, y, q, jaw=20 * (1 - ss(.3, .5, t)), tongue=1 - ss(.2, .5, t), door=1 - ss(.15, .45, t), s1=np.sin(TAU * 3 * t) * (1 - ss(.3, .55, t)), s2=np.cos(TAU * 3 * t) * (1 - ss(.3, .55, t)), head=lerp(QB + 6, -(T0 + 3) * .93, ss(.2, .5, t)))
    else: pose(p, q, y=y - C0[1], jaw=6 * bump(t, .56, .8), feet={n: (0, .18 * (1 - ss(.56, .60, t)), 0) for n in LEG}, blink_=bump(t, .58, .74)); z = np.sin(TAU * 7 * t) * bump(t, .64, .9); p.rot('body', 0, 0, 5 * z); p.rot('head', 0, 0, -10 * z)


f.clip('unflip', .9, fn=unflip, events=dict(land=.60), follow=FO[:1])
f.clip('hurt', .25, fn=lambda p, t, u: (p.rot('body', -4 * hit(u), 0, 5 * hit(u)), p.rot('head', -12 * hit(u), 0, 9 * hit(u)), p.rot('jaw', 14 * hit(u)), [p.rot('lid' + q, 60 * hit(u)) for q in 'LR'], p.move('body', z=-.06 * hit(u)), p.size('fire', .001), [p.size('lit%d' % i, .001) for i in range(1, 7)]))


def stun(p, t, u): pose(p, T0 - 14 + 3 * wave(u, 2), y=-.26 + .02 * wave(u, 2), head=9 + 5 * wave(u, 1, .25), hz=14 * wave(u), jaw=16 + 6 * wave(u, 2), feet={n: (np.sign(q[0]) * .16, 0, 0) for n, q in LEG.items()}, tongue=.9, blink_=.2, roll=5 * wave(u, 1, .1)); [p.rot('eye' + q, 20 * np.sin(TAU * (u * s)), 20 * np.cos(TAU * u * s)) for q, s in (('L', 1), ('R', -1))]; p.rot('tongue1', -30, 12 * wave(u))      # noqa: E302


f.clip('stun', 1.4, loop=True, fn=stun, follow=FO)


def taunt(p, t, u):                                                                                                               # plays a little tune on his own back, bows to nobody
    n = int(t / .14) % 6 + 1; k = bump(t, .10, 1.15); pose(p, T0 + 8 * k, y=.10 * k + .05 * abs(np.sin(TAU * 3.55 * t)) * k, head=-6 * k + 8 * np.sin(TAU * 3.55 * t) * k, hz=8 * np.sin(TAU * 1.77 * t) * k, jaw=12 * k * abs(np.sin(TAU * 3.55 * t)), feet=dict(BL=(0, .16 * max(0, np.sin(TAU * 1.77 * t)) * k, 0), BR=(0, .16 * max(0, -np.sin(TAU * 1.77 * t)) * k, 0)), blink_=.55 * k); p.move('button%d' % n, y=.07 * k); p.rot('tail0', 24 * k, 20 * np.sin(TAU * 3.55 * t) * k)


f.clip('taunt', 1.3, fn=taunt, events=[(.14, 'note'), (.42, 'note'), (.70, 'note'), (.98, 'note')], follow=FO[:1])


def die(p, t, u):                                                                                                                 # all six buttons pop off like corn, the legs go four ways, he lands flat; the last button lands on his nose
    a = ss(.0, .25, t); k = key(t, (0, 0), (.52, 0), (.74, 1, 'in'), (.84, .90, 'out'), (.94, 1, 'in'), (1.4, 1)); z = np.sin(TAU * 11 * t) * (1 - k) * a; T = lerp(T0, 0, k); d = {n: (np.sign(q[0]) * .62 * k, 0, (.42 if n[0] == 'F' else -.52) * k) for n, q in LEG.items()}
    pose(p, T + 2 * z, y=.10 * a * (1 - k) - .80 * k, head=6 * k, jaw=18 * a * (1 - k) + 2 * k, feet=d, tongue=ss(.62, .8, t), roll=3 * z, blink_=.95 * ss(.74, .86, t) - .3 * a * (1 - k), fire=.9 * (int(t * 22) % 2) * (t < .80) * (t > .05)); p.rot('tongue1', -12 * k)
    for i in range(6):
        s = .08 + .085 * i; w = max(t - s, 0.); b = 'button%d' % (i + 1); q = BP[i]; last = i == 5
        if w <= 0: continue
        B = _ortho(p.world()[0][p.sk.i('body')]); o = p.where('body', q); vx = (np.sign(q[0]) * (1.5 + .5 * (i % 3)), 4.6 + .4 * (i % 2), .5 * (i - 2)); g = o * 0 + V3(*(B @ V3(0, 0, 0))) + p.sk.pos('body') * 0
        st = V3(q[0], 2.0 + .4 * (i // 2), q[2]); pos = st + V3(vx[0] * w, vx[1] * w - 5.6 * w * w, vx[2] * w); pos[1] = max(pos[1], .10)
        if last: h = p.where('nose') + V3(0, .26, -.08); e = ss(0, .72, w); pos = lerp(st, h, e) + V3(0, 1.5 * 4 * e * (1 - e) * .8, 0)
        A, TT = p.world(); j = p.sk.i('body'); p.c[p.sk.i(b), 3:6] = np.linalg.solve(A[j], pos - TT[j]) - (q - p.sk.head[j]); p._w = None; p.rot(b, 520 * w * (1 if i % 2 else -1) * (pos[1] > .11 or last) * (1 - ss(.55, .7, w) * last), 90 * w * (1 - last), 0)
    p.rot('head', 7 * bump(t, 1.18, 1.36))


f.clip('die', 1.4, fn=die, events=[(.08, 'pop'), (.17, 'pop'), (.25, 'pop'), (.34, 'pop'), (.42, 'pop'), (.50, 'pop'), (.74, 'land'), (1.20, 'clack')], follow=FO[:1])


def spawn(p, t, u):                                                                                                               # falls on his belly as if somebody had dropped him behind the sofa, gets up one end at a time, switches himself on
    y = key(t, (0, 3.4), (.30, 0, 'in'), (.42, .22, 'out'), (.54, 0, 'in'), (1.1, 0)); a = ss(.54, .74, t); b = ss(.68, .90, t); T = 2 - 9 * a * (1 - b) + (T0 - 2) * b; w = (1 - a) * .5 + (1 - b) * .5; p.move('root', y=y); d = {n: (np.sign(q[0]) * .5 * (1 - (a if n[0] == 'F' else b)), y, (.3 if n[0] == 'F' else -.4) * (1 - (a if n[0] == 'F' else b))) for n, q in LEG.items()}
    pose(p, T, y=-.80 * w, jaw=16 * bump(t, .28, .5), feet=d, blink_=1 - ss(.74, .86, t) + bump(t, .98, 1.08), fire=1.1 * bump(t, .84, 1.06)); p.rot('head', 0, 0, 7 * np.sin(TAU * 6 * t) * bump(t, .84, 1.08))


f.clip('spawn', 1.1, fn=spawn, events=dict(land=.30, clack=.86), follow=FO[:1], floor=None)
for i, q in enumerate(BP): f.hit('button%d' % (i + 1), 'box', (.50, .34, .43), (0, .10, 0), 'weak', 'open')
f.hit('battery', 'box', (.80, .42, 1.0), (0, -.12, .0), 'weak', 'open'); f.hit('nose', 'sphere', .21, (0, 0, .06), 'soft'); f.hit('head', 'box', (1.34, .66, .82), (0, .10, .38), 'soft'); f.hit('jaw', 'box', (1.06, .34, .78), (0, -.16, .28)); f.hit('body', 'box', (1.30, .50, 2.20), (0, -.02, -.34)); f.hit('body', 'box', (2.1, .60, .40), (0, -.12, .75)); f.hit('body', 'box', (1.9, .62, 1.10), (0, -.05, -1.34))
for n in LEG: f.hit('shin' + n, 'box', (.50, 1.05, .60) if n[0] == 'F' else (.50, 1.35, 1.10), tuple((f.sk.pos('foot' + n) - f.sk.pos('shin' + n)) * .5 + V3(0, 0, .06)))
f.point('mouth', 'nose', (0, 1.275, 1.66), model=True); f.point('battery', 'battery', (0, .84, -.24), model=True); [f.point('button%d' % (i + 1), 'button%d' % (i + 1), (q[0], BT + .16, q[2]), model=True) for i, q in enumerate(BP)]
if __name__ == '__main__': f.main()
