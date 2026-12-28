"""Warp Speed FAL visual and interaction datums in model millimetres.

Sources (Assets/Ashfall/Integration/Playable/HandsWeapons/ unless noted):
- SourceCatalog5Definitions.cs:18-20  Fal = ("fal", 15 rounds, 1/5 s, scale 1.037875, Offer (0, -.278, .16448644208),
  Insert (0, -.18, .16448644208), Charging (.00015203089, .06701772309, .15670422316), semi, sourceManualControls).
  ReloadScale = scale, so the reload datums are model metres.
- R23SourceRifleOwner.cs:20-21  default reaches: offer .10, insert .10, handle .18, handle pull .075.
- R23SourceRifleOwner.cs:94,97-99  insert needs a .06 model-metre rise from the grab; BoltTravel = clamp(pull, 0, .09).
- R23HandsWeapons.cs:230  the rack glove is drawn at Charging (ChargingPoint: not mirrored, not top feed).
- R23HandsWeapons.cs:25  magazineHomes[14] = (-.00029094, -.03597471, .16448644); R26WeaponSkins re-centres a
  skin magazine on its mesh bounds centre, so the skin magazine's bounds centre must be this home.
- R23HandsWeapons.cs:50-51  modelScales[14] = 1.037875, sourceMuzzles[14] = (0, .045, .76).
- R23WeaponPoseMath.cs:50-51  grip contact (0, -.057, -.025), no physical offset, no pitch;
  R242ImportedWeaponSkins.cs:20 PrimaryGripDelta(fal) = 0.
- R23HandsWeapons.ExternalArt.cs:24,45  support glove art at (0, .028, .27), fist rolled 68 degrees round the fore-end.
- SourceCatalog5Optics.cs:26-30, R23ReflexOptic.cs:102-111  InitializeCx4Rings(muzzle, rear .146, frontZ .605,
  bore .045): rear ring r 16 at (0, 146, 12.5), mid ring r 10.1 at z 310, collimated dot at z 605.
- R26WeaponSkins.cs:81 fal skins on profile fal; index parts Body #0, Magazine #1, Bolt #2, offsets zero.
"""

import numpy as np

SCALE = RELOAD_SCALE = 1.037875
OFFER = (0., -278., 164.48644208)
INSERT = (0., -180., 164.48644208)
CHARGING = (.15203089, 67.01772309, 156.70422316)
OFFER_REACH, INSERT_REACH, CHARGE_REACH = .10, .10, .18
SEAT_ALLOWANCE = .02  # WeaponHandling.cs MagazineSeatAllowance
INSERT_RISE, CYCLE, MAX_TRAVEL = 60., 75., 90.

MAG_HOME = (-.2909407327, -35.97471001, 164.48644208)
MUZZLE = (0., 45., 760.)
BORE_Y = 45.

ORIGIN = (0., 0., 0.)
GLOVE = (0., -57., -25.)
SUPPORT = (0., 28., 270.)
SUPPORT_ROLL = 68.

_REAR, _FRONT_Z, _BORE, _REAR_Z = 146., 605., 45., 12.5
_REF_Z = _REAR_Z + 2.5
_FRONT_Y = _REAR + (_BORE - _REAR) * (_FRONT_Z - _REF_Z) / (80620. - _REF_Z)
REAR_SIGHT = (0., _REAR, _REF_Z)
FRONT_SIGHT = (0., _FRONT_Y, _FRONT_Z)
RING_REAR = (0., _REAR, _REAR_Z)
RING_REAR_R = 16.
RING_MID = (0., _REAR + (_FRONT_Y - _REAR) * (310. - _REAR_Z) / (_FRONT_Z - _REAR_Z), 310.)
RING_MID_R = 10.1


def sight_y(z):
    _, y0, z0 = REAR_SIGHT
    _, y1, z1 = FRONT_SIGHT
    return y0 + (y1 - y0) * (np.asarray(z) - z0) / (z1 - z0)


def reach_ok(point, center, radius):
    """Replay R23SourceRifleOwner.cs:124-128 with model-space inputs."""
    offset = (np.asarray(point, float) - center) * (.001 * RELOAD_SCALE)
    if not np.isfinite(offset).all() or offset @ offset > .34 ** 2:
        return False
    x, y, z = offset
    x = max(0, abs(x) - .035)
    z = max(0, z - .04) if z > 0 else z
    return x*x + y*y + z*z < min(radius + .055, .30) ** 2


def datum_list():
    return [
        ('grip root', ORIGIN, (255, 220, 60), 5),
        ('firing glove', GLOVE, (255, 200, 120), 8),
        ('support', SUPPORT, (110, 255, 140), 8),
        ('rack grab', CHARGING, (80, 220, 255), 7),
        ('grab at full travel', (CHARGING[0], CHARGING[1], CHARGING[2] - MAX_TRAVEL), (80, 160, 255), 6),
        ('mag home', MAG_HOME, (255, 120, 220), 7),
        ('insert', INSERT, (255, 80, 80), 6),
        ('offer', OFFER, (255, 160, 80), 6),
        ('muzzle cue', MUZZLE, (255, 255, 255), 5),
        ('rear ring', RING_REAR, (255, 60, 220), RING_REAR_R),
        ('mid ring', RING_MID, (255, 60, 220), RING_MID_R),
        ('front dot', FRONT_SIGHT, (255, 40, 40), 3),
    ]
