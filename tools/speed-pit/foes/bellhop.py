"""DEAD RINGER: the night porter of the Hotel Mortis. His head is the bell of the front desk; one slap on the button and the whole floor comes running. He carries the luggage of a guest who never checked out: shoot the green heart in the lid and the guest pulls him in."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f7 import *                                                                                                                 # noqa: F401,F403

f = Foe('bellhop', 'DEAD RINGER', 'One ring and the whole hotel is up.', floor=FLOOR, size=1.9, radius=.42, height=1.95, tex=1024, pen=.0062, accent='#ff2f8e', stats=dict(hp=170, speed=1.1), stride=.90, aim='head', aimLimit=(45, 25), outline=1., pitch=6)
B = Biped(f, (0, .80, 0), (0, 1.02, 0), (0, 1.38, 0), (0, 1.455, -.10), (-.205, 1.255, 0), (-.335, 1.030, .0), (-.405, .810, .045), (-.095, .765, 0), (-.110, .440, .015), (-.118, .115, -.012))
W, Hc, D_ = .315, 1.36, .25; C0 = V3(-.60, 0, .06); f.bone('coffin', 'root', C0); f.bone('lid', 'coffin', C0 + (W * .98, .7, D_ / 2)); f.bone('knob', 'head', (0, 1.700, 0))
for q, s in (('L', 1), ('R', -1)): m = V3(s, 1, 1); f.bone('eye' + q, 'head', V3(-.078, 1.590, .165) * m); f.bone('lid' + q, 'head', V3(-.078, 1.590, .165) * m); f.bone('lod' + q, 'coffin', C0 + (s * -.12, .80, 0))

# ---- the page uniform
S = Sculpt(res=.0085, zone='coat', bone='chest'); S.add(ell((0, 1.150, 0), (.185, .190, .125))).add(cone((-.150, 1.255, 0), (.150, 1.255, 0), .072, .072), .05).add(ell((0, .945, .020), (.182, .150, .150), (4, 0, 0)), .05, 'coat', 'hips').add(lathe((0, 0, 0), [(0, .92), (.155, .92), (.195, .800), (.190, .790), (0, .800)], .006), .03, 'coat', 'hips')
S.welt(plane((0, 1, 0), .845), .012, .008); S.add(cone((0, 1.27, 0), (0, 1.40, 0), .092, .080), .010, 'collar', 'chest'); f.sculpt('coat', S, tris=600, weights=Soft(.09), dens=1.0)
S = Sculpt(res=.0080, zone='pants', bone='hips'); S.add(ell((0, .790, 0), (.165, .085, .125)))
for s, q in ((1, 'L'), (-1, 'R')): m = V3(s, 1, 1); S.add(cone(B.hi * m, B.kn * m, .088, .066), .03, 'pants', 'thigh' + q).add(cone(B.kn * m, (B.an + (0, .06, 0)) * m, .066, .058), .012, 'pants', 'shin' + q)
f.sculpt('pants', S, tris=520, weights=Soft(.07))
S = Sculpt(res=.0072, zone='shoe', bone='footL'); A = B.an; S.add(ell(A + (0, -.062, .100), (.068, .050, .120))).add(ell(A + (0, -.045, .005), (.056, .062, .072)), .03).cut(plane((0, 1, 0), .006), .0); S.welt(plane((0, 1, 0), .026), .008, .006); f.sculpt('shoeL', S, tris=230, weights='footL'); f.mirror('shoeL')
S = Sculpt(res=.0072, zone='coat', bone='armL'); S.add(cone(B.sh, B.el, .070, .058)).add(cone(B.el, B.ha + (B.el - B.ha) * .12, .058, .056), .012, 'coat', 'foreL').add(cone(B.ha + (B.el - B.ha) * .30, B.ha + (B.el - B.ha) * .06, .068, .072), .004, 'collar', 'foreL')
H = B.ha; d = (H - B.el) / np.linalg.norm(H - B.el); S.add(ell(H + d * .050, (.040, .060, .052), (0, 0, -17)), .008, 'glove', 'handL')
for k, (z, l) in enumerate(((.042, .080), (.004, .092), (-.034, .080))): a_ = H + d * .080 + (0, 0, z); S.add(cone(a_, a_ + d * l * .8 + (.01, 0, z * .2 + .012), .0215, .0180), .007, 'glove', 'handL')
S.add(cone(H + d * .02 + (0, 0, .036), H + d * .070 + (.018, 0, .092), .0205, .0175), .008, 'glove', 'handL'); f.sculpt('armL', S, tris=540, weights=Chain(['armL', 'foreL', 'handL'], tuple(H + d * .2), .5), contact=.4); f.mirror('armL')
f.add('buttons', merge(*[globe((s * (.052 + .030 * (y - .95) / .25), y, .142 - 1.6 * (y - 1.06) ** 2 + (.012 if y < 1.05 else .0)), (.020, .020, .012), 6, 4) for y in (.93, 1.03, 1.13, 1.22) for s in (-1, 1)]), 'gold', lambda V: (lambda k: dict(chest=k, hips=1 - k))(ss(.94, 1.06, V[:, 1])), line=.7, contact=.4)
f.add('epL', merge(globe((0, 0, 0), (.092, .034, .078), 9, 6).at((-.205, 1.318, 0), (0, 0, 16)), *[pipe([(-.272, 1.300, z), (-.300, 1.262, z * 1.12), (-.304, 1.215, z * 1.15)], [.018, .018, .014], 5, 3) for z in (-.056, -.019, .019, .056)]), 'gold', lambda V: {'chest': np.full(len(V), .55), 'armL': np.full(len(V), .45)}, line=.8, contact=.3); f.mirror('epL')

f.bone('seat', 'hips', (0, .86, -.150)); f.add('seat', plate(heart(.115, n=2), .034, .010).warp(lambda V: V * (-1, 1, -1)).at((0, .860, -.172), (6, 0, 0)), 'heart', 'seat', line=.9, contact=0, dens=1.2)

# ---- the head: base plate (his jaw), dome, button
f.add('base', turned([(0, 1.405), (.215, 1.405), (.232, 1.418), (.232, 1.440), (.215, 1.452), (0, 1.446)], 20, zones=['base', 'base', 'base', 'base', 'maw']), 'base', 'jaw', line=1., contact=.4)
f.add('dome', turned([(0, 1.468), (.196, 1.468), (.236, 1.462), (.240, 1.474), (.212, 1.500), (.205, 1.560), (.180, 1.630), (.125, 1.682), (.050, 1.704), (0, 1.706)], 22, zones=['maw', 'brass', 'brass', 'brass', 'brass', 'brass', 'brass', 'brass', 'brass'], edge=50), 'brass', 'head', line=1., contact=.3, dens=1.2)
f.add('teethu', teeth([(-.150, 1.468, .140), (-.080, 1.468, .194), (0, 1.468, .212), (.080, 1.468, .194), (.150, 1.468, .140)], 7, .036, (0, -1, .02), .0215, sharp=False, k=4, jitter=.35, gap=.05, flat=.5, skip=(5,)), 'tooth', 'head', line=.5, contact=0)
f.add('clapper', merge(pipe([(0, 1.47, .02), (0, 1.440, .04)], .010, 5, 2), globe((0, 1.432, .045), .024, 8, 6)), 'tongue', 'head', line=.6, contact=.2); f.add('stem', turned([(0, 1.690), (.020, 1.690), (.020, 1.730), (0, 1.730)], 8), 'steel', 'head', line=.7, contact=.3)
f.add('knob', turned([(0, 1.715), (.046, 1.715), (.056, 1.724), (.054, 1.742), (.036, 1.758), (0, 1.763)], 14), 'knob', 'knob', line=.9, contact=.3)
f.add('nose', globe((0, 1.560, .222), (.028, .036, .034), 9, 6), 'nose', 'head', line=.7, contact=.4)
f.add('stacheL', horn((.004, 1.526, .218), (-.165, 1.545, .150), .026, (-.004, -.034, .022), 7, 7, .7, .7), 'hair', 'head', line=.7, contact=.4); f.mirror('stacheL'); f.add('browL', pipe([(-.128, 1.655, .130), (-.080, 1.672, .158), (-.030, 1.648, .182)], [.008, .016, .009], 5, 6), 'hair', 'head', line=.5, contact=.3); f.mirror('browL')
for q, s in (('L', 1), ('R', -1)): zeye(f, 'ball' + q, (s * -.078, 1.590, .165), .054, 'eye' + q, (-6, s * -12, 0), .72, '#c01a5a', .36, .50, lid='lidskin', lidopen=(30, 18)[q == 'R'], lidbone='lid' + q, tilt=s * 10, n=13, glow=.5, dens=1.4)

# ---- the luggage: coffin, lid with the glowing heart, the guest
f.add('box', tray(coffin(W, Hc), -D_ / 2, D_ / 2, .030, .030).at(C0), 'wood', 'coffin', line=1., contact=.4, dens=.95); f.add('feet', same([rounded((.09, .07, .10), .02, at=C0 + (x, 1.0 * .0 + .02, -.0)) for x in (-.10, .10)]), 'gold', 'coffin', line=.7, contact=.3)
LZ = C0 + (0, 0, D_ / 2 + .022); f.add('lid', plate(coffin(W, Hc, .012), .040, .010, at=LZ), 'wood', 'lid', line=1., contact=.5); HP = LZ + (0, .93, .022); f.add('hrim', plate(heart(.158, n=2), .030, .010, at=HP), 'gold', 'lid', line=.9, contact=.3); f.add('heart', plate(heart(.118, n=2), .046, .014, at=HP + (0, .002, .004)), 'heart', 'lid', line=.6, contact=0, dens=1.3)
f.add('handles', merge(*[pipe([(x_, y0, .010), (x_ + s * .020, y0, .050), (x_ + s * .020, y0 + .16, .050), (x_, y0 + .16, .010)], .014, 6, 7) .at(LZ) for s, x_, y0 in ((-1, -.17, .16), (1, .17, .16))]), 'gold', 'lid', line=.7, contact=.4); f.add('band', plate([(-.205, .485), (.205, .485), (.218, .545), (-.218, .545)], .066, .006, at=LZ), 'trim', 'lid', line=.6, contact=0)
for q, s in (('L', -1), ('R', 1)):
    G = Sculpt(res=.0085, zone='guest', bone='lod' + q); o = C0 + (s * .12, .80, 0); G.add(cone(o + (0, -.18, 0), o + (0, .16, .0), .050, .046), 0, 'sleeve').add(ell(o + (0, .235, 0), (.058, .070, .040)), .02, 'guest'); [G.add(cone(o + (x, .27, 0), o + (x * 1.5, .385 - abs(x) * .4, .045), .021, .019), .008, 'guest') for x in (-.040, 0, .040)]; G.add(cone(o + (-s * .04, .21, .01), o + (-s * .105, .265, .035), .021, .018), .008, 'guest'); f.sculpt('guest' + q, G, tris=190, weights='lod' + q, contact=0)

# ---- colors
N0 = dict(grime=0, scuff=0)
f.coat('coat', '#ff2f8e', shade='#8a0c70', hi='#ffb8d8', dots=.85, grime=.1, scuff=0); f.coat('collar', '#5a2ad8', shade='#26107c', hi='#c0a4ff', **N0); f.coat('pants', '#5a2ad8', shade='#26107c', hi='#c0a4ff', dots=.8, grime=.2, scuff=0); f.coat('shoe', '#2a1a5c', shade='#120830', hi='#a890f0', shine=.6, **N0); f.coat('glove', '#fff6e8', shade='#b090d0', **N0)
f.coat('gold', '#ffb02a', shade='#b04a1c', hi='#fff2b0', shine=.5, **N0); f.coat('brass', '#ffa62a', shade='#b8401c', hi='#fff6c0', shine=.75, dots=.9, light=1, **N0); f.coat('base', '#3a1a7c', shade='#1a0a48', hi='#b09af0', shine=.3, **N0); f.coat('maw', '#7a1444', shade='#4a0a30', hi='#a02058', light=0, dots=0, shine=0, ao=.4, **N0); f.coat('tongue', '#ff5a7a', shade='#a01a4a', shine=.5, **N0); f.coat('steel', '#d8e0fc', shade='#6a70b8', shine=.6, **N0); f.coat('knob', '#d8e0fc', shade='#6a70b8', hi='#ffffff', shine=.8, **N0)
f.coat('tooth', '#fff6de', shade='#d8b8d8', light=0, crease=0, ao=0, glow=.35, line=.6, **N0); f.coat('nose', '#ff6a4a', shade='#b0204a', hi='#ffe0c0', shine=.4, **N0); f.coat('hair', '#3a1a7c', shade='#1a0a48', hi='#a080f0', **N0); f.coat('lidskin', '#ff8a1a', shade='#b0301c', hi='#ffe0a0', **N0)
f.coat('wood', '#2f5cf0', shade='#141c84', hi='#a8d0ff', dots=.8, shine=.15, scuff=.2, grime=.1); f.coat('rim', '#8ab4ff', shade='#3a4ac0', **N0); f.coat('lining', '#8a1a8a', shade='#3a0a50', hi='#e070e0', light=0, ao=.6, **N0); f.coat('trim', '#fff0d8', shade='#b090c8', **N0); green(f, 'heart', glow=.95); f.coat('guest', '#ff9a3a', shade='#d8602a', hi='#ffe4b0', dots=.6, glow=.35, ao=.2, **N0); f.coat('sleeve', '#fff0d8', shade='#c8b0e8', glow=.2, ao=.2, **N0)


@f.under
def pattern(t):
    x, y, z = t.P.T; m = t.at('coat') * t.at('coat'); c = t.at('coat'); k = t.at('pants'); t.fill(k * t.edge(np.abs(z) - .012) * (np.abs(x) > .13), '#ff2f8e'); p = V3(*C0); w = t.at('wood'); t.fill(w * t.bands(x - p[0] + .02 * np.sin(y * 7) + t.noise(5, 2, 2) * .05, .062, .18), '#2140c8')
    l = t.at('lining'); t.fill(l * t.edge(np.abs(np.abs(np.mod((x - p[0]) / .15 + (y / .15), 1) - .5) - .5) * .15 - .006), '#5a0f66'); t.fill(l * t.edge(np.abs(np.abs(np.mod((x - p[0]) / .15 - (y / .15), 1) - .5) - .5) * .15 - .006), '#5a0f66')
    [t.fill(l * t.edge(np.hypot((x - p[0] - s * .075) / 1.0, (y - 1.13) / 1.25) - .036), '#fff6c0') for s in (-1, 1)]; [t.fill(l * t.edge(np.hypot(x - p[0] - s * .068, y - 1.125) - .013), '#2a0640') for s in (-1, 1)]; g = t.at('sleeve'); t.fill(g * t.bands(y, .058, .5), '#38b0e8')
    b = t.at('brass'); t.fill(b * ss(.050, .020, np.linalg.norm((np.abs(x) - .150, y - 1.520, z - .135), axis=0)) * .8, '#ff5a5a')


@f.over
def drawings(t):
    [t.stitch([V3(s * .115, y, .135) for y in (1.20, 1.0, .88)], on='coat', color='#ffd0ec') for s in (-1, 1)]; patch(t, 'pants', B.kn * (-1, 1, 1) + (0, .01, .066), (.2, 0, 1), .11, '#ff9a3a', deg=10); t.stroke([V3(.055, 1.655, .170), V3(.075, 1.635, .182), V3(.062, 1.615, .186), V3(.085, 1.60, .185)][::1], .0036, '#8a2a1c', on='dome', smooth=False) if False else None
    t.decal((.120, 1.645, .125), (.8, .6, .9), .05, lambda cv: [cv.brush([(-16, -10), (0, 8), (14, -4)], 5, '#8a2a1c'), cv.brush([(0, 8), (-4, 18)], 4, '#8a2a1c')], on='dome', depth=.05)


# ================================================================================================ moves
F0 = V3(-.125, .115, .0); FM = V3(-1, 1, 1); CI = V3(-.62, 0, .05)                                                              # the coffin stands at his left
D0 = B(hip=(0, -.03, 0), l=V3(-.56, 1.40, .05), r=V3(.40, .86, .16), pl=(-1, .3, -.4), pr=(1, -.2, -.8), wl=(0, 0, 60), wr=(0, 0, 0), a=F0, b=F0 * FM, ya=-14, yb=14, jaw=6., lid=(8, 14))


def out(p, q, at=CI, R=None, lid=0., guest=0., seat=0.):
    """His pose, then the coffin (foot end's place, rotation in the frame of root), the lid (degrees open) and the guest (0..1)."""
    B.put(p, q); A = p.world()[0][0]; put(p, 'coffin', p.where('root', V3(*at)), A @ (np.eye(3) if R is None else R)); p.rot('lid', 0, lid, 0)
    [p.size('lod' + s, max(.01, guest)) for s in 'LR']; p.size('seat', max(.01, seat)); return p


def idleq(u): s = wave(u, 1); return B(D0, hip=(.02, -.030 + .010 * s, 0), hr=(0, 0, 2), cr=(1.5 * s, 4, -3), dr=(2 * wave(u, 1, .2), 8 * wave(u, 1, .1), 5 * s), jaw=5 + 4 * s, r=V3(.40, .86 + .012 * s, .16), lid=(8 + 64 * bump(u, .60, .67), 14 + 64 * bump(u, .62, .69)))


f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: out(p, idleq(u), R=rot((0, 0, 1.2 * wave(u, 1)))))


