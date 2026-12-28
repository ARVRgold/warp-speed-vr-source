"""menu_art: the pictures of THE PIT in the menu, made from the game's own foes and floors. Run it again whenever foes or floors change.

    python menu_art.py            the foe atlas + the three floor pictures, into UI/Resources/Warp030/pit/
    python menu_art.py party      only the picture of THE AFTERPARTY, everything else stays as it is
    python menu_art.py tour       only the WORLD TOUR: the second sheet of foes (foes_tour) and the pictures of its floors
    python menu_art.py start      only the picture of level 0
    python menu_art.py poses      a contact sheet of every foe in its card pose (campaign/speed/pit/menu/poses.png), nothing else
A foe that is not in foes/READY.txt yet is drawn from its stand-in as a dark silhouette. Nothing here is drawn by hand; the numbers in
POSE only say which moment of which clip a foe is caught in, and from which side."""
import hashlib
import json
import os
import sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter
from foe_look import Look, WORK, bounds, eyeat
from foekit_check import FoeFile

SPEED = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PIT = '/home/you/ashfall/campaign/speed/pit'
GAME = SPEED + '/Assets/StreamingAssets/PlayableR23/Pit/Foes'
OUT = SPEED + '/Assets/Ashfall/Integration/Playable/UI/Resources/Warp030/pit'
ART = SPEED + '/Assets/Ashfall/Integration/Playable/UI/Resources/Warp030'
FLOORS = ['lost-and-found', 'death-by-catering', 'dead-air', 'after-party', 'on-air', 'deep-cuts', 'space-bar', 'dead-on-tour', 'heavy-medieval', 'block-party', 'home-sweet-home']
ROOF = '/home/you/ashfall/campaign/speed/v041/floor4'      # 0.4.1: the fourth floor has its lists and previews here
STOPS = '/home/you/ashfall/campaign/speed/v050/floor'      # 0.5.0: the floors of the WORLD TOUR, one folder each: floor5, floor6, ...
HOME = {'on-air': ROOF, 'deep-cuts': STOPS + '5', 'space-bar': STOPS + '6', 'dead-on-tour': STOPS + '7', 'heavy-medieval': STOPS + '8', 'block-party': STOPS + '9', 'home-sweet-home': STOPS + '10'}
FOES = [
    'oddsock binbelly brollybat popstar jackrat klepto stompers boxershorts cartblanche moptop lockjaw bside coatcheck sucker sircuddles baggageclaim mamahoard'.split(),
    'sunnyside kernel popper knifeblock hotdog nigiri hothead discjockey silverservice icescream colonelkernel pinch wobble smoothie wokstar coldsnap calamari cordonbleugh'.split(),
    'yesman spindoctor copycat staplegator talkinghead tapeworm groupie boybanned subwoofer ghostwriter mrtick levels bouncer loanshark cease desist hush bighush'.split(),
    'pigeon spotter dish cableguy hotair headliner'.split()]
TOUR = [
    'pufferpunk moray bottombouncer hammerhead jellyroll school pearl angler hungerpang butterflies'.split(),
    'ufo cosmonaught moonwalker cometbro masshysteria rover ringmaster supernova'.split(),
    'fan bellhop splitends pallbearer deadhead gravedancer misterblister earworm'.split(),
    'tolltroll sirrender elfesteem shortfuse catapult spellingbee treasurejest knight_e roundtable hoardrock'.split(),
    'taxidermy jaywalker alleygator firehydra watch skyscraper trafficjam kingconga'.split(),
    'dustbunny termite sparkplug moth remote clip vacuumtube offswitch'.split()]
