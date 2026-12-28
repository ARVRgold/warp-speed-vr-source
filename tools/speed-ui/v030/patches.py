"""The 24 embroidered patches (and four plated TOP OF THE BILL). Each function draws on a 384 x 384 cloth and returns (Art, border thread)."""
from stitch import *

NAMES = ['terminal_velocity', 'paper_plane', 'low_pass', 'icarus', 'road_crew', 'warp_core', 'drive_by', 'mosh', 'full_stack', 'last_call', 'eleven', 'harmony', 'podium', 'winner', 'gold_record', 'clean_set', 'needle_drop', 'return_to_sender',
         'band_practice', 'mix_master', 'photo_finish', 'crowd_surf', 'stage_crasher', 'top_of_the_bill']
PLATES = dict(steel=(0x1C2026, 0xC9D2DC, 0xFFFFFF, 0x8E98A6), brass=(0x2A1B0C, 0xC78E42, 0xFFE2A8, 0x9A6428), gold=(0x3A2204, 0xFFC63A, 0xFFF3B8, 0xE8A31C), black=(0x08080B, 0x4B4A58, 0xCFC4FF, 0x17161C))
JOBS = [('patches', n) for n in NAMES] + [('patches', 'top_of_the_bill_' + p) for p in PLATES]
I, B = 'ink@s', 'bone@25'

def make(group, name):
    if name.startswith('top_of_the_bill_'):
        lo, hi, gl, bd = [rgb(q) for q in PLATES[name.rsplit('_', 1)[1]]]; a, _ = top_of_the_bill(); im = embroider(a, bd * 1.0, seed_of(name), metal=(lo, hi, gl)); return im
    a, bd = globals()[name](); return embroider(a, bd, seed_of(name), over=name == 'road_crew')

def new(): a = Art(384, 384, 9); return a
def disc(a, cloth, r=178): a.circle(192, 192, r, cloth)
def shield(a, cloth): a.path('M34 26Q192 -2 350 26Q366 150 332 246Q292 334 192 374Q92 334 52 246Q18 150 34 26Z', cloth)
def slab(a, cloth, w=356, h=300, r=40): a.rect(192 - w / 2, 192 - h / 2, w, h, cloth, r=r)
def skull(a, x, y, s, rot=0, jaw=0, col=B, line=11, eye=None, shade='grey@115'):
    a.skull(x, y, s, rot, col, I, shade=shade, jaw=jaw, line=line, cracks=s > .7, teeth=5)
    if eye:
        with a.group('translate(%s %s) rotate(%s) scale(%s)' % (f(x), f(y), f(rot), f(s))): [a.circle(m * 42, -10, 13, eye) for m in (-1, 1)]
def tongue(a, x, y, s, rot, cols):
    with a.group('translate(%s %s) rotate(%s) scale(%s)' % (f(x), f(y), f(rot), f(s))):
        for i, (c0, q) in enumerate(zip(cols, (1, .72, .44))): a.blob([(px * q, py * q) for px, py in [(0, 8), (-44, -6), (-62, -54), (-46, -104), (-54, -150), (-22, -128), (-12, -176), (14, -226), (22, -172), (48, -120), (56, -152), (66, -84), (58, -30), (34, 2)]], c0, I if i == 0 else None, 9 if i == 0 else 0)
def star(x, y, r, q=.44, rot=-90): return [pol(x, y, r if i % 2 == 0 else r * q, rot + i * 36) for i in range(10)]

def terminal_velocity():
    a = new(); a.path('M44 20L340 20Q352 96 338 176Q306 292 192 372Q78 292 46 176Q32 96 44 20Z', 'navy@t')
    for x, y0, y1 in ((78, 44, 150), (306, 44, 160), (98, 40, 90), (286, 40, 96)): a.line(x, y0, x, y1, 'cyan@s', 9)
    tongue(a, 192, 226, 1.12, 0, ('red@80', 'orange@100', 'yellow@80')); a.gouge(150, 96, 144, 40, 13, 'orange@s'); a.gouge(238, 104, 246, 46, 13, 'orange@s')
    skull(a, 192, 236, .84, 0, 6, eye='red@s'); return a, 'red'
def paper_plane():
    a = new(); disc(a, 'cyan@t'); 
    for x, y, s in ((92, 268, 1), (286, 306, .8)): a.path('M-58 18Q-64 -10 -34 -12Q-26 -40 4 -30Q30 -44 40 -14Q66 -12 58 18Z', 'white@0', None, 0, 'transform="translate(%d %d) scale(%s)"' % (x, y, s))
    a.path('M34 238Q90 170 150 216Q196 262 150 284Q104 288 118 238Q136 186 206 200', None, 'ink@s', 8, 'stroke-dasharray="20 15"')
    a.path('M66 170L334 66L228 292L186 214Z', I, I, 17); a.path('M66 170L334 66L160 196Z', 'white@158'); a.path('M334 66L186 214L228 292Z', 'white@115'); a.path('M334 66L160 196L178 264L196 214Z', 'grey@135'); a.path('M178 264L196 214L212 246Z', 'slate@60')
    for i in range(3): a.line(232 + i * 11, 196 + i * 20, 262 + i * 6, 160 + i * 26, 'red@s', 5)
    return a, 'ink'
