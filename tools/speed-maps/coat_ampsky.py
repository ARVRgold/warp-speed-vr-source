#!/usr/bin/env python3
"""AMP SKY's second coat. Runs the untouched build_amp_sky.py with new ink in its color constants, then adds on top:

  THE CROWD: the whole stage is crowd surfing. Sixteen giant hands stand round it (a lighter with a flame as high as a house,
  an eye in a palm, a microphone, a dead man's horns) and eight more grip the edge of the stage with their fingers;
  amp towers with a face each, in an ink each; a stage painted like a target, with pictures where people start;
  guitar picks as big as a bus for air cover; two boost lines, FRONT ROW and STAGE DIVE.

Only adds: coatkit.only_added proves that gameplay, boxes and collision of the old map are all still there.
  coat_ampsky.py [--no-ao] [--keep-sky] [--install]"""
import contextlib
import io
import json
import math
import os
import sys

import numpy as np

import coatkit as ck
import coat_ampsky_art as art
from coatkit import frame, mf, rgb, spline, tangents, unit
from coat_ampsky_art import CREAM, CYAN, DEEP, ICE, INK, MAG, NAVY, PINK, PLUM, RED, YEL
from mapforge.raycast import BVH

SLUG = "amp-sky"; UP = np.array([0, 1.0, 0]); AO = "--no-ao" not in sys.argv
OUT = os.path.join(ck.HERE, "build", SLUG); BACKUP = os.path.join(ck.LANE, SLUG, "backup", "forge-amp-sky.20261222_2040")
TOWER = (MAG, YEL, CYAN, RED)                                                       # N E S W
CORNER = (RED, CYAN, YEL, MAG)                                                      # NE NW SW SE, the order of build_amp_sky.corner_frames
WIDE, SQUARE, CROWD, KEYS = (0, 1, 2), (3, 4, 5, 6, 7, 8), 9, 10


# ================================================================================================= the base map in new ink
def base():
    """build_amp_sky.py as it stands, with other colors. Every box and triangle stays."""
    src = open(os.path.join(ck.HERE, "build_amp_sky.py")).read()

    def sub(old, new):
        nonlocal src
        if src.count(old) != 1:
            raise SystemExit("build_amp_sky.py changed: %d x %r" % (src.count(old), old[:70]))
        src = src.replace(old, new)
    t = lambda c: "(%.3f, %.3f, %.3f)" % tuple(rgb(c))  # noqa: E731
    sub("CRIMSON = (0.78, 0.09, 0.16)", "CRIMSON = " + t(MAG)); sub("VOLT = (0.80, 0.95, 0.22)", "VOLT = " + t(YEL)); sub("INK = (0.13, 0.12, 0.15)", "INK = " + t(NAVY)); sub("VIOLET = (0.36, 0.18, 0.62)", "VIOLET = " + t(CYAN)); sub("MIDNIGHT = (0.16, 0.14, 0.32)", "MIDNIGHT = " + t(RED))
    g = {"__name__": "ampsky_base", "__file__": os.path.join(ck.HERE, "build_amp_sky.py")}; exec(compile(src, "build_amp_sky.py", "exec"), g)
    return g


G = base(); s = G["s"]; P = G["P"]
art.register(mf, G)


class Poster(ck.Coat):
    """Pictures come from an atlas with cells of several shapes. crop = (u0, v0, u1, v1) shows a part of the next picture."""
    crop = (0, 0, 1, 1)

    def uv(self, cell, u, v, flip=False, inset=0.004):
        _, x, y, w, h = art.CELLS[cell]; u = 1 - np.asarray(u) if flip else np.asarray(u, float); v = np.asarray(v, float); a, b, c, d = self.crop; u, v = a + u * (c - a), b + v * (d - b)
        u, v = inset + u * (1 - 2 * inset), inset + v * (1 - 2 * inset); return np.stack([(x + u * w) / art.SIZE, 1 - (y + (1 - v) * h) / art.SIZE], -1)

    def pic(self, center, n, w, h, cell, up=(0, 1, 0), tint=1.1, crop=(0, 0, 1, 1), flip=False):
        """A picture on a flat face; up tells where its top is."""
        self.crop = crop; M = frame(center, n, up); u, v = np.array([0, 1, 1, 0.0]), np.array([0, 0, 1, 1.0]); V = M[:3, 3] - ((u - 0.5) * w)[:, None] * M[:3, 0] + ((v - 0.5) * h)[:, None] * M[:3, 1]; I = np.array([[0, 1, 2], [0, 2, 3]]); I = I if np.cross(V[1] - V[0], V[2] - V[0]) @ M[:3, 2] > 0 else I[:, ::-1]
        m = mf.Mesh(V, I, np.tile(M[:3, 2], (4, 1)), self.uv(cell, u, v, flip)); m.C[:, :3] = tint; self.crop = (0, 0, 1, 1); self.parts.setdefault("mural", []).append(m); return m

    def hoop(self, c, t, R, color, seg=22, r=0.16, rim=NAVY):
        super().hoop(c, t, R, color, 14, r, rim)


# ================================================================================================= shapes
def fan(c, pts, out, tint, key="paint"):
    """A flat polygon, star-shaped about its middle, facing out."""
    q = np.asarray(pts, float); n = len(q); V = np.concatenate([[q.mean(0)], q]); I = np.array([[0, 1 + k, 1 + (k + 1) % n] for k in range(n)]); f = np.cross(V[I[:, 1]] - V[0], V[I[:, 2]] - V[0]).sum(0); I = I if f @ np.asarray(out, float) > 0 else I[:, ::-1]
    return c.B(key, mf.Mesh(V, I, np.tile(unit(out), (n + 1, 1)), np.full((n + 1, 2), 1.5)), tint)


def ring_xy(r0, r1, n, a0=0.0, a1=2 * math.pi):
    a = np.linspace(a0, a1, n + 1); return np.stack([r0 * np.cos(a), r0 * np.sin(a)], 1), np.stack([r1 * np.cos(a), r1 * np.sin(a)], 1)


def strip(c, A, B, out, tint, key="paint", tint_b=None):
    """Quads between two rows of points."""
    A, B = np.asarray(A, float), np.asarray(B, float); n = len(A); V = np.concatenate([A, B]); I = np.array([q for k in range(n - 1) for q in ((k, k + 1, n + k + 1), (k, n + k + 1, n + k))]); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]).sum(0); I = I if f @ np.asarray(out, float) > 0 else I[:, ::-1]
    m = mf.Mesh(V, I, np.tile(unit(out), (2 * n, 1)), np.full((2 * n, 2), 1.5)); m.C[:, :3] = np.float32(np.concatenate([np.tile(rgb(tint), (n, 1)), np.tile(rgb(tint if tint_b is None else tint_b), (n, 1))])); return c.B(key, m)


def sweep(path, rx, rz, ref, sides=8, tip=True, butt=False):
    """A smooth limb: elliptical rings along a path. ref: the direction rz is measured in (back to palm). Returns V, I, ring index, angle."""
    p = np.asarray(path, float); n = len(p); rx = np.broadcast_to(np.asarray(rx, float), n).copy(); rz = np.broadcast_to(np.asarray(rz, float), n).copy(); t = np.empty_like(p); t[1:-1] = np.array([unit(unit(p[k + 1] - p[k]) + unit(p[k] - p[k - 1])) for k in range(1, n - 1)]).reshape(-1, 3); t[0], t[-1] = unit(p[1] - p[0]), unit(p[-1] - p[-2])
    if tip:                                                                       # a round end: two more rings and a pole
        e, r0, r1 = p[-1], rx[-1], rz[-1]; q = (r0 + r1) / 2; p = np.concatenate([p, [e + t[-1] * q * 0.55, e + t[-1] * q * 0.90]]); rx = np.r_[rx, r0 * 0.83, r0 * 0.44]; rz = np.r_[rz, r1 * 0.83, r1 * 0.44]; t = np.concatenate([t, [t[-1], t[-1]]]); n += 2
    a = np.arange(sides) / sides * 2 * math.pi + math.pi / sides; R = []
    b1 = None
    for k in range(n):
        x = np.cross(np.asarray(ref, float), t[k]); x = b1 if np.linalg.norm(x) < 0.15 and b1 is not None else unit(x); x = -x if b1 is not None and x @ b1 < 0 else x; b1 = x; z = np.cross(t[k], x); z = z if z @ np.asarray(ref, float) >= 0 or k == 0 or True else -z; R.append(p[k] + np.outer(np.cos(a) * rx[k], x) + np.outer(np.sin(a) * rz[k], z))
    V = np.concatenate(R); I = [w for k in range(n - 1) for j in range(sides) for w in ((k * sides + j, k * sides + (j + 1) % sides, (k + 1) * sides + (j + 1) % sides), (k * sides + j, (k + 1) * sides + (j + 1) % sides, (k + 1) * sides + j))]; row = np.repeat(np.arange(n), sides)
    if tip:
        V = np.concatenate([V, [p[-1] + t[-1] * (rx[-1] + rz[-1]) * 0.12]]); I += [((n - 1) * sides + j, (n - 1) * sides + (j + 1) % sides, n * sides) for j in range(sides)]; row = np.r_[row, n - 1]
    if butt:
        V = np.concatenate([V, [p[0]]]); I += [((j + 1) % sides, j, len(V) - 1) for j in range(sides)]; row = np.r_[row, 0]
    I = np.array(I); mid = np.repeat((p[:-1] + p[1:]) / 2, 2 * sides, 0); F = V[I]; f = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]); k = len(mid); I = I if (f[:k] * (F[:k].mean(1) - mid)).sum() > 0 else I[:, ::-1]
    return V, I, row


def limb(c, path, rx, rz, ref, col, sides=8, tip=True, butt=False, line=0.0, shade=None, solid=False, line_sides=None):
    """One smooth piece in one color (or a function of position and normal), with an ink line round it: the same shape a little fatter, inside out."""
    V, I, row = sweep(path, rx, rz, ref, sides, tip, butt); m = mf.Mesh(V, I, None, np.full((len(V), 2), 1.5)); m.recompute_normals(smooth=True); m.C[:, :3] = np.float32(shade(rgb(col), m.P.astype(float), m.N.astype(float)) if shade else rgb(col)); c.B("skin", m)
    if line:
        V, I, _ = sweep(path, np.asarray(rx, float) + line, np.asarray(rz, float) + line, ref, line_sides or max(6, sides - 2), tip, butt); q = mf.Mesh(V, I[:, ::-1], None, np.full((len(V), 2), 1.5)); c.B("skin", q, INK)
    if solid:
        V, I, _ = sweep(path, rx, rz, ref, 6, tip, butt); s.add(mf.Mesh(V, I, None, np.zeros((len(V), 2))), c.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True)
    return m


