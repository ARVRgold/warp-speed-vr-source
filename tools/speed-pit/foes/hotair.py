"""HOT AIR: a blimp who thinks he is an admiral. Striped hull with a face on the bow, silver mustache, monocle on a chain, top hat, medals he gave himself; below hangs a wicker basket full of sandbags.
Four glowing red valves round his belly are what holds his opinion of himself up. Open one and he whistles round the sky, mustache first. Patches everywhere: it has happened before.
Valves keep numbers 1 left front, 2 right front, 3 left back, 4 right back. `whistle` = valves blown open, steam, flapping patches; `ram` ends in the ram pose and holds it; `puff` blows from .1 s before `fire` to 2.45 s."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f4 import *                                                                                                                 # noqa: F401,F403

f = Foe('hotair', 'HOT AIR', 'Full of it. Has always been full of it.', floor=FLOOR, size=9.0, radius=2.6, height=6.6, tex=2048, pen=.026, accent='#ff4fa0', stats=dict(hp=2600, speed=2.6), stride=0, aim='head', aimLimit=(14, 10), outline=2.0, pitch=7, ground=False)
AX, RR, ZM, FR, BK = 3.5, 2.05, .5, 3.25, 4.85                                                                                    # axis height, fattest radius, where, length to bow and stern


def rz(z): z = np.asarray(z, float); return RR * np.where(z > ZM, np.maximum(0, 1 - np.clip((z - ZM) / FR, 0, 1) ** 2.5) ** .435, np.maximum(0, 1 - np.clip((ZM - z) / BK, 0, 1) ** 1.8) ** .95)
def bow(x, y): return ZM + FR * max(0., 1 - (np.hypot(x, y - AX) / RR) ** 2.3) ** .4                                                # noqa: E302  how far forward the face is at (x, y)
def on(x, y, up=0.): z = bow(x, y); e = .02; n = V3(-(bow(x + e, y) - bow(x - e, y)) / 2 / e, -(bow(x, y + e) - bow(x, y - e)) / 2 / e, 1); n /= np.linalg.norm(n); return V3(x, y, z) + n * up, n      # noqa: E302,E704
def side(z, a, up=0.): a = np.radians(a); r = float(rz(z)); s = float(rz(z + .05) - rz(z - .05)) / .1; n = V3(np.sin(a), np.cos(a), -s); n /= np.linalg.norm(n); return V3(np.sin(a) * r, AX + np.cos(a) * r, z) + n * up, n    # noqa: E302,E704  a = degrees from the top, + = his left hand side is minus


VA = {1: (1.6, -110), 2: (1.6, 110), 3: (-1.6, -112), 4: (-1.6, 112)}
f.bone('root', None, (0, 0, 0)); f.bone('all', 'root', (0, AX, 0)); f.bone('body', 'all', (0, AX, 0)); f.bone('head', 'body', (0, AX, 1.3)); f.bone('tail', 'body', (0, AX, -1.6)); f.bone('fins', 'tail', (0, AX, -3.0)); f.bone('prop', 'tail', (0, AX, -4.40))
f.bone('basket', 'all', (0, 1.75, -.2)); f.bone('sackL', 'basket', (-.80, .82, -.2)); f.bone('sackR', 'basket', (.80, .82, -.2)); f.bone('anchor', 'basket', (0, .62, 1.0))
for n, (z, a) in VA.items(): q, d = side(z, a, .1); f.bone('valve%d' % n, 'body', q); f.bone('steam%d' % n, 'body', q + d * .45)
f.bone('nose', 'head', (0, 3.88, 3.55)); f.bone('mouth', 'head', (0, 2.76, 3.45)); f.bone('mono', 'head', (.70, 4.36, 3.45)); f.bone('hat', 'head', (0, 5.40, 1.62)); f.bone('hat1', 'hat', (0, 5.95, 1.62)); f.bone('bow', 'head', (0, 1.72, 2.40))
MU = V3((.10, 3.52, 3.75), (1.15, 3.24, 3.60), (2.10, 3.55, 2.95))
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = V3(s, 1, 1); f.bone('cheek' + S_, 'head', on(s * 1.34, 3.86)[0]); f.bone('brow' + S_, 'head', on(s * .72, 5.02)[0]); f.bone('flap' + S_, 'body', side(-1.0, s * 38)[0])
    for k in range(3): f.bone('mu%d%s' % (k, S_), 'mu%d%s' % (k - 1, S_) if k else 'head', MU[k] * m)


def WB(V): h, t = ss(1.0, 2.7, V[:, 2]), ss(-1.3, -3.3, V[:, 2]); return dict(head=h, tail=t, body=1 - h - t)


# ---- the hull: sixteen gores, a face where the bow is
ZF = [ZM + FR * np.sin(q) for q in np.linspace(0, np.pi / 2, 12)]; ZB = [ZM - BK * q for q in (1., .985, .95, .89, .81, .71, .60, .49, .37, .25, .12)]; ZS = ZB + ZF
f.add('hull', turned([(float(rz(z)) if 0 < i < len(ZS) - 1 else 0, z) for i, z in enumerate(ZS)], 32, edge=99, zones=['stern' if z < -3.9 else 'face' if z > 2.1 else 'gore' for z in ZS[1:]], shape=lambda a, y: 1 + .016 * np.cos(a * 16) * (y < 2.0)).at((0, AX, 0), R=look(V3(0, 0, 1))), 'gore', WB, dens=1.1, contact=.6)
f.add('collar', ring((0, AX, 2.10), float(rz(2.10)) + .02, .125, 34, 7, (90, 0, 0)), 'gold', 'head', contact=.5); f.add('rope', ring((0, AX, -2.35), float(rz(-2.35)) + .02, .055, 28, 5, (90, 0, 0)), 'gold', 'tail', contact=.4, line=.8)

# ---- the face
f.eye('eyeL', on(-.70, 4.36, -.10)[0], .50, 'head', deg=(4, -5, 0), flat=.80, white='#fffbee', iris='#3aa0ff', pupil=.40, irisr=.60, lid='#f2a878', lidopen=30, lidtilt=-9, glow=.35, veins=3, n=18, dens=1.3)
for n in ('eyeL', 'eyeR'): f.get(n).contact = 0
f.add('mono', merge(ring((0, 0, 0), .60, .060, 24, 7, (90, 0, 0))).at(on(.70, 4.36, .24)[0], R=rot((4, 5, 0))), 'gold', 'mono', contact=.3); a, b = on(1.24, 4.16, .22)[0], side(2.12, 118, .16)[0]; f.add('chain', wire([a, lerp(a, b, .35) + V3(.42, -.42, .22), lerp(a, b, .75) + V3(.36, -.26, .16), b], .032, 5, 12), 'gold', lambda V: (lambda k: dict(mono=k, head=1 - k))(ss(3.2, 4.2, V[:, 1])), contact=.2, line=.7)
f.add('nose', globe((0, 3.90, 3.86), (.40, .36, .40), 14, 10), 'nose', 'nose', contact=.6)
MP = V3((.03, 3.56, 3.86), (.42, 3.46, 4.02), (.95, 3.26, 3.86), (1.45, 3.20, 3.52), (1.90, 3.40, 3.14), (2.16, 3.76, 2.90), (2.12, 4.14, 2.84), (1.86, 4.26, 2.92), (1.72, 4.06, 3.02), (1.84, 3.92, 3.06))
f.add('muL', pipe([(-q[0], q[1], q[2]) for q in MP], [.22, .33, .34, .29, .22, .17, .125, .10, .075, .045], 10, 30, cap='flat'), 'must', Chain(['mu%dL' % k for k in range(3)], (-2.1, 4.3, 2.8), .8), contact=.6); f.mirror('muL')
MO, MN = on(0, 2.76, .0); MR = look(MN); f.add('lips', turned([(.17, -.10), (.36, -.10), (.44, .02), (.42, .13), (.31, .20), (.21, .15), (.17, .04), (.171, -.099)], 18).at(MO, R=MR), 'lip', 'mouth', contact=.4); f.add('maw', turned([(0, -.02), (.20, -.02), (.20, .03), (0, .03)], 14).at(MO, R=MR), 'maw', 'mouth', contact=0, line=.3)
f.add('cheekL', globe((0, 0, 0), (.44, .40, .20), 12, 8).at(on(-1.34, 3.86, .0)[0], R=look(on(-1.34, 3.86)[1]) @ look(V3(0, 0, 1)).T), 'cheek', 'cheekL', contact=.2, line=.6); f.mirror('cheekL')
f.add('browL', pipe([on(-.16, 4.90, .26)[0], on(-.50, 5.02, .30)[0], on(-.92, 5.00, .28)[0], on(-1.30, 4.72, .16)[0]], [.07, .17, .16, .05], 8, 10, flat=.8), 'must', 'browL', contact=.5); f.mirror('browL')
HR = rot((10, 0, -13)); HT = lambda m: m.at((0, 5.36, 1.62), R=HR)                                                                # noqa: E731
f.add('brim', HT(turned([(0, .02), (.92, .06), (1.04, .13), (1.03, .19), (.90, .15), (.60, .11), (0, .11)], 24)), 'hat', 'hat', contact=.6); f.add('crown', HT(turned([(0, .08), (.60, .08), (.61, .30), (.64, .85), (.70, 1.10), (.67, 1.15), (0, 1.12)], 22, zones=['hat', 'band', 'hat', 'hat', 'hat', 'hat'])), 'hat', lambda V: (lambda k: dict(hat1=k, hat=1 - k))(ss(5.6, 6.2, V[:, 1])), contact=.4)
f.add('feather', HT(plate([(0, 0), (.14, .30), (.18, .70), (.05, 1.05), (-.16, .72), (-.14, .32)], .05, .015).at((.66, .22, .10), deg=(0, 20, -28))), 'pink', 'hat1', wobble=.6, contact=.3)
f.add('bow', merge(rounded((.26, .30, .26), .08, at=(0, 1.62, 2.52)), *[plate([(0, .06), (s * .62, .34), (s * .70, .0), (s * .62, -.34), (0, -.06)], .20, .06, dome=.05).at((s * .06, 1.62, 2.50)) for s in (-1, 1)]), 'pink', 'bow', contact=.4)

# ---- four valves: brass seat, red dome, red wheel. And what comes out of them
def valve(m, n, up=0.): q, d = side(*VA[n], up); return m.at(q, R=look(d))                                                         # noqa: E302,E704
f.add('seat', same([valve(turned([(0, -.12), (.56, -.12), (.60, -.02), (.56, .07), (.40, .10), (.34, .20), (.38, .26), (0, .26)], 18), n) for n in VA]), 'gold', 'body', contact=.6)
CAP = merge(turned([(0, .16), (.40, .16), (.45, .22), (.43, .34), (.32, .47), (.14, .54), (0, .55)], 14, edge=60), ring((0, .66, 0), .46, .075, 14, 6), *[pipe([(0, .62, 0), (np.sin(a) * .42, .66, np.cos(a) * .42)], .045, 5, 2, cap='flat') for a in (0, 2.1, 4.2)], globe((0, .67, 0), .12, 7, 4))
for n in VA: f.add('cap%d' % n, valve(CAP, n), 'hot', 'valve%d' % n, contact=0, line=.9) if n == 1 else None
def seat(n): q, d = side(*VA[n]); return dict(R=look(d) @ look(side(*VA[1])[1]).T, pos=q - look(d) @ look(side(*VA[1])[1]).T @ side(*VA[1])[0])          # noqa: E302,E704
for n in (2, 3, 4): f.again('cap1', 'cap%d' % n, 'valve%d' % n, **seat(n))
PL = merge(*[globe((np.sin(k * 2.2) * .10 * k, .55 + .42 * k, np.cos(k * 2.2) * .10 * k), r, 8, 5) for k, r in enumerate((.26, .38, .50, .42))], horn((0, .15, 0), (0, 1.3, 0), .24, n=7, rows=3))
f.add('steam1', valve(PL, 1), 'steam', 'steam1', contact=0, line=.5, dens=.6)
for n in (2, 3, 4): f.again('steam1', 'steam%d' % n, 'steam%d' % n, **seat(n))

# ---- patches that never held, fins, propeller
def flap(u, v): a = np.radians(-(38 + 26 * v)); z = -1.55 + 1.15 * u; r = rz(z) + .055 + .03 * np.sin(np.pi * v); return np.stack([np.sin(a) * r, AX + np.cos(a) * r, z], 1)       # noqa: E302,E704
f.add('flapL', solid(sheet(flap, 5, 5, .045, zones=('pink', 'pink'))), 'pink', 'flapL', contact=.7, line=.8); f.mirror('flapL')
FM = V3((0, 0, 1), (0, 1, 0), (-1, 0, 0)); FO_ = [(2.35, .55), (3.10, 1.50), (3.85, 2.02), (4.55, 1.95), (4.62, 1.45), (4.05, .20), (3.4, .1)]
f.add('fin', same([plate(FO_, .12, .035).at(R=rot((0, 0, d)) @ FM).at((0, AX, 0)) for d in (0, 90, 180, 270)]), 'fin', 'fins', contact=.6)
f.add('hub', turned([(0, -.10), (.20, -.10), (.22, .06), (.14, .22), (0, .27)], 12).at((0, AX, -4.36), R=look(V3(0, 0, -1))), 'gold', 'prop', contact=.3); f.add('blades', [plate([(.02, -.05), (.30, -.17), (.95, -.20), (1.10, 0), (.90, .12), (.30, .08)], .05, .015).at(deg=(26, 0, 0)).at(deg=(0, 0, d)).at((0, AX, -4.46)) for d in (0, 120, 240)], 'wood', 'prop', contact=.3)

# ---- the basket
f.add('box', rounded((1.36, .74, 1.96), .12, at=(0, .43, -.20), taper=1.14), 'wick', 'basket', contact=.6); f.add('rail', pipe([(-.78, .84, -1.24), (.78, .84, -1.24), (.78, .84, .84), (-.78, .84, .84)], .085, 7, 28, closed=True, smooth=False), 'wood', 'basket', contact=.4); f.add('skid', same([pipe([(x, .07, -1.10), (x, .06, -.2), (x, .07, .72)], .07, 6, 3) for x in (-.48, .48)]), 'wood', 'basket', contact=.4)
RO = [(s, z) for s in (-1, 1) for z in (-1.05, -.2, .65)]; f.add('ropes', same([wire([(s * .74, .84, z), (s * .98, 1.36, z), (s * 1.24, AX - np.sqrt(max(rz(z) ** 2 - 1.24 ** 2, 0)) + .05, z)], .042, 5, 5) for s, z in RO]), 'cord', lambda V: (lambda k: dict(body=k, basket=1 - k))(ss(.95, 1.75, V[:, 1])), contact=.4, line=.7)
SK = merge(turned([(0, -.62), (.16, -.60), (.25, -.44), (.24, -.24), (.13, -.08), (.07, -.02), (.15, .07), (0, .06)], 10), ring((0, -.02, 0), .085, .03, 8, 4).zoned('cord'))
for S_, s in (('L', -1), ('R', 1)):
    if s < 0: f.add('sackL', same([SK.at((-.98, .76 - .06 * (k % 2), z), deg=(0, 40 * k, -5)) for k, z in enumerate((-.92, -.38, .16, .66))]), 'sack', 'sackL', contact=.5, line=.8)
f.mirror('sackL'); f.add('anchor', merge(pipe([(0, .62, 1.0), (0, .02, 1.04)], .05, 6, 2), pipe([(-.30, .26, 1.05), (-.20, .08, 1.06), (0, .0, 1.06), (.20, .08, 1.06), (.30, .26, 1.05)], [.03, .055, .065, .055, .03], 6, 9), pipe([(-.18, .50, 1.03), (.18, .50, 1.03)], .04, 6, 2)), 'gold', 'anchor', contact=.4, line=.8)

f.coat('gore', '#3a44dc', shade='#171a80', hi='#aab8ff', shine=.10, grime=.15); f.coat('stern', '#ffcf3a', shade='#b8501c', hi='#fff6b0', shine=.25); f.coat('face', '#ffc79a', shade='#c0587a', hi='#fff0d8', shine=.12, grime=.05); f.coat('nose', '#ff8a7a', shade='#b83a5c', hi='#ffe0d0', shine=.45, grime=0); f.coat('cheek', '#ff9aa0', shade='#d0507a', hi='#ffe4e0', shine=.2, grime=0)
f.coat('gold', '#ffcf3a', shade='#b8501c', hi='#fffac0', shine=.45, grime=.05); f.coat('must', '#f4f4ff', shade='#8078c0', hi='#ffffff', shine=.12, grime=0); f.coat('lip', '#e8507a', shade='#8a1450', hi='#ffc8d4', shine=.35, grime=0); f.coat('maw', '#3a0a34', shade='#180418', light=0, crease=0); f.coat('hat', '#3a2470', shade='#160a38', hi='#9a84e8', shine=.25, grime=0); f.coat('band', '#ff4fa0', shade='#a01468', shine=.1)
f.coat('pink', '#ff4fa0', shade='#a01468', hi='#ffd0e6', shine=.08, grime=.1); hot(f, 'hot'); f.coat('steam', '#ffffff', shade='#c8b8f0', hi='#ffffff', glow=.55, ao=.2, crease=0, grime=0, scuff=0, shine=0); f.coat('fin', '#fff0d4', shade='#b888b0', hi='#ffffff', shine=.08, grime=.15); f.coat('wood', '#b8622e', shade='#5a2230', hi='#ffc890', shine=.15); f.coat('wick', '#e0a050', shade='#8a3e30', hi='#ffe2a8', grime=.15); f.coat('cord', '#fff0d0', shade='#a87a78'); f.coat('sack', '#d89a58', shade='#84383a', hi='#ffe2b0', scuff=.4)


@f.under
def stripes(t):
    x, y, z = t.P.T; a = np.arctan2(x, y - AX); r = np.hypot(x, y - AX); g = t.at('gore'); e = np.mod(a * 16 / TAU + .5, 1) * TAU / 16 * r; t.fill(g * (np.mod(np.floor(a * 16 / TAU + .5), 2) == 0), '#fff0d4'); t.fill(g * t.edge(np.minimum(e, TAU / 16 * r - e) - .018), '#171a80')      # gores with their seams
    t.fill(g * t.line(z + 2.62, .05), '#ffcf3a'); t.fill(g * t.line(z - 1.80, .05), '#ffcf3a')
    n, d, k = t.along([(-q[0], q[1], q[2]) for q in MP]); t.fill(t.at('muL') * t.edge(np.abs(np.sin(k * 2.5 + n * 1.1)) * .09 - .012), '#a49ad8')                # combed
    f_ = t.at('fin'); u = np.maximum(np.abs(x), np.abs(y - AX)); t.fill(f_ * t.bands(u - .35 * z, .62, .5), '#ff4fa0'); w = t.at('wick'); c = np.where(np.abs(t.N[:, 0]) > .6, z, x); q = np.mod(np.floor(y / .10), 2); t.fill(w * t.edge(np.abs(np.mod(c + q * .11, .22) - .11) - .018), '#8a3e30'); t.fill(w * t.line(np.mod(y, .10) - .05, .008), '#8a3e30'); b = t.at('wood') * t.at('blades'); t.fill(b * (np.hypot(x, y - AX) > .88), '#ffcf3a')


@f.over
def ink(t):
    def patch(col, sh=0):                                                                                                         # noqa: E306
        def draw(cv):
            q = [[(-36, -30), (-32, 34), (30, 37), (38, -28)], [(-38, -20), (-26, 36), (34, 30), (28, -36)], [(-30, -36), (-38, 28), (28, 38), (36, -26)]][sh]; cv.shape(q, col, 3)
            for i in range(4):
                a, b = V3(*q[i], 0)[:2], V3(*q[(i + 1) % 4], 0)[:2]; d = (b - a) / np.linalg.norm(b - a); n = V3(-d[1], d[0], 0)[:2]
                for k in (.16, .39, .62, .85): m = a + (b - a) * k; cv.brush([tuple(m - n * 6), tuple(m + n * 6)], 2.6)
        return draw
    for z, a, w, col, sh, tilt in ((.55, 62, .95, '#ffb02a', 0, 8), (.1, -78, 1.05, '#28c8c0', 1, -10), (-2.0, 95, .85, '#ff4fa0', 2, 14), (-2.1, -104, .80, '#ffb02a', 0, -8), (-.2, 158, .85, '#28c8c0', 1, 5), (-.5, 4, .95, '#ffb02a', 2, 10), (1.2, 26, .7, '#28c8c0', 0, 12)):
        q, n = side(z, a); u = rot((0, 0, 0)) @ V3(0, 0, 1) if abs(n[1]) > .8 else V3(0, 1, .2); t.decal(q, n, w, patch(col, sh), up=u, on='gore', depth=.5)
    def medals(cv):                                                                                                               # noqa: E306
        for i, (x, c) in enumerate(((-30, '#ff4fa0'), (0, '#28c8c0'), (30, '#ffb02a'))): cv.shape([(x - 9, 34), (x + 9, 34), (x + 7, 4), (x - 7, 4)], c, 2.4); cv.shape(ellipse((x, -10), 13, 13), '#ffe04a', 2.8); cv.shape([(x + 8 * np.sin(k * TAU / 10) * (1 if k % 2 == 0 else .45), -10 + 8 * np.cos(k * TAU / 10) * (1 if k % 2 == 0 else .45)) for k in range(10)], '#c8701c', 0)
    q, n = side(1.05, -72); t.decal(q, n, 1.05, medals, on='gore', depth=.5)
    for s in (-1, 1):                                                                                                             # lines of good living round the eyes and cheeks
        t.stroke([on(s * .30, 4.02)[0], on(s * .62, 3.84)[0], on(s * 1.0, 3.86)[0]], .022, '#a03a5c', on='face', depth=6); t.stroke([on(s * 1.42, 4.62)[0], on(s * 1.62, 4.50)[0]], .020, '#a03a5c', on='face', depth=6); t.stroke([on(s * 1.40, 4.40)[0], on(s * 1.64, 4.24)[0]], .020, '#a03a5c', on='face', depth=6)
        t.stroke([on(s * .55, 2.62)[0], on(s * .70, 2.86)[0]], .022, '#a03a5c', on='face', depth=6)
    t.stroke([on(-.3, 2.20)[0], on(0, 2.13)[0], on(.3, 2.20)[0]], .024, '#a03a5c', on='face', depth=6); t.stroke([(.12, 4.12, 4.06), (.20, 4.02, 4.14)], .05, '#ffffff', on='nose', depth=2)
    a = lambda z, d: side(z, d, .08)[0] * V3(-1 if d > 0 else 1, 1, 1)                                                            # noqa: E731
    for s in (-1, 1): t.stitch([side(z, s * d, .09)[0] for z, d in ((-1.46, 42), (-1.46, 60), (-.95, 61), (-.50, 60), (-.50, 42))], w=.020, on='pink', depth=3) if False else None


# ---- moves. Everything hangs from `all`, the middle of the hull
ST, FOL = ['steam%d' % n for n in VA], [(['mu1L', 'mu2L'], 1.7, .30), (['mu1R', 'mu2R'], 1.7, .30), (['basket'], .75, .30), (['anchor'], 1.4, .2), (['fins'], 1.3, .3), (['hat1'], 2.0, .3)]


def sail(p, u, turns=3, k=1.):
    """At rest: rises and sinks like somebody breathing after a big lunch."""
    gone(p, *ST); p.rot('prop', 0, 0, 360 * turns * u); p.move('all', y=.10 * k * wave(u, 1)); p.rot('all', 1.6 * k * wave(u, 1, .2), 0, 1.8 * k * wave(u, 1, .4)); b = wave(u, 2, .1); p.size('body', 1 + .014 * k * b, 1 + .018 * k * b, 1 - .008 * k * b); p.rot('head', 2 * k * wave(u, 1, .3)); p.rot('tail', 0, 3 * k * wave(u, 1, .1)); p.rot('fins', 0, 0, 3 * k * wave(u, 1, .5)); p.size('mouth', 1.10, .62, 1); return p


def must(p, up, x=0., curl=0.):
    for q, s in (('L', -1), ('R', 1)): p.rot('mu0' + q, x, 0, s * up); p.rot('mu1' + q, 0, 0, s * up * .7); p.rot('mu2' + q, 0, 0, s * (up * .8 + curl))
    return p


def brows(p, y=0., z=0.):
    for q, s in (('L', -1), ('R', 1)): p.move('brow' + q, y=y); p.rot('brow' + q, 0, 0, s * z)
    return p


def lids(p, a):
    for q in 'LR': p.rot('lid' + q, a)
    return p


def cheeks(p, k):
    for q in 'LR': p.size('cheek' + q, k, k, 1 + (k - 1) * 1.8)
    return p


def idle(p, t, u): sail(p, u); must(p, 5 * wave(u, 2, .15)); brows(p, .06 * bump(u, .3, .6)); lids(p, 60 * bump(u, .72, .77)); [p.rot('eye' + q, 8, 14 * np.clip(1.8 * wave(u, 1), -1, 1)) for q in 'LR']; p.move('browR', y=.10 * bump(u, .25, .65)); p.rot('nose', 0, 0, 5 * wave(u, 2)); p.rot('hat', 0, 0, 2 * wave(u, 1, .3))       # noqa: E704


f.clip('idle', 3.6, loop=True, fn=idle, follow=FOL); f.clip('float', 3.6, loop=True, fn=idle, follow=FOL)
f.clip('move', 2.4, loop=True, fn=lambda p, t, u: (sail(p, u, 4, .7), p.rot('all', 5), must(p, -5 + 6 * wave(u, 2)), brows(p, .02, 4), p.rot('basket', 7 + 3 * wave(u, 1, .2)), [p.rot('eye' + q, 6) for q in 'LR']), follow=FOL)


def puff(p, t, u):
    """Breathes in until the seams creak, then lets go through a very small mouth."""
    sail(p, u, 5, .4); a = key(t, (0, 0), (.16, -.12, 'out'), (.85, 1, 'ease'), (1.02, 1.06), (1.10, 1), (1.24, .25, 'out'), (2.40, -.10), (2.8, 0, 'ease')); b = key(t, (1.06, 0), (1.16, 1, 'out'), (2.35, .85), (2.65, 0, 'ease')); q = tremble(t, .6, .8, 1.10, 13); w = np.sin(t * 40) * b
    p.size('body', 1 + .17 * a, 1 + .17 * a, 1 - .05 * a + .05 * b); p.move('all', z=-.75 * a - .35 * b + .10 * bump(t, 1.05, 1.3), y=.30 * a); p.rot('all', -13 * a + 5 * b, 0, 1.2 * q); p.rot('head', -7 * a + 6 * b); cheeks(p, 1 + .95 * a + .25 * b + .05 * w); p.size('mouth', (1 - .38 * a + .42 * b) / 1.10, (1 + .10 * a + 1.0 * b) / 1.0, 1 + 1.3 * b + .25 * a); must(p, 10 * a - 24 * b + 9 * w, -16 * b, 10 * w)
    lids(p, 20 * a - 26 * b * 0 + 34 * b); brows(p, .10 * a - .08 * b, 14 * b - 6 * a); p.size('nose', 1 + .14 * a); p.rot('basket', -10 * a + 16 * b); p.rot('hat', -10 * b + 6 * a + 3 * w); p.move('hat', y=.16 * a); [p.move('valve%d' % n, *(side(*VA[n])[1] * (.14 * a + .02 * q))) for n in VA]; [p.rot('flap' + s, 0, 0, z * 10 * max(a, 0)) for s, z in (('L', -1), ('R', 1))]


f.clip('puff', 2.8, fn=puff, events=[(.60, 'open'), (1.10, 'fire')], follow=FOL)


def ram(p, t, u):
    """Backs off, chin in; then nose first, and stays that way until he hits something."""
    sail(p, u, 8, .25); a = key(t, (0, 0), (.34, 1, 'out'), (.50, 1.08), (.68, 0, 'in')); b = key(t, (.50, 0), (.72, 1, 'back')); w = np.sin(t * 34) * b
    p.move('all', z=-.90 * a + .55 * b, y=.22 * a - .10 * b); p.rot('all', -12 * a + 15 * b, 0, 1.4 * w); p.size('body', 1 + .09 * a - .06 * b, 1 + .09 * a - .06 * b, 1 - .10 * a + .10 * b); p.rot('head', 10 * a - 9 * b); p.size('nose', 1 + .20 * a + .45 * b); cheeks(p, 1 + .25 * a); p.size('mouth', 1.25 - .1 * b, .8 + .3 * b, 1); must(p, -10 * a + 20 * b + 5 * w, 14 * b, 6 * w)
    lids(p, 16 * a + 12 * b); brows(p, -.12 * max(a, b), 20 * max(a, b)); p.rot('hat', 12 * a - 26 * b + 2 * w); p.move('hat', z=-.12 * b); p.rot('basket', -12 * a + 30 * b + 3 * w); p.rot('fins', 0, 0, 10 * w)


f.clip('ram', 2.4, fn=ram, events=[(.62, 'open'), (1.2, 'strike')], follow=FOL)


def sandbags(p, t, u):
    """A little hop with the hips, and the ballast is yours."""
    sail(p, u, 4, .4); a = key(t, (0, 0), (.70, 1, 'back'), (.88, 1), (1.0, 0, 'in')); b = key(t, (.94, 0), (1.06, 1, 'out'), (1.45, .5), (2.0, 0, 'ease')); q = tremble(t, .45, .6, .95, 9)
    p.move('all', y=-.32 * a + .75 * b); p.rot('all', 9 * a - 6 * b, 0, 7 * q); p.rot('basket', 0, 0, 16 * q); p.move('basket', y=-.12 * a - .16 * b); p.squash('body', 1 - .05 * a + .05 * b); must(p, 8 * a - 12 * b); brows(p, .14 * a, -8 * a); lids(p, -18 * a + 20 * b); [p.rot('eye' + s, 20 * a) for s in 'LR']; p.size('mouth', 1 + .35 * a, 1 - .2 * a + .5 * b, 1); p.move('hat', y=.20 * bump(t, 1.02, 1.4))
    for s, z in (('L', -1), ('R', 1)): k = 1. if t < 1.0 else max(.01, 1.05 * ramp(t, 1.55, 1.85)); p.rot('sack' + s, 0, 0, z * (46 * a + 16 * abs(q))); p.move('sack' + s, y=.10 * a); p.size('sack' + s, k)


f.clip('sandbags', 2.0, fn=sandbags, events=[(.5, 'open'), (1.0, 'fire')], follow=FOL)


def whistle(p, t, u):
    """All the air at once: long and thin, cheeks sucked in, eyes like plates, patches flapping."""
    sail(p, u, 6, 0); w, v = np.sin(TAU * u * 9), np.sin(TAU * u * 7 + 1); p.move('all', x=.07 * w, y=.12 * wave(u, 2) + .05 * v); p.rot('all', 9 * wave(u, 1), 5 * v, 9 * wave(u, 2, .2)); p.size('body', .86 + .02 * v, .88 - .02 * v, 1.13 + .02 * w); p.rot('head', 6 * wave(u, 2, .1), 9 * wave(u, 3)); p.rot('tail', 0, 15 * wave(u, 3, .3)); p.rot('fins', 0, 0, 14 * v)
    for i, n in enumerate(VA): d = side(*VA[n])[1]; j = np.sin(TAU * (u * 8 + i * .27)); p.move('valve%d' % n, *(d * (.50 + .10 * j))); p.rot('valve%d' % n, 16 * j, 0, 16 * np.sin(TAU * (u * 9 + i * .4))); k = 1.05 + .22 * np.sin(TAU * (u * 6 + i * .31)); i_ = p.sk.i('steam%d' % n); p.c[i_, 6:] = k; p.rot('steam%d' % n, 5 * j, 0, 5 * v)
    cheeks(p, .62); p.size('mouth', 1.30 + .1 * w, 2.7 + .25 * w, 1.2); lids(p, -30); brows(p, .26 + .04 * w, -16); [p.size('eye' + s, 1.16 + .03 * w) for s in 'LR']; [p.rot('eye' + s, 10 * v, 18 * w) for s in 'LR']; must(p, 24 + 16 * w, -10, 24 * v); p.move('mono', x=.16, y=-.22 + .10 * w, z=.18); p.rot('mono', 24 * v, 20 * w); p.move('hat', y=.42 + .10 * w); p.rot('hat', -12, 0, 12 * v); p.rot('basket', 14 * wave(u, 1), 0, 22 * wave(u, 2, .1)); p.rot('nose', 0, 0, 14 * w)
    for s, z in (('L', -1), ('R', 1)): p.rot('flap' + s, 0, 0, z * (62 + 24 * np.sin(TAU * u * 8 + z)))


f.clip('whistle', 1.2, loop=True, fn=whistle, events=[(.05, 'open')], follow=[(['anchor'], 1.4, .2)])


def patch(p, t, u):
    """Slaps the patches down again, pumps himself up in three strokes, looks round whether anybody saw it."""
    sail(p, u, 3, .4); a = 1 - ramp(t, .0, .85); k = sum(bump(t, x, x + .28) for x in (.12, .40, .68)); p.size('body', 1 - .12 * a + .07 * k, 1 - .11 * a + .07 * k, 1 + .08 * a - .04 * k); cheeks(p, 1 - .3 * a + .5 * k); p.rot('all', 0, 0, 5 * np.sin(t * 20) * a); must(p, -14 * a + 12 * k); p.size('mouth', 1 - .2 * k, 1 + .8 * a, 1 + .4 * k); lids(p, -18 * a + 30 * bump(t, .85, 1.25)); brows(p, .14 * a, -8 * a + 8 * k); p.move('hat', y=.42 * (1 - ramp(t, 0, .22))); p.move('mono', x=.16 * a, y=-.22 * a)
    for s, z in (('L', -1), ('R', 1)): p.rot('flap' + s, 0, 0, z * 62 * (1 - ramp(t, .10, .24)) + z * 12 * bump(t, .24, .4)); p.rot('eye' + s, 0, 26 * np.sin(TAU * ramp(t, .80, 1.3)))
    for n in VA: p.move('valve%d' % n, *(side(*VA[n])[1] * .5 * (1 - ramp(t, .04 * n, .04 * n + .16))))


f.clip('patch', 1.3, fn=patch, events=dict(step=.24), follow=FOL)
f.clip('spawn', 2.0, fn=lambda p, t, u: (sail(p, u, 5, .4), p.move('all', y=key(t, (0, 5.5), (1.2, -.25, 'out'), (2., 0, 'ease')), z=key(t, (0, -3), (1.2, 0, 'out'))), p.rot('all', key(t, (0, 22), (1.1, -8, 'ease'), (2, 0))), brows(p, .16 * bump(t, .9, 1.8)), must(p, 16 * bump(t, .9, 1.7)), p.move('hat', y=.3 * bump(t, 1.0, 1.5)), lids(p, 30 * bump(t, .8, 1.9))), events=dict(land=1.2), follow=FOL)
f.clip('hurt', .3, fn=lambda p, t, u: (gone(p, *ST), p.size('body', 1 - .05 * hit(u), 1 + .05 * hit(u), 1 - .06 * hit(u)), p.rot('head', -8 * hit(u)), p.size('mouth', 1, 1 + 1.1 * hit(u), 1), lids(p, 44 * hit(u)), brows(p, .10 * hit(u), -10 * hit(u)), must(p, 16 * hit(u)), p.move('hat', y=.18 * hit(u)), p.rot('basket', 10 * hit(u))), follow=FOL)


def stun(p, t, u):
    """The nose met a wall: flat, crooked and seeing stars."""
    sail(p, u, 1, .5); p.rot('all', 10, 0, 9 * wave(u, 1)); p.size('body', 1.06, 1.05, .86 + .02 * wave(u, 2)); p.rot('head', 8, 8 * wave(u, 1, .2), 6 * wave(u, 1, .3)); p.size('nose', 1.35, 1.25, .40); must(p, -30 + 5 * wave(u, 2), 6); spin_eyes(p, u, 22, 2); lids(p, -6); brows(p, .12, -18); p.size('mouth', 1.35, 1.2 + .3 * wave(u, 2), 1); p.rot('hat', 26, 0, 16 + 4 * wave(u, 1)); p.move('hat', y=-.05, z=.10); p.move('mono', y=-.30, z=.14); p.rot('mono', 0, 0, 30 * wave(u, 1, .1)); p.rot('basket', 0, 0, 14 * wave(u, 1, -.15))


f.clip('stun', 2.0, loop=True, fn=stun, follow=FOL)
f.clip('taunt', 2.2, fn=lambda p, t, u: (sail(p, u, 3, .5), p.rot('all', -12 * bump(u, 0, .9), 8 * wave(u, 2) * bump(u, .1, .95)), p.size('body', 1 + .08 * bump(u, .05, .6), 1 + .08 * bump(u, .05, .6), 1), must(p, 24 * bump(u, .1, .85) + 6 * wave(u, 6) * bump(u, .2, .9)), brows(p, .16 * bump(u, .1, .8)), lids(p, 36 * bump(u, .05, .9)), p.size('mouth', 1.2, 1 + .9 * abs(wave(u, 4)) * bump(u, .1, .95), 1), p.move('hat', y=.55 * bump(u, .30, .62)), p.rot('hat', 0, 0, -30 * bump(u, .28, .64))), events=dict(voice=.3), follow=FOL)


def die(p, t, u):
    """Swells, all four valves go, races round himself like a balloon somebody let go of, and comes down as a very large empty sock with a mustache."""
    sail(p, u, 10, 0); a = key(t, (0, 0), (.55, 1, 'back'), (.70, 1.15), (.80, 0, 'in')); b = ramp(t, .72, .85) * (1 - ramp(t, 2.25, 2.45)); k = key(t, (.72, 0), (2.35, .86), (2.60, 1, 'out')); w, q = np.sin(t * 46), tremble(t, .1, .4, .74, 14); th = TAU * 1.5 * ramp(t, .75, 2.40)
    p.size('body', (1 + .16 * a) * (1 - .30 * k + .16 * ramp(t, 2.38, 2.6)), (1 + .16 * a) * (1 - .84 * k), (1 + .05 * a) * (1 - .22 * k)); p.move('all', x=1.1 * np.sin(th) * b + .04 * q, z=(1.1 * np.cos(th) - 1.1) * b, y=.35 * a + .9 * bump(t, .75, 1.7) - 3.05 * key(t, (1.3, 0), (2.40, 1, 'in'), (2.52, .965), (2.66, 1))); p.rot('all', -10 * a + 24 * np.sin(th * 2) * b, 540 * ramp(t, .75, 2.40) * .667, 26 * np.sin(th * 1.5) * b)
    for i, n in enumerate(VA): d = side(*VA[n])[1]; j = np.sin(t * 50 + i); p.move('valve%d' % n, *(d * (.16 * max(a, 0) + (.5 + .1 * j) * b + .15 * k))); s = max(.01, (1.25 + .2 * j) * b); p.c[p.sk.i('steam%d' % n), 6:] = s
    cheeks(p, 1 + .8 * a - .35 * k); p.size('mouth', 1.2, 1 + .6 * a + 1.8 * b + 1.4 * k, 1); lids(p, -30 * max(a, b) + 62 * ramp(t, 2.6, 2.9)); brows(p, .22 * max(a, b), -16 * max(a, b)); [p.size('eye' + s, 1 + .2 * max(a, b), (1 + .2 * max(a, b)) * (1 + 1.9 * k), 1) for s in 'LR']; [p.size('lid' + s, 1 + .2 * max(a, b), (1 + .2 * max(a, b)) * (1 + 1.9 * k), 1) for s in 'LR']; p.size('nose', 1, 1 + 1.9 * k, 1); [p.size('mu0' + s, 1, 1 + 1.7 * k, 1) for s in 'LR']; must(p, 14 * a - 20 * b * w - 16 * k, 0, 12 * b * w)
    h = key(t, (.66, 0), (1.2, 1, 'out'), (2.75, 0, 'in'), (2.86, .03), (2.96, 0)); p.move('hat', y=(2.6 * h) / max(.16, 1 - .84 * k) + .3 * k); p.rot('hat', 360 * ramp(t, .7, 2.7), 0, 20 * k); p.size('hat', 1, 1 + 3.4 * k, 1); p.rot('basket', 0, 0, 22 * np.sin(t * 9) * b + 10 * k); p.move('basket', y=1.3 * k); p.move('mono', y=-.3 * k, z=.2 * k); [p.rot('flap' + s, 0, 0, z * (66 + 20 * w) * b + z * 20 * k) for s, z in (('L', -1), ('R', 1))]


f.clip('die', 3.2, fn=die, events=[(.76, 'open'), (2.40, 'land')], floor='above', follow=[(['anchor'], 1.4, .2)])
for n in VA: f.hit('valve%d' % n, 'sphere', .62, inbone(f, 'valve%d' % n, side(*VA[n], .40)[0]), 'weak')
f.hit('head', 'sphere', 2.12, (0, .12, .72)); f.hit('body', 'sphere', 2.05, (0, 0, -.1)); f.hit('tail', 'box', (1.9, 1.9, 3.3), (0, 0, -1.5)); f.hit('basket', 'box', (2.4, 1.1, 2.3), (0, -1.28, 0))
for n in VA: f.point('valve%d' % n, 'valve%d' % n, side(*VA[n], .62)[0], model=True)
f.point('mouth', 'mouth', on(0, 2.76, .45)[0], model=True); f.point('basket', 'basket', (0, .30, -.2), model=True); f.point('nose', 'nose', (0, 3.9, 4.28), model=True)

if __name__ == '__main__': f.main()