def low_pass():
    a = new(); slab(a, 'orange@t', 364, 268, 60); a.circle(192, 210, 92, 'yellow@0'); a.path('M22 252Q192 232 362 252L362 300Q340 322 300 326L84 326Q44 322 22 300Z', 'forest@8')
    for x, h, r in ((58, 62, -10), (100, 78, -8), (146, 64, -14), (238, 70, 16), (286, 80, 8), (330, 58, 10)):
        a.line(x, 292, x - r, 292 - h, 'lime@s', 7); [a.oval(*pol(x - r, 286 - h, 13, t), 10, 7, 'white@s', rot=t) for t in range(0, 360, 60)]; a.circle(x - r, 286 - h, 8, 'yellow@s')
    a.line(192, 292, 190, 246, 'lime@s', 7)                                       # one daisy lost its head
    with a.group('translate(134 204) rotate(24)'): [a.oval(*pol(0, 0, 15, t), 12, 8, 'white@s', rot=t) for t in range(0, 360, 60)]; a.circle(0, 0, 9, 'yellow@s')
    with a.group('translate(212 152) rotate(-5)'): a.path('M-148 26L-10 -46L14 -46L152 22L138 36L16 4L-12 4L-134 40Z', I, I, 12); a.path('M-118 20L-20 -30L-8 -20L-74 14Z', 'pink@155'); a.path('M122 18L24 -30L12 -20L78 12Z', 'pink@25'); a.circle(2, -18, 22, 'cyan@20', I, 8); a.line(-6, 14, -34, 48, I, 15); a.line(12, 14, -8, 52, I, 15)
    return a, 'ink'
def icarus():
    a = new(); disc(a, 'plum@t'); a.circle(192, 132, 92, 'gold@30', I, 9); [a.poly([pol(192, 132, 104, t - 6), pol(192, 132, 104, t + 6), pol(192, 132, 150 if i % 2 else 134, t)], 'orange@s') for i, t in enumerate(range(0, 360, 20))]
    for m in (-1, 1):
        for i in range(5):
            t = -90 + m * (28 + i * 23); L = 138 - i * 13; p = pol(192 + m * 12, 218, L, t); a.brush([(192 + m * 14, 222), ((192 + m * 14 + p[0]) / 2 + m * 5, (222 + p[1]) / 2 - 8), p], [26, 30, 8], I, I, 9)
            a.brush([(192 + m * 14, 222), ((192 + m * 14 + p[0]) / 2 + m * 5, (222 + p[1]) / 2 - 8), p], [22, 25, 5], 'white@%d' % ((t + 90) % 180) if i % 2 else 'bone@%d' % ((t + 90) % 180))
    a.pilot(dict(head=(192, 270), neck=(192, 244), hip=(192, 178), arms=[((158, 272), (136, 312)), ((226, 272), (248, 312))], legs=[((166, 136), (184, 98)), ((222, 140), (238, 104))], look=180), .78, I, 'bone@s', 'cyan@s', 'red@s', keyline=8)
    for x, y, r in ((84, 292, 30), (300, 286, -40), (112, 336, 70), (268, 338, 10)): a.gouge(x, y, x + 26 * math.cos(math.radians(r)), y + 26 * math.sin(math.radians(r)), 13, 'white@s')
    return a, 'gold'
def road_crew():
    a = new(); a.path('M192 8Q202 8 210 16L368 174Q382 192 368 210L210 368Q192 382 174 368L16 210Q2 192 16 174L174 16Q182 8 192 8Z', 'yellow@t')
    for m in (-1, 1):
        with a.group('translate(192 204) rotate(%d)' % (m * 48)):
            a.line(0, -118, 0, 118, I, 27); a.line(0, -118, 0, 118, 'brown@s', 14)
            a.path('M-26 -152Q0 -170 26 -152L22 -104L-22 -104Z', 'grey@80', I, 9) if m < 0 else a.path('M-62 -112Q0 -160 62 -112L56 -98Q0 -126 -56 -98Z', 'grey@s', I, 9)
    a.path('M164 78L220 78L272 282L112 282Z', 'orange@84', I, 12); a.path('M150 132L234 132L247 180L137 180Z', 'white@0'); a.path('M126 226L258 226L269 268L115 268Z', 'white@0'); a.rect(86, 276, 212, 32, 'orange@0', I, 12, 10); skull(a, 192, 178, .42, 0, 0, line=14)
    for i in range(4): x = 172 + i * 14; a.poly([(x - 9, 80), (x + 9, 80), (x + (i - 1.5) * 7, 34)], 'pink@s', I, 6)
    return a, 'ink'