PARTS = ['baggagecase', 'icecube', 'tentacle', 'cb_arm_a']
# id: (clip, part of the clip 0..1, degrees from the front, degrees from above); a list of clips = the first one the foe has
POSE = dict(
    yesman=('tell_plane', 1., 28, 8), staplegator=('tell_staple', 1., 48, 14), copycat=('do_pounce', .4, 34, 8), groupie=('taunt', .5, 24, 6), spindoctor=('tell_needle', 1., 30, -8), talkinghead=('talk', .4, 24, 6),
    tapeworm=('tell_bite', 1., 28, 8), loanshark=('do_breach', .45, 56, 4), boybanned=('do_point', .45, 24, 6), mrtick=('tell_strike', 1., 28, 8), bouncer=('tell_rope', 1., 24, 6), ghostwriter=('do_write', .42, 26, 6),
    pufferpunk=('round', .2, 24, 6), moray=('out', .3, 46, 6), bottombouncer=('aim', 1., 24, 4), hammerhead=('charge', .3, 48, 4), jellyroll=('bright', .0, 24, -4), school=('fist', 1., 30, 4), pearl=('open', 1., 20, 4), angler=('lure', .5, 36, 2), hungerpang=('tell_gong', 1., 24, 6), butterflies=('tell_bite', 1., 26, 4),
    ufo=('beam', .8, 26, 6), cosmonaught=('laugh', .5, 24, 4), moonwalker=('bow', .4, 30, 4), cometbro=('flex', .6, 34, 2), masshysteria=('scream', .45, 20, 4), rover=('bark', .3, 40, 8), ringmaster=('whip', .55, 18, 2), supernova=('sing', .55, 16, -2),
    fan=('cheer', .25, 24, 6), bellhop=('tell_ring', 1., 24, 6), splitends=('tell_whip', 1., 26, 6), pallbearer=('tell_shoot', 1., 34, 4), deadhead=('tell_throw', 1., 24, 6), gravedancer=('tap', .3, 26, 4), misterblister=('tell_stomp', 1., 22, 2), earworm=('hum', .3, 24, -2),
    tolltroll=('open', .5, 24, 4), sirrender=('giveup', .5, 26, 4), elfesteem=('admire', .5, 30, 4), shortfuse=('light', 1., 24, 4), catapult=('tell_lob', 1., 40, 8), spellingbee=('tell_spell', 1., 32, 4), treasurejest=('laugh', .5, 24, 6), knight_e=('do_trick', .4, 26, 4), roundtable=('sing', .5, 20, 22), hoardrock=('do_fire', .3, 16, 6),
    taxidermy=('rear', .6, 38, 4), jaywalker=('strut', .3, 34, 4), alleygator=('tell', 1., 28, 6), firehydra=('tell', 1., 24, 4), watch=('light', .4, 24, 4), skyscraper=('soap', .4, 24, 4), trafficjam=('honk', .4, 22, 4), kingconga=('drumb', .4, 18, 0),
    dustbunny=('tellleap', 1., 28, 6), termite=('tellread', 1., 30, 8), sparkplug=('tell', 1., 24, 4), moth=('tellpuff', .6, 26, 4), remote=('tell3', 1., 26, 6), clip=('tellpinch', 1., 32, 6), vacuumtube=('taunt', .4, 24, 14), offswitch=('happy', .4, 20, 2),
    cease=('do_stamp', .4, 24, 6), desist=('tell_gavel', 1., 24, 6), subwoofer=('do_bark', .42, 28, 8),
    pigeon=('fly', .3, 34, 6), spotter=('search', .3, 26, -4), dish=('charge', 1., 34, 6), cableguy=('whip', .4, 26, 6), hotair=('float', .2, 32, 2), headliner=('stompl', .4, 18, 4),
    oddsock=('taunt', .5, 28, 6), binbelly=('do_belly', .42, 28, 8), brollybat=('do_swoop', .42, 34, -4), popstar=('tell_inflate', .7, 18, 4), jackrat=('do_zap', .42, 56, 12), klepto=('tell_snatch', 1., 30, -4), stompers=('do_kick', .42, 30, 8),
    boxershorts=('taunt', .5, 24, 10), cartblanche=('do_charge', .42, 40, 10), lockjaw=('tell_bite', 1., 16, 6), bside=('do_shriek', .42, 30, 8), coatcheck=('tell_reach', 1., 20, 4), sucker=('taunt', .5, 28, 8), sircuddles=('tell_hug', 1., 16, 2),
    baggageclaim=('do_spray', .42, 32, 8), sunnyside=('taunt', .5, 24, 12), kernel=('taunt', .5, 24, 6), popper=('taunt', .5, 28, 6), knifeblock=('tell_stab', 1., 24, 8), hotdog=('tell_bite', 1., 50, 10), nigiri=('tell_cut1', 1., 24, 6),
    hothead=('tell_breath', 1., 26, 6), discjockey=('tell_slice', 1., 22, 6), silverservice=('tell_serve', 1., 28, 8), icescream=('do_howl', .42, 24, 4), colonelkernel=('tell_crop', 1., 24, 4), pinch=('tell_clamp', 1., 22, 6), wobble=('tell_slapjelly', 1., 24, 10),
    smoothie=('tell_leg', 1., 24, 6), coldsnap=('tell_slam', 1., 26, 4), calamari=('tell_ink', 1., 20, 6), mamahoard=('tell_sweep', 1., 14, 8), wokstar=('tell_cut2', 1., 24, 6), cb_arm_a=('tell_slam', 1., 30, 6), baggagecase=('do_chomp', .42, 30, 12), icecube=('do_leap', .42, 28, 6))
TILT = dict(sunnyside=(20, 42), discjockey=(24, 14), brollybat=(28, -8), klepto=(30, -6), spindoctor=(30, -8), loanshark=(62, 6), staplegator=(48, 14), hotdog=(52, 12), jackrat=(56, 12), baggageclaim=(40, 8))
BIG = dict(vacuumtube=440, offswitch=450, remote=360, hoardrock=460, roundtable=390, kingconga=450, trafficjam=380, earworm=430, misterblister=390, supernova=440, ringmaster=390, angler=430, pearl=380, headliner=420, hotair=360, mamahoard=400, cordonbleugh=400, bighush=400, hush=370)
PAPER = (236, 226, 200)


NEW = {'hungerpang', 'butterflies'}      # 0.5.1: finished, on no list yet


def ready():
    out = set(open(PIT + '/foes/READY.txt').read().split())
    for h in HOME.values(): f = h + '/foes/READY.txt'; out |= set(open(f).read().split()) if os.path.exists(f) else set()
    return out | NEW


def where(id): p = os.path.join(WORK, id); return p if id in ready() and os.path.exists(p + '/foe.bytes') else os.path.join(GAME, id)


def pose(f):
    p = POSE.get(f.j['id'])
    if p and p[0] in f.clips and f.j['id'] in ready(): return p
    y, up = TILT.get(f.j['id'], (28, 8)); return ('idle', 0., y, up)


