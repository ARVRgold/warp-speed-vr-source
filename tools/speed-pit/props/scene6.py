"""Things of floor 6 (SPACE BAR): python props/scene6.py <id> [--draft] [--look] [--install]
Origin at the bottom: lever_big, turret, rocket, doors; the echo gun has it in the middle of the grip; everything else in the middle. All look along +Z. Yellow = grab or turn, hot red glow = shoot. Black space behind and one hard white sun: light colors, strong rims, own lamps."""
from _scene import *                                                                                                              # noqa: F401,F403
from foekit_anim import rot
from foekit import extrude, horn, turned, ring, spring, sheet, teeth, wire, links, same, Sculpt, ell, cone, ball, box, torus, tube, look, solid, star, cyl
import numpy as np
F6 = 7; V3 = lambda *q: np.array(q, float); HOT = dict(shade='#c4001c', hi='#ffe0a8', glow=.95, ao=.10, crease=.2, line=.5, grime=0, scuff=0, shine=.25, dots=.6, solid=.2)       # noqa: E731
G0 = dict(grime=0, scuff=0); LAMP = dict(glow=1., ao=0, crease=.1, grime=0, scuff=0, shine=.2, dots=.5); YEL = dict(shade='#e07a1a', hi='#fffbc0', shine=.35, grime=0, scuff=.3)
P0 = lambda **k: dict(light=(-.4, .65, .65), **k)                                                                                 # noqa: E731


def T(id, size, need='', tex=1024, pen=None, tris=(300, 7000), **kw): kw.setdefault('light', (-.4, .65, .65)); return S(id, size, F6, need, tex=tex, pen=pen or max(.0022, size * .0058), tris=tris, outline=kw.pop('outline', .9 if size > .8 else .6), **kw)


def shot(id, size, light=(-.35, .70, .62), **kw): kw.setdefault('tris', (120, 900)); kw.setdefault('need', ''); f = Prop(id, id.upper(), kind='shot', floor=F6, size=size, height=size, light=light, pen=size * .012, pitch=4.5, **kw); f.bone('root', None, (0, 0, 0)); return f      # noqa: E704


def bob(p, t, u, y=.02, a=6, b='all'): return p.move(b, y=y * wave(u, 1)).rot(b, 0, a * wave(u, 1, .2), 2.5 * wave(u, 1, .4))


def disk(p, r, z0, z1, n=16, b=.006): return turned([(0, z0), (r, z0), (r + b, z0 + b), (r + b, z1 - b), (r, z1), (0, z1)], n, at=p, **Z)


def coats(f, **kw):
    for k, c in kw.items(): c = (c,) if isinstance(c, str) else c; f.coat(k, c[0], **{**G0, **dict(zip(('shade', 'hi'), c[1:3])), **(c[3] if len(c) > 3 else {})})


GOLD = ('#ffc62a', '#a8481c', '#fff6b0', dict(shine=.6)); CHROME = ('#cfe0ff', '#5a58c0', '#ffffff', dict(shine=.8)); WHITE = ('#f4f0ff', '#8a7ad8', '#ffffff', dict(shine=.3)); ORANGE = ('#ff8a1f', '#c0301c', '#ffe0a0', dict(shine=.35)); CY = ('#4af0ff', '#1a9ae8', '#ffffff', LAMP); PINK = ('#ff4fa8', '#a01468', '#ffd0ea', dict(shine=.35)); VIO = ('#7a5af0', '#30189a', '#d0c4ff', dict(shine=.3)); MAW = ('#5a0a4a', '#2a0428', '#7a1a5a', dict(shine=0, light=0))


def blink(p, u, *w, k=80, q=('lidL', 'lidR')):
    for a, b in w: [p.rot(n, k * bump(u, a, b)) for n in q if a <= u <= b]


# ================================================================================================ levers and guns
@scene
def lever_big():
    """A lever for two hands and one big decision. It has an opinion about people who pull it."""
    f = T('lever_big', 1.5, 'up down', height=1.5, pen=.0066, tris=(1500, 7000), show=dict(views=((0, 6), (35, 14), (90, 6), (180, 8)), close=dict(yaw=22, pitch=10, zoom=1.9, at=(0, .42, .05)), close2=dict(yaw=-30, pitch=16, zoom=2.2, at=(0, 1.15, -.3)), more=[dict(clip='down', t=0, yaw=60), dict(clip='down', t=.3, yaw=60), dict(clip='down', t=.6, yaw=60), dict(clip='up', t=.3, yaw=20)]))
    f.bone('lever', 'root', (0, .50, 0)); f.bone('jaw', 'root', (0, .20, .24)); f.bone('lamp', 'root', (0, .66, -.22))
    f.add('foot', turned([(0, 0), (.36, 0), (.375, .015), (.375, .060), (.350, .080), (.300, .095), (.265, .130), (0, .130)], 24), 'violet', 'root'); f.add('bolts', same([turned([(0, 0), (.030, 0), (.026, .022), (0, .028)], 6, at=(np.sin(a) * .325, .078, np.cos(a) * .325)) for a in np.arange(6) / 6 * TAU + .52]), 'gold', 'root', line=.6, contact=.5)
    M = Sculpt(res=.0135, zone='case', bone='root'); M.add(ell((0, .33, .02), (.235, .235, .225))).add(ell((0, .17, .02), (.255, .10, .245)), .05).cut(box((0, .60, -.01), (.050, .20, .40), .01), .012, 'slot').cut(ell((0, .205, .262), (.115, .048, .075)), .012, 'maw'); f.sculpt('case', M, tris=1500, weights='root')
    f.add('cheekL', to(plate([(np.cos(a) * .255, .50 + np.sin(a) * .255) for a in np.linspace(-.25, np.pi + .25, 17)], .050, .014)).at((-.100, 0, -.040)), 'cream', 'root', contact=.5); f.mirror('cheekL')
    f.eye('eyeL', (-.098, .365, .195), .082, 'root', deg=(-6, -10, 0), iris='#2ad8ff', pupil=.40, irisr=.62, lid='#c0301c', lidopen=26, lidtilt=14, low='#c0301c', lowopen=40, glow=.8, n=12, dens=1.3)
    f.add('teeth', teeth([(-.085, .238, .240), (0, .244, .262), (.085, .238, .240)], 5, .034, (0, -1, .1), .020, jitter=.1, k=4, sharp=False, shrink=.1), 'bone', 'root', line=.5, contact=.3)
    f.add('ball', globe((0, .50, 0), (.066, .092, .092), 14, 9), 'chrome', 'lever', contact=.4); f.add('rod', turned([(0, .55), (.034, .55), (.030, 1.33), (0, 1.33)], 9), 'chrome', 'lever', contact=.5); f.add('coil', spring((0, .60, 0), (0, .86, 0), .046, .0115, 5, 5, 11) if 0 else same([ring((0, y, 0), .043, .012, 12, 5, (8, 0, 0)) for y in np.linspace(.62, .84, 7)]), 'pink', 'lever', contact=.5, line=.7)
    f.add('bar', pipe([(-.315, 1.40, 0), (.315, 1.40, 0)], .036, 10, 2, cap='flat'), 'yellow', 'lever', contact=.3); f.add('gripL', merge(*[ring((x, 1.40, 0), .036, .0115, 12, 5, (0, 0, 90)) for x in np.linspace(-.29, -.115, 6)]), 'yellow2', 'lever', contact=.5, line=.7); f.add('knobL', globe((-.335, 1.40, 0), (.044, .058, .058), 12, 8), 'yellow', 'lever', contact=.4); f.mirror('gripL', 'knobL')
    f.add('hub', merge(globe((0, 1.40, 0), (.075, .070, .066), 13, 9), turned([(0, 1.28), (.050, 1.28), (.056, 1.30), (.050, 1.345), (0, 1.345)], 10)), 'yellow', 'lever', contact=.5); f.add('bulb', turned([(0, 0), (.050, 0), (.050, .020), (.040, .055), (.018, .078), (0, .082)], 11, at=(0, .565, -.215), axis=(0, 1, -.35)), 'hot', 'lamp', contact=.1)
    coats(f, violet=VIO, case=('#ff6a2a', '#a0143c', '#ffd09a', dict(shine=.25)), cream=('#fff0d0', '#c878b0', '#ffffff', dict(shine=.2)), slot=('#3a1060', '#1c0438', '#5a2a80', dict(light=0)), maw=MAW, bone=('#ffffff', '#b8b0e8', '#ffffff', dict(shine=.6, glow=.4)), chrome=CHROME, pink=PINK, gold=GOLD, yellow=('#ffd81a', '#e07a1a', '#fffbc0', dict(shine=.4, glow=.25)), yellow2=('#ffb01a', '#c0501a', '#ffe88a', dict(glow=.2))); f.coat('hot', '#ff2a24', **HOT)

    @f.under
    def pat(t):
        c = t.at('cream'); r = np.hypot(t.P[:, 1] - .50, t.P[:, 2] + .04); a = np.degrees(np.arctan2(t.P[:, 2] + .04, t.P[:, 1] - .50)); on = c * (np.abs(r - .195) < .032); t.fill(on * (a > -42) * (a < -18), '#2ad87a'); t.fill(on * (a > -14) * (a < 18), '#ffc62a'); t.fill(on * (a > 22) * (a < 74), '#ff3a3a')
        for k in range(-3, 6): t.fill(c * t.edge(np.maximum(np.abs(a - 15 * k) * r * .0175 - .0045, np.maximum(.140 - r, r - .158))), '#3a1a70')
        v = t.at('violet'); t.fill(v * (t.P[:, 1] < .062) * (np.mod(np.arctan2(t.P[:, 0], t.P[:, 2]) * 9 / TAU, 1) < .5), '#ffc62a'); g = t.at('case'); n = t.noise(6, 2, 3); t.fill(g * t.edge(.60 - n) * (t.P[:, 1] < .30), '#ff8a3a')
    @f.over
    def ink(t):                                                                                                                   # noqa: E306
        for s in (-1, 1): t.stroke([(s * .015, .475, .235), (s * .085, .480, .245), (s * .175, .520, .20)], .026, on='case'); t.stroke([(s * .150, .235, .20), (s * .140, .205, .21), (s * .150, .175, .20)], .008, on='case')

    def pose(p, a, k=0.):
        p.rot('lever', a); p.size('lamp', 1 + .15 * k); d = a / 60
        for n, s in (('L', -1), ('R', 1)): p.rot('eye' + n, -14 + 20 * d, 0, 0); p.rot('lid' + n, -10 * k); p.rot('low' + n, 8 * k)
        return p

    def idle(p, t, u): pose(p, -34 + .8 * wave(u, 2)); blink(p, u, (.4, .46), (.52, .57)); p.size('root', 1 + .006 * wave(u, 1), 1 - .006 * wave(u, 1))
    f.clip('idle', 2.4, loop=True, fn=idle); k0 = dict(f=0)
    f.clip('down', .6, fn=lambda p, t, u: (pose(p, key(t, (0, -34), (.08, -39, 'out'), (.30, 66, 'in'), (.38, 58, 'out'), (.48, 63), (.6, 62)), bump(t, .1, .6)), p.squash('root', 1 - .07 * bump(t, .28, .5))), events=dict(clack=.30))
    f.clip('up', .6, fn=lambda p, t, u: (pose(p, key(t, (0, 62), (.08, 66, 'out'), (.32, -38, 'in'), (.40, -31, 'out'), (.6, -34)), bump(t, .1, .6)), p.squash('root', 1 + .05 * bump(t, .30, .5))), events=dict(clack=.32))
    f.point('grip', 'lever', (0, 1.40, 0), model=True); f.point('gripL', 'lever', (-.20, 1.40, 0), model=True); f.point('gripR', 'lever', (.20, 1.40, 0), model=True); return f


def hornface(f, b, c, R, L, tag, eyes=1., n=22):
    """A trumpet along +Z that is a face: lips, a tongue, two eyes on the rim. c = middle of the mouth, R = radius of the mouth, L = length."""
    x, y, z = c; tb = 'tg' + tag; f.bone(tb, b, (x, y - R * .30, z - R * .35))
    f.add('horn' + tag, turned([(0, -L), (R * .30, -L), (R * .33, -L * .92), (R * .33, -L * .60), (R * .42, -L * .38), (R * .62, -L * .18), (R * .92, -L * .04), (R, 0), (R * .90, .0), (R * .58, -L * .16), (R * .30, -L * .34), (0, -L * .36)], n, at=c, zones=['orange'] * 7 + ['maw'] * 4, **Z), 'orange', b, dens=1.05)
    f.add('lip' + tag, pipe([(x + np.sin(a) * R * .97, y + np.cos(a) * R * .97, z) for a in np.arange(n) / n * TAU], R * .115, 6, n + 2, closed=True, up=(0, 0, 1)), 'chrome', b, contact=.4)
    f.add('tongue' + tag, globe((x, y - R * .40, z - R * .30), (R * .34, R * .14, R * .46), 10, 7), 'tongue', tb, contact=.4, line=.7); f.add('core' + tag, globe((x, y, z - L * .335), (R * .27, R * .27, R * .10), 10, 5), 'cy', b, contact=0, line=.4)


