"""WRECKER paint: a rifle cut from the last car standing in a dead county fair's demolition derby (original work).

Body steel (receiver, shroud, stock beam) wears two-tone house paint slapped on with a brush over grey primer: faded oxide
red above a wavering belt line, chalky sea-foam mint below, red drips run down over the mint. The steel under it is
re-hammered: dents, creases and hammer facets in the surface map. Each receiver flank patch (where a derby car's number
circle sits) carries a crude hand-painted cream roundel with a black ring and a five-point star, with drips; a smaller one
sits on the receiver top for the shooter. Long swipes of other cars' paint (pale yellow, white, rust brown) are scraped
along the flanks, crushed edges are flaked to bare steel, rust blooms in the dents and along bead-weld seams. The brake is
heat-blued and bronzed round its ports and sooted; the exhaust tip blued with a bronze lip. The bumper-bar fore-end is
chrome flaking to rust, wrapped in cut seat-belt webbing where the hand goes; the tow-hook loop is black forged steel;
the pad is a slab of tyre with its tread; the magazine is bare dented steel with a welded strap; the charging handle is a
black gear-shift knob; the grip is steering-wheel rubber; a sun-bleached blue prize rosette (no printing) hangs from the
sling loop. No lettering, digits, logos, tally marks or barcode-like rows anywhere.
"""
import numpy as np
from scipy.ndimage import gaussian_filter

from fine.noise import fbm, mix, ridged, smoothstep as ss, srgb, value, cells, ramp
from . import amr50_model as M
from . import amr50_datums as D

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot) for slot in M.SLOTS)

# house paint, primer, steel, rust
OXIDE = srgb('#6a281d')
OXIDE_FADE = srgb('#7e4639')
OXIDE_DARK = srgb('#4a1b14')
MINT = srgb('#7f9f8e')
MINT_FADE = srgb('#98ab9e')
MINT_DIRTY = srgb('#5c6e62')
PRIMER = srgb('#7a7c79')
PRIMER_DARK = srgb('#555755')
BARE = srgb('#6b6a66')
BARE_EDGE = srgb('#97948c')
RUST_D = srgb('#3a1e12')
RUST = srgb('#73391a')
RUST_L = srgb('#a1602b')
GRIME = srgb('#352f28')
DUST = srgb('#8a8170')
CHALK = srgb('#b9b2a6')
SOOT = srgb('#151312')
# scraped-on paint from other cars
SCR_YEL = srgb('#c9b978')
SCR_WHT = srgb('#dcd8cc')
SCR_BRN = srgb('#6f3c22')
# roundel
CREAM = srgb('#d4c9a4')
INK = srgb('#181615')
# metals
GUN_DARK = srgb('#111112')
STEEL_T = srgb('#2a2b2c')
STEEL_EDGE = srgb('#7a7b7c')
CHROME = srgb('#c9ccce')
CHROME_DULL = srgb('#8d9194')
STRAW = srgb('#b48a46')
BRONZE = srgb('#86562a')
PURPLE = srgb('#5a3a62')
BLUE = srgb('#2f4b7c')
BLUE_D = srgb('#1f2a44')
# soft goods
RUBBER = srgb('#151516')
RUBBER_WORN = srgb('#2c2c2d')
TYRE = srgb('#141414')
TYRE_WORN = srgb('#3a3936')
TYRE_DUST = srgb('#5a554c')
WEB = srgb('#4a5160')
WEB_FADE = srgb('#857f70')
ROS_BLUE = srgb('#6f93ab')
ROS_BLEACH = srgb('#c6cbc4')
ROS_CARD = srgb('#d5ccb0')
BAKELITE = srgb('#121110')


def metallic(chart):
    m = chart.material
    if m in ('steel', 'boltsteel', 'magbox', 'magsteel', 'barrel', 'weld', 'boltface'): return .45
    if m in ('chrome', 'shift'): return .7
    if m in ('brake', 'tip'): return .55
    if m == 'forged': return .35
    if m in ('cavity', 'rec_in', 'soot'): return .2
    return 0.          # body paint, rubber, tyre, rosette, ribbon, knob


def _hash(a, b, seed):
    return np.mod(np.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453, 1.0)


