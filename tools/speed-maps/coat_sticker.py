"""coat_sticker: the third coat of the indoor maps. Everything that stands in a room becomes a printed sticker: one flat color, a thick uneven black edge
round every face, a slip of light at the upper left, a few dots of shade at the lower right. No old wood, steel, leather or plaster picture is left.

One texture (`skin`, 1024 px, white paper that takes the color of the part) holds ink frames for faces of every shape, so a black edge costs no triangle:
a face of a x b meters gets the frame whose line comes out about 2 to 3.5 cm wide. Press(kit, ...) hooks the kit's own ways to place a part (T, P, B, card
...), so the builders of the first coat stay as they are; what is solid keeps its corners. The colors come from few inks: two for the furniture of a room (never the
hue of its wall), bone, sun yellow and night. coat_sticker_art holds the pictures."""
import colorsys
import hashlib
import inspect
import math

import numpy as np

import coat_ink as ink
import coat_sticker_art as pics
from coat_ink import BLACK, Ink
from coatkit_b import rgb
from roomkit import mf, tg

LINE, SIZE, PAD = 4.5, 1024, 2                                                             # the black edge in the texture, in pixels
FRAC = (0.20, 0.12, 0.07, 0.04, 0.022, 0.012)                                            # the edge as a part of the face, across and along
EDGE = [22, 38, 64, 112, 204, 375]
W1 = "#ffffff"
BASE = 0.84


def g(v):
    return (v, v, v)


# ================================================================================================= the skin
def _rect(b, w, h, l, seed):
    """Everything black, then the paper inside a cut that is not quite straight."""
    r = np.random.default_rng(seed); b.fill([(-1, -1), (w + 1, -1), (w + 1, h + 1), (-1, h + 1)], BLACK, 0); out = []
    for a, c in (((l, l), (w - l, l)), ((w - l, l), (w - l, h - l)), ((w - l, h - l), (l, h - l)), ((l, h - l), (l, l))):
        a, c = np.array(a), np.array(c); n = max(2, int(np.hypot(*(c - a)) / 0.3)); d = (c - a) / max(np.hypot(*(c - a)), 1e-6); e = np.array([-d[1], d[0]]); t = np.linspace(0, 1, n + 1)[:-1]; j = r.uniform(-0.18, 0.22, n) * l; j[0] = 0.55 * l
        out += [a + (c - a) * u + e * q for u, q in zip(t, j)]
    b.fill(out, g(BASE), 0); return np.array(out)


def _gloss(b, w, h, l, q=1.0):
    """The slip of light (upper left) and the dots of shade (lower right)."""
    if min(w, h) < 0.55:
        return
    m = b.mask([(l * 1.2, l * 1.2), (w - l * 1.2, l * 1.2), (w - l * 1.2, h - l * 1.2), (l * 1.2, h - l * 1.2)]); b.clip = m
    b.dots(lambda x, y: q * np.clip(((x / w) * 0.75 + (1 - y / h) * 1.0 - 1.12) / 0.7, 0, 1), g(0.60), 0.075 if min(w, h) > 1 else 0.06, 45); b.clip = None; y = h - l * 2.1; b.stroke([(l * 2.2, y), (l * 2.2 + 0.42 * (w - 4 * l), y)], l * 0.72, W1, 0.2)
    b.stroke([(l * 2.2 + 0.50 * (w - 4 * l), y), (l * 2.2 + 0.55 * (w - 4 * l), y)], l * 0.72, W1, 0.0)
    if h > 1.0:
        b.stroke([(l * 2.1, y - l * 1.4), (l * 2.1, y - l * 1.4 - 0.24 * h)], l * 0.6, W1, 0.2)


def plain(b, w, h, l, seed):
    _rect(b, w, h, l, seed); _gloss(b, w, h, l)


def wood(b, w, h, l, seed):
    """Two or three grain lines and one knot that looks at you."""
    _rect(b, w, h, l, seed); r = np.random.default_rng(seed); n = max(2, int(h / 0.26)); b.clip = b.mask([(l, l), (w - l, l), (w - l, h - l), (l, h - l)]); kx, ky = w * r.uniform(0.3, 0.7), h * r.uniform(0.42, 0.58); R = 0.13 * h
    for i in range(n):
        y = l + (h - 2 * l) * (i + 0.6) / n; x = np.linspace(0, w, 40); q = y + 0.02 * np.sin(x * 2.2 + i) + np.sign(y - ky + 1e-3) * R * 1.25 * np.exp(-((x - kx) / (1.9 * R)) ** 2) * np.exp(-abs(y - ky) / (2.2 * R)); a, c = sorted(r.uniform(0, 1, 2)); a, c = (0.0, 0.55 + 0.4 * c) if i % 2 else (0.3 * a, 1.0); k = (x / w >= a) & (x / w <= c); b.stroke(np.stack([x[k], q[k]], 1), l * 0.38, g(0.42), 0.3)
    b.disc(kx, ky, R * 1.3, g(0.62), l * 0.45, ry=R * 0.8, ink=g(0.25)); b.disc(kx, ky, R * 0.45, BLACK, 0); b.clip = None; _gloss(b, w, h, l, 0.6)


def soft(b, w, h, l, seed):
    """Upholstery: a seam along the edge and buttons in rows."""
    _rect(b, w, h, l, seed); e = l * 2.0; q = 0.085
    for a, c in (((e, e), (w - e, e)), ((w - e, e), (w - e, h - e)), ((w - e, h - e), (e, h - e)), ((e, h - e), (e, e))):
        a, c = np.array(a), np.array(c); n = max(1, int(np.hypot(*(c - a)) / (2 * q)))
        for i in range(n):
            b.stroke([a + (c - a) * (i + 0.2) / n, a + (c - a) * (i + 0.75) / n], l * 0.38, g(0.42), 0)
    n, m = max(1, int(round(w / 0.62))), max(1, int(round(h / 0.62)))
    for i in range(n):
        for j in range(m):
            x, y = (i + 0.5) * w / n, (j + 0.5) * h / m
            for s, t in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                b.stroke([(x + s * 0.07, y + t * 0.07), (x + s * 0.17, y + t * 0.17)], [l * 0.5, l * 0.15], g(0.42), 0)
            b.disc(x, y, 0.055, g(0.55), l * 0.5)
    _gloss(b, w, h, l, 0.5)


def barrel(b, w, h, l, seed):
    """Round things: once round = the width. Black rings at both ends, one light, one shade."""
    b.fill([(-1, -1), (w + 1, -1), (w + 1, h + 1), (-1, h + 1)], g(BASE), 0); b.dots(lambda x, y: 0.75 * np.clip(1 - np.abs(((x / w - 0.66 + 0.5) % 1) - 0.5) / 0.24, 0, 1), g(0.55), w / 12, 45)
    b.stroke([(w * 0.17, l * 2.2), (w * 0.17, h - l * 2.2)], w * 0.05, W1, 0.2); [b.fill([(-1, y - l), (w + 1, y - l), (w + 1, y + l), (-1, y + l)], BLACK, 0) for y in (0, h)]


