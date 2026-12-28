"""Paint for the insides of short tunnels: one picture goes once round the tunnel (across) and repeats along it (down)."""
import hashlib
import inspect
import math

import numpy as np

from mapforge import noise as nz, texgen as tg


def rev(fn):
    """Changes when this picture's code changes, so the texture cache cannot serve an old one."""
    return hashlib.sha1(inspect.getsource(fn).encode()).hexdigest()[:10]


def vortex(size=1024, rev="", arms=10, twist=4, colors=("#f4ead0", "#5b2f9a", "#f4ead0", "#ff4f7d")):
    """A fairground barrel: wide ribbons that wind round it, each with a wavy ink edge, dots that thicken toward one side and scratches in the paint."""
    two = 2 * math.pi; X, Y = nz.grid(size); n = nz.tile_fbm(size, 6, 4, seed=71); f = tg.n01(size, 28, 3, 72); wob = 0.10 * np.sin(two * (Y * 3 + X * 2)) + 0.05 * np.sin(two * (Y * 7 - X * 3 + 0.3)) + 0.05 * n; ph = X * arms + Y * twist + wob; c = ph % 1; k = np.floor(ph).astype(int) % len(colors); base = np.array([tg.rgb(q) for q in colors])[k]
    light = np.isin(k, [q for q, h in enumerate(colors) if h == colors[0]]); q_ = 64; gx, gy = X * q_, Y * q_ * 0.72; row = np.floor(gy); dot = np.hypot((gx + 0.5 * (row % 2)) % 1 - 0.5, (gy % 1 - 0.5) / 0.86); shade = np.clip((c - 0.42) / 0.5, 0, 1); under = np.where(light[..., None], tg.rgb("#e0a850"), tg.rgb("#2a1050")); a = np.where((dot < 0.58 * shade)[..., None], under, base)
    streak = tg.smooth(0.05, 0.02, np.abs((c * 4 + 0.6 * n) % 1 - 0.5)) * tg.smooth(0.56, 0.64, tg.n01(size, 7, 3, 73)); a = a * (1 - 0.35 * streak[..., None]); lip = (c > 0.085) & (c < 0.135); a = np.where((lip & ~light)[..., None], np.clip(base * 1.5 + 0.08, 0, 1), a)
    chip = tg.smooth(0.70, 0.73, 0.6 * tg.n01(size, 10, 4, 74, warp=0.7) + 0.4 * f); a = tg.mix(a, np.ones_like(a) * tg.rgb("#2b2233"), chip * 0.85); ink = np.maximum(tg.smooth(0.070, 0.055, c), tg.smooth(0.975, 0.985, c)); a = a * (1 - ink[..., None]) + tg.rgb("#0c0714") * ink[..., None]; return tg.out(np.clip(a, 0, 1), None, 0.9)


def bone(size=512, rev=""):
    """Old bone as a comic draws it: cream, dots where it turns away, cracks in ink with a pale edge, a few pits. The picture goes round a head once (across), top to bottom (down)."""
    X, Y = nz.grid(size); n = nz.tile_fbm(size, 4, 4, seed=81); base = np.ones((size, size, 3)) * tg.rgb("#f4ead0"); shade = np.clip((Y - 0.56 + 0.16 * n) / 0.30, 0, 1); q = 24; gx, gy = X * q, Y * q; row = np.floor(gy); dot = np.hypot((gx + 0.5 * (row % 2)) % 1 - 0.5, (gy % 1 - 0.5) * 0.95)
    a = np.where((dot < 0.62 * shade)[..., None], tg.rgb("#a8733f"), base); w = nz.tile_fbm(size, 5, 5, seed=82); v = nz.tile_fbm(size, 5, 5, seed=83); line = np.abs(w - 0.35 * v); gate = tg.smooth(0.02, 0.16, nz.tile_fbm(size, 3, 3, seed=84)); ink = tg.smooth(0.034, 0.024, line) * gate; lip = tg.smooth(0.072, 0.056, line) * gate
    a = tg.mix(a, np.ones_like(a) * tg.rgb("#fffaf0"), lip * 0.9); pit = tg.smooth(0.80, 0.83, tg.n01(size, 14, 3, 85)); ink = np.maximum(ink, pit); return tg.out(np.clip(a * (1 - ink[..., None]) + tg.rgb("#1a1020") * ink[..., None], 0, 1), None, 0.9)
