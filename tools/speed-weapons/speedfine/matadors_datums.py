"""The MATADORS' gameplay datums in model space (mm), read from SPEED's code on 2026-12-10. The new model must put the
right geometry at each of these. Sources (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/):

- A PAIR of sawn-off shotguns: R23RoundState.Dual.cs:5 IsDualProfile("matadors"); R24DualView.cs Load() loads the
  same art "dual-matadors" once per side, so ONE mesh serves both hands, drawn UNMIRRORED for painted skins
  (mirroring only for "pop_" skins, R24DualView.ReadHandedSkin / OrientArt). Both flanks are seen in play.
- R26WeaponSkins.cs:83 art "dual-matadors" -> profile "matadors"; index.json row matadors: arts dual-matadors, one
  part #0 Body, offset 0. No Bolt, no Magazine part: nothing moves relative to the gun.
- R24DualOwner.cs:5-6 R24DualDefinition("matadors"): Scale .9 (= modelScales["matadors"]), not Automatic, Capacity 8,
  Pellets 8, Muzzle (0, .045, .37) model units; SpinPivot (0, -.057, -.025); SpinSeconds .36.
- R24DualView.cs:74-82: models[side] scaled .9; spin node at SpinPivot, art at -SpinPivot under it, so art vertices
  are model space. Flash anchor (0, .045, .3525) (shorter than the muzzle: the flash starts just inside).
- Reload: the "up flick": the spin node turns the WHOLE art -360 deg about x round SpinPivot in .36 s (R24DualView
  Tick: spin localRotation). The blue UP cue (R24DualView.Arrow) is parented to the art at (90, 70, 100) model mm,
  a 9 x 90 mm bar plus two 35 mm barbs at x 90 +- 10: the right flank must stay well inside x 80.
- Glove (R24DualView.TryReadGloveContact): contact = SpinPivot + (offset - up*GripDrop)/Scale, with offset
  (0, .1524 - .1016 cos35, -.1016 sin35) m and GripDrop .0254 m for every skin except the source art
  (lowerMatadorGrip = !Automatic && skin != original). For our skin: (0, -8.37, -89.75) mm, the glove turned
  35 deg about x (pitched, a raked pistol grip). Source art: (0, 19.86, -89.75). Pose: R23GlovePoseRules.cs:12
  matadors -> pose 1 (the pistol fist), :21 finger closure index .80 / others 1.05.
- R24DualView.Secret (R24DualView.cs:233-259): two tiny text labels (game code, not ours) at (+-21, 69.4, 367) mm in
  art space facing back down the bores, shown only when the head is within .14 m: an easter egg read by looking
  INTO the barrels. Keep two open bores whose axes pass near x +-21, y 69.4 so the label sits inside a bore.
- R24LanBallisticProfile / R26RangeBallistics: "12 ga buck, short barrel".
"""
import numpy as np

MODEL = 'dual-matadors'
PROFILE = 'matadors'
SCALE = .9
RELOAD_SCALE = 1.0
ORIGIN_GRIP = (0.0, 0.0, 0.0)
SPIN_PIVOT = (0.0, -57.0, -25.0)
_OFF = np.array([0.0, .1524 - .1016 * np.cos(np.radians(35)) - .0254, -.1016 * np.sin(np.radians(35))]) * 1000
GLOVE = tuple(np.round(np.array(SPIN_PIVOT) + _OFF / SCALE, 2))          # (0, -8.37, -89.75) for painted skins
GLOVE_SRC = tuple(np.round(np.array(GLOVE) + np.array([0, 25.4 / SCALE, 0]), 2))  # (0, 19.86, -89.75): the source art
GLOVE_PITCH = 35.0
MUZZLE = (0.0, 45.0, 370.0)
FLASH = (0.0, 45.0, 352.5)
BORE_Y = 45.0
SECRET = [(-21.0, 69.4, 367.0), (21.0, 69.4, 367.0)]
ARROW = dict(x=90.0, y=(70.0, 160.0), z=100.0, hw=4.5)


def datum_list():
    a = ARROW
    return [
        ('grip (origin)', ORIGIN_GRIP, (255, 220, 60), 8),
        ('spin pivot', SPIN_PIVOT, (200, 140, 255), 6),
        ('glove (skins)', GLOVE, (255, 200, 120), 10),
        ('glove (source)', GLOVE_SRC, (255, 140, 90), 7),
        ('muzzle', MUZZLE, (255, 255, 255), 6),
        ('flash', FLASH, (255, 160, 60), 4),
        ('bore label L', SECRET[0], (120, 255, 160), 5),
        ('bore label R', SECRET[1], (120, 255, 160), 5),
        ('flick cue', (a['x'], sum(a['y']) / 2, a['z']), (80, 160, 255), (a['hw'], (a['y'][1] - a['y'][0]) / 2, 3.0)),
    ]


def spin_clear(P_mm):
    P = np.asarray(P_mm, float); d = P[:, 1:] - np.array(SPIN_PIVOT[1:]); return float(np.sqrt((d ** 2).sum(1)).max())
