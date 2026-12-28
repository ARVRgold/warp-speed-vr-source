"""DT-11 HEMLOCK: a poison garden in silver engraving, bottle-green steel and blackened walnut (original work).

Paints the existing DT-11 model (fine/dt11_model.py) whose mesh and UVs are installed as WeaponSkins/dt11.skinbin.
Metalness is per chart in that skinbin, so `metallic` is Heirloom's. Reuses Heirloom's helpers (fine/paint_dt11.py) and
the engraving canvas (fine/engrave.py); every motif below is new: hemlock umbels, nightshade stars and berries,
foxglove spikes, monkshood hoods, a withered gate under a crescent moon.

Engraving canvases carry one extra layer, `sky` (green enamel ground). The canvas `gold` layer is used for amethyst
enamel (nightshade berries).
"""
import numpy as np
from . import common as C  # noqa: F401  (puts fine on sys.path)
from fine import dt11_model as M, paint_dt11 as H, engrave as E
from fine.noise import fbm, value, smoothstep, mix, srgb

metallic = H.metallic
AO_GROUPS = H.AO_GROUPS

# ------------------------------------------------------------------ colours (linear)
SILVER = np.array([.47, .47, .46], np.float32)        # aged silver, reflectance
SILVER_HI = np.array([.70, .70, .68], np.float32)      # burnished relief tops
TARNISH = np.array([.17, .16, .155], np.float32)      # smoky tarnish
GROUND = np.array([.016, .016, .017], np.float32)      # black-filled cut-away ground
BOTTLE = np.array([.017, .058, .032], np.float32)      # bottle-green over steel, reflectance
BOTTLE_DEEP = np.array([.010, .036, .021], np.float32)
AMETHYST = np.array([.20, .055, .30], np.float32)      # amethyst enamel (on metal: reflectance colour)
SKY = np.array([.010, .042, .024], np.float32)         # green enamel night sky inside the side-plate window
INLAY = np.array([.22, .22, .215], np.float32)
RIB_INLAY = np.array([.26, .26, .255], np.float32)          # silver inlaid in wood or the rib (dielectric charts: pale and glossy)
INLAY_AME = srgb('#3a1650')


# ------------------------------------------------------------------ canvas
def canvas(w, h, ppm=16.0):
    cv = E.Canvas(w, h, ppm); cv.sky = np.zeros_like(cv.cut); return cv


def layers(cv, a, b):
    """relief, cut, amethyst, ground, sky at mm coordinates."""
    rel, cut, ame, gnd = cv.at(a, b); return rel, cut, ame, gnd, cv.sample(a, b, cv.sky)


def disc_layer(cv, c, r, layer):
    cv.line(np.array([c, (c[0] + 1e-3, c[1])]), r, layer)


def path(root, ang, length, bend, n=14, wobble=0.0, rng=None):
    v = np.linspace(0, 1, n); a = ang + bend * v
    if wobble and rng is not None: a = a + wobble * np.sin(v * np.pi * 2 + rng.uniform(0, 6))
    step = length / (n - 1)
    return np.vstack([[root], np.asarray(root) + np.cumsum(np.stack([np.cos(a[:-1]), np.sin(a[:-1])], 1) * step, 0)]), a


def bezier(p0, p1, p2, n=16):
    k = np.linspace(0, 1, n)[:, None]; p0, p1, p2 = map(np.asarray, (p0, p1, p2))
    return (1 - k) ** 2 * p0 + 2 * k * (1 - k) * p1 + k ** 2 * p2


def unit(a): return np.array([np.cos(a), np.sin(a)])


# ------------------------------------------------------------------ plants
def umbel(cv, tip, ang, r, rng):
    """Hemlock umbel: a fan of rays from the stem tip, each ending in a small dome of florets."""
    n = 7 if r > 1.6 else 5
    for k in range(n):
        off = (k / (n - 1) - .5) * 2.3; L = r * (.72 + .28 * np.cos(off * .9)); a = ang + off * .72
        end = tip + L * unit(a); mid = tip + .55 * L * unit(a + off * .08)
        cv.stroke(bezier(tip, mid, end, 6), np.linspace(.16, .11, 6) * max(1, r / 2.4))
        fr = max(.19, .10 * r)
        for j in range(5):
            b = a + (j - 2) * .55; cv.dot(end + fr * 1.7 * unit(b) * (1 if j != 2 else 1.15), fr)
        cv.dot(end, fr * .9)
    cv.dot(tip, max(.22, .1 * r))


def hemlock_leaf(cv, root, ang, length, rng, side=1):
    """Finely divided hemlock leaf: a midrib with paired lobed leaflets."""
    pts, a = path(root, ang, length, side * .5, 10)
    cv.stroke(pts, np.linspace(.17, .07, 10))
    for i in range(2, 9):
        f = i / 9; L = length * .34 * (1 - f * .7)
        for s in (1, -1):
            lp, lw = E.leaf(pts[i], a[i] + s * .95, L, -s * .35, max(.14, .26 * L)); cv.stroke(lp, lw)


def nightshade_star(cv, c, r, rot, rng):
    """Nightshade flower: five narrow petals swept back from a pointed central cone."""
    for k in range(5):
        a = rot + 2 * np.pi * k / 5; lp, lw = E.leaf(c + .22 * r * unit(a), a, r, .55, max(.16, .27 * r)); cv.stroke(lp, lw)
    cv.stroke(np.array([c - .05 * r * unit(rot), c + .55 * r * unit(rot)]), [.30 * r, .06 * r]); cv.dot(c, .24 * r)


def berries(cv, at, hang, rng, n=4, rb=.55, amethyst=1):
    """A drooping truss of glossy berries; `amethyst` of them enamelled."""
    pts = []
    for k in range(n):
        a = hang + (k - (n - 1) / 2) * .55 + rng.normal(0, .08); L = rb * (2.6 + .9 * rng.random())
        end = at + L * unit(a); cv.stroke(bezier(at, at + .5 * L * unit(a - .3), end, 6), np.full(6, .1 + .05 * rb)); pts.append(end)
    order = rng.permutation(n)
    for i, p in enumerate(pts):
        r = rb * (.85 + .3 * rng.random()); cv.dot(p, r)
        if i in order[:amethyst]: disc_layer(cv, p, r * .78, 'gold')
        else: cv.line(E.arc_pts(p, r * .55, 200, 290) if hasattr(E, 'arc_pts') else _arc(p, r * .55, 200, 290), .05)   # catch-light cut


def _arc(c, r, a0, a1, n=8):
    a = np.radians(np.linspace(a0, a1, n)); return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)


