"""Things of floor 7 (DEAD ON TOUR): python props/scene7.py <id> [--draft] [--look] [--install]     `all` instead of <id> builds every one.
Origin: vanwheel ticket hook nail braid coffin loosehead wormtail in the middle of the thing (or where it hangs), everything else at the bottom. All look along +Z. Yellow glow = grab, hot green glow = shoot."""
from _scene import *                                                                                                              # noqa: F401,F403
from foekit_anim import rot, key, wave, bump, ramp
from foekit_paint import ss, mix
from foekit import extrude, horn, turned, ring, spring, sheet, teeth, wire, links, same, Sculpt, ell, cone, ball, box, torus, tube, look, solid, star, cyl, cupola, plane, Soft
import numpy as np, os, sys
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'foes'))
F7 = 8; V3 = lambda *q: np.array(q, float); lerp = lambda a, b, t: a + (b - a) * t                                                  # noqa: E731
GRAB = dict(shade='#c86a10', hi='#fffbd0', glow=.80, ao=.10, crease=.2, line=.6, grime=0, scuff=0, shine=.25, dots=.6, solid=.2)     # yellow: take me
HIT = dict(shade='#2fae14', hi='#f4ffc0', glow=.95, ao=.10, crease=.2, line=.5, grime=0, scuff=0, shine=.25, dots=.6, solid=.2)      # hot green: shoot me
YEL, GRN = '#ffd21a', '#a4ff1e'; C0 = dict(grime=0, scuff=0)


def T(id, size, need='', tex=1024, pen=None, tris=(300, 7000), **kw): return S(id, size, F7, need, tex=tex, pen=pen or max(.0022, size * .0058), tris=tris, outline=kw.pop('outline', .9 if size > .8 else .6), **kw)


def disk(p, r, z0, z1, n=16, b=.006): return turned([(0, z0), (r, z0), (r + b, z0 + b), (r + b, z1 - b), (r, z1), (0, z1)], n, at=p, **Z)


def ytaper(a, b): return lambda V: (lambda h: {a: 1 - h, b: h})                                                                  # noqa: E704


# ================================================================================================ held in the hand
@scene
def shovel():
    """The gravedigger's best friend: it has dug so many that it has grown a grin. Two yellow grips."""
    f = T('shovel', 1.25, light=(-.35, .6, .72), pen=.0042, tris=(300, 6000), outline=.8, open_=.7, show=dict(views=((0, 4), (35, 12), (90, 4), (180, 6)), close=dict(yaw=14, pitch=4, zoom=2.2, at=(0, .2, 0)), more=[dict(yaw=160, pitch=6, zoom=2.4, at=(0, .25, 0)), dict(yaw=30, pitch=8, zoom=2.4, at=(0, 1.0, 0))]))
    def blade(u, v): y = .350 * v; w = np.interp(y, [0, .02, .06, .11, .17, .24, .32, .350], [.010, .045, .088, .118, .134, .141, .134, .128]); x = (2 * u - 1) * w; return np.stack([x, y + .010 * (np.abs(2 * u - 1) ** 2) * (v < .02), 2.2 * x ** 2 + .45 * np.clip(.16 - y, 0, 1) ** 1.5 - .02], 1)
    f.add('blade', sheet(blade, 10, 9, .015, zones=('steel', 'steel')), 'steel', 'root', dens=1.5, contact=0)
    f.add('neck', pipe([(0, .285, -.004), (0, .325, .004), (0, .38, .002), (0, .47, 0)], [.014, .032, .034, .030], 10, 6, cap='flat', up=(0, 0, 1)), 'steel', 'root', contact=.6); f.add('riv', same([globe((0, y, .031), (.011, .011, .007), 7, 4) for y in (.395, .440)]), 'gold', 'root', contact=.4)
    f.add('shaft', turned([(0, .44), (.0215, .44), (.0205, .62), (.022, .80), (.0205, 1.0), (.0225, 1.10), (0, 1.10)], 10), 'wood', 'root')
    f.add('grips', same([turned([(0, y - .082), (.029, y - .082), (.034, y - .072), (.031, y - .045), (.031, y + .045), (.034, y + .072), (.029, y + .082), (0, y + .082)], 11) for y in (.585, .85)]), 'grab', 'root', contact=.5)
    f.add('yoke', pipe([(-.078, 1.225, 0), (-.074, 1.165, 0), (-.038, 1.115, 0), (0, 1.09, 0), (.038, 1.115, 0), (.074, 1.165, 0), (.078, 1.225, 0)], [.016, .018, .021, .025, .021, .018, .016], 7, 9, up=(0, 0, 1), cap='flat'), 'steel', 'root', contact=.5); f.add('tee', turned([(0, -.098), (.017, -.098), (.021, -.088), (.018, -.06), (.018, .06), (.021, .088), (.017, .098), (0, .098)], 9, at=(0, 1.225, 0), **X), 'grab', 'root', contact=.5)
    f.add('eyes', same([turned([(0, -.006), (.030, -.006), (.034, .003), (.030, .011), (.020, .008), (0, .008)], 14, **Z).at((s * .052, .238, -.002), (0, s * -13, 0)) for s in (-1, 1)]), 'button', 'root', contact=.5, dens=1.3); f.add('brows', same([pipe([(s * .094, .278, .010), (s * .056, .290, .004), (s * .020, .270, .000)], [.007, .013, .007], 6, 6) for s in (-1, 1)]), 'moss', 'root', contact=.4)
    f.add('teeth', teeth([(-.072, .180, .004), (-.036, .160, -.004), (0, .153, -.007), (.036, .160, -.004), (.072, .180, .004)], 7, .026, (0, -1, .1), .0130, sharp=False, k=4, jitter=.3, gap=.04, flat=.5), 'tooth', 'root', line=.5, contact=.3, dens=1.2)
    f.coat('steel', '#8a7cf4', shade='#33207a', hi='#e4dcff', shine=.5, grime=0, scuff=.5); f.coat('wood', '#ff7a2a', shade='#8a2a3c', hi='#ffd0a0', shine=.1); f.coat('grab', YEL, **{**GRAB, 'glow': .55}); f.coat('gold', '#ffcc2a', shade='#b8501c', shine=.5); f.coat('button', '#ff3f9a', shade='#8a0c5a', hi='#ffc8e4', shine=.5); f.coat('moss', '#6ad848', shade='#1a6a4a', hi='#dcff9a'); f.coat('tooth', '#fff6de', shade='#b08ac0', hi='#ffffff')

    @f.under
    def pat(t):
        x, y, z = t.P.T; m = t.at('blade'); t.fill(m * t.edge(np.abs(x) * .55 + y - .070 + .012 * np.cos(x * 90)), '#c89a5a'); t.fill(m * t.edge(np.abs(x) * .55 + y - .052 + .010 * np.cos(x * 70 + 1)), '#8a5a3a'); w = t.at('shaft'); t.fill(w * t.bands(x + t.noise(9, 2, 2) * .05, .017, .3), '#c8402a')
        mo = np.maximum(np.abs(x) - .088, np.abs(y - (.142 + 4.6 * x ** 2)) - .024); t.fill(m * (t.N[:, 2] > 0) * t.edge(mo), '#3a0c4a'); g = t.at('grips'); t.fill(g * t.bands(y + .4 * np.arctan2(x, z) * .031, .030, .22), '#ff9a1a')

    @f.over
    def dr(t): [dab(t, (s * .052 + dx, .238 + dy, .008), .0062, '#3a0830', 'eyes') for s in (-1, 1) for dx, dy in ((-.009, -.008), (.009, -.008), (-.009, .009), (.009, .009))]
    f.still(); f.point('grip', 'root', (0, .85, 0), model=True); f.point('grip2', 'root', (0, .585, 0), model=True); f.point('tip', 'root', (0, 0, 0), model=True); return f


@scene
def chainguitar():
    """Half guitar, half chain saw, all solo. Neck hand on the yellow throttle, the other on the yellow body grip."""
    f = T('chainguitar', 1.15, 'rev cut pull', light=(-.35, .55, .75), pen=.0040, tris=(1500, 7000), outline=.75, fps=40, open_=.75, show=dict(close=dict(yaw=14, pitch=4, zoom=1.9, at=(0, -.12, 0)), more=[dict(yaw=170, pitch=6, zoom=1.9, at=(0, -.1, 0)), dict(yaw=24, pitch=5, zoom=1.9, at=(0, .75, 0)), dict(clip='pull', t=.25, yaw=-50, pitch=8, zoom=1.8, at=(0, -.1, 0))]))
    f.bone('all', 'root', (0, 0, 0)); [f.bone(b, 'all', p) for b, p in (('up', (-.055, .6, 0)), ('down', (.055, .6, 0)), ('nose', (0, .955, 0)), ('cord', (.17, -.21, .075)), ('cone', (0, -.26, .06)), ('mouth', (0, -.10, .06)))]
    W = Comicpts([(-.030, .13, 1), (-.055, .055), (-.10, .070), (-.215, .185, 1), (-.225, .06), (-.180, -.02), (-.170, -.10), (-.205, -.18), (-.255, -.33, 1), (-.150, -.330), (-.075, -.415, 1), (0, -.375), (.075, -.415, 1), (.150, -.330), (.255, -.33, 1), (.205, -.18), (.170, -.10), (.180, -.02), (.225, .06), (.215, .185, 1), (.10, .070), (.055, .055), (.030, .13, 1)], 3)
    f.add('body', plate(W, .085, .016, rings=2, dome=.006), 'bat', 'all', dens=1.1); f.add('neck', plate([(-.030, .06), (.030, .06), (.027, .40), (-.027, .40)], .040, .010, at=(0, 0, .012)), 'neck', 'all', contact=.5)
    f.add('grip', turned([(0, .165), (.034, .165), (.040, .176), (.035, .200), (.035, .290), (.040, .314), (.034, .325), (0, .325)], 11, at=(0, 0, .010)), 'grab', 'all', contact=.5)
    f.add('grip2', pipe([(-.150, -.085, .045), (-.158, -.090, .095), (-.125, -.115, .118), (-.075, -.150, .118), (-.045, -.175, .095), (-.050, -.172, .045)], [.017, .018, .021, .021, .018, .017], 8, 10), 'grab', 'all', contact=.5)
    f.add('shroud', merge(plate(Comicpts([(-.075, .37, 1), (.075, .37, 1), (.092, .43), (.075, .505, 1), (-.075, .505, 1), (-.092, .43)], 3), .060, .012), disk((-.045, .44, 0), .014, .022, .042, 7, .003), disk((.045, .44, 0), .014, .022, .042, 7, .003)), 'steel', 'all', contact=.6)
    r, pi_ = .045, .0480; n = 10; y1 = .955; y0 = y1 - n * pi_; R0 = r + .0062; f.add('bar', plate([(-r, .42), (r, .42), (r, y1), *[(np.cos(a) * r, y1 + np.sin(a) * r) for a in np.linspace(.3, np.pi - .3, 7)], (-r, y1)], .014, .003), 'bar', 'all', contact=.5)
    tooth = plate([(-.0205, -.008), (.0215, -.008), (.0215, .006), (.010, .008), (-.006, .033), (-.013, .034), (-.0205, .006)], .020, .003)      # one link of the chain with a shark tooth on it, running toward -x
    f.add('chup', same([tooth.at(deg=(0, 0, 90)).at((-R0, y0 + (k + .5) * pi_, 0)) for k in range(n)]), 'chain', 'up', contact=.3, line=.6); f.add('chdn', same([tooth.at(deg=(0, 0, -90)).at((R0, y0 + (k + .5) * pi_, 0)) for k in range(n)]), 'chain', 'down', contact=.3, line=.6)
    m = 4; da = np.pi / m; f.add('chno', same([tooth.at((0, R0, 0)).at(deg=(0, 0, 90 - np.degrees((k + .5) * da)), scale=(-1, 1, 1) if False else 1.).at((0, y1, 0)) for k in range(m)]), 'chain', 'nose', contact=.3, line=.6)
    f.add('strings', same([pipe([(x, -.18, .066), (x * .8, .36, .040)], .0024, 4, 2, cap='flat') for x in (-.018, -.006, .006, .018)]), 'string', 'all', line=.2, contact=0); f.add('bridge', rounded((.075, .022, .026), .006, at=(0, -.185, .056)), 'gold', 'all', contact=.5)
    f.add('amp', ring((0, -.275, .046), .080, .013, 18, 6, (90, 0, 0)), 'gold', 'all', contact=.4); f.add('cone', turned([(0, 0), (.076, 0), (.074, .010), (.040, -.004), (.030, .010), (0, .018)], 16, at=(0, -.275, .046), axis=(0, 0, 1)), 'speaker', 'cone', contact=.4)
    f.eye('eyeL', (-.066, .010, .050), .033, 'all', deg=(4, -6, 0), flat=.6, iris='#ff3f9a', pupil=.45, irisr=.6, white='#fff8e0', lid='#6a2af0', lidopen=26, lidtilt=-16, glow=.4, dens=1.3, n=10); f.add('fangs', same([horn((s * .024, -.060, .050), (s * .022, -.112, .062), .015, n=5, rows=3) for s in (-1, 1)]), 'tooth', 'all', line=.6, contact=.4)
    f.add('motor', merge(rounded((.115, .13, .075), .016, at=(.105, -.13, -.062)), *[rounded((.125, .010, .085), .003, at=(.105, y, -.062)) for y in (-.175, -.145, -.115, -.085)]), 'steel', 'all', contact=.5); f.add('pipes', same([pipe([(.150, y, -.075), (.215, y - .01, -.080), (.245, y + .040, -.080)], [.015, .015, .021], 7, 5, cap='flat') for y in (-.155, -.105)]), 'gold', 'all', contact=.5)
    f.add('cord', merge(pipe([(.17, -.21, .045), (.17, -.21, .078)], .0045, 5, 2, cap='flat')), 'string', 'cord', line=.4, contact=.3); f.add('pull', turned([(0, -.034), (.010, -.034), (.013, -.028), (.0105, 0), (.013, .028), (.010, .034), (0, .034)], 8, at=(.17, -.21, .084), **X), 'grab', 'cord', contact=.3)
    f.coat('bat', '#ff2f8e', shade='#7a0c6a', hi='#ffc0dc', shine=.4, **C0); f.coat('neck', '#5a2ad8', shade='#24107a', hi='#c0a8ff', shine=.2, **C0); f.coat('steel', '#6a7af0', shade='#26247a', hi='#d8e0ff', shine=.5, scuff=.3, grime=0); f.coat('bar', '#e8ecff', shade='#7a74c0', shine=.6, scuff=.2, grime=0); f.coat('chain', '#ff6a1a', shade='#a01a3a', hi='#ffe0a0', shine=.4, glow=.35, **C0)
    f.coat('string', '#e0fbff', shade='#7ab0e0', glow=.6, line=0, **C0); f.coat('gold', '#ffcc2a', shade='#b8501c', hi='#fffac0', shine=.5, **C0); f.coat('speaker', '#2a1050', shade='#14062c', hi='#9a6af0', shine=.2, **C0); f.coat('tooth', '#fff6de', shade='#b08ac0', **C0); f.coat('grab', YEL, **{**GRAB, 'glow': .55})

    @f.under
    def pat(t):
        x, y, z = t.P.T; m = t.at('body') * (z > .02); a = np.arctan2(x, y + .13); d = np.hypot(x, y + .13); q = d * (1 + .16 * np.cos(a * 9)); t.fill(m * t.edge(q - .175), '#ff8a2a'); t.fill(m * t.edge(q - .118), '#ffe04a'); mo = np.maximum(np.abs(x) - .062, np.abs(y + .068 + 3.5 * x ** 2 * -1) - .016); t.fill(m * t.edge(mo), '#3a0830')
        k = t.at('neck') * (z > .02); t.fill(k * t.edge(np.abs(np.mod(y, .034) - .017) - .0022), '#ffd860'); g = t.at('grip'); t.fill(g * t.bands(y + .4 * np.arctan2(x, z) * .035, .030, .22), '#ff9a1a'); c = t.at('cone'); t.fill(c * t.edge(np.abs(np.hypot(x, y + .275) - .055) - .004), '#ff2f8e')
        b = t.at('bar'); t.fill(b * t.edge(np.abs(x) - .006) * (y > .53) * (y < .94), '#3af0ff'); t.fill(b * t.edge(np.hypot(x, np.mod(y - .56, .11) - .055) - .013) * (y > .53) * (y < .94), '#ff2f8e')

    def run(p, u, k=2.):
        h = np.mod(u * k, 1.); p.move('up', y=h * pi_); p.move('down', y=-h * pi_); p.rot('nose', 0, 0, -np.degrees(h * da)); return p

    f.clip('idle', 1.0, loop=True, fn=lambda p, t, u: (p.rot('cord', 6 * wave(u, 1)), p.rot('all', 0, 0, .7 * wave(u, 4)), p.size('cone', 1, 1, 1 + .25 * wave(u, 4))))
    f.clip('rev', .2, loop=True, fn=lambda p, t, u: (run(p, u), p.rot('all', .7 * wave(u, 2), 0, .8 * wave(u, 1)), p.size('cone', 1, 1, 1.3 + .6 * wave(u, 2))))
    f.clip('cut', .2, loop=True, fn=lambda p, t, u: (run(p, u), p.rot('all', 1.6 * wave(u, 2), 1.2 * wave(u, 3), 1.8 * wave(u, 1)), p.move('all', .003 * wave(u, 2), .003 * wave(u, 3), 0), p.size('cone', 1.05, 1.05, 1.6 + .9 * wave(u, 2)), [p.rot('lid' + q, -30) for q in 'LR']))
    f.clip('pull', .5, fn=lambda p, t, u: (p.move('cord', z=.16 * bump(u, .05, .75) ** .7), p.rot('all', 5 * bump(u, .05, .7), 0, 1.6 * bump(u, .35, 1.) * np.sin(t * 90)), [p.rot('lid' + q, -40 * bump(u, .3, .95)) for q in 'LR'], run(p, max(0, u - .4) / .6, 6)))
    f.point('grip', 'all', (0, .245, .010), model=True); f.point('grip2', 'all', (-.10, -.133, .118), model=True); f.point('tip', 'all', (0, 1.02, 0), model=True); f.point('amp', 'all', (0, -.275, .07), model=True); return f


@scene
def board():
    """A plank off a coffin lid, with a face in its grain. Nails wait at both ends."""
    f = T('board', .9, 'nails torn', height=.17, tex=512, light=(-.35, .6, .72), pen=.0042, tris=(200, 3000), outline=.8, two=None, show=dict(views=((0, 6), (35, 14), (180, 4), (0, 50)), more=[dict(clip='nails', t=.25, yaw=20, pitch=12), dict(clip='torn', t=.2, yaw=10, pitch=8)])); f.bone('l', 'root', (-.2, .08, 0)); f.bone('r', 'root', (.2, .08, 0)); NX = [(-.39, .115), (-.38, .045), (.38, .118), (.39, .048)]
    [f.bone('n%d' % i, 'l' if x < 0 else 'r', (x, y, .02)) for i, (x, y) in enumerate(NX)]; mid = [(.004, 0), (-.012, .030), (.012, .062), (-.012, .092), (.010, .124), (-.002, .160)]
    f.add('pl', plate([(-.450, .010), (-.40, .004), (-.20, 0)] + mid + [(-.22, .158), (-.40, .163), (-.436, .155), (-.425, .118), (-.448, .090), (-.430, .055)], .034, .006), 'wood', 'l', dens=1.2); f.add('pr', plate([(.012, 0), (.22, .004), (.41, 0), (.444, .012), (.425, .050), (.452, .080), (.432, .118), (.445, .158), (.20, .164)] + mid[::-1][:-1], .034, .006).at((.0014, 0, 0)), 'wood', 'r', dens=1.2)
    for i, (x, y) in enumerate(NX): f.add('n%d' % i, merge(turned([(0, -.030), (.007, .004), (.007, .040), (.020, .040), (.021, .047), (.016, .052), (0, .052)], 7, at=(x, y, .014), axis=(0, 0, 1))), 'nail', 'n%d' % i, contact=.4, line=.7)
    [f.add('tape' + q, plate([(s * .001, -.003), (s * .078, -.003), (s * .078, .166), (s * .001, .166)], .046, .0015), 'grab', q, contact=.3) for q, s in (('l', -1), ('r', 1))]
    f.coat('wood', '#ff8a3a', shade='#8a2a4a', hi='#ffdcae', scuff=.3, grime=0); f.coat('nail', '#b0b8f4', shade='#3a3484', shine=.6, **C0); f.coat('grab', YEL, **{**GRAB, 'glow': .55})

    @f.under
    def pat(t):
        x, y, z = t.P.T; m = t.at('wood'); k = y + .012 * np.sin(x * 16 + 1) + t.noise(7, 2, 2) * .020; [t.fill(m * t.edge(np.abs(np.hypot((x - a) * .5, k - b - .012) - r) - .0016), '#a83a3a') for a, b in ((-.24, .085), (.245, .075)) for r in (.030, .044)]; t.fill(m * t.bands(k, .030, .12), '#c8502c')
        for a in (-.265, -.200): t.fill(m * (z > 0) * t.edge(np.hypot(x - a, (y - .098) * .8) - .014), '#4a103a')
        t.fill(m * (z > 0) * t.edge(np.hypot((x + .232) * .8, y - .048) - .017), '#4a103a'); g = t.at('grab'); t.fill(g * t.bands(x + y * .6, .045, .30), '#ff9a1a')
    f.still(); f.clip('nails', .25, fn=lambda p, t, u: [p.move('n%d' % i, z=.09 * (1 - ramp(t, .02 + .025 * i, .06 + .03 * i))) for i in range(4)], events=dict(land=.15))

    def torn(p, t, u):
        for q, s in (('l', -1), ('r', 1)): p.move(q, s * .55 * u, .9 * u - 2.1 * u * u, .9 * u).rot(q, 130 * u, s * 60 * u, s * -210 * u); p.size(q, 1 - .99 * ramp(u, .7, 1.))
    f.clip('torn', .5, fn=torn); f.point('grip', 'root', (0, .08, .03), model=True); return f


