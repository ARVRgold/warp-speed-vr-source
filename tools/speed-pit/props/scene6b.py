"""More things of floor 6: what one can play with in THE GREEN ROOM (0.5.1): python props/scene6b.py <id> [--draft] [--look] [--install]
songflower and gramophone stand (origin at the bottom), bumper and dartboard hang (origin in the middle). All look along +Z."""
from scene6 import *                                                                                                              # noqa: F401,F403
from scene6 import T, hornface, coats, blink, V3, GOLD, CHROME, MAW, VIO, LAMP                                                     # noqa: F401
from _scene import *                                                                                                              # noqa: F401,F403
from foekit import turned, ring, pipe, globe, merge, same, plate, rounded
import numpy as np


@scene
def songflower():
    """A lily that knows one note and is proud of it. Touch her, and she sings it."""
    f = T('songflower', 2.6, 'sing', height=2.6, pen=.0085, tris=(900, 5000), show=dict(views=((0, 6), (35, 14), (90, 6), (180, 8)), close=dict(yaw=20, pitch=4, zoom=2.2, at=(0, 2.0, .2)), more=[dict(clip='sing', t=.12, yaw=30), dict(clip='sing', t=.5, yaw=30)]))
    f.bone('s1', 'root', (0, .05, 0)); f.bone('s2', 's1', (0, .95, -.10)); f.bone('head', 's2', (0, 1.95, -.02)); f.bone('petals', 'head', (0, 2.0, .16)); f.bone('leafL', 's1', (-.05, .55, -.05)); f.bone('leafR', 's1', (.05, .75, -.07))
    f.add('stem', pipe([(0, 0, 0), (0, .45, -.06), (0, .95, -.10), (0, 1.45, -.10), (0, 1.98, 0)], [.060, .050, .044, .042, .055], 8, 14), 'green', lambda V: (lambda k: dict(s1=1 - k, s2=k))(ss(.8, 1.1, V[:, 1])))
    f.add('root', turned([(0, 0), (.26, 0), (.24, .05), (.12, .13), (.07, .22), (0, .22)], 14), 'green', 'root', contact=.5)
    hornface(f, 'head', (0, 2.0, .36), .27, .40, 'A', n=18)
    leaf = [(0, 0), (.10, .12), (.13, .30), (.07, .50), (0, .62), (-.07, .50), (-.13, .30), (-.10, .12)]; f.add('petals', same([plate(leaf, .022, .008).at(deg=(38, 0, 0)).at((0, .20, .02)).at(deg=(0, 0, a)).at((0, 2.0, .16)) for a in np.arange(6) * 60 + 30]), 'petal', 'petals', contact=.4)
    f.add('leafL', plate([(0, -.05), (.25, -.12), (.55, -.05), (.72, .10), (.50, .13), (.22, .10)], .020, .007).at(deg=(0, 180, 24)).at((-.03, .55, -.05)), 'green2', 'leafL', contact=.4); f.add('leafR', plate([(0, -.05), (.25, -.12), (.55, -.05), (.72, .10), (.50, .13), (.22, .10)], .020, .007).at(deg=(0, 0, 20)).at((.03, .75, -.07)), 'green2', 'leafR', contact=.4)
    f.eye('eyeL', (-.125, 2.275, .30), .085, 'head', deg=(-6, -8, 0), iris='#ff3f8a', pupil=.42, irisr=.62, lid='#ff5aa0', lidopen=30, lidtilt=10, glow=.8, n=11, dens=1.3)
    coats(f, green=('#3fc06a', '#14606a', '#c0ffb0', dict(shine=.3)), green2=('#6ae06a', '#1a7a6a', '#e0ffb0', dict(shine=.3)), petal=('#ff4fb0', '#a0208a', '#ffd0ec', dict(shine=.35, glow=.62)), orange=('#ffb03a', '#d0402a', '#fff0b0', dict(shine=.4)), maw=MAW, chrome=('#ffe05a', '#e07a2a', '#ffffff', dict(shine=.5, glow=.2)), tongue=('#ff5a9a', '#a01a5a', '#ffc0da', dict(shine=.4)), cy=('#fff08a', '#ff9a2a', '#ffffff', LAMP))

    @f.under
    def pat(t): g = t.at('petal'); r = np.hypot(t.P[:, 0], t.P[:, 1] - 2.0); t.fill(g * t.edge(-(.33 - r)), '#ffd23a'); n = t.noise(9, 2, 5); t.fill(g * t.edge(-(n - .70)) * (r > .42), '#ffffff'); s = t.at('green'); t.fill(s * t.bands(t.P[:, 1], .22, .30), '#1f8a5a')

    def idle(p, t, u): p.rot('s1', 3 * wave(u, 1), 0, 4 * wave(u, 1, .2)); p.rot('s2', 4 * wave(u, 1, .3), 0, 5 * wave(u, 1, .5)); p.rot('head', 5 * wave(u, 2, .1), 8 * wave(u, 1, .1), 0); p.rot('leafL', 0, 0, 7 * wave(u, 1, .4)); p.rot('leafR', 0, 0, -7 * wave(u, 1, .6)); p.size('petals', 1 + .03 * wave(u, 2)); blink(p, u, (.4, .45), (.8, .85))

    def sing(p, t, u):
        a = key(t, (0, 0), (.08, 1, 'out'), (.75, .8), (1.1, 0)); w = np.sin(t * 46) * a; p.rot('s1', -9 * a); p.rot('s2', -13 * a); p.rot('head', -12 * a + 2 * w); p.size('head', 1 + .20 * a + .03 * w); p.size('petals', 1 + .30 * a + .04 * w, 1 + .30 * a + .04 * w, 1); p.rot('tgA', -22 * a + 14 * w); p.rot('leafL', 0, 0, -34 * a); p.rot('leafR', 0, 0, 34 * a); [p.rot(n, 70 * a) for n in ('lidL', 'lidR')]
    f.clip('idle', 3.2, loop=True, fn=idle); f.clip('sing', 1.1, fn=sing); f.point('mouth', 'head', (0, 2.0, .40), model=True); return f


