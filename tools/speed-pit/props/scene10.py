"""Things of floor 10: python props/scene10.py <id> [--draft] [--look] [--install]     (python props/scene10.py list = all ids)
Origins, points and clips as in v050/floor10/foes/CLIPS.md. All look along +Z. Yellow = grab it, stand on it, jump on it. A lamp that goes on is a lit twin that grows out of the dark one (glow cannot be animated)."""
import os
from _scene import *                                                                                                              # noqa: F401,F403
from scene9 import eye9, flat, plainlid, pink, yellow, N0                                                                         # noqa: F401
from foekit_anim import rot
from foekit_paint import mix, ss                                                                                                  # noqa: F401
from foekit import lathe, extrude, horn, turned, ring, spring, sheet, teeth, wire, links, same, Sculpt, ell, cone, ball, box, torus, tube, look, solid, star, cyl, plane, cupola, plate      # noqa: F401
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'foes'))
from _f10 import pdist, poly                                                                                                      # noqa: E402
from scene2 import slab                                                                                                       # noqa: E402
from foekit import turned as _turned                                                                                              # noqa: E402
F10 = 11; V3 = lambda *q: np.array(q, float); INK = '#1a1040'; HOT = '#ff2a86'                                                    # noqa: E731


def turned(prof, *a, **k):
    """As in the kit, but always closed: a rim that starts and ends off the axis goes back to its start, one open end gets a lid."""
    p = [tuple(q) for q in prof]; o, e = p[0][0] > 1e-6, p[-1][0] > 1e-6
    if o and e and len(p) > 2:
        n = a[0] if a else k.get('n', 16); m = _turned(p + [p[0]], *a, **k); N = len(m.V) - n; m.F = np.where(m.F >= N, m.F - N, m.F); m.V = m.V[:N]; m.st = m.st[:N]
        if m.N is not None: m.N = m.N[:N]
        q = m.V[:n]; m.lines.append(np.r_[q, q[:1]]); return m
    if o: p.insert(0, (0, p[0][1]))
    if e: p.append((0, p[-1][1]))
    return _turned(p, *a, **k)


def bx(c, size, r=.0): return box(c, np.asarray(size, float) / 2, r)                                                            # full sizes, unlike the kit


def frames(show, fps=30): return {k: {('frame' if q == 't' else q): (int(round(w * fps)) if q == 't' else w) for q, w in v.items()} if isinstance(v, dict) else v for k, v in (show or {}).items()}


def T(id, size, need='', tex=1024, pen=None, tris=(300, 7000), **kw): return S(id, size, F10, need, tex=tex, pen=pen or max(.0022, size * .0058), tris=tris, outline=kw.pop('outline', .9 if size > .8 else .6), show=frames(kw.pop('show', None)), **kw)


def shot(id, size, tris=(100, 599), light=(-.35, .70, .62), pen=.012, tex=256, **kw): f = Prop(id, id.upper(), kind='shot', floor=F10, size=size, height=size, light=light, pen=size * pen, pitch=4.5, tris=tris, tex=tex, **kw); f.bone('root', None, (0, 0, 0)); f.bone('all', 'root', (0, 0, 0)); return f
def glow(f, z, color, k=1., **kw): return f.coat(z, color, **{**dict(shade=mix(color, '#ffffff', .25), hi='#ffffff', glow=k, light=0, ao=0, crease=.1, dots=.15, solid=.1, line=.6), **N0, **kw})      # noqa: E302
def on(p, b, k): p.size(b, max(float(k), .001))                                                                                   # noqa: E302   a lit twin: 0 = off
def wide(f, e, k=1.045):
    """A lid a little wider, so that no white pokes through it."""
    at, R = next((np.asarray(q[1], float), np.asarray(q[2], float)) for q in f.eyes if q[0] == e)
    for p in f.parts:
        if p.name == 'lid' + e[3:]: p.mesh = p.mesh.warp(lambda V: at + (V - at) * k)


def face(f, x, y, z, r, bone, lid, deg=(0, 0, 0), iris='#ffd21f', op=(34, 34), tilt=0, pupil=.38, dens=1.5, n=13):                # noqa: E302
    """Two clean eyes at +-x; angles as in Foe.eye."""
    for s, q, o in ((-1, 'L', op[0]), (1, 'R', op[1])): eye9(f, 'eye' + q, (s * x, y, z), r, bone, deg=(deg[0], deg[1] + s * deg[2], 0), flat=.74, iris=iris, pupil=pupil, irisr=.66, white='#fffdf0', lid=lid, lidopen=o, lidtilt=-s * tilt if s > 0 else tilt, glow=.6, both=False, n=n, dens=dens); wide(f, 'eye' + q)
    f.over(lambda t: [flat(f, t, e, lid, lines=()) for e in ('eyeL', 'eyeR')])


def lids_(p, a): [p.rot('lid' + q, a) for q in 'LR']
def gaze(p, x, y): [p.rot('eye' + q, y, x) for q in 'LR']                                                                         # noqa: E302


# ================================================================================================ 02: four pedals and their lamp
STOMP = dict(fuzz=('#ff7a1a', '#8a1f3a', '#ffd08a', '#ffe9b0'), wah=('#5ad82e', '#0f5a4a', '#d4ff9a', '#e8ffc0'), echo=('#2f8dff', '#1c1f96', '#a8e0ff', '#d8f4ff'), trem=('#a04dff', '#3a1290', '#e0b8ff', '#f4e0ff'))


def stomp(k):
    """A stomp switch with a character: fuzz is a hairy round one, wah a rocker, echo three steps, trem waves. The yellow collar says: jump."""
    c, sh, hi, lit = STOMP[k]; f = T('stomp_' + k, 1.7, 'press hot up', height=.95, radius=.85, tris=(900, 6000), tex=1024, pen=.0085, accent=c, pitch=6.5, show=dict(close=dict(yaw=22, pitch=24, zoom=1.35, at=(0, .42, 0)), close2=dict(clip='hot', t=.2, yaw=-24, pitch=30, zoom=1.35, at=(0, .42, 0)), strip=(24, 26)))
    f.bone('body', 'root', (0, 0, 0)); f.bone('cap', 'body', (0, .62, -.12)); f.bone('lit', 'cap', (0, .80, -.12)); f.bone('mouth', 'body', (0, .20, .80)); up = lambda m, y: m.at(deg=(-90, 0, 0)).at((0, y, 0)); CZ = -.12                                              # noqa: E731
    if k == 'fuzz': out = [(np.cos(a) * .84, np.sin(a) * .82) for a in np.linspace(0, TAU, 22, endpoint=False)]
    elif k == 'wah': out = Comicpts([(-.62, -.80), (.62, -.80), (.80, -.70), (.72, .0), (.80, .70), (.62, .84), (-.62, .84), (-.80, .70), (-.72, 0), (-.80, -.70)], 3)
    elif k == 'echo': out = [(np.sign(x) * (abs(x) - (.18 if abs(y) > .8 else 0)), y) for x, y in ((-.84, -.62), (-.84, -.84), (.84, -.84), (.84, -.62), (.84, .62), (.84, .84), (-.84, .84), (-.84, .62))]
    else: out = [(np.cos(a) * (.80 + .075 * np.cos(8 * a)), np.sin(a) * (.78 + .075 * np.cos(8 * a))) for a in np.linspace(0, TAU, 40, endpoint=False)]
    out = [(x, -y) for x, y in out][::-1]; H = .52; f.add('base', up(plate(out, .10, .02), .05), 'dark', 'body', line=.8, contact=.3)
    if k == 'echo': f.add('body', merge(*[up(plate([(x * q, y * q) for x, y in out], h, .03), y) for q, h, y in ((.97, .17, .175), (.84, .15, .325), (.71, .13, .455))]), 'coat', 'body', contact=.6)
    else: f.add('body', up(plate([(x * .95, y * .95) for x, y in out], .40, .07, dome=.02), .31), 'coat', 'body', contact=.5)
    if k == 'fuzz': RN = np.random.RandomState(4); f.add('hair', merge(*[horn((np.cos(a) * .77, .20 + .13 * (i % 3), np.sin(a) * .75), (np.cos(a + .05) * (.93 + .05 * RN.rand()), .14 + .13 * (i % 3), np.sin(a + .05) * (.91 + .05 * RN.rand())), .062, (0, -.02, 0), 5, 3) for i, a in enumerate(np.linspace(0, TAU, 45, endpoint=False)) if not .85 < a < 2.29]), 'coat', 'body', line=.7, wobble=.3, contact=.3)
    if k == 'wah': f.add('tread', merge(*[rounded((1.02, .045, .075), .018, at=(0, .555 + .02 * abs(z) * 3, z)) for z in (-.70, -.58)]), 'dark', 'body', line=.7, contact=.3)
    f.add('collar', turned([(.46, .50), (.50, .50), (.525, .53), (.525, .60), (.49, .635), (.43, .635), (.40, .60), (.40, .50)], 26, at=(0, 0, CZ)), 'yellow', 'body', contact=.5); f.add('stem', turned([(.345, .40), (.345, .74), (.30, .75)], 18, at=(0, 0, CZ)), 'steel', 'cap', line=.8, contact=.4)
    f.add('cap', turned([(.30, .70), (.40, .715), (.43, .755), (.43, .83), (.395, .875), (.30, .895), (0, .905)], 24, at=(0, 0, CZ)), 'capz', 'cap', contact=.5); f.add('lit', turned([(.42, .742), (.452, .765), (.452, .835), (.412, .888), (.30, .912), (0, .922)], 24, at=(0, 0, CZ)), 'lit', 'lit', line=.9, contact=0, dens=.7)
    fz = {'fuzz': .765, 'wah': .80, 'echo': .815, 'trem': .815}[k]; ex = .24; face(f, ex, .49 if k == 'wah' else .47, .62 if k == 'wah' else .60, .150, 'body', c, deg=(-24, 0, 6), iris='#ffd21f' if k != 'wah' else '#ff9a2a', op=(30, 40), tilt=6, pupil=.42)
    f.add('sock', same([turned([(.150, 0), (.182, .004), (.182, .050), (.150, .060)], 16, at=(s * ex, .475 if k == 'wah' else .455, .60 if k == 'wah' else .58), axis=(0, .42, .9)) for s in (-1, 1)]), 'steel', 'body', line=.7, contact=.4); f.add('jack', turned([(.150, 0), (.165, .0), (.165, .055), (.120, .070), (.100, .02), (0, .01)], 14, at=(0, .20, fz - .02), **Z), 'steel', 'mouth', contact=.4, line=.8); f.add('hole', turned([(0, 0), (.098, 0), (.098, .006), (0, .008)], 14, at=(0, .20, fz + .022), **Z), 'throat', 'mouth', line=.3, contact=0)
    f.coat('coat', c, shade=sh, hi=hi, shine=.35 if k != 'fuzz' else 0, glow=.10, scuff=.35); f.coat('dark', '#33227a', shade='#140c3e', hi='#8a80ff', **N0); f.coat('steel', '#cdd6ff', shade='#4a48a8', hi='#ffffff', shine=.7, **N0); f.coat('capz', mix(c, '#2a1a6a', .45), shade=sh, hi=hi, shine=.6, **N0); f.coat('throat', '#1c0c3a', shade='#0c0620', light=0, **N0); glow(f, 'lit', lit); yellow(f, 'yellow')

    @f.under
    def pat(t):
        P = t.P; m = t.at('coat') * (P[:, 1] > .40) * (np.hypot(P[:, 0], P[:, 2] - CZ) > .55); r = np.hypot(P[:, 0], P[:, 2] - CZ)
        if k == 'fuzz': t.fill(m * (t.noise(9, 2, 3) > .62), '#ffb04a')
        elif k == 'wah': t.fill(t.at('coat') * (np.abs(np.mod(P[:, 0] / .34 + .5, 1) - .5) < .13) * (P[:, 2] > .3) * (P[:, 1] > .2), '#b8f56a')
        elif k == 'echo': [t.fill(m * t.line(r - q, .022 - .006 * i), '#a8e0ff') for i, q in enumerate((.60, .70, .80))]
        else: a = np.arctan2(P[:, 0], P[:, 2] - CZ); t.fill(t.at('coat') * t.line(r - .66 - .045 * np.cos(a * 16), .020), '#f0c8ff')
        z = t.at('capz') * (P[:, 1] > .88); t.fill(z * t.line(np.hypot(P[:, 0], P[:, 2] - CZ) - .24, .018), lit)

    def st(p, d=0., l=0., sq=0.): p.move('cap', y=-.20 * d); on(p, 'lit', l); p.squash('body', 1 - .10 * sq)
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: (st(p), p.squash('body', 1 + .012 * wave(u)), lids_(p, 74 * bump(u, .42, .50)), gaze(p, 14 * wave(u, 1, .1), 0), p.size('mouth', 1 + .03 * wave(u))))
    f.clip('press', .5, fn=lambda p, t, u: (st(p, key(t, (0, 0), (.10, 1.12, 'in'), (.18, .94), (.5, 1)), key(t, (0, 0), (.10, 0), (.14, 1.12, 'out'), (.5, 1)), bump(t, .06, .30)), lids_(p, 74 * bump(t, .06, .34) - 14 * ss(.3, .5, t)), p.size('mouth', 1 + .5 * bump(t, .08, .36)), gaze(p, 0, -14 * ss(.25, .5, t))), events=dict(clack=.10))
    f.clip('hot', .8, loop=True, fn=lambda p, t, u: (st(p, 1 + .03 * wave(u, 2), 1 + .03 * wave(u, 2)), lids_(p, -14 + 3 * wave(u, 2)), gaze(p, 5 * np.sin(TAU * 2 * u), -14 + 4 * np.cos(TAU * 2 * u)), p.size('mouth', 1 + .10 * wave(u, 2)), p.rot('body', 0, 0, 1.0 * wave(u, 2) if k == 'trem' else 0), p.squash('body', 1 + .02 * wave(u, 2))))
    f.clip('up', .4, fn=lambda p, t, u: (st(p, key(t, (0, 1), (.06, 1.05), (.20, -.10, 'in'), (.30, .04), (.4, 0)), key(t, (0, 1), (.12, 1), (.20, 0)), -.4 * bump(t, .14, .36)), lids_(p, -14 * (1 - u) + 60 * bump(t, .12, .34)), gaze(p, 0, -14 * (1 - u))), events=dict(clack=.20))
    f.point('top', 'cap', (0, .92, CZ), model=True); return f


