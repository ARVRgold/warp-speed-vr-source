"""Warp Speed 0.3.1 map prints: presses raw pictures (see press.py) into the prints the left-hand sheet shows.
  print.py combat RAWDIR OUTDIR [slug,...]     north-up map prints, 1024 px
  print.py track RAWDIR OUTDIR [id,...]        race backdrops (the game draws the track itself on top)
Env warp_art. Writes OUTDIR/NAME.png and one row per print in OUTDIR/rows/NAME.json; pack.py puts them in the project.
"""
import os, sys, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from press import *
from looks import COMBAT, TRACK, ALSO

SHEET = np.array([0xDD, 0xD4, 0xBF], np.float32) / 255 * 1.06     # paper, a touch brighter than the menu's; the sheet's material darkens it to PaperBrightness

def lab(c):
    c = np.clip(c, 0, 1); l = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    m = l @ np.array([[.4122, .2119, .0883], [.5363, .6807, .2817], [.0515, .1074, .6300]], np.float32); m = np.cbrt(m)
    return m @ np.array([[.2105, 1.9780, .0259], [.7936, -2.4286, .7828], [-.0041, .4506, -.8087]], np.float32)

def candidates(inks, spec):
    """Every way the press can cover a spot: (share of each ink, share of black). Coverage under 1 becomes dots."""
    n = len(inks); z = [0.] * n; o = [(tuple(z), 0.)]
    for i in range(n):
        for a in (.5, 1.): c = list(z); c[i] = a; o.append((tuple(c), 0.))
        c = list(z); c[i] = 1.; o.append((tuple(c), .45))
    for i in range(n):
        for j in range(i + 1, n):
            for a, b in ((1., 1.), (1., .5), (.5, 1.)): c = list(z); c[i], c[j] = a, b; o.append((tuple(c), 0.))
    o.append((tuple(z), .35)); o.append((tuple(z), .8)); return [c for c in o if c[0] not in spec.get('never', ())]

def mix(c, k, inks, paper_c):
    p = paper_c.copy()
    for a, i in zip(c, inks): p = p * (1 - a + a * i)
    return p * (1 - k) + TONER * k

def turned(img, deg):
    h, s, v = hsv(img); h = (h + deg) % 360 / 60; c = v * s; x = c * (1 - np.abs(h % 2 - 1)); z = np.zeros_like(c); i = np.floor(h).astype(int) % 6
    r = np.choose(i, [c, x, z, z, x, c]); g = np.choose(i, [x, c, c, x, z, z]); b = np.choose(i, [z, z, x, c, c, x]); return np.stack([r, g, b], -1) + (v - c)[..., None]

def stretch(img, mask, spec):
    if spec.get('turn'): img = turned(img, spec['turn'])
    v = img.max(-1)[mask]; lo, hi = np.percentile(v, spec.get('range', (3, 97))); o = np.clip((img - lo * .8) / max(hi - lo * .8, .05), 0, 1)
    l = o @ np.array([.3, .55, .15], np.float32); g = math.log(spec.get('mid', .5)) / math.log(max(.02, min(.9, np.median(l[mask])))); g = min(1.5, max(.4, g))
    l2 = np.clip(l, 1e-4, 1) ** g; o = o * (l2 / np.maximum(l, 1e-4))[..., None]; m = l2[..., None]
    return np.clip(m + (o - m) * spec.get('sat', 1.35), 0, 1)

