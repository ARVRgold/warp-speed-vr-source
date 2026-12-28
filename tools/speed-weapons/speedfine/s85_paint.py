"""S85 MARSHLIGHT paint: bog oak carved with twisted roots, tarnished peat-stained steel, and bordered relief panels of
will-o'-wisps drifting over reeds and drowned hands reaching out of black water. No text, numbers or marks.

Relief panels are drawn as height fields on millimetre canvases (fine.engrave.Canvas) in model (z, y) coordinates:
  height  0..1  raised relief (domed), polish 0..1 rubbed-bright, glow 0..1 the wisps' pale light,
  water   0..1  black water ground, panel / border / channel from the bordered outline.
"""
from functools import lru_cache

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter
from PIL import Image

from fine import engrave as E
from fine.noise import fbm, mix, smoothstep as ss, srgb, value
from . import s85_model as M
from . import shapes as S

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot)
                  for slot in (M.BODY, M.ROUND, M.BOLT, M.HANDLE))

# palette (linear)
STEEL = srgb('#1c1e1a'); STEEL_DEEP = srgb('#0a0b09'); PATINA = srgb('#122019'); PATINA_LIT = srgb('#2a4535')
PEAT = srgb('#271d13'); WORN = srgb('#6c6b60'); RELIEF_DARK = srgb('#585d52'); RELIEF_BRIGHT = srgb('#d8d4c0')
WATER = srgb('#060807'); WATER_LIT = srgb('#1b2620')
GLOW_CORE = srgb('#f2ffe9'); GLOW = srgb('#c7efc0'); HALO = srgb('#5f9e72')
OAK = srgb('#100a06'); OAK_DEEP = srgb('#040302'); OAK_LIT = srgb('#2e2016'); OAK_RAW = srgb('#5a4634')
ROOT = srgb('#8a7c66'); ROOT_DARK = srgb('#3e352a'); HORN = srgb('#0c0a08'); SPACER = srgb('#b9b29c')
BRONZE = srgb('#4a3a26'); BRONZE_DARK = srgb('#2e2416'); BRASS = srgb('#a58852'); COPPER = srgb('#8a5235')
RUBBER = srgb('#141312')
FLESH = srgb('#a2aa90'); FLESH_DARK = srgb('#454e40'); FLESH_WOOD = srgb('#7f8872')


def metallic(chart):
    m = chart.material
    if m in ('brass', 'copper', 'bronze', 'primer'): return .75
    if m in ('rec', 'shroud', 'boltsteel', 'steel', 'box', 'barrel', 'brake'): return .45
    if m in ('steel_dark',): return .3
    return 0.


def mixs(a, b, t): return a + (b - a) * t


def smooth_path(points, closed=False, step=.8):
    points = np.asarray(points, float)
    if closed: points = np.vstack((points, points[:1]))
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    return CubicSpline(d, points, axis=0, bc_type='periodic' if closed else 'natural')(np.linspace(0, d[-1], max(4, int(d[-1] / step)), endpoint=not closed))


