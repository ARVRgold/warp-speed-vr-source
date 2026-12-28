"""The five knights of the round table (lane F8): one armor, one skeleton, the clips they share. Each knight_x.py brings his helmet, his colors and his trick. Not a foe."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8 import *                                                                                                                 # noqa: F401,F403

HIP, KN, AN = .83, .47, .115
SH, EL, WR = V3(-.285, 1.300, .0), V3(-.395, 1.085, -.02), V3(-.385, .960, .175); HD, HS = (-18, 0, 4), .205


def knight(id, title, card, accent, W=1., arms=1., legsz=1., crest=(0, 1.86, -.04), bones=(), gl='glove', head_at=(0, 1.40, .01), pauld=True, limbs='mail', thin=1., **kw):
    """Skeleton, trunk and limbs. W = how wide the trunk is; arms, legsz = how thick; thin = the limbs under the plates."""
    f = Foe(id, title, card, floor=FLOOR, size=1.8, radius=.42, height=1.9, tex=1024, pen=.0076, accent=accent, stats=dict(hp=220, speed=kw.pop('speed', 1.6)), stride=kw.pop('stride', 1.10), aim='head', aimLimit=(45, 25), outline=1.1, pitch=6)
    w = f.w = 1 + (W - 1) * .8; f.W = W; X = V3(w, 1, 1); f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .90, 0)); f.bone('chest', 'hips', (0, 1.05, 0)); f.bone('head', 'chest', head_at); f.bone('jaw', 'head', kw.pop('jaw_at', (0, 1.52, .06))); f.bone('crest', 'head', crest)
    f.SH, f.EL, f.WR = SH * X + V3(0, .03 * (W - 1), 0), EL * X, WR * X
    for s, q in ((-1, 'L'), (1, 'R')): m = V3(-s, 1, 1); f.bone('arm' + q, 'chest', f.SH * m); f.bone('fore' + q, 'arm' + q, f.EL * m); f.bone('hand' + q, 'fore' + q, f.WR * m); f.bone('leg' + q, 'hips', (s * .115 * w, HIP, 0)); f.bone('shin' + q, 'leg' + q, (s * .125 * w, KN, .030)); f.bone('foot' + q, 'shin' + q, (s * .130 * w, AN, -.01))
    for b in bones: f.bone(*b)
    k = kw.pop('belly', .035); f.add('torso', turned([(0, .885), (.150, .885), (.196, .955), (.235, 1.060), (.245, 1.150), (.226, 1.255), (.170, 1.340), (.105, 1.372), (0, 1.375)], 18, zones=['mail'] + ['steel'] * 6 + ['mail']).warp(lambda P: P * (W, 1, .86 * (1 + (W - 1) * .7)) + np.stack([0 * P[:, 0], 0 * P[:, 0], k * np.exp(-((P[:, 1] - 1.10) / .13) ** 2) * (P[:, 2] > 0)], 1)), 'steel', 'chest', line=1., contact=.5)
    f.add('belt', ring((0, .945, .008), .186, .026, 14, 5).at(scale=(W, 1, 1 + (W - 1) * .7)), 'strap', 'hips', line=.8, contact=.5)
    f.add('hipmail', turned([(0, .800), (.150, .790), (.182, .86), (.180, .945), (0, .95)], 12).at(scale=(W, 1, .90 * (1 + (W - 1) * .7))), 'mail', 'hips', line=.8, contact=.5)
    f.add('tassL', merge(*[sheet(lambda u, v, a=a: np.stack([np.sin(np.radians(a + (u - .5) * 70)) * (.198 + .055 * v) * W, .935 - .205 * v - .02 * np.cos((u - .5) * 3.1) * v, np.cos(np.radians(a + (u - .5) * 70)) * (.186 + .055 * v) * (1 + (W - 1) * .7)], 1), 3, 1, .020) for a in (-40, -132)]), 'plate', lambda V: (lambda q: dict(hips=1 - .5 * q, legL=.5 * q))(ss(.90, .74, V[:, 1])), line=.9, contact=.5); f.mirror('tassL')
    if pauld: f.add('pauldL', merge(cupola(.128 * (1 + (W - 1) * .5), 0, 96, 11, 4, .016).at((0, 0, 0), (-90, 0, 0)).at(tuple(f.SH + (-.007, 0, 0)), (0, 0, 24)), ring(tuple(f.SH + (-.017, 0, 0)), .118 * (1 + (W - 1) * .5), .017, 11, 4, (0, 0, 24))), 'plate', lambda V: dict(chest=.55 + 0 * V[:, 0], armL=.45 + 0 * V[:, 0]), line=.9, contact=.5); f.mirror('pauldL')
    a = thin * arms; f.add('armL', pipe([f.SH + (.05, 0, 0), f.SH, f.EL, f.WR], [.060 * a, .062 * a, .052 * a, .050 * a], 7, 8), limbs, Chain(['armL', 'foreL'], tuple(f.WR), .6), line=.8, contact=.6); f.mirror('armL')
    f.add('vambL', turned([(.052 * arms, -.02), (.064 * arms, -.02), (.082 * arms, .135), (.066 * arms, .140)], 10, at=tuple(f.EL + (f.WR - f.EL) * .32), R=look(f.WR - f.EL)), 'steel', 'foreL', line=.8, contact=.5); f.mirror('vambL')
    G = Sculpt(res=.0100, zone=gl, bone='handL'); mitt(G, f.WR, HD, HS * (1 + (arms - 1) * .8), 'handL', gl, curl=kw.pop('curl', .85)); f.sculpt('handL', G, tris=kw.pop('hand', 260), weights='handL', dens=1.1); f.mirror('handL')
    L = legsz * thin; Z = lambda x, y, z: V3(-x * w, y, z); f.add('thighL', pipe([Z(.110, .90, 0), Z(.115, HIP, 0), Z(.125, KN, .030), Z(.130, AN, -.01)], [.086 * L, .092 * L, .070 * L, .058 * L], 7, 8), limbs, Chain(['legL', 'shinL'], tuple(Z(.130, AN, -.01)), .7), line=.8, contact=.6); f.mirror('thighL')
    f.add('kneeL', globe(tuple(Z(.125, KN, .046)), (.076 * legsz, .080, .068 * legsz), 8, 6), 'plate', 'shinL', line=.8, contact=.4); f.mirror('kneeL'); f.add('greaveL', turned([(.066 * legsz, 0), (.086 * legsz, .010), (.098 * legsz, .16), (.086 * legsz, .285), (.072 * legsz, .290)], 10, at=tuple(Z(.130, .125, -.002))), 'steel', 'shinL', line=.8, contact=.5); f.mirror('greaveL')
    f.add('shoeL', pipe([Z(.130, .075, -.085), Z(.130, .078, -.02), Z(.136, .066, .075), Z(.142, .056, .155), Z(.146, .046, .215)], [.044 * legsz, .072 * legsz, .070 * legsz, .060 * legsz, .030], 8, 7, flat=[1, 1, 1.1, 1.2, 1.2]).warp(lambda P: P + np.stack([0 * P[:, 0], np.maximum(0, .004 - P[:, 1]), 0 * P[:, 0]], 1)), 'plate', 'footL', line=.9, contact=.5); f.mirror('shoeL')
    f.HOLE = mitt_hole(f.WR, HD, HS * (1 + (arms - 1) * .8)); return f


def paint(f, steel, plate, mail, strap, glove=None, shine=.3):
    """Every coat as (color, shade, light)."""
    for z, c, kw in (('steel', steel, dict(shine=shine, dots=.8, scuff=.12, grime=0)), ('plate', plate, dict(shine=shine * .8, dots=.7, scuff=.08, grime=0)), ('mail', mail, N0), ('strap', strap, N0), ('glove', glove or plate, dict(shine=.1, **N0))): f.coat(z, c[0], shade=c[1], hi=c[2], **kw)
    f.coat('maw', '#2a1050', shade='#14062a', light=0, **N0); hotrune(f, 'rune')


def rings(t, z, color, a=.030, b=.034, at=None):
    """Chain mail."""
    P = t.P; m = t.at(z) if at is None else at; t.fill(m * (np.hypot(np.mod(P[:, 1] / a, 1) - .5, np.mod((P[:, 0] + P[:, 2]) / b + .5 * np.mod(np.floor(P[:, 1] / a), 2), 1) - .5) > .40) * .7, color)


def plume(f, pts=((0, 0, 0), (0, .15, -.05), (0, .20, -.20), (0, .10, -.33)), r=(.050, .075, .070, .012), n=7):
    """The glowing red crest: the place to hit. pts from the crest bone."""
    c = f.sk.pos('crest'); f.add('crest', pipe([c + V3(*q) for q in pts], list(r), n, 9, flat=.62), 'rune', 'crest', line=.9, contact=.2, wobble=.5, dens=1.2); m = c + V3(*pts[1]) * .6 + V3(*pts[2]) * .4; return m - c


def stand(p, y=0., z=0., wide=.05, st=.05): p.move('hips', y=y, z=z); return legs(p, (wide, 0, st, 0), (wide, 0, -st, 0))
def seat(p, u=0., k=1., sw=0.): p.move('hips', y=-.775 * k, z=.02 * k); return legs(p, (.02 * k, -.62 * k, (.50 + sw) * k, 0), (.02 * k, -.62 * k, (.50 - sw) * k, 0), pole=(0, .5, 1))      # noqa: E302


def common(f, carry, extra=lambda p, t, u, n: None, SW=(), open_=None, walk=.92, lift=.13):
    """The clips all five share. carry(p, u, k) puts weapons and arms into their usual place (k = how much of the arm swing), extra(p, t, u, name) comes last in every clip."""
    F = [(['crest'], 2.0, .2, .9)] + list(SW); E = extra

    def add(name, T, fn, loop=False, fl=F, **kw): f.clip(name, T, loop=loop, fn=lambda p, t, u: (fn(p, t, u), E(p, t, u, name)), follow=fl, **kw)

    def idle(p, t, u): b = wave(u, 2); stand(p, .006 * b); p.rot('hips', 0, 5 * wave(u, 1), 2 * wave(u, 1, .2)); p.squash('chest', 1 + .012 * b); p.rot('chest', 2 * b); p.rot('head', 0, 18 * wave(u, 1, .1), 4 * wave(u, 1)); carry(p, u, .2 * b)
    add('idle', 2.2, idle, True)

    def move(p, t, u): c = np.cos(TAU * u); p.move('hips', y=-.03 + .022 * np.cos(TAU * 2 * u)); p.rot('hips', 5, 9 * c, 4 * wave(u, 1)); gait2(p, u, 1.10, lift, .55, 22); p.rot('chest', 3, -14 * c, -3 * wave(u, 1)); p.rot('head', -6, 6 * c, 3 * wave(u, 1)); carry(p, u, c)
    add('move', walk, move, True, events=dict(step=.02))
    add('spawn', 1.0, lambda p, t, u: (lambda k: (p.size('root', key(t, (0, .02), (.22, 1, 'out'), (1, 1))), p.move('hips', y=-.50 * (1 - k)), legs(p, (.05, 0, .05, 0), (.05, 0, -.05, 0)), p.rot('hips', 26 * (1 - k)), p.rot('head', 26 * (1 - k)), carry(p, 0, 0)))(key(t, (0, 0), (.22, 0), (.62, 1, 'back'), (1, 1))))
    add('hurt', .25, lambda p, t, u: (stand(p), p.rot('chest', -13 * hit(u), 9 * hit(u), 0), p.rot('head', -16 * hit(u), 12 * hit(u), 6 * hit(u)), p.move('crest', y=.03 * hit(u)), carry(p, 0, 0)))
    add('stun', 1.5, lambda p, t, u: (p.move('hips', y=-.03), p.rot('hips', 5 * wave(u, 1), 0, 7 * wave(u, 1, .25)), legs(p, (.09, 0, .06, 0), (.09, 0, -.05, 0)), p.rot('chest', 12, 0, 8 * wave(u, 1, .1)), p.rot('head', 8, 14 * wave(u, 2), 14 * wave(u, 1)), carry(p, 0, wave(u, 1))), True)

    def sit(p, t, u): seat(p, sw=.09 * wave(u, 2)); p.rot('hips', -4 + 2 * wave(u, 1)); p.rot('chest', 5 + 2 * wave(u, 2)); p.rot('head', -2, 24 * wave(u, 1), 5 * wave(u, 2, .2)); carry(p, u, .3 * wave(u, 1)); arm2(p, 'L', -8, 6, 16) if f.id != 'knight_d' else None
    add('sit', 2.0, sit, True, floor=None)

    def jump(p, t, u): c = bump(t, 0, .23) + bump(t, .68, .88); a = bump(t, .20, .70); p.move('hips', y=-.22 * c + .40 * a); p.rot('hips', 14 * c + 8 * a); legs(p, (.04, .52 * a, .14 * a, 20 * a), (.04, .46 * a, -.10 * a, 40 * a)); p.rot('chest', 12 * c - 6 * a); p.rot('head', -10 * c); carry(p, 0, 0); arm2(p, 'L', -30 * a + 30 * c, 46 * a, 0); arm2(p, 'R', -30 * a + 30 * c, 46 * a, 0)
    add('jump', .9, jump, events=dict(step=.20, land=.70))

    def stagger(p, t, u): w = TAU * u; p.move('hips', y=-.06, x=.05 * np.sin(w), z=.04 * np.cos(w)); p.rot('hips', 12 * np.cos(w), 10 * np.sin(2 * w), 14 * np.sin(w)); z1, y1, _ = stride(u * 2 % 1, .24, .10, .5); z2, y2, _ = stride((u * 2 + .5) % 1, .24, .10, .5); legs(p, (.10, y1, z1, 0), (.10, y2, z2, 0)); p.rot('chest', -8 * np.cos(w), 0, 10 * np.sin(w + 1)); p.rot('head', 0, 0, -12 * np.sin(w)); carry(p, 0, 0); arm2(p, 'L', 50 * np.sin(w), 70 + 24 * np.cos(w), 0); arm2(p, 'R', -50 * np.sin(w), 70 - 24 * np.cos(w), 0)
    add('stagger', 1.0, stagger, True)

    def flung(p, t, u): w = TAU * u; p.rot('hips', -34 + 8 * np.sin(w), 0, 12 * np.cos(w)); p.move('hips', y=.12); legs(p, (.10, .30 + .12 * np.sin(2 * w), .34, 0), (.10, .30 - .12 * np.sin(2 * w), .28, 0)); p.rot('chest', 10); p.rot('head', 22, 0, 10 * np.sin(2 * w)); carry(p, 0, 0); p.rot('armL', 0, 0, -110 + 60 * np.sin(2 * w)); p.rot('armR', 0, 0, 110 - 60 * np.sin(2 * w + 1.4)); p.rot('foreL', -20); p.rot('foreR', -20)
    add('flung', .8, flung, True, floor=None)

    def die(p, t, u):                                                                                                             # comes apart from the bottom to the top
        a = ramp(t, .10, .42); b = ramp(t, .34, .66); h = key(t, (0, 0), (.46, 0), (.78, 1, 'in'), (1.3, 1)); r = np.sin((t - .78) * 14) * ramp(t, .76, .82) * (1 - ramp(t, .85, 1.3)); p.move('hips', y=-.64 * a, z=-.05 * a); p.rot('hips', 0, 20 * a, -6 * a); legs(p, (.12 * a + .02, 0, .42 * a, -60 * a), (.18 * a + .02, 0, .34 * a, -60 * a), pole=(0, .4, 1)); p.rot('chest', 14 * b, 0, 9 * b); p.move('head', x=-.12 * h, y=.12 * bump(t, .42, .8) - .60 * h, z=.44 * h); p.rot('head', 80 * h + 12 * r, 0, 50 * h); carry(p, 0, 0); arm2(p, 'L', -20 * a, 20 * b, 14 * a); arm2(p, 'R', -20 * a, 24 * a, 14 * a)
    add('die', 1.3, die)
    head = f.sk.pos('head'); W = f.W; m = f.crestmid; f.hit('chest', 'capsule', (.26 * W, .56 + .1 * (W - 1)), (0, .08, .01)); f.hit('head', 'sphere', getattr(f, 'headr', .24), getattr(f, 'headc', (0, .22, .02))); f.hit('crest', 'sphere', .165, tuple(m), 'weak'); f.hit('hips', 'box', (.50 * W, .30, .44), (0, -.05, 0)); f.hit('shinL', 'capsule', (.14, .72), (0, -.12, .02)); f.hit('shinR', 'capsule', (.14, .72), (0, -.12, .02)); f.hit('foreL', 'sphere', .18, (0, -.06, .09)); f.hit(*getattr(f, 'lasthit', ('foreR', 'sphere', .18, (0, -.06, .09))))
    for h in getattr(f, 'more', []): f.hit(*h)
    if len(f.hits) > 8: manyhits()
    return add