def dent_field(uv, seed, gate=.38, rad=.26):
    """r3: round dents as a smooth sum over the 3x3 neighbouring cells' feature points (no nearest-cell cut-off, so no
    straight lines along the Voronoi edges). uv in cell units; returns 0..~1.4."""
    i = np.floor(uv).astype(np.float64); f = uv - i; out = np.zeros(uv.shape[:-1], np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx = i[..., 0] + dx; cy = i[..., 1] + dy
            ox = _hash(cx, cy, seed); oy = _hash(cx, cy, seed + 1.3); r = _hash(cx, cy, seed + 2.7)
            d = np.hypot(dx + ox - f[..., 0], dy + oy - f[..., 1])
            out = out + (np.exp(-(d / rad) ** 2) * ss(gate, gate + .12, r) * (.6 + .8 * r)).astype(np.float32)
    return out


def H(d): return (np.asarray(d, np.float32) * .001).astype(np.float32)


def sd_star5(px, py, r, rf):
    """Signed distance to a five-point star pointing +y (Inigo Quilez's sdStar5), mm."""
    k1x, k1y = 0.809016994375, -0.587785252292; k2x, k2y = -k1x, k1y
    px = np.abs(px)
    d = np.maximum(k1x * px + k1y * py, 0) * 2; px = px - d * k1x; py = py - d * k1y
    d = np.maximum(k2x * px + k2y * py, 0) * 2; px = px - d * k2x; py = py - d * k2y
    px = np.abs(px); py = py - r
    bax, bay = rf * -k1y - 0.0, rf * k1x - 1.0
    h = np.clip((px * bax + py * bay) / (bax * bax + bay * bay), 0, r)
    qx, qy = px - bax * h, py - bay * h
    return np.hypot(qx, qy) * np.sign(py * bax - px * bay)


# ================================================================================================ body steel: the two-tone house paint
def belt_y(z):
    z = np.asarray(z, np.float32)
    return 70.0 + 2.6 * np.sin(z * .011 + .7) + 3.0 * (fbm(np.stack([z * .012, np.zeros_like(z), np.zeros_like(z)], -1), 3, seed=401) - .5)


def face_uv(P, N):
    """2D paint coordinates per face: flanks (z, y), tops/bottoms (z, x), ends (x, y); kind 0 flank, 1 top/bottom, 2 end."""
    x, y, z = np.moveaxis(P, -1, 0); ax, ay, az = np.abs(N[..., 0]), np.abs(N[..., 1]), np.abs(N[..., 2])
    kind = np.where((ax >= ay) & (ax >= az), 0, np.where(ay >= az, 1, 2))
    u = np.where(kind == 2, x, z); v = np.where(kind == 1, x, y)
    return u, v, kind


SEAMS = {  # bead-weld seams painted on the body (straight polylines in the face's (u, v)): kind 0 flanks, 1 tops
    0: [((236.0, 12.0), (230.0, 124.0)), ((430.0, 32.0), (436.0, 102.0)), ((-210.0, 68.0), (-206.0, 116.0)), ((300.0, 33.0), (575.0, 34.5))],
    1: [((236.0, -30.0), (230.0, 30.0)), ((430.0, -24.0), (436.0, 24.0)), ((-210.0, -20.0), (-206.0, 20.0))],
}


def seam_dist(u, v, kind):
    d = np.full(u.shape, 1e3, np.float32); al = np.zeros_like(u)
    for k in (0, 1):
        for (a0, b0), (a1, b1) in SEAMS[k]:
            ex, ey = a1 - a0, b1 - b0; L = np.hypot(ex, ey); ex, ey = ex / L, ey / L
            t = np.clip((u - a0) * ex + (v - b0) * ey, 0, L); dd = np.hypot(u - a0 - ex * t, v - b0 - ey * t)
            sel = (kind == k) & (dd < d); d = np.where(sel, dd, d); al = np.where(sel, t, al)
    return d, al


def bead(d, along, width=3.4, seed=0):
    """A ripple-topped weld bead across distance d (mm) from the seam: (height mm, bead mask, heat halo)."""
    w = width * (1 + .15 * (value(np.stack([along * .3, np.zeros_like(along), np.zeros_like(along)], -1), seed) - .5))
    q = np.clip(d / w, 0, 1); body = 1 - ss(.75, 1.0, q)
    rip = .5 + .5 * np.cos(2 * np.pi * (along / 2.6 + .9 * q * q))
    h = (np.sqrt(np.clip(1 - q * q, 0, 1)) * .9 + .18 * rip) * body
    halo = (1 - ss(w, w + 7.0, d)) * (1 - body)
    return h, body, halo


# r2: a few real body creases per flank (z, y) -> (z, y), half-width mm; kept clear of the roundels, the port and the slot
CREASES = {1: [((-92.0, 106.0), (-50.0, 97.0), 4.5), ((40.0, 30.0), (94.0, 47.0), 5.0), ((262.0, 24.0), (286.0, 60.0), 4.0),
               ((328.0, 92.0), (424.0, 70.0), 5.5), ((468.0, 40.0), (548.0, 58.0), 4.5), ((-300.0, 112.0), (-236.0, 100.0), 4.0),
               ((-200.0, 74.0), (-150.0, 88.0), 3.5), ((440.0, 96.0), (500.0, 84.0), 4.0)],
           -1: [((-92.0, 34.0), (-46.0, 48.0), 5.0), ((48.0, 106.0), (92.0, 92.0), 4.5), ((250.0, 112.0), (282.0, 88.0), 4.0),
                ((338.0, 42.0), (444.0, 62.0), 5.5), ((498.0, 94.0), (566.0, 80.0), 4.5), ((-290.0, 76.0), (-226.0, 90.0), 4.0),
                ((-190.0, 108.0), (-140.0, 96.0), 3.5), ((310.0, 94.0), (360.0, 80.0), 4.0)]}


def crease_field(u, v, side):
    """Sharp folded creases: (height mm, valley, ridge highlight, crack line). The valley is a V with a raised lip on one side."""
    h = np.zeros_like(u); val = np.zeros_like(u); rid = np.zeros_like(u); crack = np.zeros_like(u)
    for k, ((a0, b0), (a1, b1), w) in enumerate(CREASES[side]):
        ex, ey = a1 - a0, b1 - b0; L = np.hypot(ex, ey); ex, ey = ex / L, ey / L
        t = (u - a0) * ex + (v - b0) * ey; s = -(u - a0) * ey + (v - b0) * ex
        near = (t > -10) & (t < L + 10) & (np.abs(s) < 4 * w)
        if not near.any(): continue
        s = s - (1.4 * np.sin(t * .07 + k) + .6 * np.sin(t * .21 + 2 * k))
        taper = ss(-6.0, L * .22, t) * ss(L + 6.0, L * .72, t)
        vk = np.exp(-(np.abs(s) / w) ** 1.6) * taper
        rk = np.exp(-((s - 1.45 * w) / (.5 * w)) ** 2) * taper
        ck = (1 - ss(.25, .7, np.abs(s))) * taper * ss(.3, .45, value(np.stack([t * .12, np.full_like(t, k * 3.1), np.zeros_like(t)], -1), 900 + k))
        h = h - 1.7 * vk + .5 * rk; val = np.maximum(val, vk); rid = np.maximum(rid, rk); crack = np.maximum(crack, ck)
    return h, val, rid, crack


SWIPE_COLS = (SCR_YEL, SCR_WHT, SCR_BRN)
# r2: a few big crisp contact swipes per flank: (start z, y, length, width, slope, bow, colour)
SWIPES = {1: [(-150.0, 113.0, 260.0, 13.0, -.015, 2.0, 0), (128.0, 30.0, 400.0, 20.0, .012, -3.0, 1), (360.0, 84.0, 190.0, 15.0, -.03, 2.5, 0)],
          -1: [(-160.0, 111.0, 250.0, 14.0, .01, -2.0, 1), (100.0, 40.0, 360.0, 19.0, -.01, 3.0, 2), (400.0, 74.0, 170.0, 15.0, .025, -2.0, 0)]}


def swipes(u, v, side):
    """r3 contact swipes along a flank: hard-edged transferred paint laid in directional streaks, a crushed head, a torn tail
    that breaks into fingers and flecks, and gouges cut through to bright steel with a dark burr. (colour, cover, gouge, height mm, burr)."""
    col = np.zeros(u.shape + (3,), np.float32); cover = np.zeros_like(u); gouge = np.zeros_like(u); h = np.zeros_like(u); burr = np.zeros_like(u)
    for k, (z0, y0, ln, w, slope, bow, ci) in enumerate(SWIPES[side]):
        du = u - z0
        if not ((du > -30) & (du < ln + 60)).any(): continue
        sd = 700 + 37 * k + (side > 0) * 11; t = np.clip(du / ln, 0, 1)
        across = v - (y0 + slope * du + bow * np.sin(np.pi * t))
        zf = np.zeros_like(u)
        width = w * (.72 + .28 * ss(0.0, .08, t)) * (1 - .35 * ss(.5, 1.0, t))
        jag = .22 * (value(np.stack([u * .35, across * .35, zf + sd * .1], -1), sd) - .5) + .12 * (value(np.stack([u * 1.3, across * 1.3, zf], -1), sd + 4) - .5)
        q = np.abs(across) / (width * .5) + jag
        # torn ends: each streak row starts and stops at its own place (rows run along the hit), so the ends are ragged fingers
        row = value(np.stack([zf + sd * .3, across * .55, zf], -1), sd + 5); row2 = value(np.stack([zf + sd * .7, across * 1.6, zf], -1), sd + 6)
        st = -4.0 + 10.0 * row2 ** 2; en = ln * (.72 + .3 * row) + 8.0 * (row2 - .5)
        span = ss(st - .6, st, du) * ss(en, en - .6, du)
        body = (1 - ss(.97, 1.0, q)) * span
        lines = value(np.stack([u * .018, across * 1.25, zf + sd * .2], -1), sd + 1)
        lines2 = value(np.stack([u * .05, across * 3.0, zf], -1), sd + 2)
        f = .6 * lines + .4 * lines2 + .25 * (1 - ss(0.0, .22, du / ln)) - .45 * ss(.5, 1.0, du / ln)
        c = body * ss(.43, .45, f)
        fl = ss(.84, .86, value(np.stack([u * .45, across * .8, zf], -1), sd + 7)) * (du > en) * (du < en + 40.0) * (np.abs(across) < width * .4)
        c = np.maximum(c, fl)
        cc = SWIPE_COLS[ci] * (.9 + .12 * ss(.5, .53, lines2) - .08 * ss(.6, .63, lines))[..., None]      # crisp-edged tone bands, not soft blur
        col = mix(col, cc, c); cover = np.maximum(cover, c)
        # gouges: two thin cuts through the paint to bright steel inside the swipe, wobbling along the hit, with a dark burr
        g = np.zeros_like(u); br = np.zeros_like(u)
        for j, off in enumerate((-.22, .3)[:1 + (ln > 300)]):
            gy = off * width * .5 + .8 * np.sin(du * .045 + j * 2.1 + k) + .9 * (value(np.stack([u * .06, zf + j * 5, zf + sd], -1), sd + 12 + j) - .5)
            d0 = (.08 + .14 * j) * ln; d1 = (.55 - .08 * j + .06 * k) * ln
            prog = np.clip((du - d0) / max(d1 - d0, 1.0), 0, 1)
            gw = (.5 + .5 * value(np.stack([u * .08, zf + j, zf + sd], -1), sd + 8 + j)) * (.45 + .9 * ss(0.0, .15, prog)) * (1 - .7 * ss(.6, 1.0, prog))
            alongm = ss(d0 - 1, d0, du) * ss(d1, d1 - 1, du)
            gk = (1 - ss(gw * .55, gw, np.abs(across - gy))) * alongm
            bk = (1 - ss(gw, gw + 1.1, np.abs(across - gy))) * (1 - gk) * alongm
            g = np.maximum(g, gk); br = np.maximum(br, bk)
        gouge = np.maximum(gouge, g); burr = np.maximum(burr, br * .8)
        h = h + .06 * c - .5 * g + .08 * br
    return col, cover, gouge, h, burr


ROUNDELS = {'flank': dict(c=(M.ROUNDEL['z'], M.ROUNDEL['y']), r=M.ROUNDEL['r'], star=27.0), 'top': dict(c=(165.0, 0.0), r=13.0, star=9.5)}


def roundel(u, v, which, seed, flip=1.0):
    """Hand-painted roundel: a cream disc in a black ring with a bold, complete black five-point star (brushed edges, a few
    drips). (cream cover, black cover, brush strokes, height)."""
    R = ROUNDELS[which]; cu, cv = R['c']; r = R['r']
    du, dv = (u - cu) * flip, v - cv
    rr = np.hypot(du, dv); ang = np.arctan2(dv, du)
    rag = .8 * (fbm(np.stack([ang * 3.0, rr * .05, np.full_like(u, seed)], -1), 3, seed=seed) - .5) + .3 * (value(np.stack([ang * 22.0, np.zeros_like(u), np.zeros_like(u)], -1), seed + 1) - .5)
    disc = 1 - ss(-.4, .4, rr - r + rag * r / 16)
    ring = disc * ss(-.4, .4, rr - (r - r * .13) + .5 * rag)
    tilt = np.radians(5.0)
    su, sv = du * np.cos(tilt) - dv * np.sin(tilt), du * np.sin(tilt) + dv * np.cos(tilt)
    srag = .35 * (value(np.stack([su * .4, sv * .4, np.full_like(u, seed)], -1), seed + 5) - .5)
    sd = sd_star5(su, sv + r * .02, R['star'], .52) + srag * R['star'] / 12
    star = 1 - ss(-.3, .3, sd)
    drip_c = np.zeros_like(u); drip_k = np.zeros_like(u)
    for k, (dz, L, w) in enumerate(((-r * .45, 12.0, 1.6), (r * .12, 20.0, 1.9), (r * .55, 8.0, 1.3))):
        y0 = -np.sqrt(max(r * r - dz * dz, 1.0)) + 1.0
        drip_c = np.maximum(drip_c, _drip(du - dz, dv - y0, L * r / 31, w))
    for k, (dz, L, w) in enumerate(((-R['star'] * .58, 8.0, 1.3), (R['star'] * .6, 12.0, 1.5))):
        drip_k = np.maximum(drip_k, _drip(du - dz, dv + R['star'] * .8, L * r / 31, w * 1.2) * disc)
    cream = np.maximum(disc * (1 - ring), drip_c * (1 - disc))
    black = np.maximum(np.maximum(ring, star * disc), drip_k)
    strokes = value(np.stack([(du + dv) * .09, (du - dv) * 1.4, np.full_like(u, seed)], -1), seed + 3)
    h = .05 * np.maximum(cream, black) + .03 * (strokes - .5) * np.maximum(cream, black) + .12 * (drip_c + drip_k)
    return cream, black, strokes, h


def _drip(dx, dy, L, w):
    """A paint drip hanging from (0, 0) down to -L: a wobbling pour band ending in a bulb."""
    band = (dy < 0) & (dy > -L)
    tq = np.clip(-dy / np.maximum(L, 1e-3), 0, 1)
    wob = w * (1 - .45 * tq) * (1 + .3 * np.sin(dy * .9 + w * 3.0)) + .25 * np.sin(dy * .37)
    a = (1 - ss(wob * .75, wob * 1.1, np.abs(dx + .6 * np.sin(dy * .21 + w)))) * band
    b = 1 - ss(w * .85, w * 1.2, np.hypot(dx + .6 * np.sin(-L * .21 + w), (dy + L) * .8))
    return np.maximum(a, b)


def drips(u, v, belt, seed):
    """Red paint drips hanging from the belt line down over the mint (flanks)."""
    binw = 15.0; b = np.floor(u / binw); hsh = _hash(b, 3.0, seed)
    on = (hsh > .74) | ((hsh > .5) & (_hash(b, 11.0, seed) > .85))
    L = 4.0 + 34.0 * _hash(b, 5.0, seed) ** 2.2; w = .9 + 1.4 * _hash(b, 7.0, seed) ** 1.5
    zc = (b + .5) * binw + (_hash(b, 9.0, seed) - .5) * 4.0
    return _drip(u - zc, v - belt + .5, L, w) * on


def body_paint(ctx, seed=11):
    c = ctx.chart; nm = c.name
    P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0)
    u, v, kind = face_uv(P, N)
    cvx = gaussian_filter(ctx.cvx, 1.3 * ctx.ss); cav = 1 - ss(.5, .93, ctx.ao)
    side = np.sign(N[..., 0]); flank = (kind == 0)
    # -- the hammered steel: a few big round dents, and real creases on the flanks (height, mm)
    uv = np.stack([u, v], -1)
    dent = np.clip(dent_field(uv * .011 + seed, seed + 1), 0, 1.4)        # falls to ~0 before the cell edge: the old wider dent stepped there and drew light lines
    ch = np.zeros_like(u); cval = np.zeros_like(u); crid = np.zeros_like(u); crack = np.zeros_like(u)
    for sd in (1, -1):
        sel = flank & (side == sd)
        if sel.any():
            h_, v_, r_, c_ = crease_field(u, v, sd)
            ch = np.where(sel, h_, ch); cval = np.where(sel, v_, cval); crid = np.where(sel, r_, crid); crack = np.where(sel, c_, crack)
    depth = -2.8 * dent + ch
    # -- two-tone house paint over primer
    belt = belt_y(z)
    ragged = 1.3 * (value(np.stack([z * .35, y * .05, x * .05], -1), seed + 6) - .5) + .9 * (value(np.stack([z * 1.1, x * .3, y * .3], -1), seed + 7) - .5)
    upper = np.where(kind == 1, (N[..., 1] > 0).astype(np.float32), ss(-.5, .5, y - belt - ragged))
    if nm.startswith('beam'): upper = np.ones_like(y)
    if nm.startswith('endplate'): upper = ss(-.5, .5, y - belt - ragged)
    streak = .6 * value(np.stack([z * .11, y * .38, x * .38], -1), seed + 8) + .4 * value(np.stack([z * .045, y * .14, x * .14], -1), seed + 15)   # r3: short brush strokes
    load = fbm(np.stack([z * .02, y * .06, x * .06], -1), 3, seed=seed + 9)
    red = mix(OXIDE, OXIDE_FADE, .45 * ss(.3, .8, fbm(P * .02, 2, seed=seed + 10)) + .25 * (N[..., 1] > .6))
    mint = mix(MINT, MINT_FADE, .4 * ss(.3, .8, fbm(P * .02, 2, seed=seed + 11)))
    mint = mix(mint, MINT_DIRTY, .45 * ss(.4, .8, fbm(P * .03, 2, seed=seed + 12)) * ss(70.0, 20.0, y))
    paint = mix(mint, red, upper)
    if flank.any():
        dr_ = drips(z, y, belt + ragged * .3, seed + 13) * flank * (1 - upper)
        paint = mix(paint, red * .92, dr_); depth = depth + .18 * dr_
    paint = paint * (.92 + .12 * streak)[..., None]
    thin = ss(.64, .78, load + .25 * (streak - .5))
    primer = mix(PRIMER, PRIMER_DARK, .35 * value(P * .3, seed + 14))
    cover = 1 - .55 * thin * ss(.4, .7, streak)
    a = mix(primer, paint, cover)
    depth = depth + .1 * (streak - .5) * cover + .04 * cover
    if nm.startswith('patch') and '.rim' in nm:
        al = (u + v) * 1.0
        rip = .5 + .5 * np.cos(2 * np.pi * al / 2.4 + 2.0 * value(P * .3, seed + 42))
        wb = mix(srgb('#3c3631'), srgb('#5b544b'), rip)
        over = ss(.45, .6, fbm(P * .06, 2, seed=seed + 43))
        a = mix(a, mix(wb, a, .7 * over), .9); depth = depth + .25 * rip
    # -- roundels (protected from most of the wear below)
    rmask = np.zeros_like(u)
    if nm.startswith('patch') and (np.abs(N[..., 0]) > .9).any():
        cr, bk, st, rh = roundel(z, y, 'flank', seed + 20 + int(np.mean(side) > 0), flip=1.0)
        on = (np.abs(N[..., 0]) > .9).astype(np.float32)
        a = mix(a, CREAM * (.85 + .25 * st)[..., None], cr * on); a = mix(a, INK, bk * on); depth = depth + rh * on
        rmask = np.maximum(cr, bk) * on
    if nm.startswith('cover.f2'):
        cr, bk, st, rh = roundel(z, x, 'top', seed + 22, flip=1.0)
        a = mix(a, CREAM * (.85 + .25 * st)[..., None], cr); a = mix(a, INK, bk); depth = depth + rh
        rmask = np.maximum(cr, bk)
    keep = 1 - .85 * rmask
    # -- crisp contact swipes along the flanks
    gtot = np.zeros_like(u)
    if flank.any():
        for sd in (1, -1):
            sel = flank & (side == sd)
            if not sel.any(): continue
            col, scov, gouge, sh, burr = swipes(z, y, sd)
            scov = scov * sel * keep; gouge = gouge * sel * keep; burr = burr * sel * keep
            a = mix(a, col, scov)
            a = mix(a, a * .45, .8 * burr)
            a = mix(a, CHROME * .95, gouge); gtot = np.maximum(gtot, gouge)
            depth = depth + sh * sel * keep
    # -- creases: shaded valley, a lit lip, paint cracked along the fold
    a = mix(a, a * .62, .5 * cval); a = mix(a, a * 1.12 + .02, .35 * crid)
    # -- weld seams
    sdist, along = seam_dist(u, v, kind)
    bh, bbody, halo = bead(sdist, along, seed=seed + 40)
    # -- wear-driven chips: on edges, welds, dents and creases only; big quiet areas stay intact
    cvx2 = gaussian_filter(ctx.cvx, 2.2 * ctx.ss)
    edge = ss(.07, .16, cvx2) * (.35 + .9 * ss(.35, .65, fbm(P * .015, 2, seed=seed + 33)))      # real corners only (flat-face convexity noise drew light lines)
    rim = np.clip(4 * dent * (1 - dent), 0, 1) * ss(.3, .5, dent + .2)                               # paint cracks round a dent's rim, not its middle
    jag = fbm(P * .11, 4, seed=seed + 30); jag2 = value(P * .7, seed + 31)
    wear = .8 * edge + .6 * halo + .45 * rim + .85 * cval + .3 * cav + .6 * crack
    chip_f = wear + .55 * (jag - .5) + .1 * (jag2 - .5)
    chip = ss(.50, .515, chip_f) * keep
    bare = ss(.70, .715, chip_f + .08 * (jag2 - .5)) * keep
    a = mix(a, primer * (.9 + .15 * jag2)[..., None], chip)
    a = mix(a, mix(BARE, BARE_EDGE, edge), bare)
    a = mix(a, INK * 1.4, .8 * crack * keep)
    depth = depth - .12 * chip - .1 * bare
    # -- bead welds on the seams
    a = mix(a, mix(RUST_D, srgb('#4b4540'), .5 * value(np.stack([along * .5, sdist, np.zeros_like(along)], -1), seed + 41)), .75 * bbody)
    a = mix(a, mix(paint * .55, SOOT, .5), .5 * halo)
    depth = depth + bh
    # -- rust: in bare steel and chips, out of the welds and creases, and bleeding down from them in streaks
    rn = fbm(P * .08, 3, seed=seed + 50)
    rust = np.clip(.95 * bare * ss(.25, .5, rn) + .6 * halo * ss(.35, .6, rn) + .55 * cval * ss(.4, .62, rn) + .5 * cav * ss(.45, .7, rn)
                   + .35 * chip * (1 - bare) * ss(.55, .7, rn), 0, 1)
    runs = np.zeros_like(u)
    if flank.any():
        strk = ss(.45, .75, value(np.stack([z * .3, y * .008, x * .3], -1), seed + 51))
        for dy, wgt in ((4.0, 1.0), (10.0, .85), (18.0, .7), (28.0, .5), (40.0, .32)):
            sd2, _ = seam_dist(u, v + dy, kind); src = 1 - ss(2.0, 6.0, sd2)
            for sd in (1, -1):
                sel = flank & (side == sd)
                if sel.any():
                    _, cv2, _, _ = crease_field(u, v + dy, sd); src = np.maximum(src, np.where(sel, .8 * cv2, 0))
            runs = np.maximum(runs, wgt * src)
        runs = runs * strk * flank * keep
    a = mix(a, ramp(rn, [(0, RUST_D), (.5, RUST), (1, RUST_L)]), np.clip(rust, 0, 1))
    a = mix(a, mix(RUST, RUST_D, .4), .6 * runs)
    depth = depth + .06 * rust * (rn - .5)
    # -- grime and sun
    # -- r3 age layer: road grime darkening toward the bottom (washed down in short streaks), dirt in recesses and dents,
    #    dust in corners and round the welds, sun-fade and chalking on the top surfaces, an overall dirty film
    gn = fbm(P * .04, 3, seed=seed + 60)
    wash = value(np.stack([z * .18, y * .03, x * .18], -1), seed + 63)
    low = ss(95.0, 15.0, y) * (kind != 1) + .9 * (N[..., 1] < -.6)
    grime = .55 * cav + .62 * low * (.5 + .5 * ss(.35, .7, gn + .3 * (wash - .5))) + .45 * dent + .3 * cval + .22 * ss(.45, .8, gn)
    a = mix(a, GRIME, np.clip(grime, 0, .75))
    dust = np.clip(.6 * cav * ss(.35, .65, fbm(P * .1, 2, seed=seed + 64)) + .35 * halo + .25 * (N[..., 1] > .6) * ss(.55, .8, gn), 0, .55)
    a = mix(a, DUST, dust)
    top = ss(.3, .8, N[..., 1]) * (1 - .6 * cav)
    chalk = top * (.45 + .4 * ss(.3, .7, fbm(P * .025, 3, seed=seed + 61))) + .24 * (kind == 0) * ss(70.0, 125.0, y) * ss(.3, .7, gn)
    a = mix(a, mix(a, CHALK, .45) * (.95 + .1 * value(P * .8, seed + 65))[..., None], np.clip(chalk, 0, .75) * keep)
    a = a * (.8 + .12 * fbm(P * .015, 2, seed=seed + 62))[..., None]
    lum = a.mean(-1, keepdims=True); a = mix(a, lum, .18)
    gloss = .26 + .06 * streak - .1 * thin - .1 * chip + .2 * bare - .12 * rust - .12 * cav + .08 * edge * bare + .35 * gtot - .14 * np.clip(chalk, 0, 1) - .1 * np.clip(grime, 0, 1)
    return a, gloss, depth


