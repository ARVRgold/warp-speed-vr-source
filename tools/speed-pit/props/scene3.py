"""Moving scenery of floor 3 (DEAD AIR) and the bass amp of floor 2: python props/scene3.py <id> [--draft] [--look] [--install]"""
from _scene import *                                                                                                              # noqa: F401,F403
from foekit_anim import rot
import numpy as np
BAR = 60. / 128. * 4                                                                                                              # one bar of the floor's music


def stack(id, floor, need, c, horns=False, stache=False):
    """An amplifier 1.4 x .8 x 1.9: its speaker is a mouth, the switch its nose, the tubes its hair. c: colors."""
    f = S(id, 1.9, floor, need, tex=2048, pen=.0085, outline=1.2, open_=.5, tris=(4000, 14000), show=dict(far=6, zoom=.92, views=((0, 4), (36, 10), (90, 6), (180, 6)), close=dict(yaw=14, pitch=4, zoom=1.5, at=(0, 1.15, .2), clip=need.split()[-1], frame=2), close2=dict(yaw=-32, pitch=14, zoom=.95), strip=(20, 7, .95)))
    ZF = .400; f.bone('cab', 'root', (0, 0, 0)); f.bone('top', 'cab', (0, 1.44, 0)); f.bone('mouth', 'cab', (0, .560, ZF)); f.bone('jaw', 'mouth', (0, .560, ZF)); f.bone('cone', 'mouth', (0, .560, ZF - .10)); f.bone('nose', 'cab', (0, 1.200, ZF)); f.bone('snot', 'nose', (.050, 1.105, ZF + .07)); [f.bone('t%d' % k, 'top', (x, 1.88, -.06)) for k, x in enumerate((-.42, -.14, .14, .42))]
    for s, n in ((-1, 'L'), (1, 'R')): f.bone('brow' + n, 'cab', (s * .34, 1.40, ZF)); f.bone('kn' + n, 'top', (s * .40, 1.62, .33))
    f.add('cab', rounded((1.400, 1.430, .780), .045, at=(0, .725, 0)), 'cloth', 'cab', dens=1.1, contact=.4); f.add('corner', [rounded((.150, .150, .150), .030, at=(s * .640, y, z * .335)) for s in (-1, 1) for y in (.070, 1.385) for z in (-1, 1)], 'gold', 'cab', contact=.4)
    f.add('head', rounded((1.300, .400, .640), .050, at=(0, 1.660, -.02), taper=.95), 'skin', 'top', dens=1.1, contact=.5); f.add('panel', rounded((1.120, .190, .030), .010, at=(0, 1.620, .305)), 'gold', 'top', contact=.4); f.add('grip', pipe([(-.30, 1.850, .12), (-.26, 1.905, .12), (.26, 1.905, .12), (.30, 1.850, .12)], .030, 8, 9), 'gold', 'top', contact=.4)
    f.add('knobL', [turned([(0, 0), (.052, 0), (.054, .030), (.042, .052), (0, .054)], 14, at=(-.40 + .17 * k, 1.620, .318), shape=lambda a, y: 1 + .06 * np.cos(a * 7), **Z) for k in range(2)], 'red', 'top', contact=.5); f.mirror('knobL'); f.add('lamp', globe((0, 1.620, .325), (.045, .045, .030), 12, 8), 'lamp', 'top', contact=.5)
    f.add('rim', ring((0, .560, ZF - .010), .400, .058, 34, 8, deg=(90, 0, 0)), 'gold', 'mouth', contact=.4); f.add('hole', turned([(0, -.040), (.372, -.040), (.372, .006), (.250, .004), (.120, .004), (0, .004)], 30, at=(0, .560, ZF), edge=99, **Z), 'cone', lambda V: (lambda w: {'jaw': w, 'mouth': 1 - w})(np.clip((.50 - V[:, 1]) / .28, 0, 1)), contact=0, line=.4); f.add('dust', turned([(0, -.020), (.125, -.020), (.125, .006), (.108, .034), (.062, .056), (0, .064)], 18, at=(0, .560, ZF), **Z), 'red', 'cone', contact=0)
    o = lambda a, r, z=0.: (np.cos(a) * r, .560 + np.sin(a) * r, ZF + z)                                                          # noqa: E731
    f.add('lipU', pipe([o(a, .345, .022) for a in np.linspace(-.02, np.pi + .02, 17)], [.030] + [.050] * 15 + [.030], 9, 19), 'lip', 'mouth', contact=.4); f.add('lipD', pipe([o(a, .345, .026) for a in np.linspace(.02, -np.pi - .02, 17)], [.030] + [.054] * 15 + [.030], 9, 19), 'lip', 'jaw', contact=.4)
    f.add('teethU', teeth([o(a, .305, .024) for a in np.linspace(2.75, .39, 9)], 8, [.10, .15, .12, .17, .17, .12, .15, .10], (0, -1, .10), .042, jitter=.1, shrink=0, skip=(5,)), 'bone', 'mouth', contact=.1, line=.8); f.add('gold', horn((.105, .845, ZF + .024), (.112, .690, ZF + .050), .042, (0, 0, .01), 7, 4), 'gold', 'mouth', contact=.1, line=.8); f.add('teethD', teeth([o(a, .300, .028) for a in np.linspace(-2.70, -.44, 9)], 7, [.09, .13, .10, .14, .10, .13, .09], (0, 1, .10), .042, jitter=.1, shrink=0), 'bone', 'jaw', contact=.1, line=.8)
    f.eye('eyeL', (-.340, 1.215, ZF + .010), .195, 'cab', deg=(0, -5, 0), flat=.62, iris=c['iris'], pupil=.30, irisr=.60, white='#fffbe8', lid=c['lid'], lidopen=24, lidtilt=-16, glow=.8, veins=10, dens=1.4, n=18); clean(f, 'eyeL'); f.deepen(1.09, 'lidL')
    f.add('browL', pipe([(-.560, 1.375, ZF + .040), (-.430, 1.440, ZF + .085), (-.270, 1.415, ZF + .110), (-.130, 1.325, ZF + .100)], [.020, .044, .048, .030], 8, 9, flat=.8), 'fur', 'browL', contact=.3); f.mirror('browL')
    f.add('plateN', rounded((.170, .260, .030), .012, at=(0, 1.190, ZF)), 'gold', 'cab', contact=.4); f.add('nose', merge(rounded((.060, .180, .050), .016, at=(0, 1.190, ZF + .050)), globe((0, 1.130, ZF + .085), (.075, .066, .062), 14, 9)), 'red', 'nose', contact=.4); f.add('snot', globe((.050, 1.060, ZF + .100), .055, 12, 8), 'bubble', 'snot', contact=0, line=.6)
    f.add('tube', turned([(0, 1.845), (.055, 1.845), (.058, 1.880), (.050, 1.885), (.054, 1.960), (.046, 2.010), (.020, 2.040), (0, 2.046)], 14, at=(-.42, 0, -.06), zones=['gold'] * 3 + ['tube'] * 4), 'tube', 't0', contact=.3); [f.again('tube', 'tube%d' % k, 't%d' % k, pos=(.28 * k, 0, 0)) for k in range(1, 4)]
    if horns: f.add('hornL', horn((-.600, 1.720, .0), (-1.020, 2.130, .10), .120, (-.16, -.10, 0), 10, 9), 'bone', 'top', contact=.4); f.mirror('hornL')
    if stache: f.add('stacheL', pipe([(-.030, 1.010, ZF + .070), (-.180, .990, ZF + .095), (-.380, 1.010, ZF + .080), (-.540, .930, ZF + .050), (-.610, .800, ZF + .035)], [.040, .062, .056, .040, .010], 8, 13, flat=.7, up=(0, 0, 1)), 'fur', 'nose', contact=.4); f.mirror('stacheL')
    f.add('cable', pipe([(.45, .30, -.38), (.50, .26, -.52), (.42, .05, -.56), (.20, .030, -.60), (-.10, .030, -.52), (-.36, .030, -.60)], .024, 6, 15), 'fur', 'cab', contact=.3); f.add('back', rounded((1.060, .560, .024), .008, at=(0, .92, -.392)), 'panelb', 'cab', contact=.4)
    f.coat('cloth', c['body'], shade=c['bodys'], hi=c['bodyh'], shine=.03, scuff=.5, dots=.6); f.coat('skin', c['head'], shade=c['heads'], hi=c['headh'], shine=.04); f.coat('gold', '#ffc62a', shade='#b8501c', hi='#fff4b0', shine=.35); f.coat('red', c['nose'], shade=c['noses'], hi='#ffd8d0', shine=.35); f.coat('lamp', '#aaff5a', shade='#3aa83a', shine=.4, glow=.9); f.coat('cone', '#4a1470', shade='#1c0630', light=0, shine=0); f.coat('lip', c['lip'], shade=c['lips'], hi='#ffd8ea', shine=.35)
    f.coat('bone', '#fffbe8', shade='#e6a85a', shine=.3); f.coat('fur', c['fur'], shade='#140a30', hi=c['headh'], shine=.08); f.coat('bubble', '#c8ffe8', shade='#4ac8b0', hi='#ffffff', shine=.8, glow=.2); f.coat('tube', '#ffd86a', shade='#ff7a2a', hi='#ffffff', shine=.5, glow=.75); f.coat('panelb', '#5a4a9c', shade='#2a1c60', shine=.05)

    @f.under
    def pat(t):
        P = t.P; b = t.at('cab'); r = np.hypot(P[:, 0], P[:, 1] - .560); fr = P[:, 2] > .37; t.fill(b * fr * (np.maximum(np.abs(P[:, 0]) - .600, np.abs(P[:, 1] - .725) - .620) < 0), c['front']); w = b * fr * (np.maximum(np.abs(P[:, 0]) - .585, np.abs(P[:, 1] - .725) - .605) < 0); u, v = np.mod((P[:, 0] + P[:, 1]) / .075, 1), np.mod((P[:, 0] - P[:, 1]) / .075, 1); t.fill(w * ((u < .16) | (v < .16)), c['weave']); t.fill(w * t.edge(np.abs(np.maximum(np.abs(P[:, 0]) - .592, np.abs(P[:, 1] - .725) - .612)) - .008), '#ffc62a')
        t.fill(t.at('cone') * t.bands(r, .072, .32), '#8a2ab8'); t.fill(t.at('head') * (P[:, 2] < .30) * t.bands(P[:, 0] + .5 * P[:, 1], .20, .30), c['stripe']); t.fill(t.at('back') * t.bands(P[:, 1], .070, .30) * (np.abs(P[:, 0]) < .46), '#1c1040')

    def bolt(cv): cv.shape([(8, 46, 1), (-24, -4, 1), (-4, -2, 1), (-14, -46, 1), (26, 10, 1), (4, 8, 1), (20, 46, 1)], '#ffd23a', 4.5, tone='#e0701c', smooth=False)

    @f.over
    def ink(t):
        [t.decal((s * .70, .74, 0), (s, 0, 0), .56, bolt, on='cab', depth=.03) for s in (-1, 1)]
        for s in (-1, 1): t.stroke([(s * .16, 1.045, ZF), (s * .32, .990, ZF), (s * .53, 1.030, ZF)], .015, on='cab', depth=.03); t.stroke([(s * .46, .84, ZF), (s * .53, .78, ZF), (s * .56, .70, ZF)], .014, on='cab', depth=.03); [t.stroke([(s * (.12 + .07 * k), 1.690, .325), (s * (.12 + .07 * k), 1.665, .325)], .006, on='panel', depth=.02) for k in range(5)]

    def sleep(p, t, u):
        b = .5 - .5 * np.cos(TAU * u); p.squash('cab', 1 + .030 * b).rot('top', 0, 0, 1.2 * wave(u, 1)).move('jaw', y=.105 + .040 * b).move('mouth', y=-.030).size('mouth', .86 - .06 * b, .55 + .25 * b, 1).move('cone', z=.02 * b); q = key(u, (0, .25), (.50, 1.5, 'ease'), (.93, .32, 'ease'), (1, .25)); p.size('snot', q)
        for n, s in (('L', -1), ('R', 1)): p.rot('lid' + n, 92).rot('brow' + n, 0, 0, s * 13).move('brow' + n, y=-.030 - .012 * b)
        [p.size('t%d' % k, .92, .50, .92) for k in range(4)]; p.rot('nose', 3 * wave(u, 1), 0, 0)

    def awake(p, u, k=1.):
        K = float(np.exp(-np.mod(u * 4, 1) * 3.4)); K = K * (1 - float(np.exp(-np.mod(u * 4, 1) * 60))); p.size('snot', .001); p.squash('cab', 1 - .050 * K * k).move('mouth', z=.030 * K).size('mouth', 1 + .07 * K, 1 + .07 * K, 1).move('jaw', y=-.060 * K).move('cone', z=.060 * K).size('cone', 1 + .25 * K).rot('top', -2.5 * K, 0, 2.6 * wave(u, 2) * k).move('top', y=.045 * K); p.rot('nose', -8 * K, 0, 5 * wave(u, 2))
        for n, s in (('L', -1), ('R', 1)): p.size('eye' + n, 1 + .13 * K).rot('eye' + n, 4 * wave(u, 2), 13 * wave(u, 1), 0).rot('lid' + n, -10 - 12 * K).rot('brow' + n, 0, 0, s * (-7 - 10 * K)).move('brow' + n, y=.050 * K)
        for q in range(4): h = float(np.exp(-np.mod(u * 4 - q * .10, 1) * 3)); p.size('t%d' % q, 1 + .10 * h, .85 + .50 * h, 1 + .10 * h)

    def wake(p, t, u):
        o = key(t, (0, 0), (.10, -.15, 'ease'), (.26, 1.18, 'out'), (.40, 1, 'ease')); r = key(t, (0, 0), (.22, 0), (.34, 1, 'out'), (.80, .92), (1.0, 0, 'ease')); j = .14 * bump(t, .16, .46); p.move('cab', y=j).squash('cab', key(t, (0, 1), (.12, .90, 'ease'), (.26, 1.14, 'out'), (.44, .92, 'in'), (.60, 1.02, 'ease'), (.75, 1))).move('jaw', y=.105 * (1 - o) - .13 * r).move('mouth', y=-.030 * (1 - o) + .02 * r).size('mouth', .86 + .14 * o, .55 + .45 * o, 1).move('cone', z=.05 * r + .02 * np.sin(t * 90) * r); p.size('snot', .25 + 1.6 * ramp(t, 0, .12) if t < .13 else .001); p.rot('top', -7 * r, 0, 4 * np.sin(t * 30) * r).move('top', y=.10 * bump(t, .2, .55))
        for n, s in (('L', -1), ('R', 1)): p.rot('lid' + n, 92 * (1 - ramp(t, .10, .22)) - 18 * r).size('eye' + n, 1 + .24 * r).rot('brow' + n, 0, 0, s * (13 * (1 - o) - 16 * r)).move('brow' + n, y=-.030 * (1 - o) + .090 * r)
        [p.size('t%d' % k, 1, .50 + .50 * o + .6 * bump(t, .22 + .05 * k, .62 + .05 * k), 1) for k in range(4)]
    f.clip('idle', 2.8, loop=True, fn=lambda p, t, u: awake(p, 0, 0) if False else [p.size('snot', .001), p.squash('cab', 1 + .012 * wave(u, 1)), [p.rot('lid' + n, 6 + 76 * bump(u, .46, .53)).rot('eye' + n, 0, 12 * key(u, (0, 0), (.5, 0), (.56, 1), (.72, 1), (.78, -1), (.94, -1), (1, 0)), 0) for n in 'LR']])
    if 'sleep' in need: f.clip('sleep', 3.0, loop=True, fn=sleep); f.clip('wake', 1.0, fn=wake, events=[(.24, 'roar'), (.44, 'thud')])
    f.clip('play', BAR if floor == 3 else 60. / 172 * 4, loop=True, fn=lambda p, t, u: awake(p, u), events=[]); f.point('switch', 'nose', (0, 0, .06)); return f