def warp_core():
    a = new(); a.path('M192 10Q202 10 212 16L342 90Q354 98 354 112L354 272Q354 286 342 294L212 368Q192 380 172 368L42 294Q30 286 30 272L30 112Q30 98 42 90L172 16Q182 10 192 10Z', 'ink@t')
    [a.gouge(*pol(192, 196, 116, t), *pol(192, 196, 154, t), 12, ('cyan@s', 'pink@s')[i % 2]) for i, t in enumerate(range(15, 375, 30))]
    a.oval(192, 200, 138, 40, None, 'cyan@s', 11, -24); a.oval(192, 200, 138, 40, None, 'pink@s', 11, 24)
    core = 'M118 104Q150 78 192 104Q234 78 266 104Q276 132 236 158Q214 192 238 236Q280 262 262 290Q228 318 192 298Q156 318 122 290Q104 262 146 236Q170 192 148 158Q108 132 118 104Z'
    a.path(core, I, I, 20); a.path(core, 'bone@88'); a.path('M118 104Q150 78 192 104Q234 78 266 104Q272 122 252 142Q192 122 132 142Q112 122 118 104Z', 'lime@20'); a.path('M262 290Q228 318 192 298Q156 318 122 290Q112 272 128 254Q192 276 256 254Q272 272 262 290Z', 'lime@160')
    for m in (-1, 1): a.oval(192 + m * 12, 198, 8, 16, 'brown@s', I, 5, m * -14)
    a.path('M192 104Q188 74 206 54', None, I, 19); a.path('M192 104Q188 74 206 54', None, 'brown@s', 9); a.path('M206 70Q232 40 264 58Q242 88 206 70Z', 'lime@150', I, 8)
    a.path('M%s %sA138 40 -24 0 0 %s %s' % (f(192 - 126), f(200 + 56), f(192 + 126), f(200 - 56)), None, 'cyan@s', 11); return a, 'lime'
def drive_by():
    a = new(); disc(a, 'violet@t')
    for y, L, w in ((112, 34, 44), (160, 16, 52), (212, 14, 54), (262, 32, 46)):
        a.brush([(230, y + (192 - y) * .2), (150, y), (90, y + 9), (L, y - 8)], [w, w, w * .7, 2], 'red@8', I, 10); 
    for y, L, w in ((114, 72, 24), (162, 50, 30), (212, 50, 30), (260, 74, 24)): a.brush([(230, y + (192 - y) * .2), (150, y), (100, y + 6), (L, y - 4)], [w, w, w * .7, 2], 'orange@8')
    a.circle(230, 192, 120, I, I, 10); a.circle(230, 192, 114, 'smoke@s'); [a.gouge(*pol(230, 192, 90, t), *pol(230, 192, 112, t + 8), 9, I) for t in range(0, 360, 18)]; a.circle(230, 192, 84, I); a.circle(230, 192, 74, 'grey@40')
    [a.poly([pol(230, 192, 26, t - 46), pol(230, 192, 76, t - 13), pol(230, 192, 76, t + 13), pol(230, 192, 26, t + 46)], 'white@%d' % (t % 180), I, 7) for t in range(18, 378, 72)]; skull(a, 230, 192, .34, -8, 0, line=16)
    for x, y in ((292, 104), (330, 210), (262, 292)): a.circle(x, y, 14, 'grey@s'); a.circle(x, y, 8, I)
    return a, 'ink'
def mosh():
    a = new(); shield(a, 'red@t')
    for m in (-1, 1):
        with a.group('translate(192 214) rotate(%d) scale(%d 1)' % (m * 44, m)): a.path('M-12 62Q-18 -60 14 -204Q24 -180 20 -150Q6 -40 12 62Z', 'white@92', I, 10); a.rect(-30, 58, 60, 16, 'gold@s', I, 8, 4); a.rect(-10, 74, 20, 84, 'smoke@90', I, 8, 5); [a.path('M-7 %dL0 %dL7 %dL0 %dZ' % (94 + i * 20, 86 + i * 20, 94 + i * 20, 102 + i * 20), 'cyan@s') for i in range(3)]
    a.raw('<g transform="translate(44 74) scale(.77)">'); a.path('M140 338L146 236L240 236L246 338Q192 366 140 338Z', 'bone@88', I, 11); a.path('M134 252L252 252L250 290L136 290Z', I); [a.poly([(142 + i * 28, 284), (164 + i * 28, 284), (153 + i * 28, 256)], 'white@s') for i in range(4)]
    a.path('M118 138Q116 112 142 112L244 112Q268 112 268 138L262 214Q258 242 230 242L154 242Q124 240 122 214Z', 'bone@90', I, 12); [a.rect(117 + i * 38, 100, 37, 78, 'bone@88', I, 10, 16) for i in range(4)]; [a.circle(136 + i * 38, 118, 9, 'grey@s', I, 5) for i in range(4)]; a.path('M118 174Q180 164 208 186Q212 214 184 218L126 214Z', 'bone@10', I, 10); a.raw('</g>')
    return a, 'ink'
