"""KNIFE BLOCK: a crab that moved into a knife block and kept the knives. Shears for one claw, a clothespin for the other, a drawer for a jaw, eyes on corkscrews, a crab bib. Grumpy, runs sideways. Hit: it ducks into its wood and the knives rattle."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from foes._f2a import *                                                                                                           # noqa: F401,F403
import numpy as np

f = Foe('knifeblock', 'KNIFE BLOCK', 'Five knives. One idea. Then no knives.', floor=2, size=1.05, radius=.42, height=1.0, tex=1024, pen=.0046, accent='#ff6a2a', stats=dict(hp=190, speed=2.6), stride=.95, aim='', outline=.9, pitch=6)
SH, EL, HA = np.array([-.235, .47, .10]), np.array([-.37, .41, .22]), np.array([-.31, .45, .40]); PV = HA + (0, .0, .085)            # shoulder, elbow, wrist, pivot of the claw (left)
UP5 = np.array([0, .86, -.51]); UP5 /= np.linalg.norm(UP5); XK = np.array([-.205, -.105, 0, .105, .205]); ANG = np.radians([-15, -8, 0, 8, 15]); CK = [np.array([x, .600, -.058]) for x in XK]; DK = [np.array([np.sin(a), 0, 0]) + np.cos(a) * UP5 for a in ANG]
Z0 = [.115, -.010, -.135]; zf = lambda y: .205 - (y - .24) * .1647                                                                  # noqa: E731
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .30, -.01)); f.bone('jaw', 'body', (0, .30, .16)); f.bone('bib', 'body', (0, .275, .215)); f.bone('bib1', 'bib', (0, .18, .225))
for k in range(5): f.bone('k%d' % k, 'body', CK[k], DK[k])
f.bone('fire', 'body', (0, .600, -.058))
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = np.array([-s, 1, 1]); f.bone('arm' + S_, 'body', SH * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('hand' + S_, 'fore' + S_, HA * m); f.bone('snip' + S_, 'hand' + S_, PV * m); f.bone('snap' + S_, 'hand' + S_, PV * m); f.bone('stalk' + S_, 'body', (s * .105, .665, .085))
    for i, z in enumerate(Z0): f.bone('leg%d%s' % (i, S_), 'body', (s * .235, .315, z)); f.bone('shin%d%s' % (i, S_), 'leg%d%s' % (i, S_), (s * .405, .455, z * 1.55))
TIP = [np.array([-.54, 0, z * 2.7]) for z in Z0]

# ---- the block: a slanted lump of maple, a mouth where the drawer was, five slots
SIDE = [(.205, .24), (.138, .650), (.100, .682), (-.215, .502), (-.232, .470), (-.140, .24)]; Rx = np.array([[0, 0, 1.], [0, 1, 0], [1, 0, 0]]); arc = lambda y, n=9, w=.170: [(x, y - 1.1 * x * x) for x in np.linspace(-w, w, n)]                             # noqa: E731
S = Sculpt(res=.0098, zone='wood', bone='body')
S.add(extrude((0, 0, 0), SIDE, .34, .022).at(R=Rx))
for s in (-1, 1): S.keep(plane((s * .985, -.172, 0), .2025), .022)
S.cut(extrude((0, 0, zf(.38)), arc(.505, 9, .196) + [(.196, .272), (-.196, .272)], .080, .008), .006, 'throat')
for k in range(5): w = .047 if k == 2 else .041; S.cut(extrude(CK[k], [(-w, -.021), (w, -.021), (w, .021), (-w, .021)], .055, .006, (-90 - np.degrees(np.arctan2(.51, .86)), 0, 0)), .004, 'slot')
rng = np.random.default_rng(5)
for q, n, r in [((.262, .60, .12), (.7, .3, .6), .035), ((-.270, .35, .19), (-.6, -.1, .8), .040), ((-.300, .60, -.10), (-1, .5, 0), .038), ((.18, .672, .115), (.1, 1, .6), .028)]: q, n = np.array(q), np.array(n, float); n /= np.linalg.norm(n); S.cut(ell(q + n * r * .55, r), .006, 'cutwood')                            # chips
for a, b in [((-.24, .56), (-.13, .51)), ((-.22, .60), (-.16, .54)), ((.12, .55), (.25, .60))]: S.groove(cone((*a, zf(a[1])), (*b, zf(b[1])), .004, .004), .006, .004)
S.disp(lambda P: .004 * (noise(P * (1, .3, 1), 24, 2, 3) - .5))
f.sculpt('block', S, tris=1900, weights='body')

# ---- the drawer: jaw with a copper knob; forks for teeth
f.add('drawer', plate([(-.180, .278), (.180, .278)] + arc(.425, 7, .180)[::-1], .040, .008).warp(lambda V: V + np.stack([0 * V[:, 0], 0 * V[:, 0], .205 - (V[:, 1] - .24) * .1647 + .004], 1)), 'drawer', 'jaw', line=1., contact=.8)
f.add('knob', turned([(0, -.012), (.013, -.012), (.013, .012), (.027, .020), (.031, .034), (.022, .047), (0, .050)], 9, axis=None).at((0, .325, zf(.325) + .034), (80, 0, 0)), 'copper', 'jaw', line=.8)
tine = lambda x, y, h, z: horn((x, y, z), (x, y + h, z + .004), .0105, (0, 0, .006), 5, 3, .7, .55)                                  # noqa: E731
f.add('teethlow', same([tine(x, .418 - 1.1 * x * x, .060, zf(.42) - .012) for x in np.linspace(-.152, .152, 8)]), 'tine', 'jaw', line=.6, contact=0); f.add('teethup', same([tine(x, .509 - 1.1 * x * x, -.054, zf(.47) - .026) for x in np.linspace(-.132, .132, 7)]), 'tine', 'body', line=.6, contact=0)

# ---- a bib with a crab on it: it has been invited to dinner and has not read the menu
f.add('bib', sheet(lambda u, v: np.stack([(u - .5) * (.215 + .05 * np.sin(v * np.pi) - .02 * v), .286 - v * .205 - .018 * np.sin(u * np.pi) * v, .232 + .010 * v + .010 * np.cos((u - .5) * 9) * v], 1), 6, 4, .007), 'bib', Chain(['bib', 'bib1'], (0, .08, .225)), wobble=.5, line=.7)

# ---- knives. In the bind pose they stick in the block; +y of the bone is out
BL = [[(-.020, 0), (.020, 0), (.022, -.13), (.012, -.20), (-.014, -.245), (-.020, -.16)], [(-.024, 0), (.024, 0)] + [(.024 + .006 * (i % 2), -.02 - .022 * i) for i in range(1, 10)] + [(.008, -.262), (-.020, -.268)], [(-.038, 0), (.038, 0), (.040, -.225), (-.038, -.235)], [(-.024, 0), (.024, 0), (.030, -.06), (.026, -.18), (-.004, -.285), (-.022, -.27)], None]
HD = [(-.018, .012), (.018, .012), (.017, .06), (.021, .11), (.024, .152), (.012, .172), (-.018, .168), (-.021, .13), (-.016, .07)]
for k in range(5):
    x = np.array([np.cos(ANG[k]), 0, 0]) - np.sin(ANG[k]) * UP5; M = np.stack([x, DK[k], np.cross(x, DK[k])], 1); big = 1.22 if k == 2 else 1.
    blade = plate(BL[k], .010, .0035) if BL[k] else pipe([(0, 0, 0), (0, -.20, 0), (0, -.27, 0)], [.0125, .0115, .004], 6, 3, cap='flat', smooth=False)
    f.add('blade%d' % k, blade.at(CK[k], R=M), 'steel', 'k%d' % k, line=.7, contact=0); f.add('grip%d' % k, merge(plate(HD, .034, .008).at(scale=(big, 1.05, 1.1)), rounded((.056 * big, .016, .040), .004, at=(0, .005, 0)).zoned('steel')).at(CK[k], R=M), 'grip', 'k%d' % k, line=.9, contact=.4)

f.add('fire', same([horn(CK[k] - DK[k] * .03, CK[k] + DK[k] * (.23 if k % 2 else .27) + (0, 0, .055), .046, (.016 * (-1) ** k, 0, -.02), 6, 4, .5, .6) for k in range(5)]), 'fire', 'fire', line=.55, contact=0, glow=1.)

# ---- claws: kitchen shears (left), a clothespin (right)
f.add('armL', pipe([SH + (.03, 0, -.01), SH, EL, HA], [.036, .036, .030, .026], 7, 7), 'limb', Chain(['armL', 'foreL', 'handL'], tuple(HA + (.03, .02, .08)), .7), line=.9, contact=.4); f.mirror('armL')
flat = lambda m: m.at(PV, (90, 0, 0))                                                                                              # noqa: E731
cutter = [(-.010, -.035), (.026, -.020), (.050, .030), (.056, .12), (.044, .22), (.014, .325), (.000, .300), (-.004, .15), (-.012, .03)]
loop = [(np.cos(a) * .042, np.sin(a) * .058, 0) for a in np.arange(10) / 10 * TAU]
for nm, sg, dy in (('snip', 1, .008), ('snap', -1, -.008)):
    f.add(nm + 'bladeL', plate([(x * sg, y) for x, y in cutter], .015, .005).at((0, 0, dy)).at(PV, (90, 0, 0)), 'steel', nm + 'L', line=.9, contact=.5)
    f.add(nm + 'loopL', merge(pipe(loop, .0155, 6, 12, closed=True, up=(0, 0, 1)).at((-sg * .062, -.112, dy)), pipe([(sg * .004, -.020, dy), (-sg * .024, -.056, dy)], [.017, .016], 6, 2)).at(PV, (90, 0, 0)), 'red', nm + 'L', line=.9, contact=.4)
f.add('boltL', turned([(0, -.022), (.018, -.022), (.018, .022), (0, .026)], 8).at(PV), 'copper', 'handL', line=.7)
prong = [(.006, .27), (.022, .285), (.044, .25), (.046, .06), (.040, -.02), (.066, -.115), (.050, -.130), (.012, -.04), (.010, .05), (.014, .09), (.026, .115), (.014, .14), (.010, .19), (.016, .215)]
for nm, sg in (('snip', -1), ('snap', 1)): f.add(nm + 'pinR', plate([(x * sg, y) for x, y in prong], .060, .007).at(PV * (-1, 1, 1), (90, 0, 0)), 'pin', nm + 'R', line=.9, contact=.5)
f.add('coilR', merge(pipe([(0, -.045, 0), (0, .045, 0)], .024, 8, 2, cap='flat'), pipe([(-.052, .038, .055), (0, .040, .0), (.052, .038, .055)], .007, 4, 5), pipe([(-.052, -.038, .055), (0, -.040, 0), (.052, -.038, .055)], .007, 4, 5)).at(PV * (-1, 1, 1)), 'steel', 'handR', line=.6)

# ---- six wooden legs with burnt tips
for i, z in enumerate(Z0):
    a, b, c = np.array([-.215, .305, z]), np.array([-.405, .455, z * 1.55]), TIP[i]
    f.add('thigh%dL' % i, pipe([a, a + (b - a) * .55, b], [.033, .036, .028], 6, 3), 'limb', 'leg%dL' % i, line=.8, contact=.4); f.add('calf%dL' % i, pipe([b + (0, .012, 0), b + (c - b) * .35, c], [.030, .026, .008], 6, 4, smooth=False), 'calf', 'shin%dL' % i, line=.8, contact=.3); f.mirror('thigh%dL' % i, 'calf%dL' % i)

# ---- eyes on corkscrews
E = np.array([-.120, .862, .130]); f.add('stalkL', merge(spring((-.105, .655, .085), E + (0, -.035, -.012), .017, .0075, 3.6, 4, 17), pipe([(-.105, .64, .085), (-.105, .672, .087)], .030, 8, 2, cap='flat').zoned('copper')), 'steel', 'stalkL', line=.6, contact=.3); f.mirror('stalkL')
f.eye('eyeL', E, .068, 'stalkL', deg=(4, -6, 0), flat=.85, iris='#ff5a24', pupil=.36, irisr=.60, lid='#c8742c', lidopen=23, low='#c8742c', lowopen=44, lidtilt=-27, n=12, dens=1.6, glow=.35); clean_eyes(f); fat_lids(f, 1.03)

# ---- colors
f.coat('wood', '#eda24a', shade='#a34a22', hi='#ffe0a0', shine=.12, light=.8, dots=.7, grime=.2, scuff=.3); f.coat('cutwood', '#ffd48c', shade='#c9702c', light=.4, grime=0, scuff=0); f.coat('throat', '#7a1420', shade='#3a0a18', light=0, glow=.25, grime=0, scuff=0); f.coat('slot', '#ff7a24', shade='#e0281a', hi='#ffe07a', glow=.95, light=0, dots=.2, ao=.1, grime=0, scuff=0, crease=0)
f.coat('fire', '#ff8a1f', shade='#ff5a1a', hi='#ffe860', glow=1., light=0, dots=0, line=.5, ao=0, grime=0, scuff=0, crease=0); f.coat('drawer', '#d9822f', shade='#8f3a1c', hi='#ffd08a', shine=.2, light=.8, grime=.2, scuff=.3); f.coat('copper', '#ff9a5a', shade='#a83a22', hi='#fff0d0', shine=.8, grime=0); f.coat('tine', '#f2f8ff', shade='#8fa0c8', shine=.5, light=.4, glow=.35, grime=0, scuff=0); f.coat('steel', '#e2eef6', shade='#a4b8d6', dots=.5, hi='#ffffff', shine=.55, light=.7, grime=0, scuff=.3); f.coat('grip', '#14a596', shade='#0a4a5a', hi='#8ff0d8', shine=.5, light=.8, grime=0, scuff=.2)
f.coat('bib', '#fffaf0', shade='#a9a4d8', shine=0, light=.2, dots=.5, grime=.2, scuff=0); f.coat('red', '#f03a24', shade='#8f1426', hi='#ffb090', shine=.6, light=.7, grime=0, scuff=.2); f.coat('pin', '#ffc978', shade='#b8602c', hi='#fff0c8', shine=.1, light=.7, grime=.2, scuff=.2); f.coat('limb', '#c96a2a', shade='#7a2c1c', hi='#ffbe7a', shine=.25, light=.8, grime=.1, scuff=.2); f.coat('calf', '#c96a2a', shade='#7a2c1c', hi='#ffbe7a', shine=.25, light=.7, grime=.1, scuff=.2)


@f.under
def grain(t):
    x, y, z = t.P.T; m = t.at('wood', 'drawer'); w = .05 * t.noise(3.2, 2, 4) + .010 * noise(t.P * (1, .25, 1), 20, 2, 9); c = np.mod((np.abs(x + .03) * .8 + z * .35 + w) * 26 + 1.2 * ss(.12, 0, np.hypot(x - .17, (y - .60) * .35)), 1) - .5; t.fill(m * t.line(c * .030, .0030), '#c9702a'); t.fill(m * t.line((c - .22) * .030, .0012), '#d98a3a'); t.fill(m * t.line((c + .24) * .030, .0012), '#ffc276')
    up = t.at('wood') * ss(.45, .60, t.N @ UP5); r = np.hypot(x * .55, (z + .25)) + .012 * t.noise(9, 2, 3); t.fill(up, '#ffcb80'); t.fill(up * t.line(np.mod(r, .026) - .013, .0022), '#d98a3e')                                      # end grain round the slots
    c = t.at('calf'); t.fill(c * ss(.15, .10, y + .02 * t.noise(20)), '#5a2418'); t.fill(c * ss(.06, .045, y + .01 * t.noise(30)), '#2a1420')
    for q in (t.at('limb', 'pin'),): t.fill(q * t.line(np.mod(x * 9 + y * 6 + .5 * t.noise(8, 2, 5), .34) - .17, .012), '#a8521f')
    for k in range(5): h = (t.P - CK[k]) @ DK[k]; r = np.linalg.norm(t.P - CK[k] - h[:, None] * DK[k], axis=1); t.fill(t.at('fire') * (r < .06) * ss(.17, .02, h + 1.2 * r), '#ffe04a')
    for k in range(5):                                                                                                            # rivets
        for h in (.05, .095, .14): d = np.linalg.norm(t.P - (CK[k] + DK[k] * h), axis=1); g = t.at('grip'); t.fill(g * t.edge(d - .0205), INK); t.fill(g * t.edge(d - .0185), '#ffe0a0')


@f.over
def print_(t):
    def crab(cv):                                                                                                                 # the dish of the day
        c = '#e8321f'; cv.put(cv.mask(ellipse((0, -4), 24, 16)), c)
        for s in (-1, 1):
            for a in (-2, 9, 20): cv.brush([(s * 18, -6 - a * .3), (s * 34, -2 - a * .6), (s * 40, -14 - a * .8)], 2.6, c)
            cv.brush([(s * 18, 4), (s * 32, 12), (s * 30, 22)], 3, c); cv.put(cv.mask(ellipse((s * 28, 30), 9, 11)), c); cv.shape([(s * 28, 32), (s * 24, 46), (s * 33, 46)], '#fffaf0', 0); cv.brush([(s * 7, 8), (s * 8, 18)], 2, c); cv.put(cv.mask(ellipse((s * 8, 20), 4)), c)
        cv.brush([(-8, -8), (0, -12), (8, -8)], 2, '#fffaf0')
    def brand(cv):                                                                                                                # burnt in with an iron: two cleavers, crossed
        for s in (-1, 1):
            q = lambda pts: [(s * (x * .72 - y * .69), x * .69 + y * .72) for x, y in pts]                                        # noqa: E731,B023
            cv.shape(q([(-46, -5), (-8, -5), (-8, 5), (-46, 5)]), '#5a2010', 0); cv.shape(q([(-6, -17), (44, -17), (44, 11), (-6, 9)]), '#5a2010', 0); cv.put(cv.mask(ellipse(q([(36, 2)])[0], 3.5)), '#eda24a')
        cv.brush([(48 * np.cos(a), 48 * np.sin(a)) for a in np.linspace(0, TAU, 50)], 3.2, '#5a2010', taper=(0, 0))
    t.decal((0, .588, .15), (0, .16, 1), .120, brand, on='wood', depth=.06)
    t.decal((0, .195, .24), (0, 0, 1), .165, crab, on='bib', depth=.06)
    for e in (.1, -.1): t.stroke([(e, .28, .24), (e * 1.18, .18, .25), (e, .09, .25)], .003, '#e8321f', on='bib', depth=4)
    for s in (-1, 1): t.stroke([(s * .10, .275, .22), (s * .20, .268, .20), (s * .255, .30, .10)], .006, '#fffaf0', taper=(0, 0), on='wood', depth=8)
    for a, b in [((-.24, .56), (-.13, .51)), ((-.22, .60), (-.16, .54)), ((.12, .55), (.25, .60))]: t.stroke([(a[0], a[1] - .007, zf(a[1])), (b[0], b[1] - .007, zf(b[1]))], .0035, '#ffe0a0', on='wood', depth=8)
    for s in (-1, 1): t.stroke([(s * .185, .465, .18), (s * .212, .478, .175), (s * .226, .505, .17)], .0075, INK, taper=(.2, .8), on='wood', depth=8)                          # corners of the mouth


# ---- rig helpers
ramp_ = ramp


def ramp(t, a, b, e=None): return ramp_(t, a, b) if e is None else float(key(t, (a, 0.), (b, 1., e)))


def claws(p, L, R):
    """Per claw: where the wrist is and where it points (body space), how far it is open (degrees a side)."""
    for S_, s, h in (('L', -1, L), ('R', 1, R)):
        p.ik('arm' + S_, 'fore' + S_, 'hand' + S_, p.where('body', h[:3]), (s * .8, -.7, .1), flat=False); A = p.world()[0][p.sk.i('body')]; u, _, v = np.linalg.svd(A); w = u @ v @ (h[3:6] / np.linalg.norm(h[3:6])); p.face('hand' + S_, look(w, (0, 1, 0)) @ look((0, 0, 1), (0, 1, 0)).T); q = h[6] * (1 if S_ == 'L' else -1); p.rot('snip' + S_, 0, q).rot('snap' + S_, 0, -q)
    return p


def legs(p, yaw=0., off=None, wide=1.):
    a = np.radians(yaw); M = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    for s, S_ in ((-1, 'L'), (1, 'R')):
        for i in range(3): g = M @ (TIP[i] * (-s * wide, 1, 1)) + (off(s, i) if off else 0); p.ik('leg%d' % i + S_, 'shin%d' % i + S_, TIP[i] * (-s, 1, 1), g, M @ np.array([s * .6, 1, 0]), flat=False)
    return p


V7 = lambda *v: np.array(v, float)                                                                                                # noqa: E731
IL, IR = V7(-.42, .50, .26, -.30, .80, .50, 15), V7(.42, .47, .28, .22, .62, .72, 11)
HIDE = ['k%d' % k for k in range(5)]; lick = lambda p, t, u: p.size('fire', 1, 1 + .22 * wave(u, 6), 1).rot('fire', 5 * wave(u, 5, .3), 0, 4 * wave(u, 4)); clip = both(f, 'empty_', HIDE, ['fire'], lick); SW = [(['bib', 'bib1'], 2.6, .3)]
rattle = lambda p, t, k, a=2.2: [p.rot('k%d' % i, 0, 0, a * k * np.sin(t * 70 + i * 2.1)).move('k%d' % i, *(DK[i] * .010 * k * max(0, np.sin(t * 64 + i * 1.7)))) for i in range(5)]                                         # noqa: E731
snap = lambda t, *at: sum(-13 * bump(t, a, a + .16) for a in at)                                                                    # noqa: E731


def idle(p, t, u):
    p.move('body', y=.012 * wave(u)).rot('body', 1.5 * wave(u, 1, .2), 0, 1.5 * wave(u, 1, .4)).rot('stalkL', 3 * wave(u, 1, .1), 0, 5 * wave(u, 1, .3)).rot('stalkR', 3 * wave(u, 1, .3), 0, 5 * wave(u, 1, .6)).move('jaw', z=.008 * wave(u, 1, .1)); b = bump(u, .62, .69); p.rot('lidL', 40 * b).rot('lidR', 40 * b)
    claws(legs(p), IL + (0, .012 * wave(u, 1, .1), 0, 0, 0, 0, snap(u, .22, .34)), IR + (0, .012 * wave(u, 1, .3), 0, 0, 0, 0, snap(u, .78)))


clip('idle', 1.8, loop=True, fn=idle, follow=SW)
TURN = 62.


def scuttle(p, t, u):
    """Sideways, as crabs do: the body looks past you, the eyes do not."""
    off = lambda s, i: (lambda q: np.array([0, q[1], q[0]]))(stride(u, .95, .11, .5, 0 if (i % 2 == 0) == (s < 0) else .5))           # noqa: E731
    p.move('body', y=-.035 + .018 * wave(u, 2, .1)).rot('body', 0, TURN, 0).rot('body', 5 * wave(u, 1, .2), 0, 9 + 3 * wave(u, 2)); p.add('stalk* ry-50; lid* rx4'); p.rot('stalkL', 0, 0, 6 * wave(u, 2, .2)).rot('stalkR', 0, 0, 6 * wave(u, 2, .4)); rattle(p, t, .5)
    claws(legs(p, TURN, off, .94), V7(-.47, .52, .20, -.95, .42, .30, 16 + 9 * wave(u, 2)), V7(.42, .55, .22, .10, .85, .55, 12))


clip('move', .5, loop=True, fn=scuttle, events=[(.02, 'step'), (.27, 'step')], follow=SW)


def drop(p, t, u):
    """Falls off a shelf, a knife's breadth too far; the knives arrive a moment later."""
    k = ramp(t, .0, .30, 'in'); air = 1.6 * (1 - k); p.move('root', y=air); q = np.interp(t, [0, .30, .36, .50, .62, 1.05], [0, 0, 1, .2, 0, 0]); p.move('body', y=-.16 * q).squash('body', 1 - .14 * q); lift = [1.0 * (1 - ramp(t, 0, .40 + .05 * i, 'in')) for i in range(5)]
    for i in range(5): p.move('k%d' % i, *(DK[i] * lift[i])).rot('k%d' % i, 0, 0, (i - 2) * 9 * min(1, lift[i] * 3)); p.move('body', y=-.018 * bump(t, .40 + .05 * i, .47 + .05 * i))
    p.rot('lidL', -20 * bump(t, .1, .6)).rot('lidR', -20 * bump(t, .1, .6)); vanish(p, 'fire'); legs(p, off=lambda s, i: np.array([0, air + (.10 if t < .28 else 0), 0]), wide=np.interp(t, [0, .28, .36, .6], [.7, .7, 1.12, 1.])); c = ramp(t, .7, .95); claws(p, V7(-.44, .66, .20, -.5, .9, .2, 28) * (1 - c) + IL * c + (0, 0, 0, 0, 0, 0, snap(t, .62, .8)), V7(.44, .64, .20, .5, .9, .2, 24) * (1 - c) + IR * c)


