"""Warp Speed 0.2.0 consumables: STITCH ROLL (banana), NERVE JAR (soda), WAR PAINT (shaker).

Usage: python build_consumables.py [roll|jar|paint ...] [--install]
Writes work/<item>/ (atlas PNGs, review renders) and, with --install, Consumables/<id>.{meshbin,json} (old pair backed
up to campaign/speed/v020/assets/backup/). Ids, stats, gestures, grip diameters and drop heights are unchanged.
"""
import json, os, sys
import numpy as np
import itemkit as K
import itempaint as IP
import geo as G
from itempaint import PAL, mix, ss, fbm, value, warp, srgb

TAU = 2 * np.pi

# ================================================================================================ STITCH ROLL (banana)
ROLL_R = 34.0           # gauze radius mm
TAPE_R = 34.9           # sealed tape radius = runtime strip radius (R23BananaPeelGeometry.Radius)
TAPE_Y = 96.0           # tape runs y -96 .. +96 mm (the gauze is full radius there; its ends round off beyond)
TAPE_HALF = .30         # half angle of each tape strip (rad); strip k centre = k*pi/2 + pi/4


def build_roll():
    ch = []
    end = [(-110, 0), (-109.6, 12), (-108.2, 21), (-105.5, 28), (-101.5, 32.6), (-97, 34)]
    prof = end + [(y, ROLL_R + .6 * np.sin(y / 110 * np.pi * 3) ** 2) for y in np.linspace(-90, 90, 19)] + [(-y, r) for y, r in end[::-1]]
    G.rev(ch, 'gauze', prof, 'Gauze', 'gauze', prep=0, nseg=64)
    for k in range(4):
        mid = k * np.pi / 2 + np.pi / 4
        G.cyl_patch(ch, 'tape%d' % k, TAPE_R, -TAPE_Y, TAPE_Y, mid - TAPE_HALF, mid + TAPE_HALF, 'Tape', 'tape', prep=1, nu=40, nv=8)
        for side in (-1, 1):  # thin side walls so the sealed strip reads as a layer, not a floating sheet
            a = mid + side * TAPE_HALF
            def f(U, V, a=a):
                r = ROLL_R + (TAPE_R - ROLL_R) * V; y = -TAPE_Y + 2 * TAPE_Y * U
                return np.stack([np.cos(a) * r, y, -np.sin(a) * r], -1)
            c = K.kit.surface('tapeside%d%d' % (k, side), f, np.linspace(0, 1, 21), np.linspace(0, 1, 2), 'Tape', 'tape', 'item',
                              outward=('dir', (np.cos(a + side * np.pi / 2), 0, -np.sin(a + side * np.pi / 2))), tags={'prep': 1})
            ch.append(c)
        for end in (-1, 1):  # end walls: the tape is a 0.9 mm layer, closed at both ends
            def f(U, V, end=end, mid=mid):
                a = mid - TAPE_HALF + 2 * TAPE_HALF * U; r = ROLL_R + (TAPE_R - ROLL_R) * V
                return np.stack([np.cos(a) * r, np.full_like(a, end * TAPE_Y), -np.sin(a) * r], -1)
            ch.append(K.kit.surface('tapeend%d%d' % (k, end), f, np.linspace(0, 1, 13), np.linspace(0, 1, 2), 'Tape', 'tape', 'item',
                                    outward=('dir', (0, end, 0)), tags={'prep': 1}))
    # oversized safety pin through the gauze between strips 0 and 3 (facing -z = toward the player when held)
    a = -np.pi / 2  # x = cos a * r = 0, z = -sin a * r = +r ... use the -z side: a = +pi/2
    a = np.pi / 2
    n = np.array([np.cos(a), 0, -np.sin(a)])
    o = n * (ROLL_R + .2) + np.array([0, 58, 0])
    side = np.array([np.cos(a + np.pi / 2), 0, -np.sin(a + np.pi / 2)])
    G.safety_pin(ch, 'pin', o + np.array([0, 14, 0]), (0, -1, 0), side, n, 84, 'Pin', 'pin', prep=0, wire=2.0)  # body: stays put while the tape is ripped
    return ch


