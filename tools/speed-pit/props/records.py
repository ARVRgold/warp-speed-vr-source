"""RECORD: twelve inches of vinyl with a saw for a rim. Its owner sees the face, everybody else the wrong end of it."""
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np

f = Prop('records', 'RECORD CRATE', 'Sharp at any speed.', kind='hand', floor=3, size=.34, height=.34, radius=.17, light=(-.40, .62, -.68), two=2, pen=.0012, accent='#b06aff', outline=.6, pitch=5.5, open_=.7, tris=(2400, 7000),
         show=dict(eye=dict(fov=60, target=(.09, -.07, .48)), close=dict(yaw=192, pitch=8, zoom=1.2), more=[dict(yaw=12, pitch=8, zoom=1.15), dict(yaw=240, pitch=20, zoom=1.2), dict(yaw=150, pitch=-15, zoom=1.2), dict(eyes=1, side=-1, fov=60, target=(-.09, -.07, .48))]))
C = A(0, .150, 0); R = .1515
f.bone('root', None, (0, 0, 0)); f.bone('disc', 'root', (0, .02, 0)); f.bone('jaw', 'disc', (0, .118, -.006)); f.bone('tongue', 'jaw', (0, .104, -.010)); f.bone('tongue1', 'tongue', (.002, .080, -.024))
warp = lambda P: P + np.stack([0 * P[:, 0], 0 * P[:, 0], .0055 * np.sin(2 * np.arctan2(P[:, 0], P[:, 1] - .15) + .6) * (np.hypot(P[:, 0], P[:, 1] - .15) / R) ** 2], 1)   # noqa: E731    it lay in the sun once
n = 44; f.add('vinyl', turned([(0, -.0042), (.0500, -.0042), (.0520, -.0034), (.0980, -.0034), (.1440, -.0034), (.1480, -.0044), (R, -.0030), (R, .0030), (.1480, .0044), (.1440, .0034), (.0980, .0034), (.0520, .0034), (.0500, .0042), (0, .0042)], n, at=C, axis=(0, 0, 1)).warp(warp), 'vinyl', 'disc', line=1., dens=1.1)
k = 26; tooth = []
for i in range(k):
    a = TAU * i / k; c = lambda r, d, z=0.: C + A(np.sin(a + d) * r, np.cos(a + d) * r, z); q = [c(R - .006, -.115), c(R + .0165 - .004 * (i % 3 == 1), .085), c(R - .006, .115)]; o = np.array([(v[0], v[1]) for v in q]); tooth.append(plate(o[::-1] if (o[1] - o[0])[0] * (o[2] - o[0])[1] - (o[1] - o[0])[1] * (o[2] - o[0])[0] < 0 else o, .0056, .0014))
