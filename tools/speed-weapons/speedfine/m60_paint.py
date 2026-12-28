"""DEADFAIR: a haunted, derelict fairground on soot-black steel.

Base: soot-black steel (dielectric), rust in seams, worn edges; flaking carnival enamel in worn diagonal oxblood and
bone bands on the stock and handguard, chipped to rusty metal at the edges; tarnished brass fittings.
Motif (raised, rubbed-bright relief in bordered panels on both receiver sides, the feed cover and the ammo box):
a broken carousel with impaled, screaming carousel horses; cracked grinning harlequin masks with empty eyes; strings
of dead fairground bulbs, a few still glowing amber, swagged along the heat shroud. No lettering anywhere: banners
stay blank and torn.
"""
from functools import lru_cache

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter
from PIL import Image

from fine import engrave as E
from fine.kit import _inside
from fine.noise import fbm, mix, smoothstep as ss, srgb, value
from . import m60_model as M

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot) for slot in (M.BODY, M.COVER, M.KNOB, M.BOX))

SOOT = srgb('#161718')
SOOT_LIFT = srgb('#2b2c2d')
SHADOW = srgb('#0f1011')
RUST = srgb('#4f2f21')
RUST_HI = srgb('#7a4229')
EDGE = srgb('#6a6862')
RELIEF_DARK = srgb('#47484a')
RELIEF_BRIGHT = srgb('#cfc8b6')
BRASS = srgb('#a98a4e')
BRASS_DARK = srgb('#4b3d26')
VERDIGRIS = srgb('#4f6253')
OXBLOOD = srgb('#5c1a1d')
OXBLOOD_FADE = srgb('#7a3a37')
BONE = srgb('#b9a984')
BONE_DIRT = srgb('#8e8167')
PRIMER = srgb('#3d3a35')
AMBER = srgb('#ffb04a')
AMBER_CORE = srgb('#fff0bf')
GLASS = srgb('#1a1815')
BAKELITE = srgb('#3a1d16')
BAKELITE_HI = srgb('#6e3a27')


def metallic(chart):
    return .74 if chart.material in ('brass', 'knob') else .38 if chart.material == 'tray' else 0.


def lerp(a, b, t):
    return a + (b - a) * t


def smooth_path(points, closed=False, step=.8):
    points = np.asarray(points, float)
    if closed: points = np.vstack((points, points[0]))
    stops = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    return CubicSpline(stops, points, axis=0, bc_type='periodic' if closed else 'natural')(
        np.linspace(0, stops[-1], max(4, int(stops[-1] / step)), endpoint=not closed))


# =============================================================================================== relief canvas
class Panel:
    """A relief panel in millimetres: height (0..~1.2), polish (rubbed bright), cut (incised), hole (deep black),
    amber (lit bulb glass), glass (dead bulb glass), red / bone (enamel traces), brass (fittings)."""
    LAYERS = ('height', 'polish', 'cut', 'hole', 'amber', 'glass', 'red', 'bone', 'brassy')

    def __init__(self, w, h, ppm=8.0, radius=5.0, outline=None):
        self.cv = E.Canvas(w, h, ppm=ppm); self.w, self.h, self.ppm = w, h, ppm
        for k in self.LAYERS: setattr(self, k, np.zeros_like(self.cv.panel))
        self.cv.cut = self.cut
        outline = outline if outline is not None else E.rect_path(1.2, 1.2, w - 1.2, h - 1.2, radius)
        filled = E.polygon_mask(self.cv, outline)
        inset = distance_transform_edt(filled) / ppm; outer = distance_transform_edt(~filled) / ppm
        self.inset = inset
        self.panel = ss(-.2, .3, inset - outer)
        self.border = ss(.05, .55, inset) * (1 - ss(1.15, 1.75, inset))
        self.channel = ss(1.95, 2.35, inset) * (1 - ss(2.55, 2.95, inset))
        self.field = None

    def ground(self, kind, seed, origin=None, period=None):
        """A worn low-relief ground behind the figures, so the panel is not a black void: a rounding-board sunburst
        ('fan', rays from origin, period in radians) or a harlequin lozenge lattice ('lattice', period in mm)."""
        self.field = (kind, seed, origin, period)

    def _ground(self):
        kind, seed, origin, period = self.field
        X, Y = np.meshgrid(self.cv.xs, self.cv.ys)
        if kind == 'fan':
            th = np.arctan2(Y - origin[1], X - origin[0]) / period
            plate = (np.floor(th) % 2).astype(np.float32); edge = np.abs(th - np.round(th))
            r = np.hypot(X - origin[0], Y - origin[1])
            ring = np.abs(r / 14.0 - np.round(r / 14.0))         # concentric rails across the rays
            line = np.maximum(1 - ss(.02, .06, edge * r * period / 1.4), (1 - ss(.0, .05, ring)) * .8)
        else:
            a = (X + Y * .62) / period; b = (X - Y * .62) / period
            plate = ((np.floor(a) + np.floor(b)) % 2).astype(np.float32)
            line = 1 - ss(.02, .07, np.minimum(np.abs(a - np.round(a)), np.abs(b - np.round(b))))
        P3 = np.stack([X, Y, np.zeros_like(X)], -1).astype(np.float32)
        worn = ss(.38, .62, fbm(P3 * .045, 3, seed=seed)) * (.75 + .25 * value(P3 * .6, seed + 1))
        fig = gaussian_filter((self.height > .04).astype(np.float32) + self.hole + self.glass, 1.1 * self.ppm)
        free = (1 - ss(.04, .3, fig)) * worn
        self.height += free * (.06 + .1 * plate)
        self.polish += free * (.08 + .14 * plate)
        self.cut = np.maximum(self.cut, free * line * .75); self.cv.cut = self.cut

    # ----------------------------------------------------------------- primitives
    def _sd(self, contour):
        win = self.cv._window(contour, 2.)
        if win is None: return None, None
        u0, v0, u1, v1 = win
        x, y = np.meshgrid(self.cv.xs[u0:u1], self.cv.ys[v0:v1])
        mask = _inside(contour, np.column_stack((x.ravel(), y.ravel()))).reshape(x.shape)
        d = (distance_transform_edt(mask) - distance_transform_edt(~mask)) / self.ppm
        return np.s_[v0:v1, u0:u1], d.astype(np.float32)

    def shape(self, contour, h, polish, ramp=2.2, layer=None, amount=1.0, carve=False):
        win, d = self._sd(contour)
        if win is None: return
        cov = ss(-.15, .45, d); form = ss(0, ramp, d)
        if carve:   # cut the shape down into what is there (chips, hollows)
            self.height[win] = lerp(self.height[win], self.height[win] * (1 - amount) + h * form, cov)
        else:
            self.height[win] = lerp(self.height[win], h * (.32 + .68 * form), cov)
            self.polish[win] = lerp(self.polish[win], polish * (.35 + .65 * form), cov)
            self.hole[win] *= 1 - cov
            self.cut[win] *= 1 - cov
        if layer:
            g = getattr(self, layer); g[win] = np.maximum(g[win], cov * amount)
        return win, cov

    def hole_shape(self, contour, soft=.25):
        win, d = self._sd(contour)
        if win is None: return
        cov = ss(-soft, soft, d)
        self.hole[win] = np.maximum(self.hole[win], cov)
        self.height[win] = lerp(self.height[win], -.25, cov)
        self.polish[win] *= 1 - cov

    def rstroke(self, pts, widths, h, polish, layer=None):
        pts = np.asarray(pts, np.float32); widths = np.broadcast_to(np.asarray(widths, np.float32), (len(pts),))
        win = self.cv._window(pts, float(widths.max()) + .3)
        if win is None: return
        x0, y0, x1, y1 = win; d = self.cv._dist(pts, widths, win); r = np.s_[y0:y1, x0:x1]
        cov = ss(-.12, .30, d); form = ss(0, np.maximum(widths.max(), .4), d)
        self.height[r] = np.maximum(self.height[r] * (1 - cov) + 0, lerp(self.height[r], h * (.45 + .55 * form), cov))
        self.polish[r] = lerp(self.polish[r], polish * (.4 + .6 * form), cov)
        self.hole[r] *= 1 - cov
        if layer:
            g = getattr(self, layer); g[r] = np.maximum(g[r], cov)

    def line(self, pts, half, layer='cut'):
        self.cv.line(np.asarray(pts, np.float32), half, layer)

    def dot(self, c, r, h, polish, layer=None):
        self.rstroke([c, (c[0] + 1e-3, c[1])], [r, r], h, polish, layer)

    def finish(self):
        if self.field is not None: self._ground()
        clear = ss(.15, .9, self.panel) * (1 - self.border) * (1 - self.channel) * ss(2.9, 3.6, self.inset)
        for k in self.LAYERS: getattr(self, k)[:] *= clear
        glow = gaussian_filter(self.amber, 2.2 * self.ppm / 8)
        self.halo = np.clip(glow * 1.6, 0, 1) * (1 - self.amber) * clear
        return self

    def sample(self, u, v, layer):
        return self.cv.sample(u, v, layer)


