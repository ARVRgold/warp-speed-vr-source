"""WAR PIG (drum12): a boar with tusks, a ring in his nose and paint on his cheeks fills the receiver. The drum is his curly tail, big enough to make you
dizzy. The stock is his back, and somebody has already drawn the butcher's lines on it (he found the pen, and he is angry). Hot pink, black, yellow."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon, resample, normals, shaggy
from .monster_paint import rule
from .monster_shared_C import ramp, glow, dot, panel, both, line, outline, eye, along

ID, LABEL = 'warpig', 'WAR PIG'
INK, GROUND = '#120810', '#2a1022'
PNK, PNK_D, PNK_L, HAM, HAM_D, BLK, BLK_L, BONE, BONE_D, YEL, YEL_D = '#ff6fa3', '#c01f62', '#ffc6d9', '#ff94b8', '#d63a78', '#1d1420', '#6b4a66', '#fff2dc', '#d9a05c', '#ffd21c', '#ef8a0c'

QUIET = [rule('black', slot=0, y=(95.8, 140)), rule('black', slot=0, z=(233, 440)), rule('black', slot=0, z=(-68, 92), y=(-60, -0.6)), rule('rubber', slot=0, z=(-385, -364)), rule('grip', slot=1, z=(-60, 45), y=(-135, 2)), rule('bright', slot=2), rule('black', slot=1, z=(-245, -92), y=(-5, 80)), rule('bright', slot=4), rule(YEL, slot=4, x=('s', -60, -30)),
         rule('black', slot=0, z=(-60, 0), y=(-140, -124)), rule('black', slot=0, z=(135, 190), y=(-14, -0.6))]
WEAR = [((0, 80, -355), 45, .7), ((0, -30, -355), 50, .8), ((0, 94, 228), 40, .6), ((0, -150, 162), 45, .8)]


def back(cv, seed):
    """The stock: cuts of meat, drawn with a fat marker."""
    M = panel(cv, -420, -60, -80, 150, PNK, PNK_D, lambda u, v: np.clip((np.interp(u, [-370, -200, -110, -60], [22, 34, 44, 46]) - v) / 62 + .12, 0, .85))
    with cv.inside(M):
        cuts = ([(-322, 130), (-318, 84), (-306, 40), (-312, -10), (-330, -60)], [(-240, 130), (-236, 82), (-226, 40), (-232, 0), (-244, -40)], [(-150, 130), (-152, 86), (-142, 46), (-148, 10)], [(-318, 34), (-270, 40), (-230, 38), (-190, 44), (-146, 46)], [(-430, 26), (-380, 30), (-340, 26), (-312, 34)])
        for c in cuts:
            p = resample(path(c), 1.0)
            for k in range(0, len(p) - 6, 15): cv.brush(p[k:k + 10], 2.5, BLK, taper=(.08, .08), smooth=False)
        rng = np.random.default_rng(seed)
        for q, d in (((-282, 66), 200), ((-196, 68), 190), ((-104, 66), 200), ((-342, 6), 190), ((-262, 14), 200), ((-176, 24), 195)):
            for k in range(3): a = np.radians(d + rng.normal(0, 10)); o = np.array(q) + ((k - 1) * 11, rng.normal(0, 4)); cv.brush([o, o + np.array([np.cos(a), np.sin(a)]) * 8 + (0, 1.5), o + np.array([np.cos(a), np.sin(a)]) * 15], 1.5, taper=(.1, .7))
    # mane of black bristles down the spine: what the shooter sees
    S = cv.shape(shaggy([(-430, 170, 1), (-430, 86, 1), (-330, 84), (-240, 86), (-150, 87), (-50, 90, 1), (-50, 170, 1)], 15, 12, -.7, seed, where=lambda u, v, nu, nv: 1. if nv < -.5 else 0.), BLK, 1.0, smooth=False)
    with cv.inside(S): cv.fur(S, lambda u, v: 188 + 8 * np.sin(u / 17), 26, 2.2, 15, YEL, seed=seed, density=.4, curl=.05)


def bristles(cv, seed):
    """Behind the head: night, and the mohawk standing up."""
    M = panel(cv, -80, 236, -10, 160, BLK, None); cv.screen(M, ramp(150, .0, 236, .55), PNK_D, 3.0); cv.rays((24, 44), 100, 260, 22, 1.8, PNK, a0=-70, a1=70, seed=seed, jitter=.5)
    T = cv.rect(-80, 236, 99, 160); cv.put(T, BLK); cv.fur(T, 186, 24, 2.2, 14, YEL, seed=seed, density=.4, curl=.05)


def head(cv, right_side):
    c = np.array([26.0, 45.0])
    with cv.at(c, 1.0, 3):
        # ears: one torn, one with the yellow tag
        cv.shape([(-46, 26, 1), (-66, 42), (-96, 45, 1), (-90, 20), (-72, 2), (-54, 0, 1)], PNK, 3.2, tone=PNK_D, R=12, depth=.6); cv.shape([(-56, 22), (-72, 34), (-86, 36), (-80, 18), (-66, 8)], HAM_D, 1.6, tone=INK, R=7)
        cv.shape([(46, 26, 1), (62, 42), (78, 46), (80, 37, 1), (86, 44), (97, 43, 1), (91, 20), (74, 2), (54, 0, 1)], PNK, 3.2, tone=PNK_D, R=12, depth=.6); cv.shape([(56, 22), (68, 34), (76, 30), (84, 32), (80, 18), (66, 8)], HAM_D, 1.6, tone=INK, R=7)
        with cv.at((-83, 14), 1.0, 12): cv.shape([(-9, -9, 1), (9, -9, 1), (9, 6), (0, 11), (-9, 6)], YEL, 2.2, tone=YEL_D, R=4); dot(cv, (0, 5), 2.2)
        H = cv.shape(shaggy([(-52, 30), (-34, 46), (0, 52), (34, 46), (52, 30), (60, 4), (62, -22), (48, -44), (0, -56), (-48, -44), (-62, -22), (-60, 4)], 9, 12, .4, 4), PNK, 3.4, tone=PNK_D, R=26, depth=.55, smooth=False, feather=7)
        with cv.inside(H):
            # mohawk between the ears, war paint on the cheeks
            cv.shape(shaggy([(-15, 70, 1), (-13, 40), (-7, 25), (0, 19), (7, 25), (13, 40), (15, 70, 1)], 7, 7, .5, 9), BLK, 1.0, smooth=False); [cv.brush([(x, 50), (x * .7, 36), (x * .3, 25)], 1.6, YEL, taper=(.1, .6)) for x in (-7, 0, 7)]
            for g in both(cv): cv.put(cv.mask(np.array([(29, -1), (72, 8), (72, -5), (31, -10)], float)), BLK)
        # eyes: small, yellow, furious
        eye(cv, (-30, 17), 15.5, 13, 0, ball=YEL, shade=YEL_D, iris='#ff3d2e', iris_d='#8f0a1c', r=.56, look=(4, -2), pupil='pin', line=3.0, lid=PNK, lid_y=(.72, -.10), low=PNK_D, low_y=(-.62, -.80), seed=2); eye(cv, (30, 17), 15.5, 13, 0, ball=YEL, shade=YEL_D, iris='#ff3d2e', iris_d='#8f0a1c', r=.56, look=(-4, -2), pupil='pin', line=3.0, lid=PNK, lid_y=(-.10, .72), low=PNK_D, low_y=(-.80, -.62), seed=3)
        for g in both(cv): cv.shape([(9, 15, 1), (14, 24), (30, 32), (48, 34, 1), (47, 26), (32, 22), (18, 13)], BLK, 2.0, tone=None, R=5); cv.brush([(18, 19), (30, 27), (43, 30)], 1.6, BLK_L, taper=(.3, .4))
        for a, b, k in (((-6, 14), (-7, 4), 1), ((6, 14), (7, 4), -1)): cv.stripe(a, b, 2.0, k)
        # mouth and tusks
        m = path([(-44, -26, 1), (-24, -30), (0, -28), (24, -30), (44, -26, 1), (32, -42), (0, -48), (-32, -42)], True); outline(cv, m, 2.6); cv.put(cv.mask(m), '#54061f')
        for x, h in ((-24, 7), (-12, 8), (0, 7), (12, 8), (24, 7)): cv.tooth((x, -46), (x + 1, -46 + h + 5), 9, fill=BONE, tone=BONE_D, line=1.6)
        for g in both(cv): cv.shape(horn((35, -38), (52, 10), 19, -8, power=.62), BONE, 3.0, tone=BONE_D, R=8, smooth=False, hi='#ffffff'); cv.brush([(30, -33), (38, -30), (47, -34)], 2.4, taper=(.2, .3))
        # the snout: a big disc, ring through it
        S = cv.shape([(-31, -6), (-27, 9), (-12, 14), (0, 12.5), (12, 14), (27, 9), (31, -6), (27, -22), (12, -29), (0, -28), (-12, -29), (-27, -22)], HAM, 3.4, tone=HAM_D, R=11, depth=.5, hi=PNK_L)
        for g in both(cv): cv.put(cv.mask(ellipse((13, -7), 6.6, 10, -12))); cv.brush([(5, -16), (13, -20), (21, -13)], 1.6, PNK_L, taper=(.2, .3))
        for k, y in ((22, 8), (19, 14)): cv.brush([(-k, y + 3), (0, y + 1), (k, y + 3)], 2.0, taper=(.3, .3))
        r = ellipse((0, -28), 10.5, 11.5, 0, 50); r = np.vstack([r, r[:1]]); keep = r[r[:, 1] < -21]; keep = keep[np.argsort(np.arctan2(keep[:, 0], -(keep[:, 1] + 28)))]; cv.brush(keep, 5.0, taper=(0, 0), smooth=False); cv.brush(keep, 2.7, YEL, taper=(0, 0), smooth=False); cv.brush(keep[4:12] + (-.6, .8), 1.0, '#ffffff', taper=(.3, .3), smooth=False)


def tail(cv, seed, right_side):
    with cv.inside(cv.rect(60, 260, -180, -0.6)): _tail(cv, seed, right_side)


def _tail(cv, seed, right_side):
    """The drum: one tail, wound up."""
    c = np.array([161.5, -80.0]); M = panel(cv, 70, 255, -175, -0.6, BLK); cv.screen(M, glow(c, 20, .0, 74, .6), PNK_D, 2.8); t = np.linspace(0, 1, 520); sg = 1 if right_side else -1; a = np.radians(80) + sg * 2 * np.pi * 2.65 * t; r = 66 * (1 - t) ** .92 + 1.5; p = c + np.stack([r * np.cos(a), r * np.sin(a)], 1); q = resample(p, 1.0); w = np.interp(np.linspace(0, 1, len(q)), [0, .5, .85, 1], [4.0, 10.5, 7.5, 3.0]); cv.put(cv._track(q, (w + 3.2) * cv.k)); T = cv.put(cv._track(q, w * cv.k), PNK)
    n = normals(q); L = cv.light[:2] / np.linalg.norm(cv.light[:2])
    with cv.inside(T):
        for k in range(0, len(q) - 8, 7): m = n[k] if n[k] @ L < 0 else -n[k]; dot(cv, q[k] + m * w[k] * .62, w[k] * .20, None, 0, PNK_D); dot(cv, q[k + 3] + m * w[k] * .92, w[k] * .30, None, 0, PNK_D)
        s = np.array([n[k] if n[k] @ L > 0 else -n[k] for k in range(len(q))]); lit = np.abs(n @ L) > .55; k0 = 0
        for k in range(1, len(q)):
            if lit[k] != lit[k - 1] or k == len(q) - 1:
                if lit[k - 1] and k - k0 > 10: cv.brush((q + s * (w * .45)[:, None])[k0:k], [.6, 2.4, .6], PNK_L, taper=(.3, .3), smooth=False)
                k0 = k
    cv.brush(np.vstack([ellipse(c, 71.5, None, 0, 90), ellipse(c, 71.5, None, 0, 90)[:2]]), 3.0, YEL, taper=(0, 0), smooth=False)


def scene(cv, seed, right_side): back(cv, seed); bristles(cv, seed); tail(cv, seed, right_side); head(cv, right_side)


def right(cv): scene(cv, 3, True)


def left(cv): scene(cv, 8, False)
