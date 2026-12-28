"""Things of floor 9 (BLOCK PARTY, a city at night): python props/scene9.py <id> [--draft] [--look] [--install]
Origins and points as in v050/floor9/foes/CLIPS.md. All look along +Z. Yellow = grab or hook, hot pink glow = shoot."""
from _scene import *                                                                                                              # noqa: F401,F403
from foekit_anim import rot
from foekit import lathe, extrude, horn, turned, ring, spring, sheet, teeth, wire, links, same, Sculpt, ell, cone, ball, box, torus, tube, look, solid, star, cyl, plane, cupola
import numpy as np
F9 = 10; V3 = lambda *q: np.array(q, float); PINK = dict(shade='#b8108a', hi='#ffe0f4', glow=1., ao=.05, crease=.15, line=.5, grime=0, scuff=0, shine=.3, dots=.5, solid=.15); GRAB = dict(shade='#e0701a', hi='#fffbc8', shine=.45, glow=.55, ao=.3, grime=0, scuff=0); N0 = dict(grime=0, scuff=0)     # noqa: E731


def T(id, size, need='', tex=1024, pen=None, tris=(300, 7000), **kw): return S(id, size, F9, need, tex=tex, pen=pen or max(.0022, size * .0058), tris=tris, outline=kw.pop('outline', .9 if size > .8 else .6), **kw)


def D(id, title, size, wide, **kw):
    f = Prop(id, title, kind='door', floor=F9, size=size, height=size, radius=wide * .5, wide=wide, need='open shut', light=(-.35, .75, .62), pen=.0085, outline=1., pitch=6, open_=.6, tris=(300, 7000), **kw); f.bone('root', None, (0, 0, 0)); return f


def pink(f, z, **kw): return f.coat(z, kw.pop('color', '#ff2a86'), **{**PINK, **kw})
def yellow(f, z, **kw): return f.coat(z, '#ffd61a', **{**GRAB, **kw})                                                             # noqa: E302


def flat(f, t, eye, color, ink='#1a1040', w=11., lines=(34.,)):
    """Clean lids (see foes/_f9.py lids)."""
    from foekit_paint import mix, ss
    for n, at, R, r, fl, *_ in f.eyes:
        if n != eye: continue
        q = (t.P - at) @ R; q[:, 2] /= fl; a = np.degrees(np.arctan2(q[:, 1], q[:, 2])); a = np.where(a < -75, a + 360, a); z = 'lid' + n[3:]; m = t.at(z); t.fill(m, color); t.fill(m * ss(52, 84, a) * .5, mix(color, '#2a1a90', .5)); op = next((k for k in np.arange(-60, 80, 1.) if (m * (a < k)).sum() > .012 * max(m.sum(), 1)), 0.)
        [t.fill(m * (np.abs(a - op - L) < 1.6) * (np.abs(q[:, 0]) < r * .72), mix(color, '#2a1a90', .6)) for L in lines]; t.fill(m * (a < op + w), ink); lo = t.at('low' + n[3:]) if 'low' + n[3:] in f.sk.names else None
        if lo is not None: t.fill(lo, color)


def plainlid(f, *eyes):
    for e in eyes: c = f.coats_['lid' + e[3:]]; c.shine = 0; c.line = 0; c.crease = 0; c.ao = 0; c.dots = .2; c.solid = 0; c.glow = max(c.glow, .15); f.get(e).contact = 0


# ================================================================================================ THE GRAPPLE
def prongs(z, k=1., at=(0, 0), n=7):
    """The yellow hook: a shaft, a collar, three claws that curl back. z = where the shaft begins."""
    x0, y0 = at; m = [pipe([(x0, y0, z), (x0, y0, z + .115 * k)], [.0115 * k, .0135 * k], 7, 2), turned([(0, .068), (.019, .068), (.023, .076), (.023, .092), (.018, .100), (0, .100)], 10, at=(x0, y0, z), scale=(1, 1, 1), **Z)] if k == 1. else [pipe([(x0, y0, z), (x0, y0, z + .115 * k)], [.0115 * k, .0135 * k], 7, 2)]
    for a in np.radians((90, 210, 330)):
        d = V3(np.cos(a), np.sin(a), 0); c = V3(x0, y0, z); m.append(pipe([c + (0, 0, .098 * k), c + d * .026 * k + (0, 0, .142 * k), c + d * .066 * k + (0, 0, .146 * k), c + d * .092 * k + (0, 0, .112 * k), c + d * .094 * k + (0, 0, .070 * k)], [.0140 * k, .0150 * k, .0140 * k, .0115 * k, .0030 * k], n, 9, up=(0, 0, 1)))
    return m


@scene
def grapple():
    """THE GRAPPLE: a small dog made of a tape measure. He fetches. Whatever you point at."""
    Y = .098; f = Prop('grapple', 'THE GRAPPLE', 'It fetches. Usually you.', kind='hand', floor=F9, size=.52, height=.40, radius=.12, need='fire out pull back', light=(-.40, .68, -.60), pen=.0015, accent='#ffd61a', outline=.6, pitch=5.5, open_=.85, fps=40, tris=(3000, 7000),
             show=dict(eye=dict(fov=60, target=(.13, -.10, .60), at=(.17, -.20, .40), deg=(10, -6, 0)), close=dict(yaw=205, pitch=24, zoom=1.7, at=(0, .08, .06)), more=[dict(yaw=25, pitch=10, zoom=1.7, at=(0, .08, .16)), dict(yaw=270, pitch=10, zoom=1.5, at=(0, .06, .10)), dict(clip='fire', t=.05, yaw=235, pitch=14, zoom=1.0), dict(clip='pull', t=.10, yaw=235, pitch=14, zoom=1.3, at=(0, .06, .10)), dict(clip='out', t=.10, yaw=200, pitch=30, zoom=1.7, at=(0, .08, .06))], strip=(240, 14)))
    f.bone('root', None, (0, 0, 0)); f.bone('head', 'root', (0, Y, .02)); f.bone('reel', 'head', (0, Y, .02)); f.bone('jaw', 'head', (0, Y - .030, .075)); f.bone('claw', 'root', (0, Y, .200)); f.bone('trig', 'root', (0, .040, .040)); f.bone('tail', 'root', (0, .060, -.060)); f.bone('tail1', 'tail', (0, .100, -.105))
    for s, q in ((-1, 'L'), (1, 'R')): f.bone('ear' + q, 'head', (s * .052, Y + .080, .030)); f.bone('ear1' + q, 'ear' + q, (s * .092, Y + .066, .040))
    # the case: a round tin with two rope windows for cheeks, a muzzle in front
    f.add('case', turned([(0, -.044), (.048, -.044), (.062, -.046), (.078, -.043), (.088, -.032), (.090, 0), (.088, .032), (.078, .043), (.062, .046), (.048, .044), (0, .044)], 26, at=(0, Y, .02), **X), 'coat', 'head', dens=1.05)
    f.add('reel', same([turned([(0, .0400), (.054, .0400), (.054, .0500), (.046, .0530), (0, .0500)], 22, at=(0, Y, .02), axis=(s, 0, 0)) for s in (-1, 1)]), 'rope', 'reel', contact=.6, line=.7, dens=1.2); f.add('hub', same([turned([(0, .050), (.016, .050), (.017, .060), (.010, .066), (0, .066)], 8, at=(0, Y, .02), axis=(s, 0, 0)) for s in (-1, 1)]), 'brass', 'reel', contact=.4, line=.6)
    f.add('crank', merge(pipe([(.062, Y, .02), (.069, Y + .034, .02)], [.0075, .0060], 6, 2, cap='flat'), turned([(0, 0), (.0095, 0), (.0110, .010), (.0090, .024), (0, .026)], 9, at=(.066, Y + .034, .02), **X).zoned('collar')), 'brass', 'reel', contact=.3, line=.6)
    M = Sculpt(res=.0042, zone='coat', bone='head'); M.add(cone((0, Y, .085), (0, Y, .150), .050, .046)).add(ell((0, Y + .024, .165), (.046, .030, .036)), .018, 'snout').add(ell((0, Y - .034, .150), (.038, .018, .044)), .014, 'snout', 'jaw').cut(cyl((0, Y - .004, .185), .024, .09, .004, (90, 0, 0)), .004, 'maw').cut(box((0, Y - .016, .200), (.052, .0065, .040), .004), .007, 'maw'); f.sculpt('muzzle', M, tris=1150, weights=Soft(.012), contact=.6)
    f.add('nose', globe((0, Y + .050, .176), (.018, .012, .013), 9, 6), 'nose', 'head', contact=.5); f.add('fangs', same([horn((s * x, Y + z0, .196), (s * x * 1.02, Y + z1, .200), .0062, n=5, rows=3) for s in (-1, 1) for x, z0, z1 in ((.034, .004, -.022),)]), 'bone', 'head', contact=.2, line=.5)
    f.eye('eyeL', (-.0300, Y + .098, -.004), .0230, 'head', deg=(26, 186, 0), flat=.9, iris='#ff8a1a', pupil=.55, irisr=.74, white='#fffbe8', lid='#22b8b4', lidopen=26, lidtilt=-10, glow=.75, n=12, dens=1.6); plainlid(f, 'eyeL')
    f.add('earL', sheet(lambda u, v: np.stack([-.044 - .062 * v - .010 * np.sin(np.pi * v), Y + .084 + .014 * np.sin(np.pi * v) - .044 * v ** 2, .030 + (u - .5) * (.040 + .044 * np.sin(np.pi * np.clip(v * .9 + .1, 0, 1)))], 1), 5, 7, .010, zones=('ear', 'in')), 'ear', lambda V: (lambda k: dict(earL=1 - k, ear1L=k))(ss(.060, .100, -V[:, 0])), contact=.4, wobble=lambda V: .6 * ss(.06, .11, -V[:, 0])); f.mirror('earL')
    # frame: grip with four finger waves, guard, trigger, a collar with a tag, a tail
    f.add('grip', turned([(0, -.082), (.0160, -.082), (.0205, -.074), (.0210, -.056), (.0188, -.040), (.0210, -.026), (.0188, -.010), (.0210, .006), (.0188, .022), (.0205, .036), (.0190, .052), (0, .052)], 14, scale=(.86, 1, 1.14)), 'rubber', 'root', line=.8); f.add('neck', merge(rounded((.036, .040, .066), .010, at=(0, .044, .006))), 'coat', 'root', contact=.5)
    f.add('guard', pipe([(0, -.072, .016), (0, -.070, .050), (0, -.040, .074), (0, .004, .076), (0, .040, .064)], .0058, 6, 11, flat=1.7, up=(1, 0, 0)), 'brass', 'root', contact=.4, line=.7); f.add('trig', pipe([(0, .036, .040), (0, .016, .046), (0, -.004, .040)], [.0072, .0070, .0050], 6, 5, flat=.8), 'collar', 'trig', contact=.4, line=.6)
    f.add('collar', turned([(0, .086), (.0545, .086), (.0565, .090), (.0565, .102), (.0545, .106), (0, .106)], 20, at=(0, Y, 0), **Z), 'collar', 'head', contact=.5); f.add('studs', same([globe((np.sin(a) * .0565, Y + np.cos(a) * .0565, .096), (.0045, .0045, .0045), 5, 3) for a in np.arange(8) / 8 * TAU + .2]), 'brass', 'head', contact=.2, line=.4); f.add('tag', turned([(0, -.003), (.0145, -.003), (.0145, .003), (0, .003)], 12, at=(0, Y - .078, .098), **Z), 'brass', 'head', contact=.4, line=.6)
    f.add('tail', pipe([(0, .052, -.030), (0, .070, -.072), (0, .108, -.098), (0, .150, -.092)], [.0130, .0115, .0100, .0060], 7, 11), 'coat', Chain(['tail', 'tail1'], (0, .15, -.092)), contact=.5, line=.8)
    f.add('claw', merge(*prongs(.150, 1., (0, Y))), 'yellow', 'claw', dens=1.15, contact=.4)
    f.coat('coat', '#2ad0c4', shade='#1a4aa8', hi='#d0fff2', shine=.18, scuff=.2); f.coat('snout', '#c8fff0', shade='#4aa0c8', hi='#ffffff', shine=.10); f.coat('ear', '#6a3af0', shade='#30128c', hi='#c8b0ff', shine=.05); f.coat('in', '#ff8ac0', shade='#a82a8a'); f.coat('maw', '#5a0a3a', shade='#2a0420', light=0); f.coat('nose', '#3a1a5a', shade='#180830', hi='#e0c0ff', shine=.7); f.coat('bone', '#fffbe8', shade='#e0a86a'); f.coat('collar', '#ff5a2a', shade='#a01a3a', hi='#ffd0a8', shine=.2); f.coat('brass', '#ffb42a', shade='#a8481c', hi='#fff0a8', shine=.6); f.coat('rubber', '#4a2f96', shade='#20124e', hi='#a890f0'); yellow(f, 'rope', glow=.35, shine=.05); yellow(f, 'yellow')

    @f.under
    def pat(t):
        m = t.at('rope'); y, z = t.P[:, 1] - Y, t.P[:, 2] - .02; r = np.hypot(y, z); a = np.arctan2(y, z); sp = np.mod(r / .0092 - a / TAU, 1); t.fill(m * (np.abs(sp - .5) > .36), '#b8501a'); t.fill(m * (np.abs(sp - .5) < .30) * (np.mod(a * 14 + sp * 2.2, 1) < .22), '#ffa01a')
        c = t.at('coat'); q = V3(.030, Y + .075, .060); [t.fill(c * t.edge(np.linalg.norm(t.P - V3(*p), axis=1) - r_ - .004 * np.sin(np.arctan2(t.P[:, 1] - p[1], t.P[:, 2] - p[2]) * 3)), '#1a8ad0') for p, r_ in (((.03, Y + .080, .070), .026), ((-.04, Y - .060, -.030), .026), ((.02, Y + .02, -.070), .022), ((0, .14, -.092), .022))]

    @f.over
    def ink(t):
        flat(f, t, 'eyeL', '#22b8b4', lines=())
        t.decal((0, Y - .078, .104), (0, 0, 1), .026, lambda cv: (cv.put(cv.mask(ellipse((0, -10), 17, 14)), '#8a2a1a'), [cv.put(cv.mask(ellipse(p, 7, 8)), '#8a2a1a') for p in ((-20, 8), (-7, 20), (7, 20), (20, 8))]), on='brass', depth=.01)
        for s in (-1, 1): t.spots(0, .002, '#1a4aa8', on='snout') if False else [t.fill(t.at('snout') * t.edge(np.linalg.norm(t.P - V3(s * x, Y + y, .195), axis=1) - .0030), '#1a4a8a') for x, y in ((.028, .022), (.036, .030), (.022, .032))]

    def ears(p, b, w=0.): [p.rot('ear' + q, -s * 0, -s * b * .6, s * (-b + s * w)) for q, s in (('L', -1), ('R', 1))]; return p   # b > 0: up and back

    def idle(p, t, u): p.squash('head', 1 + .012 * wave(u, 2)); p.rot('tail', 0, 0, 20 * wave(u, 4)); p.rot('tail1', 0, 0, 14 * wave(u, 4, -.1)); ears(p, 3 * wave(u, 2), 0); p.rot('jaw', 2 + 2 * wave(u, 2)); [p.rot('lid' + q, 60 * bump(u, .60, .66)) for q in 'LR']
    f.clip('idle', 2.0, loop=True, fn=idle)
    gone = lambda p: p.size('claw', .002) and p.move('claw', 0, 0, -.06)                                                           # noqa: E731

    def fire(p, t, u):
        k = key(t, (0, 0), (.03, 1, 'out'), (.30, 0)); p.rot('trig', 0 - 24 * ramp(t, 0, .02) * (1 - ramp(t, .2, .3))); p.move('head', z=-.034 * k, y=.006 * k); p.rot('head', -9 * k); p.rot('jaw', 40 * k + 3); ears(p, 58 * k); p.rot('tail', 40 * k); [p.rot('lid' + q, -24 * k) for q in 'LR']; p.rot('reel', -700 * t)
        if t < .10: p.move('claw', z=22 * max(0, t - .02))
        else: gone(p)
    f.clip('fire', .30, fn=fire, events=dict(fire=.03))

    def out(p, t, u): gone(p); j = np.sin(TAU * u * 4); p.rot('reel', -360 * u); p.rot('jaw', 24 + 4 * j); p.move('head', y=.0012 * j); ears(p, 30 + 6 * j); p.rot('tail', 20, 0, 10 * wave(u, 2))
    f.clip('out', .4, loop=True, fn=out)

    def pull(p, t, u): gone(p); j = np.sin(TAU * u * 5); p.rot('reel', 360 * u); p.move('head', z=.012, y=-.004 + .0014 * j); p.rot('head', 7 + 1.2 * j); p.rot('jaw', 9 + 3 * j); ears(p, 66 + 8 * j); p.rot('tail', 34 + 5 * j); [p.rot('lid' + q, 26) for q in 'LR']; p.size('head', .97, .97, 1.07)
    f.clip('pull', .4, loop=True, fn=pull)

    def back(p, t, u):
        k = key(t, (0, 0), (.18, 0), (.215, 1, 'out'), (.35, 0)); p.rot('reel', 900 * min(t, .18)); p.rot('jaw', 40 * (1 - ramp(t, .17, .20)) - 6 * k); p.move('head', z=-.020 * k); p.squash('head', 1 - .10 * k); ears(p, 40 * k - 10 * (1 - ramp(t, 0, .2))); p.rot('tail', 0, 0, 30 * np.sin(t * 60) * k)
        if t < .10: gone(p)
        else: p.move('claw', z=.75 * (1 - (t - .10) / .08)) if t < .18 else None
    f.clip('back', .35, fn=back, events=dict(clack=.18)); f.point('tip', 'head', (0, Y, .200), model=True); f.point('claw', 'claw', (0, Y, .290), model=True); return f