class Pose:
    def __init__(self, center, scale, angle=0.0, facing=1):
        a = np.radians(angle); self.R = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
        self.c = np.asarray(center, float); self.s = scale; self.f = facing

    def __call__(self, pts):
        p = np.asarray(pts, float) * (self.f, 1) * self.s
        return p @ self.R + self.c


# =============================================================================================== motifs
HORSE = [(-20, 6), (-15, 9), (-7, 7.6), (0, 11), (3.5, 16), (6.5, 21.5), (9.4, 26.2), (11, 27.8), (10.6, 31.2), (12.8, 28.6), (15, 27.4),
         (19, 24.2), (23, 20.4), (25.6, 17.8), (26.8, 15.8), (25.9, 14.3), (21.6, 14.6), (24.8, 11.8), (23.8, 10.2), (19.6, 11.2),
         (15.8, 14.4), (13.4, 13.6), (13.0, 9), (13.6, 4.4), (14.2, 1.6), (17, .8), (21.4, -.6), (22.6, -3.2), (20.8, -7.6), (18.6, -7.2),
         (20.0, -3.6), (16.0, -2.6), (13.6, -3.6), (14.6, -9.0), (13.2, -12.6), (10.6, -13.2), (10.4, -11.4), (11.6, -9.0), (10.0, -4.2),
         (3, -3.4), (-7, -3.2), (-11, -4.4), (-14.8, -9.6), (-19.6, -14.4), (-23.4, -16.2), (-25.2, -15.2), (-24.2, -13.4), (-20.6, -11.0),
         (-18.2, -6.8), (-20.4, -2.6), (-22.6, 1.2), (-22.4, 4.4)]
SADDLE = [(-10, 7.0), (-7.4, 10.6), (-2, 9.2), (2.6, 11.4), (4.0, 9.2), (2.6, 3.8), (-1, 2.4), (-8.4, 2.8)]
TAIL = ([(-21.6, 4.6), (-26.5, 1.5), (-29.5, -4.5), (-30.0, -10.5), (-28.0, -14.5)], [(-21.4, 3.0), (-25, -2.5), (-26.2, -8.6), (-25.0, -12.8)])
MANE = [[(9.0, 27.0), (5.6, 23.8), (2.6, 23.2)], [(8.0, 23.4), (4.6, 20.2), (1.0, 19.4)], [(5.8, 19.2), (2.4, 16.2), (-1.0, 15.6)],
        [(3.2, 15.0), (.2, 12.4), (-3.0, 12.2)]]
def _rot(pts, pivot, deg):
    a = np.radians(deg); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return (np.asarray(pts, float) - pivot) @ R.T + pivot


HEAD_PIVOT, HEAD_TURN = np.array([9.0, 18.0]), 34.0


def head(pts):
    """Throws the head back: the screaming pose."""
    return _rot(pts, HEAD_PIVOT, HEAD_TURN)


_h = np.array(HORSE, float)
_jaw = _rot(_h[17:20], np.array([21.6, 14.6]), -14.0)
_h[17:20] = _jaw
_h[7:22] = head(_h[7:22])
HORSE = [tuple(q) for q in _h]


