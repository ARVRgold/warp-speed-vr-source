"""The CX4's gameplay datums in model space (mm), read from SPEED's code on 2026-12-08. The new model must put the
right geometry at each of these. Sources (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/):

- R23SourceRifleOwner.cs:35  SourceRifleDefinition.Cx4 = ("cx4", 25 rounds, burst 1, 1/6 s, scale .855,
  Offer (0, -.278, -.01078), Insert (0, -.18, -.01078), Charging (-.045, .064, .10), "CX4", "rifle", body 19, head 23).
  No reloadScale argument, so ReloadScale = ModelScale = .855 (constructor, line 21): Offer, Insert and Charging are
  MODEL-space metres (x1000 = model mm). Default reaches offer .10, insert .10, handle .18, pull .075 (line 20);
  SupportPoint (0, -.025, .36) for every non-pistol rifle (line 21). VrOpeningOnly is true for the cx4.
- R23SourceRifleOwner.cs:97-99  rack: grab within HandleReach of Charging, BoltTravel = clamp(pull, 0, .09) model
  units, cycle at pull >= .075.
- R23HandsWeapons.cs:401,427  every renderer named "Bolt/..." (slot cx4#3, the source's authored charging handle) moves
  back by BoltTravel from its rest position: the handle travels 90 model mm at full pull. cx4 has a Bolt part, so the
  game adds no charging cube. While racking the support glove is drawn at ChargingGripPosition = Charging
  (R23HandsWeapons.cs:230): the knob goes on (-45, 64, 100).
- cx4.json parts: Body (cx4#0), Magazine (#1), SourceBarrelExtension (#2, static: no code names it), Bolt (#3).
- R23HandsWeapons.cs:25  magazineHomes[4] = (-1.746e-08, -.12042805, -.0107801325): the source magazine's bounds
  centre. The game seats and holds a skin magazine by its own bounds centre (R26WeaponSkins.cs:476;
  R24MagazineClearance.Seat). The magazine sits BEHIND the grip origin: it feeds through the pistol grip.
- R23HandsWeapons.cs:50  modelScales[4] = .855; sourceMuzzles[4] = (0, .045, .62).
- R23HandsWeapons.cs:356 + R23ReflexOptic.cs:102  InitializeCx4Rings(muzzle) with defaults: rear luminous ring at
  (0, .160, .0125), radius 16 mm (tube .4); forward ring at z (.465 + .015)/2 = .240, y lerp, radius 10.1 mm; rear
  reference (0, .160, .015); front reference (0, front, .465) with front = lerp(.160, .045, (.465-.015)/(80.62-.015))
  = .15936; the R5 collimated dot is a 34 mm quad 4 mm behind the front reference. These float in the model frame:
  the skin must keep the sight window clear (no geometry inside the rings or across the line between them).
- R23WeaponPoseMath.cs:49-51  R23WeaponGripFit(cx4): contact (0, -.057, -.025), PhysicalOffset 0;
  R242ImportedWeaponSkins.cs:20 PrimaryGripDelta(cx4) = 0: the tracked grip is the model origin and the glove is
  drawn at model (0, -57, -25).
- R24MagazineClearance.cs  the offered magazine is put below the lowest Body/ bound and slid along the magazine's
  straight feed section (slices at 56% and 83% of its height).
- cx4-fit.json: muzzle (0, 45, 620); bore axis y = 45.
"""
import numpy as np

SCALE = .855
RELOAD_SCALE = SCALE
ORIGIN_GRIP = (0.0, 0.0, 0.0)
GLOVE = (0.0, -57.0, -25.0)
CHARGING = (-45.0, 64.0, 100.0)
BOLT_TRAVEL_MAX = 90.0           # model mm (clamp .09)
BOLT_CYCLE = 75.0
MAG_HOME = (-1.7463485e-05, -120.42805, -10.7801325)
INSERT = (0.0, -180.0, -10.7801325)
OFFER = (0.0, -278.0, -10.7801325)
SUPPORT = (0.0, -25.0, 360.0)
MUZZLE = (0.0, 45.0, 620.0)
BORE_Y = 45.0

# the runtime ring sight (R23ReflexOptic.InitializeCx4Rings defaults), model mm
RING_REAR = (0.0, 160.0, 12.5); RING_REAR_R = 16.0
_FRONT_Y = 160.0 + (45.0 - 160.0) * ((465.0 - 15.0) / (80620.0 - 15.0))
RING_MID_Z = (465.0 + 15.0) / 2
RING_MID = (0.0, 160.0 + (_FRONT_Y - 160.0) * (RING_MID_Z - 12.5) / (465.0 - 12.5), RING_MID_Z); RING_MID_R = 10.1
REAR_SIGHT = (0.0, 160.0, 15.0)
FRONT_SIGHT = (0.0, _FRONT_Y, 465.0)
DOT = (0.0, _FRONT_Y, 461.0); DOT_HALF = 17.0


def sight_y(z):
    """Height of the game's sight line (rear reference -> front reference) at z."""
    (_, y0, z0), (_, y1, z1) = REAR_SIGHT, FRONT_SIGHT
    return y0 + (y1 - y0) * (np.asarray(z, float) - z0) / (z1 - z0)


def datum_list():
    """For common.overlay_datums: (label, point mm, colour, radius mm or box half sizes)."""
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
        ('rear ring', RING_REAR, (255, 90, 230), RING_REAR_R),
        ('mid ring', RING_MID, (255, 90, 230), RING_MID_R),
        ('dot', DOT, (255, 90, 230), (DOT_HALF, DOT_HALF, 1)),
    ]


def reach_ok(point_mm, center_mm, radius_m, scale=SCALE):
    """SourceRifleOwner.SourceRifleReach replayed: (point - centre) in model metres x ReloadScale (= .855)."""
    x, y, z = (np.asarray(point_mm, float) - np.asarray(center_mm, float)) * .001 * RELOAD_SCALE
    if x * x + y * y + z * z > .34 ** 2: return False
    x = max(0, abs(x) - .035); z = max(0, z - .04) if z > 0 else z
    reach = min(radius_m + .055, .30); return x * x + y * y + z * z < reach * reach
