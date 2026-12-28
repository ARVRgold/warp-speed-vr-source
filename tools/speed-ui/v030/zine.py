"""Warp Speed 0.3.0 zine art engine (lane P): SVG drawing helpers, the headless Chromium renderer and the print shop.

How a picture is made
  1. A Python function draws an SVG with *plate colors*, not real ones: red channel = black toner, green = spot ink 1,
     blue = spot ink 2. #f00 is solid black, #800 is 50 % black, #0f0 is solid spot, #ff0 is black over spot, #000 is bare paper.
  2. Chromium renders it once at 2x; the three channels are the three printing plates.
  3. `press()` wobbles the plates, screens every tint to halftone dots, slides the spot plate a little off register,
     wears the toner and lays the inks on paper. `poster()` tears the print and pastes it on a sheet with tape or staples.
Everything here is original; no outside images. Needs numpy + Pillow + scipy (env warp_art).
"""
import hashlib, math, os, random, subprocess, tempfile
from contextlib import contextmanager
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

CHROME = os.path.expanduser('~/.cache/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-linux64/chrome-headless-shell')

# plate colors
K, W, C, G = '#f00', '#000', '#0f0', '#00f'
def k(a): return '#%02x0000' % round(255 * a)
def c(a): return '#00%02x00' % round(255 * a)
def g(a): return '#0000%02x' % round(255 * a)
def kc(a, b=1.0): return '#%02x%02x00' % (round(255 * a), round(255 * b))
def kg(a, b=1.0): return '#%02x00%02x' % (round(255 * a), round(255 * b))

# real inks
def rgb(h): return np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255], np.float32) / 255
PAPER = rgb(0xDDD4BF) * .87          # the menu shows paper at about 80 %; a photo print sits a touch brighter
TONER = rgb(0x151313)
INK = {'gas': rgb(0xF2EA00), 'road': rgb(0x9DF01A), 'noise': rgb(0xFF2F24), 'nerve': rgb(0x9A5CFF), 'gold': rgb(0xFFC21F),
       'pink': rgb(0xFF2E93), 'cyan': rgb(0x1AD6F0), 'orange': rgb(0xFF7A1A)}


# ---------------------------------------------------------------- drawing
def f(v): return ('%.2f' % v).rstrip('0').rstrip('.')

def lerp(a, b, t): return a + (b - a) * t

def catmull(pts, closed=True, n=0):
    """SVG path through the points (Catmull-Rom to Bezier)."""
    p = [tuple(q) for q in pts]; m = len(p)
    d = 'M%s %s' % (f(p[0][0]), f(p[0][1]))
    for i in range(m if closed else m - 1):
        p0, p1, p2, p3 = (p[(i - 1) % m], p[i], p[(i + 1) % m], p[(i + 2) % m]) if closed else (p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, m - 1)])
        a = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6); b = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += 'C%s %s %s %s %s %s' % tuple(f(v) for v in (*a, *b, *p2))
    return d + ('Z' if closed else '')

def spline(pts, per=14):
    """Sampled Catmull-Rom curve (list of points)."""
    p = [np.array(q, float) for q in pts]; out = []
    for i in range(len(p) - 1):
        p0, p1, p2, p3 = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for t in np.linspace(0, 1, per, endpoint=False):
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(p[-1]); return out

def sides(pts, widths, per=14):
    """Left and right rail of a brush stroke whose width runs through `widths`."""
    s = spline(pts, per); n = len(s); L, R = [], []
    ws = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(widths)), widths)
    for i in range(n):
        a, b = s[max(i - 1, 0)], s[min(i + 1, n - 1)]; t = b - a; t = t / (np.hypot(*t) or 1); q = np.array([-t[1], t[0]])
        L.append(s[i] + q * ws[i] / 2); R.append(s[i] - q * ws[i] / 2)
    return s, L, R

def pol(cx, cy, r, deg): a = math.radians(deg); return cx + r * math.cos(a), cy + r * math.sin(a)


