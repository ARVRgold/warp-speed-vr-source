"""CLEAVER: a shark that was hammered flat. The edge is its bite, the hole in the corner is its eye, the handle its tail."""
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np

f = Prop('cleaver', 'CLEAVER', 'Always comes home for dinner.', kind='hand', floor=2, size=.42, height=.42, radius=.10, light=(-.72, .55, -.42), two=0, pen=.0012, accent='#22d3ff', outline=.6, pitch=5.5, open_=.8,
         show=dict(eye=dict(fov=56, target=(.12, -.08, .48), at=(.17, -.20, .40), deg=(18, -16, 0)), close=dict(yaw=262, pitch=6, zoom=1.35, at=(0, .20, .03)), more=[dict(yaw=90, pitch=6, zoom=1.2), dict(yaw=215, pitch=22, zoom=1.2), dict(yaw=300, pitch=30, zoom=1.3, at=(0, .22, .03)), dict(eyes=1, side=-1, fov=56, target=(-.12, -.08, .48), at=(.17, -.20, .40), deg=(18, -16, 0))]))
f.bone('root', None, (0, 0, 0)); f.bone('tail', 'root', (0, -.070, -.002)); f.bone('tail1', 'tail', (0, -.098, -.004)); f.bone('fin', 'root', (0, .205, -.034))
for s, n in ((-1, 'L'), (1, 'R')): f.bone('pec' + n, 'root', (s * .010, .135, -.004))
to = lambda m: m.at(deg=(0, 90, 0))                                                                                              # noqa: E731    drawings are made in (-z, y): forward is left
# ---- the blade: outline in (z, y); teeth of different length along the edge
O = path([(.079, .322, 1), (.0755, .098, 1), (.050, .084), (.022, .068, 1), (-.020, .068, 1), (-.031, .100), (-.0335, .160), (-.0335, .240), (-.028, .296), (-.008, .326), (.040, .334), (.070, .3315)], step=.007)[:, :2] * (-1, 1)
ys = np.linspace(.313, .108, 12); tooth = []
for i, y in enumerate(ys):
    z = .0755 + .0035 * (y - .098) / .224; h = (.0165, .0190, .0205, .0175, .0070, .0205, .0190, .0210, .0180, .0195, .0170, .0140)[i]; w = .0092
    tooth.append(to(plate([(-(z - .006), y + w), (-(z + .001), y + w), (-(z + h), y + .002 if i != 4 else y + .006), (-(z + .001), y - w), (-(z - .006), y - w)], .0058, .0016)))
thick = lambda z: .0032 + .0062 * ss(.088, .020, z)                                                                              # noqa: E731    thin at the edge, thick at the spine


def grind(P): Q = P.copy(); Q[:, 0] = P[:, 0] / .0062 * thick(P[:, 2]); return Q


b = to(plate(O, .0124, .0022)).warp(grind)
f.add('blade', b, 'steel', 'root', line=1., dens=1.1)
f.add('teeth', tooth, 'tooth', 'root', line=.7, contact=.2)
f.add('fin', to(plate(path([(.026, .152, 1), (.034, .172), (.070, .196), (.085, .232, 1), (.052, .238), (.026, .262, 1)], step=.012)[:, :2], .0095, .0026)), 'fin', 'fin', line=.8)
f.add('pecL', horn((-.0040, .128, .006), (-.040, .098, -.018), .0165, (-.004, .012, 0), 6, 6, .36, up=(0, .6, .8)), 'fin', 'pecL', line=.7, contact=.7); f.mirror('pecL')
f.eye('eyeL', (-.0070, .286, .004), .0205, 'root', deg=(0, -90, 0), flat=.62, iris='#ffd21f', pupil=.34, irisr=.62, slit=.55, white='#fff6df', lid='#2a6fd6', lidopen=22, lidtilt=-24, glow=.45, veins=4, n=13, dens=1.35); f.deepen(1.12, 'lidL')
f.add('ringL', ring((-.0072, .286, .004), .0232, .0030, 14, 5, deg=(0, 0, 90)), 'brass', 'root', line=.5, contact=.4); f.mirror('ringL')
# ---- handle: his tail, with a bandage and a rubber fin
f.add('collar', turned([(.0, .052), (.0225, .052), (.0250, .058), (.0235, .068), (.0190, .076), (0, .078)], 14, scale=(.80, 1, 1.12), at=(0, 0, -.001)), 'brass', 'root', line=.7)
f.add('wood', turned([(0, -.082), (.0135, -.081), (.0180, -.072), (.0195, -.058), (.0180, -.040), (.0200, -.022), (.0185, -.004), (.0205, .014), (.0190, .032), (.0205, .048), (.0190, .056), (0, .058)], 14, scale=(.80, 1, 1.12), at=(0, 0, -.001)), 'wood', 'root', line=.8, dens=1.15)
f.add('rivets', same([turned([(0, 0), (.0062, 0), (.0056, .0026), (0, .0036)], 8, at=(s * .0142, y, -.001), axis=(s, 0, 0)) for s in (-1, 1) for y in (-.052, .036)]), 'brass', 'root', line=.4, contact=.6)
f.add('tail', to(plate(path([(-.004, -.076, 1), (.010, -.078), (.022, -.092), (.056, -.118, 1), (.030, -.120), (.004, -.108, 1), (-.020, -.126), (-.050, -.142, 1), (-.036, -.108), (-.014, -.084)], step=.010)[:, :2], .0130, .0040)), 'fin', Chain(['tail', 'tail1'], (0, -.125, -.004)), line=.8, wobble=.25)
f.add('leaf', sheet(lambda u, v: np.stack([-.0062 - .004 * np.sin(v * np.pi) - .003 * np.abs(u - .5), .150 + (u - .5) * .030 * np.sin(np.pi * np.clip(v * .9 + .08, 0, 1)) + .020 * v, .030 + .044 * v], 1), 4, 5, .0016, zones=('leaf', 'leaf')), 'leaf', 'root', line=.5, contact=.6)

