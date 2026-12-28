"""The MK18's gameplay datums in model space (mm), read from SPEED's code on 2026-12-08. The new model must put the
right geometry at each of these. Sources:

- R23SourceRifleOwner.cs:28  SourceRifleDefinition.Mk18 = ("mk18", 18 rounds, burst 3, .08 s, .24 s, scale .92,
  Offer (0, -.278, .15), Insert (0, -.18, .15), Charging (-.045, .064, .10)); default reaches: offer .10, insert .10,
  handle .18, pull .075; SupportPoint (0, -.025, .36) for every non-pistol rifle. ReloadScale = ModelScale = .92.
- R23SourceRifleOwner.cs:97-99  rack: grab within HandleReach of Charging, BoltTravel = clamp(pull, 0, .09) model
  units, cycle at pull >= .075. So the handle moves back by up to 90 mm of model space (83 mm in the world).
- R23HandsWeapons.cs:25  magazineHomes[0] = (-.00045859, -.0960232, .17046988): the offered and held magazine are
  drawn with this model point at the offer point / support hand.
- R23HandsWeapons.cs:409  the cube "Source authored charging handle" at Charging, scale (.032, .012, .022); slot
  mk18#7 of a painted skin replaces its mesh (R26WeaponSkins.cs:124) and travels with it.
- R242ImportedWeaponSkins.cs:19  PrimaryGripDelta(mk18) = 0: the primary hand holds the model origin.
- R23ReflexOptic.cs:139  Initialize(.92, muzzle): housing at (0, .13, .10), scaled 1/.92; its base box spans
  y 86.8-98.8, z 78-152, x +-36.5 and its foot y 78-86.8, z 87-143, x +-18.5 (computed from the Box calls).
- mk18-provenance.json: muzzle (0, 45, 690) after the art's 180 degree turn; bore axis y = 45.
- R26RangeBallistics.cs:63, R24LanBallisticProfile.cs:19: ballistics, unaffected by the model.
"""
import numpy as np

SCALE = .92
ORIGIN_GRIP = (0.0, 0.0, 0.0)
CHARGING = (-45.0, 64.0, 100.0)
CHARGING_CUBE_HALF = (16.0, 6.0, 11.0)
BOLT_TRAVEL_MAX = 90.0           # mm of model space (clamp .09)
BOLT_CYCLE = 75.0                # pull that cycles the action
MAG_HOME = (-0.45859, -96.0232, 170.46988)
INSERT = (0.0, -180.0, 150.0)
OFFER = (0.0, -278.0, 150.0)
SUPPORT = (0.0, -25.0, 360.0)
MUZZLE = (0.0, 45.0, 690.0)
BORE_Y = 45.0
OPTIC_BASE = dict(y=(86.8, 98.8), z=(78.0, 152.0), x=36.5)
OPTIC_FOOT = dict(y=(78.0, 86.8), z=(87.0, 143.0), x=18.5)
OPTIC_WINDOW_CENTER = (0.0, 130.0, 100.0)


def datum_list():
    """For common.overlay_datums: (label, point mm, colour, radius mm or box half sizes)."""
    ob, of = OPTIC_BASE, OPTIC_FOOT
    return [
        ('grip (origin)', ORIGIN_GRIP, (255, 220, 60), 8),
        ('charging cube', CHARGING, (80, 220, 255), CHARGING_CUBE_HALF),
        ('charging @90', (CHARGING[0], CHARGING[1], CHARGING[2] - BOLT_TRAVEL_MAX), (80, 160, 255), CHARGING_CUBE_HALF),
        ('mag home', MAG_HOME, (255, 120, 220), 8),
        ('insert', INSERT, (255, 80, 80), 8),
        ('offer', OFFER, (255, 160, 80), 8),
        ('support', SUPPORT, (120, 255, 120), 10),
        ('muzzle', MUZZLE, (255, 255, 255), 6),
        ('optic base', (0, sum(ob['y']) / 2, sum(ob['z']) / 2), (200, 200, 200), (ob['x'], (ob['y'][1] - ob['y'][0]) / 2, (ob['z'][1] - ob['z'][0]) / 2)),
        ('optic foot', (0, sum(of['y']) / 2, sum(of['z']) / 2), (160, 160, 160), (of['x'], (of['y'][1] - of['y'][0]) / 2, (of['z'][1] - of['z'][0]) / 2)),
    ]


def reach_ok(point_mm, center_mm, radius_m, scale=SCALE):
    """SourceRifleOwner.SourceRifleReach replayed: is a support-hand point (model mm) accepted for this datum?"""
    x, y, z = (np.asarray(point_mm, float) - np.asarray(center_mm, float)) * .001 * scale
    if x * x + y * y + z * z > .34 ** 2: return False
    x = max(0, abs(x) - .035); z = max(0, z - .04) if z > 0 else z
    reach = min(radius_m + .055, .30); return x * x + y * y + z * z < reach * reach
