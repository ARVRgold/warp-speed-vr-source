"""coatkit: what the second coat needs on top of mapforge (used by build_demo_arena, build_cloudweir, build_last_berth).

  Sky            painted 2048 x 1024 panorama: posterized shapes, ink edges, halftone dots that stay round on the sphere
  terrain        crack-free adaptive render mesh over the untouched collision terrain (right-triangulated grid)
  Coat           batches all added art into a handful of materials: paint, cloth, glow, air (blended light), mural, mirror
  repaint        gives chosen faces of an existing item a mural without touching its collision
  clearance      every new solid against spawns, pads, their flight arcs, loot, health stations and marked routes
  Look           offline renderer close to the headset shader (sun and shadow, trilight, nearest lamps, cutout, blend, panorama)
  finish/install build, trim textures, validate, seal, keep .meta files, change one row of forge-index.json

Only adds: gameplay, boxes and collision triangles of the old map stay as they are (compare_play.py proves it)."""
import hashlib
import inspect
import json
import math
import os
import shutil
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

KIT = os.path.expanduser("~/ashfall/tools/mapforge")
if KIT not in sys.path:
    sys.path.insert(0, KIT)
import mapforge as mf  # noqa: E402
from mapforge import noise as nz  # noqa: E402
from mapforge import texgen as tg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MAPS = os.path.abspath(os.path.join(HERE, "..", "..", "Assets", "StreamingAssets", "PlayableR23", "Maps"))
LANE = "/home/you/ashfall/campaign/speed/v030/maps"
G = 9.8


# ================================================================================================= small helpers
def unit(v):
    v = np.asarray(v, float)
    return v / max(float(np.linalg.norm(v)), 1e-12)


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def rgb(c):
    return np.asarray(tg.rgb(c) if isinstance(c, str) else c, float)[:3]


def frame(c, fwd, up=(0, 1, 0)):
    """4x4: local z looks along fwd, y as close to up as it can."""
    f = unit(fwd); u = np.asarray(up, float)
    if abs(f @ unit(u)) > 0.995:
        u = np.array([0, 0, 1.0]) if abs(f[2]) < 0.9 else np.array([1.0, 0, 0])
    x = unit(np.cross(u, f)); y = np.cross(f, x); M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, f, np.asarray(c, float)
    return M


def spline(pts, ds=1.0, closed=False):
    """Evenly spaced points on a Catmull-Rom curve."""
    p = np.asarray(mf.catmull_rom([tuple(map(float, q)) for q in pts], 24, closed=closed), float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(round(s[-1] / ds)) + 1)
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, p[:, k]) for k in range(3)], 1)


def tangents(p):
    t = np.gradient(p, axis=0)
    return t / np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)


def sagging(p0, p1, sag, n):
    t = np.linspace(0, 1, n + 1); p = np.asarray(p0, float) * (1 - t)[:, None] + np.asarray(p1, float) * t[:, None]
    p[:, 1] -= sag * 4 * t * (1 - t)
    return p


# ================================================================================================= sky
class Sky(object):
    """Equirectangular painting. Left edge north, a quarter across east, top row straight up."""
    def __init__(self, W=2048, H=1024):
        self.W, self.H = W, H
        az = (np.arange(W) + 0.5) / W * 360.0; el = 90.0 - (np.arange(H) + 0.5) / H * 180.0
        self.az, self.el = np.meshgrid(az, el); a, e = np.radians(self.az), np.radians(self.el)
        self.x, self.y, self.z = np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)
        self.c = np.zeros((H, W, 3))

    def dir(self, az, el):
        a, e = math.radians(az), math.radians(el)
        return np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])

    def angle(self, az, el):
        d = self.dir(az, el)
        return np.degrees(np.arccos(np.clip(self.x * d[0] + self.y * d[1] + self.z * d[2], -1, 1)))

    def side(self, az):
        """1 toward the azimuth, 0 away from it."""
        a = math.radians(az)
        return 0.5 + 0.5 * (self.x * math.sin(a) + self.z * math.cos(a)) / np.maximum(np.hypot(self.x, self.z), 1e-6)

    def ramp(self, stops):
        """stops: [(elevation, color)] rising."""
        e = [s[0] for s in stops]; c = np.array([rgb(s[1]) for s in stops])
        return np.stack([np.interp(self.el, e, c[:, k]) for k in range(3)], -1)

    def fbm(self, seed, freq=2.0, squash=1.0, octaves=5, gain=0.55):
        """Seamless noise on the sphere, about -1..1. squash > 1 pulls it into long level streaks."""
        r = np.random.default_rng(seed); out = np.zeros_like(self.x); amp, f = 0.5, freq
        for _ in range(octaves):
            for _k in range(5):
                d = unit(r.normal(size=3)); out += amp / 5 * np.sin(f * (self.x * d[0] + self.y * squash * d[1] + self.z * d[2]) * 2.2 + r.uniform(0, 6.28))
            amp *= gain; f *= 2.05
        return out * 1.9

    def billow(self, seed, freq=3.0, squash=1.6, octaves=4):
        """Round cauliflower lumps, 0..1."""
        r = np.random.default_rng(seed); out = np.zeros_like(self.x); amp, f, total = 1.0, freq, 0.0
        for _ in range(octaves):
            o = r.uniform(-50, 50, 3); out += amp * np.abs(nz.fbm3(self.x * f + o[0], self.y * f * squash + o[1], self.z * f + o[2], 1)); total += amp; amp *= 0.5; f *= 2.1
        return np.clip(1 - out / total * 2.2, 0, 1)

    def halftone(self, tone, step=2.0, tilt=0.5):
        """Dots whose size follows tone (0..1); rows of equal height, evenly spaced round the horizon."""
        row = np.floor(self.el / step); ec = (row + 0.5) * step; n = np.maximum(np.round(360 * np.cos(np.radians(ec)) / step), 3)
        u = self.az / 360 * n + (row % 2) * tilt; du = (u - np.floor(u) - 0.5) * step; dv = self.el - ec
        r = np.hypot(du, dv); R = np.sqrt(np.clip(tone, 0, 1)) * step * 0.70
        return np.clip((R - r) / 0.16 + 0.5, 0, 1) * (np.asarray(tone) > 0.004)

    def paint(self, color, mask):
        m = np.clip(mask, 0, 1)[..., None]; self.c = self.c * (1 - m) + (np.asarray(color) if np.ndim(color) == 3 else rgb(color)) * m

    def add(self, color, k):
        self.c = self.c + rgb(color) * np.asarray(k)[..., None]

    def save(self, path, grain=0.006, seed=1):
        r = np.random.default_rng(seed); g = r.normal(0, grain, (self.H, self.W, 1)); c = np.clip(self.c + g, 0, 1)
        Image.fromarray((c * 255 + 0.5).astype(np.uint8), "RGB").save(path, quality=93, subsampling=0)


