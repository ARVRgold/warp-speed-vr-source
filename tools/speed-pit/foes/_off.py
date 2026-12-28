"""What the bodies of THE OFF SWITCH share: the soft round screen, eyes that can become arcs or two rings of dots, the mouth (a rocker switch: click, and the smile is a frown), the green lamp, the pictures on his panels. Not a foe."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f10 import *                                                                                                                # noqa: F401,F403
from _f10 import closed

MINT, NAVY, CREAM, LILAC, CORAL = '#7dffcf', '#181c5a', '#fff0d8', '#b8a8f8', '#ff7a5a'
SOCK = ('#8a4dff', '#2f8dff', '#ff8a1a', '#ff3a3a', '#2fcf6a')                                                                    # low end, echo, hook, power chord, beat: the colors of the five cables


def dome(r): return .42 * max(1 - (r / 2.32) ** 2, 0)                                                                              # how far the cushion bulges at r


class Face:
    """The face on bone `head`; C = middle of the screen on the front of the box, s = 1 for a box of 6 m."""

    def __init__(self, f, C, s=1., head='head', dens=1., lean=False):
        self.f, self.C, self.s, self.head = f, V3(*C), s, head; q = self.at; nd, nb, no = (30, 32, (6, 4)) if lean else (40, 44, (8, 5))
        f.bone('bare', head, tuple(self.C)); f.bone('bezel', head, tuple(self.C))
        for k in 'LR':
            x = -.84 if k == 'L' else .84
            for b in ('eye', 'hap', 'load'): f.bone(b + k, head, tuple(q(x, .44, .05)))
            f.bone('lid' + k, head, tuple(q(x, .44, 1.17)))
        f.bone('mouth', head, tuple(q(0, -.98, .16))); L = self.C + s * V3(0, 2.98, -.86); f.bone('lamp', head, tuple(L)); f.bone('lit', 'lamp', tuple(L + s * V3(0, .42, 0))); f.bone('rays', 'lit', tuple(L + s * V3(0, .55, 0)))
        D = [(0, -.32), (2.36, -.32), (2.36, .0)] + [(r, dome(r) + .02) for r in (2.22, 1.9, 1.45, .95, .45)] + [(0, .44)]; Z = dict(at=tuple(self.C), axis=(0, 0, 1), scale=s)
        f.add('screen', turned(D, nd, edge=60, **Z), 'screen', head, line=.6, contact=0, dens=1.0 * dens); f.add('bare', turned([(r * .985, z) for r, z in D], nd, edge=60, **Z), 'hot', 'bare', line=.6, contact=0, dens=.7 * dens)
        f.add('bezel', closed([(2.28, -.34), (2.28, .10), (2.40, .27), (2.60, .33), (2.80, .25), (2.92, .04), (2.92, -.34)], nb, **Z), 'lilac', 'bezel', line=1., contact=.3, dens=.9 * dens)
        O = lambda x, y, z, r, n=14, m=8: globe(tuple(q(x, y, z)), tuple(np.array(r) * s), n, m)                                    # noqa: E731
        f.add('eyeL', merge(O(-.84, .44, .05, (.31, .50, .10)).zoned('mint'), O(-.73, .64, .115, (.095, .13, .042), 8, 5).zoned('spark')), 'mint', 'eyeL', line=.7, contact=0, dens=dens)
        f.add('hapL', pipe([q(-.84 + .44 * np.cos(a), .22 + .46 * np.sin(a), .08) for a in np.radians(np.linspace(172, 8, 11))], .125 * s, 8, 14), 'mint', 'hapL', line=.7, contact=0, dens=.9 * dens)
        f.add('loadL', merge(*[O(-.84 + .44 * np.sin(a), .44 + .44 * np.cos(a), .06, (r, r, .09), *no) for a, r in zip(np.linspace(0, TAU, 9)[:-1], np.linspace(.045, .15, 8))]), 'mint', 'loadL', line=.6, contact=0, dens=.8 * dens); f.add('lidL', plate(np.array([(-.50, 0), (.50, 0), (.50, .50), (.34, .84), (-.34, .84), (-.50, .50)]) * s, .035 * s, .01 * s, at=tuple(q(-.84, .44, 1.17)), deg=(-4, -7.5, 0)), 'lid', 'lidL', line=0, contact=0, dens=.3 * dens); f.mirror('eyeL', 'hapL', 'loadL', 'lidL')
        pill = lambda a, b, n=9: [(np.sign(c) * (a - b) + b * np.cos(t), b * np.sin(t)) for c, ts in ((1, np.linspace(-90, 90, n)), (-1, np.linspace(90, 270, n))) for t in np.radians(ts)]                       # noqa: E731
        M = q(0, -.98, .16); self.M = M; sm = lambda z, r, zo: pipe([M + s * V3(x, .20 - .40 * (1 - (x / .92) ** 2), z) for x in np.linspace(-.92, .92, 11)], [r * k * s for k in (.80, .95, 1, 1, 1, 1, 1, 1, 1, .95, .80)], 8, 13, flat=1.25, up=(0, 0, 1)).zoned(zo)    # noqa: E731
        f.add('mouth', merge(plate(np.array(pill(1.30, .50)) * s, .26 * s, .07 * s, at=tuple(M)).zoned('rock'), sm(.16, .125, 'mint'), sm(-.16, .125, 'off')), 'rock', 'mouth', line=.8, contact=0, dens=1.1 * dens)
        f.add('housing', pipe([M + s * V3(x, y, -.10 + dome(np.hypot(x, y - .98)) - dome(.98)) for x, y in pill(1.46, .66, 11)], .085 * s, 6, 28, closed=True), 'lilac', head, line=.7, contact=0, dens=.7 * dens)
        Y = dict(at=tuple(L), scale=s); f.add('collar', closed([(.42, -.10), (.66, -.10), (.70, .04), (.62, .16), (.50, .20), (.42, .16)], 20, **Y), 'lilac', head, line=.9, contact=.4)
        G = [(0, -1.10), (.30, -1.10), (.33, -.24), (.40, -.10), (.42, .30), (.40, .62), (.30, .84), (.15, .95), (0, .98)]; f.add('lamp', turned(G, 18, edge=50, **Y), 'gem', 'lamp', line=.8, contact=0); f.add('lit', turned([(0, -.12)] + [(r * 1.07, y * 1.03 + .02 * (y > .3)) for r, y in G[3:]], 18, edge=50, **Y), 'fire', 'lit', line=.8, contact=0, dens=.6)
        f.add('rays', merge(*[horn(L + s * (V3(0, .55, 0) + V3(np.sin(a), np.cos(a), 0) * .66), L + s * (V3(0, .55, 0) + V3(np.sin(a), np.cos(a), 0) * (1.10 if i % 2 else .92)), .075 * s, n=4, rows=2, flat=.6) for i, a in enumerate(np.radians((-100, -75, -50, -25, 0, 25, 50, 75, 100)))]), 'fire', 'rays', line=.6, contact=0, dens=.5)
        glowing = dict(glow=1., light=0, ao=0, crease=0, dots=0, solid=0, **N0)
        f.coat('screen', NAVY, shade='#0a0c34', hi='#5a6ae0', shine=0, glow=.35, light=0, ao=0, crease=0, dots=.3, solid=0, **N0); f.coat('lid', NAVY, shade=NAVY, hi=NAVY, line=0, light=0, ao=0, crease=0, dots=0, solid=0, glow=.35, **N0); f.coat('mint', MINT, shade=MINT, hi='#ffffff', line=.7, **glowing); f.coat('spark', '#ffffff', shade='#ffffff', **glowing); f.coat('off', CORAL, shade=CORAL, hi='#ffd0b0', **{**glowing, 'glow': .7})
        f.coat('rock', '#3038a0', shade='#141658', hi='#8a9aff', shine=0, ao=0, crease=.1, **N0); f.coat('lilac', LILAC, shade='#4a3ab0', hi='#ffffff', shine=.55, **N0); f.coat('gem', '#1f7a52', shade='#0c3048', hi='#8af0b8', shine=.9, ao=0, crease=.1, **N0); f.coat('fire', '#3dff7a', shade='#1fd060', hi='#f0fff0', **glowing); pink(f, 'hot', ao=0, light=0, solid=0)

    def at(self, x, y, dz=0.): return self.C + self.s * V3(x, y, dome(np.hypot(x, y)) + dz)

    def paint(self, t):
        """For @f.over: peach cheeks, a soft shine, a faint raster on the screen; a lighter heart in the bare pink one."""
        q = (t.P - self.C) / self.s; x, y = q[:, 0], q[:, 1]; m = t.at('screen'); r = np.hypot(x, y); t.fill(m * (r < 2.3), NAVY); t.fill(m * (r < 2.05) * (np.hypot((np.abs(x) - .84) / .74, (y - .62) / .86) > 1) * (np.hypot(np.mod(x, .2) - .1, np.mod(y, .2) - .1) < .035), '#262c78'); t.fill(m * (np.abs(r - 2.12) < .03), '#3a46b0')
        for k in (-1, 1): t.fill(m * (np.hypot((x - k * 1.60) / 1.25, y + .20) < .24), '#ff9a6a')
        t.fill(m * (np.abs(r - 1.93) < .055) * (np.abs(np.degrees(np.arctan2(y, x)) - 128) < 22), '#8a9aff'); t.fill(m * (np.abs(r - 1.93) < .055) * (np.abs(np.degrees(np.arctan2(y, x)) - 98) < 3), '#8a9aff')
        t.fill(t.at('mint') * (np.hypot((np.abs(x) - .84) / .31, (y - .44) / .50) < .84), MINT)
        h = t.at('hot'); t.fill(h * (np.abs(r - 2.05) < .05), '#ffd0ec'); t.fill(h * (r < 1.95) * (np.mod((np.arctan2(y, x)) / TAU * 16, 1) < .5) * (r > 1.1), '#ff5aa8')

    def mood(self, p, open=1., happy=0., load=0., look=(0, 0), blink=0., wide=1., tilt=0., thin=0., turn=0., bare=0., flip=0., grin=1., lamp=0., lit=0., mouth=(0, 0), beat=0., lid=0., brow=0., uneven=0.):
        """open, happy, load = which eyes one sees (0..1 each); tilt + = sad; thin = a flat calm line; bare = the pink face comes through; flip = the switch (0 smile, 1 off); lamp = up (1 = all of it, to 1.9 on a stalk), lit = shines; lid 0..1.6 = the upper lid comes down (1 = half closed), brow + = sad, - = stern, uneven = one lid higher."""
        s = self.s
        for k, g in (('L', -1), ('R', 1)):
            for b, w in (('eye', open), ('hap', happy), ('load', load)):
                w = float(np.clip(w, 0, 1.3)); p.size(b + k, max(w, .001)); p.move(b + k, x=.10 * s * look[0], y=.10 * s * look[1], z=(-.75 * s if w < .06 else .0))
            l = max(lid + g * uneven, 0) * (open > .5); up = 1 if l > .02 else .001; p.size('lid' + k, 1.12 * wide * up, up * float(np.clip((.64 - .62 + .60 * l + .5 * abs(np.sin(np.radians(brow)))) * wide / .84 + .02, .1, 1.3)), up); p.move('lid' + k, x=.10 * s * look[0], y=s * (.62 * wide - .60 * wide * l) if l > .02 else 0, z=-s if l > .02 else -1.8 * s); p.rot('lid' + k, 0, 0, -g * brow)
            p.size('eye' + k, wide * (1 + .25 * thin), wide * max(1 - .93 * blink, .07) * (1 - .78 * thin), 1.); p.rot('eye' + k, 0, 0, -g * tilt); p.size('hap' + k, wide); p.rot('hap' + k, 0, 0, -g * tilt * .7); p.rot('load' + k, 0, 0, -g * 360 * turn)
        b = float(np.clip(bare, 0, 1.2)); p.move('bare', z=s * (-.30 + .48 * b)); p.size('bare', .90 + .10 * b); p.rot('mouth', 180 * flip); p.size('mouth', grin * (1 + .02 * beat), 1 + .10 * beat, 1.); p.move('mouth', x=.10 * s * mouth[0], y=.10 * s * mouth[1], z=.10 * s * np.sin(np.pi * np.clip(flip, 0, 1)) + .17 * s * b)
        for k in 'LR': [p.move(e + k, z=.17 * s * b) for e in ('eye', 'hap', 'load', 'lid')]
        p.move('lamp', y=-.62 * s * (1 - lamp)); l = max(lit, .001) if lit > .04 else .001; p.size('lit', l); p.move('lit', y=0 if lit > .04 else -.4 * s); p.size('rays', max(lit * 1.0, .001)); return p


# ---- pictures: signed distance, x and y in -1..1
def disc(x, y, cx, cy, r): return np.hypot(x - cx, y - cy) - r
def rect(x, y, cx, cy, a, b): return np.maximum(np.abs(x - cx) - a, np.abs(y - cy) - b)                                            # noqa: E302


def icon(kind, x, y):
    m = lambda *d: np.min(d, 0); M = lambda *d: np.max(d, 0); w = .085                                                              # noqa: E731   union, cut
    if kind == 'quiet': return m(pdist(x, y, [(-.80, -.26), (-.46, -.26), (-.02, -.66), (-.02, .66), (-.46, .26), (-.80, .26)]), M(np.abs(np.abs(x - .50) - np.abs(y)) * .707 - w, np.abs(y) - .34))
    if kind == 'moon': return M(disc(x, y, -.05, 0, .78), -disc(x, y, .30, .20, .62))
    if kind == 'sun': a = np.mod(np.arctan2(y, x) / TAU * 8 + .5, 1) - .5; r = np.hypot(x, y); return m(disc(x, y, 0, 0, .36), M(np.abs(a) * r * TAU / 8 - w, np.abs(r - .70) - .16))                              # noqa: E702
    if kind == 'bell': return m(pdist(x, y, [(-.72, -.42), (.72, -.42), (.52, -.16), (.46, .30), (.24, .60), (-.24, .60), (-.46, .30), (-.52, -.16)]), disc(x, y, 0, -.58, .17), disc(x, y, 0, .68, .12))
    if kind == 'glass': return m(pdist(x, y, [(-.52, .62), (.52, .62), (.07, 0), (.52, -.62), (-.52, -.62), (-.07, 0)]), rect(x, y, 0, .74, .66, w), rect(x, y, 0, -.74, .66, w))
    if kind == 'lock': return m(rect(x, y, 0, -.28, .56, .44), M(np.abs(np.hypot(x, y - .22) - .38) - w * 1.2, -(y - .16)))
    if kind == 'check': return m(np.abs(rect(x, y, 0, 0, .70, .70)) - w, pdist(x, y, [(-.44, .02), (-.30, .16), (-.08, -.08), (.42, .46), (.54, .32), (-.08, -.36)]))
    if kind == 'clock': return m(np.abs(disc(x, y, 0, 0, .74)) - w, rect(x, y, 0, .22, w, .28), pdist(x, y, [(0, -.09), (0, .09), (-.40, .30), (-.46, .16)]))
    if kind == 'bars': return m(*[rect(x, y, -.6 + .4 * i, -.6 + h, .13, h) for i, h in enumerate((.60, .42, .24, .10))])
    if kind == 'slide': return m(rect(x, y, 0, .40, .80, .05), disc(x, y, .34, .40, .20), rect(x, y, 0, -.02, .80, .05), disc(x, y, -.10, -.02, .20), rect(x, y, 0, -.44, .80, .05), disc(x, y, -.52, -.44, .20))
    return disc(x, y, 0, 0, .5)
