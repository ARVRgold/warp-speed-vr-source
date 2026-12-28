"""Offline in-hand stand-in for the Uzis (used while the Unity editor cannot run): the installed pair with a proxy glove
and forearm closed on the grip at the game's glove datum, seen from the head (first person, both guns) and from 0.4 m
and 1.5 m, plus the blue UP-flick cue drawn where R24DualView.Arrow puts it when the magazine is empty.

    $PY -m speedfine.uzis_inhand OUT_DIR

The glove is a proxy (a rounded fist and a forearm, real-hand sizes converted to model mm), not the game's avatar hand;
it shows how big the gun reads against a hand and how far the receiver runs back over the wrist. Model mm throughout;
world mm = model mm x 0.65436. The pair shares one unmirrored mesh, so the left gun is the same mesh moved left.
"""
import os, sys, types
import numpy as np
from PIL import Image
from . import common as C
from . import uzis as U
from . import uzis_datums as D
from fine import view

K = 0.65436                      # world mm per model mm
W2M = 1.0 / K
V1_DIR = '/home/you/ashfall/campaign/speed/weapons/uzis/backup/cottonmouth-v1/'
GLOVE = np.array(D.GLOVE)
PAIR_DX = -400.0 * W2M          # the left gun sits ~0.4 m (world) left of the right one
CUE_BLUE = (.12, .35, 1.0)
GLOVE_COL = (.20, .17, .15)


def _mesh(name, P_mm, T, material):
    P = np.asarray(P_mm, float) * .001; T = np.asarray(T, np.int64)
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N = np.zeros_like(P)
    for i in range(3): np.add.at(N, T[:, i], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    return types.SimpleNamespace(name=name, material=material, group=material, part=material, P=P.astype('f4'), N=N.astype('f4'), T=T)


def _blob(center, half, axes=np.eye(3), n=4.0, nu=48, nv=24):
    """Rounded box (superquadric, exponent n) with half sizes along the three axes (rows of `axes`)."""
    u = np.linspace(0, 2 * np.pi, nu, endpoint=False); v = np.linspace(-np.pi / 2, np.pi / 2, nv)
    uu, vv = np.meshgrid(u, v); d = np.stack([np.cos(vv) * np.cos(uu), np.sin(vv), np.cos(vv) * np.sin(uu)], -1).reshape(-1, 3)
    d = d / (np.sum(np.abs(d) ** n, 1) ** (1.0 / n))[:, None]
    P = np.asarray(center, float) + (d * np.asarray(half, float)) @ np.asarray(axes, float)
    T = []
    for j in range(nv - 1):
        for i in range(nu):
            a = j * nu + i; b = j * nu + (i + 1) % nu; c_ = a + nu; d_ = b + nu; T += [(a, c_, b), (b, c_, d_)]
    return P, np.array(T)


def glove_proxy():
    """A fist round the grip (palm behind the backstrap, fingers round the front strap, top under the frame) and a
    forearm running back and down from it. Real hand: ~81 mm breadth, ~54 mm across the closed fist, ~103 mm palm to
    knuckles round a 61 mm grip; wrist ~56 mm across."""
    fist = _blob((0.0, -64.0, -30.0), (39.0, 62.0, 79.0), n=3.2)
    ax = np.array([0.0, -0.40, -1.0]); ax /= np.linalg.norm(ax); side = np.array([1.0, 0, 0]); up = np.cross(ax, side)
    start = np.array([0.0, -74.0, -88.0])
    arm = _blob(start + ax * 190.0, (40.0, 44.0, 200.0), axes=np.stack([side, up, ax]), n=2.2)
    P = np.vstack([fist[0], arm[0]]); T = np.vstack([fist[1], arm[1] + len(fist[0])])
    return P, T


def _box(center, size, rot_z=0.0):
    sx, sy, sz = np.asarray(size, float) / 2
    c = np.array([[x, y, z] for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)])
    r = np.array([[np.cos(rot_z), -np.sin(rot_z), 0], [np.sin(rot_z), np.cos(rot_z), 0], [0, 0, 1]])
    P = c @ r.T + np.asarray(center, float)
    quads = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    PP, T = [], []
    for q in quads:                   # separate verts per face: flat-shaded box
        b = len(PP); PP += [P[i] for i in q]; T += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    return np.array(PP), np.array(T)


