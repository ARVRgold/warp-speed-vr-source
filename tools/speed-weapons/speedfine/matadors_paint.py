"""DOLLHOUSE paint for the MATADORS: haunted porcelain dolls.

Dark, smoke-stained walnut; aged gunmetal under a brown smoke film; tarnished silver fittings. On each side of the
standing breech a raised porcelain cameo in a beaded silver bezel carries a doll's face in glossy ivory enamel: the
right face has hollow black eyes weeping grey stains, the left has one pale glass eye and the other chipped away to
rough biscuit and a dark hole; hairline cracks with blue-grey staining run through both. A tarnished silver lace
ruffle in relief rings each cameo; the action bar carries a bordered relief panel of a lace band, a stitched seam
and a wound ribbon. Lace edging and a stitched seam run along each barrel; a lace band and seam ring the stock wrist;
small dried-rose inlays sit on the grip; a smaller sleeping face is inlaid in each side of the fore-end.

Every finish is a procedure of the texel's model position (mm), normal, occlusion and convexity. No letters, numbers,
logos or tally marks. Stitches are irregular in spacing, length and angle and always cross a seam groove.
"""
from . import common  # noqa: F401  (puts fine on sys.path)

import numpy as np
from scipy.ndimage import gaussian_filter

from fine.noise import fbm, value, smoothstep as ss, mix, srgb
from . import matadors_model as M
from .mk18_paint import F32, sd_polyline, sd_polygon, smin, aa, crevice, edge_wear

AO_GROUPS = [(lambda c: True, lambda c: True)]

# ------------------------------------------------------------------------------------------- palette (linear)
GUNMETAL = srgb('#1e2124'); GUN_DEEP = srgb('#0e0f10'); SMOKE = srgb('#33291d'); SOOT = srgb('#0b0a09'); RUST = srgb('#4a2b1b')
STEEL_BRIGHT = srgb('#9c9a94'); SHADOW = srgb('#101112')
SILVER = srgb('#b9b6ae'); SILVER_LIT = srgb('#dedbd2'); TARNISH = srgb('#2b2521'); TARNISH_WARM = srgb('#4a3a2c'); TARNISH_COOL = srgb('#3a3442')
RELIEF_DARK = srgb('#57534c'); RELIEF_BRIGHT = srgb('#d6d2c6')
IVORY = srgb('#ece4d2'); IVORY_SHADE = srgb('#c9bea6'); IVORY_AGED = srgb('#d8c9a6'); BISCUIT = srgb('#bcae93'); VOID = srgb('#060505')
CRACK = srgb('#3b3c40'); STAIN = srgb('#7d8895'); TEAR = srgb('#66707c')
HAIR = srgb('#3b2219'); HAIR_LIT = srgb('#6a4330'); LIP = srgb('#8c3533'); LIP_DEEP = srgb('#3a1212'); BLUSH = srgb('#c98679')
BROW = srgb('#5b4131'); IRIS = srgb('#93a8b6'); IRIS_RIM = srgb('#3d4d5c'); SCLERA = srgb('#ebe6dc')
WOOD = srgb('#3a2416'); WOOD_DEEP = srgb('#150c07'); WOOD_LIT = srgb('#6b4a31'); WOOD_SMOKE = srgb('#1d1510')
ROSE = srgb('#5c1c1d'); ROSE_DEEP = srgb('#260a0b'); ROSE_LIT = srgb('#8a3a34')

METAL = {'silver': .85, 'rec': .85}


def metallic(chart):
    return METAL.get(chart.material, 0.0)


def mix_s(a, b, t):
    return a + (b - a) * t


def H(h):
    return (np.asarray(h, F32) * .001).astype(F32)


# ============================================================================================ textile relief primitives
def lace_band(u, w, pitch=6.0, head=2.2, seed=1, eyelet=True):
    """Lace edging: a header band 0 <= w <= head, scallops hanging below it (w > head) one per `pitch` of u with
    a little size jitter, an eyelet hole in each scallop and a groove between header and scallops.
    Returns (signed inside distance (mm, + inside), hole 0..1, groove 0..1)."""
    k = np.floor(u / pitch); f = u - (k + .5) * pitch
    jit = value(np.stack([k * 1.37 + .3, k * .11 + seed], -1), seed)
    r = pitch * .5 + .15 + .5 * (jit - .5)
    scal = r - np.hypot(f, np.maximum(w - head, 0))
    scal = np.minimum(scal, w - head + .4)
    headi = np.minimum(w, head - w)
    inside = np.maximum(headi, scal)
    hole = 0.0
    if eyelet:
        hole = ss(.25, -.15, np.hypot(f, w - head - r * .52) - .8)
    groove = ss(.32, .1, np.abs(w - head)) * ss(-.2, .4, inside)
    return inside.astype(F32), (hole * ss(0, .3, inside)).astype(F32), groove.astype(F32)


def stitch_positions(seed, u0, u1):
    rng = np.random.default_rng(seed); pos = [u0 + rng.uniform(.5, 2.0)]
    while pos[-1] < u1:
        step = rng.uniform(2.5, 4.3)
        if rng.random() < .07: step *= 2.1                  # a skipped stitch now and then
        pos.append(pos[-1] + step)
    n = len(pos); pos = np.array(pos)
    ang = np.radians(rng.uniform(50, 66, n))          # one lean (a whip stitch over the seam), never reversed
    half = rng.uniform(1.4, 2.25, n); off = rng.normal(0, .3, n); wid = rng.uniform(.5, .66, n)
    return pos, ang, half, off, wid


def stitches(u, w, seed, u0, u1):
    """A seam: a groove along w = 0 with slanted thread stitches across it (irregular spacing, angle, length and
    width; the odd one leaning the other way, the odd gap). Returns (stitch inside distance mm, groove 0..1)."""
    pos, ang, half, off, wid = stitch_positions(seed, u0, u1); n = len(pos)
    i = np.clip(np.searchsorted(pos, u), 1, n - 1); best = np.full(u.shape, -1e3, F32)
    for j in (i - 1, i, np.minimum(i + 1, n - 1)):
        cu, cw = pos[j], off[j]; du, dw = np.sin(ang[j]), np.cos(ang[j]); L = half[j]
        t = np.clip((u - cu) * du + (w - cw) * dw, -L, L)
        d = np.hypot(u - cu - du * t, w - cw - dw * t)
        best = np.maximum(best, wid[j] - d)
    inside_u = ss(u0 - 1, u0 + 1, u) * ss(u1 + 1, u1 - 1, u)
    groove = ss(.5, .25, np.abs(w)) * inside_u
    return np.where(inside_u > .5, best, -1e3).astype(F32), groove.astype(F32)


def ellipse_coords(z, y, cz, cy, A, B):
    """(distance outside the ellipse (mm, approx), arc parameter 0..1) for the ellipse with semi axes A (z), B (y)."""
    dz, dy = z - cz, y - cy; rho = np.sqrt((dz / A) ** 2 + (dy / B) ** 2) + 1e-6
    g = np.sqrt((dz / (A * A * rho)) ** 2 + (dy / (B * B * rho)) ** 2) + 1e-6
    th = np.arctan2(dy / B, dz / A)
    return ((rho - 1) / g).astype(F32), ((th / (2 * np.pi)) % 1.0).astype(F32)


