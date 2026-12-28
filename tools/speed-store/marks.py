"""marks: the logo and the icons of the store page.   python marks.py logo | icon | spatial     (small=1: drafts into /tmp/store/out)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figures import *
from press import *
from poster import TURN, OUT, TMP
JAW = 12
LIGHT = dict(rimA=(1.0, .20, .55), rimB=(.10, .80, 1.0))


def png32(im, path):
    a = np.clip(im[..., 3:], 0, 1); c = np.where(a > 1e-4, im[..., :3] / np.maximum(a, 1e-4), 0); Image.fromarray((np.concatenate([np.clip(c, 0, 1), a], -1) * 255 + .5).astype('u1'), 'RGBA').save(path)


def trimmed(im, pad=0):
    ys, xs = np.where(im[..., 3] > .004); return np.pad(im[ys.min():ys.max() + 1, xs.min():xs.max() + 1], ((pad, pad), (pad, pad), (0, 0)))


def head(n, hw, x=.5, y=.5, yaw=-14, roll=6, jaw=26, ink=7., paper=0., over_=3):
    """The dragon's head alone; hw: its width in shares of the picture."""
    S = Stage(n, n, over_); T = dict(TURN, jaw=(jaw, 0, 0)); d, _ = dragon(T, size={'head': (1.12, 1., 1.)}); keep = ('head', 'eye', 'lid', 'low', 'brow', 'glasses', 'jaw', 'tongue')
    m = d.pose('tell_breath', .7, T, {'head': (1.12, 1.0, 1.0)}, hide=[b for b in d.f.bones if not b.startswith(keep)]); c = (d.M['head'] @ np.array([0, 1.0, 2.2, 1]))[:3]
    fov = 40.; dist = 4.6 / (hw * 2 * np.tan(np.radians(fov) / 2)); a = np.radians(yaw); eye = c + np.array([np.sin(a), .05, np.cos(a)]) * dist; S.camera(eye, c, fov, roll, (x - .5, .5 - y))
    return sticker(S.draw(m, line=max(1., n / 512 * 1.5), light=LIGHT), ink=ink * n / 512, paper=paper * n / 512)


def back(n, c=(.5, .5)): return burst(n, n, c, hx('F7257F'), hx('C01B94'), hx('3B1186'), s=n / 700, rays=16, seed=11)


if __name__ == '__main__':
    what = sys.argv[1]; to = TMP if len(sys.argv) > 2 else OUT
    if what == 'logo':
        t = trimmed(title(3030), 12); assert t.shape[0] <= 1440 and t.shape[1] <= 9000, t.shape; png32(t, f'{to}/logo.png'); print(t.shape)
    if what == 'icon':   # the whole head, nothing cut: 6 % free on the tighter side (small: two jaw positions to choose from)
        n = 1024
        for jaw in (12, 24) if to == TMP else (JAW,):
            f = trimmed(head(n, .42, .5, .42, jaw=jaw, ink=7.5, paper=4.5)); k = n * .88 / max(f.shape[:2]); a = Image.fromarray((np.clip(f, 0, 1) * 255 + .5).astype('u1'), 'RGBA').resize((round(f.shape[1] * k), round(f.shape[0] * k)), Image.LANCZOS); q = np.asarray(a, np.float32) / 255
            assert f.shape[0] < n and f.shape[1] < n, f.shape; o = np.zeros((n, n, 4), np.float32); y, x = (n - q.shape[0]) // 2, (n - q.shape[1]) // 2; o[y:y + q.shape[0], x:x + q.shape[1]] = q; im = over(back(n, (.5, .46)), o)
            Image.fromarray((np.clip(im[..., :3], 0, 1) * 255 + .5).astype('u1')).resize((512, 512), Image.LANCZOS).save(f'{to}/icon{jaw if to == TMP else ""}.png'); print(jaw, f.shape, q.shape)
    if what == 'spatial':
        n = 1024; Image.fromarray((np.clip(back(n)[..., :3], 0, 1) * 255 + .5).astype('u1')).resize((512, 512), Image.LANCZOS).save(f'{to}/icon-spatial-background.png')
        f = head(n, .42, .5, .42, jaw=10, ink=7., paper=4.); f = trimmed(f); k = 388 / max(f.shape[:2]); a = Image.fromarray((np.clip(f, 0, 1) * 255 + .5).astype('u1'), 'RGBA').resize((round(f.shape[1] * k), round(f.shape[0] * k)), Image.LANCZOS); q = np.asarray(a, np.float32) / 255
        o = np.zeros((512, 512, 4), np.float32); y, x = (512 - q.shape[0]) // 2, (512 - q.shape[1]) // 2; o[y:y + q.shape[0], x:x + q.shape[1]] = q; png32(o, f'{to}/icon-spatial-foreground.png'); print(f.shape, q.shape)