FACE = [(0, 13.5), (6.5, 12.6), (10.8, 9.6), (12.6, 5), (13.2, 1.6), (16.2, -.6), (12.6, -2.4), (10.6, -7), (7, -11.6), (3, -14.8), (0, -16.2),
        (-3, -14.8), (-7, -11.6), (-10.6, -7), (-12.6, -2.4), (-16.2, -.6), (-13.2, 1.6), (-12.6, 5), (-10.8, 9.6), (-6.5, 12.6)]
CAP = [(-12.5, 10.6), (-15.5, 14.4), (-19.5, 18.6), (-24.2, 20.4), (-20.2, 22.6), (-14, 21.4), (-8.4, 23.4), (-3.4, 27.8), (0, 31.6), (3.4, 27.8),
       (8.4, 23.4), (14, 21.4), (20.2, 22.6), (24.2, 20.4), (19.5, 18.6), (15.5, 14.4), (12.5, 10.6), (0, 12.4)]
EYE = [(-9.6, 2.6), (-7.2, 4.9), (-4.2, 5.5), (-1.6, 4.0), (-2.2, 2.0), (-5.2, 1.4), (-8.0, 1.4)]
MOUTH = [(-8.6, -4.4), (-5, -6.4), (0, -7.0), (5, -6.4), (8.6, -4.4), (6.6, -8.8), (3, -11.4), (0, -12.0), (-3, -11.4), (-6.6, -8.8)]


def horse(p, pose, broken=False, seed=0):
    """A carousel horse thrown back screaming. Returns the panel points where its pole enters and leaves."""
    rng = np.random.default_rng(seed)
    for t in TAIL:
        pts = pose(smooth_path(t))
        p.rstroke(pts, np.linspace(1.5, .45, len(pts)) * pose.s, .62, .55)
    p.shape(pose(smooth_path(HORSE, True, .6)), 1.0, .92, ramp=2.6 * pose.s)
    for m in MANE:
        pts = pose(smooth_path(m))
        p.rstroke(pts, np.linspace(1.25, .4, len(pts)) * pose.s, 1.12, 1.0)
    p.shape(pose(smooth_path(SADDLE, True, .6)), 1.18, .78, ramp=1.2, layer='red', amount=.85)
    p.line(pose(smooth_path(SADDLE, True, .6)), .32 * pose.s)
    # bridle and a bit ring (brass), then the empty eye, flared nostril and the open screaming mouth
    p.line(pose(head([(21.2, 14.8), (17.6, 20.2), (13.6, 26.8)])), .3 * pose.s)
    p.line(pose(head([(21.2, 14.8), (25.0, 19.2)])), .28 * pose.s)
    p.dot(pose(head([(21.0, 14.4)]))[0], 1.05 * pose.s, 1.15, .9, 'brassy')
    p.hole_shape(pose(smooth_path(head([(14.2, 23.4), (15.6, 24.9), (17.6, 24.4), (16.6, 22.6)]), True, .3)))
    p.hole_shape(pose(smooth_path(head([(24.2, 17.2), (25.4, 18.0), (25.9, 16.8), (24.9, 16.4)]), True, .3)), .2)
    p.hole_shape(pose(smooth_path(head([(20.6, 14.9), (25.0, 14.6), (23.6, 11.6), (20.8, 13.0)]), True, .3)), .2)
    for a, b in (((-14, -6.0), (-12.2, 1.8)), ((12.0, 2.6), (12.4, 9.6)), ((4.0, -2.6), (6.0, 3.0))):   # muscle and leg lines
        p.line(pose(smooth_path([a, ((a[0] + b[0]) / 2 + .8, (a[1] + b[1]) / 2), b])), .26 * pose.s)
    for k in range(3):   # cracks in the old carved body
        x0 = rng.uniform(-16, 6); y0 = rng.uniform(-1, 7)
        pts = [(x0, y0)]
        for _ in range(4):
            pts.append((pts[-1][0] + rng.uniform(1.4, 3.2), pts[-1][1] + rng.uniform(-2.2, 1.6)))
        p.line(pose(pts), .24 * pose.s)
    if broken:   # the raised foreleg snapped off at the knee: a carved hollow and a splintered stump
        stump = pose(smooth_path([(19.6, -1.2), (24.0, -1.4), (25.0, -4.0), (22.0, -6.2), (19.4, -4.2)], True, .4))
        p.shape(stump, .34, .2, carve=True, amount=.75)
        p.line(pose([(20.4, -1.6), (21.6, -3.2), (21.0, -4.6), (22.6, -5.6)]), .3 * pose.s)
    return pose([(-1.5, 12.0)])[0], pose([(-1.5, -3.6)])[0]


def pole(p, x, y0, y1, pierce=(), seed=0, snapped=None):
    """A brass carousel pole, its twist modelled as a raised spiral, with split marks where it runs through a horse."""
    top = y1 if snapped is None else snapped
    ys = np.linspace(y0, top, max(4, int((top - y0) / .6)))
    p.rstroke(np.column_stack((np.full_like(ys, x), ys)), 1.6, .78, .85, 'brassy')
    # twist: short oblique raised strands (different phase every 4.8 mm) give a rope look, not a row of marks
    for k, yy in enumerate(np.arange(y0 + 2.0, top - 1.5, 4.8)):
        p.rstroke([(x - 1.5, yy - 1.0), (x + 1.5, yy + 1.4)], .55, .96, .95, 'brassy')
    for c in pierce:
        rng = np.random.default_rng(int(seed + c[1] * 13))
        for a in rng.uniform(0, 2 * np.pi, 4):
            L = rng.uniform(2.4, 4.6); d = np.array([np.cos(a), np.sin(a)])
            p.line([c + d * 1.9, c + d * (1.9 + L * .55) + d[::-1] * (.6, -.6), c + d * (1.9 + L)], .22)
    if snapped is not None:   # jagged break with a bent splinter
        p.rstroke([(x - 1.6, top), (x - .4, top + 2.6), (x + .6, top + .8), (x + 1.7, top + 3.2)], .6, .8, .7, 'brassy')