# ============================================================================================ relief canvas
class Relief:
    def __init__(self, w, h, ppm=8.0):
        self.cv = cv = E.Canvas(w, h, ppm=ppm)
        z = lambda: np.zeros_like(cv.panel)  # noqa: E731
        self.height, self.polish, self.glow, self.water, self.cut, self.border, self.channel = z(), z(), z(), z(), z(), z(), z()
        self.flesh = z()

    def _field(self, pts, widths):
        cv = self.cv; pts = np.asarray(pts, np.float32); widths = np.broadcast_to(np.asarray(widths, np.float32), (len(pts),))
        win = cv._window(pts, float(widths.max()) + 1.0)
        if win is None: return None, None
        x0, y0, x1, y1 = win
        return np.s_[y0:y1, x0:x1], cv._dist(pts, widths, win)

    def raised(self, pts, widths, height=1.0, polish=.8, dome=None, sep=True, flesh=0.0):
        sl, d = self._field(pts, widths)
        if sl is None: return
        w = float(np.max(widths)); cov = ss(-.10, .22, d); form = ss(0, dome or max(.35, .9 * w), d)
        self.height[sl] = mixs(self.height[sl], height * (.35 + .65 * form), cov)
        self.polish[sl] = mixs(self.polish[sl], polish * (.35 + .65 * form), cov)
        if flesh: self.flesh[sl] = np.maximum(self.flesh[sl], flesh * cov)
        if sep:
            sep_ = ss(-.45, -.05, d) * (1 - cov) * .5     # a hairline shadow where a new stroke crosses an older one
            self.height[sl] *= 1 - sep_

    def blob(self, outline, height=1.0, polish=.8, flesh=0.0):
        from fine.kit import _inside
        cv = self.cv; outline = np.asarray(outline, float); win = cv._window(outline, 2.0)
        if win is None: return
        x0, y0, x1, y1 = win; X, Y = np.meshgrid(cv.xs[x0:x1], cv.ys[y0:y1])
        m = _inside(outline, np.column_stack((X.ravel(), Y.ravel()))).reshape(X.shape)
        d = (distance_transform_edt(m) - distance_transform_edt(~m)) / cv.ppm; sl = np.s_[y0:y1, x0:x1]
        cov = ss(-.12, .25, d); form = ss(0, 2.2, d)
        self.height[sl] = mixs(self.height[sl], height * (.35 + .65 * form), cov)
        self.polish[sl] = mixs(self.polish[sl], polish * (.4 + .6 * form), cov)
        if flesh: self.flesh[sl] = np.maximum(self.flesh[sl], flesh * cov)

    def line(self, pts, hw, layer='cut', amount=1.0):
        sl, d = self._field(pts, np.full(len(pts), hw))
        if sl is None: return
        L = getattr(self, layer); L[sl] = np.maximum(L[sl], amount * ss(-.6 / self.cv.ppm, .6 / self.cv.ppm, d))

    # ---------------------------------------------------------------- motifs
    def wisp(self, c, r, trail):
        """A marsh light: a domed orb with a soft halo and a thin tail that wavers back along `trail`."""
        cv = self.cv; c = np.asarray(c, float)
        path = smooth_path(np.vstack([c, trail]), step=.5); n = len(path)
        widths = r * .62 * np.linspace(1, 0, n) ** 1.3 + .12
        sl, d = self._field(path, widths)
        if sl is not None:
            cov = ss(-.1, .2, d); fade = np.ones_like(d)
            self.height[sl] = np.maximum(self.height[sl], .42 * cov)
            self.polish[sl] = np.maximum(self.polish[sl], .7 * cov)
            # tail glow fades with distance from the orb
            X, Y = np.meshgrid(cv.xs[sl[1]], cv.ys[sl[0]]); far = np.hypot(X - c[0], Y - c[1])
            fade = np.exp(-far / (r * 6.0))
            self.glow[sl] = np.maximum(self.glow[sl], .75 * cov * fade)
        win = cv._window(c[None], r * 4.0)
        if win is None: return
        x0, y0, x1, y1 = win; X, Y = np.meshgrid(cv.xs[x0:x1], cv.ys[y0:y1]); sl = np.s_[y0:y1, x0:x1]
        q = np.hypot(X - c[0], Y - c[1]) / r
        orb = ss(1.05, .85, q); dome = np.sqrt(np.clip(1 - q * q, 0, 1))
        self.height[sl] = np.maximum(self.height[sl], orb * (.5 + .6 * dome))
        self.polish[sl] = np.maximum(self.polish[sl], orb)
        self.glow[sl] = np.maximum(self.glow[sl], np.maximum(orb, .55 * np.exp(-((q - .9) / 1.4) ** 2) * (q > .9)))

    def reed(self, base, length, lean, w=.75, head=False, curl=0.0):
        b = np.asarray(base, float); top = b + [lean, length]
        mid = b + [lean * .35 + curl, length * .55]
        path = smooth_path([b, mid, top], step=.5); t = np.linspace(0, 1, len(path))
        self.raised(path, w * (1 - .75 * t) + .12, height=.55, polish=.55, dome=.5)
        if head:
            k = int(len(path) * .62); k2 = int(len(path) * .86)
            self.raised(path[k:k2], np.full(k2 - k, w * 1.55), height=.8, polish=.75)
        return path

    def blade(self, base, length, angle, w=1.1, bend=.5):
        """A reed leaf: a long tapering curved blade."""
        b = np.asarray(base, float); a = np.radians(angle)
        d = np.array([np.cos(a), np.sin(a)]); nrm = np.array([-d[1], d[0]])
        pts = [b, b + d * length * .5 + nrm * bend * length * .12, b + d * length + nrm * bend * length * .35]
        path = smooth_path(pts, step=.5); t = np.linspace(0, 1, len(path))
        self.raised(path, w * np.sin(np.clip(t, .04, 1) * np.pi) ** .6 * (1 - .5 * t) + .1, height=.5, polish=.5, dome=.5)

    def hand(self, wrist, angle, s=1.0, flip=1, splay=1.0):
        """A drowned hand reaching up out of the water: forearm, palm, four long clawed fingers and a thumb."""
        a = np.radians(angle); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); w0 = np.asarray(wrist, float)
        T = lambda p: (np.asarray(p, float) * [flip, 1] * s) @ R.T + w0  # noqa: E731
        self.raised(T([(0.3, -9.0), (0.1, -4.0), (0.0, 0.0)]), np.array([2.1, 1.95, 1.9]) * s, height=.82, polish=.6, sep=False, flesh=1.0)
        palm = smooth_path([(-2.3, -.6), (2.4, -.7), (3.3, 2.6), (3.0, 6.0), (-.2, 6.9), (-3.0, 5.8), (-3.3, 2.2)], closed=True, step=.3)
        self.blob(T(palm), height=1.0, polish=.8, flesh=1.0)
        fingers = [((-2.0, 5.0), (-3.3 * splay, 8.6), (-3.9 * splay, 11.4), (-3.5 * splay, 12.8), .95),
                   ((-.7, 5.8), (-.9 * splay, 9.9), (-.9 * splay, 13.2), (-.3 * splay, 14.6), 1.0),
                   ((.8, 5.7), (1.2 * splay, 9.7), (1.6 * splay, 12.9), (2.4 * splay, 14.0), 1.0),
                   ((2.2, 4.9), (3.4 * splay, 8.2), (4.3 * splay, 10.3), (5.0 * splay, 11.0), .85)]
        for p0, p1, p2, p3, w in fingers:     # swollen, waterlogged fingers: thick, rounded tips, no knuckle lines
            path = smooth_path(T([p0, p1, p2, p3]), step=.3); t = np.linspace(0, 1, len(path))
            self.raised(path, (1.32 * w * (1 - .18 * t) + .06 * np.sin(t * 7)) * s, height=.95, polish=.85, sep=False, flesh=1.0)
        thumb = smooth_path(T([(-2.6, 1.6), (-4.8 * splay, 3.4), (-6.2 * splay, 5.8), (-6.4 * splay, 7.4)]), step=.3); t = np.linspace(0, 1, len(thumb))
        self.raised(thumb, (1.3 * (1 - .25 * t) + .06) * s, height=.92, polish=.8, sep=False, flesh=1.0)

    def arm(self, base, angle, s=1.0, flip=1, splay=1.0, reach=6.0):
        """A drowned forearm rising from `base` along `angle` for `reach` x s mm, then the hand (whose own forearm
        stub continues the same width, so the arm reads as one limb)."""
        a = np.radians(angle); d = np.array([-np.sin(a), np.cos(a)]); b = np.asarray(base, float)
        wrist = b + d * (reach + 9.0) * s
        if reach > 0:
            path = smooth_path([b, b + d * reach * .5 * s + np.array([d[1], -d[0]]) * .4 * s * flip, wrist - d * 8.0 * s], step=.4)
            self.raised(path, np.full(len(path), 2.1 * s), height=.82, polish=.6, sep=False, flesh=1.0)
        self.hand(wrist, angle, s, flip, splay)

    def ripple(self, c, rx, ry, arc=(200, 340)):
        th = np.radians(np.linspace(*arc, 40)); pts = np.stack([c[0] + rx * np.cos(th), c[1] + ry * np.sin(th)], 1)
        self.raised(pts, .32, height=.38, polish=.7, dome=.3)

    def finish(self, outline, water_y=None):
        """Bordered panel: raised rim, a cut channel inside it, the ground and black water below a wavering line."""
        cv = self.cv; filled = E.polygon_mask(cv, outline)
        inset = distance_transform_edt(filled) / cv.ppm; outer = distance_transform_edt(~filled) / cv.ppm
        panel = ss(-.22, .36, inset - outer)
        self.border = ss(.05, .55, inset) * (1 - ss(1.15, 1.75, inset))
        self.channel = ss(1.6, 2.0, inset) * (1 - ss(2.3, 2.8, inset))
        clear = ss(2.6, 3.4, inset)
        for name in ('height', 'polish', 'glow', 'cut', 'flesh'):
            setattr(self, name, getattr(self, name) * clear)
        if water_y is not None:
            X, Y = cv.grid(); line = water_y(X)
            self.water = ss(.3, -.3, Y - line) * clear
            self.water *= 1 - ss(.05, .3, self.height)
        self.panel = panel
        return self

    def sample(self, u, v, name):
        return self.cv.sample(u, v, getattr(self, name))


