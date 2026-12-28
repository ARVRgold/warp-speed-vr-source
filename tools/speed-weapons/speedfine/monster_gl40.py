"""CLOWN CAR (gl40): the box on the receiver will not stay shut. One clown is out on his spring in the stock, more hold on to the door,
and each shell of the drum is a passenger with his own suit, face and red nose. The valve wheel is the crank, on the left the gauge looks back.
Red, yellow, blue, bone, ink."""
import numpy as np
from .monster_kit import path, shaggy, ellipse, horn, ribbon, star, resample, normals
from .monster_paint import rule
from .monster_shared_B import ramp, glow, lid, dot, puff

ID, LABEL = 'clowncar', 'CLOWN CAR'
INK, GROUND = '#0d0712', '#6d0618'
RED, RED_D, RED_L, YEL, YEL_D, YEL_L, BLU, BLU_D, BLU_L, BONE, BONE_D, NIGHT, STEEL, STEEL_D = '#ff1f33', '#980522', '#ff9a8f', '#ffd61f', '#e07a08', '#fff6b0', '#1f7dff', '#10278f', '#a5dcff', '#fff2dc', '#d79a72', '#0a0f38', '#dfe4ee', '#6f7694'

SUITS = [YEL, BLU, RED, YEL, RED, YEL, BLU, RED]                               # drum: top, then round over the left side
shell = lambda k, a, b: list(range(333 + 17 * k + a, 333 + 17 * k + b + 1))    # noqa: E731
QUIET = [rule('rubber', z=(-330, -314.5)), rule('black', z=(-71, 183), y=(-24, 3), x=(0, 18.6)), rule('grip', z=(-60, 34), y=(-122.5, -10)), rule(YEL, y=(-140, -122.5)), rule('black', z=(16, 90), y=(-60, -6)), rule('grip', z=(-60, 17.5), y=(-122.5, -22)), rule(RED, z=(38.5, 57), y=(-44, -10), x=(0, 5)),
         *[rule(RED if i % 2 else BONE, z=(-316 + 15.0 * i, -301 + 15.0 * i), y=(59.8, 82), x=(0, 8.2)) for i in range(16)], rule(BONE, z=(-76, -58), y=(63.8, 82), x=(0, 8.2)),
         rule(YEL, isl=[*range(2, 17), *range(20, 130), 131, 133, 134, 136, 137, 138, *range(153, 159), *range(162, 167)]), rule(RED, isl=[132, *range(142, 151), *range(168, 180)]), rule('steel', isl=[139, 140, 141, 152, 160, 161, 17, 18, 19]), rule('steel', isl=[180, 181, 182]), rule(YEL, isl=[*range(196, 202), *range(207, 213)]),
         rule('black', isl=[*range(264, 273), 302, 303, 304, 316, 318, 319, *range(305, 315)]), rule(YEL, isl=[*range(273, 281), *range(289, 297), 317]), rule(RED, isl=list(range(281, 289))), rule('steel', isl=[298, 299, 300, 301]), rule('brass', slot=3), rule(RED, isl=list(range(486, 491))), rule('steel', isl=[491, 492, 493]),
         rule(YEL, isl=[322, 323, 324]), rule(BLU_D, isl=[320, 321]), rule(RED, isl=list(range(325, 333))),
         *[r for k in range(8) for r in (rule('black', isl=shell(k, 0, 0) + shell(k, 6, 6)), rule(YEL, isl=shell(k, 1, 5)), rule(BONE, isl=shell(k, 7, 10)), *[rule(SUITS[k], isl=shell(k, 11, 12), face=f) for f in ('top', 'bottom', 'front', 'back')], *[rule(BONE, isl=shell(k, 13, 13), face=f) for f in ('top', 'bottom', 'front', 'back')], rule(RED, isl=shell(k, 14, 16)))]]
WEAR = [((0, 58, -312), 50, .8), ((0, -64, -312), 60, 1.0), ((0, 31, 616), 60, .8), ((0, 0, -40), 40, .4)]


def five(c, r, deg=0): return [(c[0] + np.cos(np.radians(90 + deg + 36 * i)) * r * (1 if i % 2 == 0 else .46), c[1] + np.sin(np.radians(90 + deg + 36 * i)) * r * (1 if i % 2 == 0 else .46), 1) for i in range(10)]