@scene
def claw():
    """The hook alone, in flight."""
    f = Prop('claw', 'HOOK', kind='shot', floor=F9, size=.24, height=.22, radius=.10, pen=.0020, light=(-.4, .7, .6), tris=(150, 700), tex=256, outline=.6); f.bone('root', None, (0, 0, 0)); f.bone('all', 'root', (0, 0, 0)); f.add('hook', merge(*prongs(-.09, 1., n=6)), 'yellow', 'all'); f.add('eye', ring((0, 0, -.105), .018, .006, 10, 5, (0, 0, 90)), 'yellow', 'all', line=.7); yellow(f, 'yellow')
    f.clip('idle', .4, loop=True, fn=lambda p, t, u: p.rot('all', 0, 0, 360 * u)); f.point('tip', 'all', (0, 0, -.12), model=True); return f


@scene
def hookring():
    """What the hook wants. A towel ring for giants: it swings, and when it is in reach it sings."""
    f = T('hookring', .9, 'glow hit held', height=.95, pen=.0050, tex=1024, tris=(300, 3600), light=(-.4, .65, .65), show=dict(more=[dict(clip='glow', t=.0, yaw=0, zoom=1.), dict(clip='glow', t=.4, yaw=35, zoom=1.), dict(clip='held', t=.2, yaw=60, zoom=1.1)])); f.bone('base', 'root', (0, .30, -.35)); f.bone('ring', 'base', (0, .33, -.02)); f.bone('halo', 'base', (0, 0, 0)); f.bone('rays', 'halo', (0, 0, 0))
    f.add('plate', turned([(0, 0), (.150, 0), (.158, .012), (.158, .034), (.140, .050), (.070, .058), (.060, .080), (0, .080)], 20, at=(0, .33, -.36), zones=['steel'] * 3 + ['stripe'] + ['steel'] * 3, **Z), 'steel', 'base', contact=.5); f.add('screws', same([turned([(0, 0), (.018, 0), (.014, .012), (0, .012)], 6, at=(np.sin(a) * .108, .33 + np.cos(a) * .108, -.312), **Z) for a in (.785, 2.356, 3.927, 5.498)]), 'steel', 'base', contact=.3, line=.6)
    f.add('arm', pipe([(0, .33, -.30), (0, .345, -.16), (0, .385, -.05), (0, .365, .030), (0, .305, .045), (0, .270, .010)], [.046, .040, .038, .036, .034, .026], 9, 13), 'steel', 'base', contact=.5); f.add('ball', globe((0, .262, .004), (.040, .040, .040), 9, 6), 'pinkw', 'base', contact=.3)
    HALF = lambda R, r_, n, m: pipe([(-np.sin(a) * R, np.cos(a) * R, 0) for a in np.linspace(-.004, np.pi + .004, m)], r_, n, m, cap='flat', up=(0, 0, 1)); f.add('ringL', HALF(.300, .050, 9, 15), 'yellow', 'ring', dens=1.1); f.mirror('ringL'); f.add('tape', same([pipe([(np.sin(a) * .300, np.cos(a) * .300, 0) for a in np.linspace(b - .22, b + .22, 6)], .056, 9, 6, cap='flat', up=(0, 0, 1)) for b in (np.pi * .5, np.pi, np.pi * 1.5)]), 'tape', 'ring', contact=.4, line=.8)
    f.add('haloL', HALF(.405, .020, 6, 15), 'halo', 'halo', contact=0, line=.7); f.mirror('haloL'); f.add('rays', same([plate([(-.024, 0), (0, .115), (.024, 0)], .026, .006).at((np.sin(a) * .445, np.cos(a) * .445, 0), (0, 0, -np.degrees(a))) for a in np.arange(12) / 12 * TAU]), 'halo', 'rays', contact=0, line=.7)
    f.coat('steel', '#7a6ae0', shade='#2c1a80', hi='#dcd6ff', shine=.35); f.coat('stripe', '#ff5a2a', shade='#a01a3a'); f.coat('pinkw', '#ff5a2a', shade='#a01a3a', hi='#ffd8b0', shine=.5); yellow(f, 'yellow', glow=.7); f.coat('tape', '#3a1f9a', shade='#1a0a54', hi='#9a80ff', **N0); f.coat('halo', '#fff27a', shade='#ffb02a', hi='#ffffff', glow=1, ao=0, line=.4, **N0)

    @f.under
    def pat(t): m = t.at('stripe'); a = np.arctan2(t.P[:, 0], t.P[:, 1] - .33); t.fill(m * (np.mod(a / TAU * 16, 1) < .5), '#fff4e0')

    def hide(p): p.size('halo', .002); p.move('halo', y=.33, z=-.34)
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (hide(p), p.rot('ring', 7 * wave(u, 1), 0, 0)))

    def glow(p, t, u): b = abs(np.sin(TAU * u)); p.size('ring', 1.06 + .06 * b); p.move('halo', y=0, z=0); p.size('halo', 1 + .07 * b); p.rot('rays', 0, 0, 30 * u); p.rot('ring', 4 * wave(u, 2))
    f.clip('glow', 1.0, loop=True, fn=glow)
    f.clip('hit', .5, fn=lambda p, t, u: (hide(p), p.rot('ring', 58 * np.exp(-t * 7) * np.cos(t * 26) * (1 - ramp(t, .4, .5)) * ramp(t, 0, .04)), p.size('ring', 1 + .18 * bump(t, 0, .16))), events=dict(clack=.0))
    f.clip('held', .4, loop=True, fn=lambda p, t, u: (hide(p), p.rot('ring', -64 + 2 * wave(u, 4)), p.size('ring', .97, 1.05, 1), p.rot('base', -2 + 1 * wave(u, 4)))); f.point('hook', 'ring', (0, -.25, 0), model=True); f.point('tip', 'ring', (0, 0, 0), model=True); return f