# ================================================================================================ steels
def steel(ctx, tone, seed, rust=.4, overspray=0.0):
    P = ctx.P; cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss)
    brush = .6 * value(P * (.42, .42, .16), seed) + .4 * value(P * (.16, .16, .07), seed + 9); t = fbm(P * .03, 3, seed=seed + 1)   # r3: 3:1 grain, not a 40:1 smear
    cavity = 1 - ss(.5, .92, ctx.ao); edge = ss(.02, .08, cvx); t2 = fbm(P * .09, 2, seed=seed + 2)
    a = tone * (.93 + .12 * brush)[..., None]
    a = mix(a, GUN_DARK, .4 * cavity + .2 * t)
    a = mix(a, SOOT, .25 * ss(.45, .75, t2))
    rn = fbm(P * .07, 3, seed=seed + 5)
    a = mix(a, ramp(rn, [(0, RUST_D), (.55, RUST), (1, RUST_L)]), np.clip(rust * (.8 * cavity + .5 * ss(.55, .75, t)) * ss(.35, .65, rn), 0, 1))
    if overspray:
        os_ = ss(.6, .75, fbm(P * .05, 3, seed=seed + 6)) * overspray
        a = mix(a, mix(OXIDE, MINT, ss(.4, .6, fbm(P * .01, 2, seed=seed + 7))) * .8, .3 * os_)            # faint overspray haze
    a = mix(a, STEEL_EDGE, .5 * edge)
    scr = ss(.82, .84, value(np.stack([P[..., 2] * .1, P[..., 1] * .45, P[..., 0] * .45], -1), seed + 3)) * ss(.5, .7, fbm(P * .05, 2, seed=seed + 4))
    a = mix(a, STEEL_EDGE * .8, .22 * scr)
    # r3 age: oxide mottling, road grime toward the bottom and in recesses, dust settled in corners and on upward faces
    mot = fbm(P * .06, 3, seed=seed + 8)
    a = a * (.86 + .22 * mot)[..., None]
    a = mix(a, GRIME, np.clip(.3 * ss(60.0, -40.0, P[..., 1]) * ss(.3, .7, mot) + .25 * cavity, 0, .5))
    a = mix(a, DUST, np.clip(.45 * cavity * ss(.4, .7, fbm(P * .12, 2, seed=seed + 10)) + .18 * (ctx.N[..., 1] > .7) * ss(.45, .75, mot), 0, .45))
    gloss = .32 + .05 * brush + .2 * edge - .22 * cavity - .1 * ss(.45, .75, t2) + .1 * scr - .06 * mot
    depth = .006 * (brush - .5) - .02 * scr - .05 * rust * ss(.5, .7, rn)
    return a, gloss, depth


