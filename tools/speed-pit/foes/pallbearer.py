"""PALLBEARER: a polar bear who took the word at its word. He carries the coffin on his shoulder like a bazooka and hates every minute of it. The green charge in the rear end is the thing to shoot."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f7 import *                                                                                                                 # noqa: F401,F403

f = Foe('pallbearer', 'PALLBEARER', 'He bears. It is a living.', floor=FLOOR, size=2.3, radius=.62, height=2.4, tex=1024, pen=.0072, accent='#e8323a', stats=dict(hp=320, speed=1.), stride=1.10, aim='head', aimLimit=(40, 22), outline=1.1, pitch=6)
B = Biped(f, (0, .86, 0), (0, 1.20, 0), (0, 1.60, .05), (0, 1.700, .14), (-.350, 1.440, 0), (-.520, 1.130, .0), (-.555, .800, .070), (-.175, .800, 0), (-.190, .455, .020), (-.195, .130, -.010))
GN = V3(.56, 1.84, .02); f.bone('gun', 'root', GN); f.bone('glid', 'gun', GN + (.24, .17, 0)); f.bone('charge', 'gun', GN + (0, 0, -.80)); f.bone('hat', 'head', (.02, 2.000, -.01)); f.bone('tailL', 'hips', (-.13, .90, -.30)); f.bone('tailR', 'hips', (.13, .90, -.30)); f.bone('tear', 'head', (-.150, 1.800, .215))
EY = V3(-.098, 1.858, .196)
for q, s in (('L', 1), ('R', -1)): f.bone('eye' + q, 'head', EY * (s, 1, 1)); f.bone('lid' + q, 'head', EY * (s, 1, 1))

# ---- the bear in his good coat
S = Sculpt(res=.0115, zone='coat', bone='chest'); S.add(ell((0, 1.300, .0), (.315, .270, .245))).add(cone((-.260, 1.440, -.01), (.260, 1.440, -.01), .135, .135), .08).add(ell((0, .980, .040), (.350, .275, .310)), .10, 'coat', 'hips').add(ell((0, 1.500, -.02), (.220, .150, .180)), .06, 'coat', 'chest')
S.add(ell((0, 1.23, .105), (.190, .300, .235)), .02, 'shirt', 'chest').groove(ell((0, 1.23, .105), (.190, .300, .235)), .012, .010) if False else S.add(ell((0, 1.24, .125), (.150, .310, .205)), .010, 'shirt', 'chest')
S.add(ell((0, .800, -.01), (.300, .130, .260)), .05, 'pants', 'hips').add(torus((0, 1.555, .020), .165, .052, (12, 0, 0)), .02, 'fur', 'chest'); f.sculpt('body', S, tris=1250, weights=Soft(.13))
S = Sculpt(res=.0105, zone='pants', bone='thighL'); A = B.an; S.add(cone(B.hi, B.kn, .165, .125)).add(cone(B.kn, A + (0, .09, 0), .125, .112), .02, 'pants', 'shinL').add(ell(A + (0, -.050, .075), (.120, .080, .170)), .012, 'fur', 'footL').cut(plane((0, 1, 0), .004), 0); [S.add(ball(A + (x, -.088, .215 - abs(x) * .3), .042), .010, 'fur', 'footL') for x in (-.068, 0, .068)]; f.sculpt('legL', S, tris=430, weights=Soft(.08)); f.mirror('legL')
S = Sculpt(res=.0105, zone='coat', bone='armL'); S.add(cone(B.sh, B.el, .128, .108)).add(cone(B.el, B.ha + (B.el - B.ha) * .16, .108, .100), .02, 'coat', 'foreL').add(cone(B.ha + (B.el - B.ha) * .30, B.ha + (B.el - B.ha) * .10, .118, .122), .006, 'cuff', 'foreL'); H = B.ha; d = (H - B.el) / np.linalg.norm(H - B.el)
S.add(ell(H + d * .060, (.080, .105, .098), (0, 0, -6)), .012, 'fur', 'handL'); [S.add(cone(H + d * .12 + (0, 0, z), H + d * .195 + (.02, 0, z * 1.2 + .01), .034, .028), .010, 'fur', 'handL') for z in (-.052, .002, .056)]; S.add(cone(H + d * .03 + (.02, 0, .06), H + d * .10 + (.05, 0, .125), .032, .026), .010, 'fur', 'handL'); f.sculpt('armL', S, tris=560, weights=Chain(['armL', 'foreL', 'handL'], tuple(H + d * .3), .5), contact=.4); f.mirror('armL')
f.add('tailL', sheet(lambda u, v: np.stack([-.020 - .24 * u * (1 - .45 * v ** 2), .96 - .60 * v, -.262 + .10 * u ** 2 - .10 * v ** 1.4 - .02 * np.sin(np.pi * u)], 1), 4, 5, .026, zones=('lining', 'coat')), 'coat', lambda V: (lambda h: dict(hips=1 - h, tailL=h))(ss(.92, .74, V[:, 1])), line=1., contact=.4); f.mirror('tailL')
f.add('lapelL', sheet(lambda u, v: np.stack([-(.060 + .12 * np.sin(np.pi * np.clip(v * .9 + .12, 0, 1)) * u + .075 * (1 - v)), 1.52 - .50 * v, .285 + .085 * np.sin(np.pi * np.clip(v * .8 + .15, 0, 1)) - .13 * u ** 1.5 + .012], 1), 3, 6, .024, zones=('lining', 'lining')), 'lining', lambda V: (lambda k: dict(chest=k, hips=1 - k))(ss(1.02, 1.16, V[:, 1])), line=.8, contact=.4); f.mirror('lapelL')
f.add('tie', merge(globe((0, 1.480, .300), (.034, .032, .026), 7, 5), plate([(-.024, 1.455), (.024, 1.455), (.052, 1.190), (0, 1.120), (-.052, 1.190)], .022, .006).warp(lambda V: V + np.stack([0 * V[:, 0], 0 * V[:, 0], .345 - .9 * (V[:, 1] - 1.24) ** 2], 1))), 'tie', 'chest', line=.8, contact=.4)
f.add('buttons', same([globe((0, y, z), (.026, .026, .014), 8, 5) for y, z in ((1.03, .352), (.93, .356))]), 'gold', 'hips', line=.7, contact=.4)

# ---- the saddest face in the business
S = Sculpt(res=.0092, zone='fur', bone='head'); S.add(ell((0, 1.820, .030), (.225, .200, .200))).add(ell((0, 1.690, .010), (.200, .130, .165)), .06).pair(ell((-.120, 1.760, .085), (.110, .090, .105)), .04).add(ell((0, 1.765, .235), (.108, .082, .130)), .035, 'muzzle').pair(ell((-.165, 1.985, -.010), (.072, .076, .038), (0, 0, 20)), .02).pair(ell((-.168, 1.982, .030), (.042, .046, .030), (0, 0, 20)), .008, 'inear', op=1)
S.cut(ell((0, 1.700, .270), (.066, .020, .085)), .008, 'mouth').add(ell((0, 1.662, .185), (.082, .048, .115)), .012, 'muzzle', 'jaw'); f.sculpt('skull', S, tris=900, weights=Soft(.016), dens=1.15)
f.add('nose', globe((0, 1.820, .352), (.055, .040, .036), 11, 7), 'nose', 'head', line=.8, contact=.4)
for q, s in (('L', 1), ('R', -1)): zeye(f, 'ball' + q, EY * (s, 1, 1), .050, 'eye' + q, (-4, s * -10, 0), .74, '#3a6ae0', .52, .58, lid='lidfur', lidopen=(20, 24)[q == 'R'], lidbone='lid' + q, tilt=s * -16, n=12, glow=.45, dens=1.4)
f.add('browL', pipe([(-.185, 1.905, .150), (-.120, 1.935, .185), (-.050, 1.975, .180)], [.012, .024, .016], 6, 6), 'browz', 'head', line=.6, contact=.3); f.mirror('browL')
f.add('tear', merge(globe((-.150, 1.770, .222), (.026, .030, .022), 8, 6), horn((-.150, 1.785, .222), (-.150, 1.835, .215), .018, n=6, rows=3)), 'tear', 'tear', line=.5, contact=0)
HAT = turned([(0, 1.985), (.115, 1.985), (.200, 1.998), (.204, 2.014), (.112, 2.016), (.106, 2.09), (.118, 2.25), (.126, 2.275), (.118, 2.285), (0, 2.280)], 16, zones=['hat', 'hat', 'hat', 'hat', 'band', 'hat', 'hat', 'hat', 'hat']).at((0, -1.985, 0)).at((.025, 1.990, -.020), (-6, 0, -12)); f.add('hat', HAT, 'hat', 'hat', line=1., contact=.6)
f.add('ribbon', sheet(lambda u, v: np.stack([-.060 + .12 * u + .02 * np.sin(v * 5), 2.03 - .46 * v, -.135 - .07 * v - .03 * np.sin(v * 6)], 1), 2, 6, .012), 'band', 'hat', line=.7, contact=.3)

# ---- the coffin: open in front, and a green problem at the back
M = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]]); L_ = 1.70; w_, h_ = .245, .165
def place(m): return m.at(R=M).at(GN + (0, 0, L_ / 2))                                                                            # noqa: E302
f.add('box', place(tray(coffin(w_, L_), -h_, h_, .028, .028)), 'wood', 'gun', line=1., contact=.4)                                # noqa: E305
f.add('glid', place(plate(coffin(w_, L_, .012), .036, .010, at=(0, 0, h_ + .020))), 'wood', 'glid', line=1., contact=.4); f.add('cross', place(merge(plate(heart(.120, (0, 1.12), n=2), .030, .010, at=(0, 0, h_ + .045)), *[plate([(-.10 - y * .055, y), (.10 + y * .055, y), (.105 + y * .055, y + .05), (-.105 - y * .055, y + .05)], .026, .006, at=(0, 0, h_ + .040)) for y in (.22, .62)])), 'gold', 'glid', line=.8, contact=0)
f.add('muzzle', turned([(0, .78), (.128, .78), (.140, .84), (.170, .92), (.245, 1.00), (.262, 1.015), (.250, 1.030), (.215, 1.005), (.140, .93), (.105, .84), (0, .82)], 18, zones=['gold'] * 6 + ['maw'] * 4, edge=60).at(R=rot((90, 0, 0))).at(GN), 'gold', 'gun', line=1., contact=.4)
f.add('charge', merge(globe((0, 0, -.88), (.150, .150, .165), 14, 9).at(GN), ring((0, 0, -.93), .148, .022, 16, 6, (90, 0, 0)).at(GN)), 'charge', 'charge', line=.8, contact=0, dens=1.2); f.add('fins', merge(*[plate([(.11, -.92), (.24, -1.10), (.24, -.96), (.15, -.80)], .026, .006).at(R=np.array([[1., 0, 0], [0, 0, 1], [0, 1, 0]]).T if False else rot((90, 0, 0)) @ np.diag([1., 1., 1.])).at((0, 0, 0), (0, 0, a)) for a in (45, 135, 225, 315)]).at(scale=(1, 1, 1)), 'gold', 'charge') if False else None
f.add('grips', merge(pipe([GN + (0, -h_, .10), GN + (0, -h_ - .115, .06)], [.026, .030], 7, 2, cap='flat'), pipe([GN + (-.12, -h_, .44), GN + (-.26, -h_ - .10, .46), GN + (-.42, -.42, .50)], [.030, .026, .034], 7, 5, cap='flat')), 'gold', 'gun', line=.7, contact=.4)
f.add('handles', merge(*[pipe([GN + (s * .19, .0, z), GN + (s * .265, .0, z), GN + (s * .265, .0, z + .2), GN + (s * .19, .0, z + .2)], .017, 6, 7) for s in (-1, 1) for z in (-.38, .20)]), 'gold', 'gun', line=.7, contact=.4)

# ---- colors
N0 = dict(grime=0, scuff=0)
f.coat('fur', '#e4f4ff', shade='#6a8ae0', hi='#ffffff', dots=.9, solid=.4, grime=.1, scuff=0); f.coat('muzzle', '#fff6e8', shade='#a898d8', hi='#ffffff', **N0); f.coat('inear', '#ff9ac0', shade='#a04a98', light=0, **N0); f.coat('nose', '#2a1a4c', shade='#120828', hi='#a090e0', shine=.8, **N0); f.coat('lidfur', '#a8c8ff', shade='#5a6ad0', **N0); f.coat('browz', '#5a6ad0', shade='#2a2a8a', **N0); f.coat('mouth', '#5a1040', shade='#2c0620', light=0, **N0); f.coat('tear', '#7af0ff', shade='#2a9af0', hi='#ffffff', shine=.8, glow=.7, ao=0, **N0)
f.coat('coat', '#0fb0a4', shade='#0a3f74', hi='#a8ffe8', dots=.9, grime=.15, scuff=0); f.coat('cuff', '#ff4a9a', shade='#8a1470', hi='#ffc8e4', **N0); f.coat('lining', '#ff4a9a', shade='#8a1470', hi='#ffc8e4', dots=.8, **N0); f.coat('shirt', '#fff6e8', shade='#a898d8', hi='#ffffff', **N0); f.coat('pants', '#3a3ab8', shade='#161660', hi='#a8a8ff', dots=.8, grime=.2, scuff=0); f.coat('tie', '#2a1a4c', shade='#120828', hi='#a090e0', shine=.3, **N0)
f.coat('gold', '#ffb02a', shade='#b04a1c', hi='#fff2b0', shine=.55, **N0); f.coat('hat', '#2f2a9c', shade='#120e50', hi='#a8a0ff', shine=.15, **N0); f.coat('band', '#ff4a9a', shade='#8a1470', **N0); f.coat('wood', '#ee2f3a', shade='#6a0c3c', hi='#ffb8a8', shine=.35, scuff=.3, grime=.1); f.coat('rim', '#ff8a7a', shade='#a02040', **N0); f.coat('lining2', '#5a1040', **N0) if False else None; f.coat('maw', '#3a0a30', shade='#1c041a', light=0, **N0); green(f, 'charge', glow=.95)


@f.under
def pattern(t):
    x, y, z = t.P.T; w = t.at('wood'); t.fill(w * t.bands(x + .020 * np.sin(z * 8) + t.noise(4, 2, 2) * .05, .070, .17), '#b81436'); p = t.at('pants'); t.fill(p * t.bands(np.arctan2(np.abs(x) - .18, z) * .12, .050, .16), '#6a6af0')
    c = t.at('charge'); t.fill(c * t.edge(np.abs(np.mod(np.arctan2(x - GN[0], y - GN[1]) / TAU * 8, 1) - .5) * .10 - .012) * (z < GN[2] - .80), '#e8ffb0'); k = t.at('skull') * t.at('fur'); t.fill(k * ss(.075, .03, np.linalg.norm((np.abs(x) - .150, y - 1.760, z - .165), axis=0)) * .7, '#ffa8c8')


@f.over
def drawings(t):
    [t.stitch([V3(s * .30, y, .10) for y in (1.36, 1.22, 1.08)], on='body', color='#c8fff0') for s in ()]; patch(t, 'body', (-.215, 1.02, .28), (-.6, 0, 1), .19, '#ff9a3a', deg=10); patch(t, 'legL', B.kn + (-.02, .02, .115), (-.1, 0, 1), .16, '#0fb0a4', deg=-8)
    t.stroke([V3(0, 1.785, .37), V3(0, 1.735, .372), V3(-.030, 1.715, .36)], .0055, '#5a3a8a', on='skull', face=(0, 0, 1)); t.decal((-.165, 1.29, .30), (-.5, 0, 1), .075, lambda cv: [cv.put(cv.mask(ellipse((np.cos(a) * 12, np.sin(a) * 12), 9)), '#fff6e8') for a in np.arange(5) / 5 * TAU] + [cv.put(cv.mask(ellipse((0, 0), 7)), '#ffb02a')], on='lapelL', depth=.12)


# ================================================================================================ moves
F0 = V3(-.215, .130, .0); FM = V3(-1, 1, 1); SW = [(['tailL'], 2.2, .25), (['tailR'], 2.2, .25), ('hat', 3.6, .3, .4)]
D0 = B(hip=(0, -.03, 0), hr=(0, 0, 0), cr=(4, 0, -4), dr=(6, 0, -6), jaw=2., l=V3(.13, 1.38, .50), pl=(-1, -.9, .1), wl=(-30, 0, 40), r=V3(.53, 1.62, .13), pr=(.5, -1, -.4), wr=(-60, 0, -10), a=F0, b=F0 * FM, ya=-16, yb=16, lid=(20, 24)); GR = GN + (0, 0, 0)


def out(p, q, at=GN, gr=(-3, 0, 0), lid=0., ch=1., cz=0., cy=0.):
    """Pose, then the coffin (its middle, in the frame of root), the lid (degrees), the charge (size, how far forward and up it sits)."""
    B.put(p, q); A = p.world()[0][0]; put(p, 'gun', p.where('root', V3(*at)), A @ rot(gr)); p.rot('glid', 0, 0, -lid); p.size('charge', max(.01, ch)); p.move('charge', 0, cy, cz); return p


def drip(p, u, k=1.): v = u % 1.; p.move('tear', y=-.20 * v * v); p.size('tear', max(.01, k * min(1, v * 5) * (1 - ramp(v, .85, 1.))))


def idleq(u): s = wave(u, 1); return B(D0, hip=(.02 * s, -.03 - .010 * wave(u, 1, .25), 0), hr=(0, 0, 1.5 * s), cr=(4 + 2 * wave(u, 1, .25), 0, -4 - s), dr=(8 + 5 * bump(u, .35, .75), -10 * bump(u, .3, .8), -6), jaw=2 + 10 * bump(u, .40, .60), lid=(20 + 50 * bump(u, .10, .16), 24 + 50 * bump(u, .10, .16)))
def gy(u): return GN + (0, -.012 * wave(u, 1, .25), 0)                                                                            # noqa: E302


f.clip('idle', 2.8, loop=True, fn=lambda p, t, u: (out(p, idleq(u), gy(u)), drip(p, u + .5)), follow=SW)


def move(p, t, u):
    s = -np.cos(TAU * (u - .07)); d = abs(np.sin(TAU * (u - .07))); q = B(D0, hip=(.05 * s, -.075 + .055 * d, 0), hr=(3, 7 * s, 5 * s), cr=(7, -6 * s, -6 * s), dr=(6 + 5 * d, 2 * s, -4 - 3 * s), l=D0['l'] + (.02 * s, .03 * d - .02, 0), r=D0['r'] + (.02 * s, .03 * d - .02, 0), jaw=4 * d, **B.walk(u, 1.10, .13, .60, 20, .0)); out(p, q, GN + (.02 * s, -.035 + .045 * d, 0), (-3 + 3 * s, 2 * s, 2 * s)); drip(p, u * 1.)


f.clip('move', 1.2, loop=True, fn=move, events=[(0., 'step'), (.6, 'step')], follow=SW)
AIM = B(D0, hip=(-.02, -.10, -.03), hr=(4, 10, 0), cr=(10, 0, 6), dr=(-6, -4, 14), l=V3(.13, 1.25, .52), r=V3(.53, 1.48, .12), a=F0 + (-.05, 0, .16), b=(F0 + (-.05, 0, -.16)) * FM, jaw=0, lid=(4, 74)); GA = GN + (0, -.13, .02)
f.clip('tell_shoot', .8, fn=lambda p, t, u: out(p, B.seq(t, (0, idleq(0.)), (.20, B(D0, hip=(0, .02, -.10), hr=(-6, -10, 0), cr=(-14, -8, 0), dr=(-14, 0, -14), b=(F0 + (0, .26, .34)) * FM, tb=-18, l=V3(.13, 1.66, .42), r=V3(.53, 1.62, .02), jaw=20, lid=(-6, -6))), (.44, AIM, 'back'), (.8, AIM)), key(t, (0, gy(0.)), (.20, GN + (0, .16, -.16)), (.44, GA, 'back'), (.8, GA)) + V3(.006, .006, 0) * tremble(t, .44, .5, .8), (key(t, (0, -3), (.20, -34), (.44, 3, 'back'), (.8, 2)), 0, 0), ch=1 + .35 * ramp(t, .35, .8) + .06 * tremble(t, .44, .5, .8)), follow=SW)


def do_shoot(p, t, u):
    KB_ = B(AIM, hip=(0, -.12, -.16), hr=(-8, 10, 0), cr=(-12, 0, 0), dr=(-14, 0, 6), jaw=26, lid=(-10, -10)); q = B.seq(t, (0, AIM), (.08, AIM), (.18, KB_, 'out'), (.34, B(KB_, cr=(-4, 0, 0))), (.7, idleq(0.))); r = bump(t, .08, .46); out(p, q, key(t, (0, GA), (.08, GA + (0, 0, -.02)), (.16, GA + (0, .08, -.30), 'out'), (.40, GA + (0, .04, -.10)), (.7, gy(0.))), (2 - 20 * r, 0, 0), ch=1.35 * (1 - ramp(t, .06, .10)), cz=1.5 * ramp(t, .04, .10) * (t < .12))
    if t > .1: p.size('charge', .01)


f.clip('do_shoot', .7, fn=do_shoot, events=dict(fire=.10), follow=SW)
# ---- loading: down on one knee, coffin across the other, lid open, the green thing in plain sight
KN = B(D0, hip=(0, -.36, -.06), hr=(6, 0, 0), cr=(12, 0, 0), dr=(14, 0, 0), a=F0 + (-.06, 0, .34), b=(F0 + (0, .02, -.40)) * FM, tb=40, l=V3(-.36, .78, .62), pl=(-1, .1, -.4), wl=(-30, 0, 20), r=V3(.22, 1.18, .54), pr=(1, -.1, -.2), wr=(-40, 0, -40), jaw=4, lid=(26, 30)); GK = V3(.10, .62, .66)


def loadq(p, u, k=1.):                                                                                                            # shoves the charge in, twice; it does not want to
    v = (u * 2) % 1.; s = bump(v, .15, .60); w = np.exp(-v * 5) * np.sin(v * 40); out(p, B(KN, r=V3(.22, 1.12 - .16 * s, .56), cr=(12 + 6 * s, 0, 0), dr=(14 + 6 * s, 0, 5 * wave(u, 1)), jaw=4 + 8 * s), GK + (0, .01 * w, 0), (0, 90, 0), 100 + 4 * w, 1.15 + .10 * wave(u, 4), .62, .20 - .13 * s)


f.clip('load', 1.6, loop=True, fn=lambda p, t, u: (loadq(p, u), drip(p, u)), follow=SW)
SIT = B(D0, hip=(0, -.66, -.06), hr=(-8, 0, 0), cr=(18, 0, 0), dr=(16, 0, 0), a=V3(-.30, .20, .66), b=V3(.30, .20, .66), ta=-56, tb=-56, ka=(-.5, 1, .3), kb=(.5, 1, .3), l=V3(-.13, .78, .42), r=V3(.13, .78, .42), pl=(-1, -.2, -.2), pr=(1, -.2, -.2), wl=(-30, 0, 60), wr=(-30, 0, -60), jaw=4, lid=(30, 34)); GS = V3(.86, .175, .10)


def misfire(p, t, u):                                                                                                             # the wrong end goes off: the coffin leaves backward and takes the bear along for a while
    q = B.seq(t, (0, B(KN)), (.18, B(KN, dr=(26, 0, 0), lid=(-16, -16), jaw=20)), (.32, B(SIT, root=(0, .42, -.20), rr=(-34, 0, 0), l=V3(-.80, 1.7, .1), r=V3(.80, 1.7, .1), pl=(-1, -.3, 0), pr=(1, -.3, 0), jaw=40, lid=(-20, -20), dr=(-20, 0, 0), a=V3(-.34, .50, .74), b=V3(.34, .60, .74)), 'out'), (.62, B(SIT, hip=(0, -.72, -.06), jaw=30, lid=(40, 40), cr=(28, 0, 0)), 'in'), (.80, B(SIT, hip=(0, -.63, -.06), cr=(6, 0, 0), dr=(-4, 0, 0), jaw=20, lid=(-10, -10)), 'out'), (1.05, B(SIT, dr=(-4, 0, 0), lid=(-10, -10))), (1.4, SIT))
    at = key(t, (0, GK), (.18, GK), (.40, V3(.55, 1.75, .20), 'out'), (.72, GS, 'in'), (.80, GS + (0, .10, 0), 'out'), (.90, GS, 'in'), (1.4, GS)); a = 90 - 90 * ramp(t, .20, .72); b = 360 * ramp(t, .20, .72); out(p, q, at, (b, a, 0), 100 * (1 - ramp(t, .5, .74)) + 20 * bump(t, .74, .92), key(t, (0, 1.15), (.16, 1.9, 'in'), (.21, 2.6), (.26, 0)), .62, .10); drip(p, max(0, t - .9), ramp(t, .95, 1.1)) if t > .9 else p.size('tear', .01)


f.clip('misfire', 1.4, fn=misfire, events=dict(burst=.20, land=.62), follow=SW, floor='above')
f.clip('sit', 1.6, loop=True, fn=lambda p, t, u: (out(p, B(SIT, hip=(0, -.66 + .012 * wave(u, 2), -.06), cr=(18 + 4 * wave(u, 1), 0, 0), dr=(16 + 7 * wave(u, 1, .1), 12 * wave(u, 1), 0), jaw=4 + 12 * bump(u, .5, .9), lid=(30 + 24 * bump(u, .1, .5), 34 + 24 * bump(u, .1, .5))), GS, (0, 0, 0), 0, .01), drip(p, u)), follow=SW, floor='above')
RD = B(SIT, root=(0, 0, 0), hip=(0, -.64, 0), hr=(0, 0, 0), cr=(6, 0, 0), dr=(0, 0, 8), l=V3(.13, .62, .50), r=V3(.53, .86, .11), pl=(-1, -.5, .2), pr=(.6, -1, -.4), wl=(-30, 0, 40), wr=(-60, 0, -10), lid=(8, 50), jaw=2); GRD = GN + (0, -.77, 0)
f.clip('ride', 1.0, loop=True, fn=lambda p, t, u: out(p, B(RD, hip=(.03 * wave(u, 1), -.64 + .016 * wave(u, 2), 0), hr=(0, 0, 4 * wave(u, 1)), cr=(6 + 2 * wave(u, 2), 0, -5 * wave(u, 1)), dr=(2 * wave(u, 2), 0, 8 + 3 * wave(u, 1)), jaw=4 + 6 * abs(wave(u, 1))), GRD + (.02 * wave(u, 1), .016 * wave(u, 2), 0), (-2 + 2 * wave(u, 2), 0, 2 * wave(u, 1))), follow=SW, floor='above')


def spawn(p, t, u):                                                                                                               # marches in from above under his coffin as if it were an umbrella; the ground says so
    y = key(t, (0, 3.2), (.42, 0, 'in'), (.50, 0)); up = B(D0, l=V3(-.18, 2.10, .10), r=V3(.24, 2.10, .10), pl=(-1, 0, .3), pr=(1, 0, .3), wl=(0, 0, 100), wr=(0, 0, -100), lid=(-10, -10), dr=(-16, 0, 0), jaw=14); sq = B(up, hip=(0, -.36, 0), cr=(14, 0, 0), dr=(8, 0, 0), l=V3(-.18, 1.72, .14), r=V3(.24, 1.72, .14), jaw=26, lid=(50, 50)); q = B.seq(t, (0, up), (.42, up), (.52, sq, 'out'), (.66, sq), (1.15, idleq(0.))); q['root'] = (0, y, 0)
    at = key(t, (0, V3(.03, 2.42, .10)), (.42, V3(.03, 2.42, .10)), (.53, V3(.03, 2.04, .14), 'out'), (.66, V3(.03, 2.04, .14)), (.86, V3(.36, 2.12, .08)), (1.15, gy(0.))); out(p, q, at, (key(t, (0, 0), (.66, 0), (1.15, -3)), 90 * (1 - ramp(t, .66, 1.05)), 0)); p.size('tear', .01) if t < 1.0 else drip(p, .5)


f.clip('spawn', 1.15, fn=spawn, events=dict(land=.42), follow=SW, floor=None)
f.clip('hurt', .25, fn=lambda p, t, u: (lambda k: (out(p, B.mix(idleq(0.), B(D0, hip=(-.03, -.06, -.08), hr=(-4, 0, -4), cr=(-8, 8, 4), dr=(-20, 10, 12), jaw=34, lid=(-16, -16)), k), gy(0.) + (0, .03 * k, -.06 * k), (-3 - 7 * k, 0, 3 * k)), drip(p, .5)))(hit(u)), follow=SW)
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (out(p, B(D0, hip=(.07 * wave(u, 1), -.10, .02), hr=(4, 0, 6 * wave(u, 1)), cr=(8 + 5 * wave(u, 1, .25), 0, -6 + 6 * wave(u, 1)), dr=(12 * wave(u, 1, .25), 0, 18 * wave(u, 1, .1)), jaw=16, lid=(14, 20)), GN + (.05 * wave(u, 1), -.08, .02), (-3 + 7 * wave(u, 1, .2), 5 * wave(u, 1), 6 * wave(u, 1)), 6 + 6 * wave(u, 2)), spin_eyes(p, u, 20, 2), p.size('tear', .01)), follow=SW)


def taunt(p, t, u):                                                                                                               # takes the hat off to the dear departed (you), one paw on the heart
    a = B(D0, l=V3(-.34, 2.16, .10), pl=(-1, 0, 0), wl=(0, 0, 130), dr=(0, 0, -10)); b_ = B(D0, l=V3(-.10, 1.34, .42), pl=(-1, -.2, 0), wl=(-60, 0, 90), hr=(8, 0, 0), cr=(12, 0, -2), dr=(24, 0, -8), lid=(64, 64), jaw=6); q = B.seq(t, (0, idleq(0.)), (.26, a, 'out'), (.60, b_), (.98, b_), (1.22, a), (1.45, idleq(0.))); out(p, q, gy(0.) + (0, -.03 * bump(t, .3, 1.2), 0), (-3 + 8 * bump(t, .3, 1.2), 0, 0)); drip(p, u * 2 + .5); k = ramp(t, .22, .30) * (1 - ramp(t, 1.18, 1.26))
    if k > 0: at = p.where('handL') + p.world()[0][p.sk.i('handL')] @ V3(-.02, -.16, .02); h0 = p.where('hat'); R = p.world()[0][p.sk.i('hat')]; put(p, 'hat', lerp(h0, at, k), R)


f.clip('taunt', 1.45, fn=taunt, follow=SW[:2])


def die(p, t, u):                                                                                                                 # the coffin gets its bear at last: it tips up behind him, he sits into it backward, the lid does the rest; the hat stays outside
    k = ramp(t, .30, .62) ** 1.5; CO = V3(0, .185, -.10); q = B.seq(t, (0, idleq(0.)), (.16, B(D0, hip=(0, -.02, .02), cr=(-10, 0, 0), dr=(-18, 0, 0), l=V3(-.60, 1.75, .1), r=V3(.60, 1.75, .1), pl=(-1, -.3, 0), pr=(1, -.3, 0), jaw=34, lid=(-16, -16))), (.36, B(D0, l=V3(-.16, 1.30, .36), r=V3(.16, 1.30, .36), pl=(-1, -.3, 0), pr=(1, -.3, 0), wl=(-50, 0, 80), wr=(-50, 0, -80), dr=(0, 0, 0), cr=(0, 0, 0), lid=(70, 70), jaw=2)), (1.3, B(D0, l=V3(-.16, 1.30, .36), r=V3(.16, 1.30, .36), pl=(-1, -.3, 0), pr=(1, -.3, 0), wl=(-50, 0, 80), wr=(-50, 0, -80), dr=(0, 0, 0), cr=(0, 0, 0), lid=(70, 70), jaw=2))); q['rr'] = (-90 * k, 0, 0); q['root'] = (0, .20 * k, .60 * k)
    gx = key(t, (0, gy(0.)), (.14, GN + (0, .22, -.2), 'out'), (.32, CO, 'in'), (1.3, CO)); B.put(p, q); put(p, 'gun', gx, rot((key(t, (0, -3), (.32, 0)), 0, 0))); p.rot('glid', 0, 0, -key(t, (0, 0), (.10, 0), (.32, 140, 'out'), (.66, 140), (.80, 0, 'in'), (.86, 10, 'out'), (.92, 0, 'in'))); p.size('charge', max(.01, 1 - ramp(t, .1, .2))); p.size('tear', .01); s = 1 - .60 * ramp(t, .40, .66); p.size('hips', s, s, s) if s < 1 else None
    if t > .74: p.size('hips', .01)
    if t > .30:
        h = V3(0, lerp(2.0, .385, ramp(t, .30, .98) ** 1.6) + .5 * bump(t, .30, .98), lerp(-.02, -.40, ramp(t, .30, .98))); c = float(np.exp(p.sk and 0)) ; sc = .01 if t > .74 else s; put(p, 'hat', h, rot((-360 * ramp(t, .30, .98), 0, 8 * np.sin(t * 40) * np.exp(-max(0, t - .98) * 9) * (t > .98)))); p.size('hat', 1 / sc)


f.clip('die', 1.35, fn=die, events=dict(shut=.80, land=.98), follow=SW[:2], floor=None)
f.hit('charge', 'sphere', .20, (0, 0, -.08), 'weak'); f.hit('head', 'capsule', (.24, .62), (0, .24, .06)); f.hit('chest', 'box', (.66, .50, .56), (0, .10, .02)); f.hit('hips', 'box', (.72, .50, .66), (0, .06, .02)); f.hit('shinL', 'capsule', (.15, .60), (0, -.08, .02)); f.hit('shinR', 'capsule', (.15, .60), (0, -.08, .02)); f.hit('gun', 'box', (.50, .36, 1.75), (0, 0, .02), 'armor')
f.point('muzzle', 'gun', GN + (0, 0, 1.03), model=True); f.point('charge', 'charge', GN + (0, 0, -.92), model=True); f.point('mouth', 'jaw', (0, 1.70, .33), model=True)

if __name__ == '__main__': f.main()