@scene
def jackhammer():
    """THE JACKHAMMER: its bit is a jack plug, and it will find an input."""
    CX = -.21; f = Prop('jackhammer', 'THE JACKHAMMER', 'Finds an input. Any input.', kind='hand', floor=F9, size=1.2, height=1.2, radius=.22, need='run slam', light=(-.35, .62, -.70), pen=.0026, accent='#ff7a2a', outline=.8, pitch=6.5, open_=.85, fps=40, tris=(3000, 7000), tex=1024,
             show=dict(eyes=[('idle', 0, 1), ('run', 0.05, 1)], eye=dict(at=(.21, -.26, .42), deg=(-28, 0, 0), fov=84, target=(0, -.42, .62)), close=dict(yaw=196, pitch=10, zoom=1.5, at=(CX, -.30, 0)), more=[dict(yaw=20, pitch=8, zoom=1.2), dict(yaw=205, pitch=26, zoom=2.0, at=(CX, -.18, 0)), dict(clip='slam', t=.10, yaw=200, pitch=8, zoom=1.0)], strip=(205, 10)))
    f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (CX, -.10, 0)); f.bone('bit', 'body', (CX, -.60, 0)); f.bone('jaw', 'body', (CX, -.335, -.07)); f.bone('tongue', 'jaw', (CX, -.350, -.10)); f.bone('tongue1', 'tongue', (CX, -.395, -.135)); f.bone('pipe', 'body', (CX + .115, -.18, .02)); f.bone('puff', 'body', (CX + .150, -.02, .02)); f.bone('hose', 'body', (CX, -.12, .10))
    bar = [(-.52, 0, 0), (-.34, 0, 0), (-.30, -.022, 0), (-.27, -.06, 0), (-.15, -.06, 0), (-.12, -.022, 0), (-.08, 0, 0), (.10, 0, 0)]; f.add('bar', pipe(bar, .0165, 8, 20, smooth=False), 'steel', 'root', contact=.5)
    f.add('grips', same([turned([(0, -.066), (.0215, -.066), (.0250, -.058), (.0225, -.044), (.0245, -.026), (.0220, -.010), (.0245, .008), (.0220, .024), (.0245, .042), (.0250, .058), (.0215, .066), (0, .066)], 12, at=(x, 0, 0), **X) for x in (-.42, 0)]), 'yellow', 'root', dens=1.1, contact=.4)
    f.add('collar', turned([(0, -.125), (.060, -.125), (.072, -.115), (.076, -.085), (.066, -.070), (.040, -.052), (0, -.052)], 18, at=(CX, 0, 0)), 'brass', 'root', contact=.5)
    M = Sculpt(res=.0060, zone='coat', bone='body'); M.add(lathe((CX, 0, 0), [(0, -.555), (.070, -.555), (.082, -.530), (.086, -.480), (.104, -.440), (.112, -.360), (.112, -.200), (.100, -.140), (.074, -.118), (0, -.118)], .008))
    M.add(ell((CX, -.395, -.082), (.086, .034, .050)), .022, 'coat', 'jaw').cut(ell((CX, -.338, -.118), (.078, .030, .052)), .006, 'maw').pair(ell((CX - .046, -.205, -.098), (.050, .020, .026), (0, 0, 14)), .010, 'dark') if False else M.add(ell((CX, -.395, -.082), (.086, .034, .050)), .022, 'coat', 'jaw').cut(ell((CX, -.338, -.118), (.078, .030, .052)), .006, 'maw')
    f.sculpt('body', M, tris=1650, weights=Soft(.02))
    for n, x in (('eyeL', CX - .044), ('eyeR', CX + .044)): f.eye(n, (x, -.232, -.092), .041, 'body', deg=(16, 180 + (8 if x < CX else -8), 0), flat=.8, iris='#2ad8d0', pupil=.42 if x < CX else .30, irisr=.66, white='#fffbe8', lid='#ff8a3a', lidopen=30 if x < CX else 12, lidtilt=14 if x < CX else -14, glow=.7, both=False, n=13, dens=1.4)
    plainlid(f, 'eyeL', 'eyeR'); f.add('teeth', same([rounded((.030, .026, .016), .005, at=(CX + x, -.323 - .012 * abs(x) / .06, -.150 + abs(x) * .45)) for x in (-.058, -.020, .020, .058)]), 'bone', 'body', contact=.3, line=.6); f.add('tongue', pipe([(CX, -.352, -.095), (CX, -.350, -.150), (CX + .006, -.385, -.172), (CX + .008, -.425, -.168)], [.030, .032, .030, .016], 8, 9, flat=.45, up=(0, 0, 1)), 'tongue', Chain(['tongue', 'tongue1'], (CX, -.43, -.165)), contact=.3, wobble=.5)
    f.add('fins', same([ring((CX, y, 0), .092, .0105, 22, 5) for y in (-.462, -.490, -.518)]), 'steel', 'body', contact=.4, line=.7); f.add('chuck', turned([(0, -.640), (.050, -.640), (.060, -.630), (.064, -.600), (.074, -.580), (.074, -.560), (.064, -.548), (0, -.548)], 14, at=(CX, 0, 0)), 'dark', 'body', contact=.5)
    f.add('bit', turned([(0, -.950), (.010, -.946), (.026, -.915), (.030, -.900), (.019, -.878), (.019, -.866), (.030, -.858), (.030, -.848), (.0315, -.846), (.0315, -.838), (.030, -.836), (.030, -.770), (.0315, -.768), (.0315, -.760), (.030, -.758), (.030, -.640), (.030, -.480), (0, -.480)], 14, at=(CX, 0, 0), zones=['gold'] * 7 + ['dark'] * 2 + ['gold'] * 3 + ['dark'] * 2 + ['gold'] * 3), 'gold', 'bit', contact=.4, dens=1.2)
    f.add('pipe', pipe([(CX + .095, -.220, .030), (CX + .140, -.205, .030), (CX + .155, -.150, .030), (CX + .150, -.075, .030)], [.022, .021, .022, .030], 9, 10, cap='flat'), 'steel', 'pipe', contact=.5); f.add('puff', merge(globe((CX + .150, -.030, .030), (.030, .026, .030), 8, 5), globe((CX + .172, -.004, .026), (.022, .020, .022), 7, 4), globe((CX + .134, .002, .036), (.018, .016, .018), 7, 4)), 'puff', 'puff', contact=0, line=.6)
    f.add('hose', pipe([(CX, -.140, .095), (CX + .02, -.150, .150), (CX + .01, -.240, .175), (CX - .02, -.340, .150), (CX, -.400, .100)], .0150, 7, 14), 'hose', 'hose', contact=.4, wobble=.3); f.add('valve', merge(turned([(0, .100), (.030, .100), (.034, .112), (.026, .124), (0, .126)], 12, at=(CX, -.140, 0), **Z), turned([(0, .096), (.026, .096), (.030, .108), (.022, .118), (0, .120)], 12, at=(CX, -.400, 0), **Z)), 'brass', 'body', contact=.4, line=.7)
    f.coat('coat', '#ff7a2a', shade='#9a1a52', hi='#ffe0a0', shine=.15, scuff=.4); f.coat('steel', '#a8a0f0', shade='#3a2a90', hi='#ffffff', shine=.5); yellow(f, 'yellow'); f.coat('brass', '#ffb42a', shade='#a8481c', hi='#fff0a8', shine=.6); f.coat('dark', '#3a2288', shade='#180a48', hi='#9a80ff', shine=.3); f.coat('maw', '#6a0a3a', shade='#30041c', light=0); f.coat('gold', '#ffd05a', shade='#b8602a', hi='#fffbd0', shine=.75, glow=.2); f.coat('bone', '#fffbe8', shade='#d8a8c0'); f.coat('tongue', '#ff6aa8', shade='#a82a7a', hi='#ffd8ea', shine=.5); f.coat('puff', '#ffe8ff', shade='#a890f0', glow=.4, ao=0); f.coat('hose', '#22c8b8', shade='#125a8a', hi='#c8fff0', shine=.2)

    @f.under
    def pat(t): m = t.at('coat'); a = np.arctan2(t.P[:, 0] - CX, -t.P[:, 2]); k = np.abs(a) > 1.25; w = np.mod((t.P[:, 1] * 9 + a * 1.1), 1); t.fill(m * k * (t.P[:, 1] < -.16) * (t.P[:, 1] > -.43) * (w < .5), '#3a2288'); t.fill(m * k * (np.abs(t.P[:, 1] + .295) < .137) * (np.abs(np.abs(t.P[:, 1] + .295) - .132) < .006), '#fff4e0'); y = t.at('yellow'); t.fill(y * (np.mod(t.P[:, 0] / .0174 + .2, 1) < .12), '#e0701a')

    @f.over
    def ink(t):
        [flat(f, t, e, '#ff8a3a', lines=()) for e in ('eyeL', 'eyeR')]; t.stroke([(CX - .092, -.172, -.075), (CX - .046, -.158, -.105), (CX - .006, -.182, -.112)], .0085, '#3a1260', on='coat', depth=.05); t.stroke([(CX + .092, -.150, -.075), (CX + .046, -.146, -.105), (CX + .010, -.170, -.112)], .0085, '#3a1260', on='coat', depth=.05)

    def hum(p, t, u): p.rot('body', 0, 0, .4 * wave(u, 4)); p.rot('tongue', 5 * wave(u, 1)); q = (u * 2) % 1; p.move('puff', y=.10 * q, x=.03 * q); p.size('puff', max(.02, np.sin(np.pi * q) * .9)); [p.rot('lid' + s, 60 * bump(u, .45, .52)) for s in 'LR']
    f.clip('idle', 1.6, loop=True, fn=hum)

    def run(p, t, u): j = np.cos(TAU * u * 2); p.move('body', y=.008 * j, x=.002 * np.sin(TAU * u * 4)); p.move('bit', y=-.055 + .055 * j); p.rot('jaw', 10 + 8 * j); p.rot('tongue', -30 * j, 0, 10 * np.sin(TAU * u * 2)); p.rot('tongue1', -34 * np.sin(TAU * u * 2)); p.rot('eyeL', 12 * j, 14 * np.sin(TAU * u * 2)); p.rot('eyeR', -12 * j, 14 * np.cos(TAU * u * 2)); q = (u * 2) % 1; p.move('puff', y=.14 * q); p.size('puff', max(.02, np.sin(np.pi * q) * 1.4)); p.rot('hose', 0, 0, 4 * j); p.size('pipe', 1 + .06 * j)
    f.clip('run', .2, loop=True, fn=run)

    def slam(p, t, u): k = key(t, (0, 0), (.06, .4, 'out'), (.10, -1, 'in'), (.17, .30, 'out'), (.24, -.5, 'in'), (.32, .1), (.5, 0)); p.move('bit', y=.10 * k); p.move('body', y=-.018 * max(-k, 0)); p.squash('body', 1 - .07 * max(-k, 0)); p.rot('jaw', 30 * abs(k)); p.rot('tongue', -40 * abs(k)); [p.rot('lid' + s, -30 * max(-k, 0)) for s in 'LR']; p.size('puff', .02 + 1.8 * bump(t, .08, .45)); p.move('puff', y=.22 * ramp(t, .08, .45)); p.rot('hose', 0, 0, 14 * k)
    f.clip('slam', .5, fn=slam, events=dict(strike=.10)); f.point('gripL', 'root', (-.42, 0, 0), model=True); f.point('gripR', 'root', (0, 0, 0), model=True); f.point('tip', 'bit', (CX, -.95, 0), model=True); return f


# ================================================================================================ street furniture
def eye9(f, *a, **k):
    """An eye with clean, deep lids."""
    f.eye(*a, **k); n, at, R, *_ = f.eyes[-1]
    for p in f.parts:
        if p.name in ('lid' + n[3:],): p.mesh = p.mesh.warp(lambda V: at + ((V - at) @ R * (1.01, 1.01, 1.075)) @ R.T)
    plainlid(f, n)


@scene
def trafficlight():
    """A traffic light with opinions. Three eyes, one body, a pink ring round whichever is not green: shoot it."""
    Y = 2.62; f = T('trafficlight', 3.4, 'red yellow green hit blink', tex=1024, tris=(1500, 6000), height=3.4, radius=.35, accent='#ff2a86', show=dict(close=dict(yaw=20, pitch=2, zoom=2.4, at=(0, Y, .1)), more=[dict(clip='red', t=.2, yaw=15, pitch=0, zoom=2.2, at=(0, Y, 0)), dict(clip='yellow', t=.2, yaw=15, pitch=0, zoom=2.2, at=(0, Y, 0)), dict(clip='green', t=.2, yaw=15, pitch=0, zoom=2.2, at=(0, Y, 0))]))
    f.bone('pole', 'root', (0, .20, 0)); f.bone('head', 'pole', (0, 2.05, 0)); f.bone('ringt', 'head', (0, Y, .02)); LP = dict(red=Y + .42, yellow=Y, green=Y - .42)
    for n, y in LP.items(): f.bone('l' + n, 'head', (0, y, .19)); f.bone('v' + n, 'head', (0, y + .15, .20))
    f.bone('armL', 'pole', (-.06, 1.62, 0)); f.bone('armR', 'pole', (.06, 1.62, 0))
    f.add('foot', turned([(0, 0), (.26, 0), (.27, .02), (.27, .07), (.20, .10), (.12, .20), (.085, .26), (0, .26)], 16), 'pole', 'root', contact=.5); f.add('bolts', same([turned([(0, .06), (.030, .06), (.030, .10), (0, .11)], 6, at=(np.sin(a) * .215, 0, np.cos(a) * .215)) for a in np.arange(6) / 6 * TAU]), 'steel', 'root', line=.7, contact=.3)
    f.add('pole', pipe([(0, .20, 0), (0, .8, 0), (0, 1.4, 0), (0, 2.10, 0)], [.070, .062, .062, .070], 10, 6), 'pole', 'pole', contact=.5); f.add('bands', same([turned([(0, y), (.080, y), (.086, y + .012), (.086, y + .050), (.080, y + .062), (0, y + .062)], 12) for y in (.42, 1.95)]), 'steel', 'pole', line=.8, contact=.4)
    B = Sculpt(res=.013, zone='case', bone='head'); B.add(box((0, Y, 0), (.245, .665, .165), .09)); [B.cut(cyl((0, y, .19), .172, .10, .01, (90, 0, 0)), .01, 'dark') for y in LP.values()]; B.add(box((0, Y + .70, 0), (.18, .05, .12), .03), .02); f.sculpt('case', B, tris=760, weights='head', contact=.6)
    for n, y in LP.items():
        f.add('d' + n, globe((0, y, .125), (.158, .158, .070), 14, 7), 'd' + n, 'head', line=0, contact=.3, dens=.8); f.add('l' + n, globe((0, y, .150), (.164, .164, .085), 16, 9), 'l' + n, 'l' + n, line=.8, contact=.2, dens=1.1)
        f.add('v' + n, sheet(lambda u, v, y=y: (lambda a: np.stack([np.sin(a) * (.182 + .012 * v), y + np.cos(a) * (.182 + .012 * v) - .035 * v, .150 + .19 * v * (1 - .55 * np.abs(a) / 1.75) ], 1))(np.radians(-100 + 200 * u)), 12, 2, .016), 'visor', 'v' + n, line=.8, contact=.4)
    f.add('halo', ring((0, Y, .175), .205, .030, 26, 6, deg=(90, 0, 0)), 'hot', 'ringt', line=.8, contact=.2); f.add('hat', merge(turned([(0, Y + .72), (.075, Y + .72), (.075, Y + .80), (.045, Y + .83), (0, Y + .84)], 12), globe((0, Y + .875, 0), (.045, .045, .045), 8, 5)), 'visor', 'head', line=.8, contact=.4)
    f.add('armL', pipe([(-.05, 1.60, 0), (-.26, 1.52, .04), (-.34, 1.32, .12), (-.20, 1.24, .20)], [.036, .034, .032, .030], 7, 9), 'pole', 'armL', line=.9, contact=.5); G = Sculpt(res=.010, zone='glove', bone='armL'); G.add(ell((-.150, 1.235, .215), (.075, .060, .055))); [G.add(tube([(-.10, 1.235 + y, .225), (-.045, 1.232 + y, .250), (-.055, 1.225 + y, .205)], .022), .012) for y in (-.036, .0, .036)]; G.add(tube([(-.16, 1.27, .22), (-.13, 1.325, .235)], .023), .012); f.sculpt('gloveL', G, tris=260, weights='armL', contact=.5); f.mirror('armL', 'gloveL')
    f.coat('pole', '#ff8a3a', shade='#8a1f5a', hi='#ffe0a8', shine=.35, scuff=.4); f.coat('steel', '#c8ccff', shade='#4a48a8', hi='#ffffff', shine=.6); f.coat('case', '#3a2aa8', shade='#180c50', hi='#a8a0ff', shine=.30, glow=.08, scuff=.3); f.coat('dark', '#1e0f50', shade='#0c0428', light=0); f.coat('visor', '#ff8a3a', shade='#8a1f5a', hi='#ffe0a8', shine=.3, glow=.10, **N0); f.coat('glove', '#ffffff', shade='#9a94e0', glow=.2, **N0); pink(f, 'hot')
    for n, c, s_, h in (('red', '#ff3a2a', '#a80f3a', '#ffd0b0'), ('yellow', '#ffb81e', '#c85a1e', '#fff8c0'), ('green', '#3affa8', '#0f9a8a', '#e0fff0')): f.coat('l' + n, c, shade=s_, hi=h, shine=.5, glow=1., ao=.05, line=.6, **N0); f.coat('d' + n, s_, shade='#2a0f50', hi=c, shine=.4, glow=.45, ao=.1, solid=.2, line=.4, crease=0, **N0)

    @f.under
    def pat(t): P = t.P; m = t.at('pole'); t.fill(m * (np.abs(P[:, 0]) < .1) * (P[:, 1] > .27) * (P[:, 1] < 1.94) * (np.mod((P[:, 1] + np.arctan2(P[:, 0], P[:, 2]) * .06) / .40, 1) < .5), '#fff0d8'); h = t.at('hot'); a = np.arctan2(P[:, 1] - Y, P[:, 0]); t.fill(h * (np.mod(a / TAU * 14, 1) < .3), '#ffd0ea')

    @f.over
    def faces(t):                                                                                                                 # every lamp is an eye: a big pupil and a ring of rays
        P = t.P
        for n, y in LP.items():
            m = t.at('l' + n) * (P[:, 2] > .16); r = np.hypot(P[:, 0], P[:, 1] - y); a = np.arctan2(P[:, 1] - y, P[:, 0]); t.fill(m * t.edge(np.abs(r - .100) - .010 - .012 * np.sin(a * 14)), '#fffbe0'); t.fill(m * t.edge(r - .062), '#1a1040'); t.fill(m * t.edge(np.hypot(P[:, 0] + .024, P[:, 1] - y - .026) - .020), '#ffffff')

    def lit(p, on_, k=1.):
        for n in LP: p.size('l' + n, 1. if n == on_ else .72); p.move('l' + n, z=0 if n == on_ else -.10)
        if on_ != 'green': p.move('ringt', y=(LP[on_] if on_ in LP else Y) - Y)
        else: p.size('ringt', .002); p.move('ringt', z=-.1)

    def wait(p, t, u): s = np.sin(TAU * u); p.rot('pole', 0, 0, 1.2 * s); p.rot('head', 0, 7 * s, 2 * np.sin(TAU * u + .8)); p.size('ringt', 1 + .05 * np.sin(TAU * 2 * u)); p.rot('ringt', 0, 0, 40 * u)
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (wait(p, t, u), lit(p, 'red')))

    def red(p, t, u): s = np.sin(TAU * u); wait(p, t, u); lit(p, 'red'); p.rot('armL', 0, 0, 4 * s); p.rot('armR', 0, 0, -4 * s); p.rot('lred', 6 * s, 16 * np.sin(TAU * u + 1), 0); p.size('head', 1, 1 + .012 * s)
    f.clip('red', 2.4, loop=True, fn=red)

    def yel(p, t, u): s = np.sin(TAU * u); wait(p, t, u); lit(p, 'yellow'); p.rot('armR', 0, 0, 66 + 10 * np.sin(TAU * 3 * u)); p.rot('armL', 0, 0, -66 + 10 * np.sin(TAU * 3 * u)); p.rot('lyellow', 0, 20 * np.sin(TAU * 2 * u), 0); p.move('head', y=.012 * abs(np.sin(TAU * 3 * u)))
    f.clip('yellow', 1.6, loop=True, fn=yel)

    def grn(p, t, u): s = np.sin(TAU * u); b = abs(np.sin(TAU * u)); lit(p, 'green'); p.rot('pole', 0, 0, 3 * s); p.rot('head', 0, 0, -8 * s); p.move('head', y=.05 * b); p.rot('armL', -120 - 14 * s, 0, -26); p.rot('armR', -120 + 14 * s, 0, 26); p.size('lgreen', 1 + .06 * b)
    f.clip('green', 1.0, loop=True, fn=grn)

    def blk(p, t, u): lit(p, 'yellow'); k = 1. if u < .5 else .72; p.size('lyellow', k); p.move('lyellow', z=0 if u < .5 else -.10); p.rot('head', 0, 0, 2 * np.sin(TAU * u))
    f.clip('blink', .8, loop=True, fn=blk)

    def hit_(p, t, u): lit(p, 'red'); q = np.exp(-t * 7) * np.sin(t * 34) * ramp(t, 0, .03) * (1 - ramp(t, .4, .5)); p.rot('pole', -6 * q); p.rot('head', -20 * q, 0, 9 * q); p.size('ringt', 1 + .5 * bump(t, 0, .25)); p.size('lred', 1 + .16 * bump(t, .02, .2))
    f.clip('hit', .5, fn=hit_, events=dict(clack=.05)); f.point('lamp', 'head', (0, Y, .30), model=True); f.point('target', 'ringt', (0, Y, .22), model=True); return f


