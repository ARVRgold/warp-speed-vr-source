"""BONESAW paint: a back-alley butcher's drum gun (original work).

The drum is a round end-grain chopping block, dark and oil-soaked, years of cleaver scores, radial checks and a
rust-brown stain soaked into its centre, held in a dented steel band. The receiver flats are old white glazed shop tile
in running bond: crazed and yellowed, filthy grout, corners chipped back to the iron. The four relief panels are iron
champleve: raised, rubbed iron (two angled, shaped cleavers crossed behind a meat hook that hangs on chain swags) in a
cream enamel field, framed by a band of interlocking raked saw teeth. Scarred red-brown chequered bakelite grips, and
rubbed-bright brass scale weights for the charging knob and the stock end cap. Horror by wear, not gore; no lettering,
numbers or tally marks anywhere.
"""
from functools import lru_cache

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter

from fine import engrave as E
from fine.noise import fbm, mix, smoothstep as ss, srgb, value
from . import drum45_model as M
from . import shapes as S

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot) for slot in M.SLOTS)

# glazed shop tile
GLAZE = srgb('#ab9f82')
GLAZE_YEL = srgb('#8e7848')
GLAZE_GREY = srgb('#8c877a')
GROUT = srgb('#3a3027')
GROUT_DEEP = srgb('#14110d')
GRIME = srgb('#4a3f31')
GREASE = srgb('#6b5634')
CRAZE = srgb('#6e604c')
# iron and steel
IRON = srgb('#2b2b2d')
IRON_DARK = srgb('#151517')
IRON_BRIGHT = srgb('#a2a5a9')
GUNMETAL = srgb('#27292c')
GUN_DARK = srgb('#121315')
GUN_EDGE = srgb('#8a8d92')
BLUE = srgb('#1a1f28')
SOOT = srgb('#241c15')
RUST = srgb('#5a2f1c')
RUST_DEEP = srgb('#2e160c')
# end grain
OIL_DARK = srgb('#0e0805')
EARLY = srgb('#4a2e18')
LATE = srgb('#120a05')
SAP = srgb('#5c4129')
FRESH = srgb('#8f6b44')
STAIN = srgb('#1c0f08')
STAIN_DEEP = srgb('#070403')
CHECK = srgb('#0b0604')
# bakelite
BAKE = srgb('#1f0806')
BAKE_DARK = srgb('#0c0504')
BAKE_MOTTLE = srgb('#2e0d08')
BAKE_SCAR = srgb('#5a3526')
# brass
BRASS = srgb('#b48f4c')
BRASS_BRIGHT = srgb('#f0d590')
BRASS_TARN = srgb('#5e4828')
BRASS_DEEP = srgb('#221a0f')


def metallic(chart):
    m = chart.material
    if m in ('brass', 'brass_weight', 'shellbrass'): return .85
    if m in ('steel', 'steel_dark', 'shroud', 'fin', 'frame', 'band', 'neck', 'boltsteel'): return .6
    if m == 'panel': return .55      # iron relief on a dark pitted iron ground
    if m in ('cavity', 'rec_in'): return .3
    return 0.          # rec (glazed tile: the paint sets bare iron in the chips darker instead), bakelite, endgrain


def _hash(a, b, seed):
    return np.mod(np.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453, 1.0)


def _sdist(cv, poly):
    filled = E.polygon_mask(cv, poly)
    return ((distance_transform_edt(filled) - distance_transform_edt(~filled)) / cv.ppm).astype(np.float32)


def _ellipse(c, a, b, ang, n=40):
    t = np.linspace(0, 2 * np.pi, n + 1); d = np.array([np.cos(ang), np.sin(ang)]); p = np.array([-d[1], d[0]])
    return np.asarray(c, float) + np.outer(a * np.cos(t), d) + np.outer(b * np.sin(t), p)


# ------------------------------------------------------------------------------------------------ the emblem
# One cleaver in its own frame: a runs from the butt of the handle to the blade's nose, b is across with the blade on +b.
CL_LEN = 76.0
CL_HANDLE = dict(a=[0.0, 1.6, 4.2, 15.0, 26.0, 29.0], w=[3.0, 3.9, 3.2, 3.6, 3.9, 4.0])
CL_BLADE = [(31.0, -3.0), (73.0, -3.0), (75.5, -1.4), (76.0, 4.0), (75.0, 12.0), (72.5, 15.5), (68.0, 16.3), (50.0, 16.8), (38.0, 16.0),
            (33.5, 13.0), (31.5, 8.0)]
CL_HOLE = ((68.5, 2.4), 2.6)
CL_NICKS = [(45.0, 1.4), (57.5, 1.0), (63.0, 1.7)]          # edge bites: a, size