@scene
def amp(): return stack('amp', 3, 'sleep wake play', dict(body='#6a3ad8', bodys='#2c1280', bodyh='#d0b0ff', head='#ff7a2a', heads='#a82a3a', headh='#ffe0a0', front='#3a1c8a', weave='#8a5af0', stripe='#ffb03a', nose='#ff2f4c', noses='#8a0c40', lip='#ff4fa8', lips='#a0126a', iris='#6aff5a', lid='#29c7d6', fur='#2a1660'))


@scene
def bassamp(): return stack('bassamp', 2, 'play', dict(body='#e8322a', bodys='#7a0c40', bodyh='#ffc0a0', head='#22b0a8', heads='#1a4a8a', headh='#c8fff0', front='#7a1230', weave='#ff6a3a', stripe='#5ae8c8', nose='#ffb01f', noses='#c0501c', lip='#8a3af0', lips='#3c108a', iris='#ffd21f', lid='#ff9a2a', fur='#3a1440'), horns=True, stache=True)


@scene
def pendulum():
    """Clock hand with an axe at its end. Pivot at the origin, 4.4 long, swings across in its own X."""
    f = S('pendulum', 4.4, 3, 'swing', height=4.4, tex=2048, pen=.0080, outline=1.2, open_=.15, light=(-.4, .5, .76), show=dict(far=8, lift=4.6, zoom=.9, views=((0, 2), (40, 8), (90, 2), (180, 2)), close=dict(yaw=14, pitch=4, zoom=4.2, at=(0, -4.02, 0)), close2=dict(yaw=-28, pitch=-6, zoom=4.0, at=(0, -.2, 0)), strip=(12, 3)))
    f.bone('rod', 'root', (0, 0, 0)); f.bone('blade', 'rod', (0, -3.70, 0)); f.bone('mid', 'rod', (0, -2.1, 0)); f.bone('jaw', 'blade', (0, -4.10, .05))
    half = [(-.035, -3.62, 1), (-.060, -3.74), (-.150, -3.80), (-.300, -3.70), (-.420, -3.56, 1), (-.452, -3.80), (-.430, -4.02), (-.340, -4.22), (-.190, -4.36), (0, -4.400)]; out = half + [(-x[0],) + tuple(x[1:]) for x in half[-2::-1]]
    f.eye('eyeA', (0, -3.890, .035), .125, 'blade', deg=(0, 0, 0), flat=.70, iris='#ff3f3a', pupil=.28, irisr=.60, white='#fffbe8', lid='#ffb01f', lidopen=26, glow=.8, veins=8, dens=1.5, both=False, n=18); clean(f, 'eyeA'); f.eye('eyeB', (0, -2.060, .030), .110, 'mid', deg=(0, 0, 0), flat=.70, iris='#29c7f0', pupil=.36, irisr=.60, white='#fffbe8', lid='#ff5fa8', lidopen=22, glow=.6, veins=5, dens=1.4, both=False, n=16); clean(f, 'eyeB')
    f.add('teeth', teeth([(-.200, -4.120, .036), (-.10, -4.160, .042), (0, -4.172, .044), (.10, -4.160, .042), (.200, -4.120, .036)], 7, [.045, .070, .055, .080, .055, .070, .045], (0, -1, .1), .024, jitter=.1, shrink=0), 'bone', 'blade', contact=.1, line=.8); f.add('lip', pipe([(-.225, -4.095, .034), (-.11, -4.140, .042), (0, -4.154, .044), (.11, -4.140, .042), (.225, -4.095, .034)], .017, 7, 13), 'lip', 'blade', contact=.4)
    f.coat('steel', '#a8c8f0', shade='#4a4ab0', hi='#ffffff', shine=.10, scuff=.4); f.coat('gold', '#ffc62a', shade='#b8501c', hi='#fff4b0', shine=.4); f.coat('wood', '#e8642a', shade='#8a1c3c', hi='#ffd08a', shine=.10); f.coat('pink', '#ff4fa8', shade='#8a1470', hi='#ffd0ea'); f.coat('bone', '#fffbe8', shade='#e6b46a', shine=.3); f.coat('lip', '#c81e5a', shade='#6a0a40', shine=.3)

    @f.under
    def pat(t):
        P = t.P; a = t.at('axe'); r = np.hypot(P[:, 0], (P[:, 1] + 3.72) * 1.02); e = np.hypot(P[:, 0], P[:, 1] + 3.86); t.fill(a * (e > .425), '#fff8ff'); t.fill(a * t.line(e - .415, .008), '#4a4ab0'); t.fill(a * (e < .245), '#6a2ad0'); t.fill(a * t.line(e - .245, .010), '#ffc62a'); t.fill(a * (((P[:, 0] / .205) ** 2 + ((P[:, 1] + 4.15) / .110) ** 2) < 1) * (P[:, 1] < -4.12), '#5a0a3c'); t.fill(t.at('rodm') * t.bands(P[:, 1] + .02 * np.sin(np.arctan2(P[:, 0], P[:, 2])), .26, .5), '#ffc23a')

    @f.over
    def ink(t):
        for z in (-1, 1):
            for s in (-1, 1): h = z * .034; t.stroke([(s * .035, -3.755, h), (s * .110, -3.715, h), (s * .210, -3.730, h)], .018, on='axe', depth=.03, taper=(.1, .4)); t.stroke([(s * .330, -3.66, h), (s * .345, -3.78, h), (s * .325, -3.90, h)], .007, on='axe', depth=.03); t.stroke([(s * .375, -3.72, h), (s * .385, -3.84, h)], .006, on='axe', depth=.03); t.stroke([(s * .235, -4.07, h), (s * .262, -4.09, h), (s * .258, -4.13, h)], .008, on='axe', depth=.03)
            for k in range(12): a = k * TAU / 12; t.stroke([(np.sin(a) * .090, np.cos(a) * .090, z * .062), (np.sin(a) * .118, np.cos(a) * .118, z * .062)], .008 if k % 3 == 0 else .005, on='hub', depth=.03)
            t.stroke([(0, 0, z * .062), (0, .078, z * .062)], .010, on='hub', depth=.03); t.stroke([(0, 0, z * .062), (.052, -.030, z * .062)], .010, on='hub', depth=.03)
    f.both()
    f.add('axe', plate(Comicpts(out, 4), .060, .016), 'steel', 'blade', dens=1.1, contact=.4); f.add('sock', turned([(0, -3.83), (.075, -3.82), (.092, -3.78), (.080, -3.60), (.100, -3.56), (.090, -3.51), (.050, -3.48), (0, -3.48)], 14), 'gold', 'blade', contact=.5)
    f.add('rodm', pipe([(0, -.05, 0), (0, -1.0, 0), (0, -2.0, 0), (0, -3.0, 0), (0, -3.60, 0)], .034, 8, 9), 'wood', 'rod', contact=.5, dens=.8); f.add('rings', [turned([(0, y - .05), (.055, y - .05), (.070, y), (.055, y + .05), (0, y + .05)], 12) for y in (-.62, -1.35, -2.85)], 'gold', 'rod', contact=.4)
    f.add('hub', turned([(0, -.060), (.130, -.060), (.150, -.040), (.150, .040), (.130, .060), (0, .060)], 20, **Z), 'gold', 'rod', contact=.4); f.add('wingL', plate(Comicpts([(-.05, -2.02, 1), (-.20, -1.86), (-.36, -1.80, 1), (-.30, -1.96), (-.33, -2.08, 1), (-.22, -2.10), (-.20, -2.24, 1), (-.08, -2.18)], 4), .030, .008), 'pink', 'mid', contact=.4); f.mirror('wingL')

    def look(p, x, sq=0.):
        for b in ('eyeA', 'eyeB', 'b_eyeA', 'b_eyeB'):
            if b in f.sk.names: p.rot(b, 0, 26 * x * (-1 if b[0] == 'b' else 1), 0)
        for b in ('lidA', 'lidB', 'b_lidA', 'b_lidB'):
            if b in f.sk.names: p.rot(b, sq)
    f.clip('idle', 2.8, loop=True, fn=lambda p, t, u: look(p, key(u, (0, 0), (.2, 0), (.26, 1), (.45, 1), (.52, -1), (.8, -1), (.86, 0), (1, 0)), 80 * bump(u, .48, .55))); f.clip('swing', BAR, loop=True, fn=lambda p, t, u: [p.rot('rod', 0, 0, 29.2 * wave(u, 1)), look(p, float(np.cos(TAU * u)), -14 * abs(float(np.cos(TAU * u))) ** 2)]); return f