for _k in STOMP: IT['stomp_' + _k] = (lambda k: lambda: stomp(k))(_k)


@scene
def pedallamp():
    """The lamp between the pedals: a jewel in a ring. Dark, one of four colors, or the green of the click with its crown of rays."""
    f = T('pedallamp', 1.1, 'fuzz wah echo trem warn', height=1.1, tris=(600, 4000), tex=1024, pen=.0065, accent='#5cff8a', show=dict(close=dict(clip='fuzz', t=0, yaw=20, pitch=14, zoom=1.2, at=(0, .55, 0)), close2=dict(clip='warn', t=.1, yaw=-20, pitch=14, zoom=1.1, at=(0, .6, 0)))); f.bone('gem', 'root', (0, .62, 0)); C = V3(0, .62, 0)
    f.add('foot', turned([(0, 0), (.46, 0), (.50, .03), (.50, .09), (.44, .14), (.28, .18), (.20, .26), (.20, .34), (.30, .42), (0, .42)], 22), 'coat', 'root'); f.add('cup', turned([(.22, .38), (.36, .42), (.40, .50), (.40, .58), (.35, .60), (.30, .52)], 20), 'steel', 'root', line=.8, contact=.5)
    D = turned([(0, .44), (.33, .52), (.36, .62), (.34, .76), (.25, .89), (.12, .955), (0, .965)], 12, edge=20); f.add('gem', D, 'gem', 'gem', contact=0); D2 = turned([(0, .592), (.366, .596), (.385, .64), (.366, .78), (.27, .915), (.13, .985), (0, .995)], 14, edge=60)
    LAMP = dict(fuzz='#ff8a1a', wah='#c8f01a', echo='#3aa0ff', trem='#c070ff', warn='#3dff7a')
    for q, c in LAMP.items(): f.bone(q, 'gem', tuple(C)); f.add(q, D2, 'l' + q, q, line=.8, contact=0, dens=.5); glow(f, 'l' + q, c)
    f.bone('rays', 'warn', tuple(C)); f.add('rays', merge(*[horn(C + V3(np.sin(a), np.cos(a), 0) * .46, C + V3(np.sin(a), np.cos(a), 0) * .60, .040, n=4, rows=2, flat=.5) for a in np.linspace(-1.9, 1.9, 9)]), 'lwarn', 'rays', line=.7, contact=0, dens=.5); f.coat('coat', '#5a3ad0', shade='#1c1060', hi='#b8a0ff', shine=.4, **N0); f.coat('steel', '#ffc23a', shade='#a8502a', hi='#fff4b8', shine=.7, **N0); f.coat('gem', '#4a4490', shade='#221a5a', hi='#b0aaf4', shine=.9, ao=0, crease=.2, **N0)

    def st(p, **k): [on(p, q, k.get(q, 0)) for q in LAMP]
    f.clip('idle', .4, loop=True, fn=lambda p, t, u: st(p)); [f.clip(q, .8, loop=True, fn=(lambda q: lambda p, t, u: (st(p, **{q: 1 + .025 * wave(u)}), p.rot('gem', 0, 0, 0)))(q)) for q in LAMP if q != 'warn']
    f.clip('warn', .5, loop=True, fn=lambda p, t, u: (st(p, warn=1.02 if u < .5 else 0), p.size('rays', 1 + .10 * np.sin(np.pi * min(u * 2, 1))), p.size('gem', 1 + .03 * (u < .5)))); f.point('lamp', 'gem', tuple(C), model=True); return f


# ================================================================================================ 03 and 10: the end of a cable
CABLE = dict(low=('#8a4dff', '#2f1290', '#dcc4ff'), echo=('#2f8dff', '#1c1f96', '#b0e4ff'), hook=('#ff8a1a', '#96283a', '#ffe0a0'), power=('#ff3a3a', '#8a0c4a', '#ffc0b0'), beat=('#2fcf6a', '#0c5a5a', '#c8ffd0'))
SIGN = dict(low=[[(-.075, -.03), (-.045, .03), (-.015, -.03), (.015, .03), (.045, -.03), (.075, .03)]], echo=[[(-.05 + .045 * i + .022 * np.cos(a), .05 * np.sin(a)) for a in np.linspace(-1.2, 1.2, 7)] for i in range(3)], hook=[[(.02, .06), (.02, -.02), (0, -.05), (-.035, -.05), (-.055, -.02), (-.05, .01)]], power=[[(.02, .06), (-.03, .0), (.025, .0), (-.02, -.06)]], beat=[[(-.05, -.05), (-.05, .05)], [(0, -.05), (0, .02)], [(.05, -.05), (.05, .05)]])


def cable(k):
    """The end of a guitar cable as long as a leg, held like a ram; the eyes look back at the one who carries it. Five colors, five signs."""
    c, sh, hi = CABLE[k]; f = Prop('cable_' + k, 'THE CABLE', kind='scene', floor=F10, size=1.45, height=.4, radius=.2, need='wiggle in hot', light=(-.4, .74, .40), pen=.0042, accent=c, outline=.8, pitch=6, open_=.9, fps=30, tris=(1200, 6000), tex=1024, show=frames(dict(views=((205, 20), (90, 6), (30, 12), (180, 24)), close=dict(yaw=205, pitch=30, zoom=1.9, at=(0, 0, -.2)), close2=dict(clip='hot', t=.1, yaw=40, pitch=14, zoom=1.4, at=(0, 0, .25)), strip=(210, 22))))
    f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, 0, 0)); f.bone('nose', 'body', (0, 0, .28)); f.bone('spark', 'nose', (0, 0, .78)); f.bone('tail', 'body', (0, 0, -.40)); f.bone('tail1', 'tail', (0, 0, -.56))
    f.add('barrel', turned([(0, -.420), (.086, -.420), (.104, -.405), (.110, -.36), (.110, .10), (.114, .125), (.108, .140), (.140, .165), (.148, .19), (.148, .245), (.136, .265), (.095, .280), (0, .282)], 24, **Z), 'coat', 'body', contact=.4, dens=1.1)
    f.add('grips', merge(*[turned([(.108, -.075), (.120, -.070), (.114, -.045), (.122, -.022), (.114, 0), (.122, .022), (.114, .045), (.120, .070), (.108, .075)], 20, at=(0, 0, z), **Z) for z in (-.235, .065)]), 'yellow', 'body', contact=.4, line=.8)
    f.add('shaft', turned([(0, .27), (.058, .27), (.058, .62), (.050, .625), (.050, .640), (.058, .645), (.058, .672), (.046, .690), (.056, .716), (.052, .745), (.024, .775), (0, .780)], 18, **Z), 'steel', 'nose', contact=.3); f.add('rings', merge(*[turned([(.056, -.011), (.0605, -.011), (.0605, .011), (.056, .011)], 18, at=(0, 0, z), **Z) for z in (.43, .55)]), 'dark', 'nose', line=.4, contact=0)
    f.add('boot', merge(*[turned([(.050, -.016), (r, -.012), (r, .012), (.050, .016)], 16, at=(0, 0, z), **Z) for z, r in ((-.440, .080), (-.485, .074), (-.530, .068), (-.575, .062), (-.618, .056))], turned([(.042, -.65), (.050, -.42)], 12, **Z)), 'cord', Chain(['body', 'tail', 'tail1'], (0, 0, -.72)), contact=.4, line=.8); f.add('cord', pipe([(0, 0, -.60), (0, 0, -.66), (0, 0, -.74)], .044, 12, 3, cap='flat'), 'cord', 'tail1', contact=.3)
    for s, q, o in ((-1, 'L', 34), (1, 'R', 24)): eye9(f, 'eye' + q, (s * .062, .098, -.085), .054, 'body', deg=(-40, 180, 0), iris='#ffd21f', pupil=.40, irisr=.66, white='#fffdf0', lid=hi, lidopen=o, lidtilt=0, glow=.7, both=False, n=13, dens=1.5); wide(f, 'eye' + q)
    f.add('zap', merge(*[pipe([V3(0, 0, .76), V3(np.cos(a) * .10, np.sin(a) * .10, .80 + .03 * (i % 2)), V3(np.cos(a + .5) * .15, np.sin(a + .5) * .15, .78), V3(np.cos(a + .2) * .25, np.sin(a + .2) * .25, .86)], [.026, .024, .018, .003], 4, 4, flat=.5, smooth=False) for i, a in enumerate(np.linspace(0, TAU, 6, endpoint=False))]), 'zap', 'spark', line=.7, contact=0, dens=.6)
    f.coat('coat', c, shade=sh, hi=hi, shine=.6, glow=.08, scuff=.3); f.coat('steel', '#dfe4ff', shade='#5a58b8', hi='#ffffff', shine=.9, **N0); f.coat('dark', '#33227a', shade='#140c3e', hi='#9a90ff', shine=.2, **N0); f.coat('cord', c, shade=sh, hi=hi, shine=.3, **N0); yellow(f, 'yellow'); glow(f, 'zap', '#fff2a0')

    @f.under
    def pat(t):
        P = t.P; m = t.at('coat'); a = np.arctan2(P[:, 0], P[:, 1]); t.fill(m * (P[:, 2] > .18) * (P[:, 2] < .25) * (np.mod(a / TAU * 14, 1) < .4), hi); t.fill(m * (np.abs(P[:, 2] + .385) < .012), '#fff2d0')
        for s in (-1, 1):                                                                                                         # its sign on both flanks
            u, v = -s * (P[:, 2] + .085) * s, P[:, 1]; g = m * (P[:, 0] * s > .02); t.fill(g * t.edge(np.hypot(u, v) - .076), '#fff2d0'); d = np.full(len(P), 9.)
            for L in SIGN[k]:
                for q, w in zip(L[:-1], L[1:]): q, w = V3(*q) * .80, V3(*w) * .80; e = w - q; h = np.clip(((u - q[0]) * e[0] + (v - q[1]) * e[1]) / max(e @ e, 1e-9), 0, 1); d = np.minimum(d, np.hypot(u - q[0] - h * e[0], v - q[1] - h * e[1]))
            t.fill(g * t.edge(d - .010), sh)

    @f.over
    def ink(t): [flat(f, t, e, hi, lines=()) for e in ('eyeL', 'eyeR')]
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: (on(p, 'spark', 0), p.move('spark', z=-.05), lids_(p, -66 * bump(u, .5, .57)), gaze(p, 12 * wave(u, 1, .1), 0), p.rot('tail', 3 * wave(u), 4 * wave(u, 1, .2)), p.size('body', 1 + .008 * wave(u))))
    f.clip('wiggle', 1.0, loop=True, fn=lambda p, t, u: (on(p, 'spark', .42 * max(0, wave(u, 3))), p.rot('body', 2 * wave(u, 2), 4 * wave(u), 7 * wave(u, 1, .25)), p.rot('tail', 9 * wave(u, 1, .4), 12 * wave(u, 1, .3)), lids_(p, 14), gaze(p, 18 * wave(u), 14 * wave(u, 1, .25))))

    def inn(p, t, u): k_ = key(t, (0, 0), (.05, -.20, 'ease'), (.12, 1, 'in'), (.20, .93), (.5, 1)); z = bump(t, .10, .44); p.move('body', z=.55 * k_); p.size('body', 1 + .10 * z, None, 1 - .10 * bump(t, .11, .26)); p.rot('body', 0, 0, 4 * np.sin(t * 110) * z); on(p, 'spark', 1.5 * bump(t, .08, .34)); lids_(p, 30 * z); p.rot('tail', 14 * z * np.sin(t * 60), 12 * z * np.cos(t * 50))
    f.clip('in', .5, fn=inn, events=dict(spark=.12)); f.clip('hot', .8, loop=True, fn=lambda p, t, u: (p.move('body', z=.55), on(p, 'spark', .55 + .25 * wave(u, 4)), p.size('body', 1 + .015 * wave(u, 2)), lids_(p, 26 + 5 * wave(u, 2)), gaze(p, 0, 12), p.rot('tail', 4 * wave(u, 2), 0)))
    for n, z in (('gripL', -.235), ('gripR', .065)): f.point(n, 'body', (0, 0, z), model=True)
    f.point('tip', 'nose', (0, 0, .78), model=True); f.point('tail', 'tail1', (0, 0, -.74), model=True); return f


for _k in CABLE: IT['cable_' + _k] = (lambda k: lambda: cable(k))(_k)