def cleaver(cv, origin, ang, flip, s=1.0):
    """A heavy butcher's cleaver: turned handle with a knob butt and three rivets, a bolster, a broad blade with a hanging
    hole near the nose, a bevel line, a spine line and old nicks bitten out of the edge."""
    d = np.array([np.cos(ang), np.sin(ang)]); p = np.array([-d[1], d[0]]) * flip; o = np.asarray(origin, float)

    def X(pts):
        q = np.atleast_2d(np.asarray(pts, float)); return o + s * (np.outer(q[:, 0], d) + np.outer(q[:, 1], p))
    h = CL_HANDLE
    cv.stroke(X(np.stack([h['a'], np.zeros(len(h['a']))], 1)), np.asarray(h['w']) * s)
    cv.stroke(X([(29.0, 0.0), (32.5, 0.0)]), np.array([4.9, 4.9]) * s)
    blade = S.fillet_loop(S.ccw(X(CL_BLADE)), 1.2 * s, .4)
    cv.inside = np.maximum(cv.inside, _sdist(cv, blade))
    (ha, hb), hr = CL_HOLE
    hole = _ellipse(X([(ha, hb)])[0], hr * s, hr * s, 0, 32)
    cv.inside = np.minimum(cv.inside, -_sdist(cv, hole))
    for a, k in CL_NICKS:
        bite = X([(a - 1.5 * k, 17.6), (a + 1.2 * k, 17.6), (a + .2 * k, 16.3 - 1.6 * k)])
        cv.inside = np.minimum(cv.inside, -_sdist(cv, bite))
    lw = max(.07, .16 * s)
    cv.line(X([(35.0, 11.6), (50.0, 12.7), (66.0, 12.4), (71.5, 9.8), (72.6, 3.5)]), lw, 'cut')       # bevel
    cv.line(X([(33.5, -1.1), (71.5, -1.1)]), lw * .9, 'cut')                                          # spine
    cv.line(X([(29.0, -4.6), (29.0, 4.6)]), lw, 'cut'); cv.line(X([(32.5, -4.6), (32.5, 4.6)]), lw, 'cut')   # bolster
    for a in (8.0, 16.5, 24.5):
        cv.line(_ellipse(X([(a, 0.0)])[0], 1.25 * s, 1.25 * s, 0, 20), lw * .9, 'cut')                 # rivets
    return blade


def chain(cv, p0, p1, sag, s=1.0, pitch=4.8):
    """Chain hung between two points: alternate face-on oval links and edge-on links, interlocked."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = np.linalg.norm(p1 - p0)
    n = max(2, int(round(L / (pitch * s))))
    t = np.linspace(0, 1, 4 * n + 1); pts = p0 + np.outer(t, p1 - p0); pts[:, 1] -= sag * 4 * t * (1 - t)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    for k in range(n):
        sm = (k + .5) / n * seg[-1]; c = np.array([np.interp(sm, seg, pts[:, 0]), np.interp(sm, seg, pts[:, 1])])
        i = min(int(np.searchsorted(seg, sm)), len(pts) - 1); j = max(i - 1, 0); tg = pts[i] - pts[j] if i != j else p1 - p0
        ang = np.arctan2(tg[1], tg[0]); half = seg[-1] / n * .5 + .9 * s
        if k % 2 == 0:
            ring = _ellipse(c, half, 1.75 * s, ang, 36); cv.stroke(ring, np.full(len(ring), .62 * s))
        else:
            dd = np.array([np.cos(ang), np.sin(ang)]); cv.stroke(np.array([c - dd * half, c + dd * half]), np.array([.85, .85]) * s)


def meat_hook(cv, eye, s=1.0):
    """A J meat hook: eye, tapering shank, deep bowl and a sharp point turned up."""
    e = np.asarray(eye, float)
    ring = _ellipse(e, 1.7 * s, 1.7 * s, 0, 28); cv.stroke(ring, np.full(len(ring), .6 * s))
    shank = np.array([e + (0, -1.8 * s), e + (0, -7.0 * s), e + (.2 * s, -10.5 * s)])
    cv.stroke(shank, np.array([1.05, 1.2, 1.25]) * s)
    c = e + np.array([3.9 * s, -10.5 * s]); th = np.radians(np.linspace(180, 380, 40)); r = 3.9 * s
    bowl = c + r * np.stack([np.cos(th), np.sin(th)], 1)
    cv.stroke(bowl, np.linspace(1.25, .5, len(bowl)) * s)
    tip = bowl[-1] + np.array([-.6 * s, 2.6 * s])
    cv.stroke(np.array([bowl[-1], tip]), np.array([.5, .04]) * s)
    cv.line(bowl[4:-6] + np.array([0, 0]) * s, max(.06, .12 * s), 'cut')       # a worn wire line along the bowl


def emblem(cvb, cvf, cvt, cx, cross_v, s, swag_to=None, ring_v=None, angle=17.0, cross_a=30.5, chain_top=None, hook_s=None):
    """Crossed cleavers (cvb behind, cvf in front), crossed at their bolsters so the blades stand up and apart, with the
    hook on its chain hung in front (cvt): either a short drop from chain_top or swags to the given points."""
    ang = np.radians(angle); hs = s if hook_s is None else hook_s
    bx = cx - cross_a * s * np.cos(ang); by = cross_v - cross_a * s * np.sin(ang)
    cleaver(cvb, (2 * cx - bx, by), np.pi - ang, -1, s)
    front = cleaver(cvf, (bx, by), ang, 1, s)
    eye_v = cross_v + 13.0 * s if ring_v is None else ring_v
    meat_hook(cvt, (cx, eye_v), hs)
    if chain_top is not None:
        chain(cvt, (cx, chain_top), (cx, eye_v + 1.2 * hs), 0.0, hs)
    if swag_to is not None:
        for q in swag_to:
            chain(cvt, q, (cx + np.sign(q[0] - cx) * 1.8 * hs, eye_v + .4 * hs), 3.2 * hs, hs)
    return front


def hang_cleaver(cv, hole, ang, nose_right, s):
    """A cleaver hung by its hole, blade edge down; ang is the spine's tilt from level (nose up), under 20 degrees."""
    a = np.radians(ang); d = np.array([np.cos(a), np.sin(a)]) if nose_right else np.array([-np.cos(a), np.sin(a)])
    flip = -1 if nose_right else 1; p = np.array([-d[1], d[0]]) * flip
    (ha, hb), _ = CL_HOLE
    origin = np.asarray(hole, float) - s * (ha * d + hb * p)
    return cleaver(cv, origin, np.arctan2(d[1], d[0]), flip, s)


