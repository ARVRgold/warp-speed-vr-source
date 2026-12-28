"""NIGHTJAR (xbow) gameplay datums in model millimetres (own art: modelScales 1, ReloadScale 1 -> model mm = world mm).
Read from SPEED's code on 2026-12-13 (paths under Assets/Ashfall/Integration/Playable/HandsWeapons/ unless noted):

- SourceCatalog6Definitions.cs:79  SourceRifleDefinition Xbow: capacity 1, semi, 1/.8 s, "sniper", 75/160, range 400 m,
  topFeed, sourceManualControls; stand-in P90 datums at scale .72 (Offer (0,.126,-.340), Insert (0,.0554,-.0996),
  Charging (-.05,.064,.1)). Own art gets scale 1, reloadScale 1 and the Offer / Insert / Charging below (emit_cs);
  XbowStandIn keeps the P90 values while R27WeaponArtGate.StandInArt still lends xbow the p90 art (vec / amr50 pattern).
- R23SourceRifleOwner.cs:110-114  SourceTopFeedGesture: grab within .25 m of Offer, push forward >= .10 m (+z) and be
  within .25 + .02 m of Insert -> inserted; rack: grab within .12 m of ChargingPoint(leftHanded) (x mirrored for left
  hands on a top-feed gun), pull back >= HandlePull .075 m (BoltTravel clamp .09) -> Cycle (Ready).
- R24MagazineClearance.cs:34-58  top feed: offer = seat + forward * min(0, travel.z) + up * max(travel.y,
  body top above the seat - loose bolt bottom below its centre + .035). Body = every "Body/" part (scope included).
- R23HandsWeapons.cs:408-413  the seated Magazine (the loaded bolt) shows only in Ready and NeedsRack; after the shot the
  empty gun ejects (NeedsMagazine) so the bolt on the rail disappears.
- R23HandsWeapons.cs:446  every "Bolt/" part moves back by BoltTravel (0..90 mm): the T-bar cocking slide.
- R27XbowString.cs (new, xbow only)  "StringRest/" shows until the gun is cocked; "StringDrawn/" (the V to the latch)
  is scaled in z about its front (the tip line) by BoltTravel / .09 while cocking and shown whole when Ready.
- R23SourceRifleOwner.cs:21  SupportPoint (0,-.025,.36) for every non-pistol rifle; R24AwpMath.cs:29-43
  R26SniperPosture.Aimed (xbow is sniper family): support held within .25 m of SupportPoint.Z * ReloadScale (.36 m) along
  the bore, gaze . bore >= .90, eye .15..2 m behind the muzzle and within .17 m of the bore line.
  -> the support fist closes on the leather-sleeved fore-end at z 360.
- R23HandsWeapons.ExternalArt.cs:17-47  support glove at SourceSupportPoint(ArtId): own art adds an "xbow" case = SUPPORT,
  roll 0 (horizontal fist under the tiller).
- R23WeaponPoseMath.cs:48-52  grip fit for ArtId "xbow": default contact (0,-.057,-.025), no offset, no pitch.
- R26HandsWeapons.BulletTravel.cs:215-229  the shot leaves from the muzzle transform (sourceMuzzles[36]): the bolt tip.
- R23HandsWeapons.cs:738-753 ViewingSight: no rear/front references for xbow (see DESIGN.md: the spyglass lens is opaque
  tinted glass; references would hide the always-on-top crosshair exactly while the eye looks into the lens).
"""
import numpy as np

SCALE = 1.0
RELOAD_SCALE = 1.0
ORIGIN = (0.0, 0.0, 0.0)
GLOVE = (0.0, -57.0, -25.0)
TOPFEED_REACH, CHARGE_REACH = .25, .12
SEAT_ALLOWANCE = .02
INSERT_PUSH = 100.0                    # the bolt must travel >= .10 m forward (model mm at reload scale 1)
CYCLE, MAX_TRAVEL = 75.0, 90.0
OFFER_GAP = 35.0

# the deck (rail top) and the loaded bolt
DECK_Y = 43.0
SHAFT_R = 4.5
BORE_Y = DECK_Y + SHAFT_R              # 47.5: the bolt's axis
LATCH_Z = 40.0                         # the drawn string sits here, in the bolt's nock
NOCK_Z = 36.0                          # the bolt's rear end (the nock throat at LATCH_Z)
TIP_Z = 545.0                          # the bolt's point
MUZZLE = (0.0, BORE_Y, TIP_Z)
VANE_H = 13.0                          # vane height from the axis (shaft r + 8.5)
LOOM_TOP = 34.0                        # the tiller's top under the rails = the flight groove floor (down vane bottom 34.5)
# bolt bounds: down vane to the two upper vanes at +-60 degrees from up
_MAG_Y = (BORE_Y - VANE_H, BORE_Y + VANE_H * np.cos(np.radians(60)))
MAG_HOME = (0.0, 44.49, (NOCK_Z + TIP_Z) / 2)  # measured bounds centre (vane plates' thickness and bevels lift the top); asserted in build
INSERT = MAG_HOME
OFFER_BACK = 120.0                     # the offered bolt hovers this far behind its seat (top feed: approach from behind)
OFFER_RISE = 136.0                     # replayed by xbow.offer_seat (asserted)
OFFER = (0.0, MAG_HOME[1] + OFFER_RISE, MAG_HOME[2] - OFFER_BACK)