def move(p, t, u):                                                                                                                # hugs the coffin and waddles: tall luggage has its own mind
    s = -np.cos(TAU * (u - .06)); d = abs(np.sin(TAU * (u - .06))); at = V3(-.50, .14 + .035 * d, .10); q = B(D0, hip=(.05 * s + .04, -.045 + .030 * d, 0), hr=(0, 6 * s, 7 * s), cr=(-4, -6 * s, -9 - 4 * s), dr=(2, 0, 8 - 6 * s), l=V3(-.80, .92 + .03 * d, .24), pl=(-1, 0, -1), wl=(0, 60, 40), r=V3(.12, .98 + .03 * d, .30), pr=(.6, -.6, -.4), wr=(0, 0, -50), jaw=8 + 8 * d, **B.walk(u, .90, .10, .58, 18, .012)); out(p, q, at, rot((-4, 0, -7 + 5 * s)))


f.clip('move', 1.0, loop=True, fn=move, events=[(0., 'step'), (.5, 'step')])
G0 = V3(0, .10, .50); GQ = B(D0, hip=(0, -.09, -.04), hr=(4, 0, 0), cr=(8, 0, 0), dr=(-8, 0, 0), l=V3(-.30, 1.02, .44), r=V3(.30, 1.02, .44), pl=(-1, -.3, -.2), pr=(1, -.3, -.2), wl=(-60, 0, 30), wr=(-60, 0, -30), a=F0 + (-.03, 0, .06), b=(F0 + (-.03, 0, -.08)) * FM, jaw=3, lid=(20, 20))
f.clip('guard', 1.2, loop=True, fn=lambda p, t, u: out(p, B(GQ, hip=(.025 * wave(u, 1), -.09, -.04), dr=(-8, 0, 5 * wave(u, 1, .2)), ey=(14 * wave(u, 1), 0)), G0 + (.025 * wave(u, 1), .008 * wave(u, 2), 0), rot((-3, 0, 2 * wave(u, 1)))))
f.clip('lidhit', .3, fn=lambda p, t, u: (lambda k: out(p, B(GQ, hip=(0, -.09, -.04 - .10 * k), cr=(8 - 14 * k, 0, 0), dr=(-8 - 10 * k, 0, 0), jaw=3 + 20 * k, lid=(20 - 40 * k, 20 - 40 * k)), G0 + (0, 0, -.08 * k), rot((-3 - 7 * k, 0, 0)), -14 * k))(hit(u)))
RUP = B(D0, hip=(.02, .01, 0), cr=(-6, 0, -8), dr=(-2, 0, 0), r=V3(.16, 2.02, .06), pr=(1, .2, -.2), wr=(0, 0, -100), jaw=16, lid=(-8, -8), ey=(0, 24)); RDN = B(D0, hip=(0, -.10, 0), cr=(8, 0, 0), dr=(10, 0, 0), hs=.90, r=V3(.055, 1.735, .02), pr=(1, .1, -.2), wr=(0, 0, -100), jaw=34, lid=(-14, -14))
f.clip('tell_ring', .7, fn=lambda p, t, u: (out(p, B.seq(t, (0, idleq(0.)), (.12, B(D0, hip=(0, -.08, 0), cr=(8, 0, 0))), (.42, RUP, 'back'), (.7, RUP))), p.rot('handR', 14 * wave(t / .7, 3) * ramp(t, .40, .46) * (1 - ramp(t, .62, .7)))))


