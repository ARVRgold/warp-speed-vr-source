"""CALLIOPE (gl40) gameplay datums in model millimetres (own art: modelScales 1, ReloadScale 1 -> model mm = world mm).
Every number below is already in SPEED's C# as gl40's own-art value (read 2026-12-22); the model is built round them, so no core
file has to change (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/):

- SourceCatalog6Definitions.cs Gl40: Offer (0,-.20,.16), Insert (0,.03,.16), Charging (0,-.02,.36), handlePull .06, 1 round.
- R23HandsWeapons.cs slot 38: magazineHomes (0,.03,.16), modelScales 1, sourceMuzzles (0,.03,.62).
- R27Gl40Break.cs: own-art Pivot (0,-.01,.17), OpenDegrees 35. Parts "Barrel/..", the seated "Magazine/.." round and every "Bolt/.."
  part turn about the pivot, muzzle down. A model without a "Bolt/" part gets a plain steel cube at Charging, so there is one.
- R23SourceRifleOwner.cs SupportPoint (0,-.025,.36); ExternalArt: gl40 on its own art uses it (roll 0, horizontal fist).
- R23WeaponPoseMath.ForProfile("gl40"): default grip fit, glove contact (0,-57,-25), pitch 0.
- R24MagazineClearance: a magazine 35 mm or taller is fed along the line through its slices at 56% and 83% of its height, so the
  round's rear boss and nose are cut to keep that line vertical (checked in gl40.check).
Proposed to the lead (not in the code yet): sight references REAR_SIGHT / FRONT_SIGHT, and the drum's one-notch spin (DRUM_STEP).
"""
import numpy as np

SCALE = 1.0
RELOAD_SCALE = 1.0
ORIGIN = (0.0, 0.0, 0.0)
GLOVE = (0.0, -57.0, -25.0)
OFFER_REACH, INSERT_REACH, CHARGE_REACH = .10, .10, .18
SEAT_ALLOWANCE = .02
CARRY_MIN = 50.0                                  # HeldMagazine: the round must travel 5 cm or more
HANDLE_PULL = 60.0
BORE_Y = 30.0
MUZZLE = (0.0, BORE_Y, 620.0)
SUPPORT = (0.0, -25.0, 360.0)
CHARGING = (0.0, -20.0, 360.0)
PIVOT = (0.0, -10.0, 170.0)
OPEN_DEG = 35.0
MAG_HOME = (0.0, BORE_Y, 160.0)
INSERT = MAG_HOME
OFFER = (0.0, -200.0, 160.0)
SIGHT_Y = 101.0
REAR_SIGHT = (0.0, SIGHT_Y, -20.0)
FRONT_SIGHT = (0.0, SIGHT_Y, 424.0)
DRUM_N = 8
DRUM_STEP = 360.0 / DRUM_N                        # one whistle per shot, about the bore axis


def tip(p_mm, deg):
    """R27Gl40Break.Turn: a model point after the barrel has tipped by deg (muzzle down) about PIVOT."""
    a = np.radians(deg); p = np.asarray(p_mm, float) - PIVOT; c, s = np.cos(a), np.sin(a)
    y = p[..., 1] * c - p[..., 2] * s; z = p[..., 1] * s + p[..., 2] * c
    return np.stack([p[..., 0], y, z], -1) + PIVOT


def reach_ok(point_mm, center_mm, radius_m, scale=RELOAD_SCALE):
    """R23SourceRifleOwner.SourceRifleReach replayed on model mm."""
    x, y, z = (np.asarray(point_mm, float) - np.asarray(center_mm, float)) * .001 * scale
    if x * x + y * y + z * z > .34 ** 2: return False
    x = max(0, abs(x) - .035); z = max(0, z - .04) if z > 0 else z
    reach = min(radius_m + .055, .30); return x * x + y * y + z * z < reach * reach


def datum_list():
    return [
        ('grip origin', ORIGIN, (255, 220, 60), 6),
        ('glove', GLOVE, (255, 200, 120), 9),
        ('support', SUPPORT, (120, 255, 120), 10),
        ('charging', CHARGING, (80, 220, 255), 8),
        ('charging open', tuple(tip(CHARGING, OPEN_DEG)), (80, 160, 255), 6),
        ('pivot', PIVOT, (255, 90, 90), 5),
        ('round home / insert', MAG_HOME, (255, 120, 220), 7),
        ('offer', OFFER, (255, 160, 80), 7),
        ('muzzle', MUZZLE, (255, 255, 255), 6),
        ('rear sight', REAR_SIGHT, (255, 255, 120), 4),
        ('front sight', FRONT_SIGHT, (255, 255, 120), 4),
    ]