def foxglove(cv, base, ang, length, rng, side=1, n=6):
    """Foxglove spike: a curved stem with tubular bells hanging from one side, buds at the tip."""
    pts, a = path(base, ang, length, -side * .55, 18); cv.stroke(pts, np.linspace(.30, .11, 18))
    s = length / 16
    for k in range(n):
        f = .28 + .62 * k / max(1, n - 1); i = int(f * 17); sc = (1.05 - .5 * f) * length * .2
        if f > .82:
            cv.dot(pts[i] + .35 * sc * unit(a[i] - side * 1.3), .22 * sc + .12); continue
        d = a[i] - side * (1.9 + .15 * rng.random())                      # bells hang outward and down
        at = pts[i]; v = np.linspace(0, 1, 16); ang_b = d - side * .35 * v
        steps = np.stack([np.cos(ang_b), np.sin(ang_b)], 1) * sc / 15; bp = at + np.vstack([[0, 0], np.cumsum(steps[:-1], 0)])
        bw = np.where(v < .18, .09 + .25 * v, .14 + .30 * sc * np.clip((v - .18) / .7, 0, 1) ** .85) * np.where(v > .9, 1.12, 1.0)
        cv.stroke(bp, bw)
        mouth = bp[-1]; nrm = unit(ang_b[-1] + np.pi / 2); back = unit(ang_b[-1] + np.pi); tt = np.linspace(-1.2, 1.2, 9)[:, None]
        cv.line(mouth + .8 * bw[-1] * (np.sin(tt) * nrm + .45 * np.cos(tt) * back), .055)    # the open mouth
        cv.line(bp[5:11], .045)                                              # the tube's crease


def monkshood(cv, base, ang, length, rng, side=1, n=4):
    """Monkshood: an upright stem carrying hooded flowers (tall helmet with a beak) and a palmate leaf at its foot."""
    pts, a = path(base, ang, length, side * .3, 16); cv.stroke(pts, np.linspace(.28, .11, 16))
    s = length / 14
    for k in range(n):
        f = .35 + .6 * k / max(1, n - 1); i = min(15, int(f * 15)); sc = (1.1 - .45 * f) * s * 3.4; d = a[i] + side * (.9 if k % 2 == 0 else -.9)
        at = pts[i] + .25 * unit(d)
        hp, hw = E.leaf(at, d + side * .6, 1.2 * sc, -side * 2.6, .42 * sc); cv.stroke(hp, hw)                  # the helmet curling over
        lp, lw = E.leaf(at, d - side * .5, .7 * sc, side * .5, .2 * sc); cv.stroke(lp, lw)                       # lower petals
        cv.line(hp[2:-3], .05)
    for k in range(5):                                                                                          # palmate leaf
        lp, lw = E.leaf(base, ang + side * .3 + (k - 2) * .55 + np.pi * .5 * 0, length * .28 * (1 - .15 * abs(k - 2)), (k - 2) * .15, length * .07)
        cv.stroke(lp, lw)


def tendril(cv, p, ang, r, direction):
    pts, w, th, u = E.spiral(p + r * unit(ang + np.pi), r, 1.3, direction, ang, 40); cv.stroke(pts, w * .5)


# ------------------------------------------------------------------ poison scroll
def flower_in(cv, kind, c, r, toward, rng):
    """One flower motif grown inside the circle (c, r), its stem rising from the side facing `toward`."""
    base = c + .9 * r * unit(toward); ang = toward + np.pi + rng.normal(0, .25); side = rng.choice([-1, 1])
    if kind == 'umbel':
        tip = c - .05 * r * unit(toward); cv.stroke(bezier(base, (base + tip) / 2 + .25 * r * unit(ang + np.pi / 2), tip, 10), np.linspace(.32, .2, 10) * max(1, r / 3.5))
        umbel(cv, tip, ang, .82 * r, rng)
        hemlock_leaf(cv, (base * .6 + tip * .4), ang + side * 1.1, .7 * r, rng, side)
    elif kind == 'nightshade':
        pts, a = path(base, ang, 1.25 * r, side * 1.7, 14); cv.stroke(pts, np.linspace(.3, .14, 14) * max(1, r / 3.5))
        nightshade_star(cv, pts[-1], .48 * r, a[-1], rng)
        berries(cv, pts[6], a[6] - side * 1.4, rng, 3 if r < 3.4 else 4, max(.42, .17 * r), 1 if rng.random() < .65 else 0)
        lp, lw = E.leaf(pts[3], a[3] + side * 1.2, .7 * r, side * .4, .26 * r); cv.stroke(lp, lw); cv.line(lp[1:-3], .045)
    elif kind == 'foxglove':
        foxglove(cv, base, ang, 1.75 * r, rng, side, 5 if r < 3.5 else 6)
    else:
        monkshood(cv, base, ang, 1.7 * r, rng, side, 3 if r < 3.5 else 4)


KINDS = ('umbel', 'nightshade', 'foxglove', 'nightshade', 'monkshood', 'umbel', 'nightshade', 'foxglove')


def poison_field(cv, mask, r_max=6.4, r_min=1.05, gap=.12, seed=1, limit=400, fill=.7, flower_min=2.4, every=2):
    """Heirloom's scroll layout (largest empty circle first, stems springing from neighbours, filler leaves), but
    every `every`-th circle large enough grows a poison flower instead of a curled bud."""
    rng = np.random.default_rng(seed); free = mask.copy(); placed = []; X, Y = cv.grid(); direction = 1; k = 0; nk = 0
    for _ in range(limit):
        d = E.distance_transform_edt(free) / cv.ppm; r = float(d.max())
        if r < r_min: break
        cand = np.argwhere(d > r * .97); iy, ix = cand[rng.integers(len(cand))]; r = min(r, r_max); c = np.array([X[iy, ix], Y[iy, ix]])
        tail = None
        if placed:
            near = min(placed, key=lambda p: np.hypot(p[0] - c[0], p[1] - c[1]) - p[2]); v = np.array([near[0] - c[0], near[1] - c[1]]); dist = np.linalg.norm(v)
            theta0 = float(np.arctan2(v[1], v[0])) + rng.normal(0, .18)
            if dist - near[2] - r < 2.5: tail = np.array([near[0], near[1]]) - v / dist * near[2] * .9
        else: theta0 = rng.uniform(0, 2 * np.pi)
        if r >= flower_min and k % every == 1:
            flower_in(cv, KINDS[nk % len(KINDS)], c, r * .95, theta0, rng); nk += 1
            if tail is not None:
                s0 = c + .9 * r * .95 * unit(theta0); mid = (s0 + tail) / 2; cv.stroke(bezier(tail, mid + .15 * np.array([-(s0 - tail)[1], (s0 - tail)[0]]), s0, 9), np.linspace(.22, .3, 9))
        else:
            E.scroll(cv, c, r * .95, direction, theta0, rng, tail)
        k += 1; placed.append((c[0], c[1], r)); direction = -direction
        free &= ((X - c[0]) ** 2 + (Y - c[1]) ** 2) > (r + gap) ** 2
    for _ in range(600):                                                     # filler leaves into the bare ground
        bare = mask & (cv.inside < -.02); d, (iy, ix) = E.distance_transform_edt(bare, return_indices=True); d = d / cv.ppm; r = float(d.max())
        if r < fill: break
        cy, cx = np.unravel_index(np.argmax(d), d.shape); root = np.array([X[iy[cy, cx], ix[cy, cx]], Y[iy[cy, cx], ix[cy, cx]]]); tip = np.array([X[cy, cx], Y[cy, cx]])
        v = tip - root; L = np.linalg.norm(v)
        if L < 1e-3: cv.dot(tip, r * .7); continue
        if False:                                    # a berry pair instead of a leaf
            a = float(np.arctan2(v[1], v[0])); cv.stroke(np.array([root, root + .5 * v]), [.12, .1]); cv.dot(root + .55 * v + .3 * r * unit(a + 1), .5 * r); cv.dot(root + .55 * v - .3 * r * unit(a + 1), .45 * r); continue
        ang = float(np.arctan2(v[1], v[0])); bend = rng.choice([-1, 1]) * rng.uniform(.6, 1.1); length = L + r * .9
        lp, lw = E.leaf(root, ang - bend * .45, length, bend, min(r * .62, .32 * length)); cv.stroke(lp, lw)
        if length > 1.6: cv.line(lp[1:-2], .045)
    return placed


