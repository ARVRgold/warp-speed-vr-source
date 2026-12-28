"""Re-render the inventory/wheel icons that predate the render_thumbnails.py shade() fix (0b3da0c, 2026-12-13) and still show
sheared textures: shield (shield grenade), wand, mg338. Icons only (none of them has a skin sheet), rendered with the project's
own render_thumbnails.py functions and specs, touching no other file. Banana, soda and shaker are skipped: the assets agent
replaced them (campaign/speed/v020/assets/LOG.md, tools/speed-items/icons.py).
Writes before/after PNGs and a side-by-side compare per icon to campaign/speed/v020/ui/phase2/icons/.
    python3 oldicons_thumbs.py            # render + evidence only
    python3 oldicons_thumbs.py --write    # also install R242Inventory/<key>.bytes (+ .meta if missing)
"""
import io
import sys
from pathlib import Path
sys.path.insert(0, '/home/you/ashfall/speed/tools/speed-branding')
import render_thumbnails as RT  # noqa: E402
from PIL import Image  # noqa: E402

KEYS = ['shield', 'wand', 'mg338']
EVID = Path('/home/you/ashfall/campaign/speed/v020/ui/phase2/icons')
EVID.mkdir(parents=True, exist_ok=True)
specs = {s.key: s for s in RT.icon_specs() if s.key in KEYS}
for key in KEYS:
    if key not in specs:
        print('no spec (model missing?)', key); continue
    inv = RT.INV_DIR / f'{key}.bytes'
    before = Image.open(io.BytesIO(inv.read_bytes())).convert('RGBA') if inv.is_file() else None
    _, icon = RT.render_icon(specs[key])
    icon.save(EVID / f'{key}-after.png')
    if before is not None:
        before.save(EVID / f'{key}-before.png')
        w, h = before.width + icon.width + 12, max(before.height, icon.height)
        cmp = Image.new('RGBA', (w, h), (40, 40, 44, 255))
        cmp.alpha_composite(before, (0, 0)); cmp.alpha_composite(icon.convert('RGBA'), (before.width + 12, 0))
        cmp.save(EVID / f'{key}-compare.png')
    if '--write' in sys.argv:
        RT.write_if_changed(inv, RT.encode_png(icon)); RT.write_meta(inv, 'text')
        print('wrote', inv)
    print(key, 'before', None if before is None else before.size, 'after', icon.size)