@scene
def boardframe():
    """The window that must be nailed shut: three slots with yellow hooks, one after the other."""
    f = T('boardframe', 1.6, light=(-.4, .7, .6), pen=.0062, tris=(300, 5000), show=dict(close=dict(yaw=14, pitch=4, zoom=2.2, at=(-.5, 1.2, 0)))); SL = (.35, .80, 1.25); [f.bone('slot%d' % (i + 1), 'root', (0, y, .10)) for i, y in enumerate(SL)]
    f.add('side', plate([(-.80, 0), (-.655, 0), (-.655, 1.6), (-.80, 1.6)], .15, .020), 'wood', 'root'); f.add('side2', plate([(.655, 0), (.80, 0), (.80, 1.6), (.655, 1.6)], .15, .020), 'wood', 'root')
    f.add('sill', rounded((1.72, .12, .26), .025, at=(0, .06, .03)), 'sill', 'root', contact=.6); O = Comicpts([(-.84, 1.50, 1), (.84, 1.50, 1), (.80, 1.60), (.50, 1.64), (.22, 1.74), (0, 1.84, 1), (-.22, 1.74), (-.50, 1.64), (-.80, 1.60)], 3); f.add('top', plate(O, .20, .025), 'sill', 'root', contact=.6)
    f.eye('eye', (0, 1.665, .095), .082, 'root', deg=(4, 0, 0), flat=.5, iris='#ff8a1a', pupil=.42, irisr=.62, white='#fff6df', lid='#8a4af0', lidopen=20, low='#8a4af0', lowopen=40, glow=.4, dens=1.3, n=11)
    f.add('glass', same([plate([(-.655, .12), (-.655 + a, .12), (-.655 + b, .12 + c), (-.655, .12 + d)], .012, .002, at=(0, 0, -.03)) for a, b, c, d in ((.26, .05, .07, .24),)] + [plate([(.655, 1.52), (.655 - a, 1.52), (.655 - b, 1.52 - c), (.655, 1.52 - d)], .012, .002, at=(0, 0, -.03)) for a, b, c, d in ((.30, .06, .09, .30),)] + [plate([(-.655, 1.52), (-.655, 1.36), (-.60, 1.46), (-.52, 1.52)], .012, .002, at=(0, 0, -.03))]), 'glass', 'root', contact=.3)
    for i, y in enumerate(SL):
        f.add('hook%d' % i, merge(*[pipe([(s * .73, y - .10, .070), (s * .73, y - .118, .115), (s * .73, y - .110, .150), (s * .73, y - .070, .158)], [.030, .032, .032, .025], 8, 7) for s in (-1, 1)]), 'grab', 'slot%d' % (i + 1), contact=.4)
        f.add('dash%d' % i, same([rounded((.100, .028, .022), .007, at=(x, y + dy, .090)) for x in np.linspace(-.54, .54, 7) for dy in (-.085, .085)]), 'dash', 'slot%d' % (i + 1), contact=0, line=.4)
    f.coat('wood', '#7a44e8', shade='#2c147e', hi='#d0b8ff', scuff=.3, grime=.2); f.coat('sill', '#9a5cff', shade='#3c1a98', hi='#e4d0ff', scuff=.3, grime=.2); f.coat('glass', '#8af0ff', shade='#3a8ad0', hi='#ffffff', shine=.8, glow=.3, **C0); f.coat('grab', YEL, **GRAB); f.coat('dash', '#ffe85a', shade='#ffb01a', glow=1, ao=0, line=.3, **C0)

    @f.under
    def pat(t): x, y, z = t.P.T; m = t.at('wood'); t.fill(m * t.bands(x + .02 * np.sin(y * 9) + t.noise(4, 2, 2) * .06, .055, .16), '#5a2ac0'); s = t.at('sill'); t.fill(s * t.bands(y * 1.4 + t.noise(4, 2, 3) * .05, .055, .16), '#7a3ae0')
    f.clip('idle', 1.0, loop=True, fn=lambda p, t, u: [p.size('slot%d' % (i + 1), 1 + .025 * wave(u, 1), 1 + .10 * wave(u, 1), 1) for i in range(3)])
    [f.point('slot%d' % (i + 1), 'root', (0, y, .10), model=True) for i, y in enumerate(SL)]; return f


@scene
def nail():
    """A proper comic nail, head and all."""
    f = T('nail', .12, tex=256, light=(-.35, .6, .72), pen=.0016, tris=(60, 600), outline=.5); f.add('nail', turned([(0, -.060), (.0075, -.040), (.0085, .046), (.022, .046), (.025, .051), (.023, .058), (0, .060)], 9), 'nail', 'root'); f.add('rings', same([ring((0, y, 0), .0085, .0022, 9, 4) for y in (.018, .028, .038)]), 'nail', 'root', contact=.4)
    f.coat('nail', '#c0c8ff', shade='#4a40a0', hi='#ffffff', shine=.7, glow=.15, **C0); f.still(); return f


@scene
def vanwheel():
    """The wheel of the van: plush, spotted, with a clown nose that honks."""
    f = T('vanwheel', .46, 'honk', light=(-.35, .6, .72), pen=.0034, tris=(500, 5000), outline=.6, show=dict(views=((0, 6), (35, 16), (90, 4), (180, 6)))); f.bone('wheel', 'root', (0, 0, 0)); f.bone('nose', 'wheel', (0, 0, .03))
    f.add('rim', ring((0, 0, 0), .200, .029, 30, 9, (90, 0, 0)), 'plush', 'wheel', wobble=.4); f.add('fur', same([horn((np.cos(a) * r, np.sin(a) * r, z), (np.cos(a + .10) * (r + d * .017), np.sin(a + .10) * (r + d * .017), z * 1.4), .015, n=5, rows=3) for i, a in enumerate(np.arange(38) / 38 * TAU) if abs(np.sin(a)) > .36 for r, d, z in (((.222, 1, 0),) if i % 2 else ((.219, 1, .012), (.180, -1, .012)))]), 'plush', 'wheel', line=.4, contact=0)
    f.add('spokes', merge(*[plate([(-.030, .050), (.030, .050), (.018, .185), (-.018, .185)], .020, .005, deg=(0, 0, a)) for a in (90, -90, 180)]), 'steel', 'wheel', contact=.5); f.add('hub', turned([(0, -.020), (.066, -.020), (.072, -.010), (.070, .012), (.056, .024), (0, .026)], 18, **Z), 'steel', 'wheel', contact=.5)
    f.add('grips', same([pipe([(np.cos(a) * .2, np.sin(a) * .2, 0) for a in np.linspace(c - .30, c + .30, 7)], [.032, .036, .034, .034, .034, .036, .032], 9, 7, cap='flat', up=(0, 0, 1)) for c in (0, np.pi)]), 'grab', 'wheel', contact=.4)
    f.add('nose', globe((0, 0, .050), (.040, .040, .036), 14, 9), 'nose', 'nose', contact=.5); f.eye('eyeL', (-.036, .034, .028), .0165, 'wheel', deg=(0, 0, 0), flat=.6, iris='#3a1050', pupil=.6, irisr=.55, white='#fff8e8', lid='#7a4af0', lidopen=24, lidtilt=-10, glow=.3, dens=1.3, n=9)
    f.coat('plush', '#ff4aa8', shade='#8a1478', hi='#ffc8e8', **C0); f.coat('steel', '#7a5cf4', shade='#2c1a84', hi='#dcd0ff', shine=.4, **C0); f.coat('nose', '#ff3a2a', shade='#a00c3a', hi='#ffd0b0', shine=.8, **C0); f.coat('grab', YEL, **{**GRAB, 'glow': .55})

    @f.under
    def pat(t):
        x, y, z = t.P.T; m = t.at('rim'); a = np.arctan2(y, x); b = np.arctan2(z, np.hypot(x, y) - .2); u_ = np.mod(a / TAU * 22, 1) - .5; v_ = np.mod(b / TAU * 3 + np.floor(a / TAU * 22) * .5, 1) - .5; t.fill(m * t.edge((np.hypot(u_, v_) - .27) * .055), '#5a1a9a'); t.fill(m * t.edge((np.hypot(u_, v_) - .12) * .055), '#ff9ad0')
        h = t.at('hub') * (z > .015); t.fill(h * t.edge(np.maximum(np.abs(np.hypot(x, y) - .056) - .0035, y + .018)), '#2a0c50')
    f.still(); f.clip('honk', .25, fn=lambda p, t, u: (p.size('nose', 1 + .28 * bump(u, 0, .9), 1 + .28 * bump(u, 0, .9), 1 - .55 * bump(u, 0, .7)), [p.rot('lid' + q, -40 * bump(u, 0, 1)) for q in 'LR']), events=dict(ring=.02))
    f.point('gripL', 'wheel', (-.20, 0, 0), model=True); f.point('gripR', 'wheel', (.20, 0, 0), model=True); f.point('nose', 'wheel', (0, 0, .08), model=True); return f


@scene
def ticket():
    """One ticket to the last show ever: the ear and a star, no small print."""
    f = T('ticket', .28, height=.15, tex=512, light=(-.35, .6, .72), pen=.0022, tris=(80, 1500), outline=.5, show=dict(views=((0, 4), (35, 14), (180, 4), (90, 4)))); f.bone('a', 'root', (-.05, 0, 0)); f.bone('stub', 'a', (.055, 0, 0)); f.bone('end', 'stub', (.10, 0, 0))
    half = lambda n, y, d: [(-.14, y)] if False else None                                                                         # noqa: E731,F841
    up = [(x, .070 + (.004 if i % 2 else 0)) for i, x in enumerate(np.linspace(-.118, .118, 17))]; notch = lambda s: [(s * .14, .050 * s), (s * .128, .022 * s), (s * .118, .012 * s), (s * .118, -.012 * s), (s * .128, -.022 * s), (s * .14, -.050 * s)]   # noqa: E731
    O = [(x, -y) for x, y in up] + notch(1)[::-1] + up[::-1] + notch(-1)[::-1]; m = plate(O, .007, .0016, rings=1); f.add('card', m, 'gold', lambda V: (lambda h, k: dict(a=1 - h, stub=h * (1 - k), end=h * k))(ss(.03, .08, V[:, 0]), ss(.08, .14, V[:, 0])), dens=1.4)
    f.coat('gold', YEL, **{**GRAB, 'glow': .65, 'shine': .6})

    @f.under
    def pat(t):
        x, y, z = t.P.T; m = t.at('gold'); t.fill(m * t.edge(np.abs(np.maximum(np.abs(x) - .112, np.abs(y) - .056)) - .0022), '#c03a1a'); t.fill(m * t.edge(np.hypot(x - .055, np.mod(y, .014) - .007) - .0030), '#8a2010')
        a = np.arctan2(y, x + .045); d = np.hypot(x + .045, y); t.fill(m * t.edge(d * (1 + .13 * np.cos(a * 12)) - .050), '#ff4a8a'); [t.fill(m * (x > .062) * (x < .106) * t.edge(np.abs(y - yy) - .0035) * t.edge(np.abs(x - .084) - w), '#c03a1a') for yy, w in ((.036, .018), (.022, .012), (-.022, .018), (-.036, .010))]

    @f.over
    def dr(t):
        for s in (1, -1): t.stroke([(-.040, .024, s * .004), (-.058, .026, s * .004), (-.066, .008, s * .004), (-.060, -.008, s * .004), (-.052, -.018, s * .004), (-.046, -.030, s * .004), (-.036, -.026, s * .004), (-.034, -.012, s * .004), (-.026, .002, s * .004), (-.028, .016, s * .004), (-.040, .024, s * .004)], .0034, '#fff6c8', on='card', face=(0, 0, s)); t.stroke([(-.050, -.006, s * .004), (-.052, .010, s * .004), (-.042, .012, s * .004), (-.042, -.002, s * .004)], .0026, '#fff6c8', on='card', face=(0, 0, s))
    f.clip('idle', 1.6, loop=True, fn=lambda p, t, u: (p.rot('stub', 0, 10 * wave(u, 1), 0), p.rot('end', 0, 14 * wave(u, 1, -.15), 0), p.rot('a', 0, -6 * wave(u, 1), 0))); f.point('grip', 'a', (0, 0, 0), model=True); return f


@scene
def hook():
    """THE HOOK: the four bars nobody gets out of their head. A note with a barb, and it sings in its sleep."""
    f = T('hook', .22, 'hum', tex=512, light=(-.35, .6, .72), pen=.0026, tris=(500, 3500), outline=.5, show=dict(views=((0, 6), (35, 14), (180, 6), (90, 6)), close=dict(yaw=10, pitch=6, zoom=1.7, at=(0, -.05, 0)), close2=dict(yaw=-30, pitch=10, zoom=1.7, at=(.02, .05, 0)))); f.bone('all', 'root', (0, 0, 0)); f.bone('barb', 'all', (.02, .085, 0)); f.bone('jaw', 'all', (-.028, -.075, .03))
    f.add('stem', pipe([(.014, -.060, 0), (.016, .0, 0), (.018, .080, 0), (.030, .104, 0), (.062, .100, 0), (.090, .070, 0), (.092, .034, 0), (.074, .010, 0), (.052, .016, 0)], [.0085, .0085, .0095, .0115, .013, .013, .012, .0105, .007], 9, 26, cap='round', up=(0, 0, 1)), 'gold', lambda V: (lambda h: dict(all=1 - h, barb=h))(ss(.07, .10, V[:, 1]) * (V[:, 0] < .03) + (V[:, 0] >= .03)), dens=1.2)
    f.add('barb', merge(horn((.054, .014, 0), (.044, .056, 0), .013, (-.006, .0, 0), 7, 5), horn((.048, .034, 0), (.068, .044, 0), .008, (.002, -.004, 0), 6, 4)), 'gold', 'barb', contact=.3); f.add('eyelet', ring((.018, .100, 0), .012, .0045, 12, 5, (90, 0, 0)), 'pink', 'barb', contact=.4)
    H = Sculpt(res=.0026, zone='gold', bone='all'); H.add(ell((-.030, -.074, 0), (.058, .043, .042), (0, 0, 22))).cut(ell((-.040, -.090, .038), (.019, .011, .016), (0, 0, 14)), .003, 'mouth'); f.sculpt('head', H, tris=420, weights='all')
    f.coat('gold', YEL, **{**GRAB, 'glow': .85, 'shine': .6}); f.coat('pink', '#ff4a9a', shade='#a01468', glow=.5, shine=.5, **C0); f.coat('mouth', '#7a1430', shade='#4a0824', line=.6, ao=.2, **C0)

    @f.over
    def dr(t): [t.stroke([(x - .012, y, .05), (x - .002, y - .008, .05), (x + .010, y - .002, .05)], .0038, '#7a1430', on='head', face=(0, 0, 1)) for x, y in ((-.058, -.058), (-.020, -.047))]; t.dots(t.at('head') * ss(.016, .006, np.hypot(t.P[:, 0] + .062, t.P[:, 1] + .080)), .5, '#ff6a4a')
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: p.rot('all', 0, 10 * wave(u, 1), 6 * wave(u, 1, .25)).rot('barb', 0, 0, 5 * wave(u, 2)))
    f.clip('hum', 2.0, loop=True, fn=lambda p, t, u: (p.rot('all', 0, 24 * wave(u, 1), 14 * wave(u, 2)), p.size('all', 1 + .06 * wave(u, 4), 1 - .06 * wave(u, 4), 1 + .06 * wave(u, 4)), p.rot('barb', 0, 0, 12 * wave(u, 4)), p.move('all', y=.010 * abs(np.sin(TAU * u * 2)))))
    f.point('grip', 'all', (.016, .02, 0), model=True); return f


@scene
def braid():
    """What holds the two brides together: four meters of hair, half pink, half teal, and one glowing bow in the middle. b0 goes to one head, b9 to the other."""
    f = T('braid', 4., 'swing taut cut', height=.4, light=(-.35, .75, .56), pen=.0062, tris=(1500, 5000), outline=1., show=dict(views=((0, 6), (35, 16), (180, 6), (0, 60)), close=dict(yaw=12, pitch=8, zoom=5., at=(0, 0, 0)), more=[dict(yaw=0, pitch=6, zoom=3.2, at=(-1.5, 0, 0)), dict(clip='swing', t=.25, yaw=20, pitch=10), dict(clip='taut', t=.3, yaw=0, pitch=8), dict(clip='cut', t=.4, yaw=0, pitch=8)]))
    BX = np.linspace(-1.8, 1.8, 10); [f.bone('b%d' % i, 'root', (x, 0, 0)) for i, x in enumerate(BX)]; f.bone('bow', 'root', (0, 0, 0))

    def W(V):
        x = V[:, 0]; g = np.clip((x + 1.8) / .4, 0, 9); lo = np.minimum(np.floor(g), 8); h = g - lo; mid = lo == 4; h = np.where(mid, (x > 0) * 1., h); return {'b%d' % i: np.where(lo == i, 1 - h, 0) + np.where(lo == i - 1, h, 0) for i in range(10)}
    for s_, q in ((-1, 'L'), (1, 'R')):
        for k in range(3):
            X_ = np.linspace(1.98, .012, 40); ph = X_ * TAU / .62 + k * TAU / 3; P = np.stack([s_ * X_, .072 * np.sin(ph), .040 * np.sin(2 * ph)], 1); r = .052 * np.clip(np.minimum((2.02 - X_) / .10, 1.), .35, 1); f.add('hair%s%d' % (q, k), pipe(P, list(r), 6, 40, up=(0, 0, 1), smooth=False), 'hair' + q, W, contact=.5, line=1.)
        f.add('tie' + q, ring((s_ * 1.86, 0, 0), .070, .026, 12, 6, (0, 0, 90)), 'gold', W, contact=.4)
    loop = lambda s_: plate(Comicpts([(s_ * .020, .045), (s_ * .17, .195), (s_ * .355, .215), (s_ * .395, .025), (s_ * .355, -.155), (s_ * .17, -.135), (s_ * .020, -.045)], 3), .110, .036, dome=.030).at((0, 0, .110), (0, s_ * -8, 0))        # noqa: E731
    f.add('bow', merge(loop(-1), loop(1), globe((0, 0, .110), (.105, .100, .115), 12, 8)), 'bow', 'bow', contact=0, line=.9, dens=1.2); f.add('tails', merge(*[plate([(s_ * .015, -.030), (s_ * .085, -.030), (s_ * .245, -.420), (s_ * .160, -.385), (s_ * .095, -.440)], .050, .012, at=(0, 0, .110)) for s_ in (-1, 1)]), 'bow', 'bow', contact=0, line=.9)
    f.coat('hairL', '#ff4ab0', shade='#8a1488', hi='#ffc8ea', dots=.85, **C0); f.coat('hairR', '#18c8c8', shade='#0c4a90', hi='#c0fff4', dots=.85, **C0); f.coat('gold', '#ffb02a', shade='#b04a1c', shine=.5, **C0); f.coat('bow', GRN, **HIT)

    @f.under
    def pat(t): x, y, z = t.P.T; [t.fill(t.at('hair' + q) * t.bands(np.arctan2(z, y) * .05 + x * .30, .032, .20), c) for q, c in (('L', '#c02a98'), ('R', '#1088a8'))]; b = t.at('bow'); [t.fill(b * t.edge(np.abs(np.abs(x) - a - .20 * np.abs(y)) - .006) * (np.abs(y) < h) * (z > .1), '#4a9a10') for a, h in ((.125, .050), (.165, .030))]

    def lie(p, y, z):
        for i, x in enumerate(BX): e = 1 - (x / 1.8) ** 2; p.move('b%d' % i, 0, y(x, e), z(x, e))
        p.move('bow', 0, y(.2, 1.), z(.2, 1.)); return p
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: lie(p, lambda x, e: -.26 * e + .02 * e * wave(u, 1), lambda x, e: .06 * e * wave(u, 1, .2) + .02 * np.sin(x * 3 + TAU * u) * e).rot('bow', 6 * wave(u, 1), 0, 4 * wave(u, 1, .3)))
    f.clip('swing', 1.0, loop=True, fn=lambda p, t, u: lie(p, lambda x, e: -.10 * e + .16 * np.sin(x * 2.2 + TAU * u) * e, lambda x, e: .22 * np.cos(x * 1.4 + TAU * u) * e).rot('bow', 24 * wave(u, 1), 0, 22 * wave(u, 1, .3)))
    f.clip('taut', .5, loop=True, fn=lambda p, t, u: lie(p, lambda x, e: .012 * np.sin(x * 5) * e * wave(u, 4), lambda x, e: .010 * e * wave(u, 6)).size('bow', 1.05 + .06 * wave(u, 2)))

    def cut(p, t, u):                                                                                                             # the bow bursts, both halves whip back and hang from their heads
        k = ramp(t, .05, .45) ** 1.5; w = np.exp(-max(0, t - .3) * 4)
        for i, x in enumerate(BX): s_ = np.sign(x); d = 1.8 - abs(x); a = 88 * k + 14 * w * np.sin(t * 16) * (t > .3); a = np.radians(a); p.move('b%d' % i, s_ * (1.8 - np.cos(a) * d) - x, -np.sin(a) * d, .10 * np.sin(d * 4 + t * 14) * bump(t, .05, .7)); p.rot('b%d' % i, 0, 0, s_ * np.degrees(a) * (d > .01 or 1) * -1 * -1)
        p.size('bow', max(.01, (1 + 1.1 * ramp(t, 0, .06)) * (1 - ramp(t, .06, .14)))).rot('bow', 0, 0, 300 * t)
    f.clip('cut', .8, fn=cut, events=dict(crack=.05)); f.point('middle', 'bow', (0, 0, .12), model=True); return f


