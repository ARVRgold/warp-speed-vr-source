"""NB3 pilot source images (campaign/speed/characters/nb3): cleaned part labels, decoded maps, view transforms.

N-space (metres): x = avatar right, y = up from the boot soles, z = avatar front. Built so the turnaround's eye
line sits at 1.68 m (the game's SourceEyeY). Views (all orthographic, pixel rows top-down):
  front: avatar faces the camera -> image left = avatar right (+x)
  side : avatar faces image left, we see its LEFT flank (-x side); image left = +z
  back : image left = avatar left (-x)
"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

NB3 = '/home/you/ashfall/campaign/speed/characters/nb3'
CACHE = '/home/you/ashfall/campaign/speed/characters/work/cache'
LABELS = ["bg", "helmet", "skin", "jacket", "gloves", "trousers", "boots", "jetpack", "belt"]
LEGEND = ["000000", "E6194B", "FFE119", "3CB44B", "F58231", "4363D8", "911EB4", "42D4F4", "F032E6"]
L = {n: i for i, n in enumerate(LABELS)}
W, H = 5440, 3060
THIRDS = [(0, 1813), (1813, 3626), (3626, 5440)]

# ---- calibration (measured in work/measure*.txt, see LOG.md)
Y0 = 2975.0            # boot sole row (front view)
EYE_ROW = 350.0        # visor centre row
S = 1.68 / (Y0 - EYE_ROW)   # metres per pixel
CX_FRONT = 1016.0      # x = 0 column in the front view (helmet and torso centre)
CX_BACK = 4425.0       # helmet and torso centre in the back view
CZ_SIDE = 2725.0       # z = 0 column in the side view (torso centre, chest to waist)


def load_rgb(name):
    return np.asarray(Image.open(os.path.join(NB3, name)).convert('RGB'), np.float32) / 255.


def clean_ids(force=False):
    path = os.path.join(CACHE, 'ids-clean.npy')
    if os.path.exists(path) and not force: return np.load(path)
    p = np.asarray(Image.open(os.path.join(NB3, 'parts-clean.png')).convert('RGB')).astype(np.int16)
    cols = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in LEGEND], np.int16)
    ids = np.zeros(p.shape[:2], np.uint8)
    for k, c in enumerate(cols): ids[(p == c).all(-1)] = k
    # opening per label removes JPEG edge specks; freed pixels take the nearest surviving label
    keep = np.zeros(ids.shape, bool); out = np.zeros_like(ids)
    st = ndi.generate_binary_structure(2, 1)
    for k in range(len(LABELS)):
        m = ndi.binary_opening(ids == k, st, iterations=3)
        out[m] = k; keep |= m
    idx = ndi.distance_transform_edt(~keep, return_distances=False, return_indices=True)
    out = out[idx[0], idx[1]]
    np.save(path, out)
    return out


def runs(row_mask):
    """contiguous True runs as list of (start, end_inclusive)."""
    d = np.diff(np.concatenate([[0], row_mask.astype(np.int8), [0]]))
    s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0] - 1
    return list(zip(s, e))


# ---- view projections. Returns (col, row) floats in full-image pixels.
def proj(view, P):
    P = np.asarray(P, float)
    row = Y0 - P[..., 1] / S
    if view == 'front': col = CX_FRONT - P[..., 0] / S
    elif view == 'back': col = CX_BACK + P[..., 0] / S
    elif view == 'side': col = CZ_SIDE - P[..., 2] / S
    else: raise ValueError(view)
    return col, row


def depth(view, P):
    """distance toward the camera is smaller = closer."""
    P = np.asarray(P, float)
    if view == 'front': return -P[..., 2]
    if view == 'back': return P[..., 2]
    if view == 'side': return P[..., 0]        # camera on the avatar's left (-x)
    if view == 'rside': return -P[..., 0]
    raise ValueError(view)


VIEW_DIR = {  # unit vector from the body toward the camera
    'front': np.array([0, 0, 1.]), 'back': np.array([0, 0, -1.]), 'side': np.array([-1., 0, 0]), 'rside': np.array([1., 0, 0])}


def px_to_n(view, col, row):
    """inverse projection of the in-plane coordinates: front/back -> (x, y), side -> (z, y)."""
    y = (Y0 - np.asarray(row, float)) * S
    if view == 'front': return -(np.asarray(col, float) - CX_FRONT) * S, y
    if view == 'back': return (np.asarray(col, float) - CX_BACK) * S, y
    if view == 'side': return -(np.asarray(col, float) - CZ_SIDE) * S, y
    raise ValueError(view)


def decoded_normals():
    """camera-space unit normals per pixel (guide decoder: v = rgb*2-1, n = (-vx, vy, vz))."""
    path = os.path.join(CACHE, 'normals.npy')
    if os.path.exists(path): return np.load(path, mmap_mode='r')
    v = load_rgb('03-normals.jpg') * 2 - 1
    v /= np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6)
    n = np.stack([-v[..., 0], v[..., 1], v[..., 2]], -1).astype(np.float16)
    np.save(path, n)
    return np.load(path, mmap_mode='r')