def mask(p, pose, crack=1, seed=0):
    rng = np.random.default_rng(seed)
    p.shape(pose(smooth_path(CAP, True, .6)), .74, .62, ramp=2.0 * pose.s)
    for c in ((-25.2, 19.8), (0.0, 33.0), (25.2, 19.8)):
        cc = pose([c])[0]; p.dot(cc, 2.1 * pose.s, 1.0, .95, 'brassy'); p.line([cc - (1.1 * pose.s, 0), cc + (1.1 * pose.s, 0)], .22 * pose.s)
    p.line(pose(smooth_path([(-12, 11.6), (-6, 12.2), (0, 12.6), (6, 12.2), (12, 11.6)])), .38 * pose.s)
    win, cov = p.shape(pose(smooth_path(FACE, True, .5)), 1.05, .96, ramp=3.4 * pose.s)
    # harlequin lozenges: faint incised diagonals, every other lozenge carrying a ghost of oxblood enamel
    X, Y = np.meshgrid(p.cv.xs[win[1]], p.cv.ys[win[0]])
    loc = (np.stack([X, Y], -1) - pose.c) @ pose.R.T / pose.s * (pose.f, 1)
    a = (loc[..., 0] * 1.0 + loc[..., 1] * .72) / 6.4; b = (loc[..., 0] * 1.0 - loc[..., 1] * .72) / 6.4
    lines = np.minimum(np.abs(a - np.round(a)), np.abs(b - np.round(b)))
    check = ((np.floor(a) + np.floor(b)) % 2 == 0)
    inner = cov * ss(.25, .9, (1 - np.maximum(np.abs(loc[..., 0]) / 15.5, np.abs(loc[..., 1] + 1.4) / 15.0)))
    p.cut[win] = np.maximum(p.cut[win], (1 - ss(.025, .07, lines)) * inner * .7)
    p.red[win] = np.maximum(p.red[win], check * inner * .9)
    p.bone[win] = np.maximum(p.bone[win], (1 - check) * inner * .45)
    p.height[win] += (check - .5) * .1 * inner
    for side in (1, -1):
        p.hole_shape(pose(smooth_path(np.asarray(EYE) * (side, 1), True, .3)))
        tear = [(-5.6 * side, 1.4), (-6.2 * side, -1.0), (-5.8 * side, -2.6)]
        p.line(pose(tear), .3 * pose.s)
    p.hole_shape(pose(smooth_path(MOUTH, True, .3)))
    for (u, v), r in (((-3.6, -7.2), 1.25), ((.6, -7.5), 1.55), ((4.6, -7.0), 1.05)):
        p.dot(pose([(u, v)])[0], r * pose.s, .86, .8)
    # the crack and a chipped brow
    cr = [(8.5 * crack, 12.8), (6.2 * crack, 8.6), (7.4 * crack, 5.8), (4.6 * crack, 1.0), (5.8 * crack, -3.0), (2.6 * crack, -9.4), (3.8 * crack, -14.8)]
    p.line(pose(cr), .42 * pose.s)
    p.shape(pose(smooth_path([(4.8 * crack, 13.0), (9.8 * crack, 10.6), (7.6 * crack, 8.8), (5.2 * crack, 10.2)], True, .3)), .55, .2, carve=True, amount=.6)
    for _ in range(2):
        u0 = rng.uniform(-9, 9); v0 = rng.uniform(-12, 8)
        p.line(pose([(u0, v0), (u0 + rng.uniform(-2, 2), v0 - rng.uniform(1.5, 3)), (u0 + rng.uniform(-2.5, 2.5), v0 - rng.uniform(3, 5))]), .2 * pose.s)


def bulb(p, at, r, lit, broken, down=(0, -1)):
    at = np.asarray(at, float); down = np.asarray(down, float); down /= np.linalg.norm(down)
    cap = at + down * 1.0; c = at + down * (1.4 + r)
    p.rstroke([at, cap], [.9, 1.05], 1.05, .95, 'brassy')
    if broken:
        p.rstroke([cap, cap + down * 1.6 + down[::-1] * (.8, -.8)], [.7, .3], .9, .5, 'glass')
        p.rstroke([cap, cap + down * 1.2 - down[::-1] * (.9, -.9)], [.6, .25], .85, .5, 'glass')
        return
    p.rstroke([cap, c], [.75, r], 1.0, .9, 'amber' if lit else 'glass')


def catenary(a, b, sag, n=60, axis=(0, 1)):
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, n)[:, None]
    return a + (b - a) * t - np.asarray(axis, float) * sag * 4 * t * (1 - t)


def bulb_string(p, hooks, sags, seed, lit_every=(4, 9), r=(1.7, 2.3), down=None, start_lit=2, axis=(0, 1)):
    """Wire swagged between hooks, bulbs at uneven spacing; some missing, some broken, a few still lit."""
    rng = np.random.default_rng(seed); next_lit = start_lit; k = 0
    for i in range(len(hooks) - 1):
        path = catenary(hooks[i], hooks[i + 1], sags[i], axis=axis)
        p.rstroke(path, .55, .74, .7)
        p.dot(hooks[i], 1.3, 1.05, .95, 'brassy')
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        s = rng.uniform(3.0, 6.0)
        while s < L[-1] - 2.5:
            j = np.searchsorted(L, s); at = path[min(j, len(path) - 1)]
            k += 1
            if rng.uniform() > .12:
                lit = k == next_lit
                if lit: next_lit = k + int(rng.integers(*lit_every))
                bulb(p, at, rng.uniform(*r), lit, rng.uniform() < .18 and not lit, down if down is not None else (rng.uniform(-.25, .25), -1))
            s += rng.uniform(6.0, 11.5)
    p.dot(hooks[-1], 1.3, 1.05, .95, 'brassy')