def heat(t):
    """Heat-tint ramp from cool (0) to hottest (1): steel -> straw -> bronze -> purple -> blue -> dark blue."""
    return ramp(t, [(0, STEEL_T), (.22, BRONZE * .8), (.34, STRAW * .7), (.5, PURPLE * .85), (.72, BLUE * .85), (1, BLUE_D)])


def brake_paint(ctx, seed=71):
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); n = ctx.N
    a, gloss, depth = steel(ctx, STEEL_T, seed, rust=.3)
    # distance to the nearest port mouth (side ports and top ports), from the brake's own constants
    dp = np.full(x.shape, 1e3, np.float32)
    for zc in M.PORTS_Z:
        for sx in (1, -1):
            dp = np.minimum(dp, np.hypot((z - zc) * 1.6, (y - M.BORE_Y) * .6) + 4.0 * (np.abs(x - sx * 36) > 6))
    for zc in (921.0, 983.0):
        dp = np.minimum(dp, np.hypot(z - zc, x * .7) + 4.0 * (np.abs(y - M.BORE_Y - 32) > 6))
    wob = 6.0 * (fbm(P * .05, 3, seed=seed + 1) - .5)
    ht = np.clip(1 - (dp + wob) / 24.0, 0, 1) * (.75 + .25 * fbm(P * .07, 2, seed=seed + 4))
    ht = np.maximum(ht, .55 * ss(1000.0, 1030.0, z) * (.7 + .3 * fbm(P * .1, 2, seed=seed + 2)))
    a = mix(a, heat(ht), .8 * ss(.05, .25, ht))
    a = mix(a, heat(.62), .35 * ss(.3, .6, fbm(P * .02, 2, seed=seed + 5)))
    soot = ss(.15, .45, ht) * ss(.35, .7, fbm(P * np.array([.15, .15, .04]), 3, seed=seed + 3))
    soot = np.maximum(soot, .7 * ss(.55, .9, ht)) + .35 * ss(.4, .7, fbm(P * .05, 3, seed=seed + 6))
    a = mix(a, SOOT, np.clip(.8 * soot, 0, .9))
    gloss = gloss + .1 * ht - .25 * soot; depth = depth + .04 * soot
    return a, gloss, depth


