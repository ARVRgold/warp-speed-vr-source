"""TRACKKIT: builds a Warp Speed race track as data. No Unity, no Blender. Read FORMAT.md beside this file first.

    import trackkit as tk
    t = tk.Track("tape-deck", "TAPE DECK", song="tape_deck", bpm=140, tagline="...")
    pen = t.pen(0, 10, 0, heading=0); pen.straight(200).mark("hub").arc(60, 90, dy=8); ...; pen.home(60)
    t.line(pen)
    paint = t.mat("shelf", "wood_planks", tile=3)
    t.add(paint, t.loft(0, 400, tk.circle(13, 16), inside=True)); t.wall(0, 400, r=13)
    t.lamp(t.off(100, 0, 9), "#ffb84a", level=1.2, at=9)
    t.hazard("PINCH ROLLER", s=700, parts=[...])
    t.build(); t.check(); t.fly(); t.install()

Axes as in Unity: x right/east, y up, z forward/north, left handed. s = metres along the line from the lap line. In the track's
frame lat is metres to the right and vert metres along the frame's up. Colors are display values (the game renders in gamma space).
"""
import hashlib
import inspect
import json
import math
import os
import shutil
import struct
import sys
import time

import numpy as np

KIT = "/home/you/ashfall/tools/mapforge"
if KIT not in sys.path:
    sys.path.insert(0, KIT)
import mapforge as mf  # noqa: E402
from mapforge import noise as nz, texgen as tg  # noqa: E402
from mapforge.mesh import look_rotation, quat_from_matrix, rot_axis, rot_euler  # noqa: E402
from mapforge.raycast import BVH  # noqa: E402

GAME = "/home/you/ashfall/speed"
TRACKS = os.path.join(GAME, "Assets/StreamingAssets/PlayableR23/Tracks")
STAGE = os.path.join(GAME, "tools/speed-tracks/build")
FAST = "--fast" in sys.argv
V = lambda *a: np.array(a[0] if len(a) == 1 else a, float)  # noqa: E731


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def rgb(c):
    return np.array(tg.rgb(c) if isinstance(c, str) else c, float)[:3]


def smoothstep(a, b, x):
    u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


# =============================================================================================== the line
class Pen(object):
    """Draws the line from above: straights and arcs with exact bend radii. Heading in degrees, 0 = +z, 90 = +x, positive turns right.
    dy is spread over the piece; Track.line() rounds the vertical kinks off afterwards."""

    def __init__(self, x, y, z, heading=0.0):
        self.start = (float(x), float(y), float(z), float(heading)); self.x, self.y, self.z, self.h = self.start
        self.pts = [[self.x, self.y, self.z]]; self.marks = {}

    def mark(self, name):
        """Name this spot: t.s(name) gives its s."""
        self.marks[name] = len(self.pts) - 1
        return self

    def straight(self, length, dy=0.0, step=40.0):
        n = max(1, int(math.ceil(length / step))); r = math.radians(self.h)
        for _ in range(n):
            self.x += math.sin(r) * length / n; self.z += math.cos(r) * length / n; self.y += dy / n; self.pts.append([self.x, self.y, self.z])
        return self

    def arc(self, radius, angle, dy=0.0, step=20.0):
        """angle > 0 turns right. A helix is one long arc with dy; coils of a full turn need |dy| >= 34 m to stay apart."""
        if abs(angle) < 0.01:
            return self
        length = abs(math.radians(angle)) * radius; n = max(2, int(math.ceil(length / step))); sg = 1 if angle > 0 else -1; r = math.radians(self.h)
        cx, cz = self.x + math.cos(r) * radius * sg, self.z - math.sin(r) * radius * sg
        for k in range(1, n + 1):
            q = r + math.radians(angle) * k / n
            self.pts.append([cx - math.cos(q) * radius * sg, self.y + dy * k / n, cz + math.sin(q) * radius * sg])
        self.x, _, self.z = self.pts[-1]; self.y += dy; self.h += angle
        return self

    def go(self, x, y, z, heading, r=60.0, turns=None):
        """The shortest arc + straight + arc to a pose. turns: 'rsr', 'lsl', 'rsl' or 'lsr' to choose the way round."""
        best = None; p, q = (self.z, self.x, math.radians(self.h)), (z, x, math.radians(heading)); tau = 2 * math.pi
        for name in ("rsr", "lsl", "rsl", "lsr") if turns is None else (turns,):
            a, b = (1 if name[0] == "r" else -1), (1 if name[2] == "r" else -1)
            c0 = (p[0] - math.sin(p[2]) * r * a, p[1] + math.cos(p[2]) * r * a); c1 = (q[0] - math.sin(q[2]) * r * b, q[1] + math.cos(q[2]) * r * b)
            du, dv = c1[0] - c0[0], c1[1] - c0[1]; d = math.hypot(du, dv); psi = math.atan2(dv, du)
            if a != b:
                if d < 2 * r:
                    continue
                psi += a * math.asin(2 * r / d); run = math.sqrt(d * d - 4 * r * r)
            else:
                run = d
            a0, a1 = (a * (psi - p[2])) % tau, (b * (q[2] - psi)) % tau
            a0, a1 = (0 if tau - a0 < 1e-4 else a0), (0 if tau - a1 < 1e-4 else a1); total = r * a0 + run + r * a1
            if best is None or total < best[0]:
                best = (total, a * math.degrees(a0), run, b * math.degrees(a1))
        if best is None:
            raise ValueError("no arc-straight-arc way to (%.0f, %.0f) with radius %.0f; use another radius or turns=" % (x, z, r))
        total, a0, run, a1 = best; dy = y - self.y; per = dy / total
        self.arc(r, a0, per * abs(math.radians(a0)) * r); self.straight(run, per * run) if run > 0.5 else None; self.arc(r, a1, per * abs(math.radians(a1)) * r)
        if math.hypot(self.x - x, self.z - z) > 0.6:
            raise ValueError("go() missed by %.1f m" % math.hypot(self.x - x, self.z - z))
        self.x, self.y, self.z, self.h = float(x), float(y), float(z), float(heading); self.pts[-1] = [self.x, self.y, self.z]
        return self

    def home(self, r=60.0, turns=None, final=190.0):
        """Back to the lap line with a straight final of `final` metres."""
        x, y, z, h = self.start; q = math.radians(h); self.go(x - math.sin(q) * final, y, z - math.cos(q) * final, h, r, turns).mark("final"); self.straight(final, y - self.y)
        self.pts.pop()
        return self


def resample(control):
    """Mirror of SkyjackTrack.Resample: closed centripetal Catmull-Rom, then one sample a metre."""
    C = np.asarray(control, float); n = len(C); dense = []
    for i in range(n):
        p0, p1, p2, p3 = C[(i - 1) % n], C[i], C[(i + 1) % n], C[(i + 2) % n]
        t0 = 0.0; t1 = t0 + math.sqrt(np.linalg.norm(p1 - p0)); t2 = t1 + math.sqrt(np.linalg.norm(p2 - p1)); t3 = t2 + math.sqrt(np.linalg.norm(p3 - p2))
        t = (t1 + (t2 - t1) * np.arange(96) / 96.0)[:, None]
        a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1; a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2; a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
        b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2; b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
        dense.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    D = np.concatenate(dense); seg = np.linalg.norm(np.roll(D, -1, 0) - D, axis=1); cum = np.concatenate([[0], np.cumsum(seg)]); length = cum[-1]; m = int(math.floor(length))
    E = np.concatenate([D, D[:1]]); s = np.arange(m); P = np.stack([np.interp(s, cum, E[:, k]) for k in range(3)], 1)
    return P, unit(np.roll(P, -2, 0) - np.roll(P, 2, 0)), float(length), cum[np.arange(n) * 96]


# =============================================================================================== profiles and meshes
def circle(r, n=16, phase=0.5, squash=1.0):
    """(lat, vert) points of a round tube, counterclockwise; phase 0.5 puts a flat side below."""
    a = (np.arange(n) + phase) * 2 * math.pi / n - math.pi / 2
    return np.stack([np.cos(a) * r, np.sin(a) * r * squash], 1)


def rect(w, y0, y1, bevel=0.0):
    """A corridor cross-section: w metres wide, from y0 to y1, corners cut by `bevel`."""
    h, b = w / 2, bevel
    return np.array([(-h + b, y0), (h - b, y0), (h, y0 + b), (h, y1 - b), (h - b, y1), (-h + b, y1), (-h, y1 - b), (-h, y0 + b)] if b > 0 else [(-h, y0), (h, y0), (h, y1), (-h, y1)], float)


def moved(m, x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0, rz=0.0, scale=None):
    """A turned and moved copy (Unity Euler order), handy for building parts."""
    m = m.copy()
    if scale is not None:
        m.scale(*(scale if np.ndim(scale) else (scale,)))
    if rx or ry or rz:
        m.rotate(rx, ry, rz)
    return m.move(x, y, z)


def tinted(m, color):
    c = rgb(color) if not isinstance(color, (int, float)) else np.array([color] * 3, float); m.C[:, :3] *= np.float32(c)
    return m


def compact(m):
    """Vertices that agree in place, normal, texture spot and color become one."""
    k = np.concatenate([np.round(m.P * 400), np.round(m.N * 60), np.round(m.UV * 200), np.round(m.C * 120)], 1).astype(np.int64)
    _, idx, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); I = inv.reshape(-1)[m.I]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    r = mf.Mesh(m.P[idx], I, m.N[idx], m.UV[idx]); r.C[:] = m.C[idx]
    return r


# =============================================================================================== motion (mirror of SkyjackWorld.Hazards.cs / .Data.cs)
def _ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def profile_of(move, x):
    if move == "strike":
        return -0.12 * _ease(x / 0.5) if x < 0.5 else -0.12 + 1.12 * ((x - 0.5) / 0.5) ** 2 if x < 1 else 1.0 if x < 1.5 else 1 - _ease((x - 1.5) / 1.5) if x < 3 else 0.0
    if move == "shoot":
        return 1 - (1 - x / 0.5) ** 2 if x < 0.5 else 1.0 if x < 1.5 else 1 - _ease((x - 1.5) / 1.5) if x < 3 else -0.06 * math.sin((x - 3.5) / 0.5 * math.pi) if x > 3.5 else 0.0
    if move == "hammer":
        return 1 - (1 - x / 0.25) ** 2 if x < 0.25 else 1.0 if x < 0.5 else 1 - _ease((x - 0.5) / 0.5) if x < 1 else 0.0
    if move == "pump":
        return _ease(x / 0.75) if x < 0.75 else 1.0 if x < 1.5 else 1 - _ease((x - 1.5) / 0.75) if x < 2.25 else 0.0
    return 0.0


MOVES = ("swing", "strike", "turn", "shoot", "hammer", "pump", "spin", "path", "hold")


