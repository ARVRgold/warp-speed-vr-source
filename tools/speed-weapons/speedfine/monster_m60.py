"""MAMMOTH (m60): the last of its kind and it formed a band. Woolly head on the receiver with a turquoise mohawk that stands up over the feed
cover, one tusk past the breech, and a trunk down the handguard holding up the drummer (a mouse, same haircut). The stock is the cave wall
where the hunters painted what happened. Rust, turquoise, bone, ink."""
import numpy as np
from .monster_kit import path, shaggy, ellipse, horn, ribbon, star, resample, normals
from .monster_paint import rule
from .monster_shared_B import ramp, glow, lid, dot, puff

ID, LABEL = 'mammoth', 'MAMMOTH'
INK, GROUND = '#120a0c', '#5c1c10'
RUST, RUST_D, RUST_L, TUR, TUR_D, TUR_L, BONE, BONE_D, SAND, SAND_D, YEL, PINK = '#c43f17', '#661809', '#ff9b5c', '#1fd6cc', '#067482', '#b8fff4', '#fff0d2', '#c98f4e', '#f0cf94', '#c48a45', '#ffd52e', '#ff8f9e'

QUIET = [rule('dark', z=(464, 1000)), rule('black', z=(206, 336), y=(79.5, 130), x=(0, 9)), rule('black', z=(-310, -262), y=(75.5, 120)), rule('rubber', z=(-500, -479.5)), rule('grip', z=(-70, 34), y=(-160, -31), x=(0, 45)), rule('black', z=(18, 96), y=(-66, -31), x=(0, 45)), rule(TUR, z=(42, 56), y=(-60, -31), x=(0, 5)),
         rule(RUST, slot='m60-donor#0', face='top'), *[rule(SAND, slot='m60-donor#0', face=f) for f in ('front', 'back', 'bottom')], rule('black', slot='m60-main#8', z=(-250, -214)), rule('bright', slot='m60-main#10'), rule('black', z=(174, 187)), rule('black', z=(452, 466))]
WEAR = [((0, 62, -478), 50, .9), ((0, -96, -474), 50, 1.0), ((-160, -78, 0), 90, .9), ((0, -8, 440), 60, .7), ((0, -30, -80), 50, .7), ((0, 92, 60), 40, .5)]


def hide(cv, seed):
    R = cv.rect(-340, 186, -60, 140); cv.put(R, RUST_D); cv.screen(R, lambda u, v: np.clip((30 - v) / 70 + .10, 0, .8) + 0 * u, INK, 3.0); f = lambda u, v: 262 + 14 * np.sin(u / 41.0) - 10 * np.cos(v / 23.0)                                # noqa: E731
    cv.fur(R, f, 30, 2.0, 15, seed=seed, curl=.12); cv.fur(R, f, 24, 1.6, 17, RUST, seed=seed + 1, curl=.12)


def ice(cv, seed):
    """Handguard: a turquoise blast behind the trunk."""
    B = cv.rect(180, 480, -60, 140); cv.put(B, TUR); cv.screen(B, glow((372, 40), 46, .0, 190, .9), TUR_D, 3.0)
    with cv.inside(B): cv.rays((372, 38), 60, 250, 30, 1.9, seed=seed)