class Art:
    def __init__(self, w, h, seed=1):
        self.w, self.h, self.o, self.defs, self.r, self.n = w, h, [], [], random.Random(seed), 0

    def raw(self, s): self.o.append(s)
    def _s(self, fill, stroke, sw, extra):
        s = 'fill="%s"' % (fill or 'none')
        if stroke: s += ' stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round"' % (stroke, f(sw))
        return s + (' ' + extra if extra else '')
    def path(self, d, fill=K, stroke=None, sw=0, extra=''): self.raw('<path d="%s" %s/>' % (d, self._s(fill, stroke, sw, extra)))
    def poly(self, pts, fill=K, stroke=None, sw=0, jit=0, extra=''):
        if jit: pts = [(x + self.r.uniform(-jit, jit), y + self.r.uniform(-jit, jit)) for x, y in pts]
        self.path('M' + 'L'.join('%s %s' % (f(x), f(y)) for x, y in pts) + 'Z', fill, stroke, sw, extra)
    def blob(self, pts, fill=K, stroke=None, sw=0, extra=''): self.path(catmull(pts), fill, stroke, sw, extra)
    def curve(self, pts, stroke=K, sw=4, extra=''): self.path(catmull(pts, False), None, stroke, sw, extra)
    def line(self, x1, y1, x2, y2, stroke=K, sw=4, extra=''): self.path('M%s %sL%s %s' % (f(x1), f(y1), f(x2), f(y2)), None, stroke, sw, extra)
    def circle(self, x, y, r, fill=K, stroke=None, sw=0, extra=''): self.raw('<circle cx="%s" cy="%s" r="%s" %s/>' % (f(x), f(y), f(r), self._s(fill, stroke, sw, extra)))
    def oval(self, x, y, rx, ry, fill=K, stroke=None, sw=0, rot=0, extra=''):
        self.raw('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" transform="rotate(%s %s %s)" %s/>' % (f(x), f(y), f(rx), f(ry), f(rot), f(x), f(y), self._s(fill, stroke, sw, extra)))
    def rect(self, x, y, w, h, fill=K, stroke=None, sw=0, r=0, rot=0, extra=''):
        self.raw('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" transform="rotate(%s %s %s)" %s/>' % (f(x), f(y), f(w), f(h), f(r), f(rot), f(x + w / 2), f(y + h / 2), self._s(fill, stroke, sw, extra)))
    @contextmanager
    def group(self, t='', extra=''):
        self.raw('<g transform="%s" %s>' % (t, extra)); yield; self.raw('</g>')
    @contextmanager
    def clip(self, d):
        self.n += 1; i = 'c%d' % self.n
        self.defs.append('<clipPath id="%s"><path d="%s"/></clipPath>' % (i, d)); self.raw('<g clip-path="url(#%s)">' % i); yield; self.raw('</g>')
    def lin(self, x1, y1, x2, y2, *stops):
        self.n += 1; i = 'g%d' % self.n
        self.defs.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%s" y1="%s" x2="%s" y2="%s">%s</linearGradient>' % (i, f(x1), f(y1), f(x2), f(y2), ''.join('<stop offset="%s" stop-color="%s"/>' % s for s in stops)))
        return 'url(#%s)' % i
    def rad(self, x, y, r, *stops):
        self.n += 1; i = 'g%d' % self.n
        self.defs.append('<radialGradient id="%s" gradientUnits="userSpaceOnUse" cx="%s" cy="%s" r="%s">%s</radialGradient>' % (i, f(x), f(y), f(r), ''.join('<stop offset="%s" stop-color="%s"/>' % s for s in stops)))
        return 'url(#%s)' % i
    def bg(self, fill): self.rect(-20, -20, self.w + 40, self.h + 40, fill)

    # ---- marks
    def brush(self, pts, widths, fill=K, stroke=None, sw=0, per=14, caps=False):
        """A stroke of changing width: limbs, hair, snakes, gouges."""
        s, L, R = sides(pts, widths, per); self.raw('<!--b-->')
        self.poly(L + R[::-1], fill, stroke, sw)
        if caps:
            self.circle(*s[0], widths[0] / 2, fill, stroke, sw); self.circle(*s[-1], widths[-1] / 2, fill, stroke, sw)
            if stroke: self.poly(L + R[::-1], fill)
        self.raw('<!--/b-->')
    def gouge(self, x1, y1, x2, y2, w=6, fill=W, bend=0):
        """One cut of a lino knife: pointed at both ends."""
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2; dx, dy = x2 - x1, y2 - y1
        self.brush([(x1, y1), (mx - dy * bend, my + dx * bend), (x2, y2)], [0, w * .8, w, w * .7, 0], fill, per=8)
    def hatch(self, x1, y1, x2, y2, n, length, ang, w=4, fill=W, vary=.35):
        """A row of gouges along a line."""
        for i in range(n):
            t = (i + .5) / n; x, y = lerp(x1, x2, t), lerp(y1, y2, t); l = length * (1 + self.r.uniform(-vary, vary)) / 2; a = math.radians(ang + self.r.uniform(-4, 4))
            self.gouge(x - math.cos(a) * l, y - math.sin(a) * l, x + math.cos(a) * l, y + math.sin(a) * l, w, fill)
    def burst(self, x, y, r1, r2, n, fill=K, stroke=None, sw=0, jit=.18, rot=0, squash=1):
        pts = []
        for i in range(n * 2):
            r = (r2 if i % 2 == 0 else r1) * (1 + self.r.uniform(-jit, jit)); a = math.radians(rot + 180 * i / n + self.r.uniform(-3, 3))
            pts.append((x + r * math.cos(a), y + r * math.sin(a) * squash))
        self.poly(pts, fill, stroke, sw)
    def rays(self, x, y, r, n, fill=K, duty=.5, rot=0, r0=0, jit=0):
        for i in range(n):
            a = rot + 360 * i / n + self.r.uniform(-jit, jit); h = 180 / n * duty
            self.poly([pol(x, y, r0, a), pol(x, y, r, a - h), pol(x, y, r, a + h)] if not r0 else [pol(x, y, r0, a - h * .3), pol(x, y, r, a - h), pol(x, y, r, a + h), pol(x, y, r0, a + h * .3)], fill)
    def speed(self, x, y, r0, r1, n, fill=K, w=9, a0=0, a1=360, jit=.35):
        """Focus lines that point at (x, y)."""
        for i in range(n):
            a = lerp(a0, a1, (i + self.r.random()) / n); s = r0 * (1 + self.r.uniform(-jit, jit)); p, q = pol(x, y, s, a), pol(x, y, r1, a); wd = w * self.r.uniform(.4, 1.3)
            nx, ny = -math.sin(math.radians(a)) * wd / 2, math.cos(math.radians(a)) * wd / 2
            self.poly([p, (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny)], fill)
    def bolt(self, x1, y1, x2, y2, w=22, fill=K, stroke=None, sw=0, kinks=3, amp=.22):
        """A cut-paper lightning bolt, wide at the start and pointed at the end."""
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L; A = amp * L / (kinks + 1) * .62; mid = [(0, A)]
        for i in range(1, kinks + 1):                                                     # run down one way, step back up and across, run again
            t = i / (kinks + 1); q = 1 - t * .55; mid += [(t + .045, -A * q), (t - .045, A * q)]
        l, r = [], []
        for t, s in mid:
            h = w * (1 - t * .72) / 2; px, py = x1 + dx * t + nx * s, y1 + dy * t + ny * s; l.append((px + nx * h, py + ny * h)); r.append((px - nx * h, py - ny * h))
        if stroke: self.poly(l + [(x2, y2)] + r[::-1], stroke, stroke, sw * 1.7)
        self.poly(l + [(x2, y2)] + r[::-1], fill)
    def splat(self, x, y, r, n=14, fill=K, spread=2.2):
        for _ in range(n):
            a = self.r.uniform(0, 360); d = r * self.r.uniform(.6, spread); s = (1.5 + 7 * self.r.random() ** 3) * (1.5 - d / r / spread)
            px, py = pol(x, y, d, a); self.oval(px, py, s * 1.5, s, fill, rot=a)
    def shard(self, x, y, s, fill=W, stroke=K, sw=4, ang=None, n=3):
        a0 = self.r.uniform(0, 360) if ang is None else ang
        self.poly([pol(x, y, s * self.r.uniform(.6, 1.25), a0 + 360 * i / n + self.r.uniform(-22, 22)) for i in range(n)], fill, stroke, sw)

    # ---- props used in many pictures
    def bone(self, x1, y1, x2, y2, w=14, fill=W, stroke=K, sw=4):
        a = math.degrees(math.atan2(y2 - y1, x2 - x1)); L = math.hypot(x2 - x1, y2 - y1); r = w * .62
        d = 'M%s %s' % (f(r), f(-w * .3)) + 'Q%s %s %s %sL%s %sQ%s %s %s %s' % tuple(f(v) for v in (L / 2, -w * .16, L - r, -w * .3, L - r, w * .3, L / 2, w * .16, r, w * .3)) + 'Z'
        with self.group('translate(%s %s) rotate(%s)' % (f(x1), f(y1), f(a))):
            for px in (0, L):
                for s in (-1, 1): self.circle(px, s * w * .42, r * .8, fill, stroke, sw)
            self.path(d, fill, stroke, sw)
            for px in (0, L):
                for s in (-1, 1): self.circle(px, s * w * .42, r * .8 - sw * .2, fill)
            self.path(d, fill)

    def skull(self, x, y, s=1, rot=0, bone=W, ink=K, shade=None, jaw=0, eyes=True, line=7, cracks=True, teeth=6):
        """Front skull, about 200 x 235 units, centred on (x, y)."""
        shade = shade or k(.42)
        head = [(0, -112), (48, -104), (84, -72), (94, -24), (84, 14), (74, 32), (72, 54), (52, 64), (-52, 64), (-72, 54), (-74, 32), (-84, 14), (-94, -24), (-84, -72), (-48, -104)]
        jawp = [(-52, 58), (52, 58), (54, 84), (40, 112), (0, 120), (-40, 112), (-54, 84)]
        with self.group('translate(%s %s) rotate(%s) scale(%s)' % (f(x), f(y), f(rot), f(s))):
            with self.group('translate(0 %s)' % f(jaw)):
                self.blob(jawp, bone, ink, line * 1.6); self.blob(jawp, bone)
                self.path('M-50 62L50 62L46 80L-46 80Z', ink)
                for i in range(teeth):
                    tx = -38 + 76 * (i + .5) / teeth; self.rect(tx - 5.4, 66 + 2 * abs(i - (teeth - 1) / 2), 10.8, 18, bone, r=3)
                self.gouge(-30, 104, 30, 104, 5, shade, .06)
            if jaw > 4: self.path('M-50 56L50 56L48 %s L-48 %sZ' % (f(66 + jaw), f(66 + jaw)), ink)
            if jaw > 4:
                with self.group('translate(0 %s)' % f(jaw)):
                    for i in range(teeth):
                        tx = -38 + 76 * (i + .5) / teeth; self.rect(tx - 5.4, 62, 10.8, 20, bone, r=3)
            self.blob(head, bone, ink, line * 1.6); self.blob(head, bone)
            with self.clip(catmull(head)):
                self.brush([(98, -80), (84, -20), (88, 30), (60, 70)], [10, 30, 26, 20], shade); self.brush([(-98, 10), (-80, 34), (-70, 66)], [4, 22, 18], shade)
            for i in range(teeth):
                tx = -42 + 84 * (i + .5) / teeth; self.rect(tx - 6, 42, 12, 25, bone, ink, 3.2, r=3)
            self.path('M-46 40Q0 32 46 40L46 45Q0 38 -46 45Z', ink)
            if eyes:
                for m in (-1, 1): self.path('M%s -26Q%s -44 %s -26Q%s 2 %s 10Q%s 16 %s -2Z' % tuple(f(v) for v in (m * 14, m * 46, m * 70, m * 72, m * 44, m * 18, m * 14)), ink)
            self.path('M0 4L15 30L6 32L0 25L-6 32L-15 30Z', ink)
            for m in (-1, 1): self.gouge(m * 70, 20, m * 50, 40, 7, ink, m * .15)
            if cracks: self.path('M-30 -106L-22 -84L-36 -70L-26 -54L-30 -58L-42 -69L-29 -84Z', ink)

    def cone(self, x, y, r, dark=K, light=W, mid=None, squash=1, rot=0):
        """A loudspeaker."""
        mid = mid or k(.55)
        with self.group('translate(%s %s) rotate(%s) scale(1 %s)' % (f(x), f(y), f(rot), f(squash))):
            self.circle(0, 0, r, light); self.circle(0, 0, r * .9, dark); self.circle(0, 0, r * .78, mid); self.circle(0, 0, r * .7, dark)
            for i in range(18): a = i * 20 + 6; self.gouge(*pol(0, 0, r * .66, a), *pol(0, 0, r * .4, a), r * .045, light)
            self.circle(0, 0, r * .3, light); self.circle(0, 0, r * .24, dark); self.oval(-r * .07, -r * .08, r * .09, r * .06, light, rot=-40)

    def amp(self, x, y, w, h, body=K, line=W, face=None, grid=(2, 2), head=True):
        """An amp stack: head with knobs on a cabinet with cones."""
        face = face or k(.75); hh = h * .24 if head else 0
        self.rect(x - 4, y - 4, w + 8, h + 8, line, r=8); self.rect(x, y, w, h, body, r=5)
        if head:
            self.rect(x + w * .05, y + hh * .5, w * .9, hh * .34, line, r=2)
            for i in range(6): self.circle(x + w * (.13 + i * .13), y + hh * .67, hh * .11, body)
            self.circle(x + w * .9, y + hh * .67, hh * .08, C); self.rect(x + w * .05, y + hh * .12, w * .9, hh * .26, face, r=2)
            self.rect(x - 1, y + hh, w + 2, max(3, h * .014), line)
        gx, gy = grid; cw, ch = w * .92 / gx, (h - hh) * .92 / gy; r = min(cw, ch) * .46
        for i in range(gx):
            for j in range(gy): self.cone(x + w * .04 + cw * (i + .5), y + hh + (h - hh) * .04 + ch * (j + .5), r, body, line)

    def heart(self, x, y, s, fill=C, stroke=K, sw=8, rot=0):
        self.path('M0 30C-14 10 -52 -2 -52 -34C-52 -62 -14 -70 0 -40C14 -70 52 -62 52 -34C52 -2 14 10 0 30Z', fill, stroke, sw, 'transform="translate(%s %s) rotate(%s) scale(%s)"' % (f(x), f(y), f(rot), f(s)))

    def bullet(self, x, y, L, w, rot=0, case=W, tip=C, ink=K, sw=5):
        """Cartridge, tip up, base at (x, y)."""
        with self.group('translate(%s %s) rotate(%s)' % (f(x), f(y), f(rot))):
            self.path('M%s %sL%s %sQ%s %s 0 %sQ%s %s %s %sL%s %sZ' % tuple(f(v) for v in (-w * .42, -L * .6, -w * .42, -L * .66, -w * .4, -L * .9, -L, w * .4, -L * .9, w * .42, -L * .66, w * .42, -L * .6)), tip, ink, sw)
            self.path('M%s %sL%s %sL%s %sL%s %sZ' % tuple(f(v) for v in (-w / 2, -L * .08, -w / 2, -L * .6, w / 2, -L * .6, w / 2, -L * .08)), case, ink, sw)
            self.rect(-w * .55, -L * .09, w * 1.1, L * .09, case, ink, sw, r=2); self.rect(w * .12, -L * .57, w * .2, L * .46, k(.5)); self.rect(-w * .34, -L * .55, w * .1, L * .42, ink)

    def pilot(self, j, s=1.0, body=K, line=W, visor=C, hair=C, keyline=9, face=1):
        """A flyer in silhouette. j holds joints: head, neck, hip, and [elbow, hand] / [knee, foot] pairs; s scales limb width."""
        def limb(a, b, d, w): self.brush([a, b, d], [w * 1.1, w, w * .78], body, caps=True, per=10)
        def outline(a, b, d, w): self.brush([a, b, d], [w * 1.1 + keyline, w + keyline, w * .78 + keyline], line, caps=True, per=10)
        n, h = j['neck'], j['hip']; A, B = j.get('arms', []), j.get('legs', [])
        for draw in (outline, limb):
            for e, q in A: draw(n, e, q, 24 * s)
            for e, q in B: draw(h, e, q, 30 * s)
            wd = [46 * s, 44 * s, 36 * s]
            self.brush([n, (lerp(n[0], h[0], .5), lerp(n[1], h[1], .5)), h], [v + (keyline if draw is outline else 0) for v in wd], line if draw is outline else body, caps=True)
        for e, q in B:
            a = math.degrees(math.atan2(q[1] - e[1], q[0] - e[0])); m = j.get('toe', 1)
            with self.group('translate(%s %s) rotate(%s) scale(%s %s)' % (f(q[0]), f(q[1]), f(a - 90), f(s * m), f(s))):
                d = 'M-15 -14L15 -14L17 4Q40 8 42 24L-17 24Z'; self.path(d, body, line, keyline * .5 / s); self.path(d, body); self.rect(-17, 19, 60, 6, line); self.rect(-14, -8, 28, 4, line)
        for e, q in A: self.circle(*q, 14 * s, body, line, keyline * .45); self.circle(*q, 13 * s, body)
        x, y = j['head']; rot = j.get('look', 0)
        with self.group('translate(%s %s) rotate(%s) scale(%s %s)' % (f(x), f(y), f(rot), f(s * face), f(s))):
            for i in range(6):
                a = -160 + i * 24; p, q = pol(0, 0, 26, a - 9), pol(0, 0, 26, a + 9); t = pol(-6, 0, 58 + 6 * math.sin(i), a - 6); self.poly([p, t, q], hair, line, keyline * .5 / s)
            self.circle(0, 0, 30, body, line, keyline * .6 / s); self.circle(0, 0, 30, body)
            self.path('M2 -14L30 -10Q34 0 28 9L0 7Q-6 -4 2 -14Z', visor, line, 3); self.gouge(-20, -12, -10, -24, 5, line, .2)

    def road(self, pts, widths, fill=K, edge=W, dash=W, ew=.06, dw=.05, dl=6, per=16, dashes=True, shade=None):
        """A sky road: ribbon with edge lines and a dashed middle, widths follow perspective."""
        s, L, R = sides(pts, widths, per); n = len(s); ws = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(widths)), widths)
        self.poly(L + R[::-1], fill)
        for A, B in ((L, R), (R, L)):
            rail = [A[i] + (B[i] - A[i]) * .05 for i in range(n)]; inner = [A[i] + (B[i] - A[i]) * (.05 + ew) for i in range(n)]; self.poly(rail + inner[::-1], edge)
        if dashes:
            q = 0; i = 0
            while i < n - 1:                                  # dash length grows with the road width, as it should in perspective
                tgt = ws[i] * .55; j2 = i; acc = 0
                while j2 < n - 1 and acc < tgt: acc += np.hypot(*(s[j2 + 1] - s[j2])); j2 += 1
                if q % 2 == 0: m = s[i:j2 + 1]; self.poly([L[t] + (R[t] - L[t]) * (.5 - dw) for t in range(i, j2 + 1)] + [L[t] + (R[t] - L[t]) * (.5 + dw) for t in range(j2, i - 1, -1)], dash)
                q += 1; i = max(j2, i + 1)

    def svg(self, scale):
        return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><defs>%s</defs>%s</svg>' % (round(self.w * scale), round(self.h * scale), self.w, self.h, ''.join(self.defs), ''.join(self.o))