def do_ring(p, t, u):
    q = B.seq(t, (0, RUP), (.12, RDN, 'in'), (.22, RDN), (.40, B(D0, hip=(0, .0, 0), jaw=26, lid=(-12, -12), r=V3(.34, 1.70, .1), cr=(-4, 0, 0)), 'out'), (.8, idleq(0.))); out(p, q); k = np.exp(-max(0, t - .12) * 5) * (t > .12) * (1 - ramp(t, .6, .8)); p.move('knob', y=-.030 * (ramp(t, .09, .12) - ramp(t, .24, .30))); p.turn('head', rot((0, 0, 7 * k * np.sin(t * 80)))); p.size('head', 1 + .05 * k * np.sin(t * 95), 1, 1 + .05 * k * np.cos(t * 95)); p.rot('coffin', 0, 0, 0) if False else None


f.clip('do_ring', .8, fn=do_ring, events=dict(ring=.12, shock=.12, fire=.12))
BUP = B(D0, hip=(0, .0, -.05), hr=(-6, 0, 0), cr=(-20, 0, 0), dr=(16, 0, 0), l=V3(-.30, 1.56, -.10), r=V3(.30, 1.56, -.10), pl=(-1, .1, .4), pr=(1, .1, .4), wl=(0, 0, 120), wr=(0, 0, -120), a=F0 + (-.04, 0, .12), b=(F0 + (-.04, 0, -.14)) * FM, jaw=18, lid=(4, 4)); BDN = B(D0, hip=(0, -.20, .16), hr=(26, 0, 0), cr=(26, 0, 0), dr=(-26, 0, 0), l=V3(-.27, .48, .80), r=V3(.27, .48, .80), pl=(-1, .4, -.4), pr=(1, .4, -.4), wl=(-50, 0, 30), wr=(-50, 0, -30), a=F0 + (-.04, 0, .20), b=(F0 + (-.04, 0, -.16)) * FM, jaw=30, lid=(-8, -8))
f.clip('tell_bash', .6, fn=lambda p, t, u: out(p, B.seq(t, (0, idleq(0.)), (.14, B(D0, hip=(-.06, -.14, .04), hr=(6, 10, 0), l=V3(-.74, .80, .2), r=V3(-.32, .80, .34), pr=(.6, -.6, -.4))), (.40, BUP, 'back'), (.6, BUP)), key(t, (0, CI), (.14, CI + (0, .02, 0)), (.40, V3(0, 1.62, .10), 'back'), (.6, V3(0, 1.62, .10))) + V3(0, .012 * tremble(t, .42, .46, .6), 0), rot((-100 * ramp(t, .16, .40), 0, 0))))
f.clip('do_bash', .8, fn=lambda p, t, u: out(p, B.seq(t, (0, BUP), (.18, BDN, 'in'), (.40, BDN), (.8, idleq(0.))), key(t, (0, V3(0, 1.62, .10)), (.18, V3(0, .16, .62), 'in'), (.26, V3(0, .20, .60)), (.40, V3(0, .16, .62)), (.60, V3(-.40, .20, .40)), (.8, CI)), rot((key(t, (0, -100), (.18, 84, 'in'), (.26, 78), (.40, 84), (.62, 20), (.8, 0)), 0, 0)), -30 * bump(t, .18, .36)), events=dict(strike=.18))

