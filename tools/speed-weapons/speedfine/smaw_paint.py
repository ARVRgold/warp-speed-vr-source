"""HELLMOUTH: scorched black iron, flames streaming back from a fanged iron jaw, tormented figures in raised,
rubbed-bright relief, heat-blued riveted bands, an ember throat and charred wood."""

from functools import lru_cache

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from PIL import Image

from fine import engrave as E
from fine.noise import fbm, mix, ridged, smoothstep as ss, srgb, value, cells
from . import smaw_model as M

AO_GROUPS = ((lambda c: True, lambda c: True),)
R = M.R
BY = M.BY

IRON = srgb('#1f1e1d')
IRON_WARM = srgb('#2a2523')
SOOT = srgb('#0c0b0b')
ASH = srgb('#58534e')
RUST = srgb('#4b2a1c')
BRIGHT = srgb('#9d978c')
RELIEF_DARK = srgb('#3a3633')
RELIEF_BRIGHT = srgb('#cfc6b4')
COPPER_DARK = srgb('#3a2213')
COPPER = srgb('#c27a32')
BLUE = srgb('#1c2436')
PURPLE = srgb('#2a2130')
STRAW = srgb('#54452a')
EMBER_DEEP = srgb('#5c1306')
EMBER = srgb('#d2470f')
EMBER_HOT = srgb('#ff8a2a')
EMBER_CORE = srgb('#ffd88a')
CHAR = srgb('#1a1310')
CHAR_BROWN = srgb('#3a2418')


def metallic(chart):
    return {'steel': .40, 'fang': .30}.get(chart.material, 0.)


def lerp(a, b, t):
    return a + (b - a) * t


# ------------------------------------------------------------------------------------------ relief canvases
def cast_border(cv, outline):
    filled = E.polygon_mask(cv, outline)
    inset = distance_transform_edt(filled) / cv.ppm
    outer = distance_transform_edt(~filled) / cv.ppm
    cv.panel = ss(-.22, .36, inset - outer)
    cv.border = ss(.04, .6, inset) * (1 - ss(1.25, 1.95, inset))
    cv.channel = ss(1.7, 2.25, inset) * (1 - ss(2.55, 3.2, inset))
    cv.inset = inset


def _new(w, h, ppm=7.0):
    cv = E.Canvas(w, h, ppm=ppm)
    for name in ('height', 'polish', 'flame', 'fig', 'ember', 'hatch', 'link'):
        setattr(cv, name, np.zeros_like(cv.panel))
    return cv


def flame_tongue(rng, root, height, lean, width, wobble=1.0, n=24):
    """Centre line and half widths of one tongue: rises from root, swept back (toward -u) by lean, tip curls."""
    s = np.linspace(0, 1, n)
    ph = rng.uniform(0, 2 * np.pi); f = rng.uniform(1.4, 2.3)
    u = root[0] - lean * s ** 1.3 + wobble * 3.0 * np.sin(f * np.pi * s + ph) * s
    v = root[1] + height * s
    w = width * (1 - s) ** .7 * (1 + .32 * np.sin(3.2 * np.pi * s + ph)) + .12
    return np.column_stack((u, v)), w


def tongue(cv, rng, root, height, lean, width, wobble=1.0, groove=True):
    pts, wd = flame_tongue(rng, root, height, lean, width, wobble)
    cv.stroke(pts, wd)
    if height > 12 and rng.uniform() < .75:            # a forked tip
        k = int(len(pts) * rng.uniform(.45, .6)); t = np.linspace(0, 1, 10)
        d = pts[k] - pts[k - 1]; d /= np.linalg.norm(d)
        side = rng.choice((-1, 1)); L = height * rng.uniform(.30, .45)
        br = pts[k] + np.column_stack((L * t * (.55 * d[0] + side * .45), L * t * (d[1] + .2)))
        br[:, 0] += 1.2 * np.sin(np.pi * t) * side
        cv.stroke(br, wd[k] * .62 * (1 - t) ** .8 + .1)
    if groove and width > 3.6:
        cv.line(pts[1:int(len(pts) * .6)], .36, 'cut')
    return pts


def stream(rng, start, length, amp, width, n=40, rise=6.0):
    """A long tongue streaming back from the front (toward -u) with an upturned tail."""
    s = np.linspace(0, 1, n); ph = rng.uniform(0, 6.28)
    u = start[0] - length * s
    v = start[1] + amp * np.sin(2.2 * np.pi * s + ph) * s ** .7 + rise * s ** 2.5
    w = width * (1 - s) ** .75 + .2
    return np.column_stack((u, v)), w


