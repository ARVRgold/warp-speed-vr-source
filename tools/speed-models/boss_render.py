#!/usr/bin/env python3
"""Cycles renders of PlayableR23 appearance kits (needs the warp_art env: bpy).

  boss_render.py sheet  --kits oxblood_ace@SHIPPED,riot --out x.png [--yaws 0,40,90,180] [--zoom head] [--pose hang]
  boss_render.py sil    --kits riot,splitlip --out x.png          black cutouts, front / three-quarter / side / back
A kit is `name` (staging folder) or `name@SHIPPED` (StreamingAssets). --look game copies the in-game surface response
(metal at most .55, roughness floors of R23AppearanceSurfaceResponse); --look full uses the maps as authored.
"""
import argparse, json, os, sys, warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
import avatar_render as AR
import boss_kit as B

SHIPPED = os.path.abspath(os.path.join(HERE, '..', '..', 'Assets', 'StreamingAssets', 'PlayableR23', 'Appearance'))
STAGE = '/home/you/ashfall/campaign/speed/v030/characters/work/kit'
FLIP = np.array([[-1., 0, 0], [0, 0, -1.], [0, 1., 0]])      # Unity (left-handed, +z front) -> Blender (Z up, front -Y)


def reset(w, h, spp=48, transparent=False, exposure=0.):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    c = sc.cycles; c.device = 'GPU'; c.samples = spp; c.use_denoising = True; c.denoiser = 'OPTIX'; c.max_bounces = 5
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.film_transparent = transparent
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = 'PNG'
    return sc


def world(col, k=1.):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    n = w.node_tree.nodes['Background']; n.inputs[0].default_value = (*col, 1); n.inputs[1].default_value = k


def image(path, data):
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; im.alpha_mode = 'CHANNEL_PACKED'; return im


def kit_material(root, m, look, emit=1.):
    mat = bpy.data.materials.new(m['baseColor']); mat.use_nodes = True; nt = mat.node_tree; N = nt.nodes; L = nt.links
    bsdf = N['Principled BSDF']
    def tex(f, data):
        t = N.new('ShaderNodeTexImage'); t.image = image(os.path.join(root, f), data); return t
    b = tex(m['baseColor'], False); L.new(b.outputs[0], bsdf.inputs['Base Color'])
    if m.get('normal'):
        t = tex(m['normal'], True); nm = N.new('ShaderNodeNormalMap'); L.new(t.outputs[0], nm.inputs['Color']); L.new(nm.outputs[0], bsdf.inputs['Normal'])
    if m.get('metallicMap'):
        t = tex(m['metallicMap'], True); sp = N.new('ShaderNodeSeparateColor'); L.new(t.outputs[0], sp.inputs[0])
        def math(op, a, b=None, c=None):
            n = N.new('ShaderNodeMath'); n.operation = op
            for i, v in enumerate((a, b, c)):
                if v is None: continue
                if hasattr(v, 'links'): L.new(v, n.inputs[i])
                else: n.inputs[i].default_value = v
            return n.outputs[0]
        rough = math('SUBTRACT', 1., t.outputs['Alpha']); metal = sp.outputs[0]
        if look == 'game':
            matte = math('MULTIPLY', math('SUBTRACT', 1., math('SMOOTH_MIN', 1., math('MULTIPLY', metal, 2.4), .1)), math('GREATER_THAN', rough, .42))
            rough = math('MAXIMUM', rough, math('ADD', .38, math('MULTIPLY', matte, .42))); metal = math('MINIMUM', metal, .55)
            bsdf.inputs['Specular IOR Level'].default_value = .25
        L.new(rough, bsdf.inputs['Roughness']); L.new(metal, bsdf.inputs['Metallic'])
    if m.get('emission'):
        t = tex(m['emission'], False); L.new(t.outputs[0], bsdf.inputs['Emission Color']); bsdf.inputs['Emission Strength'].default_value = m.get('emissionEnergy', 1) * emit
    return mat


def mesh_object(name, P, N, UV, T, mat, flip=True):
    if flip: P = P @ FLIP.T; N = N @ FLIP.T; T = T[:, ::-1]
    me = bpy.data.meshes.new(name); me.from_pydata([], [], []) if False else None
    me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype('f4').ravel())
    me.loops.add(T.size); me.loops.foreach_set('vertex_index', T.astype('i4').ravel())
    me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, T.size, 3, 'i4'))
    if UV is not None:
        uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', UV[T.ravel()].astype('f4').ravel())
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(T), bool))
    me.normals_split_custom_set(B.nrm3(N)[T.ravel()].tolist())
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    if mat is not None: me.materials.append(mat)
    return ob


def glove_mesh(path):
    import struct
    b = open(path, 'rb').read(); nv, ni, _ = struct.unpack_from('<iii', b, 8); v = np.frombuffer(b, '<f4', nv * 8, 20).reshape(nv, 8).astype(float)
    return dict(pos=v[:, :3], nrm=v[:, 3:6], uv=v[:, 6:8], idx=np.frombuffer(b, '<i4', ni, 20 + nv * 32).reshape(-1, 3).astype(int))