def separate(raw, spec, px):
    """Ink shares per pixel (h, w, inks) and the black tint."""
    inks = [rgb(i) for i in spec['inks']]; mask = ~raw.void; img = stretch(raw.rgb, mask, spec)
    r = max(2, int(round(spec.get('flat', 5) * px))); img = flat(img, mask, r, spec.get('eps', .004)); img = flat(img, mask, r, spec.get('eps', .004))
    L = lab(img); cands = candidates(inks, spec); best = cbest = None; soft = bool(spec.get('quiet')); lw = spec.get('light', .75); big = spec.get('patch', 11) * px
    for k, (c, b) in enumerate(cands):
        t = lab(mix(c, b, inks, SHEET / SHEET.max())); d = (L[..., 0] - t[0]) ** 2 * lw + ((L[..., 1] - t[1]) ** 2 + (L[..., 2] - t[2]) ** 2) * spec.get('hue', 3.2)
        d = d + (spec.get('over', 0) if sum(x > 0 for x in c) > 1 else 0) + (.010 * b if b else 0); d = np.sqrt(d + 1e-6).astype(np.float32); f = ndi.gaussian_filter(d, 1.6 * px); g = ndi.uniform_filter(ndi.uniform_filter(d, int(big * 2)), int(big * 2)) if soft else f
        if best is None: best, which, cbest, cwhich = f, np.zeros(d.shape, np.int16), g, np.zeros(d.shape, np.int16)
        else: q = f < best; best = np.where(q, f, best); which = np.where(q, k, which); q = g < cbest; cbest = np.where(q, g, cbest); cwhich = np.where(q, k, cwhich)
    if spec.get('quiet'):
        lo, hi = spec['quiet']; q = ndi.gaussian_filter(((raw.y > lo) & (raw.y < hi) & mask).astype(np.float32), 2 * px) > .5; which = np.where(q, cwhich, which)
    share = np.array([c for c, _ in cands], np.float32)[which]; black = np.array([b for _, b in cands], np.float32)[which]
    if spec.get('sea'):                                                                                           # open water in one ink, and a second one where the lights fall on it
        lo, hi = spec['quiet']; q = ndi.gaussian_filter(((raw.y > lo) & (raw.y < hi) & mask).astype(np.float32), 1.2 * px) > .5; share[q] = spec['sea']; black[q] = 0
        if spec.get('glow'): v = raw.rgb.max(-1); v = ndi.uniform_filter(ndi.uniform_filter(v, int(40 * px)), int(40 * px)); v += .03 * noise(np.random.default_rng(7), raw.h, raw.w, 60, 2); share[q & (v > np.percentile(v[q], spec.get('lit', 86)))] = spec['glow']
    share[raw.void] = spec.get('ground', [0.] * len(inks)); black[raw.void] = spec.get('groundblack', 0.)
    return inks, share, black

def fence(P, raw, px):
    """The play fence as a band of chain-link (the sheet's legend shows the same sign): paper, a black lattice, a black line on both sides."""
    f = raw.meta.get('fence') or []
    if not f: return P
    m = raw.meta; h, w = raw.h, raw.w; im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); half = 9.5 * px
    X = lambda x: (x - m['left']) / (m['right'] - m['left']) * w; Y = lambda z: (m['top'] - z) / (m['top'] - m['bottom']) * h
    for i in range(0, len(f) - 3, 4):
        a, b = (X(f[i]), Y(f[i + 1])), (X(f[i + 2]), Y(f[i + 3])); d.line([a, b], fill=255, width=int(round(half * 2)))
        for q in (a, b): d.ellipse([q[0] - half, q[1] - half, q[0] + half, q[1] + half], fill=255)
    band = ndi.binary_closing(np.asarray(im) > 0, iterations=int(4 * px)); deep = ndi.distance_transform_edt(band); y, x = np.mgrid[0:h, 0:w]; p = 13 * px
    wire = (((x + y) % p) < 3.2 * px) | (((x - y) % p) < 3.2 * px); k = np.where(band, np.where((deep < 3 * px) | wire, .92, 0), 0); rim = ndi.binary_dilation(band, iterations=int(2 * px))
    P = np.where(rim[..., None], SHEET / max(1, SHEET.max()) if SHEET.max() > 1 else SHEET, P); return lay(P.astype(np.float32), k.astype(np.float32), TONER)