class Relief:
    """Accumulates relief layers for one texel block: height (mm), polish 0..1, cut 0..1, cover 0..1."""

    def __init__(self, shape):
        self.h = np.zeros(shape, F32); self.polish = np.zeros(shape, F32); self.cut = np.zeros(shape, F32); self.cover = np.zeros(shape, F32)

    def raise_(self, inside, height, polish, form=.7, px=.15):
        c = ss(-px, px, inside); shape = ss(0, form, inside)
        self.h = np.maximum(self.h, (height * (.35 + .65 * shape) * c).astype(F32))
        self.polish = np.maximum(self.polish, (polish * (.4 + .6 * shape) * c).astype(F32))
        self.cover = np.maximum(self.cover, c.astype(F32))
        return c

    def lace(self, u, w, pitch, seed, gate=1.0, px=.15):
        inside, hole, groove = lace_band(u, w, pitch, seed=seed)
        c = self.raise_(np.where(gate > .5, inside, -1e3), .42, .85, px=px) * gate
        self.cut = np.maximum(self.cut, (np.maximum(hole, .8 * groove) * c).astype(F32)); self.h -= (.38 * hole + .14 * groove) * c
        return c

    def seam(self, u, w, seed, u0, u1, gate=1.0, px=.15):
        st, groove = stitches(u, w, seed, u0, u1)
        self.cut = np.maximum(self.cut, (.85 * groove * gate * (1 - ss(-px, px, st))).astype(F32)); self.h -= .22 * groove * gate
        span = ss(u0 - 1, u0 + 1, u) * ss(u1 + 1, u1 - 1, u)
        self.raise_(np.where((gate > .5) & (span > .5), .38 - np.abs(np.abs(w) - 1.05), -1e3), .2, .45, form=.3, px=px)   # the cloth puckered up each side of the seam
        return self.raise_(np.where(gate > .5, st, -1e3), .36, .9, form=.45, px=px)

    def cord(self, u, w, u0, u1, half=1.1, pitch=2.3, gate=1.0, px=.15):
        """A twisted silver cord: one round raised strand, its twist cut as curved grooves that never leave the cord."""
        span = ss(u0 - 1, u0 + 1, u) * ss(u1 + 1, u1 - 1, u)
        inside = np.where((gate > .5) & (span > .5), (half - np.abs(w)) * np.minimum(1, np.minimum(u - u0, u1 - u) / half), -1e3)
        c = self.raise_(inside, .34, .85, form=half * .8, px=px)
        t = (u + .9 * w + .25 * w * w) / pitch; twist = ss(.72, .95, np.abs(t - np.floor(t) - .5) * 2)
        self.cut = np.maximum(self.cut, (.7 * twist * c).astype(F32)); self.h -= .16 * twist * c
        return c


def px_of(ctx): return float(max(ctx.mm_per_texel))


# ============================================================================================ base finishes
def gunmetal(ctx, seed=11, tone=GUNMETAL):
    """Aged gunmetal under a brown smoke film: blooms of smoke and soot, pits and rust in the hollows, a hand-rubbed
    satin where the hands work, edges rubbed through to grey steel as one continuous line."""
    p = ctx.P; cvx = ctx.cvx
    film = fbm(p * .03, 3, seed=seed); oil = fbm(p * .016, 3, seed=seed + 3); grain = value(p * (.74, .81, .58), seed + 9)
    cav = 1 - ss(.47, .92, ctx.ao)
    a = mix(tone, GUN_DEEP, .35 * (1 - oil))
    a = mix(a, SMOKE, .55 * ss(.45, .78, film))
    a = mix(a, SOOT, .55 * ss(.5, .8, fbm(p * .05, 3, seed=seed + 4)) * (.4 + .6 * cav) + .35 * cav)
    streak = ss(.55, .85, fbm(p * (.014, .08, .014), 3, seed=seed + 5))
    a = mix(a, SMOKE * .7, .35 * streak)
    corrosion = ss(.6, .82, fbm(p * .045, 3, seed=seed + 6)) * (.25 + .75 * cav)
    a = mix(a, RUST, .5 * corrosion)
    pits = ss(.76, .86, value(p * .8, seed + 50)) * ss(.5, .75, film)
    a = mix(a, SOOT, .3 * pits)
    edges = edge_wear(ctx, .016, .05, seed + 7)
    a = mix(a, STEEL_BRIGHT, .55 * edges * (.45 + .55 * oil))
    a = a * (.86 + .22 * oil + .1 * grain)[..., None]
    gloss = .3 + .14 * oil - .1 * ss(.45, .78, film) - .1 * cav + .16 * edges - .1 * pits
    depth = .012 * (grain - .5) - .05 * corrosion - .07 * pits
    return a.astype(F32), np.asarray(gloss, F32), np.asarray(depth, F32)


def tarnished_silver(ctx, seed=31, polish_amount=1.0):
    """Tarnished silver: brown-black tarnish in the hollows and in broad patches with a cool bloom, rubbed bright on
    the high points and edges."""
    p = ctx.P; cav = 1 - ss(.45, .92, ctx.ao)
    patch = fbm(p * .07, 3, seed=seed); bloom = fbm(p * .04, 2, seed=seed + 1)
    t = np.clip(.35 * ss(.4, .75, patch) + .75 * cav + .2 * crevice(ctx), 0, 1)
    tone = mix(TARNISH_WARM, TARNISH_COOL, ss(.4, .7, bloom))
    a = mix(SILVER * (.8 + .2 * (fbm(p * .2, 2, seed=seed + 2) - .5))[..., None], tone, .3 + .4 * ss(.3, .7, patch))
    a = mix(a, TARNISH, .8 * t)
    rub = edge_wear(ctx, .012, .04, seed + 3) * polish_amount
    a = mix(a, SILVER_LIT, .7 * rub)
    gloss = .42 + .25 * rub - .2 * t
    return a.astype(F32), np.asarray(gloss, F32), np.zeros(p.shape[:2], F32), t


def frame_silver(ctx, seed=81):
    """The action: rubbed, tarnished silver, lighter than the barrels: worn bright on the flats and edges by the hands,
    tarnish gathered brown-black in the hollows and in soft clouds, fine rubbing scratches."""
    p = ctx.P; cav = 1 - ss(.45, .92, ctx.ao)
    patch = fbm(p * .05, 3, seed=seed); bloom = fbm(p * .03, 2, seed=seed + 1)
    scratch = value(p * (.9, 2.6, .12), seed + 4)
    tone = mix(TARNISH_WARM, TARNISH_COOL, ss(.4, .7, bloom))
    a = SILVER * (.86 + .14 * fbm(p * .18, 2, seed=seed + 2) + .06 * (scratch - .5))[..., None]
    a = mix(a, tone, .1 + .32 * ss(.45, .8, patch))
    t = np.clip(.8 * cav + .25 * crevice(ctx), 0, 1)
    a = mix(a, TARNISH, .75 * t)
    rub = edge_wear(ctx, .012, .04, seed + 3)
    a = mix(a, SILVER_LIT, .6 * rub)
    gloss = .46 + .2 * rub - .2 * t - .08 * ss(.45, .8, patch) + .04 * (scratch - .5)
    return a.astype(F32), np.asarray(gloss, F32), (.01 * (scratch - .5)).astype(F32)


def rrect_arc(z, y, z0, z1, y0, y1, r):
    """(signed distance to a rounded rectangle (mm, + outside), arc length of the nearest outline point, perimeter)."""
    a0, a1, b0, b1 = z0 + r, z1 - r, y0 + r, y1 - r; L1, L2 = a1 - a0, b1 - b0; q = np.pi * r / 2
    cz, cy = np.clip(z, a0, a1), np.clip(y, b0, b1); dz, dy = z - cz, y - cy
    inside = (dz == 0) & (dy == 0)
    dist = np.stack([y - b0, a1 - z, b1 - y, z - a0], -1); side = np.argmin(dist, -1)       # nearest side for the core
    th = np.arctan2(dy, dz)
    th = np.where(inside, np.choose(side, [-np.pi / 2, 0.0, np.pi / 2, np.pi]), th)
    cz = np.where(inside & (side == 1), a1, np.where(inside & (side == 3), a0, cz)); cy = np.where(inside & (side == 0), b0, np.where(inside & (side == 2), b1, cy))
    th = np.where(th < -np.pi / 2 - 1e-6, th + 2 * np.pi, th)                               # -pi/2 .. 3pi/2
    s_ = np.where(th <= -np.pi / 2 + 1e-6, cz - a0,
         np.where(th < -1e-6, L1 + r * (th + np.pi / 2),
         np.where(th <= 1e-6, L1 + q + (cy - b0),
         np.where(th < np.pi / 2 - 1e-6, L1 + q + L2 + r * th,
         np.where(th <= np.pi / 2 + 1e-6, 2 * q + L1 + L2 + (a1 - cz),
         np.where(th < np.pi - 1e-6, 2 * q + 2 * L1 + L2 + r * (th - np.pi / 2),
         np.where(th <= np.pi + 1e-6, 3 * q + 2 * L1 + L2 + (b1 - cy), 3 * q + 2 * L1 + 2 * L2 + r * (th - np.pi))))))))
    qx = np.abs(z - (z0 + z1) / 2) - (z1 - z0) / 2 + r; qy = np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
    sd = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
    return sd.astype(F32), s_.astype(F32), 4 * q + 2 * L1 + 2 * L2