# ---------------------------------------------------------------- Chromium
def shoot(svg, w, h, transparent=False):
    """Render one SVG string; returns float32 HxWx3 (or x4) in 0..1."""
    with tempfile.TemporaryDirectory(prefix='zine-') as t:
        with open(t + '/a.html', 'w') as fh: fh.write('<!doctype html><meta charset="utf-8"><style>*{margin:0;padding:0}html,body{background:%s;overflow:hidden}svg{display:block}</style>%s' % ('transparent' if transparent else '#000', svg))
        subprocess.run([CHROME, '--no-sandbox', '--disable-gpu', '--mute-audio', '--hide-scrollbars', '--force-color-profile=srgb', '--force-device-scale-factor=1', '--default-background-color=%s' % ('00000000' if transparent else '000000ff'),
                        '--user-data-dir=' + t + '/p', '--window-size=%d,%d' % (w, h), '--screenshot=' + t + '/a.png', 'file://' + t + '/a.html'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
        im = Image.open(t + '/a.png').convert('RGBA' if transparent else 'RGB'); im.load()
    a = np.asarray(im, np.float32) / 255
    assert a.shape[:2] == (h, w), a.shape
    return a


# ---------------------------------------------------------------- print shop
def seed_of(name): return int(hashlib.sha1(name.encode()).hexdigest()[:8], 16)

def noise(rng, h, w, cell, octaves=1, gain=.5):
    """Smooth noise in about -1..1; `cell` is the size of the largest lump in pixels."""
    out = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for _ in range(octaves):
        gh, gw = max(2, int(h / cell) + 3), max(2, int(w / cell) + 3)
        im = Image.fromarray(rng.uniform(-1, 1, (gh, gw)).astype(np.float32), 'F').resize((int(gw * cell) + 1, int(gh * cell) + 1), Image.BICUBIC)
        a = np.asarray(im); oy, ox = rng.integers(0, max(1, a.shape[0] - h)), rng.integers(0, max(1, a.shape[1] - w))
        out += amp * a[oy:oy + h, ox:ox + w]; tot += amp; amp *= gain; cell = max(1.5, cell / 2)
    return out / tot * 1.5

def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def screen(h, w, pitch, deg):
    """Round-dot halftone threshold in 0..1 (area-correct enough for zine work)."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); a = math.radians(deg); u = (x * math.cos(a) + y * math.sin(a)) / pitch; v = (-x * math.sin(a) + y * math.cos(a)) / pitch
    s = (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v)) / 4 + .5
    return .04 + .92 * s

def halftone(p, scr, rng, soft=.09):
    h, w = p.shape; n = noise(rng, h, w, 3) * .035 + noise(rng, h, w, 90, 2) * .03
    edge = ndi.maximum_filter(p, 5) - ndi.minimum_filter(p, 5) > .62; scr = np.where(edge, .5 + noise(rng, h, w, 4) * .12, scr)     # line work stays crisp, only tints turn to dots
    a = smooth(-soft, soft, p + n * ((p > .02) & (p < .98)) - scr)
    return np.where(p > .965, 1, np.where(p < .03, 0, a)).astype(np.float32)

def paper(rng, h, w, base=PAPER, age=1.0):
    """Cheap copier stock: tooth, fibers, stains, darker rims."""
    t = noise(rng, h, w, 260, 3) * .028 * age + noise(rng, h, w, 7, 2) * .012 + noise(rng, h, w, 2) * .012
    fib = np.zeros((h, w), np.float32)
    for _ in range(int(h * w / 9000)):
        y, x = rng.integers(0, h), rng.integers(0, w); a = rng.uniform(0, 6.28); L = rng.integers(6, 20); s = rng.choice([-1, -1, 1]) * rng.uniform(.03, .09)
        ts = np.arange(L); ys = np.clip((y + np.sin(a + ts * .03) * ts).astype(int), 0, h - 1); xs = np.clip((x + np.cos(a + ts * .03) * ts).astype(int), 0, w - 1); fib[ys, xs] += s
    t += ndi.gaussian_filter(fib, .7)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); e = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)); t -= .07 * age * np.exp(-e / 22) * (1 + .6 * noise(rng, h, w, 60, 2))
    out = base[None, None] * (1 + t[..., None]); warm = np.clip(noise(rng, h, w, 200, 2), 0, 1)[..., None] * age
    return out * (1 - warm * np.array([0, .015, .06], np.float32))

def warp(p, dy, dx, order=1):
    h, w = p.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if p.ndim == 2: return ndi.map_coordinates(p, [yy + dy, xx + dx], order=order, mode='nearest')
    return np.stack([ndi.map_coordinates(p[..., i], [yy + dy, xx + dx], order=order, mode='nearest') for i in range(p.shape[2])], -1)

def press(plates, sheet, inks, rng, pitch=13, reg=4.0, wear=1.0, wobble=1.0, angles=(45, 75, 15), copier=True):
    """Lay the plates on the sheet. plates HxWx3; inks = [spot1, spot2]; returns the printed picture and the black coverage."""
    h, w = plates.shape[:2]
    wx = noise(rng, h, w, 46, 2) * 2.1 * wobble + noise(rng, h, w, 9) * .6 * wobble; wy = noise(rng, h, w, 46, 2) * 2.1 * wobble + noise(rng, h, w, 9) * .6 * wobble
    p = warp(plates, wy, wx); black = ndi.gaussian_filter(p[..., 0], .8)
    out = sheet.copy()
    for i, ink in enumerate(inks):
        if ink is None: continue
        q = p[..., i + 1]
        if q.max() < .02: continue
        trap = ndi.grey_dilation(q, size=(9, 9)); q = np.where(p[..., 0] > .55, np.maximum(q, trap), q)       # the spot runs under the black, as a printer would do it
        a = rng.uniform(0, 6.28) if i else rng.uniform(.3, 1.2); q = np.roll(q, (int(round(math.sin(a) * reg)), int(round(math.cos(a) * reg))), (0, 1))
        cov = halftone(ndi.gaussian_filter(q, .8), screen(h, w, pitch * 1.05, angles[i + 1]), rng)
        roll = 1 - np.clip(noise(rng, h, w, 150, 3) * .10 + .02, 0, 1) - .10 * smooth(.62, .9, noise(rng, h, w, 4, 2)) * wear - .5 * smooth(1.05, 1.2, noise(rng, h, w, 8, 2)) * wear
        cov = np.clip(cov * roll, 0, 1)[..., None]; tone = ink[None, None] * (1 + (sheet / sheet.mean((0, 1), keepdims=True) - 1) * .6)
        out = out * (1 - cov) + tone * cov
    cov = halftone(black, screen(h, w, pitch, angles[0]), rng)
    big = ndi.gaussian_filter(black, 26); dry = noise(rng, h, w, 5, 2); lump = noise(rng, h, w, 120, 3)
    hole = smooth(1.02, 1.22, dry + .30 * lump + .22 * big) * wear                                          # copier black breaks up in the middle of large solids
    thin = np.clip(.06 + .07 * lump + .05 * noise(rng, h, w, 3), 0, .3) * wear
    if copier:
        for _ in range(rng.integers(1, 4)):                                                                  # a scratch on the drum
            x = rng.integers(0, w); hole[:, max(0, x - 1):x + 1] = np.maximum(hole[:, max(0, x - 1):x + 1], (.55 * (noise(rng, h, 4, 30, 2)[:, :1] > .1)))
    cov = np.clip(cov * (1 - hole * .85) * (1 - thin * .6), 0, 1)
    spots = smooth(1.28, 1.36, noise(rng, h, w, 4, 2)) * .8 * wear; cov = np.maximum(cov, spots)
    cov = cov[..., None]; out = out * (1 - cov) + TONER[None, None] * cov
    return np.clip(out, 0, 1), cov[..., 0]

def creases(img, rng, lines, strength=1.0):
    """Fold marks: a cracked light line with a shaded side."""
    h, w = img.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for kind, at, tilt in lines:
        d = (yy - at - (xx - w / 2) * tilt if kind == 'h' else xx - at - (yy - h / 2) * tilt) + noise(rng, h, w, 70, 2) * 2.2
        br = smooth(.05, .5, noise(rng, h, w, 9, 3) + .35); crack = np.exp(-(d / 1.3) ** 2) * br * .55 * strength
        shade = (np.exp(-np.clip(d, 0, None) / 16) * (d > 0) * .10 - np.exp(-np.clip(-d, 0, None) / 12) * (d < 0) * .05) * strength
        img = img * (1 - shade[..., None]); img = img * (1 - crack[..., None]) + (PAPER * 1.12)[None, None] * crack[..., None]
    return np.clip(img, 0, 1)

def tape_mask(h, w, cx, cy, L, wd, deg, rng):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); a = math.radians(deg); u = (xx - cx) * math.cos(a) + (yy - cy) * math.sin(a); v = -(xx - cx) * math.sin(a) + (yy - cy) * math.cos(a)
    end = L / 2 + 2.2 * np.sign(np.sin(v * 1.1)) + noise(rng, h, w, 6) * 1.2
    return smooth(1, -1, np.abs(u) - end) * smooth(1, -1, np.abs(v) - wd / 2 - noise(rng, h, w, 40) * .8), u, v

def tape(img, rng, cx, cy, L=150, wd=46, deg=-32, color=rgb(0xD9C896) * .86):
    """Masking tape: warm, slightly see-through, wrinkled across."""
    h, w = img.shape[:2]; m, u, v = tape_mask(h, w, cx, cy, L, wd, deg, rng); sh = ndi.shift(ndi.gaussian_filter(m, 4), (5, 3), order=1)
    img = img * (1 - .38 * (sh * (1 - m))[..., None]); wr = noise(rng, h, w, 14, 3); rip = np.sin(u * .5 + 3 * noise(rng, h, w, 60)) * .015
    t = color[None, None] * (1 + (wr * .05 + rip)[..., None]); lum = img.mean(-1, keepdims=True)
    t = t * (.80 + .20 * np.clip(lum / .72, 0, 1)); return img * (1 - m[..., None]) + np.clip(t, 0, 1) * m[..., None]

def staple(img, x, y, deg, L=44):
    h, w = img.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); a = math.radians(deg); u = (xx - x) * math.cos(a) + (yy - y) * math.sin(a); v = -(xx - x) * math.sin(a) + (yy - y) * math.cos(a)
    m = smooth(1, -1, np.abs(u) - L / 2) * smooth(1, -1, np.abs(v) - 3.2); s = smooth(1, -1, np.abs(u) - L / 2) * smooth(3, -2, np.abs(v - 6) - 3); img = img * (1 - .5 * (s * (1 - m))[..., None])
    col = (.62 + .34 * np.exp(-((v + 1) / 1.5) ** 2))[..., None] * np.array([.95, .96, 1], np.float32); img = img * (1 - m[..., None]) + col * m[..., None]
    for e in (-1, 1): d = np.hypot(u - e * L / 2, v); img = img * (1 - .8 * smooth(5, 2, d)[..., None])
    return img

def torn_edges(rng, h, w, margin, bottom, rough=1.0):
    """Distance inside a hand-torn sheet (positive inside), left/top/right cut with scissors, bottom ripped."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); one = lambda n, cell, o: noise(rng, 4, n, cell, o)[1]
    L = margin + one(h, 210, 2) * 4; R = w - margin + one(h, 210, 2) * 4; T = margin + one(w, 240, 2) * 4
    B = bottom + (one(w, 170, 3) * 11 + one(w, 16, 2) * 3.6) * rough
    d = np.minimum(np.minimum(xx - L[:, None], R[:, None] - xx), yy - T[None]); return d, B[None] - yy

def quantize(rgb8, colors=256):
    """Palette PNG: three-ink art fits in 256 colors and costs a third of the bytes."""
    return rgb8.quantize(colors, method=Image.MEDIANCUT, dither=Image.NONE)

def to8(a): return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))

