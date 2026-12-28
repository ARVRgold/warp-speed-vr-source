"""Paint for the hands of hands_v030.py: flat inks, halftone in the creases, ink lines, paw pads, claws and the character's face on the back.

Every texel knows its point on the sculpture, so prints sit where they belong. One row of KITS per outfit."""
import glob, os, shutil
import numpy as np
from PIL import Image
from hands_v030 import *

INK, PAPER = '#17111C', '#F1E7D0'
def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
# base = the hand, pat/ink2 = pattern on the fingers and its color, claw, pad = paw pads, belly = palm, cuff + how + cuff2, disc = behind the face, mark = on the knuckles
def H(base, pat, ink2, claw, pad, belly, cuff, how, cuff2, disc, mark, ink=INK): return dict(base=base, pat=pat, ink2=ink2, claw=claw, pad=pad, belly=belly, cuff=cuff, how=how, cuff2=cuff2, disc=disc, mark=mark, ink=ink)
KITS = dict(
    cinder_scout=H('#F0461D', 'flames', '#FFC52E', '#FFF0A8', '#FFC52E', '#FF8A3C', '#2E2340', 'studs', '#FFC52E', '#FFC52E', 'flame'),
    slag_warden=H('#C23B1E', 'plates', '#7E2412', '#FFB41F', '#3B5A8C', '#E0693A', '#3B5A8C', 'stitch', '#FFB41F', '#FFB41F', 'dot'),
    ember_courier=H('#E8431F', 'stripes', '#8E1F1A', '#FFE27A', '#FFC52E', '#FF7A3C', '#FFC52E', 'stripes', '#7A3B22', '#FFE27A', 'bolt'),
    kiln_duelist=H('#F1E7D0', 'bones', '#1E1826', '#E01B34', '#E01B34', '#FFC52E', '#A30F28', 'zigzag', '#FFC52E', '#E01B34', 'x'),
    glasswalker=H('#7B3FF2', 'shards', '#29E0E6', '#FF4FB8', '#29E0E6', '#A97BFF', '#FF4FB8', 'zigzag', '#241A3C', '#29E0E6', 'eye'),
    tephra_diver=H('#FFD21C', 'rings', '#1E1826', '#E0245E', '#E0245E', '#FFE98A', '#1E1826', 'stripes', '#FFD21C', '#E0245E', 'dot'),
    caldera_knight=H('#22A06B', 'scales', '#0F5A3E', '#FFD84A', '#F0461D', '#F6D98A', '#6D2FA8', 'studs', '#FFC52E', '#FFC52E', 'flame'),
    soot_sparrow=H('#2F8FD0', 'feathers', '#143A70', '#FF9A1F', '#FF9A1F', '#F1E7D0', '#E0245E', 'stripes', '#F1E7D0', '#FFD21C', 'note'),
    pumice_monk=H('#22A6B3', 'bones', '#F1E7D0', '#FFB41F', '#F0461D', '#7FD6DC', '#7A1F5C', 'stitch', '#FFB41F', '#F0461D', 'x'),
    verdant_reclaimer=H('#7ED321', 'dots', '#2C9A4C', '#FF3D8B', '#FF3D8B', '#C9F07A', '#6A3FC0', 'zigzag', '#FFC52E', '#FF3D8B', 'dot'),
    neon_smelter=H('#FF4FB8', 'plates', '#B01E7C', '#29E0E6', '#29E0E6', '#FF9AD6', '#3C2A66', 'checker', '#29E0E6', '#FFC52E', 'bolt'),
    frostline_surveyor=H('#5CC6EA', 'fur', '#1F6FA8', '#EEE4CD', '#E0245E', '#D6F1FA', '#E8431F', 'fur', '#F4F1E6', '#E0245E', 'star'),
    dune_signal=H('#FFC52E', 'stripes', '#F0561D', '#29E0E6', '#FF4FB8', '#FFE07A', '#1F5FE0', 'palms', '#FF4FB8', '#29E0E6', 'star'),
    tidewrecker=H('#0FA398', 'scales', '#0A4A52', '#B6F03C', '#F0561D', '#F2B51F', '#FFC52E', 'studs', '#17505A', '#F0561D', 'eye'),
    circuit_jester=H('#7B3FF2', 'diamonds', '#FFD21C', '#E0245E', '#E0245E', '#B08CFF', '#E0245E', 'diamonds', '#FFD21C', '#FFD21C', 'diamond'),
    lantern_keeper=H('#6A4FE0', 'dots', '#FFC52E', '#FFC52E', '#E0245E', '#F4E9CF', '#F4E9CF', 'fur', '#C9B68E', '#FFC52E', 'eye'),
    rivet_bruiser=H('#FF8A2A', 'fur', '#B8501A', '#F1E7D0', '#E01B34', '#F4E3C0', '#E01B34', 'studs', '#F1E7D0', '#FFD21C', 'bone'),
    aurora_medic=H('#FF4F7B', 'patches', '#C9234F', '#F1E7D0', '#7FDCC6', '#FFA6BC', '#2E9C8C', 'stitch', '#F1E7D0', '#7FDCC6', 'heart'),
    thunderhead=H('#5B8CFF', 'bolts', '#FFE01F', '#FFE01F', '#FF4FB8', '#C4D6FF', '#FFE01F', 'zigzag', '#1F3FA8', '#FFE01F', 'bolt'),
    mirage_thief=H('#A95BE0', 'tiger', '#4A1F78', '#B6F03C', '#FF4FB8', '#E9DDF6', '#B6F03C', 'stripes', '#1E1826', '#B6F03C', 'x'),
    koi_lancer=H('#F6EEDC', 'patches', '#FF5A1F', '#FF5A1F', '#FF5A1F', '#FFFFFF', '#15325C', 'waves', '#F1E7D0', '#15325C', 'dot'),
    static_owl=H('#D9701F', 'feathers', '#8A3F14', '#29C4C9', '#E0245E', '#F6D9A0', '#29C4C9', 'stripes', '#5A2A1C', '#29C4C9', 'note'),
    magma_golem=H('#3A2630', 'cracks', '#FF7A1F', '#FFD21C', '#FF5A1F', '#5A3A44', '#FF5A1F', 'zigzag', '#2A1B22', '#FFD21C', 'flame'),
    paper_crane=H('#F6F1E2', 'folds', '#CFC4AE', '#E01B34', '#E01B34', '#FFFFFF', '#E01B34', 'waves', '#F6F1E2', '#29C4C9', 'diamond'),
    volt_mohawk=H('#B9EE24', 'scales', '#5E9E12', '#FF2E7E', '#FF2E7E', '#E4FA96', '#FF2E7E', 'studs', '#1E1826', '#FF2E7E', 'bolt'),
    crimson_reaper=H('#C8142F', 'fur', '#7A0A1C', '#FFD21C', '#FF9DB5', '#E8566A', '#1E1826', 'studs', '#C8C2D0', '#FFD21C', 'x'),
    turbo_ghost=H('#EFEAFF', 'stripes', '#7B3FF2', '#29E0E6', '#FF4FB8', '#FFFFFF', '#7B3FF2', 'checker', '#29E0E6', '#7B3FF2', 'bolt'),
    riot_spark=H('#FF3D8B', 'checker', '#1E1826', '#FFD21C', '#FFD21C', '#FF8FBC', '#1E1826', 'studs', '#FFD21C', '#FFD21C', 'flame'),
    nitro_fang=H('#4F86B8', 'gills', '#1B2A4A', '#F1E7D0', '#E8312A', '#E4F1F6', '#E8312A', 'stripes', '#F1E7D0', '#E8312A', 'tooth'),
    ash_drifter=H('#A9A0B8', 'fur', '#6E6480', '#F2B23A', '#D9542A', '#E9E4EE', '#1F8A8C', 'waves', '#F2B23A', '#F2B23A', 'star'),
    oxblood_ace=H('#9C1B30', 'plaid', '#5E0C1C', '#FFC52E', '#FFB3B8', '#C95464', '#F4E3C0', 'fur', '#C9B68E', '#FFC52E', 'star'),
    riot=H('#C93A1E', 'cracks', '#2A1410', '#EEE4CD', '#FFD21C', '#E8693A', '#2B2620', 'studs', '#EEE4CD', '#FFD21C', 'bolt'),
    splitlip=H('#EDE6DA', 'stitches', '#B0142C', '#B0142C', '#B0142C', '#FFFFFF', '#1C1A20', 'zigzag', '#B0142C', '#1C1A20', 'x'),
    vandal=H('#4A22A8', 'drips', '#B6F03C', '#B6F03C', '#FF4FB8', '#7A52D8', '#B6F03C', 'checker', '#1E1826', '#B6F03C', 'drop'),
    headliner=H('#1B1620', 'glitter', '#E8B84A', '#E8B84A', '#FF1F8A', '#3A2E44', '#E8B84A', 'studs', '#FF1F8A', '#FF1F8A', 'star'))

