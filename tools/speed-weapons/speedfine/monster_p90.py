"""JELLY (p90): one big jellyfish; the bell is the stock, the face looks back at you, tentacles run forward around both grips.
Cyan, hot magenta, deep indigo, ink; a bored fish is caught in a loop on one side, a rubber boot on the other."""
import numpy as np
from .monster_kit import path, ellipse, ribbon, resample
from .monster_paint import rule
from .monster_shared_A import eye, bubbles, BONE, BONE_D

ID, LABEL = 'jelly', 'JELLY'
INK, GROUND = '#0a0a1e', '#1b1a5e'
CYA, CYA_D, CYA_L, MAG, MAG_D, MAG_L, NIGHT, NIGHT_L, YEL, YEL_D = '#1fdcf4', '#0a5fae', '#c4fbff', '#ff2fa8', '#8a0c78', '#ffa0dc', '#1b1a5e', '#3a37a8', '#ffd83a', '#e0761a'

QUIET = [rule('rubber', z=(-530, -491)), rule(MAG, z=(-491, -474.5)), rule('black', y=(98, 200)), rule('black', z=(-62, -4), y=(80, 200)), rule('black', z=(120, 190), y=(80, 200)), rule('dark', z=(195, 260)),
         rule(MAG, z=(-38, -14), y=(-46, -10), x=(0, 6)), rule(MAG, slot=2)]
WEAR = [((0, -100, -300), 60, .8), ((0, 28, -470), 45, .8), ((0, -128, -190), 60, .9), ((0, -115, 40), 50, .9), ((0, 10, 190), 34, .7)]


def arm(cv, pts, w, fill, tone, line=2.6): p = resample(path(pts), 1.5); return cv.shape(ribbon(p, np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(w)), w)), fill, line, tone=tone, R=float(max(w)), smooth=False)


def frill(cv, pts, w, seed):
    """A lacy mouth arm: a ribbon with a scalloped edge."""
    p = resample(path(pts), 1.5); t = np.linspace(0, 1, len(p)); s = t * len(p) * 1.5; ww = np.interp(t, np.linspace(0, 1, len(w)), w) * (1 + .26 * np.abs(np.sin(s * np.pi / 26 + seed))); M = cv.shape(ribbon(p, ww), MAG, 2.8, tone=MAG_D, R=float(max(w)), smooth=False)
    with cv.inside(M): cv.brush(p, 2.4, MAG_L, taper=(.1, .7), smooth=False)
    return M


def sea(cv, seed):
    M = cv.all(); cv.put(M, NIGHT); cv.screen(cv.rect(-520, 260, -150, 200), lambda u, v: np.clip((v + 40) / 200, 0, .55) + 0 * u, NIGHT_L, 3.6)
    M = cv.rect(-330, 135, 29, 150); cv.put(M, CYA); cv.screen(M, lambda u, v: np.clip((62 - v) / 40, 0, .8) + 0 * u, CYA_D, 3.4); cv.brush([(-330, 32), (-100, 30), (140, 30)], 2.4, taper=(0, 0)); bubbles(cv, (-310, 120, 40, 104), 30, (3.5, 9), CYA_L, 2.0, seed=seed)


