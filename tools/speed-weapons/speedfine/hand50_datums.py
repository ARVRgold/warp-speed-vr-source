"""HEADSTONE (hand50) gameplay datums in model millimetres.

hand50 keeps the 1911's model scale (.55; R23HandsWeapons.cs:51 modelScales[31], SourceCatalog6Definitions.cs Hand50
ModelScale .55, ReloadScale defaults to it). Every hand constant the 1911 path uses is in model units tuned for .55: the
grip fit (R23WeaponPoseMath.cs ForProfile: 1911 PhysicalOffset (0,-.0254,0)), the cupped support hand
(R23HandsWeapons.ExternalArt.cs: palm = contact + (0,-.007,.012)/scale, x +-.019), the shot kick (SourceCatalog5Feedback.cs:19
SlideTravel .035 model) and the rack travel (R23SourceRifleOwner.cs:99 BoltTravel <= .09, applied to the Slide part in model
units). So the hand cannon is bigger in GEOMETRY (about 1.25x the game's 1911: 596 model mm = 328 world mm long, slide 92
model mm = 51 world mm tall), not in scale: the hand holds it exactly as it holds the verified 1911.

Sources (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/):
- SourceCatalog6Definitions.cs:21  Hand50: 7 rounds, ModelScale .55, Offer / Insert / Charging (written from emit_cs()).
- R23SourceRifleOwner.cs:20-21,89-128  reach radii (Offer .10, Insert .10, Handle .18), lift >= .06, rack pull .075, travel .09.
- R23HandsWeapons.cs:27,51,53  magazineHomes[31], modelScales[31], sourceMuzzles[31] (model metres).
- R23HandsWeapons.cs:380-381  the 1911's rear/front sight references; hand50 gets its own (sight tops of this model).
- R23HandsWeapons.cs:437  Slide/ parts move back by BoltTravel + the 1911 shot pulse (SlideTravel) for hand50.
- R24MagazineClearance.cs  seat = the seated Magazine mesh's bounds centre; offered copy along the feed axis (56% / 83% slices).
- R26RemoteWeaponArt.cs:9-26 + R26DualSidearms.cs:158-196  the dual offhand is a scaled copy of the same art posed with the
  same grip fit (no mirroring), so both hands share one set of datums.
"""
import numpy as np

SCALE = RELOAD_SCALE = 0.55
OFFER_REACH = INSERT_REACH = 0.10
CHARGE_REACH = 0.18
CYCLE, MAX_TRAVEL, KICK = 75.0, 90.0, 35.0
INSERT_RISE = 60.0

ORIGIN = (0.0, 0.0, 0.0)
# 1911 grip fit (ForProfile point (0,-.057,-.025) + PhysicalOffset (0,-.0254,0)/.55); hand50 is added to that branch.
GLOVE = (0.0, -57.0 - 25.4 / SCALE, -25.0)
SUPPORT = {hand: ((2 * hand - 1) * 19.0 / SCALE, GLOVE[1] - 7.0 / SCALE, GLOVE[2] + 12.0 / SCALE) for hand in (0, 1)}
CATALOG_SUPPORT = (0.0, -25.0, 360.0)

# Magazine: the 1911's rake (the hand pose and the stand-in feed axis), a little bigger and lower for the .50 and its heavy
# base plate. Its mesh bounds centre is the seat (hand50_model asserts it).
MAG_SLOPE = 0.369737454 / 0.929136274            # 1911 (m1911_model.MAG_SLOPE)
MAG_HOME = (0.0, -110.0, 41.0)
# The 1911's Offer / Insert sit 175.95 / 77.95 model mm below its home: same relative test.
INSERT = (0.0, MAG_HOME[1] - 77.95, MAG_HOME[2])
OFFER = (0.0, MAG_HOME[1] - 175.95, MAG_HOME[2])

BORE_Y = 64.0
MUZZLE = (0.0, BORE_Y, 528.0)
# Charging: the slide grab, on the rear cocking serrations (the cue arrow and the support glove go here while racking).
CHARGING = (0.0, 76.0, 58.0)

# Sight references on the sight tops; the line converges on the bore at the 1911's zero (~80 m).
REAR_SIGHT = (0.0, 126.0, 22.0)
_ZERO = 80000.0
FRONT_SIGHT = (0.0, REAR_SIGHT[1] - (REAR_SIGHT[1] - BORE_Y) * (498.0 - REAR_SIGHT[2]) / _ZERO, 498.0)


def sight_y(z):
    _, y0, z0 = REAR_SIGHT; _, y1, z1 = FRONT_SIGHT
    return y0 + (y1 - y0) * (np.asarray(z) - z0) / (z1 - z0)


def reach_ok(point, center, radius):
    """R23SourceRifleOwner.SourceRifleReach replayed on model mm."""
    offset = (np.asarray(point, float) - center) * (0.001 * RELOAD_SCALE)
    if not np.isfinite(offset).all() or offset @ offset > 0.34 ** 2:
        return False
    x, y, z = offset
    x = max(0, abs(x) - 0.035)
    z = max(0, z - 0.04) if z > 0 else z
    return x * x + y * y + z * z < min(radius + 0.055, 0.30) ** 2


def datum_list():
    return [
        ('grip root', ORIGIN, (255, 220, 60), 5),
        ('firing glove', GLOVE, (255, 200, 120), 7),
        ('cup left', SUPPORT[0], (110, 255, 140), 5),
        ('cup right', SUPPORT[1], (110, 255, 140), 5),
        ('slide grab', CHARGING, (80, 220, 255), 7),
        ('grab at full travel', (CHARGING[0], CHARGING[1], CHARGING[2] - MAX_TRAVEL), (80, 160, 255), 6),
        ('mag home', MAG_HOME, (255, 120, 220), 6),
        ('insert', INSERT, (255, 80, 80), 6),
        ('offer', OFFER, (255, 160, 80), 6),
        ('muzzle', MUZZLE, (255, 255, 255), 5),
        ('rear sight ref', REAR_SIGHT, (255, 90, 230), 3),
        ('front sight ref', FRONT_SIGHT, (255, 90, 230), 3),
    ]


def _f(v):
    return ('%.9g' % (v * .001)).replace('e-0', 'e-') + 'f'


def emit_cs():
    v = lambda p: 'new Float3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    u = lambda p: 'new Vector3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    return dict(offer=v(OFFER), insert=v(INSERT), charging=v(CHARGING), magazine_home=u(MAG_HOME), muzzle=u(MUZZLE),
                rear_sight=u(REAR_SIGHT), front_sight=u(FRONT_SIGHT))


if __name__ == '__main__':
    for k, s in emit_cs().items(): print(k, s)