# ------------------------------------------------------------------ the four headliners were sculpted without a drawing; here are their faces
def boss_art(name, inks):
    import faces as FX
    from faces import P as Q, C, O, L, star, pol, brow, grin, K, B
    a, b, c = inks; G_ = FX.G
    if name == 'riot': s = Q('M62 330 L62 190 Q62 70 200 70 Q338 70 338 190 L338 330 Z', a) + ''.join(G_([(200 + d * 128, 110), (200 + d * 196, 30), (200 + d * 150, 168)], B) for d in (-1, 1)) + C(200, 176, 66, '#2B2620') + C(200, 176, 50, c) + G_(star(200, 176, 44, .62, 12), B, 0) + ''.join(C(200 + d * 104, 214, 20, B) + C(200 + d * 104, 214, 8, K, 0) for d in (-1, 1)) + '<rect x="96" y="262" width="208" height="58" rx="10" fill="%s"/>' % K + ''.join('<rect x="%d" y="268" width="24" height="46" fill="%s"/>' % (106 + 28 * i, B) for i in range(7))
    elif name == 'splitlip': s = Q('M200 46 Q330 46 326 190 Q322 330 200 356 Q78 330 74 190 Q70 46 200 46 Z', B) + Q('M74 170 Q200 110 326 170 L322 214 Q200 160 78 214 Z', '#1C1A20') + ''.join(O(200 + d * 58, 176, 26, 12, b, d * 14, 6) for d in (-1, 1)) + Q('M100 262 Q150 226 200 250 Q250 226 300 262 Q250 326 200 316 Q150 326 100 262 Z', a) + L('M104 264 Q200 280 296 264', 9) + L('M228 196 L212 340', 9) + ''.join(L('M%d %d l34 10' % (206 - i * 3, 212 + i * 26), 8) for i in range(5))
    elif name == 'vandal': s = Q('M70 150 Q80 44 200 44 Q320 44 330 150 L330 250 Q300 300 200 300 Q100 300 70 250 Z', a) + ''.join(C(200 + d * 66, 160, 50, K) + C(200 + d * 66, 160, 38, b) + G_([(200 + d * 66 - 22, 150), (200 + d * 66 - 6, 134), (200 + d * 66 + 2, 142), (200 + d * 66 - 14, 158)], B, 0) for d in (-1, 1)) + C(200, 272, 60, '#2E2348') + ''.join(C(200 + 34 * np.cos(t), 272 + 34 * np.sin(t), 8, K, 0) for t in np.arange(6) * PI / 3) + C(200, 272, 12, c) + Q('M96 296 q0 60 14 60 q14 0 12 -52 Z', b, 8) + Q('M286 292 q0 40 12 40 q12 0 10 -46 Z', b, 8)
    else: s = G_(star(200, 190, 190, .74, 14), c, 9) + Q('M96 170 Q96 62 200 62 Q304 62 304 170 Q304 226 268 246 L268 316 Q200 340 132 316 L132 246 Q96 226 96 170 Z', B) + ''.join(G_(star(200 + d * 50, 176, 48, .45, 5), b, 9) for d in (-1, 1)) + G_([(200, 214), (186, 244), (214, 244)], K, 0) + ''.join(L('M%d 268 L%d 318' % (x, x), 7) for x in (152, 176, 200, 224, 248))
    import types; FX.__dict__['_boss_' + name] = lambda *_: s; return FX.face_print(dict(name='_boss_' + name, face=(a, b, c)), 512)