class Booth:
    """One big off-screen picture with a clear background; every foe steps in front of it."""
    def __init__(self, s=1400): self.s = s; self.L = Look(s, s, 8)

    def shoot(self, f, clip, part, yaw, pitch, letter=''):
        L = self.L; n = len(f.clips[clip]['M']); k = int(round(part * (n - 1))); P = f.pose(clip, k); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; r = np.linalg.norm(hi - lo) / 2; fov = 22; e = eyeat(c, r / np.sin(np.radians(fov / 2)) * 1.12, yaw, pitch)
        L.start(e, c, fov); L.ms.clear(0., 0., 0., 0.); L.foe(f, clip, k, letter=letter); L.c.scissor = None; L.c.copy_framebuffer(L.fb, L.ms)
        a = np.frombuffer(L.fb.read(components=4), np.uint8).reshape(self.s, self.s, 4)[::-1].astype(np.float32) / 255; al = a[..., 3:]; a = np.concatenate([np.where(al > 0, a[..., :3] / np.maximum(al, 1e-3), 0), al], 2)
        im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA'); return whole(im)


def whole(im):
    """Without the specks: helper points of a model that lie apart from it (under 1 % of the figure)."""
    from scipy import ndimage
    a = np.array(im); lab, n = ndimage.label(a[..., 3] > 8)
    if n > 1: c = np.bincount(lab.ravel()); c[0] = 0; a[np.isin(lab, np.nonzero(c < .01 * c.max())[0]) & (lab > 0)] = 0
    im = Image.fromarray(a, 'RGBA'); return im.crop(im.getbbox())


def fit(im, w, h):
    """Shrinks into w x h with the color of the edge kept (premultiplied)."""
    k = min(w / im.width, h / im.height); a = np.asarray(im, np.float32) / 255; a = np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], 2); s = (max(1, round(im.width * k)), max(1, round(im.height * k)))
    q = np.stack([np.asarray(Image.fromarray(a[..., i]).resize(s, Image.LANCZOS)) for i in range(4)], 2); al = np.clip(q[..., 3:], 0, 1); q = np.concatenate([np.clip(q[..., :3] / np.maximum(al, 1e-3), 0, 1), al], 2); return Image.fromarray((q * 255 + .5).astype(np.uint8), 'RGBA')


def sticker(im, edge, paper=PAPER):
    """Cut out of a magazine: a border of paper around the figure, as wide as a pair of scissors leaves it."""
    e = int(np.ceil(edge)); big = Image.new('RGBA', (im.width + 2 * e + 2, im.height + 2 * e + 2)); big.paste(im, (e + 1, e + 1)); a = big.getchannel('A'); k = 3; m = a.resize((a.width * k, a.height * k), Image.BILINEAR).filter(ImageFilter.GaussianBlur(edge * k * .50)).point(lambda v: 255 if v > 14 else 0)
    m = m.filter(ImageFilter.MedianFilter(5)).resize(a.size, Image.LANCZOS); back = Image.new('RGBA', big.size, paper + (0,)); back.putalpha(m); return Image.alpha_composite(back, big)


def shade(id):
    """The dark shape of a foe nobody has drawn yet: a body, legs, something on its head, two eye holes."""
    r = np.random.default_rng(sum(ord(c) * (k + 3) for k, c in enumerate(id))); im = Image.new('RGBA', (900, 1000)); d = ImageDraw.Draw(im); k = (24, 20, 28, 255); w, top = r.integers(190, 300), r.integers(230, 340); c = 450
    for s in (-1, 1):
        x = c + s * w * .5; d.polygon([(x - 46, 740), (x + 46, 740), (x + 40, 960), (x + s * 96, 990), (x - s * 46, 990)], fill=k); a = r.uniform(-.9, .9); e = (c + s * (w + 130 * np.cos(a)), 520 - 170 * np.sin(a)); d.line([(c + s * w * .8, 520), e], fill=k, width=74); d.ellipse((e[0] - 62, e[1] - 62, e[0] + 62, e[1] + 62), fill=k)
        kind = r.integers(0, 3) if s < 0 else kind; q = c + s * w * .55; d.polygon([(q - 60, top + 90), (q + 60, top + 90), (q + s * 90, top - 150)], fill=k) if kind == 0 else d.ellipse((q - 80, top - 110, q + 80, top + 90), fill=k) if kind == 1 else d.line([(q, top + 60), (q + s * 50, top - 130)], fill=k, width=34)
        if kind == 2: d.ellipse((q + s * 50 - 44, top - 180, q + s * 50 + 44, top - 92), fill=k)
    d.rounded_rectangle((c - w, top, c + w, 820), radius=int(w * r.uniform(.45, .95)), fill=k); return im.crop(im.getbbox())


def solid(im, rgb=(24, 20, 28)): q = Image.new('RGBA', im.size, rgb + (0,)); q.putalpha(im.getchannel('A')); return q