# ------------------------------------------------------------------ side-plate scene
def window_path(cx, by, half, h, n=40):
    """Round-arched window: straight sides, semicircular head. Closed outline (x, y)."""
    yc = by + h - half; a = np.linspace(0, np.pi, n)
    head = np.stack([cx + half * np.cos(a), yc + half * np.sin(a)], 1)
    return np.vstack([[[cx + half, by]], head, [[cx - half, by]]]).astype(np.float32)


def gate_scene(cv, cx, by, half, h, rng):
    """A withered garden gate overgrown with nightshade under a thin crescent moon, inside an arched window."""
    X, Y = cv.grid(); win = window_path(cx, by, half, h)
    inside = E.polygon_mask(cv, window_path(cx, by + .9, half - .9, h - 1.8))
    hz = by + 2.4 + .5 * np.sin((X - cx) * .45) + .25 * np.sin((X - cx) * 1.3 + 1)                       # horizon
    cv.fill(inside, 'panel'); cv.fill(inside & (Y > hz), 'sky')
    cv.stroke(np.vstack([win, win[:1]]), np.full(len(win) + 1, .42))                                    # raised frame
    cv.line(window_path(cx, by - .85, half + .85, h + 1.7), .06, closed=True)
    cv.line(window_path(cx, by + 1.05, half - 1.05, h - 2.1), .05, closed=True)
    # ground: a wavering mound line with weeds
    gx = np.linspace(cx - half + 1.1, cx + half - 1.1, 40); gy = by + 2.4 + .5 * np.sin((gx - cx) * .45) + .25 * np.sin((gx - cx) * 1.3 + 1)
    cv.stroke(np.stack([gx, gy], 1), np.full(40, .34))
    for x0 in np.linspace(cx - half + 2, cx + half - 2, 9):
        y0 = by + 2.4 + .5 * np.sin((x0 - cx) * .45) + .25 * np.sin((x0 - cx) * 1.3 + 1)
        for s in (-1, 1):
            lp, lw = E.leaf(np.array([x0 + s * .2, y0]), np.pi / 2 + s * .35 + rng.normal(0, .1), 1.0 + .6 * rng.random(), -s * .5, .17); cv.stroke(lp, lw)
    g0 = by + 2.6; GH = 1.4                                                  # gate height factor
    # stone posts with stepped caps and pointed finials; mortar joints cut in, one cracked corner
    for sx in (-1, 1):
        px = cx + sx * 6.9; top = g0 + 13.2 * GH
        cv.stroke(np.array([[px, g0], [px, top]]), [1.05, 1.0])
        cv.stroke(np.array([[px - 1.45, top + .45], [px + 1.45, top + .45]]), [.45, .45])
        cv.stroke(np.array([[px, top + .9], [px, top + 2.3]]), [.55, .08]); cv.dot((px, top + 1.0), .5)
        for j, yy in enumerate(np.arange(g0 + 2.2, top - .5, 2.2)):
            cv.line(np.array([[px - .95, yy], [px + .95, yy]]), .055)
            jx = px + (.35 if j % 2 else -.35); cv.line(np.array([[jx, yy], [jx, yy + 2.2]]), .05)
        if sx > 0: cv.line(np.array([[px + .95, top - 2.6], [px + .3, top - 3.4], [px + .55, top - 4.4], [px - .1, top - 5.0]]), .07)
    # wrought-iron leaves: tapered spear-tipped bars under an arched top rail, scroll curls in the lower bay
    for sx in (-1, 1):
        sag = .0 if sx < 0 else .85                                        # the right leaf has dropped off its upper hinge
        x_in, x_out = cx + sx * .25, cx + sx * 5.75
        def ytop(x): return g0 + (8.6 + 2.6 * np.cos((x - cx) / 6.0 * np.pi / 2)) * GH
        def drop(x): return -sag * np.abs(x - x_out) / 5.5
        for rail_y in (g0 + .9, g0 + 4.6 * GH):
            xs = np.linspace(x_out, x_in, 8); cv.stroke(np.stack([xs, rail_y + drop(xs)], 1), np.full(8, .24))
        xs = np.linspace(x_out, x_in, 14); cv.stroke(np.stack([xs, ytop(xs) - .7 + drop(xs)], 1), np.full(14, .26))
        bars = np.linspace(x_out, x_in, 5)[1:]
        for j, bx in enumerate(bars):
            y1 = ytop(bx) + .2 + drop(bx); bend = .55 if (sx > 0 and j == 1) else 0.0
            pts = np.stack([bx + bend * np.sin(np.linspace(0, np.pi, 10)) * np.linspace(0, 1, 10), np.linspace(g0 + .5 + drop(bx), y1, 10)], 1)
            cv.stroke(pts, np.linspace(.22, .16, 10)); tip = pts[-1]
            cv.stroke(np.array([tip, tip + [0, 1.0]]), [.34, .04])                              # spear head
        for j in range(len(bars) - 1):                                        # C-scroll curls between the rails
            mx = (bars[j] + bars[j + 1]) / 2; my = g0 + .9 + 1.85 * GH + drop(mx)
            pts, w, th, u = E.spiral((mx, my), .78 * GH, 1.15, sx * (1 if j % 2 else -1), np.pi / 2, 40); cv.stroke(pts, np.minimum(w * .45, .17))
        cv.stroke(np.array([[x_out, g0 + 1.8 + drop(x_out)], [x_out, ytop(x_out) - .6]]), [.28, .28])      # hinge stile
    # nightshade overgrowth: climbs the left post, runs along the arch, hangs down the right leaf
    vx = np.concatenate([np.full(8, cx - 6.0) + .9 * np.sin(np.linspace(0, 3 * np.pi, 8)), np.linspace(cx - 5.6, cx + 5.4, 16)])
    vy = np.concatenate([np.linspace(g0 + .3, g0 + 11.6 * GH, 8), g0 + 10.9 * GH + 2.4 * np.cos((np.linspace(cx - 5.6, cx + 5.4, 16) - cx) / 6.0 * np.pi / 2) + .5 * np.sin(np.linspace(0, 5 * np.pi, 16))])
    vine = np.stack([vx, vy], 1); cv.stroke(vine, np.linspace(.36, .2, len(vine)))
    hang = bezier(vine[-1], vine[-1] + [1.6, -.8], vine[-1] + [.9, -4.6], 10); cv.stroke(hang, np.linspace(.2, .12, 10))
    for i in (2, 5, 9, 13, 17, 21):
        p = vine[i]; a = float(np.arctan2(*(vine[min(i + 1, len(vine) - 1)] - vine[i - 1])[::-1])); s = 1 if i % 2 else -1
        lp, lw = E.leaf(p, a + s * 1.0, 1.7, -s * .5, .55); cv.stroke(lp, lw); cv.line(lp[1:-3], .045)
    nightshade_star(cv, vine[11] + [0, .9], 1.05, np.pi / 2 + .3, rng)
    nightshade_star(cv, vine[19] + [.2, 1.0], .95, np.pi / 2 - .4, rng)
    berries(cv, vine[15] + [0, -.2], -np.pi / 2, rng, 4, .55, 2)
    berries(cv, hang[-1], -np.pi / 2 + .3, rng, 3, .52, 1)
    berries(cv, vine[4] + [.5, 0], -np.pi / 2 + .6, rng, 3, .5, 1)
    tendril(cv, vine[7] + [-.3, .4], 2.2, .7, 1); tendril(cv, hang[5] + [.3, 0], -.3, .55, -1)
    # flanking plants: a hemlock umbel on the left, a foxglove spike on the right
    lx = cx - half + 2.05
    st = bezier((lx + .3, g0), (lx - .6, g0 + 9), (lx + .4, g0 + 19.5), 16); cv.stroke(st, np.linspace(.32, .18, 16))
    umbel(cv, st[-1], np.pi / 2 - .15, 2.3, rng); umbel(cv, st[9] + [.1, 0], np.pi / 2 - .9, 1.3, rng)
    hemlock_leaf(cv, st[3], np.pi / 2 - .5, 3.4, rng, -1); hemlock_leaf(cv, st[6], np.pi / 2 + .7, 2.6, rng, 1)
    foxglove(cv, np.array([cx + half - 2.0, g0]), np.pi / 2 + .1, 19.0, rng, side=1, n=6)
    lp, lw = E.leaf(np.array([cx + half - 2.0, g0 + .3]), np.pi / 2 + .9, 2.6, -.5, .6); cv.stroke(lp, lw)
    # thin crescent moon, horns toward the lower left
    mc = np.array([cx + 3.2, by + h - 4.4]); r1, r2 = 2.45, 2.2; off = .95 * unit(np.radians(210))
    d1 = np.hypot(X - mc[0], Y - mc[1]); d2 = np.hypot(X - mc[0] - off[0], Y - mc[1] - off[1])
    cv.inside = np.maximum(cv.inside, np.minimum(r1 - d1, d2 - r2).astype(np.float32))
    for p in ((cx - 3.0, by + h - 3.2), (cx + 7.4, by + h - 7.6), (cx - 6.4, by + h - 7.0)): cv.dot(p, .2)
    return inside | E.polygon_mask(cv, win)


