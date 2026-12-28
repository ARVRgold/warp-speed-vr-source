"""DOUBLETAP paint: the gun of a punk band's drummer, built like the drum kit he played to death (original work).

The receiver, handguard and red-dot hood are drum shells in an oxblood sparkle-lacquer wrap: metal flakes of three sizes
whose density drifts across the shell, most a brighter red, a few hot gold or silver, each with its own gloss so they
catch the light at one angle and not another, under a clear coat that has yellowed and clouded in patches. The lacquer
crazes only where a drum shell does: fine cracks running round the shell beside the hoops and lugs, a few long ones at
impact spots, large intact areas between. It is chipped to black where a gun gets knocked: edges and corners, round the
hoops and lugs, the strike side of the handguard. Chrome hoops, lugs, claws and the rail are aged: a dark mirror under
haze, pitted, rust-spotted, dull where hands work it. The lower is black steel chipped bright on its edges; the bolt and
its head show through the ejection port. The muzzle is a cymbal-stand top made into a brake: chrome sleeve, red felts,
a sooted ported seat and a wing nut. A pair of hickory drumsticks lie in the handguard flanks, chewed from rimshots and
taped; the grip is black polymer with drumstick-wood panels. The stock sleeve is wound in gaffer tape; the butt is a
cut-down lacquered kick-drum hoop with a sparkle inlay, two chrome claws and a felt shoulder strip. The magazine wears
coated drum-head film, scuffed matte, stick-marked and worn through to the clear film; worn through into each flank are
two overlapping beater rings, the double kick, the gun's emblem. No lettering, digits, logos, maker badges, tally marks
or barcode-like rows anywhere.
"""
import numpy as np
from scipy.ndimage import gaussian_filter

from fine.noise import fbm, mix, ridged, smoothstep as ss, srgb, value, cells, ramp, warp
from . import hyper2_model as M
from . import hyper2_datums as D

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot) for slot in M.SLOTS)

# sparkle wrap
OXB = srgb('#4c0b14')
OXB_DEEP = srgb('#2c060c')
OXB_LIGHT = srgb('#74202a')
FLAKE_HI = srgb('#b8434f')
FLAKE_SIL = srgb('#d8c9c6')
UNDER = srgb('#0e0c0c')
CRACK = srgb('#1a0508')
# metals
CHROME = srgb('#c9ccd0')
CHROME_HOT = srgb('#f2f4f6')
CHROME_BODY = srgb('#4c5055')
CHROME_CLOUD = srgb('#6a6d70')
CHROME_DARK = srgb('#4f5357')
BLACK_STEEL = srgb('#1b1c1e')
STEEL_EDGE = srgb('#77797c')
RUST_D = srgb('#3a1e12')
RUST = srgb('#6e3518')
RUST_L = srgb('#9a5a2a')
SOOT = srgb('#121110')
GRIME = srgb('#2e2924')
# wood, tape, felt, film
HICKORY = srgb('#c8a777')
HICKORY_D = srgb('#9c7a4e')
RAW_WOOD = srgb('#e1c99c')
WALNUT = srgb('#2e1a10')
WALNUT_L = srgb('#4a2d1b')
GAFFER = srgb('#26272a')
GAFFER_D = srgb('#121314')
GAFFER_SHINE = srgb('#4c4e52')
FELT = srgb('#5d5650')
FELT_D = srgb('#3c3631')
FILM = srgb('#d9d3c2')
FILM_YEL = srgb('#bfae86')
FILM_GREY = srgb('#77736b')
POLY = srgb('#141415')
POLY_WORN = srgb('#2b2b2c')


def metallic(chart):
    m = chart.material
    if m == 'steel' and chart.name.startswith(('housing', 'well', 'lip', 'guard')): return .08   # painted black: a dielectric, its wear shows in the albedo
    if m in ('chrome', 'key', 'wing'): return .95
    if m == 'boltsteel': return .35
    if m in ('steel', 'barrel', 'muzzle', 'keysteel'): return .5
    if m in ('cavity', 'rec_in', 'soot'): return .2
    return 0.          # sparkle wrap (lacquer over plastic), wood, tape, felt, film, polymer


def H(d): return (np.asarray(d, np.float32) * .001).astype(np.float32)


def face_uv(P, N):
    """2D paint coordinates per face: flanks (z, y), tops/bottoms (z, x), ends (x, y); kind 0 flank, 1 top/bottom, 2 end."""
    x, y, z = np.moveaxis(P, -1, 0); ax, ay, az = np.abs(N[..., 0]), np.abs(N[..., 1]), np.abs(N[..., 2])
    kind = np.where((ax >= ay) & (ax >= az), 0, np.where(ay >= az, 1, 2))
    u = np.where(kind == 2, x, z); v = np.where(kind == 1, x, y)
    return u, v, kind


def stress_map(P, N, cvx, nm, seed):
    """Where lacquer and film crack and chip on a drum-kit gun: round each shell's own hoop ends, at its lugs, on the
    handguard's strike side, a few impact spots inside those zones; a calm centre panel elsewhere.
    Returns dict(stress, near_hoop, near_lug, strike, imp, zone, calm), all 0..1."""
    x, y, z = np.moveaxis(P, -1, 0)
    ends = M.HOOD_Z if nm.startswith('hood') else M.HG_Z if nm.startswith('hg') else M.REC_Z   # the hood's hoops stay on the hood
    dh = np.min(np.stack([np.abs(z - e) for e in ends]), 0)
    near_hoop = ss(30.0, 3.0, dh + 9.0 * (fbm(P * .04, 2, seed=seed) - .5))
    lugs = ((-44.0, -6.0), (198.0, 218.0)) if nm.startswith('rec') else (M.LUG_Z,) if nm.startswith('hg') else ()
    flank = ss(.3, .7, np.abs(N[..., 0]))
    if lugs:
        dl = np.min(np.stack([np.maximum(0, np.maximum(a - z, z - b)) for a, b in lugs]), 0)
        near_lug = ss(18.0, 0.0, dl + 5.0 * (fbm(P * .06, 2, seed=seed + 2) - .5)) * flank
    else:
        near_lug = np.zeros_like(z)
    strike = np.zeros_like(z)
    if nm.startswith('hg'):           # the drummer's strike side: right flank low and the front end of the handguard
        strike = np.clip(.8 * ss(0.0, 12.0, x) * ss(60.0, 35.0, y) + ss(395.0, 436.0, z), 0, 1)
    zone = np.clip(near_hoop + .8 * near_lug + .8 * strike, 0, 1)
    calm = 1 - ss(.05, .45, zone)
    edge = ss(.02, .08, cvx)
    imp = ss(.78, .84, fbm(P * .018, 3, seed=seed + 1)) * ss(.25, .6, zone)   # impact spots only inside the zones
    stress = np.clip(.9 * near_hoop + .7 * near_lug + .7 * strike + edge * (.12 + .5 * zone) + imp, 0, 1)
    return dict(stress=stress, near_hoop=near_hoop, near_lug=near_lug, strike=strike, imp=imp, zone=zone, calm=calm, edge=edge)


