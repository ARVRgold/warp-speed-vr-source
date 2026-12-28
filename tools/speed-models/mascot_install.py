"""Puts staged mascots in the place of the 0.1 kits: files, metas, the surface response table, the old per-part finish rules and the menu thumbnails."""
import hashlib, json, os, shutil, time
import build_punk_characters as PB
import build_v030_bosses as BB
from mascot_palettes import PALETTES
FINISHES = os.path.join(os.path.dirname(BB.RESPONSES), 'R23AppearanceFinishes.json')
KEEP = '/home/you/ashfall/campaign/speed/v030/characters/work/tables'

def _table(path, change, indent):
    raw = open(path, 'rb').read(); nl = '\r\n' if b'\r\n' in raw else '\n'; d = json.loads(raw); os.makedirs(KEEP, exist_ok=True); shutil.copyfile(path, os.path.join(KEEP, os.path.basename(path)[:-5] + time.strftime('.%Y%m%d_%H%M') + '.json'))
    end = nl if raw.endswith(b'\n') else ''; dump = lambda q: (json.dumps(q, indent=indent).replace('\n', nl) + end).encode(); same = dump(d) == raw; n = len(d['entries']); d['entries'] = change(d['entries']); open(path, 'wb').write(dump(d)); print(f'{os.path.basename(path)}: {n} -> {len(d["entries"])} rows', '' if same else '(reformatted)')

def install(kits, stage, manifest, thumbs=None):
    for k in kits:
        new = {f for f in os.listdir(stage) if f.split('.')[0].split('-')[0] == k}; assert len(new) == 11, (k, sorted(new))
        old = {f for f in os.listdir(PB.APPEAR) if f.split('.')[0].split('-')[0] == k and not f.endswith('.meta')}
        for f in sorted(old - new): os.remove(os.path.join(PB.APPEAR, f)); os.remove(os.path.join(PB.APPEAR, f + '.meta')); print('no longer used:', f)
        for f in sorted(new): shutil.copyfile(os.path.join(stage, f), os.path.join(PB.APPEAR, f)); PB.write_meta(os.path.join(PB.APPEAR, f))
    def responses(rows):
        for r in rows:
            if r['styleId'] in kits: mi = r['materialIndex']; r.update(rawMapFactors=False, publishedNonmetal=False, roughnessFloor=(.8, .84)[mi], dielectricScale=(.42, .35)[mi], expected=dict(manifest(r['styleId'])['materials'][mi], specularFactor=1))
        assert sum(r['styleId'] in kits for r in rows) == 2 * len(kits); return rows
    _table(BB.RESPONSES, responses, 2); _table(FINISHES, lambda rows: [r for r in rows if r['binding']['styleId'] not in kits], 1)
    if thumbs:
        for k in kits: f = f'{PALETTES[k]["index"]:03d}.png'; shutil.copyfile(os.path.join(thumbs, f), os.path.join(BB.THUMBS, f)); assert os.path.exists(os.path.join(BB.THUMBS, f + '.meta'))
    print('installed', len(kits), 'mascots')