def drum9(f):
    """The washing machine's own parts, shared by the machine and its flying door."""
    f.add('rim', turned([(0, .260), (.235, .260), (.262, .272), (.262, .300), (.235, .318), (.190, .318), (.172, .300), (0, .296)], 24, at=(0, .52, 0), axis=(0, 0, 1)), 'chrome', 'door', line=1., contact=.5); f.add('glass', turned([(0, .285), (.180, .292), (.130, .322), (.070, .340), (0, .345)], 20, at=(0, .52, 0), axis=(0, 0, 1)), 'glass', 'pane', line=.8, contact=.3); f.add('latch', rounded((.060, .110, .050), .014, at=(.285, .52, .285)), 'chrome', 'door', line=.8, contact=.4)
    f.coat('chrome', '#d4d8ff', shade='#4a48b0', hi='#ffffff', shine=.7, glow=.06, **N0); f.coat('glass', '#3ad0f0', shade='#1a4ab0', hi='#ffffff', shine=.8, glow=.35, **N0)


@scene
def washer():
    """A washing machine that eats socks and spits its door."""
    f = T('washer', 1.1, 'spin hit throw open', tris=(1500, 6000), height=1.12, radius=.48, accent='#3ad0f0', show=dict(close=dict(yaw=28, pitch=12, zoom=1.15), more=[dict(clip='open', t=.3, yaw=22, pitch=8, zoom=1.2), dict(clip='throw', t=.20, yaw=40, pitch=8, zoom=1.0), dict(clip='hit', t=.10, yaw=20, pitch=8, zoom=1.0)], strip=(28, 8)))
    f.bone('body', 'root', (0, .05, 0)); f.bone('door', 'body', (0, .52, .28)); f.bone('pane', 'door', (0, .52, .28)); f.bone('drum', 'body', (0, .52, .10)); f.bone('lip', 'body', (0, 1.02, .10))
    for s, q in ((-1, 'L'), (1, 'R')): f.bone('foot' + q, 'root', (s * .28, .03, 0))
    B = Sculpt(res=.012, zone='coat', bone='body'); B.add(box((0, .52, 0), (.40, .46, .285), .06)); B.add(box((0, .935, .015), (.405, .075, .290), .03), .006, 'panel'); B.cut(cyl((0, .52, .22), .215, .30, .01, (90, 0, 0)), .008, 'dark'); f.sculpt('box', B, tris=900, weights='body', contact=.6)
    f.add('feet', same([turned([(0, 0), (.055, 0), (.060, .015), (.050, .05), (.040, .09), (0, .09)], 9, at=(s * .29, 0, z)) for s in (-1, 1) for z in (-.18, .18)]), 'rubber', 'body', line=.8, contact=.5); f.add('drum', turned([(0, -.04), (.200, -.02), (.212, .285), (.200, .285), (.185, -.01), (0, -.03)], 18, at=(0, .52, 0), axis=(0, 0, 1)), 'drumc', 'drum', line=0, contact=.3)
    f.add('wash', merge(*[globe((np.cos(a) * r, .52 + np.sin(a) * r, .13), (s, s * .8, .06), 8, 5).zoned(z) for a, r, s, z in ((.4, .11, .085, 'sock'), (2.3, .10, .080, 'mint'), (4.2, .10, .088, 'foam'), (5.4, .12, .060, 'mint'))]), 'foam', 'drum', line=.7, contact=.3); drum9(f)
    f.add('sock', pipe([(.02, .40, .26), (.03, .385, .36), (.03, .30, .40), (.03, .19, .40), (.05, .145, .43), (.09, .135, .49)], [.045, .048, .046, .046, .050, .036], 8, 10, flat=.7, up=(0, 0, 1)), 'sock', 'body', line=.8, contact=.3)
    for n, x in (('eyeL', -.235), ('eyeR', .235)): eye9(f, n, (x, .940, .285), .076, 'body', deg=(0, 0, 0), flat=.75, iris='#ff8a2a', pupil=.42, irisr=.66, white='#fffdf0', lid='#7af0e0', lidopen=24 if x < 0 else 40, lidtilt=0, glow=.8, both=False, n=13, dens=1.4)
    f.add('dial', merge(turned([(0, .30), (.052, .30), (.056, .310), (.050, .345), (0, .350)], 14, at=(0, .94, 0), axis=(0, 0, 1)), rounded((.016, .060, .012), .004, at=(0, .955, .352))), 'chrome', 'lip', line=.8, contact=.4); f.add('suds', same([globe(q, (r, r, r), 8, 5) for q, r in (((-.30, 1.02, -.05), .070), ((-.20, 1.04, .02), .052), ((-.34, 1.00, .06), .045), ((.28, 1.01, -.10), .058), ((.36, .99, -.04), .040))]), 'foam', 'body', line=.8, contact=.3)
    f.coat('coat', '#fff4ec', shade='#a884d8', hi='#ffffff', shine=.35, glow=.12, grime=.1, scuff=.3); f.coat('panel', '#22c8c0', shade='#12508a', hi='#d0fff4', shine=.3, glow=.10, **N0); f.coat('dark', '#1e0f50', shade='#0c0428', light=0); f.coat('rubber', '#3a2a78', shade='#160c40', **N0); f.coat('drumc', '#8a88e8', shade='#2a1f7a', hi='#e0e0ff', shine=.4, **N0); f.coat('foam', '#ffffff', shade='#a8c0ff', glow=.45, ao=.4, **N0); f.coat('sock', '#ff5a3a', shade='#9a1a5a', hi='#ffd8b0', glow=.10, **N0); f.coat('mint', '#4affc0', shade='#149a9a', glow=.2, **N0)

    @f.under
    def pat(t): P = t.P; s = t.at('sock'); t.fill(s * (np.mod(P[:, 1] / .052, 1) < .42), '#fff0d8'); g = t.at('glass'); r = np.hypot(P[:, 0], P[:, 1] - .52); a = np.arctan2(P[:, 1] - .52, P[:, 0]); t.fill(g * (np.abs(np.mod(a / TAU * 3 + r * 5, 1) - .5) < .13), '#d0fbff'); d = t.at('drumc'); t.fill(d * (np.hypot(np.mod(P[:, 0], .06) - .03, np.mod(P[:, 1], .06) - .03) < .012), '#2a1f7a'); c = t.at('coat'); t.fill(c * t.line(np.maximum(np.abs(P[:, 0]) - .33, np.abs(P[:, 1] - .50) - .345), .005) * (P[:, 2] > .2), '#c8b0f0')

    @f.over
    def ink(t): [flat(f, t, e, '#7af0e0', lines=()) for e in ('eyeL', 'eyeR')]

    def look_(p, a, b=0): [p.rot('eye' + q, -b, a) for q in 'LR']

    def nodoor(p): p.size('door', .002); p.move('door', z=-.2)
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (p.rot('drum', 0, 0, 14 * wave(u)), p.rot('pane', 0, 0, 14 * wave(u)), look_(p, 16 * wave(u, 1, .1)), [p.rot('lid' + q, 60 * bump(u, .3, .38)) for q in 'LR'], p.size('body', 1, 1 + .008 * wave(u, 2)), p.rot('lip', 0, 0, 20 * wave(u))))

    def spin(p, t, u): s, c = np.sin(TAU * u), np.cos(TAU * u); p.rot('drum', 0, 0, -360 * u); p.rot('pane', 0, 0, -360 * u); p.rot('body', 2.5 * np.sin(TAU * 2 * u), 0, 3.5 * s); p.move('body', x=.012 * c, y=.014 * abs(np.sin(TAU * 2 * u))); [p.rot('eye' + q, 18 * s, 18 * c) for q in 'LR']; p.rot('lip', 0, 0, -360 * u); p.size('door', 1 + .02 * np.sin(TAU * 4 * u))
    f.clip('spin', .6, loop=True, fn=spin)
    f.clip('hit', .4, fn=lambda p, t, u: (p.squash('body', 1 - .14 * np.exp(-t * 9) * np.cos(t * 34) * ramp(t, 0, .03) * (1 - ramp(t, .3, .4))), p.rot('body', -7 * bump(t, 0, .3)), [p.rot('lid' + q, 60 * bump(t, .02, .3)) for q in 'LR']))

    def thr(p, t, u):
        k = key(t, (0, 0), (.16, 1, 'ease'), (.22, -1.1, 'in'), (.40, .3, 'out'), (.7, 0)); p.rot('body', -13 * k); p.squash('body', 1 - .12 * k); p.rot('drum', 0, 0, -900 * u); look_(p, 0, -8 * k); [p.rot('lid' + q, 24 * ramp(t, 0, .1) * (1 - ramp(t, .4, .7))) for q in 'LR']
        if t < .22: p.size('door', 1 + .16 * ramp(t, 0, .16)); p.rot('door', 0, 0, 8 * np.sin(t * 90) * ramp(t, .05, .16))
        else: nodoor(p)
    f.clip('throw', .7, fn=thr, events=dict(fire=.22)); f.clip('open', 1.6, loop=True, fn=lambda p, t, u: (nodoor(p), p.rot('drum', 0, 0, 20 * wave(u)), look_(p, 20 * wave(u, 1), -6), p.rot('body', 2 * wave(u, 1)), [p.rot('lid' + q, -10 + 60 * bump(u, .5, .6)) for q in 'LR'])); f.point('door', 'body', (0, .52, .36), model=True); f.point('top', 'body', (0, 1.02, 0), model=True); return f


@scene
def washerdoor():
    """The door of the washing machine, in flight: glass first."""
    f = Prop('washerdoor', 'DOOR', 'It was open anyway.', kind='shot', floor=F9, size=.54, height=.54, radius=.27, pen=.0036, outline=.7, pitch=6, tris=(200, 900), tex=512, show=dict(close=dict(yaw=30, pitch=10, zoom=1.2)))
    f.bone('root', None, (0, 0, 0)); f.bone('door', 'root', (0, 0, 0)); mv = (0, -.52, -.300)
    f.add('rim', turned([(0, .260), (.235, .260), (.262, .272), (.262, .300), (.235, .318), (.190, .318), (.172, .300), (0, .296)], 18, at=(0, 0, -.300), axis=(0, 0, 1)), 'chrome', 'door', line=1., contact=.5); f.add('glass', turned([(0, .284), (.176, .284), (.182, .290), (.178, .300), (.130, .322), (.070, .340), (0, .345)], 16, at=(0, 0, -.300), axis=(0, 0, 1)), 'glass', 'door', line=.8, contact=.3); f.add('latch', rounded((.060, .110, .050), .014, at=(.285, 0, -.015)), 'chrome', 'door', line=.8, contact=.4)
    f.coat('chrome', '#d4d8ff', shade='#4a48b0', hi='#ffffff', shine=.7, glow=.10, **N0); f.coat('glass', '#3ad0f0', shade='#1a4ab0', hi='#ffffff', shine=.8, glow=.45, **N0)

    @f.under
    def pat(t): P = t.P; g = t.at('glass'); r = np.hypot(P[:, 0], P[:, 1]); a = np.arctan2(P[:, 1], P[:, 0]); t.fill(g * (np.abs(np.mod(a / TAU * 3 + r * 5, 1) - .5) < .13), '#d0fbff')
    f.clip('idle', .4, loop=True, fn=lambda p, t, u: p.rot('door', 6 * wave(u), 0, 360 * u)); return f


