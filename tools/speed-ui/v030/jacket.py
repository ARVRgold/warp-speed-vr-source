"""The back of the denim battle jacket: worn cloth, seams, studs and 24 chalked patch places, plus jacket.json with where each patch goes."""
import json
from zine import *
from patches import NAMES

N = 1536; JOBS = [('jacket', 'jacket')]; HERE = os.path.dirname(os.path.abspath(__file__))
OUT = 'M560 92Q768 142 976 92L1108 128Q1236 158 1338 214Q1290 330 1296 452Q1306 588 1404 676L1392 1010L1408 1392L1398 1500Q768 1530 138 1500L128 1392L144 1010L132 676Q230 588 240 452Q246 330 198 214Q300 158 428 128Z'
COLLAR = 'M520 104Q540 44 604 30Q768 6 932 30Q996 44 1016 104L1042 186Q768 262 494 186Z'
YOKE = [(238, 398), (420, 424), (600, 442), (768, 470), (936, 442), (1116, 424), (1298, 398)]
SEAMS = [YOKE, [(470, 430), (452, 700), (470, 1000), (520, 1394)], [(1066, 430), (1084, 700), (1066, 1000), (1016, 1394)], [(126, 1392), (450, 1408), (768, 1412), (1086, 1408), (1410, 1392)]]
RIM = [[(198, 214), (246, 330), (240, 452), (228, 590), (132, 676)], [(1338, 214), (1290, 330), (1296, 452), (1308, 590), (1404, 676)]]
# x, y, size, tilt in degrees clockwise; the big one is the career patch
PLACE = dict(terminal_velocity=(356, 296, 196, -9), paper_plane=(552, 334, 196, 7), harmony=(768, 340, 200, -3), drive_by=(984, 334, 196, -8), mosh=(1180, 296, 196, 9),
             low_pass=(358, 520, 212, -6), icarus=(572, 548, 206, 9), winner=(964, 548, 206, -7), clean_set=(1178, 522, 212, 8),
             road_crew=(270, 736, 220, 6), warp_core=(482, 768, 208, -8), top_of_the_bill=(768, 764, 372, 0), gold_record=(1054, 768, 208, 10), full_stack=(1266, 736, 214, -7),
             last_call=(276, 966, 212, -6), needle_drop=(494, 992, 212, 7), stage_crasher=(1042, 992, 212, -8), eleven=(1260, 966, 212, 7),
             return_to_sender=(264, 1202, 220, 8), band_practice=(492, 1222, 214, -7), photo_finish=(716, 1086, 206, -5), crowd_surf=(880, 1222 + 38, 214, 6), mix_master=(1042 + 62, 1218, 214, 9), podium=(1306, 1200, 204, -8))