def canopy(p, x0, x1, y_eave, rise, seed, break_right=True):
    """A fragment of carousel roof: a low cone with radiating ribs, a scalloped valance and a torn blank pennant."""
    rng = np.random.default_rng(seed); xm = (x0 + x1) / 2; apex = (xm, y_eave + rise)
    xs = np.linspace(x0, x1, 14)
    br = x1 - (x1 - x0) * .18 if break_right else x1
    roof = [(x0, y_eave), apex, (br, y_eave + rise * (x1 - br) / (x1 - xm) + 1.5)]
    jag = [(br - rng.uniform(1, 4), y_eave + rng.uniform(-1, 3)) for _ in range(3)]
    p.shape(np.array(roof + jag + [(br - 6, y_eave)], float), .82, .7, ramp=1.6)
    for k in range(1, 8):   # ribs from the apex
        x = x0 + (br - x0) * k / 8
        p.line([apex, (x, y_eave + .6)], .26)
    p.rstroke([apex, (apex[0], apex[1] + 3.4)], [.8, .4], 1.0, .9, 'brassy')
    # valance: scallops of uneven width, broken short at the torn end
    x = x0; yv = y_eave
    while x < br - 3:
        w = rng.uniform(5.0, 8.0); w = min(w, br - x)
        th = np.linspace(0, np.pi, 9); cx = x + w / 2
        arc = np.column_stack((cx - np.cos(th) * w / 2, yv - np.sin(th) * rng.uniform(2.4, 3.4)))
        p.shape(np.vstack([[(x, yv + .8)], arc, [(x + w, yv + .8)]]), .95, .82, ramp=.9, layer='bone', amount=.7)
        x += w
    p.rstroke([(x0, y_eave + .5), (br - 2, y_eave + .5)], .7, 1.0, .9)
    # a torn blank pennant hanging from the broken eave
    pen = [(br - 4, y_eave), (br + 3.5, y_eave - 1.0), (br + 2.0, y_eave - 7.5), (br + .4, y_eave - 5.6), (br - 1.6, y_eave - 9.0), (br - 3.2, y_eave - 4.8)]
    p.shape(np.array(pen), .7, .55, ramp=.8, layer='red', amount=.8)
    return apex


# =============================================================================================== panel layouts
def receiver_right():
    p = Panel(228, 51); p.ground('fan', 81, (114, -70), np.radians(3.1))
    apex = canopy(p, 5, 92, 37.5, 8.5, 11)
    bulb_string(p, [(10, 33.6), (33, 34.2), (60, 33.4), (88, 34.0)], [4.5, 5.6, 4.0], seed=3, down=(0, -1))
    bulb_string(p, [(96, 45.0), (128, 44.4), (163, 45.4), (198, 44.6), (223, 45.2)], [6.0, 5.2, 7.0, 4.6], seed=5, start_lit=3)
    a1, b1 = horse(p, Pose((52, 14.5), .66, 8, 1), seed=1)
    pole(p, a1[0], 3.2, 37.0, pierce=(a1, b1), seed=1)
    a2, b2 = horse(p, Pose((140, 16.0), .64, -14, 1), broken=True, seed=2)
    pole(p, a2[0], 3.2, 48.0, pierce=(a2, b2), seed=2, snapped=34.0)
    mask(p, Pose((200, 21.5), .68, -8, 1), crack=1, seed=4)
    return p.finish()


def receiver_left():
    p = Panel(228, 51); p.ground('fan', 82, (114, -70), np.radians(3.1))   # viewer coordinates from the left: u grows towards the stock
    mask(p, Pose((26, 21.0), .72, 10, 1), crack=-1, seed=7)
    a1, b1 = horse(p, Pose((96, 15.5), .66, 10, -1), seed=8)
    pole(p, a1[0], 3.2, 48.0, pierce=(a1, b1), seed=8)
    canopy(p, 132, 222, 37.5, 8.5, 9, break_right=False)
    bulb_string(p, [(136, 33.6), (160, 33.2), (190, 34.0), (218, 33.4)], [5.2, 4.2, 5.8], seed=12, down=(0, -1), start_lit=4)
    bulb_string(p, [(6, 45.2), (40, 44.4), (72, 45.4), (118, 44.6)], [5.0, 6.4, 7.2], seed=13, start_lit=2)
    mask(p, Pose((176, 15.0), .5, -18, 1), crack=1, seed=14)
    return p.finish()


def front_right():
    p = Panel(55, 51); p.ground('lattice', 83, period=9.0)
    mask(p, Pose((27.5, 22.0), .84, 6, 1), crack=-1, seed=21)
    bulb_string(p, [(5, 45.0), (28, 44.0), (50, 45.2)], [4.0, 4.6], seed=22, start_lit=2)
    return p.finish()


def front_left():
    p = Panel(55, 51); p.ground('lattice', 84, period=9.0)
    a, b = horse(p, Pose((28.0, 17.0), .7, 12, -1), seed=31)
    pole(p, a[0], 3.2, 48.0, pierce=(a, b), seed=31)
    return p.finish()


def banner(p, cx, cy, w, h, seed):
    """A torn blank banner: a waving ribbon with forked tails and a rip through it. Never any lettering."""
    rng = np.random.default_rng(seed)
    t = np.linspace(-1, 1, 24)
    wave = np.sin(t * 2.6 + .4) * h * .18
    top = np.column_stack((cx + t * w / 2, cy + h / 2 + wave)); bot = np.column_stack((cx + t * w / 2, cy - h / 2 + wave))[::-1]
    forkL = [(cx - w / 2 - h * .8, cy + h * .45 + wave[0]), (cx - w / 2 - h * .25, cy + wave[0]), (cx - w / 2 - h * .8, cy - h * .45 + wave[0])]
    forkR = [(cx + w / 2 + h * .8, cy - h * .45 + wave[-1]), (cx + w / 2 + h * .3, cy + wave[-1]), (cx + w / 2 + h * .8, cy + h * .45 + wave[-1])]
    poly = np.vstack([top, forkR[::-1], bot, forkL[::-1]])
    p.shape(poly, .8, .6, ramp=1.2, layer='bone', amount=.75)
    rip_x = cx + w * rng.uniform(.1, .25)
    p.shape(np.array([(rip_x - 1.5, cy + h / 2 + 2), (rip_x + 2.6, cy + .5), (rip_x + .6, cy - 1.2), (rip_x + 3.6, cy - h / 2 - 2), (rip_x - 2.4, cy - h / 2 - 2),
                      (rip_x - .4, cy - .6), (rip_x - 3.0, cy + 1.2)]), -.2, 0, carve=True, amount=1.0)
    for k in (-1, 1):   # the cords it hangs from
        p.line([(cx + k * w * .42, cy + h / 2 + wave[0 if k < 0 else -1] * .3), (cx + k * w * .5, cy + h / 2 + 6)], .3)