@scene
def scanner():
    """A gate that has seen everything: one tired eye, one lamp on each side that goes up and down."""
    f = S('scanner', 3.2, 3, 'scan', height=2.8, tex=2048, pen=.0095, outline=1.2, light=(-.35, .75, .56), show=dict(far=7, zoom=.92, views=((0, 3), (34, 8), (90, 6), (180, 3)), close=dict(yaw=12, pitch=2, zoom=2.0, at=(0, 2.30, 0)), close2=dict(yaw=24, pitch=6, zoom=.92, clip='scan', frame=20), strip=(16, 5)))
    f.bone('head', 'root', (0, 2.45, 0)); f.bone('eye0', 'head', (0, 2.50, .12)); f.bone('cap', 'head', (0, 2.66, 0)); [f.bone('s' + n, 'root', (s * 1.40, 1.30, 0)) for s, n in ((-1, 'L'), (1, 'R'))]; f.bone('stL', 'head', (-.06, 2.18, .20)); f.bone('stR', 'head', (.06, 2.18, .20))
    f.add('postL', rounded((.300, 2.300, .225), .045, at=(-1.430, 1.150, .1155)), 'white', 'root', contact=0); f.mirror('postL'); f.add('footL', rounded((.360, .120, .285), .035, at=(-1.420, .060, .1455)), 'blue', 'root', contact=.5); f.mirror('footL')
    f.add('beam', plate(Comicpts([(-1.580, 2.24, 1), (-1.590, 2.52), (-1.42, 2.70), (-1.0, 2.775), (0, 2.790), (1.0, 2.775), (1.42, 2.70), (1.590, 2.52), (1.580, 2.24, 1), (1.02, 2.26), (.72, 2.16), (.46, 2.06), (0, 2.030), (-.46, 2.06), (-.72, 2.16), (-1.02, 2.26)], 5), .245, .045).at((0, 0, .1235)), 'white', 'head', dens=1.1, contact=.4)
    f.add('slotL', rounded((.090, 1.900, .020), .008, at=(-1.430, 1.200, .228)), 'dark', 'root', contact=0); f.mirror('slotL'); f.add('scanL', [rounded((.250, .180, .085), .028, at=(-1.430, 1.300, .2755)), rounded((.050, .120, .240), .014, at=(-1.250, 1.300, .150))], 'red', 'sL', contact=0); f.mirror('scanL'); f.add('lensL', globe((-1.430, 1.300, .320), (.055, .055, .026), 12, 8), 'lamp', 'sL', contact=.4); f.mirror('lensL')
    f.eye('eyeA', (0, 2.440, .235), .225, 'head', deg=(4, 0, 0), flat=.62, iris='#ff3f3a', pupil=.32, irisr=.58, white='#fffbe8', lid='#7ac0ff', lidopen=36, glow=.7, veins=10, dens=1.4, both=False, n=20); clean(f, 'eyeA')  # no lower lid: the flat ball came through it when it looked up or down
    f.add('capb', [turned([(0, 2.640), (.350, 2.640), (.372, 2.665), (.350, 2.690), (.330, 2.700), (.300, 2.745), (.200, 2.785), (0, 2.795)], 22, at=(0, 0, .13), scale=(1, 1, .80), zones=['blue2'] * 3 + ['blue'] * 4)], 'blue', 'cap', contact=.4); f.add('visor', sheet(lambda u, v: np.stack([np.sin((u - .5) * 2.4) * (.30 + .12 * v), 2.655 - .070 * v - .03 * (np.abs(u - .5) * 2) ** 2 * v, .20 + np.cos((u - .5) * 2.4) * (.12 + .20 * v)], -1), 13, 5, .018), 'dark', 'cap', contact=.4); f.add('badge', plate(Comicpts([(0, .07, 1), (-.055, .045), (-.045, -.02), (0, -.065, 1), (.045, -.02), (.055, .045)], 4), .022, .006).at((0, 2.742, .362), (-22, 0, 0)), 'gold', 'cap', contact=.4, line=.8)
    f.add('stL', pipe([(-.015, 2.185, .262), (-.140, 2.180, .285), (-.310, 2.205, .275), (-.440, 2.150, .260), (-.500, 2.080, .250)], [.036, .064, .056, .036, .010], 8, 12, flat=.75, up=(0, 0, 1)), 'fur', 'stL', contact=.4); f.mirror('stL')
    f.add('lamps', [globe((s * x, 2.560, .240), .038, 10, 7) for x in (.86, 1.02, 1.18) for s in (-1, 1)], 'lamp2', 'head', contact=.4, line=.7)
    f.coat('white', '#e8f0ff', shade='#8a8ae0', hi='#ffffff', shine=.03, scuff=.5, dots=.6, ao=.05); f.coat('blue', '#2a5ae8', shade='#14207a', hi='#a8d0ff', shine=.10); f.coat('blue2', '#1c2a80', shade='#0c1040', shine=.10); f.coat('dark', '#2a1c60', shade='#0e0828', shine=.15, ao=0); f.coat('red', '#ff3f4c', shade='#8a0c40', hi='#ffc0b0', shine=.25); f.coat('lamp', '#ff6a5a', shade='#ff2f3a', hi='#ffffff', shine=.5, glow=1.); f.coat('lamp2', '#8aff6a', shade='#2ab04a', shine=.5, glow=.8); f.coat('gold', '#ffc62a', shade='#b8501c', shine=.4); f.coat('fur', '#7a4a2a', shade='#3a1430', hi='#e8b080', shine=.08)

    @f.under
    def pat(t): P = t.P; t.fill(t.at('postL') * (P[:, 1] < .62) * t.bands(P[:, 1] + P[:, 0], .24, .5), '#ffc21f'); t.fill(t.at('beam') * (P[:, 1] < 2.30) * (np.abs(P[:, 0]) > 1.05), '#2a5ae8'); t.fill(t.at('postL') * (P[:, 1] > 2.16), '#2a5ae8')

    @f.over
    def ink(t):
        t.stroke([(-.38, 2.60, .25), (-.22, 2.655, .25), (0, 2.66, .25), (.22, 2.655, .25), (.38, 2.60, .25)], .022, on='beam', depth=.05, taper=(.3, .3)); t.stroke([(-.20, 2.105, .25), (0, 2.078, .25), (.20, 2.105, .25)], .014, on='beam', depth=.05)
        for s in (-1, 1): t.stroke([(s * .20, 2.255, .25), (s * .32, 2.290, .25), (s * .40, 2.355, .25)], .012, on='beam', depth=.05); t.stroke([(s * .24, 2.225, .25), (s * .36, 2.250, .25)], .009, on='beam', depth=.05); [t.stroke([(s * (.56 + .07 * k), 2.40, .25), (s * (.56 + .07 * k), 2.56, .25)], .010, '#8a8ae0', on='beam', depth=.05) for k in range(3)]
    f.both()

    def each(fn): [fn(b, -1 if b[0] == 'b' else 1) for q in ('', 'b_') for b in (q + 'eyeA', q + 'lidA', q + 'lowA') if b in f.sk.names]

    def guard(p, u, lid, yaw, wide=0.):
        def one(b, s):
            if 'eyeA' in b: p.rot(b, 0, yaw * s, 0).size(b, 1 + wide)
            elif 'lidA' in b: p.rot(b, lid)
            else: p.rot(b, 0 if lid > 0 else 8)
        each(one)
    fin = [n for n in f.sk.names if n[-3:] in ('stL', 'stR')]

    def idle(p, t, u): guard(p, u, 14 + 70 * bump(u, .40, .47) + 22 * bump(u, .70, .98), 14 * key(u, (0, 0), (.1, 0), (.16, 1), (.36, 1), (.44, -1), (.66, -1), (.72, 0), (1, 0))); [p.rot(n, 0, 0, 3 * wave(u, 2)) for n in fin]

    def scan(p, t, u):
        y = .5 - .5 * np.cos(TAU * u); [p.move(n, y=-.78 + 1.42 * y) for n in f.sk.names if n in ('sL', 'sR', 'b_sL', 'b_sR')]; guard(p, u, -16 + 90 * bump(u, .92, .99), 0)
        for b in ('eyeA', 'b_eyeA'):
            if b in f.sk.names: p.rot(b, 12 - 22 * y)
        [p.rot(n, 0, 0, (6 if n[-1] == 'L' else -6) * wave(u, 6)) for n in fin]; p.move('cap', y=.030 * abs(wave(u, 3)))
    f.clip('idle', 4.0, loop=True, fn=idle); f.clip('scan', 2.4, loop=True, fn=scan); return f