# ------------------------------------------------------------------ engraved panels
_cache = {}


def receiver(chart):
    """Canvas over the receiver (unrolled: x = s from the stock, y = t round from the bottom centre)."""
    if 'receiver' in _cache: return _cache['receiver']
    t_side, t_top, P, Ls = H.D._landmarks(chart); cv = canvas(Ls, P, 16.0); X, Y = cv.grid(); rng = np.random.default_rng(31)
    x0, x1, y0, y1 = 2.6, Ls - 4.6, t_side + .9, t_top - 1.1
    frame = E.rect_path(x0, y0, x1, y1, 2.2); cv.stroke(np.vstack([frame, frame[:1]]), np.full(len(frame) + 1, .30))
    cv.line(E.rect_path(x0 + .85, y0 + .85, x1 - .85, y1 - .85, 1.6), .06, closed=True)
    inner = E.polygon_mask(cv, E.rect_path(x0 + 1.25, y0 + 1.25, x1 - 1.25, y1 - 1.25, 1.3)); cv.fill(inner, 'panel')
    cx = x0 + .5 * (x1 - x0); half, h = 12.0, (y1 - y0) - 4.4; by = y0 + 2.2
    win = gate_scene(cv, cx, by, half, h, rng)
    keep = E.distance_transform_edt(~win) / cv.ppm > .35
    poison_field(cv, inner & keep, r_max=5.6, r_min=1.0, seed=7)
    bx = Ls - 2.15; E.beads(cv, np.array([[bx, t_side - 3.0], [bx, P / 2]]), .62, 1.75)
    for dx in (-1.05, 1.0): cv.line(np.array([[bx + dx, 0.0], [bx + dx, P / 2 + .5]]), .055)
    cv.line(np.array([[1.1, 0.0], [1.1, P / 2 + .5]]), .06)
    b1 = t_side - 2.6; rail = np.array([[4.0, 0.0], [4.0, b1 - 1.2], [5.2, b1], [Ls - 7.2, b1], [Ls - 6.0, b1 - 1.2], [Ls - 6.0, 0.0]]); cv.stroke(rail, np.full(len(rail), .22))
    plate = (X > 5.3) & (X < Ls - 7.3) & (Y < b1 - 1.0) & ~((X < 13.5) & (Y < 3.4)) & ~((np.abs(X - 33.0) < 4.2) & (Y < 3.6))
    cv.fill(plate, 'panel'); poison_field(cv, plate, r_max=2.9, r_min=.95, seed=9, flower_min=2.2)
    cv.line(np.array([[39.5, t_top + .5], [Ls - 3.4, t_top + .5]]), .06)
    nightshade_star(cv, np.array([Ls - 8.6, P / 2]), 2.3, 0.0, rng)
    for name in ('inside', 'cut', 'gold', 'panel', 'sky'): setattr(cv, name, np.maximum(getattr(cv, name), getattr(cv, name)[::-1]))
    _cache['receiver'] = cv; return cv


BAR_ORIGIN = H.D.BAR_ORIGIN