def butcher_rail(cvb, cvf, cvt, u0, u1, rail_v, items, w=2.4):
    """A butcher's rail on two wall brackets (cvb), cleavers hung from it on S-links (cvf, chains cvt) and meat hooks (cvt).
    items: ('cleaver', hole_u, hole_v, ang, nose_right, s) or ('hook', eye_u, eye_v, s); nothing crosses."""
    cvb.stroke(np.array([(u0, rail_v), (u1, rail_v)]), np.array([w, w]))
    for ue in (u0, u1):
        cvb.stroke(np.array([(ue, rail_v - 1.6 * w), (ue, rail_v + 2.4 * w)]), np.array([1.5 * w, 1.5 * w]))
        cvb.stroke(np.array([(ue - .9 * w, rail_v + 2.4 * w), (ue + .9 * w, rail_v + 2.4 * w)]), np.array([.9 * w, .9 * w]))
        cvb.line(_ellipse((ue, rail_v + 2.4 * w), .35 * w, .35 * w, 0, 16), .07 * w, 'cut')
    for it in items:
        if it[0] == 'cleaver':
            _, hu, hv, ang, nr, s = it
            hang_cleaver(cvf, (hu, hv), ang, nr, s)
            chain(cvt, (hu, rail_v - .3 * w), (hu, hv + .9 * s), 0.0, max(.45, s * .9), pitch=4.2)
        else:
            _, eu, ev, s = it
            meat_hook(cvt, (eu, ev), s)
            chain(cvt, (eu, rail_v - .3 * w), (eu, ev + 1.2 * s), 0.0, s)


# ------------------------------------------------------------------------------------------------ relief panels
def _saw_band(cv, outline, t, b0, b1, pitch, gap):
    """Interlocking raked saw teeth in the band b0 <= inset t <= b1 along the outline."""
    o = S.densify(np.asarray(outline, float), .25); o = np.vstack([o, o[:1]])
    sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]
    n = int(round(sl[-1] / pitch)); pitch = sl[-1] / n                         # a whole number of teeth round the loop
    mark = np.zeros((cv.h, cv.w), bool); sval = np.zeros((cv.h, cv.w), np.float32)
    ix = np.clip((o[:, 0] * cv.ppm).astype(int), 0, cv.w - 1); iy = np.clip((o[:, 1] * cv.ppm).astype(int), 0, cv.h - 1)
    mark[iy, ix] = True; sval[iy, ix] = sl
    _, idx = distance_transform_edt(~mark, return_indices=True)
    sm = sval[idx[0], idx[1]]
    f = np.mod(sm / pitch, 1.0); wrap = np.minimum(f, 1 - f) * pitch
    bw = b1 - b0; w = (t - b0) / bw
    ha = ss(0, .3, (f * (1 - 2 * gap / bw) - w) * bw)                              # outer row, teeth raked one way
    hb = ss(0, .3, (w - f * (1 - 2 * gap / bw) - 2 * gap / bw) * bw)               # inner row fills the other side
    band = ss(b0, b0 + .3, t) * (1 - ss(b1 - .3, b1, t))
    return np.maximum(ha, hb) * band * ss(gap * .6, gap * .6 + .25, wrap)


def _panel(outline_model, U0, V0, W, H, ppm, k, layout):
    cv = E.Canvas(W, H, ppm=ppm)
    outline = np.asarray(outline_model, float) - (U0, V0)
    t = _sdist(cv, outline)
    cvb, cvf, cvt = (E.Canvas(W, H, ppm=ppm) for _ in range(3))
    front = layout(cvb, cvf, cvt)
    sh = .9 * k + .1
    rb = ss(-.05, sh, cvb.inside) ** .8; rf = ss(-.05, sh, cvf.inside) ** .8; rt = ss(-.05, sh, cvt.inside) ** .8
    mf = ss(-.25, .15, cvf.inside); mt = ss(-.25, .15, cvt.inside)
    field = ss(9.2 * k, 9.2 * k + .4, t)
    emb = np.maximum.reduce([.6 * rb * (1 - mf) * (1 - mt), .8 * rf * (1 - mt), rt]) * field
    step = (1 - ss(.0, .35 * k + .05, np.abs(cvf.inside))) * (rb > .3) * (1 - mt)     # the front cleaver's edge over the back one
    cut = np.maximum.reduce([cvb.cut * (1 - mf) * (1 - mt), cvf.cut * (1 - mt), cvt.cut, step]) * field
    saw = _saw_band(cv, outline, t, 1.9 * k, 7.1 * k, 6.0 * k, .45 * k + .05)
    # the stepped corners scramble the tooth phase: each corner gets a plain bevelled block with a domed rivet instead
    X, Y = cv.grid(); lo, hi = outline.min(0), outline.max(0); R = 16.0 * k + 1.0
    inband = ss(1.9 * k, 1.9 * k + .3, t) * (1 - ss(7.1 * k - .3, 7.1 * k, t))
    corner = np.zeros_like(t); dome = np.zeros_like(t)
    for cu, cvv in ((lo[0], lo[1]), (hi[0], lo[1]), (lo[0], hi[1]), (hi[0], hi[1])):
        cm = (np.maximum(np.abs(X - cu), np.abs(Y - cvv)) < R) & (inband > .5)
        if not cm.any(): continue
        corner = np.maximum(corner, (np.maximum(np.abs(X - cu), np.abs(Y - cvv)) < R).astype(np.float32))
        mu, mv = X[cm].mean(), Y[cm].mean(); rr = 1.6 * k + .5
        dome = np.maximum(dome, np.sqrt(np.clip(1 - ((X - mu) ** 2 + (Y - mv) ** 2) / rr ** 2, 0, 1)))
    corner = gaussian_filter(corner, .6 * ppm * k) > .5
    block = inband * corner * ss(.1, .5 * k + .2, np.minimum(t - 1.9 * k, 7.1 * k - t))
    saw = saw * (1 - corner)
    rim = ss(.15, .45, t) * (1 - ss(1.25 * k, 1.25 * k + .3, t))
    bead = ss(7.7 * k, 7.7 * k + .25, t) * (1 - ss(8.5 * k, 8.5 * k + .25, t))
    cv.relief = np.maximum.reduce([emb, .85 * saw, .62 * block + .38 * dome * inband, rim, .8 * bead]).astype(np.float32)
    cv.rim = rim; cv.cut = cut.astype(np.float32); cv.sdist = t
    cv.enamel = (field * (1 - ss(.0, .15, emb))).astype(np.float32)
    orn = cv.relief > .04
    cv.gap = (distance_transform_edt(~orn) / ppm).astype(np.float32)
    cv.band = (ss(1.4 * k, 1.7 * k, t) * (1 - field)).astype(np.float32)       # the dark recessed iron between the teeth
    return cv