def pack(sizes, side, pad=6):
    """Largest first into the free rectangle that it fills best (free rectangles overlap, each as large as it can be)."""
    free = [(pad, pad, side - pad, side - pad)]; at = {}
    for i in sorted(sizes, key=lambda i: (-max(sizes[i]), -sizes[i][0] * sizes[i][1], i)):
        w, h = sizes[i][0] + pad, sizes[i][1] + pad; fits = [(min(f[2] - w, f[3] - h), max(f[2] - w, f[3] - h), f) for f in free if f[2] >= w and f[3] >= h]
        if not fits: return None
        _, _, (x, y, _, _) = min(fits); at[i] = (x, y); new = []
        for (a, b, c, d) in free:
            if a >= x + w or a + c <= x or b >= y + h or b + d <= y: new.append((a, b, c, d)); continue
            new += [q for q in ((a, b, x - a, d), (x + w, b, a + c - x - w, d), (a, b, c, y - b), (a, y + h, c, b + d - y - h)) if q[2] > 20 and q[3] > 20]
        new = sorted(set(new)); free = [p for p in new if not any(q != p and q[0] <= p[0] and q[1] <= p[1] and q[0] + q[2] >= p[0] + p[2] and q[1] + q[3] >= p[1] + p[3] for q in new)]
    return at


def meta(path, size=None, folder=False):
    """The .meta beside a file; an existing one stays. size: it is a picture (ASTC 6x6 on the headset)."""
    m = path + '.meta'
    if os.path.exists(m): return
    g = hashlib.md5(('speed-pit:' + os.path.relpath(path, SPEED)).encode()).hexdigest()
    if size is None: open(m, 'w').write('fileFormatVersion: 2\nguid: %s\n%s:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n' % (g, 'folderAsset: yes\nDefaultImporter' if folder else 'TextScriptImporter')); return
    t = open(ART + '/jacket/jacket.png.meta').read(); old = t.split('guid: ')[1].split('\n')[0]; open(m, 'w').write(t.replace(old, g).replace('maxTextureSize: 2048', 'maxTextureSize: %d' % size))


def cuts(booth, ids):
    """Every foe as a cut-out at full size, and whether it is only a stand-in."""
    r = ready(); out = {}
    for i in ids:
        if i not in r: out[i] = (suit() if i in ('hush', 'bighush') else shade(i), False); continue
        try: f = FoeFile(where(i)); im = booth.shoot(f, *pose(f)); out[i] = (im, i in r)
        except Exception as e: print('  no picture for', i, repr(e)); f = Image.new('RGBA', (300, 400)); ImageDraw.Draw(f).ellipse((20, 20, 280, 380), fill=(24, 20, 28, 255)); out[i] = (f, False)
    return out


def atlas(shots, side=2048):
    ids = list(shots); edge = 5
    for step in range(60):
        k = 1.20 - .01 * step; cell = {i: (BIG.get(i, 176 if i in PARTS else 300)) * k for i in ids}; done = {}
        for i in ids: im, _ = shots[i]; c = cell[i] - 2 * edge; g = c / np.sqrt(im.width * im.height); w, h = min(im.width * g, c * 1.28), min(im.height * g, c * 1.28); done[i] = (w, h)
        size = {}
        for i in ids: im = shots[i][0]; q = min(done[i][0] / im.width, done[i][1] / im.height); size[i] = (int(round(im.width * q)) + 2 * edge + 2, int(round(im.height * q)) + 2 * edge + 2)
        at = pack(size, side)
        if at: break
    sheet = Image.new('RGBA', (side, side), PAPER + (0,)); places = []
    for i in ids:
        im, ok = shots[i]; w, h = size[i]; q = fit(im, w - 2 * edge - 2, h - 2 * edge - 2); q = q if ok else solid(q); q = sticker(q, edge); x, y = at[i]; sheet.paste(q, (x, y)); j = json.load(open(where(i) + '/foe.json')) if ok else {}; places.append(dict(id=i, name=j.get('title', ''), line=j.get('card', ''), x=x, y=y, w=q.width, h=q.height, ready=bool(ok)))
    print('atlas: scale %.2f, %d foes, %d stand-ins' % (k, len(ids), sum(not p['ready'] for p in places))); return sheet, places


