"""BLACK RAM (fal): head down and charging. Front face with two great curled horns on the receiver, black wool over the stock, hooves through
a brick wall on the handguard. On the magazine: the sheep one counts at night, and one that does not belong. Ultramarine, bone, ink and amber."""
import numpy as np
from .monster_kit import path, shaggy, ellipse, horn, ribbon, star, resample, normals
from .monster_paint import rule
from .monster_shared_B import ramp, glow, lid, dot, curls, fleece, puff

ID, LABEL = 'blackram', 'BLACK RAM'
INK, GROUND = '#080a16', '#0f1c6b'
BLU, BLU_D, BLU_L, NAVY, SKY, BONE, BONE_D, BONE_L, AMB, AMB_D, RED = '#2350ff', '#0b1c8c', '#8fb4ff', '#141b4d', '#58a6ff', '#fff0d2', '#c98f4e', '#fffaf0', '#ffb01f', '#e0560b', '#ff4a26'

QUIET = [rule('black', z=(-92, -72), y=(75.5, 110), x=(0, 9)), rule('dark', z=(472, 800)), rule('black', z=(478, 526), y=(70, 110)), rule('rubber', z=(-400, -357.5)), rule('grip', z=(-60, 10), y=(-130, -5)), rule('black', z=(10, 106), y=(-60, -8.5)),
         rule('dark', z=(107, 201), y=(46, 66), x=('s', 6, 40)), rule(AMB, z=(52, 72), y=(-34, -9), x=(0, 5)), rule(BLU, z=(-106, -89), y=(5, 80), face='back'), rule('art', slot=1), rule('bright', slot=2), rule(AMB, slot=2, y=(68, 110)), rule('black', z=(224, 230.5)), rule('black', z=(466, 472.5))]
WEAR = [((0, 64, -360), 50, .9), ((0, -90, -355), 50, 1.0), ((0, -126, 160), 55, 1.0), ((0, 44, 470), 50, .7), ((0, -4, 200), 40, .8)]


def wool(cv, seed):
    R = cv.rect(-410, 60, -140, 130); cv.put(R, BLU); cv.screen(R, lambda u, v: np.clip((np.interp(u, [-370, -230, -100, 60], [-10, 22, 40, 40]) - v) / 90 + .12, 0, .8), BLU_D, 2.8)
    fleece(cv, cv.rect(-410, -91, -110, 124), 27, 16.5, 2.3, BLU, BLU_D, BLU_L, seed)
    # tail and haunch line
    cv.put(cv.rect(-357, -345, -140, 130), AMB); cv.brush([(-345, -120), (-345, 100)], 1.8, taper=(0, 0), smooth=False)


def ground(cv, seed):
    """Behind the head: a slab of amber light; below it the dark lower."""
    B = cv.rect(-98, 226, -10, 118); cv.put(B, AMB); cv.screen(B, glow((62, 44), 60, .0, 190, .95, .6), AMB_D, 3.0)
    with cv.inside(B): cv.rays((62, 40), 58, 230, 46, 1.35, seed=seed, jitter=.6)
    L = cv.rect(-96, 214, -12, 13.5); cv.put(L, NAVY); cv.screen(L, ramp(-10, .7, 14, .1, 'v'), INK, 2.6); cv.put(cv.rect(-110, -91, -20, 118), BLU); cv.brush([(-91, 12), (-91, 118)], 1.8, taper=(0, 0), smooth=False)


def spiral(cv, c, r0, r1, a0, turns, w0, w1, sg=1):
    """A ram's horn: a band that coils outward from the brow and ends in a point, ridged all the way."""
    t = np.linspace(0, 1, 150); g = np.radians(a0) + sg * t * 2 * np.pi * turns; r = r0 + (r1 - r0) * t ** .85; p = np.asarray(c) + np.stack([r * np.cos(g) * 1.12, r * np.sin(g)], 1); w = w0 + (w1 - w0) * t ** 1.15; return p, w