f.clip('spawn', 1.05, fn=drop, events=dict(land=.30), follow=SW)
f.clip('hurt', .25, keys={0: '', .07: ('body y-.07 rx-10 q.90; jaw z.03 y-.02 rx12; stalk* rx-24; lid* rx34; low* rx20', 'out'), .25: ''}, fn=lambda p, t, u: (vanish(p, 'fire'), rattle(p, t, bump(t, .02, .25), 5), claws(legs(p), IL + V7(.05, -.03, -.04, .3, 0, 0, -10) * bump(t, 0, .25), IR + V7(-.05, -.03, -.04, -.3, 0, 0, -8) * bump(t, 0, .25))), follow=SW)


def dizzy(p, t, u):
    p.add('body y-.07; jaw z.03 y-.015 rx10; lidL rx-10; lidR rx22').rot('body', 6 * wave(u), 0, 8 * wave(u, 1, .25)); rattle(p, t, .4)
    for S_, a in (('L', 0), ('R', .4)): p.rot('stalk' + S_, 24 * wave(u, 1, a), 0, 26 * wave(u, 1, a + .25)).rot('eye' + S_, 24 * wave(u, 2, a), 24 * wave(u, 2, a + .25))
    claws(legs(p, wide=1.10), V7(-.46, .30, .20, -.7, -.35, .6, 22 + 5 * wave(u)), V7(.46, .30, .20, .7, -.35, .6, 18 + 5 * wave(u, 1, .3)))


