"""RECORD SLINGER (Warp Speed 0.4.0, lane W): a suitcase record player that learned to spit. The platter turns under its owner's nose, a woodpecker does the needle's job,
two meters look back at you with their needles, and at the other end is a frog's face with a record for a tongue.
Origin: middle of the grip, +Z is where it throws. python slinger.py [--draft] [--look] (never --install); files go to v040/weapons/slinger, pit2gun.py turns them into game art."""
import sys
sys.path.insert(0, '/home/you/ashfall/speed/tools/speed-pit/props'); assert '--install' not in sys.argv, 'pit2gun.py installs this one'
import _prop
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np
_prop.SHOW = '/home/you/ashfall/campaign/speed/v040/weapons'

f = Prop('slinger', 'RECORD SLINGER', kind='hand', floor=0, size=.50, height=.50, radius=.22, light=(-.42, .66, -.62), pen=.0014, accent='#ff7a2a', outline=.65, pitch=5.5, open_=.85,
         show=dict(eye=dict(fov=60, target=(.12, -.10, .55), at=(.17, -.20, .40), deg=(14, -6, 0)), close=dict(yaw=205, pitch=32, zoom=1.7, at=(0, .08, .10)), more=[dict(yaw=22, pitch=14, zoom=1.6, at=(0, .05, .20)), dict(yaw=270, pitch=12, zoom=1.25), dict(yaw=90, pitch=12, zoom=1.25), dict(yaw=200, pitch=62, zoom=1.3), dict(yaw=300, pitch=-30, zoom=1.25)]))
Z = dict(axis=(0, 0, 1)); to = lambda m: m.at(deg=(0, 90, 0)); PZ, SZ = .138, .150                                                  # noqa: E731    middle of the platter, of the stack
f.bone('root', None, (0, 0, 0)); f.bone('platter', 'root', (0, .100, PZ)); f.bone('fader', 'root', (-.108, .071, .215)); f.bone('stack', 'root', (0, .019, SZ)); f.still()

