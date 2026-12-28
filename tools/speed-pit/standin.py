#!/usr/bin/env python3
"""Stand-in bodies for foes and things whose art is not there yet (a colored egg with the right name, size, bones, clips, points), so behavior,
floors and tests can be written before the art. foe.json carries "standin": true; the real files simply replace them.
    standin.py            writes one for everything that is missing            standin.py --list     what is still a stand-in"""
import json, math, os, re, struct, sys, colorsys, hashlib
import numpy as np
from PIL import Image, ImageDraw
from foekit_need import NEED, need
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/StreamingAssets/PlayableR23/Pit'); D = open('/home/you/ashfall/campaign/speed/pit/DESIGN.md').read()
ROW = {}
for m in re.finditer(r'^\| ([a-z_]+) \| ([A-Z][^|]*) \| [^|]*\| ([0-9.]+)[^|]*\| ([^|]*)\|', D, re.M):
    hp = m.group(4).replace(',', ''); a = re.findall(r'[0-9]+', hp); ROW[m.group(1)] = (m.group(2).strip(), float(m.group(3)), (float(a[-1]) if 'x' in hp and len(a) > 1 else float(a[0])) if a else 60.)
ROW.setdefault('baggagecase', ('SUITCASE', 1.0, 260)); ROW.setdefault('icecube', ('ICE CUBE', .4, 14)); ROW.setdefault('tentacle', ('TENTACLE', 3.0, 90)); ROW.setdefault('cb_arm', ('ARM', 6.0, 420)); ROW['baggageclaim'] = (ROW['baggageclaim'][0], 1.2, 700)
SPEED = dict(oddsock=2.6, brollybat=3.6, klepto=5.5, cartblanche=2, stompers=2, jackrat=6, popstar=1.1, sircuddles=1.8, bside=.7, coatcheck=1.2, sucker=1, baggageclaim=3, mamahoard=2.2, hotdog=5.5, nigiri=3.4, icescream=2.6, coldsnap=1.1, discjockey=4.5, kernel=3.2, hothead=2.2, wobble=1.1, smoothie=1.2, spindoctor=2.6, tapeworm=2.8, loanshark=4.2, groupie=3.5, bighush=5)
FLY = 'brollybat klepto popstar icescream boxershorts spindoctor talkinghead ghostwriter bighush'.split(); FIRES = {'lob': 3, 'spit': 1, 'pop': 2, 'fan': 1, 'scoop': 1, 'cubes': 3, 'ink': 1, 'serve': 1, 'slice': 1, 'scratch': 1, 'throwwok': 1, 'throw': 1, 'plane': 1, 'staple': 3, 'needle': 1, 'web': 1, 'point': 1, 'shoot': 3, 'papers': 1, 'foam': 1, 'blow': 1, 'spray': 1, 'volley': 1}
LOOP = set('idle move stun sleep hang shutidle carry gloat guard run flail whirl pull squeeze play hidden drag suck choke stuck empty_move look sway dance1 dance2 dance3 headless nod talk ceil_idle ceil_move fin beached roll march panic opened vortex soft_idle soft_move vanspin half_move rewind inhale wokspin open'.split())
def foe(id, prop=False):
    if prop: title, size, hp = id.upper(), PROPS.get(id, .4), 1; clips, points, bones = (['open', 'shut'] if id.startswith('door') or id == 'brolly' else ['idle']), ['tip'], []
    else:
        title, size, hp = ROW[id]; clips, points, bones = need(id)
    r = min(.45 * size, 1.4) if not prop else size * .3; h = size; hue = int(hashlib.md5(id.encode()).hexdigest()[:4], 16) / 65536.
    n, k = 14, 20; pos, nor, uv, tri = [], [], [], []
    for i in range(n + 1):
        t = math.pi * i / n
        for j in range(k + 1): p = math.tau * j / k; d = (math.sin(t) * math.sin(p), math.cos(t), math.sin(t) * math.cos(p)); pos.append((d[0] * r, h * .5 + d[1] * h * .5, d[2] * r)); nor.append(d); uv.append((j / k, 1 - i / n))
    for i in range(n):
        for j in range(k): a = i * (k + 1) + j; b = a + k + 1; tri += [a, b, b + 1, a, b + 1, a + 1]
    P3 = np.array(pos); T = np.array(tri).reshape(-1, 3); c = np.cross(P3[T[:, 1]] - P3[T[:, 0]], P3[T[:, 2]] - P3[T[:, 0]]); good = (c * (P3[T].mean(1) - P3.mean(0))).sum(1) > 0; T = np.where(good[:, None], T, T[:, [0, 2, 1]])
    names = [('root', -1, (0, 0, 0)), ('body', 0, (0, h * .5, 0)), ('head', 1, (0, h * .25, 0))]
    for i, b in enumerate(bones):
        s = -1 if b.endswith('L') else 1 if b.endswith('R') else 0; m = re.match(r'([a-z]+)([0-9]+)$', b); names.append((b, 1, (s * r * 1.2, 0, r * 1.2) if s else (0, (int(m.group(2)) * .08 - .2) * h, r) if m else (0, h * .2, r * .8)))
    # ranges like 'a0 a7 a11' or 'neck0 neck2' name a chain: fill the gaps
    have = {x[0] for x in names}
    for b in list(bones):
        m = re.match(r'([a-z]+)([0-9]+)$', b)
        if m:
            for i in range(int(m.group(2))):
                if m.group(1) + str(i) not in have: have.add(m.group(1) + str(i)); names.append((m.group(1) + str(i), 1, (0, (i * .08 - .2) * h, r)))
    B = len(names); out = struct.pack('<7I', 0x46544950, 1, len(pos), T.size, B, len(clips), 0)
    for p, q, u in zip(pos, nor, uv): w = 1 if p[1] < h * .72 else 2; out += struct.pack('<8f12B', *p, *q, *u, 255, 0, 128, 0, w, 0, 0, 0, 255, 0, 0, 0)
    out += T.astype('<u4').tobytes()
    for nme, par, at in names: out += struct.pack('<24si3f4f', nme.encode(), par, *at, 0, 0, 0, 1)
    for c in clips:
        loop = c in LOOP; sec = 1.2 if loop else .7 if c.startswith('tell_') else .8 if c.startswith('do_') else .25 if c == 'hurt' else .9; F = 13; ev = []
        if c.startswith('do_'): x = c[3:]; ev = [(.2 + .14 * i, 'fire') for i in range(FIRES[x])] if x in FIRES else [(.2, 'strike')]
        if c in ('move', 'run', 'march', 'soft_move'): ev = [(.3, 'step'), (.9, 'step')]
        if prop and c in ('open', 'shut'): sec = .5
        out += struct.pack('<24sfIII', c.encode(), sec, 1 if loop else 0, F, len(ev))
        for f in range(F):
            t = f / (F - 1.); wave = math.sin(math.tau * t)
            for nme, par, at in names:
                q = [0., 0., 0., 1.]; p = list(at); s = [1., 1., 1.]
                def tilt(a, axis=0): q[axis] = math.sin(a / 2); q[3] = math.cos(a / 2)
                if nme == 'body':
                    if c == 'move': p[1] += abs(wave) * .06 * h; tilt(.12 * wave, 2)
                    elif c.startswith('tell_'): tilt(-.5 * min(1, t * 2)); s = [1 + .12 * t, 1 - .15 * t, 1 + .12 * t]
                    elif c.startswith('do_'): tilt(.6 * math.sin(math.pi * min(1, t * 1.6)) if t < .62 else 0)
                    elif c == 'die': tilt(-1.5 * t); s = [1, 1 - .5 * t, 1]
                    elif c == 'spawn': s = [t * .99 + .01] * 3
                    elif c == 'stun': tilt(.25 * wave, 2)
                    elif loop: s = [1 + .02 * wave, 1 - .03 * wave, 1 + .02 * wave]
                elif prop and nme == 'root' and id.startswith('door') and c in ('open', 'shut'): p[1] += h * .97 * (t if c == 'open' else 1 - t)
                out += struct.pack('<10f', *q, *p, *s)
        for at, e in ev: out += struct.pack('<f20s', at, e.encode())
    d = os.path.join(P, 'Props' if prop else 'Foes', id); os.makedirs(d, exist_ok=True); open(d + '/foe.bytes', 'wb').write(out)
    im = Image.new('RGBA', (256, 256), tuple(int(v * 255) for v in colorsys.hsv_to_rgb(hue, .7, .9)) + (40,)); g = ImageDraw.Draw(im)
    # front (+Z) is u = 0/1: eyes on both sides of the seam
    if not prop:
        for x in (12, 244): g.ellipse([x - 9, 62, x + 9, 86], fill=(255, 255, 255, 200)); g.ellipse([x - 4, 70, x + 4, 82], fill=(10, 10, 10, 200))
    im.save(d + '/skin.png'); pts = {q: {'bone': 'body', 'at': [0, h * .1, r]} for q in points}; pts.setdefault('mouth', {'bone': 'body', 'at': [0, h * .1, r]})
    for b in bones: pts.setdefault(b, {'bone': b, 'at': [0, 0, 0]})
    j = {'id': id, 'standin': True, 'title': title, 'card': '', 'floor': 0, 'size': size, 'radius': round(min(r, 1.4), 3), 'height': h, 'accent': [round(v, 3) for v in colorsys.hsv_to_rgb(hue, .8, 1.)], 'stride': max(.5, size * .6), 'stats': {'hp': hp, 'speed': SPEED.get(id, 1.7)}, 'fly': id in FLY, 'aim': 'head', 'aimLimit': [50, 25], 'hit': [] if prop else [{'bone': 'body', 'shape': 'capsule', 'at': [0, 0, 0], 'size': [r, h], 'kind': 'body'}, {'bone': 'head', 'shape': 'sphere', 'at': [0, h * .2, 0], 'size': [r * .5], 'kind': 'weak'}], 'points': pts}
    if prop: j['wide'] = PROPS.get(id + ':w', 2.0)
    json.dump(j, open(d + '/foe.json', 'w'), indent=1)
PROPS = dict(soda=.25, tape=.2, ammo=.3, pick=.15, pedestal=1.0, door=2.5, brolly=1.0, axe=1.1, shirtgun=.8, pan=.6, cleaver=.4, hotsauce=.35, records=.32, theremin=.2, micdrop=.25, michead=.2)
def missing(kind, id):
    f = os.path.join(P, kind, id, 'foe.json')
    if not os.path.isfile(f): return True
    try: return bool(json.load(open(f)).get('standin'))
    except ValueError: return False
if __name__ == '__main__':
    foes = sorted(set(NEED) & set(ROW)); lost = sorted(set(NEED) - set(ROW))
    if lost: print('no table row:', lost)
    if '--list' in sys.argv: print('foes:', ' '.join(i for i in foes if missing('Foes', i))); print('props:', ' '.join(i for i in PROPS if missing('Props', i))); sys.exit()
    a = [i for i in foes if missing('Foes', i)]; b = [i for i in PROPS if missing('Props', i)]
    for i in a: foe(i)
    for i in b: foe(i, True)
    print(len(a), 'foes and', len(b), 'things are stand-ins')