# ================================================================================================ things that fly
@scene
def loosehead():
    """DEADHEAD's head on tour without him: bites, laughs, hates to be held. The yellow band around the palm tree on top is the place for a hand."""
    import _f7head as H7
    f = T('loosehead', .45, 'fly held laugh bite', tex=512, height=.45, light=(-.35, .6, .72), pen=.0044, tris=(1500, 4200), outline=.8, fps=30, open_=.55, show=dict(views=((0, 4), (35, 10), (90, 4), (180, 6)), more=[dict(clip='fly', t=.15, yaw=30, pitch=6), dict(clip='held', t=.3, yaw=20, pitch=6), dict(clip='laugh', t=.1, yaw=-25, pitch=2)])); C = V3(0, -.045, 0)
    f.bone('all', 'root', (0, 0, 0)); f.bone('head', 'all', C); f.bone('jaw', 'head', C + (0, -.095, .02)); H7.head(f, C); f.under(lambda t: H7.paint(t, C)); SW = [(['hairL'], 3.2, .30, .8), (['hairR'], 3.2, .30, .8), ('hairT', 3.6, .28, .9)]; G = V3(0, .165, -.02) + C

    def lids(p, l, r): p.rot('lidL', l); p.rot('lidR', r)
    f.clip('idle', 1.6, loop=True, fn=lambda p, t, u: (p.rot('all', 0, 0, 13 * wave(u, 1)), p.move('all', .030 * wave(u, 1, .5), .006 * wave(u, 2), 0), p.rot('jaw', 6 + 10 * bump(u, .3, .6)), lids(p, 4 + 60 * bump(u, .7, .8), 4 + 60 * bump(u, .7, .8)), [p.rot('eye' + q, 0, 24 * wave(u, 1, .15)) for q in 'LR']), follow=SW)
    f.clip('fly', .6, loop=True, fn=lambda p, t, u: (p.rot('all', 14 + 8 * wave(u, 1), 0, 0) if False else p.rot('all', 10 * wave(u, 2), 12 * wave(u, 1), 360 * u), p.rot('jaw', 24 + 24 * wave(u, 2)), lids(p, -14, -14), p.rot('hairL', 0, 36, 0), p.rot('hairR', 0, -36, 0), p.rot('hairT', -34, 0, 0)))

    def held(p, t, u):                                                                                                            # hangs from the fist by its hair and does not care for it
        R = rot((10 * wave(u, 2), 34 * wave(u, 1), 20 * wave(u, 2, .2))); at = G - R @ G; p.move('all', *at); p.rot('all', 10 * wave(u, 2), 34 * wave(u, 1), 20 * wave(u, 2, .2)); p.rot('jaw', 16 + 16 * wave(u, 4)); lids(p, -12, -12); [p.rot('eye' + q, -14, 26 * wave(u, 2)) for q in 'LR']; p.squash('head', 1.06 + .03 * wave(u, 2))
    f.clip('held', 1.0, loop=True, fn=held, follow=SW[:2])
    f.clip('laugh', .8, loop=True, fn=lambda p, t, u: (p.move('all', 0, .035 * abs(wave(u, 2)), 0), p.rot('all', -14 + 7 * wave(u, 4), 0, 5 * wave(u, 1)), p.rot('jaw', 24 + 14 * wave(u, 4)), lids(p, 56, 56)), follow=SW)
    f.clip('bite', .4, fn=lambda p, t, u: (p.move('all', 0, 0, .10 * bump(t, .08, .30)), p.rot('all', key(t, (0, 0), (.09, -22), (.15, 12, 'in'), (.4, 0)), 0, 0), p.rot('jaw', key(t, (0, 4), (.09, 50), (.15, -4, 'in'), (.24, -2), (.4, 6))), lids(p, -12, -12), p.squash('head', 1 - .12 * bump(t, .13, .26))), events=dict(strike=.15), follow=SW)
    f.point('grip', 'hairT', (0, .20 + C[1], -.02), model=True); f.point('mouth', 'jaw', (0, -.10 + C[1], .16), model=True); return f


@scene
def coffin():
    """What PALLBEARER shoots: same red as his bazooka, spins like a football, and somebody lives in it."""
    from _f7 import coffin as COF, tray, heart, rot as _r
    f = T('coffin', 1.3, 'fly open', height=.40, light=(-.35, .7, .62), pen=.0050, tris=(500, 3000), outline=1., open_=.55, show=dict(views=((20, 14), (60, 24), (150, 10), (0, 4)), close=dict(yaw=35, pitch=30, zoom=1.5, at=(0, 0, 0)), more=[dict(clip='open', t=.25, yaw=35, pitch=30), dict(clip='open', t=.6, yaw=35, pitch=30), dict(clip='fly', t=.1, yaw=60, pitch=10)]))
    f.bone('all', 'root', (0, 0, 0)); w, h, L = .235, .150, 1.26; f.bone('glid', 'all', (.235, .155, 0)); M = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]]).T @ np.diag([1., 1., 1.]); M = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]]); pl = lambda m: m.at(R=M).at((0, 0, L / 2))                                                            # noqa: E731
    f.add('box', pl(tray(COF(w, L), -h, h, .026, .026)), 'wood', 'all', contact=.4); f.add('glid', pl(plate(COF(w, L, .012), .034, .010, at=(0, 0, h + .018), rings=1)), 'wood', 'glid', contact=.4)
    f.add('deco', pl(merge(plate(heart(.115, (0, .84), n=2), .030, .010, at=(0, 0, h + .042)), *[plate([(-.10 - y * .07, y), (.10 + y * .07, y), (.105 + y * .07, y + .045), (-.105 - y * .07, y + .045)], .026, .006, at=(0, 0, h + .036)) for y in (.16, .46)])), 'gold', 'glid', line=.8, contact=0)
    f.add('handles', merge(*[pipe([(s * .17, 0, z), (s * .262, 0, z), (s * .262, 0, z + .2), (s * .17, 0, z + .2)], .016, 6, 7) for s in (-1, 1) for z in (-.34, .10)]), 'gold', 'all', line=.7, contact=.4); f.add('nose', merge(*[globe((x, y, .0), (.030, .030, .016), 8, 5) for x, y in ((-.075, .075), (.075, .075), (-.075, -.075), (.075, -.075))]).at((0, 0, -L / 2 + .0)), 'gold', 'all', line=.6, contact=.3)
    f.add('pillow', rounded((.27, .075, .22), .034, at=(0, -h + .070, -.44)), 'pillow', 'all', contact=.5); f.add('fuse', merge(ring((0, 0, L / 2 + .015), .075, .024, 14, 6, (90, 0, 0))), 'gold', 'all', contact=.4)
    f.coat('wood', '#ee2f3a', shade='#6a0c3c', hi='#ffb8a8', shine=.35, scuff=.3, grime=.1); f.coat('rim', '#ff8a7a', shade='#a02040', **C0); f.coat('lining', '#ff4a9a', shade='#8a1470', hi='#ffc8e4', dots=.8, **C0); f.coat('gold', '#ffb02a', shade='#b04a1c', hi='#fff2b0', shine=.55, **C0); f.coat('pillow', '#fff6e8', shade='#a898d8', hi='#ffffff', **C0)

    @f.under
    def pat(t): x, y, z = t.P.T; w_ = t.at('wood'); t.fill(w_ * t.bands(x + .020 * np.sin(z * 8) + t.noise(4, 2, 2) * .05, .070, .17), '#b81436'); l = t.at('lining'); g = .085; t.fill(l * t.edge(np.abs(np.mod(z + x, g) - g / 2) - .003), '#c81a78'); t.fill(l * t.edge(np.abs(np.mod(z - x, g) - g / 2) - .003), '#c81a78')
    f.clip('idle', 2., loop=True, fn=lambda p, t, u: p.rot('glid', 0, 0, -1.2 * abs(wave(u, 4)) * bump(u, .4, .8)))
    f.clip('fly', .5, loop=True, fn=lambda p, t, u: p.rot('all', 0, 0, 360 * u)); f.clip('open', .6, fn=lambda p, t, u: (p.rot('glid', 0, 0, -key(t, (0, 0), (.12, 8), (.17, 0), (.38, 172, 'out'), (.48, 150), (.6, 160))), p.move('all', 0, .06 * bump(t, .12, .34), 0), p.rot('all', 0, 0, 6 * bump(t, .1, .3) - 4 * bump(t, .3, .5))), events=dict(open=.25)); f.point('middle', 'all', (0, 0, 0), model=True); return f


# ================================================================================================ things that stand about
def axang(n, deg):
    """Rotation by deg about the direction n."""
    n = np.asarray(n, float) / np.linalg.norm(n); a = np.radians(deg); K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


@scene
def barrel():
    """Holds its breath, and has done so for years. The green bung on top is the only thing that keeps it in."""
    f = T('barrel', 1.1, 'armed', light=(-.4, .65, .65), pen=.0056, tris=(500, 4500), outline=1., open_=.6, show=dict(close=dict(yaw=14, pitch=6, zoom=1.7, at=(0, .62, 0)), more=[dict(clip='armed', t=.12, yaw=20, pitch=8)])); f.bone('all', 'root', (0, 0, 0)); f.bone('top', 'all', (0, .95, 0)); f.bone('bung', 'top', (0, .98, 0)); f.bone('mouth', 'all', (0, .505, .30)); f.bone('jaw', 'mouth', (0, .46, .33))
    f.add('drum', turned([(0, 0), (.325, 0), (.352, .018), (.352, .050), (.330, .075), (.335, .290), (.362, .315), (.362, .340), (.336, .365), (.338, .640), (.364, .665), (.364, .690), (.336, .715), (.330, .900), (.330, .915), (0, .915)], 24), 'red', 'all')
    f.add('lid', turned([(0, .900), (.335, .900), (.358, .915), (.360, .955), (.338, .972), (.305, .965), (.295, .945), (.10, .955), (0, .955)], 24), 'red2', 'top', contact=.5); f.add('collar', turned([(0, .94), (.115, .94), (.120, .955), (.105, .985), (0, .985)], 14), 'steel', 'top', contact=.5)
    f.add('bung', turned([(0, .96), (.080, .96), (.090, 1.0), (.092, 1.05), (.080, 1.095), (.045, 1.125), (0, 1.13)], 14), 'hot', 'bung', contact=0, dens=1.3)
    f.add('goo', merge(*[pipe([(np.sin(a) * .325, .966, np.cos(a) * .325), (np.sin(a) * .368, .955, np.cos(a) * .368), (np.sin(a) * .372, .90, np.cos(a) * .372), (np.sin(a) * .362, .90 - L, np.cos(a) * .362)], [.020, .032, .026, .036], 7, 7) for a, L in ((-1.02, .16), (-.78, .06), (0., .025), (.92, .24), (1.2, .10), (2.4, .12), (2.75, .22), (4.3, .13))]), 'hot', 'all', line=.7, contact=0)
    aa = np.radians(np.linspace(-46, 46, 13)); on = lambda a, y, r: np.stack([np.sin(a) * r, y + 0 * a, np.cos(a) * r], 1); up_ = .545 + .050 * (aa / aa[-1]) ** 2; lo = .425 + .125 * (aa / aa[-1]) ** 2                                                    # noqa: E731
    f.add('maw', merge(pipe(on(aa, (up_ + lo) / 2, .333), .050, 6, 12, flat=.22, up=(0, 1, 0))), 'maw', 'mouth', line=.4, contact=0); f.add('lipU', pipe(on(aa, up_, .345), [.012, .024, .027, .024, .012], 7, 14), 'lip', 'mouth', line=.8, contact=.3); f.add('lipD', pipe(on(aa, lo - .012, .345), [.012, .026, .030, .026, .012], 7, 14), 'lip', 'jaw', line=.8, contact=.3)
    a8 = aa * .86; f.add('teethU', teeth(on(a8, .545 + .05 * (a8 / aa[-1]) ** 2 - .010, .349), 9, .055, (0, -1, 0), .024, seed=5, sharp=False, k=4, jitter=.25, gap=.04, flat=.5, shrink=.25), 'tooth', 'mouth', line=.7, contact=0); f.add('teethD', teeth(on(a8, .425 + .125 * (a8 / aa[-1]) ** 2 + .004, .349), 8, .058, (0, 1, 0), .025, seed=6, sharp=False, k=4, jitter=.25, gap=.04, flat=.5, shrink=.25), 'tooth', 'jaw', line=.7, contact=0)
    f.eye('eyeL', (-.105, .745, .312), .088, 'all', deg=(0, -16, 0), flat=.62, iris='#7a2af0', pupil=.42, irisr=.42, white='#fff8e4', lid='#c01438', lidopen=34, lidtilt=14, low='#c01438', lowopen=24, veins=4, glow=.3, n=12, dens=1.3); f.add('browL', pipe([(-.215, .815, .285), (-.12, .880, .325), (-.035, .845, .345)], [.010, .022, .013], 6, 6), 'dark', 'all', line=.6, contact=.3); f.mirror('browL')
    f.coat('red', '#f0243c', shade='#7a0a4a', hi='#ffc0a8', shine=.45, grime=.25, scuff=.4); f.coat('red2', '#ff5a4a', shade='#90104a', hi='#ffd0b0', shine=.45, grime=.1); f.coat('steel', '#7a5cf4', shade='#2c1a84', hi='#dcd0ff', shine=.5); f.coat('hot', GRN, **HIT); f.coat('lip', '#ff8a6a', shade='#a01450', hi='#ffe4d0', shine=.5, **C0); f.coat('maw', '#3a0430', shade='#1c0218', light=0, **C0); f.coat('tooth', '#fffbe8', shade='#c0a0d8', hi='#ffffff', ao=.1, glow=.2, **C0); f.coat('dark', '#3a0a40', shade='#1c0424', hi='#a060c0', **C0)

    @f.under
    def pat(t):
        x, y, z = t.P.T; m = t.at('drum'); t.fill(m * (np.abs(y - .185) < .062) * (np.mod(np.arctan2(x, z) * .336 * .9 + y, .13) < .065), '#ffd8a0'); t.fill(m * t.edge(np.abs(np.abs(y - .185) - .062) - .005), '#4a0a3a')
        t.fill(m * (z > 0) * ss(.075, .02, np.hypot(np.abs(x) - .272, (y - .60) * 1.1)) * .7, '#ff8a7a')
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: (p.size('all', 1 + .012 * wave(u, 1), 1 - .008 * wave(u, 1), 1 + .012 * wave(u, 1)), [p.rot('lid' + q, 50 * bump(u, .62, .70)) for q in 'LR'], p.size('bung', 1 + .05 * wave(u, 2))))

    def arm(p, t, u):
        j = np.sin(TAU * u * 5); p.move('all', .012 * j, .014 * abs(np.sin(TAU * u * 3)), 0); p.rot('all', 2 * np.cos(TAU * u * 4), 0, 3 * j); p.move('jaw', .006 * j, -.012 - .010 * wave(u, 3), 0); p.size('mouth', 1.06, 1.10, 1.03); p.move('top', y=.035 + .030 * wave(u, 2)); p.rot('top', 5 * wave(u, 2, .2), 0, 6 * wave(u, 1)); p.size('bung', 1.25 + .18 * wave(u, 1))
        for q in 'LR': p.rot('lid' + q, -30); p.rot('low' + q, 20); p.rot('eye' + q, 0, 0, 0)
    f.clip('armed', .5, loop=True, fn=arm); f.point('top', 'bung', (0, 1.13, 0), model=True); return f


@scene
def dryer():
    """A hood that dries hair and would not say no to the head. In curlers herself."""
    f = T('dryer', 1.7, 'on open', light=(-.4, .7, .60), pen=.0068, tris=(1000, 7000), outline=1., open_=.55, show=dict(close=dict(yaw=16, pitch=2, zoom=2.0, at=(0, 1.42, 0)), more=[dict(clip='open', t=.5, yaw=30, pitch=6), dict(clip='on', t=.1, yaw=-30, pitch=6), dict(yaw=20, pitch=-24, zoom=2.0, at=(0, 1.4, 0))])); PV = V3(0, 1.50, -.33); f.bone('arm', 'root', (0, 1.0, -.31)); f.bone('hood', 'arm', PV)
    f.add('foot', turned([(0, 0), (.285, 0), (.300, .018), (.290, .045), (.110, .075), (.058, .11), (.052, .36), (.090, .395), (0, .40)], 20), 'chrome', 'root'); f.add('seat', rounded((.56, .15, .52), .055, at=(0, .470, .01)), 'plush', 'root', contact=.5); f.add('back', rounded((.52, .60, .13), .055, (-8, 0, 0), (0, .840, -.262)), 'plush', 'root', contact=.5)
    f.add('armsL', merge(pipe([(-.27, .43, .16), (-.325, .46, .16), (-.330, .66, .16), (-.330, .685, .12), (-.330, .685, -.20), (-.27, .69, -.26)], .020, 7, 14), pipe([(-.330, .700, .17), (-.330, .705, 0), (-.330, .700, -.16)], [.034, .040, .034], 8, 5)), 'chrome', 'root', contact=.5); f.mirror('armsL')
    f.add('step', merge(pipe([(-.14, .40, .20), (-.15, .22, .36), (-.15, .17, .40)], .017, 6, 5), pipe([(.14, .40, .20), (.15, .22, .36), (.15, .17, .40)], .017, 6, 5), rounded((.40, .035, .13), .014, (12, 0, 0), (0, .165, .43))), 'chrome', 'root', contact=.5)
    f.add('post', pipe([(0, .62, -.330), (0, 1.0, -.375), (0, 1.36, -.40), (0, 1.50, -.35)], [.030, .028, .026, .034], 9, 10, cap='flat'), 'chrome', 'root', contact=.5); C = V3(0, 1.30, -.015)
    prof = [(0, .285), (.120, .262), (.200, .185), (.232, .070), (.236, .0), (.262, -.018), (.290, 0), (.296, .040), (.284, .150), (.236, .262), (.140, .335), (.050, .358), (0, .360)]; f.add('hood', turned(prof, 26, at=C, zones=['hot'] * 4 + ['rim'] * 3 + ['hood'] * 5), 'hood', 'hood', dens=1.1, contact=.4)
    f.add('hinge', merge(turned([(0, -.09), (.055, -.09), (.060, -.07), (.060, .07), (.055, .09), (0, .09)], 12, at=PV, **X), pipe([PV + (0, 0, .03), (0, 1.50, -.22)], .034, 8, 2, cap='flat')), 'chrome', 'hood', contact=.5)
    f.add('knobs', same([turned([(0, 0), (.085, 0), (.090, .020), (.070, .050), (.030, .060), (0, .060)], 14).at(deg=(0, 0, -s * 90)).at(C + V3(s * .275, .085, 0)) for s in (-1, 1)]), 'rim', 'hood', contact=.5)
    roll = lambda: turned([(0, -.105), (.050, -.105), (.058, -.095), (.058, .095), (.050, .105), (0, .105)], 11, shape=lambda a, y: 1 + .06 * np.cos(a * 11 / 2 * 2), **X)                                                             # noqa: E731
    f.add('curls', same([roll().at(C + V3(x, y, z), (r, 0, w)) for x, y, z, r, w in ((-.125, .335, .12, 20, 22), (.125, .335, .12, 20, -22), (0, .395, .0, 0, 0), (0, .365, -.14, -30, 0))]), 'curl', 'hood', contact=.5, line=.8)
    f.eye('eyeL', C + (-.098, .195, .225), .068, 'hood', deg=(-14, -20, 0), flat=.62, iris='#ff7a1e', pupil=.42, irisr=.55, white='#fff8e4', lid='#0a8a9c', lidopen=16, lidtilt=-14, glow=.3, n=12, dens=1.4)
    ar = np.radians(np.linspace(-52, 52, 9)); f.add('teeth', teeth(np.stack([np.sin(ar) * .262, 0 * ar + C[1] - .006, np.cos(ar) * .262 + C[2]], 1), 9, .062, (0, -1, 0), .024, seed=4, sharp=False, k=4, jitter=.35, gap=.05, flat=.5, shrink=.2), 'tooth', 'hood', line=.7, contact=0); f.add('nails', same([globe((s * .330, .712, z), (.013, .013, .013), 6, 4) for s in (-1, 1) for z in (-.1, .1)]), 'rim', 'root', line=.4) if False else None
    f.coat('chrome', '#a8b4f8', shade='#3c3a98', hi='#ffffff', shine=.8, grime=.1); f.coat('plush', '#ff4a9a', shade='#8a1470', hi='#ffc8e4', dots=.85, solid=.4, grime=.2, scuff=.1); f.coat('hood', '#14b8c8', shade='#0a3a88', hi='#c8fff8', shine=.7, grime=.05); f.coat('rim', '#fff2e2', shade='#a88ad0', hi='#ffffff', shine=.4, **C0); f.coat('hot', '#ff7a1e', shade='#c0203a', hi='#fff0a0', glow=.75, ao=.2, light=0, **C0); f.coat('curl', '#ff8a2a', shade='#a82a4a', hi='#ffe0a0', **C0); f.coat('tooth', '#fffbe8', shade='#b8a0d8', hi='#ffffff', ao=.1, glow=.2, **C0)

    @f.under
    def pat(t):
        x, y, z = t.P.T; h = t.at('hot'); d = np.hypot(x, z - C[2]); t.fill(h * t.edge(np.abs(np.mod(d, .05) - .025) - .006), '#8a1430'); b = t.at('back'); t.fill(np.clip(b * (z > -.24), 0, 1) * t.edge(np.abs(np.mod(x + .13, .13) - .065) - .005 + 9 * (np.abs(y - .84) > .24)), '#a81a78'); c = t.at('curls'); t.fill(c * t.bands(x, .035, .24), '#c8402a')

    @f.over
    def dr(t): t.stroke([C + V3(np.sin(a) * .30, .040 - .022 * np.cos(a * 1.6), np.cos(a) * .30) for a in np.linspace(-.95, .95, 9)], .010, '#0a2a5a', on='hood')
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (p.rot('hood', 1.5 * wave(u, 1), 0, 0), [p.rot('lid' + q, 6 + 60 * bump(u, .5, .57)) for q in 'LR']))
    f.clip('on', .4, loop=True, fn=lambda p, t, u: (p.rot('hood', 3 + 2.5 * wave(u, 4), 0, 2.2 * wave(u, 3)), p.size('hood', 1 + .02 * wave(u, 2), 1 - .03 * wave(u, 2), 1 + .02 * wave(u, 2)), [p.rot('lid' + q, -24) for q in 'LR']))
    f.clip('open', .5, fn=lambda p, t, u: (p.rot('hood', -key(t, (0, 0), (.07, -6), (.34, 84, 'out'), (.5, 74)), 0, 0), [p.rot('lid' + q, -24 * bump(t, .02, .5)) for q in 'LR']), events=dict(open=.10)); f.point('hood', 'hood', C, model=True); return f