@scene
def raygun_echo():
    """ECHO GUN. It has the same face twice, the second time a little quieter."""
    f = Prop('raygun_echo', 'ECHO GUN', 'Everything it says, it says again.', kind='hand', floor=F6, size=.62, height=.36, radius=.16, need='fire echo', light=(-.35, .62, -.70), pen=.0015, accent='#ff8a1f', outline=.65, pitch=5.5, open_=.85, tris=(3000, 7000),
             show=dict(eye=dict(fov=62, target=(.12, -.10, .55), at=(.17, -.20, .40), deg=(14, -6, 0)), close=dict(yaw=205, pitch=16, zoom=2.0, at=(0, .12, .02)), more=[dict(yaw=25, pitch=8, zoom=1.7, at=(0, .12, .34)), dict(yaw=0, pitch=2, zoom=1.7, at=(0, .13, .34)), dict(yaw=270, pitch=8, zoom=1.2), dict(yaw=300, pitch=40, zoom=1.2), dict(yaw=270, pitch=8, zoom=1.2, clip='fire', t=.06), dict(yaw=270, pitch=8, zoom=1.2, clip='echo', t=.06)], strip=(250, 14)))
    f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .115, 0)); f.bone('hA', 'body', (0, .115, .12)); f.bone('hB', 'body', (0, .235, .03)); f.bone('dial', 'body', (0, .115, -.12)); f.bone('trig', 'root', (0, .035, .045)); [f.bone('ring%d' % i, 'hA', (0, .115, .150 + .035 * i)) for i in range(3)]
    f.add('body', turned([(0, -.128), (.044, -.128), (.052, -.120), (.060, -.085), (.066, -.030), (.064, .030), (.054, .080), (.040, .125), (0, .125)], 22, at=(0, .115, 0), **Z), 'chrome', 'body', dens=1.05); f.add('belt', same([turned([(0, z - .010), (r, z - .010), (r + .006, z - .005), (r + .006, z + .005), (r, z + .010), (0, z + .010)], 22, at=(0, .115, 0), **Z) for z, r in ((-.070, .063), (.050, .061))]), 'orange', 'body', contact=.5, line=.7)
    f.add('dial', turned([(0, -.135), (.034, -.133), (.040, -.128), (.040, -.120), (0, -.120)], 18, at=(0, .115, 0), **Z), 'cyan', 'dial', contact=.1, line=.6, dens=1.4); f.add('bezel', ring((0, .115, -.128), .044, .0072, 20, 6, (90, 0, 0)), 'gold', 'body', contact=.4, line=.7)
    hornface(f, 'hA', (0, .115, .400), .108, .285, 'A'); hornface(f, 'hB', (0, .243, .245), .062, .200, 'B', n=16)
    f.add('rings', merge(*[ring((0, .115, .150 + .035 * i), .043 + .004 * i, .0092, 18, 6, (90, 0, 0)) for i in range(3)]), 'cy', lambda V: {'ring%d' % i: (np.abs(V[:, 2] - .150 - .035 * i) < .0174) * 1. for i in range(3)}, contact=.2, line=.6)
    f.add('tube', pipe([(0, .243, .060), (0, .250, .005), (0, .238, -.050), (0, .195, -.068), (0, .165, -.045), (0, .150, -.02)], [.021, .020, .019, .018, .018, .020], 10, 15, cap='flat'), 'chrome', lambda V: (lambda k: dict(hB=k, body=1 - k))(ss(.18, .24, V[:, 1])), contact=.5, line=.8); f.add('nut', turned([(0, -.008), (.027, -.008), (.030, 0), (.027, .008), (0, .008)], 12, at=(0, .243, .050), **Z), 'gold', 'hB', contact=.4, line=.6)
    for q, b, c, R in (('A', 'hA', V3(0, .115, .385), .108), ('B', 'hB', V3(0, .243, .232), .062)): f.eye('eye%sL' % q, c + (-.42 * R, R * 1.10, -.10 * R), R * .37, b, deg=(-6, -8, 0), iris='#ff3f8a', pupil=.42, irisr=.62, lid='#e0501c', lidopen=26, lidtilt=12, glow=.8, n=10, dens=1.4); f.coats_['lid%sL' % q].grime = 0
    f.add('fin', to(plate([(-.030, .172), (-.150, .215), (-.172, .205), (-.150, .175), (-.115, .150), (-.050, .160)], .012, .004)) if 0 else merge(*[plate([(.045, -.060), (.112, -.128), (.122, -.166), (.098, -.160), (.050, -.105)], .012, .004, at=(0, 0, 0)).at(deg=(90, 0, 0)).at(deg=(0, 0, a)).at((0, .115, 0)) for a in (-32, 212)]), 'orange', 'body', contact=.5, line=.8)
    f.add('grip', turned([(0, -.078), (.0150, -.078), (.0195, -.071), (.0205, -.056), (.0185, -.040), (.0205, -.026), (.0185, -.010), (.0205, .006), (.0185, .022), (.0205, .038), (.0195, .060), (0, .062)], 14, scale=(.84, 1, 1.10)), 'violet', 'root', line=.8); f.add('butt', turned([(0, -.096), (.012, -.094), (.022, -.086), (.0215, -.076), (0, -.074)], 12, scale=(.9, 1, 1.1)), 'gold', 'root', contact=.4, line=.7)
    f.add('bow', pipe([(0, -.066, .018), (0, -.060, .058), (0, -.030, .080), (0, .020, .082), (0, .062, .070)], [.0062, .0056, .0056, .0060, .0070], 7, 10, flat=1.7, up=(1, 0, 0)), 'gold', 'root', line=.7, contact=.4); f.add('trig', pipe([(0, .046, .036), (0, .026, .046), (0, .004, .042)], [.0070, .0066, .0050], 6, 5), 'pink', 'trig', line=.6, contact=.3)
    coats(f, chrome=CHROME, orange=ORANGE, maw=MAW, tongue=('#ff5a9a', '#a01a5a', '#ffc0da', dict(shine=.4)), cy=CY, cyan=('#38e0ff', '#1a80e0', '#ffffff', LAMP), gold=GOLD, violet=('#6a4af0', '#2a1088', '#c8b8ff', dict(shine=.15)), pink=PINK)

    @f.under
    def pat(t):
        o = t.at('orange'); z = t.P[:, 2]; y = t.P[:, 1]; a = np.arctan2(t.P[:, 0], y - .115); A = y - .115 < .108; t.fill(o * (z > .22) * (z < .395) * t.edge(np.abs(np.mod(a * 6 / TAU, 1) - .5) - .16 - .9 * (z - .33)), '#ffd23a'); c = t.at('chrome'); n = t.noise(22, 2, 4); t.fill(c * t.edge(np.abs(y - .100 - .10 * z - .010 * n) - .010) * (np.abs(z) < .15), '#8a90f0'); t.fill(c * t.edge(np.abs(y - .086 - .10 * z - .010 * n) - .003) * (np.abs(z) < .15), '#4a3ac0'); v = t.at('violet'); t.fill(v * t.bands(y + .3 * z, .0110, .22, .04), '#36189c')
    @f.over
    def ink(t):                                                                                                                   # noqa: E306
        def wav(cv): [cv.put(cv.mask(ellipse((6, 5), q)), c) for q, c in ((34, '#ffffff'), (27, '#38c0ff'), (21, '#ffffff'), (14.5, '#ff3f8a'), (6.5, '#ffe05a'))]
        t.decal((0, .115, -.134), (0, 0, -1), .082, wav, on='dial', depth=.012)

    def eyes(p, u, d=0.):
        for q, h in (('A', 0.), ('B', .10)): v = (u - h) % 1.; g = 22 * key(v, (0, 0), (.2, 0), (.25, 1), (.45, 1), (.52, -1), (.72, -1), (.78, 0), (1, 0)); [(p.rot('eye' + q + s, 0, g, 0), p.rot('lid' + q + s, 80 * max(bump(v, .84, .89), 0))) for s in 'LR']

    def idle(p, t, u):                                                                                                            # whatever A does B does a little later
        eyes(p, u); [p.size('ring%d' % i, 1 + .16 * max(0, wave(u, 3, -.16 * i)) ** 2) for i in range(3)]; p.size('hA', 1 + .015 * wave(u, 2)); p.size('hB', 1 + .015 * wave(u, 2, -.2)); p.rot('tgA', 6 * wave(u, 2)); p.rot('tgB', 6 * wave(u, 2, -.2)); p.rot('dial', 0, 0, 12 * wave(u, 1))

    def shoot(p, t, u, q, k=1.):
        a = key(t, (0, 0), (.045, 1, 'out'), (.20, -.10), (.35, 0)); w = np.sin(t * 62) * np.exp(-t * 11) * (1 - ramp(t, .25, .35)); p.move('h' + q, z=-.045 * a * k); p.size('h' + q, 1 + .24 * a + .08 * w, 1 + .24 * a + .08 * w, 1 - .16 * a); p.rot('tg' + q, -24 * a + 20 * w); [(p.rot('lid' + q + s, key(t, (0, 0), (.04, 92), (.12, 92), (.22, -26), (.35, 0))), p.size('eye' + q + s, 1 + .2 * bump(t, .12, .34))) for s in 'LR']; p.rot('dial', 0, 0, 80 * a)
        if q == 'A': p.rot('root', 0); p.rot('trig', 22 * bump(t, 0, .16)); p.rot('body', -5 * a); [p.size('ring%d' % i, 1 + .5 * bump(t, .03 * i, .14 + .03 * i)) for i in range(3)]
    f.clip('idle', 3., loop=True, fn=idle); f.clip('fire', .35, fn=lambda p, t, u: shoot(p, t, u, 'A'), events=dict(fire=.02)); f.clip('echo', .35, fn=lambda p, t, u: shoot(p, t, u, 'B', .6), events=dict(fire=.02))
    f.point('muzzle', 'hA', (0, .115, .41), model=True); f.point('muzzle2', 'hB', (0, .243, .25), model=True); return f


