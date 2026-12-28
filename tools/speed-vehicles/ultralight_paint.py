"""ULTRALIGHT finishes: hand-painted punk on a home-built drone. No text, numbers or logos anywhere.

Bone-white pod with a black-and-bone jaw on the beak and a pink lightning stripe on the drilled panels, hot-pink
powder-coated roll cage chipped to bare steel, soot-black spine with painted bone vertebrae, moth-wing membrane with
veins, banding and eye spots, rusty skids, oxblood quilted seat with pink stitching.
Heights are metres; ctx.P is millimetres in the chart's model frame.
"""
import numpy as np

from vkit import kit  # noqa: F401  (puts fine on sys.path)
from fine import noise
from fine.paint_dt11 import edge_wear, scratches, sd_polygon, crevice
import ultralight_model as M

# material: (sRGB base, smoothness, metallic)
FINISH = {
    'bone': ('#D3C6A8', .36, 0.0),
    'tread': ('#6E7275', .52, 1.0),
    'cage': ('#D02C74', .56, 0.0),
    'rust': ('#6A3A22', .26, 0.0),
    'seat': ('#3B1D21', .34, 0.0),
    'soot': ('#222327', .40, 0.0),
    'steel': ('#A3ABAE', .62, 1.0),
    'gunmetal': ('#454C51', .52, 1.0),
    'membrane': ('#C9BB98', .22, 0.0),
    'vein': ('#2B2320', .30, 0.0),
    'duct': ('#26272B', .42, 0.0),
    'blade': ('#18181A', .55, 0.0),
    'glow': ('#C8FF3A', .70, 0.0),
    'glowpink': ('#FF3A9A', .70, 0.0),
}
PINK, VOLT = noise.srgb('#E2347F'), noise.srgb('#C8FF3A')
BONE, BLACK, PRIMER = noise.srgb('#DDD1B4'), noise.srgb('#141315'), noise.srgb('#3B302A')
STEEL = noise.srgb('#9EA6A8')
KEEL_Z = [420, 720, 950, 1110, 1185]
KEEL_CY = [290, 318, 346, 384, 402]
KEEL_B = [148, 128, 98, 54, 1.2]


def ink(colour, tone, mask):
    a = np.clip(mask, 0, 1)[..., None]
    tone = noise.srgb(tone) if isinstance(tone, str) else tone
    return colour * (1 - a) + tone * a


def tri(x):
    return np.abs(2 * (x - np.floor(x + .5)))


def grime(ctx, p, strength=1.0, seed=3):
    """Soot settled in crevices and occluded parts, streaked downward."""
    streak = noise.fbm(p * np.array([.018, .0035, .018]), 3, seed=seed)
    occl = 1 - ctx.ao
    g = np.clip(occl * 1.25 + noise.smoothstep(.55, .85, streak) * .35 + crevice(ctx) * .45, 0, 1) * strength
    return g


