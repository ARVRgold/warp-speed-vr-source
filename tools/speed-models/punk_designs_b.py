"""Designs 2-6 for build_punk_characters (Crimson Reaper, Turbo Ghost, Riot Spark, Nitro Fang, Ash Drifter)."""
import numpy as np
from punk_kitlib import *  # noqa
import build_punk_characters as B
from build_punk_characters import (VOLT, CRIMSON, VIOLET, PI, TORSO, HEAD, torso, torso_surface, head, head_point,
                                   crown_point, pelvis, limb, base_limbs, boot, leather, cloth, metal, scratch, studs_uv,
                                   stripe_mask, stitches, grime, bolt_shape, poly_mask, theta_of, checker, hazard)

BONE = np.array([.86, .81, .69]); CHAR = np.array([.075, .07, .075]); ASH = np.array([.20, .19, .18])
VOID = np.array([.018, .016, .024]); GHOSTW = np.array([.90, .90, .88])
RUST = np.array([.42, .20, .09]); STEEL = np.array([.52, .53, .55]); HAZY = np.array([.95, .78, .05])


def gauss(x, w):
    return np.exp(-(x / w) ** 2)


def adiff(a, b):
    return np.angle(np.exp(1j * (a - b)))


def surface_strap(points, width, thick, tag, part='Jacket', nv=40, ex=4., center_y=(.92, 1.40)):
    """flat strap lying on the torso: thin along the local surface normal, wide across."""
    curve = polyline(points, 3)
    def ref(t):
        t = np.asarray(t, float); dt = 1e-3
        T = curve(np.clip(t + dt, 0, 1)) - curve(np.clip(t - dt, 0, 1)); T /= np.maximum(1e-9, np.linalg.norm(T, axis=-1, keepdims=True))
        p = curve(t); ax = np.stack([np.zeros_like(t), np.clip(p[..., 1], *center_y), np.full_like(t, -.005)], -1)
        n = p - ax; n /= np.maximum(1e-9, np.linalg.norm(n, axis=-1, keepdims=True))
        return np.cross(T, n)
    return tube(curve, A=thick, Bp=width, ref=ref, ex=ex, nu=8, nv=nv, tag=tag, part=part)


def box(c, sx, sy, sz, tag, part, ex=6., nu=16, nv=6, side=0):
    c = np.asarray(c, float)
    return loft_y(c[1] - sy, c[1] + sy, dict(A=const(sx), Bp=const(sz), Bn=const(sz), ex=const(ex)), cx=c[0], cz=c[2],
                  cap=(min(sx, sz) * .25, min(sx, sz) * .25), capfrac=(.12, .12), nu=nu, nv=nv, tag=tag, part=part, side=side)


def cylinder(p0, p1, r, tag, part, cap=.3, nu=18, nv=8, ex=2., e1=None, data=None):
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float); T = p1 - p0
    if e1 is None: e1 = np.cross([0, 1, 0], T) if abs(T[1]) < .9 * np.linalg.norm(T) else np.array([1., 0, 0])
    return Sweep(line_center(p0, p1), axis_frame(T, e1), const(r), const(r), ex=const(ex), cap=(r * cap, r * cap),
                 capfrac=(.18, .18), nu=nu, nv=nv, tag=tag, part=part, data=data)


def head_arc(y, a0, a1, off, A, Bp, tag, ex=4., nv=40, d=HEAD):
    def f(t):
        t = np.asarray(t, float)
        return head_point(a0 + (a1 - a0) * t, y, d, off)
    return tube(f, A=A, Bp=Bp, ref=(0, 1, 0), ex=ex, nu=12, nv=nv, tag=tag, part='AvatarHead')


# =================================================================== 2. CRIMSON REAPER
def reaper_head_mod(theta, t):
    y = 1.445 + (1.83 - 1.445) * np.asarray(t)
    fr = adiff(theta, PI / 2)
    socket = -.017 * (gauss(np.abs(fr) - .36, .17) * gauss(y - 1.675, .022))
    nose = -.012 * gauss(fr, .09) * gauss(y - 1.635, .014)
    brow = .009 * gauss(np.abs(fr), .75) * gauss(y - 1.705, .012)
    cheek = .007 * gauss(np.abs(fr) - .62, .18) * gauss(y - 1.640, .014)
    jaw = -.018 * gauss(np.abs(fr) - 1.05, .35) * smooth(1.66, 1.59, y) * smooth(1.53, 1.58, y)
    teeth = .004 * gauss(np.abs(fr), .45) * gauss(y - 1.603, .010)
    temple = -.006 * gauss(np.abs(fr) - 1.25, .2) * gauss(y - 1.70, .03)
    aero = .05 * gauss(adiff(theta, -PI / 2), .9) * smooth(1.62, 1.80, y)
    return socket + nose + brow + cheek + jaw + teeth + temple + aero


def crimson_reaper():
    S = [torso(tag='suit')]
    tp = torso_surface()
    # blackened rib cage (ChestPlate, authored in jacket preview space)
    for k in range(6):
        y = 1.395 - k * .043; span = .55 + .09 * min(k, 3) - .04 * max(0, k - 3)
        for sd in (-1, 1):
            ths = PI / 2 - sd * np.linspace(.10, span + .55, 9)
            pts = [tp(th, y - .03 * (i / 8) ** 1.5, .010)[()] for i, th in enumerate(ths)]
            S.append(tube(polyline(pts, 2), A=lambda t, k=k: .0055 + .0015 * (1 - t), Bp=lambda t, k=k: .0105 - .003 * t,
                          ref=(0, 1, 0), ex=3., nu=10, nv=24, tag='rib', part='ChestPlate', data=dict(k=k)))
    S.append(tube(polyline([tp(PI / 2, 1.43, .012)[()], tp(PI / 2, 1.30, .015)[()], tp(PI / 2, 1.16, .013)[()]], 2),
                  A=.0075, Bp=.017, ref=(1, 0, 0), ex=3.5, nu=12, nv=24, tag='sternum', part='ChestPlate'))
    # tactical harness: shoulder straps, chest strap, buckles
    for sd in (-1, 1):
        pts = [tp(PI / 2 - sd * .55, .96, .02)[()], tp(PI / 2 - sd * .58, 1.20, .024)[()], tp(PI / 2 - sd * .72, 1.40, .02)[()],
               (sd * .125, 1.505, -.01), tp(-PI / 2 + sd * .72, 1.40, .014)[()], tp(-PI / 2 + sd * .35, 1.22, .012)[()]]
        S.append(B_strap(pts, 'strap'))
    S.append(B_strap([tp(PI / 2 + a, 1.265, .026)[()] for a in np.linspace(-1.25, 1.25, 9)], 'strap'))
    S.append(box((0, 1.265, .17), .022, .018, .010, 'buckle', 'Jacket'))
    for sd in (-1, 1):
        S.append(box((sd * .095, 1.10, .148), .028, .032, .014, 'pouch', 'Jacket'))
    # back: scythe-blade spine plates
    for k in range(5):
        y = 1.42 - k * .06
        p = tp(-PI / 2, y, .004)[()]
        S.append(cone(p, p + np.array([0, .035, -.040]), .018, 0., flat=.25, e1=(0, 1, 0), nu=10, nv=6, tag='bonespike', part='Jacket'))
    S.append(pelvis(tag='suitpants'))
    S.append(tube(arc((0, .935, -.004), .179, .121, -PI, PI), A=.011, Bp=.022, ring=True, ex=4., nu=10, nv=64, tag='belt', part='Belt'))
    S.append(box((0, .935, .124), .028, .022, .008, 'buckle', 'Belt'))
    for sd in (-1, 1):
        S.append(box((sd * .16, .90, .05), .022, .035, .030, 'pouch', 'Belt'))
    # limbs: bone forearms (radius/ulna ridges), femur plates and skull knee caps
    def fa_mod(th, t):
        return .10 * (gauss(adiff(th, -PI / 2 + .45), .22) + gauss(adiff(th, -PI / 2 - .45), .22)) * smooth(.12, .3, t) * smooth(.92, .75, t)
    def th_mod(th, t):
        return .08 * gauss(adiff(th, -PI / 2), .55) * smooth(.1, .3, t) * smooth(.95, .75, t)
    def sh_mod(th, t):
        return .07 * gauss(adiff(th, -PI / 2), .45) * smooth(.05, .25, t) * smooth(.75, .55, t)
    S += base_limbs(fa_mod=fa_mod, th_mod=th_mod, sh_mod=sh_mod)
    for pre in 'LR':
        S.append(ellipsoid((0, .47, -.52), .34, .22, .20, nu=18, nv=12, axis=(0, 1, 0), tag='kneeskull', part=pre + 'Thigh'))
        S.append(cone((0, -.22, -.55), (0, -.50, -.95), .18, 0., flat=.3, e1=(0, 1, 0), nu=10, nv=6, tag='bonespike', part=pre + 'Forearm'))
    for sd in (-1, 1):
        S += boot(sd, tag='boot', chunky=1.05)
        o = np.array([sd * .13, .08, .03])
        S.append(ellipsoid(o + (0, -.024, .13), .058, .030, .05, nu=18, nv=10, tag='bonetoe', part=('L' if sd < 0 else 'R') + 'Boot'))
    # skull aero helmet + glowing sockets + swept crest blade
    S.append(head(mod=reaper_head_mod, tag='skull', nu=64, nv=48))
    for sd in (-1, 1):
        p = head_point(PI / 2 - sd * .36, 1.675, off=-.010)
        S.append(ellipsoid(p, .016, .011, .010, nu=14, nv=8, tag='eyeglow', part='AvatarHead'))
    S.append(tube(lambda t: crown_point(.35 - 1.6 * np.asarray(t), -.004)[0], A=lambda t: .006 + .04 * np.sin(np.clip(np.asarray(t), 0, 1) * PI * .85) ** .7,
                  Bp=.004, ref=(1, 0, 0), ex=3., nu=10, nv=30, tag='crestblade', part='AvatarHead'))
    return S