def layout(sil):
    """Slide the places apart until no two real silhouettes touch and none crosses the cloth edge."""
    P = {q: list(v) for q, v in PLACE.items()}; names = list(P); rad = {}
    for q in names: a = sil[q]; yy, xx = np.nonzero(a); t = np.arctan2(yy - 192, xx - 192); r = np.hypot(yy - 192, xx - 192); rad[q] = np.array([r[np.abs((t - b + np.pi) % (2 * np.pi) - np.pi) < .10].max() for b in np.linspace(-np.pi, np.pi, 72, endpoint=False)]) / 384
    def reach(q, ang): i = ((ang - math.radians(P[q][3]) + np.pi) % (2 * np.pi)) / (2 * np.pi) * 72; return rad[q][int(i) % 72] * P[q][2]
    m = np.asarray(Image.fromarray((shoot('<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="1536"><path d="%s" fill="#fff"/></svg>' % OUT, N, N)[..., 0] * 255).astype(np.uint8))) > 127; din = ndi.distance_transform_edt(m); din[:246] = np.minimum(din[:246], 20); gy, gx = np.gradient(ndi.gaussian_filter(din, 6))
    for step in range(1500):
        mv = {q: np.zeros(2) for q in names}; bad = 0
        for i, q in enumerate(names):
            for w in names[i + 1:]:
                d = np.array(P[w][:2]) - P[q][:2]; L = np.hypot(*d); need = max(reach(q, math.atan2(d[1], d[0]) + e) + reach(w, math.atan2(-d[1], -d[0]) + e) for e in (-.3, 0, .3)) + 9
                if L < need: u = d / L * (need - L) * .5; wq = .15 if q == 'top_of_the_bill' else 1; ww = .15 if w == 'top_of_the_bill' else 1; mv[q] -= u * wq; mv[w] += u * ww; bad += 1
            x, y = P[q][:2]; e = din[int(np.clip(y, 0, N - 1)), int(np.clip(x, 0, N - 1))]; nd = P[q][2] * .5 + 22
            if e < nd or y + P[q][2] * .5 > 1394: g_ = np.array([gx[int(y), int(x)], gy[int(y), int(x)]]); g_ = g_ / (np.hypot(*g_) + 1e-6) if e < nd else np.zeros(2); mv[q] += g_ * max(0, nd - e) * .6 - np.array([0, max(0, y + P[q][2] * .5 - 1394)]) * .5
        for q in names: P[q][0] += float(np.clip(mv[q][0], -6, 6)) * .7; P[q][1] += float(np.clip(mv[q][1], -6, 6)) * .7
        if not bad: break
        if step % 60 == 59:                                                      # still crowded: everybody shrinks one percent
            for q in names: P[q][2] *= .99
    return P

def place(im, x, y, size, tilt):
    s = round(size); q = im.resize((s, s), Image.LANCZOS).rotate(-tilt, Image.BICUBIC, expand=True); c_ = Image.new(im.mode, (N, N)); c_.paste(q, (round(x - q.width / 2), round(y - q.height / 2))); return c_

def dashes(pts, off, L=15, gap=7, w=4.2, per=60):
    s, a, b = sides(pts, [abs(off) * 2] * 2, per); r = np.array(a if off > 0 else b); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(r, axis=0).T))]); o = []
    t = 0
    while t + L < d[-1]: p = [(np.interp(q, d, r[:, 0]), np.interp(q, d, r[:, 1])) for q in (t, t + L)]; o.append('<path d="M%s %sL%s %s" stroke="#fff" stroke-width="%s" stroke-linecap="round"/>' % (f(p[0][0]), f(p[0][1]), f(p[1][0]), f(p[1][1]), w)); t += L + gap
    return ''.join(o)

def make(group, name):
    """Needs the patch silhouettes, so it renders them itself (alpha only)."""
    import patches; from stitch import tokens, S
    from concurrent.futures import ThreadPoolExecutor
    svg = [re_first(getattr(patches, q)()[0], q, tokens) for q in NAMES]
    with ThreadPoolExecutor(6) as ex: sil = {q: m[..., 3] > .5 for q, m in zip(NAMES, ex.map(lambda s: shoot(s, 384, 384, True), svg))}
    P = layout(sil); return paint(P, sil)

def re_first(a, name, tokens):
    if name != 'road_crew': a.o = a.o[:1]
    return tokens(a.svg(1))[0]