@scene
def tank():
    """A small water tank on a roof. Sit down behind it: it is a drum."""
    f = T('tank', 1.2, 'yours hit deep', tris=(900, 6000), height=.80, radius=.60, accent='#3affc0', show=dict(close=dict(yaw=25, pitch=28, zoom=1.2, at=(0, .6, 0)), more=[dict(clip='yours', t=.3, yaw=25, pitch=24, zoom=1.0), dict(clip='hit', t=.06, yaw=20, pitch=10, zoom=1.0), dict(clip='deep', t=.10, yaw=20, pitch=10, zoom=1.0)]))
    f.bone('body', 'root', (0, .20, 0)); f.bone('head', 'body', (0, .785, 0)); f.bone('rim', 'body', (0, .75, 0))
    f.add('legs', merge(*[pipe([(s * .40, 0, z * .40), (s * .36, .24, z * .36)], [.050, .042], 7, 2, cap='flat') for s in (-1, 1) for z in (-1, 1)] + [pipe([(s * .38, .11, -.38), (s * .38, .11, .38)], .018, 5, 2) for s in (-1, 1)] + [pipe([(-.38, .11, z * .38), (.38, .11, z * .38)], .018, 5, 2) for z in (-1, 1)]), 'steel', 'root', line=.9, contact=.5)
    f.add('barrel', turned([(0, .20), (.50, .20), (.525, .215), (.545, .34), (.560, .46), (.560, .58), (.550, .70), (.535, .745), (0, .745)], 26), 'wood', 'body', contact=.5); f.add('hoops', same([turned([(0, y), (r, y), (r + .014, y + .008), (r + .014, y + .040), (r, y + .048), (0, y + .048)], 26) for y, r in ((.27, .542), (.56, .564))]), 'steel', 'body', line=.8, contact=.4)
    f.add('rim', turned([(0, .735), (.575, .735), (.590, .748), (.590, .785), (.575, .802), (.532, .802), (.522, .774), (0, .772)], 28), 'mint', 'rim', line=1., contact=.4); f.add('skin', turned([(0, .775), (.525, .775), (.525, .792), (.40, .797), (0, .800)], 28), 'skin', 'head', line=.7, contact=.3); f.add('lugs', same([merge(rounded((.050, .110, .040), .012, at=(0, .705, .582)), pipe([(0, .755, .592), (0, .655, .592)], .012, 5, 2)).at(deg=(0, np.degrees(a), 0)) for a in np.arange(8) / 8 * TAU + .2]), 'brass', 'body', line=.8, contact=.4)
    f.add('tap', merge(pipe([(0, .33, .54), (0, .33, .64), (0, .28, .66)], [.028, .028, .032], 8, 6, cap='flat'), rounded((.11, .022, .022), .008, at=(0, .375, .61))), 'brass', 'body', line=.8, contact=.4); f.add('drop', globe((0, .225, .66), (.022, .034, .022), 8, 6), 'water', 'body', line=.6, contact=0)
    f.coat('wood', '#ff7a4a', shade='#7a1a5a', hi='#ffd8a0', shine=.10, scuff=.4); f.coat('steel', '#8a80ff', shade='#2a1a80', hi='#e0dcff', shine=.5); f.coat('mint', '#3affc0', shade='#12a08a', hi='#f0fff8', shine=.4, glow=.7, ao=.2, **N0); f.coat('skin', '#fff4dc', shade='#c08ad0', hi='#ffffff', glow=.20, **N0); f.coat('brass', '#ffb42a', shade='#a8481c', hi='#fff0a8', shine=.6, glow=.08, **N0); f.coat('water', '#5ae0ff', shade='#1a7ad0', hi='#ffffff', glow=.5, shine=.6, **N0)

    @f.under
    def pat(t): P = t.P; r = np.hypot(P[:, 0], P[:, 2]); a = np.arctan2(P[:, 0], P[:, 2]); s = t.at('skin'); t.fill(s * t.edge(np.abs(r - .36) - .012), '#3ad0c0'); t.fill(s * t.edge(np.abs(r - .18) - .055 - .030 * np.cos(a * 8)), '#ff9a5a'); t.fill(s * t.edge(r - .055), '#3ad0c0'); w = t.at('wood'); t.fill(w * (np.mod(a / TAU * 26, 1) < .07), '#7a1a5a'); t.fill(w * (np.mod(np.floor(a / TAU * 26), 3) == 0) * .5, '#ff9a5a')

    def boom(p, t, k, d): q = k * np.exp(-t * d) * np.cos(t * 60); p.size('head', 1, 1, 1); p.move('head', y=-.030 * q); p.squash('body', 1 - .05 * q); p.size('rim', 1 + .03 * abs(q))
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: p.squash('body', 1 + .004 * wave(u)))

    def yours(p, t, u): b = np.exp(-u * 5) if u < .98 else np.exp(-u * 5) + (u - .98) / .02; p.size('rim', 1 + .055 * b, 1 + .5 * b, 1 + .055 * b); p.move('body', y=.012 * b)
    f.clip('yours', .5, loop=True, fn=yours); f.clip('hit', .5, fn=lambda p, t, u: boom(p, t, ramp(t, 0, .015) * (1 - ramp(t, .4, .5)), 9)); f.clip('deep', .7, fn=lambda p, t, u: (boom(p, t, 1.9 * ramp(t, 0, .015) * (1 - ramp(t, .55, .7)), 6), p.move('body', y=.03 * bump(t, .02, .22)))); f.point('top', 'head', (0, .80, 0), model=True); return f


@scene
def rope2():
    """The yellow rope one steers with. Origin at the top."""
    f = T('rope2', 2.0, 'pull held', tex=512, tris=(300, 1500), height=2.0, radius=.12, accent='#ffd61a', show=dict(close=dict(yaw=20, pitch=4, zoom=4.0, at=(0, -1.75, 0)), more=[dict(clip='held', t=.1, yaw=20, pitch=4, zoom=1.), dict(clip='pull', t=.12, yaw=20, pitch=4, zoom=1.)]))
    f.bone('r1', 'root', (0, -.10, 0)); f.bone('r2', 'r1', (0, -.75, 0)); f.bone('grip', 'r2', (0, -1.45, 0))
    f.add('rope', pipe([(0, 0, 0), (0, -.4, .003), (0, -.8, 0), (0, -1.2, .003), (0, -1.52, 0)], .026, 8, 17, cap='flat'), 'yellow', Chain(['r1', 'r2', 'grip'], (0, -1.9, 0)), line=.8, contact=.3); f.add('hold', turned([(0, -1.90), (.040, -1.90), (.052, -1.885), (.052, -1.860), (.036, -1.840), (.040, -1.78), (.036, -1.74), (.040, -1.70), (.036, -1.66), (.040, -1.62), (.036, -1.58), (.052, -1.565), (.052, -1.54), (.034, -1.52), (0, -1.52)], 12), 'orange', 'grip', line=.8, contact=.4)
    f.add('knot', merge(globe((0, -1.945, 0), (.052, .045, .052), 9, 6), *[pipe([(np.sin(a) * .02, -1.97, np.cos(a) * .02), (np.sin(a) * .045, -2.0, np.cos(a) * .045), (np.sin(a) * .05, -2.05, np.cos(a) * .05)], [.016, .015, .008], 5, 4) for a in np.arange(6) / 6 * TAU]), 'yellow', 'grip', line=.8, contact=.4); f.add('cap', turned([(0, -.09), (.045, -.09), (.050, -.075), (.050, -.02), (.040, 0), (0, 0)], 12), 'steel', 'root', line=.8, contact=.4)
    yellow(f, 'yellow'); f.coat('orange', '#ff7a2a', shade='#9a2a4a', hi='#ffe0a8', shine=.35, glow=.12, **N0); f.coat('steel', '#a8a0f0', shade='#3a2a90', hi='#ffffff', shine=.5, **N0)

    @f.under
    def pat(t): P = t.P; m = t.at('yellow'); a = np.arctan2(P[:, 0], P[:, 2]) / TAU; t.fill(m * (np.mod(P[:, 1] / .055 + a, 1) < .20), '#e0701a')
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (p.rot('r1', 0, 0, 2.2 * wave(u)), p.rot('r2', 0, 0, 2.6 * wave(u, 1, -.12)), p.rot('grip', 0, 0, 3 * wave(u, 1, -.24)))); f.clip('pull', .5, fn=lambda p, t, u: (lambda q: (p.move('r1', y=-.16 * q), p.move('grip', y=-.05 * q), p.rot('r2', 0, 0, 5 * np.sin(t * 40) * bump(t, .15, .5))))(key(t, (0, 0), (.12, 1, 'out'), (.30, -.15, 'ease'), (.5, 0))))
    f.clip('held', .6, loop=True, fn=lambda p, t, u: (p.move('r1', y=-.05 + .006 * wave(u, 2)), p.rot('r2', 0, 0, .8 * wave(u, 2)))); f.point('grip', 'grip', (0, -1.71, 0), model=True); return f


@scene
def plug():
    """A mains plug as big as a dog, and it has been waiting for this."""
    CX = -.24; f = Prop('plug', 'THE PLUG', 'Two teeth. One purpose.', kind='hand', floor=F9, size=.95, height=.60, radius=.20, need='wiggle in', light=(-.35, .62, -.70), pen=.0026, accent='#7a5aff', outline=.8, pitch=6.5, open_=.85, fps=40, tris=(2000, 7000), tex=1024,
             show=dict(eyes=[('idle', 0, 1), ('wiggle', .2, 1)], eye=dict(at=(.24, -.26, .46), deg=(-16, 0, 0), fov=84, target=(CX, 0, 1.)), close=dict(yaw=200, pitch=26, zoom=1.7, at=(CX, .02, 0)), more=[dict(yaw=30, pitch=12, zoom=1.2, at=(CX, 0, .1)), dict(clip='wiggle', t=.2, yaw=205, pitch=20, zoom=1.2, at=(CX, 0, 0)), dict(clip='in', t=.16, yaw=60, pitch=14, zoom=1.2, at=(CX, 0, .1))], strip=(205, 24)))
    f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (CX, 0, 0)); f.bone('nose', 'body', (CX, 0, .14)); f.bone('cord', 'body', (CX, -.02, -.16)); f.bone('cord1', 'cord', (CX, -.10, -.30)); f.bone('cord2', 'cord1', (CX, -.26, -.36))
    B = Sculpt(res=.0070, zone='coat', bone='body'); B.add(lathe((CX, 0, 0), [(0, -.175), (.060, -.175), (.085, -.150), (.120, -.090), (.150, -.02), (.160, .06), (.160, .150), (0, .150)], .018, (90, 0, 0))); [B.groove(cyl((CX, 0, z), .3, .0001, 0, (90, 0, 0)), .005, .005) for z in ()]; B.welt(plane((0, 0, 1), .075), .007, .009); f.sculpt('body', B, tris=900, weights='body', contact=.6)
    f.add('face', turned([(0, .135), (.150, .135), (.164, .146), (.164, .168), (.150, .180), (0, .184)], 22, at=(CX, 0, 0), **Z), 'dark', 'nose', contact=.5); f.add('pins', same([merge(turned([(0, .17), (.030, .17), (.030, .235), (0, .235)], 10, at=(CX + s * .068, 0, 0), **Z), turned([(0, .23), (.0235, .23), (.0235, .400), (.016, .425), (0, .430)], 10, at=(CX + s * .068, 0, 0), **Z)) for s in (-1, 1)]), 'brass', 'nose', dens=1.1, contact=.4)
    for n, x, o in (('eyeL', CX - .062, 26), ('eyeR', CX + .062, 14)): eye9(f, n, (x, .108, -.045), .052, 'body', deg=(-38, 180, 0), iris='#ffc02a', pupil=.40, irisr=.66, white='#fffdf0', lid='#b08aff', lidopen=o, lidtilt=0, glow=.75, both=False, n=13, dens=1.4)
    f.add('smile', pipe([(CX - .062, .052, -.142), (CX - .035, .022, -.166), (CX, .010, -.172), (CX + .035, .022, -.166), (CX + .062, .052, -.142)], [.008, .013, .014, .013, .008], 6, 9), 'dark', 'body', contact=.4, line=.6)
    f.add('grips', same([merge(turned([(0, -.058), (.0205, -.058), (.0240, -.050), (.0215, -.036), (.0235, -.020), (.0210, -.004), (.0235, .012), (.0215, .028), (.0240, .046), (.0205, .054), (0, .054)], 12, at=(x, 0, 0))) for x in (CX * 2, 0)]), 'yellow', 'root', dens=1.1, contact=.4)
    f.add('bows', same([pipe([(CX + s * .135, .050, .02), (CX + s * .205, .078, .012), (CX + s * .240, .054, 0), (CX + s * .240, -.054, 0), (CX + s * .205, -.078, .012), (CX + s * .135, -.050, .02)], .0145, 7, 12, up=(0, 0, 1)) for s in (-1, 1)]), 'steel', 'body', contact=.5)
    f.add('boot', same([ring((CX, -.004, z), r, .012, 14, 5, (90, 0, 0)) for z, r in ((-.170, .050), (-.195, .042), (-.218, .036))]), 'dark', 'cord', contact=.4, line=.8); f.add('cord', pipe([(CX, 0, -.16), (CX, -.03, -.25), (CX, -.12, -.32), (CX, -.26, -.36), (CX, -.42, -.36)], .021, 8, 13), 'cord', Chain(['cord', 'cord1', 'cord2'], (CX, -.44, -.36)), contact=.4, line=.9)
    f.coat('coat', '#7a5aff', shade='#2a1290', hi='#d8c8ff', shine=.35, scuff=.4); f.coat('dark', '#2a1a6a', shade='#120a3a', hi='#8a80ff', shine=.3, **N0); f.coat('brass', '#ffc04a', shade='#a8481c', hi='#fffbd0', shine=.8, glow=.15, **N0); yellow(f, 'yellow'); f.coat('steel', '#c8ccff', shade='#4a48a8', hi='#ffffff', shine=.6, **N0); f.coat('cord', '#ff7a2a', shade='#8a1f5a', hi='#ffe0a8', shine=.2, **N0)

    @f.under
    def pat(t): P = t.P; m = t.at('cord'); t.fill(m * (np.mod((P[:, 1] + P[:, 2]) / .05, 1) < .3), '#fff0d8'); y = t.at('yellow'); t.fill(y * (np.mod(P[:, 1] / .0174 + .2, 1) < .12), '#e0701a'); c = t.at('coat'); a = np.arctan2(P[:, 0] - CX, P[:, 1]); t.fill(c * (P[:, 2] > .082) * (np.mod(a / TAU * 12, 1) < .5), '#a890ff')

    @f.over
    def ink(t): [flat(f, t, e, '#b08aff', lines=()) for e in ('eyeL', 'eyeR')]
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: (p.rot('cord', 4 * wave(u), 6 * wave(u, 1, .2), 0), p.rot('cord2', 6 * wave(u, 1, .3)), [p.rot('lid' + q, -62 * bump(u, .5, .57)) for q in 'LR'], [p.rot('eye' + q, 0, 12 * wave(u, 1, .1), 0) for q in 'LR'], p.size('body', 1 + .008 * wave(u))))
    f.clip('wiggle', .6, loop=True, fn=lambda p, t, u: (p.rot('body', 2 * wave(u, 2), 7 * wave(u), 9 * wave(u, 1, .25)), p.rot('nose', 0, 0, -6 * wave(u)), p.rot('cord', 10 * wave(u, 1, .4), 14 * wave(u, 1, .3), 0), p.rot('cord1', 0, 12 * wave(u, 1, .5), 0), [p.rot('lid' + q, 18) for q in 'LR'], [p.rot('eye' + q, 20 * wave(u, 1, .25), 20 * wave(u), 0) for q in 'LR']))

    def inn(p, t, u): k = key(t, (0, 0), (.06, -.4, 'ease'), (.12, 1, 'in'), (.20, .8, 'out'), (.5, 0)); p.move('body', z=.085 * k); p.size('body', 1 + .10 * max(k, 0), None, 1 - .14 * max(k, 0)); z = bump(t, .12, .46); p.rot('body', 0, 0, 3 * np.sin(t * 110) * z); [p.rot('lid' + q, 26 * z - 60 * bump(t, 0, .13)) for q in 'LR']; [p.rot('eye' + q, 0, 0, 0) for q in 'LR']; p.rot('cord', 26 * z * np.sin(t * 60), 20 * z * np.cos(t * 50), 0)
    f.clip('in', .5, fn=inn, events=dict(spark=.12)); f.point('gripL', 'root', (CX * 2, 0, 0), model=True); f.point('gripR', 'root', (0, 0, 0), model=True); f.point('tip', 'nose', (CX, 0, .43), model=True); return f


