"""The shared mastery finish (0.3.0 spec 8.4): black and crimson lacquer over any painted gun, from the gun's own maps.

Offline twin of the R30_LACQUER branch in HandsWeapons/Resources/R26WeaponSkinFine.shader. LACQUER_GLSL below is the same
arithmetic as the HLSL there: change both together. No new textures: the gun's albedo decides where crimson shows through
the black, its normal, occlusion and smoothness maps keep every engraving and scratch, its vertex metalness keeps steel steel.

    P=/home/you/miniconda3/envs/gunskins/bin/python   (run from tools/speed-weapons, under the bake lock)
    $P -m speedfine.lacquer look OUT.png gun[,gun...]   # original beside lacquer, right side
    $P -m speedfine.lacquer all OUTDIR                  # every gun in index.json: contact sheet plus coverage numbers
    $P -m speedfine.lacquer close OUTDIR gun[,gun...]   # big three-quarter views
    $P -m speedfine.lacquer check                       # the game shader's Lacquer() against LACQUER_GLSL, on random colours
    $P -m speedfine.lacquer sheet OUT.png [--write]     # the menu photo sheet (UI/Resources/V030MasteryFinish)
"""
import json, os, re, sys, time
import numpy as np
from PIL import Image
from . import common as C
from fine import shade, view

LACQUER_GLSL = """
// Colours are display encoded (the game's project is gamma space). ref = the gun's mean colour (its smallest mip).
float LacquerKey(vec3 c){ return dot(c, vec3(0.30, 0.59, 0.11)) + 0.45 * (max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b))); }
vec3 Lacquer(vec3 c, vec3 ref, float metal, inout float smoothness){
  float mean = clamp(LacquerKey(ref), 0.17, 0.42), key = LacquerKey(c), light = dot(c, vec3(0.30, 0.59, 0.11));
  float red = smoothstep(1.20 * mean, 1.75 * mean, key), lift = smoothstep(1.1 * mean, 0.80, light);
  vec3 black = mix(vec3(0.050, 0.042, 0.046), vec3(0.205, 0.195, 0.210), metal) * (0.72 + 0.35 * min(key / mean, 1.2));
  vec3 crimson = mix(mix(vec3(0.24, 0.008, 0.030), vec3(0.62, 0.030, 0.075), lift), mix(vec3(0.42, 0.020, 0.055), vec3(0.76, 0.070, 0.125), lift), metal);
  smoothness = mix(smoothness, mix(0.90, 0.84, red), 0.70);
  return mix(black, crimson, red);
}
"""
FS = shade.FS.replace('void main(){', LACQUER_GLSL + 'void main(){', 1).replace(
    'vec3 albedo = srgbToLinear(a.rgb);',
    'float smoothIn = s.a; vec3 albedo = srgbToLinear(Lacquer(a.rgb, textureLod(albedoTex, vec2(0.5), 12.0).rgb, v_m, smoothIn));').replace(
    'float smoothness = s.a;', 'float smoothness = smoothIn;')
assert FS.count('Lacquer(') == 2 and 'smoothness = smoothIn' in FS


def lacquered(profile, skin):
    """(charts, shader) of an installed skin wearing the finish."""
    charts, sh = C.installed_skin(profile, skin)
    sh.prog = view.program('fine-lacquer', shade.VS, FS); sh.cache = {}
    return C.prime(sh, charts), sh


def rows():
    index = json.load(open(os.path.join(C.DEST, 'index.json')))
    return [(r['id'], [s['id'] for s in r['skins']]) for r in index['profiles'] if r.get('skins')]


def bounds(charts):
    P = np.concatenate([c.P for c in charts]); return P.min(0) * 1000, P.max(0) * 1000


def side(charts, sh, size):
    lo, hi = bounds(charts); mid = (lo + hi) / 2; half = max((hi[2] - lo[2]) / 2, (hi[1] - lo[1]) / 2 * size[0] / size[1]) * 1.06
    return C.Ortho('right', tuple(mid), half, size).render(charts, mode='pbr', shader=sh, background=(.29, .32, .37), supersample=2)