def wall(cv, seed):
    """The stock: what the hunters saw."""
    out = shaggy([(-318, 130), (-322, 60), (-330, 20), (-322, -20), (-318, -80)], 13, 12, -.2, seed, closed=False); W = cv.put(cv.mask(np.vstack([out, [(-560, -150), (-560, 130)]]), world=True), SAND); rng = np.random.default_rng(seed); cv.screen(W, lambda u, v: np.clip((np.interp(u, [-480, -320], [-50, 20]) - v) / 90 + .30, 0, .7), SAND_D, 2.8)
    with cv.inside(W):
        for _ in range(9): q = (rng.uniform(-476, -340), rng.uniform(-90, 100)); cv.brush([q, (q[0] + 7, q[1] - 9), (q[0] + 3, q[1] - 19)], 1.0, SAND_D, taper=(.1, .6), smooth=False)
        # the beast, in rust and with its hair
        with cv.at((-428, 4), 1.32, 2):
            cv.put(cv.mask(path([(-34, 6), (-28, 24), (-8, 28), (6, 36), (20, 34), (28, 20), (30, 4), (37, -8), (46, -10), (47, -5), (42, -3), (37, 6), (26, -2), (22, -4), (24, -26), (13, -26), (11, -10), (-10, -10), (-12, -28), (-23, -28), (-24, -10)], True)), RUST)
            for i in range(6): cv.brush([(-4 + i * 5, 29 + min(i, 3) * 1.8), (-9 + i * 5.5, 46 + (i % 2) * 5)], 2.0, TUR_D, taper=(0, .6), smooth=False)
            cv.brush([(27, 6), (38, 4), (46, 12)], 2.2, BONE, taper=(0, .5)); cv.brush([(-33, 10), (-41, 2)], 1.6, RUST, taper=(0, .5)); dot(cv, (20, 20), 2.0, color=SAND)
        # three men who would rather be elsewhere
        for x, y, s, k in ((-352, 30, 1.1, 0), (-372, -34, 1.0, 1), (-458, -56, .0, 1)):
            if not s: continue
            with cv.at((x, y), s, -4):
                cv.shape(ellipse((3, 19), 4.4), INK, 0, smooth=False); cv.brush([(2, 15), (-1, 0)], 2.4, taper=(0, 0), smooth=False); cv.brush([(-1, 0), (8, -6), (6, -15)], 2.0, taper=(0, .1), smooth=False); cv.brush([(-1, 0), (-7, -9), (-15, -8)], 2.0, taper=(0, .1), smooth=False)
                cv.brush([(2, 12), (11, 17), (14, 26)], 1.8, taper=(0, .1), smooth=False); cv.brush([(2, 12), (-7, 15), (-9, 25)], 1.8, taper=(0, .1), smooth=False)
                if k == 0: cv.brush([(6, 36), (24, 14)], 1.5, RUST_D, taper=(0, 0), smooth=False); cv.shape([(3, 40, 1), (4, 34, 1), (9, 37, 1)], RUST_D, 0)
    cv.brush(out, 2.4, taper=(0, 0), smooth=False)


def hand(cv, c, s, deg, col):
    """A palm blown on the wall in paint."""
    with cv.at(c, s, deg):
        P = cv.put(cv.mask(star((0, 6), 34, 42, 26, 3, 0, .16)), col); m = [cv.mask(path([(-13, -20), (-15, 2), (-10, 11), (10, 11), (14, 0), (11, -20)], True))]
        for x, d, L in ((-11, 16, 22), (-3.5, 5, 27), (4.5, -4, 26), (12, -15, 20)): r = np.radians(d); m.append(cv.mask(ribbon(path([(x, 6), (x - np.sin(r) * L, 8 + np.cos(r) * L)]), [4.4, 4.2, 3.4])))
        m.append(cv.mask(ribbon(path([(-10, -10), (-21, -2), (-27, 8)]), [5, 4.6, 3.4]))); cv.put(cv.union(*m), SAND)


def box(cv, seed):
    """The ammunition box on the left: the band's signatures."""
    B = cv.rect(-60, 54, -90, 26.5); cv.put(B, SAND); cv.screen(B, ramp(26, .15, -80, .7, 'v'), SAND_D, 2.8)
    with cv.inside(B): hand(cv, (-24, -14), .92, 12, RUST); hand(cv, (24, -46), .84, -10, TUR_D); hand(cv, (28, 6), .5, -20, INK); hand(cv, (-34, -64), .5, 24, INK)
    cv.put(cv.rect(-64, 58, 20, 30), RUST); cv.brush([(-60, 20), (54, 20)], 1.6, taper=(0, 0), smooth=False)