def craze_lines(P, N, stress, seed):
    """Directional lacquer crazing: a few long wandering cracks running round the shell beside the hoops and lugs, fanning
    at varied angles, and a couple running along it; broken into segments of varied length; only where `stress` is high."""
    x, y, z = np.moveaxis(P, -1, 0)
    u, v, kind = face_uv(P, N)
    th = 1.3 * (fbm(P * .012, 2, seed=seed + 5) - .5)                     # the crack direction fans across the zone
    zr = z * np.cos(th) + v * np.sin(th); vr = -z * np.sin(th) + v * np.cos(th)
    w = warp(np.stack([zr, vr, np.zeros_like(z)], -1), 3.0, .05, seed=seed)
    ring = ridged(np.stack([w[..., 0] * .075, w[..., 1] * .02, np.full_like(z, 1.3)], -1), 2, seed=seed + 1)
    along = ridged(np.stack([w[..., 0] * .014, w[..., 1] * .08, np.full_like(z, 4.1)], -1), 2, seed=seed + 2)
    breaks = ss(.42, .58, fbm(P * .045, 3, seed=seed + 3))
    c1 = ss(.9, .955, ring) * ss(.4, .8, stress) * breaks
    c2 = ss(.93, .97, along) * ss(.55, .9, stress) * ss(.45, .6, fbm(P * .03, 2, seed=seed + 4))
    return np.clip(c1 + c2, 0, 1)


def sparkle(P, N, seed, calm=0.0):
    """Metal-flake glitter under a clear coat: flakes of three sizes, their density drifting across the shell and halved in
    the calm panels so the deep lacquer shows between them, most a brighter red, rare hot gold or silver ones; per-flake
    gloss so some catch the light at one angle and not another."""
    u, v, kind = face_uv(P, N); uv = np.stack([u, v], -1)
    dens = ss(.3, .75, fbm(P * .02, 3, seed=seed)) * (1 - .5 * calm)       # density drifts over the shell
    flake = np.zeros(u.shape, np.float32); hot = np.zeros_like(flake); glint = np.zeros_like(flake)
    for k, (size, rad, frac) in enumerate(((1.1, .30, .3), (1.6, .26, .2), (2.4, .22, .1))):
        d, r, _ = cells(uv / size + 17.0 * k, seed=seed + 10 + k)
        fr = frac * (.4 + .9 * dens) * (1 - .5 * calm)
        on = ss(1 - fr, 1 - fr + .02, r)
        f = (1 - ss(rad, rad + .1, d)) * on
        flake = np.maximum(flake, f * (.45 + .55 * value(np.stack([r * 97.0, r * 31.0, np.full_like(r, k)], -1), seed + 20 + k)))
        hot = np.maximum(hot, f * ss(.988, .997, r))
        glint = np.maximum(glint, f * ss(.6, .9, value(np.stack([r * 53.0, r * 7.0, np.full_like(r, k + 9)], -1), seed + 30 + k)))
    return flake, hot, glint


def shell_paint(ctx, seed=11):
    c = ctx.chart; nm = c.name; P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0)
    cvx = gaussian_filter(ctx.cvx, 1.3 * ctx.ss); cav = 1 - ss(.5, .93, ctx.ao)
    # -- lacquer and glitter
    st = stress_map(P, N, cvx, nm, seed + 5)
    stress, near_hoop, near_lug, imp, calm = st['stress'], st['near_hoop'], st['near_lug'], st['imp'], st['calm']
    broad = fbm(P * .012, 3, seed=seed)
    base = mix(OXB_DEEP, OXB, ss(.25, .7, broad)); base = mix(base, OXB_LIGHT, .2 * ss(.55, .85, fbm(P * .03, 2, seed=seed + 1)))
    flake, hot, glint = sparkle(P, N, seed + 2, calm)
    a = mix(base, FLAKE_HI, .55 * flake)
    a = mix(a, mix(srgb('#e0b26a'), FLAKE_SIL, ss(.4, .6, value(P * .7, seed + 3))), .7 * hot)
    gloss = .55 + .3 * glint * flake + .1 * hot
    depth = .006 * flake
    # -- the clear coat: yellowed and clouded in patches, milky where it is thin
    cloud = ss(.45, .8, fbm(P * .022, 3, seed=seed + 4))
    a = a * (1 - .25 * cloud)[..., None] + srgb('#6b4a1c') * (.18 * cloud)[..., None]
    gloss = gloss - .2 * cloud
    # -- crazing at stress points only
    crack = craze_lines(P, N, stress, seed + 6)
    a = mix(a, srgb('#a88a74'), .8 * crack)                                # checked clear coat: pale hairlines catching light
    gloss = gloss - .2 * crack; depth = depth - .04 * crack
    # -- chips: edges and corners, round hoops and lugs, the strike side of the handguard; quiet panels between
    edge = ss(.02, .07, cvx)
    chipn = fbm(P * .1, 4, seed=seed + 7)
    knock = np.clip(edge * (.2 + .5 * st['zone']) + .6 * near_hoop + .5 * near_lug + .55 * st['strike'] + .7 * imp, 0, 1.2) - .25 * calm
    chip = ss(.83, .87, chipn + .42 * knock)
    rim = np.clip(ss(.78, .83, chipn + .42 * knock) - chip, 0, 1)
    a = mix(a, srgb('#2a2224'), .55 * rim)                                 # the torn wrap edge, dull grey-pink
    under = mix(UNDER, srgb('#2b2724'), .4 * value(P * .3, seed + 8))
    a = mix(a, under, chip)
    gloss = gloss * (1 - chip) + .3 * chip; depth = depth - .12 * chip + .03 * rim
    # -- dents where sticks landed (on the impact spots), cracks radiating from them
    dent = imp * ss(.86, .92, fbm(P * .018, 3, seed=seed + 6))
    depth = depth - .5 * dent
    # -- dirt in seams, crack lines and round the hoops; hand wear on the handguard belly
    grime = .5 * cav + .1 * crack + .3 * near_hoop * ss(.4, .7, fbm(P * .05, 2, seed=seed + 9)) + .2 * ss(.5, .85, fbm(P * .035, 3, seed=seed + 10))
    a = mix(a, GRIME, np.clip(grime, 0, .7))
    if nm.startswith('hg.'):
        hand = ss(30.0, 10.0, np.abs(z - D.SUPPORT[2])) * ss(70.0, 30.0, y)
        a = mix(a, a * 1.1 + .015, .35 * hand); gloss = gloss + .06 * hand
    return a, gloss, depth


