"""Silhouette QA: render the N-space surfaces into the three NB3 views and overlay them on the turnaround."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import nb3_source as N, nb3_gl as G, nb3_geometry as GEO
import punk_kitlib as K

OUT = '/home/you/ashfall/campaign/speed/characters/work'


def surface_mesh(s):
    U, V, P = K.grid(s)
    nv1, nu1 = U.shape
    idx = np.arange(nv1 * nu1).reshape(nv1, nu1)
    a = idx[:-1, :-1].ravel(); b = idx[1:, :-1].ravel(); c = idx[:-1, 1:].ravel(); d = idx[1:, 1:].ravel()
    T = np.concatenate([np.stack([a, b, c], 1), np.stack([c, b, d], 1)])
    return P.reshape(-1, 3), T, U.ravel(), V.ravel()


def all_mesh(surfs):
    Ps, Ts, Is = [], [], []; base = 0
    for k, s in enumerate(surfs):
        P, T, _, _ = surface_mesh(s)
        Ps.append(P); Ts.append(T + base); Is.append(np.full(len(P), k, float)); base += len(P)
    return np.concatenate(Ps), np.concatenate(Ts), np.concatenate(Is)


def overlay(surfs, tag='qa'):
    P, T, I = all_mesh(surfs)
    alb = Image.open(os.path.join(N.NB3, '01-turnaround.jpg')).convert('RGB')
    ids = N.clean_ids()
    sheet = []
    rep = []
    for view in ('front', 'side', 'back'):
        d, sid, c0 = G.render(view, P, T, I)
        c1 = c0 + d.shape[1]
        ours = np.isfinite(d)
        theirs = ids[:, c0:c1] > 0
        iou = (ours & theirs).sum() / max(1, (ours | theirs).sum())
        rep.append(f'{view}: IoU {iou:.3f}  ours-only {(ours & ~theirs).mean()*100:.2f}%  theirs-only {(theirs & ~ours).mean()*100:.2f}%')
        im = np.asarray(alb.crop((c0, 0, c1, N.H))).astype(np.float32) / 255
        edge = ours ^ ndi.binary_erosion(ours, iterations=3)
        tedge = theirs ^ ndi.binary_erosion(theirs, iterations=3)
        im[tedge] = (0, 1, 1)
        im[edge] = (1, .1, .6)
        # tint surfaces by id
        col = np.stack([(np.sin(sid * 1.7) + 1) / 2, (np.sin(sid * 2.9 + 1) + 1) / 2, (np.sin(sid * 4.1 + 2) + 1) / 2], -1)
        im = np.where(ours[..., None], im * .65 + col * .35, im)
        sheet.append((np.clip(im, 0, 1) * 255).astype(np.uint8))
    full = np.concatenate(sheet, 1)
    Image.fromarray(full[::3, ::3]).save(os.path.join(OUT, f'{tag}-overlay.png'))
    Image.fromarray(full).save(os.path.join(OUT, f'{tag}-overlay-full.png'))
    print('\n'.join(rep))
    tris = sum(2 * s.nu * s.nv for s in surfs)
    print('surfaces', len(surfs), 'tris ~', tris)
    return rep


if __name__ == '__main__':
    overlay(GEO.build_all(), sys.argv[1] if len(sys.argv) > 1 else 'qa')
