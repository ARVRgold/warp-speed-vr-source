"""The MP5's gameplay datums in model space (mm), read from SPEED's code on 2026-12-08. The new model must put the
right geometry at each of these. Sources (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/):

- R23SourceRifleOwner.cs:39  SourceRifleDefinition.Mp5 = ("mp5", 21 rounds, burst 1, 1/13 s, scale .684,
  Offer (0, -.278, .2434), Insert (0, -.18, .2434), Charging (-.045, .064, .10), "smg", reloadScale .684); default
  reaches offer .10, insert .10, handle .18, pull .075 (constructor, line 20); SupportPoint (0, -.025, .36) for every
  non-pistol rifle (line 21). SourceManualControls = true (ammo "smg"): the physical flow is the same tracked offer ->
  upward insertion (>= .06 of SupportLocal.Y) -> released grip -> rearward handle travel (LocalRifleSandbox.StepSource).
- R23SourceRifleOwner.cs:97-99  rack: grab within HandleReach of ChargingPoint, BoltTravel = clamp(pull, 0, .09) model
  units, cycle at pull >= .075.
- R23HandsWeapons.cs:401  every renderer named "Bolt/..." (slot mp5#6) is a bolt part: it moves back by BoltTravel
  from its rest position (line 427). mp5 has a Bolt part, so the game adds NO charging cube: slot 6 IS the handle.
- R23HandsWeapons.cs:230 + R23HandsWeapons.ReloadClaims.cs:67  while racking, the support glove is drawn at
  ChargingGripPosition = weapon.TransformPoint(ChargingPoint): the knob must sit at (-45, 64, 100) at rest.
- R23HandsWeapons.cs:25  magazineHomes[9] = (-.002643, -.125652, .243436): the offered and held magazine are drawn
  with this model point at the offer point / support hand. weaponIds index 9 = mp5.
- R23HandsWeapons.cs:50  modelScales[9] = .684; sourceMuzzles[9] = (0, .045, .62).
- R23HandsWeapons.cs:364  R23ReflexOptic.Initialize(.684, muzzle, mountHeight .1562321866, opticScale .75): housing
  at (0, 156.23, 100) mm scaled .75/.684; its base and foot boxes are computed below (R23ReflexOptic.cs:139-155).
- R23WeaponPoseMath.cs:50  R23WeaponGripFit(mp5): glove contact (0, -.057, -.025) + PhysicalOffset (0, -.0635, 0)
  / .684 -> (0, -149.8, -25) mm model. R242ImportedWeaponSkins.cs:19 PrimaryGripDelta(mp5) = 0.
- R24MagazineClearance.cs  the offered magazine is put below the lowest Body/ part bound (AABB projected on -up)
  and slid along the magazine's straight feed section (slices at 56% and 83% of its height).
- mp5-provenance.json / mp5.json: muzzle (0, 45, 620); bore axis y = 45.
"""
import numpy as np

SCALE = .684
ORIGIN_GRIP = (0.0, 0.0, 0.0)
GLOVE = (0.0, -57.0 - 63.5 / SCALE, -25.0)       # (0, -149.8, -25): where the primary glove art is drawn
CHARGING = (-45.0, 64.0, 100.0)
BOLT_TRAVEL_MAX = 90.0           # mm of model space (clamp .09)
BOLT_CYCLE = 75.0                # pull that cycles the action
MAG_HOME = (-2.6430622, -125.6524375, 243.4360492)
INSERT = (0.0, -180.0, 243.4360492)
OFFER = (0.0, -278.0, 243.4360492)
SUPPORT = (0.0, -25.0, 360.0)
MUZZLE = (0.0, 45.0, 620.0)
BORE_Y = 45.0

# reflex optic (R23ReflexOptic.Initialize): mount (0, 156.23, 100) mm, scale k = .75 / .684
_K = .75 / SCALE; _MY = 156.2321866; _HALF = .035 * np.sqrt(2) * .5 * 1000
OPTIC_BASE = dict(y=(_MY + (-_HALF - 9 - 6) * _K, _MY + (-_HALF - 9 + 6) * _K), z=(100 + (14 - 34) * _K, 100 + (14 + 34) * _K),
                  x=(.039 * np.sqrt(2) * 1000 + 12) / 2 * _K)
OPTIC_FOOT = dict(y=(_MY + (-_HALF - 19 - 4) * _K, _MY + (-_HALF - 19 + 4) * _K), z=(100 + (14 - 26) * _K, 100 + (14 + 26) * _K), x=17 * _K)
OPTIC_WINDOW_CENTER = (0.0, _MY, 100 - 4 * _K)


def datum_list():
    """For common.overlay_datums: (label, point mm, colour, radius mm or box half sizes)."""
    ob, of = OPTIC_BASE, OPTIC_FOOT
    return [
        ('grip (origin)', ORIGIN_GRIP, (255, 220, 60), 8),
        ('glove', GLOVE, (255, 200, 120), 10),
        ('charging', CHARGING, (80, 220, 255), 9),
        ('charging @90', (CHARGING[0], CHARGING[1], CHARGING[2] - BOLT_TRAVEL_MAX), (80, 160, 255), 7),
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