def mid(side):
    p = Panel(96, 23, radius=3.5)
    banner(p, 48 + (4 if side == 'l' else -4), 8.6, 44, 6.6, 71 if side == 'l' else 72)
    bulb_string(p, [(6, 17.4), (30, 17.8), (66, 17.2), (90, 17.6)], [2.0, 2.6, 2.0], seed=73 if side == 'l' else 74, r=(1.3, 1.6), start_lit=3)
    return p.finish()


def cover_top():
    p = Panel(31, 250, radius=5); p.ground('lattice', 85, period=8.0)   # u = x + 15.5, v = z + 214: up is towards the muzzle
    mask(p, Pose((15.5, 50.0), .43, 0, 1), crack=1, seed=41)
    mask(p, Pose((15.5, 183.0), .43, 4, 1), crack=-1, seed=42)
    for k, (edge, down, sg) in enumerate(((5.0, (1, 0), -1), (26.0, (-1, 0), 1))):
        for g, run in enumerate(((6, 21, 36), (76, 101, 124, 164), (206, 226, 244))):
            hooks = [(edge, v + (2.0 if (k + g) % 2 else 0)) for v in run]
            sags = [sg * min(3.6, (b[1] - a[1]) * .12) for a, b in zip(hooks, hooks[1:])]
            bulb_string(p, hooks, sags, seed=43 + 5 * k + g, down=down, r=(1.4, 1.8), start_lit=2 + k + g, axis=(1, 0))
    return p.finish()


def box_side():
    p = Panel(88, 82, radius=6); p.ground('fan', 86, (44, -40), np.radians(4.2))   # viewer coordinates from the left: u grows towards the rear
    canopy(p, 6, 82, 63, 11.0, 51, break_right=True)
    bulb_string(p, [(8, 58.5), (30, 58.0), (52, 59.0), (80, 58.2)], [4.0, 5.0, 4.6], seed=52, down=(0, -1), start_lit=2)
    a, b = horse(p, Pose((44, 27.0), 1.12, 16, -1), seed=53)
    pole(p, a[0], 3.2, 58.0, pierce=(a, b), seed=53)
    return p.finish()


def shroud_canvas():
    """The heat shroud, unrolled: u = z - SHROUD_Z0, v = arc length from the right edge over the top to the left."""
    w = M.SHROUD_Z[1] - M.SHROUD_Z[0]; h = SHROUD_ARC
    p = Panel(w, h, radius=3, outline=E.rect_path(-5, -5, w + 5, h + 5, 1))
    rng = np.random.default_rng(61)
    for side, v in (('r', 30.0), ('l', h - 30.0)):
        zs = np.r_[8, np.cumsum(rng.uniform(34, 58, 8)) + 8]; zs = zs[zs < w - 8]; zs = np.r_[zs, w - 8]
        hooks = [(z, v + rng.uniform(-2.0, 2.0)) for z in zs]
        down = (0, -1) if side == 'r' else (0, 1)
        sg = 1 if side == 'r' else -1
        bulb_string(p, hooks, [sg * min(rng.uniform(4.0, 7.5), .2 * (b[0] - a[0])) for a, b in zip(hooks, hooks[1:])], seed=62 if side == 'r' else 63, down=down, start_lit=3)
    p.panel[:] = 1; p.border[:] = 0; p.channel[:] = 0; p.inset[:] = 99
    return p.finish()


SHROUD_ARC = 112.0


def shroud_uv(x, y, z):
    ang = np.arctan2((y - M.HG_CY) / M.HG_HH, x / M.HG_HW)          # 0 at the right side, pi/2 on top
    return z - M.SHROUD_Z[0], (ang - np.radians(18)) / np.radians(144) * SHROUD_ARC


PANELS = {'mr': lambda: mid('r'), 'ml': lambda: mid('l'), 'rr': receiver_right, 'rl': receiver_left, 'fr': front_right, 'fl': front_left, 'c': cover_top, 'b': box_side, 's': shroud_canvas}


@lru_cache(maxsize=None)
def panel(key):
    return PANELS[key]()


# =============================================================================================== finishes
def steel_base(ctx, tone, seed, wear=1.0):
    p = ctx.P
    grime = fbm(p * .035, 3, seed=seed)
    oil = fbm(p * .014, 3, seed=seed + 3)
    grain = value(p * (.7, .8, .55), seed + 9)
    cvx = gaussian_filter(ctx.cvx, 1.3 * ctx.ss)
    runs = ss(.35, .7, fbm(p * .02, 2, seed=seed + 17))
    edges = ss(.016, .06, cvx) * (.35 + .65 * runs) * wear
    cavity = 1 - ss(.45, .9, ctx.ao)
    pit = ss(.6, .84, grain) * ss(.55, .8, grime)
    corrosion = ss(.58, .8, grime) * (.2 + .7 * cavity + .25 * edges)
    a = mix(tone, SHADOW, .38 * cavity)
    a = mix(a, SOOT_LIFT, .35 * oil * (1 - cavity))
    a = mix(a, RUST, .62 * corrosion)
    a = mix(a, RUST_HI, .25 * corrosion * ss(.6, .9, grain))
    a = mix(a, EDGE, .55 * edges)
    a *= (.86 + .2 * oil + .1 * grain)[..., None]
    gloss = .24 + .1 * oil + .16 * edges - .14 * pit - .08 * cavity - .1 * corrosion
    depth = .01 * (grain - .5) - .1 * pit - .03 * corrosion
    return a, gloss, depth, grime, oil


def brass(ctx, seed=7):
    a, gloss, depth, grime, oil = steel_base(ctx, BRASS, seed)
    cavity = 1 - ss(.45, .9, ctx.ao)
    patina = ss(.45, .72, grime) * (.5 + .5 * cavity)
    cvx = gaussian_filter(ctx.cvx, 1.3 * ctx.ss); rub = ss(.015, .05, cvx)
    a = mix(mix(BRASS_DARK, BRASS, .35 + .45 * oil + .35 * rub), VERDIGRIS, .55 * patina)
    return a, .46 + .2 * rub - .2 * patina, depth - .05 * patina


