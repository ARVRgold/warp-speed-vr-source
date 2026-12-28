"""Last step of build.py: Unity .meta files with stable guids, index.json, and the checks. Can be run alone: python assets.py"""
import glob, hashlib, json, os, re, subprocess, sys
from PIL import Image
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../..')
KEEP = {'riffs': (512, 768), 'duets': (512, 768), 'tracks': (768, 512), 'modes': (768, 512), 'gigs': (768, 512), 'toys': (768, 512), 'records': (512, 512), 'patches': (384, 384), 'icons': (256, 256), 'jacket': (1536, 1536), 'peek': (512, 704), 'backs': (512, 512)}
ALPHA = {'patches', 'icons', 'jacket', 'peek'}; BUDGET = 60 * 1000 * 1000
def own(dest):
    """Only what this lane writes. Other lanes may keep their own folders (gliders, ...) beside these: never touch those."""
    out = [dest + '/index.json', dest + '/index.json.meta'] + [dest + '/' + g + e for g in KEEP for e in ('', '.meta')] + [p for g in KEEP for p in glob.glob('%s/%s/**/*' % (dest, g), recursive=True)]
    return [p for p in out if os.path.exists(p)]
guid = lambda rel: hashlib.md5(('warp030:' + rel).encode()).hexdigest()

def texture_meta(rel, w, h, alpha):
    top = next(v for v in (32, 64, 128, 256, 512, 1024, 2048, 4096) if v >= max(w, h))
    platform = lambda name, fmt, comp, over: '  - serializedVersion: 4\n    buildTarget: %s\n    maxTextureSize: %d\n    textureFormat: %d\n    textureCompression: %d\n    compressionQuality: 100\n%s' % (name, top, fmt, comp, over)
    return ('fileFormatVersion: 2\nguid: %s\nTextureImporter:\n  externalObjects: {}\n  serializedVersion: 13\n  mipmaps:\n    enableMipMap: 1\n    sRGBTexture: 1\n  isReadable: 0\n  maxTextureSize: %d\n'
            '  textureSettings:\n    serializedVersion: 2\n    filterMode: 2\n    aniso: 4\n    wrapU: 1\n    wrapV: 1\n    wrapW: 1\n  nPOTScale: 0\n  alphaUsage: 1\n  alphaIsTransparency: %d\n  textureType: 0\n  textureShape: 1\n  platformSettings:\n'
            % (guid(rel), top, alpha)) + platform('DefaultTexturePlatform', -1, 0, '') + platform('Android', 50, 2, '    overridden: 1\n')

def plain_meta(rel, folder):
    return 'fileFormatVersion: 2\nguid: %s\n%s  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n' % (guid(rel), 'folderAsset: yes\nDefaultImporter:\n' if folder else 'TextScriptImporter:\n')

def put(path, text):
    if not os.path.exists(path) or open(path).read() != text:
        with open(path, 'w') as fh: fh.write(text)

def index(dest, jobs):
    from build import RIFFS, DUETS
    import icons
    kinds = {n: k for k, t in (('pedal', icons.PEDAL), ('rule', icons.RULES), ('job', icons.WORK), ('band', icons.BAND), ('extra', icons.EXTRA)) for n in t}
    rows = []
    for g, n in jobs:
        w, h = Image.open('%s/%s/%s.png' % (dest, g, n)).size; r = dict(id=n, group=g, resource='Warp030/%s/%s' % (g, n), width=w, height=h)
        if g == 'riffs': r['family'] = RIFFS[n][1]
        if g == 'duets': r['family'] = 'duet'; r['ink'] = DUETS[n]
        if g == 'icons': r['kind'] = kinds[n]
        if g == 'patches' and n.startswith('top_of_the_bill_'): r['plate'] = n.rsplit('_', 1)[1]; r['of'] = 'top_of_the_bill'
        if g == 'jacket': r['places'] = 'Warp030/jacket/jacket.json'.replace('.json', '')
        rows.append(r)
    note = 'resource is the Resources.Load path (no extension). Riff and duet posters are pictures only: band is the color strip for the title, body is the quiet paper for the rule text; both are [x, y, width, height] in pixels from the top left. jacket: load the Texture2D and the TextAsset by type, they share one name.'
    inks = dict(gas='F2EA00', road='9DF01A', noise='FF2F24', nerve='9A5CFF', gold='FFC21F')
    return dict(note=note, poster=dict(width=512, height=768, band=[24, 560, 464, 84], body=[28, 656, 456, 96]), inks=inks, count=len(rows), pictures=rows)