FIG_POSES = {
    # local units (H/10): x toward the escape direction (-u, away from the mouth), y up; hips at the origin.
    'flee': dict(chest=(1.0, 3.1), neck=(1.4, 4.2), head=(1.7, 4.95), armA=[(1.1, 3.8), (2.6, 4.7), (4.0, 5.7)],
                 armB=[(1.0, 3.7), (-.5, 3.0), (-1.8, 3.6)], legA=[(0, 0), (-.7, -2.0), (-2.0, -3.4)], legB=[(0, 0), (1.0, -2.2), (1.3, -4.2)]),
    'dragged': dict(chest=(1.7, 1.6), neck=(2.5, 2.3), head=(3.05, 2.8), armA=[(2.1, 2.1), (3.5, 1.4), (4.9, .5)],
                    armB=[(2.0, 2.2), (3.3, 3.2), (4.6, 4.0)], legA=[(0, 0), (-2.0, -.5), (-3.9, -.9)], legB=[(0, 0), (-1.9, .3), (-3.7, .8)]),
    'despair': dict(chest=(.3, 3.1), neck=(.15, 4.2), head=(-.15, 4.95), armA=[(.6, 3.8), (1.6, 5.4), (2.1, 7.0)],
                    armB=[(-.2, 3.8), (-1.0, 5.5), (-1.1, 7.1)], legA=[(0, 0), (.3, -2.2), (.1, -4.2)], legB=[(0, 0), (-.5, -2.1), (-.7, -4.1)]),
    'crawl': dict(chest=(2.0, .95), neck=(2.8, 1.55), head=(3.35, 2.0), armA=[(2.4, 1.25), (3.5, .3), (4.8, -.45)],
                  armB=[(2.3, 1.3), (3.0, -.3), (3.9, -1.3)], legA=[(0, 0), (-1.3, -1.0), (-2.9, -1.2)], legB=[(0, 0), (-1.1, -.3), (-2.7, .2)]),
    'reach': dict(chest=(.9, 3.0), neck=(1.5, 4.0), head=(1.95, 4.6), armA=[(1.2, 3.7), (2.8, 4.1), (4.5, 4.3)],
                  armB=[(1.1, 3.6), (2.5, 2.7), (3.9, 2.2)], legA=[(0, 0), (.2, -2.2), (-.6, -4.2)], legB=[(0, 0), (-.9, -1.8), (-1.6, -3.9)]),
}


def figure(cv, hip, H, pose, rng, mirror=1.0):
    """A rough tormented figure: union of tapered strokes into cv.inside. Returns its claw tips for highlights."""
    p = FIG_POSES[pose]; k = H / 10.0
    jit = lambda a: np.asarray(a, float) + rng.normal(0, .12, 2)  # noqa: E731
    to = lambda a: np.array([hip[0] - mirror * a[0] * k, hip[1] + a[1] * k])  # noqa: E731
    chest, neck, head = to(jit(p['chest'])), to(jit(p['neck'])), to(p['head'])
    cv.stroke(np.array([to((0, 0)), (to((0, 0)) + chest) / 2, chest]), np.array([.78, .74, .92]) * k)
    sa, sb = to(jit(p['armA'][0])), to(jit(p['armB'][0]))
    cv.stroke(np.array([sa, chest, sb]), np.array([.42, .55, .42]) * k)
    cv.stroke(np.array([chest, neck]), np.array([.70, .38]) * k)
    cv.dot(head, .60 * k)
    tips = []
    for limb, w0, w1 in (('armA', .40, .27), ('armB', .40, .27), ('legA', .56, .36), ('legB', .56, .36)):
        pts = np.array([to(jit(q)) for q in p[limb]])
        cv.stroke(pts, np.array([w0, (w0 + w1) / 2, w1]) * k)
        if limb.startswith('arm'):
            d = pts[-1] - pts[-2]; d /= np.linalg.norm(d); a0 = np.arctan2(d[1], d[0])
            for da in (-.5, 0., .5):
                a = a0 + da + rng.normal(0, .08); L = k * rng.uniform(.75, 1.0)
                tip = pts[-1] + L * np.array([np.cos(a), np.sin(a)])
                cv.stroke(np.array([pts[-1], (pts[-1] + tip) / 2 + .15 * k * np.array([-np.sin(a), np.cos(a)]), tip]),
                          np.array([.20, .15, .07]) * k + .25)
                tips.append(tip)
    return tips


