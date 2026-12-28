"""HANGMAN (lever) gameplay datums in model millimetres (own art: modelScales 1, ReloadScale 1 -> model mm = world mm).
Read from SPEED's code on 2026-12-13 (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/ unless noted):

- SourceCatalog6Definitions.cs:88-91  SourceRifleDefinition Lever: capacity 8, 1/2.5 s, rifle, 48/80, boltAction (rack after
  every shot), sourceManualControls, vrOpeningOnly; stand-in S85 datums at scale 1.12 (Offer (0,-.278,.13077), Insert
  (0,-.18,.13077), Charging (.01009,.05408,.18385)). Own art gets scale 1 / reloadScale 1 and the points below (emit_cs);
  LeverStandIn keeps the S85 values while R27WeaponArtGate.StandInArt still lends the S85 art (vec / amr50 pattern).
- R23SourceRifleOwner.cs:99/114  NeedsRack: grab within SourceRifleReach(Charging, HandleReach .18); pull = grab.z - hand.z
  (straight back along the bore); BoltTravel = clamp(pull, 0, .09); the action cycles at pull >= HandlePull .075.
  -> the lever is hinged at its REAR (PIVOT, the lower tang behind the trigger) so its sally ring swings BACK (and a little
  down) with that pull: the ring follows the hand instead of fighting it (a front hinge would throw the ring forward).
- R27LeverAction.cs (new)  for lever's own art: the "Bolt/Lever/<n>" part turns about PIVOT by MAX_ANGLE * BoltTravel/.09
  (Quaternion.AngleAxis(+a, right): the ring moves back); every other "Bolt/<n>" part slides back BoltTravel * BOLT_RATIO.
  Every other gun (and lever on stand-in art) keeps the linear BoltTravel path untouched.
- R23SourceRifleOwner.cs:20  SupportPoint (0,-.025,.36) for every non-pistol rifle: the fore-end belly is built round it.
- R23HandsWeapons.ExternalArt.cs  support glove at SourceSupportPoint: own art gets a "lever" case = SUPPORT, roll 0 (only
  akm/fal/s85 art roll 68): the fist closes round the horizontal fore-end.
- R23WeaponPoseMath.cs:48-52  grip fit: lever's own art keeps the fit it has on the S85 stand-in (offset (0,.0762,-.0508),
  pitch 35 deg: a sporter / straight wrist) -> glove contact (0,-57+76.2,-25-50.8) = (0,19.2,-75.8) on the wrist.
- R24MagazineClearance.cs  seat = the seated Magazine mesh's bounds centre; the offered copy hangs straight below it by
  max(.12, travel, lowest Body point below the seat + magazine half height + .035); under 35 mm tall -> straight-down feed.
- R23HandsWeapons.cs:27,52,53  magazineHomes[37], modelScales[37], sourceMuzzles[37]; ~388 own-art sight references.
- R23HandsWeapons.cs:744-748  ViewingSight: eye within 24 mm of the rear->front reference line: rear = the bottom of the
  rear leaf's U notch, front = the top of the front bead.
"""
import numpy as np