def cue_arrow():
    """R24DualView.Arrow: root (90, 70, 100) model mm; bar 9 x 90 x 6 at +45 up; two head strokes 9 x 35 x 6 at
    (+-10, +77) turned +-0.65 rad about z. World-up when the magazine is empty (the gun is level in these views)."""
    root = np.array([90.0, 70.0, 100.0]); parts = [_box(root + (0, 45, 0), (9, 90, 6))]
    for s in (-1, 1): parts.append(_box(root + (s * 10, 77, 0), (9, 35, 6), rot_z=s * .65))
    P = np.vstack([p for p, _ in parts]); T = np.vstack([t + sum(len(p) for p, _ in parts[:i]) for i, (_, t) in enumerate(parts)])
    return P, T


def _shift(charts, dx_mm):
    return [C.RawChart(ch.name + '@L', dict(P=ch.P, N=ch.N, T4=ch.T4, UV=ch.UV, M=ch.M, T=ch.T), ch.part, (dx_mm * .001, 0, 0)) for ch in charts]


def _flat(name, charts, dx_mm=0.0):
    return [types.SimpleNamespace(name=name, material=name, group=name, part=name, P=(ch.P + np.array([dx_mm * .001, 0, 0])).astype('f4'), N=ch.N, T=ch.T) for ch in charts]


def shot(guns, sh, eye, tgt, size=(1600, 1000), fov=40, cue=False, glove=True):
    """guns: list of (charts, dx_mm). PBR pass of the guns, then an occlusion mask pass (flat colours) that lays the
    glove proxy and the cue over it only where they are in front."""
    gun_charts = [c for ch, _ in guns for c in ch]
    C.prime(sh, gun_charts)
    eye_m = tuple(np.asarray(eye, float) * .001); tgt_m = tuple(np.asarray(tgt, float) * .001)
    img = view.render(gun_charts, eye_m, tgt_m, size=size, fov=fov, mode='pbr', shader=sh, background=U.PBR_BG, supersample=2)
    extra = []
    gp, gt = glove_proxy(); ap, at = cue_arrow()
    for _, dx in guns:
        if glove: extra.append(_mesh('glove', gp + (dx, 0, 0), gt, 'glove'))
        if cue: extra.append(_mesh('cue', ap + (dx, 0, 0), at, 'cue'))
    if not extra: return img
    flat_guns = [f for ch, dx in guns for f in _flat('gun', ch)]
    allc = flat_guns + extra
    kw = dict(size=size, fov=fov, mode='material', background=(0, 0, 0), supersample=2, cull=False)
    mask = np.asarray(view.render(allc, eye_m, tgt_m, colors={'gun': (0, 0, 0), 'glove': (1, 0, 0), 'cue': (0, 1, 0)}, **kw), float) / 255
    col = np.asarray(view.render(allc, eye_m, tgt_m, colors={'gun': (0, 0, 0), 'glove': GLOVE_COL, 'cue': CUE_BLUE}, **kw), float) / 255
    a_g = np.clip((mask[..., 0] - np.maximum(mask[..., 1], mask[..., 2])) * 6.0, 0, 1)
    a_c = np.clip((mask[..., 1] - np.maximum(mask[..., 0], mask[..., 2])) * 6.0, 0, 1)
    base = np.asarray(img, float) / 255
    glow = np.clip(col * 1.0 + np.array(CUE_BLUE) * .35, 0, 1)          # the cue is emissive in game
    out = base * (1 - a_g[..., None]) + col * a_g[..., None]
    out = out * (1 - a_c[..., None]) + glow * a_c[..., None]
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def views(side):
    """(label, eye, target, fov) for one hand; side +1 right, -1 left (the left gun is the same mesh: mirror the camera)."""
    c = np.array([0.0, 10.0, 120.0]); m = 400.0 * W2M; far = 1500.0 * W2M; s = side
    return [
        ('outer side, 0.4 m', c + (s * m, 60, -60), c, 58),
        ('inner side, 0.4 m', c + (-s * m, 60, -60), c, 58),
        ('shooter, 0.4 m behind the hand', GLOVE + (-s * 120, 300, -560), c + (0, 20, 120), 40),
        ('outer side, 1.5 m', c + (s * far, 150, -200), c, 12),
        ('front three-quarter, 1.5 m', c + (s * far * .6, far * .25, far * .76), c, 12),
    ]


