"""SKITTER (vec) gameplay datums in model millimetres (modelScales 1, ReloadScale 1: model mm = world mm).
Read from SPEED's code on 2026-12-13 (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/ unless noted):

- SourceCatalog6Definitions.cs:23  SourceRifleDefinition Vec: capacity 25, auto 20/s, "smg", scale 1, reloadScale 1; stand-in
  MP9 datums (Offer (0,-.278,.038), Insert (0,-.18,.038), Charging (-.045,.064,.10)). Own art gets the Offer / Insert /
  Charging below (emit_cs), with a VecStandIn copy keeping the MP9 values while R27WeaponArtGate.StandInArt still lends
  the MP9 art (drum45's pattern).
- R23SourceRifleOwner.cs:20  OfferReach .10, InsertReach .10, HandleReach .18, HandlePull .075; reload = grab within
  OfferReach of Offer, lift >= .06 and reach Insert (+ MagazineSeatAllowance .02); rack = grab within HandleReach of
  Charging, pull back along -z: BoltTravel = clamp(pull, 0, .09), the action cycles at pull >= .075.
- R23HandsWeapons.cs:232  ChargingGripPosition = weapon.TransformPoint(Charging * reload scale): the charge cue arrow and the
  rack reach test are there, so the kingpin-nut handle sits on Charging.
- R23HandsWeapons.cs:413  every "Bolt/" renderer moves back by BoltTravel (model space, 0..90 mm).
- R24MagazineClearance.cs  the seat is the seated Magazine mesh's bounds centre; the offered copy hangs straight below it
  (feed axis from slices at 56% / 83% of the magazine height: a straight box, axis (0,-1,0)) by
  max(.12, travel, lowest Body point below the seat + magazine half height + .035).
- R23HandsWeapons.cs:27,52,53  magazineHomes[30], modelScales[30] (1), sourceMuzzles[30] (MP9 values until own art).
- R23WeaponPoseMath.cs:48-52  grip fit: vec's own art (ArtId "vec") takes the default contact (0,-.057,-.025), offset 0,
  pitch 0; R242ImportedWeaponSkins.PrimaryGripDelta(vec) = 0 -> the tracked grip pivot is the model origin.
- R23HandsWeapons.ExternalArt.cs:17-47  support glove at SourceSupportPoint(ArtId): own art adds a "vec" case = SUPPORT (the
  stubby vertical fore-grip under the shroud). SupportArtRotation closes the support fist round a VERTICAL grip, as on
  the MP9 and drum45.
- R23HandsWeapons.cs:382-383 (drum45 precedent)  sight references (model space): vec (slot 30) gets its own rear/front pair.
"""
import numpy as np

SCALE = 1.0
RELOAD_SCALE = 1.0
ORIGIN = (0.0, 0.0, 0.0)
GLOVE = (0.0, -57.0, -25.0)                       # default grip contact; the backstrap passes 1.5 mm behind it
OFFER_REACH, INSERT_REACH, CHARGE_REACH = .10, .10, .18
SEAT_ALLOWANCE = .02
INSERT_RISE = 60.0
CYCLE, MAX_TRAVEL = 75.0, 90.0
BORE_Y = 45.0
MUZZLE = (0.0, BORE_Y, 280.0)
# Support glove on the stubby vertical fore-grip under the shroud.
SUPPORT = (0.0, -26.0, 216.0)
# Charging: the skate-truck kingpin assembly on the LEFT flank (the support hand's side); its bounds centre.
CHARGING = (-43.0, 66.0, 152.0)
# Iron sights on the flat-top: rear aperture block on the rail stub, front post on the top deck's nose; the line is level.
SIGHT_Y = 111.0
REAR_SIGHT = (0.0, SIGHT_Y, -34.0)
FRONT_SIGHT = (0.0, SIGHT_Y, 164.0)
# The magazine: a straight box (x +-MAG_HW, z MAG_Z) from MAG_BOT up to MAG_TOP, under it a half skate wheel of radius WHEEL_R
# (axis along x). Bounds centre = seat.
MAG_Z = (88.0, 124.0)
MAG_HW = 12.5
MAG_TOP = 10.0
MAG_BOT = -146.0
WHEEL_R = 25.0
MAG_HOME = (0.0, (MAG_TOP + MAG_BOT - WHEEL_R) / 2, (MAG_Z[0] + MAG_Z[1]) / 2)     # (0, -80.5, 106)
INSERT = MAG_HOME
OFFER_DROP = 170.2                                  # replayed by vec.offer_seat (asserted): grip cap 44.7 below the seat + half height 90.5 + 35
OFFER = (0.0, MAG_HOME[1] - OFFER_DROP, MAG_HOME[2])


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
        ('charging @90', (CHARGING[0], CHARGING[1], CHARGING[2] - MAX_TRAVEL), (80, 160, 255), 6),
        ('mag home / insert', MAG_HOME, (255, 120, 220), 7),
        ('offer (logical)', OFFER, (255, 160, 80), 7),
        ('muzzle', MUZZLE, (255, 255, 255), 6),
        ('rear sight', REAR_SIGHT, (255, 255, 120), 4),
        ('front sight', FRONT_SIGHT, (255, 255, 120), 4),
    ]


def _f(v):
    return ('%.9g' % (v * .001)).replace('e-0', 'e-') + 'f'


def emit_cs():
    """C# literals: SourceCatalog6Definitions.cs (Offer, Insert, Charging, SupportPoint) and R23HandsWeapons.cs (magazineHomes,
    sourceMuzzles, sight references)."""
    v = lambda p: 'new Float3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    u = lambda p: 'new Vector3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    return dict(offer=v(OFFER), insert=v(INSERT), charging=v(CHARGING), support=v(SUPPORT), magazine_home=u(MAG_HOME), muzzle=u(MUZZLE),
                rear=u(REAR_SIGHT), front=u(FRONT_SIGHT))


if __name__ == '__main__':
    for k, s in emit_cs().items(): print(k, s)