def full_stack():
    a = new(); slab(a, 'sky@t', 360, 330, 56)
    for m in (-1, 1): a.path('M%d 150L%d 176L%d 206L%d 210Z' % (192 + m * 60, 192 + m * 164, 192 + m * 164, 192 + m * 60), 'red@%d' % (90 + m * 80), I, 11); a.path('M%d 164L%d 180L%d 202L%d 198Z' % (192 + m * 104, 192 + m * 126, 192 + m * 126, 192 + m * 104), 'white@90'); a.line(192 + m * 70, 318, 192 + m * 92, 338, I, 12); a.circle(192 + m * 96, 336, 13, I)
    a.rect(112, 94, 160, 60, 'smoke@0', I, 12, 8); a.rect(122, 118, 140, 24, 'gold@0'); [a.circle(136 + i * 22, 130, 7, I) for i in range(6)]; a.rect(122, 102, 140, 10, 'white@s')
    for y in (156, 238): 
        a.rect(112, y, 160, 82, 'smoke@90', I, 12, 6)
        for x in (152, 232): a.circle(x, y + 41, 33, 'white@s'); a.circle(x, y + 41, 27, I); a.circle(x, y + 41, 20, 'grey@45'); a.circle(x, y + 41, 9, 'white@s')
    for m in (-1, 1): a.brush([(192, 66), (192 + m * 48, 54), (192 + m * 104, 66)], [10, 26, 12], 'gold@s', I, 9)
    a.line(192, 92, 192, 62, I, 15); a.circle(192, 66, 15, 'red@s', I, 8); return a, 'ink'
def last_call():
    a = new(); disc(a, 'navy@t'); a.circle(258, 118, 74, 'yellow@30'); a.circle(286, 100, 62, 'navy@t'); [a.poly(star(x, y, r), 'white@s') for x, y, r in ((86, 96, 15), (132, 60, 10), (330, 214, 13), (56, 196, 10), (310, 270, 10))]
    with a.group('rotate(-15 180 210)'):
        a.path('M180 92Q128 100 116 170Q112 232 78 266L282 266Q248 232 244 170Q232 100 180 92Z', 'gold@78', I, 12); a.path('M224 120Q240 150 238 190Q242 236 262 260L236 260Q222 200 224 120Z', 'orange@84'); a.brush([(140, 146), (132, 200), (116, 244)], [4, 13, 6], 'white@s'); a.rect(64, 260, 232, 28, 'gold@0', I, 12, 13); a.circle(180, 304, 21, 'orange@30', I, 11); a.rect(164, 72, 32, 24, 'gold@s', I, 9, 8)
        a.path('M180 74Q176 40 206 28', None, I, 21); a.path('M180 74Q176 40 206 28', None, 'red@s', 11)
    for t in (150, 168, 186): a.path('M%s %sA150 150 0 0 1 %s %s' % tuple(f(v) for v in (*pol(180, 210, 148 - (t - 150), 160), *pol(180, 210, 148 - (t - 150), 190))), None, 'pink@s', 9)
    return a, 'pink'
def eleven():
    a = new(); disc(a, 'ink@t')
    for i in range(11):
        t = 140 + i * 26; hot = i == 10; p, q = pol(192, 192, 126, t), pol(192, 192, 156 if not hot else 160, t); a.line(*p, *q, 'red@s' if hot else 'bone@s', 19 if hot else 11)
    tongue(a, *pol(192, 192, 122, 40), .42, 128, ('red@50', 'orange@60', 'yellow@50')); a.circle(192, 192, 112, I, 'grey@s', 9); a.circle(192, 192, 100, 'smoke@s'); [a.gouge(*pol(192, 192, 86, t), *pol(192, 192, 104, t), 11, 'grey@s') for t in range(0, 360, 20)]; a.circle(192, 192, 82, 'red@25', I, 7)
    a.line(*pol(192, 192, 86, 40), *pol(192, 192, 108, 40), 'white@s', 15)
    for x in (-34, 28): a.path('M%d 148L%d 130L%d 130L%d 254L%d 254L%d 172L%d 178Z' % tuple(192 + x + q for q in (-28, 2, 24, 24, -4, -4, -28)) if False else 'M%d 152L%d 130L%d 130L%d 252L%d 252L%d 172L%d 178Z' % tuple(192 + x + q for q in (-26, 0, 22, 22, -6, -6, -26)), 'white@90', I, 7)
    return a, 'red'