def quarter(charts, sh, size, yaw=35, pitch=14, zoom=1.0):
    lo, hi = bounds(charts); mid = (lo + hi) / 2; span = np.linalg.norm(hi - lo)
    y, p = np.radians(yaw), np.radians(pitch); d = np.array([np.cos(y) * np.cos(p), np.sin(p), np.sin(y) * np.cos(p)])
    return C.persp(charts, tuple(mid + d * span * 1.75 / zoom), tuple(mid), size=size, fov=30, mode='pbr', shader=sh, background=(.29, .32, .37), supersample=2)


def sheet_of(tiles, cols):
    w, h = tiles[0].size; out = Image.new('RGB', (cols * w, -(-len(tiles) // cols) * h))
    for i, t in enumerate(tiles): out.paste(t.convert('RGB'), (i % cols * w, i // cols * h))
    return out


SHADER = '/home/you/ashfall/speed/Assets/Ashfall/Integration/Playable/HandsWeapons/Resources/R26WeaponSkinFine.shader'


def check():
    """Translates the HLSL text of Lacquer() to GLSL and runs both versions on the same 512 x 512 random inputs."""
    text = open(SHADER).read(); a = text.index(' half LacquerKey('); body = text[a:text.index(' #endif\n half4 Frag(', a)]
    body = re.sub(r'#if !defined\(UNITY_COLORSPACE_GAMMA\).*?#endif', '', body, flags=re.S)          # the project is gamma space
    for x, y in ((r'\bhalf3\b', 'vec3'), (r'\bhalf\b', 'float'), (r'\blerp\b', 'mix'), (r'(\d*\.\d+)h\b', r'\1'), (r'\bLacquer', 'GameLacquer')): body = re.sub(x, y, body)
    fs = """#version 330
uniform sampler2D A; uniform sampler2D B; out vec4 f;
%s %s
void main(){ ivec2 p = ivec2(gl_FragCoord.xy); vec4 a = texelFetch(A, p, 0), b = texelFetch(B, p, 0); float metal = step(0.5, b.w), s0 = a.w, s1 = a.w;
  vec3 x = Lacquer(a.rgb, b.rgb, metal, s0), y = GameLacquer(a.rgb, b.rgb, metal, s1); f = vec4(length(x - y), abs(s0 - s1), length(x), s0); }
""" % (LACQUER_GLSL, body)
    c = view.ctx(); prog = c.program(vertex_shader='#version 330\nin vec2 p; void main(){ gl_Position = vec4(p, 0.0, 1.0); }', fragment_shader=fs); n = 512; rng = np.random.default_rng(30)
    a, b = rng.random((n, n, 4), np.float32), rng.random((n, n, 4), np.float32); b[..., :3] *= .5
    ta, tb = (c.texture((n, n), 4, t.tobytes(), dtype='f4') for t in (a, b)); ta.use(0); tb.use(1); prog['A'].value = 0; prog['B'].value = 1
    fbo = c.framebuffer([c.texture((n, n), 4, dtype='f4')]); fbo.use(); c.disable(c.DEPTH_TEST | c.CULL_FACE)
    c.vertex_array(prog, [(c.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4').tobytes()), '2f', 'p')]).render()
    r = np.frombuffer(fbo.read(components=4, dtype='f4'), 'f4').reshape(-1, 4)
    print('game shader against preview, %d random inputs: worst colour difference %.2g, worst smoothness difference %.2g (mean output %.3f, %.3f)' % (len(r), r[:, 0].max(), r[:, 1].max(), r[:, 2].mean(), r[:, 3].mean()))
    assert r[:, 0].max() < 1e-4 and r[:, 1].max() < 1e-4 and r[:, 2].mean() > .02


def lacquer_np(c, average, metal, smooth):
    """Lacquer() in numpy, for the thumbnail renderer. c (n,3), metal and smooth (n,), display encoded."""
    def key(v): return v @ np.array([.30, .59, .11]) + .45 * (v.max(-1) - v.min(-1))
    def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
    def mix(a, b, t): return a + (b - a) * t
    V = lambda *v: np.array(v)[None]; mean = np.clip(key(average), .17, .42); k = key(c); m = metal[:, None]
    red = step(1.2 * mean, 1.75 * mean, k)[:, None]; lift = step(1.1 * mean, .8, c @ np.array([.30, .59, .11]))[:, None]
    black = mix(V(.050, .042, .046), V(.205, .195, .210), m) * (.72 + .35 * np.minimum(k / mean, 1.2))[:, None]
    crimson = mix(mix(V(.24, .008, .030), V(.62, .030, .075), lift), mix(V(.42, .020, .055), V(.76, .070, .125), lift), m)
    return mix(black, crimson, red), mix(smooth, mix(.90, .84, red[:, 0]), .70)


def sheet(out, write):
    """One photo of every gun in the finish, drawn by the same renderer and at the same size as the skin cards' photos."""
    sys.path.insert(0, '/home/you/ashfall/speed/tools/speed-branding'); import render_thumbnails as RT
    plain = RT._mat_inputs; average = {}

    def inputs(mat, uv, vmetal):
        albedo, metal, smooth, ao, emi, nt = plain(mat, uv, vmetal)
        if mat.kind != 'skin' or mat.base is None: return albedo, metal, smooth, ao, emi, nt
        if id(mat.base) not in average: average[id(mat.base)] = mat.base.a[..., :3].reshape(-1, 3).mean(0) / 255.
        c, s = lacquer_np(mat.base.sample(uv)[:, :3].astype(float), average[id(mat.base)], metal, smooth)
        return RT.srgb_to_linear(c), metal, s.astype(np.float32), ao, emi, nt
    RT._mat_inputs = inputs
    guns = [g for g, _ in rows()]; lift = [int(255 * (v / 255.) ** .68 + .5) for v in range(256)] * 3   # black guns on a dark card: print them lighter than they are
    cells = [RT.render_skin_cell((g, ids[0]))[2].convert('RGB').point(lift) for g, ids in rows()]; w, h = RT.SHEET_CELL; cols = RT.SHEET_COLUMNS
    image = Image.new('RGB', (cols * w, -(-len(cells) // cols) * h), tuple(int(v * 255) for v in RT.VOID))
    for i, cell in enumerate(cells): image.paste(cell, (i % cols * w, i // cols * h))
    image.save(out); print('photo sheet', image.size, len(guns), 'guns ->', out)
    if write:
        folder = RT.SKIN_DIR.parent / 'V030MasteryFinish'
        for path, data, kind in ((folder / 'sheet.png', RT.encode_png(image), 'sheet'), (folder / 'guns.bytes', '\n'.join([str(cols)] + guns).encode(), 'text')):
            RT.write_if_changed(path, data); RT.write_meta(path, kind); print('wrote', path)


def main(argv):
    cmd = argv[0]; skins = dict(rows()); t0 = time.time()
    if cmd in ('look', 'close'):
        out = argv[1]; guns = argv[2].split(',')
        if cmd == 'look':
            tiles = []
            for g in guns:
                ch, sh = C.installed_skin(g, skins[g][0]); tiles.append(C.caption(side(ch, sh, (900, 420)), g + ' ' + skins[g][0]))
                ch, sh = lacquered(g, skins[g][0]); tiles.append(side(ch, sh, (900, 420)))
            sheet_of(tiles, 2).save(out)
        else:
            os.makedirs(out, exist_ok=True)
            for g in guns: ch, sh = lacquered(g, skins[g][0]); quarter(ch, sh, (1800, 900), zoom=2.0).save(os.path.join(out, 'lacquer-%s.png' % g))
    elif cmd == 'check': check()
    elif cmd == 'sheet': sheet(argv[1], '--write' in argv)
    elif cmd == 'all':
        out = argv[1]; os.makedirs(out, exist_ok=True); tiles = []
        for g, ids in rows():
            ch, sh = lacquered(g, ids[0]); im = side(ch, sh, (640, 320)); a = np.asarray(im.convert('RGB'), float); C.caption(im, g + ' ' + ids[0]); tiles.append(im)
            gun = np.abs(a - a[2, 2]).max(-1) > 12; red = gun & (a[..., 0] > 60) & (a[..., 0] > 2.2 * a[..., 1])
            print('%-9s %-14s crimson on %4.1f%% of the side view' % (g, ids[0], 100 * red.sum() / max(1, gun.sum())))
        sheet_of(tiles, 4).save(os.path.join(out, 'lacquer-all.png'))
    print('%s %.0fs' % (cmd, time.time() - t0))


if __name__ == '__main__': main(sys.argv[1:])