RP = dict(U0=M.PANEL_R['z'][0] - 2.0, V0=M.PANEL_R['y'][0] - 2.0, W=140.0, H=64.0, ppm=10.0)
SP = dict(U0=M.SH_PANEL['z'][0] - 2.0, V0=M.SH_PANEL['y'][0] - 2.0, W=96.0, H=31.0, ppm=14.0)


@lru_cache(maxsize=None)
def rec_panel():
    def layout(cvb, cvf, cvt):      # rail with two cleavers hung blade-down and a meat hook between: nothing crosses
        return butcher_rail(cvb, cvf, cvt, 19.0, 121.0, 47.5,
                            [('cleaver', 57.0, 33.5, 13.0, True, .62), ('hook', 67.0, 39.0, 1.1),
                             ('cleaver', 85.0, 35.0, 6.0, False, .62)])
    return _panel(M.rec_panel_outline(), RP['U0'], RP['V0'], RP['W'], RP['H'], RP['ppm'], 1.0, layout)


@lru_cache(maxsize=None)
def sh_panel():
    k = .5

    def layout(cvb, cvf, cvt):
        return butcher_rail(cvb, cvf, cvt, 26.0, 70.0, 22.3, [('cleaver', 59.0, 17.2, 9.0, True, .4)], w=1.4)
    return _panel(M.sh_panel_outline(), SP['U0'], SP['V0'], SP['W'], SP['H'], SP['ppm'], k, layout)


def panel_sample(cv, P, z, y, name):
    return cv.sample(z - P['U0'], y - P['V0'], getattr(cv, name))


# ------------------------------------------------------------------------------------------------ the chopping block faces
FR = M.FACE_R + 1.0


@lru_cache(maxsize=None)
def face_canvas(side):
    W = 2 * FR; cv = E.Canvas(W, W, ppm=10.0); rng = np.random.default_rng(101 if side > 0 else 131)
    X, Y = cv.grid(); c = np.array([FR, FR])
    pith = c + rng.normal(0, 2.5, 2)
    px, py = X - pith[0], Y - pith[1]; rho = np.hypot(px, py); th = np.arctan2(py, px)
    P2 = np.stack([X, Y, np.zeros_like(X)], -1)
    ph = rng.uniform(0, 2 * np.pi, 3)
    rr = rho * (1 + .035 * np.sin(3 * th + ph[0]) + .02 * np.sin(5 * th + ph[1]) + .012 * np.sin(9 * th + ph[2]))
    rr = rr + 1.6 * (fbm(P2 * .06, 3, seed=7 + side) - .5)
    k = (np.clip(rr, 0, None) / FR) ** 1.18 * 31.0                       # rings tighten toward the bark
    fr = np.mod(k, 1.0)
    cv.late = (ss(.62, .9, fr) * (1 - ss(.94, 1.0, fr))).astype(np.float32)
    cv.rho = np.hypot(X - c[0], Y - c[1]).astype(np.float32)
    # radial checks from near the pith, each a tapering crack that wanders a little
    chk = np.zeros_like(X, np.float32); cv.gold = chk
    for a0 in rng.uniform(0, 2 * np.pi, 5):
        r0, r1 = rng.uniform(2, 7), rng.uniform(28, FR - 2.5)
        rs = np.linspace(r0, r1, 24); a = a0 + np.cumsum(rng.normal(0, .03, len(rs)))
        pts = pith + np.stack([rs * np.cos(a), rs * np.sin(a)], 1)
        for i in range(len(pts) - 1):
            cv.line(pts[i:i + 2], .05 + .32 * (1 - i / len(pts)) * rng.uniform(.6, 1.0), 'gold')
    # cleaver scores: random lengths and directions, thicker toward the centre where the work is done
    # short knife and cleaver scores in a few working directions, thicker and denser toward the centre where the work is done
    dirs = rng.uniform(0, np.pi, 3)
    for _ in range(200):
        r = (FR - 5) * rng.random() ** .7; a = rng.uniform(0, 2 * np.pi); q = c + r * np.array([np.cos(a), np.sin(a)])
        L = rng.uniform(3, 11) * (1.25 - .55 * r / FR)
        d = dirs[rng.integers(3)] + rng.normal(0, .25) if rng.random() < .75 else rng.uniform(0, np.pi)
        u = np.array([np.cos(d), np.sin(d)])
        cv.line(np.array([q - u * L / 2, q + u * L / 2]), rng.uniform(.06, .15), 'cut')
    for _ in range(10):                                                  # a few deep chops
        r = (FR - 10) * rng.random() ** 1.2; a = rng.uniform(0, 2 * np.pi); q = c + r * np.array([np.cos(a), np.sin(a)])
        L = rng.uniform(4, 8); d = rng.uniform(0, np.pi); u = np.array([np.cos(d), np.sin(d)])
        cv.line(np.array([q - u * L / 2, q + u * L / 2]), rng.uniform(.4, .65), 'cut')
    blur = gaussian_filter(cv.cut, 2.2)
    cv.halo = np.clip(blur * 2.2 - cv.cut, 0, 1).astype(np.float32)     # crushed bright fibres beside each cut
    cv.stain = np.clip(np.exp(-(cv.rho / 31.0) ** 2) * (.8 + 1.0 * (fbm(P2 * .05, 3, seed=19 + side) - .5)) +
                       .5 * gaussian_filter(np.maximum(cv.cut, cv.gold), 3.0) * np.exp(-(cv.rho / 34.0) ** 2), 0, 1).astype(np.float32)
    return cv


