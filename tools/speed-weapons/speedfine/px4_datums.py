"""The PX4's gameplay datums in model space (mm), read from SPEED's code on 2026-12-09. The new model must put the
right geometry at each of these. Sources (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/):

- R23SourceRifleOwner.cs:36  SourceRifleDefinition.Px4 = ("px4", 16 rounds, burst 1, .21 s, scale .7,
  Offer (0, -.278, .0914937), Insert (0, -.18, .075), Charging (0, .03602748, .1557632), "PX4", "pistol", semi, body 30,
  head 45). No reloadScale argument, so ReloadScale = ModelScale = .7 (constructor, line 21): Offer, Insert and Charging
  are MODEL-space metres (x1000 = model mm). Pistol = (id == "px4"); SupportPoint (0, -.065, .095) for the pistol
  (line 21); default reaches offer .10, insert .10, handle .18, pull .075; VrOpeningOnly.
- R23SourceRifleOwner.cs:97-99  rack: grab within HandleReach of Charging, BoltTravel = clamp(pull, 0, .09) model
  units, cycle at pull >= .075 ("RELEASE GRIP / GRIP SLIDE / PULL BACK").
- R23SourceRifleOwner.cs:94,103  pistol magazine insert: the hand rises >= .025 (x ReloadScale) from the grab and
  Px4MagazineInSeat: relative to Insert, y in -.015..+.09 m and x/z within .055 m (x ReloadScale).
- R23HandsWeapons.cs:401,427  every renderer named "Slide/..." (slot px4#2) moves back by BoltTravel while racking and,
  when Ready, by SlideTravel on each shot (R23WeaponFeedbackState.cs:19: sin pulse, peak .035, .095 s): the slide
  travels 90 model mm at full pull and kicks 35 mm per shot. While racking the support glove is drawn AT
  ChargingGripPosition = Charging (R23HandsWeapons.cs:230): the slide's grip zone goes round (0, 36, 156).
- px4.json parts: Body (px4#0), Magazine (#1), Slide (#2).
- R23HandsWeapons.cs:25  magazineHomes[5] = (0, -.0662978311, .091493664): the source magazine's bounds centre. The
  game seats and holds a skin magazine by its own bounds centre (R26WeaponSkins.cs:476; R24MagazineClearance.Seat).
- R23HandsWeapons.cs:50  modelScales[5] = .7; sourceMuzzles[5] = (0, .045, .29).
- R23HandsWeapons.cs:358-359  iron-sight references (no optic on the PX4): rear (0, .083, .015), front
  (0, .083 + (.045 - .083) * (.245 - .015) / (35.29 - .015), .245) = (0, .08275, .245). These parent to the model.
- R23WeaponPoseMath.cs:49-50  R23WeaponGripFit(px4): contact (0, -.065, .13), PhysicalOffset (0, -.0127, -.0635);
  ModelContact = contact + offset / .7 = (0, -.08314, .03929). R242ImportedWeaponSkins.cs:20 PrimaryGripDelta(px4) =
  0: the tracked grip is the model origin and the firing glove is drawn at model (0, -83.1, 39.3), no pitch.
- R23HandsWeapons.ExternalArt.cs  R23HandArtFit.Support: the support glove (two-handed, not dual) at SupportPoint
  (0, -65, 95) with the horizontal fist rotation (R23TrackedGripPose.SupportArtRotation): it cups the grip.
- R26DualSidearms.cs:155-196  dual sidearms: the off-hand PX4 is CreateRemoteWeaponArt (the same skin, the same art
  other players see) held at the same PrimaryContact: nothing extra to fit.
- R23WeaponPoseMath.cs:22  UprightPulse(px4): the recoil kicks the muzzle up about the grip.
"""
import numpy as np

SCALE = .7
RELOAD_SCALE = SCALE
ORIGIN_GRIP = (0.0, 0.0, 0.0)
GLOVE = (0.0, -65.0 - 12.7 / .7, 130.0 - 63.5 / .7)      # (0, -83.14, 39.29)
CHARGING = (0.0, 36.02748, 155.7632)
BOLT_TRAVEL_MAX = 90.0           # model mm (clamp .09): the slide at full rack
BOLT_CYCLE = 75.0                # HandlePull: the rack completes here
SLIDE_KICK = 35.0                # per-shot slide travel peak
MAG_HOME = (0.0, -66.2978311, 91.493664)
INSERT = (0.0, -180.0, 75.0)
OFFER = (0.0, -278.0, 91.493664)
SUPPORT = (0.0, -65.0, 95.0)
MUZZLE = (0.0, 45.0, 290.0)
BORE_Y = 45.0
REAR_SIGHT = (0.0, 83.0, 15.0)
FRONT_SIGHT = (0.0, 83.0 + (45.0 - 83.0) * (245.0 - 15.0) / (35290.0 - 15.0), 245.0)


def sight_y(z):
    """Height of the game's sight line (rear reference -> front reference) at z."""
    (_, y0, z0), (_, y1, z1) = REAR_SIGHT, FRONT_SIGHT
    return y0 + (y1 - y0) * (np.asarray(z, float) - z0) / (z1 - z0)


def datum_list():
    """For common.overlay_datums: (label, point mm, colour, radius mm or box half sizes)."""
    return [
        ('grip (origin)', ORIGIN_GRIP, (255, 220, 60), 6),
        ('glove', GLOVE, (255, 200, 120), 8),
        ('charging', CHARGING, (80, 220, 255), 8),
        ('charging @90', (CHARGING[0], CHARGING[1], CHARGING[2] - BOLT_TRAVEL_MAX), (80, 160, 255), 6),
        ('mag home', MAG_HOME, (255, 120, 220), 7),
        ('insert', INSERT, (255, 80, 80), 7),
        ('offer', OFFER, (255, 160, 80), 7),
        ('support', SUPPORT, (120, 255, 120), 8),
        ('muzzle', MUZZLE, (255, 255, 255), 5),
        ('rear sight', REAR_SIGHT, (255, 90, 230), 3),
        ('front sight', FRONT_SIGHT, (255, 90, 230), 3),
    ]


def reach_ok(point_mm, center_mm, radius_m, scale=SCALE):
    """SourceRifleOwner.SourceRifleReach replayed: (point - centre) in model metres x ReloadScale (= .7)."""
    x, y, z = (np.asarray(point_mm, float) - np.asarray(center_mm, float)) * .001 * RELOAD_SCALE
    if x * x + y * y + z * z > .34 ** 2: return False
    x = max(0, abs(x) - .035); z = max(0, z - .04) if z > 0 else z
    reach = min(radius_m + .055, .30); return x * x + y * y + z * z < reach * reach


def mag_in_seat(point_mm):
    """SourceRifleOwner.Px4MagazineInSeat replayed (allowance 0)."""
    x, y, z = (np.asarray(point_mm, float) - np.asarray(INSERT, float)) * .001 * RELOAD_SCALE
    return -.015 <= y <= .09 and x * x + z * z <= .055 ** 2