SIDE_LAYOUT = {
    # panel: (z0, z1), figures [(u, v, H, pose, mirror)], front glow, seed
    ('A', 1): ((112, 318), [(36, 21, 38, 'flee', 1), (98, 13, 36, 'crawl', 1), (160, 22, 40, 'reach', 1)], .35, 11),
    ('B', 1): ((364, 636), [(48, 21, 39, 'flee', 1), (112, 22, 41, 'despair', 1), (174, 15, 38, 'dragged', 1),
                            (232, 22, 40, 'reach', 1)], 1.0, 23),
    ('A', -1): ((112, 318), [(42, 14, 37, 'crawl', 1), (108, 22, 40, 'flee', 1), (168, 22, 39, 'despair', 1)], .35, 31),
    ('B', -1): ((364, 636), [(40, 22, 40, 'reach', 1), (104, 15, 38, 'dragged', 1), (168, 22, 41, 'flee', 1),
                             (230, 21, 39, 'despair', 1)], 1.0, 47),
}
PANEL_V0 = np.radians(M.PANEL_TH[0]) * R
PANEL_H = np.radians(M.PANEL_TH[1] - M.PANEL_TH[0]) * R


@lru_cache(maxsize=None)
def side_panel(key, side):
    (z0, z1), figs, glow, seed = SIDE_LAYOUT[(key, side)]
    w, h = z1 - z0, PANEL_H
    rng = np.random.default_rng(seed)
    cv = _new(w, h)
    cast_border(cv, E.rect_path(1.2, 1.0, w - 1.2, h - 1.0, 6.0))
    # flames: a dense bed of tongues along the bottom, taller toward the mouth, swept back as if by the jaw's breath
    fl = _new(w, h); fl.panel = cv.panel
    u = 4.0
    while u < w + 16:
        front = u / w
        height = rng.uniform(13, 24) + 16 * front * glow + rng.uniform(0, 8) * (rng.uniform() < .25)
        tongue(fl, rng, (u, 2.5), min(height, h - 9), rng.uniform(10, 18), rng.uniform(3.4, 6.0))
        u += rng.uniform(7.5, 11.5)
    # figures, then low tongues in front of them that swallow their legs
    fg = _new(w, h); tips = []
    for (fu, fv, H, pose, mirror) in figs:
        tips += figure(fg, (fu, fv), H, pose, rng, mirror)
    ff = _new(w, h)
    u = 2.0
    while u < w + 10:
        tongue(ff, rng, (u, 1.5), rng.uniform(7, 13), rng.uniform(5, 9), rng.uniform(2.6, 3.8), groove=False)
        u += rng.uniform(5.5, 8.5)
    return finish(cv, fl, fg, tips, glow, front_bias=True, front=ff)


def finish(cv, fl, fg, tips, glow, front_bias=False, front=None):
    flame = ss(0, .55, fl.inside); fig = ss(0, .42, fg.inside)
    if front is not None:                              # foreground tongues cover the figures' legs
        fr = ss(0, .5, front.inside)
        fig = fig * (1 - fr); fg.inside = np.where(fr > .5, -9, fg.inside)
        fl.inside = np.maximum(fl.inside, front.inside + .35); flame = np.maximum(flame, fr)
        fl.cut = np.maximum(fl.cut, front.cut)
    fig_edge = ss(-.75, -.05, fg.inside) * (1 - fig)          # a sunk outline round each figure
    cv.flame, cv.fig = flame, fig
    cv.height = np.maximum(.58 * flame * (.55 + .45 * ss(0, 1.6, fl.inside)) * (1 - .9 * fig_edge), 1.0 * fig * (.45 + .55 * ss(0, 1.3, fg.inside)))
    cv.polish = np.maximum(.55 * flame * ss(.2, 1.4, fl.inside), fig * (.55 + .45 * ss(.1, 1.1, fg.inside)))
    cv.cut = np.maximum(fl.cut * (1 - fig), .85 * fig_edge)
    cv.hatch = fig_edge
    ground = cv.panel * (1 - np.maximum(flame, fig))
    yy, xx = np.mgrid[0:cv.h, 0:cv.w] / cv.ppm
    noise = fbm(np.stack((xx * .11, yy * .11, np.zeros_like(xx)), -1), 3, seed=7)
    near_front = ss(.15, 1.0, xx / cv.size[0]) if front_bias else np.ones_like(xx)
    low = 1 - ss(6, 26, yy)
    deep = ss(1.2, 4.0, distance_transform_edt(ground > .5) / cv.ppm)      # far from any raised edge
    cv.ember = ground * np.clip(glow * near_front * ss(.55, .74, noise) * (.35 + .65 * deep) + .75 * low * glow * near_front, 0, 1)
    cv.ember = np.maximum(cv.ember, ss(-1.0, -.2, fl.inside) * (1 - flame) * cv.panel * .30 * glow * near_front)
    clearance = ss(.2, .95, cv.panel) * (1 - cv.border) * (1 - cv.channel)
    for name in ('height', 'polish', 'cut', 'hatch', 'flame', 'fig', 'ember'):
        setattr(cv, name, getattr(cv, name) * clearance)
    return cv


