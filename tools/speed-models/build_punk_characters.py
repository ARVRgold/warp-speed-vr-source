#!/usr/bin/env python3
"""Wave 2B: six original SPEED / punk-rock appearance kits (sourceIndex 24-29).

Every kit is sculpted here from closed procedural surfaces (punk_kitlib) and written in the
exact PlayableR23 appearance format: <id>.json + <id>.meshbin (14 rigid parts, float32) +
1024px body baseColor/normal/metallic/occlusion/emission + glove baseColor/normal/metallic/
occlusion, each with a Unity .meta. Part pivots, limb span conventions, neck base, wrist
calibration and eye height match the shipped kits so VR arm IK, joint bands, ragdoll and the
preview podium work unchanged.

Usage:  python3 tools/speed-models/build_punk_characters.py [--only volt_mohawk,...] [--preview]
"""
import argparse, hashlib, json, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from punk_kitlib import *  # noqa
import punk_kitlib as K

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
APPEAR = os.path.join(ROOT, 'Assets', 'StreamingAssets', 'PlayableR23', 'Appearance')
RESPONSES = os.path.join(ROOT, 'Assets', 'Ashfall', 'Integration', 'Playable', 'Appearance', 'Resources', 'R23AppearanceMaterialResponses.json')

VOLT = hexrgb('#C8FF00'); CRIMSON = hexrgb('#FF1E56'); VIOLET = hexrgb('#8A3FFC')
PI = np.pi

# =================================================================== shared anatomy
TORSO = dict(ys=[.86, .93, 1.02, 1.12, 1.22, 1.32, 1.40, 1.46, 1.50],
             W=[.165, .168, .152, .160, .182, .198, .200, .186, .142],
             F=[.105, .108, .104, .118, .135, .135, .118, .098, .075],
             B=[.112, .115, .110, .115, .124, .128, .122, .108, .085], e=2.6)
HEAD = dict(ys=[1.445, 1.53, 1.57, 1.61, 1.66, 1.72, 1.78, 1.83],
            W=[.056, .058, .086, .114, .124, .125, .116, .088],
            F=[.056, .060, .100, .128, .134, .130, .114, .080],
            B=[.056, .058, .090, .128, .140, .142, .128, .092],
            cz=[-.015, -.015, -.012, -.008, -.006, -.006, -.008, -.010], e=2.15, top=.04)


def prof_from(d, y0, y1, scaleW=1., scaleF=1., scaleB=1.):
    t = (np.asarray(d['ys']) - y0) / (y1 - y0)
    return dict(A=interp(t, np.asarray(d['W']) * scaleW), Bp=interp(t, np.asarray(d['F']) * scaleF),
                Bn=interp(t, np.asarray(d['B']) * scaleB), ex=const(d.get('e', 2.)))


def torso(d=TORSO, nu=56, nv=36, mod=None, tag='torso', top=.05, part='Jacket'):
    y0, y1 = d['ys'][0], d['ys'][-1]
    return loft_y(y0, y1, prof_from(d, y0, y1), cz=-.005, cap=(.015, top), capfrac=(.05, .16), nu=nu, nv=nv,
                  mod=mod, tag=tag, part=part)


def torso_surface(d=TORSO):
    """(theta, y) -> point on the base torso, for placing armour on it."""
    y0, y1 = d['ys'][0], d['ys'][-1]
    s = torso(d)
    def f(theta, y, off=0.):
        t = (np.asarray(y, float) - y0) / (y1 - y0)
        cx, sz = superellipse(np.asarray(theta, float), d.get('e', 2.))
        W = np.interp(t, (np.asarray(d['ys']) - y0) / (y1 - y0), d['W']); F = np.interp(t, (np.asarray(d['ys']) - y0) / (y1 - y0), d['F'])
        B = np.interp(t, (np.asarray(d['ys']) - y0) / (y1 - y0), d['B'])
        X = W * cx; Z = np.where(sz >= 0, F, B) * sz
        r = np.sqrt(X * X + Z * Z) + 1e-9
        return np.stack([X + off * X / r, np.asarray(y, float) + 0 * X, Z + off * Z / r - .005], -1)
    return f


def head(d=HEAD, nu=52, nv=40, mod=None, tag='helmet'):
    y0, y1 = d['ys'][0], d['ys'][-1]
    t = (np.asarray(d['ys']) - y0) / (y1 - y0)
    p = prof_from(d, y0, y1)
    return loft_y(y0, y1, p, cz=interp(t, d['cz']), cap=(.0, d['top']), capfrac=(.04, .2), nu=nu, nv=nv, mod=mod,
                  tag=tag, part='AvatarHead')


def head_point(theta, y, d=HEAD, off=0.):
    """surface point on the base head at angle theta (0=+x, pi/2=front) and height y."""
    y0, y1 = d['ys'][0], d['ys'][-1]
    ys = np.asarray(d['ys'])
    W = np.interp(y, ys, d['W']); F = np.interp(y, ys, d['F']); B = np.interp(y, ys, d['B']); cz = np.interp(y, ys, d['cz'])
    cx, sz = superellipse(np.asarray(theta, float), d['e'])
    X = W * cx; Z = np.where(sz >= 0, F, B) * sz; r = np.sqrt(X * X + Z * Z) + 1e-9
    return np.stack([X + off * X / r, np.full(np.shape(X), float(y)) if np.ndim(y) == 0 else y, Z + off * Z / r + cz], -1)