@scene
def gramophone():
    """It has one record and four opinions about it. Hit it and hear the next one."""
    f = T('gramophone', 2.0, 'scratch', height=2.0, pen=.0075, tris=(1500, 7000), show=dict(views=((0, 6), (35, 14), (90, 6), (180, 8)), close=dict(yaw=22, pitch=12, zoom=1.6, at=(0, 1.4, .1)), more=[dict(clip='scratch', t=.10, yaw=30), dict(clip='scratch', t=.35, yaw=30)]))
    f.bone('box', 'root', (0, .05, 0)); f.bone('disc', 'box', (-.12, .88, .12)); f.bone('arm', 'box', (.34, .86, -.22)); f.bone('horn', 'box', (.12, .95, -.28)); f.bone('crank', 'box', (.60, .45, 0))
    f.add('box', rounded((1.10, .74, .80), .05, at=(0, .47, 0)), 'wood', 'box'); f.add('rim', rounded((1.22, .10, .92), .035, at=(0, .10, 0)), 'gold', 'box', contact=.5); f.add('lid', rounded((1.20, .07, .90), .030, at=(0, .84, 0)), 'wood2', 'box', contact=.5); f.add('feet', same([globe((x, .035, z), (.075, .045, .075), 9, 6) for x in (-.5, .5) for z in (-.34, .34)]), 'gold', 'root', contact=.4)
    f.add('disc', turned([(0, .885), (.36, .885), (.37, .893), (.36, .902), (0, .902)], 26, at=(-.12, 0, .06)), 'disc', 'disc', contact=.3, dens=1.5); f.add('pin', globe((-.12, .915, .06), (.022, .022, .022), 7, 5), 'gold', 'disc', contact=0, line=.5)
    f.add('neck', pipe([(.40, .86, -.26), (.42, 1.02, -.34), (.30, 1.16, -.36), (.12, 1.26, -.24)], [.055, .055, .062, .075], 9, 9), 'gold', 'horn', contact=.5); f.add('arm', pipe([(.40, .96, -.22), (.30, .98, -.02), (.10, .93, .10)], [.030, .026, .034], 7, 7), 'chrome', 'arm', contact=.4)
    hornface(f, 'horn', (.02, 1.48, .34), .50, .72, 'A', n=24); f.add('crank', pipe([(.55, .45, 0), (.70, .45, 0), (.70, .28, 0), (.80, .28, 0)], .026, 7, 8), 'chrome', 'crank', contact=.5); f.add('knob', globe((.84, .28, 0), (.055, .045, .045), 9, 6), 'hot', 'crank', contact=.3)
    f.eye('eyeL', (-.20, 1.985, .24), .135, 'horn', deg=(-6, -8, 0), iris='#2ad8ff', pupil=.40, irisr=.62, lid='#c0301c', lidopen=26, lidtilt=12, glow=.8, n=12, dens=1.2)
    f.add('teeth', same([rounded((.13, .11, .03), .012, at=(x, .42, .405)) for x in np.linspace(-.36, .36, 6)]), 'bone', 'box', contact=.4, line=.7)
    coats(f, wood=('#b8502a', '#5a1440', '#ffb070', dict(shine=.3)), wood2=('#d86a34', '#7a1c40', '#ffc890', dict(shine=.3)), gold=GOLD, chrome=CHROME, orange=('#ffc02a', '#d0482a', '#fff0a0', dict(shine=.5)), maw=MAW, tongue=('#ff5a9a', '#a01a5a', '#ffc0da', dict(shine=.4)), cy=('#fff08a', '#ff9a2a', '#ffffff', LAMP), disc=('#2a1a4a', '#120828', '#7a6ad0', dict(shine=.6)), bone=('#fff6e0', '#c0a0c8', '#ffffff', dict(shine=.4)), hot=('#ff3a5a', '#980c4a', '#ffd0d8', dict(shine=.6)))

    @f.under
    def pat(t):
        d = t.at('disc'); r = np.hypot(t.P[:, 0] + .12, t.P[:, 2] - .06); a = np.arctan2(t.P[:, 0] + .12, t.P[:, 2] - .06); t.fill(d * t.bands(r, .034, .22), '#4a3a80'); t.fill(d * t.edge(-(.135 - r)), '#ff4fa8'); t.fill(d * t.edge(-(.135 - r)) * (np.abs(a) < .9), '#ffd23a'); o = t.at('orange'); x, y, z = t.P.T; b = np.arctan2(x - .02, y - 1.48); t.fill(o * (z > .02) * t.edge(-(np.abs(np.mod(b * 8 / TAU, 1) - .5) - .17 - .3 * (z - .2))), '#ff6a2a'); w = t.at('wood'); n = t.noise(7, 2, 3); t.fill(w * t.edge(-(np.abs(np.mod(t.P[:, 1] * 9 + .8 * n, 1) - .5) - .40)), '#7a2a30')

    def idle(p, t, u): p.rot('disc', 0, 720 * u, 0); p.rot('horn', 2.5 * wave(u, 4), 4 * wave(u, 1), 2 * wave(u, 2)); p.size('horn', 1 + .018 * wave(u, 4, .1)); p.rot('tgA', 8 * wave(u, 4)); p.rot('crank', 360 * u, 0, 0); p.rot('arm', 0, 1.2 * wave(u, 6), 0); p.size('box', 1 + .006 * wave(u, 4), 1 - .008 * wave(u, 4), 1); blink(p, u, (.3, .34), (.72, .76))

    def scratch(p, t, u):
        a = key(t, (0, 0), (.06, 1, 'out'), (.30, .5), (.7, 0)); w = np.sin(t * 40) * a; p.rot('disc', 0, 160 * w, 0); p.rot('arm', 0, 24 * a, 0); p.rot('horn', -16 * a + 5 * w, 7 * w, 0); p.size('horn', 1 + .16 * a); p.rot('tgA', -26 * a + 16 * w); p.rot('crank', -300 * u, 0, 0); p.squash('box', 1 - .10 * a); [p.size(n, 1 + .22 * a) for n in ('eyeL', 'eyeR')]
    f.clip('idle', 3.6, loop=True, fn=idle); f.clip('scratch', .7, fn=scratch); f.point('mouth', 'horn', (.02, 1.48, .40), model=True); return f


