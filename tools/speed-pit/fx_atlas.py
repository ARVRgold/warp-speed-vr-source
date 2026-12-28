#!/usr/bin/env python3
"""The 16 stamps of THE PIT's effects (PitFx.cs, enum PitBit): white body, thick black ink edge, drawn at 4x and shrunk.
The vertex color tints the white. Writes Assets/StreamingAssets/PlayableR23/Pit/Fx/atlas.png (1024 x 1024, 4 x 4 cells)."""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
CELL, S = 256, 4; N = CELL * S; HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '../../Assets/StreamingAssets/PlayableR23/Pit/Fx/atlas.png')
rnd = random.Random(7)
def blank(): return Image.new('L', (N, N), 0)
def poly(points, holes=()):
    m = blank(); d = ImageDraw.Draw(m); d.polygon([(N/2 + x*N/2, N/2 - y*N/2) for x, y in points], fill=255)
    for h in holes: d.polygon([(N/2 + x*N/2, N/2 - y*N/2) for x, y in h], fill=0)
    return m
def ink(mask, width=.055, inner=None, soft=0):
    """white shape + black hull of the given width (share of the cell)"""
    px = max(3, int(width * N / 2)) * 2 + 1; small = mask.resize((N//4, N//4), Image.LANCZOS); hull = small.filter(ImageFilter.MaxFilter(max(3, px//4 | 1))).resize((N, N), Image.LANCZOS)
    hull = hull.point(lambda v: 255 if v > 127 else 0).filter(ImageFilter.GaussianBlur(3)); body = Image.new('L', (N, N), 0); body.paste(255, (0, 0), mask)
    if inner is not None: body = ImageChops.multiply(body, inner)
    out = Image.merge('RGBA', (body, body, body, ImageChops.lighter(hull, mask))); return out.resize((CELL, CELL), Image.LANCZOS)
def star(n, r1, r2, wob=0, turn=0): return [((r1 if i % 2 == 0 else r2) * (1 + rnd.uniform(-wob, wob)) * math.sin(turn + math.pi * i / n), (r1 if i % 2 == 0 else r2) * (1 + rnd.uniform(-wob, wob)) * math.cos(turn + math.pi * i / n)) for i in range(2 * n)]
def circle(m, x, y, r, v=255): ImageDraw.Draw(m).ellipse([N/2 + (x-r)*N/2, N/2 - (y+r)*N/2, N/2 + (x+r)*N/2, N/2 - (y-r)*N/2], fill=v)
def puff():
    m = blank(); [circle(m, .48*math.sin(a), .42*math.cos(a), .32 + .05*math.sin(a*3)) for a in [i*math.tau/7 for i in range(7)]]; circle(m, 0, 0, .5); shade = Image.new('L', (N, N), 255); s = blank(); [circle(s, .46*math.sin(a)+.05, .40*math.cos(a)-.06, .27) for a in [i*math.tau/7 for i in range(7)]]; circle(s, .02, -.02, .48)
    shade.paste(205, (0, 0), ImageChops.invert(s)); return ink(m, .06, shade)
def spark(): return ink(poly([(0, .92), (.17, .17), (.92, 0), (.17, -.17), (0, -.92), (-.17, -.17), (-.92, 0), (-.17, .17)]), .05)
def ring():
    m = blank(); circle(m, 0, 0, .93); circle(m, 0, 0, .76, 0); return ink(m, .035)
def band():
    # a slice of a ring (a sweep)
    m = blank(); d = ImageDraw.Draw(m); d.pieslice([N*.03, N*.03, N*.97, N*.97], 215, 325, fill=255); circle(m, 0, 0, .62, 0); return ink(m, .04)
def disc():
    m = blank(); circle(m, 0, 0, .95); out = Image.merge('RGBA', (Image.new('L', (N, N), 255),)*3 + (m,)); return out.resize((CELL, CELL), Image.LANCZOS)
def drop():
    pts = [(0, .9)] + [(.52*math.sin(a), -.3 + .52*math.cos(a)) for a in [math.radians(t) for t in range(55, 306, 6)]]; hi = Image.new('L', (N, N), 255); return ink(poly(pts), .06, hi)
def confetti(): return ink(poly([(-.55, .34), (.42, .5), (.56, -.3), (-.44, -.5)]), .05)
def note():
    m = blank(); d = ImageDraw.Draw(m); el = Image.new('L', (N, N), 0); ImageDraw.Draw(el).ellipse([N*.14, N*.62, N*.46, N*.86], fill=255); m = ImageChops.lighter(m, el.rotate(18, center=(N*.3, N*.74))); d = ImageDraw.Draw(m); d.rectangle([N*.40, N*.14, N*.47, N*.74], fill=255); d.polygon([(N*.40, N*.10), (N*.80, N*.28), (N*.76, N*.56), (N*.66, N*.40), (N*.47, N*.34)], fill=255); return ink(m, .06)
def feather():
    pts = [(0, .92)] + [(.34*math.sin(math.pi*t)*(1 + .25*((int(t*14) % 2)*2-1)*.4), .92 - 1.5*t) for t in [i/14 for i in range(1, 14)]] + [(.04, -.62), (.05, -.92), (-.05, -.92), (-.04, -.62)] + [(-.30*math.sin(math.pi*t), .92 - 1.5*t) for t in [i/14 for i in range(13, 0, -1)]]; shade = Image.new('L', (N, N), 255); ImageDraw.Draw(shade).line([(N/2, N*.14), (N/2, N*.9)], fill=120, width=int(N*.018)); return ink(poly(pts), .05, shade)
def bolt(): return ink(poly([(.18, .94), (-.5, .02), (-.08, .06), (-.28, -.94), (.5, .14), (.06, .12), (.42, .94)]), .06)
def swirl():
    m = blank(); d = ImageDraw.Draw(m); pts = [(N/2 + (.12 + .68*t)*N/2*math.cos(t*math.tau*1.7), N/2 + (.12 + .68*t)*N/2*math.sin(t*math.tau*1.7)) for t in [i/160 for i in range(161)]]
    for i, p in enumerate(pts): r = N*(.028 + .034*i/160); d.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], fill=255)
    return ink(m, .045)