def B_strap(points, tag, part='Jacket'):
    return surface_strap(points, .016, .0045, tag, part)


def paint_crimson_reaper(c):
    t = c.tag
    if t in ('suit', 'suitpants', 'upper', 'thigh', 'shin', 'fore'):
        cloth(c, CHAR * 1.1)
        if t == 'suit':
            th = theta_of(c)
            # crimson sternum seam lines glowing between the ribs, and spine glow at the back
            c.put(stripe_mask(c.x, 0, .006) * (c.z > 0) * band(c.y, 1.14, 1.44, .005), CRIMSON, 0, .6, emis=CRIMSON)
            c.put(stripe_mask(c.x, 0, .010) * (c.z < 0) * band(c.y, 1.00, 1.46, .005), CRIMSON * .7, 0, .5, emis=CRIMSON * .7)
            stitches(c, np.abs(th) - 1.45)
        if t == 'fore':
            bone = smooth(.03, .06, (np.linalg.norm(np.stack([c.x, c.z], -1), axis=-1) - .051 * (.95 - .2 * c.v)))
            ridge = np.clip(1 - np.abs(np.abs(adiff(np.arctan2(c.z, c.x), -PI / 2)) - .45) / .3, 0, 1) * band(c.v, .14, .9, .03)
            n = c.noise(120, 3, 3)
            c.put(ridge, BONE * (.8 + .25 * n[..., None]), 0., .35, h=.0006 * n)
            c.put(ridge * smooth(.7, .78, fbm(c.M * 300, 2, 5)), BONE * .45)
            c.put(stripe_mask(c.v, .95, .03), CRIMSON * .6, 0, .4, emis=CRIMSON * .5)
        if t == 'thigh':
            plate = np.clip(1 - np.abs(adiff(np.arctan2(c.z, c.x), -PI / 2)) / .5, 0, 1) * band(c.v, .1, .9, .04)
            c.put(smooth(.05, .25, plate), BONE * .9 * (.85 + .2 * c.noise(90, 7, 3))[..., None], 0, .35)
            c.put(smooth(.05, .25, plate) * (np.abs(np.sin(c.v * PI * 7)) < .12), BONE * .3, h=-.0006)
            c.put(smooth(.05, .25, plate) * stripe_mask(np.abs(adiff(np.arctan2(c.z, c.x), -PI / 2)), .55, .04), CRIMSON * .3)
        if t == 'shin':
            plate = np.clip(1 - np.abs(adiff(np.arctan2(c.z, c.x), -PI / 2)) / .6, 0, 1) * band(c.v, .05, .75, .04)
            c.put(smooth(.05, .25, plate), BONE * (.8 + .2 * c.noise(90, 8, 3))[..., None], 0, .35)
            c.put(stripe_mask(np.arctan2(c.z, c.x), -PI / 2, .05) * band(c.v, .1, .7, .03), CRIMSON, 0, .6, emis=CRIMSON * .9)
            c.put(smooth(.78, .8, c.v), np.array([.03, .03, .03]), 0, .55)
        if t == 'upper':
            c.put(band(c.v, .62, .70), CRIMSON * .75, 0, .35, emis=CRIMSON * .25)
        grime(c, .3)
    elif t in ('rib', 'bonespike'):
        n = c.noise(70, c.data.get('k', 0), 4)
        char = smooth(.35, .7, n)
        c.fill(BONE * .30 * (1 + .6 * n[..., None]), 0., .35)
        c.put(smooth(.55, .85, n) * .7, BONE * .62, 0., .3)
        c.put(smooth(.2, .0, np.minimum(c.v, 1 - c.v)) * 0 + smooth(.15, .05, n) , np.array([.05, .03, .03]))
        c.height += (n - .5) * .0008
        if t == 'bonespike': c.put(smooth(.7, 1., c.v), CRIMSON * .8, 0, .5, emis=CRIMSON * .8)
    elif t == 'sternum':
        c.fill(BONE * .12, 0., .4)
        glow = stripe_mask(c.x, 0, .005) + sum(stripe_mask(c.y, 1.395 - k * .043, .006) for k in range(6))
        c.put(np.clip(glow, 0, 1), CRIMSON, 0., .7, emis=CRIMSON)
    elif t in ('strap',):
        cloth(c, np.array([.05, .05, .05]), sm=.3)
        stitches(c, (c.u - .25) * .03); stitches(c, (c.u - .75) * .03)
    elif t == 'buckle':
        metal(c, np.array([.30, .30, .32]), sm=.7)
        c.put(stripe_mask(c.y, 1.265, .006) * (c.z > .1) + 0 * c.u, CRIMSON, 0, .6, emis=CRIMSON * .8)
    elif t == 'pouch':
        cloth(c, np.array([.08, .07, .07]), sm=.25)
        c.put(band(c.v, .70, .78), np.array([.04, .04, .04]), h=.0008)
    elif t == 'belt':
        leather(c, np.array([.05, .045, .045]), sm=.45)
        studs_uv(c, .05, .05, .006, np.ones_like(c.u), h=.002, col=BONE * .9, sm=.35)
    elif t == 'kneeskull':
        y = c.P[..., 1]
        c.fill(BONE * (.85 + .2 * c.noise(80, 2, 3))[..., None], 0., .35)
        sock = (np.sqrt(((np.abs(c.P[..., 0]) - .12) / .09) ** 2 + ((c.P[..., 1] - .45) / .07) ** 2) < 1) * (c.P[..., 2] < -.6)
        c.put(sock, np.array([.02, .0, .0]), 0, .3, emis=CRIMSON * .9, h=-.0015)
    elif t.startswith('boot') or t == 'bonetoe':
        leather(c, np.array([.04, .035, .035]), sm=.5)
        if t == 'bonetoe': c.fill(BONE * (.8 + .2 * c.noise(80, 4, 3))[..., None], 0, .35)
        if t == 'boot_sole': c.fill(np.array([.05, .04, .04]), 0, .2); c.put(band(c.v, .45, .55), CRIMSON * .7, 0, .4, emis=CRIMSON * .4)
        grime(c, .25)
    elif t == 'skull':
        n = c.noise(60, 13, 4)
        c.fill(BONE * (.82 + .22 * n[..., None]), 0., .38)
        c.height += (c.noise(250, 2, 2) - .5) * .0004
        fr = adiff(np.arctan2(c.z + .006, c.x), PI / 2)
        y = c.y
        sock = gauss(np.abs(fr) - .36, .15) * gauss(y - 1.675, .018)
        c.put(smooth(.35, .6, sock), np.array([.02, .005, .01]), 0., .2)
        c.put(smooth(.55, .9, sock), CRIMSON * .5, 0., .3, emis=CRIMSON * .9)
        nose = gauss(fr, .07) * gauss(y - 1.635, .011)
        c.put(smooth(.4, .7, nose), np.array([.03, .02, .02]))
        # teeth row with dark gaps
        trow = band(y, 1.592, 1.614, .002) * (np.abs(fr) < .5)
        gap = (np.abs(((fr / .085) % 1.0) - .5) < .07) * trow
        c.put(gap + stripe_mask(y, 1.603, .0025) * trow, np.array([.05, .03, .03]), h=-.0008)
        # cracks
        d1, d2 = cellular(c.M * 28, 4)
        crack = smooth(.05, .0, d2 - d1) * smooth(.62, .7, c.noise(9, 3, 2))
        c.put(crack, np.array([.25, .18, .12]), h=-.0006 * crack)
        # helmet seams: charcoal aero shell at the back, crimson line
        back = smooth(-.1, -.6, fr * 0 + np.cos(np.arctan2(c.z + .006, c.x) - PI / 2)) * smooth(1.6, 1.64, y)
        c.put(back, CHAR * 1.3, .3, .55)
        c.put(stripe_mask(np.cos(np.arctan2(c.z + .006, c.x) - PI / 2), -.32, .02) * smooth(1.6, 1.64, y), CRIMSON, 0, .6, emis=CRIMSON * .8)
        c.put(smooth(1.555, 1.545, y), CHAR, 0, .3)
    elif t == 'eyeglow':
        c.fill(CRIMSON, 0., .8); c.emis[:] = CRIMSON
    elif t == 'crestblade':
        c.fill(CHAR * 1.2, .4, .6)
        c.put(smooth(.55, .95, c.u * 0 + np.abs(np.sin(c.u * PI * 2))), CRIMSON * .8, 0, .6, emis=CRIMSON * .6)
    elif t == 'badge':
        c.fill(CRIMSON, 0, .6); c.emis[:] = CRIMSON