@scene
def mirrorball():
    """The coolest thing in the room. The ball turns, the glasses stay."""
    f = S('mirrorball', .9, 3, '', height=.9, tex=1024, pen=.0045, light=(-.4, .65, .65), show=dict(far=5, lift=2.2, views=((0, 2), (38, 10), (90, 4), (180, 4)), close=dict(yaw=18, pitch=-6, zoom=1.25), close2=dict(yaw=-34, pitch=-20, zoom=1.2), strip=(14, -4)))
    R = .430; f.bone('hang', 'root', (0, 0, 0)); f.bone('ball', 'hang', (0, 0, 0)); f.bone('face', 'hang', (0, 0, 0)); f.bone('jaw', 'face', (0, -.15, .35)); f.bone('shades', 'face', (0, .10, .40))
    f.add('ball', globe((0, 0, 0), R, 32, 16), 'tile', 'ball', dens=1.2, contact=0); f.add('cap', turned([(0, .405), (.120, .400), (.130, .425), (.105, .450), (.035, .465), (.028, .500), (0, .505)], 16), 'gold', 'hang', contact=.4); f.add('loop', ring((0, .520, 0), .032, .011, 12, 6, deg=(90, 0, 0)), 'gold', 'hang', contact=.3)
    lens = Comicpts([(-.030, .045, 1), (-.055, -.060), (-.150, -.125), (-.260, -.080), (-.300, .060, 1), (-.170, .078)], 5); W = lambda m: m.warp(lambda V: np.stack([V[:, 0], V[:, 1], V[:, 2] - .95 * V[:, 0] ** 2], 1))                          # noqa: E731
    f.add('lensL', W(plate(lens, .050, .014)).at((0, .100, .452)), 'lens', 'shades', contact=.4); f.mirror('lensL'); f.add('bar', W(pipe([(-.300, .055, 0), (-.15, .080, 0), (0, .050, 0), (.15, .080, 0), (.300, .055, 0)], .017, 7, 13)).at((0, .100, .456)), 'pink', 'shades', contact=.3); f.add('armL', pipe([(-.298, .155, .370), (-.400, .150, .240), (-.448, .140, .060), (-.450, .100, -.020)], .014, 6, 7), 'pink', 'shades', contact=.4); f.mirror('armL')
    on = lambda x, y, k: np.stack([x, y, np.sqrt(np.maximum((R + k) ** 2 - x * x - y * y, 1e-4))], -1); hi_ = lambda x: -.140 + .070 * (x / .200) ** 2; lo_ = lambda x: -.290 + .220 * np.abs(x / .200) ** 2.4                     # noqa: E731
    f.add('hole', sheet(lambda u, v: on((u - .5) * .392, hi_((u - .5) * .392) * (1 - v) + lo_((u - .5) * .392) * v, .009), 15, 7, .006), 'throat', 'face', contact=0, line=.4); xs = np.linspace(-.204, .204, 15); th = np.interp(np.abs(xs), [0, .15, .204], [.021, .020, .011])
    f.add('lipU', pipe(on(xs, hi_(xs) + .006, .012), th, 8, 15), 'lip', 'face', contact=.3); f.add('lipD', pipe(on(xs, lo_(xs) - .004, .012), th * 1.1, 8, 15), 'lip', 'jaw', contact=.3); q = [on(x, hi_(x) - .012, .016) for x in np.linspace(-.150, .150, 9)]
    tooth = lambda x: rounded((.045, .052, .018), .008, at=tuple(on(np.float64(x), hi_(x) - .032, .012)), deg=(20, np.degrees(np.arcsin(x / R)), 0))                              # noqa: E731
    f.add('teeth', [tooth(x) for x in (-.150, -.100, -.050, 0., .100, .150)], 'bone', 'face', contact=0, line=.8); f.add('gold', tooth(.050), 'gold', 'face', contact=0, line=.8); f.add('tongue', sheet(lambda u, v: on((u - .5) * .20, -.272 + .055 * v * (1 - (2 * u - 1) ** 2), .014), 9, 4, .006), 'tongue', 'jaw', contact=0, line=.7)
    f.coat('tongue', '#ff6a8c', shade='#b01a5a', hi='#ffd0d8', shine=.2)
    f.coat('tile', '#c8d8ff', shade='#5a4ac8', hi='#ffffff', shine=.05, scuff=0, dots=.18, ao=0, solid=.3); f.coat('gold', '#ffc62a', shade='#b8501c', hi='#fff4b0', shine=.5); f.coat('lens', '#1c1040', shade='#08041c', hi='#8a5af0', shine=.7); f.coat('pink', '#ff3f9c', shade='#8a1470', hi='#ffd0ea', shine=.4); f.coat('throat', '#6a0a40', shade='#2a0420', light=0); f.coat('lip', '#ff6a2a', shade='#a82a2a', hi='#ffe0b0', shine=.35); f.coat('bone', '#ffffff', shade='#d8b0e0', shine=.4, ao=.1)

    @f.under
    def pat(t):
        P = t.P; b = t.at('ball'); lat = np.arcsin(np.clip(P[:, 1] / R, -1, 1)); i = np.floor((lat / np.pi + .5) * 15); n = np.maximum(np.round(30 * np.cos((i + .5) / 15 * np.pi - np.pi / 2)), 3); a = (np.arctan2(P[:, 0], P[:, 2]) / TAU + .5) * n; j = np.floor(a); h = np.mod(np.sin(i * 12.9898 + np.mod(j, n) * 78.233) * 43758.5453, 1)
        for lo, hi, c in ((0, .16, '#ffffff'), (.16, .30, '#8af0ff'), (.30, .42, '#ff9ae0'), (.42, .52, '#ffe07a'), (.52, .66, '#9a8af8'), (.66, .74, '#6a5ae0')): t.fill(b * (h >= lo) * (h < hi), c)
        v = np.mod((lat / np.pi + .5) * 15, 1); d = np.minimum(np.minimum(v, 1 - v) * np.pi * R / 15, np.minimum(a - j, 1 - a + j) * TAU * R * np.cos(lat) / n); t.fill(b * t.edge(d - .0048), '#2a1a6a')

    @f.over
    def ink(t):
        for x in (-.215, -.135): t.stroke([(x - .02, .070, .46), (x + .035, .150, .46)], .010 if x < -.2 else .006, '#ff9ae0', on='lensL', depth=.08, taper=(.1, .1))
    f.clip('idle', BAR * 4, loop=True, fn=lambda p, t, u: [p.turn('ball', rot((0, 360 * u, 0))), p.rot('hang', 2 * wave(u, 4), 0, 3 * wave(u, 4, .25)), p.rot('face', 0, 7 * wave(u, 2), 0).move('jaw', y=-.018 * abs(wave(u, 8)) + .006), p.rot('shades', 10 * bump(u, .70, .82), 0, 2.5 * wave(u, 8))]); return f


