"""DOUBLETAP (hyper2) gameplay datums in model millimetres (own art: modelScales 1, ReloadScale 1 -> model mm = world mm).
Read from SPEED's code on 2026-12-13 (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/ unless noted):

- SourceCatalog6Definitions.cs:54  SourceRifleDefinition Hyper2: capacity 30, burst 2, interval 1/30 s, recovery .25 s,
  "rifle", 26/36; stand-in MK18 datums at scale .92 (Offer (0,-.278,.15), Insert (0,-.18,.15), Charging (-.045,.064,.10),
  reloadScale = scale). Own art gets scale 1, reloadScale 1 and the Offer / Insert / Charging below (emit_cs); a
  Hyper2StandIn copy keeps the MK18 values while R27WeaponArtGate.StandInArt still lends the MK18 art (vec / amr50 pattern).
- R23SourceRifleOwner.cs:20-21  reaches: offer .10, insert .10, handle .18, pull .075; insert needs a .06 rise; BoltTravel =
  clamp(pull, 0, .09), the action cycles at pull >= .075.
- DesktopPlaytest/Combat/LocalRifleSandbox.cs:147-171  the burst: a fresh pull (burstArmed) starts min(BurstSize, loaded)
  rounds; later rounds fire on the weapon's Interval cooldown whatever the trigger does; re-arms only on release.
- R23HandsWeapons.cs:232  the rack glove and the charge arrow go to Charging * reload scale: the drum-key bow's centre is Charging.
- R23HandsWeapons.cs:413  every "Bolt/" renderer moves back by BoltTravel (0..90 mm).
- R24MagazineClearance.cs  seat = the seated Magazine mesh's bounds centre; the offered copy hangs straight below it by
  max(.12, travel, lowest Body point below the seat + magazine half height + .035).
- R23HandsWeapons.cs:27,52,53  magazineHomes[33], modelScales[33], sourceMuzzles[33] (MK18 values while on stand-in).
- R23WeaponPoseMath.cs:48-52  grip fit for ArtId "hyper2": default contact (0,-.057,-.025), no offset, no pitch.
- R23HandsWeapons.ExternalArt.cs:17-47  support glove at SourceSupportPoint(ArtId): own art adds a "hyper2" case = SUPPORT;
  roll 0: the support fist closes round a HORIZONTAL fore-end (the drum-shell handguard), as on the MK18.
- R23ReflexOptic.cs:139 (MK18)  the MK18's red dot is a code-built housing plus a window quad drawn by R23ReflexReticle
  (the dot is the eye->bore-target ray projected on the window plane). DOUBLETAP models its own hood (the snare-drum
  sight) and gets only the window quad (R23ReflexOptic.InitializeWindow, tinted glass shader R27ReflexGlass) at
  WINDOW_CENTER, WINDOW_SIZE. R26ScopeSight.Viewing uses the window: eye ray through it within its half size + 6 mm.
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
BORE_Y = 50.0
MUZZLE = (0.0, BORE_Y, 545.0)
# Support glove round the drum-shell handguard (bottom face y 21 -> belly 33 mm above the fist anchor, MK18 BONEYARD ~35).
SUPPORT = (0.0, -12.0, 318.0)
SUPPORT_ROLL = 0.0
# Charging: the drum key on the LEFT flank (the support hand's side): the centre of its T bow.
CHARGING = (-60.0, 71.0, 168.0)
# The red dot (the snare-drum sight): the glass window's centre and size (the quad's edges hide inside the hood walls).
SIGHT_Y = 128.0
WINDOW_CENTER = (0.0, SIGHT_Y, 112.0)
WINDOW_SIZE = (38.0, 38.0)
REAR_SIGHT = (0.0, SIGHT_Y, 62.0)       # the hood's rear opening (reference only; the game uses the window)
FRONT_SIGHT = WINDOW_CENTER
# The magazine: a straight box (x +-MAG_HW, z MAG_Z) from MAG_BOT (base plate bottom) to MAG_TOP; bounds centre = seat.
MAG_Z = (88.0, 152.0)
MAG_HW = 13.5
MAG_TOP = 18.0
MAG_BOT = -140.0
MAG_HOME = (0.0, (MAG_TOP + MAG_BOT) / 2, (MAG_Z[0] + MAG_Z[1]) / 2)      # (0, -61, 120)
INSERT = MAG_HOME
OFFER_DROP = 178.6                     # replayed by hyper2.offer_seat (asserted)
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
        ('red-dot window', WINDOW_CENTER, (255, 90, 90), (2.0, WINDOW_SIZE[1] / 2, WINDOW_SIZE[0] / 2)),
    ]


def _f(v):
    return ('%.9g' % (v * .001)).replace('e-0', 'e-') + 'f'


def emit_cs():
    """C# literals: SourceCatalog6Definitions.cs (Offer, Insert, Charging), R23HandsWeapons.cs (magazineHomes, sourceMuzzles,
    the window centre / size for R23ReflexOptic.InitializeWindow), ExternalArt support point."""
    v = lambda p: 'new Float3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    u = lambda p: 'new Vector3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    return dict(offer=v(OFFER), insert=v(INSERT), charging=v(CHARGING), support=v(SUPPORT), magazine_home=u(MAG_HOME), muzzle=u(MUZZLE),
                window=u(WINDOW_CENTER), window_size='new Vector2(%s,%s)' % (_f(WINDOW_SIZE[0]), _f(WINDOW_SIZE[1])))


if __name__ == '__main__':
    for k, s in emit_cs().items(): print(k, s)
