"""BOUNCER (pump12): the bulldog on the door. His cocked head with the underbite fills the stock, the receiver is his spiked collar, and the pump is his
fist: four fat fingers with brass rings. Tangerine, navy, ink and bone."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon
from .monster_paint import rule
from .monster_shared_C import ramp, glow, dot, panel, both, line, outline, eye, spike, drop, bone

ID, LABEL = 'bouncer', 'BOUNCER'
INK, GROUND = '#0a0a14', '#16255e'
TAN, TAN_D, TAN_L, NAVY, NAVY_D, NAVY_L, CRM, CRM_D, YEL, YEL_D, GUM = '#ff7a14', '#b8330c', '#ffc07a', '#1a2f7c', '#0c1440', '#5b7fe0', '#fff0d2', '#e2a268', '#ffd02e', '#e07a10', '#5a0f1c'

QUIET = [rule('black', slot=0, z=(166, 800)), rule('grip', slot=1, z=(-112, -6), y=(-112, 17)), rule('dark', slot=3), rule(TAN, slot=3, z=(692, 740)), rule('black', slot=4, z=(60, 268)), rule('bright', slot=4, z=(70, 150), y=(60, 90)), rule(TAN, slot=2, z=(-12, 74), y=(-12, 21)), rule('black', slot=0, z=(-80, 170), y=(10, 23)),
         rule('brass', slot=4, x=(27.6, 45), z=(300, 410)), rule('rubber', slot=2, z=(-446, -432)), rule('black', slot=2, z=(-120, -40), y=(-112, -103)), rule('black', slot=2, z=(700, 760))]
WEAR = [((0, 95, -430), 45, .8), ((0, -100, -440), 60, 1.0), ((0, 6, 372), 70, .8), ((0, 104, 160), 40, .7), ((0, 100, -70), 40, .6)]


def head(cv, c, s, deg, wink):
    with cv.at(c, s, deg):
        # ears folded out to the sides
        for g in both(cv): cv.shape([(52, 58, 1), (74, 66), (98, 50), (104, 26, 1), (90, 28), (76, 20), (64, 26, 1)], TAN, 2.8, tone=TAN_D, R=11, depth=.6); cv.shape([(66, 52), (84, 52), (94, 36), (82, 36), (72, 34)], TAN_D, 1.4, tone=INK, R=6)
        H = cv.shape([(-66, 44), (-48, 66), (0, 74), (48, 66), (66, 44), (76, 12), (90, -20), (80, -50), (48, -66), (0, -62), (-48, -66), (-80, -50), (-90, -20), (-76, 12)], TAN, 3.4, tone=TAN_D, R=30, depth=.55, feather=9)
        with cv.inside(H):
            # the navy patch over one eye, a cream blaze
            cv.shape([(8, 48), (30, 60), (62, 50), (72, 18), (58, -2), (34, 2), (14, 18)], NAVY, 2.0, tone=NAVY_D, R=14)
            cv.shape([(-8, 80, 1), (8, 80, 1), (5, 40), (9, 14, 1), (-9, 14, 1), (-5, 40)], CRM, 1.8, tone=CRM_D, R=7)
        # eyes under one heavy frown
        eye(cv, (-32, 21), 16.5, 14, 0, iris='#ffd21f', r=.66, look=(3, -1), pupil='dot', line=2.6, lid=TAN, lid_y=(.55, -.15), low=TAN_D, low_y=(-.55, -.75), veins=7, seed=3)
        eye(cv, (32, 21), 16.5, 14, 0, iris='#ffd21f', r=.66, look=(2, -1), pupil='dot', line=2.6, lid=NAVY_L, lid_y=(-.15, .55) if not wink else (-.55, -.35), low=NAVY, low_y=(-.75, -.55), veins=7, seed=4)
        cv.shape([(-62, 30), (-54, 42), (-34, 40), (-14, 26), (-3, 12, 1), (-14, 12), (-32, 25), (-50, 28)], TAN, 2.6, tone=TAN_D, R=7, hi=TAN_L); cv.shape([(62, 30), (54, 42), (34, 40), (14, 26), (3, 12, 1), (14, 12), (32, 25), (50, 28)], NAVY_L, 2.6, tone=NAVY, R=7)
        for a, b, w, k in (((-26, 58), (-14, 38), 2.6, -2), ((-44, 54), (-34, 46), 2.2, -1), ((-58, 6), (-46, -4), 2.4, 2), ((-68, 0), (-56, -12), 2.2, 2), ((62, 2), (50, -6), 2.4, -2)): cv.stripe(a, b, w, k)
        # mouth: dark, with the lower jaw pushed out in front
        m = path([(-52, -34, 1), (-30, -18), (0, -16), (30, -18), (52, -34, 1), (40, -62), (0, -72), (-40, -62)], True); outline(cv, m, 2.6); cv.put(cv.mask(m), GUM)
        J = cv.shape([(-44, -40, 1), (-24, -34), (0, -36), (24, -34), (44, -40, 1), (42, -58), (24, -72), (0, -76), (-24, -72), (-42, -58)], TAN, 2.8, tone=TAN_D, R=13, depth=.6)
        with cv.inside(J): cv.brush([(-30, -58), (0, -64), (30, -58)], 1.8); cv.brush([(-16, -69), (0, -71), (16, -69)], 1.4)
        for x, w in ((-15.5, 9), (-5.2, 9.6), (5.2, 9.6), (15.5, 9)): cv.shape([(x - w * .5, -38, 1), (x + w * .5, -38, 1), (x + w * .42, -27.5), (x, -25.8), (x - w * .42, -27.5)], CRM, 1.6, tone=CRM_D, R=4)
        # flews: two cream curtains
        for g in both(cv):
            F = cv.shape([(0, -2, 1), (16, 4), (40, -1), (60, -18), (70, -42), (62, -60), (46, -60), (33, -44), (16, -27), (0, -23, 1)], CRM, 3.0, tone=CRM_D, R=15, depth=.55, feather=6)
            for x, y in ((28, -14), (40, -20), (34, -27), (48, -32)): dot(cv, (x, y), 1.7)
            cv.brush([(60, -14), (72, -30), (72, -50)], 2.0, taper=(.4, .5))
        # the tusks of the underbite stand in front of the lips
        cv.shape(horn((-27, -41), (-31, 0), 16, 2.5, power=.6), CRM, 2.4, tone=CRM_D, R=7, smooth=False, hi='#ffffff'); cv.shape(horn((27, -41), (31, 0), 16, -2.5, power=.6), YEL, 2.4, tone=YEL_D, R=7, smooth=False, hi='#ffffff')
        for g in both(cv): cv.brush([(17, -38), (27, -44), (37, -40)], 2.4, taper=(.2, .2))
        # nose
        cv.shape([(-24, 4), (-17, 13), (0, 16), (17, 13), (24, 4), (17, -5), (6, -5), (0, -10), (-6, -5), (-17, -5)], '#20233f', 2.4, R=9, rim=NAVY_L, rimw=2.6); dot(cv, (-10, 8), 6, 2.8, 18, '#ffffff')
        for g in both(cv): dot(cv, (11, 1.5), 5.2, 3.6, -20)
        cv.brush([(0, -10), (0, -24)], 2.4, taper=(0, .2)); drop(cv, (-52, -74), .95, '#bfe4ff', NAVY_L, 1.7)


def collar(cv, right_side):
    M = panel(cv, -84, 172, 8, 140, NAVY, NAVY_D, ramp(20, .75, 74, .0, 'v'))
    for y in (31, 94): [cv.brush([(z, y), (z + 6.5, y)], 1.25, TAN, taper=(.1, .1), smooth=False) for z in np.arange(-78, 168, 11.5)]
    for z in (-84, 166): line(cv, [(z, 0), (z, 140)], 2.4)
    cv.speed(-70, 160, 36, 88, 5, 1.2, NAVY_L, seed=4)
    for z in ((-52, -8, 36) if right_side else (-52, -8, 36, 80, 124)): spike(cv, (z - 6, 47), (z + 13, 92), 31, CRM, CRM_D, YEL, YEL_D, 2.2)
    if right_side: line(cv, [(118, 52), (118, 60)], 2.2, YEL); cv.shape(ellipse((118, 57), 6.5), YEL, 1.6, tone=YEL_D, R=3, smooth=False); dot(cv, (118, 57), 3); bone(cv, (88, 43), (148, 43), 7, YEL, YEL_D, 2.0)
    # over the top: a row of studs for the shooter
    T = cv.rect(-84, 172, 99.5, 140); cv.put(T, NAVY)
    for z in np.arange(-62, 160, 26): cv.shape([(z - 9, 101, 1), (z, 110, 1), (z + 9, 101, 1), (z, 92, 1)], YEL, 1.5, tone=YEL_D, R=5)


def fist(cv, seed):
    """The pump: knuckles on top, claws below, a ring in every gap."""
    panel(cv, 258, 486, -20, 110, INK)
    for i, (a, b) in enumerate(((270, 314), (318, 354), (358, 394), (398, 476))):
        w = b - a
        F = cv.shape([(a, 80, 1), (a + w * .5, 84), (b, 80, 1), (b, 40), (b - 1, 16), (a + w * .5, 4), (a + 1, 16), (a, 40)], TAN, 2.4, tone=TAN_D, R=13, depth=.6, hi=TAN_L)
        with cv.inside(F):
            for y in (57, 50): cv.brush([(a + w * .2, y), (a + w * .5, y - 3.5), (a + w * .8, y)], 1.9)
            cv.brush([(a + w * .3, 31), (a + w * .5, 29), (a + w * .7, 31)], 1.4)
        m = a + w * .5; cv.shape(path([(m - 11, 23, 1), (m, 27), (m + 11, 23, 1), (m + 8, 8), (m + 1, -6, 1), (m - 7, 8)], True), CRM, 2.2, tone=CRM_D, R=7, smooth=False, hi='#ffffff')


def neck(cv, seed):
    """Rolls of fat between the head and the collar, a navy patch over two of them."""
    M = panel(cv, -262, -84, -60, 140, TAN, TAN_D, ramp(-250, .9, -196, .10)); cv.screen(M, ramp(20, .7, 74, .0, 'v'), TAN_D, 2.8); at = lambda z: [(z - 34, -36), (z - 2, 12), (z + 9, 48), (z + 3, 84), (z - 16, 118), (z - 34, 150)]                                     # noqa: E731
    with cv.inside(M):
        for i, (z, w) in enumerate(((-90, 0), (-122, 1), (-158, 1), (-196, 1))):
            R = cv.shape(path(at(z) + [(-300, 150, 1), (-300, -36, 1)], True), TAN, 3.6 if w else 0, tone=TAN_D, R=17, depth=.45, smooth=False)
            if i == 1:
                with cv.inside(R): cv.shape([(-196, 58), (-172, 40), (-140, 48), (-104, 70), (-100, 110), (-120, 150), (-190, 150), (-206, 90)], NAVY, 2.4, tone=NAVY_D, R=16)
            if w: cv.brush([(z - 8, 24), (z + 1, 52), (z - 5, 80)], [1.2, 2.6, 1.2], TAN_L, taper=(.4, .4))


def scene(cv, seed, right_side):
    B = panel(cv, -480, -200, -140, 140, NAVY, NAVY_D, glow((-340, 20), 70, .15, 150, .8)); cv.rays((-340, 18), 92, 190, 26, 2.2, NAVY_L, seed=seed, jitter=.5)
    neck(cv, seed); collar(cv, right_side); fist(cv, seed)
    with cv.at((-338, 15), 1.02, 11 if right_side else 8): cv.fill([(-86, 70), (0, 80), (62, 74), (112, 52), (112, 22), (96, 6), (106, -24), (92, -58), (52, -76), (-60, -80), (-110, -20)], INK)
    head(cv, (-343, 21), 1.02, 11 if right_side else 8, not right_side)


def right(cv): scene(cv, 3, True)


def left(cv): scene(cv, 8, False)