def down(a, s=2): im = to8(a); return im.resize((im.width // s, im.height // s), Image.LANCZOS)


def poster(name, art, inks, band=None, w=512, h=768, cut=533, folded=True, stick=None):
    """The standard riff sheet: printed picture torn off at `cut`, a rolled color band and quiet paper below."""
    rng = np.random.default_rng(seed_of(name)); S = 2; H, Wd = h * S, w * S
    plates = shoot(art.svg(S), art.w * S, art.h * S); full = np.zeros((H, Wd, 3), np.float32); full[:plates.shape[0]] = plates[:H]
    pic, _ = press(full, paper(rng, H, Wd, PAPER * 1.03), inks, rng)
    base = paper(rng, H, Wd); band = inks[0] if band is None else band
    # the band: one pass of a nearly dry roller
    yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32); y0, y1 = (cut + 24) * S, (cut + 112) * S; tilt = (xx - Wd / 2) * rng.uniform(-.012, .012); one = noise(rng, 4, Wd, 40, 3)[1]; two = noise(rng, 4, Wd, 40, 3)[1]
    bm = smooth(-2, 2, yy - tilt - y0 - one * 5) * smooth(-2, 2, y1 + two * 5 - yy + tilt); ex = noise(rng, H, 4, 12, 3)[:, 1:2] * 26; bm *= smooth(-4, 4, xx - 22 * S - ex) * smooth(-4, 4, Wd - 22 * S - ex[::-1] - xx)
    dryness = noise(rng, H, Wd, 5, 2) * .5 + np.repeat(noise(rng, H, 4, 7, 2)[:, 1:2], Wd, 1) * .7; endy = np.clip((np.abs(xx - Wd / 2) / (Wd / 2) - .74) * 4.2, 0, 1); bm *= 1 - smooth(.35, .8, dryness * .75 + endy * .75) * .8
    base = base * (1 - bm[..., None]) + band[None, None] * (1 + (base / PAPER - 1) * .5) * bm[..., None]
    # paste the print
    d, db = torn_edges(rng, H, Wd, 13 * S, cut * S); fiber = 7 + 6 * np.clip(noise(rng, 4, Wd, 50, 3)[1][None] + .4, 0, 2) + noise(rng, H, Wd, 5, 2) * 2.4
    inside = np.minimum(d, db + fiber); sheet = smooth(-1, 1, inside); printed = smooth(-1, 1, np.minimum(d, db + noise(rng, H, Wd, 4, 2) * 1.6))
    sh = ndi.gaussian_filter(sheet, 6); sh = np.roll(sh, (8, 5), (0, 1)); base = base * (1 - .55 * (sh * (1 - sheet))[..., None])
    core = np.clip(PAPER[None, None] * 1.13 * (1 + noise(rng, H, Wd, 3, 2)[..., None] * .05), 0, 1); top = core * (1 - printed[..., None]) + pic * printed[..., None]
    out = base * (1 - sheet[..., None]) + top * sheet[..., None]
    if folded: out = creases(out, rng, [('h', H * rng.uniform(.49, .53), rng.uniform(-.01, .01))] + ([('v', Wd * rng.uniform(.47, .53), rng.uniform(-.006, .006))] if rng.random() < .6 else []), .8)
    stick = stick or ['corners', 'staples', 'top', 'corner1'][rng.integers(0, 4)]
    if stick in ('corners', 'corner1'): out = tape(out, rng, 30 * S, 20 * S, 170, 50, -38 + rng.uniform(-6, 6))
    if stick == 'corners': out = tape(out, rng, Wd - 30 * S, 20 * S, 170, 50, 38 + rng.uniform(-6, 6))
    if stick == 'top': out = tape(out, rng, Wd / 2 + rng.uniform(-60, 60), 12 * S, 210, 52, rng.uniform(-5, 5))
    if stick in ('staples', 'corner1'):
        for x in ([.09, .91] if stick == 'staples' else [.92]): out = staple(out, Wd * x, 17 * S, rng.uniform(-18, 18))
    return down(out, S)