def jelly(cv, look, lids, mouth):
    # thin stingers, then the frilled arms, then the bell over their roots
    for pts, w in (([(-300, 6), (-250, 26), (-190, 22), (-130, 20), (-60, 22), (20, 14), (90, 18), (180, 4)], (9, 8, 7, 6, 3)), ([(-290, -92), (-230, -104), (-170, -122), (-110, -104), (-60, -82), (-10, -98), (40, -114), (90, -92), (130, -40), (180, -20)], (9, 8, 8, 6, 3))): arm(cv, pts, w, CYA, CYA_D)
    frill(cv, [(-310, -30), (-262, -4), (-232, 14), (-160, 27), (-100, 6), (-74, -14), (-84, -50), (-70, -100)], (17, 15, 12, 10, 7, 3), 0); frill(cv, [(-300, -60), (-250, -84), (-200, -100), (-140, -96), (-90, -72), (-60, -40), (-66, 0), (-30, 16), (40, 18), (120, 14), (170, 24)], (18, 17, 15, 11, 8, 5), 1)
    # bell: opens toward the muzzle
    B = cv.shape([(-300, 52), (-262, 30, 1), (-284, 6), (-256, -10, 1), (-276, -30), (-250, -48, 1), (-270, -70), (-248, -92, 1), (-280, -118), (-340, -134), (-430, -132), (-505, -96), (-526, -40), (-505, 24), (-440, 56), (-360, 62)], CYA, 4.6, tone=CYA_D, R=46, depth=.5, hi=None, feather=9)
    with cv.inside(B):
        for a, b, w in (((-276, 18), (-318, 14), 7), ((-262, -20), (-306, -20), 7), ((-262, -58), (-306, -56), 7), ((-268, -96), (-312, -92), 7)): cv.shape(ribbon(np.array([a, ((a[0] + b[0]) / 2, a[1]), b], float), (w, w, 1)), MAG, 2.0, tone=MAG_D, smooth=False)
        for c, a, b in (((-452, 8), 15, 10), ((-474, -14), 7, 6), ((-424, 20), 6, 4)): cv.put(cv.mask(ellipse(c, a, b, 30)), CYA_L)
    # face
    for (c, r, k) in (((-408, -30), 33, 0), ((-336, -30), 33, 1)): eye(cv, c, r, r, ball=BONE, shade='#9fc4e8', iris=MAG, iris_d=MAG_D, r=.56, look=look, line=4.2, lid=CYA, lid_y=lids[k])
    mouth(cv)


def sour(cv): cv.brush([(-402, -88), (-388, -78), (-370, -75), (-352, -78), (-338, -88)], 3.8, taper=(.12, .12)); cv.brush([(-408, -84), (-396, -92)], 2.2, taper=(.2, .2)); cv.brush([(-332, -84), (-344, -92)], 2.2, taper=(.2, .2))


def goofy(cv):
    M = cv.shape([(-410, -74), (-372, -80), (-334, -74, 1), (-342, -96), (-372, -104), (-402, -96)], '#4a0a4a', 3.4, smooth=True)
    with cv.inside(M): cv.shape(ellipse((-370, -104), 20, 12), MAG, 1.6)
    for z in (-392, -356): cv.tooth((z, -74), (z + 1, -89), 11, fill=BONE, tone=BONE_D, line=1.4)


def fish(cv, c, s, deg):
    with cv.at(c, s, deg):
        cv.shape([(-18, 0, 1), (-34, 14, 1), (-29, 0), (-34, -13, 1)], YEL_D, 2.4); F = cv.shape([(-20, 0), (-6, 14), (14, 14), (28, 3), (28, -4), (12, -13), (-6, -12)], YEL, 2.8, tone=YEL_D, R=12)
        eye(cv, (13, 4), 7.5, 7.5, ball=BONE, iris=INK, iris_d=INK, r=.3, look=(1, -1), line=1.8, lid=YEL, lid_y=(.2, .2)); cv.brush([(28, -5), (20, -6), (15, -9)], 1.6, taper=(0, .3)); cv.brush([(0, 10), (-3, 0), (0, -9)], 1.6, taper=(.2, .2))


def pads(cv):
    """The two rubber grip panels, following their molded outlines."""
    for q in ([(-90, -40), (-72, -31), (-57, -38), (-55, -70), (-66, -88), (-88, -90), (-91, -66)], [(108, -36), (112, -52), (96, -78), (62, -104, 1), (57, -100, 1), (80, -76), (92, -48)]): cv.shape(q, '#1d1c26', 2.6, tone='#0c0b14', R=8)


def right(cv): sea(cv, 3); jelly(cv, (3, -5), ((.45, .2), (.2, .45)), sour); pads(cv); fish(cv, (155, -14), .95, 20)


def left(cv): sea(cv, 8); jelly(cv, (4, 3), ((.62, .62), (.9, .9)), goofy); pads(cv); fish(cv, (-186, -110), 1.0, -8)
