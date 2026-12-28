"""The AWP's gameplay datums in model space (mm), read from SPEED's code on 2026-12-09. The new model must put the
right geometry at each of these. Sources (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/):

- R24AwpOwner.cs:7  R24AwpDefinition: Muzzle (0, .047, 1.01), Bolt (.072, .045, .07), Offer (0, -.1764, .10611),
  Insert (0, -.18, .10611), Foregrip (0, -.025, .36), MagazineHome (.000249, -.012803, .10611). Scale 1.
- R23HandsWeapons.cs:50  modelScales[22] (awp) = 1; reload scale 1 (awp-fit.json): model mm = weapon mm.
- R24AwpMechanics.cs AwpGesture/AwpBoltReach: the bolt is grabbed inside an ellipsoid round Bolt (x .24, y .20,
  z .30 forward / .22 back, bound .42); BoltTravel = clamp(pull, 0, .115); the action cycles at pull >= .115.
- R24AwpView.cs:16,25  every renderer named "Bolt/..." (slot awp#3) moves back by BoltTravel along -z (translation
  only; the source handle does not turn). The charge arrow sits at Bolt + (25, 25, 0) mm.
- R24AwpView.cs:16  magazines (slot awp#2) are copied into the offered and held magazines, placed at -MagazineHome;
  R26WeaponSkins.Apply (LooseMagazine) re-centres a skin magazine on its own mesh bounds centre, and
  R24MagazineClearance.Seat seats it by that centre: the skin magazine's bounds centre must be the home.
  Insert arrow at (-45, -280, home z).
- R23WeaponPoseMath.cs:49-50  grip fit: contact (0, -.057, -.025) + PhysicalOffset (0, 0, -.0381) / 1 ->
  glove contact (0, -57, -63.1) mm, no pitch. R242ImportedWeaponSkins.cs:20 PrimaryGripDelta(awp) = 0.
- R23HandsWeapons.ExternalArt.cs:37 + R23SourceRifleOwner.cs:21  support glove art at SupportPoint (0, -25, 360):
  the support fist is drawn closed round a horizontal fore-end there (R23TrackedGripPose.SupportArtRotation).
- R24AwpScope.cs:140-235  the scope picture is a head-locked overlay (0.45 m in front of the head) fed by a camera on
  the calibrated muzzle pose (Muzzle, pitched 2.5 deg). It reads no model geometry. R24AwpMath R26SniperPosture.Aimed:
  muzzle-to-eye depth .15..2 m, perpendicular <= .17 m.
- R26ScopeGlint.cs:18  remote players see a glint quad at model (0, 109, 290) mm "in front of the objective rim":
  the objective bell's front must stay at about z 289 round a y ~109 axis.
- awp.json parts: Body (#0), Body (#1), Magazine (#2), Bolt (#3); awp-chamber.json: SourceRetainedBrassChamber
  (static, kept in the model frame).
- awp-fit.json: muzzle (0, 47, 1010); bore y 47; insertionTravel .06.
"""
import numpy as np

SCALE = 1.0
RELOAD_SCALE = 1.0
ORIGIN_GRIP = (0.0, 0.0, 0.0)
GLOVE = (0.0, -57.0, -25.0 - 38.1)            # (0, -57, -63.1)
BOLT_HANDLE = (72.0, 45.0, 70.0)              # R24AwpDefinition.Bolt: the grab point (bolt knob)
CHARGING = BOLT_HANDLE
BOLT_TRAVEL_MAX = 115.0                       # model mm (clamp .115)
BOLT_CYCLE = 115.0
MAG_HOME = (.2487175740, -12.80274673, 106.1082762)
INSERT = (0.0, -180.0, 106.1082762)
OFFER = (0.0, -176.4, 106.1082762)
SUPPORT = (0.0, -25.0, 360.0)                 # support glove art (horizontal fore-end)
MUZZLE = (0.0, 47.0, 1010.0)
BORE_Y = 47.0
GLINT = (0.0, 109.0, 290.0)                   # remote scope glint: in front of the objective rim

# Source scope (measured from the source art in the survey; the new scope keeps these stations)
SCOPE_AXIS_Y = 109.0


def datum_list():
    """For common.overlay_datums: (label, point mm, colour, radius mm or box half sizes)."""
    return [
        ('grip (origin)', ORIGIN_GRIP, (255, 220, 60), 8),
        ('glove', GLOVE, (255, 200, 120), 10),
        ('bolt knob', BOLT_HANDLE, (80, 220, 255), 9),
        ('knob @115', (BOLT_HANDLE[0], BOLT_HANDLE[1], BOLT_HANDLE[2] - BOLT_TRAVEL_MAX), (80, 160, 255), 7),
        ('mag home', MAG_HOME, (255, 120, 220), 8),
        ('insert', INSERT, (255, 80, 80), 8),
        ('offer', OFFER, (255, 160, 80), 8),
        ('support', SUPPORT, (120, 255, 120), 10),
        ('muzzle', MUZZLE, (255, 255, 255), 6),
        ('glint', GLINT, (255, 90, 230), 6),
    ]


def bolt_reach_ok(point_mm):
    """WeaponHandling.AwpBoltReach replayed (model metres, scale 1)."""
    x, y, z = (np.asarray(point_mm, float) - np.asarray(BOLT_HANDLE, float)) * .001
    if x * x + y * y + z * z > .42 ** 2: return False
    return x * x / .24 ** 2 + y * y / .20 ** 2 + z * z / (.30 if z > 0 else .22) ** 2 <= 1