# ================================================================================================ metals
def chrome_paint(ctx, seed=101, handled=0.0):
    """Aged chrome that still reads as chrome: bright mirror faces (metallic .95, smoothness ~.92) with a hot rubbed edge;
    cloudy tarnish, pitting, rust specks and brown bloom only in the recesses and where hands work it."""
    P = ctx.P; cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss); cav = 1 - ss(.5, .93, ctx.ao)
    hn = fbm(P * .03, 3, seed=seed)
    cloud = np.clip(.85 * cav + .6 * handled * ss(.35, .65, hn) + .18 * ss(.62, .85, hn), 0, 1)   # tarnish: recesses, hands, a few faint patches
    # flat chrome faces only mirror the studio's even horizon, so paint what a mirror shows: a dark reflected body
    # crossed by soft diagonal bright streaks (sky and soft box), then the hot rubbed edges below
    x, y, z = np.moveaxis(P, -1, 0)
    band = .5 + .5 * np.sin((y * .9 + z * .45 + x * .3) * .12 + 2.5 * fbm(P * .015, 2, seed=seed + 7))
    streak = ss(.55, .9, band)
    a = mix(CHROME_BODY, CHROME, .25 + .75 * streak)
    a = mix(a, CHROME_CLOUD, .8 * cloud)
    pit = ss(.86, .92, value(P * .9, seed + 1)) * ss(.45, .7, fbm(P * .05, 2, seed=seed + 2)) * ss(.15, .5, cloud)
    spot = ss(.94, .96, value(P * .35, seed + 3)) * ss(.5, .7, fbm(P * .07, 2, seed=seed + 4)) * ss(.2, .6, cloud)
    rn = fbm(P * .09, 3, seed=seed + 5)
    bloom = np.clip(.8 * cav * ss(.35, .65, rn), 0, 1)
    a = mix(a, srgb('#3a3631'), .7 * pit)
    a = mix(a, ramp(rn, [(0, RUST_D), (.5, RUST), (1, RUST_L)]), np.clip(.75 * bloom + .8 * spot, 0, 1))
    a = mix(a, GRIME, .4 * cav)
    edge = ss(.02, .08, cvx)
    a = mix(a, CHROME_HOT, .8 * edge * (1 - cloud))
    gloss = .93 - .35 * cloud - .4 * bloom - .35 * pit - .5 * spot + .03 * edge
    depth = -.06 * pit - .03 * spot + .02 * bloom * (rn - .5)
    return a, gloss, depth


def steel(ctx, tone, seed, rust=.3):
    P = ctx.P; cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss)
    brush = value(P * (1.0, 1.0, .03), seed); t = fbm(P * .03, 3, seed=seed + 1)
    cavity = 1 - ss(.5, .92, ctx.ao); edge = ss(.02, .08, cvx)
    a = tone * (.92 + .14 * brush)[..., None]
    a = mix(a, srgb('#0b0b0c'), .35 * cavity + .15 * t)
    rn = fbm(P * .07, 3, seed=seed + 5)
    a = mix(a, ramp(rn, [(0, RUST_D), (.55, RUST), (1, RUST_L)]), np.clip(rust * .8 * cavity * ss(.5, .7, rn), 0, 1))
    wear = edge * ss(.35, .55, fbm(P * .04, 3, seed=seed + 6))
    a = mix(a, STEEL_EDGE, .6 * wear)
    scr = ss(.82, .86, value(np.stack([P[..., 2] * .06, P[..., 1] * 1.4, P[..., 0] * 1.4], -1), seed + 3)) * ss(.5, .7, fbm(P * .05, 2, seed=seed + 4))
    a = mix(a, STEEL_EDGE * .8, .2 * scr)
    a = mix(a, GRIME, .25 * ss(.5, .85, fbm(P * .04, 2, seed=seed + 7)))
    gloss = .3 + .05 * brush + .22 * wear - .12 * cavity + .08 * scr
    depth = .006 * (brush - .5) - .02 * scr
    return a, gloss, depth


PORTS = (504.5, 520.5); PORT_R = 5.8


def muzzle_paint(ctx, seed=71):
    """The brake body (the cymbal seat): blued steel gone grey, two round ports each side ringed bright, soot blown
    forward out of them in fans, carbon caked round the felt."""
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0)
    a, gloss, depth = steel(ctx, srgb('#22252a'), seed, rust=.25)
    port = np.zeros(z.shape, np.float32); rimw = np.zeros(z.shape, np.float32); fan = np.zeros(z.shape, np.float32)
    for zc in PORTS:
        dz = z - zc; dy = y - D.BORE_Y; r = np.hypot(dy, dz) + 1e3 * (np.abs(x) < 8.0)
        port = np.maximum(port, 1 - ss(PORT_R - .3, PORT_R + .3, r)); rimw = np.maximum(rimw, ss(PORT_R - .8, PORT_R + .2, r) * (1 - ss(PORT_R + .3, PORT_R + 2.0, r)))
        fan = np.maximum(fan, ss(PORT_R + 9.0, PORT_R, r) * ss(-2.0, 4.0, dz) * (.6 + .4 * fbm(P * np.array([.3, .3, .08]), 2, seed=seed + 2)))
    soot = np.clip(.75 * fan + .45 * ss(.4, .7, fbm(P * np.array([.15, .15, .05]), 3, seed=seed + 1)) * ss(497.0, 503.0, z), 0, 1)
    a = mix(a, SOOT, soot); gloss = gloss * (1 - .6 * soot)
    a = mix(a, STEEL_EDGE * 1.2, .6 * rimw)
    a = mix(a, srgb('#050505'), port)
    gloss = gloss * (1 - port) + .1 * port + .2 * rimw; depth = depth - 1.6 * port + .1 * rimw
    return a, gloss, depth


