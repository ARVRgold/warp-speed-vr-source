"""PALLBEARER thumbnails only: inventory/wheel icon (HandsWeapons/Resources/R242Inventory/pump12.bytes) and the
Weapons-menu skin sheet (UI/Resources/R243SkinPreviews/pump12.{bytes,-sheet.png}), rendered with the project's own
render_thumbnails.py functions, touching no other gun's files. Also writes evidence/pump12-icon.png and sheet copy."""
import sys
from pathlib import Path
sys.path.insert(0, '/home/you/ashfall/speed/tools/speed-branding')
import render_thumbnails as RT  # noqa: E402
from PIL import Image  # noqa: E402

EVID = Path('/home/you/ashfall/campaign/speed/weapons/pump12/evidence')
spec = [s for s in RT.icon_specs() if s.key == 'pump12'][0]
key, icon = RT.render_icon(spec)
ids = [s['id'] for s in RT.skin_index()['pump12']['skins']]
cells = [RT.render_skin_cell(('pump12', sid))[2] for sid in ids]
cols = min(RT.SHEET_COLUMNS, len(ids)); rows = (len(ids) + cols - 1) // cols
sheet = Image.new('RGB', (cols * RT.SHEET_CELL[0], rows * RT.SHEET_CELL[1]), tuple(int(c * 255) for c in RT.VOID))
for i, c in enumerate(cells): sheet.paste(c, ((i % cols) * RT.SHEET_CELL[0], (i // cols) * RT.SHEET_CELL[1]))
EVID.mkdir(parents=True, exist_ok=True); icon.save(EVID / 'pump12-icon.png'); sheet.save(EVID / 'pump12-skin-sheet.png')
if '--write' in sys.argv:
    inv = RT.INV_DIR / 'pump12.bytes'; RT.write_if_changed(inv, RT.encode_png(icon)); RT.write_meta(inv, 'text')
    sp = RT.SKIN_DIR / 'pump12-sheet.png'; RT.write_if_changed(sp, RT.encode_png(sheet)); RT.write_meta(sp, 'sheet')
    ip = RT.SKIN_DIR / 'pump12.bytes'; RT.write_if_changed(ip, ('\n'.join([str(cols)] + ids)).encode()); RT.write_meta(ip, 'text')
    print('wrote', inv, sp, ip)
print('icon', icon.size, 'sheet', sheet.size, 'skins', ids)