# ---- the suitcase: two halves, piping between them, brass corners, a snout at the front
f.add('case', rounded((.190, .042, .232), .013, at=(0, .071, .151)), 'case', 'root', line=.9, dens=1.1)
f.add('piping', rounded((.1955, .0060, .2375), .0029, at=(0, .0800, .151)), 'cream', 'root', line=.5, contact=.5)
f.add('corner', [rounded((.027, .0465, .027), .009, at=(s * .0850, .071, z)) for s in (-1, 1) for z in (.0480,)], 'brass', 'root', line=.6, contact=.4)
f.add('latch', [rounded((.022, .020, .006), .002, at=(s * .055, .0790, .0330)) for s in (-1, 1)], 'brass', 'root', line=.5, contact=.4)
f.add('tires', same([turned([(0, -.024), (.0100, -.024), (.0170, -.019), (.0175, 0), (.0170, .019), (.0100, .024), (0, .024)], 16, at=(s * .0860, .0730, .2560)) for s in (-1, 1)]), 'tire', 'root', line=.7, contact=.5)
f.add('hubs', same([turned([(0, .020), (.0085, .020), (.0095, .0270), (.0050, .0300), (0, .0300)], 10, at=(s * .0860, .0730, .2560)) for s in (-1, 1)]), 'brass', 'root', line=.5, contact=.4)
# ---- its face, for everybody else
f.add('throat', rounded((.140, .034, .030), .012, at=(0, .0720, .2640)), 'dark', 'root', line=.4)
w = np.linspace(0, TAU, 29)[:-1]; f.add('lips', pipe(np.stack([np.sign(np.sin(w)) * np.abs(np.sin(w)) ** .8 * .0720, .0720 + np.cos(w) * (.0225 - .0060 * np.cos(2 * w)) + .0060 * np.sin(w) ** 2, .2780 - .0100 * np.sin(w) ** 2], 1), .0092, 8, 29, closed=True, up=(0, 0, 1)), 'lip', 'root', line=.8, wobble=.2)
f.add('teethU', teeth([(-.0600, .0900, .2760), (-.0300, .0880, .2820), (0, .0875, .2840), (.0300, .0880, .2820), (.0600, .0900, .2760)], 9, [.010, .015, .012, .017, .012, .016, .010], (0, -1, .12), .0062, jitter=.2, k=5, shrink=0, seed=3), 'bone', 'root', line=.6, contact=.3)
f.add('teethD', teeth([(-.0540, .0560, .2760), (0, .0530, .2830), (.0540, .0560, .2760)], 7, [.010, .014, .011, .015, .010], (0, 1, .12), .0060, jitter=.2, k=5, shrink=0, seed=8, skip=(4,)), 'bone', 'root', line=.6, contact=.3)
f.add('tongue', turned([(0, -.0022), (.0580, -.0022), (.0600, 0), (.0580, .0022), (.0240, .0022), (.0235, .0028), (0, .0028)], 30, at=(.004, .0690, .2760), deg=(13, 0, 5), zones=['vinyl'] * 4 + ['label2'] * 2), 'vinyl', 'root', line=.7, contact=.25)
f.eye('eyeL', (-.0560, .1120, .2280), .0265, 'root', deg=(-6, -8, 0), flat=.85, iris='#ffd21f', pupil=.40, irisr=.62, white='#fffbe8', lid='#16b8c4', lidopen=26, lidtilt=16, glow=.55, veins=4, n=14, dens=1.3, both=False)
f.eye('eyeR', (.0560, .1120, .2280), .0265, 'root', deg=(-6, 8, 0), flat=.85, iris='#ffd21f', pupil=.40, irisr=.62, white='#fffbe8', lid='#16b8c4', lidopen=10, lidtilt=-16, glow=.55, veins=4, n=14, dens=1.3, both=False)
# ---- what turns: platter, record, spindle
f.add('platter', turned([(0, .0920), (.0790, .0920), (.0810, .0935), (.0810, .1000), (.0790, .1015), (0, .1015)], 30, at=(0, 0, PZ), zones=['chrome'] * 5), 'chrome', 'platter', line=.7)
f.add('record', turned([(0, .1022), (.0745, .1022), (.0770, .1034), (.0745, .1046), (.0250, .1046), (.0245, .1052), (0, .1052)], 32, at=(0, 0, PZ), zones=['vinyl'] * 4 + ['label'] * 2), 'vinyl', 'platter', line=.7, dens=1.5)
f.add('spindle', turned([(0, .104), (.0042, .104), (.0042, .1110), (.0022, .1140), (0, .1140)], 9, at=(0, 0, PZ)), 'brass', 'platter', line=.4, contact=.3)
# ---- the woodpecker: post, arm, weight, head with a comb, beak on the groove
f.add('post', turned([(0, .090), (.0150, .090), (.0155, .0965), (.0085, .1000), (.0075, .1160), (.0100, .1190), (.0100, .1270), (0, .1290)], 14, at=(.0790, 0, .0860)), 'brass', 'root', line=.6, contact=.5)
f.add('arm', pipe([(.0790, .1225, .0640), (.0790, .1225, .0880), (.0800, .1235, .1100), (.0720, .1240, .1330), (.0560, .1220, .1490)], [.0040, .0040, .0038, .0038, .0044], 7, 14), 'chrome', 'root', line=.6, contact=.4)
f.add('weight', turned([(0, .0480), (.0100, .0480), (.0120, .0505), (.0120, .0620), (.0100, .0650), (0, .0650)], 14, at=(.0790, .1225, 0), **Z), 'tire', 'root', line=.6, contact=.4)
f.add('head', globe((.0480, .1225, .1545), (.0110, .0100, .0140), 12, 8), 'bird', 'root', line=.6, contact=.5)
f.add('beak', horn((.0410, .1190, .1610), (.0300, .1062, .1720), .0056, (0, 0, 0), 7, 5), 'brass', 'root', line=.5, contact=.4)
f.add('comb', [horn((.0500 + .004 * k, .1300, .1530 - .006 * k), (.0600 + .004 * k, .1430 - .002 * k, .1440 - .006 * k), .0044, (0, .002, 0), 6, 4) for k in range(3)], 'lip', 'root', line=.5, contact=.4)
# ---- two meters that look at the owner, a volume knob
f.add('panel', rounded((.128, .040, .011), .004, at=(-.0080, .1080, .0390), deg=(30, 0, 0)), 'cream', 'root', line=.8, contact=.5, dens=1.5)
f.add('knob', turned([(0, 0), (.0105, 0), (.0115, .0025), (.0095, .0100), (0, .0110)], 14, at=(-.0800, .0920, .0700)), 'tire', 'root', line=.6, contact=.5)
# ---- the pitch slider: pull it back and it loads
f.add('slot', rounded((.0040, .0090, .1240), .0018, at=(-.0955, .0690, .1780)), 'dark', 'root', line=.5, contact=.4)
f.add('fader', [rounded((.0100, .0080, .0120), .002, at=(-.0990, .0690, .2150)), rounded((.0130, .0300, .0260), .0045, at=(-.1085, .0690, .2150))], 'knobw', 'fader', line=.8, contact=.4)
# ---- the stack below: eight singles on a brass hanger
f.add('stack', [turned([(0, y), (.0660, y), (.0675, y + .0024), (.0660, y + .0048), (0, y + .0048)], 19, at=(.0014 * np.sin(5 * k), 0, SZ + .0014 * np.cos(7 * k)), zones=[('vinyl', 'sleeve1', 'sleeve2')[k % 3]] * 4) for k, y in enumerate(np.linspace(-.0110, .0420, 8))], 'vinyl', 'stack', line=.6, contact=.3)
f.add('hanger', [turned([(0, -.0190), (.0130, -.0190), (.0150, -.0160), (.0130, -.0120), (0, -.0120)], 14, at=(0, 0, SZ))] + [pipe([(s * .0700, .0450, SZ), (s * .0725, .0200, SZ), (s * .0660, -.0145, SZ), (0, -.0160, SZ)], .0034, 6, 12) for s in (-1, 1)], 'brass', 'stack', line=.5, contact=.4)
# ---- frame, grip, trigger, and a microphone for the other hand
O = path([(.034, .048, 1), (.036, .058), (-.060, .062), (-.090, .058), (-.080, .046), (-.050, .040), (-.030, .044)], step=.012)[:, :2]; f.add('frame', to(plate(O, .0300, .0050)), 'violet', 'root', line=.8, contact=.5)
f.add('grip', turned([(0, -.078), (.0150, -.078), (.0195, -.071), (.0205, -.056), (.0185, -.040), (.0205, -.026), (.0185, -.010), (.0205, .006), (.0185, .022), (.0205, .038), (.0195, .052), (0, .054)], 14, scale=(.84, 1, 1.10)), 'rubber', 'root', line=.8)
f.add('trigger', pipe([(0, .046, .044), (0, .030, .047), (0, .016, .040)], [.0050, .0048, .0036], 7, 7, flat=1.5, up=(1, 0, 0)), 'lip', 'root', line=.6, contact=.4)
f.add('bow', pipe([(0, .012, .022), (0, .002, .044), (0, .012, .064), (0, .044, .072)], .0045, 7, 12, flat=1.7, up=(1, 0, 0)), 'brass', 'root', line=.6, contact=.4)
f.add('mic', turned([(0, .052), (.0150, .052), (.0155, .044), (.0130, .038), (.0115, -.020), (.0135, -.046), (.0165, -.050), (.0170, -.056), (.0120, -.060), (0, -.060)], 14, at=(0, 0, .2480), deg=(-6, 0, 0)), 'rubber', 'root', line=.7, contact=.4)
f.add('grille', globe((0, -.0700, .2560), (.0200, .0190, .0200), 14, 9), 'chrome', 'root', line=.7, contact=.5)