def mohawk(cv, seed):
    rng = np.random.default_rng(seed)
    for z in np.arange(-318, -196, 13.0): L = rng.uniform(26, 38); cv.shape(horn((z, 66), (z - 16, 74 + L), 17, 2, power=.6), TUR, 1.9, tone=TUR_D, R=6, smooth=False)                  # down the neck
    for i, z in enumerate(np.linspace(-190, -72, 9)): a = np.radians(np.interp(i, [0, 8], [118, 52])); L = 64 + 9 * (i % 2); b = np.array([z, np.interp(i, [0, 3, 6, 8], [62, 72, 68, 58])]); cv.shape(horn(b, b + L * np.array([np.cos(a), np.sin(a)]), 21, -4, power=.75), TUR, 3.0, tone=TUR_D, R=10, hi=TUR_L, smooth=False)


def trunk(cv, seed):
    p = resample(path([(-92, 38), (-56, 36), (-10, 28), (50, 30), (110, 40), (176, 34), (236, 14), (292, 8), (338, 18), (360, 42), (350, 62)]), 1.0); n = len(p); s = np.linspace(0, 1, n); w = np.interp(s, [0, .1, .4, .7, .9, 1], [27, 26, 20, 15, 11, 9.5]); T = cv.shape(ribbon(p, w), RUST, 2.6, tone=RUST_D, R=20, depth=.6, smooth=False, drop=(INK, 2, -6)); nn = normals(p)
    with cv.inside(T):
        for i in range(20, n - 6, 13): k = w[i]; cv.brush([p[i] + nn[i] * k, p[i] + nn[i] * k * .35 + (3, 0), p[i] - nn[i] * k * .25], [2.0, 1.6, .8], taper=(0, .5))
        cv.brush(p[:int(n * .9)] + nn[:int(n * .9)] * (w * .55)[:int(n * .9), None], 1.8, RUST_L, taper=(.1, .3), smooth=False)
    e = p[-1]; d = p[-1] - p[-5]; d /= np.linalg.norm(d); m = np.array([-d[1], d[0]]); cv.shape([tuple(e - m * 10) + (1,), tuple(e + d * 9 - m * 8), tuple(e + d * 5), tuple(e + d * 9 + m * 8), tuple(e + m * 10) + (1,)], PINK, 2.0, tone=RUST, R=6)


def tusk(cv, pts, w, seed):
    p = resample(path(pts), 1.0); n = len(p); s = np.linspace(0, 1, n); ww = np.interp(s, [0, .15, .6, 1], [w * .9, w, w * .7, .4]); T = cv.shape(ribbon(p, ww), BONE, 2.6, tone=BONE_D, R=w, depth=.55, smooth=False, drop=(INK, 2, -5), hi='#ffffff'); nn = normals(p)
    with cv.inside(T):
        for i in (14, 24, 33, 78, 86, 150): cv.brush([p[min(i, n - 1)] - nn[min(i, n - 1)] * ww[min(i, n - 1)], p[min(i, n - 1)] + (2, 0), p[min(i, n - 1)] + nn[min(i, n - 1)] * ww[min(i, n - 1)] * .4], 1.1, taper=(0, .6))
        cv.put(cv.mask(ribbon(p[int(n * .60):int(n * .69)], ww[int(n * .60):int(n * .69)] + 1)), TUR); cv.brush([p[int(n * .60)] - nn[int(n * .60)] * 14, p[int(n * .60)] + nn[int(n * .60)] * 14], 1.4, taper=(0, 0), smooth=False); cv.brush([p[int(n * .69)] - nn[int(n * .69)] * 14, p[int(n * .69)] + nn[int(n * .69)] * 14], 1.4, taper=(0, 0), smooth=False)