@scene
def outlet():
    """The hole for the plug: a socket on a wall that has seen everything and is still surprised."""
    f = T('outlet', 1.1, 'lit bite', tris=(900, 6000), height=1.1, radius=.55, accent='#3affc0', show=dict(close=dict(yaw=20, pitch=6, zoom=1.2, at=(0, 0, .1)), more=[dict(clip='lit', t=.2, yaw=15, pitch=4, zoom=1.0, at=(0, 0, 0)), dict(clip='bite', t=.14, yaw=25, pitch=4, zoom=1.0, at=(0, 0, 0)), dict(clip='bite', t=.02, yaw=-25, pitch=4, zoom=1.0, at=(0, 0, 0))], strip=(20, 4)))
    HY = -.17; f.bone('body', 'root', (0, 0, .02)); f.bone('lip', 'body', (0, HY, .12)); f.bone('lamp', 'body', (0, HY, .06))
    B = Sculpt(res=.012, zone='coat', bone='body'); B.add(box((0, 0, .055), (.52, .52, .060), .05)).add(cyl((0, HY, .10), .285, .10, .02, (90, 0, 0)), .03).cut(cyl((0, HY, .16), .225, .20, .01, (90, 0, 0)), .012, 'hole'); f.sculpt('plate', B, tris=950, weights='body', contact=.6)
    f.add('lip', ring((0, HY, .155), .255, .040, 26, 8, (90, 0, 0)), 'mint', 'lip', contact=.4, line=1.); f.add('slots', same([turned([(0, 0), (.040, 0), (.040, .012), (0, .012)], 10, at=(s * .068, HY, .062), **Z) for s in (-1, 1)]), 'black', 'body', contact=.5, line=.6); f.add('ground', same([rounded((.050, .030, .050), .008, at=(0, HY + s * .205, .10)) for s in (-1, 1)]), 'brass', 'body', line=.7, contact=.4)
    f.add('screws', same([merge(turned([(0, 0), (.038, 0), (.036, .014), (0, .018)], 10, at=(x, y, .112), **Z), rounded((.050, .010, .008), .002, at=(x, y, .131), deg=(0, 0, 32))) for x in (-.44, .44) for y in (-.44, .44)]), 'brass', 'body', line=.7, contact=.4)
    for n, x in (('eyeL', -.21), ('eyeR', .21)): eye9(f, n, (x, .270, .110), .125, 'body', deg=(4, 0, 0), flat=.70, iris='#7a5aff', pupil=.36, irisr=.60, white='#fffdf0', lid='#ffb46a', lidopen=44, lidtilt=0, glow=.8, both=False, n=14, dens=1.3); f.bone('brow' + n[3:], 'body', (x, .43, .13)); f.add('brow' + n[3:], pipe([(x - .10, .420, .125), (x, .455, .135), (x + .10, .420, .125)], [.014, .024, .014], 7, 7), 'black', 'brow' + n[3:], line=.8, contact=.4)
    f.coat('coat', '#ffe2b8', shade='#b86a9a', hi='#ffffff', shine=.35, glow=.12, scuff=.3); f.coat('hole', '#4a1a7a', shade='#1e0a44', light=.1, glow=.12); f.coat('black', '#2a1a6a', shade='#120a3a', hi='#8a80ff', shine=.3, **N0); f.coat('mint', '#3affc0', shade='#12a08a', hi='#f0fff8', shine=.4, glow=.75, ao=.2, **N0); f.coat('brass', '#ffb42a', shade='#a8481c', hi='#fff0a8', shine=.6, glow=.08, **N0)

    @f.under
    def pat(t): P = t.P; c = t.at('coat'); t.fill(c * t.line(np.maximum(np.abs(P[:, 0]), np.abs(P[:, 1])) - .465, .006) * (P[:, 2] > .08), '#ff9a6a'); [t.fill(c * t.edge(np.hypot(P[:, 0] - s * .40, P[:, 1] + .06) - .060) * (P[:, 2] > .08), '#ffb08a') for s in (-1, 1)]

    @f.over
    def ink(t): [flat(f, t, e, '#ffb46a', lines=()) for e in ('eyeL', 'eyeR')]

    def breathe(p, u, k): p.size('lip', 1 + k * wave(u), None, 1); [p.rot('lid' + q, 86 * bump(u, .6, .68)) for q in 'LR']; [p.rot('eye' + q, -6 * wave(u, 1, .2), 14 * wave(u, 1), 0) for q in 'LR']
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: breathe(p, u, .02)); f.clip('lit', 1.0, loop=True, fn=lambda p, t, u: (p.size('lip', 1.05 + .06 * wave(u, 2), None, 1.2 + .3 * wave(u, 2)), [p.move('brow' + q, y=.03 + .01 * wave(u, 2)) for q in 'LR'], [p.rot('lid' + q, -14) for q in 'LR'], [p.rot('eye' + q, 14, 0, 0) for q in 'LR'], p.rot('body', 0, 0, 1.2 * wave(u))))

    def bite(p, t, u): k = key(t, (0, 0), (.08, -.6, 'ease'), (.13, 1, 'in'), (.5, 1)) * (1 - ramp(t, .38, .5)); p.size('lip', 1 - .16 * k, None, 1 + .5 * max(k, 0)); q = bump(t, .12, .42); p.rot('body', 0, 0, 3 * np.sin(t * 100) * q); [p.move('brow' + s, y=.05 * q) for s in 'LR']; [p.rot('lid' + s, -18 * q) for s in 'LR']; spin = t / .2; [p.rot('eye' + s, 20 * q * np.sin(TAU * spin), 20 * q * np.cos(TAU * spin), 0) for s in 'LR']
    f.clip('bite', .5, fn=bite); f.point('hole', 'body', (0, HY, .16), model=True); return f


# ================================================================================================ four cars nobody will ever find again
def car9(id, L, W, col, body, wheels, eyes, smile, extra=None, wr=.30, tex=1024, lidc=None, frown=0.):
    """A parked car with a face: headlights are eyes, the bumper is the mouth. body(S) builds the sculpt; wheels = z front, z rear."""
    f = T(id, L, 'drive honk crash', tex=tex, tris=(1500, 6000), height=2.0, radius=W * .7, show=dict(views=((0, 2), (32, 10), (90, 4), (180, 4)), close=dict(yaw=28, pitch=12, zoom=1.35, at=(0, .8, .5)), more=[dict(clip='honk', t=.12, yaw=30, pitch=8, zoom=1.0), dict(clip='crash', t=.08, yaw=60, pitch=8, zoom=1.0), dict(clip='drive', t=.1, yaw=-40, pitch=24, zoom=1.0)], strip=(40, 8)))
    f.bone('body', 'root', (0, .45, 0)); x = W * .5 - .06; mz = smile[2]; f.bone('jaw', 'body', (0, smile[1], mz - .3))
    for e, z in zip('FB', wheels):
        for s, q in ((-1, 'L'), (1, 'R')): f.bone('w' + e + q, 'root', (s * x, wr, z))
    S_ = Sculpt(res=max(.016, L * .0052), zone='coat', bone='body'); body(S_)
    for z in wheels: S_.pair(cyl((-W * .5, wr + .02, z), wr * 1.22, .50, .02, (0, 0, 90)), .02, 'dark', op=1) if False else [S_.cut(cyl((s * W * .5, wr + .02, z), wr * 1.22, .50, .02, (0, 0, 90)), .02, 'dark') for s in (-1, 1)]
    f.sculpt('shell', S_, tris=1500, weights='body', contact=.6)
    f.add('wFL', turned([(0, -.090), (wr * .50, -.090), (wr * .56, -.110), (wr * .86, -.115), (wr * .97, -.085), (wr, -.03), (wr, .03), (wr * .97, .085), (wr * .86, .115), (0, .100)], 16, at=(-x, wr, wheels[0]), axis=(1, 0, 0), zones=['hub'] + ['tire'] * 8), 'tire', 'wFL', line=1., contact=.5); f.again('wFL', 'wBL', 'wBL', pos=(0, 0, wheels[1] - wheels[0])); f.mirror('wFL'); f._copy(f.get('wFL'), 'wBR', lambda m: m.at(pos=(0, 0, wheels[1] - wheels[0])).flip(), True).weights = 'wBR'
    ex, ey, ez, er = eyes; lc = lidc or col[0]; eye9(f, 'eyeL', (-ex, ey, ez), er, 'body', deg=(0, -4, 0), flat=.8, iris='#ffb42a', pupil=.42, irisr=.68, white='#fffbe0', lid=lc, lidopen=22, lidtilt=0, glow=.85, n=14, dens=1.3); f.add('ringsL', ring((-ex, ey, ez + .005), er * 1.08, er * .16, 16, 6, (88, -4, 0)), 'chrome', 'body', line=.9, contact=.4); f.mirror('ringsL')
    sx, sy, sz = smile; f.add('bumper', pipe([(-sx, sy + .10 - frown, sz - .22), (-sx * .72, sy + .02, sz - .04), (0, sy - .02 + frown, sz), (sx * .72, sy + .02, sz - .04), (sx, sy + .10 - frown, sz - .22)], .058, 7, 13, flat=1.3, up=(0, 1, 0)), 'chrome', 'jaw', line=1., contact=.5); f.add('teeth', same([rounded((.070, .10, .045), .014, at=(u * sx * .60, sy + .115, sz - .070 - .07 * u * u)) for u in (-1, -.6, -.2, .2, .6, 1)]), 'bone', 'body', line=.8, contact=.4)
    f.coat('coat', col[0], shade=col[1], hi=col[2], shine=.45, glow=.06, scuff=.45, grime=.2); f.coat('two', col[3], shade=col[4], hi='#ffffff', shine=.35, glow=.08, scuff=.4, grime=.2); f.coat('glass', '#1a6a8a', shade='#0c1f5a', hi='#b8fff4', shine=.55, glow=.12, **N0); f.coat('dark', '#1e0f50', shade='#0c0428', light=0); f.coat('chrome', '#d4d0ff', shade='#4a3fa8', hi='#ffffff', shine=.7, glow=.06, **N0); f.coat('tire', '#3a2a78', shade='#140c38', hi='#a098ff', shine=.15, grime=.2, scuff=.3); f.coat('hub', '#fff0d0', shade='#a86aa8', hi='#ffffff', shine=.6, glow=.12, **N0); f.coat('bone', '#fff6e0', shade='#c890c0', glow=.25, ao=.3, **N0); f.coat('tail', '#ff3a3a', shade='#9a0f4a', hi='#ffd0b0', glow=.6, shine=.5, ao=.2, **N0)
    pat_ = extra(f) if extra else None

    @f.under
    def pat(t):
        P = t.P; g = t.at('glass'); t.fill(g * (np.mod((np.where(np.abs(P[:, 0]) > W * .36, P[:, 2], P[:, 0]) + P[:, 1] * .7) / .62, 1) < .16), '#5ad8e8'); w = t.at('tire'); a = np.arctan2(P[:, 1] - wr, P[:, 2] - wheels[0]); r = np.hypot(P[:, 1] - wr, P[:, 2] - wheels[0]); t.fill(w * (r > wr * .95) * (np.mod(a / TAU * 24 + np.abs(np.abs(P[:, 0]) - x) * 6, 1) < .28), '#150b3a'); h = t.at('hub'); t.fill(h * t.edge(np.abs(r - wr * .28) - .012), col[0])
        if pat_: pat_(t)

    @f.over
    def ink(t): flat(f, t, 'eyeL', lc, lines=())

    def idle(p, t, u): p.move('body', y=.008 * np.sin(TAU * 10 * u)); p.rot('body', 0, 0, .5 * wave(u)); [p.rot('lid' + q, 56 * bump(u, .4, .47)) for q in 'LR']; [p.rot('eye' + q, 0, 16 * wave(u, 1, .1), 0) for q in 'LR']
    f.clip('idle', 2.4, loop=True, fn=idle)

    def drive(p, t, u): p.move('body', y=.022 * abs(np.sin(TAU * u))); p.rot('body', -1.6 + 1. * np.sin(TAU * u), 0, .9 * np.cos(TAU * u)); [p.rot('w' + a + b, 360 * u) for a in 'FB' for b in 'LR']; p.rot('jaw', 3 * np.sin(TAU * 2 * u))
    f.clip('drive', .4, loop=True, fn=drive)
    f.clip('honk', .4, fn=lambda p, t, u: (p.squash('body', 1 + .13 * bump(t, .02, .22) - .06 * bump(t, .2, .4)), p.rot('jaw', 20 * bump(t, .02, .34)), [p.rot('lid' + q, -16 * bump(t, .02, .34)) for q in 'LR'], [p.size('eye' + q, 1 + .12 * bump(t, .02, .3)) for q in 'LR']))

    def crash(p, t, u): q = key(t, (0, 1), (.06, .70, 'in'), (.18, 1.12, 'out'), (.32, .95), (.7, 1)); p.size('body', q ** -.4, q ** -.5, q); p.rot('body', key(t, (0, 0), (.06, 7, 'in'), (.20, -5), (.4, 2), (.7, 0))); p.move('body', y=.12 * bump(t, .05, .30)); [p.rot('lid' + s, 70 * bump(t, .0, .20)) for s in 'LR']; k = bump(t, .16, .66); [p.rot('eye' + s, 24 * k * np.sin(t * 30), 24 * k * np.cos(t * 30), 0) for s in 'LR']; [p.rot('w' + a + b, 0, 0, (-1 if b == 'L' else 1) * 14 * bump(t, .04, .5)) for a in 'FB' for b in 'LR']
    f.clip('crash', .7, fn=crash, events=dict(land=.06)); return f