def paint_roll(ctx):
    m = ctx.chart.material; P = ctx.P
    if m == 'tape':
        r = IP.tape(ctx, 3)
        # blood soaked into the tape edges near the stain
        b = blood_field(P)
        r['albedo'] = mix(r['albedo'], PAL['blood_edge'], .45 * b)
        return r
    if m == 'pin':
        r = IP.chrome(ctx, 11, dirt=.8); r['albedo'] = mix(r['albedo'], PAL['rust'], .35 * IP.grime(P, 4, 2)); return r
    # gauze: woven cotton, spiral wrap layers, grubby lower half, a blood bloom soaking through
    th = np.arctan2(-P[..., 2], P[..., 0]); u = th * ROLL_R; y = P[..., 1]
    weave = (np.sin(u * 4.2) * .5 + .5) * (np.sin(y * 4.2) * .5 + .5)
    layer = np.abs(((y + u * .35) / 23.0) % 1.0 - .5) * 2      # spiral wrap edges
    lay = ss(.9, .98, layer)
    endcap = ss(96, 104, np.abs(y))
    rings = (np.sin(np.hypot(P[..., 0], P[..., 2]) * 1.9) * .5 + .5) * endcap
    dirt = np.clip(IP.grime(P, 22, 5) * (.55 + .45 * ss(40, -110, y)) + .18 + .25 * endcap, 0, 1)
    alb = mix(PAL['bone'], PAL['gauze_shadow'], .35 * weave + .35 * lay + .4 * rings)
    alb = mix(alb, PAL['bone_dirty'], .55 * dirt)
    b = blood_field(P)
    tide = ss(.25, .45, b) - ss(.45, .7, b)
    alb = mix(alb, PAL['blood_stain'], .55 * ss(.12, .3, b))           # old brown halo soaked into the cotton
    alb = mix(alb, PAL['blood'], ss(.3, .7, b) * (.85 + .15 * weave))
    alb = mix(alb, PAL['blood_edge'], .6 * np.clip(tide, 0, 1))
    alb = mix(alb, PAL['blood_wet'], .5 * ss(.78, .97, b))
    smooth = .12 + .42 * ss(.65, .95, b) - .05 * weave
    h = (weave * .00012 + lay * .0002 - rings * .00008)
    return dict(albedo=alb, smooth=smooth, height=h, metallic=0.)


def blood_field(P):
    """0..1 blood: one big bloom on the +x side, two smaller seeps; warped so it soaks irregularly."""
    q = warp(P / 14.0, 1.4, 1.0, 21) * 14.0
    def blob(c, r):
        return np.clip(1 - np.linalg.norm(q - np.asarray(c, np.float32), axis=-1) / r, 0, 1)
    f = np.maximum.reduce([blob((34, 18, -8), 46), blob((-20, -62, 26), 22), blob((10, 84, 32), 15)])
    return np.clip(f * 1.6 + (fbm(P / 6, 4, seed=4) - .5) * .5, 0, 1)


# ================================================================================================ NERVE JAR (soda)
JAR_R = 40.5
EYES = [(.55, -14, 11.5), (1.9, 6, 10.5), (-.9, -30, 12.0), (2.95, -33, 9.5), (-2.2, 10, 11.0), (.05, 18, 8.5)]   # (angle rad, y mm, radius mm)


def build_jar():
    ch = []
    body = [(-62, 0), (-62, 28), (-61.2, 35.5), (-59, 39.2), (-55, JAR_R), (26, JAR_R), (32, 39.4), (37, 36.6), (41, 34.0), (43.5, 33.0),
            (52, 33.0), (53, 32.0), (52.6, 30.6), (47.5, 30.6)]
    G.rev(ch, 'jar', body, 'Jar', 'glass', prep=0, nseg=72)
    G.S.disc(ch, 'brine_top', (0, 47.5, 0), (0, 1, 0), 30.6, 'Jar', 'brinetop', 'item', tags={'prep': 0})
    for y0 in (44.5, 48.0):   # screw threads on the neck (seen once the lid is off)
        G.rev(ch, 'thread%d' % int(y0), [(y0, 33.0), (y0 + .6, 34.2), (y0 + 1.6, 34.2), (y0 + 2.2, 33.0)], 'Jar', 'glass', prep=0, nseg=48)
    # gaffer band round the belly, with a safety pin
    G.rev(ch, 'band', [(-20, JAR_R), (-19.6, JAR_R + .9), (4.6, JAR_R + .9), (5, JAR_R)], 'Band', 'tape', prep=0, nseg=72)
    a = 1.15; n = np.array([np.cos(a), 0, -np.sin(a)]); side = np.array([-np.sin(a), 0, -np.cos(a)])
    o = n * (JAR_R + 1.0) + np.array([0, -7.5, 0]) - side * 24
    G.safety_pin(ch, 'pin', o, side, (0, 1, 0), n, 50, 'Band', 'pin', prep=0, wire=1.3)
    # chrome screw lid (the Cap: hidden once twisted off)
    lid = [(44.0, 0), (44.0, 33.6), (44.4, 35.6), (45.6, 36.4), (59.6, 36.4), (61.0, 35.6), (62, 33.5), (62.4, 28), (62.4, 0)]
    G.rev(ch, 'lid', lid, 'Lid', 'lid', prep=1, nseg=72)
    return ch


