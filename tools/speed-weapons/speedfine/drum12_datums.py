"""MOSHPIT (drum12) gameplay datums in model millimetres (modelScales 1, ReloadScale 1: model mm = world mm).
Read from SPEED's code on 2026-12-13 (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/ unless noted):

- SourceCatalog6Definitions.cs:75  SourceRifleDefinition Drum12: capacity 20, auto 5/s (1/5 s), "shells", 8 pellets in a
  4.5 deg ring, ModelScale 1, stand-in M1014 datums Offer (0,-.25,.14) Insert (0,-.10,.14) Charging (.06,.045,.10).
  Own art gets the Offer / Insert / Charging below (emit_cs), with a Drum12StandIn copy keeping the M1014 values while
  R27WeaponArtGate.StandInArt still lends the M1014 art (the drum45 / pump12 pattern, switched on UsesStandIn).
- R23SourceRifleOwner.cs:20  OfferReach .10, InsertReach .10, HandleReach .18, HandlePull .075; reload = grab within
  OfferReach of Offer, lift >= .06 and reach Insert (+ MagazineSeatAllowance .02); rack = grab within HandleReach of
  Charging, pull back along -z: BoltTravel = clamp(pull, 0, .09), the action cycles at pull >= .075.
- R23HandsWeapons.cs:232  ChargingGripPosition = weapon.TransformPoint(Charging * reload scale): the charge cue arrow and the
  rack reach test are there, so the charging handle's grip sits on Charging.
- R23HandsWeapons.cs:413  every "Bolt/" renderer moves back by BoltTravel (model space, 0..90 mm).
- R24MagazineClearance.cs  the seat is the seated Magazine mesh's bounds centre; the offered copy hangs straight below it
  (feed axis from slices at 56% / 83% of the magazine height; the drum is symmetric about its vertical axis -> (0,-1,0)) by
  max(.12, travel, lowest Body point below the seat + magazine half height + .035).
- R23HandsWeapons.cs:27,52,53  magazineHomes[35], modelScales[35] = 1, sourceMuzzles[35] (M1014 stand-in values until own art).
  sourceMuzzles is the origin of all 8 pellet rays (IsPelletGun), so MUZZLE is the bore exit on the muzzle face.
- R23WeaponPoseMath.cs:48-53  grip fit goes through ArtId: drum12's own art takes the default contact (0,-.057,-.025), offset 0,
  pitch 0 -> glove contact (0,-57,-25) mm; R242ImportedWeaponSkins.PrimaryGripDelta(drum12) = 0.
- R23HandsWeapons.ExternalArt.cs:17-47  support glove at SourceSupportPoint(ArtId): own art adds a "drum12" case = SUPPORT.
  Roll 0, SupportArtRotation = the grip fist turned -90 deg about x: the fist closes round a HORIZONTAL fore-end (M1014 / pump12).
- R23HandsWeapons.cs:738-753  ViewingSight: with no optic (R23ReflexOptic.Bind returns null for drum12) the eye-on-sight-line test
  uses feedbackRearSights / feedbackFrontSights; drum12 (slot 35) gets its own rear ghost ring / front bead pair.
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
BORE_Y = 50.0
MUZZLE = (0.0, BORE_Y, 432.0)
# Support glove under the short fore-end (horizontal fist; the fore-end belly sits ~18 mm above it).
SUPPORT = (0.0, -26.0, 312.0)
# Charging: the side handle on the LEFT flank (the support hand's side), centre of its grip paddle.
RHW = 25.0                                        # receiver half width
CHARGING = (-(RHW + 17.0), 70.0, 196.0)
# Open sights: rear ghost ring on the receiver rib, front bead on the barrel rib; the line is level.
SIGHT_Y = 109.0
REAR_SIGHT = (0.0, SIGHT_Y, -48.0)
FRONT_SIGHT = (0.0, SIGHT_Y, 400.0)
# The drum (Magazine): a stage-monitor speaker. Axis along x; faces on the flanks.
DRUM_C = (0.0, -80.0, 162.0)
DRUM_R = 72.0                                     # cabinet ring outer radius
DRUM_HW = 33.0                                    # half thickness along x
NECK_TOP = 6.0                                    # the feed neck rises into the well up to this y
MAG_HOME = (0.0, (DRUM_C[1] - DRUM_R + NECK_TOP) / 2, DRUM_C[2])     # (0, -73, 162)
INSERT = MAG_HOME
OFFER = (0.0, MAG_HOME[1] - 172.5, MAG_HOME[2])   # R24MagazineClearance.Offer replayed (drum12.offer_seat); checked in drum12.check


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
    """C# literals: SourceCatalog6Definitions.cs (Offer, Insert, Charging), ExternalArt (support) and R23HandsWeapons.cs
    (magazineHomes, sourceMuzzles, sight references)."""
    v = lambda p: 'new Float3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    u = lambda p: 'new Vector3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    return dict(offer=v(OFFER), insert=v(INSERT), charging=v(CHARGING), support=v(SUPPORT), magazine_home=u(MAG_HOME), muzzle=u(MUZZLE),
                rear=u(REAR_SIGHT), front=u(FRONT_SIGHT))


if __name__ == '__main__':
    for k, s in emit_cs().items(): print(k, s)