def bar():
    if 'bar' in _cache: return _cache['bar']
    cv = canvas(33.0, 19.0, 16.0); X, Y = cv.grid(); z = X + BAR_ORIGIN[0]; y = Y + BAR_ORIGIN[1]; top = M.wall_top(z) - 1.25
    region = (z > 101.6) & (z < 130.2) & (y > .1) & (y < np.minimum(top, 12.0))
    edge = E.distance_transform_edt(region) / cv.ppm
    cv.inside = np.maximum(cv.inside, np.where(region, .24 - np.abs(edge - .3), -1e3).astype(np.float32))
    cv.cut = np.maximum(cv.cut, np.clip(1 - np.abs(edge - .95) / .07, 0, 1) * region)
    pin = (125.2 - BAR_ORIGIN[0], 1.3 - BAR_ORIGIN[1]); inner = (edge > 1.35) & (((X - pin[0]) ** 2 + (Y - pin[1]) ** 2) > 3.5 ** 2)
    cv.fill(inner, 'panel'); poison_field(cv, inner, r_max=3.6, r_min=.95, seed=21, flower_min=2.6)
    a = np.linspace(0, 2 * np.pi, 48); cv.line(np.stack([pin[0] + 2.45 * np.cos(a), pin[1] + 2.45 * np.sin(a)], 1), .07)
    nightshade_star(cv, np.array(pin), 1.6, .4, np.random.default_rng(3))
    _cache['bar'] = cv; return cv


def tang(chart):
    if 'tang' in _cache: return _cache['tang']
    Ls, W = chart.size * 1000; cv = canvas(Ls, W, 16.0); X, Y = cv.grid()
    cv.line(np.array([[1.4, .75], [Ls - .4, .75]]), .06); cv.line(np.array([[1.4, W - .75], [Ls - .4, W - .75]]), .06)
    for a, b in ((Ls - 4.6, Ls - .6), (2.2, 7.2)):
        m = (X > a) & (X < b) & (Y > 1.4) & (Y < W - 1.4); cv.fill(m, 'panel'); poison_field(cv, m, r_max=1.9, r_min=.8, seed=int(a * 7) + 3, flower_min=9)
    _cache['tang'] = cv; return cv


MONO_ORIGIN = (100.0, 0.0)


def monobloc():
    """Monobloc side, in (z - 100, y): poison scroll above the bar wall and the fore-end, a band at the shoulder."""
    if 'mono' in _cache: return _cache['mono']
    cv = canvas(60.0, 44.0, 16.0); X, Y = cv.grid(); z = X + MONO_ORIGIN[0]; y = Y
    low = np.where(z < 134.5, M.wall_top(np.minimum(z, 132.0)) + 1.0, M._ft(np.clip(z, 136, 175)) + 1.2)
    low = np.where(z < 134.5, np.maximum(low, 14.0), low)
    region = (z > 101.8) & (z < 154.6) & (y > low) & (y < 38.2)
    edge = E.distance_transform_edt(region) / cv.ppm
    cv.cut = np.maximum(cv.cut, np.clip(1 - np.abs(edge - .45) / .07, 0, 1) * region)
    inner = edge > .9; cv.fill(inner, 'panel'); poison_field(cv, inner, r_max=4.6, r_min=1.0, seed=41, flower_min=2.4)
    cv.inside = np.maximum(cv.inside, np.where(np.abs(z - 157.2) < 1, .3 - np.abs(z - 157.2), -1e3).astype(np.float32))   # raised band at the shoulder
    cv.cut = np.maximum(cv.cut, np.clip(1 - np.abs(z - 158.7) / .07, 0, 1))
    _cache['mono'] = cv; return cv


def guard_canvas(length):
    """A vine along the trigger guard bow: x = arc length, y = model x + 4.2."""
    if 'guard' in _cache: return _cache['guard']
    cv = canvas(length, 8.4, 16.0); rng = np.random.default_rng(51)
    s = np.linspace(1.5, length - 1.5, 260); xc = 4.2 + 1.35 * np.sin(2 * np.pi * s / 13.0)
    cv.stroke(np.stack([s, xc], 1), np.full(len(s), .30))
    for k, s0 in enumerate(np.arange(3.6, length - 3, 3.25)):
        i = int(np.searchsorted(s, s0)); side = 1 if k % 2 else -1
        a = np.arctan2(xc[min(i + 1, 259)] - xc[i - 1], s[min(i + 1, 259)] - s[i - 1])
        if k % 4 == 2: cv.stroke(np.array([[s[i], xc[i]], [s[i] + .8, xc[i] + side * 1.0]]), [.1, .1]); cv.dot((s[i] + .9, xc[i] + side * 1.35), .55)
        else:
            lp, lw = E.leaf(np.array([s[i], xc[i]]), a + side * .95, 2.6, -side * .55, .78); cv.stroke(lp, lw); cv.line(lp[1:-3], .05)
    cv.line(np.array([[0, .9], [length, .9]]), .06); cv.line(np.array([[0, 7.5], [length, 7.5]]), .06)
    _cache['guard'] = cv; return cv


def iron_canvas(width, length):
    """A vine round the fore-end iron: x = along the gun (0..5 mm), y = round the iron."""
    if 'iron' in _cache: return _cache['iron']
    cv = canvas(width, length, 16.0)
    t = np.linspace(.5, length - .5, 200); sc = width / 2 + .75 * np.sin(2 * np.pi * t / 7.0)
    cv.stroke(np.stack([sc, t], 1), np.full(200, .24))
    for k, t0 in enumerate(np.arange(1.75, length - 1, 3.5)):
        i = int(np.searchsorted(t, t0)); side = 1 if k % 2 else -1
        if k % 3 == 1: cv.dot((sc[i] + side * 1.0, t[i] + .4), .45)
        else:
            lp, lw = E.leaf(np.array([sc[i], t[i]]), np.pi / 2 - side * .9, 1.4, side * .4, .4); cv.stroke(lp, lw)
    cv.line(np.array([[.4, 0], [.4, length]]), .06); cv.line(np.array([[width - .4, 0], [width - .4, length]]), .06)
    _cache['iron'] = cv; return cv


def cartouche():
    """Silver oval inlay on each side of the butt, in (z + 128, y + 22): a foxglove spray and two nightshade berries."""
    if 'cart' in _cache: return _cache['cart']
    cv = canvas(30.0, 20.0, 16.0); X, Y = cv.grid(); rng = np.random.default_rng(61); c = np.array([16.0, 10.0]); rx, ry = 12.2, 7.6
    a = np.linspace(0, 2 * np.pi, 120, endpoint=False); oval = lambda k: np.stack([c[0] + (rx - k) * np.cos(a), c[1] + (ry - k) * np.sin(a)], 1)
    q = ((X - c[0]) / rx) ** 2 + ((Y - c[1]) / ry) ** 2; cv.inlay = (q < 1).astype(np.float32)
    cv.line(oval(.7), .32, 'cut', closed=True); cv.line(oval(1.6), .08, 'cut', closed=True)
    hold = canvas(30, 20)
    st = bezier(c + [-6.5, -6.2], c + [-1.0, -3.5], c + [2.2, 1.6], 14); hold.stroke(st, np.linspace(.42, .26, 14))
    umbel(hold, st[-1], np.pi / 2 - .12, 4.1, rng)
    umbel(hold, st[7] + [.2, .1], np.pi / 2 + .75, 2.2, rng)
    hemlock_leaf(hold, st[3], -.15, 7.2, rng, 1)
    hold.stroke(bezier(st[5], st[5] + [-2.6, 1.2], c + [-6.6, 1.4], 8), np.linspace(.22, .14, 8))
    sil = np.clip(hold.inside * cv.ppm / 1.2 + .5, 0, 1); core = np.clip((hold.inside - .16) * cv.ppm / 1.2 + .5, 0, 1)
    cv.cut = np.maximum(cv.cut, sil * (1 - .45 * core)); cv.cut = np.maximum(cv.cut, hold.cut)      # black-filled, a lighter hatched core
    tr = c + np.array([-6.6, 1.4])
    for k, (dx, dy) in enumerate(((-1.1, -1.9), (.3, -2.3), (1.5, -1.5))):
        p = tr + [dx, dy]; cv.line(np.array([tr, p]), .11, 'cut')
        if k < 2: disc_layer(cv, p, .9, 'gold'); cv.line(_arc(p, .95, 0, 360, 24), .08, 'cut')
        else: cv.line(np.array([p, p + [.01, 0]]), .9, 'cut')
    _cache['cart'] = cv; return cv