def paint(P, sil):
    rng = np.random.default_rng(1977); hd = '<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="1536" fill="none">%s</svg>'; al = lambda body: shoot(hd % body, N, N, True)[..., 3]
    r = random.Random(5); fr = ''                                                                             # sleeves were cut off with a knife: loose warp threads
    for q, m in ((RIM[0], -1), (RIM[1], 1)):
        s = np.array(spline(q, 90))
        for i in range(0, len(s), 1):
            x, y = s[i]; L = r.uniform(8, 44) * (1 if r.random() < .8 else 1.7); t = math.radians((180 if m < 0 else 0) + r.uniform(-34, 34) + (12 * m)); bx = r.uniform(-9, 9)
            fr += '<path d="M%s %sq%s %s %s %s" stroke="#fff" stroke-width="%s"/>' % (f(x - m * 8), f(y), f(math.cos(t) * L * .5), f(math.sin(t) * L * .5 + bx), f(math.cos(t) * L), f(math.sin(t) * L), f(r.uniform(1.0, 2.4)))
    body, col = al('<path d="%s" fill="#fff"/>' % OUT), al('<path d="%s" fill="#fff"/>' % COLLAR); fray = al(fr)
    seam = al(''.join('<path d="%s" stroke="#fff" stroke-width="3"/>' % catmull(q, False) for q in SEAMS)); d = ndi.distance_transform_edt(seam < .4).astype(np.float32); dc = ndi.distance_transform_edt(col > .5); do = ndi.distance_transform_edt(body > .5); dcol = ndi.distance_transform_edt(col < .5)
    hem = [(128, 1492), (450, 1508), (768, 1512), (1086, 1508), (1408, 1492)]; inner = [(q[0][0] + (26 if q is RIM[0] else -26), q[0][1]) and [(x + (24 if q is RIM[0] else -24), y) for x, y in q] for q in RIM]; ced = [(520, 104), (540, 58), (604, 44), (768, 24), (932, 44), (996, 58), (1016, 104), (1042, 186), (768, 224), (494, 186), (520, 104)]
    st = al(''.join(dashes(q, o) for q in SEAMS[:3] for o in (9, 19)) + ''.join(dashes(SEAMS[3], o) for o in (11, -13)) + dashes([(x, y - 22) for x, y in hem], 1) + ''.join(dashes(q, 1) for q in inner) + dashes([(530, 172), (768, 206), (1006, 172)], 1) + dashes([(552, 108), (572, 66), (640, 54), (768, 44), (896, 54), (964, 66), (984, 108)], 1))
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); n1 = lambda cell, o=1: noise(rng, N, N, cell, o)
    # cloth relief: folds, seam ridges, puckers that run off the stitching
    pk = n1(26, 2) * np.exp(-d / 26) * 6.5 + n1(22, 2) * np.exp(-do / 26) * 5; ridge = 5.5 * np.exp(-(d / 13) ** 2); folds = n1(420, 3) * 34 + n1(130, 2) * 7
    big = folds + pk + ridge + np.where(col > .5, 13 * smooth(0, 26, dc) + n1(60, 2) * 3, 0); hem_ = np.exp(-(np.abs(yy - (1452 + 14 * np.sin(np.pi * xx / N))) / 46) ** 4) * 5; big += hem_
    tw = (xx * .86 + yy) / 4.3; tn = n1(3) * .7; twill = np.sin(2 * np.pi * tw + tn * 1.4); slub = ndi.gaussian_filter(rng.standard_normal((N, N)).astype(np.float32), (9, .6)); slub /= slub.std(); weft = ndi.gaussian_filter(rng.standard_normal((N, N)).astype(np.float32), (.6, 6)); weft /= weft.std()
    b = ndi.gaussian_filter(big, 1.6); by, bx_ = np.gradient(b); sh = np.clip(.5 + (-bx_ * -.55 - by * -.83) * .34, 0, 1.2)
    hp = b - ndi.gaussian_filter(b, 15); wear = .30 + hp * .085 + n1(300, 3) * .20 + n1(60, 3) * .10 + .30 * np.exp(-(np.abs(d - 5) / 9) ** 2) * (n1(18, 2) * .8 + .7) + .34 * np.exp(-do / 11) + np.where(col > .5, .34 * np.exp(-dc / 9), 0) + .10 * np.exp(-(((xx - 768) / 470) ** 2 + ((yy - 860) / 420) ** 2) * 1.3)
    chalk = np.zeros((N, N), np.float32); under = np.zeros((N, N), np.float32)
    for q, (x, y, size, tilt) in P.items():
        m = np.asarray(place(Image.fromarray((sil[q] * 255).astype(np.uint8)), x, y, size * .95, tilt), np.float32) / 255; g_ = ndi.gaussian_filter(m, 2); x0, x1, y0, y1 = [int(np.clip(v, 0, N)) for v in (x - size, x + size, y - size, y + size)]; din = ndi.distance_transform_edt(m[y0:y1, x0:x1] > .5); t = np.arctan2(yy - y, xx - x)[y0:y1, x0:x1]; k_ = round(size * 2.6 / 30)
        band = smooth(4.2, 2.2, np.abs(din - 4)) * (din > 0) * (np.sin(t * k_) > -.35); chalk[y0:y1, x0:x1] = np.maximum(chalk[y0:y1, x0:x1], band); under = np.maximum(under, g_)
    wear = np.clip(wear - under * .10, 0, 1.1); lo, mid, hi = rgb(0x141B2C), rgb(0x33486B), rgb(0x9FB2C6); w3 = wear[..., None]; base = np.where(w3 < .5, lo + (mid - lo) * (w3 / .5), mid + (hi - mid) * np.clip((w3 - .5) / .6, 0, 1))
    fl = np.clip(twill * .5 + .5, 0, 1) * (.35 + .65 * np.clip(wear, 0, 1)); base = base * (1 + (slub * .075 + weft * .035)[..., None]) + (fl[..., None] - .3) * np.array([.105, .125, .14], np.float32); out = base * (.60 + .72 * sh)[..., None]
    groove = np.exp(-(d / 2.0) ** 2) * .62 + np.where((col < .5) & (yy > 60), .60 * np.exp(-dcol / 13), 0); out = out * (1 - np.clip(groove, 0, .85))[..., None]; out *= (1 - .42 * np.exp(-do / 26) * (col < .5))[..., None]
    ck = (chalk * .66 * (.35 + .65 * smooth(-.9, .2, n1(5, 2))) * (.80 + .20 * fl))[..., None]; out = out * (1 - ck) + rgb(0xE8E4D4)[None, None] * ck      # one noise field: rubbed chalk, no dark specks
    # topstitching sinks into the cloth and throws a small shadow
    ss = ndi.shift(ndi.gaussian_filter(st, 1.6), (2.2, 1.4), order=1); out *= (1 - .55 * ss * (1 - st))[..., None]; sy, sx = np.gradient(ndi.gaussian_filter(st, 1.1)); thr = np.array(rgb(0xD69A3C)) * np.clip(.80 + (sx * .55 + sy * .83) * 1.6 + n1(4) * .10, .3, 1.5)[..., None]; miss = smooth(1.0, 1.15, n1(26, 2)); stm = st * (1 - miss); out = out * (1 - stm[..., None]) + thr * stm[..., None]
    a_ = np.maximum(body, col); fc = np.array(rgb(0xC9D0D2)) * (.72 + .3 * n1(6)[..., None]); fr_ = fray * (1 - body * smooth(4, 14, do)); out = np.where(a_[..., None] > .5, out, fc); out = out * (1 - (fr_ * .8)[..., None]) + fc * (fr_ * .8)[..., None]; a_ = np.maximum(a_, fr_ * .92)
    # metal: pyramid studs along yoke, collar and shoulders; two tabs with buttons
    o = []
    def stud(x, y, s, t):
        o.append('<g transform="translate(%s %s) rotate(%s)"><rect x="%s" y="%s" width="%s" height="%s" rx="4" fill="#07070a" fill-opacity=".55" transform="rotate(%s) translate(4 7) rotate(%s)"/>' % (f(x), f(y), f(t), f(-s), f(-s), f(2 * s), f(2 * s), f(-t), f(t)))
        for i, sh_ in enumerate((0xF4F6FA, 0x9EA3AE, 0x4B4E59, 0xBFC4CE)): a0, b0 = [(-s, -s), (s, -s), (s, s), (-s, s)][i], [(s, -s), (s, s), (-s, s), (-s, -s)][i]; o.append('<path d="M%s %sL%s %sL0 0Z" fill="#%06x"/>' % (f(a0[0]), f(a0[1]), f(b0[0]), f(b0[1]), sh_))
        o.append('<path d="M%s %sL%s %s" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/><rect x="%s" y="%s" width="%s" height="%s" rx="3" stroke="#22232a" stroke-width="1.6"/></g>' % (f(-s * .7), f(-s * .7), f(-s * .12), f(-s * .12), f(-s), f(-s), f(2 * s), f(2 * s)))
    def run(pts, off, step, s, t0=0.0):
        q, a0, b0 = sides(pts, [abs(off) * 2 + .01] * 2, 60); r_ = np.array(a0 if off > 0 else b0); dd = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(r_, axis=0).T))]); k_ = int((dd[-1] - 2 * t0) // step)
        for i in range(k_ + 1): e = (dd[-1] - k_ * step) / 2 + i * step; x, y = np.interp(e, dd, r_[:, 0]), np.interp(e, dd, r_[:, 1]); x2, y2 = np.interp(e + 4, dd, r_[:, 0]), np.interp(e + 4, dd, r_[:, 1]); stud(x, y, s, math.degrees(math.atan2(y2 - y, x2 - x)) if (x2, y2) != (x, y) else 0)
    run([(560, 126), (768, 160), (976, 126)], .01, 46, 14); run([(258, 212), (350, 178), (462, 152)], .01, 44, 14); run([(1074, 152), (1186, 178), (1278, 212)], .01, 44, 14)
    for m in (-1, 1):
        x = 768 + m * 420; o.append('<g transform="translate(%d 1456) rotate(%s)"><path d="M%d -26L%d -26L%d 0L%d 26L%d 26Z" fill="#101725" fill-opacity=".55" transform="translate(3 7)"/><path d="M%d -26L%d -26L%d 0L%d 26L%d 26Z" fill="#3c5277" stroke="#1a2438" stroke-width="3"/><path d="M%d -18L%d -18L%d 0L%d 18L%d 18Z" stroke="#d69a3c" stroke-width="3" stroke-dasharray="11 6"/>' % ((x, f(-m * 1.5)) + tuple(q * -m for q in (-90, 74, 96, 74, -90)) * 2 + tuple(q * -m for q in (-82, 70, 86, 70, -82))))
        o.append('<circle cx="%d" cy="2" r="19" fill="#0a0a0d" fill-opacity=".5"/><circle cx="%d" cy="-1" r="17" fill="#8f7a4e" stroke="#2c2415" stroke-width="2.5"/><circle cx="%d" cy="-1" r="10" fill="#6d5a34"/><path d="M%d -9a13 13 0 0 1 11 -4" stroke="#f4e6b8" stroke-width="3.4" stroke-linecap="round"/></g>' % (-m * 62, -m * 62, -m * 62, -m * 62 - 9))
    mt = shoot(hd % ''.join(o), N, N, True); ma = mt[..., 3:]; grime = (1 - .22 * smooth(.2, 1, n1(14, 3)))[..., None]; pm = out * (1 - ma) + mt[..., :3] * grime * ma; a_ = np.maximum(a_, ma[..., 0])
    out = np.clip(pm + n1(2)[..., None] * .012, 0, 1); im = Image.fromarray((np.dstack([out, np.clip(a_, 0, 1)]) * 255 + .5).astype(np.uint8), 'RGBA'); im.places = P; return im

def write_json(path, P):
    rows = [dict(id=q, x=round(x, 1), y=round(y, 1), u=round(x / N, 5), v=round(1 - y / N, 5), size=round(s, 1), sizeUv=round(s / N, 5), tilt=round(t, 1), tiltZ=round(-t, 1)) for q, (x, y, s, t) in P.items()]
    with open(path, 'w') as fh: json.dump(dict(texture='jacket', width=N, height=N, note='x, y: patch centre in pixels from the top left. u, v: the same centre from the bottom left, 0 to 1 (Unity). size: edge of the square patch picture. tilt: degrees clockwise; tiltZ: Unity z rotation. No two patches overlap.', places=rows), fh, indent=1); fh.write('\n')
