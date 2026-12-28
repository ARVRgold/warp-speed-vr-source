"""UZIS proportions pass (0.2.0): world-scale measurements and same-scale sheets against the other compact guns.

    cd ~/ashfall/speed/tools/speed-weapons
    $PY -m speedfine.uzis_proportions measure            # world-mm numbers for every gun's installed default skin
    $PY -m speedfine.uzis_proportions sheet OUT TAG      # same-world-scale side sheet, origins aligned, 10/50 mm grid
    $PY -m speedfine.uzis_proportions greybox OUT TAG    # the CURRENT uzis_model grey box beside the installed skin

World mm = model mm x the gun's modelScales entry. Every gun is drawn with its tracked-grip origin at the same pixel,
so the grips line up and the hand is the common reference.
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from . import common as C
from .cx4 import _plane_cut

SCALE = dict(uzis=.65436, mp9=1.0, tec9=.72, mp5=.684)
GUNS = [('uzis', 'cottonmouth', 'UZIS COTTONMOUTH (installed)'), ('uzis', 'saltline', 'UZIS SALTLINE (source geometry)'),
        ('mp9', 'widow', 'MP9 WIDOW'), ('tec9', 'ratking', 'TEC-9 RATKING'), ('mp5', 'banshee', 'MP5 BANSHEE')]
HAND_Y = -37.3          # world mm: the uzis' glove contact height (-57 model x .654); used as the grip-section height for all
GLOVE = dict(uzis=(0, -57.0, -44.41), mp9=(0, -57.0, -5.95), tec9=(0, -57.0, 25.0), mp5=(0, -149.8, -25.0))   # model mm


def world(charts, k):
    return [(c, np.asarray(c.P, float) * 1000 * k) for c in charts]


def measure(charts, gun, log=print, tag=''):
    k = SCALE[gun]; P = np.vstack([c.P for c in charts]) * 1000 * k
    body = np.vstack([c.P for c in charts if not c.part.endswith(('#1',)) or gun != 'uzis'] or [P[:1] / k / 1000]) * 1000 * k
    mags = [c for c in charts if 'Magazine' in str(getattr(c, 'part', '')) or c.part.endswith('#1')]
    lo, hi = P.min(0), P.max(0)
    log('%-34s length %5.0f (z %5.0f..%4.0f)  height %4.0f (y %5.0f..%4.0f)  width %3.0f' % (tag or gun, hi[2] - lo[2], lo[2], hi[2], hi[1] - lo[1], lo[1], hi[1], hi[0] - lo[0]))
    q = _plane_cut(charts, 1, HAND_Y / k) * k
    q = q[(q[:, 2] > -110) & (q[:, 2] < 60) & (np.abs(q[:, 0]) < 40)]
    if len(q):
        log('    grip section at world y %.0f: z %.0f..%.0f (depth %.0f), width %.0f' % (HAND_Y, q[:, 2].min(), q[:, 2].max(), np.ptp(q[:, 2]), np.ptp(q[:, 0])))
    g = np.asarray(GLOVE[gun]) * k
    log('    glove contact world %s; muzzle-end z %.0f is %.0f ahead of the glove; rear end %.0f behind it' % (np.round(g, 1), hi[2], hi[2] - g[2], g[2] - lo[2]))
    return lo, hi


def uzis_breakdown(log=print):
    """Station-by-station numbers for the COTTONMOUTH model (from uzis_model constants), in world mm."""
    from . import uzis_model as M
    k = SCALE['uzis']; w = lambda v: v * k  # noqa: E731
    yb = M.mag_bottom_y()
    rows = [('receiver length (cap rear .. front)', w(M.REC_Z[1] + 127.0)), ('receiver height y 24..92 (+frame 2..26 = 2..97)', w(97 - 2)),
            ('receiver body only (24..92)', w(M.REC_TOP - M.REC_BOT)), ('receiver width', w(2 * M.RHW)),
            ('barrel stub: shroud+comp (250..460)', w(M.MUZZLE_Z - M.REC_Z[1])), ('stub share of length', (M.MUZZLE_Z - M.REC_Z[1]) / (M.MUZZLE_Z + 141.0)),
            ('grip length y 6..-165 (frame top to base)', w(M.GRIP_Y[0] - M.GRIP_Y[1])), ('grip below frame (-8..-165)', w(-8 - M.GRIP_Y[1])),
            ('grip depth at glove (-69..24.6)', w(93.6)), ('grip width over panels', w(2 * M.PANEL_X)),
            ('magazine total (top 8 .. base)', w(M.MAG_TOP - yb)), ('magazine below grip base', w(M.GRIP_Y[1] - yb)),
            ('grip centre z at glove vs receiver span', ((-69 + 24.6) / 2 - M.REC_Z[0]) / (M.REC_Z[1] - M.REC_Z[0])),
            ('trigger guard opening length (33..124)', w(91)), ('total height rib top .. mag base', w(114 - yb))]
    for name, v in rows: log('    %-48s %7.2f' % (name, v))


def _grid(img, origin_px, px_per_mm, W, H):
    d = ImageDraw.Draw(img, 'RGBA'); ox, oy = origin_px
    for mm in range(-400, 600, 10):
        x = ox + mm * px_per_mm
        if 0 <= x < W: d.line([(x, 30), (x, H)], fill=(255, 255, 255, 60 if mm % 50 == 0 else 18))
        if mm % 100 == 0 and 0 <= x < W: d.text((x + 2, H - 16), '%d' % mm, fill=(255, 255, 255, 150), font=C.font(13))
        y = oy - mm * px_per_mm
        if 30 <= y < H: d.line([(0, y), (W, y)], fill=(255, 255, 255, 60 if mm % 50 == 0 else 18))
        if mm % 100 == 0 and 30 <= y < H: d.text((2, y + 1), '%d' % mm, fill=(255, 255, 255, 150), font=C.font(13))
    d.line([(ox - 10, oy), (ox + 10, oy)], fill=(255, 220, 60, 255), width=2); d.line([(ox, oy - 10), (ox, oy + 10)], fill=(255, 220, 60, 255), width=2)
    # an 85 mm hand-breadth bar (four fingers) at the left edge, from the origin height down
    x = 40; d.line([(x, oy + 20 * px_per_mm), (x, oy - 65 * px_per_mm)], fill=(255, 170, 90, 255), width=5)
    d.text((x + 6, oy - 65 * px_per_mm - 18), '85 mm hand breadth', fill=(255, 170, 90, 255), font=C.font(14))


WIN = dict(z=(-200.0, 420.0), y=(-200.0, 110.0))     # world mm window, origin aligned


def tile(charts, gun, shader, label, size=(1600, 800), glove=True, kw=None):
    k = SCALE[gun]; W, H = size; zc = sum(WIN['z']) / 2; yc = sum(WIN['y']) / 2; half_world = (WIN['z'][1] - WIN['z'][0]) / 2
    cam = C.Ortho('right', (0, yc / k, zc / k), half_world / k, size)
    kw = kw or dict(mode='pbr', shader=shader, background=C.BG, supersample=2)
    if shader is not None: C.prime(shader, charts)
    img = cam.render(charts, **kw)
    px_per_mm = W / (2 * half_world); ox, oy = cam.px((0, 0, 0))
    _grid(img, (ox, oy), px_per_mm, W, H)
    if glove:
        gx, gy = cam.px(GLOVE[gun]); d = ImageDraw.Draw(img, 'RGBA'); r = 6
        d.ellipse([gx - r, gy - r, gx + r, gy + r], outline=(255, 200, 120, 255), width=2)
    C.caption(img, label + '  (world mm grid, 10/50 mm; yellow + tracked grip; orange o glove contact)')
    return img


def sheet(out, tag):
    os.makedirs(out, exist_ok=True); tiles = []
    for gun, skin, label in GUNS:
        ch, sh = C.installed_skin(gun, skin); tiles.append(tile(ch, gun, sh, label))
    path = os.path.join(out, '%s-same-scale.png' % tag)
    C.grid_sheet(tiles, 1, title='Compact guns at the same WORLD scale, tracked grips aligned').save(path); print(path)


def greybox(out, tag):
    from . import uzis_model as M
    from .uzis import GREY
    os.makedirs(out, exist_ok=True)
    ch = M.build(); old, osh = C.installed_skin('uzis', 'cottonmouth')
    a = tile(old, 'uzis', osh, 'installed COTTONMOUTH (before)')
    b = tile(ch, 'uzis', None, 'uzis_model.py as it stands (grey box)', kw=dict(mode='material', colors=GREY, background=C.BG, supersample=2, cull=True))
    m, msh = C.installed_skin('mp9', 'widow'); c = tile(m, 'mp9', msh, 'MP9 WIDOW (reference)')
    path = os.path.join(out, '%s-greybox-compare.png' % tag)
    C.grid_sheet([a, b, c], 1, title='UZIS: installed vs current model, same world scale').save(path); print(path)


V1_DIR = '/home/you/ashfall/campaign/speed/weapons/uzis/backup/cottonmouth-v1/'


def compare(out):
    """Before/after: v1 (backup copy of the installed files) above v2 (installed now), the source and the TEC-9 and
    MP9, same world scale, origins aligned; plus the pair from the shooter's eye, v1 left and v2 right."""
    from .uzis import pair, PAIR_EYE
    os.makedirs(out, exist_ok=True)
    v1, s1 = C.installed_skin('uzis', 'cottonmouth', dest=V1_DIR); v2, s2 = C.installed_skin('uzis', 'cottonmouth')
    rows = [(v1, 'uzis', s1, 'BEFORE: COTTONMOUTH v1'), (v2, 'uzis', s2, 'AFTER: COTTONMOUTH v2 (receiver longer and taller, short stub)')]
    for gun, skin, label in (GUNS[1], GUNS[3], GUNS[2]):
        ch, sh = C.installed_skin(gun, skin); rows.append((ch, gun, sh, label))
    tiles = [tile(ch, gun, sh, label) for ch, gun, sh, label in rows]
    path = os.path.join(out, 'compare-before-after.png'); C.grid_sheet(tiles, 1, title='UZIS proportions: before / after, same world scale').save(path); print(path)
    kw = dict(mode='pbr', background=C.BG, supersample=2); ims = []
    for ch, sh, lab in ((v1, s1, 'before (v1)'), (v2, s2, 'after (v2)')):
        pc = pair(ch); C.prime(sh, pc); im = C.persp(pc, PAIR_EYE[0], PAIR_EYE[1], size=(1400, 900), fov=50, shader=sh, **kw); C.caption(im, 'the pair from the shooter, ' + lab); ims.append(im)
    path = os.path.join(out, 'compare-pair.png'); C.grid_sheet(ims, 2, title='UZIS pair as held: before / after').save(path); print(path)
    for ch, lab in ((v1, 'v1'), (v2, 'v2')): measure(ch, 'uzis', tag='COTTONMOUTH ' + lab)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'measure':
        for gun, skin, label in GUNS:
            ch, _ = C.installed_skin(gun, skin); measure(ch, gun, tag=label)
        print('COTTONMOUTH stations (world mm):'); uzis_breakdown()
    elif cmd == 'sheet': sheet(sys.argv[2], sys.argv[3])
    elif cmd == 'greybox': greybox(sys.argv[2], sys.argv[3])
    elif cmd == 'compare': compare(sys.argv[2])
    else: raise SystemExit(__doc__)