@scene
def tollbell():
    """The stadium bell: all mouth, and the green ball on its tongue is the place to hit it."""
    f = T('tollbell', 1.0, 'ring', light=(-.4, .65, .65), pen=.0054, tris=(600, 5000), outline=1., open_=.55, show=dict(views=((0, 0), (35, -14), (90, 0), (180, 6)), close=dict(yaw=14, pitch=-10, zoom=1.5, at=(0, -.1, 0)), more=[dict(clip='ring', t=.22, yaw=20, pitch=-6), dict(clip='ring', t=.6, yaw=20, pitch=-6)])); f.bone('bell', 'root', (0, .385, 0)); f.bone('clap', 'bell', (0, .12, 0))
    f.add('beam', merge(rounded((1.0, .13, .17), .035, at=(0, .425, 0)), *[rounded((.06, .19, .22), .018, at=(s * .40, .420, 0)) for s in (-1, 1)]), 'wood', 'root'); f.add('straps', merge(*[pipe([(x, .20, z), (x * 1.2, .33, z * 1.6), (x * 1.2, .50, z * 1.6), (0 + x * .6, .515, 0)], .024, 6, 8) for x, z in ((-.11, .055), (.11, .055), (-.11, -.055), (.11, -.055))]), 'trim', 'bell', contact=.5)
    prof = [(0, .140), (.110, .120), (.180, .020), (.215, -.160), (.300, -.340), (.372, -.415), (.412, -.420), (.425, -.385), (.350, -.300), (.282, -.140), (.255, .020), (.235, .130), (.165, .215), (.060, .245), (0, .248)]; f.add('bell', turned(prof, 26, zones=['maw'] * 5 + ['trim'] * 2 + ['bell'] * 7), 'bell', 'bell', dens=1.1); f.add('hoop', ring((0, -.255, 0), .322, .020, 26, 6), 'trim', 'bell', contact=.5)
    f.add('tongue', pipe([(0, .10, 0), (0, -.10, .015), (0, -.28, .02), (0, -.40, 0)], [.022, .030, .042, .034], 8, 8), 'tongue', 'clap', contact=.2); f.add('ball', globe((0, -.462, 0), (.108, .108, .108), 14, 9), 'hot', 'clap', contact=0, dens=1.3)
    f.eye('eyeL', (-.100, .005, .218), .082, 'bell', deg=(-8, -18, 0), flat=.62, iris='#ff4a9a', pupil=.42, irisr=.55, white='#fff8e4', lid='#0a7a9c', lidopen=12, lidtilt=-16, glow=.3, n=12, dens=1.3); f.add('browL', pipe([(-.205, .085, .175), (-.11, .130, .225), (-.03, .100, .255)], [.010, .022, .014], 6, 6), 'dark', 'bell', line=.6, contact=.3); f.mirror('browL')
    f.coat('bell', '#12b8a8', shade='#0a3a7c', hi='#c8ffe8', shine=.65, grime=.25, scuff=.3); f.coat('trim', '#ff8a2a', shade='#a02a4a', hi='#ffe0a0', shine=.5); f.coat('maw', '#4a0c50', shade='#24042c', light=0, ao=.5, **C0); f.coat('wood', '#7a4ad8', shade='#2c1470', hi='#d8c0ff', grime=.3); f.coat('tongue', '#ff6a9a', shade='#a0206a', hi='#ffd8e0', shine=.3, **C0); f.coat('hot', GRN, **HIT); f.coat('dark', '#0a2a5a', shade='#04123a', hi='#5aa0d0', **C0)

    @f.under
    def pat(t):
        x, y, z = t.P.T; b = t.at('bell'); a = np.arctan2(x, z); k = np.abs(np.mod(a / TAU * 12, 1) - .5) * 2; t.fill(b * t.edge(np.abs(y + .165 + .035 * k) - .008), '#ffd8a0'); w = t.at('wood'); t.fill(w * t.bands(y + .02 * np.sin(x * 9) + t.noise(4, 2, 2) * .05, .05, .18), '#5a2ab0')

    def sw(p, A, B_, ex=0.): p.rot('bell', 0, 0, A); p.rot('clap', 0, 0, B_); [p.rot('lid' + q, -26 * ex) for q in 'LR']
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (sw(p, 2.5 * wave(u, 1), -5 * wave(u, 1, .15)), [p.rot('lid' + q, 60 * bump(u, .5, .57)) for q in 'LR']))

    def rg(p, t, u): e = np.exp(-t * 1.7) * (1 - ramp(t, 1.2, 1.6)); s = np.sin(TAU * t / .8); sw(p, 38 * e * s, -34 * e * np.sin(TAU * t / .8 - .5), 1 - ramp(t, 1.1, 1.6)); q = .05 * np.exp(-t * 5) * np.sin(t * 60); p.size('bell', 1 + q, 1 - q, 1 + q)                  # noqa: E704
    f.clip('ring', 1.6, fn=rg, events=dict(ring=.12)); f.point('mouth', 'clap', (0, -.462, .105), model=True); return f


@scene
def turnstile():
    """The last man at the gate: three hands that all say no, and a mouth that only opens for the right ticket."""
    f = T('turnstile', 1.2, 'deny turn', light=(-.4, .65, .65), pen=.0054, tris=(1500, 7000), outline=1., open_=.7, show=dict(close=dict(yaw=-10, pitch=4, zoom=1.9, at=(.2, .92, 0)), more=[dict(clip='deny', t=.12, yaw=15, pitch=6), dict(clip='turn', t=.35, yaw=15, pitch=6), dict(yaw=60, pitch=16)])); BX = .33; HB = V3(.105, .80, .02); f.bone('box', 'root', (BX, 0, 0)); f.bone('head', 'box', (BX, .70, 0)); f.bone('rotor', 'root', HB); f.bone('jaw', 'head', (BX, .885, .20)); f.bone('cap', 'head', (BX, 1.145, 0))
    f.add('box', rounded((.36, .72, .42), .045, at=(BX, .39, 0), taper=.94), 'plum', 'box'); f.add('base', rounded((.46, .07, .52), .025, at=(BX, .035, 0)), 'steel', 'root', contact=.5); f.add('head', rounded((.40, .44, .46), .080, at=(BX, .925, 0)), 'plum', 'head', contact=.6)
    f.add('lipU', pipe([(BX - .125, .925, .232), (BX, .940, .245), (BX + .125, .925, .232)], [.018, .024, .018], 7, 7), 'hotY', 'head', line=.8, contact=0); f.add('lipD', pipe([(BX - .125, .865, .232), (BX, .850, .245), (BX + .125, .865, .232)], [.018, .026, .018], 7, 7), 'hotY', 'jaw', line=.8, contact=0)
    f.eye('eyeL', (BX - .088, 1.045, .222), .072, 'head', deg=(0, -6, 0), flat=.62, iris='#12b8a8', pupil=.44, irisr=.55, white='#fff8e4', lid='#5a24b0', lidopen=20, lidtilt=-16, glow=.3, n=12, dens=1.4, both=False) if False else None
    for q, s in (('L', -1), ('R', 1)): f.eye('eye' + q + 'x', (BX + s * .088, 1.040, .224), .074, 'head', deg=(0, s * 6, 0), flat=.62, iris='#12b8a8', pupil=.44, irisr=.55, white='#fff8e4', lid='#5a24b0', lidopen=20, lidtilt=s * 16, glow=.3, n=12, dens=1.4, both=False)
    f.add('cap', merge(turned([(0, 1.130), (.205, 1.130), (.212, 1.150), (.206, 1.195), (.245, 1.240), (.235, 1.268), (.10, 1.290), (0, 1.292)], 20, zones=['band', 'band', 'band', 'cloth', 'cloth', 'cloth', 'cloth'], at=(BX, 0, 0)), sheet(lambda u, v: np.stack([BX + np.sin((u - .5) * 2.3) * (.20 + .085 * v), 1.142 - .055 * v ** 1.6 - .02 * (2 * u - 1) ** 2 * v, np.cos((u - .5) * 2.3) * (.20 + .115 * v)], 1), 10, 3, .014, zones=('peak', 'peak'))), 'cloth', 'cap', contact=.5); f.add('badge', plate([(np.cos(a) * r + BX, np.sin(a) * r + 1.205) for i, a in enumerate(np.arange(10) / 10 * TAU + TAU / 4) for r in ((.044, .021)[i % 2],)], .02, .005, at=(0, 0, .232)), 'gold', 'cap', contact=.3)
    AX = V3(-1, -1, 0) / 2 ** .5; f.add('hub', turned([(0, -.09), (.075, -.09), (.080, -.06), (.095, .02), (.085, .07), (.040, .095), (0, .10)], 14, at=HB, R=look(AX)), 'steel', 'rotor', contact=.4)
    arm = pipe([(-.03, 0, 0), (-.30, 0, 0), (-.43, 0, 0)], [.030, .027, .027], 9, 3, cap='flat'); cuff = turned([(0, -.030), (.042, -.030), (.052, -.018), (.052, .012), (.040, .022), (0, .022)], 11, at=(-.425, 0, 0), **X)
    hand = merge(globe((-.505, 0, 0), (.070, .072, .036), 11, 7), *[pipe([(-.545, y, 0), (-.600, y * 1.35, .004), (-.655 + abs(y) * .5, y * 1.6, 0)], [.021, .023, .020], 7, 5) for y in (-.045, -.004, .040)], pipe([(-.475, .050, .005), (-.490, .100, .012), (-.515, .128, .012)], [.020, .023, .020], 7, 5)); RA = [axang(AX, a) for a in (0, 120, 240)]
    f.add('arms', same([arm.at(R=R).at(HB) for R in RA]), 'pole', 'rotor', contact=.4); f.add('cuffs', same([cuff.at(R=R).at(HB) for R in RA]), 'pink', 'rotor', contact=.4); f.add('hands', same([hand.at(R=R).at(HB) for R in RA]), 'glove', 'rotor', contact=.3)
    f.coat('plum', '#8a4af0', shade='#33107c', hi='#dcc4ff', shine=.3, grime=.25, scuff=.3); f.coat('steel', '#a8b4f8', shade='#3c3a98', hi='#ffffff', shine=.7, grime=.1); f.coat('hotY', YEL, **{**GRAB, 'glow': .75}); f.coat('cloth', '#ff5a3a', shade='#90104a', hi='#ffc8a0', **C0); f.coat('band', '#2a1a5c', shade='#120a34', hi='#8a7ad8', **C0); f.coat('peak', '#2a1a5c', shade='#120a34', hi='#b0a4ff', shine=.8, **C0); f.coat('gold', '#ffb02a', shade='#b04a1c', hi='#fff2b0', shine=.6, **C0); f.coat('pole', '#fff2e2', shade='#a88ad0', hi='#ffffff', shine=.4, **C0); f.coat('pink', '#ff4a9a', shade='#8a1470', hi='#ffc8e4', **C0); f.coat('glove', '#fffaf0', shade='#a8a0e0', hi='#ffffff', **C0)

    @f.under
    def pat(t):
        x, y, z = t.P.T; h = t.at('head') * (z > .15); t.fill(h * t.edge(np.hypot((x - BX) / .125, (y - .895) / .045) * .05 - .05), '#2a0428'); b = t.at('box'); t.fill(b * (z > .15) * (np.abs(x - BX) < .13) * t.edge(np.abs(y - .36) - .23) * (np.abs(np.mod(y, .115) - .0575) < .030), '#ff8a2a'); a = t.at('arms')
        for R in RA: q = (t.P - HB) @ R; t.fill(a * (np.hypot(q[:, 1], q[:, 2]) < .04) * (q[:, 0] < -.1) * (np.mod(q[:, 0] * 1. + q[:, 1] * .6, .12) < .06), '#ff4a5a')

    def lids(p, a): [p.rot('lideye' + q + 'x' if False else 'lid' + q + 'x', a) for q in 'LR' if 'lid' + q + 'x' in p.sk.names]
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (p.turn('rotor', axang(AX, 3 * wave(u, 1))), p.rot('head', 0, 6 * wave(u, 1), 1.5 * wave(u, 2)), lids(p, 60 * bump(u, .6, .67)), p.rot('jaw', 3 + 3 * wave(u, 2))))
    f.clip('deny', .5, fn=lambda p, t, u: (p.turn('rotor', axang(AX, 13 * np.sin(TAU * t * 6) * bump(t, 0, .5))), p.rot('head', 0, 26 * np.sin(TAU * t * 4) * bump(t, 0, .5), 0), lids(p, -20 * bump(t, 0, .5)), p.rot('cap', 0, 0, 8 * np.sin(TAU * t * 4 - 1) * bump(t, 0, .5))), events=dict(clack=.06))
    f.clip('turn', .9, fn=lambda p, t, u: (p.turn('rotor', axang(AX, key(t, (0, 0), (.08, -8), (.45, 126, 'in'), (.54, 117, 'out'), (.62, 120), (.9, 120)))), p.rot('jaw', 34 * bump(t, 0, .34)), p.rot('head', key(t, (0, 0), (.12, -8), (.40, 14), (.9, 0)), 0, 0), p.move('cap', 0, .10 * bump(t, .40, .75), 0), p.rot('cap', -14 * bump(t, .40, .75), 0, 0), lids(p, 50 * bump(t, .35, .75))), events=dict(click=.45))
    f.point('slot', 'head', (BX, .895, .25), model=True); f.point('arm', 'rotor', HB + (-.5, 0, .05), model=True); return f


@scene
def bones():
    """The three smallest bones there are, a good deal larger: hammer, anvil, stirrup. They sleep; a tap on the green nose wakes one bar of the song."""
    f = T('bones', 2.4, 'hit1 hit2 hit3', height=1.5, light=(-.4, .65, .65), pen=.0064, tris=(1500, 7000), outline=1., open_=.7, show=dict(views=((0, 4), (30, 10), (180, 6)), close=dict(yaw=8, pitch=4, zoom=2.4, at=(-1.1, 1.0, 0)), more=[dict(yaw=8, pitch=4, zoom=2.4, at=(0, 1.0, 0)), dict(yaw=8, pitch=4, zoom=2.4, at=(1.1, 1.0, 0)), dict(clip='hit2', t=.08, yaw=10, pitch=4, zoom=2.4, at=(0, 1., 0))])); N3 = [(-1.12, 'hammer', '#ff4a9a', '#8a1470'), (0., 'anvil', '#ff8a2a', '#a02a4a'), (1.12, 'stirrup', '#12b8c4', '#0a3a88')]; NP = []
    for i, (x, nm, c, sc) in enumerate(N3):
        k = str(i + 1); at = V3(x, 0, 0); f.bone('b' + k, 'root', at + (0, .60, 0)); S_ = Sculpt(res=.0135, zone='bone', bone='b' + k)
        f.add('foot' + k, merge(turned([(0, 0), (.200, 0), (.212, .014), (.200, .038), (.070, .060), (.030, .085), (.026, .60), (0, .60)], 16, at=at)), 'st' + k, 'root', contact=.5); f.add('nut' + k, turned([(0, .57), (.050, .57), (.062, .59), (.058, .635), (.040, .66), (0, .66)], 12, at=at), 'gold', 'b' + k, contact=.4)
        G = 1.36; q3 = lambda dx, dy, dz=0.: at + V3(dx * G, .64 + (dy - .64) * G, dz * G); R3 = lambda *r: tuple(np.array(r) * G); cn = lambda a, b, r0, r1: cone(tuple(q3(*a)), tuple(q3(*b)), r0 * G, r1 * G)                 # noqa: E731
        if nm == 'hammer': S_.add(ell(q3(0, 1.02), R3(.205, .175, .125))).add(ell(q3(.02, 1.17, -.01), R3(.150, .100, .105)), .06).add(cn((0, .92), (0, .68), .080, .046), .08).add(cn((.17, .98), (.33, .90, .02), .052, .030), .06).add(cn((-.17, 1.05), (-.30, 1.14), .046, .030), .06)
        elif nm == 'anvil': S_.add(box(tuple(q3(0, 1.02)), R3(.185, .125, .100), .06)).add(cn((-.15, 1.09), (-.37, 1.13), .080, .026), .05).add(cn((.10, .98), (.27, .80), .066, .028), .06).add(cn((0, .92), (0, .67), .085, .050), .06).add(ell(q3(.12, 1.12), R3(.110, .052, .095)), .04)
        else: S_.add(torus(tuple(q3(0, .93)), .175 * G, .046 * G, (90, 0, 0))).add(box(tuple(q3(0, .725)), R3(.250, .040, .085), .035), .04).add(ell(q3(0, 1.10), R3(.165, .125, .115)), .05).add(ell(q3(0, 1.235, -.01), R3(.085, .055, .070)), .04).add(cone(tuple(at + (0, .74, 0)), tuple(at + (0, .63, 0)), .075, .050), .04)
        f.sculpt('bone' + k, S_, tris=820, weights='b' + k, dens=1.1); ny, z = (1.00, 1.00, 1.075)[i], (.120, .100, .112)[i]; NP.append(q3(0, ny, z + .012)); f.add('nose' + k, globe(NP[-1], R3(.062, .058, .050), 14, 9), 'hot', 'b' + k, contact=0, dens=1.3)
        for q, s in (('L', -1), ('R', 1)): f.eye('eye%s%s' % (q, k), q3(s * .080, ny + .074, z - .020), .052 * G, 'b' + k, deg=(-6, s * 12, 0), flat=.70, iris=c, pupil=.42, irisr=.58, white='#fff8e4', lid='#e0b8f0', lidopen=6, lidtilt=s * -8, glow=.3, n=12, dens=1.4, both=False)
        f.coat('st' + k, c, shade=sc, hi='#fff0e0', shine=.5, grime=.1)
    f.coat('bone', '#fff4dc', shade='#a888d0', hi='#ffffff', shine=.2, grime=.1, scuff=.1); f.coat('gold', '#ffb02a', shade='#b04a1c', hi='#fff2b0', shine=.5); f.coat('hot', GRN, **HIT)

    @f.over
    def dr(t):
        for i, (x, nm, c, sc) in enumerate(N3): x, ny, z = NP[i]; t.stroke([(x - .075, ny - .098, z), (x - .03, ny - .120, z), (x + .03, ny - .120, z), (x + .075, ny - .095, z)], .013, '#5a2a7a', on='bone%d' % (i + 1), face=(0, 0, 1)); m = t.at('bone%d' % (i + 1)) * (t.P[:, 2] > 0); [t.fill(m * ss(.075, .02, np.hypot(t.P[:, 0] - x - s * .165, t.P[:, 1] - ny + .02)) * .75, c) for s in (-1, 1)]

    def sleep(p, u, but=0):
        for i in range(3):
            if i + 1 != but: p.rot('b%d' % (i + 1), 3 * wave(u, 1, i * .3), 0, 4 * wave(u, 1, i * .3 + .2)); p.squash('b%d' % (i + 1), 1 + .02 * wave(u, 1, i * .3))
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: sleep(p, u))

    def hit_(n):
        def fn(p, t, u):
            sleep(p, 0., n); e = np.exp(-t * 6); b = 'b%d' % n; a = 1 - ramp(t, .30, .6); w = (1 - ramp(t, .42, .6)); i = n - 1; p.rot(b, -20 * e * np.cos(t * 30) * a + 3 * wave(0, 1, i * .3) * (1 - a), 0, 14 * e * np.sin(t * 34) * a + 4 * wave(0, 1, i * .3 + .2) * (1 - a)); p.squash(b, 1 + .20 * e * np.sin(t * 42) * a); [p.rot('lid%s%d' % (q, n), -80 * w * min(1, t / .04 + .25)) for q in 'LR']
        return fn
    for n in (1, 2, 3): f.clip('hit%d' % n, .6, fn=hit_(n), events=dict(ring=.02))
    for i, (x, nm, c, sc) in enumerate(N3): f.point('bone%d' % (i + 1), 'b%d' % (i + 1), NP[i] + (0, 0, .07), model=True)
    return f