SUN = unit([math.sin(math.radians(212)) * 0.75, 0.62, math.cos(math.radians(212)) * 0.75])


def skin_shade(lo=-6.0, hi=26.0, dark=PLUM, foot=DEEP, up=1.0):
    """Airbrush: the stage lights the hands, so whatever looks at the stage is bright and the rest turns to dark ink; arms sink into the blue of the crowd."""
    def f(col, V, N):
        L = np.array([0, 70.0, 0]) - V; L /= np.linalg.norm(L, axis=1, keepdims=True); lam = ck.smooth(-0.55, 0.25, (N * L).sum(1) * 0.8 + N[:, 1] * 0.2)[:, None]; sun = np.clip(N @ SUN, 0, 1)[:, None]; q = (col * 0.55 + rgb(dark) * 0.45) * (1 - lam) + col * (1.42 - 0.42 * sun) * lam * up + col * 0.0; k = ck.smooth(hi, lo, V[:, 1])[:, None] * 0.85; return q * (1 - k) + (rgb(foot) * 0.75 + col * 0.12) * k
    return f


# ================================================================================================= THE CROWD
FINGERS = (((0.35, 0.93), (0.47, 0.30, 0.23), 0.128), ((0.12, 1.00), (0.53, 0.33, 0.24), 0.132), ((-0.12, 0.98), (0.49, 0.31, 0.23), 0.126), ((-0.345, 0.88), (0.38, 0.24, 0.19), 0.108))      # (x, y) of the knuckle, bones, radius
BENT, STRAIGHT = (84, 98, 58), (3, 6, 4)
POSE = {                                                                             # curls of index, middle, ring, pinky; spreads; thumb
    "open": ((STRAIGHT, (7, 9, 6), (5, 9, 6), (9, 12, 8)), (15, 4, -7, -19), "out"), "wave": (((14, 20, 14), (5, 10, 8), (12, 18, 12), (20, 26, 18)), (20, 7, -6, -22), "out"),
    "horns": ((STRAIGHT, BENT, BENT, (2, 5, 3)), (7, 0, 0, -13), "over"), "two": (((2, 4, 3), (2, 5, 3), BENT, BENT), (13, -9, 0, 0), "over"), "point": (((2, 4, 2), BENT, BENT, BENT), (3, 0, 0, 0), "over"),
    "fist": ((BENT, BENT, BENT, BENT), (0, 0, 0, 0), "over"), "claw": (((30, 48, 40), (24, 46, 42), (28, 48, 40), (36, 50, 40)), (19, 6, -7, -21), "claw"), "hold": (((66, 84, 52), (68, 84, 52), (68, 84, 52), (70, 84, 52)), (0, 0, 0, 0), "up"), "grab": (((70, 86, 52), (72, 86, 52), (72, 86, 52), (74, 86, 52)), (0, 0, 0, 0), "over")}


def chain(E, S, W, base_, bones, curls, spread):
    """Joints of a finger in the world. E: rows = thumb side, up the arm, out of the palm."""
    a = math.radians(spread); side = np.array([math.sin(a), math.cos(a), 0]); p = np.array([base_[0], base_[1], 0.0]); out = [p]; th = 0.0
    for L, k in zip(bones, curls):
        th += math.radians(k); p = p + L * (side * math.cos(th) + np.array([0, 0, 1.0]) * math.sin(th)); out.append(p)
    return [W + S * (q @ E) for q in out]


class Hand(object):
    """Wrist W, size S (wrist to knuckles, metres), arm direction Y, palm direction Z; the thumb is on the side X = side * (Y x Z)."""
    def __init__(self, c, W, S, Y, Z, side=1, skin=PINK, line=0.42, solid=True, shade=None):
        self.c, self.W, self.S, self.skin, self.line, self.solid = c, np.asarray(W, float), S, skin, line, solid; Y = unit(Y); Z = unit(np.asarray(Z, float) - Y * (np.asarray(Z, float) @ Y)); self.E = np.array([side * np.cross(Y, Z), Y, Z]); self.shade = shade or skin_shade()

    def at(self, x, y, z=0.0):
        return self.W + self.S * (np.array([x, y, z], float) @ self.E)

    def limb(self, path, rx, rz, col=None, sides=8, tip=True, solid=None, line=None, shade=True, ls=None):
        return limb(self.c, path, np.asarray(rx, float) * self.S, np.asarray(rz, float) * self.S, self.E[2], self.skin if col is None else col, sides, tip, False, self.line if line is None else line, self.shade if shade else None, self.solid if solid is None else solid, ls)

    def palm(self):
        y = [-0.10, 0.06, 0.30, 0.58, 0.82, 0.97]; self.limb([self.at(0, v) for v in y], [0.27, 0.335, 0.43, 0.478, 0.485, 0.44], [0.19, 0.205, 0.215, 0.195, 0.165, 0.135], sides=12, ls=8)

    def fingers(self, pose, nails=MAG):
        curls, spreads, thumb = POSE[pose]
        for (b, L, r), k, a in zip(FINGERS, curls, spreads):
            J = chain(self.E, self.S, self.W, b, L, k, a); q0 = J[0] - (J[1] - J[0]) * 0.25; p = [q0, J[0] * 0.45 + J[1] * 0.55, J[1], J[1] * 0.5 + J[2] * 0.5, J[2], J[3] * 0.80 + J[2] * 0.20]; self.limb(p, r * np.array([0.98, 0.93, 1.03, 0.90, 0.97, 0.84]), r * np.array([0.98, 0.93, 1.0, 0.88, 0.92, 0.72])); self.nail(J[2], J[3], r, nails)
        x = {"out": ((0.20, 0.16, 0.05), (0.56, 0.44, 0.14), (0.84, 0.72, 0.17), (1.00, 0.98, 0.16)), "over": ((0.22, 0.20, 0.10), (0.44, 0.52, 0.32), (0.22, 0.76, 0.52), (-0.08, 0.80, 0.55)), "claw": ((0.20, 0.16, 0.05), (0.56, 0.42, 0.20), (0.76, 0.62, 0.42), (0.74, 0.80, 0.62)), "up": ((0.20, 0.18, 0.06), (0.52, 0.42, 0.16), (0.78, 0.66, 0.26), (1.02, 0.80, 0.34))}[thumb]; J = [self.at(*q) for q in x]
        self.limb([J[0], J[1] * 0.6 + J[0] * 0.4, J[1], (J[1] + J[2]) / 2, J[2], J[3] * 0.8 + J[2] * 0.2], [0.19, 0.180, 0.170, 0.142, 0.150, 0.125], [0.17, 0.165, 0.155, 0.132, 0.138, 0.108]); self.nail(J[2], J[3], 0.145, nails, thumb)

    def nail(self, a, b, r, col, thumb=None):
        """Chipped polish on the back of the last bone."""
        d = unit(b - a); away = -self.E[2] if thumb is None else (-self.E[2] if thumb in ("out", "claw") else self.E[2] if thumb == "over" else self.E[0] * 0.3 + self.E[2]); away = away - d * (away @ d)
        if np.linalg.norm(away) < 0.2:
            away = self.E[1] - d * (self.E[1] @ d)
        away = unit(away); x = np.cross(d, away); S = self.S; o = b * 0.93 + a * 0.07; q = [o + S * r * (x * u * 0.62 + d * v * 0.95 + away * (0.80 - 0.20 * abs(u) - 0.24 * max(v, 0) ** 2 + 0.05)) for u, v in ((-1, -0.75), (-1.05, 0.15), (-0.6, 0.80), (0, 1.0), (0.6, 0.80), (1.05, 0.15), (1, -0.75), (0, -0.95))]; fan(self.c, q, away, col, "skin")

    def ring(self, pose, k, bone, col, gem=None):
        curls, spreads, _ = POSE[pose]; b, L, r = FINGERS[k]; J = chain(self.E, self.S, self.W, b, L, curls[k], spreads[k]); a, d = J[bone], unit(J[bone + 1] - J[bone]); m = a * 0.5 + J[bone + 1] * 0.5; self.limb([m - d * 0.05 * self.S, m + d * 0.05 * self.S], [r * 1.16] * 2, [r * 1.12] * 2, col, tip=False, solid=False, shade=False)
        if gem:
            o = m + (-self.E[2]) * self.S * r * 1.2; self.c.bead(o, self.S * r * 0.55, gem)

    def arm(self, foot, bend=None, r0=0.42, sleeve=None, cuff=0.30, n=6):
        """Down into the crowd. sleeve: two colors, striped from the foot up to cuff (share of the arm that stays bare)."""
        foot = np.asarray(foot, float); w = self.at(0, -0.04); p = spline([foot, bend if bend is not None else foot * 0.5 + self.at(0, -1.9) * 0.5, self.at(0, -0.9), w], 1.0); idx = np.linspace(0, len(p) - 1, n + 1).astype(int); t = idx / (len(p) - 1.0); r = r0 + (0.245 - r0) * t ** 0.8; self.limb(p[idx], r * 1.06, r * 0.90, sides=10, tip=False, ls=8)
        if sleeve:
            k1 = 1 - cuff; m = 7; e = np.linspace(0, k1, m + 1)
            for j in range(m):
                a, b = (p[int(v * (len(p) - 1))] for v in (e[j], e[j + 1])); ra, rb = (r0 + (0.245 - r0) * v ** 0.8 for v in (e[j], e[j + 1])); last = j == m - 1; self.limb([a, b], [ra * 1.22, rb * (1.34 if last else 1.22)], [ra * 1.06, rb * (1.18 if last else 1.06)], sleeve[j % 2], sides=10, tip=False, solid=False, line=self.line if last else 0.0)
        return p

    def spikes(self, y, col=NAVY, stud=CREAM, n=9, h=0.15, r=0.255):
        """A wristband."""
        self.limb([self.at(0, y - 0.09), self.at(0, y + 0.09)], [r * 1.18] * 2, [r * 1.02] * 2, col, sides=12, tip=False, solid=False, shade=False)
        for k in range(n):
            a = 2 * math.pi * k / n; d = np.array([math.cos(a), 0, math.sin(a)]); o = self.at(*(d * r * 1.05 + [0, y, 0])); self.c.rod(o, o + (d @ self.E) * h * self.S, 0.062 * self.S, stud, 4, r1=0.01)
            self.c.parts["skin"].append(self.c.parts["paint"].pop())