def face_sample(side, z, y, name):
    cv = face_canvas(side); return cv.sample(z - M.DRUM_C[2] + FR, y - M.DRUM_C[1] + FR, getattr(cv, name))


# ------------------------------------------------------------------------------------------------ materials
def steel(ctx, tone, seed, rust=.35):
    P = ctx.P; cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss)
    brush = value(P * (1.4, 1.4, .03), seed); t = fbm(P * .03, 3, seed=seed + 1)
    cavity = 1 - ss(.5, .92, ctx.ao); edge = ss(.02, .08, cvx)
    cav = 1 - ss(.35, .9, ctx.ao); t2 = fbm(P * .09, 2, seed=seed + 2)
    a = tone * (.85 + .3 * brush)[..., None]
    a = mix(a, BLUE, .3 * (1 - edge))                                    # old bluing
    a = mix(a, GUN_DARK, .5 * cavity + .2 * t)
    a = mix(a, SOOT, .35 * ss(.45, .75, t2) + .45 * cav * ss(.3, .6, t2 + .2))   # grime: nothing factory-clean
    a = mix(a, RUST, (rust + .25) * cav * ss(.4, .75, t))
    a = mix(a, GUN_EDGE, .6 * edge)
    gloss = .42 + .15 * brush + .2 * edge - .2 * cavity - .12 * ss(.45, .75, t2)
    depth = .006 * (brush - .5)
    return a, gloss, depth


def brass(ctx, seed, wear=0.0, axis_s=None):
    P = ctx.P; cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss)
    t = fbm(P * .05, 3, seed=seed); g = value(P * .8, seed + 3)
    cavity = 1 - ss(.45, .9, ctx.ao)
    hi = np.clip(ss(.008, .05, cvx) + wear, 0, 1)
    tarn = ss(.45, .8, t) * (1 - .8 * hi)
    a = mix(BRASS, BRASS_TARN, .55 * tarn)
    a = mix(a, BRASS_BRIGHT, .75 * hi)
    a = mix(a, BRASS_DEEP, .6 * cavity)
    gloss = .55 + .25 * hi - .2 * tarn - .2 * cavity
    depth = .012 * (g - .5)
    if axis_s is not None:                                               # turned lathe lines round the weight
        lathe = .5 + .5 * np.sin(axis_s * 2 * np.pi / .55)
        a = a * (.95 + .08 * lathe)[..., None]; depth = depth + .006 * lathe
    return a, gloss, depth