@lru_cache(maxsize=None)
def top_strip(key):
    z0, z1 = M.TOPSTRIP_Z[0] if key == 'A' else M.TOPSTRIP_Z[1]
    w, h = z1 - z0, 40.0
    rng = np.random.default_rng(101 if key == 'A' else 202)
    cv = _new(w, h)
    cast_border(cv, E.rect_path(1.0, 1.0, w - 1.0, h - 1.0, 6.0))
    fl = _new(w, h)
    u = 4.0
    while u < w + 8:
        for edge in (0, 1):
            pts = tongue(fl, rng, (u + edge * 5, 2.0), rng.uniform(8, 12), rng.uniform(5, 8), rng.uniform(2.4, 3.2), wobble=.6, groove=False)
        u += rng.uniform(8, 11)
    # tongues from the far edge: draw them on a second canvas and mirror it
    fl2 = _new(w, h); u = 9.0
    while u < w + 8:
        tongue(fl2, rng, (u, 2.0), rng.uniform(8, 12), rng.uniform(5, 8), rng.uniform(2.4, 3.2), wobble=.6, groove=False)
        u += rng.uniform(8, 11)
    fl.inside = np.maximum(fl.inside, fl2.inside[::-1])
    fg = _new(w, h)
    chain_relief(fg, h / 2, 4, w - 4, pitch=13.0, link_w=5.2, wire=1.15)
    return finish(cv, fl, fg, [], .55 if key == 'B' else .25, front_bias=True)


def chain_relief(cv, y0, u0, u1, pitch=11.0, link_w=4.2, wire=.9):
    """A running chain: oval links lying flat alternate with links seen edge on, overlapping so it reads as one line."""
    u = u0; k = 0; ln = cv.link
    while u < u1:
        if k % 2 == 0:
            a = np.linspace(0, 2 * np.pi, 40); pts = np.column_stack((u + .62 * pitch * np.cos(a), y0 + link_w * np.sin(a)))
            cv.stroke(pts, np.full(len(pts), wire))
        else:
            cv.stroke(np.array([(u - .62 * pitch, y0), (u + .62 * pitch, y0)]), np.array([wire * 1.3, wire * 1.3]))
        u += pitch; k += 1
    return ln


@lru_cache(maxsize=None)
def small_panel(key):
    """Grip-area and spotter reliefs: an ember-lit chain over low flames."""
    if key == 'spotter':
        w, h, seed = M.SPOTTER_Z[1] - M.SPOTTER_Z[0] - 14, 20.0, 5
    else:
        w, h, seed = M.HOUSING_Z[1] - M.HOUSING_Z[0] - 22, 22.0, 9
    rng = np.random.default_rng(seed)
    cv = _new(w, h, ppm=8.0)
    cast_border(cv, E.rect_path(.9, .9, w - .9, h - .9, 4.0))
    fl = _new(w, h, ppm=8.0)
    u = 4.0
    while u < w + 6:
        tongue(fl, rng, (u, 2.0), rng.uniform(7, 11.5), rng.uniform(4, 7), rng.uniform(2.0, 2.8), wobble=.5, groove=False)
        u += rng.uniform(6.5, 9.5)
    ch = _new(w, h, ppm=8.0)
    chain_relief(ch, h * .62, 5, w - 4, pitch=10.5, link_w=3.6, wire=.85)
    cvf = finish(cv, fl, ch, [], .9)
    return cvf


def sample(cv, u, v, face):
    names = ('panel', 'border', 'channel', 'height', 'polish', 'cut', 'hatch', 'flame', 'fig', 'ember')
    return {n: cv.sample(u, v, getattr(cv, n)) * face for n in names}


def relieve(ctx, a, gloss, depth, L, grime):
    """Compose one relief panel sample set L onto the base colour."""
    if not np.any(L['panel'] > .02):
        return a, gloss, depth
    grit = value(ctx.P * .8, seed=321)
    patch = fbm(ctx.P * .21, 3, seed=115)
    tarnish = ss(.45, .75, .55 * grime + .5 * patch + .1 * (grit - .5))
    shoulder = ss(.05, .35, L['height']) * (1 - ss(.45, .85, L['height']))
    rub = np.clip(.25 + .55 * L['polish'] - .30 * tarnish + .10 * grit, 0, 1)
    fig_col = mix(RELIEF_DARK, RELIEF_BRIGHT, rub)
    fl_col = mix(COPPER_DARK, COPPER, np.clip(.15 + .75 * L['polish'] - .25 * tarnish, 0, 1))
    fl_col = mix(fl_col, EMBER, .25 * (1 - L['polish']) * L['flame'])
    sunk = mix(SOOT, EMBER_DEEP, .25 * patch)
    a = mix(a, sunk * (.7 + .5 * grit)[..., None], .92 * L['panel'])
    a = mix(a, mix(EMBER_DEEP, EMBER, ss(.3, .9, patch + .3 * grit)), L['ember'])
    a = mix(a, fl_col, L['flame'] * (1 - L['fig']))
    a = mix(a, fig_col, L['fig'])
    a = mix(a, BRIGHT, shoulder * .35 * (1 - tarnish) * L['fig'])
    a = mix(a, mix(RELIEF_DARK, BRIGHT, .55 - .3 * tarnish), .85 * L['border'])
    a = mix(a, SOOT, .8 * L['channel'] + .7 * L['cut'] * (1 - L['border']) + .5 * L['hatch'])
    gloss = lerp(gloss, .18 + .35 * L['polish'] - .12 * tarnish, L['panel'])
    gloss = lerp(gloss, .30, L['ember'] * .5)
    gloss = lerp(gloss, .45, .7 * L['border'])
    depth = depth + .95 * L['height'] + .30 * L['border'] - .25 * L['panel'] - .30 * L['cut'] - .14 * L['channel']
    return a, gloss, depth