def spot(az, r, y=0.0):
    a = math.radians(az); return np.array([math.sin(a) * r, y, math.cos(a) * r])


def crowd(c):
    """az, distance, height of the wrist, palm length, pose, skin, nails, sleeve, lean (degrees), thumb side."""
    rows = [(344, 112, 41, 11.5, "fist", YEL, CYAN, None, 8, 1), (24, 124, 40, 11.0, "two", PINK, RED, (NAVY, CREAM), -6, -1), (71, 108, 34, 11.0, "wave", RED, YEL, None, 10, 1), (96, 114, 42, 11.5, "fist", CYAN, MAG, (MAG, NAVY), -8, -1), (112, 107, 30, 10.5, "horns", CREAM, MAG, None, 6, -1), (163, 108, 38, 12.0, "open", MAG, YEL, (CYAN, NAVY), -7, 1),
            (181, 120, 44, 11.0, "claw", ICE, NAVY, None, 9, 1), (199, 109, 33, 11.0, "two", YEL, RED, None, -5, -1), (250, 108, 38, 12.0, "wave", CYAN, YEL, (YEL, NAVY), 7, -1), (266, 116, 35, 11.0, "horns", PINK, NAVY, None, -9, 1), (285, 108, 42, 11.5, "fist", MAG, CREAM, None, 6, 1), (302, 120, 36, 11.0, "open", RED, CYAN, (NAVY, CREAM), -8, -1)]
    for k, (az, r, y, S, pose, skin, nails, sleeve, lean, side) in enumerate(rows):
        i_ = -unit(spot(az, 1)); x = np.cross(UP, i_); W = spot(az, r, y); Y = unit(UP + x * math.tan(math.radians(lean)) + i_ * 0.10); h = Hand(c, W, S, Y, i_, side, skin); h.palm(); h.fingers(pose, nails); h.arm(spot(az, r + 5, -6) - x * y * math.tan(math.radians(lean)) * 0.9, sleeve=sleeve)
        if k % 3 == 0:
            h.spikes(-0.32)
        elif k % 3 == 1:
            h.ring(pose, 1, 0, CREAM, YEL)
    lighter(c); palm_eye(c); microphone(c); bones(c)


FLAME = None


def drop(c, p, R, H, col, lean=(0, 0, 0), n=8):
    """A flame: a drop standing on its round end."""
    t = np.array([0.0, 0.07, 0.20, 0.36, 0.55, 0.76, 1.0]); r = np.array([0.30, 0.74, 1.0, 0.94, 0.62, 0.27, 0.01]) * R; a = np.arange(n) / n * 2 * math.pi; q = np.array([p + UP * H * v + np.asarray(lean, float) * v ** 1.7 + np.stack([np.cos(a), 0 * a, np.sin(a)], 1) * w for v, w in zip(t, r)]); V = q.reshape(-1, 3); I = np.array([w for k in range(len(t) - 1) for j in range(n) for w in ((k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n), (k * n + j, (k + 1) * n + (j + 1) % n, (k + 1) * n + j))]); c.glow(mf.Mesh(V, I, None, np.zeros((len(V), 2))), col)


def lighter(c, az=322, r=106):
    """The one everybody looks for: north-west, a flame as high as a house."""
    i_ = -unit(spot(az, 1)); x = np.cross(UP, i_); S = 17.0; tilt = math.radians(38); W = spot(az, r, 38) - x * 12; Y = unit(UP * math.cos(tilt) + x * math.sin(tilt) * 1.0 + i_ * 0.06); h = Hand(c, W, S, Y, i_, 1, "#ff6fae", 0.55)
    if h.E[0][1] < 0:                                                                # the thumb is on the upper side
        h = Hand(c, W, S, Y, i_, -1, "#ff6fae", 0.55)
    h.palm(); h.fingers("hold", CYAN); h.arm(spot(az, r + 6, -6) - x * 26, bend=spot(az, r + 4, 14) - x * 25, sleeve=(NAVY, YEL), cuff=0.34); h.spikes(-0.36, INK, CREAM, 10); h.ring("hold", 1, 1, YEL, None)
    X = unit(h.E[0]); mid = h.at(0.10, 0.80, 0.40); a, b = mid - X * 0.62 * S, mid + X * 0.74 * S
    limb(c, [a, a * 0.5 + b * 0.5, b], [0.215 * S] * 3, [0.150 * S] * 3, h.E[2], CYAN, 8, False, True, 0.55, skin_shade(-99, -98, DEEP), True); limb(c, [b, b + X * 0.30 * S], [0.185 * S] * 2, [0.130 * S] * 2, h.E[2], CREAM, 8, False, True, 0.5, None, True)
    top = b + X * 0.30 * S; fan(c, [top + X * 0.05 + (h.E[1] * math.cos(v) * 0.185 + h.E[2] * math.sin(v) * 0.13) * S for v in np.arange(8) / 8 * 2 * math.pi], X, INK, "skin"); c.rod(b + X * 0.22 * S - h.E[1] * 0.20 * S - h.E[2] * 0.06 * S, b + X * 0.22 * S - h.E[1] * 0.20 * S + h.E[2] * 0.10 * S, 0.085 * S, YEL, 10); c.parts["skin"].append(c.parts["paint"].pop())
    for q in range(3):
        y = -0.35 + 0.22 * q; fan(c, [mid + X * y * S + h.E[2] * 0.158 * S + (X * u + h.E[1] * v) * S for u, v in ((-0.05, -0.12), (0.05, -0.12), (0.05, 0.12), (-0.05, 0.12))], h.E[2], YEL, "skin")
    base_ = top + X * 0.02 * S - UP * 1.0; lean = -x * 5.0 + UP * 0
    drop(c, base_, 6.4, 31.0, RED, lean); drop(c, base_ + i_ * 2.6 + UP * 0.2, 4.9, 23.5, "#ffa01c", lean * 0.75); drop(c, base_ + i_ * 4.4 + UP * 0.6, 3.4, 16.5, YEL, lean * 0.5); drop(c, base_ + i_ * 5.6 + UP * 1.0, 2.0, 9.5, "#fffbe0", lean * 0.3)
    c.soft(base_ + UP * 13 + i_ * 2, 34, "#ffb040", 0.34, n=14); c.lamp(base_ + UP * 10 + i_ * 8, "#ffb040", 10, 60)


def palm_eye(c, az=47, r=106):
    """It has seen every show."""
    i_ = -unit(spot(az, 1)); x = np.cross(UP, i_); S = 17.0; W = spot(az, r, 33); h = Hand(c, W, S, unit(UP - x * 0.10 + i_ * 0.10), i_, 1, YEL, 0.55); h.palm(); h.fingers("open", MAG); h.arm(spot(az, r + 6, -6) + x * 5, sleeve=(CREAM, MAG), cuff=0.36); h.spikes(-0.34, INK, CYAN, 10); h.ring("open", 0, 0, CREAM, MAG); h.ring("open", 2, 0, CYAN, None)
    n = 18; q = lambda u, v, z: h.at(u, 0.50 + v, z)  # noqa: E731
    lid = lambda k, z: [q(0.42 * k * math.cos(t), 0.27 * k * math.copysign(abs(math.sin(t)) ** 1.25, math.sin(t)), z - 0.10 * (0.42 * k * math.cos(t)) ** 2 * 2) for t in np.arange(n) / n * 2 * math.pi]  # noqa: E731
    disc_ = lambda R, z, u=0.0, v=0.0, m=16: [q(u + R * math.cos(t), v + R * math.sin(t), z) for t in np.arange(m) / m * 2 * math.pi]  # noqa: E731
    fan(c, lid(1.12, 0.232), h.E[2], INK, "skin"); fan(c, lid(1.0, 0.245), h.E[2], "#fff8e4", "glow"); fan(c, disc_(0.215, 0.262), h.E[2], INK, "skin"); fan(c, disc_(0.190, 0.272), h.E[2], CYAN, "glow"); fan(c, disc_(0.130, 0.282), h.E[2], DEEP, "glow"); fan(c, disc_(0.085, 0.292), h.E[2], INK, "skin"); fan(c, disc_(0.040, 0.302, -0.075, 0.075, 8), h.E[2], "#ffffff", "glow")
    for k in range(7):                                                               # lashes
        t = math.radians(28 + 124 * k / 6); fan(c, [q(0.44 * math.cos(t - 0.07), 0.275 * math.sin(t - 0.07), 0.228), q(0.60 * math.cos(t), 0.44 * math.sin(t), 0.235), q(0.44 * math.cos(t + 0.07), 0.275 * math.sin(t + 0.07), 0.228)], h.E[2], INK, "skin")
    c.lamp(h.at(0, 0.5, 0.9), CYAN, 7, 40)