@scene
def bumper():
    """A pinball bumper that got away. It likes you, very much, in the other direction."""
    f = T('bumper', 1.1, 'hit', height=1.1, pen=.0060, tris=(700, 4500), show=dict(views=((0, 6), (35, 24), (90, 6), (0, 70)), close=dict(yaw=20, pitch=10, zoom=1.5, at=(0, .05, 0)), more=[dict(clip='hit', t=.05, yaw=30), dict(clip='hit', t=.2, yaw=30)])); f.bone('all', 'root', (0, 0, 0)); f.bone('cap', 'all', (0, .14, 0)); f.bone('skirt', 'all', (0, -.05, 0))
    f.add('cap', turned([(0, .14), (.46, .14), (.50, .18), (.49, .235), (.42, .31), (.28, .38), (.12, .41), (0, .415)], 30), 'cap', 'cap', dens=1.2); f.add('glass', turned([(0, -.20), (.36, -.20), (.375, -.18), (.375, .13), (.36, .15), (0, .15)], 26), 'lamp', 'all', contact=.4); f.add('ringA', ring((0, -.10, 0), .43, .040, 28, 7), 'chrome', 'skirt', contact=.5); f.add('ringB', ring((0, .05, 0), .43, .030, 28, 7), 'chrome', 'skirt', contact=.5)
    f.add('base', turned([(0, -.44), (.20, -.43), (.34, -.36), (.47, -.26), (.48, -.22), (.46, -.19), (0, -.19)], 26), 'violet', 'all'); f.add('bulb', globe((0, -.45, 0), (.07, .06, .07), 9, 6), 'gold', 'all', contact=.4); f.add('posts', same([pipe([(np.sin(a) * .43, -.20, np.cos(a) * .43), (np.sin(a) * .43, .15, np.cos(a) * .43)], .022, 6, 2, cap='flat') for a in np.arange(8) / 8 * TAU + .39]), 'gold', 'all', contact=.4, line=.6)
    f.eye('eyeL', (-.145, .015, .345), .105, 'all', deg=(0, -12, 0), iris='#ff3f8a', pupil=.45, irisr=.62, lid='#7a5af0', lidopen=30, lidtilt=14, glow=.9, n=11, dens=1.3)
    coats(f, cap=('#ff3a6a', '#8a0c5a', '#ffd0d8', dict(shine=.7, glow=.35)), lamp=('#fff0a0', '#ffb03a', '#ffffff', LAMP), chrome=CHROME, violet=VIO, gold=GOLD)

    @f.under
    def pat(t): c = t.at('cap'); x, y, z = t.P.T; r = np.hypot(x, z); a = np.arctan2(x, z); s = .30 * (.62 + .38 * np.cos(np.arccos(np.cos(5 * a)) )); t.fill(c * t.edge(-(s - r)) * (y > .2), '#ffe23a'); t.fill(c * t.edge(np.abs(r - .40) - .020) * (y > .2), '#ffffff'); t.fill(c * (y < .20) * (np.mod(a * 14 / TAU, 1) < .5), '#ffe23a')
    f.clip('idle', 2.2, loop=True, fn=lambda p, t, u: (p.move('all', y=.03 * wave(u, 1)), p.rot('all', 3 * wave(u, 1, .3), 0, 3 * wave(u, 1)), p.size('cap', 1 + .015 * wave(u, 2)), blink(p, u, (.5, .55))))
    f.clip('hit', .45, fn=lambda p, t, u: (lambda a, w: (p.size('all', 1 + .28 * a, 1 - .22 * a, 1 + .28 * a), p.move('cap', y=-.10 * a), p.size('cap', 1 + .10 * a + .04 * w), p.size('skirt', 1 + .22 * a), [p.size(n, 1 + .3 * a) for n in ('eyeL', 'eyeR')]))(key(t, (0, 0), (.04, 1, 'out'), (.14, -.35), (.26, .15), (.45, 0)), np.sin(t * 50) * np.exp(-t * 9)))
    return f


