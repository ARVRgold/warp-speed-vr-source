"""poster: the key art of the store page, one design in every format.

    python poster.py draft                 all formats small, on one sheet (/tmp/store/out/sheet.png)
    python poster.py <name> [<name> ...]   finished pictures into deliverables/store
Names: hero-cover cover-landscape cover-square cover-portrait mini-landscape trailer-cover

A shark plays the chainsaw guitar (level 6) on the head of HOARD ROCK, the dragon of level 7; a bulldog and a yeti fly beside
them under the microphone and the amplifier glider. Numbers are shares of the picture, y from the top."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figures import *
from press import *
OUT = os.path.join(SPEED, 'deliverables/store'); TMP = '/tmp/store/out'
# size; title (width in shares of the height, x, y); dragon (x, y of the snout, width of the head in shares of the height, yaw); shark (x, y of its feet, height); friends (x, y, size)
WIDE = dict(title=(.92, .5, .600), head=(.588, .270, .39, -10), shark=(.372, .448, .395), left=(.135, .39, .84), right=(.870, .43, .84))
F = {
    'cover-landscape': dict(WIDE, size=(2560, 1440), crowd=13),
    'trailer-cover': dict(WIDE, size=(2560, 1440), crowd=13),
    'cover-square': dict(size=(1440, 1440), title=(.78, .5, .622), head=(.625, .315, .385, -12), shark=(.315, .497, .40), left=(.075, .30, .5), right=(.945, .38, .5), crowd=7),
    'cover-portrait': dict(size=(1008, 1440), title=(.585, .5, .64), head=(.645, .345, .335, -12), shark=(.275, .552, .37), left=None, right=None, crowd=5, big=.195),
    'hero-cover': dict(WIDE, size=(3000, 900), left=(.235, .40, .95), right=(.765, .40, .9), crowd=19),
    'mini-landscape': dict(WIDE, size=(1080, 360), left=(.235, .40, .95), right=(.765, .40, .9), crowd=17),
}


TURN = {'head': (12, 0, 0), 'jaw': (40, 0, 0), 'lidL': (-34, 0, 0), 'lidR': (-34, 0, 0), 'browL': (-10, 0, 0), 'browR': (-10, 0, 0)}
PAPER = 5.


LIMBS = [a + b for a in ('arm', 'fore', 'hand', 'leg', 'shin', 'foot') for b in 'LR'] + ['tail%d' % i for i in range(1, 7)]     # they would hang out below the title
# the crowd in front of the stage, from the middle outward: name, size, turn
CROWD = [('talkinghead', 1., 0), ('sunnyside', .95, 8), ('wobble', 1.05, -10), ('popstar', 1.0, 10), ('hothead', 1.1, -8), ('pufferpunk', 1., 14), ('oddsock', 1.05, -14), ('subwoofer', 1.05, 10), ('kernel', 1., -8),
         ('baggageclaim', 1.05, 12), ('popper', .95, -12), ('discjockey', 1., 8), ('icescream', 1.1, -10), ('klepto', 1.05, 10), ('hungerpang', 1.05, -10), ('nigiri', 1.05, 8), ('binbelly', 1.05, -12), ('redgiant', 1.1, 8), ('smoothie', 1.1, -8)]


def crowd(P, W, H, n, s, th, L, size=.165):
    im = np.zeros((H, W, 4), np.float32); step = W / H / n; rng = np.random.default_rng(8); order = sorted(range(n), key=lambda i: (i % 2 == 0, -i))
    for i in order:
        id, k, turn = CROWD[i]; side = (i + 1) // 2 * (1 if i % 2 else -1); x = .5 + side * step / (W / H); y = .955 - (.0 if i % 2 else -.03) + rng.uniform(-.012, .012); r = size * k
        im = over(im, sticker(P.draw(place(P, foe(id, 'idle', .3), x, y, 1 / (r * th), turn - side / n * 40, -12, -side / n * 16 + turn * .4, mid=(0, 0, 0)), line=2.6, light=L), ink=9 * s))
    y = np.linspace(0, 1, H)[:, None, None]; q = np.clip((y - .80) / .20, 0, 1); im[..., :3] *= 1 - q * (1 - np.array([.62, .34, .80], np.float32)) * .95; return im


def compose(name, k=1., over_=2):
    f = F[name]; W, H = [int(round(q * k)) for q in f['size']]; s = H / 1440.; S = Stage(W, H, over_); L = dict(rimA=(1.0, .20, .55), rimB=(.10, .80, 1.0))
    d, dm = dragon(TURN, size={'head': (1.12, 1.0, 1.0)}); M = d.M['head']; nose = (M @ np.array([0, .55, 4.2, 1]))[:3]
    fov = 62.; x, y, hw, yaw = f['head']; t = np.tan(np.radians(fov) / 2); dist = 4.6 / (hw * 2 * t); a = np.radians(yaw); eye = nose + np.array([np.sin(a), .10, np.cos(a)]) * dist; FAR = (eye, nose, fov, 5, (x - .5, .5 - y)); S.camera(*FAR)
    c = (.5, .40); im = burst(W, H, c, hx('FFE14A'), hx('F7257F'), hx('3B1186'), s=s, rays=24, seed=11); im = over(im, streaks(W, H, c, n=70, r=(.55, 1.3), s=s, seed=4))
    dm = d.pose('tell_breath', .7, TURN, {'head': (1.12, 1.0, 1.0)}, hide=LIMBS)
    # a violet glow under the lower line of the title, in the screen of the burst, so that VR stands off the pink
    X, Y = np.meshgrid((np.arange(W) / W - .5) * W / H, np.arange(H) / H); tw, tx, ty = f['title']; g = np.exp(-(X / (tw * .62)) ** 2 - ((Y - ty - tw * .13) / (tw * .20)) ** 2)[..., None]; im[..., :3] = im[..., :3] * (1 - .62 * g) + hx('4A12A8') * .62 * g
    im = over(im, shards(W, H, c, n=40, r=(.55, 1.2), s=s))
    im = over(im, sticker(S.draw(dm, line=3.0, light=L), ink=9 * s)); CLOSE = ((0, 0, 0), (0, 0, 1), 50); P = S; P.camera(*CLOSE); th = 2 * np.tan(np.radians(25))
    for q, g, a in ((f['left'], ('rivet_bruiser', 'mic_stand', dict(one=True)), (-24, -14, 14)), (f['right'], ('frostline_surveyor', 'amp_stack', {}), (56, -34, -14))):
        if not q: continue
        fly = P.draw(place(P, flyer(g[0], g[1], **g[2]), q[0], q[1], 4.4 / q[2], *a, mid=(0, -.1, 0)), line=2.6, light=L); fly[(np.abs(X) < tw * .455) & (Y > ty - tw * .19) & (Y < ty + tw * .21)] = 0      # nothing of it looks through the gaps of the letters
        im = over(im, sticker(fly, ink=9 * s, paper=PAPER * s))
    im = over(im, crowd(P, W, H, f['crowd'], s, th, L, f.get('big', .165)))
    tw, tx, ty = f['title']; im = put(im, title(int(tw * H)), W * tx, H * ty)
    S.camera(*FAR); bite = S.draw(d.pose('tell_breath', .7, TURN, {'head': (1.12, 1.0, 1.0)}, hide=[b for b in d.f.bones if not b.startswith(('head', 'eye', 'lid', 'low', 'brow', 'glasses'))]), line=3.0, light=L); im = over(im, sticker(bite, ink=6 * s))
    x, y, z = f['shark']; P.camera(*CLOSE); shk = P.draw(place(P, player(head=(2, 16, 8), lean=(-12, 6, 6), headk=1.35, face=(-.10, .10, 1.), legs=dict(footL=(-.40, .16, .10), footR=(.44, .14, .0))), x, y, 1.95 / (z * th), -4, -8, -6, mid=(0, .06, 0)), line=2.6, light=L); im = over(im, sticker(shk, ink=10 * s, paper=PAPER * s)); return im


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'draft':
        k = .5; os.makedirs(TMP, exist_ok=True); names = a[1:] or ['cover-landscape', 'cover-square', 'cover-portrait', 'hero-cover']
        for n in names: im = compose(n, .5 if n != 'hero-cover' else .6); png(im, f'{TMP}/{n}.png'); print(n)
    else:
        for n in a: t = time.time(); im = compose(n, 1., 2); png(im, f'{OUT}/{n}.png'); print(n, round(time.time() - t, 1), 's')