# ------------------------------------------------------------------------------------------ base finishes
def iron(ctx, seed=3, tone=IRON, wear=True):
    p = ctx.P; x, y, z = np.moveaxis(p, -1, 0)
    grime = fbm(p * .035, 3, seed=seed)
    oil = fbm(p * .015, 3, seed=seed + 3)
    grain = value(p * (.7, .8, .55), seed + 9)
    # soot streaks run along the tube (they were blown back from the mouth)
    th = np.arctan2(y - BY, x)
    streak = fbm(np.stack((np.cos(th) * 3.2, np.sin(th) * 3.2, z * .006), -1) * (1, 1, 1), 3, seed=seed + 21)
    streak = ss(.48, .74, streak) * (.5 + .5 * ss(300, 800, z))
    cvx = gaussian_filter(ctx.cvx, 1.2 * ctx.ss)
    edges = ss(.014, .06, cvx) * (1.0 if wear else 0.0)
    cavity = 1 - ss(.45, .92, ctx.ao)
    pit = ss(.6, .83, grain) * ss(.56, .8, grime)
    rust = ss(.6, .82, grime) * (.2 + .6 * cavity + .25 * edges)
    a = mix(tone, IRON_WARM, .35 * oil)
    a = mix(a, SOOT, .40 * cavity + .45 * streak)
    a = mix(a, RUST, .45 * rust)
    a = mix(a, ASH, .10 * ss(.55, .8, grime) * (1 - cavity))
    a = mix(a, BRIGHT, .36 * edges * (.35 + .65 * oil))
    a *= (.86 + .22 * oil + .10 * grain)[..., None]
    gloss = .26 + .10 * oil + .16 * edges - .15 * pit - .10 * cavity - .08 * streak
    depth = .012 * (grain - .5) - .10 * pit
    return a, gloss, depth, grime


def rivets(depth, a, gloss, d, r=2.3):
    dome = np.clip(1 - (d / r) ** 2, 0, 1)
    rim = ss(r * .75, r * 1.05, d) * (1 - ss(r * 1.05, r * 1.4, d))
    depth = depth + .85 * np.sqrt(dome) - .12 * rim
    a = mix(a, BRIGHT, .45 * ss(.55, .95, dome))
    a = mix(a, SOOT, .5 * rim)
    gloss = lerp(gloss, .42, dome)
    return a, gloss, depth


def heat_tint(a, z, th, seed, strength=1.0):
    n = fbm(np.stack((np.cos(th) * 2, np.sin(th) * 2, z * .02), -1), 3, seed=seed)
    t = np.clip(n * 1.25 - .1, 0, 1)
    tint = mix(BLUE, PURPLE, ss(.2, .55, t)); tint = mix(tint, STRAW, ss(.62, .9, t))
    return mix(a, tint, .30 * strength * ss(.3, .6, n))


