"""MIDNIGHT MONSTERS driver (0.3.1): one new painted skin per gun, from one art file `monster_<gun>.py`.

Run through the lane's wrapper (own lock, 6 GB cap):  R=/home/you/ashfall/campaign/speed/v031/guns/run.sh   (LOCK=... for another lock)
    $R -m speedfine.monsters template <gun>       # the gun with a mm grid, its slots and its sides: draw on this  (3 s)
    $R -m speedfine.monsters art <gun> [z0 z1 y0 y1]   # the flat posters only, or a crop of them                  (2 to 5 s)
    $R -m speedfine.monsters look <gun>           # paints and renders right, left, shooter and 3/4 beside the old skins (15 s)
    $R -m speedfine.monsters close <gun> z y [half]    # both sides close up round a point, from the last look      (2 s)
    $R -m speedfine.monsters board <gun>          # the last look on one picture, with the size of the menu photo            (1 s)
    $R -m speedfine.monsters install <gun>        # writes the skin's files, appends its index row, makes its menu photo  (12 s after look, 20 s otherwise)
    $R -m speedfine.monsters sheet [gun ...]      # every installed monster, read back from the game's files  (1 s a gun)
    $R -m speedfine.monsters fit [gun ...]        # a plain ruler painted on the gun: shows how a drawing will wrap  (6 s)
"""
import fcntl, hashlib, importlib, json, os, pickle, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

from . import common as C
from . import monster_geo as G
from . import monster_paint as MP
from . import lacquer as L
from fine import export, texpack

BG = (.29, .32, .37)


def module(gun): return importlib.import_module('speedfine.monster_' + gun)


# ------------------------------------------------------------------------------------------------ renders
def raw(slots): return [C.RawChart('%s#%d' % k, d, '%s#%d' % k, d['off']) for k, d in slots if len(d['T'])]


def dressed(gun, skin): return C.installed_skin(gun, skin)


def fresh(slots, albedo, surface): sh = C.pbr_shader(albedo, surface); return C.prime(sh, raw(slots)), sh


def side(ch, sh, name, size, half=None, mid=None, ss=2):
    lo, hi = L.bounds(ch); mid = (lo + hi) / 2 if mid is None else mid; half = half or max((hi[2] - lo[2]) / 2, (hi[1] - lo[1]) / 2 * size[0] / size[1]) * 1.03; return C.Ortho(name, tuple(mid), half, size).render(ch, mode='pbr', shader=sh, background=BG, supersample=ss)


def shooter(ch, sh, size, gun=None):
    """The player's eye: gun held low in the right hand, seen from behind, above and to the left (distances in world mm)."""
    k = 1 / (_scale(gun) if gun else .8); lo, hi = L.bounds(ch); front = min(hi[2], 420 * k); return C.persp(ch, (-150 * k, 250 * k, -330 * k), (-8, 0, front * .42), size=size, fov=58, mode='pbr', shader=sh, background=BG, supersample=2)


def quarter(ch, sh, size, yaw=38, pitch=16, zoom=1.0): return L.quarter(ch, sh, size, yaw, pitch, zoom)


def rows(tiles):
    w = max(sum(i.width for i in r) for r in tiles); out = Image.new('RGB', (w, sum(max(i.height for i in r) for r in tiles)), (18, 18, 20)); y = 0
    for r in tiles:
        x = 0
        for i in r: out.paste(i.convert('RGB'), (x, y)); x += i.width
        y += max(i.height for i in r)
    return out


def _aspect(ch): lo, hi = L.bounds(ch); return (hi[1] - lo[1]) / (hi[2] - lo[2])