def stocking(b, w, h, l, seed):
    """A column in a striped stocking."""
    barrel(b, w, h, l, seed); n = 9
    for i in range(1, n, 2):
        y0, y1 = h * i / n, h * (i + 1) / n; b.fill([(-1, y0), (w + 1, y0), (w + 1, y1), (-1, y1)], g(0.30), 0)
    [b.stroke([(-0.1, h * i / n), (w + 0.1, h * i / n)], l * 0.8, BLACK, 0) for i in range(1, n)]


def post(b, w, h, l, seed):
    """Tall posts and pipes are candy canes: slanted stripes between two black edges."""
    b.fill([(-1, -1), (w + 1, -1), (w + 1, h + 1), (-1, h + 1)], g(0.96), 0); n = 8; H = h / n
    for i in range(-1, n + 1):
        y = i * H; b.fill([(-0.05, y), (w + 0.05, y + w * 0.8), (w + 0.05, y + w * 0.8 + H / 2), (-0.05, y + H / 2)], g(0.42), l * 0.9)
    b.stroke([(w * 0.24, 0), (w * 0.24, h)], w * 0.05, W1, 0); [b.fill([(x - l, -1), (x + l, -1), (x + l, h + 1), (x - l, h + 1)], BLACK, 0) for x in (0, w)]


def disc(b, w, h, l, seed):
    b.fill([(-1, -1), (w + 1, -1), (w + 1, h + 1), (-1, h + 1)], BLACK, 0); c = w / 2; b.disc(c, c, c - l, g(BASE), 0)
    if w > 0.5:
        b.clip = b.mask(ink.oval(c, c, c - l * 1.3)); b.dots(lambda x, y: np.clip(((x + h - y) / w - 1.10) / 0.7, 0, 1), g(0.60), 0.07, 45); b.clip = None; b.stroke(ink.oval(c, c, c - 2.3 * l, None, 0, 14, 105, 165), l * 0.7, W1, 0.1)


def ball(b, w, h, l, seed):
    """A sphere: light above, shade below, a black line where it meets the ground."""
    b.fill([(-1, -1), (w + 1, -1), (w + 1, h + 1), (-1, h + 1)], g(BASE), 0); b.dots(lambda x, y: 1.1 * np.clip(0.50 - y / h, 0, 1) * 2, g(0.55), w / 16, 45); [b.disc(w * q, h * 0.70, w * 0.05, W1, 0, ry=h * 0.07) for q in (0.2, 0.7)]; b.fill([(-1, -1), (w + 1, -1), (w + 1, h * 0.10), (-1, h * 0.10)], BLACK, 0)


def pillow(b, w, h, l, seed):
    ball(b, w, h, l, seed); b.stroke([(-0.1, h * 0.46), (w + 0.1, h * 0.46)], l * 0.9, BLACK, 0.3); r = np.random.default_rng(seed)
    for i in range(10):
        x = w * (i + 0.5) / 10; b.stroke([(x, h * 0.46), (x + r.uniform(-0.05, 0.05), h * (0.46 + r.uniform(0.10, 0.22)))], [l * 0.6, l * 0.2], BLACK, 0)


def tooth(b, w, h, l, seed):
    """The side of a step: a right triangle (corner at the upper left)."""
    b.fill([(-1, -1), (w + 1, -1), (w + 1, h + 1), (-1, h + 1)], BLACK, 0); b.fill([(l, l * 2.6), (l, h - l), (w - 2.6 * l, h - l)], g(0.96), 0); b.clip = b.mask([(l, l * 2.6), (l, h - l), (w - 2.6 * l, h - l)]); b.dots(lambda x, y: np.clip(0.75 - y / h + 0.2 * x / w, 0, 1), g(0.66), 0.09, 45); b.clip = None


def folds(b, w, h, l, seed):
    """A curtain, 4 folds: u once along, v from hem to rail."""
    b.fill([(-1, -1), (w + 1, -1), (w + 1, h + 1), (-1, h + 1)], g(BASE), 0); r = np.random.default_rng(seed)
    for i in range(4):
        x = w * (i + 0.5) / 4; q = w / 4; b.fill([(x + 0.10 * q, h), (x + 0.44 * q, h), (x + 0.44 * q, 0), (x + 0.02 * q, 0)], g(0.52), 0); b.stroke([(x + 0.46 * q, h), (x + 0.44 * q, h * 0.5), (x + 0.48 * q, 0)], [l * 0.6, l * 0.9, l * 1.3], BLACK, 0.3); b.stroke([(x - 0.30 * q, h * 0.92), (x - 0.32 * q, h * 0.35)], [l * 0.9, l * 0.3], W1, 0.2)
        if i % 2:
            b.stroke([(x + 0.05 * q, h * 0.02), (x + 0.0 * q, h * r.uniform(0.35, 0.55))], [l * 0.9, l * 0.2], BLACK, 0.2)
    b.fill([(-1, h - l * 1.1), (w + 1, h - l * 1.1), (w + 1, h + 1), (-1, h + 1)], BLACK, 0); b.fill([(-1, -1), (w + 1, -1), (w + 1, l * 1.0), (-1, l * 1.0)], BLACK, 0); [b.stroke([(w * (i + 0.2) / 14, l * 2.4), (w * (i + 0.7) / 14, l * 2.4)], l * 0.45, BLACK, 0) for i in range(14)]


def flat(b, w, h, l, seed):
    b.fill([(-1, -1), (w + 1, -1), (w + 1, h + 1), (-1, h + 1)], g(0.92), 0)


def _cells():
    c = {("flat",): (12, 12, flat)}
    for i in range(5):
        for j in range(i, 6):
            if i < 4 or j < 5:
                c["plain", i, j] = (EDGE[j], EDGE[i], plain)
                if i >= 2:
                    c["wood", i, j] = (EDGE[j], EDGE[i], wood)
                    if j < 5:
                        c["soft", i, j] = (EDGE[j], EDGE[i], soft)
    for i, h in enumerate((20, 46, 108, 214)):
        c["barrel", i] = (84, h, barrel)
    for i, h in enumerate((40, 90, 170)):
        c["disc", i] = (h, h, disc)
    c.update({("stocking",): (84, 280, stocking), ("post",): (44, 280, post), ("ball",): (110, 80, ball), ("pillow",): (110, 80, pillow), ("tooth",): (84, 84, tooth), ("folds",): (204, 200, folds)}); return c