def coil(cv, p, R, n, w=3.6):
    """A steel spring round a path: far halves first, near halves over them."""
    p = resample(path(p), 1.0); m = normals(p); q = np.linspace(0, len(p) - 1, 2 * n + 1).astype(int); R = np.interp(np.arange(len(p)), np.linspace(0, len(p) - 1, len(R)), R); P = lambda i, s: p[i] + m[i] * R[i] * s                     # noqa: E731
    for k in range(0, 2 * n - 1, 2): a, b = q[k + 1], q[k + 2]; s = path([P(a, 1), (P(a, 1) + P(b, -1)) / 2, P(b, -1)]); cv.brush(s, w, taper=(0, 0), smooth=False); cv.brush(s, w - 1.7, STEEL_D, taper=(0, 0), smooth=False)
    for k in range(0, 2 * n, 2):
        a, b = q[k], q[k + 1]; d = p[min(b + 3, len(p) - 1)] - p[max(a - 3, 0)]; d /= np.linalg.norm(d); s = path([P(a, -1), P(a, -1) * .72 + P(b, 1) * .28 + d * R[a] * .14, P(a, -1) * .30 + P(b, 1) * .70 + d * R[a] * .14, P(b, 1)])
        cv.brush(s, w + 1.0, taper=(0, 0), smooth=False); cv.brush(s, w - .9, STEEL, taper=(0, 0), smooth=False); cv.brush(s + (-.7, .7), 1.0, '#ffffff', taper=(.1, .1), smooth=False)


def tent(cv, c):
    """Behind the head: circus canvas."""
    S = cv.rect(-380, -90, -110, 130); cv.put(S, RED); a = np.radians(np.arange(5, 365, 24.0))
    with cv.inside(S):
        for i in range(0, len(a) - 1, 2): cv.put(cv.mask(np.array([c, c + 400 * np.array([np.cos(a[i]), np.sin(a[i])]), c + 400 * np.array([np.cos(a[i + 1]), np.sin(a[i + 1])])]), world=True), RED_D)
        cv.screen(S, glow(c, 46, .55, 84, .0), INK, 2.8)


def glove(cv, c, s=1.0, deg=0):
    with cv.at(c, s, deg):
        for x in (-7.5, 0, 7.5): cv.shape(ellipse((x, 0), 4.3, 8.6, -x * .6), BONE, 1.8, tone=BONE_D, R=4, smooth=False)