CROWN = dict(cy=1.69, ry=.18, cz=-.008, front=.136, back=.143)


def crown_point(beta, off=0.):
    """sagittal crown ellipse: beta=0 top of head, +beta toward the face, -beta toward the nape."""
    beta = np.asarray(beta, float)
    rz = np.where(beta >= 0, CROWN['front'], CROWN['back'])
    p = np.stack([np.zeros_like(beta), CROWN['cy'] + CROWN['ry'] * np.cos(beta), CROWN['cz'] + rz * np.sin(beta)], -1)
    n = np.stack([np.zeros_like(beta), np.cos(beta) / CROWN['ry'], np.sin(beta) / rz], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return p + n * off, n


def pelvis(nu=56, nv=18, tag='pelvis', W=None, F=None, B=None):
    ys = [.76, .80, .86, .93, .975]
    d = dict(ys=ys, W=W or [.06, .13, .165, .172, .170], F=F or [.07, .10, .108, .112, .110],
             B=B or [.08, .115, .120, .120, .116], e=2.4)
    return loft_y(ys[0], ys[-1], prof_from(d, ys[0], ys[-1]), cz=-.004, cap=(.02, .01), capfrac=(.12, .06), nu=nu, nv=nv,
                  tag=tag, part='Belt')


def limb(part, y0, y1, A, front, back, nu=32, nv=28, cap=(.08, .08), mod=None, tag=None, ex=2.):
    t = np.linspace(0, 1, len(A))
    side = -1 if part[0] == 'L' else 1
    return loft_y(y0, y1, dict(A=interp(t, A), Bp=interp(t, back), Bn=interp(t, front), ex=const(ex)),
                  cap=cap, capfrac=(.1, .1), nu=nu, nv=nv, mod=mod, tag=tag or part[1:].lower(), part=part,
                  theta0=0., side=side)


def base_limbs(sides='LR', **over):
    out = []
    for s in sides:
        o = over.get
        out.append(limb(s + 'UpperArm', -.58, .55, o('ua_A', [.62, .60, .55, .50]), o('ua_F', [.62, .60, .55, .50]),
                        o('ua_B', [.62, .60, .55, .50]), mod=o('ua_mod'), tag='upper'))
        out.append(limb(s + 'Forearm', -.52, .48, o('fa_A', [.60, .61, .54, .45]), o('fa_F', [.60, .61, .54, .45]),
                        o('fa_B', [.60, .61, .54, .45]), mod=o('fa_mod'), tag='fore'))
        out.append(limb(s + 'Thigh', -.54, .53, o('th_A', [.58, .58, .52, .45]), o('th_F', [.58, .58, .52, .45]),
                        o('th_B', [.60, .60, .52, .45]), mod=o('th_mod'), tag='thigh'))
        out.append(limb(s + 'Shin', -.52, .49, o('sh_A', [.50, .55, .47, .37]), o('sh_F', [.50, .53, .45, .38]),
                        o('sh_B', [.52, .66, .50, .38]), mod=o('sh_mod'), tag='shin'))
    return out


def boot(side, nu=40, toe_up=.0, shaft_top=.165, tag='boot', width=1.0, chunky=1.0):
    part = ('L' if side < 0 else 'R') + 'Boot'
    o = np.array([side * .13, .08, .03])
    out = []
    shaft = loft_y(o[1] + .0, o[1] + shaft_top, dict(A=const(.056 * width), Bp=const(.062), Bn=const(.064), ex=const(2.4)),
                   cx=o[0], cz=o[2] - .025, cap=(.01, .012), capfrac=(.08, .1), nu=nu, nv=14, tag=tag + '_shaft', part=part, side=side)
    out.append(shaft)
    zs = np.array([-.112, -.07, .0, .07, .14, .172]); t = (zs - zs[0]) / (zs[-1] - zs[0])
    top = np.array([.062, .075, .066, .046, .032, .022]) * chunky; bot = -.052
    cy = (top + bot) / 2; hh = (top - bot) / 2
    def center(tt):
        tt = np.asarray(tt, float); z = zs[0] + (zs[-1] - zs[0]) * tt
        return np.stack([np.full_like(z, o[0]), o[1] + np.interp(tt, t, cy), o[2] + z], -1)
    foot = Sweep(center, axis_frame([0, 0, 1], [1, 0, 0]), interp(t, np.array([.052, .058, .060, .062, .056, .042]) * width),
                 interp(t, hh), ex=const(3.0), cap=(.012, .02), capfrac=(.08, .12), nu=nu, nv=22, tag=tag + '_foot', part=part, side=side)
    out.append(foot)
    def sc(tt):
        tt = np.asarray(tt, float); z = -.118 + (.18 + .118) * tt
        return np.stack([np.full_like(z, o[0]), np.full_like(z, o[1] - .059), o[2] + z], -1)
    sole = Sweep(sc, axis_frame([0, 0, 1], [1, 0, 0]), interp([0, .3, .7, 1], np.array([.058, .064, .068, .056]) * width),
                 const(.012 * chunky), ex=const(5.), cap=(.006, .012), capfrac=(.06, .1), nu=nu, nv=16, tag=tag + '_sole', part=part, side=side)
    out.append(sole)
    return out


# =================================================================== paint helpers
def leather(c, col, grain=1.0, sm=.42, seed=0):
    n = c.noise(220, seed, 2)
    c.put(np.ones_like(c.u), col * (.85 + .3 * n[..., None]), 0., sm + .1 * (n - .5))
    c.height += (n - .5) * .00025 * grain


def cloth(c, col, sm=.18, weave=None, seed=3):
    n = c.noise(60, seed, 3); f = c.noise(140, seed + 1, 2)
    c.put(np.ones_like(c.u), col * (.8 + .35 * n[..., None]) * (.94 + .12 * f[..., None]), 0., sm)
    c.height += (f - .5) * .00015


def metal(c, col, sm=.6, mask=None, scratches=.5, seed=7):
    m = np.ones_like(c.u) if mask is None else mask
    n = c.noise(40, seed, 3)
    sc = scratch(c, seed) * scratches
    c.put(m, np.clip(col * (.85 + .25 * n[..., None]) + sc[..., None] * .25, 0, 1), 1., np.clip(sm + .15 * (n - .5) - .2 * sc, 0, 1))


def scratch(c, seed=0, freq=55, width=.035):
    p = c.M * np.array([freq * .25, freq, freq * .25]) + seed
    a = vnoise(p * np.array([1, 1, 1]), seed)
    b = vnoise(c.M * np.array([freq, freq * .2, freq]) + 3, seed + 1)
    s = np.maximum(1 - np.abs(a - .5) / width, 0) * smooth(.55, .7, b)
    t = np.maximum(1 - np.abs(b - .5) / width, 0) * smooth(.6, .75, a)
    return np.clip(s + t, 0, 1)


def studs_uv(c, sx, sy, r, mask, h=.004, col=(.75, .75, .78), sm=.7, pyramid=False, offset=(0, 0)):
    """stud grid in metric surface coords (uu around, vv along)."""
    w, hh = c.s.metric_dims
    nx = max(1, round(w / sx)); sx = w / nx
    gu = (c.uu + offset[0]) / sx; gv = (c.vv + offset[1]) / sy
    fu = gu - np.round(gu); fv = gv - np.round(gv)
    if pyramid:
        d = np.maximum(np.abs(fu) * sx, np.abs(fv) * sy)
    else:
        d = np.sqrt((fu * sx) ** 2 + (fv * sy) ** 2)
    k = np.clip(1 - d / r, 0, 1) * mask
    on = smooth(0., .15, k)
    c.put(on, np.asarray(col) * (.7 + .4 * k[..., None]), 1., sm)
    c.height += (k if pyramid else np.sqrt(k)) * h * mask
    return on


def stripe_mask(x, center, width, soft=.002):
    return 1 - smooth(width / 2 - soft, width / 2 + soft, np.abs(x - center))


def stitches(c, line_dist, period=.008, w=.0012):
    """dashed stitch line where line_dist ~ 0 (metres)."""
    on = (1 - smooth(w * .5, w, np.abs(line_dist))) * (np.sin(c.vv / period * 2 * PI + c.uu / period * 2 * PI) > 0)
    c.put(on, (.55, .55, .5), 0., .3); c.height -= on * .0004
    return on


def grime(c, amount=.25, seed=11):
    n = c.noise(14, seed, 4)
    g = smooth(.45, .8, n) * amount
    c.albedo *= (1 - g[..., None] * .6)
    c.smooth *= (1 - g * .4)


def bolt_shape(px, py, s=1.0):
    """lightning-bolt polygon mask in a local 2D frame (units ~ s)."""
    pts = np.array([[-.15, 1.0], [.35, 1.0], [.05, .15], [.45, .15], [-.25, -1.0], [-.02, -.12], [-.40, -.12]]) * s
    return poly_mask(px, py, pts)


def poly_mask(px, py, pts):
    inside = np.zeros(px.shape, bool)
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
        cond = ((y1 > py) != (y2 > py)) & (px < (x2 - x1) * (py - y1) / (y2 - y1 + 1e-12) + x1)
        inside ^= cond
    return inside.astype(float)


def ring_mask(px, py, r0, r1):
    d = np.sqrt(px * px + py * py); return (d >= r0) & (d <= r1)


def theta_of(c):
    """around-angle on torso-like parts: 0 = front (+z), +pi/2 = avatar right (+x)."""
    return np.arctan2(c.x, c.z + .005)


def checker(a, b, size):
    return ((np.floor(a / size) + np.floor(b / size)) % 2).astype(float)


def hazard(a, b, period=.04):
    return (((a + b) / period) % 1.0 < .5).astype(float)


# =================================================================== glove recolor
def glove_maps(primary, secondary, accent, outdir, kit, accent_metal=0., src='cinder_scout'):
    base = np.asarray(Image.open(os.path.join(APPEAR, f'{src}-glove-baseColor.png')).convert('RGB')).astype(float) / 255
    mx = base.max(-1); mn = base.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-3)
    lum = base @ np.array([.3, .59, .11])
    acc = smooth(.35, .55, sat)
    # luminance bands: dark palm/back -> primary, light armour -> secondary
    lt = smooth(.22, .34, lum)
    shade = (lum / np.maximum(1e-3, np.where(lt > .5, .40, .14)))[..., None]
    col = (np.asarray(primary) * (1 - lt[..., None]) + np.asarray(secondary) * lt[..., None]) * np.clip(shade, .5, 1.5)
    col = col * (1 - acc[..., None]) + np.asarray(accent) * acc[..., None]
    save_png(np.clip(col, 0, 1), os.path.join(outdir, f'{kit}-glove-baseColor.png'))
    for ch in ('normal', 'occlusion'):
        Image.open(os.path.join(APPEAR, f'{src}-glove-{ch}.png')).convert('RGBA').save(os.path.join(outdir, f'{kit}-glove-{ch}.png'), optimize=True)
    met = np.asarray(Image.open(os.path.join(APPEAR, f'{src}-glove-metallic.png')).convert('RGBA')).astype(float) / 255
    met[..., 0] = np.clip(met[..., 0] * (1 - acc) + accent_metal * acc, 0, 1)
    met[..., 3] = np.clip(met[..., 3] * (1 - acc) + .55 * acc, 0, 1)
    Image.fromarray((met * 255 + .5).astype(np.uint8), 'RGBA').save(os.path.join(outdir, f'{kit}-glove-metallic.png'), optimize=True)