def enamel(ctx, a, gloss, depth, along, across, seed, hand=None):
    """Diagonal oxblood / bone carnival bands, faded, flaking and chipped to rust at the edges. along/across in mm."""
    p = ctx.P
    warp = 13.0 * fbm(p * .009, 2, seed=seed) + 4.0 * fbm(p * .04, 2, seed=seed + 13)
    phase = (along + .85 * across + warp) / 34.0
    q = phase / 2; fq = q - np.floor(q)
    split = .5 + .34 * (fbm(p * .006, 2, seed=seed + 21) - .5)   # band widths wander: hand-painted, not a barber pole
    which = (fq > split).astype(np.float32)
    seam = ss(.0, .07, np.minimum(np.minimum(fq, np.abs(fq - split)), 1 - fq))
    paint_col = mix(OXBLOOD, BONE, which)
    fade = fbm(p * .03, 3, seed=seed + 1)
    paint_col = mix(paint_col, mix(OXBLOOD_FADE, BONE_DIRT, which), .3 + .5 * ss(.35, .75, fade))
    paint_col = mix(paint_col, SHADOW, .22 * ss(.5, .8, fbm(p * .05, 3, seed=seed + 11)))
    paint_col *= (.9 + .12 * value(p * (.35, .5, .2), seed + 2))[..., None]
    cvx = gaussian_filter(ctx.cvx, 1.3 * ctx.ss)
    flake_n = fbm(p * .05, 4, seed=seed + 3)
    chips = ss(.57, .61, flake_n * .7 + .5 * ss(.01, .045, cvx) + .15 * value(p * .5, seed + 4))
    if hand is not None: chips = np.maximum(chips, hand * ss(.42, .55, flake_n))
    big = ss(.665, .695, fbm(p * .028, 4, seed=seed + 5) + .08 * ss(.012, .05, cvx))   # patches gone, breaking the bands
    gone = np.clip(np.maximum(chips, big), 0, 1)
    rim = ss(.0, .5, gone) * (1 - ss(.5, 1.0, gone))
    rusty = ss(.4, .7, fbm(p * .08, 3, seed=seed + 9))
    under = mix(mix(PRIMER, RUST, .45 + .4 * rusty), a, .35 * ss(.012, .05, cvx))
    smoke = ss(.38, .6, fbm(p * .011, 3, seed=seed + 31)) * (.6 + .4 * fbm(p * .07, 2, seed=seed + 32))   # fire-blackened
    paint_col = mix(paint_col, SHADOW * .8, .62 * smoke)
    runs = ss(.62, .82, value(p * (.55, .035, .55), seed + 33)) * ss(.35, .65, fbm(p * .02, 2, seed=seed + 34))   # rust runs down
    paint_col = mix(paint_col, mix(RUST, RUST_HI, .3), .55 * runs)
    out = mix(paint_col, under, gone)
    out = mix(out, RUST, .35 * rim)
    out = mix(out, SHADOW, .25 * (1 - seam) * (1 - gone))
    craze = 1 - ss(.0, .06, np.abs(value(p * (.9, .9, .4), seed + 7) - .5))
    out = mix(out, SHADOW, .18 * craze * (1 - gone))
    g = lerp(.34 + .1 * fade, gloss, gone)
    d = depth + .05 * (1 - gone) - .03 * rim
    return out, g, d


def relief(ctx, a, gloss, depth, key, u, v, grime, oil, weight=1.0):
    pnl = panel(key)
    ht, sh, cut, hole, amber, glass, red, bone, brassy, rim, groove, halo = [
        pnl.sample(u, v, getattr(pnl, f)) * weight for f in ('height', 'polish', 'cut', 'hole', 'amber', 'glass', 'red', 'bone', 'brassy', 'border', 'channel', 'halo')]
    grit = value(ctx.P * .9, seed=321)
    patches = fbm(ctx.P * .21, 3, seed=115)
    tarnish = ss(.42, .75, .5 * grime + .55 * patches + .1 * (grit - .5))
    body = ss(.05, .4, ht)
    shoulder = ss(.08, .35, ht) * (1 - ss(.55, .9, ht))
    ground = weight * (1 - body)
    rubbed = mix(RELIEF_DARK, RELIEF_BRIGHT, np.clip(.25 + .55 * sh - .35 * tarnish + .12 * oil, 0, 1))
    a = mix(a, SHADOW * (.6 + .3 * grit + .3 * patches)[..., None], .9 * ground)
    a = mix(a, RUST, .25 * ground * ss(.55, .8, patches))
    a = mix(a, rubbed, body)
    a = mix(a, RELIEF_BRIGHT, .35 * shoulder * (.5 + .5 * grit))
    a = mix(a, mix(BRASS, BRASS_DARK, .5 * tarnish), .85 * brassy * body)
    a = mix(a, mix(OXBLOOD, OXBLOOD_FADE, .4 * grit), .8 * red * body * ss(.35, .6, patches + .3))
    a = mix(a, BONE, .7 * bone * body)
    a = mix(a, mix(BRASS, VERDIGRIS, .6 * tarnish), .9 * rim)
    a = mix(a, SHADOW, .85 * groove + .75 * cut + .95 * hole)
    a = mix(a, GLASS, .9 * glass)
    a = mix(a, AMBER, np.clip(amber, 0, 1))
    a = mix(a, AMBER_CORE, .55 * ss(.6, 1.0, amber) * ss(.6, .95, ht))
    a = mix(a, srgb('#6b4a22'), .5 * halo * ground)
    gloss = lerp(gloss, .22 + .32 * sh - .12 * tarnish, weight)
    gloss = lerp(gloss, .55, np.maximum(rim, brassy * body) * .8)
    gloss = lerp(gloss, .78, np.maximum(np.clip(amber, 0, 1), glass))
    gloss = gloss * (1 - .7 * hole)
    depth = depth + 1.0 * ht + .3 * rim - .25 * groove - .22 * cut - .3 * hole - .2 * ground
    return a, gloss, depth


