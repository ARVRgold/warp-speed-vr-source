#!/usr/bin/env python3
"""Turns a tool of THE PIT into base art of the shooter (Warp Speed 0.4.0, lane W).

    /home/you/miniconda3/envs/pit/bin/python pit2gun.py axe|shirtgun|shirtroll|shirthat|records|recorddisc [--review DIR]

Reads Pit/Props/<prop>/foe.bytes + skin.png (never changes them), poses the mesh at rest and writes
    StreamingAssets/PlayableR23/HandsWeapons/<id>.json .meshbin   the R23 mesh, one part per moving piece
    .../<id>-0-ink.bytes      4 x u8 per vertex, all parts one after the other: shade, glow, ink width, 0 (R23Visuals: "inkVertex")
    .../<id>-0-baseColor.png  the painted skin
    Resources/R242Inventory/<id>.bytes   the 512 x 256 kit and wheel picture, drawn with the same light as in the game
The manifest's "ink": true makes R23Visuals use the cartoon shader (R33WeaponInk).
"""
import argparse, io, json, os, struct, sys, uuid
import numpy as np
SPEED = '/home/you/ashfall/speed'
sys.path.insert(0, SPEED + '/tools/speed-pit')
from foekit_check import FoeFile                                                       # noqa: E402
from foe_look import Look, label                                                       # noqa: E402
from PIL import Image                                                                  # noqa: E402
PROPS = SPEED + '/Assets/StreamingAssets/PlayableR23/Pit/Props/'
HW = SPEED + '/Assets/StreamingAssets/PlayableR23/HandsWeapons/'
ICONS = SPEED + '/Assets/Ashfall/Integration/Playable/HandsWeapons/Resources/R242Inventory/'
META = 'fileFormatVersion: 2\nguid: %s\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n'
TEXT = 'fileFormatVersion: 2\nguid: %s\nTextScriptImporter:\n  externalObjects: {}\n  userData:\n  assetBundleName:\n  assetBundleVariant:\n'

# prop: folder in Pit/Props; at: added to every point (meters, game axes: x right, y up, z away from the owner);
# parts: bone name -> part name in the game, every other bone is Body; loose: part name -> box, every separate piece that lies wholly inside goes there; no icon: a thing that flies or hangs, not a weapon
OWN = '/home/you/ashfall/campaign/speed/v040/weapons/'                                 # built by the scripts next to this one
GUNS = {
    'axe': dict(prop='axe', at=(0, 0, 0), parts={}, icon=dict(roll=-82, yaw=196, pitch=4, size=1.0)),
    'shirtgun': dict(prop='shirtgun', at=(0, 0, 0), parts={'pump': 'Bolt'}, loose={'Magazine': ((-.03, -.05, .16), (.03, .006, .33))}, icon=dict(roll=0, yaw=90, pitch=8, size=1.0)),
    'shirtroll': dict(prop='shirt', at=(0, 0, 0), parts={}),
    'shirthat': dict(prop=OWN + 'shirthat', at=(0, 0, 0), parts={}),
    'records': dict(prop=OWN + 'slinger', at=(0, 0, 0), parts={'fader': 'Bolt', 'stack': 'Magazine', 'platter': 'Platter'}, icon=dict(roll=0, yaw=74, pitch=20, size=1.0)),
    'recorddisc': dict(prop='record', at=(0, 0, 0), parts={}),
}


def write(path, data, meta):
    tmp = path + '.tmp'; open(tmp, 'wb').write(data); os.replace(tmp, path)
    if not os.path.exists(path + '.meta'): open(path + '.meta', 'w').write(meta % uuid.uuid5(uuid.NAMESPACE_URL, 'ashfall-speed/v040/weapons/' + os.path.basename(path)).hex)
    print('%s %d bytes' % (path, len(data)))


def posed(f):
    """The prop as it is held: idle, first picture."""
    M = f.clips['idle']['M'][0] @ f.inv; w = f.W / 255.; one = np.c_[f.P, np.ones(len(f.P))]; P = np.zeros((len(f.P), 3)); N = P.copy()
    for k in range(4):
        A = M[f.B[:, k]]; P += np.einsum('nij,nj->ni', A[:, :3], one) * w[:, k:k + 1]; N += np.einsum('nij,nj->ni', A[:, :3, :3], f.N) * w[:, k:k + 1]
    return P, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


def pieces(P, F):
    """Which separate piece of the mesh a vertex belongs to (points that lie on each other are one)."""
    _, w = np.unique(P.round(4), axis=0, return_inverse=True); w = w.ravel(); up = np.arange(w.max() + 1)

    def top(a):
        while up[a] != a: up[a] = up[up[a]]; a = up[a]
        return a
    for a, b, c in w[F]: up[top(b)] = top(a); up[top(c)] = top(a)
    return np.array([top(k) for k in range(len(up))])[w]


