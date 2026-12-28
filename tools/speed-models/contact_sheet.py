#!/usr/bin/env python3
"""Front / three-quarter / side / back preview sheet for appearance kits (uses avatar_render)."""
import sys, os
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import avatar_render as R

YAWS = (0, 35, 90, 180)


def one(args):
    kit, root, yaw, size = args
    prof, posed = R.pose_kit(kit, root)
    mats = R.load_maps(prof, root)
    return R.render(prof, posed, yaw, size=size, mats=mats)


def sheet(kits, root, out, size=(300, 470), yaws=YAWS, label=True):
    jobs = [(k, root, y, size) for k in kits for y in yaws]
    with Pool(min(12, len(jobs))) as p: ims = p.map(one, jobs)
    W = size[0] * len(yaws); H = size[1] + (28 if label else 0)
    img = Image.new('RGB', (W * min(2, len(kits)), H * ((len(kits) + 1) // 2)), (12, 12, 16))
    d = ImageDraw.Draw(img)
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
    except Exception: font = None
    for i, k in enumerate(kits):
        ox = (i % 2) * W; oy = (i // 2) * H
        for j in range(len(yaws)): img.paste(ims[i * len(yaws) + j], (ox + j * size[0], oy + (28 if label else 0)))
        if label: d.text((ox + 10, oy + 5), k.replace('_', ' ').upper(), fill=(235, 235, 235), font=font)
    img.save(out)


if __name__ == '__main__':
    root = sys.argv[1]; out = sys.argv[2]; kits = sys.argv[3].split(',')
    sheet(kits, root, out)