def paint(ctx):
    c = ctx.chart
    mat = c.material
    p = ctx.P.astype(np.float32)
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    tone, gloss, metal = FINISH[mat]
    base = noise.srgb(tone)
    mottle = noise.fbm(p * .006, 4, seed=11)
    fleck = noise.value(p * .9, 23)
    colour = base * (.92 + .16 * (mottle - .5) + .05 * (fleck - .5))[..., None]
    smooth = np.full(x.shape, gloss, np.float32) + .06 * (mottle - .5)
    height = np.zeros(x.shape, np.float32) + .00012 * (fleck - .5)
    wear = edge_wear(ctx, .06, .16, .012, 40)
    slot = c.group
    name = c.name

    if mat == 'bone':
        chips = noise.smoothstep(.62, .70, noise.fbm(p * .045, 3, seed=7)) * noise.smoothstep(.04, .12, ctx.cvx + .03)
        if name.startswith('keel'):
            # Jaw on the beak: a lens-shaped grin along each side of the nose, black outline, oxblood throat,
            # bone teeth hanging from the upper lip and rising from the lower one.
            cy = np.interp(z, KEEL_Z, KEEL_CY); b = np.interp(z, KEEL_Z, KEEL_B)
            u = np.clip((z - 640) / (1135 - 640), 0, 1)
            opening = np.sin(np.pi * u) ** .65 * (z > 640) * (z < 1135)
            half = .62 * b * opening
            centre = cy - .05 * b + .32 * b * (1 - u) ** 3
            off = y - centre
            side = noise.smoothstep(.30, .50, np.abs(ctx.N[..., 0]))
            inside = noise.smoothstep(half + 1.5, half - 1.5, np.abs(off)) * side
            outline = noise.smoothstep(half + 9, half + 6, np.abs(off)) * side * noise.smoothstep(0, .02, opening)
            L = .78 * half
            upper = (centre + half - y) < L * (1 - tri(z / 44.0)) * 1.0
            lower = (y - (centre - half)) < L * (1 - tri(z / 44.0 + .5)) * .85
            teeth = inside * (upper | lower)
            throat = noise.mix(noise.srgb('#3A0A12'), BLACK, noise.smoothstep(0, .6, 1 - np.abs(off) / np.maximum(half, 1)))
            colour = ink(colour, BLACK, outline)
            colour = ink(colour, throat, inside)
            colour = ink(colour, BONE * 1.06, teeth)
            colour = ink(colour, BLACK * 0 + noise.srgb('#2A1F1A'), teeth * noise.smoothstep(.75, .95, tri(z / 44.0)) * .5)
            smooth = smooth + .2 * outline + .15 * inside
            # Gunner's eye above the corner of the mouth: a black-rimmed pink eye with a bone pupil slit.
            ez, ey = 760, np.interp(760, KEEL_Z, KEEL_CY) + 52
            de = np.hypot((z - ez) / 1.4, y - ey)
            eye = side * noise.smoothstep(30, 27, de)
            colour = ink(colour, BLACK, eye)
            colour = ink(colour, PINK, side * noise.smoothstep(23, 20, de))
            colour = ink(colour, BLACK, side * noise.smoothstep(5, 3, np.abs(z - ez - 4)) * noise.smoothstep(19, 16, de))
            # Soot belly fading up the sides.
            belly = noise.smoothstep(170, 40, y) * (.55 + .45 * noise.fbm(p * .01, 3, seed=5))
            colour = ink(colour, PRIMER * .55, belly * .85)
        if name.startswith('panel'):
            # A jagged pink lightning stripe along each drilled panel, outlined in black.
            k = (z + 460) / 1360
            wob = 760 + 80 * (tri(k * 5.0) - .5) * 2 - 60 * k
            d = np.abs(y - wob)
            colour = ink(colour, BLACK, noise.smoothstep(48, 40, d) * noise.smoothstep(-470, -420, z))
            colour = ink(colour, PINK, noise.smoothstep(36, 30, d) * noise.smoothstep(-460, -410, z))
            # Rivet row along the bottom and the rear edge.
            rv = (np.abs(y - 468) < 14) | (np.abs(z + 430) < 14)
            along = np.where(np.abs(y - 468) < 14, z, y)
            dot = np.hypot(np.where(np.abs(y - 468) < 14, y - 468, z + 430), (along - np.round(along / 70) * 70))
            rivet = noise.smoothstep(9, 6, dot) * rv
            height = height + .0012 * rivet
            colour = ink(colour, noise.srgb('#7B6E5C'), rivet * .7)
            # Black spatter.
            spat = noise.smoothstep(.83, .86, noise.value(p * .07, 61)) * noise.smoothstep(.5, .7, noise.fbm(p * .01, 2, seed=62))
            colour = ink(colour, BLACK, spat * .9)
        if name.startswith('fin'):
            v = (y - 1975) / np.cos(np.radians(38))
            tip = noise.smoothstep(390, 420, v)
            colour = ink(colour, PINK, tip)
            stripes = noise.smoothstep(.45, .55, tri((z + y) / 130.0)) * (1 - tip)
            colour = ink(colour, BLACK, stripes * .85)
        if name.startswith('spike'):
            colour = ink(colour, BONE * 1.05, 1.0)
        colour = ink(colour, PRIMER, chips * .85)
        height = height - .0006 * chips
        colour = colour * (1 - .55 * grime(ctx, p))[..., None]

    elif mat == 'cage':
        chip = noise.smoothstep(.66, .72, noise.fbm(p * .05, 3, seed=19))
        scuff = scratches(p * .25, .6, 31)
        colour = ink(colour, STEEL * .9, chip * .9 + scuff * .5)
        smooth = smooth + .15 * chip
        height = height - .0004 * chip
        colour = colour * (1 - .35 * grime(ctx, p, .8))[..., None]

    elif mat in ('soot', 'duct'):
        rub = np.clip(wear * 1.2 + scratches(p * .3, .5, 44) * .5, 0, 1)
        colour = ink(colour, noise.srgb('#5B6064'), rub * .8)
        smooth = smooth + .12 * rub
        if name.startswith('spine'):
            # Painted bone vertebrae down the spine's back.
            top = noise.smoothstep(.55, .85, ctx.N[..., 1])
            seg = (z + 2400) / 150.0
            chevron = np.abs(x) * .9 + (seg - np.floor(seg)) * 150
            vert = noise.smoothstep(40, 28, np.abs(chevron - 75)) * noise.smoothstep(60, 50, np.abs(x)) * top
            vert *= noise.smoothstep(-2250, -2150, z) * noise.smoothstep(1350, 1250, z)
            colour = ink(colour, BONE, vert * .95)
        if mat == 'duct' and name.startswith('ductring'):
            lip = noise.smoothstep(60, 80, y)
            colour = ink(colour, PINK, lip * (1 - .7 * noise.smoothstep(.6, .75, noise.fbm(p * .04, 3, seed=8))))
            band = noise.smoothstep(14, 9, np.abs(y + 60)) * noise.smoothstep(598, 606, np.hypot(x, z))
            colour = ink(colour, BONE, band)
        colour = colour * (1 - .45 * grime(ctx, p))[..., None]

    elif mat == 'rust':
        r = noise.fbm(p * .03, 4, seed=13)
        pits = noise.smoothstep(.6, .75, noise.value(p * .5, 14))
        colour = noise.ramp(r, [(0, noise.srgb('#2C1A12')), (.45, noise.srgb('#6B381C')), (.7, noise.srgb('#9A5428')), (1, noise.srgb('#C1793A'))])
        colour = colour * (1 - .3 * pits)[..., None]
        colour = ink(colour, noise.srgb('#55595B'), wear * .6)
        height = height - .0005 * pits
        smooth = .2 + .1 * wear

    elif mat == 'seat':
        if name.startswith(('seatpan', 'seatback', 'bolster', 'backbolster')):
            s, t = ctx.S, ctx.T
            a = (s + t) / 60.0; b = (s - t) / 60.0
            cell = np.maximum(tri(a), tri(b))
            seam = noise.smoothstep(.86, .97, cell)
            puff = 1 - cell
            height = height + .0025 * puff
            colour = colour * (.85 + .3 * puff)[..., None]
            stitch = seam * noise.smoothstep(.2, .6, tri((s - t) / 6.0))
            colour = ink(colour, PINK * .9, stitch * .8)
        crease = noise.smoothstep(.6, .8, noise.fbm(p * .03, 3, seed=27))
        colour = ink(colour, noise.srgb('#6A3A3E'), crease * .3 + wear * .4)
        smooth = smooth + .1 * wear

    elif mat == 'tread':
        a = (x * .7 + z * .7) / 34.0; b = (x * .7 - z * .7) / 34.0
        ca, cb = a - np.round(a), b - np.round(b)
        lug = noise.smoothstep(.14, .09, np.abs(ca)) * noise.smoothstep(.3, .22, np.abs(cb))
        lug2 = noise.smoothstep(.14, .09, np.abs(cb + .5 - np.round(cb + .5))) * noise.smoothstep(.3, .22, np.abs(ca + .5 - np.round(ca + .5)))
        bump = np.maximum(lug, lug2)
        height = height + .0012 * bump
        worn = noise.smoothstep(.45, .7, noise.fbm(p * .01, 3, seed=33))
        colour = colour * (.75 + .35 * bump * worn)[..., None]
        colour = colour * (1 - .5 * grime(ctx, p))[..., None]
        smooth = smooth + .15 * bump * worn - .2 * (1 - worn)

    elif mat in ('steel', 'gunmetal'):
        brush = noise.value(p * np.array([.6, .6, .02]), 6)
        colour = colour * (.94 + .1 * (brush - .5))[..., None]
        colour = ink(colour, noise.srgb('#2A2624'), grime(ctx, p, .7) * .6)
        if name.startswith('barrel'):
            heat = noise.smoothstep(400, 620, z)
            colour = ink(colour, noise.srgb('#3E3550'), heat * .5)
            colour = ink(colour, BLACK, noise.smoothstep(590, 640, z) * .7)
        smooth = smooth + .08 * (brush - .5)

    elif mat == 'membrane':
        side = np.sign(x)
        xo = np.abs(x) / np.cos(np.radians(7))
        sd = sd_polygon(xo, z, np.asarray(M.WING, np.float32))
        inner = -sd
        # Scorched, tattered edge and growth bands parallel to it.
        colour = ink(colour, noise.srgb('#4A3B30'), noise.smoothstep(70, 10, inner) * (.6 + .4 * noise.fbm(p * .02, 3, seed=71)))
        # Growth bands: soft, wide and broken up, so they read as wing scales and not as wood grain.
        bands = noise.smoothstep(.40, .5, tri((inner + 90 * noise.fbm(p * .004, 3, seed=72)) / 260.0))
        bands *= noise.smoothstep(.35, .65, noise.fbm(p * .003, 2, seed=73))
        colour = colour * (1 - .09 * bands * noise.smoothstep(60, 200, inner))[..., None]
        # The pilot looks up at the underside, which sits in shade: lift it a little so the eye spots still read.
        colour = colour * (1 + .12 * noise.smoothstep(-.3, -.8, ctx.N[..., 1]))[..., None]
        # Dusty scale texture.
        scales = noise.value(np.stack([xo * .12, z * .12, y * 0], -1), 74)
        colour = colour * (.9 + .12 * scales)[..., None]
        # Eye spots: forewing and hindwing.
        for (ex, ez, r) in ((2420, 860, 270), (2600, -1200, 230)):
            d = np.hypot(xo - ex, z - ez) / r
            colour = ink(colour, BLACK, noise.smoothstep(1.0, .94, d))
            colour = ink(colour, PINK, noise.smoothstep(.86, .80, d))
            colour = ink(colour, BONE * 1.05, noise.smoothstep(.56, .50, d))
            colour = ink(colour, BLACK, noise.smoothstep(.27, .22, d))
            colour = ink(colour, noise.srgb('#F4F0E4'), noise.smoothstep(.12, .07, np.hypot(xo - ex + r * .12, z - ez - r * .12) / r))
        # Shadow stripe near the body and painted root veins.
        colour = ink(colour, noise.srgb('#5A4A3C'), noise.smoothstep(500, 150, xo) * .7)
        colour = colour * (1 - .3 * grime(ctx, p, .6))[..., None]
        height = height + .0003 * (scales - .5)

    elif mat == 'vein':
        colour = colour * (.85 + .3 * fleck)[..., None]

    elif mat == 'blade':
        r = np.hypot(x, z)
        colour = ink(colour, BONE, noise.smoothstep(415, 425, r))
        colour = ink(colour, PINK, noise.smoothstep(495, 505, r))
        colour = ink(colour, noise.srgb('#4D5054'), wear * .6)

    elif mat in ('glow', 'glowpink'):
        colour = base * np.ones_like(colour)
        smooth = np.full(x.shape, .7, np.float32)

    return dict(albedo=np.clip(colour, 0, 1), smooth=np.clip(smooth, .02, .95), height=height, metallic=metal)