def tip_paint(ctx, seed=81):
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0)
    rr = np.hypot(x, y - M.BORE_Y)
    a = mix(CHROME_DULL, srgb('#a5a8a8'), .5 * value(P * (.4, .4, .05), seed))      # exhaust pipe steel
    t = np.clip((z - (M.BRAKE_Z[1] - 2.0)) / (M.MUZZLE_Z - M.BRAKE_Z[1] + 2.0), 0, 1)
    ht = np.clip(.35 + .65 * t + .25 * (fbm(P * .08, 3, seed=seed + 1) - .5), 0, 1)
    a = mix(a, heat(ht), .85)
    lip = ss(M.MUZZLE_Z - 5.0, M.MUZZLE_Z - 1.0, z) * (rr > M.TIP_R - 1.0)
    a = mix(a, BRONZE * 1.2, .6 * lip)
    inner = (rr < M.TIP_R - 1.8)
    soot = np.clip(inner * 1.0 + .5 * ss(.55, .8, fbm(P * .1, 2, seed=seed + 2)), 0, 1)
    a = mix(a, SOOT, .85 * soot)
    gloss = .5 + .15 * lip - .35 * soot; depth = .03 * (value(P * .5, seed + 3) - .5)
    return a, gloss, depth


def weld_paint(ctx, seed=91):
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0)
    ang = np.arctan2(x, y - M.BORE_Y) * 30.0 + np.arctan2(x, z) * 0.0
    rip = .5 + .5 * np.cos(2 * np.pi * (ang / 2.6 + P[..., 0] * .0) + 3.0 * value(P * .3, seed))
    a = mix(srgb('#3c3631'), srgb('#59524a'), rip)
    a = mix(a, RUST, .45 * ss(.4, .7, fbm(P * .1, 2, seed=seed + 1)))
    a = mix(a, heat(.6 + .3 * value(P * .05, seed + 2)), .25)
    return a, .3 + .1 * rip, .15 * rip