# ============================================================================================ panel layouts (model mm)
REC_U0, REC_V0 = 66.0, 12.0          # receiver flank canvas origin (z, y); the wood meets the flank at y ~12.7
REC_W, REC_H = 224.0, 46.0
PANEL_Y0 = 14.6                        # panel bottom edge on both flanks


def _water(base, amp=1.0, seed=0):
    rng = np.random.default_rng(seed); ph = rng.uniform(0, 6.3, 3)
    return lambda x: base + amp * (.6 * np.sin(x * .09 + ph[0]) + .3 * np.sin(x * .23 + ph[1]) + .2 * np.sin(x * .51 + ph[2]))


def _reedbed(r, x0, x1, ybase, rng, hmin, hmax, density=.55, heads=.35):
    x = x0
    while x < x1:
        h = rng.uniform(hmin, hmax); lean = rng.uniform(-.25, .25) * h
        r.reed((x, ybase - .5), h, lean, w=rng.uniform(.5, .8), head=rng.random() < heads, curl=rng.uniform(-1.2, 1.2))
        if rng.random() < .5: r.blade((x + rng.uniform(-1, 1), ybase), h * rng.uniform(.5, .8), 90 + rng.uniform(-35, 35), w=rng.uniform(.7, 1.1), bend=rng.choice([-1, 1]) * rng.uniform(.3, .7))
        x += rng.uniform(2.6, 5.8) / density