def tile(ctx, u, v, seed, w=16.0, h=16.0):
    """Old butcher's-shop wall tile: square glazed tiles on a straight stacked grid at (u, v) mm (v up the wall), yellowed and
    greyed, finely crazed, dark grime-filled grout, grease runs down the wall, chipped corners to the iron, a few cracked tiles."""
    P = ctx.P
    row = np.floor(v / h); col = np.floor(u / w)
    fu = u - col * w; fv = v - row * h
    du = np.minimum(fu, w - fu); dv = np.minimum(fv, h - fv); edge = np.minimum(du, dv)
    grout = 1 - ss(.4, .8, edge)
    r1, r2, r3, r4, r5 = (_hash(row, col, seed + i) for i in range(5))
    cu = np.where(r2 < .5, fu, w - fu); cvv = np.where(r3 < .5, fv, h - fv)
    rough = fbm(P * .5, 2, seed=seed + 9) - .5
    rad = 1.8 + 2.6 * r4
    chip = (r1 < .3) * (1 - ss(rad - .3, rad + .3, np.hypot(cu, cvv) + 2.0 * rough))
    echip = ss(.64, .7, value(P * (.25, .25, .25), seed + 11)) * (1 - ss(.5, 1.4, edge + 1.6 * rough))
    chip = np.clip(np.maximum(chip, echip), 0, 1) * (1 - grout * .7)
    # a few cracked tiles: one wandering hairline right across the tile
    ca = r4 * np.pi; cd = np.abs((fu - w / 2) * np.sin(ca) - (fv - h / 2) * np.cos(ca) + (r5 - .5) * 4.0 + 1.2 * rough)
    crack = ((r1 > .3) & (r1 < .42)) * (1 - ss(.05, .2, cd)) * (1 - grout)
    big = fbm(P * .02, 3, seed=seed + 3)
    yel = np.clip(.45 + ss(.3, .7, big) * .45 + .15 * r2, 0, 1)
    c1 = np.abs(fbm(P * .3, 3, seed=seed + 4) - .5)
    craze = 1 - ss(.0, .018, c1)
    grime = (1 - ss(.5, 3.2, edge)) * ss(.2, .6, fbm(P * .08, 2, seed=seed + 6) + .2)
    film = ss(.3, .7, fbm(P * .035, 3, seed=seed + 12))
    Q = np.stack([u * .32, v * .012, np.zeros_like(u)], -1)                  # grease runs: long and thin, down the wall
    runs = ss(.58, .8, value(Q, seed + 13)) * (.35 + .65 * ss(5.0, 55.0, v)) * ss(.3, .6, fbm(P * .06, 2, seed=seed + 14) + .1)
    cavity = 1 - ss(.45, .9, ctx.ao)
    a = GLAZE * (.95 + .08 * (r3 - .5))[..., None]
    a = mix(a, GLAZE_YEL, .7 * yel)
    a = mix(a, GLAZE_GREY, .45 * ss(.4, .75, fbm(P * .045, 2, seed=seed + 8)))
    a = mix(a, CRAZE, .4 * craze)
    a = mix(a, GREASE, .65 * runs)
    a = mix(a, GRIME, np.clip(.75 * grime + .45 * cavity + .3 * film, 0, 1))
    a = mix(a, GROUT_DEEP, .85 * crack)
    a = mix(a, mix(GROUT, GROUT_DEEP, ss(.3, .7, big)), grout)
    rusty = ss(.4, .65, fbm(P * .12, 2, seed=seed + 10))
    a = mix(a, mix(IRON_DARK, RUST, .6 * rusty), chip)
    gloss = (.74 - .2 * craze - .35 * grime - .2 * film + .1 * runs) * (1 - grout) * (1 - chip) + .1 * grout + .3 * chip
    pillow = .22 * ss(.0, 2.4, edge)
    depth = pillow - .5 * grout - .55 * chip - .02 * craze - .12 * crack
    return a, gloss, depth, chip


def saw_frieze(u, v, H, pitch):
    """Etched band of interlocking raked saw teeth in 0 <= v <= H along u: (engraved line, bright lower teeth, band mask)."""
    f = np.mod(u / pitch, 1.0)
    band = ss(-.2, .2, v) * (1 - ss(H - .2, H + .2, v))
    d_rake = np.abs(v - H * f) / np.sqrt(1 + (H / pitch) ** 2)
    d_drop = np.minimum(f, 1 - f) * pitch
    d_edge = np.minimum(np.abs(v), np.abs(v - H))
    line = (1 - ss(.22, .5, np.minimum(np.minimum(d_rake, d_drop), d_edge))) * ss(-.7, -.3, v) * (1 - ss(H + .3, H + .7, v))
    lower = ss(-.15, .15, H * f - v) * band
    return line, lower, band


def bakelite(ctx, seed, cheq, palm=None):
    P = ctx.P
    mot = fbm(P * (.09, .09, .09), 3, seed=seed); fleck = value(P * 1.6, seed + 1)
    scar = ss(.8, .86, value(P * .5, seed + 2)) * ss(.4, .7, fbm(P * .04, 2, seed=seed + 4))      # faint scuffs, not grain
    chip = ss(.66, .72, value(P * .22, seed + 5)) * ss(.02, .07, gaussian_filter(ctx.cvx, ctx.ss))
    cavity = 1 - ss(.5, .92, ctx.ao)
    a = mix(BAKE, BAKE_MOTTLE, .45 * ss(.4, .8, mot))
    a = mix(a, BAKE_DARK, .3 * ss(.55, .8, fleck) + .5 * cavity)
    a = mix(a, BAKE_SCAR, .18 * scar + .6 * chip)
    worn = np.clip(ss(.01, .05, gaussian_filter(ctx.cvx, ctx.ss)) + (palm if palm is not None else 0.), 0, 1)
    a = mix(a, BAKE_DARK, .65 * worn)                                    # handled to black
    gloss = .6 - .2 * scar - .35 * chip - .1 * cavity + .12 * worn
    depth = -.02 * scar - .2 * chip
    if cheq is not None:
        panel, groove, border = cheq
        a = mix(a, BAKE_DARK, .85 * groove * panel + .75 * border)
        gloss = gloss - .25 * groove * panel - .2 * border
        depth = depth - .18 * groove * panel - .3 * border
    return a, gloss, depth


def chequer(z, y, n, zb, zf, ylo, yhi, pitch=1.7):
    inset = np.minimum.reduce([y - ylo, yhi - y, z - zb, zf - z])
    side = ss(.5, .75, np.abs(n[..., 0]))
    panel = ss(.0, .4, inset) * side
    p = (z + y) / (pitch * np.sqrt(2)); q = (z - y) / (pitch * np.sqrt(2))
    d = np.minimum(np.minimum(np.mod(p, 1), 1 - np.mod(p, 1)), np.minimum(np.mod(q, 1), 1 - np.mod(q, 1))) * pitch
    groove = 1 - ss(.1, .3, d)
    border = (1 - ss(.25, .55, np.abs(inset + .9))) * side
    return panel, groove, border


