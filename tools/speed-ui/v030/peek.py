"""Who looks over the edge of each menu sheet (group peek) and the loud paper behind it (group backs).
peek/<sheet>.png: 512 x 704. The top 512 x 512 is the character's printed face with its cut paper rim, the row below holds one hand
(256 x 192) whose fingers hook over the edge of the sheet; the game mirrors it for the other hand. backs/<sheet>.png: 512 x 512, opaque."""
import math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ('/../../speed-models', '/../../speed-outfits'): sys.path.insert(0, os.path.abspath(HERE + p))
from zine import shoot
K, B = '#151118', '#F1E7D0'
# sheet: character, hand color, claw color, pattern behind it, its two inks
CAST = {
    'kit': ('riot_spark', '#4A3A6E', '#FFD21C', 'burst', '#FF3D8B', '#FFD21C'),
    'gliders': ('soot_sparrow', '#2F8FD0', '#FF9A1F', 'rays', '#1C4E94', '#5CC6EA'),
    'outfits': ('turbo_ghost', '#F4F1FF', '#29E0E6', 'checks', '#7B3FF2', '#29E0E6'),
    'paint': ('neon_smelter', '#FF4FB8', '#29E0E6', 'drips', '#3C2A66', '#FF4FB8'),
    'pause': ('static_owl', '#D9701F', '#F6D9A0', 'rings', '#5A2A1C', '#29C4C9'),
    'setlist': ('tephra_diver', '#FFD21C', '#E0245E', 'stripes', '#1E1826', '#FFD21C'),
    'rules': ('rivet_bruiser', '#FF8A2A', '#F1E7D0', 'checks', '#E01B34', '#FFD21C'),
    'settings': ('slag_warden', '#C23B1E', '#FFB41F', 'zigzag', '#3B5A8C', '#FFB41F'),
    'confirm': ('ember_courier', '#E8431F', '#FFE27A', 'burst', '#E8431F', '#FFD84A'),
    'death': ('kiln_duelist', '#E01B34', '#EEE4CD', 'rays', '#A30F28', '#1E1826'),
    'error': ('thunderhead', '#5B8CFF', '#FFE01F', 'zigzag', '#1F3FA8', '#FFE01F'),
    'maps': ('glasswalker', '#7B3FF2', '#FF4FB8', 'rings', '#3A1E8C', '#29E0E6'),
    'results': ('dune_signal', '#FFC52E', '#F0561D', 'rays', '#1F5FE0', '#29E0E6'),
    'circuit': ('oxblood_ace', '#9C1B30', '#FFC52E', 'stars', '#9C1B30', '#FFC52E'),
    'jacket': ('mirage_thief', '#A95BE0', '#B6F03C', 'stripes', '#4A1F78', '#B6F03C'),
    'toybox': ('circuit_jester', '#7B3FF2', '#FFD21C', 'checks', '#E0245E', '#FFD21C'),
    'comfort': ('frostline_surveyor', '#5CC6EA', '#F4F1E6', 'stars', '#1F6FA8', '#EEE4CD'),
    'mixtape': ('crimson_reaper', '#C8142F', '#FFD21C', 'rays', '#5A1546', '#FF4FB8'),
    'picks': ('tidewrecker', '#0FA398', '#B6F03C', 'rings', '#0A4A52', '#B6F03C'),
    'records': ('koi_lancer', '#FF5A1F', '#FFD21C', 'waves', '#15325C', '#FF5A1F'),
    'stats': ('nitro_fang', '#4F86B8', '#E4F1F6', 'waves', '#E8312A', '#F1E7D0'),
}
JOBS = [('peek', n) for n in CAST] + [('backs', n) for n in CAST]

def mix(a, b, t): p = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; q = [int(b[i:i + 2], 16) for i in (1, 3, 5)]; return '#%02x%02x%02x' % tuple(round(x + (y - x) * t) for x, y in zip(p, q))

def hand(skin, claw):
    """Four fingers that come over the edge toward you: the fold is at y = 34, the tips hang below."""
    out = ''; dark = mix(skin, K, .38); light = mix(skin, '#ffffff', .42)
    for i, (x, w, l) in enumerate(((42, 42, 40), (92, 46, 54), (143, 46, 50), (192, 40, 34))):
        t = 3 * (i - 1.5); a, b = x - w / 2, x + w / 2; y = 22 + l
        out += '<g transform="rotate(%s %s 30)">' % (-t, x)
        out += '<path d="M%s 44Q%s 12 %s 12Q%s 12 %s 44L%s %sQ%s %s %s %sQ%s %s %s %sZ" fill="%s" stroke="%s" stroke-width="9" stroke-linejoin="round"/>' % (a, a + 2, x, b - 2, b, b - 1, y - 12, b - 2, y + 12, x, y + 12, a + 2, y + 12, a + 1, y - 12, skin, K)
        out += '<path d="M%s 34L%s %s" stroke="%s" stroke-width="8" stroke-linecap="round" fill="none"/>' % (a + 11, a + 11, y - 22, light)
        out += '<path d="M%s %sq%s 6 %s 0M%s %sq%s 6 %s 0" stroke="%s" stroke-width="5" stroke-linecap="round" fill="none"/>' % (a + 12, 36, (w - 24) / 2, w - 24, a + 11, 48, (w - 22) / 2, w - 22, dark)
        out += '<path d="M%s %sL%s %sL%s %sQ%s %s %s %sZ" fill="%s" stroke="%s" stroke-width="7" stroke-linejoin="round"/>' % (x - w * .3, y - 6, x, y + 27, x + w * .3, y - 6, x, y - 18, x - w * .3, y - 6, claw, K)
        out += '</g>'
    return out