def harmony():
    a = new(); disc(a, 'violet@t'); [a.poly([pol(192, 190, 50, t - 3), pol(192, 190, 176, t - 7), pol(192, 190, 176, t + 7), pol(192, 190, 50, t + 3)], ('pink@s', 'yellow@s', 'lime@s', 'cyan@s')[i % 4]) for i, t in enumerate(range(180, 375, 15))]
    skull(a, 116, 200, .74, 15, 16, eye='cyan@s'); skull(a, 268, 200, .74, -15, 16, eye='pink@s')
    for x, m, col in ((116, 1, 'lime@s'), (268, -1, 'yellow@s')): [a.poly([(x + (i - 2) * 23 - 14 + m * 24, 128 - 8 + abs(i - 2) * 6), (x + (i - 2) * 23 + 14 + m * 24, 128 - 8 + abs(i - 2) * 6), (x + (i - 2) * 30 + m * 30, 74 + abs(i - 2) * 9)], col, I, 7) for i in range(5)]
    a.path('M176 270L208 270L202 372L182 372Z', 'grey@90', I, 10); a.circle(192, 246, 35, 'white@45', I, 11); [a.line(166 + i * 9, 222 + i * 14, 192 + i * 10, 216 + i * 12, I, 4) for i in range(4)]; [a.line(170 + i * 13, 266 - i * 3, 180 + i * 13, 226 + i * 2, I, 4) for i in range(4)]; a.rect(168, 274, 48, 13, 'gold@s', I, 7); return a, 'ink'
def podium():
    a = new(); shield(a, 'pink@t'); a.r.seed(4)
    for i in range(22): x, y = a.r.uniform(60, 324), a.r.uniform(40, 170); a.rect(x, y, 14, 8, ('yellow@s', 'cyan@s', 'white@s', 'lime@s')[i % 4], rot=a.r.uniform(0, 180))
    for x, y, h, col in ((56, 236, 96, 'grey@80'), (238, 252, 80, 'orange@100'), (140, 188, 150, 'gold@90')): a.rect(x, y, 104 if x == 140 else 94, h, col, I, 12, 4)
    a.path('M40 326L344 326L262 356Q192 384 122 356Z', I)
    a.circle(192, 268, 37, I); a.circle(192, 268, 29, 'white@45'); a.circle(192, 268, 12, I); [a.circle(x, y, 18, I) for x, y in ((102, 286), (286, 294))]; [a.circle(x, y, 8, 'white@s') for x, y in ((102, 286), (286, 294))]
    for m in (-1, 1):                                                                 # only the boots made it onto the step
        with a.group('translate(%d 188) scale(%d 1)' % (192 + m * 7, m)): a.path('M4 -118L46 -118L44 -46Q82 -40 84 -10L4 -10Z', 'smoke@84', I, 10); a.rect(0, -13, 90, 14, 'yellow@s', I, 7, 3); [a.line(16, -102 + i * 15, 42, -98 + i * 15, 'white@s', 6) for i in range(4)]; a.path('M0 -132L50 -132L50 -112L0 -112Z', 'red@0', I, 8)
    return a, 'ink'
def winner():
    a = new(); disc(a, 'forest@t')
    for m in (-1, 1): 
        for i in range(7): t = 90 + m * (24 + i * 19); x, y = pol(192, 200, 142, t); a.oval(x, y, 23, 11, 'lime@s', I, 5, t + 90 + m * 28)
    for m in (-1, 1): a.path('M%d 134Q%d 126 %d 184Q%d 224 %d 226' % (192 + m * 74, 192 + m * 124, 192 + m * 112, 192 + m * 96, 192 + m * 56), None, I, 31); a.path('M%d 134Q%d 126 %d 184Q%d 224 %d 226' % (192 + m * 74, 192 + m * 124, 192 + m * 112, 192 + m * 96, 192 + m * 56), None, 'gold@s', 14)
    for i in range(7): x = 126 + i * 22; a.poly([(x - 15, 116), (x + 15, 116), (x + (i - 3) * 7, 40 + abs(i - 3) * 10)], ('pink@s', 'red@s')[i % 2], I, 7)
    a.path('M108 112L276 112Q278 216 226 252L214 282L170 282L158 252Q106 216 108 112Z', 'gold@86', I, 12); a.path('M250 124L264 124Q262 208 222 240Q246 190 250 124Z', 'orange@86'); a.path('M150 282L234 282L252 322L132 322Z', 'smoke@0', I, 11); a.rect(162, 294, 60, 14, 'gold@s'); a.rect(98, 102, 188, 21, 'gold@0', I, 10, 9)
    for m in (-1, 1): a.path('M%d 154Q%d 140 %d 156Q%d 186 %d 188Q%d 184 %d 154Z' % (192 + m * 12, 192 + m * 34, 192 + m * 56, 192 + m * 52, 192 + m * 34, 192 + m * 14, 192 + m * 12), I)
    a.path('M192 184L202 204L182 204Z', I); [a.rect(156 + i * 15, 212, 12, 21, I, r=3) for i in range(5)]; return a, 'gold'