# =================================================================== 3. TURBO GHOST
GHOST_TORSO = dict(TORSO, W=list(np.array(TORSO['W']) * .96), F=list(np.array(TORSO['F']) * .97))
GHOST_HEAD = dict(HEAD, B=[.056, .058, .095, .135, .155, .168, .165, .135], top=.035,
                  cz=[-.015, -.015, -.014, -.014, -.016, -.02, -.025, -.03])


def ghost_head_mod(theta, t):
    y = 1.445 + (1.83 - 1.445) * np.asarray(t)
    back = adiff(theta, -PI / 2)
    fin = .035 * gauss(back, .12) * smooth(1.62, 1.80, y)
    jaw = .012 * gauss(adiff(theta, PI / 2), .8) * gauss(y - 1.60, .03)
    return fin + jaw


def turbo_ghost():
    S = [torso(d=GHOST_TORSO, tag='gsuit')]
    tp = torso_surface(GHOST_TORSO)
    # twin swept wings on each shoulder blade
    for sd in (-1, 1):
        base = np.array([sd * .14, 1.43, -.08])
        for k, (tip, r0) in enumerate((((sd * .34, 1.68, -.40), .060), ((sd * .31, 1.42, -.42), .045))):
            tip = np.array(tip); T = tip - base
            e1 = np.cross(T, [sd * 1., 0, .3]); e1 /= np.linalg.norm(e1)
            S.append(cone(base + (0, -.03 * k, 0), tip, r0, .0, flat=.13, e1=e1, nu=14, nv=12, tag='wing', part='Jacket', data=dict(k=k)))
        # aero shoulder cowl
        S.append(ellipsoid((sd * .175, 1.46, -.01), .075, .045, .095, nu=22, nv=12, tag='cowl', part='Jacket'))
    # spine slipstream ridge
    S.append(tube(polyline([tp(-PI / 2, 1.47, .0)[()], tp(-PI / 2, 1.25, .004)[()], tp(-PI / 2, 1.00, .0)[()]], 2),
                  A=lambda t: .006 + .012 * np.sin(np.asarray(t) * PI), Bp=.009, ref=(0, 0, 1.), ex=3., nu=10, nv=24, tag='spine', part='Jacket'))
    # ChestPlate: racing chest shield
    S.append(tube(lambda t: tp(PI / 2 + (np.asarray(t) - .5) * 1.5, 1.32 + 0 * np.asarray(t), .008), A=.007,
                  Bp=lambda t: .045 + .02 * np.cos((np.asarray(t) - .5) * PI), ref=(0, 1, 0), ex=4., nu=12, nv=30, tag='shield', part='ChestPlate'))
    S.append(pelvis(tag='gpants'))
    S.append(tube(arc((0, .935, -.004), .176, .119, -PI, PI), A=.008, Bp=.016, ring=True, ex=4., nu=10, nv=64, tag='gbelt', part='Belt'))
    def fa_mod(th, t):
        return .05 * gauss(adiff(th, -PI / 2), .5) * smooth(.2, .4, t) * smooth(.9, .7, t)
    S += base_limbs(fa_mod=fa_mod, th_A=[.56, .55, .5, .43], th_F=[.56, .55, .5, .43], th_B=[.58, .57, .5, .43],
                    sh_A=[.48, .52, .45, .36], sh_F=[.48, .5, .44, .36], sh_B=[.5, .62, .48, .36])
    for pre in 'LR':
        S.append(cone((0, -.25, -.55), (0, .45, -1.05), .38, 0., flat=.12, e1=(0, 1, 0), nu=12, nv=10, tag='gfin', part=pre + 'Forearm'))
        S.append(cone((0, -.30, .50), (0, .20, 1.0), .30, 0., flat=.12, e1=(0, 1, 0), nu=12, nv=10, tag='gfin', part=pre + 'Shin'))
    for sd in (-1, 1):
        S += boot(sd, tag='gboot', width=.96, chunky=.92)
    # sleek racer hood/helmet with wraparound visor and tail spoiler
    S.append(head(d=GHOST_HEAD, mod=ghost_head_mod, tag='ghelm', nu=56, nv=44))
    S.append(head_arc(1.675, PI / 2 - 1.35, PI / 2 + 1.35, .003, .006, .032, 'gvisor', ex=5., nv=48, d=GHOST_HEAD))
    S.append(cone((0, 1.79, -.15), (0, 1.80, -.27), .045, .0, flat=.12, e1=(0, 1, 0), nu=12, nv=8, tag='spoiler', part='AvatarHead'))
    for sd in (-1, 1):
        S.append(cone((sd * .10, 1.74, -.11), (sd * .16, 1.80, -.25), .03, .0, flat=.15, e1=(0, 1, 0), nu=10, nv=8, tag='spoiler', part='AvatarHead'))
    return S


def ghost_veins(c, freq=26., width=.06, amount=1.):
    f = c.M[..., 1] * freq + 2.2 * np.sin(c.M[..., 0] * 13 + c.M[..., 2] * 9) + 1.4 * fbm(c.M * 6, 2, 41)
    v = 1 - smooth(width * .4, width, np.abs((f % 1.0) - .5))
    gate = smooth(.42, .58, fbm(c.M * 5 + 7, 2, 43))
    m = v * gate * amount
    c.put(m, VIOLET * 1.1, 0., .8, emis=VIOLET, h=.0004)
    c.put(smooth(.0, .4, m * 0 + v * gate) * .35 * (1 - m), VIOLET * .5 + GHOSTW * .5)
    return m


def paint_turbo_ghost(c):
    t = c.tag
    if t in ('gsuit', 'gpants', 'upper', 'fore', 'thigh', 'shin'):
        n = c.noise(40, 2, 3)
        c.fill(GHOSTW * (.92 + .1 * n[..., None]), 0., .55)
        if t in ('gsuit', 'gpants'):
            th = theta_of(c)
            side = smooth(.95, 1.05, np.abs(np.sin(th))) * (1 - smooth(.4, .3, np.abs(np.cos(th)) * 0))
            panel = smooth(1.05, 1.15, np.abs(th)) * smooth(2.25, 2.1, np.abs(th))
            c.put(panel, VOID, 0., .75)
            c.put(smooth(1.38, 1.42, c.y) * (t == 'gsuit'), VOID, 0., .75)
            c.put(stripe_mask(np.abs(th), 1.1, .02), VIOLET, 0, .7, emis=VIOLET * .9)
            if t == 'gsuit':
                c.put(stripe_mask(c.x, 0, .03) * (c.z > 0) * band(c.y, .9, 1.38, .004), VOID, 0, .75)
        else:
            ang = np.arctan2(c.z, c.x * (c.side or 1))
            inner = smooth(.4, .6, -np.cos(ang))  # inner side of each limb (toward the body)
            c.put(inner, VOID, 0., .75)
            c.put(stripe_mask(np.cos(ang), -.5, .06), VIOLET, 0, .7, emis=VIOLET * .8)
            if t in ('thigh', 'shin'):
                c.put(band(c.v, .85, .99, .01) * (t == 'thigh') + band(c.v, .78, 1.0, .01) * (t == 'shin'), VOID, 0, .75)
        ghost_veins(c)
        grime(c, .08)
    elif t == 'wing':
        c.fill(GHOSTW * .95, .2, .7)
        edge = smooth(.15, .0, np.abs(np.sin(c.u * PI * 2)) * 0 + np.minimum(c.u, 1 - c.u))
        c.put(smooth(.5, .2, np.abs(np.cos(c.u * 2 * PI))), VOID, 0, .8)
        c.put(stripe_mask(np.abs(np.cos(c.u * 2 * PI)), .62, .08) * smooth(.05, .2, c.v), VIOLET, 0, .8, emis=VIOLET)
        c.put(smooth(.8, 1., c.v), VIOLET, 0, .8, emis=VIOLET)
    elif t in ('cowl', 'shield', 'spine'):
        c.fill(VOID, .1, .8)
        c.put(stripe_mask(c.y, 1.47, .006) + 0 * c.u if t == 'cowl' else 0 * c.u, VIOLET, 0, .8, emis=VIOLET)
        if t == 'shield':
            c.put(np.clip(stripe_mask(c.v, .5, .04) + stripe_mask(np.abs(c.x), .05, .006), 0, 1), VIOLET, 0, .8, emis=VIOLET)
            c.put(band(c.v, .2, .8) * smooth(.02, .0, np.abs(c.y - 1.32) - .035), GHOSTW * .9, 0, .6)
        if t == 'spine': c.put(stripe_mask(c.u, .25, .1) + stripe_mask(c.u, .75, .1), VIOLET, 0, .8, emis=VIOLET * .9)
    elif t == 'gbelt':
        c.fill(VOID, .2, .7); c.put(stripe_mask(c.y, .935, .004), VIOLET, 0, .8, emis=VIOLET)
    elif t == 'gfin':
        c.fill(VOID, .2, .8); c.put(smooth(.55, .9, c.v), VIOLET, 0, .8, emis=VIOLET)
    elif t.startswith('gboot'):
        c.fill(GHOSTW * .93, 0, .55)
        if t == 'gboot_sole': c.fill(VOID, 0, .4); c.put(band(c.v, .35, .65), VIOLET, 0, .8, emis=VIOLET)
        if t == 'gboot_shaft': c.put(smooth(.6, .7, c.v), VOID, 0, .7); c.put(stripe_mask(c.v, .62, .05), VIOLET, 0, .8, emis=VIOLET * .8)
        if t == 'gboot_foot': c.put(stripe_mask(c.y, .085, .004), VIOLET, 0, .8, emis=VIOLET * .7); c.put(smooth(.13, .15, c.z), VOID, 0, .7)
    elif t == 'ghelm':
        n = c.noise(30, 5, 3)
        c.fill(GHOSTW * (.92 + .08 * n[..., None]), .0, .75)
        ang = np.arctan2(c.z + .015, c.x)
        c.put(smooth(.25, .45, np.abs(np.cos(ang))) * 0 + stripe_mask(c.x, 0, .03) * smooth(1.70, 1.72, c.y), VOID, 0, .85)
        c.put(stripe_mask(np.abs(c.x), .019, .004) * smooth(1.70, 1.72, c.y), VIOLET, 0, .8, emis=VIOLET)
        c.put(smooth(1.58, 1.55, c.y), VOID, 0, .7)
        c.put(smooth(1.60, 1.58, c.y) * smooth(1.55, 1.57, c.y) * (c.z > 0), VIOLET * .8, 0, .7, emis=VIOLET * .6)
        ghost_veins(c, 30, .05, .8)
    elif t == 'gvisor':
        c.fill(VOID * .6, 0, .95)
        r = np.stack([c.x, np.zeros_like(c.x), c.z + .02], -1); r /= np.linalg.norm(r, axis=-1, keepdims=True)
        out = smooth(.4, .8, (c.N * r).sum(-1))
        rim = (1 - stripe_mask(c.y, 1.675, .05, .004)) * out
        c.put(rim, VIOLET, 0, .9, emis=VIOLET)
        c.put(out * stripe_mask(c.y, 1.668, .003) * smooth(.3, .6, c.noise(50, 2, 2)), VIOLET * .6, 0, .9, emis=VIOLET * .5)
    elif t == 'spoiler':
        c.fill(VOID, .2, .8); c.put(smooth(.6, .95, c.v), VIOLET, 0, .8, emis=VIOLET)
    elif t == 'badge':
        c.fill(VIOLET, 0, .7); c.emis[:] = VIOLET