@scene
def disc():
    """The golden record: a ring to fly through. The script spins it round Y."""
    f = S('disc', 2.4, 3, '', height=2.4, tex=2048, pen=.0085, outline=1.2, weld=(('ring', 'zring'),), light=(-.4, .65, .65), show=dict(far=8, lift=1.6, views=((0, 2), (38, 10), (80, 4), (180, 4)), close=dict(yaw=16, pitch=4, zoom=1.9, at=(0, .75, 0)), close2=dict(yaw=-30, pitch=10, zoom=1.1), strip=(14, 4)))
    f.bone('all', 'root', (0, 0, 0)); f.bone('wingL', 'all', (-1.12, .10, 0)); f.bone('wingR', 'all', (1.12, .10, 0)); f.bone('jaw', 'all', (0, .70, .06)); f.bone('star', 'all', (0, 0, 0))
    f.add('ring', turned([(.640, .0), (.655, .055), (.700, .070), (.760, .050), (1.120, .046), (1.165, .066), (1.195, .040), (1.200, .0)], 56, zones=['lab', 'lab', 'lab', 'gold', 'rim', 'rim', 'rim'], **Z), 'gold', 'all', dens=1.05, contact=.3)
    f.eye('eyeL', (-.200, .985, .055), .130, 'all', deg=(0, -4, 0), flat=.70, iris='#ff3f9c', pupil=.36, irisr=.62, white='#fffbe8', lid='#ff7a2a', lidopen=20, lidtilt=10, glow=.6, veins=0, dens=1.5, n=16); clean(f, 'eyeL')
    f.add('lipU', pipe([(-.290, .770, .062), (-.15, .735, .078), (0, .724, .082), (.15, .735, .078), (.290, .770, .062)], [.012, .026, .028, .026, .012], 7, 13), 'lip', 'all', contact=.4); f.add('fang', teeth([(-.20, .738, .076), (0, .720, .084), (.20, .738, .076)], 6, [.050, .070, .050, .050, .070, .050], (0, -1, .1), .025, jitter=.1, shrink=0), 'bone', 'all', contact=.1, line=.8)
    feather = lambda k: horn((-1.13, .02 + .10 * k, 0), (-1.42 - .06 * k + .05 * (k == 2), -.04 + .22 * k, 0), .125, (-.02, .09, 0), 8, 7, flat=.24, up=(0, 0, 1), power=.42)                                                              # noqa: E731
    f.coat('gold', '#ffc42a', shade='#e0701c', hi='#fff8c0', shine=.10, dots=.6, glow=.25); f.coat('rim', '#ffe07a', shade='#d8641c', hi='#ffffff', shine=.35, glow=.2); f.coat('lab', '#ff3f7c', shade='#8a0c50', hi='#ffc0d8', shine=.20); f.coat('lip', '#c81e5a', shade='#6a0a40', hi='#ffa8c8', shine=.35); f.coat('bone', '#ffffff', shade='#e6b46a', shine=.4); f.coat('white', '#ffffff', shade='#8ab0ff', shine=.05)

    @f.under
    def pat(t):
        P = t.P; r = np.hypot(P[:, 0], P[:, 1]); a = np.arctan2(P[:, 0], P[:, 1]); g = t.at('gold'); t.fill(g * t.bands(r, .058, .18), '#e8841c'); w = np.abs(np.mod(a + .9, np.pi) - .35); t.fill(g * (w < .16), '#ffe88a'); t.fill(g * (w < .16) * t.bands(r, .058, .18), '#ffb03a'); t.fill(t.at('lab') * (np.mod(a * 12 / TAU, 1) < .5), '#ffd23a')

    @f.over
    def ink(t):
        for s in (-1, 1): t.stroke([(s * .075, 1.115, .07), (s * .200, 1.150, .07), (s * .330, 1.090, .07)], .020, on='ring', depth=.05, taper=(.2, .4)); t.stroke([(s * .300, .800, .06), (s * .330, .775, .06), (s * .326, .740, .06)], .010, on='ring', depth=.05); dab(t, (s * .375, .865, .05), .036, '#ff8a5a', 'ring')
        for q, r in ((2.3, .98), (3.5, .92), (4.2, 1.04), (1.75, 1.0)): x, y = np.sin(q) * r, np.cos(q) * r; [t.stroke([(x - dx * .075, y - dy * .075, .06), (x + dx * .075, y + dy * .075, .06)], .016, '#ffffff', on='ring', depth=.05, taper=(.5, .5)) for dx, dy in ((1, 0), (0, 1))]
    f.both(); f.add('wingL', [feather(k) for k in range(3)], 'white', 'wingL', contact=.4); f.mirror('wingL')

    def idle(p, t, u):
        p.size('all', 1 + .025 * wave(u, 2)); [p.rot(b, 0, 0, s * (14 * wave(u, 4) + 4)) for b, s in (('wingL', 1), ('wingR', -1)) if b in f.sk.names]
        for b in f.sk.names:
            if b.endswith('wingL') and b[0] == 'b': p.rot(b, 0, 0, -(14 * wave(u, 4) + 4))
            if b.endswith('wingR') and b[0] == 'b': p.rot(b, 0, 0, 14 * wave(u, 4) + 4)
            if 'lid' in b: p.rot(b, 74 * bump(u, .45, .52))
            if 'eye' in b and 'lid' not in b: p.rot(b, 0, 8 * wave(u, 1), 0)
    f.clip('idle', BAR * 2, loop=True, fn=idle); return f


