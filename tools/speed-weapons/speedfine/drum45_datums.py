"""BONESAW (drum45) gameplay datums in model millimetres (modelScales 1, ReloadScale 1: model mm = world mm).
Read from SPEED's code on 2026-12-13 (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/ unless noted):

- SourceCatalog6Definitions.cs:13  SourceRifleDefinition Drum45: capacity 55, auto 10/s, "smg"; stand-in UMP datums
  (scale .7182, reloadScale 1). Own art gets scale 1 and the Offer / Insert / Charging below (emit_cs), with a
  Drum45StandIn copy keeping the UMP values while R27WeaponArtGate.StandInArt still lends the UMP art (pump12's pattern).
- R23SourceRifleOwner.cs:20  OfferReach .10, InsertReach .10, HandleReach .18, HandlePull .075; reload = grab within
  OfferReach of Offer, lift >= .06 and reach Insert (+ MagazineSeatAllowance .02); rack = grab within HandleReach of
  Charging, pull back along -z: BoltTravel = clamp(pull, 0, .09), the action cycles at pull >= .075.
- R23HandsWeapons.cs:232  ChargingGripPosition = weapon.TransformPoint(Charging * reload scale): the charge cue arrow
  (R27ReloadArrows.cs:240) and the rack reach test are there, so the knob sits on Charging.
- R23HandsWeapons.cs:413  every "Bolt/" renderer moves back by BoltTravel (model space, 0..90 mm).
- R24MagazineClearance.cs  the seat is the seated Magazine mesh's bounds centre; the offered copy hangs straight below
  it (feed axis from slices at 56% / 83% of the magazine height: the drum is symmetric about its own vertical axis, so the
  axis is (0,-1,0)) by max(.12, travel, lowest Body point below the seat + magazine half height + .035).
- R23HandsWeapons.cs:27,52,53  magazineHomes[29], modelScales[29], sourceMuzzles[29] (stand-in UMP values until own art).
- R23WeaponPoseMath.cs:46-50  grip fit: drum45's own art takes the default contact (0,-.057,-.025), offset 0, pitch 0;
  R242ImportedWeaponSkins.PrimaryGripDelta(drum45) = 0 -> the tracked grip pivot is the model origin.
- R23HandsWeapons.ExternalArt.cs:17-47  support glove at SourceSupportPoint(ArtId): own art adds a "drum45" case = SUPPORT
  (the fore-grip). SupportArtRotation = model * Rx(-90) * glove = the primary glove's own orientation, so the support fist
  closes round a VERTICAL fore-grip exactly as the firing fist closes round the pistol grip (the MP9 precedent).
- R23HandsWeapons.cs:370-371  sight references (model space) for the UMP; drum45 (slot 29) gets its own rear/front pair.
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
MUZZLE = (0.0, BORE_Y, 366.0)
# Support glove on the vertical fore-grip (backstrap of the fore-grip 1.5 mm behind it at this height, as on the pistol grip).
SUPPORT = (0.0, -45.0, 262.0)
# Charging: the brass scale-weight knob on the LEFT flank (the support hand's side), centre of the knob's grip.
CHARGING = (-39.5, 64.0, 186.0)                  # knob mid length: x -(RHW 22 + 8 + 19 / 2)
# Iron sights: rear notch on the receiver top, front post on the last shroud fin; the line is level.
SIGHT_Y = 95.5
REAR_SIGHT = (0.0, SIGHT_Y, -42.0)
FRONT_SIGHT = (0.0, SIGHT_Y, 336.0)
# The drum (Magazine): steel band outer radius, centre, and the feed neck that rises into the well. Bounds centre = seat.
DRUM_C = (0.0, -74.0, 156.0)                      # (x, y, z) of the drum axis centre; axis along x
DRUM_R = 64.0                                     # band outer radius (the lips stand .0 proud: they are the band's edges)
DRUM_HW = 30.0                                    # half thickness along x (band edge to band edge)
NECK_TOP = 6.0
MAG_HOME = (0.0, (DRUM_C[1] - DRUM_R + NECK_TOP) / 2, DRUM_C[2])     # (0, -66, 156)
INSERT = MAG_HOME
OFFER = (0.0, MAG_HOME[1] - 172.5, MAG_HOME[2])   # R24MagazineClearance.Offer replayed (drum45.offer_seat): grip cap y -131.5 + drum half height 72 + 35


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
