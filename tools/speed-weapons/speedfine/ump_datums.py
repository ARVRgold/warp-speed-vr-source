"""The UMP's gameplay datums in model space (mm), read from SPEED's code on 2026-12-08. The new model must put the
right geometry at each of these. Sources (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/):

- R23SourceRifleOwner.cs:37  SourceRifleDefinition.Ump = ("ump", 28 rounds, burst 1, 1/14 s, scale .7182,
  Offer (.000065, -.22686, .15398), Insert (.000065, -.10620, .15398), Charging (-.045, .064, .10), "UMP", "smg",
  reloadScale 1). Reaches: offer .10, insert .10, handle .18, pull .075 (constructor defaults, line 20);
  SupportPoint (0, -.025, .36) (every non-pistol rifle, line 21). SourceManualControls (ammo "smg").
- ReloadScale is 1, NOT the model scale: Offer, Insert and Charging are in WEAPON space (metres), and model space is
  weapon space / .7182 (R23HandsWeapons.cs:321 model.localScale = modelScales[i]). So in model mm:
  Offer (.09, -315.87, 214.39), Insert (.09, -147.87, 214.39) = the magazine home, Charging (-62.66, 89.11, 139.24).
  ChargingGripPosition (R23HandsWeapons.cs:230) = weapon.TransformPoint(Charging * EffectiveReloadScale (=1)): the
  charge cue arrow (R27ReloadArrows.cs:240) and the rack reach test (R23ReloadGripRules.cs:22, centre Charging,
  radius .18 + .055 world m) are both there. The source art's Bolt box sits at MODEL (-45, 64, 100) instead (copied
  from the MP5 port), 50 model mm away; the new handle goes on the game's real point.
- R23SourceRifleOwner.cs:97-99 / R23HandsWeapons.cs:401,427  every "Bolt/" renderer (slot ump#2) moves back by
  BoltTravel = clamp(pull, 0, .09) in MODEL space (the renderer's localPosition under the scaled model), so the
  handle travels 90 model mm at full pull; the action cycles at pull >= .075 (BoltTravel 75 then).
- R23HandsWeapons.cs:432 + R23WeaponFeedbackState.cs:16  every "SourceCarrier/" renderer (slot ump#4) moves back by
  CarrierTravel = sin(idle/.095 pi) * .038 for .095 s after each shot (model space): a 38 mm firing recoil.
  "SourceChargingSlot/" (slot ump#3) never moves.
- R23HandsWeapons.cs:25  magazineHomes[7] = (9.047e-05, -.14787, .21439): the source magazine's mesh bounds centre.
  The game seats and holds a skin magazine by its own bounds centre (R26WeaponSkins.cs:476; R24MagazineClearance.Seat).
- R23HandsWeapons.cs:50  modelScales[7] = .7182; sourceMuzzles[7] = (0, .045, .46).
- R23HandsWeapons.cs:360-361  iron-sight references (model space): rear (0, .14, -.03), front (0, .13885, .393).
  No reflex optic is fitted to the UMP (only weapons 4, 9, 10, 11, 14, 15 get one).
- R23WeaponPoseMath.cs:49-51  R23WeaponGripFit(ump): contact (0, -.057, -.025), PhysicalOffset 0;
  R242ImportedWeaponSkins.cs:24 PrimaryGripDelta(ump) = (0, -.0254, -.0254) / .7182 -> the tracked grip pivot is
  model (0, -35.37, -35.37) and the glove contact is drawn at model (0, -92.37, -60.37).
- R24MagazineClearance.cs  the offered magazine is put below the lowest Body/ bound and slid along the magazine's
  straight feed section (slices at 56% and 83% of its height).
"""
import numpy as np

SCALE = .7182
RELOAD_SCALE = 1.0
_W = 1000.0 / SCALE                               # weapon metres -> model mm
GRIP_PIVOT = (0.0, -25.4 / SCALE, -25.4 / SCALE)  # (0, -35.37, -35.37): the tracked controller grip maps here
GLOVE = (0.0, -57.0 - 25.4 / SCALE, -25.0 - 25.4 / SCALE)   # (0, -92.37, -60.37): primary glove contact
CHARGING = (-.045 * _W, .064 * _W, .10 * _W)      # (-62.66, 89.11, 139.24)
SOURCE_BOLT_BOX = ((-61.0, 58.0, 89.0), (-29.0, 70.0, 111.0))
BOLT_TRAVEL_MAX = 90.0           # model mm (clamp .09, renderer localPosition)
BOLT_CYCLE = 75.0
CARRIER_TRAVEL_MAX = 38.0        # model mm, firing recoil of slot ump#4
MAG_HOME = (.09047493905, -147.8707243, 214.3906034)
INSERT = (6.497910122e-05 * _W, -.1062007542 * _W, .1539753314 * _W)
OFFER = (6.497910122e-05 * _W, -.2268583542 * _W, .1539753314 * _W)
SUPPORT = (0.0, -25.0, 360.0)
MUZZLE = (0.0, 45.0, 460.0)
BORE_Y = 45.0
REAR_SIGHT = (0.0, 140.0, -30.0)
FRONT_SIGHT = (0.0, 138.8528404, 393.0)


def sight_y(z):
    """Height of the game's sight line (rear reference -> front reference) at z."""
    (_, y0, z0), (_, y1, z1) = REAR_SIGHT, FRONT_SIGHT
    return y0 + (y1 - y0) * (np.asarray(z, float) - z0) / (z1 - z0)


def datum_list():
    """For common.overlay_datums: (label, point mm, colour, radius mm or box half sizes)."""
    (a, b) = SOURCE_BOLT_BOX
    return [
        ('grip pivot', GRIP_PIVOT, (255, 220, 60), 8),
        ('glove', GLOVE, (255, 200, 120), 10),
        ('charging', CHARGING, (80, 220, 255), 9),
        ('charging @90', (CHARGING[0], CHARGING[1], CHARGING[2] - BOLT_TRAVEL_MAX), (80, 160, 255), 7),
        ('src bolt box', tuple((np.add(a, b) / 2).tolist()), (80, 120, 200), tuple((np.subtract(b, a) / 2).tolist())),
        ('mag home', MAG_HOME, (255, 120, 220), 8),
        ('offer', OFFER, (255, 160, 80), 8),
        ('support', SUPPORT, (120, 255, 120), 10),
        ('muzzle', MUZZLE, (255, 255, 255), 6),
        ('rear sight', REAR_SIGHT, (255, 255, 120), 5),
        ('front sight', FRONT_SIGHT, (255, 255, 120), 5),
    ]


def reach_ok(point_mm, center_mm, radius_m, scale=SCALE):
    """SourceRifleOwner.SourceRifleReach replayed on model mm: (point - centre) in weapon metres x ReloadScale (1)."""
    x, y, z = (np.asarray(point_mm, float) - np.asarray(center_mm, float)) * .001 * scale * RELOAD_SCALE
    if x * x + y * y + z * z > .34 ** 2: return False
    x = max(0, abs(x) - .035); z = max(0, z - .04) if z > 0 else z
    reach = min(radius_m + .055, .30); return x * x + y * y + z * z < reach * reach