def head(cv, c, pop):
    with cv.at(c, 1.0, 12):
        for i, g in enumerate(np.radians(np.arange(196, 372, 19.0))): d = np.array([np.cos(g), np.sin(g)]); m = np.array([-d[1], d[0]]); cv.shape([tuple(d * 30 - m * 6), tuple(d * 50 - m * 10), tuple(d * 57), tuple(d * 50 + m * 10), tuple(d * 30 + m * 6)], YEL, 2.2, tone=YEL_D, R=8, hi=YEL_L); cv.brush([d * 40, d * 52], 1.4, taper=(.1, .5))
        # hair: two clouds
        for sg in (-1, 1):
            for j, (x, y, r) in enumerate(((40, 2, 12), (52, 14, 13), (38, 20, 13), (47, 30, 12))): puff(cv, (sg * x, y), r, BLU, BLU_D, 8, 2.2, 10 * j + sg + 2, .95)
            for x, y, a0 in ((50, 12, 0), (42, 25, 2), (43, 4, 4)): t = np.linspace(0, 1, 22); g = a0 + sg * t * 7; r = 6 * (1 - .8 * t); cv.brush(np.stack([sg * x + r * np.cos(g), y + r * np.sin(g)], 1), 1.5, taper=(.1, .3), smooth=False)
        # hat, over the top of the stock
        H = cv.shape([(-9, 38, 1), (4, 74, 1), (22, 34, 1), (6, 40)], YEL, 2.4, tone=YEL_D, R=8)
        with cv.inside(H): [cv.brush([(-12, y), (4, y - 3), (26, y - 1)], 2.6, RED, taper=(0, 0)) for y in (47, 57, 66)]
        F = cv.shape([(0, 42), (-22, 37), (-35, 20), (-37, 2), (-35, -18), (-24, -36), (0, -45), (24, -36), (35, -18), (37, 2), (35, 20), (22, 37)], BONE, 2.9, tone=BONE_D, R=20, depth=.5, feather=0, drop=(INK, 2, -5))
        # paint round the eyes
        for sg in (-1, 1): cv.shape([(sg * 16, 38, 1), (sg * 25, 18), (sg * 17, -8, 1), (sg * 7, 17)], BLU, 1.6, tone=BLU_D, R=7)
        # mouth: a painted grin with the real one inside it
        cv.shape([(-35, 2, 1), (-28, -10), (0, -13), (28, -10), (35, 2, 1), (32, -20), (18, -37), (0, -41), (-18, -37), (-32, -20)], RED, 2.2, tone=RED_D, R=10, hi=RED_L); m = path([(-29, -9, 1), (-14, -16.5), (0, -18), (14, -16.5), (29, -9, 1), (24, -24), (12, -34), (0, -36), (-12, -34), (-24, -24)], True); cv.brush(np.vstack([m, m[:2]]), 2.0, taper=(0, 0), smooth=False); Q = cv.put(cv.mask(m), '#3f0316')
        with cv.inside(Q):
            cv.shape(ellipse((3, -36), 13, 8), '#ff6f9e', 1.4, tone=RED_D, R=5, smooth=False)
            for i, x in enumerate(np.arange(-24.5, 26, 7.0)): t = abs(x) / 29; y = -17.5 + 8.5 * t * t; cv.shape([(x - 3.6, y + 6, 1), (x + 3.6, y + 6, 1), (x + 1.2, y - 9 - 2 * (i % 2), 1), (x - .6, y - 9 - 2 * (i % 2), 1)], YEL_L if i % 3 else YEL, 1.1, tone=YEL_D, R=3)
            for i, x in enumerate(np.arange(-17, 18, 6.8)): t = abs(x) / 26; y = -35 + 9 * t * t; cv.shape([(x - 3.3, y - 5, 1), (x + 3.3, y - 5, 1), (x, y + 7, 1)], YEL_L, 1.0, tone=YEL_D, R=3)
        for sg in (-1, 1): cv.brush([(sg * 33, 6), (sg * 37, 1), (sg * 34, -4)], 1.9, taper=(.2, .2))
        # eyes
        for sg in (-1, 1):
            if pop and sg > 0:
                cv.shape(ellipse((16.5, 15), 10, 11), INK, 1.4, smooth=False); coil(cv, [(17, 15), (34, 24), (52, 20), (64, 30)], [6, 6.5], 4, 2.6); O = cv.shape(ellipse((72, 34), 13), '#ffffff', 2.6, tone='#c9d6ee', R=9, smooth=False); dot(cv, (76, 35), 6.2, color=RED); dot(cv, (77, 35.4), 3.0); dot(cv, (74.6, 38), 1.7, color='#ffffff')
                with cv.inside(O): [cv.brush([(60, y), (65, y + 1), (68, y - 1.5)], 1.0, RED, taper=(0, .6)) for y in (31, 38)]
                continue
            E = lid(cv, ellipse((sg * 16.5, 15), 10.5, 12.5)[::4], '#ffffff', None, 2.4)
            with cv.inside(E):
                dot(cv, (sg * 14 + 1, 13), 5.2, color=RED); dot(cv, (sg * 14 + 1.4, 13), 2.3); dot(cv, (sg * 14 - .6, 15.4), 1.4, color='#ffffff')
                if sg < 0 and not pop: cv.shape([(-32, 34), (0, 34), (0, 16, 1), (-16, 19), (-32, 22, 1)], BLU, 2.0, tone=BLU_D, R=6)
        cv.brush([(-30, 30), (-19, 37), (-6, 28)], 3.4, taper=(.25, .1)); cv.brush([(30, 33), (19, 38), (6, 28)], 3.4, taper=(.25, .1))
        cv.shape(ellipse((0, 1), 11.5), RED, 2.6, tone=RED_D, R=11, hi='#ffffff', smooth=False, depth=.6)


def tire(cv, c):
    cv.shape(ellipse(c, 16.6), INK, 0, smooth=False); cv.shape(ellipse(c, 11), YEL, 1.4, tone=YEL_D, R=6, smooth=False)
    for g in np.radians((15, 87, 159, 231, 303)): d = np.array([np.cos(g), np.sin(g)]); cv.brush([d * 3.6 + c, d * 9.6 + c], 1.9, taper=(0, 0), smooth=False)
    cv.shape(ellipse(c, 4.2), RED, 1.4, tone=RED_D, R=3, smooth=False)