def horns(cv, seed):
    for sg in (-1, 1):
        # outer end first: the coil passes under its own root
        t = np.linspace(0, 1, 170); g = np.radians(118) - t * np.radians(468); r = 33 - 21.5 * t ** .95; c = np.array([56, 6.0]); p = c + np.stack([r * 1.18 * np.cos(g), r * np.sin(g)], 1); root = path([(13, 33), (22, 40), tuple(p[0]), tuple(p[6])])[:-6]; p = np.vstack([root, p]); p = resample(p, 1.0); n = len(p); s = np.linspace(0, 1, n); w = np.interp(s, [0, .10, .35, .6, .85, 1], [13.5, 15.5, 13.5, 9.5, 5.0, .6]); q = p * (sg, 1); hw = w
        # draw from the tip back to the root, in overlapping rings
        cv.shape(ribbon(q, hw + 1.6), INK, 0, smooth=False); step = 7; idx = list(range(0, n - 1, step))
        for i in idx[::-1]:
            a, b = max(0, i - 2), min(n - 1, i + step + 1); seg = q[a:b + 1]; H = cv.shape(ribbon(seg, hw[a:b + 1] * np.linspace(1.0, 1.05, b + 1 - a)), BONE, 0, smooth=False); m = cv.mask(ribbon(q, hw))
            with cv.inside(H): cv.screen(H, .08, BONE_D, 2.2)
        H = cv.mask(ribbon(q, hw)); nx, ny, nz, D = cv.form(H, 8); L = cv.light; lit = nx * L[0] + ny * L[1] + nz * L[2]; cv.screen(H, np.clip((.55 - lit) / .7, 0, .85), BONE_D, 2.4); nn = normals(q)
        with cv.inside(H):
            for i in range(26, n - 6, 7): k = hw[i] * 1.1; d = np.array([nn[i, 1], -nn[i, 0]]) * 2.6; cv.brush([q[i] - nn[i] * k, q[i] + d, q[i] + nn[i] * k], 1.35 if hw[i] > 6 else .9, taper=(.05, .05))
        cv.put(cv.contour(cv.world(ribbon(q, hw)), 2.0))


def face(cv, c, s, seed=3):
    with cv.at(c, s):
        # wool collar behind the head
        cv.shape(shaggy([(-40, 34), (0, 44), (40, 34), (46, 0), (34, -34), (0, -46), (-34, -34), (-46, 0)], 7, 12, .1, seed), BLU, 2.4, tone=BLU_D, R=16, smooth=False, feather=6)
        horns(cv, seed)
        # ears under the horns
        for sg in (-1, 1): cv.shape([(sg * 17, 8, 1), (sg * 34, 6), (sg * 54, -8, 1), (sg * 44, -13), (sg * 26, -8), (sg * 17, -4, 1)], NAVY, 2.0, tone=INK, R=8, rim=SKY); cv.shape([(sg * 24, 3, 1), (sg * 36, 1), (sg * 47, -7, 1), (sg * 34, -6)], BLU, 1.2, tone=BLU_D, R=4)
        # long black face
        F = cv.shape([(-19, 34), (0, 39), (19, 34), (22, 18), (18, 0), (15, -18), (17, -32), (11, -43), (0, -46), (-11, -43), (-17, -32), (-15, -18), (-18, 0), (-22, 18)], NAVY, 2.6, tone=INK, R=17, depth=.45, rim=SKY, rimw=3, hi=SKY)
        with cv.inside(F):
            cv.screen(F, lambda u, v: np.clip(.5 - np.abs(u - c[0]) / (12 * s), 0, .42) + 0 * v, BLU, 2.4)
            for y, w in ((5, 11), (-1, 9.5), (-7, 8.5)): cv.brush([(-w, y - 2), (0, y + 1.5), (w, y - 2)], [1.2, 1.9, 1.2], INK, taper=(.4, .4))
        # curls on the brow
        T = cv.shape(shaggy([(-18, 24), (-20, 36), (-10, 45), (0, 47), (10, 45), (20, 36), (18, 24), (9, 20), (0, 24), (-9, 20)], 4, 8, .1, seed + 1), BLU, 2.0, tone=BLU_D, R=9, smooth=False)
        with cv.inside(T): fleece(cv, T, 11 * s, 6.4 * s, 1.5, BLU, BLU_D, BLU_L, seed, 1.1, 1.1)
        # eyes: amber, slit across
        for sg in (-1, 1):
            E = lid(cv, [(sg * 6, 8, 1), (sg * 11, 15.5), (sg * 21, 19, 1), (sg * 20, 10), (sg * 13, 6)], AMB, RED, 2.3)
            with cv.inside(E): cv.shape([(sg * 9, 10.5, 1), (sg * 13, 13.5), (sg * 18, 14.5, 1), (sg * 14, 10)], INK, 0); dot(cv, (sg * 11.6, 14), 1.3, color='#ffffff')
            cv.brush([(sg * 3, 9), (sg * 11, 18.5), (sg * 25, 23)], [2.0, 4.6, 2.2], taper=(.15, .3)); cv.brush([(sg * 7, 4), (sg * 14, 2.5), (sg * 20, 6)], 1.2, BLU, taper=(.3, .5))
        # muzzle, steam, ring
        cv.shape([(-14, -25), (0, -22), (14, -25), (13, -34), (0, -37), (-13, -34)], BLU, 1.8, tone=BLU_D, R=7, hi=BLU_L)
        for sg in (-1, 1): cv.put(cv.mask(ellipse((sg * 7.6, -29.4), 3.7, 2.5, sg * 28)))
        cv.brush([(-10, -40), (0, -38.5), (10, -40)], 1.6, taper=(.2, .2)); R = path([(-5.5, -33), (-8, -40), (0, -47), (8, -40), (5.5, -33)]); cv.brush(R, 3.3, taper=(0, 0)); cv.brush(R, 1.9, AMB, taper=(0, 0)); cv.brush([(-6, -39), (-3, -43.5)], .8, '#ffffff')