# ------------------------------------------------------------------------------------------ parts
def tube(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    a, gloss, depth, grime = iron(ctx, 3)
    side = np.where(x >= 0, 1, -1)
    th_side = np.arctan2(y - BY, np.abs(x))
    v = th_side * R - PANEL_V0
    for key, (z0, z1) in zip(('A', 'B'), M.PANELS_Z):
        for sd in (1, -1):
            face = (side == sd).astype(np.float32)
            if face.any():
                a, gloss, depth = relieve(ctx, a, gloss, depth, sample(side_panel(key, sd), z - z0, v, face), grime)
    th_top = np.arctan2(x, y - BY)                         # 0 on top, + toward +x
    w = th_top * R + 20.0
    for key, (z0, z1) in zip(("A", "B"), M.TOPSTRIP_Z):
        a, gloss, depth = relieve(ctx, a, gloss, depth, sample(top_strip(key), z - z0, w, np.ones_like(z)), grime)
    # rivet rows above and below each side panel, and along the top strip
    for zr in (M.PANELS_Z[0], M.PANELS_Z[1]):
        for th_r in (np.radians(M.PANEL_TH[0] - 4.5), np.radians(M.PANEL_TH[1] + 4.0)):
            zz = np.clip(np.round((z - zr[0] - 6) / 16) * 16 + zr[0] + 6, zr[0] + 6, zr[1] - 6)
            d = np.hypot(z - zz, (th_side - th_r) * R)
            a, gloss, depth = rivets(depth, a, gloss, d, 2.1)
    # heat: blue and straw temper near the head, soot near the venturi
    a = heat_tint(a, z, np.arctan2(y - BY, x), 61, ss(560, 690, z) * .8)
    return a, gloss, depth


def band(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    a, gloss, depth, grime = iron(ctx, 17)
    th = np.arctan2(y - BY, x)
    a = heat_tint(a, z, th, 77, .8)
    for z0, z1, r in M.BANDS:
        zm = (z0 + z1) / 2; inb = (z > z0 - 1) & (z < z1 + 1)
        n = 28; k = np.round(th / (2 * np.pi) * n); d = np.hypot((th - k * 2 * np.pi / n) * r, z - zm)
        a2, g2, d2 = rivets(depth, a, gloss, d, 2.4)
        a = np.where(inb[..., None], a2, a); gloss = np.where(inb, g2, gloss); depth = np.where(inb, d2, depth)
    return a, gloss + .04, depth


def head(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    a, gloss, depth, grime = iron(ctx, 41, IRON, wear=False)
    p = ctx.P
    wr = ridged(np.stack((x * .045, (y - BY) * .07, z * .03), -1), 3, seed=12)
    brow = 0
    for side in (1, -1):
        c = M.head_point(np.pi / 2 - side * np.radians(44), 770)
        brow = np.maximum(brow, np.exp(-np.sum((p - c) ** 2, -1) / (2 * 26 ** 2)))
    wrinkle = ss(.55, .9, wr) * (.35 + .65 * brow)
    depth = depth + .55 * wrinkle - .15 * brow
    a = mix(a, SOOT, .45 * wrinkle)
    a = mix(a, BRIGHT, .22 * ss(.35, .8, brow) * ss(.45, .75, fbm(p * .05, 2, seed=44)))
    # forged: shallow hammer dents over the whole skull
    hammer = fbm(p * .07, 3, seed=5)
    depth = depth + .35 * (hammer - .5)
    a = mix(a, IRON_WARM, .3 * ss(.5, .75, hammer))
    # glowing eyes in the sockets: ember iris, black slit
    for side in (1, -1):
        c = M.head_point(np.pi / 2 - side * np.radians(68), 776)
        d = p - c
        dz, dv = d[..., 2], np.hypot(d[..., 0], d[..., 1]) * np.sign(d[..., 1])
        r = np.hypot(dz / 9.5, dv / 7.0)
        iris = 1 - ss(.85, 1.05, r)
        a = mix(a, mix(EMBER, EMBER_CORE, ss(.75, .0, r)), iris)
        a = mix(a, EMBER_DEEP, (1 - ss(1.0, 1.6, r)) * (1 - iris) * .9)
        slit = (1 - ss(.22, .34, r)) * iris                 # a round, darker burning pupil with a hot ring
        a = mix(a, EMBER_DEEP, .85 * slit)
        a = mix(a, EMBER_CORE, (ss(.30, .40, r) - ss(.48, .62, r)) * iris * .8)
        gloss = lerp(gloss, .62, iris)
        depth = depth + .4 * iris * (1 - slit) - .3 * slit
    # nostrils on the snout
    for side in (1, -1):
        c = M.head_point(np.pi / 2 - side * .20, 816)
        d = np.linalg.norm(p - c, axis=-1)
        pit = 1 - ss(3.6, 5.4, d)
        a = mix(a, mix(SOOT, EMBER, .6 * (1 - ss(0, 3.5, d))), pit)
        depth = depth - .8 * pit
    # heat and soot toward the lips
    th = np.arctan2(y - BY, x)
    a = heat_tint(a, z, th, 53, .35 * ss(740, 810, z))
    lipward = ss(800, 834, z)
    a = mix(a, SOOT, .35 * lipward)
    return a, gloss, depth


@lru_cache(maxsize=1)
def _lip_radii():
    t = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    o = M.head_point(t, M.front_z(t))[:, :2]; m = M.mouth_point(t)
    ao = np.arctan2(o[:, 1] - BY, o[:, 0]); am = np.arctan2(m[:, 1] - BY, m[:, 0])
    i, j = np.argsort(ao), np.argsort(am)
    return ao[i], np.hypot(o[i, 0], o[i, 1] - BY), am[j], np.hypot(m[j, 0], m[j, 1] - BY)


def lip(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    a, gloss, depth, grime = iron(ctx, 71, wear=False)
    ao_, ro, am, rm = _lip_radii()
    th = np.arctan2(y - BY, x); r = np.hypot(x, y - BY)
    r_o = np.interp(th, ao_, ro, period=2 * np.pi); r_m = np.interp(th, am, rm, period=2 * np.pi)
    w = np.clip((r - r_m) / np.maximum(r_o - r_m, 1), 0, 1)        # 0 at the mouth edge, 1 at the outer edge
    n = fbm(ctx.P * .09, 3, seed=19)
    heat = np.clip(1 - ss(.30, .97, w + .2 * (n - .5)), 0, 1)
    a = mix(a, SOOT, .45 * (1 - heat))
    col = mix(EMBER_DEEP, EMBER, ss(.35, .85, heat)); col = mix(col, EMBER_HOT, ss(.8, 1, heat) * .7)
    a = mix(a, col, heat)
    # gum ridges between the fangs: short pleats running inward
    pleat = .5 + .5 * np.cos(th * 34 + 2 * n)
    depth = depth + .35 * pleat * ss(.1, .6, w) * (1 - ss(.7, 1, w))
    a = mix(a, SOOT, .3 * pleat * ss(.3, .8, w))
    gloss = lerp(gloss, .48, heat)
    return a, gloss, depth, 1 + 1.2 * heat


def gullet(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    th = np.arctan2(y - BY, x)
    n = fbm(ctx.P * .06, 3, seed=29)
    deep = ss(835, 640, z + 18 * (n - .5))
    col = mix(EMBER_DEEP, EMBER, ss(.05, .45, deep)); col = mix(col, EMBER_HOT, ss(.45, .8, deep)); col = mix(col, EMBER_CORE, ss(.82, 1, deep))
    ring = .5 + .5 * np.sin(z * 2 * np.pi / 13 + 1.5 * np.sin(th * 3))
    fold = .5 + .5 * np.cos(th * 11 + .05 * z)
    lipward = 1 - ss(790, 826, z)
    a = mix(col, SOOT, .55 * (1 - lipward) * (1 - deep))
    a = mix(a, a * .45, .5 * (1 - ring) * (1 - .5 * deep))
    depth = .45 * ring + .25 * fold * (1 - lipward)
    gloss = .35 + .25 * deep
    return a, gloss, depth, np.clip(1 / np.maximum(ctx.ao, .2), 1, 4) * (.4 + .6 * deep)


def throat(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    r = np.hypot(x, y - BY)
    n = fbm(ctx.P * .08, 3, seed=33)
    col = mix(EMBER_CORE, EMBER_HOT, ss(10, 46, r + 8 * (n - .5)))
    ripple = .5 + .5 * np.sin(r * .55 + 3 * n)
    a = mix(col, EMBER, .25 * ripple * ss(15, 45, r))
    return a, .5 + 0 * r, .3 * ripple, np.clip(1 / np.maximum(ctx.ao, .2), 1, 5)


def fang(ctx):
    s = ctx.S; L = max(float(ctx.size_mm[0]), 1.0); f = np.clip(s / L, 0, 1)
    grain = value(ctx.P * (.6, .6, 1.4), seed=3)
    n = fbm(ctx.P * .2, 3, seed=8)
    col = mix(srgb('#2b2724'), srgb('#8f877b'), ss(.05, .55, f))
    col = mix(col, srgb('#ddd5c4'), ss(.5, .95, f))
    col = mix(col, SOOT, .35 * (1 - ss(0, .25, f)) + .15 * ss(.6, .8, n))
    # ember glow on the side that faces into the throat
    toward = -(ctx.P[..., 0] * ctx.N[..., 0] + (ctx.P[..., 1] - BY) * ctx.N[..., 1]) / np.maximum(np.hypot(ctx.P[..., 0], ctx.P[..., 1] - BY), 1)
    col = mix(col, EMBER, .35 * ss(.2, .9, toward) * (1 - ss(.6, 1, f)))
    ridges = .5 + .5 * np.sin(f * 30 + grain * 2)
    return col, .32 + .35 * f, .08 * ridges * (1 - f)


def chain(ctx):
    a, gloss, depth, grime = iron(ctx, 87)
    cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss)
    out = ss(.2, .9, ctx.N[..., 1] * .5 + .5)
    worn = ss(.01, .05, cvx) * (.4 + .6 * out)
    a = mix(a, RUST, .35 * ss(.4, .7, grime))
    a = mix(a, srgb('#b3ab9c'), .55 * worn)
    return a, gloss + .12 * worn, depth


def housing(ctx, key):
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    a, gloss, depth, grime = iron(ctx, 95)
    if key == 'spotter':
        face = ss(.8, .97, ctx.N[..., 0])
        u, v = z - (M.SPOTTER_Z[0] + 7), y - 11.0
    else:
        face = ss(.8, .97, np.abs(ctx.N[..., 0]))
        u = np.where(x > 0, z - (M.HOUSING_Z[0] + 11), (M.HOUSING_Z[1] - 11) - z)
        v = y + 33.0
    a, gloss, depth = relieve(ctx, a, gloss, depth, sample(small_panel(key), u, v, face), grime)
    return a, gloss, depth


def grip(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    p = np.stack((x * .2, y * .06, z * .2), -1)
    fig = fbm(p, 4, seed=55)
    crack = ss(.80, .95, ridged(np.stack((x * .09, y * .05, z * .09), -1), 3, seed=21))
    a = mix(CHAR_BROWN, CHAR, .45 + .45 * fig)
    a = mix(a, SOOT, .8 * crack)
    a = mix(a, EMBER_DEEP, .45 * crack * ss(.45, .75, fbm(p * 2, 2, seed=4)))
    palm = np.exp(-((y + 70) / 30) ** 2)
    a = mix(a, srgb('#5a3b2a'), .18 * palm * (1 - crack))
    gloss = .2 + .1 * palm + .06 * fig
    depth = .12 * (fig - .5) - .45 * crack
    return a, gloss, depth


def paint(ctx):
    m = ctx.chart.material; name = ctx.chart.name
    ao = 1.0
    if m == 'tube':
        a, gloss, depth = tube(ctx)
    elif m == 'band':
        a, gloss, depth = band(ctx)
    elif m == 'head':
        a, gloss, depth = head(ctx)
    elif m == 'lip':
        a, gloss, depth, ao = lip(ctx)
    elif m == 'gullet':
        a, gloss, depth, ao = gullet(ctx)
    elif m == 'throat':
        a, gloss, depth, ao = throat(ctx)
    elif m == 'fang':
        a, gloss, depth = fang(ctx)
    elif m == 'chain':
        a, gloss, depth = chain(ctx)
    elif m in ('housing', 'spotter'):
        a, gloss, depth = housing(ctx, m)
    elif m == 'grip':
        a, gloss, depth = grip(ctx)
    elif m == 'glass':
        n = fbm(ctx.P * .1, 2, seed=2)
        a = mix(srgb('#0c1012'), srgb('#3a1408'), .5 * n); gloss = .85 + 0 * n; depth = 0 * n
    elif m in ('soot', 'venturi-in'):
        a, gloss, depth, _ = iron(ctx, 13, SOOT)
        a = mix(a, SOOT, .6)
    else:   # venturi, iron, steel, rest, sight
        tone = {'steel': srgb('#3b3a37'), 'venturi': IRON}.get(m, IRON)
        a, gloss, depth, _ = iron(ctx, 7 + len(m), tone)
        if m == 'venturi':
            x, y, z = np.moveaxis(ctx.P, -1, 0)
            a = heat_tint(a, z, np.arctan2(y - BY, x), 91, .45)
            a = mix(a, SOOT, .5 * (1 - ss(-34, 10, z)))
        if m == 'steel':
            gloss = gloss + .1
    out = dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .08, .82), height=(np.asarray(depth) * .001).astype(np.float32),
               metallic=metallic(ctx.chart))
    if not np.isscalar(ao):
        out['ao'] = np.asarray(ao, np.float32)
    return out


def preview(out):
    """Flat previews of every relief canvas (seconds), for checking motifs before a bake."""
    from pathlib import Path
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    items = [('side-%s-%s' % (k, 'r' if s > 0 else 'l'), side_panel(k, s)) for k in 'AB' for s in (1, -1)]
    items += [('top-%s' % k, top_strip(k)) for k in 'AB'] + [(k, small_panel(k)) for k in ('spotter', 'housing')]
    for name, cv in items:
        img = np.empty((*cv.panel.shape, 3), np.float32); img[:] = .10
        img = mix(img, SOOT * 1.5, cv.panel)
        img = mix(img, mix(EMBER_DEEP, EMBER, .6), cv.ember)
        img = mix(img, COPPER, cv.flame * (1 - cv.fig) * (.4 + .6 * cv.polish))
        img = mix(img, RELIEF_BRIGHT, cv.fig * (.5 + .5 * cv.polish))
        img = mix(img, RELIEF_BRIGHT * .7, cv.border)
        img = mix(img, (.02, .02, .02), .8 * cv.cut)
        Image.fromarray((np.clip(img[::-1], 0, 1) ** (1 / 2.2) * 255).astype('u1')).save(out / f'{name}.png')
        print(out / f'{name}.png')