# ================================================================================================= terrain
def adaptive(h, res, tol, col=None, ctol=0.06, tile=16):
    """Right-triangulated irregular network over a grid: returns triangles as (n, 3, 2) grid indices (row, col).
    tol: allowed height error in metres per sample. Neighbours always agree, so there are no cracks."""
    nz_, nx_ = h.shape[0] - 1, h.shape[1] - 1
    if nz_ % tile or nx_ % tile:
        raise ValueError("grid %d x %d is not a multiple of %d" % (nz_, nx_, tile))
    A, B, C = [], [], []
    for j in range(0, nz_, tile):
        for i in range(0, nx_, tile):
            q = [(j, i), (j, i + tile), (j + tile, i + tile), (j + tile, i)]
            if (i // tile + j // tile) % 2:
                q = q[1:] + q[:1]
            A += [q[0], q[2]]; B += [q[2], q[0]]; C += [q[1], q[3]]
    levels = [(np.array(A), np.array(B), np.array(C))]; depth = 2 * int(math.log2(tile))
    for _ in range(depth):
        a, b, c = levels[-1]; m = (a + b) // 2
        levels.append((np.r_[c, b], np.r_[a, c], np.r_[m, m]))
    err = np.zeros(h.shape)
    for lv in range(depth - 1, -1, -1):
        a, b, c = levels[lv]; m = (a + b) // 2; at = lambda F, q: F[q[:, 0], q[:, 1]]  # noqa: E731
        e = np.abs(at(h, m) - 0.5 * (at(h, a) + at(h, b))) / at(tol, m)
        if col is not None:
            e = np.maximum(e, np.abs(at(col, m) - 0.5 * (at(col, a) + at(col, b))).max(1) / (at(ctol, m) if np.ndim(ctol) else ctol))
        if lv < depth - 1:
            e = np.maximum(e, np.maximum(at(err, (c + a) // 2), at(err, (b + c) // 2)))
        np.maximum.at(err, (m[:, 0], m[:, 1]), e)
    out = []; a, b, c = levels[0]
    for lv in range(depth + 1):
        if lv == depth:
            out.append(np.stack([a, b, c], 1)); break
        m = (a + b) // 2; s = err[m[:, 0], m[:, 1]] > 1
        out.append(np.stack([a[~s], b[~s], c[~s]], 1)); a, b, c, m = a[s], b[s], c[s], m[s]
        a, b, c = np.r_[c, b], np.r_[a, c], np.r_[m, m]
        if not len(a):
            break
    return np.concatenate(out)


def terrain_meshes(t, tol_near, tol_far, near, cliff_deg=36.0, colors=None, seed=0, ctol=0.06, drop_below=None):
    """(ground, cliff) render meshes of a mapforge Terrain. near(X, Z) -> 0..1, 1 where players stand."""
    k = np.clip(near(t.X, t.Z), 0, 1); tol = tol_far * (tol_near / tol_far) ** k
    Nn, col = t._attrs(True, colors); T = adaptive(np.asarray(t.h, float), t.res, tol, np.asarray(col, float), ctol * 6.0 ** (1 - k))
    idx = T[..., 0] * t.h.shape[1] + T[..., 1]; used, inv = np.unique(idx.reshape(-1), return_inverse=True); I = inv.reshape(-1, 3)
    P = np.stack([t.X, t.h, t.Z], -1).reshape(-1, 3)[used]; UV = np.stack([t.X, t.Z], -1).reshape(-1, 2)[used]
    C = np.concatenate([np.asarray(col).reshape(-1, 3)[used], np.ones((len(used), 1))], 1)
    f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); I[f[:, 1] < 0] = I[f[:, 1] < 0][:, ::-1]
    if drop_below is not None:
        I = I[P[I][:, :, 1].max(1) > drop_below]
    m = mf.Mesh(P, I, np.asarray(Nn).reshape(-1, 3)[used], UV, C); fn = m.face_normals(); c = m.P[m.I].mean(1)
    thr = cliff_deg + 5.0 * nz.fbm2(c[:, 0] / 9.0, c[:, 2] / 9.0, 2, seed=seed + 5); steep = fn[:, 1] < np.cos(np.radians(thr))
    return m.select(~steep), m.select(steep)


# ================================================================================================= painted textures
class Brush(object):
    """A canvas in 0..1 coordinates (x right, y down) drawn large and scaled down."""
    def __init__(self, w, h, back, ss=2):
        self.w, self.h, self.ss = w * ss, h * ss, ss; self.im = Image.new("RGB", (self.w, self.h), self.col(back)); self.d = ImageDraw.Draw(self.im); self.k = h / w

    @staticmethod
    def col(c):
        return tuple(int(round(float(v) * 255)) for v in np.clip(rgb(c), 0, 1))

    def P(self, pts):
        return [(float(x) * self.w, float(y) * self.h) for x, y in pts]

    def poly(self, pts, fill, ink=None, w=0.006):
        q = self.P(pts); self.d.polygon(q, fill=self.col(fill))
        if ink is not None:
            self.d.line(q + q[:2], fill=self.col(ink), width=max(1, int(w * self.w)), joint="curve")

    def line(self, pts, fill, w=0.01):
        q = self.P(pts); r = w * self.w / 2; self.d.line(q, fill=self.col(fill), width=max(1, int(2 * r)), joint="curve")
        for x, y in (q[0], q[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=self.col(fill))

    def disc(self, x, y, r, fill, ink=None, w=0.006, ry=None):
        """r in widths, so circles are round."""
        X, Y, R, S = x * self.w, y * self.h, r * self.w, (ry or r) * self.w
        self.d.ellipse([X - R, Y - S, X + R, Y + S], fill=self.col(fill), outline=None if ink is None else self.col(ink), width=max(1, int(w * self.w)))

    def round(self, pts, n=14):
        """A closed soft curve through the points."""
        p = np.asarray(pts, float); m = len(p); t = np.linspace(0, 1, n, endpoint=False); out = []
        for i in range(m):
            a, b, c, d = p[(i - 1) % m], p[i], p[(i + 1) % m], p[(i + 2) % m]
            out += [0.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (3 * b - a - 3 * c + d) * s ** 3) for s in t]
        return out

    def dots(self, tone, color, step=0.02, box=(0, 0, 1, 1), angle=30.0):
        """Halftone inside a box. tone(x, y) -> 0..1 size."""
        s = step * self.w; c, q = math.cos(math.radians(angle)), math.sin(math.radians(angle)); n = int(1.5 * max(self.w, self.h) / s) + 2
        for i in range(-n, n):
            for j in range(-n, n):
                X, Y = (i * c - j * q) * s + self.w / 2, (i * q + j * c) * s + self.h / 2; x, y = X / self.w, Y / self.h
                if box[0] <= x <= box[2] and box[1] <= y <= box[3]:
                    r = math.sqrt(max(0.0, min(1.0, tone(x, y)))) * s * 0.66
                    if r > 0.7:
                        self.d.ellipse([X - r, Y - r, X + r, Y + r], fill=self.col(color))

    def drips(self, xs, y0, color, seed=0, longest=0.35, w=0.006):
        r = np.random.default_rng(seed)
        for x in xs:
            self.line([(x, y0), (x, y0 + r.uniform(0.08, longest))], color, w * r.uniform(0.6, 1.4))

    def array(self):
        return np.asarray(self.im.resize((self.w // self.ss, self.h // self.ss), Image.LANCZOS), np.float64) / 255.0


def weather(a, seed, relief="block", chip="#8c8078", wear=0.5):
    """Years on a mural: joints or corrugation shading, chips to the bare wall, runs of dirt."""
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; u, v = x / w, y / h; n1 = nz.fbm2(u * 9 * w / h * 0.5, v * 9, 5, seed=seed); n2 = nz.fbm2(u * 60, v * 5, 3, seed=seed + 3)
    if relief == "block":                                                                     # courses 0.75 m high on a wall 12 x 4.4 m
        rows = v * 5.9; r = np.floor(rows); cols = u * 8 + 0.5 * (r % 2); jx, jy = np.abs(cols - np.round(cols)), np.abs(rows - np.round(rows))
        joint = np.maximum(smooth(0.030, 0.012, jx), smooth(0.055, 0.022, jy)); lip = np.clip((rows - np.floor(rows)) * 6, 0, 1) * 0.10 + 0.90
        tone = nz.fbm2(np.floor(cols) * 7.3 + 0.5, r * 5.1 + 0.5, 1, seed=seed + 9); a = a * (lip * (1 + 0.16 * tone))[..., None] * (1 - 0.55 * joint)[..., None]
    elif relief == "sheet":                                                                   # corrugated steel, 24 waves
        s = np.cos(u * 26 * 2 * np.pi); a = a * (0.86 + 0.18 * s + 0.05 * np.cos(u * 52 * 2 * np.pi))[..., None]
    c = smooth(0.62 - 0.35 * wear, 0.68 - 0.35 * wear, n1 + 0.25 * np.abs(v - 0.5)); a = a * (1 - 0.85 * c[..., None]) + rgb(chip) * 0.85 * c[..., None] * (0.8 + 0.4 * n2[..., None])
    a = a * (1 - 0.30 * smooth(0.05, 0.5, n2) * smooth(0.0, 0.9, v))[..., None] * (1 - 0.35 * smooth(0.86, 1.0, v))[..., None]
    return np.clip(a, 0, 1)


def atlas_texture(name, cells, cols, rows, size=(2048, 2048), code=""):
    """Registers a generator that paints an atlas from cells: [fn(Brush) or fn returning (array)], row by row."""
    def gen(size=0, seed=0, rev="", **_):
        W, H = SIZE; cw, ch = W // cols, H // rows; out = np.zeros((H, W, 3))
        for k, (fn, post) in enumerate(cells):
            b = fn(cw, ch); a = b.array() if isinstance(b, Brush) else b; a = post(a) if post else a; r, c = divmod(k, cols); out[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw] = a
        one = np.ones((H, W)); return dict(albedo=out, height=one * 0.5, rough=one * 0.8, metal=one * 0, ao=one, alpha=one)
    SIZE = size; tg.GENERATORS[name] = gen
    return hashlib.sha1((code + repr(size)).encode()).hexdigest()[:10]


def source_hash(*fns):
    return hashlib.sha1("".join(inspect.getsource(f) for f in fns).encode()).hexdigest()[:10]


# ================================================================================================= the coat
def clean_uv(m):
    """Triangles without UVs (all corners on one pixel) read the clean middle of the paint, not the worn metal spot in its corner. Returns how many."""
    if m.UV is None:
        m.UV = np.zeros((len(m.P), 2), np.float32)
    one = np.ptp(np.asarray(m.UV)[m.I], axis=1).max(1) < 1e-6; v = np.zeros(len(m.P), bool); v[m.I[one]] = True; v[m.I[~one]] = False; m.UV = np.array(m.UV, np.float32); m.UV[v] = 1.5; return int(one.sum())


class Coat(object):
    """Collects art per material and adds it to the scene in one piece each."""
    def __init__(self, s, mural=None, mural_cells=(2, 5), cloth_tex=None):
        self.s = s; s.openness = False                                      # vertex alpha is real alpha here
        self.parts = {}; self.lamps = []; self.lines = {}; self.solid0 = (len(s.boxes), len(s.items)); self.cells = mural_cells
        self.mat = dict(paint=mf.mat.painted_metal(name="coat_paint_metal", color="#e6e2da", metal_color="#8d8078", wear=0.30, panels=1, rivets=False, tile=3.0, size=256, roughness=0.62, metallic=0.0, normal=0.25, bump=0.3),
                        cloth=mf.Material("coat_cloth_fabric", tint="#ffffff", roughness=0.92, metallic=0.0, cull="off"),
                        glow=mf.Material("coat_glow_light", unshaded=True, cull="off"),
                        air=mf.Material("coat_air_haze", unshaded=True, cull="off", transparency="blend"),
                        mirror=mf.Material("coat_mirror_glass", tint="#ffffff", roughness=0.07, metallic=1.0))
        if mural is not None:
            self.mat["mural"] = mural

    # ---- batching
    def B(self, key, mesh, tint=None, solid=None, name=None, collider=None):
        """solid: None (air), "box" (its own oriented boxes), "mesh"."""
        if tint is not None:
            mesh.C[:, :3] = np.float32(rgb(tint) if np.ndim(tint) < 2 else tint)
        if solid == "box":
            self.s._mesh_box(mesh, self.mat[key], 1, name or self.mat[key].name)
        elif solid == "mesh" or collider is not None:
            self.s.add(collider or mesh.copy(), self.mat[key], collide="mesh", visible=False)
        self.parts.setdefault(key, []).append(mesh)
        return mesh

    def flush(self, keys):
        """Adds the collected parts. Call for the solids before bake_ao, for glow and air after it."""
        out = []
        for k in keys:
            for m in self.parts.get(k, ()) if k == "paint" else ():
                clean_uv(m)
            if self.parts.get(k):
                out.append(self.s.add(mf.concat(self.parts.pop(k)), self.mat[k], collide=None, shadows=k in ("paint", "cloth", "mural", "mirror"), hung=True))
        return out

    # ---- light
    def lamp(self, p, color, power=8.0, reach=16.0):
        self.s.light(tuple(float(v) for v in p), "#%02x%02x%02x" % Brush.col(color), intensity=power, range=reach)

    def glow(self, mesh, color, k=1.0):
        return self.B("glow", mesh, np.clip(rgb(color) * k, 0, 1))

    def bead(self, p, r, color, ry=None, turn=None):
        ry = r if ry is None else ry; V = np.array([[r, 0, 0], [0, 0, r], [-r, 0, 0], [0, 0, -r], [0, ry, 0], [0, -ry, 0]], float)
        if turn is not None:
            V = V @ np.asarray(turn, float)[:3, :3].T
        I = np.array([[0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0], [1, 5, 0], [2, 5, 1], [3, 5, 2], [0, 5, 3]])
        I = I if np.cross(V[I[0][1]] - V[I[0][0]], V[I[0][2]] - V[I[0][0]]) @ V[I[0]].mean(0) > 0 else I[:, ::-1]
        return self.glow(mf.Mesh(V + np.asarray(p, float), I, None, V[:, :2]), color)

    def soft(self, p, r, color, a=0.35, flat=False, n=9, rx=None, normal=None):
        """A soft round shine: standing halo (two crossed discs) or, with flat/normal, a pool on a surface."""
        p = np.asarray(p, float); t = np.linspace(0, 2 * math.pi, n + 1)[:-1]; nn = np.array([0, 1.0, 0]) if normal is None else unit(normal)
        if flat or normal is not None:
            M = frame(p, nn, (0.13, 0.02, 0.99)); axes = [(M[:3, 0] * (rx or r), M[:3, 1] * r)]
        else:
            axes = [(np.array([r, 0, 0]), np.array([0, r, 0])), (np.array([0, 0, r]), np.array([0, r, 0]))]
        for ax, ay in axes:
            ring = np.outer(np.cos(t), ax) + np.outer(np.sin(t), ay); V = np.concatenate([[p], p + 0.45 * ring, p + ring])
            I = [[0, 1 + q, 1 + (q + 1) % n] for q in range(n)] + [w for q in range(n) for w in ([1 + q, 1 + n + q, 1 + n + (q + 1) % n], [1 + q, 1 + n + (q + 1) % n, 1 + (q + 1) % n])]
            m = mf.Mesh(V, np.array(I), None, np.zeros((len(V), 2))); m.C[:, :3] = np.float32(rgb(color)); m.C[:, 3] = np.float32([a] + [a * 0.42] * n + [0.0] * n)
            self.parts.setdefault("air", []).append(m)

    def beam(self, p0, p1, r0, r1, color, a=0.2, sheets=3):
        """A shaft of lit dust: crossed sheets, clear at the edges and at the far end."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = unit(p1 - p0); s1 = unit(np.cross(d, [0.31, 0.2, 0.93])); s2 = np.cross(d, s1)
        for q in range(sheets):
            ax = s1 * math.cos(math.pi * q / sheets) + s2 * math.sin(math.pi * q / sheets); P, C = [], []
            for t, k in ((0, 1.0), (0.15, 0.8), (0.45, 0.42), (0.78, 0.15), (1.0, 0.0)):
                for e, f in ((-1, 0), (-0.5, 0.62), (0, 1.0), (0.5, 0.62), (1, 0)):
                    P.append(p0 + (p1 - p0) * t + ax * e * (r0 + (r1 - r0) * t)); C.append((*rgb(color), a * k * f))
            I = [x for i in range(4) for j in range(4) for b in [i * 5 + j] for x in ((b, b + 1, b + 6), (b, b + 6, b + 5))]
            m = mf.Mesh(np.array(P), np.array(I), None, np.zeros((len(P), 2))); m.C[:] = np.float32(np.array(C)); self.parts.setdefault("air", []).append(m)

    # ---- rods, cables, bulbs
    def rod(self, p0, p1, r, tint, sides=4, solid=None, key="paint", r1=None):
        """An open tube: sides * 2 triangles. solid="box" gives it one box."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); M = frame(p0, p1 - p0); L = float(np.linalg.norm(p1 - p0)); a = np.arange(sides) / sides * 2 * math.pi + math.pi / sides
        ring = np.outer(np.cos(a), M[:3, 0]) + np.outer(np.sin(a), M[:3, 1]); V = np.concatenate([p0 + r * ring, p1 + (r if r1 is None else r1) * ring]); N = np.concatenate([ring, ring])
        I = np.array([w for q in range(sides) for w in ((q, (q + 1) % sides, sides + (q + 1) % sides), (q, sides + (q + 1) % sides, sides + q))])
        if np.cross(V[I[0][1]] - V[I[0][0]], V[I[0][2]] - V[I[0][0]]) @ N[I[0]].mean(0) < 0:
            I = I[:, ::-1]
        m = mf.Mesh(V, I, N, np.stack([np.tile(a * r, 2), np.repeat([0.0, L], sides)], 1))
        if solid == "box":
            w = 2 * r * (0.8 if sides < 5 else 0.92); self.s._box_row((p0 + p1) / 2, (w, w, L), M[:3, :3], "world", self.mat[key].name)
        return self.B(key, m, tint)

    def tube(self, path, r, tint, sides=4, key="paint", closed=False):
        m = mf.tube([tuple(q) for q in path], r, sides, caps=not closed)
        return self.glow(m, tint) if key == "glow" else self.B(key, m, tint)

    def cable(self, p0, p1, sag=1.0, r=0.03, n=8, tint=(0.07, 0.07, 0.09)):
        p = sagging(p0, p1, sag, n)
        for a, b in zip(p[:-1], p[1:]):
            self.rod(a, b, r, tint, 3)
        return p

    def bulbs(self, p0, p1, sag, colors, step=2.4, r=0.13, wire=True):
        colors = [colors] if isinstance(colors, str) else colors; L = float(np.linalg.norm(np.subtract(p1, p0))); n = max(2, int(L / step))
        if wire:
            self.cable(p0, p1, sag, 0.022, min(max(4, n // 2), 14))
        p = sagging(p0, p1, sag, n)
        for k, q in enumerate(p[1:-1]):
            self.bead(q - [0, r * 1.2, 0], r, colors[k % len(colors)], r * 1.35)
        return p

    def truss(self, p0, p1, w, tint, step=None, r=0.05, chords=4):
        """Lattice girder. Not solid by itself: give it a box if it is wide enough to stand on or hide behind."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = float(np.linalg.norm(p1 - p0)); n = max(1, int(round(L / (step or w * 1.15)))); M = frame(p0, p1 - p0)
        c = [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)] if chords == 4 else [(-0.5, -0.4), (0.5, -0.4), (0, 0.5)]
        q = lambda k, t: p0 + (p1 - p0) * t + w * (c[k][0] * M[:3, 0] + c[k][1] * M[:3, 1])  # noqa: E731
        for k in range(len(c)):
            self.rod(q(k, 0), q(k, 1), r * 1.5, tint, 4)
            for i in range(n):
                a, b = (k, (k + 1) % len(c)) if i % 2 else ((k + 1) % len(c), k); self.rod(q(a, i / n), q(b, (i + 1) / n), r, tint, 3)

    # ---- flight lines
    def hoop(self, c, t, R, color, seg=22, r=0.16, rim=(0.09, 0.09, 0.12)):
        M = frame(c, t); a = np.linspace(0, 2 * math.pi, seg + 1)[:-1]
        for rad, w, key, tint in ((R, r, "glow", color), (R + r * 1.9, r * 0.8, "paint", rim)):
            ring = np.stack([rad * np.cos(a), rad * np.sin(a), 0 * a], 1) @ M[:3, :3].T + M[:3, 3]; out = (ring - M[:3, 3]) / rad; z = M[:3, 2]
            V = np.concatenate([ring + w * out, ring + w * (-0.5 * out + 0.87 * z), ring + w * (-0.5 * out - 0.87 * z)]); N = np.concatenate([out, -0.5 * out + 0.87 * z, -0.5 * out - 0.87 * z])
            I = np.array([x for k in range(3) for q in range(seg) for g in [(k * seg + q, k * seg + (q + 1) % seg, ((k + 1) % 3) * seg + (q + 1) % seg, ((k + 1) % 3) * seg + q)] for x in ((g[0], g[1], g[2]), (g[0], g[2], g[3]))])
            f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); I = np.where(((f * N[I].mean(1)).sum(1) < 0)[:, None], I[:, ::-1], I)
            self.B(key, mf.Mesh(V, I, N, V[:, :2]), np.clip(rgb(tint), 0, 1))

    def line(self, name, pts, color, R=5.0, every=34.0, dart=6.0, closed=False, below=2.4, first=8.0, skip=(), r=0.16):
        """A named boost line: hoops of light with darts flying between them. Remembered for the clearance test."""
        p = spline(pts, 1.0, closed); t = tangents(p); n = len(p); s = first; k = 0; self.lines[name] = dict(path=p, R=R, color=color, hoops=[])
        while s < n - (every * 0.5 if closed else 3):
            i = int(s)
            if k not in skip:
                self.hoop(p[i], t[i], R, color, r=r); self.lines[name]["hoops"].append(p[i].tolist())
            s += every; k += 1
        for i in range(3, n - 3, max(2, int(dart))):
            M = frame(p[i], t[i]); q = p[i] - M[:3, 1] * below; F = np.stack([M[:3, 0], M[:3, 2], M[:3, 1]], 1); self.bead(q, 0.16, color, 1.15, F)
        return p

    # ---- cloth
    def cloth(self, p0, p1, drop, tint, waves=1.6, amp=0.25, seed=0, nx=6, ny=3, taper=0.0, rows=None, solid=False):
        """A sheet pinned along p0..p1 that hangs `drop` metres. rows: a color per row of cells (stripes)."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = p1 - p0; n = unit(np.cross(d, [0, 1.0, 0])); f = np.random.default_rng(seed).uniform(0, 6.28); tints = rows or [tint]; mid = (p0 + p1) / 2
        for r in range(len(tints)):
            u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(r / len(tints), (r + 1) / len(tints), max(1, ny // len(tints)) + 1), indexing="ij"); k = 1 - taper * v
            P = mid + d * ((u - 0.5) * k)[..., None] - np.array([0, 1.0, 0]) * (v * drop)[..., None] + n * (amp * v * np.sin(waves * 6.28 * u + f + 2.2 * v) + 0.5 * amp * v * v)[..., None]
            ny1 = P.shape[1]; I = [x for i in range(nx) for j in range(ny1 - 1) for b in [i * ny1 + j] for x in ((b, b + 1, b + ny1 + 1), (b, b + ny1 + 1, b + ny1))]
            m = mf.Mesh(P.reshape(-1, 3), np.array(I), None, np.stack([u, v], -1).reshape(-1, 2)); m.recompute_normals(smooth=True); shade = 0.86 + 0.14 * np.cos(waves * 6.28 * u + f + 2.2 * v)
            self.B("cloth", m, rgb(tints[r])[None] * shade.reshape(-1, 1))
        if solid:
            M = frame(mid - [0, drop / 2, 0], n); self.s._box_row(mid - np.array([0, drop / 2, 0]), (float(np.linalg.norm(d)) * (1 - taper / 2), drop, 0.12), M[:3, :3], "world", "coat_cloth_fabric")

    # ---- murals
    def uv(self, cell, u, v, flip=False, inset=0.004):
        """u, v in 0..1 (v up) inside a cell -> atlas coordinates."""
        c, r = cell % self.cells[0], cell // self.cells[0]; u = 1 - np.asarray(u) if flip else np.asarray(u); u = inset + u * (1 - 2 * inset); v = inset + np.asarray(v) * (1 - 2 * inset)
        return np.stack([(c + u) / self.cells[0], 1 - (r + 1 - v) / self.cells[1]], -1)

    def repaint(self, item, facing, cell, flip=False, tint=1.0, min_dot=0.9, box=None, name="mural", outer=None, span=None):
        """Faces of an item that look along `facing` get a mural stretched over them. Same triangles, same collision."""
        m = item.mesh; f = unit(facing); sel = m.face_normals() @ f > min_dot
        if box is not None:
            c = m.P[m.I].mean(1); sel &= ((c >= np.asarray(box[0])) & (c <= np.asarray(box[1]))).all(1)
        if outer is not None and sel.any():                                  # only the outermost plane, `outer` metres deep
            c = m.P[m.I].mean(1) @ f; sel &= c > c[sel].max() - outer
        if not sel.any():
            return None
        if item.collide and item.collider is None:
            item.collider = m.copy()                                        # collision stays in one piece
        art = m.select(sel); rest = m.select(~sel); right = unit(np.cross(f, [0, 1.0, 0])); a, y = art.P @ right, art.P[:, 1]; a0, a1, y0, y1 = span or (a.min(), a.max(), y.min(), y.max())
        art.UV = self.uv(cell, (a - a0) / max(a1 - a0, 1e-6), (y - y0) / max(y1 - y0, 1e-6), flip).astype(np.float32); art.C[:, :3] *= np.float32(rgb(tint) if np.ndim(tint) or isinstance(tint, str) else tint)
        item.mesh = rest; self.parts.setdefault(name, []).append(art)
        return art

    def repaint_all(self, items, facing, cell, outer=0.2, **kw):
        """One mural over several items (the storeys of a house)."""
        f = unit(facing); r = unit(np.cross(f, [0, 1.0, 0])); q = []
        for it in items:
            m = it.mesh; s = m.face_normals() @ f > 0.9; c = m.P[m.I].mean(1) @ f; s &= c > c[s].max() - outer; p = m.P[m.I[s]].reshape(-1, 3); q.append((p @ r, p[:, 1]))
        a = np.concatenate([x for x, _ in q]); y = np.concatenate([x for _, x in q])
        for it in items:
            self.repaint(it, f, cell, outer=outer, span=(a.min(), a.max(), y.min(), y.max()), **kw)

    def dots(self, center, n, r0, reach, colors, size=0.24, grow=0.0105, alpha=0.72, up=0.35, seed=0, skip=None):
        """What a mirror ball throws: little squares of light on whatever they hit. Call after everything solid is in the scene."""
        from mapforge.raycast import BVH
        s = self.s; tris = np.concatenate([it.mesh.P[it.mesh.I] for it in s.items if it.visible and s.mats[it.mat].transparency != "blend"]); b = BVH(tris.astype(np.float32)); k = np.arange(n) + 0.5; y = up - (1 + up) * k / n; a = k * 2.39996; r = np.sqrt(np.maximum(1 - y * y, 0))
        d = np.stack([r * np.cos(a), y, r * np.sin(a)], 1); rng = np.random.default_rng(seed); d += rng.normal(0, 0.012, d.shape); d /= np.linalg.norm(d, axis=1, keepdims=True); o = np.asarray(center, float) + d * r0
        h, tri, _, _ = b.intersect(o, d, reach); g = np.flatnonzero(tri >= 0); nn = b.fn[tri[g]]; nn = np.where(((nn * d[g]).sum(1) > 0)[:, None], -nn, nn); p = o[g] + d[g] * h[g, None]; ok = (nn * -d[g]).sum(1) > 0.10; Q, C = [], []
        for i in np.flatnonzero(ok):
            if skip is not None and skip(p[i]):
                continue
            L = float(h[g[i]]) + r0; z = size + grow * L; flat = d[g[i]] - nn[i] * (d[g[i]] @ nn[i]); M = frame(p[i] + nn[i] * 0.06, nn[i], flat if np.linalg.norm(flat) > 0.05 else (0.2, 0.9, 0.3)); t = rng.normal(0, 0.10); u, v = M[:3, 1] * math.cos(t) + M[:3, 0] * math.sin(t), M[:3, 0] * math.cos(t) - M[:3, 1] * math.sin(t); st = min(2.2, 1 / max(-(nn[i] @ d[g[i]]), 0.3)) ** 0.6
            Q.append([M[:3, 3] + z * (e * st * u + f * v) for e, f in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))]); C.append((*rgb(colors[rng.integers(len(colors))]), alpha * (1 - 0.45 * L / (reach + r0))))
        m = quads_mesh(np.array(Q), np.array(C)); self.parts.setdefault("air", []).append(m); print("  light dots: %d of %d rays" % (len(Q), n))

    def panel(self, center, facing, w, h, cell, tint=1.0, flip=False, solid=False, seg=1):
        """A painted board."""
        M = frame(center, facing); u, v = np.meshgrid(np.linspace(0, 1, seg + 1), np.linspace(0, 1, seg + 1), indexing="ij"); x = -(u - 0.5) * w; y = (v - 0.5) * h
        P = M[:3, 3] + x[..., None] * M[:3, 0] + y[..., None] * M[:3, 1]; I = np.array([q for i in range(seg) for j in range(seg) for b in [i * (seg + 1) + j] for q in ((b, b + seg + 1, b + seg + 2), (b, b + seg + 2, b + 1))])
        m = mf.Mesh(P.reshape(-1, 3), I, None, self.uv(cell, u, v, flip).reshape(-1, 2))
        if (m.N @ M[:3, 2]).mean() < 0:
            m.flip()
        m.C[:, :3] = np.float32(rgb(tint) if isinstance(tint, str) or np.ndim(tint) else tint); self.parts.setdefault("mural", []).append(m)
        if solid:
            self.s._box_row(np.asarray(center, float) - M[:3, 2] * 0.12, (w, h, 0.2), M[:3, :3], "world", "coat_mural_metal")
        return M

    def slab(self, center, size, tint, yaw=0.0, solid=True, bevel=0.0, pitch=0.0, roll=0.0, key="paint", under=None):
        """A solid box by its CENTER."""
        m = mf.box(size[0], size[1], size[2], bevel).move(0, -size[1] / 2, 0).rotate(x=pitch, y=yaw, z=roll).move(*[float(v) for v in center]); self.B(key, m, tint, "box" if solid else None)
        if under is not None:
            m.C[m.N[:, 1] < -0.8, :3] = np.float32(rgb(under))
        return m


# ================================================================================================= art where players look
def eyes_of(s, extra=()):
    """(position, yaw) of every spawn, plus extra ones."""
    rows = list(s.ffa) + [p for k in s.teams.values() for p in k] + ([s.warmup_pt] if s.warmup_pt else [])
    return [(np.asarray(p["position"], float) + [0, 1.6, 0], float(p.get("yaw", 0))) for p in rows] + list(extra)


def fans(eyes, nx=44, ny=24, fov=90.0, pitch=2.0):
    """Rays of a 16:9 view from every eye."""
    O, D, E = [], [], []; k = math.tan(math.radians(fov) / 2) * 9 / 16
    for e, (p, yaw) in enumerate(eyes):
        a, b = math.radians(yaw), math.radians(pitch); f = np.array([math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b)]); r = np.array([math.cos(a), 0, -math.sin(a)]); u = np.cross(f, r); X, Y = np.meshgrid(np.linspace(-1, 1, nx) * k * 16 / 9, np.linspace(-1, 1, ny) * k)
        d = f + X.reshape(-1, 1) * r + Y.reshape(-1, 1) * u; O.append(np.repeat(p[None], len(d), 0)); D.append(d / np.linalg.norm(d, axis=1, keepdims=True)); E.append(np.full(len(d), e))
    return np.concatenate(O), np.concatenate(D), np.concatenate(E)


def wall_murals(coat, eyes, mats, stone=(0, 1, 2, 3, 4), sheet=(5, 6, 7), least=14, reach=70.0, min_w=3.2, min_h=1.05, tint=1.1, most=60, skip=(), exact=False, long=0, bands=((7, 0.28, 0.72),)):
    """Finds the flat upright faces that fill the view from the spawns and paints them. mats: {material: "stone" | "sheet"}.
    The picture is cropped, never stretched. Collision does not change. exact: also faces that stand oblique to the axes far from the
    origin. long: a face more than that many times as wide as high gets a row of bands (cell, low v, high v) instead of one crop."""
    from mapforge.raycast import BVH
    s = coat.s; key = {s.material(m): v for m, v in mats.items()}; rows = [it for it in s.items if it.visible]; tris = np.concatenate([it.mesh.P[it.mesh.I] for it in rows]).astype(np.float32); own = np.concatenate([np.full(it.mesh.nt, k) for k, it in enumerate(rows)]); loc = np.concatenate([np.arange(it.mesh.nt) for it in rows])
    b = BVH(tris); o, d, e = fans(eyes); h, tri, _, _ = b.intersect(o, d, reach); g = np.flatnonzero(tri >= 0); score = {}; true = {}
    for q in g:
        k = own[tri[q]]
        if rows[k].mat in key and abs(b.fn[tri[q]][1]) < 0.12:
            n = np.round(b.fn[tri[q]], 1); w = (int(k), tuple((n + 0.0).tolist()), round(float(tris[tri[q]][0] @ b.fn[tri[q]]), 1)); score.setdefault(w, {}).setdefault(int(e[q]), 0); score[w][int(e[q])] += 1; true.setdefault(w, (b.fn[tri[q]].astype(float), float(tris[tri[q]][0] @ b.fn[tri[q]].astype(float))))
    done = 0; used = {}
    for (k, n, c), by in sorted(score.items(), key=lambda a: (-max(a[1].values()), a[0])):
        if max(by.values()) < least or done >= most:
            break
        it = rows[k]; f, c = (unit(true[(k, n, c)][0]), true[(k, n, c)][1]) if exact else (unit(n), c); m = it.mesh; fn = m.face_normals(); sel = (fn @ f > 0.985) & (np.abs(m.P[m.I[:, 0]] @ f - c) < 0.12)
        if not sel.any():
            continue
        r = unit(np.cross(f, [0, 1.0, 0])); p = m.P[m.I[sel]].reshape(-1, 3); a, y = p @ r, p[:, 1]; w, hh = np.ptp(a), np.ptp(y)
        if w < min_w or hh < min_h or any(np.linalg.norm(p.mean(0) - q[:3]) < q[3] for q in skip):
            continue
        if long and w > long * hh:                                                             # every unbroken stretch of the face by itself
            T = m.P[m.I[sel]].astype(float); ta, ty = T @ r, T[..., 1]; o_ = np.argsort(ta.min(1)); runs = []
            for q in o_:
                lo, hi = ta[q].min(), ta[q].max()
                if runs and lo < runs[-1][1] + 0.06:
                    runs[-1][1] = max(runs[-1][1], hi); runs[-1][2].append(q)
                else:
                    runs.append([lo, hi, [q]])
            for lo, hi, qs in runs:
                y0, y1 = ty[qs].min(), ty[qs].max(); hh = y1 - y0
                if hi - lo < 2.5 * hh or hh < 0.4 or np.linalg.norm(np.cross(T[qs, 1] - T[qs, 0], T[qs, 2] - T[qs, 0]), axis=1).sum() / 2 < 0.93 * (hi - lo) * hh:
                    continue
                cell, v0, v1 = bands[done % len(bands)]; q = max(1, int(round((hi - lo) / (2.0 * hh / (v1 - v0))))); x = np.linspace(lo, hi, q + 1); P = np.array([[r * x[j + i] + np.array([0, h_, 0]) + f * (c - f[1] * h_ + 0.02) for i, h_ in ((0, y0), (1, y0), (1, y1), (0, y1))] for j in range(q)]).reshape(-1, 3)
                I = (np.arange(q)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); I = I if np.cross(P[1] - P[0], P[2] - P[0]) @ f > 0 else I[:, ::-1]; band = mf.Mesh(P, I, np.tile(f, (4 * q, 1)), np.asarray(coat.uv(cell, np.tile([0, 1, 1, 0], q).astype(float), np.tile([v0, v0, v1, v1], q))).reshape(-1, 2)); band.C[:, :3] = tint; coat.parts.setdefault("mural", []).append(band); done += 1
            continue
        kind = stone if key[it.mat] == "stone" else sheet; at = tuple(np.round(p.mean(0) / 45).astype(int)); order = sorted(kind, key=lambda q: (used.get((at, q), 0), used.get(q, 0), (q * 7 + k) % 5)); cell = order[0]; used[(at, cell)] = used.get((at, cell), 0) + 1; used[cell] = used.get(cell, 0) + 1
        ar = w / hh / 2.0; ac, yc = (a.min() + a.max()) / 2, (y.min() + y.max()) / 2; W, HH = (w, hh * ar) if ar > 1 else (w / ar, hh); yc = yc - (0.10 * (HH - hh) if ar > 1 else 0); span = (ac - W / 2, ac + W / 2, yc - HH / 2, yc + HH / 2)
        art = m.select(sel); rest = m.select(~sel)
        if it.collide and it.collider is None:
            it.collider = m.copy()
        a2 = art.P @ r; art.UV = coat.uv(cell, np.clip((a2 - span[0]) / (span[1] - span[0]), 0, 1), np.clip((art.P[:, 1] - span[2]) / (span[3] - span[2]), 0, 1)).astype(np.float32); art.C[:, :3] = tint; it.mesh = rest; coat.parts.setdefault("mural", []).append(art); done += 1
    for it in [it for it in s.items if it.visible and it.mesh.nt == 0]:
        it.visible = False
        if not it.collide:
            s.items.remove(it)
    print("  wall murals: %d faces" % done)


def floor_marks(s, mat, k=6):
    """Points all over the marks of a decal material that lie on floors (route arrows and the like), for pavement(avoid=)."""
    w = np.array([(i, j, k - i - j) for i in range(k + 1) for j in range(k + 1 - i)], float) / k; T = [it.mesh.P[it.mesh.I] for it in s.items if it.visible and mat in (it.mat, s.mats[it.mat])]
    assert T, "no such marks"
    T = np.concatenate(T).astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[np.abs(n[:, 1]) > 0.8 * np.linalg.norm(n, axis=1)]
    return np.einsum("kc,ncd->nkd", w, T).reshape(-1, 3)


def pavement(coat, b, eyes, cells, w=7.0, h=3.5, dist=(5.0, 6.5, 8.0, 10.0), nx=6, ny=3, apart=9.0, tint=0.95, lift=0.035, step=0.28, avoid=None, taken=None):
    """Painted ground in front of spawns: a mural draped over whatever is there, if it is calm enough. b: BVH of everything visible.
    avoid: points no picture may cover (floor_marks). taken: list of centers shared by several calls, so that no picture lies on another."""
    put = [] if taken is None else taken; n = 0
    for p, yaw in eyes:
        a = math.radians(yaw); f = np.array([math.sin(a), 0, math.cos(a)]); r = np.array([math.cos(a), 0, -math.sin(a)])
        for d in dist:
            c = p + f * d
            if any(np.linalg.norm((c - q)[[0, 2]]) < apart for q in put):
                break
            if avoid is not None and len(avoid):
                q = avoid - c
                if ((np.abs(q @ r) < w / 2 + 0.4) & (np.abs(q @ f) < h / 2 + 0.4) & (np.abs(q[:, 1]) < 4)).any():
                    continue
            U, V = np.meshgrid(np.linspace(-0.5, 0.5, 2 * nx + 1), np.linspace(-0.5, 0.5, 2 * ny + 1), indexing="ij"); o = c + U[..., None] * w * r + V[..., None] * h * f + [0, 0.6, 0]; t, tri, _, _ = b.intersect(o.reshape(-1, 3), np.tile([0, -1.0, 0], (U.size, 1)), 6.0)
            if (tri < 0).any() or (np.abs(b.fn[tri][:, 1]) < 0.86).any():
                continue
            y = (o[..., 1].reshape(-1) - t).reshape(U.shape)
            if max(np.abs(np.diff(y, axis=0)).max(), np.abs(np.diff(y, axis=1)).max()) > step:
                continue
            y2 = y[::2, ::2].copy()                                              # lift coarse corners until no fine sample pokes through
            for _ in range(6):
                fine = np.empty_like(y); fine[::2, ::2] = y2; fine[1::2, ::2] = (y2[1:] + y2[:-1]) / 2; fine[:, 1::2] = (fine[:, 2::2] + fine[:, :-1:2]) / 2; low = np.maximum(y - fine, 0); y2 += np.maximum.reduce([np.pad(low, 1)[1 + i:1 + i + low.shape[0], 1 + j:1 + j + low.shape[1]] for i in (-1, 0, 1) for j in (-1, 0, 1)])[::2, ::2] * 0.6
            o2 = o[::2, ::2]; P = np.stack([o2[..., 0], y2 + lift, o2[..., 2]], -1).reshape(-1, 3); I = np.array([q for i in range(nx) for j in range(ny) for k in [i * (ny + 1) + j] for q in ((k, k + 1, k + ny + 2), (k, k + ny + 2, k + ny + 1))]); fc = np.cross(P[I[0][1]] - P[I[0][0]], P[I[0][2]] - P[I[0][0]]); I = I if fc[1] > 0 else I[:, ::-1]
            m = mf.Mesh(P, I, np.tile([0, 1.0, 0], (len(P), 1)), coat.uv(cells[n % len(cells)], U[::2, ::2] + 0.5, V[::2, ::2] + 0.5).reshape(-1, 2)); m.C[:, :3] = tint; coat.parts.setdefault("mural", []).append(m); put.append(c); n += 1; break
    print("  painted ground: %d places" % n)


def pad_grid(t, tile=16):
    """The terrain with its border repeated until the sample count fits the adaptive mesher."""
    import copy
    q = copy.copy(t); a, b = (-t.nx) % tile, (-t.nz) % tile; q.nx, q.nz = t.nx + a, t.nz + b; q.x = np.r_[t.x, t.x[-1] + t.res * np.arange(1, a + 1)]; q.z = np.r_[t.z, t.z[-1] + t.res * np.arange(1, b + 1)]; q.X, q.Z = np.meshgrid(q.x, q.z); q.h = np.pad(t.h, ((0, b), (0, a)), "edge"); q.paint = np.pad(t.paint, ((0, b), (0, a), (0, 0)), "edge"); q.sx, q.sz = t.sx + a * t.res, t.sz + b * t.res
    return q


# ================================================================================================= ground cover
def drape(quads, height, lift=0.05, probe=5):
    """Lifts each quad (n, 4, 2 corners in x, z) so that it lies on the ground without sinking in. Returns (n, 4, 3)."""
    q = np.asarray(quads, float); y = height(q[..., 0], q[..., 1]); a = np.linspace(0, 1, probe); U, V = np.meshgrid(a, a); W = np.stack([(1 - U) * (1 - V), U * (1 - V), U * V, (1 - U) * V], -1).reshape(-1, 4)
    p = np.einsum("kc,ncd->nkd", W, q); need = (height(p[..., 0], p[..., 1]) - np.einsum("kc,nc->nk", W, y)).max(1)
    return np.stack([q[..., 0], y + np.maximum(need, 0)[:, None] + lift, q[..., 1]], -1)


def quads_mesh(Q, colors, uv=None):
    n = len(Q); P = np.asarray(Q, float).reshape(-1, 3); I = (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); f = np.cross(P[I[::2, 1]] - P[I[::2, 0]], P[I[::2, 2]] - P[I[::2, 0]])
    for k in np.flatnonzero(f[:, 1] < 0):
        I[2 * k:2 * k + 2] = I[2 * k:2 * k + 2][:, ::-1]
    m = mf.Mesh(P, I, np.tile([0, 1.0, 0], (4 * n, 1)), np.zeros((4 * n, 2)) if uv is None else uv); c = np.repeat(np.asarray(colors, float), 4, 0); m.C[:, :c.shape[1]] = np.float32(c)
    return m


def only_added(old, new):
    """compare_play for a map that was only added to: same gameplay, every old box and collision triangle still there."""
    from mapforge.mapdata import MapData
    a, b = (json.load(open(os.path.join(f, "gameplay.json"))) for f in (old, new)); ok = True
    for k in sorted(set(a) | set(b)):
        if a.get(k) != b.get(k):
            ok = False; print("gameplay %s: DIFFERENT" % k)
    A, B = ([json.dumps({k: v for k, v in r.items() if k != "id"}, sort_keys=True) for r in json.load(open(os.path.join(f, "map.json")))["boxes"]] for f in (old, new)); gone = len(set(A) - set(B)); ok &= not gone; print("boxes: %d old, %d new, %d old ones missing" % (len(A), len(B), gone))

    def solid(f):
        T = np.asarray(MapData(f).collision_bvh().tris, float).reshape(-1, 3, 3); k = np.round(T * 200).astype(np.int64); return {tuple(sorted(map(tuple, q))) for q in k.tolist()}, len(T)
    (A, na), (B, nb) = solid(old), solid(new); gone = A - B; ok &= not gone; print("collision triangles: %d old, %d new, %d old ones missing %s" % (na, nb, len(gone), [np.round(np.mean(q, 0) / 200, 1).tolist() for q in list(gone)[:4]])); print("only added:", "PASS" if ok else "FAIL")
    return ok


# ================================================================================================= clearance of new solids
def arc(pad, seconds=6.0, dt=0.05):
    p = np.asarray(pad["position"], float) + [0, 1.0, 0]; v = unit(pad["normal"]) * pad["speed"]; out = [p.copy()]
    for _ in range(int(seconds / dt)):
        v = v - np.array([0, G * dt, 0]); p = p + v * dt; out.append(p.copy())
        if p[1] < pad["position"][1] - 4:
            break
    return np.array(out)


def clearance(coat, spawn_r=6.0, pad_r=6.0, loot_r=2.5, extra=()):
    """New solids (added after Coat was made) against everything a match relies on. Returns a list of problems."""
    s = coat.s; b0, i0 = coat.solid0; P = []; tag = []
    from mapforge.mapdata import _box_tris
    for b in s.boxes[b0:]:
        P.append(_sample(_box_tris(b))); tag += [b["name"] + " " + str(np.round(b["center"], 1).tolist())] * len(P[-1])
    for it in s.items[i0:]:
        if it.collide:
            m = it.collider or it.mesh; P.append(_sample(m.P[m.I].astype(float))); tag += ["mesh near " + str(np.round(m.center(), 1).tolist())] * len(P[-1])
    if not P:
        return []
    P = np.concatenate(P); bad = []

    def near(what, q, r):
        q = np.atleast_2d(np.asarray(q, float)); best = (1e9, 0)
        for k in range(0, len(P), 20000):
            d = np.linalg.norm(P[k:k + 20000, None] - q[None], axis=2).min(1); j = int(np.argmin(d)); best = min(best, (float(d[j]), k + j))
        if best[0] < r:
            bad.append("%s: %.1f m from %s" % (what, best[0], tag[best[1]]))
    for k, p in enumerate(s.ffa):
        near("ffa %d" % k, np.asarray(p["position"]) + [0, 1, 0], spawn_r)
    for t, rows in s.teams.items():
        for k, p in enumerate(rows):
            near("team %d #%d" % (t, k), np.asarray(p["position"]) + [0, 1, 0], spawn_r)
    if s.warmup_pt:
        near("warmup", np.asarray(s.warmup_pt["position"]) + [0, 1, 0], spawn_r)
    for k, p in enumerate(s.pads):
        near("pad %d arc" % k, arc(p), pad_r)
    for k, p in enumerate(s.stations):
        near("station %d" % k, np.asarray(p["position"]) + [0, 1, 0], 3.0)
    for k, p in enumerate(s.caches):
        near("loot %d" % k, np.asarray(p["position"]) + [0, 0.8, 0], loot_r)
    for k, r in enumerate(s.check_routes):
        a, b = np.asarray(r["start"], float), np.asarray(r["end"], float); near("route %d" % k, a + (b - a) * np.linspace(0, 1, 24)[:, None] + [0, 1.1, 0], r["width"] / 2 + 0.6)
    for name, q, r in extra:
        near(name, q, r)
    return bad


def _sample(T, step=1.0):
    """Points on triangles, about one per metre."""
    T = np.asarray(T, float); out = [T.reshape(-1, 3), T.mean(1)]; L = np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1)
    for lim in (2, 4, 8, 16, 32):
        q = T[L > lim * step]
        if len(q):
            a = np.linspace(0, 1, lim + 2); w = np.array([(x, y, 1 - x - y) for x in a for y in a if x + y <= 1.0001]); out.append(np.einsum("kc,ncd->nkd", w, q).reshape(-1, 3))
    return np.concatenate(out)


def line_check(coat, bvh, body=1.6):
    """Every flight line must be free for a glider: rays along five tracks."""
    rep = []
    for name, L in coat.lines.items():
        p = L["path"]; t = tangents(p); hits = []
        for ox, oy in ((0, 0), (body, 0), (-body, 0), (0, body), (0, -body)):
            o = np.array([p[k] + frame(p[k], t[k])[:3, 0] * ox + frame(p[k], t[k])[:3, 1] * oy for k in range(0, len(p) - 4, 4)]); q = np.array([p[k + 4] + frame(p[k + 4], t[k + 4])[:3, 0] * ox + frame(p[k + 4], t[k + 4])[:3, 1] * oy for k in range(0, len(p) - 4, 4)])
            d = q - o; h, tri, _, _ = bvh.intersect(o, d, 1.0); hits += [np.round(o[k], 0).tolist() for k in np.flatnonzero((tri >= 0) & (h <= 1.0))]
        rep.append("line %-18s %4d m, %2d hoops, %s" % (name, len(p), len(L["hoops"]), "clear" if not hits else "BLOCKED near %s" % hits[:4]))
    return rep


# ================================================================================================= lamps into vertex colors
def env_light(env, N, sun_seen=None):
    """What sun and trilight give a surface that looks along N."""
    d = env.data; a = d["ambient"]; k = a.get("intensity", 1.0) * d.get("exposure", 1.0); y = N[:, 1:2]
    sky, eq, gr = (np.asarray(a[q], float) * k for q in ("sky", "equator", "ground")); E = np.where(y >= 0, eq * (1 - y) + sky * y, eq * (1 + y) - gr * y)
    sun = d["sun"]; L = np.asarray(env.sun_dir(), float); q = np.clip(N @ L, 0, 1) * (1.0 if sun_seen is None else sun_seen)
    return E + np.asarray(sun["color"], float) * sun["intensity"] * q[:, None]


def bake_lamps(s, items, lamps, top=1.7, rays=True):
    """Colored light that costs nothing at run time: lamps (p, color, power, reach) are folded into vertex colors.
    The headset multiplies albedo by sun + ambient, so each vertex color is scaled by (environment + lamps) / environment."""
    from mapforge.raycast import BVH
    P = np.concatenate([it.mesh.P for it in items]).astype(float); N = np.concatenate([it.mesh.N for it in items]).astype(float); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    bvh = BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in s.items if it.visible]).astype(np.float32)) if rays else None; E = np.zeros_like(P)
    for p, color, power, reach in lamps:
        v = np.asarray(p, float) - P; d = np.linalg.norm(v, axis=1); k = np.flatnonzero((d < reach) & ((v * N).sum(1) > 0))
        if not len(k):
            continue
        u = v[k] / d[k, None]; f = np.clip((N[k] * u).sum(1), 0, 1) ** 0.8 * power / (1 + (d[k] / (0.28 * reach)) ** 2) * (1 - (d[k] / reach) ** 4) ** 2
        if bvh is not None:
            f = f * ~np.asarray(bvh.occluded(P[k] + N[k] * 0.06 + u * 0.05, u * (d[k, None] - 0.6), 1.0), bool)
        E[k] += f[:, None] * rgb(color)
    base = np.maximum(env_light(s.env, N, 0.35), 0.05); V = np.minimum((base + E) / base, 1 + top * 2.2); V = np.where(V > top, top + (V - top) * 0.3, V); at = 0
    for it in items:
        n = it.mesh.nv; it.mesh.C[:, :3] = (it.mesh.C[:, :3] * V[at:at + n]).astype(np.float32); at += n


# ================================================================================================= offline look
class Look(object):
    """Offline renderer close to the headset: gamma space, sun with shadows, trilight, the six nearest lamps, cutout, blend."""
    def __init__(self, out):
        from mapforge.mapdata import MapData
        from mapforge.raycast import BVH
        md = self.md = MapData(out); self.rows = md.materials; blend = np.array([r["transparency"] == 1 for r in self.rows])[md.tri_mat]; self.env = mf.Environment(md.env)
        self.I0, self.I1 = md.I[~blend], md.I[blend]; self.m0 = md.tri_mat[~blend]; self.b0 = BVH(md.P[self.I0]); self.b1 = BVH(md.P[self.I1]) if len(self.I1) else None; self.tex = {}
        for r in self.rows:
            if r.get("color") and r["color"] not in self.tex:
                self.tex[r["color"]] = np.asarray(Image.open(os.path.join(out, r["color"])).convert("RGBA"), np.float32) / 255.0
        sky = md.env["sky"]; self.pano = np.asarray(Image.open(os.path.join(out, sky["panorama"])).convert("RGB"), np.float32) / 255.0; self.L = np.asarray(self.env.sun_dir(), float)

    def sky(self, d):
        H, W = self.pano.shape[:2]; u = (np.arctan2(d[:, 0], d[:, 2]) % (2 * np.pi)) / (2 * np.pi) * W; v = (0.5 - np.arcsin(np.clip(d[:, 1], -1, 1)) / np.pi) * H
        return self.pano[np.clip(v.astype(int), 0, H - 1), u.astype(int) % W].astype(float)

    def sample(self, name, uv):
        t = self.tex[name]; H, W = t.shape[:2]
        return t[(np.mod(1 - uv[:, 1], 1) * H).astype(int) % H, (np.mod(uv[:, 0], 1) * W).astype(int) % W].astype(float)

    def shade(self, o, d, lamps):
        md = self.md; col = self.sky(d); far = np.full(len(d), 1e9); live = np.arange(len(d)); base = np.zeros(len(d)); sun = md.env["sun"]; sc = np.asarray(sun["color"], float) * sun["intensity"]
        for _pass in range(4):
            t, tri, bu, bv = self.b0.intersect(o[live] + d[live] * base[live, None], d[live], 6000.0); h = tri >= 0
            if not h.any():
                break
            q = live[h]; tri, t, bu, bv = tri[h], t[h], bu[h], bv[h]; I = self.I0[tri]; w = np.stack([1 - bu - bv, bu, bv], 1)[:, :, None]; mix = lambda A: (A[I] * w).sum(1)  # noqa: E731
            P, N, uv, vc, mt = mix(md.P), mix(md.N), mix(md.UV), mix(md.C), self.m0[tri]; N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); f = self.b0.fn[tri]; dq = d[q]; back = (f * dq).sum(1) > 0; N = np.where(((N * dq).sum(1) > 0)[:, None], -N, N)
            keep = np.ones(len(q), bool); alb = np.ones((len(q), 4)); flat = np.zeros(len(q), bool); metal = np.zeros(len(q)); rough = np.full(len(q), 0.8); emit = np.zeros((len(q), 3))
            for k in np.unique(mt):
                r = self.rows[k]; g = np.flatnonzero(mt == k); s_ = np.asarray(r["uvScale"], float); a = np.ones((len(g), 4)) * np.array(r["tint"])
                if r["color"]:
                    if r.get("uvTriplanar"):
                        p = P[g] * s_; n4 = np.abs(N[g]) ** 6; n4 /= n4.sum(1, keepdims=True); a = a * (self.sample(r["color"], p[:, [0, 1]]) * n4[:, 2:] + self.sample(r["color"], p[:, [0, 2]]) * n4[:, 1:2] + self.sample(r["color"], p[:, [2, 1]]) * n4[:, :1])
                    else:
                        a = a * self.sample(r["color"], uv[g] * s_[:2])
                if r["vertexColor"]:
                    a = a * vc[g]
                if r["transparency"] == 2:
                    keep[g] = a[:, 3] > r["alphaCutoff"]
                if r["cull"] == 0:
                    keep[g] &= ~back[g]
                alb[g] = a; flat[g] = r["unshaded"]; metal[g] = r.get("metallic", 0) if not r.get("metallicMap") else 0; rough[g] = r.get("roughness", 0.8)
                if r["emissionEnabled"]:
                    emit[g] = np.asarray(r["emissionColor"][:3]) * r["emissionEnergy"]
            seen = np.ones(len(q)); lit = (N @ self.L > 0) & ~flat & keep
            if lit.any():
                seen[lit] = 1 - sun["shadowStrength"] * np.asarray(self.b0.occluded(P[lit] + N[lit] * 0.05, np.broadcast_to(self.L, (int(lit.sum()), 3)), 1500.0), float)
            E = env_light(self.env, N, seen)
            for l in lamps:
                v = np.asarray(l["position"]) - P; d2 = np.maximum((v * v).sum(1), 0.01); a = np.clip(1 - (d2 / l["range"] ** 2) ** 2, 0, 1) ** 2 / d2; E += (np.clip((N * v).sum(1) / np.sqrt(d2), 0, 1) * a * l["intensity"])[:, None] * np.asarray(l["color"])
            c = alb[:, :3] * E * (1 - metal[:, None]); g = np.flatnonzero((metal > 0.3) & ~flat)
            if len(g):
                v = dq[g]; c[g] += self.sky(v - 2 * (v * N[g]).sum(1)[:, None] * N[g]) * alb[g, :3] * metal[g, None]
            c = np.where(flat[:, None], alb[:, :3], c) + emit; dist = base[q] + t; col[q[keep]] = np.clip(c[keep], 0, 1); far[q[keep]] = dist[keep]; rest = q[~keep]; base[rest] = dist[~keep] + 0.02; live = rest
            if not len(rest):
                break
        if self.b1 is not None:
            layers = []; live = np.arange(len(d)); base = np.zeros(len(d))
            for _pass in range(12):
                t, tri, bu, bv = self.b1.intersect(o[live] + d[live] * base[live, None], d[live], 3000.0); h = (tri >= 0) & (base[live] + t < far[live])
                if not h.any():
                    break
                q = live[h]; I = self.I1[tri[h]]; w = np.stack([1 - bu[h] - bv[h], bu[h], bv[h]], 1)[:, :, None]; layers.append((q, (md.C[I] * w).sum(1))); base[q] += t[h] + 0.01; live = q
            for q, c in reversed(layers):
                a = np.clip(c[:, 3:4], 0, 1); col[q] = col[q] * (1 - a) + np.clip(c[:, :3], 0, 1) * a
        return np.clip(col, 0, 1)

    def render(self, shot, W=960, H=540, ss=1):
        from mapforge import preview as pv
        o, d = pv.make_rays(shot, W * ss, H * ss); o, d = np.array(o, float), np.array(d, float); cam = np.asarray(shot["position"], float); lp = self.md.env.get("lightPool", {}); lamps = sorted((l for l in self.md.env.get("lights", []) if np.linalg.norm(np.asarray(l["position"]) - cam) < lp.get("distance", 60)), key=lambda l: np.linalg.norm(np.asarray(l["position"]) - cam))[:lp.get("max", 6)]
        c = np.concatenate([self.shade(o[k:k + 300000], d[k:k + 300000], lamps) for k in range(0, len(d), 300000)])
        return c.reshape(H, ss, W, ss, 3).mean((1, 3))


def sheet(images, names, path, cols=4, w=480):
    h = int(images[0].shape[0] * w / images[0].shape[1]); rows = (len(images) + cols - 1) // cols; out = Image.new("RGB", (cols * w, rows * (h + 18)), (16, 17, 19)); d = ImageDraw.Draw(out)
    for k, (im, n) in enumerate(zip(images, names)):
        x, y = (k % cols) * w, (k // cols) * (h + 18); out.paste(Image.fromarray((im * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), (x, y)); d.text((x + 6, y + h + 3), n, fill=(225, 225, 225))
    out.save(path, quality=92)


def previews(out, shots, folder, W=960, H=540, only=None, ss=1):
    os.makedirs(folder, exist_ok=True); L = Look(out); ims, names = [], []
    for q in shots:
        if only and not any(q["name"].startswith(o) for o in only):
            continue
        w, h = (H, H) if q.get("ortho") else (W, H); im = L.render(q, w, h, ss); Image.fromarray((im * 255 + 0.5).astype(np.uint8)).save(os.path.join(folder, q["name"] + ".png"))
        if not q.get("ortho"):
            ims.append(im); names.append(q["name"])
    if ims:
        sheet(ims, names, os.path.join(folder, "sheet.jpg"))
    print("previews: %d in %s" % (len(ims), folder))


# ================================================================================================= build and install
def trim_textures(out, keep_normal=(), rough=128, normal=256):
    """Roughness maps at 128 and small normal maps at 256 look the same in the headset and halve the texture memory."""
    total = 0
    for f in sorted(os.listdir(out)):
        if not f.endswith((".png", ".jpg")) or f == "preview.jpg":
            continue
        p = os.path.join(out, f); im = Image.open(p); top = rough if f.endswith("_m.png") else normal if f.endswith("_n.png") and not any(k in f for k in keep_normal) else 9999
        if im.size[0] > top:
            im = im.convert("RGB").resize((top, top), Image.LANCZOS); im.save(p)
        total += im.size[0] * im.size[1] * 4 * 4 / 3
    return total / 1048576


def merge_variants(s, pairs):
    """Materials that differ only in tint become one material with the tint in the vertex colors: fewer draw calls, same picture."""
    for a, b in pairs:
        i, j = s.material(a), s.material(b); k = np.float32(np.asarray(a.tint[:3], float) / np.maximum(np.asarray(b.tint[:3], float), 1e-3))
        for it in s.items:
            if it.mat == i:
                it.mat = j; it.mesh.C[:, :3] *= k


def unify(s, split=False):
    """One chunk per material: same shadow flag, no per-item draw distance; materials nobody shows any more are dropped.
    split keeps what casts a shadow apart from what does not: a few more draws, far fewer triangles in the shadow pass."""
    by = {}
    for it in s.items:
        if it.visible:
            by.setdefault((it.mat, bool(it.shadows)) if split else it.mat, []).append(it)
    for rows in by.values():
        sh, ok = any(it.shadows for it in rows), any(it.float_ok for it in rows)
        for it in rows:
            it.shadows, it.float_ok, it.vis_range = sh, ok, 0.0
    used = sorted({it.mat for it in s.items}); at = {m: k for k, m in enumerate(used)}; s.mats = [s.mats[m] for m in used]; s._matidx = {k: at[v] for k, v in s._matidx.items() if v in at}
    for it in s.items:
        it.mat = at[it.mat]


def finish(s, slug, sky, boost=None, cell=-1, keep_normal=(), split=False):
    """Writes the map folder, adds the sky, trims textures, validates. Returns (folder, errors)."""
    import forge_install
    out = os.path.join(HERE, "build", slug, "forge-" + slug); unify(s, split); hold = s.validate; s.validate = lambda: ([], []); s.build(out, cell=cell); s.validate = hold
    os.makedirs(os.path.dirname(os.path.join(out, s.env.data["sky"]["panorama"])), exist_ok=True); shutil.copyfile(sky, os.path.join(out, s.env.data["sky"]["panorama"])); mb = trim_textures(out, keep_normal)
    if boost is not None:
        p = os.path.join(out, "gameplay.json"); g = json.load(open(p)); g["boostDensity"] = boost; json.dump(g, open(p, "w"), indent=1)
    errors, warns = forge_install.validate(out)
    for w in warns:
        if "exceeds boundsMin/boundsMax" not in w:
            print("  validate warning:", w)
    for e in errors:
        print("  VALIDATE ERROR:", e)
    st = s.stats; print("  %d render triangles, %d chunks, %d materials, textures %.1f MB, geometry %.1f MB, %d boxes, %d lights" % (st["renderTriangles"], st["renderChunks"], st["materials"], mb, st["geometryMB"], st["boxes"], len(s.env.data["lights"])))
    print("  per material:", ", ".join("%s %d" % kv for kv in sorted(st["perMaterial"].items(), key=lambda a: -a[1])))
    return out, errors


def install(out, slug):
    """Copies the built folder over the installed one (dated backup outside Assets first), seals it, changes one digest in the index."""
    import forge_install
    dest = os.path.join(MAPS, "forge-" + slug); index = os.path.join(MAPS, "forge-index.json"); stamp = time.strftime("%Y%m%d_%H%M"); keep = os.path.join(LANE, slug, "backup", "forge-%s.%s" % (slug, stamp))
    if not os.path.exists(keep):
        shutil.copytree(dest, keep)
    walk = lambda: sorted(os.path.relpath(os.path.join(d, f), dest) for d, ds, fs in os.walk(dest) for f in ds + fs)  # noqa: E731
    metas = {f: open(os.path.join(dest, f)).read() for f in walk() if f.endswith(".meta")}; pic = os.path.join(dest, "preview.jpg")
    if not os.path.exists(os.path.join(out, "preview.jpg")) and os.path.exists(pic):
        shutil.copyfile(pic, os.path.join(out, "preview.jpg"))
    shutil.rmtree(dest); shutil.copytree(out, dest, ignore=shutil.ignore_patterns("*.meta", "*.tmp")); digest = forge_install.seal(dest); tail = "DefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
    for f in walk():                                                      # subfolders too (CLOUDWEIR keeps its sky in sky/)
        kind = "folderAsset: yes\n" if os.path.isdir(os.path.join(dest, f)) else ""
        open(os.path.join(dest, f + ".meta"), "w").write(metas.get(f + ".meta") or "fileFormatVersion: 2\nguid: %s\n" % hashlib.md5(("speed-coat-%s/%s" % (slug, f)).encode()).hexdigest() + kind + tail)
    with forge_install._IndexLock():
        old = open(index, "rb").read().decode(); rows = json.loads(old)["maps"]; row = [r for r in rows if r["id"] == "forge:" + slug][0]; at = old.index('"id": "forge:%s"' % slug); k = old.index(row["manifestSha256"], at); new = old[:k] + digest + old[k + len(digest):]
        got = json.loads(new)["maps"]; assert [r for r in got if r["id"] != row["id"]] == [r for r in rows if r["id"] != row["id"]] and [r for r in got if r["id"] == row["id"]][0] == dict(row, manifestSha256=digest), "index splice failed"
        open(index + ".tmp", "wb").write(new.encode()); os.replace(index + ".tmp", index)
    print("installed %s  manifest %s  (old files: %s)" % (dest, digest, keep))
    return digest