class Part(object):
    """One moving thing. Everything about it is a pure function of the beat, so all players see the same."""

    def __init__(self, meshes, move, pivot, rot, axis, slide, phase, period, a0, a1, d0, d1, window, path, shapes, name):
        assert move in MOVES, move
        self.meshes = []                                                    # (material, mesh around the part's own origin)
        for row in meshes or ():
            m = row[1].copy(); self.meshes.append((row[0], tinted(m, row[2]) if len(row) > 2 and row[2] is not None else m))
        self.move, self.pivot, self.rot, self.axis, self.slide = move, V(pivot), np.asarray(rot, float), unit(V(axis)), V(slide)
        self.phase, self.period, self.a0, self.a1, self.d0, self.d1, self.window, self.name = float(phase), float(period), float(a0), float(a1), float(d0), float(d1), window, name
        self.path = None if path is None else np.asarray(path, float).reshape(-1, 3); self.shapes = list(shapes or ()); self.chunks = []
        if self.path is not None:
            self.way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(self.path, -1, 0) - self.path, axis=1))])
        self.bound = max([_extent(s) for s in self.shapes] + [0.0])

    def exists(self, beat):
        if not self.window:
            return True
        x = (beat + self.phase) % self.period; a, b = self.window
        return a <= x < b if a <= b else x >= a or x < b

    def _on_way(self, d):
        d = d % self.way[-1]; i = min(int(np.searchsorted(self.way, d, "right")) - 1, len(self.path) - 1); L = self.way[i + 1] - self.way[i]; u = (d - self.way[i]) / L if L > 1e-5 else 0
        return self.path[i] * (1 - u) + self.path[(i + 1) % len(self.path)] * u

    def pose(self, beat):
        """(position, 3x3 rotation) at a beat of the song."""
        b = beat + self.phase
        if self.move == "path":
            d = (b * self.d1) % self.way[-1]; f = self._on_way(d + 0.8) - self._on_way(d - 0.8); f = -f if self.d1 < 0 else f
            return self._on_way(d), look_rotation(f, (0, 0, 1) if abs(unit(f)[1]) > 0.98 else (0, 1, 0)) @ self.rot
        x = b % self.period; ang = sl = 0.0
        if self.move == "swing":
            ang = self.a1 * math.sin(2 * math.pi * x / self.period)
        elif self.move == "turn":
            ang = self.a1 * (math.floor(b) + _ease((b - math.floor(b)) / 0.35))
        elif self.move == "spin":
            ang = self.a1 * b
        elif self.move in ("strike", "hammer"):
            ang = self.a0 + (self.a1 - self.a0) * profile_of(self.move, x)
        elif self.move in ("shoot", "pump"):
            sl = self.d0 + (self.d1 - self.d0) * profile_of(self.move, x)
        return self.pivot + self.slide * sl, self.rot @ rot_axis(self.axis, ang)[:3, :3] if ang else self.rot

    def cycle(self):
        """Beats until it repeats."""
        return self.way[-1] / max(abs(self.d1), 1e-3) if self.move == "path" else 360 / max(abs(self.a1), 1e-3) if self.move in ("spin", "turn") else self.period

    def clear(self, P, r, beat):
        """Which points (n,3) are further than r from every shape at this beat."""
        ok = np.ones(len(P), bool)
        if not self.shapes or not self.exists(beat):
            return ok
        pos, R = self.pose(beat); L = (P - pos) @ R
        for s in self.shapes:
            ok &= distance(s, L) > r
        return ok


def capsule(a, b, r):
    return dict(kind="capsule", a=V(a), b=V(b), r=float(r))


def box(center, half):
    return dict(kind="box", a=V(center), b=V(half))


def disc(r, h, hub=0.0, gap=0.0):
    """A wheel in the part's xy plane: radius r, half thickness h; hub = the solid middle, gap = half angle of the open wedge at +y."""
    return dict(kind="disc", r=float(r), h=float(h), hub=float(hub), gap=float(gap))


def _extent(s):
    if s["kind"] == "capsule":
        return max(np.linalg.norm(s["a"]), np.linalg.norm(s["b"])) + s["r"]
    if s["kind"] == "box":
        return float(np.linalg.norm(np.abs(s["a"]) + s["b"]))
    return math.hypot(s["r"], s["h"])


def distance(s, p):
    if s["kind"] == "capsule":
        ab = s["b"] - s["a"]; q = ab @ ab; u = np.clip((p - s["a"]) @ ab / q, 0, 1) if q > 1e-8 else np.zeros(len(p))
        return np.linalg.norm(p - (s["a"] + u[:, None] * ab), axis=1) - s["r"]
    if s["kind"] == "box":
        q = np.abs(p - s["a"]) - s["b"]; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0)
    q = p[:, :2]; rho = np.linalg.norm(q, axis=1); d = np.where((rho > 1e-5)[:, None], q / np.maximum(rho, 1e-9)[:, None], [[0.0, 1.0]]); gs, gc = math.sin(math.radians(s["gap"])), math.cos(math.radians(s["gap"]))
    in_gap = (rho > 1e-5) & (d[:, 1] >= gc) & (s["gap"] > 0); solid = (rho <= s["hub"]) | ((rho <= s["r"]) & ~in_gap); cand = [d * s["hub"]]
    rim = d * s["r"]; rim[in_gap] = 1e6; cand.append(rim)
    for e in (-1, 1):
        edge = np.array([e * gs, gc]); cand.append(edge * np.clip(q @ edge, s["hub"], s["r"])[:, None])
    C = np.stack(cand); k = np.argmin(((q[None] - C) ** 2).sum(2), 0); c = np.where(solid[:, None], q, C[k, np.arange(len(p))]); z = np.clip(p[:, 2], -s["h"], s["h"])
    out = np.sqrt(((q - c) ** 2).sum(1) + (p[:, 2] - z) ** 2)
    return np.where(solid & (np.abs(p[:, 2]) <= s["h"]), np.abs(p[:, 2]) - s["h"], out)


# =============================================================================================== the track
class _Item(object):
    __slots__ = ("mat", "mesh", "soft", "vis", "refine", "bake")


class Mat(object):
    __slots__ = ("name", "kind", "m", "emit")