@lru_cache(maxsize=None)
def panel(key):
    rng = np.random.default_rng(sum(map(ord, key)) + 7)
    if key in ('rec-r', 'rec-l'):
        # r3: FEWER, BIGGER elements. One large drowned arm and hand out of rippled black water, two or three big marsh
        # lights drifting over a few leaning reed clumps. Different compositions left and right.
        r = Relief(REC_W, REC_H, ppm=8.0)
        sz, sy = M.SLOT['z'], M.SLOT['y']; pz, py = M.PORT['z'], M.PORT['y']
        u = lambda z: z - REC_U0; v = lambda y: y - REC_V0  # noqa: E731
        if key == 'rec-r':
            # the right flank: full height behind the slot, the tall strip under the slot (y 14.6..40), a strip under the port
            out = S.fillet_loop([(u(70.0), v(PANEL_Y0)), (u(286.0), v(PANEL_Y0)), (u(286.0), v(py[0] - 3.0)), (u(pz[0] - 3.0), v(py[0] - 3.0)),
                                 (u(pz[0] - 3.0), v(sy[0] - 3.0)), (u(sz[0] - 3.0), v(sy[0] - 3.0)), (u(sz[0] - 3.0), v(55.5)), (u(70.0), v(55.5))],
                                [4.0, 4.0, 3.0, 2.5, 2.5, 2.5, 2.5, 4.0], seg=.4)
            wl = 20.6; wy = _water(v(wl), .7, 1)
            for zc, rx in ((150.0, 15.0), (150.0, 24.0), (232.0, 9.0)):
                r.ripple((u(zc), v(wl + .2)), rx, 1.5)
            r.hand((u(128.0), v(wl + 3.6)), -56, 1.32, 1, 1.12)                         # one big hand reaching forward and up
            for z0, k, lean in ((92.0, 3, 1), (184.0, 2, -1), (222.0, 2, 1), (268.0, 2, -1)):
                hmax = 15.0 if z0 < 200 else 10.0
                for j in range(k):
                    r.reed((u(z0 + j * rng.uniform(2.6, 3.6)), v(wl - .4)), hmax * rng.uniform(.7, 1.0), lean * rng.uniform(.25, .45) * hmax,
                           w=1.05, head=(j == 0 and hmax > 12), curl=lean * rng.uniform(.8, 1.6))
                r.blade((u(z0 + 1.0), v(wl - .2)), hmax * .7, 90 - lean * 40, w=1.25, bend=lean * .5)
            r.wisp((u(104.0), v(32.6)), 3.2, [(u(97.0), v(31.0)), (u(90.0), v(33.2)), (u(83.0), v(31.4))])
            r.wisp((u(176.0), v(33.0)), 2.8, [(u(184.0), v(31.4)), (u(192.0), v(33.0))])
            r.wisp((u(246.0), v(27.0)), 2.6, [(u(254.0), v(25.8)), (u(262.0), v(27.2)), (u(270.0), v(25.8))])
        else:
            out = S.fillet_loop([(u(70.0), v(PANEL_Y0)), (u(286.0), v(PANEL_Y0)), (u(286.0), v(55.5)), (u(70.0), v(55.5))], 4.0, seg=.4)
            wl = 21.4; wy = _water(v(wl), .9, 2)
            for rx in (17.0, 27.0, 38.0):
                r.ripple((u(206.0), v(wl + .2)), rx, 1.8)
            r.hand((u(206.0), v(wl + 3.4)), 8, 1.78, -1, 1.15)                          # one big hand straight up out of the water
            for z0, k, lean in ((84.0, 3, 1), (150.0, 3, -1), (246.0, 2, 1), (272.0, 3, -1)):
                hmax = 24.0 if z0 < 200 else 19.0
                for j in range(k):
                    r.reed((u(z0 + j * rng.uniform(2.8, 4.0)), v(wl - .4)), hmax * rng.uniform(.65, 1.0), lean * rng.uniform(.2, .4) * hmax,
                           w=1.2, head=(j == 0), curl=lean * rng.uniform(1.0, 2.2))
                r.blade((u(z0 + 1.5), v(wl - .2)), hmax * .65, 90 - lean * 42, w=1.4, bend=lean * .55)
            r.wisp((u(118.0), v(44.0)), 4.2, [(u(128.0), v(42.0)), (u(138.0), v(44.6)), (u(149.0), v(42.4)), (u(160.0), v(44.8))])
            r.wisp((u(260.0), v(46.0)), 3.4, [(u(250.0), v(44.2)), (u(241.0), v(46.4)), (u(232.0), v(44.6))])
            r.wisp((u(96.0), v(36.0)), 2.6, [(u(88.0), v(37.4)), (u(81.0), v(35.8))])
        return r.finish(out, wy)
    if key in ('sh-r', 'sh-l'):
        z0, y0 = M.SHROUD_Z[0], 31.0; r = Relief(44.0, 26.0, ppm=10.0)
        out = S.fillet_loop([(3.5, 5.0), (39.5, 5.0), (39.5, 20.5), (3.5, 20.5)], 3.0, seg=.3)
        wy = _water(8.6, .4, 3)
        _reedbed(r, 5.5, 38.0, 8.2, rng, 4.0, 8.0, density=.5)
        if key == 'sh-r':
            r.ripple((14.0, 8.4), 4.5, 1.0); r.hand((14.0, 8.2), -6, .52, 1, 1.0); r.wisp((29.0, 15.5), 2.2, [(33.0, 14.0), (36.5, 16.0)])
        else:
            r.ripple((28.0, 8.4), 4.5, 1.0); r.hand((28.0, 8.2), 7, .52, -1, 1.0); r.wisp((13.0, 15.5), 2.2, [(9.0, 14.0), (6.0, 16.0)])
        return r.finish(out, wy)
    if key == 'box':
        # one clear drowned hand out of the water, a short reed clump each side, one small marsh light
        z0, y0 = M.BOX['z'][0], M.BOX['y'][0]; r = Relief(72.0, 30.0, ppm=8.0)
        out = S.fillet_loop([(4.0, 5.5), (62.0, 5.5), (66.0, 9.5), (66.0, 27.0), (4.0, 27.0)], [3, 3, 3, 3, 3], seg=.3)
        wy = _water(10.6, .5, 4)
        for rx in (7.0, 11.0): r.ripple((33.0, 10.8), rx, 1.3)
        r.hand((33.0, 12.4), 4, .74, -1, 1.12)
        for x0, lean in ((11.0, 1), (55.0, -1)):
            for k in range(2):
                r.reed((x0 + k * 2.8, 10.2), rng.uniform(9.0, 12.0), lean * rng.uniform(2.5, 4.0), w=.95, head=(k == 0), curl=lean * 1.0)
            r.blade((x0 + 1.0, 10.4), 7.5, 90 - lean * 40, w=1.1, bend=lean * .5)
        r.wisp((49.0, 21.5), 2.2, [(53.0, 20.4), (57.0, 21.6)])
        return r.finish(out, wy)
    raise KeyError(key)


