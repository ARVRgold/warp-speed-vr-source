"""Warp Speed's 1911 art contract in model millimetres.

C# source paths are relative to Assets/Ashfall/Integration/Playable/HandsWeapons.
"""

import numpy as np

# SourceCatalog5Definitions.cs:9 and R23SourceRifleOwner.cs:20-21.
SCALE = RELOAD_SCALE = 0.55
OFFER = (0.0, -278.0, 39.45997842)
INSERT = (0.0, -180.0, 39.45997842)
CHARGING = (0.09799562, 49.38651152, 207.5922251)
OFFER_REACH = INSERT_REACH = 0.10
CHARGE_REACH = 0.18
CYCLE = 75.0
CATALOG_SUPPORT = (0.0, -25.0, 360.0)

# R23SourceRifleOwner.cs:42,91-99. 1911 is a bottom-feed catalog sidearm.
INSERT_RISE = 60.0
MAX_TRAVEL = 90.0

# R23HandsWeapons.cs:25,50-51,370-371,400-411,427.
# The existing Slide partition suppresses the fallback charging cube.
MAG_HOME = (-0.01541333151, -102.0505595, 39.45997842)
MUZZLE = (0.0, 45.0, 420.0)
REAR_SIGHT = (0.0, 110.0, 15.0)
FRONT_SIGHT = (0.0, 109.7978981, 265.0)

# SourceCatalog5Feedback.cs:19. The local Slide renders the shot pulse.
KICK = 35.0

# R23HandsWeapons.cs:457, R23WeaponPoseMath.cs:49-53 and
# R242ImportedWeaponSkins.cs:20-24. Both hands use the same grip origin
# and the same, unreflected model fit.
ORIGIN = (0.0, 0.0, 0.0)
GLOVE = (0.0, -57.0 - 25.4 / SCALE, -25.0)

# R23HandsWeapons.ExternalArt.cs:30-47. Art cups the firing hand.
SUPPORT = {
    hand: ((2 * hand - 1) * 19.0 / SCALE, GLOVE[1] - 7.0 / SCALE, GLOVE[2] + 12.0 / SCALE)
    for hand in (0, 1)
}


def sight_y(z):
    _, y0, z0 = REAR_SIGHT
    _, y1, z1 = FRONT_SIGHT
    return y0 + (y1 - y0) * (np.asarray(z) - z0) / (z1 - z0)


def reach_ok(point, center, radius):
    """Replay SourceRifleReach in R23SourceRifleOwner.cs:124-128."""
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
        ('catalog support', CATALOG_SUPPORT, (90, 175, 100), 5),
        ('slide grab', CHARGING, (80, 220, 255), 7),
        ('grab at full travel', (CHARGING[0], CHARGING[1], CHARGING[2] - MAX_TRAVEL), (80, 160, 255), 6),
        ('mag home', MAG_HOME, (255, 120, 220), 6),
        ('insert', INSERT, (255, 80, 80), 6),
        ('offer', OFFER, (255, 160, 80), 6),
        ('muzzle cue', MUZZLE, (255, 255, 255), 5),
        ('rear reference', REAR_SIGHT, (255, 90, 230), 3),
        ('front reference', FRONT_SIGHT, (255, 90, 230), 3),
    ]