def grip_finish(ctx):
    p = ctx.P
    swirl = fbm(p * (.06, .03, .06), 4, seed=91)
    a = mix(BAKELITE, BAKELITE_HI, .2 + .5 * ss(.45, .8, swirl))
    cvx = gaussian_filter(ctx.cvx, 1.3 * ctx.ss)
    rub = ss(.01, .05, cvx)
    a = mix(a, BAKELITE_HI * 1.3, .35 * rub)
    # finger grooves: a rough stippled band where the hand sits
    stip = value(p * 1.3, 93)
    band = ss(-140, -120, p[..., 1]) * (1 - ss(-52, -40, p[..., 1]))
    a = mix(a, SHADOW, .25 * band * ss(.55, .8, stip))
    return a, .5 + .15 * rub - .15 * band, .04 * band * (stip - .5) - .02


def paint(ctx):
    m = ctx.chart.material; n = ctx.N
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    a, gloss, depth, grime, oil = steel_base(ctx, SOOT, 269)
    if m in ('brass', 'knob'):
        a, gloss, depth = brass(ctx)
        if m == 'knob':   # a rubbed band where the fingers pull
            mid = 1 - ss(6, 10, np.abs(x - 44.8))
            a = mix(a, BRASS * 1.15, .35 * mid); gloss = gloss + .1 * mid
    elif m == 'enamel':
        if ctx.chart.name.startswith('stock'):
            a, gloss, depth = enamel(ctx, a, gloss, depth, -z, y, 401, hand=ss(30, 55, y) * ss(-400, -340, z) * 0)
        else:
            hand = (1 - ss(-6, 14, y)) * np.exp(-((z - 360) / 70) ** 2)
            a, gloss, depth = enamel(ctx, a, gloss, depth, z, y * np.sign(x + 1e-3), 402, hand=hand)
    elif m == 'grip':
        if ctx.chart.name.startswith('carry'):
            a, gloss, depth = grip_finish(ctx)
        else:
            a, gloss, depth = grip_finish(ctx)
    elif m == 'rubber':
        a = mix(srgb('#141414'), srgb('#262422'), .3 * grime)
        gloss = .15 + 0 * y; depth = .03 * np.sin(y * .9) * ss(.3, .9, np.abs(n[..., 2]))
    elif m == 'barrel':
        heat = ss(560, 880, z)
        a = mix(a, srgb('#2a2540'), .25 * heat * ss(.4, .8, fbm(ctx.P * .02, 2, seed=5)))
        gloss = gloss + .04
    elif m == 'tray':
        a = mix(EDGE * .8, SOOT, .45 + .3 * grime); gloss = .36 + .1 * oil
    elif m in ('rec_in', 'cavity', 'bolt'):
        a = mix(a, SHADOW, .6 if m == 'rec_in' else .8 if m == 'cavity' else .35); gloss = .2 + 0 * y
    elif m.startswith('panel_'):
        if m in ('panel_r', 'panel_l'):
            side = m[-1]; zc = float(np.median(z))
            panel_box, key = ((M.PANEL_REAR, 'r') if zc < -55 else (M.PANEL_MID, 'm') if zc < 60 else (M.PANEL_FRONT, 'f'))
            u = z - panel_box[0] if side == 'r' else panel_box[1] - z
            a, gloss, depth = relief(ctx, a, gloss, depth, key + side, u, y - panel_box[2], grime, oil)
        elif m == 'panel_c':
            a, gloss, depth = relief(ctx, a, gloss, depth, 'c', x + M.LID_PANEL[2], z - M.LID_PANEL[0], grime, oil)
        elif m == 'panel_b':
            a, gloss, depth = relief(ctx, a, gloss, depth, 'b', M.BOX_PANEL[1] - z, y - M.BOX_PANEL[2], grime, oil)
    elif m == 'shroud':
        u, v = shroud_uv(x, y, z)
        outward = ss(.3, .7, (n[..., 0] * x / M.HG_HW + n[..., 1] * (y - M.HG_CY) / M.HG_HH) / np.maximum(1e-3, np.hypot(x / M.HG_HW, (y - M.HG_CY) / M.HG_HH)))
        a, gloss, depth = relief(ctx, a, gloss, depth, 's', u, v, grime, oil, weight=outward * .0 + outward)
    elif m == 'box':
        top = ss(.7, .95, n[..., 1])
        a = mix(a, mix(BONE_DIRT, PRIMER, .4 + .4 * grime), .0 * top)
    return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .08, .82), height=(depth * .001).astype(np.float32), metallic=metallic(ctx.chart))


# =============================================================================================== flat preview
def preview(out):
    out.mkdir(parents=True, exist_ok=True)
    for key in PANELS:
        p = panel(key)
        img = np.empty((*p.height.shape, 3), np.float32); img[:] = SHADOW
        body = ss(.05, .4, p.height)
        img = mix(img, mix(RELIEF_DARK, RELIEF_BRIGHT, np.clip(.25 + .6 * p.polish, 0, 1)), body)
        img = mix(img, BRASS, .85 * p.brassy * body)
        img = mix(img, OXBLOOD, .7 * p.red * body)
        img = mix(img, BONE, .7 * p.bone * body)
        img = mix(img, mix(BRASS, VERDIGRIS, .3), .9 * p.border)
        img = mix(img, SHADOW, .85 * p.channel + .75 * p.cut + .95 * p.hole)
        img = mix(img, GLASS, .9 * p.glass)
        img = mix(img, AMBER, np.clip(p.amber, 0, 1))
        img = mix(img, srgb('#6b4a22'), .5 * p.halo * (1 - body))
        Image.fromarray((np.clip(img[::-1], 0, 1) ** (1 / 2.2) * 255).astype('u1')).save(out / f'{key}.png')
        small = Image.fromarray((np.clip(img[::-1], 0, 1) ** (1 / 2.2) * 255).astype('u1'))
        small.resize((max(1, small.width // 4), max(1, small.height // 4)), Image.Resampling.LANCZOS).save(out / f'{key}-quarter.png')
        print(out / f'{key}.png')