@scene
def jackhole():
    """The hole every cable dreams of: a big nut on the wall with sleepy eyes, wide awake when a plug comes near."""
    f = T('jackhole', 2.0, 'call in hot', height=2.0, radius=1., tris=(900, 5000), tex=1024, pen=.0095, accent='#ffd61a', show=dict(close=dict(yaw=18, pitch=6, zoom=1.2), close2=dict(clip='hot', t=.2, yaw=-20, pitch=6, zoom=1.1))); HY = -.16; f.bone('body', 'root', (0, 0, 0)); f.bone('ring', 'body', (0, HY, .24)); f.bone('fire', 'body', (0, HY, .30))
    f.add('plate', turned([(0, 0), (.96, 0), (1.0, .03), (1.0, .08), (.94, .12), (0, .13)], 30, **Z), 'coat', 'body'); f.add('nut', turned([(.40, .10), (.74, .10), (.78, .15), (.78, .24), (.72, .30), (.50, .30), (.44, .27), (.44, .12)], 6, edge=16).at(deg=(90, 0, 0)).at((0, HY, 0)), 'steel', 'body', contact=.6)
    f.add('collar', ring((0, HY, .30), .47, .062, 26, 7, (90, 0, 0)), 'yellow', 'ring', contact=.4); f.add('hole', turned([(0, .13), (.43, .13), (.43, .285), (.36, .20), (0, .15)], 22, at=(0, HY, 0), **Z), 'throat', 'body', contact=0, line=.4); f.add('fire', ring((0, HY, .325), .47, .085, 26, 7, (90, 0, 0)), 'fire', 'fire', contact=0, line=.9, dens=.5)
    face(f, .29, .62, .17, .195, 'body', '#6a4ae0', deg=(0, 0, 0), iris='#ff9a2a', op=(16, 22), pupil=.40); f.add('brow', same([pipe([(s * .12, .84 + .02 * s, .21), (s * .29, .90 + .02 * s, .23), (s * .48, .83, .20)], [.018, .036, .016], 7, 7) for s in (-1, 1)]), 'dark', 'body', line=.8, contact=.3)
    f.coat('coat', '#6a4ae0', shade='#241478', hi='#c8b4ff', shine=.3); f.coat('steel', '#c8d0ff', shade='#4a48a8', hi='#ffffff', shine=.7, **N0); f.coat('throat', '#1c0c3a', shade='#0c0620', light=0, **N0); f.coat('dark', '#2a1a6a', shade='#120a3a', hi='#8a80ff', **N0); yellow(f, 'yellow'); glow(f, 'fire', '#ffb02a')

    @f.under
    def pat(t): P = t.P; m = t.at('coat'); r = np.hypot(P[:, 0], P[:, 1]); t.fill(m * t.line(r - .90, .012) * (P[:, 2] > .08), '#b49cff'); [t.fill(m * t.edge(np.hypot(P[:, 0] - x, P[:, 1] - y) - .055), '#2a1a6a') for x, y in ((-.80, -.38), (.80, -.38))]
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (on(p, 'fire', 0), lids_(p, 34 + 8 * wave(u)), gaze(p, 8 * wave(u, 1, .2), 6))); f.clip('call', 1.0, loop=True, fn=lambda p, t, u: (on(p, 'fire', 0), p.size('ring', 1 + .13 * max(0, wave(u, 1)), None, 1.2 + .5 * max(0, wave(u, 1))), p.move('ring', z=.05 * max(0, wave(u, 1))), lids_(p, -20), gaze(p, 0, 16 + 3 * wave(u))))
    f.clip('in', .5, fn=lambda p, t, u: (on(p, 'fire', key(t, (0, 0), (.10, 0), (.16, 1.25, 'out'), (.5, 1))), p.size('ring', 1 - .20 * bump(t, .04, .22) + .18 * bump(t, .14, .44)), p.move('body', z=-.05 * bump(t, .06, .30)), lids_(p, 60 * bump(t, .05, .30) - 22 * u), gaze(p, 0, 16)), events=dict(clack=.10)); f.clip('hot', 1.0, loop=True, fn=lambda p, t, u: (on(p, 'fire', 1 + .05 * wave(u, 2)), lids_(p, 30 + 6 * wave(u)), gaze(p, 6 * wave(u), 12))); f.point('hole', 'body', (0, HY, .30), model=True); return f


# ================================================================================================ 05 to 08: a valve, a cymbal, a truck, a fuse
@scene
def valve():
    """A radio valve who sleeps, warms up, gets far too hot and goes off like a jar of pickles."""
    f = T('valve', 1.7, 'warm hot burst dead', height=1.7, radius=.5, tris=(1200, 6500), tex=1024, pen=.0085, accent='#ff8a2a', show=dict(close=dict(clip='warm', t=.3, yaw=20, pitch=8, zoom=1.3, at=(0, .85, 0)), close2=dict(clip='hot', t=.1, yaw=-20, pitch=10, zoom=1.2, at=(0, .85, 0)), strip=(20, 10))); f.bone('body', 'root', (0, 0, 0)); f.bone('dome', 'body', (0, .46, 0)); f.bone('coil', 'dome', (0, .92, 0)); f.bone('fire', 'dome', (0, .92, 0)); f.bone('stump', 'body', (0, .46, 0))
    DP = [(.36, .42), (.42, .52), (.455, .70), (.455, 1.10), (.42, 1.30), (.32, 1.45), (.18, 1.54), (.10, 1.60), (.045, 1.68), (0, 1.70)]; f.add('foot', turned([(0, 0), (.47, 0), (.52, .04), (.52, .13), (.46, .18), (.42, .22), (.42, .32), (.46, .36), (.46, .43), (.40, .46), (0, .46)], 24), 'coat', 'body'); f.add('bands', ring((0, .27, 0), .43, .030, 22, 6), 'brass', 'body', line=.7, contact=.4)
    f.add('dome', turned(DP, 22, edge=50), 'glass', 'dome', contact=0); f.add('fire', turned([(0, .47)] + [(r * 1.035 + .004, .92 + (y - .92) * 1.03) for r, y in DP[:-1]] + [(0, 1.735)], 22, edge=50), 'fire', 'fire', contact=0, dens=.8, line=.9)
    f.add('coil', merge(*[ring((0, y, 0), .462 if y > .6 else .440, .030, 20, 5) for y in (.58, .665, 1.255)]), 'warm', 'coil', contact=0, line=.6, dens=.6); JA = np.linspace(0, TAU, 9)[:-1]; f.add('stump', merge(turned([(.36, .42), (.42, .50), (.44, .58), (.40, .58), (.36, .50)], 18), *[horn((np.sin(a) * .415, .55, np.cos(a) * .415), (np.sin(a) * .44, .70 + .12 * ((i * 3) % 4) / 3, np.cos(a) * .44), .085, n=4, rows=2, flat=.45, up=(np.sin(a), 0, np.cos(a))) for i, a in enumerate(JA)]), 'glass', 'stump', contact=.4, line=.9)
    f.add('wick', merge(wire([(-.10, .44, 0), (-.12, .62, .02), (-.02, .70, 0)], .018, 5, 6, cap='round'), wire([(.10, .44, 0), (.13, .58, -.02), (.20, .66, .02)], .018, 5, 6, cap='round')), 'dark', 'stump', line=.6, contact=.3)
    SH = [(a, y) for a, y in zip(np.linspace(.2, TAU + .2, 8)[:-1], (.80, 1.15, .95, 1.30, .75, 1.20, 1.0))]
    for i, (a, y) in enumerate(SH): q = V3(np.sin(a) * .36, y, np.cos(a) * .36); f.bone('s%d' % i, 'body', tuple(q)); f.add('shard%d' % i, plate([(-.13, -.12), (.10, -.15), (.15, .07), (-.02, .19)], .035, .008, at=q, deg=(0, np.degrees(a), 40 * i)), 'glass', 's%d' % i, line=.7, contact=0, dens=.6)
    face(f, .165, 1.02, .355, .135, 'dome', '#8fe0f0', iris='#ff9a2a', op=(40, 40), pupil=.40, deg=(0, 0, 14)); f.bone('mouth', 'dome', (0, .78, .44)); f.add('mouth', globe((0, .78, .435), (.085, .040, .030), 12, 6), 'throat', 'mouth', contact=0, line=.6)
    f.coat('coat', '#7a3ad8', shade='#2a1080', hi='#d0b0ff', shine=.4); f.coat('brass', '#ffc23a', shade='#a8502a', hi='#fff4b8', shine=.7, **N0); f.coat('glass', '#8fdcf0', shade='#3f86d8', hi='#ffffff', shine=.6, glow=.15, dots=.5, ao=0, crease=.2, **N0); f.coat('dark', '#33227a', shade='#140c3e', **N0); f.coat('throat', '#3a0a3c', shade='#1c0424', light=0, **N0); glow(f, 'warm', '#ff8a2a'); glow(f, 'fire', '#ff6a1a', dots=.5, solid=.3, shade='#ffc23a')

    @f.under
    def pat(t):
        P = t.P; a = np.arctan2(P[:, 0], P[:, 2]); g = t.at('glass') * (P[:, 1] > .60) * (np.linalg.norm(P[:, [0, 2]], axis=1) > .28); b = np.abs(a) > .98; t.fill(g * b * (P[:, 1] < 1.24) * (np.abs(np.mod(a / TAU * 16, 1) - .5) < .17), '#5a7ad8'); t.fill(g * (P[:, 1] > 1.38) * (P[:, 1] < 1.62) * (P[:, 2] < .3), '#dfe8ff')
        h = t.at('fire'); t.fill(h * (t.noise(5, 2, 4) + .5 * (P[:, 1] - .9) > .56), '#ffd23a'); t.fill(h * (t.noise(5, 2, 4) + .5 * (P[:, 1] - .9) > .72), '#fff4b0')

    def st(p, dome=1., coil=0., fire=0., stump=0., shards=0.): on(p, 'dome', dome); on(p, 'coil', coil); on(p, 'fire', fire); on(p, 'stump', stump); [on(p, 's%d' % i, shards) for i in range(7)]; [p.move('s%d' % i, *(V3(0, .30, 0) - (np.sin(a) * .36, y, np.cos(a) * .36))) for i, (a, y) in enumerate(SH) if shards < .02]; p.move('dome', y=-.2 if dome < .02 else 0)
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (st(p), lids_(p, 74), p.size('dome', 1 + .012 * wave(u)), p.size('mouth', .6 + .2 * wave(u), .5 + .3 * wave(u))))
    f.clip('warm', 1.2, loop=True, fn=lambda p, t, u: (st(p, coil=1 + .03 * wave(u, 2)), lids_(p, 8 + 6 * wave(u)), gaze(p, 14 * wave(u), 0), p.squash('dome', 1 + .02 * wave(u, 2)), p.size('mouth', .8, .8 + .2 * wave(u, 2))))
    f.clip('hot', .6, loop=True, fn=lambda p, t, u: (st(p, fire=1 + .02 * wave(u, 2)), p.size('dome', 1.06 + .035 * wave(u, 2)), p.rot('dome', 2.5 * wave(u, 4), 0, 3 * wave(u, 3)), lids_(p, -34), p.size('mouth', 1.3, 2.2 + .5 * wave(u, 2)), [p.move(q, z=.045) for q in ('eyeL', 'eyeR', 'lidL', 'lidR', 'mouth')]))

    def burst(p, t, u):
        b = t < .08; st(p, 1.0 if b else 0, 0, 1.0 if b else 0, 0 if b else 1, 0 if b else 1 - .97 * ss(.45, .70, t)); p.size('dome', 1 + 3. * min(t, .08)) if b else None
        for i, (a, y) in enumerate(SH): d = V3(np.sin(a), .55 + .2 * (i % 3), np.cos(a)); q = max(t - .06, 0); p.move('s%d' % i, *(d * 2.6 * q * (1 - .45 * q) - (0, 5.2 * q * q, 0))); p.rot('s%d' % i, 700 * q, 300 * q, 500 * q)
        p.squash('body', 1 - .12 * bump(t, .08, .34))
    f.clip('burst', .7, fn=burst, events=dict(burst=.08)); f.clip('dead', .4, loop=True, fn=lambda p, t, u: st(p, 0, 0, 0, 1, 0)); f.point('top', 'body', (0, 1.72, 0), model=True); return f