clip('stun', 1.5, loop=True, fn=dizzy, follow=SW)


def grumble(p, t, u):
    """Clacks both claws over its head and stamps: get off my counter."""
    k = ramp(t, .0, .18) * ramp(t, 1.2, 1.0); c = snap(t, .22, .42, .62, .82) * 1.4; p.move('body', y=.05 * k + .02 * k * np.sin(t * TAU * 5)).rot('body', -10 * k, 0, 5 * k * np.sin(t * TAU * 2.5)); p.move('jaw', z=.04 * k, y=-.02 * k).rot('jaw', 14 * k * (.6 + .4 * np.sin(t * TAU * 5))); p.add('stalk* rx14; lid* rx10', k); rattle(p, t, .7 * k)
    return claws(legs(p, off=lambda s, i: np.array([0, .07 * k * max(0, np.sin(t * TAU * 2.5 + (0 if s < 0 else np.pi))), 0]) if i == 0 else np.zeros(3)), IL * (1 - k) + V7(-.36, .74, .18, .25, .95, .2, 22) * k + (0, 0, 0, 0, 0, 0, c), IR * (1 - k) + V7(.36, .72, .18, -.25, .95, .2, 18) * k + (0, 0, 0, 0, 0, 0, c))


f.clip('taunt', 1.2, fn=lambda p, t, u: vanish(grumble(p, t, u), 'fire'), follow=SW)


