"""The DUAL UZIS' gameplay datums in model space (mm), read from SPEED's code on 2026-12-09. The new model must put
the right geometry at each of these. Sources (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/):

- The uzis are a PAIR: R23RoundState.Dual.cs:5 IsDualProfile("uzis"); R24DualView.cs:105-108 loads the same art
  "dual-uzis" once per side (visuals.Load("dual-"+Id, art[side])), so ONE mesh serves both hands. It is mirrored for
  the right hand only for "pop_" skins (R24DualView.ReadHandedSkin / OrientArt; R243WeaponArtCopy.BindRightHand), so a
  painted skin is drawn UNMIRRORED in both hands: both flanks are seen, the left gun shows its right flank to the
  shooter's centre line and vice versa. The paint must work on both flanks.
- R26WeaponSkins.cs:83 art "dual-uzis" -> profile "uzis"; index.json row uzis: arts dual-uzis parts #0 Body,
  #1 Magazine, offsets 0. No Bolt part: the dual uzis are never racked.
- R24DualOwner.cs:25-28 R24DualDefinition("uzis"): Scale .65436 (= modelScales[24], R23HandsWeapons.cs:50),
  Automatic, Muzzle (0, .045, .46) model units, SpinPivot (0, -.057, -.025).
- R24DualView.cs:74-82 models[side] scaled .65436; spin node at SpinPivot, art at -SpinPivot under it, so the art's
  vertices are model space. muzzle node at Muzzle; the flash anchor at (0, .045, .465).
- Reload: R24DualView.cs:132 the "up flick": the spin node turns the WHOLE art one full turn (-360 deg about x) round
  SpinPivot in .36 s; the magazine stays seated (dual-uzis-provenance.json "variant"). Nothing moves relative to the
  gun, so there is no bolt and no loose magazine. The blue UP-flick cue (Arrow, R24DualView.cs:192-204) is parented
  to the art at (90, 70, 100) model mm, a 9 x 90 mm bar: the right flank must stay well inside x 90.
- R24DualView.cs:150-154 TryReadGloveContact: glove at SpinPivot + (0, 0, -.0127)/Scale model units =
  (0, -57, -44.41) mm, no pitch (Automatic); the glove art rotation is the tracked grip's (pose 0, the rifle fist,
  R23GlovePoseRules: index closure .54). R26RemoteAvatar.Presentation.cs:73 replays the same contact for remote players.
- NeutralGripOffset (R24DualView.cs:36-43) with ActiveScaleMultiplier = 1 (R242ImportedWeaponSkins.cs:13) is zero:
  the tracked grip is the model origin.
- Laser and reticle (R24DualView Laser, PresentReticle) start at the shot origin = the muzzle; drawn by code.
- The magazine: R23HandsWeapons.cs:25 magazineHomes[24] = zero (unused for duals). The source magazine's bounds centre
  is (-2.98, -117.13, -8.66) mm (read from dual-uzis.meshbin); we keep the new magazine's centre on the source's
  axis anyway (pickups and copies draw slot #1 where the source had it).
"""
import numpy as np

MODEL = 'dual-uzis'
PROFILE = 'uzis'
SCALE = .65436
RELOAD_SCALE = 1.0
ORIGIN_GRIP = (0.0, 0.0, 0.0)
SPIN_PIVOT = (0.0, -57.0, -25.0)
GLOVE = (0.0, -57.0, -25.0 - 12.7 / SCALE)        # (0, -57, -44.41)
MUZZLE = (0.0, 45.0, 460.0)
FLASH = (0.0, 45.0, 465.0)
BORE_Y = 45.0
ARROW = dict(x=90.0, y=(70.0, 160.0), z=100.0, hw=4.5)  # the up-flick cue bar beside the right flank
SRC_MAG_CENTER = (-2.984, -117.125, -8.656)


def datum_list():
    """For common.overlay_datums: (label, point mm, colour, radius mm or box half sizes)."""
    a = ARROW
    return [
        ('grip (origin)', ORIGIN_GRIP, (255, 220, 60), 8),
        ('spin pivot', SPIN_PIVOT, (200, 140, 255), 6),
        ('glove', GLOVE, (255, 200, 120), 10),
        ('src mag centre', SRC_MAG_CENTER, (255, 120, 220), 8),
        ('muzzle', MUZZLE, (255, 255, 255), 6),
        ('flick cue', (a['x'], sum(a['y']) / 2, a['z']), (80, 160, 255), (a['hw'], (a['y'][1] - a['y'][0]) / 2, 3.0)),
    ]


def spin_clear(P_mm, hand_radius=60.0):
    """The up flick turns the gun about x through SPIN_PIVOT: returns the largest radius any point sweeps (mm)."""
    P = np.asarray(P_mm, float); d = P[:, 1:] - np.array(SPIN_PIVOT[1:]); return float(np.sqrt((d ** 2).sum(1)).max())