@scene
def cymbal():
    """A cymbal as wide as a room: gold, hammered, on a stand. It bends, it throws you up, it rings for a while."""
    f = T('cymbal', 9.0, 'hit step ride', height=1.4, radius=4.5, tris=(900, 5000), tex=2048, pen=.026, outline=1.8, accent='#ffd61a', pitch=6, show=dict(close=dict(yaw=20, pitch=24, zoom=1.1), close2=dict(clip='hit', t=.12, yaw=-20, pitch=16, zoom=1.0), strip=(20, 14))); f.bone('disc', 'root', (0, 0, 0)); N = 36
    for i, a in enumerate(np.linspace(0, TAU, 6, endpoint=False)): f.bone('e%d' % i, 'disc', (np.sin(a) * 2.9, -.33, np.cos(a) * 2.9))
    PR = [(.16, .30), (.55, .27), (.95, .10), (1.12, -.02), (2.0, -.12), (3.1, -.28), (4.05, -.43), (4.5, -.52), (4.5, -.575), (4.05, -.50), (3.1, -.35), (2.0, -.19), (1.12, -.09), (.95, .02), (.16, .20)]

    def W(V):
        r = np.hypot(V[:, 0], V[:, 2]); a = np.arctan2(V[:, 0], V[:, 2]); k = ss(1.2, 4.2, r) * .9; o = {'disc': 1 - k}
        for i in range(6): d = np.abs(np.mod(a - i * TAU / 6 + np.pi, TAU) - np.pi) / (TAU / 6); o['e%d' % i] = k * np.clip(1 - d, 0, 1)
        return o
    f.add('disc', turned(PR, N, edge=60), 'gold', W, contact=.2); f.add('stand', merge(turned([(.13, -3.0), (.13, -.12), (.34, -.10), (.34, .00), (.13, .02)], 14), turned([(.12, .18), (.36, .20), (.38, .34), (.32, .42), (.12, .42)], 16).zoned('felt'), turned([(0, .40), (.20, .40), (.22, .62), (.15, .70), (.13, .98), (0, 1.02)], 12).zoned('steel'), *[plate(Comicpts([(0, 0), (s * .20, .02), (s * .56, .20), (s * .62, .44), (s * .40, .46), (s * .12, .24)], 2), .10, .025).at((s * .12, .52, 0)).zoned('steel') for s in (-1, 1)]), 'steel', 'root', contact=.4)
    f.coat('gold', '#ffc21f', shade='#b8481c', hi='#fff6b8', shine=.55, glow=.12, dots=.5, scuff=.3, grime=0); f.coat('felt', '#e8283c', shade='#7a0a4e', hi='#ff9a90', **N0); f.coat('steel', '#c8d0ff', shade='#4a48a8', hi='#ffffff', shine=.7, **N0)

    @f.under
    def pat(t):
        P = t.P; m = t.at('gold'); r = np.hypot(P[:, 0], P[:, 2]); a = np.arctan2(P[:, 0], P[:, 2]); g = m * (r > 1.12); t.fill(g * (np.abs(np.mod(r / .30, 1) - .5) < .10), '#e8921a'); t.fill(g * (np.abs(np.sin(a * 2 + .5)) ** 24 > .35) * (r < 4.4), '#fff0a0'); t.fill(m * (np.abs(r - 4.25) < .045), '#c8601a'); t.fill(m * (np.abs(r - 1.12) < .04), '#b8481c')
        [t.fill(m * t.edge(np.hypot(P[:, 0] - np.sin(b) * q, P[:, 2] - np.cos(b) * q) - s), '#f0a81a') for b, q, s in ((.4, 2.2, .16), (1.3, 3.2, .20), (2.2, 1.8, .14), (3.0, 3.5, .18), (3.9, 2.5, .2), (4.8, 3.1, .15), (5.7, 1.9, .17), (5.2, 3.8, .14), (.9, 3.9, .15))]

    def wob(p, k, ph, a=9.): p.rot('disc', a * k * np.sin(ph), 0, a * .8 * k * np.sin(ph * 1.13 + .8)); [p.move('e%d' % i, y=.20 * k * np.sin(ph * 2.1 + i * TAU / 3)) for i in range(6)]
    f.clip('idle', 3.0, loop=True, fn=lambda p, t, u: p.rot('disc', .8 * wave(u), 0, .7 * wave(u, 1, .25)))
    f.clip('hit', 2.0, fn=lambda p, t, u: (wob(p, np.exp(-1.9 * t) * (1 - ss(1.6, 2., t)) * ss(0, .05, t), TAU * 3.1 * t), p.move('disc', y=-.34 * bump(t, 0, .12) + .20 * bump(t, .10, .30)), [p.move('e%d' % i, y=-.42 * bump(t, 0, .13) + .34 * bump(t, .10, .32)) for i in range(6)]), events=dict(bounce=.06))
    f.clip('step', .8, fn=lambda p, t, u: (wob(p, .32 * np.exp(-4 * t) * (1 - ss(.6, .8, t)) * ss(0, .04, t), TAU * 3 * t), p.move('disc', y=-.08 * bump(t, 0, .16)))); f.clip('ride', 1.2, loop=True, fn=lambda p, t, u: (p.rot('disc', 2.2 * wave(u), 0, 2.2 * wave(u, 1, .25)), [p.move('e%d' % i, y=.06 * wave(u, 2, i / 6)) for i in range(6)])); f.point('top', 'disc', (0, -.22, 2.4), model=True); return f


@scene
def toytruck():
    """A tin pickup with a key in its back, headlights for eyes and far more courage than springs."""
    f = T('toytruck', 4.6, 'drive honk crash nod', height=2.3, radius=1.6, tris=(3000, 9000), tex=2048, pen=.0145, outline=1.1, accent='#ff4a3a', pitch=6.5, show=dict(views=((0, 6), (38, 14), (90, 6), (215, 22)), close=dict(yaw=24, pitch=8, zoom=1.35, at=(0, 1.0, .6)), close2=dict(yaw=205, pitch=26, zoom=1.2, at=(0, 1.0, -.5)), strip=(35, 12)))
    f.bone('body', 'root', (0, .62, 0)); f.bone('mouth', 'body', (0, .86, 2.24)); f.bone('key', 'body', (0, 1.32, -2.24)); f.bone('hood', 'body', (0, 1.30, .65)); WH = {}
    for z, q in ((1.42, 'F'), (-1.36, 'B')):
        for s, r in ((-1, 'L'), (1, 'R')): WH[q + r] = V3(s * .98, .46, z); f.bone('w' + q + r, 'root', tuple(WH[q + r]))
    B = Sculpt(res=.046, zone='red', bone='body'); B.add(bx((0, .86, 0), (1.92, .56, 4.36), .20)).add(bx((0, 1.12, 1.52), (1.66, .50, 1.40), .26), .10).add(bx((0, 1.62, .30), (1.68, 1.10, 1.24), .30), .10).cut(bx((0, 1.42, -1.34), (1.50, 1.0, 1.66), .08), .04, 'bed')
    for q in WH.values(): B.cut(cyl((q[0], q[1], q[2]), .60, .60, .05, (0, 0, 90)), .04, 'dark')
    B.cut(bx((0, 1.78, .30), (1.86, .52, .78), .12), .03, 'glass').cut(bx((0, 1.78, .96), (1.36, .52, .14), .06), .03, 'glass').cut(bx((0, 1.78, -.36), (1.24, .46, .14), .06), .03, 'glass'); B.add(bx((0, 1.78, .30), (1.70, .50, .92), .12), .01, 'glass'); f.sculpt('body', B, tris=3000, weights='body', contact=.5)
    f.add('sides', same([rounded((.10, .46, 1.74), .035, at=(s * .86, 1.32, -1.34)) for s in (-1, 1)]), 'red', 'body', contact=.4); f.add('gate', rounded((1.72, .46, .10), .035, at=(0, 1.32, -2.18)), 'red', 'body', contact=.4); f.add('rails', same([pipe([(s * .86, 1.62, -.58), (s * .86, 1.64, -1.3), (s * .86, 1.62, -2.10)], .055, 7, 4) for s in (-1, 1)]), 'yellow', 'body', contact=.3, line=.8)
    f.add('bumper', pipe([(-.94, .60, 2.08), (-.66, .58, 2.34), (0, .58, 2.42), (.66, .58, 2.34), (.94, .60, 2.08)], .115, 9, 10), 'yellow', 'body', contact=.4); f.add('rear', rounded((1.80, .17, .15), .06, at=(0, .62, -2.26)), 'steel', 'body', contact=.4); f.add('hook', pipe([(0, .60, -2.30), (0, .60, -2.52), (0, .72, -2.62), (0, .84, -2.52)], [.055, .06, .055, .03], 7, 8), 'yellow', 'body', contact=.3, line=.8)
    TY = lambda q: merge(turned([(0, -.17), (.28, -.17), (.42, -.17), (.46, -.12), (.46, .12), (.42, .17), (.28, .17), (0, .17)], 20, at=q, **X), *[turned([(0, .16), (.26, .16), (.24, .22), (.10, .24), (.08, .29), (0, .30)], 12, at=q, axis=(np.sign(q[0]), 0, 0)).zoned('steel')])                                  # noqa: E731
    for n, q in WH.items(): f.add('tire' + n, TY(q), 'tire', 'w' + n, contact=.4)
    face(f, .56, 1.24, 2.10, .30, 'body', '#e0302a', deg=(-4, 0, 6), iris='#3ac8ff', op=(40, 46), tilt=-4, pupil=.42, n=16, dens=1.2); f.add('rims', same([ring((s * .56, 1.24, 2.10), .315, .045, 20, 6, (86, 0, s * -6)) for s in (-1, 1)]), 'steel', 'body', line=.8, contact=.4)
    f.add('grin', plate(Comicpts([(-.52, .10), (0, .02), (.52, .10), (.40, -.13), (0, -.20), (-.40, -.13)], 3), .10, .02, at=(0, .92, 2.20)), 'dark', 'mouth', contact=.3); f.add('teeth', merge(*[rounded((.115, .17 - .10 * abs(x), .05), .015, at=(x, .885 + .12 * x * x, 2.255)) for x in np.linspace(-.33, .33, 6)]), 'steel', 'mouth', line=.5, contact=.2)
    f.add('key', merge(pipe([(0, 1.32, -2.18), (0, 1.32, -2.62)], .055, 8, 2), *[ring((s * .24, 1.32, -2.70), .20, .062, 14, 6, (90, 0, 0)) for s in (-1, 1)], globe((0, 1.32, -2.68), (.10, .10, .09), 9, 6)), 'yellow', 'key', contact=.3); f.add('horn', same([turned([(.03, 0), (.045, .30), (.13, .42), (.10, .42), (0, .30)], 12, at=(s * .22, 2.27, .22), axis=(0, .06, 1)) for s in (-1, 1)]), 'steel', 'body', contact=.4, line=.8); f.add('note', turned([(0, 0), (.22, 0), (.22, .03), (0, .035)], 18, at=(0, 1.40, 1.30), axis=(0, 1, .06)), 'cream', 'hood', contact=.3, line=.7)
    f.coat('red', '#ff4030', shade='#8a0f48', hi='#ffc09a', shine=.6, glow=.06, scuff=.6); f.coat('bed', '#c82a3a', shade='#5a0a48', hi='#ff9a80', shine=.2); f.coat('glass', '#8fe4ff', shade='#2f6ac8', hi='#ffffff', shine=.8, glow=.15, **N0); f.coat('dark', '#33227a', shade='#140c3e', hi='#8a80ff', **N0); f.coat('tire', '#3a2f86', shade='#150c40', hi='#8a84e8', **N0); f.coat('steel', '#d4dcff', shade='#5250b0', hi='#ffffff', shine=.7, **N0); f.coat('cream', '#fff0d0', shade='#c87a7a', **N0); yellow(f, 'yellow')

    @f.under
    def pat(t):
        P = t.P; m = t.at('red'); t.fill(m * (np.abs(P[:, 1] - .90) < .075) * (np.abs(P[:, 0]) > .8), '#fff0d0'); t.fill(m * (np.abs(P[:, 0]) < .30) * (np.abs(P[:, 0]) > .20) * (P[:, 1] > 1.18), '#fff0d0'); b = t.at('bed'); t.fill(b * t.line(np.mod(P[:, 0] / .25, 1) - .5, .05), '#8a1a48'); d = P[:, [0, 2]] - (0, 1.30); s = [(np.sin(a) * r, np.cos(a) * r) for a, r in zip(np.linspace(0, TAU, 11)[:-1], [.17, .075] * 5)]; t.fill(t.at('cream') * t.edge(pdist(d[:, 0], d[:, 1], s)), '#ff4030')
        w = t.at('tire'); q = np.minimum(np.abs(P[:, 2] - 1.42), np.abs(P[:, 2] + 1.36)); c = np.where(P[:, 2] > 0, 1.42, -1.36); a = np.arctan2(P[:, 1] - .46, P[:, 2] - c); r = np.hypot(P[:, 1] - .46, P[:, 2] - c); t.fill(w * (r > .43) * (np.mod(a / TAU * 18, 1) < .35), '#150c40'); t.fill(w * t.line(r - .34, .022), '#fff0d0')

    def wh(p, a): [p.rot('w' + n, a) for n in WH]
    f.clip('idle', 1.6, loop=True, fn=lambda p, t, u: (p.move('body', y=.015 * wave(u, 4)), p.rot('body', .5 * wave(u, 2), 0, .4 * wave(u, 4)), p.rot('key', 0, 0, 90 * u * 2), lids_(p, 74 * bump(u, .5, .57)), gaze(p, 12 * wave(u), 0)))
    f.clip('drive', .4, loop=True, fn=lambda p, t, u: (wh(p, 360 * u / 1.0), p.move('body', y=.04 * wave(u, 2)), p.rot('body', -2 + 1.2 * wave(u, 2, .2), 0, 1.4 * wave(u)), p.rot('key', 0, 0, 180 * u * 2), lids_(p, 14), p.size('mouth', 1 + .04 * wave(u, 2))))
    f.clip('honk', .5, fn=lambda p, t, u: (p.squash('body', 1 + .10 * bump(t, .02, .26)), p.rot('body', -5 * bump(t, .02, .30)), p.size('mouth', 1 + .12 * bump(t, .02, .30), 1 + .9 * bump(t, .02, .30), 1), lids_(p, 60 * bump(t, .03, .30))), events=dict(honk=.05))
    f.clip('crash', .8, fn=lambda p, t, u: (p.rot('body', 15 * bump(t, .06, .36) - 5 * bump(t, .32, .56), 0, 4 * np.sin(t * 50) * bump(t, .10, .5)), p.move('body', y=.16 * bump(t, .06, .40), z=.12 * bump(t, .04, .24)), p.size('body', 1 + .07 * bump(t, .08, .26), None, 1 - .14 * bump(t, .08, .26)), [p.move('w' + n, y=.30 * bump(t, .08, .40)) for n in ('BL', 'BR')], lids_(p, 74 * bump(t, .06, .42)), p.size('mouth', 1, 1 + .8 * bump(t, .08, .5), 1), p.rot('key', 0, 0, 200 * ss(.1, .6, t) * (1 - ss(.6, .8, t)) if False else 180 * ss(.1, .7, t))), events=dict(land=.10))
    f.clip('nod', .8, fn=lambda p, t, u: (p.rot('body', 6 * bump(t, .02, .34) + 6 * bump(t, .36, .70)), lids_(p, 40 * bump(t, .05, .75)), p.size('mouth', 1 + .10 * bump(t, .1, .7)))); f.point('seat1', 'body', (-.42, .96, -.95), model=True); f.point('seat2', 'body', (.42, .96, -1.75), model=True); f.point('bed', 'body', (0, .96, -1.34), model=True); f.point('hood', 'body', (0, 1.42, 1.45), model=True); f.point('hook', 'body', (0, .72, -2.62), model=True); return f