BOSS = dict(riot=('#C93A1E', '#FFD21C', '#FFD21C'), splitlip=('#B0142C', '#E8312A', '#1C1A20'), vandal=('#4A22A8', '#B6F03C', '#FF4FB8'), headliner=('#1B1620', '#FF1F8A', '#E8B84A'))
def art(kit):
    if kit in BOSS: return boss_art(kit, BOSS[kit]).astype(float) / 255
    from faces import face_print
    from mascot_palettes import FACES
    return face_print(dict(name=kit, face=FACES[kit].split()), 512).astype(float) / 255

# ------------------------------------------------------------------ what every texel is
class Chart: pass
def capsule(P, a, b, ra, rb): d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
def hand_distance(P):
    d = np.full(P.shape[:-1], 9.)
    for f in F.values():
        t = np.linspace(0, f.L, 7); q = f.path.at(t); r = np.interp(t, f.rt, f.rr) * .97
        for i in range(6): d = np.minimum(d, capsule(P, q[i], q[i + 1], r[i], r[i + 1]))
    q = (P - V(.004, .0245, .0)) / V(.0465, .0265, .058); k = np.linalg.norm(q, axis=-1); d = np.minimum(d, (np.sum(np.abs(q) ** 2.6, -1) ** (1 / 2.6) - 1) * .026)
    q = P - V(-.001, .0228, -.049); rad = np.hypot(q[..., 0] / 1.28, q[..., 1]); return np.minimum(d, np.maximum(np.abs(rad - .0315) - .0040, np.abs(q[..., 2]) - .012))