def box(cv, left_):
    B = cv.rect(-66, 111, -20, 140); cv.put(B, BLU); cv.screen(B, lambda u, v: np.clip((22 - v) / 40, 0, .7) + np.clip((v - 60) / 60, 0, .5) + 0 * u, BLU_D, 2.8); H = cv.rect(-106, -64, -20, 140); cv.put(H, NIGHT); cv.screen(H, ramp(-104, .75, -66, .0), BLU_D, 2.6)
    with cv.inside(B):
        for c, r, d in (((26, 52), 6.5, 10), ((84, 14), 7, -12), ((80, 57), 6.5, 20), ((26, 14), 5.5, -8), ((66, 78), 8, 6), ((34, 84), 6, -20), ((-46, 76), 7, 12), ((8, 78), 6.5, -6), ((90, 84), 6, 14), ((-20, 90), 6, 0)): cv.shape(five(c, r, d), YEL, 1.5, tone=YEL_D, R=3)
        # turning
        if left_:
            for k, r in enumerate((23, 28)): cv.brush(ellipse((52, 38), r)[2 + k * 3:18 - k * 2], 2.0, YEL_L, taper=(.3, .3), smooth=False); cv.brush(ellipse((52, 38), r)[37 + k * 3:53 - k * 2], 2.0, YEL_L, taper=(.3, .3), smooth=False)
            O = cv.shape(ellipse((52, 38), 17), '#ffffff', 2.0, tone='#c9d6ee', R=8, smooth=False); dot(cv, (56, 35), 7.4, color=RED); dot(cv, (57, 34.6), 3.8); dot(cv, (54, 38), 2.0, color='#ffffff')
            with cv.inside(O): [cv.brush([(38, y), (44, y + d), (47, y - d)], 1.2, RED, taper=(0, .6)) for y, d in ((33, 1), (42, 2), (47, 1))]
        else:
            for k, r in enumerate((25, 30)):
                for h in (0, 24, 48): cv.brush(ellipse((52, 38), r)[3 + h + k * 2:17 + h - k * 2], 2.2, YEL_L, taper=(.1, .7), smooth=False)
    # the door and who is behind it
    with cv.at((-22, 32), 1.0, 0):
        cv.shape([(-26, -20), (0, -21), (26, -20), (27, 0), (26, 20), (0, 21), (-26, 20), (-27, 0)], YEL, 2.4, tone=YEL_D, R=6); D = cv.shape([(-21, -15), (0, -16), (21, -15), (22, 0), (21, 15), (0, 16), (-21, 15), (-22, 0)], NIGHT, 2.0)
        with cv.inside(D):
            for x, y, r, dx in ((-14, 4, 4.4, 1.2), (-5, 6, 4.4, 1.2), (8, 9, 3.2, -1), (15, 9, 3.2, -1), (6, -2, 3.0, .6), (12.5, -2, 3.0, .6)): cv.shape(ellipse((x, y), r, r * 1.15), YEL_L, 0, smooth=False); dot(cv, (x + dx, y - .6), r * .42, r * .5)
            cv.shape(ellipse((-9.5, -1.5), 3.8), RED, 1.2, tone=RED_D, R=3, hi='#ffffff', smooth=False); cv.brush([(-17, -5), (-9, -9), (-2, -4)], 1.8, YEL_L, taper=(.1, .1))
        glove(cv, (-10, -17), .92, 4); glove(cv, (13, -17), .80, -5)


def passenger(cv, y, e, suit, tone, hair, hair_d, mood, seed):
    """A shell seen from the side: suit, ruff, face up front. e: where its straight part ends. The nose is the primer cap."""
    R = cv.rect(212, e + 14, y - 13.6, y + 13.6); cv.put(R, suit); cv.screen(R, lambda u, v: np.clip((y - 1 - v) / 16, 0, .8) + 0 * u, tone, 2.0)
    with cv.inside(R):
        for z in np.arange(238, e - 26, 9.0): cv.shape(ellipse((z, y + (4 if int(z / 9) % 2 else -4)), 2.9), BONE, 1.0, smooth=False)
        F = cv.shape([(e - 18, y - 16, 1), (e - 18, y + 16, 1), (e + 6, y + 15), (e + 14, y), (e + 6, y - 15)], BONE, 1.8, tone=BONE_D, R=8)
        for i, v in enumerate((-10, -3.4, 3.4, 10)): cv.shape(ellipse((e - 21, y + v), 4.4, 4.4), YEL if suit != YEL else RED, 1.5, tone=YEL_D if suit != YEL else RED_D, R=3, smooth=False)
        for j, (a, b) in enumerate(((-13, 10), (-5, 12.5), (3, 12.5))): cv.shape(ellipse((e + a, y + b), 5.4, 4.0), hair, 1.5, tone=hair_d, R=3, smooth=False)
        cv.brush([(e + 10, y - 4.4), (e + 3, y - 8.2), (e - 6, y - 7.4), (e - 11, y - 3)], 1.9, taper=(.1, .1)); cv.shape(ellipse((e - 10.6, y - 1.6), 2.6), RED, 0, smooth=False)
        for x, r in ((-3.4, 4.3), (6.0, 3.6)):
            if mood == 'shut': cv.brush([(e + x - 3.4, y + 1), (e + x, y + 4.4), (e + x + 3.2, y + 1)], 1.7, taper=(.1, .1))
            else: cv.shape(ellipse((e + x, y + 2.4), r * .86, r), '#ffffff', 1.5, smooth=False); dot(cv, (e + x + (1.1 if mood == 'wide' else -.6), y + (2.4 if mood == 'wide' else 1.2)), 1.5 if mood == 'wide' else 1.8)
        if mood == 'worry': cv.shape([(e - 11, y + 5, 1), (e - 13, y + .5), (e - 11, y - 1.6), (e - 9, y + .5)], BLU_L, 1.0)


