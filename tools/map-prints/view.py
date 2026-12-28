#!/usr/bin/env python3
"""Which way the map sheet should look at a track (V031RaceMapBake.Views): degrees around and down for which the line fills the 3:2 sheet and hides itself least.
    /home/you/miniconda3/envs/warp_art/bin/python view.py TRACK_DIR [OUT.png]      TRACK_DIR holds track.json; prints the best views and draws the first six."""
import json, sys
import numpy as np
A = 1.5
d = json.load(open(sys.argv[1] + '/track.json')); P = np.array(d['line'], float).reshape(len(d['line']), -1)[:, :3] if isinstance(d['line'][0], list) else np.array(d['line'], float).reshape(-1, 3)
s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, s[-1], 420); P = np.stack([np.interp(q, s, P[:, i]) for i in range(3)], 1); far = np.abs(q[:, None] - q[None]); far = np.minimum(far, s[-1] - far) > s[-1] * .035

def look(yaw, pitch):
    """As Unity turns: Euler(pitch, yaw, 0), x right, y up."""
    y, p = np.radians([yaw, pitch]); R = np.array([[np.cos(y), 0, -np.sin(y)], [np.sin(p) * np.sin(y), np.cos(p), np.sin(p) * np.cos(y)]]); v = P @ R.T; lo, hi = v.min(0), v.max(0); w = max(hi[0] - lo[0], (hi[1] - lo[1]) * A)
    v = (v - (lo + hi) / 2) / w; gap = np.linalg.norm(v[:, None] - v[None], axis=2); return v, (np.linalg.norm(np.diff(v, axis=0), axis=1).sum(), ((gap < .03) & far).any(1).mean())
views = sorted(((l - 2.2 * h, yaw, pitch, l, h) for yaw in range(0, 360, 5) for pitch in (38, 44, 50) for _, (l, h) in [look(yaw, pitch)]), reverse=True); best = []
for v in views:
    if all(min(abs(v[1] - b[1]), 360 - abs(v[1] - b[1])) > 20 for b in best): best.append(v)
for v in best[:6]: print('yaw %3d pitch %d   line %.2f sheet widths, hidden %.0f %%' % (v[1], v[2], v[3], v[4] * 100))
if len(sys.argv) > 2:
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (1500, 700), (24, 22, 26)); g = ImageDraw.Draw(im)
    for i, b in enumerate(best[:6]):
        v, _ = look(b[1], b[2]); x, y = 250 + i % 3 * 500, 175 + i // 3 * 350; pts = [(x + a * 440, y - c * 440) for a, c in v]; g.rectangle((x - 230, y - 155, x + 230, y + 155), outline=(90, 90, 90)); g.line(pts + pts[:1], fill=(240, 230, 200), width=13); g.line(pts + pts[:1], fill=(226, 58, 140), width=8)
        g.ellipse((pts[0][0] - 9, pts[0][1] - 9, pts[0][0] + 9, pts[0][1] + 9), fill=(255, 230, 74)); g.text((x - 222, y - 150), 'yaw %d pitch %d' % (b[1], b[2]), fill=(255, 255, 255))
    im.save(sys.argv[2])
