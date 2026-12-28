"""Warp Speed M60 visual and interaction datums in model millimetres (model scale 1: model mm = world mm).

Every value is R24M60Definition.cs (Assets/Ashfall/Integration/Playable/HandsWeapons) in metres x 1000 unless noted.
The M60 does not run through R23SourceRifleOwner: R24M60Mechanics.cs (WeaponHandling.M60Gesture) runs a seven-stage
reload and R24M60View.cs moves four nodes: the cover (hinged about x at COVER_HOME), the charging knob (HANDLE_HOME,
pulled back 110 mm), the ammo box (BOX_HOME; offered 315 mm lower) and the eight-round belt (BELT_HOME; slid 80 mm
towards the box until fed). Left-handed players get every node mirrored in x (box and belt by scale -1, the knob by
position only), so the receiver keeps both sides' slots and ports.
"""
import numpy as np

SCALE = RELOAD_SCALE = 1.0          # R23HandsWeapons.cs:50 modelScales[23] (m60) = 1; R24M60Definition.Scale = 1
MUZZLE = (0., 40., 910.)            # R24M60Definition.Muzzle
FLASH = (0., 40., 930.)             # R24M60View.cs:16 flash plane
FOREGRIP = (0., -25., 360.)         # R24M60Definition.Foregrip (support hand on the handguard)
PRIMARY_GRIP = (-.11193297, -85.11693818, -9.40797724)    # R24M60Definition.PrimaryGrip (firing glove)
COVER_HOME = (1.5411414, 19.9894716, 78.53131694)       # cover hinge (the cover node turns about its local x)
COVER_GRAB = (-.3907146, 98.0003095, -296.3777456)       # relative to the hinge, turned with the cover
COVER_OPEN = 1.35                   # radians, R24M60View.Present / R24M60Definition.Grab
BOX_HOME = (-49.31006848, 15.12533089, 49.20581269)     # box node rest (seat)
BOX_OFFER = (BOX_HOME[0], BOX_HOME[1] - 315., BOX_HOME[2])
HANDLE_HOME = (44.8353235, 4.26057515, 91.20431243)     # charging knob node rest
CHARGE_TRAVEL, CHARGE_DONE = 110., 100.                 # R24M60Mechanics.cs M60Gesture NeedsCharge (.11 shown, .10 accepts)
BELT_LATERAL, BELT_DEPTH = -25.4, -25.4
BELT_HOME = (76.2 + BELT_LATERAL, 25.4, -35. + BELT_DEPTH)  # the default skin branch of R24M60View.BeltHome (no z shift)
BELT_FEED = 80.                     # belt slid towards the box (-x) by this until fed
BELT_GRAB = (-62.35352715 + BELT_LATERAL, 53.77213027, 26.18776733 + BELT_DEPTH)
RELOAD_REACH = 105.                 # R24M60View.ReloadReach / M60Gesture .105
SEAT_REACH = 90.                    # HoldingBox: Reach(point, Seat, .09 + MagazineSeatAllowance)
SEAT_ALLOWANCE = 20.                # WeaponHandling.cs:195 MagazineSeatAllowance
BOX_RISE, COVER_PULL, BOX_PULL = 130., 75., 90.
# R26M60BeltPresentation.Stops: the eight rounds' centres in the belt frame (x, y) mm, box end first.
BELT_STOPS = np.array([(-188.2, 9.3), (-169.8, 15.7), (-153.8, 25.4), (-134.2, 31.9), (-112.6, 37.6), (-92.7, 38.9),
                       (-71.4, 37.8), (-50.9, 33.7)])
# m60-main-provenance.json / R24M60View: the in-game iron sight line is the imported sight only (fitted skins);
# the source gun has no optic seat.


def mirror(p, left):
    p = np.asarray(p, float).copy()
    if left: p[0] = -p[0]
    return p


def cover_point(rel, angle):
    """A point given relative to the hinge (cover frame) turned by `angle` radians about +x (Unity Euler x)."""
    x, y, z = rel; c, s = np.cos(angle), np.sin(angle)
    return np.array([COVER_HOME[0] + x, COVER_HOME[1] + y * c - z * s, COVER_HOME[2] + y * s + z * c])


def grab(stage, left=False):
    """R24M60Definition.Grab in model mm."""
    if stage in ('CoverOpen', 'BoxRemoved'):
        p = BOX_HOME if stage == 'CoverOpen' else BOX_OFFER
        return mirror((p[0] - 75, p[1], p[2]), left)
    if stage == 'HoldingBox': return mirror(BOX_HOME, left)
    if stage == 'NeedsFeed': return mirror(BELT_GRAB, left)
    if stage == 'NeedsCharge': return mirror(HANDLE_HOME, left)
    return cover_point(COVER_GRAB, 0 if stage == 'Ready' else COVER_OPEN)


def reach_ok(point, center, radius):
    """WeaponHandling.Reach (the R23SourceRifleOwner rule) with model mm inputs and a radius in mm."""
    offset = (np.asarray(point, float) - center) * .001
    if not np.isfinite(offset).all() or offset @ offset > .34 ** 2:
        return False
    x, y, z = offset
    x = max(0, abs(x) - .035)
    z = max(0, z - .04) if z > 0 else z
    return x * x + y * y + z * z < min(radius * .001 + .055, .30) ** 2


def datum_list():
    return [
        ('firing glove', PRIMARY_GRIP, (255, 200, 120), 7),
        ('foregrip', FOREGRIP, (110, 255, 140), 7),
        ('cover hinge', COVER_HOME, (255, 220, 60), 6),
        ('cover grab', grab('Ready'), (255, 220, 60), 6),
        ('cover grab open', grab('BoxSeated'), (200, 170, 40), 5),
        ('box home', BOX_HOME, (255, 120, 220), 6),
        ('box grab', grab('CoverOpen'), (255, 160, 80), 6),
        ('knob', HANDLE_HOME, (80, 220, 255), 7),
        ('knob pulled', (HANDLE_HOME[0], HANDLE_HOME[1], HANDLE_HOME[2] - CHARGE_TRAVEL), (80, 160, 255), 6),
        ('belt grab', BELT_GRAB, (255, 80, 80), 6),
        ('belt home', BELT_HOME, (255, 120, 120), 4),
        ('muzzle', MUZZLE, (255, 255, 255), 5),
    ]