# ---- colors
f.coat('steel', '#3f9df2', shade='#1d3f9c', hi='#bfeaff', rim='#22ffe0', shine=.10, scuff=.45, crease=.5); f.coat('tooth', '#f4fdff', shade='#7fb4ea', hi='#ffffff', shine=.7, scuff=.25, ao=.4); f.coat('fin', '#2a6fd6', shade='#1a2c80', hi='#8fd0ff', shine=.30, scuff=.2); f.coat('brass', '#ffc933', shade='#a4520f', shine=.8); f.coat('wood', '#ff8f3c', shade='#a5371c', hi='#ffd9a0', shine=.22, scuff=.35); f.coat('leaf', '#7fe03a', shade='#1f7a3c', hi='#e4ffb0', shine=.2, scuff=0)


@f.under
def hide(t):
    P = t.P; m = t.at('steel'); z, y = P[:, 2], P[:, 1]; n = .010 * (t.noise(38, 2, 3) - .5); g = .034 + .012 * np.sin(y * 34 + .5) + n
    t.fill(m * t.edge(-(z - g)), '#8fdcff'); t.fill(m * t.edge(-(z - g - .013)), '#eafcff'); w = z - (.0640 + .0035 * np.sin(y * 60)); t.fill(m * t.edge(-w), '#ff5a7e')   # back, flank, belly, gums, teeth
    k = t.at('wood') * t.edge(np.abs(y + .010) - .0215); t.fill(k, '#fff3dc'); t.fill(k * t.line(np.mod(y + .24 * P[:, 0] + .2 * P[:, 2], .0105) - .0052, .0007), '#c9a0a8')                       # bandage
    s = t.noise(70, 2, 8); t.fill(m * t.edge(z - .012) * (s > .66), '#2a6fd6')


@f.over
def ink(t):
    f.painted_lid(t, 'eyeL', None, .36, '#2a6fd6'); f.painted_lid(t, 'eyeL', -.55, None, '#8fdcff')
    for s in (-1, 1):
        x = s * .008
        for i in range(4): t.stroke([(x, .232 - .015 * i, .012 + .002 * i), (x, .222 - .015 * i, .020 + .002 * i), (x, .208 - .014 * i, .018 + .002 * i)], .0014, on='steel', depth=.02)      # gills
        
        t.stroke([(x, .318, .064), (x, .324, .050), (x, .320, .038)], .0014, on='steel', depth=.02); t.stroke([(x, .108, .070), (x, .098, .056), (x, .100, .046)], .0016, on='steel', depth=.02)                # corners of the grin
        t.stroke([(x, .316, -.012), (x, .307, .010), (x, .312, .028)], .0024, on='steel', depth=.02, taper=(.1, .3))                                                                       # brow
        for a, b_ in (((.262, -.022), (.238, -.012)), ((.150, .030), (.122, .044)), ((.190, -.024), (.172, -.016))): t.stroke([(x, a[0], a[1]), (x, b_[0], b_[1])], .0010, '#dff8ff', on='steel', depth=.02)
        t.stroke([(x, .238, .046), (x, .246, .052), (x, .242, .058)], .0011, on='steel', depth=.02); t.stroke([(x, .072, .012), (x, .084, .018)], .0012, on='steel', depth=.02)
    t.spots(7, .0050, '#ff5a1f', on='steel', seed=11); t.stroke([(-.012, .150, .032), (-.012, .160, .052), (-.012, .170, .072)], .0008, '#1f7a3c', on='leaf', depth=.02)
    for y in (-.052, .036): t.stroke([(-.012, y - .012, -.016), (-.014, y + .004, -.018), (-.012, y + .016, -.016)], .0008, '#a5371c', on='wood')


f.clip('idle', 2.6, loop=True, fn=lambda p, t, u: [p.rot('tail', 0, 10 * wave(u, 2), 0), p.rot('tail1', 0, 14 * wave(u, 2, -.15), 0), p.rot('fin', 0, 7 * wave(u, 2, .2), 0)] + [p.rot('pec' + n, 0, 0, s * (10 * wave(u, 2, .1) + 4)).rot('eye' + n, 14 * key(u, (0, 0), (.30, 0), (.35, 1), (.52, 1), (.57, -.8), (.74, -.8), (.8, 0), (1, 0)), s * 10 * key(u, (0, 0), (.30, 0), (.35, 1), (.52, 1), (.57, -1), (.74, -1), (.8, 0), (1, 0)), 0) for n, s in (('L', -1), ('R', 1))] + [p.rot(b, 0, 0, s * 52 * (bump(u, .08, .15) + bump(u, .53, .59))) for b, s in (('lidL', 1), ('lidR', -1))])
f.point('tip', 'root', (0, .33, .04), model=True); f.point('edge', 'root', (0, .21, .09), model=True)
if __name__ == '__main__': f.main()