class Track(object):
    def __init__(self, slug, title, song, bpm, tagline="", far=1000.0):
        self.slug, self.title, self.song, self.bpm, self.tagline, self.far = slug, title, song, float(bpm), tagline, float(far)
        self.items, self.mats, self.lamps, self.hazards, self.movers, self.fields, self.moments = [], {}, [], [], [], [], []
        self.radii, self.golds, self.pedal_rows, self.warps, self.walls = [], [], [], [], []
        self.gate_meshes, self.gold_meshes, self.gates = None, None, None
        self.gate_colour, self.gate_dark, self.gold_colour = "16f8ff", "142c44", "ffc229"
        self.gate_spacing, self.par, self.floor_y, self.ground_y, self.cell, self.exposure = 100.0, 38.0, None, None, 96.0, 1.0; self.roof = None      # roof: how high the map counts when far scenery stands taller than the play space
        self.out = os.path.join(STAGE, slug, "forge-track-" + slug); self.shots = os.path.join(STAGE, slug, "shots")
        self.sun_dir, self.sun_e = unit(V(0.4, 0.6, 0.6)), np.zeros(3)
        self.sky_zenith, self.sky_horizon, self.sky_nadir, self.sky_light, self.floor_light = V(0.05, 0.06, 0.10), V(0.10, 0.11, 0.15), V(0.02, 0.02, 0.03), 1.0, V(0.02, 0.02, 0.03)
        self.fog_colour, self.fog_density, self.pano, self.sun_glow = V(0.10, 0.11, 0.15), 0.002, None, 0.0
        self.air_sun, self.air_ambient, self.budget = None, None, 150000
        self._t0 = time.time()

    # ------------------------------------------------------------------ line
    def pen(self, x=0.0, y=0.0, z=0.0, heading=0.0):
        return Pen(x, y, z, heading)

    def line(self, pen, round_y=16.0):
        """Take the pen's drawing as the line. round_y: metres over which vertical kinks are rounded off."""
        C = np.asarray(pen.pts, float); marks = pen.marks
        if round_y > 0:
            P, _, L, cs = resample(C); w = np.exp(-0.5 * (np.arange(-60, 61) / round_y) ** 2); w /= w.sum(); y = np.concatenate([P[-60:, 1], P[:, 1], P[:60, 1]]); y = np.convolve(y, w, "valid")
            C[:, 1] = np.interp(cs, np.arange(len(P)), y)
        self.control = C; self.P, self.T, self.length, self.control_s = resample(C); self.n = len(self.P)
        self.U = unit(V(0, 1, 0) - self.T * self.T[:, 1:2]); self.R = unit(np.cross(self.U, self.T)); self.marks = {k: float(self.control_s[i % len(C)]) for k, i in marks.items()}
        print("%s: %.0f m, %d control points; laps about %.0f s at 40 m/s, %.0f s at 46 m/s" % (self.title, self.length, len(C), self.length / 40, self.length / 46))
        for k, v in sorted(self.marks.items(), key=lambda q: q[1]):
            print("   %-18s s %5.0f" % (k, v))
        return self

    def s(self, name):
        return self.marks[name]

    def _lerp(self, A, s):
        s = np.asarray(s, float) % self.length; i = s.astype(int) % self.n; u = (s - np.floor(s))[..., None]
        return A[i] * (1 - u) + A[(i + 1) % self.n] * u

    def at(self, s):
        return self._lerp(self.P, s)

    def fwd(self, s):
        return unit(self._lerp(self.T, s))

    def up(self, s):
        f = self.fwd(s); return unit(V(0, 1, 0) - f * f[..., 1:2])

    def right(self, s):
        return unit(np.cross(self.up(s), self.fwd(s)))

    def off(self, s, lat=0.0, vert=0.0, ahead=0.0):
        """A point beside the line. Works on arrays too."""
        lat, vert, ahead = (np.asarray(q, float)[..., None] for q in (lat, vert, ahead))
        return self.at(s) + self.right(s) * lat + self.up(s) * vert + self.fwd(s) * ahead

    def frame(self, s, level=False):
        """3x3 rotation: columns right, up, forward. level=True keeps y upright (props that stand on the ground)."""
        f = self.fwd(s); f = unit(V(f[0], 0, f[2])) if level else f
        return look_rotation(f, (0, 1, 0))

    def gate_s(self):
        if self.gates is not None:
            return np.array([0.0] + [float(g) for g in self.gates if g > 1])
        n = int(round(self.length / self.gate_spacing)); return np.arange(n) * self.length / n

    def radius_at(self, s):
        s = s % self.length
        for a, b, r in self.radii:
            if (a <= s <= b) if a <= b else (s >= a or s <= b):
                return r
        return 15.0

    # ------------------------------------------------------------------ rules of the ride
    def radius(self, s0, s1, r):
        """Ring radius over a stretch: 15 in the open, 11 to 12.5 in wide halls, 10 to 10.5 in tubes (rivals fly closer together below 11)."""
        self.radii.append((s0 % self.length, s1 % self.length, float(r)))

    def wall(self, s0, s1, r=None, x0=-999.0, x1=999.0, y0=-999.0, y1=999.0):
        """Soft wall: keeps flyers inside a tube of radius r, or inside x0..x1 (lat) and y0..y1 (vert). Give one for every tunnel, floor
        and ceiling, because scenery has no collision of its own."""
        self.walls.append(dict(**{"from": round(s0 % self.length, 1), "to": round(s1 % self.length, 1)}, r=float(r or 0), x0=float(x0), x1=float(x1), y0=float(y0), y1=float(y1)))

    def gold(self, s, lat, vert, radius=7.2):
        """A gold ring off the easy line. Keep it halfway between two rings."""
        self.golds.append(dict(s=float(s % self.length), lat=float(lat), vert=float(vert), radius=float(radius)))

    def pedals(self, s, lat=0.0, vert=0.0, radius=6.0):
        """A row of effect pedals across the line."""
        self.pedal_rows.append(dict(s=float(s % self.length), lat=float(lat), vert=float(vert), radius=float(radius)))

    def warp(self, s0, s1):
        """A straight worth saving a WARP for (rivals spend theirs here)."""
        self.warps.append((s0 % self.length, s1 % self.length))

    def moment(self, s, sound="", text="", volume=0.8, at=None):
        self.moments.append(dict(s=float(s % self.length), sound=sound, text=text, volume=float(volume), **({} if at is None else dict(at=[round(float(q), 2) for q in at]))))

    def part(self, meshes, move="hold", s=None, lat=0.0, vert=0.0, pivot=None, rot=(0, 0, 0), level=False, axis=(0, 0, 1), slide=(0, 1, 0), phase=0.0, period=4.0,
             a0=0.0, a1=0.0, d0=0.0, d1=0.0, window=None, path=None, shapes=(), name="part", world=False):
        """One moving thing, built from meshes around its own origin (+z = along the track, +y = up).
        Give s/lat/vert to hang it on the line, or pivot + world=True to place it freely; rot = Euler degrees inside that frame.
        axis (part space) for swing, strike, hammer, turn, spin; slide (track frame unless world) for shoot, pump, d0..d1 metres.
        path: closed loop of world points, ridden at d1 metres a beat. window = (from, to) beats of the cycle in which it exists."""
        F = np.eye(3) if world or s is None else self.frame(s, level); p = V(pivot) if pivot is not None else V(0, 0, 0) if s is None else self.off(s, lat, vert)
        return Part(meshes, move, p, F @ rot_euler(*rot)[:3, :3], axis, F @ V(slide), phase, period, a0, a1, d0, d1, window, path, shapes, name)

    def hazard(self, name, s, parts, sound="hz_reel", reach=4.0, cue="", cue_beat=0.0, solid=False):
        """Something that hits. reach = half the length along the line its parts can occupy. solid=True: a fixed thing (a pillar, a hub)."""
        self.hazards.append(dict(name=name, s=float(s % self.length), parts=list(parts) if isinstance(parts, (list, tuple)) else [parts], sound=sound, reach=float(reach), cue=cue, cueBeat=float(cue_beat), solid=solid))

    def mover(self, part):
        """Scenery that moves on the beat and touches nobody."""
        self.movers.append(part)

    def field(self, name, at, radius, push=None, pull=0.0, sound="hz_gust", phase=0.0, period=4.0, on=4.0, meshes=()):
        """Wind, a magnet, falling water: push = m/s2 (world), or pull = m/s2 toward `at`. meshes (built around `at`) show while it blows."""
        self.fields.append(dict(name=name, sound=sound, at=V(at), radius=float(radius), push=V(push) if push is not None else V(0, 0, 0), pull=float(pull), phase=float(phase), period=float(period), on=float(on),
                                part=Part(meshes, "hold", at, np.eye(3), (0, 0, 1), (0, 0, 0), phase, period, 0, 0, 0, 0, (0, on) if on < period else None, None, (), name)))

    # ------------------------------------------------------------------ materials
    def mat(self, name, gen=None, kind="paint", tile=2.0, size=512, tint=(1, 1, 1), relief=0.55, emit=1.5, alpha=None, **params):
        """gen: a texgen name ("rusted_metal", "wood_planks", "brick", ...), a function f(size=512, **params) -> tg.out(...), or None for plain
        vertex colors. kind: "paint" = baked light, no lighting in the game (cheapest; use it for almost everything); "gloss" = baked light plus
        the game's own highlights (wet, chrome; at most two or three); "glow" = shines by itself and lights its surroundings in the bake
        (emit = how much); "beam" = see-through, vertex alpha; "cut" = texture with holes (alpha); "halo" = see-through texture."""
        q = Mat(); q.name, q.kind, q.emit = name, kind, float(emit)
        kw = dict(tile=tile, mapping="uv", size=size, tint=tuple(rgb(tint)) + (1,), unshaded=kind != "gloss", vertex_color=True)
        if kind == "beam":
            kw.update(transparency="blend", cull="off"); gen = None
        elif kind == "halo":
            kw.update(transparency="blend", cull="off")
        elif kind == "cut":
            kw.update(transparency="cutout", cull="off", alpha_cutoff=0.45)
        if gen is None:
            q.m = mf.Material(name, None, None, normal=0, **{k: v for k, v in kw.items() if k not in ("tile", "size")})
        else:
            key = self._generator(gen, relief if kind in ("paint", "gloss", "cut") else 0.0); q.m = mf.Material(name, key, params, normal=0.8 if kind == "gloss" else 0, **kw); q.m.row = self._upright(q.m.row, q.m.tile)
        self.mats[name] = q
        return q

    @staticmethod
    def _upright(row, tile):
        """The game reads a texture at v = y * S + 1 - S - offset (S = 1 / tile; R23ValleyPbr.shader), the pictures here at v = y * S. Without an offset a
        picture that does not repeat (an atlas, a poster, a label) sits 1 / tile too low in the game: an offset of -S puts it back."""
        def go(*a, **k):
            r, files = row(*a, **k); r["uvOffset"] = [0, -1.0 / tile, 0]; return r, files
        return go

    @staticmethod
    def _generator(gen, relief):
        """Registers a texture generator whose relief and cavities are painted into the color, because baked materials get no lighting."""
        fn = tg.GENERATORS[gen] if isinstance(gen, str) else gen; code = hashlib.sha1((inspect.getsource(fn) + "%.2f" % relief).encode()).hexdigest()[:8]; key = "trk_%s_%s" % (gen if isinstance(gen, str) else gen.__name__, code)
        if key not in tg.GENERATORS:
            def make(size=512, _fn=fn, _k=relief, **p):
                d = dict(_fn(size, **p))
                if _k > 0:
                    h = np.asarray(d["height"], float); slope = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * size / 512 * 2.2 + (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * size / 512 * 1.1
                    k = (1 - _k * np.clip(slope, -0.6, 0.6)) * np.clip(np.asarray(d["ao"], float), 0, 1) ** (1.2 * _k); d["albedo"] = np.clip(d["albedo"] * k[..., None], 0, 1)
                return d
            tg.GENERATORS[key] = make
        return key

    # ------------------------------------------------------------------ geometry
    def loft(self, s0, s1, profile, step=5.0, closed=True, inside=False, crease=35.0, uv=1.0, taper=None):
        """Sweeps a cross-section along the line in the track's own frame. profile: (lat, vert) points counterclockwise, or a function of s.
        inside=True: seen from within (tunnels). closed=False: an open strip (floors, walls, roofs), seen from its left-hand side when you walk
        along the points (swap the points or use inside=True for the other side). uv: texture metres per metre."""
        if s1 < s0:
            s1 += self.length
        n = max(1, int(math.ceil((s1 - s0) / step))); S = np.linspace(s0, s1, n + 1); prof = profile if callable(profile) else (lambda s, q=np.asarray(profile, float): q)
        Q = np.stack([np.asarray(prof(s), float) for s in S])
        return self._skin(np.stack([self.off(np.full(Q.shape[1], s), q[:, 0], q[:, 1]) for s, q in zip(S, Q)]), S - s0, closed, inside, crease, uv)

    def _skin(self, G, along, closed, inside, crease, uv):
        """G: rows x points x 3 world grid."""
        if closed:
            G = np.concatenate([G, G[:, :1]], 1)
        rows, k = G.shape[0], G.shape[1] - 1; E = np.linalg.norm(np.diff(G, axis=1), axis=2); round_ = np.concatenate([np.zeros((rows, 1)), np.cumsum(E, 1)], 1).mean(0)
        # Along-line texture length measured on the surface, so bends do not stretch the pattern much.
        q = unit(np.cross(G[1:, 1:] - G[:-1, :-1], G[:-1, 1:] - G[1:, :-1]))
        rn = np.zeros((rows, k, 3)); rn[:-1] += q; rn[1:] += q; rn = unit(rn); cosc = math.cos(math.radians(crease))
        P, N, U, I = [], [], [], []
        for j in range(k):
            nb = []
            for side, jj in ((0, j - 1), (1, j + 1)):
                if (jj < 0 or jj >= k) and not closed:
                    nb.append(rn[:, j]); continue
                o = rn[:, jj % k]; soft = ((o * rn[:, j]).sum(1) > cosc)[:, None]; nb.append(np.where(soft, unit(o + rn[:, j]), rn[:, j]))
            b = len(P) * rows * 2; P.append(np.stack([G[:, j], G[:, j + 1]], 1).reshape(-1, 3)); N.append(np.stack(nb, 1).reshape(-1, 3))
            U.append(np.stack([np.stack([along, np.full(rows, round_[j])], 1), np.stack([along, np.full(rows, round_[j + 1])], 1)], 1).reshape(-1, 2))
            i = np.arange(rows - 1) * 2 + b; I.append(np.concatenate([np.stack([i, i + 2, i + 1], 1), np.stack([i + 1, i + 2, i + 3], 1)]))
        m = mf.Mesh(np.concatenate(P), np.concatenate(I), np.concatenate(N), np.concatenate(U) * uv); f = m.P[m.I]; fn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])
        if (fn * m.N[m.I[:, 0]]).sum() < 0:
            m.I = m.I[:, ::-1].copy()
        # Counterclockwise profile seen along +z of a left-handed frame: normals point out; inside flips.
        c = G[:, :-1].mean(1); out = ((G[:, 0] - c) * m.N[:rows * 2:2]).sum() if closed else 1.0
        if closed and (out < 0) != bool(inside) or not closed and inside:
            m.flip()
        return compact(m)

    def put(self, mesh, s, lat=0.0, vert=0.0, ahead=0.0, rx=0.0, ry=0.0, rz=0.0, level=False, scale=None):
        """A copy of a prop (built around its origin, +z along the track) placed beside the line."""
        m = moved(mesh, rx=rx, ry=ry, rz=rz, scale=scale); M = np.eye(4); M[:3, :3] = self.frame(s, level); M[:3, 3] = self.off(s, lat, vert, ahead)
        return m.transform(M)

    def add(self, mat, mesh, tint=None, soft=False, vis=0.0, refine=True, bake=True):
        """Still scenery. soft=True: flyers may pass through it (smoke, ribbons, grass), so the clearance check ignores it.
        vis: hide beyond this many metres (small props). bake=False keeps the colors as they are."""
        for q in mesh if isinstance(mesh, (list, tuple)) else (mesh,):
            if q is None or q.nt == 0:
                continue
            it = _Item(); it.mat, it.mesh, it.soft, it.vis = mat if isinstance(mat, Mat) else self.mats[mat], q.copy(), soft or mat.kind in ("beam", "halo"), float(vis); it.refine, it.bake = refine and mat.kind in ("paint", "gloss"), bake
            if tint is not None:
                tinted(it.mesh, tint)
            self.items.append(it)

    def ring_art(self, meshes):
        """Your own ring: [(material, mesh, tint)], hole radius 15 or more around the origin in the xy plane, facing +z. Scaled to each ring's radius."""
        self.gate_meshes = [(r[0], tinted(r[1].copy(), r[2]) if len(r) > 2 and r[2] is not None else r[1].copy()) for r in meshes]

    def gold_art(self, meshes):
        """Your own gold ring: hole radius 7.2."""
        self.gold_meshes = [(r[0], tinted(r[1].copy(), r[2]) if len(r) > 2 and r[2] is not None else r[1].copy()) for r in meshes]

    # ------------------------------------------------------------------ light and air
    def lamp(self, pos, color="#ffd9a0", level=1.0, at=8.0, reach=None, aim=None, half=40.0):
        """Light in the bake: `level` = brightness it gives a surface `at` metres away. aim = point a spot looks at, half = its half angle."""
        self.lamps.append((V(pos), rgb(color), float(level) * (at * at + 1.6), float(reach or at * 4), None if aim is None else unit(V(aim) - V(pos)), float(half)))

    def sun(self, azimuth, elevation, color="#ffd0a0", level=1.0, glow=0.4):
        """Sun or moon (azimuth: degrees from north to east, where the light comes from). It also lights the racers in the game."""
        a, e = math.radians(azimuth), math.radians(elevation); self.sun_dir = V(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)); self.sun_e = rgb(color) * level; self.sun_glow = glow; self.sun_at = (azimuth, elevation, rgb(color), level)

    def sky(self, zenith, horizon, nadir, light=1.0, floor=0.03, panorama=None):
        """Sky colors, also what the bake sees through openings (times `light`). panorama: 2:1 picture file, at most 2048 x 1024."""
        self.sky_zenith, self.sky_horizon, self.sky_nadir, self.sky_light = rgb(zenith), rgb(horizon), rgb(nadir), float(light); self.floor_light = V(floor, floor, floor) if np.ndim(floor) == 0 else V(floor); self.pano = panorama

    def fog(self, color, density):
        self.fog_colour, self.fog_density = rgb(color), float(density)

    def racers_light(self, ambient_sky, ambient_side, ambient_ground, sun_level=None):
        """How the racers and gliders are lit in the game (they cannot use the bake)."""
        self.air_ambient, self.air_sun = (rgb(ambient_sky), rgb(ambient_side), rgb(ambient_ground)), sun_level

    def sky_radiance(self, d):
        y = d[:, 1:2]; return (np.where(y >= 0, self.sky_horizon + (self.sky_zenith - self.sky_horizon) * np.clip(y, 0, 1) ** 0.6, self.sky_horizon + (self.sky_nadir - self.sky_horizon) * np.clip(-y * 3, 0, 1))) * self.sky_light

    def env_light(self, N):
        """What the game's own light gives a white surface (for "gloss" materials, whose baked light is divided by it)."""
        a, b, c = self._air(); ny = N[:, 1:2]; k = np.where(ny >= 0, b * (1 - ny) + a * ny, b * (1 + ny) - c * ny); lv = self._sun_level(); col = self.sun_at[2] if hasattr(self, "sun_at") else V(1, 1, 1)
        return np.maximum(k + lv * col * np.clip(N @ self.sun_dir, 0, 1)[:, None], 0.05)

    def _air(self):
        if self.air_ambient is not None:
            return self.air_ambient
        base = V(0.34, 0.34, 0.36); return tuple(np.clip(base * w + q * 0.5, 0.05, 1.0) for w, q in ((1.0, self.sky_zenith), (0.85, self.sky_horizon), (0.55, self.sky_nadir)))

    def _sun_level(self):
        return self.air_sun if self.air_sun is not None else min(1.0, 0.35 + 0.6 * float(self.sun_e.max()))

    # ------------------------------------------------------------------ bake
    def _basis(self, N):
        a = np.where(np.abs(N[:, 1:2]) < 0.9, V(0, 1, 0)[None], V(1, 0, 0)[None]); t = unit(np.cross(a, N)); return t, np.cross(N, t)

    def _direct(self, P, N, bvh):
        O = P + N * 0.06; E = np.zeros((len(P), 3)); up = N @ self.sun_dir; f = np.flatnonzero(up > 0.01) if self.sun_e.max() > 0 else ()
        if len(f):
            t1, t2 = self._basis(self.sun_dir[None]); vis = np.zeros(len(f))
            for a, b in ((0.012, 0.0), (-0.007, 0.011), (-0.007, -0.011)):
                vis += ~bvh.occluded(O[f], np.broadcast_to(unit(self.sun_dir + a * t1[0] + b * t2[0]), (len(f), 3)), 900.0)
            E[f] += self.sun_e * (up[f] * vis / 3)[:, None]
        order = np.argsort(P[:, 0]); X = P[order, 0]
        for p, col, power, reach, aim, half in self.lamps:
            k = order[np.searchsorted(X, p[0] - reach):np.searchsorted(X, p[0] + reach)]
            if not len(k):
                continue
            v = p - O[k]; d2 = (v * v).sum(1); g = d2 < reach * reach; k, v, d2 = k[g], v[g], d2[g]; d = np.sqrt(d2); vn = v / np.maximum(d, 1e-6)[:, None]
            w = np.clip((N[k] * vn).sum(1) * 0.92 + 0.08, 0, 1) * power / (d2 + 1.6) * (1 - (d / reach) ** 4) ** 2
            if aim is not None:
                w *= smoothstep(math.cos(math.radians(half)), math.cos(math.radians(half * 0.5)), -(vn @ aim))
            g = w > 0.004; k, d, vn, w = k[g], d[g], vn[g], w[g]
            if len(k):
                E[k] += col * (w * ~bvh.occluded(O[k], vn, np.maximum(d - 0.5, 0.01)))[:, None]
        return E

    def _gather(self, P, N, n, bvh, rad, seed=0):
        t, b = self._basis(N); i = np.arange(n) + 0.5; u = i / n; ph = i * 2.399963 + seed; r = np.sqrt(u); D = np.stack([r * np.cos(ph), r * np.sin(ph), np.sqrt(1 - u)], 1); O = P + N * 0.06; out = np.zeros((len(P), 3))
        for q in D:
            d = t * q[0] + b * q[1] + N * q[2]; _, tri, _, _ = bvh.intersect(O, d, 700.0); hit = tri >= 0; out += np.where(hit[:, None], rad[np.maximum(tri, 0)], self.sky_radiance(d))
        return out / n

    def _expose(self, D, G):
        E = (D + 1.5 * G + self.floor_light) * self.exposure
        return np.where(E > 0.95, 0.95 + 0.75 * (1 - np.exp(-(np.maximum(E, 0.95) - 0.95) / 0.75)), E)

    def _bake(self):
        t0 = time.time(); solid = [it for it in self.items if it.mat.kind in ("paint", "gloss", "glow")]; lit = [it for it in self.items if it.bake and it.mat.kind in ("paint", "gloss", "cut")]
        T = np.concatenate([it.mesh.P[it.mesh.I] for it in solid]).astype(np.float32); bvh = BVH(T); A, em = [], []
        for it in solid:
            c = it.mesh.C[it.mesh.I][:, :, :3].mean(1); al = np.array(it.mat.m.mean_albedo()); g = it.mat.kind == "glow"; A.append(np.zeros((it.mesh.nt, 3)) if g else np.clip(al * c, 0, 0.9)); em.append(np.minimum(c * al, 2.0) * it.mat.emit if g else np.zeros((it.mesh.nt, 3)))
        A, em = np.concatenate(A), np.concatenate(em); C = T.mean(1).astype(float); N = unit(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).astype(float))
        key = np.round(np.concatenate([C * 0.5, N * 2], 1)).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
        D = self._direct(C[idx], N[idx], bvh); rad = em + A * (D[inv] + self.floor_light)
        for k in range(1 if FAST else 2):
            rad = em + A * (D[inv] + self._gather(C[idx], N[idx], 16, bvh, rad, k)[inv] + self.floor_light)
        self.bvh, self.rad = bvh, rad; n0 = sum(it.mesh.nt for it in self.items); self._refine([it for it in lit if it.refine], bvh)
        P = np.concatenate([it.mesh.P for it in lit]).astype(float); N = unit(np.concatenate([it.mesh.N for it in lit]).astype(float)); cut = np.concatenate([np.full(it.mesh.nv, it.mat.kind == "cut") for it in lit])
        key = np.concatenate([np.round(P * 10), np.round(N * 3)], 1).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); p, n = P[idx], N[idx]
        E = self._expose(self._direct(p, n, bvh), self._gather(p, n, 24 if FAST else 72, bvh, rad, 1))[inv]; g = np.concatenate([np.full(it.mesh.nv, it.mat.kind == "gloss") for it in lit]); E[g] /= self.env_light(N[g]); at = 0
        for it in lit:
            k = it.mesh.nv; it.mesh.C[:, :3] = (it.mesh.C[:, :3] * E[at:at + k]).astype(np.float32); at += k
        for part in self._parts():
            self._bake_part(part)
        print("  bake: %d lamps, %d light samples, %d -> %d triangles, %.0f s" % (len(self.lamps), len(idx), n0, sum(it.mesh.nt for it in self.items), time.time() - t0))

    def _parts(self):
        return [p for h in self.hazards for p in h["parts"]] + self.movers + [f["part"] for f in self.fields]

    def _bake_part(self, part):
        """A moving part gets the light of the places it passes, averaged over its cycle, so it never carries a wrong shadow round."""
        rows = [m for mat, m in part.meshes if mat.kind in ("paint", "gloss", "cut")]
        if not rows:
            return
        P = np.concatenate([m.P for m in rows]).astype(float); N = unit(np.concatenate([m.N for m in rows]).astype(float)); own = BVH(np.concatenate([m.P[m.I] for m in rows]).astype(np.float32)); ao = own.ao(P + N * 0.02, N, 24, 4.0, 3)
        key = np.concatenate([np.round(P * 10), np.round(N * 3)], 1).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); n = 10 if part.move == "path" else 1 if part.move == "hold" else 6; E = np.zeros((len(idx), 3))
        for k in range(n):
            pos, R = part.pose(part.cycle() * k / n - part.phase); p, m = P[idx] @ R.T + pos, N[idx] @ R.T; E += self._expose(self._direct(p, m, self.bvh), self._gather(p, m, 12 if FAST else 32, self.bvh, self.rad, 1)) / n
        E = (E[inv] * (0.35 + 0.65 * ao)[:, None]).astype(np.float32); at = 0
        for mat, m in part.meshes:
            if mat.kind in ("paint", "gloss", "cut"):
                e = E[at:at + m.nv]; at += m.nv; m.C[:, :3] *= np.float32(e / self.env_light(unit(m.N.astype(float))) if mat.kind == "gloss" else e)

    def _refine(self, items, bvh):
        """Splits the edges whose middle is lit differently from what their ends say: crisp pools of light where they matter most."""
        left = self.budget_total - sum(it.mesh.nt for it in self.items) if hasattr(self, "budget_total") else 90000; rounds = 2 if FAST else 3
        for q in range(rounds):
            if left < 2000 or not items:
                return
            rows = []
            for it in items:
                m = it.mesh; P, N, I = m.P.astype(float), unit(m.N.astype(float)), m.I.astype(np.int64); e = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True)
                a, b = u[:, 0], u[:, 1]; L = np.linalg.norm(P[a] - P[b], axis=1); err = np.zeros(len(u)); c = np.flatnonzero(L > 1.6); rows.append([u, inv.reshape(-1).reshape(3, -1).T, err, c, L[c], (P[a] + P[b])[c] / 2, unit((N[a] + N[b])[c])])
            nv = [it.mesh.nv for it in items]; nc = [len(r[3]) for r in rows]
            E = self._direct(np.concatenate([it.mesh.P for it in items] + [r[5] for r in rows]).astype(float), np.concatenate([unit(it.mesh.N.astype(float)) for it in items] + [r[6] for r in rows]), bvh); lum = np.minimum(E, 1.2); va, ea = 0, sum(nv)
            for it, r, v, c in zip(items, rows, nv, nc):
                Ev, Em = lum[va:va + v], lum[ea:ea + c]; va += v; ea += c; u = r[0][r[3]]; r[2][r[3]] = np.abs(Em - (Ev[u[:, 0]] + Ev[u[:, 1]]) / 2).max(1) * np.minimum(r[4], 4.0)
            every = np.sort(np.concatenate([r[2] for r in rows]))[::-1]; n = int(left / 2 / (rounds - q)); tol = max(0.12, float(every[min(n, len(every) - 1)]))
            for it, r in zip(items, rows):
                if (r[2] > tol).any():
                    k = it.mesh.nt; it.mesh = _split(it.mesh, r[0], r[1], r[2] > tol); left -= it.mesh.nt - k

    # ------------------------------------------------------------------ build
    def build(self, triangles=170000):
        """Bakes the light and writes the folder. triangles: ceiling for the whole track after light refinement."""
        self.budget_total = triangles; self._bake(); out = self.out; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
        for it in self.items:
            it.mesh = compact(it.mesh)
        sc = mf.Scene("track-" + self.slug, title=self.title, creator="speed", env="moonlit"); sc.openness = False; e = sc.env.data; az, el, col, _ = getattr(self, "sun_at", (150, 40, V(1, 1, 1), 1.0)); air = self._air(); L = lambda q: [round(float(x), 4) for x in q]  # noqa: E731
        e.update(exposure=1.0, sun=dict(azimuth=az, elevation=el, color=L(col), intensity=round(self._sun_level(), 3), shadows=False, shadowStrength=0.0), ambient=dict(mode="trilight", sky=L(air[0]), equator=L(air[1]), ground=L(air[2]), intensity=1.0),
                 fog=dict(enabled=self.fog_density > 0, color=L(self.fog_colour), density=self.fog_density), reflections=dict(intensity=0.6, probe=L(self.at(0) + V(0, 6, 0))), lights=[], lightPool=dict(max=0, distance=60))
        e["sky"] = dict(mode="gradient", zenith=L(self.sky_zenith), horizon=L(self.sky_horizon), nadir=L(self.sky_nadir), sunGlow=self.sun_glow, sunRadius=0.8, clouds=0.0, horizonHaze=0.0, hazeColor=L(self.fog_colour))
        if self.pano:
            e["sky"].update(mode="panorama", panorama=os.path.basename(self.pano), energy=1.0, yaw=0.0, sunGlow=0.0)
        for it in self.items:
            sc.add(it.mesh, it.mat.m, collide=None, shadows=False, vis_range=it.vis, float_ok=True)
        lo = np.min([it.mesh.P.min(0) for it in self.items], 0); hi = np.max([it.mesh.P.max(0) for it in self.items], 0); hi[1] = hi[1] if self.roof is None else min(hi[1], self.roof); floor = self.floor_y if self.floor_y is not None else float(min(lo[1], self.P[:, 1].min() - 60) - 20); p0, h0 = self.at(0), math.degrees(math.atan2(self.T[0][0], self.T[0][2]))
        sc.map_bounds = ([float(lo[0] - 60), floor - 60, float(lo[2] - 60)], [float(hi[0] + 60), float(hi[1] + 60), float(hi[2] + 60)]); sc.box_collider((float(p0[0]), floor - 40, float(p0[2])), (8, 1, 8)); sc.far = self.far; sc.kill_floor(floor - 50)
        sc.bounds(lo[0] - 60, lo[2] - 60, hi[0] + 60, hi[2] + 60); sc.zone(p0[0] - 20, p0[2] - 20, p0[0] + 20, p0[2] + 20); sc.warmup(p0, h0)
        for k in range(8):
            sc.spawn(self.off(k * 4.0, 0, 0), h0)
        for k in range(6):
            sc.loot(self.off(k * 6.0, 0, 0))
        extra = [q for p in self._parts() for q in p.meshes] + [(m, g) for m, g in (self.gate_meshes or []) + (self.gold_meshes or [])]
        for mat, _ in extra:
            sc.material(mat.m)
        sc.build(out, verbose=False, cell=self.cell)
        if self.pano:                                                        # after sc.build, which clears files it does not know
            shutil.copyfile(self.pano, os.path.join(out, os.path.basename(self.pano)))
        self._append(sc, out); self._ids(out); self._write(out, floor)
        man = json.load(open(os.path.join(out, "map.json"))); man.pop("mapforgeChecks", None); json.dump(man, open(os.path.join(out, "map.json"), "w"), separators=(",", ":"))
        import forge_install
        errors, warnings = forge_install.validate(out); self.errors = [q for q in errors]
        for q in errors:
            print("  ERROR:", q)
        tex = sum(mf.materials.texture_bytes(os.path.join(out, f)) for f in os.listdir(out) if f.startswith("tx_")) / 1048576.0
        self.stats = dict(chunks=man["chunks"], moving=self._moving, materials=len(man["materials"]), textures_mb=round(tex, 1), geometry_mb=round(os.path.getsize(os.path.join(out, "geometry.bytes")) / 1048576.0, 1), triangles=sum(it.mesh.nt for it in self.items) + sum(m.nt for _, m in extra))
        print("  built %s: %s, %.0f s in all" % (out, ", ".join("%s %s" % q for q in self.stats.items()), time.time() - self._t0))
        return self

    def _append(self, sc, out):
        """Moving parts, ring art and gold art go into chunks of their own at the end of geometry.bytes, built around their origin."""
        from mapforge.writer import _emit
        path = os.path.join(out, "geometry.bytes"); man = json.load(open(os.path.join(out, "map.json"))); n = man["chunks"]; self._still = n
        with open(path, "r+b") as f:
            f.seek(0, 2)

            def write(rows):
                nonlocal n
                ids, by = [], {}
                for mat, m in rows:
                    by.setdefault(id(mat.m), (mat, []))[1].append(m)
                for mat, ms in by.values():
                    m = compact(mf.concat(ms)); data = dict(P=m.P, I=m.I.astype(np.int64), N=m.N, UV=m.UV, C=m.C, S=m.P); _emit(f, sc.material(mat.m), 0, True, data, np.arange(m.nt)); ids.append(n); n += 1
                return ids
            for p in self._parts():
                p.chunks = write(p.meshes)
            self.gate_ids = write(self._ring_shade(self.gate_meshes)) if self.gate_meshes else []; self.gold_ids = write(self._ring_shade(self.gold_meshes)) if self.gold_meshes else []
            f.seek(4); f.write(struct.pack("<i", n))
        k = n - man["chunks"]; man["chunks"] = n; self._moving = k
        for name, v in (("chunkSourceLayers", 1), ("chunkBackfaceCollision", False), ("chunkCastShadows", False), ("chunkVisibilityRanges", 0.0)):
            man[name] += [v] * k
        json.dump(man, open(os.path.join(out, "map.json"), "w"), separators=(",", ":"))

    def _ring_shade(self, rows):
        out = []
        for mat, m in rows:
            m = m.copy()
            if mat.kind in ("paint", "gloss", "cut"):
                N = unit(m.N.astype(float)); e = (0.62 + 0.25 * N[:, 1] + 0.18 * np.abs(N[:, 2]))[:, None] * (0.75 + 0.25 * unit(self.sky_horizon + 0.3)[None] * 1.6); m.C[:, :3] *= np.float32(e / self.env_light(N) if mat.kind == "gloss" else e)
            out.append((mat, m))
        return out

    def _ids(self, out):
        """mapId stays forge:track-<slug>."""
        man = json.load(open(os.path.join(out, "map.json"))); assert man["mapId"] == "forge:track-" + self.slug

    def _write(self, out, floor):
        R = lambda v, k=3: [round(float(x), k) for x in np.asarray(v).reshape(-1)]  # noqa: E731

        def shape(s):
            return {k: (R(v) if isinstance(v, np.ndarray) else v) for k, v in s.items()}

        def part(p):
            d = dict(chunks=p.chunks, pivot=R(p.pivot), axis=R(p.axis, 5), slide=R(p.slide, 5), rot=R(quat_from_matrix(p.rot), 6), move=p.move, phase=p.phase, period=p.period, a0=p.a0, a1=p.a1, d0=p.d0, d1=p.d1, shapes=[shape(s) for s in p.shapes])
            if p.window:
                d["window"] = list(map(float, p.window))
            if p.path is not None:
                d["path"] = R(p.path, 2)
            return d
        L = self.length; fogc = self.fog_colour
        data = dict(version=1, slug=self.slug, title=self.title, tagline=self.tagline, song=self.song, bpm=self.bpm, gateSpacing=self.gate_spacing, par=self.par, farClip=self.far, floorY=round(floor, 1), raceGold=round(3 * L / 50.5, 1),
                    medals=dict(bronze=round(L / 42.0, 1), silver=round(L / 48.0, 1), gold=round(L / 54.0, 1)), line=R(self.control), radius=[{"from": round(a, 1), "to": round(b, 1), "r": r} for a, b, r in self.radii],
                    golds=self.golds, pedals=self.pedal_rows, warps=[{"from": round(a, 1), "to": round(b, 1), "r": 0} for a, b in self.warps], walls=self.walls, moments=self.moments,
                    hazards=[dict(name=h["name"], sound=h["sound"], cue=h["cue"], cueBeat=h["cueBeat"], s=round(h["s"], 1), reach=h["reach"], parts=[part(p) for p in h["parts"]]) for h in self.hazards],
                    movers=[part(p) for p in self.movers], fields=[dict(name=f["name"], sound=f["sound"], at=R(f["at"]), push=R(f["push"]), pull=f["pull"], radius=f["radius"], phase=f["phase"], period=f["period"], on=f["on"], chunks=f["part"].chunks) for f in self.fields],
                    gateColour=self.gate_colour.lstrip("#"), gateDark=self.gate_dark.lstrip("#"), goldColour=self.gold_colour.lstrip("#"), mist=R(fogc), skyColour=R(self.sky_zenith), sun=R(self.sun_dir), mistNear=20.0, mistFar=round(min(self.far, 1.6 / max(self.fog_density, 1e-4)), 0))
        if self.ground_y is not None:
            data["groundY"] = float(self.ground_y)
        if self.gates is not None:
            data["gates"] = [round(float(g), 1) for g in self.gate_s()]
        if self.gate_ids:
            data["gateChunks"] = self.gate_ids
        if self.gold_ids:
            data["goldChunks"] = self.gold_ids
        json.dump(data, open(os.path.join(out, "track.json"), "w"), separators=(",", ":"))

    def install(self, force=False):
        """Seals the folder and copies it to StreamingAssets/PlayableR23/Tracks/<slug>/ (keeps the .meta files that are there)."""
        import forge_install
        if self.errors and not force:
            raise SystemExit("not installed: fix the errors above")
        forge_install.seal(self.out); dst = os.path.join(TRACKS, self.slug); os.makedirs(dst, exist_ok=True); keep = set(os.listdir(self.out))
        for f in os.listdir(dst):
            if (f[:-5] if f.endswith(".meta") else f) not in keep:
                os.remove(os.path.join(dst, f))
        for f in keep:
            shutil.copyfile(os.path.join(self.out, f), os.path.join(dst, f + ".tmp")); os.replace(os.path.join(dst, f + ".tmp"), os.path.join(dst, f))
        for p in [TRACKS, dst] + [os.path.join(dst, f) for f in sorted(keep)]:
            meta = p + ".meta"
            if not os.path.exists(meta):
                g = hashlib.md5(("warp-speed-track:" + os.path.relpath(p, GAME)).encode()).hexdigest(); open(meta, "w").write("fileFormatVersion: 2\nguid: %s\n%sDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n" % (g, "folderAsset: yes\n" if os.path.isdir(p) else ""))
        print("  installed", dst)
        return dst

    # ------------------------------------------------------------------ checks
    def check(self):
        """Every rule a track must keep. Prints what is wrong; returns True when nothing is."""
        bad, L = [], self.length; say = lambda s: bad.append(s)  # noqa: E731
        a, b = self.T[(np.arange(self.n) - 8) % self.n], self.T[(np.arange(self.n) + 8) % self.n]; ang = np.arccos(np.clip((a * b).sum(1), -1, 1)); rad = 16 / np.maximum(ang, 1e-5); pitch = np.degrees(np.arcsin(np.clip(self.T[:, 1], -1, 1)))
        for i in _runs(rad < 44):
            say("bend tighter than 44 m at s %d to %d (radius %.0f m)" % (i[0], i[1], rad[i[0]:i[1] + 1].min()))
        for i in _runs(np.abs(pitch) > 60):
            say("steeper than 60 degrees at s %d to %d (%.0f)" % (i[0], i[1], np.abs(pitch[i[0]:i[1] + 1]).max()))
        if not 2700 <= L <= 4600:
            say("length %.0f m; aim for 3200 to 4300" % L)
        q = np.arange(0, self.n, 4); P = self.P[q]; near = []
        for i, s in enumerate(q):
            gap = np.abs(q - s); gap = np.minimum(gap, L - gap); d = np.linalg.norm(P - P[i], axis=1); d[gap < 140] = 1e9; near.append(d.min())
        near = np.array(near)
        for i in _runs(near < 30):
            say("the line comes within %.0f m of itself at s %d to %d" % (near[i[0]:i[1] + 1].min(), q[i[0]], q[i[1]]))
        tail = np.degrees(np.arccos(np.clip(self.T[(np.arange(-170, 0)) % self.n] @ self.T[0], -1, 1))).max()
        if tail > 14:
            say("the last 170 m before the lap line bend by %.0f degrees; keep an open straight final" % tail)
        G = self.gate_s(); gap = np.diff(np.append(G, L))
        if gap.min() < 55 or gap.max() > 260:
            say("ring spacing %.0f to %.0f m" % (gap.min(), gap.max()))
        clr = self._clearance(); S = np.arange(0, L, 3.0); lane = np.array([8.0 if self.radius_at(s) < 11 else 10.5 for s in S]); ring = np.array([self.radius_at(s) for s in S]); worst = clr.min(1)
        for i in _runs(clr[:, :].min(1) < 7.0):
            say("scenery within %.1f m of the line at s %d to %d" % (worst[i[0]:i[1] + 1].min(), S[i[0]], S[i[1]]))
        side = np.minimum(clr[:, 0], clr[:, clr.shape[1] // 2])
        for i in _runs(side < lane):
            say("rivals fly %.1f m to each side here, scenery stands at %.1f m: s %d to %d" % (lane[i[0]] - 1.5, side[i[0]:i[1] + 1].min(), S[i[0]], S[i[1]]))
        for g in G:
            i = int(round(g / 3)) % len(S); c = clr[i].min()
            if c < ring[i] + 0.9:
                say("the ring at s %.0f (radius %.1f) is cut by scenery at %.1f m" % (g, ring[i], c))
        walled = self._walled(S); enclosed = (clr < 45).mean(1) > 0.7
        for i in _runs(enclosed & ~walled):
            if S[i[1]] - S[i[0]] > 12:
                say("tunnel without a soft wall at s %d to %d (t.wall)" % (S[i[0]], S[i[1]]))
        self._check_walls(S, clr, say); self._check_hazards(G, say); self._check_view(say)
        for g in self.golds:
            d = min(abs((g["s"] - x + L / 2) % L - L / 2) for x in G); c = self.off(g["s"], g["lat"], g["vert"]); t = self._around(c[None], self.frame(g["s"])[None])[0].min(); off = math.hypot(g["lat"], g["vert"])
            if d < 25:
                say("gold at s %.0f is %.0f m from a ring; put it halfway between two" % (g["s"], d))
            if t < g["radius"] + 0.6:
                say("gold at s %.0f touches scenery (%.1f m)" % (g["s"], t))
            if off < 6 or off > 26:
                say("gold at s %.0f sits %.0f m off the line; 8 to 24 m makes it a choice" % (g["s"], off))
        if not 3 <= len(self.golds) <= 8:
            say("%d gold rings; 4 to 6 is right" % len(self.golds))
        if not 4 <= len(self.pedal_rows) <= 7:
            say("%d pedal rows; 5 or 6 is right" % len(self.pedal_rows))
        for r in self.pedal_rows:
            if min(abs((r["s"] - x + L / 2) % L - L / 2) for x in G) < 12:
                say("pedal row at s %.0f sits in a ring" % r["s"])
        if not self.warps:
            say("no straight worth a WARP (t.warp)")
        for a0, b0 in self.warps:
            if (b0 - a0) % L < 150:
                say("WARP straight at s %.0f is only %.0f m" % (a0, (b0 - a0) % L))
        if len(self.moments) < 3:
            say("%d moments; give at least three" % len(self.moments))
        st = getattr(self, "stats", None)
        if st:
            for k, top in (("materials", 24), ("textures_mb", 64), ("geometry_mb", 16)):
                if st[k] > top:
                    say("%s %s, limit %s" % (k, st[k], top))
        print("  line: tightest bend %.0f m, steepest %.0f degrees, closest to itself %.0f m; clearance %.1f m at worst; %d rings, %d hazards, %d gold, %d pedal rows" % (rad.min(), np.abs(pitch).max(), near.min(), worst.min(), len(G), len(self.hazards), len(self.golds), len(self.pedal_rows)))
        print("  CHECK %s" % ("CLEAN" if not bad else "%d to fix:\n    " % len(bad) + "\n    ".join(bad)))
        return not bad

    def _solid_bvh(self):
        if getattr(self, "_sb", None) is None:
            self._sb = BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in self.items if not it.soft]).astype(np.float32))
        return self._sb

    def _around(self, C, F, rays=24):
        """Free distance around each center in its cross plane, starting to the right, counterclockwise."""
        a = np.arange(rays) * 2 * math.pi / rays; D = F[:, None, :, 0] * np.cos(a)[None, :, None] + F[:, None, :, 1] * np.sin(a)[None, :, None]; O = np.repeat(C, rays, 0); t, tri, _, _ = self._solid_bvh().intersect(O, D.reshape(-1, 3), 80.0)
        return np.where(tri >= 0, t, 80.0).reshape(len(C), rays)

    def _clearance(self):
        S = np.arange(0, self.length, 3.0); F = np.stack([self.right(S), self.up(S), self.fwd(S)], 2); c = self._around(self.at(S), F); t, tri, _, _ = self._solid_bvh().intersect(self.at(S), self.fwd(S), 3.2)
        c[tri >= 0] = 0.0                                                    # something stands square across the line
        return c

    def _wall_at(self, s):
        for w in self.walls:
            a, b = w["from"], w["to"]
            if (a <= s <= b) if a <= b else (s >= a or s <= b):
                return w
        return None

    def _walled(self, S):
        return np.array([self._wall_at(s % self.length) is not None for s in S])

    def _check_walls(self, S, clr, say):
        """Soft walls must sit at the art: not beyond it (you would fly through the picture) and not well short of it."""
        a = np.arange(clr.shape[1]) * 2 * math.pi / clr.shape[1]; beyond = np.zeros(len(S)); tight = np.full(len(S), 99.0)
        for i, s in enumerate(S):
            w = self._wall_at(s)
            if w is None:
                continue
            if w["r"] > 0:
                d = np.full(len(a), w["r"])
            else:
                with np.errstate(divide="ignore"):
                    d = np.minimum(np.where(np.cos(a) > 1e-6, w["x1"] / np.cos(a), np.where(np.cos(a) < -1e-6, w["x0"] / np.cos(a), 1e9)), np.where(np.sin(a) > 1e-6, w["y1"] / np.sin(a), np.where(np.sin(a) < -1e-6, w["y0"] / np.sin(a), 1e9)))
            open_ = d < 70; beyond[i] = np.max((d - clr[i])[open_]) if open_.any() else 0; tight[i] = d.min()
        for i in _runs(beyond > 2.5):
            say("soft wall lies %.1f m behind the scenery at s %d to %d" % (beyond[i[0]:i[1] + 1].max(), S[i[0]], S[i[1]]))
        for i in _runs(tight < 8.5):
            say("soft wall only %.1f m from the line at s %d to %d" % (tight[i[0]:i[1] + 1].min(), S[i[0]], S[i[1]]))

    def _check_hazards(self, G, say):
        L = self.length; moving = [h for h in self.hazards if not h["solid"]]; ss = sorted(h["s"] for h in moving); beat = 60 / self.bpm
        if not 7 <= len(moving) <= 18:
            say("%d moving hazards; 9 to 14 is right" % len(moving))
        for i in range(len(ss)):
            if len(ss) > 2 and (ss[(i + 2) % len(ss)] - ss[i]) % L < 260:
                say("three hazards within 260 m after s %.0f" % ss[i])
        rows = []
        for h in self.hazards:
            s, reach = h["s"], h["reach"]; d = min(abs((s - g + L / 2) % L - L / 2) for g in G) - reach; r = self.radius_at(s); hole = 3.0 if r < 11 else 3.5; tag = "%s at s %.0f" % (h["name"], s)
            if d < 12 and not h["solid"]:
                say("%s: only %.0f m to a ring" % (tag, d))
            if s < G[min(3, len(G) - 1)] and not h["solid"]:
                say("%s: before the fourth ring" % tag)
            for g in self.golds:
                if abs((s - g["s"] + L / 2) % L - L / 2) - reach < 12:
                    say("%s: too close to the gold at s %.0f" % (tag, g["s"]))
            span = max(p.cycle() for p in h["parts"]); span = span if any(p.move == "path" for p in h["parts"]) else min(span * 2, 64); beats = np.arange(0, span, max(1 / 12, span / 400)); planes = np.linspace(s - reach, s + reach, max(3, int(2 * reach / 3) + 1)); w_open = w_hole = 1.0
            u = np.arange(-r, r + 0.01, 1.5); X, Y = (q.reshape(-1) for q in np.meshgrid(u, u)); k = X ** 2 + Y ** 2 <= r * r; X, Y = X[k], Y[k]; inner = X ** 2 + Y ** 2 <= (r - hole) ** 2
            for sp in planes:
                P = self.off(np.full(len(X), sp), X, Y); o = hh = 0
                for b in beats:
                    ok = np.ones(len(P), bool)
                    for p in h["parts"]:
                        ok &= p.clear(P, 0.6, b)
                    if ok.all():
                        o += 1; hh += 1; continue
                    q = P[inner]; ok = np.ones(len(q), bool)
                    for p in h["parts"]:
                        ok &= p.clear(q, hole, b)
                    hh += ok.any()
                w_open, w_hole = min(w_open, o / len(beats)), min(w_hole, hh / len(beats))
            fair = w_open >= 0.5 or w_hole >= 0.995; hits = 0; tries = 40
            for t in range(tries):
                x = np.arange(-reach - 3, reach + 3, 0.7); P = self.at(s + x); b0 = span * t / tries; hits += any(not p.clear(P[i:i + 1], 0.65, b0 + (x[i] - x[0]) / 46 / beat).all() for p in h["parts"] for i in range(len(x)))
            blocked = self._blind(h); rows.append("    %-16s s %5.0f  open %3.0f%%  %d m gap %3.0f%% of the time  a blind pilot is hit %3.0f%%  seen from %.0f m%s" % (h["name"], s, w_open * 100, hole * 2, w_hole * 100, 100 * hits / tries, blocked, "" if fair else "   UNFAIR"))
            if not fair:
                say("%s: no %.0f m gap stays open (%.0f%% of the time)" % (tag, hole * 2, w_hole * 100))
            if hits == 0 and not h["solid"]:
                say("%s: never touches the middle of the line; it stops nobody" % tag)
            if blocked < 55:
                say("%s: first seen from %.0f m; make it visible from 60 m or more" % (tag, blocked))
        print("  hazards:\n" + "\n".join(rows))

    def _blind(self, h):
        """From how far back along the line the obstacle can be seen."""
        c = [self.off(h["s"], x, y) for x, y in ((0, 0), (5, 0), (-5, 0), (0, 5), (0, -5))]
        for back in (150, 120, 100, 90, 80, 70, 60, 50, 40, 30, 20):
            e = self.off(h["s"] - back, 0, 0.6); v = np.array([q - e for q in c]); d = np.linalg.norm(v, axis=1)
            if (~self._solid_bvh().occluded(np.repeat(e[None], 5, 0), v / d[:, None], d - 3)).sum() >= 3:
                return float(back)
        return 0.0

    def _chunk_boxes(self):
        from mapforge.mapdata import MapData
        md = MapData(self.out); return np.array([q["lo"] for q in md.chunk_info[:self._still]]), np.array([q["hi"] for q in md.chunk_info[:self._still]]), np.array([q["nt"] for q in md.chunk_info[:self._still]]), np.array([q["range"] for q in md.chunk_info[:self._still]])

    def _check_view(self, say):
        if not hasattr(self, "stats"):
            return
        lo, hi, nt, rng = self._chunk_boxes(); C = np.stack([np.where(np.array(k), hi, lo) for k in np.ndindex(2, 2, 2)], 1); worst = (0, 0, 0); most = (0, 0, 0)
        for s in np.arange(0, self.length, 25.0):
            e = self.off(s, 0, 0.8); R = self.frame(s); q = (C - e) @ R; far = np.linalg.norm(np.clip(e, lo, hi) - e, axis=1); vis = (q[:, :, 2] > 0).any(1) & (far < self.far) & ((rng <= 0) | (far < rng))
            for a, sg in ((0, 1), (0, -1), (1, 1), (1, -1)):
                vis &= (q[:, :, a] * sg < q[:, :, 2] * 1.35 + 0.1).any(1)
            d, t = int(vis.sum()), int(nt[vis].sum()); worst = max(worst, (d, t, s)); most = max(most, (t, d, s))
        print("  in view at worst: %d draw calls (s %.0f), %d triangles (s %.0f), without movers, rings and racers" % (worst[0], worst[2], most[0], most[2]))
        if worst[0] > 110:
            say("%d draw calls in view at s %.0f, limit 110 (fewer materials there, or a bigger t.cell)" % (worst[0], worst[2]))
        if most[0] > 150000:
            say("%d triangles in view at s %.0f, limit 150000" % (most[0], most[2]))

    # ------------------------------------------------------------------ pictures
    def look(self):
        if getattr(self, "_look", None) is None:
            self._look = Look(self)
        return self._look

    def fly(self, count=24, speed=46.0, first=0.0, last=None, W=960, H=600, fov=76.0, ss=None, prefix="fly", columns=4):
        """Pictures from the pilot's eye along the line, plus a contact sheet. Open the single pictures too: a sheet hides faults."""
        from PIL import Image, ImageDraw
        os.makedirs(self.shots, exist_ok=True); last = self.length if last is None else last; tiles = []
        for k in range(count):
            s = first + (last - first) * k / count; im = self.shot("%s-%02d" % (prefix, k), self.off(s, 0, 0.9), self.at(s + 28), fov, s / speed, W, H, ss); im = im.resize((640, 640 * H // W), Image.LANCZOS); d = ImageDraw.Draw(im); d.rectangle([0, 0, 92, 15], fill=(0, 0, 0)); d.text((4, 2), "%02d  s %.0f" % (k, s), fill=(255, 255, 0)); tiles.append(im)
        w, h = tiles[0].size; rows = (len(tiles) + columns - 1) // columns; sheet = Image.new("RGB", (w * columns, h * rows))
        for k, im in enumerate(tiles):
            sheet.paste(im, (k % columns * w, k // columns * h))
        path = os.path.join(self.shots, prefix + "-sheet.jpg"); sheet.save(path, quality=90); print("  pictures:", path)
        return path

    def shot(self, name, eye, look, fov=76.0, t=0.0, W=1280, H=800, ss=None):
        """One picture at race time t (moving parts and rings where they are then)."""
        from PIL import Image
        os.makedirs(self.shots, exist_ok=True); ss = ss or (1 if FAST else 2); c = self.look().render(dict(position=[float(q) for q in eye], lookAt=[float(q) for q in look], fov=fov), W, H, t, ss)
        im = Image.fromarray((c * 255 + 0.5).astype(np.uint8)); im.save(os.path.join(self.shots, name + ".png"))
        return im

    def overview(self, W=1400, H=1000):
        """The whole track from above and from two sides."""
        c = (self.P.min(0) + self.P.max(0)) / 2; r = np.linalg.norm(self.P.max(0) - self.P.min(0)) / 2
        for n, d in (("over-top", (0.01, 1.9, -0.2)), ("over-south", (0.4, 0.85, -1.5)), ("over-east", (1.5, 0.85, 0.5))):
            self.shot(n, c + V(d) * r, c, 50, 0.0, W, H)

    def plan(self, path=None):
        """The line from above and its height, with the marks, rings, gold and hazards: check this before any art."""
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        f, (a, b) = plt.subplots(2, 1, figsize=(13, 15), gridspec_kw=dict(height_ratios=[4, 1])); p = a.scatter(self.P[:, 0], self.P[:, 2], c=self.P[:, 1], s=5, cmap="viridis"); f.colorbar(p, ax=a, label="height (m)"); a.set_aspect("equal"); a.grid(alpha=0.3)
        G = self.gate_s(); g = self.at(G); a.scatter(g[:, 0], g[:, 2], s=40, facecolors="none", edgecolors="k"); S = np.arange(self.n); b.plot(S, self.P[:, 1]); b.grid(alpha=0.3); b.set_xlabel("s (m)"); b.set_ylabel("height (m)")
        for s, y, c in [(h["s"], (0, 0), "r") for h in self.hazards] + [(q["s"], (q["lat"], q["vert"]), "goldenrod") for q in self.golds]:
            w = self.off(s, *y); a.scatter([w[0]], [w[2]], s=60, c=c); b.axvline(s, color=c, alpha=0.5)
        for k, v in self.marks.items():
            w = self.at(v); a.annotate("%s %.0f" % (k, v), (w[0], w[2]), fontsize=9); b.annotate(k, (v, w[1]), fontsize=8, rotation=60)
        os.makedirs(self.shots, exist_ok=True); path = path or os.path.join(self.shots, "plan.png"); f.tight_layout(); f.savefig(path, dpi=75); plt.close(f); print("  plan:", path)
        return path


def _runs(mask):
    k = np.flatnonzero(mask)
    if not len(k):
        return []
    cut = np.flatnonzero(np.diff(k) > 1); a = np.concatenate([[k[0]], k[cut + 1]]); b = np.concatenate([k[cut], [k[-1]]])
    return list(zip(a.tolist(), b.tolist()))


def _split(m, u, inv, sel):
    """Splits the chosen edges of an indexed mesh (every triangle that shares one is split with it, so no cracks inside the mesh)."""
    P, N, UV, C = (np.asarray(q, float) for q in (m.P, m.N, m.UV, m.C)); I = m.I.astype(np.int64); a, b = u[sel, 0], u[sel, 1]; new = np.full(len(u), -1); new[sel] = len(P) + np.arange(int(sel.sum()))
    P, N, UV, C = (np.concatenate([q, w]) for q, w in ((P, (P[a] + P[b]) / 2), (N, unit(N[a] + N[b])), (UV, (UV[a] + UV[b]) / 2), (C, (C[a] + C[b]) / 2))); k = new[inv]; cnt = (k >= 0).sum(1); out = [I[cnt == 0]]
    for r in range(3):
        i0, i1, i2 = I[:, r], I[:, (r + 1) % 3], I[:, (r + 2) % 3]; k0, k1, k2 = k[:, r], k[:, (r + 1) % 3], k[:, (r + 2) % 3]
        g = (cnt == 1) & (k0 >= 0); out += [np.stack([i0[g], k0[g], i2[g]], 1), np.stack([k0[g], i1[g], i2[g]], 1)]
        g = (cnt == 2) & (k2 < 0); out += [np.stack([k0[g], i1[g], k1[g]], 1), np.stack([i0[g], k0[g], k1[g]], 1), np.stack([i0[g], k1[g], i2[g]], 1)]
    g = cnt == 3; i0, i1, i2 = I[g].T; k0, k1, k2 = k[g].T; out += [np.stack([i0, k0, k2], 1), np.stack([k0, i1, k1], 1), np.stack([k2, k1, i2], 1), np.stack([k0, k1, k2], 1)]
    r = mf.Mesh(P, np.concatenate(out), N, UV); r.C[:] = np.float32(C)
    return r


# =============================================================================================== the renderer
class Look(object):
    """Draws the built folder the way the headset does: unlit baked colors, textures with mip levels, cutouts, blended beams, fog."""

    def __init__(self, t):
        from PIL import Image
        self.t = t; self.man = json.load(open(os.path.join(t.out, "map.json"))); self.rows = self.man["materials"]; self.chunks = self._read(os.path.join(t.out, "geometry.bytes")); self.tex = {}
        for r in self.rows:
            if r["color"] and r["color"] not in self.tex:
                a = np.asarray(Image.open(os.path.join(t.out, r["color"])).convert("RGBA"), np.float32) / 255.0; mips = [a]
                while min(mips[-1].shape[:2]) > 4:
                    q = mips[-1]; mips.append((q[::2, ::2] + q[1::2, ::2] + q[::2, 1::2] + q[1::2, 1::2]) / 4)
                self.tex[r["color"]] = mips
        self.pano = None if not t.pano else np.asarray(Image.open(t.pano).convert("RGB"), np.float32) / 255.0
        self.still = self._sets(range(t._still), None)

    @staticmethod
    def _read(path):
        data = open(path, "rb").read(); n = struct.unpack_from("<i", data, 4)[0]; at, out = 8, []
        for _ in range(n):
            mat, _f, vis, nv, ni = struct.unpack_from("<5i", data, at); at += 20; A = np.frombuffer(data, np.float32, nv * 18, at).reshape(nv, 18); at += nv * 72; I = np.frombuffer(data, np.int32, ni, at).reshape(-1, 3); at += ni * 4; out.append((mat, bool(vis), A, I))
        return out

    def _sets(self, ids, poses):
        """(opaque, blended) geometry: arrays plus a ray structure each. poses: per chunk a list of (position, rotation, scale)."""
        out = []
        for want in (False, True):
            P, N, U, C, I, M, off = [], [], [], [], [], [], 0
            for c in ids:
                mat, vis, A, tri = self.chunks[c]
                if not vis or (self.rows[mat]["transparency"] == 1) != want:
                    continue
                for pos, R, k in (poses[c] if poses is not None else [(np.zeros(3), None, 1.0)]):
                    P.append(A[:, 0:3] if R is None else A[:, 0:3] * k @ np.float32(R).T + np.float32(pos)); N.append(A[:, 3:6] if R is None else A[:, 3:6] @ np.float32(R).T); U.append(A[:, 6:8]); C.append(A[:, 8:12]); I.append(tri + off); M.append(np.full(len(tri), mat)); off += len(A)
            if not P:
                out.append(None); continue
            P, I = np.concatenate(P), np.concatenate(I); out.append(dict(P=P, N=np.concatenate(N), U=np.concatenate(U), C=np.concatenate(C), I=I, M=np.concatenate(M), b=BVH(P[I])))
        return out

    def _moving(self, time_):
        t = self.t; beat = (time_ - 30 / t.bpm) * t.bpm / 60; poses = {}
        for p in t._parts():
            if p.exists(beat):
                pos, R = p.pose(beat)
                for c in p.chunks:
                    poses.setdefault(c, []).append((pos, R, 1.0))
        for c in t.gate_ids:
            poses[c] = [(t.at(g), t.frame(g), t.radius_at(g) / 15.0) for g in t.gate_s()]
        for c in t.gold_ids:
            poses[c] = [(t.off(g["s"], g["lat"], g["vert"]), t.frame(g["s"]), 1.0) for g in t.golds]
        return self._sets(list(poses), poses) if poses else [None, None]

    def sky(self, d):
        if self.pano is not None:
            H, W = self.pano.shape[:2]; u = (np.arctan2(d[:, 0], d[:, 2]) % (2 * np.pi)) / (2 * np.pi) * W; v = (0.5 - np.arcsin(np.clip(d[:, 1], -1, 1)) / np.pi) * H; return self.pano[np.clip(v.astype(int), 0, H - 1), u.astype(int) % W].astype(float)
        t = self.t; y = d[:, 1:2]; up = smoothstep(0, 0.55, y) ** 0.8; dn = smoothstep(0, 0.25, -y); c = np.where(y >= 0, t.sky_horizon * (1 - up) + t.sky_zenith * up, t.sky_horizon * (1 - dn) + t.sky_nadir * dn); sd = np.clip(d @ t.sun_dir, 0, 1)[:, None]
        return c + t.sun_glow * (sd ** 600 * 4 + sd ** 12 * 0.25) * (t.sun_at[2] if hasattr(t, "sun_at") else 0)

    def sample(self, name, uv, lod):
        """Bilinear texture lookup in the mip level that fits the pixel footprint (lod = footprint in texture repeats)."""
        mips = self.tex[name]; lv = np.clip(np.round(np.log2(np.maximum(lod * mips[0].shape[0], 1e-3))), 0, len(mips) - 1).astype(int); out = np.zeros((len(uv), 4))
        for k in np.unique(lv):
            g = lv == k; m = mips[k]; H, W = m.shape[:2]; x = np.mod(uv[g, 0], 1) * W - 0.5; y = np.mod(1 - uv[g, 1], 1) * H - 0.5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]
            out[g] = (m[y0 % H, x0 % W] * (1 - fx) + m[y0 % H, (x0 + 1) % W] * fx) * (1 - fy) + (m[(y0 + 1) % H, x0 % W] * (1 - fx) + m[(y0 + 1) % H, (x0 + 1) % W] * fx) * fy
        return out

    def _surface(self, S, tri, bu, bv, d, dist, px):
        I = S["I"][tri]; w = np.stack([1 - bu - bv, bu, bv], 1)[:, :, None]; mix = lambda A: (A[I] * w).sum(1)  # noqa: E731
        N, uv, vc, mt = unit(mix(S["N"])), mix(S["U"]), mix(S["C"]), S["M"][tri]; f = S["P"][I]; fn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); back = (fn * d).sum(1) > 0; c = np.zeros((len(tri), 4))
        for k in np.unique(mt):
            r = self.rows[k]; g = np.flatnonzero(mt == k); sc = r["uvScale"][0]; a = np.ones((len(g), 4)) * np.array(r["tint"]); cosv = np.maximum(np.abs((N[g] * d[g]).sum(1)), 0.15)
            if r["color"]:
                a = a * self.sample(r["color"], uv[g] * sc, dist[g] * px * sc / cosv ** 0.5)
            a = a * vc[g]
            if not r["unshaded"]:
                n = N[g]; h = unit(self.t.sun_dir[None] - d[g]); a[:, :3] = a[:, :3] * self.t.env_light(n) + (np.clip((n * h).sum(1), 0, 1) ** 40 * 0.35)[:, None] * self.t.sun_e
            if r["cull"] != 2:
                a[back[g], :3] = (1.0, 0.0, 1.0)                               # magenta: the back of a one-sided surface, invisible in the game
            c[g] = a
        return c, mt

    def render(self, shot, W, H, time_=0.0, ss=2):
        from mapforge import preview as pv
        o, d = pv.make_rays(shot, W * ss, H * ss); o, d = np.array(o, float), np.array(d, float); px = 2 * math.tan(math.radians(shot["fov"] / 2)) / (H * ss); mv = self._moving(time_); out = np.concatenate([self._shade(o[k:k + 400000], d[k:k + 400000], px, mv) for k in range(0, len(d), 400000)])
        return np.clip(out, 0, 1).reshape(H, ss, W, ss, 3).mean((1, 3))

    def _shade(self, o, d, px, mv):
        t = self.t; n = len(d); col = self.sky(d); far = np.full(n, 1e9); layers = []
        for S in (self.still[0], mv[0]):
            if S is None:
                continue
            live = np.arange(n); base = np.zeros(n)
            for _ in range(5):
                h, tri, bu, bv = S["b"].intersect(o[live] + d[live] * base[live, None], d[live], t.far); g = (tri >= 0) & (base[live] + h < far[live])
                if not g.any():
                    break
                q = live[g]; dist = base[q] + h[g]; c, mt = self._surface(S, tri[g], bu[g], bv[g], d[q], dist, px); cut = np.array([self.rows[k]["alphaCutoff"] if self.rows[k]["transparency"] == 2 else -1 for k in range(len(self.rows))])[mt]; keep = c[:, 3] > cut
                f = np.exp(-t.fog_density * dist)[:, None]; col[q[keep]] = (np.clip(c[:, :3], 0, 1) * f + t.fog_colour * (1 - f))[keep]; far[q[keep]] = dist[keep]; live = q[~keep]; base[live] = dist[~keep] + 0.03
                if not len(live):
                    break
        for S in (self.still[1], mv[1]):
            if S is None:
                continue
            live = np.arange(n); base = np.zeros(n)
            for _ in range(8):
                h, tri, bu, bv = S["b"].intersect(o[live] + d[live] * base[live, None], d[live], t.far); g = (tri >= 0) & (base[live] + h < far[live])
                if not g.any():
                    break
                q = live[g]; dist = base[q] + h[g]; c, _mt = self._surface(S, tri[g], bu[g], bv[g], d[q], dist, px); f = np.exp(-t.fog_density * dist)[:, None]; full = np.zeros((n, 4)); full[q, :3] = np.clip(c[:, :3], 0, 1) * f + t.fog_colour * (1 - f); full[q, 3] = np.clip(c[:, 3], 0, 1); layers.append(full.astype(np.float32)); base[q] = dist + 0.02; live = q
        for c in reversed(layers):
            col = col * (1 - c[:, 3:4]) + c[:, :3] * c[:, 3:4]
        return col


# =============================================================================================== little helpers every track wants
def ring_pipe(r, thick, sides=48, seg=6):
    """A pipe bent into a ring in the xy plane, facing z."""
    m = mf.torus(r, thick, sides, seg)
    return m.rotate(90, 0, 0) if np.abs(m.P[:, 1]).max() < r * 0.5 else m


def glow_card(w, h):
    """An upright quad facing -z (toward an oncoming pilot), for halos and signs."""
    return mf.Mesh([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 2, 1), (0, 3, 2)], [(0, 0, -1)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)])