def missing(p, t, u):
    """Where are they? Both eyes bend back over the edge, a claw feels in the slots, then the drawer falls open."""
    a = ramp(t, .05, .25) * ramp(t, .92, .78); b = ramp(t, .80, .92) * ramp(t, 1.4, 1.22); p.rot('body', 10 * a - 6 * b).move('body', y=-.03 * a + .03 * b); p.add('stalkL rx-70 rz-10; stalkR rx-70 rz10; eye* rx-30', a); p.add('jaw z.05 y-.05 rx26; lid* rx-22; low* rx-16; eye* s1.12', b); vanish(p, *HIDE); lick(p, t, u); p.size('fire', 1 + .3 * b, 1 + .6 * b, 1 + .3 * b)
    p.rot('stalkL', 0, 14 * np.sin(t * 13) * a); p.rot('stalkR', 0, 14 * np.sin(t * 13 + .5) * a); claws(legs(p), IL * (1 - a - b) + V7(-.30, .74, .06, .55, .1, -.8, 8 + 8 * np.sin(t * 20)) * a + V7(-.46, .56, .24, -.7, .7, .2, 34) * b, IR * (1 - b) + V7(.46, .54, .24, .7, .7, .2, 28) * b)


f.clip('empty_taunt', 1.4, fn=missing, follow=SW)