def main():
    a = argparse.ArgumentParser(); a.add_argument('gun', choices=GUNS); a.add_argument('--review'); a = a.parse_args(); g = GUNS[a.gun]; where = g['prop'] if g['prop'][0] == '/' else PROPS + g['prop']; f = FoeFile(where); P, N = posed(f); P = P + g['at']
    bones = list(f.bones) if not isinstance(f.bones, dict) else list(f.bones.keys()); bones = [b if isinstance(b, str) else b[0] if isinstance(b, (tuple, list)) else b['name'] for b in bones]
    part = np.array([0] * len(f.P)); names = ['Body']
    for bone, name in g['parts'].items(): names.append(name); part[f.B[np.arange(len(f.P)), f.W.argmax(1)] == bones.index(bone)] = len(names) - 1
    F = np.asarray(f.F).reshape(-1, 3); piece = pieces(P, F)
    for name, (lo, hi) in g.get('loose', {}).items():
        names.append(name)
        for k in np.unique(piece):
            q = piece == k
            if (P[q] >= lo).all() and (P[q] <= hi).all(): part[q] = len(names) - 1
        q = part == len(names) - 1; print(name, 'box middle', ((P[q].min(0) + P[q].max(0)) / 2).round(4))
    blob = bytearray(struct.pack('<iI', 0x5232334d, len(names))); ink = bytearray()
    for i in range(len(names)):
        T = F[(part[F] == i).any(1)] if i else F[(part[F] == 0).all(1)]; use, flat = np.unique(T, return_inverse=True); T = flat.reshape(-1, 3)
        g3 = np.cross(P[use][T[:, 1]] - P[use][T[:, 0]], P[use][T[:, 2]] - P[use][T[:, 0]]); print(names[i], len(use), 'vertices', len(T), 'triangles, wound along the normal: %.3f' % ((g3 * N[use][T].mean(1)).sum(1) > 0).mean())
        v = np.zeros((len(use), 8), '<f4'); v[:, :3] = P[use]; v[:, 3:6] = N[use]; v[:, 6:8] = f.UV[use]; blob += struct.pack('<iii', len(v), T.size, 0) + v.tobytes() + T.astype('<i4').tobytes(); c = np.array(f.C[use], np.uint8).copy(); c[:, 3] = 0; ink += c.tobytes()
    print('bounds', P.min(0).round(3), P.max(0).round(3)); skin = open(where + '/skin.png', 'rb').read(); n = a.gun
    surface = dict(color=[1, 1, 1, 1], metallic=0., roughness=1., doubleSided=False, alphaMode='OPAQUE', baseColor=n + '-0-baseColor.png', normal='', metallicMap='', occlusion='', ink=True)
    write(HW + n + '.json', json.dumps(dict(materials=[surface], parts=names, inkVertex=n + '-0-ink.bytes', generator='tools/speed-weapons/pitguns/pit2gun.py')).encode(), META)
    write(HW + n + '.meshbin', bytes(blob), META); write(HW + n + '-0-ink.bytes', bytes(ink), META); write(HW + n + '-0-baseColor.png', skin, META)
    if 'icon' not in g: return
    im = icon(f, P, N, g['icon']); b = io.BytesIO(); im.save(b, 'PNG', optimize=True); write(ICONS + n + '.bytes', b.getvalue(), TEXT)
    if a.review: os.makedirs(a.review, exist_ok=True); bg = Image.new('RGBA', im.size, (46, 48, 54, 255)); bg.alpha_composite(im); bg.convert('RGB').resize((1536, 768), Image.LANCZOS).save(a.review + '/icon.png')


def icon(f, P, N, o, W=512, H=256, ss=4):
    r = np.radians(o['roll']); Z = np.array([[np.cos(r), -np.sin(r), 0], [np.sin(r), np.cos(r), 0], [0, 0, 1]]); y, p = np.radians(o['yaw']), np.radians(o['pitch'])
    away = np.array([np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p)]); f3 = -away; right = np.cross([0, 1., 0], f3); right /= np.linalg.norm(right); up = np.cross(f3, right)
    turn = np.stack([right, up, f3]).T @ Z @ np.stack([right, up, f3]); Q = P @ turn.T; M = N @ turn.T; sx, sy = Q @ right, Q @ up; mid = right * (sx.max() + sx.min()) / 2 + up * (sy.max() + sy.min()) / 2 + f3 * (Q @ f3).mean()
    tall = max((sy.max() - sy.min()) / .90, (sx.max() - sx.min()) / .94 * H / W) / o['size']; shots = []
    for back in (0., 1.):
        L = Look(W * ss, H * ss, 4); L.start(mid + away * 6, mid, 40, back=(back,) * 3, light=(1.08, 1.05, 1.0), ortho=tall); L.mesh(Q, M, f.UV, f.C, f.F, L.skin(f.where + '/skin.png')); shots.append(np.asarray(L.read(), float) / 255.)
    b, w = shots; al = np.clip(1 - (w - b).mean(2), 0, 1); rgb = np.clip(b / np.maximum(al, 1e-3)[..., None], 0, 1); im = Image.fromarray((np.dstack([rgb, al]) * 255).astype(np.uint8), 'RGBA')
    pre = np.asarray(im, float) / 255.; pre[..., :3] *= pre[..., 3:]; small = np.stack([np.asarray(Image.fromarray(pre[..., k].astype(np.float32)).resize((W, H), Image.LANCZOS)) for k in range(4)], 2); al = np.clip(small[..., 3:], 0, 1)
    return Image.fromarray((np.dstack([np.clip(small[..., :3] / np.maximum(al, 1e-3), 0, 1), al]) * 255 + .5).astype(np.uint8), 'RGBA')


if __name__ == '__main__': main()