def fade(m, axis=1, a0=1.0, a1=0.0, lo=None, hi=None):
    """Vertex alpha from a0 at the low end to a1 at the high end (beams, light shafts)."""
    q = m.P[:, axis]; lo = q.min() if lo is None else lo; hi = q.max() if hi is None else hi; m.C[:, 3] = np.float32(a0 + (a1 - a0) * np.clip((q - lo) / max(hi - lo, 1e-6), 0, 1))
    return m


def beam(a, b, r0, r1, sides=10, alpha=0.25):
    """A light shaft from a to b: an open cone whose alpha fades out toward b. Use it with a "beam" material."""
    a, b = V(a), V(b); f = unit(b - a); R = look_rotation(f, (0, 1, 0) if abs(f[1]) < 0.95 else (1, 0, 0)); q = np.arange(sides) * 2 * math.pi / sides; c = np.stack([np.cos(q), np.sin(q), 0 * q], 1); P = np.concatenate([a + (c * r0) @ R.T, b + (c * r1) @ R.T]); i = np.arange(sides); j = (i + 1) % sides
    m = mf.Mesh(P, np.concatenate([np.stack([i, j, i + sides], 1), np.stack([j, j + sides, i + sides], 1)]), np.tile(-f, (2 * sides, 1))); m.C[:sides, 3] = alpha; m.C[sides:, 3] = 0
    return m