# ------------------------------------------------------------------ finishes
SMOKE = np.array([.075, .066, .060], np.float32)      # warm black smoke on old silver

def silver(ctx, seed=300):
    P = ctx.P; cl = fbm(P * .045 + seed, 4, seed=seed); fine = fbm(P * .6, 3, seed=seed + 1)
    tarn = smoothstep(.42, .78, cl) * .55 + .15 * fine
    col = mix(SILVER, TARNISH, np.clip(tarn * .85 + .1, 0, 1)); smooth = .76 - .16 * tarn + .03 * (fine - .5)
    from fine import noise as nz
    w = nz.warp(P * .03, 1.2, .7, seed + 7); veil = smoothstep(.40, .78, fbm(w, 5, seed=seed + 8))
    pool = smoothstep(.95, .55, ctx.ao) + smoothstep(-.01, -.08, ctx.cvx)
    col = mix(col, SMOKE, np.clip(.62 * veil + .45 * pool, 0, .85)); smooth = smooth - .10 * veil
    w = H.edge_wear(ctx, .10, .22, seed=seed + 2); col = mix(col, SILVER_HI, w * .6); smooth = smooth + .08 * w
    return col.astype(np.float32), smooth.astype(np.float32)


def engrave_silver(col, smooth, height, L, stipple):
    rel, cut, ame, gnd, sky = L
    height = height + .10 * rel - .07 * cut * (1 - ame) + .03 * ame - gnd * (.02 + .025 * stipple * (1 - sky))
    col = mix(col, SILVER_HI, rel * .75); smooth = smooth + .12 * rel
    gcol = mix(GROUND * (1 + 1.4 * stipple)[..., None], SKY * (1 + .3 * stipple)[..., None], sky)
    col = mix(col, gcol, gnd * .95); col = col * (1 - .85 * cut * (1 - ame))[..., None]; col = mix(col, AMETHYST, ame)
    smooth = mix(smooth, mix(.28, .90, sky), gnd); smooth = smooth * (1 - .5 * cut * (1 - ame)); smooth = mix(smooth, .93, ame)
    return col, smooth, height


def finish(ctx, col, smooth, height, dirt_k=.55):
    dirt = H.crevice(ctx); col = col * (1 - dirt_k * dirt)[..., None]; smooth = smooth * (1 - .4 * dirt)
    return dict(albedo=col.astype(np.float32), smooth=np.clip(smooth, .05, .96).astype(np.float32), height=(height * .001).astype(np.float32))


def paint_silver(ctx):
    P = ctx.P; col, smooth = silver(ctx); height = np.zeros(P.shape[:2], np.float32); name = ctx.chart.name; stipple = value(P * 9.0, 61)
    if name == 'receiver': col, smooth, height = engrave_silver(col, smooth, height, layers(receiver(ctx.chart), ctx.S, ctx.T), stipple)
    elif name == 'tang': col, smooth, height = engrave_silver(col, smooth, height, layers(tang(ctx.chart), ctx.S, ctx.T), stipple)
    elif name == 'bar':
        side = smoothstep(.55, .8, np.abs(ctx.N[..., 0])); L = [l * side for l in layers(bar(), P[..., 2] - BAR_ORIGIN[0], P[..., 1] - BAR_ORIGIN[1])]
        col, smooth, height = engrave_silver(col, smooth, height, L, stipple)
    elif name == 'iron':
        L = layers(iron_canvas(ctx.chart.size[0] * 1000, ctx.chart.size[1] * 1000), ctx.S, ctx.T); col, smooth, height = engrave_silver(col, smooth, height, L, stipple)
    return finish(ctx, col, smooth, height)


def paint_monobloc(ctx):
    P = ctx.P; col, smooth = silver(ctx, 310); height = np.zeros(P.shape[:2], np.float32); stipple = value(P * 9.0, 62)
    side = smoothstep(.5, .75, np.abs(ctx.N[..., 0]))
    if ctx.chart.name == 'monobloc':
        L = [l * side for l in layers(monobloc(), P[..., 2] - MONO_ORIGIN[0], P[..., 1] - MONO_ORIGIN[1])]; col, smooth, height = engrave_silver(col, smooth, height, L, stipple)
    down = smoothstep(.75, .95, -ctx.N[..., 1]); sh, rr = H.jewelling(P[..., 2], P[..., 0])
    jw = H.STEEL_F0 * (1 + .22 * sh)[..., None] * (1 - .25 * smoothstep(.8, 1.0, rr))[..., None]; col = mix(col, jw, down); smooth = mix(smooth, .8, down)
    return finish(ctx, col, smooth, height)


def paint_guard(ctx):
    P = ctx.P; col, smooth = silver(ctx, 320); height = np.zeros(P.shape[:2], np.float32); stipple = value(P * 9.0, 63)
    flat = smoothstep(.6, .25, np.abs(ctx.N[..., 0]))
    if ctx.chart.name == 'guard':
        cv = guard_canvas(ctx.chart.size[0] * 1000); L = [l * flat for l in layers(cv, ctx.S, P[..., 0] + 4.2)]
        col, smooth, height = engrave_silver(col, smooth, height, L, stipple)
    return finish(ctx, col, smooth, height)


