"""DT-11 HEMLOCK driver: flat engraving previews, look bakes, install (textures only, the gun's skinbin is shared),
evidence from the installed files.

  PY=/home/you/miniconda3/envs/gunskins/bin/python; cd ~/ashfall/speed/tools/speed-weapons
  $PY -m speedfine.dt11_hemlock canvas OUT_DIR           # the engraving canvases as flat images (seconds)
  $PY -m speedfine.dt11_hemlock look SIZE SS OUT_DIR      # bake work/bake-SIZE-ssSS and render the look views
  $PY -m speedfine.dt11_hemlock final                     # 2048 ss2 bake, back up index.json, install HEMLOCK second
  $PY -m speedfine.dt11_hemlock evidence                  # renders from the installed files, compare with Heirloom
Run every command under systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0.
"""
import fcntl, json, os, shutil, sys, time
import numpy as np
from PIL import Image
from . import common as C
from fine import dt11_model as M, atlas, bake, texpack, view
from . import dt11_hemlock_paint as PT

GUN, SKIN_ID, LABEL = 'dt11', 'hemlock', 'HEMLOCK'
CAMP = '/home/you/ashfall/campaign/speed/weapons/dt11'
WORK, EVID, BACKUP = CAMP + '/work', CAMP + '/evidence', CAMP + '/backup'
BG = (.30, .32, .36)
SCALE = 1.6
FULL = ((0, -15, 224), 450)                       # ortho target, half width (mm)
EYE_34, TGT_34 = (420, 190, 470), (0, 0, 120)
EYE_34L = (-420, 190, 470)


def charts():
    ch = M.build(); atlas.pack(ch, 2048)
    for c in ch: c.metallic = PT.metallic(c)
    return ch