f.coat('case', '#ff5a2a', shade='#a81a4a', hi='#ffd0a0', shine=.08, scuff=.6); f.coat('cream', '#fff0cc', shade='#d8905a', hi='#ffffff', shine=.05, scuff=.4); f.coat('brass', '#ffc02a', shade='#b0501c', hi='#fff2b0', shine=.75, scuff=.3); f.coat('chrome', '#c8d8f0', shade='#5058b0', hi='#ffffff', shine=.8, scuff=.3)
f.coat('tire', '#3a2a7a', shade='#160a3c', hi='#8a7ae0', rim='#22d3ff', shine=.06, scuff=.3); f.coat('dark', '#3a0a52', shade='#1c0430', light=0, shine=0); f.coat('lip', '#ff3f9c', shade='#a00f5a', hi='#ffc8e0', shine=.35, scuff=0); f.coat('bone', '#fffaea', shade='#e6b46a', shine=.5, ao=.5)
f.coat('vinyl', '#4a2a9c', shade='#1e0f52', hi='#a884ff', rim='#22d3ff', light=.35, shine=.10, scuff=.12); f.coat('label', '#8df03a', shade='#1f9c5a', hi='#eaffb0', shine=0, scuff=.2); f.coat('sleeve1', '#3ae0e0', shade='#1a7cd0', hi='#d0fff4', shine=.05, ao=.25, light=.2); f.coat('sleeve2', '#ffe04a', shade='#f0902c', shine=.05, ao=.25, light=.2); f.coat('label2', '#ffe04a', shade='#ff9a2c', shine=0, ao=.3)
f.coat('bird', '#ff2f4a', shade='#9c0f3a', hi='#ffc0b0', shine=.1, scuff=0); f.coat('knobw', '#fff8e0', shade='#c08ad0', hi='#ffffff', shine=.2, scuff=.3); f.coat('violet', '#6a3af0', shade='#30128c', hi='#c8b0ff', shine=.15, scuff=.4); f.coat('rubber', '#33246a', shade='#140a34', hi='#7a68d0', rim='#ff66c0', shine=.05, scuff=.3)


