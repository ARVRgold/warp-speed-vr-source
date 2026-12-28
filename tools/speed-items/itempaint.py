"""Shared paint vocabulary for Warp Speed items: palette, grime, wear, tape, chrome and stencil marks (no text).

Every function works on texel arrays from fine.bake (ctx.P mm (h,w,3), ctx.N, ctx.cvx convexity, ctx.ao).
Colours are linear (noise.srgb of sRGB hex). Heights are metres.
"""
import numpy as np
from fine.noise import fbm, ridged, value, warp, cells, smoothstep as ss, mix, srgb

PAL = dict(
    bone=srgb('#d8cfb6'), bone_dirty=srgb('#8f8266'), gauze_shadow=srgb('#b7ab8c'),
    blood=srgb('#420609'), blood_wet=srgb('#5a0a0f'), blood_edge=srgb('#2a0807'), blood_stain=srgb('#7a4a3a'),
    tape=srgb('#141416'), tape_hi=srgb('#2b2b30'), tape_dust=srgb('#4a4640'),
    chrome=srgb('#c9cdd3'), chrome_dark=srgb('#7d828a'), steel=srgb('#9aa0a8'), rust=srgb('#5a2c18'), rust_hi=srgb('#9a4a22'),
    pink=srgb('#ff2e93'), pink_dark=srgb('#a3165c'), volt=srgb('#bdff1a'), black=srgb('#0d0d0f'),
    brine=srgb('#7f9a74'), brine_dark=srgb('#34452f'), brine_silver=srgb('#b9c6b4'), glass_edge=srgb('#2a3a33'),
    eye_white=srgb('#e8e2cf'), iris=srgb('#3b6e7a'), pupil=srgb('#08090a'), vein=srgb('#9b1c1c'),
)

FAMILY = dict(  # gun-family tracer hues (R26TracerStyles.Warp*): ammo crates are painted in the colour you fire
    rifle=np.array([.74, 1., .10]), smg=np.array([1., .12, .64]), pistol=np.array([.62, .30, 1.]),
    shells=np.array([1., .46, .05]), sniper=np.array([.10, .92, 1.]))
FAMILY = {k: srgb(v) for k, v in FAMILY.items()}


# ------------------------------------------------------------------------------------------------ fields
def grime(P, scale=18.0, seed=0, octaves=5):
    """0..1 smudgy dirt field (1 = dirty)."""
    return ss(.45, .78, fbm(warp(P / scale, 1.2, 1.0, seed + 3), octaves, seed=seed))


def speckle(P, scale=1.2, density=.12, seed=0):
    return (value(P / scale, seed) > 1 - density).astype(np.float32)


def scratches(P, N, scale=6.0, seed=0, amount=.55):
    """Thin bright scratch lines (0..1)."""
    q = warp(P / scale, .6, 1.0, seed)
    r = ridged(q * np.array([1., 4.5, 1.], np.float32), 3, seed=seed + 9)
    return ss(1 - .08 * amount, 1.0, r)


def edge_wear(cvx, lo=.08, hi=.35):
    return ss(lo, hi, cvx)