def horn_(a, b, r0, r1): return cone(tuple(a), tuple(b), r0, r1)                                                                  # noqa: E302
def box_(c, h, r): return box(tuple(np.asarray(c, float)), tuple(np.asarray(h, float)), r)                                        # noqa: E302


@scene
def gravehand():
    """A hand comes out of the ground, and it is in a good mood."""
    f = T('gravehand', .7, 'hidden up thumbsup wave', light=(-.4, .65, .65), pen=.0046, tris=(700, 4000), outline=.8, open_=.7, show=dict(close=dict(yaw=14, pitch=8, zoom=1.4, at=(0, .42, 0)), more=[dict(clip='thumbsup', t=.6, yaw=10, pitch=6), dict(clip='wave', t=.25, yaw=10, pitch=6), dict(clip='up', t=.3, yaw=10, pitch=6)])); f.bone('mound', 'root', (0, 0, 0)); f.bone('arm', 'root', (0, .02, 0)); f.bone('hand', 'arm', (0, .315, 0)); FI = [(-.066, .485, .205), (.002, .500, .225), (.070, .480, .195)]
    for i, (x, y, L) in enumerate(FI): f.bone('f%d' % i, 'hand', (x, y, 0)); f.bone('g%d' % i, 'f%d' % i, (x * 1.2, y + L * .48, 0))
    TB = V3(-.105, .385, .015); TK = V3(-.185, .455, .030); f.bone('th', 'hand', TB); f.bone('ti', 'th', TK); S_ = Sculpt(res=.0085, zone='felt', bone='hand'); S_.add(ell((0, .415, 0), (.128, .118, .066))).add(cone((0, .33, 0), (0, .12, 0), .066, .070), .04, 'felt', 'arm')
    for i, (x, y, L) in enumerate(FI): S_.add(cone((x, y, 0), (x * 1.2, y + L * .48, 0), .036, .035), .016, 'felt', 'f%d' % i).add(cone((x * 1.2, y + L * .48, 0), (x * 1.35, y + L, 0), .035, .031), .004, 'felt', 'g%d' % i)
    S_.add(cone(TB, TK, .042, .038), .02, 'felt', 'th').add(cone(TK, TK + (-.055, .085, .005), .038, .034), .004, 'felt', 'ti'); f.sculpt('hand', S_, tris=1300, weights=Soft(.028), dens=1.15)
    f.add('cuff', turned([(0, -.30), (.088, -.30), (.092, .16), (.104, .185), (.112, .235), (.098, .262), (.078, .262), (0, .25)], 14, zones=['sleeve'] * 3 + ['cuff'] * 4), 'sleeve', 'arm', contact=.5); f.add('stub', turned([(0, -.60), (.080, -.60), (.088, -.29), (0, -.29)], 10), 'sleeve', 'arm', contact=0)
    r = np.random.default_rng(7); f.add('mound', merge(*[globe((np.sin(a) * d, .012, np.cos(a) * d), (s_, s_ * .72, s_), 8, 5, (0, a * 60, 0)) for a, d, s_ in [(a, .155 + .03 * r.random(), .072 + .030 * r.random()) for a in np.arange(9) / 9 * TAU]], *[globe((np.sin(a) * d, .008, np.cos(a) * d), (s_, s_ * .8, s_), 6, 4) for a, d, s_ in [(a + .3, .265 + .05 * r.random(), .032 + .018 * r.random()) for a in np.arange(8) / 8 * TAU]]), 'soil', 'mound', contact=.6)
    f.coat('felt', '#7fe6c0', shade='#2f7fa8', hi='#e2fff0', dots=.85, solid=.45, shine=.03, glow=.06, **C0); f.coat('sleeve', '#ff7a2a', shade='#8a2a4c', hi='#ffd0a0', **C0); f.coat('cuff', '#ff4a9a', shade='#8a1470', hi='#ffc8e4', **C0); f.coat('soil', '#8a4ab0', shade='#34104c', hi='#d8a0e8', dots=.8, scuff=0)

    @f.under
    def pat(t): y = t.P[:, 1]; t.fill(t.at('sleeve') * t.bands(y, .075, .45), '#5a24b0')

    @f.over
    def dr(t):
        t.stitch([(-.085, .35, .06), (-.03, .372, .07), (.03, .372, .07), (.085, .35, .06)], on='hand', color='#1a5a7a'); t.stroke([(-.07, .440, .07), (-.02, .415, .07), (.05, .428, .07)], .008, '#2f7fa8', on='hand', face=(0, 0, 1)); g = t.at('hand'); [t.fill(g * (t.P[:, 2] < 0) * t.edge(np.hypot(t.P[:, 0] - x * 1.33, (t.P[:, 1] - y - L + .018) * .8) - .019), '#ff8ac8') for x, y, L in FI]; t.fill(g * (t.P[:, 1] < .33) * 0, '#000000')

    def pose(p, curl=0., thumb=0., spread=0., up=1., ry=0., rz=0., md=1., ring=0.):
        """curl 0..1 fist, thumb 0..1 straight up, up = how far it is out of the ground."""
        p.move('arm', 0, -.92 * (1 - up), 0); p.rot('arm', 0, ry, rz); p.size('mound', max(.02, md), max(.02, md), max(.02, md))
        for i, s in enumerate((-1, 0, 1)): c = np.clip(curl + ring * (.5 - i) * .3, 0, 1); p.rot('f%d' % i, 84 * c, 0, -s * 9 * spread); p.rot('g%d' % i, 98 * c, 0, 0)
        p.rot('th', 10 * thumb, 0, -46 * thumb + 10 * spread); p.rot('ti', 0, 0, 14 * thumb)
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: pose(p, .10 + .06 * wave(u, 1), 0, .6, 1, 8 * wave(u, 1), 3 * wave(u, 1, .2), 1, .3 * wave(u, 1))); f.clip('hidden', 1., loop=True, fn=lambda p, t, u: pose(p, 1, up=0, md=.02))
    f.clip('up', .8, fn=lambda p, t, u: pose(p, key(t, (0, 1), (.30, .9), (.42, 0, 'back'), (.62, .25), (.8, .10)), 0, key(t, (0, 0), (.36, 0), (.45, 1.6), (.8, .6)), key(t, (0, 0), (.08, .06), (.16, .06), (.34, 1.06, 'out'), (.46, .98), (.8, 1)), 0, 6 * np.sin(t * 22) * bump(t, .3, .8), key(t, (0, .02), (.08, .55), (.16, .6), (.30, 1.15, 'out'), (.42, 1))), events=dict(shock=.16)) if False else f.clip('up', .8, fn=lambda p, t, u: pose(p, float(key(t, (0, 1.), (.30, .9), (.42, 0., 'back'), (.62, .25), (.8, .10))), 0, float(key(t, (0, 0.), (.36, 0.), (.45, 1.6), (.8, .6))), float(key(t, (0, 0.), (.08, .06), (.16, .06), (.34, 1.06, 'out'), (.46, .98), (.8, 1.))), 0, 6 * np.sin(t * 22) * bump(t, .3, .8), float(key(t, (0, .02), (.08, .55), (.16, .6), (.30, 1.15, 'out'), (.42, 1.)))), events=dict(shock=.16))

    def thumbs(p, t, u): k = ramp(t, .08, .26) * (1 - ramp(t, 1.0, 1.2)); b = bump(t, .30, .44) + .7 * bump(t, .56, .70); pose(p, .10 * (1 - k) + k, k, .6 * (1 - k), 1 - .05 * b, 24 * k, -7 * k + 5 * b, 1 + .1 * b); p.size('ti', 1 + .22 * k + .1 * b)              # noqa: E704
    f.clip('thumbsup', 1.2, fn=thumbs); f.clip('wave', 1.0, loop=True, fn=lambda p, t, u: (pose(p, .06, 0, 1.2, 1, 0, 20 * wave(u, 2), 1, .5 * wave(u, 2)), p.rot('hand', 0, 0, 16 * wave(u, 2, -.1)))); f.point('hand', 'hand', (0, .44, .06), model=True); return f


@scene
def hornhearse():
    """The longest car in town, parked, asleep. Shoot the green horn on the hood and it calls the whole crowd over."""
    f = T('hornhearse', 5.2, 'honk flat', height=2.0, light=(-.4, .72, .56), pen=.0125, tris=(2500, 7000), outline=1.4, open_=.75, show=dict(views=((30, 8), (90, 4), (210, 10), (0, 5)), close=dict(yaw=22, pitch=6, zoom=2.2, at=(0, .9, 2.0)), more=[dict(clip='honk', t=.1, yaw=30, pitch=8), dict(clip='flat', t=.8, yaw=30, pitch=8), dict(yaw=150, pitch=14), dict(yaw=-60, pitch=10, zoom=1.6, at=(0, 1., .6))])); f.bone('car', 'root', (0, .42, 0)); f.bone('hornb', 'car', (0, 1.10, 1.78)); f.bone('jaw', 'car', (0, .60, 2.30))
    # side view (z forward, y up), rounded over its width
    low = Comicpts([(-2.50, .42, 1), (-2.54, .80), (-2.46, 1.06), (-1.6, 1.13), (.0, 1.13), (.98, 1.10), (1.70, 1.06), (2.30, .98), (2.46, .80), (2.46, .52), (2.36, .36, 1), (0, .32), (-2.40, .34, 1)], 4); cab = Comicpts([(-2.40, 1.05, 1), (-2.36, 1.56), (-2.18, 1.86), (-1.60, 1.96), (-.4, 1.985), (.30, 1.93), (.62, 1.72), (1.06, 1.08, 1)], 4)
    side = np.array([[0, 0, 1.], [0, 1., 0], [-1., 0, 0]]).T                                                                      # outline x -> z of the car, thickness -> its width

    def body(P_, w, bev, top=0.): m = plate(P_, w * 2, bev).at(R=np.stack([V3(0, 0, 1), V3(0, 1, 0), V3(-1, 0, 0)], 1)); return m.warp(lambda V: V * np.stack([1 - top * np.clip(V[:, 1] - 1.05, 0, 1), 1 + 0 * V[:, 0], 1 + 0 * V[:, 0]], 1))
    f.add('low', body(low, .86, .10), 'body', 'car', dens=.9); f.add('cab', body(cab, .78, .09, .20), 'body', 'car', dens=.9, contact=.5); f.add('hood', rounded((1.12, .16, 1.24), .075, (4, 0, 0), (0, 1.09, 1.66)), 'body', 'car', contact=.5)
    WN = [[(-2.22, 1.20), (-2.18, 1.56), (-2.05, 1.74), (-1.02, 1.80), (-1.02, 1.20)], [(-.88, 1.20), (-.88, 1.80), (.0, 1.80), (.0, 1.20)], [(.14, 1.20), (.14, 1.80), (.30, 1.78), (.50, 1.62), (.78, 1.20)]]
    f.add('winL', merge(*[plate(q, .04, .015).at(R=np.stack([V3(0, 0, 1), V3(0, 1, 0), V3(-1, 0, 0)], 1)).at((-.780, 0, 0)).warp(lambda V: V + np.stack([.165 * np.clip(V[:, 1] - 1.2, 0, 1), 0 * V[:, 0], 0 * V[:, 0]], 1)) for q in WN]), 'glass', 'car', contact=.5); f.mirror('winL')
    f.add('drapeL', merge(*[sheet(lambda u, v, a=a, b=b, s=s: np.stack([-.812 + .15 * (1.76 - .52 * v - 1.2) + .018 * np.sin(u * 14), 1.76 - .52 * v, a + (b - a) * u * (1 - .55 * np.sin(np.pi * v * .62)) if s > 0 else b - (b - a) * (1 - u) * (1 - .55 * np.sin(np.pi * v * .62))], 1), 6, 3, .02) for a, b, s in ((-2.06, -1.62, 1), (-1.46, -1.06, -1), (-.84, -.48, 1), (-.40, -.04, -1))]), 'drape', 'car', line=.7, contact=.4); f.mirror('drapeL')
    f.add('shield', plate([(-.56, 0), (.56, 0), (.44, .60), (-.44, .60)], .04, .015, deg=(-33.5, 0, 0), at=(0, 1.19, 1.045)), 'glass', 'car', contact=.4); f.add('back', plate([(-.50, 0), (.50, 0), (.44, .50), (-.44, .50)], .05, .015, deg=(4, 0, 0), at=(0, 1.22, -2.42)), 'glass', 'car', contact=.4)
    W = [(s * .80, .36, z) for z in (1.58, -1.58) for s in (-1, 1)]
    for i, w in enumerate(W): b = 'w%d' % i; f.bone(b, 'root', w); s = np.sign(w[0]); f.add('ty%d' % i, turned([(.0, -.13), (.27, -.13), (.35, -.10), (.36, 0), (.35, .10), (.27, .13), (0, .13)], 18, at=w, axis=(s, 0, 0)), 'tyre', b, contact=.4); f.add('cap%d' % i, turned([(0, .12), (.225, .12), (.235, .145), (.16, .17), (.075, .16), (.06, .205), (0, .21)], 16, at=w, axis=(s, 0, 0)), 'chrome', b, contact=.4)
    f.add('fendL', merge(*[pipe([(-.80, .34, z - .52), (-.86, .62, z - .44), (-.88, .84, z), (-.86, .64, z + .44), (-.80, .36, z + .54)], [.06, .11, .13, .11, .06], 8, 12, up=(1, 0, 0), flat=1.3) for z in (1.58, -1.58)]), 'body', 'car', contact=.5); f.mirror('fendL')
    # the face: lamps half shut, a grille that snores
    f.eye('eyeL', (-.60, .86, 2.40), .200, 'car', deg=(0, -8, 0), flat=.62, iris='#ffe27a', pupil=.38, irisr=.62, white='#fff6d0', lid='#3a1a9c', lidopen=22, lidtilt=14, glow=.75, n=14, dens=1.1); f.add('bump', pipe([(-.92, .40, 2.22), (-.80, .42, 2.50), (0, .42, 2.60), (.80, .42, 2.50), (.92, .40, 2.22)], [.06, .085, .09, .085, .06], 9, 16), 'chrome', 'jaw', contact=.5)
    f.add('maw', plate(Comicpts([(-.36, .54, 1), (-.32, .86), (0, .93), (.32, .86), (.36, .54, 1), (0, .50)], 4), .10, .02, at=(0, 0, 2.46)), 'maw', 'car', contact=.3); f.add('grille', teeth([(-.30, .86, 2.52), (-.15, .90, 2.54), (0, .91, 2.545), (.15, .90, 2.54), (.30, .86, 2.52)], 7, .30, (0, -1, 0), .062, seed=2, sharp=False, k=4, jitter=.12, gap=.03, flat=.5, shrink=.1), 'chrome', 'car', line=.8, contact=0); f.add('lipg', pipe([(-.38, .52, 2.50), (-.35, .84, 2.51), (-.18, .945, 2.54), (0, .965, 2.55), (.18, .945, 2.54), (.35, .84, 2.51), (.38, .52, 2.50)], .035, 7, 18, up=(0, 0, 1)), 'chrome', 'car', contact=.4)
    f.add('horn', turned([(0, -.26), (.10, -.24), (.13, -.12), (.10, .02), (.085, .16), (.12, .34), (.20, .48), (.33, .60), (.35, .63), (.32, .635), (.19, .52), (.09, .38), (0, .34)], 18, at=(0, 1.42, 1.72), R=look((0, .10, 1.))), 'hot', 'hornb', contact=0, dens=1.2); f.add('hstem', merge(pipe([(-.10, 1.14, 1.72), (-.05, 1.34, 1.70)], .045, 7, 2, cap='flat'), pipe([(.10, 1.14, 1.72), (.05, 1.34, 1.70)], .045, 7, 2, cap='flat')), 'chrome', 'hornb', contact=.4)
    f.add('rail', merge(*[merge(pipe([(s * .52, 2.06, -2.0), (s * .52, 2.08, -.9), (s * .52, 2.05, .16)], .026, 6, 6), *[pipe([(s * .52, 1.92, z), (s * .52, 2.07, z)], .024, 6, 2, cap='flat') for z in (-1.9, -.9, .1)]) for s in (-1, 1)]), 'chrome', 'car', line=.8, contact=.4)
    f.add('tail', same([globe((s * .62, .86, -2.52), (.10, .16, .07), 10, 6) for s in (-1, 1)]), 'red', 'car', contact=.4)
    f.coat('body', '#4a2ac8', shade='#180c5c', hi='#c0b0ff', shine=.75, grime=.3, scuff=.15); f.coat('glass', '#ffb04a', shade='#c8502a', hi='#fff4c0', shine=.6, glow=.40, ao=.2, light=0, **C0); f.coat('drape', '#ff4a9a', shade='#8a1470', hi='#ffc8e4', **C0); f.coat('chrome', '#b8c4ff', shade='#4a48a8', hi='#ffffff', shine=.9, grime=.1); f.coat('tyre', '#2a1a4c', shade='#100824', hi='#8a7ac8', grime=.3); f.coat('maw', '#24083c', shade='#0e0418', light=0, **C0); f.coat('red', '#ff3a4a', shade='#8a0c3c', hi='#ffc8b0', shine=.6, glow=.35, **C0); f.coat('hot', GRN, **HIT)

    @f.under
    def pat(t):
        x, y, z = t.P.T; b = np.clip(t.at('low'), 0, 1) * (np.abs(x) > .8); d = np.abs(y - .74 - .05 * np.sin(z * 2.4)); t.fill(b * t.edge(d - .030), '#ff8a2a'); t.fill(b * t.edge(np.abs(y - .62 - .05 * np.sin(z * 2.4)) - .012), '#ff4a9a')
        for i, w in enumerate(W): q = t.P - w; r_ = np.hypot(q[:, 1], q[:, 2]); m = t.at('ty%d' % i); t.fill(m * t.edge(np.abs(r_ - .285) - .022) * (np.abs(q[:, 0]) > .08), '#fff2e2')
        h = t.at('horn'); v = (t.P - V3(0, 1.42, 1.72)) @ look((0, .10, 1.)); t.fill(h * t.edge(np.abs(v[:, 1] - .22) - .018), '#3a9a10'); t.fill(h * t.edge(np.hypot(v[:, 0], v[:, 2]) - .13) * (v[:, 1] > .32), '#2a7a10')

    @f.over
    def dr(t): [t.stroke([(s * .872, .50, z0), (s * .872, 1.02, z0)], .012, '#120838', on='low') for s in (-1, 1) for z0 in (.95, .05)]
    f.clip('idle', 2.8, loop=True, fn=lambda p, t, u: (p.size('car', 1 + .006 * wave(u, 1), 1 + .014 * wave(u, 1), 1), [p.rot('lid' + q, 14 + 8 * wave(u, 1)) for q in 'LR'], p.rot('jaw', 2 * wave(u, 1))))

    def honk(p, t, u): k = abs(wave(u, 1.)); p.size('hornb', 1 + .20 * k, 1 + .20 * k, 1 + .30 * k); p.rot('hornb', -7 * k, 0, 3 * np.sin(TAU * u * 6)); p.move('car', 0, .05 * k, 0); p.rot('car', -2.2 * k, 0, 1.2 * np.sin(TAU * u * 4)); [p.rot('lid' + q, -24) for q in 'LR']; p.move('jaw', 0, -.05 * k, .02 * k)          # noqa: E704
    f.clip('honk', .6, loop=True, fn=honk)

    def flat(p, t, u):                                                                                                            # the horn dies of it: droops like a flower, all four tires let go
        k = float(key(t, (0, 0.), (.10, -.3, 'out'), (.42, 1., 'in'), (.52, .9), (.8, 1.))); p.rot('hornb', 88 * k, 0, 14 * k); p.move('hornb', 0, 0, .05 * k); p.size('hornb', 1 - .12 * max(0, k), 1 - .20 * max(0, k), 1); p.move('car', 0, -.15 * max(0, k), 0); p.rot('car', 1.5 * k, 0, 2.4 * k); [p.rot('lid' + q, 24 * max(0, k) - 30 * bump(t, .02, .3)) for q in 'LR']; p.rot('jaw', 6 * k)
        for i in range(4): p.size('w%d' % i, 1, 1 - .20 * max(0, k), 1 + .10 * max(0, k)); p.move('w%d' % i, 0, -.07 * max(0, k), 0)
    f.clip('flat', .8, fn=flat, events=dict(land=.42)); f.point('horn', 'hornb', (0, 1.46, 2.30), model=True); return f