# ------------------------------------------------------------------------------------------------ paint
def paint(ctx):
    c = ctx.chart; m = c.material; nm = c.name
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); n = ctx.N
    depth = np.zeros_like(x)
    if m == 'rec':
        ax = np.abs(x)
        flank = np.abs(n[..., 0]) >= np.abs(n[..., 1])
        u = np.where(flank, z + 64.0 + np.where(x > 0, 0.0, 7.5), z + 49.0)
        v = np.where(flank, y - 9.0, x + 100.0)
        a, gloss, depth, chip = tile(ctx, u, v, 3)
        wall = (ax < M.RHW - .3) & (ax > 15.0) & (y < 76.5)                      # the cut edges of the port and the slot
        under = n[..., 1] < -.6
        raw = np.clip(wall + under, 0, 1).astype(np.float32)
        sa, sg, sd = steel(ctx, IRON, 21, rust=.6)
        a = mix(a, sa, raw); gloss = gloss * (1 - raw) + sg * raw; depth = depth * (1 - raw) + sd * raw
        return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .06, .88), height=(np.asarray(depth) * .001).astype(np.float32),
                    metallic=0.)     # glazed tile; the bare iron in the chips is set darker instead (metallic is per chart)
    if m == 'panel':
        shp = nm.startswith('shpanel')
        cv, Pd, xface = (sh_panel(), SP, M.SH_PANEL_X[1]) if shp else (rec_panel(), RP, M.PANEL_X[1])
        a, gloss, depth = steel(ctx, IRON, 31 if shp else 33, rust=.5)
        face = ss(.85, .97, np.abs(n[..., 0])) * ss(xface - .3, xface - .1, np.abs(x))
        smp = lambda k: panel_sample(cv, Pd, z, y, k) * face  # noqa: E731
        rel, rim, cut, enam, band = (smp(k) for k in ('relief', 'rim', 'cut', 'enamel', 'band'))
        gap = panel_sample(cv, Pd, z, y, 'gap')
        t = fbm(P * .07, 3, seed=37)
        high = ss(.5, .95, rel) * ss(.25, .65, fbm(P * .11, 2, seed=39) + .2)
        # ground: dark pitted, grimed iron; the relief stands out of it shaded at its foot and rubbed bright on its bevels and tops
        pits = ss(.66, .76, fbm(P * .9, 2, seed=45)) * enam
        grime = (1 - ss(.0, 1.6, gap)) * enam * ss(.2, .6, fbm(P * .1, 2, seed=43) + .2)
        bevel = ss(.06, .3, rel) * (1 - ss(.55, .9, rel))
        foot = ss(.0, .06, rel) * (1 - ss(.08, .3, rel))
        rub = ss(.25, .6, fbm(P * .11, 2, seed=39) + .2)
        ground = mix(IRON_DARK * (.75 + .3 * t)[..., None], RUST_DEEP, .35 * ss(.5, .8, fbm(P * .09, 2, seed=47)))
        a = mix(a, ground, enam)
        a = mix(a, SOOT, .55 * grime + .5 * pits)
        a = mix(a, IRON * (.8 + .4 * t)[..., None], ss(.05, .3, rel) * face)
        a = mix(a, IRON_BRIGHT, (.45 * bevel * rub + .2 * high) * face)
        a = mix(a, SOOT, .45 * ss(.5, .75, fbm(P * .2, 2, seed=49)) * ss(.05, .3, rel) * face)
        a = mix(a, IRON_BRIGHT, .25 * rim)
        a = mix(a, IRON_DARK, .75 * band * (1 - ss(.05, .3, rel)))
        a = mix(a, IRON_DARK * .6, .6 * foot * face)
        a = mix(a, IRON_DARK, .8 * cut)
        gloss = gloss * (1 - face) + face * (.34 + .35 * high + .25 * bevel * rub + .2 * rim - .15 * band - .2 * cut - .15 * pits - .15 * grime)
        depth = depth + face * (.9 * rel + .25 * rim - .25 * band - .15 * cut - .12 * pits)
        return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .06, .88), height=(np.asarray(depth) * .001).astype(np.float32),
                    metallic=metallic(c))
    if m == 'endgrain':
        side = 1 if x.mean() > 0 else -1
        late, cut, halo, stain, chk, rho = (face_sample(side, z, y, k) for k in ('late', 'cut', 'halo', 'stain', 'gold', 'rho'))
        t = fbm(P * .04, 3, seed=51); fib = value(P * (2.0, 2.0, 2.0), 53)
        a = mix(OIL_DARK, EARLY * .75, .45 * (1 - late))                    # oil-black block; the early wood shows the rings
        a = mix(a, SAP * .6, .25 * ss(M.FACE_R - 8.0, M.FACE_R - 2.0, rho) * (1 - .5 * late))
        a = mix(a, OIL_DARK * .6, .1 * (t - .2) + .6 * np.exp(-(rho / 26.0) ** 2))      # soaked darkest in the middle
        a = a * (.92 + .16 * fib)[..., None]
        a = mix(a, mix(STAIN, STAIN_DEEP, ss(.4, .9, stain)), .5 * stain)
        a = mix(a, FRESH, np.clip(.45 * cut + .2 * halo, 0, 1))            # knife scores open fresh, lighter wood
        a = mix(a, CHECK, chk)                                              # radial drying checks: black
        gloss = .4 + .1 * (t - .5) + .12 * stain - .25 * cut - .25 * chk - .1 * halo
        dish = -.6 * np.exp(-(rho / 30.0) ** 2)
        depth = dish - .03 * late - .55 * cut - .8 * chk + .05 * halo + .04 * (fib - .5)
        return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .06, .8), height=(np.asarray(depth) * .001).astype(np.float32), metallic=0.)
    if m == 'bakelite':
        if nm.startswith('fgrip'):
            cq = chequer(z, y, n, M.fgrip_back(y) + 5.0, M.fgrip_front(y) - 7.0, -86.0, -14.0)
            a, gloss, depth = bakelite(ctx, 61, cq)
        else:
            cq = chequer(z, y, n, M.grip_back(y) + 6.0, M.grip_front(y) - 9.0, -112.0, -20.0)
            palm = .7 * ss(.3, .7, -n[..., 2]) * ss(-95.0, -45.0, y)          # the palm swell at the backstrap
            a, gloss, depth = bakelite(ctx, 63, cq, palm)
    elif m == 'brass_weight':
        if nm.startswith('knob'):
            s_ax = -x; wear = .35 * ss(.3, .8, np.abs(n[..., 0]))
        else:
            s_ax = -(z - M.BUTT_Z[0]); wear = .4 * ss(.3, .8, -n[..., 2])
        a, gloss, depth = brass(ctx, 71, wear, s_ax)
    elif m in ('brass', 'shellbrass'):
        a, gloss, depth = brass(ctx, 73 if m == 'brass' else 75, .3 if nm.startswith('screw') else 0.0)
    elif m == 'band':
        a, gloss, depth = steel(ctx, srgb('#3a3c3f'), 81, rust=.6)
        dents = ss(.5, .8, fbm(P * .07, 2, seed=83))                   # broad dents
        dk = ss(.72, .8, value(P * .18, 85))                              # a few sharp knocks
        redge = ss(.015, .06, gaussian_filter(ctx.cvx, ctx.ss)) * ss(.35, .65, fbm(P * .15, 2, seed=87) + .1)
        a = mix(a, GUN_DARK, .3 * dents + .4 * dk)
        a = mix(a, RUST, .7 * redge); a = mix(a, RUST_DEEP, .4 * redge * dk)
        depth = depth - .45 * dents - .35 * dk
        gloss = gloss - .1 - .2 * redge
    elif m == 'cavity':
        a = np.broadcast_to(GUN_DARK * .5, P.shape).copy(); gloss = np.full_like(x, .2)
    else:   # rec_in, steel, steel_dark, shroud, fin, frame, neck, boltsteel
        tone = {'steel': srgb('#3b3e42'), 'boltsteel': srgb('#55595e'), 'steel_dark': srgb('#1d1f22'), 'rec_in': GUN_DARK,
                'fin': srgb('#34373b'), 'neck': srgb('#2a2c2f')}.get(m, GUNMETAL)
        a, gloss, depth = steel(ctx, tone, {'shroud': 23, 'fin': 25, 'frame': 27}.get(m, 29))
        frieze = None
        if nm.startswith('housing.c'):            # the lower housing flanks: a saw-tooth frieze the length of the strip
            frieze = saw_frieze(z + 60.6, y + 3.2, 7.4, 7.0)
        elif nm.startswith('shroud.f2'):          # the shroud top, in the shooter's view
            frieze = saw_frieze(z - 198.0, x + 5.0, 10.0, 8.0)
        if frieze is not None:
            line, lower, band = frieze
            rub = ss(.3, .7, fbm(P * .09, 2, seed=97) + .15)
            a = mix(a, GUN_DARK, .55 * band * (1 - lower))
            a = mix(a, IRON_BRIGHT, .55 * lower * rub)
            a = mix(a, IRON_DARK, .85 * line)
            gloss = gloss + .2 * lower * rub - .15 * line
            depth = depth - .12 * line + .04 * lower
        if m == 'shroud':                         # old heat: a faint straw-and-blue bloom toward the nose
            heat = ss(260.0, 350.0, z) * ss(.4, .7, fbm(P * .05, 2, seed=91))
            a = mix(a, srgb('#3a3346'), .35 * heat)
    return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .06, .86), height=(np.asarray(depth) * .001).astype(np.float32),
                metallic=metallic(c))