@scene
def turret():
    """Two horns that never agree, bolted to the roof of a van. Hold the yellow handles."""
    f = T('turret', 1.9, 'fire', height=1.45, tex=2048, pen=.0066, tris=(3000, 9000), show=dict(views=((0, 6), (35, 14), (90, 6), (180, 8)), close=dict(yaw=192, pitch=20, zoom=1.8, at=(0, 1.05, -.2)), close2=dict(yaw=24, pitch=6, zoom=1.8, at=(0, 1.08, .55)), more=[dict(clip='fire', t=.05, yaw=60), dict(clip='fire', t=.17, yaw=60), dict(clip='idle', t=0, yaw=200, pitch=30, zoom=1.3)]))
    f.bone('yaw', 'root', (0, .30, 0)); f.bone('pitch', 'yaw', (0, 1.08, 0)); [f.bone('horn' + q, 'pitch', (s * .27, 1.10, .20)) for q, s in (('L', -1), ('R', 1))]; f.bone('dials', 'pitch', (0, 1.10, -.24))
    f.add('plate', turned([(0, 0), (.46, 0), (.48, .02), (.48, .07), (.45, .095), (.34, .11), (.30, .15), (.28, .27), (0, .27)], 24), 'violet', 'root'); f.add('bolts', same([turned([(0, 0), (.038, 0), (.032, .028), (0, .034)], 6, at=(np.sin(a) * .415, .092, np.cos(a) * .415)) for a in np.arange(8) / 8 * TAU + .39]), 'gold', 'root', line=.6, contact=.5)
    f.add('turn', turned([(0, .26), (.31, .26), (.33, .28), (.33, .35), (.30, .375), (.15, .40), (.12, .46), (.12, .62), (0, .62)], 20), 'chrome', 'yaw', contact=.5)
    f.add('forkL', pipe([(0, .60, 0), (-.30, .66, 0), (-.565, .80, 0), (-.60, 1.08, 0)], [.110, .098, .085, .080], 9, 11, flat=1.25, up=(0, 0, 1)), 'orange', 'yaw', contact=.6); f.add('hubL', turned([(0, -.05), (.125, -.05), (.140, -.03), (.140, .055), (.110, .080), (.060, .090), (0, .095)], 16, at=(-.62, 1.08, 0), axis=(-1, 0, 0)), 'gold', 'yaw', contact=.5); f.mirror('forkL', 'hubL')
    M = Sculpt(res=.0165, zone='body', bone='pitch'); M.add(ell((0, 1.10, -.02), (.46, .215, .255))).pair(ell((-.27, 1.10, .13), (.190, .190, .190)), .05).add(ell((0, 1.27, -.03), (.150, .090, .180)), .05); f.sculpt('body', M, tris=1100, weights='pitch')
    for q, s in (('L', -1), ('R', 1)): hornface(f, 'horn' + q, (s * .27, 1.10, .92), .235, .68, q, n=20)
    f.add('collar', same([turned([(0, z - .022), (r, z - .022), (r + .014, z), (r, z + .022), (0, z + .022)], 16, at=(s * .27, 1.10, 0), **Z) for s in (-1, 1) for z, r in ((.33, .115), (.44, .100))]), 'gold', lambda V: dict(hornL=(V[:, 0] < 0) * 1., hornR=(V[:, 0] >= 0) * 1.), contact=.5, line=.7)
    f.eye('eyeL', (-.36, 1.345, .80), .098, 'hornL', deg=(-4, -6, 0), iris='#ff3f8a', pupil=.42, irisr=.62, lid='#e0501c', lidopen=24, lidtilt=14, glow=.8, n=11, dens=1.3)
    f.add('dialL', turned([(0, 0), (.108, 0), (.116, .012), (.110, .030), (0, .038)], 18, at=(-.165, 1.12, -.235), axis=(-.12, .18, -1)), 'dial', 'dials', contact=.2, dens=1.4); f.add('bezL', turned([(.108, -.03), (.135, -.03), (.140, .0), (.132, .030), (.112, .036), (.108, .02)], 18, at=(-.165, 1.12, -.235), axis=(-.12, .18, -1), closed=True) if 0 else ring((-.169, 1.127, -.262), .121, .017, 18, 6, (90 - 10, -7, 0)), 'gold', 'dials', contact=.4); f.mirror('dialL', 'bezL')
    f.add('stayL', pipe([(-.30, 1.02, -.18), (-.335, .985, -.34), (-.335, .975, -.50)], [.040, .034, .032], 8, 6, cap='flat'), 'chrome', 'pitch', contact=.5); f.add('barL', turned([(0, -.145), (.034, -.145), (.044, -.130), (.040, -.105), (.0415, -.08), (.0370, -.055), (.0415, -.03), (.0370, -.005), (.0415, .02), (.0370, .045), (.0415, .07), (.040, .095), (.048, .115), (.036, .145), (0, .150)], 11, at=(-.335, 1.06, -.52), axis=(0, 1, -.18)), 'yellow', 'pitch', contact=.4); f.add('trigL', pipe([(-.335, 1.19, -.49), (-.335, 1.175, -.44), (-.335, 1.13, -.42)], [.014, .016, .012], 6, 5), 'hot', 'pitch', line=.6, contact=.2); f.mirror('stayL', 'barL', 'trigL')
    f.add('sight', merge(ring((0, 1.47, .02), .062, .011, 18, 6, (90, 0, 0)), pipe([(0, 1.33, .02), (0, 1.415, .02)], .012, 6, 2, cap='flat')), 'yellow', 'pitch', contact=.3, line=.7); f.add('bead', globe((0, 1.47, .02), (.014, .014, .014), 7, 5), 'hot', 'pitch', line=.4, contact=0)
    coats(f, violet=VIO, chrome=CHROME, orange=ORANGE, body=('#ff6a9a', '#8a1a7a', '#ffd0e0', dict(shine=.3)), maw=MAW, tongue=('#ff5a9a', '#a01a5a', '#ffc0da', dict(shine=.4)), cy=CY, gold=GOLD, dial=('#38e0ff', '#1a80e0', '#ffffff', LAMP), yellow=('#ffd81a', '#e07a1a', '#fffbc0', dict(shine=.4, glow=.25))); f.coat('hot', '#ff2a24', **HOT)

    @f.under
    def pat(t):
        o = t.at('orange'); x, y, z = t.P.T; a = np.arctan2(np.abs(x) - .27, y - 1.10); t.fill(o * (z > .45) * (z < .91) * t.edge(np.abs(np.mod(a * 6 / TAU, 1) - .5) - .15 - .42 * (z - .72)), '#ffd23a'); v = t.at('violet'); t.fill(v * (y < .078) * (np.mod(np.arctan2(x, z) * 10 / TAU, 1) < .5), '#ffc62a')
        b = t.at('body'); t.fill(b * t.edge(np.abs(np.abs(x) - .03) - .012) * (z < .2), '#ffd23a'); t.fill(b * t.edge(np.abs(y - 1.10 - .3 * np.abs(x)) - .0) * 0, '#ffffff')
    @f.over
    def ink(t):                                                                                                                   # noqa: E306
        def vu(cv): [cv.brush([(np.sin(a) * 40, np.cos(a) * 40 - 8), (np.sin(a) * 30, np.cos(a) * 30 - 8)], 5, '#ffffff' if a < .5 else '#ff2f5a') for a in np.linspace(-1.1, 1.1, 8)]; cv.brush([(0, -14), (17, 24)], 5.5, '#ff2f5a', taper=(0, .4)); cv.put(cv.mask(ellipse((0, -14), 8)), '#2a1070')
        for s in (-1, 1): t.decal((s * .169, 1.127, -.272), (s * -.12, .18, -1), .215, vu, on='dial', depth=.05)

    def idle(p, t, u):
        for q, h in (('L', 0.), ('R', .5)): p.size('horn' + q, 1 + .015 * wave(u, 2, h)); p.rot('tg' + q, 7 * wave(u, 2, h)); p.rot('eye' + q, 5 * wave(u, 1, h), 20 * wave(u, 1, h * .4), 0); p.rot('lid' + q, 80 * max(bump((u + h * .7) % 1., .5, .56), 0))
        p.rot('dials', 0, 0, .6 * wave(u, 6))

    def fire(p, t, u):
        for q, h in (('L', 0.), ('R', .12)):
            v = max(t - h, 0.); a = key(v, (0, 0), (.04, 1, 'out'), (.16, 0), (.4, 0)) if t >= h else 0.; p.move('horn' + q, z=-.13 * a); p.size('horn' + q, 1 + .20 * a, 1 + .20 * a, 1 - .14 * a); p.rot('tg' + q, -26 * a); p.rot('lid' + q, 90 * a); p.size('eye' + q, 1 + .15 * a)
        p.rot('dials', 0, 0, 3 * np.sin(t * 60) * (1 - u))
    f.clip('idle', 3., loop=True, fn=idle); f.clip('fire', .3, fn=fire, events=[(.0, 'fire'), (.12, 'fire')])
    f.point('muzzle1', 'hornL', (-.27, 1.10, .96), model=True); f.point('muzzle2', 'hornR', (.27, 1.10, .96), model=True); f.point('grip1', 'pitch', (-.335, 1.06, -.52), model=True); f.point('grip2', 'pitch', (.335, 1.06, -.52), model=True); return f


# ================================================================================================ doors
def D(id, title, size, wide, **kw):
    f = Prop(id, title, kind='door', floor=F6, size=size, height=size, radius=size * .45, wide=wide, need='open shut', light=(-.35, .75, .62), pen=.0092, outline=1., pitch=6, open_=.6, tris=(300, 7000), **kw); f.bone('root', None, (0, 0, 0)); return f