def compare(gun, ch, sh, label, out):
    """The new skin beside every older one: same lights, same scale; right, left, shooter's view, and the size it has at 3 m."""
    old = [s['id'] for s in G.index_row(gun)['skins'] if s['id'] != module(gun).ID]; W = 900; sets = [(label, ch, sh)] + [(o, *dressed(gun, o)) for o in old]; lo = np.min([L.bounds(c)[0] for _, c, _ in sets], 0); hi = np.max([L.bounds(c)[1] for _, c, _ in sets], 0); mid = (lo + hi) / 2; H = int(min(620, W * (hi[1] - lo[1]) / (hi[2] - lo[2]) * 1.1)); half = max((hi[2] - lo[2]) / 2, (hi[1] - lo[1]) / 2 * W / H) * 1.03; tiles = []
    for name, c, s in sets:
        r, l = side(c, s, 'right', (W, H), half, mid), side(c, s, 'left', (W, H), half, mid); C.caption(r, name, 16); px = int(520 * (hi[2] - lo[2]) / 1000 * _scale(gun)); far = Image.new('RGB', (px + 20, H), tuple(int(v * 255) for v in BG)); t = r.crop((0, 27, W, H)).resize((px, int(px * (H - 27) / W)), Image.LANCZOS); far.paste(t, (10, 30)); t = l.crop((0, 27, W, H)).resize((px, int(px * (H - 27) / W)), Image.LANCZOS); far.paste(t, (10, H // 2 + 10)); C.caption(far, 'at 3 m', 14); tiles.append([r, l, shooter(c, s, (int(H * 1.25), H), gun), far])
    rows(tiles).save(out)


def _scale(gun):
    import re
    t = open(C.SPEED + '/Assets/Ashfall/Integration/Playable/HandsWeapons/R23HandsWeapons.cs').read()
    ids = re.search(r'weaponIds\s*=\s*\{([^}]*)\}', t); v = t[t.index('modelScales={') + 13:]; v = re.sub(r'\(R27WeaponArtGate[^?]*\?[^:]*:([^)]*)\)', r'\1', v[:v.index('};')]); vals = [x.strip() for x in v.split(',')]
    try: i = [s.strip().strip('"') for s in ids.group(1).split(',')].index(gun); return float(vals[i].rstrip('f'))
    except Exception: return .8


# ------------------------------------------------------------------------------------------------ commands
def bake(gun, out):
    """Paints the maps, or takes the last ones when the art file, the toolkit and the base mesh are still the same (so install after look is quick)."""
    art = module(gun); here = os.path.dirname(os.path.abspath(__file__)) + '/'; src = [here + f for f in ('monster_%s.py' % gun, 'monster_geo.py', 'monster_kit.py', 'monster_paint.py')]
    t, slots, entry = G.texels(gun, getattr(art, 'BASE', None), getattr(art, 'DENSITY', ()), getattr(art, 'TAG', '')); key = hashlib.sha1(b''.join(open(f, 'rb').read() for f in src) + repr(entry).encode()).hexdigest(); os.makedirs(out, exist_ok=True); note = out + '/slots.pkl'
    if os.path.exists(note):
        old, slots2 = pickle.load(open(note, 'rb'))
        if old == key: print('%s: maps unchanged since the last look' % gun); return art, t, slots2, np.asarray(Image.open(out + '/albedo.png')), np.asarray(Image.open(out + '/surface.png'))
        os.remove(note)
    a, s, slots = MP.paint(art, t, slots); Image.fromarray(a).save(out + '/albedo.png', compress_level=1); Image.fromarray(s).save(out + '/surface.png', compress_level=1); pickle.dump((key, slots), open(note, 'wb')); return art, t, slots, a, s


def look(gun):
    t0 = time.time(); w = G.WORK + gun; art, t, slots, a, s = bake(gun, w); t1 = time.time(); ch, sh = fresh(slots, a, s); H = int(min(1100, 1900 * _aspect(ch) * 1.08 + 20))
    for v in ('right', 'left'): side(ch, sh, v, (1900, H)).save('%s%s-%s.png' % (G.LANE, gun, v))
    shooter(ch, sh, (1700, 1250), gun).save('%s%s-shooter.png' % (G.LANE, gun)); quarter(ch, sh, (1700, 950), zoom=1.45).save('%s%s-quarter.png' % (G.LANE, gun)); quarter(ch, sh, (1700, 950), yaw=145, zoom=1.45).save('%s%s-quarter-left.png' % (G.LANE, gun)); compare(gun, ch, sh, art.LABEL + ' (new)', '%s%s-compare.png' % (G.LANE, gun))
    print('%s painted in %.1fs, rendered in %.1fs; art covers %.0f%% of the surface' % (gun, t1 - t0, time.time() - t1, 100 * (~t.quiet).mean()))


def board(gun):
    """The last look on one picture: right, left, 3/4 from the left, the shooter's eye, and the right side as small as the menu photo (192 px, and that times 3)."""
    p = lambda v: Image.open('%s%s-%s.png' % (G.LANE, gun, v)).convert('RGB'); W = 1240; fit_ = lambda im, w: im.resize((w, int(im.height * w / im.width)), Image.LANCZOS); r = p('right'); t = fit_(r, 192)                                # noqa: E731
    small = Image.new('RGB', (660, t.height * 3 + 12), tuple(int(v * 255) for v in BG)); small.paste(t, (4, 6)); small.paste(t.resize((t.width * 2 + 60, int(t.height * (t.width * 2 + 60) / t.width)), Image.LANCZOS), (204, 6)); a, b = [fit_(r, W), fit_(p('left'), W)], [small, fit_(p('shooter').crop((500, 250, 1700, 1250)), 660), fit_(p('quarter-left'), 660)]
    out = Image.new('RGB', (W + 660, max(sum(i.height for i in a), sum(i.height for i in b))), (18, 18, 20))
    for x, col in ((0, a), (W, b)):
        y = 0
        for i in col: out.paste(i, (x, y)); y += i.height
    out.save(G.WORK + gun + '-board.png')


def close(gun, z, y, half=70.0, slots=None):
    """Arm's length: both sides round (z, y) at one 0.4 m look, from the last painted maps."""
    art = module(gun); w = G.WORK + gun; t, slots, _ = G.texels(gun, getattr(art, 'BASE', None), getattr(art, 'DENSITY', ()), getattr(art, 'TAG', ''), log=lambda *a: None); ch, sh = fresh(slots, w + '/albedo.png', w + '/surface.png'); ims = [C.Ortho(v, (0, y, z), half, (1250, 950)).render(ch, mode='pbr', shader=sh, background=BG, supersample=2) for v in ('right', 'left')]; rows([ims]).save(w + '-close.png')


def flat(gun, box=None):
    art = module(gun); lo, hi = _bounds(gun)

    class T: pass
    T.lo, T.hi = lo, hi; ims = []
    for n in ('right', 'left') + (('top',) if hasattr(art, 'top') else ()): cv = MP.poster(art, T, n, 12 if n == 'right' else 10 if n == 'left' else 13); ims.append([cv.preview(box if n != 'top' else None, 1.0)])
    if box is None: ims = [[i[0].resize((1900, int(i[0].height * 1900 / i[0].width)), Image.LANCZOS)] for i in ims]
    else: ims = [ims[0] + ims[1]]
    rows(ims).save(G.WORK + gun + '-art.png')


def _bounds(gun): _, slots = G.load(gun, getattr(module(gun), 'BASE', None)); P = np.vstack([(d['P'] + d['off'])[np.unique(d['T'])] for _, d in slots if len(d['T'])]) * 1000; return P.min(0), P.max(0)


def _backup(path):
    """One dated copy a day of a file that is hard to recreate, in the lane folder (never inside Assets)."""
    d = G.LANE + 'backup/'; os.makedirs(d, exist_ok=True); day = time.strftime('%Y%m%d'); name = os.path.basename(path)
    if not any(f.startswith(name + '.' + day) for f in os.listdir(d)): shutil.copy2(path, d + name + '.' + day + time.strftime('_%H%M') + os.path.splitext(name)[1])


def install(gun):
    """Writes the last painted maps as an installed skin and appends (or replaces) only its own index row. The files get the same
    formats, names and metas as common.install_skin; the mesh is the base skin's, with new UVs, tangents and metalness."""
    t0 = time.time(); art, t, slots, a, s = bake(gun, G.WORK + gun); dest = C.DEST; index_path = dest + 'index.json'; assert art.ID.isalnum() and art.ID == art.ID.lower() and art.ID not in C.GENERIC_IDS and len(art.LABEL) <= 12, art.ID
    base = '%s-%s' % (gun, art.ID); names = dict(file=base + '.skinbin', albedo=base + '-albedo.png', surface=base + '-surface.png', astc=base + '.r26t', proxy=base + '-proxy.r26t'); tmp = lambda n: G.WORK + gun + '/' + n                                                    # noqa: E731
    stats = export.write_skinbin(tmp(names['file']), {k: d for k, d in slots}); assert texpack.available()
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda q: Image.fromarray(q[0]).save(tmp(names[q[1]]), format='PNG', compress_level=9), ((a, 'albedo'), (s, 'surface')))); ap, sp = tmp(names['albedo']), tmp(names['surface']); recs = list(ex.map(lambda q: q[0](*q[1:]), ((texpack.astc_record, ap, 'albedo'), (texpack.astc_record, sp, 'surface'), (texpack.proxy_record, ap, 'albedo'), (texpack.proxy_record, sp, 'surface'))))
    open(tmp(names['astc']), 'wb').write(recs[0] + recs[1]); open(tmp(names['proxy']), 'wb').write(recs[2] + recs[3]); entry = dict(id=art.ID, label=art.LABEL, set='monsters', **names, crc=[texpack.crc32_file(ap), texpack.crc32_file(sp)])
    # the mesh the game will read: same slots, positions, normals and triangles as the base skin
    _, old = G.load(gun, getattr(art, 'BASE', None)); new = C.read_skinbin(tmp(names['file'])); assert {k for k, _ in old} == set(new)
    for k, d in old: assert np.array_equal(d['T'], new[k]['T']) and np.allclose(d['P'], new[k]['P'], atol=1e-7) and np.allclose(d['N'], new[k]['N'], atol=1e-6), k
    for n in names.values():
        shutil.copyfile(tmp(n), dest + n + '.tmp'); os.replace(dest + n + '.tmp', dest + n)
        if not os.path.exists(dest + n + '.meta'): open(dest + n + '.meta', 'w', newline='\n').write(C.META % C._guid(n))
    _backup(index_path)
    with open(C.INDEX_LOCK, 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); text = open(index_path).read(); index = json.loads(text); row = [r for r in index['profiles'] if r['id'] == gun][0]; ids = [x['id'] for x in row['skins']]
        skins = [entry if x['id'] == art.ID else x for x in row['skins']] + ([] if art.ID in ids else [entry]); assert skins[0]['id'] == ids[0] and skins[0] is not entry; new_row = dict(row, skins=skins); text2 = C._replace_row(text, gun, new_row)
        assert json.loads(text2)['profiles'] == [new_row if r['id'] == gun else r for r in index['profiles']]; open(index_path + '.tmp', 'w', newline='\n').write(text2); os.replace(index_path + '.tmp', index_path)
    size = sum(os.path.getsize(dest + n) for k, n in names.items() if k in ('file', 'astc', 'proxy')) / 1e6; photo(gun); print('%s/%s installed in %.0fs: %d triangles, %.1f MB on the Quest, skin %d of %d' % (gun, art.ID, time.time() - t0, stats['triangles'], size, len(skins), len(skins)))
    print(subprocess.run(['git', '-C', C.SPEED, 'diff', '--stat', '--', index_path], capture_output=True, text=True).stdout.strip().split('\n')[0])