@scene
def piano():
    """A grand piano on a rope over the street. The green knot is what holds it; it knows, look at its face."""
    f = T('piano', 2.2, 'fall smash', height=2.4, light=(-.4, .65, .65), pen=.0100, tris=(1500, 7000), outline=1.3, open_=.7, show=dict(views=((0, -6), (35, -14), (90, 0), (200, 6)), close=dict(yaw=14, pitch=-6, zoom=1.5, at=(0, -.1, .2)), more=[dict(clip='fall', t=.5, yaw=25, pitch=-10), dict(clip='smash', t=.12, yaw=25, pitch=8), dict(clip='smash', t=1.1, yaw=25, pitch=8)])); f.bone('all', 'root', (0, 1.55, 0)); f.bone('body', 'all', (0, .10, 0)); f.bone('glid', 'body', (.98, .26, -.2)); f.bone('keys', 'body', (0, -.05, .72)); f.bone('knot', 'all', (0, .92, 0)); f.bone('string', 'root', (0, 1.55, 0))
    # the grand seen from above: x wide, z deep; keys in front
    O = Comicpts([(-1.02, .62, 1), (-1.04, -.40), (-.86, -.96), (-.46, -1.12), (-.14, -.88), (.14, -.40), (.62, -.10), (.98, .10), (1.02, .62, 1)], 5); flat_ = np.stack([V3(1, 0, 0), V3(0, 0, 1), V3(0, -1, 0)], 1)
    f.add('case', plate(O, .40, .05).at(R=flat_).at((0, .02, 0)), 'lack', 'body', dens=.9); f.add('glid', plate([(x * 1.02, z * 1.02) for x, z in O], .06, .02).at(R=flat_).at((0, .255, 0)), 'lack2', 'glid', contact=.4)
    f.add('desk', merge(rounded((2.04, .11, .36), .035, at=(0, -.125, .78)), *[rounded((.13, .30, .40), .05, at=(s * .96, .0, .76)) for s in (-1, 1)]), 'lack', 'body', contact=.5); f.add('ivory', teeth([(-.84, -.030, .70), (0, -.030, .70), (.84, -.030, .70)], 13, .27, (0, -.12, 1), .062, seed=1, sharp=False, k=4, jitter=.10, gap=.02, flat=.55, shrink=.06), 'ivory', 'keys', line=.8, contact=0); f.add('ebony', teeth([(-.775, .015, .68), (0, .015, .68), (.775, .015, .68)], 12, .16, (0, -.06, 1), .032, seed=3, sharp=False, k=4, jitter=.05, gap=.02, flat=.9, shrink=.1, skip=(2, 6, 9)), 'ebony', 'keys', line=.6, contact=0)
    LG = [(-.84, .42), (.84, .42), (-.52, -.80)]
    for i, (x, z) in enumerate(LG): b = 'leg%d' % i; f.bone(b, 'body', (x, -.16, z)); f.add(b, turned([(0, -.80), (.055, -.80), (.075, -.76), (.050, -.70), (.075, -.50), (.110, -.30), (.095, -.20), (.12, -.15), (0, -.15)], 10, at=(x, 0, z)), 'lack2', b, contact=.4); f.add(b + 's', merge(globe((x, -.83, z + .03), (.085, .055, .13), 9, 6)), 'shoe', b, contact=.4)
    f.eye('eyeL', (-.34, .12, .585), .155, 'body', deg=(4, -4, 0), flat=.62, iris='#12b8c4', pupil=.34, irisr=.55, white='#fff8e4', lid='#6a1a9c', lidopen=34, lidtilt=-20, glow=.35, n=13, dens=1.2); f.add('browL', pipe([(-.56, .27, .56), (-.36, .36, .60), (-.16, .37, .60)], [.018, .036, .022], 6, 6), 'ebony', 'body', line=.7, contact=.3); f.mirror('browL')
    # ropes and the knot
    R_ = [pipe([(x, -.20, z), (x * 1.03, .28, z * 1.03), (x * .62, .60, z * .60), (0, .92, 0)], [.030, .030, .028, .030], 6, 9) for x, z in ((-.86, .50), (.86, .50), (-.60, -.72), (.40, -.24))]; f.add('ropes', merge(*R_), 'rope', 'all', line=.8, contact=.3); f.add('string', pipe([(0, .98, 0), (0, 1.30, 0), (0, 1.62, 0)], .040, 7, 4, cap='flat'), 'rope', 'string', line=.8, contact=0)
    f.add('knot', merge(ring((0, .93, 0), .085, .062, 12, 7, (68, 0, 20)), ring((0, .99, .0), .075, .058, 12, 7, (100, 40, 0)), globe((0, .96, 0), (.12, .12, .12), 10, 7), pipe([(.06, .93, .08), (.18, .80, .12), (.17, .66, .10)], [.036, .036, .050], 6, 5)), 'hot', 'knot', line=.9, contact=0, dens=1.3)
    f.coat('lack', '#a42ae0', shade='#380c6c', hi='#ecc0ff', shine=.8, grime=.1, scuff=.1); f.coat('lack2', '#ff5a8a', shade='#8a1460', hi='#ffd0d8', shine=.7, grime=.1); f.coat('ivory', '#fff8e8', shade='#b8a0d8', hi='#ffffff', shine=.4, glow=.15, ao=.1, **C0); f.coat('ebony', '#24104c', shade='#0c0424', hi='#8a7ae0', shine=.6, **C0); f.coat('shoe', '#12b8c4', shade='#0a3a88', hi='#c8fff8', shine=.6, **C0); f.coat('rope', '#ffb86a', shade='#a0502a', hi='#fff0c8', **C0); f.coat('hot', GRN, **HIT)

    @f.under
    def pat(t):
        x, y, z = t.P.T; r_ = np.clip(t.at('ropes') + t.at('string'), 0, 1); t.fill(r_ * t.bands(y + x * .7 + z * .7, .07, .22), '#c8703a'); k = t.at('knot'); t.fill(k * t.bands(y + x * .8, .055, .18), '#3a9a10'); c = np.clip(t.at('case'), 0, 1); t.fill(c * t.edge(np.abs(y + .115) - .014), '#ffb02a')

    @f.over
    def dr(t): t.stroke([(-.14, -.045, .625), (-.05, -.005, .625), (.05, -.005, .625), (.14, -.045, .625)], .022, '#24104c', on='case', face=(0, 0, 1))
    f.clip('idle', 3.2, loop=True, fn=lambda p, t, u: (p.rot('string', 0, 0, 0), p.rot('all', 2 * wave(u, 1, .25), 5 * wave(u, 1), 5 * wave(u, 1)), [p.rot('leg%d' % i, 12 * wave(u, 2, i * .3), 0, 6 * wave(u, 1, i * .2)) for i in range(3)], [p.rot('eye' + q, 14 * bump(u, .1, .5), 12 * wave(u, 1), 0) for q in 'LR'], [p.rot('lid' + q, 50 * bump(u, .55, .61)) for q in 'LR']))

    def fall(p, t, u): k = ramp(t, 0, .2); p.size('knot', max(.01, 1 + .5 * bump(t, 0, .08) - k)); p.size('string', max(.01, 1 - ramp(t, .04, .14))); p.rot('all', -9 * k, 10 * np.sin(t * 7) * k, 7 * np.sin(t * 16) * k); [p.rot('leg%d' % i, 40 * np.sin(t * 34 + i * 2) * k, 0, (-30, 30, 0)[i] * k) for i in range(3)]; p.rot('glid', 0, 0, -26 * k + 6 * np.sin(t * 30) * k); [p.rot('lid' + q, -30 * k) for q in 'LR']; p.rot('keys', 6 * np.sin(t * 40) * k)                                 # noqa: E704
    f.clip('fall', .8, fn=fall)

    def smash(p, t, u):                                                                                                           # legs fly out flat, lid claps, and it plays one chord
        a = 1 - ramp(t, 0, .06); e = np.exp(-t * 4.5) * np.sin(t * 26); k = ramp(t, .0, .10); p.size('knot', .01); p.size('string', .01); p.move('all', 0, -.62 * k + .26 * bump(t, .10, .42), 0); p.rot('all', -9 * a + 5 * e, 0, 7 * a * .5 + 8 * k + 6 * e); p.squash('body', 1 - .24 * bump(t, .02, .22) + .10 * e); [p.rot('leg%d' % i, (30, 30, -60)[i] * k, 0, (-82, 82, -30)[i] * k) for i in range(3)]; p.rot('glid', 0, 0, -26 * a - 64 * bump(t, .05, .50) - 14 * k + 10 * e); p.rot('keys', -16 * bump(t, .04, .30) + 10 * k); p.move('keys', 0, .0, .10 * k)
        [p.rot('lid' + q, -30 * a + (54, 20)[q == 'R'] * ramp(t, .3, .6)) for q in 'LR']; [p.rot('eye' + q, 0, 0, 0) for q in 'LR']
    f.clip('smash', 1.2, fn=smash, events=dict(shock=.05)); f.point('rope', 'knot', (0, .96, .10), model=True); return f


@scene
def doug():
    """DOUG, the grave digger: dug this town himself, ask anyone. Eighty, thin as his shovel, the only one here with a pulse."""
    import _f7 as Q7; import _f7worm as W7
    f = Prop('doug', 'DOUG', kind='scene', floor=F7, size=1.8, height=1.85, need='dig wave talk', light=(-.35, .6, .72), pen=.0066, tex=1024, tris=(2000, 6500), outline=1., fps=24, open_=.85, show=dict(views=((0, 4), (35, 8), (90, 4), (180, 6)), close=dict(yaw=16, pitch=3, zoom=2.7, at=(0, 1.52, 0)), more=[dict(clip='dig', t=.02, yaw=40, pitch=6), dict(clip='dig', t=.5, yaw=40, pitch=6), dict(clip='dig', t=.68, yaw=40, pitch=6), dict(clip='wave', t=.5, yaw=20, pitch=4), dict(clip='talk', t=.3, yaw=20, pitch=4)]))
    B = Q7.Biped(f, (0, .84, 0), (0, 1.12, 0), (0, 1.40, .01), (0, 1.47, .06), (-.185, 1.315, 0), (-.255, 1.055, -.02), (-.285, .815, .05), (-.090, .82, 0), (-.105, .47, .025), (-.115, .100, -.01)); Y1 = V3(0, 1., 0); M_ = V3(-1, 1, 1)
    f.bone('hat', 'head', (0, 1.64, -.01)); f.bone('mous', 'head', (0, 1.495, .13)); f.bone('lamp', 'hips', (-.175, .80, .10)); SH = V3(.62, 0, .10); f.bone('shovel', 'root', SH); f.bone('clod', 'shovel', SH + (0, .17, .05)); EY = V3(-.050, 1.572, .105)
    for q, s in (('L', 1), ('R', -1)): f.bone('eye' + q, 'head', EY * (s, 1, 1)); f.bone('lid' + q, 'head', EY * (s, 1, 1))
    S_ = Sculpt(res=.0100, zone='shirt', bone='chest'); S_.add(ell((0, 1.22, 0), (.165, .185, .115))).add(cone((-.17, 1.315, 0), (.17, 1.315, 0), .072, .072), .06).add(cone((0, 1.32, .0), (0, 1.44, .02), .058, .050), .04, 'skin', 'head').add(ell((0, .92, .015), (.155, .170, .125)), .07, 'over', 'hips').add(ell((0, 1.10, .055), (.115, .175, .085)), .015, 'over', 'chest').add(torus((0, 1.375, .015), .070, .034, (8, 0, 0)), .012, 'scarf', 'chest'); f.sculpt('body', S_, tris=720, weights=Soft(.09))
    S_ = Sculpt(res=.0095, zone='over', bone='thighL'); A = B.an; S_.add(cone(tuple(B.hi), tuple(B.kn), .083, .064)).add(cone(tuple(B.kn), tuple(A + (0, .07, 0)), .062, .068), .015, 'over', 'shinL').add(cone(tuple(A + (0, .10, 0)), tuple(A + (0, -.02, 0)), .066, .060), .006, 'boot', 'footL').add(ell(tuple(A + (-.005, -.045, .070)), (.070, .058, .135)), .025, 'boot', 'footL').cut(plane((0, 1, 0), .003), 0); f.sculpt('legL', S_, tris=330, weights=Soft(.05)); f.mirror('legL')
    S_ = Sculpt(res=.0090, zone='shirt', bone='armL'); d = (B.ha - B.el) / np.linalg.norm(B.ha - B.el); S_.add(cone(tuple(B.sh), tuple(B.el), .062, .048)).add(cone(tuple(B.el), tuple(B.ha - d * .06), .048, .050), .012, 'shirt', 'foreL').add(ell(tuple(B.ha + d * .035), (.044, .062, .052)), .012, 'glove', 'handL'); [S_.add(cone(tuple(B.ha + d * .07 + (0, 0, z)), tuple(B.ha + d * .125 + (.014, 0, z * 1.1)), .020, .017), .008, 'glove', 'handL') for z in (-.034, 0, .034)]; S_.add(cone(tuple(B.ha + d * .02 + (.012, 0, .035)), tuple(B.ha + d * .06 + (.03, 0, .080)), .020, .016), .008, 'glove', 'handL'); f.sculpt('armL', S_, tris=330, weights=Chain(['armL', 'foreL', 'handL'], tuple(B.ha + d * .2), .35), contact=.4); f.mirror('armL')
    S_ = Sculpt(res=.0080, zone='skin', bone='head'); S_.add(ell((0, 1.555, 0), (.108, .130, .112))).add(ell((0, 1.470, .030), (.076, .062, .080)), .04, 'skin', 'jaw').pair(ell((-.118, 1.545, -.01), (.026, .048, .030), (0, 0, 10)), .012).add(ell((0, 1.535, .148), (.036, .034, .046)), .012, 'nose').pair(ell((-.058, 1.520, .085), (.036, .030, .036)), .02, 'nose'); f.sculpt('skull', S_, tris=560, weights=Soft(.012), dens=1.2)
    for q, s in (('L', 1), ('R', -1)): Q7.zeye(f, 'ball' + q, EY * (s, 1, 1), .032, 'eye' + q, (-2, s * -10, 0), .74, '#3a8ae0', .46, .58, lid='skinl', lidopen=(26, 18)[q == 'R'], lidbone='lid' + q, tilt=s * 10, n=11, glow=.3, dens=1.5)
    f.add('mousL', horn((-.004, 1.500, .148), (-.150, 1.430, .085), .034, (-.03, .022, .03), 8, 6, power=.55), 'hair', 'mous', line=.7, contact=.4); f.mirror('mousL'); f.add('browL', pipe([(-.098, 1.600, .095), (-.058, 1.634, .122), (-.018, 1.640, .124)], [.008, .018, .012], 6, 5), 'hair', 'head', line=.6, contact=.3); f.mirror('browL'); f.add('tuftL', merge(*[horn((-.100, 1.585 - i * .035, -.03), (-.155 - .01 * i, 1.590 - i * .055, -.05), .022, n=5, rows=3) for i in range(3)]), 'hair', 'head', line=.6, contact=.3); f.mirror('tuftL')
    f.add('hat', turned([(0, 1.632), (.10, 1.632), (.225, 1.618), (.238, 1.630), (.228, 1.642), (.120, 1.655), (.112, 1.70), (.108, 1.78), (.085, 1.830), (.03, 1.845), (0, 1.835)], 18, zones=['hatz', 'hatz', 'hatz', 'hatz', 'hatz', 'band', 'hatz', 'hatz', 'hatz', 'hatz']).at((0, -1.64, 0)).warp(lambda V: V + np.stack([0 * V[:, 0], .10 * np.maximum(0, np.abs(V[:, 0]) - .12) * (V[:, 1] < .02) - .10 * np.maximum(0, np.abs(V[:, 2]) - .14) * (V[:, 1] < .02), 0 * V[:, 0]], 1)).at((0, 1.645, -.012), (-7, 0, 4)), 'hatz', 'hat', contact=.5)
    f.add('straps', merge(*[pipe([(s * .070, 1.240, .128), (s * .098, 1.345, .070), (s * .092, 1.350, -.055), (s * .05, 1.15, -.122)], [.016, .018, .018, .016], 6, 10, flat=2.) for s in (-1, 1)]), 'over', 'chest', line=.7, contact=.4); f.add('butt', same([globe((s * .070, 1.235, .142), (.017, .017, .009), 7, 4) for s in (-1, 1)]), 'gold', 'chest', line=.5, contact=.3)
    LP = V3(-.200, .66, .13); f.add('lampg', turned([(0, -.075), (.040, -.075), (.050, -.02), (.044, .035), (.028, .055), (0, .055)], 10, at=LP), 'light', 'lamp', line=.6, contact=0); f.add('lampf', merge(turned([(0, -.105), (.058, -.105), (.058, -.075), (.040, -.072), (0, -.072)], 10, at=LP), turned([(0, .045), (.052, .045), (.036, .080), (0, .085)], 10, at=LP), ring(LP + (0, .115, 0), .034, .008, 10, 5, (90, 0, 0)), *[pipe([LP + (np.cos(a) * .054, -.08, np.sin(a) * .054), LP + (np.cos(a) * .050, .05, np.sin(a) * .050)], .008, 5, 2, cap='flat') for a in (.8, 2.4, 3.9, 5.5)]), 'steel', 'lamp', line=.6, contact=.3)
    f.add('blade', sheet(lambda u, v: (lambda y, w: np.stack([(2 * u - 1) * w, y, 1.6 * ((2 * u - 1) * w) ** 2 + .4 * np.clip(.16 - y, 0, 1) ** 1.5 - .02], 1) + SH)(.32 * v, np.interp(.32 * v, [0, .03, .08, .16, .24, .32], [.012, .055, .095, .118, .118, .108])), 7, 5, .015), 'steel', 'shovel', contact=.4); f.add('shaft', pipe([SH + (0, .28, 0), SH + (0, .8, 0), SH + (0, 1.24, 0)], [.024, .019, .019], 8, 4, cap='flat'), 'wood', 'shovel', contact=.4); f.add('tee', pipe([SH + (-.075, 1.25, 0), SH + (.075, 1.25, 0)], .020, 7, 2), 'wood', 'shovel', contact=.4)
    r_ = np.random.default_rng(3); f.add('clod', merge(*[globe(SH + (x, .15 + y, .055 + z), .050 + .025 * r_.random(), 7, 5) for x, y, z in ((-.045, 0, 0), (.045, .01, 0), (0, .06, .0), (0, .02, .045))]), 'soil', 'clod', line=.8, contact=0)
    f.coat('skin', '#ffb890', shade='#d0607a', hi='#fff0d8', dots=.5, ao=.35, light=.2, **C0); f.coat('skinl', '#f0a080', shade='#a04a7a', **C0); f.coat('nose', '#ff7a7a', shade='#b02a6a', hi='#ffe0d0', shine=.3, **C0); f.coat('hair', '#fffaf0', shade='#9a90dc', hi='#ffffff', **C0); f.coat('shirt', '#fff0dc', shade='#a88ad0', hi='#ffffff', **C0); f.coat('over', '#2f6af0', shade='#141c80', hi='#a8d0ff', dots=.85, solid=.4, grime=.4, scuff=.1); f.coat('boot', '#7a3ac0', shade='#280c58', hi='#d0a8ff', shine=.3, grime=.4); f.coat('glove', '#ff9a4a', shade='#a83a4a', hi='#ffe4b0', **C0); f.coat('scarf', '#ff4a7a', shade='#8a1450', hi='#ffc8d8', **C0); f.coat('hatz', '#12a8a0', shade='#0a3a6c', hi='#a8ffe8', **C0); f.coat('band', '#ff8a2a', shade='#a83a4a', **C0)
    f.coat('gold', '#ffb02a', shade='#b04a1c', shine=.5, **C0); f.coat('steel', '#9a8cf4', shade='#33207a', hi='#e4dcff', shine=.5, **C0); f.coat('light', '#ffd86a', shade='#ff8a2a', hi='#fffbe0', glow=.95, ao=0, light=0, **C0); f.coat('wood', '#ff7a2a', shade='#8a2a3c', hi='#ffd0a0', **C0); f.coat('soil', '#8a4ab0', shade='#34104c', hi='#d8a0e8', scuff=0)

    @f.under
    def pat(t):
        x, y, z = t.P.T; m = t.at('shirt'); a = np.clip(m - t.at('armL'), 0, 1); t.fill(a * t.bands(y, .050, .42), '#ff5a6a'); q = (t.P - B.sh) @ (B.el - B.sh) / np.linalg.norm(B.el - B.sh); t.fill(m * t.at('armL') * t.bands(q, .050, .42), '#ff5a6a'); s_ = t.at('scarf'); t.fill(s_ * t.edge(np.hypot(np.mod(np.arctan2(x, z) * .09, .036) - .018, y - 1.375) - .007), '#fff0dc')

    @f.over
    def dr(t): Q7.patch(t, 'legL', B.kn + (0, .02, .062), (0, 0, 1), .10, '#ff8a2a', deg=9); t.stroke([(-.05, 1.02, .16), (0, .99, .165), (.05, 1.02, .16)], .0065, '#141c80', on='body', face=(0, 0, 1)); [t.stroke([(s * .095, 1.590, .09), (s * .108, 1.575, .075)], .004, '#b0487a', on='skull') for s in (-1, 1)]; t.stroke([(-.026, 1.452, .13), (0, 1.446, .135), (.026, 1.452, .13)], .007, '#5a1040', on='skull', face=(0, 0, 1))
    SW = [('lamp', 2.4, .22, .7), ('hat', 3.8, .30, .25)]; F0 = V3(-.120, .100, 0.)

    def hold(p, q, tip, ax, a=.62, b=1.10, clod=0., hands='lr'):
        """The pose q, the shovel standing with its tip at `tip` and its shaft along ax, his hands on it a and b meters up."""
        ax = V3(*ax) / np.linalg.norm(ax); tip = V3(*tip); q = dict(q)
        if 'l' in hands: q['l'] = tip + ax * a
        if 'r' in hands: q['r'] = tip + ax * b
        B.put(p, q); W_ = p.world(); Q7.put(p, 'shovel', p.where('root', tip), W_[0][0] @ W7.turn(Y1, ax)); p.size('clod', max(.01, clod)); return p

    def blink(q, u, a=.55): k = bump(u, a, a + .07); q['lid'] = tuple(np.asarray(q['lid'], float) + 50 * k); return q
    D0 = B(hip=(0, -.05, 0), cr=(8, 0, 0), dr=(4, 0, 0), a=F0 + (-.03, 0, .10), b=(F0 + (-.02, 0, -.06)) * M_, ya=-14, yb=20, pl=(-1, -.7, -.3), pr=(1, -.6, -.3), lid=(4, 8)); LEAN = B(D0, hip=(.045, -.035, .02), hr=(0, 0, -5), cr=(13, -6, 5), dr=(-2, -8, 4)); LT = (.14, .0, .34); LA = (-.05, 1, -.06)

    def lean(u): s = wave(u, 1); return B(LEAN, hip=(.045 + .008 * s, -.035 - .008 * wave(u, 1, .25), .02), cr=(13 + 1.8 * wave(u, 1, .25), -6, 5), dr=(-2 + 3 * wave(u, 1, .1), -8 + 10 * bump(u, .1, .5), 4 + 2 * s))
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: (hold(p, blink(lean(u), u), LT, LA, 1.10, 1.24), p.rot('mous', 0, 0, 5 * wave(u, 2)), p.move('mous', 0, .006 * wave(u, 2, .3), 0)), follow=SW)
    IN = B(D0, hip=(0, -.12, -.05), hr=(10, 0, 0), cr=(26, -8, 0), dr=(8, 0, 0), a=F0 + (-.02, 0, .22), b=(F0 + (0, 0, -.16)) * M_, tb=10); UP = B(D0, hip=(0, -.03, -.04), hr=(0, 6, 0), cr=(2, 14, -4), dr=(0, 10, 0), a=F0 + (-.02, 0, .20), b=(F0 + (0, 0, -.14)) * M_); TH = B(D0, hip=(-.03, -.02, -.02), hr=(0, -14, 2), cr=(0, -34, 6), dr=(0, -22, 0), a=F0 + (-.02, 0, .20), b=(F0 + (0, 0, -.14)) * M_, tb=8)

    def dig(p, t, u):                                                                                                             # stab on one, throw on two
        ks = [(0., IN, (.03, .0, .62), (.02, .80, -.40)), (.16, B(IN, hip=(0, -.16, -.03), cr=(32, -8, 0)), (.03, -.10, .64), (.02, .74, -.52)), (.40, UP, (-.20, .50, .74), (.50, .52, -.62)), (.56, UP, (-.26, .66, .72), (.56, .44, -.62)), (.70, TH, (-.86, 1.10, .42), (.97, -.12, -.14)), (.80, TH, (-.88, 1.08, .36), (.97, -.10, -.10)), (1., IN, (.03, .0, .62), (.02, .80, -.40))]; q = B.seq(t, *[(k[0], k[1]) for k in ks]); hold(p, blink(q, u, .84), key(t, *[(k[0], V3(*k[2])) for k in ks]), key(t, *[(k[0], V3(*k[3])) for k in ks]), .62, 1.10, 1.25 * ramp(t, .14, .30) * (1 - ramp(t, .92, .97)))
        if t > .66: k = min(1, (t - .66) / .28); p.move('clod', .0, .30 * k * 3.4, .9 * k - 1.1 * k * k); p.size('clod', max(.01, 1.25 * (1 - ramp(t, .84, .94))))
    f.clip('dig', 1.0, loop=True, fn=dig, events=[(.05, 'stab'), (.68, 'throw')], follow=SW)

    def wav(p, t, u):
        k = ramp(t, .08, .32) * (1 - ramp(t, .92, 1.2)); q0 = lean(0.); q1 = B(LEAN, l=V3(-.44 + .10 * np.sin(TAU * t * 2.5), 1.60, .12), pl=(-1, -.7, .1), wl=(0, 0, 0), cr=(3, 4, 0), dr=(-6, 6, -4), lid=(-4, 0)); h = V3(*LT) + V3(*LA) / np.linalg.norm(LA) * 1.10; q0['l'] = h; q = B.mix(q0, q1, k); hold(p, q, LT, LA, 1.10, 1.20, hands='r'); p.rot('handL', 0, 0, 22 * k * np.sin(TAU * t * 2.5 - .5)); p.move('mous', 0, .010 * k, 0)
    f.clip('wave', 1.2, fn=wav, follow=SW)

    def talk(p, t, u):
        j = abs(np.sin(TAU * u * 1.5)) * .7 + .3 * abs(np.sin(TAU * u * 2 + .5)) * bump(u, .02, .98); q = lean(0.); q['dr'] = (2 + 6 * wave(u, 1), -8 + 5 * wave(u, 1, .2), 4 + 4 * wave(u, 2)); q['jaw'] = 13 * j; hold(p, blink(q, u, .70), LT, LA, 1.10, 1.24); p.move('mous', 0, .014 * j, .004 * j); p.rot('mous', -6 * j, 0, 4 * wave(u, 2))
    f.clip('talk', 1.0, loop=True, fn=talk, follow=SW); f.point('head', 'head', (0, 1.56, .05), model=True); f.point('mouth', 'jaw', (0, 1.45, .14), model=True); f.point('lamp', 'lamp', LP, model=True); return f