def bricks(cv, seed):
    """Handguard: a wall that was in the way."""
    B = cv.rect(226, 474, -10, 120); cv.put(B, BLU); cv.screen(B, ramp(230, .1, 480, .85), BLU_D, 3.0); c = np.array([330, 45]); rng = np.random.default_rng(seed)
    with cv.inside(B):
        W = cv.rect(300, 480, -10, 120); cv.put(W, NAVY)
        for j, y in enumerate(np.arange(-8, 120, 15.5)):
            for z in np.arange(292 + (j % 2) * 17, 490, 34.0):
                d = np.hypot(z + 15 - 312, (y + 7 - 45) * 1.35)
                if d < 62: continue
                k = max(0, 1 - (d - 62) / 60); q = np.array([z + 16, y + 7]) + rng.normal(0, 5, 2) * k + np.array([12 * k, 0]); a = rng.normal(0, 16) * k; w, h = 15.6, 6.4; e = np.array([(-w, -h), (w, -h), (w, h), (-w, h)]) + rng.normal(0, .7, (4, 2)); r = np.radians(a); e = e @ np.array([[np.cos(r), np.sin(r)], [-np.sin(r), np.cos(r)]]) + q; cv.shape(e, AMB if rng.random() < .5 else '#ff8f1c', 1.5, tone=AMB_D, R=6, smooth=False)
        S = cv.shape(star((316, 45), 46, 76, 13, seed, 8, .3, .72), BONE, 2.4, smooth=False); cv.screen(S, glow((316, 45), 30, .0, 78, .8, .72), AMB, 2.6)
        with cv.inside(S): cv.rays((308, 45), 40, 90, 24, 2.2, seed=seed + 1)
        for q, r in (((398, 78), 6), ((412, 22), 7), ((384, 14), 5), ((438, 60), 5), ((380, 90), 5)): cv.shape(star(q, r * .75, r * 1.15, 5, int(q[0]), 20, .4), '#ff8f1c', 1.3, tone=AMB_D, R=4, smooth=False)
        cv.speed(222, 300, 12, 82, 6, 1.7, BLU_L, seed=seed, taper=(.7, .1))
        for (a, b, d), y0 in (((58, 60, 14), 64), ((24, 26, -8), 22)):        # the two hooves
            L = path([(196, y0 - (4 if d > 0 else -4)), (250, a), (296, b)]); M = cv.shape(shaggy(ribbon(L, [20, 13, 9.5]), 4, 9, .5, seed), NAVY, 2.2, tone=INK, R=12, rim=SKY, smooth=False)
            with cv.inside(M): curls(cv, cv.rect(196, 262, y0 - 30, y0 + 30), 17, 8, 1.9, BLU, seed)
            with cv.at((302, b), 1.0, d):
                cv.shape([(-14, -11), (-2, -14), (6, -13), (8, 0), (6, 13), (-2, 14), (-14, 11), (-11, 0)], BLU, 1.8, tone=BLU_D, R=8)
                for sg in (-1, 1): cv.shape([(4, sg * 1.2, 1), (4, sg * 13, 1), (20, sg * 17), (35, sg * 13, 1), (33, sg * 5), (24, sg * 1.2, 1)], BONE, 2.2, tone=BONE_D, R=8, hi=BONE_L)