# The picture of a floor: a place from its own previews, and who waits there. (id, middle, feet, height, mirrored), all as parts of the picture, back to front.
# Who is not ready is left out; the ones marked '?' only fill in for a boss that is missing.
SCENE = [
    dict(place='14-b', shift=(.0, -.04, 1.15), wash=((38, 14, 60), (255, 176, 92)), who=[('mamahoard', .50, .99, .90, 0), ('?sircuddles', .47, 1.02, .98, 0), ('coatcheck', .205, .97, .74, 0), ('?stompers', .72, 1.0, .56, 0), ('klepto', .66, .46, .42, 1), ('brollybat', .33, .36, .34, 0), ('lockjaw', .885, 1.0, .86, 1), ('oddsock', .315, 1.03, .40, 0), ('binbelly', .075, 1.05, .56, 0), ('popstar', .80, .50, .36, 0)]),
    dict(place='11-a', shift=(.0, .0, 1.0), wash=((52, 8, 22), (255, 150, 84)), who=[('cordonbleugh', .50, 1.0, .97, 0), ('?coldsnap', .50, .99, .92, 0), ('calamari', .20, .99, .74, 0), ('hothead', .345, 1.03, .62, 0), ('discjockey', .77, .80, .60, 1), ('nigiri', .655, 1.04, .56, 1), ('pinch', .915, 1.04, .62, 1), ('popper', .06, 1.04, .50, 0), ('sunnyside', .345, .30, .26, 0)]),
    dict(place='02-a', shift=(.0, -.03, 1.12), tone=(.50, .80, .62), wash=((4, 26, 30), (150, 236, 150)), who=[('hush', .50, 1.02, 1.0, 0), ('bouncer', .215, .98, .74, 0), ('mrtick', .345, 1.03, .66, 0), ('subwoofer', .80, 1.0, .52, 1), ('talkinghead', .665, .56, .40, 1), ('yesman', .915, 1.02, .64, 1), ('spindoctor', .33, .34, .30, 0), ('staplegator', .645, .985, .30, 1), ('copycat', .105, .99, .37, 0)]),
    dict(place='02-a', shift=(.0, .02, 1.0), wash=((44, 6, 62), (255, 170, 120)), who=[('wokstar', .50, 1.02, .96, 0), ('sircuddles', .235, 1.0, .84, 0), ('mrtick', .775, 1.02, .82, 1), ('hothead', .365, 1.04, .62, 0), ('stompers', .64, 1.04, .54, 1), ('nigiri', .915, 1.04, .58, 1), ('groupie', .085, 1.04, .60, 0), ('spindoctor', .655, .33, .30, 1), ('popstar', .345, .34, .28, 0), ('oddsock', .50, 1.04, .30, 0)]),
    dict(place='menu', shift=(.0, .0, 1.0), wash=((40, 16, 84), (255, 168, 120)), who=[('cableguy', .075, 1.05, .62, 0), ('dish', .925, 1.04, .56, 1), ('pigeon', .30, .30, .22, 0), ('pigeon', .385, .19, .15, 0), ('spotter', .80, .34, .24, 1)]),      # 0.5.1, the beginning: the middle stays free, the way over the roof is the picture
    dict(place='menu', shift=(.0, .0, 1.0), wash=((4, 30, 52), (140, 240, 214)), who=[('angler', .51, .99, .99, 0), ('pearl', .165, .99, .68, 0), ('hammerhead', .868, .30, .25, 1), ('school', .765, 1.02, .37, 1), ('moray', .915, .80, .22, 1), ('bottombouncer', .335, 1.06, .50, 0), ('jellyroll', .315, .33, .26, 0), ('jellyroll', .225, .20, .16, 0), ('pufferpunk', .05, 1.02, .32, 0), ('pufferpunk', .065, .36, .20, 1), ('pufferpunk', .90, 1.03, .26, 1)]),
    dict(place='menu', shift=(.0, -.06, 1.0), wash=((48, 14, 66), (255, 196, 118)), who=[('supernova', .50, 1.06, .98, 0), ('ringmaster', .175, .71, .56, 0), ('cosmonaught', .315, 1.05, .62, 0), ('moonwalker', .715, 1.05, .60, 1), ('rover', .885, 1.03, .42, 1), ('ufo', .80, .40, .30, 1), ('masshysteria', .06, 1.0, .36, 0), ('cometbro', .945, .52, .28, 1), ('ufo', .655, .22, .17, 0)]),
    dict(place='menu', shift=(.0, -.02, 1.0), wash=((58, 18, 74), (255, 186, 96)), who=[('earworm', .50, 1.04, 1.02, 0), ('misterblister', .185, 1.0, .74, 0), ('pallbearer', .80, 1.02, .66, 1), ('bellhop', .335, 1.05, .56, 0), ('gravedancer', .655, 1.05, .54, 1), ('deadhead', .925, 1.05, .56, 1), ('fan', .06, 1.05, .52, 0), ('splitends', .425, 1.06, .40, 0)]),
    dict(place='menu', shift=(.0, -.04, 1.0), wash=((66, 16, 62), (255, 190, 104)), who=[('hoardrock', .525, .93, 1.0, 0), ('tolltroll', .165, 1.0, .72, 0), ('spellingbee', .32, .36, .28, 0), ('elfesteem', .83, 1.03, .66, 1), ('sirrender', .305, 1.05, .50, 0), ('knight_e', .735, 1.05, .46, 1), ('shortfuse', .935, 1.05, .42, 1), ('catapult', .06, 1.05, .42, 0)]),
    dict(place='menu', shift=(.0, .0, 1.0), wash=((40, 14, 82), (255, 170, 110)), who=[('kingconga', .50, 1.06, 1.04, 0), ('trafficjam', .185, 1.0, .62, 0), ('taxidermy', .83, 1.02, .62, 1), ('firehydra', .33, 1.05, .50, 0), ('jaywalker', .665, 1.05, .50, 1), ('skyscraper', .915, .44, .40, 1), ('alleygator', .05, 1.05, .44, 0), ('watch', .945, 1.05, .44, 1)]),
    dict(place='menu', shift=(.0, .06, 1.0), wash=((52, 12, 74), (255, 186, 110)), who=[('offswitch', .50, .80, .78, 0), ('vacuumtube', .20, 1.02, .52, 0), ('remote', .815, 1.02, .70, 1), ('clip', .355, 1.05, .50, 0), ('moth', .925, .46, .36, 1), ('sparkplug', .665, 1.05, .54, 1), ('termite', .945, 1.05, .46, 1), ('dustbunny', .52, 1.01, .20, 0), ('moth', .085, .36, .26, 0)])]
W, H = 1024, 480


