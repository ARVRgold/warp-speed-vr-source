"""Embroidery renderer. A design is an Art drawing whose fills are thread tokens, color@angle:
    red@30   tatami fill, threads run at 30 degrees      ink@s   satin, threads run across the shape by themselves      navy@t   bare twill cloth
The drawing is rendered twice without anti-aliasing (thread color, then angle / kind / element id); numpy lays the threads, lights them and adds the
merrowed border and the pucker."""
import re
from zine import *

THREAD = dict(ink=0x1D1A1E, bone=0xEDE3CB, red=0xE0332A, pink=0xFF3A98, gold=0xF3B12A, yellow=0xF2E02A, lime=0x93DF22, cyan=0x2CC3E4, violet=0x8E57EC, orange=0xF27320, grey=0x8D8F98, slate=0x4A4E5C, brown=0x8A5530, navy=0x232C56,
              teal=0x12707A, plum=0x4A1E54, wine=0x6E1826, sky=0x8FD4E8, forest=0x1F5236, smoke=0x343138, white=0xF8F4EA)
S = 3; N = 384

def tokens(svg):
    """Two SVGs from one: real colors, and (angle, kind, id)."""
    ids = [0]; held = {}
    def color(m): return '%s="#%06x"' % (m.group(1), THREAD[m.group(2)])
    def param(m):
        if m.group(0) == '<!--b-->': held.clear(); held[''] = 1; return ''
        if m.group(0) == '<!--/b-->': held.clear(); return ''
        tok = (m.group(2), m.group(3))                                       # the parts of one brush stroke are one piece of stitching
        if tok in held: i = held[tok]
        else:
            ids[0] += 1; i = ids[0] % 251 + 1
            if held: held[tok] = i
        q = m.group(3); kind, ang = (2, 0) if q == 't' else (1, 0) if q == 's' else (0, float(q) % 180); return '%s="#%02x%02x%02x"' % (m.group(1), round(ang / 180 * 240), kind * 100, i)
    pat = r'(fill|stroke)="([a-z]+)@([-\w.]+)"'; svg = svg.replace('<svg ', '<svg shape-rendering="crispEdges" ')
    return re.sub(pat, color, svg), re.sub(pat + '|<!--/?b-->', param, svg)

def hash1(r, k=0): v = np.sin(r * 127.1 + k * 311.7) * 43758.5453; return v - np.floor(v)

def lic(rng, th, n, L=16, cell=1.0):
    """Threads for satin that bends: noise smeared along the thread direction."""
    h, w = th.shape; src = rng.standard_normal((h, w)).astype(np.float32); src = ndi.gaussian_filter(src, cell); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); c, s = np.cos(th), np.sin(th); out = np.zeros((h, w), np.float32)
    for q in np.linspace(-L, L, n): out += ndi.map_coordinates(src, [yy + q * s, xx + q * c], order=1, mode='reflect')
    out -= ndi.gaussian_filter(out, 5); return out / (out.std() + 1e-6)