def eye_paint(P, th, y, alb, smooth, h):
    for k, (ea, ey, er) in enumerate(EYES):
        da = (th - ea + np.pi) % TAU - np.pi; du = da * JAR_R; dv = y - ey; d = np.hypot(du, dv) / er
        look = np.array([np.sin(k * 2.1) * .35, np.cos(k * 1.7) * .3])
        di = np.hypot(du / er - look[0], dv / er - look[1])
        ball = ss(1.0, .9, d)
        veins = IP.ridged(np.stack([du * .4, dv * .4, np.full_like(du, k * 7.0)], -1), 3, seed=k) * ss(.95, .55, d) * ss(.35, .6, d)
        col = mix(PAL['eye_white'], PAL['vein'], .7 * ss(.55, .8, veins))
        col = mix(col, srgb('#9d9277'), .35 * ss(.6, 1.0, d))                                 # shaded rim of the ball
        col = mix(col, PAL['iris'] * (.75 + .5 * value(np.stack([du, dv, du * 0], -1) * 1.5, k)[..., None]), ss(.46, .40, di))
        col = mix(col, PAL['pupil'], ss(.2, .15, di))
        glint = ss(.12, .03, np.hypot(du / er - look[0] + .16, dv / er - look[1] - .18))
        col = mix(col, srgb('#ffffff'), .8 * glint)
        haze = .22 + .1 * fbm(P / 4, 3, seed=40 + k)                                          # seen through brine and glass
        col = mix(col, PAL['brine'], haze)
        alb[:] = mix(alb, col, ball)
        h += ball * np.sqrt(np.clip(1 - d * d, 0, 1)) * .0006
    return alb


def paint_jar(ctx):
    m = ctx.chart.material; P = ctx.P
    if m == 'tape': return IP.tape(ctx, 8)
    if m == 'pin': return IP.chrome(ctx, 12, dirt=.7)
    if m == 'lid':
        r = IP.chrome(ctx, 14, dirt=.9); y = P[..., 1]; rad = np.hypot(P[..., 0], P[..., 2])
        knurl = (np.sin(np.arctan2(P[..., 2], P[..., 0]) * 120) * .5 + .5) * ss(45.5, 46.5, y) * ss(59.5, 58.5, y) * ss(35.8, 36.3, rad)
        r['height'] = r['height'] + knurl * .00025
        # black enamel on the top, chipped through to the chrome, with a scratched-in skull
        top = ss(61.5, 62.2, y)
        chip = ss(.64, .70, fbm(P / 7.0, 4, seed=31)) + IP.edge_wear(ctx.cvx, .05, .2)
        sk = IP.overspray(IP.skull(P[..., 0], P[..., 2], 38, .5), P, 9) * top   # upright seen from the holder (-z)
        enamel = top * np.clip(1 - chip, 0, 1)
        r['albedo'] = mix(r['albedo'], srgb('#141215'), enamel)
        r['albedo'] = mix(r['albedo'], PAL['pink'], .95 * sk * np.clip(1 - .7 * chip, 0, 1))
        paint = np.maximum(enamel, sk)
        r['smooth'] = r['smooth'] * (1 - paint) + .5 * paint
        r['height'] = r['height'] + sk * .00004
        return r
    th = np.arctan2(-P[..., 2], P[..., 0]); y = P[..., 1]
    if m == 'brinetop':
        sw = fbm(warp(P / 9, 1.0, 1.0, 3), 4, seed=2)
        alb = mix(PAL['brine_dark'], PAL['brine'], .5 * sw); return dict(albedo=alb, smooth=.95 + 0 * sw, height=0 * sw, metallic=0.)
    # glass + brine: murky silver-green brine, a headspace band of dark glass at the shoulder, eyes against the glass
    sw = fbm(warp(np.stack([P[..., 0], P[..., 1] * .6, P[..., 2]], -1) / 16, 1.6, 1.0, 9), 5, seed=1)
    flecks = IP.speckle(P, .9, .06, 5) * .6
    alb = mix(PAL['brine_dark'], PAL['brine'], ss(.25, .75, sw))
    alb = mix(alb, PAL['brine_silver'], .35 * ss(.6, .9, sw) + .3 * flecks)
    head = ss(25, 29, y)                       # air gap above the brine line
    meniscus = ss(23.5, 25, y) * ss(26.5, 25, y)
    alb = mix(alb, PAL['glass_edge'], .85 * head)
    alb = mix(alb, PAL['brine_silver'], .8 * meniscus)
    base = ss(-52, -58, y)
    alb = mix(alb, srgb('#22302a'), .6 * base)
    h = np.zeros(y.shape, np.float32)
    eyed = eye_paint(P, th, y, alb.copy(), None, h)
    alb = eyed * (1 - head[..., None]) + alb * head[..., None]; h *= (1 - head)
    # dirty glass: fingerprints and grime
    g = IP.grime(P, 12, 17)
    alb = mix(alb, srgb('#5d5a48'), .25 * g)
    smooth = .93 - .35 * g
    return dict(albedo=alb, smooth=smooth, height=h, metallic=0.)