def panel_origin(key):
    if key.startswith('rec'): return REC_U0, REC_V0
    if key.startswith('sh'): return M.SHROUD_Z[0], 31.0
    if key == 'box': return M.BOX['z'][0], M.BOX['y'][0]


# ============================================================================================ base finishes
def steel_base(ctx, tone=STEEL, seed=1, wear=1.0, gloss=.30):
    p = ctx.P
    grime = fbm(p * .045, 3, seed=seed); peat = fbm(p * .018, 3, seed=seed + 5); fine = value(p * (.9, 1.1, .7), seed + 9)
    cvx = gaussian_filter(ctx.cvx, 1.2 * ctx.ss); edges = ss(.016, .06, cvx) * wear
    cavity = 1 - ss(.45, .9, ctx.ao)
    pit = ss(.62, .84, fine) * ss(.55, .8, grime)
    a = mix(tone, STEEL_DEEP, .35 * cavity + .2 * (1 - peat))
    a = mix(a, PEAT, .7 * ss(.45, .75, peat) * (1 - edges))
    streak = ss(.55, .8, value(p * (.25, .03, .25), seed + 11)); a = mix(a, STEEL_DEEP, .35 * streak)
    a = mix(a, PATINA, .75 * cavity * ss(.35, .7, grime) + .25 * ss(.6, .85, grime))
    a = mix(a, WORN, .55 * edges * (.4 + .6 * ss(.3, .7, peat)))
    a = a * (.85 + .25 * fine)[..., None]
    g = gloss + .14 * edges - .14 * pit - .1 * cavity - .1 * ss(.45, .75, peat) + .08 * (grime - .5)
    h = .01 * (fine - .5) - .07 * pit
    return a, g, h, grime, peat


def relieve(ctx, a, g, h, key, U, V, face, grime):
    if not np.any(face > .05): return a, g, h
    u0, v0 = panel_origin(key); r = panel(key); u, v = U - u0, V - v0
    ht, pol, glow, water, cut, rim, chan, pan, fl = [r.sample(u, v, n) * face for n in ('height', 'polish', 'glow', 'water', 'cut', 'border', 'channel', 'panel', 'flesh')]
    grit = value(ctx.P * .95, seed=321); patch = fbm(ctx.P * .2, 3, seed=115)
    tarn = ss(.42, .74, .5 * grime + .6 * patch + .1 * (grit - .5))
    body = ss(.05, .4, ht); shoulder = ss(.25, .6, ht) * (1 - ss(.75, .95, ht))
    # ground: stippled green-black patina
    stip = ss(.45, .75, value(ctx.P * 1.4, seed=77))
    ground = mix(PATINA * (.55 + .35 * patch)[..., None], STEEL_DEEP, .45 * stip)
    a = mix(a, ground, .92 * pan)
    a = mix(a, mix(WATER, WATER_LIT, .25 * grit), water * (1 - body))
    rubbed = mix(RELIEF_DARK, RELIEF_BRIGHT, np.clip(.25 + .6 * pol - .35 * tarn, 0, 1))
    rubbed = mix(rubbed, PATINA_LIT, .3 * tarn * (1 - shoulder))
    a = mix(a, rubbed, body)
    # drowned flesh: a sickly grey-green, waxy, never bone white
    fleshc = mix(FLESH_DARK, FLESH, np.clip(.15 + .6 * pol - .3 * tarn, 0, 1)); fleshc = mix(fleshc, PATINA_LIT, .25 * tarn)
    a = mix(a, fleshc, fl * body)
    a = mix(a, RELIEF_BRIGHT, .4 * shoulder * (.5 + .5 * grit) * (1 - .75 * fl))
    rimc = mix(RELIEF_BRIGHT * .8, PATINA_LIT, .55 * tarn)
    a = mix(a, rimc, .9 * rim)
    a = mix(a, STEEL_DEEP, .8 * chan + .7 * cut)
    # the marsh lights: pale green-white, brighter at the core, a soft halo on the ground
    halo = glow * (1 - body)
    a = mix(a, HALO, .55 * halo)
    a = mix(a, mix(GLOW, GLOW_CORE, ss(.6, 1.0, glow)), ss(.3, .9, glow) * body)
    g = mixs(g, .26 + .3 * pol - .12 * tarn, pan)
    g = mixs(g, .78, water * (1 - body))         # black water: wet, glossy
    g = mixs(g, .62, rim * (1 - tarn * .5))
    g = mixs(g, .7, ss(.3, .9, glow) * body)
    h = h + 1.05 * ht + .26 * rim - .16 * pan - .26 * cut - .16 * chan
    return a, g, h


def wisp_dot(a, g, U, V, c, r, face, trail=()):
    """A painted (flat) marsh light for wood and small parts: orb, soft halo, a short fading tail."""
    q = np.hypot(U - c[0], V - c[1]) / r
    core = ss(1.0, .55, q) * face; halo = np.exp(-(q / 3.0) ** 2) * face
    for k, (tz, ty) in enumerate(trail):
        qq = np.hypot(U - tz, V - ty) / (r * (.55 - .1 * k)); halo = np.maximum(halo, .55 * np.exp(-qq ** 2) * face * (.8 - .2 * k))
    a = mix(a, HALO, .68 * halo * (1 - core))
    a = mix(a, mix(GLOW, GLOW_CORE, ss(.4, 1.0, core)), core)
    g = mixs(g, .72, core)
    return a, g