def photo(gun):
    """Menu photo: appends (or renews) this skin's cell in UI/Resources/R243SkinPreviews/<gun>-sheet.png; the other cells stay pixel for pixel."""
    sys.path.insert(0, C.SPEED + '/tools/speed-branding'); import render_thumbnails as RT
    art = module(gun); load = RT.load_skin_gun; RT._skin_index = None; RT.load_skin_gun = lambda p, k=None: [q for q in load(p, k) if q.name not in getattr(art, 'PHOTO_HIDE', ())]; new = RT.render_skin_cell((gun, art.ID))[2]; RT.load_skin_gun = load; W, H = RT.SHEET_CELL
    sp, ip = RT.SKIN_DIR / (gun + '-sheet.png'), RT.SKIN_DIR / (gun + '.bytes'); cells = []
    if ip.exists():
        rowsb = ip.read_text().split('\n'); cols = int(rowsb[0]); im = Image.open(sp).convert('RGB'); cells = [(k, im.crop((i % cols * W, i // cols * H, i % cols * W + W, i // cols * H + H))) for i, k in enumerate(rowsb[1:]) if k]; _backup(str(sp))
    cells = [(k, new if k == art.ID else c) for k, c in cells] + ([] if art.ID in [k for k, _ in cells] else [(art.ID, new)]); cols = min(RT.SHEET_COLUMNS, len(cells)); sheet_ = Image.new('RGB', (cols * W, -(-len(cells) // cols) * H), tuple(int(c * 255) for c in RT.VOID))
    for i, (_, c) in enumerate(cells): sheet_.paste(c, (i % cols * W, i // cols * H))
    RT.write_if_changed(sp, RT.encode_png(sheet_)); RT.write_meta(sp, 'sheet'); RT.write_if_changed(ip, '\n'.join([str(cols)] + [k for k, _ in cells]).encode()); RT.write_meta(ip, 'text'); new.resize((W * 3, H * 3), Image.LANCZOS).save(G.WORK + gun + '-photo.png')


def fit(names):
    """Paints a plain ruler (40 mm squares, a 30 mm disc in each, slanted ink lines) on guns with the real painter and pictures both sides and the
    shooter's eye: shows where a drawing stretches, turns a corner or meets the other side. -> work/fit/<gun>.jpg"""
    from types import SimpleNamespace as NS
    from .monster_kit import ellipse
    os.makedirs(G.WORK + 'fit', exist_ok=True)

    def ruler(cv, a, b):
        for i, z in enumerate(np.arange(-800, 1000, 40.0)):
            for j, y in enumerate(np.arange(-480, 400, 40.0)):
                if z + 40 < cv.u0 or z > cv.u0 + cv.w or y + 40 < cv.v0 or y > cv.v0 + cv.h: continue
                cv.put(cv.rect(z, z + 40, y, y + 40), a if (i + j) % 2 else b); cv.shape(ellipse((z + 20, y + 20), 15), '#fff0d2', 1.4, tone='#c9702a', R=9, smooth=False); cv.brush([(z + 4, y + 4), (z + 36, y + 8)], 1.2, taper=(0, .8))
    for g in names:
        t0 = time.time(); t, slots, _ = G.texels(g); art = NS(ID='fit', LABEL='FIT', PPM=4, INK='#0b0810', GROUND='#2b0f3f', QUIET=[], WEAR=[], right=lambda cv: ruler(cv, '#e8452a', '#f0a020'), left=lambda cv: ruler(cv, '#2a6ae8', '#20c0a0')); a, s, slots = MP.paint(art, t, slots); ch, sh = fresh(slots, a, s); H = int(min(520, 900 * _aspect(ch) * 1.08 + 20)); im = rows([[side(ch, sh, 'right', (900, H)), side(ch, sh, 'left', (900, H)), shooter(ch, sh, (int(H * 1.35), H), g)]])
        C.caption(im, g, 16).convert('RGB').save(G.WORK + 'fit/%s.jpg' % g, quality=88); print('fit %-9s %.1fs' % (g, time.time() - t0), flush=True)


def sheet(names):
    """Every installed monster, read back from the game's own files: right side and the shooter's eye."""
    tiles = []
    for g in names or G.guns():
        ids = {x['id'] for x in G.index_row(g)['skins']}
        try: art = module(g)
        except ModuleNotFoundError: continue
        if art.ID not in ids: continue
        ch, sh = dressed(g, art.ID); r = C.caption(side(ch, sh, 'right', (900, 420)), '%s  %s' % (g, art.LABEL), 18); tiles.append([r, side(ch, sh, 'left', (900, 420)), shooter(ch, sh, (560, 420), g)])
    out = G.LANE + os.environ.get('SHEET', 'monsters-sheet.png')                  # SHEET=sheet-A.png for one part's own sheet
    if tiles: rows(tiles).save(out); print(len(tiles), 'guns ->', out)


SLOT = [(.85, .3, .3), (.3, .75, .4), (.35, .5, .95), (.95, .8, .3), (.8, .4, .9), (.3, .85, .85), (.95, .55, .25), (.6, .6, .6), (.7, .9, .4), (.5, .35, .25)]


def template(gun):
    """Right, top and left view with a 20 mm grid, then the slots by color."""
    from fine import view
    ch, sh = dressed(gun, G.index_row(gun)['skins'][0]['id']); sh.ambient = 2.2; lo, hi = L.bounds(ch); mid = (lo + hi) / 2; half = (hi[2] - lo[2]) / 2 * 1.03; k = 1900 / (2 * half); ims = []
    for v, ext in (('right', hi[1] - lo[1]), ('top', hi[0] - lo[0]), ('left', hi[1] - lo[1])): cam = C.Ortho(v, tuple(mid), half, (1900, int(ext * k * 1.1) + 20)); ims.append([C.overlay_datums(cam.render(ch, mode='pbr', shader=sh, background=(.5, .5, .5)), cam, [], grid=20)])
    cam = C.Ortho('right', tuple(mid), half, (1900, ims[0][0].height)); cols = {}
    for i, c in enumerate(ch): c.material = c.name; cols[c.name] = SLOT[i % len(SLOT)]
    im = cam.render(ch, colors=cols, background=(.12, .12, .14)); from PIL import ImageDraw
    for i, c in enumerate(ch): ImageDraw.Draw(im).text((12, 10 + 18 * i), c.name, fill=tuple(int(255 * q) for q in cols[c.name]), font=C.font(16))
    rows(ims + [[im]]).save(G.WORK + 'template-%s.png' % gun); print(G.WORK + 'template-%s.png' % gun, 'x', lo[0].round(), hi[0].round(), 'y', lo[1].round(), hi[1].round(), 'z', lo[2].round(), hi[2].round())


def main(argv):
    cmd, a = argv[0], argv[1:]; t = time.time()
    if cmd == 'look': [look(g) for g in a]
    elif cmd == 'art': flat(a[0], [float(v) for v in a[1:5]] if len(a) >= 5 else None)
    elif cmd == 'close': close(a[0], *[float(v) for v in a[1:4]])
    elif cmd == 'install': [install(g) for g in a]
    elif cmd == 'board': [board(g) for g in a]
    elif cmd == 'photo': [photo(g) for g in a]
    elif cmd == 'sheet': sheet(a)
    elif cmd == 'fit': fit(a or G.guns())
    elif cmd == 'template': [template(g) for g in a]
    print('%s %s %.1fs' % (cmd, ' '.join(a), time.time() - t))


if __name__ == '__main__': main(sys.argv[1:])