def check(dest, jobs):
    bad = []; want = {'%s/%s.png' % j for j in jobs}; have = {os.path.relpath(p, dest) for p in own(dest) if os.path.isfile(p) and not p.endswith('.meta')}
    if len(jobs) != len(set(jobs)): bad.append('an id is listed twice')
    for p in sorted(want - have): bad.append('missing ' + p)
    for p in sorted(have - want - {'index.json', 'jacket/jacket.json'}): print('  not from this tool, left alone: ' + p)
    total = 0
    for p in sorted(want & have):
        g, n = os.path.dirname(p), os.path.basename(p)[:-4]; im = Image.open(dest + '/' + p); im.load(); size = (128, 128) if n.startswith('star_') and g == 'icons' else KEEP[g]; total += os.path.getsize(dest + '/' + p); q = np.asarray(im.convert('RGBA'))
        if im.size != size: bad.append('%s is %s, not %s' % (p, im.size, size))
        clear = (q[..., 3] < 8).mean(); edge = max(q[0, :, 3].max(), q[-1, :, 3].max(), q[:, 0, 3].max(), q[:, -1, 3].max())
        if g in ALPHA and n != 'padlock' and clear < .05: bad.append('%s has no clear background' % p)
        if g in ('patches', 'icons') and edge > 8: bad.append('%s touches its frame (alpha %d)' % (p, edge))
        if g not in ALPHA and q[..., 3].min() < 255: bad.append('%s is not opaque' % p)
        if q[..., :3][q[..., 3] > 128].std() < 12: bad.append('%s is nearly flat' % p)
    if total > BUDGET: bad.append('%.1f MB is over the budget' % (total / 1e6))
    mine = {}
    for p in [dest] + own(dest):
        if p.endswith('.meta'):
            if not os.path.exists(p[:-5]): bad.append('orphan ' + p)
            continue
        if not os.path.exists(p + '.meta'): bad.append('no meta for ' + p); continue
        q = re.search(r'^guid: ([0-9a-f]{32})$', open(p + '.meta').read(), re.M)
        if not q or q[1] in mine: bad.append('bad or repeated guid: ' + p)
        else: mine[q[1]] = p
    seen = subprocess.run(['grep', '-rhoE', '--include=*.meta', '^guid: [0-9a-f]{32}', ROOT + '/Assets'], capture_output=True, text=True).stdout.split('\n'); count = {}
    for s in seen: count[s[6:]] = count.get(s[6:], 0) + 1
    for g in mine:
        if count.get(g) != 1: bad.append('guid used %s times in the project: %s' % (count.get(g), mine[g]))
    pl = json.load(open(dest + '/jacket/jacket.json'))['places']; ids = {n for g, n in jobs if g == 'patches' and not n.startswith('top_of_the_bill_')}
    if {p['id'] for p in pl} != ids or len(pl) != 24: bad.append('jacket places do not match the 24 patches')
    json.load(open(dest + '/index.json'))
    print('%d pictures, %.1f MB, %d metas, %d guids checked: %s' % (len(want & have), total / 1e6, len(mine), len(seen), 'OK' if not bad else '%d problems' % len(bad)))
    for b in bad: print('  ' + b)
    return not bad

def finish(dest, jobs):
    assert dest.startswith(ROOT + '/Assets/')
    missing = [j for j in jobs if not os.path.exists('%s/%s/%s.png' % ((dest,) + tuple(j)))]
    if missing: print('not built yet, so no index: ' + ', '.join(n for _, n in missing)); return False
    # 0.4.0: rows and files of other lanes (pit, backs/pit) are none of this tool's business: their rows stay, their .meta files are not touched.
    book, mine = index(dest, jobs), set(map(tuple, jobs)); old = json.load(open(dest + '/index.json')) if os.path.exists(dest + '/index.json') else {'pictures': []}
    book['pictures'] += [r for r in old['pictures'] if (r['group'], r['id']) not in mine and os.path.exists('%s/%s/%s.png' % (dest, r['group'], r['id']))]; book['count'] = len(book['pictures'])
    with open(dest + '/index.json', 'w') as fh: json.dump(book, fh, indent=1); fh.write('\n')
    base = 'Warp030'; put(dest + '.meta', plain_meta(base, True))
    for p in own(dest):
        rel = base + '/' + os.path.relpath(p, dest)
        if p.endswith('.meta'): continue
        if os.path.isdir(p): put(p + '.meta', plain_meta(rel, True))
        elif p.endswith('.png') and (os.path.basename(os.path.dirname(p)), os.path.basename(p)[:-4]) not in mine: continue
        elif p.endswith('.png'): im = Image.open(p); put(p + '.meta', texture_meta(rel, *im.size, int('A' in im.getbands() or 'transparency' in im.info)))
        elif p.endswith('.json'): put(p + '.meta', plain_meta(rel, False))
    return check(dest, jobs)

if __name__ == '__main__':
    sys.dont_write_bytecode = True; sys.path.insert(0, HERE); import build
    sys.exit(0 if finish(build.DEST, list(build.jobs())) else 1)