def green(ctx, gloss=.86, seed=330, wear=1.0):
    """Bottle-green over polished steel: deep green with a darker drift, lengthwise polish, silver-bright worn edges."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    drift = fbm(P * .03 + seed, 3, seed=seed); col = mix(BOTTLE, BOTTLE_DEEP, smoothstep(.45, .8, drift) * .7) * (.92 + .2 * fbm(P * .1, 3, seed=seed + 1))[..., None]
    pol = value(np.stack([x * 9, y * 9, z * .22], -1), seed + 2) - .5; smooth = gloss + .04 * pol - .05 * smoothstep(.45, .8, fbm(P * .5, 3, seed=seed + 3))
    w = H.edge_wear(ctx) * wear; sc = H.scratches(P, .22, seed + 4) * .5
    col = mix(col, H.STEEL_F0 * .8, np.clip(w * .8 + sc * .2, 0, 1)); smooth = smooth - .14 * w - .1 * sc
    return col.astype(np.float32), smooth.astype(np.float32), (-.004 * sc).astype(np.float32)


def paint_barrel(ctx):
    col, smooth, h = green(ctx); z = ctx.P[..., 2]
    mw = smoothstep(M.ZM - 9, M.ZM - .5, z) * smoothstep(.35, .7, fbm(ctx.P * .6, 3, seed=52)); col = mix(col, H.STEEL_F0 * .75, mw * .7); smooth = smooth - .12 * mw
    band = np.maximum(smoothstep(.45, .32, np.abs(z - 166.0)), smoothstep(.45, .32, np.abs(z - 168.2)))
    col = mix(col, SILVER_HI, band); smooth = mix(smooth, .9, band); h = h + .03 * band
    dirt = H.crevice(ctx); col = col * (1 - .5 * dirt)[..., None]; smooth = smooth * (1 - .45 * dirt)
    return dict(albedo=col, smooth=np.clip(smooth, .05, .96), height=h * .001)


def paint_trigger(ctx):
    col, smooth, h = green(ctx, .84, 340, 1.4); dirt = H.crevice(ctx)
    return dict(albedo=(col * (1 - .4 * dirt)[..., None]).astype(np.float32), smooth=smooth * (1 - .3 * dirt), height=h * .001)


def paint_lever(ctx):
    col, smooth = silver(ctx, 350); h = np.zeros(ctx.P.shape[:2], np.float32)
    if ctx.chart.plane is not None:
        line = H.inset_lines(ctx, (.6,)); col = col * (1 - .8 * line)[..., None]; h = h - .05 * line; smooth = smooth - .2 * line
        if ctx.chart.name == 'lever.top':                                   # a nightshade leaf engraved on the arm
            cv = _lever_leaf(ctx.chart.size * 1000); L = layers(cv, ctx.S, ctx.T); col, smooth, h = engrave_silver(col, smooth, h, L, value(ctx.P * 9, 64))
    return finish(ctx, col, smooth, h, .45)


def _lever_leaf(size):
    if 'lever' in _cache: return _cache['lever']
    cv = canvas(size[0], size[1], 16.0)
    lp, lw = E.leaf(np.array([size[0] * .16, size[1] / 2]), 0.0, size[0] * .46, .25, 1.3); cv.stroke(lp, lw); cv.line(lp[1:-3], .06)
    for k in range(3):
        i = 3 + 3 * k
        for s in (1, -1): cv.line(np.array([lp[i], lp[i] + [.8, s * .9 * (1 - k * .2)]]), .045)
    _cache['lever'] = cv; return cv


def paint_leverpad(ctx):
    col, smooth = silver(ctx, 351); h = np.zeros(ctx.P.shape[:2], np.float32)
    if ctx.chart.plane is not None:
        g = H.checkering(ctx.S, ctx.T, .62, 45.0, 45.0); rim = smoothstep(.35, .6, H.inset_dist(ctx))
        col = col * (1 - .55 * g * rim)[..., None]; h = h - .16 * g * rim; smooth = smooth - .25 * g * rim
    return finish(ctx, col, smooth, h, .45)


def paint_screw(ctx):
    col, smooth = silver(ctx, 352); h = np.zeros(ctx.P.shape[:2], np.float32)
    if ctx.chart.plane is not None:
        cx, cy = ctx.size_mm[0] / 2, ctx.size_mm[1] / 2; r = np.hypot(ctx.S - cx, ctx.T - cy)
        slot = smoothstep(.34, .2, np.abs(ctx.T - cy)) * (r < 2.25); ring = smoothstep(.12, .04, np.abs(r - 1.75)) * (1 - slot)
        col = col * (1 - .85 * slot - .5 * ring)[..., None]; h = h - .3 * slot - .04 * ring; smooth = smooth - .4 * slot
    return finish(ctx, col, smooth, h, .45)


def paint_safety(ctx):
    col, smooth = silver(ctx, 353); h = np.zeros(ctx.P.shape[:2], np.float32)
    if ctx.chart.plane is not None:
        rib = smoothstep(.5, .15, np.abs(H.frac(ctx.S / 1.25) - .5) * 2) * smoothstep(.5, .9, H.inset_dist(ctx))
        col = col * (1 - .6 * rib)[..., None]; h = h - .2 * rib; smooth = smooth - .2 * rib
    return finish(ctx, col, smooth, h, .45)


# ------------------------------------------------------------------ wood
def dark_walnut(P, seed=0, figure=1.0):
    """Heirloom's solid walnut, blackened: oil-darkened, the figure kept as a faint warm shimmer."""
    alb, smooth, height = H.walnut(P, seed, figure)
    lum = alb.mean(-1, keepdims=True); alb = mix(alb, lum * np.array([1.0, .80, .66], np.float32), .35)
    ref = H.WAL_MID; alb = ref * .13 * np.clip(alb / ref, 0, 3) ** 1.9                # figure contrast expanded about the mid tone
    return alb.astype(np.float32), (smooth + .04).astype(np.float32), height


HORN = H.HORN; RUBBER = H.RUBBER; LINE = np.array([.33, .34, .34], np.float32)


def inlay_layer(alb, smooth, height, cv, a, b, facing):
    rel, cut, ame, gnd = cv.at(a, b); m = cv.sample(a, b, cv.inlay) * facing; cut = cut * facing; ame = ame * facing
    shim = fbm(np.stack([a * .4, b * .4, a * 0], -1), 3, seed=71)
    alb = mix(alb, mix(INLAY, SMOKE * 1.4, .35 * smoothstep(.4, .75, shim)), m); smooth = mix(smooth, .62, m)
    alb = alb * (1 - .88 * cut * m)[..., None]; smooth = smooth * (1 - .45 * cut * m)
    alb = mix(alb, INLAY_AME, ame * m); smooth = mix(smooth, .92, ame * m)
    rim = smoothstep(.0, .25, m) * smoothstep(1.0, .75, m)
    height = height + m * (.02 - .05 * cut) - .05 * rim
    return alb, smooth, height