SCALE = 1.0
RELOAD_SCALE = 1.0
ORIGIN = (0.0, 0.0, 0.0)
GLOVE = (0.0, -57.0 + 76.2, -25.0 - 50.8)      # (0, 19.2, -75.8), pitched 35 deg (S85 fit)
GLOVE_PITCH = 35.0
OFFER_REACH, INSERT_REACH, CHARGE_REACH = .10, .10, .18
SEAT_ALLOWANCE = .02
INSERT_RISE = 60.0
CYCLE, MAX_TRAVEL = 75.0, 90.0
BORE_Y = 50.0
MUZZLE = (0.0, BORE_Y, 640.0)
SUPPORT = (0.0, -25.0, 360.0)
SUPPORT_ROLL = 0.0
# The lever: rear hinge pin, swing, and the sally on its ring's bottom bar (where the support hand closes) = Charging.
PIVOT = (0.0, -10.0, -30.0)
MAX_ANGLE = 42.0                                # degrees at BoltTravel 90 mm
BOLT_RATIO = .62                                # the bolt on top slides 0..56 mm
CHARGING = (0.0, -98.0, 23.0)
# Open irons: rear U-notch leaf on the barrel, bead-on-blade front on a ramp; the sight line is level.
SIGHT_Y = 78.0
REAR_SIGHT = (0.0, SIGHT_Y, 184.0)
FRONT_SIGHT = (0.0, SIGHT_Y, 624.0)
# The magazine: the detachable front length of the tube under the barrel, with its bell-crown cap; bounds centre = seat.
TUBE_Y = 27.0
TUBE_R = 10.0
MAG_Z = (427.0, 616.0)
CAP_R = 13.0
MAG_HOME = (0.0, TUBE_Y, (MAG_Z[0] + MAG_Z[1]) / 2)        # (0, 27, 521.5)
INSERT = MAG_HOME
OFFER_DROP = 186.7                             # replayed by lever.offer_seat (asserted)
OFFER = (0.0, MAG_HOME[1] - OFFER_DROP, MAG_HOME[2])


def lever_rot(p_mm, angle_deg):
    """A model-space point on the lever after the throw has turned it by angle_deg (Unity AngleAxis(+a, right) about PIVOT)."""
    a = np.radians(angle_deg); p = np.asarray(p_mm, float) - PIVOT
    y = p[..., 1] * np.cos(a) - p[..., 2] * np.sin(a); z = p[..., 1] * np.sin(a) + p[..., 2] * np.cos(a)
    return np.stack([p[..., 0], y, z], -1) + PIVOT


def angle_at(travel_mm):
    return MAX_ANGLE * np.clip(travel_mm / MAX_TRAVEL, 0, 1)


def reach_ok(point_mm, center_mm, radius_m, scale=RELOAD_SCALE):
    """R23SourceRifleOwner.SourceRifleReach replayed on model mm."""
    x, y, z = (np.asarray(point_mm, float) - np.asarray(center_mm, float)) * .001 * scale
    if x * x + y * y + z * z > .34 ** 2: return False
    x = max(0, abs(x) - .035); z = max(0, z - .04) if z > 0 else z
    reach = min(radius_m + .055, .30); return x * x + y * y + z * z < reach * reach


def datum_list():
    return [
        ('grip origin', ORIGIN, (255, 220, 60), 6),
        ('glove (pitched 35)', GLOVE, (255, 200, 120), 9),
        ('support', SUPPORT, (120, 255, 120), 10),
        ('charging (sally)', CHARGING, (80, 220, 255), 8),
        ('charging @90', tuple(lever_rot(CHARGING, MAX_ANGLE)), (80, 160, 255), 6),
        ('lever pivot', PIVOT, (255, 90, 90), 4),
        ('mag home / insert', MAG_HOME, (255, 120, 220), 7),
        ('offer (logical)', OFFER, (255, 160, 80), 7),
        ('muzzle', MUZZLE, (255, 255, 255), 6),
        ('rear sight', REAR_SIGHT, (255, 255, 120), 4),
        ('front sight', FRONT_SIGHT, (255, 255, 120), 4),
    ]


def _f(v):
    return ('%.9g' % (v * .001)).replace('e-0', 'e-') + 'f'


def emit_cs():
    v = lambda p: 'new Float3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    u = lambda p: 'new Vector3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    return dict(offer=v(OFFER), insert=v(INSERT), charging=v(CHARGING), support=v(SUPPORT), magazine_home=u(MAG_HOME), muzzle=u(MUZZLE),
                rear=u(REAR_SIGHT), front=u(FRONT_SIGHT), pivot=u(PIVOT))


if __name__ == '__main__':
    for k, s in emit_cs().items(): print(k, s)
