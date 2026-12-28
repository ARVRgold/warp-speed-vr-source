"""The SPR's gameplay datums in model space (mm), read from SPEED's code on 2026-12-10. The new model must put the
right geometry at each of these. Sources (Assets/Ashfall/Integration/Playable/HandsWeapons/ unless noted):

- R23SourceRifleOwner.cs:33  SourceRifleDefinition.Spr = ("spr", 4 rounds, semi, .32 s, scale 1.32,
  Offer (0, -.278 + .127/1.32, .15), Insert (0, -.05928609, .11562737), Charging (.0001754565, .068560276, -.0114008505)).
  Default reaches: offer .10, insert .10, handle .18 (.12 while NeedsRack, :114), pull .075. ReloadScale = ModelScale
  = 1.32; SupportPoint (0, -.025, .36) for every non-pistol rifle. The comment there: "Source charging rest=ZERO,
  grip is current Bolt mesh AABB centre" -> Charging is the centre of the source Bolt part (the AR T-handle).
- R23SourceRifleOwner.cs:97-99,114  rack: BoltTravel = clamp(pull, 0, .09) model units, cycle at pull >= .075.
- R23HandsWeapons.cs:25  magazineHomes[2] = Spr.Insert: the offered and held magazine are drawn with this model point
  at the offer point / support hand. R26WeaponSkins.Apply re-centres a loose skin magazine on its own bounds centre.
- R23HandsWeapons.cs:50  modelScales[2] = 1.32.
- R23HandsWeapons.cs:401,427  every renderer named "Bolt/..." (slot spr#6) moves back by BoltTravel along -z.
- R242ImportedWeaponSkins.cs:20  PrimaryGripDelta(spr) = 0; R23WeaponPoseMath.cs:49-50 grip fit contact
  (0, -.057, -.025), no physical offset for spr -> glove (0, -57, -25).
- R23HandsWeapons.ExternalArt.cs:36  support glove art at SupportPoint (0, -25, 360), horizontal fist.
- spr-scope (separate art, ScopeMount / ScopeHousing / ScopeDarkInterior / FrontObjectiveGlass / RearOcularGlass):
  R23SprScope.cs and R26SprScope.Frame.cs read and deform its meshes by name (aperture at (0, 103, -18.5) mm,
  WidenOcular on z -8..40). The skin keeps it: our skinbin carries NO spr-scope slots, so R26WeaponSkins.Apply keeps
  the source scope parts ("a kept source part"), exactly as SURVEYOR and PLAGUE DOCTOR do. The body only has to give
  the source mounts a rail to stand on: mount feet bottom at y 70.2 over z 43..175.
- spr-provenance.json: muzzle (0, 45, 690) after the art's turn; bore axis y = 45.
"""
import numpy as np

SCALE = RELOAD_SCALE = 1.32
ORIGIN_GRIP = (0.0, 0.0, 0.0)
GLOVE = (0.0, -57.0, -25.0)
CHARGING = (.1754565, 68.560276, -11.4008505)       # source Bolt AABB centre
CHARGING_HALF = (19.25, 5.55, 27.4)                 # source Bolt AABB half sizes (x -19.1..19.4, y 63..74.1, z -38.8..16)
BOLT_TRAVEL_MAX = 90.0
BOLT_CYCLE = 75.0
MAG_HOME = (0.0, -59.28609, 115.62737)
INSERT = MAG_HOME
OFFER = (0.0, -278.0 + 127.0 / 1.32, 150.0)
OFFER_REACH, INSERT_REACH, CHARGE_REACH = .10, .10, .12
SEAT_ALLOWANCE = .02
INSERT_RISE = 60.0
SUPPORT = (0.0, -25.0, 360.0)
MUZZLE = (0.0, 45.0, 690.0)
BORE_Y = 45.0
SCOPE_MOUNT_FOOT_Y = 70.2                           # spr-scope ScopeMount/0 lowest point
SCOPE_MOUNT_Z = (43.0, 175.0)
SCOPE_HOUSING_LOW_Y = 80.8                          # lowest housing point (z -22..270)
APERTURE = (0.0, 103.0, -18.5)


def datum_list():
    return [
        ('grip (origin)', ORIGIN_GRIP, (255, 220, 60), 8),
        ('glove', GLOVE, (255, 200, 120), 9),
        ('charging handle', CHARGING, (80, 220, 255), CHARGING_HALF),
        ('handle @90', (CHARGING[0], CHARGING[1], CHARGING[2] - BOLT_TRAVEL_MAX), (80, 160, 255), CHARGING_HALF),
        ('mag home', MAG_HOME, (255, 120, 220), 8),
        ('offer', OFFER, (255, 160, 80), 8),
        ('support', SUPPORT, (120, 255, 120), 10),
        ('muzzle', MUZZLE, (255, 255, 255), 6),
        ('scope aperture', APERTURE, (255, 90, 230), 5),
    ]


def reach_ok(point, center, radius):
    """R23SourceRifleOwner.SourceRifleReach replayed with model-space inputs."""
    offset = (np.asarray(point, float) - np.asarray(center, float)) * (.001 * RELOAD_SCALE)
    if not np.isfinite(offset).all() or offset @ offset > .34 ** 2:
        return False
    x, y, z = offset
    x = max(0, abs(x) - .035)
    z = max(0, z - .04) if z > 0 else z
    return x * x + y * y + z * z < min(radius + .055, .30) ** 2