def glove_parts(mats, prof, fore, gi):
    """the shared glove meshes at the ends of the posed forearms, fingers along the arm, thumb to the front."""
    out = []
    for side, f, key in ((-1, 'preview-menu-left.meshbin', 'leftWrist'), (1, 'preview-menu-right.meshbin', 'rightWrist')):
        g = glove_mesh(os.path.join(SHIPPED, f)); el, wr = fore[side]
        fwd = B.nrm3(wr - el); fwd = B.nrm3(fwd + np.array([0, -.25, .1])); up = np.array([side * 1., 0, 0.]) + .55 * np.array([0, 0, 1.])
        up = B.nrm3(up - fwd * (up @ fwd)); R = np.stack([np.cross(up, fwd), up, fwd], 1)
        w = np.array(prof[key]); out.append(((g['pos'] - w) @ R.T + wr, g['nrm'] @ R.T, g['uv'], g['idx'], mats[gi], 'glove'))
    return out


def kit_parts(spec, pose='hang', look='game', mats=None, gloves=True, emit=1.):
    name, _, where = spec.partition('@'); root = SHIPPED if where == 'SHIPPED' else (where or STAGE)
    prof = json.load(open(os.path.join(root, name + '.json'))); parts = AR.read_meshbin(os.path.join(root, name + '.meshbin'))
    pts = {}
    for p in parts: pts.setdefault(p['name'], []).append(p['pos'])
    pts = {k: np.concatenate(v) for k, v in pts.items()}; xf = B.poses(pts, pose)
    if mats is None: mats = [kit_material(root, m, look, emit) for m in prof['materials']]
    out = []
    for p in parts:
        at, R, s = xf[p['name']]
        out.append((B.apply_xf(xf[p['name']], p['pos']), B.nrm3((p['nrm'] / s) @ R.T), p['uv'], p['idx'], mats[p['mi']], p['name']))
    if gloves:
        fore = {}
        for side, pre in ((-1, 'L'), (1, 'R')):
            lf, lt = AR.span(pts[pre + 'Forearm']); fore[side] = [B.apply_xf(xf[pre + 'Forearm'], q[None])[0] for q in (lf, lt)]
        out += glove_parts(mats, prof, fore, prof.get('gloveMaterialIndex', 1))
    return out


def place(parts, x=0., yaw=0., one=None):
    a = np.radians(yaw); R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    for P, N, UV, T, m, n in parts: mesh_object(n, P @ R.T + np.array([-x, 0, 0]), N @ R.T, UV, T, one or m)


def ortho(cx, cz, w):
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = w; cam.location = (cx, -8, cz); cam.rotation_euler = (np.pi / 2, 0, 0); bpy.context.scene.camera = cam


def area(loc, target, size, power, col=(1, 1, 1), size_y=None, spread=None):
    from mathutils import Vector
    l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.size = size; l.color = col
    if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    if spread: l.spread = np.radians(spread)
    o = bpy.data.objects.new('a', l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o


def sun(d, k, col=(1, 1, 1), ang=8):
    from mathutils import Vector
    l = bpy.data.lights.new('s', 'SUN'); l.energy = k; l.color = col; l.angle = np.radians(ang)
    o = bpy.data.objects.new('s', l); bpy.context.collection.objects.link(o); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()


def render(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)


def flat(col):
    m = bpy.data.materials.new('flat'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (*col, 1); nt.links.new(e.outputs[0], o.inputs[0]); return m


def sheet(kits, out, yaws=(0, 40, 90, 180), pose='hang', look='game', zoom='', sil=False, px=900, spp=40):
    cz, h, w = {'': (1.02, 2.3, 1.12), 'head': (1.62, .95, .98), 'torso': (1.2, .95, .98), 'legs': (.48, 1.02, .8)}[zoom]
    W, Hh = w * len(yaws), h * len(kits); sc = reset(int(px * w / h) * len(yaws), px * len(kits), 4 if sil else spp)
    if sil: world((.80, .78, .72), 1.); one = flat((0, 0, 0))
    else:
        world((.10, .11, .15), 1.); one = None
        sun((.45, .75, -.75), 2.6, (1, .97, .92)); sun((-.9, -.5, -.25), 1.6, (.75, .85, 1)); sun((.9, -.6, -.1), 1.2, (1, .8, .75))
    sc.render.film_transparent = False
    for r, k in enumerate(kits):
        ps = kit_parts(k, pose, look)
        if zoom:      # clip neighbours: keep only triangles inside the zoom band
            ps = [(P, N, U, T[np.all(np.abs(P[T][..., 1] - cz) < h * .5, 1)], m, n) for P, N, U, T, m, n in ps]
        for i, y in enumerate(yaws):
            place([(P + np.array([0, (len(kits) - 1 - r) * h, 0]) * 1., N, U, T, m, n) for P, N, U, T, m, n in ps if len(T)], x=(i - (len(yaws) - 1) / 2) * w, yaw=y, one=one)
    ortho(0, cz + (len(kits) - 1) * h / 2, max(W, Hh)); render(out)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('mode'); ap.add_argument('--kits', default=''); ap.add_argument('--out', default='')
    ap.add_argument('--yaws', default='0,40,90,180'); ap.add_argument('--pose', default='hang'); ap.add_argument('--look', default='game')
    ap.add_argument('--zoom', default=''); ap.add_argument('--px', type=int, default=900); ap.add_argument('--spp', type=int, default=40)
    a = ap.parse_args(); ks = a.kits.split(','); ys = [float(y) for y in a.yaws.split(',')]
    sheet(ks, a.out, ys, a.pose, a.look, a.zoom, a.mode == 'sil', a.px, a.spp)
