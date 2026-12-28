"""SPEED hand-built weapons on the shared `fine` pipeline (~/ashfall/tools/gunskins/fine).

Start at ~/ashfall/campaign/speed/weapons/GUN-PROCEDURE.md. One module pair per gun (<gun>_model.py, <gun>_paint.py)
plus a CLI (<gun>.py); `common` holds what every gun shares: paths, the source-mesh reader, datum overlays, offline
renders and the SPEED installer (per-skin .skinbin + one entry in WeaponSkins/index.json).
"""