def microphone(c, az=139, r=118):
    i_ = -unit(spot(az, 1)); x = np.cross(UP, i_); S = 16.0; tilt = math.radians(34); W = spot(az, r, 34) + x * 9; Y = unit(UP * math.cos(tilt) - x * math.sin(tilt) + i_ * 0.10); h = Hand(c, W, S, Y, i_, 1, CYAN, 0.55)
    if h.E[0][1] < 0:
        h = Hand(c, W, S, Y, i_, -1, CYAN, 0.55)
    h.palm(); h.fingers("grab", YEL); h.arm(spot(az, r + 6, -6) + x * 24, bend=spot(az, r + 4, 13) + x * 23, sleeve=(RED, NAVY), cuff=0.34); h.spikes(-0.36, INK, YEL, 10)
    X = unit(h.E[0]); mid = h.at(0.0, 0.80, 0.36); a, b = mid - X * 1.15 * S, mid + X * 0.95 * S; limb(c, [a, mid, b], [0.13 * S, 0.17 * S, 0.24 * S], [0.13 * S, 0.17 * S, 0.24 * S], h.E[2], "#3a34a0", 10, False, True, 0.5, skin_shade(-99, -98, INK), True)
    for t, k, col in ((0.55, 0.205, YEL), (0.93, 0.275, CREAM)):
        p = mid + X * t * S; limb(c, [p - X * 0.055 * S, p + X * 0.055 * S], [k * S] * 2, [k * S] * 2, h.E[2], col, 10, False, False, 0.4)
    o = b + X * 0.34 * S; R = 0.42 * S; m = mf.sphere(1.0, 18, 11); M = np.array([h.E[1], X, h.E[2]]); T = m.P[m.I].astype(float); cen = T.mean(1); th = np.floor((np.arctan2(cen[:, 2], cen[:, 0]) / (2 * math.pi) + 0.5) * 18 + 1e-6); ph = np.floor(np.arccos(np.clip(cen[:, 1] / np.linalg.norm(cen, axis=1), -1, 1)) / math.pi * 11 + 1e-6); V = T.reshape(-1, 3); q = mf.Mesh(V * R @ M + o, np.arange(len(V)).reshape(-1, 3), V @ M, np.full((len(V), 2), 1.5))
    f = np.cross(q.P[1] - q.P[0], q.P[2] - q.P[0]); q = q if f @ (q.P[0] - o) > 0 else q.flip(); q.N = np.float32(V[q.I.reshape(-1).argsort()] @ M) if False else q.N; col = np.where(((th + ph) % 2 < 0.5)[:, None], rgb(CREAM) * 1.05, rgb("#8f8bd0")); q.C[:, :3] = np.float32(np.repeat(col, 3, 0)); c.B("skin", q); q2 = mf.sphere(1.0, 12, 8); q2.P = np.float32(q2.P.astype(float) * (R + 0.6) @ M + o); q2.recompute_normals(smooth=True); q2 = q2.flip() if ((q2.face_normals() * (q2.P[q2.I].mean(1) - o)).sum(1).mean() > 0) else q2; q2.UV = np.full((len(q2.P), 2), 1.5, np.float32); c.B("skin", q2, INK); k = mf.sphere(1.0, 8, 6); k.P = np.float32(k.P.astype(float) * R @ M + o); s.add(k, c.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True)


def bones(c, az=227, r=114):
    """Third from the left. He has not missed a show since."""
    i_ = -unit(spot(az, 1)); x = np.cross(UP, i_); S = 16.5; W = spot(az, r, 35); bone = rgb(CREAM) * 1.06; h = Hand(c, W, S, unit(UP + x * 0.10 + i_ * 0.12), i_, 1, bone, 0.5)

    def one(a, b, r0, k=0.55):
        a, b = np.asarray(a, float), np.asarray(b, float); t = np.array([0.02, 0.10, 0.24, 0.5, 0.76, 0.90]); w = np.array([0.80, 1.05, 0.66, k, 0.66, 1.0]) * r0; h.limb([a + (b - a) * v for v in t], w, w * 0.92, sides=7, ls=6)
    curls, spreads, _ = POSE["horns"]
    for (b_, L, r0), k, a in zip(FINGERS, curls, spreads):
        J = chain(h.E, h.S, h.W, b_, L, k, a); one(h.at(b_[0] * 0.55, 0.10), J[0], r0 * 0.92)
        for u, v, w in ((0, 1, 0.98), (1, 2, 0.90), (2, 3, 0.80)):
            one(J[u], J[v], r0 * w)
    T = [h.at(*q) for q in ((0.16, 0.10, 0.02), (0.44, 0.48, 0.26), (0.24, 0.74, 0.50), (-0.06, 0.80, 0.54))]
    for u in range(3):
        one(T[u], T[u + 1], 0.13)
    for u, v in ((-0.14, 0.04), (0.0, 0.08), (0.14, 0.04), (-0.07, -0.05), (0.08, -0.06)):
        h.limb([h.at(u, v - 0.05), h.at(u, v + 0.03)], [0.085, 0.09], [0.08, 0.085], sides=6, ls=6)
    one(h.at(-0.13, -0.10), h.at(-0.22, -2.0), 0.15, 0.6); one(h.at(0.13, -0.10), h.at(0.19, -2.0), 0.17, 0.6); foot = spot(az, r + 6, -6); w = h.at(0, -1.35); p = spline([foot, foot * 0.45 + w * 0.55 + UP * 2, w], 1.0); e = np.linspace(0, 1, 7)
    for j in range(6):                                                               # his jacket: striped, and too big now
        a, b = (p[int(v * (len(p) - 1))] for v in (e[j], e[j + 1])); ra, rb = 0.62 - 0.12 * e[j], 0.62 - 0.12 * e[j + 1]; h.limb([a, b], [ra, rb + (0.09 if j == 5 else 0)], [ra * 0.9, rb * 0.9 + (0.08 if j == 5 else 0)], (MAG, NAVY)[j % 2], sides=10, tip=False, solid=j % 2 == 0, line=0.5 if j == 5 else 0.0)
    h.skin = YEL; h.limb([h.at(-0.235, -0.62), h.at(-0.235, -0.52)], [0.21, 0.21], [0.19, 0.19], YEL, tip=False, solid=False)


GRIPS = [(72.2, 28.5, 0), (72.2, -29.5, 0), (-72.2, 29.5, 0), (-72.2, -28.5, 0), (25.5, 72.2, 1), (-28.5, 72.2, 1), (28.5, -72.2, 1), (-25.5, -72.2, 1)]


def grips(c):
    """Fingers over the edge of the stage: somebody is holding this up."""
    cols = [(PINK, CYAN), (YEL, MAG), (CYAN, YEL), (RED, CREAM), (CREAM, MAG), (MAG, YEL), (ICE, RED), (YEL, NAVY)]; sh = lambda col, V, N: np.where(N[:, 1:2] > 0.1, col * 1.05, (col * 0.6 + rgb(PLUM) * 0.4))  # noqa: E731
    for (x, z, ax), (skin, nail) in zip(GRIPS, cols):
        o = np.array([x, 0, z], float); out = unit(np.array([x if ax == 0 else 0, 0, z if ax == 1 else 0], float)); along = np.cross(UP, out)
        for k, (d, L, r) in enumerate(((-3.6, 0.88, 0.98), (-1.2, 1.0, 1.06), (1.2, 0.97, 1.02), (3.5, 0.78, 0.88))):
            q = lambda u, y: o + out * u + UP * y + along * (d * (1 - 0.05 * u) + 0)  # noqa: E731,B023
            path = [q(3.8, -4.0), q(3.3, 0.2), q(2.1, 1.75), q(0.2, 2.15), q(-1.9 * L, 1.75), q(-3.6 * L, 0.95), q(-4.6 * L, 0.72)]; limb(c, path, np.array([1.05, 1.08, 1.0, 0.96, 1.04, 0.92, 0.72]) * r, np.array([1.0, 1.02, 0.96, 0.90, 0.96, 0.84, 0.62]) * r, along * 0 + UP * 0.6 + out * 0.8, skin, 8, True, False, 0.10, sh, True)
            t = unit(path[-1] - path[-2]); m = path[-1] + UP * 0.62 * r; fan(c, [m - out * v * r + along * u * r * 0.56 + UP * r * (0.14 - 0.16 * abs(u) - 0.10 * max(v, 0)) for u, v in ((-1, -0.7), (-1.05, 0.2), (-0.6, 0.85), (0, 1.05), (0.6, 0.85), (1.05, 0.2), (1, -0.7), (0, -0.9))], UP - out * 0.2, nail, "skin")
            fan(c, [o - out * (4.9 * L + 0.75 * r * math.cos(v)) + along * (d * 1.15 + 1.25 * r * math.sin(v)) + UP * 0.022 for v in np.arange(8) / 8 * 2 * math.pi], UP, "#3a2f70")


# ================================================================================================= the stage floor: a target with four colors
EDGE_ = 71.7


def edge_r(a):
    return EDGE_ / np.maximum(np.abs(np.sin(a)), np.abs(np.cos(a)))


def floor(c, rugs=()):
    """Rays from the middle to the edge, each quarter in the ink of its tower. It always tells you where the middle is and which way you look."""
    y1, y2 = 0.008, 0.014; quarter = lambda a: int(((math.degrees(a) + 45) % 360) // 90)  # noqa: E731
    light = {MAG: "#ff5f9f", YEL: "#ffd640", CYAN: "#45cff4", RED: "#ff7048"}; deck = lambda A, B, col: put_deck(c, A, B, col)  # noqa: E731

    def sector(a0, a1, r0, r1, col, y=y1, n=4):
        a = np.linspace(a0, a1, n + 1)
        if r1 is None:                                                               # out to the edge, with the corner of the square in it
            k = [math.pi / 4 + q * math.pi / 2 for q in range(-1, 6)]; a = np.unique(np.r_[a, [v for v in k if a0 < v < a1]])
        R1 = edge_r(a) if r1 is None else np.full(len(a), r1); d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); deck(d * r0 + UP * y, d * R1[:, None] + UP * y, col)
    N = 32; st = 2 * math.pi / N
    for k in range(N):
        a0, a1 = (k - 0.5) * st, (k + 0.5) * st; col = light[TOWER[quarter(k * st)]]
        if k % 2 == 0:
            sector(a0, a1, 21.6, 42.4, col)
        else:
            sector(a0, a1, 46.0, None, col)
        sector(a0, a1, 10.6, 18.4, (NAVY if k % 2 else "#ff5f9f"), n=2); sector(a0 + st * 0.12, a1 - st * 0.12, 43.0, 43.7, NAVY, n=2); sector(a0 + st * 0.12, a1 - st * 0.12, 44.6, 45.3, NAVY, n=2)
        d = np.array([math.sin(a0), 0, math.cos(a0)]); t = np.array([d[2], 0, -d[0]]); r1 = float(edge_r(np.array([a0]))[0])
        for ra, rb in ((21.6, 42.4), (46.0, r1)):                                    # ink between the inks
            w = 0.11; fan(c, [d * ra + t * w + UP * y2, d * rb + t * w * 1.6 + UP * y2, d * rb - t * w * 1.6 + UP * y2, d * ra - t * w + UP * y2], UP, INK)
    for r0, r1 in ((18.4, 18.8), (21.2, 21.6), (42.4, 42.8), (45.6, 46.0)):
        A, B = ring_xy(r0, r1, 64); q = lambda R: np.stack([R[:, 1], np.full(len(R), y2), R[:, 0]], 1); strip(c, q(A), q(B), UP, INK)  # noqa: E731
    rr = np.random.default_rng(12); n = 0                                            # halftone: each ray bleeds dots into the paper beyond the ring
    for k in range(N):
        am = k * st; col = light[TOWER[quarter(am)]]
        for j in range(4):
            r = (47.8 + 2.7 * j) if k % 2 == 0 else (40.4 - 2.7 * j); m = max(2, int(r * st / 2.4)); R = 0.98 * (1 - j / 4.8)
            for i in range(m):
                a = am + ((i + 0.5) / m - 0.5) * st * 0.94 + (0.5 * st / m if j % 2 else 0) * 0.5; o = np.array([math.sin(a) * r, y1, math.cos(a) * r])
                if max(abs(o[0]), abs(o[2])) < 70 and all(np.hypot(*(o - q)[[0, 2]]) > 8.4 for q in rugs):
                    fan(c, [o + [R * math.cos(v), 0, R * math.sin(v)] for v in np.arange(10) / 10 * 2 * math.pi], UP, col); n += 1
    print("  stage floor: %d dots" % n)


