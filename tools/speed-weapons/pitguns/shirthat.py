"""A band shirt that landed on somebody's head (SHIRT CANNON, Warp Speed 0.4.0, lane W): the collar sits askew on the crown, the sleeves hang down like a dog's ears, the print looks more awake than its wearer.
Origin: middle of the head, +Z is where the face is. python shirthat.py [--draft] [--look] (never --install: that is for THE PIT's own props); files go to v040/weapons/shirthat, pit2gun.py turns them into game art."""
import sys
sys.path.insert(0, '/home/you/ashfall/speed/tools/speed-pit/props'); assert '--install' not in sys.argv, 'pit2gun.py installs this one'
import _prop
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np
_prop.SHOW = '/home/you/ashfall/campaign/speed/v040/weapons'

f = Prop('shirthat', 'SHIRT', kind='thing', floor=0, size=.60, height=.60, radius=.28, tex=512, light=(-.35, .75, .56), pen=.0028, pitch=5, extra=dict(spin='y'), show=dict(close=dict(yaw=20, pitch=6, zoom=1.5), more=[dict(yaw=20, pitch=8, zoom=1.2), dict(yaw=70, pitch=12, zoom=1.2), dict(yaw=200, pitch=10, zoom=1.2), dict(yaw=180, pitch=-38, zoom=1.2)]))
f.bone('root', None, (0, 0, 0)); f.still()


def fold(P):
    """Cloth over a head: tight on the crown, in folds further down, the hem goes up and down."""
    x, y, z = P.T; a = np.arctan2(x, z); k = np.clip((.10 - y) / .34, 0, 1); r = 1 + k * (.085 * np.sin(7 * a + .6) + .05 * np.sin(11 * a + 2.)) ; sag = -.045 * k ** 2 * (np.sin(3 * a + .8) + .5 * np.sin(5 * a)); return np.stack([x * r * (1 + .10 * k * np.abs(np.sin(a))), y + sag, z * r * (1 - .10 * k)], 1)


f.add('cloth', turned([(.0560, .2220), (.0800, .2180), (.1200, .2010), (.1580, .1640), (.1800, .1100), (.1880, .0400), (.1910, -.0400), (.1980, -.1200), (.2080, -.1900), (.2120, -.2300), (.2040, -.2340), (.1960, -.2000), (.1860, -.1200), (.1760, .0000), (.1500, .1200), (.0560, .1700)], 44, zones=['cloth'] * 8 + ['hem'] * 2 + ['inside'] * 5).warp(fold), 'cloth', 'root', line=1., dens=1.1, wobble=.3)
f.add('collar', ring((.012, .2200, .010), .0600, .0125, 26, 7, deg=(8, 0, -10)), 'rib', 'root', line=.8, contact=.4)
f.add('hole', turned([(0, .1960), (.0600, .1960), (.0600, .2060), (0, .2060)], 20, at=(.012, 0, .010)), 'dark', 'root', line=.3)
for s in (-1, 1): f.add('sleeve' + 'LR'[s > 0], pipe([(s * .150, .130, .010), (s * .215, .110, .016), (s * .262, .030, .024), (s * .272, -.070, .030), (s * .262, -.150, .040)], [.058, .062, .058, .060, .066], 12, 12, flat=.55, up=(0, 0, 1)), 'cloth', 'root', line=.9, wobble=.5, contact=.4); f.add('cuff' + 'LR'[s > 0], pipe([(s * .264, -.142, .039), (s * .262, -.160, .041)], [.0675, .0690], 12, 3, flat=.55, up=(0, 0, 1)), 'rib', 'root', line=.8)
f.coat('cloth', '#ff4fb0', shade='#8f1a8c', hi='#ffd0ea', shine=0, scuff=.2, crease=.6); f.coat('hem', '#ffe04a', shade='#e0701c', shine=0); f.coat('rib', '#ffe04a', shade='#d0601c', hi='#fff6b0', shine=0); f.coat('inside', '#7a1a86', shade='#3a0a52', light=0, shine=0); f.coat('dark', '#3a0a52', shade='#1c0430', light=0, shine=0)