@scene
def fuse():
    """A glass fuse as long as an arm, with a burned wire and two brass boots. Grab it by the yellow rings."""
    f = Prop('fuse', 'THE FUSE', kind='scene', floor=F10, size=1.3, height=.32, radius=.2, need='in lit', light=(-.35, .75, -.30), pen=.0042, accent='#ffb02a', outline=.8, pitch=6, open_=.9, tris=(700, 4500), tex=1024, show=frames(dict(views=((200, 24), (90, 6), (20, 14), (180, 50)), close=dict(yaw=200, pitch=26, zoom=1.5), close2=dict(clip='lit', t=.2, yaw=195, pitch=24, zoom=1.4), strip=(200, 24))))
    f.bone('root', None, (0, 0, 0)); f.bone('all', 'root', (0, 0, 0)); f.bone('coal', 'all', (0, 0, 0)); f.bone('fire', 'all', (0, 0, 0)); f.add('caps', same([turned([(0, .665), (.110, .665), (.135, .640), (.140, .60), (.140, .42), (.128, .405), (.118, .40)], 20, axis=(s, 0, 0)) for s in (-1, 1)]), 'brass', 'all', contact=.4)
    f.add('grips', same([turned([(.112, .240), (.134, .245), (.126, .275), (.136, .305), (.126, .335), (.134, .365), (.112, .372)], 18, axis=(s, 0, 0)) for s in (-1, 1)]), 'yellow', 'all', contact=.4, line=.8); f.add('glass', turned([(.105, -.41), (.105, .41)], 18, **X), 'glass', 'all', contact=0); f.add('fire', turned([(.05, -.232), (.112, -.228), (.114, 0), (.112, .228), (.05, .232)], 18, **X), 'fire', 'fire', contact=0, dens=.8, line=.7)
    for s, q in ((-1, 'L'), (1, 'R')): eye9(f, 'eye' + q, (s * .068, .082, -.050), .048, 'all', deg=(-34, 180, 0), iris='#3ac8ff', pupil=.42, irisr=.66, white='#fffdf0', lid='#8fd8f0', lidopen=20 + 6 * (s > 0), lidtilt=0, glow=.7, both=False, n=12, dens=1.6); wide(f, 'eye' + q)
    f.over(lambda t: [flat(f, t, e, '#8fd8f0', lines=()) for e in ('eyeL', 'eyeR')]); f.coat('brass', '#ffb43a', shade='#a0422a', hi='#fff6c0', shine=.8, **N0); f.coat('glass', '#a8e4f4', shade='#4a6ac8', hi='#ffffff', shine=.7, glow=.15, ao=0, crease=.2, **N0); yellow(f, 'yellow'); glow(f, 'fire', '#ffb42a')

    @f.under
    def pat(t):
        P = t.P; g = t.at('glass'); z = np.arctan2(P[:, 1], P[:, 2]) * .105; w = .020 * np.sin(P[:, 0] * 40); soot = (np.abs(P[:, 0]) < .12 + .05 * t.noise(24, 2, 3)); t.fill(g * soot * (t.noise(20, 2, 6) > .34), '#4a3a78'); t.fill(g * (np.abs(np.abs(P[:, 1]) - w) < .012) * (np.abs(P[:, 0]) > .09), '#3a2f86'); h = t.at('fire'); t.fill(h * (np.abs(P[:, 1] - .03 * np.sin(P[:, 0] * 55)) < .022), '#fffbe0')

    def inn(p, t, u): z = bump(t, .13, .40); on(p, 'fire', key(t, (0, 0), (.15, 0), (.20, 1.12, 'out'), (.5, 1))); p.move('all', z=.10 * key(t, (0, 0), (.06, -.5), (.15, 1, 'in'), (.5, 1))); p.size('all', 1 + .05 * z); lids_(p, 26 * z - 30 * u); p.rot('all', 4 * np.sin(t * 90) * z)
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (on(p, 'fire', 0), lids_(p, 18 - 60 * bump(u, .4, .48)), gaze(p, 10 * wave(u), 0))); f.clip('in', .5, fn=inn, events=dict(clack=.15)); f.clip('lit', 1.0, loop=True, fn=lambda p, t, u: (p.move('all', z=.10), on(p, 'fire', 1 + .02 * wave(u, 3)), lids_(p, -30), gaze(p, 8 * wave(u), 8 * wave(u, 1, .25)), p.size('all', 1 + .008 * wave(u, 2))))
    for n, x in (('gripL', -.305), ('gripR', .305)): f.point(n, 'all', (x, 0, 0), model=True)
    return f


@scene
def fusebox():
    """The holder on the wall: two brass jaws and a hungry little face. The yellow frame pulses until its fuse is in."""
    f = T('fusebox', 1.9, 'call in lit', height=1.3, radius=.95, tris=(900, 5000), tex=1024, pen=.0085, accent='#ffd61a', show=dict(close=dict(yaw=18, pitch=8, zoom=1.3), close2=dict(clip='lit', t=.2, yaw=-18, pitch=8, zoom=1.2))); f.bone('body', 'root', (0, 0, 0)); f.bone('frame', 'body', (0, -.18, .16)); [f.bone('fire' + q, 'body', (s * .66, .40, .15)) for s, q in ((-1, 'L'), (1, 'R'))]; [f.bone('jaw' + q, 'body', (s * .58, -.18, .16)) for s, q in ((-1, 'L'), (1, 'R'))]
    f.add('back', rounded((1.86, 1.24, .16), .06, at=(0, 0, .08)), 'coat', 'body'); f.add('frame', merge(*[pipe([(sx * .86, -.48, .19), (sx * .86, .12, .19)], .040, 7, 2) for sx in (-1, 1)], *[pipe([(-.86, y, .19), (.86, y, .19)], .040, 7, 2) for y in (-.48, .12)], *[globe((sx * .86, y, .19), (.052, .052, .052), 7, 5) for sx in (-1, 1) for y in (-.48, .12)]), 'yellow', 'frame', contact=.3, line=.8)
    for s, q in ((-1, 'L'), (1, 'R')): f.add('jaw' + q, merge(rounded((.24, .20, .06), .015, at=(s * .58, -.18, .175)), *[solid(sheet(lambda u, v, d=d, s=s: np.stack([s * .58 + (u - .5) * .20, -.18 + d * np.interp(v, (0, .3, .75, 1), (.05, .175, .165, .25)), np.interp(v, (0, .3, .75, 1), (.18, .24, .40, .47))], 1), 1, 7, .034)) for d in (-1, 1)]), 'brass', 'jaw' + q, contact=.4)
    face(f, .20, .40, .17, .135, 'body', '#2ab0a8', iris='#ff8a2a', op=(30, 30), pupil=.42); f.add('lampd', same([turned([(0, 0), (.10, 0), (.10, .05), (.06, .09), (0, .10)], 14, at=(s * .66, .40, .15), **Z) for s in (-1, 1)]), 'dark', 'body', line=.8, contact=.4); [f.add('fire' + q, turned([(0, 0), (.130, 0), (.130, .070), (.085, .130), (0, .145)], 14, at=(s * .66, .40, .15), **Z), 'fire', 'fire' + q, contact=0, line=.8, dens=.6) for s, q in ((-1, 'L'), (1, 'R'))]
    f.coat('coat', '#2ab0a8', shade='#0f3f78', hi='#b8fff0', shine=.35); f.coat('brass', '#ffb43a', shade='#a0422a', hi='#fff6c0', shine=.8, **N0); f.coat('dark', '#33227a', shade='#140c3e', hi='#8a80ff', **N0); yellow(f, 'yellow'); glow(f, 'fire', '#ffb42a')

    @f.under
    def pat(t): P = t.P; m = t.at('coat') * (P[:, 2] > .12); t.fill(m * (np.abs(P[:, 0]) < .84) * (P[:, 1] < .10) * (P[:, 1] > -.46), '#0f3f78'); t.fill(m * (P[:, 1] < .06) * (P[:, 1] > -.42) * (np.abs(P[:, 0]) < .80) * (np.mod((P[:, 0] + P[:, 1]) / .16, 1) < .5), '#16508a')
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: ([on(p, q_, 0) for q_ in ('fireL', 'fireR')], lids_(p, 24 + 50 * bump(u, .5, .57)), gaze(p, 10 * wave(u), 8))); f.clip('call', 1.0, loop=True, fn=lambda p, t, u: ([on(p, q_, 0) for q_ in ('fireL', 'fireR')], p.size('frame', 1 + .045 * max(0, wave(u)), 1 + .08 * max(0, wave(u)), 1), p.move('frame', z=.06 * max(0, wave(u))), [p.rot('jaw' + q, 0, 0, 0) for q in 'LR'], p.size('jawL', 1, 1 + .16 * max(0, wave(u)), 1), p.size('jawR', 1, 1 + .16 * max(0, wave(u)), 1), lids_(p, -16), gaze(p, 0, 14)))
    f.clip('in', .4, fn=lambda p, t, u: ([p.size('jaw' + q, 1, 1 + .4 * bump(t, .02, .13) - .08 * ss(.1, .2, t), 1) for q in 'LR'], [on(p, q_, key(t, (0, 0), (.10, 0), (.16, 1.3, 'out'), (.4, 1))) for q_ in ('fireL', 'fireR')], p.move('body', z=-.03 * bump(t, .08, .26)), lids_(p, 60 * bump(t, .04, .24))), events=dict(clack=.10)); f.clip('lit', 1.0, loop=True, fn=lambda p, t, u: ([on(p, q_, 1 + .05 * wave(u, 2)) for q_ in ('fireL', 'fireR')], [p.size('jaw' + q, 1, .92, 1) for q in 'LR'], lids_(p, 16 + 5 * wave(u)), gaze(p, 0, 8))); f.point('slot', 'body', (0, -.18, .32), model=True); return f


@scene
def greenlamp():
    """The green lamp on the wall. When it blinks, one beat is left."""
    f = T('greenlamp', 1.0, 'warn shine', height=1.0, radius=.5, tris=(500, 4000), tex=1024, pen=.0060, accent='#3dff7a', show=dict(close=dict(yaw=22, pitch=8, zoom=1.2), close2=dict(clip='shine', t=.2, yaw=-22, pitch=8, zoom=1.0))); f.bone('body', 'root', (0, 0, 0)); f.bone('fire', 'body', (0, 0, .24)); f.bone('rays', 'fire', (0, 0, .24)); D = [(.29, .10), (.31, .20), (.29, .34), (.20, .46), (.09, .515), (0, .525)]
    f.add('back', turned([(0, 0), (.46, 0), (.50, .03), (.50, .08), (.44, .12), (.36, .13), (.34, .17), (.28, .17), (0, .12)], 26, **Z), 'coat', 'body'); f.add('gem', turned(D, 18, edge=40, **Z), 'gem', 'body', contact=0); f.add('fire', turned([(0, .11)] + [(r * 1.05, z * 1.02) for r, z in D[:-1]] + [(0, .55)], 18, edge=40, **Z), 'fire', 'fire', contact=0, line=.8, dens=.6)
    f.add('cage', merge(*[pipe([(np.cos(a) * r, np.sin(a) * r, z) for r, z in ((.37, .12), (.375, .30), (.28, .48), (.0, .595))], .026, 6, 8) for a in np.radians((45, 135, 225, 315))], ring((0, 0, .30), .375, .024, 20, 5, (90, 0, 0))), 'steel', 'body', contact=.2, line=.8); f.add('rays', merge(*[horn(V3(np.sin(a), np.cos(a), 0) * .56 + (0, 0, .2), V3(np.sin(a), np.cos(a), 0) * .74 + (0, 0, .24), .050, n=4, rows=2, flat=.5) for a in np.linspace(0, TAU, 12, endpoint=False)]), 'fire', 'rays', contact=0, line=.7, dens=.6)
    f.coat('coat', '#fff0d8', shade='#a87ab8', hi='#ffffff', shine=.4); f.coat('gem', '#2a8a5c', shade='#0f3f58', hi='#9af0c0', shine=.9, ao=0, crease=.2, **N0); f.coat('steel', '#c8d0ff', shade='#4a48a8', hi='#ffffff', shine=.7, **N0); glow(f, 'fire', '#3dff7a'); f.clip('idle', .4, loop=True, fn=lambda p, t, u: on(p, 'fire', 0))
    f.clip('warn', .5, loop=True, fn=lambda p, t, u: (on(p, 'fire', 1.06 if u < .5 else 0), p.size('rays', 1 + .14 * np.sin(np.pi * min(u * 2, 1))))); f.clip('shine', 1.0, loop=True, fn=lambda p, t, u: (on(p, 'fire', 1), p.size('rays', 1.02 + .05 * wave(u)), p.rot('rays', 0, 0, 30 * u))); f.point('lamp', 'body', (0, 0, .4), model=True); return f