# ---- the guest pulls him in: the coffin lies on its back, his head is inside, the legs are not
LIE = V3(0, .155, -.62); LR = rot((-90, 0, 0)) @ rot((0, 0, 180)); LR = rot((90, 180, 0)) if False else rot((-90, 0, 0)); LIE = V3(0, .15, .70)       # foot end toward the player, head end behind, lid up
NO = ['chest', 'head', 'armL', 'armR']


def stuckq(u, k=1.): a, b = TAU * 2 * u, TAU * (2 * u + .5); return B(D0, root=(0, 0, 0), hip=(0, -.40, -.16), hr=(180 - 12 * wave(u, 1), 0, 9 * wave(u, 2) * k), a=V3(-.15, .86 + .16 * np.cos(a) * k, .16 + .26 * np.sin(a) * k), b=V3(.15, .86 + .16 * np.cos(b) * k, .16 + .26 * np.sin(b) * k), ka=(0, .2, 1), kb=(0, .2, 1), ta=-60 + 30 * np.sin(a), tb=-60 + 30 * np.sin(b), ya=0, yb=0)


def hidden(p, q):
    """Whatever is inside the coffin must not look out of it."""
    p.size('chest', .30, .30, .30); [p.size(b, .01) for b in ('head', 'armL', 'armR')]