def bead_row(arc, per, w, pitch, rad):
    """A row of round beads along an outline: inside distance (mm) of the nearest bead centred on w = 0."""
    n = max(3, int(round(per / pitch))); step = per / n; f = (arc / step) % 1.0 - .5
    return (rad - np.hypot(f * step, w)).astype(F32)


def eyelet_net(u, v, pitch=2.3, hole=.42, rim=.36):
    """Fine eyelet lace: holes on a staggered lattice, each ringed by a raised rim. Returns (rim inside distance, hole 0..1)."""
    row = np.floor(v / (pitch * .866)); uu = u + (row % 2) * pitch * .5
    fu = (uu / pitch) % 1.0 - .5; fv = (v / (pitch * .866)) % 1.0 - .5
    d = np.hypot(fu * pitch, fv * pitch * .866)
    return (rim - np.abs(d - hole - rim * .6)).astype(F32), ss(.08, -.08, d - hole).astype(F32)


def eyelet_flower(u, v, R=2.2):
    """One broderie eyelet flower centred at (0, 0): a round centre eyelet and six petal eyelets round it, each hole
    ringed by a raised rim. Returns (rim inside distance, hole 0..1)."""
    th = np.arctan2(v, u); rho = np.hypot(u, v)
    k = np.round(th / (np.pi / 3)); a = k * np.pi / 3; ca, sa = np.cos(a), np.sin(a)
    lu = u * ca + v * sa - R * .86; lv = -u * sa + v * ca
    pet = np.hypot(lu / (R * .4), lv / (R * .21)) * R * .21 - R * .21
    cen = rho - R * .25
    d = np.minimum(pet, cen)
    rim = R * .15 - np.abs(d - R * .15)
    return rim.astype(F32), ss(.06, -.06, d).astype(F32)


def broderie(u, v, pu=8.0, pv=7.0, R=2.2):
    """Broderie lace: eyelet flowers on a staggered lattice joined by a thin wandering raised vine, with a small single
    eyelet between neighbours. Returns (raised inside distance, hole 0..1)."""
    row = np.floor(v / pv + .5); uu = u + (row % 2) * pu * .5
    fu = (uu / pu + .5) % 1.0 - .5; fv = v / pv - row
    rim, hole = eyelet_flower(fu * pu, fv * pv, R)
    vine = .2 - np.abs(fv * pv - .9 * np.sin((uu / pu) * 2 * np.pi + .8)) + 0 * fu
    vine = np.where(np.hypot(fu * pu, fv * pv) > R * 1.35, vine, -1e3)
    gu = ((uu / pu) % 1.0 - .0) ; gu = np.minimum(gu, 1 - gu) * pu
    small_d = np.hypot(gu, fv * pv - .9 * np.sin(.8) * 0) - .38
    small = np.where(np.abs(fv * pv) < 1.2, .22 - np.abs(small_d - .2), -1e3)
    return np.maximum(np.maximum(rim, vine), small).astype(F32), np.maximum(hole, ss(.06, -.06, small_d) * (np.abs(fv * pv) < 1.2)).astype(F32)


def apply_relief(ctx, a, gloss, depth, R, ground=None, metal=True):
    """Relief over a finish: the raised work silver-grey, tarnished in its hollows, rubbed bright on its crowns;
    cut lines dark. ground: 0..1 where a sunk stippled ground surrounds the work (bordered panels)."""
    p = ctx.P; grit = value(p * .9, seed=321); patches = fbm(p * .22, 3, seed=115)
    tarnish = ss(.45, .78, .6 * patches + .2 * (grit - .5) + .25 * fbm(p * .06, 2, seed=116))
    if ground is not None:
        a = mix(a, SHADOW * (.6 + .3 * grit + .3 * patches)[..., None], .9 * ground * (1 - R.cover))
        gloss = mix_s(gloss, .2, ground * (1 - R.cover)); depth = depth - .1 * ground * (1 - R.cover) * ss(.55, .85, grit)
    body = ss(.04, .3, R.h); crown = ss(.25, .42, R.h)
    rubbed = mix(RELIEF_DARK, RELIEF_BRIGHT, np.clip(.25 + .65 * R.polish * crown - .4 * tarnish, 0, 1))
    if not metal: rubbed = rubbed * .92
    a = mix(a, rubbed, body)
    a = mix(a, mix(TARNISH, TARNISH_COOL, .4), .55 * body * (1 - crown) * (.5 + .5 * tarnish))
    a = mix(a, SOOT, .85 * R.cut)
    gloss = mix_s(gloss, .38 + .3 * R.polish * crown - .12 * tarnish, body)
    depth = depth + R.h
    return a, gloss, depth


# ============================================================================================ the porcelain faces
def _jag(pts, seed, amp=.45, step=1.1):
    """A crack path: the control polyline resampled and jittered so it zigzags like a real crack."""
    pts = np.asarray(pts, float); out = [pts[0]]; rng = np.random.default_rng(seed)
    for a, b in zip(pts[:-1], pts[1:]):
        L = np.hypot(*(b - a)); n = max(1, int(L / step)); d = (b - a) / L; nrm = np.array([-d[1], d[0]])
        for k in range(1, n + 1):
            q = a + (b - a) * k / n
            if k < n: q = q + nrm * rng.uniform(-amp, amp)
            out.append(q)
    return np.array(out, F32)


def _chip_poly(c, r, seed, n=13):
    rng = np.random.default_rng(seed); th = np.sort(rng.uniform(0, 2 * np.pi, n)); rr = r * rng.uniform(.62, 1.12, n)
    return np.stack([c[0] + rr * np.cos(th), c[1] + rr * np.sin(th)], 1).astype(F32)


EYE_X, EYE_Y = 5.2, 1.8
CRACKS = {
    'hollow': [[(-14.0, 14.0), (-8.0, 9.0), (-4.5, 6.2), (-1.0, 3.5), (0.5, -1.0), (-.6, -5.0)], [(-1.0, 3.5), (3.0, 7.5), (6.0, 12.0)],
               [(15.0, -6.0), (10.0, -7.5), (6.5, -12.5), (4.0, -16.5)], [(-6.0, -19.0), (-3.5, -14.0), (-4.5, -11.8)]],
    'glass': [[(1.4, 3.0), (4.5, 9.0), (6.0, 15.0), (9.0, 18.5)], [(4.0, -3.0), (5.0, -7.0), (4.2, -12.5), (5.5, -17.5)],
              [(9.6, 2.4), (13.8, 1.0), (15.6, -2.0)], [(7.0, -2.4), (8.0, -8.0), (12.0, -12.0)], [(-12.5, 10.0), (-9.0, 13.0), (-8.0, 17.5)]],
    'sleep': [[(-13.0, 9.0), (-7.0, 6.0), (-2.0, 7.0), (2.0, 4.0)], [(6.0, -16.0), (4.5, -11.0), (7.0, -7.0)]],
}
CRACK_PATHS = {k: [_jag(p, 17 + i * 7 + len(k)) for i, p in enumerate(v)] for k, v in CRACKS.items()}
CHIP = _chip_poly((EYE_X + .6, EYE_Y + .4), 5.6, 7, n=19)          # the left face's missing eye (at +u: the viewer's right)


