"""Warp Speed Magnum (.357, seven-shot swing-out revolver) art contract in model millimetres.

C# paths are relative to Assets/Ashfall. Model space is the scaled 'Source Magnum .84 model' node
(R23MagnumView.cs:19): every point below is in its local frame, x right, y up, z to the muzzle.
"""

import numpy as np

# Integration/Playable/HandsWeapons/R23MagnumRuntime.cs:21; R23HandsWeapons.cs:50 (modelScales[3]).
SCALE = RELOAD_SCALE = 0.84

# R23MagnumRuntime.cs:22 and HandsWeapons/magnum-fit.json "muzzle".
MUZZLE = (0.0, 65.0, 392.0)
# R23HandsWeapons.cs:349-350 (feedback sight references) and magnum-fit.json.
REAR_SIGHT = (0.0, 104.0, 25.0)
FRONT_SIGHT = (0.0, 103.70771706, 365.0)
# R23MagnumView.cs:35,53-70: the dual-ring sight hangs rings at y 118 over z 110 and 295 (original skins).
RING_Y, RING_Z = 118.0, (110.0, 295.0)

# R23WeaponPoseMath.cs:49-50: glove contact = (0,-.045,.065) + (0,0,-.05715)/.84.
ORIGIN = (0.0, 0.0, 0.0)
GLOVE = (0.0, -45.0, 65.0 - 57.15 / SCALE)
# R23HandsWeapons.ExternalArt.cs:29: the support art frame for the magnum.
SUPPORT_ART = (0.0, -65.0, 95.0)

# Source cylinder (HandsWeapons/magnum-cylinder.meshbin, survey): 7 chambers on a 17.8 mm circle about
# (0, 45.45); LiveRound<i> rims sit at z 77.0-81.2 in front of the recoil shield, DrumBody spans z 83-137.
AXIS_Y = 45.45
CHAMBER_R = 17.8
CHAMBERS = [(CHAMBER_R * np.cos(a), AXIS_Y + CHAMBER_R * np.sin(a)) for a in 2 * np.pi * np.arange(7) / 7]
ROUND_Z = (76.7, 81.2)
DRUM_Z = (83.0, 137.0)

# index.json magnum "swings": the cylinder art turns 89 degrees about the z line through (0, -7.5) when
# the game slides it 100 mm along -x (right hand) or +x (left hand); R26WeaponSkins.cs:432-441.
CRANE = (0.0, -7.5)
SWING_ANGLE, SWING_TRAVEL = 89.0, 100.0

# Modules/WeaponHandling/RevolverHandling.cs:53-57 and R23MagnumRuntime.cs:54-56 (model metres -> mm).
def offer_point(left):  # cylinder open: grip the offered rounds here
    return ((180.0 if left else -180.0), 95.0, -130.0)


def load_point(left):  # push forward to here to load; cylinder-closed grab point
    return ((100.0 if left else -100.0), 35.0, 100.0)


RELOAD_REACH = 0.18
LOAD_PUSH = 60.0  # SupportLocal.Z - grab.Z >= .06 (model m)


def swung(p, left=False):
    """Where a cylinder-art point is drawn when the cylinder is open."""
    p = np.asarray(p, float)
    ang = np.radians(SWING_ANGLE * (-1 if left else 1))
    c, s = np.cos(ang), np.sin(ang)
    x, y = p[..., 0] - CRANE[0], p[..., 1] - CRANE[1]
    return np.stack((CRANE[0] + c * x - s * y, CRANE[1] + s * x + c * y, p[..., 2]), -1)


def reach_ok(point, center, radius=RELOAD_REACH):
    """Replay SourceRifleReach (R23SourceRifleOwner.cs:124-128) with model-space inputs, scale .84."""
    offset = (np.asarray(point, float) - center) * (0.001 * RELOAD_SCALE)
    if not np.isfinite(offset).all() or offset @ offset > 0.34 ** 2:
        return False
    x, y, z = offset
    x = max(0, abs(x) - 0.035)
    z = max(0, z - 0.04) if z > 0 else z
    return x * x + y * y + z * z < min(radius + 0.055, 0.30) ** 2


def sight_y(z):
    _, y0, z0 = REAR_SIGHT
    _, y1, z1 = FRONT_SIGHT
    return y0 + (y1 - y0) * (np.asarray(z) - z0) / (z1 - z0)


def datum_list():
    open_axis = tuple(swung((0.0, AXIS_Y, 110.0)))
    return [
        ('grip root', ORIGIN, (255, 220, 60), 5),
        ('firing glove', GLOVE, (255, 200, 120), 7),
        ('support art', SUPPORT_ART, (110, 255, 140), 6),
        ('crane line', (CRANE[0], CRANE[1], 140.0), (80, 220, 255), 6),
        ('drum axis', (0.0, AXIS_Y, 110.0), (80, 160, 255), 5),
        ('open drum axis', open_axis, (80, 160, 255), 5),
        ('load point R', load_point(False), (255, 80, 80), 6),
        ('offer R', offer_point(False), (255, 160, 80), 6),
        ('muzzle cue', MUZZLE, (255, 255, 255), 5),
        ('rear reference', REAR_SIGHT, (255, 90, 230), 3),
        ('front reference', FRONT_SIGHT, (255, 90, 230), 3),
    ]