def head(cv, seed):
    # far tusk, trunk, then the skull over their roots
    tusk(cv, [(-70, 8), (0, -10), (70, -6), (128, 16), (160, 44)], 10, seed + 1); trunk(cv, seed)
    out = [(-196, 40), (-186, 68), (-152, 82), (-112, 78), (-82, 62), (-66, 44), (-64, 20), (-78, 4), (-92, -12), (-118, -26), (-156, -24), (-188, 0)]; fur = lambda u, v, a, b: np.clip((-84 - u) / 18, 0, 1) if v < 60 else .35                     # noqa: E731
    H = cv.shape(shaggy(out, 15, 11, .35, seed, where=fur), RUST, 2.8, tone=RUST_D, R=30, depth=.55, smooth=False, feather=9, hi=None, drop=(INK, 2, -6))
    with cv.inside(H):
        f = lambda u, v: 250 + (u + 130) * .5; T = cv.mask(path([(-196, 50), (-150, 84), (-104, 80), (-96, 62), (-130, 56), (-170, 34)], True), world=True); cv.fur(T, f, 17, 1.3, 11, seed=seed + 3, curl=.12); cv.fur(T, f, 12, .9, 13, RUST_L, seed=seed + 4, curl=.12)               # noqa: E731
        for a, b, w, k in (((-74, 40), (-90, 34), 2.0, 1), ((-72, 30), (-90, 25), 2.0, 1), ((-74, 20), (-90, 17), 1.8, 1), ((-116, -26), (-108, -8), 2.4, 1), ((-134, -28), (-126, -8), 2.4, 1), ((-154, -26), (-144, -6), 2.4, 1)): cv.stripe(a, b, w, k)
    # mouth corner, near tusk
    M = cv.shape([(-104, 0, 1), (-90, 5), (-74, 3, 1), (-82, -8), (-96, -10)], '#4d0716', 2.0); tusk(cv, [(-92, 2), (-50, -20), (14, -26), (86, -12), (146, 22), (176, 66)], 13.5, seed); cv.shape(ribbon(path([(-104, 12), (-92, 9), (-82, 12)]), [7, 9, 7]), RUST, 2.0, tone=RUST_D, R=7, smooth=False)
    # ear with a safety pin
    E = cv.shape([(-164, 44, 1), (-146, 52), (-134, 40), (-136, 18), (-148, -2), (-160, -8, 1), (-172, 6), (-176, 28)], RUST, 2.6, tone=RUST_D, R=12, feather=5, rim=TUR, rimw=2.4); cv.shape([(-160, 36), (-148, 40), (-144, 24), (-154, 6), (-164, 16)], PINK, 1.6, tone=RUST, R=8)
    for w, c in ((2.6, None), (1.3, YEL)): cv.brush([(-168, 6), (-152, -6)], w, c, taper=(0, 0), smooth=False); cv.brush([(-152, -6), (-147, -11), (-152, -14), (-172, -1), (-174, 4), (-168, 6)], w, c, taper=(0, 0))
    # eye: small, yellow, had enough
    e = lid(cv, [(-122, 40, 1), (-112, 48), (-98, 50), (-88, 42, 1), (-98, 34), (-112, 33)], YEL, '#ff8a12', 2.6)
    with cv.inside(e): dot(cv, (-101, 41.5), 5.4); dot(cv, (-103, 44), 1.8, color='#ffffff')
    cv.shape([(-130, 46, 1), (-116, 60), (-96, 60), (-80, 44, 1), (-96, 49.5), (-114, 49)], RUST, 2.4, tone=RUST_D, R=6, hi=RUST_L); cv.brush([(-120, 30), (-104, 25), (-90, 30)], 1.8); cv.brush([(-114, 23), (-103, 20), (-94, 23)], 1.3)
    with cv.at((-128, 18), 1.0, 28): cv.shape([(-13, -4), (13, -4), (13, 4), (-13, 4)], BONE, 1.6, tone=BONE_D, R=4); cv.shape([(-4.5, -4.5, 1), (4.5, -4.5, 1), (4.5, 4.5, 1), (-4.5, 4.5, 1)], '#ffd9a8', .9)