def stuck(p, t, u): out(p, stuckq(u), LIE, LR @ rot((0, 0, 1.5 * wave(u, 2))), -34 - 9 * wave(u, 2), seat=1.5 + .15 * wave(u, 2)); hidden(p, u)


f.clip('stuck', 1.2, loop=True, fn=stuck, floor='above')


def pulled(p, t, u):                                                                                                              # .25 the lid flies open, two hands; the box tips over with him; 1.2 the lid falls on his hips
    q = B.seq(t, (0, GQ), (.16, GQ), (.27, B(GQ, hip=(0, -.05, -.14), cr=(-14, 0, 0), dr=(-14, 0, 0), jaw=34, lid=(-18, -18), l=V3(-.62, 1.24, .20), r=V3(.62, 1.24, .20)), 'out'), (.42, B(GQ, hip=(0, -.05, -.10), cr=(-6, 0, 0), dr=(0, 0, 0), jaw=34, lid=(-18, -18), l=V3(-.66, 1.34, .24), r=V3(.66, 1.34, .24))), (.66, B(GQ, hip=(0, .0, .10), hr=(76, 0, 0), cr=(30, 0, 0), dr=(10, 0, 0), jaw=34, lid=(-18, -18), l=V3(-.40, .52, .60), r=V3(.40, .52, .60), a=F0 + (0, .34, -.52), b=(F0 + (0, .46, -.50)) * FM, ta=60, tb=60)), (.92, B(stuckq(0.), hr=(150, 0, 0))), (1.4, stuckq(0.)))
    k = ramp(t, .44, .90); R = rot((-90 * k, 0, 0)); at = lerp(G0, LIE, k) + V3(0, .26 * bump(t, .46, .94), 0); lid = -key(t, (0, 0), (.20, 0), (.30, 118, 'out'), (.95, 118), (1.12, 126), (1.2, 26, 'in'), (1.28, 40, 'out'), (1.4, 34)); g = ramp(t, .22, .34) * (1 - ramp(t, .86, 1.0)); out(p, q, at, R, lid, g, key(t, (0, 0), (1.18, 0), (1.27, 1.9, 'out'), (1.4, 1.5)))
    if g > .02:
        reach = ramp(t, .26, .44, 'back') if False else ramp(t, .26, .44); [(p.move('lod' + s, z=.10 + .20 * reach, y=.18 * reach), p.rot('lod' + s, 40 - 24 * reach + 34 * ramp(t, .46, .70), 0, sg * 10)) for s, sg in (('L', 1), ('R', -1))]
    h = ramp(t, .74, .95)
    if h > 0: [p.size(b, max(.01, 1 - h)) for b in ('head', 'armL', 'armR')]; p.size('chest', *(3 * [1 - .70 * h]))