def embroider(art, border, seed, metal=None, over=False, bw=13, period=7.6, light=(-.55, -.83)):
    rng = np.random.default_rng(seed); n = N * S; cs, ps = tokens(art.svg(S)); A = shoot(cs, n, n, True); B = shoot(ps, n, n, True); keep = art.o; art.o = keep[:1]; cut = shoot(tokens(art.svg(S))[0], n, n, True)[..., 3] > .5; art.o = keep
    col, al, par = A[..., :3], (A[..., 3] > .5) & (over | cut), np.round(B[..., :3] * 255); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    # cloth pulls in a little wherever it was stitched
    gx, gy = noise(rng, n, n, 150, 2) * 3.2, noise(rng, n, n, 150, 2) * 3.2; ix = lambda y, x: (np.clip(y, 0, n - 1).astype(int), np.clip(x, 0, n - 1).astype(int))
    q = ix(yy + gy, xx + gx); col, al, par = col[q], al[q], par[q]; al = ndi.binary_opening(al, iterations=3)
    ang = np.radians(par[..., 0] / 240 * 180); 
    # stitch ends are uneven: slide each thread along itself, then read which shape it belongs to
    v = -xx * np.sin(ang) + yy * np.cos(ang); row = np.floor(v / period); j = (hash1(row) - .5) * 9 * (par[..., 1] < 50); q = ix(yy + j * np.sin(ang), xx + j * np.cos(ang)); col, par = np.where(al[q][..., None], col[q], col), np.where(al[q][..., None], par[q], par)
    ang = np.radians(par[..., 0] / 240 * 180).astype(np.float32); kind = np.round(par[..., 1] / 100).astype(int); lab = par[..., 2]
    din, near = ndi.distance_transform_edt(al, return_indices=True); ring = al & (din < bw * S)
    edge = (ndi.maximum_filter(lab, 3) != ndi.minimum_filter(lab, 3)) | ~al; dl = ndi.distance_transform_edt(~edge).astype(np.float32)
    # satin direction: across the shape, from the slope of its distance field
    d2 = ndi.gaussian_filter(dl, 2.0); ey, ex = np.gradient(d2); sg = 7; t2 = .5 * np.arctan2(ndi.gaussian_filter(2 * ex * ey, sg), ndi.gaussian_filter(ex * ex - ey * ey, sg)); th = np.where(kind == 1, t2, ang).astype(np.float32)
    # tatami: round threads with staggered stitch ends
    u = xx * np.cos(ang) + yy * np.sin(ang); v = -xx * np.sin(ang) + yy * np.cos(ang) + noise(rng, n, n, 70) * 1.2; row = np.floor(v / period); fr = v / period - row; prof = np.sqrt(np.clip(1 - (2 * fr - 1) ** 2, 0, 1)); Ls = 46
    e = np.abs(((u / Ls + (row % 4) * .29 + hash1(row, 3) * .10) % 1) - .5) * Ls; end = np.exp(-(((Ls / 2 - e)) / 2.6) ** 2); h = prof * 1.5 - end * 1.1; tint = (hash1(row, 1) - .5) * .13
    sat = lic(rng, th, 13); h = np.where(kind == 1, .8 + sat * .55, h); tint = np.where(kind == 1, sat * .035, tint)
    tw = (xx + yy) / 5.2; tf = tw - np.floor(tw); cloth = .35 * np.sin(np.pi * tf) + .18 * np.sin((xx - yy) / 3.1) + .1 * noise(rng, n, n, 3); h = np.where(kind == 2, cloth, h); tint = np.where(kind == 2, noise(rng, n, n, 40, 3) * .05, tint)
    puff = (1 - np.exp(-dl / 7)) * np.where(kind == 2, 0, np.where(kind == 1, 5.5, 3.6)); base = np.where((kind == 2)[..., None], col * .86, col)
    # merrowed border: a thick rope of thread whipped over the edge
    cy, cx = [float(q) for q in ndi.center_of_mass(al)]; phi = np.linspace(-np.pi, np.pi, 1441); rr = np.arange(0, n); hit = al[np.clip((cy + np.sin(phi)[:, None] * rr).astype(int), 0, n - 1), np.clip((cx + np.cos(phi)[:, None] * rr).astype(int), 0, n - 1)]; R = n - 1 - np.argmax(hit[:, ::-1], 1)
    px, py = np.cos(phi) * R, np.sin(phi) * R; arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(px), np.diff(py)))]); cnt = round(arc[-1] / (period * 1.16)); pt = np.arctan2(near[0] - cy, near[1] - cx); sa = np.interp(pt, phi, arc / arc[-1] * cnt)
    bz = np.clip(din / (bw * S), 0, 1); sa = sa + bz * 1.5; rf = sa - np.floor(sa); bh = np.sqrt(np.clip(1 - (2 * bz - 1) ** 2, 0, 1)) * 13 + np.sin(np.pi * rf) * 2.5; bt = (hash1(np.floor(sa) % cnt, 7) - .5) * .16
    nx, ny = (xx - near[1]), (yy - near[0]); bth = np.arctan2(ny, nx).astype(np.float32) + .5
    h = np.where(ring, bh, h + puff); tint = np.where(ring, bt, tint); base = np.where(ring[..., None], rgb(THREAD[border]) if isinstance(border, str) else border, base); th = np.where(ring, bth, th)
    # light from the upper left; threads across the light shine, threads along it go quiet
    h = h + noise(rng, n, n, 170, 2) * 9; h = ndi.gaussian_filter(h, .8); hy, hx = np.gradient(h); nz = 1 / np.sqrt(1 + (hx * .62) ** 2 + (hy * .62) ** 2); nxn, nyn = -hx * .62 * nz, -hy * .62 * nz; lx, ly = light; lz = .95; ll = math.sqrt(lx * lx + ly * ly + lz * lz); dif = np.clip((nxn * lx + nyn * ly + nz * lz) / ll, 0, 1)
    along = np.abs(np.cos(th) * lx + np.sin(th) * ly) / math.hypot(lx, ly); sheen = (1 - along ** 2); thr = kind != 2; thr = thr | ring
    k_ = np.where(thr, .50 + .62 * dif, .58 + .46 * dif) * np.where(thr, .86 + .26 * sheen, 1) * (1 + tint); spec = np.where(thr, np.clip(dif - .80, 0, 1) * 5 * sheen, 0) * .16
    occ = np.where((kind == 2) & ~ring, 1 - .42 * np.exp(-dl / 7), 1 - .30 * np.exp(-dl / 2.2)); iring = np.clip((din - bw * S) / 9, 0, 1); occ = np.where(ring, 1 - .25 * np.exp(-din / 5), occ * (.62 + .38 * iring))
    if metal is not None:                                                                       # lurex: dark lows, hard highs
        lum = base.mean(-1, keepdims=True); lo, hi, glint = metal; base = lo + (hi - lo) * np.clip(lum * 1.08, 0, 1); k_ = np.where(thr, (k_ - .66) * 1.75 + .72, k_ * .9); spec = np.where(thr, np.clip(dif - .74, 0, 1) * 6 * sheen ** 2, 0) * .55 + np.where(thr, (rng.random((n, n)) > .992) * .35 * (dif > .8), 0); spec = spec[..., None] * glint
    else: spec = (spec * .9)[..., None]
    out = base * (k_ * occ)[..., None] + spec; fuzz = noise(rng, n, n, 3) * .02; out = np.clip(out + fuzz[..., None], 0, 1)
    rag = din + (np.sin(np.pi * rf) - .7) * 3.2; a = np.where(al, smooth(.2, 2.4, rag), 0).astype(np.float32); pm = np.dstack([out * a[..., None], a]).astype(np.float32)
    ch = [np.asarray(Image.fromarray(pm[..., i], 'F').resize((N, N), Image.LANCZOS)) for i in range(4)]; al2 = np.clip(ch[3], 0, 1); rgb2 = np.dstack(ch[:3]) / np.maximum(al2, .03)[..., None]
    rgb2 = np.where(al2[..., None] < .03, (rgb(THREAD[border]) if isinstance(border, str) else border) * .5, rgb2); return Image.fromarray((np.clip(np.dstack([rgb2, al2]), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