def gold_record():
    a = new(); disc(a, 'gold@t'); a.circle(192, 192, 164, 'orange@s'); 
    for i, r in enumerate(range(160, 74, -11)): a.circle(192, 192, r, 'gold@s' if i % 2 == 0 else 'orange@s')
    [a.poly([pol(192, 192, 72, t - 9), pol(192, 192, 158, t - 7), pol(192, 192, 158, t + 7), pol(192, 192, 72, t + 9)], 'white@%d' % ((t + 90) % 180)) for t in (-52, 128)]
    a.circle(192, 192, 76, I, I, 6); a.poly(star(192, 190, 66), 'gold@60', I, 5); a.circle(192, 192, 11, I); return a, 'ink'
def clean_set():
    a = new(); disc(a, 'cyan@t'); [a.circle(x, y, r, 'white@s', 'sky@s', 6) for x, y, r in ((70, 270, 30), (112, 308, 38), (172, 322, 40), (236, 322, 40), (294, 296, 36), (326, 256, 24), (62, 128, 14), (324, 120, 18), (300, 78, 10), (84, 86, 9))]; [a.oval(x - r * .3, y - r * .35, r * .25, r * .16, 'cyan@s', rot=-35) for x, y, r in ((70, 270, 30), (112, 308, 38), (172, 322, 40), (236, 322, 40), (294, 296, 36), (324, 120, 18))]
    for i in range(5): t = -128 + i * 24; x, y = pol(152, 136, 58, t); a.poly([pol(152, 136, 46, t - 13), pol(152, 136, 46, t + 13), pol(152, 136, 112 - abs(i - 2) * 7, t + 4)], 'pink@s', I, 8)
    a.path('M94 214Q74 296 160 304L250 304Q324 292 322 212Q296 232 268 214Q236 190 206 200Q194 190 176 196Q130 190 94 214Z', 'yellow@12', I, 12); a.path('M190 224Q246 214 270 250Q240 286 196 268Q176 246 190 224Z', 'orange@20', I, 8)
    a.circle(152, 138, 62, 'yellow@60', I, 12); a.path('M92 138L40 146Q34 164 60 170L104 168Z', 'orange@s', I, 9); a.path('M46 157L98 153', None, I, 6); a.circle(136, 124, 20, 'white@s', I, 8); a.circle(130, 125, 8, I); a.line(108, 100, 160, 104, I, 11); a.circle(200, 158, 7, 'grey@s', I, 4)
    return a, 'white'
def needle_drop():
    a = new(); disc(a, 'ink@t')
    for i, r in enumerate(range(230, 60, -21)): a.circle(120, 330, r, None, ('lime@s', 'slate@s', 'slate@s')[i % 3] if i != 3 else 'yellow@s', 9)
    a.circle(120, 330, 52, 'red@30', I, 7)
    with a.group('translate(214 214) rotate(-42)'):
        a.rect(-34, -170, 68, 118, 'bone@90', I, 12, 8); a.rect(-34, -146, 68, 16, 'red@0'); a.path('M-26 -54L26 -54L18 -20L-18 -20Z', 'grey@0', I, 10); a.path('M-13 -20L13 -20L0 26Z', 'white@90', I, 8); a.rect(18, -112, 12, 52, 'grey@s'); [a.circle(x, -92, 8, I) for x in (-12, 10)]
    a.burst(212, 218, 15, 48, 9, 'yellow@s', I, 7, .2); a.burst(212, 218, 8, 24, 8, 'white@s', None, 0, .2); return a, 'lime'
def return_to_sender():
    a = new(); slab(a, 'bone@t', 364, 264, 26)
    for i in range(13):                                                                 # airmail edge
        x = 34 + i * 27; col = ('red@s', 'bone@t', 'cyan@s')[i % 3]
        if i % 3 != 1: a.poly([(x, 74), (x + 20, 74), (x + 10, 94), (x - 10, 94)], col); a.poly([(x, 290), (x + 20, 290), (x + 10, 310), (x - 10, 310)], col)
    a.path('M34 106L350 106L350 280L34 280Z', 'white@0', I, 11); a.path('M34 280L148 190M350 280L236 190', None, I, 9); a.path('M34 106L350 106L192 226Z', 'bone@35', I, 11)
    a.path('M124 268Q56 250 66 190Q80 132 172 138L258 138', None, I, 39); a.path('M124 268Q56 250 66 190Q80 132 172 138L258 138', None, 'red@s', 22); a.path('M250 92L336 138L250 184Z', 'red@s', I, 11)
    a.blob([pol(212, 226, 50 + 5 * (-1) ** i, i * 30) for i in range(12)], 'wine@40', I, 9); skull(a, 212, 225, .34, 0, 0, 'red@25', line=14, shade='wine@s'); return a, 'cyan'