def bolt_paint(ctx, seed=191):
    """The carrier seen through the ejection port: oily dark steel, bright machined edges, and on its right flank the
    round bolt body with its head, extractor claw and cam pin, so the port shows a working action, not a block."""
    P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0)
    a, gloss, depth = steel(ctx, srgb('#18191b'), seed, rust=.1)
    oil = ss(.5, .75, fbm(P * .05, 3, seed=seed + 1))
    a = a * (1 - .25 * oil)[..., None]; gloss = gloss + .3 * oil
    right = (N[..., 0] > .8).astype(np.float32)
    yc, rb = 65.0, 9.0                                                       # the bolt body, drawn as a lit cylinder
    t = np.clip((y - yc) / rb, -1, 1); body = right * (1 - ss(rb - .6, rb + .3, np.abs(y - yc))) * ss(120.0, 122.0, z)
    shade = np.sqrt(np.clip(1 - t * t, 0, 1)) * (.65 + .35 * t)
    cyl = srgb('#45484c') * (.3 + .8 * shade)[..., None]
    a = mix(a, cyl, body)
    head = right * ss(.6, 0.0, np.abs(z - 186.0) - .8) * (1 - ss(rb - .6, rb + .3, np.abs(y - yc)))   # the head's front ring
    a = mix(a, srgb('#0c0c0c'), .9 * head)
    claw = right * (1 - ss(.0, .6, np.abs(y - (yc + rb - 2.5)) - 2.0)) * (1 - ss(.0, .6, np.abs(z - 179.0) - 5.0))
    a = mix(a, srgb('#8c8f93'), .8 * claw)
    rp = np.hypot(y - yc, z - 150.0)
    pin = right * (1 - ss(3.2, 3.8, rp)) * body
    a = mix(a, srgb('#6a6d71') * (.6 + .5 * shade)[..., None], .9 * pin); a = mix(a, srgb('#0c0c0c'), .8 * right * ss(3.4, 3.8, rp) * (1 - ss(4.3, 4.8, rp)) * body)
    gloss = gloss + .2 * body * shade + .2 * claw + .2 * pin
    depth = depth + .3 * body * shade - .2 * head
    return a, gloss, depth


# ================================================================================================ wood, tape, felt, polymer
def grain(P, along, seed, pitch=1.6):
    """Wood grain: streaks along `along` (0 x, 1 y, 2 z) at >= 1.6 mm, with growth-ring waves."""
    q = np.stack([P[..., (along + 1) % 3], P[..., (along + 2) % 3], P[..., along] * .02], -1)
    w = fbm(np.stack([P[..., along] * .01, q[..., 0] * .05, q[..., 1] * .05], -1), 3, seed=seed)
    g = .5 + .5 * np.sin((q[..., 0] * .8 + q[..., 1] * .55) / pitch * 2.2 + 9 * w)
    return g, w


def stick_paint(ctx, seed=81):
    """Hickory drumsticks, chewed and splintered at the taper's shoulder from rimshots; a band of gaffer tape."""
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0)
    g, w = grain(P, 2, seed)
    a = mix(HICKORY, HICKORY_D, .35 * g + .25 * ss(.4, .8, w))
    z0, z1 = M.STICK['z']; shoulder = z1 - 62.0
    # rimshot chews: jagged gouges concentrated round the shoulder and on the outward face
    out = ss(.0, .6, np.abs(ctx.N[..., 0]))
    zone = np.exp(-((z - shoulder + 8.0) / 22.0) ** 2) * (.4 + .6 * out)
    gn = fbm(np.stack([z * .25, y * .9, x * .9], -1), 4, seed=seed + 1)
    gouge = ss(.55, .58, gn * .6 + .5 * zone)
    splinter = ss(.85, .9, value(np.stack([z * .08, y * 2.0, x * 2.0], -1), seed + 2)) * ss(.2, .5, zone)
    a = mix(a, RAW_WOOD, .8 * gouge); a = mix(a, HICKORY_D * .6, .5 * ss(.52, .55, gn * .6 + .5 * zone) * (1 - gouge))
    a = mix(a, RAW_WOOD * 1.05, .6 * splinter)
    a = mix(a, GRIME, .25 * ss(.5, .85, fbm(P * .05, 2, seed=seed + 3)) + .2 * (1 - ss(.5, .93, ctx.ao)))
    # the bead: polished darker from hits
    bead = ss(z1 - 18.0, z1 - 14.0, z)
    a = mix(a, HICKORY_D * .85, .4 * bead)
    gloss = .35 + .05 * g - .15 * gouge + .15 * bead
    depth = .02 * (g - .5) - .5 * gouge + .1 * splinter
    # one gaffer band round each stick
    band = ss(268.0, 269.5, z + 1.2 * (value(np.stack([y * .4, x * .4, np.zeros_like(x)], -1), seed + 4) - .5)) * \
        ss(287.5, 286.0, z + 1.2 * (value(np.stack([y * .4, x * .4, np.ones_like(x)], -1), seed + 5) - .5))
    if band.any():
        ta, tg, td = tape(P, seed + 6, along=2)
        a = mix(a, ta, band); gloss = gloss * (1 - band) + tg * band; depth = depth * (1 - band) + (td + .25) * band
    return a, gloss, depth