def tails(f, *q): f.add('tails', same([globe(c, (.085, .075, .040), 9, 5) for x, y, z in q for c in ((-x, y, z), (x, y, z))]), 'tail', 'body', line=.8, contact=.4)          # noqa: E302


@scene
def car1():
    """A cab-over bean: all nose, no hood."""
    def body(S_): S_.add(box((0, .92, 0), (.70, .56, 1.34), .40)).add(box((0, .66, 0), (.735, .20, 1.40), .19), .03, 'two').add(box((0, 1.17, .0), (.690, .185, 1.355), .17), .012, 'glass'); [S_.pair(box((-.62, 1.15, z), (.11, .24, .055), .03), .012, 'coat') for z in (-.42, .42)]; [S_.pair(box((-.56, 1.15, z), (.12, .24, .12), .06), .012, 'coat') for z in (-1.22, 1.20)]; S_.welt(plane((0, 1, 0), .80), .010, .016)

    def extra(f): tails(f, (.50, .80, -1.38)); f.add('rack', merge(*[pipe([(s * .42, 1.46, -.8), (s * .42, 1.54, -.75), (s * .42, 1.54, .55), (s * .42, 1.46, .6)], .022, 6, 6) for s in (-1, 1)], *[pipe([(-.42, 1.54, z), (.42, 1.54, z)], .018, 5, 2) for z in (-.6, -.1, .4)]), 'chrome', 'body', line=.9, contact=.4); f.add('case', rounded((.62, .20, .46), .05, at=(.02, 1.66, -.32), deg=(0, 12, 0)), 'case', 'body', contact=.5); f.coat('case', '#ff7a4a', shade='#8a1f5a', hi='#ffe0a8', shine=.2, scuff=.4); return None
    f = car9('car1', 3.0, 1.5, ('#3ae0b0', '#0f5a8a', '#e0fff0', '#fff0d8', '#b06ab0'), body, (.86, -.86), (.43, .80, 1.30, .165), (.52, .42, 1.42), extra); f.point('roof', 'body', (0, 1.50, .2), model=True); f.point('hood', 'body', (0, .95, 1.38), model=True); f.point('back', 'body', (0, .9, -1.42), model=True); return f


@scene
def car2():
    """A van with a mattress of opinions on its roof."""
    def body(S_): S_.add(box((0, 1.14, -.25), (.78, .76, 1.50), .20)).add(box((0, .72, 1.20), (.74, .33, .56), .20), .05).add(box((0, .62, -.02), (.805, .16, 1.78), .13), .02, 'two').add(box((0, 1.42, .72), (.765, .22, .60), .13), .012, 'glass').add(box((0, 1.42, -.95), (.795, .20, .55), .08), .008, 'glass'); S_.pair(box((-.74, 1.42, .55), (.06, .27, .05), .03), .01, 'coat'); S_.pair(box((-.68, 1.42, 1.22), (.09, .27, .10), .04), .012, 'coat'); S_.welt(plane((0, 1, 0), 1.04), .010, .016)

    def extra(f):
        tails(f, (.60, .92, -1.76)); f.add('ladder', merge(*[pipe([(s * .20 + .35, .70, -1.80), (s * .20 + .35, 1.90, -1.80), (s * .20 + .35, 1.96, -1.62)], .022, 6, 6) for s in (-1, 1)], *[pipe([(.15, y, -1.80), (.55, y, -1.80)], .016, 5, 2) for y in (.9, 1.2, 1.5, 1.8)]), 'chrome', 'body', line=.9, contact=.4); f.add('vent', turned([(0, 1.86), (.24, 1.86), (.26, 1.90), (.26, 1.98), (.20, 2.02), (0, 2.03)], 14, at=(0, 0, -.5)), 'two', 'body', line=.9, contact=.5)
        return lambda t: t.fill(t.at('coat') * (np.abs(t.P[:, 0]) > .74) * (np.abs(t.P[:, 1] - 1.02 - .10 * np.sin(t.P[:, 2] * 5)) < .055), '#fff0d8')
    f = car9('car2', 3.7, 1.7, ('#5a7aff', '#1f1690', '#d0e0ff', '#ff9a5a', '#9a2a6a'), body, (1.10, -1.10), (.50, .90, 1.70, .165), (.60, .46, 1.84), extra, wr=.32, frown=.09); f.point('roof', 'body', (0, 1.90, -.2), model=True); f.point('hood', 'body', (0, 1.05, 1.45), model=True); f.point('back', 'body', (0, 1.0, -1.80), model=True); return f


@scene
def car3():
    """A long low cruiser with fins, that has not cruised since it found this space."""
    def body(S_):
        S_.add(box((0, .62, 0), (.80, .26, 2.12), .16)).add(box((0, 1.02, -.30), (.62, .24, .78), .18), .05).add(box((0, 1.02, -.30), (.635, .135, .795), .10), .010, 'glass').add(box((0, .47, 0), (.825, .10, 2.16), .09), .02, 'two'); S_.pair(box((-.57, 1.0, -.28), (.09, .20, .045), .03), .01, 'coat')
        S_.pair(cone((-.70, .80, -1.10), (-.72, 1.06, -2.10), .06, .085), .05, 'two'); S_.pair(cone((-.62, .82, .9), (-.60, .84, 2.02), .10, .16), .05); S_.welt(plane((0, 1, 0), .66), .008, .014)

    def extra(f):
        f.add('tails', same([horn((s * .72, 1.04, -2.12), (s * .72, 1.04, -2.36), .085, n=8, rows=3) for s in (-1, 1)]), 'tail', 'body', line=.8, contact=.4); f.add('mascot', merge(horn((0, .88, 1.70), (0, 1.06, 1.42), .040, n=6, rows=3), rounded((.05, .03, .30), .012, at=(0, .89, 1.62))), 'chrome', 'body', line=.8, contact=.4)
        return lambda t: t.fill(t.at('coat') * (np.abs(t.P[:, 0]) > .74) * (np.abs(t.P[:, 1] - .70 - .04 * t.P[:, 2]) < .05) * (t.P[:, 2] < 1.6), '#fff0d8')
    f = car9('car3', 4.4, 1.75, ('#c04aff', '#4a0f8a', '#f0c8ff', '#fff0d8', '#a86ac0'), body, (1.42, -1.36), (.50, .74, 2.06, .160), (.66, .38, 2.24), extra, wr=.31); f.point('roof', 'body', (0, 1.27, -.3), model=True); f.point('hood', 'body', (0, .90, 1.2), model=True); f.point('back', 'body', (0, .85, -2.12), model=True); return f


@scene
def car4():
    """A pickup that carries a sofa, and will until it dies."""
    def body(S_):
        S_.add(box((0, .84, 1.12), (.62, .30, .66), .22)).add(box((0, 1.12, .12), (.72, .58, .55), .20), .05).add(box((0, 1.36, .12), (.735, .20, .565), .12), .010, 'glass').add(box((0, .84, -1.10), (.78, .26, .80), .06), .02).cut(box((0, 1.10, -1.10), (.68, .30, .70), .04), .01, 'dark').add(box((0, .52, 0), (.70, .10, 1.80), .08), .02, 'two')
        [S_.pair(ell((-.66, .62, z), (.19, .30, .52)), .03, 'coat') for z in (1.16, -1.16)]; [S_.pair(box((-.66, 1.36, z), (.10, .24, .07), .04), .012, 'coat') for z in (.64, -.38)]

    def extra(f): tails(f, (.62, .86, -1.90)); f.add('sofa', merge(rounded((1.14, .24, .56), .08, at=(0, 1.02, -1.02)), rounded((1.14, .56, .22), .09, at=(0, 1.26, -.62)), rounded((.22, .42, .58), .09, at=(-.56, 1.14, -1.02)), rounded((.22, .42, .58), .09, at=(.56, 1.14, -1.02)), rounded((.44, .14, .50), .06, at=(-.23, 1.18, -1.02)), rounded((.44, .14, .50), .06, at=(.23, 1.20, -1.02))), 'sofa', 'body', contact=.6); f.coat('sofa', '#3ad8c8', shade='#1a4a9a', hi='#d0fff4', scuff=.2); f.add('strap', pipe([(-.80, 1.00, -1.02), (-.68, 1.36, -1.02), (0, 1.32, -1.02), (.68, 1.36, -1.02), (.80, 1.00, -1.02)], .022, 5, 9, flat=2.2, up=(0, 0, 1)), 'two', 'body', line=.8, contact=.4); return None
    f = car9('car4', 3.8, 1.7, ('#ff5a3a', '#8a0f52', '#ffd0a8', '#ffe8c0', '#b06a9a'), body, (1.16, -1.16), (.42, .98, 1.66, .155), (.58, .46, 1.88), extra, wr=.36, frown=.06); f.point('roof', 'body', (0, 1.72, .1), model=True); f.point('hood', 'body', (0, 1.15, 1.15), model=True); f.point('back', 'body', (0, .9, -1.92), model=True); return f


# ================================================================================================ doors
DS = lambda w, h, **k: dict(show=dict(views=((0, 2), (32, 8), (90, 4), (180, 2)), close=dict(yaw=14, pitch=4, zoom=1.35, at=(0, h * .55, 0)), close2=dict(yaw=-40, pitch=10, zoom=1.6, at=(0, h * .55, 0)), far=7, strip=(18, 5), stripbox=((-w * .55, 0, -.1), (w * .55, h, .1))), **k)                  # noqa: E731


def soft(R, th, n, m=6):
    """Half a hollow ball without a hard edge (flattening one would tear its corners)."""
    a = np.linspace(0, np.pi / 2, m + 1); q = [(np.sin(v) * R, np.cos(v) * R) for v in a] + [(np.sin(v) * (R - th), np.cos(v) * (R - th)) for v in a[::-3]]; return turned(np.array(q)[::-1], n, edge=179).at(deg=(90, 0, 0))


def shells(f, eye, op, low=None, tilt=0., k=1.22, n_=14):
    """Lids for a FLAT eye: opened first and flattened after (the kit does it the other way round, and the ball shows through)."""
    n, at, R, r, fl, *_ = next(e for e in f.eyes if e[0] == eye)
    for nm, o, up in (('lid', op, 1), ('low', low, -1)):
        if o is not None: f.get(nm + eye[3:]).mesh = soft(r * (1.10 if up > 0 else 1.085), r * (.16 if up > 0 else .13), n_).at(deg=(-90 * up, 0, 0)).at(deg=(-o * up, 0, 0)).at(scale=(1, 1, fl * k)).at(deg=(0, 0, tilt * up)).at(at, R=R)


def lid9(p, b, a):
    """Turns a flat lid by a degrees (+ shuts it); it gets thicker on the way, so that the flat ball stays covered."""
    p.rot(b, (-1 if b.startswith('b_') else 1) * a); p.size(b, 1, 1, 1 + .012 * abs(a))


def rest9(f, p, u, a=9.):
    """A door at rest looks left, looks right and blinks, on both sides."""
    for b in f.sk.names:
        n = b.replace('b_', '')
        if n.startswith('eye'): p.rot(b, 0, a * wave(u), 0)
        if n.startswith('lid'): lid9(p, b, 62 * bump(u, .40, .46))


