"""Warp Speed p90 presentation and input datums, in Unity model mm.

The 0.72 visual and reload scales are equal. The GLB provenance uses the
opposite Z convention; p90-fit.json and the runtime are in Unity coordinates.
"""

import numpy as np

# R23HandsWeapons.cs:25, 50-51; R23SourceRifleOwner.cs:38.
SCALE = RELOAD_SCALE = 0.72
ORIGIN_GRIP = (0., 0., 0.)  # p90-fit.json; PrimaryGripDelta is zero (R242ImportedWeaponSkins.cs:20-25).
MUZZLE = (0., 15.55242941, 243.3011482)
MAG_HOME = (0.0000125047113, 55.43516979, -99.55194718)
INSERT = MAG_HOME  # ReloadGuide returns Insert (R23SourceRifleOwner.cs:41).
OFFER = (MAG_HOME[0], 125.9907253, -340.1075027)

# R23WeaponPoseMath.cs:49-53; R23HandsWeapons.ExternalArt.cs:16-22, 42-47.
GLOVE = (0., -57., -25. - 38.1 / SCALE)
SUPPORT = (0., -85., 75.)
ORIGINAL_SUPPORT = (0., -85., 25.)
LOGICAL_SUPPORT = (0., -25., 360.)  # R23SourceRifleOwner.cs:21; distinct from the art contact.
# R23HandsWeapons.cs:362-363; R23ReflexOptic.cs:27 (no code-built optic).
REAR_SIGHT = (0., 160., 25.)
FRONT_SIGHT = (0., 158.9127981, 360.)  # Feedback direction reference, beyond the visual muzzle.

# R23SourceRifleOwner.cs:20, 38, 42, 110-114; R23HandsWeapons.cs:411, 427.
CHARGING = (-50., 64., 100.)
CHARGE_MIRROR = 100.
CHARGE_CUBE_HALF = (16., 6., 11.)
BOLT_TRAVEL_MAX = 90.
BOLT_CYCLE = 75.
INSERT_TRAVEL = 100.
OFFER_RADIUS, INSERT_RADIUS, RACK_RADIUS = .25, .27, .12  # WeaponHandling.cs:195 adds .02 m at insertion.
OFFER_GAP = 35. / SCALE  # R24MagazineClearance.cs:34-53, in model mm.
CUE_LIFT = 40. / SCALE  # R23HandsWeapons.cs:435; hidden guide arrows.


def datum_list():
    return [
        ('grip origin', ORIGIN_GRIP, (255, 220, 60), 7),
        ('primary glove', GLOVE, (255, 200, 120), 10),
        ('support glove', SUPPORT, (120, 255, 120), 8),
        ('source support glove', ORIGINAL_SUPPORT, (90, 180, 90), 6),
        ('mag home / insert', MAG_HOME, (255, 120, 220), 7),
        ('nominal offer', OFFER, (255, 160, 80), 8),
        ('charge', CHARGING, (80, 220, 255), CHARGE_CUBE_HALF),
        ('charge mirrored', (50., 64., 100.), (80, 185, 255), CHARGE_CUBE_HALF),
        ('full pull', (-50., 64., 10.), (55, 160, 255), 6),
        ('muzzle', MUZZLE, (255, 255, 255), 6),
        ('rear sight', REAR_SIGHT, (226, 230, 185), 5),
        ('front direction ref', FRONT_SIGHT, (210, 215, 185), 5),
    ]


def reach_ok(point_mm, center_mm, radius_m, scale=RELOAD_SCALE):
    """Replay R23SourceRifleOwner.cs:124-129 in model coordinates."""
    delta = np.asarray(point_mm, float) - np.asarray(center_mm, float)
    if not np.isfinite(delta).all() or not np.isfinite([radius_m, scale]).all() or min(radius_m, scale) <= 0:
        return False
    x, y, z = delta * .001 * scale
    if x*x + y*y + z*z > .34**2:
        return False
    x = max(0., abs(x) - .035)
    z = max(0., z - .04) if z > 0 else z
    return x*x + y*y + z*z < min(radius_m + .055, .30)**2


def magazine_offer(body_y_max, magazine_y_min):
    """Replay the top-feed branch of R24MagazineClearance.Offer."""
    home = np.asarray(MAG_HOME)
    travel = np.asarray(OFFER) - home
    height = max(travel[1], body_y_max - magazine_y_min + OFFER_GAP)
    return home + [0., height, min(0., travel[2])]


def sight_height(z):
    return REAR_SIGHT[1] + (FRONT_SIGHT[1] - REAR_SIGHT[1]) * (
        (z - REAR_SIGHT[2]) / (FRONT_SIGHT[2] - REAR_SIGHT[2])
    )