# =================================================================== 4. RIOT SPARK
def riot_spark():
    S = [torso(tag='rjacket')]
    tp = torso_surface()
    # oversized spiked pauldron on the avatar LEFT shoulder (x < 0)
    sd = -1
    S.append(ellipsoid((sd * .215, 1.475, -.005), .125, .070, .140, nu=30, nv=16, tag='pauldron', part='Jacket', ex=2.2))
    for k in range(3):
        S.append(ellipsoid((sd * (.255 + .022 * k), 1.425 - .040 * k, -.005), .085 - .006 * k, .03, .13 - .006 * k,
                           nu=26, nv=10, axis=(sd * .45, .89, 0), tag='lame', part='Jacket', data=dict(k=k)))
    for k, (ax, az, L) in enumerate(((.0, .0, .11), (.55, .45, .085), (.55, -.45, .085), (1.0, .0, .08), (.25, .85, .07), (.25, -.85, .07))):
        n = np.array([sd * (.35 + .55 * ax), 1. - .5 * ax, az * .8]); n /= np.linalg.norm(n)
        p = np.array([sd * .215, 1.475, -.005]) + n * np.array([.115, .062, .13]) * .92
        S.append(cone(p - n * .01, p + n * L, .021, 0., nu=12, nv=8, tag='rspike', part='Jacket'))
    # right shoulder: riveted strap + safety pins
    S.append(surface_strap([tp(PI / 2 - .8, 1.36, .006)[()], (.17, 1.50, -.005), tp(-PI / 2 + .8, 1.36, .006)[()]], .018, .004, 'rstrap'))
    # popped collar behind the neck
    def collar(t):
        t = np.asarray(t, float); a = PI * .42 + (2 * PI - PI * .84) * t
        return np.stack([np.sin(a) * .118, 1.515 + .012 * np.cos(a - PI) * 0 + 0 * t, np.cos(a) * .095 - .012], -1)
    S.append(tube(collar, A=.006, Bp=lambda t: .035 + .012 * np.sin(np.asarray(t) * PI), ref=(0, 1, 0), ex=3.5, nu=10, nv=40,
                  tag='rcollar', part='Jacket'))
    # chest strap with badge-buttons (ChestPlate)
    for k, (x, y) in enumerate(((.08, 1.36), (.11, 1.28), (-.09, 1.22), (.0, 1.12))):
        S.append(cylinder(tp(PI / 2 - x * 4, y, -.004)[()], tp(PI / 2 - x * 4, y, .006)[()], .017, 'button', 'ChestPlate', data=dict(k=k)))
    S.append(pelvis(tag='rpants'))
    S.append(tube(arc((0, .935, -.004), .179, .121, -PI, PI), A=.012, Bp=.022, ring=True, ex=4., nu=10, nv=64, tag='rbelt', part='Belt'))
    S.append(box((0, .935, .125), .03, .024, .008, 'rbuckle', 'Belt'))
    S += base_limbs()
    for pre in 'LR':  # knee patches
        S.append(ellipsoid((0, .40, -.50), .40, .26, .14, nu=18, nv=10, tag='rkneepatch', part=pre + 'Thigh'))
    for sd2 in (-1, 1):
        S += boot(sd2, tag='rboot', shaft_top=.19, width=1.04)
    # moto helmet with chin bar, tinted shield and volt goggles strapped on the brow
    S.append(head(tag='rhelm'))
    S.append(head_arc(1.585, PI / 2 - 1.05, PI / 2 + 1.05, .004, .010, .022, 'chinbar', ex=4., nv=36))
    S.append(head_arc(1.665, PI / 2 - 1.15, PI / 2 + 1.15, .002, .005, .040, 'rshield', ex=5., nv=44))
    S.append(head_arc(1.755, -PI, PI, .001, .004, .012, 'gstrap', ex=4., nv=56))
    for sd2 in (-1, 1):
        p = head_point(PI / 2 - sd2 * .38, 1.758, off=-.004)
        n = p - np.array([0, 1.758, -.01]); n[1] = .25; n /= np.linalg.norm(n)
        S.append(cylinder(p, p + n * .026, .024, 'goggle', 'AvatarHead', cap=.25, nu=20, nv=8))
        S.append(tube(lambda t, p=p, n=n: p + n * .028 + (np.cos(np.asarray(t)[..., None] * 2 * PI) * np.cross(n, [0, 1, 0]) / np.linalg.norm(np.cross(n, [0, 1, 0]))
                      + np.sin(np.asarray(t)[..., None] * 2 * PI) * np.array([0, 1, 0])) * .023, A=.0035, ring=True, ref=n, nu=8, nv=24,
                      tag='gogrim', part='AvatarHead'))
    return S


def anarchy_bolt(px, py):
    r = np.sqrt(px * px + py * py)
    ring = (r > .82) & (r < 1.0)
    return np.clip(ring + bolt_shape(px, py, .95), 0, 1)