@scene
def micstand():
    """The last picture: a microphone on its stand, waiting for whoever is brave enough."""
    f = S('micstand', 1.5, 3, '', height=1.55, tex=1024, pen=.0048, light=(-.4, .65, .65), show=dict(far=4, zoom=.80, views=((0, 4), (38, 10), (90, 4), (180, 4)), close=dict(yaw=20, pitch=4, zoom=3.0, at=(0, 1.40, .03)), close2=dict(yaw=-30, pitch=24, zoom=2.2, at=(0, .12, 0)), strip=(22, 6, .8)))
    f.bone('foot', 'root', (0, 0, 0)); f.bone('pole', 'foot', (0, .10, 0)); f.bone('pole1', 'pole', (0, .75, 0)); f.bone('mic', 'pole1', (0, 1.33, 0)); f.bone('jaw', 'mic', (0, 1.445, .06)); f.bone('scarf', 'pole1', (0, 1.16, .02)); f.bone('scarf1', 'scarf', (.06, .95, .07)); f.bone('scarf2', 'scarf1', (.10, .74, .06))
    f.add('foot', turned([(0, 0), (.200, 0), (.215, .012), (.210, .035), (.160, .060), (.085, .085), (.050, .125), (.030, .150), (0, .150)], 26, shape=lambda a, y: 1 + .05 * np.cos(a * 6) * (y < .04)), 'gold', 'foot', dens=1.2, contact=.5); f.add('claw', [horn((np.sin(a) * .185, .030, np.cos(a) * .185), (np.sin(a) * .285, .004, np.cos(a) * .285), .040, (0, .035, 0), 8, 5) for a in (np.arange(6) + .5) / 6 * TAU], 'bone', 'foot', contact=.4)
    f.add('pole', pipe([(0, .13, 0), (0, .45, 0), (0, .80, 0), (0, 1.10, 0), (0, 1.32, 0)], .0165, 8, 11), 'chrome', Chain(['pole', 'pole1'], (0, 1.33, 0)), contact=.5, dens=.8); f.add('nut', [turned([(0, y - .035), (.026, y - .035), (.030, y - .02), (.030, y + .02), (.026, y + .035), (0, y + .035)], 10) for y in (.78, 1.30)], 'gold', lambda V: {'pole': (V[:, 1] < 1.) * 1., 'pole1': (V[:, 1] >= 1.) * 1.}, contact=.5)
    M = lambda m: m.at(deg=(26, 0, 0)).at((0, 1.345, .005))                                                                       # noqa: E731
    f.add('clip', M(turned([(0, -.030), (.030, -.030), (.034, -.022), (.036, .030), (.031, .036), (0, .036)], 12)), 'pink', 'mic', contact=.5); f.add('body', M(turned([(0, -.120), (.018, -.120), (.021, -.112), (.029, .050), (.036, .076), (.040, .086), (0, .086)], 16)), 'violet', 'mic', contact=.4); f.add('collar', M(turned([(0, .076), (.046, .076), (.052, .086), (.052, .098), (.046, .106), (0, .106)], 20)), 'gold', 'mic', contact=.4)
    f.add('grille', M(turned([(0, .100), (.046, .102), (.066, .122), (.078, .150), (.076, .182), (.060, .210), (.034, .226), (0, .231)], 24, edge=80)), 'mesh', 'mic', dens=1.3, contact=.2)
    c = np.array([0, 1.345, .005]); T = lambda x, y, z: tuple(c + rot((26, 0, 0)) @ np.array([x, y, z]))                          # noqa: E731
    f.eye('eyeL', T(-.030, .182, .060), .0255, 'mic', deg=(14, -10, 0), flat=.75, iris='#6aff5a', pupil=.36, irisr=.62, white='#fffbe8', lid='#ff4fa8', lidopen=24, lidtilt=-14, glow=.6, veins=4, dens=1.6); clean(f, 'eyeL')
    f.add('lip', pipe([T(-.052, .143, .056), T(-.028, .134, .076), T(0, .131, .083), T(.028, .134, .076), T(.052, .143, .056)], [.004, .0072, .0078, .0072, .004], 6, 11), 'pink', 'mic', contact=.4); f.add('teeth', teeth([T(-.040, .137, .070), T(0, .129, .086), T(.040, .137, .070)], 5, [.012, .018, .014, .018, .012], (0, -1, .1), .0066, jitter=.1, shrink=0), 'bone', 'mic', contact=0, line=.7)
    f.add('scarf', [pipe([(-.004, 1.17, .024), (.045, 1.08, .050), (.075, .95, .066), (.085, .82, .062), (.115, .70, .058), (.105, .56, .070)], [.020, .030, .036, .040, .046, .052], 6, 13, flat=.20, up=(0, 0, 1))], 'scarf', Chain(['scarf', 'scarf1', 'scarf2'], (.105, .56, .07)), contact=.3, wobble=.3); f.add('knot', [ring((0, 1.17, 0), .026, .014, 12, 7), globe((-.004, 1.17, .034), (.026, .024, .020), 10, 7)], 'scarf', 'scarf', contact=.4)
    f.add('cable', pipe([(0, 1.24, -.05), (-.03, 1.02, -.10), (.03, .70, -.07), (-.02, .38, -.09), (-.03, .06, -.17), (-.12, .014, -.26), (-.30, .012, -.22), (-.36, .012, -.06)], .0085, 6, 21), 'violet', lambda V: (lambda w: {'foot': 1 - w, 'pole1': w})(np.clip((V[:, 1] - .10) / 1.0, 0, 1)), contact=.3)
    f.coat('gold', '#ffc62a', shade='#b8501c', hi='#fff4b0', shine=.4); f.coat('bone', '#fffbe8', shade='#e6a85a', shine=.3); f.coat('chrome', '#d0dcf4', shade='#5058b0', shine=.5); f.coat('pink', '#ff3f8c', shade='#8a1060', hi='#ffd0e0', shine=.35); f.coat('violet', '#6a3ad8', shade='#2a1078', hi='#d0b8ff', shine=.2); f.coat('mesh', '#ffd84a', shade='#c8641c', hi='#fffbd0', shine=.10); f.coat('scarf', '#29c7d6', shade='#1c4a9c', hi='#d0fff8')

    @f.under
    def pat(t):
        P = (t.P - c) @ rot((26, 0, 0)); g = t.at('grille'); a = np.arctan2(P[:, 0], P[:, 2]) * .062; u, v = np.mod((a + P[:, 1]) / .0125, 1), np.mod((a - P[:, 1]) / .0125, 1); t.fill(g * ((u < .20) | (v < .20)), '#e8841c'); t.fill(g * t.edge(np.abs(P[:, 1] - .152) - .0055) * (P[:, 2] < .02), '#c8641c'); t.fill(t.at('scarf') * t.bands(t.P[:, 1] + .5 * t.P[:, 0], .085, .4), '#ffe04a')

    def mug(cv): [(cv.shape(ellipse((s * 20, 12), 12, 14), '#fffbe8', 4), cv.put(cv.mask(ellipse((s * 18, 10), 5.5)), INK), cv.brush([(s * 4, 20), (s * 20, 32), (s * 38, 34)], 6)) for s in (-1, 1)]; cv.shape([(-34, -10, 1), (0, -18), (34, -10, 1), (20, -34), (-20, -34)], '#7a0c48', 4.5); [cv.shape([(x - 6, -14, 1), (x + 6, -14, 1), (x, -26, 1)], '#fffbe8', 2.6, smooth=False) for x in (-18, -4, 11)]

    @f.over
    def ink(t): t.decal((0, .055, .160), (0, .75, .66), .150, mug, on='foot', depth=.04); [t.stroke([T(s * .010, .205, .072), T(s * .030, .216, .062), T(s * .052, .205, .046)], .0050, on='grille', depth=.02, taper=(.1, .4)) for s in (-1, 1)]
    f.clip('idle', BAR * 2, loop=True, fn=lambda p, t, u: [p.rot('pole1', 0, 0, 1.6 * wave(u, 1)), p.rot('mic', 4 * wave(u, 2), 10 * wave(u, 1), 4 * wave(u, 1, .1)).squash('mic', 1 + .02 * wave(u, 4)), p.rot('scarf', 3 * wave(u, 1, -.1), 0, 5 * wave(u, 1, -.05)).rot('scarf1', 4 * wave(u, 1, -.2), 0, 8 * wave(u, 1, -.15)).rot('scarf2', 6 * wave(u, 1, -.3), 0, 11 * wave(u, 1, -.25)), [p.rot('lid' + n, 76 * bump(u, .48, .54)).rot('eye' + n, 0, 12 * wave(u, 1)) for n in 'LR']]); return f