f.clip('pulled', 1.4, fn=pulled, events=dict(open=.25, shut=1.2), floor='above')


def outq(p, t, u):
    q = B.seq(t, (0, stuckq(0.)), (.14, B(stuckq(0.), hip=(0, -.46, -.16))), (.40, B(D0, hip=(0, .50, -.10), hr=(60, 0, 0), cr=(10, 0, 0), l=V3(-.7, 1.7, 0), r=V3(.7, 1.7, 0), a=V3(-.2, .9, -.2), b=V3(.2, .9, -.2), jaw=30, lid=(-16, -16)), 'out'), (.60, B(D0, hip=(0, -.20, -.04), l=V3(-.6, 1.3, .1), r=V3(.6, 1.3, .1), jaw=20, cr=(10, 0, 0)), 'in'), (.9, idleq(0.)))
    out(p, q, key(t, (0, LIE), (.30, LIE), (.58, V3(-.46, .30, .30)), (.76, CI, 'in'), (.9, CI)), rot((key(t, (0, -90), (.30, -90), (.72, 6), (.82, -2), (.9, 0)), 0, 0)), -key(t, (0, 34), (.16, 110, 'out'), (.44, 110), (.62, 0, 'in'), (.9, 0)), seat=1.5 * (1 - ramp(t, .10, .30))); h = 1 - ramp(t, .12, .30)
    if h > 0: [p.size(b, max(.01, 1 - h)) for b in ('head', 'armL', 'armR')]; p.size('chest', *(3 * [1 - .70 * h]))