_CH = {}
def chart(name):
    if name in _CH: return _CH[name]
    x, y, w, h = CHARTS[name]; c = Chart(); c.name, c.box = name, (x, y, w, h); c.u, c.v = np.meshgrid(np.clip((np.arange(w) + .5 - 3) / (w - 6), 0, 1), np.clip(1 - (np.arange(h) + .5 - 3) / (h - 6), 0, 1)); c.on = np.ones((h, w), bool)
    if name in F: f = F[name]; c.t = c.v * f.total; P = f.surf(c.u, c.t); c.a = np.abs(c.u - .5) * 2 * PI; c.around = np.interp(np.minimum(c.t, f.L), f.rt, f.rr)      # a: 0 along the nail side, pi along the pad
    elif name == 'claw': P = F['Index'].claw(c.u, c.v)
    elif name == 'cuff': P = cuff(c.u, c.v)
    elif name == 'wrist': P = np.stack([(c.u - .5) * .07, 0 * c.u + .02, c.v * .03], -1)
    else:
        back = name != 'palm'; px = BX[0] + (1 - c.u if name == 'backL' else c.u) * (BX[1] - BX[0]); pz = BZ0 + c.v * (BZ1 - BZ0); a, t = np.meshgrid(np.linspace(0, PI, 161) if back else np.linspace(PI, 2 * PI, 161), np.linspace(0, 1.12, 161)); q = body(a, t)
        from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
        pts = q[..., [0, 2]].reshape(-1, 2) + np.random.default_rng(1).normal(0, 1e-7, (q.size // 3, 2)); val = np.c_[q.reshape(-1, 3), a.ravel(), t.ravel()]; g = LinearNDInterpolator(pts, val)(np.stack([px, pz], -1)); bad = np.isnan(g[..., 0]); g[bad] = NearestNDInterpolator(pts, val)(np.stack([px, pz], -1)[bad]); P = g[..., :3].copy(); c.on = ~bad; c.side = np.minimum(g[..., 3] % PI, PI - g[..., 3] % PI); c.px, c.pz, c.tt = px, pz, g[..., 4]
    c.P = P; du = np.gradient(P, axis=1); dv = -np.gradient(P, axis=0); n = unit(np.cross(du, dv)); mid = V(.004, .0245, 0) if name in ('backR', 'backL', 'palm') else None
    if mid is not None: away = n * (P - mid)
    elif name in F: f = F[name]; away = n * (P - f.path.at(np.minimum(c.t, f.L)))
    elif name == 'cuff': q = P - V(-.001, .0228, -.049); r = unit(np.stack([q[..., 0], q[..., 1], 0 * q[..., 2]], -1)) * .036; away = n * (q - r)
    else: away = n * 0 + 1
    n = n * np.sign(np.sum(away)) if name not in ('backR', 'backL', 'palm') else n * np.sign(np.sum(away, -1))[..., None]
    c.N = n; c.mu, c.mv = np.maximum(np.linalg.norm(du, axis=-1), 1e-5), np.maximum(np.linalg.norm(dv, axis=-1), 1e-5); occ = np.ones(P.shape[:2])
    if name not in ('claw', 'wrist'):
        for d, k in ((.004, .55), (.009, .45), (.018, .30)): occ -= k * np.clip((d - hand_distance(P + n * d)) / d, 0, 1) * .8
    from scipy.ndimage import median_filter, gaussian_filter
    c.occ = np.clip(gaussian_filter(median_filter(occ, 19, mode='nearest'), 1.5), 0, 1); c.X = np.cumsum(c.mu, 1) if name in F or name in ('cuff', 'claw') else P[..., 0]; c.X = c.X - c.X[:, c.X.shape[1] // 2:c.X.shape[1] // 2 + 1] if name in F or name in ('cuff', 'claw') else c.X; c.Y = c.t if name in F else c.v * .058 if name == 'cuff' else c.v * .026 if name == 'claw' else P[..., 2]; _CH[name] = c; return c

# ------------------------------------------------------------------ brushes
def dots(x, y, cell, tone, soft=.10): a, b = (x + y) * .7071 / cell, (x - y) * .7071 / cell; d = np.hypot(a - np.floor(a) - .5, b - np.floor(b) - .5); r = np.sqrt(np.clip(tone, 0, 1)) * .74; return smooth(r + soft, r - soft, d) * (tone > .02)
def noise(x, y, cell, seed):
    r = np.random.default_rng(seed).random((64, 64)); u, v = x / cell, y / cell; i, j = np.floor(u).astype(int), np.floor(v).astype(int); f, g = smooth(0, 1, u - i), smooth(0, 1, v - j); q = lambda a, b: r[(j + b) % 64, (i + a) % 64]; return (q(0, 0) * (1 - f) + q(1, 0) * f) * (1 - g) + (q(0, 1) * (1 - f) + q(1, 1) * f) * g
class Paint:
    def __init__(s, c, K): s.c, s.K = c, K; h, w = c.u.shape; s.rgb = np.zeros((h, w, 3)); s.gloss = np.full((h, w), .30); s.metal = np.zeros((h, w)); s.h = np.zeros((h, w)); s.ink = rgb(K['ink'])
    def put(s, m, col, gloss=None, metal=None, h=None):
        m = np.clip(np.asarray(m, float), 0, 1); col = rgb(col) if isinstance(col, str) else np.asarray(col); s.rgb = s.rgb * (1 - m[..., None]) + col * m[..., None]
        if gloss is not None: s.gloss = s.gloss * (1 - m) + gloss * m
        if metal is not None: s.metal = s.metal * (1 - m) + metal * m
        if h is not None: s.h = s.h + h * m
    def shape(s, d, col, line=.0011, px=.00035, **k):
        """d = signed distance in metres (negative inside): an ink ring, then the color"""
        s.put(smooth(line + px, line - px, d), s.ink); s.put(smooth(px, -px, d), col, **k)
def polygon(x, y, pts):
    """signed distance to a closed outline"""
    pts = np.array(pts, float); d = np.full(np.shape(x), 9.); inside = np.zeros(np.shape(x), bool)
    for (ax, ay), (bx, by) in zip(pts, np.roll(pts, -1, 0)): ex, ey = bx - ax, by - ay; t = np.clip(((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey), 0, 1); d = np.minimum(d, np.hypot(x - ax - t * ex, y - ay - t * ey)); inside ^= ((ay > y) != (by > y)) & (x < ex * (y - ay) / (ey if ey else 1e-9) + ax)
    return np.where(inside, -d, d)
def mark(kind, x, y, r):
    """signed distance of a small sign, r = its radius"""
    q = np.hypot(x, y); a = np.arctan2(y, x)
    if kind == 'star': k = np.abs((a - PI / 2 + PI / 5) % (2 * PI / 5) - PI / 5); return (q * np.cos(k) * .62 + q * np.sin(k) * 1.05) - r * .52
    if kind == 'x': u, v = np.abs(x + y) * .7071, np.abs(x - y) * .7071; return np.minimum(np.maximum(u - r * .26, v - r), np.maximum(v - r * .26, u - r))
    if kind == 'bolt': return polygon(x / r, y / r, [(.20, 1.05), (-.62, -.12), (-.10, -.12), (-.30, -1.05), (.62, .22), (.10, .22), (.62, 1.05)]) * r
    if kind == 'heart': xx, yy = np.abs(x) / r, y / r + .25; return (np.hypot(xx, yy - np.sqrt(np.clip(xx, 0, None)) * .72) - .86) * r * .8
    if kind == 'flame': yy = y / r; w = .72 * np.sqrt(np.clip(1 - ((yy + .28) / .74) ** 2, 0, 1)) * (yy < -.02) + .66 * np.clip((1 - yy) / 1.02, 0, 1) ** 1.2 * (yy >= -.02); return (np.abs(x / r + .16 * np.sin(yy * 3)) - w) * r * .8 + (np.abs(yy) > 1) * r
    if kind == 'drop': yy = y / r; w = np.where(yy < -.2, .62 * np.sqrt(np.clip(1 - ((yy + .36) / .62) ** 2, 0, 1)), .60 * np.clip((1 - yy) / 1.2, 0, 1)); return (np.abs(x / r) - w) * r * .8 + (np.abs(yy) > 1) * r
    if kind == 'tooth': return np.maximum(np.abs(x) * 1.0 - (y + r * .9) * .48, y - r * .75) * .85
    if kind == 'diamond': return (np.abs(x) * 1.35 + np.abs(y) - r) * .65
    if kind == 'bone': e = np.minimum(*[np.minimum(np.hypot(x - sx * r * .30, y - sy * r * .62), 9) for sx, sy in ((1, 1), (-1, 1))]); e2 = np.minimum(np.hypot(x - r * .3, y + r * .62), np.hypot(x + r * .3, y + r * .62)); return np.minimum(np.minimum(e, e2) - r * .33, np.maximum(np.abs(x) - r * .24, np.abs(y) - r * .7))
    if kind == 'note': return np.minimum(np.minimum(np.hypot((x + r * .22) * .85, y + r * .55) - r * .36, np.maximum(np.abs(x - r * .12) - r * .11, np.abs(y - r * .15) - r * .75)), np.maximum(np.abs(x - r * .38) - r * .34, np.abs(y - r * .70 + (x - r * .38) * .5) - r * .17))
    if kind == 'eye': return np.maximum(np.hypot(x, y - r * .62) - r * 1.12, np.hypot(x, y + r * .62) - r * 1.12)
    return q - r * .62
def pattern(kind, x, y, a, R):
    """0..1 on the fingers and the back; x across, y along (metres), a = angle from the nail line, R = radius there"""
    H = lambda q, k: np.clip(q * k + .5, 0, 1); m = 1000.
    if kind == 'stripes': return H(np.sin(y * 640 + np.sin(x * 170) * 1.1) - .1, 5)
    if kind == 'rings': return H(np.sin(y * 560) - .05, 6)
    if kind == 'tiger': return H(np.sin(y * 620 + 3.2 * np.abs(np.sin(x * 95))) - .25 - 1.3 * np.abs(np.sin(x * 95 + 1.57)) ** 3, 4)
    if kind == 'checker': return H(np.sin(x * 420) * np.sin(y * 420), 7)
    if kind == 'dots': c = .0092; r = np.floor(y / c); cx = (x / c + .5 * (r % 2)) % 1 - .5; cy = (y / c) % 1 - .5; return H(.27 - np.hypot(cx, cy), 10)
    if kind in ('scales', 'feathers'):
        w, h = (.0074, .0064) if kind == 'scales' else (.0100, .0100); r = np.floor(y / h); cx = (x / w + .5 * (r % 2)) % 1 - .5; cy = 1 - (y / h) % 1; arc = np.abs(np.hypot(cx * 1.05, cy) - .74); line = H(.085 - arc, 11); return np.maximum(line, H(.05 - np.abs(cx), 12) * (cy < .62) * .8) if kind == 'feathers' else np.maximum(line, (np.hypot(cx * 1.05, cy) < .66) * dots(x, y, .0019, .55 - cy * .9))
    if kind == 'plates': c = .0135; q = np.abs((y / c) % 1 - .5) * c; return np.maximum(H((.0009 - (c / 2 - q)) * m, 1.4), H(.0011 * m - m * np.hypot(q - c * .32, np.abs(x) - R * .75), 1.6))
    if kind == 'bones': k = np.abs((y / .030) % 1 - .5) * 2; return H((.0036 + .0036 * smooth(.62, .9, k) - np.abs(x)) * m, .9) * H((.95 - k), 14)
    if kind == 'flames': k = np.abs((x / .0088) % 1 - .5) * 2; return H((.030 + .016 * k ** 1.6 + .003 * np.sin(np.floor(x / .0088) * 4) - y) * m, .8) * (y > -.02)
    if kind == 'fur': r = np.floor(y / .0085); j = np.abs(((x / .0042 + .5 * (r % 2) + .17 * r) % 1) - .5) * 2; cy = (y / .0085) % 1; return H((.62 - j) - cy * 1.15 + .16, 5)
    if kind == 'bolts': c = .0170; r = np.floor(y / c); cx = ((x / c + .5 * (r % 2)) % 1 - .5) * c; cy = ((y / c) % 1 - .5) * c; return H(-mark('bolt', cx, cy, .0058) * m, 1.2)
    if kind == 'diamonds': return H(.5 - np.abs((x / .0105) % 1 - .5) - np.abs((y / .0150) % 1 - .5), 9)
    if kind == 'plaid': l = lambda q: np.maximum(H(.20 - np.abs(q % 1 - .5), 9) * .5, H(.035 - np.abs(q % 1 - .86), 20)); return 1 - (1 - l(x / .013)) * (1 - l(y / .013))
    if kind == 'gills': return H((.0008 - np.abs(((y - np.abs(x) * .7) / .0062) % 1 - .5) * .0062 * .9 + 0) * m, 1.0) * (np.abs(((y - np.abs(x) * .7) / .043) % 1 - .5) < .24) * (np.abs(x) < .0088)
    if kind == 'patches': return H(noise(x + 1, y + 1, .013, 5) - .60, 14)
    if kind == 'cracks': n = noise(x + 1, y + 1, .009, 8) + .5 * noise(x + 1, y + 1, .004, 9); return H(.045 - np.abs(n - .75), 26)
    if kind == 'shards': n = np.abs(((x * 1.0 + y * .62) / .0125) % 1 - .5), np.abs(((x * -.75 + y * .8) / .0170) % 1 - .5); return np.maximum(H(.035 - n[0], 22), H(.030 - n[1], 26))
    if kind == 'folds': k = ((x * .8 + y) / .020) % 1; return np.maximum(H(.03 - np.abs(k - .5), 24), (k > .5) * .55)
    if kind == 'stitches': k = np.abs(x + .0016 * np.sin(y * 210)); return np.maximum(H((.0007 - k) * m, 1.4), H((.0006 - np.abs((y / .0062) % 1 - .5) * .0062) * m, 1.6) * (k < .0036))
    if kind == 'drips': w = .0088; i = np.floor(x / w); k = np.abs((x / w) % 1 - .5) * 2; end = .026 + .020 * ((np.sin(i * 12.9898) * 43758.5453) % 1); return H((end - .010 * k ** 2 - y) * m, .8) * (k < .82) + H((.012 - y) * m, .8) * (k >= .82)
    if kind == 'glitter': c = .0041; i, j = np.floor(x / c), np.floor(y / c); g = (np.sin(i * 127.1 + j * 311.7) * 43758.5453) % 1; return (g > .42) * H(.34 - np.abs((x / c) % 1 - .5) - np.abs((y / c) % 1 - .5), 9)
    return 0 * x

def sign(K): return next(q for q in (K['claw'], K['disc'], K['cuff'], K['pad']) if np.abs(rgb(q) - rgb(K['base'])).sum() > .75)
def paint_chart(name, K, face):
    c = chart(name); p = Paint(c, K); base, m = rgb(K['base']), 1000.; seed = sum(map(ord, K['base'] + K['pat'])); x, y = c.X, c.Y; belly = K['belly']; pads = K['pad']; dark = lambda col, k=.62: np.asarray(rgb(col) if isinstance(col, str) else col) * V(k, k * .88, k * 1.08)
    if name in F:
        f = F[name]; k = SIZE[name]; p.put(c.on, base); under = smooth(PI * .52, PI * .60, c.a + .12 * np.sin(y * 380)); p.put(pattern(K['pat'], x, y - f.joints[0], c.a, c.around) * (1 - under), K['ink2']); p.put(under, belly); p.put(np.clip(1 - np.abs(under - .5) * 2.2, 0, 1) * .9, p.ink)
        tip = f.L - .0030; q = (PI - c.a) * c.around; d = np.hypot(q / 1.0, (y - tip + .0030) / 1.28) - .0076 * k; p.shape(d, pads, h=.0012, gloss=.46); p.put(dots(q * np.sign(c.u - .5), y, .0019, .55 * smooth(-.0052, .0, d) * (d < 0)), dark(pads)); p.put((np.hypot((q * np.sign(c.u - .5) + .0025), (y - tip - .0008)) < .0014), PAPER)
        for i, j in enumerate(f.joints):       # creases over the joints, soft pads under them
            if i: [p.put(smooth(.0009, .0003, np.abs(y - j - o - .0016 * np.cos(c.a * 1.3) * np.sign(o))) * (c.a < .85), p.ink, h=-.0006) for o in (-.0026, .0026)]
            if i or name == 'Thumb': d = np.hypot(q / 1.15, (y - (j + (f.joints[i + 1] if i + 1 < len(f.joints) else f.L - .0110)) / 2) / 1.0) - .0050 * k; p.shape(d, pads, h=.0009, gloss=.46) if (f.joints[i + 1] if i + 1 < len(f.joints) else f.L) - j > .020 else None
        if name != 'Thumb': d = mark(K['mark'], x, y - f.joints[0] - .0020, .0074); p.put(smooth(.0052, .0040, d), base); p.shape(d, sign(K), line=.0014, h=.0012, gloss=.5)      # a sign on every knuckle
        root = np.hypot(x * 1.0, (y - f.L - .0030) / .80); p.put(smooth(.0100 * k, .0090 * k, root) * (c.a < 2.1), p.ink); p.put(smooth(.0118 * k, .0110 * k, root) * (root > .0100 * k) * (c.a < 1.9), dark(base))
    elif name in ('backR', 'backL', 'palm'):
        p.put(np.ones_like(x), base if name != 'palm' else belly)
        if name != 'palm':
            p.put(pattern(K['pat'], x, y + .03, 0 * x, .02 + 0 * x) * smooth(.0290, .0330, np.hypot(x - .003, (y + .003))), K['ink2']); fx = (c.u - .5) * (BX[1] - BX[0]) + (.0050 if name == 'backR' else -.0050) - .003 * (1 if name == 'backR' else -1); cx = .003; X = (c.px - cx) * (1 if name == 'backR' else -1); Y = y + .0030; r = np.hypot(X, Y); a = np.arctan2(Y, X)
            wob = .0004 * np.sin(a * 7 + 1) + .0003 * np.sin(a * 13); disc = rgb(K['disc']); p.put(smooth(.0318, .0312, r + wob), p.ink); p.put(smooth(.0302, .0297, r + wob), PAPER, h=.0010); p.put(smooth(.0280, .0276, r + wob), p.ink); p.put(smooth(.0270, .0266, r + wob), disc); p.put((np.sin(a * 11) > 0) * smooth(.0270, .0266, r + wob), disc * .55 + rgb(PAPER) * .45); p.put(dots(X, Y, .0024, .85 * smooth(.016, .027, r)) * (r < .0266), dark(disc)); st = (np.abs(r + wob - .0291) < .00045) * (np.sin(a * 38) > -.2); p.put(st, K['base'] if K['base'] != PAPER else K['ink2'], h=-.0004)
            from scipy.ndimage import map_coordinates
            size = .0500; ix, iy = (X / size + .5) * 511, (.5 - (Y + .0004) / size) * 511; g = np.stack([map_coordinates(face[..., i], [iy, ix], order=1, cval=0.) for i in range(4)], -1); al = g[..., 3] * (r < .0268 + .02 * (Y > 0)); p.put(al, g[..., :3] / np.maximum(1e-3, 1), gloss=.36, h=.0004)
        else:
            q = [A[n + '_Proximal'] for n in FINGERS[1:]]; px, pz = c.px, c.pz; d = np.minimum(np.minimum(np.hypot((px + .0060) / 1.05, pz + .0010) - .0140, np.hypot((px - .0190) / 1.05, pz + .0010) - .0140), np.hypot((px - .0065) / 1.45, pz + .0165) - .0135); s_ = np.minimum(d, 9); p.shape(s_, pads, line=.0014, h=.0016, gloss=.46); p.put(dots(px, pz, .0024, .7 * smooth(-.0100, .0, s_) * (s_ < 0) * smooth(.012, -.024, pz)), dark(pads)); p.put(np.hypot((px + .0085) / 1.6, pz - .0050) < .0022, PAPER)
            for v in q: d = np.hypot((px - v[0]) / 1.05, (pz - v[2] + .0150 + .0035 * (v[0] > .03))) - .0072; p.shape(d, pads, line=.0013, h=.0014, gloss=.46); p.put(np.hypot(px - v[0] + .0024, pz - v[2] + .0125) < .0012, PAPER)
            p.put(smooth(.0009, .0003, np.abs(np.hypot(px + .050, pz + .018) - .0330)) * (pz > -.040) * (pz < .012), p.ink, h=-.0006)
        edge = c.side; p.put(smooth(.115, .085, edge), p.ink); st = (np.abs(edge - .21) < .035) * (np.sin(c.pz * 1300) > -.1); p.put(st * (c.pz > -.030), PAPER, h=.0005)
    elif name == 'claw': g = c.v; col = rgb(K['claw']); p.put(np.ones_like(x), col, gloss=.62); p.put(dots(x, y, .0017, .9 * smooth(.42, .05, g)), dark(col, .50)); p.put(smooth(.10, .07, g), p.ink); p.put((np.abs(c.u - .40) < .035) * (g > .16) * (g < .70), PAPER); p.put(smooth(.90, .96, g) * .6, PAPER)
    else:
        w = name == 'wrist'; col, two = rgb(K['cuff']), K['cuff2']; p.put(np.ones_like(x), col); u, v = c.u, c.v; X, Y = (x, y) if not w else (c.P[..., 0], c.P[..., 2]); s = v * .058; band = smooth(.0100, .0106, s) * smooth(.0420, .0414, s) if not w else np.ones_like(u); n = 20; ang = u * n; k = np.abs(ang % 1 - .5) * 2
        if K['how'] == 'studs' and not w: d = np.hypot((ang % 1 - .5) / n * .245, s - .0250) - .0046; p.shape(d, two, line=.0012, gloss=.62, metal=.35, h=.0022); p.put(np.hypot((ang % 1 - .5) / n * .245 + .0014, s - .0268) < .0011, '#FFFFFF')
        elif K['how'] == 'stripes': p.put(np.clip(np.sin((u * 26 + s * 46) * 2 * PI) * 5 + .5, 0, 1) * band, two)
        elif K['how'] == 'checker': p.put(np.clip(np.sin(u * 2 * PI * 17) * np.sin(s * 2 * PI / .0140) * 8 + .5, 0, 1) * band, two)
        elif K['how'] in ('zigzag', 'fur'): h = .0150 if K['how'] == 'zigzag' else .0110; r = np.floor(s / h); kk = np.abs((u * (17 if K['how'] == 'zigzag' else 26) + .5 * (r % 2)) % 1 - .5) * 2; p.put(np.clip((kk - (s / h) % 1) * 7 + .5, 0, 1) * (band if K['how'] == 'zigzag' else 1), two)
        elif K['how'] == 'waves': p.put(np.clip(np.sin(s * 900 + 1.6 * np.sin(u * 2 * PI * 11)) * 5 + .2, 0, 1) * band, two)
        elif K['how'] == 'diamonds': p.put(np.clip((.5 - np.abs(ang % 1 - .5) - np.abs((s / .021) % 1 - .5)) * 12 + .5, 0, 1) * band, two)
        elif K['how'] == 'palms': d = mark('star', (ang * .5 % 1 - .5) / (n * .5) * .245, s - .0255, .0085); p.shape(d, two, line=.0012)
        else: p.put((np.abs(s - .0140) < .0009) * (np.sin(u * 2 * PI * 44) > -.2) + (np.abs(s - .0370) < .0009) * (np.sin(u * 2 * PI * 44) > -.2), two, h=.0006)
        if not w: [p.put(smooth(.0011, .0006, np.abs(s - q)), p.ink, h=-.0008) for q in (.0095, .0425)]; p.put(smooth(.0080, .0070, s) + smooth(.0455, .0465, s), dark(col, .45))
    # halftone in every crease, a darker belly for the finger sides, wear on the high spots
    tone = np.clip(1.02 - c.occ, 0, .9) * 1.15
    if name in F: tone = tone + .30 * smooth(.9, 1.9, c.a) * (c.a < 2.0)
    if name in ('backR', 'backL', 'palm'): tone = tone + .55 * smooth(.62, .15, c.side)
    if name not in ('claw', 'wrist'): lum = p.rgb.min(-1); sh = dots(x, y, .0021, tone); p.put(sh * (.85 - .30 * lum), p.rgb * V(.42, .32, .50) + V(.02, 0, .04)); p.put(smooth(.30, .14, c.occ) * .85, p.ink)
    sp = noise(x * 1. + 2, y + 2, .0011, seed) * noise(x + 2, y + 2, .0060, seed + 1); p.put((sp > .66) * .8, p.rgb * .35 + rgb(PAPER) * .65); p.rgb *= (.965 + .07 * noise(x + 3, y + 3, .0045, seed + 2))[..., None]; return p

def paint_kit(kit):
    K = KITS[kit]; face = art(kit); alb = np.tile(rgb(K['cuff']), (S, S, 1)); nrm = np.tile(V(.5, .5, 1), (S, S, 1)); met = np.zeros((S, S, 4)); met[..., 3] = .3; occ = np.ones((S, S))
    for name, (x, y, w, h) in CHARTS.items():
        p = paint_chart(name, K, face); c = p.c; sl = (slice(y, y + h), slice(x, x + w)); from scipy.ndimage import gaussian_filter
        g = gaussian_filter(p.h, .8) + noise(c.X + 4, c.Y + 4, .0016, 3) * .00012; gu, gv = np.gradient(g, axis=1) / c.mu, -np.gradient(g, axis=0) / c.mv; n = unit(np.stack([-gu, -gv, np.ones_like(gu)], -1)); alb[sl] = p.rgb; nrm[sl] = n * .5 + .5; met[sl] = np.stack([p.metal, p.metal, p.metal, p.gloss], -1); occ[sl] = .35 + .65 * c.occ
    b = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); one = np.full((S, S, 1), 255, np.uint8)
    return dict(baseColor=np.concatenate([b(alb), one], -1), normal=np.concatenate([b(nrm), one], -1), metallic=b(met), occlusion=np.concatenate([np.repeat(b(occ)[..., None], 3, -1), one], -1))
def paint_all(out, only):
    from multiprocessing import Pool
    kits = [k for k in KITS if not only or k in only]; os.makedirs(out, exist_ok=True)
    for n in CHARTS: chart(n)
    with Pool(min(6, len(kits))) as pool: pool.starmap(_one, [(k, out) for k in kits])
def _one(kit, out):
    for ch, im in paint_kit(kit).items(): (Image.fromarray(im, 'RGBA') if ch == 'baseColor' else Image.fromarray(im, 'RGBA').resize((512, 512), Image.BOX)).save(os.path.join(out, '%s-glove-%s.png' % (kit, ch)), optimize=True)
    print(kit, flush=True)

# ------------------------------------------------------------------ a look at it, in the game's own finger poses
VS = "#version 330\nin vec3 p; in vec3 n; in vec2 t; uniform mat4 m; out vec3 N; out vec2 T; void main(){ gl_Position = m * vec4(p, 1); N = n; T = t; }"
FS = "#version 330\nin vec3 N; in vec2 T; uniform sampler2D tex; uniform vec3 key; uniform vec3 eye; out vec4 o; void main(){ vec3 n = normalize(N); float d = max(dot(n, key), 0); vec3 c = texture(tex, vec2(T.x, T.y)).rgb; float rim = pow(1 - abs(dot(n, eye)), 3) * .25; o = vec4(c * (.52 + .20 * n.y + .55 * d) + rim * vec3(.5, .4, .7), 1); }"
_GL = []
def draw(parts, view, size=(560, 560), bg=(.20, .18, .24), fov=26):
    """parts = [(P, N, UV, T, texture)], view = (from direction, up, distance, target)"""
    import moderngl
    if not _GL: g = moderngl.create_standalone_context(backend='egl'); _GL.extend([g, g.program(vertex_shader=VS, fragment_shader=FS)])
    g, prog = _GL; w, h = size[0] * 2, size[1] * 2; tex_, dep = g.texture((w, h), 3), g.depth_renderbuffer((w, h)); fb = g.framebuffer([tex_], dep); fb.use(); fb.clear(*bg); g.enable(moderngl.DEPTH_TEST); d, up, dist, aim = view; d = unit(V(*d)); eye = V(*aim) + d * dist; r = unit(np.cross(V(*up), -d)); u = np.cross(-d, r); R = np.eye(4); R[0, :3], R[1, :3], R[2, :3] = r, u, d; R[:3, 3] = -R[:3, :3] @ eye; f = 1 / np.tan(np.radians(fov) / 2); a, b = .01, 5.; M = np.array([[f * h / w, 0, 0, 0], [0, f, 0, 0], [0, 0, (b + a) / (a - b), 2 * a * b / (a - b)], [0, 0, -1, 0]]) @ R
    prog['m'].write(M.T.astype('f4').tobytes()); prog['key'].value = tuple(unit(d + u * .8 - r * .5)); prog['eye'].value = tuple(d)
    for P, N, UV, T, im in parts:
        t = g.texture(im.size, 3, im.convert('RGB').transpose(Image.FLIP_TOP_BOTTOM).tobytes()); t.build_mipmaps(); t.anisotropy = 8; t.use(); vb = g.buffer(np.c_[P, N, UV].astype('f4').tobytes()); ib = g.buffer(T.astype('i4').tobytes()); va = g.vertex_array(prog, [(vb, '3f 3f 2f', 'p', 'n', 't')], ib); va.render(); [o.release() for o in (va, vb, ib, t)]
    im = Image.frombytes('RGB', (w, h), fb.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM).resize(size, Image.LANCZOS); [o.release() for o in (fb, tex_, dep)]; return im
def posed(folder, side, pose, close=1.):
    r = Rig(side, folder); p = r.d['parts'][0]; P, N, UV, T = read_mesh(os.path.join(folder, side + '.meshbin')); q, n = r.skin(np.array(p['positions']).reshape(-1, 3), np.array(p['normals']).reshape(-1, 3), np.array(p['jointIndices']).reshape(-1, 4), np.array(p['weights']).reshape(-1, 4), pose, close); return q, n, UV, T
VIEWS = (('right', 'opened', (.15, 1, -.25), (0, 0, 1)), ('left', 'opened', (-.15, 1, -.25), (0, 0, 1)), ('right', 'opened', (-.1, -1, -.2), (0, 0, 1)), ('right', 'grip', (-.9, .35, .5), (0, 1, 0)), ('right', 'pistol', (.6, .7, -.6), (0, 1, 0)), ('left', 'grip', (.1, .8, -.8), (0, 1, 0)))
def look(out, only):
    from PIL import ImageDraw
    kits = [k for k in KITS if (not only or k in only) and os.path.exists(os.path.join(out, k + '-glove-baseColor.png'))]; w = 460; rows = []
    for k in kits:
        im = Image.open(os.path.join(out, k + '-glove-baseColor.png')); sheet = Image.new('RGB', (w * len(VIEWS), w))
        for i, (side, pose, d, up) in enumerate(VIEWS): sheet.paste(draw([posed(out, side, pose) + (im,)], (d, up, .62, (0 if side == 'right' else 0, .02, .035)), (w, w)), (i * w, 0))
        ImageDraw.Draw(sheet).text((8, 8), k, fill='white'); rows.append(sheet)
    per = 6
    for i in range(0, len(rows), per): g = rows[i:i + per]; s = Image.new('RGB', (g[0].width, w * len(g))); [s.paste(q, (0, j * w)) for j, q in enumerate(g)]; f = os.path.join(out, 'look-%d.jpg' % (i // per)); s.save(f, quality=90); print(f)

def install(out):
    for f in sorted(os.listdir(out)):
        to = HW if f in ('left.meshbin', 'right.meshbin', 'left-articulation.json', 'right-articulation.json') else AP if f.startswith('preview-menu-') or '-glove-' in f else None
        if to:
            t = os.path.join(to, f); assert os.path.exists(t), t
            if os.stat(t).st_nlink > 1: os.unlink(t)       # the saved 0.2.7 may share this file: never write through a hard link
            shutil.copyfile(os.path.join(out, f), t)
    t = os.path.join(HW, 'glove.png'); os.unlink(t); shutil.copyfile(os.path.join(out, 'volt_mohawk-glove-baseColor.png'), t); print('installed')