# ================================================================================================ WAR PAINT (shaker)
CAN_R = 43.0


def build_can():
    ch = []
    body = [(-100, 0), (-97.5, 0.5), (-96.5, 16), (-99.2, 30), (-100, 37), (-99, 41.2), (-96.5, CAN_R), (60, CAN_R), (62.5, 42.2), (66, 39.5),
            (72, 33.5), (78, 25.5), (82, 18.5), (84, 16.4), (85.2, 16.4), (86, 15.4), (86.4, 11), (86.4, 0)]
    G.rev(ch, 'can', body, 'Can', 'can', prep=0, nseg=72)
    G.rev(ch, 'grip', [(-48, CAN_R), (-47.6, CAN_R + .9), (-10.4, CAN_R + .9), (-10, CAN_R)], 'Can', 'tape', prep=0, nseg=72)
    act = [(86.4, 0), (86.4, 12.5), (87.2, 13.6), (108, 13.6), (111, 12.4), (113.2, 9.5), (114, 5), (114, 0)]
    G.rev(ch, 'actuator', act, 'Nozzle', 'cap', prep=0, nseg=40)
    # nozzle on the -z side (toward the face when you spray yourself)
    G.rev(ch, 'nozzle', [(0, 3.6), (6.5, 3.6), (7, 2.6), (7, 0)], 'Nozzle', 'nozzle', prep=0, nseg=20, origin=(0, 104, -12.5), axis=(0, 0, -1), ref=(0, 1, 0))
    return ch


def paint_can(ctx):
    m = ctx.chart.material; P = ctx.P
    if m == 'tape':
        r = IP.tape(ctx, 4); drip = drips(P); r['albedo'] = mix(r['albedo'], PAL['pink'], .8 * drip); r['smooth'] = r['smooth'] + .3 * drip; return r
    if m in ('cap', 'nozzle'):
        g = IP.grime(P, 8, 6)
        alb = mix(PAL['pink'], PAL['pink_dark'], .45 * g + .3 * (1 - ctx.ao))
        if m == 'nozzle': alb = mix(alb, PAL['black'], ss(6.2, 6.9, np.abs(P[..., 2] + 12.5) * 0 + -P[..., 2] - 12.5))
        return dict(albedo=alb, smooth=.55 - .25 * g, height=(fbm(P / 2, 3, seed=8) - .5) * .00005, metallic=0.)
    r = IP.chrome(ctx, 21, dirt=.45, rust=.15)
    th = np.arctan2(-P[..., 2], P[..., 0]); y = P[..., 1]
    # front stencil: lightning skull sprayed black on the -z face (toward the holder), slightly overspray
    # the same skull on the back face (+z) so it reads from either side on the ground
    uf = ((th + np.pi / 2 + np.pi) % TAU - np.pi) * CAN_R; ub = ((th - np.pi / 2 + np.pi) % TAU - np.pi) * CAN_R
    front = np.abs(uf) < np.abs(ub); u = np.where(front, uf, -ub); v = y - 18
    sten = IP.overspray(IP.skull(u, v, 58, .6), P, 3)
    side = ss(80, 60, np.abs(u))
    r['albedo'] = mix(r['albedo'], PAL['black'], .92 * sten * side)
    drip = drips(P)
    r['albedo'] = mix(r['albedo'], PAL['pink'], .95 * drip)
    paint = np.maximum(sten * side, drip)
    r['smooth'] = r['smooth'] * (1 - paint) + .6 * paint
    r['height'] = r['height'] + paint * .00005
    # bottom rim: dull steel
    bot = ss(-94, -97, y)
    r['albedo'] = mix(r['albedo'], PAL['steel'] * .7, .6 * bot)
    return r