# =================================================================== 1. VOLT MOHAWK
def volt_mohawk():
    S = []
    S.append(torso(tag='vest'))
    tp = torso_surface()
    # vest lapels: two thick leather strips from collar to waist on the front
    for sd in (-1, 1):
        pts = [tp(PI / 2 + sd * .55, 1.47, .006)[()], tp(PI / 2 + sd * .30, 1.30, .008)[()], tp(PI / 2 + sd * .16, 1.10, .008)[()], tp(PI / 2 + sd * .14, .98, .006)[()]]
        S.append(tube(polyline(pts), A=.022, Bp=.006, ref=lambda t: np.array([0, 0, 1.]), ex=4., nu=12, nv=20, tag='lapel', part='Jacket', side=sd))
    # studded collar ring with spikes
    col = arc((0, 1.495, -.008), .152, .118, -PI, PI)
    S.append(tube(col, A=.016, Bp=.011, ring=True, ex=3., nu=12, nv=48, tag='collar', part='Jacket'))
    for k in range(14):
        a = -PI + (k + .5) * 2 * PI / 14
        b = np.array([np.sin(a) * .158, 1.495, np.cos(a) * .124 - .008]); outv = b - np.array([0, 1.495, -.008]); outv /= np.linalg.norm(outv)
        S.append(cone(b - outv * .004, b + outv * .032 + np.array([0, .006, 0]), .0085, 0., nu=10, nv=6, tag='spike', part='Jacket'))
    # shoulder spike studs (three per shoulder)
    for sd in (-1, 1):
        for k, (dx, dz) in enumerate(((.0, .03), (.0, -.03), (.035, .0))):
            th = np.arctan2(sd * (.17 - dx), dz) ; p = np.array([sd * (.165 - dx), 1.475, dz - .005])
            n = np.array([sd * .55, .83, dz * 3]); n /= np.linalg.norm(n)
            S.append(cone(p - n * .006, p + n * .03, .011, 0., nu=10, nv=6, tag='spike', part='Jacket'))
    # crimson back patch is painted; volt chain + studded belt
    S.append(pelvis(tag='jeans'))
    S.append(tube(arc((0, .935, -.004), .179, .121, -PI, PI), A=.012, Bp=.024, ring=True, ex=4., nu=10, nv=64, tag='belt', part='Belt',
                  ref=(0, 1, 0)))
    S.append(loft_y(.912, .958, dict(A=const(.030), Bp=const(.008), Bn=const(.008), ex=const(5.)), cz=.124, cap=(.002, .002),
                    capfrac=(.1, .1), nu=16, nv=6, tag='buckle', part='Belt'))
    # hanging chain loop on the left hip (side -1)
    chain = lambda t: np.stack([-.172 + 0 * t, .90 - .085 * np.sin(np.asarray(t) * PI), .06 - .16 * np.asarray(t)], -1)
    for k in range(9):
        t0 = (k + .5) / 9; c0 = chain(t0); c1 = chain(min(1, t0 + .02)); tng = (c1 - c0) / np.linalg.norm(c1 - c0)
        e1 = np.cross(tng, [1, 0, 0]) if k % 2 else np.array([1., 0, 0])
        e1 = e1 / np.linalg.norm(e1)
        e2 = np.cross(tng, e1)
        link = lambda t, c0=c0, tng=tng, e2=e2: c0 + np.cos(np.asarray(t)[..., None] * 2 * PI) * tng * .011 + np.sin(np.asarray(t)[..., None] * 2 * PI) * e2 * .0065
        S.append(tube(link, A=.0024, ring=True, nu=8, nv=16, tag='chain', part='Belt', ref=e1))
    # limbs with forearm aero fins
    def fa_mod(th, t):
        return .05 * smooth(.82, .9, t) * (1 - smooth(.95, 1, t))  # studded cuff lip
    S += base_limbs(fa_mod=fa_mod, sh_B=[.52, .64, .52, .42], sh_A=[.5, .55, .5, .42], sh_F=[.5, .53, .5, .42])
    for pre in 'LR':
        sd = -1 if pre == 'L' else 1
        S.append(cone((0, -.18, -.50), (0, .38, -1.18), .30, .0, flat=.16, e1=(0, 1, 0), nu=12, nv=10, tag='fin', part=pre + 'Forearm'))
        S.append(cone((0, -.05, -.48), (0, .30, -.92), .2, .0, flat=.16, e1=(0, 1, 0), nu=12, nv=10, tag='fin', part=pre + 'Forearm',
                      theta0=0.))
        for sx in (-1, 1):
            S.append(cone((sx * .5, -.02, -.25), (sx * .98, .40, -.38), .16, .0, flat=.18, e1=(0, 1, 0), nu=10, nv=8, tag='fin', part=pre + 'Forearm'))
    for sd in (-1, 1):
        S += boot(sd, chunky=1.12, width=1.06, shaft_top=.17, tag='boot')
        # steel toe cap
        o = np.array([sd * .13, .08, .03])
        S.append(ellipsoid(o + (0, -.02, .125), .060, .034, .055, nu=20, nv=10, tag='toecap', part=('L' if sd < 0 else 'R') + 'Boot'))
    # --- head: scarred matte helmet, visor slit, jagged neon crest
    S.append(head(tag='helmet'))
    vis = lambda t: head_point(PI / 2 + (np.asarray(t, float) - .5) * 1.9, 1.672, off=.002)
    S.append(tube(vis, A=.008, Bp=.017, ref=(0, 1, 0), ex=4., nu=12, nv=40, tag='visor', part='AvatarHead'))
    heights = [.055, .095, .075, .125, .09, .14, .10, .12, .075, .09, .05]
    betas = np.linspace(.95, -1.55, len(heights))
    for k, (b, hgt) in enumerate(zip(betas, heights)):
        p, n = crown_point(b, off=-.006)
        back = np.array([0, -.25 * n[2] if n[1] > 0 else 0, -1.]) * .0
        tip = p + n * hgt + np.array([0, .0, -.035]) * (hgt / .1)
        tng = crown_point(b - .02)[0] - p; tng /= np.linalg.norm(tng)
        S.append(cone(p, tip, .030, .0, flat=.2, e1=tng, nu=12, nv=10, tag='crest', part='AvatarHead', data=dict(k=k)))
    crest = lambda t: crown_point(.98 - 2.55 * np.asarray(t), off=.004)[0]
    S.append(tube(crest, A=.012, Bp=.010, ref=(1, 0, 0), ex=3., nu=10, nv=40, tag='crestbase', part='AvatarHead'))
    for sd in (-1, 1):  # ear studs
        p = head_point(PI / 2 - sd * PI / 2, 1.665, off=0.)
        S.append(loft_y(1.655, 1.675, dict(A=const(.012), Bp=const(.012), ex=const(2.)), cx=float(p[0]) + sd * .002, cz=float(p[2]) + .0,
                        cap=(.002, .002), capfrac=(.2, .2), nu=12, nv=6, tag='earstud', part='AvatarHead'))
    return S