@scene
def trophystand():
    """What a trophy stands on: a stepped base of dark wood, a brass plate nobody ever polished, and a yellow pad: jump on it and the trophy fires."""
    f = T('trophystand', 9.0, 'ready press spent', height=2.2, radius=4.4, tris=(700, 5000), tex=2048, pen=.022, outline=1.8, accent='#ffd61a', pitch=6.5, show=dict(close=dict(yaw=16, pitch=18, zoom=1.25, at=(0, 1.1, .6)), close2=dict(clip='spent', t=0, yaw=-20, pitch=26, zoom=1.2, at=(0, 1.1, .6)), strip=(16, 22))); f.bone('pad', 'root', (0, 1.02, 3.10)); f.bone('fire', 'pad', (0, 1.10, 3.10)); O = [(np.sin(a) * 4.4 * (1 + .035 * np.cos(8 * a)), np.cos(a) * 4.4 * (1 + .035 * np.cos(8 * a))) for a in (np.arange(32) + .5) / 32 * TAU][::-1]; up = lambda m, y: m.at(deg=(-90, 0, 0)).at((0, y, 0))      # noqa: E731
    f.add('base', merge(up(plate(O, .46, .10), .23), up(plate([(x * .93, y * .93) for x, y in O], .50, .08), .70)), 'wood', 'root'); f.add('top', turned([(0, .90), (2.10, .90), (2.10, 1.10), (1.94, 1.30), (1.90, 1.76), (2.05, 1.94), (2.20, 2.04), (2.20, 2.16), (2.10, 2.20), (0, 2.20)], 30, at=(0, 0, -.9)), 'wood', 'root', contact=.5); f.add('rim', merge(ring((0, 1.20, -.9), 2.06, .085, 32, 6), ring((0, .49, 0), 4.24, .07, 40, 5)), 'brass', 'root', contact=.4, line=.8)
    f.add('sign', plate(Comicpts([(-.95, -.30), (.95, -.30), (1.10, 0), (.95, .30), (-.95, .30), (-1.10, 0)], 2), .12, .03, at=(0, 1.56, 1.02)), 'brass', 'root', contact=.5); f.add('collar', turned([(1.06, .92), (1.16, .92), (1.20, 1.0), (1.16, 1.07), (1.02, 1.07), (1.0, .95)], 26, at=(0, 0, 3.10)), 'steel', 'root', contact=.4); f.add('pad', turned([(0, .80), (.96, .80), (.98, 1.16), (.92, 1.25), (.76, 1.29), (0, 1.30)], 26, at=(0, 0, 3.10)), 'yellow', 'pad', contact=.4); f.add('fire', turned([(.90, 1.10), (1.0, 1.165), (.935, 1.265), (.77, 1.31), (0, 1.325)], 26, at=(0, 0, 3.10)), 'fire', 'fire', contact=0, line=.8, dens=.6)
    f.coat('wood', '#7a3a8a', shade='#2a1060', hi='#e09ad8', shine=.4); f.coat('brass', '#ffb43a', shade='#a0422a', hi='#fff6c0', shine=.7, **N0); f.coat('steel', '#c8d0ff', shade='#4a48a8', hi='#ffffff', shine=.6, **N0); yellow(f, 'yellow'); glow(f, 'fire', '#fff08a')

    @f.under
    def pat(t):
        P = t.P; w = t.at('wood'); t.fill(w * (np.abs(np.sin(P[:, 0] * 2.2 + 2.4 * t.noise(.5, 2, 3) + P[:, 1] * 1.4)) < .16), '#5a2478'); s = t.at('brass') * (P[:, 2] > .98); x, y = P[:, 0], P[:, 1] - 1.56; t.fill(s * t.line(y - .10 - .035 * np.sin(x * 14), .030) * (np.abs(x) < .72), '#7a2f2a'); t.fill(s * t.line(y + .10 - .025 * np.sin(x * 19), .024) * (np.abs(x) < .50), '#7a2f2a')
        for z in ('yellow', 'fire'): m = t.at(z) * (P[:, 1] > 1.2); q = [(np.sin(a) * r, np.cos(a) * r) for a, r in zip(np.linspace(0, TAU, 17)[:-1], [.62, .30] * 8)]; t.fill(m * t.edge(pdist(P[:, 0], P[:, 2] - 3.10, q)), '#ff6a2a')
    f.clip('idle', .4, loop=True, fn=lambda p, t, u: on(p, 'fire', 0)); f.clip('ready', 1.0, loop=True, fn=lambda p, t, u: (on(p, 'fire', 0 if wave(u) < 0 else .96 + .05 * wave(u)), p.move('pad', y=.05 * max(0, wave(u))))); f.clip('press', .6, fn=lambda p, t, u: (p.move('pad', y=-.24 * key(t, (0, 0), (.12, 1.1, 'in'), (.2, .95), (.6, 1))), on(p, 'fire', (t > .10) * (1 - ss(.35, .55, t))), p.squash('root', 1 - .04 * bump(t, .12, .32))), events=dict(fire=.15)); f.clip('spent', 1.0, loop=True, fn=lambda p, t, u: (p.move('pad', y=-.24), on(p, 'fire', 0))); f.point('pad', 'pad', (0, 1.30, 3.10), model=True); f.point('top', 'root', (0, 2.20, -.9)); return f


@scene
def walkie():
    """The walkie-talkie on the floor, as big as a church and just as loud. Its two dials watch you, the speaker is its mouth."""
    f = T('walkie', 17.0, 'talk shout', height=4.6, radius=7., tris=(2500, 9000), tex=2048, pen=.040, outline=2.6, accent='#ff8a2a', pitch=6.5, show=dict(views=((0, 14), (38, 20), (90, 8), (180, 60)), close=dict(yaw=0, pitch=60, zoom=1.5, at=(0, 2, 1)), close2=dict(clip='shout', t=.3, yaw=28, pitch=22, zoom=1.3, at=(0, 2, 1.5)), strip=(20, 40)))
    f.bone('body', 'root', (0, 1.8, 0)); f.bone('cone', 'body', (0, 3.60, 1.35)); f.bone('fire', 'body', (-2.35, 3.8, -3.6)); f.bone('knob', 'body', (1.7, 2.0, -7.1))
    B = Sculpt(res=.16, zone='coat', bone='body'); B.add(bx((0, 1.75, .9), (6.6, 3.5, 12.6), .55)); B.add(bx((0, 3.30, 1.35), (5.4, .9, 5.4), .35), .15).cut(cyl((0, 3.9, 1.35), 2.15, 1.3, .1, (0, 0, 0)), .10, 'throat').cut(bx((0, 3.75, -3.3), (3.6, .7, 1.7), .15), .10, 'glass').cut(bx((0, 3.62, 5.45), (4.2, .5, .30), .1), .08, 'dark').cut(bx((0, 3.62, 6.15), (4.2, .5, .30), .1), .08, 'dark'); f.sculpt('body', B, tris=1800, weights='body', contact=.5)
    f.add('cone', turned([(0, .10), (.70, .02), (.95, -.20), (1.80, .10), (2.05, .22), (2.12, .10), (1.8, -.05), (0, -.10)], 28, at=(0, 3.50, 1.35)), 'cone', 'cone', contact=.4); f.add('rim', ring((0, 3.80, 1.35), 2.22, .20, 32, 7), 'steel', 'body', contact=.4)
    f.add('grill', merge(*[pipe([(x, 3.86, 1.35 - np.sqrt(max(2.2 ** 2 - x * x, 0))), (x, 3.98, 1.35), (x, 3.86, 1.35 + np.sqrt(max(2.2 ** 2 - x * x, 0)))], .085, 6, 5) for x in (-1.1, 0, 1.1)]), 'steel', 'body', contact=.2, line=.8); f.add('ptt', rounded((.55, 1.5, 3.0), .22, at=(-3.42, 1.9, -1.4)), 'orange', 'body', contact=.5)
    f.add('aerial', merge(turned([(0, 0), (.62, 0), (.66, .5), (.56, 1.2), (.44, 1.5), (0, 1.5)], 16, at=(-1.9, 1.8, -5.35), axis=(0, 0, -1)), turned([(.40, 1.4), (.36, 3.4), (.30, 5.2), (.36, 5.5), (.30, 5.9), (0, 6.0)], 12, at=(-1.9, 1.8, -5.35), axis=(0, .03, -1))), 'dark', 'body', contact=.4); f.add('knob', turned([(0, 0), (.80, 0), (.86, .2), (.86, .9), (.74, 1.1), (0, 1.12)], 14, at=(1.7, 1.9, -5.35), axis=(0, 0, -1)), 'orange', 'knob', contact=.4)
    f.add('led', globe((-2.35, 3.52, -3.3), (.42, .34, .42), 14, 8), 'dark', 'body', contact=.4, line=.8); f.add('fire', globe((-2.35, 3.52, -3.3), (.48, .42, .48), 14, 8), 'fire', 'fire', contact=0, line=.8, dens=.6); f.get('fire').weights = 'fire'
    for s, q in ((-1, 'L'), (1, 'R')): eye9(f, 'eye' + q, (s * .78, 3.62, -3.3), .74, 'body', deg=(-62, 0, 0), iris='#ffb02a', pupil=.40, irisr=.62, white='#fffdf0', lid='#22a08a', lidopen=30 + 8 * (s > 0), lidtilt=0, glow=.6, both=False, n=16, dens=1.2); wide(f, 'eye' + q)
    f.over(lambda t: [flat(f, t, e, '#22a08a', lines=()) for e in ('eyeL', 'eyeR')]); f.coat('coat', '#22a08a', shade='#0c3a68', hi='#b0ffe0', shine=.3, scuff=.6); f.coat('throat', '#1c0c3a', shade='#0c0620', light=0, **N0); f.coat('dark', '#33227a', shade='#140c3e', hi='#8a80ff', shine=.2, **N0); f.coat('glass', '#123a5a', shade='#0a1a40', **N0); f.coat('cone', '#ff7a4a', shade='#8a1f5a', hi='#ffd0a0', **N0); f.coat('steel', '#c8d0ff', shade='#4a48a8', hi='#ffffff', shine=.6, **N0); f.coat('orange', '#ff8a2a', shade='#a0323a', hi='#ffe0a0', shine=.4, **N0); glow(f, 'fire', '#ff4a3a')

    @f.under
    def pat(t): P = t.P; m = t.at('coat') * (P[:, 1] > 3.2); t.fill(m * t.line(np.maximum(np.abs(P[:, 0]) - 2.9, np.abs(P[:, 2] - .9) - 5.8), .07), '#8affd8'); t.fill(t.at('coat') * (np.abs(P[:, 1] - 1.75) < .16), '#0c3a68'); a = np.arctan2(P[:, 0] - 1.7, P[:, 1] - 1.9); t.fill(t.at('orange') * (P[:, 2] < -5.4) * (np.mod(a / TAU * 14, 1) < .4), '#c8502a')

    def say(p, u, k, n): v = k * (.5 * wave(u, n) + .3 * wave(u, n * 2 + 1, .2)); p.move('cone', y=.42 * v); p.size('cone', 1 + .05 * v); p.move('body', y=.10 * abs(v)); p.rot('body', 0, 0, .5 * v); on(p, 'fire', 1 + .08 * v)
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (on(p, 'fire', 0), lids_(p, 20 + 50 * bump(u, .5, .57)), gaze(p, 10 * wave(u), 0))); f.clip('talk', .8, loop=True, fn=lambda p, t, u: (say(p, u, 1., 3), lids_(p, 6 * wave(u, 2)), gaze(p, 6 * wave(u), 8)))
    f.clip('shout', 1.0, fn=lambda p, t, u: (say(p, u, 1.25 * np.sin(np.pi * u) ** .5, 6), lids_(p, -20 * np.sin(np.pi * u)), p.rot('body', 2.0 * bump(u, 0, .3)))); f.point('speaker', 'body', (0, 4.1, 1.35), model=True); f.point('mouth', 'body', (0, 4.1, 1.35), model=True); return f


# ================================================================================================ instruments to play with the hand, normal size
def strings(f, X, y0, y1, z, r, bone='all'):
    """Strings that can swing: bone string1.. sits in the middle of each."""
    for i, x in enumerate(X):
        n = 'string%d' % (i + 1); m = (y0 + y1) / 2; f.bone(n, bone, (x, m, z)); w = lambda V, n=n, m=m: (lambda k: {n: k, bone: 1 - k})(np.clip(1 - np.abs(V[:, 1] - m) / (y1 - y0) * 2, 0, 1) ** .8)                                                                                       # noqa: E731
        f.add('str%d' % (i + 1), pipe([(x, y0 + (y1 - y0) * k, z) for k in np.linspace(0, 1, 9)], r[i], 4, 9, cap='flat', smooth=False), 'string', w, line=.4, contact=0, dens=.8)


def pluck(p, n, t, k=1., hz=9.): p.move('string%d' % n, x=.016 * k * np.sin(TAU * hz * t) * np.exp(-5.5 * t) * min(t / .015, 1))