@scene
def wormtail():
    """The other end of the earworm, and it ends in a headphone plug. Two yellow handles on each side, hand over hand."""
    import _f7worm as W7
    f = T('wormtail', 5.5, 'stuck pull out', height=1.7, light=(-.4, .72, .56), pen=.0125, tris=(1500, 7000), outline=1.4, open_=.8, fps=24, show=dict(views=((30, 14), (90, 6), (0, 4), (200, 14)), close=dict(yaw=24, pitch=10, zoom=2.2, at=(0, 0, 3.6)), more=[dict(clip='stuck', t=.4, yaw=40, pitch=14), dict(clip='pull', t=.5, yaw=40, pitch=14), dict(clip='out', t=.6, yaw=40, pitch=10), dict(clip='out', t=1.1, yaw=40, pitch=10)]))
    P0 = [(0, 0, -1.6), (0, 0, -.8), (0, 0, 0), (0, 0, 1.4), (0, 0, 2.8), (0, 0, 4.2), (0, 0, 5.0)]; K = 12; L_ = 6.6; CH = W7.Chain7(f, ['n%d' % i for i in range(K)], P0, np.linspace(.3, L_ - .15, K)); R_ = lambda x: float(np.interp(x, [0, 1.6, 3.4, 5.2, 6.4, 6.7], [.66, .64, .54, .38, .22, .15]))                             # noqa: E731
    pos = [0.]                                                                                                                    # rings get shorter toward the tip
    while pos[-1] < L_ - .12: pos.append(pos[-1] + .82 * R_(pos[-1]))
    pos = np.array(pos) * L_ / pos[-1]; WT = CH.weights(); RG = []
    for i, (a, b) in enumerate(zip(pos[:-1], pos[1:])):
        e = (b - a) * .06; xs = np.linspace(a - e, b + e, 5); f.add('r%d' % i, pipe([CH.C.at(x) for x in xs], [k * R_(x) for k, x in zip((.80, .965, 1., .965, .80), xs)], 16, 5, up=(0, 1, 0), cap='flat', smooth=False), ('plumz', 'pinkz')[i % 2], WT, contact=.5); RG.append(('r%d' % i, a, b))
    LG = W7.legs(f, CH, [2.35, 3.15], .60, 1.0, 1.0, down=1.); Z0 = -1.6
    # the plug at the very end, white and teal; the handles
    f.add('jack', turned([(0, -.10), (.190, -.10), (.215, -.02), (.215, .16), (.150, .22), (.075, .24), (.075, .40), (.090, .41), (.090, .43), (.075, .44), (.075, .55), (.095, .60), (.055, .70), (0, .72)], 14, zones=['teal'] * 4 + ['steel'] * 9, at=(0, 0, 5.0), axis=(0, 0, 1)), 'steel', 'n%d' % (K - 1), contact=.4)
    GX = [(3.42, 1), (4.10, -1)]
    for k, (z, _) in enumerate(GX): r = R_(z - Z0); c = V3(0, 0, z); b = 'n%d' % int(np.argmin(np.abs(CH.d - (z - Z0)))); f.add('grip%d' % k, merge(ring(c, r + .010, .050, 22, 7, (90, 0, 0)), *[pipe([c + (s * (r + .0), .13, 0), c + (s * (r + .17), .12, 0), c + (s * (r + .19), 0, 0), c + (s * (r + .17), -.12, 0), c + (s * (r + .0), -.13, 0)], [.040, .046, .050, .046, .040], 8, 13) for s in (-1, 1)]), 'grab', b, line=.8, contact=0, dens=1.1)
    W7.coats(f); f.coat('grab', YEL, **GRAB); f.coat('teal', '#12b8c4', shade='#0a3a88', hi='#c8fff8', shine=.6, **C0); f.coat('steel', '#e8e4ff', shade='#5a50b0', hi='#ffffff', shine=.8, **C0)

    @f.under
    def pat(t):
        x, y, z = t.P.T; W7.socks(t, LG, 1.)
        for i, (n, a, b) in enumerate(RG): t.fill(t.at(n) * t.edge((np.hypot(x / (.62 * R_((a + b) / 2)), (z - Z0 - (a + b) / 2) / (.42 * (b - a))) - 1) * .2) * (y > 0), W7.PEACH if i % 2 else '#c880ff')
        for z0 in (5.41, 5.49): t.fill(t.at('jack') * t.edge(np.abs(z - z0) - .016), '#2a1a5c')

    @f.over
    def dr(t):
        import _f7 as Q7
        for i, s, c in ((4, 1, '#ff8a1e'), (7, -1, '#12b8c4')): n, a, b = RG[i]; r = R_((a + b) / 2); Q7.patch(t, n, (s * r * .7, r * .7, (a + b) / 2 + Z0), (s, 1, 0), .30, c, deg=12 * s, seed=i)
    LEG = [q[0] for q in LG]

    def lay(p, pts, t, step=1., out=0.):
        CH.pose(p, pts); [p.rot(n, 26 * step * np.sin(TAU * (t * 1.0 + i * .27)), 0, 12 * step * np.cos(TAU * (t + i * .27))) for i, n in enumerate(LEG)]; return p

    def line(bx=0., by=0., dz=0., ph=0., amp=0.):
        """Straight out of the hole, waving more and more toward the tip; dz = pulled out by so much."""
        z = np.array([-1.6, -.8, 0, 1.4, 2.8, 4.2, 5.0]); k = np.clip(z / 5., 0, 1); return np.stack([bx * k ** 1.5 + amp * k * np.sin(TAU * (ph - k * .8)), by * k ** 1.5 + .5 * amp * k * np.cos(TAU * (ph - k * .8)), z + dz], 1)
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: lay(p, line(.10 * wave(u, 1), -.10 + .06 * wave(u, 2), 0, u, .10), t))
    f.clip('stuck', 1.0, loop=True, fn=lambda p, t, u: lay(p, line(0, -.03, .10 * wave(u, 2), u, .17), t * 2, 1.4))

    def pull(p, t, u): dz = float(key(t, (0, 0.), (.12, -.05), (.55, .62, 'out'), (.60, .62), (.74, -.10, 'in'), (.86, .05), (1., 0.))); tr = .03 * tremble7(t, .3, .6); lay(p, line(tr, .04 * bump(t, .1, .6) - .03, dz, t, .17 * (1 - bump(t, .04, .72) * .85)), t * 3, 1.8); s = bump(t, .12, .66); p.size('n%d' % (K - 1), 1 - .06 * s, 1 - .06 * s, 1 + .1 * s)                       # noqa: E704
    f.clip('pull', 1.0, fn=pull, events=dict(slip=.60))

    def out(p, t, u):                                                                                                             # comes out like a cork, coils up over your head and is gone
        k = ramp(t, .34, .52); c = ramp(t, .50, 1.35); base = line(0, 0, float(key(t, (0, 0.), (.12, .15), (.34, .75), (.40, 1.1))), t * 2, .12 * (1 - k)); a = np.linspace(-3.6, 1.6, 7) * (1 + c * 1.1) + 5.5 * c; R = 1.35 - .75 * c; coil = np.stack([.35 * np.sin(a * .5) * (1 - c), 1.9 + .9 * c + R * np.sin(a), 3.4 + 1.6 * k - .6 * c + R * np.cos(a)], 1); g = ramp(t, .38, .70); pts = base * (1 - g) + coil * g; lay(p, pts, t * 3, 2.); e = ramp(t, 1.10, 1.55); s = max(.01, 1 - e); p.size('n0', s, s, s)
        if t > 1.5: p.size('n0', .01)
    f.clip('out', 1.6, fn=out, events=dict(pop=.40)); r = R_(3.42 - Z0); b3 = 'n%d' % int(np.argmin(np.abs(CH.d - (3.42 - Z0)))); f.point('gripL', b3, (-r - .19, 0, 3.42), model=True); f.point('gripR', b3, (r + .19, 0, 3.42), model=True); r = R_(4.10 - Z0); b4 = 'n%d' % int(np.argmin(np.abs(CH.d - (4.10 - Z0)))); f.point('grip2L', b4, (-r - .19, 0, 4.10), model=True); f.point('grip2R', b4, (r + .19, 0, 4.10), model=True); f.point('tip', 'n%d' % (K - 1), (0, 0, 5.72), model=True); return f


def tremble7(t, a, b): return np.sin(t * 90) * bump(t, a, b)                                                                      # noqa: E302


# ================================================================================================ doors: two sides, nothing left in the opening
def D7(id, size, wide, **kw):
    f = Prop(id, id.upper().replace('_', ' '), kind='door', floor=F7, size=size, height=size, radius=size * .45, wide=wide, need='open shut', light=(-.35, .75, .62), pen=.0092, outline=1., pitch=6, open_=.65, tris=(300, 7000), **kw); f.bone('root', None, (0, 0, 0)); return f


@scene
def door_hotel():
    """HOTEL INFERIOR: together the two leaves make one big coffin lid, and the handles make its mustache."""
    f = D7('door_hotel', 3.0, 2.4, show=dict(views=((0, 2), (32, 8), (90, 4), (180, 2)), close=dict(yaw=12, pitch=4, zoom=1.5, at=(0, 1.9, 0)), close2=dict(yaw=-40, pitch=12, zoom=1.6, at=(0, 1.3, 0)), far=8, strip=(18, 5), stripbox=((-1.2, 0, -.1), (1.2, 3., .1)))); [f.bone('leaf' + q, 'root', (s * .6, 1.5, 0)) for s, q in ((-1, 'L'), (1, 'R'))]; f.bone('mousL', 'leafL', (-.06, 1.42, .16)); f.bone('mousR', 'leafR', (.06, 1.42, .16))
    CO = [(-.004, .20), (-.004, 2.82), (-.40, 2.82), (-.80, 2.10), (-.50, .20)]; ins = lambda P_, d: [tuple(np.array(p) + d * np.array(o)) for p, o in zip(P_, ((0, 1), (0, -1), (.55, -1), (1, .1), (.7, 1)))]                                                             # noqa: E731
    f.add('coffL', plate(CO, .10, .030, at=(0, 0, .065)), 'red', 'leafL', contact=.6); f.mirror('coffL'); f.add('innL', plate(ins(CO, .11), .05, .015, at=(0, 0, .125)), 'red2', 'leafL', contact=.5); f.mirror('innL')
    f.add('trimL', pipe([(-.006, 2.82, .119), (-.40, 2.82, .119), (-.80, 2.10, .119), (-.50, .20, .119), (-.006, .20, .119)], .030, 6, 5, smooth=False, cap='flat', up=(0, 0, 1)), 'brass', 'leafL', contact=.5); f.mirror('trimL'); f.add('nailL', same([turned([(0, 0), (.040, 0), (.032, .024), (0, .032)], 8, at=(x, y, .110), axis=(0, 0, 1)) for x, y in ((-.31, 2.72), (-.70, 2.12), (-.44, .31))]), 'brass', 'leafL', line=.6, contact=.4); f.mirror('nailL')
    f.eye('eyeL', (-.27, 2.06, .165), .200, 'leafL', deg=(-3, -8, 0), flat=.55, iris='#12b8c4', pupil=.42, irisr=.56, white='#fff6df', lid='#8a1450', lidopen=20, lidtilt=-14, low='#8a1450', lowopen=30, glow=.55, veins=4, n=13, dens=1.2); f.deepen(1.15, 'lidL', 'lowL')
    f.add('mousL', horn((-.012, 1.46, .185), (-.62, 1.40, .150), .105, (-.05, -.13, .03), 9, 9, power=.6), 'brass', 'mousL', contact=.4); f.mirror('mousL'); f.add('noseL', pipe([(-.004, 1.76, .19), (-.07, 1.70, .20), (-.10, 1.60, .20), (-.004, 1.54, .20)], [.03, .05, .06, .04], 7, 7), 'red2', 'leafL', contact=.4) if False else None
    f.add('lampL', merge(turned([(0, 0), (.085, 0), (.110, .06), (.095, .17), (.055, .23), (0, .24)], 11, at=(-.98, 2.36, .13))), 'glow', 'leafL', line=.7, contact=0); f.mirror('lampL'); f.add('armlL', merge(pipe([(-.98, 2.18, .03), (-.98, 2.18, .14), (-.98, 2.36, .13)], .024, 6, 6), turned([(0, -.02), (.10, -.02), (.09, .012), (0, .02)], 10, at=(-.98, 2.35, .13)), turned([(0, .22), (.075, .22), (.03, .28), (0, .30)], 10, at=(-.98, 2.36, .13))), 'brass', 'leafL', line=.7, contact=.4); f.mirror('armlL')
    f.both(dict(leafL='leafR', leafR='leafL')); f.add('leafL', plate([(-.003, 0), (-.003, 3.), (-1.2, 3.), (-1.2, 0)], .075, .006), 'wall', 'leafL', dens=.85); f.mirror('leafL')
    f.coat('wall', '#5a34b0', shade='#1c0c58', hi='#b89cf4', shine=.05, grime=.4, scuff=.3); f.coat('red', '#ee2f4a', shade='#6a0c3c', hi='#ffb8a8', shine=.3, grime=.25, scuff=.3); f.coat('red2', '#ff5a5a', shade='#8a1450', hi='#ffd0b8', shine=.3, grime=.15, scuff=.2); f.coat('brass', '#ffb02a', shade='#a8481c', hi='#fff2b0', shine=.6, grime=.1); f.coat('glow', '#ffd87a', shade='#ff8a2a', hi='#fffbe0', glow=.9, ao=0, light=0, **C0)

    @f.under
    def pat(t):
        x, y = np.abs(t.P[:, 0]), t.P[:, 1]; w = t.at('wall'); k = np.mod(x, .20) - .10; t.fill(w * (np.abs(k) < .045), '#7a4ad8'); q = np.hypot((np.mod(x + .10, .20) - .10) * 1.5, np.mod(y, .34) - .17); t.fill(w * t.edge(q - .036), '#ff8a2a'); r2 = np.clip(t.at('red2'), 0, 1); t.fill(r2 * t.bands(x + .03 * np.sin(y * 4) + t.noise(3, 2, 2) * .08, .10, .14), '#d8283c')
        kh = np.minimum(np.hypot(x, y - .86) - .055, np.maximum(np.abs(y - .755) - .085, x - .022 - .25 * (.84 - y))); t.fill(r2 * t.edge(kh - .035), '#ffb02a'); t.fill(r2 * t.edge(kh), '#2a0420')

    @f.over
    def ink(t): t.stroke([(-.30, 1.18, .15), (-.16, 1.12, .15), (-.01, 1.10, .15)], .030, '#5a0a34', on='innL')

    def opn(p, t, u):
        k = key(t, (0, 0), (.07, -.02, 'out'), (.12, -.02), (.5, 1, 'in')); p.move('leafL', x=-1.30 * k); p.move('leafR', x=1.30 * k); a = bump(t, 0, .24)
        for b, s in (('mousL', 1), ('mousR', -1)): f.ways(p, b, (0, 0, s * -30 * a)) if s > 0 else None
        for n, d in (('lid', -30), ('low', 20)): [p.rot(n + q, d * bump(t, 0, .45)) for q in 'LR']
    f.clip('open', .5, fn=opn); f.clip('shut', .5, fn=lambda p, t, u: opn(p, .5 - t, 1 - u)); f.clip('idle', 3., loop=True, fn=lambda p, t, u: [p.rot(n + q, 60 * bump(u, .40, .47) * (1 if n == 'lid' else -.6)) for q in 'LR' for n in ('lid', 'low')]); return f