def paint_volt_mohawk(c):
    t = c.tag
    if t in ('vest', 'lapel'):
        leather(c, np.array([.045, .045, .05]), sm=.5)
        th = theta_of(c)
        if t == 'vest':
            # undershirt visible down the open vest front
            opening = (1 - smooth(.10, .13, np.abs(th) - np.clip((c.y - .95) * .55, 0, .25))) * (c.z > 0) * (c.y > .9)
            cloth(c, np.array([.11, .10, .11]))  # base cloth then leather over
            leather_mask = 1 - opening
            n = c.noise(220, 0, 2)
            c.put(leather_mask, np.array([.045, .045, .05]) * (.85 + .3 * n[..., None]), 0., .5)
            # torn shirt slits with crimson under-layer
            c.put(opening, np.array([.05, .045, .05]), 0., .2)
            tear = smooth(.70, .76, fbm(c.M * np.array([35, 10, 35]), 3, 5)) * opening
            c.put(tear, CRIMSON * .55, 0., .3, h=-.0012)
            c.put(opening * stripe_mask(c.y, 1.30, .05) * (np.abs(c.x) < .05), VOLT * .85, 0, .4, emis=VOLT * .3)
            c.put(opening * stripe_mask(c.y, 1.30, .03) * (np.abs(c.x) < .045), np.array([.05, .045, .05]))
            # back patch: crimson disc with black jagged bolt
            bx, by = c.x / .11, (c.y - 1.24) / .11
            back = c.z < -.02
            disc = (np.sqrt(bx ** 2 + by ** 2) < 1.0) * back
            c.put(disc, CRIMSON * .9, 0., .25, h=.0009)
            c.put(disc * bolt_shape(bx, by, .85), np.array([.03, .03, .03]), 0., .4)
            rim = np.abs(np.sqrt(bx ** 2 + by ** 2) - 1.0) < .035
            stitches(c, np.where(back, (np.sqrt(bx ** 2 + by ** 2) - 1.0) * .11, 1.))
            # small chest patches (front left = avatar left = -x)
            px, py = (c.x + .095) / .035, (c.y - 1.33) / .035
            sq = (np.abs(px) < 1) * (np.abs(py) < 1) * (c.z > .05)
            c.put(sq, CRIMSON * .85, 0., .25, h=.0007)
            c.put(sq * (np.abs(px - py * .4) < .25), np.array([.9, .9, .85]), 0., .3)
            # pyramid studs across the shoulders yoke
            yoke = band(c.y, 1.425, 1.475, .003) * (np.abs(th) > .7) * (np.abs(th) < 2.4)
            studs_uv(c, .032, .025, .008, yoke, h=.003, pyramid=True)
            # side lacing + volt piping on hem
            c.put(stripe_mask(c.y, .885, .006) * 1., VOLT * .8, 0., .4, emis=VOLT * .35)
        grime(c, .3)
        c.height += scratch(c, 4) * -.0002
    elif t == 'collar':
        leather(c, np.array([.05, .05, .055]), sm=.55)
        studs_uv(c, .022, .1, .005, np.ones_like(c.u), h=.002)
    elif t == 'spike':
        metal(c, np.array([.80, .80, .84]), sm=.78, scratches=.2)
        c.put(smooth(.75, .95, c.v), VOLT, .0, .6, emis=VOLT * .5)
    elif t == 'jeans':
        cloth(c, np.array([.07, .075, .09]), weave=1400)
        grime(c, .3)
    elif t == 'belt':
        leather(c, np.array([.06, .05, .045]), sm=.5)
        studs_uv(c, .026, .05, .009, np.ones_like(c.u), h=.003, pyramid=True)
    elif t == 'buckle':
        metal(c, np.array([.85, .86, .9]), sm=.8)
        c.put(stripe_mask(c.x, 0, .03) * stripe_mask(c.y, .935, .022), VOLT, 0, .6, emis=VOLT * .6)
    elif t == 'chain':
        metal(c, np.array([.78, .78, .8]), sm=.8, scratches=.1)
    elif t == 'upper':
        cloth(c, np.array([.10, .10, .115]))
        band_ = band(c.v, .58, .74)
        c.put(band_, CRIMSON * .8, 0, .3, h=.0005)
        c.put(band_ * stripe_mask(c.v, .66, .02), np.array([.03, .03, .03]))
        c.put(stripe_mask(c.v, .18, .015), VOLT * .8, 0, .4, emis=VOLT * .3)
    elif t == 'fore':
        leather(c, np.array([.05, .05, .055]), sm=.55)
        stripe = stripe_mask(c.v, .45, .03) + stripe_mask(c.v, .55, .015)
        c.put(np.clip(stripe, 0, 1), VOLT * .9, 0, .5, emis=VOLT * .45)
        cuff = band(c.v, .80, .95)
        studs_uv(c, .016, .03, .004, cuff, h=.002, offset=(0, .005))
    elif t == 'fin':
        metal(c, np.array([.10, .10, .11]), sm=.65, scratches=.3)
        edge = smooth(.55, .9, c.v)
        c.put(edge, VOLT, 0., .6, emis=VOLT * .85)
    elif t == 'thigh':
        cloth(c, np.array([.07, .075, .09]), weave=1400)
        # ripped knee: front (-z) near the knee end (+y)
        rip = smooth(.62, .70, fbm(c.M * np.array([70, 25, 70]), 3, 9)) * (c.z < -.02) * band(c.v, .62, .95, .03)
        c.put(rip, np.array([.75, .52, .45]), 0., .25, h=-.001)
        c.put(rip * (np.sin(c.uu * 900) * np.sin(c.vv * 900) > .2), np.array([.03, .03, .03]), 0., .3)
        # volt side stripe on the outer seam
        ang = np.arctan2(c.z, c.x * c.side)
        c.put(stripe_mask(ang, 0., .16, .02), VOLT * .85, 0., .4, emis=VOLT * .25)
        grime(c, .35)
    elif t == 'shin':
        cloth(c, np.array([.07, .075, .09]), weave=1400)
        # upper boot shaft covers the lower half
        bootm = smooth(.48, .5, c.v)
        n = c.noise(220, 2, 2)
        c.put(bootm, np.array([.035, .035, .04]) * (.85 + .3 * n[..., None]), 0., .62)
        # laces criss-cross on the front
        front = c.z < 0
        lx = c.x / .03
        lace = (np.abs(np.abs(((c.y / .028) % 1.0) - .5) * 2 - (lx * .5 + .5)) < .14) * (np.abs(lx) < .9) * front * bootm
        c.put(lace, VOLT, 0., .5, emis=VOLT * .3, h=.0008)
        eyelets = studs_uv(c, .03, .028, .0028, bootm * front * (np.abs(np.abs(lx) - 1.0) < .25), h=.001)
        c.put(stripe_mask(c.v, .52, .012) * 1., np.array([.6, .6, .62]), 1., .6, h=.0006)
        grime(c, .3)
    elif t.startswith('boot'):
        leather(c, np.array([.035, .035, .04]), sm=.62)
        if t == 'boot_sole':
            c.fill(np.array([.06, .06, .06]), 0., .2)
            c.height += (np.sin(c.uu * 400) > .3) * .0008
            c.put(stripe_mask(c.vv, .012, .004) * 0 + band(c.u, .23, .27) + band(c.u, .73, .77), VOLT * .7, 0, .4, emis=VOLT * .2)
        grime(c, .25)
    elif t == 'toecap':
        metal(c, np.array([.7, .7, .74]), sm=.7, scratches=.8)
    elif t == 'helmet':
        n = c.noise(25, 1, 4)
        c.fill(np.array([.035, .036, .04]) * (.85 + .3 * n[..., None]), 0., .28)
        # scars: bright gouges
        sc = scratch(c, 21, 40, .03)
        c.put(sc, np.array([.32, .32, .34]), .6, .5, h=-.0006 * sc)
        gash = np.abs(fbm(c.M * np.array([10, 30, 10]), 2, 33) - .5) < .012
        c.put(gash * (c.x > .02) * (c.y > 1.62), np.array([.45, .45, .47]), .6, .55, h=-.001)
        # neck seal
        c.put(smooth(1.56, 1.55, c.y), np.array([.10, .10, .11]), 0., .2)
        c.put(stripe_mask(c.y, 1.585, .006) * 1., VOLT * .8, 0., .4, emis=VOLT * .3)
    elif t == 'visor':
        c.fill(np.array([.02, .02, .025]), 0., .9)
        r = np.stack([c.x, np.zeros_like(c.x), c.z + .006], -1); r /= np.linalg.norm(r, axis=-1, keepdims=True)
        facing = smooth(.55, .8, (c.N * r).sum(-1))
        slit = stripe_mask(c.y, 1.672, .009, .0015) * facing * band(c.v, .06, .94, .02)
        c.put(slit, VOLT, 0., .9, emis=VOLT)
    elif t == 'crest':
        k = c.data.get('k', 0)
        n = c.noise(60, k, 3)
        c.fill(VOLT * (.75 + .3 * n[..., None]), 0., .55)
        c.emis[:] = VOLT * (.25 + .6 * smooth(.35, .95, c.v))[..., None]
        c.height += (np.sin(c.v * 60) * .5 + .5) * .0003
    elif t == 'crestbase':
        c.fill(VOLT * .6, 0., .45); c.emis[:] = VOLT * .2
    elif t == 'earstud':
        metal(c, np.array([.85, .85, .9]), sm=.85, scratches=0)