f.clip('out', .9, fn=outq, events=dict(land=.60), floor='above')


def spawn(p, t, u):                                                                                                               # the coffin falls out of the sky, the lid opens, he steps round it, all politeness
    y = key(t, (0, 2.6), (.30, 0, 'in'), (.36, .07, 'out'), (.42, 0, 'in')); g = ramp(t, .28, .52); q = B.seq(t, (0, B(D0, l=V3(-.50, 1.2, .1), hip=(0, -.06, 0))), (.55, B(D0, hip=(0, -.10, 0), hr=(0, 0, 0))), (.80, B(D0, hip=(0, -.05, -.03), hr=(18, 0, 0), cr=(22, 0, 0), dr=(6, 0, 0), r=V3(.10, 1.0, .34), pr=(1, -.3, 0), wr=(0, 0, -60), lid=(60, 60))), (1.15, idleq(0.))); o = V3(-.60, .0, .22) * (1 - g); q['root'] = tuple(o); out(p, q, CI + (0, y, 0) - o, rot((0, 0, 5 * np.sin(t * 60) * np.exp(-max(0, t - .3) * 9) * (t > .3))), -100 * bump(t, .26, .74))
    p.size('hips', max(.01, g))


f.clip('spawn', 1.15, fn=spawn, events=dict(land=.30), floor=None)
f.clip('hurt', .25, fn=lambda p, t, u: (lambda k: out(p, B.mix(idleq(0.), B(D0, hip=(.03, -.05, -.08), cr=(-14, 12, 0), dr=(-20, -8, 14), jaw=30, r=V3(.54, 1.16, .1), lid=(-14, -14)), k), R=rot((0, 0, 5 * k))))(hit(u)))
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (out(p, B(D0, hip=(.05 * wave(u, 1), -.10, .02), hr=(0, 0, 6 * wave(u, 1)), cr=(8, 0, 10 * wave(u, 1)), dr=(10 * wave(u, 1, .25), 0, 20 * wave(u, 1, .1)), jaw=18 + 6 * wave(u, 2), r=V3(.38, .78, .05 + .06 * wave(u, 1)), lid=(10, 16)), R=rot((0, 0, 3 * wave(u, 1)))), spin_eyes(p, u, 24, 2)))