@scene
def door_shutter():
    """The shop shutter: eyes on the box, a big painted grin on the slats. It rolls its own mouth up."""
    f = D7('door_shutter', 3.0, 3.0, show=dict(views=((0, 2), (32, 8), (90, 4), (180, 2)), close=dict(yaw=12, pitch=4, zoom=1.4, at=(0, 1.9, 0)), close2=dict(yaw=-40, pitch=12, zoom=1.5, at=(0, 1.4, 0)), far=8, strip=(18, 5), stripbox=((-1.5, 0, -.1), (1.5, 3., .1)))); f.bone('box', 'root', (0, 2.70, 0)); N_ = 10; H_ = 2.42 / N_
    f.eye('eyeL', (-.62, 2.70, .205), .205, 'box', deg=(4, -4, 0), flat=.55, iris='#ff4a9a', pupil=.42, irisr=.56, white='#fffbe0', lid='#c84a1c', lidopen=12, lidtilt=10, low='#c84a1c', lowopen=30, glow=.65, veins=4, n=13, dens=1.2); f.deepen(1.15, 'lidL', 'lowL')
    f.add('vent', same([rounded((.09, .24, .05), .015, at=(x, 2.70, .215)) for x in (-.26, -.13, 0, .13, .26)]), 'dark', 'box', line=.7, contact=.4); f.add('bolts', same([turned([(0, 0), (.045, 0), (.036, .026), (0, .035)], 8, at=(x, y, .195), axis=(0, 0, 1)) for x in (-1.36, 1.36) for y in (2.50, 2.88)]), 'brass', 'box', line=.6, contact=.4); f.both(dict(box='box'))
    f.add('box', plate(Comicpts([(-.20, 2.44, 1), (.20, 2.44, 1), (.22, 2.60), (.20, 2.96, 1), (-.20, 2.96, 1), (-.22, 2.60)], 3), 2.98, .02).at(R=np.stack([V3(0, 0, 1), V3(0, 1, 0), V3(-1, 0, 0)], 1)), 'org', 'box')
    for i in range(N_):
        b = 's%d' % i; y0 = i * H_; f.bone(b, 'root', (0, y0 + H_ / 2, 0)); f.add(b, pipe([(-1.49, y0 + H_ / 2, 0), (1.49, y0 + H_ / 2, 0)], H_ * .53, 8, 2, cap='flat', up=(0, 1, 0), flat=.36, shape=lambda a: 1.), 'slat', b, dens=.9, contact=.5)
    f.add('foot', merge(rounded((2.98, .10, .16), .03, at=(0, .05, 0)), *[pipe([(s * .16, .10, z), (s * .16, .17, z * 1.4), (-s * .16, .17, z * 1.4), (-s * .16, .10, z)], .028, 6, 9) for s, z in ((1, .07), (1, -.07))]), 'brass', 's0', contact=.4)
    f.coat('slat', '#12b0b0', shade='#0a3a78', hi='#b8fff0', shine=.35, grime=.35, scuff=.4); f.coat('org', '#ff7a2a', shade='#8a1c4c', hi='#ffd0a0', shine=.25, grime=.35, scuff=.4); f.coat('dark', '#4a1040', shade='#1c0420', **C0); f.coat('brass', '#ffc02a', shade='#a8481c', hi='#fff2b0', shine=.5, grime=.2)

    @f.under
    def pat(t):
        s = np.clip(sum(t.at('s%d' % i) for i in range(N_)), 0, 1); x, y = t.P[:, 0] * np.sign(t.P[:, 2] + 1e-9), t.P[:, 1]; c = .95 + .26 * (x / 1.1) ** 2; h = .43 * np.sqrt(np.clip(1 - (x / 1.16) ** 2, 0, 1)); d = np.abs(y - c - .05) - h; t.fill(s * (np.abs(x) < 1.17) * t.edge(d - .055), '#ff4a7a'); t.fill(s * t.edge(d), '#3a0428'); k = np.floor(x / .24); g = np.abs(np.mod(x, .24) - .12) - .105; n = .03 * np.sin(k * 2.7); m = c + .05 + .02 * np.sin(x * 9)
        t.fill(s * t.edge(np.maximum(np.maximum(g, d + .03), m + .022 - y)), '#fff8e4'); t.fill(s * t.edge(np.maximum(np.maximum(g, d + .03), y - m + .022 + n * 0)), '#fff8e4'); t.fill(s * t.edge(np.maximum(np.abs(np.mod(x + y * 0, .24) - .12) - .105, np.maximum(d + .03, np.maximum(m + .022 - y, np.abs(k - 1) - .5)))), '#ffc02a')
        b = t.at('box') * t.at('org'); t.fill(b * (np.abs(y - 2.485) < .035) * (np.mod(x + y, .22) < .11), '#4a1040'); t.fill(s * ss(.16, .04, np.hypot(np.abs(x) - 1.28, y - 1.52)) * .7, '#ff7aa8')

    def opn(p, t, u):
        k = float(key(t, (0, 0.), (.06, -.012, 'out'), (.10, -.012), (.5, 1., 'in'))); up = k * (2.42 + .12); bx = .68 * float(key(t, (0, 0.), (.22, 0.), (.5, 1., 'in'))); p.move('box', y=bx)                    # the box itself slips into the ceiling at the end
        for i in range(N_): y = (i + .5) * H_; top = 2.56; d = min(up, top - y) if k > 0 else 0; p.move('s%d' % i, y=max(d, 0) + bx); (p.size('s%d' % i, 1 if y + up < top else .97, 1 if y + up < top else .01, 1 if y + up < top else .9) if i else p.size('s0', 1, 1 if y + up < top else .5, 1))
        p.squash('box', 1 + .05 * bump(t, .08, .5) * np.sin(t * 60))
        for n, a in (('lid', -34), ('low', 22)): [p.rot(n + q, a * bump(t, 0, .5)) for q in 'LR']
    f.clip('open', .5, fn=opn); f.clip('shut', .5, fn=lambda p, t, u: opn(p, .5 - t, 1 - u)); f.clip('idle', 3., loop=True, fn=lambda p, t, u: [p.rot(n + q, 60 * bump(u, .40, .47) * (1 if n == 'lid' else -.6)) for q in 'LR' for n in ('lid', 'low')]); return f


@scene
def door_sewer():
    """Somebody has put the plug in. It is pulled by its own chain, and it hates that every time."""
    f = D7('door_sewer', 2.4, 2.4, show=dict(views=((0, 2), (32, 8), (90, 4), (180, 2)), close=dict(yaw=12, pitch=4, zoom=1.35, at=(0, 1.25, 0)), close2=dict(yaw=-40, pitch=12, zoom=1.7, at=(0, 1.2, 0)), far=7, strip=(18, 5), stripbox=((-1.2, 0, -.1), (1.2, 2.4, .1)))); f.bone('leaf', 'root', (0, 1.2, 0)); f.bone('plug', 'leaf', (0, 1.14, .05)); f.bone('jaw', 'plug', (0, .92, .16))
    f.add('rimr', ring((0, 1.14, .045), 1.0, .085, 34, 7, (90, 0, 0)), 'steel', 'leaf', contact=.6); f.add('plugd', turned([(0, 0), (.90, 0), (.93, .05), (.90, .11), (.78, .13), (.74, .10), (.70, .13), (.35, .20), (0, .22)], 32, at=(0, 1.14, .02), axis=(0, 0, 1)), 'rub', 'plug', dens=1.05, contact=.5)
    f.add('bolts', same([turned([(0, 0), (.060, 0), (.048, .030), (0, .040)], 8, at=(x, y, .036), axis=(0, 0, 1)) for x in (-1.06, 1.06) for y in (.14, 2.26)]), 'brass', 'leaf', line=.6, contact=.4)
    f.eye('eyeL', (-.27, 1.36, .185), .175, 'plug', deg=(-6, -8, 0), flat=.6, iris='#7aff5a', pupil=.42, irisr=.56, white='#fffbe0', lid='#a01458', lidopen=22, lidtilt=-16, low='#a01458', lowopen=26, glow=.55, veins=4, n=13, dens=1.2); f.deepen(1.15, 'lidL', 'lowL')
    aa = np.linspace(-.46, .46, 11); f.add('lipU', pipe(np.stack([aa, .93 - .22 * aa ** 2 + .02, .215 - .16 * aa ** 2], 1), [.02, .045, .055, .045, .02], 7, 12, up=(0, 0, 1)), 'lip', 'plug', contact=.4); f.add('lipD', pipe(np.stack([aa * .94, .80 + .34 * aa ** 2 - .02, .215 - .16 * aa ** 2], 1), [.02, .050, .065, .050, .02], 7, 12, up=(0, 0, 1)), 'lip', 'jaw', contact=.4); f.add('maw', plate(Comicpts([(-.42, .885), (0, .955), (.42, .885), (.26, .815), (0, .775), (-.26, .815)], 3), .03, .008, at=(0, 0, .185)), 'maw', 'plug', line=.4, contact=0)
    f.add('eyelet', ring((0, 1.72, .19), .085, .026, 14, 6, (90, 0, 0)), 'steel', 'plug', contact=.4); f.add('chain', links([(0, 1.76, .19), (0, 2.38, .16)], .17, .024, 5, 9), 'brass', 'leaf', line=.7, contact=.3); f.both(dict(leaf='leaf'))
    f.add('leaf', plate([(-1.2, 0), (1.2, 0), (1.2, 2.4), (-1.2, 2.4)], .07, .006), 'tile', 'leaf', dens=.85)
    f.coat('tile', '#7ad8c0', shade='#1c5a8a', hi='#e8fff4', shine=.35, grime=.6, scuff=.3); f.coat('steel', '#a08cf4', shade='#33207a', hi='#e8e0ff', shine=.6, grime=.25); f.coat('rub', '#ff4a8a', shade='#8a1458', hi='#ffc8dc', shine=.35, grime=.2, scuff=.2); f.coat('lip', '#c01a6a', shade='#5a0a40', hi='#ff9ac8', shine=.5, **C0); f.coat('maw', '#3a0430', shade='#1c0218', light=0, **C0); f.coat('brass', '#ffb02a', shade='#a8481c', hi='#fff2b0', shine=.5, grime=.2)

    @f.under
    def pat(t):
        x, y = t.P[:, 0], t.P[:, 1]; w = t.at('tile'); r = np.floor(y / .24); u = np.mod(x + (r % 2) * .17, .34); t.fill(w * t.edge(np.minimum(np.minimum(u, .34 - u), np.minimum(np.mod(y, .24), .24 - np.mod(y, .24))) - .012), '#1c5a8a'); h = np.sin(np.floor((x + (r % 2) * .17) / .34) * 12.99 + r * 78.2) * 43758.5; h = h - np.floor(h); t.fill(w * (h > .86), '#ff9a4a'); t.fill(w * (h < .10), '#3ab0c8'); g = t.noise(4, 3, 5); t.fill(w * t.edge(.62 - g + .3 * np.clip(y - .2, 0, 1)), '#4a9a5a')

    def opn(p, t, u):                                                                                                             # the chain pulls: plug bulges, then the wall goes up with it
        k = float(key(t, (0, 0.), (.09, -.012, 'out'), (.13, -.012), (.5, 1., 'in'))); p.move('leaf', y=2.43 * k); a = bump(t, 0, .30); f.ways(p, 'plug', (0, 0, 0), (0, .03 * a, .05 * a)); f.ways(p, 'jaw', (0, 0, 0), (0, -.07 * a, 0))
        for n, d in (('lid', -30), ('low', 20)): [f.ways(p, n + q, (d * bump(t, 0, .45), 0, 0)) for q in 'L'] if False else [p.rot(n + q, d * bump(t, 0, .45)) for q in 'LR']
    f.clip('open', .5, fn=opn); f.clip('shut', .5, fn=lambda p, t, u: opn(p, .5 - t, 1 - u)); f.clip('idle', 3., loop=True, fn=lambda p, t, u: [p.rot(n + q, 60 * bump(u, .40, .47) * (1 if n == 'lid' else -.6)) for q in 'LR' for n in ('lid', 'low')]); return f


# ================================================================================================ lamps
@scene
def lamp_pumpkin():
    """Not scary. Has just remembered something funny."""
    f = T('lamp_pumpkin', .5, height=.5, light=(-.4, .7, .60), pen=.0038, tris=(300, 3000), outline=.8, show=dict(close=dict(yaw=16, pitch=8, zoom=1.3, at=(0, .2, 0)))); f.bone('all', 'root', (0, 0, 0)); f.bone('cap', 'all', (0, .33, -.05)); W = lambda a, y: 1 + .07 * np.abs(np.cos(a * 4.5)) - .035                                                    # noqa: E731
    f.add('gourd', turned([(0, .02), (.10, .008), (.19, .035), (.245, .105), (.258, .185), (.235, .265), (.170, .325), (.09, .345), (0, .340)], 36, shape=W), 'orange', 'all', dens=1.3); f.add('cap', turned([(0, .325), (.115, .325), (.125, .338), (.105, .358), (.04, .362), (0, .362)], 18, shape=W), 'orange2', 'cap', contact=.6)
    f.add('stem', pipe([(0, .35, 0), (.005, .41, -.005), (.035, .455, .0), (.075, .470, .01)], [.034, .026, .024, .030], 7, 8, cap='flat'), 'moss', 'cap', contact=.5); f.add('leafs', merge(sheet(lambda u, v: np.stack([-.03 - .15 * v, .365 + .05 * np.sin(np.pi * v) - .03 * np.abs(2 * u - 1), .02 + (2 * u - 1) * .065 * np.sin(np.pi * np.clip(v * .9 + .08, 0, 1))], 1), 4, 6, .008), spring((.05, .37, .03), (.19, .36, .10), .020, .007, 3, 5, 18)), 'moss', 'cap', line=.7, contact=.4)
    prof = np.array([(.10, .008), (.19, .035), (.245, .105), (.258, .185), (.235, .265), (.170, .325)])

    def on(m, up):                                                                                                                # a cut-out laid on the skin of the gourd
        def w(V): r_ = np.interp(V[:, 1], prof[:, 1], prof[:, 0]) * W(np.arcsin(np.clip(V[:, 0] / .25, -1, 1)), 0); return np.stack([V[:, 0], V[:, 1], np.sqrt(np.maximum(r_ ** 2 - V[:, 0] ** 2, 1e-4)) + up + V[:, 2]], 1)
        return m.warp(w)
    EL = lambda x, y, a, b, d=0, k=1.: [(x + k * (np.cos(q) * a * np.cos(np.radians(d)) - np.sin(q) * b * np.sin(np.radians(d))), y + k * (np.cos(q) * a * np.sin(np.radians(d)) + np.sin(q) * b * np.cos(np.radians(d)))) for q in np.arange(14) / 14 * TAU]                                                             # noqa: E731
    arc = lambda x, y, a, b, h: [(x + a * np.cos(q), y + b * np.sin(q)) for q in np.linspace(.0, np.pi, 9)] + [(x + (a - h) * np.cos(q), y - .004 + (b - h) * np.sin(q)) for q in np.linspace(np.pi, 0., 9)]                                                                                              # noqa: E731
    MU = Comicpts([(-.135, .140, 1), (-.07, .122), (-.052, .121, 1), (-.050, .098), (-.012, .096), (-.010, .118, 1), (.06, .124), (.145, .160, 1), (.115, .085), (.03, .052), (-.07, .066)], 3); big = lambda P_, d: (lambda A: [tuple(q) for q in A.mean(0) + (A - A.mean(0)) * (1 + d / np.abs(A - A.mean(0)).max(0))])(np.array(P_))              # noqa: E731
    HO = [EL(-.082, .222, .043, .054, 6), arc(.088, .200, .058, .062, .026), [(-.006, .188), (.022, .160), (-.018, .158)], MU]
    f.add('rim', merge(*[on(plate(big(h_, .014), .010, .003), .001) for h_ in HO]), 'dark', 'all', line=.5, contact=0); f.add('fire', merge(*[on(plate(h_, .012, .003), .008) for h_ in HO]), 'fire', 'all', line=.3, contact=0, dens=1.2); f.add('pup', on(plate(EL(-.074, .214, .016, .020), .010, .003), .016), 'dark', 'all', line=.3, contact=0); f.coat('dark', '#6a1028', shade='#3a0420', light=0, ao=.2, **C0); f.coat('fire', '#ffe04a', shade='#ff9a1a', hi='#fffbd8', glow=.95, ao=0, light=0, crease=0, **C0)
    f.coat('orange', '#ff7a1a', shade='#a0203c', hi='#ffd08a', shine=.35, glow=.12, grime=.1, scuff=.1); f.coat('orange2', '#ff8a2a', shade='#a82a3c', hi='#ffd89a', shine=.35, **C0); f.coat('moss', '#5ac83a', shade='#145a4a', hi='#d8ff9a', **C0)

    @f.under
    def pat(t): a = np.arctan2(t.P[:, 0], t.P[:, 2]); m = t.at('gourd'); k = np.abs(np.mod(a / TAU * 9 + .5, 1) - .5); t.fill(m * ss(.10, .0, k) * .75, '#d8481c')

    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (p.size('all', 1 + .012 * wave(u, 2), 1 - .016 * wave(u, 2), 1 + .012 * wave(u, 2)), p.move('cap', 0, .012 * bump(u, .5, .62) + .010 * bump(u, .62, .72), 0), p.rot('cap', -5 * bump(u, .5, .72), 0, 0))); f.point('lamp', 'all', (0, .19, .05), model=True); return f


@scene
def lamp_street():
    """A street lamp that nodded off on duty, hat and all."""
    f = T('lamp_street', 3.6, height=3.6, light=(-.4, .7, .60), pen=.0085, tris=(500, 4500), outline=1.1, show=dict(close=dict(yaw=20, pitch=-4, zoom=2.6, at=(0, 3.1, .2)))); f.bone('post', 'root', (0, 1.4, 0)); f.bone('head', 'post', (0, 3.36, .30)); f.bone('hat', 'head', (0, 3.32, .42)); C = V3(0, 3.05, .42)
    f.add('foot', turned([(0, 0), (.24, 0), (.26, .03), (.24, .09), (.15, .13), (.13, .30), (.17, .34), (.17, .39), (.10, .45), (.075, .60), (0, .60)], 14), 'iron', 'root'); f.add('post', pipe([(0, .55, 0), (.03, 1.1, 0), (-.03, 1.8, .0), (.02, 2.5, -.03), (0, 3.1, -.04), (0, 3.44, .08), (0, 3.52, .28), (0, 3.36, .42)], [.084, .076, .072, .068, .064, .062, .056, .046], 9, 26, cap='flat', up=(0, 0, 1)), 'iron', lambda V: (lambda h: dict(root=1 - h, post=h))(ss(.7, 2.2, V[:, 1])), contact=.4)
    f.add('knots', merge(*[turned([(0, -.05), (.085, -.05), (.115, -.015), (.115, .015), (.085, .05), (0, .05)], 12, at=(x, y, z)) for x, y, z in ((-.015, 1.62, 0), (.015, 2.62, -.03))]), 'brass', 'post', contact=.5); f.add('glass', turned([(0, -.24), (.105, -.24), (.165, -.10), (.195, .06), (.180, .14), (0, .14)], 14, at=C), 'warm', 'head', line=.9, contact=0, dens=1.1)
    f.add('cage', merge(turned([(0, -.32), (.045, -.31), (.06, -.27), (.125, -.255), (.125, -.225), (0, -.22)], 12, at=C), *[pipe([C + (np.cos(a) * .115, -.24, np.sin(a) * .115), C + (np.cos(a) * .172, -.10, np.sin(a) * .172), C + (np.cos(a) * .200, .06, np.sin(a) * .200), C + (np.cos(a) * .188, .15, np.sin(a) * .188)], .014, 5, 5, cap='flat') for a in np.radians((0, 180, 235, 305))]), 'iron', 'head', line=.8, contact=.3)
    f.add('hat', merge(turned([(0, .13), (.20, .13), (.285, .12), (.300, .14), (.285, .165), (.165, .175), (.155, .26), (.175, .40), (.165, .42), (0, .42)], 16, zones=['iron'] * 5 + ['band'] + ['iron'] * 3, at=C)), 'iron', 'hat', contact=.4)
    for s, q in ((-1, 'L'), (1, 'R')): f.add('lash' + q, pipe([C + (s * .125, .035, .140), C + (s * .072, -.010, .185), C + (s * .024, .020, .192)], [.010, .017, .010], 6, 6), 'ink', 'head', line=.4, contact=0)
    f.add('mouth', merge(ring(C + (.01, -.105, .165), .024, .011, 10, 5, (80, 0, 0))), 'ink', 'head', line=.4, contact=0); f.coat('iron', '#4a3ab8', shade='#160e4c', hi='#b0a4ff', shine=.45, grime=.25, scuff=.2); f.coat('brass', '#ff8a2a', shade='#a02a4a', hi='#ffe0a0', shine=.5, **C0); f.coat('warm', '#ffd46a', shade='#ff8a2a', hi='#fffbe0', glow=.95, ao=0, light=0, crease=0, **C0); f.coat('band', '#ff4a9a', shade='#8a1470', **C0); f.coat('ink', '#5a1a3a', shade='#2c0a20', light=0, ao=0, **C0)

    @f.under
    def pat(t): x, y, z = t.P.T; m = t.at('warm'); [t.fill(m * ss(.06, .015, np.hypot(x - s * .11, y - C[1] + .065)) * (z > C[2]) * .7, '#ff7a5a') for s in (-1, 1)]
    f.clip('idle', 4.0, loop=True, fn=lambda p, t, u: (p.rot('head', 8 * key(u, (0, 0.), (.55, 1.), (.62, -.35, 'out'), (.72, 0.), (1., 0.)), 0, 2 * wave(u, 1)), p.rot('hat', 7 * bump(u, .56, .74), 0, 4 * wave(u, 1)), p.rot('post', .6 * wave(u, 1), 0, .8 * wave(u, 1, .3)), p.size('head', 1 + .02 * wave(u, 2), 1 - .02 * wave(u, 2), 1 + .02 * wave(u, 2)))); f.point('lamp', 'head', C, model=True); return f


if __name__ == '__main__':
    if sys.argv[1] == 'all': import subprocess; [subprocess.run([sys.executable, __file__, i] + sys.argv[2:]) for i in IT]
    else: main()