def band_practice():
    a = new(); disc(a, 'orange@t')
    for m in (-1, 1):
        with a.group('translate(192 150) rotate(%d)' % (m * 52)): a.path('M-10 150L-7 -120L7 -120L10 150Z', 'brown@90', I, 11); a.oval(0, -132, 13, 21, 'brown@90', I, 10); a.path('M-4 140L-3 -110', None, 'gold@s', 4)
    a.path('M66 196L66 282Q192 348 318 282L318 196Z', 'red@0', I, 13); [a.path('M%d %dL%d %dL%d %dZ' % (x, 222 + d, x + 26, 304 + d2, x + 52, 222 + d), None, 'white@s', 7) for x, d, d2 in ((76, 6, -10), (128, 16, 4), (180, 18, 6), (232, 14, 0), (274, 8, -8)) if x < 262]
    a.path('M60 274Q192 340 324 274L324 300Q192 368 60 300Z', 'grey@0', I, 11); a.oval(192, 192, 134, 47, 'grey@0', I, 12); a.oval(192, 189, 117, 37, 'white@14', I, 7); a.burst(192, 188, 17, 44, 9, 'yellow@s', I, 6, .2)
    for x in (64, 192, 320): a.rect(x - 9, 206 + (28 if x == 192 else 0), 18, 76, 'grey@s', I, 7, 5)
    return a, 'ink'
def mix_master():
    a = new(); slab(a, 'plum@t', 360, 324, 44)
    a.path('M92 166L70 62L132 108L192 40L252 108L314 62L292 166Z', 'gold@84', I, 12); a.rect(90, 142, 204, 24, 'gold@0', I, 9, 4); [a.circle(x, y, 14, c0, I, 7) for x, y, c0 in ((70, 62, 'red@s'), (192, 42, 'cyan@s'), (314, 62, 'red@s'))]; [a.circle(126 + i * 44, 154, 8, ('pink@s', 'lime@s')[i % 2]) for i in range(4)]
    a.rect(52, 166, 280, 172, 'smoke@0', I, 13, 14); a.rect(74, 182, 236, 94, 'pink@0', I, 7, 5); a.rect(74, 182, 236, 24, 'white@0'); a.rect(108, 212, 168, 54, I, 'white@s', 7, 27)
    for x in (142, 242): a.circle(x, 239, 20, 'white@s'); a.circle(x, 239, 10, I); [a.line(*pol(x, 239, 11, t), *pol(x, 239, 19, t), I, 5) for t in range(0, 360, 60)]
    a.rect(174, 226, 36, 26, 'yellow@s'); a.path('M112 336L130 294L254 294L272 336Z', 'grey@0', I, 9); [a.circle(x, 317, 7, I) for x in (156, 192, 228)]; return a, 'yellow'
def photo_finish():
    a = new(); disc(a, 'yellow@t')
    for i in range(14):
        for j in range(2): a.rect(24 + i * 24, 280 + j * 24, 24, 24, 'white@0' if (i + j) % 2 else I) if (24 + i * 24 - 180) ** 2 + (292 + j * 24 - 192) ** 2 < 172 ** 2 else None
    a.rect(66, 140, 252, 150, 'smoke@0', I, 13, 17); a.path('M138 142L154 104L230 104L246 142Z', 'smoke@90', I, 12); a.rect(66, 168, 252, 26, 'red@0'); a.rect(78, 118, 40, 24, 'red@s', I, 9, 5)
    a.circle(192, 218, 69, 'grey@s', I, 11); a.circle(192, 218, 50, I); a.circle(192, 218, 41, 'cyan@40'); a.circle(192, 218, 22, I); a.oval(176, 200, 14, 9, 'white@s', rot=-40); a.burst(276, 114, 30, 78, 12, 'white@s', I, 8, .18); a.burst(276, 114, 14, 36, 10, 'yellow@s', None, 0, .18); a.circle(294, 216, 9, 'red@s'); return a, 'ink'