def paint_riot_spark(c):
    t = c.tag
    if t in ('rjacket', 'rcollar'):
        leather(c, np.array([.07, .065, .07]), sm=.45)
        th = theta_of(c)
        if t == 'rjacket':
            # distressed hazard band at the hem, checker yoke across the shoulders
            hz = hazard(np.abs(th) * .16, c.y, .05) * band(c.y, .88, 1.0, .003)
            c.put(band(c.y, .88, 1.0, .003), HAZY * .9, 0, .4)
            c.put(hz, np.array([.03, .03, .03]))
            yoke = smooth(1.395, 1.405, c.y)
            ck = checker(th * .16, c.y, .022) * yoke
            c.put(yoke, np.array([.88, .88, .84]), 0, .4)
            c.put(ck, np.array([.03, .03, .03]), 0, .45)
            # anarchy-bolt stencil on the chest (spray red with overspray)
            px, py = (c.x - .02) / .085, (c.y - 1.25) / .085
            front = (c.z > .05)
            sym = anarchy_bolt(px, py) * front
            spray = smooth(.25, .55, c.noise(400, 3, 2))
            c.put(sym * (.75 + .25 * spray), CRIMSON * .95, 0, .35, h=.0002)
            over = np.exp(-np.maximum(0, np.sqrt(px ** 2 + py ** 2) - 1) * 8) * front * smooth(.55, .8, c.noise(250, 4, 2)) * .5
            c.put(over * (1 - sym), CRIMSON * .7)
            # back: big checker panel with bolt
            bx, by = c.x / .12, (c.y - 1.2) / .12
            bp = (np.abs(bx) < 1) & (np.abs(by) < 1) & (c.z < -.03)
            c.put(bp * 1., np.array([.9, .9, .86]), 0, .4)
            c.put(bp * checker(c.x, c.y, .03), np.array([.03, .03, .03]))
            c.put(bp * bolt_shape(bx, by, .9), HAZY, 0, .4)
            # zipper
            c.put(stripe_mask(c.x, .012, .006) * front * (c.y < 1.45), np.array([.6, .6, .62]), 1, .6, h=.0005)
            # rips and safety pins
            tear = smooth(.74, .79, fbm(c.M * np.array([45, 15, 45]), 3, 6))
            c.put(tear, np.array([.85, .85, .8]), 0, .3, h=-.001)
        grime(c, .35)
    elif t in ('pauldron', 'lame', 'rspike'):
        metal(c, np.array([.62, .62, .64]), sm=.55, scratches=1.)
        if t == 'pauldron':
            c.put(hazard(c.x, c.z, .04) * band(c.y, 1.41, 1.45, .002), HAZY, 0., .4)
            studs_uv(c, .03, .03, .006, smooth(1.44, 1.46, c.y), h=.002)
            c.put(smooth(.55, .8, c.noise(30, 9, 3)) * .5, RUST * .8, .3, .2)
        if t == 'lame':
            c.put(band(c.v, .45, .55), np.array([.15, .15, .16]))
            studs_uv(c, .025, .2, .004, band(c.v, .48, .52, .0), h=.0015)
        if t == 'rspike':
            c.put(smooth(.8, 1., c.v), HAZY, 0., .6, emis=HAZY * .3)
    elif t == 'rstrap':
        leather(c, np.array([.05, .05, .05])); studs_uv(c, .2, .025, .005, np.ones_like(c.u), h=.002)
    elif t == 'button':
        k = c.data.get('k', 0)
        col = [CRIMSON, HAZY, np.array([.9, .9, .88]), VOLT][k]
        c.fill(col, 0, .7)
        d = np.sqrt(c.u * 0 + (c.v - 1) ** 2)
        c.put(smooth(.55, .6, c.v) * (np.abs(np.sin(c.u * 2 * PI * 2)) < .3), np.array([.03, .03, .03]))
        c.put(smooth(.9, .95, c.v) * 0, col)
    elif t in ('rpants', 'thigh', 'shin'):
        cloth(c, np.array([.10, .11, .13]))
        if t == 'shin':
            c.put(band(c.v, .70, .80, .004), HAZY, 0, .4)
            c.put(band(c.v, .70, .80, .004) * hazard(np.arctan2(c.z, c.x) * .05, c.y, .03), np.array([.03, .03, .03]))
            c.put(smooth(.82, .84, c.v) * checker(np.arctan2(c.z, c.x) * .06, c.y, .02), np.array([.85, .85, .8]))
        if t == 'thigh':
            c.put(stripe_mask(np.arctan2(c.z, c.x * (c.side or 1)), 0, .15, .02), np.array([.85, .85, .8]), 0, .4)
            c.put(stripe_mask(np.arctan2(c.z, c.x * (c.side or 1)), 0, .15, .02) * checker(c.y, c.y * 0, .015), np.array([.03, .03, .03]))
        grime(c, .3)
    elif t == 'rkneepatch':
        c.fill(np.array([.88, .88, .84]), 0, .35)
        c.put(checker(c.P[..., 0] * .14, c.P[..., 1] * .4, .02), np.array([.03, .03, .03]))
        stitches(c, (c.v - .2) * .02); stitches(c, (c.v - .8) * .02)
    elif t == 'upper':
        leather(c, np.array([.07, .065, .07]), sm=.45)
        # hazard tape wrap on the left arm only, checker cuff on the right
        if c.part[0] == 'L':
            hb = band(c.v, .35, .62, .004); c.put(hb, HAZY, 0, .45)
            c.put(hb * hazard(np.arctan2(c.z, c.x) * .02, c.y, .03), np.array([.03, .03, .03]))
        else:
            c.put(band(c.v, .55, .68, .004), CRIMSON * .85, 0, .35)
    elif t == 'fore':
        leather(c, np.array([.07, .065, .07]), sm=.45)
        c.put(band(c.v, .6, .93), np.array([.88, .88, .84]), 0, .4)
        c.put(band(c.v, .6, .93) * checker(np.arctan2(c.z, c.x) * .045, c.y, .018), np.array([.03, .03, .03]))
        studs_uv(c, .018, .2, .0045, band(c.v, .2, .25, .0), h=.002)
    elif t in ('rbelt',):
        leather(c, np.array([.05, .05, .05])); studs_uv(c, .03, .05, .008, np.ones_like(c.u), h=.003, pyramid=True)
    elif t == 'rbuckle':
        metal(c, np.array([.82, .82, .85]), sm=.8)
        c.put(stripe_mask(c.x, 0, .012) * stripe_mask(c.y, .935, .03), HAZY, 0, .6, emis=HAZY * .4)
    elif t.startswith('rboot'):
        c.fill(np.array([.06, .06, .07]), 0, .4)
        if t == 'rboot_shaft':
            c.put(checker(np.arctan2(c.z - .03, c.x) * .06, c.y, .02) * smooth(.3, .35, c.v), np.array([.9, .9, .86]), 0, .4)
            c.put(stripe_mask(c.v, .97, .05), CRIMSON * .85, 0, .4)
        if t == 'rboot_sole': c.fill(np.array([.9, .9, .86]), 0, .3); c.put(band(c.v, .45, .55), HAZY, 0, .4)
        if t == 'rboot_foot':
            c.put(smooth(.12, .14, c.z) + smooth(-.02, -.04, c.z - .03) * 0, np.array([.9, .9, .86]), 0, .4)
            c.put(stripe_mask(c.x - (0.13 if c.side > 0 else -.13), 0, .02) * smooth(.07, .1, c.y) * band(c.z, .0, .13, .004), HAZY, 0, .4)
        grime(c, .3)
    elif t == 'rhelm':
        c.fill(np.array([.08, .08, .09]), .2, .7)
        ang = np.arctan2(c.x, c.z + .006)
        c.put(stripe_mask(ang, 0, .10) * smooth(1.69, 1.71, c.y), HAZY, 0, .65)
        c.put(stripe_mask(ang, 0, .10) * smooth(1.69, 1.71, c.y) * hazard(ang * .1, c.y, .025), np.array([.03, .03, .03]))
        c.put(stripe_mask(np.abs(ang), 1.4, .25) * band(c.y, 1.6, 1.74, .003), CRIMSON * .85, 0, .6)
        sc = scratch(c, 31, 50, .03); c.put(sc, np.array([.45, .45, .47]), .5, .5, h=-.0004 * sc)
        c.put(smooth(1.555, 1.545, c.y), np.array([.04, .04, .045]), 0, .3)
    elif t == 'chinbar':
        c.fill(np.array([.08, .08, .09]), .2, .7)
        c.put(np.abs(np.sin(c.v * PI * 9)) < .25, np.array([.03, .03, .03]), h=-.0006)
    elif t == 'rshield':
        c.fill(np.array([.08, .03, .02]), .4, .95)
        c.put(stripe_mask(c.u, .5, .1) * 0, HAZY)
    elif t == 'gstrap':
        cloth(c, np.array([.05, .05, .05]))
        c.put(stripe_mask(np.abs((c.v * 20) % 1 - .5), .5, .3), HAZY * .9, 0, .35)
    elif t == 'goggle':
        n = c.noise(60, 7, 2)
        c.fill(np.array([.25, .25, .27]), 1., .6)
        lens = smooth(.82, .86, c.v)
        c.put(lens, HAZY * .9 + VOLT * .1, 0, .95, emis=(VOLT * .5 + HAZY * .5) * .9)
    elif t == 'gogrim':
        metal(c, np.array([.3, .3, .32]), sm=.6, scratches=.3)
    elif t == 'badge':
        c.fill(CRIMSON, 0, .5)


# =================================================================== 5. NITRO FANG
NITRO_TORSO = dict(TORSO, W=list(np.array(TORSO['W']) * np.array([1, 1, 1.03, 1.05, 1.07, 1.08, 1.08, 1.06, 1.04])),
                   F=list(np.array(TORSO['F']) * 1.04), B=list(np.array(TORSO['B']) * 1.05))


