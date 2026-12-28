"""NIGHTJAR thumbnails only: inventory/wheel icon (HandsWeapons/Resources/R242Inventory/xbow.bytes) and the Weapons-menu
skin sheet (UI/Resources/R243SkinPreviews/xbow.{bytes,-sheet.png}), rendered with the project's own render_thumbnails.py
functions, touching no other gun's files. Also writes evidence/nightjar-icon.png and the sheet copy.

The crossbow carries two strings (StringRest xbow#5, StringDrawn xbow#6; the game shows one at a time), so the pictures
drop the rest string and show the crossbow cocked and loaded."""
import dataclasses
import sys
from pathlib import Path
sys.path.insert(0, '/home/you/ashfall/speed/tools/speed-branding')
import render_thumbnails as RT  # noqa: E402
from PIL import Image  # noqa: E402

EVID = Path('/home/you/ashfall/campaign/speed/weapons/xbow/evidence')
_load = RT.load_skin_gun


def _cocked(profile, skin_id=None):
    parts = _load(profile, skin_id)
    return [p for p in parts if p.name != 'xbow#5'] if profile == 'xbow' else parts


RT.load_skin_gun = _cocked
spec = [s for s in RT.icon_specs() if s.key == "xbow"][0]
spec = dataclasses.replace(spec, pitch=16.0, yaw=18.0)
key, icon = RT.render_icon(spec)
ids = [s['id'] for s in RT.skin_index()["xbow"]['skins']]
cells = [RT.render_skin_cell(("xbow", sid))[2] for sid in ids]
cols = min(RT.SHEET_COLUMNS, len(ids)); rows = (len(ids) + cols - 1) // cols
sheet = Image.new('RGB', (cols * RT.SHEET_CELL[0], rows * RT.SHEET_CELL[1]), tuple(int(c * 255) for c in RT.VOID))
for i, c in enumerate(cells): sheet.paste(c, ((i % cols) * RT.SHEET_CELL[0], (i // cols) * RT.SHEET_CELL[1]))
EVID.mkdir(parents=True, exist_ok=True); icon.save(EVID / 'nightjar-icon.png'); sheet.save(EVID / 'nightjar-skin-sheet.png')
if '--write' in sys.argv:
    inv = RT.INV_DIR / 'xbow.bytes'; RT.write_if_changed(inv, RT.encode_png(icon)); RT.write_meta(inv, 'text')
    sp = RT.SKIN_DIR / 'xbow-sheet.png'; RT.write_if_changed(sp, RT.encode_png(sheet)); RT.write_meta(sp, 'sheet')
    ip = RT.SKIN_DIR / 'xbow.bytes'; RT.write_if_changed(ip, ('\n'.join([str(cols)] + ids)).encode()); RT.write_meta(ip, 'text')
    print('wrote', inv, sp, ip)
print('icon', icon.size, 'sheet', sheet.size, 'skins', ids)
