"""Warp Speed SMAW visual and interaction datums in model millimetres (model scale 1.6, reload scale = model scale).

Sources (all under Assets/Ashfall):
- Integration/Playable/HandsWeapons/R24SmawRuntime.cs:21-24  ModelScale, SourceMuzzle, Grip, ModelOffset, Insert, Offer, RearOffer
- Modules/WeaponHandling/SourceExplosiveMechanics.cs:124-138  grab reach .18 m world around Offer/RearOffer; push-in window
  z in [.83-.08, .96+.035] model m, radial <= .14 model m from the bore axis (y .045); tube mouth z .83
- Integration/Playable/HandsWeapons/R23WeaponPoseMath.cs:49-50  glove contact = Grip + (0, .04445, -.00635) / ModelScale
- Integration/Playable/HandsWeapons/R24VRSmaw.cs:31  offered rocket is a child of the model (round scale 1): smaw-round
  mesh in model mm (ogive radius 43, body radius 32, z -132.5..210 about the offer point)
- Integration/Playable/HandsWeapons/R27ReloadArrows.cs:234  cue arrow beside the rocket, pushed back into the tube mouth
- StreamingAssets/PlayableR23/HandsWeapons/smaw-fit.json (same numbers)
"""
import numpy as np

SCALE = RELOAD_SCALE = 1.6
MUZZLE = (0., 45., 850.)
BORE_Y = 45.
MOUTH_Z = 830.
INSERT = (0., 45., 960.)
OFFER = (0., 45., 1150. - 304.8 / SCALE)          # 959.5
REAR_OFFER = (0., 45., OFFER[2] - 60. / SCALE)     # 922.0
GRIP = (0., -105., 550. - 25.4 / SCALE)            # 534.125
GLOVE = (0., GRIP[1] + 44.45 / SCALE, GRIP[2] - 6.35 / SCALE)
GRAB_REACH = .18                                   # world m
PUSH_Z = (830. - 80., 960. + 35.)                  # model mm window for the push-in
PUSH_RADIAL = 140.
ROCKET_R = 43.                                     # widest part of the offered rocket (ogive), model mm
ROCKET_Z = (-132.5, 210.)                          # rocket extent about the offer point
BORE_CLEAR = 47.                                   # nothing of ours inside this radius in front of z 700


def reach_ok(point, center, radius=GRAB_REACH):
    """SourceExplosiveMechanics.Reach replayed as a plain world-metre sphere test (model mm in)."""
    d = (np.asarray(point, float) - np.asarray(center, float)) * .001 * SCALE
    return float(d @ d) <= radius * radius


def datum_list():
    return [
        ('grip', GRIP, (255, 220, 60), 6),
        ('glove contact', GLOVE, (255, 200, 120), 7),
        ('muzzle', MUZZLE, (255, 255, 255), 6),
        ('tube mouth', (0., BORE_Y, MOUTH_Z), (255, 90, 90), ROCKET_R),
        ('insert', INSERT, (255, 80, 80), 6),
        ('offer', OFFER, (255, 160, 80), 6),
        ('rear offer', REAR_OFFER, (255, 160, 80), 4),
    ]