class Skin(object):
    def __init__(self):
        self.todo = _cells(); self.at = {}; shelves = []; y = 0
        for n, (w, h, _) in sorted(self.todo.items(), key=lambda q: (-q[1][1], -q[1][0])):
            for s in shelves:
                if h <= s[1] and s[2] + w + 2 * PAD <= SIZE and s[1] - h < 0.5 * h + 8:
                    break
            else:
                s = [y, h, 0]; shelves.append(s); y += h + 2 * PAD
            self.at[n] = (s[2] + PAD, s[0] + PAD, w, h); s[2] += w + 2 * PAD
        assert y <= SIZE, "the skin needs %d rows" % y

    def paint(self, size=SIZE):
        out = np.ones((SIZE, SIZE, 3)) * 0.92; p = PAD
        for i, (n, (x, y, w, h)) in enumerate(self.at.items()):
            b = Ink(w / 100, h / 100, W1, size=(w, h), ss=4, seed=i); self.todo[n][2](b, w / 100, h / 100, LINE / 100, 11 + i); a = b.array(0.0); out[y - p:y + h + p, x - p:x + w + p] = np.pad(a, ((p, p), (p, p), (0, 0)), "edge")
        return out

    def uv(self, n, u, v, inset=0.5):
        x, y, w, h = self.at[n]; u, v = np.clip(u, 0, 1), np.clip(v, 0, 1); return np.stack([(x + inset + u * (w - 2 * inset)) / SIZE, 1 - (y + inset + (1 - v) * (h - 2 * inset)) / SIZE], -1)


# ================================================================================================= colors
def hue(c):
    return colorsys.rgb_to_hsv(*[float(min(max(v, 0), 1)) for v in rgb(c)])


def far(a, b):
    d = abs(a - b) % 1.0; return min(d, 1 - d)


def deep(c, q=0.52):
    """The dark brother of an ink: darker and a little toward violet."""
    c = rgb(c); return c * q * (1 - 0.25) + np.array([0.20, 0.10, 0.42]) * 0.25