@scene
def island():
    """A block of desks 2.8 x 2.2 x .8 with a flat top. Paper sharks have tried it. Their teeth are still in it."""
    f = S('island', 2.8, 3, '', height=.8, tex=2048, pen=.0085, outline=1.2, light=(-.4, .72, .56), show=dict(far=6, views=((0, 12), (38, 22), (90, 12), (180, 12)), close=dict(yaw=22, pitch=16, zoom=1.35), close2=dict(yaw=-40, pitch=50, zoom=1.1), strip=(24, 16)))
    ZF = 1.045; f.bone('all', 'root', (0, 0, 0)); f.bone('drawer', 'all', (0, .30, ZF)); f.bone('jaw', 'all', (0, .16, ZF))
    f.add('sideL', [rounded((.560, .150, .050), .016, at=(-.960, y, ZF + .012)) for y in (.150, .330, .510)], 'drawer', 'all', contact=.5); f.mirror('sideL'); f.add('handL', [pipe([(-1.06, y, ZF + .03), (-1.05, y - .008, ZF + .075), (-.87, y - .008, ZF + .075), (-.86, y, ZF + .03)], .015, 7, 7) for y in (.150, .330, .510)], 'gold', 'all', contact=.4); f.mirror('handL')
    f.eye('eyeL', (-.270, .490, ZF + .010), .150, 'all', deg=(0, -4, 0), flat=.60, iris='#22c4f0', pupil=.36, irisr=.60, white='#fffbe8', lid='#ff8a2a', lidopen=20, lidtilt=-10, glow=.5, veins=6, dens=1.5, n=16); clean(f, 'eyeL'); f.deepen(1.09, 'lidL')
    f.add('mouth', turned([(0, -.02), (.460, -.02), (.460, .004), (0, .010)], 26, scale=(1, 1, .28), edge=99).at(deg=(90, 0, 0)).at((0, .215, ZF)), 'throat', 'all', contact=0, line=.4); o = lambda a: (np.cos(a) * .475, .215 + np.sin(a) * .135, ZF + .012)                                                      # noqa: E731
    f.add('lipU', pipe([o(a) for a in np.linspace(-.05, np.pi + .05, 17)], [.018] + [.030] * 15 + [.018], 8, 17), 'lip', 'all', contact=.4); f.add('lipD', pipe([o(a) for a in np.linspace(.05, -np.pi - .05, 17)], [.018] + [.033] * 15 + [.018], 8, 17), 'lip', 'all', contact=.4)
    f.add('teeth', [rounded((.098, .110, .040), .016, at=(x, .282 - .10 * abs(x) ** 2 * 1.6, ZF + .024), deg=(0, 0, -x * 20)) for x in (-.33, -.22, -.11, .0, .11, .33)], 'bone', 'all', contact=.1, line=.8); f.add('goldt', rounded((.098, .110, .040), .016, at=(.22, .274, ZF + .024), deg=(0, 0, -4)), 'gold', 'all', contact=.1, line=.8)
    f.add('stuck', [horn((x, y, ZF - .01), (x + dx, y + dy, ZF + .115), .045, (0, .02, 0), 6, 4, flat=.55) for x, y, dx, dy in ((-.610, .600, .01, .03), (-.660, .070, -.03, -.01), (.600, .110, .02, .03), (.640, .590, .03, .02), (1.300, .30, .02, .02), (-1.300, .55, -.02, .01))], 'tooth', 'all', contact=.4)
    f.coat('body', '#ff9a3a', shade='#c0402a', hi='#ffe8a8', shine=.03, scuff=.7, dots=.6); f.coat('top', '#ffe2a0', shade='#e08a4a', hi='#ffffff', shine=.03, scuff=.6, dots=.4); f.coat('drawer', '#ffc25a', shade='#d0582a', hi='#fff0b8', shine=.05); f.coat('gold', '#ffd23a', shade='#b8501c', hi='#fff4b0', shine=.5); f.coat('throat', '#6a0a40', shade='#2a0420', light=0); f.coat('lip', '#ff4f8c', shade='#a00f5a', hi='#ffd8ea', shine=.3); f.coat('bone', '#fffbe8', shade='#e6b06a', shine=.3); f.coat('tooth', '#e8f4ff', shade='#6a7ae0', shine=.4); f.coat('pad', '#3a9ad8', shade='#1c3a9c', hi='#c0f0ff', shine=.03)

    @f.under
    def pat(t):
        P = t.P; b = t.at('body'); t.fill(b * (P[:, 1] < .070), '#5a2ab0'); t.fill(t.at('top') * t.edge(np.abs(np.maximum(np.abs(P[:, 0]) - 1.31, np.abs(P[:, 2]) - 1.01)) - .012) * (P[:, 1] > .79), '#ff5a3a'); t.fill(t.at('top') * t.edge(np.abs(P[:, 2]) - .010) * (P[:, 1] > .79), '#c0402a')

    def patch(cv):
        for a in (32, -32):
            with cv.at((0, 0), 1, a): cv.shape([(-44, -9, 1), (-44, 9, 1), (44, 9, 1), (44, -9, 1)], '#ffd8b0', 3, tone='#e0905a', smooth=False); [cv.put(cv.mask(ellipse((x, y), 1.8)), '#a84a2a') for x in (-8, 0, 8) for y in (-4, 4)]

    def sheetp(cv): cv.shape([(-34, -46, 1), (-36, 44, 1), (22, 46, 1), (36, 32, 1), (34, -44, 1)], '#fffdf4', 3, smooth=False); cv.shape([(22, 46, 1), (20, 30, 1), (36, 32, 1)], '#c8c0f0', 2.4, smooth=False); [cv.brush([(-26, y), (24 - 9 * (y % 3), y + 1)], 1.8, '#8a8ae0') for y in (22, 10, -2)]; cv.brush([(-22, -18), (-8, -32), (4, -16), (16, -34), (24, -24)], 3, '#ff3f7c')

    def ring_(cv): cv.put(cv.mask(ellipse((0, 0), 42)), '#c86a3a'); cv.put(cv.mask(ellipse((2, 1), 36)), '#ffe2a0'); cv.brush([(30, -26), (40, -34), (44, -40)], 3, '#c86a3a')

    @f.over
    def ink(t):
        for z in (-1, 1):
            for s in (-1, 1): h = z * ZF; t.stroke([(s * .10, .650, h), (s * .26, .700, h), (s * .46, .670, h)], .022, on='body', depth=.05, taper=(.1, .4)); t.stroke([(s * .500, .300, h), (s * .540, .260, h), (s * .545, .200, h)], .012, on='body', depth=.05)
        [t.decal((s * 1.36, .40, z), (s, 0, 0), .40, patch, on='body', depth=.05) for s, z in ((-1, -.3), (1, .35))]; [t.stroke([(s * 1.36, .60 - .05 * k, z0 + .10 * k), (s * 1.36, .22, z0 + .05 + .13 * k)], .014, on='body', depth=.05) for s, z0 in ((-1, .30), (1, -.60)) for k in range(3)]
        for (x, z, q, d) in ((-.80, .50, 12, sheetp), (.62, .58, -14, sheetp), (.95, -.45, 160, sheetp), (-.30, -.52, 8, ring_), (.10, .62, 0, ring_), (-1.02, -.30, 0, ring_)): a = np.radians(q); t.decal((x, .80, z), (0, 1, 0), .42 if d is sheetp else .17, d, up=(np.sin(a), 0, np.cos(a)), on='top', depth=.03)
    f.both(); f.add('body', rounded((2.720, .720, 2.090), .030, at=(0, .360, 0)), 'body', 'all', dens=1.0, contact=.4); f.add('top', rounded((2.800, .080, 2.200), .022, at=(0, .760, 0)), 'top', 'all', dens=1.0, contact=.4)

    def idle(p, t, u):
        for b in f.sk.names:
            if 'lid' in b: p.rot(b, 8 + 72 * bump(u, .44, .51))
            elif 'eye' in b: p.rot(b, 0, 14 * key(u, (0, 0), (.1, 0), (.16, 1), (.38, 1), (.48, -1), (.76, -1), (.82, 0), (1, 0)), 0)
    f.clip('idle', 3.6, loop=True, fn=idle); return f