def tape(P, seed, along=2):
    """Charcoal gaffer tape: a visible cloth weave (warp along the tape, weft across), crinkle wrinkles, a satin sheen that
    streaks along the tape, grime."""
    q = P[..., along]; o1 = P[..., (along + 1) % 3]; o2 = P[..., (along + 2) % 3]; o = o1 + o2
    wv = .5 + .25 * np.sin(q * 2 * np.pi / 1.15) + .25 * np.sin(o * 2 * np.pi / 1.0)   # 1 mm cloth threads
    slub = value(np.stack([q * .4, o * 2.5, np.zeros_like(q)], -1), seed + 4)  # uneven threads
    wq = warp(np.stack([q, o, np.zeros_like(q)], -1), 2.0, .05, seed=seed + 6)
    wr = fbm(np.stack([wq[..., 0] * .06, wq[..., 1] * .2, np.full_like(q, 2.2)], -1), 2, seed=seed + 1)   # soft puckers, no hard lines
    wrinkle = .6 * ss(.58, .85, wr)
    sheen = ss(.45, .8, fbm(np.stack([q * .015, o * .08, np.zeros_like(q)], -1), 3, seed=seed + 2))
    a = GAFFER * (.82 + .2 * wv + .1 * slub)[..., None]
    a = mix(a, GAFFER_SHINE, .45 * sheen); a = mix(a, GAFFER_D, .55 * wrinkle)
    a = mix(a, GAFFER_SHINE * 1.2, .35 * ss(.6, .9, wr) * (1 - wrinkle))   # lit side of each crinkle
    a = mix(a, GRIME, .3 * ss(.5, .85, fbm(P * .04, 2, seed=seed + 3)))
    return a, .24 + .16 * sheen - .1 * wrinkle, .03 * (wv - .5) - .2 * wrinkle


def gaffer_paint(ctx, seed=91):
    """The stock sleeve wound in gaffer tape: 48 mm wraps round z with overlapping lifted edges and torn frayed ends."""
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0)
    a, gloss, depth = tape(P, seed, along=2)
    ang = np.arctan2(x, y - M.TUBE['y'])
    ph = (z - M.SLEEVE['z'][0]) / 46.0 + ang / (2 * np.pi) * 1.3     # wound on a spiral: the wraps cross the flank at a slant
    f = np.mod(ph, 1.0)
    lip = 1 - ss(0.0, .05, f)                       # the next wrap's edge lies over this one
    shadow = ss(.9, .995, f)
    wrap_id = np.floor(ph)
    tone = value(np.stack([wrap_id * 3.7, wrap_id * 1.3, np.zeros_like(wrap_id)], -1), seed + 8)
    a = a * (.85 + .25 * tone)[..., None]
    a = mix(a, GAFFER_SHINE * 1.4, .75 * lip); a = mix(a, srgb('#0d0d0d'), .8 * shadow)
    lift = ss(.45, .75, value(np.stack([wrap_id * 5.1, ang * 1.5, np.zeros_like(ang)], -1), seed + 9)) * ss(.78, .99, f)
    a = mix(a, srgb('#9a9387'), .7 * lift * ss(.88, .99, f))  # a lifted, curled edge shows its pale adhesive side
    a = mix(a, srgb('#2a2622'), .5 * lift * (1 - ss(.9, .99, f)))   # dirt caught under it
    gloss = gloss + .12 * lip - .1 * shadow
    depth = depth + .35 * f - .1 * shadow + .1 * lift
    # torn end and the bare (adhesive-dirty) sleeve showing where the last wrap tore off, front end
    tear = ss(-112.0, -118.0, z + 4.0 * (fbm(np.stack([ang * 3.0, y * .1, x * .1], -1), 3, seed=seed + 5) - .5))
    fray = (1 - ss(0.0, 2.0, np.abs(z + 115.0 - 4.0 * (fbm(np.stack([ang * 3.0, y * .1, x * .1], -1), 3, seed=seed + 5) - .5)))) * \
        ss(.5, .8, value(np.stack([ang * 40.0, z * .3, np.zeros_like(z)], -1), seed + 6))
    bare = 1 - tear
    a = mix(a, mix(srgb('#202022'), srgb('#4a463e'), .4 * ss(.4, .8, fbm(P * .1, 2, seed=seed + 7))), bare)
    a = mix(a, GAFFER * 1.4, .7 * fray)
    gloss = gloss * (1 - bare) + .4 * bare; depth = depth * (1 - bare) - .3 * bare + .2 * fray
    return a, gloss, depth


def grip_paint(ctx, seed=121):
    """Black polymer grip with drumstick-wood side panels (grain, splintered edges, a raised step)."""
    P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0); cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss)
    grainp = value(P * 1.2, seed)
    a = POLY * (.85 + .3 * grainp)[..., None]
    worn = ss(.015, .05, cvx); a = mix(a, POLY_WORN, .6 * worn)
    a = mix(a, GRIME, .3 * (1 - ss(.5, .93, ctx.ao)))
    gloss = .3 + .2 * worn; depth = .02 * (grainp - .5)
    # wood panels on the flanks: inside an inset of the grip's side, y -100..-14
    side = ss(.55, .75, np.abs(N[..., 0]))
    zb, zf = M.grip_back(y), M.grip_front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
    rag = 1.2 * (fbm(np.stack([y * .3, z * .3, x], -1), 3, seed=seed + 1) - .5)
    inz = ss(hd - 6.0, hd - 7.5, np.abs(z - zc) + rag)
    iny = ss(-104.0, -100.0, y + rag) * ss(-12.0, -16.0, y + rag)
    panel = side * inz * iny
    if panel.any():
        g, w = grain(P, 1, seed + 2, pitch=1.8)
        wood = mix(HICKORY * .72, HICKORY_D * .62, .45 * g + .3 * w)
        sp = ss(.62, .66, fbm(np.stack([y * .2, z * .6, x], -1), 3, seed=seed + 3)) * (1 - ss(.0, .6, inz * iny))
        wood = mix(wood, RAW_WOOD, .6 * sp)
        wood = mix(wood, GRIME, .25 + .2 * ss(.5, .8, fbm(P * .06, 2, seed=seed + 4)))
        a = mix(a, wood, panel); gloss = gloss * (1 - panel) + (.32 + .04 * g) * panel
        depth = depth + panel * (.4 + .03 * (g - .5)) - .25 * sp * panel
    return a, gloss, depth