def rim(q, r):
    """The cut paper edge round a print: a cream border, then a thin shadow of ink."""
    a = q[..., 3]; near = ndi.distance_transform_edt(a < .5); paper = np.clip(r - near + .5, 0, 1); out = q.copy()
    cream = np.array([int(B[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
    out[..., :3] = q[..., :3] * a[..., None] + cream * (1 - a[..., None]); out[..., 3] = np.maximum(a, paper); return out

def tooth(im, seed, amount=.05):
    """Paper tooth and a light halftone of wear so the print is not flat."""
    rng = np.random.default_rng(seed); h, w = im.shape[:2]; n = ndi.gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), 1.1) * 2.2
    out = im.copy(); out[..., :3] = np.clip(out[..., :3] * (1 + amount * n[..., None]), 0, 1); return out

def peek(name):
    import faces; from mascot_palettes import FACES
    who, skin, claw = CAST[name][:3]; a, b, c = FACES[who].split(); d = getattr(faces, who)(a, b, c); S = 2
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 512 704"><g transform="translate(50 52) scale(1.03)">%s</g><g transform="translate(8 520)">%s</g></svg>' % (512 * S, 704 * S, d, hand(skin, claw))
    q = shoot(svg, 512 * S, 704 * S, True); al = np.maximum(q[..., 3:], 1e-4)
    q = rim(q, 11 * S); q = tooth(q, sum(map(ord, name)))
    q[..., :3] *= q[..., 3:]; im = np.stack([np.asarray(Image.fromarray(q[..., i], 'F').resize((512, 704), Image.BOX)) for i in range(4)], -1)
    im[..., :3] /= np.maximum(im[..., 3:], 1e-4)
    # colors run on under the clear parts, so the edge never bleeds dark
    idx = ndi.distance_transform_edt(im[..., 3] < .5, return_distances=False, return_indices=True); im[..., :3] = np.where(im[..., 3:] < .5, im[idx[0], idx[1], :3], im[..., :3])
    return Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')

def back(name):
    who, _, _, kind, a, b = CAST[name]; out = '<rect width="512" height="512" fill="%s"/>' % a; dark = mix(a, K, .45); P = lambda d, f, x='': '<path d="%s" fill="%s" %s/>' % (d, f, x)
    if kind in ('rays', 'burst'):
        n = 20 if kind == 'rays' else 14
        for i in range(n):
            t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + .5) / n; out += P('M256 256L%f %fL%f %fZ' % (256 + 520 * math.cos(t0), 256 + 520 * math.sin(t0), 256 + 520 * math.cos(t1), 256 + 520 * math.sin(t1)), b if kind == 'rays' or i % 2 else dark)
    if kind == 'rings':
        for r in range(388, 20, -23): out += '<circle cx="256" cy="256" r="%d" fill="%s"/>' % (r, (a, b, a, dark)[(r // 23) % 4])
    if kind == 'checks':
        for i in range(12):
            for j in range(12):
                if (i + j) % 2: out += P('M%d %dh43v43h-43z' % (i * 42.7, j * 42.7), b)
    if kind == 'stripes':
        for i in range(-12, 24, 2): out += P('M%d 512L%d 0L%d 0L%d 512Z' % (i * 34, i * 34 + 200, i * 34 + 234, i * 34 + 34), b)
    if kind == 'zigzag':
        for j in range(-1, 12):
            y = j * 48; top = ' '.join('L%d %d' % (x * 32, y + (26 if x % 2 else 0)) for x in range(17)); bot = ' '.join('L%d %d' % (x * 32, y + 24 + (26 if x % 2 else 0)) for x in range(16, -1, -1)); out += P('M0 %d%s%sZ' % (y, top, bot), b if j % 2 else dark)
    if kind == 'waves':
        for j in range(-1, 14):
            y = j * 40; top = 'M-20 %d' % y + ''.join('q16 -26 32 0t32 0' for _ in range(9)); out += '<path d="%s" fill="none" stroke="%s" stroke-width="15"/>' % (top, b if j % 2 else dark)
    if kind == 'stars':
        import random; rng = random.Random(7)
        for j in range(8):
            for i in range(8):
                x, y, r, q = i * 68 + (34 if j % 2 else 0) + 6, j * 68 + 20, 25, rng.random() * 72; out += P('M' + 'L'.join('%f %f' % (x + (r if m % 2 == 0 else r * .45) * math.cos(math.radians(q + m * 36)), y + (r if m % 2 == 0 else r * .45) * math.sin(math.radians(q + m * 36))) for m in range(10)) + 'Z', b if (i + j) % 3 else dark)
    if kind == 'drips':
        import random; rng = random.Random(4)
        for x in range(0, 512, 32): h = 90 + rng.random() * 330; out += P('M%d 0v%dq0 16 13 16t13 -16v-%dZ' % (x + 3, h, h), (b, '#29E0E6', '#FFC52E')[x // 32 % 3])
    q = shoot('<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 512 512">%s</svg>' % out, 1024, 1024)[..., :3]
    y, x = np.mgrid[0:1024, 0:1024].astype(np.float32); u, v = (x + y) / 13., (x - y) / 13.; d = np.hypot(u - np.round(u), v - np.round(v))
    edge = np.maximum(abs(x - 512), abs(y - 512)) / 512; r = np.clip((edge - .62) * 1.05, 0, .44); ink = np.clip((r - d) * 7 + .5, 0, 1) * (r > .02)       # the screen darkens toward the rim
    q = q * (1 - .55 * ink[..., None]); q = tooth(np.dstack([q, np.ones((1024, 1024), np.float32)]), sum(map(ord, name)), .06)[..., :3]
    return Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)).resize((512, 512), Image.LANCZOS)

def make(group, name): return peek(name) if group == 'peek' else back(name)