def put_deck(c, A, B, col):
    """Boards in another color: same texture as the deck, laid 8 mm over it."""
    n = len(A); V = np.concatenate([A, B]); I = np.array([q for k in range(n - 1) for q in ((k, k + 1, n + k + 1), (k, n + k + 1, n + k))]); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]).sum(0); I = I if f[1] > 0 else I[:, ::-1]; m = mf.Mesh(V, I, np.tile(UP, (2 * n, 1)), V[:, [0, 2]]); m.C[:, :3] = np.float32(rgb(col)); c.parts.setdefault("boards", []).append(m)


# ================================================================================================= amps with a face each
def faces(c):
    """The speakers are eyes. N and S keep their scoreboard, so their eyes sit in the head."""
    for k, M in enumerate(G["amp_frames"]):
        col = TOWER[k]; f = M[:3, :3] @ np.array([0, 0, 1.0]); r = M[:3, :3] @ np.array([1.0, 0, 0])
        low = lambda x, y, z=0.0: np.array(P(M, (x, y, 4.62 + z)))  # noqa: E731,B023
        high = lambda x, y, z=0.0: np.array(P(M, (x, y, 4.5 - 1.5 * (y - 9.0) / 8.0 + 0.20 + z)))  # noqa: E731,B023
        head = lambda x, y, z=0.0: np.array(P(M, (x, y, 3.60 + z)))  # noqa: E731,B023
        fh = unit(M[:3, :3] @ np.array([0, 1.5, 8.0]))
        circ = lambda F, x, y, R, z, n=16, sq=1.0: [F(x + R * math.cos(t), y + R * sq * math.sin(t), z) for t in np.arange(n) / n * 2 * math.pi]  # noqa: E731
        glow, cold = (YEL, CREAM) if col != YEL else (MAG, CREAM)
        if k in (1, 3):
            for e in (-1, 1):
                x, y = 3.15 * e, 13.2
                for R, z, q, key in ((2.85, 0.02, INK, "paint"), (2.60, 0.06, CREAM, "glow"), (2.05, 0.09, INK, "paint"), (1.90, 0.12, glow, "glow"), (1.30, 0.15, "#ff9a1c" if glow == YEL else "#ff7ab8", "glow")):
                    fan(c, circ(high, x, y, R, z), fh, q, key)
                fan(c, circ(high, x - 0.45 * e, y - 0.35, 0.72, 0.19, 12), fh, INK); fan(c, circ(high, x - 0.75 * e, y + 0.05, 0.24, 0.22, 8), fh, "#ffffff", "glow")
                a, b = (0.55, 2.0) if k == 1 else (2.0, 0.55); fan(c, [high(x - 3.0, y + 2.3 + (a if e < 0 else b) - 0.55, 0.26), high(x + 3.0, y + 2.3 + (b if e < 0 else a) - 0.55, 0.26), high(x + 2.8, y + 1.35 + (b if e < 0 else a) - 0.55, 0.26), high(x - 2.8, y + 1.35 + (a if e < 0 else b) - 0.55, 0.26)], fh, INK)
        else:
            for e in (-1, 1):
                x, y = 4.55 * e, 20.15
                for R, z, q, key in ((1.55, 0.03, INK, "paint"), (1.35, 0.07, CREAM, "glow"), (0.78, 0.10, CYAN if k == 0 else MAG, "glow"), (0.40, 0.13, INK, "paint")):
                    fan(c, circ(head, x - (0.25 * e if R < 1 else 0), y - (0.15 if R < 1 else 0), R, z, 14), f, q, key)
                w = 1 if k == 0 else -1; fan(c, [head(x - 1.8, y + 1.10 + 0.35 * e * w, 0.17), head(x + 1.8, y + 1.10 - 0.35 * e * w * -1 * -1 + 0.0, 0.17), head(x + 1.7, y + 0.55 - 0.35 * e * w, 0.17), head(x - 1.7, y + 0.55 + 0.35 * e * w, 0.17)], f, INK)
        # the mouth fills the cab below
        T = np.linspace(0, 1, 13); up_, dn = {0: (lambda x: 6.6 - 0.9 * (1 - x * x), lambda x: 1.3 + 2.9 * x ** 4), 1: (lambda x: 6.9 - 0.5 * x * x, lambda x: 1.3 + 0.7 * x * x), 2: (lambda x: 4.6 + 2.2 * (1 - x * x) ** 0.6, lambda x: 1.3 + 1.2 * x * x), 3: (lambda x: 6.6 - 0.3 * x * x, lambda x: 2.1 - 0.5 * x * x)}[k]; hw = (5.6, 5.2, 4.9, 5.7)[k]; xs = (2 * T - 1); U = [low(x * hw, up_(x), 0.03) for x in xs]; D = [low(x * hw, dn(x), 0.03) for x in xs]
        strip(c, U, D, f, INK); g = 0.42; strip(c, [low(x * (hw + 0.35), up_(x) + g, 0.01) for x in xs], [low(x * (hw + 0.35), dn(x) - g, 0.01) for x in xs], f, cold, "glow")
        n = (9, 6, 7, 11)[k]
        for i in range(n):                                                           # teeth: lit from inside
            x0, x1 = -1 + 2 * (i + 0.06) / n, -1 + 2 * (i + 0.94) / n; xm = (x0 + x1) / 2; gap = up_(xm) - dn(xm); L = gap * (0.40, 0.34, 0.36, 0.50)[k]
            if k == 1 and i == 3:
                continue
            tooth = YEL if (k, i) in ((0, 6), (1, 1), (2, 4)) else CREAM
            if k in (0, 3):
                fan(c, [low(x0 * hw, up_(x0) - 0.08, 0.08), low(x1 * hw, up_(x1) - 0.08, 0.08), low((xm + 0.004) * hw, up_(xm) - L, 0.08)], f, tooth, "glow"); fan(c, [low((x0 + 1 / n) * hw * 0.93, dn((x0 + 1 / n) * 0.93) + 0.08, 0.08), low((x1 + 1 / n) * hw * 0.93, dn(min((x1 + 1 / n) * 0.93, 1)) + 0.08, 0.08), low((xm + 1 / n) * hw * 0.93, dn((xm + 1 / n) * 0.93) + L * 0.8, 0.08)], f, tooth, "glow") if i < n - 1 else None
            else:
                fan(c, [low(x0 * hw, up_(x0) - 0.08, 0.08), low(x1 * hw, up_(x1) - 0.08, 0.08), low(x1 * hw * 0.985, up_(x1) - L, 0.08), low(x0 * hw * 0.985, up_(x0) - L, 0.08)], f, tooth, "glow")
        if k in (1, 2):
            fan(c, [low(2.9 * math.cos(t) + 0.4, 1.55 + 0.35 * (k == 2) + 1.55 * max(math.sin(t), 0), 0.06) for t in np.linspace(0, math.pi, 9)], f, RED if k == 1 else MAG, "glow")
        c.lamp(low(0, 4.5, 5.0), CREAM, 5, 22)
        # sides and back carry pictures
        sq = [3, 7, 5, 8, 6, 4, 8, 3]; wd = [0, 2, 1, 2, 0, 1, 2, 0]
        for e in (-1, 1):
            c.pic(P(M, (e * 7.06, 4.55, 0)), r * e, 8.1, 8.1, sq[(2 * k + (e > 0)) % 8]); c.pic(P(M, (e * 7.06, 13.1, -0.85)), r * e, 7.0, 7.0, sq[(2 * k + (e > 0) + 3) % 8])
        c.pic(P(M, (0, 4.5, -4.56)), -f, 13.2, 6.6, wd[2 * k]); c.pic(P(M, (0, 13.4, -4.56)), -f, 13.2, 6.6, wd[2 * k + 1]); c.pic(P(M, (0, 19.4, -4.60)), -f, 13.0, 3.25, KEYS, crop=(0, 0, 0.5, 1))