def flop(p, t, u):
    """On its back; the legs fold like a dead crab's, the knives fall out one after the other."""
    a, g = ramp(t, .08, .42, 'in'), ramp(t, .44, .8); p.add('jaw z.03 y-.03 rx20; lid* rx-20', bump(t, 0, .4)); p.move('body', y=.26 * np.sin(np.pi * min(1, t / .42)) - .06 * a, z=-.06 * a).rot('body', -172 * a - 6 * bump(t, .42, .62)); p.add('lid* rx52; low* rx20; jaw z.03 rx16', g); p.add('stalkL rz30 rx20; stalkR rz-30 rx20', a)
    for s, S_ in ((-1, 'L'), (1, 'R')):
        for i in range(3): q = g * (1 + .12 * np.sin(t * 22 + i) * ramp(t, 1.1, .7)); p.rot('leg%d' % i + S_, 0, 0, -s * (-20 * a + 60 * q)).rot('shin%d' % i + S_, 0, 0, s * (10 * a + 62 * q))
    for i in range(5): k = ramp(t, .20 + .04 * i, .55 + .04 * i); p.move('k%d' % i, *(DK[i] * .16 * k + np.array([(i - 2) * .16, 0, 0]) * k)).rot('k%d' % i, 58 * k, 0, (i - 2) * 34 * k)
    claws(p, IL * (1 - a) + V7(-.40, .36, .22, -.55, .25, .75, 20) * a, IR * (1 - a) + V7(.40, .36, .22, .55, .25, .75, 16) * a)