class Press(object):
    """inks: the loud colors the furniture of this map may have. rooms: the coat's rooms; a room may name its own with stuff=(main, second)."""
    BONE, SUN, NIGHT, PALE = "#fbf0da", "#ffd02e", "#4d3a94", "#e4e6ff"

    def __init__(self, house, inks, night=None, pale=None, sun=None, layout=None, screens=None, decals=None, seed=0):
        k = self.k = house.k; self.h = house; self.inks = [rgb(c) for c in inks]; self.skin = Skin(); self.pair = {}; self.M0 = None; self.n = {}; self.layout, self.screens, self.decals = layout, screens, decals; self.rugs = []; self.NIGHT, self.PALE, self.SUN = night or self.NIGHT, pale or self.PALE, sun or self.SUN
        self.B0 = k.B; self.role = None; self.thin = 0.085; self.same = 0.055; house.after.insert(0, lambda h: self.leftovers()); k.press = self

    # ---- materials: call after the builder's own materials()
    def materials(self):
        k = self.k; rev = hashlib.sha1((inspect.getsource(ink) + inspect.getsource(inspect.getmodule(Press))[:9800]).encode()).hexdigest()[:10]; art = hashlib.sha1((inspect.getsource(ink) + inspect.getsource(pics)).encode()).hexdigest()[:10]
        one = lambda a, al=None: dict(albedo=a, height=np.full(a.shape[:2], 0.5), rough=np.full(a.shape[:2], 0.85), metal=np.zeros(a.shape[:2]), ao=np.ones(a.shape[:2]), alpha=np.ones(a.shape[:2]) if al is None else al)      # noqa: E731
        tg.GENERATORS["st_skin"] = lambda size=SIZE, seed=0, **_: one(self.skin.paint())
        k.material("trim", "st_skin", 1.0, SIZE, dict(rev=rev)); k.material("cloth", "st_skin", 1.0, SIZE, dict(rev=rev), cull="off", transparency="cutout", alpha_cutoff=0.5)
        for key, lay, size, kw in (("props", self.layout, 1024, {}), ("screen", self.screens, None, dict(unshaded=True)), ("decal", self.decals, None, dict(transparency="cutout", alpha_cutoff=0.5))):
            if lay is None:
                continue
            size = size or lay.pop("size", 512); lay.pop("size", None); q = "st_%s_%s" % (key, k.slug.replace("-", "_")); f = pics.sheet if key != "decal" else pics.cutouts; tg.GENERATORS[q] = lambda size=size, seed=0, f=f, lay=lay, **_: one(*f(lay, size)); k.material(key, q, 1.0, size, dict(rev=art, layout={a: list(c) if isinstance(c, tuple) else c for a, c in lay.items()}), **kw)
            cells = pics.cells(lay, size)
            if key == "props":
                k.cells_ = cells
            elif key == "screen":
                k.screens = cells
            else:
                k.decals = cells
        import roomkit as rk
        self.boards(); self.one_skin(); k.bands = rk.trim_bands(); [setattr(k, q, getattr(self, q)) for q in ("T", "P", "B", "drape", "rug", "pillow", "balloon", "column", "round_table")]

    def boards(self):
        """The frames of the score boards come straight from the scene, not through the kit: they get their black edge here."""
        s = self.k.s; old = s.scoreboard

        def scoreboard(*a, **kw):
            n = len(s.items); out = old(*a, **kw)
            for it in s.items[n:]:
                if it.mesh is not None and it.mesh.nt and s.mats[it.mat].name == self.k.mat["trim"].name:
                    m = self.unweld(it.mesh.copy()); m.C[:, :3] = np.float32(rgb(self.SUN)); it.mesh = m
            return out
        s.scoreboard = scoreboard

    def one_skin(self):
        """Curtains wear the same picture as everything else: one file, one texture in memory."""
        h, k = self.h, self.k; old = k.s.build

        def build(*a, **kw):
            import json
            import os
            out = old(*a, **kw); p = os.path.join(out, "map.json"); m = json.load(open(p)); rows = {q["name"]: q for q in m["materials"]}
            if "cloth" in rows and "trim" in rows and rows["cloth"]["color"] != rows["trim"]["color"]:
                f = rows["cloth"]["color"]; rows["cloth"]["color"] = rows["trim"]["color"]; json.dump(m, open(p, "w"), separators=(",", ":"))
                if not any(f in q.values() for q in m["materials"]):
                    os.remove(os.path.join(out, f))
            return out
        k.s.build = build; del h

    # ---- whose color
    def room_at(self, p):
        k = self.k; L = int(np.clip(np.searchsorted(np.array(k.levels), p[1] + 0.35, "right") - 1, 0, len(k.levels) - 1)); return k.who(L, float(p[0]), float(p[2]))

    def stuff(self, key):
        """The two inks of a room's furniture: as far as possible from its walls and floor, and from each other."""
        if key not in self.pair:
            r = self.h.room(key) if key else self.h.default
            if "stuff" in r:
                self.pair[key] = [rgb(c) for c in r["stuff"]]
            else:
                w = [(hue(r["up"][1]), 1.0), (hue(r["dado"][1]), 0.6), (hue(r["floor"][1]), 0.75)]; w = [(h[0], q) for h, q in w if h[1] > 0.25]; cost = lambda c, more=(): min([far(hue(c)[0], h) / q for h, q in w + list(more)] + [0.5])      # noqa: E731
                a = max(self.inks, key=cost); b = max((c for c in self.inks if c is not a), key=lambda c: cost(c, [(hue(a)[0], 0.8)])); self.pair[key] = [a, b]
        return self.pair[key]

    def snap(self, c, key):
        """Any old paint -> the nearest ink, but not the ink of the wall behind it."""
        q = self._snap(c, key); w = hue(self.h.room(key)["up"][1]) if key else (0, 0, 0)
        if w[1] > 0.35 and hue(q)[1] > 0.35 and far(hue(q)[0], w[0]) < self.same:
            main, second = self.stuff(key); return main if hue(q)[2] > 0.62 else deep(main)
        return q

    def _snap(self, c, key):
        c = np.maximum(rgb(c), 0); m = max(float(c.max()), 1e-3); h, s, v = colorsys.rgb_to_hsv(*(c / max(m, 1.0))); main, second = self.stuff(key)
        if s < 0.24:
            return rgb(self.BONE) if v > 0.62 else rgb(self.PALE) * 0.80 if v > 0.42 else rgb(self.NIGHT) if v > 0.10 else rgb("#1d1630")
        if 0.03 < h < 0.13 and v < 0.62:                                     # brown
            return rgb(main) if v > 0.28 else deep(main)
        if v < 0.10:
            return rgb("#1d1630")
        q = min(self.inks + [rgb(self.SUN)], key=lambda i: far(hue(i)[0], h) + 0.25 * max(0.0, 0.45 - hue(i)[1])); return q if v > 0.36 else deep(q)

    def tone(self, strip, tint, key):
        t = np.asarray(rgb(tint), float) * np.ones(3); m = float(t.max()); sat = (m - float(t.min())) / max(m, 1e-3); lum = float(t @ [0.30, 0.55, 0.15]); main, second = self.stuff(key); dark = lum < 0.66
        if strip in ("leather", "cloth"):
            c = self.snap(t, key) if sat > 0.22 or strip == "cloth" else (second if lum > 0.3 else deep(second)); return c if strip == "cloth" or lum > 0.2 else deep(second)
        if sat > 0.34:
            return self.snap(t / m, key) if not dark else deep(self.snap(t / m, key), 0.62)
        c = {"wood": main, "ply": rgb("#ffe2a4"), "brass": rgb(self.SUN), "steel": rgb(self.PALE), "white": rgb(self.BONE), "black": rgb(self.NIGHT)}[strip]; return deep(c) if dark and strip in ("wood", "white", "steel") or (strip == "ply" and lum < 0.30) else c

    # ---- which frame
    @staticmethod
    def pick(f, most):
        return int(np.argmin(np.abs(np.log(np.array(FRAC[:most])) - math.log(max(f, 1e-4)))))

    def quads(self, P, R, style):
        """UVs of flat four-cornered faces P (n, 4, 3), corners in order; R turns them into the world."""
        out = np.zeros((len(P), 4, 2))
        for i, q in enumerate(P):
            e1, e2 = (q[1] - q[0] + q[2] - q[3]) / 2, (q[3] - q[0] + q[2] - q[1]) / 2; a, b = np.linalg.norm(e1), np.linalg.norm(e2)
            if min(a, b) < 0.043:
                out[i] = self.skin.uv(("flat",), np.full(4, 0.5), np.full(4, 0.5)); continue
            c = q.mean(0); d1, d2 = R @ e1 / a, R @ e2 / b; n = np.cross(d1, d2); n = n if abs(n[1]) < 0.9 else np.array([0, 1.0, 0]); long, short, la, lb = (d1, d2, a, b) if a >= b else (d2, d1, b, a); x, y = (q - c) @ (e1 / a), (q - c) @ (e2 / b); s, t = (x, y) if a >= b else (y, x)
            if abs(long[1]) > 0.7:                                            # upright: the light sits at the top, on the left
                s = -s * np.sign(long[1])
            elif abs(short[1]) > 0.3 and short[1] < 0:
                t = -t
            if abs(long[1]) > 0.9 and la > 3.6 and lb < 0.75:
                out[i] = self.skin.uv(("post",), t / lb + 0.5, 0.5 - s / la); continue
            w = min(max(0.010 + 0.050 * lb, 0.013), 0.034); j = self.pick(w / lb, 5); m = max(self.pick(w / la, 6), j); st = style if j >= 2 else "plain"
            if (st, j, m) not in self.skin.at:
                m = min(m, 4); st = st if (st, j, m) in self.skin.at else "plain"
            out[i] = self.skin.uv((st, j, m), s / la + 0.5, t / lb + 0.5)
        return out

    @staticmethod
    def pieces(I, n):
        lab = np.arange(n)
        while True:
            new = lab.copy(); low = lab[I].min(1)
            for c in range(3):
                np.minimum.at(new, I[:, c], low)
            new = new[new]
            if (new == lab).all():
                return lab
            lab = new

    def skinned(self, m, style, R=np.eye(3), k=1.0):
        """Gives a mesh its UVs on the skin (its corners stay where they are). k: scale of the coordinates. Small one-color pieces share their corners."""
        m = self._skinned(m, style, R, k); f = np.abs(m.UV - np.float32(self.skin.uv(("flat",), 0.5, 0.5))).max(1) < 1e-6
        if f.sum() < 12:
            return m
        q = np.concatenate([np.round(m.P.astype(float) * 5000), np.where(f, 0, np.arange(m.nv) + 1)[:, None], np.round(m.C * 64)], 1).astype(np.int64); _, i, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
        if len(i) == m.nv:
            return m
        N = np.zeros((len(i), 3)); np.add.at(N, inv, m.N.astype(float)); l = np.linalg.norm(N, axis=1, keepdims=True); N = np.where(l > 1e-3, N / np.maximum(l, 1e-9), m.N[i]); r = mf.Mesh(m.P[i], inv[m.I], N, m.UV[i]); r.C[:] = m.C[i]; r.tags = m.tags; return r

    def _skinned(self, m, style, R=np.eye(3), k=1.0):
        if m.nv % 4 == 0 and m.nt * 2 == m.nv and (m.I.reshape(-1, 6) // 4 == np.arange(m.nt // 2)[:, None]).all():
            m.UV = np.float32(self.quads(m.P.reshape(-1, 4, 3).astype(float) * k, R, style).reshape(-1, 2)); return m
        if m.nv == 6 and m.nt == 6:                                          # a rod
            m.UV = np.float32(self.skin.uv(("flat",), np.full(6, 0.5), np.full(6, 0.5))); return m
        lab = self.pieces(m.I.astype(np.int64), m.nv); UV = np.zeros((m.nv, 2)); old = m.UV.astype(float); P, N = m.P.astype(float) * k, m.N.astype(float)
        for q in np.unique(lab[m.I[:, 0]]):
            v = np.flatnonzero(lab == q); p, n = P[v], N[v]
            if np.ptp(p, axis=0).max() < 0.075:
                UV[v] = self.skin.uv(("flat",), 0.5, 0.5); continue
            if (n @ n[0] > 0.995).all():                                     # flat: a disc or some other outline
                a = np.cross(n[0], [0, 1.0, 0]) if abs(n[0][1]) < 0.9 else np.array([1.0, 0, 0]); a /= np.linalg.norm(a); b = np.cross(n[0], a); s, t = (p - p.mean(0)) @ a, (p - p.mean(0)) @ b; w, h = np.ptp(s), np.ptp(t); s, t = (s - s.min()) / max(w, 1e-6), (t - t.min()) / max(h, 1e-6); rim = np.hypot(s - 0.5, t - 0.5)
                if len(v) > 6 and np.sort(rim)[1] > 0.40:
                    i = int(np.argmin(np.abs(np.log(np.array([0.25, 0.11, 0.06])) - math.log(min(max(0.010 + 0.03 * w, 0.014), 0.034) * 2 / max(w, 1e-3))))); UV[v] = self.skin.uv(("disc", i), s, t)
                elif min(w, h) < 0.05:
                    UV[v] = self.skin.uv(("flat",), 0.5, 0.5)
                else:
                    lb = min(w, h); e = min(max(0.010 + 0.050 * lb, 0.013), 0.034); j = self.pick(e / lb, 5); i = min(max(self.pick(e / max(w, h), 6), j), 5 if j < 4 else 4); UV[v] = self.skin.uv(("plain", j, i), *((s, t) if w >= h else (t, s)))
                continue
            u, w = old[v, 0], old[v, 1]; du, dw = np.ptp(u), np.ptp(w); near = lambda x, d: (np.abs(np.sort(p[np.abs(x - x.min()) < 1e-3 * d + 1e-9], axis=0) - np.sort(p[np.abs(x - x.max()) < 1e-3 * d + 1e-9], axis=0)).max() < 1e-2 if (np.abs(x - x.min()) < 1e-3 * d + 1e-9).sum() == (np.abs(x - x.max()) < 1e-3 * d + 1e-9).sum() else False)      # noqa: E731
            if du < 1e-6 or dw < 1e-6:
                UV[v] = self.skin.uv(("flat",), 0.5, 0.5); continue
            s, t = (u - u.min()) / du, (w - w.min()) / dw; along = dw
            if near(w, dw) and not near(u, du):                              # a tube: v runs round it
                s, t, along = t, s, du
            elif near(u, du) and near(w, dw):                                # a ring: the black line runs round its outside
                along = dw
            r = np.ptp(p, axis=0); poles = sum(np.linalg.norm(p[np.abs(t - e) < 1e-3] - p[np.abs(t - e) < 1e-3][0], axis=1).max() < 1e-4 for e in (0, 1))
            if poles == 2:
                UV[v] = self.skin.uv(("ball",), s, t)
            else:
                e = min(max(0.012 + 0.03 * along, 0.016), 0.04); i = int(np.argmin(np.abs(np.log(np.array([0.25, 0.10, 0.042, 0.021])) - math.log(e / max(along, 1e-3))))); UV[v] = self.skin.uv(("barrel", i), np.full(len(s), 0.32) if self.girth(p, s) > self.BIG or self.lank(p) else s, t)
            del r
        m.UV = np.float32(UV); return m

    @staticmethod
    def lank(p):
        """A long bent tube: its dots would come out three times as long as wide."""
        q = p - p.mean(0); e = np.sqrt(np.maximum(np.linalg.eigvalsh(q.T @ q / len(p)), 0)); return len(p) >= 24 and e[2] > 0.45 and e[2] > 4.5 * e[0]

    lumps = ("brick", "plaster")                                             # materials whose loose bits become flat ink
    force = None                                                             # f(strip, tint) -> ink or None
    sock = False                                                             # True: stockings in the room's second ink instead of bone
    BIG = 2.6                                                                # m round: from here on a barrel is flat

    @staticmethod
    def girth(p, s):
        """How far it is round a tube: the way along the points of its widest ring."""
        o = np.argsort(s); c = p.mean(0); return 2 * math.pi * float(np.median(np.sort(np.linalg.norm(p - c, axis=1))[: max(3, len(p) // 2)])) if len(o) > 8 and np.ptp(p, axis=0).min() > 0.8 else 0.0

    # ---- the kit's ways to place a part
    def where(self, mesh):
        k = self.k; c = mesh.P.astype(float).mean(0); return k._pt(c)

    def T(self, name, mesh, tint=(1, 1, 1), collide=None, scale=1.0):
        self.B("trim", mesh, tint, collide, name)

    def P(self, mesh, tint, collide=None, mat="plain"):
        self.B(mat, mesh, tint, collide)

    def B(self, mat, mesh, tint=None, collide=None, strip=None):
        import roomkit as rk
        k = self.k
        if mesh is None or mesh.nt == 0:
            return
        if mat not in ("trim", "plain", "cloth"):
            if mat == "props" and tint is None and np.ptp(mesh.C[:, :3], axis=0).max() > 0.1:      # heaps of loose sheets: every sheet a clean color
                c = mesh.C[:, :3]; v = np.maximum(c.max(1, keepdims=True), 1e-3); q = c / v; mesh.C[:, :3] = np.float32(np.clip(1.08 * (1 - (1 - q) * 1.6), 0.12, 1.2))
            if mat in self.lumps and not collide and mesh.nt <= 12:   # loose bricks and lumps of wall: one flat ink each
                k_ = float(np.mean(tint)) if tint is not None else 1.0; mesh.UV = np.float32(self.skin.uv(("flat",), np.full(mesh.nv, 0.5), np.full(mesh.nv, 0.5))); mesh.C[:, :3] = np.float32((rgb(self.h.tear[1]) if self.h.tear and mat == "brick" else rgb(self.BONE)) * (0.8 + 0.4 * k_)); k.bins.setdefault(("trim", None, k.group), []).append(k._in(mesh)); return
            return self.B0(mat, mesh, tint, collide)
        if mat == "plain" and collide:                                       # solid paint keeps its material (its sound); leftovers() dresses it
            return self.B0(mat, mesh, self.snap(mesh.C[:, :3].mean(0) if tint is None else tint, self.room_at(self.where(mesh))) * 1.12, collide)
        key = self.role or self.room_at(self.where(mesh)); own = tint is None and np.ptp(mesh.C[:, :3], axis=0).max() > 0.02; self.n[mat] = self.n.get(mat, 0) + mesh.nt
        if strip is None and mat == "trim":                                  # a card on a strip: the strip is written in its texture row
            strip = rk.TRIM[int(np.clip((1 - float(mesh.UV[:, 1].mean())) * 8, 0, 7))]
        if own:
            c = self.snap(mesh.C[:, :3].mean(0), key); q = mesh.C[:, :3] @ np.array([0.3, 0.55, 0.15]); col = np.where((q > q.mean() * 0.9)[:, None], c, deep(c, 0.7))
        else:
            c = mesh.C[:, :3].mean(0) if tint is None else tint; col = self.tone(strip, c, key) if mat == "trim" else self.snap(c, key)
        R = np.eye(3); s = 1.0
        if k.M is not None:
            s = float(np.linalg.norm(k.M[:3, 0])); R = k.M[:3, :3] / s
        ob = (mesh.tags or {}).get("obbs") or ()
        if strip == "white" and mesh.nt == 12 and len(ob) == 1:              # a big white tin thing takes the ink of the room
            h = np.sort(np.asarray(ob[0][2], float) * 2 * s); col = np.asarray(self.stuff(key)[0]) if h[1] * h[2] > 0.7 and float(np.asarray(rgb(c)).max()) > 0.6 else col
        if self.force is not None and not own:                               # a map may name the ink of a part itself
            q = self.force(strip, np.asarray(rgb(c), float)); col = col if q is None else np.asarray(rgb(q))
        if mesh.nt == 12 and mesh.nv == 24 and len(ob) == 1:
            h = np.sort(np.asarray(ob[0][2], float) * 2 * s)
            if h[1] < self.thin:                                                  # thin bars: one color, shared corners
                mesh = rk.slim(mesh, 0.19); mesh.UV = np.float32(self.skin.uv(("flat",), np.full(mesh.nv, 0.5), np.full(mesh.nv, 0.5)))
            else:
                mesh = self.skinned(mesh, {"wood": "wood", "ply": "wood", "leather": "soft", "cloth": "soft"}.get(strip, "plain"), R, s)
        else:
            mesh = self.skinned(mesh, {"wood": "wood", "ply": "wood", "leather": "soft"}.get(strip, "plain"), R, s)
        mesh.C[:, :3] = np.float32(np.asarray(col) * 1.16); mesh = k._in(mesh); k.bins.setdefault(("trim" if mat == "plain" else mat, collide, k.group), []).append(mesh)

    # ---- things that need more than a frame
    def drape(self, top, along, n, w, h, color, folds=5, gather=0.0, ragged_=0.06):
        """The kit's curtain with drawn folds."""
        k = self.k; u_ = lambda q: np.asarray(q, float) / np.linalg.norm(q); top, al, n = np.asarray(top, float), u_(along), u_(n); m = max(4, int(round(w / 0.35))) * 1 + 1; r = np.random.default_rng(int(abs(top @ [31, 7, 53]) * 10) % 100000); P, U, I = [], [], []; reps = max(1, round(w / 1.15)); key = self.room_at(k._pt(top)); c = self.snap(color, key)      # noqa: E731
        seg = max(1, int(math.ceil((m - 1) / (4 * reps)))) * 4                 # quads for one repeat of the picture
        for q in range(reps):
            for j, t in enumerate((0.0, 0.5, 1.0)):
                for i in range(seg // (1 if reps > 1 else 1) + 1):
                    f = (q + i / seg) / reps; x = (f - 0.5) * w * (1 - gather * math.sin(math.pi * t)); z = (0.05 if (i + q * seg) % 2 else -0.05) * (0.5 + 0.7 * t); P.append(top + al * x + n * z - np.array([0, h * t + (0.5 * ragged_ * math.sin(f * 9 + r.uniform(0, 0.4)) if j == 2 else 0), 0])); U.append((i / seg, 1 - t))
            b = q * 3 * (seg + 1)
            for j in range(2):
                for i in range(seg):
                    a = b + j * (seg + 1) + i; I += [(a, a + 1, a + seg + 2), (a, a + seg + 2, a + seg + 1)]
        P, U = np.array(P), np.array(U); mesh = mf.Mesh(P, np.array(I), np.tile(n, (len(P), 1)), self.skin.uv(("folds",), U[:, 0], U[:, 1])); mesh.C[:, :3] = np.float32(np.asarray(c) * 1.16); k.bins.setdefault(("cloth", None, k.group), []).append(k._in(mesh)); self.n["cloth"] = self.n.get("cloth", 0) + mesh.nt

    def rug(self, w, l, cell="rug", tint=(1, 1, 1), y=0.012, x=0.0, z=0.0, spin=0.0):
        k = self.k; k.quad("props", (x, y + (k.floor_y if k.M is None else 0.0), z), (0, 1, 0), w, l, (0, 0, 1), k.cells_[cell], (1.05, 1.05, 1.05), spin)

    def round_table(self, r=0.5, h=0.76, cloth=None, style="wood", tint=(1, 1, 1), solid=True):
        """With a cloth: a flat top with a black rim, and a skirt of drawn folds with a black hem."""
        k = self.k
        if cloth is None:
            return self.k.__class__.round_table(k, r, h, None, style, tint, solid)
        self.k.__class__.round_table(k, r, h, None, "wood", tint, solid); key = self.room_at(k._pt((0, h, 0))); c = self.snap(cloth, key); n = 12; a = np.arange(n + 1) * 2 * np.pi / n; q = np.stack([np.cos(a), np.sin(a)], 1); lo = 1.16 + 0.05 * np.cos(a * 6)
        P = np.concatenate([[[0, h + 0.012, 0]], np.stack([q[:n, 0] * r * 1.03, np.full(n, h + 0.012), q[:n, 1] * r * 1.03], 1)]); U = np.concatenate([[[0.5, 0.5]], 0.5 + 0.49 * q[:n]]); top = mf.Mesh(P, np.array([(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]), np.tile([0, 1.0, 0], (n + 1, 1)), self.skin.uv(("disc", 1), U[:, 0], U[:, 1]))
        P, U, N, I = [], [], [], []
        for g_ in range(n // 4):                                             # the picture holds four folds: it goes round in thirds
            for i in range(5):
                j = g_ * 4 + i; P += [(q[j, 0] * r * 1.03, h + 0.012, q[j, 1] * r * 1.03), (q[j, 0] * r * lo[j], h - 0.36 - 0.03 * math.cos(a[j] * 3), q[j, 1] * r * lo[j])]; U += [(i / 4, 1), (i / 4, 0)]; N += [(q[j, 0], 0.2, q[j, 1])] * 2
            for i in range(4):
                b = g_ * 10 + 2 * i; I += [(b, b + 2, b + 3), (b, b + 3, b + 1)]
        U = np.array(U, float); skirt = mf.Mesh(np.array(P), np.array(I), np.array(N), self.skin.uv(("folds",), U[:, 0], U[:, 1]))
        for m in (top, skirt):
            m.C[:, :3] = np.float32(np.asarray(c) * 1.16); k.bins.setdefault(("cloth", None, k.group), []).append(k._in(m)); self.n["cloth"] = self.n.get("cloth", 0) + m.nt

    def pillow(self, x, y, z, ry=0.0, w=0.62, d=0.40, tint=(1.0, 0.98, 0.94), rx=0.0, rz=0.0):
        k = self.k; m = mf.sphere(0.5, 8, 4).scale(w, 0.20, d); uv = m.UV.astype(float); uv = (uv - uv.min(0)) / np.ptp(uv, axis=0); m.UV = np.float32(self.skin.uv(("pillow",), uv[:, 0], uv[:, 1])); m = m.rotate(x=rx, y=ry, z=rz).move(x, y + 0.08, z); m.C[:, :3] = np.float32(self.snap(tint, self.room_at(self.where(m))) * 1.16); k.bins.setdefault(("trim", None, k.group), []).append(k._in(m))

    def balloon(self, p, color, string=1.0, r=0.17):
        """A balloon with a face, both sides."""
        import roomkit as rk
        k = self.k; p = np.asarray(p, float); m = mf.sphere(r, 12, 8).scale(1, 1.18, 1); self.face(m, "balloon", self.snap(color, self.room_at(k._pt(p))) * 1.1, p); self.T("black", rk.rod(p - [0, r * 1.2, 0], p - [0.05, r + string, 0.04], 0.007))

    def face(self, m, cell, tint, p, turn=0.0):
        """A ball with a picture: the picture's whole width goes once round it."""
        k = self.k; uv = m.UV.astype(float); uv = (uv - uv.min(0)) / np.ptp(uv, axis=0); a, b, c, d = k.cells_[cell]; e = 0.004; m.UV = np.float32(np.stack([a + e + (c - a - 2 * e) * uv[:, 0], b + e + (d - b - 2 * e) * uv[:, 1]], 1)); m = m.rotate(y=turn) if turn else m; self.B0("props", m.move(*p), np.asarray(tint, float))

    def column(self, x, z, y, h=None, r=0.26, style="wood", base=0.38, tint=(1, 1, 1), collide=True):
        """A column in a striped stocking and a shoe box of a foot."""
        k = self.k; h = k.clear if h is None else h; a = self.stuff(self.room_at((x, y + 1, z))); m = mf.cylinder(r, h - 0.62, 12, False).move(x, y + 0.40, z); uv = m.UV.astype(float); uv = (uv - uv.min(0)) / np.ptp(uv, axis=0); m.UV = np.float32(self.skin.uv(("stocking",), uv[:, 0], uv[:, 1])); m.C[:, :3] = np.float32(np.asarray(a[1] if self.sock else rgb(self.BONE)) * 1.12); k.bins.setdefault(("trim", None, k.group), []).append(m)
        for c, b in (((2 * base, 0.42, 2 * base), y), ((2 * base, 0.22, 2 * base), y + h - 0.24)):
            self.P(mf.box(*c).move(x, b, z), a[0]) if False else self._solid(mf.box(*c).move(x, b, z), a[0])
        for v in (0.44, h - 0.27):
            self._solid(mf.lathe([(r, -0.045), (r + 0.055, 0.0), (r, 0.045)], 12, cap_ends=False).move(x, y + v, z), rgb(self.SUN))
        if collide:
            k.s.box_collider((x, y + h / 2, z), (2 * r, h, 2 * r), name=style + " column")

    def _solid(self, mesh, color, style="plain"):
        """A part in exactly this ink."""
        k = self.k; R = np.eye(3) if k.M is None else k.M[:3, :3]; mesh = self.skinned(mesh, style, R); mesh.C[:, :3] = np.float32(rgb(color) * 1.16); k.bins.setdefault(("trim", None, k.group), []).append(k._in(mesh))

    # ---- after the coat has cleaned up: what still wears plain paint
    def leftovers(self):
        """Loose faces in plain paint (stair treads, pieces that wore a wall's picture) get their black edge too; solid paint gets a skin of its own."""
        h, k, s = self.h, self.k, self.k.s; plain = k.mat["plain"].name; n = 0
        for it in list(s.items):
            if not it.visible or s.mats[it.mat].name != plain or id(it) in k.shell or not it.mesh.nt:
                continue
            m = it.mesh.copy(); T = m.I; q = mf.Mesh(m.P, T, m.N, m.UV); q.C[:] = m.C; old = (it.mesh.I[:, 0] % 1).sum(); del old; m = self.unweld(q)
            if it.collide:
                h.hide(it); it = s.add(m, k.mat["trim"], collide=None, shadows=False); it.float_ok = 1
            else:
                it.mesh = m; it.mat = s.material(k.mat["trim"])
            n += m.nt
        print("  leftovers in plain paint dressed: %d triangles; parts: %s" % (n, self.n))

    def cull(self):
        """Faces nobody can see: undersides a hand above the floor, upper sides that touch the ceiling."""
        h, k, s = self.h, self.k, self.k.s; y = np.array(k.levels, float); n = 0
        for it in s.items:
            if not it.visible or id(it) in k.shell or not it.mesh.nt or s.mats[it.mat].name in ("glow", "beam", "decal"):
                continue
            T = it.mesh.P[it.mesh.I].astype(float); fn = it.mesh.face_normals(); lo, hi = T[:, :, 1].min(1), T[:, :, 1].max(1); L = np.clip(np.searchsorted(y, hi + 0.05, "right") - 1, 0, len(y) - 1); bad = (fn[:, 1] < -0.9) & (hi - y[L] < 0.34)
            up = np.flatnonzero((fn[:, 1] > 0.9) & (lo - y[L] > 4.1)); up = [i for i in up if (int(L[i]), k.who(int(L[i]), *T[i].mean(0)[[0, 2]])) not in k.voids and k.lid_here(int(L[i]), *k.cell_of(*T[i].mean(0)[[0, 2]]))]; bad[up] = True
            if bad.any():
                if it.collide and it.collide != "box" and it.collider is None:
                    it.collider = it.mesh.copy()
                it.mesh = it.mesh.select(~bad); n += int(bad.sum())
        print("  faces nobody can see: %d" % n)

    def unweld(self, m):
        """Flat faces of a loose mesh (connected triangles in one plane) become frames of their own."""
        P, I = m.P.astype(float), m.I.astype(np.int64); T = P[I]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); _, w = np.unique(np.concatenate([np.round(P * 500), ], 1).astype(np.int64), axis=0, return_inverse=True); w = w.reshape(-1); key = np.concatenate([np.round(fn * 40), np.round((T.mean(1) * fn).sum(1) * 50)[:, None]], 1).astype(np.int64); _, pl = np.unique(key, axis=0, return_inverse=True); pl = pl.reshape(-1)
        cid = w[I] * (pl.max() + 1) + pl[:, None]; u, idx = np.unique(cid, return_inverse=True); idx = idx.reshape(-1, 3); lab = self.pieces(idx, len(u)); g_ = lab[idx[:, 0]]; Q, J, NN, UV, C = [], [], [], [], []; base = 0
        for q in np.unique(g_):
            f = np.flatnonzero(g_ == q); vs, inv = np.unique(I[f], return_inverse=True); p = P[vs]; n = fn[f[0]]; a = np.array([1.0, 0, 0]) if abs(n[1]) > 0.9 else np.cross([0, 1.0, 0], n); a /= np.linalg.norm(a); b = np.cross(n, a)
            if abs(n[1]) > 0.9:                                              # turn the frame with the longest edge
                J3 = inv.reshape(-1, 3); e = np.sort(np.concatenate([J3[:, [0, 1]], J3[:, [1, 2]], J3[:, [2, 0]]]), 1); e, c = np.unique(e, axis=0, return_counts=True); e = e[c == 1]; d = p[e[:, 1]] - p[e[:, 0]] if len(e) else np.array([[1.0, 0, 0]]); d = d[np.argmax(np.linalg.norm(d, axis=1))]; d = d / max(np.linalg.norm(d), 1e-9)
                if min(abs(d[0]), abs(d[2])) > 0.02:
                    a = d; b = np.cross(n, a)
            x, y = p @ a, p @ b; w_, h_ = np.ptp(x), np.ptp(y); x, y = (x - x.min()) / max(w_, 1e-6), (y - y.min()) / max(h_, 1e-6); lb = min(w_, h_); area = 0.5 * np.linalg.norm(np.cross(T[f, 1] - T[f, 0], T[f, 2] - T[f, 0]), axis=1).sum()
            if lb < 0.05 or area < 0.35 * w_ * h_:
                uv = np.repeat(self.skin.uv(("flat",), 0.5, 0.5)[None], len(vs), 0)
            else:
                e = min(max(0.010 + 0.050 * lb, 0.013), 0.034); j = self.pick(e / lb, 5); i = min(max(self.pick(e / max(w_, h_), 6), j), 5 if j < 4 else 4); uv = self.skin.uv(("plain", j, i), *((x, y) if w_ >= h_ else (y, x)))
            Q.append(p); J.append(inv.reshape(-1, 3) + base); NN.append(m.N[vs]); UV.append(uv); C.append(m.C[vs]); base += len(vs)
        r = mf.Mesh(np.concatenate(Q), np.concatenate(J), np.concatenate(NN), np.concatenate(UV)); r.C[:] = np.concatenate(C); return r


# ================================================================================================= stairs, seams, faces on machines
def jaws(h, tread=None, gum="#ff4f5e", tooth_=None, tongue=None):
    """Every stair is a jaw: the sides of the steps are teeth, the underside is a picture (tongue: name of a painting, as wide as the flight)."""
    k, s, p = h.k, h.k.s, h.k.press; n = 0
    for (x, z, y0, y1, run, width, toward), key in h.flights:
        d = np.array({"+z": (0, 0, 1.0), "-z": (0, 0, -1.0), "+x": (1.0, 0, 0), "-x": (-1.0, 0, 0)}[toward]); r = np.cross([0, 1.0, 0], d); foot = np.array([x, y0, z], float); N = None
        for it in s.items:                                                   # how many steps: count the treads
            if N is None and it.visible and it.mesh.nt:
                c = it.mesh.P[it.mesh.I].astype(float).mean(1) - foot; fn = it.mesh.face_normals(); on = (fn[:, 1] > 0.98) & (c @ d > 0) & (c @ d < run) & (np.abs(c @ r) < width / 2) & (np.abs(c[:, 1] - (c @ d) * (y1 - y0) / run) < 0.36)
                if on.sum() >= 16:
                    N = len(np.unique(np.round(c[on, 1] * 50)))
        if not N:
            print("  no steps found at", foot.tolist()); continue
        go, rise = run / N, (y1 - y0) / N
        for sg in (-1, 1):
            P, U, I, NN = [], [], [], []
            for i in range(N):
                o = foot + r * sg * (width / 2 + 0.004) + d * go * i + [0, rise * i, 0]; q = [o - [0, 0.02, 0], o + [0, rise, 0], o + d * go + [0, rise, 0]]; b = len(P); P += q; U += [(0, 0), (0, 1), (1, 1)]; NN += [r * sg] * 3; I.append((b, b + 1, b + 2) if np.cross(q[1] - q[0], q[2] - q[0]) @ (r * sg) > 0 else (b, b + 2, b + 1))
            U = np.array(U, float); m = mf.Mesh(np.array(P), np.array(I), np.array(NN), p.skin.uv(("tooth",), U[:, 0], U[:, 1])); m.C[:, :3] = np.float32(rgb(tooth_ or p.BONE) * 1.05); it = s.add(m, k.mat["trim"], collide=None, shadows=False); it.float_ok = 1; n += 1
        if tongue:
            al = d * run + np.array([0, y1 - y0, 0]); L = np.linalg.norm(al); al /= L; nn = np.cross(al, r); nn = nn if nn[1] > 0 else -nn; c0 = foot - nn * (0.31 - rise * 0.30 + 0.012); seg = 8; w = (width - 0.1) / 2; P, U, I = [], [], []
            for i in range(seg + 1):
                for e in (-1, 1):
                    P.append(c0 + al * L * i / seg + r * e * w); U.append(((e + 1) / 2, i / seg))
            for i in range(seg):
                a = 2 * i; I += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
            P, U = np.array(P), np.array(U, float); I = np.array(I); I = I if np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]]) @ nn < 0 else I[:, ::-1]; m = mf.Mesh(P, I, np.tile(-nn, (len(P), 1)), h.sheet.uv(tongue, *((U[:, 1], 1 - U[:, 0]) if h.sheet.todo[tongue][0] > h.sheet.todo[tongue][1] else (U[:, 0], U[:, 1])))); it = s.add(m, k.mat[h.sheet.at[tongue][0]], collide=None, shadows=False); it.float_ok = 1; k.shell.add(id(it))
    print("  jaws: %d sides of stairs" % n)


def seams(h, strip="bite", tint="#f3e9d2", wide=0.30, floor=False):
    """Where two rooms meet without a wall, a row of teeth hangs along the line on the ceiling (a painted strip, 2.5 cm below it), so that two
    colors of ceiling never meet in a hard cut."""
    k = h.k; n = 0; c = k.cell; P, U, I, C = [], [], [], []
    for L, y in enumerate(k.levels):
        for i in range(k.nx):
            for j in range(k.nz):
                a = k.at(L, i, j)
                for di, dj in ((1, 0), (0, 1)):
                    if i + di >= k.nx or j + dj >= k.nz:
                        continue
                    b = k.at(L, i + di, j + dj)
                    if a is None or b is None or a == b or (L, "x" if di else "z", (i + 1) if di else (j + 1), j if di else i) in k.wall_at or not (k.lid_here(L, i, j) and k.lid_here(L, i + di, j + dj)):
                        continue
                    if h.room(a)["ceil"] == h.room(b)["ceil"]:
                        continue
                    x, z = k.gx + (i + di) * c, k.gz + (j + dj) * c; t = np.array([0, 0, c]) if di else np.array([c, 0, 0]); o = np.array([x, y + k.clear - 0.025, z], float); e = np.array([1.0, 0, 0]) if di else np.array([0, 0, 1.0]); u0 = z if di else x
                    for sg in (-1, 1):
                        q = [o, o + t, o + t + e * sg * wide, o + e * sg * wide]; m = len(P); P += q; U += [(u0, 1), (u0 + c, 1), (u0 + c, 0), (u0, 0)]; C += [tint] * 4; f = [(m, m + 1, m + 2), (m, m + 2, m + 3)]; I += f if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0 else [(m, m + 2, m + 1), (m, m + 3, m + 2)]
                    n += 1
    if n:
        U = np.array(U, float); m = mf.Mesh(np.array(P), np.array(I), np.tile([0, -1.0, 0], (len(P), 1)), h.strips.uv(strip, U[:, 0] * 2.0, 0.32 + 0.68 * U[:, 1])); m.C[:, :3] = np.float32(rgb(tint)); it = k.s.add(m, k.mat["strips"], collide=None, shadows=False); it.float_ok = 1; k.shell.add(id(it))
    print("  seams between rooms: %d" % n)