def face_layers(u, v, variant):
    """The doll face in design units (mm on the 15.5 x 21 cameo; u to the viewer's right, v up).
    Returns albedo, gloss, height (mm) as functions of (u, v)."""
    shape = u.shape
    rho = np.sqrt((u / 15.5) ** 2 + (v / 21.0) ** 2)
    # porcelain ground: ivory, faintly shaded toward the rim, yellowed with age in patches
    age = fbm(np.stack([u * .12, v * .12], -1), 3, seed=5)
    a = mix(IVORY, IVORY_AGED, .35 * ss(.45, .8, age) + .25 * ss(.7, 1.0, rho))
    gloss = np.full(shape, .8, F32); h = np.zeros(shape, F32)
    # relief of the face: brow ridge, cheeks, nose, lips, chin; eye sockets sunk
    g = lambda cu, cv, su, sv: np.exp(-(((u - cu) / su) ** 2 + ((v - cv) / sv) ** 2))  # noqa: E731
    h += .35 * (g(-7.6, -4.5, 4.5, 4.0) + g(7.6, -4.5, 4.5, 4.0)) + .5 * g(0, -2.8, 1.6, 4.2) + .25 * g(0, -16.0, 4.5, 2.6)
    h += .25 * (g(-5.2, 5.0, 4.0, 1.6) + g(5.2, 5.0, 4.0, 1.6)) - .35 * (g(-EYE_X, EYE_Y, 3.6, 2.6) + g(EYE_X, EYE_Y, 3.6, 2.6))
    # painted hair cap: a wavy fringe on the forehead and locks down both sides
    fringe = 10.6 + 2.0 * (u / 15.0) ** 2 + 1.1 * np.sin(u * .78 + .6) + .5 * np.sin(u * 1.9)
    side = (np.abs(u) - (11.4 + .03 * (v - 3.0) ** 2 + .6 * np.sin(v * .9)))
    hair_sd = np.minimum(fringe - v, np.where(v > -9.0, -side, 1e3))
    hair = ss(.25, -.25, hair_sd)
    flow = np.sin((u * .55 + v * .25 * np.sign(u + 1e-3) + 2.0 * fbm(np.stack([u * .2, v * .2], -1), 2, seed=7)) * 2.4)
    hcol = mix(HAIR, HAIR_LIT, .35 * ss(.2, .9, flow)) * (.85 + .3 * fbm(np.stack([u * .5, v * .5], -1), 2, seed=8))[..., None]
    flake = ss(.71, .74, fbm(np.stack([u * .6, v * .6], -1), 3, seed=9)) * ss(-1.0, 1.0, v - fringe - 1.5)       # paint flaked off the glaze
    a = mix(a, hcol, hair * (1 - flake)); gloss = mix_s(gloss, .55, hair); h += .08 * hair * (1 - flake)
    # brows: thin arcs, the inner ends raised (sorrow)
    for s in (-1, 1):
        d, along, tot = sd_polyline(u, v, [(s * 8.7, EYE_Y + 3.3), (s * 7.4, EYE_Y + 4.5), (s * 5.6, EYE_Y + 5.1), (s * 3.8, EYE_Y + 5.4), (s * 2.5, EYE_Y + 5.9)])
        w = .42 * (1 - np.abs(along / tot - .45) * 1.6) + .1
        a = mix(a, BROW, .85 * ss(.15, -.15, d - w))
    # cheeks
    blush = np.exp(-(((np.abs(u) - 7.6) / 3.8) ** 2 + ((v + 4.6) / 3.2) ** 2))
    a = mix(a, BLUSH, .3 * blush * (1 - hair))
    # nose: two soft nostrils
    for s in (-1, 1):
        a = mix(a, LIP_DEEP * 1.6, .55 * ss(.4, -.2, np.hypot(u - s * 1.05, v + 4.9) - .5))
    # mouth: a small rosebud, lips slightly parted on a dark gap
    upper = np.minimum(np.minimum(np.hypot(u - 1.35, v + 8.9) - 1.45, np.hypot(u + 1.35, v + 8.9) - 1.45), np.hypot(u / 3.3, (v + 9.6) / 1.3) * 1.3 - 1.3)
    lower = np.hypot(u / 2.5, (v + 10.7) / 1.25) * 1.25 - 1.25
    lips = np.minimum(upper, lower)
    a = mix(a, mix(LIP, LIP * 1.25, ss(-11.5, -9.0, v)), ss(.15, -.15, lips)); gloss = mix_s(gloss, .85, ss(.15, -.15, lips)); h += .2 * ss(.3, -.6, lips)
    gap = np.abs(v + 9.95 - .12 * np.abs(u)) - .32
    a = mix(a, LIP_DEEP, ss(.12, -.12, np.maximum(gap, np.abs(u) - 2.5)))
    # eyes
    eye_sd = {}
    for s in (-1, 1):
        ex = s * EYE_X; e = np.hypot((u - ex) / 3.5, (v - EYE_Y) / 2.25) * 2.25 - 2.25; eye_sd[s] = e
        if variant == 'sleep':
            tt_ = np.linspace(-1, 1, 9); d, _, _ = sd_polyline(u, v, [(ex + 3.4 * q, EYE_Y - 1.0 + 1.3 * q * q) for q in tt_])
            a = mix(a, BROW * .6, .9 * ss(.15, -.15, d - .42)); a = mix(a, IVORY_SHADE, .5 * ss(1.4, 0, d) * (v > EYE_Y - 1.0))
            continue
        lid, _, _ = sd_polyline(u, v, [(ex - 3.8, EYE_Y - .3), (ex - 2.0, EYE_Y + 1.9), (ex + 2.0, EYE_Y + 1.9), (ex + 3.8, EYE_Y - .3)])
        if variant == 'hollow' or (variant == 'glass' and s < 0 and False):
            a = mix(a, VOID, ss(.15, -.15, e)); gloss = mix_s(gloss, .3, ss(.15, -.15, e)); h -= .6 * ss(.4, -.8, e)
            a = mix(a, IVORY_SHADE * .55, .6 * ss(.6, 0, e) * ss(-.15, .15, e))
            # tears: two grey-blue runs from the lower lid, wobbling, of uneven length
            for k, (du, ln) in enumerate(((-.9, 11.0), (1.1, 7.5))):
                vv = v - (EYE_Y - 2.0); x0 = ex + du + .5 * np.sin(vv * .45 + s + k) + .25 * np.sin(vv * 1.3 + k)
                run = ss(.9 + .03 * -vv, .2, np.abs(u - x0)) * ss(.5, -.5, vv) * ss(-ln - 1, -ln + 2, vv)
                a = mix(a, TEAR, .5 * run); gloss = mix_s(gloss, .6, run)
        elif variant == 'glass' and s < 0:
            a = mix(a, SCLERA, ss(.15, -.15, e))
            ir = np.hypot(u - ex - .3, v - EYE_Y + .1)
            a = mix(a, mix(IRIS, IRIS_RIM, ss(1.2, 2.0, ir)), ss(2.1, 1.9, ir) * ss(.15, -.15, e))
            a = mix(a, VOID, ss(.95, .75, ir) * ss(.15, -.15, e))
            a = mix(a, SCLERA * 1.05, .9 * ss(.55, .3, np.hypot(u - ex - 1.2, v - EYE_Y - .9)))
            gloss = mix_s(gloss, .95, ss(.15, -.15, e)); h += .2 * ss(.2, -1.5, e)
        a = mix(a, BROW * .45, .9 * ss(.15, -.15, lid - .45) * (e > -.6))
    if variant == 'glass':
        # the viewer's-right eye: knocked out with a chip of the cheek and brow, rough biscuit and a black hole
        chip = sd_polygon(u, v, CHIP); inch = ss(.15, -.15, chip)
        bis = BISCUIT * (.85 + .3 * fbm(np.stack([u * 1.3, v * 1.3], -1), 3, seed=12))[..., None]
        a = mix(a, bis, inch); gloss = mix_s(gloss, .18, inch); h -= .45 * inch + .1 * inch * value(np.stack([u * 2, v * 2], -1), 13)
        a = mix(a, IVORY_SHADE * .5, .6 * ss(.5, 0, np.abs(chip)) * ss(-.6, .1, chip))         # the broken glaze edge
        hole = ss(.2, -.2, eye_sd[1] + .5); a = mix(a, VOID, hole * inch); h -= 1.0 * hole * inch
    # hairline cracks with a blue-grey stain bled into the crazing either side
    cr = np.full(shape, 1e3, F32)
    for path in CRACK_PATHS[variant]:
        d, _, _ = sd_polyline(u, v, path); cr = np.minimum(cr, d)
    stain = ss(1.8, 0.0, cr) * (.55 + .45 * fbm(np.stack([u * .4, v * .4], -1), 2, seed=21))
    a = mix(a, STAIN, .36 * stain); a = mix(a, CRACK, .85 * ss(.24, .08, cr)); h -= .12 * ss(.3, 0, cr)
    gloss = mix_s(gloss, .55, ss(.3, 0, cr))
    # grime round the rim
    a = mix(a, srgb('#6e6150'), .35 * ss(.84, 1.0, rho))
    return a.astype(F32), np.asarray(gloss, F32), np.asarray(h, F32)