@scene
def door_airlock():
    """AIR LOCK: teeth down the middle, two portholes that have seen what is outside."""
    f = D('door_airlock', 'AIR LOCK', 2.6, 2.6, show=dict(views=((0, 2), (32, 8), (90, 4), (180, 2)), close=dict(yaw=12, pitch=4, zoom=1.35, at=(0, 1.35, 0)), close2=dict(yaw=-40, pitch=12, zoom=1.6, at=(0, 1.3, 0)), far=7, strip=(18, 5), stripbox=((-1.35, 0, -.1), (1.35, 2.6, .1))))
    for s, q in ((-1, 'L'), (1, 'R')): f.bone('leaf' + q, 'root', (s * .65, 1.3, 0)); f.bone('lamp' + q, 'leaf' + q, (s * .62, 2.36, .10))
    N = 7; ys = np.linspace(0, 2.6, N + 1); zig = [(.105 * (1 if i % 2 else -1), y) for i, y in enumerate(ys)]; zig[0] = (-.105, 0); zig[-1] = (zig[-1][0], 2.6)
    f.eye('eyeL', (-.66, 1.56, .062), .262, 'leafL', deg=(-3, -6, 0), flat=.82, iris='#2ae0ff', pupil=.38, irisr=.58, lid='#ff8a1f', lidopen=30, lidtilt=-10, low='#ff8a1f', lowopen=40, glow=.7, n=12, dens=1.1); f.deepen(1.10, 'lidL', 'lowL')
    f.add('portL', ring((-.66, 1.56, .085), .325, .062, 18, 6, (90, 0, 0), .85), 'gold', 'leafL', contact=.5); f.mirror('portL')
    f.add('rivL', same([turned([(0, 0), (.032, 0), (.025, .020), (0, .026)], 6, at=(-.66 + np.sin(a) * .325, 1.56 + np.cos(a) * .325, .130), **Z) for a in np.arange(8) / 8 * TAU + .39]), 'chrome', 'leafL', line=.5, contact=.4); f.mirror('rivL')
    f.add('lampL', turned([(0, 0), (.095, 0), (.090, .040), (.060, .080), (0, .095)], 12, at=(-.62, 2.36, .055), **Z), 'cy', 'lampL', contact=.2); f.add('barL', merge(pipe([(-.40, .52, .055), (-.40, .55, .155), (-.40, .72, .175), (-.40, .92, .175), (-.40, 1.09, .155), (-.40, 1.12, .055)], .034, 7, 11, cap='flat')), 'yellow', 'leafL', contact=.5); f.mirror('lampL', 'barL')
    f.add('ventL', same([rounded((.40, .050, .040), .014, at=(-.86, y, .062)) for y in (.50, .62, .74)]), 'violet', 'leafL', contact=.6, line=.8); f.mirror('ventL')
    tL = []; tR = []
    for i in range(N):
        a, b = zig[i], zig[i + 1]; m = V3((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)
    for i in range(1, N):                                                                                                         # one white tooth on every corner of the zigzag
        x, y = zig[i]; s = 1 if x > 0 else -1; (tL if s > 0 else tR).append(plate([(x + .004 * -s, y), (x - s * .215, y + .155), (x - s * .250, y + .11), (x - s * .250, y - .11), (x - s * .215, y - .155)][:: s], .055, .020, at=(0, 0, .060)))
    f.add('toothL', same(tL), 'bone', 'leafL', contact=.5); f.add('toothR', same(tR), 'bone', 'leafR', contact=.5)
    f.both(dict(leafL='leafR', leafR='leafL', lampL='lampR', lampR='lampL'))
    f.add('leafL', plate([(-1.3, 0), *[(x - .003, y) for x, y in zig], (-1.3, 2.6)], .10, .010), 'wall', 'leafL', dens=.85); f.add('leafR', plate([(x + .003, y) for x, y in zig][::-1] + [(1.3, 0), (1.3, 2.6)], .10, .010) if 0 else plate([(1.3, 0), (1.3, 2.6), *[(x + .003, y) for x, y in zig[::-1]]], .10, .010), 'wall', 'leafR', dens=.85)
    coats(f, wall=('#e8e4ff', '#6a58c0', '#ffffff', dict(shine=.2, grime=.25, scuff=.3)), gold=GOLD, chrome=CHROME, cy=CY, yellow=('#ffd81a', '#e07a1a', '#fffbc0', dict(shine=.4, glow=.2)), violet=VIO, bone=('#fff8e0', '#d8886a', '#ffffff', dict(shine=.45)))

    @f.under
    def pat(t):
        x, y, z = t.P.T; w = t.at('wall'); zz = np.interp(y, ys, [q[0] for q in zig]); d = np.abs(x - zz) if 1 else 0; d = np.where(z < 0, np.abs(x + zz), d); t.fill(w * t.edge(d - .36), '#a01454'); t.fill(w * t.edge(np.abs(d - .375) - .016), '#ffc62a'); t.fill(w * (y < .30) * (np.mod(np.abs(x) * .9 + y, .30) < .15) * (d > .40), '#ff8a1f'); t.fill(w * t.edge(np.abs(y - .30) - .010) * (d > .40), '#3a1a80')
        n = t.noise(3, 3, 5); t.fill(w * (d > .40) * t.edge(.42 - n) * (y > .32), '#c4bcf8'); t.fill(w * (y > 2.14) * t.edge(np.abs(y - 2.14) - .008) * (d > .40), '#3a1a80'); t.fill(w * (np.abs(x) > 1.10) * (y > .32) * t.edge(np.abs(np.abs(x) - 1.10) - .008), '#3a1a80')

    def opn(p, t, u):
        g = key(t, (.0, 0), (.10, -.035, 'out'), (.5, 1, 'in')); p.move('leafL', x=-1.42 * g); p.move('leafR', x=1.42 * g)
        for q in 'LR':
            p.size('lamp' + q, 1 + .4 * bump(t, 0, .3))
            for n in ('lid', 'low'): p.rot(n + q, (-34 if n == 'lid' else 22) * bump(t, 0, .45)); p.rot('t_' + n + q, 0) if 0 else None
    f.clip('open', .5, fn=opn); f.clip('shut', .5, fn=lambda p, t, u: opn(p, .5 - t, 1 - u)); f.clip('idle', 3., loop=True, fn=lambda p, t, u: [p.size('lamp' + q, 1 + .10 * max(0, wave(u, 3, h))) for q, h in (('L', 0), ('R', .5))] + [p.rot(n + q, 60 * max(bump(u, .40, .47), 0) * (1 if n == 'lid' else -.6)) for q in 'LR' for n in ('lid', 'low')]); return f


@scene
def door_round():
    """The iris door, taken literally: a great eye, four blades that turn round it, and it blinks when it opens."""
    f = D('door_round', 'IRIS', 2.4, 2.4, show=dict(views=((0, 2), (32, 8), (90, 4), (180, 2)), close=dict(yaw=12, pitch=4, zoom=1.35, at=(0, 1.2, 0)), close2=dict(yaw=-40, pitch=12, zoom=1.6, at=(0, 1.2, 0)), far=7, strip=(18, 5), stripbox=((-1.25, 0, -.1), (1.25, 2.4, .1)))); C = V3(0, 1.2, 0); DIR = [(0, 1), (1, 0), (0, -1), (-1, 0)]; BN = ['up', 'right', 'down', 'left']
    for n, d in zip(BN, DIR): f.bone(n, 'root', C + (d[0] * .8, d[1] * .8, 0))
    f.bone('ball', 'up', C)
    sw = lambda k: [V3(np.sin(a) * r, np.cos(a) * r, 0) for r, a in ((r, np.radians(90 * k - 45) + .62 * (1 - r / 1.697) * np.sin(np.pi * r / 1.697) * 1.6) for r in np.linspace(0, 1.697, 10))]        # noqa: E731  the edge between two blades, a quarter of a whirl
    f.eye('eyeM', C + (0, 0, .12), .47, 'ball', deg=(0, 0, 0), flat=.80, iris='#ffc81a', pupil=.42, irisr=.62, lid='#22c8b8', lidopen=34, lidtilt=0, low='#22c8b8', lowopen=44, glow=.8, veins=6, n=16, dens=1.); f.deepen(1.08, 'lidM', 'lowM')
    for k, n in enumerate(BN): f.add('arc' + n, pipe([(np.sin(a) * .60, 1.2 + np.cos(a) * .60, .055) for a in np.radians(np.linspace(90 * k - 43.6, 90 * k + 43.6, 9)) + .62 * (1 - .60 / 1.697) * np.sin(np.pi * .60 / 1.697) * 1.6], .060, 6, 9, cap='flat', up=(0, 0, 1), flat=1.2), 'gold', n, contact=.6); f.add('lug' + n, same([turned([(0, 0), (.062, 0), (.050, .035), (0, .045)], 8, at=(np.sin(a) * 1.0, 1.2 + np.cos(a) * 1.0, .048), **Z) for a in np.radians((90 * k - 6, 90 * k + 26, 90 * k + 58))]), 'cy', n, contact=.3, line=.7)
    f.both(dict(up='up', down='down', left='right', right='left', ball='ball'))
    for k, n in enumerate(BN):
        a, b = sw(k), sw(k + 1); pts = [(q[0], q[1] + 1.2) for q in (*a[::-1], *b[1:])]; m = np.mean(pts, 0); pts = [(x + (m[0] - x) * .004, y + (m[1] - y) * .004) for x, y in pts]
        A = np.array(pts); s = np.sum(A[:, 0] * np.roll(A[:, 1], -1) - np.roll(A[:, 0], -1) * A[:, 1]); f.add('blade' + n, plate(pts if s > 0 else pts[::-1], .10, .012), 'vio' if k % 2 else 'mag', n, dens=.9)
    coats(f, vio=('#8a6af8', '#3a1a9c', '#dcd0ff', dict(shine=.25)), mag=('#ff5aa0', '#981460', '#ffd0e4', dict(shine=.25)), gold=GOLD, cy=CY)

    @f.under
    def pat(t):
        x, y, z = t.P.T; q = np.where(z < 0, -x, x); r = np.hypot(q, y - 1.2); a = np.arctan2(q, y - 1.2) - .62 * (1 - r / 1.697) * np.sin(np.pi * np.clip(r / 1.697, 0, 1)) * 1.6; k = np.mod(a * 4 / TAU + .5, 1); m = np.maximum(t.at('vio'), t.at('mag'))
        for c, w in (('#ffd23a', .040), ): t.fill(m * t.edge((np.abs(k - .80) - w) * r * 1.4) * (r > .64), c)
        t.fill(m * t.edge((np.abs(k - .62) - .020) * r * 1.4) * (r > .64), '#ffffff'); t.fill(m * t.edge(r - .57), '#3a0f70')

    def opn(p, t, u):
        g = key(t, (.0, 0), (.14, -.02, 'out'), (.5, 1, 'in')); k = bump(t, 0, .34)
        for n, d in zip(BN, DIR): p.move(n, 1.82 * d[0] * g, 1.82 * d[1] * g + (.40 * g if n == 'up' else 0))
        [p.rot(n, 86 * max(k, 0) * s) for n, s in (('lidM', 1), ('lowM', -.8)) if n in f.names]
    f.names = {'lidM', 'lowM'}
    f.clip('open', .5, fn=opn); f.clip('shut', .5, fn=lambda p, t, u: opn(p, .5 - t, 1 - u))
    f.clip('idle', 4., loop=True, fn=lambda p, t, u: (lambda g, h: (p.rot('eyeM', 5 * h, 13 * g, 0), [p.rot(n, 80 * max(bump(u, .60, .65), 0) * s) for n, s in (('lidM', 1), ('lowM', -.8))]))(key(u, (0, 0), (.12, 0), (.16, 1), (.34, 1), (.38, -1), (.56, -1), (.62, 0), (1, 0)), wave(u, 1) * .6)); return f


# ================================================================================================ small things of the bar and the ship
@scene
def drink():
    """Whatever is in it, it glows. Slides along the counter, floats when nobody is looking."""
    f = T('drink', .32, tex=512, pen=.0028, tris=(300, 2500), show=dict(close=dict(yaw=24, pitch=20, zoom=1.5))); f.bone('all', 'root', (0, 0, 0)); f.bone('umb', 'all', (.02, .08, 0)); f.bone('fizz', 'all', (0, .07, 0))
    f.add('glass', turned([(0, -.150), (.052, -.150), (.056, -.142), (.050, -.128), (.054, -.10), (.066, .0), (.074, .075), (.076, .090), (.070, .092), (.066, .076), (0, .070)], 18, zones=['foot'] * 3 + ['drink'] * 3 + ['rim'] * 3 + ['top']), 'drink', 'all'); f.add('slice', disk((.066, .098, .012), .038, -.006, .006, 14, .003).at(deg=(0, 0, 0)), 'lime', 'all', contact=.4, line=.7)
    f.add('straw', pipe([(-.030, -.02, .02), (-.050, .125, .012), (-.058, .148, .012), (-.092, .162, .012)], .0075, 6, 7, cap='flat'), 'straw', 'all', contact=.4, line=.7); f.add('stick', pipe([(.0, .06, -.02), (-.012, .175, -.035)], .0038, 5, 2, cap='flat'), 'wood', 'umb', contact=0, line=.5); f.add('umb', turned([(0, .035), (.012, .028), (.040, .012), (.070, -.012), (.064, -.012), (.036, .006), (0, .018)], 8, at=(-.012, .165, -.035), axis=(-.15, 1, -.15), smooth=False) if 0 else turned([(0, .035), (.012, .028), (.040, .012), (.070, -.012), (.064, -.012), (.036, .006), (0, .018)], 8, at=(-.012, .165, -.035), axis=(-.15, 1, -.15)), 'umb', 'umb', contact=.2, line=.8)
    f.add('fizz', same([globe(q, (r,) * 3, 7, 5) for q, r in (((.018, .080, .030), .013), ((-.012, .078, .044), .009), ((.036, .076, -.018), .010))]), 'fizz', 'fizz', contact=0, line=.5); f.add('cherry', globe((.012, .082, .0), (.017, .016, .017), 8, 6), 'cherry', 'fizz', contact=.3, line=.6)
    coats(f, foot=CHROME, drink=('#2ae0a8', '#1a80d8', '#d0ffe8', dict(shine=.7, glow=.65, ao=.1)), rim=('#d8f8ff', '#7ab0f0', '#ffffff', dict(shine=.9, glow=.3)), top=('#8affc0', '#2ae0a8', '#ffffff', LAMP), lime=('#b8f03a', '#3aa03a', '#f8ffc0', dict(glow=.2)), straw=('#ffffff', '#c0a0e8', '#ffffff'), wood=('#ffc07a', '#a0502a', '#fff0c0'), umb=('#ff5a3a', '#a81a5a', '#ffd0a0', dict(glow=.2)), fizz=('#eaffff', '#9ae8ff', '#ffffff', LAMP), cherry=('#ff2a5a', '#980c4a', '#ffd0d8', dict(shine=.8)))

    @f.under
    def pat(t):
        x, y, z = t.P.T; d = t.at('drink'); t.fill(d * t.edge(y + .045 + .012 * np.sin(np.arctan2(x, z) * 3)), '#ff5ab0'); t.fill(d * t.edge(y + .095 + .010 * np.sin(np.arctan2(x, z) * 3 + 2)), '#8a3af0'); t.fill(t.at('straw') * t.bands(y * 1.2 + x + z, .024, .5), '#ff4f8a'); a = np.arctan2(x - .066, y - .098); r = np.hypot(x - .066, y - .098); m = t.at('lime'); t.fill(m * (np.abs(z - .012) > .004) * (r < .034), '#f4ffc0'); t.fill(m * (np.abs(z - .012) > .004) * (r < .030) * (np.abs(np.mod(a * 6 / TAU, 1) - .5) < .40), '#9ae02a'); q = np.arctan2(x + .012, z + .035); t.fill(t.at('umb') * (np.mod(q * 4 / TAU, 1) < .5), '#ffe05a')
        for s, p0 in ((1, (.045, -.02)), (1, (-.02, .03)), (1, (.01, -.08))): t.fill(d * (z > 0) * t.edge(np.hypot(x - p0[0], y - p0[1]) - .006), '#e8fff8')
    f.clip('idle', 2., loop=True, fn=lambda p, t, u: (p.rot('umb', 0, 14 * wave(u, 1), 4 * wave(u, 1, .2)), p.move('fizz', y=.004 * wave(u, 3)), p.size('fizz', 1 + .08 * wave(u, 2)))); f.point('grip', 'all', (0, 0, 0)); return f


@scene
def drinkball():
    """A round of drinks, literally. Sticks to whatever it meets."""
    f = shot('drinkball', .45, tris=(300, 1800), tex=512); f.bone('all', 'root', (0, 0, 0)); f.bone('blob', 'all', (0, 0, 0)); [f.bone('b%d' % k, 'all', V3(*q) * .8) for k, q in enumerate(((.16, .10, .02), (-.14, .13, -.06), (.02, -.17, .04)))]
    M = Sculpt(res=.011, zone='goo', bone='blob'); M.add(ell((0, 0, 0), (.175, .165, .18))); [M.add(ell(V3(*q), (r,) * 3), .05, 'goo', 'b%d' % k) for k, (q, r) in enumerate((((.13, .08, .02), .075), ((-.11, .11, -.05), .065), ((.02, -.13, .04), .07)))]; M.add(cone((0, 0, -.10), (0, .02, -.26), .10, .02), .05); f.sculpt('goo', M, tris=900, weights=Soft(.05))
    f.add('bits', same([globe(q, (r,) * 3, 7, 5) for q, r in (((.20, -.09, .03), .026), ((-.19, -.04, .06), .020), ((.05, .20, .0), .022))]), 'goo', 'all', contact=0, line=.6); f.add('cherry', globe((-.05, .06, .165), (.040, .038, .040), 9, 7), 'cherry', 'blob', contact=.5, line=.7); f.add('ice', rounded((.085, .085, .085), .016, at=(.070, -.045, .135), deg=(30, 24, 18)), 'ice', 'blob', contact=.5, line=.7); f.add('straw', pipe([(-.02, -.05, -.02), (-.14, -.13, .13), (-.18, -.13, .19)], .013, 6, 5, cap='flat'), 'straw', 'blob', contact=.5, line=.7)
    coats(f, goo=('#3affb0', '#1a90e0', '#e0fff0', dict(shine=.8, glow=.75, ao=.05, dots=.6)), cherry=('#ff2a5a', '#980c4a', '#ffd0d8', dict(shine=.8)), ice=('#e8fcff', '#8ab8ff', '#ffffff', dict(shine=.9, glow=.6)), straw=('#ffffff', '#c0a0e8', '#ffffff'))

    @f.under
    def pat(t): g = t.at('goo'); n = t.noise(9, 2, 5); y = t.P[:, 1] + .10 * (n - .5); t.fill(g * t.edge(y + .04), '#38c8ff'); t.fill(g * t.edge(y + .10), '#a05aff'); t.fill(t.at('straw') * t.bands(t.P[:, 0] + t.P[:, 2], .045, .5), '#ff4f8a')
    f.clip('idle', .9, loop=True, fn=lambda p, t, u: (p.size('blob', 1 + .08 * wave(u, 2), 1 - .08 * wave(u, 2), 1 + .06 * wave(u, 1)), p.rot('all', 0, 0, 360 * u), [p.size('b%d' % k, 1 + .25 * wave(u, 2, k / 3)) for k in range(3)])); return f


@scene
def rail():
    """Hold on to this. 1.6 m of it along X; the wall is behind (-Z)."""
    f = T('rail', 1.6, height=.2, tex=512, pen=.0050, tris=(300, 2500), show=dict(views=((0, 10), (40, 24), (90, 6), (180, 10)), close=dict(yaw=30, pitch=20, zoom=1.7, at=(-.5, 0, 0)))); f.bone('lamps', 'root', (0, 0, 0))
    f.add('bar', pipe([(-.76, 0, 0), (.76, 0, 0)], .036, 10, 2, cap='flat'), 'yellow', 'root', dens=.9); f.add('wrap', same([ring((x, 0, 0), .037, .0105, 11, 5, (0, 0, 90)) for x in np.r_[np.linspace(-.42, -.20, 6), np.linspace(.20, .42, 6)]]), 'grip', 'root', contact=.4, line=.7)
    f.add('capL', turned([(0, -.05), (.052, -.05), (.060, -.035), (.060, .035), (.045, .055), (0, .062)], 12, at=(-.755, 0, 0), axis=(-1, 0, 0)), 'violet', 'root', contact=.4); f.add('legL', pipe([(-.70, 0, 0), (-.70, -.01, -.09), (-.70, -.02, -.19)], [.036, .032, .038], 8, 5, cap='flat'), 'violet', 'root', contact=.5); f.add('footL', turned([(0, 0), (.095, 0), (.100, .012), (.092, .030), (0, .036)], 14, at=(-.70, -.02, -.205), **Z), 'violet', 'root', contact=.5); f.add('lampL', globe((-.825, 0, 0), (.020, .028, .028), 8, 6), 'cy', 'lamps', contact=.1, line=.5); f.mirror('capL', 'legL', 'footL', 'lampL')
    coats(f, yellow=('#ffd81a', '#e07a1a', '#fffbc0', dict(shine=.4, glow=.35)), grip=('#ff8a1f', '#c0401c', '#ffe0a0', dict(glow=.25)), violet=('#c8c0ff', '#5a48c0', '#ffffff', dict(shine=.4)), cy=CY)

    @f.under
    def pat(t): m = t.at('yellow'); x = t.P[:, 0]; a = np.arctan2(t.P[:, 1], t.P[:, 2]); t.fill(m * (np.abs(x) > .48) * (np.abs(x) < .64) * (np.mod(x + a * .02, .08) < .04), '#7a3af0')
    f.clip('idle', 1.6, loop=True, fn=lambda p, t, u: p.size('lamps', 1, 1 + .16 * max(0, wave(u, 1)), 1 + .16 * max(0, wave(u, 1)))); return f


@scene
def orb():
    """THE ECHO: a glass ball with a ring that runs round it. When it opens, everything rings again."""
    f = T('orb', .5, 'open', tex=1024, pen=.0036, tris=(1500, 6000), show=dict(close=dict(yaw=20, pitch=14, zoom=1.3), more=[dict(clip='idle', t=.7, yaw=20), dict(clip='open', t=.25, yaw=20), dict(clip='open', t=.5, yaw=20), dict(clip='open', t=.8, yaw=20)])); f.bone('all', 'root', (0, 0, 0)); f.bone('core', 'all', (0, 0, 0)); f.bone('top', 'all', (0, 0, 0)); f.bone('bot', 'all', (0, 0, 0)); f.bone('tilt', 'root', (0, 0, 0)); f.bone('ring', 'tilt', (0, 0, 0)); [f.bone('w%d' % i, 'core', (0, 0, 0)) for i in range(3)]
    th = np.linspace(0, np.pi / 2, 10); R = .168; outer = [(np.sin(a) * R, np.cos(a) * R) for a in th]; outer[-1] = (R, .003); inner = [(np.sin(a) * R * .93, np.cos(a) * R * .93) for a in th[::-1]]; inner[0] = (R * .93, .003)
    prof = (outer + inner)[::-1]; f.add('top', turned(prof, 28, zones=['inner'] * 9 + ['edge'] + ['glass'] * 9), 'glass', 'top', contact=0, line=.35); f.add('bot', turned([(a, -b) for a, b in prof[::-1]], 28, zones=['glass'] * 9 + ['edge'] + ['inner'] * 9), 'glass', 'bot', contact=0, line=.35)
    f.add('core', globe((0, 0, 0), (.090, .090, .090), 14, 10), 'cy', 'core', contact=0); [f.add('w%d' % i, ring((0, 0, 0), .105 + .018 * i, .006, 26, 5, (90 * (i == 1), 60 * i, 40 * i)), ('pinkl', 'cy', 'gold2')[i], 'w%d' % i, contact=0, line=.4) for i in range(3)]
    f.add('ring', turned([(.205, -.012), (.238, -.010), (.250, 0), (.238, .010), (.205, .012), (.198, 0), (.205, -.012)], 40) if 0 else ring((0, 0, 0), .222, .0145, 40, 7), 'gold', 'ring', contact=.1); f.add('beads', same([globe((np.sin(a) * .222, 0, np.cos(a) * .222), (.024 - .005 * k,) * 3, 9, 7) for k, a in enumerate((0, -.36, -.68, -.95))]), 'hotb', 'ring', contact=0, line=.6)
    coats(f, glass=('#78dcff', '#5a5af8', '#ffffff', dict(shine=.95, glow=.6, ao=0, crease=0)), inner=('#ff8af0', '#8a2af0', '#ffffff', LAMP), edge=GOLD, cy=('#eaffff', '#6af0ff', '#ffffff', LAMP), pinkl=('#ff5ac8', '#c01a98', '#ffffff', LAMP), gold2=('#ffe05a', '#ff9a1a', '#ffffff', LAMP), gold=('#ffd23a', '#c0601c', '#fffac0', dict(shine=.6, glow=.4)), hotb=('#ffffff', '#ffd05a', '#ffffff', LAMP))

    @f.under
    def waves(t):                                                                                                                 # sound, caught: rings round a bright middle, seen through glass
        g = t.at('glass'); d = np.arccos(np.clip(t.P @ (V3(.25, .30, .92) / np.linalg.norm((.25, .30, .92))) / .168, -1, 1)); d2 = np.arccos(np.clip(t.P @ (V3(-.30, -.20, -.93) / np.linalg.norm((-.30, -.20, -.93))) / .168, -1, 1)); m = np.minimum(d, d2); w = .05 * np.sin(np.arctan2(t.P[:, 0], t.P[:, 1]) * 5)
        t.fill(g * ss(1.3, .3, m), '#b8f4ff'); t.fill(g * t.edge((m - .20) * .168), '#ffffff')
        for k, c in enumerate(('#ff5ac8', '#5a3af8', '#ffd23a', '#ff5ac8', '#3a4af0')): t.fill(g * t.edge((np.abs(m + w * (k % 2) - .40 - .24 * k) - .055 + .005 * k) * .168), c)

    def idle(p, t, u):
        p.move('all', y=.010 * wave(u, 1)); p.rot('all', 0, 360 * u, 0); p.turn('tilt', rot((18, 0, 14)) if 0 else rot((18 + 8 * wave(u, 1), 0, 14 + 8 * wave(u, 1, .25)))); p.rot('ring', 0, -720 * u, 0); p.size('core', 1 + .05 * wave(u, 4)); [p.rot('w%d' % i, 360 * u * (1 if i % 2 else -1), 0, 0) for i in range(3)]

    def opn(p, t, u):
        k = key(t, (0, 0), (.12, -.10, 'out'), (.42, 1, 'out'), (.8, 1)); g = max(k, 0); p.turn('tilt', rot((18 + 60 * g, 0, 14))); p.rot('ring', 0, -900 * u, 0); p.size('ring', 1 + .75 * g, 1, 1 + .75 * g); p.move('top', y=.16 * k); p.move('bot', y=-.16 * k); p.rot('top', 0, 0, -26 * g); p.rot('bot', 0, 0, -26 * g); p.size('core', 1 + .75 * g + .08 * np.sin(t * 40) * g); [(p.rot('w%d' % i, 500 * u, 0, 200 * u), p.size('w%d' % i, 1 + (.35 + .30 * i) * g)) for i in range(3)]
    f.clip('idle', 2.8, loop=True, fn=idle); f.clip('open', .8, fn=opn, events=dict(open=.16)); return f


# ================================================================================================ the rocket
@scene
def rocket():
    """12.6 m of loudspeakers standing on four horns. Nobody has asked whether it flies. The van goes on top."""
    f = T('rocket', 12.6, 'burn', height=12.6, tex=2048, pen=.040, tris=(5000, 14000), outline=1.4, show=dict(views=((20, 4), (55, 10), (90, 4), (180, 6)), close=dict(yaw=14, pitch=2, zoom=2.0, at=(0, 7.4, .5)), close2=dict(yaw=30, pitch=-12, zoom=2.0, at=(0, 2.2, 0)), far=20, more=[dict(clip='burn', t=.1, yaw=20), dict(clip='burn', t=.3, yaw=60), dict(clip='idle', t=.3, yaw=24, pitch=-10, zoom=1.4), dict(clip='idle', t=.0, yaw=24, pitch=34, zoom=2.2, at=(0, 12., 0))]))
    f.bone('all', 'root', (0, 0, 0)); TI = [(2.0, 5.3, 3.05), (5.3, 8.5, 2.65), (8.5, 11.2, 2.15)]; BN = ['low', 'mid', 'high']
    f.bone('low', 'all', (0, 2., 0)); f.bone('mid', 'low', (0, 5.3, 0)); f.bone('high', 'mid', (0, 8.5, 0)); f.bone('deck', 'high', (0, 11.2, 0)); [f.bone('cone' + n, n, (0, (a + b) / 2, w / 2)) for n, (a, b, w) in zip(BN, TI)]; f.bone('jaw', 'mid', (0, 6.3, 1.3)); f.bone('fire', 'all', (0, .35, 0)); f.bone('fire1', 'fire', (0, -.9, 0))
    for n, (a, b, w), z in zip(BN, TI, ('red', 'cream', 'teal')):
        f.add('box' + n, rounded((w, b - a - .10, w), .16, at=(0, (a + b) / 2, 0)), z, n, dens=1.); f.add('band' + n, rounded((w + .16, .20, w + .16), .06, at=(0, b - .04, 0)), 'gold', n, contact=.5)
    f.add('corners', same([rounded((.34, .44, .34), .10, at=(x * (w / 2 - .06), y, z * (w / 2 - .06))) for (a, b, w) in TI for y in (a + .28, ) for x in (-1, 1) for z in (-1, 1)]), 'violet', lambda V: dict(low=(V[:, 1] < 5.2) * 1., mid=((V[:, 1] >= 5.2) & (V[:, 1] < 8.4)) * 1., high=(V[:, 1] >= 8.4) * 1.), contact=.5)

    def spk(c, r, ax, n=18): return [turned([(0, -.02), (r * 1.14, -.02), (r * 1.18, .05), (r * 1.12, .12), (r, .13)][::1] + [(r * .97, .05), (0, .05)], n, at=c, axis=ax), turned([(r * .97, .06), (r * .84, .11), (r * .36, -.0), (r * .33, .10), (r * .18, .17), (0, .19)][::1] if 0 else [(0, .0), (r * .97, .0), (r * .95, .07), (r * .80, .10), (r * .40, .035), (r * .34, .12), (r * .18, .18), (0, .20)], n, at=np.asarray(c) + .04 * V3(*ax), axis=ax)]
    # the back and the sides: honest loudspeakers, each on its own tier
    rims, cons = {n: [] for n in BN}, {n: [] for n in BN}
    for n, (a, b, w) in zip(BN, TI):
        for ax in ((1, 0, 0), (-1, 0, 0), (0, 0, -1)):
            c = V3(0, (a + b) / 2 - .05, 0) + V3(*ax) * w / 2; q, k = spk(c, min(w, b - a) * .36, ax, 16); rims[n].append(q); cons[n].append(k)
    q, k = spk((0, 3.55, TI[0][2] / 2), 1.12, (0, 0, 1), 20); rims['low'].append(q); cons['low'].append(k)
    for n in BN: f.add('rim' + n, same(rims[n]) if n != 'low' else merge(*rims[n]), 'chrome', n, contact=.6); f.add('con' + n, same(cons[n]) if n != 'low' else merge(*cons[n]), 'con', 'cone' + n if n == 'low' else n, contact=.4)
    # the front: two tweeters see, one long horn sings
    f.eye('eyeL', (-.52, 10.0, .86), .50, 'high', deg=(4, -6, 0), flat=.86, iris='#ffb81a', pupil=.42, irisr=.60, lid='#1a8a9c', lidopen=24, lidtilt=14, low='#1a8a9c', lowopen=44, glow=.8, n=14, dens=1.1); f.deepen(1.1, 'lidL', 'lowL'); f.add('eyeringL', ring((-.52, 10.0, 1.06), .56, .10, 18, 6, (90, 0, 0)), 'chrome', 'high', contact=.5); f.mirror('eyeringL')
    f.add('brow', merge(*[pipe([(s * 1.06, 10.66, 1.10), (s * .56, 10.72, 1.30), (s * .08, 10.46, 1.34)], [.09, .15, .11], 6, 7) for s in (-1, 1)]), 'violet', 'high', contact=.4)
    M = [(np.cos(a) * 1.02, 6.88 + np.sin(a) * (.78 if np.sin(a) > 0 else 1.02), 1.36 + .02) for a in np.arange(24) / 24 * TAU]; f.add('mouth', plate([(x * .98, y) for x, y, _ in M], .10, .02, at=(0, 0, 1.33)), 'maw', 'mid', contact=.5); f.add('lips', pipe(M, .125, 7, 26, closed=True, up=(0, 0, 1)), 'pink', 'mid', contact=.5)
    f.add('teeth', teeth([(-.80, 7.32, 1.44), (0, 7.56, 1.48), (.80, 7.32, 1.44)], 6, .30, (0, -1, .1), .16, jitter=.10, k=4, sharp=False, shrink=.1), 'bone', 'mid', contact=.3); f.add('tongue', globe((0, 6.16, 1.42), (.56, .24, .22), 12, 7), 'tongue', 'jaw', contact=.4)
    # below: four horns with fire in them, fins with a stripe, above: the deck and its straps
    HN = [V3(1.13 * np.sin(a), 0, 1.13 * np.cos(a)) for a in np.arange(4) / 4 * TAU]; f.add('engines', same([turned([(0, 2.05), (.30, 2.05), (.32, 1.75), (.37, 1.35), (.50, .85), (.71, .42), (.78, .36), (.69, .40), (.43, .82), (.26, 1.2), (0, 1.25)][::-1], 16, at=c, zones=['maw'] * 4 + ['orange'] * 6) for c in HN]), 'orange', 'all', contact=.6); f.add('eng', merge(*[ring(c + (0, .37, 0), .74, .065, 16, 5) for c in HN]), 'chrome', 'all', contact=.4)
    FO = [(2.00, 5.1), (2.85, 3.5), (3.25, 1.7), (3.12, .0), (2.78, .0), (2.60, 1.35), (1.95, 2.4)]; f.add('fins', same([plate(FO[::-1], .20, .05).at(deg=(0, a, 0)) for a in (45, 135, 225, 315)]), 'fin', 'low', contact=.6); f.add('pads', same([turned([(0, 0), (.30, 0), (.32, .05), (.24, .13), (0, .14)], 12, at=V3(np.cos(a), 0, np.sin(a)) * 2.95) for a in np.arange(4) / 4 * TAU + np.pi / 4]), 'chrome', 'low', contact=.4)
    f.add('neck', turned([(0, 11.15), (.80, 11.15), (.62, 11.5), (.62, 11.9), (1.20, 12.25), (1.55, 12.32), (1.58, 12.56), (1.50, 12.60), (0, 12.60)], 22), 'violet', 'deck', contact=.5); f.add('clamps', same([pipe([(np.sin(a) * 1.1, 12.35, np.cos(a) * 1.1), (np.sin(a) * 1.75, 12.42, np.cos(a) * 1.75), (np.sin(a) * 1.80, 12.80, np.cos(a) * 1.80), (np.sin(a) * 1.55, 12.95, np.cos(a) * 1.55)], [.10, .10, .09, .07], 6, 8, cap='flat') for a in np.arange(4) / 4 * TAU + np.pi / 4]), 'yellow', 'deck', contact=.4)
    f.add('lamps', same([globe((np.sin(a) * 1.60, 12.44, np.cos(a) * 1.60), (.11, .11, .11), 7, 5) for a in np.arange(8) / 8 * TAU]), 'cy', 'deck', contact=.1, line=.6)
    FL = lambda V: (lambda k: dict(fire=1 - k, fire1=k))(ss(.1, -1.3, V[:, 1]))                                                   # noqa: E731
    f.add('flames', merge(*[merge(*[horn(c + (np.sin(a) * .20, .62, np.cos(a) * .20), c + (np.sin(a) * .50, -1.9 - .5 * (k % 2), np.cos(a) * .50), .22, (0, 0, 0), 6, 5) for k, a in enumerate(np.arange(5) / 5 * TAU)], horn(c + (0, .60, 0), c + (0, -3.2, 0), .36, (0, 0, 0), 8, 6)) for c in HN]), 'flame', FL, contact=0, line=.5)
    f.add('plug', same([globe(c + (0, 1.12, 0), (.26, .10, .26), 10, 4) for c in HN]), 'glowin', 'all', contact=0, line=.3)
    coats(f, red=('#ff4a5a', '#981450', '#ffc0b8', dict(shine=.2, scuff=.3)), cream=('#ffe6b0', '#d0783a', '#ffffff', dict(shine=.2, scuff=.3)), teal=('#28c8c0', '#145a9c', '#d0fff0', dict(shine=.2, scuff=.3)), gold=GOLD, violet=VIO, chrome=CHROME, con=('#6a4ae0', '#241070', '#c0b0ff', dict(shine=.3)), maw=MAW, pink=PINK, bone=('#ffffff', '#b8b0e8', '#ffffff', dict(shine=.6, glow=.3)), tongue=('#ff5a9a', '#a01a5a', '#ffc0da', dict(shine=.4)), orange=ORANGE, fin=('#ffc62a', '#d0501c', '#fff6b0', dict(shine=.25)), yellow=('#ffd81a', '#e07a1a', '#fffbc0', dict(shine=.4, glow=.2)), cy=CY, flame=('#ffd23a', '#ff5a1a', '#ffffff', LAMP), glowin=('#ff7a2a', '#d02a1a', '#ffe08a', LAMP))

    @f.under
    def pat(t):
        x, y, z = t.P.T; c = t.at('con')
        for (a, b, w), n in zip(TI, BN):
            for ax in ((1, 0, 0), (-1, 0, 0), (0, 0, -1), (0, 0, 1)):
                o = V3(0, 3.55 if ax[2] > 0 else (a + b) / 2 - .05, 0) + V3(*ax) * w / 2; d = t.P - o; h = np.abs(d @ V3(*ax)) < .45; r = np.linalg.norm(d - (d @ V3(*ax))[:, None] * V3(*ax), axis=1); q = (y > a) * (y < b) * h; t.fill(c * q * (r < .36 * (.40 * 2.4 if 0 else 1.)), '#ff8a1f'); t.fill(c * q * t.edge(np.abs(r - .70) - .035), '#38e0ff')
        for zone, col, k in (('red', '#ff8a4a', .5), ('teal', '#1a9ab8', .5), ('cream', '#ffc88a', .5)): m = t.at(zone); t.fill(m * t.bands(y + np.abs(x) * .5 + np.abs(z) * .5, .95, .22), col)
        g = t.at('fin'); r = np.hypot(x, z); t.fill(g * t.bands(r * .8 + y, .9, .5), '#ff3a4a'); fl = t.at('flame'); t.fill(fl * ss(-.4, .6, y), '#fff8c0'); t.fill(fl * ss(-1.0, -2.0, y), '#ff5a1a'); t.fill(fl * ss(-1.9, -2.9, y), '#ff2a7a')
    @f.over
    def ink(t):                                                                                                                   # noqa: E306
        for s in (-1, 1): t.stroke([(s * 1.16, 7.4, 1.33), (s * 1.24, 7.0, 1.33), (s * 1.16, 6.5, 1.33)], .05, on='boxmid')

    def beat(p, u, n, k=1.):
        for i, b in enumerate(BN): q = max(0, wave(u, n, -.1 * i)) ** 3 * k; p.size(b, 1 + .025 * q, 1 - .012 * q, 1 + .025 * q)
        q = max(0, wave(u, n)) ** 3 * k; p.move('conelow', z=0); p.size('jaw', 1 + .3 * q, 1 + .4 * q, 1.); return p

    def idle(p, t, u): beat(p, u, 4); p.size('fire', .004); g = 18 * key(u, (0, 0), (.2, 0), (.25, 1), (.45, 1), (.5, -1), (.72, -1), (.78, 0), (1, 0)); [(p.rot('eye' + q, 8, g, 0), p.rot('lid' + q, 80 * max(bump(u, .80, .86), 0)), p.rot('low' + q, -40 * max(bump(u, .80, .86), 0))) for q in 'LR']

    def burn(p, t, u): beat(p, u, 2, 1.5); p.move('all', x=.03 * wave(u, 5), z=.03 * wave(u, 4, .3)); p.size('fire', 1 + .06 * wave(u, 3), 1 + .14 * wave(u, 4), 1 + .06 * wave(u, 3)); p.size('fire1', 1, 1 + .2 * wave(u, 5, .3), 1); p.rot('fire1', 4 * wave(u, 2), 0, 4 * wave(u, 3)); [(p.rot('lid' + q, -16), p.rot('low' + q, 12), p.rot('eye' + q, 14 + 3 * wave(u, 5), 0, 0)) for q in 'LR']; p.move('jaw', y=-.12)
    f.clip('idle', 2.4, loop=True, fn=idle); f.clip('burn', .8, loop=True, fn=burn); f.point('van', 'deck', (0, 12.6, 0), model=True); f.point('flame', 'fire', (0, .4, 0), model=True); f.point('mouth', 'mid', (0, 6.8, 1.6), model=True); return f


# ================================================================================================ drums made of moons
def drumoon(id, size, C1, C2, SK, seed):
    R = size * .40; f = T(id, size, 'hit', height=size, tex=1024, pen=size * .0052, tris=(1500, 6000), show=dict(views=((0, 10), (35, 30), (90, 6), (180, 8)), close=dict(yaw=10, pitch=14, zoom=1.6), close2=dict(yaw=-30, pitch=44, zoom=1.5), more=[dict(clip='hit', t=t, yaw=20, pitch=16) for t in (.03, .10, .25, .45)]))
    f.bone('all', 'root', (0, 0, 0)); f.bone('skin', 'all', (0, R * .62, 0)); f.bone('jaw', 'all', (0, -R * .30, R * .8)); f.bone('hoop', 'all', (0, R * .60, 0)); rr = np.random.default_rng(seed)
    M = Sculpt(res=size * .0125, zone='rock', bone='all'); M.add(ell((0, 0, 0), (R, R * .94, R))).cut(box((0, R * 1.10, 0), (R * 1.2, R * .50, R * 1.2), .01), R * .03, 'rock')
    for d, k in (((-.80, .10, .35), .22), ((.86, -.25, .15), .28), ((-.45, -.70, .30), .20), ((.2, .05, -1.), .30), ((-.7, -.1, -.6), .22), ((.75, .2, -.55), .18), ((.40, -.75, .25), .15)): d = V3(*d) / np.linalg.norm(d); M.cut(ell(d * R * 1.03, (k * R,) * 3), R * .05, 'crater')
    M.cut(ell((0, -R * .34, R * .93), (R * .30, R * .11, R * .22)), R * .03, 'maw').disp(lambda P: R * .05 * (noise(P, 4 / size, 2, seed) - .5)); f.sculpt('rock', M, tris=2000, weights='all')
    f.add('skin', turned([(0, R * .56), (R * .78, R * .56), (R * .80, R * .62), (R * .72, R * .665), (R * .40, R * .690), (0, R * .700)], 26), 'skin', 'skin', contact=.3, dens=1.2); f.add('hoop', ring((0, R * .60, 0), R * .82, R * .062, 28, 7), 'hoop', 'hoop', contact=.5)
    A8 = np.arange(8) / 8 * TAU + .2; f.add('lugs', same([pipe([(np.sin(a) * R * .86, R * .66, np.cos(a) * R * .86), (np.sin(a) * R * .97, R * .42, np.cos(a) * R * .97), (np.sin(a) * R * 1.02, R * .16, np.cos(a) * R * 1.02)], [R * .050, R * .036, R * .050], 6, 5, cap='flat') for a in A8]), 'gold', 'hoop', contact=.4, line=.8)
    f.eye('eyeL', (-R * .34, R * .07, R * .80), R * .200, 'all', deg=(-4, -10, 0), iris=SK, pupil=.44, irisr=.50, lid=C1, lidopen=6, lidtilt=-8, low=C1, lowopen=16, glow=.8, n=12, dens=1.3)
    f.add('nose', globe((0, -R * .10, R * .98), (R * .10, R * .09, R * .10), 10, 7), 'rock', 'all', contact=.4, line=.8)
    coats(f, rock=(C1, C2, '#ffffff', dict(shine=.12, glow=.22, dots=.8)), crater=(C2, '#1a0a5a', C1, dict(glow=.15, light=0)), maw=MAW, skin=('#fff6e0', SK, '#ffffff', dict(shine=.3, glow=.55, ao=.1)), hoop=(SK, C2, '#ffffff', dict(shine=.5, glow=.35)), gold=GOLD)

    @f.under
    def pat(t):
        k = t.at('skin'); r = np.hypot(t.P[:, 0], t.P[:, 2]); w = 1 + .05 * np.sin(np.arctan2(t.P[:, 0], t.P[:, 2]) * 7)
        for q, c in ((.62, SK), (.55, '#fff6e0'), (.33, C1), (.24, '#ffffff'), (.10, SK)): t.fill(k * t.edge(r * w - q * R), c)
        g = t.at('rock'); n = t.noise(3.2 / size, 3, seed); t.fill(g * (n > .60), mix(C1, '#ffffff', .30)); q = t.P / R - V3(0, -.34, .93); t.fill(np.maximum(np.maximum(g, t.at('maw')), t.at('crater')) * (np.sum((q / (.315, .125, .235)) ** 2, 1) < 1), '#4a0a48')

    def idle(p, t, u): bob(p, t, u, size * .02, 5); p.size('skin', 1, 1 + .10 * wave(u, 2), 1); [(p.rot('lid' + q, 26 * max(0, wave(u, 1, .2)) + 6), p.rot('eye' + q, 0, 12 * wave(u, 1), 0)) for q in 'LR']

    def hit(p, t, u):
        d = np.exp(-t * 5.5) * (1 - ramp(t, .5, .7)); w = np.cos(t * 46) * d; p.size('all', 1 + .13 * w, 1 - .16 * w, 1 + .13 * w); p.move('all', y=-size * .06 * bump(t, 0, .30)); p.size('skin', 1, 1 - 2.4 * w, 1); p.move('skin', y=-R * .05 * w); p.size('hoop', 1 + .10 * w, 1, 1 + .10 * w); o = bump(t, 0, .68)
        [(p.rot('lid' + q, -46 * o), p.rot('low' + q, 26 * o), p.size('eye' + q, 1 + .22 * o)) for q in 'LR']
    f.clip('idle', 3., loop=True, fn=idle); f.clip('hit', .7, fn=hit, events=dict(hit=.0)); f.point('top', 'skin', (0, R * .70, 0), model=True); return f


@scene
def drumoon_a():
    """The small one: high and quick."""
    return drumoon('drumoon_a', .8, '#4ae8c0', '#1a5ab0', '#ff4fa8', 3)


@scene
def drumoon_b():
    """The middle one keeps the time."""
    return drumoon('drumoon_b', 1.2, '#ffb04a', '#a82a5a', '#38d8ff', 5)


@scene
def drumoon_c():
    """The big one: one feels it before one hears it."""
    return drumoon('drumoon_c', 1.7, '#b08aff', '#3a1a9c', '#ffd23a', 8)


# ================================================================================================ rocks of the tour
def boulder(id, size, tris, seed, r, extra=None, **kw):
    f = T(id, size, tex=1024, pen=size * .0050, tris=(1200, 6000), outline=1.2, show=dict(views=((0, 6), (60, 20), (120, 6), (200, 8)), close=dict(yaw=24, pitch=12, zoom=1.5)), **kw); f.bone('all', 'root', (0, 0, 0)); return f


def stone(f, M, tris, crat, seed, size): M.disp(lambda P: size * .055 * (noise(P, 2.2 / size * 2, 3, seed) - .5)); [M.cut(ell(V3(*c), (r,) * 3), size * .015, 'crater') for c, r in crat]; f.sculpt('rock', M, tris=tris, weights='all')


def tumble(f, T_=8.): f.clip('idle', T_, loop=True, fn=lambda p, t, u: p.turn('all', rot((0, 360 * u, 0)) @ rot((14 * wave(u, 1), 0, 14 * wave(u, 1, .25)))))


@scene
def rock_a():
    """A rock. The band's name for it is longer."""
    f = boulder('rock_a', 3.0, 3000, 4, 1.3); M = Sculpt(res=.045, zone='rock', bone='all'); M.add(ell((0, 0, 0), (1.15, .92, 1.0), (0, 0, 18))).add(ell((.62, .38, .30), (.62, .55, .58)), .22).add(ell((-.70, -.30, -.20), (.62, .50, .70)), .25).add(ell((.10, -.55, .45), (.55, .42, .50)), .2)
    stone(f, M, 2600, [((-.62, .62, .72), .40), ((.95, -.15, .85), .34), ((.30, 1.02, -.20), .30), ((-1.18, -.20, .45), .26), ((-.30, -.30, -1.12), .46), ((.90, .30, -.70), .34), ((.05, -.98, .50), .28)], 4, 3.0)
    f.add('cry', same([horn(a, b, r, (0, 0, 0), 6, 3) for a, b, r in (((.20, .10, .85), (.35, .35, 1.42), .15), ((.02, .05, .90), (-.12, .18, 1.36), .11), ((.34, -.06, .85), (.62, -.05, 1.30), .10), ((-.55, -.55, -.75), (-.80, -.85, -1.25), .16), ((-.38, -.62, -.72), (-.35, -1.02, -1.15), .12))]), 'cry', 'all', contact=.4)
    coats(f, rock=('#9a8af0', '#3a2090', '#f0eaff', dict(shine=.05, glow=.10, scuff=.3)), crater=('#5a40c0', '#200a60', '#9a8af0', dict(light=0, glow=.12)), cry=('#5affe0', '#1a9ae8', '#ffffff', LAMP))

    @f.under
    def pat(t): g = t.at('rock'); n = t.noise(1.1, 3, 4); t.fill(g * (n > .60), '#c4b8ff'); v = np.abs(np.mod(t.noise(.8, 2, 9) * 4, 1) - .5); t.fill(g * ss(.03, .014, v) * (t.noise(.9, 2, 3) > .5), '#ff7ac8')
    tumble(f, 9.); return f


@scene
def rock_b():
    """Somebody threw a guitar out of a window. It has been traveling since."""
    f = boulder('rock_b', 4.0, 3000, 6, 1.6); f.bone('neck', 'all', (0, .5, 0))
    M = Sculpt(res=.050, zone='body', bone='all'); M.add(ell((0, -1.05, 0), (.95, .78, .30))).add(ell((0, -.05, 0), (.72, .62, .28)), .16).cut(ell((0, .70, 0), (.30, .34, .60)), .06, 'body').pair(ell((-.62, .52, 0), (.20, .36, .20), (0, 0, 18)), .14)
    M.add(ell((-.80, -1.35, .10), (.52, .46, .50)), .10, 'rock').add(ell((.72, -.10, -.18), (.42, .46, .46)), .10, 'rock').add(ell((-.45, .05, -.25), (.40, .34, .34)), .10, 'rock').disp(lambda P: .16 * (noise(P, 1.4, 3, 6) - .5) * ((np.abs(P[:, 0]) > .42) * 1.)); M.cut(ell((-.95, -1.40, .55), (.22,) * 3), .05, 'crater').cut(ell((.98, .05, .15), (.18,) * 3), .05, 'crater'); f.sculpt('body', M, tris=2300, weights='all')
    f.add('neck', plate([(-.13, -.1), (.13, -.1), (.105, 1.45), (-.105, 1.45)], .16, .03, at=(0, .15, .10)), 'neck', 'neck', contact=.5); f.add('head', plate([(-.12, 1.55), (.12, 1.55), (.34, 1.75), (.22, 2.0), (.0, 1.92), (-.30, 2.10), (-.28, 1.72)], .15, .03, at=(0, 0, .08)), 'body2', 'neck', contact=.5); f.add('pegs', same([globe((x, y, .08), (.075, .055, .055), 7, 5) for x, y in ((-.36, 1.80), (-.35, 1.98), (.36, 1.70), (.32, 1.92))]), 'gold', 'neck', contact=.3)
    f.add('frets', same([rounded((.25 - .012 * i, .030, .03), .008, at=(0, .30 + .17 * i, .190)) for i in range(8)]), 'gold', 'neck', contact=.2, line=.5); f.add('bridge', rounded((.50, .12, .10), .03, at=(0, -1.25, .30)), 'gold', 'all', contact=.5); f.add('picks', same([rounded((.56, .17, .07), .03, at=(0, y, .29)) for y in (-.92, -.42)]), 'cream', 'all', contact=.5)
    f.add('strings', same([pipe([(x, -1.25, .36), (x * .5, .2, .235), (x * .55, 1.62, .20)], .012, 4, 4, cap='flat') for x in (-.12, -.04, .04, .12)] + [pipe([(.12 * s, 1.2, .2), (.35 * s, 1.35, .45), (.62 * s, 1.15, .52), (.78 * s, 1.35, .40)], .012, 4, 8, cap='flat') for s in (1,)] * 0), 'cy', 'all', contact=0, line=.4)
    coats(f, body=('#ff4a5a', '#8a1050', '#ffc8b0', dict(shine=.45, glow=.08)), body2=('#ff4a5a', '#8a1050', '#ffc8b0', dict(shine=.45)), rock=('#9a8af0', '#3a2090', '#f0eaff', dict(glow=.10)), crater=('#5a40c0', '#200a60', '#9a8af0', dict(light=0)), neck=('#ffb86a', '#a04a2a', '#fff0c0'), gold=GOLD, cream=('#fff0d0', '#c878b0', '#ffffff'), cy=('#d8ffff', '#5ad0ff', '#ffffff', LAMP))

    @f.under
    def pat(t): x, y, z = t.P.T; b = t.at('body'); e = np.hypot(x / .95, (y + 1.05) / .78); t.fill(b * (z > .05) * t.edge((np.minimum(e, np.hypot(x / .72, (y + .05) / .62)) - .78) * .7), '#ff8a3a'); t.fill(b * (z > .05) * t.edge((np.minimum(e, np.hypot(x / .72, (y + .05) / .62)) - .52) * .7), '#ffd23a'); g = t.at('rock'); t.fill(g * (t.noise(1.4, 3, 4) > .58), '#c4b8ff')
    tumble(f, 11.); return f


@scene
def rock_c():
    """An amplifier that was turned up one notch too far."""
    f = boulder('rock_c', 3.2, 3000, 8, 1.4); M = Sculpt(res=.048, zone='rock', bone='all'); M.add(ell((-.75, -.80, -.10), (.80, .55, .70))).add(ell((.85, .55, -.35), (.60, .62, .55))).add(ell((.70, -.92, .15), (.48, .36, .50))).add(ell((-.65, .82, -.45), (.45, .36, .42))); stone(f, M, 1500, [((-1.35, -.75, .35), .26), ((1.32, .75, .05), .24), ((-.75, -1.25, .40), .24), ((.95, .60, -.95), .28)], 8, 3.2)
    f.add('box', rounded((1.95, 1.75, 1.0), .12, at=(0, 0, 0), deg=(0, 0, 8)), 'box', 'all', contact=.6); f.add('grill', rounded((1.65, 1.02, .10), .05, at=(.02, -.22, .49), deg=(0, 0, 8)), 'grill', 'all', contact=.6); f.add('panel', rounded((1.70, .30, .10), .04, at=(-.075, .55, .49), deg=(0, 0, 8)), 'gold', 'all', contact=.5); f.add('knobs', same([turned([(0, 0), (.085, 0), (.080, .07), (0, .08)], 10, at=(-.075 + .27 * i, .55 + .038 * i, .53), **Z) for i in (-2, -1, 0, 1, 2)]), 'knob', 'all', contact=.4)
    f.add('cone', merge(*[turned([(0, -.02), (.40, -.02), (.42, .03), (.38, .06), (.34, .03), (.14, -.0), (.12, .05), (0, .08)], 16, at=(x, -.22 + .14 * x, .56), **Z) for x in (-.40, .42)]), 'con', 'all', contact=.4); f.add('handle', pipe([(-.42, .82, 0), (-.40, 1.02, 0), (.14, 1.10, 0), (.18, .90, 0)], .06, 7, 9), 'yellow', 'all', contact=.4); f.add('bolt', merge(*[horn((.55, -.55, .50), (.95, -.35, .95), .05, (0, .1, 0), 5, 4), horn((.62, -.62, .50), (.70, -.95, .92), .04, (.1, 0, 0), 5, 4)]), 'cy', 'all', contact=0, line=.5)
    coats(f, rock=('#ff9a6a', '#8a2a6a', '#ffe8d0', dict(glow=.10)), crater=('#c0506a', '#5a0a50', '#ff9a6a', dict(light=0)), box=('#28b8c8', '#144a94', '#c8fff8', dict(shine=.2, scuff=.5)), grill=('#fff0d0', '#c878b0', '#ffffff'), gold=GOLD, knob=PINK, con=('#6a4ae0', '#241070', '#c0b0ff', dict(shine=.3)), yellow=('#ffd81a', '#e07a1a', '#fffbc0', dict(shine=.4)), cy=('#d8ffff', '#5ad0ff', '#ffffff', LAMP))

    @f.under
    def pat(t): x, y, z = t.P.T; g = t.at('grill'); t.fill(g * np.maximum(t.bands(x + y, .11, .22), t.bands(x - y, .11, .22)), '#e0a0c0'); m = t.at('rock'); t.fill(m * (t.noise(1.4, 3, 4) > .58), '#ffc89a'); b = t.at('box'); t.fill(b * (t.noise(2.2, 3, 9) > .66), '#1a88b0')
    tumble(f, 10.); return f


# ================================================================================================ what flies at you
@scene
def ringshot():
    """One of the ringmaster's rings, as the game flies it: upright, its middle line on 1.75 m, axis along Z. Float through the middle."""
    K = 1.75 / 1.03; f = shot('ringshot', 4.3, tris=(600, 3000), tex=1024); f.bone('spin', 'root', (0, 0, 0)); f.bone('in', 'spin', (0, 0, 0))
    UP = lambda m: Mesh(m.V[:, [0, 2, 1]] * (K, K, -K), m.F, m.st, [q[:, [0, 2, 1]] * (K, K, -K) for q in m.lines])                 # noqa: E731   lying -> standing
    RG = lambda R, r, n, m, k=6, fl=1.: same([UP(pipe([(np.sin(b) * R, 0, np.cos(b) * R) for b in np.linspace(a - .008, a + TAU / k + .008, m)], r, n, m, cap='flat', up=(0, 1, 0), flat=fl)) for a in np.arange(k) / k * TAU])       # noqa: E731
    f.add('band', RG(1.03, .040, 8, 9, 6, 5.5), 'band', 'spin', contact=0); f.add('edge', RG(1.25, .036, 6, 9), 'hot', 'spin', contact=.2); f.add('edge2', RG(.80, .028, 5, 8), 'hot', 'spin', contact=.2)
    rr = np.random.default_rng(4); f.add('stones', same([UP(globe((np.sin(a) * r, h, np.cos(a) * r), (s, s * .8, s), 6, 4)) for a, r, h, s in zip(np.arange(16) / 16 * TAU + rr.uniform(-.15, .15, 16), rr.uniform(.90, 1.18, 16), rr.choice([-1, 1], 16) * .055, rr.uniform(.035, .075, 16))]), 'stone', 'in', contact=.2, line=.7)
    coats(f, band=('#ffb03a', '#d0402a', '#fff0b0', dict(glow=.75, ao=0, shine=.2, dots=.5)), stone=('#fff6d0', '#e07a4a', '#ffffff', dict(glow=.5))); f.coat('hot', '#ff3a2a', **HOT)

    @f.under
    def pat(t): b = t.at('band'); r = np.hypot(t.P[:, 0], t.P[:, 1]) / K; a = np.arctan2(t.P[:, 0], t.P[:, 1]); q = r + .008 * np.sin(a * 9); [t.fill(b * t.edge((np.abs(q - c) - w) * K), k) for c, w, k in ((.90, .022, '#ff5a7a'), (.97, .014, '#fff4c0'), (1.05, .030, '#ff6a2a'), (1.12, .010, '#fff4c0'), (1.17, .016, '#c83ad0'))]
    f.clip('idle', 1.2, loop=True, fn=lambda p, t, u: (p.rot('spin', 4 * wave(u, 1), 4 * wave(u, 1, .25), 0), p.rot('in', 0, 0, 6 * wave(u, 2)))); return f


@scene
def oil():
    """Hot fat from the frying pan. It is still frying."""
    f = shot('oil', .3, tris=(200, 1200), tex=512); f.bone('all', 'root', (0, 0, 0)); f.bone('blob', 'all', (0, 0, 0)); f.bone('bub', 'all', (0, 0, 0)); M = Sculpt(res=.0085, zone='oil', bone='blob'); M.add(ell((0, 0, .03), (.088, .082, .092))).add(ell((.055, .035, .01), (.045,) * 3), .025).add(ell((-.05, -.04, .03), (.042,) * 3), .025).add(cone((0, 0, -.02), (0, .012, -.17), .062, .012), .03); f.sculpt('oil', M, tris=520, weights='blob')
    f.add('bub', same([globe(q, (r,) * 3, 7, 5) for q, r in (((.075, -.03, .07), .018), ((-.055, .065, .06), .016), ((.01, .09, -.02), .013), ((-.09, .02, -.03), .012), ((.05, -.08, -.02), .014))]), 'bub', 'bub', contact=0, line=.6); f.coat('oil', '#ff5a1a', **HOT); coats(f, bub=('#fff0a0', '#ffb03a', '#ffffff', LAMP))

    @f.under
    def pat(t): o = t.at('oil'); z = t.P[:, 2]; t.fill(o * ss(.02, .10, z + .4 * t.P[:, 1]), '#ffd23a'); t.fill(o * ss(-.06, -.14, z), '#ff2a4a')
    f.clip('idle', .5, loop=True, fn=lambda p, t, u: (p.rot('all', 0, 0, 360 * u), p.size('blob', 1 + .09 * wave(u, 2), 1 - .09 * wave(u, 2), 1 + .06 * wave(u, 1)), p.size('bub', 1 + .14 * wave(u, 2, .3)))); return f


@scene
def flare():
    """A piece of her temper: burning lips and nothing else."""
    f = shot('flare', .9, tris=(500, 2600), tex=512); f.bone('all', 'root', (0, 0, 0)); f.bone('fire', 'all', (0, 0, -.05)); f.add('ball', globe((0, 0, .08), (.235, .235, .235), 16, 11), 'sun', 'all', contact=0); FL = []
    for k in range(11): a = k / 11 * TAU; d = V3(np.sin(a), np.cos(a), 0); FL.append(horn(d * .20 + (0, 0, .10), d * (.34 + .05 * (k % 2)) + (0, 0, -.34 - .10 * (k % 3)), .085, d * .05, 6, 5, .6))
    f.bone('up', 'all', (0, .02, .26)); f.bone('dn', 'all', (0, -.02, .26)); lz = lambda x, y: .08 + .235 * np.sqrt(max(1 - (x / .27) ** 2 - (y / .27) ** 2, .05)) + .012       # noqa: E731
    f.add('maw', globe((0, -.012, .235), (.125, .066, .090), 12, 7), 'maw', 'all', contact=.2); f.add('up', pipe([(x, y, lz(x, y)) for x, y in ((-.185, .000), (-.115, .062), (-.040, .092), (0, .076), (.040, .092), (.115, .062), (.185, .000))], [.012, .034, .044, .036, .044, .034, .012], 7, 13), 'lips', 'up', contact=.3); f.add('dn', pipe([(x, y, lz(x, y)) for x, y in ((-.180, -.006), (-.110, -.070), (0, -.102), (.110, -.070), (.180, -.006))], [.012, .038, .052, .038, .012], 7, 11), 'lips', 'dn', contact=.3)
    f.add('teeth', teeth([(-.080, .040, .300), (0, .046, .322), (.080, .040, .300)], 4, .034, (0, -1, .1), .020, jitter=.08, k=4, sharp=False, shrink=.1), 'bone', 'up', line=.5, contact=.2)
    FL.append(horn((0, 0, -.02), (0, .02, -.62), .20, (0, .03, 0), 8, 6)); f.add('fire', merge(*FL), 'fire', 'fire', contact=0, line=.7); coats(f, sun=('#ffe04a', '#ff8a1a', '#ffffff', LAMP), lips=('#ff1f6a', '#a00a4a', '#ffe0f0', dict(shine=.9, glow=.55, ao=.1)), maw=('#7a0a3a', '#3a0420', '#a01a4a', dict(glow=.3, light=0)), bone=('#ffffff', '#ffd0a0', '#ffffff', dict(glow=.5))); f.coat('fire', '#ff6a1a', **HOT)

    @f.under
    def pat(t): m = t.at('fire'); z = t.P[:, 2]; t.fill(m * ss(-.02, .08, z), '#ffd23a'); t.fill(m * ss(-.22, -.42, z), '#ff2a6a'); s = t.at('sun'); n = t.noise(7, 2, 3); t.fill(s * (n > .60), '#fff6c0')
    f.clip('idle', .6, loop=True, fn=lambda p, t, u: (p.size('fire', 1 + .06 * wave(u, 2), 1 + .06 * wave(u, 2, .3), 1 + .14 * wave(u, 3)), p.rot('fire', 0, 0, 32.727 * u * 0 + 8 * wave(u, 1)), p.size('all', 1 + .04 * wave(u, 2)), p.move('up', y=.012 * wave(u, 2)), p.move('dn', y=-.030 * wave(u, 2) - .01), p.rot('dn', 8 * wave(u, 2)))); return f


@scene
def moon():
    """One of the little moons that do what the ringmaster says."""
    f = shot('moon', 1.4, tris=(1200, 4000), tex=1024); f.bone('all', 'root', (0, 0, 0)); f.bone('jaw', 'all', (0, -.18, .4)); R = .62; M = Sculpt(res=.024, zone='rock', bone='all'); M.add(ell((0, 0, 0), (R, R * .96, R)))
    for d, k in (((-.8, .45, .3), .26), ((.85, -.3, .2), .30), ((.3, .9, .1), .22), ((-.5, -.8, .1), .24), ((.1, .1, -1.), .34), ((-.8, -.1, -.6), .22), ((.7, .4, -.6), .26)): d = V3(*d) / np.linalg.norm(d); M.cut(ell(d * R * 1.04, (k * R,) * 3), R * .05, 'crater')
    M.cut(ell((0, -.20, .56), (.26, .13, .20)), .02, 'maw').disp(lambda P: .035 * (noise(P, 3, 2, 5) - .5)); f.sculpt('rock', M, tris=1700, weights='all'); f.eye('eyeL', (-.215, .13, .515), .150, 'all', deg=(-4, -10, 0), iris='#ff3f5a', pupil=.36, irisr=.55, lid='#3a58d0', lidopen=36, lidtilt=14, glow=.8, n=12, dens=1.2)
    f.add('teeth', teeth([(-.18, -.10, .56), (0, -.085, .60), (.18, -.10, .56)], 4, .085, (0, -1, .1), .05, jitter=.1, k=4, shrink=.1), 'bone', 'all', line=.6, contact=.3); f.add('hat', merge(turned([(0, .56), (.24, .56), (.25, .58), (.24, .60), (.155, .61), (.145, .82), (0, .83)], 14)).at(deg=(0, 0, -14)), 'hat', 'all', contact=.5); f.add('ribbon', ring((0, .635, 0), .150, .020, 14, 5).at(deg=(0, 0, -14)), 'gold', 'all', contact=.4)
    coats(f, rock=('#7ac0ff', '#2a2aa8', '#ffffff', dict(glow=.25, shine=.1)), crater=('#3a58d0', '#1a1070', '#7ac0ff', dict(light=0, glow=.15)), maw=MAW, bone=('#ffffff', '#b8b0e8', '#ffffff', dict(shine=.6, glow=.4)), hat=('#ff3a5a', '#8a104a', '#ffc0c0', dict(shine=.3)), gold=GOLD)

    @f.under
    def pat(t): g = t.at('rock'); t.fill(g * (t.noise(2.4, 3, 4) > .60), '#b8e0ff')
    f.clip('idle', 1.0, loop=True, fn=lambda p, t, u: (p.move('all', y=.05 * abs(np.sin(np.pi * u * 2))), p.size('all', 1 + .04 * wave(u, 2), 1 - .06 * wave(u, 2), 1 + .04 * wave(u, 2)), p.rot('all', 8 * wave(u, 1), 0, 10 * wave(u, 1, .25)))); return f


@scene
def waterball():
    """Water without a floor. It holds together out of habit, and there is somebody small in it."""
    f = T('waterball', HI_W, tex=1024, pen=HI_W * .0045, tris=(800, 4000), outline=1.) if 0 else T('waterball', 1.2, tex=1024, pen=.0050, tris=(800, 4000), outline=.9); f.bone('all', 'root', (0, 0, 0)); [f.bone('b%d' % k, 'all', V3(*q)) for k, q in enumerate(((.30, .18, .1), (-.26, .24, -.12), (.04, -.32, .06), (-.1, .0, .34)))]; f.bone('drops', 'all', (0, 0, 0)); f.bone('fish', 'all', (0, 0, 0))
    M = Sculpt(res=.026, zone='water', bone='all'); M.add(ell((0, 0, 0), (.46, .43, .45))); [M.add(ell(V3(*q) * .8, (r,) * 3), .10, 'water', 'b%d' % k) for k, (q, r) in enumerate((((.30, .18, .1), .24), ((-.26, .24, -.12), .23), ((.04, -.32, .06), .22), ((-.1, .0, .34), .22)))]; f.sculpt('water', M, tris=1700, weights=Soft(.14))
    f.add('drops', same([globe(q, (r,) * 3, 8, 6) for q, r in (((.56, -.16, .10), .055), ((-.50, -.22, .20), .042), ((.18, .56, -.08), .048), ((-.38, .50, .16), .030), ((.44, .42, .26), .026))]), 'water', 'drops', contact=0, line=.6); coats(f, water=('#4ac8ff', '#2a4af0', '#ffffff', dict(shine=.95, glow=.62, ao=0, crease=0, dots=.7)))

    @f.under
    def pat(t):
        w = t.at('water'); n = t.noise(2.0, 2, 3); y = t.P[:, 1]; v = np.abs(np.mod(n * 4.5, 1) - .5); t.fill(w * ss(.10, .04, v), '#9aecff'); t.fill(w * ss(.05, .02, v), '#e8ffff'); t.fill(w * ss(-.18, -.42, y), '#5a4af8')
    @f.over
    def fish(t):                                                                                                                  # noqa: E306
        def one(cv):
            cv.shape([(-18, 0), (-36, 17, 1), (-31, 0), (-36, -17, 1)], '#7af04a', 2.4, tone='#1aa86a'); cv.shape([(-8, 15), (-2, 30, 1), (5, 20), (12, 27, 1), (14, 14)], '#7af04a', 2.4)                                   # a fat violet fish with a lime crest, lemon freckles and a lot of lip: nobody we know
            cv.shape([(-22, 0), (-14, 15), (2, 20), (18, 13), (23, 0), (16, -14), (0, -19), (-15, -14)], '#a83af0', 2.6, tone='#5a1ac8'); [cv.put(cv.mask(ellipse(c, r)), '#ffe84a') for c, r in (((-12, 5), 2.6), ((-5, -3), 3.0), ((-11, -7), 2.0), ((-3, 11), 2.4), ((3, -12), 2.2))]
            cv.put(cv.mask(ellipse((11, 5), 6.0)), '#ffffff'); cv.put(cv.mask(ellipse((13, 3), 2.8)), INK); cv.shape([(4, 6), (7, 12), (14, 12), (18, 6)], '#d88aff', 1.8); cv.shape([(20, -2), (29, 2), (31, -3), (24, -6)], '#ff4a8a', 2.0); cv.shape([(20, -6), (30, -6), (28, -12), (18, -10)], '#ff4a8a', 2.0)
        t.decal((.12, -.02, .44), (.2, 0, 1), .30, one, on='water', depth=.25); t.decal((-.10, .06, -.42), (-.2, 0, -1), .26, one, on='water', depth=.25)
    f.clip('idle', 4., loop=True, fn=lambda p, t, u: (p.move('all', y=.03 * wave(u, 1)), p.size('all', 1 + .05 * wave(u, 2), 1 - .05 * wave(u, 2), 1 + .04 * wave(u, 1)), [(p.size('b%d' % k, 1 + .18 * wave(u, 2 if k % 2 else 3, k / 4)), p.move('b%d' % k, x=.03 * wave(u, 1, k / 4), y=.03 * wave(u, 2, k / 4))) for k in range(4)], p.rot('drops', 0, 360 * u, 0))); return f


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in IT: raise SystemExit('which one? ' + ' '.join(IT))
    main()