# ============================================================================================ bog oak
def _spline(pts, n=120):
    pts = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    return CubicSpline(d, pts, axis=0, bc_type='natural')(np.linspace(0, d[-1], n))


def _roots(side):
    """r3: deep, wide bas-relief roots winding from the butt pad to the wrist, as (z, y) paths with half widths."""
    rng = np.random.default_rng(31 + side); f = 1 if side else -1
    strands = []
    mains = ([(-406, -18), (-352, -4), (-296, 12), (-236, 10), (-186, -2), (-146, -16)],
             [(-406, -98), (-350, -84), (-292, -66), (-238, -55), (-190, -49), (-146, -40)],
             [(-404, -58), (-356, -44), (-310, -38), (-262, -26), (-214, -30), (-170, -26)])
    if not side:   # the left butt: a different weave (the cheek piece sits on its upper half)
        mains = ([(-406, -8), (-350, 4), (-300, -6), (-244, 6), (-190, 2), (-146, -14)],
                 [(-406, -100), (-356, -88), (-306, -72), (-256, -60), (-200, -50), (-146, -42)],
                 [(-404, -50), (-360, -60), (-316, -42), (-268, -36), (-222, -22), (-176, -30)])
    for k, ctrl in enumerate(mains):
        path = _spline(ctrl, 140); t = np.linspace(0, 1, len(path))
        # each main root is a twisted pair of strands round its centre line
        nrm = np.gradient(path, axis=0); nrm = np.stack([-nrm[:, 1], nrm[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
        wid = (7.0 - 4.6 * t) * (1 if k < 2 else .8) * (.3 + .7 * ss(1.0, .88, t)) + .4
        strands.append((path, wid))
        off = wid * 1.05 * np.sin(t * 8.0 + side + k)
        strands.append((path + nrm * off[:, None], wid * .34 + .3))
    # rootlets peeling off the mains, forked at their ends
    for _ in range(9):
        k = rng.integers(0, 3); path = _spline(mains[k], 140); i = rng.integers(10, 100); p0 = path[i]
        up = rng.choice([-1, 1]); L = rng.uniform(26, 48)
        ang = np.radians(rng.uniform(25, 60)) * up; d = np.array([np.cos(ang), np.sin(ang)])
        q = _spline([p0, p0 + d * L * .5 + rng.uniform(-5, 5, 2), p0 + d * L], 40); t = np.linspace(0, 1, len(q))
        strands.append((q, 3.4 * (1 - .8 * t) + .4))
        for sgn in (-1, 1):   # the fork
            e = np.array([np.cos(ang + sgn * .55), np.sin(ang + sgn * .55)])
            qq = _spline([q[-6], q[-6] + e * 7 + rng.uniform(-1.5, 1.5, 2), q[-6] + e * 14], 16)
            strands.append((qq, 1.3 * (1 - .7 * np.linspace(0, 1, 16)) + .3))
    # fore-end: a braid of three strands that wraps the flank under the barrel
    z = np.linspace(322, 508, 90)
    for ph in (0.0, 2.1, 4.2):
        y = 12.0 + 7.0 * np.sin(z * .045 + ph + side) - 3 * ss(480, 508, z)
        strands.append((np.stack([z, y], 1), 3.0 + .8 * np.sin(z * .03 + ph)))
    knots = [(-330.0 + 9 * side, -42.0 + 6 * side, 6.0), (-226.0, 14.0 - 6 * side, 4.6), (430.0, 10.0 + side, 4.0)]
    # the drowned hand among the roots (right: reaching up out of the belly line; left: leaning forward)
    hand = (((-318.0, -103.0), 10, 3.4, 1, 1.14) if side else ((-268.0, -92.0), -14, 3.1, -1, 1.16))
    return strands, knots, hand


@lru_cache(maxsize=None)
def root_canvas(side):
    """Root carving canvas over z -420..540, y -140..45 at 4 px/mm (height 0..1)."""
    r = Relief(960.0, 185.0, ppm=4.0); off = np.array([420.0, 140.0])
    strands, knots, (hb, ha, hs, hf, hsp) = _roots(side)
    for pts, w in strands:
        r.raised(pts + off, w, height=1.0, polish=.7, dome=2.6)
    for (z, y, rad) in knots:     # knots: a swollen burl with a dark split, never an open ring (rings read as letters)
        th = np.linspace(0, 2 * np.pi, 40)[:-1]; wob = 1 + .12 * np.sin(3 * th + z)
        r.blob(np.stack([z + rad * wob * np.cos(th), y + rad * .75 * wob * np.sin(th)], 1) + off, height=1.1, polish=.9)
        r.line(np.array([[z - rad * .5, y - rad * .15], [z, y + rad * .05], [z + rad * .45, y - rad * .1]]) + off, rad * .13, 'cut', 1.0)
    r.arm(np.asarray(hb) + off, ha, hs, flip=hf, splay=hsp, reach=2.0)
    # two thin roots binding the drowned wrist
    a = np.radians(ha); d = np.array([-np.sin(a), np.cos(a)]); n = np.array([d[1], -d[0]]); w0 = np.asarray(hb) + d * 7.0 * hs
    for k, sgn in enumerate((-1, 1)):
        q = _spline([w0 + n * sgn * 9 - d * 3, w0 + d * (2 + 4 * k), w0 - n * sgn * 9 + d * (6 + 2 * k), w0 - n * sgn * 17 + d * (14 + 4 * k)], 40)
        r.raised(q + off, 2.2 * (1 - .5 * np.linspace(0, 1, 40)) + .4, height=1.0, polish=.7, dome=1.6)
    return r, off


STOCK_LIGHTS = {
    1: [(-372.0, 20.0, 5.6, [(-361.0, 23.0), (-350.0, 20.5), (-340.0, 23.0)]), (-262.0, -8.0, 4.6, [(-252.0, -5.5), (-242.0, -8.0)]),
        (-238.0, 24.0, 4.8, [(-228.0, 26.5), (-218.0, 24.0)]), (-206.0, -22.0, 3.8, [(-198.0, -20.0)]),
        (394.0, 24.0, 4.0, [(403.0, 25.5), (412.0, 24.0)]), (470.0, 4.0, 3.4, [(478.0, 5.5)])],
    0: [(-386.0, -24.0, 5.2, [(-376.0, -21.0), (-366.0, -24.0)]), (-300.0, 18.0, 4.8, [(-290.0, 20.5), (-280.0, 18.0), (-270.0, 20.0)]),
        (-214.0, -36.0, 4.0, [(-206.0, -34.0)]), (-178.0, 8.0, 3.6, [(-170.0, 9.5)]),
        (360.0, 24.0, 4.2, [(369.0, 25.5), (378.0, 24.0)]), (452.0, 2.0, 3.6, [(460.0, 3.5)])],
}


def bog_oak(ctx):
    """r3: near-black, wet bog oak with a sheen; deep bas-relief roots and a drowned hand, bleached pale on their crowns."""
    x, y, z = np.moveaxis(ctx.P, -1, 0); n = ctx.N
    side = 1 if np.mean(x) > 0 else 0
    u = z + 2.5 * np.sin(.05 * y)
    w = fbm(ctx.P * .012, 3, seed=50)
    fib = value(np.stack((x * .45, (y + 9.0 * w) * .85, u * .03), -1), seed=55) * .65 + value(np.stack((x * .9, (y + 9.0 * w) * 1.9, u * .06), -1), seed=56) * .35
    figure = fbm(np.stack((x * .05, (y + 12 * w) * .06, u * .012), -1), 3, seed=57)
    wet = fbm(ctx.P * .02, 3, seed=61)
    a = mix(OAK, OAK_DEEP, .3 + .5 * ss(.3, .75, fib) * (.6 + .4 * figure))
    a = mix(a, OAK_LIT, .45 * ss(.66, .9, fib) * (1 - .5 * figure))
    a = mix(a, OAK_DEEP, .3 * ss(.55, .8, figure))
    cvx = gaussian_filter(ctx.cvx, 1.2 * ctx.ss); edges = ss(.02, .07, cvx)
    a = mix(a, OAK_RAW, .3 * edges * ss(.4, .7, wet))
    g = .58 + .16 * wet - .08 * ss(.6, .9, fib) + .05 * edges          # wet, with a sheen
    h = .06 * (fib - .5) - .04 * ss(.6, .9, fib)
    flank = ss(.45, .85, np.abs(n[..., 0]))
    r, off = root_canvas(side)
    ht = r.sample(z + off[0], y + off[1], 'height'); cut = r.sample(z + off[0], y + off[1], 'cut')
    zone = (ss(-118, -142, z) + ss(312, 330, z)) * flank
    ht *= zone; cut *= zone
    blur = gaussian_filter(ht, 2.5 * ctx.ss)
    crevice = ss(.0, .3, blur - ht + .1) * (1 - ss(.05, .3, ht)) * zone      # the cut ground round every root
    a = mix(a, OAK_DEEP * .35, .8 * crevice)
    bark = ss(.45, .75, value(np.stack((x * .8, y * 1.4, z * 1.4), -1), seed=91))
    crown = ss(.35, .95, ht)
    rootc = mix(ROOT_DARK, ROOT, ss(.55, 1.0, ht) * (.6 + .4 * wet)) * (.8 + .25 * (1 - bark))[..., None]
    fl = r.sample(z + off[0], y + off[1], 'flesh') * zone
    rootc = mix(rootc, mix(ROOT_DARK, FLESH_WOOD, ss(.55, 1.0, ht)), fl)
    a = mix(a, rootc, .9 * crown)
    a = mix(a, OAK_DEEP * .3, cut)
    g = mixs(g, .46 + .12 * wet, crown); g = mixs(g, .3, .7 * crevice)
    h = h + 2.6 * ht - .6 * cut - .5 * crevice - .14 * bark * ss(.3, .9, ht)
    # the grip cap and the fore-end tip: black horn with a pale spacer line
    low = M.stock_low(z)
    capz = ss(-168, -158, z) * ss(-92, -100, z); cap = capz * ss(low + 5.2, low + 4.4, y)
    tip = ss(509.5, 510.5, z)
    spacer = capz * ss(low + 6.4, low + 5.6, y) * (1 - cap) + ss(507.6, 508.4, z) * (1 - tip)
    a = mix(a, HORN, np.maximum(cap, tip)); a = mix(a, SPACER, .5 * spacer)
    g = mixs(g, .7, np.maximum(cap, tip))
    # glowing marsh lights drifting along the stock (painted, flanks only)
    for (cz, cy, rr, tr) in STOCK_LIGHTS[side]:
        a, g = wisp_dot(a, g, z, y, (cz, cy), rr, flank, tr)
    # hand wear on the wrist and the fore-end belly: rubbed smoother
    rub = (np.exp(-((z + 95) / 45) ** 2) * np.exp(-((y + 40) / 45) ** 2) + np.exp(-((z - 215) / 60) ** 2) * ss(5, -8, y)) * ss(.35, .65, fbm(ctx.P * .14, 2, seed=8))
    a = mix(a, OAK_LIT, .15 * rub); g = mixs(g, .72, .5 * rub)
    return a, g, h


def burl(ctx):
    """A root-burl knob: dark swirling figure, polished by the hand (no spots)."""
    p = ctx.P; w = fbm(p * .08, 3, seed=13)
    sw = .5 + .5 * np.sin((p[..., 0] * .9 + p[..., 1] * .7 + 9.0 * w))
    a = mix(srgb('#1c110a'), srgb('#4a2e1b'), .65 * sw * ss(.3, .8, w)); a = mix(a, OAK_DEEP, .35 * (1 - ctx.ao))
    return a, .62 + .1 * sw, .04 * (sw - .5)


# ============================================================================================ dispatch
def paint(ctx):
    m = ctx.chart.material; n = ctx.N; nm = ctx.chart.name
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    flank = ss(.8, .97, np.abs(n[..., 0]))
    if m == 'wood':
        a, g, h = bog_oak(ctx)
    elif m == 'burl':
        a, g, h = burl(ctx)
    elif m == 'rubber':
        a = RUBBER * (.8 + .4 * fbm(ctx.P * .3, 2, seed=3))[..., None]; g = np.full_like(y, .2); h = .02 * fbm(ctx.P * .8, 2, seed=4)
    elif m in ('cavity', 'rec_in'):
        a = np.broadcast_to(STEEL_DEEP * .6, ctx.P.shape).copy(); g = np.full_like(y, .2); h = np.zeros_like(y)
    elif m == 'lantern_glow':
        q = fbm(ctx.P * .3, 3, seed=9); a = mix(HALO, GLOW, .45 + .4 * q); g = np.full_like(y, .55); h = np.zeros_like(y)
    elif m in ('brass', 'copper', 'primer', 'bronze'):
        base = dict(brass=BRASS, copper=COPPER, primer=BRASS, bronze=BRONZE)[m]
        grime = fbm(ctx.P * .06, 3, seed=21); cav = 1 - ss(.5, .9, ctx.ao)
        a = mix(base, BRONZE_DARK, .35 * grime + .3 * cav); a = mix(a, PATINA_LIT, .35 * ss(.55, .8, grime) * cav)
        g = .55 - .2 * grime; h = np.zeros_like(y)
    else:
        tone = {'steel_dark': srgb('#151613'), 'barrel': srgb('#171815'), 'brake': srgb('#161714'), 'boltsteel': srgb('#34332d'),
                'steel': srgb('#46443d'), 'box': STEEL, 'shroud': STEEL, 'rec': STEEL}.get(m, STEEL)
        a, g, h, grime, peat = steel_base(ctx, tone, seed=7, gloss=.36 if m == 'boltsteel' else .30)
        if m == 'rec' and (nm.startswith('rec.f0') or nm.startswith('rec.f6')) and '.slot' not in nm:
            a, g, h = relieve(ctx, a, g, h, 'rec-r' if nm.startswith('rec.f0') else 'rec-l', z, y, flank, grime)
        elif m == 'shroud' and nm.startswith(('shroud.f0', 'shroud.f4')):
            a, g, h = relieve(ctx, a, g, h, 'sh-r' if nm.startswith('shroud.f0') else 'sh-l', z, y, flank, grime)
        elif m == 'box' and nm.startswith('box.c'):
            a, g, h = relieve(ctx, a, g, h, 'box', z, y, flank, grime)
        elif nm.startswith('rbase'):
            # the wisp glint under the game's rear ring
            a, g = wisp_dot(a, g, z, y, (84.0, 68.2), 1.9, flank, [(90.0, 68.6)])
            top = ss(.8, .97, n[..., 1]); a, g = wisp_dot(a, g, z, x, (84.0, 0.0), 2.2, top * (np.abs(x) < 7.9), [])
        elif m == 'brake':
            a = mix(a, HALO, .35 * ss(.5, .2, ctx.ao) * 0)   # windows carry the glow (their floors)
        if m == 'barrel':
            heat = ss(600, 705, z); a = mix(a, srgb('#2c2c2a'), .3 * heat)
    return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(g, .08, .85), height=(np.asarray(h, np.float32) * .001).astype(np.float32), metallic=metallic(ctx.chart))


def design_preview(out):
    """Flat previews of every relief panel and the root canvases (fast; check before any bake)."""
    import os
    os.makedirs(out, exist_ok=True)
    for key in ('rec-r', 'rec-l', 'sh-r', 'sh-l', 'box'):
        r = panel(key); img = np.empty((*r.height.shape, 3), np.float32); img[:] = (.10, .14, .11)
        img = mix(img, (.02, .03, .03), r.water)
        img = mix(img, (.62, .62, .55), ss(.04, .5, r.height))
        img = mix(img, (.85, 1.0, .82), ss(.3, .9, r.glow))
        img = mix(img, (.50, .55, .45), r.border); img = mix(img, (.02, .02, .02), np.maximum(r.channel, r.cut * .8))
        Image.fromarray((np.clip(img[::-1], 0, 1) * 255).astype('u1')).save(os.path.join(out, 'panel-%s.png' % key))
    for side in (0, 1):
        r, _ = root_canvas(side); img = (np.clip(r.height[::-1], 0, 1) * 255).astype('u1')
        Image.fromarray(img).save(os.path.join(out, 'roots-%d.png' % side))