def taunt(p, t, u):                                                                                                               # holds out the open hand; rubs finger and thumb: the tip, sir
    q = B.seq(t, (0, idleq(0.)), (.28, B(D0, hr=(12, 0, 0), cr=(14, 0, 0), dr=(-6, 0, 10), r=V3(.26, 1.02, .56), pr=(1, -.5, -.2), wr=(0, 90, -90), jaw=12, lid=(30, 0)), 'out'), (1.0, B(D0, hr=(12, 0, 0), cr=(14, 0, 0), dr=(-6, 0, -10), r=V3(.26, 1.06, .56), pr=(1, -.5, -.2), wr=(0, 90, -90), jaw=12, lid=(0, 30))), (1.3, idleq(0.))); out(p, q); k = ramp(t, .25, .35) * (1 - ramp(t, .95, 1.05)); p.move('handR', x=.02 * k * np.sin(t * 26), z=.02 * k * np.cos(t * 26)); [p.move('lid' + s, y=0) for s in 'LR']


f.clip('taunt', 1.3, fn=taunt)


def die(p, t, u):                                                                                                                 # stiff as a plank into his own luggage; the lid shuts; the bell comes down on top and rings once more
    k = ramp(t, .22, .52, 'in') if False else ramp(t, .22, .52) ** 1.6; BK = V3(0, .15, -.02); q = B.seq(t, (0, idleq(0.)), (.18, B(D0, hip=(0, .02, 0), l=V3(-.30, .90, .05), r=V3(.30, .90, .05), jaw=34, lid=(-16, -16))), (.5, B(D0, hip=(0, 0, 0), l=V3(-.22, .86, .10), r=V3(.22, .86, .10), pl=(-1, 0, -.2), pr=(1, 0, -.2), wl=(0, 0, 0), wr=(0, 0, 0), a=F0 + (.03, 0, 0), b=(F0 + (.03, 0, 0)) * FM)))
    q['rr'] = (-90 * k, 0, 0); q['root'] = (0, .13 * k, 0); at = key(t, (0, CI), (.24, V3(0, .13, -.02)), (1.3, V3(0, .13, -.02))); A0 = rot((-90 * ramp(t, .04, .26), 0, 0)); B.put(p, q); put(p, 'coffin', at, A0); lid = -key(t, (0, 0), (.10, 0), (.26, 125, 'out'), (.52, 125), (.64, 0, 'in'), (.70, 10), (.76, 0)); p.rot('lid', 0, lid, 0); [p.size('lod' + s, .01) for s in 'LR']
    s = 1 - ramp(t, .50, .60); [p.size(b, max(.01, s)) for b in ('hips',)] if s < 1 else None
    h = key(t, (.18, 0), (.44, 1.0, 'out'), (.86, 0, 'in'), (1.0, .16, 'out'), (1.12, 0, 'in'))
    if t > .18: H0 = V3(0, 1.38, 0); at_ = lerp(H0, V3(0, .335, -.85), ramp(t, .18, .86)) + V3(0, 1.0 * h - (0), 0); x = p.where('head'); put(p, 'head', at_, rot((720 * ramp(t, .18, .86) * -1, 0, 0)) @ rot((0, 0, 14 * np.sin(t * 50) * np.exp(-max(0, t - .86) * 7) * (t > .86)))); p.size('head', 1 / max(.01, s) if s < 1 else 1.)
    [p.rot('lid' + s_, 70 * ramp(t, 1.1, 1.25)) for s_ in 'LR']; p.move('knob', y=-.03 * bump(t, .84, 1.0))


f.clip('die', 1.35, fn=die, events=dict(shut=.64, land=.64, ring=.86), floor=None)
f.hit('lid', 'box', (.34, .32, .10), (HP - (C0 + (W * .98, .7, D_ / 2))) + (0, 0, .02), 'weak'); f.hit('seat', 'sphere', .16, (0, 0, -.02), 'weak'); f.hit('coffin', 'box', (.62, 1.36, .30), (0, .68, 0), 'armor'); f.hit('head', 'capsule', (.24, .44), (0, .17, .01)); f.hit('chest', 'box', (.44, .44, .34), (0, .12, .02)); f.hit('hips', 'box', (.40, .32, .36), (0, .04, .02)); f.hit('shinL', 'capsule', (.11, .62), (0, -.03, .03)); f.hit('shinR', 'capsule', (.11, .62), (0, -.03, .03)); f.hit('foreL', 'capsule', (.10, .46), (-.03, -.10, .02)); f.hit('foreR', 'capsule', (.10, .46), (.03, -.10, .02))
f.point('lid', 'lid', HP + (0, 0, .05), model=True); f.point('mouth', 'jaw', (0, 1.46, .22), model=True); f.point('knob', 'knob', (0, 1.77, 0), model=True)

manyhits()
if __name__ == '__main__': f.main()