def heart():
    pts = [(.052*16*math.sin(t)**3, .052*(13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)) + .08) for t in [i*math.tau/90 for i in range(90)]]; return ink(poly(pts), .06)
def fluff():
    m = blank(); d = ImageDraw.Draw(m)
    for i in range(26): a = rnd.uniform(0, math.tau); r = rnd.uniform(.25, .72); circle(m, r*.8*math.sin(a), r*.8*math.cos(a), rnd.uniform(.12, .26))
    circle(m, 0, 0, .5); shade = Image.new('L', (N, N), 255); sd = ImageDraw.Draw(shade)
    for i in range(9): a = rnd.uniform(0, math.tau); r = rnd.uniform(.05, .5); x, y = N/2 + r*N/2*math.sin(a), N/2 + r*N/2*math.cos(a); sd.arc([x-N*.07, y-N*.07, x+N*.07, y+N*.07], rnd.randint(0, 180), rnd.randint(200, 340), fill=130, width=int(N*.014))
    return ink(m, .05, shade)
def streak():
    # soft along both ends, hard ink on the long sides: u across, v along
    w = Image.new('RGBA', (CELL, CELL)); px = w.load()
    for y in range(CELL):
        for x in range(CELL):
            u = abs((x + .5) / CELL * 2 - 1); v = abs((y + .5) / CELL * 2 - 1); body = 1 - min(1, max(0, (u - .5) / .06)); hull = 1 - min(1, max(0, (u - .86) / .06)); end = 1 - min(1, max(0, (v - .86) / .1)); c = int(255 * body); px[x, y] = (c, c, c, int(255 * hull * end))
    return w
def chevron(): return ink(poly([(-.86, -.42), (0, .44), (.86, -.42), (.86, -.02), (0, .84), (-.86, -.02)]).transform((N, N), Image.AFFINE, (1, 0, 0, 0, 1, -N*.105)), .045)
MAKE = [puff, lambda: ink(poly(star(11, .92, .56, .10)), .055), spark, ring, band, disc, drop, confetti, note, feather, bolt, swirl, heart, fluff, streak, chevron]
def main():
    sheet = Image.new('RGBA', (CELL*4, CELL*4), (0, 0, 0, 0))
    for i, f in enumerate(MAKE):
        im = f(); sheet.paste(im, ((i % 4)*CELL, (i//4)*CELL))
    # the color of clear pixels bleeds into mip levels: make it the ink's black except where the stamp is white
    os.makedirs(os.path.dirname(OUT), exist_ok=True); sheet.save(OUT, optimize=True)
    view = Image.new('RGBA', sheet.size, (120, 150, 160, 255)); view.alpha_composite(sheet); view.convert('RGB').save('/home/you/ashfall/campaign/speed/pit/shots/fx-atlas.png'); print(OUT, os.path.getsize(OUT))
if __name__ == '__main__': main()