def drips(P):
    """Hot-pink paint run down from the shoulder: a ragged band plus drips of random length with bulbed ends."""
    th = np.arctan2(-P[..., 2], P[..., 0]); y = P[..., 1]; u = th * CAN_R
    band = ss(52, 60, y + (fbm(np.stack([u / 8, u * 0, u * 0 + 3], -1), 3, seed=2) - .5) * 14)
    out = band.copy()
    rng = np.random.default_rng(7)
    for k in range(17):
        ua = rng.uniform(-np.pi, np.pi) * CAN_R; w = rng.uniform(2.2, 4.8); bottom = rng.uniform(-60, 40)
        du = (u - ua + np.pi * CAN_R) % (TAU * CAN_R) - np.pi * CAN_R
        wig = (fbm(np.stack([y / 10, y * 0 + k, y * 0], -1), 2, seed=k) - .5) * 3
        stem = ss(w, w * .6, np.abs(du + wig)) * ss(bottom - 1, bottom + 2, y) * ss(62, 52, y + 0 * y)
        bulb = ss(w * 1.5, w * 1.1, np.hypot(du + wig, (y - bottom - w * .4) * 1.1))
        out = np.maximum(out, np.maximum(stem * (y < 60), bulb))
    return np.clip(out * ss(86, 82, y), 0, 1)


# ================================================================================================ install
ITEMS = {
    'roll': dict(id='banana', build=build_roll, paint=paint_roll, size=1024,
                 manifest=dict(anchor=[0, .106, 0], heldOffset=[0, 0, 0]), center=(0, 0, 0), radius=.115, title='STITCH ROLL (banana)'),
    'jar': dict(id='soda', build=build_jar, paint=paint_jar, size=1024,
                manifest=dict(anchor=[0, .055, -.01], heldOffset=[-.0254, -.0381, 0]), center=(0, 0, 0), radius=.07, title='NERVE JAR (soda)'),
    'paint': dict(id='shaker', build=build_can, paint=paint_can, size=1024,
                  manifest=dict(anchor=[0, .110, -.006], heldOffset=[-.0254, -.0381, 0]), center=(0, .007, 0), radius=.115, title='WAR PAINT (shaker)'),
}


def run(key, install):
    it = ITEMS[key]; ch = it['build']()
    bad = K.kit.validate(ch)
    if bad: print('validate:', bad[:8])
    res, a, s = K.bake_item(key, ch, it['paint'], size=it['size'])
    print(key, 'coverage %.2f' % res['coverage'], 'charts', len(ch))
    sh = K.shader_for(a, s)
    new = K.views(ch, sh, it['center'], it['radius'], it['title'])
    d = os.path.join(K.WORK, key)
    for n, im in new.items(): im.save(os.path.join(d, 'new_%s.png' % n))
    orig = os.path.join(K.WORK, 'orig'); os.makedirs(orig, exist_ok=True); src = K.itemio.CONS + it['id']
    if not os.path.exists(os.path.join(orig, it['id'] + '.meshbin')) and open(src + '.meshbin', 'rb').read(4) == (0x52323343).to_bytes(4, 'little'):
        for ext in ('.json', '.meshbin'): K.shutil.copy2(src + ext, os.path.join(orig, it['id'] + ext))
    old = K.old_views(os.path.join(orig, it['id']), it['center'], it['radius'])
    K.compare_sheet(it['title'], old, new, it['title'] + ': old vs new', os.path.join(K.EVID, 'compare_%s.png' % it['id']))
    if install:
        st = K.write_fine(K.itemio.CONS + it['id'], it['manifest'], ch, a, s)
        print('installed', it['id'], json.dumps(st))
        # verify by reading back what the game will read
        rc, ai, si = K.read_fine(K.itemio.CONS + it['id'])
        print('readback parts', [(c.name, c.tags['prep'], len(c.T)) for c in rc])
    return ch, sh, new


if __name__ == '__main__':
    keys = [k for k in sys.argv[1:] if not k.startswith('--')] or list(ITEMS)
    for k in keys: run(k, '--install' in sys.argv)
