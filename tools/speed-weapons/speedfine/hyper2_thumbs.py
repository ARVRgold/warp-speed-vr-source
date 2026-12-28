"""DOUBLETAP thumbnails only: inventory/wheel icon (HandsWeapons/Resources/R242Inventory/hyper2.bytes) and the
Weapons-menu skin sheet (UI/Resources/R243SkinPreviews/hyper2.{bytes,-sheet.png}), rendered with the project's own
render_thumbnails.py functions, touching no other gun's files. Also writes evidence/doubletap-icon.png and sheet copy."""
import sys
from pathlib import Path
sys.path.insert(0, '/home/you/ashfall/speed/tools/speed-branding')
import render_thumbnails as RT  # noqa: E402
from PIL import Image  # noqa: E402

# (The shared shade() barycentric permutation was fixed in render_thumbnails.py on 2026-12-13; no local patch needed.)

EVID = Path('/home/you/ashfall/campaign/speed/weapons/hyper2/evidence')
spec = [s for s in RT.icon_specs() if s.key == "hyper2"][0]
key, icon = RT.render_icon(spec)
ids = [s['id'] for s in RT.skin_index()["hyper2"]['skins']]
cells = [RT.render_skin_cell(("hyper2", sid))[2] for sid in ids]
cols = min(RT.SHEET_COLUMNS, len(ids)); rows = (len(ids) + cols - 1) // cols
sheet = Image.new('RGB', (cols * RT.SHEET_CELL[0], rows * RT.SHEET_CELL[1]), tuple(int(c * 255) for c in RT.VOID))
for i, c in enumerate(cells): sheet.paste(c, ((i % cols) * RT.SHEET_CELL[0], (i // cols) * RT.SHEET_CELL[1]))
EVID.mkdir(parents=True, exist_ok=True); icon.save(EVID / 'doubletap-icon.png'); sheet.save(EVID / 'doubletap-skin-sheet.png')
if '--write' in sys.argv:
    inv = RT.INV_DIR / 'hyper2.bytes'; RT.write_if_changed(inv, RT.encode_png(icon)); RT.write_meta(inv, 'text')
    sp = RT.SKIN_DIR / 'hyper2-sheet.png'; RT.write_if_changed(sp, RT.encode_png(sheet)); RT.write_meta(sp, 'sheet')
    ip = RT.SKIN_DIR / 'hyper2.bytes'; RT.write_if_changed(ip, ('\n'.join([str(cols)] + ids)).encode()); RT.write_meta(ip, 'text')
    print('wrote', inv, sp, ip)
print('icon', icon.size, 'sheet', sheet.size, 'skins', ids)