def corridor():
    """The stand-in place of the last floor: a black studio passage, foam wedges on its walls, one lit doorway."""
    k = 2; im = Image.new('RGB', (W * k, H * k), (12, 9, 20)); d = ImageDraw.Draw(im); c = (W * k * .5, H * k * .47); n = 15
    for i in range(n, 0, -1):
        r = (i / n) ** 2.1; r1 = ((i - 1) / n) ** 2.1; v = .20 + .80 * (1 - i / n); X, Y, x, y = [q for q in (W * k * .62 * r + 60, H * k * .74 * r + 74, W * k * .62 * r1 + 60, H * k * .74 * r1 + 74)]
        for side in (-1, 1):
            for j in range(9): a, b = j / 9 * 2 - 1, (j + 1) / 9 * 2 - 1; m = (a + b) / 2; up = (j + i) % 2; q = lambda u, w: (c[0] + side * u, c[1] + w); base = np.array((92, 60, 168) if up else (44, 28, 92)) * v; d.polygon([q(X, Y * a), q(x, y * a), q(x, y * b), q(X, Y * b)], fill=tuple(int(t) for t in base * .8)); d.polygon([q(X, Y * a), q((X + x) / 2 * .97, (Y + y) / 2 * m), q(X, Y * b)], fill=tuple(int(t) for t in base * 1.35))
        g = int(26 + 46 * v); d.polygon([(c[0] - X, c[1] + Y), (c[0] - x, c[1] + y), (c[0] + x, c[1] + y), (c[0] + X, c[1] + Y)], fill=(g, g - 8, g + 34) if i % 2 else (g - 14, g - 18, g + 12)); d.polygon([(c[0] - X, c[1] - Y), (c[0] - x, c[1] - y), (c[0] + x, c[1] - y), (c[0] + X, c[1] - Y)], fill=(18, 13, 34) if i % 2 else (28, 20, 52))
    d.rectangle((c[0] - 60, c[1] - 74, c[0] + 60, c[1] + 74), fill=(190, 255, 40)); return im.resize((W, H), Image.LANCZOS)


