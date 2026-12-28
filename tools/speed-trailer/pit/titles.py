#!/usr/bin/env python3
"""Lettering of the film about THE PIT (a copy of ../titles.py with its own words and end card) in the game's zine style: letters cut from printed paper, a strip of tape, and the game's own logo.

A title is a list of rows of words. Every letter is its own scrap (Anton, the game's headline font) with halftone, a torn edge and a shadow.
Letters slap down one after another on the beat, then sit there alive: the scraps are printed three times and change ten times a second.
  frames(name, n) yields n premultiplied float RGBA pictures of 1080 x 1920.          titles.py <name> <out.png>: one still
"""
import functools, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
ANTON = ROOT + "/Assets/Ashfall/Integration/Playable/UI/Zine/Fonts/Anton-Regular.ttf"
BRAND = ROOT + "/Assets/StreamingAssets/PlayableR23/Branding/"
W, H = 1920, 1080
CREAM, INK, PINK, ACID, GOLD, CYAN, RED, VIOLET = (239, 232, 214), (21, 19, 19), (255, 46, 147), (190, 250, 30), (255, 194, 31), (26, 214, 240), (255, 47, 36), (154, 92, 255)
# paper, letter: the pairs a scrap can be cut from
SCRAPS = [(CREAM, INK), (PINK, CREAM), (INK, ACID), (ACID, INK), (CREAM, PINK), (GOLD, INK), (INK, CREAM), (CYAN, INK)]
TITLES = {  # rows, letter height, center x, y, tilt of the whole
    "stole": (["THEY STOLE", "YOUR SONG"], 250, 960, 560, -4),
    "take": (["TAKE"], 330, 520, 800, -5),
    "it": (["IT"], 330, 1010, 820, 4),
    "back": (["BACK"], 330, 1470, 800, -3),
    "takeitback": (["TAKE IT BACK"], 290, 960, 850, -3),
    "pit": (["THE PIT"], 430, 960, 400, -3),
    "v040": (["0.4.0"], 175, 1540, 860, 3),
}