def mouse(cv, c, s):
    """On sticks."""
    with cv.at(c, s):
        cv.brush([(-4, -20), (-22, -22), (-30, -10), (-40, -12)], 2.8, taper=(0, .3)); cv.brush([(-4, -20), (-22, -22), (-30, -10), (-40, -12)], 1.5, PINK, taper=(0, .3))
        for i, a in enumerate((128, 110, 92, 74, 56)): r = np.radians(a); cv.shape(horn((np.cos(r) * 10, 20 + np.sin(r) * 8), (np.cos(r) * 36, 20 + np.sin(r) * 34), 10, 0, power=.6), RUST, 1.7, tone=RUST_D, R=4, smooth=False)
        for sg in (-1, 1): cv.shape(ribbon(path([(sg * 9, -4), (sg * 22, 0), (sg * 26, 12)]), [4, 3.6, 3.2]), BONE, 1.7, tone=BONE_D, R=4, smooth=False); cv.brush([(sg * 20, 8), (sg * 38, 26)], 2.8, taper=(0, 0), smooth=False); cv.brush([(sg * 20, 8), (sg * 38, 26)], 1.5, YEL, taper=(0, 0), smooth=False)
        cv.shape([(-13, 2), (0, 6), (13, 2), (15, -16), (8, -25), (-8, -25), (-15, -16)], BONE, 2.0, tone=BONE_D, R=10); [cv.shape(ellipse((sg * 7, -26), 7, 3.6), PINK, 1.5, tone=RUST, smooth=False) for sg in (-1, 1)]
        for sg in (-1, 1): cv.shape(ellipse((sg * 17, 26), 11), BONE, 2.0, tone=BONE_D, R=8, smooth=False); cv.shape(ellipse((sg * 17, 25.6), 6.6), PINK, 1.2, tone=RUST, R=5, smooth=False)
        cv.shape([(-15, 18), (-9, 28), (0, 30), (9, 28), (15, 18), (8, 6), (0, 2), (-8, 6)], BONE, 2.0, tone=BONE_D, R=10); [(cv.shape(ellipse((sg * 6, 18), 4.6, 5.4), '#ffffff', 1.3, smooth=False), dot(cv, (sg * 5, 17.4), 2.0)) for sg in (-1, 1)]; dot(cv, (0, 9), 3.0, 2.2); cv.brush([(-5, 6), (0, 3.6), (6, 7)], 1.3); cv.shape([(-2, 4.4, 1), (3, 4.4, 1), (2.6, -1, 1), (-1.6, -1, 1)], '#ffffff', 1.0)
        cv.brush([(-14, 25), (-5, 22)], 1.7); cv.brush([(14, 25), (5, 22)], 1.7)


def scene(cv, seed, left_):
    hide(cv, seed); ice(cv, seed); mohawk(cv, seed); wall(cv, seed); head(cv, seed); mouse(cv, (405, 33), 1.12)
    if left_: box(cv, seed)


def right(cv): scene(cv, 3, False)


def left(cv): scene(cv, 8, True)


def top(cv):
    """What the player looks at all match: the mohawk from above, swept back at them."""
    rng = np.random.default_rng(5); cv.put(cv.rect(-700, 700, -120, 120), RUST_D); R = cv.rect(-345, 186, -120, 120); cv.fur(R, 180, 30, 2.0, 14, seed=4, curl=.2); cv.fur(R, 180, 24, 1.6, 16, RUST, seed=5, curl=.2)
    B = cv.rect(180, 480, -120, 120); cv.put(B, TUR); cv.screen(B, ramp(190, .55, 330, .05), TUR_D, 3.0)
    with cv.inside(B): [cv.brush([(196 + rng.uniform(0, 40), x), (330 + rng.uniform(-40, 10), x * 1.05)], 2.4, taper=(.05, .9), smooth=False) for x in (-26, -14, 12, 24)]
    for i, z in enumerate(np.arange(-292, 120, 27.0)):                         # back ones first, the front of the hair lies on top
        for sg in ((-1, 1) if i % 2 else (1, -1)): a = np.array([z + 6 * sg, sg * 7.0]); cv.shape(horn(a, a + (-72 + rng.uniform(-6, 6), sg * rng.uniform(12, 20)), 22, -sg * 5, power=.8), TUR, 2.4, tone=TUR_D, R=8, hi=TUR_L, smooth=False)
        cv.shape(horn((z + 14, 0), (z - 66, rng.uniform(-3, 3)), 21, 0, power=.8), TUR, 2.4, tone=TUR_D, R=8, hi=TUR_L, smooth=False)
    W = cv.put(cv.mask(np.vstack([shaggy([(-318, 130), (-326, 40), (-320, 0), (-326, -40), (-318, -130)], 13, 12, -.2, 3, closed=False), [(-700, -130), (-700, 130)]]), world=True), SAND); cv.screen(W, ramp(-480, .45, -330, .1), SAND_D, 2.8)