def chrome_paint(ctx, seed=101):
    """The bumper bar: pitted chrome flaking off to rust, cut seat-belt webbing wound on where the hand goes."""
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0)
    fl = fbm(P * .07, 4, seed=seed) + .18 * ss(12.0, 2.0, y) + .12 * ss(480.0, 540.0, z)
    pit = ss(.86, .92, value(P * 1.1, seed + 1))
    peel = ss(.62, .635, fl); peel_edge = ss(.585, .62, fl) * (1 - peel)
    bloom = ss(.5, .62, fl) * (1 - peel)                                          # brown haze creeping out under the chrome
    rn = fbm(P * .09, 3, seed=seed + 2)
    haze = ss(.3, .8, fbm(P * .02, 2, seed=seed + 3))
    a = mix(CHROME * .92, CHROME_DULL * .85, .55 + .35 * haze)
    a = mix(a, srgb('#6b5a48'), .55 * pit + .45 * bloom * ss(.4, .7, value(P * .5, seed + 9)))
    a = mix(a, GRIME, .25 * ss(.45, .8, fbm(P * .04, 3, seed=seed + 8)))
    rust = ramp(rn, [(0, RUST_D), (.5, RUST), (1, RUST_L)])
    a = mix(a, rust, np.clip(peel + .35 * pit, 0, 1))
    a = mix(a, CHROME * 1.1, .5 * peel_edge)
    a = mix(a, GRIME, .4 * (1 - ss(.5, .93, ctx.ao)))
    gloss = .7 - .55 * peel - .3 * pit - .2 * haze - .2 * bloom
    depth = -.12 * peel + .06 * peel_edge - .05 * pit
    # the webbing wrap (on the straight run; the bar's axis is (0, BUMP_Y, z))
    z0, z1 = M.WEB_Z
    ang = np.arctan2(x, y - M.BUMP_Y); pitch = 27.0
    rag = 2.5 * (fbm(np.stack([ang * 6.0, z * .1, np.zeros_like(z)], -1), 3, seed=seed + 4) - .5)
    inband = ss(z0 - 1, z0 + 1, z + rag) * ss(z1 + 1, z1 - 1, z + rag) * (z < M.BUMP_Z[1])
    if inband.any():
        ph = (z - z0) / pitch + ang / (2 * np.pi); f = np.mod(ph, 1.0)
        crease = 1 - ss(0, .05, f); lip = (1 - ss(0, .05, 1 - f))
        rib = .5 + .5 * np.cos(2 * np.pi * f * 13.0)                           # seat-belt webbing: coarse ribs running along the strap
        selv = ss(.1, .06, f) + ss(.9, .94, f)                                  # woven selvedge at each edge
        twill = np.clip(.75 * rib + .25 * value(np.stack([ang * 40.0, f * 13.0, np.zeros_like(f)], -1), seed + 8) - .35 * selv, 0, 1)
        fade = ss(.3, .8, fbm(P * .05, 2, seed=seed + 5))
        w = mix(WEB, WEB_FADE, .5 * fade + .2 * (y > M.BUMP_Y + 8))
        w = w * (.82 + .25 * twill)[..., None]
        w = mix(w, GRIME * .7, .6 * crease + .3 * ss(.5, .85, fbm(P * .08, 2, seed=seed + 6)))
        fray = (1 - ss(0, 2.0, np.minimum(z - z0 - rag, z1 - z + rag))) * inband
        fib = ss(.5, .8, value(np.stack([ang * 50.0, z * .4, np.zeros_like(z)], -1), seed + 7))
        w = mix(w, WEB_FADE * 1.3, .6 * fray * fib)
        a = mix(a, w, inband); gloss = gloss * (1 - inband) + (.22 + .05 * twill - .1 * crease) * inband
        depth = depth * (1 - inband) + (.9 + .3 * f + .08 * twill - .3 * crease + .2 * lip + .2 * fray * fib) * inband
    return a, gloss, depth