@scene
def mic_stage():
    """The end of the game: a golden stage, and on it the biggest microphone in the world, very happy to see you."""
    f = S('mic_stage', 3.6, 3, 'play', height=3.3, tex=2048, pen=.0105, outline=1.3, light=(-.4, .72, .56), tris=(4000, 14000), show=dict(far=9, zoom=.95, views=((0, 6), (38, 14), (90, 6), (180, 6)), close=dict(yaw=14, pitch=2, zoom=2.0, at=(0, 2.35, .1)), close2=dict(yaw=-30, pitch=24, zoom=1.2, clip='play', frame=3), strip=(18, 8, .95)))
    C = 2.30; f.bone('stage', 'root', (0, 0, 0)); f.bone('mic', 'stage', (0, .42, 0)); f.bone('mic1', 'mic', (0, 1.10, 0)); f.bone('head', 'mic1', (0, 1.72, 0)); f.bone('jaw', 'head', (0, 2.04, .55)); f.bone('tongue', 'jaw', (0, 1.93, .58)); f.bone('crown', 'head', (0, 2.92, 0)); f.bone('wingL', 'head', (-.62, 2.36, -.08)); f.bone('wingR', 'head', (.62, 2.36, -.08)); f.bone('win1L', 'wingL', (-1.05, 2.62, -.12)); f.bone('win1R', 'wingR', (1.05, 2.62, -.12))
    f.add('low', turned([(0, 0), (1.780, 0), (1.800, .030), (1.800, .170), (1.770, .200), (0, .200)], 48, zones=['violet'] * 4 + ['deck']), 'violet', 'stage', dens=.9, contact=.4); f.add('high', turned([(0, .190), (1.300, .190), (1.320, .215), (1.320, .370), (1.290, .400), (0, .400)], 40, zones=['pink'] * 4 + ['deck2']), 'pink', 'stage', dens=.9, contact=.4)
    f.add('bulbs', same([globe((np.sin(a) * 1.805, .100, np.cos(a) * 1.805), .048, 7, 5) for a in np.arange(24) / 24 * TAU + .13]), 'bulb', 'stage', line=.6, contact=.2)
    f.add('base', turned([(0, .39), (.480, .39), (.500, .42), (.470, .47), (.260, .54), (.170, .66), (.150, .78), (0, .78)], 24), 'gold', 'stage', contact=.5); f.add('body', turned([(0, .66), (.120, .66), (.130, .80), (.190, 1.40), (.250, 1.62), (.290, 1.70), (0, 1.70)], 20), 'violet2', Chain(['mic', 'mic1', 'head'], (0, 1.75, 0)), contact=.5, dens=.9)
    f.add('switch', rounded((.110, .200, .060), .022, at=(0, 1.10, .165), deg=(5, 0, 0)), 'pink', 'mic1', contact=.5); f.add('collar', turned([(0, 1.66), (.330, 1.66), (.375, 1.70), (.375, 1.78), (.330, 1.82), (0, 1.82)], 28), 'gold', 'head', contact=.5)
    f.add('grille', turned([(0, 1.78), (.360, 1.78), (.520, 1.90), (.630, 2.10), (.660, 2.32), (.610, 2.54), (.480, 2.74), (.280, 2.87), (.120, 2.915), (0, 2.92)], 34, edge=80), 'mesh', 'head', dens=1.2, contact=.4); f.add('belt', ring((0, 2.32, 0), .655, .034, 36, 7), 'gold', 'head', contact=.3)
    f.eye('eyeL', (-.225, 2.520, .470), .195, 'head', deg=(-10, -14, 0), flat=.70, iris='#ff3f9c', pupil=.40, irisr=.66, white='#fffbe8', lid='#29c7d6', lidopen=12, lidtilt=8, glow=.7, veins=0, dens=1.5, n=18); clean(f, 'eyeL')
    o = lambda x, y, k: np.stack([x, y, np.sqrt(np.maximum(np.interp(y, [1.78, 1.90, 2.10, 2.32, 2.54], [.36, .52, .63, .66, .61]) ** 2 - x * x, .01)) + k], -1); up = lambda x: 2.150 + .115 * (x / .42) ** 2; lo = lambda x: 1.870 + .375 * np.abs(x / .42) ** 2.6                                # noqa: E731
    xs = np.linspace(-.425, .425, 19); th = np.interp(np.abs(xs), [0, .32, .425], [.044, .042, .022]); f.add('hole', sheet(lambda u, v: o((u - .5) * .82, up((u - .5) * .82) * (1 - v) + lo((u - .5) * .82) * v, .022), 19, 8, .012), 'throat', lambda V: (lambda w: {'jaw': w, 'head': 1 - w})(np.clip((2.14 - V[:, 1]) / .20, 0, 1)), contact=0, line=.4)
    f.add('lipU', pipe(o(xs, up(xs) + .010, .030), th, 9, 19), 'lip', 'head', contact=.3); f.add('lipD', pipe(o(xs, lo(xs) - .006, .030), th * 1.08, 9, 19), 'lip', 'jaw', contact=.3); q = lambda x: rounded((.100, .118, .040), .018, at=tuple(o(np.float64(x), up(x) - .066, .034)), deg=(4, np.degrees(np.arcsin(x / .66)), 0))                          # noqa: E731
    f.add('teeth', [q(x) for x in (-.330, -.220, -.110, 0., .110, .330)], 'bone', 'head', contact=0, line=.8); f.add('goldt', q(.220), 'gold', 'head', contact=0, line=.8); f.add('tongue', sheet(lambda u, v: o((u - .5) * .44, 1.885 + .130 * v * (1 - (2 * u - 1) ** 2), .042), 11, 5, .014), 'tongue', 'jaw', contact=0, line=.7)
    f.add('crown', [turned([(0, 2.86), (.300, 2.86), (.320, 2.89), (.315, 2.98), (.290, 3.00), (0, 3.00)], 22)] + [horn((np.sin(a) * .285, 2.97, np.cos(a) * .285), (np.sin(a) * .390, 3.25, np.cos(a) * .390), .080, (0, 0, 0), 7, 4, flat=.55, up=(np.sin(a), 0, np.cos(a))) for a in np.arange(7) / 7 * TAU], 'gold', 'crown', contact=.4); f.add('balls', [globe((np.sin(a) * .395, 3.27, np.cos(a) * .395), .042, 8, 6) for a in np.arange(7) / 7 * TAU] + [globe((np.sin(a) * .315, 2.935, np.cos(a) * .315), (.040, .034, .040), 8, 6) for a in (np.arange(7) + .5) / 7 * TAU], 'gem', 'crown', contact=.3, line=.7)
    feather = lambda k: horn((-.56 - .10 * k, 2.30 + .075 * k, -.10), (-1.10 - .115 * k + .10 * (k > 2) * (k - 2), 2.12 + .27 * k, -.16), .185, (-.05, .16, 0), 9, 8, flat=.22, up=(0, 0, 1), power=.42)                                          # noqa: E731
    f.add('wingL', [feather(k) for k in range(5)], 'white', lambda V: (lambda w: {'wingL': 1 - w, 'win1L': w})(np.clip((-V[:, 0] - .85) / .35, 0, 1)), contact=.4); f.mirror('wingL')
    f.coat('violet', '#6a3ae0', shade='#2a1078', hi='#d0b8ff', shine=.08); f.coat('violet2', '#7a4af0', shade='#2a1078', hi='#e0d0ff', shine=.20); f.coat('pink', '#ff3f8c', shade='#8a1060', hi='#ffd0e0', shine=.10); f.coat('deck', '#ffc23a', shade='#c8541c', hi='#fff8c0', shine=.03, dots=.5); f.coat('deck2', '#ffd85a', shade='#d8641c', hi='#ffffff', shine=.03, dots=.5); f.coat('bulb', '#fff6b0', shade='#ffb03a', shine=.3, glow=1.); f.coat('gold', '#ffc62a', shade='#b8501c', hi='#fff4b0', shine=.35); f.coat('mesh', '#ffd84a', shade='#d06a1c', hi='#fffbd0', shine=.06, dots=.5); f.coat('throat', '#6a0a40', shade='#2a0420', light=0); f.coat('lip', '#e8246a', shade='#7a0c48', hi='#ffb8d0', shine=.35); f.coat('bone', '#ffffff', shade='#e6b46a', shine=.4, ao=.1); f.coat('tongue', '#ff6a8c', shade='#b01a5a', hi='#ffd0d8', shine=.2); f.coat('gem', '#6af0ff', shade='#2a6ae0', hi='#ffffff', shine=.8, glow=.4); f.coat('white', '#ffffff', shade='#8ab0ff', shine=.03, dots=.6)

    @f.under
    def pat(t):
        P = t.P; r = np.hypot(P[:, 0], P[:, 2]); a = np.arctan2(P[:, 0], P[:, 2]); t.fill(t.at('deck') * (np.mod(a * 16 / TAU, 1) < .5), '#ff8a2a'); w = np.mod(a / TAU * 5 + .5, 1) - .5; R = .50 + .62 * (1 - 2 * np.abs(w)) ** 1.0; t.fill(t.at('deck2') * (r < R), '#ff5a8c'); t.fill(t.at('deck2') * t.line(r - R, .012) * (r > .4), INK); t.fill(t.at('violet') * (P[:, 1] > .02) * (P[:, 1] < .19) * (np.mod(a * 24 / TAU, 1) < .5), '#4a1cb8')
        g = t.at('grille'); u, v = np.mod((a * .60 + P[:, 1]) / .092, 1), np.mod((a * .60 - P[:, 1]) / .092, 1); t.fill(g * ((u < .17) | (v < .17)), '#e8841c'); t.fill(t.at('body') * t.bands(P[:, 1] + a * .05, .22, .30), '#5a22d0'); t.fill(t.at('high') * (P[:, 1] < .38) * (np.hypot((np.mod(a * 20 / TAU, 1) - .5) * .41, P[:, 1] - .292) < .045), '#ffd23a')

    @f.over
    def ink(t):
        for s in (-1, 1): t.stroke([(s * .075, 2.735, .50), (s * .230, 2.800, .40), (s * .400, 2.720, .36)], .026, on='grille', depth=.10, taper=(.2, .4)); dab(t, (s * .470, 2.300, .465), .070, '#ff7a5a', 'grille'); t.stroke([(s * .445, 2.300, .49), (s * .490, 2.265, .46), (s * .495, 2.215, .45)], .012, on='grille', depth=.06)

    def sing(p, u, k):
        K = float(np.exp(-np.mod(u * 4, 1) * 3.2)) * (1 - float(np.exp(-np.mod(u * 4, 1) * 50))); p.squash('mic', 1 - .06 * K * k + .012 * wave(u, 1)).rot('mic', 0, 0, 5 * wave(u, 1) * k).rot('mic1', 0, 0, -5 * wave(u, 1, -.06) * k).rot('head', 5 * K * k, 6 * wave(u, 1) * k, 6 * wave(u, 1, -.10) * k + 1.5 * wave(u, 1)).move('jaw', y=-.085 * K * k - .035 * k * (.5 + .5 * wave(u, 2)) + .012 * wave(u, 1)).rot('tongue', 0, 0, 8 * wave(u, 4) * k).move('crown', y=.075 * K * k).rot('crown', 0, 0, 5 * wave(u, 2) * k)
        for n, s in (('L', -1), ('R', 1)): p.rot('wing' + n, 0, 0, s * ((16 * wave(u, 4, .1)) * k + 5 * wave(u, 1) * (1 - k))).rot('win1' + n, 0, 0, s * ((18 * wave(u, 4, -.02)) * k + 5 * wave(u, 1, -.1) * (1 - k))).rot('lid' + n, 80 * bump(u, .46, .52) * (1 - k) - 8 * k).size('eye' + n, 1 + .09 * K * k).rot('eye' + n, 0, 8 * wave(u, 1), 0)
    f.clip('idle', 3.2, loop=True, fn=lambda p, t, u: sing(p, u, 0.)); f.clip('play', BAR, loop=True, fn=lambda p, t, u: sing(p, u, 1.)); return f


if __name__ == '__main__': main()