SKINS = {}


def all_skins():
    if SKINS: return SKINS
    import punk_designs_b as D
    SKINS.update({
        'volt_mohawk': dict(label='Volt Mohawk', sourceIndex=24, build=volt_mohawk, paint=paint_volt_mohawk, energy=2.6,
                            glove=((.035, .035, .04), (.12, .12, .13), VOLT)),
        'crimson_reaper': dict(label='Crimson Reaper', sourceIndex=25, build=D.crimson_reaper, paint=D.paint_crimson_reaper,
                               energy=2.8, glove=((.07, .065, .07), D.BONE * .85, CRIMSON)),
        'turbo_ghost': dict(label='Turbo Ghost', sourceIndex=26, build=D.turbo_ghost, paint=D.paint_turbo_ghost, energy=2.6,
                            glove=(D.VOID, D.GHOSTW * .9, VIOLET)),
        'riot_spark': dict(label='Riot Spark', sourceIndex=27, build=D.riot_spark, paint=D.paint_riot_spark, energy=2.4,
                           glove=((.07, .065, .07), (.85, .85, .8), D.HAZY)),
        'nitro_fang': dict(label='Nitro Fang', sourceIndex=28, build=D.nitro_fang, paint=D.paint_nitro_fang, energy=2.8,
                           glove=((.10, .105, .09), D.RUST * .9, CRIMSON)),
        'ash_drifter': dict(label='Ash Drifter', sourceIndex=29, build=D.ash_drifter, paint=D.paint_ash_drifter, energy=2.6,
                            glove=((.15, .14, .13), (.40, .40, .41), CRIMSON)),
    })
    return SKINS