def preview(out):
    """Flat pictures of the canvases: both relief panels and both chopping-block faces."""
    import os
    from PIL import Image
    os.makedirs(out, exist_ok=True)

    def save(img, name):
        Image.fromarray((np.clip(img[::-1], 0, 1) * 255).astype('u1')).save(os.path.join(out, name))
    for nmp, cv in (('panel-receiver.png', rec_panel()), ('panel-shroud.png', sh_panel())):
        img = np.zeros((*cv.relief.shape, 3), np.float32) + IRON
        img = mix(img, IRON * 1.6, ss(.05, .3, cv.relief)); img = mix(img, IRON_BRIGHT, ss(.55, 1.0, cv.relief) * .7)
        img = mix(img, IRON_DARK, cv.band * (1 - ss(.05, .3, cv.relief)))
        img = mix(img, IRON_DARK * .7, cv.enamel); img = mix(img, IRON_DARK * .4, cv.cut)
        save(img * (cv.sdist > 0)[..., None], nmp)
    for side in (1, -1):
        cv = face_canvas(side)
        a = mix(EARLY, LATE, .8 * cv.late); a = mix(a, OIL_DARK, .45); a = mix(a, FRESH, .35 * cv.halo)
        a = mix(a, STAIN, .8 * cv.stain); a = mix(a, CHECK, np.maximum(.85 * cv.cut, cv.gold))
        save(np.clip(a * 1.6, 0, 1) * (cv.rho < M.FACE_R)[..., None], 'face-%s.png' % ('right' if side > 0 else 'left'))