f.add('saw', [m.warp(warp) for m in tooth], 'steel', 'disc', line=.7, contact=.15, dens=.9)
# ---- the owner's side: eyes, a mouth where the label is
f.eye('eyeL', (-.0300, .186, -.0170), .0265, 'disc', deg=(4, 186, 0), flat=.50, iris='#8dff2a', pupil=.42, irisr=.62, white='#fffbe8', lid='#ff5fa8', lidopen=22, lidtilt=20, glow=.55, veins=4, n=13, dens=1.3); f.deepen(1.16, 'lidL')
f.add('teethU', teeth([(-.041, .142, -.0050), (-.020, .136, -.0065), (0, .134, -.0070), (.020, .136, -.0065), (.041, .142, -.0050)], 8, [.013, .021, .016, .017, .021, .013], (0, -1, -.10), .0058, jitter=.12, k=5, shrink=0), 'bone', 'disc', line=.6, contact=.5)
f.add('teethD', teeth([(-.034, .1010, -.0050), (0, .0905, -.0065), (.034, .1010, -.0050)], 6, [.013, .017, .013], (0, 1, -.10), .0056, jitter=.12, k=5, shrink=0, skip=(3,)), 'bone', 'jaw', line=.6, contact=.5)
f.add('lipU', pipe([(-.049, .1410, -.0045), (-.026, .1470, -.0062), (0, .1425, -.0066), (.026, .1470, -.0062), (.049, .1410, -.0045)], .0050, 6, 11), 'lip', 'disc', line=.6, contact=.7); f.add('lipD', pipe([(-.049, .1385, -.0045), (-.038, .1010, -.0060), (0, .0840, -.0068), (.038, .1010, -.0060), (.049, .1385, -.0045)], .0050, 6, 14), 'lip', 'jaw', line=.6, contact=.7)
f.add('tongue', pipe([(.004, .1040, -.0060), (.006, .0900, -.0180), (.010, .0700, -.0220), (.013, .0520, -.0200)], [.0060, .0066, .0064, .0040], 7, 9, flat=2.1, up=(0, 0, 1)), 'tongue', Chain(['tongue', 'tongue1'], (.012, .055, -.02)), line=.6, wobble=.4)
f.add('hornL', horn((-.040, .222, -.0135), (-.066, .270, -.016), .0110, (-.010, -.004, 0), 7, 6), 'horn', 'disc', line=.6); f.mirror('hornL')
# ---- a plaster over the crack, a spindle on the back
f.add('plaster', merge(*[rounded((.050, .0145, .0020), .0008, at=(.092, .215, -.0056), deg=(0, 0, d)) for d in (28, -52)]).warp(warp), 'plaster', 'disc', line=.5)
f.add('hub', turned([(0, 0), (.0135, 0), (.0125, .0050), (.0060, .0070), (.0050, .0130), (0, .0140)], 12, at=(0, .150, .0042), axis=(0, 0, 1)), 'brass', 'disc', line=.6, contact=.4)

f.coat('vinyl', '#4a2a9c', shade='#1e0f52', hi='#a884ff', rim='#22d3ff', light=.35, shine=.04, scuff=.12, crease=.4); f.coat('steel', '#d4e8f4', shade='#4a5cb4', hi='#ffffff', shine=.75, scuff=.2); f.coat('bone', '#fffaea', shade='#e6b46a', shine=.5, ao=.5); f.coat('lip', '#ff3f8c', shade='#a00f5a', hi='#ffc4dc', shine=.6); f.coat('tongue', '#8dff2a', shade='#1f9c4a', hi='#eaffb8', shine=.55, glow=.2)
f.coat('horn', '#ffc21f', shade='#c4540f', hi='#fff0a8', shine=.45); f.coat('plaster', '#ffd9b0', shade='#c98a6a', shine=.05); f.coat('brass', '#ffc933', shade='#a4520f', shine=.8)


@f.under
def grooves(t):
    x, y, z = t.P[:, 0], t.P[:, 1] - .15, t.P[:, 2]; r = np.hypot(x, y); a = np.arctan2(x, y); m = t.at('vinyl'); own = z < 0
    sh = np.abs(np.mod(a - .85 + np.pi / 2, np.pi) - np.pi / 2); g = m * (r > .056) * (r < .146); t.fill(g * t.edge((sh - .30) * r), '#6a45c8'); t.fill(g * t.edge((sh - .13) * r), '#9a78f0'); t.fill(g * t.edge((sh - .035) * r), '#d8c8ff')   # the light on the grooves
    for q, w in ((.063, .0005), (.071, .0006), (.079, .0005), (.087, .0006), (.095, .0014), (.103, .0005), (.111, .0006), (.119, .0005), (.127, .0014), (.135, .0006), (.1415, .0005)): t.fill(m * t.line(r - q, w), '#1e0f52')
    lab = m * t.edge(r - .0530); t.fill(lab * own, '#ff8a1f'); t.fill(lab * own * t.bands(a, TAU / 12, .5), '#ffc21f'); t.fill(lab * ~own, '#ff3f8c'); t.fill(m * t.line(r - .0530, .0013), '#120828')
    e = np.where(y > -.012, np.maximum(np.abs(x) - .046, y - (-.005 + .0 * x)), np.hypot(x / .046, (y + .012) / .050) - 1) ; q = np.maximum(np.abs(x) / .046, 0); lo = -.066 + .052 * np.clip(q, 0, 1) ** 2.4; t.fill(m * own * t.edge(np.maximum(np.maximum(lo - y, y + .008 - .004 * np.cos(q * 6)), np.abs(x) - .046)), '#3a0626')
    t.fill(t.at('tongue') * t.line(x - .008, .0010), '#1f9c4a')