def lamb(cv, c, s, deg=0, coat=BONE, shade=SKY, face=NAVY, eye='#ffffff', mad=False):
    with cv.at(c, s, deg):
        for x, a in ((-15, -30), (-8, -14), (10, 16), (16, 32)): r = np.radians(a); cv.shape(ribbon(path([(x, -8), (x + 17 * np.sin(r), -8 - 17 * np.cos(r))]), [3.0, 2.4]), face, 1.3, smooth=False)
        puff(cv, (0, 0), 20, coat, shade, 9, 2.0, 3, .72); cv.brush([(-10, 3), (-5, -1), (-1, 3)], 1.2); cv.brush([(1, -4), (6, -7), (9, -3)], 1.2)
        cv.shape([(16, 10), (24, 14), (33, 9), (38, 0), (34, -6), (25, -4), (17, 1)], face, 1.6, tone=INK, R=5); cv.shape([(17, 12, 1), (8, 15), (5, 9, 1), (12, 8)], face, 1.3); puff(cv, (20, 14), 6.5, coat, shade, 6, 1.4, 4, .8)
        dot(cv, (27, 6), 3.5, color=eye); dot(cv, (28, 5.4), 1.5)
        if mad: cv.brush([(22, 11), (33, 6.5)], 1.8, taper=(.1, .1)); [cv.shape(horn(q, e, 7.5, k, power=.7), BONE, 1.6, tone='#c98f4e', R=4, smooth=False) for q, e, k in (((13, 17), (2, 33), -4), ((22, 17), (24, 34), 4))]
        else: cv.brush([(30, -2.5), (34, -1.5)], .9)


def night(cv, seed):
    """Magazine: counting sheep. The third one is why nobody sleeps."""
    M = cv.rect(100, 220, -140, -7); cv.put(M, GROUND); cv.screen(M, ramp(-20, .8, -110, .0, 'v'), INK, 2.8); rng = np.random.default_rng(seed)
    with cv.inside(M):
        cv.shape(ellipse((164, -86), 34), AMB, 2.0, tone=AMB_D, R=26, smooth=False); [cv.shape(ellipse(q, r), '#ffc95e', .7, tone=AMB_D, R=3, smooth=False) for q, r in (((182, -66), 5), ((143, -68), 3.4), ((190, -84), 3))]
        for _ in range(16): cv.put(cv.mask(star((rng.uniform(118, 204), rng.uniform(-52, -10)), 1.0, 2.8, 4, int(rng.integers(99)), 0, .1)), BONE)
        cv.shape([(90, -104), (130, -98), (170, -103), (230, -97), (230, -145), (90, -145)], BLU, 2.0, tone=BLU_D, R=16)
        lamb(cv, (139, -31), .66, 16); lamb(cv, (180, -45), .66, -12); lamb(cv, (155, -88), 1.05, -2, '#10142e', BLU, NAVY, AMB, True)
    cv.put(cv.rect(100, 220, -140, -119.5), AMB)


def scene(cv, seed): wool(cv, seed); ground(cv, seed); bricks(cv, seed); night(cv, 5); face(cv, (62, 36.5), .84)


def right(cv): scene(cv, 3)


def left(cv): scene(cv, 8)