clip('die', 1.4, fn=flop, events=dict(land=.42), follow=SW)


# ---- the fan: up they come, turn over, points out: a peacock with intentions
def fan(p, out, over, spread, trem=0., t=0.):
    vanish(p, 'fire')
    for i in range(5):
        o = np.clip(out * 1.5 - .12 * abs(i - 2), 0, 1); q = np.clip(over * 1.4 - .1 * abs(i - 2), 0, 1); up = DK[i] * (.30 * o - .06 * q) + np.array([(i - 2) * .035 * spread, .02 * q, .05 * q]); a = np.degrees(ANG[i]); p.move('k%d' % i, *up).rot('k%d' % i, 30 * q, 0, -(180 if i >= 2 else -180) * q - ((i - 2) * 9 * spread + a * 0) + trem * np.sin(t * 60 + i * 1.3))


GL, GR = V7(-.50, .44, .22, -.95, .25, .35, 30), V7(.50, .44, .22, .95, .25, .35, 25)


def tellfan(p, t, u):
    a = ramp(t, .05, .30); tr = ramp(t, .42, .48) * ramp(t, .68, .60); p.move('body', y=-.03 * bump(t, 0, .16) + .055 * a, z=-.05 * a).rot('body', -13 * a); p.add('jaw z.03 y-.02 rx10; lid* rx12; stalkL rz9 rx10; stalkR rz-9 rx10', a); fan(p, ramp(t, .04, .20), ramp(t, .18, .38), ramp(t, .16, .42, 'back'), 3 * tr, t); claws(legs(p, wide=1.04), IL * (1 - a) + GL * a, IR * (1 - a) + GR * a)