def nitro_fang():
    S = [torso(d=NITRO_TORSO, tag='nsuit')]
    tp = torso_surface(NITRO_TORSO)
    # heavy riveted rust-steel shoulders
    for sd in (-1, 1):
        S.append(ellipsoid((sd * .205, 1.47, -.005), .118, .072, .132, nu=30, nv=16, tag='nshoulder', part='Jacket', ex=2.3))
        S.append(ellipsoid((sd * .265, 1.40, -.005), .075, .03, .118, nu=24, nv=10, axis=(sd * .5, .87, 0), tag='nlame', part='Jacket'))
        S.append(cylinder((sd * .19, 1.535, .02), (sd * .19, 1.55, .02), .022, 'gauge', 'Jacket', cap=.2, nu=20, nv=6))
    # chest plate (ChestPlate): rust steel slab + gauge
    S.append(tube(lambda t: tp(PI / 2 + (np.asarray(t) - .5) * 1.7, 1.30 + 0 * np.asarray(t), .012), A=.009,
                  Bp=lambda t: .075 + .02 * np.cos((np.asarray(t) - .5) * PI), ref=(0, 1, 0), ex=5., nu=12, nv=34, tag='nplate', part='ChestPlate'))
    p = tp(PI / 2 + .45, 1.335, .02)[()]
    S.append(cylinder(p - np.array([0, 0, .005]), p + np.array([0, 0, .016]), .024, 'gauge', 'ChestPlate', cap=.2, nu=22, nv=6, e1=(1, 0, 0)))
    # twin crimson nitro canisters on the upper back + mounting bands + feed pipes
    for sd in (-1, 1):
        x = sd * .068; z = -.175
        S.append(cylinder((x, 1.15, z), (x, 1.47, z), .040, 'canister', 'Jacket', cap=.9, nu=26, nv=20, data=dict(sd=sd)))
        S.append(cylinder((x, 1.47, z), (x, 1.51, z), .014, 'valve', 'Jacket', cap=.4, nu=14, nv=6))
        S.append(cylinder((x, 1.505, z), (x - sd * .0, 1.505, z + .03), .008, 'valve', 'Jacket', cap=.5, nu=10, nv=6))
        S.append(tube(polyline([(x, 1.50, z + .025), (x * 1.4, 1.53, -.10), (sd * .15, 1.52, -.04), (sd * .17, 1.47, .02)], 2),
                      A=.009, nu=10, nv=24, tag='pipe', part='Jacket'))
    for y in (1.21, 1.40):
        S.append(tube(lambda t, y=y: np.stack([(np.asarray(t) - .5) * .25, np.full(np.shape(t), y), np.full(np.shape(t), -.175) - .045 * np.cos((np.asarray(t) - .5) * PI * 1.0) * 0], -1),
                      A=.010, Bp=.046, ref=(0, 0, 1), ex=5., nu=10, nv=12, tag='bracket', part='Jacket'))
    S.append(cylinder((0, 1.30, -.12), (0, 1.30, -.215), .03, 'gauge', 'Jacket', cap=.2, nu=22, nv=6, e1=(1, 0, 0)))
    S.append(pelvis(tag='npants'))
    S.append(tube(arc((0, .935, -.004), .181, .123, -PI, PI), A=.013, Bp=.026, ring=True, ex=4., nu=10, nv=64, tag='nbelt', part='Belt'))
    for sd in (-1, 1):
        S.append(box((sd * .15, .89, .08), .03, .035, .025, 'npouch', 'Belt'))
    def fa_mod(th, t): return .12 * smooth(.25, .35, t) * smooth(.9, .8, t)
    S += base_limbs(fa_mod=fa_mod, ua_A=[.66, .63, .57, .52], ua_F=[.66, .63, .57, .52], ua_B=[.66, .63, .57, .52])
    for pre in 'LR':
        S.append(ellipsoid((0, .45, -.48), .48, .26, .26, nu=20, nv=12, tag='nknee', part=pre + 'Thigh', ex=2.6))
        S.append(ellipsoid((0, -.1, -.40), .5, .45, .28, nu=20, nv=12, tag='nshinplate', part=pre + 'Shin', ex=2.8))
    for sd in (-1, 1):
        S += boot(sd, tag='nboot', chunky=1.15, width=1.08)
        o = np.array([sd * .13, .08, .03])
        S.append(ellipsoid(o + (0, -.02, .125), .064, .036, .058, nu=20, nv=10, tag='ntoe', part=('L' if sd < 0 else 'R') + 'Boot'))
    # head: steel helmet, fanged respirator muzzle, cheek filters, slit goggles
    S.append(head(tag='nhelm'))
    def mz(tt):
        tt = np.asarray(tt, float); z = .07 + .12 * tt
        return np.stack([np.zeros_like(z), 1.617 - .012 * tt, z], -1)
    muzzle = Sweep(mz, axis_frame([0, 0, 1], [1, 0, 0]), interp([0, .6, 1], [.074, .064, .050]), interp([0, .6, 1], [.052, .046, .038]),
                   ex=const(2.6), cap=(.0, .02), capfrac=(.05, .2), nu=32, nv=16, tag='muzzle', part='AvatarHead')
    S.append(muzzle)
    U, V = np.meshgrid(np.linspace(0, 1, 721), np.linspace(.55, .95, 41)); MP = muzzle(U, V).reshape(-1, 3)
    for k in range(9):  # fangs hanging from the muzzle's lower front edge
        x = (k - 4) * .011
        cand = MP[(np.abs(MP[:, 0] - x) < .002) & (MP[:, 1] < 1.60)]
        cand = cand[cand[:, 2] > cand[:, 2].max() - .025] if len(cand) else cand
        if not len(cand): continue
        p = cand[np.argmin(cand[:, 1] - cand[:, 2] * .6)]
        big = k in (1, 7); L = .034 if big else .017 + .006 * (k % 2)
        S.append(cone(p + (0, .006, -.004), p + (x * .3, -L, .004), .0065 if big else .0045, 0., nu=10, nv=6, tag='fang', part='AvatarHead'))
    S.append(head_arc(1.570, PI / 2 - .55, PI / 2 + .55, .006, .008, .010, 'jawplate', ex=3., nv=24))
    for sd in (-1, 1):
        base = np.array([sd * .062, 1.605, .095]); d = np.array([sd * .8, -.15, .6]); d /= np.linalg.norm(d)
        S.append(cylinder(base, base + d * .045, .026, 'filter', 'AvatarHead', cap=.3, nu=22, nv=10))
    S.append(head_arc(1.685, PI / 2 - .75, PI / 2 + .75, .003, .006, .012, 'nslit', ex=5., nv=36))
    for k in range(3):  # riveted crest ridge
        pass
    S.append(tube(lambda t: crown_point(.55 - 1.9 * np.asarray(t), .002)[0], A=.010, Bp=.008, ref=(1, 0, 0), ex=4., nu=10, nv=30, tag='nridge', part='AvatarHead'))
    return S


def rust_steel(c, rust=.55, seed=3, sm=.5):
    metal(c, STEEL * .9, sm=sm, scratches=.8, seed=seed)
    n = fbm(c.M * 18, 4, seed + 5)
    r = smooth(1 - rust, 1.05 - rust * .5, n)
    c.put(r, RUST * (.7 + .6 * c.noise(120, seed, 2)[..., None]), .1, .2, h=.0004 * r)
    return r


def rivets(c, mask, sx=.03, sy=.03):
    studs_uv(c, sx, sy, .0045, mask, h=.0018, col=STEEL * 1.1, sm=.6)