def sleeve(cv):
    S = cv.rect(300, 416, -40, 130)
    with cv.inside(S):
        w, h = 25.0, 31.0
        for i in range(-1, 11):
            for j in range(-4, 9):
                c = np.array([302 + i * w / 2, 31 + j * h / 2])
                if (i + j) % 2: continue
                D = cv.put(cv.mask([(c[0], c[1] + h / 2), (c[0] + w / 2, c[1]), (c[0], c[1] - h / 2), (c[0] - w / 2, c[1])]), (RED, YEL, BLU)[(i + (j - i) // 2 * 2) % 3])
        cv.screen(S, lambda u, v: np.clip((24 - v) / 30, 0, .6) + np.clip((v - 62) / 50, 0, .35) + 0 * u, INK, 2.4)
        for i in range(-8, 18):
            for s in (-1, 1): a = np.array([302 + i * w / 2 * 2 + w / 2, 31.0]); cv.brush([a - np.array([w * 4, s * h * 4]), a + np.array([w * 4, s * h * 4])], 1.9, taper=(0, 0), smooth=False)
        for i in range(-1, 11):
            for j in range(-4, 9):
                if (i + j) % 2: cv.shape(ellipse((302 + i * w / 2, 31 + j * h / 2), 2.7), BONE, 1.1, smooth=False)


def bell(cv):
    """The horn: circus stripes that open with the petals."""
    B = cv.rect(470, 660, -90, 160); cv.put(B, RED); z = np.linspace(470, 660, 40); h = np.interp(z, [470, 500, 540, 580, 620, 660], [24, 24, 27, 34, 47, 62]); L = lambda f: np.stack([z, 31 + f * h], 1)                                          # noqa: E731
    for s in (-1, 1):
        cv.put(cv.mask(np.vstack([L(s * .383), L(s * 1.12)[::-1]]), world=True), BONE)
        for f in (.383, 1.12): cv.brush(L(s * f), 2.4, taper=(0, 0), smooth=False)
        for t, r in ((510, 3.4), (535, 4.2), (563, 5.4), (594, 7.0)): cv.shape(ellipse((t, 31 + s * .70 * np.interp(t, z, h)), r, r * .82), BLU, 1.5, tone=BLU_D, R=3, smooth=False)
    cv.screen(B, lambda u, v: np.clip((522 - u) / 60, 0, .8) + np.clip((14 - v) / 60, 0, .4), INK, 2.6)
    for s in (0, 1.58, -1.58): c = 31 + s * np.interp([505, 560, 606], z, h); cv.brush([(505, c[0]), (560, c[1]), (606, c[2])], 4.6, taper=(.4, .1)); cv.brush([(507, c[0]), (560, c[1]), (604, c[2])], 2.8, YEL, taper=(.4, .1))


def scene(cv, left_):
    c = np.array([-250.0, 3.0]); tent(cv, c); box(cv, left_); coil(cv, [(-222, -10), (-180, 6), (-136, 24), (-98, 30), (-68, 32)], [21, 18, 17, 19, 21], 7, 4.2); tire(cv, np.array([-123.0, -7.0])); head(cv, c, left_); sleeve(cv); bell(cv)
    y_, r_, b_ = (YEL, YEL_D), (RED, RED_D), (BLU, BLU_D)
    P = (((74, 287), y_, r_, 'wide'), ((-14, 277), r_, b_, 'wide'), ((61, 271), b_, y_, 'shut'), ((-1, 262), y_, b_, 'worry'), ((30, 282), r_, y_, 'wide')) if left_ else (((74, 287), y_, r_, 'wide'), ((-14, 277), r_, b_, 'wide'), ((61, 252), r_, y_, 'worry'), ((-1, 257), y_, b_, 'shut'), ((30, 267), b_, r_, 'wide'))
    for i, ((y, e), s, hh, m) in enumerate(P): passenger(cv, y, e, s[0], s[1], hh[0], hh[1], m, i)


def right(cv): scene(cv, False)


def left(cv): scene(cv, True)