def secret():
    """The last stop before floor 9 is beaten: a poster somebody tore off the wall in the night. Only a question mark is left."""
    k = 2; r = np.random.default_rng(11); wall = Image.new('RGB', (W * k, H * k), (34, 23, 54)); d = ImageDraw.Draw(wall)
    for row in range(14):      # the bricks behind it
        for col in range(-1, 14): v = int(r.integers(-6, 7)); x, y = col * 160 + (80 if row % 2 else 0), row * 74; d.rounded_rectangle((x + 4, y + 4, x + 156, y + 70), radius=8, fill=(52 + v, 35 + v, 80 + v))
    def rip(points, rough, step=26):      # a line along the points that shakes like torn paper
        out = []
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            n = max(2, int(np.hypot(bx - ax, by - ay) / step)); nx, ny = -(by - ay), bx - ax; q = np.hypot(nx, ny) + 1e-6
            for t in range(n): s = r.normal(0, rough); out.append((ax + (bx - ax) * t / n + nx / q * s, ay + (by - ay) * t / n + ny / q * s))
        return out
    left, top, right, low = 250, 40, 1800, 918; edge = [(left, top), (1290, top), (1370, 190), (1540, 260), (1610, 395), (right, 470), (right, low), (690, low), (600, 800), (440, 770), (380, 640), (left, 590), (left, top)]
    m = Image.new('L', wall.size); ImageDraw.Draw(m).polygon(rip(edge, 7), fill=255); inner = Image.new('L', wall.size); c = (1020, 480); ImageDraw.Draw(inner).polygon(rip([(c[0] + (x - c[0]) * .955, c[1] + (y - c[1]) * .925) for x, y in edge], 9), fill=255)
    face = Image.new('RGB', wall.size, (232, 73, 140)); d = ImageDraw.Draw(face)
    for i in range(1, 28, 2): a = i / 28 * 2 * np.pi; d.polygon([c, (c[0] + 1300 * np.cos(a), c[1] + 1300 * np.sin(a)), (c[0] + 1300 * np.cos(a + .224), c[1] + 1300 * np.sin(a + .224))], fill=(240, 134, 46))
    yy, xx = np.mgrid[0:H * k, 0:W * k]; dot = np.cos((xx + yy) * .7071 / 15 * 2 * np.pi) * np.cos((xx - yy) * .7071 / 15 * 2 * np.pi); far = np.clip(np.hypot((xx - c[0]) / 800, (yy - c[1]) / 460) - .55, 0, .9); face = Image.fromarray((np.asarray(face, np.float32) * (1 - .45 * (dot * .5 + .5 < far)[..., None])).astype(np.uint8)); d = ImageDraw.Draw(face)
    for dx, dy, ink in ((16, 18, (250, 226, 170)), (0, 0, (28, 20, 38))):      # the question mark, with a wide brush
        d.arc((830 + dx, 140 + dy, 1210 + dx, 520 + dy), 180, 90 + 12, fill=ink, width=108); d.line([(1020 + dx, 412 + dy), (1020 + dx, 640 + dy)], fill=ink, width=108); d.ellipse((953 + dx, 690 + dy, 1087 + dx, 824 + dy), fill=ink); d.ellipse((830 + dx, 276 + dy, 938 + dx, 384 + dy), fill=ink)
    shadow = Image.new('L', wall.size); shadow.paste(m, (16, 20)); wall.paste((12, 8, 20), (0, 0), shadow.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .75))); wall.paste(PAPER, (0, 0), m); wall.paste(face, (0, 0), inner); d = ImageDraw.Draw(wall)
    for x, y, a in ((330, 60, -28), (1760, 880, -34)): q = Image.new('RGBA', (190, 62), (232, 196, 70, 235)).rotate(a, expand=True); wall.paste(q, (x - q.width // 2, y - q.height // 2), q)      # what still holds it: two strips of tape
    return wall.resize((W, H), Image.LANCZOS)


def suit():
    """The stand-in of the last boss: a long suit, a round soft head, nothing else."""
    im = Image.new('RGBA', (900, 2000)); d = ImageDraw.Draw(im); k = (18, 14, 26, 255); d.ellipse((310, 20, 590, 340), fill=k); d.polygon([(420, 320), (480, 320), (500, 400), (640, 440), (690, 560), (730, 1180), (660, 1190), (610, 700), (600, 1120), (640, 1960), (480, 1960), (450, 1250), (420, 1960), (260, 1960), (300, 1120), (290, 700), (240, 1190), (170, 1180), (210, 560), (260, 440), (400, 400)], fill=k); return im.filter(ImageFilter.GaussianBlur(3))


def sheets(cut, name, note):
    """One atlas and the list of what is where on it."""
    sheet, places = atlas(cut); sheet.save(OUT + '/%s.png' % name, optimize=True); meta(OUT + '/%s.png' % name, 2048)
    json.dump(dict(texture=name, width=sheet.width, height=sheet.height, note=note, places=places), open(OUT + '/%s.json' % name, 'w'), indent=1); meta(OUT + '/%s.json' % name); return (name, sheet.width, sheet.height)


def scene(n, booth, cut):
    s = SCENE[n]; p = HOME[FLOORS[n]] + '/build/previews/%s.png' % s['place'] if FLOORS[n] in HOME else '%s/floors/%s/previews/%s.png' % (PIT, FLOORS[n], s['place']); r = ready(); sx, sy, z = s['shift']
    if os.path.exists(p): b = Image.open(p).convert('RGB'); w = b.width / z; h = w * H / W; x = (b.width - w) * (.5 + sx); y = (b.height - h) * (.5 + sy); b = b.resize((W, H), Image.LANCZOS, box=(x, max(0, y), x + w, max(0, y) + h))
    else: b = corridor()
    a = np.asarray(b, np.float32) / 255 * np.array(s.get('tone', (1, 1, 1)), np.float32); g = (a @ [.30, .59, .11])[..., None]; dark, light = [np.array(c, np.float32) / 255 for c in s['wash']]; duo = dark + (light - dark) * np.clip(g * 1.35, 0, 1); a = np.clip(a * .85 + duo * .55, 0, 1)      # half its own colors, half two inks
    yy, xx = np.mgrid[0:H, 0:W]; u, v = (xx + yy) * .7071 / 7, (xx - yy) * .7071 / 7; dot = np.cos(u * 2 * np.pi) * np.cos(v * 2 * np.pi); away = np.clip(((xx / W - .5) ** 2 * 2.4 + (yy / H - .5) ** 2 * 1.3) * 1.5, 0, 1); ink = np.clip((dot * .5 + .5 < away * .9) * 1., 0, 1)[..., None]; a = a * (1 - ink * .32) * (1 - away[..., None] * .12)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert('RGBA'); boss = s['who'][0][0]
    for id, x, foot, tall, flip in s['who']:
        fill = id[0] == '?'; id = id.lstrip('?')
        if fill and boss in r: continue
        if id not in r and id != boss: continue
        if id not in r:
            if n < 2: continue
            q = suit()
        else: q = cut[id][0]
        q = fit(q, W * .46, H * tall); q = q.transpose(Image.FLIP_LEFT_RIGHT) if flip else q; q = sticker(q, 4.5); at = (int(W * x - q.width / 2), int(H * foot - q.height)); sh = Image.new('RGBA', im.size); sh.paste((10, 6, 16, 150), (at[0] + 7, at[1] + 8), q.getchannel('A')); im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(3))); top = Image.new('RGBA', im.size); top.paste(q, at); im = Image.alpha_composite(im, top)
    return im.convert('RGB')


