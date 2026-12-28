"""Warp Speed TEC-9 visual and interaction datums in model millimetres."""

import numpy as np

# SourceCatalog5Definitions.cs:12-14, R23SourceRifleOwner.cs:20-21,42,88-99.
SCALE = RELOAD_SCALE = .72
OFFER = (0., -278., 208.57775698)
INSERT = (0., -180., 208.57775698)
CHARGING = (-27.56504908, 66.7179746, 192.03866124)
OFFER_REACH, INSERT_REACH, CHARGE_REACH = .10, .10, .18
SEAT_ALLOWANCE = .02  # WeaponHandling.cs:195
INSERT_RISE, CYCLE, MAX_TRAVEL = 60., 75., 90.
CATALOG_SUPPORT = (0., -25., 360.)

# tec9-provenance.json magazine_center and muzzle with +Z forward.
MAG_HOME = (-.000002209, -126.47174935, 208.57775698)
MUZZLE = (0., 45., 420.)

# R23HandsWeapons.cs:373-374. Both feedback references are model-local.
REAR_SIGHT = (0., 110., 15.)
FRONT_SIGHT = (0., 109.7978981, 265.)

# R23WeaponPoseMath.cs:46-53, R242ImportedWeaponSkins.cs:20-24,
# R23HandsWeapons.ExternalArt.cs:30-47. The support glove cups the firing hand.
ORIGIN = (0., 0., 0.)
GLOVE = (0., -57., 25.)
SUPPORT = {
    hand: ((2 * hand - 1) * 19 / SCALE, GLOVE[1] - 7 / SCALE, GLOVE[2] + 12 / SCALE)
    for hand in (0, 1)
}


def sight_y(z):
    _, y0, z0 = REAR_SIGHT
    _, y1, z1 = FRONT_SIGHT
    return y0 + (y1 - y0) * (np.asarray(z) - z0) / (z1 - z0)


def reach_ok(point, center, radius):
    """Replay R23SourceRifleOwner.cs:124-128 with model-space inputs."""
    offset = (np.asarray(point, float) - center) * (.001 * RELOAD_SCALE)
    if not np.isfinite(offset).all() or offset @ offset > .34 ** 2:
        return False
    x, y, z = offset
    x = max(0, abs(x) - .035)
    z = max(0, z - .04) if z > 0 else z
    return x*x + y*y + z*z < min(radius + .055, .30) ** 2


def datum_list():
    return [
        ('grip root', ORIGIN, (255, 220, 60), 5),
        ('firing glove', GLOVE, (255, 200, 120), 7),
        ('cup left', SUPPORT[0], (110, 255, 140), 5),
        ('cup right', SUPPORT[1], (110, 255, 140), 5),
        ('catalog support', CATALOG_SUPPORT, (90, 175, 100), 5),
        ('bolt grab', CHARGING, (80, 220, 255), 7),
        ('grab at full travel', (CHARGING[0], CHARGING[1], CHARGING[2] - MAX_TRAVEL), (80, 160, 255), 6),
        ('mag home', MAG_HOME, (255, 120, 220), 6),
        ('insert', INSERT, (255, 80, 80), 6),
        ('offer', OFFER, (255, 160, 80), 6),
        ('muzzle cue', MUZZLE, (255, 255, 255), 5),
        ('rear reference', REAR_SIGHT, (255, 90, 230), 3),
        ('front reference', FRONT_SIGHT, (255, 90, 230), 3),
    ]