# ================================================================================================= pictures on everything flat
def pictures(c):
    for k in range(8):                                                               # the eight ramps turn their slope to whoever comes in
        a = math.radians(k * 45 + 22.5); M = G["M_place"]((31 * math.sin(a), 0, 31 * math.cos(a)), k * 45 + 22.5 + 180); ang = math.atan2(3.2, 5.8); n = M[:3, :3] @ np.array([0, math.cos(ang), -math.sin(ang)]); up = M[:3, :3] @ np.array([0, math.sin(ang), math.cos(ang)])
        c.pic(np.array(P(M, (0, 1.6 + 0.04, -0.62))) + n * 0.075, n, 7.0, 5.95, SQUARE[(k * 5 + k // 2) % 6], up, crop=(0, 0.06, 1, 0.94)); b = M[:3, :3] @ np.array([0, 0, 1.0]); c.pic(P(M, (0, 1.6, 3.53)), b, 7.8, 3.0, KEYS, crop=(0.02, 0, 0.35, 1))
        for e in (-1, 1):
            r = M[:3, :3] @ np.array([e, 0, 0.0]); fan(c, [P(M, (e * 4.03, y, z)) for y, z in ((0.15, -2.9), (0.15, 3.3), (2.9, 3.3), (2.9, 2.45))], r, (YEL, CYAN)[k % 2])
    for k, M in enumerate(G["corner_frames"]):                                       # pit platforms
        f = M[:3, :3] @ np.array([0, 0, 1.0]); r = M[:3, :3] @ np.array([1.0, 0, 0]); c.pic(P(M, (0, 2.0, 14.03)), f, 15.8, 3.8, CROWD, crop=(0.27 * k, 0, 0.27 * k + 0.5, 1) if k < 2 else (0.10 * k, 0, 0.10 * k + 0.5, 1)); c.pic(P(M, (0, 2.0, -8.03)), -f, 15.8, 3.8, KEYS, crop=(0.1, 0, 0.6, 1))
        for e in (-1, 1):
            c.pic(P(M, (e * 8.025, 2.0, 11.4)), r * e, 5.0, 3.8, KEYS if (k + (e > 0)) % 2 else CROWD, crop=(0.3, 0, 0.46, 1)); c.pic(P(M, (e * 8.025, 2.0, -3.4)), r * e, 9.0, 3.8, CROWD if (k + (e > 0)) % 2 else KEYS, crop=(0.5, 0, 0.8, 1))
        c.pic(P(M, (0, 33.57, -1.0)), -UP, 9.4, 9.4, SQUARE[(k * 2 + 1) % 6], -f); c.pic(P(M, (0, 65.46, -6.0)), -UP, 9.4, 9.4, SQUARE[(k * 2 + 4) % 6], -f)
    for k, M in enumerate(G["riser_frames"]):
        c.pic(P(M, (0, -1.04, 0)), -UP, 9.6, 9.6, (4, 8, 3, 6)[k], M[:3, :3] @ np.array([0, 0, -1.0]))
        for e in (-1, 1):
            c.pic(P(M, (0, -0.45, e * 5.02)), M[:3, :3] @ np.array([0, 0, e]), 11.8, 0.85, KEYS, crop=(0, 0.1, 0.86, 0.9))
    air_ = G["MONITORS"] + [(G["sym"](q), yw + 180) for q, yw in G["MONITORS"]]           # floating monitor wedges: a picture under each and on its back
    for k, (o, yw) in enumerate(air_):
        M = G["M_place"](o, yw); d = lambda v, M=M: M[:3, :3] @ np.array(v, float); c.pic(P(M, (0, -0.03, -0.1)), -UP, 5.6, 3.9, WIDE[k % 3] if k % 2 else SQUARE[(k * 3 + 1) % 6], d((0, 0, 1)), crop=(0.14, 0, 0.86, 1) if k % 2 else (0, 0.15, 1, 0.85)); c.pic(P(M, (0, 1.7, -2.13)), d((0, 0, -1)), 5.7, 3.2, CROWD if k % 2 else KEYS, crop=(0.1 * (k % 4), 0, 0.1 * (k % 4) + 0.24, 1))
        for e in (-1, 1):
            fan(c, [P(M, (e * 3.03, y, z)) for y, z in ((0.25, -1.85), (0.25, 1.9), (1.15, 1.9), (3.05, -1.85))], d((e, 0, 0)), (YEL, CYAN, MAG, YEL)[k % 4])
    for (cc, paint, glow), ink in zip(G["VINYLS"], (MAG, YEL, MAG, YEL)):               # records, from below
        o = np.array(cc, float) - UP * 0.53
        for R, col, key in ((7.3, "#3a37b0", "paint"), (6.2, NAVY, "paint"), (5.1, "#3a37b0", "paint"), (4.0, NAVY, "paint"), (3.0, ink, "glow"), (1.5, CREAM, "glow"), (0.6, INK, "paint")):
            o = o - UP * 0.02; fan(c, [o + [R * math.cos(t), 0, R * math.sin(t)] for t in np.arange(18) / 18 * 2 * math.pi], -UP, col, key)
    for (cc, paint, glow), cell in zip(G["VINYLS"], (3, 6, 8, 4)):                      # and from above: a picture disc, its top toward the middle of the map
        o = np.array(cc, float) + UP * 0.035; e = unit(np.array([-cc[0], 0, 0.0])); r = np.cross(UP, e); a = np.arange(28) / 28 * 2 * math.pi; V = np.concatenate([[o], o + np.outer(np.cos(a) * 7.55, r) + np.outer(np.sin(a) * 7.55, e)]); I = np.array([[0, 1 + (i + 1) % 28, 1 + i] for i in range(28)]); I = I if np.cross(V[I[0][1]] - V[0], V[I[0][2]] - V[0])[1] > 0 else I[:, ::-1]; uv = np.concatenate([[[0.5, 0.5]], np.stack([0.5 + 0.5 * np.cos(a), 0.5 + 0.5 * np.sin(a)], 1)]); m = mf.Mesh(V, I, np.tile(UP, (29, 1)), c.uv(cell, uv[:, 0], uv[:, 1])); m.C[:, :3] = 1.05; c.parts["mural"].append(m)
    for k, M in enumerate(G["amp_frames"]):
        c.pic(P(M, (-4.35, 22.14, 0.75)), UP, 4.3, 4.3, (6, 3, 8, 5)[k], M[:3, 2]); c.pic(P(M, (4.35, 22.14, 0.95)), UP, 4.0, 4.0, (4, 7, 6, 3)[k], M[:3, 2])
    for k, (M, col) in enumerate(((G["GN"][0], YEL), (G["GS"][0], MAG))):               # backs of the guitars
        for q, (x, z, w, cell) in enumerate(((-5.0, 0.0, 8.0, 8 if k else 3), (3.6, 0.0, 7.0, 6 if k else 4))):
            c.pic(P(M, (x, -1.54, z)), -M[:3, 1], w, w, cell, M[:3, 0])
        for x in range(5):
            o = np.array(P(M, (12.0 + 6.2 * x, -0.53, 0))); fan(c, [o + M[:3, 0] * u + M[:3, 2] * v for u, v in ((-1.9, -2.2), (0.4, -2.2), (1.9, 0), (0.4, 2.2), (-1.9, 2.2), (-0.4, 0))], -M[:3, 1], col)
    for k, (x, z) in enumerate(((30, 30), (-30, 30), (-30, -30), (30, -30))):            # speakers under the roof
        M = G["M_place"]((x, 61, z), G["yaw_to"]((x, 0, z), (0, 0, 0))); f = M[:3, :3] @ np.array([0, 0, 1.0])
        for e in (-1, 1):
            for q in (-2.35, 2.35):
                o = np.array(P(M, (q, 3.5, e * 3.64)))
                for R, col, key in ((2.2, INK, "paint"), (1.95, CREAM, "glow"), (1.45, INK, "paint"), (1.30, TOWER[(k + 1) % 4], "glow"), (0.5, INK, "paint")):
                    o = o + f * e * 0.02; fan(c, [o + M[:3, 0] * R * math.cos(t) + UP * R * math.sin(t) for t in np.arange(12) / 12 * 2 * math.pi], f * e, col, key)
        c.pic(P(M, (0, -0.03, 0)), -UP, 9.4, 6.6, SQUARE[(k + 2) % 6], f, crop=(0, 0.15, 1, 0.85))
    n = 0
    for k in range(16):                                                              # crowd barriers
        a = k * 22.5 + 11.25; rr = 43.5 if min(abs(((a + 45) % 90) - 45), 90) < 12 else 49.0; M = G["M_place"]((rr * math.sin(math.radians(a)), 0, rr * math.cos(math.radians(a))), a + 90)
        for e in (-1, 1):
            c.pic(P(M, (0, 0.62, e * 0.485)), M[:3, :3] @ np.array([0, 0, e]), 5.1, 1.18, KEYS if k % 2 else CROWD, crop=(0.05 * k % 0.4, 0, 0.05 * k % 0.4 + 0.5, 1)); n += 1
    for (ctr, r, tx, tz, cell) in (((14, 33, 14), 4.0, 12, -10, 3), ((-14, 33, -14), 4.0, -12, 10, 8), ((-12, 44, 18), 3.2, 18, 14, 6), ((12, 44, -18), 3.2, -18, -14, 4)):          # drum skins
        M = mf.translate(*ctr) @ mf.rot_x(tx) @ mf.rot_z(tz); h = 2.0 if r == 4.0 else 1.4
        for e in (-1, 1):
            t = np.arange(16) / 16 * 2 * math.pi; q = np.stack([np.cos(t), np.sin(t)], 1); V = np.array([P(M, (0, e * (h + 0.03), 0))] + [P(M, (u * r * 0.95, e * (h + 0.03), v * r * 0.95)) for u, v in q]); nn = M[:3, :3] @ np.array([0, e, 0.0]); I = np.array([[0, 1 + i, 1 + (i + 1) % 16] for i in range(16)]); I = I if np.cross(V[1] - V[0], V[2] - V[0]) @ nn > 0 else I[:, ::-1]; uv = np.concatenate([[[0.5, 0.5]], 0.5 + 0.5 * q * [1, 1 if e < 0 else -1]]); m = mf.Mesh(V, I, np.tile(nn, (17, 1)), c.uv(cell, uv[:, 0], uv[:, 1])); m.C[:, :3] = 1.1; c.parts["mural"].append(m)


# ================================================================================================= picks: air cover
PICKS = []


def pick(c, o, yaw, pitch, R, cell, col):
    """A guitar pick 9 m high. Solid, printed on both sides."""
    a = math.radians(yaw); f = np.array([math.sin(a) * math.cos(pitch), math.sin(pitch), math.cos(a) * math.cos(pitch)]); M = frame(o, f); t = np.arange(24) / 24 * 2 * math.pi; rad = 0.80 + 0.17 * np.cos(3 * (t + math.pi / 2)) + 0.03 * np.cos(6 * (t + math.pi / 2)); q = np.stack([np.cos(t) * rad, np.sin(t) * rad], 1) * R; E = lambda d, k=1.0: M[:3, 3] + (q[:, :1] * M[:3, 0] + q[:, 1:] * M[:3, 1]) * k + M[:3, 2] * d  # noqa: E731
    for e in (-1, 1):
        n = M[:3, 2] * e; fan(c, E(0.36 * e, 0.90), n, col); V = np.concatenate([[M[:3, 3] + n * 0.40], E(0.40 * e, 0.80)]); I = np.array([[0, 1 + i, 1 + (i + 1) % 24] for i in range(24)]); I = I if np.cross(V[1] - V[0], V[2] - V[0]) @ n > 0 else I[:, ::-1]; uv = np.concatenate([[[0.5, 0.5]], np.stack([0.5 - e * q[:, 0] / (1.9 * R), 0.5 + q[:, 1] / (1.9 * R)], 1)]); m = mf.Mesh(V, I, np.tile(n, (25, 1)), c.uv(cell, np.clip(uv[:, 0], 0, 1), np.clip(uv[:, 1], 0, 1))); m.C[:, :3] = 1.1; c.parts.setdefault("mural", []).append(m)
        strip(c, np.concatenate([E(0.36 * e, 0.90), E(0.36 * e, 0.90)[:1]]), np.concatenate([E(0.12 * e, 1.0), E(0.12 * e, 1.0)[:1]]), n, INK)
        c.parts["paint"][-1].recompute_normals(smooth=True)
    rim = np.concatenate([E(-0.12), E(-0.12)[:1]]), np.concatenate([E(0.12), E(0.12)[:1]]); V = np.concatenate(rim); k = 25; I = np.array([w for i in range(24) for w in ((i, i + 1, k + i + 1), (i, k + i + 1, k + i))]); m = mf.Mesh(V, I, None, np.full((len(V), 2), 1.5)); fn = m.face_normals(); m = m if (fn * (m.P[m.I].mean(1) - M[:3, 3])).sum() > 0 else m.flip(); m.recompute_normals(smooth=True); c.B("paint", m, INK)
    solid = mf.concat([mf.Mesh(np.concatenate([[M[:3, 3] + M[:3, 2] * 0.38 * e], E(0.36 * e, 0.93)[::2]]), np.array([[0, 1 + i, 1 + (i + 1) % 12] for i in range(12)]), None, np.zeros((13, 2))) for e in (-1, 1)]); s.add(solid, c.mat["paint"], collide="mesh", visible=False, two_sided=True, hung=True); PICKS.append((o, R))


FOUND = [[33, 16, 26], [-32, 20, -29], [-26, 22, 51], [23, 22, -50], [-6, 27, -39], [14, 30, 36], [-18, 52, -16], [16, 53, 19], [38, 47, -33], [-24, 53, -45]]     # what find_air() found


def find_air(lines):
    """Free air: away from everything solid, pad arcs, spawns, loot and the two lines."""
    tris = [ck_box(b) for b in s.boxes] + [(it.collider or it.mesh).P[(it.collider or it.mesh).I].reshape(-1, 3, 3) for it in s.items if it.collide and it.collide != "box"]; bvh = BVH(np.concatenate(tris).astype(np.float32)); keep = [ck.arc(p) for p in s.pads] + [np.asarray(p["position"], float)[None] + UP for p in list(s.ffa) + [q for k in s.teams.values() for q in k] + s.pads + s.caches + s.stations] + list(lines); K = np.concatenate(keep)
    i = np.arange(160) + 0.5; ph = np.arccos(1 - 2 * i / 160); th = math.pi * (1 + 5 ** 0.5) * i; D = np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], 1); r = np.random.default_rng(5); got = []
    for want in ((9, 24), (9, 24), (9, 24), (9, 24), (24, 32), (24, 32), (40, 54), (40, 54), (40, 54), (40, 54)):
        best = None
        for _ in range(420):
            o = np.array([r.uniform(-62, 62), r.uniform(*want), r.uniform(-62, 62)]); R = 4.6
            if np.linalg.norm(K - o, axis=1).min() < R + 6.6 or any(np.linalg.norm(o - q) < 24 for q in got):
                continue
            t, tri, _, _ = bvh.intersect(np.tile(o, (160, 1)), D, 40.0); free = float(np.where(tri >= 0, t, 40.0).min())
            if free < R + 2.2:
                continue
            score = min(free, 14) - 0.03 * abs(np.hypot(o[0], o[2]) - 34)
            if best is None or score > best[0]:
                best = (score, o)
        if best is not None:
            got.append(best[1])
    return got


def picks(c, lines):
    got = [np.array(q, float) for q in (find_air(lines) if "--find-air" in sys.argv else FOUND)]
    for k, o in enumerate(got):
        pick(c, o, math.degrees(math.atan2(-o[0], -o[2])) + (-24 if k % 2 else 24), 0.16 if o[1] < 34 else -0.22, 4.6, (3, 8, 5, 6, 4, 7)[k % 6], (CYAN, YEL, MAG, RED)[k % 4])
    print("  picks: %d at %s" % (len(got), [np.round(o).astype(int).tolist() for o in got]))


def ck_box(b):
    from mapforge.mapdata import _box_tris
    return np.asarray(_box_tris(b), float).reshape(-1, 3, 3)


# ================================================================================================= every piece of the old map in its ink
def inks():
    """The map was printed in two colors, black and nearly black. Vertex colors only."""
    deck, tolex, grille, chrome, field, cliff = (G[k] for k in ("deck_m", "tolex", "grille", "chrome", "field", "rim_rock")); four = lambda p: int(((math.degrees(math.atan2(p[0], p[2])) + 45) % 360) // 90)  # noqa: E731
    corner = lambda p: (0 if p[2] > 0 else 3) if p[0] > 0 else (1 if p[2] > 0 else 2)  # noqa: E731
    pale = {MAG: "#ff9cc6", YEL: "#ffe58a", CYAN: "#9fe8fa", RED: "#ffb196"}; n = 0; cycle = (RED, CYAN, YEL, MAG, DEEP, "#ff8a1c", PLUM, CREAM)
    for it in s.items:
        if not it.visible:
            continue
        m = it.mesh; lo, hi = m.P.min(0), m.P.max(0); p, d = (lo + hi) / 2, hi - lo; mat = s.mats[it.mat]; col = None; r = math.hypot(p[0], p[2])
        if mat is deck:
            col = "#f6deb4" if d[0] > 100 else YEL if r < 2 else pale[CORNER[corner(p)]] if min(abs(p[0]), abs(p[2])) > 40 else pale[TOWER[four(p)]] if r > 50 and p[1] > 20 else "#fff0d2"
        elif mat is tolex:
            if d[1] > 7.5 and 48 < r < 60 or (r > 50 and 17 < p[1] < 24 and d[1] > 4):
                col = rgb(TOWER[four(p)]) * 0.96                                    # amp towers
            elif 26 < r < 36 and p[1] < 2:
                col = (NAVY, PLUM)[int((math.degrees(math.atan2(p[0], p[2])) % 360) // 45) % 2]
            elif min(abs(p[0]), abs(p[2])) > 40 and d[1] < 5:
                col = rgb(CORNER[corner(p)]) * 0.9
            elif p[1] > 45 and d[0] > 6.5 and d[1] > 6:
                col = TOWER[corner(p)]
            elif p[1] > 42 and d[0] > 2:
                col = DEEP                                                          # line arrays
            elif d.max() < 5:
                n += 1; col = cycle[(n * 5) % 8]                                    # road cases, cans, monitors
            else:
                n += 1; col = (MAG, CYAN, YEL, RED, DEEP)[n % 5]
        elif mat is grille:
            col = NAVY if 48 < r < 60 and p[1] < 18 else "#fff0d2" if p[1] < 5 else YEL if n % 2 else CREAM
            if p[1] > 42 and d[1] < 3:                                               # line arrays: a fire from top to bottom
                col = rgb(YEL) * np.clip((p[1] - 44) / 11, 0, 1) + rgb(MAG) * (1 - np.clip((p[1] - 44) / 11, 0, 1))
        elif mat is chrome:
            col = "#ffffff" if r < 40 and p[1] < 57 else rgb(pale[CORNER[corner(p)]]) * 1.05 if min(abs(p[0]), abs(p[2])) > 40 else "#cfe6ff"
        elif mat in (field, cliff):
            V = m.P.astype(float); q = np.hypot(V[:, 0], V[:, 2]); k = ck.smooth(95, 230, q)[:, None]; h = ck.smooth(5, 70, V[:, 1])[:, None]; own = np.clip(m.C[:, :3] / max(float(m.C[:, :3].mean()), 1e-3), 0.7, 1.3); m.C[:, :3] = np.float32(own * ((1.0 if mat is field else 0.55) * (1 - k) * np.array([1.0, 1.0, 1.0]) + k * (rgb("#6a55e8") * (1 - h) + rgb("#ff62ac") * h) * (1.0 if mat is field else 0.9))); continue
        if col is not None:
            m.C[:, :3] = np.float32(m.C[:, :3] * 0 + rgb(col))
    G["chrome"].params.update(color="#e2e6f4"); G["chrome"].metallic = 0.25; G["brass"].params.update(color="#ffc62e", dark="#c0400c"); G["brass"].metallic = 0.12; G["vinyl"].params.update(color="#1f1c66", sheen="#6a63ea"); G["fret"].params.update(wood="#8a2a5a", dark="#5a1650"); G["hazard"].params.update(a_color=YEL, b_color=INK)
    for it in s.items:                                                               # shells of the drums and plinths of the pads: stripes that cost nothing, facet by facet
        if not it.visible or it.collide != "mesh" or s.mats[it.mat] not in (G["lacq"], tolex):
            continue
        m = it.mesh; d = np.ptp(m.P, axis=0); p = (m.P.min(0) + m.P.max(0)) / 2; drum = s.mats[it.mat] is G["lacq"] and 28 < p[1] < 48 and d.max() < 14.5 and math.hypot(p[0], p[2]) < 24 and d.min() > 3.5; plinth = s.mats[it.mat] is tolex and 3.7 < d[0] < 4.1 and 3.7 < d[2] < 4.1 and any(np.linalg.norm(p[[0, 2]] - np.asarray(q["position"])[[0, 2]]) < 0.4 for q in s.pads)
        if not (drum or plinth):
            continue
        it.collider = m.copy(); u = m.UV[m.I][..., 0]; seg = np.ptp(m.UV[:, 0]) / (40 if d.max() > 11 else 32 if drum else 28); k = np.floor(u.min(1) / seg + 0.02).astype(int); wall = np.ptp(u, axis=1) < seg * 1.5; own = np.array(m.C[0, :3], float); two = rgb(CREAM) if drum else rgb(YEL); one = own if drum else rgb(NAVY); m.flat(); col = np.where((wall & (k // 2 % 2 == 0))[:, None], two, one); m.C[:, :3] = np.float32(np.repeat(col, 3, 0))
    for it in s.items:                                                               # neon inlays lie a finger over the new boards
        if it.visible and s.mats[it.mat] in (G["viol"], G["crim"]) and it.mesh.P[:, 1].max() < 0.1:
            it.mesh.P[:, 1] = np.clip(it.mesh.P[:, 1] + 0.010, 0.018, 0.024)


def fold(c):
    """Small flat and glowing materials of the base map become vertex colors on the coat's own: fewer draws, same picture."""
    glow, paint = (s.material(c.mat[k]) for k in ("glow", "paint")); to = {s.material(G["crim"]): (glow, rgb("#ff3a8c")), s.material(G["volt"]): (glow, rgb("#ffe23a")), s.material(G["viol"]): (glow, rgb("#6fe8ff")), s.material(G["maple"]): (paint, rgb("#ffd9a0")), s.material(G["head_m"]): (paint, rgb("#fff3dc"))}
    pads = s.material(G["volt"])
    for k, m in enumerate(s.mats):
        if m.name.startswith("scoreboard_trim"):
            to[k] = (glow, rgb(YEL))
        elif m.name == "scoreboard_frame":
            to[k] = (paint, rgb(NAVY))
    for it in s.items:
        if it.mat in to and not (it.mat == pads and near_pad(it)):
            j, col = to[it.mat]
            if it.visible:
                it.mesh.C[:, :3] = np.float32(np.clip(it.mesh.C[:, :3], 0, 1) * col) if j == paint else np.float32(col)
            it.mat = j
    print("  paint triangles without UVs, now on clean paint: %d" % sum(ck.clean_uv(it.mesh) for it in s.items if it.visible and it.mat == paint))


def near_pad(it):
    """The launchers keep their own glow: the game animates that material by name."""
    p = it.mesh.P.mean(0); return any(np.linalg.norm(p - np.asarray(q["position"])) < 1.2 for q in s.pads) and np.ptp(it.mesh.P, axis=0).max() < 4.2


# ================================================================================================= the coat
def second_coat():
    inks()
    for it in s.items:                                                               # thin steel throws no shadow anyone reads
        if it.visible and s.mats[it.mat] in (G["chrome"], G["grille"], G["hazard"], G["crim"], G["volt"], G["viol"], G["head_m"], G["maple"], G["fret"], G["field"], G["rim_rock"], G["brass"]) or (it.visible and s.mats[it.mat] is G["tolex"] and np.ptp(it.mesh.P, axis=0).max() < 2.6) or (it.visible and s.mats[it.mat] is G["lacq"] and np.ptp(it.mesh.P, axis=0).max() < 14.5 and it.mesh.P[:, 1].min() > 26):
            it.shadows = False
    e = s.env; e.sun(azimuth=212.0, elevation=38.0, color="#fff0d8", intensity=0.98, shadows=True, shadowStrength=0.55); e.ambient(sky="#8f94d2", equator="#b096cc", ground="#c884a8", intensity=1.0); e.fog(density=0.0, color="#3aa6e0"); e.data["sky"].update(mode="panorama", panorama="sky_amp_sky.jpg", sunGlow=0.0, energy=1.0, yaw=0.0, zenith=[0.08, 0.05, 0.32], horizon=[0.9, 0.95, 0.85], nadir=[0.05, 0.04, 0.2]); e.data["reflections"]["intensity"] = 0.9
    c = Poster(s, mural=art.mural_material(mf)); c.mat["skin"] = c.mat["paint"]; c.mat["boards"] = G["deck_m"]
    shots = json.load(open(os.path.join(ck.LANE, "ranking", "shots", SLUG + ".json"))); view = [(np.asarray(q["position"], float), q["yaw"]) for q in shots["shots"]]
    old = BVH(np.concatenate([it.mesh.P[it.mesh.I] for it in s.items if it.visible]).astype(np.float32)); t = np.linspace(-2.4, 2.4, 9); disc_ = np.array([(x, 0, z) for x in t for z in t if x * x + z * z < 6.2]); spots = np.concatenate([np.asarray(p["position"], float) + disc_ for p in s.pads + s.stations] + [np.asarray(p["position"], float)[None] for p in s.caches]); rugs = []
    n = 0
    for k, (p, yaw) in enumerate(view + ck.eyes_of(s)):                                # the biggest picture that fits right in front of the feet, a step to the side if it has to
        r = np.array([math.cos(math.radians(yaw)), 0, -math.sin(math.radians(yaw))]); got = len(rugs)
        for w, h, cells, dist in ((11.6, 5.8, WIDE, (5.2, 6.0)), (8.6, 4.3, WIDE, (4.6, 5.4)), (6.2, 6.2, SQUARE, (5.6, 6.4)), (4.6, 4.6, SQUARE, (4.4, 5.2))):
            for side in (0, -2.0, 2.0, -3.6, 3.6):
                if len(rugs) == got and (p[1] < 2.5 or (w < 7 and side == 0)):
                    with contextlib.redirect_stdout(io.StringIO()):
                        ck.pavement(c, old, [(p + r * side, yaw)], [cells[n % len(cells)]], w, h, dist=dist, nx=2, ny=2, apart=9.6, tint=1.05, lift=0.030, avoid=spots, taken=rugs)
        n += len(rugs) > got
    print("  painted ground: %d places" % n)
    floor(c, rugs); pictures(c); faces(c); crowd(c); grips(c)
    # lines
    ring = [spot(a, r, y) for a, r, y in ((330, 65, 34), (0, 66, 38), (30, 65, 46), (60, 64, 42), (90, 66, 33), (120, 65, 40), (150, 65, 47), (180, 66, 38), (210, 65, 32), (240, 65, 41), (270, 66, 47), (300, 65, 40))]
    c.line("FRONT ROW", ring, YEL, 4.6, 34.0, 11, closed=True, r=0.24)
    c.line("STAGE DIVE", [(-50, 55, 50), (-47, 51, 22), (-38, 44, 4), (-20, 37, 0), (0, 35, 0), (18, 34.5, 0), (35, 34, -1.5), (50, 30, -4), (62, 29, -22), (55, 34, -46), (34, 40, -62), (4, 42, -66), (-28, 38, -58), (-52, 32, -40)], CYAN, 4.6, 33.0, 11, first=12, skip=(1,), r=0.24)
    picks(c, [L["path"] for L in c.lines.values()])
    for it in c.flush(("paint",)):
        it.shadows = False
    shiny = [(it, it.mesh.C.copy()) for it in s.items if it.visible and s.mats[it.mat] in (G["lacq"], G["brass"])]
    if AO:                                                                           # only what is one closed piece: the deck has eight corners and the hands wear an ink shell
        whole = [(it.mesh, it.mesh.C.copy()) for it in s.items if it.visible and it.mesh.nt < 13 and np.ptp(it.mesh.P[:, 0]) > 100]; s.bake_ao(rays=12, radius=3.0, strength=0.55)
        for m, C in whole:
            m.C[:] = C
    for it, C in shiny:                                                              # lacquer and brass live from their color: only a breath of the baked shade
        it.mesh.C[:, :3] = np.float32((C[:, :3] * 0.7 + it.mesh.C[:, :3] * 0.3) * (1.35 if s.mats[it.mat] is G["brass"] else 1.25))
    for it in c.flush(("skin", "mural", "boards", "glow", "air")):
        it.shadows = False
    fold(c); bad = ck.clearance(c); print("clearance:", "PASS" if not bad else "\n  ".join(["FAIL"] + bad))
    sky = os.path.join(OUT, "panorama.jpg")
    if "--keep-sky" not in sys.argv or not os.path.exists(sky):
        os.makedirs(OUT, exist_ok=True); art.paint_sky(sky)
    boost = json.load(open(os.path.join(BACKUP, "gameplay.json"))).get("boostDensity"); out, errors = ck.finish(s, SLUG, sky, boost=boost, split=True)
    p = os.path.join(out, "map.json"); raw = open(p).read(); new, was = json.loads(raw), json.load(open(os.path.join(BACKUP, "map.json"))); t = lambda v: json.dumps(v, separators=(",", ":"))  # noqa: E731  the bots' grid and the pickups are laid out from these: they stay
    for k in ("boundsMin", "boundsMax", "cameraFarDistance"):
        assert raw.count('"%s":%s' % (k, t(new[k]))) == 1, "%s is written differently" % k; raw = raw.replace('"%s":%s' % (k, t(new[k])), '"%s":%s' % (k, t(was[k])))
    open(p, "w").write(raw)
    p = os.path.join(out, "gameplay.json"); a, b = json.load(open(p)), json.load(open(os.path.join(BACKUP, "gameplay.json"))); print("gameplay.json:", "same as the installed map" if a == b else "DIFFERENT in %s" % [k for k in set(a) | set(b) if a.get(k) != b.get(k)])
    cast = sum(it.mesh.nt for it in s.items if it.visible and it.shadows); allt = sum(it.mesh.nt for it in s.items if it.visible); print("  shadow casters %d of %d triangles; worst view about %d k drawn" % (cast, allt, (2 * allt + 4.5 * cast) / 1000))
    from mapforge.mapdata import MapData
    for row in ck.line_check(c, MapData(out).collision_bvh()):
        print(" ", row)
    same = ck.only_added(BACKUP, out); a, b = (json.load(open(os.path.join(f_, "map.json"))) for f_ in (BACKUP, out)); keys = [k for k in ("boundsMin", "boundsMax", "cameraFarDistance", "waterMaterials") if a.get(k) != b.get(k)]; print("map.json bounds and far distance:", "same" if not keys else "DIFFERENT %s" % [(k, a.get(k), b.get(k)) for k in keys]); same = same and not keys
    more = [dict(name="b0-lighter", position=[16, 1.65, -14], yaw=325, pitch=-13, fov=90), dict(name="b1-grip", position=[58, 3.0, -16], yaw=135, pitch=6, fov=90), dict(name="b2-above", position=[66, 84, -70], yaw=316, pitch=32, fov=80), dict(name="b3-south", position=[6, 26, 30], yaw=190, pitch=-6, fov=90),
            dict(name="c0-card", position=[6, 3.0, 4], yaw=353, pitch=-17, fov=44), dict(name="c1-card", position=[1, 3.0, 3], yaw=358, pitch=-17, fov=42), dict(name="c2-card", position=[4, 6.0, 0], yaw=354, pitch=-14, fov=38)]
    json.dump(dict(shots, shots=shots["shots"] + [dict(q_, kind="view") for q_ in more]), open(os.path.join(ck.LANE, SLUG, "shots.json"), "w"))
    if "--install" in sys.argv:
        if errors or bad or not same:
            sys.exit("not installed: the checks above failed")
        ck.install(out, SLUG)


if __name__ == "__main__":
    second_coat()
