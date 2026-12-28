import sys, os
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import avatar_render as R
def one(a):
    kit, root, yaw, cy, h = a
    prof, posed = R.pose_kit(kit, root); mats = R.load_maps(prof, root)
    return R.render(prof, posed, yaw, size=(300, 300), mats=mats, center=(0, cy, 0), height=h)
if __name__ == '__main__':
    root, out = sys.argv[1], sys.argv[2]; kits = sys.argv[3].split(','); cy = float(sys.argv[4]); h = float(sys.argv[5])
    yaws = (0, 40, 90, 180)
    with Pool(12) as p: ims = p.map(one, [(k, root, y, cy, h) for k in kits for y in yaws])
    img = Image.new('RGB', (300 * 4, 300 * len(kits)))
    for i, im in enumerate(ims): img.paste(im, ((i % 4) * 300, (i // 4) * 300))
    img.save(out)
