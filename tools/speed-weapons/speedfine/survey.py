"""Datum survey: the game's own art for a gun in orthographic views with every gameplay datum drawn on a mm grid.

    cd ~/ashfall/speed/tools/speed-weapons && $PY -m speedfine.survey mk18 OUT_DIR

Writes OUT_DIR/survey-<view>.png for right, top, front, bottom. Read the grip, well, bore and stock stations off
these before modelling; the datum list comes from speedfine/<gun>_datums.py.
"""
import importlib, os, sys
import numpy as np
from . import common as C


def main(gun, out):
    os.makedirs(out, exist_ok=True)
    D = importlib.import_module('speedfine.%s_datums' % gun)
    src = C.source_charts(gun)
    P = np.vstack([c.P for c in src]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2
    colors = dict(src=(.55, .55, .58), src_mag=(.75, .55, .35))
    for name, half, tgt in (('right', (hi[2] - lo[2]) * .56, ctr), ('top', (hi[2] - lo[2]) * .56, ctr), ('bottom', (hi[2] - lo[2]) * .56, ctr),
                            ('front', 190, (0, -60, 0))):
        size = (1800, 900) if name != 'front' else (900, 900)
        cam = C.Ortho(name, tgt, half, size)
        img = cam.render(src, mode='material', colors=colors, cull=False, supersample=2)
        C.overlay_datums(img, cam, D.datum_list(), grid=10 if name == 'front' else 50)
        C.caption(img, '%s source art, %s view, model mm (world = model x %.3f)' % (gun, name, D.SCALE))
        img.save(os.path.join(out, 'survey-%s.png' % name)); print(os.path.join(out, 'survey-%s.png' % name))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