def paint_nitro_fang(c):
    t = c.tag
    if t in ('nsuit', 'npants', 'upper', 'thigh', 'shin', 'fore'):
        cloth(c, np.array([.10, .105, .09]))
        if t == 'nsuit':
            th = theta_of(c)
            c.put(band(c.y, 1.02, 1.14, .003) * (c.z > 0), np.array([.06, .06, .055]), h=.0006)
            c.put(stripe_mask(np.abs(th), 1.57, .04), CRIMSON * .7, 0, .4)
        if t == 'fore':
            armor = band(c.v, .27, .88, .02)
            r = rust_steel(c, .5, 4); c.put(1 - armor, np.array([.10, .105, .09]), 0, .2)
            rivets(c, armor * (band(c.v, .29, .33, 0) + band(c.v, .82, .86, 0)), .02, .2)
            c.put(armor * stripe_mask(c.v, .58, .03), VOLT, 0, .6, emis=VOLT * .7)
        if t == 'upper':
            c.put(band(c.v, .5, .62), CRIMSON * .7, 0, .35)
        if t == 'shin': c.put(smooth(.8, .83, c.v), np.array([.05, .05, .05]), 0, .5)
        grime(c, .4)
    elif t in ('nshoulder', 'nlame', 'nplate', 'nknee', 'nshinplate', 'ntoe', 'bracket'):
        rust_steel(c, .55 if t != 'bracket' else .35, seed={'nshoulder': 1, 'nlame': 2, 'nplate': 3, 'nknee': 4}.get(t, 5))
        if t == 'nshoulder':
            rivets(c, band(c.v, .58, .62, .0) + band(c.v, .30, .34, .0), .03, .3)
            c.put(hazard(c.x * .5, c.z, .04) * band(c.v, .62, .70, .003) * 0, np.array([.03, .03, .03]))
        if t == 'nplate':
            rivets(c, band(c.u, .02, .08, 0) * 0 + band(c.v, .05, .1, 0) + band(c.v, .9, .95, 0) + band(np.abs(c.y - 1.30), .062, .072, 0), .025, .025)
            c.put(stripe_mask(c.y, 1.25, .012) * (np.abs(c.x) < .09), CRIMSON * .8, .2, .4)
        if t == 'nknee': rivets(c, band(c.v, .45, .55, 0), .025, .2)
    elif t == 'canister':
        c.fill(CRIMSON * .85 * (.9 + .15 * c.noise(40, 2, 2)[..., None]), .6, .78)
        bands = band(c.v, .2, .26, .003) + band(c.v, .74, .80, .003)
        c.put(np.clip(bands, 0, 1), STEEL, 1., .6, h=.0006)
        c.put(stripe_mask(c.v, .5, .2) * stripe_mask(np.sin(c.u * 2 * PI), 0, .5) * 0, VOLT)
        c.put(band(c.v, .46, .54, .003) * (np.abs(np.cos(c.u * 2 * PI)) > .85), VOLT, 0, .6, emis=VOLT * .8)
        c.put(smooth(.88, .95, c.v) + smooth(.12, .05, c.v), STEEL * .8, 1, .55)
        c.height -= scratch(c, 5) * .0002
    elif t in ('valve', 'pipe'):
        metal(c, np.array([.6, .58, .52]), sm=.6, scratches=.4)
        if t == 'pipe': c.put(band(c.v, .45, .5) + band(c.v, .2, .25), CRIMSON * .8, .2, .5)
    elif t == 'gauge':
        c.fill(STEEL * .7, 1, .6)
        face = smooth(.86, .9, c.v)
        c.put(face, np.array([.02, .03, .0]), 0, .9)
        ring = face * stripe_mask(np.abs(c.v - .97), .015, .012)
        tick = face * (np.abs(np.sin(c.u * 2 * PI * 6)) < .2) * band(c.v, .93, .97, .0)
        needle = face * (np.abs(adiff(c.u * 2 * PI, 1.1)) < .08)
        c.put(np.clip(ring + tick + needle, 0, 1), VOLT, 0, .9, emis=VOLT)
    elif t in ('nbelt', 'npouch'):
        leather(c, np.array([.07, .06, .05]), sm=.35)
        if t == 'nbelt': rivets(c, np.ones_like(c.u), .04, .05)
    elif t.startswith('nboot'):
        leather(c, np.array([.05, .045, .04]), sm=.4)
        if t == 'nboot_sole': c.fill(np.array([.05, .05, .05]), 0, .2); c.height += (np.sin(c.uu * 300) > .4) * .0008
        grime(c, .4)
    elif t == 'nhelm':
        rust_steel(c, .45, 7, .55)
        rivets(c, stripe_mask(c.y, 1.735, .006) + stripe_mask(c.y, 1.585, .006), .025, .02)
        c.put(smooth(1.56, 1.55, c.y), np.array([.06, .06, .06]), 0, .3)
    elif t == 'muzzle':
        rust_steel(c, .35, 9, .55)
        grill = band(c.v, .35, .85, .01) * (np.abs(np.sin(c.v * 70)) < .35) * (c.y > 1.6)
        c.put(grill, np.array([.02, .02, .02]), 0, .3, h=-.0008)
        c.put(stripe_mask(c.x, 0, .004) * (c.y > 1.62), np.array([.02, .02, .02]), h=-.0008)
        c.put(smooth(.85, .95, c.v) * (c.y < 1.6), np.array([.04, .0, .0]), 0, .4, emis=CRIMSON * .5)
    elif t == 'fang':
        c.fill(np.array([.92, .90, .82]), 0, .6)
        c.put(smooth(.3, .0, c.v), np.array([.5, .1, .08]))
    elif t == 'jawplate':
        rust_steel(c, .3, 11, .55)
    elif t == 'filter':
        c.fill(np.array([.12, .12, .12]), .8, .55)
        cap = smooth(.85, .9, c.v)
        c.put(cap, np.array([.03, .03, .03]))
        c.put(cap * (np.abs(np.sin(c.u * 2 * PI * 8)) < .3), STEEL, 1, .6, h=.0005)
        c.put(band(c.v, .3, .4), CRIMSON * .8, .2, .5)
    elif t == 'nslit':
        c.fill(np.array([.02, .02, .02]), 0, .9)
        r = np.stack([c.x, np.zeros_like(c.x), c.z + .006], -1); r /= np.linalg.norm(r, axis=-1, keepdims=True)
        out = smooth(.5, .8, (c.N * r).sum(-1))
        slit = stripe_mask(c.y, 1.685, .012, .002) * out * (1 - stripe_mask(c.x, 0, .014))
        c.put(slit, VOLT, 0, .9, emis=VOLT)
    elif t == 'nridge':
        rust_steel(c, .3, 12); rivets(c, np.ones_like(c.u), .2, .025)
    elif t == 'badge':
        c.fill(VOLT, 0, .6); c.emis[:] = VOLT


# =================================================================== 6. ASH DRIFTER
def drifter_head_mod(theta, t):
    y = 1.445 + (1.83 - 1.445) * np.asarray(t)
    fr = adiff(theta, PI / 2)
    # hood peak at the back-top and loose drape at the sides
    peak = .025 * gauss(adiff(theta, -PI / 2) , .7) * smooth(1.70, 1.83, y)
    drape = .018 * smooth(1.62, 1.52, y) * (1 - gauss(fr, .9))
    # porcelain half-mask on the avatar right half of the face (x > 0 -> fr < 0)
    mask = .009 * smooth(.08, -.02, fr) * smooth(1.0, .85, np.sqrt(((fr + .42) / .62) ** 2 + ((y - 1.672) / .098) ** 2))
    eye = -.008 * gauss(fr + .37, .14) * gauss(y - 1.675, .016)
    return peak + drape + mask + eye * (fr < 0)


def ash_drifter():
    S = [torso(tag='coat')]
    tp = torso_surface()
    # lapels and double-breasted buttons
    for sd in (-1, 1):
        pts = [tp(PI / 2 + sd * .62, 1.47, .006)[()], tp(PI / 2 + sd * .42, 1.32, .009)[()], tp(PI / 2 + sd * .25, 1.17, .008)[()], tp(PI / 2 + sd * .12, 1.02, .006)[()]]
        S.append(tube(polyline(pts), A=.028, Bp=.0055, ref=lambda t: np.array([0, 0, 1.]), ex=4., nu=12, nv=20, tag='dlapel', part='Jacket', side=sd))
        for y in (1.20, 1.10, 1.00):
            p = tp(PI / 2 + sd * .42, y, -.002)[()]
            S.append(cylinder(p, p + np.array([0, 0, .010]), .010, 'dbutton', 'Jacket', cap=.3, nu=14, nv=4, e1=(1, 0, 0)))
    # high flared collar, open at the front
    def collar(t):
        t = np.asarray(t, float); a = PI * .30 + (2 * PI - PI * .60) * t
        return np.stack([np.sin(a) * .122, np.full_like(a, 1.545), np.cos(a) * .102 - .012], -1)
    def cref(t):
        t = np.asarray(t, float); a = PI * .30 + (2 * PI - PI * .60) * t
        return np.stack([np.sin(a) * .25, np.ones_like(a), np.cos(a) * .25], -1)
    S.append(tube(collar, A=.007, Bp=lambda t: .062 - .022 * np.abs(np.cos(np.asarray(t) * PI)), ref=cref, ex=3.5, nu=10, nv=44,
                  tag='dcollar', part='Jacket'))
    # weathered steel plate on the right shoulder
    S.append(ellipsoid((.20, 1.47, -.005), .10, .055, .115, nu=26, nv=14, tag='dplate', part='Jacket', ex=2.4))
    S.append(ellipsoid((.245, 1.41, -.005), .065, .025, .10, nu=22, nv=8, axis=(.5, .87, 0), tag='dplate', part='Jacket'))
    # ChestPlate: buckled chest belt across the coat
    S.append(surface_strap([tp(PI / 2 + a, 1.33 - .10 * (a + 1.2) / 2.4, .012)[()] for a in np.linspace(-1.25, 1.25, 9)], .014, .004, 'dstrap', 'ChestPlate'))
    S.append(pelvis(tag='dpants'))
    S.append(tube(arc((0, .94, -.004), .180, .122, -PI, PI), A=.011, Bp=.02, ring=True, ex=4., nu=10, nv=64, tag='dbelt', part='Belt'))
    # trench coat tails: five flared strips hanging from the hips (open front, back slit)
    for k, (ang, wid) in enumerate(((-PI, .060), (-PI + .55, .07), (PI - .55, .07), (-1.65, .075), (1.65, .075))):
        r0 = np.array([np.sin(ang) * .178, 0, np.cos(ang) * .121 - .004]); r1 = r0 * np.array([1.38, 0, 1.55])
        p0 = r0 + (0, .965, 0); p1 = r1 + (0, .44, 0)
        pm = (p0 + p1) / 2 + r0 * .12 + (0, .02, 0)
        rad = np.array([np.sin(ang), 0, np.cos(ang)])
        S.append(tube(polyline([p0, pm, p1], 2), A=lambda t, w=wid: w * (1 + .45 * np.asarray(t)), Bp=.0055, ref=rad, ex=5.,
                      cap=(.004, .004), nu=10, nv=26, tag='tail', part='Belt', data=dict(k=k)))
    # limbs: crimson hazard wraps (spiral ridges) and steel bracers / shin plates
    def wrap_mod(th, t): return .035 * (np.sin(th * 1 + np.asarray(t) * 2 * PI * 7) > .6)
    def ua_mod(th, t): return .03 * smooth(.4, .9, np.sin(th + np.asarray(t) * 2 * PI * 6)) * band(np.asarray(t), .25, .85, .05)
    def fa_mod(th, t): return .11 * gauss(adiff(th, -PI / 2), .8) * smooth(.3, .4, t) * smooth(.88, .78, t) + \
        .03 * smooth(.4, .9, np.sin(th + np.asarray(t) * 2 * PI * 7)) * band(np.asarray(t), .08, .3, .03)
    def sh_mod(th, t): return .09 * gauss(adiff(th, -PI / 2), .6) * smooth(.05, .2, t) * smooth(.7, .55, t)
    S += base_limbs(ua_mod=ua_mod, fa_mod=fa_mod, sh_mod=sh_mod)
    for sd in (-1, 1):
        S += boot(sd, tag='dboot', shaft_top=.20)
    # hooded head with cracked porcelain half-mask and hood brim
    S.append(head(mod=drifter_head_mod, tag='hood', nu=64, nv=48))
    brim = polyline([(-.116, 1.56, .055), (-.126, 1.70, .085), (-.075, 1.80, .105), (0, 1.83, .112), (.075, 1.80, .105), (.126, 1.70, .085), (.116, 1.56, .055)], 3)
    S.append(tube(brim, A=.012, Bp=.008, ref=(0, 0, 1), ex=3., nu=10, nv=40, tag='brim', part='AvatarHead'))
    return S