def grin(cv):
    """The print: a face that had the time of its life. Two eyes of different size, one tooth missing, the tongue out."""
    cv.put(cv.mask(ellipse((0, 0), 47, 46)), '#5af0ff'); cv.brush([(47 * np.sin(a), 46 * np.cos(a)) for a in np.linspace(0, TAU, 40)], 4.5, INK)
    for (x, y, r, px) in ((-18, 12, 15, 4), (19, 15, 11, -3)): cv.put(cv.mask(ellipse((x, y), r + 2.6)), INK); cv.put(cv.mask(ellipse((x, y), r)), '#ffffff'); cv.put(cv.mask(ellipse((x + px, y - 2), r * .42)), INK); cv.put(cv.mask(ellipse((x + px - 2, y + 1), r * .15)), '#ffffff')
    cv.brush([(-36, 30), (-20, 36), (-6, 29)], 5, INK, taper=(.3, .3)); cv.brush([(8, 33), (20, 35), (33, 27)], 5, INK, taper=(.3, .3))
    P = [(-33, -8, 1), (-14, -13), (14, -13), (34, -5, 1), (24, -30), (0, -38), (-22, -30)]; cv.shape(P, '#5a0628', 3.6)
    with cv.inside(cv.mask(path(P, True))):
        cv.put(cv.mask(ellipse((6, -36), 17, 11)), '#ff3f7c')
        for i in range(6):
            if i == 3: continue
            x = -27 + 11 * i; cv.shape([(x - 5, -6, 1), (x + 5, -6, 1), (x + 4.4, -20, 1), (x - 4.4, -20, 1)], '#fffbe8', 1.8, smooth=False)
    cv.brush(P[:4], 3.4, INK)


def ghost(cv):
    """The same face from the wrong side: what the wearer sees, light through cotton."""
    cv.put(cv.mask(ellipse((0, 0), 47, 46)), '#c04aa8'); cv.brush([(47 * np.sin(a), 46 * np.cos(a)) for a in np.linspace(0, TAU, 40)], 4.5, '#4a1268')
    for (x, y, r, px) in ((-18, 12, 15, 4), (19, 15, 11, -3)): cv.put(cv.mask(ellipse((x, y), r + 2.6)), '#4a1268'); cv.put(cv.mask(ellipse((x, y), r)), '#f09ad0'); cv.put(cv.mask(ellipse((x + px, y - 2), r * .42)), '#4a1268')
    P = [(-33, -8, 1), (-14, -13), (14, -13), (34, -5, 1), (24, -30), (0, -38), (-22, -30)]; cv.shape(P, '#5e1470', 3.6)
    with cv.inside(cv.mask(path(P, True))): [cv.shape([(x - 5, -6, 1), (x + 5, -6, 1), (x + 4.4, -20, 1), (x - 4.4, -20, 1)], '#e08ac8', 1.8, smooth=False) for x in (-27, -16, -5, 17, 28)]


@f.under
def stripes(t):
    n = t.at('inside'); q = np.arctan2(t.P[:, 0], t.P[:, 2]); t.fill(n * t.bands(q * .19 + .02 * np.sin(9 * t.P[:, 1]), .034, .40, .06), '#9a2c98'); t.fill(n * t.edge(-(t.P[:, 1] + .150)), '#b03a9c')
    x, y, z = t.P.T; m = t.at('cloth'); body = np.abs(x) < .205; t.fill(m * ~body * t.bands(y + .02, .070, .34, .05), '#ffe04a')


@f.over
def ink(t):
    t.decal((0, .010, .190), (0, 0, 1), .290, grin, on='cloth', depth=.09); t.decal((0, .020, -.190), (0, 0, -1), .190, lambda cv: (cv.put(cv.mask(star((0, 0), 42, 19, 5, 1, jitter=0, deg=90)), '#ffe04a'), cv.brush([(-20, -4), (0, -14), (20, -4)], 4)), on='cloth', depth=.09)
    t.decal((0, .010, .176), (0, 0, -1), .250, ghost, on='cloth', depth=.06, flip=True)
    for a in (.95, 1.45, 2.2, -.95, -1.5, -2.3, 3.0): t.stroke([(np.sin(a + .04 * k) * (.196 + .004 * k), .02 - .055 * k, np.cos(a + .04 * k) * (.196 + .004 * k)) for k in range(5)], .0042, on='cloth', depth=.05, taper=(.5, .1))
    t.stitch([(np.sin(a) * .212, -.200, np.cos(a) * .212) for a in np.linspace(-1.2, 1.2, 14)], color='#fff4e0', w=.0022, on='cloth')


if __name__ == '__main__': f.main()