def guitar(id, out, col, X, need, H=1.0, tilt=-9):
    """A body, a neck, a stand; the face is on the lower half."""
    c, sh, hi, pg, iris = col; f = T(id, 1.3, need, height=H + .28, radius=.3, tris=(1800, 7000), tex=1024, pen=.0042, outline=.6, accent=c, pitch=6, show=dict(close=dict(yaw=16, pitch=6, zoom=1.9, at=(0, .40, 0)), close2=dict(yaw=-24, pitch=10, zoom=1.7, at=(0, 1.02, 0)), strip=(16, 6))); R = rot((tilt, 0, 0)); f.bone('tilt', 'root', (0, .12, 0)); f.bone('all', 'tilt', (0, .12, 0)); f.bone('head', 'all', (0, H + .02, 0))
    f.add('body', slab(Comicpts(out, 4), .070, .014), 'coat', 'all', dens=1.1, contact=.4); f.add('guard', plate(Comicpts(pg, 3), .012, .003, at=(0, 0, .040)), 'guard', 'all', line=.7, contact=.3); f.add('neck', rounded((.066, H - .40, .034), .010, at=(0, .40 + (H - .40) / 2, .040)), 'wood', 'all', contact=.4); f.add('board', rounded((.060, H - .36, .012), .003, at=(0, .36 + (H - .36) / 2, .062)), 'board', 'all', contact=.3, line=.7)
    f.add('head', slab(Comicpts([(-.034, H - .01, 1), (.034, H - .01, 1), (.066, H + .06), (.058, H + .15), (.095, H + .22, 1), (.0, H + .20), (-.07, H + .235, 1), (-.060, H + .10)], 3), .034, .008).at((0, 0, .034)), 'coat', 'head', contact=.4); f.add('pegs', same([merge(brace((s * .055, y, .034), (s * .100, y + .004, .034), .007, 5), rounded((.024, .036, .022), .006, at=(s * .110, y + .004, .034))) for s in (-1, 1) for y in (H + .055, H + .125)]), 'gold', 'head', contact=.3, line=.7)
    f.add('bridge', rounded((.110, .034, .034), .007, at=(0, .235, .056)), 'gold', 'all', contact=.4); f.add('pick', merge(*[rounded((.100, .036, .022), .007, at=(0, y, .052)) for y in (.305, .385)]), 'dark', 'all', contact=.3, line=.7); strings(f, X, .235, H - .005, .080, [.0036 - .0004 * i for i in range(len(X))])
    f.add('stand', merge(*[pipe([(s * .06, .16, -.05), (s * .16, .07, -.02), (s * .22, .012, .10)], .013, 6, 6) for s in (-1, 1)], pipe([(0, .30, -.07), (0, .14, -.16), (0, .012, -.26)], .013, 6, 5), *[pipe([(s * .06, .16, -.05), (s * .155, .105, -.02), (s * .160, .085, .045), (s * .160, .125, .070)], .013, 6, 7) for s in (-1, 1)], pipe([(-.06, .16, -.05), (.06, .16, -.05)], .013, 6, 2)), 'dark', 'root', contact=.3, line=.8)
    face(f, .082, .175, .042, .044, 'all', c, iris=iris, op=(34, 26), tilt=6, pupil=.42, n=12); f.coat('coat', c, shade=sh, hi=hi, shine=.6, scuff=.4); f.coat('guard', '#fff2d8', shade='#b87a9a', hi='#ffffff', **N0); f.coat('wood', '#c8763a', shade='#6a2a3a', hi='#ffd09a', **N0); f.coat('board', '#4a2a7a', shade='#1c0f46', hi='#9a80e0', **N0); f.coat('gold', '#ffc23a', shade='#a8502a', hi='#fff4b8', shine=.7, **N0); f.coat('dark', '#33227a', shade='#140c3e', hi='#8a80ff', **N0); f.coat('string', '#ffffff', shade='#c8ccff', light=0, ao=0, glow=.35, **N0)

    @f.under
    def pat(t):
        P = t.P; b = t.at('board'); [t.fill(b * t.line(P[:, 1] - y, .0035), '#ffd98a') for y in H - (H - .36) * (1 - .5 ** (np.arange(1, 15) / 7.))]; [t.fill(b * t.edge(np.hypot(P[:, 0], P[:, 1] - y) - .011), '#fff2d8') for y in np.linspace(.50, H - .08, 5)]
    n = len(X); sm = lambda p, u, k=0.: (p.rot('all', 0, 0, .8 * wave(u) * (1 + k)), lids_(p, 14 + 60 * bump(u, .5, .57)), gaze(p, 10 * wave(u), 0))                                                                                      # noqa: E731
    p0 = lambda p: (p.rot('tilt', tilt))                                                                                          # noqa: E731
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (p0(p), sm(p, u))); f.clip('hum', .8, loop=True, fn=lambda p, t, u: (p0(p), [p.move('string%d' % (i + 1), x=.0035 * wave(u, 6 + i, i / 4)) for i in range(n)], p.size('all', 1 + .006 * wave(u, 2)), lids_(p, 30 + 6 * wave(u))))
    if 'pluck1' in need: [f.clip('pluck%d' % (i + 1), .5, fn=(lambda i: lambda p, t, u: (p0(p), pluck(p, i + 1, t, 1, 8 + i), p.rot('all', 0, 0, 1.6 * bump(t, 0, .3)), lids_(p, 60 * bump(t, .0, .2))))(i), events=dict(note=.02)) for i in range(n)]
    else: f.clip('strum', .6, fn=lambda p, t, u: (p0(p), [pluck(p, i + 1, max(t - .012 * i, 0), 1, 9 + i) for i in range(n)], p.rot('all', 0, 0, 3 * bump(t, 0, .35)), p.squash('all', 1 + .03 * bump(t, .02, .3)), lids_(p, 74 * bump(t, .02, .4))), events=dict(note=.05))
    if 'pluck1' in need: [f.point('string%d' % (i + 1), 'all', (x, .44, .080), model=True) for i, x in enumerate(X)]
    else: f.point('strings', 'all', (0, .44, .080), model=True)
    f.point('neck', 'all', (0, H - .15, .07), model=True); return f


@scene
def playbass():
    """The bass of the band room: four thick strings, two horns, half asleep until somebody plucks it."""
    return guitar('playbass', [(0, .02), (-.13, .03), (-.225, .10), (-.225, .20), (-.170, .28), (-.185, .36), (-.262, .47), (-.292, .575), (-.255, .590), (-.190, .515), (-.075, .43), (.04, .43), (.125, .47), (.195, .535), (.225, .525), (.215, .42), (.170, .30), (.225, .20), (.215, .09), (.12, .02)], ('#8a4dff', '#2f1290', '#dcc4ff', [(-.10, .41), (.10, .41), (.150, .33), (.105, .25), (-.10, .25), (-.140, .33)], '#ffb02a'), (-.0195, -.0065, .0065, .0195), 'pluck1 pluck2 pluck3 pluck4 hum', 1.06)


@scene
def playguitar():
    """The guitar of the band room: a bolt of red with six strings and an opinion."""
    return guitar('playguitar', [(0, .03), (-.10, .015), (-.255, .045, 1), (-.215, .17), (-.150, .28), (-.215, .40), (-.285, .56, 1), (-.150, .49), (-.060, .43), (.04, .43), (.15, .475), (.255, .49, 1), (.195, .36), (.155, .27), (.235, .17), (.300, .10, 1), (.13, .05)], ('#ff4030', '#8a0f48', '#ffc09a', [(-.085, .41), (.09, .41), (.130, .33), (.095, .25), (-.09, .25), (-.115, .33)], '#3ac8ff'), (-.0235, -.0141, -.0047, .0047, .0141, .0235), 'strum hum', .96)


KEYC = ('#ff4a3a', '#ff9a2a', '#3ad86a', '#2f8dff', '#a04dff')


@scene
def playkeys():
    """Five big keys on two legs. Each one is a different color, all of them grin."""
    f = T('playkeys', 1.3, 'key1 key2 key3 key4 key5 hum', height=1.05, radius=.6, tris=(1200, 6500), tex=1024, pen=.0055, outline=.7, accent='#ffd61a', pitch=6, show=dict(close=dict(yaw=180, pitch=34, zoom=1.5, at=(0, .92, 0)), close2=dict(clip='key3', t=.06, yaw=20, pitch=24, zoom=1.3, at=(0, .88, 0)), strip=(200, 30))); f.bone('body', 'root', (0, .80, 0)); XK = np.linspace(-.46, .46, 5)
    f.add('case', merge(rounded((1.28, .15, .46), .035, at=(0, .83, .02)), rounded((1.28, .11, .13), .030, at=(0, .935, .195))), 'coat', 'body'); f.add('ends', same([rounded((.075, .23, .50), .025, at=(s * .64, .87, .02)) for s in (-1, 1)]), 'wood', 'body', contact=.4); f.add('legs', merge(*[pipe([(s * .44, .77, z), (-s * .42, .03, z)], .026, 7, 3) for s, z in ((1, .10), (-1, .04))], *[pipe([(s * .42, .026, -.20), (s * .42, .026, .34)], .026, 7, 2) for s in (-1, 1)]), 'dark', 'root', contact=.4)
    for i, x in enumerate(XK):
        b = 'k%d' % (i + 1); f.bone(b, 'body', (x, .925, .13)); f.add('key%d' % (i + 1), rounded((.205, .070, .335), .020, at=(x, .925, -.050)), 'key%d' % (i + 1), b, contact=.4, dens=1.1); f.coat('key%d' % (i + 1), KEYC[i], shade=mix(KEYC[i], '#1c1060', .62), hi=mix(KEYC[i], '#ffffff', .75), shine=.5, glow=.12, **N0)
    face(f, .30, .845, .245, .075, 'body', '#5a3ad0', iris='#ffd21f', op=(30, 38), pupil=.42); f.add('grin', pipe([(-.12, .840, .250), (-.06, .815, .262), (0, .806, .266), (.06, .815, .262), (.12, .840, .250)], [.006, .012, .014, .012, .006], 6, 9), 'dark', 'body', line=.5, contact=.2); f.add('dials', same([turned([(0, 0), (.034, 0), (.030, .035), (0, .038)], 10, at=(x, .990, .195)) for x in (-.46, -.32, .32, .46)]), 'gold', 'body', line=.7, contact=.4)
    f.coat('coat', '#5a3ad0', shade='#1c1060', hi='#b8a0ff', shine=.4); f.coat('wood', '#e08a3a', shade='#7a2a3a', hi='#ffe0a8', **N0); f.coat('dark', '#33227a', shade='#140c3e', hi='#8a80ff', **N0); f.coat('gold', '#ffc23a', shade='#a8502a', hi='#fff4b8', shine=.7, **N0)

    @f.under
    def pat(t):
        P = t.P
        for i, x in enumerate(XK): m = t.at('key%d' % (i + 1)) * (P[:, 1] > .945); u, v = P[:, 0] - x, P[:, 2] + .055; L = mix(KEYC[i], '#ffffff', .75); [t.fill(m * t.edge(np.hypot(np.abs(u) - .038, v - .022) - .014), '#1a1040')]; t.fill(m * t.line(np.hypot(u, v - .005) - .052, .008) * (v < -.012), '#1a1040'); t.fill(m * t.line(np.maximum(np.abs(u) - .082, np.abs(P[:, 2] + .05) - .145), .006), L)
    pr = lambda p, i, k: (p.rot('k%d' % i, -6 * k), p.move('k%d' % i, y=-.011 * k))                                                 # noqa: E731
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (lids_(p, 10 + 64 * bump(u, .5, .57)), gaze(p, 12 * wave(u), 0))); f.clip('hum', .8, loop=True, fn=lambda p, t, u: ([pr(p, i + 1, .30 * max(0, wave(u, 1, i / 5))) for i in range(5)], lids_(p, 26 + 6 * wave(u))))
    [f.clip('key%d' % i, .4, fn=(lambda i: lambda p, t, u: (pr(p, i, key(t, (0, 0), (.04, 1.1, 'out'), (.18, 1), (.4, 0, 'back'))), p.move('body', y=-.008 * bump(t, .02, .2)), gaze(p, -(i - 3) * 9 * bump(t, 0, .4), 0)))(i), events=dict(note=.04)) for i in range(1, 6)]; [f.point('key%d' % (i + 1), 'k%d' % (i + 1), (x, .960, -.10), model=True) for i, x in enumerate(XK)]; return f


