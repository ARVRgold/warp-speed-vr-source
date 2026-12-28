"""Driver for the ULTRALIGHT model: greybox | look | install | preview.

Run from ~/ashfall/speed/tools/speed-vehicles with the gunskins env:
  $PY ultralight.py greybox OUT_DIR       flat-colour views (geometry review) + stats
  $PY ultralight.py look OUT_DIR [ss]     bake 2048 textures (ss supersampling) + PBR views
  $PY ultralight.py install BAKE_DIR      copy bytes/albedo/surface into the game's Resources folder
"""
import json, os, shutil, sys, time
import numpy as np
from PIL import Image

from vkit import kit
from fine import atlas, bake, export, shade, view, texel
import ultralight_model as M

# Vehicle-scale convexity. The kit default (0.6 mm radius, 2.2e7 samples/m^2) is gun scale: on the ultralight's
# ~40 m^2 of surface it asks for ~9e8 KD-tree points (the 19 GB OOM). The atlas here is ~3-4 mm per texel, so a
# 12 mm radius at 1.5e5 samples/m^2 (~68 neighbours per disc) resolves edges at the texel scale in ~6e6 points.
_CONVEXITY = texel.convexity
texel.convexity = lambda *a, **k: _CONVEXITY(*a, **dict(dict(radius=0.012, density=1.5e5), **k))

RES = '/home/you/ashfall/speed/Assets/Ashfall/Integration/Playable/Speed/Vehicles/Resources/SpeedVehicles'
NAME = 'ultralight'

# Eye, target, up, label. Model space, metres.
SHOTS = [
    ('FRONT THREE-QUARTER', (5.2, 3.3, 6.4), (0, 1.4, 0)),
    ('LEFT SIDE', (-8.6, 1.9, 0.0), (0, 1.35, -.2)),
    ('REAR THREE-QUARTER', (-5.6, 4.2, -6.6), (0, 1.5, -.3)),
    ('TOP', (0, 11.5, -.2), (0, 1.5, -.2), (0, 0, 1)),
    ('FRONT', (0, 1.6, 9.0), (0, 1.35, 0)),
    ('LOW FRONT', (2.2, .5, 4.6), (0, 1.0, .4)),
]
COCKPIT = [
    ('PILOT EYE FORWARD', (0, 1.43, 0), (0, 1.05, 2.0)),
    ('PILOT EYE LEFT-UP', (0, 1.43, 0), (-1.8, 1.9, .6)),
    ('PILOT EYE DOWN-RIGHT', (0, 1.43, 0), (.7, .4, 1.4)),
]


def charts():
    c = M.build()
    bad = kit.validate(c)
    if bad:
        print('VALIDATE', bad)
    return c


def stats(c):
    per = {}
    for ch in c:
        slot = ch.part.split('#')[0]
        per.setdefault(slot, [0, 0]); per[slot][0] += len(ch.T); per[slot][1] += len(ch.P)
    total = sum(v[0] for k, v in per.items() if k not in ('duct', 'ductglow', 'rotor')) + 4 * sum(per.get(k, [0, 0])[0] for k in ('duct', 'ductglow', 'rotor'))
    for k, v in sorted(per.items()):
        print('%-10s %6d tris %6d verts' % (k, v[0], v[1]))
    print('placed total (4 ducts/rotors): %d tris, %d charts' % (total, len(c)))
    return per, total


def shots(placed, out, mode, shader=None, size=(1200, 760), bg=(.30, .32, .36), extra=()):
    imgs, labels = [], []
    for shot in list(SHOTS) + list(extra):
        label, eye, target = shot[:3]; up = shot[3] if len(shot) > 3 else (0, 1, 0)
        im = view.render(placed, np.array(eye), np.array(target), size=size, fov=34 if 'PILOT' not in label else 96,
                         mode=mode, shader=shader, background=bg, colors=M.MATERIAL_COLORS, up=up)
        imgs.append(im); labels.append(label)
        im.save(os.path.join(out, label.lower().replace(' ', '-') + '.png'))
    view.sheet(imgs, 2, labels).save(os.path.join(out, 'sheet.png'))


def greybox(out):
    os.makedirs(out, exist_ok=True)
    c = charts(); stats(c)
    placed = M.instance(c, ducts_tilt=20, rotor_angle=10)
    shots(placed, out, 'material', extra=COCKPIT)
    banked = M.instance(c, ducts_tilt=45, frame_pitch=-8, frame_bank=22, turret_yaw=15, turret_pitch=-5)
    im = view.render(banked, np.array((5.2, 3.3, 6.4)), np.array((0, 1.4, 0)), size=(1200, 760), mode='material',
                     colors=M.MATERIAL_COLORS, background=(.30, .32, .36))
    im.save(os.path.join(out, 'banked.png'))


def look(out, ss=1):
    os.makedirs(out, exist_ok=True)
    from ultralight_paint import paint, FINISH
    c = charts(); stats(c)
    painted = [ch for ch in c]
    ppm, fill = atlas.pack(painted, 2048, gutter=5)
    print('%.3f px/mm, %.1f%% atlas' % (ppm / 1000, fill * 100), flush=True)
    for ch in painted:
        ch.metallic = FINISH[ch.material][2]
    groups = [('gondola', ('gondola', 'glow', 'turret')), ('frame', ('frame', 'frameglow')), ('duct', ('duct', 'ductglow', 'rotor')),
              ('rotor', ('rotor',)), ('turret', ('turret',))]
    ao = [(lambda ch, g=g: ch.group == g, lambda ch, peers=peers: ch.group in peers) for g, peers in groups]
    t0 = time.time()
    result = bake.bake(painted, paint, size=2048, ss=ss, cache_dir=out, ao_groups=ao)
    print('bake %.1fs coverage %.1f%%' % (time.time() - t0, result['coverage'] * 100), flush=True)
    bake.save(result, os.path.join(out, NAME + '-albedo.png'), os.path.join(out, NAME + '-surface.png'))
    mesh = export.slots(painted, (), M.OFFSETS)
    print(export.write_skinbin(os.path.join(out, NAME + '.bytes'), mesh))
    shader = shade.Shader(result['albedo'], result['surface'])
    placed = M.instance(painted, ducts_tilt=20, rotor_angle=10)
    shots(placed, out, 'pbr', shader=shader, extra=COCKPIT)
    banked = M.instance(painted, ducts_tilt=45, frame_pitch=-8, frame_bank=22, turret_yaw=15, turret_pitch=-5)
    view.render(banked, np.array((5.2, 3.3, 6.4)), np.array((0, 1.4, 0)), size=(1200, 760), mode='pbr', shader=shader,
                background=(.30, .32, .36)).save(os.path.join(out, 'banked.png'))
    json.dump(dict(ppm=ppm, fill=fill, coverage=result['coverage']), open(os.path.join(out, 'bake.json'), 'w'))


def install(src):
    os.makedirs(RES, exist_ok=True)
    for f in (NAME + '.bytes', NAME + '-albedo.png', NAME + '-surface.png'):
        shutil.copyfile(os.path.join(src, f), os.path.join(RES, f))
        print('installed', os.path.join(RES, f))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'greybox': greybox(sys.argv[2])
    elif cmd == 'look': look(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    elif cmd == 'install': install(sys.argv[2])
    else: raise SystemExit(__doc__)