SUPPORT = (0.0, -25.0, 360.0)          # == SourceRifleDefinition.SupportPoint (0,-.025,.36)
SUPPORT_ROLL = 0.0
# where ExternalArt puts the support glove (the fist anchor): 10 mm under SUPPORT so the fist closes round the sleeve belly
# (belly ~31 mm above the anchor, like the AWP); the sniper posture still uses the definition's SupportPoint.
GLOVE_SUPPORT = (0.0, -35.0, 360.0)
# Charging: the T-bar cocking slide's knob on the LEFT flank (ChargingPoint mirrors x for a left-handed player; the bar
# has a knob on each side).
CHARGING = (-47.0, 20.0, 260.0)

# string: tip nocks (rest line) and the latch
STRING_Y = DECK_Y + 1.8
TIP_NOCK = (318.0, STRING_Y, 405.0)    # right tip; left is mirrored
STRING_R = 1.9

# the spyglass scope (no gameplay datum: see the module note); its axis and the eye relief used by the checks
SCOPE_Y = 108.0
SCOPE_Z = (-82.0, 178.0)               # ocular end .. objective end
EYE = (0.0, SCOPE_Y, SCOPE_Z[0] - 90.0)


def reach_ok(point_mm, center_mm, radius_m, scale=RELOAD_SCALE):
    """R23SourceRifleOwner.SourceRifleReach replayed on model mm."""
    x, y, z = (np.asarray(point_mm, float) - np.asarray(center_mm, float)) * .001 * scale
    if x * x + y * y + z * z > .34 ** 2: return False
    x = max(0, abs(x) - .035); z = max(0, z - .04) if z > 0 else z
    reach = min(radius_m + .055, .30); return x * x + y * y + z * z < reach * reach


def charging_point(left_handed):
    """SourceRifleDefinition.ChargingPoint: TopFeed mirrors x for a left-handed player."""
    return (-CHARGING[0], CHARGING[1], CHARGING[2]) if left_handed else CHARGING


def sniper_aimed(eye, gaze, primary, support, muzzle, forward):
    """R26SniperPosture.Aimed replayed (metres in, support held)."""
    eye, gaze, primary, support, muzzle, forward = (np.asarray(v, float) for v in (eye, gaze, primary, support, muzzle, forward))
    if gaze @ forward < .90: return False
    hands = support - primary; reach = hands @ forward; off = hands - forward * (SUPPORT[2] * .001 * RELOAD_SCALE)
    if reach < .10 or off @ off > .25 ** 2: return False
    sight = muzzle - eye; depth = sight @ forward; perp = sight - forward * depth
    return .15 < depth < 2 and perp @ perp <= .17 ** 2


def datum_list():
    return [
        ('grip origin', ORIGIN, (255, 220, 60), 6),
        ('glove', GLOVE, (255, 200, 120), 9),
        ('support', SUPPORT, (120, 255, 120), 10),
        ('support glove', GLOVE_SUPPORT, (60, 200, 60), 7),
        ('charging', CHARGING, (80, 220, 255), 8),
        ('charging @90', (CHARGING[0], CHARGING[1], CHARGING[2] - MAX_TRAVEL), (80, 160, 255), 6),
        ('bolt home / insert', MAG_HOME, (255, 120, 220), 7),
        ('offer', OFFER, (255, 160, 80), 7),
        ('muzzle (bolt tip)', MUZZLE, (255, 255, 255), 6),
        ('latch', (0.0, STRING_Y, LATCH_Z), (255, 90, 90), 5),
        ('tip nock', TIP_NOCK, (255, 90, 230), 5),
        ('eye', EYE, (255, 255, 120), 6),
    ]


def _f(v):
    return ('%.9g' % (v * .001)).replace('e-0', 'e-') + 'f'


def emit_cs():
    """C# literals: SourceCatalog6Definitions.cs (Offer, Insert, Charging) and R23HandsWeapons.cs (magazineHomes,
    sourceMuzzles), ExternalArt support point."""
    v = lambda p: 'new Float3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    u = lambda p: 'new Vector3(%s,%s,%s)' % tuple(_f(c) for c in p)  # noqa: E731
    return dict(offer=v(OFFER), insert=v(INSERT), charging=v(CHARGING), support=v(SUPPORT), glove_support='new Ashfall.Core.Float3(0,%sf,%sf)' % ('%.3g' % (GLOVE_SUPPORT[1] * .001), '%.3g' % (GLOVE_SUPPORT[2] * .001)), magazine_home=u(MAG_HOME), muzzle=u(MUZZLE))


if __name__ == '__main__':
    for k, s in emit_cs().items(): print(k, s)