def hoop_paint(ctx, seed=131):
    """The cut-down kick-drum hoop: lacquered dark wood, a sparkle inlay stripe on each side, chips; gaffer at its foot."""
    c = ctx.chart; P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0); cvx = gaussian_filter(ctx.cvx, 1.3 * ctx.ss)
    g, w = grain(P, 1, seed, pitch=2.0)
    a = mix(WALNUT, WALNUT_L, .45 * g + .3 * w)
    if c.material == 'hoopcut':                                            # the saw cut: raw end grain
        rings = .5 + .5 * np.sin(np.hypot(x * 1.0, (z - P[..., 2].mean()) * 1.0) * 1.4 + 3 * w)
        a = mix(RAW_WOOD * .85, HICKORY_D, .5 * rings); return a, .2 + 0 * x, .05 * rings
    edge = ss(.02, .07, cvx)
    # the inlay stripe on the side faces (|N.x| large): a band through the thickness
    rr = np.hypot(y - M.HOOP['cy'], z - M.HOOP['cz']) - M.HOOP['R']
    stripe = ss(.7, .85, np.abs(N[..., 0])) * (1 - ss(4.0, 5.0, np.abs(rr)))
    if stripe.any():
        sp, sg, sd = shell_paint(ctx, seed + 1)
        a = mix(a, sp, stripe)
    chip = edge * ss(.45, .5, fbm(P * .1, 4, seed=seed + 2))
    a = mix(a, RAW_WOOD * .7, .7 * chip)
    a = mix(a, GRIME, .3 * ss(.5, .85, fbm(P * .04, 2, seed=seed + 3)) + .3 * (1 - ss(.5, .93, ctx.ao)))
    gloss = .34 + .05 * g - .2 * chip
    depth = .02 * (g - .5) - .15 * chip
    if stripe.any(): gloss = gloss * (1 - stripe) + sg * stripe
    # gaffer round the foot where the strut meets it
    foot = ss(-20.0, -24.0, y + 2.0 * (value(np.stack([x * .3, z * .3, np.zeros_like(x)], -1), seed + 4) - .5))
    if foot.any():
        ta, tg, td = tape(P, seed + 5, along=1)
        a = mix(a, ta, foot); gloss = gloss * (1 - foot) + tg * foot; depth = depth * (1 - foot) + (td + .3) * foot
    return a, gloss, depth


def felt_paint(ctx, seed=141, red=False):
    P = ctx.P
    fuzz = value(P * 1.1, seed); f2 = fbm(P * .08, 3, seed=seed + 1)
    a = mix(FELT, FELT_D, .4 * fuzz + .3 * ss(.4, .8, f2))
    if red:                                                                  # cymbal felts: red, crushed and sooted at the brake
        a = mix(srgb('#6e1418'), srgb('#3c0b0d'), .4 * fuzz + .3 * ss(.4, .8, f2))
        a = mix(a, SOOT, .45 * ss(.4, .75, fbm(P * .12, 3, seed=seed + 3)))
    worn = ss(.55, .8, fbm(P * .05, 3, seed=seed + 2))                     # shoulder-worn flat and shiny with grime
    a = mix(a, GRIME * 1.2, .45 * worn)
    return a, .12 + .12 * worn, .06 * fuzz - .1 * worn


# ================================================================================================ the magazine: drum-head film and the double kick
RINGS = ((110.5, -82.0, 17.0, -2.2), (129.5, -79.0, 16.0, -.9))   # (z, y, r, strike angle) mm: two beater rings side by side, heavily overlapping (never stacked: a stack reads as a digit)


def double_kick(z, y, seed):
    """The emblem: two overlapping rings where two beaters wore through the head's white coating to the clear film.
    Returns (ring 0..1, burnished centre 0..1, ragged edge flecks 0..1)."""
    ring = np.zeros(z.shape, np.float32); centre = np.zeros(z.shape, np.float32); fleck = np.zeros(z.shape, np.float32)
    for k, (zc, yc, r, hit) in enumerate(RINGS):
        dz, dy = z - zc, y - yc; d = np.hypot(dz, dy); ang = np.arctan2(dy, dz)
        circ = np.stack([np.cos(ang) * 2.0, np.sin(ang) * 2.0, np.full_like(ang, k * 3.1)], -1)
        wob = 1.2 * (fbm(circ, 3, seed=seed + k) - .5)
        width = 2.2 + 4.2 * (.5 + .5 * np.cos(ang - hit)) ** 2 + 1.0 * fbm(circ * 1.7, 2, seed=seed + 5 + k)   # worn into a crescent on the strike side
        band = 1 - ss(width - 1.0, width + .6, np.abs(d - r + wob))
        worn = ss(.22, .4, fbm(np.stack([ang * 5.0, d * .3, np.full_like(d, k)], -1), 3, seed=seed + 10 + k))
        gap = ss(.25, .45, fbm(np.stack([np.cos(ang) * 1.5, np.sin(ang) * 1.5, np.full_like(ang, 7.0 + k)], -1), 2, seed=seed + 15 + k))   # broken where the beater skipped
        ring = np.maximum(ring, band * (.55 + .45 * worn) * (.35 + .65 * gap))
        centre = np.maximum(centre, 1 - ss(r * .3, r * .75, d))
        fleck = np.maximum(fleck, (1 - ss(width + .6, width + 3.5, np.abs(d - r + wob))) * ss(.72, .8, value(np.stack([ang * 25.0, d * .5, np.full_like(d, k)], -1), seed + 20 + k)))
    return ring, centre, fleck