def meter(cv, needle=20, lid=0):
    """A level meter that is an eye: the needle looks at you."""
    cv.shape([(-44, -30, 1), (-44, 26), (-30, 36), (30, 36), (44, 26), (44, -30, 1)], '#fffbe0', 4.2, tone='#ffd9a0')
    cv.brush([(-32 + 6.4 * k, 4 + 20 * np.sin(np.pi * (k + .001) / 10)) for k in range(8)], 3., INK); cv.brush([(12 + 5 * k, 22 - 4.2 * k) for k in range(5)], 5., '#ff2f4a')
    for k in range(6): cv.brush([(-28 + 9 * k, 8 + 15 * np.sin(np.pi * (k + .5) / 6.5)), (-30 + 9.6 * k, 15 + 16 * np.sin(np.pi * (k + .5) / 6.5))], 2.2, INK)
    a = np.radians(needle); cv.brush([(0, -24), (38 * np.sin(a), -24 + 46 * np.cos(a))], 4.2, '#c01a3a', taper=(0, .5)); cv.put(cv.mask(ellipse((0, -24), 12, 9)), INK); cv.put(cv.mask(ellipse((-3, -21), 3.4)), '#ffffff')
    if lid: cv.shape([(-47, 40, 1), (47, 40, 1), (47, 24, 1), (0, 10 + lid), (-47, 26, 1)], '#ff7a2a', 3.6, tone='#d8401c')


def swirl(cv):
    """The label: a face that is dizzy from its own job."""
    cv.put(cv.mask(ellipse((0, 0), 48)), '#8df03a'); cv.brush([(46 * np.sin(a), 46 * np.cos(a)) for a in np.linspace(0, TAU, 36)], 4, INK)
    for s in (-1, 1): cv.put(cv.mask(ellipse((s * 18, 12), 15)), '#ffffff'); cv.brush([(s * 18 + (1.5 + 1.7 * a) * np.sin(a * s), 12 + (1.5 + 1.7 * a) * np.cos(a)) for a in np.linspace(0, 7, 22)], 3., INK)
    cv.brush([(-26, -14), (-14, -24), (-4, -16), (8, -26), (18, -16), (28, -22)], 5, INK, taper=(.2, .2)); cv.shape([(6, -20), (20, -18), (18, -36), (9, -37)], '#ff3f9c', 2.4)


def bolt(cv): cv.shape([(-6, 44, 1), (22, 40, 1), (8, 10, 1), (28, 8, 1), (-16, -46, 1), (-4, -8, 1), (-24, -6, 1)], '#ffe04a', 4., smooth=False, tone='#ff9a1a')


