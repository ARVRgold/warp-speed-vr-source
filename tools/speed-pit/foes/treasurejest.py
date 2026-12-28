"""TREASURE JEST: a chest with a jester on a spring. Nothing but a chest, he swears. Then the bells ring and the lid bites. The jester = hit him when he is out (state "open"). Origin between the four feet.
Bind pose: lid open, jester up on his spring; every clip says how far the lid is open (degrees) and how far he is out (0..1)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8 import *                                                                                                                 # noqa: F401,F403
from _f1b import tub

f = Foe('treasurejest', 'TREASURE JEST', 'The treasure was the friends he bit along the way.', floor=FLOOR, size=1.1, radius=.55, height=1.5, tex=1024, pen=.0062, accent='#ff4fb0', stats=dict(hp=150, speed=2.4), stride=1.0, aim='jester', aimLimit=(20, 10), outline=1., pitch=6)
HG, OPEN = V3(0, .470, -.355), 105.                                                                                                 # hinge, how far the lid is open in the bind pose
W, D = 1.06, .72
f.bone('root', None, (0, 0, 0)); f.bone('box', 'root', (0, .12, 0)); f.bone('lid', 'box', HG); f.bone('lock', 'lid', (HG + rot((-OPEN, 0, 0)) @ (V3(0, .47, .375) - HG)))
f.bone('jbase', 'box', (0, .22, -.02)); f.bone('jester', 'box', (0, .80, -.02)); f.bone('jhead', 'jester', (0, 1.00, -.01)); f.bone('jaw', 'jhead', (0, 1.055, .06))
for s, q in ((-1, 'L'), (1, 'R')): f.bone('horn' + q, 'jhead', (s * .095, 1.245, -.02)); f.bone('tip' + q, 'horn' + q, (s * .235, 1.295, -.02)); f.bone('arm' + q, 'jester', (s * .10, .915, -.01)); f.bone('fore' + q, 'arm' + q, (s * .235, .86, .02)); f.bone('hand' + q, 'fore' + q, (s * .33, .93, .09)); f.bone('brow' + q, 'jhead', (s * .055, 1.21, .12))
f.bone('hornM', 'jhead', (0, 1.27, -.05)); f.bone('tipM', 'hornM', (0, 1.40, -.10))
R0 = rot((-OPEN, 0, 0)); OP = lambda m: m.warp(lambda P: (P - HG) @ R0.T + HG)                                                       # noqa: E731
# ---- the box, its gold and its teeth
f.add('chest', tub(W, D, [(0, .075), (.93, .075), (.955, .095), (1.0, .455), (1.0, .475), (.90, .475), (.885, .44), (.86, .15), (0, .15)], n=20, p=7, zones=['wood', 'wood', 'wood', 'gold', 'gold', 'lining', 'lining', 'lining']), 'wood', 'box', line=1., contact=.5)
BX = lambda y: .955 + (y - .095) / .36 * .045                                                                                         # noqa: E731
f.add('straps', merge(*[pipe([(x, .085, D / 2 * BX(.1) - .004), (x, .455, D / 2 + .006)], .040, 4, 3, flat=.35, up=(0, 0, 1), cap='flat') for x in (-.33, .33)], *[pipe([(x, .085, -D / 2 * BX(.1) + .004), (x, .455, -D / 2 - .006)], .040, 4, 3, flat=.35, up=(0, 0, 1), cap='flat') for x in (-.33, .33)]), 'gold', 'box', line=.8, contact=.5)
f.add('coins', turned([(0, .10), (.86, .20), (.70, .29), (.36, .355), (0, .37)], 10).at(scale=(W / 2 * .92, 1, D / 2 * .90)).warp(lambda P: P + np.stack([0 * P[:, 0], .035 * np.sin(P[:, 0] * 14 + 1) * np.cos(P[:, 2] * 17) * (P[:, 1] > .18), 0 * P[:, 0]], 1)), 'coin', 'box', line=.6, contact=.6)
f.add('coin1', same([turned([(0, -.009), (.050, -.009), (.050, .009), (0, .009)], 7, at=at, deg=dg) for at, dg in (((-.30, .345, .16), (50, 20, 10)), ((.26, .35, .18), (64, -30, 0)), ((.36, .33, -.02), (20, 0, 30)), ((-.38, .325, -.08), (30, 60, 0)))]), 'gold', 'box', line=.7, contact=.3)
f.add('toothlow', teeth([(-.485, .465, .16), (-.455, .465, .315), (0, .465, .338), (.455, .465, .315), (.485, .465, .16)], 13, [.05, .075, .085, .070, .085, .075, .05], out=(0, 1, .12), r=.026, k=4, seed=3), 'tooth', 'box', line=.7, contact=.2)
f.add('footL', merge(globe((-.42, .058, .28), (.085, .058, .090), 8, 6), *[horn((-.42 + .045 * k, .040, .34), (-.42 + .055 * k, .012, .425), .026, n=5, rows=3) for k in (-1, 0, 1)]).zoned('gold'), 'gold', 'box', line=.8, contact=.5); f.mirror('footL'); f.again('footL', 'footB1', 'box', pos=(0, 0, -.56)); f.again('footL', 'footB2', 'box', pos=(.84, 0, -.56))
f.add('ringL', merge(ring((-.555, .30, 0), .070, .013, 10, 5, (0, 0, 84)), rounded((.03, .055, .09), .010, at=(-.528, .365, 0))), 'gold', 'box', line=.7, contact=.4); f.mirror('ringL')
# ---- the lid: half a barrel, pink inside
A = np.linspace(0, np.pi, 11); arc = [(np.cos(a) * D / 2 * 1.02, .478 + np.sin(a) * .300) for a in A]; inn = [(np.cos(a) * D / 2 * .88, .480 + np.sin(a) * .245) for a in A[::-1]]
SH = sheet(lambda u, v: np.stack([(u - .5) * W * 1.0, .478 + np.sin(np.pi * v) * .300, -np.cos(np.pi * v) * D / 2 * 1.02], 1), 2, 11, .040, zones=('lining', 'wood')); cap = [(np.cos(a) * D / 2 * 1.03, np.sin(a) * .305) for a in np.linspace(0, np.pi, 13)]
f.add('lid', OP(merge(SH, *[plate(cap, .050, .010).at((s * (W / 2 - .015), .476, 0), (0, 90, 0)).zoned('wood2') for s in (-1, 1)])), 'wood', 'lid', line=1., contact=.4, dens=.9)
f.add('bands', OP(merge(*[sheet(lambda u, v, x=x: np.stack([x + (u - .5) * .085, .476 + np.sin(np.pi * v) * .316, -np.cos(np.pi * v) * D / 2 * 1.07], 1), 1, 9, .030) for x in (-.33, .33)])), 'gold', 'lid', line=.8, contact=.4)
f.add('rim', OP(pipe([(-W / 2 - .002, .484, -.30), (-W / 2 - .002, .484, .30), (-W / 2 + .05, .484, D / 2 + .008), (W / 2 - .05, .484, D / 2 + .008), (W / 2 + .002, .484, .30), (W / 2 + .002, .484, -.30)], .022, 5, 12, cap='flat')), 'gold', 'lid', line=.7, contact=.4)
f.add('toothup', OP(teeth([(-.485, .49, .15), (-.455, .49, .325), (0, .49, .352), (.455, .49, .325), (.485, .49, .15)], 12, [.05, .08, .075, .095, .075, .08, .05], out=(0, -1, .10), r=.027, k=4, seed=8)), 'tooth', 'lid', line=.7, contact=.2)
f.add('lock', OP(merge(plate([(-.075, .055), (.075, .055), (.075, -.04), (0, -.105), (-.075, -.04)], .045, .012).at((0, .500, .392)).zoned('gold'), globe((0, .500, .418), (.022, .022, .010), 8, 4).zoned('dark'), rounded((.016, .045, .012), .004, at=(0, .470, .416)).zoned('dark'))), 'gold', 'lock', line=.8, contact=.5)
# ---- the jester
JS = lambda V: (lambda k: dict(jbase=1 - k, jester=k))(np.clip((V[:, 1] - .24) / .52, 0, 1))                                          # noqa: E731
f.add('spring', spring((0, .22, -.02), (0, .80, -.02), .085, .021, 4.5, 4, 29), 'gold', JS, line=.6, contact=.2)
S = Sculpt(res=.0072, zone='face', bone='jhead'); S.add(ell((0, 1.130, .0), (.125, .128, .118))).add(cone((0, 1.06, .055), (0, .985, .125), .062, .024), .04, 'face', 'jaw').pair(ell((-.072, 1.095, .085), (.036, .030, .030)), .015).add(cone((0, 1.125, .105), (0, 1.150, .215), .030, .020), .02, 'nose').pair(cone((-.115, 1.13, 0), (-.175, 1.155, -.02), .030, .010), .01).cut(ell((0, 1.062, .115), (.075, .026, .060), (-4, 0, 0)), .006, 'maw')
f.sculpt('jhead', S, tris=710, weights=Soft(.03), dens=1.35); f.eye('eyeL', (-.050, 1.165, .080), .042, 'jhead', deg=(-2, -8, 0), iris='#ff4fd0', pupil=.34, irisr=.56, white='#fffdf0', lid='#ffd2a0', lidopen=52, lidtilt=10, low='#ffd2a0', lowopen=52, glow=1., dens=1.5, n=10)
f.add('jteeth', same([rounded((.024, .021, .009), .003, at=(x, 1.074 + .8 * x * x, .112 - 2.4 * x * x), deg=(0, x * 300, 0)) for x in (-.040, -.0135, .0135, .040)]), 'tooth2', 'jhead', line=.5, contact=0); f.add('browL', pipe([(-.098, 1.205, .085), (-.062, 1.232, .112), (-.022, 1.212, .128)], [.006, .012, .006], 5, 6), 'dark', 'browL', line=.6, contact=.3); f.mirror('browL')
f.add('hood', turned([(.124, .0), (.146, -.005), (.148, .019), (.134, .035), (.114, .070), (.07, .095), (0, .102)], 14, at=(0, 1.215, -.022), deg=(-12, 0, 0), zones=['gold', 'gold', 'gold', 'cap', 'cap', 'cap']), 'cap', 'jhead', line=.9, contact=.5)
HC = [(-.060, 1.225, -.02), (-.140, 1.330, -.02), (-.245, 1.320, -.02), (-.290, 1.215, -.015)]; f.add('hornL', merge(pipe(HC, [.066, .058, .038, .015], 7, 9).zoned('capL'), ), 'capL', Chain(['jhead', 'hornL', 'tipL'], HC[-1], .7), line=.9, contact=.4, wobble=.3)
HR = [(-x, y, z) for x, y, z in HC]; f.add('hornR', pipe(HR, [.066, .058, .038, .015], 7, 9), 'capR', Chain(['jhead', 'hornR', 'tipR'], HR[-1], .7), line=.9, contact=.4, wobble=.3); HM = [(0, 1.24, -.05), (0, 1.365, -.065), (0, 1.44, -.16), (0, 1.39, -.255)]; f.add('hornM', pipe(HM, [.066, .056, .036, .014], 7, 9), 'capM', Chain(['jhead', 'hornM', 'tipM'], HM[-1], .7), line=.9, contact=.4, wobble=.3)
bell = lambda q: globe(tuple(V3(*q) + (0, -.022, 0)), (.036, .036, .036), 9, 6)                                                       # noqa: E731
f.add('bellL', bell(HC[-1]), 'gold', 'tipL', line=.8, contact=.2); f.mirror('bellL'); f.add('bellM', bell(HM[-1]), 'gold', 'tipM', line=.8, contact=.2)
f.add('ruff', sheet(lambda u, v: np.stack([np.sin(TAU * u) * (.050 + .135 * v), .955 + .018 * v + .030 * v * np.sin(TAU * u * 7), np.cos(TAU * u) * (.050 + .125 * v) - .01], 1), 28, 1, .010, close_u=True), 'ruff', 'jester', line=.7, contact=.4, wobble=.2)
f.add('torso', turned([(0, .775), (.088, .78), (.112, .83), (.105, .90), (.060, .965), (0, .97)], 14, at=(0, 0, -.015)), 'suit', 'jester', line=.9, contact=.5); f.add('pom', same([globe((0, y, .104 - .02 * (y > .88)), (.020, .020, .016), 7, 5) for y in (.845, .905)]), 'gold', 'jester', line=.5, contact=.3)
WL = V3(-.33, .93, .09); f.add('armL', pipe([(-.07, .925, -.01), (-.11, .915, -.01), (-.235, .86, .02), tuple(WL)], [.036, .040, .036, .044], 7, 9), 'sleeve', Chain(['armL', 'foreL'], tuple(WL), .7), line=.8, contact=.5, wobble=.1); f.mirror('armL')
G = Sculpt(res=.0056, zone='glove', bone='handL'); mitt(G, WL, (150, 30, 0), .115, 'handL', curl=.25); f.sculpt('handL', G, tris=200, weights='handL', dens=1.1); f.mirror('handL')

f.coat('wood', '#1e6ad8', shade='#14207a', hi='#9ae8ff', dots=.8, shine=.10, scuff=.12, grime=0); f.coat('wood2', '#1e6ad8', shade='#14207a', hi='#9ae8ff', dots=.8, shine=.05, **N0); f.coat('lining', '#ff3f9a', shade='#8a1080', hi='#ffc0e0', **N0); f.coat('gold', '#ffc62a', shade='#c0481c', hi='#fff8c0', shine=.5, glow=.05, **N0); f.coat('coin', '#ffb51f', shade='#b8401c', hi='#fff2a0', shine=.3, glow=.12, **N0)
f.coat('tooth', '#ffd84a', shade='#c0501c', hi='#ffffff', shine=.45, glow=.12, **N0); f.coat('tooth2', '#ffffff', shade='#d8b8d0', glow=.3, ao=.1, **N0); f.coat('dark', '#3a1870', shade='#1c0a48', **N0); f.coat('face', '#ffdca8', shade='#f07a7a', hi='#fff6d8', dots=.7, **N0); hotrune(f, 'nose'); f.coat('maw', '#8a1048', shade='#40042a', light=0, **N0)
for z in ('cap', 'suit', 'sleeve', 'capM'): f.coat(z, '#ff2f9a', shade='#8a0f88', hi='#ffb8e0', shine=.1, **N0)
f.coat('capL', '#ff2f9a', shade='#8a0f88', hi='#ffb8e0', shine=.1, **N0); f.coat('capR', '#9ae82a', shade='#1f8a5a', hi='#f2ffc0', shine=.1, **N0); f.coat('ruff', '#fff8e8', shade='#b88ae0', hi='#ffffff', **N0); f.coat('glove', '#ffffff', shade='#a89ae0', **N0)


@f.under
def pattern(t):
    P = t.P; L = (P - HG) @ R0 + HG; lid = t.at('lid'); Q = np.where((lid > .5)[:, None], L, P); w = t.at('wood', 'wood2'); k = np.where(lid > .5, np.floor(np.arctan2(Q[:, 1] - .478, Q[:, 2]) / np.pi * 7), np.floor((Q[:, 1] - .075) / .127)); t.fill(w * (np.mod(k, 2) == 0) * .55, '#2f9af0')
    for z in ('cap', 'suit'): t.fill(t.at(z) * (P[:, 0] > 0), '#9ae82a')
    t.fill(t.at('suit') * t.edge(np.abs(np.mod(np.arctan2(P[:, 0], P[:, 2] + .015) / TAU * 8 + .5, 1) - .5) * .09 + np.abs(np.mod(P[:, 1] / .075, 1) - .5) * .055 - .022) * .9, '#4a2ad0'); t.fill(t.at('sleeve') * t.bands(np.abs(P[:, 0]), .062, .5), '#9ae82a')
    c = t.at('coin'); h = np.minimum(*[np.abs(np.hypot(np.mod(P[:, 0] / .062 + a, 1) - .5, np.mod(P[:, 2] / .062 + b, 1) - .5) - .42) for a, b in ((0, 0), (.5, .5))]); t.fill(c * (h < .07), '#c0581c'); li = t.at('lining'); t.fill(li * (np.mod(np.floor(Q[:, 0] / .075) + np.floor(Q[:, 1] / .075), 2) == 0) * .5, '#c81a90')
    f1 = t.at('face') * (P[:, 1] > 1.0); t.fill(f1 * t.edge(np.hypot(np.abs(P[:, 0]) - .078, P[:, 1] - 1.090) - .026) * (P[:, 2] > .02), '#ff5a9a'); t.fill(f1 * t.edge(np.abs(P[:, 0] - .050) * 1.9 + np.abs(P[:, 1] - 1.165) - .078) * (P[:, 2] > .03), '#4a9af8')


@f.over
def ink(t):
    P = t.P; L = (P - HG) @ R0 + HG; lid = t.at('lid'); Q = np.where((lid > .5)[:, None], L, P); w = t.at('wood', 'wood2'); a = np.arctan2(Q[:, 1] - .478, Q[:, 2]) / np.pi * 7; d = np.where(lid > .5, (np.mod(a + .5, 1) - .5) * .14, np.mod(Q[:, 1] - .075 + .0635, .127) - .0635); t.fill(w * t.line(d, .0046), '#0e1650')
    s = np.where(np.abs(Q[:, 0]) > W / 2 - .03, Q[:, 2], Q[:, 0]); r = np.where(lid > .5, np.floor(a), np.floor((Q[:, 1] - .075) / .127)); t.fill(w * t.line(np.mod(s + .13 * r, .47) - .235, .0035) * (np.abs(d) > .004), '#0e1650'); t.fill(w * t.line(np.mod(np.where(lid > .5, a * .14, Q[:, 1]) + .006 * np.sin(s * 34 + r * 2), .042) - .021, .0016) * (np.sin(s * 21 + r * 5) > .35), '#123a9a')


SW = [(['hornL', 'tipL'], 2.4, .18, .9), (['hornR', 'tipR'], 2.4, .18, .9), (['hornM', 'tipM'], 2.2, .18, .9)]


def st(p, lid=30., out=0., face=0., arm=0., x=0., z=0.):
    """The state: lid open by so many degrees, jester out 0..1 (0 = eyes just behind the teeth when the lid is ajar, -1 = down on the gold)."""
    p.rot('lid', OPEN - lid); y = key(out, (-1, -.80), (0, -.50), (1, 0), (1.6, .34)) if out <= 1.6 else .34; p.move('jester', y=y, x=x, z=z + .13 * (1 - max(0, min(out, 1)))); k = max(0, min(1, 1 - out)); p.rot('hornL', 0, 0, 40 * k); p.rot('hornR', 0, 0, -40 * k); p.rot('hornM', -40 * k); p.size('hornM', 1 - .3 * k); q = .82 + .18 * (1 - k); p.size('jester', q)
    [(p.rot('arm' + b, 0, 0, s * -40 * k), p.size('arm' + b, 1 - .75 * k)) for b, s in (('L', -1), ('R', 1))]; return p


def idle(p, t, u): b = wave(u, 3); st(p, 40 + 4 * b, -.02 + .03 * b); p.squash('box', 1 + .012 * b); p.rot('jhead', 0, 22 * wave(u, 1), 8 * wave(u, 1, .2)); blink(p, u, .55, .61); p.rot('jaw', 3 + 3 * b)
f.clip('idle', 2.4, loop=True, fn=idle, follow=SW)


def move(p, t, u): a = bump(u, .22, .80); s = bump(u, .02, .20) + bump(u, .82, 1.); st(p, 40 - 26 * s + 26 * a, .0 + .22 * a); p.squash('box', 1 - .20 * s + .10 * a); p.rot('box', -11 * bump(u, .16, .5) + 10 * bump(u, .5, .84), 0, 0); p.move('root', y=.30 * a, z=hopz(u, 1.0, .81, .21)); p.rot('jhead', -6 * a, 0, 0)
f.clip('move', .7, loop=True, fn=move, events=dict(land=.57), follow=SW)
f.clip('closed', 2.4, loop=True, fn=lambda p, t, u: (st(p, 0, -1), p.rot('lid', -2.2 * max(0, np.sin(t * 40)) * bump(u, .80, .90)), p.move('lock', y=.004 * bump(u, .8, .9))))
f.clip('spawn', 1.0, fn=lambda p, t, u: (st(p, key(t, (0, 0), (.62, 0), (.74, 62, 'out'), (.9, 34), (1, 40)), key(t, (0, -1), (.62, -1), (.76, .45, 'out'), (.9, -.08), (1, -.02))), p.move('root', y=1.5 * (1 - key(t, (0, 0), (.36, 1, 'in'), (1, 1))) + .16 * bump(t, .40, .62)), p.squash('box', key(t, (0, 1.1), (.36, 1.1), (.42, .72, 'out'), (.56, 1.05), (.64, .90), (.8, 1.03), (1, 1))), p.size('root', key(t, (0, .05), (.2, 1), (1, 1)))), events=dict(land=.36), follow=SW)
f.clip('hurt', .25, fn=lambda p, t, u: (st(p, 40 - 30 * hit(u), -.02), p.rot('box', -9 * hit(u), 7 * hit(u), 0), p.squash('box', 1 - .06 * hit(u)), p.rot('jhead', -16 * hit(u), 0, 10 * hit(u)), p.rot('lidL', 70 * hit(u)), p.rot('lidR', 70 * hit(u)), p.rot('jaw', 24 * hit(u))), follow=SW)
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (st(p, 100 + 4 * wave(u, 2), .72 + .04 * wave(u, 2)), p.rot('jester', 34 + 10 * wave(u, 1), 0, 24 * wave(u, 1, .25)), p.move('jester', z=.13, x=.08 * wave(u, 1, .25)), p.rot('jhead', 14, 0, 18 * wave(u, 1)), spin_eyes(p, u, 22, 2), p.rot('jaw', 18), p.rot('armL', 0, 0, 34), p.rot('armR', 0, 0, -34)), follow=SW)


def taunt(p, t, u): k = key(t, (0, 0), (.22, 1, 'back'), (1.1, 1), (1.4, 0)); w = np.sin(t * 24) * k; st(p, 40 + 58 * k, -.02 + .80 * k); [(p.rot('arm' + b, 0, s * -30 * k, s * 62 * k), p.rot('fore' + b, 0, 0, s * (78 * k + 14 * w))) for b, s in (('L', -1), ('R', 1))]; p.rot('jester', 0, 0, 9 * w); p.rot('jhead', -4 * k, 0, 16 * k - 5 * w); p.rot('jaw', 22 * k + 6 * w); p.move('browL', y=.014 * k); p.move('browR', y=.014 * k)
f.clip('taunt', 1.4, fn=taunt, follow=SW)
f.clip('tell_bite', .9, fn=lambda p, t, u: (lambda k, s: (st(p, 40 - 34 * bump(t, 0, .30) + 62 * k + 5 * s, -.02 - .5 * k), p.rot('box', -20 * k + 1.5 * s), p.move('box', y=.02 * k, z=-.07 * k), p.squash('box', 1 + .10 * k), p.rot('jhead', 0, 10 * np.sin(t * 40) * (1 - ramp(t, .6, .9)))))(key(t, (0, 0), (.18, 0), (.48, 1, 'back'), (.9, 1)), np.sin(t * 52) * ramp(t, .05, .2) * (1 - ramp(t, .6, .9))), follow=SW[:0])
f.clip('do_bite', .8, fn=lambda p, t, u: (lambda a, r: (st(p, key(t, (0, 102), (.13, 0, 'in'), (.24, 18, 'out'), (.32, 0, 'in'), (.42, 14), (.50, 0, 'in'), (.8, 40)), key(t, (0, -.52), (.5, -.9), (.8, -.02))), p.rot('box', -20 * a + 17 * r), p.move('box', y=.02 * a, z=-.07 * a), p.move('root', z=.42 * r, y=.10 * bump(t, .0, .22)), p.squash('box', 1 + .10 * a - .07 * bump(t, .13, .3))))(1 - ramp(t, 0, .13), key(t, (0, 0), (.15, 1, 'out'), (.42, 1), (.8, 0))), events=dict(strike=.15), follow=SW[:0])


def laugh_(p, t, u, k=1.): w = wave(u, 6); st(p, 112 + 3 * w, 1. + .03 * w); p.rot('jester', -8 + 5 * w, 8 * wave(u, 1), 13 * wave(u, 2)); p.rot('jhead', -18 + 5 * w, 0, 8 * wave(u, 2, .2)); p.rot('jaw', 18 + 8 * w); p.rot('armR', -34, -20, 12 * wave(u, 2)); p.rot('foreR', -30 - 9 * w, 0, 0); p.rot('armL', 0, 40, 58); p.rot('foreL', 0, 60, -80); p.rot('lidL', 22); p.rot('lidR', 22); return p


f.clip('out', .7, fn=lambda p, t, u: (st(p, key(t, (0, 40), (.10, 24), (.20, 118, 'out'), (.4, 106), (.7, 112)), key(t, (0, -.02), (.12, -.4), (.30, 1.5, 'out'), (.44, .72), (.58, 1.12), (.7, 1.))), p.rot('jester', key(t, (0, 0), (.2, 0), (.34, -16), (.7, -8))), p.rot('jhead', key(t, (0, 0), (.2, 14), (.34, -24), (.7, -18))), p.rot('jaw', key(t, (0, 0), (.3, 30), (.7, 18))), p.rot('armR', *(ramp(t, .2, .6) * V3(-34, -20, 0) + bump(t, .15, .6) * V3(0, 0, 70))), p.rot('foreR', -30 * ramp(t, .4, .7)), p.rot('armL', *(ramp(t, .4, .7) * V3(0, 40, 58) - bump(t, .15, .6) * V3(0, 0, 70))), p.rot('foreL', 0, 60 * ramp(t, .4, .7), -80 * ramp(t, .4, .7)), p.rot('lidL', 22 * ramp(t, .5, .7)), p.rot('lidR', 22 * ramp(t, .5, .7)), p.squash('box', 1 - .10 * bump(t, .02, .2) + .06 * bump(t, .2, .4))), events=dict(open=.20), follow=SW)
f.clip('laugh', 1.6, loop=True, fn=laugh_, follow=SW)
f.clip('in', .6, fn=lambda p, t, u: (st(p, key(t, (0, 112), (.12, 112), (.35, 0, 'in'), (.42, 7), (.48, 0), (.6, 40)), key(t, (0, 1.), (.08, 1.15), (.28, -1, 'in'), (.46, -1), (.6, -.02))), p.rot('jester', -8 * (1 - ramp(t, 0, .2))), p.rot('jhead', -18 * (1 - ramp(t, 0, .2)) + 10 * bump(t, 0, .2)), p.rot('jaw', 24 * (1 - ramp(t, .1, .3))), p.rot('armL', 0, 0, 40 * bump(t, .0, .28)), p.rot('armR', 0, 0, -40 * bump(t, .0, .28)), p.squash('box', 1 - .12 * bump(t, .34, .5))), events=dict(shut=.35), follow=SW)
f.clip('die', 1.2, fn=lambda p, t, u: (lambda g, d: (st(p, key(t, (0, 40), (.16, 122, 'out'), (.62, 118), (.86, 46, 'in'), (.94, 58), (1.02, 48), (1.2, 48)), key(t, (0, -.02), (.18, 1.6, 'out'), (.36, .9), (.8, .60))), p.rot('jester', 74 * g + 10 * d, 0, 14 * g), p.move('jester', z=.24 * g), p.rot('jhead', 24 * g + 10 * d), p.rot('jaw', 24), p.rot('lidL', 90 * g), p.rot('lidR', 90 * g), p.rot('armL', 30 * g, 0, 44 * g), p.rot('armR', 30 * g, 0, -44 * g), p.rot('box', 0, 0, 5 * bump(t, .1, .4)), p.squash('box', 1 - .10 * ramp(t, .7, .9))))(ramp(t, .30, .75), np.sin((t - .7) * 16) * ramp(t, .68, .74) * (1 - ramp(t, .75, 1.2))), follow=SW)
f.hit('box', 'box', (1.10, .44, .78), (0, .17, 0), 'armor'); f.hit('lid', 'box', (1.12, .80, .46), tuple(R0 @ V3(0, .165, .355)), 'armor'); f.hit('jhead', 'sphere', .185, (0, .13, .02), 'weak', when='open'); f.hit('jester', 'capsule', (.13, .34), (0, .05, 0), 'weak', when='open'); f.hit('jbase', 'capsule', (.09, .5), (0, .28, 0), 'soft')
f.point('mouth', 'jaw', (0, 1.06, .13), model=True); f.point('jester', 'jhead', (0, 1.13, 0), model=True); f.point('lid', 'lock', tuple(HG + R0 @ (V3(0, .50, .42) - HG)), model=True)

if __name__ == '__main__': f.main()
