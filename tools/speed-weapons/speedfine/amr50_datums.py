"""WRECKER (amr50) gameplay datums in model millimetres (own art: modelScales 1, ReloadScale 1 -> model mm = world mm).
Read from SPEED's code on 2026-12-13 (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/ unless noted):

- SourceCatalog6Definitions.cs  SourceRifleDefinition Amr50: capacity 5, semi 1/1.2 s, "sniper", 90/170; stand-in FAL datums
  at scale 1.037875 (Offer (0,-.278,.1645), Insert (0,-.18,.1645), Charging (.00015,.067,.1567)). Own art gets scale 1,
  reloadScale 1 and the Offer / Insert / Charging below (emit_cs); Amr50StandIn keeps the FAL values while
  R27WeaponArtGate.StandInArt still lends the FAL art (drum45 / vec pattern).
- R23SourceRifleOwner.cs:20-21  reaches: offer .10, insert .10, handle .18, pull .075; insert needs a .06 rise; BoltTravel =
  clamp(pull, 0, .09), the action cycles at pull >= .075. SupportPoint = (0,-.025,.36) for every non-pistol rifle (no
  constructor argument): the fore-end is built round it, so SUPPORT below equals it exactly.
- R24AwpMath.cs:29-44  R26SniperPosture.Aimed (amr50 is sniper family): support hand held, gaze . bore >= .90, the hands'
  separation within .25 m of SupportPoint.Z * ReloadScale (= .36 m) along the bore, the eye .15..2 m behind the muzzle and
  within .17 m of the bore line. -> the support fist sits on the bumper-bar fore-end at z 360.
- R23HandsWeapons.cs:232  the rack glove and the charge arrow go to Charging * reload scale: the gear-knob handle's ball
  centre is Charging.
- R23HandsWeapons.cs:443  every "Bolt/" renderer moves back by BoltTravel (0..90 mm).
- R24MagazineClearance.cs  seat = the seated Magazine mesh's bounds centre; the offered copy hangs straight below it by
  max(.12, travel, lowest Body point below the seat + magazine half height + .035).
- R23HandsWeapons.cs:27,52,53  magazineHomes[32], modelScales[32], sourceMuzzles[32] (FAL values while on stand-in).
- R23WeaponPoseMath.cs:48-52  grip fit for ArtId "amr50": default contact (0,-.057,-.025), no offset, no pitch.
- R23HandsWeapons.ExternalArt.cs:17-47  support glove at SourceSupportPoint(ArtId): own art adds an "amr50" case = SUPPORT;
  roll 0 (only akm/fal/s85 art roll 68): the fist closes round a HORIZONTAL fore-end, as on the AWP and SPR.
- R23HandsWeapons.cs:744-748  ViewingSight: eye within 24 mm of the rear->front reference line, relief .025..65 m, looking
  along it within ~10 deg; amr50 (slot 32) gets its own rear (ghost ring centre) / front (post tip) pair.
"""
import numpy as np

SCALE = 1.0
RELOAD_SCALE = 1.0
ORIGIN = (0.0, 0.0, 0.0)
GLOVE = (0.0, -57.0, -25.0)
OFFER_REACH, INSERT_REACH, CHARGE_REACH = .10, .10, .18
SEAT_ALLOWANCE = .02
INSERT_RISE = 60.0
CYCLE, MAX_TRAVEL = 75.0, 90.0
BORE_Y = 60.0
MUZZLE = (0.0, BORE_Y, 1060.0)
SUPPORT = (0.0, -25.0, 360.0)          # == SourceRifleDefinition.SupportPoint (0,-.025,.36): the fist round the bumper bar
SUPPORT_ROLL = 0.0
# Charging: the gear-shift knob on the LEFT flank (the support hand's side): ball centre.
CHARGING = (-60.0, 78.0, 226.0)
# Tall ghost-ring iron sights; the line is level, 98 mm above the bore (r2: raised with the taller receiver).
SIGHT_Y = 158.0
REAR_SIGHT = (0.0, SIGHT_Y, -46.0)     # ghost ring centre
FRONT_SIGHT = (0.0, SIGHT_Y, 556.0)    # front post tip
# The magazine: a straight box (x +-MAG_HW, z MAG_Z) from MAG_BOT (base plate bottom) to MAG_TOP; bounds centre = seat.
MAG_Z = (88.0, 186.0)
MAG_HW = 19.0
MAG_TOP = 10.0
MAG_BOT = -96.0
MAG_HOME = (0.0, (MAG_TOP + MAG_BOT) / 2, (MAG_Z[0] + MAG_Z[1]) / 2)      # (0, -43, 137)
INSERT = MAG_HOME
OFFER_DROP = 180.0                     # replayed by amr50.offer_seat (asserted)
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
    """C# literals: SourceCatalog6Definitions.cs (Offer, Insert, Charging) and R23HandsWeapons.cs (magazineHomes,
    sourceMuzzles, sight references), ExternalArt support point."""
    v = lambda p: 'new Float3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    u = lambda p: 'new Vector3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    return dict(offer=v(OFFER), insert=v(INSERT), charging=v(CHARGING), support=v(SUPPORT), magazine_home=u(MAG_HOME), muzzle=u(MUZZLE),
                rear=u(REAR_SIGHT), front=u(FRONT_SIGHT))


if __name__ == '__main__':
    for k, s in emit_cs().items(): print(k, s)
