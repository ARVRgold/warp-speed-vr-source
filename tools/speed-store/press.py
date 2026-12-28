"""press: the paper side of the store pictures. Warp burst, halftone, torn paper, ink and paper edges, speed lines, the stacked title.
All pictures are float arrays, premultiplied RGBA, 0..1, height x width x 4. Everything is seeded: the same call prints the same picture."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter, map_coordinates, shift as nshift
HERE = os.path.dirname(os.path.abspath(__file__)); SPEED = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path.insert(0, os.path.join(SPEED, 'tools', 'speed-branding'))
import build_branding as BR
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
INK, BONE, CRIMSON, VOLT, VIOLET, GOLD, CYAN, ORANGE, PINK = map(hx, ('0C0A0F', 'EFE9DC', 'FF1E56', 'C8FF00', '7B2CBF', 'FFC41A', '18D8F0', 'FF6A1A', 'FF4FA8'))
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def over(a, b): return b + a * (1 - b[..., 3:])
def flat(col, m): m = np.asarray(m, np.float32)[..., None]; return np.concatenate([np.broadcast_to(np.asarray(col, np.float32), m.shape[:2] + (3,)) * m, m], -1)
def nudged(im, dx, dy): return np.stack([nshift(im[..., c], (dy, dx), order=1) for c in range(im.shape[2])], -1) if im.ndim == 3 else nshift(im, (dy, dx), order=1)


def grown(a, r):
    """Soft mask of everything within r pixels of the figure."""
    if a.max() < .5: return np.zeros_like(a, np.float32)
    d = edt(a < .5); return np.clip(r + .5 - d, 0, 1).astype(np.float32) if r > 0 else a


def sticker(im, ink=6., paper=0., drop=(0, 0), dropk=.8, rough=0., seed=1, paper_col=BONE):
    """Ink contour, then a paper rim (torn if rough > 0), then a hard shadow, all behind the figure."""
    a = im[..., 3]; d = edt(a < .5).astype(np.float32); h, w = a.shape
    if rough: n = noise(h, w, 1.5, seed) * 2 - 1; fine = noise(h, w, .8, seed + 5) * 2 - 1; d2 = d + (n * 1.0 + fine * .5) * rough
    else: d2 = d
    out = np.zeros_like(im); rim = np.clip(ink + paper + .5 - d2, 0, 1) if paper else np.clip(ink + .5 - d, 0, 1)
    if drop != (0, 0): out = over(out, flat(INK * .5, nudged(rim, *drop) * dropk))
    if paper: out = over(out, flat(INK, np.clip(ink + paper + 2.2 - d2, 0, 1))); out = over(out, flat(paper_col, rim))
    return over(over(out, flat(INK, np.clip(ink + .5 - d, 0, 1))), im)


_n = {}
def noise(h, w, beta, seed):
    k = (h, w, beta, seed)
    if k not in _n: r = np.random.default_rng(seed); q = BR.periodic_noise(h // 2 + 1, w // 2 + 1, beta, r).astype(np.float32); q = np.asarray(Image.fromarray(q).resize((w, h), Image.BICUBIC)); m, s = q.mean(), q.std(); _n[k] = np.clip(.5 + (q - m) / s * .2, 0, 1)
    return _n[k]


def burst(w, h, c, inner, mid, outer, rays=26, twist=0., seed=3, dot=None, alt=.55, r0=.0, s=1.):
    """Warp burst round c = (x, y) in shares of the picture: uneven rays, three inks from the middle out, dots that grow toward the edge. s = pixels per 1440 of height."""
    r = np.random.default_rng(seed); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); x, y = X - c[0] * w, Y - c[1] * h; R = np.hypot(x, y) / (1440 * s); A = np.arctan2(y, x) + twist * R
    e = np.sort(r.uniform(0, 2 * np.pi, rays * 2)); e = .6 * e + .4 * np.linspace(0, 2 * np.pi, rays * 2, endpoint=False); a = np.mod(A, 2 * np.pi); i = np.searchsorted(e, a.ravel()).reshape(a.shape) % (rays * 2); d = np.min([np.abs(a - q) for q in np.r_[e, e[0] + 2 * np.pi, e[-1] - 2 * np.pi]], 0) * R * 1440 * s if rays < 60 else None
    on = (i % 2).astype(np.float32); on = np.where(on > 0, .5 + .5 * np.clip(d, 0, 1), .5 - .5 * np.clip(d, 0, 1))[..., None] if d is not None else on[..., None]
    g = ss(.10 + r0, .62 + r0, R)[..., None]; o = ss(.55 + r0, 1.15 + r0, R)[..., None]; base = np.asarray(inner) * (1 - g) + np.asarray(mid) * g; base = base * (1 - o) + np.asarray(outer) * o; dk = lambda q: np.asarray(q) * np.array([.92, .62, .80]) * (.55 + .45 * alt / .55); dark = (dk(inner) * (1 - g) + dk(mid) * g) * (1 - o) + np.asarray(outer) * o * alt; im = base * on + dark * (1 - on)
    p = (dot or 15) * s; u, v = (X + Y) * .7071 / p, (X - Y) * .7071 / p; q = np.hypot(u - np.round(u), v - np.round(v)); rad = .62 * np.sqrt(ss(.45 + r0, 1.35 + r0, R)); m = np.clip((rad - q) * p + .5, 0, 1)[..., None] * .55; im = im * (1 - m) + INK * m
    rad2 = .5 * np.sqrt(1 - ss(.10 + r0, .52 + r0, R)); m = np.clip((rad2 - q) * p + .5, 0, 1)[..., None] * .30; im = im * (1 - m) + np.minimum(np.asarray(inner) * 1.15 + .1, 1) * m
    return np.concatenate([im, np.ones((h, w, 1))], -1).astype(np.float32)


def streaks(w, h, c, n=60, r=(.35, 1.2), wide=(3, 16), cols=(BONE, VOLT, CRIMSON, CYAN), seed=5, s=1., ink=3., ang=None):
    """Speed lines that fly out of c, thin at the start and thick at the front."""
    g = np.random.default_rng(seed); k = 2; im = [Image.new('L', (w * k, h * k), 0) for _ in cols]; dr = [ImageDraw.Draw(i) for i in im]; cx, cy = c[0] * w * k, c[1] * h * k; U = 1440 * s * k
    for _ in range(n):
        a = g.uniform(0, 2 * np.pi) if ang is None else g.uniform(*ang); a0 = g.uniform(*r); L = g.uniform(.12, .5); b = a0 + L; t = g.uniform(*wide) * s * k * (.5 + a0); d = np.array([np.cos(a), np.sin(a)]); q = np.array([-d[1], d[0]]); C = np.array([cx, cy]); p = [C + d * a0 * U, C + d * b * U + q * t / 2, C + d * (b * U + t * .8), C + d * b * U - q * t / 2]; dr[g.integers(len(cols))].polygon([tuple(z) for z in p], fill=255)
    out = np.zeros((h, w, 4), np.float32)
    for i, col in zip(im, cols): m = np.asarray(i.resize((w, h), Image.LANCZOS), np.float32) / 255; out = over(out, flat(INK, grown(m, ink * s))); out = over(out, flat(col, m))
    return out


def shards(w, h, c, n=46, r=(.3, 1.1), size=(8, 30), cols=(VOLT, CRIMSON, GOLD, CYAN, PINK, BONE), seed=9, s=1.):
    """Paper scraps, bolts and stars thrown toward the viewer: larger the farther out."""
    g = np.random.default_rng(seed); k = 2; out = np.zeros((h, w, 4), np.float32); im = [Image.new('L', (w * k, h * k), 0) for _ in cols]; dr = [ImageDraw.Draw(i) for i in im]; U = 1440 * s * k
    for _ in range(n):
        a = g.uniform(0, 2 * np.pi); q = g.uniform(*r); z = g.uniform(*size) * s * k * (.3 + q * 1.2); x, y = c[0] * w * k + np.cos(a) * q * U, c[1] * h * k + np.sin(a) * q * U; t = g.uniform(0, 2 * np.pi); kind = g.integers(3)
        if kind == 0: P = [(-1, -.55), (.9, -.7), (1, .5), (-.8, .75)]
        elif kind == 1: P = [(np.cos(i * np.pi / 5) * (1 if i % 2 == 0 else .45), np.sin(i * np.pi / 5) * (1 if i % 2 == 0 else .45)) for i in range(10)]
        else: P = [(-.2, -1.3), (.6, -1.3), (.12, -.25), (.62, -.25), (-.5, 1.4), (-.1, .15), (-.6, .15)]
        P = np.array(P) * z; P = P @ np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]]) * (1, g.uniform(.55, 1)); dr[g.integers(len(cols))].polygon([(x + p[0], y + p[1]) for p in P], fill=255)
    for i, col in zip(im, cols): m = np.asarray(i.resize((w, h), Image.LANCZOS), np.float32) / 255; out = over(out, flat(INK, grown(m, 4 * s))); out = over(out, flat(col, m))
    return out


def solid(M, r):
    """The mask without the hairs that the letter cutter leaves between letters: only what is near a body thicker than 2 r."""
    return M * (edt(~(edt(M > .5) > r)) <= r * 1.9 + 2)


def title(width, lines=(('WARP', 1.68), ('SPEED VR', 1.)), hot='VR', k=2, seed='store', depth=.16, line=.075, grit=1., streak=True, gap=.13, volt=True, plate=0.):
    """The word mark of the game (letters of build_branding.py) stacked: every line fills the same width, printed fat for small sizes:
    ink contour, a block of ink and crimson behind it, halftone foot. Returns the picture, cut to its content plus a margin."""
    BRg, sh = 20., .26; W = int(width * k); units = max(BR.word_width(t, BRg) * z for t, z in lines); u = W / (units + sh * 140 * max(z for _, z in lines)); cap1 = 140 * u; m = int(cap1 * .55); caps = [cap1 * z for _, z in lines]; H = int(sum(caps) + gap * cap1 * (len(lines) - 1)); w, h = W + 2 * m, H + 2 * m; L = np.zeros((h, w)); hotm = L.copy(); y = m; rel = np.zeros((h, w)); yy, xx = np.mgrid[0:h, 0:w]
    for t, z in lines:
        cap = cap1 * z; ku = cap / 140; ww = BR.word_width(t, BRg) * ku; below = (m + H - y - cap); x = m + (W - ww - sh * cap) / 2 + (0 if len(lines) == 1 else 0); mk = BR.word_mask(t, w, h, x, y, cap, sh, BRg, 66, 6); band = (yy >= y - 2) & (yy <= y + cap + 2); mk = mk * band; L = np.maximum(L, mk); rel = np.where(band, (yy - y) / cap, rel)
        if hot and t.endswith(hot): hotm = np.maximum(hotm, BR.word_mask(hot, w, h, x + (BR.word_width(t, BRg) - BR.word_width(hot, BRg)) * ku, y, cap, sh, BRg, 66, 6) * mk)
        y += cap + gap * cap1
    L = solid(L, 4 * k); hotm = solid(hotm, 4 * k) if hot else hotm
    r = BR.rng(seed); out = np.zeros((h, w, 4), np.float32); key = line * cap1; d = edt(L < .5).astype(np.float32); body = np.clip(key + .5 - d, 0, 1); n = max(2, int(depth * cap1)); 
    if plate: out = over(out, flat(INK, np.clip(plate * cap1 + .5 - edt(body < .5), 0, 1)))
    block = np.zeros((h, w), np.float32)
    for i in range(n + 1): block = np.maximum(block, np.roll(np.roll(body, i, 0), int(round(i * .55)), 1))
    edge = np.clip(key * .45 + .5 - edt(block < .5), 0, 1).astype(np.float32); out = over(out, flat(INK, edge)); inner = np.maximum(block - body, 0); inner = np.clip(1 - edt(1 - np.maximum(block, body) > .5) * 0, 0, 1) * block; out = over(out, flat(hx('34107A'), inner * (yy - m < h)))
    st = np.clip((np.sin((xx + yy * .9) / cap1 * 46) * .5 + .5 - .55) * 8, 0, 1) * block; out = over(out, flat(hx('5B25C9'), st * .85)); out = over(out, flat(INK, body))
    if streak:
        mm, dd = BR.new_mask(w, h)
    e = max(2, int(cap1 * .022))
    if volt: out = over(out, flat(VOLT, np.clip(np.roll(np.roll(L, e, 1), -e, 0), 0, 1) * body)); out = over(out, flat(CRIMSON, np.clip(np.roll(np.roll(L, -e, 1), e, 0), 0, 1) * body))
    face = hx('FFFBEF')[None, None] * (1 - ss(.35, 1.0, rel)[..., None] * .10); f = np.concatenate([face * L[..., None], L[..., None]], -1).astype(np.float32); out = over(out, f); out = over(out, flat(hx('FFFBEF'), np.clip(key * .42 + .5 - edt(hotm < .5), 0, 1) * (hotm.max() > 0))) if hot else out; out = over(out, flat(CRIMSON, hotm))
    ht = BR.halftone(h, w, np.clip((rel - .60) / .40, 0, 1) * .42, pitch=cap1 / 15., angle_deg=30) * L; out = over(out, flat(hx('3A1140'), ht * .72 * (1 - hotm))); out = over(out, flat(hx('8E0032'), ht * .8 * hotm))
    if grit:
        sm, dd = BR.new_mask(w, h)
        for _ in range(int(20 * grit)): x, y, q, a = r.uniform(m, m + W), r.uniform(m, m + H), r.uniform(.02, .07) * W, r.normal(-.25, .12); dd.line([(x, y), (x + q * np.cos(a), y + q * np.sin(a))], fill=255, width=int(max(1, cap1 * .012)))
        out = over(out, flat(INK, BR.arr(sm).astype(np.float32) * L * .8))
    q = [np.asarray(Image.fromarray(out[..., c].astype(np.float32)).resize((w // k, h // k), Image.LANCZOS)) for c in range(4)]; return np.clip(np.stack(q, -1), 0, 1)


def put(im, a, x, y, rot=0.):
    """Paste a at its middle x, y (pixels)."""
    if rot: q = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1'), 'RGBA').rotate(rot, Image.BICUBIC, expand=True); a = np.asarray(q, np.float32) / 255
    h, w = a.shape[:2]; x0, y0 = int(round(x - w / 2)), int(round(y - h / 2)); X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + w, im.shape[1]), min(y0 + h, im.shape[0]); im = im.copy(); im[Y0:Y1, X0:X1] = over(im[Y0:Y1, X0:X1], a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]); return im


def png(im, path): Image.fromarray((np.clip(im[..., :3] + (1 - im[..., 3:]) * 0, 0, 1) * 255 + .5).astype('u1')).save(path)