def wrong_end(cv):
    """What a foe sees: a skull that is glad to meet it."""
    cv.shape([(-34, 10), (-26, 34), (0, 43), (26, 34), (34, 10), (28, -8), (17, -14, 1), (16, -34, 1), (0, -38), (-16, -34, 1), (-17, -14, 1), (-28, -8)], '#fff6df', 2.4, tone='#e0a070')
    for s in (-1, 1): cv.shape([(s * 7, 4), (s * 12, 18), (s * 26, 16), (s * 27, 2), (s * 15, -4)], INK, 1.); cv.put(cv.mask(star((s * 17, 8), 6.5, 2.6, 5, 1, jitter=0, deg=-90)), '#8dff2a')
    cv.shape([(-5, -10, 1), (0, 1), (5, -10, 1)], INK, 1.); [cv.brush([(x, -20), (x, -36)], 1.8) for x in (-9, -3, 3, 9)]; cv.brush([(-15, -20), (0, -23), (15, -20)], 1.6); cv.brush([(12, 40), (8, 30), (15, 25), (11, 18)], 1.4)


@f.over
def ink(t):
    f.painted_lid(t, 'eyeL', -.52, .38, '#ff5fa8')
    t.decal((0, .150, .004), (0, 0, 1), .104, wrong_end, on='vinyl', depth=.012)
    for s in (-1, 1): t.stroke([(s * .058, .208, -.006), (s * .034, .2155, -.006), (s * .010, .200, -.006)], .0034, on='vinyl', taper=(.3, .15), depth=.012); t.stroke([(s * .055, .152, -.006), (s * .062, .142, -.006), (s * .060, .128, -.006)], .0013, on='vinyl', depth=.012)
    t.stroke([(.150, .236, -.004), (.118, .222, -.005), (.108, .230, -.005), (.092, .214, -.005), (.078, .216, -.005), (.066, .200, -.005)], .0014, on='vinyl', depth=.012, taper=(0, .8)); t.stitch([(.074, .226, -.0066), (.110, .205, -.0066)], color='#c98a6a', w=.0008, on='plaster')
    for a in np.linspace(.2, 6.1, 9): t.stroke([C + A(np.sin(a) * .148, np.cos(a) * .148, -.004), C + A(np.sin(a + .06) * .140, np.cos(a + .06) * .140, -.004)], .0008, '#c8b4ff', on='vinyl', depth=.01)


f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: p.rot('disc', 0, 0, 1.6 * wave(u, 2)).move('jaw', y=-.0035 - .0035 * wave(u, 2, .15)).rot('tongue', 12 * wave(u, 1, .1), 0, 9 * wave(u, 2)).rot('tongue1', 16 * wave(u, 1, -.05), 0, 14 * wave(u, 2, -.12)).rot('eyeL', 0, 15 * key(u, (0, 0), (.35, 0), (.40, 1), (.60, 1), (.65, -1), (.85, -1), (.92, 0), (1, 0))).rot('eyeR', 0, 15 * key(u, (0, 0), (.35, 0), (.40, 1), (.60, 1), (.65, -1), (.85, -1), (.92, 0), (1, 0))).rot('lidL', -56 * bump(u, .12, .20)).rot('lidR', -56 * bump(u, .12, .20)))
f.point('tip', 'disc', (0, .30, 0), model=True)
if __name__ == '__main__': f.main()