def playpedal(k):
    """A pedal for the hand: one of the big four, small and tame."""
    n, (c, sh, hi, lit) = dict(a=('fuzz', STOMP['fuzz']), b=('echo', STOMP['echo']), c=('trem', STOMP['trem']))[k]; f = T('playpedal_' + k, .34, 'press hot off', height=.20, radius=.17, tris=(500, 4000), tex=512, pen=.0022, outline=.5, accent=c, pitch=6, show=dict(close=dict(yaw=20, pitch=30, zoom=1.4, at=(0, .08, 0)), close2=dict(clip='hot', t=.2, yaw=-20, pitch=34, zoom=1.4, at=(0, .08, 0)), strip=(20, 30)))
    f.bone('body', 'root', (0, 0, 0)); f.bone('cap', 'body', (0, .13, -.062)); f.bone('fire', 'body', (0, .100, .135)); f.add('case', merge(rounded((.250, .030, .350), .008, at=(0, .015, 0)).zoned('dark'), rounded((.236, .085, .336), .022, at=(0, .068, 0), taper=.95)), 'coat', 'body', contact=.4)
    f.add('collar', turned([(.050, .100), (.064, .100), (.067, .112), (.060, .124), (.046, .124)], 18, at=(0, 0, -.062)), 'yellow', 'body', contact=.4, line=.8); f.add('cap', turned([(.034, .09), (.034, .140), (.048, .146), (.050, .166), (.042, .178), (0, .182)], 18, at=(0, 0, -.062)), 'steel', 'cap', contact=.4, line=.8); f.add('bulb', globe((0, .100, .138), (.026, .022, .026), 12, 6), 'dark', 'body', line=.7, contact=.4); f.add('fire', globe((0, .101, .139), (.032, .029, .032), 12, 7), 'fire', 'fire', line=.8, contact=0)
    face(f, .062, .118, .078, .038, 'body', c, deg=(-42, 0, 0), iris='#ffd21f', op=(34, 42), pupil=.42, n=12); f.coat('coat', c, shade=sh, hi=hi, shine=.4, glow=.08, scuff=.4); f.coat('dark', '#33227a', shade='#140c3e', hi='#8a80ff', **N0); f.coat('steel', '#cdd6ff', shade='#4a48a8', hi='#ffffff', shine=.8, **N0); yellow(f, 'yellow'); glow(f, 'fire', lit)

    @f.under
    def pat(t): P = t.P; m = t.at('coat') * (P[:, 1] > .10); t.fill(m * (np.maximum(np.abs(P[:, 0]) - .100, np.abs(P[:, 2]) - .150) > 0), hi); q = t.at('coat') * (P[:, 1] < .10); t.fill(q * (np.mod((P[:, 0] + P[:, 2] * (1 if k != 'b' else 0)) / .045, 1) < .4), mix(c, sh, .35))
    st = lambda p, d, l: (p.move('cap', y=-.030 * d), on(p, 'fire', l))                                                             # noqa: E731
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: (st(p, 0, 0), lids_(p, 30 + 44 * bump(u, .5, .58)))); f.clip('press', .4, fn=lambda p, t, u: (st(p, key(t, (0, 0), (.08, 1.1, 'in'), (.2, .3, 'out'), (.4, .35)), key(t, (0, 0), (.08, 0), (.13, 1.2, 'out'), (.4, 1))), p.squash('body', 1 - .08 * bump(t, .05, .24)), lids_(p, 64 * bump(t, .04, .22) - 14 * u)), events=dict(clack=.08))
    f.clip('hot', 1.0, loop=True, fn=lambda p, t, u: (st(p, .35, 1 + .06 * wave(u, 2)), lids_(p, -14), gaze(p, 10 * np.sin(TAU * u), 8 * np.cos(TAU * u)))); f.clip('off', .4, fn=lambda p, t, u: (st(p, key(t, (0, .35), (.08, 1.1, 'in'), (.2, 0, 'out'), (.4, 0)), key(t, (0, 1), (.08, 1), (.13, 0))), lids_(p, 30 * u)), events=dict(clack=.08)); f.point('top', 'cap', (0, .182, -.062), model=True); return f


for _k in 'abc': IT['playpedal_' + _k] = (lambda k: lambda: playpedal(k))(_k)


# ================================================================================================ shots
def spinclip(f, fn, sec=.4): f.clip('idle', sec, loop=True, fn=fn); return f


@scene
def dustball():
    """What comes out of a dust bunny."""
    f = shot('dustball', .4); RN = np.random.RandomState(2); D = [V3(np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)) for y, a in zip(np.linspace(.92, -.92, 16), np.arange(16) * 2.4)]
    f.add('ball', merge(*[globe(d * .085, RN.uniform(.082, .108), 7, 4, (40 * i, 70 * i, 0)) for i, d in enumerate(D[::2] + D[1:4:2])]), 'lint', 'all', contact=.5, wobble=.5); f.add('wisps', merge(*[horn(d * .13, d * RN.uniform(.21, .235), .026, tuple(np.cross(d, (0, 1, 0)) * .05), 4, 3) for d in D[1::4]]), 'lint', 'all', contact=.2, wobble=.6); f.add('thread', wire([(-.13, .02, .06), (0, .06, .152), (.13, -.02, .07), (.18, -.09, -.02)], .011, 4, 7), 'thread', 'all', line=.6, contact=0); f.coat('lint', '#9fb0ea', shade='#38348f', hi='#eef2ff', dots=.7, **N0); f.coat('thread', '#ff4530', shade='#a01c4a', **N0)
    return spinclip(f, lambda p, t, u: (p.rot('all', 360 * u, 0, 12 * wave(u)), p.size('all', 1 + .05 * wave(u, 2))))


@scene
def smallprint():
    """Terms and conditions, three words at a time. The words are only waves."""
    f = shot('smallprint', .7, tex=512, two=2); f.bone('fold', 'all', (0, 0, -.05)); f.add('page', sheet(lambda u, v: np.stack([(u - .5) * .46, .05 * np.sin(v * 6.3) + .02 * np.cos(u * 6), (.5 - v) * .62], 1), 4, 9, .014, zones=('page', 'page')), 'page', lambda V: (lambda k: {'all': 1 - k, 'fold': k})(np.clip(-V[:, 2] / .3, 0, 1)), contact=0); f.add('seal', turned([(0, -.02), (.07, -.02), (.08, 0), (.07, .02), (0, .025)], 12, at=(.10, .03, -.20)), 'seal', 'fold', line=.7, contact=.3); f.coat('page', '#fffbe8', shade='#c8b0d8', hi='#ffffff', dots=.3, **N0); f.coat('seal', '#e8283c', shade='#7a0a4e', **N0)

    @f.over
    def ink(t): P = t.P; m = t.at('page'); k = np.mod(P[:, 2] / .052, 1); r = np.sin(np.floor(P[:, 2] / .052) * 12.9) * 43758.5; r -= np.floor(r); g = np.sin(P[:, 0] * 105 + r * 40) + np.sin(P[:, 0] * 61 + r * 90); t.fill(m * (k > .28) * (k < .70) * (np.abs(P[:, 0]) < .16 + .03 * r) * (g > -.7) * (P[:, 2] > -.10), '#3a2f7a')
    return spinclip(f, lambda p, t, u: (p.rot('all', 5 * wave(u), 0, 360 * u), p.rot('fold', 22 * wave(u, 2))))


@scene
def sparkball():
    """A knot of lightning."""
    f = shot('sparkball', .4); f.add('core', globe((0, 0, 0), (.09, .09, .09), 9, 6), 'core', 'all', line=.6, contact=0)
    for i in range(2): f.bone('b%d' % i, 'all', (0, 0, 0)); RN = np.random.RandomState(7 + i); D = [V3(np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)) for y, a in zip(np.linspace(.85, -.85, 5), np.arange(5) * 2.4 + i)]; f.add('bolts%d' % i, merge(*[(lambda R: pipe([R @ V3(x, y, 0) for x, y in ((0, .05), (.035, .12), (-.025, .135), (.02, .22))], [.026, .022, .018, .002], 4, 4, flat=.5, up=tuple(R[:, 2]), smooth=False))(look(d)) for d in D]), 'bolt', 'b%d' % i, line=.6, contact=0)
    glow(f, 'core', '#ffffff'); glow(f, 'bolt', '#7aeeff'); return spinclip(f, lambda p, t, u: (p.rot('all', 0, 0, 360 * u), p.size('b0', 1 + .25 * wave(u, 2)), p.size('b1', 1 - .25 * wave(u, 2)), p.rot('b0', 90 * u * 4 % 360)), .3)


@scene
def furwad():
    """A wad from the bag of the big one: fluff, a sock, a coin, a hair clip."""
    f = shot('furwad', 1.0, tex=512, pen=.010); RN = np.random.RandomState(5); D = [V3(np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)) for y, a in zip(np.linspace(.95, -.95, 12), np.arange(12) * 2.4)]
    f.add('ball', merge(*[globe(d * .20, RN.uniform(.21, .27), 7, 4, (40 * i, 70 * i, 0)) for i, d in enumerate(D[::2] + D[1:4:2])]), 'fur', 'all', contact=.5, wobble=.5); f.add('tufts', merge(*[horn(d * .34, d * RN.uniform(.50, .56), .07, tuple(np.cross(d, (0, 1, 0)) * .12), 4, 3) for d in D[1::3]]), 'fur', 'all', contact=.2, wobble=.6); f.add('sock', pipe([(-.18, .30, .16), (-.06, .40, .28), (.10, .36, .36), (.20, .22, .42)], [.075, .080, .085, .070], 6, 6), 'sock', 'all', contact=.3); f.add('coin', turned([(0, -.02), (.12, -.02), (.12, .02), (0, .02)], 12, at=(.26, -.18, .26), axis=(.6, -.4, .7)), 'gold', 'all', line=.8, contact=.3)
    f.coat('fur', '#a888c8', shade='#3a2078', hi='#ecd8ff', dots=.7, **N0); f.coat('sock', '#ff5a3a', shade='#96124a', **N0); f.coat('gold', '#ffc23a', shade='#a8502a', hi='#fff4b8', shine=.6, **N0); f.under(lambda t: t.fill(t.at('sock') * t.bands(t.st[:, 0], .10, .5), '#fff0d0')); return spinclip(f, lambda p, t, u: (p.rot('all', 360 * u, 0, 14 * wave(u)), p.size('all', 1 + .05 * wave(u, 2))), .6)


@scene
def arrowshot():
    """A pointer that has stopped pointing and started hitting."""
    f = shot('arrowshot', .9, two=1); O = [(0, .45), (-.30, -.02), (-.115, .035), (-.115, -.42), (.115, -.42), (.115, .035), (.30, -.02)]; A_ = lambda k, t_: merge(plate([(x * k, y * k) for x, y in ((0, .45), (-.30, -.04), (.30, -.04))], t_, .02), plate([(x * k, y * k) for x, y in ((-.105, .10), (-.105, -.42), (.105, -.42), (.105, .10))], t_, .02)).at(deg=(90, 0, 0))      # noqa: E731
    f.add('arrow', A_(1., .13), 'white', 'all', contact=.2); f.add('edge', same([A_(.62, .02).at((0, s * .075, .01)) for s in (-1, 1)]), 'cyan', 'all', line=.5, contact=0); f.coat('white', '#fffaf0', shade='#a08ad8', hi='#ffffff', shine=.4, **N0); glow(f, 'cyan', '#4ad8ff'); return spinclip(f, lambda p, t, u: (p.rot('all', 0, 0, 360 * u), p.move('all', z=.03 * wave(u, 2))))


@scene
def formpaper():
    """A form. In triplicate."""
    f = shot('formpaper', 1.2, tex=512, two=2)
    for i in range(3): f.bone('s%d' % i, 'all', (0, .10 * (i - 1), -.35)); f.add('page%d' % i, sheet(lambda u, v, i=i: np.stack([(u - .5) * .80, .10 * (i - 1) + .045 * np.sin(v * 5 + i), (.5 - v) * 1.10], 1), 4, 7, .020, zones=('page', 'page')), 'page', 's%d' % i, contact=0, dens=.8)
    f.add('clip', rounded((.34, .30, .12), .03, at=(0, 0, -.50)), 'clipz', 'all', contact=.3, line=.8); f.coat('page', '#f4fbff', shade='#9aa8e0', hi='#ffffff', dots=.3, **N0); f.coat('clipz', '#ff6a5a', shade='#96124a', shine=.4, **N0)

    @f.over
    def ink(t): P = t.P; m = t.at('page'); x, z = P[:, 0], P[:, 2]; [(t.fill(m * t.line(np.maximum(np.abs(x + .27) - .055, np.abs(z - c) - .055), .010), '#3a4ac8'), t.fill(m * t.line(z - c - .012 * np.sin(x * 40), .013) * (np.abs(x - .07) < .22), '#3a4ac8')) for c in (.38, .20, .02, -.16)]; t.fill(m * t.line(x + .27 - .4 * (z - .38) * np.sign(z - .37), .014) * (np.abs(z - .38) < .05), '#e8283c')
    return spinclip(f, lambda p, t, u: ([p.rot('s%d' % i, 9 * wave(u, 2, i / 3) + 6 * (1 - i), 0, 0) for i in range(3)], p.rot('all', 0, 0, 20 * wave(u))), .5)


@scene
def buttonshot():
    """A rubber button, spat out."""
    f = shot('buttonshot', .5); f.add('rubber', turned([(0, -.13), (.19, -.13), (.235, -.09), (.235, .0), (.20, .08), (.12, .125), (0, .135)], 16, **Z), 'rubber', 'all', contact=.3); f.add('sign', plate([(-.055, -.075), (.085, 0), (-.055, .075)], .03, .006, at=(0, 0, .135)), 'white', 'all', line=.6, contact=0); f.coat('rubber', '#ff4a3a', shade='#8a0f48', hi='#ffc0a0', shine=.5, glow=.25, **N0); glow(f, 'white', '#fff6d8', .7); return spinclip(f, lambda p, t, u: (p.rot('all', 0, 0, 360 * u), p.size('all', 1 + .06 * wave(u, 2), None, 1 - .08 * wave(u, 2))))


@scene
def loadring():
    """The ring that turns while you wait. Do not wait."""
    f = shot('loadring', 3.0, tex=512, pen=.008); n = 10
    for i in range(n): a = TAU * i / n; k = 1 - i / n; r = .10 + .16 * k; q = V3(np.sin(a), np.cos(a), 0) * 1.28; f.add('dot%d' % i, globe(q, (r, r, r * .8), 8, 4), 'lit' if i < 4 else 'mid' if i < 7 else 'dim', 'all', line=.8, contact=0, dens=.8)
    glow(f, 'lit', '#eafcff'); glow(f, 'mid', '#5ad0ff', .8); f.coat('dim', '#5a6ad8', shade='#2a2a90', hi='#b0c0ff', glow=.3, **N0); return spinclip(f, lambda p, t, u: p.rot('all', 0, 0, 360 * u), .8)


if __name__ == '__main__': print(' '.join(IT[k] and k for k in IT if IT[k].__module__ == '__main__')) if sys.argv[1] == 'list' else main()