def paint_ash_drifter(c):
    t = c.tag
    COAT = np.array([.17, .155, .14])
    if t in ('coat', 'dcollar', 'dlapel', 'tail'):
        n = c.noise(25, 4, 4)
        cloth(c, COAT * (.85 + .3 * n[..., None]), sm=.22)
        # ash dusting and weathered fade
        ash = smooth(.5, .8, fbm(c.M * 45, 3, 8))
        c.put(ash * .45, np.array([.42, .41, .40]))
        if t == 'coat':
            th = theta_of(c)
            c.put(stripe_mask(np.abs(th), 1.57, .02) + 0 * c.u, COAT * .5, h=-.0004)
            stitches(c, (np.abs(th) - 1.50) * .1)
            # back sigil: cracked circle glowing volt
            bx, by = c.x / .08, (c.y - 1.30) / .08
            r = np.sqrt(bx ** 2 + by ** 2) * (c.z < -.03)
            c.put(stripe_mask(r, .9, .1) * (c.z < -.03), np.array([.9, .88, .82]), 0, .3)
            d1, d2 = cellular(c.M * 30, 9)
            crack = smooth(.04, .0, d2 - d1) * (r < .9) * (c.z < -.03) * smooth(.45, .6, c.noise(12, 2, 2))
            c.put(crack, VOLT, 0, .4, emis=VOLT * .8)
        if t == 'tail':
            c.put(smooth(.85, 1., c.v) * smooth(.5, .7, fbm(c.M * 60, 3, c.data['k'])), np.array([.08, .07, .06]))
            c.put(stripe_mask(c.v, .93, .015), CRIMSON * .75, 0, .3)
        if t == 'dcollar':
            c.put(smooth(.9, .97, np.abs(np.sin(c.u * PI))) * 0 + stripe_mask(c.y, 1.585, .006), CRIMSON * .75, 0, .3)
        grime(c, .45)
    elif t in ('dbutton',):
        metal(c, np.array([.45, .43, .40]), sm=.5, scratches=.5)
    elif t in ('dplate',):
        metal(c, np.array([.45, .46, .47]), sm=.45, scratches=1.)
        c.put(smooth(.55, .75, fbm(c.M * 20, 4, 3)) * .7, RUST * .7, .2, .25)
        studs_uv(c, .03, .2, .005, band(c.v, .35, .4, .0), h=.0015)
        c.put(hazard(c.x, c.z, .035) * band(c.y, 1.44, 1.46, .002), CRIMSON * .8, .1, .4)
    elif t in ('dstrap', 'dbelt'):
        leather(c, np.array([.08, .06, .045]), sm=.35)
        studs_uv(c, .06, .3, .006, np.ones_like(c.u), h=.0015, col=(.5, .48, .44), sm=.5)
    elif t in ('dpants', 'thigh'):
        cloth(c, np.array([.12, .115, .11]))
        grime(c, .45)
    elif t in ('upper', 'fore', 'shin'):
        cloth(c, np.array([.12, .115, .11]))
        ang = np.arctan2(c.z, c.x)
        wrapf = ((ang / (2 * PI) + c.v * (6 if t == 'upper' else 7)) % 1.0)
        if t == 'upper':
            wr = band(c.v, .25, .85, .02)
            c.put(wr, CRIMSON * .8, 0, .3)
            c.put(wr * (wrapf < .5), np.array([.05, .04, .04]), 0, .3)
            c.put(wr * stripe_mask(wrapf, .5, .04) * smooth(.5, .7, c.noise(20, 2, 2)), np.array([.9, .86, .8]))
        if t == 'fore':
            wr = band(c.v, .08, .30, .02)
            c.put(wr, CRIMSON * .8, 0, .3); c.put(wr * (wrapf < .5), np.array([.05, .04, .04]))
            plate = smooth(.2, .5, np.cos(adiff(ang, -PI / 2))) * band(c.v, .33, .86, .02)
            metal(c, np.array([.44, .45, .46]), sm=.45, mask=plate, scratches=1.)
            c.put(plate * smooth(.55, .75, fbm(c.M * 20, 4, 6)) * .7, RUST * .7, .2, .25)
            studs_uv(c, .02, .3, .004, plate * (band(c.v, .36, .4, 0) + band(c.v, .8, .84, 0)), h=.0012)
        if t == 'shin':
            plate = smooth(.2, .5, np.cos(adiff(ang, -PI / 2))) * band(c.v, .05, .68, .02)
            metal(c, np.array([.42, .43, .44]), sm=.45, mask=plate, scratches=1.)
            c.put(plate * smooth(.55, .75, fbm(c.M * 20, 4, 7)) * .7, RUST * .7, .2, .25)
            c.put(smooth(.72, .75, c.v), np.array([.06, .05, .045]), 0, .35)
            c.put(band(c.v, .76, .82) * (np.sin(ang * 3 + c.v * 60) > 0), CRIMSON * .75, 0, .3)
        grime(c, .4)
    elif t.startswith('dboot'):
        leather(c, np.array([.07, .055, .045]), sm=.35)
        if t == 'dboot_sole': c.fill(np.array([.05, .05, .05]), 0, .2)
        c.put(smooth(.5, .8, fbm(c.M * 40, 3, 5)) * .5, np.array([.4, .38, .36]))
        grime(c, .5)
    elif t == 'hood':
        n = c.noise(25, 6, 4)
        cloth(c, np.array([.15, .14, .13]) * (.85 + .3 * n[..., None]), sm=.2)
        c.put(smooth(.5, .8, fbm(c.M * 45, 3, 18)) * .4, np.array([.42, .41, .40]))
        ang = np.arctan2(c.z + .006, c.x); fr = adiff(ang, PI / 2)
        face = band(c.y, 1.565, 1.79, .01) * smooth(-1.05, -.92, fr) * smooth(1.05, .92, fr) * (c.z > 0)
        c.put(face, np.array([.012, .011, .012]), 0, .2)  # dark void inside the hood
        mask = smooth(.06, .0, fr) * smooth(.96, .9, np.sqrt(((fr + .42) / .62) ** 2 + ((c.y - 1.672) / .098) ** 2)) * (c.z > 0)
        pn = c.noise(30, 3, 3)
        c.put(mask, np.array([.93, .91, .87]) * (.92 + .1 * pn[..., None]), 0, .75)
        eye = gauss(fr + .37, .12) * gauss(c.y - 1.675, .014) * mask
        c.put(smooth(.4, .7, eye), np.array([.01, .01, .01]), 0, .3)
        d1, d2 = cellular(c.M * np.array([40, 40, 40]), 21)
        crack = smooth(.035, .0, d2 - d1) * mask * smooth(.35, .55, fbm(c.M * 15, 2, 22))
        c.put(crack, VOLT, 0, .5, emis=VOLT, h=-.0006)
        c.put(smooth(.3, .6, eye) * 0 + gauss(fr + .37, .05) * gauss(c.y - 1.675, .006) * mask, VOLT, 0, .5, emis=VOLT)
        # glowing left eye in the dark side of the hood
        leye = gauss(fr - .37, .06) * gauss(c.y - 1.675, .006) * face
        c.put(smooth(.2, .6, leye), VOLT, 0, .5, emis=VOLT)
        c.put(face * stripe_mask(c.y, 1.60, .004) * smooth(.0, .3, fr), np.array([.08, .07, .07]))
    elif t == 'brim':
        cloth(c, np.array([.13, .12, .11]), sm=.2)
        c.put(stripe_mask(c.v, .5, 1.) * 0 + smooth(.4, .6, np.cos(c.u * 2 * PI)) * .3, np.array([.08, .07, .06]))
    elif t == 'badge':
        c.fill(VOLT, 0, .5)
