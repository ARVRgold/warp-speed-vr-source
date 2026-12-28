"""Regression test for render_thumbnails.shade(): UVs must interpolate across a flat textured quad.

rasterize() returns per pixel the weights of the triangle's first two vertices (a, b). shade() must give those weights to
vertices 0 and 1 and the remainder to vertex 2. If they are permuted, UVs scramble inside every large triangle.
Renders a 2-triangle quad whose texture is a checker with a horizontal ramp, checks that the shaded u grows linearly
with screen x, and writes a PNG (argument 1 = output path, optional).
    python test_shade_barycentric.py [out.png]      exit 0 = pass, 1 = fail
"""
import sys
from types import SimpleNamespace
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import render_thumbnails as RT  # noqa: E402

W = H = 128
pos = np.array([[8, 8, 1], [120, 8, 1], [120, 120, 1], [8, 120, 1]], np.float32)       # pixel x, pixel y, depth
uv = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], np.float32)
tris = np.array([[0, 1, 2], [0, 2, 3]], np.int32)
n = np.tile([[0, 0, 1]], (4, 1)).astype(np.float32)
scene = RT.Scene(pos=pos, nrm=n, uv=uv, tan=np.tile([[1, 0, 0]], (4, 1)).astype(np.float32),
                 bit=np.tile([[0, 1, 0]], (4, 1)).astype(np.float32), metal=np.zeros(4, np.float32), tris=tris,
                 tri_mat=np.zeros(2, np.int32), flat_n=np.tile([[0, 0, 1]], (2, 1)).astype(np.float32), materials=[None])
seen = {}


def fake_inputs(mat, uvs, vm):                     # albedo encodes the interpolated UV: R = u, G = checker, B = v
    seen['uv'] = uvs.copy()
    chk = ((np.floor(uvs[:, 0] * 8) + np.floor(uvs[:, 1] * 8)) % 2).astype(np.float32)
    a = np.stack([uvs[:, 0], .2 + .6 * chk, uvs[:, 1]], 1).astype(np.float32)
    k = len(uvs); return a, np.zeros(k, np.float32), np.zeros(k, np.float32), np.ones(k, np.float32), np.zeros((k, 3), np.float32), None


RT._mat_inputs = fake_inputs
cam = SimpleNamespace(forward=np.array([0, 0, -1], np.float32))
rig = SimpleNamespace(ground=np.ones(3, np.float32), sky=np.ones(3, np.float32), lights=[], env=lambda r, g: np.zeros((len(r), 3), np.float32))
tid, w1, w2 = RT.rasterize(pos, tris, W, H)
RT.shade(scene, tid, w1, w2, cam, rig)
ys, xs = np.nonzero(tid >= 0)
u_exp = (xs + .5 - 8) / 112.0; v_exp = (ys + .5 - 8) / 112.0
err = float(np.max(np.abs(seen['uv'][:, 0] - u_exp) + np.abs(seen['uv'][:, 1] - v_exp)))
if len(sys.argv) > 1:
    from PIL import Image
    img = np.zeros((H, W, 3), np.float32)
    chk = ((np.floor(seen['uv'][:, 0] * 8) + np.floor(seen['uv'][:, 1] * 8)) % 2)
    img[ys, xs] = np.stack([seen['uv'][:, 0], .2 + .6 * chk, seen['uv'][:, 1]], 1)
    Image.fromarray((np.clip(img, 0, 1) * 255).astype('u1')).resize((384, 384), Image.NEAREST).save(sys.argv[1])
print('max UV error %.4f over %d pixels -> %s' % (err, len(xs), 'PASS' if err < .02 else 'FAIL'))
sys.exit(0 if err < .02 else 1)
