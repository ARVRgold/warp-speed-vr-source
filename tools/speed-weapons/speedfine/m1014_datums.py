"""The M1014's gameplay datums in model space (mm), read from SPEED's code on 2026-12-10. The new model must put the
right geometry at each of these. Sources (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/ unless noted):

- R23M1014Owner.cs:9-12  R23M1014Definition: capacity 6, 8 pellets, ModelScale 1; Muzzle (0, .081, .77),
  Offer (0, -.25, .14), Socket (0, -.10, .14), Handle (.06, .045, .10), Foregrip (0, -.025, .36).
- R23HandsWeapons.cs:50  modelScales[6] (m1014) = 1; m1014-fit.json modelScale 1: model mm = weapon mm.
- R23M1014Mechanics.cs:62-75  M1014Gesture (the reload, not shell-by-shell): the game needs a six-shell PACK.
  NeedsMagazine: grip within .115 of Offer, lift the hand >= .10 and reach Socket (.11) -> all shells load at once
  (Grab + Insert). NeedsRack: grip within .115 of Handle, pull back along -z: BoltTravel = clamp(pull, 0, .10),
  cycles at pull >= .085. Left-handed: Handle x mirrored (-.06).
- R23M1014View.cs:22,58-62  "M1014 source moving bolt" node at Handle carries art m1014-bolt (slot m1014-bolt#0,
  index offset (.06, .045, .10)); it moves back by BoltTravel plus, after each shot, a carrier kick of up to .038
  (sin pulse over .095 s); for a left-handed player the node goes to x = -.06 with localScale x = -1 (mirrored).
  The pack (m1014-pack art, NOT skinned) is drawn at Offer while NeedsMagazine; it is a vertical column of six
  shells, x +-14.8, y +-102.3, z 0..60 in its own frame, so at the Socket its top reaches model y 2 at z 140..200:
  that is where the loading port under the receiver must be.
- R23HandsWeapons.cs:351-353  R23ReflexOptic.Initialize(1, muzzle, .139): a generated reflex housing at
  (0, .139, .10), scale 1: base box x +-33.6, y 99.25..111.25, z 80..148; foot box x +-17, y 91.25..99.25,
  z 88..140; window 55 x 49.5 mm centred (0, 139, 96). The skin sets no imported window, so this housing is always on.
- R23WeaponPoseMath.cs:49-50  grip fit: contact (0, -.057, -.025) + PhysicalOffset (0, .0381, -.0381) / 1 ->
  glove contact (0, -18.9, -63.1) mm, no pitch. R242ImportedWeaponSkins.cs:20 PrimaryGripDelta(m1014) = 0.
- R23HandsWeapons.ExternalArt.cs:28 + R23M1014Owner.cs:12  support glove art at Foregrip (0, -25, 360): the support
  fist is drawn closed round a horizontal fore-end there (R23TrackedGripPose.SupportArtRotation).
- R26WeaponSkins.cs:80  arts m1014 (Body.0..Body.6 = slots m1014#0..#6) and m1014-bolt (Bolt.0 = m1014-bolt#0).
- index.json m1014 row: m1014-bolt#0 offset (.06, .045, .10); m1014#0..6 offset 0.
- m1014-fit.json: muzzle (0, .045, .77) [stale; the code uses Definition.Muzzle y .081], handlePullThreshold .085,
  loadUpThreshold .1, shotVisualCarrierTravel .038.
"""
import numpy as np

SCALE = 1.0
RELOAD_SCALE = 1.0
ORIGIN_GRIP = (0.0, 0.0, 0.0)
GLOVE = (0.0, -57.0 + 38.1, -25.0 - 38.1)      # (0, -18.9, -63.1)
HANDLE = (60.0, 45.0, 100.0)                   # R23M1014Definition.Handle: grab point, bolt node rest
CHARGING = HANDLE
BOLT_TRAVEL_MAX = 100.0                        # clamp .10
BOLT_CYCLE = 85.0                              # pull >= .085 cycles
SHOT_KICK = 38.0                               # carrier kick after a shot (Ready only)
OFFER = (0.0, -250.0, 140.0)
SOCKET = (0.0, -100.0, 140.0)
PACK = dict(x=14.8, y=102.3, z=(0.0, 60.0))   # pack half sizes / z span in its own frame (drawn at Offer)
SUPPORT = (0.0, -25.0, 360.0)
MUZZLE = (0.0, 81.0, 770.0)
BORE_Y = 81.0
OPTIC_BASE = dict(y=(99.25, 111.25), z=(80.0, 148.0), x=33.6)
OPTIC_FOOT = dict(y=(91.25, 99.25), z=(88.0, 140.0), x=17.0)
OPTIC_WINDOW = dict(c=(0.0, 139.0, 96.0), w=55.0, h=49.5)


def pack_at_socket():
    """Model-space box of the shell pack when the hand is at the Socket (y lo/hi, z lo/hi)."""
    return dict(x=(-PACK['x'], PACK['x']), y=(SOCKET[1] - PACK['y'], SOCKET[1] + PACK['y']), z=(SOCKET[2] + PACK['z'][0], SOCKET[2] + PACK['z'][1]))


def datum_list():
    """For common.overlay_datums: (label, point mm, colour, radius mm or box half sizes)."""
    ob, of = OPTIC_BASE, OPTIC_FOOT; pk = pack_at_socket()
    return [
        ('grip (origin)', ORIGIN_GRIP, (255, 220, 60), 8),
        ('glove', GLOVE, (255, 200, 120), 10),
        ('handle', HANDLE, (80, 220, 255), 9),
        ('handle @100', (HANDLE[0], HANDLE[1], HANDLE[2] - BOLT_TRAVEL_MAX), (80, 160, 255), 7),
        ('socket', SOCKET, (255, 80, 80), 8),
        ('offer', OFFER, (255, 160, 80), 8),
        ('pack @socket', (0, sum(pk['y']) / 2, sum(pk['z']) / 2), (255, 120, 220), (PACK['x'], PACK['y'], 30.0)),
        ('support', SUPPORT, (120, 255, 120), 10),
        ('muzzle', MUZZLE, (255, 255, 255), 6),
        ('optic base', (0, sum(ob['y']) / 2, sum(ob['z']) / 2), (200, 200, 200), (ob['x'], (ob['y'][1] - ob['y'][0]) / 2, (ob['z'][1] - ob['z'][0]) / 2)),
        ('optic foot', (0, sum(of['y']) / 2, sum(of['z']) / 2), (160, 160, 160), (of['x'], (of['y'][1] - of['y'][0]) / 2, (of['z'][1] - of['z'][0]) / 2)),
    ]


def reach_ok(point_mm, center_mm, radius_m, scale=SCALE):
    """WeaponHandling.SourceRifleReach / Reach replayed (model metres, scale 1): is a support-hand point accepted?"""
    x, y, z = (np.asarray(point_mm, float) - np.asarray(center_mm, float)) * .001 * scale
    if x * x + y * y + z * z > .34 ** 2: return False
    x = max(0, abs(x) - .035); z = max(0, z - .04) if z > 0 else z
    reach = min(radius_m + .055, .30); return x * x + y * y + z * z < reach * reach