# ------------------------------------------------------------------ flat canvas previews
def show_canvas(cv, path, scale=2):
    rel, cut, ame, gnd = cv.layers(); sky = cv.sky
    col = np.ones(rel.shape + (3,), np.float32) * .55
    col = col * (1 - .5 * gnd[..., None]) + gnd[..., None] * 0
    col = np.where(sky[..., None] * gnd[..., None] > .5, np.array([.05, .22, .12]), col)
    col = col + rel[..., None] * .4; col = col * (1 - .9 * cut[..., None]); col = col * (1 - ame[..., None]) + ame[..., None] * np.array([.5, .15, .7])
    img = Image.fromarray((np.clip(col, 0, 1)[::-1] * 255).astype(np.uint8)); img = img.resize((img.width // scale, img.height // scale), Image.LANCZOS); img.save(path); print(path)


def canvases(out):
    os.makedirs(out, exist_ok=True); ch = M.build(); byname = {c.name: c for c in ch}
    t0 = time.time(); cv = PT.receiver(byname['receiver']); print('receiver canvas %.0fs' % (time.time() - t0))
    show_canvas(cv, os.path.join(out, 'canvas-receiver.png'))
    show_canvas(PT.bar(), os.path.join(out, 'canvas-bar.png'), 1); show_canvas(PT.monobloc(), os.path.join(out, 'canvas-monobloc.png'), 1)
    show_canvas(PT.tang(byname['tang']), os.path.join(out, 'canvas-tang.png'), 1)
    g = byname['guard']; show_canvas(PT.guard_canvas(g.size[0] * 1000), os.path.join(out, 'canvas-guard.png'), 1)
    cv = PT.cartouche(); cv.cut = np.maximum(cv.cut, 0); show_canvas(cv, os.path.join(out, 'canvas-cartouche.png'), 1)


# ------------------------------------------------------------------ bake and views
def do_bake(size, ss, log=print):
    ch = charts(); d = os.path.join(WORK, 'bake-%d-ss%d' % (size, ss)); os.makedirs(d, exist_ok=True); t0 = time.time()
    res = bake.bake(ch, PT.paint, size=size, ss=ss, cache_dir=os.path.join(WORK, 'cache'), ao_groups=PT.AO_GROUPS, log=log)
    bake.save(res, os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png')); log('bake %s %.0fs' % (d, time.time() - t0))
    return ch, d


def cam(az, el, dist, tgt):
    az, el = np.radians(az), np.radians(el); t = np.array(tgt, float)
    return t + dist * np.array([np.sin(az) * np.cos(el), np.sin(el), -np.cos(az) * np.cos(el)]), t


def shot(ch, sh, eye_mm=None, tgt_mm=None, ortho=None, size=(1600, 1000), fov=30, hinge=0.0, hide=()):
    kw = dict(mode='pbr', shader=sh, background=BG, supersample=2, hinge=hinge, hide=hide)
    if ortho is not None:
        o = C.Ortho(ortho[0], ortho[1], ortho[2], size); eye, tgt = o.eye_target()
        return view.render(ch, eye, tgt, size=size, ortho_half=o.half * .001, up=tuple(o.up), **kw)
    return view.render(ch, tuple(np.asarray(eye_mm) * .001), tuple(np.asarray(tgt_mm) * .001), size=size, fov=fov, **kw)


SPENT = ('shell0spent', 'shell1spent'); LIVE = ('shell0live', 'shell1live')

VIEWS = {  # name: (kind, args, caption)
    '34': ('p', (EYE_34, TGT_34, 34), 'three-quarter front right'),
    'right': ('o', ('right',) + FULL, 'right side'),
    'left': ('o', ('left',) + FULL, 'left side'),
    'action-right': ('o', ('right', (0, 14, 72), 50), 'action, right side plate'),
    'action-left': ('o', ('left', (0, 14, 72), 50), 'action, left side plate'),
    'action-under': ('o', ('bottom', (0, 0, 60), 55), 'trigger plate and guard from below'),
    'top': ('o', ('top', (0, 0, 220), 440), 'top: rib vine, lever, tang'),
    'stock': ('o', ('right', (0, -25, -110), 100), 'stock, right side'),
    'forend': ('o', ('right', (0, 15, 250), 140), 'fore-end, iron and monobloc'),
}


def look_views(ch, sh, out, tag, names=None):
    os.makedirs(out, exist_ok=True); imgs = []
    for nm in names or VIEWS:
        kind, a, capt = VIEWS[nm]; size = (1600, 1040)
        img = shot(ch, sh, a[0], a[1], fov=a[2], size=size, hide=SPENT) if kind == 'p' else shot(ch, sh, ortho=a, size=size, hide=SPENT)
        C.caption(img, 'HEMLOCK %s' % capt); p = os.path.join(out, '%s-%s.png' % (tag, nm)); img.save(p); imgs.append(img); print(p)
    return imgs


def reload_sheet(ch, sh, path, title):
    tiles = []
    for ang, hide, capt in ((0.0, SPENT, 'closed, loaded'), (.36, SPENT, 'opening'), (.72, SPENT, 'open, live shells'), (.72, LIVE, 'open, fired shells'),
                            (.72, LIVE + SPENT, 'open, empty chambers')):
        e, t = cam(55, 24, .62, (0, .02, .11)); img = view.render(ch, tuple(e), tuple(t), size=(1100, 760), fov=30, hinge=ang, hide=hide, mode='pbr', shader=sh, background=BG)
        C.caption(img, '%s (hinge %.2f rad)' % (capt, ang)); tiles.append(img)
    e, t = cam(150, 38, .30, (0, .035, .105)); img = view.render(ch, tuple(e), tuple(t), size=(1100, 760), fov=30, hinge=.72, hide=SPENT, mode='pbr', shader=sh, background=BG)
    C.caption(img, 'breech, open'); tiles.append(img)
    C.grid_sheet(tiles, 3, title=title).save(path); print(path)


def distance_sheet(ch, sh, path, title):
    W, Hh = 2000, 1300; length_model = 848.0; length = length_model * SCALE; gun_px = length_model / (2 * FULL[1]) * W; tiles = []
    views = [('right', shot(ch, sh, ortho=('right',) + FULL, size=(W, Hh), hide=SPENT)), ('left', shot(ch, sh, ortho=('left',) + FULL, size=(W, Hh), hide=SPENT)),
             ('three-quarter', shot(ch, sh, EYE_34, TGT_34, fov=34, size=(W, Hh), hide=SPENT))]
    for name, big in views:
        for metres in (1.5, 3, 6):
            px = 2 * np.degrees(np.arctan(length / 1000 / 2 / metres)) * 25.0; k = px / gun_px
            small = big.resize((max(1, round(W * k)), max(1, round(Hh * k))), Image.LANCZOS)
            up = max(1, int(620 / small.width)); img = small.resize((small.width * up, small.height * up), Image.NEAREST)
            canvas = Image.new('RGB', (660, 440), tuple(int(c * 255) for c in BG)); canvas.paste(img, ((660 - img.width) // 2, (440 - img.height) // 2))
            C.caption(canvas, '%s at %.1f m (gun %d px, shown %dx)' % (name, metres, round(px), up), 15); tiles.append(canvas)
    C.grid_sheet(tiles, 3, title=title).save(path); print(path)


def look(size, ss, out):
    ch, d = do_bake(size, ss); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    look_views(ch, sh, out, 'look'); reload_sheet(ch, sh, os.path.join(out, 'look-reload.png'), 'HEMLOCK reload states (look bake)')
    distance_sheet(ch, sh, os.path.join(out, 'look-distance.png'), 'HEMLOCK at game distance (look bake)')


# ------------------------------------------------------------------ install (textures only)
def install(bake_dir, log=print):
    """Writes dt11-hemlock-albedo.png, -surface.png, .r26t, -proxy.r26t (+ .meta with a fresh GUID each) and puts the
    HEMLOCK entry SECOND in the dt11 row (no `file`: the gun's dt11.skinbin is shared). Every other byte of index.json
    is kept; Heirloom's entry and files are not touched."""
    dest = C.DEST; index_path = os.path.join(dest, 'index.json')
    base = '%s-%s' % (GUN, SKIN_ID); names = dict(albedo=base + '-albedo.png', surface=base + '-surface.png', astc=base + '.r26t', proxy=base + '-proxy.r26t')
    tmp = lambda n: os.path.join(dest, n + '.tmp')  # noqa: E731
    for key, src in (('albedo', 'albedo.png'), ('surface', 'surface.png')):
        Image.open(os.path.join(bake_dir, src)).save(tmp(names[key]), format='PNG', optimize=True)
    assert texpack.available(), texpack.ASTCENC
    a_png, s_png = tmp(names['albedo']), tmp(names['surface'])
    open(tmp(names['astc']), 'wb').write(texpack.astc_record(a_png, 'albedo') + texpack.astc_record(s_png, 'surface'))
    open(tmp(names['proxy']), 'wb').write(texpack.proxy_record(a_png, 'albedo') + texpack.proxy_record(s_png, 'surface'))
    entry = dict(id=SKIN_ID, label=LABEL, albedo=names['albedo'], surface=names['surface'], astc=names['astc'], proxy=names['proxy'],
                 crc=[texpack.crc32_file(a_png), texpack.crc32_file(s_png)])
    for n in names.values():
        os.replace(tmp(n), os.path.join(dest, n)); meta = os.path.join(dest, n + '.meta')
        if not os.path.exists(meta):
            import uuid
            open(meta, 'w', newline='\n').write(C.META % uuid.uuid4().hex)
    with open(C.INDEX_LOCK, 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        text = open(index_path).read(); index = json.loads(text)
        os.makedirs(BACKUP, exist_ok=True); bak = os.path.join(BACKUP, 'index.json.%s.bak' % time.strftime('%Y%m%d_%H%M')); open(bak, 'w', newline='\n').write(text)
        row = [r for r in index['profiles'] if r['id'] == GUN][0]; skins = [s for s in row['skins'] if s['id'] != SKIN_ID]
        assert skins and skins[0]['id'] == 'heirloom', 'Heirloom must stay first'
        new_row = dict(row); new_row['skins'] = [skins[0], entry] + skins[1:]
        text2 = C._replace_row(text, GUN, new_row); parsed = json.loads(text2)
        assert parsed['profiles'] == [new_row if r['id'] == GUN else r for r in index['profiles']], 'index edit changed another row'
        assert {k: v for k, v in parsed.items() if k != 'profiles'} == {k: v for k, v in index.items() if k != 'profiles'}
        t = index_path + '.tmp'; open(t, 'w', newline='\n').write(text2); os.replace(t, index_path)
    log(json.dumps(dict(entry=entry, backup=bak, bytes={n: os.path.getsize(os.path.join(dest, n)) for n in names.values()})))
    return entry


def final(log=print):
    ch, d = do_bake(2048, 2, log); return install(d, log)


# ------------------------------------------------------------------ evidence from the installed files
def installed_shader(skin):
    index = json.load(open(os.path.join(C.DEST, 'index.json'))); row = [r for r in index['profiles'] if r['id'] == GUN][0]
    e = [s for s in row['skins'] if s['id'] == skin][0]
    return C.pbr_shader(os.path.join(C.DEST, e['albedo']), os.path.join(C.DEST, e['surface'])), e, row


def evidence(log=print):
    os.makedirs(EVID, exist_ok=True); ch = charts()
    sh, entry, row = installed_shader(SKIN_ID); hsh, _, _ = installed_shader('heirloom')
    # The installed mesh is the gun's own skinbin; the charts used here reproduce its UVs (checked in verify()).
    imgs = look_views(ch, sh, EVID, 'hemlock')
    reload_sheet(ch, sh, os.path.join(EVID, 'hemlock-reload-states.png'), 'DT-11 HEMLOCK reload states (installed textures)')
    distance_sheet(ch, sh, os.path.join(EVID, 'hemlock-distance.png'), 'DT-11 HEMLOCK at game distance (installed textures, Quest 3 pixels)')
    tiles = []
    for name, s in (('HEMLOCK', sh), ('HEIRLOOM (default)', hsh)):
        for nm in ('right', '34', 'action-right', 'action-left', 'stock'):
            kind, a, capt = VIEWS[nm]
            img = shot(ch, s, a[0], a[1], fov=a[2], size=(1200, 780), hide=SPENT) if kind == 'p' else shot(ch, s, ortho=a, size=(1200, 780), hide=SPENT)
            C.caption(img, '%s: %s' % (name, capt)); tiles.append(img)
    order = [tiles[i] for pair in zip(range(5), range(5, 10)) for i in pair]
    C.grid_sheet(order, 2, title='HEMLOCK (left) and HEIRLOOM (right): same model, lights and scale').save(os.path.join(EVID, 'compare-hemlock-heirloom.png'))
    log(os.path.join(EVID, 'compare-hemlock-heirloom.png'))


def verify(log=print):
    """Reads the installed files back: index order, CRCs, ASTC round trip, Heirloom bytes, UVs of the shared skinbin."""
    import zlib, hashlib
    sh, e, row = installed_shader(SKIN_ID); out = {}
    out['order'] = [s['id'] for s in row['skins']]; out['file_field'] = e.get('file'); out['row_file'] = row['file']
    for k, n in (('albedo', e['albedo']), ('surface', e['surface'])):
        im = Image.open(os.path.join(C.DEST, n)); out[k] = dict(size=im.size, mode=im.mode, crc=zlib.crc32(open(os.path.join(C.DEST, n), 'rb').read()) & 0xffffffff)
    out['crc_match'] = [out['albedo']['crc'], out['surface']['crc']] == e['crc']
    out['sha256'] = {n: hashlib.sha256(open(os.path.join(C.DEST, n), 'rb').read()).hexdigest()[:16] for n in (e['albedo'], e['surface'], e['astc'], e['proxy'], 'dt11.skinbin', 'dt11-heirloom-albedo.png', 'dt11-heirloom-surface.png', 'dt11-heirloom.r26t', 'dt11-heirloom-proxy.r26t')}
    out['metas'] = {n: open(os.path.join(C.DEST, n + '.meta')).read().split('guid: ')[1].split()[0] for n in (e['albedo'], e['surface'], e['astc'], e['proxy'])}
    inst = C.read_skinbin(os.path.join(C.DEST, row['file'])); ch = charts(); sm = C.export.slots(ch, M.EMPTY_SLOTS, M.ART_OFFSET)
    out['uv_max_diff'] = max(float(np.abs(inst[k]['UV'] - sm[k]['UV']).max()) for k in inst if len(inst[k]['UV']))
    log(json.dumps(out, indent=1, default=str)); return out


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'canvas': canvases(sys.argv[2])
    elif cmd == 'look': look(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif cmd == 'final': final()
    elif cmd == 'install': install(sys.argv[2])
    elif cmd == 'evidence': evidence()
    elif cmd == 'verify': verify()
    else: raise SystemExit(__doc__)