def torn(size, rng, rough):
    """An uneven quadrilateral with a slightly ragged edge, as a mask at 2x."""
    w, h = size
    j = lambda: rng.uniform(-rough, rough)
    c = [(rough + j(), rough + j()), (w - rough + j(), rough + j()), (w - rough + j(), h - rough + j()), (rough + j(), h - rough + j())]
    pts = []
    for (x0, y0), (x1, y1) in zip(c, c[1:] + c[:1]):
        n = max(3, int(math.hypot(x1 - x0, y1 - y0) / 16))
        for i in range(n):
            t = i / n
            pts.append((x0 + (x1 - x0) * t + rng.uniform(-1.6, 1.6), y0 + (y1 - y0) * t + rng.uniform(-1.6, 1.6)))
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def dots(w, h, pitch, deg, level):
    """Halftone: level (h x w, 0..1) as round dots."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(deg)
    u, v = (x * math.cos(a) + y * math.sin(a)) / pitch, (-x * math.sin(a) + y * math.cos(a)) / pitch
    d = np.hypot(u - np.round(u), v - np.round(v))
    return np.clip((np.sqrt(np.clip(level, 0, 1) / math.pi) * 1.25 - d) * pitch / 1.5 + .5, 0, 1)


@functools.lru_cache(None)
def scrap(ch, height, pair, seed):
    rng = random.Random(seed)
    s = 2
    font = ImageFont.truetype(ANTON, int(height * s * .93))
    l, t, r, b = font.getbbox(ch)
    padx, pady = int(height * s * .10), int(height * s * .085)
    w, h = r - l + 2 * padx, b - t + 2 * pady
    paper, ink = [np.array(c, np.float32) / 255 for c in SCRAPS[pair]]
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
    # the paper: a dark or white screen that grows toward one corner
    shade = np.array((.08, .07, .08), np.float32) if paper.mean() > .5 else np.array((1, 1, 1), np.float32)
    grow = dots(w, h, 15 * s, 45, np.clip((y - .35) * .55, 0, .42))[..., None] * (.30 if paper.mean() > .5 else .20)
    img = paper * (1 - grow) + shade * grow
    letter = Image.new("L", (w, h), 0)
    ImageDraw.Draw(letter).text((padx - l, pady - t), ch, font=font, fill=255)
    m = np.asarray(letter, np.float32)[..., None] / 255
    off = np.roll(m, (4 * s, 4 * s), (0, 1))  # spot plate off register
    second = np.array(PINK if SCRAPS[pair][1] in (INK, ACID, CREAM) and SCRAPS[pair][0] != PINK else INK, np.float32) / 255
    img = img * (1 - off) + second * off
    wear = np.asarray(Image.effect_noise((max(2, w // 3), max(2, h // 3)), 60).resize((w, h), Image.BICUBIC), np.float32)[..., None] / 255
    face = ink * (1 - .16 * dots(w, h, 13 * s, 20, np.clip((y - .45) * .5, 0, .3))[..., None])
    m = m * np.clip((.80 - wear) * 12, .0, 1) if ink.mean() < .5 else m
    img = img * (1 - m) + face * m
    mask = np.asarray(torn((w, h), rng, 7 * s), np.float32) / 255
    inner = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9)), np.float32) / 255
    img = img * inner[..., None] + np.array((.97, .95, .90), np.float32) * (1 - inner[..., None])  # the white core of torn paper
    im = Image.fromarray((np.dstack([np.clip(img, 0, 1), mask]) * 255 + .5).astype(np.uint8), "RGBA")
    return im


def layout(name):
    rows, height, cx, cy, tilt = TITLES[name]
    rng = random.Random(name)
    out, order = [], 0
    line = height * 1.10
    for k, row in enumerate(rows):
        x, last, sizes = 0, -1, []
        for ch in row:
            if ch == " ":
                x += height * .24
                continue
            pair = rng.choice([p for p in range(len(SCRAPS)) if p != last])
            last = pair
            hh = int(height * rng.uniform(.94, 1.07))
            wide = scrap(ch, hh, pair, 1).width / 2
            sizes.append((ch, hh, pair, x + wide / 2, rng.uniform(-7, 7), (.36 if ch == "." else rng.uniform(-.045, .045)) * height))
            x += wide * .93
        shift = -x / 2
        fit = min(1.0, 1780 / x)
        for ch, hh, pair, px, deg, dy in sizes:
            out.append(dict(ch=ch, h=int(hh * fit), pair=pair, x=(px + shift) * fit, y=(k - (len(rows) - 1) / 2) * line * fit + dy, deg=deg, i=order))
            order += 1
    a = math.radians(-tilt)
    for q in out:
        q["x"], q["y"] = cx + q["x"] * math.cos(a) - q["y"] * math.sin(a), cy + q["x"] * math.sin(a) + q["y"] * math.cos(a)
        q["deg"] += tilt
    return out


@functools.lru_cache(None)
def placed(ch, h, pair, deg, variant, scale):
    rng = random.Random(f"{ch}{h}{pair}{deg}{variant}")
    im = scrap(ch, h, pair, variant + 1)
    z = scale / 2
    im = im.resize((max(1, int(im.width * z)), max(1, int(im.height * z))), Image.LANCZOS)
    return im.rotate(deg + rng.uniform(-1.4, 1.4), Image.BICUBIC, expand=True)


def over(canvas, im, cx, cy, alpha=1.0):
    """Premultiplied over, clipped to the canvas."""
    a = np.asarray(im, np.float32) / 255
    h, w = a.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(canvas.shape[1], x0 + w), min(canvas.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0:
        return
    s = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    al = s[..., 3:] * alpha
    d = canvas[Y0:Y1, X0:X1]
    d[..., :3] = d[..., :3] * (1 - al) + s[..., :3] * al
    d[..., 3:] = d[..., 3:] * (1 - al) + al


@functools.lru_cache(None)
def shadow(ch, h, pair, deg, variant, scale):
    im = placed(ch, h, pair, deg, variant, scale)
    pad = 24
    a = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0)
    a.paste(im.getchannel("A"), (pad, pad))
    a = a.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .62))
    z = Image.new("L", a.size, 8)
    return Image.merge("RGBA", (z, z, z, a))


def frames(name, n, gap=3, out=5):
    """gap: frames between letters; out: frames in which the scraps are ripped off at the end."""
    letters = layout(name)
    for f in range(n):
        c = np.zeros((H, W, 4), np.float32)
        for q in letters:
            t = f - q["i"] * gap
            if t < 0:
                continue
            scale = (1.55, 1.18, .95, 1.02, 1.0)[min(t, 4)]
            v = (f // 6 + q["i"]) % 3
            left = n - f
            dx = dy = 0
            if left <= out:
                k = (out - left + 1) / out
                rng = random.Random(q["i"])
                dx, dy = (rng.uniform(-.4, 1.2) * 900 * k * k), (rng.uniform(-1, .2) * 900 * k * k)
            over(c, shadow(q["ch"], q["h"], q["pair"], q["deg"], v, scale), q["x"] + 9 + dx, q["y"] + 13 + dy)
            over(c, placed(q["ch"], q["h"], q["pair"], q["deg"], v, scale), q["x"] + dx, q["y"] + dy)
        yield c


def endcard(n, hits=(0, 45, 68)):
    """THE PIT in scraps on the first hit, the game's own name on the second, the number on the third."""
    word = Image.open(BRAND + "logo-wordmark.png").convert("RGBA")
    word = word.crop(word.getbbox())
    word = word.resize((1050, int(word.height * 1050 / word.width)), Image.LANCZOS)
    pit, num = frames("pit", n + 99, gap=3, out=0), frames("v040", n + 99, gap=2, out=0)
    for f in range(n):
        c = np.zeros((H, W, 4), np.float32)
        if f >= hits[0]:
            c = next(pit)
        t = f - hits[1]
        if t >= 0:
            s = (1.7, 1.25, .96, 1.02, 1.0)[min(t, 4)] * (1 + .02 * f / n)
            im = word.transform((W, H), Image.AFFINE, (1 / s, 0, word.width / 2 - 760 / s, 0, 1 / s, word.height / 2 - 850 / s), Image.BICUBIC)
            over(c, im, W / 2, H / 2)
        if f >= hits[2]:
            a = next(num)
            c = c * (1 - a[..., 3:]) + a
        yield c


if __name__ == "__main__":
    name, path = sys.argv[1:3]
    gen, last = (endcard(150), 149) if name == "endcard" else (frames(name, 90), 79)
    for i, last_frame in enumerate(gen):  # one picture in memory at a time
        if i == last:
            break
    last = last_frame
    bg = np.full((H, W, 3), (.25, .45, .55), np.float32)
    Image.fromarray(((last[..., :3] + bg * (1 - last[..., 3:])).clip(0, 1) * 255).astype(np.uint8)).save(path)