def first_person(sh, ch, cue=False, size=(1800, 1100)):
    """Both guns from the head: right gun at x 0, left gun PAIR_DX left; eye between them, ~0.25 m up and 0.38 m back."""
    eye = np.array([PAIR_DX / 2, -57.0 + 250 * W2M, -44.0 - 380 * W2M]); tgt = np.array([PAIR_DX / 2, 0.0, 300.0])
    return shot([(ch, 0.0), (_shift(ch, PAIR_DX), PAIR_DX)], sh, eye, tgt, size=size, fov=62, cue=cue)


def run(out):
    os.makedirs(out, exist_ok=True)
    v2, s2 = C.installed_skin(D.PROFILE, 'cottonmouth'); v1, s1 = C.installed_skin(D.PROFILE, 'cottonmouth', dest=V1_DIR)

    def save(img, name, cap):
        top = Image.new('RGB', (img.size[0], img.size[1] + 30), (24, 24, 26)); top.paste(img, (0, 30)); img = top
        C.caption(img, cap); p = os.path.join(out, name); img.save(p); print(p); return img

    for side, tag in ((1, 'right'), (-1, 'left')):
        tiles = []
        for label, eye, tgt, fov in views(side):
            im = shot([(v2, 0.0)], s2, eye, tgt, size=(1200, 800), fov=fov); C.caption(im, '%s hand, %s (proxy glove)' % (tag, label)); tiles.append(im)
        sheet = view.sheet(tiles, 2); save(sheet, 'inhand-%s.png' % tag, 'UZIS COTTONMOUTH v2 in the %s hand: offline stand-in, proxy glove at the game glove datum' % tag)
    save(first_person(s2, v2), 'inhand-firstperson.png', 'UZIS COTTONMOUTH v2, both hands from the head (offline, proxy gloves, fov 62)')
    save(first_person(s2, v2, cue=True), 'cue-firstperson-empty.png', 'Both magazines empty: the blue UP-flick cue (R24DualView.Arrow) from the head')
    c = np.array([0.0, 40.0, 100.0]); im = shot([(v2, 0.0)], s2, c + (612.0, 80, -90), c, size=(1400, 900), fov=58, cue=True)
    save(im, 'cue-side-empty.png', 'Empty magazine: the UP-flick cue beside the gun (right hand outer side = left hand inner side: one unmirrored mesh)')
    rows = []
    for ch_, sh_, lab in ((v1, s1, 'BEFORE (v1)'), (v2, s2, 'AFTER (v2)')):
        a = first_person(sh_, ch_, size=(1200, 760)); C.caption(a, '%s, both hands from the head' % lab)
        label, eye, tgt, fov = views(1)[0]
        b = shot([(ch_, 0.0)], sh_, eye, tgt, size=(1200, 760), fov=fov); C.caption(b, '%s, right hand, outer side 0.4 m' % lab)
        rows += [a, b]
    save(view.sheet(rows, 2), 'inhand-before-after.png', 'In the hand, before and after (offline, same proxy glove and cameras)')


if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else '/home/you/ashfall/campaign/speed/weapons/uzis/proportions/inhand-offline')