def forged_paint(ctx, seed=111):
    P = ctx.P
    a, gloss, depth = steel(ctx, srgb('#1c1a19'), seed, rust=.75)
    sc, _, _ = cells(np.stack([P[..., 2] * .12 + P[..., 0] * .12, P[..., 1] * .12], -1), seed=seed + 1)
    a = mix(a, srgb('#33302c'), .35 * ss(.2, .5, sc))
    blot = ss(.55, .7, fbm(P * .04, 3, seed=seed + 2))
    a = mix(a, ramp(fbm(P * .1, 2, seed=seed + 3), [(0, RUST_D), (.6, RUST), (1, RUST_L)]), .7 * blot)
    return a, gloss - .1 * blot, depth + .1 * sc - .15 * blot


# ================================================================================================ soft goods
def rubber_paint(ctx, seed=121):
    """Steering-wheel rubber: fine grain, worn shiny on the palm swell and finger bumps, hairline cracks."""
    P = ctx.P; n = ctx.N; cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss)
    grain = value(P * 1.4, seed); g2 = value(P * .5, seed + 1)
    a = RUBBER * (.85 + .3 * grain)[..., None]
    worn = np.clip(ss(.01, .05, cvx) + .5 * ss(.3, .7, -n[..., 2]) * ss(.4, .7, fbm(P * .05, 2, seed=seed + 2)), 0, 1)
    a = mix(a, RUBBER_WORN, .6 * worn)
    crack = ss(.93, .985, ridged(P * np.array([.15, .04, .15]), 2, seed=seed + 3)) * ss(.45, .7, fbm(P * .03, 2, seed=seed + 4))
    a = mix(a, srgb('#060606'), .7 * crack)
    a = mix(a, GRIME, .3 * (1 - ss(.5, .93, ctx.ao)))
    gloss = .28 + .25 * worn - .06 * grain; depth = .025 * (grain - .5) + .01 * g2 - .12 * crack
    return a, gloss, depth


def tyre_paint(ctx, seed=131):
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); n = ctx.N
    back = n[..., 2] < -.8
    # tread: two lug columns either side of a zig-zag centre groove, lugs staggered; worn, dusty in the grooves
    zig = 4.0 * np.abs(np.mod(y / 13.0, 2.0) - 1.0) - 2.0
    cg = np.abs(x - zig) < 2.6                                                 # centre groove
    side_ = np.sign(x - zig); row = np.floor((y + (side_ > 0) * 11.0) / 22.0); fy = np.mod(y + (side_ > 0) * 11.0, 22.0)
    rnd = _hash(row, side_, seed)
    sipe = (np.abs(fy - 11.0 - (np.abs(x) - 12.0) * .35 * side_) < 1.1) & (np.abs(x) > 6)
    lat = (fy < 3.4 + 1.2 * rnd)                                               # lateral grooves between lugs
    sh = (np.abs(x) > 22.0)                                                    # shoulder
    groove = np.where(back, (cg | lat | sipe) & ~sh, False)
    wear = ss(.3, .8, fbm(P * .04, 3, seed=seed + 1))
    a = TYRE * (.85 + .3 * value(P * .8, seed + 2))[..., None]
    a = mix(a, TYRE_WORN, .5 * wear * back)
    a = mix(a, TYRE_DUST, .6 * groove + .2 * ss(.55, .85, fbm(P * .1, 2, seed=seed + 3)))
    cut = ~back                                                                # cut faces: rough rubber, a dull cord ply near the tread side
    cord = cut & (np.abs(z - (M.PAD_Z[0] + 6.0) - 1.5 * (value(P * .1, seed + 4) - .5)) < 1.6)
    a = np.where(cord[..., None], mix(srgb('#4d4438'), srgb('#6a6157'), value(P * 2.0, seed + 5)), a)
    a = mix(a, GRIME, .3 * (1 - ss(.5, .93, ctx.ao)))
    gloss = np.where(back, .22 + .15 * wear, .14) - .08 * groove
    depth = np.where(groove, -2.2, 0.0) + .04 * (value(P * 1.5, seed + 6) - .5) + np.where(cut, .08 * (value(P * .6, seed + 7) - .5), 0)
    return a, gloss, depth


def rosette_paint(ctx, seed=141):
    """A first-prize rosette left out for years: the pleated ring bleached from blue to chalk, a card button, no print."""
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); cx, cy, cz = M.ROSETTE['c']
    rr = np.hypot(y - cy, z - cz); ang = np.arctan2(y - cy, z - cz)
    if ctx.chart.material == 'ribbon':
        along = -y; fray = ss(.6, .85, value(np.stack([z * 2.0, y * .2, x], -1), seed))
        bleach = ss(-10.0, 40.0, y - cy + 30 * (fbm(P * .03, 2, seed=seed + 1) - .5))
        a = mix(ROS_BLUE * .9, ROS_BLEACH, .35 + .5 * bleach)
        rib = .5 + .5 * np.sin(z * 2.6)
        a = a * (.9 + .12 * rib)[..., None]
        stain = ss(.6, .75, fbm(P * .06, 3, seed=seed + 2))
        a = mix(a, srgb('#8a7f68'), .45 * stain)
        return a, .25 + .06 * rib, .02 * rib - .05 * stain
    pleat = .5 + .5 * np.cos(ang * 28.0 + .3 * np.sin(ang * 3.0))
    ring = rr > 15.0
    bleach = np.clip(.45 + .45 * ss(-20.0, 25.0, y - cy) + .3 * (fbm(P * .05, 2, seed=seed + 3) - .5), 0, 1)
    a = mix(ROS_BLUE, ROS_BLEACH, bleach) * (.78 + .3 * pleat)[..., None]
    card = mix(ROS_CARD, srgb('#b9ab88'), .5 * ss(.4, .8, fbm(P * .08, 2, seed=seed + 4)))
    card = mix(card, ROS_BLUE * .9, .35 * ss(12.0, 14.0, rr) * (1 - ss(14.0, 15.0, rr)))
    a = np.where(ring[..., None], a, card)
    stain = ss(.62, .78, fbm(P * .07, 3, seed=seed + 5))
    a = mix(a, srgb('#7d725c'), .4 * stain)
    a = mix(a, GRIME, .25 * (1 - ss(.5, .93, ctx.ao)))
    gloss = np.where(ring, .25 + .1 * pleat, .18)
    depth = np.where(ring, .35 * pleat, .05 * (value(P * .4, seed + 6) - .5)) - .04 * stain
    return a, gloss, depth