def press(name, raw, spec, out_w, kind):
    px = raw.w / 2048; seed = seed_of(name) % 9973; h, w = raw.h, raw.w; rng = np.random.default_rng(seed)
    inks, share, black = separate(raw, spec, px)
    edge, fold = lines(raw, spec.get('step', 2.), spec.get('line', 1.6) * px * 1.5)
    if spec.get('shadow'):
        sh = cast(raw, spec['mpp'], reach=int(spec['shadow'] * px)); black = np.maximum(black, np.where(sh & ~raw.void, .42, 0))
    grit = .5 + .5 * noise(rng, h, w, 5, 2); wear = .5 + .5 * noise(rng, h, w, 60, 2)
    P = np.clip(paper(rng, h, w, SHEET), 0, 1).astype(np.float32); pitch = spec.get('dot', 9.) * px
    calm = spec.get('calm', 1.)                                                                                   # < 1: the whole print steps back behind what the game draws on it
    for i, ink in enumerate(inks):
        a = share[..., i]; s = screen(h, w, pitch, (18, 75, 48, 3)[i % 4]); cov = np.where(a >= .99, 1., dots(a, s, .16)).astype(np.float32)
        cov = ndi.gaussian_filter(cov, .5 * px); cov *= 1 - spec.get('worn', .5) * smooth(.70, .86, wear * .5 + grit * .5); ox, oy = [(1.6, -1.1), (-1.5, .9), (.8, 1.7), (-1, -1.6)][i % 4]
        cov = shift(cov, ox * px, oy * px) * calm; P *= 1 - cov[..., None] * (1 - ink[None, None])
    kd = np.where(black > .75, black, dots(black, screen(h, w, pitch, 45), .16)); kd = ndi.gaussian_filter(kd.astype(np.float32), .5 * px) * spec.get('tone', .85)
    k = np.maximum(kd, np.maximum(edge * spec.get('ink', 1.), fold * spec.get('fold', .55))); k *= 1 - .5 * smooth(.72, .88, grit * .6 + wear * .4); P = lay(P, np.clip(k, 0, 1) * spec.get('blackcalm', 1.), TONER)
    P = fence(P, raw, px)
    o = to8(P).resize((out_w, min(1024, int(round(out_w * h / w)))), Image.LANCZOS); return o

def one(job):
    kind, src, out, name, spec, of = job; pre = 'track-' if kind == 'track' else ''; path = pre + name; t = time.time(); raw = Raw(src + '/' + pre + of); m = raw.meta; spec = dict(spec)
    spec['mpp'] = (m['right'] - m['left']) / raw.w; W = 1024 if raw.w >= raw.h else int(round(1024 * raw.w / raw.h)); im = press(name, raw, spec, W, kind); base = path; m['id'] = name if kind == 'track' else m['id']; im.save(out + '/' + base + '.png')
    m = {k: v for k, v in m.items() if k not in ('line', 'golds', 'hazards', 'fence')}; m['pw'], m['ph'] = im.size; json.dump(m, open(out + '/rows/' + base + '.json', 'w')); return '%s %s %.1f s' % (name, im.size, time.time() - t)

def main():
    from multiprocessing import Pool
    kind, src, out = sys.argv[1:4]; looks = COMBAT if kind == 'combat' else TRACK; only = sys.argv[4].split(',') if len(sys.argv) > 4 and sys.argv[4] else None; os.makedirs(out + '/rows', exist_ok=True)
    jobs = [(kind, src, out, n, s, n) for n, s in looks.items()] + ([(kind, src, out, n, s, of) for n, (of, s) in ALSO.items()] if kind == 'track' else [])
    jobs = [j for j in jobs if (not only or j[3] in only) and os.path.exists(src + '/' + ('track-' if kind == 'track' else '') + j[5] + '.json')]
    with Pool(min(4, len(jobs)), maxtasksperchild=2) as p:
        for r in p.imap_unordered(one, jobs): print(r, flush=True)

if __name__ == '__main__': main()