def skull(cv):
    cv.shape([(-34, 10), (-26, 34), (0, 43), (26, 34), (34, 10), (28, -8), (17, -14, 1), (16, -34, 1), (0, -38), (-16, -34, 1), (-17, -14, 1), (-28, -8)], '#5af0ff', 5., tone='#2ab0e8')
    for s in (-1, 1): cv.shape([(s * 7, 4), (s * 12, 18), (s * 26, 16), (s * 27, 2), (s * 15, -4)], INK, 1.); cv.put(cv.mask(star((s * 17, 8), 6.5, 2.6, 5, 1, jitter=0, deg=-90)), '#ffe04a')
    cv.shape([(-5, -10, 1), (0, 1), (5, -10, 1)], INK, 1.); [cv.brush([(x, -20), (x, -36)], 2.2) for x in (-9, -3, 3, 9)]


@f.under
def cloth(t):
    x, y, z = t.P.T; m = t.at('case'); up = y < .0790; t.fill(m * ~up, '#ff8a2a'); t.fill(m * ~up * t.bands(x + z, .0150, .34, .04), '#ff6a1f'); t.fill(m * up * t.bands(z - .5 * y, .0520, .22, .03), '#ffd22a')
    r = np.hypot(x, z - PZ); a = np.arctan2(x, z - PZ); v = t.at('vinyl') * (y > .101); sh = np.abs(np.mod(a - .7 + np.pi / 2, np.pi) - np.pi / 2); t.fill(v * t.edge((sh - .30) * r), '#6a45c8'); t.fill(v * t.edge((sh - .13) * r), '#9a78f0')
    for q, w_ in ((.033, .0005), (.039, .0006), (.045, .0005), (.051, .0011), (.057, .0005), (.063, .0006), (.069, .0005)): t.fill(v * t.line(r - q, w_), '#1e0f52')
    c = t.at('chrome') * (y > .0925) * (y < .1012) * (r > .0795); t.fill(c * (np.mod(a / TAU * 40, 1) < .5), '#ff3f9c')
    b = t.at('rubber') * (z > .15); t.fill(b * t.bands(y + .3 * x, .0110, .26, .04), '#5a3ac0'); g = t.at('chrome') * (y < -.045); t.fill(g * (np.minimum(np.mod((x + y) / .0052, 1), np.mod((x - y) / .0052, 1)) < .24), '#5058b0'); t.fill(t.at('tire') * (z > .24) * (np.mod(np.arctan2(np.abs(x) - .086, z - .256) / TAU * 18, 1) < .28) * (np.abs(y - .073) < .016), '#160a3c')
    t.fill(t.at('knobw') * t.edge(np.abs(z - .215) - .0018), '#ff2f4a')


@f.over
def ink(t):
    n = (0, np.sin(np.radians(30)), -np.cos(np.radians(30))); c = np.array((-.0080, .1080, .0390)) + np.array(n) * .0055
    for s, k, l in ((-1, -24, 0), (1, 34, 10)): t.decal(tuple(c + np.array((s * .0300, .0010, 0))), n, .0500, lambda cv, k=k, l=l: meter(cv, k, l), on='panel', depth=.006)
    t.decal((0, .1052, PZ), (0, 1, 0), .0490, swirl, on='record', depth=.006, up=(0, 0, 1))
    t.decal((.0950, .0632, .1500), (1, 0, 0), .0330, skull, on='case', depth=.02); t.decal((.0950, .0690, .0950), (1, 0, 0), .038, bolt, on='case', depth=.012); t.decal((-.0950, .0640, .0850), (-1, 0, 0), .044, bolt, on='case', depth=.012)
    f.painted_lid(t, 'eyeL', -.52, .38, '#5af0e0'); f.painted_lid(t, 'eyeR', -.52, .38, '#5af0e0')
    for s in (-1, 1): t.stroke([(.0480 + s * .0095, .1250, .1580), (.0480 + s * .0098, .1262, .1600)], .0030, '#ffffff', on='head', depth=.006); t.stroke([(.0480 + s * .0098, .1252, .1592), (.0480 + s * .0098, .1254, .1598)], .0017, on='head', depth=.006)
    t.stitch([(-.070, .0500, .0350), (.070, .0500, .0350)], color='#fff4e0', w=.0014, on='case'); t.stroke([(.0600, .0926, .0520), (.0780, .0926, .0640), (.0700, .0926, .0700)], .0016, on='case', depth=.01)


if __name__ == '__main__': f.main()
