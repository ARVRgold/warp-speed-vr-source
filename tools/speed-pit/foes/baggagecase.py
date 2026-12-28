"""BAGGAGE CASE: shut, it is an overpacked suitcase that swears it is a suitcase: two latches, a handle, somebody's tie, sleeve and sock caught in the crooked lid. Then the latches roll up, and they were eyelids.
Brass lids over big eyes on the front edge, clothespins for teeth, a tie for a tongue, laundry for a stomach, four odd socks for feet. Tell: it stands up on its hind socks and opens as wide as it goes. Weak: everything inside.
Skins: leather with patches, hard shell with dents (b), guitar case (c)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from _f1b import *                                                                                                                # noqa: F401,F403
import numpy as np

W, D, S, UP = .70, .98, .435, .70                                                                                                 # width, length, height of the seam; the lid is built UP higher and shut by the stance
f = Foe('baggagecase', 'BAGGAGE CASE', 'Has never been opened by its owner. Has opened several owners.', floor=1, size=1., radius=.45, height=.80, tex=1024, pen=.0068, accent='#ff3f8e', stats=dict(hp=260, speed=1.7), stride=.60, stance='lid y-%.2f rz-3.5; lidL rx74; lidR rx74' % UP, aim='head', aimLimit=(20, 15), outline=1.15, pitch=9)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .20, 0)); f.bone('head', 'body', (0, .24, -.10)); f.bone('lid', 'head', (0, S + UP, -D / 2 + .02)); f.bone('tongue', 'head', (0, S - .02, .20)); f.bone('tongue1', 'tongue', (0, S - .02, .47)); f.bone('tongue2', 'tongue1', (0, .29, .55)); f.bone('wash', 'head', (0, .19, -.04)); f.bone('grip', 'head', (0, .33, .49))
ARM = [(-.30, S, -.10), (-.40, S + .012, -.10), (-.505, .385, -.08), (-.555, .27, -.05), (-.585, .165, .00)]; HOSE = [(.30, S, -.24), (.40, S + .010, -.24), (.495, .370, -.25), (.515, .240, -.25), (.520, .150, -.225), (.525, .125, -.13)]                    # a sleeve and a sock that did not make it in
f.bone('slv', 'head', (-.37, S, -.10)); f.bone('slv1', 'slv', (-.49, .405, -.085)); f.bone('slv2', 'slv1', (-.55, .28, -.052)); f.bone('stk', 'head', (.37, S, -.24)); f.bone('stk1', 'stk', (.485, .39, -.25)); f.bone('stk2', 'stk1', (.516, .23, -.25))
FEET = {'FL': (-.22, .27), 'FR': (.22, .27), 'BL': (-.22, -.31), 'BR': (.22, -.31)}
for k, (x, z) in FEET.items(): f.bone('foot' + k, 'root', (x, .06, z))
u = lambda x, y, z: (x, y + UP, z)                                                                                                # noqa: E731

# ---- the box: a tray with a lining, a lid with a lining
f.add('base', tub(W, D, [(0, .150), (.80, .150), (.93, .165), (.985, .205), (1., .26), (1., S - .012), (.90, S - .012), (.885, S - .05), (.86, .215), (.70, .19), (0, .19)], 36, 5, zones=['shell'] * 5 + ['rim'] + ['lining'] * 4), 'shell', 'head', line=.9, dens=1.15)
f.add('top', tub(W, D, [(0, .600 + UP), (.70, .600 + UP), (.86, .575 + UP), (.885, S + .05 + UP), (.90, S + .012 + UP), (1., S + .012 + UP), (1., .55 + UP), (.985, .605 + UP), (.93, .645 + UP), (.80, .672 + UP), (.45, .722 + UP), (0, .738 + UP)], 36, 5, zones=['lining'] * 4 + ['rim'] + ['shell'] * 6), 'shell', 'lid', line=.9, dens=1.25)
an = np.radians(np.linspace(0, 360, 37)[:-1]); q = (np.abs(np.sin(an)) ** 5 + np.abs(np.cos(an)) ** 5) ** (-1 / 5); LOOP = np.stack([np.sin(an) * q * (W / 2 + .004), 0 * an, np.cos(an) * q * (D / 2 + .004)], 1)
f.add('bandA', pipe(LOOP + (0, S - .030, 0), .020, 5, 36, closed=True, smooth=False), 'band', 'head', line=.8, contact=.5); f.add('bandB', pipe(LOOP + (0, S + .030 + UP, 0), .020, 5, 36, closed=True, smooth=False), 'band', 'lid', line=.8, contact=.5)


def outside(P): k = np.maximum(1, .945 / np.maximum((np.abs(P[:, 0] / W * 2) ** 5 + np.abs(P[:, 2] / D * 2) ** 5) ** .2, .1)); return P * np.stack([k, 1 + 0 * k, k], 1)                                      # noqa: E704 the caps stay out of the lining


def corner(y, up):                                                                                                                # a brass cap over a corner
    m = globe((0, 0, 0), (.092, .080, .092), 9, 6); return m.at((-(W / 2 - .092), y, up * (D / 2 - .096))).warp(outside)


f.add('capAL', merge(corner(.222, 1), corner(.222, -1)), 'cap', 'head', line=.8, contact=.5); f.add('capBL', merge(corner(.600 + UP, 1), corner(.600 + UP, -1)), 'cap', 'lid', line=.8, contact=.5); f.mirror('capAL', 'capBL')

# ---- pins for teeth, laundry, the tie

def rimline(k, y, a0, a1): a = np.radians(np.linspace(a0, a1, 25)); s = (np.abs(np.sin(a)) ** 5 + np.abs(np.cos(a)) ** 5) ** -.2; return np.stack([np.sin(a) * s * W / 2 * k, 0 * a + y, np.cos(a) * s * D / 2 * k], 1)          # noqa: E302,E704


f.add('pinsA', teeth(rimline(.86, S - .035, -112, 112), 13, .125, (0, 1, 0), .030, seed=3, jitter=.10, sharp=False, k=4, flat=.55, gap=.30, shrink=.10), 'pin', 'head', line=.7, contact=.3); f.add('pinsB', teeth(rimline(.86, S + .035 + UP, -106, 106), 12, .125, (0, -1, 0), .030, seed=4, jitter=.10, sharp=False, k=4, flat=.55, gap=.30, shrink=.10), 'pin', 'lid', line=.7, contact=.3)
C = Sculpt(res=.016, zone='shirt', bone='wash'); C.add(ell((-.10, .27, -.16), (.17, .13, .20), (0, 20, 12))).add(ell((.13, .27, -.02), (.15, .12, .22), (0, -25, -10)), .02, 'sock').add(ell((-.08, .26, .16), (.16, .10, .15), (0, 40, 0)), .02, 'pants').add(ell((.14, .28, -.27), (.12, .13, .10)), .02, 'pants'); f.sculpt('wash', C, tris=900, weights='wash', dens=1.)


def tie(uu, v): w = np.interp(v, [0, .2, .82, 1.], [.045, .055, .105, .006]); return np.stack([(uu - .5) * 2 * w, S - .012 - .27 * ss(.52, 1.0, v), .16 + .42 * np.minimum(v / .62, 1) - .035 * np.maximum(v - .62, 0)], -1)                       # noqa: E302,E704


f.add('tie', sheet(tie, 2, 12, .018, zones=('tie', 'tie')), 'tie', Chain(['head', 'tongue', 'tongue1', 'tongue2'], (0, .13, .57), .8), wobble=0, line=.9, dens=1.4, contact=.2)

f.add('sleeve', pipe(ARM, [.040, .046, .052, .056, .060], 8, 10, flat=[2.0, 1.7, 1.2, 1.1, 1.], cap='flat'), 'sleeve', Chain(['head', 'slv', 'slv1', 'slv2'], ARM[-1], .8), wobble=.4, line=.9, contact=.2)
END = np.array(ARM[-1], float); DIR = END - np.array(ARM[-2], float); DIR /= np.linalg.norm(DIR); f.add('cuff', pipe([END - DIR * .035, END + DIR * .045], [.076, .080], 8, 2, cap='flat', smooth=False), 'cuff', 'slv2', line=.9, contact=.2)
f.add('stray', pipe(HOSE, [.034, .040, .044, .050, .056, .046], 8, 12, flat=[2.0, 1.6, 1.2, 1., 1., 1.], cap='round'), 'sockC', Chain(['head', 'stk', 'stk1', 'stk2'], HOSE[-1], .8), wobble=.4, line=.9, contact=.2)

# ---- latches that are eyes, handle that is a nose
f.eye('eyeL', u(-.185, .605, .440), .112, 'lid', deg=(0, -6, 0), flat=.9, white='#fff8e4', iris='#ff8a1f', pupil=.36, irisr=.62, lid='#ffcb45', lidopen=70, both=True, n=16, dens=1.5, ring='#3a1420'); f.coat('lidL', '#ffcb45', shade='#94561a', shine=.6, scuff=.2, grime=0); f.coat('lidR', '#ffcb45', shade='#94561a', shine=.6, scuff=.2, grime=0)
f.add('plateL', rounded((.150, .150, .036), .012, at=u(-.185, .530, .492)), 'brass', 'lid', line=.8, contact=.5); f.mirror('plateL')
f.bone('haspL', 'lid', u(-.185, .515, .515)); f.bone('haspR', 'lid', u(.185, .515, .515)); f.add('haspL', rounded((.078, .150, .024), .008, at=u(-.185, .445, .522)), 'steel', 'haspL', line=.8, contact=0); f.mirror('haspL')
f.add('grip', pipe([(-.115, .330, .485), (-.115, .325, .555), (-.085, .300, .600), (.085, .300, .600), (.115, .325, .555), (.115, .330, .485)], [.020, .022, .032, .032, .022, .020], 6, 10, cap='flat'), 'strap', 'grip', line=.9, dens=1.2); f.add('lugs', same([rounded((.060, .075, .040), .010, at=(x, .330, .492)) for x in (-.115, .115)]), 'brass', 'head', line=.7, contact=.4)

# ---- odd socks
SOCK = {'FL': 'sockA', 'FR': 'sockB', 'BL': 'sockC', 'BR': 'sockA'}
for k, (x, z) in FEET.items():
    f.add('sock' + k, pipe([(x, .205, z - .035), (x, .115, z - .035), (x, .058, z - .012), (x, .050, z + .070)], [.066, .056, .062, .052], 9, 8, cap='round'), SOCK[k], lambda V, b='foot' + k: {'body': ss(.13, .20, V[:, 1]), b: 1 - ss(.13, .20, V[:, 1])}, line=.9, contact=.3)

f.coat('shell', '#c8551c', shade='#5a1a30', hi='#ffc080', shine=.12, scuff=.6, grime=.4); f.coat('rim', '#7a2c22', shade='#3a1026', scuff=0, grime=0); f.coat('lining', '#ff4a94', shade='#a01a62', light=.2, scuff=0, grime=0, glow=.35, ao=.4, crease=.3, dots=.6); f.coat('band', '#ffe2a8', shade='#a8683a', hi='#fffaf0', shine=.15, scuff=.3, grime=.2); f.coat('brass', '#ffcb45', shade='#94561a', shine=.6, scuff=.25, grime=.1); f.coat('steel', '#e2e8f0', shade='#66719a', shine=.6, scuff=0, grime=0)
f.coat('pin', '#ffe9b0', shade='#b0783a', scuff=0, grime=0, ao=.3, shine=.1); f.coat('shirt', '#fff4dc', shade='#a088b8', scuff=0, grime=0, crease=.8); f.coat('sock', '#35d8c0', shade='#12607a', scuff=0, grime=0, crease=.8); f.coat('pants', '#ffcb2a', shade='#b0561c', scuff=0, grime=0, crease=.8); f.coat('tie', '#ff3f8e', shade='#a3125a', hi='#ffc0d8', scuff=0, grime=0, glow=.25, dots=.4); f.coat('cap', '#8a3324', shade='#3a1026', hi='#ffb878', shine=.2, scuff=.7, grime=.2); f.coat('strap', '#6a2430', shade='#30102a', hi='#e08a6a', shine=.2, scuff=.4, grime=0)
f.coat('sleeve', '#7cc8ff', shade='#34509a', hi='#ffffff', scuff=0, grime=.2); f.coat('cuff', '#fffaf0', shade='#9a90c0', scuff=0, grime=.2)
f.coat('sockA', '#35d8c0', shade='#126a7a', scuff=0, grime=.4); f.coat('sockB', '#fff0c8', shade='#a07aa0', scuff=0, grime=.4); f.coat('sockC', '#8f6ae8', shade='#3a2478', scuff=0, grime=.4)


@f.under
def prints(t):
    x, y, z = t.P.T; v = f.variant; s = t.at('shell'); q = t.at('lining'); yy = np.where(y > .8, y - UP, y)
    a = np.mod(x / .10, 1); t.fill(q * t.edge(np.abs(a - .5) * .10 - .020), '#ff74b0')                                               # striped lining
    a = np.mod((x * .8 + yy) / .07, 1); t.fill(t.at('tie') * t.edge(np.abs(a - .5) * .07 - .011), '#ffe0ec')
    a = np.mod(yy / .05, 1); t.fill((t.at('sockA') + t.at('sock')).clip(0, 1) * t.edge(np.abs(a - .5) * .05 - .010), '#fff6e0'); t.fill(t.at('sockB') * t.edge(np.abs(a - .5) * .05 - .010), '#ff6a2a'); t.fill(t.at('sockC') * t.edge(np.abs(a - .5) * .05 - .007), '#ffcb2a')
    C_ = curve(ARM, 60); m = t.at('sleeve') > 0                                                                                    # pinstripes along the arm
    if m.any():
        G = np.gradient(C_, axis=0); G /= np.linalg.norm(G, axis=1)[:, None]; n = np.argmin(((t.P[m][:, None, :] - C_[None]) ** 2).sum(2), 1); o = t.P[m] - C_[n]; b_ = np.cross(G[n], [0, 0, 1.]); a = np.degrees(np.arctan2(o[:, 2], (o * b_).sum(1))); d = np.full(len(x), 1.); d[m] = np.abs((a / 45.) % 1 - .5) * .035 - .0035; t.fill(t.at('sleeve') * t.edge(d), '#fffaf0')
    if True:
        g = q * (y > .57 + UP) * (np.abs(x) < .285); e = z + .10 + .02 * np.cos(x * 42.); t.fill(g * (e < 0) * (z > -.40), '#e02a7a'); t.fill(g * t.line(e, .008) * (z > -.40), '#ffe0ec')
    if v in ('b',):                                                                                                               # ribs of a hard shell
        a = np.mod(x / .087 + .5, 1); t.fill(s * t.edge(np.abs(a - .5) * .087 - .008) * (np.abs(x) < .31), '#0e8f86')
    elif v == 'c':
        n = noise(t.P, 60., 1, 3); t.fill(s * t.edge(np.abs(n - .5) * .05 - .0025) * .6, '#4a2f8a')
    else:
        n = noise(t.P, 26., 2, 3); t.fill(s * t.edge(np.abs(n - .5) * .10 - .0030) * .5, '#9a3a1c')


def blob(t, m, col, w=.008): t.fill(m * t.edge(-w), INK)                                                                          # noqa: E302,E704


@f.over
def ink(t):
    x, y, z = t.P.T; v = f.variant; s = t.at('shell'); up = y > .8; T_ = s * (y > .60 + UP)
    e = t.P - (END + DIR * .045); h = e @ DIR; d = np.linalg.norm(e - h[:, None] * DIR, axis=1); c = t.at('cuff'); t.fill(c * (h > -.004) * t.edge(d - .062), '#2a1440'); d = np.linalg.norm(t.P - (END + DIR * .004 + V3(0, 0, .079)), axis=1); t.fill(c * t.edge(d - .022), INK); t.fill(c * t.edge(d - .015), '#ff3f8e')
    if v == 'c':                                                                                                                  # a guitar in cream piping on the lid, a flame of tape
        G = [(.0, .43), (.045, .42), (.05, .34), (.03, .31), (.03, .12), (.10, .115), (.145, .05), (.115, -.05), (.13, -.12), (.205, -.21), (.18, -.35), (.07, -.42), (0, -.43)]; G = G + [(-a, b) for a, b in G[::-1]][1:]
        for w, c in ((.017, INK), (.0095, '#ffe2a8')): t.stroke([(a, .68 + UP, b) for a, b in G], w, c, on='shell', taper=(0, 0), depth=.12)
        t.fill(T_ * t.edge(np.hypot(x, z + .13) - .058), INK); t.fill(T_ * t.edge(np.hypot(x, z + .13) - .046), '#ff3f8e'); t.fill(T_ * t.edge(np.hypot(x, z + .13) - .022), '#ffe2a8')
        for k in (-1, 0, 1): t.stroke([(k * .012, .68 + UP, .40), (k * .012, .68 + UP, -.28)], .0030, '#ffe2a8', on='shell', depth=.12)

        def star(cv): cv.shape([(np.sin(a) * q_, np.cos(a) * q_) for a, q_ in ((k * np.pi / 5, 46 if k % 2 == 0 else 21) for k in range(10))], '#ff7a2a', 3.5)
        for s_ in (-1, 1):
            for z0, y0 in ((-.27, .29), (-.02, .27), (.23, .29)): t.decal((s_ * .36, y0, z0), (s_, 0, 0), .15, lambda cv: star(cv), on='shell', depth=.06)
        return
    if v == 'b':                                                                                                                  # dents, tape, a grumpy sticker
        for a, b, r in ((.16, .22, .055), (-.20, -.02, .045), (.10, -.28, .06)):
            d = np.hypot(x - a, z - b); t.fill(T_ * t.edge(d - r), '#0e8f86'); t.stroke([(a + r * np.cos(g), .69 + UP, b + r * np.sin(g)) for g in np.linspace(.3, 3.6, 9)], .006, INK, on='shell', depth=.1); t.stroke([(a + r * .75 * np.cos(g), .69 + UP, b + r * .75 * np.sin(g)) for g in np.linspace(3.6, 5.6, 7)], .006, '#d8fff6', on='shell', depth=.1)
        for s_ in (-1, 1): t.stroke([(s_ * .36, .30, -.30), (s_ * .36, .27, -.05), (s_ * .36, .32, .06), (s_ * .36, .26, .22)], .006, INK, on='shell', depth=.05)

        def face(cv):
            cv.shape(ellipse((0, 0), 46, 38), '#b8e83a', 3); [cv.put(cv.mask(ellipse((x_, 8), r_)), c_) for x_, q_ in ((-17, 13), (16, 9)) for r_, c_ in ((q_ + 3, INK), (q_, '#fffaf0'), (4.5, INK))]; cv.brush([(-22, -22), (-8, -14), (4, -20), (22, -13)], 5)
        t.decal((-.17, .69 + UP, .23), (0, 1, 0), .17, lambda cv: face(cv), on='shell', depth=.06, up=(0, 0, 1))

        def tape(cv): cv.shape([(-46, -14), (-42, -9), (-46, -3), (-41, 3), (-46, 9), (-43, 14), (43, 14), (46, 8), (41, 3), (46, -3), (42, -9), (45, -14)], '#c9ced8', 2)
        t.decal((.06, .69 + UP, .02), (0, 1, 0), .22, lambda cv: tape(cv), on='shell', depth=.06, up=(0, 0, 1)); return
    for s_ in (-1, 1):                                                                                                            # two belts, stitches, patches, trip stickers without words
        t.fill(s * t.edge(np.abs(x - s_ * .185) - .036) * (~up | (z < .40)), INK); t.fill(s * t.edge(np.abs(x - s_ * .185) - .028) * (~up | (z < .40)), '#7a2c22')
        for k in (-.022, .022): t.stitch([(s_ * .185 + k, .69 + UP, .33), (s_ * .185 + k, .69 + UP, -.46)], w=.0045, on='shell')

    def patch(cv, c='#8a9a3a'): cv.shape([(-36, -30, 1), (-33, 32, 1), (30, 35, 1), (36, -33, 1)], c, 2.2); [cv.brush([(a, 30 + 0 * a), (a + 2, 44)], 3.2, '#fff0c8') for a in (-24, -6, 12, 26)]; [cv.brush([(a, -28), (a - 2, -42)], 3.2, '#fff0c8') for a in (-24, -6, 12, 26)]; [cv.brush([(33, a), (46, a + 2)], 3.2, '#fff0c8') for a in (-20, 0, 20)]; [cv.brush([(-33, a), (-46, a + 2)], 3.2, '#fff0c8') for a in (-20, 0, 20)]
    t.decal((.02, .69 + UP, .20), (0, 1, 0), .20, lambda cv: patch(cv), on='shell', depth=.06, up=(0, 0, 1)); t.decal((-.36, .28, -.15), (-1, 0, 0), .17, lambda cv: patch(cv, '#ffcb2a'), on='shell', depth=.06); t.decal((.36, .29, .10), (1, 0, 0), .16, lambda cv: patch(cv, '#35b8a8'), on='shell', depth=.06)

    def palm(cv):                                                                                                                 # a sticker: sun and palm
        cv.shape(ellipse((0, 0), 46, 38), '#35c8d8', 3); cv.put(cv.mask(ellipse((14, 8), 15)), '#ffcb2a'); cv.brush([(-14, -30), (-10, -6), (-14, 12)], 6, '#7a2c22'); [cv.brush([(-14, 12), (-14 + a * .6, 12 + b * .9), (-14 + a, 12 + b * .3)], 7, '#1f8a4a') for a, b in ((24, 14), (-22, 14), (18, 0), (-18, 0))]
    t.decal((.0, .69 + UP, -.20), (0, 1, 0), .19, lambda cv: palm(cv), on='shell', depth=.06, up=(0, 0, 1))


@f.skin('b')
def _(f):
    f.coat('sleeve', '#ffcb2a', shade='#a8501c', hi='#ffffff', scuff=0, grime=.2)
    f.coat('shell', '#1fc0aa', shade='#0a4a6a', hi='#c8fff0', shine=.30, scuff=.5, grime=.3); f.coat('rim', '#0e6a74', shade='#0a3050', scuff=0, grime=0); f.coat('band', '#ff8a2a', shade='#a0381c', hi='#ffe0a0', shine=.3, scuff=.3, grime=0); f.coat('strap', '#ff8a2a', shade='#a0381c', shine=.3, scuff=0, grime=0); f.coat('cap', '#ff8a2a', shade='#a0381c', shine=.3, scuff=.4, grime=0); f.coat('pin', '#fffaf0', shade='#90a8d0', scuff=0, grime=0); f.coat('sock', '#ff7a2a', shade='#8a2a3a', scuff=0, grime=0); f.coat('brass', '#dfe6f2', shade='#5a6496', shine=.6, scuff=0, grime=0)
    for s_ in 'LR': f.coat('lid' + s_, '#dfe6f2', shade='#5a6496', shine=.6, scuff=0, grime=0)
    f.eyes = [(n, at, R, r, fl, rgb('#8f6ae8'), .74, .30, sl, 3, rg) for n, at, R, r, fl, ir, irr, pu, sl, ve, rg in f.eyes]


@f.skin('c')
def _(f):
    f.coat('sleeve', '#35d8c0', shade='#12607a', hi='#ffffff', scuff=0, grime=.2)
    f.coat('shell', '#6a3fc0', shade='#28124e', hi='#d0b0ff', rim='#a080ff', shine=.12, scuff=.5, grime=.3); f.coat('rim', '#30104a', shade='#1c0a34', scuff=0, grime=0); f.coat('band', '#ffcb45', shade='#94561a', shine=.4, scuff=.2, grime=0); f.coat('strap', '#ff7a2a', shade='#8a2a2a', scuff=0, grime=0); f.coat('cap', '#ffcb45', shade='#94561a', shine=.4, scuff=.4, grime=0); f.coat('pin', '#ffb84a', shade='#a0481c', scuff=0, grime=0); f.coat('sock', '#fff0c8', shade='#a07aa0', scuff=0, grime=0); f.coat('brass', '#ffcb45', shade='#94561a', shine=.6, scuff=0, grime=0)
    for s_ in 'LR': f.coat('lid' + s_, '#ffcb45', shade='#94561a', shine=.6, scuff=0, grime=0)
    f.eyes = [(n, at, R, r, fl, rgb('#a4f03c'), .80, .55, .42, 0, rg) for n, at, R, r, fl, ir, irr, pu, sl, ve, rg in f.eyes]


# ---- moves
SW = [(['tongue1', 'tongue2'], 2.6, .2, .9), (['grip'], 3.4, .18, 1.), (['slv1', 'slv2'], 2.4, .16, 1.), (['stk1', 'stk2'], 2.7, .16, 1.)]


def drape(p, a, b=None, c=0.): b = a if b is None else b; p.rot('slv1', 0, 0, -a); p.rot('slv2', 0, 0, -a * .35 - c); p.rot('stk1', 0, 0, b); p.rot('stk2', 0, 0, b * .35 + c)                 # noqa: E302,E704 what hangs out goes up


def gate(p, a, e=0., e2=None, look=(0, 0)):                                                                                       # lid open by a degrees; e = how awake (0 = latches, 1 = wide)
    p.rot('lid', -a); k = ss(0, 40, a) * 1.; e2 = e if e2 is None else e2; p.size('wash', 1, .80 + .20 * k, 1); p.rot('haspL', a); p.rot('haspR', a); g = ss(15, 60, a)
    for s, w in (('L', e), ('R', e2)): p.rot('lid' + s, -74 * w + a * w); p.rot('eye' + s, look[1] + a * w, look[0]); p.move('eye' + s, z=.10 * g, y=-.02 * g); p.move('lid' + s, z=.10 * g, y=-.02 * g)
    return p


def lick(p, k, a=0.): p.rot('tongue', -8 * k); p.rot('tongue1', 30 * k + a); p.size('tongue', 1 + .5 * k, 1, 1 + .35 * k)            # noqa: E302,E704


def idle(p, t, u):                                                                                                                # one latch lifts, looks round, was never there
    a = bump(u, .30, .72); w = ss(.40, .46, u) * (1 - ss(.56, .62, u)); g = ss(.42, .47, u) - 2 * ss(.50, .54, u) + ss(.58, .62, u); p.squash('body', 1 + .014 * wave(u, 2)); gate(p, 3.0 * a, 0, .62 * w, (24 * g, 0)); p.rot('body', 0, 0, 1.5 * wave(u, 1)); p.rot('grip', 4 * wave(u, 2)); drape(p, 5 * wave(u, 1) + 34 * w, 4 * wave(u, 1, .3))


f.clip('idle', 3., loop=True, fn=idle, follow=SW)


def feet(p, u, L_, lift):
    for k, h in (('FL', 0.), ('BR', 0.), ('FR', .5), ('BL', .5)): z, y, on = stride(u, L_, lift, .5, h); p.move('foot' + k, z=z, y=y); p.rot('foot' + k, 0 if on else 25)


def move(p, t, u): feet(p, u, .60, .09); b = abs(np.sin(TAU * u)); p.move('body', y=.035 * b); p.rot('body', 2.5 * wave(u, 2, .1), 4 * wave(u, 1), 5 * wave(u, 1, .1)); gate(p, 5 * max(0, wave(u, 2, .15)), 0); p.rot('grip', 14 * wave(u, 2, .2)); p.rot('tongue2', 14 * wave(u, 2, .1)); drape(p, 26 + 20 * wave(u, 2, .1), 26 - 20 * wave(u, 2, .1), 10 * wave(u, 2, .3)); p.rot('slv', 0, 14 * wave(u, 1)); p.rot('stk', 0, 14 * wave(u, 1))                                             # noqa: E302,E704


f.clip('move', .353, loop=True, fn=move, events=[(0., 'step'), (.176, 'step')])


def rear(p, k, sh=0.):                                                                                                            # up on the hind socks
    p.rot('body', -26 * k, 0, sh); p.move('body', y=.15 * k, z=-.05 * k)
    for s, x in (('FL', -1), ('FR', 1)): p.move('foot' + s, y=.27 * k, z=.05 * k, x=.05 * x * k); p.rot('foot' + s, -30 * k)


def tell_chomp(p, t, u): k = key(t, (0, 0), (.12, -.06, 'out'), (.36, 1, 'back'), (.60, 1)); b = ramp(t, .34, .44) * (1 - ramp(t, .52, .6)) * np.sin(t * 58); rear(p, k, 2 * b); gate(p, 78 * k + 2.5 * b, max(k, 0), None, (0, -4)); lick(p, k, 6 * b); drape(p, 118 * k, 96 * k, 16 * b)                                                                             # noqa: E302,E704


f.clip('tell_chomp', .60, fn=tell_chomp, events=dict(open=.2), follow=SW)


def do_chomp(p, t, u):
    k = key(t, (0, 1), (.10, 1), (.17, 0, 'in')); s = bump(t, .13, .40); rear(p, k); p.rot('body', 15 * s); p.move('body', z=.34 * bump(t, .06, .5), y=.06 * bump(t, .03, .20)); a = 78 * k + 22 * bump(t, .20, .36) + 14 * bump(t, .36, .48); gate(p, a, 1 - ramp(t, .5, .66)); lick(p, k); p.squash('body', 1 - .12 * bump(t, .16, .32)); drape(p, 118 * k + 50 * bump(t, .20, .60), 96 * k + 50 * bump(t, .20, .64))
    for n in FEET: p.move('foot' + n, z=.30 * bump(t, .06, .5), y=.06 * bump(t, .05, .18))


f.clip('do_chomp', .70, fn=do_chomp, events=dict(strike=.17), follow=SW)


def open_(p, t, u):                                                                                                               # a belly full of laundry, proud of it; the pile breathes
    w = wave(u, 1); gate(p, 66 + 5 * wave(u, 1, .2), 1., None, (14 * wave(u, 1, .3), -6)); p.rot('body', -9 + 2 * w, 0, 3 * wave(u, 1, .25)); p.move('body', y=.03); p.size('wash', 1.08 + .05 * w, 1.75 + .13 * wave(u, 2), 1.08 + .05 * w); lick(p, 1, 8 * w); p.rot('tongue2', 0, 12 * wave(u, 1, .2)); p.rot('lidL', 10); p.rot('lidR', 10); drape(p, 22 + 10 * w, 22 - 10 * w)


f.clip('open', 1.6, loop=True, fn=open_, follow=SW)


def shut(p, t, u): k = key(t, (0, 1), (.10, 1.12), (.24, 0, 'in')); gate(p, 66 * k + 9 * bump(t, .25, .38), 1 - ramp(t, .28, .46)); p.rot('body', -9 * k + 7 * bump(t, .2, .42)); p.move('body', y=.03 * k); p.squash('body', 1 - .12 * bump(t, .22, .42)); lick(p, k); drape(p, 22 * k + 60 * bump(t, .12, .45))                                                                       # noqa: E302,E704


f.clip('shut', .55, fn=shut, events=dict(land=.24), follow=SW)


def spawn(p, t, u):
    y = key(t, (0, 1.3), (.22, 0, 'in'), (.32, .10, 'out'), (.42, 0, 'in')); q = bump(t, .21, .34) + .5 * bump(t, .41, .54); p.move('root', y=y); p.squash('body', 1 - .24 * q); p.rot('body', 10 * bump(t, 0, .24), 0, 9 * bump(t, .2, .46)); e = ss(.42, .50, t) * (1 - ss(.74, .84, t)); gate(p, 26 * bump(t, .21, .42) + 5 * e, e, None, (22 * np.sin((t - .5) * 18) * e, 0)); drape(p, 110 * (1 - ramp(t, .16, .36)) + 40 * bump(t, .34, .6))


f.clip('spawn', 1., fn=spawn, events=dict(land=.22), follow=SW, floor=None)


def hurt(p, t, u): k = bump(u, -.3, 1.); gate(p, 24 * k, .9 * k, None, (0, -10 * k)); p.rot('body', -8 * k, 6 * k, 7 * k); p.squash('body', 1 + .05 * k); lick(p, .7 * k); drape(p, 70 * k)                                                                                                                          # noqa: E302,E704


f.clip('hurt', .28, fn=hurt, follow=SW)


def stun(p, t, u):                                                                                                                # lies open, everything hangs out
    c, s = np.cos(TAU * u), np.sin(TAU * u); gate(p, 118 + 5 * c, .55, .75, (24 * c, 20 * s)); p.move('body', y=-.115); p.rot('body', 2 * c, 0, 4 * s); lick(p, 1, 20 + 8 * s); p.rot('tongue1', 0, 14 * c); p.size('wash', 1.1, 1.75 + .10 * wave(u, 2), 1.1); drape(p, 48 + 5 * c, 52 + 5 * s, 14)
    for n, (x, z) in FEET.items(): p.move('foot' + n, x=.13 * np.sign(x), z=.08 * np.sign(z)); p.rot('foot' + n, 0, 40 * np.sign(x))


f.clip('stun', 1.6, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                               # winks, chews the tie
    k = key(t, (0, 0), (.16, 1, 'back'), (.95, 1), (1.1, 0)); n = k * abs(np.sin(t * 16)); w = bump(t, .40, .78); gate(p, 14 * n * (1 - w) + 6 * k, k, k * (1 - 1.1 * w), (10 * k, 0)); p.rot('body', -5 * k, 0, 9 * w); p.rot('tongue1', 26 * n); p.rot('tongue2', 24 * n); drape(p, 105 * k, 0, 26 * k * np.sin(t * 20))


f.clip('taunt', 1.1, fn=taunt, follow=SW)


def die(p, t, u):                                                                                                                 # bursts open, the lid goes too far
    a = key(t, (0, 0), (.14, 96, 'back'), (.50, 78), (.78, 172, 'in'), (.88, 160, 'out'), (.98, 172, 'in')); b = ramp(t, .10, .60); h = bump(t, 0, .34); gate(p, a, 1 - .85 * ramp(t, .7, .9), None, (0, -16 * h)); p.move('body', y=.16 * h - .115 * b); p.rot('body', -10 * h, 0, 6 * bump(t, .3, .7)); p.size('wash', 1 + .06 * h, 1 + 1.5 * h, 1 + .06 * h); lick(p, 1, 26 * b); p.squash('body', 1 - .12 * bump(t, .74, .92)); drape(p, 100 * h + 50 * b, 110 * h + 54 * b, 14 * b)
    for n, (x, z) in FEET.items(): p.move('foot' + n, x=.14 * np.sign(x) * b, z=.09 * np.sign(z) * b, y=.10 * h); p.rot('foot' + n, 0, 45 * np.sign(x) * b)


f.clip('die', 1.1, fn=die, events=dict(land=.78), follow=SW)

f.hit('head', 'box', (.74, .34, 1.04), (0, .07, .10), 'armor'); f.hit('lid', 'box', (.74, .28, 1.04), (0, .12, .47), 'armor'); f.hit('wash', 'box', (.60, .34, .80), (0, .08, .04), 'weak', 'open'); f.hit('eyeL', 'sphere', .13, (0, 0, 0), 'soft'); f.hit('eyeR', 'sphere', .13, (0, 0, 0), 'soft'); f.hit('tongue1', 'box', (.22, .30, .16), (0, -.12, .07), 'weak'); f.hit('body', 'box', (.62, .24, .86), (0, -.08, 0), 'armor')
f.point('mouth', 'head', (0, .52, .30), model=True); f.point('wash', 'wash', (0, .36, 0), model=True)

if __name__ == '__main__': f.main()