@scene
def dartboard():
    """It has been hit in the face for forty years and still smiles when you do it well."""
    f = T('dartboard', 1.8, 'hit bull', height=1.8, pen=.0070, tris=(500, 4000), show=dict(views=((0, 4), (35, 10), (90, 6), (180, 8)), close=dict(yaw=12, pitch=4, zoom=1.5, at=(0, 0, 0)), more=[dict(clip='hit', t=.08, yaw=30), dict(clip='bull', t=.2, yaw=0)])); f.bone('all', 'root', (0, .80, -.06)); f.bone('bull', 'all', (0, 0, .09))
    f.add('board', turned([(0, -.09), (.80, -.09), (.86, -.06), (.86, .05), (.82, .085), (0, .085)], 40, **Z), 'face', 'all', dens=1.3); f.add('rim', ring((0, 0, .03), .86, .055, 40, 7, (90, 0, 0)), 'gold', 'all', contact=.5); f.add('eye', globe((0, 0, .085), (.115, .115, .055), 16, 8), 'bull', 'bull', contact=.4, dens=1.6); f.add('lamps', same([globe((np.sin(a) * .86, np.cos(a) * .86, .085), (.050, .050, .040), 8, 5) for a in np.arange(12) / 12 * TAU]), 'lamp', 'all', contact=.3, line=.6); f.add('hook', ring((0, .955, -.03), .075, .020, 14, 6, (90, 0, 0)), 'chrome', 'all', contact=.4)
    coats(f, face=('#fff0d0', '#c89aa8', '#ffffff', dict(shine=.15)), gold=GOLD, lamp=('#fff0a0', '#ffb03a', '#ffffff', LAMP), chrome=CHROME, bull=('#ff2a4a', '#980c3a', '#ffd0d8', dict(shine=.7, glow=.4)))

    @f.under
    def pat(t):
        c = t.at('face') * (t.P[:, 2] > .06); x, y = t.P[:, 0], t.P[:, 1]; r = np.hypot(x, y); a = np.arctan2(x, y); odd = np.mod(np.floor(a * 16 / TAU + .5), 2) < 1; t.fill(c * odd * (r < .74), '#3a1a70'); t.fill(c * ((np.abs(r - .70) < .045) | (np.abs(r - .44) < .040)) * odd, '#ff4f6a'); t.fill(c * ((np.abs(r - .70) < .045) | (np.abs(r - .44) < .040)) * ~odd, '#2ad8a0'); t.fill(c * t.edge(-(.22 - r)), '#2ad8a0'); t.fill(c * t.edge(-(.165 - r)), '#ffd23a'); t.fill(c * (r > .75) * (r < .80), '#ffd23a'); t.fill(c * t.edge(-(.006 - np.abs(np.mod(a * 16 / TAU, 1) - .5) * r * .39)) * (r > .22) * (r < .74), '#ffe08a')
    f.clip('idle', 2.6, loop=True, fn=lambda p, t, u: (p.rot('all', 0, 0, 1.5 * wave(u, 1)), p.size('bull', 1 + .06 * wave(u, 2))))
    f.clip('hit', .7, fn=lambda p, t, u: p.rot('all', -13 * np.exp(-t * 5) * np.sin(t * 18), 0, 4 * np.exp(-t * 5) * np.sin(t * 23)))
    f.clip('bull', 1.2, fn=lambda p, t, u: (p.rot('all', -10 * np.exp(-t * 4) * np.sin(t * 18), 0, 360 * key(u, (0, 0), (.8, 1, 'out'), (1, 1))), p.size('bull', 1 + .7 * bump(u, 0, .6)), p.size('all', 1 + .10 * bump(u, 0, .5))))
    f.point('mouth', 'all', (0, 0, .12), model=True); return f


if __name__ == '__main__': main()