def backing(side=512):
    """The loud paper behind the sheets of THE PIT, printed like the others (tools/speed-ui/v030/peek.py): arrows that all point the same way."""
    n = side * 2; k = n / 512; a, b, c = [np.array(q, np.float32) / 255 for q in ((18, 58, 52), (190, 240, 60), (11, 34, 33))]; big = Image.new('L', (n, n)); low = Image.new('L', (n, n)); D = (ImageDraw.Draw(low), ImageDraw.Draw(big))
    for row in range(-1, 12):
        for col in range(-1, 8): x, y = (col * 74 + (37 if row % 2 else 0)) * k, row * 50 * k; D[1 if row % 2 else 0].polygon([(x + 5 * k, y), (x + 37 * k, y + 25 * k), (x + 69 * k, y), (x + 69 * k, y + 19 * k), (x + 37 * k, y + 44 * k), (x + 5 * k, y + 19 * k)], fill=255)
    m, d = np.asarray(big, np.float32)[..., None] / 255, np.asarray(low, np.float32)[..., None] / 255; q = a * (1 - d) + c * d; q = q * (1 - m) + b * m
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); u, v = (x + y) / 13., (x - y) / 13.; r = np.clip((np.maximum(abs(x - n / 2), abs(y - n / 2)) / (n / 2) - .62) * 1.05, 0, .44); ink = np.clip((r - np.hypot(u - np.round(u), v - np.round(v))) * 7 + .5, 0, 1) * (r > .02); q = q * (1 - .55 * ink[..., None])
    grain = np.asarray(Image.fromarray((np.random.default_rng(5).random((n // 2, n // 2)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), np.float32) / 255; q = q * (1 + (grain[..., None] - .5) * .12); return Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)).resize((side, side), Image.LANCZOS)


def index(names):
    """Keeps index.json telling the truth about the folder."""
    p = ART + '/index.json'; j = json.load(open(p)); rows = [dict(id=i, group='backs' if i == 'pit' else 'pit', resource='Warp030/%s/' % ('backs' if i == 'pit' else 'pit') + i, width=w, height=h) for i, w, h in names]; keep = [q for q in j['pictures'] if q.get('group') != 'pit' and q.get('id') != 'pit']; j['pictures'] = keep + rows; j['count'] = len(j['pictures']); t = json.dumps(j, indent=None if '\n' not in open(p).read().strip() else 1, ensure_ascii=False)
    if t != open(p).read(): open(p, 'w').write(t)


if __name__ == '__main__':
    os.makedirs(PIT + '/menu', exist_ok=True); booth = Booth(); ids = sum(FOES + TOUR, []) + PARTS
    if 'poses' in sys.argv:
        S = 330; n = 9; got = cuts(booth, ids); im = Image.new('RGB', (S * n, S * ((len(ids) + n - 1) // n)), (122, 96, 60)); D = ImageDraw.Draw(im)
        for k, i in enumerate(ids): q = sticker(fit(got[i][0], S - 30, S - 40), 5); x, y = k % n * S, k // n * S; im.paste(q, (x + (S - q.width) // 2, y + 30 + (S - 30 - q.height) // 2), q); D.text((x + 6, y + 6), i + ('' if got[i][1] else ' (stand-in)'), fill='#fff')
        im.save(PIT + '/menu/poses.png'); sys.exit()
    if 'start' in sys.argv:
        n = FLOORS.index('on-air'); scene(n, booth, cuts(booth, [w[0] for w in SCENE[n]['who']])).save(OUT + '/new_.png', optimize=True); os.replace(OUT + '/new_.png', OUT + '/on_air.png'); sys.exit()
    if 'party' in sys.argv:
        n = FLOORS.index('after-party'); im = scene(n, booth, cuts(booth, [w[0].lstrip('?') for w in SCENE[n]['who']])); im.save(OUT + '/new_.png', optimize=True); os.replace(OUT + '/new_.png', OUT + '/after_party.png'); meta(OUT + '/after_party.png', 1024)
        had = [q for q in json.load(open(ART + '/index.json'))['pictures'] if q.get('group') == 'pit' or q.get('id') == 'pit']; index([(q['id'], q['width'], q['height']) for q in had if q['id'] != 'after_party'] + [('after_party', W, H)]); sys.exit()
    note = 'x, y: top left corner of a picture in pixels from the top left. ready false = a dark shape, the foe is not finished yet. line: what the foe says of itself in foe.json; the menu has its own for the others.'
    if 'tour' in sys.argv:
        cut = cuts(booth, sum(TOUR, [])); names = [sheets(cut, 'foes_tour', note)]
        for n, f in enumerate(FLOORS):
            if n > FLOORS.index('on-air'): i = f.replace('-', '_'); im = scene(n, booth, cut); im.save(OUT + '/%s.png' % i, optimize=True); meta(OUT + '/%s.png' % i, 1024); names.append((i, W, H))
        secret().save(OUT + '/secret.png', optimize=True); meta(OUT + '/secret.png', 1024); names.append(('secret', W, H))
        had = [q for q in json.load(open(ART + '/index.json'))['pictures'] if q.get('group') == 'pit' or q.get('id') == 'pit']; new = {q[0] for q in names}; index([(q['id'], q['width'], q['height']) for q in had if q['id'] not in new] + names); sys.exit()
    cut = cuts(booth, ids); os.makedirs(OUT, exist_ok=True); meta(OUT, folder=True); names = [sheets({i: cut[i] for i in sum(FOES, []) + PARTS}, 'foes', note), sheets({i: cut[i] for i in sum(TOUR, [])}, 'foes_tour', note)]
    for n, f in enumerate(FLOORS): i = f.replace('-', '_'); im = scene(n, booth, cut); im.save(OUT + '/%s.png' % i, optimize=True); meta(OUT + '/%s.png' % i, 1024); names.append((i, W, H))
    secret().save(OUT + '/secret.png', optimize=True); meta(OUT + '/secret.png', 1024); names.append(('secret', W, H))
    im = backing(); im.save(ART + '/backs/pit.png', optimize=True); meta(ART + '/backs/pit.png', 512); names.append(('pit', 512, 512))
    index(names); print('on the headset about %.1f MB' % (sum(w * h for _, w, h in names) * 16 / 36 * 4 / 3 / 1e6))
