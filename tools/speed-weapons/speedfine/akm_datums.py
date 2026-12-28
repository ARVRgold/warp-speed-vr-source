"""The AKM's gameplay datums in model space (mm), read from SPEED's code on 2026-12-10. The new model must put the
right geometry at each of these. Sources (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/):

- R23SourceRifleOwner.cs:29  SourceRifleDefinition.Akm = ("akm", 20 rounds, auto 1/11 s, scale .945,
  Offer (0, -.278, .20337826), Insert (0, -.0897345, .20337826), Charging (.03773216, .06181725, .21453953),
  offerReach .14, insertReach .105, handleReach .10, handlePull .057, sourceManualControls). ReloadScale = .945.
- R23SourceRifleOwner.cs:94,117  AkmMagazineInSeat: the hand (model space) rises >= .045 / .945 above the grab and
  sits inside y -.065..+.12, ellipse x .105 / z .13 (world) round Insert: "the hand holds the middle of the curved
  magazine while its upper end enters the receiver". The game slides the magazine straight in; there is no rock.
- R23SourceRifleOwner.cs:96-98  rack: grab within HandleReach of the knob, BoltTravel = clamp(pull, 0, .09) model
  metres, cycle at pull >= .057. R23HandsWeapons.cs:427: every "Bolt/" renderer (slot akm#2) moves back by
  BoltTravel along model -z (translation only).
- R23HandsWeapons.ReloadClaims.cs:9-32  R243AkmChargeGrip: the charge grip is the mean of the akm#2 Bolt mesh
  vertices within 9 mm (model x) of its outermost lateral vertex: the knob must be the most lateral part of the
  bolt mesh by a clear margin. The support glove is drawn there; the rack reach is measured from it
  (ReloadClaims.cs:72), so the reach test passes for any knob position.
- R23HandsWeapons.cs:25  magazineHomes[1] = (0, -.0897345, .20337826) = Insert. The offered / held magazine is
  drawn with this point at the hand; R26WeaponSkins.Apply re-centres a skin magazine on its mesh bounds centre and
  R24MagazineClearance.Seat seats it by that centre: the skin magazine's bounds centre must be the home.
- R23HandsWeapons.cs:50  modelScales[1] (akm) = .945.  R23HandsWeapons.cs:51 sourceMuzzles[1] = (0, .045, .76).
- R23WeaponPoseMath.cs:49-50  grip fit: contact (0, -.057, -.025) + PhysicalOffset (0, 0, -.0127) / .945 ->
  glove contact (0, -57, -38.4) mm, no pitch. R242ImportedWeaponSkins.cs:20 PrimaryGripDelta(akm) = 0.
- R23HandsWeapons.ExternalArt.cs:25,45  support glove art at (0, .010, .26), fist rolled 68 deg round the fore-end.
- R23ReflexOptic.cs:92-100 InitializeAkRings (R23HandsWeapons.cs:383): the game floats its own sight: a luminous
  rear ring r 16 at (0, 161, 12.5), a forward ring r 10.1 at (0, ~160.6, 310) and a red bead r 2.2 at
  (0, 160.15, 605) mm, all in model space. Nothing on the gun may cross the line rear ring -> bead.
- akm.json parts: Body (#0), Magazine (#1), Bolt (#2); index offsets all zero.
"""
import numpy as np

SCALE = .945
RELOAD_SCALE = .945
ORIGIN_GRIP = (0.0, 0.0, 0.0)
GLOVE = (0.0, -57.0, -25.0 - 12.7 / SCALE)      # (0, -57, -38.4)
CHARGING = (37.73216, 61.81725, 214.53953)      # source knob (reference only; the game uses the skin's own knob)
BOLT_TRAVEL_MAX = 90.0
BOLT_CYCLE = 57.0
MAG_HOME = (0.0, -89.7345, 203.37826)
INSERT = MAG_HOME
OFFER = (0.0, -278.0, 203.37826)
SUPPORT = (0.0, 10.0, 260.0)
MUZZLE = (0.0, 45.0, 760.0)
BORE_Y = 45.0
RING_REAR = (0.0, 161.0, 12.5)
RING_REAR_R = 16.0
FRONT_BEAD = (0.0, 161.0 + (45.0 - 161.0) * (605 - 15) / (80760 - 15), 605.0)
RING_MID = (0.0, (RING_REAR[1] + FRONT_BEAD[1]) / 2, 310.0)
RING_MID_R = 10.1


def datum_list():
    """For common.overlay_datums: (label, point mm, colour, radius mm or box half sizes)."""
    return [
        ('grip (origin)', ORIGIN_GRIP, (255, 220, 60), 8),
        ('glove', GLOVE, (255, 200, 120), 10),
        ('charging (src)', CHARGING, (80, 220, 255), 8),
        ('charging @90', (CHARGING[0], CHARGING[1], CHARGING[2] - BOLT_TRAVEL_MAX), (80, 160, 255), 6),
        ('mag home', MAG_HOME, (255, 120, 220), 8),
        ('offer', OFFER, (255, 160, 80), 8),
        ('support', SUPPORT, (120, 255, 120), 10),
        ('muzzle', MUZZLE, (255, 255, 255), 6),
        ('rear ring', RING_REAR, (255, 60, 220), RING_REAR_R),
        ('mid ring', RING_MID, (255, 60, 220), RING_MID_R),
        ('bead', FRONT_BEAD, (255, 40, 40), 2.2),
    ]


def reach_ok(point_mm, center_mm, radius_m, scale=RELOAD_SCALE):
    """SourceRifleOwner.SourceRifleReach replayed: is a support-hand point (model mm) accepted for this datum?"""
    x, y, z = (np.asarray(point_mm, float) - np.asarray(center_mm, float)) * .001 * scale
    if x * x + y * y + z * z > .34 ** 2: return False
    x = max(0, abs(x) - .035); z = max(0, z - .04) if z > 0 else z
    reach = min(radius_m + .055, .30); return x * x + y * y + z * z < reach * reach


def mag_in_seat(hand_mm):
    """WeaponHandling.AkmMagazineInSeat replayed (hand in model mm)."""
    x, y, z = (np.asarray(hand_mm, float) - np.asarray(INSERT, float)) * .001 * RELOAD_SCALE
    return -.065 <= y <= .12 and x * x / .105 ** 2 + z * z / .13 ** 2 <= 1


def knob_of(P_mm):
    """R243AkmChargeGrip replayed on bolt-slot vertices (model mm): mean of the vertices within 9 mm of the outermost x."""
    P = np.asarray(P_mm, float); outer = P[np.argmax(np.abs(P[:, 0])), 0]
    sel = P[np.abs(P[:, 0] - outer) < 9.0]; return sel.mean(0), len(sel)