def film_paint(ctx, seed=151):
    """Coated drum-head film: a fine white stipple coating, yellowed and grimy toward the bottom, worn matte in scuffed
    patches, short stick marks, the coating worn through to the clear film (the steel shows dark through it) at the
    edges and in the two beater rings. No cracks."""
    P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0); cvx = gaussian_filter(ctx.cvx, 1.3 * ctx.ss); cav = 1 - ss(.5, .93, ctx.ao)
    stip = value(P * 1.1, seed); mott = fbm(P * .05, 3, seed=seed + 1)
    a = FILM * (.94 + .08 * stip)[..., None]
    a = mix(a, FILM_YEL, .3 * ss(.4, .8, mott) + .3 * ss(-60.0, -135.0, y))
    gloss = .3 + .05 * stip; depth = .015 * stip
    scuff = ss(.55, .75, fbm(warp(P, 4.0, .05, seed=seed + 2) * .04, 4, seed=seed + 3))       # matte scuffed patches
    a = mix(a, a * .86 + srgb('#5a554c') * .1, .6 * scuff); gloss = gloss - .12 * scuff
    sm = ss(.86, .9, value(np.stack([(z + .6 * y) * .07, (y - .6 * z) * .45, x * .45], -1), seed + 4)) * ss(.5, .7, fbm(P * .05, 2, seed=seed + 5))
    a = mix(a, FILM_GREY * .7, .4 * sm * ss(60.0, 75.0, np.hypot(z - 120.0, y + 78.0)))   # stick marks, short and diagonal, off the emblem
    clear = srgb('#4a4a4b')                                                  # the clear film over dark steel
    edge = ss(.02, .07, cvx)
    worn = np.clip(edge * ss(.42, .48, fbm(P * .1, 4, seed=seed + 6)), 0, 1)
    flank = (np.abs(N[..., 0]) > .8).astype(np.float32)
    ring, centre, fleck = double_kick(z, y, seed + 7)
    ring *= flank; centre *= flank; fleck *= flank
    a = mix(a, a * .82 + .02, .45 * centre)                                  # beaten centres, greyed and burnished
    gloss = gloss + .15 * centre
    through = np.clip(np.maximum(worn, ring) + .3 * fleck, 0, 1)
    a = mix(a, clear * (.9 + .2 * stip)[..., None], through)
    gloss = gloss * (1 - through) + .62 * through; depth = depth - .1 * through
    a = mix(a, GRIME, np.clip(.45 * cav + .2 * ss(.5, .85, fbm(P * .04, 3, seed=seed + 8)), 0, .6))
    return a, gloss, depth


def key_paint(ctx, seed=161):
    a, gloss, depth = chrome_paint(ctx, seed)
    a = mix(a, srgb('#7d7a72'), .3)                                        # worn bright steel, not plated
    return a, gloss - .1, depth


def memory_lock(z, y):
    """Drum hardware on the housing flanks: a memory-lock clamp plate spanning the two cross pins (z -28 and 38, y 4), a
    hinge knuckle at its middle and a hex bolt head below it. Returns (plate 0..1, raised rim 0..1, knuckle 0..1, hex 0..1)."""
    zc, yc, hl, hh = 5.0, 4.0, 40.0, 7.5                                    # stadium round the pins
    dz = np.maximum(np.abs(z - zc) - (hl - hh), 0.0); d = np.hypot(dz, y - yc) - hh
    plate = 1 - ss(-.4, .4, d)
    rim = (1 - ss(.0, 1.1, np.abs(d + .9))) * plate
    knuckle = (1 - ss(3.0, 3.8, np.abs(z - zc))) * (1 - ss(hh + 1.5, hh + 2.3, np.abs(y - yc)))
    hz, hy = z - 22.0, y + 7.5                                               # hex bolt head under the plate
    ang = np.arctan2(hy, hz); rr = np.hypot(hz, hy) * np.cos(np.mod(ang, np.pi / 3) - np.pi / 6)
    hexh = 1 - ss(3.4, 3.9, rr)
    return plate, rim, knuckle, hexh


def reload_scratches(P, mpt, seed):
    """Crisp hairline scratches the way magazines go in: one per ~1.6 mm band across the gun, each tilted a little and of
    its own length, drawn box-filtered for the texel so they stay continuous lines; longest and densest at the lip."""
    x, y, z = np.moveaxis(P, -1, 0); px = float(max(mpt)); out = np.zeros_like(z)
    for k, (pitch, w) in enumerate(((1.6, .12), (2.7, .2))):
        u = z + x * .5                                                       # across the scratches (z on the flanks, x on the ends)
        band = np.floor(u / pitch + 7.3 * k)
        rnd = lambda j: value(np.stack([band * 1.37 + .5, band * .71 + j, np.full_like(u, 3.0 + k)], -1), seed + 10 * k + j)   # noqa: E731
        tilt = .25 * (rnd(1) - .5)
        uu = u + y * tilt
        bb = np.floor(uu / pitch + 7.3 * k); off = .2 + .6 * value(np.stack([bb * 1.37 + .5, bb * .71 + .5, np.full_like(u, 5.0 + k)], -1), seed + 10 * k + 4)
        dist = np.abs(np.mod(uu / pitch + 7.3 * k, 1.0) - off) * pitch
        line = np.clip((w + .5 * px - dist) / px, 0, 1) * min(1.0, 2.5 * w / px)
        top = M.LIP['y'][0] + 8.0 + 34.0 * value(np.stack([bb * .91 + .5, bb * 1.9 + .5, np.full_like(u, 8.0 + k)], -1), seed + 10 * k + 5)   # each scratch's own length up from the lip
        keep = ss(.57, .66, value(np.stack([bb * 2.3 + .5, bb * .37 + .5, np.full_like(u, 9.0 + k)], -1), seed + 10 * k + 6))
        bright = .35 + .65 * value(np.stack([bb * 3.1 + .5, bb * .53 + .5, np.full_like(u, 11.0 + k)], -1), seed + 10 * k + 7)
        out = np.maximum(out, line * keep * bright * ss(top, top - 4.0, y))
    out = out * ss(.3, .52, fbm(P * np.array([.035, .01, .035]), 3, seed=seed + 40))   # in a few clumps, never an even row
    return out