def crowd_surf():
    a = new(); disc(a, 'pink@t'); a.circle(192, 122, 80, 'yellow@15')
    with a.group('translate(0 -8) rotate(-9 192 170)'):
        a.path('M36 184Q110 212 192 212T352 176Q340 226 192 238Q60 238 36 184Z', 'cyan@4', I, 11); a.path('M66 206Q192 232 328 198', None, 'white@s', 8)
        a.pilot(dict(head=(120, 94), neck=(142, 116), hip=(206, 158), arms=[((106, 142), (70, 118)), ((178, 92), (206, 56))], legs=[((252, 122), (262, 176)), ((262, 168), (316, 150))], look=-24), .84, I, 'bone@s', 'lime@s', 'lime@s', keyline=10)
    for x, y, s, r, col in ((62, 318, .80, -12, 'bone@90'), (128, 300, .84, -4, 'orange@90'), (194, 308, .86, 2, 'bone@90'), (258, 298, .84, 8, 'violet@90'), (320, 314, .80, 14, 'bone@90')):
        with a.group('translate(%d %d) rotate(%d) scale(%s)' % (x, y, r, s)):
            pp = [([(-22, 12), (-36, -20), (-38, -52)], [22, 19, 15]), ([(-8, 0), (-12, -40), (-10, -74)], [21, 19, 15]), ([(9, 0), (13, -40), (16, -72)], [21, 19, 15]), ([(24, 12), (36, -16), (42, -46)], [20, 18, 14])]
            a.brush([(0, 160), (0, 80), (0, 14)], [62, 50, 58], col, I, 16, caps=True); [a.brush(p, w, col, I, 15, caps=True) for p, w in pp]; a.brush([(0, 160), (0, 80), (0, 14)], [56, 46, 54], col, caps=True); a.rect(-28, 60, 56, 15, I)
    return a, 'ink'
def stage_crasher():
    a = new(); shield(a, 'ink@t'); a.poly([(192, 36), (84, 40), (52, 236), (110, 312)], 'violet@70'); a.poly([(196, 36), (300, 40), (334, 230), (276, 308)], 'violet@110')
    a.path('M192 20L186 96', None, I, 22); [a.oval(190 - i * 2, 34 + i * 20, 8, 13, None, 'grey@s', 7) for i in range(4)]
    for t, L in ((200, 150), (232, 130), (-20, 150), (-52, 134), (20, 140), (160, 140)): a.poly([pol(184, 186, 84, t - 7), pol(184, 186, 84, t + 7), pol(184, 186, L, t)], 'yellow@s', I, 7)
    a.circle(184, 186, 91, I)
    for i in range(-3, 4):                                                                 # mirror tiles
        for q in range(-4, 5):
            lat, lat2 = math.radians(i * 24 - 11), math.radians(i * 24 + 11); lo, lo2 = math.radians(q * 22 - 9.5), math.radians(q * 22 + 9.5); P = lambda u, v: (184 + 84 * math.cos(u) * math.sin(v), 186 + 84 * math.sin(u)); m = (i * 3 + q * 5) % 7
            a.poly([P(lat, lo), P(lat, lo2), P(lat2, lo2), P(lat2, lo)], ('white@20', 'pink@100', 'cyan@60', 'grey@140', 'white@100', 'violet@30', 'grey@70')[m])
    a.path('M62 282L150 270L166 298L190 262L214 300L232 268L322 282L300 316Q250 350 192 364Q134 350 86 316Z', 'red@4', I, 12); [a.line(78 + i * 46, 296 - abs(i - 2.5) * 2, 90 + i * 42, 322, I, 7) for i in range(6)]
    for x, y, s, t in ((84, 250, 17, 0), (306, 246, 18, 40), (240, 292 - 42, 13, 20)): a.poly([pol(x, y, s, t + q) for q in (0, 130, 230)], 'gold@s', I, 6)
    return a, 'violet'
def top_of_the_bill():
    a = new(); a.path('M192 8Q206 30 238 38Q300 34 350 26Q372 120 356 206Q332 312 192 376Q52 312 28 206Q12 120 34 26Q84 34 146 38Q178 30 192 8Z', 'smoke@t')
    [a.poly([pol(192, 210, 60, t - 2), pol(192, 210, 190, t - 5), pol(192, 210, 190, t + 5), pol(192, 210, 60, t + 2)], 'violet@s') if abs((t % 360) - 90) > 60 else None for t in range(0, 360, 20)]
    for m in (-1, 1):                                                                       # wings of flying V guitars
        for i in range(4): t = -90 + m * (52 + i * 19); a.brush([(192 + m * 30, 226), pol(192, 226, 90, t), pol(192, 226, 158 - i * 12, t + m * 4)], [34, 32, 8], ('gold@%d', 'yellow@%d')[i % 2] % (t % 180), I, 9)
    a.poly(star(192, 206, 142, .50), 'pink@35', I, 13); a.poly(star(192, 206, 116, .50), None, 'white@s', 6)
    skull(a, 192, 214, .74, 0, 4, 'bone@25', 12, 'pink@s'); a.path('M126 158L112 84L154 116L192 66L230 116L272 84L258 158Q192 134 126 158Z', 'gold@86', I, 11); [a.circle(x, y, 10, 'white@s', I, 6) for x, y in ((112, 82), (192, 64), (272, 82))]; [a.circle(150 + i * 28, 138 - 4 * (1 - abs(i - 1.5)), 7, 'red@s') for i in range(4)]
    a.path('M76 296L308 296L330 326L296 330L192 330L88 330L54 326Z', 'gold@0', I, 11); [a.poly(star(x, 313, 11), I) for x in (108, 150, 192, 234, 276)]
    return a, 'gold'
