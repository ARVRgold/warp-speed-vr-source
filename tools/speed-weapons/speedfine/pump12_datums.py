"""PALLBEARER (pump12) gameplay datums in model millimetres (modelScales 1, ReloadScale 1: model mm = world mm).
Read from SPEED's code on 2026-12-13 (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/ unless noted):

- SourceCatalog6Definitions.cs:34  SourceRifleDefinition Pump12: capacity 6, 8 pellets (3.0 deg), boltAction, ModelScale 1,
  ReloadScale 1 (defaults to scale). Offer / Insert / Charging are written back from emit_cs() below.
- R23SourceRifleOwner.cs:20-21  SupportPoint default for non-pistols (0, -.025, .36); OfferReach .10, InsertReach .10,
  HandleReach .18, HandlePull .075.
- R23SourceRifleOwner.cs:89-100  reload: grab within OfferReach of Offer, lift >= .06 and reach Insert (InsertReach +
  MagazineSeatAllowance .02); rack: grab within HandleReach of Charging, pull back along -z: BoltTravel = clamp(pull, 0, .09),
  cycles at pull >= HandlePull.
- R23HandsWeapons.ReloadClaims.cs:42-75 + R24MagazineClearance.cs:28-58  the seat is the seated Magazine mesh's bounds centre;
  the offered copy hangs straight below it (feed axis from slices at 56% / 83% of the magazine height; a magazine under 35 mm
  tall gets straight down) by max(.12, (Offer-Insert).down, body clearance + .035). Hand positions are shifted by
  (seat - Insert) and (offer world - Offer), so the logical test is relative.
- R23HandsWeapons.cs:27,51,52  magazineHomes[34], modelScales[34] = 1, sourceMuzzles[34].
- R23HandsWeapons.cs:410-431  Bolt/ and Slide/ renderers move back by BoltTravel; Magazine/ renderers hide while the
  magazine is out; R24MagazineClearance reads every Body/ renderer's bounds.
- R23WeaponPoseMath.cs:46-50  grip fit; pump12 gets the M1014's PhysicalOffset (0, .0381, -.0381): glove contact
  (0, -57 + 38.1, -25 - 38.1) = (0, -18.9, -63.1), pitch 0 (the stand-in fit today).
- R23HandsWeapons.ExternalArt.cs:17-35  support glove at SourceSupportPoint = definition.SupportPoint for pump12's own art
  (the stand-in uses R23M1014Definition.Foregrip, the same point), roll 0, fist closed round a horizontal fore-end.
- R23M1014Owner.cs:9  R23M1014Definition.Muzzle (0, .081, .77): the stand-in muzzle, kept (bore y 81).
- R23ReflexOptic.cs:22-29  Bind adds no optic for pump12: bead sight only.
"""
import numpy as np

SCALE = 1.0
RELOAD_SCALE = 1.0
ORIGIN = (0.0, 0.0, 0.0)
GLOVE = (0.0, -57.0 + 38.1, -25.0 - 38.1)        # (0, -18.9, -63.1)
SUPPORT = (0.0, -25.0, 360.0)
CHARGING = SUPPORT                                # the support hand pumps where it holds
OFFER_REACH, INSERT_REACH, CHARGE_REACH = .10, .10, .18
SEAT_ALLOWANCE = .02
INSERT_RISE = 60.0
CYCLE, MAX_TRAVEL = 75.0, 90.0
MUZZLE = (0.0, 81.0, 770.0)
BORE_Y = 81.0
TUBE_Y = 47.0
# Magazine = the detachable front tube. Its bounds centre is the seat (pump12_model asserts this on the built mesh).
MAG_Z = (490.0, 727.0)
MAG_R = 17.0                                      # largest radius (finial / ferrule)
MAG_HOME = (0.0, TUBE_Y, (MAG_Z[0] + MAG_Z[1]) / 2)
INSERT = MAG_HOME
# R24MagazineClearance.Offer drops the loose tube below the lowest Body point (the stock toe, y -109.5) + 35 mm:
# 156.5 + 17 + 35 = 208.5 mm under the seat. The logical Offer sits there too, so datum and game agree.
OFFER = (0.0, TUBE_Y - 208.5, MAG_HOME[2])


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
        ('support / charging', SUPPORT, (120, 255, 120), 10),
        ('charging @75', (0, SUPPORT[1], SUPPORT[2] - CYCLE), (80, 220, 255), 6),
        ('charging @90', (0, SUPPORT[1], SUPPORT[2] - MAX_TRAVEL), (80, 160, 255), 6),
        ('mag home / insert', MAG_HOME, (255, 120, 220), 7),
        ('offer (logical)', OFFER, (255, 160, 80), 7),
        ('muzzle', MUZZLE, (255, 255, 255), 6),
    ]


def _f(v):
    return ('%.9g' % (v * .001)).replace('e-0', 'e-') + 'f'


def emit_cs():
    """The C# literals for SourceCatalog6Definitions.cs (Offer, Insert, Charging) and R23HandsWeapons.cs (magazineHomes, sourceMuzzles)."""
    v = lambda p: 'new Float3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    u = lambda p: 'new Vector3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    return dict(offer=v(OFFER), insert=v(INSERT), charging=v(CHARGING), magazine_home=u(MAG_HOME), muzzle=u(MUZZLE))


if __name__ == '__main__':
    for k, s in emit_cs().items(): print(k, s)