f.clip('tell_fan', .7, fn=tellfan, events=[(.10, 'clang')], follow=SW)


def dofan(p, t, u):
    a = ramp(t, .0, .09, 'in'); r = ramp(t, .22, .50); w = a * (1 - r); g = 1 - ramp(t, 0, .10); p.move('body', y=.055 * (1 - a) - .05 * w, z=-.05 * (1 - a) + .13 * w).rot('body', -13 * (1 - a) + 24 * w); p.add('jaw z.03 y-.02 rx10; lid* rx12; stalkL rz9 rx10; stalkR rz-9 rx10', g); p.add('jaw z.06 y-.04 rx24; stalk* rx26', w); fly = ramp(t, .06, .135, 'in'); fan(p, 1, 1, 1)
    for i in range(5): p.rot('k%d' % i, 62 * a).move('k%d' % i, (i - 2) * .10 * fly, -.05 * fly, .55 * fly)
    if t > .116: vanish(p, *HIDE); p.D[p.sk.i('fire')] = None; p.c[p.sk.i('fire'), 6:] = max(.01, ramp(t, .16, .30, 'back')); lick(p, t, u)
    e = ramp(t, .50, .60) * ramp(t, .8, .72); p.add('stalk* rx-40', e); claws(legs(p, wide=1.04 - .04 * r), GL * (1 - a) + V7(-.38, .44, .36, -.35, .1, 1, 30) * w + IL * r + GL * 0, GR * (1 - a) + V7(.38, .44, .36, .35, .1, 1, 25) * w + IR * r)