# =================================================================== output
UNITY_META = "fileFormatVersion: 2\nguid: {guid}\nDefaultImporter:\n  externalObjects: {{}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"


def write_meta(path):
    meta = path + '.meta'
    if os.path.exists(meta): return
    guid = hashlib.md5(('speed-wave2b:' + os.path.basename(path)).encode()).hexdigest()
    open(meta, 'w').write(UNITY_META.format(guid=guid))


def manifest(kit, spec):
    m = lambda f: f'{kit}-{f}.png'
    return {
        "version": 1, "id": kit, "label": spec['label'], "sourceIndex": spec['sourceIndex'],
        "eyeToShoulder": 0.18, "bodyRear": 0.06, "gloveMaterialIndex": 1,
        "leftWrist": [0.001026332217453563, 0.022985152075430573, -0.05350169563455417],
        "rightWrist": [-0.001026332217453563, 0.022985152075430573, -0.05350169563455417],
        "stabilizePreviewLegs": True, "chestplateFollowsJacket": True,
        "materials": [
            {"color": [1, 1, 1, 1], "metallic": 1, "roughness": 1, "doubleSided": False,
             "baseColor": m('body-baseColor'), "normal": m('body-normal'), "metallicMap": m('body-metallic'),
             "occlusion": m('body-occlusion'), "emission": m('body-emission'), "emissionColor": [1, 1, 1],
             "emissionEnergy": spec['energy'], "normalScale": 1.0, "occlusionStrength": 1},
            {"color": [1, 1, 1, 1], "metallic": 1, "roughness": 1, "doubleSided": False,
             "baseColor": m('glove-baseColor'), "normal": m('glove-normal'), "metallicMap": m('glove-metallic'),
             "occlusion": m('glove-occlusion'), "emission": "", "emissionColor": [0, 0, 0],
             "emissionEnergy": 1.0, "normalScale": 1.0, "occlusionStrength": 1}]}