def lower_paint(ctx, seed=211):
    """The black lower: worn satin black paint over steel. Edge wear to grey steel on corners and the mag-well lip, reload
    scuffs clustered round the well mouth (vertical, the way magazines go in), hand polish on the grip side, grime in the
    seams, and a chrome memory-lock clamp plate on each housing flank (drum hardware, no marks)."""
    c = ctx.chart; nm = c.name; P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0)
    cvx = gaussian_filter(ctx.cvx, 1.3 * ctx.ss); cav = 1 - ss(.5, .93, ctx.ao)
    peel = fbm(P * .35, 2, seed=seed)                                        # orange-peel paint texture
    tone = fbm(P * .02, 3, seed=seed + 1)
    a = mix(srgb('#18191b'), srgb('#2a2b2e'), .5 * tone + .25 * peel)
    gloss = .42 + .06 * peel; depth = .006 * (peel - .5)
    n = fbm(P * .09, 4, seed=seed + 2)
    edge = ss(.015, .06, cvx)
    lipzone = ss(9.0, 1.0, np.abs(y - M.LIP['y'][0])) * ss(170.0, 158.0, z) * ss(70.0, 82.0, z)
    corner = ss(.06, .12, cvx)
    wear = np.clip(edge * ss(.3, .4, n + .35 * corner + .5 * lipzone), 0, 1)
    a = mix(a, srgb('#2c2d2e'), .6 * np.clip(edge * ss(.25, .36, n) - wear, 0, 1))   # paint thinning before it goes through
    a = mix(a, mix(srgb('#6e6f71'), srgb('#9b9a96'), .5 * ss(.5, .8, n)), wear)
    gloss = gloss + .3 * wear; depth = depth - .05 * wear
    # reload scuffs round the well mouth: long, roughly vertical, varied
    well_near = ss(26.0, 2.0, np.maximum(0, np.maximum(M.WELL['z'][0] - 6.0 - z, z - M.WELL['z'][1] - 6.0))) * ss(14.0, -30.0, y)
    scr = reload_scratches(P, ctx.mm_per_texel, seed + 4)
    scuff = np.clip(well_near * .5 * ss(.5, .8, fbm(P * np.array([.06, .015, .06]), 3, seed=seed + 6)), 0, 1)
    rubs = ss(.6, .8, fbm(warp(P, 4.0, .04, seed=seed + 9) * np.array([.03, .012, .03]), 3, seed=seed + 10))   # broad satin rubs
    a = mix(a, srgb('#3a3b3e'), .5 * rubs); gloss = gloss + .08 * rubs
    a = mix(a, srgb('#606164'), .55 * scuff); a = mix(a, srgb('#9a9a98'), .85 * scr * well_near); gloss = gloss + .15 * scuff; depth = depth - .02 * scr * well_near
    # hand polish where the grip hand sits: rear of the housing, low, both flanks
    gz = float(M.grip_back(-14.0)) + 18.0
    hand = ss(30.0, 6.0, np.abs(z - gz)) * ss(16.0, -12.0, y) * ss(.4, .8, np.abs(N[..., 0])) * ss(.3, .6, fbm(P * .05, 2, seed=seed + 7))
    a = mix(a, srgb('#4a4640'), .65 * hand); gloss = gloss + .2 * hand
    # grime in the seams and corners
    a = mix(a, GRIME * .8, np.clip(.7 * cav + .2 * ss(.55, .85, fbm(P * .04, 2, seed=seed + 8)), 0, .75))
    gloss = gloss - .15 * cav
    if nm.startswith('housing'):
        plate, rim, knuckle, hexh = memory_lock(z, y)
        flankside = ss(.6, .85, np.abs(N[..., 0]))
        plate, rim, knuckle, hexh = plate * flankside, rim * flankside, knuckle * flankside, hexh * flankside
        ca, cg, cd = chrome_paint(ctx, 103, handled=.6)
        ca = mix(ca, srgb('#4a4c4f'), .35)                                     # nickel-plated pressed steel, dulled
        a = mix(a, ca, plate); gloss = gloss * (1 - plate) + (cg - .1) * plate
        a = mix(a, ca * 1.25, .5 * rim); a = mix(a, srgb('#202122'), .55 * plate * (1 - ss(.0, .5, np.abs(np.abs(z - 5.0) - 3.4))))  # knuckle seams
        a = mix(a, ca * 1.1, .6 * knuckle * plate)
        a = mix(a, mix(srgb('#6c6d6f'), GRIME, .3 * cav), hexh)
        depth = depth + .35 * plate + .15 * rim + .35 * knuckle * plate + .5 * hexh
    return a, gloss, depth


# ================================================================================================ dispatch
def paint(ctx):
    c = ctx.chart; m = c.material; nm = c.name
    P = ctx.P; met = metallic(c)
    if m == 'shell': a, gloss, depth = shell_paint(ctx)
    elif m == 'chrome': a, gloss, depth = chrome_paint(ctx, 101 + sum(map(ord, nm.split('.')[0])) % 5)
    elif m == 'wing': a, gloss, depth = chrome_paint(ctx, 171, handled=.35)
    elif m == 'mfelt': a, gloss, depth = felt_paint(ctx, red=True)
    elif m == 'muzzle': a, gloss, depth = muzzle_paint(ctx)
    elif m == 'stick': a, gloss, depth = stick_paint(ctx)
    elif m == 'gaffer': a, gloss, depth = gaffer_paint(ctx)
    elif m == 'grip': a, gloss, depth = grip_paint(ctx)
    elif m in ('hoopwood', 'hoopcut'): a, gloss, depth = hoop_paint(ctx)
    elif m == 'felt': a, gloss, depth = felt_paint(ctx)
    elif m == 'film': a, gloss, depth = film_paint(ctx)
    elif m == 'key': a, gloss, depth = key_paint(ctx)
    elif m == 'barrel':
        a, gloss, depth = steel(ctx, BLACK_STEEL, 181, rust=.3)
        a = mix(a, SOOT, .4 * ss(440.0, 476.0, P[..., 2]))
    elif m in ('cavity', 'rec_in', 'hood_in'):
        a = np.broadcast_to(srgb('#0c0c0d') * (.5 if m == 'cavity' else 1.0), P.shape).copy()
        gloss = np.full(P.shape[:-1], .15 if m == 'hood_in' else .2, np.float32); depth = 0.0
    elif m == 'soot':
        a = np.broadcast_to(SOOT * .8, P.shape).copy(); gloss = np.full(P.shape[:-1], .1, np.float32); depth = 0.0
    elif m == 'boltsteel': a, gloss, depth = bolt_paint(ctx)
    elif m == 'keysteel':
        a, gloss, depth = steel(ctx, srgb('#3e4042'), 191, rust=.15)
    else:   # steel: lower, well, lip, guard, mount, tube, strut, end cap
        if nm.startswith(('housing', 'well', 'lip', 'guard')): a, gloss, depth = lower_paint(ctx)
        else: a, gloss, depth = steel(ctx, BLACK_STEEL, 201 + sum(map(ord, nm.split('.')[0])) % 7, rust=.35)
    assert np.isfinite(a).all() and np.isfinite(gloss).all() and np.isfinite(depth).all(), ('non-finite paint', nm)
    return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .06, .94 if m in ('chrome', 'wing', 'key') else .88), height=H(np.broadcast_to(np.asarray(depth, np.float32), P.shape[:-1])), metallic=met)