def cameo_uv(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0); s = np.where(x >= 0, 1.0, -1.0)
    return (s * (z - M.CAMEO['z'])).astype(F32), (y - M.CAMEO['y']).astype(F32), s


def paint_porcelain(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    if ctx.chart.name.startswith('bead'):
        a = np.broadcast_to(IVORY_AGED, ctx.P.shape).astype(F32).copy(); return a, np.full(x.shape, .7, F32), np.zeros(x.shape, F32)
    name = ctx.chart.name; s = np.where(x >= 0, 1.0, -1.0)
    if name.startswith('pcameo'):              # the sleeping doll lying in the panel: crown toward -U, face up toward +y
        p = M.PCAM; zc = M.pcam_z(1.0 if s.mean() > 0 else -1.0); k = p['a'] / 21.0
        U = s * (z - zc); V = y - p['y']
        a, gloss, h = face_layers((V / k).astype(F32), (-U / k).astype(F32), 'sleep'); h = h * k * 1.6
    elif name.startswith('fcameo'):
        f = M.FCAM; a, gloss, h = face_layers((s * (z - f['z']) * 15.5 / f['a']).astype(F32), ((y - f['y']) * 21.0 / f['b']).astype(F32), 'sleep')
    else:
        u, v, s = cameo_uv(ctx); variant = 'hollow' if s.mean() > 0 else 'glass'
        a, gloss, h = face_layers(u, v, variant)
    front = ss(.5, .85, np.abs(ctx.N[..., 0]))
    a = mix(mix(IVORY, IVORY_AGED, .4), a, front); gloss = mix_s(np.full(x.shape, .75, F32), gloss, front); h = h * front
    a = mix(a, srgb('#5d5244'), .5 * crevice(ctx))
    return a, gloss, h


# ============================================================================================ receiver and barrels
PANEL = M.PANEL


def _sd_rrect(z, y, z0, z1, y0, y1, r):
    cz, cy, hw, hh = (z0 + z1) / 2, (y0 + y1) / 2, (z1 - z0) / 2, (y1 - y0) / 2
    qx = np.abs(z - cz) - hw + r; qy = np.abs(y - cy) - hh + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def sleeping_doll(R, U, V, gate, px, seed):
    """A sleeping doll lying in lace on the action-bar panel (the head is porcelain geometry at U = PCAM u, crown toward
    -U): a lace pillow ruffled round the head, a coverlet over the body with a scalloped eyelet hem, its top turned down
    in a lace band across the chest, and two small porcelain hands clasped on it. U, V in mm from the panel centre.
    Returns (hands cover, hands height)."""
    p = M.PCAM; hu = p['u']
    # coverlet: a tapered round-ended mound from the shoulders to the feet, scalloped along its edge
    t = np.clip((U - (hu + 8.0)) / 27.0, 0, 1); r = 10.6 - 3.2 * t
    sc = (U / 2.7) % 1.0; bump = np.sqrt(np.clip(1 - (2 * sc - 1) ** 2, 0, 1))
    d = np.hypot(U - (hu + 8.0) - 27.0 * t, V) - r - .7 * bump
    body = np.where(gate > .5, -d, -1e3)
    c = R.raise_(body, .3, .45, form=2.2, px=px)
    # soft satin folds draped across the body (height only, so they shade)
    fold = .1 * np.sin(V * .75 + U * .3 + 1.7 * np.sin(U * .21 + seed)) * ss(1.0, 3.0, -d)
    R.h += (fold * c).astype(F32); R.polish = np.maximum(R.polish * 0, (.35 + .4 * ss(-.05, .1, fold)) * c).astype(F32) + R.polish * (1 - c)
    hem = ss(2.8, 1.4, -d) * c                                                  # an eyelet hem: holes along the scallops
    hem_hole = ss(.08, -.08, np.hypot(((U / 2.7) % 1.0 - .5) * 2.7, -d - 1.45) - .4) * c
    R.cut = np.maximum(R.cut, (.9 * hem_hole).astype(F32)); R.h -= (.2 * hem_hole).astype(F32)
    R.cut = np.maximum(R.cut, (.6 * ss(.25, .05, np.abs(-d - 2.6)) * c).astype(F32))                # the hem seam
    for k, fu in enumerate((hu + 20.0, hu + 27.5, hu + 34.0)):                 # eyelet flowers worked down the coverlet
        rim, hole = eyelet_flower(U - fu, V - (.8 if k % 2 else -.8), 2.0 if k < 2 else 1.7)
        R.raise_(np.where(c > .5, rim, -1e3), .42, .9, form=.15, px=px)
        R.cut = np.maximum(R.cut, (.9 * hole * c).astype(F32)); R.h -= (.2 * hole * c).astype(F32)
    # the turned-down top of the coverlet: a lace band across the chest with scallops toward the feet
    band_u = U - (hu + 10.5)
    R.lace(V + 20.0, band_u, 2.6, 30 + seed, gate=gate * ss(.2, -.2, d - .6), px=px)
    # the lace pillow ruffle round the head
    A, B = p['a'] + p['ring'], p['b'] + p['ring']
    dd, tt = ellipse_coords(U, V, hu, 0.0, A, B)
    n = int(round(2 * np.pi * (A + B) / 2 / 3.4))
    R.lace(tt * n * 3.4, dd - .1, 3.4, 40 + seed, gate=gate * ss(-.4, .4, dd) * ss(5.5, 4.5, dd) * ss(-.5, .5, d), px=px)
    # two small porcelain hands clasped on the band
    hands = np.zeros(U.shape, F32); hh = np.zeros(U.shape, F32)
    for s_, ang in ((1, -.3), (-1, .3)):                                       # praying hands, fingertips toward the chin
        cu, cv = hu + 14.6, s_ * .95; ca, sa = np.cos(ang), np.sin(ang)
        lu = (U - cu) * ca + (V - cv) * sa; lv = -(U - cu) * sa + (V - cv) * ca
        e = np.hypot(lu / 3.0, lv / (1.15 + .25 * ss(-2.5, 2.5, lu))) - 1.0
        hands = np.maximum(hands, ss(.12, -.12, e) * gate); hh = np.maximum(hh, (.55 + .25 * np.sqrt(np.clip(-e, 0, 1))) * ss(.12, -.12, e) * gate)
    return hands.astype(F32), hh.astype(F32)


def paint_rec(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0); px = px_of(ctx)
    a, gloss, depth = frame_silver(ctx)
    flank = ss(.8, .95, np.abs(ctx.N[..., 0])); s = np.where(x >= 0, 1, -1); seed = 0 if s.mean() > 0 else 50
    R = Relief(x.shape)
    # the action-bar panel: a beaded border round a sunk dark ground, a sleeping doll lying in lace inside it
    P = PANEL; sd, arc, per = rrect_arc(z, y, P['z0'], P['z1'], P['y0'], P['y1'], P['r'])
    R.raise_(np.where(flank > .5, .5 - np.abs(sd + .7), -1e3), .36, .85, form=.4, px=px)
    R.raise_(np.where(flank > .5, bead_row(arc, per, sd + 2.3, 2.2, .78), -1e3), .46, .95, form=.6, px=px)
    inner = ss(.2, -.6, sd + 3.4) * flank
    zm = (P['z0'] + P['z1']) / 2; U = s * (z - zm); V = y - M.PCAM['y']
    hands, hh = sleeping_doll(R, U, V, inner, px, seed)
    ground = ss(.2, -.6, sd + 1.2) * flank
    # the lace ruffle round the cameo bezel, on its own dark ground
    c = M.CAMEO; A, B = c['a'] + c['ring'], c['b'] + c['ring']
    d, t = ellipse_coords(z, y, c['z'], c['y'], A, B)
    n = int(round(2 * np.pi * (A + B) / 2 / 5.6)); pitch = 1.0 / n
    ruff = ss(-.5, .5, d + .2) * flank * ss(9.0, 7.0, d)
    R.lace(t / pitch * 5.6, d - .2, 5.6, 7 + seed, gate=ruff, px=px)
    ground = np.maximum(ground, .8 * ss(-.4, .3, d) * ss(8.6, 7.4, d) * flank)
    # the top of the standing breech: an engraved dried rose with two leaves, lace edging along both top edges
    top = ss(.55, .75, ctx.N[..., 1]) * ss(-30.0, -26.0, z) * ss(26.0, 22.0, z)
    if np.any(top > .05):
        cov, tone, edge, leaf, rib = rose_layers(x, z - 6.5, 4.2, .3, 7)
        R.raise_(np.where(top > .5, cov * 2.0 - 1.0, -1e3), .3, .9, form=.5, px=px)
        R.raise_(np.where(top > .5, leaf, -1e3), .26, .85, form=.4, px=px)
        R.cut = np.maximum(R.cut, (.85 * np.maximum(edge * cov, rib * ss(-px, px, leaf)) * top).astype(F32)); R.h -= .1 * edge * cov * top
        R.cut = np.maximum(R.cut, (.7 * ss(.3, .05, np.abs(np.hypot(x, z - 6.5) - 4.2 * 1.1)) * cov * top).astype(F32))
        R.lace(z + 30.0, 29.0 - np.abs(x), 3.0, 60, gate=top * ss(-1.0, 1.0, np.abs(x) - 18.0), px=px)
        cart = (np.hypot(x / 7.2, (z - 4.5) / 9.6) - 1.0) * 7.2
        R.raise_(np.where(top > .5, .45 - np.abs(cart - .5), -1e3), .3, .9, form=.3, px=px)
        rose_ground = .9 * ss(.2, -.3, cart) * top
        ground = np.maximum(ground, rose_ground)
    a, gloss, depth = apply_relief(ctx, a, gloss, depth, R, ground=ground)
    # the clasped porcelain hands
    iv = mix(IVORY, IVORY_AGED, .4 * fbm(ctx.P * .5, 2, seed=90))
    a = mix(a, iv, hands); gloss = mix_s(gloss, .78, hands); depth = depth + hh
    seam_h = ss(.18, 0, np.abs(V - 0.0)) * ss(.5, 1.0, hands) * ss(1.2, -1.0, U - (M.PCAM['u'] + 15.0))
    a = mix(a, CRACK, .6 * seam_h)
    a = mix(a, SOOT, .5 * ss(.5, 0, hands) * ss(0, .3, hands))
    return a, gloss, depth


def barrel_coords(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0); s = np.where(x >= 0, 1.0, -1.0)
    phi = np.arctan2(y - M.BY, s * (x - s * M.BX)); r = M.barrel_r(z)
    return z, (phi * r).astype(F32), phi, s


def paint_barrel(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0); px = px_of(ctx)
    a, gloss, depth = gunmetal(ctx, seed=21, tone=GUNMETAL * 1.05)
    if ctx.chart.name.startswith('barrel'):
        zz, sarc, phi, s = barrel_coords(ctx); seed = 0 if s.mean() > 0 else 40
        outer = ss(1.25, 1.0, np.abs(phi))
        R = Relief(x.shape)
        R.lace(zz - 110.0, 4.4 - sarc, 6.4, 11 + seed, gate=outer * ss(108, 112, zz) * ss(336, 332, zz), px=px)
        R.cord(zz, sarc - 13.2, 44.0, 336.0, gate=outer, px=px)      # a stitched seam read as handwriting at 3/4 (no-text rule)
        a, gloss, depth = apply_relief(ctx, a, gloss, depth, R)
    # soot at the muzzle
    muz = ss(M.BZ1 - 18, M.BZ1 - 1, z) * ss(.3, .7, fbm(ctx.P * .25, 3, seed=199))
    a = mix(a, SOOT, .65 * muz)
    return a, gloss, depth


# ============================================================================================ walnut
def walnut(ctx, seed=55):
    """Dark, smoke-stained walnut: dark figure streaks that run with the grain and meander, swirling where the warp
    gathers, lighter sapwood flecks, soot blooms; edges rubbed lighter by hands."""
    p = ctx.P; x, y, z = np.moveaxis(p, -1, 0); fe = ctx.chart.name.startswith('fe')
    along = z if fe else (y * .85 - z * .53)
    across = y if fe else (z * .85 + y * .53)
    q = np.stack([x * .05, along * .012, across * .05], -1)
    w1 = fbm(q * 1.3, 3, seed=seed + 40); w2 = fbm(q * 1.3 + 4.7, 3, seed=seed + 41)
    swirl = across + 26.0 * (w1 - .5) + 9.0 * np.sin(along * .035 + 6.0 * (w2 - .5))      # streak lines meander and swirl
    fig = fbm(np.stack([x * .05, along * .02, swirl * .09], -1), 4, seed=seed)
    lines = .5 + .5 * np.sin(swirl * .55 + 5.0 * fig)
    streak = ss(.62, .95, lines) * ss(.3, .65, fbm(np.stack([along * .02, swirl * .03, x * .05], -1), 3, seed=seed + 7))
    fine_g = value(np.stack([x * 1.2, along * .08, swirl * 1.6], -1), seed + 34)
    oil = fbm(p * .02, 3, seed=seed + 16)
    a = mix(WOOD, WOOD_DEEP, .2 + .45 * fig + .12 * oil)
    a = mix(a, WOOD_LIT, .32 * ss(.55, .85, fbm(np.stack([along * .015, swirl * .05, x * .05], -1), 3, seed=seed + 8)) * (1 - streak))
    a = mix(a, WOOD_DEEP * .55, .75 * streak)
    a = mix(a, WOOD_DEEP, .18 * ss(.5, .9, fine_g))
    smoke = ss(.42, .8, fbm(p * .022, 3, seed=seed + 17)) * .5 + .25 * (1 - ctx.ao)
    a = mix(a, WOOD_SMOKE, np.clip(smoke, 0, .8))
    rub = edge_wear(ctx, .015, .05, seed + 18)
    a = mix(a, WOOD_LIT * .9, .3 * rub)
    gloss = .28 + .1 * fig + .08 * oil - .05 * streak + .1 * rub
    depth = .03 * (fig - .5) - .02 * streak + .01 * (fine_g - .5)
    return a.astype(F32), np.asarray(gloss, F32), np.asarray(depth, F32)


def wood_relief(a, gloss, depth, R):
    """Lace carved in the walnut: crowns rubbed a little lighter, the cuts and eyelets black with old oil."""
    body = ss(.03, .2, R.h); crown = ss(.2, .38, R.h)
    a = mix(a, WOOD_LIT * .75, .5 * body * crown * (.4 + .6 * R.polish)); a = mix(a, WOOD_DEEP * .7, .35 * body * (1 - crown))
    a = mix(a, SOOT, .85 * R.cut); gloss = mix_s(gloss, .36, body * crown)
    return a, gloss, depth + R.h


def grip_coords(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    zb, zf, hw = M.grip_back(y), M.grip_front(y), M.grip_halfw(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
    th = np.arctan2((z - zc) / np.maximum(hd, 1), x / hw)
    return (th * (hw + hd) * .5).astype(F32), th


ROSES = [(-42.0, 1.0, 7.4, .4), (-82.0, -3.0, 6.4, 2.1)]            # (y, z offset from the grip's centre, radius, turn)
GP = dict(hz=20.0, y0=-100.0, y1=14.0, r=9.0)                        # the checkered grip panel in (normalised across, y)


def rose_layers(u, v, r, turn, seed):
    """A dried rose seen from above: curled petals in a spiral, darker toward the heart, edges curled dark; two
    leaves below it in silver. u, v in mm from the rose's centre. Returns (rose cover, tone 0..1, edge 0..1, leaf
    inside distance, leaf rib)."""
    rho = np.hypot(u, v); th = np.arctan2(v, u) + turn
    wob = 1 + .1 * np.sin(th * 5 + seed) + .06 * np.sin(th * 9 + 2 * seed)
    cover = ss(.2, -.2, rho - r * wob)
    spiral = (th / (2 * np.pi) * 2.0 + (rho / r) * 2.6) % 1.0                # petal edges spiral in to the heart
    edge = ss(.16, .02, np.abs(spiral - .5) - .34) * ss(.12, .3, rho / r)
    tone = np.clip(.25 + .55 * (rho / r) + .25 * spiral, 0, 1)
    leaves = np.full(u.shape, -1e3, F32); rib = np.zeros(u.shape, F32)
    for ang in (-.75, .85):
        ca, sa = np.cos(ang - np.pi / 2), np.sin(ang - np.pi / 2)
        lu = (u * ca + v * sa) - r * 1.55; lv = -u * sa + v * ca
        L = r * 1.0; inside = r * .42 * np.sqrt(np.clip(1 - (lu / L) ** 2, 0, 1)) * (1 - .25 * lu / L) - np.abs(lv)
        leaves = np.maximum(leaves, np.where(np.abs(lu) < L, inside, -1e3)); rib = np.maximum(rib, ss(.35, .1, np.abs(lv)) * (np.abs(lu) < L * .85))
    stem, _, _ = sd_polyline(u, v, [(0.0, -r * .8), (r * .15, -r * 1.6), (-r * .05, -r * 2.5)])
    leaves = np.maximum(leaves, .55 - stem)
    return cover.astype(F32), tone.astype(F32), edge.astype(F32), leaves.astype(F32), rib.astype(F32)


def paint_wood(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0); px = px_of(ctx)
    a, gloss, depth = walnut(ctx)
    name = ctx.chart.name
    if name.startswith('grip'):
        s_arc, th = grip_coords(ctx)
        R = Relief(x.shape)
        wrist = ss(56.0, 54.0, y) * ss(24.0, 26.0, y)
        R.lace(s_arc + 40.0, 51.0 - y, 5.8, 21, gate=wrist, px=px)
        vc = 34.0 + 1.6 * np.sin(s_arc * .09 + .4)
        R.seam(s_arc + 40.0, y - vc, 23, 0.0, 140.0, gate=wrist, px=px)
        a, gloss, depth = apply_relief(ctx, a, gloss, depth, R, metal=False)
        flank = ss(.45, .75, np.abs(ctx.N[..., 0])); sgn = np.where(x >= 0, 1.0, -1.0)
        zc = (M.grip_back(y) + M.grip_front(y)) / 2; hd = (M.grip_front(y) - M.grip_back(y)) / 2
        zn = sgn * (z - zc) / np.maximum(.6 * hd, 1.0) * GP['hz']                       # across the flank, normalised to the panel
        sd, arc, per = rrect_arc(zn, y, -GP['hz'], GP['hz'], GP['y0'], GP['y1'], GP['r'])
        # roses sit on smooth islands in the checkering
        isl = np.full(x.shape, 1e3, F32)
        for ry, dz, rr, turn in ROSES:
            zr = sgn * (z - ((M.grip_back(ry) + M.grip_front(ry)) / 2 + dz))
            isl = np.minimum(isl, (np.hypot(zr / (rr * 1.6), (y - ry + rr * .7) / (rr * 2.3)) - 1.0) * rr * 1.8)
        chk = ss(.3, -.6, sd + 1.6) * ss(-.3, .5, isl) * flank
        # checkering: two sets of fine V grooves at +-30 deg to the grip's axis; the diamonds between rubbed and oiled
        cph, sph = np.cos(np.radians(30)), np.sin(np.radians(30)); pitch = 1.25
        e1 = np.abs(((zn * cph + y * sph) / pitch) % 1.0 - .5) * pitch; e2 = np.abs(((-zn * cph + y * sph) / pitch) % 1.0 - .5) * pitch
        g1 = ss(.3, .1, .5 * pitch - e1); g2 = ss(.3, .1, .5 * pitch - e2); grooves = np.maximum(g1, g2) * chk
        tops = (1 - np.maximum(ss(.6, .2, .5 * pitch - e1), ss(.6, .2, .5 * pitch - e2))) * chk
        a = mix(a, WOOD_DEEP * .35, .8 * grooves); a = mix(a, WOOD_LIT * .7, .22 * tops)
        gloss = mix_s(gloss, .22, grooves); depth = depth - .16 * grooves * 1.0
        # the border: a thin silver lace edging outside a carved line, and a carved line round each island
        R2 = Relief(x.shape)
        R2.lace(arc, sd + 1.0, 3.0, 25, gate=flank * ss(-2.0, -1.4, sd) * ss(3.2, 2.6, sd), px=px)
        R2.raise_(np.where(flank > .5, .42 - np.abs(sd + 1.2), -1e3), .3, .9, form=.3, px=px)
        a, gloss, depth = apply_relief(ctx, a, gloss, depth, R2)
        a = mix(a, WOOD_DEEP * .3, .8 * ss(.32, .1, np.abs(isl)) * flank * ss(.3, -.6, sd + 1.6))
        # dried roses inlaid in both sides of the grip
        for k, (ry, dz, rr, turn) in enumerate(ROSES):
            zc0 = (M.grip_back(ry) + M.grip_front(ry)) / 2 + dz
            uu, vv = sgn * (z - zc0), y - ry
            if not np.any((np.abs(uu) < rr * 3.2) & (np.abs(vv) < rr * 3.6) & (flank > .1)): continue
            cov, tone, edge, leaf, rib = rose_layers(uu, vv, rr, turn + (0 if sgn.mean() > 0 else 1.3), k)
            cov = cov * flank; lc = ss(-px, px, leaf) * flank * (1 - cov)
            rcol = mix(ROSE_DEEP, mix(ROSE, ROSE_LIT, ss(.7, 1.0, tone)), tone); rcol = mix(rcol, ROSE_DEEP * .6, .8 * edge)
            rcol = rcol * (.85 + .3 * fbm(ctx.P * .6, 2, seed=40 + k))[..., None]
            seam_ = ss(.5, 0, np.abs(np.hypot(uu, vv) - rr)) * flank * .6
            a = mix(a, rcol, cov); gloss = mix_s(gloss, .34, cov); depth = depth + .12 * cov * (1 - edge) - .12 * cov * edge
            sil, sg, _, _ = tarnished_silver(ctx, 60 + k)
            a = mix(a, mix(sil, TARNISH, .35 * rib), lc); gloss = mix_s(gloss, sg, lc); depth = depth + .1 * lc - .08 * rib * lc
            a = mix(a, WOOD_DEEP * .5, seam_ * (1 - cov) * (1 - lc))
    elif name.startswith('fe'):
        flank = ss(.5, .8, np.abs(ctx.N[..., 0])); sgn = np.where(x >= 0, 1.0, -1.0)
        f = M.FCAM; A, B = f['a'] + f['ring'], f['b'] + f['ring']
        dd, tt = ellipse_coords(z, y, f['z'], f['y'], A, B)
        yb = M.fe_bot(z); span = ss(M.FE_Z[0] + 3.0, M.FE_Z[0] + 7.0, z) * ss(M.FE_Z[1] - 8.0, M.FE_Z[1] - 13.0, z) * flank
        top_w = (M.FE_TOP - 3.2) - y; bot_w = y - (yb + 3.4)
        # carved eyelet lace in the walnut between the edgings, kept clear of the medallion's ruffle
        Rw = Relief(x.shape)
        field = span * ss(-.2, .6, top_w - 4.4) * ss(-.2, .6, bot_w - 4.4) * ss(5.6, 6.6, dd)
        u_ = sgn * z; v_ = y
        rim, hole = broderie(u_, v_ - M.FCAM['y'], 8.4, 7.4, 2.3)
        Rw.raise_(np.where(field > .5, rim, -1e3), .3, .8, form=.2, px=px)
        Rw.cut = np.maximum(Rw.cut, (.9 * hole * field).astype(F32)); Rw.h -= (.25 * hole * field).astype(F32)
        a, gloss, depth = wood_relief(a, gloss, depth, Rw)
        # silver lace edgings along the top and the bottom of each flank, scallops toward the middle
        R = Relief(x.shape)
        R.lace(z, top_w, 3.6, 81, gate=span * ss(-.3, .3, top_w + .5) * ss(6.0, 5.0, top_w), px=px)
        R.lace(z, bot_w, 3.6, 82, gate=span * ss(-.3, .3, bot_w + .5) * ss(6.0, 5.0, bot_w), px=px)
        n = int(round(2 * np.pi * (A + B) / 2 / 4.2))
        R.lace(tt * n * 4.2, dd - .1, 4.2, 83, gate=flank * ss(-.4, .4, dd) * ss(6.4, 5.4, dd), px=px)
        a, gloss, depth = apply_relief(ctx, a, gloss, depth, R)
        a = mix(a, SOOT, .6 * ss(-.4, .3, dd) * ss(6.2, 5.2, dd) * flank * (1 - R.cover))
    return a, gloss, depth


# ============================================================================================ silver fittings
def paint_silver(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    a, gloss, depth, t = tarnished_silver(ctx)
    name = ctx.chart.name
    if name.startswith(('bezel', 'pbezel', 'fbezel')):
        if name.startswith('bezel'): c = M.CAMEO; cz = c['z']
        elif name.startswith('pbezel'): c = M.PCAM; cz = M.pcam_z(1.0 if x.mean() > 0 else -1.0)
        else: c = M.FCAM; cz = c['z']
        d, tt = ellipse_coords(z, y, cz, c['y'], c['a'], c['b']); k = c['ring'] / 3.6
        face = ss(.6, .85, np.abs(ctx.N[..., 0]))
        pitch = 2.4 * max(k, .75); n = int(round(2 * np.pi * (c['a'] + c['b']) / 2 / pitch)); ph = (tt * n) % 1.0
        bead = ss(.95, .6, np.hypot((ph - .5) * pitch, d - 1.9 * k) / (.95 * k)) * face
        groove = ss(.35, .1, np.abs(d - .45 * k)) * face
        a = mix(a, SILVER_LIT, .45 * bead * ss(.5, 1, bead)); a = mix(a, TARNISH, .75 * groove + .5 * face * (1 - bead) * ss(1.0 * k, 2.6 * k, d) * ss(3.4 * k, 2.8 * k, d))
        depth = depth + .35 * bead - .15 * groove
    elif name.startswith(('bandb', 'bandm')):
        # a lace band round the barrel: a beaded centre line and scallops hanging toward the middle of the barrel
        zz, sarc, phi, s = barrel_coords(ctx); px = px_of(ctx)
        z0, z1 = M.BAND_B if name.startswith('bandb') else M.BAND_M
        R = Relief(x.shape); body = ss(z0 + .6, z0 + 1.2, zz) * ss(z1 - .6, z1 - 1.2, zz)
        w = (zz - (z0 + 1.6)) if name.startswith('bandb') else ((z1 - 1.6) - zz)
        R.lace(sarc + 50.0, w, 3.4, 70 if name.startswith('bandb') else 71, gate=body, px=px)
        R.raise_(np.where(body > .5, bead_row(sarc + 50.0, 2 * np.pi * 16.0, (z1 - zz - 1.6) if name.startswith('bandb') else (zz - z0 - 1.6), 2.0, .62), -1e3),
                 .4, .95, form=.5, px=px)
        a, gloss, depth = apply_relief(ctx, a, gloss, depth, R)
        a = mix(a, TARNISH, .35 * (1 - R.cover) * body)
    elif name.startswith('hammer'):
        spur = ss(-18.0, -24.0, z) * ss(102.0, 106.0, y)
        k = np.floor((z * .7 + y * .7) / 1.6); ridge = np.abs(((z * .7 + y * .7) / 1.6) % 1.0 - .5)
        a = mix(a, TARNISH, .6 * spur * ss(.2, .05, ridge)); depth = depth - .12 * spur * ss(.2, .05, ridge)
    elif name.startswith('gcap'):
        a = mix(a, TARNISH, .12)
    return a, gloss, depth


def paint_cavity(ctx):
    a = np.broadcast_to(SOOT, ctx.P.shape).astype(F32).copy(); return a, np.full(ctx.P.shape[:2], .2, F32), np.zeros(ctx.P.shape[:2], F32)


PAINTERS = dict(rec=paint_rec, barrel=paint_barrel, wood=paint_wood, silver=paint_silver, porcelain=paint_porcelain, cavity=paint_cavity)


def paint(ctx):
    ctx.cvx = gaussian_filter(ctx.cvx.astype(F32), 1.3 * ctx.ss, mode='nearest')
    a, gloss, depth = PAINTERS[ctx.chart.material](ctx)
    return dict(albedo=np.clip(np.asarray(a, F32), 0, 1), smooth=np.clip(gloss, .05, .95).astype(F32), height=H(depth), metallic=metallic(ctx.chart))


# ============================================================================================ flat design check
def design_preview(path, scale=10):
    """Flat sketches before any bake: the three faces and the right action panel as painted (no lighting)."""
    from PIL import Image

    def img(a): return Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1])
    us = np.arange(-17, 17, 1 / scale, dtype=F32); vs = np.arange(-23, 23, 1 / scale, dtype=F32); U, V = np.meshgrid(us, vs)
    tiles = []
    for var in ('hollow', 'glass', 'sleep'):
        a, g, h = face_layers(U, V, var)
        out = ss(1.0, 1.02, np.sqrt((U / 15.5) ** 2 + (V / 21.0) ** 2)); a = mix(a, np.array([.1, .1, .1], F32), out)
        shade = 1 + 1.5 * np.gradient(gaussian_filter(h, 2), axis=1)
        tiles.append(img(a * np.clip(shade, .6, 1.4)[..., None]))
    W = sum(t.width for t in tiles) + 40; Hh = max(t.height for t in tiles)
    sheet = Image.new('RGB', (W, Hh), (20, 20, 22)); xo = 0
    for t in tiles: sheet.paste(t, (xo, 0)); xo += t.width + 20
    sheet.save(path); return path


if __name__ == '__main__':
    import sys
    print(design_preview(sys.argv[1]))
