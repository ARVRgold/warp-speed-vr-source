"""Warp Speed RFB visual and interaction datums in model millimetres.

Sources (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/ unless noted):
- SourceCatalog5Definitions.cs:15-17  Rfb = ("rfb", 25 rounds, 1/9.5 s, scale .8, Offer (0, -.28, -.21889231405),
  Insert (0, -.10, -.21889231405), Charging (.065, .055, .10), offerReach .14, insertReach .14, handleReach .13,
  handlePull .08). ReloadScale = .8. Not top feed, so the charging point is the same for both hands.
- R23SourceRifleOwner.cs:69-76  insert when the hand has risen >= .06 model m above the grab and is within
  InsertReach + MagazineSeatAllowance (.02) of Insert; rack: BoltTravel = clamp(pull, 0, .09), cycle at pull >= .08.
- R23HandsWeapons.cs:25  magazineHomes[13] = (1.379e-05, -.08628115, -.21889231); R26WeaponSkins centres a skin
  magazine on its own mesh bounds centre, so the skin magazine bounds centre must sit on this home.
- R23HandsWeapons.cs:50  modelScales[13] = .8.  R23HandsWeapons.cs:427  slot rfb#2 (Bolt) moves by -BoltTravel in z.
- R23HandsWeapons.cs:411  authored charging cube at Charging, .032 x .012 x .022 model m.
- R23WeaponPoseMath.cs:48-52  primary contact (0, -.057, -.025), no physical offset or pitch for rfb.
  R242ImportedWeaponSkins.cs:20-25 PrimaryGripDelta(rfb) = 0.
- R23HandsWeapons.ExternalArt.cs:16-44 + R23SourceRifleOwner.cs:21  support art at the definition SupportPoint
  (0, -.025, .36), horizontal fist (roll 0).
- SourceCatalog5Optics.cs:16-20 + R23ReflexOptic.cs:139-153  the game always mounts its own reflex housing at
  (0, .165 - .006/.8, .10) scaled 1/.8: housing feet bottom at y 97.8, z 85 to 150 (lower box, 42.5 wide),
  base plate z 75 to 160, y 100.3 up.  rfb-fit.json rearSight (0, .11, .015), frontSight (0, .1096, .465).
- rfb-fit.json muzzle (0, .045, .62).
"""

import numpy as np

SCALE = RELOAD_SCALE = .8
ORIGIN = (0., 0., 0.)
GLOVE = (0., -57., -25.)
SUPPORT = (0., -25., 360.)
OFFER = (0., -280., -218.89231405)
INSERT = (0., -100., -218.89231405)
MAG_HOME = (.01379053223, -86.28115157, -218.89231405)
CHARGING = (65., 55., 100.)
CHARGE_CUBE = (65., 64., 100.)  # chargingRest; the cube the game draws while debugging
CHARGE_CUBE_HALF = (16., 6., 11.)
OFFER_REACH, INSERT_REACH, CHARGE_REACH = .14, .14, .13
SEAT_ALLOWANCE = .02
INSERT_RISE, CYCLE, MAX_TRAVEL = 60., 80., 90.
MUZZLE = (0., 45., 620.)
REAR_SIGHT = (0., 110., 15.)
FRONT_SIGHT = (0., 109.63711929, 465.)
OPTIC_FOOT_Y = 97.8
OPTIC_FOOT_Z = (85., 150.)
OPTIC_PLATE_Z = (75., 160.)
OPTIC_CENTER_Y = 157.5


def reach_ok(point, center, radius):
    """Replay R23SourceRifleOwner.SourceRifleReach with model-space inputs."""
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
        ('support fist', SUPPORT, (110, 255, 140), 8),
        ('charge grab', CHARGING, (80, 220, 255), 7),
        ('charge cube', CHARGE_CUBE, (80, 185, 255), CHARGE_CUBE_HALF),
        ('grab at full travel', (CHARGING[0], CHARGING[1], CHARGING[2] - MAX_TRAVEL), (80, 160, 255), 6),
        ('mag home', MAG_HOME, (255, 120, 220), 6),
        ('insert', INSERT, (255, 80, 80), 6),
        ('offer', OFFER, (255, 160, 80), 6),
        ('muzzle', MUZZLE, (255, 255, 255), 5),
        ('optic foot front', (0, OPTIC_FOOT_Y, OPTIC_FOOT_Z[1]), (226, 230, 185), 4),
        ('optic foot rear', (0, OPTIC_FOOT_Y, OPTIC_FOOT_Z[0]), (226, 230, 185), 4),
        ('optic centre', (0, OPTIC_CENTER_Y, 100), (255, 90, 230), 4),
    ]