def paint_stock(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    alb, smooth, height = dark_walnut(P, 0)
    sd = H.sd_polygon(z, y, H.GRIP_PANEL); facing = smoothstep(.35, .6, np.abs(ctx.N[..., 0]))
    alb, smooth, height = H.checker_layer(alb, smooth, height, z, y, sd, facing, 1.0, 55.0)
    if ctx.chart.name == 'stock_butt':
        f2 = smoothstep(.55, .75, np.abs(ctx.N[..., 0])); alb, smooth, height = inlay_layer(alb, smooth, height, cartouche(), z + 128.0, y + 22.0, f2)
    cap_y = -50.8 + (z + 36.0) * (-6.8 / 29.5); hh = y - cap_y; in_grip = smoothstep(-41.0, -39.5, z) * smoothstep(-2.6, -4.4, z)
    horn = smoothstep(2.9, 2.6, hh) * in_grip; line = smoothstep(3.5, 3.3, hh) * in_grip * (1 - horn)
    streak = fbm(np.stack([x * .5, y * .5, z * .08], -1), 3, seed=31)
    alb = mix(alb, HORN * (1 + 2.5 * smoothstep(.55, .8, streak))[..., None], horn); alb = mix(alb, LINE, line)
    smooth = mix(smooth, .82, horn); smooth = mix(smooth, .75, line); height = height * (1 - horn) * (1 - line)
    pad = smoothstep(-188.3, -188.6, z); sp1 = smoothstep(-186.9, -187.2, z) * (1 - pad); sp2 = smoothstep(-185.9, -186.2, z) * (1 - pad) * (1 - sp1)
    stipple = value(P * 5.5, 33)
    alb = mix(alb, RUBBER, np.maximum(pad, sp2)); alb = mix(alb, BOTTLE_DEEP * 1.6, sp1)
    smooth = mix(smooth, .22 + .1 * stipple, pad); smooth = mix(smooth, .5, np.maximum(sp1, sp2))
    height = height * (1 - pad) + pad * (.05 * stipple - .12 * smoothstep(.2, .0, np.abs(H.frac(y / 3.2) - .5)))
    dirt = H.crevice(ctx); alb = alb * (1 - .35 * dirt)[..., None]; smooth = smooth * (1 - .3 * dirt)
    return dict(albedo=alb, smooth=np.clip(smooth, .05, .95), height=height * .001)


def paint_forend(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    alb, smooth, height = dark_walnut(P + np.array([0, 60.0, -260.0], np.float32), 7, figure=.7)
    sd = H.sd_polygon(z, y, H.FOREND_PANEL); facing = smoothstep(.45, .7, np.abs(ctx.N[..., 0]))
    alb, smooth, height = H.checker_layer(alb, smooth, height, z, y, sd, facing, 1.0, 0.0)
    tip = smoothstep(M.FOREND_END - 11.4, M.FOREND_END - 11.1, z); line = smoothstep(M.FOREND_END - 12.0, M.FOREND_END - 11.8, z) * (1 - tip)
    streak = fbm(np.stack([x * .5, y * .5, z * .08], -1), 3, seed=35)
    alb = mix(alb, HORN * (1 + 2.5 * smoothstep(.55, .8, streak))[..., None], tip); alb = mix(alb, LINE, line)
    smooth = mix(smooth, .82, tip); smooth = mix(smooth, .75, line); height = height * (1 - tip) * (1 - line)
    dirt = H.crevice(ctx); alb = alb * (1 - .35 * dirt)[..., None]; smooth = smooth * (1 - .3 * dirt)
    return dict(albedo=alb, smooth=np.clip(smooth, .05, .95), height=height * .001)


# ------------------------------------------------------------------ rib
def rib_vine(z, x):
    """One sinuous vine along the rib top; at every bend a pointed leaf thrown forward across the centre line, and a
    berry pair at every third bend: (stem 0..1, leaf 0..1, berry 0..1)."""
    per = 34.0; amp = 1.9 + .35 * np.sin(z * .021)
    xc = amp * np.sin(2 * np.pi * z / per); slope = amp * 2 * np.pi / per * np.cos(2 * np.pi * z / per)
    stem = smoothstep(.34, .2, np.abs(x - xc) / np.sqrt(1 + slope ** 2))
    k = np.round(z / (per / 2) - .5); zc = (k + .5) * (per / 2); side = np.sign(np.sin(2 * np.pi * zc / per)); side = np.where(side == 0, 1, side)
    # leaf: root at the crest (zc, side*amp), tip 7 mm forward and across to -side*.6; a pointed lens shape
    r0 = np.stack([zc, side * amp], -1); tip = np.stack([zc + 7.0, -side * .5], -1); ax = tip - r0; L = np.linalg.norm(ax, axis=-1)
    ux = ax / L[..., None]; q = np.stack([z, x], -1) - r0; u = (q * ux).sum(-1) / L; v = q[..., 0] * -ux[..., 1] + q[..., 1] * ux[..., 0]
    half = 1.15 * np.clip(np.sin(np.pi * np.clip(u, 0, 1)), 0, 1) ** .8
    leaf = smoothstep(.12, -.08, np.abs(v) - half) * (u > 0) * (u < 1)
    vein = smoothstep(.12, .04, np.abs(v)) * (u > .08) * (u < .85)
    third = np.mod(k, 3) == 1
    berry = np.zeros(z.shape, np.float32)
    for dz, dx in ((-3.0, -.9), (-4.4, -.1)):
        bd = np.hypot(z - (zc + dz), x - side * (amp + dx) * .6); berry = np.maximum(berry, smoothstep(.72, .58, bd) * third)
    return stem, np.clip(leaf - .8 * vein, 0, 1), berry


def paint_rib(ctx):
    P = ctx.P; z = P[..., 2]; up = smoothstep(.6, .9, ctx.N[..., 1])
    lines = np.abs(H.frac(z / .62) - .5) * 2; wave = np.abs(H.frac((P[..., 0] + .25 * np.sin(z * 4)) / .62) - .5) * 2
    alb, smooth, h = H.matte_black(ctx)
    alb = alb * (1 - up * .35 * (1 - lines))[..., None]; smooth = mix(smooth, .16 + .06 * lines, up); h = h + up * (-.04 * (1 - lines) - .02 * (1 - wave))
    stem, leaf, berry = rib_vine(z, P[..., 0]); m = np.clip(np.maximum(stem, leaf), 0, 1) * up * smoothstep(110, 116, z) * smoothstep(631, 626, z)
    b = berry * up * smoothstep(110, 116, z) * smoothstep(631, 626, z)
    shim = fbm(P * .5, 3, seed=81)
    alb = mix(alb, RIB_INLAY * (.8 + .3 * shim)[..., None], m); smooth = mix(smooth, .62, m); h = h * (1 - m) + .02 * m
    alb = mix(alb, INLAY_AME, b); smooth = mix(smooth, .9, b); h = h + .02 * b
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_ribside(ctx):
    alb, smooth, h = H.matte_black(ctx); return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_beadmid(ctx):
    col, smooth = silver(ctx, 360); return dict(albedo=col, smooth=smooth)


PAINTERS = dict(H.PAINTERS)
PAINTERS.update(
    stock=paint_stock, forend=paint_forend,
    receiver=paint_silver, walltop=paint_silver, tang=paint_silver, iron=paint_silver,
    lever=paint_lever, leverpad=paint_leverpad, screw=paint_screw, safety=paint_safety, guard=paint_guard,
    trigger=paint_trigger, monobloc=paint_monobloc, barrel=paint_barrel, rib=paint_rib, ribside=paint_ribside, brass=paint_beadmid)


def paint(ctx):
    r = PAINTERS[ctx.chart.material](ctx); r['metallic'] = metallic(ctx.chart); return r
