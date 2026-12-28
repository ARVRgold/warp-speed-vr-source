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
BARLOW = ROOT + "/Assets/Ashfall/Integration/Playable/UI/Zine/Fonts/BarlowCondensed-Bold.ttf"
BRAND = ROOT + "/Assets/StreamingAssets/PlayableR23/Branding/"
W, H = 1920, 1080
CREAM, INK, PINK, ACID, GOLD, CYAN, RED, VIOLET = (239, 232, 214), (21, 19, 19), (255, 46, 147), (190, 250, 30), (255, 194, 31), (26, 214, 240), (255, 47, 36), (154, 92, 255)
# paper, letter: the pairs a scrap can be cut from
SCRAPS = [(CREAM, INK), (PINK, CREAM), (INK, ACID), (ACID, INK), (CREAM, PINK), (GOLD, INK), (INK, CREAM), (CYAN, INK)]
# a card is a list of parts: rows, letter height, center x, y, tilt, and then: words (a whole word is one scrap, not each letter), the frame it starts, the colors
TITLES = {
    "stole": [(["THEY STOLE YOUR SONG"], 205, 960, 905, -2)],
    "pit": [(["CO-OP CAMPAIGN"], 270, 960, 205, -2.5), (["10 LEVELS"], 150, 520, 905, -2, True, 9, (6, 3)), (["UP TO 4 PLAYERS"], 150, 1320, 925, 1.5, True, 15, (0, 5, 3, 6))],
    "place4": [(["4"], 300, 225, 880, -5, True, 0, (0,)), (["TH"], 120, 385, 800, 3, True, 0, (6,))],
    "place3": [(["3"], 360, 235, 865, 4, True, 0, (3,)), (["RD"], 140, 430, 775, -3, True, 0, (1,))],
    "race": [(["RACE ON WINGS"], 255, 960, 205, -2.5), ],
    "arena": [(["ARENA FIGHTS"], 215, 700, 915, -2), ],
    "end": [(["BRING YOUR FRIENDS"], 190, 806, 688, -1.5, True, 5, (3, 1, 7)), (["CO-OP_CAMPAIGN RACES ARENAS ONLINE"], 78, 760, 828, -1.5, True, 28, (0, 5, 0, 3))],   # _: a gap inside one scrap
    # version 5: who you play with
    "friends": [(["RACE YOUR FRIENDS"], 215, 960, 930, -2)],
    "fight": [(["FIGHT YOUR FRIENDS"], 215, 960, 175, -2)],
    "together": [(["PLAY TOGETHER"], 270, 960, 200, -2.5)],
    "rooms": [(["PUBLIC_ROOMS"], 165, 760, 830, -2, True, 0, (3,)), (["OR_A_PRIVATE_CODE"], 125, 1130, 985, 1, True, 5, (0,))],
    "voice": [(["VOICE_CHAT"], 185, 800, 825, -2, True, 0, (1,)), (["BUILT_IN"], 135, 1240, 980, 1.5, True, 5, (0,))],
    "bots": [(["BOTS"], 150, 375, 990, -3, True, 0, (7,)), (["FILL_RACES_AND_ARENAS"], 122, 1065, 1000, 1, True, 5, (0,))],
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
    off = np.roll(m, (min(4 * s, int(height * s * .022)),) * 2, (0, 1))  # spot plate off register
    second = np.array(PINK if SCRAPS[pair][1] in (INK, ACID, CREAM) and SCRAPS[pair][0] != PINK else INK, np.float32) / 255
    img = img * (1 - off) + second * off
    wear = np.asarray(Image.effect_noise((max(2, w // 3), max(2, h // 3)), 60).resize((w, h), Image.BICUBIC), np.float32)[..., None] / 255
    face = ink * (1 - .16 * dots(w, h, 13 * s, 20, np.clip((y - .45) * .5, 0, .3))[..., None])
    m = m * np.clip((.80 - wear) * 12, .0, 1) if ink.mean() < .5 and height > 90 else m
    img = img * (1 - m) + face * m
    mask = np.asarray(torn((w, h), rng, 7 * s), np.float32) / 255
    inner = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9)), np.float32) / 255
    img = img * inner[..., None] + np.array((.97, .95, .90), np.float32) * (1 - inner[..., None])  # the white core of torn paper
    im = Image.fromarray((np.dstack([np.clip(img, 0, 1), mask]) * 255 + .5).astype(np.uint8), "RGBA")
    return im


def layout(name):
    out = []
    for part, spec in enumerate(TITLES[name]):
        rows, height, cx, cy, tilt, words, start, colors = (tuple(spec) + (False, 0, None))[:8] if len(spec) < 8 else spec
        rng = random.Random(f"{name}{part}")
        mine, order, line = [], 0, height * 1.10
        for k, row in enumerate(rows):
            x, last, sizes = 0, -1, []
            for ch in (row.split() if words else row):
                if ch == " ":
                    x += height * .24
                    continue
                ch = ch.replace("_", " ")
                pair = colors[order_in(sizes) % len(colors)] if colors else rng.choice([p for p in range(len(SCRAPS)) if p != last])
                last = pair
                hh = int(height * (1 if words else rng.uniform(.94, 1.07)))
                wide = scrap(ch, hh, pair, 1).width / 2
                sizes.append((ch, hh, pair, x + wide / 2, rng.uniform(-2.2, 2.2) if words else rng.uniform(-7, 7), (.36 if ch == "." else rng.uniform(-.045, .045)) * height))
                x += wide * (1.03 if words else .93)
            shift, fit = -x / 2, min(1.0, 1780 / x)
            for ch, hh, pair, px, deg, dy in sizes:
                mine.append(dict(ch=ch, h=int(hh * fit), pair=pair, x=(px + shift) * fit, y=(k - (len(rows) - 1) / 2) * line * fit + dy, deg=deg, i=order, start=start, words=words))
                order += 1
        a = math.radians(-tilt)
        for q in mine:
            q["x"], q["y"] = cx + q["x"] * math.cos(a) - q["y"] * math.sin(a), cy + q["x"] * math.sin(a) + q["y"] * math.cos(a)
            q["deg"] += tilt
        out += mine
    return out


def order_in(sizes):
    return len(sizes)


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


POP = (1.38, 1.12, .97, 1.015, 1.0)


def frames(name, n, gap=0, out=4, away=None):
    """A card comes as a whole and goes as a whole: every part of it is one thing that slaps down (gap: frames between its scraps, 0: all at once) and is pulled out of the picture, up or down, in `out` frames."""
    letters = layout(name)
    mid = {}
    for q in letters:
        mid.setdefault((q["start"], q["words"]), []).append(q)
    mids = {k: (sum(q["x"] for q in v) / len(v), sum(q["y"] for q in v) / len(v)) for k, v in mid.items()}
    side = away or (1 if sum(q["y"] for q in letters) / len(letters) > H / 2 else -1)
    for f in range(n):
        c = np.zeros((H, W, 4), np.float32)
        left = n - f
        dy = side * 620 * ((out - left + 1) / (out + 1)) ** 2 if left <= out else 0
        for q in letters:
            t = f - q["start"] - q["i"] * gap
            if t < 0:
                continue
            scale = POP[min(t, 4)]
            mx, my = mids[(q["start"], q["words"])]
            x, y = mx + (q["x"] - mx) * scale, my + (q["y"] - my) * scale + dy
            v = (f // 10 + q["i"]) % 3
            over(c, shadow(q["ch"], q["h"], q["pair"], q["deg"], v, scale), x + 9, y + 13)
            over(c, placed(q["ch"], q["h"], q["pair"], q["deg"], v, scale), x, y)
        yield c


# what is said, for whoever has no sound: lines, letter height, middle of the bubble, where its tail points
BUBBLES = {
    "say_song": (["YOUR SONG WAS TOO LOUD.", "I CUT IT UP."], 74, 1400, 900, (1130, 700)),
    "say_chef": (["TONIGHT'S SPECIAL", "IS YOU!"], 68, 1385, 760, (1345, 548)),
    "say_stop": (["STOP THAT!", "STOP THAT AT ONCE!"], 76, 1480, 330, (1120, 420)),
    "say_friend": (["GET UP!", "ONE MORE!"], 84, 1440, 250, (1065, 520)),
    "say_bye": (["COME BACK.", "BRING MORE NOISE."], 58, 320, 985, (-60, 1045)),
}


@functools.lru_cache(None)
def bubble(name, variant):
    """Cream paper, a thick ink line, a tail; the lettering of the game's own cards. A picture of the whole frame."""
    lines, size, cx, cy, tip = BUBBLES[name]
    s, rng = 2, random.Random(f"{name}{variant}")
    font = ImageFont.truetype(ANTON, int(size * s * .84))
    boxes = [font.getbbox(l) for l in lines]
    wide, step = max(b[2] - b[0] for b in boxes), int(size * s * 1.12)
    w, h = wide / 2 + size * s * .62, step * len(lines) / 2 + size * s * .36
    X, Y = cx * s, cy * s
    pts = []
    for i in range(72):  # a rounded box, drawn by hand
        a = 2 * math.pi * i / 72
        ca, sa = math.cos(a), math.sin(a)
        e = 4.2
        pts.append((X + math.copysign(abs(ca) ** (2 / e), ca) * w + rng.uniform(-3, 3), Y + math.copysign(abs(sa) ** (2 / e), sa) * h + rng.uniform(-3, 3)))
    tx, ty = tip[0] * s, tip[1] * s
    d = math.hypot(tx - X, ty - Y)
    nx, ny = -(ty - Y) / d, (tx - X) / d
    bx, by = X + (tx - X) / d * min(w, h) * .55, Y + (ty - Y) / d * min(w, h) * .55
    root = size * s * .42
    tail = [(bx + nx * root, by + ny * root), (tx, ty), (bx - nx * root, by - ny * root)]
    big = (W * s, H * s)
    line, inside = Image.new("L", big, 0), Image.new("L", big, 0)
    o = 8 * s
    for im, grow in ((line, o), (inside, 0)):
        g = ImageDraw.Draw(im)
        for shape in (pts, tail):
            g.polygon(shape, fill=255)
            if grow:
                g.line(shape + shape[:2], fill=255, width=2 * grow, joint="curve")
    text = Image.new("L", big, 0)
    g = ImageDraw.Draw(text)
    for k, (l, b) in enumerate(zip(lines, boxes)):
        g.text((X - (b[0] + b[2]) / 2, Y + (k - (len(lines) - 1) / 2) * step - (b[1] + b[3]) / 2), l, font=font, fill=255)
    line, inside, text = [np.asarray(i.resize((W, H), Image.BOX), np.float32)[..., None] / 255 for i in (line, inside, text)]
    y = np.arange(H, dtype=np.float32)[:, None]
    shade = dots(W, H, 13, 45, np.clip((y - cy) / (h / s) * .22, 0, .2) * np.ones((1, W), np.float32))[..., None] * .22
    paper, ink = np.array((250, 246, 234), np.float32) / 255, np.array(INK, np.float32) / 255
    rgb = ink * (1 - inside) + (paper * (1 - shade) + np.array(PINK, np.float32) / 255 * shade) * inside
    rgb = rgb * (1 - text) + ink * text
    im = Image.fromarray((np.dstack([rgb, line]).clip(0, 1) * 255 + .5).astype(np.uint8), "RGBA")
    box = im.getbbox()
    return im.crop(box), box


def bubbles(name, n, out=3):
    lines, size, cx, cy, tip = BUBBLES[name]
    for f in range(n):
        c = np.zeros((H, W, 4), np.float32)
        im, box = bubble(name, (f // 10) % 2)
        left = n - f
        s = (.45, 1.10, .97, 1.0)[min(f, 3)] if left > out else (.35, .72, 1.05)[left - 1]
        x, y = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        if s != 1:  # out of the mouth, and back
            x, y = tip[0] + (x - tip[0]) * s, tip[1] + (y - tip[1]) * s
            im = im.resize((max(2, int(im.width * s)), max(2, int(im.height * s))), Image.BICUBIC)
        over(c, im, x, y)
        yield c


def lettering(width):
    """The name of the game, with a lighter red for VR."""
    logo = Image.open(ROOT + "/deliverables/trailer-055/art/logo-stack.png").convert("RGBA")
    logo = logo.resize((width, int(logo.height * width / logo.width)), Image.LANCZOS)
    a = np.asarray(logo, np.float32).copy()
    red = np.clip((a[..., 0] - a[..., 1] - 60) / 80, 0, 1) * (np.arange(a.shape[1]) > .69 * a.shape[1]) * (np.arange(a.shape[0]) > .48 * a.shape[0])[:, None]
    a[..., :3] += red[..., None] * (np.array((255, 74, 112), np.float32) - a[..., :3]) * .75
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def namecard(n, width=960, cy=835):
    """The name early in the film: half the picture wide, on a dark place, there with the beat."""
    logo = lettering(width)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    plate = np.clip(1.35 - np.hypot((x - 960) / (width * .74), (y - cy) / (logo.height * .92)), 0, 1)[..., None] ** .7 * .82
    for f in range(n):
        s = POP[min(f, 4)] * (1 + .02 * f / n)
        k = min(1, (f + 1) / 3)
        c = np.concatenate([np.array((.045, .03, .06), np.float32) * plate * k, plate * k], 2)
        over(c, logo.resize((int(logo.width * s), int(logo.height * s)), Image.LANCZOS), W / 2, cy)
        yield c


GLASS = dict(start=.1001, scale=.9, x=1105, y=583)      # second of the cut-out joke at which the end card begins; where the left upper corner of its picture lies


def endcard(n, words=2, glass=True):
    """The game's name at once and large, what to do right under it, and one last joke in the corner (matte.py has cut it out)."""
    logo = lettering(1360)
    small = frames("end", n, out=0)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    plate = np.clip(1.25 - np.hypot((x - 960) / 900, (y - 318) / 330), 0, 1)[..., None] ** .7 * .72          # the rays go dark behind the name, so that the red VR stands out
    joke = ROOT + "/deliverables/trailer-055/art/m-glass2/%03d.png"
    last = len(os.listdir(os.path.dirname(joke))) - 1 if glass and os.path.isdir(os.path.dirname(joke)) else -1
    for f in range(n):
        c = np.concatenate([np.array((.045, .03, .06), np.float32) * plate, plate], 2)
        s = (1.6, 1.22, .965, 1.02, 1.0)[min(f, 4)] * (1 + .025 * f / n)
        im = logo.transform((W, H), Image.AFFINE, (1 / s, 0, logo.width / 2 - 960 / s, 0, 1 / s, logo.height / 2 - 318 / s), Image.BICUBIC)
        over(c, im, W / 2, H / 2)
        if f >= words:
            a = next(small)
            c = c * (1 - a[..., 3:]) + a
        if last >= 0:
            p = Image.open(joke % min(last, int(GLASS["start"] * 60) + f))
            p = np.asarray(p.resize((int(p.width * GLASS["scale"]), int(p.height * GLASS["scale"])), Image.LANCZOS), np.float32) / 255
            p = p * np.clip(np.arange(p.shape[0], dtype=np.float32) / 54, 0, 1)[:, None, None]                # the pan leaves its own picture at the top: softly
            x0, y0 = GLASS["x"], GLASS["y"]
            X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + p.shape[1]), min(H, y0 + p.shape[0])
            q = p[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
            c[Y0:Y1, X0:X1] = c[Y0:Y1, X0:X1] * (1 - q[..., 3:]) + q
        yield c


def card(name, n, **k):
    """What edit.TITLES calls by name."""
    return endcard(n) if name == "endcard" else namecard(n, **k) if name == "name" else bubbles(name, n, **k) if name in BUBBLES else frames(name, n, **k)


if __name__ == "__main__":
    name, path = sys.argv[1:3]
    at = int(sys.argv[3]) if len(sys.argv) > 3 else None
    gen, last = (endcard(240), at or 149) if name == "endcard" else (card(name, 110), at or 60)
    for i, last_frame in enumerate(gen):  # one picture in memory at a time
        if i == last:
            break
    last = last_frame
    bg = np.full((H, W, 3), (.25, .45, .55), np.float32)
    Image.fromarray(((last[..., :3] + bg * (1 - last[..., 3:])).clip(0, 1) * 255).astype(np.uint8)).save(path)