# ------------------------------------------------------------------------------------------------ 2D shapes
def poly_cover(x, y, pts, aa=.35):
    """Coverage 0..1 of a polygon (pts (n,2) mm) at sample points x, y (mm); aa = edge softness mm."""
    pts = np.asarray(pts, np.float32); inside = np.zeros(x.shape, bool); d = np.full(x.shape, 1e9, np.float32)
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
        cond = ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-12) + x0)
        inside ^= cond
        ex, ey = x1 - x0, y1 - y0; t = np.clip(((x - x0) * ex + (y - y0) * ey) / (ex * ex + ey * ey + 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(x - x0 - t * ex, y - y0 - t * ey))
    sd = np.where(inside, -d, d)
    return ss(aa, -aa, sd)


def circle_cover(x, y, cx, cy, r, aa=.35):
    return ss(aa, -aa, np.hypot(x - cx, y - cy) - r)


def box_cover(x, y, cx, cy, hx, hy, r=0.0, aa=.35):
    qx = np.abs(x - cx) - hx + r; qy = np.abs(y - cy) - hy + r
    d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
    return ss(aa, -aa, d)


def skull(x, y, s, aa=.35):
    """Stencil skull centred at (0,0), s = height mm; y up. Coverage of the painted part (bridges keep it a stencil)."""
    u = x / s; v = y / s; a = aa / s
    head = np.maximum(circle_cover(u, v, 0, .14, .34, a), box_cover(u, v, 0, -.18, .20, .14, .06, a))
    eyes = np.maximum(circle_cover(u, v, -.13, .06, .10, a), circle_cover(u, v, .13, .06, .10, a))
    nose = poly_cover(u, v, [(-.045, -.10), (.045, -.10), (0, .0)], a)
    teeth = np.zeros_like(u)   # three short slots inside the jaw (never cut through its edge, so it can't read as letters)
    for k in (-.075, 0, .075): teeth = np.maximum(teeth, box_cover(u, v, k, -.22, .016, .05, 0, a))
    return np.clip(head - eyes - nose - teeth, 0, 1)


def bolt(x, y, s, aa=.35):
    """Lightning bolt, s = height mm, centred."""
    pts = np.array([(.10, .50), (-.22, -.02), (-.02, -.02), (-.12, -.50), (.24, .08), (.03, .08), (.16, .50)], np.float32) * s
    return poly_cover(x, y, pts, aa)


def chevrons(x, y, s, n=3, aa=.35):
    c = np.zeros_like(x)
    for k in range(n):
        oy = (k - (n - 1) / 2) * s * .42
        c = np.maximum(c, poly_cover(x, y - oy, np.array([(-.5, -.12), (0, .16), (.5, -.12), (.5, .06), (0, .34), (-.5, .06)]) * s, aa))
    return c


def zigzag(x, y, s, aa=.35):
    pts = np.array([(-.5, -.1), (-.25, .25), (0, -.1), (.25, .25), (.5, -.1), (.5, .12), (.25, .47), (0, .12), (-.25, .47), (-.5, .12)]) * s
    return poly_cover(x, y + .18 * s, pts, aa)


def rings(x, y, s, aa=.35):
    r = s * .24; w = s * .07
    a = np.clip(circle_cover(x, y, -s * .27, 0, r, aa) - circle_cover(x, y, -s * .27, 0, r - w, aa), 0, 1)
    b = np.clip(circle_cover(x, y, s * .27, 0, r, aa) - circle_cover(x, y, s * .27, 0, r - w, aa), 0, 1)
    return np.maximum(a, b)


def crosshair(x, y, s, aa=.35):
    r = s * .4; w = s * .07
    ring = np.clip(circle_cover(x, y, 0, 0, r, aa) - circle_cover(x, y, 0, 0, r - w, aa), 0, 1)
    bars = np.maximum(box_cover(x, y, 0, 0, w * .6, s * .5, 0, aa), box_cover(x, y, 0, 0, s * .5, w * .6, 0, aa))
    gap = circle_cover(x, y, 0, 0, s * .12, aa)
    return np.clip(np.maximum(ring, bars) - gap, 0, 1)


def dot(x, y, s, aa=.35):
    return circle_cover(x, y, 0, 0, s * .26, aa)


def pellets(x, y, s, aa=.35):
    """Buckshot: seven pellets, one in the middle and six round it (twin rings could read as letters)."""
    c = circle_cover(x, y, 0, 0, s * .12, aa)
    for k in range(6):
        a = k * np.pi / 3 + np.pi / 6
        c = np.maximum(c, circle_cover(x, y, np.cos(a) * s * .31, np.sin(a) * s * .31, s * .12, aa))
    return c


MARKS = dict(pistol=dot, smg=bolt, rifle=chevrons, shells=pellets, sniper=crosshair)   # zigzag read as the letter M


def overspray(cover, P, seed=0, scale=.7):
    """Stencil coverage with a sprayed, slightly speckled edge and drop-outs."""
    n = value(P / scale, seed)
    return np.clip(cover * (.82 + .18 * n) - (fbm(P / 3.0, 3, seed=seed + 5) > .70) * .5, 0, 1)


# ------------------------------------------------------------------------------------------------ material recipes
def tape(ctx, seed=0):
    """Black gaffer tape: woven cloth backing showing through a satin sheen, dusty, frayed edge highs."""
    P = ctx.P; g = grime(P, 26, seed)
    weave = (np.sin(P[..., 1] * 3.4) * np.sin((P[..., 0] + P[..., 2]) * 3.4)) * .5 + .5
    alb = mix(PAL['tape'], PAL['tape_hi'], .2 * weave + .35 * edge_wear(ctx.cvx))
    alb = mix(alb, PAL['tape_dust'], .16 * g)
    smooth = .46 - .14 * g - .06 * weave
    h = weave * .00004
    return dict(albedo=alb, smooth=smooth, height=h, metallic=0.)


def chrome(ctx, seed=0, dirt=.6, rust=None):
    P = ctx.P; g = grime(P, 14, seed); sc = scratches(P, ctx.N, 5, seed)
    rust = .5 * dirt if rust is None else rust
    alb = mix(PAL['chrome'], PAL['chrome_dark'], .55 * g * dirt)
    alb = mix(alb, PAL['rust'], ss(.62, .9, fbm(P / 6, 4, seed=seed + 2)) * rust * (1 - edge_wear(ctx.cvx)))
    alb = mix(alb, srgb('#eef1f4'), .5 * sc)
    smooth = .86 - .38 * g * dirt + .05 * sc
    dent = (fbm(P / 9, 3, seed=seed + 7) - .5) * .00025
    return dict(albedo=alb, smooth=smooth, height=dent - sc * .00002, metallic=1.)