def ensure_chestplate(S):
    if not any(s.part == 'ChestPlate' for s in S):
        # minimal sternum badge so the required ChestPlate part exists
        S.append(loft_y(1.30, 1.34, dict(A=const(.012), Bp=const(.004), Bn=const(.004), ex=const(3.)), cz=.142,
                        cap=(.003, .003), capfrac=(.15, .15), nu=10, nv=6, tag='badge', part='ChestPlate'))
    return S


def build(kit, spec, outdir=APPEAR):
    S = ensure_chestplate(spec['build']())
    rho = pack(S)
    parts = assemble(S)  # also fixes each surface's winding sign, which the bake's normals use
    base, nrm, met, occ, emi = bake(S, spec['paint'])
    write_meshbin(os.path.join(outdir, kit + '.meshbin'), parts)
    write_maps(outdir, kit, base, nrm, met, occ, emi)
    g = spec['glove']
    glove_maps(g[0], g[1], g[2], outdir, kit)
    json.dump(manifest(kit, spec), open(os.path.join(outdir, kit + '.json'), 'w'), indent=1)
    for f in [kit + '.json', kit + '.meshbin'] + [f'{kit}-body-{c}.png' for c in ('baseColor', 'normal', 'metallic', 'occlusion', 'emission')] + \
             [f'{kit}-glove-{c}.png' for c in ('baseColor', 'normal', 'metallic', 'occlusion')]:
        write_meta(os.path.join(outdir, f))
    nv = sum(len(p[1]) for p in parts); nt = sum(len(p[4]) // 3 for p in parts)
    print(f'{kit}: {len(S)} surfaces, {nv} verts, {nt} tris, texel density {rho:.0f}/m')
    return parts


def register_responses(kits):
    table = json.load(open(RESPONSES))
    entries = [e for e in table['entries'] if e['styleId'] not in kits]
    for kit in kits:
        spec = all_skins()[kit]; man = manifest(kit, spec)
        for mi, (floor, scale) in enumerate(((.8, .42), (.84, .35))):
            exp = dict(man['materials'][mi]); exp['specularFactor'] = 1
            entries.append({"styleId": kit, "sourceIndex": spec['sourceIndex'], "materialIndex": mi, "materialCount": 2,
                            "rawMapFactors": False, "publishedNonmetal": False, "roughnessFloor": floor,
                            "dielectricScale": scale, "expected": exp})
    table['entries'] = entries
    crlf = b'\r\n' in open(RESPONSES, 'rb').read()
    txt = json.dumps(table, indent=2) + '\n'
    open(RESPONSES, 'wb').write((txt.replace('\n', '\r\n') if crlf else txt).encode())


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='')
    ap.add_argument('--out', default=APPEAR)
    ap.add_argument('--no-register', action='store_true')
    a = ap.parse_args()
    skins = all_skins()
    kits = [k for k in skins if not a.only or k in a.only.split(',')]
    for k in kits: build(k, skins[k], a.out)
    if not a.no_register and a.out == APPEAR: register_responses(list(skins))