def mag_paint(ctx, seed=151):
    """Bare dented steel: dents, scuffs, rust in the dents; the strap welded on with beads at its edges."""
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0)
    a, gloss, depth = steel(ctx, srgb('#4a4b4c'), seed, rust=.45)
    dent = ss(.5, .75, fbm(P * .03, 3, seed=seed + 1)); knock = ss(.72, .8, fbm(P * .09, 2, seed=seed + 2))
    a = mix(a, ramp(fbm(P * .1, 2, seed=seed + 3), [(0, RUST_D), (.6, RUST), (1, RUST_L)]), .5 * dent * ss(.5, .7, fbm(P * .1, 2, seed=seed + 3)))
    a = mix(a, GRIME, .3 * ss(-30.0, -90.0, y) + .2 * dent)
    depth = depth - .8 * dent - .35 * knock
    for ye in M.STRAP_Y:
        d = np.abs(y - ye); b = 1 - ss(1.8, 2.8, d)
        rip = .5 + .5 * np.cos((z + x) * 2.3 + 2.0 * value(P * .3, seed + 4))
        a = mix(a, mix(srgb('#3c3631'), srgb('#5b544b'), rip), .8 * b); depth = depth + (.6 + .2 * rip) * b
        a = mix(a, heat(.6), .2 * (1 - ss(2.8, 8.0, d)) * (1 - b))
    return a, gloss - .1 * dent, depth


def knob_paint(ctx, seed=161):
    """Black bakelite gear-shift ball, worn brown and glossy where hands rack it (no shift pattern)."""
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0)
    wear = ss(.3, .9, (D.CHARGING[2] - z) / 13.5 * .6 + (-(x - D.CHARGING[0])) / 13.5 * .4)
    a = mix(BAKELITE, srgb('#3a2a1e'), .45 * wear * ss(.4, .7, fbm(P * .2, 2, seed=seed)))
    chip = ss(.82, .88, value(P * .5, seed + 1))
    a = mix(a, srgb('#5a4632'), .5 * chip)
    return a, .7 - .2 * chip + .05 * wear, -.1 * chip


# ================================================================================================ paint
def paint(ctx):
    c = ctx.chart; m = c.material; nm = c.name
    P = ctx.P; met = metallic(c)
    if m == 'body': a, gloss, depth = body_paint(ctx)
    elif m == 'brake': a, gloss, depth = brake_paint(ctx)
    elif m == 'tip': a, gloss, depth = tip_paint(ctx)
    elif m == 'weld': a, gloss, depth = weld_paint(ctx)
    elif m == 'chrome': a, gloss, depth = chrome_paint(ctx)
    elif m == 'forged': a, gloss, depth = forged_paint(ctx)
    elif m == 'rubber': a, gloss, depth = rubber_paint(ctx)
    elif m == 'tyre': a, gloss, depth = tyre_paint(ctx)
    elif m in ('rosette', 'ribbon'): a, gloss, depth = rosette_paint(ctx)
    elif m in ('magbox', 'magsteel'): a, gloss, depth = mag_paint(ctx)
    elif m == 'knob': a, gloss, depth = knob_paint(ctx)
    elif m == 'shift':
        a, gloss, depth = steel(ctx, CHROME_DULL * .7, 171, rust=.2); gloss = gloss + .2
    elif m == 'barrel':
        a, gloss, depth = steel(ctx, srgb('#1d1e20'), 181, rust=.35)
        z = P[..., 2]; sootz = ss(700.0, 884.0, z) * ss(.3, .6, fbm(P * np.array([.2, .2, .03]), 3, seed=183))
        a = mix(a, SOOT, .6 * sootz); a = mix(a, heat(.65), .25 * ss(820.0, 884.0, z))
    elif m == 'cavity':
        a = np.broadcast_to(GUN_DARK * .5, P.shape).copy(); gloss = np.full(P.shape[:-1], .2, np.float32); depth = 0.0
    elif m == 'rec_in':     # the receiver's inside: dark oily steel, grime in the corners, a few bright scuffs where the bolt rides
        t = fbm(P * .05, 3, seed=211); sc = ss(.82, .86, value(np.stack([P[..., 2] * .02, P[..., 1] * 1.2, P[..., 0] * 1.2], -1), 212))
        a = mix(GUN_DARK * 1.25, srgb('#2b2a28'), .5 * t); a = mix(a, GRIME * .6, .5 * (1 - ss(.5, .93, ctx.ao))); a = mix(a, STEEL_EDGE * .6, .35 * sc)
        gloss = .28 + .15 * t + .15 * sc; depth = .02 * (t - .5)
    elif m == 'soot':
        a = np.broadcast_to(SOOT * .8, P.shape).copy(); gloss = np.full(P.shape[:-1], .1, np.float32); depth = 0.0
    elif m == 'boltsteel':      # worn dark bolt steel: oily, polished bright where it rubs (edges, rails)
        a, gloss, depth = steel(ctx, srgb('#34363a'), 191, rust=.12)
        cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss); rub = ss(.02, .06, cvx) + .5 * (np.abs(ctx.N[..., 1]) > .8) * ss(.4, .7, fbm(P * np.array([.3, .3, .02]), 2, seed=193))
        a = mix(a, STEEL_EDGE * 1.15, .45 * np.clip(rub, 0, 1)); a = mix(a, GRIME * .5, .35 * ss(.5, .8, fbm(P * .06, 2, seed=194)))
        gloss = gloss + .15 + .2 * np.clip(rub, 0, 1)
    elif m == 'boltface':       # the bolt face: dark, a polished ring where the case head seats, the firing-pin hole, a brass smear
        rr = np.hypot(P[..., 0], P[..., 1] - M.BORE_Y)
        a = np.broadcast_to(srgb('#2a2b2d'), P.shape).copy()
        a = mix(a, STEEL_EDGE * 1.2, (1 - ss(.6, 1.2, np.abs(rr - 8.5))) * .7); a = mix(a, STRAW * .8, .35 * ss(.5, .8, fbm(P * .3, 2, seed=195)) * (rr < 7.5))
        a = mix(a, GUN_DARK * .3, 1 - ss(1.2, 1.8, rr)); a = mix(a, SOOT, .3 * ss(.4, .7, fbm(P * .2, 2, seed=196)))
        gloss = .5 - .25 * (rr < 1.8) + .2 * (1 - ss(.6, 1.2, np.abs(rr - 8.5))); depth = -.4 * (1 - ss(1.2, 1.8, rr)) + .1 * (1 - ss(.6, 1.2, np.abs(rr - 8.5)))
    else:   # steel: lower, well, guard, trigger, sights, tabs, butt plate, sling loop, grip cap
        a, gloss, depth = steel(ctx, STEEL_T, 201 + sum(map(ord, nm.split('.')[0])) % 7, rust=.5, overspray=.35 if nm.startswith(('well', 'housing', 'lip', 'rs.', 'fs.')) else 0.0)
    assert np.isfinite(a).all() and np.isfinite(gloss).all() and np.isfinite(depth).all(), ('non-finite paint', nm)
    return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .06, .88), height=H(np.broadcast_to(np.asarray(depth, np.float32), P.shape[:-1])), metallic=met)
