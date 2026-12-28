"""The S85's gameplay datums in model space (mm), read from SPEED's code on 2026-12-10. The new model must put the
right geometry at each of these. Sources (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/ unless noted):

- SourceCatalog5Definitions.cs:23  S85 = SourceRifleDefinition("s85", capacity 5, scale 1.12,
  Offer (0, -.278 + .1524/1.12, .13077), Insert (0, -.18, .13077), Charging (.010087, .054078, .18385),
  boltAction, s85Insertion, sourceManualControls). ReloadScale defaults to the scale (R23SourceRifleOwner.cs:21):
  reload points are model metres; the model is drawn at 1.12 (world = model x 1.12).
- R23SourceRifleOwner.cs:99/114  NeedsRack: grab within SourceRifleReach(Charging, HandleReach .18) (R23SourceRifleOwner.cs:124:
  x slack .035, forward slack .04, radius min(.18 + .055, .30) in reload units); BoltTravel = clamp(pull, 0, .09); the
  action cycles at pull >= HandlePull .075. R23HandsWeapons.cs:427: every "Bolt" renderer (slots s85#14, s85#15) moves
  by (0, 0, -BoltTravel) in model units -> 0..90 model mm straight back, cycle at 75. No turn.
- R23SourceRifleOwner.cs:109  SourceS85Insertion: the held round counts as inserted when it is 45..400 mm (world) above the
  Offer point and within .16 + .02 (world) of its axis: top loading through the open action.
- s85-fit.json magazineHome (0, -25.063, 130.771) mm: slot s85#13 ("Magazine") is the loose round. R26WeaponSkins.Apply
  (LooseMagazine) holds a skin magazine by its own mesh bounds centre; R23HandsWeapons.SeatedMagazineVisible hides the
  seated copy for every skin but luthier/pop_*, so a new skin's seated round is hidden locally; remote copies may still
  draw it, so it sits inside the stock.
- R23WeaponPoseMath.cs:49-51  grip fit: contact (0, -.057, -.025) + PhysicalOffset (0, .0762, -.0508)/1.12, pitch 35 deg;
  R242ImportedWeaponSkins.cs:22 PrimaryGripDelta(s85) = (0, -.0381, -.0254)/1.12 is added to the glove contact
  (R23HandsWeapons.ExternalArt.cs:14) -> glove contact (0, -22.98, -93.04) mm, pitched 35 deg.
- R23HandsWeapons.ExternalArt.cs:26,45  support glove art at (0, -.002, .21) with a 68 deg roll: a horizontal fist round
  the fore-end at z 210.
- SourceCatalog5Optics.cs:33-41  the game draws its own floating ring-dot sight (URP unlit, layer 18) as a child of the model:
  assembly at y -12.7/1.12 mm; rear ring r 16 at (0, 126.07, 12.5), front ring r 10.1 at z 310 between, red dot r 2.2 at
  (0, 125.48, 605), all before the assembly offset. This is the S85's sight ("scope"): it reads no model geometry, and the
  model must stay clear of the sight line (R23ReflexOptic.Bind keeps the rings at home: ActiveImportedWindow is false).
- s85-fit.json muzzle (0, .045, .76); s85.json parts: Body #0..#12, Magazine #13, Bolt #14, Bolt #15.
"""
import numpy as np

SCALE = 1.12
RELOAD_SCALE = 1.12
ORIGIN_GRIP = (0.0, 0.0, 0.0)
_native = np.array([0, -57.0, -25.0]) + np.array([0, 76.2, -50.8]) / 1.12
_delta = np.array([0, -38.1, -25.4]) / 1.12
GLOVE = tuple(np.round(_native + _delta, 3))         # (0, -22.982, -93.036)
GLOVE_PITCH = 35.0
GRIP_ROOT = tuple(np.round(_delta, 3))               # tracked grip point on the model (PrimaryGripDelta)
CHARGING = (10.0866, 54.0779, 183.8501)
BOLT_TRAVEL_MAX = 90.0
BOLT_CYCLE = 75.0
MAG_HOME = (0.0, -25.0628, 130.7707)
OFFER = (0.0, -141.9286, 130.7707)
INSERT = (0.0, -180.0, 130.7707)
LOAD_TARGET = (0.0, OFFER[1] + 200.0 / 1.12, 130.7707)   # ReloadGuide: 200 mm (world) above the offer -> y 36.6
SUPPORT = (0.0, -2.0, 210.0)
MUZZLE = (0.0, 45.0, 760.0)
BORE_Y = 45.0

_ASSY = -12.7 / 1.12
_rear = 135.0 - 10.0 / 1.12
_front = _rear + (45.0 - _rear) * ((.605 - .015) / (80.76 - .015))
REAR_RING = (0.0, _rear + _ASSY, 12.5)          # r 16
FRONT_RING = (0.0, (_rear + _front) / 2 + _ASSY, 310.0)   # r 10.1
FRONT_DOT = (0.0, _front + _ASSY, 605.0)        # r 2.2
REAR_RING_R, FRONT_RING_R = 16.0, 10.1


def datum_list():
    """For common.overlay_datums: (label, point mm, colour, radius mm or box half sizes)."""
    return [
        ('grip root', GRIP_ROOT, (255, 220, 60), 6),
        ('glove', GLOVE, (255, 200, 120), 10),
        ('charging', CHARGING, (80, 220, 255), 9),
        ('charging @90', (CHARGING[0], CHARGING[1], CHARGING[2] - BOLT_TRAVEL_MAX), (80, 160, 255), 7),
        ('mag home', MAG_HOME, (255, 120, 220), 8),
        ('insert', INSERT, (255, 80, 80), 8),
        ('offer', OFFER, (255, 160, 80), 8),
        ('load target', LOAD_TARGET, (255, 80, 160), 6),
        ('support', SUPPORT, (120, 255, 120), 10),
        ('muzzle', MUZZLE, (255, 255, 255), 6),
        ('rear ring', REAR_RING, (255, 60, 230), REAR_RING_R),
        ('front ring', FRONT_RING, (255, 60, 230), FRONT_RING_R),
        ('front dot', FRONT_DOT, (255, 40, 40), 3),
    ]


def reach_ok(point_mm, center=CHARGING, radius=.18):
    """R23SourceRifleOwner.SourceRifleReach replayed (model mm in, reload scale 1.12)."""
    x, y, z = (np.asarray(point_mm, float) - np.asarray(center, float)) * .001 * RELOAD_SCALE
    if x * x + y * y + z * z > .34 ** 2: return False
    x = max(0, abs(x) - .035); z = max(0, z - .04) if z > 0 else z
    r = min(radius + .055, .30); return x * x + y * y + z * z < r * r


def sight_line_y(z):
    """Height of the line from the rear ring centre to the front dot at z (mm)."""
    t = (np.asarray(z, float) - REAR_RING[2]) / (FRONT_DOT[2] - REAR_RING[2])
    return REAR_RING[1] + t * (FRONT_DOT[1] - REAR_RING[1])