@scene
def door_train():
    """The door of a night train: two round windows that have stopped caring, a handle for a nose. It slides."""
    w, h = 1.2, 2.1; f = D('door_train', 'NIGHT TRAIN', h, w, **DS(w, h)); f.bone('leaf', 'root', (0, 1.05, 0)); f.bone('nose', 'leaf', (0, 1.17, .05)); f.bone('mouth', 'leaf', (0, .80, .05))
    f.eye('eyeL', (-.27, 1.46, .052), .185, 'leaf', deg=(0, 0, 0), flat=.46, iris='#ffb42a', pupil=.40, irisr=.60, white='#e8fbff', lid='#ff8a3a', lidopen=20, lidtilt=0, low='#ff8a3a', lowopen=40, glow=.8, n=13, dens=1.2); shells(f, 'eyeL', 24, 44, n_=12); plainlid(f, 'eyeL'); f.add('portL', ring((-.27, 1.46, .050), .215, .036, 18, 6, (90, 0, 0)), 'steel', 'leaf', contact=.5, line=.9); f.mirror('portL')
    f.add('nose', merge(pipe([(0, 1.28, .05), (0, 1.27, .125), (0, 1.17, .145), (0, 1.07, .125), (0, 1.06, .05)], .026, 8, 11)), 'yellow', 'nose', contact=.4); f.add('mouth', merge(rounded((.62, .30, .030), .012, at=(0, .74, .048)).zoned('rubber'), *[rounded((.56, .034, .040), .010, at=(0, y, .060), deg=(24, 0, 0)) for y in (.64, .71, .78, .85)]), 'steel', 'mouth', contact=.4, line=.8); f.add('kick', rounded((1.02, .30, .022), .008, at=(0, .24, .046)), 'steel', 'leaf', line=.8, contact=.4)
    f.both({}); f.add('leaf', plate([(-.60, 0), (.60, 0), (.60, 2.0), (.52, 2.1), (-.52, 2.1), (-.60, 2.0)][::-1], .090, .020), 'coat', 'leaf', contact=.5, dens=1.05); f.add('rub', same([rounded((.05, 2.04, .11), .015, at=(s * .575, 1.04, 0)) for s in (-1, 1)]), 'rubber', 'leaf', line=.8, contact=.4);                 # what is the same from both sides comes after the copy
    f.coat('coat', '#ff8a3a', shade='#8a1a5a', hi='#ffe8b0', shine=.3, glow=.06, scuff=.5, grime=.25); f.coat('steel', '#b8b0ff', shade='#3a2a98', hi='#ffffff', shine=.55, scuff=.4); f.coat('rubber', '#2a1a6a', shade='#120a3a', **N0); yellow(f, 'yellow')

    @f.under
    def pat(t): P = t.P; c = t.at('coat'); t.fill(c * (np.abs(P[:, 1] - .98) < .055), '#fff0d8'); t.fill(c * (np.abs(P[:, 1] - 1.06) < .018), '#22c8c0'); t.fill(c * (P[:, 1] > 1.86) * (np.mod((P[:, 0] + P[:, 1]) / .16, 1) < .5) * (P[:, 1] < 1.96), '#fff0d8'); c2 = t.at('coat') * (P[:, 1] < .42); t.fill(c2, '#22c8c0')

    @f.over
    def ink(t): flat(f, t, 'eyeL', '#ff8a3a', lines=())

    def slide(p, t, u, k, back): p.move('leaf', x=1.26 * k); q = np.sin(np.pi * np.clip(k, 0, 1)); p.rot('leaf', 0, 0, 0); [p.rot(b, 0, 26 * q * back, 0) for b in f.sk.names if b[-4:-1] == 'eye']; [lid9(p, b, -14 * q) for b in f.sk.names if b.replace('b_', '').startswith('lid')]
    f.clip('idle', 3., loop=True, fn=lambda p, t, u: rest9(f, p, u)); f.clip('open', .5, fn=lambda p, t, u: slide(p, t, u, key(t, (0, 0), (.08, -.02, 'ease'), (.42, 1.02, 'ease'), (.5, 1)), 1)); f.clip('shut', .5, fn=lambda p, t, u: slide(p, t, u, key(t, (0, 1), (.38, 0, 'in'), (.43, .03, 'out'), (.5, 0)), -1)); return f


@scene
def door_elevator():
    """Two leaves of glass and brass. Between them a mouth: the elevator eats people and gives them back higher up."""
    w, h = 1.8, 2.4; f = D('door_elevator', 'ELEVATOR', h, w, **DS(w, h)); [f.bone('leaf' + q, 'root', (s * .45, 1.2, 0)) for s, q in ((-1, 'L'), (1, 'R'))]
    f.eye('eyeL', (-.44, 1.56, .050), .20, 'leafL', deg=(0, 0, 0), flat=.44, iris='#ff5a8a', pupil=.42, irisr=.60, white='#fffdf0', lid='#ffb42a', lidopen=16, lidtilt=-6, glow=.75, n=13, dens=1.2); shells(f, 'eyeL', 22, None, -6); plainlid(f, 'eyeL'); f.add('rimL', ring((-.44, 1.56, .040), .232, .034, 18, 6, (90, 0, 0)), 'brass', 'leafL', line=.8, contact=.4)
    f.add('lipL', merge(pipe([(-.030, 1.135, .055), (-.14, 1.180, .055), (-.30, 1.145, .045), (-.42, 1.085, .030)], [.046, .056, .040, .014], 8, 8, flat=.8, up=(0, 0, 1)), pipe([(-.030, 1.030, .055), (-.16, 1.020, .055), (-.30, 1.045, .045), (-.42, 1.085, .030)], [.056, .058, .044, .014], 8, 8, flat=.8, up=(0, 0, 1))), 'lip', 'leafL', line=.9, contact=.5); f.add('knobL', pipe([(-.085, .72, .035), (-.085, .73, .090), (-.085, .86, .090), (-.085, .87, .035)], .017, 7, 8), 'yellow', 'leafL', line=.8, contact=.4); f.mirror('rimL', 'lipL', 'knobL')
    f.both(dict(leafL='leafR', leafR='leafL'));                                                             # what is the same from both sides comes after the copy
    f.add('glassL', plate([(-.86, .06), (-.045, .06), (-.045, 2.34), (-.86, 2.34)][::-1], .040, .006), 'glass', 'leafL', contact=.3, line=.8); f.add('frameL', merge(rounded((.050, 2.40, .080), .014, at=(-.027, 1.2, 0)), rounded((.050, 2.40, .080), .014, at=(-.872, 1.2, 0)), rounded((.88, .080, .084), .014, at=(-.45, .040, 0)), rounded((.88, .070, .084), .014, at=(-.45, 2.362, 0)), rounded((.84, .040, .070), .012, at=(-.45, 1.96, 0)), rounded((.84, .040, .070), .012, at=(-.45, .42, 0))), 'brass', 'leafL', contact=.5)
    f.add('raysL', merge(*[pipe([(-.05, .44, .0), (-.05 - np.sin(a) * .80, .44 + np.cos(a) * .62 * (1.2 - .2 * np.sin(a)), .0)], .024, 6, 2) for a in np.radians((18, 40, 62))]), 'brass', 'leafL', contact=.4, line=.7); f.mirror('glassL', 'frameL', 'raysL')
    f.coat('glass', '#22b8c8', shade='#1a2a9a', hi='#e0fffa', shine=.6, glow=.22, scuff=.1, grime=.1); f.coat('brass', '#ffb42a', shade='#a8381c', hi='#fff4b0', shine=.65, glow=.08, scuff=.3); f.coat('lip', '#ff4a5a', shade='#9a0f5a', hi='#ffd0d0', shine=.5, glow=.12, **N0); yellow(f, 'yellow')

    @f.under
    def pat(t): P = t.P; g = t.at('glass'); a = np.abs(P[:, 0]); t.fill(g * (np.mod((a + P[:, 1] * .8) / .75, 1) < .13), '#8af0f0'); t.fill(g * (np.mod((a + P[:, 1] * .8) / .75 + .80, 1) < .04), '#8af0f0'); r = np.hypot(a - .45, P[:, 1] - 2.02); t.fill(g * (P[:, 1] > 1.98) * (np.mod(r / .085, 1) < .4), '#ffd88a')

    @f.over
    def ink(t): flat(f, t, 'eyeL', '#ffb42a', lines=())

    def part(p, k):
        for q, s in (('L', -1), ('R', 1)): p.move('leaf' + q, x=s * .93 * k)
        z = np.sin(np.pi * np.clip(k, 0, 1)); [lid9(p, b, -16 * z) for b in f.sk.names if b.replace('b_', '').startswith('lid')]
    f.clip('idle', 3., loop=True, fn=lambda p, t, u: rest9(f, p, u)); f.clip('open', .5, fn=lambda p, t, u: part(p, key(t, (0, 0), (.08, -.0, 'ease'), (.42, 1.02, 'ease'), (.5, 1)))); f.clip('shut', .5, fn=lambda p, t, u: part(p, key(t, (0, 1), (.40, 0, 'in'), (.44, .02, 'out'), (.5, 0)))); return f


@scene
def door_roof():
    """The door to the roof: dented, one-eyed, and it opens only when it feels like it. As large as the openings it stands in (2.0 x 2.6); swings away from whoever comes (+Z)."""
    w, h = 2.0, 2.6; f = D('door_roof', 'ROOF', h, w, **DS(w, h)); HX, EY = -1.005, 1.83; f.bone('leaf', 'root', (HX, 1.3, 0)); f.bone('bar', 'leaf', (0, 1.13, .05)); f.bone('jaw', 'leaf', (0, .70, .05))
    f.add('straps', same([rounded((.62, .11, .020), .006, at=(-.66, y, .042)) for y in (.42, 2.20)]), 'steel', 'leaf', line=.8, contact=.4)
    f.eye('eyeM', (.0, EY, .055), .29, 'leaf', deg=(0, 0, 0), flat=.40, iris='#5af07a', pupil=.42, irisr=.60, white='#fffbe0', lid='#7a4ae0', lidopen=14, lidtilt=0, low='#7a4ae0', lowopen=30, glow=.8, both=False, n=16, dens=1.2); shells(f, 'eyeM', 20, 40, n_=16); plainlid(f, 'eyeM'); f.add('port', merge(ring((0, EY, .048), .333, .050, 24, 6, (90, 0, 0))), 'steel', 'leaf', line=.9, contact=.5); f.add('bolts', same([turned([(0, 0), (.027, 0), (.025, .019), (0, .022)], 6, at=(np.sin(a) * .333, EY + np.cos(a) * .333, .090), **Z) for a in np.arange(8) / 8 * TAU]), 'orange', 'leaf', line=.6, contact=.3)
    f.add('brow', rounded((.66, .095, .07), .024, at=(0, 2.225, .055), deg=(0, 0, -7)), 'steel', 'leaf', line=.9, contact=.5); f.add('bar', merge(pipe([(-.76, 1.15, .045), (-.76, 1.15, .120), (.76, 1.15, .120), (.76, 1.15, .045)], .031, 8, 9, smooth=False), rounded((.12, .16, .03), .01, at=(-.76, 1.15, .045)), rounded((.12, .16, .03), .01, at=(.76, 1.15, .045))), 'yellow', 'bar', line=.9, contact=.4)
    f.add('slot', rounded((.92, .25, .020), .010, at=(0, .70, .040)), 'dark', 'leaf', line=.8, contact=.4); f.add('teeth', same([rounded((.102, .100, .032), .014, at=(x, .770 - .02 * abs(x), .055)) for x in (-.34, -.204, -.068, .068, .204, .34)]), 'bone', 'leaf', line=.7, contact=.3); f.add('flap', rounded((.98, .105, .045), .018, at=(0, .585, .055)), 'steel', 'jaw', line=.9, contact=.4)
    f.both(dict(leaf='leaf')); f.add('leaf', plate([(-.995, .01), (.995, .01), (.995, 2.59), (-.995, 2.59)][::-1], .080, .014), 'coat', 'leaf', contact=.5, dens=1.05); f.add('hinge', same([turned([(0, -.14), (.038, -.14), (.038, .14), (0, .14)], 8, at=(HX + .012, y, 0)) for y in (.42, 1.3, 2.20)]), 'steel', 'leaf', line=.8, contact=.4);                 # what is the same from both sides comes after the copy
    f.coat('coat', '#7a4ae0', shade='#24107a', hi='#d8c0ff', shine=.25, glow=.05, scuff=.7, grime=.35); f.coat('steel', '#c0b8ff', shade='#4a3aa8', hi='#ffffff', shine=.5, scuff=.4); f.coat('orange', '#ff8a3a', shade='#9a2a4a', shine=.4, **N0); f.coat('dark', '#1e0f50', shade='#0c0428', light=0); f.coat('bone', '#fff0d0', shade='#c890c0', glow=.15, **N0); yellow(f, 'yellow')

    @f.under
    def pat(t): P = t.P; c = t.at('coat'); t.fill(c * (P[:, 1] < .34) * (np.mod((P[:, 0] + P[:, 1]) / .26, 1) < .5), '#ff8a3a'); t.fill(c * t.line(np.maximum(np.abs(P[:, 0]) - .90, np.abs(P[:, 1] - 1.44) - 1.02), .009), '#5a2ab8')

    @f.over
    def ink(t): flat(f, t, 'eyeM', '#7a4ae0', lines=())

    def swing(p, k): p.rot('leaf', 0, -93 * k, 0); p.move('leaf', x=-.24 * np.clip(k * 1.4 - .4, 0, 1)); q = np.sin(np.pi * np.clip(k, 0, 1)); [lid9(p, b, -18 * q) for b in f.sk.names if b.replace('b_', '').startswith('lid')]; [p.rot(b, (-1 if '_' in b else 1) * 16 * q) for b in f.sk.names if b.replace('b_', '').startswith('jaw')]; [p.move(b, z=(-1 if '_' in b else 1) * -.030 * q) for b in f.sk.names if b.replace('b_', '').startswith('bar')]
    f.clip('idle', 3., loop=True, fn=lambda p, t, u: rest9(f, p, u)); f.clip('open', .5, fn=lambda p, t, u: swing(p, key(t, (0, 0), (.06, -.0, 'ease'), (.38, 1.06, 'ease'), (.5, 1)))); f.clip('shut', .5, fn=lambda p, t, u: swing(p, key(t, (0, 1), (.36, 0, 'in'), (.42, .035, 'out'), (.5, 0)))); return f


if __name__ == '__main__': main()