f.clip('do_fan', .8, fn=dofan, events=dict(fire=.12), follow=SW)


# ---- the stab: shears up and wide open, then shut and through
SL, SL2 = V7(-.40, .78, .10, -.45, .92, .12, 32), V7(-.12, .46, .47, .16, .0, 1., 2)


def tellstab(p, t, u):
    a = ramp(t, .03, .24, 'back'); tr = np.sin(t * 60) * ramp(t, .28, .34) * ramp(t, .5, .43); p.move('body', y=-.05 * a, z=-.09 * a).rot('body', -10 * a, -22 * a, 9 * a); p.add('stalk* ry16 rx8; lid* rx10; jaw z.02 rx6', a); rattle(p, t, .5 * a); claws(legs(p, off=lambda s, i: np.array([0, .13 * a, .05 * a]) if (s < 0 and i == 0) else np.zeros(3)), IL * (1 - a) + SL * a + (0, 0, 0, 0, 0, 0, 5 * tr), IR * (1 - a) + V7(.44, .36, .24, .7, -.1, .7, 6) * a)


clip('tell_stab', .5, fn=tellstab, follow=SW)


def dostab(p, t, u):
    a = ramp(t, 0, .09, 'snap'); r = ramp(t, .24, .58); w = a * (1 - r); g = 1 - a; p.move('root', z=.42 * w).move('body', y=-.05 * g - .07 * w, z=-.09 * g + .10 * w).rot('body', -10 * g + 10 * w, -22 * g + 26 * w, 9 * g - 5 * w); p.add('stalk* ry16 rx8; lid* rx10; jaw z.02 rx6', g); p.add('stalk* rx16 ry-20; jaw z.05 y-.03 rx20; lid* rx14', w); rattle(p, t, w)
    claws(legs(p, off=lambda s, i: np.array([0, .13 * g + .05 * bump(r, .1, .9) if (s < 0 and i == 0) else .05 * bump(r, .1, .9) * (i % 2), (.05 * g if (s < 0 and i == 0) else 0) + (.42 if i == 0 else .26 if i == 1 else .16) * w])), SL * g + SL2 * w + IL * r, V7(.44, .36, .24, .7, -.1, .7, 6) * g + V7(.46, .44, .10, .8, .3, -.2, 14) * w + IR * r)


clip('do_stab', .62, fn=dostab, events=dict(step=.03, strike=.08), follow=SW)


# ---- collecting: they come home one by one, each with a thump
def collect(p, t, u):
    lick(p, t, u); p.size('fire', max(.01, 1 - ramp(t, .15, .85))); w = ramp(t, 0, .12) * ramp(t, 1.15, .98); p.move('body', y=-.05 * w).rot('body', 6 * w); p.add('stalk* rx-34; lid* rx-6', w)
    for n, i in enumerate((2, 0, 4, 1, 3)):
        c = .10 + .16 * n; k = ramp(t, c, c + .13, 'in'); p.move('k%d' % i, *(DK[i] * .75 * (1 - k))).rot('k%d' % i, 0, 0, (i - 2) * 6 * (1 - k)); b = bump(t, c + .12, c + .24); p.move('body', y=-.045 * b).rot('body', 5 * b, 0, -(i - 2) * 4 * b).squash('body', 1 - .07 * b); p.rot('lidL', 34 * b).rot('lidR', 34 * b)
        if t <= c: vanish(p, 'k%d' % i)
    claws(legs(p, wide=1 + .05 * w), IL * (1 - w) + V7(-.47, .60, .20, -.4, .95, .0, 26) * w, IR * (1 - w) + V7(.47, .60, .20, .4, .95, 0, 22) * w)


f.clip('collect', 1.2, fn=collect, events=[(.23 + .16 * n, 'clang') for n in range(5)], follow=SW)

f.hit('body', 'box', (.60, .46, .42), (0, .165, -.005)); f.hit('body', 'box', (.52, .20, .26), (0, .38, -.055), 'weak', when='empty'); f.hit('stalkL', 'capsule', (.075, .32), (-.012, .125, .03)); f.hit('stalkR', 'capsule', (.075, .32), (.012, .125, .03)); f.hit('handL', 'box', (.20, .10, .46), (0, 0, .15), 'armor'); f.hit('handR', 'box', (.18, .10, .40), (0, 0, .13)); f.hit('body', 'box', (1.02, .28, .62), (0, -.03, 0)); f.hit('k2', 'box', (.60, .20, .10), (0, .09, 0), 'armor')
f.point('mouth', 'jaw', (0, .42, .22), model=True); f.point('slots', 'body', (0, .62, -.05), model=True); f.point('claw', 'snipL', PV + (0, 0, .32), model=True)

if __name__ == '__main__': f.main()
