"""Offline preview sheets of a staged kit (avatar_render posing), larger and with 3/4 views."""
import sys, os
import numpy as np
from PIL import Image
import avatar_render as R

def sheet(kit, root, out, yaws=(0, 45, 90, 135, 180, 270), size=(560, 860), height=2.0, center=(0, .98, 0), arms='hang'):
    prof, posed = R.pose_kit(kit, root, arms=arms)
    mats = R.load_maps(prof, root)
    ims = [R.render(prof, posed, y, size=size, mats=mats, height=height, center=center) for y in yaws]
    sh = Image.new('RGB', (sum(i.width for i in ims), ims[0].height))
    x = 0
    for i in ims: sh.paste(i, (x, 0)); x += i.width
    sh.save(out)

if __name__ == '__main__':
    kit, root, out = sys.argv[1:4]
    yaws = tuple(int(v) for v in sys.argv[4].split(',')) if len(sys.argv) > 4 else (0, 45, 90, 135, 180, 270)
    sheet(kit, root, out, yaws)
