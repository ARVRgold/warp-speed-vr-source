"""The MP9's gameplay datums in model space (mm), read from SPEED's code on 2026-12-09. The new model must put the
right geometry at each of these. Sources (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/):

- R23SourceRifleOwner.cs:40  SourceRifleDefinition.Mp9 = ("mp9", 24 rounds, burst 1, 1/12.5 s, scale 1,
  Offer (0, -.278, .03798), Insert (0, -.18, .03798), Charging (-.045, .064, .10), "SILENCED MP9", "smg", reloadScale 1).
  ModelScale = ReloadScale = 1, so Offer, Insert and Charging are model metres (x1000 = model mm). Default reaches
  offer .10, insert .10, handle .18, pull .075 (constructor, line 20). SourceManualControls (ammo "smg"): tracked offer
  -> upward insertion (>= .06 of SupportLocal.Y, then SourceRifleReach to Insert) -> rack.
- R23SourceRifleOwner.cs:97-99  rack: grab within HandleReach of Charging, BoltTravel = clamp(pull, 0, .09) model
  units, cycle at pull >= .075.
- R23HandsWeapons.cs:401,427  every renderer named "Bolt/..." (slot mp9#2) moves back by BoltTravel from its rest
  position: mp9 has a Bolt part, so the game adds no charging cube. While racking the support glove is drawn at
  ChargingGripPosition = Charging (R23HandsWeapons.cs:230): the knob goes on (-45, 64, 100). The source's Bolt part
  is only the copied rack box (x -61..-29, y 58..70, z 89..111) round that point.
- mp9.json parts: Body (mp9#0), Magazine (#1), Bolt (#2), SourceRetainedSuppressor (#3, static: no code names it;
  source can z 273..420, r 23 about the bore).
- R23HandsWeapons.cs:25  magazineHomes[10] = (-3.6e-05, -.098889, .0379825): the source magazine's bounds centre.
  The game seats and holds a skin magazine by its own bounds centre (R26WeaponSkins.cs:476; R24MagazineClearance.Seat).
  The magazine feeds through the pistol grip (MP9 layout).
- R23HandsWeapons.cs:50-51  modelScales[10] = 1; sourceMuzzles[10] = (0, .045, .42).
- R23HandsWeapons.cs:365 + R23ReflexOptic.cs:139  Initialize(1, muzzle, mountHeight .1180628157, opticScale .75): a
  code-built holographic reflex at (0, 118.06, 100) mm scaled .75; its base and foot boxes below. It is always shown
  (R242ImportedWeaponSkins.ImportedWindow returns false), so the rail must carry its foot.
- R23WeaponPoseMath.cs:49-50  R23WeaponGripFit(mp9): contact (0, -.057, -.025) + PhysicalOffset (0, 0, .01905) / 1
  -> glove contact (0, -57, -5.95) mm; no pitch. R242ImportedWeaponSkins.cs:20 PrimaryGripDelta(mp9) = 0: the tracked
  grip is the model origin.
- R23HandsWeapons.ExternalArt.cs:23  SourceSupportPoint(mp9) = (0, -.065, .201): the support glove art, drawn with the
  same rotation as the primary glove (R23TrackedGripPose.SupportArtRotation = model * Rx(-90) * glove, the primary is
  model * Inverse(LocalRotation) * glove = the same), so it closes round a vertical foregrip there, like the grip hand.
- R23GlovePoseRules.cs:10,19  mp9 uses the pistol closed pose (index curl .62).
- R23HandsWeapons.DisplayedPose.cs:55  the MP9 laser beam starts at the shot origin (the muzzle), drawn by code.
- R24MagazineClearance.cs  the offered magazine is put below the lowest Body/ bound and slid along the magazine's
  straight feed section (slices at 56% and 83% of its height).
- mp9-fit.json: muzzle (0, 45, 420); bore axis y = 45; insertionAxis Y, insertionTravel .06.
"""
import numpy as np

SCALE = 1.0
RELOAD_SCALE = 1.0
ORIGIN_GRIP = (0.0, 0.0, 0.0)
GLOVE = (0.0, -57.0, -25.0 + 19.05)        # (0, -57, -5.95)
CHARGING = (-45.0, 64.0, 100.0)
BOLT_TRAVEL_MAX = 90.0           # model mm (clamp .09)
BOLT_CYCLE = 75.0
MAG_HOME = (-3.599971533e-02, -98.88900344, 37.98250389)
INSERT = (0.0, -180.0, 37.98250389)
OFFER = (0.0, -278.0, 37.98250389)
SUPPORT = (0.0, -65.0, 201.0)    # support glove art (vertical foregrip)
MUZZLE = (0.0, 45.0, 420.0)
BORE_Y = 45.0
SRC_SUPP = dict(z=(272.9, 420.0), r=23.0)

# reflex optic (R23ReflexOptic.Initialize): mount (0, 118.06, 100) mm, scale k = .75 / 1
_K = .75 / SCALE; _MY = 118.0628157; _HALF = .035 * np.sqrt(2) * .5 * 1000
OPTIC_BASE = dict(y=(_MY + (-_HALF - 9 - 6) * _K, _MY + (-_HALF - 9 + 6) * _K), z=(100 + (14 - 34) * _K, 100 + (14 + 34) * _K),
                  x=(.039 * np.sqrt(2) * 1000 + 12) / 2 * _K)
OPTIC_FOOT = dict(y=(_MY + (-_HALF - 19 - 4) * _K, _MY + (-_HALF - 19 + 4) * _K), z=(100 + (14 - 26) * _K, 100 + (14 + 26) * _K), x=17 * _K)
OPTIC_WINDOW_CENTER = (0.0, _MY, 100 - 4 * _K)
OPTIC_WINDOW_HALF = (.039 * np.sqrt(2) * 500 * _K, _HALF * _K)       # x, y half sizes of the clear window


def datum_list():
    """For common.overlay_datums: (label, point mm, colour, radius mm or box half sizes)."""
    ob, of = OPTIC_BASE, OPTIC_FOOT
    wx, wy = OPTIC_WINDOW_HALF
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
        ('optic window', OPTIC_WINDOW_CENTER, (255, 90, 230), (wx, wy, .5)),
    ]


def reach_ok(point_mm, center_mm, radius_m, scale=RELOAD_SCALE):
    """SourceRifleOwner.SourceRifleReach replayed: (point - centre) in model metres x ReloadScale (= 1)."""
    x, y, z = (np.asarray(point_mm, float) - np.asarray(center_mm, float)) * .001 * scale
    if x * x + y * y + z * z > .34 ** 2: return False
    x = max(0, abs(x) - .035); z = max(0, z - .04) if z > 0 else z
    reach = min(radius_m + .055, .30); return x * x + y * y + z * z < reach * reach
